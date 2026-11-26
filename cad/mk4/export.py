"""Mk4 exports.  All CadQuery solids, so STEP works for everything."""
from __future__ import annotations

import os

import cadquery as cq
from cadquery import exporters

import cad.mk4.model as V
import cad.mk4.views as VIEWS
from cad.mk1.model import Body, MATS
from cad.mk4.params import V4 as Q

OUT = "outputs"


def printables() -> list[Body]:
    t = Q["visor_t"]
    out = [
        Body("mk4_visor_former",
             V.conformal([(u * 1.12, v * 1.16) for (u, v) in V.VISOR_OUTLINE], -60.0, 0.0),
             0.0, "foam", "print",
             note="male former: drape the 2 mm Depron and the smoked film over this"),
        Body("mk4_pixel_backing",
             V.conformal(V.rounded_rect_pts(
                 Q["matrix_cols"] * Q["matrix_pitch"] + 20,
                 Q["matrix_rows"] * Q["matrix_pitch"] + 20, 12, cv=Q["matrix_v"]), -2.5, 0.6),
             0.0, "foam", "print", note="backing the LED harness is built on"),
        Body("mk4_gondola_tray",
             cq.Workplane(obj=next(b.shape for b in V.build_rig() if b.name == "gondola"))
             .faces(">Z").shell(-3.0).val(), 0.0, "foam", "print",
             note="hollow tray, 3 mm walls, open top"),
    ]
    out += [b for b in VIEWS.dock(z=0.0) if b.name == "dock_dish"]
    out[-1] = Body("mk4_ceiling_dock", out[-1].shape, 0.0, "foam", "print",
                   note="150 dia ceiling dish")
    return out


def main():
    os.makedirs(f"{OUT}/step", exist_ok=True)
    os.makedirs(f"{OUT}/stl", exist_ok=True)
    bodies = V.build_v4() + VIEWS.dock()
    asm = cq.Assembly(name="buoy_home_mk4")
    for b in bodies:
        m = MATS[b.mat]
        asm.add(b.shape, name=b.name, color=cq.Color(*m.color, m.alpha))
    asm.save(f"{OUT}/step/buoy_home_mk4_assembly.step")
    print("wrote buoy_home_mk4_assembly.step")
    try:
        asm.save(f"{OUT}/buoy_home_mk4.glb")
        print("wrote buoy_home_mk4.glb")
    except Exception as e:
        print("glb export skipped:", e)
    comp = cq.Compound.makeCompound([b.shape for b in V.build_v4()])
    exporters.export(comp, f"{OUT}/stl/buoy_home_mk4_robot.stl",
                     tolerance=0.25, angularTolerance=0.2)
    print("wrote buoy_home_mk4_robot.stl")
    for b in printables():
        exporters.export(b.shape, f"{OUT}/step/{b.name}.step")
        exporters.export(b.shape, f"{OUT}/stl/{b.name}.stl", tolerance=0.1, angularTolerance=0.1)
        bb = b.shape.BoundingBox()
        print(f"wrote {b.name:20s} STEP+STL  bbox {bb.xlen:6.1f} x {bb.ylen:6.1f} x {bb.zlen:6.1f} mm")


if __name__ == "__main__":
    main()
