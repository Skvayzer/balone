"""Export the assembly and the printable parts."""
from __future__ import annotations

import os

import cadquery as cq
from cadquery import exporters

import cad.mk1.model as M
from cad.mk1.model import MATS

OUT = "outputs"


def assembly(bodies, name="balone") -> cq.Assembly:
    asm = cq.Assembly(name=name)
    for b in bodies:
        m = MATS[b.mat]
        asm.add(b.shape, name=b.name, color=cq.Color(*m.color, m.alpha))
    return asm


def main():
    os.makedirs(f"{OUT}/step", exist_ok=True)
    os.makedirs(f"{OUT}/stl", exist_ok=True)

    robot = M.build_robot()
    dock = M.build_dock()

    asm = assembly(robot + dock, "balone")
    asm.save(f"{OUT}/step/balone_assembly.step")
    print("wrote balone_assembly.step")
    try:
        asm.save(f"{OUT}/balone.glb")
        print("wrote balone.glb")
    except Exception as e:
        print("glb export skipped:", e)

    comp = cq.Compound.makeCompound([b.shape for b in robot])
    exporters.export(comp, f"{OUT}/stl/balone_robot.stl", tolerance=0.25, angularTolerance=0.2)
    print("wrote balone_robot.stl")

    for b in M.build_printables():
        exporters.export(b.shape, f"{OUT}/step/{b.name}.step")
        exporters.export(b.shape, f"{OUT}/stl/{b.name}.stl", tolerance=0.1, angularTolerance=0.1)
        bb = b.shape.BoundingBox()
        print(f"wrote {b.name:16s} STEP+STL   bbox {bb.xlen:6.1f} x {bb.ylen:6.1f} x {bb.zlen:6.1f} mm")


if __name__ == "__main__":
    main()
