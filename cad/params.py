"""OVIS-1 parametric dimensions (mm) and design assumptions.

All dimensions in millimetres.  Angles in degrees.  Values marked ASSUMPTION
must be checked against purchased hardware before final printing; see
docs/OPEN_ISSUES.md.
"""
from __future__ import annotations

import math

# --- global envelope ------------------------------------------------------
# Compact no-walking tripod: upper shell/base stack is authored in the legacy
# body frame (shell Z130-300) and shifted down by BODY_Z_SHIFT at assembly/
# reference placement.  The stand/floor in that authoring frame is
# FLOOR_BODY_Z (=60), so world floor is Z=0 and shell top is Z=240.
BODY_Z_SHIFT = -60.0
FLOOR_BODY_Z = 60.0
SHELL_Z0 = 130.0
SHELL_Z1 = 300.0
SHELL_H = SHELL_Z1 - SHELL_Z0
SHELL_W = 150.0
SHELL_D = 140.0
SHELL_WALL = 2.0

# --- footprint / tripod angular layout -----------------------------------
LEG_ANGLES_DEG = {"front_right": 30.0, "front_left": 150.0, "rear": 270.0}
# Legacy radius still used only for ballast-plate lightening holes in refs.py.
HIP_RADIUS = 48.0
LEG_FOOT_RADIUS = 65.0

# --- base / pan -----------------------------------------------------------
# Compatibility constants retained for the unrelated portal_076 script.
BASE_R = 65.0
BASE_Z1 = 120.0
TURN_R = 50.0
BASE_DECK_CENTER_HOLE_D = 54.0

PAN_MOUNT_LID_PILOT_R = 32.0
PAN_MOUNT_LID_PILOT_ANGLES_DEG = (45.0, 135.0, 225.0, 315.0)

PAN_LIMIT_DEG = 80.0
TILT_MIN_DEG = -10.0
TILT_MAX_DEG = 20.0
TILT_AXIS_Z = 205.0

# --- shell profile --------------------------------------------------------
# (z, x-radius, y-radius): egg/ovoid with exact 170 mm height, 150 x 140
# max width/depth at mid-height. Bottom is truncated for the turntable.
SHELL_LEVELS = (
    (130.0, 48.0, 44.0),
    (142.0, 62.0, 57.0),
    (160.0, 71.0, 66.0),
    (180.0, 74.5, 69.5),
    (195.0, 75.0, 70.0),
    (225.0, 75.0, 70.0),
    (250.0, 69.0, 64.0),
    (270.0, 62.0, 57.0),
    (288.0, 48.0, 44.0),
    (296.0, 38.0, 35.0),
    (300.0, 28.0, 25.0),
)


def shell_radii(z: float, inset: float = 0.0) -> tuple[float, float]:
    """Linear interpolation of the shell ovoid radii at height z."""
    zs = [row[0] for row in SHELL_LEVELS]
    if z <= zs[0]:
        rx, ry = SHELL_LEVELS[0][1], SHELL_LEVELS[0][2]
    elif z >= zs[-1]:
        rx, ry = SHELL_LEVELS[-1][1], SHELL_LEVELS[-1][2]
    else:
        rx = ry = None
        for (z0, x0, y0), (z1, x1, y1) in zip(SHELL_LEVELS, SHELL_LEVELS[1:]):
            if z0 <= z <= z1:
                t = (z - z0) / (z1 - z0)
                rx = x0 + (x1 - x0) * t
                ry = y0 + (y1 - y0) * t
                break
    return max(0.5, rx - inset), max(0.5, ry - inset)


# Front service aperture (for the tilting launcher/eye cradle).
APERTURE_W = 78.0
APERTURE_Z0 = 134.0
APERTURE_Z1 = 265.0
APERTURE_R = 16.0

# Twin vertical eye slits in the upper front bridge.
EYE_SLIT_X = 22.0
EYE_SLIT_W = 10.0
EYE_SLIT_Z0 = 268.0
EYE_SLIT_Z1 = 296.0
EYE_Z = (EYE_SLIT_Z0 + EYE_SLIT_Z1) / 2.0
CAMERA_SLIT_X = +EYE_SLIT_X   # robot right = camera lens
LED_SLIT_X = -EYE_SLIT_X      # robot left = WS2812 ring

# --- wings ----------------------------------------------------------------
WING_OFFSET_INNER = 4.5   # clearance from shell outer surface
WING_OFFSET_OUTER = 7.0   # shield outer surface radial offset (2.5 mm thick)
SHIELD_TRAVEL = 52.0      # lateral outward slide per side (pod+shield module)
SHIELD_OPEN_SIDE_X = 86.0
SHIELD_YOKE_SERVO_X = 60.0
SHIELD_YOKE_SERVO_Y = -16.5
SHIELD_YOKE_SERVO_Z0 = 212.0
SHIELD_YOKE_RADIUS = SHIELD_TRAVEL / 2.0  # 26 mm; 180 deg Scotch yoke = 52 mm travel

