# Balone Mk4 - engineering report

_Assembled by `analysis/report.py` from the generated sections; re-run after any parameter change. Drawings: `outputs/drawings/` (GA, parts, gore DXF/PDF, wiring). Renders: `outputs/renders/v4_*`. Video: `docs/reports/03_flight_test.mp4`._

## Contents

1. 1. Components and weights
2. 2. Bill of materials with sources and prices
3. 3. Flight physics and the control layout
4. 4. Propeller sizing (BEMT)
5. 5. Propeller candidates to print and test
6. 6. Bench test that decides the propeller
7. 7. Closed-loop flight test in MuJoCo
8. 8. Which simulator and why
9. 9. Envelope gore pattern
10. 10. Wiring and power budget
11. 11. Pixel-face harness
12. 12. Build sequence, firmware, test plan
13. 13. Hot-air alternative (2026-10-11 proposal): feasibility and comparison
14. 14. Mk5: parts assembly (Mk3-style dome + dish, hex bay), masses, buoyancy, trim
15. 15. Mk5 flight test in MuJoCo


---

## 1. Components and weights

The mass table, every line tagged with where the number comes from, and the buoyancy, trim and clearance checks computed from the Mk4 model.

```
==============================================================================
BALONE Mk4 (flyable) - model check
==============================================================================

WHERE EVERY GRAM COMES FROM
------------------------------------------------------------------------------
  [D] datasheet  [L] retail listing  [C] computed from dimensions x density  [E] estimate

  Envelope film     40.04 g  [E/C]  1.83 m2 x 19.0 g/m2 x 1.15 seams (mpet_12um_hs)
  Visor backing      6.87 g  [C  ]  1041 cm2 of 2 mm Depron
  Visor film         7.28 g  [C  ]  1041 cm2 of 50 um smoked PET
  Face LEDs          1.01 g  [C  ]  112 x WS2812B-2020 at 9 mg
  Face harness       4.40 g  [C/E]  34 AWG grid + connectors
  Fins (2)           8.12 g  [C  ]  25 um film over a 1 mm carbon spar
  Fin servos (2)     3.40 g  [D  ]  AGF C017CLS, 1.7 g each
  Waist ring         2.89 g  [C  ]  1.31 m of 1 mm carbon + collar
  Gondola tray       4.95 g  [C  ]  192 x 130 x 62, 3 mm XPS + film
  Motors (4)        11.16 g  [D  ]  BetaFPV 1102, 2.79 g each
  Props (4)          5.54 g  [C  ]  printed baseline 90 mm x3 + 100 mm vertical, CAD volume x PLA
  ESCs (4)           2.40 g  [L  ]  AGFRC Mini 4A BLHeli_S, 0.6 g each
  Arms + guards      3.78 g  [C  ]  1 mm carbon rod at 1.22 g/m
  Board              6.00 g  [L  ]  XIAO ESP32-S3 Sense + camera
  Battery           40.00 g  [L  ]  EEMB LP103454 1S 2000 mAh
  Charger            1.60 g  [L  ]  TP4056 Type-C 1 A
  IMU + ToF          1.60 g  [L/D]  ICM-42688 breakout + Pololu VL53L1X
  Amp + speaker      4.20 g  [D/L]  Adafruit MAX98357A + 30 mm driver
  Wiring             4.50 g  [C  ]  32 / 26 AWG silicone loom
  Dock plate         2.20 g  [C  ]  XPS disc, copper tape, steel shim
  Misc               4.00 g  [E  ]  glue, tape, reinforcement patches
  Reserve            8.00 g  [E  ]  design reserve for unresolved electrical/attachment details
------------------------------------------------------------------------------
  Flying mass      173.93 g   (model total 173.93 g)
  With ballast     187.93 g
  Of which still estimated [E]: 56.4 g
  Mk3 was 161.3 g flying at 904 mm wide; Mk4 is 174 g at 780 mm

  Envelope film options (same geometry):
    mpet_12um_hs        19.0 g/m2 -> envelope  40.0 g, flying  173.9 g, net at 0.90/0.95 g/L: +13.8 / +24.3 g
    mpet_pe_laminate    36.0 g/m2 -> envelope  75.9 g, flying  209.8 g, net at 0.90/0.95 g/L: -22.0 / -11.6 g

BUOYANCY
------------------------------------------------------------------------------
  Envelope volume            208.6 L   (a sphere of this volume would be 0.74 m)
  Of which the torso lobe     84.4 L   - gas instead of a printed fairing
  Gross lift                 187.8 - 198.2 g  (He 0.90-0.95 g/L)
  Net before ballast          13.8 - 24.3 g
  Ballast modelled            14.0 g
  Net buoyancy                -0.2 - 10.3 g   [target +3 g]
  Ballast window for +3 g  10.8 g (poor He) to 21.3 g (pure He)

TRIM AND STABILITY
------------------------------------------------------------------------------
  Centre of mass           x=  +0.00  y=  -0.15  z=-210.22 mm
  Centre of buoyancy       z= +35.13 mm (envelope volume centroid)
  Righting lever (CB-CoM)    245.4 mm   - the battery sits on the gondola floor to keep it long
  Hang attitude               0.00 deg nose down
  PASS: CoM on the vertical axis through the centre of buoyancy

PROPULSION (three 90 mm props, tilted 0 deg below horizontal)
------------------------------------------------------------------------------
  envelope frontal area 0.438 m2; Cd=0.55 [E], appendages excluded
  cruise 0.3 m/s   drag  1.33 gf   worst motor  0.89 gf   static induced vel 0.75 m/s
  cruise 0.5 m/s   drag  3.70 gf   worst motor  2.46 gf   static induced vel 1.26 m/s
  tip speed at 3000 rpm      14.1 m/s
  Mk1 46 mm at 30000 rpm   72.3 m/s; tip speeds alone do not predict dBA
  stopping all four props removes propulsion noise but also position/height hold

CLEARANCES
------------------------------------------------------------------------------
  prop_0     -> envelope skin   45.5 mm   ok
  prop_1     -> envelope skin   45.5 mm   ok
  prop_2     -> envelope skin   45.5 mm   ok
  prop_3     -> envelope skin   83.6 mm   ok
  prop tip to guard ring     8.0 mm
  PASS: propeller clearances
  Skin-distance check only; guard sweep, motor mounts and flexible skin need build checks

RUNTIME (assumed loads; 1S 2000 mAh = 7.4 Wh, 85 percent usable)
------------------------------------------------------------------------------
  quiet hover, face idle               172 min at 2.2 W
  talking, face animating              135 min at 2.8 W
  all four props working                94 min at 4.0 W

OVERALL
------------------------------------------------------------------------------
  bounding box  X  -390.7 ..   390.7
                Y  -478.2 ..   478.2
                Z  -489.1 ..   393.6
  head lobe 780 wide, envelope 817 tall, 196 bodies
  pixel face 16 x 7 at 25 mm = 400 x 175 mm

```


---

## 2. Bill of materials with sources and prices

_Phase 4. Prices are what listings showed in October 2026 and will drift; masses
are the ones the mass budget uses - weigh every part on arrival and update
`cad/mk4/params.py`. "AE" = AliExpress, "TB" = Taobao (usually cheaper, needs an
agent outside China), "LCSC" = LCSC/JLC for components._

### Flight hardware

| # | part | spec to order | qty | mass each | est. price | where | notes |
|---|---|---|---|---|---|---|---|
| 1 | Brushless motor | **1102, 18 000-24 000 KV, 1.5 mm shaft** (BetaFPV / Happymodel / CADDX C16 class) | 4 (+2 spare) | 2.79 g [D] | $4-7 ea | AE "1102 brushless motor 1S" | High KV is unavoidable at this size; we run it at 15-25 % throttle. Alternative: 1104 4300 KV at 5.6 g if the 1102 cogs at low rpm |
| 2 | ESC | **1S 4-5 A single ESC, BLHeli_S** (AGFRC Mini 4A / Motive XR-4A class), bidirectional capable | 4 (+1) | 0.5 g + leads = 0.6 g [L] | $3-6 ea | AE / Amazon "1S 4A micro ESC BLHeli_S" | Flash Bluejay/AM32 for 48 kHz PWM and sine startup - the quiet settings. A 4-in-1 1S 5A AIO (~3 g) is the fallback |
| 3 | Propellers | printed from `outputs/props/`; **also buy** 2 sets of 3-inch 3-blade toroidal props as a bench comparison | - | 1.22 baseline / 1.85 toroidal / 1.42 vertical [C]; Gemfan 3016 = 1.18 [D] | $8-15 / set | AE "toroidal propeller 3 inch" | Printed ones need balancing |
| 4 | Battery | **1S 2000 mAh LiPo pouch, 103454 class, with protection PCB, JST-PH** (EEMB LP103454: 1900 mAh min, 4 A max) | 1 (+1) | 40 g [D] | $8-12 | AE / TB | Usable energy to the 3.6 V cutoff to be measured |
| 5 | Charger | TP4056 Type-C module with protection, **R_prog set to 500 mA** | 1 | 1.6 g [L] | $0.5 | AE | 0.65 W dissipation on the tray floor; 4.5 h charge; robot in dock state while charging |
| 6 | Controller | **Seeed XIAO ESP32-S3 Sense** (camera + PDM mic expansion) | 1 | 6 g with camera [L] | $14 | Seeed / AE | 8 MB PSRAM for MJPEG streaming |
| 7 | IMU | **ICM-42688-P breakout, 10 mm square** (or LSM6DS3TR-C) | 1 | 1.0 g [L] | $3-5 | AE "ICM-42688 module" | SPI or I2C; I2C is fine at 100 Hz |
| 8 | Height sensor | **VL53L1X** carrier, Pololu-style minimal board | 1 | 0.5 g [D] + wires | $4-6 | AE "VL53L1X module" | Points down; 4 m range covers a room |
| 9 | Face LEDs | **WS2812B-2020**, 2 x 2 mm, reel | 112 (+20) | 9 mg [C] | $0.06-0.09 ea (LCSC C965555) | LCSC | Hand-soldered onto a 34 AWG grid; see 05b. Buy 150 |
| 10 | Audio amp | Adafruit 3006 MAX98357A I2S breakout | 1 | 1.2 g [D] | $2-4 | AE / Adafruit | 3.2 W class D; runs from the cell |
| 11 | Speaker | 30 mm, 8 ohm, 1 W, thin frame | 1 | 3 g [L] | $1-2 | AE | Facing forward in the gondola |
| 12 | Fin servos | **1.7 g digital micro servo** (AGF C017CLS / BM5320S class), JST-SH | 2 | 1.7 g [D] | $4-11 ea | AE "1.7g micro servo" | 1S-tolerant versions exist; check the voltage line |
| 12b | Servo PWM | **PCA9632** 4-channel I2C PWM/LED driver on a tiny breakout | 1 | 0.8 g [E] | $1-2 | AE / LCSC | Frees two GPIOs; the XIAO has 11, the design needs 12 |
| 12c | Load share + fuse | P-MOSFET + Schottky + 2 A polyfuse | 1 set | 0.5 g [E] | $1 | LCSC | Dock power path while the cell charges |
| 13 | Wire | 32 AWG silicone (signals, motors); 26 AWG (battery rails); 34 AWG enamelled (LED grid) | 10 m / 2 m / 20 m | - | $5 total | AE | |
| 14 | Connectors | JST-PH 2.0 (battery), JST-SH 1.0 (servos, sensors) | kit | - | $3 | AE | |

