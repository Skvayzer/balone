# Balone: project context for people and LLM agents

Read this file first. It explains what Balone is, where it stands, where every file lives and how the team
likes work done.

Status as of 2026-11-30. Team Balone (MBZUAI): Konstantin Smirnov (lead), Malak Mansour, Muhra Almahri,
Noora Al Hajeri, Asma Alharthi.

---

## 1. What Balone is

**Balone: a soft floating guide that leads you through unfamiliar places, at your own pace.**

Balone is our entry to the **Stanford Center on Longevity Design Challenge 2026–27, "Human-Centered Robotics
for Longevity"**, category **Mobility and Physical Safety** ("helping someone navigate an unfamiliar
environment independently").

- **Form**: a round, soft envelope with a friendly face (logo: `docs/brand/balone_logo.png`, the cream balloon
  with a blue band and a smiling face).
- **How it flies** (diagram: `docs/brand/balone_concept_diagram.png`; whiteboard sketch:
  `docs/sources/balone_concept_sketch.jpeg`):
  - a small drone sits **inside the top** of the envelope, under an opening, on a sealed deck;
  - its propellers draw room air in through the top and push it into the envelope, keeping the inside at
    **higher pressure** than the room, so the soft shell stays full and taut;
  - the air leaves through **vents at the bottom** as a downward jet; that jet is what holds Balone up
    (powered lift: the fans run for the whole flight);
  - **4 motors**: 3 drone motors with propellers (airflow, moving and turning) + 1 vent motor that switches the
    direction of the vent flaps to steer left/right (jet to the left pushes Balone right, and vice versa).
  - All propellers are enclosed, so nothing sharp is exposed.
- **Behaviour** (from the storyboard): the walker says where they want to go ("Balone, Radiology, room 109").
  Balone leads by going first and stays inside the walker's "zone": at a turn it faces the way and waits, when
  they rest it waits at the edge, "Wait for me" makes it hold by a door, "Back to the entrance" brings them
  back. Family or staff can also set a trip and, with consent, follow it. Afterwards it returns to its
  charging dock. Nothing to hold, no map, no signs to read.
- **Where**: hospitals, clinics, malls, care homes, homes, and calm-weather walks outside.
  **Do not frame it as indoor-only**, though buildings are the main setting.
- **Who**: people of any age who avoid unfamiliar routes: older adults with a fading sense of direction,
  people recovering from surgery or illness, visitors to large buildings, children learning a route.
  **Do not frame it as only for older people.**
- **Personality**: Balone introduces itself as *"I am gentle and agile. I can move gracefully."* Its movement
  and voice should feel calm, soft and graceful, never sudden.
- **Moves in 3D**: because it flies, it can lead people up and down stairs and escalators and between floors.
  Wheeled robots stop at steps; a humanoid guide could trip on an escalator.
- **Guide string for low vision**: a visually impaired person can hold a soft string attached to Balone and
  follow its gentle pull. Balone avoids obstacles along a path wide enough for the person behind it, so they
  don't trip or bump into anything.
- **Human connection**: it accompanies people and keeps family/staff involved; it never replaces a caregiver.
  Storyboard message: "Balone doesn't replace people. It brings them together."

## 2. Prototype parts and cost

Parts ordered from Seeed Studio for the first prototype (prices paid, single units):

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

Per guide, the flying hardware (drone kit + voice module) is about **US$121** at single-unit prices. Still to
add per guide: the lantern shell and propeller guard, LED face and a charging station. Per site: indoor route
beacons, mapping and route configuration, installation, integration and staff training. Costs should fall
with volume.

## 3. Where things stand

| Deliverable | State | File |
|---|---|---|
| Storyboard ("Hanna's Walk", 10 slides) | done | `submission/storyboard/Balone_Hannas_Walk_storyboard.pdf` (compressed copy; 43 MB original kept outside the repo) |
| Concept diagram | done | `docs/brand/balone_concept_diagram.{png,pdf,svg}`, built by `python docs/brand/make_diagram.py` (needs `pip install pymupdf`) |
| Submission form answers (13 fields, within character limits) | drafted | Word copy kept outside git (`submission/*.docx` is ignored: it contains team emails). Paste answers into longevity.awardsplatform.com |
| Form fields only the team can answer: roles, emails/university/year for members 3–5, "how did you hear", funding, other competitions | **open** | — |
| Bench prototype (thrust, envelope pressure, vent steering, flight time, noise) | not started | — |
| Sizing, CAD, flight simulation | not started | — |

Judging: Impact 40 %, Feasibility 30 %, Originality 20 %, Affordability 10 %, theme alignment as multiplier.

Pricing model (from the submission form): sites pay a one-time setup fee (mapping, beacons, charging stations,
staff training) and a monthly service fee per guide; visitors use Balone for free.

## 4. Open engineering questions

- **Power and flight time**: the drone runs whenever Balone is airborne; battery size, weight, flight time and
  fan noise trade off against each other. None measured yet.
- **Envelope pressure and lift**: does the envelope hold enough pressure to stay taut, and do the bottom vents
  give stable, controllable lift?
- **Steering**: is one vent motor enough for sideways control; how do the drone motors share moving/turning?
- **Noise**: fan noise near people (target to be set; quiet enough for hospital corridors).
- **Failure**: on motor or battery failure Balone must come down slowly and softly.
- **Drafts and wind** near doors, air-conditioning and outdoors.
- **Stairs and escalators**: holding position just ahead of someone on a moving escalator or stairs, and
  keeping the right height above the steps.
- **Guide string**: obstacle avoidance must clear the person's whole path, not just Balone's; the string needs
  a gentle, steady pull and a breakaway clip so it can never yank or trip the person.
- **Sensing and control**: indoor localisation, staying 1–2 m ahead of a moving walker, understanding spoken
  requests in a noisy building, avoiding people and hanging objects, safe behaviour if tracking fails.

## 5. Repository map

```
README.md, CONTEXT.md (this), AGENTS.md, CLAUDE.md
docs/brand/          balone_logo.png, hannas_walk_cover.jpg, balone_concept_diagram.{png,pdf,svg}, make_diagram.py
docs/sources/        balone_concept_sketch.jpeg (original whiteboard sketch)
docs/prototype/      balone_prototype_{inside,outside}.jpg (first prototype photos: drone inside the envelope)
submission/storyboard/  Balone_Hannas_Walk_storyboard.pdf
```

## 6. How the team wants work done

- Use only the name **Balone** (team: **Team Balone**) everywhere: docs, code, files, settings.
- State clearly when a number is estimated, simulated or measured; don't invent figures.
- Keep the visual identity of the logo: cream envelope, light-blue band, navy lines, orange accents.
- Don't narrow the framing: not indoor-only, not old-people-only; include recovery, children, family,
  friends and community.
- Slides and figures: clean, white background, navy titles, orange rule, less text, no overlapping text.