# --- structural attachment features (CAD completion pass) -----------------
# Side shields are carried by two integral pod-module L-arms: a beam out
# from the pod top/bottom wall to an outboard vertical flange with an M3
# clearance hole, bolted from inboard into a blind M3 pilot boss on the
# shield inner face.  Bosses sit in the side-bay opening (shell is cut away
# there): lower flange below the guard cover, upper flange above it.
SHIELD_MOUNT_Z = (175.0, 242.5)       # body-frame screw/boss centres
SHIELD_MOUNT_Y = 6.0                  # boss/arm centre in Y
SHIELD_MOUNT_HALF_Y = 4.0
SHIELD_BOSS_HALF_Z = 4.0
SHIELD_BOSS_DEPTH = 5.5               # inboard protrusion from shield inner face
SHIELD_PILOT_DEPTH = 5.3              # blind M3 pilot; M3x8 = 3.2 flange + 0.3 gap + 4.5 thread, 0.8 tip clear
SHIELD_ARM_CLEAR_GAP = 0.3            # pod flange face to shield boss face
SHIELD_ARM_X0 = (52.0, 52.0)          # embedded in pod bottom/top wall
SHIELD_FLANGE_T = 3.2                 # flange thickness along screw axis X
SHIELD_BEAM_Z = ((166.0, 171.5), (236.0, 239.0))     # lower/upper beam Z
SHIELD_FLANGE_Z = ((170.0, 180.0), (237.5, 247.5))   # lower/upper flange Z
SHIELD_SCREW = "M3x8"                 # 3.2 flange + 0.3 gap + 4.5 engagement (5.3 pilot)
# Petal-to-leg attachments: two vertical M3x8 screws per petal drop through
# a 5 mm boss on the petal into a blind pilot in an integral leg bracket
# plate directly underneath (printed faces touch; no separate loose parts).
PETAL_MOUNT_Z = (87.5, 112.5)         # boss centre heights (body frame)
PETAL_BOSS_HALF_Z = 2.5
PETAL_BOSS_HALF_Y = 5.0
PETAL_BOSS_DEPTH = 8.0                # inboard protrusion from petal inner face
PETAL_BOSS_HOLE_X = (70.5, 69.0)      # radial hole/screw axis in local +X
PETAL_BRACKET_Z = ((78.5, 85.0), (103.5, 110.0))  # 6.5 mm plates; top == boss bottom
PETAL_BRACKET_X = ((58.0, 75.0), (50.0, 73.0))    # >=2.7 mm wall outboard of pilot, clear of petal inner face
PETAL_BRACKET_HALF_Y = 5.0
PETAL_PILOT_DEPTH = 4.0               # 5 boss + 3 engagement + 1 tip clear; 2.5 mm floor
PETAL_SCREW = "M3x8"                  # 5 boss + 3 pilot engagement
# Pod guard-cover screw stations (Y,Z) in the pod module frame, M3 from outside.
# The cover carries M3 clearance holes; pod modules carry aligned blind pilots
# in local bosses/ribs.  M3x8: 2.5 mm cover + 5.5 mm engagement in 6.5 pilot.
POD_COVER_SCREWS_YZ = (
    (-2.0, 176.0), (-2.0, 232.0), (18.0, 205.0), (34.0, 176.0),
)
POD_COVER_PILOT_DEPTH = 6.5
POD_COVER_SCREW = "M3x8"
# Shell seam screw stations: (body Z, +1 front / -1 rear). M3x10 clearance
# through left lug, blind pilot in right lug; head enters from left interior.
SHELL_SEAM_STATIONS = (
    (170.0, -1.0),
    (200.0, -1.0),
    (230.0, -1.0),
    (260.0, -1.0),
    (278.0, +1.0),
)
SHELL_SEAM_SCREW = "M3x10"
SHELL_SEAM_LEFT_LUG_X = (-4.2, -0.2)   # 4.0 lug + 0.4 seam + 6.0 pilot = 10.4, 0.4 tip clear
SHELL_SEAM_RIGHT_LUG_X = (0.2, 8.0)    # 1.8 mm back wall behind blind pilot
SHELL_SEAM_PILOT_DEPTH = 6.0           # from right lug inner face; M3x10 tip X=5.8 < 6.2

# --- side pod bays cut into the shell (both sides, behind the shields) ----
# Opening clears the stowed pods/motors and the 52 mm lateral slide travel;
# the closed shield covers the Y<=48 portion, the front service aperture
# covers the rest of the travel path.  |X| >= BAY_X0 on each side.
BAY_X0 = 27.0
BAY_Y0 = -46.0
BAY_Y1 = 52.0
BAY_Z0 = 148.0
BAY_Z1 = 272.0

