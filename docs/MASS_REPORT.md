# OVIS-1 mass, balance and CAD verification report

> **Scope:** generated from `cad/checks.py` / `cad/build.py` using CAD volumes and planning factors. **No printed part, servo, bearing or power measurement has been made on physical hardware.** Print factors are planning assumptions (shell/display 0.32; structural 0.48; TPU pads 0.90), not slicer-generated masses. Weigh every printed part and all purchased hardware before bench tests.

**CAD/source status:** `PASS_CAD_SOURCE_VERIFIED` — `0` CAD check failures.

## Geometry summary

- Stationary closed bbox: `[-82.44, 82.44, -83.0, 65.18, 0.0, 240.0]` mm; height `240.0` mm (low egg body on a compact tripod stand; no mobile base).
- Shell finished bbox (world): `[-65.89, 65.89, -70.44, 59.27, 70.0, 240.0]` mm -> width `131.79` mm, depth `129.72` mm, height `170.0` mm; nominal `[150.0, 140.0, 170.0]` mm. World shell Z `[70.0, 240.0]`, body frame shifted by `-60.0` mm.
- Three black PETG tripod legs + three white PLA+ shield petals at angles `{'front_right': 30.0, 'front_left': 150.0, 'rear': 270.0}`; rear petal centred at `270.0`° (matches the backside reference photo). Foot centres radius `65.0` mm (Ø`130.0` mm). Petal bbox `[-78.35, 78.35, -83.0, 65.18, 1.0, 87.0]` mm; leg bbox `[-67.45, 67.45, -75.0, 41.83, 0.0, 50.0]` mm.
- Hidden hub base: fixed `tripod_hub` Ø86.0 mm, world Z `[3.0, 68.0]` mm (body Z63-128) with removable flush `hub_bottom_cap` world Z `[0.0, 3.0]` mm; cavity Ø79.0 mm. Top bearing ring carries the rotating `turntable` (world Z `[59.0, 73.5]` mm); pan horn top world Z `63.5` mm; overhead pan-ear clamp bars world Z `[49.9, 55.9]` mm. Hub pads sit at least `26.25` mm inside the petal inner screen, so there is no visible floor tray, deck or pan block (powered waist pan retained; verify MG996R nominal mount against purchased clone).
- Side shields: closed width `164.87` mm, open width `268.87` mm (lateral travel `52.0` mm per side); open pod centreline X±`86.0` mm. T-rail X `[18.0, 66.0]` mm, shoe local X `[3.0, 60.5]` mm; rail overlap closed `42.5` mm / open `11.0` mm.
- No floor steel ballast plate, tray or exposed deck: the old ~200 g floor plate and split pan mounts are removed; the fixed hub + cap enclose the vertical pan MG996R and five wall-mounted electronics envelopes. A captive steel trim ballast `35.2` g remains on the tilting cradle rear shelf to trim tilt balance.

## Printed parts (one STL per unique body; qty included in estimated mass)

