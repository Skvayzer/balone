<p align="center">
  <img src="docs/brand/balone_logo.png" alt="Balone logo" width="180">
</p>

<h1 align="center">Balone</h1>

<p align="center"><b>A soft floating guide that leads you through unfamiliar places, at your own pace.</b></p>

<p align="center"><i>"I am gentle and agile. I can move gracefully."</i><br>— Balone</p>

Balone is a round, friendly floating robot that goes ahead of a walker at eye level and leads them
through hospitals, clinics, malls, care homes and other unfamiliar places. The walker just says where they
want to go ("Balone, Radiology, room 109"), and Balone leads the way. Family or staff can also set a trip
and, if the walker agrees, follow it, so Balone supports people rather than replacing them.

It is our entry to the **Stanford Center on Longevity Design Challenge 2026–27**
(Human-Centered Robotics for Longevity, category *Mobility and Physical Safety*).

![Hanna's Walk: a storyboard for Balone](docs/brand/hannas_walk_cover.jpg)

## How it works

![How Balone flies: cross-section showing the top opening, the drone, the pressurised envelope, the steerable bottom vents, the speaker, mic and processor, and the guide string](docs/brand/balone_concept_diagram.png)

Balone is a soft envelope with a small drone mounted **inside the top**, under an opening, and
**vents around the bottom**.

- **Airflow and lift.** The drone's propellers draw room air in through the top opening and push it into
  the envelope, keeping the inside at a **higher pressure** than the room. The pressure keeps the soft shell
  full and taut, and the air leaves through the bottom vents as a downward jet that holds Balone up.
- **4 motors.**
  - **3 drone motors** with propellers: move the air that keeps Balone up, and move and turn it.
  - **1 vent motor**: switches the direction of the vent flaps so the outflow is angled left or right,
    which steers Balone sideways.
- **Speaker, mic + tiny processor.** Balone listens, thinks and talks with its users: they tell it where
  to go, and it answers and gives short spoken directions.
- **Guide string.** A soft cord hangs from the bottom for visually impaired users to hold and follow.
- **Safe to be near.** All propellers sit inside the envelope, so nothing sharp is exposed.
- **At the walker's pace.** Balone leads by going first and stays inside the walker's zone: at a turn it
  faces the way and waits, when they rest it waits at the edge, "Wait for me" makes it hold by a door, and
  "Back to the entrance" brings them back. Afterwards it returns to its charging dock.

Balone has not yet been sized or simulated, and only a first rough prototype has been built (see below). The
next step is a bench prototype to measure envelope pressure, lift from the vents, sideways control from the
vent motor, flight time and noise.
The diagram is also available as [PDF](docs/brand/balone_concept_diagram.pdf) and
[SVG](docs/brand/balone_concept_diagram.svg); the original whiteboard sketch is
[`docs/sources/balone_concept_sketch.jpeg`](docs/sources/balone_concept_sketch.jpeg).

## What Balone can do that ground robots can't

- **It moves in 3D, so it can go between floors.** Because it flies, Balone can lead a person up or down
  stairs and escalators, staying just ahead of them all the way. Wheeled guide robots stop at the first step,
  and a humanoid guide could trip or lose its balance on an escalator; Balone never touches the floor or the
  steps.
- **A guide string for people with low vision.** A visually impaired person can hold a soft string attached
  to Balone. They feel the direction through the gentle pull and follow it, without needing to see Balone or
  hear every instruction. As it leads, Balone avoids obstacles along a path wide enough for the person
  walking behind it, not just for itself, so they don't bump into or trip over anything on the way.

## Storyboard

[`submission/storyboard/Balone_Storyboard.pdf`](submission/storyboard/Balone_Storyboard.pdf):
*Hanna's Walk*, ten slides. Hanna gets lost in a busy hospital and turns back, then meets Balone, which leads
her at her own pace and stays inside her zone, in 3D: it rides the escalator with her, waits higher up on the
stairs when she rests, floats above heads in the lift and rises above the crowd. It waits by the door and takes
her back to the entrance. Weeks later she leads her friends to the café, takes her grandson for ice cream and
visits her new great-grandchild. "Balone doesn't replace people. It brings them together."

## First prototype

This is our first prototype: the micro-drone is mounted inside a soft envelope.

<table>
  <tr>
    <td align="center" width="50%">
      <img src="docs/prototype/Balone_prototype_inside.png" alt="Inside the Balone prototype: the micro-drone hanging on strings inside the silver envelope" width="100%">
    </td>
    <td align="center" width="50%">
      <img src="docs/prototype/Balone_prototype_outside.png" alt="Outside the Balone prototype: the silver envelope with the drone inside" width="100%">
    </td>
  </tr>
  <tr>
    <td align="center"><i>Inside: the drone hanging in the envelope</i></td>
    <td align="center"><i>Outside: the envelope with the drone inside</i></td>
  </tr>
</table>

## Prototype parts and cost

| Item | Qty | Use | Price |
|---|---|---|---|
| ESP-FLY DIY micro-drone kit (XIAO ESP32-S3 flight controller, motors, propellers, frame, 250 mAh battery) | 1 | flying guide | $59.99 |
| reSpeaker Flex XVF3800 Circular-4 mic array with XIAO ESP32-S3 | 1 | flying guide: hearing the user in noisy halls | $60.90 |
| XIAOML Kit (XIAO ESP32-S3 Sense with camera, microphone, IMU) | 2 | development: vision and voice models | $44.00 |
| Micro SD Card Tool Kit | 2 | development: data logging | $33.80 |
| Grove Beginner Kit for Arduino | 1 | development: quick sensor tests | $23.90 |
| Grove Base Shield V2.0 | 1 | development: quick sensor tests | $3.50 |
| Cytron MD13S 13 A DC motor driver | 1 | development: motor tests | $19.90 |
| Cytron MAKER MDD3A dual 3 A DC motor driver | 1 | development: motor tests | $9.90 |
| **Parts subtotal** (Seeed Studio order, before shipping and taxes) | | | **$255.89** |
| Cloud services: speech recognition, voice assistant, app backend for setting and sharing trips | | prototyping (estimate) | $50–100 |
| **Total** | | | **about $306–356** |

*This is a representative list of the components. The actual choice will address the weight budget.*

About **US$121** of this is the flying guide itself (drone kit + voice module); the rest is shared
development and test equipment and cloud services. The lantern shell, LED face and charging station are still to be added.

## Team

Team Balone, MBZUAI:

- Konstantin Smirnov (lead)
- Malak Mansour
- Muhra Almahri
- Noora Al Hajeri
- Asma Alharthi

## Current design

| | |
|---|---|
| Envelope | soft shell kept full and taut by internal air pressure; air intake at the top, vents with steerable flaps at the bottom |
| Lift | downward air jet from the bottom vents, driven by the enclosed drone |
| Motors | 3 drone motors with propellers (airflow, moving and turning) + 1 vent motor (left/right steering) |
| Processor | tiny XIAO ESP32-S3 boards (flight control on the drone; Wi-Fi/Bluetooth, camera for vision models) |
| Sensing | ICM-42688 IMU (orientation), VL53L1X time-of-flight sensor (height above the floor) |
| Speaker + mic | reSpeaker XVF3800 four-microphone array for hearing the user in noisy halls; speaker for spoken replies and directions |
| Face | 16×7 LED pixel face (WS2812B-2020) |
| Guide string | soft cord to hold and follow, for visually impaired users |
| Power | rechargeable LiPo, topped up at a charging dock |

Motors, propellers, battery capacity and envelope size are still to be chosen; the fans run for the whole
flight, so battery life and noise are the first things we will measure on a bench prototype.

## Repository layout

| Path | Contents |
|---|---|
| [`docs/brand/`](docs/brand) | logo, storyboard cover, concept diagram (PNG, PDF, SVG) and the script that draws it |
| [`docs/sources/`](docs/sources) | original whiteboard sketch |
| [`docs/prototype/`](docs/prototype) | photos of the first prototype |
| [`submission/storyboard/`](submission/storyboard) | *Hanna's Walk* storyboard |
| [`CONTEXT.md`](CONTEXT.md) | project context, status, selected parts and open questions (read this first) |

## Licence

Code, design files and images are © Team Balone (MBZUAI), all rights reserved until a licence is chosen.
