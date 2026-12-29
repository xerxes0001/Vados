#!/usr/bin/env python3
"""Export OVIS-1 STL/STEP artifacts, run CAD checks and write reports.

Run from repository root:
    PYTHONPATH=cad python3 cad/build.py [--skip-checks] [--skip-step] [--skip-stl]

CAD/source verification only: no STL has been physically printed, no servo
measured and no firmware compiled/flashed/flashed or hardware powered.
"""
from __future__ import annotations

import argparse
import json
import shutil
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CAD = ROOT / "cad"
if str(CAD) not in sys.path:
    sys.path.insert(0, str(CAD))

import cadquery as cq  # noqa: E402
import trimesh  # noqa: E402

import assembly as A  # noqa: E402
import checks  # noqa: E402
import params as P  # noqa: E402
import refs as R  # noqa: E402
from util import bbox  # noqa: E402

STL_DIR = CAD / "exports" / "stl"
STEP_DIR = CAD / "exports" / "step"
STEP_PARTS_DIR = STEP_DIR / "parts"
VERIFICATION = CAD / "verification.json"
MASS_REPORT = ROOT / "docs" / "MASS_REPORT.md"

# Obsolete walking/base-drum artifacts from the removed walking iteration.
STALE_STL = (
    "base_deck", "base_tray", "pan_mount_left", "pan_mount_right",
    "base_drum", "base_drum_walk", "walking_leg", "walk_test_rig",
    "walking_foot_pad_front_right", "walking_foot_pad_front_left",
    "walking_foot_pad_rear", "belly_disc", "guide_bushing", "hip_shaft",
    "disc_crank", "disc_link", "dummy_weight_tray", "leash_pendant",
    "foot_pad_walking", "shared_carriage", "feed_bridge", "feed_crank",
    "feed_link", "deploy_crank", "front_apron", "launcher_mount",
    "wing_left", "wing_right",
)
STALE_STEP_PARTS = STALE_STL
STALE_STEP_FILES = (
    "ovis1_walking_assembly.step", "ovis1_walk_test_rig.step",
)


def export_stl(parts):
    STL_DIR.mkdir(parents=True, exist_ok=True)
    report = {}
    for name, part in parts.items():
        sh = part.shape
        bb = bbox(sh)
        norm = sh.translate((-(bb[0] + bb[1]) / 2.0, -(bb[2] + bb[3]) / 2.0, -bb[4]))
        path = STL_DIR / f"{name}.stl"
        cq.exporters.export(norm, str(path), tolerance=0.15, angularTolerance=0.25)
        tm = trimesh.load(str(path), force="mesh")
        report[name] = {
            "file": str(path.relative_to(ROOT)),
            "size_bytes": path.stat().st_size,
            "watertight": bool(tm.is_watertight),
            "winding_consistent": bool(tm.is_winding_consistent),
            "is_volume": bool(tm.is_volume),
            "faces": int(len(tm.faces)),
            "vertices": int(len(tm.vertices)),
            "mesh_volume_cm3": round(float(abs(tm.volume)) / 1000.0, 2),
            "bbox_sorted_mm": [round(float(x), 2) for x in sorted(tm.extents)],
            "fits_bed_220x220x250": bool(all(float(d) <= b + 1e-4 for d, b in zip(sorted(tm.extents), sorted(P.PRINTER_BED)))),
        }
        print(f"STL {name}: {report[name]['size_bytes']//1024} KiB, "
              f"watertight={report[name]['watertight']}, "
              f"winding={report[name]['winding_consistent']}", flush=True)
    return report


def _compound(shapes):
    return cq.Workplane("XY").add(cq.Compound.makeCompound([s.val() for s in shapes]))


