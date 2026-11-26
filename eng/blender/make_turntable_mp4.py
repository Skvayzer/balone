"""Assemble out/blender/turntable/f_*.png into v4_blender_turntable.mp4 (Blender's Homebrew
build ships without the FFMPEG writer). Run in the buoy env: imageio + imageio-ffmpeg."""
import glob
import os

import imageio.v2 as imageio

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
D = os.path.join(ROOT, "out", "blender")
frames = sorted(glob.glob(os.path.join(D, "turntable", "f_*.png")))
out = os.path.join(D, "v4_blender_turntable.mp4")
w = imageio.get_writer(out, fps=24, codec="libx264", quality=8, pixelformat="yuv420p")
for f in frames:
    w.append_data(imageio.imread(f)[..., :3])
w.close()
print(f"{len(frames)} frames -> {out} ({os.path.getsize(out)/1e6:.1f} MB)")
