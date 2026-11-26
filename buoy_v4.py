"""Buoy Home Mk4 - parametric model of the flyable version.

Same silhouette as Mk3, but the torso is part of the gas envelope instead of a
printed shell, the flap linkage is gone, and every structural mass is derived
from an area times an areal density.  Run `python buoy_v4.py` for a build check.
"""
from __future__ import annotations

import math
import os

import cadquery as cq
import numpy as np
from cadquery import Vector

from buoy_model import Body, Mat, MATS, place, sphere
from buoy_v3 import EXPRESSIONS, PIX_MAT
from buoy_v4_params import V4 as Q, AREAL, PARTS, PROFILE_LOWER, ENVELOPE_FILM, PROP_DENSITY

D2R = math.pi / 180.0
A = Q["dome_a"]
C = Q["dome_c"]
UPD = A * math.pi / 180.0

MATS.update({
    "film_blue":  Mat((0.11, 0.40, 0.84), rough=0.22, metal=0.30),
    "film_dk":    Mat((0.06, 0.22, 0.58), rough=0.26, metal=0.30),
    "film_white": Mat((0.84, 0.87, 0.90), rough=0.34, metal=0.20),
    "film_grey":  Mat((0.55, 0.59, 0.64), rough=0.32, metal=0.30),
    "film_orange": Mat((0.94, 0.42, 0.08), rough=0.30, metal=0.15),
    "film_fin":   Mat((0.10, 0.36, 0.78), rough=0.24, metal=0.30, alpha=0.88),
    "foam":       Mat((0.90, 0.91, 0.94), rough=0.80),
    "carbon4":    Mat((0.13, 0.14, 0.17), rough=0.34),
    "smoked4":    Mat((0.030, 0.050, 0.105), rough=0.05, alpha=0.86),
    "lens4":      Mat((0.04, 0.07, 0.10), rough=0.08, metal=0.3),
    "metal4":     Mat((0.33, 0.36, 0.41), rough=0.36, metal=0.65),
    "gold4":      Mat((0.83, 0.66, 0.28), rough=0.22, metal=1.0),
    "pcb4":       Mat((0.10, 0.35, 0.28), rough=0.55),
})


# --------------------------------------------------------------------------
# envelope: one two-lobe gas volume
# --------------------------------------------------------------------------
def ellipsoid(a: float, c: float) -> cq.Shape:
    return sphere(a).transformGeometry(cq.Matrix([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, c / a, 0]]))


def profile(n: int = 72):
    """(r, z) of the envelope meridian, head pole first."""
    pts = [(A * math.cos(90.0 * (1 - i / n) * D2R), C * math.sin(90.0 * (1 - i / n) * D2R))
           for i in range(n + 1)]
    pts += [(r * A, z * A) for (r, z) in PROFILE_LOWER]
    return pts


def _lower_t(t: float):
    """Point a fraction t along the lower (below-equator) part of the profile."""
    low = [(A, 0.0)] + [(r * A, z * A) for (r, z) in PROFILE_LOWER]
    d = np.cumsum([0.0] + [math.hypot(b[0] - a[0], b[1] - a[1])
                           for a, b in zip(low[:-1], low[1:])])
    s = t * d[-1]
    i = int(np.searchsorted(d, s, side="right")) - 1
    i = max(0, min(i, len(low) - 2))
    f = (s - d[i]) / max(d[i + 1] - d[i], 1e-9)
    return (low[i][0] + f * (low[i + 1][0] - low[i][0]),
            low[i][1] + f * (low[i + 1][1] - low[i][1]))


def envelope() -> cq.Shape:
    return (cq.Workplane("XZ").polyline(profile()).close()
            .revolve(360, (0, 0), (0, 1)).val())


def volume_l() -> float:
    p = profile()
    return sum(math.pi * (a * a + a * b + b * b) / 3.0 * (za - zb)
               for (a, za), (b, zb) in zip(p[:-1], p[1:])) / 1e6


def volume_l_head() -> float:
    """Volume of the head lobe alone, above the equator."""
    return 2.0 / 3.0 * math.pi * A ** 2 * C / 1e6


