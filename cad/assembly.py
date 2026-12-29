"""Placed OVIS-1 stationary tripod assembly (no walking base).

All printed parts are authored in the legacy body frame (shell Z130-300,
floor at FLOOR_BODY_Z=60) and placed in world coordinates by applying
P.BODY_Z_SHIFT=-60.  World floor is Z=0; shell spans world Z70-240.
"""
from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache

import cadquery as cq

import params as P
import parts_stationary as S


@dataclass
class Part:
    name: str
    shape: cq.Workplane
    material: str          # PLA+, PETG, TPU
    category: str          # shell, shield, structure, leg, petal, pod, accessory
    color: str
    factor: float
    qty: int = 1
    print_only: bool = False
    note: str = ""

    def mass_g(self):
        dens = {"PLA+": P.PLA_PLUS_DENSITY, "PETG": P.PETG_DENSITY, "TPU": P.TPU_DENSITY}[self.material]
        vol_mm3 = self.shape.val().Volume()
        return vol_mm3 / 1000.0 * dens * self.factor * self.qty


COLORS = {
    "white": "#e8e7e1",
    "dark": "#22262d",
    "petg": "#3e4a55",
    "leg": "#343b44",
    "tpu": "#16181b",
    "accent": "#7f8993",
    "orange": "#d65a31",
}


def _slide_dx(side: str, offset: float) -> float:
    return offset if side == "right" else -offset


def _shift_world(shape):
    return shape.translate((0.0, 0.0, P.BODY_Z_SHIFT))


def _tilt_body(shape, deg):
    if abs(deg) < 1e-9:
        return shape
    return shape.rotate((0.0, 0.0, P.TILT_AXIS_Z), (1.0, 0.0, P.TILT_AXIS_Z), deg)


@lru_cache(maxsize=8)
def placed_stationary_parts(opened: bool = False, tilt_deg: float = 0.0,
                            slide_offset: float | None = None):
    """World-coordinate placed stationary parts.

    opened=True slides both pod+shield modules outward by SHIELD_TRAVEL;
    slide_offset overrides the offset for sweep checks.  tilt_deg rotates
    the tilting cradle group about the world tilt axis (body Z205 -> world
    Z145) before placement.
    """
    offset = P.SHIELD_TRAVEL if opened else 0.0
    if slide_offset is not None:
        offset = float(slide_offset)

    fixed = []
    left, right = S.shell_halves()
    fixed.append(Part("shell_left", left, "PLA+", "shell", COLORS["white"], P.PRINT_MASS_FACTOR_SHELL))
    fixed.append(Part("shell_right", right, "PLA+", "shell", COLORS["white"], P.PRINT_MASS_FACTOR_SHELL))
    fixed.append(Part("turntable", S.turntable(), "PETG", "structure", COLORS["dark"], P.PRINT_MASS_FACTOR_BRACKET))
    fixed.append(Part("tilt_yoke", S.tilt_yoke(), "PETG", "structure", COLORS["dark"], P.PRINT_MASS_FACTOR_BRACKET))
    fixed.append(Part("base_tray", S.base_tray(), "PETG", "structure", COLORS["petg"], P.PRINT_MASS_FACTOR_BRACKET,
                      note="low stationary tray at floor; replaces the removed base drum"))
    fixed.append(Part("base_deck", S.base_deck(), "PETG", "structure", COLORS["petg"], P.PRINT_MASS_FACTOR_BRACKET,
                      note="PROVISIONAL compact pan deck (HOLD until real MG996R measured)"))
    fixed.append(Part("pan_mount_left", S.pan_mount_left(), "PETG", "structure", COLORS["accent"], P.PRINT_MASS_FACTOR_BRACKET,
                      note="PROVISIONAL MG996R ear mount left; do not final-print before measurement"))
    fixed.append(Part("pan_mount_right", S.pan_mount_right(), "PETG", "structure", COLORS["accent"], P.PRINT_MASS_FACTOR_BRACKET,
                      note="PROVISIONAL MG996R ear mount right; do not final-print before measurement"))
    for name in ("front_right", "front_left", "rear"):
        fixed.append(Part(f"leg_stationary_{name}", S.place_stationary_leg(name), "PETG", "leg",
                          COLORS["leg"], P.PRINT_MASS_FACTOR_BRACKET,
                          note="black PETG tripod leg under white shield petal"))
    for name in ("front_right", "front_left", "rear"):
        fixed.append(Part(f"petal_{name}", S.place_petal(name), "PLA+", "petal",
                          COLORS["white"], P.PRINT_MASS_FACTOR_SHELL,
                          note="white elongated leg shield petal; rear centred at 270 deg"))

    # Tilting group (cradle + camera mount + slide modules/shields/cranks).
    tilting = []
    tilting.append(Part("cradle", S.cradle(), "PETG", "structure", COLORS["dark"], P.PRINT_MASS_FACTOR_BRACKET,
                        note="tilting cradle with lateral T-rails X=18..74 and slide-servo shelves"))
    tilting.append(Part("camera_mount", S.camera_mount(), "PLA+", "structure", COLORS["white"], P.PRINT_MASS_FACTOR_SHELL))
    for side in ("right", "left"):
        dx = _slide_dx(side, offset)
        shield = S.wing_right_closed() if side == "right" else S.wing_left_closed()
        shield = shield.translate((dx, 0.0, 0.0))
        tilting.append(Part(f"shield_{side}", shield, "PLA+", "shield", COLORS["white"], P.PRINT_MASS_FACTOR_SHELL,
                            note="hingeless side shield; slides outboard with its pod on cradle rail"))
        pod = S.pod_module_right() if side == "right" else S.pod_module_left()
        tilting.append(Part(f"pod_module_{side}", pod.translate((dx, 0.0, 0.0)), "PETG", "pod", COLORS["petg"],
                            P.PRINT_MASS_FACTOR_BRACKET,
                            note="self-contained 6 mm BB pod + lateral rail shoe + yoke slot + feed shelf"))
        cov = S.pod_guard_cover() if side == "right" else S.pod_guard_cover().mirror("YZ")
        tilting.append(Part(f"pod_guard_cover_{side}", cov.translate((dx, 0.0, 0.0)), "PETG", "pod",
                            COLORS["accent"], P.PRINT_MASS_FACTOR_BRACKET,
                            note="removable motor guard/cover; moves with pod module"))
        pusher = S.pod_feed_pusher_right() if side == "right" else S.pod_feed_pusher_left()
        tilting.append(Part(f"pod_feed_pusher_{side}", pusher.translate((dx, 0.0, 0.0)), "PETG", "pod",
                            COLORS["accent"], P.PRINT_MASS_FACTOR_BRACKET,
                            note="per-pod BB pusher at rest; +24 mm feed stroke"))
        fcrank = S.pod_feed_crank_right() if side == "right" else S.pod_feed_crank_left()
        tilting.append(Part(f"pod_feed_crank_{side}", fcrank.translate((dx, 0.0, 0.0)), "PETG", "pod",
                            COLORS["dark"], P.PRINT_MASS_FACTOR_BRACKET,
                            note="per-pod feed SG90 crank at rest"))
        tilting.append(Part(f"slide_crank_{side}", S.slide_crank_at(side, offset), "PETG", "pod",
                            COLORS["dark"], P.PRINT_MASS_FACTOR_BRACKET,
                            note="fixed-cradle slide SG90 Scotch-yoke crank posed for module offset"))

    out = []
    for p in fixed:
        out.append(Part(p.name, _shift_world(p.shape), p.material, p.category, p.color,
                        p.factor, p.qty, p.print_only, p.note))
    for p in tilting:
        out.append(Part(p.name, _shift_world(_tilt_body(p.shape, tilt_deg)), p.material, p.category,
                        p.color, p.factor, p.qty, p.print_only, p.note))
    return out