def export_step_assembly(path: Path, parts, refs, label):
    shapes = [p.shape for p in parts] + [r.shape for r in refs]
    comp = _compound(shapes)
    cq.exporters.export(comp, str(path))
    size = path.stat().st_size
    print(f"STEP {label}: {size // (1024*1024)} MiB -> {path.relative_to(ROOT)}", flush=True)
    return {"file": str(path.relative_to(ROOT)), "size_bytes": size,
            "printed_parts": len(parts), "references": len(refs), "label": label}


def export_part_steps(parts):
    STEP_PARTS_DIR.mkdir(parents=True, exist_ok=True)
    out = {}
    for name, part in parts.items():
        path = STEP_PARTS_DIR / f"{name}.step"
        cq.exporters.export(part.shape, str(path))
        out[name] = {"file": str(path.relative_to(ROOT)), "size_bytes": path.stat().st_size}
    print(f"STEP parts: {len(out)} files", flush=True)
    return out


def export_step_all():
    STEP_DIR.mkdir(parents=True, exist_ok=True)
    out = {}
    out["parts"] = export_part_steps(A.all_printable_parts())
    stat_parts = A.placed_stationary_parts(False, 0.0)
    open_parts = A.placed_stationary_parts(True, 0.0)
    out["stationary"] = export_step_assembly(
        STEP_DIR / "ovis1_stationary_assembly.step", stat_parts, R.stationary_refs(),
        "OVIS-1 closed stationary tripod assembly (printed parts + reference envelopes)")
    out["open"] = export_step_assembly(
        STEP_DIR / "ovis1_open_assembly.step", open_parts, R.stationary_refs(opened=True),
        "OVIS-1 open shield/pod assembly (lateral slide 52 mm; printed parts + references)")
    target = STEP_DIR / "ovis1_assembly.step"
    shutil.copyfile(STEP_DIR / "ovis1_stationary_assembly.step", target)
    out["combined_stationary_copy"] = {"file": str(target.relative_to(ROOT)),
                                       "size_bytes": target.stat().st_size,
                                       "note": "copy of ovis1_stationary_assembly.step"}
    return out


def _walk_failures(node, path, out):
    if isinstance(node, dict):
        if node.get("failures"):
            out.append(f"{path}: {len(node['failures'])} clearance failure(s)")
        for k, v in node.items():
            if k != "failures":
                _walk_failures(v, f"{path}/{k}", out)
    elif isinstance(node, list):
        for i, v in enumerate(node):
            _walk_failures(v, f"{path}[{i}]", out)


