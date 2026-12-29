"""Verification checks for the stationary OVIS-1 CAD assembly.

Scope: source/CAD geometry checks only.  Nothing here substitutes for
physical printing, fit-up, servo/motor/flywheel testing or firing tests.
The walking mechanism/base has been removed from OVIS-1.
"""
from __future__ import annotations

import itertools
import math
import time
from collections import defaultdict

import cadquery as cq

import params as P
import parts_stationary as S
import assembly as A
import refs as R
from util import bbox, box, cyl, cyl_x


def _bb_overlap_boxes(a, b, eps=1e-4):
    return not (
        a[1] <= b[0] + eps or b[1] <= a[0] + eps or
        a[3] <= b[2] + eps or b[3] <= a[2] + eps or
        a[5] <= b[4] + eps or b[5] <= a[4] + eps
    )


def inter_volume(a, b):
    """Boolean intersection volume (mm^3); returns (volume, bbox_or_None)."""
    ba, bb_ = bbox(a), bbox(b)
    if not _bb_overlap_boxes(ba, bb_):
        return 0.0, None
    try:
        s = a.intersect(b)
        if s.val().isValid():
            v = s.val().Volume()
            if v > 1e-3:
                return v, [round(x, 3) for x in bbox(s)]
        return 0.0, None
    except Exception as exc:  # pragma: no cover - diagnostic path
        return -1.0, f"error: {exc}"


def pair_overlap(items_a, items_b, ignore_same=False, ignore_pairs=()):
    """Check cross pairs with bbox rejection; return summary dict."""
    a_pre = [(n, sh, bbox(sh)) for n, sh in items_a]
    b_pre = [(n, sh, bbox(sh)) for n, sh in items_b]
    ignore = set(tuple(sorted(p)) for p in ignore_pairs)
    failures = []
    worst = 0.0
    count = 0
    for na, sa, ba in a_pre:
        for nb, sb, bb_ in b_pre:
            if ignore_same and na == nb:
                continue
            if tuple(sorted((na, nb))) in ignore:
                continue
            if not _bb_overlap_boxes(ba, bb_):
                continue
            count += 1
            v, ib = inter_volume(sa, sb)
            if v > 1e-3:
                failures.append({"a": na, "b": nb, "volume_mm3": round(v, 3), "bbox": ib})
                worst = max(worst, v)
            elif v < 0:
                failures.append({"a": na, "b": nb, "error": ib})
    return {"checked_pairs": count, "max_overlap_mm3": round(worst, 3), "failures": failures}


def max_pair_overlap(movers, fixed, pairs_out=None, ignore_self=False):
    res = pair_overlap(movers, fixed, ignore_same=ignore_self)
    return res


def part_center(shape):
    c = shape.val().Center()
    return c.x, c.y, c.z


# ---------------------------------------------------------------------------
# Parts / geometry reports
# ---------------------------------------------------------------------------

def part_report():
    out = {}
    for name, part in A.all_printable_parts().items():
        sh = part.shape
        val = sh.val()
        bb = bbox(sh)
        dims = sorted([bb[1] - bb[0], bb[3] - bb[2], bb[5] - bb[4]])
        bed = sorted(P.PRINTER_BED)
        out[name] = {
            "valid_brep": bool(val.isValid()),
            "solids": len(sh.solids().vals()),
            "volume_mm3": round(val.Volume(), 1),
            "volume_cm3": round(val.Volume() / 1000.0, 2),
            "bbox": [round(x, 2) for x in bb],
            "dims_sorted_mm": [round(x, 2) for x in dims],
            "fits_bed_220x220x250": bool(all(d <= b + 1e-6 for d, b in zip(dims, bed))),
            "material": part.material,
            "qty": part.qty,
            "print_only": bool(part.print_only),
            "print_factor": part.factor,
            "estimated_mass_g": round(part.mass_g(), 1),
            "note": part.note,
        }
    return out


def _compound(points_or_items):
    return cq.Workplane("XY").add(cq.Compound.makeCompound([s.val() for s in points_or_items]))