| STL | Material | Qty | Volume (cm³) | Est. mass (g) | Sorted dims (mm) | Bed 220×220×250 | Watertight (STL) |
|---|---|---:|---:|---:|---|---|---|
| `shell_left` | PLA+ | 1 | 32.44 | 12.9 | [65.69, 129.72, 170.0] | yes | yes |
| `shell_right` | PLA+ | 1 | 33.67 | 13.4 | [65.69, 129.72, 170.0] | yes | yes |
| `shield_right` | PLA+ | 1 | 26.53 | 10.5 | [23.39, 93.0, 126.0] | yes | yes |
| `shield_left` | PLA+ | 1 | 26.53 | 10.5 | [23.39, 93.0, 126.0] | yes | yes |
| `turntable` | PETG | 1 | 34.92 | 21.3 | [14.5, 87.6, 95.6] | yes | yes |
| `tilt_yoke` | PETG | 1 | 43.54 | 26.5 | [78.0, 78.0, 111.0] | yes | yes |
| `cradle` | PETG | 1 | 48.8 | 29.8 | [95.0, 116.0, 152.8] | yes | yes |
| `camera_mount` | PLA+ | 1 | 5.89 | 2.3 | [5.5, 28.5, 68.0] | yes | yes |
| `tripod_hub` | PETG | 1 | 76.69 | 46.8 | [65.0, 87.94, 88.0] | yes | yes |
| `hub_bottom_cap` | PETG | 1 | 17.06 | 10.4 | [3.0, 86.0, 86.0] | yes | yes |
| `pan_mount_test_coupon` | PETG | 0 (print-only/optional; excluded) | 3.09 | 0.0 | [4.0, 28.0, 62.0] | yes | yes |
| `leg_stationary` | PETG | 3 | 10.64 | 19.5 | [20.0, 30.0, 50.0] | yes | yes |
| `petal` | PLA+ | 3 | 16.12 | 19.2 | [20.08, 73.38, 86.0] | yes | yes |
| `foot_pad_stationary_optional` | TPU | 0 (print-only/optional; excluded) | 0.51 | 0.0 | [2.0, 14.0, 20.0] | yes | yes |
| `pod_module_right` | PETG | 1 | 35.11 | 21.4 | [68.59, 86.0, 93.5] | yes | yes |
| `pod_module_left` | PETG | 1 | 35.11 | 21.4 | [68.59, 86.0, 93.5] | yes | yes |
| `pod_guard_cover` | PETG | 2 | 5.26 | 6.4 | [2.5, 46.0, 62.0] | yes | yes |
| `pod_feed_pusher_right` | PETG | 1 | 2.3 | 1.4 | [19.2, 36.0, 69.0] | yes | yes |
| `pod_feed_pusher_left` | PETG | 1 | 2.3 | 1.4 | [19.2, 36.0, 69.0] | yes | yes |
| `pod_feed_crank_right` | PETG | 1 | 0.35 | 0.2 | [7.5, 10.0, 19.0] | yes | yes |
| `pod_feed_crank_left` | PETG | 1 | 0.35 | 0.2 | [7.5, 10.0, 19.0] | yes | yes |
| `slide_crank_right` | PETG | 1 | 0.76 | 0.5 | [8.2, 11.0, 33.6] | yes | yes |
| `slide_crank_left` | PETG | 1 | 0.76 | 0.5 | [8.2, 11.0, 33.6] | yes | yes |
| `fit_coupon` | PETG | 0 (print-only/optional; excluded) | 37.8 | 0.0 | [8.0, 70.0, 90.0] | yes | yes |

Notes: left-hand mirrored bodies (`shield_left`, `pod_module_left`, `pod_feed_pusher_left`, `pod_feed_crank_left`, `slide_crank_left`) are installed qty 1 distinct STLs, not optional alternates. `pod_guard_cover` qty 2 prints the right STL twice (mirror one for the left). Print-only/optional bodies `foot_pad_stationary_optional` (optional 2 mm TPU foot pads, qty 3 if used), `pan_mount_test_coupon` and `fit_coupon` have qty 0 installed and are excluded from installed mass. MG996R geometry is the official datasheet nominal envelope (4 x Ø4 holes at 50 x 10 mm, ear span 54, 2.6 thick, 26.8 underside, 5.7 spline); print/fit `pan_mount_test_coupon` and caliper-measure the purchased servo before final-printing `tripod_hub`, `hub_bottom_cap`, `tilt_yoke` or `cradle`.

## Robot mass and static balance (CAD estimate)

| Configuration | Printed total (g) | Reference/hardware (g) | Total (g) | COM XYZ (mm) | Support-triangle margin (mm) |
|---|---:|---:|---:|---|---:|
| stationary closed | 276.38 | 369.2 | 645.58 | `[-0.45, 2.4, 111.26]` | 30.1 |