# --- cradle / twin-barrel pods / slide + feed mechanisms ------------------
# --- twin-barrel 6 mm BB pods (ASSUMPTIONS, tune <= a few mm by checks) ----
# Two separate pods at X=+/-POD_X, one per side wing.  Each pod has a
# vertical-stack counter-rotating flywheel pair (axles along X): wheel
# centres Z=205+/-15.8, dry vertical gap 5.6 mm (0.4 mm compression on a
# 6.0 mm plastic BB about Z=205).  POD_X=34 (not 35) so the inboard feed
# riser lanes clear the fixed central tilt servo/bearing and the pod
# inner wall; wheels X pod+/-4.5, 130/180-class motors D20x22 coaxial
# outboard (right pod X38.5..60.5), removable outer guard cover over the
# motor ends.  BB path along +Y at X=+/-34, Z=205; guide channel inner
# 6.6x6.6 mm (X pod+/-3.3, Z201.7..208.3, floor top 201.7).  Wheel axis
# at Y=32 in the *stowed carriage* frame (carriage origin = assembly
# frame at deploy offset 0); guide floor/rails/roof stop around the
# wheel window Y24..43 so no printed part touches the spinning wheels.
# Vertical gravity magazine per pod: outer Y2.5..13.5 (11 mm deep),
# inner bore 6.6x6.6 mm, walls Z208.3..252, top open; bottom BB stages
# at Y=8, Z=205 in the channel.  Feed stroke 24 mm pushes the bottom BB
# centre to the wheel nip Y=32.  Magazine holds ~7 BBs in the bore plus
# the staged BB (~8 per pod).
BB_D = 6.0                          # nominal 6 mm plastic airsoft BB diameter
POD_X = 34.0                        # barrel centreline |X| per pod (tuned, spec nominal 35)
FLYWHEEL_OD = 26.0
FLYWHEEL_R = FLYWHEEL_OD / 2.0
FLYWHEEL_WIDTH = 9.0                # along X
FLYWHEEL_GAP = 5.6                  # vertical dry gap (0.4 mm BB compression)
BB_COMPRESSION = BB_D - FLYWHEEL_GAP  # 0.4 mm
WHEEL_AXIS_Y = 32.0                 # wheel centre Y, stowed carriage frame
WHEEL_CZ = TILT_AXIS_Z              # 205: nip centre on the tilt axis height
WHEEL_DZ = 15.8                     # upper/lower wheel centre offset from Z205
WHEEL_CENTERS_Z = (WHEEL_CZ - WHEEL_DZ, WHEEL_CZ + WHEEL_DZ)  # 189.2, 220.8
MOTOR_BODY_D = 20.0                 # 130/180-class brushed DC motor reference envelope
MOTOR_BODY_L = 22.0                 # along X, outboard of each wheel
MOTOR_BODY = (MOTOR_BODY_D, MOTOR_BODY_L)
BB_CH_HALF_X = 3.3                  # guide channel half width about pod X (6.6 mm)
BB_CH_Z0 = 201.7                    # channel floor top (BB centre 205, 0.3 mm clearance)
BB_CH_Z1 = 208.3                    # channel roof underside
BB_MAG_CENTER_Y = 8.0               # magazine centre / BB staging Y (stowed carriage frame)
BB_MAG_Y0 = 2.5
BB_MAG_Y1 = 13.5
BB_MAG_Z0 = BB_CH_Z1                # 208.3: tube walls sit on the guide rails
BB_MAG_Z1 = 252.0
BB_MAG_INNER_Y0 = 4.7               # 6.6 mm bore (4.7..11.3)
BB_MAG_INNER_Y1 = 11.3
BB_MAG_HALF_W = 5.5                 # outer X pod+/-5.5 (11 mm tube)
BB_STAGING_Y = BB_MAG_CENTER_Y      # 8.0
BB_FEED_STROKE = 24.0               # staging Y8 -> wheel nip Y32
BB_CHANNEL_Y1 = 100.0               # swept-channel check extends to Y100 (stowed frame)
POD_COVER_BORE_D = 21.2             # 0.6 mm radial clearance around 20 mm motor can in cover
TRIM_BALLAST_ZONE = (-16.0, 16.0, -46.0, -39.0, 208.0, 228.0)
TRIM_BALLAST_MASS_G = 35.2          # steel density x zone volume (32x7x20 mm); TUNED for cradle COM

YOKE_BASE_R = 39.0                 # sits on turntable platform Z133.5; clears shell-lug screws
YOKE_BASE_Z0 = 133.5              # matches TURN_PLATFORM_TOP_Z (defined below)
YOKE_BASE_Z1 = 137.5  # 137.5; 4 mm base, 2 mm remains under screw counterbore
YOKE_SCREW_CB_D = 6.2              # counterbore for M3 pan-head in yoke base top
YOKE_SCREW_CB_DEPTH = 2.0
YOKE_SCREW_L = 6.0                 # 4x M3x6 into turntable blind pilots at r32

# --- servos / bearings (datasheet envelopes; verify purchased hardware) ----
# MG996R nominal envelope from the TowerPro official drawing/table: body
# 40.9 x 20.0 x 37.0 (to cover top), overall 42.7 to spline tip (spline
# 5.7), ear span 54 over ears, ear underside 26.8 from case bottom, 4 x
# dia 4 open U-slot ear holes at 50 x 10 spacing, shaft axis 10.45 from case
# centre (10.0 from the near end).  These are DATASHEET nominal values, NOT
# measurements of the supplied clone; cloned MG996Rs vary (see OPEN_ISSUES).
MG996R_CASE_L = 40.9
MG996R_CASE_W = 20.0
MG996R_CASE_H = 37.0               # case height along shaft to cover top
MG996R_SPLINE_L = 5.7              # spline projection beyond cover top
MG996R_BODY = (MG996R_CASE_L, MG996R_CASE_W, MG996R_CASE_H + MG996R_SPLINE_L)
MG996R_SHAFT_OFFSET = 10.45        # shaft axis from case centre along long axis
SG90_CASE_H = 22.5                 # case; overall ~29 with spline
SG90_BODY = (22.8, 12.2, 22.5)     # case; ~29 overall w/ spline
B608_OD = 22.0
B608_ID = 8.0
B608_H = 7.0
B608_POCKET_D = 22.15
B608_POCKET_H = 7.1
SHAFT_D = 8.0
SHAFT_HOLE_D = 8.2
M3_SCREW_D = 3.0                   # nominal M3 shank (hardware reference)
M3_CLEAR_D = 3.4
M3_PILOT_D = 2.6
M2_CLEAR_D = 2.4
M3_NUT_HEIGHT = 2.4

