"""Record the MuJoCo flight test as a video (3x time-lapse) with a chase camera,
the target marker, and live thrust / wind / phase overlays.
Writes docs/reports/03_flight_test.mp4 and docs/reports/03_video_frames.png."""
from __future__ import annotations

import math
import os

import imageio
import mujoco
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from sim import fly

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), "docs", "reports")
W, H = 960, 540
SPEEDUP = 3.0
FPS = 30
FRAME_EVERY = int(round(SPEEDUP / FPS / fly.dt))

renderer = mujoco.Renderer(fly.model, H, W)
SPIN = [mujoco.mj_name2id(fly.model, mujoco.mjtObj.mjOBJ_JOINT, f"spin_prop_{i}") for i in range(4)]
spin_angle = np.zeros(4)
cam = mujoco.MjvCamera()
cam.type = mujoco.mjtCamera.mjCAMERA_FREE
cam.distance, cam.elevation, cam.azimuth = 2.3, -8.0, 150.0
opt = mujoco.MjvOption()
opt.flags[mujoco.mjtVisFlag.mjVIS_ACTUATOR] = True
look = np.array([0.0, 0.0, 1.2])
try:
    FONT = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 18)
    FONT_S = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 14)
except Exception:
    FONT = FONT_S = ImageFont.load_default()

frames = []
stills = {}
STILL_AT = {"climb 1 m": 12.0, "descend 1.2 m": 27.0, "forward 2 m": 44.0, "yaw 90 deg": 78.0,
            "hold in 0.4 m/s gust": 92.0, fly.PHASES[-1][2]: 126.0}


def add_marker(scene, pos, rgba, size=0.05):
    if np.any(np.isnan(pos)) or scene.ngeom >= scene.maxgeom:
        return
    g = scene.geoms[scene.ngeom]
    mujoco.mjv_initGeom(g, mujoco.mjtGeom.mjGEOM_SPHERE, np.array([size, 0, 0]),
                        np.asarray(pos, dtype=np.float64), np.eye(3).ravel(), np.asarray(rgba, np.float32))
    scene.ngeom += 1


def frame_cb(t, phase, p_ref, yaw_ref, u, wind):
    global look
    # spin the propeller meshes in proportion to each motor command (visual only)
    for i, j in enumerate(SPIN):
        if j >= 0 and u is not None:
            spin_angle[i] += 0.9 * np.sign(u[i]) * min(1.0, abs(u[i]) / 0.03)
            qa = fly.model.jnt_qposadr[j]
            fly.data.qpos[qa] = spin_angle[i]
            fly.data.qvel[fly.model.jnt_dofadr[j]] = 0.0
    p = fly.data.xipos[fly.hull]
    look += (p - look) * 0.08
    cam.lookat[:] = look + np.array([0, 0, 0.1])
    cam.azimuth = 135.0 + 25.0 * math.sin(t / 40.0)
    renderer.update_scene(fly.data, cam, opt)
    add_marker(renderer.scene, p_ref + np.array([0, 0, 0.210]) if not np.isnan(p_ref[0]) else p_ref,
               (0.2, 1.0, 0.3, 0.9), 0.06)
    img = Image.fromarray(renderer.render())
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle((0, 0, W, 34), fill=(0, 0, 0, 140))
    d.text((12, 8), f"Balone {fly.CFG['name']} in MuJoCo   t = {t:5.1f} s  ({SPEEDUP:.0f}x)    {phase}", font=FONT, fill="white")
    # thrust bars
    x0, y0 = 14, H - 92
    d.rectangle((x0 - 6, y0 - 22, x0 + 300, H - 8), fill=(0, 0, 0, 140))
    d.text((x0, y0 - 20), "thrust, gf  (+/- 6)", font=FONT_S, fill="white")
    names = ["ring 0 (front)", "ring 1", "ring 2", f"vertical (+ = {fly.VERT_WORD})"]
    for i in range(4):
        y = y0 + 2 + i * 16
        d.text((x0, y), names[i], font=FONT_S, fill="white")
        cx = x0 + 150
        d.line((cx, y + 2, cx, y + 12), fill=(200, 200, 200, 200))
        v = fly.gf(u[i]) if u is not None else 0.0
        col = (80, 220, 255, 230) if i < 3 else (255, 160, 60, 230)
        d.rectangle((min(cx, cx + v * 20), y + 3, max(cx, cx + v * 20), y + 11), fill=col)
    # wind + error
    wn = np.linalg.norm(wind)
    e = np.nan if np.isnan(p_ref[0]) else np.linalg.norm(p - p_ref)
    txt = f"wind {wn:.2f} m/s" + ("" if np.isnan(e) else f"    position error {e*100:4.0f} cm")
    d.rectangle((W - 330, H - 36, W - 8, H - 8), fill=(0, 0, 0, 140))
    d.text((W - 320, H - 31), txt, font=FONT_S, fill=(255, 120, 120) if wn > 0.05 else "white")
    if wn > 0.05:
        ang = math.atan2(wind[1], wind[0])
        cx, cy = W - 60, 70
        d.ellipse((cx - 28, cy - 28, cx + 28, cy + 28), outline=(255, 120, 120, 200), width=2)
        d.line((cx - 24 * math.cos(ang), cy + 24 * math.sin(ang), cx + 24 * math.cos(ang), cy - 24 * math.sin(ang)),
               fill=(255, 120, 120, 230), width=3)
        d.text((cx - 20, cy + 32), "gust", font=FONT_S, fill=(255, 120, 120))
    arr = np.asarray(img)
    frames.append(arr)
    for k, tk in STILL_AT.items():
        if phase == k and abs(t - tk) < fly.dt * FRAME_EVERY and k not in stills:
            stills[k] = arr.copy()


L = fly.run(frame_cb=frame_cb, frame_every=FRAME_EVERY)
fly.report(L)
path = os.path.join(OUT, f"03_flight_test{fly.SUF}.mp4")
with imageio.get_writer(path, fps=FPS, codec="libx264", quality=8, macro_block_size=None) as w:
    for f in frames:
        w.append_data(f)
print(f"wrote {path}  ({len(frames)} frames, {len(frames)/FPS:.0f} s)")

# contact sheet of key moments
keys = [k for k in STILL_AT if k in stills]
if keys:
    cols = 3
    rows = math.ceil(len(keys) / cols)
    sheet = Image.new("RGB", (W * cols // 2, H * rows // 2))
    for i, k in enumerate(keys):
        im = Image.fromarray(stills[k]).resize((W // 2, H // 2))
        sheet.paste(im, ((i % cols) * W // 2, (i // cols) * H // 2))
    sheet.save(os.path.join(OUT, f"03_video_frames{fly.SUF}.png"))
    print("wrote 03_video_frames.png")
