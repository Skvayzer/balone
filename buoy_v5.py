"""Buoy Home Mk5: the Mk4 design rebuilt as an assembly of real parts.

Envelope, fins, internals, masses and physics come from buoy_v4 unchanged.  What is
new: the Mk3-like silhouette (hemisphere head + shallow dish, bay at the dish pole, pods on
the bay), one coherent face module (lens + frame + flush LED panel), printed cup-shaped
ducted pods with airfoil props, bay sockets, fin root pods, bay slot light and clasp ribs,
a glowing vertical nozzle like the reference.  Envelope re-sized (R5 in buoy_v5_params).
Every part carries (process, qty) so a parts catalogue can be generated."""
from __future__ import annotations

import math

import cadquery as cq
from cadquery import Vector

import buoy_v5_params                       # noqa: F401  sets BUOY_R before buoy_v4 loads
import buoy_v4 as V4
from buoy_model import MATS, Body, Mat, place
from buoy_v4 import (A, C, D2R, PARTS, Q, conformal, frame, prop, prop_mass, rounded_rect_pts,
                     thruster_frame, uv_to_azel)

import os as _os
import sys as _sys
_sys.path.insert(0, _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "eng"))
import props_v2                                    # noqa: E402

PLA = 1.24e-3            # g/mm3

# --------------------------------------------------------------------------
# Mk3-like silhouette: hemisphere head + shallow spherical dish underneath (two film
# panels sealed at the equator), bay right under the dish pole, pods on the bay.
# --------------------------------------------------------------------------
H_CAP = 0.40                                   # dish depth as a fraction of the head radius


def _cap_profile(n: int = 28):
    a = (1 + H_CAP ** 2) / (2 * H_CAP)         # sphere radius of the dish, normalised
    zc = a - H_CAP
    phimax = math.asin(1 / a)
    return [(a * math.sin(ph), zc - a * math.cos(ph)) for ph in [phimax * (1 - i / n) for i in range(1, n + 1)]]


V4.PROFILE_LOWER = _cap_profile()
BAY_AF_TOP, BAY_AF_BOT, BAY_H = 190.0, 166.0, 60.0            # hex bay: across flats top/bottom, height
BAY_GAP = 26.0                                                  # dish pole to bay top: the bore's air inlet
BORE_D = Q["vert_prop_d"] + 2 * 1.5 + 2 * 0.4 + 2 * 2.0 + 4.0   # duct OD + 2 mm clearance each side
BAY_X = -60.0                                                   # bay aft for trim (the face is 19 g up front); pods stay on the CB axis
Q.update(
    gond_x=BAY_X, gond_l=BAY_AF_TOP, gond_w=BAY_AF_TOP, gond_h=BAY_H,
    gond_z=-H_CAP * A - BAY_GAP,                               # bay top hangs 26 mm under the dish pole
    thr_r=0.36 * A,                                             # pods on three faces of the bay
    thr_z=-H_CAP * A - BAY_GAP - BAY_H * 0.5,
    vert_x=BAY_X,
    vert_z=-H_CAP * A - BAY_GAP - BAY_H + 14.0,                # vertical pod inside the central bore
    ring_z=-H_CAP * A * 0.92, ring_r=0.22 * A,                 # only the wiring loom sits here now
    accent_arc=0.0,
)


def thruster_frame(i: int):
    """Mk5: ring pods as in Mk4; the vertical prop blows DOWN through the bay bore, so its
    efficient direction pushes the robot UP (an upward jet would hit the dish film)."""
    if i < Q["thr_n"]:
        return V4.thruster_frame(i)
    hub = Vector(Q["vert_x"], 0, Q["vert_z"])
    ez, ex = Vector(0, 0, 1.0), Vector(1, 0, 0)
    return hub, ex, ez.cross(ex), ez


def prop(d: float, blades: int = 3) -> cq.Shape:            # Mk5: airfoil blades (eng/props_v2.py)
    return props_v2.make_prop(d, blades)