- Support triangle vertices (XY, foot centres): `[[56.29, 32.5], [-56.29, 32.5], [-0.0, -65.0]]` mm; inradius `32.5` mm; COM radial offset `2.45` mm; COM inside triangle: `True`.
- Stationary mass includes the fixed hidden hub + bottom cap, 6 servos (2× MG996R pan/tilt + 4× SG90 slide/feed), four 5 V brushed pod-motor envelopes, four flywheel envelopes, bearing/shaft, camera/LED and five wall-mounted electronics envelopes (inside the hub), and captive tilt trim ballast. It excludes external wall adapters, USB charger, relay/fuse/E-stop packaging and any leash/cable external to the robot.
- Material split: PLA+ 68.8 g, PETG 207.6 g.

### Tilt cradle group (both pods+shields, feed/slide servos, motors/flywheels, camera/LED, trim ballast)

- Mass `294.71` g; COM (Y,Z) = `[7.54, 152.3]` mm; tilt axis at `[0.0, 145.0]` mm; distance `10.5` mm (target ≤ 15 mm) -> `within target`; trim ballast `35.2` g.
- Weigh and balance the real assembly before any powered tilt/slide test.

## Twin 6 mm BB pod geometry summary (planning geometry only, not a firing test)

- Projectile scope: Ø`6.0` mm **plastic airsoft BBs only**. Two separate pods at X=`34.0` mm; vertical-stack flywheel pair per pod Ø`26.0` × 9.0 mm, centres body Z=`[189.2, 220.8]` mm (world Z minus 60), dry gap `5.6` mm (0.4 mm planned BB compression). Four 5 V brushed motors outboard; no AEG motor/gearbox.
- Per-pod gravity magazine Y`[2.5, 13.5]`, Z`[208.3, 252.0]`, inner Y`[4.7, 11.3]`; BB guide channel half-X `3.3` mm, Z`[201.7, 208.3]`. Both swept BB channels clear printed parts (excluding the modeled pusher shoes riding in the channel) and non-flywheel refs: `True`.
- Feed: one SG90 per pod (parallel on PCA9685 ch2, 1500/1050 µs planning pulse) drives a modeled pusher + crank radius `12.0` mm, stroke `24.0` mm (staging Y`8.0` to nip). Lateral slide: one SG90 per side on fixed cradle shelf at X±`60.0`, Y`-16.5` mm; 180° Scotch-yoke crank radius `26.0` mm gives `52.0` mm travel per side. RPM, nip force, rotation direction, feed/slide timing and actual 6 mm BB launch remain **UNRUN**; 6 mm plastic BBs only, eye protection/backstop/guards mandatory, no velocity/Joule claims.

## Reference counts

- Stationary servos: `6` = 2× MG996R + 4× SG90 (4 launcher motors, 4 flywheels). Categories: `{'servo': 6, 'bearing': 1, 'shaft': 1, 'electronics': 5, 'camera': 2, 'led': 1, 'launcher_motor': 4, 'flywheel': 4, 'trim_ballast': 1}`.
- Old CH9 deploy: reserved/unused in this stationary CAD revision; firmware still contains legacy ch9 deploy/wing logic and must be reconciled/documented before powering. No mobile-base servos, motors or references exist.

## Checks included in `cad/verification.json`

