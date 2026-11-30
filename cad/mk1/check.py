"""Mass budget, centre of mass, buoyancy trim and clearance checks."""
from __future__ import annotations

import math

import cadquery as cq
from cadquery import Vector
from OCP.BRepExtrema import BRepExtrema_DistShapeShape

import cad.mk1.model as M
from cad.mk1.params import P


def dist(a: cq.Shape, b: cq.Shape) -> float:
    d = BRepExtrema_DistShapeShape(a.wrapped, b.wrapped)
    d.Perform()
    return d.Value()


def mass_table(bodies):
    tot = sum(b.mass for b in bodies)
    mom = Vector(0, 0, 0)
    for b in bodies:
        if b.mass:
            mom = mom + b.shape.Center() * b.mass
    com = mom * (1.0 / tot)
    return tot, com


def prop_discs():
    """Thin discs swept by the three propellers, used for the clearance checks."""
    r = P["prop_d"] / 2
    back = P["motor_l"] / 2 + 3.0
    out = {}
    for sgn, side in ((+1, "l"), (-1, "r")):
        d = (cq.Workplane("YZ", origin=(P["thr_x"] - back, sgn * P["thr_y"], P["thr_z"]))
             .circle(r).extrude(1.0).val())
        out[f"prop_h_{side}"] = d
    out["prop_v"] = (cq.Workplane("XY", origin=(P["vthr_x"], 0, P["vthr_z"]))
                     .circle(r).extrude(1.0).val())
    return out