def prop_mass(d: float) -> float:
    return props_v2.mass_g(d)

TPU = 1.21e-3

MATS.update({
    "navy":     Mat((0.07, 0.10, 0.19), rough=0.35, metal=0.1),     # printed dark frames
    "panel":    Mat((0.015, 0.02, 0.03), rough=0.75),                # matte LED panel
    "px_off":   Mat((0.03, 0.045, 0.06), rough=0.6),
    "shroud":   Mat((0.16, 0.19, 0.25), rough=0.4, metal=0.15),
    "nozzle":   Mat((0.25, 0.85, 1.0), rough=0.3, emissive=(0.3, 0.9, 1.05), alpha=0.9),
    "grille":   Mat((0.09, 0.11, 0.15), rough=0.6),
    "bay":      Mat((0.30, 0.34, 0.40), rough=0.45, metal=0.35),       # Mk3-style machined bay
    "bay_dk":   Mat((0.14, 0.16, 0.20), rough=0.5, metal=0.3),
    "duct":     Mat((0.36, 0.40, 0.46), rough=0.4, metal=0.4),
})

# name prefix -> (process, note)   qty is counted from the bodies
PART_INFO = {
    "envelope": ("heat-sealed 12 um metallized PET", ""),
    "gore_": ("printed on the film", "colour only"),
    "visor_lens": ("50 um smoked PET, thermoformed", ""),
    "visor_frame": ("printed TPU, 0.8 mm", "bonded over the lens edge"),
    "led_panel": ("flex PCB 0.1 mm + 2 mm Depron", "carries 112 WS2812B-2020"),
    "px_": ("printed translucent PETG dot, 0.6 mm", "diffuser"),
    "camera": ("OV2640 module", "in the chin notch"),
    "fin_l": ("25 um film over 1 mm carbon spar", ""), "fin_r": ("25 um film over 1 mm carbon spar", ""),
    "fin_servo": ("AGF C017CLS 1.7 g servo", ""), "fin_spar": ("1 mm carbon rod", ""),
    "fin_pod": ("printed PLA 0.6 mm shell", "covers the servo"),
    "waist_ring": ("1 mm carbon hoop in foam collar", ""),
    "bay_socket": ("printed PLA socket on the bay", "4.1 mm bore for the carbon arm"),
    "gondola": ("3 mm Depron tray + 25 um film", ""),
    "grille": ("printed PLA 1.6 mm", "speaker grille, front"),
    "accent": ("printed PLA 0.4 mm", "orange chevrons"),
    "stay_": ("Dyneema line", ""),
    "arm_": ("4 mm carbon tube", ""),
    "duct_pod": ("printed PLA, 0.4 mm single-wall bell duct + motor cup on 3 struts",
                 "motor bore, 3x M1.4, 4.1 mm arm socket; 1.5 mm tip gap"),
    "nozzle_glow": ("printed clear PETG ring + 1 LED", "styling, vertical pod exit"),
    "bay_rib": ("printed PLA", "three clasp ribs, bay to dish, set the 26 mm inlet gap"),
    "gondola": ("3 mm Depron + 25 um film", "hex container, central bore is the vertical prop's duct inlet"),
    "bay_light": ("1 LED behind a frosted slot", "styling"),
    "motor_": ("BetaFPV 1102 brushless", ""), "prop_": ("printed PLA, NACA 4-digit airfoil, swept tip, 1.0 mm bore", "press fit on the motor shaft"),
    "esc_": ("AGFRC Mini 4A BLHeli_S", ""),
    "dock_": ("foam disc + copper tape + shim", ""),
    "battery": ("EEMB LP103454 2000 mAh", ""), "board": ("XIAO ESP32-S3 Sense", ""),
    "amp": ("MAX98357A", ""), "charger": ("TP4056", ""), "imu": ("ICM-42688", ""),
    "tof": ("VL53L1X", ""), "speaker": ("30 mm driver", ""), "wiring": ("34 AWG loom", ""),
    "misc": ("tape, glue", ""), "reserve": ("design reserve", ""), "ballast": ("brass beads", ""),
}


