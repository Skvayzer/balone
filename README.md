# Floaty

**A floating companion that guides the way.**

Floaty is a quiet helium guide robot: a soft 0.9 m envelope with an LED face and four small ducted
propellers that floats ahead of a walker at eye level and leads them through unfamiliar places:
hospitals, clinics, malls, care homes, homes and calm outdoor paths. Family or staff set the
destination and can follow the walk, so it supports people rather than replacing them.

It is our entry to the **Stanford Center on Longevity Design Challenge 2026–27**
(Human-Centered Robotics for Longevity, category *Mobility and Physical Safety*).
Team Futurist, MBZUAI.

![Floaty leading a walker along a corridor](outputs/blender/v5_usage_indoor.png)

> **New to the project, or an LLM agent?** Read [`CONTEXT.md`](CONTEXT.md) first.

## Current design (Mk5)

| | |
|---|---|
| Envelope | 253 L helium, 12 µm metallized PET, 902 mm wide |
| Mass / lift | 213 g dry, 228–240 g gross lift (0.90–0.95 g/L helium) |
| Propulsion | 3 tangential 90 mm props + 1 vertical 100 mm prop (x, y, z, yaw), ~3 gf each |
| Electronics | XIAO ESP32-S3 Sense, 1S 2000 mAh LiPo, IMU, ToF, speaker, 16×7 LED face |
| Simulated flight | 0.5 m/s, 90° turn in 5 s, holds position in a 0.4 m/s draft, docks to the ceiling |
| Component cost | ~US$250–440 per robot |

All masses come from CAD bodies with sourced part weights; flight figures are from a MuJoCo model.
Nothing here is measured on hardware yet.

## Repository layout

| Folder | Contents |
|---|---|
| [`cad/`](cad) | CadQuery models, one package per design iteration (`mk1` … `mk5`; `mk5` is current), each with `params`, `model`, `check`, `export` |
| [`analysis/`](analysis) | engineering calculations: buoyancy and control, propeller sizing (BEMT), printable props, envelope gores, wiring, drawings, hot-air study, report assembly |
| [`sim/`](sim) | MuJoCo flight model, controller and test scenario |
| [`render/`](render) | Blender pipeline: studio renders, usage scenes, flight-path figure |
| [`submission/`](submission) | challenge deliverables: slide deck, submission form, and the scripts that build them |
| [`docs/`](docs) | engineering reports, briefs, source documents, design history, full working conversation |
| [`outputs/`](outputs) | generated artefacts: renders, STL/STEP/GLB, drawings, check reports |

Key documents: [`CONTEXT.md`](CONTEXT.md) (project context and status),
[`docs/reports/00_engineering_report.md`](docs/reports/00_engineering_report.md) (full engineering report),
[`docs/reports/09_mk5_parts.md`](docs/reports/09_mk5_parts.md) (parts catalogue),
[`submission/Floaty_Phase1_deck.pptx`](submission/Floaty_Phase1_deck.pptx) (Phase I deck).

## Getting started

```bash
conda env create -f environment.yml && conda activate floaty   # Python 3.11, CadQuery, MuJoCo, …
brew install --cask blender                                    # Blender 5.2 LTS, for renders only

# run everything from the repository root
python -m cad.mk5.check      # mass, buoyancy and trim  -> outputs/checks/check_report_v5.txt
python -m cad.mk5.export     # STL, STEP, parts catalogue
python -m analysis.report    # reassemble the engineering report
```

The full set of commands (renders, simulation, deck, form) is in [`CONTEXT.md`](CONTEXT.md#5-how-to-run).

## Licence and third-party assets

Code and design files are © Team Futurist (MBZUAI), all rights reserved until a licence is chosen.
Lighting HDRIs in `render/assets/` are CC0 (Poly Haven). Third-party models used for reference or fun
renders are not redistributed; see [`CONTEXT.md`](CONTEXT.md#7-assets-and-licences).
