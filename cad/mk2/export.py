"""Mk2: assembly and printable-part exports."""
from __future__ import annotations

import math
import os

import cadquery as cq
from cadquery import exporters, Vector

import cad.mk2.model as V
from cad.mk1.model import Body, MATS
from cad.mk2.params import V2 as Q

OUT = "outputs"


def printables() -> list[Body]:
    out = []
    # equipment bay: the core, hollowed with an open top
    cz0, cz1, cr = Q["core_z0"], Q["core_z1"], Q["core_d"] / 2
    core = V.revolve_profile([(0, cz1), (cr, cz1), (cr, cz1 - 22), (cr - 6, cz0 + 6),
                              (cr - 16, cz0), (0, cz0)])
    tray = cq.Workplane(obj=core).faces(">Z").shell(-3.0).val()
    out.append(Body("mk2_equipment_bay", tray, 0.0, "gun", "print",
                    note="hollowed core, 3 mm walls, open top"))

    # ducted nozzle
    zt, zb = Q["noz_z1"], Q["noz_z0"]
    rt, rb, rbore = Q["noz_top_d"] / 2, Q["noz_bot_d"] / 2, Q["noz_bore"] / 2
    out.append(Body("mk2_nozzle", V.revolve_profile(
        [(rbore, zt), (rt, zt), (rt - 3, zt - 22), (rb, zb + 8), (rb - 2, zb), (rbore, zb)]),
        0.0, "gun", "print", note="central duct, 56 mm bore"))

    # thruster pod shell
    L = Q["pod_x1"] - Q["pod_x0"]
    R, rb2 = Q["pod_d"] / 2, Q["pod_bore"] / 2
    out.append(Body("mk2_thruster_pod", V.revolve_profile(
        [(0, 40), (rb2, 40), (rb2, 0), (R, 0), (R, L * 0.62), (R - 3, L * 0.82),
         (R - 14, L * 0.96), (R - 26, L), (0, L)]), 0.0, "olive", "print",
        note="one of two, 56 mm duct bore"))

    # male former for the wraparound visor
    panel = V.conformal(V.grow(V.VISOR_OUTLINE, 14.0), -70.0, 0.0)
    o = V.surf(0.0, Q["visor_el"])
    n = V.normal(0.0, Q["visor_el"])
    pl = cq.Plane(origin=(o - n * 34.0).toTuple(), xDir=(0, 1, 0), normal=n.toTuple())
    keep = cq.Workplane(pl).rect(900, 900).extrude(300).val()
    out.append(Body("mk2_visor_former", panel.intersect(keep), 0.0, "plate", "print",
                    note="drape the foam and smoked film over this"))

    out.append(Body("mk2_ceiling_dock",
                    next(b.shape for b in V.build_dock2(z_ceiling=0.0) if b.name == "dock_dish"),
                    0.0, "plate", "print", note="230 dia ceiling dish"))
    return out


def main():
    os.makedirs(f"{OUT}/step", exist_ok=True)
    os.makedirs(f"{OUT}/stl", exist_ok=True)
    bodies = V.build_v2() + V.build_dock2()
    asm = cq.Assembly(name="buoy_home_mk2")
    for b in bodies:
        m = MATS[b.mat]
        asm.add(b.shape, name=b.name, color=cq.Color(*m.color, m.alpha))
    asm.save(f"{OUT}/step/buoy_home_mk2_assembly.step")
    print("wrote buoy_home_mk2_assembly.step")
    try:
        asm.save(f"{OUT}/buoy_home_mk2.glb")
        print("wrote buoy_home_mk2.glb")
    except Exception as e:
        print("glb export skipped:", e)
    comp = cq.Compound.makeCompound([b.shape for b in V.build_v2()])
    exporters.export(comp, f"{OUT}/stl/buoy_home_mk2_robot.stl", tolerance=0.25,
                     angularTolerance=0.2)
    print("wrote buoy_home_mk2_robot.stl")
    for b in printables():
        exporters.export(b.shape, f"{OUT}/step/{b.name}.step")
        exporters.export(b.shape, f"{OUT}/stl/{b.name}.stl", tolerance=0.1, angularTolerance=0.1)
        bb = b.shape.BoundingBox()
        print(f"wrote {b.name:22s} STEP+STL  bbox {bb.xlen:6.1f} x {bb.ylen:6.1f} x {bb.zlen:6.1f} mm")


if __name__ == "__main__":
    main()