def part_info(name: str):
    for k, v in PART_INFO.items():
        if name.startswith(k):
            return v
    return ("", "")


# --------------------------------------------------------------------------
# face module: lens + frame + flush LED panel
# --------------------------------------------------------------------------
def _scaled(outline, su, sv):
    return [(u * su, v * sv) for (u, v) in outline]


def build_face(expression: str | None = None) -> list[Body]:
    out = []
    t = Q["visor_t"]
    ex = V4.EXPRESSIONS[expression or Q["expression"]]
    back, film, leds, wire = V4.face_masses()
    O = V4.VISOR_OUTLINE
    # matte black panel exactly under the lens (no second outline any more)
    out.append(Body("led_panel", conformal(O, t * 0.2, t * 0.55), back + wire, "panel",
                    note="2 mm Depron + flex PCB, matte black, carries the LEDs"))
    out.append(Body("visor_lens", conformal(O, t + 0.2, t + 0.7), film, "smoked4",
                    note="50 um smoked PET lens, thermoformed on the former"))
    frame_outer = conformal(_scaled(O, 1.011, 1.016), t + 0.2, t + 0.9)
    frame_inner = conformal(_scaled(O, 0.995, 0.993), t - 0.5, t + 2.5)
    fr = frame_outer.cut(frame_inner)
    out.append(Body("visor_frame", fr, fr.Volume() * TPU, "navy",
                    note="printed TPU frame 0.7 mm x ~4 mm, bonds the lens edge to the film"))
    cols, rows, p = Q["matrix_cols"], Q["matrix_rows"], Q["matrix_pitch"]
    s = Q["pixel_size"] * 0.78
    m = leds / (cols * rows)
    dot = (cq.Workplane("XY").sketch().rect(s, s).vertices().fillet(s * 0.42)
           .finalize().extrude(0.6).val())
    for r in range(rows):
        for c in range(cols):
            u = (c - (cols - 1) / 2) * p
            v = Q["matrix_v"] + ((rows - 1) / 2 - r) * p
            az, el = uv_to_azel(u, v)
            o, uu, vv, nn = frame(az, el, t * 0.55)
            out.append(Body(f"px_{r:02d}_{c:02d}", place(dot, o, uu, vv, nn), m,
                            V4.PIX_MAT.get(ex[r][c], "px_off")))
    az, el = uv_to_azel(0.0, -0.80 * Q["visor_down"])
    o, uu, vv, nn = frame(az, el, t * 0.55)
    out.append(Body("camera_lens", place(cq.Workplane("XY").circle(Q["cam_d"] / 2).extrude(2.2).val(),
                                         o, uu, vv, nn), 0.0, "lens4", note="camera, chin notch"))
    out.append(Body("camera_ring", place(cq.Workplane("XY").circle(Q["cam_d"] / 2 + 2.0)
                                         .circle(Q["cam_d"] / 2).extrude(2.0).val(), o, uu, vv, nn),
                    0.0, "navy"))
    return out


# --------------------------------------------------------------------------
# fins: Mk4 fins + a printed root pod over each servo
# --------------------------------------------------------------------------
def build_fins() -> list[Body]:
    out = V4.build_fins()
    o, u, v, n = frame(Q["fin_az"], Q["fin_el0"], Q["servo_w"] / 2 + 3.0)
    wp = (cq.Workplane("XY").ellipse(Q["servo_l"] / 2 + 6, Q["servo_h"] / 2 + 5)
          .extrude(Q["servo_w"] / 2 + 6).edges(">Z").fillet(6))
    try:
        pod = wp.faces("<Z").shell(-0.6).val()
    except Exception:                                 # noqa: BLE001
        pod = wp.val()
    pod = pod.translate((0, 0, -(Q["servo_w"] / 2 + 3.0)))
    shell_g = pod.Volume() * PLA
    out.append(Body("fin_pod_l", place(pod, o, u, v, n), shell_g, "navy", note="printed cover"))
    out.append(Body("fin_pod_r", place(pod, o, u, v, n).mirror("XZ"), shell_g, "navy"))
    return out


