"""Headless Blender scene for the Mk4 robot.

    blender -b --python eng/blender/build_scene.py -- [--engine CYCLES|EEVEE] [--samples N]
                                                      [--views front,side,...|all] [--turntable]
                                                      [--export] [--save] [--size 1600x1200]

Imports eng/blender/meshes/*.stl (mm), builds PBR materials from the CAD palette, studio
lighting, the same camera set as out/renders/v4_*.png, renders to out/blender/."""
from __future__ import annotations

import json
import math
import os
import sys
import time

import bmesh
import bpy
from mathutils import Matrix, Quaternion, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, "out", "blender")
os.makedirs(OUT, exist_ok=True)
S = 0.001                                           # mm -> m

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def opt(name, default=None, flag=False):
    if name in argv:
        return True if flag else argv[argv.index(name) + 1]
    return False if flag else default


MESH = os.path.join(HERE, opt("--meshes", "meshes"))
PREFIX = opt("--prefix", "v4_blender")

ENGINE = opt("--engine", "CYCLES").upper()
SAMPLES = int(opt("--samples", 192))
VIEWS = opt("--views", "all")
W, H = (int(v) for v in opt("--size", "1600x1200").split("x"))
MAN = json.load(open(os.path.join(MESH, "manifest.json")))

# ----------------------------------------------------------------------------- scene reset
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = "METRIC"
scene.unit_settings.scale_length = 1.0
scene.render.resolution_x, scene.render.resolution_y = W, H
scene.render.resolution_percentage = 100
scene.render.film_transparent = False
try:
    scene.view_settings.view_transform = "Khronos PBR Neutral"      # keeps hue and saturation
except TypeError:
    scene.view_settings.view_transform = "Filmic"
scene.view_settings.exposure = 0.0


