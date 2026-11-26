# Build sequence, firmware outline and test plan

_Phase 6. Each step has a pass criterion; do not start the next until it passes._

## A. Envelope (weekend 1)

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

## B. Propellers and motors (evening 1-2)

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

## C. Face (evening 2-3)

9. Build the 16 x 7 harness per `05b_led_harness.md` on the pixel backing.
   Test every pixel with the expression set. **Pass: all 112 light, 0.2 A at the
   idle expression, no flicker at the end of the data chain.**
10. Form the visor over `mk4_visor_former.stl`: 2 mm XPS heated gently to drape,
    then the smoked film bonded on with 3M 9080. Trial-fit to the envelope.

## D. Airframe (weekend 2)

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

## E. Trim and first flights (weekend 2-3)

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

## Firmware outline (ESP32-S3, Arduino or ESP-IDF)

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

## What is still an estimate until measured

Helium purity and loss rate (step 6), prop noise (step 7), the real added mass
(step 18), motor current at 3 gf, and every part mass. Each has a slot in
`cad/mk4/params.py`; the checks and the simulator re-run from them.
