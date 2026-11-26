# Buoy Indoor Balloon Robot - Prototyping Spec

Oct 3, 2026 · @Constantine

## Overview

Buoy Home is a helium-filled indoor balloon robot, about 640 mm wide, that floats around a home, talks with people, and shows emotions on a glowing LED face. At rest it floats up against a ceiling dock and charges; when called, it uses three tiny propellers to move around the room.

Design goals:

- **Light:** total flying mass within the helium lift, with at least 10 g of margin.
- **Friendly:** a soft, jellyfish-like body with a visor face - two glowing pill eyes and a dot-matrix smile - and two small flapping ears.
- **Simple on board:** the balloon carries only a small microcontroller, camera, mic, speaker, LEDs and motors. Speech, conversation and navigation run on a phone or home server over Wi-Fi.
- **Self-charging:** a slightly positive buoyancy lifts it to the ceiling dock on its own.

This doc is the build spec and the brief for a 3D model. Dimensions are in millimetres, masses in grams, and the coordinate system is defined in the Geometry section. A hot-air version was considered and rejected; the Feasibility section explains why.

## Physical feasibility

The design flies: an 85 L helium bell lifts about 85 g, the robot weighs about 63 g, leaving about 13-22 g of margin depending on helium purity. Small brass or clay ballast trims it to +3 g net buoyancy, so it drifts up to the ceiling dock on its own.

| Item | Value |
| --- | --- |
| Envelope volume (oblate bell, 580 x 580 x 480 mm) | 84.5 L |
| Gross helium lift (0.90-1.00 g/L, depends on purity) | 76-85 g |
| Envelope (12 um metallized PET, 0.94 m2, plus seams and valve) | 17.6 g |
| Payload (see Components) | 45.3 g |
| Spare lift, trimmed with ballast | 13-22 g |
| Target net buoyancy at rest | +3 g (rises to the dock) |

**Power.** A 300 mAh 1S LiPo stores about 0.94 Wh usable. Active use - camera streaming, audio, face LEDs and short thruster bursts - averages about 2 W, which gives about 28 minutes per charge. Charging through the board's built-in 100 mA charger takes about 3.5 hours; an external 250-300 mA charger would cut that to about 1.3 hours.

**Speed.** Drag on the bell (frontal area 0.22 m2, drag coefficient about 0.5) is 0.6 gf at 0.3 m/s and 1.7 gf at 0.5 m/s. Two small pusher props reach a calm 0.3-0.5 m/s cruise, which is right for indoor flight near people.

**Why not hot air.** A 0.25 m3 hot-air balloon at 80 C gives only 51 g of lift and loses roughly 300 W or more of heat through its skin. A 10 g battery stores about 2.5 Wh, enough for about 30 seconds of heating - roughly 100 times short. Helium needs no power to stay up.

## Geometry and dimensions

The robot is a soft oblate bell with a visor face on the front, two ears on the upper sides, a small pod (gondola) hanging under the bottom, a thruster boom across the pod, a tail rod for the vertical thruster, and ribbon tentacles around the lower rim.

**Coordinate system.** Units are mm. Origin = centre of the bell. +X = forward (the direction the face looks), +Y = robot's left, +Z = up. Azimuth is measured from +X toward +Y; elevation from the horizontal plane.

