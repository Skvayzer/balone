"""Render the view set asked for in the spec's modelling brief."""
from __future__ import annotations

import cadquery as cq

import cad.mk1.model as M
import cad.renderer as R
from cad.mk1.model import Body
from cad.mk1.params import P

W, H, SS = 1600, 1200, 2

UNDER_LIGHTS = [
    ((0.45, 0.55, 0.35), (1.00, 0.97, 0.92), 0.95),
    ((-0.60, -0.30, 0.30), (0.55, 0.72, 1.00), 0.45),
    ((0.25, 0.35, -0.90), (0.65, 0.80, 1.00), 0.85),     # strong bounce from below
]
DOCK_LIGHTS = [
    ((0.40, 0.50, -0.55), (1.00, 0.95, 0.88), 0.90),     # down-light from the dock
    ((-0.60, -0.35, 0.35), (0.50, 0.68, 1.00), 0.45),
    ((0.10, 0.20, 0.95), (0.85, 0.88, 1.00), 0.35),
]


def ceiling() -> list[Body]:
    z = P["bell_c"] + P["crown_disc_t"] + P["dock_depth"] + P["dock_wall"]
    slab = cq.Workplane("XY", origin=(0, 0, z + 15)).box(2400, 2400, 30).val()
    return [Body("ceiling", slab, 0.0, "foam", "set")]


def main():
    robot = M.build_robot()
    mesh = R.build_mesh(robot)
    print(f"robot mesh: {mesh.tri.shape[0]} triangles")

    views = [
        ("01_front",        R.orbit(0, 4, 1750, (0, 0, -70), 30), None, mesh, robot),
        ("02_side",         R.orbit(-90, 3, 1800, (0, 0, -80), 30), None, mesh, robot),
        ("03_threequarter", R.orbit(36, 12, 1650, (0, 0, -60), 32), None, mesh, robot),
        ("04_underside",    R.orbit(28, -52, 1350, (-40, 0, -210), 34), UNDER_LIGHTS, mesh, robot),
        ("05_face",         R.orbit(6, 5, 700, (288, 0, 18), 32), None, mesh, robot),
    ]
    for name, cam, lights, msh, bodies in views:
        print(f"  {name}")
        R.save(R.render(bodies, cam, W, H, SS, mesh=msh, lights=lights), name)

    docked = robot + M.build_dock() + ceiling()
    dmesh = R.build_mesh(docked)
    print("  06_docked")
    R.save(R.render(docked, R.orbit(40, -6, 1900, (0, 0, -40), 32), W, H, SS,
                    mesh=dmesh, lights=DOCK_LIGHTS), "06_docked")


if __name__ == "__main__":
    main()
