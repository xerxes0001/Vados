"""Printable stationary OVIS-1 parts, built in the assembly frame (mm).

Front = +Y, robot right = +X, up = +Z.  Origin is the floor point on the pan
axis.  Functions return CadQuery Workplane solids; parts that are printed
three times (legs) are built in a canonical local frame and placed by the
assembly module.
"""
from __future__ import annotations

from functools import lru_cache
import math

import cadquery as cq

import params as P
from util import (
    bbox,
    beam_between,
    box,
    cyl,
    cyl_x,
    cyl_y,
    loft_ellipses,
    prism_xz,
    prism_yz,
    rounded_prism_xz,
    rounded_prism_yz,
    rounded_slab,
    union_all,
)


# ---------------------------------------------------------------------------
# Shell
# ---------------------------------------------------------------------------


def _loft_profile(zs, inset=0.0):
    wires = []
    for z in zs:
        rx, ry = P.shell_radii(z, inset)
        wires.append(
            cq.Workplane("XY").workplane(offset=z).ellipse(rx, ry).val()
        )
    return cq.Workplane("XY").add(cq.Solid.makeLoft(wires, ruled=False))


@lru_cache(maxsize=1)
def shell_halves():
    """Return (shell_left, shell_right), split along the X=0 seam.

    Outer profile is the nominal 150 x 140 x 170 mm ovoid loft.  Wall is
    2 mm, with three internal ring ribs, a front service aperture, twin
    vertical eye slits (robot-right slit = camera, robot-left = LED ring),
    a rear cable pass, side pod bays behind both shields, and five bolted
    seam lug pairs along the X=0 split.
    """
    outer = _loft_profile([z for z, _, _ in P.SHELL_LEVELS], 0.0)
    inner_zs = [130.0, 142.0, 160.0, 180.0, 195.0, 225.0, 250.0, 270.0, 288.0, 298.0]
    cavity = _loft_profile(inner_zs, P.SHELL_WALL)
    shell = outer.cut(cavity)

    # Internal horizontal ring ribs (3 mm tall, 4 mm inward from wall).
    for zc in (150.0, 195.0, 260.0):
        ro = P.shell_radii(zc, 1.5)   # 0.5 mm into the wall for a solid union
        ri = P.shell_radii(zc, 6.0)   # 4 mm proud of the inner wall
        outer_ring = loft_ellipses([(zc - 1.5, *ro), (zc + 1.5, *ro)])
        inner_ring = loft_ellipses([(zc - 1.5, *ri), (zc + 1.5, *ri)])
        shell = shell.union(outer_ring.cut(inner_ring))

    # Front service aperture.
    ap_cz = (P.APERTURE_Z0 + P.APERTURE_Z1) / 2.0
    ap_h = P.APERTURE_Z1 - P.APERTURE_Z0
    shell = shell.cut(
        rounded_prism_xz(P.APERTURE_W, ap_h, P.APERTURE_R, 0.0, ap_cz, 8.0, 120.0)
    )

    # Twin vertical eye slits.
    slit_h = P.EYE_SLIT_Z1 - P.EYE_SLIT_Z0
    for sx in (P.CAMERA_SLIT_X, P.LED_SLIT_X):
        shell = shell.cut(
            rounded_prism_xz(
                P.EYE_SLIT_W, slit_h, P.EYE_SLIT_W / 2.0, sx, P.EYE_Z, 12.0, 120.0
            )
        )

    # Rear cable pass (lower rear).
    shell = shell.cut(cyl_y(0.0, 145.0, 8.0, -120.0, 10.0))
    # Side pod bays (both sides): service/travel openings behind the
    # sliding shields for the barrel pods, motors, guards and 52 mm lateral
    # travel.  Closed shields cover the Y<=48 part; the rest merges with the
    # front service aperture.  Shell stays connected via top/bottom/rear/centre.
    for sx in (1.0, -1.0):
        shell = shell.cut(box(sx * P.BAY_X0, sx * 120.0, P.BAY_Y0, P.BAY_Y1, P.BAY_Z0, P.BAY_Z1))
        # Remove the tiny isolated front-side sliver left between the enlarged
        # side bay and the service aperture (keeps each shell half one solid).
        shell = shell.cut(box(sx * 36.0, sx * 80.0, 44.0, 75.0, 148.0, 275.0))

    left = shell.intersect(box(-200.0, -0.2, -200.0, 200.0, 0.0, 400.0))
    right = shell.intersect(box(0.2, 200.0, -200.0, 200.0, 0.0, 400.0))

    # Shell seam fastening: internal lug pairs along the X=0 split seam.
    # Left lug carries the M3 clearance hole; right lug carries a blind M3
    # pilot so the M3x10 screw enters from the left interior and clamps the
    # halves together.  Lugs protrude 8 mm into the cavity from the wall.
    xl0, xl1 = P.SHELL_SEAM_LEFT_LUG_X
    xr0, xr1 = P.SHELL_SEAM_RIGHT_LUG_X
    for z, sy in P.SHELL_SEAM_STATIONS:
        _, ry = P.shell_radii(z)
        inner_y = sy * (ry - P.SHELL_WALL)
        if sy < 0.0:   # rear seam: interior is toward +Y
            y0, y1 = inner_y - 1.2, inner_y + 8.0
        else:          # front seam: interior is toward -Y
            y0, y1 = inner_y - 8.0, inner_y + 1.2
        screw_y = inner_y - sy * 4.0
        z0, z1 = z - 4.0, z + 4.0
        left = left.union(box(xl0, xl1, y0, y1, z0, z1))
        right = right.union(box(xr0, xr1, y0, y1, z0, z1))
        left = left.cut(cyl_x(screw_y, z, P.M3_CLEAR_D / 2.0, xl0 - 0.5, 0.0))
        right = right.cut(cyl_x(screw_y, z, P.M3_PILOT_D / 2.0, 0.0, xr0 + P.SHELL_SEAM_PILOT_DEPTH))
    return left, right


# ---------------------------------------------------------------------------
# Side shields (legacy function names wing_* retained for imports)
# ---------------------------------------------------------------------------


def _ellipse_x_at_y(rx, ry, y):
    """+X coordinate on an axis-aligned ellipse at given Y."""
    y = max(-ry, min(ry, float(y)))
    return rx * math.sqrt(max(0.0, 1.0 - (y / ry) ** 2))


def shield_inner_x(z, y=0.0):
    """Inner-surface X of the right shield at body Z and Y."""
    rx, ry = P.shell_radii(z)
    rx += P.WING_OFFSET_INNER
    ry += P.WING_OFFSET_INNER
    return _ellipse_x_at_y(rx, ry, y)


def shield_boss_face_x(z=None):
    """Inboard flat face X of the right shield's mounting boss.

    The boss spans Y +/- half-width around the screw axis; its flat inboard
    face is set from the most inboard (largest |Y|) corner of the curved
    inner shield surface so the full face is exposed for the pod arm.
    """
    if z is None:
        z = P.SHIELD_MOUNT_Z[0]
    y_far = P.SHIELD_MOUNT_Y + P.SHIELD_MOUNT_HALF_Y
    return shield_inner_x(z, y_far) - P.SHIELD_BOSS_DEPTH