### Structure

| # | part | spec | qty | mass | est. price | where | notes |
|---|---|---|---|---|---|---|---|
| 15 | Envelope film | **heat-seal-COATED 12 um metallized PET** (Celplast CEL-MET class; 热封镀铝PET), 1.2 m wide | 3 m (2.4 m2 needed) | 19 g/m2 [D] | $10-25 | Alibaba / TB | NOT the PET/PE laminate (36 g/m2): it does not float at this size. Ask for the heat-seal coating explicitly and test coupons |
| 16 | Impulse sealer | 300 mm, 2-5 mm element, adjustable | 1 | - | $20-35 | AE "impulse sealer 300mm" | Sealing 11 m of seam by hand-iron is not realistic |
| 17 | Balloon valve | self-sealing foil-balloon valve strips | 3 | 0.3 g | $2 / 10 | AE / TB | Heat-seal one into the bottom cap |
| 18 | Foam | **3 mm XPS model foam (Depron-class)**, 500 x 700 | 2 sheets | 99-120 g/m2 [D] | $3-6 ea | AE "3mm XPS foam board model aircraft" / HobbyKing | Avoid paper-faced KT board: 3x heavier |
| 19 | Film, visor | 50 um smoked / grey-tinted PET sheet | A3 | 70 g/m2 | $3 | AE "tinted PET sheet 0.05mm" | |
| 20 | Film, fins + gondola fairing | 25 um clear PET or iridescent film | 1 m | 35 g/m2 | $3 | AE | |
| 21 | Carbon rod | **1.0 mm pultruded carbon rod, 1000 mm** | 10 | 1.22 g/m [C] | $1-2 ea | AE "1mm carbon fiber rod 1000mm" | Waist ring (1.2 m, scarfed), 4 arms, 4 guard rings, fin spars |
| 22 | Carbon tube | 2 mm OD x 1 mm ID, 1000 mm | 2 | - | $2 ea | AE | Arm roots and ring joiners |
| 23 | Dock contacts | copper tape 10 mm; 0.1 mm steel shim | roll / 1 | - | $3 | AE | Pad + ring on the top cap |
| 24 | Ballast | 2 mm brass beads | 50 g | - | $2 | AE | In a small film pouch on the tray floor |
| 25 | Adhesives | UHU Por (foam), 3M 9080 double-sided tape, 10 mm polyester tape (seam fins) | - | - | $10 | | |

### Ceiling dock (mass does not matter)

| # | part | spec | qty | est. price | notes |
|---|---|---|---|---|---|
| 26 | Dish | 3D print from `outputs/stl/mk4_ceiling_dock.stl` | 1 | - | 150 dia x 26 deep |
| 27 | Pogo pins | spring-loaded 2-pin magnetic connector set, or 4 single pogo pins + ring | 1 set | $3-6 | 1 centre pin (+5 V), 3 ring pins (GND) |
| 28 | Magnet | small neodymium disc, 6-8 mm | 1 | $1 | **Centering aid only, <= 2 gf measured net** with the pogo springs: buoyancy (+3 g) holds the robot against the dish. Release = buoyancy + magnet must stay under the 6 gf vertical thrust. Shim with tape to the measured value |
| 29 | Supply | USB-C 5 V, **1 A** | 1 | $5 | 500 mA charge + dock-state load |

### Bench kit

Kitchen scale 0.1 g, bench supply or a 1S cell with an ammeter, servo tester,
phone SPL app, USB microphone (optional), 3D printer (PLA/PETG, 0.4 nozzle).

**Flight hardware total about $110-150; structure and tools about $70-100;
dock $15.** Weigh everything on arrival and overwrite `PARTS` in `cad/mk4/params.py`.
Dry mass 174 g (incl. an explicit 8 g [E] reserve) against 188 g of lift at 0.90 g/L
helium (11 g of ballast window) and 198 g at 0.95; head 780 mm, 209 L. Mass tags: [D] datasheet, [L] listing, [C] computed from dimensions x density.
### Cost totals (October 2026 listings; spares as listed)

| group | low | high | notes |
|---|---|---|---|
| Flight hardware (lines 1-14, incl. 2 spare motors, 1 spare ESC, 1 spare cell) | $115 | $190 | the XIAO ($14) and two batteries ($16-24) are the only items over $10 |
| Structure and consumables (15, 17-25) | $55 | $85 | film $10-25, carbon $14-24, foam $6-12, adhesives $10 |
| Tools, one-off (16 + filament, servo tester) | $25 | $40 | impulse sealer is the only real tool; a 0.1 g scale if you lack one adds ~$10 |
| Ceiling dock (26-29) | $11 | $14 | printed dish, pogo pins, magnet, 5 V 1 A supply |
| **Helium** (not a BOM line) | $30 | $80 | 209 L per fill + weekly top-ups. Party "balloon gas" tanks are often 80-90 % helium - that is the difference between 0.90 and 0.95 g/L in the lift table. A rented cylinder of balloon-grade (>= 97 %) helium is the right source |
| Shipping from China | $10 | $30 | |
| **First complete robot** | **~$250** | **~$440** | |
| Second robot (tools and helium supply in hand) | ~$170 | ~$280 | |

Not included: a USB microphone for the bench (~$15, optional), and the open development
item from the review - if the stock 1S ESCs cannot reverse quietly at ~5 % duty, a custom
sinusoidal 1S driver (DRV8311-class) is roughly $30-60 of boards and parts for four motors.


---

## 3. Flight physics and the control layout

_Phase 1 of the engineering pass. Generated by `analysis/phys.py` from the Mk4 geometry._

### 1. Lift budget

Envelope: 209 L, 1.83 m2 film, head radius 390 mm.

| Helium purity | lift / L | gross lift | net before ballast |
|---|---|---|---|
| 100 % | 1.038 g/L | 216.5 g | +42.5 g |
| 97 % | 1.006 g/L | 210.0 g | +36.0 g |
| 95 % | 0.986 g/L | 205.6 g | +31.7 g |
| 90 % | 0.934 g/L | 194.8 g | +20.9 g |

Purity is the helium mole/volume fraction, with air as the contaminant. These values assume 20 C, 1013 hPa and negligible overpressure. Use the measured fill purity/volume; budget to the configured conservative 0.90 g/L and trim ballast on the day.

#### Temperature and pressure

Two regimes, and the envelope has to be deliberately placed in one of them:

* **Slack (zero-pressure) envelope** - gas expands with the room, air density falls in step, and lift `m_He (M_air/M_He - 1)` does not change. Room temperature and weather cancel out for constant composition and equal gas/air temperature, until a volume limit is reached. The envelope sags when cold.
* **Taut (superpressure) envelope** - volume is fixed, so a 4 K room swing changes lift by about +/-3.4 g (warming reduces lift), and a 10 hPa weather change by +/-2.5 g.
* **Superheat** (lamp or sun warming the gas above room air) adds 0.86 g of lift per kelvin only while the gas can expand at ambient pressure. At fixed volume and sealed gas mass, gas-only heating changes lift by zero and raises pressure about 346 Pa/K.

Just-taut filling has little expansion reserve. Establish allowable pressure and temperature range from seam tests; a thruster cannot relieve overpressure.

#### Helium loss

Assumed [E], not a film specification: 0.8 %/day loss of lift in a slack, shrinking envelope, about 1.6 g/day. Helium loss, air ingress and seam/valve leaks need separate measurements. A taut envelope can initially lose gas mass without losing volume. Log temperature, pressure, dimensions and net lift over 72 h before setting a top-up schedule.

### 2. Drag, thrust and response

Envelope frontal area 0.438 m2; Cd 0.55 [E], excluding appendages. Dry mass 173.9 g; at +3 g trim the total airborne mass is 248.2 g including gas and ballast. Equivalent-sphere added mass 126 g gives a provisional horizontal effective mass of 374 g. The two-lobe body needs a measured/tensor model; this is not a yaw inertia or an all-axis result.

| speed | drag | note |
|---|---|---|
| 0.15 m/s | 0.33 gf | slow drift |
| 0.30 m/s | 1.33 gf | typical HVAC draft / indoor cruise |
| 0.50 m/s | 3.70 gf | brisk cruise |
| 0.80 m/s | 9.46 gf | upper limit near people |

Holding station in a 0.3 m/s draft needs 1.33 gf for this envelope-only drag estimate. For constant thrust from rest, `v = vt*tanh(F*t/(m*vt))`; terminal speed is approached asymptotically.

| thrust | 0 to 0.5 m/s | terminal speed | time to 63 % of terminal |
|---|---|---|---|
| 0.5 gf | unreachable | 0.18 m/s | 10.4 s |
| 1.5 gf | unreachable | 0.32 m/s | 6.0 s |
| 3.0 gf | unreachable | 0.45 m/s | 4.2 s |
| 5.0 gf | 5.7 s | 0.58 m/s | 3.3 s |

A 0.5 m/s draft requires 3.70 gf; with 25 % reserve the provisional requirement is 4.62 gf in every horizontal direction at zero yaw torque. Verify simultaneous yaw/translation under measured asymmetric forward/reverse limits.

