"""Balone Mk2 - parametric model of the styled variant.

Same bill of materials as Mk1, restyled to the hard-surface reference:
flat mushroom cap, wraparound notched visor with glowing bar eyes, swept ears,
mechanical midsection with orange accents, a central ducted nozzle and two
side thruster pods.  Run `python -m cad.mk2.model` for a build check.
"""
from __future__ import annotations

import math

import cadquery as cq
import numpy as np
from cadquery import Vector

from cad.mk1.model import Body, Mat, MATS, place, sphere
from cad.mk2.params import V2 as Q, MASS2 as G

D2R = math.pi / 180.0
A = Q["dome_a"]
C = Q["dome_c"]
UPD = A * math.pi / 180.0          # mm of equatorial arc per degree of azimuth

# --------------------------------------------------------------------------
# materials
# --------------------------------------------------------------------------
MATS.update({
    "dome":      Mat((0.10, 0.38, 0.82), rough=0.16, metal=0.25),
    "dome_dk":   Mat((0.06, 0.22, 0.58), rough=0.20, metal=0.25),
    "ear":       Mat((0.08, 0.28, 0.70), rough=0.18, metal=0.25),
    "plate":     Mat((0.80, 0.84, 0.87), rough=0.42),
    "plate_dk":  Mat((0.55, 0.60, 0.66), rough=0.40, metal=0.3),
    "gun":       Mat((0.30, 0.33, 0.39), rough=0.36, metal=0.60),
    "gun_dk":    Mat((0.15, 0.17, 0.21), rough=0.42, metal=0.40),
    "orange":    Mat((0.94, 0.40, 0.07), rough=0.28),
    "gold":      Mat((0.83, 0.66, 0.28), rough=0.22, metal=1.0),
    "olive":     Mat((0.28, 0.33, 0.24), rough=0.34, metal=0.45),
    "smoked":    Mat((0.030, 0.050, 0.105), rough=0.05, alpha=0.86),
    "bar":       Mat((0.22, 0.78, 1.00), rough=0.18, alpha=0.86, emissive=(0.34, 0.88, 1.05)),
    "lens":      Mat((0.04, 0.07, 0.10), rough=0.08, metal=0.3),
})


# --------------------------------------------------------------------------
# dome surface helpers
# --------------------------------------------------------------------------
def ellipsoid(a: float, c: float) -> cq.Shape:
    return sphere(a).transformGeometry(cq.Matrix([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, c / a, 0]]))


_EL = np.linspace(-90.0, 90.0, 4001)
_D = np.sqrt((A * np.sin(np.radians(_EL))) ** 2 + (C * np.cos(np.radians(_EL))) ** 2) \
    * math.radians(_EL[1] - _EL[0])
_S = np.concatenate([[0.0], np.cumsum(_D[:-1])])


def arc_of(el: float) -> float:
    """Meridian arc length from the bottom pole to elevation `el`."""
    return float(np.interp(el, _EL, _S))


def el_of(s: float) -> float:
    return float(np.interp(s, _S, _EL))


def surf(az: float, el: float, out: float = 0.0) -> Vector:
    a, e = az * D2R, el * D2R
    p = Vector(A * math.cos(e) * math.cos(a), A * math.cos(e) * math.sin(a), C * math.sin(e))
    return p + normal(az, el) * out


def normal(az: float, el: float) -> Vector:
    a, e = az * D2R, el * D2R
    return Vector(math.cos(e) * math.cos(a) / A, math.cos(e) * math.sin(a) / A,
                  math.sin(e) / C).normalized()


def frame(az: float, el: float, out: float = 0.0):
    a = az * D2R
    n = normal(az, el)
    u = Vector(-math.sin(a), math.cos(a), 0.0)
    return surf(az, el, out), u, n.cross(u), n