def area_m2() -> float:
    p = profile()
    return sum(math.pi * (a + b) * math.hypot(b - a, zb - za)
               for (a, za), (b, zb) in zip(p[:-1], p[1:])) / 1e6


def frontal_area_m2() -> float:
    """Horizontal projected area of the envelope meridian (excludes appendages)."""
    p = profile()
    return sum((a + b) * (za - zb)
               for (a, za), (b, zb) in zip(p[:-1], p[1:])) / 1e6


def mass_center(body: Body) -> Vector:
    """Uniform film is distributed over the surface, not the gas-volume solid.

    The seam multiplier is assumed uniform; local patches remain a trim uncertainty.
    Other bodies retain their geometric centroid approximation.
    """
    if body.name != "envelope":
        return body.shape.Center()
    area = moment = 0.0
    p = profile()
    for (a, za), (b, zb) in zip(p[:-1], p[1:]):
        da = math.pi * (a + b) * math.hypot(b - a, zb - za)
        z = za + (zb - za) * (a + 2 * b) / (3 * (a + b))
        area += da
        moment += da * z
    return Vector(0, 0, moment / area)


def envelope_mass() -> float:
    return area_m2() * AREAL[ENVELOPE_FILM] * Q["seam_factor"]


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


_EL = np.linspace(0.0, 90.0, 2001)
_S = np.concatenate([[0.0], np.cumsum(np.full(2000, A * math.radians(90.0 / 2000)))])


def uv_to_azel(u, v, az0=0.0, el0=None):
    el0 = Q["visor_el"] if el0 is None else el0
    return az0 + u / UPD, float(np.interp(np.interp(el0, _EL, _S) + v, _S, _EL))


def conformal(outline_uv, t0, t1, az0=0.0, el0=None) -> cq.Shape:
    """Panel of the head lobe's surface between offsets t0..t1 (elevation >= 0)."""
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


def gore(t0: float, t1: float, proud: float = 0.5, angle: float = 360.0, rot: float = 0.0,
         steps: int = 24) -> cq.Shape:
    """A printed band of the envelope film - colour only, no mass."""
    inner = [_lower_t(t0 + (t1 - t0) * i / steps) for i in range(steps + 1)]
    outer = []
    for (r, z) in reversed(inner):
        d = math.hypot(r, z) or 1.0
        outer.append((r * (1 + proud / d), z * (1 + proud / d)))
    return revolve_profile(inner + outer, angle=angle, rot=rot)


def head_band(el0: float, el1: float, proud: float = 0.5, steps: int = 24) -> cq.Shape:
    inner = [(surf(0, el0 + (el1 - el0) * i / steps).x,
              surf(0, el0 + (el1 - el0) * i / steps).z) for i in range(steps + 1)]
    outer = [(surf(0, el0 + (el1 - el0) * i / steps, proud).x,
              surf(0, el0 + (el1 - el0) * i / steps, proud).z) for i in range(steps, -1, -1)]
    return revolve_profile(inner + outer)


def build_envelope() -> list[Body]:
    """The whole gas volume, plus the printed gores that give it its colours."""
    out = [Body("envelope", envelope(), envelope_mass(), "film_blue",
                note=f"{2*A:.0f} wide x {A*(1+1.095):.0f} tall two-lobe envelope, "
                     f"{volume_l():.0f} L, {area_m2():.2f} m2 of 12 um PET")]
    out.append(Body("gore_cap", head_band(Q["cap_el0"], 90.0, 0.6), 0.0, "film_white",
                    note="white top gore (printed, not a shell)"))
    out.append(Body("gore_rim", head_band(0.0, Q["rim_el"], 0.7), 0.0, "film_dk",
                    note="rim gore at the equator seam"))
    out.append(Body("gore_torso", gore(0.42, 0.985, 0.6), 0.0, "film_grey",
                    note="grey torso gore - the torso is gas, not a fairing"))
    for sgn, side in ((+1, "l"), (-1, "r")):
        out.append(Body(f"gore_accent_{side}",
                        gore(Q["accent_t0"], Q["accent_t1"], 0.9, angle=Q["accent_arc"],
                             rot=sgn * Q["accent_az"] - Q["accent_arc"] / 2),
                        0.0, "film_orange", note="orange accent gore"))
    return out


