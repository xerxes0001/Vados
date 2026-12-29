# OVIS-1 CAD pipeline

> **Historical hidden-hub source.** See the [release review](../docs/RELEASE_STATUS.md).
> The saved report describes a past run. Generated files are no longer tracked.

CadQuery 2.8.0 parametric model of the **stationary tripod OVIS-1** with a
hidden fixed tripod hub + flush bottom cap (retained powered MG996R waist pan
inside), twin 6 mm BB barrel pods carried on lateral T-rail slides and three
white shield-like leg petals.

> **Verification scope:** CAD/source checks only. `cad/verification.json`
> records **`PASS_CAD_SOURCE_VERIFIED`, 0 failures** from a full single-command
> `cad/build.py` run after the last geometry edit (see the status line and
> runtime in `docs/MASS_REPORT.md` and `cad/verification.json`).
> **No STL has been physically printed, fitted, wired, powered or fired;
> masses are planning estimates, not slicer or scale results.**
>
> **Safety/gates:** projectiles are **6 mm plastic airsoft BBs only**; ANSI
> Z87.1/EN166 eye protection, controlled backstop and wheel guards/enclosures
> are mandatory; never aim at people, eyes or pets; no metal/steel/glass BBs or
> other projectiles; **no velocity/Joule claims**. MG996R geometry in
> `tripod_hub`, `hub_bottom_cap`, `tilt_yoke`, `cradle`, `pan_mount_test_coupon`
> and other horn/ear-fit features is the TowerPro **official-datasheet nominal
> envelope**, not a measurement of the purchased clone: case
> 40.9 × 20.0 × 37.0 mm, spline 5.7 mm, shaft offset 10.45 mm, ear span
> 54 × 20 mm, ear thickness 2.6 mm, ear underside 26.8 mm, modelled
> **4 × Ø4.0 mm holes at 50 mm along × 10 mm across** as open keyhole/U-slot
> channels. Clone drawings vary (body 40.0–40.9, case 36.6–39, ear underside
> 26.6–28, overall 42.7–47.6 with horn; official middle view simplified and
> `kernelcad_mg995.step` is only a plain case box). Caliper-measure the real
> servo, update `params.py`, re-run CAD and print/fit `pan_mount_test_coupon` +
> `fit_coupon` before final-printing any MG996R-interface part. S20 hardware is
> unverified. Firmware/software are legacy/unreconciled; PCA9685 **ch9 deploy
> is reserved/unused**.

## Files

