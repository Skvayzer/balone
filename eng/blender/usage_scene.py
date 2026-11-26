"""Concept renders of the Mk5 robot in use: guiding a person along a hospital corridor
and along a park path.

    blender -b --python eng/blender/usage_scene.py -- --assets <dir with *.hdr> [--human <file.blend> <object>]
                                                      [--samples N] [--size WxH] [--scenes indoor,outdoor]

Reuses build_scene.py for the robot (meshes, materials) by running it with --views none,
then builds the environment, places a person 1.8 m behind the robot and renders.
Environments: a built hospital-style corridor indoors (lit by a Poly Haven CC0 HDRI) and a park HDRI outdoors.  Person: a Blender CC0 human base mesh when given, else a stylised mannequin."""
from __future__ import annotations

import math
import os
import runpy
import sys

import bpy
from mathutils import Euler, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, "out", "blender")
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def opt(name, default=None, n=1):
    if name in argv:
        i = argv.index(name)
        return argv[i + 1] if n == 1 else argv[i + 1:i + 1 + n]
    return default


ASSETS = opt("--assets", os.path.join(HERE, "assets"))
HUMAN = opt("--human", None, 2)
SAMPLES = int(opt("--samples", 160))
W, H = (int(v) for v in opt("--size", "1600x1000").split("x"))
SCENES = opt("--scenes", "indoor,outdoor").split(",")
PERSON = opt("--person", "mannequin")          # mannequin | avatar (the downloaded suited character)
SUFFIX = opt("--suffix", "")                   # appended to the output file names

# ---------------------------------------------------------------- robot via build_scene.py
sys.argv = [sys.argv[0], "--", "--meshes", "meshes_v5", "--prefix", "v5_usage", "--views", "none",
            "--samples", str(SAMPLES), "--size", f"{W}x{H}"]
G = runpy.run_path(os.path.join(HERE, "build_scene.py"), run_name="usage")
scene = bpy.context.scene
robot_objs = [o for o in scene.objects if o.type == "MESH" and G["robot"] in o.users_collection]
for c in (G["dock"], G["setc"]):
    c.hide_render = True
    c.hide_viewport = True
for o in [o for o in scene.objects if o.type == "LIGHT"]:
    bpy.data.objects.remove(o)
new_mat = G["new_mat"]

# one empty carries the whole robot so it can be placed and turned as a unit
rig = bpy.data.objects.new("robot_rig", None)
scene.collection.objects.link(rig)
for o in robot_objs:
    if o.parent is None:
        o.parent = rig


def place_robot(pos, yaw_deg):
    rig.location = pos
    rig.rotation_euler = Euler((0, 0, math.radians(yaw_deg)))