@lru_cache(maxsize=1)
def wing_right_closed():
    """Curved right side shield panel (no hinge; closed/stowed pose).

    This is a plain shell-conforming white panel.  It is bolted to the
    right pod slide module and translates laterally outboard on the cradle
    rails (see place_wing / P.SHIELD_TRAVEL).  There is no hinge barrel or
    pivot pin: the shield and its 6 mm BB pod come out together.
    """
    zs = [z for z, _, _ in P.SHELL_LEVELS]

    def off_loft(off):
        wires = []
        for z in zs:
            rx, ry = P.shell_radii(z)
            wires.append(
                cq.Workplane("XY")
                .workplane(offset=z)
                .ellipse(rx + off, ry + off)
                .val()
            )
        return cq.Workplane("XY").add(cq.Solid.makeLoft(wires, ruled=False))

    panel = off_loft(P.WING_OFFSET_OUTER).cut(off_loft(P.WING_OFFSET_INNER))
    # Rounded elongated shield outline, matching the reference side petal.
    shield_yz = [
        (-23.0, 148.0), (21.0, 148.0), (33.0, 153.0), (41.0, 164.0),
        (48.0, 184.0), (48.0, 226.0), (42.0, 247.0), (27.0, 263.0),
        (7.0, 274.0), (-10.0, 274.0), (-27.0, 253.0), (-38.0, 230.0),
        (-45.0, 206.0), (-45.0, 181.0), (-40.0, 165.0), (-33.0, 154.0),
    ]
    clip = prism_yz(shield_yz, 0.0, 100.0)
    shield = panel.intersect(clip)
    # Two inboard mounting bosses with blind M3 pilots.  Integral pod-module
    # arms (0.3 mm clear of the boss faces) bolt into these from inboard.
    y0 = P.SHIELD_MOUNT_Y - P.SHIELD_MOUNT_HALF_Y
    y1 = P.SHIELD_MOUNT_Y + P.SHIELD_MOUNT_HALF_Y
    for z in P.SHIELD_MOUNT_Z:
        face_x = shield_boss_face_x(z)
        # Embed the outboard side ~0.6 mm into the curved panel so the union
        # is one solid across the full boss width.
        out_x = shield_inner_x(z, y0) + 0.6
        shield = shield.union(box(face_x, out_x, y0, y1,
                                  z - P.SHIELD_BOSS_HALF_Z, z + P.SHIELD_BOSS_HALF_Z))
        shield = shield.cut(cyl_x(P.SHIELD_MOUNT_Y, z, P.M3_PILOT_D / 2.0,
                                  face_x - 0.5, face_x + P.SHIELD_PILOT_DEPTH))
    return shield


@lru_cache(maxsize=1)
def wing_left_closed():
    return wing_right_closed().mirror("YZ")


def place_wing(side: str, opened: bool = False):
    """Place a side shield; opened=True slides it straight outboard on rails."""
    if side == "right":
        w = wing_right_closed()
        if opened:
            w = w.translate((P.SHIELD_TRAVEL, 0.0, 0.0))
        return w
    if side == "left":
        w = wing_left_closed()
        if opened:
            w = w.translate((-P.SHIELD_TRAVEL, 0.0, 0.0))
        return w
    raise ValueError(side)


# ---------------------------------------------------------------------------
# Base, turntable
# ---------------------------------------------------------------------------


@lru_cache(maxsize=1)
def base_tray():
    """Low stationary mounting tray at floor level (no walking/base drum).

    Thin dark PETG disc (r61 x 3.5 mm) that carries the 200 g steel ballast
    plate and electronics layer; the three shield-covered legs attach to the
    deck above.  It replaces the old tall Ø130 base drum completely.
    """
    z0 = P.FLOOR_BODY_Z
    z1 = z0 + 3.5
    t = cyl(0, 0, P.BASE_TRAY_R, z0, z1)
    # Lightening / cable holes + shallow relief so it does not read as a drum.
    t = t.cut(cyl(0, 0, 8.0, z0 - 1.0, z1 + 1.0))
    for ang in (90.0, 210.0, 330.0):
        a = math.radians(ang)
        cx, cy = 45.0 * math.cos(a), 45.0 * math.sin(a)
        t = t.cut(cyl(cx, cy, 7.0, z0 - 1.0, z1 + 1.0))
    # Clear the three feet (r~56..74) so the leg feet reach the floor.
    for ang in P.PETAL_ANGLES_DEG.values():
        notch = box(55.0, 70.0, -11.0, 11.0, z0 - 1.0, z1 + 1.0)
        t = t.cut(notch.rotate((0, 0, 0), (0, 0, 1), ang))
    return t


@lru_cache(maxsize=1)
def base_deck():
    """Compact stationary pan/turntable deck (Ø108 x 4 mm) with no base drum.

    Body-frame Z116-120 (world Z56-60 after BODY_Z_SHIFT): Ø54 centre horn
    opening, four r32 pan-mount pilots, and six leg-root pilots under the
    flange.  The pan MG996R and split pan mounts hang beneath it; the
    turntable sits on top.  The old Ø130 drum/plug/seat interface is gone.
    """
    r = P.BASE_DECK_R
    deck = cyl(0, 0, r, P.SHELL_Z0 - 14.0, P.SHELL_Z0 - 10.0)  # 116..120
    deck = deck.cut(cyl(0, 0, P.BASE_DECK_CENTER_HOLE_D / 2.0, 114.0, 121.0))
    for ang in P.PAN_MOUNT_LID_PILOT_ANGLES_DEG:
        a = math.radians(ang)
        hx = P.PAN_MOUNT_LID_PILOT_R * math.cos(a)
        hy = P.PAN_MOUNT_LID_PILOT_R * math.sin(a)
        deck = deck.cut(cyl(hx, hy, P.M3_PILOT_D / 2.0, 115.0, 121.0))
    # Three leg root stations with two M3 pilot holes each (local x=40,y=+/-7).
    for name in ("front_right", "front_left", "rear"):
        ang = P.LEG_ANGLES_DEG[name]
        a = math.radians(ang)
        ca, sa = math.cos(a), math.sin(a)
        for ty in (-5.5, 5.5):
            wx = 48.5 * ca - ty * sa
            wy = 48.5 * sa + ty * ca
            deck = deck.cut(cyl(wx, wy, P.M3_PILOT_D / 2.0, 115.0, 121.0))
    return deck

def _cut_cross_slot(part, cx, cy, z0, z1, arm, width):
    """Cut a cross-slot (union of X and Y obround slots) through part."""
    r = width / 2.0
    # X-direction obround slot.
    part = part.cut(box(cx - arm, cx + arm, cy - r, cy + r, z0, z1))
    for sx in (-1.0, 1.0):
        part = part.cut(cyl(cx + sx * arm, cy, r, z0, z1))
    # Y-direction obround slot.
    part = part.cut(box(cx - r, cx + r, cy - arm, cy + arm, z0, z1))
    for sy in (-1.0, 1.0):
        part = part.cut(cyl(cx, cy + sy * arm, r, z0, z1))
    return part


def _pan_mount_geometries():
    """Return common provisional pan-mount layout values (right half)."""
    cy = P.PAN_SERVO_CENTER_Y
    case_half_l = P.MG996R_BODY[0] / 2.0
    half_w = max(P.MG996R_BODY[1], P.MG996R_EAR_WIDTH) / 2.0
    ear_half_span = P.MG996R_EAR_SPAN / 2.0
    front_body_y = cy + case_half_l
    rear_body_y = cy - case_half_l
    front_tip_y = cy + ear_half_span
    rear_tip_y = cy - ear_half_span
    land_top = P.PAN_MOUNT_LAND_TOP_Z
    land_z0 = P.PAN_MOUNT_LAND_Z0
    # Right half only: mounting stations on +X from the lid pilot pattern.
    lid_holes = []
    for ang in P.PAN_MOUNT_LID_PILOT_ANGLES_DEG:
        a = math.radians(ang)
        x = P.PAN_MOUNT_LID_PILOT_R * math.cos(a)
        y = P.PAN_MOUNT_LID_PILOT_R * math.sin(a)
        if x > 0.0:
            lid_holes.append((x, y))
    lid_holes.sort(key=lambda xy: xy[1], reverse=True)
    if len(lid_holes) != 2:
        raise ValueError("pan mount expects two +X lid pilot holes")
    return {
        "cy": cy,
        "half_w": half_w,
        "front_body_y": front_body_y,
        "rear_body_y": rear_body_y,
        "front_tip_y": front_tip_y,
        "rear_tip_y": rear_tip_y,
        "land_top": land_top,
        "land_z0": land_z0,
        "lid_holes": lid_holes,
        "slot_x": P.MG996R_EAR_HOLE_SPACING_ACROSS / 2.0,
        "slot_y_front": P.MG996R_EAR_HOLE_FRONT_FROM_SHAFT,
        "slot_y_rear": -P.MG996R_EAR_HOLE_REAR_FROM_SHAFT,
    }


