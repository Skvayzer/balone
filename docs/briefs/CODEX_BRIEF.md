# Review brief for Codex

You are reviewing an indoor helium balloon robot ("Balone") as a senior aerospace /
mechatronics engineer. Be adversarial and specific; prefer numbers and citations to opinions.

## What is here
- `docs/briefs/00_original_spec.md` - the original written proposal (Mk1 followed it literally).
- `docs/briefs/balone_reference.jpg`, `preview.webp` - the look the owner wants (a Snowball-like robot).
- `cad/mk4/params.py`, `cad/mk4/model.py`, `cad/mk4/check.py` - the current design (Mk4): a two-lobe
  heat-sealed film envelope (head hemisphere + torso lobe, 196 L), 16x7 pixel face behind a smoked
  visor, two film fins, a waist ring carrying three tangential 90 mm props + one vertical 100 mm
  prop under the gondola, all bidirectional. CadQuery, parametric. Run with
  `mamba run -n balone python <script>` (env already exists; mujoco, numpy, scipy, matplotlib, ezdxf,
  cadquery 2.8 installed).
- `docs/reports/00_engineering_report.md` - the assembled report: mass table with provenance tags,
  buoyancy, trim, propulsion, controllability, BOM, gores, wiring, build plan.
- `analysis/phys.py` - lift/thermal/permeation, drag/added mass/response, thruster-layout
  controllability (allocation matrices), requirements.
- `analysis/bemt.py` - blade-element momentum sizing of the propellers; `analysis/props.py` - printable
  prop generators (baseline cambered plate, owl-serrated, toroidal, 2-blade, 100 mm vertical).
- `sim/mk4.xml`, `sim/fly.py`, `sim/record.py` - MuJoCo model (ellipsoid fluid
  model for added mass/drag, buoyancy applied at the CB, 4 site actuators), PID + pseudo-inverse
  allocation controller, scenario (climb, descend, translate, yaw, gust, dock drift), video.
- `docs/reports/04_bom.md` - Chinese-sourced parts with weights and prices.
- `docs/reports/06_build_and_test_plan.md` - build sequence and test gates.
- Mk1-Mk3 (`cad/mk1/model.py`, `cad/mk2/model.py`, `cad/mk3/model.py`) are earlier iterations, keep them untouched.

## What to review (in priority order)
1. **Propellers / quietness.** The owner's main concern. Critique the BEMT model (low-Re polars,
   tip loss, static thrust), the choice of 90 mm / 3 blades / cambered plate / 0.42 D pitch, and the
   noise reasoning (tip speed ^5-6, A-weighting at BPF). Evaluate toroidal propellers at THIS scale
   (Re ~ 6-20 k, 3-6 gf): what does the literature actually support (MIT LL Sebastian & Strem 2022,
   Sharrow; any small-scale data), what are the printing/balance/efficiency risks, and is the
   `analysis/props.py` toroidal geometry sensible (loop geometry, pitch distribution, element
   separation)? Propose a better propeller if you can justify it, including motor/ESC pairing at
   1S and the low-throttle drive-noise problem.
2. **Physics.** Lift and film mass (coated heat-sealable MPET 19 g/m2 vs PET/PE laminate),
   helium purity and permeation, thermal/superheat behaviour, added mass (MuJoCo gives ~20 g where
   potential flow says ~100 g for the head sphere - which is right for this shape?), drag coefficient
   of the two-lobe body, pendulum stability, the reverse-thrust derating assumption (65 %).
3. **Control.** Is layout L5 (3 tangential ring props + 1 vertical, bidirectional) the right call vs
   the alternatives in `analysis/phys.py`? Check the allocation math, saturation handling, the PID/FF
   design in `fly.py`, sensor plan (ICM-42688 + VL53L1X + server camera), loop rates, and what is
   missing for a real flight (ESC reversal dead time, motor lag, latency, estimation).
4. **Design / buildability / fidelity to the reference.** Envelope construction (12 gores,
   impulse-sealed coated MPET, caps, valve), waist ring attachment to a film envelope, gondola,
   fins + servos, the pixel-face harness, dock. Does it still look like the reference? What would
   you change?
5. **BOM realism.** Part choices, weights, prices, availability from Chinese sources; anything
   missing (connectors, antenna, fuses, balance leads, LED level shifting, etc.).
6. **Plausibility overall.** Will this fly for 2 h, hold position in a draft, dock itself, and be
   quiet enough to talk to? Where is the plan most likely to fail first?

## Output
1. Write `docs/reports/07_codex_review.md`: findings ordered by severity, each with evidence (equation,
   number, or citation), the file/line it concerns, and the fix. Separate "wrong" from "risky" from
   "could be better". End with your recommended propeller + drive, and a revised mass/lift budget
   if you change anything that affects it.
2. Apply fixes that are clearly correct directly in the code/params (keep the parametric structure
   and the provenance tags; do not touch Mk1-Mk3). Re-run `cad/mk4/check.py` and `analysis/phys.py`
   after your edits and make sure they pass. Do NOT run the renderers or `record.py` (slow); list
   which scripts should be re-run.
3. Where you disagree with a design decision but cannot prove it, say so and leave the code alone.