def report():
    bodies = M.build_robot()
    lines = []
    w = lines.append

    w("=" * 74)
    w("BALONE - model check")
    w("=" * 74)

    # ---- mass budget -----------------------------------------------------
    w("\nMASS BUDGET (target from the spec in brackets)\n" + "-" * 74)
    groups = {
        "Envelope":    ["bell"],
        "Crown cap":   ["crown_"],
        "Face":        ["visor_", "led_", "eye_pill"],
        "Ears":        ["ear_"],
        "Gondola":     ["gondola", "camera", "speaker_grille"],
        "Electronics": ["board_", "battery", "amp_", "speaker", "motor_driver", "dock_wiring"],
        "Thrusters":   ["thruster_boom", "motor_h", "prop_h", "guard_h", "motor_mount",
                        "tail_rod", "motor_v", "prop_v", "guard_v"],
        "Tentacles":   ["tentacle_"],
        "Ballast":     ["ballast"],
    }
    seen = set()
    for g, pats in groups.items():
        m = 0.0
        for b in bodies:
            if b.name in seen:
                continue
            if any(b.name.startswith(p) for p in pats):
                m += b.mass
                seen.add(b.name)
        w(f"  {g:14s} {m:7.2f} g")
    rest = sum(b.mass for b in bodies if b.name not in seen)
    if rest:
        w(f"  {'Other':14s} {rest:7.2f} g")
    tot, com = mass_table(bodies)
    env = sum(b.mass for b in bodies if b.name.startswith("bell"))
    ball = sum(b.mass for b in bodies if b.name.startswith("ballast"))
    w("-" * 74)
    w(f"  {'Payload':14s} {tot - env - ball:7.2f} g   [spec: 45.3 g]")
    w(f"  {'Flying mass':14s} {tot - ball:7.2f} g   [spec: about 63 g, before ballast]")
    w(f"  {'With ballast':14s} {tot:7.2f} g")

    # ---- buoyancy --------------------------------------------------------
    vol_l = M.ellipsoid(M.A, M.C).Volume() / 1e6
    lo, hi = P["helium_g_per_l"]
    w("\nBUOYANCY\n" + "-" * 74)
    w(f"  Envelope volume               {vol_l:7.2f} L   [spec: 84.5 L]")
    w(f"  Gross lift (He {lo:.2f}-{hi:.2f} g/L)   {vol_l*lo:7.2f} - {vol_l*hi:.2f} g")
    w(f"  Net lift, no ballast          {vol_l*lo - (tot-ball):7.2f} - {vol_l*hi - (tot-ball):.2f} g")
    w(f"  Ballast modelled              {ball:7.2f} g")
    w(f"  Net buoyancy with ballast     {vol_l*lo - tot:7.2f} - {vol_l*hi - tot:.2f} g"
      f"   [target: +{P['net_buoyancy_tgt']:.0f} g]")
    need_lo = vol_l * lo - (tot - ball) - P["net_buoyancy_tgt"]
    need_hi = vol_l * hi - (tot - ball) - P["net_buoyancy_tgt"]
    w(f"  Ballast needed for +{P['net_buoyancy_tgt']:.0f} g        {need_lo:7.2f} g (poor He) "
      f"to {need_hi:.2f} g (pure He)")

    # ---- centre of mass --------------------------------------------------
    w("\nCENTRE OF MASS (origin = bell centre, +X forward)\n" + "-" * 74)
    w(f"  CoM                           x={com.x:+7.2f}  y={com.y:+7.2f}  z={com.z:+7.2f} mm")
    cb = M.ellipsoid(M.A, M.C).Center()                 # buoyancy acts at the volume centroid
    lever = cb.z - com.z
    tilt = math.degrees(math.atan2(-(com.x - cb.x), lever))
    w(f"  Offset from the vertical axis  {math.hypot(com.x, com.y):7.2f} mm")
    w(f"  Centre of buoyancy             z={cb.z:+7.2f} mm (envelope volume centroid)")
    w(f"  Righting lever (CB - CoM)      {lever:7.2f} mm")
    w(f"  Hang attitude                  {abs(tilt):7.2f} deg "
      f"{'nose up' if tilt > 0 else 'nose down'}")
    no_b = [b for b in bodies if not b.name.startswith("ballast")]
    t0, c0 = mass_table(no_b)
    t_no = math.degrees(math.atan2(-(c0.x - cb.x), cb.z - c0.z))
    w(f"  Without the trim ballast      x={c0.x:+7.2f} mm  -> {abs(t_no):.2f} deg "
      f"{'nose up' if t_no > 0 else 'nose down'}")
    w(f"  {'PASS' if math.hypot(com.x, com.y) < 10 else 'CHECK'}: CoM within 10 mm of the vertical axis through the bell centre")

    # ---- clearances ------------------------------------------------------
    w("\nCLEARANCES (prop discs vs skin and tentacles; spec: 20 mm)\n" + "-" * 74)
    bell = next(b.shape for b in bodies if b.name == "bell")
    tents = [b.shape for b in bodies if b.name.startswith("tentacle_")]
    ok = True
    for name, disc in prop_discs().items():
        ds = dist(disc, bell)
        dt = min(dist(disc, t) for t in tents)
        bad = ds < 20 or dt < 20
        ok &= not bad
        w(f"  {name:10s} -> skin {ds:6.1f} mm   -> nearest tentacle {dt:6.1f} mm"
          f"   {'FAIL' if bad else 'ok'}")
    edge = abs(P["vthr_x"]) - M.A
    w(f"  vertical prop centre is {edge:.0f} mm outside the bell edge "
      f"(prop rim {abs(P['vthr_x']) - P['prop_d']/2 - M.A:+.0f} mm)   "
      f"{'ok' if edge > 0 else 'FAIL'}")
    w(f"  {'PASS' if ok and edge > 0 else 'CHECK'}: propeller clearances")

    # ---- overall size ----------------------------------------------------
    comp = cq.Compound.makeCompound([b.shape for b in bodies])
    bb = comp.BoundingBox()
    w("\nOVERALL ENVELOPE\n" + "-" * 74)
    w(f"  bounding box  X {bb.xmin:7.1f} .. {bb.xmax:7.1f}   ({bb.xlen:6.1f} mm)")
    w(f"                Y {bb.ymin:7.1f} .. {bb.ymax:7.1f}   ({bb.ylen:6.1f} mm)")
    w(f"                Z {bb.zmin:7.1f} .. {bb.zmax:7.1f}   ({bb.zlen:6.1f} mm)")
    w(f"  bell 580 x 580 x 480, {len(bodies)} bodies")
    w("")
    return "\n".join(lines)


if __name__ == "__main__":
    txt = report()
    print(txt)
    open("outputs/checks/check_report.txt", "w").write(txt + "\n")