# --------------------------------------------------------------------------
# rig: ring, saddles, gondola with grille and accents, stays
# --------------------------------------------------------------------------
def build_rig() -> list[Body]:
    out = []
    for b in V4.build_rig():
        if b.name.startswith(("waist_ring", "stay_")):
            continue
        if b.name == "gondola":
            zg = Q["gond_z"]
            cos30 = math.cos(math.pi / 6)
            bay = (cq.Workplane("XY", origin=(BAY_X, 0, zg - BAY_H)).transformed(rotate=(0, 0, 30))
                   .polygon(6, BAY_AF_BOT / cos30).workplane(offset=BAY_H).polygon(6, BAY_AF_TOP / cos30)
                   .loft().val())
            try:
                bay = bay.edges("not(>Z or <Z)").chamfer(3.0) if False else bay
            except Exception:                              # noqa: BLE001
                pass
            bay = bay.cut(cq.Solid.makeCylinder(BORE_D / 2, BAY_H + 2, Vector(BAY_X, 0, zg - BAY_H - 1), Vector(0, 0, 1)))
            # recessed side panels on all six faces, a scored horizontal panel line
            for k in range(6):
                a = k * 60.0 * D2R
                apo = 0.5 * (BAY_AF_TOP + BAY_AF_BOT) / 2
                o = Vector(BAY_X + apo * math.cos(a), apo * math.sin(a), zg - BAY_H * 0.55)
                ex = Vector(math.cos(a), math.sin(a), 0)
                pocket = place(cq.Workplane("XY").box(2.4, 58, 26).edges("|X").fillet(5).val(), o, ex, Vector(0, 0, 1).cross(ex), Vector(0, 0, 1))
                bay = bay.cut(pocket)
            bay_m = (6 * 0.5 * (BAY_AF_TOP + BAY_AF_BOT) / cos30 / 2 * BAY_H          # six side panels
                     + 2 * (math.sqrt(3) / 2 * BAY_AF_TOP ** 2 - math.pi * BORE_D ** 2 / 4)   # top + bottom annuli
                     + math.pi * BORE_D * BAY_H) / 1e6 * (V4.AREAL["depron_3mm"] * 0.55 + V4.AREAL["pet_25um"] * 0.45)
            out.append(Body("gondola", bay, bay_m, "bay",
                            note=f"hex bay {BAY_AF_TOP:.0f}/{BAY_AF_BOT:.0f} across flats x {BAY_H:.0f}, "
                                 f"{BORE_D:.0f} mm central bore; 3 mm Depron + film, recessed panels"))
            # speaker grille and the cyan slot light on the front face
            apo_f = 0.5 * (BAY_AF_TOP + BAY_AF_BOT) / 2
            xf = BAY_X + apo_f
            slot = cq.Workplane("YZ", origin=(xf - 1.0, 0, zg - BAY_H * 0.82)).rect(50, 2.6).extrude(3.0).val()
            out.append(Body("bay_light", slot, 0.1, "nozzle", note="cyan slot light, 1 LED + frosted film"))
            grille = cq.Workplane("YZ", origin=(xf - 2.4, 0, zg - BAY_H * 0.55)).rect(40, 18).extrude(1.6)
            for k in range(-2, 3):
                grille = grille.cut(cq.Workplane("YZ", origin=(xf - 3, k * 7.0, zg - BAY_H * 0.55)).rect(3.0, 13).extrude(4))
            g = grille.val()
            out.append(Body("grille", g, g.Volume() * PLA, "grille", note="speaker grille plate on the front face"))
            # three clasp ribs carry the bay from the dish pole (they also set the inlet gap)
            for k in range(3):
                a = (60 + 120 * k) * D2R
                rib = cq.Workplane("XY").box(12, 7, BAY_GAP + 16).edges("|Y").chamfer(3).val()
                o = Vector(BAY_X + (BAY_AF_TOP / 2 - 6) * math.cos(a), (BAY_AF_TOP / 2 - 6) * math.sin(a), zg + BAY_GAP / 2 - 8)
                ex = Vector(math.cos(a), math.sin(a), 0)
                out.append(Body(f"bay_rib_{k}", place(rib, o, ex, Vector(0, 0, 1).cross(ex), Vector(0, 0, 1)),
                                0.6, "bay_dk", note="clasp rib: hangs the bay 26 mm under the dish, taped to the film"))
            for sgn, side in ((1, "l"), (-1, "r")):
                a = sgn * 60.0 * D2R
                o = Vector(BAY_X + (apo_f - 1.0) * math.cos(a), (apo_f - 1.0) * math.sin(a), zg - BAY_H * 0.55)
                ex = Vector(math.cos(a), math.sin(a), 0)
                chev = (cq.Workplane("YZ").polyline([(-14, 7), (8, 7), (16, 0), (8, -7), (-14, -7), (-6, 0)]).close()
                        .extrude(0.6).val())                     # built on YZ, extruded along +X = the face normal
                acc = place(chev, o, ex, Vector(0, 0, 1).cross(ex), Vector(0, 0, 1))
                out.append(Body(f"accent_{side}", acc, 0.0, "film_orange", note="orange chevron on the +-60 deg faces"))
        else:
            out.append(b)
    for i in range(Q["thr_n"]):
        o, hub = _arm_root(i), thruster_frame(i)[0]
        a = (Q["thr_az0"] + 360.0 / Q["thr_n"] * i) * D2R
        ex = Vector(math.cos(a), math.sin(a), 0)
        ey = Vector(0, 0, 1).cross(ex)
        sock = place(cq.Workplane("XY").box(14, 10, 12).edges("|X").fillet(3).val(), o, ex, ey, Vector(0, 0, 1))
        da = (hub - o).normalized()
        sock = sock.cut(cq.Solid.makeCylinder(2.05, 12, o - da * 2.0, da))
        out.append(Body(f"bay_socket_{i}", sock, sock.Volume() * PLA, "bay_dk",
                        note="printed socket on the bay edge, 4.1 mm bore for the carbon arm"))
    return out


