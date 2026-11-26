"""Mk4: the flight check.

Every structural mass is derived here from an area times an areal density or an
off-the-shelf part mass, so the numbers can be argued with rather than trusted.
"""
from __future__ import annotations

import math

import cadquery as cq
from cadquery import Vector
from OCP.BRepExtrema import BRepExtrema_DistShapeShape

import cad.mk4.model as V
from cad.mk4.params import V4 as Q, AREAL, PARTS, PROVENANCE, ENVELOPE_FILM, ENVELOPE_PROVENANCE


def dist(a, b):
    d = BRepExtrema_DistShapeShape(a.wrapped, b.wrapped)
    d.Perform()
    return d.Value()


def report():
    bodies = V.build_v4()
    L = []
    w = L.append
    w("=" * 78)
    w("FLOATY Mk4 (flyable) - model check")
    w("=" * 78)

    # ---- where every gram comes from ------------------------------------
    back, film, leds, wire = V.face_masses()
    n_px = Q["matrix_cols"] * Q["matrix_rows"]
    P = PROVENANCE
    nm = Q["thr_n"] + 1                                   # three ring props + one vertical
    rows = [
        ("Envelope film", f"{V.area_m2():.2f} m2 x {AREAL[ENVELOPE_FILM]:.1f} g/m2 x "
                          f"{Q['seam_factor']:.2f} seams ({ENVELOPE_FILM})", V.envelope_mass(),
         ENVELOPE_PROVENANCE[ENVELOPE_FILM] + "/C"),
        ("Visor backing", f"{V.visor_area_m2()*1e4:.0f} cm2 of 2 mm Depron", back, "C"),
        ("Visor film", f"{V.visor_area_m2()*1e4:.0f} cm2 of 50 um smoked PET", film, "C"),
        ("Face LEDs", f"{n_px} x WS2812B-2020 at {PARTS['led']*1000:.0f} mg", leds, P["led"]),
        ("Face harness", "34 AWG grid + connectors", wire, "C/E"),
        ("Fins (2)", "25 um film over a 1 mm carbon spar", 2 * V.fin_mass(), "C"),
        ("Fin servos (2)", f"AGF C017CLS, {PARTS['servo']:.1f} g each", 2 * PARTS["servo"], P["servo"]),
        ("Waist ring", f"{2*math.pi*Q['ring_r']/1000:.2f} m of 1 mm carbon + collar", V.ring_mass(), "C"),
        ("Gondola tray", f"{Q['gond_l']:.0f} x {Q['gond_w']:.0f} x {Q['gond_h']:.0f}, 3 mm XPS + film",
         V.gondola_mass(), "C"),
        (f"Motors ({nm})", f"BetaFPV 1102, {PARTS['motor']:.2f} g each", nm * PARTS["motor"], P["motor"]),
        (f"Props ({nm})", f"printed {Q['prop_style']} 90 mm x3 + 100 mm vertical, CAD volume x PLA",
         sum(b.mass for b in bodies if b.name.startswith("prop_")), "C"),
        (f"ESCs ({nm})", f"AGFRC Mini 4A BLHeli_S, {PARTS['esc']:.1f} g each", nm * PARTS["esc"], P["esc"]),
        ("Arms + guards", "1 mm carbon rod at 1.22 g/m",
         sum(b.mass for b in bodies if b.name.startswith(("arm_", "guard_"))), "C"),
        ("Board", "XIAO ESP32-S3 Sense + camera", PARTS["board"], P["board"]),
        ("Battery", "EEMB LP103454 1S 2000 mAh", PARTS["battery"], P["battery"]),
        ("Charger", "TP4056 Type-C 1 A", PARTS["charger"], P["charger"]),
        ("IMU + ToF", "ICM-42688 breakout + Pololu VL53L1X", PARTS["imu"] + PARTS["tof"], "L/D"),
        ("Amp + speaker", "Adafruit MAX98357A + 30 mm driver", PARTS["amp"] + PARTS["speaker"], "D/L"),
        ("Wiring", "32 / 26 AWG silicone loom", PARTS["wiring"], P["wiring"]),
        ("Dock plate", "XPS disc, copper tape, steel shim", PARTS["dock_plate"], P["dock_plate"]),
        ("Misc", "glue, tape, reinforcement patches", PARTS["misc"], P["misc"]),
        ("Reserve", "design reserve for unresolved electrical/attachment details", PARTS["reserve"], P["reserve"]),
    ]
    w("\nWHERE EVERY GRAM COMES FROM\n" + "-" * 78)
    w("  [D] datasheet  [L] retail listing  [C] computed from dimensions x density  [E] estimate\n")
    for name, how, m, prov in rows:
        w(f"  {name:16s} {m:6.2f} g  [{prov:3s}]  {how}")
    derived = sum(m for _, _, m, _ in rows)
    est = sum(m for _, _, m, pr in rows if "E" in pr)
    tot = sum(b.mass for b in bodies)
    ball = sum(b.mass for b in bodies if b.name.startswith("ballast"))
    if not math.isclose(derived, tot - ball, abs_tol=1e-6):
        raise ValueError("Mass ledger and CAD body masses disagree")
    w("-" * 78)
    w(f"  {'Flying mass':16s} {derived:6.2f} g   (model total {tot - ball:.2f} g)")
    w(f"  {'With ballast':16s} {tot:6.2f} g")
    w(f"  Of which still estimated [E]: {est:.1f} g")
    w(f"  Mk3 was 161.3 g flying at 904 mm wide; Mk4 is {derived:.0f} g at {2*V.A:.0f} mm")
    # the film decision
    w("\n  Envelope film options (same geometry):")
    for k in ("mpet_12um_hs", "mpet_pe_laminate"):
        em = V.area_m2() * AREAL[k] * Q["seam_factor"]
        fm = derived - V.envelope_mass() + em
        v = V.volume_l()
        w(f"    {k:18s} {AREAL[k]:5.1f} g/m2 -> envelope {em:5.1f} g, flying {fm:6.1f} g, "
          f"net at 0.90/0.95 g/L: {v*0.90-fm:+5.1f} / {v*0.95-fm:+5.1f} g")

    # ---- buoyancy --------------------------------------------------------
    vol = V.volume_l()
    lo, hi = Q["helium_g_per_l"]
    w("\nBUOYANCY\n" + "-" * 78)
    w(f"  Envelope volume          {vol:7.1f} L   "
      f"(a sphere of this volume would be {2*(vol*1e6*3/(4*math.pi))**(1/3)/1000:.2f} m)")
    w(f"  Of which the torso lobe  {vol - V.volume_l_head():7.1f} L   "
      f"- gas instead of a printed fairing")
    w(f"  Gross lift               {vol*lo:7.1f} - {vol*hi:.1f} g  (He {lo:.2f}-{hi:.2f} g/L)")
    w(f"  Net before ballast       {vol*lo - (tot-ball):7.1f} - {vol*hi - (tot-ball):.1f} g")
    w(f"  Ballast modelled         {ball:7.1f} g")
    w(f"  Net buoyancy             {vol*lo - tot:7.1f} - {vol*hi - tot:.1f} g"
      f"   [target +{Q['net_buoyancy_tgt']:.0f} g]")
    w(f"  Ballast window for +3 g  {vol*lo-(tot-ball)-3:.1f} g (poor He) "
      f"to {vol*hi-(tot-ball)-3:.1f} g (pure He)")

    # ---- trim and stability ---------------------------------------------
    mom = Vector(0, 0, 0)
    for b in bodies:
        if b.mass:
            mom = mom + V.mass_center(b) * b.mass
    com = mom * (1.0 / tot)
    cb = V.envelope().Center()
    lever = cb.z - com.z
    tilt = math.degrees(math.atan2(-(com.x - cb.x), lever))
    w("\nTRIM AND STABILITY\n" + "-" * 78)
    w(f"  Centre of mass           x={com.x:+7.2f}  y={com.y:+7.2f}  z={com.z:+7.2f} mm")
    w(f"  Centre of buoyancy       z={cb.z:+7.2f} mm (envelope volume centroid)")
    w(f"  Righting lever (CB-CoM)  {lever:7.1f} mm   "
      f"- the battery sits on the gondola floor to keep it long")
    w(f"  Hang attitude            {abs(tilt):7.2f} deg "
      f"{'nose up' if tilt > 0 else 'nose down'}")
    w(f"  {'PASS' if math.hypot(com.x, com.y) < 10 else 'CHECK'}: "
      f"CoM on the vertical axis through the centre of buoyancy")

    # ---- propulsion ------------------------------------------------------
    w(f"\nPROPULSION (three {Q['prop_d']:.0f} mm props, tilted "
      f"{Q['thr_tilt']:.0f} deg below horizontal)\n" + "-" * 78)
    rho, Ad = 1.204, math.pi * (Q["prop_d"] / 2000) ** 2
    front = V.frontal_area_m2()
    w(f"  envelope frontal area {front:.3f} m2; Cd={Q['drag_cd']:.2f} [E], appendages excluded")
    for v in Q["cruise_v"]:
        drag = 0.5 * rho * Q["drag_cd"] * front * v * v
        # L5 zero-yaw translation: u_i = (2/3) F dot tangent_i.
        # Largest motor load over all horizontal headings is 2 F / 3.
        per = 2.0 * drag / 3.0
        vi = math.sqrt(max(per, 1e-9) / (2 * rho * Ad))
        w(f"  cruise {v:.1f} m/s   drag {drag*1000/9.81:5.2f} gf   "
          f"worst motor {per*1000/9.81:5.2f} gf   static induced vel {vi:4.2f} m/s")
    rpm = 3000.0
    tip = math.pi * (Q["prop_d"] / 1000) * rpm / 60
    tip46 = math.pi * 0.046 * 30000 / 60
    w(f"  tip speed at {rpm:.0f} rpm     {tip:5.1f} m/s")
    w(f"  Mk1 46 mm at 30000 rpm  {tip46:5.1f} m/s; tip speeds alone do not predict dBA")
    w("  stopping all four props removes propulsion noise but also position/height hold")

    # ---- clearances ------------------------------------------------------
    w("\nCLEARANCES\n" + "-" * 78)
    skin = V.envelope()
    r = Q["prop_d"] / 2
    ok = True
    for i in range(Q["thr_n"] + 1):
        r = (Q["prop_d"] if i < Q["thr_n"] else Q["vert_prop_d"]) / 2
        hub, ex, ey, ez = V.thruster_frame(i)
        d = V.place(cq.Workplane("XY").circle(r).extrude(1).val(),
                    hub + ez * (Q["motor_l"] + 6), ex, ey, ez)
        ds = dist(d, skin)
        ok &= ds >= 20
        w(f"  prop_{i}     -> envelope skin {ds:6.1f} mm   {'ok' if ds >= 20 else 'FAIL'}")
    w(f"  prop tip to guard ring  {Q['guard_gap']:6.1f} mm")
    w(f"  {'PASS' if ok else 'CHECK'}: propeller clearances")
    if not ok:
        raise ValueError("A propeller has less than 20 mm envelope clearance")
    w("  Skin-distance check only; guard sweep, motor mounts and flexible skin need build checks")

    # ---- runtime ---------------------------------------------------------
    wh = 2.0 * 3.7
    w("\nRUNTIME (assumed loads; 1S 2000 mAh = 7.4 Wh, 85 percent usable)\n" + "-" * 78)
    for p_w, label in ((2.2, "quiet hover, face idle"), (2.8, "talking, face animating"),
                       (4.0, "all four props working")):
        w(f"  {label:34s} {wh*0.85/p_w*60:5.0f} min at {p_w:.1f} W")

    bbs = [b.shape.BoundingBox() for b in bodies]
    w("\nOVERALL\n" + "-" * 78)
    w(f"  bounding box  X {min(b.xmin for b in bbs):7.1f} .. {max(b.xmax for b in bbs):7.1f}")
    w(f"                Y {min(b.ymin for b in bbs):7.1f} .. {max(b.ymax for b in bbs):7.1f}")
    w(f"                Z {min(b.zmin for b in bbs):7.1f} .. {max(b.zmax for b in bbs):7.1f}")
    w(f"  head lobe {2*V.A:.0f} wide, envelope {V.A*(1+1.095):.0f} tall, {len(bodies)} bodies")
    w(f"  pixel face {Q['matrix_cols']} x {Q['matrix_rows']} at {Q['matrix_pitch']:.0f} mm "
      f"= {Q['matrix_cols']*Q['matrix_pitch']:.0f} x {Q['matrix_rows']*Q['matrix_pitch']:.0f} mm")
    w("")
    return "\n".join(L)


if __name__ == "__main__":
    t = report()
    print(t)
    open("outputs/checks/check_report_v4.txt", "w").write(t + "\n")
