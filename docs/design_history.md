> **Historical notes** from Mk1–Mk4 (formerly the top-level README). File names and commands below refer to the
> old flat layout (`balone_v4.py` is now `cad/mk4/model.py`, and so on). For the current layout see the
> [README](../README.md) and [CONTEXT.md](../CONTEXT.md).

> **New here, or an LLM agent?** Start with [`CONTEXT.md`](CONTEXT.md): what Balone is now, the current Mk5 design, where every file lives, how to regenerate it all, and the full working conversation in `docs/conversation/`.

# Balone - 3D models

Parametric models of the indoor helium balloon robot, built with CadQuery and
rendered with a small software renderer in this repo. Every dimension is a named
parameter in a `*_params.py` file, so geometry, mass budget, buoyancy, trim and
renders all follow from editing numbers in one place.

| | **Mk1** | **Mk2** | **Mk3** | **Mk4 - build this one** |
|---|---|---|---|---|
| Driven by | the written spec | the reference image | the reference *model*, measured | flight physics |
| Envelope | 580 bell, 84.5 L | 668 hemisphere, 98 L | 904 head, 222 L | **780 two-lobe, 209 L** |
| Face | 33 LEDs | 4 glowing bars | 16 x 7 px, 512 mm | 16 x 7 px, 400 mm |
| Propulsion | 3 x 46 mm coreless | 3 x 46 mm ducted | 3 x 90 mm ducted | **3 x 80 mm props, guard rings** |
| Flying mass | 62.9 g | 73.8 g | 161.3 g | **173.9 g dry, sourced weights + 8 g reserve** |
| Width | 580 mm | 668 mm | 904 mm | **780 mm** |
| Righting lever | 140 mm | 181 mm | 157 mm | **245 mm** |
| Exports | STEP + STL | STEP + STL | STL only (reused meshes) | **STEP + STL + GLB** |

Mk1-Mk3 are kept as the iteration history. **Mk4 is the one to build.**

## What makes Mk4 flyable

Mk3 got the look right by reusing the reference model's shells - but those are
desk-toy parts: a printed torso, a piston-and-wheel flap linkage, solid
nacelles. Mk4 keeps the silhouette and throws the mass away, on three rules.

**1. If it can be the balloon, it is the balloon.** The "torso" is not a fairing
hanging under the envelope, it is a second lobe of the same heat-sealed
envelope - **69 L of the 170 L total**. That turns about 12 g of dead shell into
lift. The white cap, the blue head, the grey torso and the orange patches are
printed gores of one film, not separate shells, so the colours weigh nothing.

**2. Only five rigid assemblies exist**: the face panel, the waist ring that
carries the motor arms, the gondola tray, the three arms with their guards, and
the dock plate. Everything else is film, 1 mm carbon rod or air.

**3. Every mass is derived, not asserted.** `cad/mk4/check.py` prints the
derivation - each structural number is an area times an areal density, each
component number is an off-the-shelf part:

```
  Envelope film     30.73 g   1.60 m2 x 16.7 g/m2 x 1.15 seams
  Visor backing      5.13 g   777 cm2 of 2 mm Depron
  Visor film         5.44 g   777 cm2 of 50 um smoked PET
  Face LEDs          0.90 g   112 x WS2812B-2020 at 8 mg
  Face harness       4.40 g   34 AWG grid + connectors
  Fins (2)           3.73 g   25 um film over a 1 mm carbon spar
  ...
  Flying mass      143.71 g
```

The model's own body-by-body total agrees with that table to the gram, which is
the point of printing both.

## Why the propellers are quiet

Noise climbs roughly with the sixth power of blade-tip speed, and a balloon
needs almost no thrust: drag on a 728 mm envelope at 0.3 m/s is **0.71 gf**, so
each of the three props supplies about **0.25 gf**. An 80 mm prop can idle near
3000 rpm - **12.6 m/s tip speed** against 72 m/s for Mk1's 46 mm coreless motors
at 30 000 rpm, about 15 dB quieter at the same thrust. All three stop while the
robot listens, so fan noise never masks speech.

Tilting the three 20 degrees below horizontal, with bidirectional 1S ESCs, gives
forward, sideways, yaw **and** a gentle push up or down from three motors - no
separate lift fan, no ducts, just wire guard rings.

## Engineering pass (Mk4)