#### Vertical and yaw

* Vertical: +3 gf trim + 5 gf magnet requires **more than 8 gf down** to unlatch, or more than 11 gf with +3 gf thermal allowance, before acceleration margin. Measure the dock's net retention including pogo springs. A 7 gf prop cannot meet that load; reduce retention or resize after testing. Reverse 65 % of 7 gf is only 4.55 gf up (plus buoyancy), not 6 gf actuator authority.
* Yaw: a rest-to-rest 90 deg turn in 3 s with I_z ~ 7.8 g m2 [E] needs 5.4 mN m - about 2.0 gf tangential on a 0.28 m arm, before rotational drag. This uses `M = 4*I*angle/time**2` with acceleration then braking. Axisymmetric potential flow does not add yaw inertia just because it adds translational mass.

#### Pendulum

CB above CoM gives passive restoring stiffness `K = B*h`; the small-angle period is `2*pi*sqrt(I_eff/(B*h))`. Use consistent gas-inclusive mass, CoM and roll/pitch inertia, including fluid coupling. A point-pendulum estimate does not establish the asserted 1.1 s mode. Measure free decay and forced response; filter commands and monitor tilt before deciding whether passive stability alone suffices.

### 3. Can it go anywhere?  Thruster-layout controllability

Roll and pitch are held by the pendulum, so the controller has to command four things: Fx, Fy, Fz and yaw torque Mz. Each fixed propeller is one input. The table gives, for each layout, the rank of the allocation matrix, its condition number (lower = inputs pull in more independent directions), and the largest *pure* force or torque achievable on each axis with every other axis held at zero, for 3 gf per motor, bidirectional ESCs.

| layout | motors | rank | cond | Fx | Fy | Fz up | Fz down | Mz |
|---|---|---|---|---|---|---|---|---|
| L1  Mk3 / first Mk4 drawing: 3 radial, tilted 20 | 3 | 3 | inf | 4.2 gf | 4.9 gf | 3.1 gf | 3.1 gf | -0.0 mN m |
| L2  3 tilted 20 + toed 35, + 1 vertical | 4 | 4 | 1.8 | 4.7 gf | 4.2 gf | 3.0 gf | 3.0 gf | 13.2 mN m |
| L3  classic blimp: 2 pushers + vertical + lateral | 4 | 4 | 2.6 | 6.0 gf | 3.0 gf | 3.0 gf | 3.0 gf | 15.3 mN m |
| L4  quad: 4 at 90, tilted 20, same toe 30 | 4 | 3 | inf | 5.8 gf | 5.8 gf | -0.0 gf | -0.0 gf | -0.0 mN m |
| L4b quad: 4 at 90, tilted 20, alternating toe | 4 | 4 | 3.7 | 2.9 gf | 10.9 gf | 4.1 gf | 4.1 gf | 15.7 mN m |
| L5  omni: 3 tangential horizontal + 1 vertical | 4 | 4 | 1.7 | 5.2 gf | 4.5 gf | 3.0 gf | 3.0 gf | 24.1 mN m |
| L6  3 tangential-toed 45, tilted 25 (no 4th) | 3 | 3 | inf | 4.2 gf | 4.2 gf | -0.0 gf | -0.0 gf | -0.0 mN m |

Reading the table:

* **L1, the layout first drawn for Mk3 and Mk4, cannot yaw at all.** Radial thrust lines pass through the vertical axis, so no combination of the three produces a torque. It can climb/descend without translating with equal commands. Three motors give three degrees of freedom; we need four.
* L6 shows that toeing the three props buys yaw but still leaves one axis coupled - rank 3 with three inputs, whatever the angles.
* **A fourth actuator is required.** Of the four-motor layouts, the omni arrangement (L5: three horizontal props mounted tangentially on the waist ring at 120 deg, plus one vertical prop under the gondola) has a well-conditioned allocation: horizontal force and yaw come from the ring, vertical from the fourth, with no coupling and no wasted thrust in the tilt. L3, the classic blimp layout, is almost as good and keeps the propellers further from each other's wake.
* The symmetric quad (L4) is a trap: with every prop toed the same way, 'all four together' produces climb *and* yaw at once, so one of them is lost - rank 3 from four motors. Alternating the toe (L4b) fixes it, but every axis then spends thrust fighting the tilt.

**Decision: L5.** Three tangential propellers on the waist ring at 120 deg (each pointing along the ring, alternating sense is *not* needed - any direction is reachable because the ESCs reverse), and one vertical propeller on the gondola floor pushing down, bidirectional. Bench-size the props for the drag and dock loads above; the symmetric 3 gf table is a layout comparison only. The waist ring hides them under the lobe, so the silhouette stays Snowball's.

Mixing: `u = B^+ w` with saturation handled by scaling the horizontal pair and the yaw demand together; the vertical axis is decoupled and runs its own loop. The simulation in Phase 3 uses exactly this.

### 4. Requirements that fall out of this

| requirement | value |
|---|---|
| Net buoyancy at rest | +3 g, trimmed with ballast after filling |
| Helium | measure purity; conservative design lift 0.90 g/L |
| Envelope | verified heat-sealable coated film; qualify pressure, leakage and fill reserve |
| Horizontal authority | at least 1.25 * measured drag at 0.5 m/s, every heading; see dynamics |
| Vertical authority | > 8 gf down nominal dock load; > 11 gf with thermal allowance, or reduce retention |
| Yaw authority | >= 5.45 mN m before drag for 90 deg rest-to-rest in 3 s at I_z=0.0078 [E] |
| Actuators | 4 propellers: 3 tangential on the waist ring, 1 vertical under the gondola |
| Per-prop thrust | measure both directions; 65 % reverse is an assumption, not a prop specification |
| Vertical prop sense | efficient direction pushes DOWN (prop blows up): holding altitude at +3 g trim already needs 3 gf down, descent needs 6; climbing is free |
| Noise | <= 35 dBA at 1 m for the complete installed drive; motor-off listening permits drift |
| Loop rate | 50 Hz local control starting point; validate sensor latency, reversal and pendulum modes |
| Sensing | IMU (yaw rate, pendulum), barometer or downward ToF (height), camera on the server (position) |
| Runtime | >= 2 h hovering with the face on |


---

## 4. Propeller sizing (BEMT)

_Phase 2a. Generated by `analysis/bemt.py`. Thin cambered-plate aerodynamics at low Reynolds number, Prandtl tip loss. Polars are uncalibrated [E]. Noise columns are separate scaling proxies, not a validated ranking or predicted dBA. Power is shaft power, excluding motor/ESC losses. The bench test decides._

### 3 gf per propeller

| D mm | blades | rpm | tip m/s | power mW | Re 0.75R | FM | BPF Hz | A-wt at BPF | broadband rel dB | tonal rel dB |
|---|---|---|---|---|---|---|---|---|---|---|
| 60 | 2 | 8502 | 26.7 | 116 | 7k | 0.53 | 283 | -8 dB | +14.7 | +9.4 |
| 60 | 3 | 7382 | 23.2 | 112 | 6k | 0.55 | 369 | -5 dB | +13.4 | +9.1 |
| 60 | 4 | 6740 | 21.2 | 111 | 6k | 0.55 | 449 | -4 dB | +12.6 | +8.9 |
| 60 | 5 | 6317 | 19.8 | 111 | 5k | 0.55 | 526 | -3 dB | +12.2 | +8.8 |
| 60 | 6 | 6011 | 18.9 | 111 | 5k | 0.55 | 601 | -2 dB | +11.9 | +8.7 |
| 70 | 2 | 6246 | 22.9 | 100 | 7k | 0.53 | 208 | -10 dB | +12.7 | +3.8 |
| 70 | 3 | 5423 | 19.9 | 96 | 6k | 0.55 | 271 | -8 dB | +11.4 | +3.8 |
| 70 | 4 | 4952 | 18.2 | 95 | 6k | 0.55 | 330 | -6 dB | +10.6 | +3.9 |
| 70 | 5 | 4641 | 17.0 | 95 | 5k | 0.55 | 387 | -5 dB | +10.2 | +4.0 |
| 70 | 6 | 4416 | 16.2 | 95 | 5k | 0.55 | 442 | -4 dB | +9.9 | +4.1 |
| 80 | 2 | 4782 | 20.0 | 87 | 7k | 0.53 | 159 | -13 dB | +10.9 | -1.4 |
| 80 | 3 | 4152 | 17.4 | 84 | 6k | 0.55 | 208 | -10 dB | +9.6 | -1.0 |
| 80 | 4 | 3791 | 15.9 | 83 | 6k | 0.55 | 253 | -9 dB | +8.9 | -0.7 |
| 80 | 5 | 3553 | 14.9 | 83 | 5k | 0.55 | 296 | -7 dB | +8.5 | -0.4 |
| 80 | 6 | 3381 | 14.2 | 83 | 5k | 0.55 | 338 | -6 dB | +8.2 | -0.2 |
| 90 | 2 | 3779 | 17.8 | 78 | 7k | 0.53 | 126 | -16 dB | +9.4 | -6.2 |
| 90 | 3 | 3281 | 15.5 | 75 | 6k | 0.55 | 164 | -13 dB | +8.1 | -5.6 |
| 90 | 4 | 2996 | 14.1 | 74 | 6k | 0.55 | 200 | -11 dB | +7.4 | -5.0 |
| 90 | 5 | 2807 | 13.2 | 74 | 5k | 0.55 | 234 | -9 dB | +6.9 | -4.6 |
| 90 | 6 | 2672 | 12.6 | 74 | 5k | 0.55 | 267 | -8 dB | +6.6 | -4.2 |
| 100 | 2 | 3061 | 16.0 | 70 | 7k | 0.53 | 102 | -19 dB | +8.0 | -10.8 |
| 100 | 3 | 2657 | 13.9 | 67 | 6k | 0.55 | 133 | -15 dB | +6.7 | -9.9 |
| 100 | 4 | 2427 | 12.7 | 66 | 6k | 0.55 | 162 | -13 dB | +6.0 | -9.1 |
| 100 | 5 | 2274 | 11.9 | 66 | 5k | 0.55 | 190 | -11 dB | +5.6 | -8.5 |
| 100 | 6 | 2164 | 11.3 | 67 | 5k | 0.55 | 216 | -10 dB | +5.3 | -8.1 |
| 120 | 2 | 2125 | 13.4 | 58 | 7k | 0.53 | 71 | -24 dB | +5.6 | -19.4 |
| 120 | 3 | 1845 | 11.6 | 56 | 6k | 0.55 | 92 | -20 dB | +4.3 | -17.9 |
| 120 | 4 | 1685 | 10.6 | 55 | 6k | 0.55 | 112 | -18 dB | +3.6 | -16.7 |
| 120 | 5 | 1579 | 9.9 | 55 | 5k | 0.55 | 132 | -16 dB | +3.2 | -15.9 |
| 120 | 6 | 1503 | 9.4 | 56 | 5k | 0.55 | 150 | -14 dB | +2.9 | -15.1 |

