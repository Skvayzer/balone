"""Mk2: mass budget, buoyancy, centre of mass and clearances."""
from __future__ import annotations

import math

import cadquery as cq
from cadquery import Vector
from OCP.BRepExtrema import BRepExtrema_DistShapeShape

import cad.mk3.model as V
from cad.mk3.params import V3 as Q


def dist(a, b):
    d = BRepExtrema_DistShapeShape(a.wrapped, b.wrapped)
    d.Perform()
    return d.Value()


def report():
    bodies = V.build_v3()
    L = []
    w = L.append
    w("=" * 74)
    w("BALONE Mk3 (upgraded, styled) - model check")
    w("=" * 74)

    groups = {
        "Envelope":    ["envelope_"],
        "Head cap":    ["head_cap", "crown_"],
        "Face":        ["visor_", "pixel_screen", "px_", "camera_"],
        "Flaps":       ["flap_"],
        "Gondola":     ["gondola", "accent", "speaker_grille", "misc"],
        "Propulsion":  ["motor_", "prop_", "esc_", "guard_", "arm_", "motor_pod"],
        "Electronics": ["board_", "battery", "amp", "speaker", "wiring", "misc"],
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
    env = sum(b.mass for b in bodies if b.name.startswith("envelope_"))
    ball = sum(b.mass for b in bodies if b.name.startswith("ballast"))
    w("-" * 74)
    w(f"  {'Flying mass':14s} {tot - ball:7.2f} g   (Mk1 62.9 g, Mk2 73.8 g)")
    w(f"  {'With ballast':14s} {tot:7.2f} g")

    vol = V.dome_volume()
    lo, hi = Q["helium_g_per_l"]
    w("\nBUOYANCY\n" + "-" * 74)
    w(f"  Envelope volume               {vol:7.2f} L   "
      f"({V.dome_area():.2f} m2 of film; a sphere of this volume would be "
      f"{2*(vol*1e6*3/(4*math.pi))**(1/3)/1000:.2f} m across)")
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

    w("\nRUNTIME\n" + "-" * 74)
    wh = 2.0 * 3.7 / 1000.0 * 1000       # 2000 mAh at 1S nominal 3.7 V, Wh
    for p_w, label in ((2.5, "quiet hover, face idle"), (3.0, "talking, face animating"),
                       (4.5, "all three thrusters working")):
        w(f"  {label:34s} {wh*0.85/p_w*60:5.0f} min at {p_w:.1f} W")
    w("  (1S 2000 mAh = 7.4 Wh, 85 percent usable)")

    w("\nPROPULSION (three 90 mm props, tilted "
      f"{Q['thr_tilt']:.0f} deg below horizontal)\n" + "-" * 74)
    rho, Ad = 1.2, math.pi * (Q["prop_d"] / 2000) ** 2
    front = math.pi * (V.A / 1000) ** 2 * 0.5          # frontal area of the envelope
    for v in Q["cruise_v"]:
        drag = 0.5 * rho * Q["drag_cd"] * front * v * v
        need = drag / math.cos(math.radians(Q["thr_tilt"]))
        per = need / Q["thr_n"]
        vi = math.sqrt(max(per, 1e-9) / (2 * rho * Ad))
        w(f"  cruise {v:.1f} m/s   drag {drag*1000/9.81:5.2f} gf   "
          f"thrust/prop {per*1000/9.81:5.2f} gf   induced vel {vi:4.2f} m/s")
    rpm = 3000.0
    tip = math.pi * (Q["prop_d"] / 1000) * rpm / 60
    tip46 = math.pi * 0.046 * 30000 / 60
    w(f"  tip speed at {rpm:.0f} rpm        {tip:5.1f} m/s")
    w(f"  Mk1's 46 mm at 30000 rpm   {tip46:5.1f} m/s   "
      f"-> {20*math.log10(tip46/tip):.0f} dB more by the v^6 noise law")
    w("  props stop while the robot listens, so fan noise never masks speech")

    w("\nCLEARANCES\n" + "-" * 74)
    skin = V.envelope()
    r = Q["prop_d"] / 2
    discs = {}
    for i in range(3):
        hub, ex, ey, ez = V.thruster_frame(i)
        d = cq.Workplane("XY").circle(r).extrude(1).val()
        discs[f"prop_{i}"] = V.place(d, hub + ez * (Q["motor_l"] + 8), ex, ey, ez)
    ok = True
    for name, d in discs.items():
        ds = dist(d, skin)
        ok &= ds >= 20
        w(f"  {name:10s} -> envelope skin {ds:6.1f} mm   {'ok' if ds >= 20 else 'FAIL'}")
    w(f"  prop tip to guard ring    {Q['guard_gap']:6.1f} mm   (wire ring, not a duct)")
    w(f"  prop diameter             {Q['prop_d']:6.1f} mm   "
      f"(Mk1/Mk2 46 mm: bigger and slower is quieter)")
    w(f"  {'PASS' if ok else 'CHECK'}: propeller clearances")

    bbs = [b.shape.BoundingBox() for b in bodies]
    bb = type("BB", (), {})()
    bb.xmin = min(x.xmin for x in bbs); bb.xmax = max(x.xmax for x in bbs)
    bb.ymin = min(x.ymin for x in bbs); bb.ymax = max(x.ymax for x in bbs)
    bb.zmin = min(x.zmin for x in bbs); bb.zmax = max(x.zmax for x in bbs)
    bb.xlen = bb.xmax - bb.xmin; bb.ylen = bb.ymax - bb.ymin; bb.zlen = bb.zmax - bb.zmin
    w("\nOVERALL ENVELOPE\n" + "-" * 74)
    w(f"  bounding box  X {bb.xmin:7.1f} .. {bb.xmax:7.1f}   ({bb.xlen:6.1f} mm)")
    w(f"                Y {bb.ymin:7.1f} .. {bb.ymax:7.1f}   ({bb.ylen:6.1f} mm)")
    w(f"                Z {bb.zmin:7.1f} .. {bb.zmax:7.1f}   ({bb.zlen:6.1f} mm)")
    w(f"  head {2*V.A:.0f} wide x {V.C:.0f} tall (2.00:1 hemisphere), "
      f"{len(bodies)} bodies")
    w(f"  pixel face  {Q['matrix_cols']} x {Q['matrix_rows']} at {Q['matrix_pitch']} mm "
      f"= {Q['matrix_cols']*Q['matrix_pitch']:.0f} x {Q['matrix_rows']*Q['matrix_pitch']:.0f} mm, "
      f"{Q['matrix_cols']*Q['matrix_rows']} pixels")
    w("")
    return "\n".join(L)


if __name__ == "__main__":
    t = report()
    print(t)
    open("outputs/checks/check_report_v3.txt", "w").write(t + "\n")
