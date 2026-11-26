"""Floaty - parametric 3D model (CadQuery).

Every row of the spec's Geometry table is built as its own named body.
Run `python cad/mk1/model.py` for a quick build check.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

import cadquery as cq
from cadquery import Vector
from OCP.gp import gp_Trsf

from cad.mk1.params import P, MASS

D2R = math.pi / 180.0


# --------------------------------------------------------------------------
# materials (used by the renderer; purely cosmetic)
# --------------------------------------------------------------------------
@dataclass
class Mat:
    color: tuple = (0.8, 0.8, 0.8)
    rough: float = 0.45
    alpha: float = 1.0
    emissive: tuple | None = None
    metal: float = 0.0


MATS = {
    "skin":      Mat((0.70, 0.80, 0.93), rough=0.30, metal=0.18),   # pearl / pale blue
    "seam":      Mat((0.62, 0.72, 0.87), rough=0.38),
    "foam":      Mat((0.93, 0.94, 0.96), rough=0.80),
    "visor":     Mat((0.045, 0.065, 0.135), rough=0.08, alpha=0.82),  # dark smoked PET
    "bezel":     Mat((0.20, 0.27, 0.42), rough=0.30),
    "glow":      Mat((0.25, 0.85, 1.00), rough=0.30, emissive=(0.40, 0.95, 1.05)),
    "pill":      Mat((0.20, 0.72, 0.95), rough=0.20, alpha=0.78, emissive=(0.30, 0.82, 1.00)),
    "glow_dim":  Mat((0.06, 0.12, 0.18), rough=0.30),
    "copper":    Mat((0.85, 0.55, 0.30), rough=0.25, metal=0.9),
    "steel":     Mat((0.70, 0.72, 0.76), rough=0.30, metal=1.0),
    "carbon":    Mat((0.13, 0.14, 0.16), rough=0.35),
    "motor":     Mat((0.30, 0.32, 0.36), rough=0.35, metal=0.7),
    "prop":      Mat((0.18, 0.20, 0.24), rough=0.30, alpha=0.9),
    "guard":     Mat((0.35, 0.38, 0.44), rough=0.35),
    "film":      Mat((0.66, 0.84, 0.97), rough=0.15, alpha=0.30),   # tentacles
    "pcb":       Mat((0.10, 0.35, 0.28), rough=0.55),
    "battery":   Mat((0.25, 0.26, 0.30), rough=0.50),
    "servo":     Mat((0.16, 0.17, 0.20), rough=0.45),
    "brass":     Mat((0.80, 0.63, 0.25), rough=0.30, metal=1.0),
    "dock":      Mat((0.88, 0.89, 0.92), rough=0.60),
    "wire":      Mat((0.85, 0.30, 0.25), rough=0.50),
}


@dataclass
class Body:
    name: str
    shape: cq.Shape
    mass: float = 0.0          # g
    mat: str = "foam"
    group: str = "robot"       # robot | dock | check | print
    note: str = ""


# --------------------------------------------------------------------------
# bell surface helpers
# --------------------------------------------------------------------------
A = P["bell_a"]
C = P["bell_c"]


def surf(az_deg: float, el_deg: float, out: float = 0.0) -> Vector:
    """Point on the bell at (azimuth, elevation), pushed `out` mm along the normal."""
    az, el = az_deg * D2R, el_deg * D2R
    p = Vector(A * math.cos(el) * math.cos(az), A * math.cos(el) * math.sin(az), C * math.sin(el))
    return p + normal(az_deg, el_deg) * out


def normal(az_deg: float, el_deg: float) -> Vector:
    az, el = az_deg * D2R, el_deg * D2R
    n = Vector(math.cos(el) * math.cos(az) / A, math.cos(el) * math.sin(az) / A, math.sin(el) / C)
    return n.normalized()


def frame(az_deg: float, el_deg: float, out: float = 0.0):
    """Local frame on the skin: u = azimuthal tangent, v = meridian up, n = outward."""
    az = az_deg * D2R
    n = normal(az_deg, el_deg)
    u = Vector(-math.sin(az), math.cos(az), 0.0)
    v = n.cross(u)          # right-handed: u x v = n
    return surf(az_deg, el_deg, out), u, v, n


def place(shape, origin: Vector, ex: Vector, ey: Vector, ez: Vector):
    """Move a shape built in local XYZ into the frame (ex, ey, ez) at `origin`."""
    t = gp_Trsf()
    t.SetValues(ex.x, ey.x, ez.x, origin.x,
                ex.y, ey.y, ez.y, origin.y,
                ex.z, ey.z, ez.z, origin.z)
    return shape.moved(cq.Location(t))


def project_to_bell(p: Vector, out: float = 0.0) -> Vector:
    """Push a point radially onto the bell surface (then out along the normal)."""
    s = 1.0 / math.sqrt((p.x / A) ** 2 + (p.y / A) ** 2 + (p.z / C) ** 2)
    q = p.multiply(s)
    el = math.degrees(math.asin(max(-1.0, min(1.0, q.z / C))))
    az = math.degrees(math.atan2(q.y, q.x))
    return q + normal(az, el) * out


# The bell is an oblate ellipsoid.  Booleans against a nearly-tangent offset
# ellipsoid are numerically nasty, so every bell feature (skin, seam ribs, visor,
# former) is cut in "sphere space" - where the bell is an exact sphere of radius
# bell_a - and the result is then squashed in Z by SZ = bell_c / bell_a.
SZ = C / A


def sphere(r: float) -> cq.Shape:
    return cq.Workplane("XY").sphere(r).val()


def squash(shape: cq.Shape) -> cq.Shape:
    return shape.transformGeometry(cq.Matrix([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, SZ, 0]]))


def sph_pt(az_deg: float, el_deg: float, r: float) -> Vector:
    az, el = az_deg * D2R, el_deg * D2R
    return Vector(r * math.cos(el) * math.cos(az), r * math.cos(el) * math.sin(az), r * math.sin(el))


def ellipsoid(a: float, c: float) -> cq.Shape:
    """Ellipsoid with semi-axes (a, a, c)."""
    return sphere(a).transformGeometry(cq.Matrix([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, c / a, 0]]))


def rounded_rect(w: float, h: float, r: float) -> cq.Workplane:
    return cq.Workplane("XY").rect(w, h).val() and cq.Workplane("XY").sketch().rect(w, h).vertices().fillet(r).finalize()


def _rr(wp: cq.Workplane, w: float, h: float, r: float) -> cq.Workplane:
    """Rounded rectangle on the given workplane."""
    return wp.rect(w, h).wires().toPending() if r <= 0 else wp.sketch().rect(w, h).vertices().fillet(r).finalize()


def chord(arc: float, radius: float) -> float:
    """Flat chord that spans `arc` of surface length on a circle of `radius`."""
    return 2.0 * radius * math.sin(arc / (2.0 * radius))


# --------------------------------------------------------------------------
# bodies
# --------------------------------------------------------------------------
def build_bell() -> list[Body]:
    core = sphere(A)
    bell = squash(core)
    out = []
    # seam ribs: thin meridian ridges every 360/n deg of azimuth, like balloon gores.
    # Revolved directly (no booleans) so the sliver stays a clean solid.
    p = P["seam_proud"]
    dth = math.degrees(2 * math.asin(P["seam_width"] / 2 / A))
    prof = (cq.Workplane("XZ").moveTo(0, -A).radiusArc((0, A), A)
            .lineTo(0, A + p).radiusArc((0, -(A + p)), A + p).close())
    rib0 = prof.revolve(dth, (0, 0), (0, 1)).val()
    ribs = [squash(rib0.rotate((0, 0, 0), (0, 0, 1), 360.0 / P["bell_seams"] * i + P["seam_offset"] - dth / 2))
            for i in range(P["bell_seams"])]
    out.append(Body("bell", bell, MASS["bell"], "skin", note="12 um metallized PET, 84.5 L"))
    for i, r in enumerate(ribs):
        out.append(Body(f"bell_seam_{i}", r, 0.0, "seam"))
    return out


def build_crown() -> list[Body]:
    z0 = C  # top pole
    disc = cq.Workplane("XY", origin=(0, 0, z0)).circle(P["crown_disc_d"] / 2).extrude(P["crown_disc_t"]).val()
    ztop = z0 + P["crown_disc_t"]
    pad = cq.Workplane("XY", origin=(0, 0, ztop)).circle(P["crown_pad_d"] / 2).extrude(P["crown_foil_t"]).val()
    ring = (cq.Workplane("XY", origin=(0, 0, ztop)).circle(P["crown_ring_od"] / 2)
            .circle(P["crown_ring_id"] / 2).extrude(P["crown_foil_t"]).val())
    # steel shim for the dock magnet: annulus around the centre pad, under the copper
    shim = (cq.Workplane("XY", origin=(0, 0, ztop - P["crown_shim_t"])).circle(P["crown_shim_d"] / 2)
            .circle(P["crown_pad_d"] / 2 + 0.5).extrude(P["crown_shim_t"]).val())
    return [
        Body("crown_cap_foam", disc, MASS["crown_cap"] - 0.5, "foam", note="insulating foam disc 60 x 3"),
        Body("crown_contact_pad", pad, 0.2, "copper", note="+5 V, 14 dia"),
        Body("crown_contact_ring", ring, 0.2, "copper", note="GND ring, 30-50 dia"),
        Body("crown_steel_shim", shim, 0.1, "steel", note="0.1 mm steel, pulled by the dock magnet"),
    ]


def _visor_plane():
    o, u, v, n = frame(P["visor_az"], P["visor_el"])
    return o, u, v, n


def visor_uv_to_xyz(u_mm: float, v_mm: float, out: float = 0.0) -> Vector:
    """Visor face coords (u = right seen from the front, v = up) -> a point on the skin."""
    o, u, v, n = _visor_plane()
    return project_to_bell(o + u * u_mm + v * v_mm, out)


def visor_panel(arc_w: float, arc_h: float, t0: float, t1: float, r: float) -> cq.Shape:
    """A panel of the bell skin between offsets t0..t1, bounded by a rounded rect."""
    az, el = P["visor_az"], P["visor_el"]
    o = sph_pt(az, el, A)
    n = o.normalized()
    u = Vector(-math.sin(az * D2R), math.cos(az * D2R), 0.0)
    w = chord(arc_w, A)
    h = chord(arc_h / SZ, A)          # built tall, squashed back to arc_h
    pl = cq.Plane(origin=o.toTuple(), xDir=u.toTuple(), normal=n.toTuple())
    prism = (cq.Workplane(pl).sketch().rect(w, h).vertices().fillet(r).finalize()
             .extrude(t1 - t0 + 40).val().translate((n * (t0 - 20)).toTuple()))
    return squash(prism.intersect(sphere(A + t1)).cut(sphere(A + t0)))


def build_visor() -> list[Body]:
    out = []
    bz = P["visor_bezel"]
    bezel = visor_panel(P["visor_arc_w"] + 2 * bz, P["visor_arc_h"] + 2 * bz,
                        0.0, P["visor_t"] * 0.75, P["visor_corner_r"] + bz)
    film = visor_panel(P["visor_arc_w"], P["visor_arc_h"],
                       P["visor_t"] * 0.55, P["visor_t"] + 0.6, P["visor_corner_r"])
    out.append(Body("visor_backing", bezel, MASS["visor"] * 0.6, "bezel",
                    note="2 mm white Depron former, 220 x 120 arc"))
    out.append(Body("visor_film", film, MASS["visor"] * 0.4, "visor",
                    note="dark smoked 50 um PET"))
    return out


def led_layout() -> list[tuple[float, float, str, bool]]:
    """(u, v, kind, lit) for the 33 face LEDs in the idle expression."""
    leds = []
    nrow = P["eye_rows"]
    for sgn in (+1, -1):
        for col in (-1, +1):
            for i in range(nrow):
                u = sgn * P["eye_u"] + col * P["eye_col_gap"] / 2
                v = P["eye_v"] + (i - (nrow - 1) / 2) * P["eye_pitch"]
                leds.append((u, v, "eye", True))             # idle: full pills
    n = P["mouth_n"]
    for i in range(n):
        f = (i - (n - 1) / 2) / ((n - 1) / 2)
        u = f * P["mouth_w"] / 2
        v = P["mouth_v"] - P["mouth_sag"] * (1 - f * f)
        leds.append((u, v, "mouth", abs(i - (n - 1) / 2) <= 2))  # idle: small smile
    return leds


def build_face() -> list[Body]:
    o, u, v, n = _visor_plane()
    out = []
    # soft diffused pills on the visor front - what the dots actually look like through the film
    for sgn, side in ((+1, "r"), (-1, "l")):
        c = visor_uv_to_xyz(sgn * P["eye_u"], P["eye_v"], P["visor_t"] + 0.70)
        nn = normal(math.degrees(math.atan2(c.y, c.x)),
                    math.degrees(math.asin(max(-1, min(1, c.z / (C * 1.02))))))
        pl = cq.Plane(origin=c.toTuple(), xDir=u.toTuple(), normal=nn.toTuple())
        pill = (cq.Workplane(pl).sketch().rect(P["eye_pill_w"], P["eye_pill_h"])
                .vertices().fillet(P["eye_pill_w"] / 2 - 0.01).finalize().extrude(0.35).val())
        out.append(Body(f"eye_pill_{side}", pill, 0.0, "pill", note="diffused eye, 22 x 50"))

    leds = led_layout()
    m = MASS["face_leds"] / len(leds)
    # the smoked film blurs each lit mouth LED into a soft dot
    for i, (uu, vv, kind, lit) in enumerate(leds):
        if kind != "mouth" or not lit:
            continue
        c = visor_uv_to_xyz(uu, vv, P["visor_t"] + 0.70)
        az = math.degrees(math.atan2(c.y, c.x))
        el = math.degrees(math.asin(max(-1, min(1, c.z / (C * 1.02)))))
        o2, u2, v2, n2 = frame(az, el)
        dot = cq.Workplane("XY").circle(2.4).extrude(0.35).val()
        out.append(Body(f"mouth_dot_{i:02d}", place(dot, c, u2, v2, n2), 0.0, "pill"))

    for i, (uu, vv, kind, lit) in enumerate(leds):
        c = visor_uv_to_xyz(uu, vv, P["visor_t"] - P["led_standoff"])
        az = math.degrees(math.atan2(c.y, c.x))
        el = math.degrees(math.asin(max(-1, min(1, c.z / (C * 1.02)))))
        o2, u2, v2, n2 = frame(az, el)
        s = P["led_size"]
        box = cq.Workplane("XY").box(s, s, P["led_t"], centered=(True, True, False)).val()
        out.append(Body(f"led_{kind}_{i:02d}", place(box, c, u2, v2, n2), m,
                        "glow" if lit else "glow_dim"))
    return out


def ear_frame(sgn: int):
    """(hinge, axis, width, normal) for one ear."""
    az = sgn * P["ear_az"]
    hinge = surf(az, P["ear_el"], 2.0)
    el = P["ear_axis_el"] * D2R
    a = az * D2R
    d = Vector(math.cos(el) * math.cos(a), math.cos(el) * math.sin(a), math.sin(el))
    wdir = Vector(-math.sin(a), math.cos(a), 0.0)
    m = d.cross(wdir)       # right-handed: d x wdir = m
    return hinge, d, wdir, m


def ear_profile() -> cq.Workplane:
    L, W = P["ear_len"], P["ear_w"] / 2
    pts = [(0.00 * L, -0.47 * W), (0.27 * L, -0.80 * W), (0.59 * L, -0.98 * W),
           (0.77 * L, -1.00 * W), (0.91 * L, -0.80 * W), (0.98 * L, -0.44 * W),
           (1.00 * L, 0.0),
           (0.98 * L, 0.44 * W), (0.91 * L, 0.80 * W), (0.77 * L, 1.00 * W),
           (0.59 * L, 0.98 * W), (0.27 * L, 0.80 * W), (0.00 * L, 0.47 * W)]
    return cq.Workplane("XY").moveTo(*pts[0]).spline(pts[1:]).close()


def build_ears() -> list[Body]:
    out = []
    for sgn, side in ((+1, "l"), (-1, "r")):
        hinge, d, wdir, m = ear_frame(sgn)
        blade = ear_profile().extrude(P["ear_t"]).translate((0, 0, -P["ear_t"] / 2)).val()
        blade = place(blade, hinge, d, wdir, m)
        if P["ear_swing"]:
            blade = blade.rotate(hinge.toTuple(), (hinge + wdir).toTuple(), P["ear_swing"])
        out.append(Body(f"ear_{side}", blade, MASS["ear"], "foam", note="3 mm Depron paddle"))
        # hinge pin
        pin = cq.Workplane("XY").cylinder(P["ear_w"] * 0.55, 1.0).val()
        out.append(Body(f"ear_hinge_{side}", place(pin, hinge, m, d, wdir), 0.0, "carbon"))
        # servo, flat against the skin just outside it
        o2, u2, v2, n2 = frame(sgn * P["ear_az"], P["ear_el"], P["servo_w"] / 2 + 1.0)
        sv = cq.Workplane("XY").box(P["servo_l"], P["servo_h"], P["servo_w"]).val()
        out.append(Body(f"ear_servo_{side}", place(sv, o2 - v2 * 14.0, u2, v2, n2),
                        MASS["ear_servo"], "servo", note="AGF C017CLS 13.5 x 6.2 x 16"))
    return out


def gondola_solid(scale: float = 1.0) -> cq.Shape:
    x, y, z = P["gon_x"] * scale, P["gon_y"] * scale, P["gon_z"] * scale
    zc = P["gon_top_z"] - P["gon_z"] / 2
    g = (cq.Workplane("XY", origin=(0, 0, zc)).box(x, y, z)
         .edges("|Z").fillet(P["gon_fillet_v"] * scale)
         .edges().fillet(P["gon_fillet_h"] * scale))
    return g.val()


def build_gondola() -> list[Body]:
    out = []
    pod = gondola_solid()
    cam_dir = Vector(math.cos(-P["cam_tilt"] * D2R), 0, math.sin(-P["cam_tilt"] * D2R))
    cam = (cq.Workplane("XY").circle(P["cam_d"] / 2).extrude(6).val()
           .rotate((0, 0, 0), (0, 1, 0), 90 - P["cam_tilt"])
           .translate((P["cam_x"] - 2, 0, P["cam_z"])))
    cam_ring = (cq.Workplane("XY").circle(P["cam_d"] / 2 + 1.6).circle(P["cam_d"] / 2).extrude(1.2).val()
                .rotate((0, 0, 0), (0, 1, 0), 90 - P["cam_tilt"])
                .translate((P["cam_x"] - 0.5, 0, P["cam_z"])))
    spk = (cq.Workplane("XY", origin=(P["spk_x"], 0, P["spk_z"] + 0.2)).circle(P["spk_d"] / 2)
           .extrude(1.0).val())
    holes = cq.Workplane("XY").val()
    grille = spk
    for r, cnt in ((0.0, 1), (4.0, 6), (7.5, 10)):
        for i in range(cnt):
            a = 2 * math.pi * i / cnt
            h = (cq.Workplane("XY", origin=(P["spk_x"] + r * math.cos(a), r * math.sin(a), P["spk_z"] - 0.2))
                 .circle(1.1).extrude(2.0).val())
            grille = grille.cut(h)
    out.append(Body("gondola", pod, MASS["gondola"], "foam", note="110 x 70 x 45 tray + PET fairing"))
    out.append(Body("camera_window", cam, 0.0, "visor", note="8 dia lens, 20 deg down"))
    out.append(Body("camera_bezel", cam_ring, 0.0, "bezel"))
    out.append(Body("speaker_grille", grille, 0.0, "bezel", note="20 dia, facing down"))
    # internals (mass + CoM only)
    out.append(Body("board_xiao", cq.Workplane("XY", origin=(-5, 0, P["gon_top_z"] - 14))
                    .box(21, 17.5, 15).val(), MASS["board"], "pcb", note="XIAO ESP32S3 Sense"))
    out.append(Body("battery", cq.Workplane("XY", origin=(20, 0, P["gon_top_z"] - 28))
                    .box(32, 20, 7).val(), MASS["battery"], "battery", note="1S 300 mAh, forward for trim"))
    out.append(Body("amp_max98357", cq.Workplane("XY", origin=(-28, 14, P["gon_top_z"] - 10))
                    .box(19.4, 17.8, 3).val(), MASS["amp"], "pcb"))
    out.append(Body("speaker", cq.Workplane("XY", origin=(P["spk_x"], 0, P["spk_z"] + 4))
                    .circle(10).extrude(5).val(), MASS["speaker"], "motor"))
    out.append(Body("motor_driver", cq.Workplane("XY", origin=(-30, -14, P["gon_top_z"] - 10))
                    .box(22, 10, 2).val(), MASS["driver"], "pcb", note="3 x AO3400"))
    return out


def prop(d: float, blades: int = 2) -> cq.Shape:
    r = d / 2
    hub = cq.Workplane("XY").cylinder(4.0, 2.6).val()
    s = hub
    for i in range(blades):
        bl = (cq.Workplane("XY").ellipseArc(r * 0.46, 4.6, 0, 360).close().extrude(0.8).val()
              .translate((0, 0, -0.4))
              .rotate((0, 0, 0), (1, 0, 0), 16)
              .translate((r * 0.52, 0, 0))
              .rotate((0, 0, 0), (0, 0, 1), 360.0 / blades * i))
        s = s.fuse(bl)
    return s


def thruster(origin: Vector, axis: str, flip: int = 1) -> list[cq.Shape]:
    """motor, prop, guard ring, spokes - built about +Z then rotated onto `axis`."""
    motor = cq.Workplane("XY").cylinder(P["motor_l"], P["motor_d"] / 2).val()
    pr = prop(P["prop_d"]).translate((0, 0, P["motor_l"] / 2 + 3.0))
    gr = (cq.Solid.makeTorus(P["guard_d"] / 2, P["guard_t"] / 2)
          .translate((0, 0, P["motor_l"] / 2 + 3.0)))
    spokes = []
    for i in range(3):
        a = 2 * math.pi * i / 3
        sp = (cq.Workplane("XY").cylinder(P["guard_d"] / 2 - 1.0, 0.6).val()
              .rotate((0, 0, 0), (0, 1, 0), 90)
              .translate(((P["guard_d"] / 2 - 1.0) / 2, 0, 0))
              .rotate((0, 0, 0), (0, 0, 1), math.degrees(a))
              .translate((0, 0, P["motor_l"] / 2 + 3.0)))
        spokes.append(sp)
    parts = [motor, pr, gr] + spokes
    if axis == "x":
        parts = [p.rotate((0, 0, 0), (0, 1, 0), 90 * flip) for p in parts]
    elif axis == "z" and flip < 0:
        parts = [p.rotate((0, 0, 0), (1, 0, 0), 180) for p in parts]
    return [p.translate(origin.toTuple()) for p in parts]


def build_thrusters() -> list[Body]:
    out = []
    boom = (cq.Workplane("XY").cylinder(P["boom_len"], P["boom_d"] / 2).val()
            .rotate((0, 0, 0), (1, 0, 0), 90).translate((P["boom_x"], 0, P["boom_z"])))
    out.append(Body("thruster_boom", boom, MASS["boom"], "carbon", note="1 dia x 260 carbon rod"))
    for sgn, side in ((+1, "l"), (-1, "r")):
        o = Vector(P["thr_x"], sgn * P["thr_y"], P["thr_z"])
        motor, pr, gr, *sp = thruster(o, "x", -1)   # pusher: prop behind, thrust +X
        out.append(Body(f"motor_h_{side}", motor, MASS["h_thruster"] * 0.6, "motor",
                        note="CL-615 6 x 15"))
        out.append(Body(f"prop_h_{side}", pr, MASS["h_thruster"] * 0.4, "prop", note="46 dia pusher"))
        out.append(Body(f"guard_h_{side}", gr, MASS["guard"], "guard", note="52 dia guard ring"))
        for i, s in enumerate(sp):
            out.append(Body(f"guard_h_{side}_spoke{i}", s, 0.0, "guard"))
        # stub linking the motor to the boom
        st = (cq.Workplane("XY", origin=(P["thr_x"], sgn * P["thr_y"], P["thr_z"]))
              .box(14, 3, 3).val())
        out.append(Body(f"motor_mount_{side}", st, 0.0, "foam"))
    # tail rod + vertical thruster
    L = P["tail_x0"] - P["tail_x1"]
    rod = (cq.Workplane("XY").cylinder(L, P["tail_d"] / 2).val()
           .rotate((0, 0, 0), (0, 1, 0), 90)
           .translate(((P["tail_x0"] + P["tail_x1"]) / 2, 0, P["tail_z"])))
    out.append(Body("tail_rod", rod, MASS["tail_rod"], "carbon", note="1 dia x 275 carbon rod"))
    o = Vector(P["vthr_x"], 0, P["vthr_z"] - P["motor_l"] / 2 - 3.0)
    motor, pr, gr, *sp = thruster(o, "z", +1)
    out.append(Body("motor_v", motor, MASS["v_thruster"] * 0.5, "motor"))
    out.append(Body("prop_v", pr, MASS["v_thruster"] * 0.3, "prop", note="blows up, pushes the robot down"))
    out.append(Body("guard_v", gr, MASS["v_thruster"] * 0.2, "guard"))
    for i, s in enumerate(sp):
        out.append(Body(f"guard_v_spoke{i}", s, 0.0, "guard"))
    return out


def build_tentacles() -> list[Body]:
    out = []
    L, Aw, nw = P["tent_len"], P["tent_wave_a"], P["tent_wave_n"]
    t = P["tent_t"]
    n = 60
    # wavy centreline, then a true normal offset so the film keeps its thickness
    mid = [(Aw * math.sin(2 * math.pi * nw * i / n) * (i / n) ** 0.7, -L * i / n) for i in range(n + 1)]
    nrm = []
    for i in range(n + 1):
        a = mid[max(i - 1, 0)]
        b = mid[min(i + 1, n)]
        dx, dz = b[0] - a[0], b[1] - a[1]
        q = math.hypot(dx, dz)
        nrm.append((-dz / q, dx / q))
    front = [(mid[i][0] + nrm[i][0] * t / 2, mid[i][1] + nrm[i][1] * t / 2) for i in range(n + 1)]
    back = [(mid[i][0] - nrm[i][0] * t / 2, mid[i][1] - nrm[i][1] * t / 2) for i in range(n, -1, -1)]
    prof = cq.Workplane("XZ").polyline(front + back).close()
    ribbon0 = prof.extrude(P["tent_w"]).val().translate((0, P["tent_w"] / 2, 0))
    for i, az in enumerate(P["tent_az"]):
        p = surf(az, P["tent_el"])
        r = ribbon0.rotate((0, 0, 0), (0, 0, 1), az).translate(p.toTuple())
        out.append(Body(f"tentacle_{i}", r, MASS["tentacle"], "film", note="12 x 350 iridescent film"))
    return out


def build_wiring() -> list[Body]:
    """Two 32 AWG wires from the crown down a bell seam to the gondola."""
    pts = []
    for i in range(41):
        el = 88.0 - (88.0 + 86.0) * i / 40.0
        p = surf(180.0, el, 1.2)
        pts.append(p.toTuple())
    path = cq.Workplane("XY").moveTo(pts[0][0], pts[0][1])
    spline = cq.Workplane().spline(pts)
    wire = (cq.Workplane("XZ", origin=pts[0]).circle(0.5)
            .sweep(spline, isFrenet=True).val())
    return [Body("dock_wiring", wire, MASS["wiring"], "wire", note="2 x 32 AWG down a seam")]


def build_ballast(bodies: list[Body]) -> list[Body]:
    """Trim ballast: brass beads in a pouch clipped on the tail rod.

    Its x is solved so the centre of mass sits on the vertical axis through the
    bell centre (the face, at x = +288, otherwise pitches the robot nose-down).
    """
    mb = P["ballast_g"]
    if mb <= 0:
        return []
    mx = sum(b.mass * b.shape.Center().x for b in bodies)
    x = -mx / mb
    x = max(P["tail_x1"] + 25, min(P["gon_x"] / 2, x))       # must sit on the rod
    vol = mb / 8.4 * 1000.0                                  # brass, mm3
    ln = 10.0
    r = math.sqrt(vol / (math.pi * ln))
    pouch = (cq.Workplane("XY", origin=(x, 0, P["tail_z"])).circle(r).extrude(ln).val()
             .rotate((x, 0, P["tail_z"]), (x, 1, P["tail_z"]), 90).translate((-ln / 2, 0, 0)))
    return [Body("ballast", pouch, mb, "brass",
                 note=f"{mb:.0f} g brass beads at x = {x:+.0f}, trims pitch and buoyancy")]


def build_robot() -> list[Body]:
    b = []
    b += build_bell()
    b += build_crown()
    b += build_visor()
    b += build_face()
    b += build_ears()
    b += build_gondola()
    b += build_thrusters()
    b += build_tentacles()
    try:
        b += build_wiring()
    except Exception as e:  # sweep is the one fragile op; the wire is cosmetic
        print(f"  (wiring skipped: {e})")
    b += build_ballast(b)
    return b


# --------------------------------------------------------------------------
# ceiling dock
# --------------------------------------------------------------------------
def build_dock(z_ceiling: float | None = None) -> list[Body]:
    """Dish on the ceiling, opening downward. z_ceiling = z of the dish's inner top face."""
    if z_ceiling is None:
        z_ceiling = C + P["crown_disc_t"]
    d, dep, w = P["dock_d"], P["dock_depth"], P["dock_wall"]
    body = (cq.Workplane("XZ").polyline([
        (0, 0), (d / 2, 0), (d / 2 - 6, dep * 0.55), (d / 2 - 16, dep), (0, dep)]).close()
        .revolve(360, (0, 0), (0, 1)).val())
    inner = (cq.Workplane("XZ").polyline([
        (0, 0), (d / 2 - w, 0), (d / 2 - 6 - w, dep * 0.55), (d / 2 - 16 - w, dep - w), (0, dep - w)]).close()
        .revolve(360, (0, 0), (0, 1)).val())
    dish = body.cut(inner)
    flange = (cq.Workplane("XY", origin=(0, 0, dep)).circle(P["dock_flange_d"] / 2)
              .circle(0).extrude(w).val())
    dish = dish.fuse(flange)
    dish = dish.translate((0, 0, z_ceiling))
    out = [Body("dock_dish", dish, 0.0, "dock", "dock", note="120 dia x 25 deep, 3D printed")]
    mag = (cq.Workplane("XY", origin=(0, 0, z_ceiling)).circle(P["dock_magnet_od"] / 2)
           .circle(P["dock_magnet_id"] / 2).extrude(P["dock_magnet_t"]).val())
    out.append(Body("dock_magnet", mag, 0.0, "steel", "dock", note="ring magnet, holds about 5 gf"))
    pin = cq.Workplane("XY", origin=(0, 0, z_ceiling - P["dock_pin_len"])).circle(P["dock_pin_d"] / 2) \
        .extrude(P["dock_pin_len"]).val()
    out.append(Body("dock_pin_centre", pin, 0.0, "brass", "dock", note="+5 V pogo pin"))
    for i in range(3):
        a = 2 * math.pi * i / 3 + math.pi / 6
        p = (cq.Workplane("XY", origin=(P["dock_pin_ring_d"] / 2 * math.cos(a),
                                        P["dock_pin_ring_d"] / 2 * math.sin(a),
                                        z_ceiling - P["dock_pin_len"]))
             .circle(P["dock_pin_d"] / 2).extrude(P["dock_pin_len"]).val())
        out.append(Body(f"dock_pin_gnd_{i}", p, 0.0, "brass", "dock", note="GND pogo pin"))
    return out