@lru_cache(maxsize=1)
def pan_mount_right():
    """Right (+X) half of the split MG996R flange/ear pan mount (PETG).

    Land pads at Z104-108 support the right half of each servo ear at Z108
    (provisional ear underside).  Each ear hole is represented by a cross-slot
    (+/-1 mm in X and Y) of M3 clearance width for M3 screws + washers.
    The half attaches to the base_deck underside by two vertical M3 screws
    at r32 (heads below the tabs, access hole through the lower arm); the
    upper tabs occupy Z112-116 and touch the lid underside at Z116.  This part
    uses TYPICAL_UNMEASURED servo ear values and is NOT physically verified.
    """
    g = _pan_mount_geometries()
    split_half = 0.2  # 0.4 mm seam gap between left/right halves
    land_x1 = g["half_w"] + 1.65  # 11.5 nominal, past ear edge
    land_margin_y = 2.0
    front_land_y0 = g["front_body_y"]
    front_land_y1 = g["front_tip_y"] + land_margin_y
    rear_land_y0 = g["rear_tip_y"] - land_margin_y
    rear_land_y1 = g["rear_body_y"]
    land_z0 = g["land_z0"]
    land_top = g["land_top"]

    front_land = box(
        split_half, land_x1, front_land_y0, front_land_y1, land_z0, land_top
    )
    rear_land = box(
        split_half, land_x1, rear_land_y0, rear_land_y1, land_z0, land_top
    )
    # Side beam outside the servo case/ear width (0.95 mm side clearance).
    beam_x0 = g["half_w"] + 0.95
    beam_x1 = land_x1 + 5.5
    beam = box(
        beam_x0, beam_x1, rear_land_y0, front_land_y1, land_z0, land_top
    )
    part = front_land.union(rear_land).union(beam)

    # Two lid-attachment towers/arms and tabs, one per +X lid pilot hole.
    for hx, hy in g["lid_holes"]:
        tab = box(
            hx - P.PAN_MOUNT_TAB_HALF_X, hx + P.PAN_MOUNT_TAB_HALF_X,
            hy - P.PAN_MOUNT_TAB_HALF_Y, hy + P.PAN_MOUNT_TAB_HALF_Y,
            P.PAN_MOUNT_TAB_Z0, P.PAN_MOUNT_TAB_Z1,
        )
        col_x0 = hx + 3.8
        col_x1 = hx + 7.5
        column = box(
            col_x0, col_x1, hy - P.PAN_MOUNT_TAB_HALF_Y,
            hy + P.PAN_MOUNT_TAB_HALF_Y, land_z0, P.PAN_MOUNT_TAB_Z1,
        )
        arm = box(
            beam_x0, col_x1, hy - 6.0, hy + 6.0, land_z0, land_top
        ).cut(cyl(hx, hy, 3.6, land_z0 - 1.0, land_top + 2.0))
        part = part.union(tab).union(column).union(arm)

    # Lid-attachment clearance holes through the upper tabs.
    for hx, hy in g["lid_holes"]:
        part = part.cut(cyl(
            hx, hy, P.M3_CLEAR_D / 2.0,
            P.PAN_MOUNT_TAB_Z0 - 1.0, P.PAN_MOUNT_TAB_Z1 + 1.0,
        ))
    # Two +X ear mounting cross-slots (+/-1 mm each way) with widened M3
    # clearance; the mirrored half gets the -X pair.
    for hy in (g["slot_y_front"], g["slot_y_rear"]):
        part = _cut_cross_slot(
            part, g["slot_x"], hy, land_z0 - 1.0, land_top + 1.0,
            P.MG996R_EAR_SLOT_PM, P.PAN_MOUNT_SLOT_W,
        )
    return part


@lru_cache(maxsize=1)
def pan_mount_left():
    """Left (-X) half of the split MG996R flange/ear pan mount; mirror of right."""
    return pan_mount_right().mirror("YZ")


@lru_cache(maxsize=1)
def turntable():
    """OD 100 turntable, envelope Z 120-130: 2 mm top plate + outer skirt + hub."""
    skirt = cyl(0, 0, P.TURN_R, 120.0, 128.0).cut(cyl(0, 0, 42.0, 119.0, 129.0))
    plate = cyl(0, 0, P.TURN_R, 128.0, 130.0)
    hub = cyl(0, 0, 20.0, 120.0, 130.0)
    t = skirt.union(plate).union(hub)
    # Bottom horn pocket: clears the pan MG996R spline + 24 mm horn up into
    # the hub while leaving a 6 mm thick top web and central screw.
    t = t.cut(cyl(0, 0, 12.5, 119.0, 124.0))
    t = t.cut(cyl(0, 0, 2.4, 119.0, 131.0))  # pan-horn screw clearance
    # Four lightening / alignment holes in the outer skirt.
    for i in range(4):
        a = math.radians(45 + 90 * i)
        x, y = 46.0 * math.cos(a), 46.0 * math.sin(a)
        t = t.cut(cyl(x, y, 1.7, 119.0, 129.0))
    return t


# ---------------------------------------------------------------------------
# Stationary legs and pads
# ---------------------------------------------------------------------------


@lru_cache(maxsize=1)
def leg_stationary_local():
    """Black PETG tripod leg in local +X radial frame, floor at Z=FLOOR_BODY_Z.

    Root bolts under the compact base_deck (Z106-116 body); a slim angled
    beam runs down/out to a rounded foot at r~70, body frame Z60-69.  The
    large white shield petal sits outboard of this leg (see petal_local()).
    """
    zf = P.FLOOR_BODY_Z
    # Under-deck root block with two vertical M3 clearance holes.
    root = box(44.0, 53.0, -9.0, 9.0, 106.0, 116.0)
    root = root.cut(cyl(48.5, -5.5, P.M3_CLEAR_D / 2.0, 105.0, 117.0))
    root = root.cut(cyl(48.5, 5.5, P.M3_CLEAR_D / 2.0, 105.0, 117.0))
    # Angled leg beam (local XZ plane), 12 mm wide in Y, 9 mm deep.
    beam = beam_between((48.0, 108.0), (65.0, zf + 8.0), 12.0, 9.0)
    # Rounded foot, bottom exactly on the floor plane.
    foot = rounded_slab(18.0, 14.0, zf, zf + 9.0, 5.0).translate((65.0, 0.0, 0.0))
    parts = [root, beam, foot]
    # Two integral bracket plates under the petal bosses.  Each top face
    # touches the boss underside; a blind M3 pilot takes the screw dropped
    # through the petal boss from above.
    for i, (z0, z1) in enumerate(P.PETAL_BRACKET_Z):
        x0, x1 = P.PETAL_BRACKET_X[i]
        parts.append(box(x0, x1, -P.PETAL_BRACKET_HALF_Y,
                         P.PETAL_BRACKET_HALF_Y, z0, z1))
    leg = union_all(parts)
    for i, (_, z1) in enumerate(P.PETAL_BRACKET_Z):
        hole_x = P.PETAL_BOSS_HOLE_X[i]
        leg = leg.cut(cyl(hole_x, 0.0, P.M3_PILOT_D / 2.0,
                          z1 - P.PETAL_PILOT_DEPTH, z1 + 0.5))
    return leg