### 6 gf per propeller

| D mm | blades | rpm | tip m/s | power mW | Re 0.75R | FM | BPF Hz | A-wt at BPF | broadband rel dB | tonal rel dB |
|---|---|---|---|---|---|---|---|---|---|---|
| 60 | 2 | 11972 | 37.6 | 322 | 10k | 0.54 | 399 | -5 dB | +22.1 | +24.1 |
| 60 | 3 | 10403 | 32.7 | 309 | 9k | 0.56 | 520 | -3 dB | +20.8 | +23.4 |
| 60 | 4 | 9503 | 29.9 | 305 | 8k | 0.57 | 634 | -2 dB | +20.1 | +23.0 |
| 60 | 5 | 8909 | 28.0 | 304 | 7k | 0.57 | 742 | -1 dB | +19.7 | +22.6 |
| 60 | 6 | 8479 | 26.6 | 306 | 7k | 0.57 | 848 | -1 dB | +19.4 | +22.3 |
| 70 | 2 | 8796 | 32.2 | 276 | 10k | 0.54 | 293 | -7 dB | +20.1 | +18.9 |
| 70 | 3 | 7643 | 28.0 | 265 | 9k | 0.56 | 382 | -5 dB | +18.8 | +18.6 |
| 70 | 4 | 6982 | 25.6 | 262 | 8k | 0.57 | 465 | -4 dB | +18.1 | +18.5 |
| 70 | 5 | 6545 | 24.0 | 261 | 7k | 0.57 | 545 | -3 dB | +17.7 | +18.3 |
| 70 | 6 | 6230 | 22.8 | 262 | 7k | 0.57 | 623 | -2 dB | +17.4 | +18.2 |
| 80 | 2 | 6734 | 28.2 | 241 | 10k | 0.54 | 224 | -10 dB | +18.4 | +14.2 |
| 80 | 3 | 5852 | 24.5 | 232 | 9k | 0.56 | 293 | -7 dB | +17.1 | +14.2 |
| 80 | 4 | 5346 | 22.4 | 229 | 8k | 0.57 | 356 | -6 dB | +16.4 | +14.2 |
| 80 | 5 | 5011 | 21.0 | 228 | 7k | 0.57 | 418 | -4 dB | +15.9 | +14.3 |
| 80 | 6 | 4770 | 20.0 | 229 | 7k | 0.57 | 477 | -4 dB | +15.6 | +14.3 |
| 90 | 2 | 5321 | 25.1 | 214 | 10k | 0.54 | 177 | -12 dB | +16.8 | +9.7 |
| 90 | 3 | 4624 | 21.8 | 206 | 9k | 0.56 | 231 | -9 dB | +15.5 | +10.0 |
| 90 | 4 | 4224 | 19.9 | 203 | 8k | 0.57 | 282 | -8 dB | +14.8 | +10.2 |
| 90 | 5 | 3959 | 18.7 | 203 | 7k | 0.57 | 330 | -6 dB | +14.4 | +10.4 |
| 90 | 6 | 3769 | 17.8 | 204 | 7k | 0.57 | 377 | -5 dB | +14.1 | +10.6 |
| 100 | 2 | 4310 | 22.6 | 193 | 10k | 0.54 | 144 | -14 dB | +15.5 | +5.5 |
| 100 | 3 | 3745 | 19.6 | 186 | 9k | 0.56 | 187 | -12 dB | +14.2 | +6.0 |
| 100 | 4 | 3421 | 17.9 | 183 | 8k | 0.57 | 228 | -10 dB | +13.5 | +6.4 |
| 100 | 5 | 3207 | 16.8 | 183 | 7k | 0.57 | 267 | -8 dB | +13.0 | +6.8 |
| 100 | 6 | 3053 | 16.0 | 183 | 7k | 0.57 | 305 | -7 dB | +12.7 | +7.1 |
| 120 | 2 | 2993 | 18.8 | 161 | 10k | 0.54 | 100 | -19 dB | +13.1 | -2.4 |
| 120 | 3 | 2601 | 16.3 | 155 | 9k | 0.56 | 130 | -16 dB | +11.8 | -1.3 |
| 120 | 4 | 2376 | 14.9 | 153 | 8k | 0.57 | 158 | -13 dB | +11.1 | -0.5 |
| 120 | 5 | 2227 | 14.0 | 152 | 7k | 0.57 | 186 | -12 dB | +10.6 | +0.1 |
| 120 | 6 | 2120 | 13.3 | 153 | 7k | 0.57 | 212 | -10 dB | +10.4 | +0.6 |

### What the sweep says

* Larger diameter reduces disk loading and modelled tip speed. A V^5 sound-power law gives 50*log10(V2/V1), but its applicability and blade-area factor are unverified here. Do not treat differences as measured noise savings.
* Read Re and FM from the table: these blades operate around Re 5-10 k, below many published propeller polar datasets. The 0.8 mm printed plate, roughness, blunt edges, stall and reverse operation need measurements.
* BPF = blades*rpm/60. A-weighting at that single frequency says nothing about higher harmonics, broadband sound or motor commutation. Measure the complete spectrum and equal-thrust electrical power.
* Electrical power is shaft power divided by motor/ESC efficiency plus idle losses. Those losses can dominate at very low duty; endurance is unproven.

### Design point

Three ring props: **90 mm, 3 blades, cambered-plate sections (4 % camber), chord 28 % R at the root tapering to 13 % R, geometric pitch 0.42 D** - 3 gf at about 3281 rpm (15.5 m/s tip, 75 mW, Re 6 k), 6 gf peak at about 4624 rpm. Vertical prop: **100 mm, 3 blades**, same sections - 6 gf at about 3745 rpm (19.6 m/s tip). Candidate shapes to print and test against that baseline are in `outputs/props/` (see 02b).

The model uses straight lifting elements and omits swirl, hub loss and installed inflow. CAD rounded tips and structural roots also differ. It cannot certify toroidal geometry or the assumed 65 % reverse thrust.


---

## 5. Propeller candidates to print and test

_Phase 2b. Generated by `analysis/props.py` into `outputs/props/`. Conventional blades approximate the BEMT family; toroidal performance is unmodelled. Masses include structural roots. One connected solid is required before export._

| file | what it tests | size mm | printed mass |
|---|---|---|---|
| `prop_90_3b_baseline.stl` | control: plain cambered-plate 3-blade | 70 x 79 x 7.6 | 1.33 g |
| `prop_90_3b_serrated.stl` | owl-wing leading-edge serrations, 2.2 mm x 6 mm pitch | 70 x 79 x 7.6 | 1.40 g |
| `prop_90_toroidal.stl` | two closed-loop blades, 62 deg span, 7 mm endpoint drop; variable branch spacing | 92 x 31 x 13.0 | 2.16 g |
| `prop_100_3b_vertical.stl` | vertical-axis prop, 6 gf class | 78 x 88 x 8.2 | 1.56 g |
| `prop_90_2b_slow.stl` | 2-blade: compare blade-passing frequency and noise at equal thrust | 90 x 15 x 7.6 | 1.01 g |

Printing starting point: 0.1 mm layers, 100 % infill, 2 perimeters. Inspect each sliced geometry for unsupported spans; the toroidal loop needs its own orientation/support trial. Weigh and balance every print, inspect root strength, and qualify retention and overspeed on a guarded stand. Bore is 1.5 mm; verify the fitted shaft and hub dimensions.

What each one is for:

* **Baseline** sets the reference the others must beat at *equal thrust*, not equal rpm.
* **Serrated** tests an unvalidated leading-edge modification. No dB benefit is established for this geometry and Reynolds number.
* **Toroidal** targets the tip vortex and the blade-passing tone. The MIT Lincoln Lab 2022 technology highlight reports a quieter commercial-drone prototype, not a validated 90 mm / 3 gf design. This loop's pitch, camber orientation and element spacing require redesign/measurement; see 07_codex_review.md.
* **2-blade** tests the A-weighting argument from 02a: fewer blades at a lower blade-passing frequency.
* **100 mm vertical** is the fourth actuator; same family, bigger.


---

## 6. Bench test that decides the propeller

_Phase 2c. This is the experiment that decides the propeller; the BEMT sweep
and the scaling laws only rank candidates. Budget: one evening, a kitchen scale,
a phone, and the printed props in `outputs/props/`._

### Rig

```
        prop (thrust UP)
          |
        motor on a 20 cm carbon rod
          |
     3D-printed foot ---- kitchen scale (0.1 g or better)
```

Motor points **up** so the prop blows upward and pushes the rig **down** onto the
scale: reading = thrust in grams, directly. Keep the prop at least 2 diameters
above the scale pan and anything else, or you measure ground effect, not thrust.
Tare with the motor stopped.

* Power: bench supply at 3.8 V (a 1S cell under load), current meter in line.
* Drive: the ESC you intend to fly (see below), throttle from a servo tester or
  the XIAO. Record rpm with an optical tachometer app (phone flash + camera, or
  a strobe) or ESC telemetry if it has it.
* Sound: phone on a tripod **1.0 m** from the hub, perpendicular to the axis,
  in the quietest room you have, at night. Use an SPL-meter app set to **dBA,
  slow**. Note the room's background level first; anything within 6 dB of it is
  below the measurement floor. If you can, also record 10 s of WAV with a USB
  mic for `bench_analyze.py` (spectrum, blade-passing tone).

### Matrix

For **each** prop file, at thrusts of **1, 2, 3, 5 gf** (set by throttle, read
on the scale):