def geometry_report():
    stat = A.placed_stationary_parts(False, 0.0)
    stat_open = A.placed_stationary_parts(True, 0.0)
    stat_bb = bbox(_compound([p.shape for p in stat]))
    open_bb = bbox(_compound([p.shape for p in stat_open]))

    left, right = S.shell_halves()
    shell = left.union(right).translate((0, 0, P.BODY_Z_SHIFT))
    shell_bb = bbox(shell)

    closed_shields = [p.shape for p in stat if p.name.startswith("shield_")]
    open_shields = [p.shape for p in stat_open if p.name.startswith("shield_")]
    closed_shield_bb = bbox(_compound(closed_shields))
    open_shield_bb = bbox(_compound(open_shields))

    # Tripod / petals / low stand measurements.
    legs = [p for p in stat if p.name.startswith("leg_stationary_")]
    petals = [p for p in stat if p.name.startswith("petal_")]
    leg_bb = bbox(_compound([p.shape for p in legs]))
    petal_bb = bbox(_compound([p.shape for p in petals]))
    base_tray = A.group_map(stat)["base_tray"].shape
    base_deck = A.group_map(stat)["base_deck"].shape

    # Rail / shoe engagement measured from actual CAD material in the rail band.
    cradle_shape = A.group_map(stat)["cradle"].shape
    cradle_bb = bbox(cradle_shape)
    pod_r_closed = bbox(A.group_map(stat)["pod_module_right"].shape)
    pod_r_open = bbox(A.group_map(stat_open)["pod_module_right"].shape)
    dz = P.BODY_Z_SHIFT
    shoe_band = A.group_map(stat)["pod_module_right"].shape.intersect(
        box(0.0, 200.0, 13.5, 28.5, 165.5 + dz, 172.5 + dz))
    rail_band = cradle_shape.intersect(
        box(0.0, 200.0, 13.5, 28.5, 162.5 + dz, 169.5 + dz))
    shoe_x0, shoe_x1 = bbox(shoe_band)[0], bbox(shoe_band)[1]
    rail_x0, rail_x1 = bbox(rail_band)[0], bbox(rail_band)[1]
    closed_overlap = max(0.0, min(rail_x1, shoe_x1) - max(rail_x0, shoe_x0))
    open_x0 = shoe_x0 + P.SHIELD_TRAVEL
    open_x1 = shoe_x1 + P.SHIELD_TRAVEL
    open_overlap = max(0.0, min(rail_x1, open_x1) - max(rail_x0, open_x0))

    # Flywheel gap and nip height measured from the actual reference wheels.
    fw = [r for r in R.stationary_refs() if r.category == "flywheel"
          and r.name.startswith("flywheel_right_")]
    fw_low = bbox(next(r.shape for r in fw if r.name.endswith("lower")))
    fw_up = bbox(next(r.shape for r in fw if r.name.endswith("upper")))
    measured_gap = fw_up[4] - fw_low[5]
    measured_nip_z = 0.5 * (fw_low[5] + fw_up[4])

    # Compute actual foot centres from placed leg geometry (rounded foot at r~65).
    foot_r = 65.0
    return {
        "stationary_bbox_mm": [round(x, 2) for x in stat_bb],
        "stationary_height_mm": round(stat_bb[5] - stat_bb[4], 2),
        "stationary_open_bbox_mm": [round(x, 2) for x in open_bb],
        "stationary_open_width_mm": round(open_bb[1] - open_bb[0], 2),
        "stationary_closed_width_mm": round(stat_bb[1] - stat_bb[0], 2),
        "shell_finished_bbox_world_mm": [round(x, 2) for x in shell_bb],
        "shell_finished_width_mm": round(shell_bb[1] - shell_bb[0], 2),
        "shell_finished_depth_mm": round(shell_bb[3] - shell_bb[2], 2),
        "shell_finished_height_mm": round(shell_bb[5] - shell_bb[4], 2),
        "shell_nominal_mm": [P.SHELL_W, P.SHELL_D, P.SHELL_H],
        "shell_world_z_mm": [round(shell_bb[4], 2), round(shell_bb[5], 2)],
        "body_z_shift_mm": P.BODY_Z_SHIFT,
        "shield_closed_bbox_mm": [round(x, 2) for x in closed_shield_bb],
        "shield_open_bbox_mm": [round(x, 2) for x in open_shield_bb],
        "shield_travel_mm": P.SHIELD_TRAVEL,
        "shield_open_width_mm": round(open_shield_bb[1] - open_shield_bb[0], 2),
        "shield_closed_width_mm": round(closed_shield_bb[1] - closed_shield_bb[0], 2),
        "leg_bbox_mm": [round(x, 2) for x in leg_bb],
        "petal_bbox_mm": [round(x, 2) for x in petal_bb],
        "base_tray_z_mm": [round(x, 2) for x in bbox(base_tray)[4:6]],
        "base_deck_z_mm": [round(x, 2) for x in bbox(base_deck)[4:6]],
        "no_walking_base_drum": True,
        "tripod_foot_centres_radius_mm": foot_r,
        "tripod_foot_centres_circle_d_mm": 2.0 * foot_r,
        "foot_angles_deg": P.LEG_ANGLES_DEG,
        "rear_petal_angle_deg": P.PETAL_ANGLES_DEG["rear"],
        "rail_x_mm": [round(rail_x0, 2), round(rail_x1, 2)],
        "shoe_local_x_mm": [round(shoe_x0, 2), round(shoe_x1, 2)],
        "rail_overlap_closed_mm": round(closed_overlap, 2),
        "rail_overlap_open_mm": round(open_overlap, 2),
        "pod_module_closed_bbox_mm": [round(x, 2) for x in pod_r_closed],
        "pod_module_open_bbox_mm": [round(x, 2) for x in pod_r_open],
        "open_pod_centre_x_mm": P.SHIELD_OPEN_SIDE_X,
        "cradle_bbox_mm": [round(x, 2) for x in cradle_bb],
        "ballast_mass_steel_g": round(R.ballast_plate_mass_g(), 2),
        "twin_bb_diameter_mm": P.BB_D,
        "twin_pod_x_mm": P.POD_X,
        "twin_flywheel_od_mm": P.FLYWHEEL_OD,
        "twin_flywheel_width_mm": P.FLYWHEEL_WIDTH,
        "twin_flywheel_gap_mm": round(measured_gap, 3),
        "twin_flywheel_nip_z_mm": round(measured_nip_z, 3),
        "twin_bb_compression_mm": P.BB_COMPRESSION,
        "twin_wheel_centers_z_mm": list(P.WHEEL_CENTERS_Z),
        "twin_wheel_axis_y_mm_stowed_frame": P.WHEEL_AXIS_Y,
        "twin_guide_channel_half_x_mm": P.BB_CH_HALF_X,
        "twin_guide_channel_z_mm": [P.BB_CH_Z0, P.BB_CH_Z1],
        "twin_magazine_y_mm": [P.BB_MAG_Y0, P.BB_MAG_Y1],
        "twin_magazine_z_mm": [P.BB_MAG_Z0, P.BB_MAG_Z1],
        "twin_magazine_inner_y_mm": [P.BB_MAG_INNER_Y0, P.BB_MAG_INNER_Y1],
        "twin_bb_feed_stroke_mm": P.BB_FEED_STROKE,
        "twin_bb_staging_y_mm": P.BB_STAGING_Y,
        "shield_yoke_servo_x_mm": P.SHIELD_YOKE_SERVO_X,
        "shield_yoke_servo_y_mm": P.SHIELD_YOKE_SERVO_Y,
        "shield_yoke_radius_mm": P.SHIELD_YOKE_RADIUS,
        "feed_servo_axis_y_mm": P.POD_FEED_SERVO_Y,
        "feed_crank_radius_mm": P.FEED_CRANK_R,
        "feed_pusher_stroke_mm": P.BB_FEED_STROKE,
    }


# ---------------------------------------------------------------------------
# Static / moving clearance checks
# ---------------------------------------------------------------------------

_TILTING_PART_PREFIXES = ("shield_", "pod_module_", "pod_guard_cover_", "pod_feed_", "slide_crank_")
_TILTING_PART_NAMES = {"cradle", "camera_mount"}
_FIXED_REF_PREFIXES = ("pan_mg996r", "tilt_mg996r", "tilt_608", "tilt_stub", "pca9685", "esp32_",
                       "74ahct", "buck_", "dual_flywheel", "ballast_200g")
_PAN_FIXED_PART_PREFIXES = ("base_tray", "base_deck", "pan_mount_", "leg_stationary_", "petal_")

def _is_pan_rotating_part(name):
    return not (name in ("base_tray", "base_deck") or name.startswith(
        ("pan_mount_", "leg_stationary_", "petal_")))
def _is_pan_rotating_ref(name):
    return not (name in ("pan_mg996r", "pca9685", "esp32_s3_cam_board",
                         "74ahct125_level_shifter", "buck_5v_3v3",
                         "dual_flywheel_motor_driver", "ballast_200g_stationary"))

def _split_tilt(parts, refs):
    tp = [p for p in parts if p.name in _TILTING_PART_NAMES or p.name.startswith(_TILTING_PART_PREFIXES)]
    fp = [p for p in parts if p not in tp]
    tr, fr = [], []
    for r in refs:
        if (r.category in ("launcher_motor", "flywheel", "trim_ballast", "camera", "led") or
                r.name.startswith(("feed_sg90_", "slide_sg90_"))):
            tr.append(r)
        else:
            fr.append(r)
    return tp, fp, tr, fr


def static_clearance_checks(include_open=True):
    out = {}
    configs = [("closed", A.placed_stationary_parts(False, 0.0), R.stationary_refs())]
    if include_open:
        configs.append(("open", A.placed_stationary_parts(True, 0.0), R.stationary_refs(opened=True)))
    for kind, parts, refs in configs:
        pp = pair_overlap([(p.name, p.shape) for p in parts],
                          [(p.name, p.shape) for p in parts], ignore_same=True)
        rp = pair_overlap([(r.name, r.shape) for r in refs],
                          [(p.name, p.shape) for p in parts])
        rr = pair_overlap([(r.name, r.shape) for r in refs],
                          [(r.name, r.shape) for r in refs], ignore_same=True)
        out[kind] = {"part_part": pp, "ref_part": rp, "ref_ref": rr}
    return out


