"""Mk3 render set, including a sheet of face expressions."""
from __future__ import annotations

import cadquery as cq
import numpy as np
from PIL import Image

import cad.renderer as R
import cad.mk3.model as V
from cad.mk1.model import Body
from cad.mk3.params import V3 as Q

W, H, SS = 1600, 1200, 2
BG = (np.array([0.030, 0.062, 0.070]), np.array([0.075, 0.165, 0.175]))

UNDER = [((0.45, 0.55, 0.35), (1.00, 0.97, 0.92), 0.95),
         ((-0.60, -0.30, 0.30), (0.55, 0.72, 1.00), 0.45),
         ((0.25, 0.35, -0.90), (0.70, 0.85, 1.00), 0.90)]
DOCKL = [((0.40, 0.50, -0.55), (1.00, 0.95, 0.88), 0.95),
         ((-0.60, -0.35, 0.35), (0.50, 0.68, 1.00), 0.45),
         ((0.10, 0.20, 0.95), (0.85, 0.88, 1.00), 0.35)]


def ceiling():
    z = V.C * 45.0 / 44.9 + 34 + 4
    return [Body("ceiling", cq.Workplane("XY", origin=(0, 0, z + 18)).box(3200, 3200, 36).val(),
                 0.0, "plate", "set")]


def expression_sheet(names=("idle", "happy", "listening", "speaking", "love", "sleepy"),
                     tw=760, th=560):
    tiles = []
    for n in names:
        print(f"  expression: {n}")
        bodies = V.build_v3(expression=n)
        mesh = R.build_mesh(bodies)
        img = R.render(bodies, R.orbit(3, 5, 1300, (330, 0, 60), 30), tw, th, 2,
                       mesh=mesh, bg=BG)
        tiles.append(Image.fromarray(img))
    sheet = Image.new("RGB", (tw * 3, th * 2))
    for i, t in enumerate(tiles):
        sheet.paste(t, ((i % 3) * tw, (i // 3) * th))
    sheet.save(f"{R.OUT}/v3_07_expressions.png")
    print(f"    wrote {R.OUT}/v3_07_expressions.png")


def main():
    bodies = V.build_v3()
    mesh = R.build_mesh(bodies)
    print(f"Mk3 mesh: {mesh.tri.shape[0]} triangles")
    views = [
        ("v3_01_front",        R.orbit(0, 6, 2600, (0, 0, -60), 30), None),
        ("v3_02_side",         R.orbit(-90, 4, 2650, (0, 0, -60), 30), None),
        ("v3_03_threequarter", R.orbit(36, 15, 2550, (0, 0, -50), 30), None),
        ("v3_04_underside",    R.orbit(26, -44, 2100, (0, 0, -230), 34), UNDER),
        ("v3_05_face",         R.orbit(4, 6, 1500, (290, 0, 60), 32), None),
    ]
    for name, cam, lights in views:
        print(f"  {name}")
        R.save(R.render(bodies, cam, W, H, SS, mesh=mesh, lights=lights, bg=BG), name)
    docked = bodies + V.build_dock3() + ceiling()
    print("  v3_06_docked")
    R.save(R.render(docked, R.orbit(42, -4, 2900, (0, 0, 0), 32), W, H, SS,
                    mesh=R.build_mesh(docked), lights=DOCKL, bg=BG), "v3_06_docked")
    expression_sheet()


if __name__ == "__main__":
    main()