# --- MG996R flange/ear dimensions (official drawing nominal, NOT MEASURED) -
# Clones vary (body 40.0/40.3/40.7/40.9, case height 36.6..39, ear underside
# 26.6..28, overall with horn 42.7..47.6).  Check the purchased servo with
# calipers and update these parameters, re-run CAD/checks, and print
# pan_mount_test_coupon before printing final MG996R-interface parts.
MG996R_EAR_SPAN = 54.0
MG996R_EAR_WIDTH = MG996R_CASE_W
MG996R_EAR_THICKNESS = 2.6
MG996R_EAR_UNDERSIDE_FROM_CASE_BOTTOM = 26.8
MG996R_EAR_HOLE_D = 4.0
MG996R_EAR_HOLE_SPACING_LONG = 50.0
MG996R_EAR_HOLE_SPACING_ACROSS = 10.0
# +Y pair / -Y pair positions relative to the shaft axis for the vertical pan
# servo (derived from 50 mm long spacing and the 10.45 mm shaft offset).
MG996R_EAR_HOLE_FRONT_FROM_SHAFT = (
    -MG996R_SHAFT_OFFSET + MG996R_EAR_HOLE_SPACING_LONG / 2.0
)
MG996R_EAR_HOLE_REAR_FROM_SHAFT = (
    -MG996R_SHAFT_OFFSET - MG996R_EAR_HOLE_SPACING_LONG / 2.0
)
MG996R_EAR_TIP_FRONT_FROM_SHAFT = -MG996R_SHAFT_OFFSET + MG996R_EAR_SPAN / 2.0
MG996R_EAR_TIP_REAR_FROM_SHAFT = -MG996R_SHAFT_OFFSET - MG996R_EAR_SPAN / 2.0
MG996R_TOP_EXTENSION = MG996R_CASE_H - MG996R_EAR_UNDERSIDE_FROM_CASE_BOTTOM
# Conservative upper bound seen in clone drawings (39 mm case, 28 mm ear
# underside -> 11.0 mm above the ear underside) used to keep the pan deck clear.
MG996R_CLONE_TOP_EXTENSION_MAX = 11.0
MG996R_MOUNT_WASHER_OD = 7.0
MG996R_MOUNT_WASHER_T = 0.5
MG996R_EAR_SLOT_PM = 1.0           # mounting-slot adjustment each way (+/- mm)
PAN_EAR_SCREW_L = 12.0             # M3x12 machine screw + nut + 2 washers
TILT_EAR_SCREW_L = 10.0            # M3x10 pan-head self-threading through 2.6 ear + 0.5 washer + 0.1 gap into 8.0 blind pilot
TILT_EAR_WASHER_T = MG996R_MOUNT_WASHER_T