# --------------------------------------------------------------------------
# face
# --------------------------------------------------------------------------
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


def visor_area_m2() -> float:
    hu = Q["visor_half_az"] * UPD
    return (1.9 * hu) * (Q["visor_up"] + Q["visor_down"]) * 0.82 / 1e6


def face_masses():
    """(backing, film, leds, wire) in grams, derived from areas and part counts."""
    a = visor_area_m2()
    back = a * AREAL["depron_2mm"]
    film = a * AREAL["pet_50um"]
    n = Q["matrix_cols"] * Q["matrix_rows"]
    leds = n * PARTS["led"]
    wire = PARTS["led_grid_wire"] + PARTS["connectors"]
    return back, film, leds, wire


def build_face(expression: str | None = None) -> list[Body]:
    out = []
    t = Q["visor_t"]
    ex = EXPRESSIONS[expression or Q["expression"]]
    back, film, leds, wire = face_masses()
    out.append(Body("visor_backing",
                    conformal([(u * 1.05, v * 1.09) for (u, v) in VISOR_OUTLINE], 0.0, t * 0.55),
                    back, "foam", note="2 mm Depron former, bonded to the film"))
    out.append(Body("visor_film", conformal(VISOR_OUTLINE, t * 0.5, t + 1.0), film, "smoked4",
                    note="50 um smoked PET"))
    cols, rows, p = Q["matrix_cols"], Q["matrix_rows"], Q["matrix_pitch"]
    w, h = cols * p, rows * p
    out.append(Body("pixel_backing",
                    conformal(rounded_rect_pts(w + 12, h + 12, 9, cv=Q["matrix_v"]),
                              t * 0.3, t * 0.45), 0.0, "pcb4", note="LED harness backing"))
    m = (leds + wire) / (cols * rows)
    s = Q["pixel_size"]
    for r in range(rows):
        for c in range(cols):
            u = (c - (cols - 1) / 2) * p
            v = Q["matrix_v"] + ((rows - 1) / 2 - r) * p
            az, el = uv_to_azel(u, v)
            o, uu, vv, nn = frame(az, el, t + 1.2)
            dot = (cq.Workplane("XY").sketch().rect(s, s).vertices().fillet(s * 0.34)
                   .finalize().extrude(1.0).val())
            out.append(Body(f"px_{r:02d}_{c:02d}", place(dot, o, uu, vv, nn), m,
                            PIX_MAT.get(ex[r][c], "px_off")))
    az, el = uv_to_azel(0.0, -0.80 * Q["visor_down"])
    o, uu, vv, nn = frame(az, el, t * 0.5)
    out.append(Body("camera_lens",
                    place(cq.Workplane("XY").circle(Q["cam_d"] / 2).extrude(3).val(),
                          o, uu, vv, nn), 0.0, "lens4", note="camera, in the visor notch"))
    out.append(Body("camera_ring",
                    place(cq.Workplane("XY").circle(Q["cam_d"] / 2 + 2.5).circle(Q["cam_d"] / 2)
                          .extrude(2.5).val(), o, uu, vv, nn), 0.0, "metal4"))
    return out


