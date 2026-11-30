# Balone Mk4 — engineering review

Reviewed 6 October 2026 against `docs/briefs/CODEX_BRIEF.md`. Read the assembled report, all requested Mk4/physics/propeller/simulation sources, original specification, both reference images, and the existing Mk4 side render. Also inspected the gore and wiring generators and build/BOM sections. No renderer or `record.py` was run. File/line references below identify the reviewed implementation; corrected files use their post-review locations. Existing exported meshes, drawings and assembled report remain pre-review artifacts until regenerated.

**Verdict: a plausible buoyant prototype, but not a flight-ready or acoustically validated design.** The original 164.43 g ledger was internally consistent, but it described disconnected propellers and omitted resolved details. Corrected default CAD is **165.78 g before ballast**, against **176.44–186.24 g gas-subtracted lift**. L5 is a sound four-input layout. Two-hour operation is possible only if measured average battery power stays below **3.145 W** with the assumed usable energy. Draft holding, autonomous docking and 35 dBA conversation-level operation have not passed their stated gates.

The likely first failures are, in order: purchasing/sealing the assumed light film; getting reliable quiet reversal from the motor/ESC; completing the GPIO/power wiring; then dock capture and release. Fix these on small test articles before constructing the full face and envelope. The issues below are ordered by severity within **wrong**, **risky**, and **could be better**. “Applied” means a source correction, not a successful hardware qualification.

## Wrong — reproducible errors or contradictions

### W1 · Critical · Propeller and guard geometry was mechanically impossible

**Locations:** `analysis/props.py:67`, `:97`, `:136`; `cad/mk4/model.py:416`, `:437`; `cad/mk4/params.py:80`; old `docs/reports/02b_props.md` and STL files.

**Evidence:** Before editing, CadQuery returned **four solids** for each conventional three-blade prop and **three solids** for the two-loop toroidal. A valid compound is not a connected propeller. Conventional blades started at `0.2R = 9 mm` for the 90 mm design, while the hub radius was only **4.5 mm**. Toroidal lofts started/ended at radius approximately **15.16 mm**, also disconnected. All guard spokes occupied the blade plane, so they intersected the rotating sweep even if one still image appeared clear. The waist hoop centerline was radius **192.91 mm** where the specified skin radius is **200.55 mm**; its 1.5 mm visual collar was inside the gas solid.

**Applied:** Connected lifting spans to the hub with structural root transitions; require one valid solid before returning a prop. The serrated loft also failed validity during regression checking; a ruled loft removes spline overshoot, and its chord offset now keeps the trailing-edge chord endpoint fixed. Propeller masses now come from the live CAD volume × PLA density, rather than stale rounded constants. Moved radial guard supports behind the blade slab and added outer axial standoffs, including their rod mass. Moved the hoop outside the specified skin to radius **205.05 mm**. All five prop variants now form one valid solid; a conservative all-rotation slab has **3.00 mm** minimum guard separation for all four installed props.

**Still required:** Root fatigue/overspeed tests, bore retention in both directions, shaft engagement, motor-mount clearance and deflection checks. These are structural connections, not optimized airfoil roots. The old STL files must not be printed as flight parts. A rim plus sparse spokes also does not stop a finger approaching axially; measure the mass/noise cost of an actual protective cage.

### W2 · Critical · The flight-enabling film specification was presented as verified when it is not

**Locations:** `cad/mk4/params.py:119`, `:127`, `:132`; `cad/mk4/check.py:38`; `docs/reports/04_bom.md:31`; `analysis/gores.py:118`.

**Evidence:** `1.75818 m² × 19 g/m² × 1.15 = 38.42 g` is correct arithmetic. The **19 g/m² heat-sealable stack** is not established by the cited product family. The manufacturer's CEL-MET PET 12 sheet describes one-side metallization and corona treatment, with yield 59.2 m²/kg, or **16.89 g/m²**. It gives neither the assumed seal coating nor helium permeability. An oxygen/water barrier specification is not a helium transmission measurement. [Celplast CEL-MET PET 12 manufacturer sheet](https://www.celplast.com/wp-content/uploads/2013/04/CELMET-PET-12-Metric.pdf).

The alternative 12 µm PET + 20 µm PE stack is roughly **35–36 g/m²**, before any extra adhesive/printing. At the budgeted 36 g/m² it adds **34.37 g** and the corrected default becomes **200.15 g**, unable to float at either conservative lift value. Every additional 1 g/m² costs **2.022 g** on this envelope including the seam multiplier.

**Applied:** Retained 19 g/m² as a design assumption but changed its provenance to **[E]**, propagated into the mass report. Removed the generator's unsupported universal seal-face/temperature prescription. The estimated subtotal consequently rises from 8.4 g to **46.8 g**; this changes confidence, not physical mass.

**Fix before procurement:** Obtain an exact coated-film SKU, roll sample, areal mass, seal-face identification, seal curve and helium retention data. Weigh a known-area coupon, seal a small bladder, and measure complete-envelope lift and leakage. Do not replace the assumption with a heavier generic laminate without resizing. Colour ink, valve, local patches and seam tape must be weighed; “printed colour weighs nothing” is a rendering convention, not a material property.

### W3 · Critical · The wiring assigns one physical GPIO to two unrelated outputs

**Locations:** `analysis/wiring.py:35`, `:40`; `docs/reports/00_engineering_report.md:595`; `docs/reports/06_build_and_test_plan.md:78`.

**Evidence:** LED data uses **D0**, while amplifier DIN uses **A0**. On the XIAO ESP32-S3 these are the same **GPIO1**. Required independent signals are LED 1 + motors 4 + servos 2 + I²C 2 + I²S output 3 = **12**, before battery voltage/dock sensing, against eleven D0–D10 pins. D11/D12 are already the PDM microphone's GPIO42/41; treating them as spare would remove the microphone. D8–D10 also conflict with the SD interface if enabled. [Seeed pin map](https://wiki.seeedstudio.com/xiao_esp32s3_getting_started/).

**Fix:** Move the two slow fin-servo outputs to an I²C PWM peripheral or a small peripheral controller, reserve a genuine ADC for battery voltage, and issue a complete non-overlapping pin table with the camera/PDM/RMT/I²S resource allocation. Disable SD if sharing its pins. Bench simultaneous video, microphone, speech, LEDs and all ESC channels. **Not rewired in code:** choosing the peripheral and its mass is a hardware decision; there is no correct free replacement pin in the current assignment. The existing schematic is not buildable as drawn.

