"""Reference (non-printed) component envelopes for the stationary OVIS-1.

All shapes are returned in world coordinates (world floor Z=0 after the
body-frame shift P.BODY_Z_SHIFT=-60).  Dimensions remain modelling
assumptions/envelopes, not measurements of purchased parts.
"""
from __future__ import annotations

from dataclasses import dataclass
import math

import cadquery as cq

import params as P
from util import box, cyl, cyl_x, cyl_y


@dataclass
class Ref:
    name: str
    shape: cq.Workplane
    category: str
    mass_g: float
    material: str = "reference"
    note: str = ""


def _w(shape):
    return shape.translate((0.0, 0.0, P.BODY_Z_SHIFT))


def _tilt_body(shape, deg):
    if abs(deg) < 1e-9:
        return shape
    return shape.rotate((0.0, 0.0, P.TILT_AXIS_Z), (1.0, 0.0, P.TILT_AXIS_Z), deg)


def _dx(side: str, offset: float) -> float:
    return offset if side == "right" else -offset


# ---------------------------------------------------------------------------
# Servo envelopes
# ---------------------------------------------------------------------------

def pan_servo():
    """Vertical pan MG996R (official datasheet nominal, NOT measured)."""
    cy = P.PAN_SERVO_CENTER_Y
    z0 = P.PAN_SERVO_CASE_Z0
    z1 = P.PAN_SERVO_CASE_Z1
    half_l = P.MG996R_CASE_L / 2.0
    half_w = P.MG996R_CASE_W / 2.0
    ear_half_w = P.MG996R_EAR_WIDTH / 2.0
    ear_half_span = P.MG996R_EAR_SPAN / 2.0
    ear_z0 = z0 + P.MG996R_EAR_UNDERSIDE_FROM_CASE_BOTTOM
    ear_z1 = ear_z0 + P.MG996R_EAR_THICKNESS
    case = box(-half_w, half_w, cy - half_l, cy + half_l, z0, z1)
    ears = box(-ear_half_w, ear_half_w, cy + half_l, cy + ear_half_span, ear_z0, ear_z1)
    ears = ears.union(box(-ear_half_w, ear_half_w, cy - ear_half_span, cy - half_l, ear_z0, ear_z1))
    shape = case.union(ears)
    hole_r = P.MG996R_EAR_HOLE_D / 2.0
    for sx in (-1.0, 1.0):
        hx = sx * P.MG996R_EAR_HOLE_SPACING_ACROSS / 2.0
        # Front U-slot: hole tangent to ear tip, open toward +Y.
        hy_f = P.MG996R_EAR_HOLE_FRONT_FROM_SHAFT
        shape = shape.cut(cyl(hx, hy_f, hole_r, ear_z0 - 1.0, ear_z1 + 1.0))
        shape = shape.cut(box(hx - hole_r, hx + hole_r, hy_f, cy + ear_half_span + 0.5,
                              ear_z0 - 1.0, ear_z1 + 1.0))
        # Rear U-slot: open toward -Y.
        hy_r = P.MG996R_EAR_HOLE_REAR_FROM_SHAFT
        shape = shape.cut(cyl(hx, hy_r, hole_r, ear_z0 - 1.0, ear_z1 + 1.0))
        shape = shape.cut(box(hx - hole_r, hx + hole_r, cy - ear_half_span - 0.5, hy_r,
                              ear_z0 - 1.0, ear_z1 + 1.0))
    spline = cyl(0.0, 0.0, 3.0, z1, P.PAN_SERVO_CASE_Z1 + P.MG996R_SPLINE_L)
    # Horn envelope (nominal 24 mm disc, 3.5 mm thick) for clearance checks.
    horn = cyl(0.0, 0.0, 12.0, z1 + 2.5, z1 + 6.0)
    return Ref("pan_mg996r", _w(shape.union(spline).union(horn)), "servo", 55.0, "MG996R",
               "vertical pan servo inside the fixed hidden tripod_hub; official datasheet nominal "
               "envelope (case 40.9x20x37 + 5.7 spline, open U-slot ears, 24x3.5 horn); NOT measured - "
               "verify purchased clone with calipers and pan_mount_test_coupon")


