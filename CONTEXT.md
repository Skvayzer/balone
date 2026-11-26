# Floaty: project context for people and LLM agents

Read this file first. It explains what the project is, where it stands, why the design looks the way it
does, where every file lives, how to regenerate everything, and how the owner likes work done.
The full working session that produced this repo is in `context/conversation/` (see the end).

Status as of 2026-11-26. Team Futurist (MBZUAI): Konstantin Smirnov (lead), Malak Mansour.

---

## 1. What Floaty is

**Floaty: a floating companion that guides the way.** The project was called "Buoy" (and "Buoy Home") until
2026-11-26; older files, the conversation log and the original sources still use that name. The Python modules
(`buoy_v5.py` etc.), the conda env `buoy` and the `BUOY_*` environment variables keep the old prefix on purpose
so nothing breaks.

Floaty is a floating guide robot entered in the **Stanford Center on Longevity Design Challenge 2026–27,
"Human-Centered Robotics for Longevity"**, category **Mobility and Physical Safety** ("helping someone
navigate an unfamiliar environment independently").

- **Form**: a soft, sealed helium film envelope about 0.9 m across (Snowball-like look: hemisphere head,
  dark visor with a 16x7 LED pixel face, two ear flaps), with a small hexagonal bay underneath holding the
  battery, electronics and four small guarded, ducted propellers.
- **Behaviour**: someone (family, carer, staff, friend) chooses a destination; Floaty floats 1–2 m ahead of the
  walker at eye level, turns at junctions, slows or waits, gives short spoken prompts. "Its position is the
  instruction: follow Floaty." Nothing in the walker's hands, no screen, no route to remember.
- **Lift**: helium carries the robot with motors off; propellers only steer (a few gram-force). Quiet, soft,
  hours of float. Parks in a ceiling dock to recharge.
- **Where**: hospitals, clinics, malls, care homes, homes, and calm-weather walks outside.
  **Do not frame it as indoor-only** (owner's explicit instruction), though buildings are the main setting.
- **Who**: people of any age who avoid unfamiliar routes: older adults with a fading sense of direction,
  people recovering from surgery or illness, visitors to large buildings, children learning a route.
  **Do not frame it as only for older people** (owner's explicit instruction).
- **Human connection**: it accompanies people and keeps family/staff involved (they set the trip and can
  follow it, opt-in); it never replaces a caregiver. Also playful uses: mystery walk to a surprise dinner,
  treasure hunt with grandchildren.

The concept evolved: it started as an indoor companion balloon (original spec), then an outdoor
phone-steered balloon walking guide ("Floaty - Design proposal.pptx"), and settled on the floating guide above.

## 2. Where things stand

| Deliverable | State | File |
|---|---|---|
| Phase I slide deck (problem framing, 6 slides) | done, owner-approved layout | `context/submission/Floaty_Phase1_deck.pptx` (built by `eng/slides/make_deck.py`) |
| Submission form answers (13 fields, within char limits) | drafted | `context/submission/Floaty_Submission_Form_2026-2027.odt` (built by `eng/form/fill_form.py`) |
| Storyboard (form requires 6–10 slides: moment of need, 2–3 frames of use, human connection, before/after) | **not done** | — |
| Form fields only the team can answer: roles, "how did you hear", funding, other competitions | **open** | — |
| Mk5 CAD, renders, STL/STEP, parts catalogue, physics check, MuJoCo flight test + video | done | see section 4 |
| Hardware prototype, bench tests (noise, lift on real film, leakage, dock capture) | not started | `eng/out/06_build_and_test_plan.md` |

Real entry is submitted at longevity.awardsplatform.com (the .odt is a sample form; paste answers there).
Judging: Impact 40 %, Feasibility 30 %, Originality 20 %, Affordability 10 %, theme alignment as multiplier.

## 3. Current design (Mk5) in numbers

All masses come from CAD bodies with sourced part weights (owner rule: **no weight assumptions**).

| Quantity | Value |
|---|---|
| Envelope | hemisphere head R = 451 mm + shallow dish (H_CAP 0.40 R), two panels sealed at the equator; 902 mm wide, ~630 mm tall, 253 L, 2.02 m² |
| Film | heat-seal-coated 12 µm metallized PET, ~19 g/m² (PET/PE laminate at 36 g/m² does not float) |
| Dry mass | 213.4 g (174 CAD bodies) |
| Gross lift | 228–240 g at 0.90–0.95 g/L helium; net dry +14 to +27 g; trim ballast sets +3 g so it drifts up to the dock |
| Trim | hangs within 0.3° of level; righting lever 188 mm (CAD check), 154 mm in the sim (gas mass included) |
| Propulsion "L5" | three 90 mm props on bay faces at 0/120/240°, axes tangential & horizontal (x, y, yaw); one 100 mm prop in the bay's central bore blowing **down** (so its efficient direction pushes the robot **up**; holding/descending use the derated 65 % reverse) |
| Motors / ESC | BetaFPV 1102 (2.8 g), 1S bidirectional ESCs; printed NACA-airfoil props, ~3 gf at 2800–3500 rpm, tip 15–17 m/s |
| Electronics | XIAO ESP32-S3 Sense, 1S 2000 mAh LiPo (40 g), MAX98357A + 30 mm speaker, TP4056, ICM-42688 IMU, VL53L1X ToF |
| Simulated flight (MuJoCo) | descend 1.2 m in ~10 s at ≤0.2 m/s; forward 2 m ~14 s; sideways 1 m ~11 s; yaw 90° ~5 s; gust 0.4 m/s held to ~31 cm (gate 30 cm, marginal); tilt ≤3°; docks within 1 cm |
| Cost | components ~US$250–440; kit with dock ~US$350–650 small batch; proposed prices US$899 household / US$1,099 institutional |

Key decisions and why (details in `eng/out/`):
- **Helium, not hot air**: at this size hot air gives ~0.2 g/L and needs 200–300 W continuous heating for ~50 g
  lift; a hot-air + propeller hybrid is worse than propellers alone (`eng/out/08_hot_air_comparison.md`).
- **4 actuators**: 3 fixed props cannot yaw; L5 gives x, y, z, yaw. Descent needs active downward thrust.
- **Floating not wheeled**: off the floor (no trip hazard, no stairs/thresholds problem), eye level.
- **Mk3 look, own parts**: Mk3 scaled the Overwatch Snowball desk-toy meshes (CC BY-NC-SA, non-commercial);
  Mk5 rebuilds the look from our own CadQuery parts.

Open engineering risks: small lift margin, drift in drafts/wind, indoor localisation and person-following,
measured noise (target < 35 dB(A) at 1 m), quiet motor reversal, helium retention, dock capture, film seams.

## 4. Repository map

```
buoy_*.py              CadQuery models. Mk1 buoy_params/buoy_model (literal spec), Mk2 buoy_v2*, Mk3 buoy_v3* + buoy_ref
                       (reference meshes), Mk4 buoy_v4* (engineering baseline), Mk5 buoy_v5* (current: parts assembly)
buoy_v5_check.py       mass / buoyancy / trim check (--size re-solves the head radius) -> out/check_report_v5.txt
buoy_v5_export.py      print STLs (out/stl/v5/), full STL, STEP, parts catalogue (eng/out/09_mk5_parts.md)
buoy_render.py         old software renderer (Mk1–Mk4 out/renders/)
eng/                   engineering: phys.py, bemt.py, props.py, props_v2.py (airfoil props), size.py, hot_air.py,
                       gores.py, drawings.py, wiring.py, report.py, review_checks.py
eng/out/               reports: 00_engineering_report.md (assembled, start here for engineering), 01 physics & control,
                       02 propellers, 03 flight logs/videos/plots, 04 BOM, 05 gores/LED/wiring, 06 build & test plan,
                       07 external (Codex) review, 08 hot-air analysis, 09 Mk5 parts
eng/sim/               MuJoCo: buoy_mk4.xml, make_mk5_xml.py -> buoy_mk5.xml/json, fly.py (controller + scenario),
                       record.py (video), dump_traj.py (trajectory npz)
eng/blender/           Blender 5.2 pipeline: export_fine.py (CAD -> STLs), build_scene.py (studio renders),
                       usage_scene.py (corridor / park scenes with a person), flight_path.py (trajectory picture),
                       make_turntable_mp4.py, assets/ (CC0 HDRIs)
eng/slides/            make_deck.py + template_title.pptx -> the Phase I deck
eng/form/              fill_form.py -> the filled submission form
eng/ref/               briefs: original spec, research brief (RESEARCH_BRIEF.md), Codex briefs, Mk5 plan, reference images
out/                   renders (out/renders, out/blender), STL (out/stl, out/stl/v5), STEP (out/step), GLB, check reports
context/               this context: sources/ (original spec, earlier proposal, hot-air proposal PDF, reference images),
                       submission/ (deck, forms), conversation/ (full session export), export_conversation.py
```

Most useful single files: `CONTEXT.md` (this), `eng/out/00_engineering_report.md`, `eng/ref/RESEARCH_BRIEF.md`,
`eng/out/09_mk5_parts.md`, `out/check_report_v5.txt`, `context/conversation/user_requests.md`.

## 5. How to run

Environment: conda env `buoy` (Python 3.11): cadquery 2.8, numpy, scipy, matplotlib, mujoco 3.14, ezdxf,
imageio + imageio-ffmpeg, python-pptx, pymupdf. Blender 5.2 LTS (`brew install --cask blender`), run headless.
Set `MPLCONFIGDIR=/tmp/buoy-mpl` to avoid matplotlib cache errors.

```bash
mamba run -n buoy python buoy_v5.py                 # build Mk5, print parts table
mamba run -n buoy python buoy_v5_check.py           # mass/buoyancy/trim -> out/check_report_v5.txt
mamba run -n buoy python buoy_v5_export.py          # STLs, STEP, parts catalogue

# Blender meshes + renders (meshes are git-ignored; regenerate them first)
BUOY_MODEL=buoy_v5 BUOY_MESHES=meshes_v5 mamba run -n buoy python eng/blender/export_fine.py
BUOY_MODEL=buoy_v5 BUOY_MESHES=meshes_v5x BUOY_EXPLODE=1 mamba run -n buoy python eng/blender/export_fine.py
blender -b --python eng/blender/build_scene.py -- --meshes meshes_v5 --prefix v5_blender --views all --export --save
blender -b --python eng/blender/usage_scene.py -- --scenes indoor,outdoor            # clay figure (default)
blender -b --python eng/blender/usage_scene.py -- --scenes indoor --person avatar --suffix _fun   # needs avatar glbs, see 7

# MuJoCo (needs a coarser mesh set: MuJoCo rejects very large STLs)
BUOY_MODEL=buoy_v5 BUOY_MESHES=meshes_v5_sim BUOY_TOL=0.3 BUOY_ATOL=0.2 mamba run -n buoy python eng/blender/export_fine.py
mamba run -n buoy python eng/sim/make_mk5_xml.py
BUOY_SIM=mk5 mamba run -n buoy python eng/sim/record.py     # flight test + video -> eng/out/03_*_mk5.*
BUOY_SIM=mk5 mamba run -n buoy python eng/sim/dump_traj.py  # trajectory for flight_path.py
blender -b --python eng/blender/flight_path.py

mamba run -n buoy python eng/slides/make_deck.py    # -> eng/out/Floaty_Phase1_deck.pptx
python3 eng/form/fill_form.py                       # reads the blank form from ~/Downloads (copy in context/submission)
mamba run -n buoy python eng/report.py              # reassemble eng/out/00_engineering_report.md
```

## 6. Known pitfalls (learned the hard way)

- **LED face artefacts**: the face panel/lens are thin shells 0.5 mm off a 450 mm sphere. Coarse angular
  tessellation makes facets dip under the envelope and blue film pokes through. Export with angular tolerance
  ≤ 0.03 (default in export_fine.py). The MuJoCo meshes are coarse, so MuJoCo-rendered faces look wrong;
  use Blender for any picture that shows the face.
- MuJoCo has no buoyancy and no added mass: fly.py applies buoyancy at the centre of buoyancy each step and
  emulates added mass with a weight-cancelled `vmass` body. Overlapping fluid proxies double-count drag
  (use one ellipsoid for dome + dish).
- Blender 5.2 API: compositor via `scene.compositing_node_group`, Glare type is an input socket, the
  Homebrew build has no FFmpeg writer (render PNG frames, assemble with imageio), glTF armatures import in
  quaternion rotation mode.
- python-pptx: no slide-delete API (drop the relationship), table styles right-align by default (set alignment).
- `buoy_v5_params.py` sets `BUOY_R` before `buoy_v4_params` is imported; Mk4 stays at R = 390.

## 7. Assets and licences

- Snowball reference (`Overwatch Snowball Desk Toy`, CC BY-NC-SA) was used only for Mk3 and is not in the repo
  (attribution: `out/stl/ATTRIBUTION.txt`). Mk5 uses only our own geometry.
- HDRIs in `eng/blender/assets/` are Poly Haven CC0.
- The "funny human" in `out/blender/v5_usage_indoor_fun.png` is three.js example `readyplayer.me.glb` posed with
  the Mixamo `Xbot.glb` walk; both are downloaded from github.com/mrdoob/three.js/tree/dev/examples/models/gltf
  into `eng/blender/assets/` and not committed (licences not redistributable).
- `eng/slides/template_title.pptx` is the title-slide layout of the team's own CAT course proposal with its text blanked.

## 8. How the owner wants work done (feedback collected in the session)

- Keep old versions; make new versions alongside (Mk1–Mk5 all kept). Never overwrite renders the owner kept;
  save variants under a new name.
- Real component weights and real physics; state clearly when a number is estimated, simulated or measured.
- Follow the visual reference (Snowball) closely; Mk5 bottom = Mk3-style symmetric hexagonal container.
- Slides: research-meeting style (white, navy titles, orange rule, navy footer bar), less text, real images,
  no overlapping text. Edit .pptx locally with python-pptx on the CAT template; do not install new tools
  (e.g. LibreOffice) without asking. Don't cut images the owner placed.
- Person in renders: gender-neutral clay ball-and-stick figure, not downloaded humans (except the saved fun image).
- Indoor scene: the built hospital-style corridor (not downloaded "dungeon" scenes).
- Don't narrow the framing: not indoor-only, not old-people-only; include recovery, children, games, surprises.

## 9. The conversation

`context/conversation/` holds the full session between the owner and Claude Code that produced this repo
(Oct–Nov 2026, 81 user messages):
- `user_requests.md`: every request in order (the requirements trail; start here).
- `transcript.md`: user messages and Claude's replies, tool calls as one-liners.
- `session_stripped.jsonl.gz`: raw log with images removed and tool outputs truncated to 2 kB.
Re-export with `python3 context/export_conversation.py <session.jsonl>`.