def summarize(res, stl_report, step_report, *, skip_stl=False, skip_step=False):
    failures = []
    expected = set(res["parts"])
    if not skip_stl and set(stl_report) != expected:
        failures.append("STL inventory differs from checked parts")
    if not skip_step:
        if set(step_report.get("parts", {})) != expected:
            failures.append("STEP inventory differs from checked parts")
        for label in ("stationary", "open", "combined_stationary_copy"):
            if not step_report.get(label):
                failures.append(f"missing STEP assembly: {label}")
    for name, p in res["parts"].items():
        if not p["valid_brep"]:
            failures.append(f"part {name}: invalid BRep")
        if p["solids"] != 1:
            failures.append(f"part {name}: {p['solids']} solids")
        if not p["fits_bed_220x220x250"]:
            failures.append(f"part {name}: does not fit bed")
    for name, s in stl_report.items():
        if not s["watertight"]:
            failures.append(f"STL {name}: not watertight")
        if not s["winding_consistent"]:
            failures.append(f"STL {name}: winding inconsistent")
        if not s.get("is_volume"):
            failures.append(f"STL {name}: not a positive closed volume")
        if not s["fits_bed_220x220x250"]:
            failures.append(f"STL {name}: does not fit bed")
    _walk_failures(res.get("static_clearance", {}), "static_clearance", failures)
    _walk_failures(res.get("sweeps", {}), "sweeps", failures)

    g = res["geometry"]
    m = res["masses_com"]["stationary"]
    tc = res["masses_com"]["tilt_cradle_group"]
    rc = res["reference_counts"]
    sw = res["sweeps"]
    targets = {
        "height_240_plus_minus_10": bool(abs(g["stationary_height_mm"] - 240.0) <= 10.0),
        "hidden_hub_no_visible_base_deck": bool(
            g["no_visible_base_tray_or_deck"] and g["no_walking_base_drum"]
            and abs(g["hub_cap_z_world_mm"][0]) < 1e-6
            and g["hub_z_world_mm"][1] <= 70.0
            and g["hub_petal_min_radial_gap_mm"] >= 20.0),
        "rear_petal_centred_270deg": bool(abs(g["rear_petal_angle_deg"] - 270.0) < 0.1),
        "three_petals_three_legs": bool(
            sum(1 for p in res["parts"] if p.startswith("petal")) == 1 and res["parts"]["petal"]["qty"] == 3
            and res["parts"]["leg_stationary"]["qty"] == 3),
        "side_shields_slide_outboard": bool(
            g["stationary_open_width_mm"] > g["stationary_closed_width_mm"] + 60.0
            and g["shield_open_width_mm"] > g["shield_closed_width_mm"] + 100.0),
        "rail_engagement_open_ge_10mm": bool(sw["slide"]["rail_engagement_ok"]),
        "slide_crank_pin_stays_in_slot": bool(sw["slide"]["pin_stays_in_slot_all_offsets"]),
        "no_floor_ballast_plate": bool(
            all(not r.name.startswith("ballast_") for r in R.stationary_refs())),
        "stationary_servos_2mg996r_4sg90": bool(
            rc["stationary_servos_total"] == 6 and rc["stationary_mg996r"] == 2 and rc["stationary_sg90"] == 4),
        "no_walking_servos_or_motors": bool(
            rc["walking_servos_total"] == 0 and rc["walking_launcher_motors"] == 0 and rc["walking_flywheels"] == 0),
        "printed_mass_under_600g": bool(m["printed_mass_g"] < 600.0),
        "com_inside_support_triangle": bool(m["com_inside_support_triangle"]),
        "cradle_com_within_15mm_tilt_axis": bool(tc["within_15mm_target"]),
        "twin_barrels_pinch_6mm_bb_channels_clear": bool(
            sw["twin_barrels"]["gap_compresses_bb"]
            and sw["twin_barrels"]["both_channels_clear"]
            and sw["twin_barrels"]["nip_on_tilt_axis_height"]),
        "twin_pods_4_motors_4_flywheels": bool(
            rc["stationary_launcher_motors"] == 4 and rc["stationary_flywheels"] == 4),
        "shield_bay_checks": bool(sw["shield_bays"]["ok"]),
        "mg996r_pan_tilt_mount_checks": bool(
            not sw["pan_mount"]["failures"] and not sw["tilt_mount"]["failures"]
            and not sw["coupon"]["failures"]),
        "hidden_hub_checks": bool(
            sw["hub"]["ok"] and sw["pan_mount"]["insertion_path"]["path_clear"]
            and not sw["pan_mount"]["failures"]),
        "attachment_features_present": bool(sw["attachments"]["ok"]),
    }
    for k, v in targets.items():
        if not v:
            failures.append(f"target not met: {k}")

    status = "PASS_CAD_SOURCE_VERIFIED" if not failures else "FAIL_CAD_CHECKS"
    if not failures and (skip_stl or skip_step):
        status = "PARTIAL_CAD_CHECKS"
    summary = {
        "status": status,
        "cad_source_checks_passed": status == "PASS_CAD_SOURCE_VERIFIED",
        "release_status": "HOLD",
        "release_review": "docs/RELEASE_STATUS.md",
        "failures": failures,
        "targets": targets,
        "not_verified": [
            "No STL has been printed; dimensional fit, warping and layer strength are unverified",
            "No servo, brushed motor, flywheel, 6 mm plastic BB, bearing, shaft, magnet, switch, fuse, relay, motor driver, PCA9685 or ESP32 hardware was measured or powered",
            "MG996R geometry is the TowerPro official-datasheet NOMINAL envelope, not a measurement of the purchased clone: caliper-measure the real servo case/ears/holes/shaft and supplied horn, update params.py and re-run CAD, and print/fit pan_mount_test_coupon and fit_coupon before final-printing tripod_hub, hub_bottom_cap, tilt_yoke, cradle or other MG996R-interface parts",
            "S20 assorted hardware contents, lengths, stock and prices are UNVERIFIED; no physical fastener fit-up has been done",
            "Power/current/thermal/sag, E-stop/ARM hardware cut, four-motor driver, flywheel pinch/rotation direction, 6 mm BB feed/deploy timing and any firing test are UNRUN; safety scope is 6 mm plastic airsoft BBs only, with ANSI Z87.1/EN166 eye protection, controlled backstop and wheel guards/enclosures",
            "Lateral slide and tilt/pan servo horns/endpoints must be bench-calibrated; the supplied MG996R horn bolt pattern/spline coupling is not modelled beyond a nominal 24 x 3.5 mm disc envelope; no powered motion or load test has run",
            "Firmware/software still contain legacy wing/deploy/mobility state-machine semantics; PCA9685 ch9 deploy is reserved/unused in this stationary CAD revision (ch3/ch4 are intended for the two lateral slide SG90s, ch2 parallel feed) and requires firmware reconciliation before powered testing",
            "Camera FOV/vignette through the eye slit and cable routing through pan/tilt/slide joints need bench validation",
            "The rotary gel feeder (commit 586944f) is excluded from this OVIS-1 6 mm BB design; unrelated portal/stepper/tilt/gel work is untouched",
        ],
        "artifacts": {
            "stl_dir": str(STL_DIR.relative_to(ROOT)),
            "step_dir": str(STEP_DIR.relative_to(ROOT)),
            "stl_files": len(stl_report),
            "step_parts_dir": str(STEP_PARTS_DIR.relative_to(ROOT)),
            "step_parts_files": len(step_report.get("parts", {})),
            "step_assembly_labels": [k for k in step_report if k != "parts"],
            "checks_verification": str(VERIFICATION.relative_to(ROOT)),
            "mass_report": str(MASS_REPORT.relative_to(ROOT)),
        },
        "notes": [
            "Print masses are planning estimates (volume x material density x print factor), not slicer results.",
            "All clearance/sweep results are CAD boolean checks; tolerance fits rely on the printed fit coupon.",
            "World floor is Z=0 after BODY_Z_SHIFT=-60; shell spans world Z70-240, total height 240 mm.",
            "Hidden-hub architecture: fixed tripod_hub (OD 86, world Z3-68) with removable flush hub_bottom_cap (world Z0-3) replaces base_tray/base_deck/pan_mount_left/right and the 200 g floor ballast plate; powered MG996R waist pan rotation is retained inside the hub.",
            "No mobile base, drive drum, hip servos, belly disc or mobility documentation is part of this revision.",
        ],
    }
    return summary