def tilt_servo():
    """Central tilt MG996R on fixed yoke pedestal, spline +X on tilt axis.

    Official datasheet nominal envelope (NOT measured): shaft axis is offset
    +MG996R_SHAFT_OFFSET in Z from the case centre so the spline lies on the
    tilt axis; case shifted +X so both faces clear the cradle pivot plates by
    0.5 mm.  Ears are open U-slot tabs in the YZ plane at X 8.8..11.4.
    """
    half_w = P.MG996R_CASE_W / 2.0
    ear_half_w = P.MG996R_EAR_WIDTH / 2.0
    case = box(P.TILT_SERVO_X0, P.TILT_SERVO_X1, -half_w, half_w,
               P.TILT_SERVO_CASE_Z0, P.TILT_SERVO_CASE_Z1)
    ears = box(P.TILT_EAR_X0, P.TILT_EAR_X1, -ear_half_w, ear_half_w,
               P.TILT_EAR_SPAN_Z0, P.TILT_EAR_SPAN_Z1)
    shape = case.union(ears)
    hole_r = P.MG996R_EAR_HOLE_D / 2.0
    for sy in (-1.0, 1.0):
        yy = sy * P.TILT_EAR_HOLE_Y
        for z_hole, z_tip in ((P.TILT_EAR_HOLE_Z_BOTTOM, P.TILT_EAR_SPAN_Z0 - 0.5),
                              (P.TILT_EAR_HOLE_Z_TOP, P.TILT_EAR_SPAN_Z1 + 0.5)):
            shape = shape.cut(cyl_x(yy, z_hole, hole_r, P.TILT_EAR_X0 - 1.0, P.TILT_EAR_X1 + 1.0))
            z0, z1 = sorted((z_hole, z_tip))
            shape = shape.cut(box(P.TILT_EAR_X0 - 1.0, P.TILT_EAR_X1 + 1.0,
                                  yy - hole_r, yy + hole_r, z0, z1))
    spline = cyl_x(0.0, P.TILT_AXIS_Z, 3.0, P.TILT_SPLINE_X0, P.TILT_SPLINE_X1)
    horn = cyl_x(0.0, P.TILT_AXIS_Z, P.TILT_HORN_R, P.TILT_HORN_X0, P.TILT_HORN_X1)
    return Ref("tilt_mg996r", _w(shape.union(spline).union(horn)), "servo", 55.0, "MG996R",
               "central tilt servo on fixed tilt_yoke pedestal (world axis Z145); official "
               "datasheet nominal envelope with open U-slot ears, spline +X to cradle right "
               "pivot plate bore, and 24x3.5 horn envelope outside plate; NOT measured - "
               "verify purchased clone before final printing/running; PCA9685 ch1")


def slide_servos_body(offset: float = 0.0):
    """Two SG90 slide servos fixed on the tilting cradle, one per side.

    Shaft vertical; case rotated 90 deg (22.8 mm along X, 12.2 mm along Y).
    Axis at (X=+/-60,Y=-16.5), body Z212-234.5; radius-5.5 crank hub clears the
    moving feed SG90 case (min Y=-10.1) by 0.9 mm.
    They stay fixed to the cradle; only their crank rotates (see slide_crank_at).
    """
    out = []
    for side, sx in (("right", 1.0), ("left", -1.0)):
        cx = sx * P.SHIELD_YOKE_SERVO_X
        cy = P.SHIELD_YOKE_SERVO_Y
        z0 = P.SLIDE_SERVO_Z0
        z1 = z0 + P.SG90_CASE_H
        # Rotated 90 deg: 22.8 mm case axis along X, 12.2 mm width along Y,
        # so the servo sits close behind the stowed pod rear wall (Y=-8).
        case = box(cx - P.SG90_BODY[0] / 2.0, cx + P.SG90_BODY[0] / 2.0,
                   cy - P.SG90_BODY[1] / 2.0, cy + P.SG90_BODY[1] / 2.0,
                   z0, z1)
        spline = cyl(cx, cy, 2.45, z1 - 0.3, P.SLIDE_CRANK_Z0 + 0.2)
        out.append(Ref(f"slide_sg90_{side}", _w(case.union(spline)), "servo", 9.0, "SG90",
                       "fixed on cradle rear shelf; shaft up; 180 deg Scotch-yoke crank r26 "
                       "drives lateral module travel 52 mm (PCA9685 ch3 right / ch4 left)"))
    return out