`eng/` holds the physics, propeller design, MuJoCo flight simulation, BOM,
drawings and build plan for Mk4 - see [`docs/reports/README.md`](docs/reports/README.md). Two
results changed the design: the first-drawn three-radial-thruster layout cannot
yaw (a fourth, vertical propeller was added and the ring props turned
tangential), and propeller noise is governed by tip speed first and blade shape
second, so the candidates in `outputs/props/` are sized at 90 mm / ~3 300 rpm and go
to a bench test before anything is chosen.

## Running it

```bash
mamba activate balone          # python 3.11 + cadquery 2.8 + numpy + pillow

python -m cad.mk4.model            # build check
python cad/mk4/check.py      # mass derivation / buoyancy / trim / propulsion / clearances
python cad/mk4/views.py      # six renders + the expression sheet
python cad/mk4/export.py     # STEP + STL + GLB, and the four printable parts
```

Mk1-Mk3 use the same four commands with `balone_model`/`balone_v2`/`balone_v3`.
Mk3 needs the reference STLs; set `BALONE_REF_DIR` if they are not in the default
scratch path.

## Shape provenance (Mk3 only)

Mk3 reuses the outer shells of the **Overwatch Snowball Desk Toy** by
BlackhartFilms (thingiverse.com/thing:3470540), CC BY-NC-SA; Snowball is
Blizzard Entertainment's character. Mk4 carries the silhouette but is built from
its own parametric geometry, so it has no such encumbrance.

Measured off those STLs, normalised to the head radius R: head = hemisphere
2R x R (exactly 2:1), cap = oval over the top 27 percent, torso = 0.86R,
three thrusters at 120 degrees tilted ~45 degrees, two flaps per side at
+/-90 degrees sweeping out and down.

## Files

| File | What it is |
|---|---|
| `cad/mk1/params.py`, `cad/mk1/model.py` | Mk1: one body per row of the spec's Geometry table |
| `cad/mk2/params.py`, `cad/mk2/model.py` | Mk2 |
| `cad/mk3/params.py`, `cad/mk3/model.py`, `cad/mk3/reference_meshes.py` | Mk3 and the reference-STL loader |
| `cad/mk4/params.py`, `cad/mk4/model.py` | **Mk4**: parameters, bodies, areal densities, part masses (engineering baseline) |
| `cad/mk5/params.py`, `cad/mk5/model.py`, `cad/mk5/check.py`, `cad/mk5/export.py` | **Mk5**: Mk4 rebuilt as an assembly of real parts (face module, printed thruster pods, fin pods, grille), Mk3-style silhouette: hemisphere head + shallow dish underneath (two film panels sealed at the equator, 894 mm wide, 626 mm tall, 246 L), faceted bay at the dish pole with three cup-shaped ducted pods on carbon arms plus the vertical pod, NACA airfoil props (`analysis/props_airfoil.py`), head radius 447 mm; parts catalogue and print STLs |
| `cad/renderer.py` | deferred-shading software renderer: z-buffer, two-sided shading, alpha pass, emissive bloom. No GPU, no Blender |
| `balone_*_check.py` | mass, buoyancy, centre of mass and buoyancy, righting lever, propulsion, clearances |
| `balone_*_export.py`, `balone_*_views.py` | exports and render sets |
| `render/` | Blender 5.2 pipeline for Mk4: fine STL export, headless scene, Cycles renders, turntable, GLB (see `render/README.md`) |

Output lands in `out/`: `renders/*.png`, `step/`, `stl/`, `*.glb`, the four
`check_report*.txt`, and `blender/` for the Blender renders, turntable, GLB and .blend.

## What the checks found along the way

- **The spec's balance note does not close.** Mk1 as written hangs 8.2 deg
  nose-down: the face out-moments the tail thruster. Every model now solves the
  trim ballast position instead of assuming it.
- **Buoyancy acts at the envelope's volume centroid, not the origin.** The
  righting lever is CB - CoM. Mk4 puts the battery on the gondola floor and
  hangs the gondola 34 mm aft, which is why its lever is 221 mm and it hangs
  dead level.
- **Helium purity sets the ballast, not the design.** Mk4 wants 6-14 g depending
  on the fill; trim it on the day against a scale.
- **Clearances pass**: prop discs stay 112 mm clear of the envelope, 8 mm inside
  their guard rings.