# --------------------------------------------------------------------------
# fins: film over a carbon spar
# --------------------------------------------------------------------------
def fin_blade(az: float) -> cq.Shape:
    n = 7
    wires = []
    for i in range(n):
        f = i / (n - 1)
        el = Q["fin_el0"] + (Q["fin_el1"] - Q["fin_el0"]) * f
        r = Q["fin_r0"] + (Q["fin_r1"] - Q["fin_r0"]) * f
        e, a = el * D2R, az * D2R
        o = Vector(r * math.cos(e) * math.cos(a), r * math.cos(e) * math.sin(a), r * math.sin(e))
        de = (Q["fin_el1"] - Q["fin_el0"]) * D2R
        dr = Q["fin_r1"] - Q["fin_r0"]
        t = Vector(dr * math.cos(e) * math.cos(a) - r * math.sin(e) * de * math.cos(a),
                   dr * math.cos(e) * math.sin(a) - r * math.sin(e) * de * math.sin(a),
                   dr * math.sin(e) + r * math.cos(e) * de).normalized()
        xd = Vector(-math.sin(a), math.cos(a), 0.0)
        pl = cq.Plane(origin=o.toTuple(), xDir=xd.toTuple(), normal=t.toTuple())
        shape = 1.0 - 0.55 * (f - 0.35) ** 2 / 0.42
        wd = (Q["fin_w0"] + (Q["fin_w1"] - Q["fin_w0"]) * f) * shape
        th = Q["fin_t"] * (1.0 - 0.45 * f)
        pts = rounded_rect_pts(wd, th, min(wd, th) / 2 * 0.95)
        wires.append(cq.Wire.makePolygon([pl.toWorldCoords(q) for q in pts], close=True))
    return cq.Solid.makeLoft(wires)


def fin_mass() -> float:
    """Film skin over a 1 mm carbon spar around the perimeter."""
    span = (Q["fin_r1"] - Q["fin_r0"]) + A * abs(Q["fin_el0"] - Q["fin_el1"]) * D2R
    chord = (Q["fin_w0"] + Q["fin_w1"]) / 2
    a = span * chord / 1e6
    return a * 2 * AREAL["pet_25um"] + (2 * span + 2 * chord) / 1000 * PARTS["carbon_rod_gm"]


def build_fins() -> list[Body]:
    out = []
    fm = fin_mass()
    blade = fin_blade(Q["fin_az"])
    out.append(Body("fin_l", blade, fm, "film_fin", note="25 um film over a 1 mm carbon spar"))
    out.append(Body("fin_r", blade.mirror("XZ"), fm, "film_fin"))
    o, u, v, n = frame(Q["fin_az"], Q["fin_el0"], Q["servo_w"] / 2 + 3.0)
    sv = cq.Workplane("XY").box(Q["servo_l"], Q["servo_h"], Q["servo_w"]).val()
    out.append(Body("fin_servo_l", place(sv, o, u, v, n), PARTS["servo"], "metal4",
                    note="fin servo, taped to the film"))
    out.append(Body("fin_servo_r", place(sv, o, u, v, n).mirror("XZ"), PARTS["servo"], "metal4"))
    hinge = cq.Workplane("XY").cylinder(0.34 * A, 1.5).val()
    out.append(Body("fin_spar_l", place(hinge, o, v, n, u), 0.0, "carbon4"))
    out.append(Body("fin_spar_r", place(hinge, o, v, n, u).mirror("XZ"), 0.0, "carbon4"))
    return out


# --------------------------------------------------------------------------
# waist ring, gondola, propulsion
# --------------------------------------------------------------------------
def ring_mass() -> float:
    return 2 * math.pi * Q["ring_r"] / 1000 * PARTS["carbon_rod_gm"] * 1.8   # rod + collar


def gondola_mass() -> float:
    w, l, h = Q["gond_w"], Q["gond_l"], Q["gond_h"]
    a = (w * l + 2 * (w + l) * h) / 1e6
    return a * AREAL["depron_3mm"] * 0.55 + a * AREAL["pet_25um"] * 0.45


def build_rig() -> list[Body]:
    out = []
    rr, rz = Q["ring_r"], Q["ring_z"]
    out.append(Body("waist_ring", cq.Solid.makeTorus(rr, Q["ring_d"] / 2).translate((0, 0, rz)),
                    ring_mass(), "carbon4",
                    note="1 mm carbon hoop in a foam collar; carries the motor arms"))
    zg = Q["gond_z"]
    tray = (cq.Workplane("XY", origin=(Q["gond_x"], 0, zg - Q["gond_h"] / 2))
            .box(Q["gond_l"], Q["gond_w"], Q["gond_h"])
            .edges("|Z").fillet(22).edges(">Z or <Z").fillet(8).val())
    out.append(Body("gondola", tray, gondola_mass(), "foam",
                    note="3 mm Depron tray + film shroud, taped to the bottom pole"))
    for i in range(3):
        a = (120.0 * i + 60.0) * D2R
        p0 = Vector(rr * math.cos(a) * 0.9, rr * math.sin(a) * 0.9, rz)
        p1 = Vector(Q["gond_x"] + Q["gond_l"] * 0.3 * math.cos(a),
                    Q["gond_w"] * 0.3 * math.sin(a), zg)
        d = p1 - p0
        stay = (cq.Workplane("XY").cylinder(d.Length, 0.9).val()
                .rotate((0, 0, 0), (0, 1, 0), 90))
        ez = d.normalized()
        ex = Vector(-math.sin(a), math.cos(a), 0.0)
        out.append(Body(f"stay_{i}", place(stay.rotate((0, 0, 0), (0, 1, 0), -90),
                                           p0 + d * 0.5, ex, ez.cross(ex), ez),
                        0.0, "carbon4", note="suspension line"))
    return out


