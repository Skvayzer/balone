# Flight test in MuJoCo (Mk4, layout L5)

_Phase 3. `eng/sim/fly.py` on `eng/sim/buoy_mk4.xml`. Ideal-state, dry-mass demo: ellipsoid drag and velocity-dependent fluid terms, but no acceleration added inertia or enclosed-gas inertia. Buoyancy is applied at CB each step. Four ideal force actuators, about 6.1 gf ring / 7.1 gf vertical forward limits, PID + pseudo-inverse allocation._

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