def feed_servos_body(offset: float = 0.0):
    """One SG90 feed servo on top of each moving pod module, shaft up.

    Axis local (X=POD_X +/- offset, Y=-4), case Y -10.1..+2.1, body
    Z238-260.5, spline to 267.4.  Both feed servos are wired in parallel to
    PCA9685 ch2 (same 1500/1050 us pulse) so they push simultaneously.
    """
    out = []
    for side, sx in (("right", 1.0), ("left", -1.0)):
        px = sx * P.POD_X + _dx(side, offset)
        cy = P.POD_FEED_SERVO_Y
        z0 = P.FEED_SERVO_Z0
        z1 = z0 + P.SG90_CASE_H
        case = box(px - P.SG90_BODY[0] / 2.0, px + P.SG90_BODY[0] / 2.0,
                   cy - P.SG90_BODY[1] / 2.0, cy + P.SG90_BODY[1] / 2.0,
                   z0, z1)
        spline = cyl(px, cy, 2.45, z1 - 0.3, 267.4)
        out.append(Ref(f"feed_sg90_{side}", case.union(spline), "servo", 9.0, "SG90",
                       "shaft-up on pod-module top shelf; travels with shield/pod; both feed "
                       "servos parallel on PCA9685 ch2; drives per-pod 24 mm pusher stroke"))
    return out


# ---------------------------------------------------------------------------
# Electronics references (vertical wall-mounted inside the fixed hub)
# ---------------------------------------------------------------------------

_ELEC_META = {
    "pca9685": (12.0, "PCA9685 16-ch", "servo/pwm driver; planning envelope 62x25x12"),
    "esp32_s3_cam_board": (18.0, "Freenove ESP32-S3-WROOM CAM",
                           "envelope 50x25x8; camera head on FPC to tilting cradle"),
    "dual_flywheel_motor_driver": (12.0, "dual H-bridge / dual MOSFET motor driver",
                                   "planning envelope 24x18x8; must drive FOUR pod motors; verify board/current on bench"),
    "buck_5v_3v3": (8.0, "buck converter module",
                    "stack/module envelope 20x15x8; verify board"),
    "74ahct125_level_shifter": (5.0, "74AHCT125 module",
                                "LED ring level shifter 20x15x8; <=25% brightness in firmware"),
}


def _hub_wall_board(angle_deg, width, thickness, z0, z1):
    """Board envelope standing against the hub inner wall at radial angle.

    Local frame: +X radial.  The outer face x = sqrt(R_IN^2 - (w/2)^2) makes
    the two outer radial corners touch the inner wall (r = HUB_R_IN) with a
    small chordal gap at the middle; thickness runs inward; width tangential.
    """
    r_out = math.sqrt(P.HUB_R_IN ** 2 - (width / 2.0) ** 2)
    b = box(r_out - thickness, r_out, -width / 2.0, width / 2.0, z0, z1)
    return b.rotate((0.0, 0.0, 0.0), (0.0, 0.0, 1.0), angle_deg)