# ---------------------------------------------------------------- helpers
def mesh_obj(name, verts, faces, mat, col=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    ob = bpy.data.objects.new(name, me)
    (col or scene.collection).objects.link(ob)
    ob.data.materials.append(mat)
    return ob


def box(name, center, size, mat, col=None):
    cx, cy, cz = center
    sx, sy, sz = (s / 2 for s in size)
    v = [(cx - sx, cy - sy, cz - sz), (cx + sx, cy - sy, cz - sz), (cx + sx, cy + sy, cz - sz), (cx - sx, cy + sy, cz - sz),
         (cx - sx, cy - sy, cz + sz), (cx + sx, cy - sy, cz + sz), (cx + sx, cy + sy, cz + sz), (cx - sx, cy + sy, cz + sz)]
    f = [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    return mesh_obj(name, v, f, mat, col)


def world_hdri(path, strength=1.0, rot_deg=0.0, visible=True):
    w = bpy.data.worlds.new("env")
    scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes["Background"]
    env = nt.nodes.new("ShaderNodeTexEnvironment")
    env.image = bpy.data.images.load(path)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Rotation"].default_value = (0, 0, math.radians(rot_deg))
    nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], env.inputs["Vector"])
    nt.links.new(env.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = strength
    scene.render.film_transparent = False
    scene.world.cycles_visibility.camera = visible


def camera(eye, target, fov=38.0, name="cam"):
    cd = bpy.data.cameras.new(name)
    cd.sensor_fit = "HORIZONTAL"
    cd.angle_x = math.radians(fov)
    cd.clip_end = 200
    co = bpy.data.objects.new(name, cd)
    scene.collection.objects.link(co)
    co.location = eye
    co.rotation_euler = (Vector(target) - Vector(eye)).to_track_quat("-Z", "Y").to_euler()
    scene.camera = co
    return co


def area_light(name, loc, target, power, size, color=(1, 1, 1)):
    ld = bpy.data.lights.new(name, "AREA")
    ld.energy, ld.size, ld.color = power, size, color
    lo = bpy.data.objects.new(name, ld)
    scene.collection.objects.link(lo)
    lo.location = loc
    lo.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return lo


# ---------------------------------------------------------------- the person
def mannequin(pos, yaw_deg, col, stride=0.30, height=1.72):
    """Gender-neutral ball-and-stick figure in a walking pose: spheres at the joints, tapered
    capsules between them, one matte clay material. Faces +Y at yaw 0."""
    clay = new_mat("clay", (0.78, 0.76, 0.72), rough=0.55, **{"Subsurface Weight": 0.15,
                                                                "Subsurface Radius": (0.03, 0.02, 0.015)})
    parent = bpy.data.objects.new("person", None)
    col.objects.link(parent)
    parent.location = pos
    parent.rotation_euler = Euler((0, 0, math.radians(yaw_deg)))
    k = height / 1.72

    def own(ob, name):
        ob.name = name
        ob.data.materials.append(clay)
        for p in ob.data.polygons:
            p.use_smooth = True
        ob.parent = parent
        for c in ob.users_collection:
            c.objects.unlink(ob)
        col.objects.link(ob)
        return ob

    def ball(name, p, r):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=r * k, location=Vector(p) * k, segments=32, ring_count=16)
        return own(bpy.context.active_object, name)

    def bone(name, p0, p1, r0, r1):
        p0, p1 = Vector(p0) * k, Vector(p1) * k
        d = p1 - p0
        bpy.ops.mesh.primitive_cone_add(radius1=r0 * k, radius2=r1 * k, depth=d.length, location=(p0 + p1) / 2, vertices=32)
        ob = bpy.context.active_object
        ob.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
        return own(ob, name)

    s = stride
    # joints (x = right, y = forward, z = up), a mid-stride walk: left leg forward, right arm forward
    hip_l, hip_r = (-0.10, 0.0, 0.92), (0.10, 0.0, 0.92)
    knee_l, knee_r = (-0.10, s * 0.55, 0.50), (0.10, -s * 0.45, 0.48)
    ankle_l, ankle_r = (-0.10, s * 0.75, 0.08), (0.10, -s * 0.70, 0.10)
    sh_l, sh_r = (-0.20, 0.0, 1.42), (0.20, 0.0, 1.42)
    elb_l, elb_r = (-0.23, -s * 0.45, 1.16), (0.23, s * 0.45, 1.16)
    wr_l, wr_r = (-0.22, -s * 0.55, 0.92), (0.22, s * 0.85, 0.98)
    bone("pelvis", (-0.10, 0, 0.95), (0.10, 0, 0.95), 0.09, 0.09)
    bone("spine", (0, 0, 0.93), (0, 0, 1.40), 0.11, 0.14)
    bone("shoulders", sh_l, sh_r, 0.07, 0.07)
    bone("neck", (0, 0, 1.40), (0, 0, 1.52), 0.05, 0.05)
    ball("head", (0, 0.01, 1.63), 0.115)
    for side, hip, knee, ankle, sh, elb, wr in (("l", hip_l, knee_l, ankle_l, sh_l, elb_l, wr_l),
                                                ("r", hip_r, knee_r, ankle_r, sh_r, elb_r, wr_r)):
        ball(f"hip_{side}", hip, 0.075); ball(f"knee_{side}", knee, 0.06); ball(f"ankle_{side}", ankle, 0.05)
        bone(f"thigh_{side}", hip, knee, 0.075, 0.06); bone(f"shin_{side}", knee, ankle, 0.06, 0.045)
        toe = (ankle[0], ankle[1] + 0.14, 0.03)
        bone(f"foot_{side}", (ankle[0], ankle[1] - 0.04, 0.035), toe, 0.045, 0.04)
        ball(f"shoulder_{side}", sh, 0.065); ball(f"elbow_{side}", elb, 0.05); ball(f"wrist_{side}", wr, 0.045)
        bone(f"upperarm_{side}", sh, elb, 0.06, 0.05); bone(f"forearm_{side}", elb, wr, 0.05, 0.04)
    return parent


def base_mesh_person(pos, yaw_deg, col):
    """Append a CC0 Blender human base mesh (static pose) and place it."""
    path, name = HUMAN
    with bpy.data.libraries.load(path, link=False) as (src, dst):
        if name not in src.objects:
            print("human object not found; available:", src.objects[:20])
            return None
        dst.objects = [name]
    ob = dst.objects[0]
    col.objects.link(ob)
    ob.location = pos
    ob.rotation_euler = Euler((0, 0, math.radians(yaw_deg)))
    if not ob.data.materials:
        ob.data.materials.append(new_mat("person_skin", (0.62, 0.52, 0.46), rough=0.6))
    return ob


