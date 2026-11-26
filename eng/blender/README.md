# Mk4 in Blender

Presentation-quality renders of the frozen Mk4 design. The CAD (`buoy_v4.py`, `buoy_v4_params.py`)
stays the single source of truth; nothing here changes geometry, masses or physics.

## Pipeline

1. `export_fine.py` (conda env `buoy`): builds Mk4 with the "happy" face plus the ceiling dock and
   a ceiling slab, tessellates at 0.08 mm / 0.15 rad, writes one STL per material into
   `meshes/` (envelope, visor and each propeller on their own so they get their own treatment),
   and `meshes/manifest.json` (palette from `MATS`, object list, thruster origins and axes).

       MPLCONFIGDIR=/private/tmp/buoy-mpl mamba run -n buoy python eng/blender/export_fine.py

2. `build_scene.py` (Blender 5.2 LTS, headless): imports the STLs in metres, welds and
   re-normals each mesh, smooth-shades by angle (the envelope gets weighted normals), builds
   Principled BSDF materials, a gradient studio world with three or four area lights, the same
   camera set as `out/renders/v4_*.png`, a compositor bloom on the LED pixels, and renders with
   Cycles on the Apple GPU (Metal, OpenImageDenoise). Turntable uses EEVEE.

       blender -b --python eng/blender/build_scene.py -- --views all --samples 192 \
           --size 1600x1200 --turntable --export --save

   Options: `--views front,side,threequarter,underside,face,docked,prop_closeup|all|none`,
   `--engine CYCLES|EEVEE`, `--samples N`, `--size WxH`, `--turntable`, `--export`, `--save`.
   Blender is `/Applications/Blender.app/Contents/MacOS/Blender` (`brew install --cask blender`).

## Outputs (`out/blender/`)

| file | what |
|---|---|
| `v4_blender_01_front.png` … `06_docked.png`, `08_prop_closeup.png` | 1600x1200 Cycles stills, same cameras as the in-house renders |
| `v4_blender_turntable.mp4` | 6 s, 24 fps, 720p EEVEE turntable with the props spinning (frames in `turntable/`, assembled by `make_turntable_mp4.py` because the Homebrew Blender build has no FFMPEG writer) |
| `buoy_home_mk4.glb` | whole robot with materials, Y-up, metres (viewers, web, AR) |
| `buoy_home_mk4.blend` | the scene, for manual work in the Blender UI |

## Material notes

- Envelope and gores: metallized PET look. Base colour from the palette, metallic 0.10, coat 0.45,
  a little sheen. Metallic above ~0.25 washes the blue out under studio lights.
- Visor: full transmission, IOR 1.5, light grey-blue tint, so the LED matrix reads through it.
- LED pixels: lit pixels emissive cyan (strength 9) plus compositor bloom (threshold 1.5);
  off pixels near-black with low specular so the grid is visible but quiet.
- Colour management: Khronos PBR Neutral, which keeps hue and saturation (AgX desaturated the film
  and clipped the cyan pixels to white).

## Cosmetic ideas not applied (they would change geometry, owner's call)

- A soft fillet where the visor bezel meets the envelope; the CAD bezel is a sharp conformal band.
- A rounded cap on the gondola bottom corners and a shallow recess for the dock plate.
- Decorative seam lines on the gores (print-only, zero mass, but they belong in `gores.py`).
- Slightly larger prop guards so the rings read from a distance; mass impact ~0.3 g each.

## Mk5 (parts assembly)

Same pipeline with the model module switched:

    MPLCONFIGDIR=/private/tmp/buoy-mpl BUOY_MODEL=buoy_v5 BUOY_MESHES=meshes_v5 \
        mamba run -n buoy python eng/blender/export_fine.py
    MPLCONFIGDIR=/private/tmp/buoy-mpl BUOY_MODEL=buoy_v5 BUOY_MESHES=meshes_v5x BUOY_EXPLODE=1 \
        mamba run -n buoy python eng/blender/export_fine.py          # exploded assembly
    blender -b --python eng/blender/build_scene.py -- --meshes meshes_v5 --prefix v5_blender \
        --views all --samples 192 --size 1600x1200 --export --save
    blender -b --python eng/blender/build_scene.py -- --meshes meshes_v5x --prefix v5_blender --views exploded

Outputs: `out/blender/v5_blender_*.png` (incl. `09_exploded`), `v5_buoy_home.glb`, `v5_buoy_home.blend`.
A parts-kit layout exists (`BUOY_KIT=1` on the exporter, view `parts_kit`) but is not rendered by default:
the print STLs in `out/stl/v5/` are the reference for each part.
Printed-part STLs, the STEP assembly and the parts catalogue come from `buoy_v5_export.py`
(`out/stl/v5/`, `out/step/buoy_home_mk5_assembly.step`, `eng/out/09_mk5_parts.md`); the mass,
buoyancy and trim check is `buoy_v5_check.py` (`out/check_report_v5.txt`, `--size` re-sizes R).