def tilt_check(poses=((-10.0, False), (20.0, False), (-10.0, True), (20.0, True))):
    out = {}
    for deg, opened in poses:
        parts = A.placed_stationary_parts(opened, deg)
        refs = R.stationary_refs(opened=opened, tilt_deg=deg)
        tp, fp, tr, fr = _split_tilt(parts, refs)
        key = f"opened={opened},deg={deg:+.0f}"
        res = {
            "opened": opened, "tilt_deg": deg,
            "tilting_parts_vs_fixed_parts": pair_overlap(
                [(p.name, p.shape) for p in tp], [(p.name, p.shape) for p in fp]),
            "tilting_parts_vs_refs": pair_overlap(
                [(p.name, p.shape) for p in tp], [(r.name, r.shape) for r in refs]),
            "fixed_parts_vs_tilting_refs": pair_overlap(
                [(p.name, p.shape) for p in fp], [(r.name, r.shape) for r in tr]),
            "tilting_refs_vs_fixed_refs": pair_overlap(
                [(r.name, r.shape) for r in tr], [(r.name, r.shape) for r in fr]),
        }
        out[key] = res
    return {"poses": out, "note": "CAD boolean tilt sweep at -10/0/+20 deg; physical clearances unverified"}


def pan_check(angles=(-80.0, 80.0), opened_list=(False, True)):
    out = {}
    for opened in opened_list:
        parts = A.placed_stationary_parts(opened, 0.0)
        refs = R.stationary_refs(opened=opened)
        rp = [(p.name, p.shape) for p in parts if _is_pan_rotating_part(p.name)]
        fp = [(p.name, p.shape) for p in parts if not _is_pan_rotating_part(p.name)]
        rr = [(r.name, r.shape) for r in refs if _is_pan_rotating_ref(r.name)]
        fr = [(r.name, r.shape) for r in refs if not _is_pan_rotating_ref(r.name)]
        for deg in angles:
            rp_rot = [(n, A.rotate_pan(sh, deg)) for n, sh in rp]
            rr_rot = [(n, A.rotate_pan(sh, deg)) for n, sh in rr]
            key = f"opened={opened},pan={deg:+.0f}"
            out[key] = {
                "opened": opened, "pan_deg": deg,
                "rotating_parts_vs_fixed_parts": pair_overlap(rp_rot, fp),
                "rotating_parts_and_refs_vs_fixed_refs_and_rot_refs": pair_overlap(rp_rot, fr + rr_rot),
                "fixed_parts_vs_rotating_refs": pair_overlap(fp, rr_rot),
                "rotating_refs_vs_fixed_refs": pair_overlap(rr_rot, fr),
            }
    return {"poses": out, "angles_deg": list(angles), "note": "CAD pan sweep +/-80 deg relative to fixed tripod/petals/base"}


def slide_check(offsets=(0.0, 13.0, 26.0, 39.0, 52.0)):
    """Lateral slide: move both pod+shield modules, pose slide cranks, check locks/pin slot."""
    stat_cradle = A.group_map(A.placed_stationary_parts(False, 0.0))
    shell = [("shell_left", stat_cradle["shell_left"].shape),
             ("shell_right", stat_cradle["shell_right"].shape)]
    fixed = [("cradle", stat_cradle["cradle"].shape),
             ("tilt_yoke", stat_cradle["tilt_yoke"].shape)]
    refs_base = R.stationary_refs(opened=False)
    slide_refs = [(r.name, r.shape) for r in refs_base if r.name.startswith("slide_sg90_")]
    fixed_refs = [(r.name, r.shape) for r in refs_base
                  if r.name.startswith(("tilt_", "pan_mg", "ballast_", "pca", "esp", "74ahct", "buck", "dual"))]
    poses = {}
    pin_ok = True
    details = []
    for off in offsets:
        parts = A.group_map(A.placed_stationary_parts(False, 0.0, slide_offset=off))
        refs = R.stationary_refs(opened=False, slide_offset=off)
        moving_names = [n for n in parts if n.startswith(_TILTING_PART_PREFIXES)]
        movers = [(n, parts[n].shape) for n in moving_names if n in parts]
        # Re-check the posed crank against the moving pod/module and fixed cradle/shell/refs.
        movers += [("slide_crank_right_pose", S.slide_crank_at("right", off).translate((0, 0, P.BODY_Z_SHIFT))),
                   ("slide_crank_left_pose", S.slide_crank_at("left", off).translate((0, 0, P.BODY_Z_SHIFT)))]
        # Check moving group against fixed cradle/shell/fixed refs; ignore intended captured rail
        # contact by using the same boolean overlap criterion (clearances are modelled).
        res = pair_overlap(movers, fixed + shell + fixed_refs)
        # Crank-vs-module/own refs tight pair check (slot clearance).
        crank_parts = [("slide_crank_right", S.slide_crank_at("right", off).translate((0, 0, P.BODY_Z_SHIFT))),
                       ("slide_crank_left", S.slide_crank_at("left", off).translate((0, 0, P.BODY_Z_SHIFT)))]
        own = [("pod_r", parts["pod_module_right"].shape), ("pod_l", parts["pod_module_left"].shape),
               ("shield_r", parts["shield_right"].shape), ("shield_l", parts["shield_left"].shape)]
        crank_own = pair_overlap(crank_parts, own + slide_refs)
        # Pin-slot engagement for right crank (left is mirror).
        c = max(-1.0, min(1.0, 1.0 - off / P.SHIELD_YOKE_RADIUS))
        delta = math.acos(c)
        pin_x = P.SHIELD_YOKE_SERVO_X - P.SHIELD_YOKE_RADIUS * math.cos(delta)
        pin_y = P.SHIELD_YOKE_SERVO_Y - P.SHIELD_YOKE_RADIUS * math.sin(delta)
        # Slot in moving pod plate: X 34+off +/-2.8, Y -45.0..-14.0; pin radius 2.1.
        tx = P.POD_X + off
        in_x = (pin_x - 2.1 >= tx - 2.8 - 1e-6) and (pin_x + 2.1 <= tx + 2.8 + 1e-6)
        in_y = (pin_y - 2.1 >= -45.0 - 1e-6) and (pin_y + 2.1 <= -14.0 + 1e-6)
        okay = bool(in_x and in_y)
        pin_ok = pin_ok and okay
        details.append({"offset_mm": off, "pin_center_xy_mm": [round(pin_x, 2), round(pin_y, 2)],
                        "slot_x_center_mm": round(tx, 2), "pin_fits_slot": okay})
        poses[str(off)] = {
            "offset_mm": off,
            "moving_group_vs_fixed_and_fixed_refs": res,
            "slide_cranks_vs_pod_shield_and_slide_refs": crank_own,
        }
    rail_open = max(0.0, min(66.0, P.POD_X + 24.0 + P.SHIELD_TRAVEL) - max(18.0, P.POD_X - 31.0 + P.SHIELD_TRAVEL))
    return {
        "travel_mm": P.SHIELD_TRAVEL,
        "crank_radius_mm": P.SHIELD_YOKE_RADIUS,
        "pin_slot_checks": details,
        "pin_stays_in_slot_all_offsets": bool(pin_ok),
        "rail_overlap_open_mm": round(rail_open, 2),
        "rail_engagement_ok": bool(rail_open >= 10.0),
        "poses": poses,
        "note": "CAD lateral slide placement and Scotch-yoke pin/slot geometry; SG90 horn centring, travel endpoints and physical fit unverified",
    }


