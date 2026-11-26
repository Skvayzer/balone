"""Export the Mk4 CAD as MuJoCo visual meshes, grouped by material (one STL per
colour) plus one STL per propeller so they can spin.  Writes eng/sim/meshes/ and
prints the <asset>/<geom> XML snippets used by buoy_mk4.xml."""
from __future__ import annotations

import os
import sys

import cadquery as cq
from cadquery import exporters

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import buoy_v4 as V4                       # noqa: E402
from buoy_model import MATS                # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
MESH = os.path.join(HERE, "meshes")
os.makedirs(MESH, exist_ok=True)

bodies = V4.build_v4(expression="happy")
groups: dict[str, list] = {}
props: dict[str, object] = {}
for b in bodies:
    if b.name.startswith("prop_"):
        props[b.name] = b.shape
        continue
    key = b.mat
    if key in ("px_c", "px_w", "px_r", "px_y"):
        key = "px_lit"
    groups.setdefault(key, []).append(b.shape)

assets, geoms = [], []
for key, shapes in groups.items():
    comp = cq.Compound.makeCompound(shapes)
    path = os.path.join(MESH, f"{key}.stl")
    exporters.export(comp, path, tolerance=0.6, angularTolerance=0.35)
    m = MATS.get(key)
    if key == "px_lit":
        rgba = "0.35 0.95 1.0 1"
    else:
        rgba = f"{m.color[0]:.3f} {m.color[1]:.3f} {m.color[2]:.3f} {m.alpha:.2f}"
    assets.append(f'    <mesh name="m_{key}" file="meshes/{key}.stl" scale="0.001 0.001 0.001"/>')
    geoms.append(f'      <geom type="mesh" mesh="m_{key}" rgba="{rgba}" contype="0" conaffinity="0" '
                 f'mass="0" group="1"/>')
    print(f"{key:12s} {len(shapes):4d} bodies -> {os.path.getsize(path)/1e6:.1f} MB")

for name, shape in props.items():
    path = os.path.join(MESH, f"{name}.stl")
    exporters.export(shape, path, tolerance=0.3, angularTolerance=0.3)
    c = shape.Center()
    print(f"{name}: centre {c.x:.0f} {c.y:.0f} {c.z:.0f} mm")
open(os.path.join(MESH, "snippets.xml"), "w").write("\n".join(assets) + "\n\n" + "\n".join(geoms) + "\n")
print("wrote meshes/snippets.xml")
