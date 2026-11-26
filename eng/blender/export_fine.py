"""Export the Mk4 CAD as fine STLs for Blender, grouped by material, plus one STL per
propeller, the envelope and visor on their own, the ceiling dock and a ceiling slab.
Writes eng/blender/meshes/*.stl and eng/blender/meshes/manifest.json (palette, groups,
thruster frames). Units stay in mm; build_scene.py scales to metres."""
from __future__ import annotations

import json
import os
import sys
import time

import cadquery as cq
from cadquery import exporters

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
import importlib                          # noqa: E402
V4 = importlib.import_module(os.environ.get("BUOY_MODEL", "buoy_v4"))   # noqa: E402
import buoy_v4_views as VW                # noqa: E402
from buoy_model import MATS               # noqa: E402
from buoy_v4_params import V4 as Q, R  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
MESH = os.path.join(HERE, os.environ.get("BUOY_MESHES", "meshes"))
os.makedirs(MESH, exist_ok=True)
TOL = float(os.environ.get("BUOY_TOL", 0.05))
ATOL = float(os.environ.get("BUOY_ATOL", 0.03))   # tight by default: the face shells sit 0.5 mm off a 450 mm sphere

t0 = time.time()
if os.environ.get("BUOY_KIT"):
    bodies = V4.kit_bodies()
    json.dump([dict(name=b.name, c=list(b.shape.Center().toTuple()), mass=b.mass, note=b.note)
               for b in bodies], open(os.path.join(MESH, "kit.json"), "w"), indent=1)
else:
    bodies = V4.build_v4(expression="happy") + VW.dock() + VW.ceiling()


def explode_offset(name: str):
    """Assembly offsets for the exploded view (BUOY_EXPLODE=1)."""
    import math as _m
    if name.startswith(("led_panel", "visor_", "px_", "camera_")):
        return (260, 0, 40)
    if name.startswith("fin_"):
        return (0, 150 if name.endswith("_l") else -150, 90)
    for i in range(3):
        if name.endswith(f"_{i}") and name.startswith(("duct_pod", "motor_", "prop_", "esc_", "arm_", "bay_socket")):
            a = _m.radians(120 * i)
            return (190 * _m.cos(a), 190 * _m.sin(a), -40)
    if name.endswith("_3") and name.startswith(("duct_pod", "motor_", "prop_", "esc_", "arm_")) or name == "nozzle_glow":
        return (0, 0, -300)
    if name.startswith(("gondola", "grille", "accent_", "bay_", "battery", "board", "amp", "charger", "imu", "tof", "speaker", "misc", "reserve", "ballast")):
        return (0, 0, -170)
    if name.startswith("dock_"):
        return (0, 0, 130)
    return None


if os.environ.get("BUOY_EXPLODE"):
    for b in bodies:
        off = explode_offset(b.name)
        if off:
            b.shape = b.shape.translate(off)
groups: dict[str, list] = {}
singles: dict[str, tuple] = {}
for b in bodies:
    if os.environ.get("BUOY_KIT") or b.name.startswith("prop_") or b.name in ("envelope", "visor_film"):
        singles[b.name] = (b.shape, b.mat)
        continue
    key = b.mat
    if key in ("px_c", "px_w", "px_r", "px_y"):
        key = "px_lit"
    if b.group == "dock":
        key = "dock_" + key
    elif b.group == "set":
        key = "set_" + key
    groups.setdefault(key, []).append(b.shape)

manifest = {"palette": {}, "objects": [], "thrusters": []}


def pal(mat: str):
    m = MATS[mat]
    manifest["palette"][mat] = dict(color=list(m.color), rough=m.rough, alpha=m.alpha,
                                    metal=m.metal, emissive=list(m.emissive) if m.emissive else None)


for key, shapes in groups.items():
    path = os.path.join(MESH, f"{key}.stl")
    comp = cq.Compound.makeCompound(shapes)
    tol = 0.25 if key.startswith("set_") else TOL
    exporters.export(comp, path, tolerance=tol, angularTolerance=ATOL)
    mat = key.split("_", 1)[1] if key.startswith(("dock_", "set_")) else key
    mat = "glow" if mat == "px_lit" else mat
    pal(mat)
    manifest["objects"].append(dict(file=f"{key}.stl", mat=mat, kind="group",
                                    dock=key.startswith("dock_"), set=key.startswith("set_")))
    print(f"{key:16s} {len(shapes):4d} bodies  {os.path.getsize(path)/1e6:6.1f} MB")

for name, (shape, mat) in singles.items():
    path = os.path.join(MESH, f"{name}.stl")
    exporters.export(shape, path, tolerance=TOL, angularTolerance=ATOL)
    pal(mat)
    manifest["objects"].append(dict(file=f"{name}.stl", mat=mat, kind=name.split("_")[0],
                                    dock=False, set=False))
    print(f"{name:16s}  1 body    {os.path.getsize(path)/1e6:6.1f} MB")

for i in range(4):
    o, ex, ey, ez = V4.thruster_frame(i)
    manifest["thrusters"].append(dict(origin=[o.x, o.y, o.z], axis=[ez.x, ez.y, ez.z],
                                      d=Q["vert_prop_d"] if i == 3 else Q["prop_d"]))
manifest["R"] = R
manifest["ceiling_z"] = V4.C + 4.0 + 26 + 3
json.dump(manifest, open(os.path.join(MESH, "manifest.json"), "w"), indent=1)
print(f"done in {time.time()-t0:.0f}s -> {MESH}")
