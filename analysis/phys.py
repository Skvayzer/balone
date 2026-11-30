"""Phase 1 - requirements, flight physics and thruster-layout controllability.

Writes docs/reports/01_physics_and_control.md.  Everything is computed from the Mk4
geometry (balone_v4) and first principles; where a number is an estimate it says so.
"""
from __future__ import annotations

import math
import os
import sys

import numpy as np
from scipy.optimize import linprog

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import cad.mk4.model as V4                                   # noqa: E402
from cad.mk4.params import V4 as Q                     # noqa: E402

G = 9.81
RHO_AIR = 1.204          # kg/m3 at 20 C, 1013 hPa
RHO_HE = 0.1664
T0 = 293.15

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "docs", "reports")
os.makedirs(OUT, exist_ok=True)
gf = lambda newton: newton * 1000.0 / G


# --------------------------------------------------------------------------
# 1. lift, thermal drift, permeation
# --------------------------------------------------------------------------
def lift_section(md):
    V = V4.volume_l() / 1000.0                          # m3
    A = V4.area_m2()
    R = V4.A / 1000.0
    m_fly = sum(b.mass for b in V4.build_v4() if not b.name.startswith("ballast")) / 1000.0
    md.append("## 1. Lift budget\n")
    md.append(f"Envelope: {V*1000:.0f} L, {A:.2f} m2 film, head radius {R*1000:.0f} mm.\n")
    md.append("| Helium purity | lift / L | gross lift | net before ballast |\n|---|---|---|---|")
    for purity in (1.00, 0.97, 0.95, 0.90):
        rho_gas = purity * RHO_HE + (1 - purity) * RHO_AIR
        lpl = (RHO_AIR - rho_gas)                        # g/L numerically = kg/m3
        gross = lpl * V * 1000
        md.append(f"| {purity*100:.0f} % | {lpl:.3f} g/L | {gross:.1f} g | {gross - m_fly*1000:+.1f} g |")
    md.append("\nPurity is the helium mole/volume fraction, with air as the contaminant. "
              "These values assume 20 C, 1013 hPa and negligible overpressure. "
              "Use the measured fill purity/volume; budget to the configured conservative "
              f"{Q['helium_g_per_l'][0]:.2f} g/L and trim ballast on the day.\n")

    # thermal: superpressure (taut) vs zero-pressure (slack)
    gross95 = 0.95 * V * 1000
    md.append("### Temperature and pressure\n")
    md.append("Two regimes, and the envelope has to be deliberately placed in one of them:\n")
    md.append("* **Slack (zero-pressure) envelope** - gas expands with the room, air density falls "
              "in step, and lift `m_He (M_air/M_He - 1)` does not change. Room temperature and "
              "weather cancel out for constant composition and equal gas/air temperature, "
              "until a volume limit is reached. The envelope sags when cold.")
    dT = 4.0
    dl_taut = RHO_AIR * V * 1000 * dT / T0
    md.append(f"* **Taut (superpressure) envelope** - volume is fixed, so a {dT:.0f} K room swing "
              f"changes lift by about +/-{dl_taut:.1f} g (warming reduces lift), and a 10 hPa weather change by "
              f"+/-{RHO_AIR*V*1000*10/1013:.1f} g.")
    md.append(f"* **Superheat** (lamp or sun warming the gas above room air) adds "
              f"{RHO_AIR*V*1000/T0:.2f} g of lift per kelvin only while the gas can expand at "
              "ambient pressure. At fixed volume and sealed gas mass, gas-only heating changes "
              f"lift by zero and raises pressure about {101325/T0:.0f} Pa/K.\n")
    md.append("Just-taut filling has little expansion reserve. Establish allowable pressure "
              "and temperature range from seam tests; a thruster cannot relieve overpressure.\n")

    # permeation - estimate
    perm = 0.8   # %/day, estimate for 12 um metallized PET at this surface/volume
    md.append("### Helium loss\n")
    md.append(f"Assumed [E], not a film specification: {perm:.1f} %/day loss of lift in a "
              f"slack, shrinking envelope, about {gross95*perm/100:.1f} g/day. Helium loss, "
              "air ingress and seam/valve leaks need separate measurements. A taut envelope "
              "can initially lose gas mass without losing volume. Log temperature, pressure, "
              "dimensions and net lift over 72 h before setting a top-up schedule.\n")
    return V, A, R, m_fly


# --------------------------------------------------------------------------
# 2. drag, thrust, added mass, response
# --------------------------------------------------------------------------
def response_time(force, mass, drag_k, speed):
    """Exact rest-to-speed time for m*dv/dt = force - drag_k*v**2."""
    vt = math.sqrt(force / drag_k)
    if speed >= vt:
        return math.inf
    return mass * vt / force * math.atanh(speed / vt)