| prop | thrust gf | throttle % | rpm | current mA | dBA @1 m | notes |
|---|---|---|---|---|---|---|
| baseline 90-3 | 1 / 2 / 3 / 5 | | | | | |
| serrated 90-3 | | | | | | |
| toroidal 90 | | | | | | |
| 2-blade 90 | | | | | | |
| vertical 100-3 | 2 / 4 / 6 | | | | | |
| (bought) 3" toroidal 3-blade | | | | | | AliExpress listing, 76 mm - a useful second datapoint |

Compare rows **at equal thrust**, never at equal throttle. Repeat the baseline
at the end of the session: if it has moved by more than 1 dB, the room or the
battery has changed and the session is suspect.

Then with the winning prop:

* **Drive comparison**: same prop, same 3 gf, three ESC settings - BLHeli_S
  default; BLHeli_S/Bluejay with PWM frequency at 48 kHz and *sine* startup
  where available; and if you build one, SimpleFOC on a DRV8313 (true
  sinusoidal). The difference you hear at low throttle is commutation noise,
  not aerodynamics.
* **Balance**: measure dBA with the prop as printed, then after balancing (sand
  the heavy tip until it stops on the shaft at a random angle). Expect 2-4 dB.
* **Four together**: all four on a stand at their cruise thrusts, 1 m. This is
  the number that has to be **<= 35 dBA**.

### What decides

1. The prop with the lowest dBA at 3 gf wins, provided it gets to 5 gf within
   the motor's current limit.
2. If the toroidal is within 1 dB of the best conventional, prefer the
   conventional - simpler to print, easier to balance.
3. If nothing meets 35 dBA with four running, the next lever is diameter (go
   to 110 mm ring props - the waist ring has room) before any blade trickery.

### Reading the spectrum

`python analysis/bench_analyze.py recording.wav --rpm 3300 --blades 3` prints
the A-weighted level (relative, unless you pass `--cal` from a known source),
and marks the blade-passing frequency and its harmonics on a spectrum plot.
A tall spike at BPF = balance or blade-to-blade asymmetry; a broad hump in
1-4 kHz = trailing-edge noise (chord/Reynolds problem); whine at 10-20 kHz
with a 1S ESC = PWM commutation (drive problem).


---

## 7. Closed-loop flight test in MuJoCo

_Phase 3. `sim/fly.py` on `sim/mk4.xml`. Ideal-state, dry-mass demo: ellipsoid drag and velocity-dependent fluid terms, but no acceleration added inertia or enclosed-gas inertia. Buoyancy is applied at CB each step. Four ideal force actuators, about 6.1 gf ring / 7.1 gf vertical forward limits, PID + pseudo-inverse allocation._

| manoeuvre | result |
|---|---|
| climb 1 m | within 5 cm: 6.5 s |
| descend 1.2 m | within 5 cm: 11.2 s; peak descent rate 0.24 m/s with the vertical prop at 6.1 gf down |
| forward 2 m | within 10 cm: 10.1 s |
| sideways 1 m | within 10 cm: 6.5 s |
| yaw 90 deg | within 5 deg: 4.0 s |
| 0.4 m/s gust for 12 s | max position error 49 cm, ring thrust peaked at 3.8 gf |
| pendulum | hull tilt never exceeded 1.9 deg |
| dock approach | at motors-off the robot was 0.01 m from the dock axis (dish radius 75 mm) and rose 0.35 m into it |
| motors off | drifted up 0.35 m in 26 s on +3 g buoyancy toward the ceiling (head top 2.66 m, ceiling 2.68); no capture, magnet, contacts or charging model |

In this model, +3 g trim makes the unpowered robot rise toward the ceiling; dock acquisition is not modelled. Holding altitude already takes 3 gf of *downward* thrust from the vertical prop, and descending takes more, so the vertical prop is mounted with its efficient (cambered) direction pushing DOWN; climbing uses its weaker reverse (65 %) plus the free 3 g of buoyancy.

Gust position gate (0.30 m): **FAIL** (0.49 m maximum error). This is a controllability demonstration, not a validated physical flight or docking test.

What this sim does not yet include: sensor noise and latency (IMU/ToF/camera), motor spin-up lag (~50 ms), prop reversal dead-band, and envelope flexing. None of them have been shown harmless; validate their effects before flight.


---

## 8. Which simulator and why

_Phase 3 side-note. The question was whether to model the robot in Isaac Sim,
MuJoCo, mjlab, or something drone-specific._

A balloon robot is an unusual vehicle for every drone simulator: it is
buoyant, it is dominated by added mass and drag rather than by thrust, it has no
attitude control, and it bumps into ceilings and people. What matters is a
rigid-body engine with (1) a fluid model that includes **added mass** and
quadratic drag, (2) a way to apply **buoyancy at a point that is not the centre
of mass**, (3) contacts, and (4) a scripting loop we can put a controller in.
Rendering fidelity and GPU scale matter later, for perception and learning, not
for the control-layout question.

| | fluid / added mass | buoyancy | contacts | runs on this Mac | drone tooling | verdict |
|---|---|---|---|---|---|---|
| **MuJoCo 3.x** (Python) | built-in ellipsoid fluid model: added mass, viscous + quadratic drag, lift | no - one line of `xfrc_applied` per step | yes | yes, CPU, headless | none needed | **use now** - `sim/` |
| **mjlab / MuJoCo Warp** | same physics, thousands of copies on a GPU | same workaround | yes | needs CUDA GPU | RL-first | later, for learning a controller under sensor noise and envelope-shape randomisation |
| **Isaac Sim / Isaac Lab** | PhysX: no fluid model; drag must be scripted | scripted | yes | needs RTX GPU, Linux/Windows | yes (Pegasus, quadrotor examples) | not for this: the physics we care about is the part it lacks |
| **Gazebo + PX4 SITL** | LiftDrag plugin (wings), no added mass; buoyancy plugin exists | plugin | yes | heavy on macOS | full autopilot stack | only if we adopt PX4 as the flight controller - overkill for a 4-motor blimp with no attitude loop |
| **JSBSim** | best aerodynamics: full buoyant-forces model for aerostats, gas temperature, valves, ballonets | native | no | yes | none | worth a look for the *envelope* physics (superheat, valve, pressure) - not for control with contacts |
| **gym-pybullet-drones, Flightmare, AirSim** | quadrotor-specific thrust models | no | yes | mixed | yes | wrong vehicle |

### What the MuJoCo model is

`sim/mk4.xml`: the hull as a head sphere plus a torso ellipsoid with
`fluidshape="ellipsoid"`, so MuJoCo supplies drag and added mass from the
geometry; mass and inertia from the Mk4 CAD; four `general` actuators on sites
whose z-axes are the thrust lines (the L5 layout), in newtons, bidirectional;
buoyancy applied at the centre of buoyancy each step; wind through
`model.opt.wind` for gusts; floor and ceiling as contacts. The controller in
`fly.py` is the one we would run on the robot: outer PID per axis in the world
frame, pseudo-inverse allocation to the four motors, feed-forward of the
buoyancy bias, slew limiting so a step does not ring the pendulum.

Two things to verify against the bench, not the manual:

* MuJoCo's added mass for the sphere comes out around 20 g, where potential
  flow says 100 g. Either way the conclusions stand (the gust case is drag-, not
  inertia-limited), but the acceleration numbers will shift; measure the real
  robot's step response and set `fluidcoef` to match.
* The ellipsoid model's lift term can produce spurious side force on a
  spinning hull. We yaw slowly, so it is negligible here; switch it off
  (`fluidcoef` 4th entry = 0) if the yaw test misbehaves.

### When to move up

* **mjlab** when we want a learned controller: domain-randomise envelope
  volume (fill level, temperature), motor gains and sensor latency across a
  few thousand parallel balloons. The MuJoCo XML carries over unchanged.
* **JSBSim** if the lift-test data shows envelope thermodynamics matter more
  than expected (sunlit rooms).
* **Isaac Sim** only for camera-based perception training with the real room
  geometry - and then only the camera, with MuJoCo still doing the flying.


---

## 9. Envelope gore pattern

_Phase 5a. `analysis/gores.py` -> `outputs/drawings/mk4_gore.dxf` (1:1, layers CUT_LINE / SEAL_LINE) and `mk4_gore.pdf`._

* 12 gores, each 1186 mm long and 204 mm at the widest, 8 mm seam allowance each side.
* Polar caps: two 106 mm cut discs with 90 mm seal diameter (the gore seal ends are cut off at 24 mm width; a pointed tip never seals cleanly). The top cap carries the dock plate, the bottom cap the gondola patch and the fill valve.
* Film: 12 x 0.171 m2 = 2.06 m2 of gore plus caps and 20 % area waste -> **2.5 m2** minimum. This is not a rectangular-roll cutting plan; allow additional nesting waste.
* Seams: 15.0 m of impulse seal in total. On a 300 mm sealer that is about 54 overlapping strokes; mark the seal line with the dashed layer.
* Sealing: use the actual coating supplier's seal-face, temperature, dwell and pressure window, then test offcuts. Bare metallized PET is not a heat-sealable stack. The PDF is a scaled preview; use the DXF for cut lines including end allowances/caps.
* Seam geometry: fin seams (both allowances together, folded to one side and taped with 10 mm polyester tape) - the fins are the visible seam lines on the renders.
* Valve: one self-sealing foil-balloon valve strip (as in 18-inch party balloons) heat-sealed into the bottom cap before the cap goes on.


---

## 10. Wiring and power budget

_Phase 5c. `analysis/wiring.py` -> `outputs/drawings/mk4_wiring.pdf`._

### Power budget (1S, nominal 3.7 V)

| load | peak A | typical A |
|---|---|---|
| XIAO ESP32-S3 + Wi-Fi streaming camera | 0.25 | 0.10 |
| PDM mic, I2S amp idle | 0.02 | 0.02 |
| Speaker, talking (peaks 0.5 W) | 0.15 | 0.03 |
| Pixel face, ~20 % lit at 15 % brightness | 0.20 | 0.12 |
| 4 x ESC + motor, cruise (3 gf each; ~0.3 W shaft + losses) | 0.25 | 0.12 |
| 4 x ESC + motor, peak (6 gf each) | 0.80 | 0.00 |
| 2 fin servos, moving | 0.20 | 0.01 |
| IMU + ToF | 0.02 | 0.02 |
| **total** | **1.89 A** | **0.42 A = 1.6 W** |

