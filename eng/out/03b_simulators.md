# Which simulator, and why MuJoCo for now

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
| **MuJoCo 3.x** (Python) | built-in ellipsoid fluid model: added mass, viscous + quadratic drag, lift | no - one line of `xfrc_applied` per step | yes | yes, CPU, headless | none needed | **use now** - `eng/sim/` |
| **mjlab / MuJoCo Warp** | same physics, thousands of copies on a GPU | same workaround | yes | needs CUDA GPU | RL-first | later, for learning a controller under sensor noise and envelope-shape randomisation |
| **Isaac Sim / Isaac Lab** | PhysX: no fluid model; drag must be scripted | scripted | yes | needs RTX GPU, Linux/Windows | yes (Pegasus, quadrotor examples) | not for this: the physics we care about is the part it lacks |
| **Gazebo + PX4 SITL** | LiftDrag plugin (wings), no added mass; buoyancy plugin exists | plugin | yes | heavy on macOS | full autopilot stack | only if we adopt PX4 as the flight controller - overkill for a 4-motor blimp with no attitude loop |
| **JSBSim** | best aerodynamics: full buoyant-forces model for aerostats, gas temperature, valves, ballonets | native | no | yes | none | worth a look for the *envelope* physics (superheat, valve, pressure) - not for control with contacts |
| **gym-pybullet-drones, Flightmare, AirSim** | quadrotor-specific thrust models | no | yes | mixed | yes | wrong vehicle |

## What the MuJoCo model is

`eng/sim/buoy_mk4.xml`: the hull as a head sphere plus a torso ellipsoid with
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

## When to move up

* **mjlab** when we want a learned controller: domain-randomise envelope
  volume (fill level, temperature), motor gains and sensor latency across a
  few thousand parallel balloons. The MuJoCo XML carries over unchanged.
* **JSBSim** if the lift-test data shows envelope thermodynamics matter more
  than expected (sunlit rooms).
* **Isaac Sim** only for camera-based perception training with the real room
  geometry - and then only the camera, with MuJoCo still doing the flying.