def electronics_refs():
    r = []
    for name, ang, width, thick, height, z0 in P.HUB_ELEC_BOARDS:
        mass, mat, note = _ELEC_META[name]
        s = _hub_wall_board(ang, width, thick, z0, z0 + height)
        r.append(Ref(name, _w(s), "electronics", mass, mat,
                     note + f"; fixed in hidden hub, wall-mounted at {ang:g} deg "
                            "(planning envelope, retention/wiring bench check)"))
    return r

def _ring_x(y, z, r_out, r_in, x0, x1):
    return cyl_x(y, z, r_out, x0, x1).cut(cyl_x(y, z, r_in, x0 - 1.0, x1 + 1.0))


def tilt_bearing():
    # Bearing + boss sit wholly inboard of the left pod's innermost face
    # (X=-27.5), so neither the magazine nor the BB channel is notched.
    bearing = Ref("tilt_608zz_left",
                  _w(_ring_x(0.0, P.TILT_AXIS_Z, P.B608_OD / 2.0, P.B608_ID / 2.0,
                             P.TILT_BEARING_X0, P.TILT_BEARING_X1)),
                  "bearing", 12.0, "608ZZ steel")
    stub = Ref("tilt_stub_shaft_left",
               _w(cyl_x(0.0, P.TILT_AXIS_Z, P.SHAFT_D / 2.0,
                        P.TILT_BEARING_X0, P.TILT_PIVOT_LEFT_X1)),
               "shaft", 4.0, "8 mm shaft",
               "cradle left stub shaft: through 608ZZ bore into cradle left pivot plate hole")
    return [bearing, stub]


# ---------------------------------------------------------------------------
# Camera / LED ring (tilt with cradle)
# ---------------------------------------------------------------------------

def camera_refs_body():
    cam = Ref("camera_module_ov2640", box(P.CAMERA_SLIT_X - 10.0, P.CAMERA_SLIT_X + 10.0,
                                          5.5, 15.5, P.EYE_Z - 10.0, P.EYE_Z + 10.0),
              "camera", 10.0, "OV2640/OV5640 camera head",
              "behind right eye slit; FPC tail to ESP32 board on the hub cavity wall")
    lens = Ref("camera_lens_tube", cyl_y(P.CAMERA_SLIT_X, P.EYE_Z, 6.0, 15.5, 27.5),
               "camera", 2.0, "lens barrel", "front element ~20 mm behind inner shell at world Z222")
    ring = Ref("ws2812_ring", cyl_y(P.LED_SLIT_X, P.EYE_Z, P.WS2812_RING_OD / 2.0, 5.5, 9.5)
               .cut(cyl_y(P.LED_SLIT_X, P.EYE_Z, P.WS2812_RING_ID / 2.0, 4.5, 10.5)),
               "led", 5.0, "WS2812 16-LED ring Ø28/Ø18",
               "behind left eye slit on camera-mount bar; 74AHCT125 level shifted")
    return [cam, lens, ring]


def camera_refs(tilt_deg: float = 0.0):
    return [Ref(r.name, _w(_tilt_body(r.shape, tilt_deg)), r.category, r.mass_g, r.material, r.note)
            for r in camera_refs_body()]


# ---------------------------------------------------------------------------
# Launcher motors / flywheels (tilt/move with each pod module)
# ---------------------------------------------------------------------------

def launcher_motor_refs_body(offset: float = 0.0):
    refs = []
    for side, sx in (("left", -1.0), ("right", 1.0)):
        px = sx * P.POD_X + _dx(side, offset)
        x_in = px + sx * (P.FLYWHEEL_WIDTH / 2.0)
        x_out = x_in + sx * P.MOTOR_BODY_L
        for vert, cz in (("lower", P.WHEEL_CENTERS_Z[0]), ("upper", P.WHEEL_CENTERS_Z[1])):
            body = cyl_x(P.WHEEL_AXIS_Y, cz, P.MOTOR_BODY_D / 2.0, x_in, x_out)
            refs.append(Ref(f"launcher_motor_{side}_{vert}", body, "launcher_motor", 20.0,
                            "5 V brushed DC motor",
                            "D20 x 22 mm along X outboard of wheel; pod pair counter-rotates; "
                            "verify actual motor current for 4 motors"))
    return refs