def dynamics_section(md, V, R, m_fly):
    Cd = Q["drag_cd"]                                    # [E], measure Cd*A
    A_front = V4.frontal_area_m2()                        # envelope projection only
    m_add = 0.5 * RHO_AIR * V                            # [E] equivalent-sphere surrogate
    # At +3 g trim, total airborne mass INCLUDES ballast and enclosed gas.
    m_airborne = RHO_AIR * V - Q["net_buoyancy_tgt"] / 1000
    m_eff = m_airborne + m_add
    drag_k = 0.5 * RHO_AIR * Cd * A_front
    md.append("## 2. Drag, thrust and response\n")
    md.append(f"Envelope frontal area {A_front:.3f} m2; Cd {Cd} [E], excluding appendages. "
              f"Dry mass {m_fly*1000:.1f} g; at +{Q['net_buoyancy_tgt']:.0f} g trim the total "
              f"airborne mass is {m_airborne*1000:.1f} g including gas and ballast. "
              f"Equivalent-sphere added mass {m_add*1000:.0f} g gives a provisional horizontal "
              f"effective mass of {m_eff*1000:.0f} g. The two-lobe body needs a measured/tensor "
              "model; this is not a yaw inertia or an all-axis result.\n")
    md.append("| speed | drag | note |\n|---|---|---|")
    for v, note in ((0.15, "slow drift"), (0.30, "typical HVAC draft / indoor cruise"),
                    (0.50, "brisk cruise"), (0.80, "upper limit near people")):
        D = 0.5 * RHO_AIR * Cd * A_front * v * v
        md.append(f"| {v:.2f} m/s | {gf(D):.2f} gf | {note} |")
    md.append("")
    md.append(f"Holding station in a 0.3 m/s draft needs {gf(drag_k*0.3**2):.2f} gf "
              "for this envelope-only drag estimate. For constant thrust from rest, "
              "`v = vt*tanh(F*t/(m*vt))`; terminal speed is approached asymptotically.\n")
    md.append("| thrust | 0 to 0.5 m/s | terminal speed | time to 63 % of terminal |\n|---|---|---|---|")
    for T in (0.5, 1.5, 3.0, 5.0):
        F = T * G / 1000
        vt = math.sqrt(2 * F / (RHO_AIR * Cd * A_front))
        t05 = response_time(F, m_eff, drag_k, 0.5)
        t63 = response_time(F, m_eff, drag_k, 0.63 * vt)
        reach = "unreachable" if math.isinf(t05) else f"{t05:.1f} s"
        md.append(f"| {T:.1f} gf | {reach} | {vt:.2f} m/s | {t63:.1f} s |")
    md.append(f"\nA 0.5 m/s draft requires {gf(drag_k*0.5**2):.2f} gf; with 25 % reserve "
              f"the provisional requirement is {gf(1.25*drag_k*0.5**2):.2f} gf in every "
              "horizontal direction at zero yaw torque. Verify simultaneous yaw/translation "
              "under measured asymmetric forward/reverse limits.\n")

    # vertical and yaw
    I_z = 0.0078  # [E] current XML dry inertia, not independently validated
    tau_yaw = 4 * (math.pi / 2) / 9.0 * I_z
    md.append("### Vertical and yaw\n")
    md.append("* Vertical: +3 gf trim + 5 gf magnet requires **more than 8 gf down** to "
              "unlatch, or more than 11 gf with +3 gf thermal allowance, before acceleration "
              "margin. Measure the dock's net retention including pogo springs. A 7 gf prop "
              "cannot meet that load; reduce retention or resize after testing. Reverse 65 % "
              "of 7 gf is only 4.55 gf up (plus buoyancy), not 6 gf actuator authority.")
    md.append(f"* Yaw: a rest-to-rest 90 deg turn in 3 s with I_z ~ {I_z*1e3:.1f} g m2 [E] "
              f"needs {tau_yaw*1e3:.1f} mN m - about {gf(tau_yaw/0.28):.1f} gf tangential on a "
              f"0.28 m arm, before rotational drag. This uses `M = 4*I*angle/time**2` "
              "with acceleration then braking. Axisymmetric potential flow does not add yaw "
              "inertia just because it adds translational mass.\n")

    # pendulum
    md.append("### Pendulum\n")
    md.append("CB above CoM gives passive restoring stiffness `K = B*h`; the small-angle "
              "period is `2*pi*sqrt(I_eff/(B*h))`. Use consistent gas-inclusive mass, CoM "
              "and roll/pitch inertia, including fluid coupling. A point-pendulum estimate "
              "does not establish the asserted 1.1 s mode. Measure free decay and forced "
              "response; filter commands and monitor tilt before deciding whether passive "
              "stability alone suffices.\n")
    return A_front, Cd, m_eff


