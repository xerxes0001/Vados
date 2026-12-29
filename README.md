# Vados — OVIS-1 stationary twin-pod sentry robot

> **Status: CAD / source planning snapshot — not a finished or build-ready release.**
> Nothing has been physically printed, wired, powered or fired. The firmware and
> host software are **legacy and NOT reconciled** with the current stationary
> CAD/wiring. **Do not power servos or motors from this source.**
>
> **Safety scope:** **6 mm plastic airsoft BBs only** — no metal, steel, glass or
> other projectiles. ANSI Z87.1 / EN166 eye protection, a controlled backstop and
> fixed wheel guards/enclosures are mandatory. Never aim at people, eyes or pets.
> **No velocity or Joule claims are made.**

This repository is a standalone OVIS-1 snapshot. It does not include the
unrelated portal, rotary gel-feeder, stepper, tilt-block or mobile-base work.

![OVIS-1 rear reference view](docs/gallery/reference_rear.png)

## What is included — and what is not finished?

| Layer | Included here | Status / gap |
|---|---|---|
| **CAD + STL/STEP** | `cad/` sources; 26 STL bodies in `cad/exports/stl/` (also `OVIS-1_STLs/` and `OVIS-1_STLs.zip`); 26 part STEPs + closed/open STEP assemblies | 26 STLs exported from the corrected CAD sources and checked watertight, consistent winding and 220×220×250 mm bed-fit. A fresh full `cad/checks.py` run after the last geometry edits is still pending. `base_deck`, `pan_mount_left` and `pan_mount_right` are **provisional** pending a real MG996R measurement. |
| **Docs / BOM / gallery** | `docs/`, `BOM.csv`, `BRIEF.md`, CPU gallery renders | Planning/audit documents. Some summary figures come from the previous full check run; use the STL README and latest source as authority. |
| **Hardware + schematic** | `hardware/wiring/` (72-net CSV, SVG + PDF schematic, wiring notes, generator), `hardware/power/power_budget.md` | **Planning only, unbuilt and unmeasured.** Fuse/relay/E-stop/motor-driver ratings, currents and thermal margins are assumptions to verify. |
| **Firmware** | `firmware/ovis_sentry/` ESP32-S3 PlatformIO source | **Legacy, uncompiled, unflashed and unreconciled.** Still contains old wing/deploy/mobility channels; ch9 deploy is reserved/unused. **Do not power hardware from it.** |
| **Host software** | `software/` Python protocol/model/dashboard/tracking/simulation + audio + tests | Host test suite passes (**82 tests**), but the model still implements legacy wing/deploy/mobility semantics. It is not hardware-verified and not reconciled to the stationary channel map. |
| **Physical validation** | — | **Not started.** No prints, fits, servo/motor currents, flywheel spin, BB feed, launch, velocity or safety-control bench checks. |

## Quick start

- **STLs:** use `OVIS-1_STLs/` or `OVIS-1_STLs.zip` for the flat 26-file set; canonical build outputs live in `cad/exports/stl/`.
- **STEP:** `cad/exports/step/parts/` plus `ovis1_stationary_assembly.step` and `ovis1_open_assembly.step`.
- **Printing notes:** read `OVIS-1_STLs/README.txt`, `docs/PRINTING.md`, `docs/SAFETY.md` and `docs/OPEN_ISSUES.md` first.
- **Host tests (software model only):**

  ```bash
  PYTHONPATH=software python3 -m unittest discover -s software/tests
  ```

- **CAD build/check (host only, slow on phone CPU):**

  ```bash
  PYTHONPATH=cad python3 cad/build.py
  ```

## STL set (26 bodies; 23 installed bodies / 28 installed prints)

**Do not final-print yet:** `base_deck`, `pan_mount_left`, `pan_mount_right` use
`PROVISIONAL TYPICAL_UNMEASURED` MG996R ear geometry. Print
`pan_mount_test_coupon` first, measure the real servo, update `cad/params.py`,
re-run CAD, and verify on the printed coupon.

| Group | STL files | Print quantity |
|---|---|---|
| Shell | `shell_left`, `shell_right` | 1 each |
| Side shields | `shield_left`, `shield_right` | 1 each (left/right are distinct mirrored bodies) |
| Legs / petals | `leg_stationary`, `petal` | 3 each at 30°/150°/270° (rear petal at 270°) |
| Low stand | `base_tray`, `base_deck`, `pan_mount_left`, `pan_mount_right` | 1 each; deck/mounts **provisional** |
| Tilt / cradle | `turntable`, `tilt_yoke`, `cradle`, `camera_mount` | 1 each |
| Pods | `pod_module_left`, `pod_module_right` | 1 each |
| Guards | `pod_guard_cover` | 2 (one right STL, mirror the second) |
| Feed / slide | `pod_feed_pusher_left/right`, `pod_feed_crank_left/right`, `slide_crank_left/right` | 1 each (distinct mirrored bodies) |
| Coupons / optional | `fit_coupon`, `pan_mount_test_coupon`, `foot_pad_stationary_optional` | print-only/optional; excluded from installed mass |

Only **6 mm plastic airsoft BBs**. The twin pods each use a vertical
counter-rotating flywheel pair; dry nip gap is 5.6 mm (0.4 mm planned
compression on a 6 mm BB). Wheel guards are planning geometry and are **not
proven containment** until physically validated.

## Repository layout

| Path | Contents |
|---|---|
| `cad/` | Parametric CadQuery model, checks, build/export driver, gallery renderer |
| `cad/exports/stl/` | 26 current STL bodies |
| `cad/exports/step/` | 26 part STEP files + closed/open assembly STEP |
| `OVIS-1_STLs/` | Flat STL folder + quantity/status README |
| `OVIS-1_STLs.zip` | Zipped flat STL set |
| `docs/` | Design, assembly, printing, wiring, safety, calibration, protocol, budget, issues, mass report, gallery |
| `hardware/wiring/`, `hardware/power/` | Planning net list, generated schematic PDF/SVG, wiring notes, power budget |
| `firmware/ovis_sentry/` | ESP32-S3 source — **legacy, do not power** |
| `software/` | Host Python software, tests and audio cues — **legacy model, host tests only** |
| `BOM.csv`, `BRIEF.md`, `LICENSE` | Planning BOM, design brief, license |

## Required gates before any powered test

1. **MG996R measurement:** measure ear span/width/thickness, hole spacing/size and shaft position; update `cad/params.py`; print `pan_mount_test_coupon`; only then final-print `base_deck` and pan mounts.
2. **Hardware verification:** confirm S20 contents/lengths, current draw/inrush, fuse/relay/E-stop DC ratings, motor-driver ratings, capacitor and thermal margins; check every printed hole/thread fit on coupons.
3. **Firmware/software reconciliation:** map to PCA9685 **ch0 pan MG996R, ch1 tilt MG996R, ch2 parallel feed SG90 pair, ch3/ch4 lateral slide SG90s; ch9 reserved/unused**. Remove/disable legacy deploy, wing and mobile-base logic. Preserve **350 ms spin-up → 250 ms feed pulse (1500/1050 µs) → 150 ms coast/retract** unless bench evidence supports a change.
4. **Physical validation:** print, dry-fit, weigh/balance, verify guards/backstop/eye protection, then bench-check with current-limited supplies and horns/wheels removed. No powered test has been run.

See `docs/OPEN_ISSUES.md`, `docs/WIRING.md`, `firmware/README.md` and
`software/README.md` for the full gate lists.
