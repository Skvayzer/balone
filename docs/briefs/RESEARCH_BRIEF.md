# Floaty: research brief for a plausible indoor floating companion robot

Status as of 2026-10-20. Repo: ~/robotics/buoy (CadQuery models, MuJoCo sim, Blender renders, reports).

## 1. The task

Design an indoor companion robot that floats in a living room, looks like a soft, friendly
"Snowball" style character (hemispherical head, dark visor with a glowing pixel face, two small
ear flaps, a compact mechanical bay underneath), talks and listens, shows expressions on an LED
matrix, is near-silent in flight, parks on a ceiling dock to recharge, and can move anywhere in
the room under its own control: up, down, forward, sideways and yaw. Target size about
0.8-0.9 m across. Everything must be buildable from parts you can buy (Chinese sourcing) plus
3D printing, and every claim must be backed by real component masses and physics, not guesses.

Hard requirements that drive the design:
- Lift. The robot must float or nearly float with no motors running (silent at rest, hours of
  endurance, safe if power fails).
- Quietness. Propellers only for control, low thrust (a few grams-force each), low tip speed.
- Controllability in 4 DOF (x, y, z, yaw) with a righting moment so it hangs level.
- Mass closure. Dry mass must be below the available lift with margin on poor helium.
- Indoor safety: soft envelope, low kinetic energy, no hot or sharp parts.

## 2. What we have now

### 2.1 Current design: Mk5 (helium envelope + four small propellers)
- Envelope: hemisphere head of radius 451 mm plus a shallow spherical dish underneath, two film
  panels heat-sealed at the equator. 902 mm wide, about 630 mm tall, 253 L. Film: heat-seal
  coated 12 um metallized PET, about 19 g/m2 (2.02 m2, about 42 g with seams). Printed colour
  gores add no mass.
- Face: 16x7 WS2812B-2020 LED matrix on a matte panel under a thermoformed smoked PET lens
  with a printed TPU frame; camera in the chin notch. About 19 g including harness.
- Bay: symmetric hexagonal container (190/166 mm across flats, 60 mm tall, Depron + film),
  hung 26 mm under the dish pole on three printed clasp ribs, 112 mm central bore. Holds the
  1S 2000 mAh LiPo (40 g), XIAO ESP32-S3 Sense, MAX98357A amp + 30 mm speaker, TP4056 charger,
  ICM-42688 IMU, VL53L1X ToF, wiring, trim ballast.
- Propulsion: layout "L5". Three 90 mm props on the bay faces at 120 deg, axes tangential and
  horizontal (give x, y and yaw), plus one 100 mm prop in the central bore blowing down (gives
  z). BetaFPV 1102 motors (2.8 g), 1S bidirectional ESCs, printed cup-shaped ducts (0.4 mm
  wall, 1.5 mm tip gap), printed NACA-airfoil props with swept tips. About 3 gf per prop at
  3300-3500 rpm, tip speed 15-17 m/s. All four are bidirectional; reverse derated to 65 %.
- Two film ear flaps on 1.7 g servos (expression only).
- Ceiling dock: foam disc with copper pads on the head top, ring magnet and pogo pins in a
  150 mm ceiling dish, charging at 1 A.

Mass and buoyancy (every gram comes from a CAD body with a sourced mass):
- Dry mass 213 g. Gross lift 228-240 g on 0.90-0.95 g/L helium. Net dry +14 to +27 g.
  Trim ballast about 14-23 g sets +3 g of net lift so the unpowered robot drifts up to the dock.
- Flying mass about 300 g including the enclosed gas; added mass about 150 g.
- Centre of buoyancy 154-188 mm above the centre of mass (depending on gas accounting);
  hangs within 0.3 deg of level after trim.
- Printed parts total about 31 g; the envelope was enlarged from 390 to 451 mm head radius to
  carry them.

Control and simulation (MuJoCo 3.14, model generated from the CAD):
- PID per axis with buoyancy feed-forward, pseudo-inverse allocation to the four thrusters,
  reference ramping (0.30 m/s horizontal, 0.20 m/s vertical), conditional integration.
- Results: climb 1 m to within 7 cm; descend 1.2 m settles in about 10 s at up to 0.20 m/s;
  forward 2 m in about 14 s; sideways 1 m in about 11 s; yaw 90 deg in about 5 s; 0.4 m/s gust
  held to about 30 cm error; hull tilt never above 3 deg; motors-off drift lands on the dock
  axis within 1 cm. Drag-limited speeds about 0.5-0.7 m/s, response times 3-4 s.
- Not modelled: added-mass tensor (only an isotropic estimate), motor and ESC dynamics,
  reversal dead time, dock contact, film flutter, real room air currents beyond a step gust.

Open engineering gates (bench work, not yet done):
- Propeller noise measurement (baseline, serrated, toroidal, 2-blade candidates exist as STLs).
- Motor/ESC quiet reversal at about 5 % duty (BLHeli_S 3D mode vs sinusoidal driver).
- Film coupon: seal strength, helium permeation, mass per m2 as delivered.
- Gust hold is marginal (30 cm against a 30 cm gate).
- Descent margin with the down-blowing bore prop is small: 4.5 gf reverse minus 3 gf of trim.
- Helium top-up interval (permeation) is unmeasured; estimate is days to a couple of weeks.

