"""Buoy Home - all key dimensions in one place.

Units: mm, grams, degrees.
Coordinate system (from the spec):
    origin = centre of the bell
    +X = forward (the direction the face looks)
    +Y = robot's left
    +Z = up
    azimuth measured from +X toward +Y
    elevation = parametric latitude on the bell:
        p(az, el) = (A*cos(el)*cos(az), A*cos(el)*sin(az), C*sin(el))
"""

P = dict(
    # ---------------- bell (envelope) ----------------
    bell_a            = 290.0,   # semi-axis X and Y  -> 580 wide
    bell_c            = 240.0,   # semi-axis Z        -> 480 tall
    bell_seams        = 8,       # seam lines every 45 deg of azimuth
    seam_offset       = 22.5,    # rotated so no seam crosses the face
    seam_width        = 2.2,     # width of the raised seam rib
    seam_proud        = 0.5,     # how far the rib stands off the skin

    # ---------------- crown dock cap ----------------
    crown_disc_d      = 60.0,
    crown_disc_t      = 3.0,
    crown_pad_d       = 14.0,    # centre contact pad (+5V)
    crown_ring_id     = 30.0,    # contact ring (GND)
    crown_ring_od     = 50.0,
    crown_foil_t      = 0.1,     # copper tape thickness
    crown_shim_d      = 20.0,    # steel shim for the dock magnet
    crown_shim_t      = 0.1,

    # ---------------- visor (face) ----------------
    visor_az          = 0.0,
    visor_el          = 5.0,
    visor_arc_w       = 220.0,   # arc width across the bell
    visor_arc_h       = 120.0,   # arc height
    visor_t           = 2.0,
    visor_corner_r    = 30.0,
    visor_bezel       = 6.0,     # foam backing sticks out past the smoked film

    # ---------------- face LEDs (visor coords: u = right as seen from the front, v = up)
    eye_u             = 40.0,
    eye_v             = 15.0,
    eye_pill_w        = 22.0,
    eye_pill_h        = 50.0,
    eye_col_gap       = 10.0,    # distance between the two LED columns
    eye_rows          = 6,
    eye_pitch         = 8.3,     # 120 LED/m strip
    mouth_n           = 9,
    mouth_w           = 70.0,
    mouth_v           = -25.0,   # v of the arc ends
    mouth_sag         = 10.0,    # how far the middle drops
    led_size          = 2.2,     # WS2812B-2020
    led_t             = 0.9,
    led_standoff      = 1.2,     # LEDs sit this far behind the visor front

    # ---------------- ears ----------------
    ear_az            = 75.0,
    ear_el            = 35.0,
    ear_len           = 110.0,
    ear_w             = 55.0,
    ear_t             = 3.0,
    ear_axis_el       = 45.0,    # rest: 30 deg up and outward off the hinge
    ear_swing         = 0.0,     # +/-40 deg of travel, 0 = rest
    servo_l           = 13.5,
    servo_w           = 6.2,
    servo_h           = 16.0,

    # ---------------- gondola (pod) ----------------
    gon_x             = 110.0,
    gon_y             = 70.0,
    gon_z             = 45.0,
    gon_top_z         = -240.0,  # touches the bottom pole
    gon_wall          = 3.0,
    gon_fillet_v      = 22.0,
    gon_fillet_h      = 12.0,
    cam_d             = 8.0,
    cam_x             = 55.0,
    cam_z             = -258.0,
    cam_tilt          = 20.0,    # nose-down
    spk_d             = 20.0,
    spk_x             = -35.0,
    spk_z             = -285.0,

    # ---------------- thrusters ----------------
    boom_d            = 1.0,     # carbon rod
    boom_len          = 260.0,
    boom_x            = -20.0,
    boom_z            = -265.0,
    motor_d           = 6.0,
    motor_l           = 15.0,
    prop_d            = 46.0,
    guard_d           = 52.0,
    guard_t           = 1.6,
    thr_y             = 130.0,
    thr_x             = -30.0,
    thr_z             = -265.0,
    tail_d            = 1.0,
    tail_x0           = -55.0,
    tail_x1           = -330.0,
    tail_z            = -265.0,
    vthr_x            = -330.0,
    vthr_z            = -255.0,

    # ---------------- tentacles ----------------
    tent_az           = (60.0, 100.0, 140.0, 220.0, 260.0, 300.0),
    tent_el           = -40.0,
    tent_w            = 12.0,
    tent_len          = 350.0,
    tent_t            = 0.3,     # 25 um film, thickened so it is modelable
    tent_wave_a       = 16.0,    # wave amplitude
    tent_wave_n       = 2.2,     # waves over the length

    # ---------------- ceiling dock ----------------
    dock_d            = 120.0,
    dock_depth        = 25.0,
    dock_wall         = 3.0,
    dock_flange_d     = 146.0,
    dock_pin_ring_d   = 40.0,
    dock_pin_d        = 3.0,
    dock_pin_len      = 8.0,
    dock_magnet_od    = 30.0,
    dock_magnet_id    = 16.0,
    dock_magnet_t     = 4.0,

    # ---------------- mass / trim ----------------
    ballast_g         = 10.0,    # brass beads, trims net buoyancy to +3 g
    helium_g_per_l    = (0.90, 1.00),
    net_buoyancy_tgt  = 3.0,
)

# Mass targets (g) from the Geometry and Components tables.
MASS = dict(
    bell              = 17.6,
    crown_cap         = 1.5,     # foam disc + copper + shim + wires
    visor             = 3.0,     # foam backing + smoked film
    face_leds         = 4.0,     # 33 x WS2812B-2020 + strip
    ear               = 0.5,     # each
    ear_servo         = 1.7,     # each
    gondola           = 4.0,
    boom              = 0.3,
    h_thruster        = 2.0,     # each, motor + prop
    guard             = 0.5,     # each
    tail_rod          = 0.5,
    v_thruster        = 2.5,     # motor + prop + guard
    tentacle          = 0.4,     # each
    board             = 5.0,     # XIAO ESP32S3 Sense
    battery           = 8.0,     # 1S 300 mAh
    amp               = 1.2,     # MAX98357A
    speaker           = 2.0,
    driver            = 1.0,     # 3 x AO3400 on a strip
    wiring            = 0.5,     # dock wires down the seam
)
