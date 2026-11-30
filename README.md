<p align="center">
  <img src="docs/brand/balone_logo.png" alt="Balone logo" width="180">
</p>

<h1 align="center">Balone</h1>

<p align="center"><b>A soft floating guide that leads you through unfamiliar places, at your own pace.</b></p>

Balone is a round, friendly floating robot that goes ahead of a walker at eye level and leads them
through hospitals, clinics, malls, care homes and other unfamiliar places. The walker just says where they
want to go ("Balone, Radiology, room 109"), and Balone leads the way. Family or staff can also set a trip
and, if the walker agrees, follow it, so Balone supports people rather than replacing them.

It is our entry to the **Stanford Center on Longevity Design Challenge 2026–27**
(Human-Centered Robotics for Longevity, category *Mobility and Physical Safety*).

![Hanna's Walk: a storyboard for Balone](docs/brand/hannas_walk_cover.jpg)

## How it works

![Balone concept diagram: cross-section showing the top opening, the drone, the pressurised envelope and the steerable bottom vents](docs/brand/balone_concept_diagram.png)

Balone is a soft envelope with a small drone mounted **inside the top**, under an opening, and
**vents around the bottom**.

- **Airflow and lift.** The drone's propellers draw room air in through the top opening and push it into
  the envelope, keeping the inside at a **higher pressure** than the room. The pressure keeps the soft shell
  full and taut, and the air leaves through the bottom vents as a downward jet that holds Balone up.
- **4 motors.**
  - **3 drone motors** with propellers: move the air that keeps Balone up, and move and turn it.
  - **1 vent motor**: switches the direction of the vent flaps so the outflow is angled left or right,
    which steers Balone sideways.
- **Safe to be near.** All propellers sit inside the envelope, so nothing sharp is exposed. No helium is needed.
- **At the walker's pace.** Balone leads by going first and stays inside the walker's zone: at a turn it
  faces the way and waits, when they rest it waits at the edge, "Wait for me" makes it hold by a door, and
  "Back to the entrance" brings them back. Afterwards it returns to its charging dock.

The current concept has not yet been sized, simulated or built. The first step is a bench prototype to
measure envelope pressure, lift from the vents, sideways control from the vent motor, flight time and noise.
The diagram is also available as [PDF](docs/brand/balone_concept_diagram.pdf) and
[SVG](docs/brand/balone_concept_diagram.svg); the original whiteboard sketch is
[`docs/sources/balone_concept_sketch.jpeg`](docs/sources/balone_concept_sketch.jpeg).

## Storyboard

[`submission/storyboard/Balone_Hannas_Walk_storyboard.pdf`](submission/storyboard/Balone_Hannas_Walk_storyboard.pdf):
*Hanna's Walk*, ten slides. Hanna gets lost in a busy hospital, meets Balone, is led at her own pace, and
weeks later leads her friends to the café, takes her grandson for ice cream and visits her
great-grandchild. "Balone doesn't replace people. It brings them together."

## Team

Team Balone, MBZUAI:

- Konstantin Smirnov (lead)
- Malak Mansour
- Muhra Almahri
- Noora Al Hajeri
- Asma Alharthi

## Earlier design: Balone Mk5 (helium)

Most of this repository holds our earlier version, **Balone Mk5**: a sealed helium envelope
that floated without power and used four small external propellers only to steer. We carried it through
CAD, physics checks, a MuJoCo flight model and Blender renders. Its lift margin was very thin (228–240 g
of helium lift for 213 g of dry mass) and it would need helium refills; Balone replaces the helium with an
enclosed drone and a pressurised envelope. The Mk5 work stays here as reference, and its CAD, simulation
and render pipeline will be reused for Balone.

| Balone Mk5 (previous) | |
|---|---|
| Envelope | 253 L helium, 12 µm metallized PET, 902 mm wide |
| Mass / lift | 213 g dry, 228–240 g gross lift (0.90–0.95 g/L helium) |
| Propulsion | 3 tangential 90 mm props + 1 vertical 100 mm prop (x, y, z, yaw), ~3 gf each |
| Electronics | XIAO ESP32-S3 Sense, 1S 2000 mAh LiPo, IMU, ToF, speaker, 16×7 LED face |
| Simulated flight | 0.5 m/s, 90° turn in 5 s, holds position in a 0.4 m/s draft, docks to the ceiling |
| Component cost | ~US$250–440 per robot |

All Mk5 masses come from CAD bodies with sourced part weights; flight figures are from a MuJoCo model.
Nothing here is measured on hardware yet.

![Balone Mk5 leading a walker along a corridor](outputs/blender/v5_usage_indoor.png)

## Repository layout

| Folder | Contents |
|---|---|
| [`cad/`](cad) | CadQuery models, one package per design iteration (`mk1` … `mk5`, helium versions), each with `params`, `model`, `check`, `export` |
| [`analysis/`](analysis) | engineering calculations: buoyancy and control, propeller sizing (BEMT), printable props, envelope gores, wiring, drawings, hot-air study, report assembly |
| [`sim/`](sim) | MuJoCo flight model, controller and test scenario |
| [`render/`](render) | Blender pipeline: studio renders, usage scenes, flight-path figure |
| [`submission/`](submission) | challenge deliverables: Balone storyboard, Phase I slide deck, submission form, and the scripts that build them |
| [`docs/`](docs) | Balone logo and concept sketch, engineering reports, briefs, source documents, design history, full working conversation |
| [`outputs/`](outputs) | generated artefacts: renders, STL/STEP/GLB, drawings, check reports |

Key documents: [`CONTEXT.md`](CONTEXT.md) (project context and status),
[`docs/reports/00_engineering_report.md`](docs/reports/00_engineering_report.md) (Mk5 engineering report),
[`docs/reports/09_mk5_parts.md`](docs/reports/09_mk5_parts.md) (Mk5 parts catalogue),
[`submission/Balone_Phase1_deck.pptx`](submission/Balone_Phase1_deck.pptx) (Phase I deck, helium version).

> **New to the project, or an LLM agent?** Read [`CONTEXT.md`](CONTEXT.md) first.

## Getting started

```bash
conda env create -f environment.yml && conda activate balone   # Python 3.11, CadQuery, MuJoCo, …
brew install --cask blender                                    # Blender 5.2 LTS, for renders only

# run everything from the repository root
python -m cad.mk5.check      # mass, buoyancy and trim  -> outputs/checks/check_report_v5.txt
python -m cad.mk5.export     # STL, STEP, parts catalogue
python -m analysis.report    # reassemble the engineering report
```

The full set of commands (renders, simulation, deck, form) is in [`CONTEXT.md`](CONTEXT.md#5-how-to-run).

## Licence and third-party assets

Code and design files are © Team Balone (MBZUAI), all rights reserved until a licence is chosen.
Lighting HDRIs in `render/assets/` are CC0 (Poly Haven). Third-party models used for reference or fun
renders are not redistributed; see [`CONTEXT.md`](CONTEXT.md#7-assets-and-licences).