_PROP_CACHE: dict = {}


def prop(d: float, blades: int = 3) -> cq.Shape:
    """The printable propeller from eng/props.py in the style set by prop_style
    (thrust along +Z).  The 100 mm vertical prop is always the plain 3-blade."""
    style = Q["prop_style"] if abs(d - Q["prop_d"]) < 1e-6 else "baseline"
    key = (style, d)
    if key not in _PROP_CACHE:
        import importlib, sys
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "eng"))
        P = importlib.import_module("props")
        if style == "toroidal":
            s = P.make_toroidal(d)
        elif style == "serrated":
            s = P.make_conventional(d, 3, serration=2.2)
        elif style == "2blade":
            s = P.make_conventional(d, 2)
        else:
            s = P.make_conventional(d, 3)
        _PROP_CACHE[key] = s
    return _PROP_CACHE[key]


def prop_mass(d: float) -> float:
    """[C] Current connected CAD volume times PLA density, in grams."""
    return prop(d).Volume() / 1000.0 * PROP_DENSITY


def thruster_frame(i: int):
    """(hub, ex, ey, ez): ez is the thrust axis.  Ring props 0..2 are tangential
    and horizontal on the waist ring; prop 3 is vertical under the gondola."""
    if i < Q["thr_n"]:
        az = Q["thr_az0"] + 360.0 / Q["thr_n"] * i
        a = az * D2R
        hub = Vector(Q["thr_r"] * math.cos(a), Q["thr_r"] * math.sin(a), Q["thr_z"])
        ez = Vector(-math.sin(a), math.cos(a), 0.0)              # tangential
        ex = Vector(0, 0, 1.0)
        return hub, ex, ez.cross(ex), ez
    hub = Vector(Q["vert_x"], 0, Q["vert_z"])
    ez = Vector(0, 0, -1.0)      # efficient direction pushes the robot DOWN: climbing is
    ex = Vector(1, 0, 0)         # free (buoyancy), holding and descending are not
    return hub, ex, ez.cross(ex), ez


