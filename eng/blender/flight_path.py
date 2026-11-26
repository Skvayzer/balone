"""Render the simulated Mk5 flight test as one picture: the trajectory from eng/out/03_traj_mk5.npz
drawn as a line, the robot shown at the key moments, the ceiling dock at the end.

    blender -b --python eng/blender/flight_path.py -- [--samples N] [--size WxH]
"""
from __future__ import annotations

import math
import os
import runpy
import sys

import bpy
import numpy as np
from mathutils import Euler, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, "eng", "out")
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def opt(name, default):
    return argv[argv.index(name) + 1] if name in argv else default


SAMPLES = int(opt("--samples", 160))
W, H = (int(v) for v in opt("--size", "1600x600").split("x"))

sys.argv = [sys.argv[0], "--", "--meshes", "meshes_v5", "--prefix", "v5_path", "--views", "none",
            "--samples", str(SAMPLES), "--size", f"{W}x{H}"]
G = runpy.run_path(os.path.join(HERE, "build_scene.py"), run_name="path")
scene = bpy.context.scene
new_mat = G["new_mat"]
robot_objs = [o for o in scene.objects if o.type == "MESH" and G["robot"] in o.users_collection]
for c in (G["dock"], G["setc"]):
    c.hide_render = True
for o in [o for o in scene.objects if o.type == "LIGHT"]:
    bpy.data.objects.remove(o)

# ------------------------------------------------------------------ trajectory
D = np.load(os.path.join(OUT, "03_traj_mk5.npz"), allow_pickle=True)
t, x, y, z, yaw = D["t"], D["x"], D["y"], D["z"], D["yaw"]
z_origin = z + float(D["com_depth"])                      # log z is the centre of mass; the CAD origin sits above it
KEYS = [(3.0, "1", 0.45), (50.0, "2", 0.45), (68.0, "3", 0.45), (150.0, "4", 1.0)]   # time, label, opacity


def at(tk):
    i = int(np.searchsorted(t, tk))
    i = min(max(i, 0), len(t) - 1)
    return Vector((float(x[i]), float(y[i]), float(z_origin[i]))), float(yaw[i])


# robot copies: linked duplicates of every robot mesh under one empty per key moment
col = bpy.data.collections.new("path")
scene.collection.children.link(col)
ghost_mats = {}


def ghost(mat, alpha):
    """A translucent copy of a material for the earlier poses."""
    key = (mat.name, alpha)
    if key not in ghost_mats:
        m = mat.copy()
        m.surface_render_method = "BLENDED"
        bsdf = m.node_tree.nodes.get("Principled BSDF")
        if bsdf:
            bsdf.inputs["Alpha"].default_value = alpha
        ghost_mats[key] = m
    return ghost_mats[key]


CAM_EYE = Vector((-1.6, -7.2, 2.0))
for k, (tk, _label, alpha) in enumerate(KEYS):
    pos, yw = at(tk)
    rig = bpy.data.objects.new(f"pose_{k}", None)
    col.objects.link(rig)
    rig.location = pos
    to_cam = CAM_EYE - pos                                  # face (+X of the robot) turned toward the camera
    rig.rotation_euler = Euler((0, 0, math.atan2(to_cam.y, to_cam.x)))
    for o in robot_objs:
        d = o.copy()
        d.data = o.data.copy() if alpha < 1.0 else o.data
        d.parent = rig
        col.objects.link(d)
        if alpha < 1.0:
            for i, m in enumerate(d.data.materials):
                if m is not None:
                    d.data.materials[i] = ghost(m, alpha)
for o in robot_objs:                                      # the original stays out of the picture
    o.hide_render = True

# the path as a bevelled curve
cu = bpy.data.curves.new("traj", "CURVE")
cu.dimensions = "3D"
cu.bevel_depth = 0.02
cu.bevel_resolution = 4
sp = cu.splines.new("POLY")
step = max(1, len(t) // 400)
pts = [(float(x[i]), float(y[i]), float(z_origin[i])) for i in range(0, len(t), step)]
sp.points.add(len(pts) - 1)
for p, (px, py, pz) in zip(sp.points, pts):
    p.co = (px, py, pz, 1.0)
path = bpy.data.objects.new("traj", cu)
col.objects.link(path)
path.data.materials.append(new_mat("traj", (0.85, 0.37, 0.0), rough=0.5, emissive=(0.85, 0.37, 0.0), _strength=1.5))

# room: floor, a ceiling patch with the dock, soft grey world
floor = new_mat("pfloor", (0.86, 0.86, 0.85), rough=0.9)
bpy.ops.mesh.primitive_plane_add(size=16, location=(1.0, 0.5, 0))
bpy.context.active_object.data.materials.append(floor)
ceil = new_mat("pceil", (0.93, 0.93, 0.92), rough=0.9)
bpy.ops.mesh.primitive_plane_add(size=1.6, location=(2.0, 0.0, 2.70))
bpy.context.active_object.data.materials.append(ceil)
bpy.ops.mesh.primitive_cylinder_add(radius=0.075, depth=0.024, location=(2.0, 0.0, 2.67))
bpy.context.active_object.data.materials.append(new_mat("pdock", (0.95, 0.95, 0.95), rough=0.5))

# labels: small text objects facing the camera
cam_eye, cam_tgt = CAM_EYE, Vector((1.0, 0.4, 1.45))
cam_rot = (cam_tgt - cam_eye).to_track_quat("-Z", "Y").to_euler()
lab_mat = new_mat("plabel", (0.13, 0.22, 0.39), rough=0.6)
for k, (tk, label, _a) in enumerate(KEYS):
    pos, _ = at(tk)
    tc = bpy.data.curves.new(f"lab{k}", "FONT")
    tc.body = label
    tc.size = 0.26
    tc.align_x = "CENTER"
    to = bpy.data.objects.new(f"lab{k}", tc)
    col.objects.link(to)
    to.location = pos + Vector((0, 0, -0.66))
    to.rotation_euler = cam_rot
    to.data.materials.append(lab_mat)

world = bpy.data.worlds.new("pw")
scene.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.96, 0.96, 0.95, 1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 1.0


def area(name, loc, target, power, size):
    ld = bpy.data.lights.new(name, "AREA")
    ld.energy, ld.size = power, size
    lo = bpy.data.objects.new(name, ld)
    scene.collection.objects.link(lo)
    lo.location = loc
    lo.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()


area("key", (3, -4, 5), (1, 0.3, 1.5), 1500, 4)
area("fill", (-4, -3, 3), (1, 0.3, 1.5), 500, 4)

cd = bpy.data.cameras.new("cam")
cd.sensor_fit = "HORIZONTAL"
cd.angle_x = math.radians(46)
co = bpy.data.objects.new("cam", cd)
scene.collection.objects.link(co)
co.location = cam_eye
co.rotation_euler = cam_rot
scene.camera = co
scene.view_settings.exposure = 0.0
scene.render.filepath = os.path.join(OUT, "03_flight_path_mk5.png")
bpy.ops.render.render(write_still=True)
print("rendered", scene.render.filepath)