def _petal_wire(z, r_in, half_angle_deg, thickness=3.0, n=10):
    a = math.radians(half_angle_deg)
    ro = r_in + thickness
    pts = []
    for i in range(n + 1):
        t = -a + 2.0 * a * i / n
        pts.append((ro * math.cos(t), ro * math.sin(t)))
    for i in range(n, -1, -1):
        t = -a + 2.0 * a * i / n
        pts.append((r_in * math.cos(t), r_in * math.sin(t)))
    return cq.Workplane("XY").workplane(offset=float(z)).polyline(pts).close().val()


# (body z, inner radius, half-angle deg): rounded top/bottom teardrop.
_PETAL_LEVELS = (
    (P.FLOOR_BODY_Z + 1.0, 80.0, 4.0),
    (P.FLOOR_BODY_Z + 6.0, 78.5, 10.0),
    (P.FLOOR_BODY_Z + 18.0, 76.5, 20.0),
    (P.FLOOR_BODY_Z + 40.0, 74.5, 27.0),
    (P.FLOOR_BODY_Z + 60.0, 72.5, 29.0),
    (P.FLOOR_BODY_Z + 76.0, 70.0, 25.0),
    (P.FLOOR_BODY_Z + 84.0, 68.5, 15.0),
    (P.FLOOR_BODY_Z + 87.0, 68.8, 4.0),
)


def petal_inner_r(z):
    """Interpolated inner radius of the petal loft at body-frame Z."""
    for (z0, r0, _), (z1, r1, _) in zip(_PETAL_LEVELS, _PETAL_LEVELS[1:]):
        if z0 <= z <= z1:
            return r0 + (r1 - r0) * (z - z0) / (z1 - z0)
    return _PETAL_LEVELS[0][1] if z < _PETAL_LEVELS[0][0] else _PETAL_LEVELS[-1][1]


@lru_cache(maxsize=1)
def petal_local():
    """White elongated shield petal covering one leg (local +X radial frame).

    Curved annular-sector shell lofted through body-frame levels from near
    the floor (Z61) up over the lower shell flank (Z147 = world 87 after the
    -60 mm body shift).  Two inboard bosses carry vertical M3 clearance
    holes and sit on the integral leg brackets below; the vertical M3x8
    screws clamp each petal to its leg.  Three copies at the leg angles; the
    rear one is centred at 270 deg, matching the backside reference photo.
    The petal is stationary (outside the panning shell).
    """
    wires = [_petal_wire(z, ri, ha) for z, ri, ha in _PETAL_LEVELS]
    petal = cq.Workplane("XY").add(cq.Solid.makeLoft(wires, ruled=False))
    for z, hole_x in zip(P.PETAL_MOUNT_Z, P.PETAL_BOSS_HOLE_X):
        ri = petal_inner_r(z)
        z0 = z - P.PETAL_BOSS_HALF_Z
        z1 = z + P.PETAL_BOSS_HALF_Z
        petal = petal.union(box(ri - P.PETAL_BOSS_DEPTH, ri + 0.6,
                                -P.PETAL_BOSS_HALF_Y, P.PETAL_BOSS_HALF_Y,
                                z0, z1))
        petal = petal.cut(cyl(hole_x, 0.0, P.M3_CLEAR_D / 2.0, z0 - 0.5, z1 + 0.5))
    return petal


def place_petal(name: str):
    ang = P.PETAL_ANGLES_DEG[name]
    return petal_local().rotate((0, 0, 0), (0, 0, 1), ang)


def place_stationary_leg(name: str):
    ang = P.LEG_ANGLES_DEG[name]
    # Root block radial centre at r48.5 (matches base_deck leg pilots).
    leg = leg_stationary_local().rotate((0, 0, 0), (0, 0, 1), ang)
    return leg


def foot_pad():
    """Optional 2 mm TPU foot pad; print 3x, sits under the leg foot."""
    pad = rounded_slab(20.0, 14.0, 0.0, 2.0, 4.0)
    for x in (-5.0, 5.0):
        pad = pad.cut(box(x - 0.8, x + 0.8, -5.0, 5.0, -0.2, 0.8))
    return pad

# ---------------------------------------------------------------------------
# Tilt yoke, cradle, camera mount
# ---------------------------------------------------------------------------


@lru_cache(maxsize=1)
def tilt_yoke():
    """Fixed central tilt pedestal (does NOT tilt with the cradle).

    Base disc on the turntable, twin pillars + saddle carrying the central
    MG996R tilt servo (case X+/-18, Y+/-9.85, Z195.15..235.85 with the
    MG996R_SHAFT_OFFSET vertical shift so its spline is on the tilt axis),
    side rails at X+/-16..18.5 below the case, and a left arm to the 608ZZ
    bearing boss (X-27..-20, OD28 / Ø22.15 pocket) whose stub shaft drives
    the cradle left pivot plate.  The boss ends 0.5 mm inboard of the left
    pod wall (X=-27.5) so the BB magazine/channel are never notched.
    The central X+/-5 gap between pillars is retained from the validated
    envelope; the stationary slide design has no central deploy fin.
    """
    parts = []
    base = cyl(0, 0, P.YOKE_BASE_R, P.YOKE_BASE_Z0, P.YOKE_BASE_Z1)
    for i in range(4):
        a = math.radians(45 + 90 * i)
        base = base.cut(cyl(32.0 * math.cos(a), 32.0 * math.sin(a), 1.7, 129.0, 135.0))
    parts.append(base)
    saddle_z0 = P.TILT_SERVO_CASE_Z0 - 8.65   # 186.5: pillar top
    for sx in (1.0, -1.0):
        parts.append(box(sx * 5.0, sx * 16.0, -6.0, 10.0, 134.0, saddle_z0))          # pillar
        parts.append(box(sx * 16.0, sx * 18.5, -6.0, 10.0, saddle_z0, P.TILT_SERVO_CASE_Z0))  # rail
    parts.append(box(-16.0, 16.0, -6.0, 10.0, saddle_z0, P.TILT_SERVO_CASE_Z0))       # saddle
    parts.append(box(P.TILT_BEARING_X0, -15.0, -6.0, -4.0, 158.0, 161.0))  # arm clear of cradle sweep
    parts.append(box(P.TILT_BEARING_X0, -25.0, -6.0, 2.0, 158.0, 198.0))   # boss web
    parts.append(cyl_x(0.0, P.TILT_AXIS_Z, P.TILT_BOSS_R,
                       P.TILT_BEARING_X0, P.TILT_BEARING_X1))               # bearing boss
    y = union_all(parts)
    y = y.cut(cyl_x(0.0, P.TILT_AXIS_Z, P.B608_POCKET_D / 2.0,
                    P.TILT_BEARING_X0 - 1.0, P.TILT_BEARING_X1 + 1.0))
    # Clearance notch on the forward lower pillar faces for the pod shoe
    # inner tails through the tilt sweep (-10..+20 deg).
    for sx in (1.0, -1.0):
        y = y.cut(box(sx * 4.5, sx * 16.5, 2.0, 10.5, 146.0, saddle_z0))
    return y