def set_engine(engine, samples):
    if engine == "CYCLES":
        scene.render.engine = "CYCLES"
        prefs = bpy.context.preferences.addons["cycles"].preferences
        prefs.compute_device_type = "METAL"
        prefs.refresh_devices()
        for d in prefs.devices:
            d.use = d.type == "METAL"
        scene.cycles.device = "GPU"
        scene.cycles.samples = samples
        scene.cycles.use_denoising = True
        scene.cycles.denoiser = "OPENIMAGEDENOISE"
        scene.cycles.use_adaptive_sampling = True
        scene.cycles.adaptive_threshold = 0.02
        scene.cycles.max_bounces = 8
        scene.cycles.transmission_bounces = 8
        scene.cycles.transparent_max_bounces = 16
        scene.cycles.caustics_reflective = False
        scene.cycles.caustics_refractive = False
        scene.cycles.blur_glossy = 1.0
    else:
        scene.render.engine = "BLENDER_EEVEE"
        scene.eevee.taa_render_samples = max(32, samples // 4)
        scene.eevee.use_raytracing = True
        scene.eevee.use_shadows = True


# ----------------------------------------------------------------------------- materials
def srgb(c):
    return (*c, 1.0)


def new_mat(name, color, rough=0.4, metal=0.0, alpha=1.0, emissive=None, _strength=6.0, **kw):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = srgb(color)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    for k, v in kw.items():
        bsdf.inputs[k].default_value = v
    if emissive:
        bsdf.inputs["Emission Color"].default_value = srgb(emissive)
        bsdf.inputs["Emission Strength"].default_value = _strength
    if alpha < 1.0 and "Transmission Weight" not in kw:
        bsdf.inputs["Alpha"].default_value = alpha
        m.surface_render_method = "BLENDED"
        m.use_transparent_shadow = True
    return m


P = MAN["palette"]
MATS = {}
for key, p in P.items():
    kw = {}
    if key in ("film_blue", "film_dk", "film_grey", "film_white", "film_orange"):
        # metallized PET film: slightly glossy pearl, soft coat, a touch of sheen
        kw = dict(**{"Coat Weight": 0.45, "Coat Roughness": 0.15, "Sheen Weight": 0.15,
                     "Specular IOR Level": 0.6})
        MATS[key] = new_mat(key, p["color"], rough=max(0.18, p["rough"] * 0.9), metal=0.10, **kw)
    elif key == "film_fin":
        MATS[key] = new_mat(key, p["color"], rough=0.2, metal=0.1,
                            **{"Transmission Weight": 0.35, "IOR": 1.45, "Coat Weight": 0.3})
    elif key == "smoked4":
        # smoked PET lens as a tinted, semi-transparent film (no refraction: a thin faceted shell
        # with real transmission threw jagged light patches over the LED grid)
        MATS[key] = new_mat(key, (0.03, 0.05, 0.09), rough=0.22, alpha=0.42,
                            **{"Specular IOR Level": 0.25, "Coat Weight": 0.0})
        MATS[key].surface_render_method = "BLENDED"
        MATS[key].use_transparent_shadow = True
    elif key == "glow":
        MATS[key] = new_mat(key, (0.05, 0.45, 0.6), rough=0.5, emissive=(0.20, 0.85, 1.0),
                            _strength=9.0, **{"Specular IOR Level": 0.2})
    elif key == "px_off":
        MATS[key] = new_mat(key, (0.012, 0.018, 0.028), rough=0.85, **{"Specular IOR Level": 0.05})
    elif key == "prop":
        MATS[key] = new_mat(key, p["color"], rough=0.3, **{"Coat Weight": 0.2})
    elif key in ("bay", "bay_dk", "duct"):
        MATS[key] = new_mat(key, p["color"], rough=p["rough"], metal=p["metal"], **{"Coat Weight": 0.15})
    elif key == "nozzle":
        MATS[key] = new_mat(key, p["color"], rough=0.3, emissive=p["emissive"], _strength=5.0)
    elif key == "foam":
        MATS[key] = new_mat(key, p["color"], rough=0.7, **{"Subsurface Weight": 0.08,
                                                            "Subsurface Radius": (0.02, 0.02, 0.02)})
    else:
        MATS[key] = new_mat(key, p["color"], rough=p["rough"], metal=p["metal"],
                            alpha=p["alpha"] if key != "lens4" else 1.0,
                            emissive=p["emissive"])
MATS["set_foam"] = new_mat("ceiling", (0.62, 0.64, 0.68), rough=0.9, **{"Specular IOR Level": 0.2})

# ----------------------------------------------------------------------------- import
robot = bpy.data.collections.new("robot")
dock = bpy.data.collections.new("dock")
setc = bpy.data.collections.new("set")
for c in (robot, dock, setc):
    scene.collection.children.link(c)


def clean(obj, angle_deg=30.0, smooth_all=False):
    me = obj.data
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.02 * S)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    me.update()
    for p in me.polygons:
        p.use_smooth = True
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    if not smooth_all:
        bpy.ops.object.shade_smooth_by_angle(angle=math.radians(angle_deg))
    obj.select_set(False)


OBJS = {}
for o in MAN["objects"]:
    path = os.path.join(MESH, o["file"])
    bpy.ops.wm.stl_import(filepath=path, global_scale=S)
    obj = bpy.context.selected_objects[0]
    name = o["file"][:-4]
    obj.name = name
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)   # bake mm->m into the mesh
    for c in obj.users_collection:
        c.objects.unlink(obj)
    (setc if o["set"] else dock if o["dock"] else robot).objects.link(obj)
    matkey = "set_foam" if o["set"] else o["mat"]
    obj.data.materials.clear()
    obj.data.materials.append(MATS[matkey])
    if name == "envelope":
        clean(obj, smooth_all=True)
        ws = obj.modifiers.new("wn", "WEIGHTED_NORMAL")
        ws.keep_sharp = False
    elif name in ("visor_film", "visor_lens"):
        clean(obj, smooth_all=True)
        obj.modifiers.new("wn", "WEIGHTED_NORMAL").keep_sharp = False
    elif name.startswith("prop_") or name in ("film_fin", "px_lit", "px_off"):
        clean(obj, 40.0)
    else:
        clean(obj, 30.0)
    OBJS[name] = obj

