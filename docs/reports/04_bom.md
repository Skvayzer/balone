# Bill of materials - Mk4, Chinese sourcing

_Phase 4. Prices are what listings showed in October 2026 and will drift; masses
are the ones the mass budget uses - weigh every part on arrival and update
`cad/mk4/params.py`. "AE" = AliExpress, "TB" = Taobao (usually cheaper, needs an
agent outside China), "LCSC" = LCSC/JLC for components._

## Flight hardware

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

## Structure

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

## Ceiling dock (mass does not matter)

| # | part | spec | qty | est. price | notes |
|---|---|---|---|---|---|
| 26 | Dish | 3D print from `outputs/stl/mk4_ceiling_dock.stl` | 1 | - | 150 dia x 26 deep |
| 27 | Pogo pins | spring-loaded 2-pin magnetic connector set, or 4 single pogo pins + ring | 1 set | $3-6 | 1 centre pin (+5 V), 3 ring pins (GND) |
| 28 | Magnet | small neodymium disc, 6-8 mm | 1 | $1 | **Centering aid only, <= 2 gf measured net** with the pogo springs: buoyancy (+3 g) holds the robot against the dish. Release = buoyancy + magnet must stay under the 6 gf vertical thrust. Shim with tape to the measured value |
| 29 | Supply | USB-C 5 V, **1 A** | 1 | $5 | 500 mA charge + dock-state load |

## Bench kit

Kitchen scale 0.1 g, bench supply or a 1S cell with an ammeter, servo tester,
phone SPL app, USB microphone (optional), 3D printer (PLA/PETG, 0.4 nozzle).

**Flight hardware total about $110-150; structure and tools about $70-100;
dock $15.** Weigh everything on arrival and overwrite `PARTS` in `cad/mk4/params.py`.
Dry mass 174 g (incl. an explicit 8 g [E] reserve) against 188 g of lift at 0.90 g/L
helium (11 g of ballast window) and 198 g at 0.95; head 780 mm, 209 L. Mass tags: [D] datasheet, [L] listing, [C] computed from dimensions x density.
## Cost totals (October 2026 listings; spares as listed)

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