def build_thrusters() -> list[Body]:
    """Layout L5: three tangential 90 mm props on the waist ring + one vertical
    100 mm prop under the gondola.  Bidirectional, wire guard rings."""
    out = []
    for i in range(Q["thr_n"] + 1):
        hub, ex, ey, ez = thruster_frame(i)
        D = Q["prop_d"] if i < Q["thr_n"] else Q["vert_prop_d"]
        rg = D / 2 + Q["guard_gap"]
        if i < Q["thr_n"]:
            az = Q["thr_az0"] + 360.0 / Q["thr_n"] * i
            a = az * D2R
            root = Vector(Q["ring_r"] * math.cos(a), Q["ring_r"] * math.sin(a), Q["ring_z"])
        else:
            root = Vector(Q["gond_x"] - Q["gond_l"] / 2 + 6, 0, Q["gond_z"] - Q["gond_h"] / 2)
        d = hub - root
        arm_g = d.Length / 1000 * PARTS["carbon_rod_gm"] * 2.4
        if d.Length > 2.0:
            arm = cq.Workplane("XY").cylinder(d.Length, Q["arm_d"] / 2).val()
            ez2 = d.normalized()
            ex2 = Vector(0, 0, 1.0) if abs(ez2.z) < 0.9 else Vector(1, 0, 0)
            ex2 = (ex2 - ez2 * ex2.dot(ez2)).normalized()
            out.append(Body(f"arm_{i}", place(arm, root + d * 0.5, ex2, ez2.cross(ex2), ez2),
                            arm_g, "carbon4", note="carbon arm"))
        out.append(Body(f"mount_{i}", place(cq.Workplane("XY").box(22, 18, 12).val(),
                                            hub - ez * 8, ex, ey, ez), 0.0, "foam"))
        out.append(Body(f"motor_{i}", place(
            cq.Workplane("XY").circle(Q["motor_d"] / 2).extrude(Q["motor_l"]).val(),
            hub, ex, ey, ez), PARTS["motor"], "metal4", note="1102 brushless, 1S"))
        out.append(Body(f"prop_{i}", place(prop(D).translate((0, 0, Q["motor_l"] + 6)),
                                           hub, ex, ey, ez), prop_mass(D), "prop",
                        note=f"{D:.0f} mm {Q['prop_style'] if D == Q['prop_d'] else 'baseline'} prop"))
        ring = cq.Solid.makeTorus(rg, Q["guard_wire"] / 2).translate((0, 0, Q["motor_l"] + 6))
        # Keep radial supports behind the entire rotating blade slab. Axial
        # standoffs join them to the rim outside the prop radius. Previously
        # the supports crossed the blade sweep in its own plane.
        prop_z = Q["motor_l"] + 6
        spoke_z = prop_z + prop(D).BoundingBox().zmin - 1.3 - Q["guard_axial_gap"]
        setback = prop_z - spoke_z
        guard_g = (2 * math.pi * rg + 3 * (rg + setback)) / 1000 * PARTS["carbon_rod_gm"]
        out.append(Body(f"guard_{i}", place(ring, hub, ex, ey, ez), guard_g, "carbon4",
                        note="1 mm carbon guard ring"))
        for s3 in range(3):
            sp = (cq.Workplane("XY").cylinder(rg, 1.3).val()
                  .rotate((0, 0, 0), (0, 1, 0), 90).translate((rg / 2, 0, spoke_z))
                  .rotate((0, 0, 0), (0, 0, 1), 120 * s3 + 30))
            out.append(Body(f"guard_spoke_{i}_{s3}", place(sp, hub, ex, ey, ez), 0.0, "carbon4"))
            standoff = (cq.Workplane("XY").cylinder(setback, 1.3).val()
                        .translate((rg, 0, (spoke_z + prop_z) / 2))
                        .rotate((0, 0, 0), (0, 0, 1), 120 * s3 + 30))
            out.append(Body(f"guard_standoff_{i}_{s3}", place(standoff, hub, ex, ey, ez),
                            0.0, "carbon4", note="mass included in guard"))
        out.append(Body(f"esc_{i}", place(cq.Workplane("XY", origin=(0, 0, -12))
                                          .box(16, 9, 3).val(), hub, ex, ey, ez),
                        PARTS["esc"], "pcb4", note="bidirectional 1S ESC"))
    return out


def build_dock_plate() -> list[Body]:
    z = C - 2.0
    out = [Body("dock_plate", cq.Workplane("XY", origin=(0, 0, z)).circle(42).extrude(5).val(),
                PARTS["dock_plate"], "foam", note="foam disc, copper tape, steel shim")]
    out.append(Body("dock_pad", cq.Workplane("XY", origin=(0, 0, z + 5)).circle(16)
                    .extrude(0.6).val(), 0.0, "gold4", note="+5 V contact"))
    out.append(Body("dock_ring", cq.Workplane("XY", origin=(0, 0, z + 5)).circle(38).circle(26)
                    .extrude(0.6).val(), 0.0, "gold4", note="GND ring"))
    return out