def avatar_person(pos, yaw_deg, col, height=1.74, frame=12):
    """Clothed rigged avatar (three.js sample readyplayer.me.glb, Mixamo-compatible bones) posed
    with a frame of the Xbot sample's walk cycle, scaled to `height`, feet on the floor."""
    glb = os.path.join(ASSETS, "readyplayer.me.glb")
    xb = os.path.join(ASSETS, "Xbot.glb")
    if not (os.path.exists(glb) and os.path.exists(xb)):
        return None
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=xb)
    xobjs = [o for o in bpy.data.objects if o not in before]
    xarm = [o for o in xobjs if o.type == "ARMATURE"][0]
    for o in xobjs:
        if o.type == "MESH":
            o.hide_render = True
            o.hide_viewport = True
    xarm.animation_data_create()
    xarm.animation_data.action = bpy.data.actions.get("walk")
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=glb)
    objs = [o for o in bpy.data.objects if o not in before]
    arm = [o for o in objs if o.type == "ARMATURE"][0]
    for o in objs:                                   # the sample file carries a stray icosphere
        if o.type == "MESH" and (o.parent is None or o.name.startswith("Icosphere")):
            o.hide_render = True
            o.hide_viewport = True
    if arm.animation_data:
        arm.animation_data.action = None
    scene.frame_set(frame)
    bpy.context.view_layer.update()
    for pb in xarm.pose.bones:
        tgt = arm.pose.bones.get(pb.name.replace("mixamorig:", ""))
        if tgt is not None:
            tgt.rotation_mode = "QUATERNION"
            tgt.rotation_quaternion = pb.rotation_quaternion.copy()
    # measure the deformed mesh, then scale and drop to the floor
    def bbox():
        dg = bpy.context.evaluated_depsgraph_get()
        pts = []
        for o in objs:
            if o.type != "MESH":
                continue
            ev = o.evaluated_get(dg)
            me = ev.to_mesh()
            pts += [ev.matrix_world @ v.co for v in me.vertices]
            ev.to_mesh_clear()
        zs = [p.z for p in pts]
        return min(zs), max(zs)
    bpy.context.view_layer.update()
    z0, z1 = bbox()
    k = height / (z1 - z0)
    arm.scale = (k, k, k)
    bpy.context.view_layer.update()
    arm.rotation_mode = "XYZ"                                            # the importer leaves it in quaternion mode
    arm.rotation_euler = Euler((0, 0, math.radians(yaw_deg)))           # at rest the avatar faces -Y (the camera side)
    arm.location = Vector(pos)
    bpy.context.view_layer.update()
    z0, z1 = bbox()                                                      # measured in place, then dropped onto the floor
    arm.location.z -= z0 - pos[2]
    for o in objs:
        for c in o.users_collection:
            c.objects.unlink(o)
        col.objects.link(o)
    for o in xobjs:
        for c in o.users_collection:
            c.objects.unlink(o)
        col.objects.link(o)
    return arm


def person(pos, yaw_deg, col):
    if PERSON == "avatar":
        av = avatar_person(pos, yaw_deg, col)
        if av:
            return av
    if HUMAN:
        ob = base_mesh_person(pos, yaw_deg, col)
        if ob:
            return ob
    return mannequin(pos, yaw_deg, col)