### 2.2 Earlier iterations kept in the repo
- Mk1: literal build of the original written spec; its balance did not close.
- Mk2/Mk3: styling iterations toward the Snowball reference; Mk3 used the Overwatch desk-toy
  meshes (CC BY-NC-SA) for the bay and nacelles, which Mk5 replaces with our own parts.
- Mk4: first flyable engineering baseline (two-lobe "mushroom" envelope, 780 mm, 209 L,
  174 g dry, waist ring with three tangential props and one vertical prop under the gondola),
  externally reviewed by a second model; BEMT propeller sizing, wiring, BOM (first unit about
  USD 250-440), build and test plan.

## 3. Lift options we evaluated

### 3.1 Helium (chosen)
- About 0.90-0.95 g/L net lift indoors. 253 L gives 228-240 g. Zero power to stay up.
- Costs: helium consumable and permeation through thin film; envelope size (0.9 m) dominates
  the room presence; seam integrity; slow drift with room air.
- Mitigations: thicker barrier film with monthly top-ups, or hydrogen (double the lift per
  litre, flammable, not recommended indoors with LEDs and motors).

### 3.2 Hot air (rejected, analysed in docs/reports/08_hot_air_comparison.md)
- Lift is only about 0.17-0.26 g/L at +60 to +100 K: 36-64 g for a 0.78 m sphere, 51 g at
  80 C for 248 L, versus about 236 g for helium in the same volume.
- Skin heat loss is 120-290 W continuously at 80 C for a 0.78 m envelope (metallized vs clear
  PET), i.e. 50-70 A at 4 V. Warm-up takes 18 kJ. A 50 g battery gives about 90 s; cooling
  time constant is about 90 s, so buoyancy halves in about a minute after the heater stops.
- PET softens at 80-100 C, so the proposed skin runs at its own glass transition.
- Solenoid-valve "thrusters" venting the envelope give about 0.0003 gf because a hot-air
  envelope holds only about 1.6 Pa; any useful jet needs a pressurised reservoir that outweighs
  the whole mass budget and hisses.

### 3.3 Hybrid hot air + propellers with constant recharging (rejected)
- Hot air costs about 3.9 W per gram of lift at this scale; quiet 200 mm propellers cost about
  0.07 W per gram. A 50x penalty.
- The battery able to deliver 100-300 W weighs more than the lift the hot air produces, so the
  props end up carrying the heater's battery; thrust needed rises when the heater is on.
- Constant recharging does not fix it: about 2 min of heater per 2000 mAh charge, 20 min to
  recharge at 3 C, about 5 % airborne, and each sortie needs an 18 kJ warm-up.

### 3.4 Pure quiet multirotor (no lifting gas)
- Four 200 mm low-disk-loading props hover 250 g on about 15 W electrical, about 30 min per
  charge, but 45-50 dB(A) at 1 m: not silent, and a balloon shell on it is dead weight.

## 4. What we would like the research to find or confirm
1. Any lifting approach for a 0.2-0.3 m3 indoor body that beats helium on consumables without
   the hot-air power penalty (e.g. better barrier films, helium recovery/top-up docks, vacuum
   or structural lift concepts with honest mass numbers, hydrogen safety practice indoors).
2. Quietest small propulsion for 1-5 gf of thrust with fast bidirectional response: prop
   geometry (toroidal, serrated, ducted), motor drives that reverse without audible ticking,
   alternatives such as flapping or jet-less thrusters with measured dB(A) and efficiency.
3. Film and seam technology for 10-20 g/m2 helium envelopes with low permeation and
   printable colour, including thermoformable clear visor film.
4. Published or commercial indoor blimp/companion robots (e.g. Blimpduino, Festo, academic
   indoor blimps, "Duckiefloat"-style platforms) with real masses, lift margins, noise and
   endurance, to benchmark Mk5's numbers (213 g dry, 253 L, 3 gf per prop, 0.5-0.7 m/s).
5. Control of underactuated, slow, high-added-mass bodies in room air: gust rejection, drift
   compensation, docking strategies that do not need precise thrust.

## 5. Where the details are (repo paths)
- Assembled report: docs/reports/00_engineering_report.md (15 sections, Mk4 + Mk5).
- Mk5 parts catalogue with masses and processes: docs/reports/09_mk5_parts.md; mass/buoyancy/trim
  check: outputs/checks/check_report_v5.txt; flight test: docs/reports/03_flight_log_mk5.md, video
  docs/reports/03_flight_test_mk5.mp4; renders: outputs/blender/v5_blender_*.png; full assembly STL:
  outputs/stl/buoy_home_mk5_robot.stl; print STLs: outputs/stl/v5/; STEP: outputs/step/.
- Physics and control derivations: docs/reports/01_physics_and_control.md; propeller sizing:
  docs/reports/02a_propeller_design.md, 02b_props.md, 02c_bench_test.md, analysis/bemt.py and analysis/props_airfoil.py; BOM and prices: docs/reports/04_bom.md; build and
  test plan: docs/reports/06_build_and_test_plan.md; external review: docs/reports/07_codex_review.md;
  hot-air and hybrid analysis: docs/reports/08_hot_air_comparison.md.