# props on their own pivots so they can spin in the turntable
for i, t in enumerate(MAN["thrusters"]):
    obj = OBJS[f"prop_{i}"]
    piv = Vector(t["origin"]) * S
    obj.data.transform(Matrix.Translation(-piv))
    obj.location = piv
    obj["axis"] = t["axis"]

# ----------------------------------------------------------------------------- world + lights
world = bpy.data.worlds.new("studio")
scene.world = world
world.use_nodes = True
wn = world.node_tree
bg = wn.nodes["Background"]
tc = wn.nodes.new("ShaderNodeTexCoord")
mp = wn.nodes.new("ShaderNodeMapping")
mp.inputs["Rotation"].default_value = (0, math.radians(90), 0)
gr = wn.nodes.new("ShaderNodeTexGradient")
ramp = wn.nodes.new("ShaderNodeValToRGB")
ramp.color_ramp.elements[0].color = (0.012, 0.030, 0.036, 1)
ramp.color_ramp.elements[1].color = (0.060, 0.150, 0.165, 1)
ramp.color_ramp.elements[1].position = 0.75
wn.links.new(tc.outputs["Window"], mp.inputs["Vector"])
wn.links.new(mp.outputs["Vector"], gr.inputs["Vector"])
wn.links.new(gr.outputs["Fac"], ramp.inputs["Fac"])
wn.links.new(ramp.outputs["Color"], bg.inputs["Color"])
bg.inputs["Strength"].default_value = 1.0
# the window gradient is camera-space, so lighting comes from real lamps:


def area(name, loc, target, power, size, color=(1, 1, 1)):
    ld = bpy.data.lights.new(name, "AREA")
    ld.energy, ld.size, ld.color = power, size, color
    ld.shape = "DISK"
    lo = bpy.data.objects.new(name, ld)
    scene.collection.objects.link(lo)
    lo.location = loc
    aim(lo, target)
    return lo


def aim(obj, target):
    d = Vector(target) - obj.location
    obj.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


def lights(rig="default"):
    for o in [o for o in scene.objects if o.type == "LIGHT"]:
        bpy.data.objects.remove(o)
    if rig == "under":
        area("key", (1.6, 1.4, 0.9), (0, 0, -0.3), 300, 1.6, (1.0, 0.97, 0.92))
        area("fill", (-1.8, -0.9, 0.5), (0, 0, -0.3), 120, 2.4, (0.6, 0.75, 1.0))
        area("floor", (0.5, 0.6, -2.2), (0, 0, -0.4), 170, 2.0, (0.75, 0.87, 1.0))
    elif rig == "kit":
        area("key", (0.6, -0.9, 1.4), (0, 0, 0), 420, 2.2, (1.0, 0.98, 0.94))
        area("fill", (-1.2, 0.8, 0.9), (0, 0, 0), 180, 2.6, (0.7, 0.8, 1.0))
        area("rim", (1.2, 1.0, 0.7), (0, 0, 0), 120, 1.6, (0.8, 0.9, 1.0))
    elif rig == "dock":
        area("key", (1.6, 1.6, -0.6), (0, 0, 0.1), 260, 1.8, (1.0, 0.96, 0.9))
        area("fill", (-1.9, -1.0, 0.4), (0, 0, 0), 110, 2.6, (0.55, 0.7, 1.0))
        area("rim", (0.3, 0.6, -2.4), (0, 0, 0), 50, 2.0, (0.85, 0.9, 1.0))
    else:
        area("key", (1.7, 1.3, 1.5), (0, 0, -0.1), 330, 1.8, (1.0, 0.97, 0.92))
        area("fill", (-2.0, -1.2, 0.3), (0, 0, -0.1), 120, 2.6, (0.6, 0.75, 1.0))
        area("rim", (-0.6, 1.8, 1.3), (0, 0, 0), 180, 1.2, (0.7, 0.9, 1.0))
        area("floor", (0.3, 0.2, -2.3), (0, 0, -0.3), 70, 2.5, (0.7, 0.85, 1.0))


