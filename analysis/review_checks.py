"""Focused Mk4 review regressions and numerical evidence; no rendering or exports.

Run with: mamba run -n balone python analysis/review_checks.py
"""
from pathlib import Path
import math
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import cadquery as cq
import mujoco
import numpy as np
from scipy.integrate import solve_ivp

import cad.mk4.model as V
from cad.mk4.params import V4 as Q
from cad.mk4.check import dist
from analysis import bemt, gores, phys, props
from sim import fly


def main():
    for name, fn in (
        ("90 mm baseline", lambda: props.make_conventional(90, 3)),
        ("90 mm serrated", lambda: props.make_conventional(90, 3, serration=2.2)),
        ("90 mm toroidal", lambda: props.make_toroidal(90)),
        ("90 mm two blade", lambda: props.make_conventional(90, 2)),
        ("100 mm vertical", lambda: props.make_conventional(100, 3)),
    ):
        shape = fn()
        assert shape.isValid() and len(shape.Solids()) == 1, name
        print(f"PASS connected {name}: {shape.Volume()/1000*1.24:.5f} g", flush=True)

    rig = V.build_thrusters()
    # Circumscribed support planes bound the radius tighter than a single box's
    # diagonal (which grossly overestimates a three-blade prop's swept radius).
    for i in range(Q["thr_n"] + 1):
        diameter = Q["prop_d"] if i < Q["thr_n"] else Q["vert_prop_d"]
        shape = V.prop(diameter)
        bb = shape.BoundingBox()
        supports = [shape.rotate((0, 0, 0), (0, 0, 1), angle).BoundingBox()
                    for angle in range(0, 180, 15)]
        radius = max(max(abs(b.xmin), abs(b.xmax)) for b in supports) / math.cos(math.radians(7.5))
        slab = (cq.Workplane("XY", origin=(0, 0, bb.zmin + Q["motor_l"] + 6))
                .circle(radius).extrude(bb.zlen).val())
        hub, ex, ey, ez = V.thruster_frame(i)
        slab = V.place(slab, hub, ex, ey, ez)
        guards = [b for b in rig if b.name == f"guard_{i}" or
                  b.name.startswith((f"guard_spoke_{i}_", f"guard_standoff_{i}_"))]
        clearance = min(dist(slab, b.shape) for b in guards)
        assert clearance > 0.5, (i, clearance)
        print(f"PASS prop {i} conservative swept-slab/guard gap: {clearance:.3f} mm", flush=True)

    force, mass, drag_k, speed = 0.04905, 0.351, 0.139, 0.5
    t = phys.response_time(force, mass, drag_k, speed)
    sol = solve_ivp(lambda _, v: [(force-drag_k*v[0]**2)/mass], (0, t), [0],
                    rtol=1e-10, atol=1e-12)
    assert abs(sol.y[0, -1] - speed) < 1e-8
    assert math.isinf(phys.response_time(0.004905, mass, drag_k, speed))
    print("PASS quadratic-drag response against independent ODE integration", flush=True)

    ts = [bemt.prop_perf(.09, 3, 3300, n=n)[0] for n in (24, 48, 96)]
    assert abs(ts[0]/ts[-1]-1) < .005, ts
    for diameter, blades, thrust in ((.09, 3, 3), (.09, 2, 3), (.10, 3, 6), (.10, 3, 11)):
        rpm = bemt.rpm_for_thrust(diameter, blades, thrust*.00981)
        T, torque, power, tip, re, fm = bemt.prop_perf(diameter, blades, rpm)
        assert abs(T-thrust*.00981) < 1e-8
        assert 0 < fm < 1
        print(f"BEMT {diameter*1000:g}mm/{blades}: {thrust}gf, {rpm:.0f}rpm, "
              f"{power*1000:.1f}mW shaft, Re={re:.0f}, FM={fm:.3f}, "
              f"BPF={blades*rpm/60:.1f}Hz, A={bemt.a_weight(blades*rpm/60):.1f}dB", flush=True)
    print("PASS BEMT annulus convergence and target solve", flush=True)

    l5 = next(v for k, v in phys.LAYOUTS.items() if k.startswith("L5"))
    B = phys.Bmat(l5)
    B[3] *= phys.LSCALE
    assert np.linalg.matrix_rank(B) == 4
    assert np.max(abs(B-fly.B)) < 5e-5
    for w in np.random.default_rng(4).uniform(-.2, .2, (100, 4)):
        u = fly.allocate(w)
        assert np.all(u <= fly.U_MAX + 1e-12)
        assert np.all(u >= -fly.REV_EFF*fly.U_MAX - 1e-12)
        got = fly.B @ u
        ids = [0, 1, 3]
        ratios = got[ids]/w[ids]
        assert np.ptp(ratios) < 1e-10
        assert 0 <= ratios[0] <= 1 + 1e-12
    # fly.MASS excludes the weight-cancelled added-mass body `vmass`
    assert abs(fly.MASS + fly.M_VIRT - fly.model.body_subtreemass[fly.hull]) < 1e-9
    print("PASS L5 analytical/site allocation and asymmetric saturation", flush=True)

    s, half, cut, r, z = gores.gore_outline()
    assert np.allclose(r[[0, -1]], gores.CAP_D/2)
    assert np.allclose(2*half[[0, -1]]*gores.N_GORES, math.pi*gores.CAP_D)
    print(f"PASS congruent cap seals: {2*r[0]:.1f}/{2*r[-1]:.1f} mm; "
          f"cut caps {gores.CAP_D+2*gores.SEAM:.1f} mm; "
          f"unique seam {(np.hypot(np.diff(s),np.diff(half)).sum()*gores.N_GORES+2*math.pi*gores.CAP_D)/1000:.2f} m", flush=True)

    accelerations = []
    for density in (0, 1.204):
        m = mujoco.MjModel.from_xml_string(
            f'<mujoco><option gravity="0 0 0" density="{density}" viscosity="0"/>'
            '<worldbody><body><freejoint/><inertial pos="0 0 0" mass="0.18" '
            'diaginertia="0.01 0.01 0.01"/><geom type="sphere" size="0.382" '
            'fluidshape="ellipsoid"/></body></worldbody></mujoco>')
        d = mujoco.MjData(m)
        d.xfrc_applied[1, 0] = .01
        mujoco.mj_forward(m, d)
        accelerations.append(float(d.qacc[0]))
    # Diagnostic, not an invariant: future MuJoCo may implement this term.
    print(f"MuJoCo {mujoco.__version__}: rest acceleration, density=0/1.204: "
          f"{accelerations}; potential-flow prediction "
          f"{.01/(.18+.5*1.204*4/3*math.pi*.382**3):.8f} m/s2", flush=True)
    print("PASS all review regressions (not a flight certification)", flush=True)


if __name__ == "__main__":
    main()