# --------------------------------------------------------------------------
# printable parts
# --------------------------------------------------------------------------
def build_printables() -> list[Body]:
    out = []
    tray = gondola_solid().copy()
    tray = cq.Workplane(obj=tray).faces(">Z").shell(-P["gon_wall"]).val()
    out.append(Body("gondola_tray", tray, MASS["gondola"], "foam", "print",
                    note="open-top tray, 3 mm walls"))
    # visor former: male tool carrying the bell's curvature under the visor outline
    az, el = P["visor_az"], P["visor_el"]
    o = sph_pt(az, el, A)
    n = o.normalized()
    u = Vector(-math.sin(az * D2R), math.cos(az * D2R), 0.0)
    w = chord(P["visor_arc_w"] + 24, A)
    h = chord((P["visor_arc_h"] + 24) / SZ, A)
    pl = cq.Plane(origin=o.toTuple(), xDir=u.toTuple(), normal=n.toTuple())
    prism = (cq.Workplane(pl).sketch().rect(w, h).vertices().fillet(P["visor_corner_r"] + 12).finalize()
             .extrude(-45).val())    # deep enough that the whole outline is carried
    former = squash(prism.intersect(sphere(A)))
    out.append(Body("visor_former", former, 0.0, "foam", "print",
                    note="male former: drape the 2 mm foam and film over this"))
    out += [b for b in build_dock(z_ceiling=0.0) if b.name == "dock_dish"]
    out[-1] = Body("ceiling_dock", out[-1].shape, 0.0, "dock", "print", note="ceiling dish, 3D printed")
    return out


if __name__ == "__main__":
    import time
    t0 = time.time()
    bodies = build_robot() + build_dock()
    print(f"{len(bodies)} bodies in {time.time() - t0:.1f}s")
    for b in bodies:
        try:
            vol = b.shape.Volume()
        except Exception:
            vol = float("nan")
        print(f"  {b.name:24s} {b.mass:6.2f} g  vol={vol/1000:8.2f} cm3  {b.note}")