def write_mass_report(res, summary):
    g = res["geometry"]
    m = res["masses_com"]
    parts = res["parts"]
    rc = res["reference_counts"]
    L = []
    L.append("# OVIS-1 mass, balance and CAD verification report\n")
    L.append("> **Scope:** generated from `cad/checks.py` / `cad/build.py` using CAD volumes and planning "
             "factors. **No printed part, servo, bearing or power measurement has been made on physical hardware.** "
             "Print factors are planning assumptions (shell/display 0.32; structural 0.48; TPU pads 0.90), "
             "not slicer-generated masses. Weigh every printed part and all purchased hardware before bench tests.\n")
    L.append(f"**CAD/source status:** `{summary['status']}` — "
             f"`{len(summary['failures'])}` CAD check failures.\n")
    L.append("## Geometry summary\n")
    L.append(f"- Stationary closed bbox: `{g['stationary_bbox_mm']}` mm; height `{g['stationary_height_mm']}` mm "
             f"(low egg body on a compact tripod stand; no mobile base).")
    L.append(f"- Shell finished bbox (world): `{g['shell_finished_bbox_world_mm']}` mm -> width "
             f"`{g['shell_finished_width_mm']}` mm, depth `{g['shell_finished_depth_mm']}` mm, height "
             f"`{g['shell_finished_height_mm']}` mm; nominal `{g['shell_nominal_mm']}` mm. World shell Z "
             f"`{g['shell_world_z_mm']}`, body frame shifted by `{g['body_z_shift_mm']}` mm.")
    L.append(f"- Three black PETG tripod legs + three white PLA+ shield petals at angles `{g['foot_angles_deg']}`; "
             f"rear petal centred at `{g['rear_petal_angle_deg']}`° (matches the backside reference photo). "
             f"Foot centres radius `{g['tripod_foot_centres_radius_mm']}` mm (Ø`{g['tripod_foot_centres_circle_d_mm']}` mm). "
             f"Petal bbox `{g['petal_bbox_mm']}` mm; leg bbox `{g['leg_bbox_mm']}` mm.")
    L.append(f"- Hidden hub base: fixed `tripod_hub` Ø{g['hub_diameter_mm']} mm, world Z `{g['hub_z_world_mm']}` mm "
             f"(body Z63-128) with removable flush `hub_bottom_cap` world Z `{g['hub_cap_z_world_mm']}` mm; "
             f"cavity Ø{g['hub_cavity_diameter_mm']} mm. Top bearing ring carries the rotating `turntable` "
             f"(world Z `{g['turntable_z_world_mm']}` mm); pan horn top world Z `{g['hub_pan_horn_top_world_z_mm']}` mm; "
             f"overhead pan-ear clamp bars world Z `{g['pan_clamp_z_world_mm']}` mm. Hub pads sit at least "
             f"`{g['hub_petal_min_radial_gap_mm']}` mm inside the petal inner screen, so there is no visible floor tray, "
             f"deck or pan block (powered waist pan retained; verify MG996R nominal mount against purchased clone).")
    L.append(f"- Side shields: closed width `{g['shield_closed_width_mm']}` mm, open width `{g['shield_open_width_mm']}` mm "
             f"(lateral travel `{g['shield_travel_mm']}` mm per side); open pod centreline X±`{g['open_pod_centre_x_mm']}` mm. "
             f"T-rail X `{g['rail_x_mm']}` mm, shoe local X `{g['shoe_local_x_mm']}` mm; rail overlap closed "
             f"`{g['rail_overlap_closed_mm']}` mm / open `{g['rail_overlap_open_mm']}` mm.")
    L.append(f"- No floor steel ballast plate, tray or exposed deck: the old ~200 g floor plate and split pan mounts are removed; "
             f"the fixed hub + cap enclose the vertical pan MG996R and five wall-mounted electronics envelopes. A captive steel "
             f"trim ballast `{m['tilt_cradle_group']['trim_ballast_mass_used_g']}` g remains on the tilting cradle rear shelf to trim tilt balance.")
    L.append("")
    L.append("## Printed parts (one STL per unique body; qty included in estimated mass)\n")
    L.append("| STL | Material | Qty | Volume (cm³) | Est. mass (g) | Sorted dims (mm) | Bed 220×220×250 | Watertight (STL) |")
    L.append("|---|---|---:|---:|---:|---|---|---|")
    for name, p in parts.items():
        st = res.get("stl", {}).get(name, {})
        qty = p["qty"]
        if p.get("print_only"):
            qty = f"{qty} (print-only/optional; excluded)"
        L.append(f"| `{name}` | {p['material']} | {qty} | {p['volume_cm3']} | {p['estimated_mass_g']} | "
                 f"{p['dims_sorted_mm']} | {'yes' if p['fits_bed_220x220x250'] else 'NO'} | "
                 f"{'yes' if st.get('watertight') else 'see json'} |")
    L.append("")
    L.append("Notes: left-hand mirrored bodies (`shield_left`, `pod_module_left`, `pod_feed_pusher_left`, "
             "`pod_feed_crank_left`, `slide_crank_left`) are installed qty 1 distinct STLs, not optional alternates. "
             "`pod_guard_cover` qty 2 prints the right STL twice (mirror one for the left). Print-only/optional bodies "
             "`foot_pad_stationary_optional` (optional 2 mm TPU foot pads, qty 3 if used), `pan_mount_test_coupon` and "
             "`fit_coupon` have qty 0 installed and are excluded from installed mass. MG996R geometry is the official "
             "datasheet nominal envelope (4 x Ø4 holes at 50 x 10 mm, ear span 54, 2.6 thick, 26.8 underside, 5.7 spline); "
             "print/fit `pan_mount_test_coupon` and caliper-measure the purchased servo before final-printing `tripod_hub`, "
             "`hub_bottom_cap`, `tilt_yoke` or `cradle`.\n")
    L.append("## Robot mass and static balance (CAD estimate)\n")
    L.append("| Configuration | Printed total (g) | Reference/hardware (g) | Total (g) | COM XYZ (mm) | "
             "Support-triangle margin (mm) |")
    L.append("|---|---:|---:|---:|---|---:|")
    s = m["stationary"]
    L.append(f"| stationary closed | {s['printed_mass_g']} | {s['reference_mass_g']} | {s['total_mass_g']} | "
             f"`{s['com_mm']}` | {s['com_margin_inside_triangle_mm']} |")
    L.append("")
    L.append(f"- Support triangle vertices (XY, foot centres): `{s['support_triangle_vertices_xy_mm']}` mm; "
             f"inradius `{s['support_triangle_inradius_mm']}` mm; COM radial offset `{s['com_radial_from_axis_mm']}` mm; "
             f"COM inside triangle: `{s['com_inside_support_triangle']}`.")
    L.append("- Stationary mass includes the fixed hidden hub + bottom cap, 6 servos "
             "(2× MG996R pan/tilt + 4× SG90 slide/feed), four 5 V brushed pod-motor envelopes, four flywheel envelopes, "
             "bearing/shaft, camera/LED and five wall-mounted electronics envelopes (inside the hub), and captive tilt trim ballast. "
             "It excludes external wall adapters, USB charger, relay/fuse/E-stop packaging and any leash/cable external to the robot.")
    L.append("- Material split: " + ", ".join(f"{mat} {grams:.1f} g" for mat, grams in s["printed_mass_g_by_material"].items()) + ".\n")
    tc = m["tilt_cradle_group"]
    L.append("### Tilt cradle group (both pods+shields, feed/slide servos, motors/flywheels, camera/LED, trim ballast)\n")
    L.append(f"- Mass `{tc['mass_g']}` g; COM (Y,Z) = `{tc['com_yz_mm']}` mm; tilt axis at `{tc['tilt_axis_yz_mm']}` mm; "
             f"distance `{tc['distance_from_tilt_axis_mm']}` mm (target ≤ 15 mm) -> "
             f"`{'within target' if tc['within_15mm_target'] else 'OUTSIDE target'}`; trim ballast `{tc['trim_ballast_mass_used_g']}` g.")
    L.append("- Weigh and balance the real assembly before any powered tilt/slide test.\n")
    L.append("## Twin 6 mm BB pod geometry summary (planning geometry only, not a firing test)\n")
    tb = res["sweeps"]["twin_barrels"]
    L.append(f"- Projectile scope: Ø`{g['twin_bb_diameter_mm']}` mm **plastic airsoft BBs only**. Two separate pods at X=`{g['twin_pod_x_mm']}` mm; "
             f"vertical-stack flywheel pair per pod Ø`{g['twin_flywheel_od_mm']}` × {g['twin_flywheel_width_mm']} mm, "
             f"centres body Z=`{g['twin_wheel_centers_z_mm']}` mm (world Z minus 60), dry gap `{g['twin_flywheel_gap_mm']}` mm "
             f"({round(g['twin_bb_compression_mm'], 2)} mm planned BB compression). Four 5 V brushed motors outboard; no AEG motor/gearbox.")
    L.append(f"- Per-pod gravity magazine Y`{g['twin_magazine_y_mm']}`, Z`{g['twin_magazine_z_mm']}`, inner Y`{g['twin_magazine_inner_y_mm']}`; "
             f"BB guide channel half-X `{g['twin_guide_channel_half_x_mm']}` mm, Z`{g['twin_guide_channel_z_mm']}`. "
             f"Both swept BB channels clear printed parts (excluding the modeled pusher shoes riding in the channel) and non-flywheel refs: "
             f"`{tb['both_channels_clear']}`.")
    L.append(f"- Feed: one SG90 per pod (parallel on PCA9685 ch2, 1500/1050 µs planning pulse) drives a modeled pusher + crank radius "
             f"`{g['feed_crank_radius_mm']}` mm, stroke `{g['feed_pusher_stroke_mm']}` mm (staging Y`{g['twin_bb_staging_y_mm']}` to nip). "
             f"Lateral slide: one SG90 per side on fixed cradle shelf at X±`{g['shield_yoke_servo_x_mm']}`, Y`{g['shield_yoke_servo_y_mm']}` mm; "
             f"180° Scotch-yoke crank radius `{g['shield_yoke_radius_mm']}` mm gives `{g['shield_travel_mm']}` mm travel per side. "
             f"RPM, nip force, rotation direction, feed/slide timing and actual 6 mm BB launch remain **UNRUN**; 6 mm plastic BBs only, eye protection/backstop/guards mandatory, no velocity/Joule claims.\n")
    L.append("## Reference counts\n")
    L.append(f"- Stationary servos: `{rc['stationary_servos_total']}` = {rc['stationary_mg996r']}× MG996R + {rc['stationary_sg90']}× SG90 "
             f"({rc['stationary_launcher_motors']} launcher motors, {rc['stationary_flywheels']} flywheels). "
             f"Categories: `{rc['stationary_refs']}`.")
    L.append("- Old CH9 deploy: reserved/unused in this stationary CAD revision; firmware still contains legacy ch9 deploy/wing logic "
             "and must be reconciled/documented before powering. No mobile-base servos, motors or references exist.\n")
    L.append("## Checks included in `cad/verification.json`\n")
    L.append("- BRep validity/single-solid/bed-fit for every printable STL; STL watertightness/winding/volume.")
    L.append("- Static part-part, reference-part and reference-reference clearances for closed and open slide poses.")
    L.append("- Tilt sweep poses -10°/+20° closed/open: tilting group vs fixed shell/yoke/turntable/refs and fixed parts vs tilting refs.")
    L.append("- Pan sweep ±80° closed/open: rotating shell/turntable/yoke/cradle group vs fixed hidden hub/cap/legs/petals/wall electronics.")
    L.append("- Lateral slide poses 0/13/26/39/52 mm: moving pod+shield group vs fixed cradle/shell/refs; slide cranks vs pods/shields/servos; pin-in-slot and rail-overlap math.")
    L.append("- Feed stroke poses 0/12/24 mm: per-pod pushers/cranks vs all parts/refs and each other.")
    L.append("- Twin-barrel planning check: 5.6 mm dry wheel gap vs 6.0 mm plastic BB, nip on tilt-axis height, clearance of both BB swept channels.")
    L.append("- Hidden hub check: hub/cap/turntable/shell/yoke contacts and overlaps; five wall-mounted electronics envelopes vs hub/cap/pan/turntable/shell/each other (0.25 mm z-clearances at PCA9685); radial leg roots (3 legs × 2× M3x10 into 5.0 mm blind pad pilots, 4.6 mm engagement, 0.4 mm tip clear, 0.7 mm back wall); hub hidden inside petal screen (≥26 mm radial gap); shell bottom lugs (4× M3x6 into turntable lobes, 3.0 mm engagement, 0.7 mm back wall) and tilt-yoke base (4× M3x6 pan-head in 2.0 mm counterbores into turntable platform pilots, 4.0 mm engagement, 0.8 mm tip clear, 0.7 mm back wall).")
    L.append("- MG996R pan stack in the hidden hub: 4-hole 50×10 ear pattern, overhead integral clamp bars (no lower lands), 4× M3x8 + 0.5 mm washer from below into 5.4 mm blind pilots (4.9 mm engagement, 0.5 mm tip clear, 0.6 mm back wall), straight-up 30-step insertion sweep through the open hub bottom (cap removed, zero hub interference), hub/cap/turntable/shell clearances, 3× countersunk M3x8 cap screws flush at floor with 5.0 mm engagement into 6.5 mm boss pilots, and the 220° harness notch; tilt yoke/cradle (shared -X ear datum, 4× M3x10 + 0.5 mm washer into 8 mm blind pilots, driver access, horn notch/bore, tilt sweep); coupon consistency checks (all CAD, datasheet-nominal, NOT measured on the purchased servo).")
    L.append("- Mass/COM/support-triangle using actual tripod foot centres and tilt-axis cradle COM.\n")
    L.append("## Explicitly NOT verified by these CAD checks\n")
    for item in summary["not_verified"]:
        L.append(f"- {item}")
    L.append("")
    MASS_REPORT.write_text("\n".join(L) + "\n")
    print(f"Wrote {MASS_REPORT.relative_to(ROOT)}", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--skip-checks", action="store_true", help="export only; do not reuse previous check results")
    ap.add_argument("--skip-step", action="store_true")
    ap.add_argument("--skip-stl", action="store_true")
    args = ap.parse_args()
    if args.skip_checks or args.skip_step or args.skip_stl:
        print("PARTIAL RUN: no new verification report. Previous reports are historical only.", flush=True)
    t0 = time.time()
    STL_DIR.mkdir(parents=True, exist_ok=True)
    STEP_PARTS_DIR.mkdir(parents=True, exist_ok=True)
    for name in STALE_STL:
        (STL_DIR / f"{name}.stl").unlink(missing_ok=True)
    for name in STALE_STEP_PARTS:
        (STEP_PARTS_DIR / f"{name}.step").unlink(missing_ok=True)
    for name in STALE_STEP_FILES:
        (STEP_DIR / name).unlink(missing_ok=True)
    if args.skip_stl:
        stl_report = {}
    else:
        print("Exporting printable STLs...", flush=True)
        stl_report = export_stl(A.all_printable_parts())
    if args.skip_step:
        step_report = {}
    else:
        print("Exporting STEP assemblies...", flush=True)
        step_report = export_step_all()
    if args.skip_checks:
        return
    print("Running CAD checks (source/CAD only; several minutes)...", flush=True)
    res = checks.run_all(include_static=True)
    res["stl"] = stl_report
    res["step"] = step_report
    summary = summarize(res, stl_report, step_report, skip_stl=args.skip_stl, skip_step=args.skip_step)
    res["summary"] = summary
    if not (args.skip_step or args.skip_stl):
        VERIFICATION.write_text(json.dumps(res, indent=2, default=str) + "\n")
        print(f"Wrote {VERIFICATION.relative_to(ROOT)}", flush=True)
        write_mass_report(res, summary)
    print(f"STATUS {summary['status']} failures={len(summary['failures'])} runtime={round(time.time()-t0,1)}s")
    if summary["failures"]:
        for f in summary["failures"][:30]:
            print(" -", f)
        raise SystemExit(1)


if __name__ == "__main__":
    main()