A 2000 mAh pouch rated 1-2 C delivers 1.9 A peak without sag; typical draw 1.6 W gives 4.0 h. The earlier runtime table assumed 2.2-2.8 W and still holds.

### Decisions in the schematic

* **Everything on the battery rail.** WS2812B-2020 runs from 3.5 V, 1S ESCs and 1.7 g servos are 1S parts, the XIAO regulates its own 3.3 V. No boost converter in the air. Consequence: **flight cutoff 3.6 V**, so the LEDs never see less than 3.5 V after wire drop; that forfeits ~10 % of the cell's capacity. Verify the exact WS2812B-2020 revision's minimum Vdd on receipt.
* **Pin table above - no shared GPIOs.** The earlier draft put the LED data and the I2S DIN on the same GPIO1 (D0 = A0 on the XIAO). The two fin servos move to a PCA9632 4-channel I2C PWM chip (0.8 g with wires), which frees two GPIOs; the SD interface is disabled because it shares GPIO7-9 with I2S; D10 is kept as the battery ADC. Camera and PDM mic use the Sense board's own fixed pins.
* **Charging at 500 mA from a 1 A dock supply**, not 1 A from 500 mA: TP4056 R_prog = 2.4 k. Dissipation (5 - 3.7) V x 0.5 A = 0.65 W on a module mounted on the tray floor with air around it. A 2000 mAh cell charges in about 4.5 h - overnight on the dock. The TP4056 terminates on current, so the robot enters a **dock state** (motors off, face dim, radio idle: under 40 mA) while charging; a P-MOSFET load-share circuit (3 parts, ~0.3 g) keeps the system fed from the dock during that state. Dock leads are 26 AWG (0.2 ohm round trip at 1.6 m).
* **Protected cell + fuse.** The pouch is ordered with its protection PCB (over-discharge at 3.0 V, over-current); a 2 A polyfuse sits on the battery lead. The XIAO's own 100 mA charger is left unconnected to the dock path.
* **ESCs in BLHeli_S 3D (reversing) mode**, DShot from the ESP32-S3 RMT peripheral (4 channels). Centre throttle = stop. Reverse thrust and reversal time are measured on the bench, not assumed.
* **LED matrix fed from both ends** with 26 AWG so the far pixels do not brown out; data through a 470 R resistor; decoupling per the chosen revision's datasheet.
* **Wire gauge**: 32 AWG for signals and motors (0.1 A), 26 AWG for the battery to the LED rail, the ESC group and the dock. Total loom about 4.5 g (in the mass table).


---

## 11. Pixel-face harness

_Phase 5b note. At a 25 mm pitch a cut LED strip is 2.8 m long and ~40 g; the
harness below is about 6 g._

* **Backing**: 2 mm XPS from `mk4_pixel_backing.stl` (curved to the head), 16 x 7
  holes of 3 mm on the 25 mm grid, drilled with a heated tube.
* **Bus**: 34 AWG enamelled wire. Two horizontal bus wires per row (VDD, GND)
  laid in shallow score lines; 26 AWG feeders from the battery at *both* ends
  of the matrix.
* **LEDs**: WS2812B-2020, face down into each hole, legs up; VDD and GND legs
  soldered to the row buses, DOUT -> next DIN in a snake (row 0 left-to-right,
  row 1 right-to-left ...). 1 nF across VDD/GND every 8th LED. Data in through a
  470 R resistor at the first LED.
* **Diffusion**: the 2 mm backing and the 50 um smoked film 3 mm in front turn each
  LED into a soft 19 mm dot; nothing else is needed.
* **Test as you go**: every row, before the next, with a 5 V bench supply and a
  rainbow sketch. A dead LED mid-chain kills everything after it.
* **Mass**: 112 x 8 mg + 20 m x 0.2 g/m + solder/caps/connector ~ 6 g.


---

## 12. Build sequence, firmware, test plan

_Phase 6. Each step has a pass criterion; do not start the next until it passes._

### A. Envelope (weekend 1)

1. **Film test coupons.** Seal 10 strips at 140/150/160/170 C, 1.0/1.5 s. Pull-test by
   hand; the film should tear before the seam peels. Record the setting.
2. **Cut 12 gores** from `drawings/mk4_gore.dxf` (project it 1:1 onto the film, or
   plot the PDF tiled). Mark the SEAL_LINE. Cut the 2 polar caps from the DXF (106 mm cut,
   90 mm seal circle). **First make one gore-pair coupon and a small 6-gore air bladder**:
   the inflated shape, not the pattern, decides the silhouette and the volume.
3. **Seal gore to gore**, fin seams, 8 mm, one at a time, checking the seal line
   stays on the mark - a 2 mm drift per seam is 24 mm round the equator. Leave the
   last seam open 300 mm.
4. **Caps and fittings**: valve strip into the bottom cap; caps on; close the last seam.
   The dock-plate wires run **outside** the envelope along a seam fin (26 AWG): nothing
   penetrates the gas volume.
5. **Air leak test**: fill with air to just taut, submerge-free - paint seams
   with soapy water, mark bubbles, re-seal. Leave 24 h; it should still be taut.
6. **Lift test** (the calibration that everything depends on): fill with helium
   until just taut, hang on a 0.01 g scale with a known 150 g weight. Compute
   lift per litre; record room temperature, pressure and the envelope's dimensions;
   repeat after 24 h and 72 h for the loss rate. Use an anchor heavier than the gross lift
   (300 g) and subtract tare; derive lift from tether force + envelope dry mass.
   **Pass: >= 0.92 g/L and <= 2 %/day.** Enter the number in
   `cad/mk4/params.py` (`helium_g_per_l`).

### B. Propellers and motors (evening 1-2)

7. Print all five props; balance. Bench per `02c_bench_test.md`. **Pass: one
   prop reaches 3 gf under 120 mA and 5 gf under 250 mA; four running at 3 gf
   measure <= 35 dBA at 1 m.** If not, print the 110 mm variant.
8. Configure the ESCs' native BLHeli_S 3D (reversing) mode - do not flash AM32 onto
   BLHeli_S hardware; Bluejay's own notes caution against 3D mode. Measure, from 3.4 to
   4.2 V: minimum sustained thrust, idle current, 100 reversals, reversal time, current
   peaks, temperature, and the audio spectrum. Record forward AND reverse thrust vs rpm.
   **Pass: reverse thrust >= 60 % of forward at the same |rpm|; reversal < 300 ms.**
   If the 18 000 KV 1102 cogs or whines at the ~5 % duty this needs, the alternative is
   a 4-6 kKV winding on a sinusoidal 1S driver (DRV8311-class) - a development item.

### C. Face (evening 2-3)

9. Build the 16 x 7 harness per `05b_led_harness.md` on the pixel backing.
   Test every pixel with the expression set. **Pass: all 112 light, 0.2 A at the
   idle expression, no flicker at the end of the data chain.**
10. Form the visor over `mk4_visor_former.stl`: 2 mm XPS heated gently to drape,
    then the smoked film bonded on with 3M 9080. Trial-fit to the envelope.

### D. Airframe (weekend 2)

11. Waist ring: scarf the 1.16 m rod, add the three sockets, collar; glue to the
    envelope waist with UHU Por in 60 mm dabs (not a continuous bead - the film
    must still move).
12. Arms + guards + motors + ESCs; plug into the sockets; route 32 AWG along
    the ring and down one torso seam fin to the gondola.
13. Gondola tray: battery, TP4056, XIAO, IMU, ToF, amp, speaker; shroud. Tape
    to the bottom cap at 4 corners (3M 9080 on a 40 x 40 reinforcement patch).
14. Vertical prop on its arm **behind the gondola**, disc 35 mm clear of the tray so the
    jet does not hit it - mounted so its forward (cambered) direction blows upward and
    pushes the robot down; reverse is for climbing, which buoyancy already does. **Measure
    installed net force on the complete hanging assembly** (step 7 measured an isolated
    prop). Fins and servos. Visor and face.
15. **Weigh the complete robot deflated** (envelope + everything, no gas).
    **Pass: <= 176 g dry** (173.9 g modelled incl. an 8 g reserve). Every gram over comes
    out of the 10.8 g ballast window at 0.90 g/L.

### E. Trim and first flights (weekend 2-3)

16. Fill. Add ballast beads in the pouch until the robot hangs still, then
    remove until it rises at about 0.1 m/s - that is +3 g. Note the ballast.
17. **Hang test**: it should hang level within 2 deg. If nose-down, slide the
    battery aft in the tray (every 10 mm is about 0.4 deg).
18. **Pendulum test**: push the gondola 10 cm sideways; time 5 swings. Expect
    about 1.1 s per swing and a decay to half in ~4 swings. Enter the measured
    added mass into the simulator (`fluidcoef`) from the period.
19. **Tethered**: 3 m of thread to a weight. Manual control from the web page:
    up, down, each horizontal direction, yaw each way. **Pass: all four axes
    respond in the commanded direction; descends at >= 0.25 m/s on full vertical
    thrust and climbs at >= 0.15 m/s; with motors off it rises, never sinks.**
20. **Free flight, closed loop**: hold position in the middle of the room for
    2 min with the door closed, then with the HVAC on. **Pass: drift < 0.3 m.**
    Then the waypoint sequence from `03_flight_log.md`.
21. **Docking**: fly to the approach point under the dish (camera + fiducial on the
    dock), motors off, it rises the last 0.5 m and the dish centres it; charging starts
    (TP4056 LED) and the robot enters the dock state. The magnet is a **centering aid of
    <= 2 gf measured net** (pogo springs oppose it): buoyancy holds the robot against the
    dish by itself. Undock: vertical prop down at 6 gf must beat buoyancy (3) + magnet (2)
    + margin. **Pass: 10 for 10 captures from the approach point; releases at <= 5.5 gf
    measured.** Shim the magnet with tape until it does.
22. **Endurance**: idle face + hover hold until the cell reaches **3.6 V** (LED Vdd
    floor). Target >= 2 h; log DC Wh. Then the listening test: speech intelligibility at
    2 m with the vertical prop holding altitude, since a +3 g robot cannot stop every motor
    for long without rising.