| File | Purpose |
|---|---|
| `params.py` | Current stationary/twin-pod parameters (body-frame Z shift −60, floor Z0, 240 mm height, tripod r65 at 30°/150°/270°, shell loft, side bay/shield offsets, 52 mm slide travel/yoke, pod/wheel/BB geometry, feed crank/stroke, pan/tilt limits and MG996R nominal constants, **hidden hub/cap/clamp-bar/leg-pad/turntable/shell-lug/tilt-yoke-base/overhead-electronics constants**, trim ballast, print factors; legacy walking/deploy parameters removed; portal compatibility constants retained) |
| `parts_stationary.py` | Parametric BReps: shell halves with five seam lug pairs + four bottom turntable lugs, curved side shields with blind-pilot mounting bosses, 3-angle legs with petal brackets / petals with bosses, **fixed `tripod_hub`** (cavity Ø79, top bearing ring, 3 radial leg pads with blind pilots, overhead pan clamp bars + rib + r12.5 horn notch + 4 ear pilots, 3 cap-screw bosses, 220° harness notch, vertical wall-electronics clearance), **screw-on `hub_bottom_cap`** (3 countersunk screw holes + 220° notch), low-profile **`turntable`** (elliptical plate, boss, horn pocket, raised platform with 4 yoke pilots + 4 shell-lug lobes), **`tilt_yoke`** (raised base on platform, −X ear clamps/pilots, 608ZZ boss), **`cradle`** (T-rails/slide shelves/pivots/horn notch/camera arms, chamfered rear beam), `camera_mount`, pods (shield arms + cover pilots)/guards/feed pushers/cranks/slide cranks, `pan_mount_test_coupon`, `fit_coupon`, optional TPU foot pads |
| `refs.py` | Reference/hardware envelopes: 2 MG996R (datasheet-nominal case/spline/ear flange with 4 × Ø4 open U-slot pattern + nominal Ø24 × 3.5 horn disc), 4 SG90, 4 brushed motors, 4 Ø26×9 flywheels, 608ZZ/shaft, camera/LED, **five wall-mounted hub electronics envelopes** (PCA9685, ESP32-S3 CAM, dual motor driver, buck 5V/3V3, 74AHCT125), 35.2 g trim ballast; **no base ballast, tray, deck or pan mounts** |
| `assembly.py` | Material/color maps, unique printable part map (`all_printable_parts()`, **24 unique bodies**), pan/tilt pose placement, world assembly STEP object (**26 placed installed parts from 21 installed bodies**; 3 print-only/optional bodies unplaced) |
| `checks.py` | Part validity/single-solid/bed fit (24 bodies), static closed/open clearances, tilt −10°/+20° and pan ±80° poses, lateral slide offsets 0/13/26/39/52 mm + pin-in-slot/rail overlap, feed stroke 0/12/24 mm, shield bay coverage/clearance, attachment-feature probes, twin BB channel/flywheel gap, **`pan_mount_check`** (clamp-bar seats, 4 ear pilots/back walls/ring material, below clearance, 30-step straight-up insertion sweep, cap csk holes/slices/pilot probes, no protrusion, harness notch, hub-cavity ear-tip check), **`hub_check`** (static hub/cap/turntable/shell/yoke overlap pairs + contact heights, wall electronics vs hub/cap/pan/turntable/shell and board-board, leg-root pilots/bores/ring material, shell-lug and yoke-base turntable screws, petal hiding gap), tilt mount (shared −X datum, pilots, driver access, horn notch/bore, sweep), coupon consistency, mass/COM/support/cradle balance |
| `build.py` | Delete stale exports, export normalized STLs, per-part STEP and assembly STEPs; run checks/summarize; write `verification.json` and `docs/MASS_REPORT.md` |
| `gallery.py` | CPU software renderer for `docs/gallery/*.png` using actual BRep/STL geometry (`--only` optional) |
| `mechanism_sim.py` | 33-frame CPU-rendered mechanism animation: slide closed → +52 mm/side open → ±80° waist pan → close; writes `docs/gallery/mechanism_simulation.gif/.webp/.html` (caches meshes in a temp work dir) |
| `util.py` | Small geometry helpers |
| `verification.json` | Machine-readable final targeted CAD results, geometry, masses, clears, artifacts and explicit non-verified gates |
| `exports/` | Generated current artifact tree (`stl/`, `step/`, `step/parts/`); obsolete base/tray/deck/pan-mount and mobile-base exports are deleted |

## Commands (repo root)

```bash
# Full check + STL/STEP export + reports (~12–15 min on phone host; don't run concurrently with other heavy jobs):
PYTHONPATH=cad python3 cad/build.py

# Faster re-export only after confirming checks already pass:
PYTHONPATH=cad python3 cad/build.py --skip-checks

# Render all/current or one gallery view (~CPU only):
PYTHONPATH=cad:tools python3 cad/gallery.py
PYTHONPATH=cad:tools python3 cad/gallery.py --only reference_rear.png

# 33-frame mechanism animation (GIF/WebP/HTML, ~1–2 min depending on mesh cache):
PYTHONPATH=cad:tools python3 cad/mechanism_sim.py
```

Dependencies on build host: Python 3.12, CadQuery 2.8.0, numpy, scipy, trimesh,
Pillow; matplotlib is used only by `hardware/wiring/generate_schematic.py`.
No physical printer/servo/CAD GUI is required for the host checks.

## Exports

- **STL:** **24 unique printable bodies**, one STL per unique body; quantities
  are in `docs/MASS_REPORT.md` / `docs/PRINTING.md`. **21 installed bodies =
  26 installed prints** (placed assembly has 26 parts from repeated
  legs/petals/guards and distinct left mirrors); **3 print-only/optional
  bodies** (`pan_mount_test_coupon`, `fit_coupon`,
  `foot_pad_stationary_optional`, qty 0 installed). All normalized to bed XY
  centre, min Z=0; checked watertight, winding-consistent, volume-positive and
  fit a **220×220×250 mm** bed.