| Part | Shape and size (mm) | Position | Material, mass target |
| --- | --- | --- | --- |
| Bell (envelope) | Oblate ellipsoid, semi-axes 290 x 290 x 240 (580 wide, 480 tall); light seam lines every 45 deg of azimuth | Centred at origin; top pole z = +240, bottom pole z = -240 | 12 um metallized PET, pearl white or pale blue; 17.6 g |
| Crown dock cap | Disc 60 dia x 3, with centre contact pad 14 dia and contact ring 30-50 dia, steel shim 20 dia | On top pole, z = +240 | Foam disc, copper tape, 0.1 mm steel shim; 1.5 g with wires |
| Visor (face) | Curved panel conforming to the bell, 220 wide (arc) x 120 tall, 2 thick, rounded-rectangle outline with 30 corner radius | Centred at azimuth 0 deg, elevation +5 deg (about x = +288, z = +20) | 2 mm white Depron foam backing, dark smoked 50 um PET film front; 3 g plus LEDs |
| Ears (x2) | Rounded paddles 110 long x 55 wide x 3 thick, hinged at the narrow end | Hinges at azimuth +/-75 deg, elevation +35 deg; rest angle 30 deg up and outward; swing +/-40 deg | 3 mm Depron; 0.5 g each |
| Ear servos (x2) | 13.5 x 6.2 x 16 boxes on small foam pads | At each ear hinge, outside the skin | 1.7 g each |
| Gondola (pod) | Rounded capsule 110 (X) x 70 (Y) x 45 (Z); open tray with a thin film fairing | Top touches bottom pole: z = -240 to -285, centred x = 0 | 3 mm Depron tray plus 25 um PET fairing; 4 g |
| Camera | Lens 8 dia window | Front face of gondola, x = +55, z = -258, tilted 20 deg down | Part of the board |
| Speaker grille | 20 dia round grille | Rear-bottom of gondola, x = -35, z = -285, facing down | - |
| Thruster boom | Carbon rod 1 dia x 260 | Along Y through gondola at x = -20, z = -265 | 0.3 g |
| Horizontal thrusters (x2) | Motor 6 dia x 15, prop 46 dia, prop guard ring 52 dia | At y = +/-130, x = -30, z = -265; props face -X (pushers, thrust +X) | 2 g each with prop, 0.5 g guard |
| Tail rod and vertical thruster | Carbon rod 1 dia x 300 from gondola rear; motor vertical, prop 46 dia in the horizontal plane, guard ring | Rod from x = -55 to x = -330 at z = -265; prop centre at x = -330, z = -255, blowing upward (pushes the robot down) | 0.5 g rod, 2.5 g thruster |
| Tentacles (x6) | Flat ribbons 12 wide x 350 long, gently wavy | Hanging from the bell at elevation -40 deg (radius about 222, z = -154), at azimuth 60, 100, 140, 220, 260, 300 deg (front and tail kept clear) | 25 um iridescent film; 0.4 g each |

**Clearances.** Prop discs must stay at least 20 mm from tentacles and the skin. The vertical prop sits 40 mm outside the bell edge so its upward jet does not hit the envelope.

**Balance.** The tail thruster (about 3 g at x = -330) is balanced by placing the battery forward in the gondola (x = +20). The centre of mass should sit directly below the bell centre so the robot hangs level.

## Face and expressions

The face is 33 tiny RGB LEDs glowing through a dark visor: two pill-shaped eyes and a dotted smile, plus two flapping ears. It weighs about 7 g including the visor and uses about 0.3 W at the capped brightness.

**LED layout** (visor coordinates: origin at visor centre, u = right as seen from the front, v = up, mm):

- **Eyes:** two pills, each 22 wide x 50 tall, centred at u = +/-40, v = +15. Each eye = 2 vertical columns of 6 LEDs, columns 10 apart, LED pitch 8.3 (cut from a 120 LED/m strip). 24 LEDs total.
- **Mouth:** a shallow arc of 9 LEDs, 70 wide, centred at v = -30, sagging 10 at the middle.
- **Diffusion:** the 2 mm white foam behind and the smoked film in front blur the dots into soft glowing shapes. The front film hides the LEDs completely when they are off.
- **Brightness cap:** 15% in firmware. Full white on all 33 LEDs would draw about 1.1 A, far more than needed indoors.

**Expression set** (eyes + mouth + ears):

| Expression | Eyes | Mouth | Ears |
| --- | --- | --- | --- |
| Idle | Full pills, blink every 3-6 s | Small smile | Rest |
| Happy | Upward arcs (top 3 LEDs of each column) | Wide smile | Quick double flap |
| Listening | Pills, slightly brighter | Off | Both raised 30 deg |
| Thinking | Pills, looking up-left (top-left LEDs only) | Flat line | One ear tilted |
| Speaking | Pills | Pulses with voice volume | Rest |
| Surprised | Tall full pills, brighter | Small circle (centre 3) | Both straight up |
| Sad | Lower half lit, dim blue | Down-turned arc | Drooped 40 deg |
| Sleepy, docked | Thin lines (bottom LED only), slow fade | Off | Drooped |

Colour defaults to soft cyan (as in a friendly robot visor); warm white or the user's chosen colour can be set in the app.

## Components

Everything below is off the shelf except the envelope and the foam parts. Masses marked "approx." are estimates to confirm on a 0.01 g scale before flight.