def uv_to_azel(u: float, v: float, az0: float = 0.0, el0: float = None):
    """Face coords (u = right as seen from the front, v = up) -> (azimuth, elevation)."""
    el0 = Q["visor_el"] if el0 is None else el0
    return az0 + u / UPD, el_of(arc_of(el0) + v)


def uv_point(u: float, v: float, out: float = 0.0, az0: float = 0.0, el0: float = None) -> Vector:
    az, el = uv_to_azel(u, v, az0, el0)
    return surf(az, el, out)


def conformal(outline_uv, t0: float, t1: float, az0: float = 0.0, el0: float = None,
              R: float = 1600.0) -> cq.Shape:
    """A panel of the dome skin between offsets t0..t1, bounded by an outline
    given in face coordinates.  The outline is swept out from the dome centre,
    so the panel wraps the surface however far it curves."""
    el0 = Q["visor_el"] if el0 is None else el0
    lo, hi = 0.70, 1.30                      # the cutter straddles the skin
    pin, pout = [], []
    for (u, v) in outline_uv:
        az, el = uv_to_azel(u, v, az0, el0)
        p = surf(az, el)
        pin.append(p.multiply(lo))
        pout.append(p.multiply(hi))
    cen = surf(az0, el0)
    ci, co = cen.multiply(lo), cen.multiply(hi)
    faces = []
    n = len(pin)
    for i in range(n):
        j = (i + 1) % n
        faces.append(cq.Face.makeFromWires(cq.Wire.makePolygon(
            [pin[i], pin[j], pout[j], pout[i], pin[i]])))
        faces.append(cq.Face.makeFromWires(cq.Wire.makePolygon([ci, pin[j], pin[i], ci])))
        faces.append(cq.Face.makeFromWires(cq.Wire.makePolygon([co, pout[i], pout[j], co])))
    sol = cq.Solid.makeSolid(cq.Shell.makeShell(faces))
    return sol.intersect(ellipsoid(A + t1, C + t1)).cut(ellipsoid(A + t0, C + t0))


