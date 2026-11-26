# Mk5 plan: part-level assembly of the Mk4 design (not started yet)

Owner's ask (2026-10-19): polish the model into a precise prototype built from real parts
that assemble, looking like the Snowball reference. Keep Mk4 envelope, masses and physics.

## Problems seen in the Mk4 renders
- Face: visor_backing (outline scaled 1.05/1.09) + visor_film + pixel_backing read as two
  overlapping screens; off-pixels are chunky grey 1 mm domes with specular hits.
- Thrusters: tiny hub, stubby blades, a 1 mm wire hoop, arm floating off the ring, foam block
  "mount". Reads as a sketch, not a pod.
- Gondola is a plain box with sticker-like orange gores; torso lobe shows faceting.

## Parts to design (cad/mk5/model.py / cad/mk5/params.py, each Body tagged part/process/qty)
1. Face module: one bezel FRAME (outline +3 mm minus outline, 1.5 mm proud, printed TPU),
   one smoked lens (0.5 mm, same outline), black flex LED panel, 16x7 diffuser dots flush
   (0.4 mm proud, 6 mm, matte dark when off), camera in the chin notch.
2. Thruster pod x3 + vertical pod x1: printed motor cup for 1102/1104 (11x13 mm), 3 spokes,
   thin printed shroud ring (0.6 mm x 6 mm tall, ~1.5 g each; re-run mass check, margin is
   +13.8 g at 0.90 g/L), BEMT-planform 3-blade prop with 8 mm hub, carbon arm clamped to the
   waist ring with a printed saddle. Vertical pod styled as the reference's glowing bottom
   nozzle (translucent ring, 1 LED, ~0.3 g).
3. Gondola: 0.6 mm printed shell with 12 mm corner radii, lid, front speaker grille, orange
   chevron accents, internal tray for battery/board/ESCs/charger/IMU/ToF.
4. Fins: film blade on carbon spar plus a printed root pod over the servo.
5. Dock plate: disc + ring magnet pocket + pogo pads.
6. Deliverables: cad/mk5/check.py (must still float, CB/CoM trim), exploded view and parts
   catalogue through eng/blender (make export_fine.py take the model module), STL per printed
   part in outputs/stl/v5/, STEP of the assembly.