### Firmware outline (ESP32-S3, Arduino or ESP-IDF)

| task | rate | notes |
|---|---|---|
| sensor read | 100 Hz | ICM-42688 over I2C (yaw rate, pendulum angle), VL53L1X height at 50 Hz |
| control | 50 Hz | outer PID per axis as `sim/fly.py`, re-tuned on the real plant; conditional (anti-windup) integrators on z and xy; command slew; `u = B+ w`; reversal state machine (stop, wait, spin up); outputs to 4 ESCs via RMT DShot |
| position source | 5-10 Hz | metric position from the server camera against a known reference (fiducials on the dock and one wall); timestamped, fused with IMU dead reckoning and ToF height (short mode <1.3 m at 50 Hz, long mode 30 Hz) |
| face | 30 Hz | expression bitmaps from `cad/mk3/model.py` EXPRESSIONS, tweened; RMT-driven WS2812 |
| audio | stream | PDM mic -> server, server TTS -> I2S amp; **props to zero while the mic is open** |
| link | - | WebSocket to the home server; failsafe: no packet for 1 s -> all motors zero (it floats, it does not fall) |
| energy | 1 Hz | cell voltage on D10; at 3.7 V go to the dock; at 3.6 V motors off, face dim (LED Vdd floor); dock state while charging |
| trim | 0.1 Hz | the z-integrator's steady value *is* the buoyancy error: log it, and raise a warning when it exceeds 2 g (time to top up) |

### What is still an estimate until measured

Helium purity and loss rate (step 6), prop noise (step 7), the real added mass
(step 18), motor current at 3 gf, and every part mass. Each has a slot in
`cad/mk4/params.py`; the checks and the simulator re-run from them.


---

## 13. Hot-air alternative (2026-10-11 proposal): feasibility and comparison

_Generated by `analysis/hot_air.py`. Same physics style as the Mk4 memo; air at 20 C, 1.204 kg/m3._

Proposal: a 0.78 m sphere (248 L, 1.91 m2 of skin) or a 0.63 m cube (250 L, 2.38 m2), air heated by battery, hanging from the ceiling at rest, 0.5 N of buoyancy at 80 C, everything in 50 g.

### 1. The lift numbers in the proposal are right

| inside air | lift per litre | 0.78 m sphere | 1 m3 |
|---|---|---|---|
| 60 C | 0.145 g/L | 36 g | 145 g |
| 80 C | 0.205 g/L | 51 g | 205 g |
| 100 C | 0.258 g/L | 64 g | 258 g |
| 120 C | 0.306 g/L | 76 g | 306 g |

At 80 C the 0.78 m sphere lifts **51 g**, which is the proposal's 0.5 N. Helium in the same sphere lifts **236 g** at 0.95 g/L - 4.6x more, for zero power.

### 2. What is missing: the power to stay hot

Heat leaves through the skin by convection inside, and convection plus radiation outside. Natural-convection coefficients ~3-4 W/m2K each side; radiation depends on the skin's emissivity (clear PET ~0.9, metallized ~0.05).

| inside | skin | steady loss, clear PET | steady loss, metallized | lift |
|---|---|---|---|---|
| 60 C | 32 / 39 C | **177 W** | **119 W** | 36 g |
| 80 C | 38 / 49 C | **289 W** | **198 W** | 51 g |
| 100 C | 44 / 58 C | **411 W** | **283 W** | 64 g |

Holding 80 C inside a 0.78 m sphere takes **198-289 W continuously** - the original spec's 'roughly 300 W' was right. A 1S cell at 4 V would have to deliver 49-72 A.

### 3. 'Heat only when flying, charge at the dock' - the proposal's answer

The air inside weighs 299 g; warming it 60 K needs **18.0 kJ (5.01 Wh)** before a single watt of skin loss. During a heat-up at 198-289 W of loss the heater must deliver several hundred watts just to gain on the leak.

| battery (whole 50 g budget) | energy | heat-up | then hovers for |
|---|---|---|---|
| 15 g LiPo | 3.8 Wh = 14 kJ | **no** | 0 s |
| 30 g LiPo | 7.5 Wh = 27 kJ | **no** | 0 s |
| 50 g LiPo | 12.5 Wh = 45 kJ | yes | 91 s |

And once the heater stops, the air cools with a time constant of about **91 s** (air heat capacity / loss per kelvin): buoyancy is half gone in 63 s. A balloon heated at the dock from mains power gets a one-minute flight.

Heating from the dock also has to warm 0.3 kg of air through the skin or a vent, and the robot cannot leave until it is buoyant - so the 'charge at rest' idea gives a vehicle that is tethered to the ceiling by physics for all but ~1 min at a time.

### 4. The 50 g budget

| item | mass |
|---|---|
| skin, 12 um PET at 16.7 g/m2 x 1.91 m2 (no seams) | 32 g |
| battery able to supply 200+ W for a heat-up (2S 450 mAh 75C class) | 25-30 g |
| heater wire, fan to circulate, valves | 5-10 g |
| camera, mic, speaker, CPU, LEDs, thrusters | 20-30 g (Mk4: 45 g) |
| **total** | **80-100 g against 51 g of lift** |

The skin alone is two thirds of the lift. 'Thin PET bottle' material (0.2-0.3 mm) would weigh 1 g - ten times the lift. And BoPET's glass transition is ~70-80 C: at 80-100 C a film envelope softens and the heat-seals creep.

### 5. Solenoid valves as thrusters (the Parker C7 on page 8)

The proposal's quiet-propulsion idea is to vent gas through 3.1 g miniature solenoid valves (Parker C7: 7-14 SLPM, 0.5-1.2 W, rated 1.5-10 bar). Thrust from a vent is mass flow times jet speed, and jet speed comes from the pressure behind the valve.

| gas source behind the valve | pressure | jet speed | mass flow (1 mm orifice) | thrust per valve | lasts |
|---|---|---|---|---|---|
| the hot-air envelope itself | 1.6 Pa (that is all a hot-air balloon has) | 1.8 m/s | 0.001 g/s | **0.0003 gf** | - |
| CO2 cartridge at 10 bar after a regulator | 10 bar | ~300 m/s | 0.14 g/s | 4.3 gf | 1.9 min of thrust from 16 g of gas, 45 g of hardware |
| small pump + 3 bar reservoir | 3 bar | ~300 m/s | 0.04 g/s | 1.3 gf | pump + reservoir ~60 g, ~13 W of pump power per valve |

At balloon pressure the jet is worth a few **ten-thousandths of a gram-force** - the envelope has no pressure to give (a hot-air balloon is open-mouthed for a reason). Useful thrust needs a pressurised reservoir, whose hardware alone outweighs the 50 g budget and whose gas lasts minutes, and a choked 300 m/s jet from a 1 mm orifice is a sharp hiss, not silence. Propellers at 3 gf and 12-15 m/s tip speed are the quieter option by a wide margin, and they are 6 g for all four.

### 7. Hybrid: hot air for part of the lift, quiet propellers for the rest, recharged indoors

Question (2026-10-20): keep the hot-air envelope, let the battery heat it for part of the lift and let quiet propellers carry the remainder; the dock can recharge constantly, so short sorties are acceptable.

Propeller lift is costed with momentum theory: P = T^1.5 / sqrt(2 rho A_disc) / FM / eta_motor, with four 200 mm low-disk-loading props (FM 0.5, motor+ESC 0.70) - the quietest practical rotor set for a sub-kilogram indoor vehicle. Battery: LiPo 150 Wh/kg, 15 C continuous (2.25 kW/kg).

| envelope | air temp | hot-air lift | heater power | prop thrust needed | prop power | battery for that power | lifted by the props anyway? |
|---|---|---|---|---|---|---|---|
| 0.9 m, 298 L | cold | 0 g | 0 W | 233 gf | 17.9 W | 20 g | pure multirotor baseline |
| 0.9 m, 298 L | +40 K | 43 g | 123 W | 240 gf | 18.8 W | 63 g | the props carry 240 g incl. the 63 g battery the heater needs |
| 0.9 m, 298 L | +60 K | 61 g | 203 W | 259 gf | 21.1 W | 100 g | the props carry 259 g incl. the 100 g battery the heater needs |
| 0.9 m, 298 L | +80 K | 77 g | 291 W | 284 gf | 24.1 W | 140 g | the props carry 284 g incl. the 140 g battery the heater needs |
| 1.2 m, 905 L | cold | 0 g | 0 W | 285 gf | 24.2 W | 20 g | pure multirotor baseline |
| 1.2 m, 905 L | +40 K | 131 g | 255 W | 265 gf | 21.7 W | 123 g | the props carry 265 g incl. the 123 g battery the heater needs |
| 1.2 m, 905 L | +60 K | 185 g | 422 W | 286 gf | 24.4 W | 198 g | the props carry 286 g incl. the 198 g battery the heater needs |
| 1.2 m, 905 L | +80 K | 234 g | 604 W | 320 gf | 28.9 W | 281 g | the props carry 320 g incl. the 281 g battery the heater needs |

Reading the table: every gram the hot air lifts costs the heater about 3.9 W, while a gram carried by 200 mm propellers costs about 0.072 W. The heater therefore buys lift at roughly 40-60x the price of the propellers, and the battery it takes to feed it weighs more than the lift it produces, so the propellers end up carrying the heater's battery. The hybrid is strictly worse than the same vehicle with the heater switched off.

Constant recharging does not change this. With the heater on, a 1S 2000 mAh pack (7.4 Wh) lasts 129 s at +60 K and must then recharge for ~20 min at 3 C, so the robot would be airborne ~5 % of the time, and each sortie starts with a 18 kJ warm-up that the same pack cannot finish from cold. The props-only vehicle on the same pack flies about 19 min per charge.

What does hold up: (a) helium envelope + propellers (Mk5: lift for free, props for control only, hours per charge); (b) a quiet low-disk-loading multirotor with no envelope at all (about 15 W to hover 250 g on four 200 mm props, ~30 min per charge, but ~45-50 dB(A) at 1 m, not silent, and a 0.9 m 'balloon' shell on it would be dead weight and drag). Hot air is only worth it when the envelope is tens of cubic metres, where skin loss per litre falls with size; indoors at 0.25 m3 it is a heater with a short flight attached.