def rounded_rect_pts(w: float, h: float, r: float, n: int = 48, cu: float = 0.0, cv: float = 0.0):
    r = min(r, w / 2, h / 2)
    hw, hh = w / 2 - r, h / 2 - r
    pts = []
    for k, (ox, oy, a0) in enumerate([(hw, hh, 0.0), (-hw, hh, 90.0), (-hw, -hh, 180.0), (hw, -hh, 270.0)]):
        for i in range(n // 4):                       # no duplicate corner points
            a = math.radians(a0 + 90.0 * i / (n // 4))
            pts.append((cu + ox + r * math.cos(a), cv + oy + r * math.sin(a)))
    return pts


def revolve_profile(pts, angle=360.0, rot=0.0) -> cq.Shape:
    """Revolve a closed (r, z) profile about Z."""
    wp = cq.Workplane("XZ").polyline(pts).close()
    s = wp.revolve(angle, (0, 0), (0, 1)).val()
    return s.rotate((0, 0, 0), (0, 0, 1), rot) if rot else s


def surface_band(el0: float, el1: float, proud: float, steps: int = 24) -> cq.Shape:
    """A ring standing `proud` of the dome between two elevations."""
    inner = [(surf(0, el0 + (el1 - el0) * i / steps).x,
              surf(0, el0 + (el1 - el0) * i / steps).z) for i in range(steps + 1)]
    outer = [(surf(0, el0 + (el1 - el0) * i / steps, proud).x,
              surf(0, el0 + (el1 - el0) * i / steps, proud).z) for i in range(steps, -1, -1)]
    return revolve_profile(inner + outer)


# --------------------------------------------------------------------------
# dome, top plate
# --------------------------------------------------------------------------
def dome_profile(n: int = 160):
    """(r, z) of the envelope meridian.

    Upper half: a true hemisphere of radius dome_a, so the head reads as half a
    sphere rather than a flattened cap.  Lower half: a shallow dome of the same
    radius but height dome_c_low.  They meet at the equator in a rim seam - how a
    heat-sealed foil envelope is actually made - which also leaves the body
    hanging clear underneath.

    Conformal panels are cut against the upper ellipsoid, so every panel outline
    must stay at or above the equator."""
    cl = Q["dome_c_low"]
    pts = []
    for i in range(n + 1):                      # hemisphere, el 90 -> 0
        e = (90.0 * (1 - i / n)) * D2R
        pts.append((A * math.cos(e), C * math.sin(e)))
    for i in range(1, n + 1):                   # shallow lower dome, el 0 -> -90
        e = (-90.0 * i / n) * D2R
        pts.append((A * math.cos(e), cl * math.sin(e)))
    return pts


def dome_volume() -> float:
    pts = dome_profile()
    v = 0.0
    for (r0, z0), (r1, z1) in zip(pts[:-1], pts[1:]):
        v += math.pi * (r0 * r0 + r0 * r1 + r1 * r1) / 3.0 * (z0 - z1)
    return v / 1e6                               # litres


def envelope() -> cq.Shape:
    pts = dome_profile()
    return (cq.Workplane("XZ").polyline(pts).close()      # closes along the axis
            .revolve(360, (0, 0), (0, 1)).val())


def build_dome() -> list[Body]:
    out = [Body("dome", envelope(), G["envelope"], "dome",
                note=f"{2*A:.0f} wide x {C + Q['dome_c_low']:.0f} tall, "
                     f"hemisphere + shallow dish, {dome_volume():.1f} L")]
    out.append(Body("dome_panel_line", surface_band(-18.0, -12.0, 1.3), 0.0, "dome_dk",
                    note="panel line around the cap"))
    return out


def build_top_plate() -> list[Body]:
    out = []
    d = Q["top_plate_d"]
    pl = cq.Plane(origin=(0, 0, C), xDir=(1, 0, 0), normal=(0, 0, 1))

    def cap(dia, t0, t1):
        prism = cq.Workplane(pl).circle(dia / 2).extrude(-160).val().translate((0, 0, t1))
        return prism.intersect(ellipsoid(A + t1, C + t1)).cut(ellipsoid(A + t0, C + t0))

    out.append(Body("top_plate", cap(d, 0.0, Q["top_plate_t"]), G["top_plate"] * 0.7, "plate",
                    note="dock plate, 300 dia"))
    out.append(Body("top_plate_ring", cap(Q["top_ring_d"], Q["top_plate_t"],
                                          Q["top_plate_t"] + 1.2), 0.0, "plate_dk"))
    out.append(Body("crown_pad", cap(Q["crown_ring_od"], Q["top_plate_t"] + 1.2,
                                     Q["top_plate_t"] + 1.6), G["top_plate"] * 0.3, "gold",
                    note="dock contacts + steel shim"))
    for i in range(3):
        a = 2 * math.pi * i / 3 + 0.6
        p = Vector(96 * math.cos(a), 96 * math.sin(a), 0)
        az, el = math.degrees(a), 0.0
        el = math.degrees(math.asin(max(-1, min(1, math.sqrt(max(0.0, 1 - (96 / A) ** 2))))))
        o, u, v, n = frame(math.degrees(a), el)
        dot = cq.Workplane("XY").circle(7).extrude(2.0).val()
        out.append(Body(f"top_sensor_{i}", place(dot, o, u, v, n), 0.0, "gun_dk",
                        note="mic / IR window"))
    return out


# --------------------------------------------------------------------------
# face
# --------------------------------------------------------------------------
VISOR_OUTLINE = [(-150, 66), (-70, 76), (0, 78), (70, 76), (150, 66), (168, 30), (170, -8),
                 (152, -46), (100, -62), (78, -64), (56, -64), (46, -34), (-46, -34),
                 (-56, -64), (-78, -64), (-100, -62), (-152, -46), (-170, -8), (-168, 30)]


def grow(outline, k: float):
    return [(u * (1 + k / 170.0), v * (1 + k / 70.0)) for (u, v) in outline]


def build_face() -> list[Body]:
    out = []
    t = Q["visor_t"]
    out.append(Body("visor_bezel", conformal(grow(VISOR_OUTLINE, 6.0), 0.0, t * 0.6),
                    G["visor"] * 0.5, "dome_dk", note="foam former, 330 x 150 arc"))
    out.append(Body("visor_glass", conformal(VISOR_OUTLINE, t * 0.45, t + 0.8),
                    G["visor"] * 0.5, "smoked", note="dark smoked PET"))

    # two glowing bars per eye - one per LED column, as the reference reads
    bars = []
    for side in (+1, -1):
        for col in (-1, +1):
            cu = side * Q["eye_u"] + col * (Q["bar_w"] + Q["bar_gap"]) / 2
            bars.append(cu)
    for i, cu in enumerate(bars):
        pts = rounded_rect_pts(Q["bar_w"], Q["bar_h"], Q["bar_w"] / 2, cu=cu, cv=Q["eye_v"])
        out.append(Body(f"eye_bar_{i}", conformal(pts, t + 0.8, t + 2.2), 0.0, "bar",
                        note="diffused LED column"))

    # the 33 LEDs themselves, behind the film
    m = G["face_leds"] / 33.0
    k = 0
    for cu in bars:
        for r in range(Q["eye_rows"]):
            v = Q["eye_v"] + (r - (Q["eye_rows"] - 1) / 2) * Q["eye_pitch"]
            az, el = uv_to_azel(cu, v)
            o, uu, vv, nn = frame(az, el, t - 1.2)
            led = cq.Workplane("XY").box(Q["led_size"], Q["led_size"], 0.9,
                                         centered=(True, True, False)).val()
            out.append(Body(f"led_eye_{k:02d}", place(led, o, uu, vv, nn), m, "glow"))
            k += 1
    n = Q["mouth_n"]
    for i in range(n):
        f = (i - (n - 1) / 2) / ((n - 1) / 2)
        u = f * Q["mouth_w"] / 2
        v = Q["mouth_v"] - Q["mouth_sag"] * (1 - f * f)
        lit = abs(i - (n - 1) / 2) <= 2
        az, el = uv_to_azel(u, v)
        o, uu, vv, nn = frame(az, el, t - 1.2)
        led = cq.Workplane("XY").box(Q["led_size"], Q["led_size"], 0.9,
                                     centered=(True, True, False)).val()
        out.append(Body(f"led_mouth_{i}", place(led, o, uu, vv, nn), m, "glow" if lit else "glow_dim"))
        if lit:
            pts = rounded_rect_pts(7.0, 7.0, 3.5, cu=u, cv=v)
            out.append(Body(f"mouth_dot_{i}", conformal(pts, t + 0.8, t + 2.0), 0.0, "bar"))

    # camera, in the notch at the bottom of the visor
    az, el = uv_to_azel(0.0, Q["cam_v"])
    o, uu, vv, nn = frame(az, el, 0.0)
    lens = cq.Workplane("XY").circle(Q["cam_d"] / 2).extrude(3.0).val()
    ring = cq.Workplane("XY").circle(Q["cam_d"] / 2 + 2.2).circle(Q["cam_d"] / 2).extrude(2.2).val()
    out.append(Body("camera_lens", place(lens, o, uu, vv, nn), 0.0, "lens", note="8 dia, 20 deg down"))
    out.append(Body("camera_ring", place(ring, o, uu, vv, nn), 0.0, "gun"))
    return out


# --------------------------------------------------------------------------
# ears
# --------------------------------------------------------------------------
def ear_blade() -> cq.Shape:
    """Swept blade, lofted along a curved spine: wide root, tapered tip."""
    L, W, T, K = Q["ear_len"], Q["ear_w"], Q["ear_t"], Q["ear_curve"]
    secs = [(0.00, 0.50, 1.00), (0.15, 0.84, 1.00), (0.35, 1.00, 0.94),
            (0.58, 0.93, 0.82), (0.78, 0.71, 0.64), (0.92, 0.45, 0.46),
            (1.00, 0.17, 0.30)]
    wires = []
    for (f, wf, tf) in secs:
        x = f * L
        z = -K * (f ** 2)                     # the blade curves down over the dome
        pl = cq.Plane(origin=(x, 0, z), xDir=(0, 1, 0), normal=(1, 0, 0))
        pts = rounded_rect_pts(W * wf, T * tf, min(W * wf, T * tf) / 2 * 0.95)
        wires.append(cq.Wire.makePolygon([pl.toWorldCoords(p) for p in pts], close=True))
    return cq.Solid.makeLoft(wires)


def build_ears() -> list[Body]:
    """Left ear is built in place; the right one is its mirror image, so the two
    always match."""
    hinge = surf(Q["ear_az"], Q["ear_el"], 1.0)
    a = Q["ear_sweep_az"] * D2R
    e = Q["ear_sweep_el"] * D2R
    d = Vector(math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e))
    w0 = Vector(-math.sin(a), math.cos(a), 0.0)
    m0 = d.cross(w0)
    rl = Q["ear_roll"] * D2R                       # roll the fin about its own axis
    wdir = w0 * math.cos(rl) + m0 * math.sin(rl)
    m = m0 * math.cos(rl) - w0 * math.sin(rl)
    o, u, v, n = frame(Q["ear_az"], Q["ear_el"], Q["servo_w"] / 2 + 4.0)
    left = [
        ("ear", place(ear_blade(), hinge, d, wdir, m), G["ear"], "ear",
         f"{Q['ear_len']:.0f} x {Q['ear_w']:.0f} swept blade"),
        ("ear_bracket", place(cq.Workplane("XY").box(40, 26, 16).val(), hinge, d, wdir, m),
         0.0, "gun_dk", ""),
        ("ear_pin", place(cq.Workplane("XY").cylinder(34, 3.2).val(), hinge, m, d, wdir),
         0.0, "gold", ""),
        ("ear_servo", place(cq.Workplane("XY").box(Q["servo_l"], Q["servo_h"], Q["servo_w"]).val(),
                            o - v * 24.0, u, v, n), G["ear_servo"], "gun_dk", "AGF C017CLS"),
    ]
    out = []
    for nm, sh, mass, mat, note in left:
        out.append(Body(f"{nm}_l", sh, mass, mat, note=note))
        out.append(Body(f"{nm}_r", sh.mirror("XZ"), mass, mat))
    return out


# --------------------------------------------------------------------------
# midsection
# --------------------------------------------------------------------------
def build_body() -> list[Body]:
    out = []
    z0, r = Q["collar_z0"], Q["collar_d"] / 2
    top = [(rr, zz - 2.0) for (rr, zz) in dome_profile() if rr <= r and zz < 0]
    top = sorted(top, key=lambda p: -p[0])        # follows the cap's underside
    collar = revolve_profile(top[::-1] + [(r, z0 + 14), (r - 11, z0), (0, z0)])
    out.append(Body("collar", collar, G["fairing"] * 0.22, "dome_dk", note="shoulder fairing"))

    cz0, cz1, cr = Q["core_z0"], Q["core_z1"], Q["core_d"] / 2
    core = revolve_profile([(0, cz1), (cr, cz1), (cr, cz1 - 22), (cr - 6, cz0 + 6),
                            (cr - 16, cz0), (0, cz0)])
    out.append(Body("core", core, G["fairing"] * 0.34, "gun", note="equipment bay"))
    for i in range(8):
        rib = revolve_profile([(cr - 1, cz1 - 4), (cr + 2.5, cz1 - 6), (cr + 2.5, cz0 + 12),
                               (cr - 1, cz0 + 9)], angle=7.0, rot=22.5 + 45.0 * i)
        out.append(Body(f"core_rib_{i}", rib, 0.0, "gun_dk"))
    for sgn, side in ((+1, "l"), (-1, "r")):
        acc = revolve_profile([(cr - 1, cz1 - 8), (cr + 3.0, cz1 - 10), (cr + 3.0, cz0 + 14),
                               (cr - 1, cz0 + 11)],
                              angle=Q["accent_arc"], rot=sgn * Q["accent_az"] - Q["accent_arc"] / 2)
        out.append(Body(f"accent_{side}", acc, 0.0, "orange", note="colour accent"))

    rr = Q["ring_d"] / 2
    ring = revolve_profile([(0, Q["ring_z1"]), (rr, Q["ring_z1"]), (rr - 4, Q["ring_z0"]),
                            (0, Q["ring_z0"])])
    out.append(Body("lower_ring", ring, G["fairing"] * 0.12, "gold"))

    # speaker grille on the front of the core
    o, u, v, n = frame(0.0, 0.0)
    o = Vector(cr + 2.0, 0, (cz0 + cz1) / 2)
    gr = cq.Workplane("XY").circle(Q["spk_d"] / 2).extrude(2.0).val()
    out.append(Body("speaker_grille", place(gr, o, Vector(0, 1, 0), Vector(0, 0, 1),
                                            Vector(1, 0, 0)), 0.0, "gun_dk", note="20 mm speaker"))
    return out


def prop(d: float, blades: int = 2) -> cq.Shape:
    r = d / 2
    s = cq.Workplane("XY").cylinder(4.0, 2.6).val()
    for i in range(blades):
        bl = (cq.Workplane("XY").ellipseArc(r * 0.46, 4.6, 0, 360).close().extrude(0.8).val()
              .translate((0, 0, -0.4)).rotate((0, 0, 0), (1, 0, 0), 16)
              .translate((r * 0.52, 0, 0)).rotate((0, 0, 0), (0, 0, 1), 360.0 / blades * i))
        s = s.fuse(bl)
    return s


def build_nozzle() -> list[Body]:
    out = []
    zt, zb = Q["noz_z1"], Q["noz_z0"]
    rt, rb, rbore = Q["noz_top_d"] / 2, Q["noz_bot_d"] / 2, Q["noz_bore"] / 2
    body = revolve_profile([(rbore, zt), (rt, zt), (rt - 3, zt - 22), (rb, zb + 8),
                            (rb - 2, zb), (rbore, zb)])
    out.append(Body("nozzle", body, G["fairing"] * 0.20, "gun", note="ducted vertical thruster"))
    lip = revolve_profile([(rbore, zb), (rb - 2, zb), (rb - 4, zb - Q["noz_lip_t"]),
                           (rbore + 2, zb - Q["noz_lip_t"])])
    out.append(Body("nozzle_lip", lip, 0.0, "gold"))
    glow = cq.Workplane("XY", origin=(0, 0, Q["noz_glow_z"])).circle(rbore - 1).extrude(2.0).val()
    out.append(Body("nozzle_glow", glow, 0.0, "glow", note="LED ring in the duct"))
    out.append(Body("prop_v", prop(Q["prop_d"]).translate((0, 0, zt - 26)),
                    G["v_thruster"] * 0.4, "prop", note="46 mm prop, blows up"))
    mot = cq.Workplane("XY", origin=(0, 0, zt - 12)).circle(Q["motor_d"] / 2) \
        .extrude(-Q["motor_l"]).val()
    out.append(Body("motor_v", mot, G["v_thruster"] * 0.6, "gun_dk"))
    for i in range(3):
        st = (cq.Workplane("XY").box(rbore, 2.0, 2.0).val()
              .translate((rbore / 2, 0, zt - 6))
              .rotate((0, 0, 0), (0, 0, 1), 120 * i + 30))
        out.append(Body(f"nozzle_strut_{i}", st, 0.0, "gun_dk"))
    return out


def build_pods() -> list[Body]:
    out = []
    L = Q["pod_x1"] - Q["pod_x0"]
    R = Q["pod_d"] / 2
    rb = Q["pod_bore"] / 2
    prof = [(0, 40), (rb, 40), (rb, 0), (R, 0), (R, L * 0.62), (R - 3, L * 0.82),
            (R - 14, L * 0.96), (R - 26, L), (0, L)]
    for sgn, side in ((+1, "l"), (-1, "r")):
        pod = revolve_profile(prof)
        rim = revolve_profile([(rb, 0), (R, 0), (R - 2, 7), (rb, 7)])
        pr = prop(Q["prop_d"]).translate((0, 0, 20))
        mot = cq.Workplane("XY", origin=(0, 0, 44)).circle(Q["motor_d"] / 2) \
            .extrude(Q["motor_l"]).val()
        parts = [("pod", pod, "olive", G["fairing"] * 0.16),
                 ("pod_rim", rim, "gold", 0.0),
                 ("prop_h", pr, "prop", Q["prop_d"] * 0 + G["h_thruster"] * 0.4),
                 ("motor_h", mot, "gun_dk", G["h_thruster"] * 0.6)]
        for nm, sh, mat, mass in parts:
            s = (sh.rotate((0, 0, 0), (0, 1, 0), 90)
                 .translate((Q["pod_x0"], sgn * Q["pod_y"], Q["pod_z"]))
                 .rotate((0, sgn * Q["pod_y"], 0), (0, sgn * Q["pod_y"], 1), -sgn * Q["pod_toe"]))
            out.append(Body(f"{nm}_{side}", s, mass, mat))
        o = Vector(Q["pod_x0"] + L * 0.55, sgn * Q["pod_y"], Q["pod_z"] + R - 1)
        fin = cq.Workplane("XY", origin=o.toTuple()).box(54, 10, 7).val()
        out.append(Body(f"pod_fin_{side}", fin, 0.0, "gun_dk"))
        # pylon tying the pod to the equipment bay
        y0 = Q["core_d"] / 2 - 10
        y1 = Q["pod_y"] - R + 6
        py = (cq.Workplane("XY", origin=(Q["pod_x0"] + L * 0.45, sgn * (y0 + y1) / 2,
                                         Q["pod_z"] + R * 0.45))
              .box(30, y1 - y0, 26).val())
        out.append(Body(f"pod_pylon_{side}", py, 0.0, "gun_dk"))
    return out


def build_internals() -> list[Body]:
    z = (Q["core_z0"] + Q["core_z1"]) / 2
    # everything heavy sits aft: the visor and its LEDs hang 350 mm forward of
    # the centre, and this is what balances them.
    return [
        Body("board_xiao", cq.Workplane("XY", origin=(-82, 0, z + 8)).box(21, 17.5, 15).val(),
             G["board"], "gun_dk", note="XIAO ESP32S3 Sense, mounted aft for trim"),
        Body("battery", cq.Workplane("XY", origin=(-100, 0, z - 6)).box(32, 20, 7).val(),
             G["battery"], "gun_dk", note="1S 300 mAh, aft for trim"),
        Body("amp", cq.Workplane("XY", origin=(-62, 34, z)).box(19.4, 17.8, 3).val(),
             G["amp"], "gun_dk"),
        Body("speaker", cq.Workplane("XY", origin=(112, 0, z)).circle(11).extrude(5).val(),
             G["speaker"], "gun_dk"),
        Body("driver", cq.Workplane("XY", origin=(-62, -34, z)).box(22, 10, 2).val(),
             G["driver"], "gun_dk"),
        Body("wiring", cq.Workplane("XY", origin=(0, 0, Q["collar_z1"] - 6)).circle(60)
             .circle(56).extrude(3).val(), G["wiring"], "gun_dk", note="loom to the dock plate"),
    ]


def build_ballast(bodies) -> list[Body]:
    mb = Q["ballast_g"]
    if mb <= 0:
        return []
    mx = sum(b.mass * b.shape.Center().x for b in bodies)
    x = max(-128.0, min(128.0, -mx / mb))
    vol = mb / 8.4 * 1000.0
    ln = 12.0
    r = math.sqrt(vol / (math.pi * ln))
    pouch = (cq.Workplane("XY", origin=(x, 0, Q["ring_z0"] - r)).circle(r).extrude(ln).val()
             .rotate((x, 0, Q["ring_z0"]), (x, 1, Q["ring_z0"]), 90).translate((-ln / 2, 0, 0)))
    return [Body("ballast", pouch, mb, "gold",
                 note=f"{mb:.0f} g brass beads at x = {x:+.0f}, trims pitch and buoyancy")]


def build_dock2(z_ceiling: float | None = None) -> list[Body]:
    """Ceiling dish sized for the Mk2 top plate."""
    if z_ceiling is None:
        z_ceiling = C + Q["top_plate_t"] + 1.6
    d, dep, w = 230.0, 30.0, 3.0
    body = revolve_profile([(0, 0), (d / 2, 0), (d / 2 - 8, dep * 0.55),
                            (d / 2 - 26, dep), (0, dep)])
    inner = revolve_profile([(0, 0), (d / 2 - w, 0), (d / 2 - 8 - w, dep * 0.55),
                             (d / 2 - 26 - w, dep - w), (0, dep - w)])
    dish = body.cut(inner)
    flange = cq.Workplane("XY", origin=(0, 0, dep)).circle(d / 2 + 14).extrude(w).val()
    dish = dish.fuse(flange).translate((0, 0, z_ceiling))
    out = [Body("dock_dish", dish, 0.0, "plate", "dock", note="230 dia x 30 deep, 3D printed")]
    mag = (cq.Workplane("XY", origin=(0, 0, z_ceiling)).circle(19).circle(9)
           .extrude(4).val())
    out.append(Body("dock_magnet", mag, 0.0, "plate_dk", "dock", note="ring magnet, about 5 gf"))
    pin = cq.Workplane("XY", origin=(0, 0, z_ceiling - 9)).circle(1.6).extrude(9).val()
    out.append(Body("dock_pin_centre", pin, 0.0, "gold", "dock", note="+5 V pogo pin"))
    for i in range(3):
        a = 2 * math.pi * i / 3 + math.pi / 6
        p = (cq.Workplane("XY", origin=(34 * math.cos(a), 34 * math.sin(a), z_ceiling - 9))
             .circle(1.6).extrude(9).val())
        out.append(Body(f"dock_pin_gnd_{i}", p, 0.0, "gold", "dock", note="GND pogo pin"))
    return out


def build_v2() -> list[Body]:
    b = []
    b += build_dome()
    b += build_top_plate()
    b += build_face()
    b += build_ears()
    b += build_body()
    b += build_nozzle()
    b += build_pods()
    b += build_internals()
    b.append(Body("misc", cq.Workplane("XY", origin=(0, 0, Q["core_z1"] - 4)).circle(40)
                  .extrude(2).val(), G["misc"], "gun_dk", note="glue, connectors, tape"))
    b += build_ballast(b)
    return b


if __name__ == "__main__":
    import time
    t0 = time.time()
    bodies = build_v2()
    print(f"{len(bodies)} bodies in {time.time()-t0:.1f}s")
    vol = dome_volume()
    tot = sum(x.mass for x in bodies)
    print(f"envelope {vol:.1f} L   lift {vol*0.9:.1f}-{vol:.1f} g   mass {tot:.1f} g")
    for x in bodies:
        try:
            v = x.shape.Volume() / 1000
        except Exception:
            v = float("nan")
        print(f"  {x.name:22s} {x.mass:6.2f} g  {v:9.2f} cm3  {x.note}")
