"""Mk2 render set."""
from __future__ import annotations

import cadquery as cq
import numpy as np

import cad.renderer as R
import cad.mk2.model as V
from cad.mk1.model import Body
from cad.mk2.params import V2 as Q

W, H, SS = 1600, 1200, 2
BG = (np.array([0.030, 0.062, 0.070]), np.array([0.075, 0.165, 0.175]))   # dark teal room

UNDER = [((0.45, 0.55, 0.35), (1.00, 0.97, 0.92), 0.95),
         ((-0.60, -0.30, 0.30), (0.55, 0.72, 1.00), 0.45),
         ((0.25, 0.35, -0.90), (0.70, 0.85, 1.00), 0.90)]
DOCKL = [((0.40, 0.50, -0.55), (1.00, 0.95, 0.88), 0.95),
         ((-0.60, -0.35, 0.35), (0.50, 0.68, 1.00), 0.45),
         ((0.10, 0.20, 0.95), (0.85, 0.88, 1.00), 0.35)]


def ceiling():
    z = V.C + Q["top_plate_t"] + 1.6 + 30 + 3
    return [Body("ceiling", cq.Workplane("XY", origin=(0, 0, z + 15)).box(2600, 2600, 30).val(),
                 0.0, "plate", "set")]


def main():
    bodies = V.build_v2()
    mesh = R.build_mesh(bodies)
    print(f"Mk2 mesh: {mesh.tri.shape[0]} triangles")
    views = [
        ("v2_01_front",        R.orbit(0, 6, 1680, (0, 0, -55), 30), None),
        ("v2_02_side",         R.orbit(-90, 4, 1700, (0, 0, -60), 30), None),
        ("v2_03_threequarter", R.orbit(36, 14, 1600, (0, 0, -45), 30), None),
        ("v2_04_underside",    R.orbit(26, -46, 1300, (-10, 0, -150), 34), UNDER),
        ("v2_05_face",         R.orbit(5, 7, 1150, (190, 0, -5), 32), None),
    ]
    for name, cam, lights in views:
        print(f"  {name}")
        R.save(R.render(bodies, cam, W, H, SS, mesh=mesh, lights=lights, bg=BG), name)

    docked = bodies + V.build_dock2() + ceiling()
    dmesh = R.build_mesh(docked)
    print("  v2_06_docked")
    R.save(R.render(docked, R.orbit(42, -4, 1850, (0, 0, -10), 32), W, H, SS,
                    mesh=dmesh, lights=DOCKL, bg=BG), "v2_06_docked")


if __name__ == "__main__":
    main()
