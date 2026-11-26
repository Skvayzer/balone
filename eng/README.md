# Buoy Home Mk4 - engineering pass

Everything here is generated from the Mk4 parametric model (`../buoy_v4*.py`)
and from first principles; re-run the scripts after any parameter change.

```bash
mamba activate buoy
python eng/phys.py        # 01 physics envelope + thruster-layout controllability
python eng/bemt.py        # 02a propeller sizing sweep (BEMT)
python eng/props.py       # 02b printable propeller candidates -> eng/props/*.stl
python eng/sim/fly.py     # 03 MuJoCo flight test -> 03_flight.png
python eng/gores.py       # 05a envelope gore pattern -> drawings/mk4_gore.dxf/pdf
python eng/drawings.py    # 05b general arrangement + parts -> drawings/mk4_GA.pdf, mk4_parts.pdf
python eng/wiring.py      # 05c wiring schematic + power budget
```

| phase | document | one-line result |
|---|---|---|
| 1 | [`out/01_physics_and_control.md`](out/01_physics_and_control.md) | 209 L lifts 188 g at 0.90 and 198 g at 0.95 g/L vs 174 g dry; effective inertia 170-250 g; **three fixed props cannot yaw - a fourth actuator is required**; layout L5 chosen (3 tangential ring props + 1 vertical) |
| 2a | [`out/02a_propeller_design.md`](out/02a_propeller_design.md), `out/bemt_sweep.png` | 90 mm 3-blade cambered plate: 3 gf at ~3 300 rpm, 15 m/s tip, 75 mW; tip speed is the first-order noise lever (Mk1 was 72 m/s) |
| 2b | [`out/02b_props.md`](out/02b_props.md), `props/*.stl` | five printable candidates: baseline, owl-serrated, **toroidal**, 2-blade, 100 mm vertical |
| 2c | [`out/02c_bench_test.md`](out/02c_bench_test.md), `bench/bench_analyze.py` | the experiment that decides: thrust on a kitchen scale, dBA at 1 m, spectrum with BPF marked; target <= 35 dBA with four running |
| 3 | [`out/03_flight_log.md`](out/03_flight_log.md), `out/03_flight.png`, `sim/` | MuJoCo: climb 1 m in 3.6 s, 2 m forward in 9.2 s, 90 deg yaw in 3.6 s, 50 cm drift in a 0.4 m/s gust, hull within 9 deg of level, docks by drifting up on +3 g |
| 3b | [`out/03b_simulators.md`](out/03b_simulators.md) | why MuJoCo (added mass, drag, contacts, runs here) over Isaac Sim / mjlab / Gazebo-PX4 / JSBSim, and when each becomes worth it |
| 4 | [`out/04_bom.md`](out/04_bom.md), mass table in `out/check_report_v4.txt` | Chinese-sourced BOM; every mass tagged datasheet / listing / computed / estimate (8.4 g still estimated): ~$110-150 flight hardware, ~$70-100 structure and tools |
| 5a | [`out/05a_gores.md`](out/05a_gores.md), `drawings/mk4_gore.*` | 12 gores, 2.5 m2 of heat-seal-coated 12 um metallized PET, 15 m of unique impulse seal |
| 5b | `drawings/mk4_GA.*`, `drawings/mk4_parts.*`, [`out/05b_led_harness.md`](out/05b_led_harness.md) | dimensioned three-view and part drawings; the 6 g LED harness instead of a 40 g strip |
| 5c | [`out/05c_wiring.md`](out/05c_wiring.md), `drawings/mk4_wiring.*` | single battery rail, no converters; 1 A TP4056 in the dock path; 1.6 A peak, 0.35 A typical |
| 6 | [`out/06_build_and_test_plan.md`](out/06_build_and_test_plan.md) | 22 steps with pass criteria, firmware task table, and the list of numbers that are estimates until measured |

## The answers to the questions you asked

**Can it fly up, down, sideways - anywhere?** Yes, with four motors; not with
three. The analysis in Phase 1 shows any three fixed propellers span only three
of the four degrees of freedom (x, y, z, yaw); the radial layout drawn earlier
had *no* yaw authority at all. The chosen layout - three horizontal props mounted
tangentially on the waist ring at 120 degrees plus one vertical prop under the
gondola, all bidirectional - has the best-conditioned allocation of the six
tried, and the MuJoCo flight test reaches every commanded position and heading
with 3-5 gf props.