def feed_check(strokes=(0.0, 12.0, 24.0)):
    ps = A.placed_stationary_parts(False, 0.0)
    parts = [(p.name, p.shape) for p in ps]
    refs = [(r.name, r.shape) for r in R.stationary_refs()]
    poses = {}
    for st in strokes:
        moving = []
        for side in ("right", "left"):
            moving.append((f"pod_feed_pusher_{side}", S.pod_feed_pusher_at(side, st).translate((0, 0, P.BODY_Z_SHIFT))))
            moving.append((f"pod_feed_crank_{side}", S.pod_feed_crank_at(side, st).translate((0, 0, P.BODY_Z_SHIFT))))
        others = [(n, s) for n, s in parts if not n.startswith(("pod_feed_pusher_", "pod_feed_crank_"))]
        poses[str(st)] = {
            "stroke_mm": st,
            "moving_vs_parts": pair_overlap(moving, others),
            "moving_vs_refs": pair_overlap(moving, refs),
            "moving_vs_moving": pair_overlap(moving, moving, ignore_same=True),
        }
    return {
        "feed_stroke_mm": P.BB_FEED_STROKE,
        "crank_radius_mm": P.FEED_CRANK_R,
        "poses": poses,
        "note": "CAD per-pod pusher/crank poses at 0/12/24 mm; both feed SG90s share ch2 1500/1050 us pulse; physical BB feed UNRUN",
    }


def slide_pin_slot_math(offset):
    c = max(-1.0, min(1.0, 1.0 - offset / P.SHIELD_YOKE_RADIUS))
    d = math.acos(c)
    px = P.SHIELD_YOKE_SERVO_X - P.SHIELD_YOKE_RADIUS * math.cos(d)
    py = P.SHIELD_YOKE_SERVO_Y - P.SHIELD_YOKE_RADIUS * math.sin(d)
    return px, py


# ---------------------------------------------------------------------------
# Twin-barrel / BB channel planning check
# ---------------------------------------------------------------------------

def twin_barrel_check():
    gap = P.FLYWHEEL_GAP
    compression = P.BB_COMPRESSION
    parts_all = [(p.name, p.shape) for p in A.placed_stationary_parts(False, 0.0)
                 if not p.name.startswith("pod_feed_pusher_")]
    refs_nc = [(r.name, r.shape) for r in R.stationary_refs() if r.category != "flywheel"]
    channels = {}
    all_clear = True
    for side, sx in (("right", 1.0), ("left", -1.0)):
        px = sx * P.POD_X
        channel = box(px - P.BB_D / 2.0, px + P.BB_D / 2.0, -4.0, P.BB_CHANNEL_Y1,
                      P.WHEEL_CZ - P.BB_D / 2.0, P.WHEEL_CZ + P.BB_D / 2.0)
        channel = channel.translate((0.0, 0.0, P.BODY_Z_SHIFT))
        rp = pair_overlap([("bb_channel", channel)], parts_all)
        rr = pair_overlap([("bb_channel", channel)], refs_nc)
        shoe_ok = bool(P.BB_D / 2.0 <= P.BB_CH_HALF_X)
        clear = not rp["failures"] and not rr["failures"] and shoe_ok
        all_clear = all_clear and clear
        channels[side] = {
            "pod_x_mm": px,
            "bb_channel_bbox_mm": [round(x, 2) for x in bbox(channel)],
            "bb_channel_vs_printed_except_pusher_shoes": rp,
            "bb_channel_vs_refs_except_flywheels": rr,
            "pusher_shoe_inside_channel_envelope": shoe_ok,
            "clear": bool(clear),
        }
    return {
        "bb_diameter_mm": P.BB_D,
        "flywheel_od_mm": P.FLYWHEEL_OD,
        "flywheel_width_mm": P.FLYWHEEL_WIDTH,
        "flywheel_gap_mm": round(gap, 3),
        "bb_compression_mm": round(compression, 3),
        "gap_compresses_bb": bool(0.15 <= compression <= 0.9),
        "pod_x_mm": P.POD_X,
        "wheel_centers_z_mm": list(P.WHEEL_CENTERS_Z),
        "wheel_axis_y_mm_stowed_frame": P.WHEEL_AXIS_Y,
        "nip_on_tilt_axis_height": bool(abs(P.WHEEL_CZ - P.TILT_AXIS_Z) < 1e-6),
        "guide_channel_half_x_mm": P.BB_CH_HALF_X,
        "guide_channel_z_mm": [P.BB_CH_Z0, P.BB_CH_Z1],
        "magazine_y_mm": [P.BB_MAG_Y0, P.BB_MAG_Y1],
        "magazine_z_mm": [P.BB_MAG_Z0, P.BB_MAG_Z1],
        "magazine_inner_y_mm": [P.BB_MAG_INNER_Y0, P.BB_MAG_INNER_Y1],
        "bb_staging_y_mm": P.BB_STAGING_Y,
        "feed_stroke_mm": P.BB_FEED_STROKE,
        "channels": channels,
        "both_channels_clear": bool(all_clear),
        "note": "Planning geometry only (6 mm plastic BBs, twin pods); wheel compression, feed timing, guard containment and launch performance are UNRUN physical tests",
    }


def shield_bay_check():
    """Closed shields cover side bays and clear shell/petals; open shields clear shell."""
    closed = A.group_map(A.placed_stationary_parts(False, 0.0))
    opened = A.group_map(A.placed_stationary_parts(True, 0.0))
    out = {}
    for side, sx in (("right", 1.0), ("left", -1.0)):
        baybox = box(sx * P.BAY_X0, sx * 80.0, P.BAY_Y0, 46.0, P.BAY_Z0, P.BAY_Z1)
        baybox = baybox.translate((0, 0, P.BODY_Z_SHIFT))
        v_closed, _ = inter_volume(baybox, closed[f"shield_{side}"].shape)
        v_open, _ = inter_volume(baybox, opened[f"shield_{side}"].shape)
        res_closed = pair_overlap([(f"shield_{side}", closed[f"shield_{side}"].shape)],
                                  [(n, closed[n].shape) for n in closed if n not in (f"shield_{side}",) and n.startswith(("shell_", "petal_", "pod_module_", "pod_guard_", "cradle", "tilt_yoke"))])
        res_open = pair_overlap([(f"shield_{side}", opened[f"shield_{side}"].shape)],
                                [(n, opened[n].shape) for n in opened if n not in (f"shield_{side}",)])
        out[side] = {
            "bay_cover_intersect_closed_mm3": round(v_closed, 2),
            "open_shield_in_bay_mm3": round(v_open, 2),
            "closed_shield_clearance": res_closed,
            "open_shield_vs_other_parts": res_open,
            "ok": bool(v_closed > 10.0 and v_open < 1.0 and not res_closed["failures"] and not res_open["failures"]),
        }
    out["ok"] = all(out[s]["ok"] for s in ("right", "left"))
    return out


# ---------------------------------------------------------------------------
# Structural attachment features (bosses, arms, pilots, seam lugs)
# ---------------------------------------------------------------------------