# ---------------------------------------------------------------- scenes
def indoor():
    """Hospital-style corridor built from geometry, lit by the children's-hospital HDRI.
    The person walks toward +Y; the robot floats ahead, face turned back toward them."""
    scene.view_settings.exposure = 0.0
    col = bpy.data.collections.new("indoor")
    scene.collection.children.link(col)
    world_hdri(os.path.join(ASSETS, "childrens_hospital.hdr"), strength=0.6, rot_deg=90, visible=True)
    L, Wd, Hc = 24.0, 2.8, 2.9                                 # corridor along +Y, y in [-4, 20]
    y0, y1 = L / 2 - 4 - L / 2, L / 2 - 4 + L / 2
    floor = new_mat("floor", (0.74, 0.72, 0.68), rough=0.25, **{"Coat Weight": 0.3})
    wall = new_mat("wall", (0.90, 0.90, 0.87), rough=0.8)
    trim = new_mat("trim", (0.25, 0.45, 0.60), rough=0.5)
    door = new_mat("door", (0.55, 0.40, 0.30), rough=0.5)
    handle = new_mat("handle", (0.75, 0.76, 0.78), rough=0.3, metal=0.9)
    panel = new_mat("panel", (0.95, 0.95, 0.95), rough=0.3, emissive=(1, 1, 1), _strength=6.0)
    box("floor", (0, L / 2 - 4, -0.05), (Wd + 0.4, L, 0.1), floor, col)
    box("ceiling", (0, L / 2 - 4, Hc + 0.05), (Wd + 0.4, L, 0.1), wall, col)
    doors_y = [-2 + k * 4.0 for k in range(6)]
    dw = 1.0                                                    # door width; rails stop 0.08 m short of the frame
    for sgn in (-1, 1):
        box(f"wall{sgn}", (sgn * (Wd / 2 + 0.05), L / 2 - 4, Hc / 2), (0.1, L, Hc), wall, col)
        for y in doors_y:
            box(f"door{sgn}{y:.0f}", (sgn * (Wd / 2 - 0.02), y, 1.05), (0.03, dw, 2.1), door, col)
            box(f"frame{sgn}{y:.0f}", (sgn * (Wd / 2 - 0.01), y, 2.13), (0.05, dw + 0.12, 0.06), trim, col)
            box(f"handle{sgn}{y:.0f}", (sgn * (Wd / 2 - 0.07), y - dw / 2 + 0.12, 1.02), (0.06, 0.12, 0.025), handle, col)
        # handrail and skirting only between the doors
        edges = [y0] + [v for y in doors_y for v in (y - dw / 2 - 0.08, y + dw / 2 + 0.08)] + [y1]
        for i in range(0, len(edges), 2):
            a, b = edges[i], edges[i + 1]
            if b - a < 0.1:
                continue
            box(f"rail{sgn}{i}", (sgn * (Wd / 2 - 0.04), (a + b) / 2, 0.9), (0.06, b - a, 0.05), trim, col)
            box(f"skirt{sgn}{i}", (sgn * (Wd / 2 - 0.02), (a + b) / 2, 0.08), (0.02, b - a, 0.16), trim, col)
    for k in range(8):
        box(f"light{k}", (0, -3 + k * 3.0, Hc - 0.02), (0.6, 1.2, 0.03), panel, col)
    # mannequin: walks away (+Y). avatar: turned to face the camera, for the fun version
    person((-0.55, 0.0, 0.0), 180.0 if PERSON != "avatar" else 0.0, col)   # avatar yaw 0 = facing the camera
    place_robot((0.55, 2.4, 1.5), 270.0)
    camera((0.0, -3.4, 1.6), (0.05, 1.6, 1.15), fov=54, name="cam_indoor")
    area_light("fill", (-0.8, -2.5, 2.6), (0, 1, 1.2), 120, 1.6, (1.0, 0.97, 0.92))


def outdoor():
    scene.view_settings.exposure = 0.0
    col = bpy.data.collections.new("outdoor")
    scene.collection.children.link(col)
    world_hdri(os.path.join(ASSETS, "autumn_park.hdr"), strength=1.0, rot_deg=200, visible=True)
    grass = new_mat("grass", (0.20, 0.30, 0.12), rough=0.95)
    path = new_mat("path", (0.52, 0.47, 0.40), rough=0.9)
    box("ground", (0, 0, -0.05), (80, 80, 0.1), grass, col)
    box("path", (0, 10, 0.001), (2.2, 60, 0.012), path, col)
    # person walking the path, robot ahead and slightly higher
    pos_p = (0.2, 0.0, 0.0)
    person(pos_p, 0.0, col)
    place_robot((0.0, 2.3, 1.55), 270.0)
    camera((-2.6, -2.6, 1.5), (0.1, 1.3, 1.1), fov=50, name="cam_outdoor")
    area_light("sun_fill", (3, -4, 5), (0, 1, 1), 400, 3.0, (1.0, 0.95, 0.85))


def render(name):
    scene.render.filepath = os.path.join(OUT, f"v5_usage_{name}{SUFFIX}.png")
    bpy.ops.render.render(write_still=True)
    print("rendered", scene.render.filepath)


for name in SCENES:
    # fresh environment per scene: remove the previous one
    for c in list(scene.collection.children):
        if c.name in ("indoor", "outdoor"):
            for o in list(c.objects):
                bpy.data.objects.remove(o)
            bpy.data.collections.remove(c)
    for o in [o for o in scene.objects if o.type in ("CAMERA", "LIGHT")]:
        bpy.data.objects.remove(o)
    {"indoor": indoor, "outdoor": outdoor}[name]()
    render(name)