def flywheel_refs_body(offset: float = 0.0):
    refs = []
    for side, sx in (("left", -1.0), ("right", 1.0)):
        px = sx * P.POD_X + _dx(side, offset)
        for vert, cz in (("lower", P.WHEEL_CENTERS_Z[0]), ("upper", P.WHEEL_CENTERS_Z[1])):
            wheel = cyl_x(P.WHEEL_AXIS_Y, cz, P.FLYWHEEL_R,
                          px - P.FLYWHEEL_WIDTH / 2.0, px + P.FLYWHEEL_WIDTH / 2.0)
            refs.append(Ref(f"flywheel_{side}_{vert}", wheel, "flywheel", 5.0,
                            "flywheel OD26 x 9 mm",
                            "vertical-stack pair per pod; 5.6 mm dry gap -> 0.4 mm planned "
                            "compression on 6.0 mm plastic BB"))
    return refs


def launcher_refs(opened: bool = False, slide_offset: float | None = None, tilt_deg: float = 0.0):
    off = P.SHIELD_TRAVEL if opened else 0.0
    if slide_offset is not None:
        off = float(slide_offset)
    base = launcher_motor_refs_body(off) + flywheel_refs_body(off)
    return [Ref(r.name, _w(_tilt_body(r.shape, tilt_deg)), r.category, r.mass_g, r.material, r.note)
            for r in base]


def feed_servos(opened: bool = False, slide_offset: float | None = None, tilt_deg: float = 0.0):
    off = P.SHIELD_TRAVEL if opened else 0.0
    if slide_offset is not None:
        off = float(slide_offset)
    return [Ref(r.name, _w(_tilt_body(r.shape, tilt_deg)), r.category, r.mass_g, r.material, r.note)
            for r in feed_servos_body(off)]


def slide_servos(tilt_deg: float = 0.0):
    # slide_servos_body already shifted; re-tilt world around world axis
    return [Ref(r.name, _tilt_world(r.shape, tilt_deg), r.category, r.mass_g, r.material, r.note)
            for r in slide_servos_body(0.0)]


def _tilt_world(shape, tilt_deg):
    if abs(tilt_deg) < 1e-9:
        return shape
    z = P.TILT_AXIS_Z + P.BODY_Z_SHIFT
    return shape.rotate((0.0, 0.0, z), (1.0, 0.0, z), tilt_deg)


def trim_ballast_ref(tilt_deg: float = 0.0):
    x0, x1, y0, y1, z0, z1 = P.TRIM_BALLAST_ZONE
    s = box(x0, x1, y0, y1, z0, z1)
    return Ref("trim_ballast_steel", _w(_tilt_body(s, tilt_deg)), "trim_ballast",
               P.TRIM_BALLAST_MASS_G, "steel ballast (trim)",
               "captive trim mass on cradle rear shelf; tune after weighing real parts")


# ---------------------------------------------------------------------------
# Convenience list
# ---------------------------------------------------------------------------

TILT_REF_PREFIXES = ("camera_", "flywheel_", "launcher_motor_", "feed_sg90_",
                     "slide_sg90_", "ws2812_")


def stationary_refs(include_launcher=True, include_camera=True,
                    include_trim_ballast=True, opened=False, slide_offset=None, tilt_deg=0.0):
    refs = [pan_servo(), tilt_servo()]
    refs += tilt_bearing()
    refs += electronics_refs()
    refs += slide_servos(tilt_deg)
    refs += feed_servos(opened=opened, slide_offset=slide_offset, tilt_deg=tilt_deg)
    if include_camera:
        refs += camera_refs(tilt_deg)
    if include_launcher:
        refs += launcher_refs(opened=opened, slide_offset=slide_offset, tilt_deg=tilt_deg)
    if include_trim_ballast:
        refs.append(trim_ballast_ref(tilt_deg))
    return refs