@lru_cache(maxsize=1)
def cradle():
    """Tilting cradle with pivot plates, camera arms, ballast shelves and
    two fixed lateral slide rails (X=+/-18..66) for the pod+shield modules.

    There is no central Y deploy carriage, deploy-servo bracket or shared
    feed-servo mount.  Rails are T-section bars: stem Y17..25 Z163..166,
    head Y14..28 Z166..169 (body frame); pod module shoes capture the rail
    head and slide +/-52 mm outboard (11 mm overlap open).  Two SG90 slide
    servos (one per side) mount on rear shelves at X=+/-60, Y=-16.5,
    Z212-234.5 body frame.
    """
    parts = []
    _deck_r = (cq.Workplane("XY")
               .polyline([(18.0, -34.0), (46.0, -34.0), (48.0, -30.0), (48.0, 34.0),
                          (36.0, 44.0), (18.0, 44.0)])
               .close().extrude(2.5).translate((0.0, 0.0, 150.0)))
    parts.append(_deck_r)
    parts.append(_deck_r.mirror("YZ"))
    parts.append(box(-27.0, 27.0, -47.0, -30.0, 150.0, 156.0))  # rear beam
    parts.append(box(-27.0, 27.0, 40.0, 48.0, 150.0, 156.0))    # front beam
    parts.append(box(-45.0, -10.0, -47.0, -38.0, 205.0, 208.0)) # ballast shelf L
    parts.append(box(3.0, 45.0, -47.0, -38.0, 205.0, 208.0))    # ballast shelf R
    # Side buttresses stop below the lateral slide-yoke plate sweep
    # (Z237-241) and feed SG90; the camera mount is carried by the strut/arm.
    tower_profile = [(-38.0, 150.0), (-34.0, 150.0), (-44.5, 170.0), (-44.5, 205.0),
                     (-38.0, 220.0), (-30.0, 220.0), (-30.0, 150.0)]
    for sx in (1.0, -1.0):
        parts.append(box(sx * 19.0, sx * 22.5, -18.0, -12.0, 150.0, 232.0))  # rear upright
        px0, px1 = ((P.TILT_PIVOT_LEFT_X0, P.TILT_PIVOT_LEFT_X1)
                    if sx < 0 else (19.0, 22.5))
        parts.append(box(px0, px1, -18.0, 18.0, 188.0, 232.0))  # pivot plate
        parts.append(prism_yz(tower_profile, min(sx * 40.0, sx * 45.0), max(sx * 40.0, sx * 45.0)))
        # Camera-mount support: keep the top arm inboard of the per-pod
        # feed riser sweep (X>45.5) and above the feed SG90 case (Z>260.5).
        parts.append(box(sx * 19.0, sx * 22.0, 0.5, 8.0, 232.0, 266.0))   # camera strut
        parts.append(box(sx * 19.0, sx * 45.0, 0.5, 8.0, 261.0, 263.5))   # camera arm (feed-crank clearance)
        # Fixed lateral T-rail (X 18..66), tucked behind the closed shield
        # (shield inner surface clear of rail head at high Z).  Stem Z165-169,
        # head Z169-173.5, Y14-28; open shoe overlap 11 mm.
        parts.append(box(sx * 22.0, sx * 27.0, 17.0, 25.0, 152.5, 163.0))  # rail post in
        parts.append(box(sx * 40.0, sx * 45.0, 17.0, 25.0, 152.5, 163.0))  # rail post out
        parts.append(box(sx * 18.0, sx * 66.0, 17.0, 25.0, 163.0, 166.0))  # stem
        parts.append(box(sx * 18.0, sx * 66.0, 14.0, 28.0, 166.0, 169.0))  # head
        # Slide servo mounting shelf: ties into the rear upright (Y-18..-12),
        # stops inboard of the closed shield inner face (X~77.1 at Y=-18) and
        # clears the moving gate guide tunnel (Z205..206.2) by 4.6 mm.
        parts.append(box(sx * 19.0, sx * 76.4, -18.0, -8.5, 210.8, 212.0))
    parts.append(box(-8.0, 8.0, -47.0, -38.0, 205.0, 208.0))      # ballast shelf bridge
    parts.append(cyl_x(0.0, P.TILT_AXIS_Z, 4.5, 22.5, 25.0))       # tilt horn boss
    body = union_all(parts)
    body = body.cut(cyl_x(0.0, P.TILT_AXIS_Z, 3.4, 18.0, 24.0))
    body = body.cut(cyl_x(0.0, P.TILT_AXIS_Z, 4.3, P.TILT_PIVOT_LEFT_X0 - 0.2,
                          P.TILT_PIVOT_LEFT_X1 + 0.2))
    # Rotational clearance around the fixed left 608ZZ boss (0.3 mm axial
    # gap); stops inboard of the left pivot plate so the stub shaft drives it.
    body = body.cut(cyl_x(0.0, P.TILT_AXIS_Z, P.TILT_BOSS_R + 1.2,
                          P.TILT_BEARING_X0 - 0.5, P.TILT_PIVOT_LEFT_X0 + 0.1))
    # Provisional TYPICAL_UNMEASURED SG90 ear holes: rotated case has its
    # long axis along X (X48.6..71.4), ears extend along X at Y=-16.5.
    for sx in (1.0, -1.0):
        for hx in (P.SHIELD_YOKE_SERVO_X - 14.5, P.SHIELD_YOKE_SERVO_X + 14.5):
            body = body.cut(cyl(sx * hx, P.SHIELD_YOKE_SERVO_Y,
                                P.M2_CLEAR_D / 2.0, 207.0, 213.0))
    return body


def _pod_box(sx, x0, x1, y0, y1, z0, z1):
    return box(sx * x0, sx * x1, y0, y1, z0, z1)


@lru_cache(maxsize=1)
def pod_guard_cover():
    """Removable outer guard / motor clamp cover, right pod (canonical).

    One shared STL, qty 2 (left cover is the mirror placed in assembly).
    Plate X60.5..63 over the motor ends with two D21.2 bores aligned on
    the wheel/motor axes (Y32, Z189.2/220.8) and four M3 screw clearance
    holes aligned with blind pilots in the pod-module bosses; front segment
    stepped inboard (X60.5..62, Y36..40) to clear the closed shield inner
    surface.  No printed part overlaps the spinning wheels.
    """
    body = box(60.5, 63.0, -6.0, 36.0, 172.0, 234.0).union(
        box(60.5, 62.0, 36.0, 40.0, 172.0, 225.0))
    for cz in P.WHEEL_CENTERS_Z:
        body = body.cut(cyl_x(P.WHEEL_AXIS_Y, cz, P.POD_COVER_BORE_D / 2.0, 59.0, 64.0))
    for yy, zz in P.POD_COVER_SCREWS_YZ:
        body = body.cut(cyl_x(yy, zz, P.M3_CLEAR_D / 2.0, 59.0, 64.0))
    return body


# ---------------------------------------------------------------------------
# Sliding shield + barrel-pod modules
# ---------------------------------------------------------------------------