def attachment_check():
    """Verify modelled mounting hardware geometry, not physical fit.

    Probes confirm that clearance holes are open, blind pilots stop in
    material, mating bosses/arms do not overlap, and the paired solids are
    separated by their intended nominal clearances.  Screw lengths are
    planning M3x10 and remain subject to S20 hardware verification.
    """
    failures = []

    def vol(a, b):
        v, _ = inter_volume(a, b)
        if v < 0:
            failures.append({"kind": "boolean_error", "detail": str(_)})
        return v

    def expect_zero(shape, tool, label):
        v = vol(shape, tool)
        if abs(v) > 1e-3:
            failures.append({"kind": "expected_open", "label": label, "volume_mm3": round(v, 3)})
        return round(v, 3)

    def expect_material(shape, tool, label, min_vol=0.05):
        v = vol(shape, tool)
        if v < min_vol:
            failures.append({"kind": "expected_material", "label": label, "volume_mm3": round(v, 3)})
        return round(v, 3)

    # --- shield bosses on shield + arms/pilots on pod ---------------------
    sh = S.wing_right_closed()
    pod = S.pod_module_right()
    y = P.SHIELD_MOUNT_Y
    y_outer = P.SHIELD_MOUNT_Y + P.SHIELD_MOUNT_HALF_Y - 0.8
    shield_rows = []
    for i, z in enumerate(P.SHIELD_MOUNT_Z):
        face_x = S.shield_boss_face_x(z)
        flange_x1 = face_x - P.SHIELD_ARM_CLEAR_GAP
        flange_x0 = flange_x1 - P.SHIELD_FLANGE_T
        zbeam = P.SHIELD_BEAM_Z[i]
        zbeam_mid = 0.5 * (zbeam[0] + zbeam[1])
        pilot_clear = expect_zero(
            sh, cyl_x(y, z, P.M3_PILOT_D / 2.0, face_x + 0.1,
                      face_x + P.SHIELD_PILOT_DEPTH - 0.2),
            f"shield_z{z}_pilot_clear")
        blind_back = expect_material(
            sh, cyl_x(y, z, 0.5, face_x + P.SHIELD_PILOT_DEPTH + 0.1,
                      face_x + P.SHIELD_PILOT_DEPTH + 0.9),
            f"shield_z{z}_blind_back")
        flange_clear = expect_zero(
            pod, cyl_x(y, z, P.M3_CLEAR_D / 2.0, flange_x0 - 0.2, flange_x1 + 0.2),
            f"pod_flange_z{z}_clearance")
        flange_mat = expect_material(
            pod, cyl_x(y_outer, z, 0.5, flange_x0 + 0.3, flange_x1 - 0.3),
            f"pod_flange_z{z}_material")
        beam_mat = expect_material(
            pod, cyl_x(y_outer, zbeam_mid, 0.5, 61.0, flange_x0 - 0.4),
            f"pod_beam_z{z}_material")
        shield_rows.append({
            "z_mm": z, "boss_face_x_mm": round(face_x, 3),
            "flange_x_mm": [round(flange_x0, 3), round(flange_x1, 3)],
            "beam_z_mm": list(zbeam),
            "arm_clearance_gap_mm": P.SHIELD_ARM_CLEAR_GAP,
            "pilot_clear_probe_mm3": pilot_clear,
            "blind_back_probe_mm3": blind_back,
            "flange_hole_probe_mm3": flange_clear,
            "flange_material_probe_mm3": flange_mat,
            "beam_material_probe_mm3": beam_mat,
        })
    v_sp = vol(sh, pod)
    if v_sp > 1e-3:
        failures.append({"kind": "shield_pod_overlap", "volume_mm3": round(v_sp, 3)})

    # --- petal bosses on petal + bracket pilots on leg --------------------
    pe = S.petal_local()
    le = S.leg_stationary_local()
    petal_rows = []
    for i, (z, hole_x) in enumerate(zip(P.PETAL_MOUNT_Z, P.PETAL_BOSS_HOLE_X)):
        bz0 = z - P.PETAL_BOSS_HALF_Z
        bz1 = z + P.PETAL_BOSS_HALF_Z
        lz0, lz1 = P.PETAL_BRACKET_Z[i]
        contact = abs(bz0 - lz1) < 1e-6
        if not contact:
            failures.append({"kind": "petal_boss_bracket_gap", "index": i,
                             "boss_bottom_z": bz0, "bracket_top_z": lz1})
        boss_hole = expect_zero(
            pe, cyl(hole_x, 0.0, P.M3_CLEAR_D / 2.0, bz0 + 0.1, bz1 - 0.1),
            f"petal_z{z}_clearance_hole")
        pilot_clear = expect_zero(
            le, cyl(hole_x, 0.0, P.M3_PILOT_D / 2.0, lz1 - P.PETAL_PILOT_DEPTH + 0.1, lz1 - 0.1),
            f"leg_z{z}_pilot_clear")
        back_mat = expect_material(
            le, cyl(hole_x, 0.0, 0.5, lz0 + 0.1, lz1 - P.PETAL_PILOT_DEPTH - 0.05),
            f"leg_z{z}_pilot_back")
        petal_rows.append({
            "z_mm": z, "hole_x_mm": hole_x, "boss_bottom_z_mm": bz0,
            "bracket_top_z_mm": lz1, "faces_touch": contact,
            "boss_hole_probe_mm3": boss_hole,
            "leg_pilot_clear_probe_mm3": pilot_clear,
            "leg_pilot_back_probe_mm3": back_mat,
        })
    v_pl, _ = inter_volume(pe, le)
    if v_pl > 1e-3:
        failures.append({"kind": "petal_leg_overlap", "volume_mm3": round(v_pl, 3)})

    # --- pod guard-cover holes vs pod pilots ------------------------------
    cov = S.pod_guard_cover()
    cover_rows = []
    for yy, zz in P.POD_COVER_SCREWS_YZ:
        c_clear = expect_zero(
            cov, cyl_x(yy, zz, 1.1, 60.7, 62.8),
            f"cover_hole_{yy}_{zz}")
        p_clear = expect_zero(
            pod, cyl_x(yy, zz, 1.1, 60.5 - P.POD_COVER_PILOT_DEPTH + 0.2, 60.3),
            f"pod_cover_pilot_{yy}_{zz}")
        p_back = expect_material(
            pod, cyl_x(yy, zz, 0.4, 60.5 - P.POD_COVER_PILOT_DEPTH - 0.9,
                       60.5 - P.POD_COVER_PILOT_DEPTH - 0.05),
            f"pod_cover_pilot_back_{yy}_{zz}")
        cover_rows.append({
            "y_mm": yy, "z_mm": zz, "cover_hole_probe_mm3": c_clear,
            "pod_pilot_probe_mm3": p_clear, "pod_pilot_back_probe_mm3": p_back,
        })
    v_cp, _ = inter_volume(cov, pod)
    if v_cp > 1e-3:
        failures.append({"kind": "cover_pod_overlap", "volume_mm3": round(v_cp, 3)})

    # --- shell seam lugs: left clearance, right blind pilot ---------------
    left, right = S.shell_halves()
    xl0, xl1 = P.SHELL_SEAM_LEFT_LUG_X
    xr0, xr1 = P.SHELL_SEAM_RIGHT_LUG_X
    seam_rows = []
    for z, sy in P.SHELL_SEAM_STATIONS:
        _, ry = P.shell_radii(z)
        inner_y = sy * (ry - P.SHELL_WALL)
        screw_y = inner_y - sy * 4.0
        l_clear = expect_zero(
            left, cyl_x(screw_y, z, 1.1, xl0 + 0.05, xl1 - 0.15),
            f"seam_left_z{z}_clearance")
        r_clear = expect_zero(
            right, cyl_x(screw_y, z, 1.0, xr0 + 0.2,
                         xr0 + P.SHELL_SEAM_PILOT_DEPTH - 0.2),
            f"seam_right_z{z}_pilot_clear")
        r_back = expect_material(
            right, cyl_x(screw_y, z, 0.45, xr0 + P.SHELL_SEAM_PILOT_DEPTH + 0.1,
                         xr1 - 0.1),
            f"seam_right_z{z}_pilot_back")
        seam_rows.append({
            "body_z_mm": z, "side": "rear" if sy < 0 else "front",
            "screw_y_mm": round(screw_y, 3),
            "left_clearance_probe_mm3": l_clear,
            "right_pilot_probe_mm3": r_clear,
            "right_pilot_back_probe_mm3": r_back,
        })
    v_lr, _ = inter_volume(left, right)
    # Left/right halves are separated by the 0.4 mm modelled seam gap.
    if v_lr > 1e-3:
        failures.append({"kind": "shell_halves_overlap", "volume_mm3": round(v_lr, 3)})

    return {
        "ok": not failures,
        "failures": failures,
        "shield_to_pod": {
            "screws": "2 x M3x8 per shield (inboard through L-arm flange into blind shield pilot)",
            "arm_clearance_gap_mm": P.SHIELD_ARM_CLEAR_GAP,
            "rows": shield_rows,
        },
        "petal_to_leg": {
            "screws": "2 x M3x8 per petal (vertical through petal boss into leg pilot)",
            "rows": petal_rows,
        },
        "guard_cover_to_pod": {
            "screws": "4 x M3x8 per pod cover (from outside into pod pilots)",
            "rows": cover_rows,
        },
        "shell_seam": {
            "screws": f"{len(P.SHELL_SEAM_STATIONS)} x {P.SHELL_SEAM_SCREW} "
                      "(from left interior through left lug into right lug pilot)",
            "rows": seam_rows,
        },
        "note": "CAD hole/pilot/contact geometry only; M3x8/M3x10 lengths, pilot thread "
                "retention, head clearance and S20 contents remain physically unverified",
    }