- **STEP:** 24 per-part STEP files in `exports/step/parts/` plus
  `ovis1_stationary_assembly.step` and `ovis1_open_assembly.step` (the source
  tree also writes/updates `ovis1_assembly.step` as a closed-assembly copy;
  the standalone Vados repository tracks the two named assemblies). Assembly
  STEPs include printed parts + reference envelope solids, not a purchasable
  assembly BOM.
- Flywheels (Ø26×9 mm) are reference envelopes, not in the 24 printed bodies;
  BOM S22 allows verified purchased or printed PETG/TPU wheels.
- **Left mirrors are installed parts:** `shield_left`, `pod_module_left`,
  `pod_feed_pusher_left`, `pod_feed_crank_left`, `slide_crank_left` are
  distinct qty-1 STLs, not optional alternates. `pod_guard_cover` qty 2 prints
  the same STL twice (mirror one for the left); `leg_stationary` qty 3; `petal`
  qty 3; optional foot pads qty 3 if used (excluded from installed mass).
- `tripod_hub`, `hub_bottom_cap`, `tilt_yoke`, `cradle` and other
  MG996R-interface exports are **datasheet-nominal, unmeasured clone** parts
  until the purchased MG996R measurement/coupon gate closes.

## Current CAD key values (see `cad/verification.json` for exact numbers)

- Closed bbox height **240.0 mm**; closed width **164.87 mm**, open width
  **268.87 mm**; lateral travel **52.0 mm/side**.
- Shell finished world Z70–240, nominal 150 × 140 × 170 mm, body Z shift −60.
- Petal bbox `[-78.35, 78.35, -83.0, 65.18, 1.0, 87.0]` mm; leg bbox
  `[-65.76, 65.76, -74.0, 41.23, 0.0, 56.0]` mm; angles 30°/150°/270° with
  **rear petal centred at 270°**; foot-centre radius 65.0 mm.
- Shield world Z88–214; fixed T-rail X18–66, shoe local X3–58; rail overlap
  closed 42.5 mm / open **11 mm**. Shield-to-pod L-arms with 3.2 mm flanges and
  bosses at body Z175/242.5 (2× M3×8 per shield); petal-to-leg brackets at body
  Z80–85/105–110 (2× M3×8 per petal); four guard-cover pilots per pod
  (4× M3×8); five shell-seam lug pairs (5× M3×10). Slide SG90 axes X±60,
  Y−16.5, body Z212–234.5; yoke radius 26 mm; pod feed SG90 axis Y−4.0, crank
  radius 12 mm, stroke 24 mm; wheel centres body Z189.2/220.8 mm; dry gap
  5.6 mm vs 6 mm BB (0.4 mm planned compression).
- **Hidden hub:** `tripod_hub` Ø86 mm (r43, wall 3.5, cavity Ø79), world
  **Z3–68** (body Z63–128); top ring body Z125.5–128 with r15.6 centre hole;
  three leg pads r39.3–45 (face r45), body Z84–110, with blind M3 pilots from
  r45 to r40.0 (5.0 deep, 0.7 mm back wall); legs bolt on with 3 legs × 2×
  M3×10 through 5.4 mm roots (4.6 mm engagement, 0.4 mm tip clear).
- **Hub cap:** `hub_bottom_cap` r43 × 3 mm, world **Z0–3**; 3× M3×8
  countersunk from below at 30°/150°/300° on r38, Ø6 × 1.65 mm csk (1.35 mm
  cap material under head), 6.5 mm blind bosses with 5.0 mm engagement, 1.5 mm
  tip clear, 2.5 mm back wall (bosses Z63–72); 220° harness notch (r33–43,
  ±4 mm) through hub wall bottom (body Z63–66) and cap rim.
