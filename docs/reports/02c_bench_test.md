# Propeller bench test: thrust and noise

_Phase 2c. This is the experiment that decides the propeller; the BEMT sweep
and the scaling laws only rank candidates. Budget: one evening, a kitchen scale,
a phone, and the printed props in `outputs/props/`._

## Rig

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

## Matrix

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

## What decides

1. The prop with the lowest dBA at 3 gf wins, provided it gets to 5 gf within
   the motor's current limit.
2. If the toroidal is within 1 dB of the best conventional, prefer the
   conventional - simpler to print, easier to balance.
3. If nothing meets 35 dBA with four running, the next lever is diameter (go
   to 110 mm ring props - the waist ring has room) before any blade trickery.

## Reading the spectrum

`python analysis/bench_analyze.py recording.wav --rpm 3300 --blades 3` prints
the A-weighted level (relative, unless you pass `--cal` from a known source),
and marks the blade-passing frequency and its harmonics on a spectrum plot.
A tall spike at BPF = balance or blade-to-blade asymmetry; a broad hump in
1-4 kHz = trailing-edge noise (chord/Reynolds problem); whine at 10-20 kHz
with a 1S ESC = PWM commutation (drive problem).