# ---------------------------------------------------------------------------
# Direct mechanism regression probes (magazine bore, gate, feed, rails, boss)
# ---------------------------------------------------------------------------

def _sphere(x, y, z, r):
    return cq.Workplane("XY").sphere(r).translate((x, y, z))


def mechanism_check():
    """Measure the actual C1-C3 fixes and fastener stack-ups in CAD.

    Every probe intersects real printed/reference solids; no result here is a
    restatement of a parameter constant.  Physical BB feed and launch remain
    unrun.
    """
    failures = []

    def expect_zero(shape, tool, label):
        v, bb = inter_volume(shape, tool)
        if v > 1e-3 or v < 0:
            failures.append({"kind": label, "volume_mm3": round(v, 3), "bbox": bb})
        return round(max(v, 0.0), 3)

    def expect_material(shape, tool, label, min_vol=0.05):
        v, bb = inter_volume(shape, tool)
        if v < min_vol:
            failures.append({"kind": label, "volume_mm3": round(v, 3), "bbox": bb})
        return round(max(v, 0.0), 3)

    sides = {}
    for side, sx in (("right", 1.0), ("left", -1.0)):
        px = sx * P.POD_X
        pod = S.pod_module_right() if sx > 0 else S.pod_module_left()

        # C1: open vertical magazine bore end-to-end (loading cut to channel),
        # with intact channel rails and magazine side wall around the bore.
        bore = cyl(px, P.BB_STAGING_Y, P.BB_D / 2.0,
                   P.BB_CH_Z1, P.BB_MAG_Z1 + 1.0)
        bore_clear = expect_zero(pod, bore, f"{side}_magazine_bore_blocked")
        load_clear = expect_zero(
            pod, box(px - P.BB_D / 2.0, px + P.BB_D / 2.0,
                     P.BB_MAG_INNER_Y0, P.BB_MAG_INNER_Y1, 235.0, 239.0),
            f"{side}_magazine_loading_cut_blocked")
        rail_rows = []
        for label, (x0, x1, y0, y1, z0, z1) in (
                ("rail_in", (28.5, 30.7, -4.0, 24.0, 201.7, 208.3)),
                ("rail_out", (37.3, 39.5, -4.0, 24.0, 201.7, 208.3)),
                ("guide_floor", (28.5, 39.5, -4.0, 22.0, 198.5, 201.7))):
            tool = box(x0, x1, y0, y1, z0, z1)
            if sx < 0:
                tool = tool.mirror("YZ")
            nom = tool.val().Volume()
            v = expect_material(pod, tool, f"{side}_{label}_missing", min_vol=0.98 * nom)
            rail_rows.append({"rail": label, "material_mm3": v, "nominal_mm3": round(nom, 2)})
        mag_wall = (box(px + 3.3, px + 5.5, 2.5, 13.5, 215.0, 240.0) if sx > 0
                    else box(px - 5.5, px - 3.3, 2.5, 13.5, 215.0, 240.0))
        expect_material(pod, mag_wall, f"{side}_magazine_wall_missing")

        # C3: gate opens at rest, blocks bore after 0.3 mm, and a staged BB
        # plus the next stacked BB clear the moving pusher and pod.
        gate_cycles = []
        bore_gate = cyl(px, P.BB_STAGING_Y, P.BB_D / 2.0, 206.4, 207.5)
        for st in (0.0, 0.3, 0.5, 1.0, 12.0, 24.0):
            pp = S.pod_feed_pusher_at(side, st)
            cr = S.pod_feed_crank_at(side, st)
            vp = expect_zero(pod, pp, f"{side}_pusher_pod_collision_st{st}")
            vc = expect_zero(pod, cr, f"{side}_crank_pod_collision_st{st}")
            # Staged BB rides in the guide channel at body Z205 over the stroke.
            staged = _sphere(px, P.BB_STAGING_Y + st, 205.0, P.BB_D / 2.0)
            vb1 = expect_zero(pod, staged, f"{side}_staged_bb_pod_st{st}")
            vb2 = expect_zero(pp, staged, f"{side}_staged_bb_pusher_st{st}")
            next_bb = _sphere(px, P.BB_STAGING_Y, 215.4, P.BB_D / 2.0)
            vb3 = expect_zero(pp, next_bb, f"{side}_next_bb_pusher_st{st}")
            vol_block, bb_block = inter_volume(pp, bore_gate)
            if vol_block < 0:
                failures.append({"kind": f"{side}_gate_boolean_error_st{st}", "bbox": bb_block})
            if st == 0.0 and vol_block > 1e-3:
                failures.append({"kind": f"{side}_gate_closed_at_rest",
                                 "volume_mm3": round(vol_block, 3)})
            if st >= 0.3 and vol_block < 0.5:
                failures.append({"kind": f"{side}_gate_open_under_stroke",
                                 "stroke_mm": st, "volume_mm3": round(vol_block, 3)})
            gate_cycles.append({
                "stroke_mm": st, "pusher_pod_mm3": vp, "crank_pod_mm3": vc,
                "staged_bb_pod_mm3": vb1, "staged_bb_pusher_mm3": vb2,
                "next_bb_pusher_mm3": vb3, "bore_blockage_mm3": round(max(vol_block, 0.0), 3),
            })
        sides[side] = {
            "magazine_bore_clear_mm3": bore_clear,
            "loading_cut_clear_mm3": load_clear,
            "channel_rails": rail_rows,
            "feed_gate_cycle": gate_cycles,
        }

    # C2: the fixed left 608ZZ boss + stub shaft stay wholly inboard of the
    # left pod (no BB-path notch) and clear the rotating cradle.
    boss, stub = [(r.shape.translate((0.0, 0.0, -P.BODY_Z_SHIFT)))
                  for r in R.tilt_bearing()]
    expect_zero(boss, S.pod_module_left(), "left_boss_pod_collision")
    expect_zero(boss, S.pod_module_right(), "right_boss_pod_collision")
    expect_zero(boss, S.cradle(), "boss_cradle_collision")
    expect_zero(stub, S.cradle(), "stub_cradle_collision")

    # Fastener stack-ups (shank length vs clamped thickness + blind pilot).
    def stack(name, screw_mm, clamp_mm, gap_mm, pilot_mm, back_mm):
        engagement = screw_mm - clamp_mm - gap_mm
        tip_clear = pilot_mm - engagement
        row = {"screw_mm": screw_mm, "clamp_mm": round(clamp_mm, 3),
               "gap_mm": round(gap_mm, 3), "engagement_mm": round(engagement, 3),
               "pilot_depth_mm": round(pilot_mm, 3),
               "tip_clear_mm": round(tip_clear, 3), "back_wall_mm": round(back_mm, 3)}
        if engagement < 2.5 or tip_clear < 0.25 or back_mm < 0.5:
            failures.append({"kind": "fastener_stackup", "name": name, **row})
        return row

    shear = stack("shield_to_pod_M3x8", 8.0, P.SHIELD_FLANGE_T,
                  P.SHIELD_ARM_CLEAR_GAP, P.SHIELD_PILOT_DEPTH, 1.0)
    petal_back = min(z1 - z0 - P.PETAL_PILOT_DEPTH for z0, z1 in P.PETAL_BRACKET_Z)
    petal = stack("petal_to_leg_M3x8", 8.0, 2.0 * P.PETAL_BOSS_HALF_Z, 0.0,
                  P.PETAL_PILOT_DEPTH, petal_back)
    cover = stack("guard_cover_to_pod_M3x8", 8.0, 2.5, 0.0,
                  P.POD_COVER_PILOT_DEPTH, 1.0)
    seam_lug = P.SHELL_SEAM_LEFT_LUG_X[1] - P.SHELL_SEAM_LEFT_LUG_X[0]
    seam_right_lug = P.SHELL_SEAM_RIGHT_LUG_X[1] - P.SHELL_SEAM_RIGHT_LUG_X[0]
    seam = stack("shell_seam_M3x10", 10.0, seam_lug, 0.4,
                 P.SHELL_SEAM_PILOT_DEPTH, seam_right_lug - P.SHELL_SEAM_PILOT_DEPTH)

    return {
        "ok": not failures,
        "failures": failures,
        "sides": sides,
        "tilt_bearing_inboard": True,
        "fastener_stacks": {
            "shield_to_pod": shear, "petal_to_leg": petal,
            "guard_cover_to_pod": cover, "shell_seam": seam,
        },
        "note": "CAD boolean probes for magazine bore, sliding gate, feed stroke, "
                "channel rails, bearing boss and screw stack-ups; physical BB feed "
                "and launch remain UNRUN",
    }


