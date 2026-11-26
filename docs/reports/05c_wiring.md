# Wiring and power

_Phase 5c. `analysis/wiring.py` -> `outputs/drawings/mk4_wiring.pdf`._

## Power budget (1S, nominal 3.7 V)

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

## Decisions in the schematic

* **Everything on the battery rail.** WS2812B-2020 runs from 3.5 V, 1S ESCs and 1.7 g servos are 1S parts, the XIAO regulates its own 3.3 V. No boost converter in the air. Consequence: **flight cutoff 3.6 V**, so the LEDs never see less than 3.5 V after wire drop; that forfeits ~10 % of the cell's capacity. Verify the exact WS2812B-2020 revision's minimum Vdd on receipt.
* **Pin table above - no shared GPIOs.** The earlier draft put the LED data and the I2S DIN on the same GPIO1 (D0 = A0 on the XIAO). The two fin servos move to a PCA9632 4-channel I2C PWM chip (0.8 g with wires), which frees two GPIOs; the SD interface is disabled because it shares GPIO7-9 with I2S; D10 is kept as the battery ADC. Camera and PDM mic use the Sense board's own fixed pins.
* **Charging at 500 mA from a 1 A dock supply**, not 1 A from 500 mA: TP4056 R_prog = 2.4 k. Dissipation (5 - 3.7) V x 0.5 A = 0.65 W on a module mounted on the tray floor with air around it. A 2000 mAh cell charges in about 4.5 h - overnight on the dock. The TP4056 terminates on current, so the robot enters a **dock state** (motors off, face dim, radio idle: under 40 mA) while charging; a P-MOSFET load-share circuit (3 parts, ~0.3 g) keeps the system fed from the dock during that state. Dock leads are 26 AWG (0.2 ohm round trip at 1.6 m).
* **Protected cell + fuse.** The pouch is ordered with its protection PCB (over-discharge at 3.0 V, over-current); a 2 A polyfuse sits on the battery lead. The XIAO's own 100 mA charger is left unconnected to the dock path.
* **ESCs in BLHeli_S 3D (reversing) mode**, DShot from the ESP32-S3 RMT peripheral (4 channels). Centre throttle = stop. Reverse thrust and reversal time are measured on the bench, not assumed.
* **LED matrix fed from both ends** with 26 AWG so the far pixels do not brown out; data through a 470 R resistor; decoupling per the chosen revision's datasheet.
* **Wire gauge**: 32 AWG for signals and motors (0.1 A), 26 AWG for the battery to the LED rail, the ESC group and the dock. Total loom about 4.5 g (in the mass table).