# --------------------------------------------------------------------------
# thruster pods
# --------------------------------------------------------------------------
LOCAL_PARTS: dict = {}       # print-frame copies of the pod parts (thrust axis = +Z)


def _arm_root(i: int) -> Vector:
    """Where ring pod i's arm leaves the bay."""
    a = (Q["thr_az0"] + 360.0 / Q["thr_n"] * i) * D2R
    apo = 0.5 * (BAY_AF_TOP + BAY_AF_BOT) / 2 - 1.0
    return Vector(BAY_X + apo * math.cos(a), apo * math.sin(a), Q["thr_z"])


def build_thrusters() -> list[Body]:
    out = []
    for i in range(Q["thr_n"] + 1):
        hub, ex, ey, ez = thruster_frame(i)
        vert = i == Q["thr_n"]
        D = Q["vert_prop_d"] if vert else Q["prop_d"]
        rs = D / 2 + Q["guard_gap"]
        if not vert:
            root = _arm_root(i)
        else:
            root = hub + Vector(0, 0, 0)                                # pod sits in the bore: three radial
        d = hub - root                                                #   struts to the bore wall, no arm
        if d.Length > 2.0:
            arm = cq.Workplane("XY").cylinder(d.Length, 2.0).val()
            ez2 = d.normalized()
            ex2 = Vector(0, 0, 1.0) if abs(ez2.z) < 0.9 else Vector(1, 0, 0)
            ex2 = (ex2 - ez2 * ex2.dot(ez2)).normalized()
            out.append(Body(f"arm_{i}", place(arm, root + d * 0.5, ex2, ez2.cross(ex2), ez2),
                            d.Length / 1000 * PARTS["carbon_rod_gm"] * 2.4, "carbon4", note="4 mm carbon tube"))
        prop_z = Q["motor_l"] + 6
        tip_gap = 1.5
        ri = D / 2 + tip_gap
        wall = 0.4
        hs_in = prop_z + 5.5                                # inlet lip just above the blade plane
        z_exit = prop_z - 10.0 if vert else prop_z - 9.0    # short cup-shaped nozzle, flared exit
        inner = [(ri + 2.4, hs_in + 0.4), (ri + 1.2, hs_in + 0.8), (ri + 0.25, hs_in + 0.2), (ri, hs_in - 1.2),
                 (ri, prop_z - 3.5), (ri + 0.5, prop_z - 6.0), (ri + 1.8, z_exit + 1.0), (ri + 3.2, z_exit)]
        outer = [(r + wall, z) for (r, z) in reversed(inner)]
        outer[-1] = (ri + 2.8, hs_in + 1.0)
        duct = cq.Workplane("XZ").polyline(inner + outer).close().revolve(360, (0, 0), (0, 1)).val()
        cup = (cq.Workplane("XY", origin=(0, 0, -8)).circle(Q["motor_d"] / 2 + 0.8).extrude(9)
               .faces(">Z").workplane().hole(Q["motor_d"] + 0.3, 7)
               .faces("<Z").workplane().polygon(3, 6.6, forConstruction=True).vertices().hole(1.5).val())
        dl = Vector(d.dot(ex), d.dot(ey), d.dot(ez)).normalized() * -1 if d.Length > 2 else Vector(0, 0, -1)
        c0 = Vector(0, 0, -3.5)
        boss = cq.Solid.makeCylinder(3.4, 13.0, c0 + dl * (Q["motor_d"] / 2 - 1.0), dl)
        bore = cq.Solid.makeCylinder(2.05, 11.0, c0 + dl * (Q["motor_d"] / 2 + 2.5), dl)
        pod = duct.fuse(cup).fuse(boss)
        for s3 in range(3):
            p0, p1 = Vector(Q["motor_d"] / 2 - 1, 0, -3.0), Vector(ri + 1.2, 0, z_exit + 1.5)
            dd = p1 - p0
            strut = cq.Solid.makeCylinder(1.1, dd.Length + 1.0, p0, dd.normalized())
            pod = pod.fuse(strut.rotate((0, 0, 0), (0, 0, 1), 120 * s3 + 30))
        pod = pod.cut(bore)
        LOCAL_PARTS[f"duct_pod_{i}"] = pod
        LOCAL_PARTS[f"prop_{i}"] = prop(D)
        out.append(Body(f"duct_pod_{i}", place(pod, hub, ex, ey, ez), pod.Volume() * PLA, "duct",
                        note=f"bell duct, {ri*2:.0f} mm bore, 0.4 mm wall, motor cup on 3 struts"))
        if vert:
            glow = (cq.Workplane("XY", origin=(0, 0, z_exit + 1.5)).circle(ri + 3.3).circle(ri + 1.6)
                    .extrude(1.6).val())
            out.append(Body("nozzle_glow", place(glow, hub, ex, ey, ez), 0.3, "nozzle",
                            note="clear PETG ring at the exit lit by one LED: the reference's glowing nozzle"))
        out.append(Body(f"motor_{i}", place(cq.Workplane("XY").circle(Q["motor_d"] / 2).extrude(Q["motor_l"])
                                            .faces(">Z").workplane().circle(Q["motor_d"] / 2 - 1.2).extrude(1.5).val(),
                                            hub, ex, ey, ez), PARTS["motor"], "metal4", note="1102 brushless"))
        out.append(Body(f"prop_{i}", place(prop(D).translate((0, 0, prop_z)), hub, ex, ey, ez), prop_mass(D),
                        "prop", note=f"{D:.0f} mm printed prop"))
        out.append(Body(f"esc_{i}", place(cq.Workplane("XY", origin=(0, 0, -12)).box(16, 9, 3).val(),
                                          hub, ex, ey, ez), PARTS["esc"], "pcb4", note="1S ESC"))
    return out