**Noiseless propellers.** Not possible; quiet ones are. Noise scales with roughly
the fifth-to-sixth power of blade-tip speed, and this robot needs 0.25-0.9 gf per
prop, so the single biggest lever is a large, slow, wide-chord prop (90 mm at
~3 300 rpm: 15 m/s tip against 72 m/s for the Mk1 coreless motors, ~15 dB).
Blade *shape* is second order and has to be measured, not computed: the toroidal
(closed-loop) blade attacks the tip vortex and the blade-passing tone, owl-wing
serrations attack broadband hiss, two wide blades push the tone to 80 Hz where
A-weighting removes 23 dB. All five are in `props/` for the bench. The other
half of the noise is the motor drive: a 1S whoop motor at 20 % throttle on a
square-wave ESC whines; sine-startup firmware or a FOC driver fixes that, and
the props stop entirely while the robot listens.

**Physics.** 209 L lifts 188-198 g depending on helium purity; the robot is 174 g dry with every part weight sourced or tagged as an estimate; ballast trims
the rest. Drag at 0.5 m/s is 2 gf. Added mass makes it 1.2-1.7x heavier to
accelerate than it is to lift. The centre of buoyancy sits 230 mm above the
centre of mass, which is why it hangs level with no attitude loop. Room
temperature changes lift by ~2 g per 4 K if the envelope is taut, so the
vertical prop is sized to 6 gf and the controller's z-integrator doubles as a
helium gauge.

**Simulator.** MuJoCo, because its ellipsoid fluid model supplies added mass and
drag and it runs headless on this machine; the model and controller in `sim/`
are the ones to port to the ESP32. mjlab/MuJoCo-Warp is the step up when a
learned controller under sensor noise is wanted; Isaac Sim lacks the fluid
physics that matters here; JSBSim is worth a look only for envelope
thermodynamics.

## What is not yet known

Helium purity and loss rate, the real noise of each prop, the measured added
mass, motor current at 3 gf, and every part's actual mass. The build plan puts a
measurement step and a parameter slot against each.

## External review (Codex, gpt-6-astra, 6 Oct 2026) and what changed

Full findings: [`out/07_codex_review.md`](out/07_codex_review.md). Accepted and applied:
- `out/09_mk5_parts.md` — Mk5 parts catalogue (part, qty, mass, material, process, fit notes); `../out/check_report_v5.txt` — Mk5 mass, buoyancy, trim; `out/03_flight_log_mk5.md` — Mk5 MuJoCo flight test; all three also appear as sections 14-15 of `out/00_engineering_report.md`
- `out/08_hot_air_comparison.md` — feasibility of the 2026-10-11 hot-air proposal and comparison with Mk4 (generated by `hot_air.py`)
props re-rooted to the hub and guards moved out of the blade plane (W1); film mass
re-tagged [E] until a coated-MPET coupon is weighed (W2); non-overlapping pin table with a
PCA9632 for the servos (W3); 500 mA charging from a 1 A dock with a low-power dock state,
protected cell, fuse (W4); dock magnet reduced to a <= 2 gf centering aid so the 6 gf vertical
prop can release (W5); MuJoCo applies no added mass, so the sim now carries the gas mass and a
weight-compensated 126 g virtual mass, with buoyancy as the true rho*V*g (W6/W7); thermal
regimes, response-time, yaw-torque and dB arithmetic corrected (W8/W10/W11); gore caps and
seam length fixed (W9); vertical prop moved behind the gondola, clear of the tray (R4);
conventional 90 mm 3-blade is the flight default, toroidal stays a bench candidate (R1); an
explicit 8 g [E] reserve added, and the envelope re-sized to 780 mm for it (R7).
Left open, by design: motor/ESC quiet-reversal qualification (R2), suspension load path (R5),
helium retention measurement (R6), face optics coupon (C1), test order (C2) - each is now a
gate in the build plan.