@lru_cache(maxsize=1)
def pod_module_right():
    """Right side 6 mm BB pod + lateral slide shoe + yoke slot + feed mounts.

    Built in the stowed assembly frame (pod centreline X=P.POD_X=34, wheels
    on the tilt axis height Z=205).  The whole module translates +X by
    P.SHIELD_TRAVEL=52 mm on the fixed cradle T-rail when the shield opens;
    the left module is the YZ mirror.  Includes: pod enclosure, vertical
    gravity magazine, twin-wheel guide window, lower C-channel shoe that
    captures the cradle rail head, rear/top Scotch-yoke slot plate for the
    fixed slide SG90 crank, per-pod feed SG90 top shelf/riser cut, two
    shield mounting arms, and four guard-cover pilot bosses.
    """
    parts = []
    px = P.POD_X
    B = lambda x0, x1, y0, y1, z0, z1: _pod_box(1.0, x0, x1, y0, y1, z0, z1)  # noqa: E731
    # Pod walls (adapted from the validated twin-pod enclosure).
    parts.append(B(27.5, 29.0, 14.0, 47.0, 170.0, 238.0))       # inner wall (0.5 mm wheel clear)
    parts.append(B(27.5, 60.5, -8.0, 38.0, 236.0, 238.0))       # top wall
    parts.append(B(px - 11.0, px + 11.0, -15.0, -8.0, 236.0, 238.0))  # feed-servo rear ear shelf
    parts.append(B(27.5, 57.0, 38.0, 44.0, 236.0, 238.0))
    parts.append(B(27.5, 54.0, 44.0, 47.0, 236.0, 238.0))
    parts.append(B(27.5, 58.0, -8.0, 38.0, 170.0, 175.5))       # bottom wall
    parts.append(B(58.0, 60.5, -8.0, 34.0, 170.0, 175.5))
    parts.append(B(27.5, 58.5, 38.0, 44.0, 170.0, 175.5))
    parts.append(B(27.5, 57.0, 44.0, 47.0, 170.0, 175.5))
    parts.append(B(27.5, 30.0, -8.0, -6.0, 170.0, 238.0))       # rear wall inner
    parts.append(B(30.0, 44.0, -8.0, -6.0, 170.0, 200.0))       # rear wall below feed window
    parts.append(B(30.0, 39.0, -8.0, -6.0, 210.0, 238.0))       # rear wall above window
    parts.append(B(44.0, 60.5, -8.0, -6.0, 170.0, 238.0))       # rear wall outer
    parts.append(B(27.5, 55.0, 45.0, 47.0, 170.0, 238.0))       # front wall
    parts.append(B(55.0, 58.0, 45.0, 47.0, 180.0, 230.0))
    parts.append(B(57.0, 58.2, 43.0, 47.0, 180.0, 230.0))       # corner post
    parts.append(B(38.5, 60.5, 28.0, 36.0, 175.5, 179.2))       # lower motor strap
    parts.append(B(38.5, 60.5, 28.0, 36.0, 230.8, 236.0))       # upper motor strap (ties to top wall)
    parts.append(B(28.5, 39.5, -4.0, 22.0, 198.5, 201.7))       # guide floor rear
    parts.append(B(28.5, 39.5, 43.0, 48.0, 198.5, 201.7))       # guide floor front
    for rx0, rx1 in ((28.5, 30.7), (37.3, 39.5)):
        parts.append(B(rx0, rx1, -4.0, 24.0, 201.7, 208.3))
        parts.append(B(rx0, rx1, 40.0, 48.0, 201.7, 208.3))
    for ry0, ry1 in ((-4.0, 4.0), (14.0, 24.0), (40.0, 48.0)):
        parts.append(B(28.5, 39.5, ry0, ry1, 208.3, 209.5))
    parts.append(B(28.5, 30.7, 2.5, 13.5, 208.3, 252.0))        # magazine side walls
    parts.append(B(37.3, 39.5, 2.5, 13.5, 208.3, 252.0))
    # Magazine Y walls start above the sliding gate blade (Z208.3..209.4).
    parts.append(B(30.7, 37.3, 2.5, 4.7, 209.5, 252.0))
    parts.append(B(30.7, 37.3, 11.3, 13.5, 209.5, 252.0))
    # Rear guide tunnel supporting the sliding gate blade outside the pod
    # (Z205..206.2, 0.2 mm below the blade Z206.4..207.5).
    parts.append(B(px - 5.0, px + 5.0, -21.0, -6.0, 205.0, 206.2))
    # Lightweight lateral C-channel slide shoe (captures rail head
    # Y14..28,Z169..173.5; open underside).  Inner tail extends inboard
    # for open rail overlap; roof merges into the pod bottom wall.
    parts.append(box(px - 31.0, px + 24.0, 10.5, 13.7, 166.0, 172.0))
    parts.append(box(px - 31.0, px + 24.0, 28.3, 31.0, 166.0, 172.0))
    parts.append(box(px - 31.0, px + 24.0, 10.5, 31.0, 169.3, 172.0))
    # Rear/top yoke slot plate (above pod top; clear of the feed SG90 case
    # by trimming behind Y=-13.5 and tying to the top/rear wall through a
    # thin tab below the SG90 case bottom Z238).
    parts.append(box(px - 4.0, px + 4.0, -45.5, -12.5, 237.0, 241.0))
    parts.append(box(px - 4.0, px + 4.0, -13.5, -6.0, 236.5, 237.8))

    # Shield mounting L-arms: each has an integral beam from the pod
    # bottom/top wall out to a vertical outboard flange with an M3 clearance
    # hole.  The flange stops 0.3 mm short of the matching blind-pilot boss
    # on the shield inner face; beam and flange are positioned so the
    # inboard screw head and driver path clear the pod wall and guard cover.
    yb0 = P.SHIELD_MOUNT_Y - P.SHIELD_MOUNT_HALF_Y
    yb1 = P.SHIELD_MOUNT_Y + P.SHIELD_MOUNT_HALF_Y
    arm_geom = []
    for z, zbeam, zflange, x0 in zip(
            P.SHIELD_MOUNT_Z, P.SHIELD_BEAM_Z, P.SHIELD_FLANGE_Z, P.SHIELD_ARM_X0):
        face_x = shield_boss_face_x(z)
        flange_x1 = face_x - P.SHIELD_ARM_CLEAR_GAP
        flange_x0 = flange_x1 - P.SHIELD_FLANGE_T
        arm_geom.append((flange_x0, flange_x1))
        parts.append(box(x0, flange_x0 + 1.0, yb0, yb1, zbeam[0], zbeam[1]))
        parts.append(box(flange_x0, flange_x1, yb0, yb1, zflange[0], zflange[1]))

    # Guard-cover mounting pads/ribs: pod-side faces carry blind M3 pilots
    # aligned with the four clearance holes in pod_guard_cover.  The centre
    # pad is tied to bottom/top walls by a slim vertical rib clear of motors.
    parts.append(box(53.5, 60.5, -7.0, 1.0, 172.0, 179.0))    # lower rear
    parts.append(box(53.5, 60.5, -7.0, 1.0, 229.0, 238.0))    # upper rear
    parts.append(box(53.5, 60.5, 31.0, 37.0, 172.0, 179.0))   # lower front
    parts.append(box(53.5, 60.5, 15.0, 21.0, 201.0, 209.0))   # centre pad
    parts.append(box(57.0, 60.5, 17.2, 18.8, 175.0, 237.0))   # centre rib
    body = union_all(parts)
    # Magazine loading path: open the pod top wall directly over the bore so
    # BBs can drop from the open loading tower (Z252) into the feed channel.
    body = body.cut(box(px - P.BB_CH_HALF_X, px + P.BB_CH_HALF_X,
                        P.BB_MAG_INNER_Y0, P.BB_MAG_INNER_Y1, 235.0, 239.0))
    # Sliding magazine gate track + vertical bridge passage (blade Z206.4..207.5
    # rides below the upper flywheel Z207.8, bridge rises to Z210.4; both clear
    # the channel rails X<=30.7 / X>=37.3).  Bore is open at rest and blocked
    # after 0.3 mm of stroke.
    body = body.cut(box(px - P.BB_CH_HALF_X + 0.05, px + P.BB_CH_HALF_X - 0.05,
                        -22.0, 40.0, 206.3, 210.6))
    # Passage for the high pusher arm/bridge (Z209.8..210.4) above the
    # channel roof (Z208.3..209.5); keeps the roof and magazine Y walls.
    body = body.cut(box(px + 3.0, px + 16.0, -10.0, 22.0, 209.6, 210.6))
    # Flywheel shaft clearance holes in the pod inner wall (0.1 mm radial).
    for wz in P.WHEEL_CENTERS_Z:
        body = body.cut(cyl_x(P.WHEEL_AXIS_Y, wz, P.SHAFT_HOLE_D / 2.0, 27.0, 30.0))
    # BB exit aperture.
    body = body.cut(box(px - 3.3, px + 3.3, 44.0, 48.0, 201.7, 208.3))
    # Rear window for the feed shoe arm / gate bridge (X30..50, Z200..210.6).
    # Kept behind the BB channel rails (Y>=-4) so the +X rail stays intact.
    body = body.cut(box(px - 4.0, px + 16.0, -9.0, -5.0, 200.0, 210.6))
    # Vertical clearance slot for the outboard feed riser (X45..50).
    body = body.cut(box(px + 11.0, px + 16.0, -10.0, 26.0, 201.0, 239.0))
    # Lateral rail groove (open underside; 0.3 mm clearance on rail head).
    body = body.cut(box(px - 32.0, px + 25.0, 13.7, 28.3, 165.0, 169.3))
    # Yoke slot in the rear/top plate (elongated along Y; pin stays on X=px).
    body = body.cut(box(px - 2.8, px + 2.8, -45.0, -14.0, 236.0, 242.0))
    # Provisional TYPICAL_UNMEASURED SG90 ear holes straddling the feed case
    # (Y-10.1..+2.1), on the top wall and the added rear ear shelf.
    for dx in (-6.0, 6.0):
        for hy in (-12.6, 4.6):
            body = body.cut(cyl(px + dx, hy, P.M2_CLEAR_D / 2.0, 235.0, 239.0))
    # Guard-cover M3 pilots (blind from outer face, 0.5 mm back wall remains).
    for yy, zz in P.POD_COVER_SCREWS_YZ:
        body = body.cut(cyl_x(yy, zz, P.M3_PILOT_D / 2.0,
                              60.5 - P.POD_COVER_PILOT_DEPTH, 61.0))
    # Shield arm flange M3 clearance holes aligned with shield boss pilots.
    for z, (flange_x0, flange_x1) in zip(P.SHIELD_MOUNT_Z, arm_geom):
        body = body.cut(cyl_x(P.SHIELD_MOUNT_Y, z, P.M3_CLEAR_D / 2.0,
                              flange_x0 - 0.5, flange_x1 + 0.5))
    return body