def build_envelope() -> list[Body]:
    out = []
    for b in V4.build_envelope():
        if b.name.startswith("gore_accent"):
            continue
        if b.name == "gore_torso":
            b = Body("gore_dish", b.shape, 0.0, "film_dk", note="dark lower dish, printed")
        out.append(b)
    return out


def build_internals() -> list[Body]:
    """Bought parts in the annulus between the bore and the hex wall (inner radius ~57, outer ~80)."""
    zg = Q["gond_z"] - BAY_H
    r_mid = (BORE_D / 2 + BAY_AF_BOT / 2) / 2 + 2.0
    def at(az_deg, dz, w, l, h, name, mass, mat, note=""):
        a = az_deg * D2R
        o = Vector(BAY_X + r_mid * math.cos(a), r_mid * math.sin(a), zg + dz)
        ex = Vector(math.cos(a), math.sin(a), 0)
        return Body(name, place(cq.Workplane("XY").box(w, l, h).val(), o, ex, Vector(0, 0, 1).cross(ex), Vector(0, 0, 1)), mass, mat, note=note)
    return [
        at(180, 20, 12, 62, 36, "battery", PARTS["battery"], "metal4", "1S 2000 mAh, aft, standing on edge in the annulus"),
        at(0, 10, 17.5, 21, 15, "board_xiao", PARTS["board"], "pcb4", "XIAO ESP32-S3 Sense, front, camera cable up to the visor"),
        at(300, 30, 3, 19.4, 17.8, "amp", PARTS["amp"], "pcb4"),
        at(240, 10, 4, 26, 17, "charger", PARTS["charger"], "pcb4", "TP4056 1 A"),
        at(120, 30, 2, 10, 10, "imu", PARTS["imu"], "pcb4", "ICM-42688"),
        at(60, 6, 2, 13, 10, "tof", PARTS["tof"], "pcb4", "VL53L1X, down through a slot"),
        Body("speaker", cq.Workplane("YZ", origin=(BAY_X + r_mid - 2, 0, zg + BAY_H * 0.45)).circle(15).extrude(8).val(),
             PARTS["speaker"], "metal4", note="30 mm, behind the front grille"),
        Body("wiring", cq.Workplane("XY", origin=(BAY_X, 0, zg + BAY_H - 4)).circle(BORE_D / 2 + 14).circle(BORE_D / 2 + 10)
             .extrude(3).val(), PARTS["wiring"], "metal4", note="loom ring around the bore top"),
        Body("misc", cq.Workplane("XY", origin=(BAY_X, 0, zg + 2)).circle(BORE_D / 2 + 20).circle(BORE_D / 2 + 17)
             .extrude(3).val(), PARTS["misc"], "foam", note="glue, tape, reinforcement patches"),
        Body("reserve", cq.Workplane("XY", origin=(BAY_X - r_mid, 0, zg + 48)).box(30, 30, 3).val(), PARTS["reserve"], "foam",
             note="explicit design reserve [E]"),
    ]


