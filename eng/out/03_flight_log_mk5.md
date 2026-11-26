# Flight test in MuJoCo (Mk5, layout L5)

_Phase 3. `eng/sim/fly.py` on `eng/sim/buoy_mk5.xml`. Ideal-state, dry-mass demo: ellipsoid drag and velocity-dependent fluid terms, but no acceleration added inertia or enclosed-gas inertia. Buoyancy is applied at CB each step. Four ideal force actuators, about 6.1 gf ring / 7.1 gf vertical forward limits, PID + pseudo-inverse allocation._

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