@lru_cache(maxsize=1)
def pod_module_left():
    # Pure YZ mirror: the 608ZZ boss now sits inboard of the pod wall
    # (X-28..-21 vs pod inner face X-28.5), so no magazine/channel notch.
    return pod_module_right().mirror("YZ")


@lru_cache(maxsize=1)
def pod_feed_pusher_right():
    """Per-pod BB pusher + sliding magazine gate at feed REST.

    Push pose = translate +Y by P.BB_FEED_STROKE (24 mm).  The top plate
    (Z260.8-263.8, above the feed SG90 case) has an X-elongated slot so the
    rotating SG90 crank pin drives the pusher along Y while sliding in X.
    An integral gate blade (Z206.4..207.5, below the upper flywheel minimum
    Z207.8) has a 6.2 mm hole aligned with the magazine bore at REST; after
    0.3 mm of push it blocks the bore so the next BB cannot drop into the
    channel until the pusher is home again, making repeated feed cycles
    possible without a spring or separate servo.  A vertical bridge inside
    the bore joins the blade to the high arm (Z209.8..210.4) over the rails.
    """
    px = P.POD_X
    parts = [
        box(px - 3.0, px + 3.0, -2.0, 4.8, 202.0, 208.0),   # shoe in BB channel
        # Narrow neck stays inside the bore envelope (X<=px+3.0) so the +X
        # channel rail is never cut; the high arm clears the rail and roof.
        box(px + 2.0, px + 3.0, -9.0, 0.0, 202.0, 210.4),   # shoe-to-arm neck
        box(px + 2.5, px + 15.0, -9.0, -5.2, 209.8, 210.4), # high outboard arm
        box(px + 12.0, px + 15.0, -7.0, -3.0, 202.0, 271.0),  # outboard riser
        box(px - 3.0, px + 16.0, -24.0, -3.0, 268.0, 271.0),  # top yoke plate
        # Sliding gate blade below the upper flywheel minimum (Z207.8),
        # tied inside the bore (X<=px+3.2) up to the high bridge.
        box(px - P.BB_CH_HALF_X + 0.1, px + P.BB_CH_HALF_X - 0.1,
            -20.0, 12.0, 206.4, 207.5),
        box(px - P.BB_CH_HALF_X + 0.1, px + P.BB_CH_HALF_X - 0.1,
            -9.0, -5.2, 206.4, 210.4),
        box(px - P.BB_CH_HALF_X + 0.1, px + 15.0, -9.0, -5.2,
            209.8, 210.4),
    ]
    body = union_all(parts)
    # X-elongated pin slot (pin X runs px .. px+12 over the 24 mm push).
    # 4.4 mm slot width around the 4.0 mm pin gives 0.2 mm clearance per side.
    body = body.cut(box(px - 2.4, px + 14.4, -18.2, -13.8, 267.0, 271.5))
    # Gate hole: 6.2 mm allows a 6 mm BB to drop at rest, blocks after 0.3 mm.
    body = body.cut(cyl(px, P.BB_STAGING_Y, 3.1, 205.9, 208.0))
    return body


@lru_cache(maxsize=1)
def pod_feed_pusher_left():
    return pod_feed_pusher_right().mirror("YZ")


def pod_feed_pusher_at(side: str, stroke: float = 0.0):
    sh = pod_feed_pusher_right() if side == "right" else pod_feed_pusher_left()
    return sh.translate((0.0, stroke, 0.0))


def _feed_angle(stroke: float):
    c = max(-1.0, min(1.0, 1.0 - stroke / P.FEED_CRANK_R))
    return math.acos(c)


@lru_cache(maxsize=1)
def pod_feed_crank_right():
    """Feed SG90 crank at rest (arm pointing -Y, pin down into pusher slot)."""
    px = P.POD_X
    ys = P.POD_FEED_SERVO_Y
    body = cyl(px, ys, 5.0, 264.2, 267.2)
    body = body.union(box(px - 2.5, px + 2.5, ys - P.FEED_CRANK_R, ys, 264.2, 267.2))
    body = body.union(cyl(px, ys - P.FEED_CRANK_R, 2.0, 264.0, 271.5))
    body = body.cut(cyl(px, ys, 2.8, 263.0, 268.0))
    return body


@lru_cache(maxsize=1)
def pod_feed_crank_left():
    return pod_feed_crank_right().mirror("YZ")


def pod_feed_crank_at(side: str, stroke: float = 0.0):
    ang = math.degrees(_feed_angle(stroke))
    if side == "right":
        sh = pod_feed_crank_right()
        return sh.rotate((P.POD_X, P.POD_FEED_SERVO_Y, 0.0), (P.POD_X, P.POD_FEED_SERVO_Y, 1.0), ang)
    sh = pod_feed_crank_left()
    return sh.rotate((-P.POD_X, P.POD_FEED_SERVO_Y, 0.0), (-P.POD_X, P.POD_FEED_SERVO_Y, 1.0), -ang)