def build_internals() -> list[Body]:
    zg = Q["gond_z"] - Q["gond_h"] / 2
    return [
        Body("battery", cq.Workplane("XY", origin=(Q["gond_x"] - 0.34 * Q["gond_l"], 0, zg - 12)).box(62, 36, 12).val(),
             PARTS["battery"], "metal4", note="1S 2000 mAh, on the tray floor"),
        Body("board_xiao", cq.Workplane("XY", origin=(Q["gond_x"] + 0.22 * Q["gond_l"], 0, zg - 6)).box(21, 17.5, 15).val(),
             PARTS["board"], "pcb4", note="XIAO ESP32S3 Sense"),
        Body("amp", cq.Workplane("XY", origin=(Q["gond_x"] + 0.20 * Q["gond_l"], 26, zg + 6)).box(19.4, 17.8, 3).val(),
             PARTS["amp"], "pcb4"),
        Body("charger", cq.Workplane("XY", origin=(Q["gond_x"] - 0.05 * Q["gond_l"], -30, zg + 4)).box(26, 17, 4).val(),
             PARTS["charger"], "pcb4", note="TP4056 1 A"),
        Body("imu", cq.Workplane("XY", origin=(Q["gond_x"] + 0.05 * Q["gond_l"], 0, zg + 14)).box(10, 10, 2).val(),
             PARTS["imu"], "pcb4", note="ICM-42688"),
        Body("tof", cq.Workplane("XY", origin=(Q["gond_x"] + 0.40 * Q["gond_l"], -20, zg - 20)).box(13, 10, 2).val(),
             PARTS["tof"], "pcb4", note="VL53L1X, down"),
        Body("speaker", cq.Workplane("XY", origin=(Q["gond_x"] + 0.30 * Q["gond_l"], 0, zg + 10)).circle(15).extrude(8).val(),
             PARTS["speaker"], "metal4", note="30 mm, facing forward"),
        Body("wiring", cq.Workplane("XY", origin=(0, 0, Q["ring_z"])).circle(Q["ring_r"] * 0.5)
             .circle(Q["ring_r"] * 0.5 - 4).extrude(3).val(), PARTS["wiring"], "metal4",
             note="loom to the dock plate and the arms"),
        Body("misc", cq.Workplane("XY", origin=(Q["gond_x"], 0, zg + 20)).circle(34).extrude(3).val(),
             PARTS["misc"], "foam", note="glue, tape, reinforcement patches"),
        Body("reserve", cq.Workplane("XY", origin=(Q["gond_x"] - 20, 0, zg + 24)).box(30, 30, 3).val(),
             PARTS["reserve"], "foam", note="explicit design reserve [E], placed in the gondola"),
    ]


def build_ballast(bodies) -> list[Body]:
    mb = Q["ballast_g"]
    if mb <= 0:
        return []
    mx = sum(b.mass * b.shape.Center().x for b in bodies)
    x = Q["gond_x"] + max(-Q["gond_l"] * 0.45, min(Q["gond_l"] * 0.45,
                                                  -mx / mb - Q["gond_x"]))
    zb = Q["gond_z"] - Q["gond_h"] * 0.92
    vol = mb / 8.4 * 1000.0
    ln = 26.0
    r = math.sqrt(vol / (math.pi * ln))
    pouch = cq.Workplane("YZ", origin=(x - ln / 2, 0, zb)).circle(r).extrude(ln).val()
    return [Body("ballast", pouch, mb, "gold4",
                 note=f"{mb:.0f} g brass beads at x = {x:+.0f}, trims pitch and buoyancy")]


def build_v4(expression: str | None = None) -> list[Body]:
    b = []
    b += build_envelope()
    b += build_face(expression)
    b += build_fins()
    b += build_rig()
    b += build_thrusters()
    b += build_dock_plate()
    b += build_internals()
    b += build_ballast(b)
    return b


if __name__ == "__main__":
    import time
    t0 = time.time()
    bodies = build_v4()
    tot = sum(x.mass for x in bodies)
    v = volume_l()
    lo, hi = Q["helium_g_per_l"]
    print(f"{len(bodies)} bodies in {time.time()-t0:.1f}s")
    print(f"envelope {v:.0f} L, {area_m2():.2f} m2, skin {envelope_mass():.1f} g")
    print(f"lift {v*lo:.0f}-{v*hi:.0f} g   mass {tot:.1f} g (incl. {Q['ballast_g']:.0f} g ballast)")