# ----------------------------------------------------------------------------- compositor bloom
def bloom():
    try:
        nt = getattr(scene, "compositing_node_group", None)
        if nt is None:
            nt = bpy.data.node_groups.new("comp", "CompositorNodeTree")
            scene.compositing_node_group = nt
        if not any(n.bl_idname == "NodeGroupOutput" for n in nt.nodes):
            nt.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
            nt.nodes.new("NodeGroupOutput")
        rl = next((n for n in nt.nodes if n.bl_idname == "CompositorNodeRLayers"), None) \
            or nt.nodes.new("CompositorNodeRLayers")
        comp = next(n for n in nt.nodes if n.bl_idname == "NodeGroupOutput")
        gl = nt.nodes.new("CompositorNodeGlare")
        if "Type" in gl.inputs:
            gl.inputs["Type"].default_value = "Bloom"
        else:
            gl.glare_type = "BLOOM"
        for k, v in (("Threshold", 3.2), ("Strength", 0.22), ("Size", 0.35), ("Saturation", 1.0)):
            if k in gl.inputs:
                gl.inputs[k].default_value = v
            elif hasattr(gl, k.lower()):
                setattr(gl, k.lower(), v)
        print("bloom inputs:", [i.name for i in gl.inputs])
        nt.links.new(rl.outputs["Image"], gl.inputs["Image"])
        nt.links.new(gl.outputs["Image"], comp.inputs[0])
        return True
    except Exception as e:                                         # noqa: BLE001
        print("bloom skipped:", e)
        return False


# ----------------------------------------------------------------------------- cameras
def orbit(az_deg, el_deg, dist, target=(0, 0, -60), fov=32.0):
    az, el = math.radians(az_deg), math.radians(el_deg)
    t = Vector(target) * S
    eye = t + dist * S * Vector((math.cos(el) * math.cos(az), math.cos(el) * math.sin(az),
                                 math.sin(el)))
    return eye, t, fov


def camera(name, eye, target, fov):
    cd = bpy.data.cameras.new(name)
    cd.sensor_fit = "VERTICAL"
    cd.angle_y = math.radians(fov)
    cd.clip_start, cd.clip_end = 0.01, 50
    co = bpy.data.objects.new(name, cd)
    scene.collection.objects.link(co)
    co.location = eye
    aim(co, target)
    return co


T = MAN["thrusters"][0]["origin"]
VIEWDEFS = {
    "01_front":        (orbit(0, 6, 2200, (0, 0, -90), 30), "default", False),
    "02_side":         (orbit(-90, 4, 2250, (0, 0, -90), 30), "default", False),
    "03_threequarter": (orbit(36, 13, 2150, (0, 0, -80), 30), "default", False),
    "04_underside":    (orbit(26, -44, 1750, (0, 0, -300), 34), "under", False),
    "05_face":         (orbit(4, 6, 1200, (330, 0, 90), 32), "default", False),
    "06_docked":       (orbit(42, -4, 2500, (0, 0, -40), 32), "dock", True),
    "08_prop_closeup": (orbit(28, 14, 520, (T[0] - 20, T[1], T[2] - 10), 30), "default", False),
    "09_exploded":     (orbit(36, 14, 2500, (40, 0, -110), 30), "default", False),
    "10_parts_kit":    (orbit(-90, 62, 1250, (0, 0, 0), 34), "kit", False),
}


def show_dock(on):
    for c in (dock, setc):
        c.hide_render = not on
        c.hide_viewport = not on