# --- compact hidden pan hub (replaces the visible floor tray/deck stack) ----
# The powered waist rotation is retained: a fixed printed hub (OD 86 mm)
# sits under the shell, hidden behind the three shield petals.  It encloses
# the vertical pan MG996R plus five wall-mounted electronics envelopes, carries
# the three legs on three radial pads, and presents a top ring at body Z128 on
# which the new low-profile turntable (elliptical plate Z128-130, flush with the
# shell bottom) rotates.  A screw-on bottom cap closes the hub at the floor and
# gives assembly access.  There is no floor tray, no wide base deck, no 200 g
# floor ballast plate and no visible pan block.
PAN_HORN_TOP_Z = 123.5             # top of the nominal 3.5 mm pan horn
PAN_SERVO_CASE_Z1 = PAN_HORN_TOP_Z - 6.0  # horn envelope spans case_top+2.5..+6.0
PAN_SERVO_CASE_Z0 = PAN_SERVO_CASE_Z1 - MG996R_CASE_H
PAN_SERVO_CENTER_Y = -MG996R_SHAFT_OFFSET
PAN_SERVO_EAR_Z0 = PAN_SERVO_CASE_Z0 + MG996R_EAR_UNDERSIDE_FROM_CASE_BOTTOM  # 107.3
PAN_SERVO_EAR_Z1 = PAN_SERVO_EAR_Z0 + MG996R_EAR_THICKNESS                     # 109.9
# The pan servo drops straight UP through the open hub bottom in its final
# orientation until its ear TOPS touch two integral overhead clamp bars
# (body Z109.9-115.9).  Four M3x8 pan-head screws + 0.5 mm washers enter from
# BELOW through the servo ear U-slots into blind pilots in the clamp bars, so
# the ears are clamped against the bar undersides.  No lower lands: they would
# block the case during insertion/twist-in.
PAN_CLAMP_Z0 = PAN_SERVO_EAR_Z1   # 109.9: clamp underside touches ear top
PAN_CLAMP_T = 6.0
PAN_CLAMP_Z1 = PAN_CLAMP_Z0 + PAN_CLAMP_T  # 115.9
PAN_CLAMP_PILOT_DEPTH = 5.4       # blind M3 pilot from clamp underside upward
PAN_CLAMP_BACK_WALL = PAN_CLAMP_T - PAN_CLAMP_PILOT_DEPTH  # 0.6
PAN_EAR_SCREW_L = 8.0             # M3x8 pan-head self-tapping from below
PAN_EAR_WASHER_T = MG996R_MOUNT_WASHER_T  # 0.5 under screw head below ear
PAN_EAR_SCREW_GRIP = PAN_EAR_WASHER_T + MG996R_EAR_THICKNESS  # 3.1
PAN_EAR_SCREW_ENGAGEMENT = PAN_EAR_SCREW_L - PAN_EAR_SCREW_GRIP  # 4.9
PAN_EAR_SCREW_TIP_CLEAR = PAN_CLAMP_PILOT_DEPTH - PAN_EAR_SCREW_ENGAGEMENT  # 0.5
PAN_MOUNT_SLOT_W = 2.0 * MG996R_EAR_SLOT_PM + M3_CLEAR_D
# Rounded square slot = Minkowski sum of the +/-SLOT_PM square and M3
# clearance disk; radius = SLOT_PM + M3_CLEAR_D/2 leaves >=0.2 mm shank
# clearance at every offset including diagonals.
PAN_MOUNT_SLOT_FILLET = PAN_MOUNT_SLOT_W / 2.0 - MG996R_EAR_SLOT_PM
PAN_MOUNT_TEST_COUPON_T = 4.0
PAN_MOUNT_TEST_COUPON_MARGIN = 4.0
PAN_MOUNT_TEST_COUPON_CASE_CLEAR = 0.3

HUB_R = 43.0                       # fixed hub cap OD 86 mm
HUB_WALL_T = 3.5
HUB_R_IN = HUB_R - HUB_WALL_T      # 39.5: encloses pan servo ear corners (r38.76)
HUB_Z0 = 63.0                      # body Z; world Z3: wall bottom seat on the cap
HUB_Z1 = SHELL_Z0 - 2.0            # body Z128; top bearing ring under turntable
HUB_TOP_T = 2.5
HUB_TOP_Z0 = HUB_Z1 - HUB_TOP_T    # body Z125.5 (world Z65.5): bearing ring underside
HUB_TOP_HOLE_R = 15.6              # clears rotating turntable boss r14.5 by 1.1
HUB_CABLE_NOTCH_Z1 = HUB_Z0 + 3.0  # body Z66: cable exit slot under wall at 220 deg

# Screw-on hub bottom cap (closes the hub at the floor; removable for assembly).
CAP_R = 43.0                       # same OD as hub -> 86 mm cylinder to the floor
CAP_Z0 = 60.0                      # body Z60 = world Z0 (rests on floor)
CAP_Z1 = HUB_Z0                    # body Z63 = world Z3 (touches hub bottom)
CAP_SCREW_R = 38.0                 # on the internal boss / wall ring
CAP_SCREW_ANGLES_DEG = (30.0, 150.0, 300.0)  # avoids pan rear ear path, ESP32 (188 deg) and PCA (-8 deg)
CAP_SCREW_L = 8.0                  # M3x8 countersunk screw from below, flush at floor
CAP_SCREW_CSK_D = 6.0              # 90 deg countersink head diameter at floor face
CAP_SCREW_CSK_DEPTH = 1.65         # countersink depth; 1.35 mm cap remains under head
CAP_SCREW_PILOT_DEPTH = 6.5        # blind pilot in hub boss from Z63 up to Z69.5
CAP_SCREW_ENGAGEMENT = CAP_SCREW_L - (CAP_Z1 - CAP_Z0)
CAP_SCREW_TIP_CLEAR = CAP_SCREW_PILOT_DEPTH - CAP_SCREW_ENGAGEMENT
HUB_BOSS_R = 4.0                   # internal screw bosses merged into hub wall
HUB_BOSS_Z1 = 72.0
CAP_CABLE_NOTCH_ANGLE_DEG = 220.0  # cable exit notch in cap rim (free wall arc)
CAP_CABLE_NOTCH_HALF_W = 4.0
CAP_CABLE_NOTCH_R0 = 33.0          # radial start inside cap