# --------------------------------------------------------------------------
# 3. controllability of thruster layouts
# --------------------------------------------------------------------------
def unit(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def ring(n, r, z, tilt_deg, toe_deg, az0=0.0):
    """n thrusters on a ring: axis tilted below horizontal and toed tangentially."""
    out = []
    for i in range(n):
        a = math.radians(az0 + 360.0 / n * i)
        p = np.array([r * math.cos(a), r * math.sin(a), z])
        rad = np.array([math.cos(a), math.sin(a), 0.0])
        tan = np.array([-math.sin(a), math.cos(a), 0.0])
        t, k = math.radians(tilt_deg), math.radians(toe_deg)
        d = math.cos(t) * (math.cos(k) * rad + math.sin(k) * tan) + np.array([0, 0, -math.sin(t)])
        out.append((p, unit(d)))
    return out


LAYOUTS = {
    "L1  Mk3 / first Mk4 drawing: 3 radial, tilted 20": ring(3, 0.284, -0.255, 20, 0),
    "L2  3 tilted 20 + toed 35, + 1 vertical": ring(3, 0.284, -0.255, 20, 35)
        + [(np.array([0, 0, -0.47]), np.array([0, 0, 1.0]))],
    "L3  classic blimp: 2 pushers + vertical + lateral": [
        (np.array([-0.05, 0.26, -0.20]), np.array([1.0, 0, 0])),
        (np.array([-0.05, -0.26, -0.20]), np.array([1.0, 0, 0])),
        (np.array([0, 0, -0.47]), np.array([0, 0, 1.0])),
        (np.array([-0.30, 0, -0.30]), np.array([0, 1.0, 0]))],
    "L4  quad: 4 at 90, tilted 20, same toe 30": ring(4, 0.284, -0.255, 20, 30, az0=45),
    "L4b quad: 4 at 90, tilted 20, alternating toe": [
        (p, d) for i, (p, d) in enumerate(ring(4, 0.284, -0.255, 20, 30, az0=45))
        if i % 2 == 0] + [
        (p, d) for i, (p, d) in enumerate(ring(4, 0.284, -0.255, 20, -30, az0=45))
        if i % 2 == 1],
    "L5  omni: 3 tangential horizontal + 1 vertical":
        ring(Q["thr_n"], Q["thr_r"]/1000, Q["thr_z"]/1000, 0, 90, Q["thr_az0"])
        + [(np.array([Q["gond_x"]/1000, 0, Q["vert_z"]/1000]), np.array([0, 0, -1.0]))],
    "L6  3 tangential-toed 45, tilted 25 (no 4th)": ring(3, 0.284, -0.255, 25, 45),
}
LSCALE = 0.28          # m, to put torque on the same footing as force in the condition number


def Bmat(layout):
    cols = []
    for p, d in layout:
        cols.append([d[0], d[1], d[2], np.cross(p, d)[2] / LSCALE])
    return np.array(cols).T                               # 4 x n


def authority(B, tmax, bidir=True):
    """Max achievable pure wrench along each axis, with every other axis zero."""
    n = B.shape[1]
    lo = -tmax if bidir else 0.0
    res = []
    for k in range(4):
        e = np.zeros(4); e[k] = 1.0
        # variables: u (n), alpha ; maximise alpha
        c = np.zeros(n + 1); c[-1] = -1.0
        Aeq = np.hstack([B, -e[:, None]])
        beq = np.zeros(4)
        bounds = [(lo, tmax)] * n + [(0, None)]
        r = linprog(c, A_eq=Aeq, b_eq=beq, bounds=bounds, method="highs")
        res.append(r.x[-1] if r.success else 0.0)
    return res


def control_section(md):
    md.append("## 3. Can it go anywhere?  Thruster-layout controllability\n")
    md.append("Roll and pitch are held by the pendulum, so the controller has to command four "
              "things: Fx, Fy, Fz and yaw torque Mz. Each fixed propeller is one input. The "
              "table gives, for each layout, the rank of the allocation matrix, its condition "
              "number (lower = inputs pull in more independent directions), and the largest "
              "*pure* force or torque achievable on each axis with every other axis held at zero, "
              "for 3 gf per motor, bidirectional ESCs.\n")
    md.append("| layout | motors | rank | cond | Fx | Fy | Fz up | Fz down | Mz |\n"
              "|---|---|---|---|---|---|---|---|---|")
    tmax = 3.0 * G / 1000
    best = None
    for name, lay in LAYOUTS.items():
        B = Bmat(lay)
        s = np.linalg.svd(B, compute_uv=False)
        rank = int((s > 1e-9).sum())
        cond = s[0] / s[-1] if rank == 4 else float("inf")
        fx, fy, fz, mz = authority(B, tmax)
        # downward authority: maximise -Fz
        Bn = B.copy(); Bn[2] *= -1
        fzd = authority(Bn, tmax)[2]
        row = (f"| {name} | {B.shape[1]} | {rank} | {cond:.1f} | {gf(fx):.1f} gf | "
               f"{gf(fy):.1f} gf | {gf(fz):.1f} gf | {gf(fzd):.1f} gf | "
               f"{mz*LSCALE*1e3:.1f} mN m |")
        md.append(row)
        if rank == 4 and (best is None or cond < best[1]):
            best = (name, cond)
    md.append("")
    md.append("Reading the table:\n")
    md.append("* **L1, the layout first drawn for Mk3 and Mk4, cannot yaw at all.** Radial thrust lines pass "
              "through the vertical axis, so no combination of the three produces a torque. It "
              "can climb/descend without translating with equal commands. Three motors give three degrees of "
              "freedom; we need four.")
    md.append("* L6 shows that toeing the three props buys yaw but still leaves one axis coupled "
              "- rank 3 with three inputs, whatever the angles.")
    md.append("* **A fourth actuator is required.** Of the four-motor layouts, the omni "
              "arrangement (L5: three horizontal props mounted tangentially on the waist ring at "
              "120 deg, plus one vertical prop under the gondola) has a well-conditioned "
              "allocation: horizontal force and yaw come from the ring, vertical from the fourth, "
              "with no coupling and no wasted thrust in the tilt. L3, the classic blimp layout, "
              "is almost as good and keeps the propellers further from each other's wake.")
    md.append("* The symmetric quad (L4) is a trap: with every prop toed the same way, 'all four "
              "together' produces climb *and* yaw at once, so one of them is lost - rank 3 from "
              "four motors. Alternating the toe (L4b) fixes it, but every axis then spends thrust "
              "fighting the tilt.\n")
    md.append("**Decision: L5.** Three tangential propellers on the waist ring at 120 deg "
              "(each pointing along the ring, alternating sense is *not* needed - any direction "
              "is reachable because the ESCs reverse), and one vertical propeller on the gondola "
              "floor pushing down, bidirectional. Bench-size the props for the drag and dock "
              "loads above; the symmetric 3 gf table is a layout comparison only. The waist ring hides them under the lobe, so the "
              "silhouette stays Snowball's.\n")
    md.append("Mixing: `u = B^+ w` with saturation handled by scaling the horizontal pair and "
              "the yaw demand together; the vertical axis is decoupled and runs its own loop. "
              "The simulation in Phase 3 uses exactly this.\n")
    return best


# --------------------------------------------------------------------------
# 4. requirements summary
# --------------------------------------------------------------------------
def requirements(md):
    md.append("## 4. Requirements that fall out of this\n")
    rows = [
        ("Net buoyancy at rest", "+3 g, trimmed with ballast after filling"),
        ("Helium", f"measure purity; conservative design lift {Q['helium_g_per_l'][0]:.2f} g/L"),
        ("Envelope", "verified heat-sealable coated film; qualify pressure, leakage and fill reserve"),
        ("Horizontal authority", "at least 1.25 * measured drag at 0.5 m/s, every heading; see dynamics"),
        ("Vertical authority", "> 8 gf down nominal dock load; > 11 gf with thermal allowance, or reduce retention"),
        ("Yaw authority", ">= 5.45 mN m before drag for 90 deg rest-to-rest in 3 s at I_z=0.0078 [E]"),
        ("Actuators", "4 propellers: 3 tangential on the waist ring, 1 vertical under the gondola"),
        ("Per-prop thrust", "measure both directions; 65 % reverse is an assumption, not a prop specification"),
        ("Vertical prop sense", "efficient direction pushes DOWN (prop blows up): holding altitude "
                                "at +3 g trim already needs 3 gf down, descent needs 6; climbing is free"),
        ("Noise", "<= 35 dBA at 1 m for the complete installed drive; motor-off listening permits drift"),
        ("Loop rate", "50 Hz local control starting point; validate sensor latency, reversal and pendulum modes"),
        ("Sensing", "IMU (yaw rate, pendulum), barometer or downward ToF (height), camera on the server (position)"),
        ("Runtime", ">= 2 h hovering with the face on"),
    ]
    md.append("| requirement | value |\n|---|---|")
    for k, v in rows:
        md.append(f"| {k} | {v} |")
    md.append("")


def main():
    md = ["# Balone - physics envelope and control layout\n",
          "_Phase 1 of the engineering pass. Generated by `analysis/phys.py` from the Mk4 geometry._\n"]
    V, A, R, m_fly = lift_section(md)
    dynamics_section(md, V, R, m_fly)
    control_section(md)
    requirements(md)
    path = os.path.join(OUT, "01_physics_and_control.md")
    open(path, "w").write("\n".join(md) + "\n")
    print("\n".join(md))
    print(f"\nwrote {path}")


if __name__ == "__main__":
    main()