def build_v5(expression: str | None = None) -> list[Body]:
    b = []
    b += build_envelope()
    b += build_face(expression)
    b += build_fins()
    b += build_rig()
    b += build_thrusters()
    b += V4.build_dock_plate()
    b += build_internals()
    b += V4.build_ballast(b)
    return b


def build_v4(expression: str | None = None):          # so the shared tools can treat Mk5 like Mk4
    return build_v5(expression)


# the Mk4 check report calls these on the model module
face_masses, area_m2, envelope_mass, visor_area_m2 = V4.face_masses, V4.area_m2, V4.envelope_mass, V4.visor_area_m2
fin_mass, ring_mass, gondola_mass, mass_center, envelope = V4.fin_mass, V4.ring_mass, V4.gondola_mass, V4.mass_center, V4.envelope
volume_l, volume_l_head, frontal_area_m2, profile = V4.volume_l, V4.volume_l_head, V4.frontal_area_m2, V4.profile


KIT = [("duct_pod_0", "duct"), ("prop_0", "prop"), ("bay_socket_0", "bay_dk"),
       ("duct_pod_3", "duct"), ("prop_3", "prop"), ("nozzle_glow", "nozzle"),
       ("fin_pod_l", "navy"), ("camera_ring", "navy"), ("visor_frame", "navy"),
       ("motor_0", "metal4"), ("esc_0", "pcb4"), ("fin_servo_l", "metal4"), ("board_xiao", "pcb4"),
       ("battery", "metal4"), ("speaker", "metal4"), ("charger", "pcb4"), ("imu", "pcb4"),
       ("dock_plate", "foam"), ("gondola", "foam"), ("fin_l", "film_fin")]


