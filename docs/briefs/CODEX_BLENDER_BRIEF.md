# Brief for Codex: polish the Mk4 3D model in Blender

You are a senior hard-surface / product-viz artist with a Python toolchain. The design is frozen;
your job is presentation quality, not engineering changes.

## Context
- Project: "Balone", an indoor helium balloon companion robot (780 mm, 209 L two-lobe film
  envelope, 16x7 LED face behind a smoked visor, two film fins, waist ring with three tangential
  90 mm props + one vertical 100 mm prop under a small gondola, ceiling dock). Look reference:
  `docs/briefs/balone_reference.jpg` and `docs/briefs/preview.webp` (Snowball from Overwatch: soft, friendly,
  pearl-white shell with cyan glow).
- Source of truth is the CadQuery model `cad/mk4/model.py` + `cad/mk4/params.py` (run with
  `mamba run -n balone python <script>`; conda env `balone` has cadquery 2.8). Do NOT change any value
  in `cad/mk4/params.py` or any geometry in `cad/mk4/model.py`; do not touch Mk1-Mk3 files or `sim/`.
- Existing renders from our own software renderer: `outputs/renders/v4_*.png` (these are what we want
  to beat). Material palette: `MATS` in `cad/mk1/model.py` (colour, roughness, metal, alpha, emissive).
- Per-material coarse STLs already exist in `sim/meshes/*.stl` (tessellation tolerance 0.6 mm,
  made by `sim/export_meshes.py`). They are too coarse for close-ups.

## Blender
- Installed: `/Applications/Blender.app/Contents/MacOS/Blender` (5.2 LTS, bundled Python 3.13).
  Always run headless: `blender -b --python <script> -- <args>`. STL import is
  `bpy.ops.wm.stl_import`, glTF export `bpy.ops.export_scene.gltf`.
- Set `MPLCONFIGDIR=/private/tmp/balone-mpl` and `XDG_CACHE_HOME=/private/tmp/balone-cache` for the
  mamba runs (sandbox cache locks).

## Deliverables (all new files, nothing deleted)
1. `render/export_fine.py` - CadQuery script that re-exports Mk4 grouped by material like
   `sim/export_meshes.py` but fine (tolerance ~0.08 mm, angular ~0.15), one STL per material
   plus one per prop and one per face pixel state, into `render/meshes/`. Also export a
   docked variant if the dock bodies are in a separate group (`group == "dock"`). Keep mm units.
2. `render/build_scene.py` - headless Blender script that imports those STLs (scale to
   metres), welds vertices / recomputes normals, applies smooth shading with auto-smooth angle,
   adds a light Subdivision or Weighted Normal modifier only where it does not distort hard edges,
   builds Principled BSDF materials from the `MATS` palette (pearl shell with slight subsurface or
   clearcoat, smoked PET visor with real transmission/IOR 1.57, emissive cyan pixels with a soft
   bloom, metallic ring/motors, thin translucent film fins), an HDRI-like three-point studio
   lighting with a soft gradient world, and cameras matching the existing render set
   (front, side, three-quarter, underside, face close-up, docked, prop close-up).
3. Renders into `outputs/blender/`: `v4_blender_01_front.png` ... same order as `outputs/renders/v4_*`,
   1600x1200, Cycles with denoise if it finishes in a reasonable time on this Mac, otherwise
   EEVEE Next. Also a 6 s turntable `v4_blender_turntable.mp4` (720p is fine).
4. `outputs/blender/balone_mk4.glb` (whole robot, materials baked in) and `balone_mk4.blend`.
5. `render/README.md`: how to run, what each script does, render times, and a short list of
   purely cosmetic suggestions you did NOT apply because they would change geometry (we decide).

## Rules
- Geometry fidelity: the envelope profile, prop diameters/positions, ring, gondola, fins and dock
  must remain exactly the CAD shapes. Smoothing must not visibly shrink or inflate the balloon.
- The face must read as a cute LED matrix (visible pixel grid, soft glow through the visor), using
  the "happy" expression that `build_v4(expression="happy")` produces.
- Attribution: nothing from the Overwatch Snowball STL is used in Mk4; do not import it.
- Run everything end to end yourself; if Cycles is too slow, fall back and say so in the README.
- Finish with a one-paragraph summary of what you did and the exact commands to reproduce.