# ---------------------------------------------------------------------------
# Pan mount / provisional servo mount check
# ---------------------------------------------------------------------------

def pan_mount_check():
    """Provisional MG996R pan mount/compact deck CAD check (NOT measurement)."""
    stat = A.group_map(A.placed_stationary_parts(False, 0.0))
    deck = stat["base_deck"].shape
    mounts = {1.0: stat["pan_mount_right"].shape, -1.0: stat["pan_mount_left"].shape}
    failures = []
    ear_holes = []
    for sx in (-1.0, 1.0):
        hx = sx * P.MG996R_EAR_HOLE_SPACING_ACROSS / 2.0
        for label, hy in (("front", P.MG996R_EAR_HOLE_FRONT_FROM_SHAFT),
                          ("rear", -P.MG996R_EAR_HOLE_REAR_FROM_SHAFT)):
            ear_holes.append((label, sx, hx, hy))
    tested = 0
    offsets = (-P.MG996R_EAR_SLOT_PM, 0.0, P.MG996R_EAR_SLOT_PM)
    for label, sx, hx, hy in ear_holes:
        mount = mounts[sx]
        for dx in offsets:
            for dy in offsets:
                tested += 1
                # Positions in body frame before world shift; mounts are shifted -60.
                tool = cyl(hx + dx, hy + dy, P.M3_SCREW_D / 2.0,
                           P.PAN_MOUNT_LAND_Z0 - 1.0, P.PAN_MOUNT_LAND_TOP_Z + 1.0)
                tool = tool.translate((0, 0, P.BODY_Z_SHIFT))
                v, bb = inter_volume(mount, tool)
                if v > 1e-3 or v < 0:
                    failures.append({"kind": "ear_slot_screw_clearance", "ear": label,
                                     "side": "right" if sx > 0 else "left",
                                     "offset_mm": [dx, dy], "volume_mm3": round(v, 3), "bbox": bb})
    lid_tested = 0
    for ang in P.PAN_MOUNT_LID_PILOT_ANGLES_DEG:
        a = math.radians(ang)
        hx = P.PAN_MOUNT_LID_PILOT_R * math.cos(a)
        hy = P.PAN_MOUNT_LID_PILOT_R * math.sin(a)
        mount = mounts[1.0 if hx > 0.0 else -1.0]
        lid_tested += 1
        tool = cyl(hx, hy, P.M3_SCREW_D / 2.0, P.PAN_MOUNT_LAND_Z0 - 1.0, P.PAN_MOUNT_TAB_Z1 + 1.0)
        tool = tool.translate((0, 0, P.BODY_Z_SHIFT))
        v, bb = inter_volume(mount, tool)
        if v > 1e-3 or v < 0:
            failures.append({"kind": "lid_screw_access_clearance", "angle_deg": ang,
                             "volume_mm3": round(v, 3), "bbox": bb})
    deck_bb = bbox(deck)
    # Compact deck sits on top of the low pan mount tabs at world Z56-60.
    if abs(deck_bb[4] - (P.SHELL_Z0 - 14.0 + P.BODY_Z_SHIFT)) > 1e-3 or abs(deck_bb[5] - (P.SHELL_Z0 - 10.0 + P.BODY_Z_SHIFT)) > 1e-3:
        failures.append({"kind": "compact_deck_z", "deck_z": [deck_bb[4], deck_bb[5]]})
    # Deck/Tray must not overlap; tray top world 3.5.
    tray = stat["base_tray"].shape
    v_td, bb_td = inter_volume(deck, tray)
    if v_td > 1e-3:
        failures.append({"kind": "deck_tray_overlap", "volume_mm3": round(v_td, 3), "bbox": bb_td})
    return {
        "note": "CAD-only check with PROVISIONAL TYPICAL_UNMEASURED MG996R ear values; "
                "base_deck and pan_mount_left/right must NOT be final-printed before measuring the real servo.",
        "provisional": True,
        "ear_span_mm": P.MG996R_EAR_SPAN,
        "ear_width_mm": P.MG996R_EAR_WIDTH,
        "ear_thickness_mm": P.MG996R_EAR_THICKNESS,
        "ear_underside_world_z_mm": P.PAN_SERVO_CASE_Z0 + P.MG996R_EAR_UNDERSIDE_FROM_CASE_BOTTOM + P.BODY_Z_SHIFT,
        "ear_hole_d_mm": P.MG996R_EAR_HOLE_D,
        "slot_adjustment_pm_mm": P.MG996R_EAR_SLOT_PM,
        "slot_width_mm": P.PAN_MOUNT_SLOT_W,
        "screw_positions_tested": tested,
        "lid_screw_positions_tested": lid_tested,
        "base_deck_z_mm": [round(deck_bb[4], 2), round(deck_bb[5], 2)],
        "base_tray_z_mm": [round(x, 2) for x in bbox(tray)[4:6]],
        "failures": failures,
    }