| Function | Component | Key specs | Mass (g) |
| --- | --- | --- | --- |
| Brain, camera, mic, Wi-Fi | [Seeed XIAO ESP32S3 Sense](https://ameridroid.com/products/xiao-esp32-s3-sense) | ESP32-S3, 8 MB PSRAM, Wi-Fi + BLE 5, detachable camera, digital mic, built-in LiPo charger (100 mA); 21 x 17.5 x 15 mm; camera streaming draws about 212 mA at 4.2 V | approx. 5 |
| Battery | 1S 300 mAh high-discharge LiPo (micro-drone "whoop" type, JST-PH 2.0) | Must supply 1-2 A for motors; standard protected pouch cells like the [Olimex 250 mAh](https://www.olimex.com/Products/Power/BATTERY-LIPO250mAh) are limited to 250 mA and are too weak | approx. 8 |
| Audio amplifier | [Adafruit MAX98357A I2S amp](https://adafruit.com/product/3006) | I2S in, 3.2 W class D, runs at 2.7-5.5 V; 19.4 x 17.8 x 3 mm | 1.2 |
| Speaker | 20 mm micro speaker, 8 ohm, 0.5-1 W | Voice range only | approx. 2 |
| Face LEDs | [WS2812B-2020 strip, 4 mm wide, 120 LED/m](https://www.solarbotics.com/product/60508/) | 2 x 2 mm addressable RGB, one data line, cut between LEDs; 33 LEDs (about 0.28 m) | approx. 4 |
| Face LEDs, quick-test option | [Adafruit 5x5 NeoPixel Grid BFF](https://adafruit.com/product/5646) | 25 LEDs on a XIAO-sized board, 20.9 x 17.9 x 2.8 mm - too small for the real face, good for bench tests | 1.3 |
| Thrusters (x3) | [Chaoli CL-615 coreless motor](https://www.rotorama.com/motory/chaoli-cl-615) with 46 mm prop | 6 x 15 mm, 2-4.2 V, CW and CCW versions | 1.8 each + prop |
| Lighter thruster option | [DFRobot 6 x 10 mm coreless motor](https://core-electronics.com.au/4pcs-coreless-micro-motor-6-10mm.html) | 3.7 V, 55,000 rpm; less thrust, less mass | approx. 1.2 each |
| Motor driver | 3 x logic-level MOSFET (e.g. AO3400) with flyback diodes, on a small strip of board | One-direction drive is enough: buoyancy and thrust directions are fixed | approx. 1 |
| Ear servos (x2) | [AGF C017CLS ultra-micro servo](https://alofthobbies.com/products/agf-c017cls-ultra-micro-servo-0-075-kg-1-0-oz-in-0-05-sec-1-7g) | 1S (3.6-4.2 V), 120 deg travel, 13.5 x 6.2 x 16 mm | 1.7 each |
| Envelope | Custom heat-sealed bell from 12 um metallized PET film, with a standard self-sealing foil-balloon valve | For a first test, a 24-36 inch round foil party balloon works | approx. 17.6 |
| Structure | 3 mm Depron foam, 1 mm carbon rods, 25 um PET film, 32 AWG wire | Gondola tray, boom, tail rod, ears, visor, wiring | approx. 9 |
| Tentacles (x6) | 25 um iridescent film ribbons | 12 x 350 mm | approx. 2.4 |
| Ballast | Brass beads or modelling clay in a pocket under the gondola | Trims net buoyancy to +3 g | 0-20 |

**Payload total: about 45 g** (before ballast), consistent with the Physical feasibility budget.

## Electronics architecture

&#91;embedded content: electronics architecture · one board, seven peripherals\]

All parts run from one 1S LiPo with no voltage converters; the board's 5 V input is used only for charging from the dock. Pin choices: I2S (amp) and the camera use the Sense board's fixed pins; LED data, three thruster PWM pins and two servo PWM pins go on the free D0-D10 pins.

## Ceiling dock and charging

The robot charges by floating up into a ceiling dock: its +3 g of buoyancy pushes the crown cap against spring contacts, and a magnet centres it.

- **Dock (on the ceiling):** a 3D-printed dish, 120 mm diameter and 25 mm deep, opening downward. Inside: a centre pogo pin (+5 V) and a ring of 3 pogo pins (GND) at 40 mm diameter, so the robot can dock at any rotation. A ring magnet around the centre pin pulls the crown's steel shim into place. Powered by a USB-C supply with a 500 mA current limit. Mass does not matter here.
- **Robot side:** the crown cap from the Geometry table. Two 32 AWG wires run down a bell seam to the gondola (about 0.5 m) and feed the board's 5 V input, which charges the battery.
- **Docking:** the robot rises slowly under the dock with all thrusters off; the dish shape guides the crown in. Charging is detected from the board's 5 V input.
- **Undocking:** a short burst of the vertical thruster pulls it free of the magnet; the magnet strength is chosen to hold about 5 gf, a little more than the buoyancy.
- **Safety:** metallized PET conducts electricity, so the contact pads sit on an insulating foam disc and the wires are insulated along their full length.

## Software split

The balloon only senses, streams and acts; all thinking happens on a phone or home server over Wi-Fi. This keeps the on-board computer small and the robot light.

| Runs on | Task |
| --- | --- |
| Balloon (ESP32-S3 firmware) | Stream camera (MJPEG) and mic audio (I2S) to the server |
| Balloon | Play speech audio received from the server through the amplifier |
| Balloon | Drive thrusters, ear servos and face LEDs from commands over a WebSocket |
| Balloon | Store the expression animations, so a single command like "happy" plays smoothly |
| Balloon | Safety: stop all motors if the link drops for more than 1 s; rise to the dock when the battery is low; pause thrusters while listening, to keep fan noise out of the mic |
| Phone or server | Speech-to-text, conversation (an LLM), text-to-speech |
| Phone or server | Person detection and face tracking from the camera stream |
| Phone or server | Navigation: turn to face the speaker, follow a person, return to the dock |
| Phone or server | App: manual control, expression picker, battery and status |

## Build and test plan

Build in five steps, each one flight-testable before the next adds mass.

1. **Lift test:** fill a 36 inch round foil balloon with helium and hang weights to measure real net lift. This calibrates the 0.90-1.00 g/L assumption.
2. **Electronics on the bench:** XIAO, battery, amp, speaker, LED face and motors on a desk; stream video and audio to a laptop; drive motors and expressions from a web page.
3. **First flight:** the board, battery and two horizontal thrusters under the test balloon; manual control from the phone. Measure speed, turning and battery life.
4. **Full robot:** custom bell envelope, visor face, ears, tail thruster, tentacles; trim with ballast to +3 g.
5. **Dock and autonomy:** ceiling dock, low-battery return, voice conversation and person tracking through the server.

**Risks:**

- **Mass creep:** glue, wires and connectors add up. Weigh every part; budget 13 g of margin.
- **Helium loss:** metallized film holds helium for days to weeks; plan for top-ups through the valve.
- **Air currents:** air-conditioning vents can push it around; the thrusters must hold position against a slow draft.
- **Propeller safety:** guard rings on all props; low-power motors that stall harmlessly on contact.
- **Mic noise:** fan noise masks speech, so the robot hovers silently while listening.
- **Conductive skin:** keep all bare contacts and solder joints away from the metallized film.

**Open questions:**

- [ ] Custom bell envelope: who heat-seals it, or do we start with a round foil balloon?
- [ ] Where does the dock go, and how does the robot find it - a printed marker under the dock, or a stored position?

## Brief for the 3D-modelling session

Build a 3D model of Buoy Home from the Geometry and dimensions table, using its coordinate system and sizes exactly.

1. **Tool:** a parametric CAD script (for example CadQuery or OpenSCAD) so dimensions can be changed later. Put all key dimensions as named parameters at the top.
2. **Bodies:** model each row of the Geometry table as a separate, named body: bell, crown cap, visor, ears and hinges, servos, gondola, camera window, speaker grille, boom, horizontal thrusters with guards, tail rod and vertical thruster with guard, tentacles.
3. **Detail level:** the bell, visor, ears and gondola carry the look - model them smoothly. Motors, props and servos can be simple cylinders and boxes at the right size.
4. **Face:** show the 33 LEDs as small emissive dots in the layout from the Face section, glowing cyan in the idle expression.
5. **Look:** pearl-white bell with faint seam lines, dark smoked visor, pale foam ears, thin translucent tentacles - friendly and soft, like a small floating jellyfish with a robot face.
6. **Mass check:** assign each body its mass target from the Geometry and Components tables and report the total and the centre of mass. The centre of mass should lie close to the vertical axis through the bell centre.
7. **Clearance check:** confirm prop discs stay 20 mm clear of the skin and tentacles, and the vertical prop sits outside the bell edge.
8. **Printable parts:** export the gondola tray, visor former and ceiling dock as STEP and STL.
9. **Renders:** front, side, three-quarter and underside views, plus one of the robot docked under the ceiling dish.
