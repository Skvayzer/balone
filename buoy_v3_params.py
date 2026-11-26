"""Buoy Home Mk3 - the upgraded prototype, proportioned on the reference model.

Shape comes from the Snowball desk-toy STLs, measured and normalised to the
head radius R:

    head shell   hemisphere, 2R wide x R tall  (exactly 2:1)
    head cap     oval, 0.60R x 0.53R half-size, over the top 27 percent
    torso        0.57R radius, 0.44R tall, starting at the equator
    thrusters    three identical, at 120 deg, tilted 45 deg down and out
    side flaps   two per side at +/-90 deg, sweeping out and DOWN, tip at 1.22R

Deviations from the toy, and why this has to fly:
  * the head IS the balloon.  Its shell is a heat-sealed 12 um metallized PET
    envelope holding 190-220 L of helium, closed under the equator by a shallow
    dish; everything else hangs off it.
  * the toy's torso is 0.86R across and solid.  Here it is the same shape scaled
    to 0.45R - a gondola in 3 mm Depron with a film fairing, just big enough for
    the battery, board, amp and speaker.
  * the toy's three rocket nozzles become three 90 mm propellers on short carbon
    arms with wire guard rings, tilted 20 deg below horizontal.  Large and slow
    is what makes them quiet: tip speed about 14 m/s instead of 70+ m/s for the
    tiny coreless motors in Mk1.
  * the flap linkage is a single hinge and a 2.2 g servo, not the toy's piston
    and wheel assembly.

Payload comes from the upgrade brief: 1S 2000 mAh, a 16 x 10 animated pixel
face, and three quiet brushless thrusters with 90 mm props.
Coordinates: origin at the centre of the head, +X forward, +Y left, +Z up.
"""

R = 452.0        # head radius; everything below is keyed to it

V3 = dict(
    # ---------------- envelope ----------------
    dome_a            = R,
    dome_c            = R,              # hemisphere: the head is exactly 2:1
    dome_c_low        = 0.15 * R,       # shallow closing dish, hidden by the torso
    tuck_z            = -0.15 * R,
    film_gsm          = 16.7,           # 12 um metallized PET
    seam_factor       = 1.15,

    # ---------------- head cap ----------------
    cap_rx            = 0.60 * R,       # oval, longer front-to-back
    cap_ry            = 0.53 * R,
    cap_z0            = 0.73 * R,
    top_plate_t       = 3.0,
    crown_ring_od     = 0.16 * R,
    crown_ring_id     = 0.09 * R,

    # ---------------- visor and pixel face ----------------
    visor_el          = 24.0,           # centred where the toy's eyes sit
    visor_t           = 3.0,
    visor_half_az     = 37.0,           # degrees each side of centre
    visor_up          = 0.36 * R,       # arc above the centre
    visor_down        = 0.32 * R,
    #  The face fills the visor: 16 x 7 chunky pixels at 32 mm pitch = 512 x 224 mm.
    #  At that pitch a cut LED strip would be 3.6 m and 50 g, so the pixels are
    #  individual WS2812B-2020 parts on a 32 AWG wire harness behind the
    #  diffuser - lighter than the strip and readable right across a room.
    matrix_cols       = 16,
    matrix_rows       = 7,
    matrix_pitch      = 32.0,
    matrix_v          = 40.0,
    pixel_size        = 24.0,           # diffused dot, 8 mm gap between dots
    expression        = "happy",

    # ---------------- side flaps (two per side) ----------------
    flap_az           = 90.0,           # on the sides, like the toy
    flap_split        = 12.0,            # the pair sits either side of that
    flap_el0          = 46.0,           # root, where it leaves the slot
    flap_el1          = 16.0,           # tip, just outside the widest point
    flap_r0           = 0.97 * R,
    flap_r1           = 1.27 * R,
    flap_w0           = 0.42 * R,
    flap_w1           = 0.20 * R,
    flap_t0           = 0.070 * R,
    flap_t1           = 0.030 * R,
    servo_l           = 20.0,
    servo_w           = 8.5,
    servo_h           = 22.0,

    # ---------------- gondola ----------------
    #  The reference torso is 0.86R across.  That is a desk toy; here the torso
    #  is a gondola that has to fly, so the same shell is scaled to 0.45R - just
    #  big enough for the battery, board, amp and speaker - in 3 mm Depron with
    #  a 25 um PET fairing.
    torso_scale       = 0.58,           # relative to the reference head scale
    torso_z1          = -0.02 * R,      # top, tucked under the envelope
    accent_az         = 42.0,
    accent_arc        = 30.0,

    # ---------------- propulsion: three quiet propellers ----------------
    #  Not ducted rockets: three 90 mm props turning slowly, each on a short
    #  carbon arm with a wire guard ring.  Tip speed at cruise is about 14 m/s
    #  against 70+ m/s for a 46 mm coreless motor, which is the whole point -
    #  noise rises steeply with tip speed.  The axes are tilted 20 deg below
    #  horizontal so the three together give forward, sideways, yaw AND a gentle
    #  push up or down (bidirectional 1S ESCs), with no separate lift fan.
    thr_n             = 3,
    thr_az0           = 0.0,            # one points forward
    thr_tilt          = 20.0,           # degrees below horizontal
    thr_r             = 0.60 * R,       # prop hub, radius from the axis
    thr_z             = -0.42 * R,
    pod_scale         = 0.34,           # reference nacelle, reused as a motor pod
    prop_d            = 90.0,
    guard_gap         = 9.0,            # prop tip to guard ring
    guard_wire        = 4.0,            # 1 mm carbon rod in a foam fairing
    arm_d             = 9.0,
    motor_d           = 14.0,           # 1104-class outrunner
    motor_l           = 16.0,
    cruise_v          = (0.3, 0.5),     # m/s
    drag_cd           = 0.5,

    # ---------------- sensors ----------------
    cam_d             = 12.0,
    spk_d             = 30.0,

    ballast_g         = 40.0,
    helium_g_per_l    = (0.90, 0.95),
    net_buoyancy_tgt  = 3.0,
)

MASS3 = dict(
    # the envelope's mass is computed from the modelled surface area
    top_plate         = 2.5,
    visor             = 7.0,
    pixel_face        = 18.0,    # 112 LEDs, wire harness, foam backing, diffuser
    flap              = 1.1,     # each, four of them
    flap_servo        = 2.2,     # each, two of them
    gondola           = 12.0,    # 3 mm Depron tray + 25 um PET fairing
    board             = 5.0,
    battery           = 42.0,    # 1S 2000 mAh
    amp               = 1.2,
    speaker           = 3.0,
    thruster          = 5.5,     # each: brushless motor + 90 mm prop + 1S ESC
    guard             = 1.5,     # each: wire guard ring + arm
    wiring            = 3.0,
    misc              = 2.0,
)
