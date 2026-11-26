"""Buoy Home Mk2 - the styled variant.

Same robot, same bill of materials, restyled to the hard-surface reference:
a flat mushroom cap, a wraparound notched visor, swept ears, a mechanical
midsection with orange accents, a central ducted nozzle and two side pods.

The envelope is wider and flatter than Mk1 (700 x 700 x 340 instead of
580 x 580 x 480) so the silhouette matches while the volume - and therefore
the helium lift - stays above the Mk1 figure.
"""

V2 = dict(
    # ---------------- dome (envelope) ----------------
    dome_a            = 334.0,   # semi-axis X, Y -> 668 wide
    dome_c            = 334.0,   # = dome_a: the head is a true half sphere (2:1)
    dome_c_low        = 84.0,    # shallow lower dome; the halves meet at a rim seam,
                                 # the way a heat-sealed foil envelope actually is
    tuck_z            = -84.0,   # = -dome_c_low
    skin_t            = 1.2,     # drawn thickness of surface panels

    # ---------------- top plate ----------------
    top_plate_d       = 252.0,
    top_ring_d        = 198.0,
    top_plate_t       = 2.6,
    crown_pad_d       = 60.0,    # dock contact pad, in the centre of the plate
    crown_ring_od     = 50.0,
    crown_ring_id     = 30.0,

    # ---------------- visor ----------------
    visor_el          = 14.0,    # on the dome front, clear of the rim seam     # elevation of the visor centre
    visor_t           = 2.5,
    visor_u           = 5.829,   # mm per degree of azimuth at the equator (a*pi/180)
    eye_u             = 58.0,    # eye centres, visor coords
    eye_v             = 20.0,
    bar_w             = 15.0,    # one glowing bar = one LED column
    bar_h             = 54.0,
    bar_gap           = 9.0,     # gap between the two bars of one eye
    eye_rows          = 6,
    eye_pitch         = 8.3,
    mouth_n           = 9,
    mouth_w           = 104.0,
    mouth_v           = -20.0,
    mouth_sag         = 8.0,
    led_size          = 2.2,

    # ---------------- ears ----------------
    ear_az            = 62.0,    # hinge azimuth
    ear_el            = 36.0,    # hinge elevation
    ear_len           = 215.0,
    ear_w             = 110.0,
    ear_t             = 9.0,
    ear_sweep_az      = 138.0,   # the blade points back and out
    ear_sweep_el      = 30.0,
    ear_curve         = 50.0,    # how much the blade curves along its length
    ear_roll          = 26.0,    # roll about the blade axis: the fin faces up and out
    servo_l           = 13.5,
    servo_w           = 6.2,
    servo_h           = 16.0,

    # ---------------- midsection ----------------
    collar_d          = 312.0,
    collar_z0         = -108.0,
    collar_z1         = -84.0,
    core_d            = 276.0,
    core_z0           = -162.0,
    core_z1           = -108.0,
    ring_d            = 220.0,
    ring_z0           = -174.0,
    ring_z1           = -162.0,
    accent_az         = 46.0,    # orange panels, +/- this azimuth
    accent_arc        = 34.0,

    # ---------------- central nozzle (vertical thruster) ----------------
    noz_top_d         = 126.0,
    noz_bot_d         = 106.0,
    noz_bore          = 56.0,    # 46 mm prop + tip clearance
    noz_z0            = -230.0,
    noz_z1            = -174.0,
    noz_lip_d         = 118.0,
    noz_lip_t         = 11.0,
    noz_glow_z        = -218.0,

    # ---------------- side pods (horizontal thrusters) ----------------
    pod_y             = 192.0,
    pod_z             = -126.0,
    pod_d             = 82.0,
    pod_x0            = -96.0,   # rear (duct outlet, props push forward)
    pod_x1            = 46.0,
    pod_bore          = 56.0,
    pod_toe           = 4.0,     # toe-out, degrees

    # ---------------- sensors ----------------
    cam_d             = 9.0,     # camera sits in the visor notch
    cam_v             = -50.0,
    spk_d             = 22.0,

    # ---------------- motors ----------------
    motor_d           = 6.0,
    motor_l           = 15.0,
    prop_d            = 46.0,

    tentacles         = False,   # the reference has none; True brings them back
    ballast_g         = 14.0,
    helium_g_per_l    = (0.90, 1.00),
    net_buoyancy_tgt  = 3.0,
)

MASS2 = dict(
    envelope          = 21.0,    # 1.05 m2 of 12 um metallized PET + seams + valve
    top_plate         = 1.8,     # foam plate, dock contacts, steel shim
    visor             = 4.0,     # 330 x 150 arc of foam + smoked film
    face_leds         = 4.0,
    ear               = 0.8,     # each, 3 mm Depron with a film skin
    ear_servo         = 1.7,     # each
    fairing           = 9.0,     # collar, core, ring, nozzle, pods: Depron + PET
    board             = 5.0,
    battery           = 8.0,
    amp               = 1.2,
    speaker           = 2.0,
    driver            = 1.0,
    wiring            = 0.5,
    h_thruster        = 2.0,     # each
    v_thruster        = 2.5,
    misc              = 1.0,     # glue, connectors, tape
)
