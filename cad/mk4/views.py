"""Mk4 render set."""
from __future__ import annotations

import cadquery as cq
import numpy as np
from PIL import Image

import cad.renderer as R
import cad.mk4.model as V
from cad.mk1.model import Body
from cad.mk4.params import V4 as Q

W, H, SS = 1600, 1200, 2
BG = (np.array([0.030, 0.062, 0.070]), np.array([0.075, 0.165, 0.175]))
UNDER = [((0.45, 0.55, 0.35), (1.00, 0.97, 0.92), 0.95),
         ((-0.60, -0.30, 0.30), (0.55, 0.72, 1.00), 0.45),
         ((0.25, 0.35, -0.90), (0.70, 0.85, 1.00), 0.90)]
DOCKL = [((0.40, 0.50, -0.55), (1.00, 0.95, 0.88), 0.95),
         ((-0.60, -0.35, 0.35), (0.50, 0.68, 1.00), 0.45),
         ((0.10, 0.20, 0.95), (0.85, 0.88, 1.00), 0.35)]


def dock(z=None):
    """Ceiling dish for the Mk4 dock plate."""
    z = V.C + 4.0 if z is None else z
    d, dep, w = 150.0, 26.0, 3.0
    body = V.revolve_profile([(0, 0), (d / 2, 0), (d / 2 - 7, dep * 0.55),
                              (d / 2 - 22, dep), (0, dep)])
    inner = V.revolve_profile([(0, 0), (d / 2 - w, 0), (d / 2 - 7 - w, dep * 0.55),
                               (d / 2 - 22 - w, dep - w), (0, dep - w)])
    dish = body.cut(inner).fuse(
        cq.Workplane("XY", origin=(0, 0, dep)).circle(d / 2 + 12).extrude(w).val()
    ).translate((0, 0, z))
    out = [Body("dock_dish", dish, 0.0, "foam", "dock", note="150 dia x 26 deep, 3D printed")]
    out.append(Body("dock_magnet", cq.Workplane("XY", origin=(0, 0, z)).circle(15).circle(8)
                    .extrude(4).val(), 0.0, "metal4", "dock", note="ring magnet, about 5 gf"))
    out.append(Body("dock_pin_c", cq.Workplane("XY", origin=(0, 0, z - 8)).circle(1.6)
                    .extrude(8).val(), 0.0, "gold4", "dock", note="+5 V pogo pin"))
    for i in range(3):
        a = 2 * np.pi * i / 3 + np.pi / 6
        out.append(Body(f"dock_pin_g{i}", cq.Workplane(
            "XY", origin=(32 * np.cos(a), 32 * np.sin(a), z - 8)).circle(1.6).extrude(8).val(),
            0.0, "gold4", "dock"))
    return out


def ceiling():
    z = V.C + 4.0 + 26 + 3
    return [Body("ceiling", cq.Workplane("XY", origin=(0, 0, z + 16)).box(2600, 2600, 32).val(),
                 0.0, "foam", "set")]


def expression_sheet(names=("idle", "happy", "listening", "speaking", "love", "sleepy"),
                     tw=760, th=560):
    tiles = []
    for n in names:
        print(f"  expression: {n}")
        bodies = V.build_v4(expression=n)
        img = R.render(bodies, R.orbit(3, 6, 1060, (300, 0, 80), 30), tw, th, 2,
                       mesh=R.build_mesh(bodies), bg=BG)
        tiles.append(Image.fromarray(img))
    sheet = Image.new("RGB", (tw * 3, th * 2))
    for i, t in enumerate(tiles):
        sheet.paste(t, ((i % 3) * tw, (i // 3) * th))
    sheet.save(f"{R.OUT}/v4_07_expressions.png")
    print(f"    wrote {R.OUT}/v4_07_expressions.png")


def main():
    bodies = V.build_v4()
    mesh = R.build_mesh(bodies)
    print(f"Mk4 mesh: {mesh.tri.shape[0]} triangles")
    views = [
        ("v4_01_front",        R.orbit(0, 6, 2200, (0, 0, -90), 30), None),
        ("v4_02_side",         R.orbit(-90, 4, 2250, (0, 0, -90), 30), None),
        ("v4_03_threequarter", R.orbit(36, 13, 2150, (0, 0, -80), 30), None),
        ("v4_04_underside",    R.orbit(26, -44, 1750, (0, 0, -300), 34), UNDER),
        ("v4_05_face",         R.orbit(4, 6, 1200, (330, 0, 90), 32), None),
    ]
    for name, cam, lights in views:
        print(f"  {name}")
        R.save(R.render(bodies, cam, W, H, SS, mesh=mesh, lights=lights, bg=BG), name)
    docked = bodies + dock() + ceiling()
    print("  v4_06_docked")
    R.save(R.render(docked, R.orbit(42, -4, 2500, (0, 0, -40), 32), W, H, SS,
                    mesh=R.build_mesh(docked), lights=DOCKL, bg=BG), "v4_06_docked")
    expression_sheet()


if __name__ == "__main__":
    main()