- BRep validity/single-solid/bed-fit for every printable STL; STL watertightness/winding/volume.
- Static part-part, reference-part and reference-reference clearances for closed and open slide poses.
- Tilt sweep poses -10°/+20° closed/open: tilting group vs fixed shell/yoke/turntable/refs and fixed parts vs tilting refs.
- Pan sweep ±80° closed/open: rotating shell/turntable/yoke/cradle group vs fixed hidden hub/cap/legs/petals/wall electronics.
- Lateral slide poses 0/13/26/39/52 mm: moving pod+shield group vs fixed cradle/shell/refs; slide cranks vs pods/shields/servos; pin-in-slot and rail-overlap math.
- Feed stroke poses 0/12/24 mm: per-pod pushers/cranks vs all parts/refs and each other.
- Twin-barrel planning check: 5.6 mm dry wheel gap vs 6.0 mm plastic BB, nip on tilt-axis height, clearance of both BB swept channels.
- Hidden hub check: hub/cap/turntable/shell/yoke contacts and overlaps; five wall-mounted electronics envelopes vs hub/cap/pan/turntable/shell/each other (0.25 mm z-clearances at PCA9685); radial leg roots (3 legs × 2× M3x10 into 5.0 mm blind pad pilots, 4.6 mm engagement, 0.4 mm tip clear, 0.7 mm back wall); hub hidden inside petal screen (≥26 mm radial gap); shell bottom lugs (4× M3x6 into turntable lobes, 3.0 mm engagement, 0.7 mm back wall) and tilt-yoke base (4× M3x6 pan-head in 2.0 mm counterbores into turntable platform pilots, 4.0 mm engagement, 0.8 mm tip clear, 0.7 mm back wall).
- MG996R pan stack in the hidden hub: 4-hole 50×10 ear pattern, overhead integral clamp bars (no lower lands), 4× M3x8 + 0.5 mm washer from below into 5.4 mm blind pilots (4.9 mm engagement, 0.5 mm tip clear, 0.6 mm back wall), straight-up 30-step insertion sweep through the open hub bottom (cap removed, zero hub interference), hub/cap/turntable/shell clearances, 3× countersunk M3x8 cap screws flush at floor with 5.0 mm engagement into 6.5 mm boss pilots, and the 220° harness notch; tilt yoke/cradle (shared -X ear datum, 4× M3x10 + 0.5 mm washer into 8 mm blind pilots, driver access, horn notch/bore, tilt sweep); coupon consistency checks (all CAD, datasheet-nominal, NOT measured on the purchased servo).
- Mass/COM/support-triangle using actual tripod foot centres and tilt-axis cradle COM.

## Explicitly NOT verified by these CAD checks

- No STL has been printed; dimensional fit, warping and layer strength are unverified
- No servo, brushed motor, flywheel, 6 mm plastic BB, bearing, shaft, magnet, switch, fuse, relay, motor driver, PCA9685 or ESP32 hardware was measured or powered
- MG996R geometry is the TowerPro official-datasheet NOMINAL envelope, not a measurement of the purchased clone: caliper-measure the real servo case/ears/holes/shaft and supplied horn, update params.py and re-run CAD, and print/fit pan_mount_test_coupon and fit_coupon before final-printing tripod_hub, hub_bottom_cap, tilt_yoke, cradle or other MG996R-interface parts
- S20 assorted hardware contents, lengths, stock and prices are UNVERIFIED; no physical fastener fit-up has been done
- Power/current/thermal/sag, E-stop/ARM hardware cut, four-motor driver, flywheel pinch/rotation direction, 6 mm BB feed/deploy timing and any firing test are UNRUN; safety scope is 6 mm plastic airsoft BBs only, with ANSI Z87.1/EN166 eye protection, controlled backstop and wheel guards/enclosures
- Lateral slide and tilt/pan servo horns/endpoints must be bench-calibrated; the supplied MG996R horn bolt pattern/spline coupling is not modelled beyond a nominal 24 x 3.5 mm disc envelope; no powered motion or load test has run
- Firmware/software still contain legacy wing/deploy/mobility state-machine semantics; PCA9685 ch9 deploy is reserved/unused in this stationary CAD revision (ch3/ch4 are intended for the two lateral slide SG90s, ch2 parallel feed) and requires firmware reconciliation before powered testing
- Camera FOV/vignette through the eye slit and cable routing through pan/tilt/slide joints need bench validation
- The rotary gel feeder (commit 586944f) is excluded from this OVIS-1 6 mm BB design; unrelated portal/stepper/tilt/gel work is untouched

