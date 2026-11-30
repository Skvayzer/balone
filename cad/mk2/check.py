"""Mk2: mass budget, buoyancy, centre of mass and clearances."""
from __future__ import annotations

import math

import cadquery as cq
from cadquery import Vector
from OCP.BRepExtrema import BRepExtrema_DistShapeShape

import cad.mk2.model as V
from cad.mk2.params import V2 as Q


def dist(a, b):
    d = BRepExtrema_DistShapeShape(a.wrapped, b.wrapped)
    d.Perform()
    return d.Value()


def report():
    bodies = V.build_v2()
    L, w = [], None
    w = L.append
    w("=" * 74)
    w("BALONE Mk2 (styled variant) - model check")
    w("=" * 74)

    groups = {
        "Envelope":    ["dome"],
        "Top plate":   ["top_", "crown_"],
        "Face":        ["visor_", "eye_bar", "led_", "mouth_dot", "camera_"],
        "Ears":        ["ear_"],
        "Fairing":     ["collar", "core", "accent", "lower_ring", "speaker_grille",
                        "nozzle", "pod", "misc"],
        "Thrusters":   ["motor_", "prop_"],
        "Electronics": ["board_", "battery", "amp", "speaker", "driver", "wiring"],
        "Ballast":     ["ballast"],
    }
    w("\nMASS BUDGET\n" + "-" * 74)
    seen = set()
    for g, pats in groups.items():
        m = 0.0
        for b in bodies:
            if b.name not in seen and any(b.name.startswith(p) for p in pats):
                m += b.mass
                seen.add(b.name)
        w(f"  {g:14s} {m:7.2f} g")
    rest = sum(b.mass for b in bodies if b.name not in seen)
    if rest:
        w(f"  {'Other':14s} {rest:7.2f} g")
    tot = sum(b.mass for b in bodies)
    env = sum(b.mass for b in bodies if b.name == "dome")
    ball = sum(b.mass for b in bodies if b.name.startswith("ballast"))
    w("-" * 74)
    w(f"  {'Flying mass':14s} {tot - ball:7.2f} g   (Mk1: 62.90 g)")
    w(f"  {'With ballast':14s} {tot:7.2f} g")

    vol = V.dome_volume()
    lo, hi = Q["helium_g_per_l"]
    w("\nBUOYANCY\n" + "-" * 74)
    w(f"  Envelope volume               {vol:7.2f} L   (Mk1: 84.5 L)")
    w(f"  Gross lift (He {lo:.2f}-{hi:.2f} g/L)   {vol*lo:7.2f} - {vol*hi:.2f} g")
    w(f"  Net lift before ballast       {vol*lo - (tot-ball):7.2f} - {vol*hi - (tot-ball):.2f} g")
    w(f"  Ballast modelled              {ball:7.2f} g")
    w(f"  Net buoyancy                  {vol*lo - tot:7.2f} - {vol*hi - tot:.2f} g"
      f"   [target +{Q['net_buoyancy_tgt']:.0f} g]")
    w(f"  Ballast window for +3 g       {vol*lo-(tot-ball)-3:.1f} g (poor He) "
      f"to {vol*hi-(tot-ball)-3:.1f} g (pure He)")

    mom = Vector(0, 0, 0)
    for b in bodies:
        if b.mass:
            mom = mom + b.shape.Center() * b.mass
    com = mom * (1.0 / tot)
    w("\nCENTRE OF MASS\n" + "-" * 74)
    w(f"  CoM                           x={com.x:+7.2f}  y={com.y:+7.2f}  z={com.z:+7.2f} mm")
    w(f"  Offset from the vertical axis  {math.hypot(com.x, com.y):7.2f} mm")
    cb = V.envelope().Center()                 # buoyancy acts at the volume centroid
    lever = cb.z - com.z
    tilt = math.degrees(math.atan2(-(com.x - cb.x), lever))
    w(f"  Centre of buoyancy             z={cb.z:+7.2f} mm (envelope volume centroid)")
    w(f"  Righting lever (CB - CoM)      {lever:7.2f} mm")
    w(f"  Hang attitude                  {abs(tilt):7.2f} deg "
      f"{'nose up' if tilt > 0 else 'nose down'}")
    nb = [b for b in bodies if not b.name.startswith("ballast")]
    m0 = sum(b.mass for b in nb)
    x0 = sum(b.mass * b.shape.Center().x for b in nb) / m0
    w(f"  Without the trim ballast      x={x0:+7.2f} mm  -> "
      f"{abs(math.degrees(math.atan2(-(x0 - cb.x), cb.z - com.z))):.1f} deg")
    w(f"  {'PASS' if math.hypot(com.x, com.y) < 10 else 'CHECK'}: CoM on the vertical axis")

    w("\nCLEARANCES\n" + "-" * 74)
    skin = next(b.shape for b in bodies if b.name == "dome")
    r = Q["prop_d"] / 2
    discs = {
        "prop_v": cq.Workplane("XY", origin=(0, 0, Q["noz_z1"] - 26)).circle(r).extrude(1).val(),
    }
    for sgn, s in ((+1, "l"), (-1, "r")):
        discs[f"prop_h_{s}"] = (cq.Workplane("YZ",
                                origin=(Q["pod_x0"] + 20, sgn * Q["pod_y"], Q["pod_z"]))
                               .circle(r).extrude(1).val())
    ok = True
    for name, d in discs.items():
        ds = dist(d, skin)
        ok &= ds >= 20
        w(f"  {name:10s} -> envelope skin {ds:6.1f} mm   {'ok' if ds >= 20 else 'FAIL'}")
    w(f"  prop tip to duct wall     {(Q['noz_bore'] - Q['prop_d']) / 2:6.1f} mm "
      f"(ducts replace the Mk1 guard rings)")
    w(f"  pod tip to duct wall      {(Q['pod_bore'] - Q['prop_d']) / 2:6.1f} mm")
    w(f"  {'PASS' if ok else 'CHECK'}: propeller clearances")

    comp = cq.Compound.makeCompound([b.shape for b in bodies])
    bb = comp.BoundingBox()
    w("\nOVERALL ENVELOPE\n" + "-" * 74)
    w(f"  bounding box  X {bb.xmin:7.1f} .. {bb.xmax:7.1f}   ({bb.xlen:6.1f} mm)")
    w(f"                Y {bb.ymin:7.1f} .. {bb.ymax:7.1f}   ({bb.ylen:6.1f} mm)")
    w(f"                Z {bb.zmin:7.1f} .. {bb.zmax:7.1f}   ({bb.zlen:6.1f} mm)")
    w(f"  cap {2*V.A:.0f} wide x {V.C - Q['tuck_z']:.0f} tall, {len(bodies)} bodies")
    w("")
    return "\n".join(L)


if __name__ == "__main__":
    t = report()
    print(t)
    open("outputs/checks/check_report_v2.txt", "w").write(t + "\n")