@lru_cache(maxsize=1)
def slide_crank_right():
    """Fixed-cradle slide SG90 crank at STOWED pose, right side.

    Servo axis at (X=60,Y=-16.5); crank arm points -X to the pin at X=34,
    Z243-246.5; pin reaches down through the pod module's top yoke slot
    (Z237-241).  Rotating +90 deg sweeps the pin through -Y (Y=-42.5) and
    another +90 deg reaches open X=86,Y=-16.5 = 52 mm travel.
    """
    px = P.POD_X
    cx, cy = P.SHIELD_YOKE_SERVO_X, P.SHIELD_YOKE_SERVO_Y
    z0, z1 = 243.0, 246.5
    body = cyl(cx, cy, 5.5, z0, z1)
    body = body.union(box(px, cx, cy - 3.0, cy + 3.0, z0, z1))
    body = body.union(cyl(px, cy, 2.1, 238.3, 244.8))
    body = body.cut(cyl(cx, cy, 2.8, z0 - 1.0, z1 + 1.0))
    return body


@lru_cache(maxsize=1)
def slide_crank_left():
    return slide_crank_right().mirror("YZ")


def slide_crank_at(side: str, offset: float = 0.0):
    """Posed slide crank for lateral module offset 0..SHIELD_TRAVEL mm."""
    r = P.SHIELD_YOKE_RADIUS
    c = max(-1.0, min(1.0, 1.0 - offset / r))
    delta = math.degrees(math.acos(c))
    if side == "right":
        sh = slide_crank_right()
        return sh.rotate((P.SHIELD_YOKE_SERVO_X, P.SHIELD_YOKE_SERVO_Y, 0.0),
                         (P.SHIELD_YOKE_SERVO_X, P.SHIELD_YOKE_SERVO_Y, 1.0), delta)
    sh = slide_crank_left()
    return sh.rotate((-P.SHIELD_YOKE_SERVO_X, P.SHIELD_YOKE_SERVO_Y, 0.0),
                     (-P.SHIELD_YOKE_SERVO_X, P.SHIELD_YOKE_SERVO_Y, 1.0), -delta)


@lru_cache(maxsize=1)
def camera_mount():
    """Eye-module carrier bolted on the cradle top arms; holds camera + LED ring.

    Camera lens axis +Y at X=+22; WS2812 ring axis +Y at X=-22; eye height
    Z=EYE_Z=282 mm.  Arms sit on the cradle top arms (top Z263.5); front
    mounting face is Y=5.5 (set back so camera/LED envelopes clear the
    shell inner wall through the full -10..+20 deg tilt sweep).  Bar X+/-34
    covers both module hole patterns (camera X14/30, LED ring X-22).
    """
    bar = box(-34.0, 34.0, 1.5, 5.5, 272.0, 292.0)
    mount = bar
    for sx in (-1.0, 1.0):
        xa, xb = sorted((sx * 24.0, sx * 29.0))
        pts = [(0.0, 263.5), (5.5, 263.5), (5.5, 288.0), (2.5, 288.0), (0.0, 272.0)]
        mount = mount.union(prism_yz(pts, xa, xb))
    holes = [
        (P.CAMERA_SLIT_X - 8.0, P.EYE_Z - 7.0),
        (P.CAMERA_SLIT_X + 8.0, P.EYE_Z - 7.0),
        (P.CAMERA_SLIT_X - 8.0, P.EYE_Z + 7.0),
        (P.CAMERA_SLIT_X + 8.0, P.EYE_Z + 7.0),
        (P.LED_SLIT_X, P.EYE_Z - 10.0),
        (P.LED_SLIT_X, P.EYE_Z + 10.0),
    ]
    for hx, hz in holes:
        mount = mount.cut(cyl_y(hx, hz, P.M2_CLEAR_D / 2.0, 0.5, 6.5))
    return mount


# ---------------------------------------------------------------------------
# Fit coupon and pan-mount test coupon
# ---------------------------------------------------------------------------


@lru_cache(maxsize=1)
def pan_mount_test_coupon():
    """Small flat test print to check the provisional MG996R flange pattern.

    Plate fits under the real servo ears and has a case clearance opening plus
    the same four +/-1 mm cross-slots (M3 clearance width) used on the split
    pan mounts.  Print this small coupon first to check the purchased servo's
    ear/flange pattern against the real part before printing the full pan
    mounts or final base_deck.  It does NOT verify ear thickness, ear
    underside height or final hole size/vertical fit; measure those with
    calipers first and update params.py.
    """
    t = P.PAN_MOUNT_TEST_COUPON_T
    margin = P.PAN_MOUNT_TEST_COUPON_MARGIN
    clear = P.PAN_MOUNT_TEST_COUPON_CASE_CLEAR
    cy = P.PAN_SERVO_CENTER_Y
    half_w = max(P.MG996R_BODY[1], P.MG996R_EAR_WIDTH) / 2.0
    half_l = P.MG996R_BODY[0] / 2.0
    ear_half_span = P.MG996R_EAR_SPAN / 2.0

    x0, x1 = -(half_w + margin), half_w + margin
    y0 = cy - ear_half_span - margin
    y1 = cy + ear_half_span + margin
    coupon = box(x0, x1, y0, y1, 0.0, t)
    if min(x1 - x0, y1 - y0) > 4.0:
        coupon = coupon.edges("|Z").fillet(1.5)
    # Case pass-through opening (body footprint plus 0.3 mm radial clearance).
    coupon = coupon.cut(box(
        -(half_w + clear), half_w + clear,
        cy - (half_l + clear), cy + (half_l + clear),
        -1.0, t + 1.0,
    ))
    # Four provisional ear-hole cross-slots (+/-1 mm each way).
    for sx in (-1.0, 1.0):
        hx = sx * P.MG996R_EAR_HOLE_SPACING_ACROSS / 2.0
        for hy in (
            P.MG996R_EAR_HOLE_FRONT_FROM_SHAFT,
            -P.MG996R_EAR_HOLE_REAR_FROM_SHAFT,
        ):
            coupon = _cut_cross_slot(
                coupon, hx, hy, -1.0, t + 1.0,
                P.MG996R_EAR_SLOT_PM, P.PAN_MOUNT_SLOT_W,
            )
    return coupon


@lru_cache(maxsize=1)
def fit_coupon():
    """90 x 70 x 8 mm calibration coupon for bearings, shafts and servos."""
    w, d, h = P.COUPON_SIZE
    c = rounded_slab(w, d, 0.0, h, 5.0)
    # 608ZZ blind pocket (diameter 22.15, depth 7.1) with push-out hole.
    c = c.cut(cyl(-28.0, 18.0, P.B608_POCKET_D / 2.0, 0.9, 8.2))
    c = c.cut(cyl(-28.0, 18.0, 4.1, -0.2, 1.0))
    # M3 clearance and pilot holes; M2 clearance; 8 mm shaft clearance.
    c = c.cut(cyl(-4.0, 24.0, P.M3_CLEAR_D / 2.0, -0.2, 8.2))
    c = c.cut(cyl(8.0, 24.0, P.M3_PILOT_D / 2.0, -0.2, 8.2))
    c = c.cut(cyl(22.0, 24.0, P.SHAFT_HOLE_D / 2.0, -0.2, 8.2))
    c = c.cut(cyl(34.0, 24.0, P.M2_CLEAR_D / 2.0, -0.2, 8.2))
    # MG996R body pass-through gauge 41.2 x 20.2 mm.
    c = c.cut(box(-20.6, 20.6, -10.1, 10.1, -0.2, 8.2).translate((-18.0, -14.0, 0.0)))
    # SG90 body pass-through gauge 23.0 x 12.4 mm.
    c = c.cut(box(-11.5, 11.5, -6.2, 6.2, -0.2, 8.2).translate((26.0, -14.0, 0.0)))
    return c