### 6. Side by side

| | hot air, 0.78 m sphere | Mk4 helium, 0.78 m head (209 L two-lobe) |
|---|---|---|
| lift | 51 g at 80 C | 188-198 g |
| power to stay aloft | 198-289 W | 0 W |
| endurance | ~1 min per heat-up; 'rest' = hanging on the ceiling at room temperature | 2 h+, floats indefinitely |
| skin | 32 g at 12 um, softening at 80 C | 40 g, cold |
| payload room | none (skin + heater battery > lift) | ~130 g of electronics, battery, props, face |
| consumable | none - the real attraction | helium: ~1.5 g/day of top-up, cylinder rental |
| noise | heater fan + propellers | propellers only |
| safety | 80-100 C air and a 200 W resistance heater in a film bag near people | cold, inert |

### Verdict

The lift arithmetic in the proposal is correct; the thermodynamics is not survivable. Warm air at 80 C is worth 0.2 g/L against helium's 0.95, and keeping it warm costs 198-289 W - a hundred times what the robot can carry - while the air cools back in about a minute. The 50 g target cannot even pay for the skin and a battery able to run the heater. The idea only becomes a vehicle at outdoor hot-air-balloon scale, where volume grows faster than skin area and a burner replaces the battery.

What is worth keeping from it: the ceiling dock as the rest state (Mk4 already does this), and the wish for a consumable-free lift. If helium logistics are the real objection, the honest alternatives are a slower helium loss (thicker barrier film, weekly top-up from a rented cylinder) or a hydrogen fill (8 % more lift, cheap, but an indoor flammability question) - not hot air.


---

## 14. Mk5: parts assembly (Mk3-style dome + dish, hex bay), masses, buoyancy, trim

Mk5 keeps the Mk4 physics, electronics and thruster layout and rebuilds the robot as an assembly of real parts: hemisphere head + shallow dish envelope (two film panels sealed at the equator), a symmetric hex bay with a central bore for the vertical prop (which now blows DOWN, so climbing is its efficient direction), three cup-shaped ducted pods on the bay faces, NACA airfoil props (`analysis/props_airfoil.py`), a one-piece face module. Sources: `cad/mk5/model.py`, `cad/mk5/check.py`, `cad/mk5/export.py`, `sim/make_mk5_xml.py`.

```
==============================================================================
BALONE Mk5 (parts assembly) - model check
==============================================================================

MASS AND BUOYANCY
------------------------------------------------------------------------------
  Head radius                451.0 mm (Mk4 390.0)   envelope 253 L, 2.02 m2
  Dry mass (no ballast)      213.4 g   (174 CAD bodies, every gram from a body)
  Ballast modelled            14.0 g
  Gross lift                 227.5 - 240.1 g  (0.90 - 0.95 g/L helium)
  Net, dry                   +14.1 - +26.7 g
  Net, with ballast           +0.1 - +12.7 g
  New printed parts           30.3 g in 16 bodies (the reason R grew)

TRIM AND STABILITY
------------------------------------------------------------------------------
  Centre of mass           x=  +0.83  y=  -0.30  z= -74.62 mm
  Centre of buoyancy       z=+113.72 mm
  Righting lever (CB-CoM)    188.3 mm
  Hang attitude               0.25 deg nose down
  PASS: CoM within 10 mm of the buoyancy axis
  PASS: dry net >= +13 g on 0.90 g/L helium

PARTS CATALOGUE
------------------------------------------------------------------------------
| part | qty | mass g | material | process / source | note |
|---|---|---|---|---|---|
| envelope | 1 | 44.1 | film_blue | heat-sealed 12 um metallized PET | 902 wide x 945 tall two-lobe envelope, 253 L, 2.02 m2 of 12 um PET |
| battery | 1 | 40.0 | metal4 | EEMB LP103454 2000 mAh | 1S 2000 mAh, aft, standing on edge in the annulus |
| duct_pod | 4 | 15.0 | duct | printed PLA, 0.4 mm single-wall bell duct + motor cup on 3 struts | motor bore, 3x M1.4, 4.1 mm arm socket; 1.5 mm tip gap |
| ballast | 1 | 14.0 | gold4 | brass beads | 14 g brass beads at x = -146, trims pitch and buoyancy |
| led_panel | 1 | 13.6 | panel | flex PCB 0.1 mm + 2 mm Depron | carries 112 WS2812B-2020 |
| motor | 4 | 11.2 | metal4 | BetaFPV 1102 brushless | 1102 brushless |
| fin | 2 | 10.5 | film_fin | 25 um film over 1 mm carbon spar | 25 um film over a 1 mm carbon spar |
| visor_lens | 1 | 9.7 | smoked4 | 50 um smoked PET, thermoformed | 50 um smoked PET lens, thermoformed on the former |
| reserve | 1 | 8.0 | foam | design reserve | explicit design reserve [E] |
| gondola | 1 | 7.7 | bay | 3 mm Depron + 25 um film | hex container, central bore is the vertical prop's duct inlet |
| prop | 4 | 6.7 | prop | printed PLA, NACA 4-digit airfoil, swept tip, 1.0 mm bore | press fit on the motor shaft |
| board_xiao | 1 | 6.0 | pcb4 | XIAO ESP32-S3 Sense | XIAO ESP32-S3 Sense, front, camera cable up to the visor |
| bay_socket | 3 | 5.4 | bay_dk | printed PLA socket on the bay | 4.1 mm bore for the carbon arm |
| wiring | 1 | 4.5 | metal4 | 34 AWG loom | loom ring around the bore top |
| visor_frame | 1 | 4.4 | navy | printed TPU, 0.8 mm | bonded over the lens edge |
| misc | 1 | 4.0 | foam | tape, glue | glue, tape, reinforcement patches |
| fin_servo | 2 | 3.4 | metal4 | AGF C017CLS 1.7 g servo | fin servo, taped to the film |
| speaker | 1 | 3.0 | metal4 | 30 mm driver | 30 mm, behind the front grille |
| esc | 4 | 2.4 | pcb4 | AGFRC Mini 4A BLHeli_S | 1S ESC |
| fin_pod | 2 | 2.2 | navy | printed PLA 0.6 mm shell | covers the servo |
| dock_plate | 1 | 2.2 | foam | foam disc + copper tape + shim | foam disc, copper tape, steel shim |
| bay_rib | 3 | 1.8 | bay_dk | printed PLA | three clasp ribs, bay to dish, set the 26 mm inlet gap |
| charger | 1 | 1.6 | pcb4 | TP4056 | TP4056 1 A |
| amp | 1 | 1.2 | pcb4 | MAX98357A |  |
| grille | 1 | 1.0 | grille | printed PLA 1.6 mm | speaker grille, front |
| px | 112 | 1.0 | px_off | printed translucent PETG dot, 0.6 mm | diffuser |
| imu | 1 | 1.0 | pcb4 | ICM-42688 | ICM-42688 |
| arm | 3 | 0.8 | carbon4 | 4 mm carbon tube | 4 mm carbon tube |
| tof | 1 | 0.6 | pcb4 | VL53L1X | VL53L1X, down through a slot |
| nozzle_glow | 1 | 0.3 | nozzle | printed clear PETG ring + 1 LED | styling, vertical pod exit |
| bay_light | 1 | 0.1 | nozzle | 1 LED behind a frosted slot | styling |
| gore_cap | 1 | 0.0 | film_white | printed on the film | colour only |
| gore_rim | 1 | 0.0 | film_dk | printed on the film | colour only |
| gore_dish | 1 | 0.0 | film_dk | printed on the film | colour only |
| camera_lens | 1 | 0.0 | lens4 | OV2640 module | in the chin notch |
| camera_ring | 1 | 0.0 | navy | OV2640 module | in the chin notch |
| fin_spar | 2 | 0.0 | carbon4 | 1 mm carbon rod |  |
| accent | 2 | 0.0 | film_orange | printed PLA 0.4 mm | orange chevrons |
| dock_pad | 1 | 0.0 | gold4 | foam disc + copper tape + shim | +5 V contact |
| dock_ring | 1 | 0.0 | gold4 | foam disc + copper tape + shim | GND ring |
| **total** | 174 | **227.4** | | | |
```


---

## 15. Mk5 flight test in MuJoCo

_Phase 3. `sim/fly.py` on `sim/mk5.xml`. Ideal-state, dry-mass demo: ellipsoid drag and velocity-dependent fluid terms, but no acceleration added inertia or enclosed-gas inertia. Buoyancy is applied at CB each step. Four ideal force actuators, about 6.1 gf ring / 7.1 gf vertical forward limits, PID + pseudo-inverse allocation._

| manoeuvre | result |
|---|---|
| climb 1 m | within 5 cm: not held; final error 7 cm |
| descend 1.2 m | within 5 cm: 9.6 s; peak descent rate 0.20 m/s with the vertical prop at 4.6 gf down (its derated reverse) |
| forward 2 m | within 10 cm: 14.3 s |
| sideways 1 m | within 10 cm: 10.7 s |
| yaw 90 deg | within 5 deg: 4.7 s |
| 0.4 m/s gust for 12 s | max position error 31 cm, ring thrust peaked at 3.8 gf |
| pendulum | hull tilt never exceeded 3.0 deg |
| dock approach | at motors-off the robot was 0.01 m from the dock axis (dish radius 75 mm) and rose 0.46 m into it |
| motors off | drifted up 0.46 m in 26 s on +3 g buoyancy toward the ceiling (head top 2.66 m, ceiling 2.68); no capture, magnet, contacts or charging model |

In this model, +3 g trim makes the unpowered robot rise toward the ceiling; dock acquisition is not modelled. The vertical prop sits in the bay's central bore and blows DOWN (an upward jet would hit the dish film), so its efficient direction pushes the robot UP; holding altitude and descending use its derated reverse (65 %), of which 3 gf go to cancelling the trim lift. Trimming closer to neutral buys descent rate.

Gust position gate (0.30 m): **FAIL** (0.31 m maximum error). This is a controllability demonstration, not a validated physical flight or docking test.

What this sim does not yet include: sensor noise and latency (IMU/ToF/camera), motor spin-up lag (~50 ms), prop reversal dead-band, and envelope flexing. None of them have been shown harmless; validate their effects before flight.