# Removed: placed_walking_parts / placed_rig_parts / disc_drive_pose.  The
# walking mechanism and its test rig are no longer part of OVIS-1.


@lru_cache(maxsize=2)
def all_printable_parts():
    """Unique printable STL bodies for the stationary tripod OVIS-1."""
    out = {}
    left, right = S.shell_halves()
    out["shell_left"] = Part("shell_left", left, "PLA+", "shell", COLORS["white"], P.PRINT_MASS_FACTOR_SHELL)
    out["shell_right"] = Part("shell_right", right, "PLA+", "shell", COLORS["white"], P.PRINT_MASS_FACTOR_SHELL)
    out["shield_right"] = Part("shield_right", S.wing_right_closed(), "PLA+", "shield", COLORS["white"],
                               P.PRINT_MASS_FACTOR_SHELL, qty=1,
                               note="hingeless side shield, right (printed once; left uses shield_left STL)")
    out["shield_left"] = Part("shield_left", S.wing_left_closed(), "PLA+", "shield", COLORS["white"],
                              P.PRINT_MASS_FACTOR_SHELL, qty=1,
                              note="hingeless side shield, left (YZ mirror of shield_right)")
    out["turntable"] = Part("turntable", S.turntable(), "PETG", "structure", COLORS["dark"], P.PRINT_MASS_FACTOR_BRACKET)
    out["tilt_yoke"] = Part("tilt_yoke", S.tilt_yoke(), "PETG", "structure", COLORS["dark"], P.PRINT_MASS_FACTOR_BRACKET)
    out["cradle"] = Part("cradle", S.cradle(), "PETG", "structure", COLORS["dark"], P.PRINT_MASS_FACTOR_BRACKET,
                         note="tilting cradle incl. fixed lateral T-rails and slide-servo shelves")
    out["camera_mount"] = Part("camera_mount", S.camera_mount(), "PLA+", "structure", COLORS["white"], P.PRINT_MASS_FACTOR_SHELL)
    out["base_tray"] = Part("base_tray", S.base_tray(), "PETG", "structure", COLORS["petg"], P.PRINT_MASS_FACTOR_BRACKET,
                            note="low floor tray; no walking base drum")
    out["base_deck"] = Part("base_deck", S.base_deck(), "PETG", "structure", COLORS["petg"], P.PRINT_MASS_FACTOR_BRACKET,
                            note="HOLD/PROVISIONAL compact pan deck; do not print final until real MG996R ears measured")
    out["pan_mount_left"] = Part("pan_mount_left", S.pan_mount_left(), "PETG", "structure", COLORS["accent"], P.PRINT_MASS_FACTOR_BRACKET,
                                 note="PROVISIONAL MG996R ear mount left; NOT verified")
    out["pan_mount_right"] = Part("pan_mount_right", S.pan_mount_right(), "PETG", "structure", COLORS["accent"], P.PRINT_MASS_FACTOR_BRACKET,
                                  note="PROVISIONAL MG996R ear mount right; NOT verified")
    out["pan_mount_test_coupon"] = Part("pan_mount_test_coupon", S.pan_mount_test_coupon(), "PETG", "accessory",
                                        COLORS["accent"], P.PRINT_MASS_FACTOR_BRACKET, qty=0, print_only=True,
                                        note="provisional ear/flange test coupon; print first, not part of installed mass")
    out["leg_stationary"] = Part("leg_stationary", S.leg_stationary_local(), "PETG", "leg", COLORS["leg"],
                                 P.PRINT_MASS_FACTOR_BRACKET, qty=3)
    out["petal"] = Part("petal", S.petal_local(), "PLA+", "petal", COLORS["white"],
                        P.PRINT_MASS_FACTOR_SHELL, qty=3,
                        note="white elongated leg shield petal; print 3 at 30/150/270 deg")
    out["foot_pad_stationary_optional"] = Part("foot_pad_stationary_optional", S.foot_pad(), "TPU", "leg",
                                               COLORS["tpu"], 0.9, qty=0, print_only=True,
                                               note="optional 2 mm TPU foot pad under each leg (print 3 if used; not installed mass)")
    out["pod_module_right"] = Part("pod_module_right", S.pod_module_right(), "PETG", "pod", COLORS["petg"],
                                   P.PRINT_MASS_FACTOR_BRACKET, qty=1,
                                   note="right 6 mm BB pod module")
    out["pod_module_left"] = Part("pod_module_left", S.pod_module_left(), "PETG", "pod", COLORS["petg"],
                                  P.PRINT_MASS_FACTOR_BRACKET, qty=1,
                                  note="left 6 mm BB pod module (YZ mirror; bearing stays inboard of wall)")
    out["pod_guard_cover"] = Part("pod_guard_cover", S.pod_guard_cover(), "PETG", "pod", COLORS["accent"],
                                  P.PRINT_MASS_FACTOR_BRACKET, qty=2,
                                  note="outer motor guard/clamp cover; print 2, mirror left")
    out["pod_feed_pusher_right"] = Part("pod_feed_pusher_right", S.pod_feed_pusher_right(), "PETG", "pod",
                                        COLORS["accent"], P.PRINT_MASS_FACTOR_BRACKET, qty=1,
                                        note="right per-pod BB pusher + sliding gate")
    out["pod_feed_pusher_left"] = Part("pod_feed_pusher_left", S.pod_feed_pusher_left(), "PETG", "pod",
                                       COLORS["accent"], P.PRINT_MASS_FACTOR_BRACKET, qty=1,
                                       note="left per-pod BB pusher + sliding gate (YZ mirror)")
    out["pod_feed_crank_right"] = Part("pod_feed_crank_right", S.pod_feed_crank_right(), "PETG", "pod",
                                       COLORS["dark"], P.PRINT_MASS_FACTOR_BRACKET, qty=1,
                                       note="right per-pod feed SG90 crank")
    out["pod_feed_crank_left"] = Part("pod_feed_crank_left", S.pod_feed_crank_left(), "PETG", "pod",
                                      COLORS["dark"], P.PRINT_MASS_FACTOR_BRACKET, qty=1,
                                      note="left per-pod feed SG90 crank (YZ mirror)")
    out["slide_crank_right"] = Part("slide_crank_right", S.slide_crank_right(), "PETG", "pod",
                                    COLORS["dark"], P.PRINT_MASS_FACTOR_BRACKET, qty=1,
                                    note="right slide SG90 Scotch-yoke crank")
    out["slide_crank_left"] = Part("slide_crank_left", S.slide_crank_left(), "PETG", "pod",
                                   COLORS["dark"], P.PRINT_MASS_FACTOR_BRACKET, qty=1,
                                   note="left slide SG90 Scotch-yoke crank (YZ mirror)")
    out["fit_coupon"] = Part("fit_coupon", S.fit_coupon(), "PETG", "accessory", COLORS["accent"],
                             P.PRINT_MASS_FACTOR_BRACKET, qty=0, print_only=True,
                             note="fit test coupon; not part of installed mass")
    return out


def group_map(parts):
    return {p.name: p for p in parts}


def rotate_tilt(shape, deg):
    """World-frame tilt rotation about X axis at body Z205 -> world Z145."""
    z = P.TILT_AXIS_Z + P.BODY_Z_SHIFT
    return shape.rotate((0.0, 0.0, z), (1.0, 0.0, z), deg)


def rotate_pan(shape, deg):
    return shape.rotate((0.0, 0.0, 0.0), (0.0, 0.0, 1.0), deg)