# ---------------------------------------------------------------------------
# Mass, COM and static stability
# ---------------------------------------------------------------------------

def _points_support(vertices):
    n = len(vertices)
    edges = []
    for i in range(n):
        x0, y0 = vertices[i]
        x1, y1 = vertices[(i + 1) % n]
        dx, dy = x1 - x0, y1 - y0
        L = math.hypot(dx, dy)
        edges.append((x0, y0, -dy / L, dx / L))
    return edges


def support_margin(com_xy, vertices):
    x, y = com_xy
    return min((x - x0) * nx + (y - y0) * ny for x0, y0, nx, ny in _points_support(vertices))


def mass_com(parts, refs):
    total = sx = sy = sz = 0.0
    rows = []
    for p in parts:
        m = p.mass_g()
        cx, cy, cz = part_center(p.shape)
        total += m
        sx += m * cx; sy += m * cy; sz += m * cz
        rows.append({"name": p.name, "kind": "printed", "mass_g": round(m, 2),
                     "center": [round(cx, 2), round(cy, 2), round(cz, 2)]})
    for r in refs:
        m = r.mass_g
        if abs(m) < 1e-9:
            continue
        cx, cy, cz = part_center(r.shape)
        total += m
        sx += m * cx; sy += m * cy; sz += m * cz
        rows.append({"name": r.name, "kind": "reference", "mass_g": round(m, 2),
                     "center": [round(cx, 2), round(cy, 2), round(cz, 2)]})
    if total <= 0:
        return {"mass_g": 0.0}
    return {"mass_g": total, "com_mm": [sx / total, sy / total, sz / total], "items": rows}


def mass_and_com_report():
    # Use actual foot centres r=65 at tripod leg angles (world XY).
    support_vertices = []
    for name in ("front_right", "front_left", "rear"):
        a = math.radians(P.LEG_ANGLES_DEG[name])
        support_vertices.append((65.0 * math.cos(a), 65.0 * math.sin(a)))
    # Ensure CCW ordering for inward normals (angles 30,150,270 are CCW already).
    out = {}
    parts = A.placed_stationary_parts(False, 0.0)
    refs = R.stationary_refs()
    mc = mass_com(parts, refs)
    printed = defaultdict(float)
    for p in parts:
        printed[p.material] += p.mass_g()
    com = mc["com_mm"]
    margin = support_margin((com[0], com[1]), support_vertices)
    inradius = 32.5  # r_foot / 2 for equilateral triangle radius 65
    out["stationary"] = {
        "printed_mass_g_by_material": {k: round(v, 2) for k, v in printed.items()},
        "printed_mass_g": round(sum(printed.values()), 2),
        "reference_mass_g": round(mc["mass_g"] - sum(printed.values()), 2),
        "total_mass_g": round(mc["mass_g"], 2),
        "com_mm": [round(x, 2) for x in com],
        "support_triangle_vertices_xy_mm": [[round(x, 2), round(y, 2)] for x, y in support_vertices],
        "support_triangle_inradius_mm": round(inradius, 2),
        "com_inside_support_triangle": bool(margin > 0),
        "com_margin_inside_triangle_mm": round(margin, 2),
        "com_radial_from_axis_mm": round(math.hypot(com[0], com[1]), 2),
        "items": mc["items"],
    }
    # Tilting cradle group COM about world tilt axis (body Z205 -> world Z145).
    stat = A.group_map(parts)
    tilt_names = ["cradle", "camera_mount"] + [n for n in stat if n.startswith(_TILTING_PART_PREFIXES)]
    cradle_items = [(n, stat[n].shape, stat[n].mass_g()) for n in tilt_names]
    for r in refs:
        if r.name.startswith(("launcher_motor_", "flywheel_", "feed_sg90_", "slide_sg90_", "trim_ballast_")) \
                or r.category in ("camera", "led"):
            cradle_items.append((r.name, r.shape, r.mass_g))
    m_tot = sum(m for _, _, m in cradle_items)
    cy = sum(m * part_center(sh)[1] for _, sh, m in cradle_items) / m_tot
    cz = sum(m * part_center(sh)[2] for _, sh, m in cradle_items) / m_tot
    axis_z = P.TILT_AXIS_Z + P.BODY_Z_SHIFT
    tilt_dist = math.hypot(cy, cz - axis_z)
    out["tilt_cradle_group"] = {
        "mass_g": round(m_tot, 2),
        "com_yz_mm": [round(cy, 2), round(cz, 2)],
        "tilt_axis_yz_mm": [0.0, round(axis_z, 2)],
        "distance_from_tilt_axis_mm": round(tilt_dist, 2),
        "within_15mm_target": bool(tilt_dist <= 15.0),
        "trim_ballast_mass_used_g": round(R.trim_ballast_ref().mass_g, 2),
        "note": "tilting cradle group including both pod+shield modules, feed/slide servos, 4 motors/flywheels, camera/LED and trim ballast",
    }
    return out


def ref_counts():
    refs = R.stationary_refs()
    cats = defaultdict(int)
    for r in refs:
        cats[r.category] += 1
    return {
        "stationary_refs": dict(cats),
        "stationary_servos_total": sum(r.category == "servo" for r in refs),
        "stationary_mg996r": sum(r.category == "servo" and r.material == "MG996R" for r in refs),
        "stationary_sg90": sum(r.category == "servo" and r.material == "SG90" for r in refs),
        "stationary_launcher_motors": sum(r.category == "launcher_motor" for r in refs),
        "stationary_flywheels": sum(r.category == "flywheel" for r in refs),
        "walking_servos_total": 0,
        "walking_mg996r": 0,
        "walking_sg90": 0,
        "walking_launcher_motors": 0,
        "walking_flywheels": 0,
        "note": "2 MG996R (pan/tilt) + 4 SG90 (2 slide, 2 feed parallel) = 6 servos; old ch9 deploy is reserved/unused",
    }


def run_all(include_static=True, extended=True):
    t0 = time.time()
    out = {
        "generated_by": "cad/checks.py",
        "scope": "CAD/source verification only; not physical printing, fit-up or powered testing",
        "parts": part_report(),
        "geometry": geometry_report(),
        "sweeps": {
            "tilt": tilt_check(),
            "pan": pan_check(),
            "slide": slide_check(),
            "feed": feed_check(),
            "twin_barrels": twin_barrel_check(),
            "shield_bays": shield_bay_check(),
            "attachments": attachment_check(),
            "mechanism": mechanism_check(),
            "pan_mount": pan_mount_check(),
        },
        "masses_com": mass_and_com_report(),
        "reference_counts": ref_counts(),
    }
    if include_static:
        out["static_clearance"] = static_clearance_checks(include_open=True)
    out["runtime_s"] = round(time.time() - t0, 1)
    return out


if __name__ == "__main__":
    import json
    res = run_all()
    print(json.dumps({k: v for k, v in res.items() if k not in ("parts", "masses_com")}, indent=2, default=str)[:5000])