# Interior wall-mounted electronics envelopes inside the fixed hub (the hub is
# also the electronics bay; boards stand against the inner wall around the pan
# servo).  Each row: (name, radial angle deg, tangential width, radial
# thickness, Z height, body Z0).  Envelopes only: retention method (VHB tape /
# zip ties / small brackets) and wire routing are bench items.
HUB_ELEC_Z0 = HUB_Z0 + 0.25        # body Z63.25 (world 3.25): 0.25 above cap top
HUB_ELEC_Z1 = HUB_TOP_Z0 - 0.25    # body Z125.25 (world 65.25): 0.25 under top ring
HUB_ELEC_BOARDS = (
    ("pca9685", -8.0, 25.0, 12.0, 62.0, HUB_ELEC_Z0),
    ("esp32_s3_cam_board", 188.0, 25.0, 8.0, 50.0, HUB_ELEC_Z0),
    ("dual_flywheel_motor_driver", 90.0, 18.0, 8.0, 24.0, 78.0),
    ("buck_5v_3v3", 60.0, 15.0, 8.0, 20.0, 104.0),
    ("74ahct125_level_shifter", 120.0, 15.0, 8.0, 20.0, 104.0),
)
# Integral overhead ear clamp bars inside the hub (body Z109.9-115.9, 6 mm).
# Front bar covers the +Y ear and joins the wall through a central radial rib
# at 90 deg (between the 60/120 deg wall boards); rear chord bar spans wall to
# wall over the -Y ear.  Four blind M3 pilots at the datasheet-nominal 4-hole
# 50 x 10 mm ear pattern are cut from the bar undersides upward.
HUB_REAR_CLAMP_HALF_X = 16.0
HUB_FRONT_CLAMP_HALF_X = 9.0
HUB_FRONT_CLAMP_Y0 = MG996R_CASE_L / 2.0 + PAN_SERVO_CENTER_Y + 0.2  # 10.2, 0.2 off case
HUB_FRONT_CLAMP_Y1 = 19.5
HUB_FRONT_RIB_HALF_X = 3.2
HUB_FRONT_RIB_Y0 = HUB_FRONT_CLAMP_Y1
PAN_HORN_CLEAR_R = 12.5          # insertion clearance notch in front clamp bar (r12 horn + 0.5)
HUB_REAR_CLAMP_Y0 = -HUB_R      # clipped to hub outer radius
HUB_REAR_CLAMP_Y1 = PAN_SERVO_CENTER_Y - MG996R_CASE_L / 2.0 - 0.1  # -31.0, 0.1 off case
# Three radial leg-mounting pads on the hub (local +X radial, Y tangential).
HUB_PAD_X0 = HUB_R_IN - 0.2        # 39.3: 0.2 mm lip inside cavity, avoids tangent-face booleans
HUB_PAD_X1 = 45.0                  # flat leg mating face, r45
HUB_PAD_HALF_Y = 10.0              # matches leg-root width
HUB_PAD_Z0 = 84.0
HUB_PAD_Z1 = 110.0
HUB_LEG_PILOT_DEPTH = 5.0          # from pad face X45 inward to X40.0; 0.7 mm wall behind
LEG_ROOT_X0 = 45.0                 # mates to hub pad face
LEG_ROOT_X1 = 50.4                 # 5.4 mm thick at screw axis
LEG_ROOT_HALF_Y = 10.0
LEG_ROOT_Z0 = 84.0
LEG_ROOT_Z1 = 110.0
LEG_ROOT_SCREW_Y = 5.0
LEG_ROOT_SCREW_Z = 96.0
LEG_ROOT_SCREW_L = 10.0            # M3x10 through 5.4 root into 5.0 hub pilot (4.6 engagement, 0.4 clear)
LEG_ROOT_BACK_WALL = (HUB_PAD_X1 - HUB_LEG_PILOT_DEPTH) - HUB_PAD_X0  # 0.7

# Low-profile elliptical turntable (rotates with shell; no wide round lip).
TURN_PLATE_RX = 47.8               # just inside shell bottom outer rx=48
TURN_PLATE_RY = 43.8               # just inside shell bottom outer ry=44
TURN_PLATE_Z0 = HUB_Z1             # 128: bears on hub top ring
TURN_PLATE_Z1 = SHELL_Z0           # 130: meets shell bottom rim
TURN_BOSS_R = 14.5                 # drops through hub top hole (r15.6)
TURN_BOSS_Z0 = 119.0
TURN_POCKET_R = 12.5               # radial clearance 0.5 around r12 horn
TURN_HORN_SCREW_HOLE_R = 2.4       # central horn-screw clearance (planning)
# Raised central platform gives real screw depth for yoke and shell attachments
# while staying inside the open shell bottom (inner rx46/ry42 at body Z130).
TURN_PLATFORM_R = 40.5
TURN_PLATFORM_TOP_Z = 133.5        # 5.5 mm thick from Z128
TURN_LOBE_ANGLES_DEG = (15.0, 165.0, 195.0, 345.0)  # under shell bottom lugs
TURN_LOBE_R_IN = 38.0
TURN_LOBE_R_OUT = 44.7
TURN_LOBE_HALF_W = 3.2
TURN_LOBE_CLEAR_TO_SHELL = 0.5     # minimum design clearance to inner shell at Z130
TURN_YOKE_SCREW_ANGLES_DEG = PAN_MOUNT_LID_PILOT_ANGLES_DEG
TURN_YOKE_SCREW_R = PAN_MOUNT_LID_PILOT_R
TURN_YOKE_PILOT_DEPTH = 4.8        # blind M3 pilot from turntable platform top Z133.5
TURN_SHELL_SCREW_R = 42.7          # outside yoke base r39 + head clearance
TURN_SHELL_PILOT_DEPTH = 4.8       # blind M3 pilot in turntable lobe from Z133.5
TURN_SCREW_L = 6.0                 # M3x6 pan-head self-tapping (yoke & shell)
# Shell bottom internal lugs that bolt down into the turntable lobes.
SHELL_TURN_LUG_ANGLES_DEG = TURN_LOBE_ANGLES_DEG
SHELL_TURN_LUG_Z0 = TURN_PLATFORM_TOP_Z
SHELL_TURN_LUG_T = 3.0
SHELL_TURN_LUG_R_IN = 40.0
SHELL_TURN_LUG_HALF_W = 3.2
SHELL_TURN_SCREW = "M3x6"          # 3.0 lug + 3.0 engagement in 4.8 pilot, 1.8 tip clear

