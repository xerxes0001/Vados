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

YOKE_BASE_R = 40.0
YOKE_BASE_Z0 = 130.0
YOKE_BASE_Z1 = 134.0

# --- servos / bearings (ASSUMPTION: verify with purchased parts) ----------
MG996R_BODY = (40.7, 19.7, 42.9)   # overall L x W x H INCLUDING spline
MG996R_CASE_H = 36.0               # case height along shaft; spline adds ~6.9
MG996R_SPLINE_L = 6.9
MG996R_SHAFT_OFFSET = 10.5         # TYPICAL_UNMEASURED; shaft axis from case centre along long axis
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

# --- MG996R flange/ear dimensions (TYPICAL_UNMEASURED, NOT MEASURED) -------
# Supplied by user as provisional typical MG996R values because the purchased
# servo has not been received/measured.  Clones vary; check ear thickness, ear
# underside height and hole size first with calipers when the servo arrives,
# then update these parameters and re-run build/checks before printing the
# final pan mounts or final base_deck.  Do NOT mark the mount physically
# verified from these values alone.
MG996R_EAR_SPAN = 54.0                     # TYPICAL_UNMEASURED; tip-to-tip along long axis
MG996R_EAR_WIDTH = 19.7                    # TYPICAL_UNMEASURED; across short axis
MG996R_EAR_THICKNESS = 2.5                 # TYPICAL_UNMEASURED
MG996R_EAR_UNDERSIDE_FROM_CASE_BOTTOM = 28.0  # TYPICAL_UNMEASURED
MG996R_EAR_HOLE_D = 4.5                    # TYPICAL_UNMEASURED
MG996R_EAR_HOLE_SPACING_LONG = 49.5        # TYPICAL_UNMEASURED
MG996R_EAR_HOLE_SPACING_ACROSS = 10.0      # TYPICAL_UNMEASURED
MG996R_EAR_HOLE_FRONT_FROM_SHAFT = 14.25   # TYPICAL_UNMEASURED; +Y pair from shaft axis
MG996R_EAR_HOLE_REAR_FROM_SHAFT = 35.25    # TYPICAL_UNMEASURED; -Y pair from shaft axis
MG996R_MOUNT_SCREW = "M3"                  # TYPICAL_UNMEASURED; M3 with washers
MG996R_MOUNT_USES_WASHERS = True
MG996R_EAR_SLOT_PM = 1.0                   # mounting-slot adjustment each way (+/- mm)

# Vertical pan MG996R placement in the stationary base (front = +Y, shaft on
# the Z axis).  All positions derive from the MG996R parameters above.
PAN_SERVO_CASE_Z0 = 80.0
PAN_SERVO_CASE_Z1 = PAN_SERVO_CASE_Z0 + MG996R_CASE_H
PAN_SERVO_CENTER_Y = -MG996R_SHAFT_OFFSET
# Central tilt MG996R: shaft along +X on the tilt axis Z205.  Its shaft is
# offset from the case centre along the 40.7 mm case long axis (which runs
# vertically here), so the case sits 10.5 mm ABOVE the tilt axis: shaft at
# case centre - MG996R_SHAFT_OFFSET.  The yoke saddle top meets case bottom.
TILT_SERVO_CASE_CENTER_Z = TILT_AXIS_Z + MG996R_SHAFT_OFFSET
TILT_SERVO_CASE_Z0 = TILT_SERVO_CASE_CENTER_Z - MG996R_BODY[0] / 2.0
TILT_SERVO_CASE_Z1 = TILT_SERVO_CASE_CENTER_Z + MG996R_BODY[0] / 2.0
# Left 608ZZ tilt bearing boss sits wholly inboard of the left pod inner face
# (X=-27.5) so no magazine/channel notch is needed.  The 8 mm stub shaft
# passes through the bearing bore into the left cradle pivot plate.
TILT_BEARING_X0 = -27.0
TILT_BEARING_X1 = -20.0
TILT_BOSS_R = 14.0
TILT_PIVOT_LEFT_X0 = -19.7
TILT_PIVOT_LEFT_X1 = -18.5

# Stationary split pan-mount (left/right halves).  Each half bolts to the
# base_deck underside and captures two MG996R ear holes with cross-slots.
PAN_MOUNT_LAND_T = 4.0
PAN_MOUNT_LAND_TOP_Z = PAN_SERVO_CASE_Z0 + MG996R_EAR_UNDERSIDE_FROM_CASE_BOTTOM
PAN_MOUNT_LAND_Z0 = PAN_MOUNT_LAND_TOP_Z - PAN_MOUNT_LAND_T
# Cross-slot width slightly exceeds the provisional ear-hole diameter (4.8 mm)
# so a real M3 screw shaft can reach +/-1 mm in both long and across directions,
# including diagonal combinations; washers (OD ~7 mm) still cover the slot arms.
PAN_MOUNT_SLOT_W = max(M3_CLEAR_D, MG996R_EAR_HOLE_D + 0.3)
PAN_MOUNT_TAB_HALF_X = 5.0
PAN_MOUNT_TAB_HALF_Y = 5.0
PAN_MOUNT_TAB_Z0 = 112.0  # underside of base_deck top (body Z116)
PAN_MOUNT_TAB_Z1 = 116.0  # base_deck underside
PAN_MOUNT_TEST_COUPON_T = 4.0
PAN_MOUNT_TEST_COUPON_MARGIN = 2.0
PAN_MOUNT_TEST_COUPON_CASE_CLEAR = 0.3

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
