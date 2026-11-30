"""Balone Mk3 - the upgraded robot, proportioned on the reference model.

Shape is taken from the Snowball desk-toy STLs (see cad/mk3/params.py for the
measured ratios): hemispherical head, oval top cap, a torso that starts at the
equator, three identical thrusters at 120 degrees tilted down and out, and two
short side flaps per side that sweep outward and downward.

Payload is the upgrade brief: 1S 2000 mAh, a 16 x 10 animated pixel face, and
three quiet brushless thrusters with 90 mm props in ducts.
Run `python -m cad.mk3.model` for a build check.
"""
from __future__ import annotations

import math

import cadquery as cq
import numpy as np
from cadquery import Vector

import cad.mk3.reference_meshes as RF
from cad.mk1.model import Body, Mat, MATS, place, sphere
from cad.mk3.params import V3 as Q, MASS3 as G

D2R = math.pi / 180.0
A = Q["dome_a"]
C = Q["dome_c"]
UPD = A * math.pi / 180.0

MATS.update({
    # hard-surface palette (same family as Mk2, defined here so Mk3 stands alone)
    "plate":    Mat((0.80, 0.84, 0.87), rough=0.42),
    "plate_dk": Mat((0.55, 0.60, 0.66), rough=0.40, metal=0.3),
    "gun":      Mat((0.30, 0.33, 0.39), rough=0.36, metal=0.60),
    "gun_dk":   Mat((0.15, 0.17, 0.21), rough=0.42, metal=0.40),
    "orange":   Mat((0.94, 0.40, 0.07), rough=0.28),
    "gold":     Mat((0.83, 0.66, 0.28), rough=0.22, metal=1.0),
    "olive":    Mat((0.28, 0.33, 0.24), rough=0.34, metal=0.45),
    "smoked":   Mat((0.030, 0.050, 0.105), rough=0.05, alpha=0.86),
    "lens":     Mat((0.04, 0.07, 0.10), rough=0.08, metal=0.3),
    "dome3":    Mat((0.10, 0.38, 0.82), rough=0.15, metal=0.25),
    "dome3_dk": Mat((0.06, 0.21, 0.56), rough=0.20, metal=0.25),
    "ear3":     Mat((0.08, 0.28, 0.70), rough=0.17, metal=0.25),
    "px_c":     Mat((0.22, 0.80, 1.00), rough=0.18, alpha=0.90, emissive=(0.34, 0.90, 1.08)),
    "px_w":     Mat((0.90, 0.96, 1.00), rough=0.18, alpha=0.90, emissive=(0.95, 1.00, 1.05)),
    "px_r":     Mat((1.00, 0.30, 0.45), rough=0.18, alpha=0.90, emissive=(1.05, 0.28, 0.42)),
    "px_y":     Mat((1.00, 0.80, 0.25), rough=0.18, alpha=0.90, emissive=(1.05, 0.78, 0.22)),
    "px_off":   Mat((0.045, 0.065, 0.10), rough=0.30),
})
PIX_MAT = {"c": "px_c", "w": "px_w", "r": "px_r", "y": "px_y"}


# --------------------------------------------------------------------------
# cap surface
# --------------------------------------------------------------------------
def ellipsoid(a: float, c: float) -> cq.Shape:
    return sphere(a).transformGeometry(cq.Matrix([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, c / a, 0]]))


_EL = np.linspace(-90.0, 90.0, 4001)
_D = np.sqrt((A * np.sin(np.radians(_EL))) ** 2 + (C * np.cos(np.radians(_EL))) ** 2) \
    * math.radians(_EL[1] - _EL[0])
_S = np.concatenate([[0.0], np.cumsum(_D[:-1])])


def arc_of(el): return float(np.interp(el, _EL, _S))
def el_of(s):   return float(np.interp(s, _S, _EL))


def surf(az, el, out=0.0) -> Vector:
    a, e = az * D2R, el * D2R
    p = Vector(A * math.cos(e) * math.cos(a), A * math.cos(e) * math.sin(a), C * math.sin(e))
    return p + normal(az, el) * out


def normal(az, el) -> Vector:
    a, e = az * D2R, el * D2R
    return Vector(math.cos(e) * math.cos(a) / A, math.cos(e) * math.sin(a) / A,
                  math.sin(e) / C).normalized()