def kit_floor():
    bpy.ops.mesh.primitive_plane_add(size=4.0, location=(0, 0, -0.002))
    fl = bpy.context.active_object
    fl.name = "kit_floor"
    fl.data.materials.append(new_mat("kit_floor", (0.80, 0.82, 0.85), rough=0.9))
    return fl


def render_views(names):
    bloom()
    if "10_parts_kit" in names:
        kit_floor()
    for key in names:
        (eye, tgt, fov), rig, docked = VIEWDEFS[key]
        show_dock(docked)
        lights(rig)
        cam = camera("cam_" + key, eye, tgt, fov)
        scene.camera = cam
        scene.render.filepath = os.path.join(OUT, f"{PREFIX}_{key}.png")
        t0 = time.time()
        bpy.ops.render.render(write_still=True)
        print(f"rendered {key} in {time.time()-t0:.0f}s -> {scene.render.filepath}")


def turntable(frames=144, fps=24, size=(1280, 720)):
    show_dock(False)
    lights("default")
    scene.render.resolution_x, scene.render.resolution_y = size
    piv = bpy.data.objects.new("tt_pivot", None)
    scene.collection.objects.link(piv)
    piv.location = (0, 0, -0.08)
    eye, tgt, fov = orbit(30, 10, 2150, (0, 0, -80), 30)
    cam = camera("cam_tt", eye, tgt, fov)
    cam.parent = piv
    cam.matrix_parent_inverse = piv.matrix_world.inverted()
    scene.camera = cam
    scene.frame_start, scene.frame_end = 1, frames
    scene.render.fps = fps
    piv.rotation_euler = (0, 0, 0)
    piv.keyframe_insert("rotation_euler", frame=1)
    piv.rotation_euler = (0, 0, math.radians(360))
    piv.keyframe_insert("rotation_euler", frame=frames + 1)
    for fc in piv.animation_data.action.fcurves if hasattr(piv.animation_data.action, "fcurves") else []:
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"
    # spin the props: 12 turns over the clip, each about its own axis
    for i in range(4):
        ob = OBJS[f"prop_{i}"]
        ax = Vector(ob["axis"])
        ob.rotation_mode = "QUATERNION"
        for f, ang in ((1, 0.0), (frames // 2, 6 * math.pi), (frames, 12 * math.pi - 1e-3)):
            ob.rotation_quaternion = Quaternion(ax, ang)
            ob.keyframe_insert("rotation_quaternion", frame=f)
    scene.render.image_settings.file_format = "PNG"
    os.makedirs(os.path.join(OUT, PREFIX + "_turntable"), exist_ok=True)
    scene.render.filepath = os.path.join(OUT, "turntable", "f_")
    t0 = time.time()
    bpy.ops.render.render(animation=True)
    print(f"turntable {frames} frames in {time.time()-t0:.0f}s -> {scene.render.filepath}")


def export_glb():
    show_dock(False)
    for o in scene.objects:
        o.select_set(o.type == "MESH" and robot in o.users_collection)
    path = os.path.join(OUT, PREFIX.replace("_blender", "") + "_buoy_home.glb")
    bpy.ops.export_scene.gltf(filepath=path, use_selection=True, export_apply=True,
                              export_yup=True)
    print("wrote", path, f"{os.path.getsize(path)/1e6:.1f} MB")


set_engine(ENGINE, SAMPLES)
if VIEWS != "none":
    names = list(VIEWDEFS) if VIEWS == "all" else [v for v in VIEWDEFS
                                                   if any(v.endswith(x) or v == x for x in VIEWS.split(","))]
    render_views(names)
if opt("--turntable", flag=True):
    set_engine("EEVEE", 64)
    turntable()
if opt("--export", flag=True):
    export_glb()
if opt("--save", flag=True):
    show_dock(True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, PREFIX.replace("_blender", "") + "_buoy_home.blend"))
    print("saved .blend")