# Central tilt MG996R: shaft along +X on the tilt axis Z205.  Its shaft is
# offset from the case centre along the 40.9 mm case long axis (vertical),
# so the case centre is TILT_AXIS_Z + MG996R_SHAFT_OFFSET and spline on axis.
TILT_SERVO_CASE_CENTER_Z = TILT_AXIS_Z + MG996R_SHAFT_OFFSET
TILT_SERVO_CASE_Z0 = TILT_SERVO_CASE_CENTER_Z - MG996R_CASE_L / 2.0
TILT_SERVO_CASE_Z1 = TILT_SERVO_CASE_CENTER_Z + MG996R_CASE_L / 2.0
# Shift the 37 mm case +0.5 mm in X so its faces are X=-18.0/+19.0; this
# leaves 0.5 mm to the left pivot plate inner face (-18.5) and to the new
# right pivot plate inner face (19.5).
TILT_SERVO_X_SHIFT = 0.5
TILT_SERVO_X0 = -MG996R_CASE_H / 2.0 + TILT_SERVO_X_SHIFT
TILT_SERVO_X1 = MG996R_CASE_H / 2.0 + TILT_SERVO_X_SHIFT
# Tilt ears are in the YZ plane near the shaft end: X = case X0+26.8..+29.4
# and tabs span +/-27 mm along the vertical case long axis.
TILT_EAR_X0 = TILT_SERVO_X0 + MG996R_EAR_UNDERSIDE_FROM_CASE_BOTTOM
TILT_EAR_X1 = TILT_EAR_X0 + MG996R_EAR_THICKNESS
TILT_EAR_SPAN_Z0 = TILT_SERVO_CASE_CENTER_Z - MG996R_EAR_SPAN / 2.0
TILT_EAR_SPAN_Z1 = TILT_SERVO_CASE_CENTER_Z + MG996R_EAR_SPAN / 2.0
TILT_EAR_HOLE_Z_BOTTOM = (
    TILT_SERVO_CASE_CENTER_Z - MG996R_EAR_HOLE_SPACING_LONG / 2.0
)
TILT_EAR_HOLE_Z_TOP = (
    TILT_SERVO_CASE_CENTER_Z + MG996R_EAR_HOLE_SPACING_LONG / 2.0
)
TILT_EAR_HOLE_Y = MG996R_EAR_HOLE_SPACING_ACROSS / 2.0
TILT_SPLINE_X0 = TILT_SERVO_X1
TILT_SPLINE_X1 = TILT_SERVO_X1 + MG996R_SPLINE_L
TILT_PIVOT_BORE_D = 7.0            # clearance bore for 6 mm spline through right pivot plate
TILT_HORN_R = 12.0
TILT_HORN_T = 3.5
TILT_HORN_GAP = 0.1
# Left 608ZZ tilt bearing boss (X-27..-20) sits inboard of the left pod inner
# face (X=-27.5) with 0.5 mm clearance, so no magazine/channel notch is
# needed.  The 8 mm stub shaft passes through the bearing bore into the left
# cradle pivot plate.
TILT_BEARING_X0 = -27.0
TILT_BEARING_X1 = -20.0
TILT_BOSS_R = 14.0
TILT_PIVOT_LEFT_X0 = -19.7
TILT_PIVOT_LEFT_X1 = -18.5
TILT_PIVOT_LEFT_Z0 = 188.0
TILT_PIVOT_RIGHT_X0 = 19.5
TILT_PIVOT_RIGHT_X1 = 22.0
TILT_PIVOT_RIGHT_Z0 = 183.0
TILT_PIVOT_Z1 = 232.0
TILT_PIVOT_Y_HALF = 18.0
TILT_HORN_X0 = TILT_PIVOT_RIGHT_X1 + TILT_HORN_GAP
TILT_HORN_X1 = TILT_HORN_X0 + TILT_HORN_T
TILT_ACCESS_HOLE_D = 6.0           # driver access through right pivot plate to lower ear screws
# Fixed yoke lower/upper ear capture: BOTH clamp blocks sit on the -X side
# of the ear flange so both screw sets pull the ear against the same left
# datum face.  Each M3x10 screw passes through the 2.6 mm ear (with one 0.5 mm
# washer under its head), crosses the 0.1 mm modelled clamp gap, and engages a
# blind 8.0 mm M3 pilot; tip clearance is 1.2 mm to the pilot bottom.
TILT_EAR_CLAMP_GAP = 0.1
TILT_EAR_PILOT_DEPTH = 8.0
TILT_LOWER_BLOCK_FACE_X = TILT_EAR_X0 - TILT_EAR_CLAMP_GAP
TILT_UPPER_BLOCK_FACE_X = TILT_EAR_X0 - TILT_EAR_CLAMP_GAP
TILT_UPPER_BLOCK_X0 = TILT_UPPER_BLOCK_FACE_X - TILT_EAR_PILOT_DEPTH - 0.7
TILT_UPPER_BLOCK_X1 = TILT_UPPER_BLOCK_FACE_X
TILT_UPPER_BLOCK_Y_HALF = 15.0
TILT_UPPER_BLOCK_Z0 = TILT_SERVO_CASE_Z1 + 0.1
TILT_UPPER_BLOCK_Z1 = TILT_EAR_SPAN_Z1 + 2.05
TILT_YOKE_SADDLE_Z0 = TILT_SERVO_CASE_Z0 - 8.5  # 186.5
TILT_YOKE_SADDLE_TOP_Z = TILT_SERVO_CASE_Z0     # 195.0 supports case underside
TILT_YOKE_PLATFORM_X0 = -18.2
TILT_YOKE_PLATFORM_X1 = TILT_LOWER_BLOCK_FACE_X  # 8.7 (left of lower ear)
TILT_YOKE_PLATFORM_Y_HALF = 15.0                 # merges with both left towers
TILT_YOKE_PILLAR_X_INNER = 5.0
TILT_YOKE_PILLAR_X_OUTER = 16.0
TILT_YOKE_RIGHT_RIB_X0 = TILT_EAR_X1 + TILT_EAR_CLAMP_GAP  # 11.5
TILT_YOKE_RIGHT_RIB_X1 = 18.7
TILT_YOKE_RIGHT_RIB_Y_HALF = 1.0
TILT_YOKE_TOWER_X0 = TILT_UPPER_BLOCK_X0
TILT_YOKE_TOWER_X1 = TILT_UPPER_BLOCK_X1
TILT_YOKE_TOWER_Y0 = 10.25
TILT_YOKE_TOWER_Y1 = 15.0
TILT_YOKE_TOWER_Z0 = TILT_YOKE_SADDLE_Z0  # 186.5 on platform; clear of cradle rear-beam sweep at +20 deg
TILT_UPPER_ACCESS_HOLE_D = 5.5      # driver-bit clearance through right camera strut for Y=+5 upper ear screw
TILT_HORN_CLEARANCE = 0.3           # radial clearance notch in cradle around horn envelope
TILT_CAM_STRUT_RIGHT_Y1 = 9.0       # widened right camera strut around upper access hole
# PCA9685 moved +Y to clear the lowered pan MG996R case (old Y 7.5..32.5).
PCA9685_BOX = (-31.0, 31.0, 11.5, 36.5, 67.25, 79.25)  # body frame; world Z 7.25..19.25
FIT_COUPON_MG996R_CLEAR = 0.25      # per side around nominal case in coupon gauge
FIT_COUPON_SG90_CLEAR = 0.1