- **Pan stack:** vertical MG996R body Z80.5–117.5 / world Z20.5–57.5, shaft on
  Z axis, case centre Y−10.45; ear slab body Z107.3–109.9 (world 47.3–49.9);
  overhead clamp bars body Z109.9–115.9 (world **49.9–55.9**): front bar X±9,
  Y10.2–19.5 + rib X±3.2 to wall; rear chord bar X±16, Y−43…−31; r12.5 horn
  notch through both bars; 4 blind pilots 5.4 deep (0.6 mm back wall) at
  X±5, Y+14.55/−35.45. **4× M3×8 pan-head + 0.5 mm washer from below** (grip
  3.1, engagement 4.9, tip clear 0.5, back wall 0.6). Straight-up 30-step
  insertion sweep through the open hub bottom (cap off) zero interference.
  Horn top world Z63.5.
- **Turntable:** elliptical plate rx47.8 × ry43.8 body Z128–130 (world 68–70),
  boss r14.5 down to body Z119 through hub ring hole r15.6, horn pocket r12.5,
  platform r40.5 top body Z133.5 with 4 yoke pilots at r32 (45/135/225/315°,
  4.8 deep) and 4 shell-lug lobes (r38–44.7, 15/165/195/345°, 4.8 deep).
- **Shell lugs / yoke base:** shell bottom lugs body Z133.5–136.5 (3.0 thick)
  bolted with **4× M3×6** (3.0 grip, 3.0 engagement, 1.8 tip clear, 0.7 back
  wall); `tilt_yoke` base r39 on the platform with **4× M3×6 pan-head in
  2.0 mm counterbores** (4.0 engagement, 0.8 tip clear, 0.7 back wall), base
  top body Z137.5; cradle rear beam lower-rear corner chamfered 45° × 3 mm
  (CAD tilt sweep 0 overlap at +20°; sub-mm planning margin).
- **Electronics (wall-mounted in hub):** PCA9685 at −8° (25 × 12 mm,
  body Z63.25–125.25), ESP32-S3 CAM at 188° (25 × 8, Z63.25–113.25), dual
  motor driver at 90° (18 × 8, Z78–102), buck 5V/3V3 at 60° (15 × 8, Z104–124),
  74AHCT125 at 120° (15 × 8, Z104–124); 0.25 mm z-clearance to cap top and
  top ring; 0 overlaps with hub/cap/pan/turntable/shell or each other.
- **Hub hiding:** petal inner radius 79.4 at hub bottom / 71.25 at hub top;
  radial gap from pad face r45 is **26.25 mm minimum** (34.4 at bottom).
- MG996R tilt stack and side pod geometry are unchanged from the documented
  stationary revision (see `docs/DESIGN.md` §7).
- Mass/COM (planning factors, **no floor ballast**): printed **276.4 g**
  (PLA+ 68.8 g, PETG 207.6 g), refs 369.2 g, total **645.6 g**, COM
  `[-0.45, 2.4, 111.26]` mm, support margin **30.1 mm** (COM radial 2.45 mm);
  tilt cradle group 294.71 g, COM 10.5 mm from tilt axis, trim ballast 35.2 g.
- Reference counts: 6 servos (2 MG996R + 4 SG90), 4 launcher motors,
  4 flywheels, 1 bearing, 1 shaft, no mobile-base servos/motors and no base
  ballast ref. Old ch9 deploy is **reserved/unused** in stationary CAD.

## Verification note and non-claims

The full single-command `cad/build.py` run (static closed/open; tilt −10°/+20°
closed/open; pan ±80° closed/open; slide 0/13/26/39/52; feed 0/12/24; shield
bays; attachment features; twin BB channels; hidden hub; MG996R pan/tilt/coupon
checks; mass/COM/support/tilt balance) must show 0 failures and all targets
true after the last geometry edit; `cad/verification.json` records the complete
detailed structure and `docs/MASS_REPORT.md` is regenerated with it. CAD passes
do **not** verify physical print/fit, purchased MG996R/clone dimensions,
supplied horn coupling, S20 hardware, electronics retention/cable routing,
servo endpoints/currents, E-stop/ARM/fuse hardware cuts, powered motion, wheel
balance/containment, 6 mm BB feed/launch, camera FOV/harness, firmware/software
reconciliation, or any velocity/Joule number. See `docs/OPEN_ISSUES.md`,
`docs/SAFETY.md`, and `docs/MASS_REPORT.md`.