def kit_bodies(gap: float = 36.0, row_w: float = 700.0) -> list[Body]:
    """Every distinct part laid flat on a grid (print orientation for the pod parts) for the
    parts-sheet render.  Returns Bodies; names keep their catalogue names."""
    bodies = {b.name: b for b in build_v5("happy")}
    items = []
    for name, mat in KIT:
        b = bodies[name]
        sh = LOCAL_PARTS.get(name, b.shape)
        if name == "fin_l":
            bb = sh.BoundingBox()
            sh = sh.rotate((0, 0, 0), (1, 0, 0), 90) if bb.zlen > bb.ylen else sh
        if name == "gondola":
            sh = sh.rotate((0, 0, 0), (1, 0, 0), 180)
        bb = sh.BoundingBox()
        sh = sh.translate((-bb.xmin, -bb.ymin, -bb.zmin))
        items.append((name, mat, sh, bb.xlen, bb.ylen, b.mass, b.note))
    out, x, y, row_h = [], 0.0, 0.0, 0.0
    for name, mat, sh, w, h, m, note in items:
        if x + w > row_w and x > 0:
            x, y, row_h = 0.0, y + row_h + gap, 0.0
        out.append(Body(name, sh.translate((x, y, 0)), m, mat, note=note))
        x += w + gap
        row_h = max(row_h, h)
    cx, cy = row_w / 2, (y + row_h) / 2
    return [Body(b.name, b.shape.translate((-cx, -cy, 0)), b.mass, b.mat, note=b.note) for b in out]


def parts_table(bodies) -> str:
    import re
    rows: dict = {}
    for b in bodies:
        key = re.sub(r"_(\d+|[lr]|[0-9]{2}_[0-9]{2})$", "", b.name)
        key = re.sub(r"_\d+$", "", key)
        proc, note = part_info(b.name)
        r = rows.setdefault(key, [key, 0, 0.0, b.mat, proc, note or b.note])
        r[1] += 1
        r[2] += b.mass
    lines = ["| part | qty | mass g | material | process / source | note |", "|---|---|---|---|---|---|"]
    for k, (n, q, m, mat, proc, note) in sorted(rows.items(), key=lambda kv: -kv[1][2]):
        lines.append(f"| {n} | {q} | {m:.1f} | {mat} | {proc} | {note} |")
    lines.append(f"| **total** | {len(bodies)} | **{sum(b.mass for b in bodies):.1f}** | | | |")
    return "\n".join(lines)


if __name__ == "__main__":
    import time
    t0 = time.time()
    bs = build_v5("happy")
    print(f"{len(bs)} bodies in {time.time()-t0:.0f}s, {sum(b.mass for b in bs):.1f} g")
    for b in bs:
        if not b.shape.isValid():
            print("INVALID", b.name)
    print(parts_table(bs))