### W4 · Critical · Charging current, dock supply and load termination do not agree

**Locations:** `analysis/wiring.py:17`, `:28`, `:91`; `docs/reports/04_bom.md:16`, `:50`; `docs/reports/06_build_and_test_plan.md:47`.

**Evidence:** A 1 A linear charging target cannot run from a **5 V, 500 mA** current-limited dock. With the live robot connected to BAT, charger current splits between the cell and system; a load above the termination threshold can prevent normal charge termination. The TP4056 uses current-based termination, not a separate SYS power path. [Top Power TP4056 datasheet](https://datasheet.lcsc.com/lcsc/1809261820_TOPPOWER-Nanjing-Extension-Microelectronics-TP4056-42-ESOP8_C16581.pdf).

At 1 A and a 3.5 V cell, charger dissipation alone is **(5−3.5)×1 = 1.5 W** in a small module near foam. A 1.6 m round-trip 32 AWG copper lead is approximately **0.86 Ω**, losing 0.86 V at 1 A; connector/contact resistance is additional. USB-C presence does not certify a module's input-current negotiation or thermal design.

**Fix:** Close the input-current and heat budgets; choose either a properly current-limited charger with load sharing and a sufficient dock supply, or reduce charge current and explicitly enter a low-power dock state. Select wire gauge from voltage drop and heat. Isolate the XIAO's own charger during external charging/debug USB use; add battery protection, a coordinated fuse/current limit, insulated strain relief and dock polarity protection. **Hardware redesign left open**, rather than silently choosing an unbudgeted board. A single 1S cell needs **no balancing connector**; it does need cell protection and, for the chosen charging architecture, temperature supervision.

### W5 · High · The stated vertical thruster cannot release the stated dock

**Locations:** `analysis/phys.py:129`; `sim/fly.py:53`, `:72`; `docs/reports/04_bom.md:49`; `docs/reports/06_build_and_test_plan.md:70`.

**Evidence:** With +3 gf buoyancy and 5 gf magnetic retention, downward thrust must exceed **8 gf**, before acceleration. With another +3 gf buoyancy excursion, it must exceed **11 gf**. The XML's 0.07 N actuator gives **7.14 gf**, and the controller's `F_Z_MAX=0.06 N` actually caps demand at **6.12 gf**. A 65% reverse assumption provides only **4.64 gf** upward actuator force. The existing “≥6 gf both ways” and “release at ≤6 gf” claims cannot all hold. Pogo spring forces act against capture and can assist separation: use the measured **net** force-versus-gap curve, not a nominal magnet rating.

**Applied:** Corrected the analytical requirements; did not increase simulated thrust as a substitute for finding a motor/prop that produces it.

**Fix:** Prefer a low-retention, low-spring-force dock if keeping the 100 mm vertical prop. For the existing 6.12 gf software cap, nominal net retention must be below **3.12 gf**, with essentially no allowance left at +6 gf buoyancy. Otherwise qualify ≥11 gf plus margin and raise the controller limit only after measurement. A “15×5×3 mm N35 magnet” does not specify a 5 gf installed holding force.

### W6 · High · MuJoCo does not supply the acceleration added mass claimed by this simulation

**Locations:** `sim/mk4.xml:52`; `sim/fly.py:34`, `:191`; `docs/reports/03b_simulators.md`; `docs/reports/00_engineering_report.md:507`.

**Evidence:** A minimal 0.18 kg, 0.382 m radius sphere under 0.01 N accelerates from rest at **0.05555556 m/s²** with both density 0 and density 1.204 in installed **MuJoCo 3.14.0**. Potential flow predicts added mass

`m_A = 0.5 ρ (4πR³/3) = 0.14056 kg`,

and acceleration **0.03119498 m/s²**. This is not a 20 g-versus-100 g material uncertainty. The passive-force implementation passes `NULL` acceleration to `mj_addedMassForces`, retaining velocity-dependent terms but disabling the acceleration contribution. The five `fluidcoef` values tune drag/Kutta/Magnus terms, **not added mass**. [MuJoCo implementation](https://raw.githubusercontent.com/google-deepmind/mujoco/main/src/engine/engine_passive.c), [fluid model documentation](https://mujoco.readthedocs.io/en/stable/computation/fluid.html).

For the actual **196.04 L two-lobe envelope**, `0.5ρV = 118.02 g` is a reasonable order-of-magnitude surrogate, not an exact coefficient. The isolated full 382 mm sphere is 233.50 L by itself and is not the actual head shape. Overlapping it with a torso ellipsoid double-counts fluid interactions; the whole-body added inertia is a directional tensor, not the sum of independent exposed lobes. A smooth axisymmetric body also has zero ideal-flow added yaw inertia; appendages and viscosity change that.

**Applied:** Added an executable rest-acceleration diagnostic, corrected simulation comments/report claims, and removed the false implication that `fluidcoef` calibrates acceleration inertia.

**Fix still required:** Add a consistent gas-inclusive rigid-body inertia model and hydrodynamic generalized mass/bias model, or use an independently validated reduced-order simulator for sizing. Do not just increase gravitational mass or feed back a delayed `−m_A a` force: that changes buoyancy/restoring behavior or can destabilize integration. Identify translation and roll/pitch separately with tethered step and free-decay tests. The numerical value for the exact flexible two-lobe hull remains unproven, so no invented tensor was installed.

### W7 · High · Gas inertia, trim and the simulation mass are inconsistent

**Locations:** `analysis/phys.py:92`; `cad/mk4/model.py:99`; `cad/mk4/check.py:106`; `sim/fly.py:34`; `sim/mk4.xml:52`, `:75`.

**Evidence:** Gas-subtracted lift `(ρ_air−ρ_gas)V` is correctly compared with **dry** hardware mass. Dynamics must also accelerate enclosed gas and ballast. At 20°C, displaced air is **236.04 g**; a robot trimmed +3 g therefore has **233.04 g actual airborne mass**, whatever the combination of gas purity and removable ballast. With the provisional 118.02 g added mass, horizontal effective inertia is **351.06 g**, not the old 281 g. Pure helium alone is **32.62 g** here; the effective 0.90/0.95 g/L cases imply about **59.60/49.80 g** of internal gas at this air density.

The XML carries 176.7 g on the hull and another four 0.1 g visual prop bodies. Original buoyancy compensated only the hull, giving **+2.6 g**, not +3 g. The latest corrected CAD plus its arbitrary 14 g ballast is **179.78 g dry**, different again. Finally, the envelope film mass was placed at the **volume** centroid rather than its surface centroid.

**Applied:** Included gas/trim mass in the analytical response estimate, counted the simulation subtree's 0.4 g in buoyancy/feed-forward, used the body COM Jacobian for translational velocity, and used the envelope surface centroid for the CAD dry-mass check. Current dry CoM is approximately **z=−202.81 mm**, CB **z=+34.41 mm**, lever **237.2 mm**. At flight gas-inclusive mass the CoM and inertia must be recomputed consistently.

**Remaining:** XML mass/inertias are still historical approximations, explicitly labelled; mesh export does not regenerate them. Hard-coded inertias are not evidence of a CAD shell-mass integration. Use a single generated physical-property record when the film, assembly and gas state are known.

### W8 · High · Thermal superheat was applied to the wrong thermodynamic regime

**Location:** `analysis/phys.py:50`; old assembled report temperature section.

For a sealed fixed-volume balloon, `L/g = ρ_air V − m_gas`. Heating only the gas changes neither term: **zero lift change**, but `dP/dT ≈ P/T = 346 Pa/K`. In a slack ambient-pressure envelope, gas superheat increases volume and initially adds **ρ_air V/T = 0.805 g/K**. The old “in either regime” statement was wrong.

For fixed volume, a 4 K ambient warming reduces lift by approximately **3.2 g**, and +10 hPa adds about **2.3 g**. In the slack equal-temperature regime ambient changes cancel to first order until a volume limit is hit. “Just taut” provides almost no superheat expansion reserve. As a scale check, a spherical 12 µm skin at +346 Pa has membrane stress `ΔpR/(2t) ≈ 5.5 MPa`; seam/valve capacity, creasing and the two-lobe stress field still govern. **Applied:** separated the regimes and replaced the claim that thruster authority solves gas overpressure. Establish a pressure/fill operating window experimentally.

### W9 · High · Gore caps did not match the openings; the seal-length estimate double-counted seams

**Locations:** `analysis/gores.py:31`, `:56`, `:96`; `docs/reports/06_build_and_test_plan.md:8`; old `docs/reports/05a_gores.md`.

**Evidence:** Sample truncation gave top/bottom opening radii **49.861/61.120 mm** but prescribed 90 mm caps. Even a precisely 90 mm seal-circle cap needs a cut allowance. The old `2 × gore length × 12` counted both mating edges as separate longitudinal joints. Twelve gores have twelve such seams, not twenty-four.

**Applied:** Interpolated both ends to **45 mm seal radius**, added **8 mm end allowances**, emitted **106 mm cut caps / 90 mm seal circles** in the DXF, and counted unique curved seams plus the two cap circumferences: **14.69 m**, about 53 nominal 280 mm effective strokes. Marked roll area as an area lower bound, not a nesting plan; five 216 mm-wide rectangles fit across 1.2 m, so twelve full-length pieces do not follow automatically from area/width arithmetic. The PDF remains a scaled preview; the DXF carries the complete cut geometry.

**Remaining risk:** A curved-surface gore is not exactly developable, and tension determines the inflated shape. End allowances fix mating geometry but do not validate the intended silhouette or volume. See R5 for a physical gore trial. Update the static build-plan cap instruction before cutting.

### W10 · Medium · Drag, response time, thrust mixing and yaw requirements contained arithmetic errors

**Locations:** `cad/mk4/model.py:92`; `cad/mk4/check.py:124`; `analysis/phys.py:84`, `:92`, `:129`, `:252`.

**Evidence:** The same vehicle used reference areas of **0.284 m²** in its CAD check and **0.527 m²** in the physics report. Direct meridian projection gives `A = ∫2r dz = 0.42015 m²` for the envelope, excluding appendages. With the existing physics assumption `Cd=0.55`, drag is **1.28 gf at 0.3 m/s** and **3.55 gf at 0.5 m/s**. An L5 translation does not split drag into three parallel equal thrusts: its worst loaded motor uses **2F/3**, not F/3.

Under constant force and quadratic drag, `v_t=√(F/k)`, `v(t)=v_t tanh(Ft/(mv_t))`, and `t(v)=m v_t/F × atanh(v/v_t)`. A requested speed ≥ terminal speed is unreachable in finite time. The old table assigned finite 0–0.5 m/s times to rows whose terminal speeds were lower. Corrected 0.5/1.5/3 gf rows are unreachable; **5 gf reaches 0.5 m/s in about 5.2 s** under the provisional inertia. A 25% reserve over 0.5 m/s drag needs **4.43 gf net**, before appendage drag.

A rest-to-rest yaw turn requires acceleration then braking: `M=4Iθ/t²`, not `2Iθ/t²`. At the XML's unvalidated `I_z=0.0078 kg m²`, a 90°/3 s maneuver needs **5.45 mN m** before rotational drag. The old `m_eff × 0.26²` also assigned translational fluid mass an unjustified yaw inertia. L1 cannot yaw, but **can** translate vertically with three equal tilted radial thrusts; its old “cannot climb without translating” statement was false.

**Applied:** Exact response equation with independent ODE regression, shared projected area/Cd assumption, correct worst-motor demand, yaw equation, L1 explanation, and current-parameter L5 positions. A physical Cd is still an estimate; aligning the arithmetic does not identify it.

### W11 · Medium · Acoustic and power claims exceed what the model computes

**Locations:** `analysis/bemt.py:31`, `:46`, `:114`, `:138`; `cad/mk4/check.py:141`; `analysis/wiring.py:71`; `docs/reports/02c_bench_test.md`.

The old “14 dB louder” used `20 log10(Vtip ratio)`, although the argument elsewhere was sound power proportional to speed to the fifth or sixth power. Those laws give **50 or 60 log10(speed ratio)**, only under their similarity assumptions. Changing diameter, blade count, Reynolds number, loading and motor drive violates those assumptions; neither formula certifies an installed dBA difference. A-weighting the BPF alone ignores harmonics and drive/structural noise.

The BEMT table itself put the 90 mm three-blade at approximately **Re 6,000**, contradicting the prose saying Re 10–25k or “above 10k.” The two-blade 90 mm model operates near **126 Hz BPF** at 3 gf, not the advertised 80 Hz. `analysis/wiring.py` assigns **0.05 A × 3.7 V = 0.185 W electrical** to four props at 3 gf, while their modelled shaft demand is already about **0.29 W**, before any losses. The sweep also contains rows above 0.3 W, and shaft power is never the complete electrical budget.

**Applied:** Corrected the BEMT annulus overcount with midpoint quadrature, replaced unchecked inflow iteration by a bracketed momentum residual solve, interpolated Re at 0.75R, rejected unbracketed thrust targets, relabelled the polar/noise proxies as uncalibrated, and removed unsupported dB/power assurances. The 24-to-96-annulus numerical change is small; polar/model uncertainty is much larger.

**Fix to test plan:** Use calibrated sound measurements and actual DC input power at equal **delivered** thrust, both directions and after installation. A phone near a quiet room's noise floor cannot substantiate an absolute 35 dBA gate. Four equally loud incoherent sources add **6.02 dB**; each would need roughly 29 dBA at the receiver for a 35 dBA total, with background and other loads accounted for. Rotor imbalance normally produces a **1/rev** component; BPF is normal even on a balanced prop and is not by itself evidence of imbalance. Correct the bench drawing's inconsistent thrust/wake arrow: pushing the scale down requires an upward jet.

## Risky — plausible choices needing evidence or redesign

### R1 · High · BEMT and this toroidal geometry do not establish a quiet propeller

**Locations:** `analysis/bemt.py:31`, `:46`; `analysis/props.py:29`, `:46`, `:97`; `cad/mk4/params.py:104`.

The static annular thrust balance is a useful first sizing model. Prandtl's F belongs in the momentum equation as implemented; multiplying the final blade force by F again would double-count the correction. However, the model omits wake swirl, hub loss, blade interference, installed flow, rotational/unsteady low-Re effects and a calibrated stall model. The hard Cl clip and drag formula have no supplied fit dataset or error bounds. At static conditions conventional propulsive efficiency `TV∞/P` is zero; **figure of merit** is the appropriate comparison. The code's ideal induced-power expression is correct.

At 0.75R, CAD chord is approximately **8 mm**, thickness **0.8 mm (~10% chord)**, and LE/TE thickness **0.36 mm**. This is not a sharp-edged thin sheet; the tiny rounded-tip chord makes the section even less airfoil-like. BEMT uses another span cutoff/taper and no CAD tip rounding. Thin cambered plates are sensible candidates at low Re, but not verified by invoking “Sunada/Selig-class” data. UIUC provides measured thrust/torque methods and reference prop data, not this printed geometry's polar. [UIUC propeller database](https://m-selig.ae.illinois.edu/props/propDB.html). Experiments and simulations at **Re=6500** show that deliberately designed roughness can change performance; that does not validate arbitrary FDM ridges or a blanket “smoother is always better.” [Cooke et al., micro-propeller roughness study](https://arxiv.org/abs/2306.17087).

**What toroidal evidence supports:**

| Source | Actual evidence | Limit for Balone |
|---|---|---|
| MIT Lincoln Laboratory, 2022 technology highlight, Sebastian/Strem invention | Commercial-drone prototypes, acoustic spectra and comparable thrust at similar power | A two-page technology summary, not a documented 90 mm / 3–6 gf polar/acoustic dataset. It does not substantiate a universal “10 dB at equal thrust” credit. [MIT primary PDF](https://www.ll.mit.edu/sites/default/files/other/doc/2023-02/TVO_Technology_Highlight_41_Toroidal_Propeller.pdf) |
| Sharrow manufacturer trials | Boat fuel economy, speed/slip and noise benefits for specified installations | Water, large propellers, different Reynolds/loading/cavitation regimes; cannot transfer fuel/slip improvements to static micro-air propulsion. Slip-based advance is not shaft efficiency `TV/P`. [Sharrow on-water comparison](https://www.sharrowmarine.com/on-water-experiences/2022/11/2/efav9gwj4vyfieolazvkx131nkl37z) |
| Vijay et al., 2025 preprint | Six-inch printed props, 6k/12k rpm; at 6k rpm 0.63 N conventional versus 0.73 N toroidal; spectral comparisons | About **64–74 gf**, already >10× Balone thrust, compared at common rpm rather than equal thrust. Preliminary evidence, not a 90 mm noise guarantee. [Paper and test details](https://arxiv.org/html/2504.12554v1) |
| 2025 Journal of Aerospace Engineering study | A **254 mm** toroidal, reported FM around 0.45 | Larger scale; does not settle Re 6–12k, 3–6 gf performance. Abstract-level evidence only in this review. [Study abstract](https://ascelibrary.org/doi/abs/10.1061/JAEEEZ.ASENG-6423) |

I found no source in this review that validates this CAD loop at Balone's equal-thrust operating point. That is a limit of the reviewed evidence, not a claim that no small-scale work exists anywhere.

**Specific geometry problem:** `section_wire` projects the nominal helical chord perpendicular to the loop path tangent. Consequently the final chord does not retain `atan(pitch/(2πr))`. With the current 90 mm loop, at path s=0.4 the nominal **7.87°** becomes about **37.75°**; at s=0.5, nominal **7.61°** becomes **81.82°**. The section's camber-up z component reverses sign on the returning branch. Moreover, `z_sep=7` is an endpoint drop: the paired-branch separation is `7|1−2s|`, **3.5 mm at s=.25/.75**, **1.4 mm at .4/.6**, and zero at the connecting tip. It is not two well-separated 7 mm elements with independent clean inflow. The loop also extends beyond the nominal 45 mm centerline radius through its chord.

**Fix:** Treat it as a topology sketch. Design the two lifting branches with specified chord, circulation/camber normal and pitch in the actual rotational flow frame, then connect them through a deliberately unloaded bend. Check pressure/suction-side continuity and branch gap/chord, followed by thrust/torque and spectrum tests. Root connectivity was fixed, but outer-loop geometry and the toroidal drawing default were left alone because a defensible aerodynamic redesign needs data. The current toroidal is not the recommended flight prop.

### R2 · High · High-KV direct drive and firmware assumptions are the main quietness risk

**Locations:** `cad/mk4/params.py:146`, `:149`; `docs/reports/04_bom.md:12`; `docs/reports/02c_bench_test.md`; `sim/fly.py:54`.

At 18,000 KV and 3.7 V, no-load speed is approximately **66,600 rpm**. A 3,281 rpm operating point corresponds to only **0.182 V back EMF**, around **4.9% of battery voltage**, before resistive/inverter drops. Thus “15–25% throttle” is not established by KV, and tiny PWM duty makes startup, minimum pulse width, sensing and torque ripple central concerns. The 90 mm prop is also much larger and has more inertia than the manufacturer's whoop application.

A real XR-4A exists: manufacturer specifications give **1S, 4 A continuous, 0.5 g bare**, and the current page shows **$6.89 each**. That supports the mass class, not quiet reversal with this load. [AGFRC XR-4A](https://www.agf-rc.com/xr-4a-1s-lipo-brushless-esc-blhelis-electronic-speed-controller-for-fpv-drone-p3001981.html). BETAFPV lists a 1.5 mm shaft and variant-dependent **2.79/2.95 g** weights; select the exact revision. [BETAFPV 1102 specifications](https://betafpv.com/products/1102-13500kv-brushless-motors).

BLHeli_S/Bluejay and AM32 are not interchangeable firmware targets: the MCU/hardware must match. **Bidirectional DShot is telemetry**, distinct from **3D motor reversal**. Bluejay offers selectable 24/48/96 kHz PWM, but its published 0.21 release notes advise against 3D mode because of startup-protection issues. Neither ultrasonic PWM nor a startup sine feature makes normal operation FOC. [Bluejay features](https://github.com/bird-sanctuary/bluejay), [release caveat](https://github.com/bird-sanctuary/bluejay/releases/tag/v0.21.0). AM32 has a sinusoidal startup mode on supported hardware, not a promise of continuous quiet FOC on an 8-bit ESC. [AM32 implementation](https://github.com/AlkaMotors/AM32-MultiRotor-ESC-firmware/blob/master/Src/main.c).

The suggested **DRV8313 cannot run directly from 1S**: it requires 8–60 V. A **DRV8311** supports 3–20 V and has integrated current sensing, making it a plausible custom low-voltage inverter, but still needs controller firmware/position estimation and a board mass budget. [DRV8313 datasheet](https://www.ti.com/lit/gpn/drv8313), [DRV8311 manufacturer specification](https://www.ti.com/product/DRV8311).

**Fix:** Qualify the complete motor/firmware/prop combination from loaded 3.4 to 4.2 V, including minimum sustained thrust, idle current, 100 repeated reversals, reversal time, current peaks, temperature and audio spectra. Seek a light **4,000–6,000 KV** winding for a 3–5k rpm operating region, rather than automatically adding larger heavy motors. Keep a measured forward/reverse thrust-vs-rpm/current map. The 65% constant is only an unverified limit assumption; reversing cambered blades swaps leading/trailing edges and does not preserve the forward polar. No motor, ESC or derating number was replaced with an unverified catalogue guess.

### R3 · High · Control allocation is correct locally; the simulated controller is not flight firmware

**Locations:** `analysis/phys.py:163`, `:200`, `:207`; `sim/fly.py:41`, `:57`, `:99`, `:147`; `sim/mk4.xml:95`.

For the current L5, r=0.2674 m, zero tilt and azimuths 0/120/240°, the physical wrench matrix is approximately

```text
       u0       u1        u2       u3
Fx     0       -√3/2     +√3/2      0
Fy     1       -1/2      -1/2       0
Fz     0        0         0        -1
Mz     r        r         r         0
```

It has rank four; `u_i = (2/3)t_i·Fxy + Mz/(3r)`, `u3=−Fz`. The implementation and XML site directions agree within rounding. Joint scaling of all three ring inputs preserves the desired horizontal-force/yaw ratio, and independent vertical clipping is correct for the modeled four-axis wrench. Reverse capacity is correctly imposed as a smaller negative bound; the old divide-then-multiply ESC expression was just algebraic cancellation, now removed. It never simulated an ESC.

The condition number **1.7** depends on the chosen **0.28 m torque normalization**, not a unit-independent measure of optimality. Symmetric ±3 gf comparisons are not current hardware capability. With +3/−1.95 gf per ring prop and zero yaw, the largest force guaranteed in every horizontal direction is only **2.925 gf**; with +6/−3.9 gf it is **5.85 gf**. Simultaneous yaw consumes that margin. The code's exact 0.06 N limit is slightly higher than 6 gf. L3 is a viable comparison for mostly forward motion with efficient forward-facing pushers, but weaker lateral authority and a lateral-thruster yaw coupling. L5 is preferable for this requested omnidirectional behavior if reversal proves reliable; it is not automatically the quietest layout. Keep it pending that test.

Problems still needing work:

- The controller runs every **2 ms (500 Hz)** with exact state, not the build plan's 50 Hz controller and 5–10 Hz camera updates. Test sample-and-hold sensors, asynchronous timestamps, 50 Hz outputs and realistic latency/dropout before transplanting gains.
- Integral clamping to ±0.6 is not actuator-aware anti-windup. Horizontal integral authority is only **0.018 N per axis**; the implemented gust vector has magnitude **0.427 m/s**, not exactly 0.4. Add conditional integration or back-calculation using achieved wrench, handle integrator reset/freeze during listening/failsafe, and test sign reversals.
- A 0.35 s first-order command filter is not a slew-rate limit and not a motor-lag model. Add identified spin-up/coast-down dynamics, a neutral/reversal state machine and separate forward/reverse maps. Do not apply new-direction force while the rotor still turns the other way.
- World-to-body conversion uses yaw only. It is adequate for the current small-tilt demo, not for a large disturbance. Use the attitude estimate and full rotation, monitor pitch/roll, and account for the vertical thruster's **34 mm** x offset and rotor reaction torques. Those roll/pitch/yaw couplings are outside the simplified allocation.
- The IMU provides attitude/rates, not bounded long-term x/y/yaw. Camera tracking needs a specified metric reference: fiducials, a known room map, optical-flow/range fusion or an external camera. Person detection alone is not localization. Fuse timestamped delayed updates and estimate velocity/bias locally; do not treat network packets as current truth.
- VL53L1X's **50 Hz** applies to short mode (typically up to **1.3 m**); medium/long mode is limited to **30 Hz**, with long-range ambient-light dependence. Tilt-correct the slant range and reject furniture, low-signal and out-of-range returns. [Pololu manufacturer carrier documentation](https://www.pololu.com/product/3415).

**Measured here:** Headless `fly.run()` completes the 134 s scenario with finite states, maximum tilt **1.64°**, and maximum gust x/y error **0.698 m**. This fails the build plan's **0.30 m** gate. The final position is approximately **(2.203, 0.881) m**, while the dock is at **(2, 0) m**: roughly **0.90 m away**. A ceiling collision is not docking. Report generation now states the actual gust pass/fail and labels ceiling drift correctly. Gains and missing hardware dynamics were left unchanged, because retuning an unvalidated plant would not settle these risks.

### R4 · High · Drag and vertical installation may dominate both noise and endurance

**Locations:** `analysis/phys.py:92`; `sim/mk4.xml:54`; `cad/mk4/model.py:421`, `:437`; `cad/mk4/params.py:100`.

At 0.3–0.5 m/s and 0.764 m width, body Re is approximately **15,000–25,000**. `Cd=0.55` is plausible as a first estimate, but the shoulder separation, torso, fins, visor, seams and guards make a smooth isolated-sphere coefficient insufficient. An illustrative Cd range **0.4–0.9** on the computed envelope area gives **2.58–5.80 gf** at 0.5 m/s, before separately exposed appendages. This is a sensitivity range, not measured bounds.

MuJoCo's blunt-force coefficient uses `ρ C_blunt A v²`, whereas the engineering Cd convention uses `0.5ρ Cd A v²`: a sphere's default 0.5 corresponds to conventional **Cd=1**, not 0.5. The overlapping proxies add another area error. Do not tune both area and coefficient without recording which convention is used. [MuJoCo drag implementation](https://raw.githubusercontent.com/google-deepmind/mujoco/main/src/engine/engine_passive.c).

The vertical prop's upward jet strikes a **192×130 mm gondola** only about **52 mm** away (0.52D). A 100 mm disk is substantially covered by that tray footprint. It can lose installed net force through recirculation/impingement and make more noise; isolated BEMT thrust does not establish vehicle force. Reverse inflow is obstructed too. The original spec placed the vertical thruster outside the bell explicitly to avoid this. **Fix:** measure force on the complete suspended assembly, then compare a porous/open tray, offset thruster and additional spacing. Do not silently lengthen the arm without checking its mass and pitch moment.

### R5 · High · Envelope construction and suspension need a load-path prototype

**Locations:** `analysis/gores.py:31`; `cad/mk4/model.py:364`, `:494`, `:505`; `docs/reports/06_build_and_test_plan.md:5`, `:40`.

Twelve 200 mm-wide gores are a reasonable manufacturing starting point, but a heat-sealed film cannot be assumed to inflate into the prescribed tucked neck. A pressurized membrane must satisfy `Δp = N_s κ_s + N_θ κ_θ` with nonnegative principal tensions; the shoulder/waist may wrinkle or demand restraint. The gore mapping prescribes local circumference and meridional length, not strain-free double curvature. Make a cheap air-filled full meridian trial and measure the actual 3D volume/neck before committing to helium and graphics.

The hoop, gondola, face and servo pads currently load film through glue/tape patches, with no defined load-spreading harness. A 0.1 kg hanging assembly creates about **1 N** before handling loads. Peel strength at folds and after repeated deflation is more relevant than adhesive catalogue lap shear. Use seam tabs or broad reinforced patches and a light external sling linking the hoop, battery tray and crown patch. Keep the ring free of chafing edges. Route dock wires externally along a seam: neither wire needs to penetrate the gas envelope, and sealing around a wire invites leaks.

“Stay” bodies, motor mounts and some backing shapes have zero assigned mass or share broad allowances; they need an assembly-level weigh-off. Fin film/spars and servos total **11.23 g**, significant relative to the 10.66 g default lift margin. The 1 mm carbon rod assumptions need actual stiffness checks, particularly 100 mm-class guards and cantilevered motors. The battery geometry nearly consumes its allotted tray length before cushioning and connectors; trial-fit real parts. **No unproven structural architecture was substituted.**

### R6 · Medium · Helium retention, ballast policy and the lift test are insufficiently specified

**Locations:** `analysis/phys.py:32`, `:70`; `cad/mk4/params.py:114`; `docs/reports/06_build_and_test_plan.md:17`, `:55`.

At 20°C and negligible overpressure, `lift/L = purity × (1.204−0.1664)`, giving **1.038 g/L pure**, **0.986 at 95%**, **0.934 at 90%**. A conservative 0.90–0.95 effective g/L may cover contamination, temperature and fill shortfall; it is not itself 90–95% purity. Air left in the envelope matters. Actual displaced volume, humidity, pressure and gas temperature belong in the measurement record.

The assumed **0.8%/day** has no film-specific helium permeance basis. In a slack shrinking envelope it corresponds to about 1.5 g/day of lift loss; in a taut sealed volume, early gas loss can reduce gas weight before the skin shrinks, while air ingress changes composition. Measure lift, dimensions and pressure together. Losing 1.5 g/day exhausts the default worst-case removable ballast for +3 g in about **five days**; “top up weekly” is not guaranteed.

The build plan's known **150 g** anchor is insufficient for a bare envelope whose useful lift after its own film mass can exceed 150 g: use a sufficiently heavy, calibrated anchor and subtract tare correctly. Derive gross gas-subtracted lift from tether force **plus envelope/fixture dry mass**. A measured 0.1 m/s rise is not a +3 g measurement; terminal speed depends on unknown vertical CdA. The configured **14 g ballast** produces **−3.34 g** net buoyancy at 0.90 g/L and **+6.47 g** at 0.95. It must be adjusted after filling, not installed as a universally safe trim value. The neutral-or-positive power-loss behavior is conditional on that trim and subsequent leakage/temperature.

### R7 · Medium · BOM provenance and electronics mass are incomplete

**Locations:** `cad/mk4/params.py:135`; `docs/reports/04_bom.md`; `analysis/wiring.py:65`; `docs/reports/05b_led_harness.md`.

The broad Chinese-source approach is feasible, but search phrases are not procurement records. Maintain a SKU/revision, supplier URL, dated quote, quantity, actual delivered mass and voltage range per line. Do not call an AliExpress clone's weight a branded manufacturer specification. The XR-4A and BETAFPV sources above support real parts in these classes; they do not support every price in the $110–150 total or establish local stock/shipping.

The **40 g, 2000 mAh EEMB LP103454** is supported by its manufacturer document, including a **4 A maximum cell discharge** and a **1900 mAh minimum** capacity. Protected pack/lead/polarity variants still need confirmation. [EEMB specification, manufacturer-authored distributor copy](https://datasheet.octopart.com/LP103454-EEMB-datasheet-182240587.pdf). Thus that cell is not an obviously fictitious mass saving; usable energy at a 3.4 V flight cutoff still needs a discharge test.

Account explicitly for the GPIO-expansion solution, load sharing/protection, battery-voltage divider, temperature sensing, antenna/coax placement clear of conductive film, motor connectors/screws/hub retention, strain relief, external charging wires, valve, ink and actual adhesive/tape. Existing wiring/misc/connector allowances overlap some of these; weigh the assembled harness to avoid both omissions and double-counting. Add a design reserve rather than pretending every unselected item is [C].

WS2812B-2020 voltage/current and logic thresholds depend on the exact suffix/revision. Verify operation at the **lowest loaded cell voltage**, including wire drop and simultaneous radio/servo/ESC transients; “works at 3.7 V” is not a full-discharge guarantee. Use the selected datasheet's decoupling and bulk capacitance, not an unexplained 1 nF every eight pixels. Decide whether a specified low-voltage LED or regulated LED rail plus compatible data interface is lighter overall. The manufacturer's current 2020-V7 page illustrates why the revision must be named. [Worldsemi 2020-V7](https://www.world-semi.com/products/ws2812b-2020-v7.html). The chosen C017CLS listing's 3.6–4.2 V range likewise needs reconciliation with 3.4 V operation; allow servo shutdown if that is the intended low-battery policy.

## Could be better — recommendations, not proven defects

### C1 · Preserve the reference through the face, ears and proportions

**Locations:** `cad/mk4/params.py:52`, `:66`, `:79`; `cad/mk4/model.py:261`, `:334`; `docs/briefs/balone_reference.jpg`, `preview.webp`; existing `outputs/renders/v4_02_side.png`; `docs/briefs/00_original_spec.md`.

The blue/white head, visor notch, orange accents and two-lobe silhouette still read as the supplied Snowball-like reference. The inflated design is much taller and more bulbous, its triangular film fins replace broad rounded paddles, and the exposed tray/vertical prop weakens the compact lower-body look. The current overall span is **about 937 mm across fins**, not merely the advertised **764 mm head width**; vertical extent is about **924 mm**. That matters at doorways and around furniture. The original 640 mm goal and 85 L/63 g proposal have been superseded, not achieved at the new size.

I would keep the light film torso and four-input layout, soften the fin silhouette with film outlines, and prototype the two cyan pill eyes behind one dark smooth visor before building all 112 pixels. A 2 mm LED behind the smoked film does not automatically make a uniform 19 mm luminous tile: even an illustrative 3 mm LED-to-film spacing needs approximately 72° geometric half-angle from a point emitter before diffusion losses. The budgeted film itself is only 50 µm thick; the CAD's glowing tiles are visual placeholders. Make a 2×4 pixel optical coupon to compare lenslet/diffuser spacing, halo/crosstalk and brightness. Use a measured removable face assembly for trim. These aesthetic/optical changes are recommendations; the face pattern and fin geometry were not changed.

### C2 · Change test order and define success at vehicle level

**Locations:** `docs/reports/02c_bench_test.md`; `docs/reports/06_build_and_test_plan.md`.

Before full fabrication: film/seam bladder and mass → connected prop/drive reversal/acoustics → installed vertical thrust → simultaneous electronics/GPIO/power → suspension and trim → delayed-sensor control → docking. Include background-corrected acoustic spectra, DC Wh, thrust both ways, and the actual guard/tray installation. Compare listening speech intelligibility with the vertical hold prop running, because stopping all motors makes a positively buoyant craft rise and removes draft rejection. Use push-to-listen/coasting only as an explicitly bounded operating mode.

Autonomous docking requires a visible fiducial or known external position reference, an approach controller, alignment inside the dish capture region, contact/charge confirmation, retry logic and an undock force test. Positive buoyancy provides the last vertical approach; it does not find or center on a small ceiling magnet from a metre away. Link loss should enter a bounded tested state for the actual room and trim, rather than claim it automatically returns to a dock.

## Applied changes and verification

| Source | Correction |
|---|---|
| `analysis/props.py` | Connected roots, single-solid validity gate, valid serration loft and chord endpoint placement, qualified experimental/noise claims |
| `cad/mk4/params.py` | External hoop radius, guard axial gap, shared Cd estimate, film [E] provenance, material density for live prop mass |
| `cad/mk4/model.py` | Prop mass from CAD, guard supports/standoffs and mass, envelope projection/surface mass centroid, ellipsoidal head-volume parameter correction |
| `cad/mk4/check.py` | Mass-ledger consistency assertion, honest film tag, surface CoM, L5 motor demand, vertical skin-clearance check, removed dBA guarantee |
| `analysis/phys.py` | Thermal regimes, gas-inclusive response inertia, exact acceleration response, current L5 geometry, drag/dock/yaw requirements and L1 explanation |
| `analysis/bemt.py` | Midpoint quadrature, bracketed inflow balance, Re interpolation, target bracket check and uncertainty/power labels |
| `analysis/gores.py` | Exact cap mating circles, end allowances/cap DXF, unique seal length and qualified film/nesting instructions |
| `sim/fly.py`, `mk4.xml` | Subtree weight bookkeeping, COM velocity, testable force allocator, explicit missing physics and actual gust gate; ceiling drift described as such |
| `sim/record.py` | Final still-frame key follows the renamed ceiling-drift scenario; recorder was not run |
| `analysis/review_checks.py` | Focused non-rendering geometry, ODE, BEMT, allocator, cap and MuJoCo diagnostic regressions |

Mk1–Mk3 sources were untouched. Design choices needing evidence—motor/ESC replacement, outer toroidal geometry, shape inflation, sensor estimator, controller retuning, dock/charger redesign and new electronics—remain open as described above. No measured performance or new supplier mass was fabricated to make a gate pass.

Commands use the requested environment. The sandbox prevents mamba's default cache lock, so writable cache locations were set without changing the Python environment:

```sh
export XDG_CACHE_HOME=/private/tmp/balone-codex-cache
export MPLCONFIGDIR=/private/tmp/balone-codex-mpl
mamba run -n balone python cad/mk4/check.py
mamba run -n balone python analysis/phys.py
mamba run -n balone python analysis/review_checks.py
```

Both required scripts complete successfully; the CAD check passes the mass-ledger and all four ≥20 mm skin-distance checks. Focused regressions pass for all five connected props, all four guard sweeps, quadratic-drag response against independent ODE integration, BEMT annulus convergence/target thrust, randomized asymmetric allocation and matching cap circumferences. A separate import-and-`fly.run()` invocation completed headlessly, without calling its report renderer. Its **0.698 m gust error is a failed flight-performance gate**, despite successful script execution. The existing generated flight report/video have not been presented as new validation.

Re-run these after reviewing the unresolved build decisions, using `mamba run -n balone python ...`:

1. `analysis/props.py` for new candidate STLs/mass descriptions; `analysis/bemt.py` for updated tables/plot; `analysis/gores.py` for corrected DXF/PDF. These old fabrication artifacts are stale now.
2. `cad/mk4/export.py`, `analysis/drawings.py`, `sim/export_meshes.py` for Mk4 geometry. Exporting meshes alone does **not** update XML inertia or fluid proxies.
3. Resolve W3/W4, then regenerate `analysis/wiring.py` outputs and update the static BOM, harness/build plan and simulator note. Reconcile the sensor rates, caps, measured trim method, charging current and undock gate before assembly.
4. After correcting/calibrating the plant and sensor/drive model, `sim/fly.py` for flight metrics. `cad/mk4/views.py` and `sim/record.py` can regenerate visuals later; neither was run in this review.
5. `analysis/report.py` last, once all component reports are coherent. Reassembling the present mixed old/new sections would preserve several invalid claims.

## Recommended propeller and drive, with revised budget

**Start with the corrected conventional 90 mm three-blade, 0.42D geometric pitch, plus the 100 mm conventional vertical prop as the bench baseline.** This retains low disk loading, removes the loop's unvalidated pitch/camber transition, and saves roughly 2.6 g including guard geometry. Include the 90 mm two-blade in the equal-thrust comparison: its lower BPF may help tone perception, but the model needs higher rpm and cannot establish which is quieter. Do not promote serrations or the toroidal to flight until they beat the conventional at equal installed thrust, electrical power and measurement uncertainty. A thinner formed cambered sheet on a supported root is worth testing after the printable baseline; its stiffness, balance and reverse polar are not yet known.

Updated **model-only** operating points, not guaranteed hardware output:

| Prop | Thrust | rpm | Shaft power | Re at 0.75R | BPF | A correction at BPF |
|---|---:|---:|---:|---:|---:|---:|
| 90 mm, 3 blades | 3 gf | 3,281 | 74.7 mW | 6,137 | 164 Hz | −13.0 dB |
| 90 mm, 2 blades | 3 gf | 3,779 | 77.6 mW | 7,056 | 126 Hz | −16.1 dB |
| 100 mm, 3 blades | 6 gf | 3,745 | 185.6 mW | 8,649 | 187 Hz | −11.5 dB |
| 100 mm, 3 blades | 11 gf | 5,050 | 451.9 mW | 11,665 | 253 Hz | −8.6 dB |

**Drive:** For the first instrumented stand, the actual 1S BETAFPV 1102 + AGFRC XR-4A is a procureable baseline, using a verified native BLHeli_S reversing configuration. It is **not yet my quiet-flight endorsement**. Do not flash AM32 onto that hardware, and do not assume the Bluejay 3D caveat is irrelevant. For the intended quiet vehicle, my preferred development target is a **≤3 g, 4–6k KV brushless winding with a genuine 1S reversing sinusoidal/FOC drive**, current/RPM control and measured zero-crossing behavior; DRV8311 is electrically suitable for a custom inverter. The motor winding, board, position feedback and firmware have not been procured or weighed. This recommendation therefore remains a development target, not a fictional off-the-shelf 0.6 g ESC. If it cannot be met within the mass reserve, reconsider an efficient one-way pusher layout or envelope size before adding four heavy motors.

At 3 gf the three-blade model needs about **0.218 mN m shaft torque**. An ideal 18k KV torque constant is `60/(2πKV)=0.000531 N m/A`, implying roughly **0.41 A torque-producing current** even though battery current can be much smaller at low duty. A 4k KV winding gives about **0.091 A** for the same ideal torque, but different resistance/copper/iron losses mean this is motivation for testing, not an efficiency prediction. Keep the vertical prop's efficient direction pushing down; first solve the impinging jet and dock force budget.

**Revised dry-mass and lift budget:** film remains 19 g/m² [E]; density/volume corrections do not change the actual envelope volume. Ballast is removable trim, not permanent payload. Gas mass is already subtracted in the lift columns and must not be subtracted twice.

| Item | Reviewed original | Corrected drawing default | Recommended conventional baseline |
|---|---:|---:|---:|
| Envelope, assumed coated film | 38.42 g [D/C, incorrect tag] | 38.42 g [E/C] | 38.42 g [E/C] |
| Four props | 6.97 g [C, disconnected geometry] | 8.04 g [C] | 5.54 g [C] |
| Waist hoop | 2.66 g [C] | 2.83 g [C] | 2.83 g [C] |
| Arms and guards | 3.55 g [C] | 3.67 g [C] | 3.58 g [C] |
| All other listed hardware | unchanged | unchanged | unchanged |
| **Dry mass before ballast** | **164.43 g** | **165.78 g** | **163.19 g** |
| **Net before ballast, 0.90 g/L** | **12.01 g** | **10.66 g** | **13.25 g** |
| **Net before ballast, 0.95 g/L** | **21.81 g** | **20.47 g** | **23.05 g** |
| Ballast for +3 g, 0.90 / 0.95 g/L | 9.01 / 18.81 g | **7.66 / 17.47 g** | **10.25 / 20.05 g** |

Reserve an additional **8 g [E] beyond the current wiring/misc allowances** for unresolved electrical/attachment details and manufacturing growth. That puts the recommended conventional baseline near **171.2 g**, leaving only **about 5.2 g before ballast** at 0.90 g/L and **about 2.2 g removable ballast** at +3 g trim. This reserve is proposed here, not silently added to the CAD as nonexistent parts. Four 5.6 g motors would add **11.24 g** over the present 2.79 g motors, consuming more than that reserve; with them even the conventional baseline would miss +3 g trim at the conservative lift value before further growth.

The 2000 mAh assumption gives **7.4 Wh nominal, 6.29 Wh at 85% usable**: 2.2 W → 172 min, 2.8 W → 135 min, 4.0 W → 94 min. These are conditional energy divisions. Validate the complete 1S system at the actual cutoff and return-to-dock reserve. I would proceed with the film coupon and one complete prop/drive/guard stand now; I would not commit to a two-hour, self-docking, 35 dBA robot until those measurements close the remaining budgets.