# --- fit coupon / print bed ------------------------------------------------
COUPON_SIZE = (90.0, 70.0, 8.0)
PRINTER_BED = (220.0, 220.0, 250.0)
PLA_PLUS_DENSITY = 1.24   # g/cm^3
PETG_DENSITY = 1.27       # g/cm^3
TPU_DENSITY = 1.21        # g/cm^3

# Approximate slicer mass factor relative to solid volume for the print
# settings in the brief (2 walls 15% infill; brackets 4 walls 30%).  This is
# a planning estimate, NOT a slicer result - label as estimate everywhere.
PRINT_MASS_FACTOR_SHELL = 0.32
PRINT_MASS_FACTOR_BRACKET = 0.48

# --- reference envelopes (approximate, not printed) -----------------------
WS2812_RING_OD = 28.0
WS2812_RING_ID = 18.0
BALLAST_PLATE_R = 60.5
BALLAST_PLATE_T = 3.0
BALLAST_HIP_HOLE_R = 14.0
BALLAST_ARM_NOTCH_Y = 7.2
BALLAST_ARM_NOTCH_X0 = 19.5
BALLAST_STEEL_DENSITY = 7.85

# --- compact stationary tripod legs, shield petals, slide pods (body frame) --
PETAL_ANGLES_DEG = LEG_ANGLES_DEG

# --- per-pod feed + shield slide drives -------------------------------------
FEED_SERVO_Z0 = 238.0         # on top of pod module
POD_FEED_SERVO_Y = -4.0        # per-pod feed SG90 axis Y (case spans -10.1..+2.1)
FEED_CRANK_R = 12.0
SLIDE_SERVO_Z0 = SHIELD_YOKE_SERVO_Z0
SLIDE_CRANK_Z0 = 243.0         # arm plane above pod top
BASE_DECK_R = 54.0
BASE_TRAY_R = 61.0


def hip_xy(name: str) -> tuple[float, float]:
    """Legacy hole-centre helper reused by refs.py ballast lightening cuts."""
    a = math.radians(LEG_ANGLES_DEG[name])
    return HIP_RADIUS * math.cos(a), HIP_RADIUS * math.sin(a)