def frame(az, el, out=0.0):
    a = az * D2R
    n = normal(az, el)
    u = Vector(-math.sin(a), math.cos(a), 0.0)
    return surf(az, el, out), u, n.cross(u), n


def uv_to_azel(u, v, az0=0.0, el0=None):
    el0 = Q["visor_el"] if el0 is None else el0
    return az0 + u / UPD, el_of(arc_of(el0) + v)


def conformal(outline_uv, t0, t1, az0=0.0, el0=None) -> cq.Shape:
    el0 = Q["visor_el"] if el0 is None else el0
    lo, hi = 0.70, 1.30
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


def rounded_rect_pts(w, h, r, n=48, cu=0.0, cv=0.0):
    r = min(r, w / 2, h / 2)
    hw, hh = w / 2 - r, h / 2 - r
    pts = []
    for (ox, oy, a0) in [(hw, hh, 0.0), (-hw, hh, 90.0), (-hw, -hh, 180.0), (hw, -hh, 270.0)]:
        for i in range(n // 4):
            a = math.radians(a0 + 90.0 * i / (n // 4))
            pts.append((cu + ox + r * math.cos(a), cv + oy + r * math.sin(a)))
    return pts


def revolve_profile(pts, angle=360.0, rot=0.0) -> cq.Shape:
    s = cq.Workplane("XZ").polyline(pts).close().revolve(angle, (0, 0), (0, 1)).val()
    return s.rotate((0, 0, 0), (0, 0, 1), rot) if rot else s


def dome_profile(n: int = 160):
    """(r, z) of the envelope meridian.

    Upper half: a true hemisphere of radius dome_a - the head reads as half a
    sphere, not a flattened cap.  Lower half: a shallow dome of the same radius
    but height dome_c_low.  The two meet at the equator in a rim seam, which is
    how a heat-sealed foil envelope is actually made, and it leaves the body
    hanging clear underneath instead of buried in a bulging belly.

    Conformal panels are cut against the upper ellipsoid, so they must stay at
    or above the equator (elevation >= 0)."""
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
    v = sum(math.pi * (r0 * r0 + r0 * r1 + r1 * r1) / 3.0 * (z0 - z1)
            for (r0, z0), (r1, z1) in zip(pts[:-1], pts[1:]))
    return v / 1e6


def dome_area() -> float:
    """Envelope surface area, m2 (both the upper cap and the tucked underside)."""
    pts = dome_profile()
    a = sum(math.pi * (r0 + r1) * math.hypot(r1 - r0, z1 - z0)
            for (r0, z0), (r1, z1) in zip(pts[:-1], pts[1:]))
    return a / 1e6


def envelope_mass() -> float:
    return dome_area() * Q["film_gsm"] * Q["seam_factor"]


def envelope() -> cq.Shape:
    return (cq.Workplane("XZ").polyline(dome_profile()).close()
            .revolve(360, (0, 0), (0, 1)).val())


def surface_band(el0, el1, proud, steps=24) -> cq.Shape:
    inner = [(surf(0, el0 + (el1 - el0) * i / steps).x, surf(0, el0 + (el1 - el0) * i / steps).z)
             for i in range(steps + 1)]
    outer = [(surf(0, el0 + (el1 - el0) * i / steps, proud).x,
              surf(0, el0 + (el1 - el0) * i / steps, proud).z) for i in range(steps, -1, -1)]
    return revolve_profile(inner + outer)


def lower_dish() -> cq.Shape:
    """The shallow dome that closes the envelope under the equator."""
    cl = Q["dome_c_low"]
    pts = [(A * math.cos(e * D2R), cl * math.sin(e * D2R))
           for e in np.linspace(0.0, -90.0, 80)]
    return cq.Workplane("XZ").polyline([(0.0, 0.0)] + list(map(tuple, pts))).close() \
        .revolve(360, (0, 0), (0, 1)).val()


def build_dome() -> list[Body]:
    """The envelope takes the reference head's shape.

    The head shell of the printed model is the outer skin here; a heat-sealed
    film envelope in that shape, closed under the equator by a shallow dish
    that the torso hides.  Volume and area come from the equivalent
    hemisphere + dish profile, which matches the shell within a couple of
    percent."""
    shell = RF.part("Head/Head Main v2.stl", A)
    return [Body("envelope_shell", shell, envelope_mass(), "dome3",
                 note=f"{2*A:.0f} wide x {C:.0f} tall head (2.00:1), "
                      f"{dome_volume():.0f} L, {dome_area():.2f} m2"),
            Body("envelope_bottom", lower_dish(), 0.0, "dome3",
                 note="closing dish, hidden by the torso")]


def build_top_plate() -> list[Body]:
    """Reference head cap, with our dock contacts on top of it."""
    out = [Body("head_cap", RF.part("Head/Head Cap_.stl", A), G["top_plate"] * 0.7, "plate",
                note="reference head cap; carries the ceiling-dock contacts")]
    # the cap is domed: both contacts sit flush, the ring lower than the pad
    k = C / RF.REF_HEAD_R
    ztop = 45.0 * k
    rise = 12.0 * k
    redge = 24.0 * k
    def zat(r):
        return ztop - rise * (r / redge) ** 2
    rp = 0.12 * C
    out.append(Body("crown_pad", cq.Workplane("XY", origin=(0, 0, zat(rp) - 4)).circle(rp)
                    .extrude(6).val(), G["top_plate"] * 0.3, "gold",
                    note="+5 V dock contact + steel shim"))
    r0, r1 = 0.20 * C, 0.26 * C
    out.append(Body("crown_ring", cq.Workplane("XY", origin=(0, 0, zat(r1) - 4)).circle(r1)
                    .circle(r0).extrude(6).val(), 0.0, "gold", note="GND contact ring"))
    return out


# Visor outline in face coordinates (u = right as seen from the front, v = up,
# both millimetres of arc).  Wide, with the trapezoidal notch at the bottom
# centre that the reference model has; the camera sits in the notch.
def _visor_outline():
    hu = Q["visor_half_az"] * UPD
    up, dn = Q["visor_up"], Q["visor_down"]
    return [(-0.88 * hu, 0.85 * up), (-0.41 * hu, 0.98 * up), (0.0, 1.00 * up),
            (0.41 * hu, 0.98 * up), (0.88 * hu, 0.85 * up), (0.99 * hu, 0.38 * up),
            (1.00 * hu, -0.12 * dn), (0.89 * hu, -0.72 * dn), (0.59 * hu, -0.97 * dn),
            (0.46 * hu, -1.00 * dn), (0.33 * hu, -1.00 * dn), (0.27 * hu, -0.53 * dn),
            (-0.27 * hu, -0.53 * dn), (-0.33 * hu, -1.00 * dn), (-0.46 * hu, -1.00 * dn),
            (-0.59 * hu, -0.97 * dn), (-0.89 * hu, -0.72 * dn), (-1.00 * hu, -0.12 * dn),
            (-0.99 * hu, 0.38 * up)]


VISOR_OUTLINE = _visor_outline()

# 16 x 10 frames.  '.' off, c cyan, w white, r pink, y amber.
EXPRESSIONS = {
    # 16 columns x 7 rows.  '.' off, c cyan, w white, r pink, y amber.
    "idle": [
        "................",
        "..cccc....cccc..",
        "..cccc....cccc..",
        "..cccc....cccc..",
        "................",
        "...c........c...",
        "....cccccccc....",
    ],
    "happy": [
        "................",
        "...cc......cc...",
        "..c..c....c..c..",
        ".c....c..c....c.",
        "................",
        "..c..........c..",
        "...cccccccccc...",
    ],
    "listening": [
        "..wwww....wwww..",
        ".wwwwww..wwwwww.",
        ".wwwwww..wwwwww.",
        ".wwwwww..wwwwww.",
        "..wwww....wwww..",
        "................",
        "......cccc......",
    ],
    "speaking": [
        "................",
        "..cccc....cccc..",
        "..cccc....cccc..",
        "..cccc....cccc..",
        "................",
        ".....cccccc.....",
        "....cccccccc....",
    ],
    "love": [
        "..rr.rr...rr.rr.",
        ".rrrrrrr.rrrrrrr",
        ".rrrrrrr.rrrrrrr",
        "..rrrrr...rrrrr.",
        "...rrr.....rrr..",
        "....r.......r...",
        "....cccccccc....",
    ],
    "sleepy": [
        ".............y..",
        "............yyy.",
        ".............y..",
        "..........y.....",
        ".........yyy....",
        "..........y.....",
        "..cccc....cccc..",
    ],
}
for _n, _f in EXPRESSIONS.items():
    assert len(_f) == 7 and all(len(r) == 16 for r in _f), _n


def build_face(expression: str | None = None) -> list[Body]:
    out = []
    t = Q["visor_t"]
    ex = EXPRESSIONS[expression or Q["expression"]]
    out.append(Body("visor_bezel",
                    conformal([(u * 1.05, v * 1.09) for (u, v) in VISOR_OUTLINE], 1.0, 1.0 + t * 0.8),
                    G["visor"] * 0.45, "dome3_dk", note="foam former"))
    out.append(Body("visor_glass", conformal(VISOR_OUTLINE, t + 1.5, 2.6 * t + 1.5),
                    G["visor"] * 0.55, "smoked", note="dark smoked PET"))

    cols, rows, p = Q["matrix_cols"], Q["matrix_rows"], Q["matrix_pitch"]
    w, h = cols * p, rows * p
    out.append(Body("pixel_screen",
                    conformal(rounded_rect_pts(w + 14, h + 14, 10, cv=Q["matrix_v"]),
                              0.8, 1.6), 0.0, "px_off", note="matrix backing"))
    m = G["pixel_face"] / (cols * rows)
    s = Q["pixel_size"]
    for r in range(rows):
        for c in range(cols):
            u = (c - (cols - 1) / 2) * p
            v = Q["matrix_v"] + ((rows - 1) / 2 - r) * p
            ch = ex[r][c]
            az, el = uv_to_azel(u, v)
            o, uu, vv, nn = frame(az, el, t + 1.6)
            dot = (cq.Workplane("XY").sketch().rect(s, s).vertices().fillet(s * 0.34)
                   .finalize().extrude(1.2).val())
            out.append(Body(f"px_{r:02d}_{c:02d}", place(dot, o, uu, vv, nn), m,
                            PIX_MAT.get(ch, "px_off")))
    az, el = uv_to_azel(0.0, -0.80 * Q["visor_down"])
    o, uu, vv, nn = frame(az, el, -4.0)
    out.append(Body("camera_lens",
                    place(cq.Workplane("XY").circle(Q["cam_d"] / 2).extrude(4).val(), o, uu, vv, nn),
                    0.0, "lens", note="camera, in the visor notch"))
    out.append(Body("camera_ring",
                    place(cq.Workplane("XY").circle(Q["cam_d"] / 2 + 3).circle(Q["cam_d"] / 2)
                          .extrude(3).val(), o, uu, vv, nn), 0.0, "gun"))
    return out


# --------------------------------------------------------------------------
# side flaps, torso and thrusters: reference shells, our hardware inside
# --------------------------------------------------------------------------
FLAP_PARTS = [("Side Flap ({s}1).stl", "ear3"), ("Side Flap ({s}2){p}.stl", "ear3"),
              ("Side Flap Arm Axis ({s}1).stl", "gun_dk"),
              ("Side Flap Arm Axis ({s}2).stl", "gun_dk"),
              ("Side Flap Arm Piston ({s}).stl", "plate_dk"),
              ("Side Flap Arm Piston Axis ({s}1).stl", "gun_dk"),
              ("Side Flap Arm Piston Axis ({s}2).stl", "gun_dk"),
              ("Side Flap Arm Wheel ({s}).stl", "plate_dk"),
              ("Side Flap Arm Wheel Axel ({s}).stl", "gold")]


def build_flaps() -> list[Body]:
    out = []
    for side in ("L", "R"):
        for i, (pat, mat) in enumerate(FLAP_PARTS):
            rel = "Head/Side Flap ({s})/".format(s=side) + pat.format(
                s=side, p=")" if side == "L" else "")
            mass = G["flap"] if i < 2 else 0.0
            out.append(Body(f"flap_{side.lower()}_{i}", RF.part(rel, A), mass, mat,
                            note="reference side flap and linkage" if i == 0 else ""))
    o, u, v, n = frame(Q["flap_az"], Q["flap_el0"], Q["servo_w"] / 2 + 4.0)
    sv = cq.Workplane("XY").box(Q["servo_l"], Q["servo_h"], Q["servo_w"]).val()
    out.append(Body("flap_servo_l", place(sv, o, u, v, n), G["flap_servo"], "gun_dk",
                    note="flap servo"))
    out.append(Body("flap_servo_r", place(sv, o, u, v, n).mirror("XZ"), G["flap_servo"], "gun_dk"))
    return out


def build_body() -> list[Body]:
    """Gondola: the reference torso shell, scaled down to something that flies."""
    k = Q["torso_scale"]
    sh = RF.load("Torso/Torso Core_.stl").transformed(
        scale=A / RF.REF_HEAD_R * k, rot_z=90.0,
        dz=Q["torso_z1"] - 2.5 * A / RF.REF_HEAD_R * k)
    lo, hi = sh.bbox()
    out = [Body("gondola", sh, G["gondola"] * 0.72, "gun",
                note=f"equipment bay, {hi[0]-lo[0]:.0f} dia x {hi[2]-lo[2]:.0f}")]
    for i in range(3):
        out.append(Body(f"gondola_clasp_{i}", RF.load("Torso/Torso Clasp (x3)_.stl").transformed(
            scale=A / RF.REF_HEAD_R * k, rot_z=90.0 + 120.0 * i,
            dz=Q["torso_z1"] - 2.5 * A / RF.REF_HEAD_R * k), G["gondola"] * 0.04, "plate_dk"))
    # the shell tapers, so take the accents' radius and height from the mesh
    rr = np.hypot(sh.verts[:, 0], sh.verts[:, 1])
    zc = float(sh.verts[rr.argmax(), 2])
    cr = float(rr.max())
    for sgn, side in ((+1, "l"), (-1, "r")):
        out.append(Body(f"accent_{side}", revolve_profile(
            [(cr * 0.985, zc + 0.20 * cr), (cr * 1.02, zc + 0.16 * cr),
             (cr * 1.02, zc - 0.16 * cr), (cr * 0.985, zc - 0.12 * cr)],
            angle=Q["accent_arc"], rot=sgn * Q["accent_az"] - Q["accent_arc"] / 2),
            0.0, "orange", note="colour accent"))
    o = Vector(cr * 1.0, 0, zc)
    out.append(Body("speaker_grille",
                    place(cq.Workplane("XY").circle(Q["spk_d"] / 2).extrude(3).val(), o,
                          Vector(0, 1, 0), Vector(0, 0, 1), Vector(1, 0, 0)),
                    0.0, "gun_dk", note="30 mm speaker"))
    return out


def prop(d: float, blades: int = 3) -> cq.Shape:
    """Large, slow, low-pitch prop - wide blades so it can turn slowly."""
    r = d / 2
    s = cq.Workplane("XY").cylinder(7.0, 5.0).val()
    for i in range(blades):
        bl = (cq.Workplane("XY").ellipseArc(r * 0.46, 9.5, 0, 360).close().extrude(1.4).val()
              .translate((0, 0, -0.7)).rotate((0, 0, 0), (1, 0, 0), 12)
              .translate((r * 0.52, 0, 0)).rotate((0, 0, 0), (0, 0, 1), 360.0 / blades * i))
        s = s.fuse(bl)
    return s


def thruster_frame(i: int):
    """(hub, ex, ey, ez) for one propeller: ez is the thrust axis, tilted
    `thr_tilt` below horizontal and pointing outward."""
    az = Q["thr_az0"] + 360.0 / Q["thr_n"] * i
    a, t = az * D2R, Q["thr_tilt"] * D2R
    hub = Vector(Q["thr_r"] * math.cos(a), Q["thr_r"] * math.sin(a), Q["thr_z"])
    ez = Vector(math.cos(t) * math.cos(a), math.cos(t) * math.sin(a), -math.sin(t))
    ex = Vector(-math.sin(a), math.cos(a), 0.0)
    return hub, ex, ez.cross(ex), ez


def build_thrusters() -> list[Body]:
    """Three propellers on short arms: quiet, guarded, and bidirectional, so the
    same three motors give forward, sideways, yaw and a gentle push up or down."""
    out = []
    rg = Q["prop_d"] / 2 + Q["guard_gap"]
    k = A / RF.REF_HEAD_R * Q["pod_scale"]
    for i in range(Q["thr_n"]):
        hub, ex, ey, ez = thruster_frame(i)
        az = Q["thr_az0"] + 360.0 / Q["thr_n"] * i
        # motor pod: the reference nacelle, shrunk to a motor fairing
        pod = RF.load("Torso/Thruster Body (x3)_.stl").transformed(scale=k, rot_z=90.0)
        lo, hi = pod.bbox()
        pod = pod.transformed(dx=-(lo[0] + hi[0]) / 2, dy=-(lo[1] + hi[1]) / 2,
                              dz=-(lo[2] + hi[2]) / 2)
        out.append(Body(f"motor_pod_{i}", pod.transformed(rot_z=az, dx=hub.x, dy=hub.y,
                                                          dz=hub.z), 0.0, "gun",
                        note="motor pod"))
        out.append(Body(f"motor_{i}", place(
            cq.Workplane("XY").circle(Q["motor_d"] / 2).extrude(Q["motor_l"]).val(),
            hub, ex, ey, ez), G["thruster"] * 0.55, "gun_dk", note="1104 brushless, 1S"))
        out.append(Body(f"prop_{i}", place(prop(Q["prop_d"]).translate((0, 0, Q["motor_l"] + 8)),
                                           hub, ex, ey, ez), G["thruster"] * 0.30, "prop",
                        note="90 mm prop, about 3000 rpm"))
        ring = (cq.Solid.makeTorus(rg, Q["guard_wire"] / 2)
                .translate((0, 0, Q["motor_l"] + 8)))
        out.append(Body(f"guard_{i}", place(ring, hub, ex, ey, ez), G["guard"] * 0.6, "plate_dk",
                        note="wire guard ring"))
        for s3 in range(3):
            sp = (cq.Workplane("XY").cylinder(rg, 1.8).val()
                  .rotate((0, 0, 0), (0, 1, 0), 90).translate((rg / 2, 0, Q["motor_l"] + 8))
                  .rotate((0, 0, 0), (0, 0, 1), 120 * s3 + 30))
            out.append(Body(f"guard_spoke_{i}_{s3}", place(sp, hub, ex, ey, ez), 0.0, "plate_dk"))
        out.append(Body(f"esc_{i}", place(cq.Workplane("XY", origin=(0, 0, -14))
                                          .box(18, 10, 3).val(), hub, ex, ey, ez),
                        G["thruster"] * 0.15, "pcb", note="bidirectional 1S ESC"))
        # arm back to the gondola
        gr = 0.45 * A
        arm_len = Q["thr_r"] - gr + 20
        arm = (cq.Workplane("XY").cylinder(arm_len, Q["arm_d"] / 2).val()
               .rotate((0, 0, 0), (0, 1, 0), 90)
               .translate((Q["thr_r"] - arm_len / 2 + 6, 0, Q["thr_z"] + 6))
               .rotate((0, 0, 0), (0, 0, 1), az))
        out.append(Body(f"arm_{i}", arm, G["guard"] * 0.4, "carbon", note="carbon arm"))
    return out


def build_internals() -> list[Body]:
    # Everything heavy sits aft AND low: aft because the visor and its pixel face
    # hang far forward, low because a balloon's righting lever is the gap between
    # the centre of buoyancy (high, inside the envelope) and the centre of mass.
    z = Q["torso_z1"] - 0.26 * A
    return [
        Body("board_xiao", cq.Workplane("XY", origin=(-0.16 * A, 0, z + 26)).box(21, 17.5, 15).val(),
             G["board"], "gun_dk", note="XIAO ESP32S3 Sense, aft for trim"),
        Body("battery", cq.Workplane("XY", origin=(-0.18 * A, 0, z)).box(62, 36, 12).val(),
             G["battery"], "gun_dk", note="1S 2000 mAh, aft for trim"),
        Body("amp", cq.Workplane("XY", origin=(-0.10 * A, 0.12 * A, z + 8)).box(19.4, 17.8, 3).val(),
             G["amp"], "pcb"),
        Body("speaker", cq.Workplane("XY", origin=(0.20 * A, 0, z + 20)).circle(15).extrude(8).val(),
             G["speaker"], "gun_dk"),
        Body("wiring", cq.Workplane("XY", origin=(0, 0, Q["torso_z1"] - 20)).circle(0.30 * A).circle(0.30 * A - 6)
             .extrude(4).val(), G["wiring"], "gun_dk", note="loom to the dock plate"),
        Body("misc", cq.Workplane("XY", origin=(0, 0, Q["torso_z1"] - 60)).circle(50)
             .extrude(3).val(), G["misc"], "gun_dk", note="glue, connectors, tape"),
    ]


def build_ballast(bodies) -> list[Body]:
    """Trim ballast: brass beads in a pouch on the floor of the gondola.

    Its x is solved so the centre of mass sits on the vertical axis - the face
    hangs a long way forward - and it rides as low as the gondola allows, which
    is also what lengthens the righting lever."""
    mb = Q["ballast_g"]
    if mb <= 0:
        return []
    mx = sum(b.mass * b.shape.Center().x for b in bodies)
    x = max(-0.40 * A, min(0.40 * A, -mx / mb))
    zb = Q["torso_z1"] - 0.30 * A
    vol = mb / 8.4 * 1000.0                      # brass
    ln = 0.10 * A
    r = math.sqrt(vol / (math.pi * ln))
    pouch = (cq.Workplane("YZ", origin=(x - ln / 2, 0, zb)).circle(r).extrude(ln).val())
    return [Body("ballast", pouch, mb, "gold",
                 note=f"{mb:.0f} g brass beads at x = {x:+.0f}, z = {zb:+.0f}")]


def build_dock3(z_ceiling: float | None = None) -> list[Body]:
    if z_ceiling is None:
        z_ceiling = C + Q["top_plate_t"] + 1.8
    d, dep, w = 280.0, 34.0, 3.5
    body = revolve_profile([(0, 0), (d / 2, 0), (d / 2 - 10, dep * 0.55),
                            (d / 2 - 32, dep), (0, dep)])
    inner = revolve_profile([(0, 0), (d / 2 - w, 0), (d / 2 - 10 - w, dep * 0.55),
                             (d / 2 - 32 - w, dep - w), (0, dep - w)])
    dish = body.cut(inner).fuse(
        cq.Workplane("XY", origin=(0, 0, dep)).circle(d / 2 + 16).extrude(w).val()
    ).translate((0, 0, z_ceiling))
    out = [Body("dock_dish", dish, 0.0, "plate", "dock", note="280 dia x 34 deep, 3D printed")]
    out.append(Body("dock_magnet", cq.Workplane("XY", origin=(0, 0, z_ceiling)).circle(24)
                    .circle(12).extrude(5).val(), 0.0, "plate_dk", "dock", note="ring magnet"))
    out.append(Body("dock_pin_centre", cq.Workplane("XY", origin=(0, 0, z_ceiling - 10))
                    .circle(1.8).extrude(10).val(), 0.0, "gold", "dock", note="+5 V pogo pin"))
    for i in range(3):
        a = 2 * math.pi * i / 3 + math.pi / 6
        out.append(Body(f"dock_pin_gnd_{i}", cq.Workplane(
            "XY", origin=(44 * math.cos(a), 44 * math.sin(a), z_ceiling - 10))
            .circle(1.8).extrude(10).val(), 0.0, "gold", "dock", note="GND pogo pin"))
    return out


def build_v3(expression: str | None = None) -> list[Body]:
    b = []
    b += build_dome()
    b += build_top_plate()
    b += build_face(expression)
    b += build_flaps()
    b += build_body()
    b += build_thrusters()
    b += build_internals()
    b += build_ballast(b)
    return b


if __name__ == "__main__":
    import time
    t0 = time.time()
    bodies = build_v3()
    tot = sum(x.mass for x in bodies)
    lo, hi = Q["helium_g_per_l"]
    v = dome_volume()
    print(f"{len(bodies)} bodies in {time.time()-t0:.1f}s")
    print(f"envelope {v:.0f} L, {dome_area():.2f} m2, skin {envelope_mass():.1f} g")
    print(f"lift {v*lo:.0f}-{v*hi:.0f} g   mass {tot:.1f} g (incl. {Q['ballast_g']:.0f} g ballast)")
