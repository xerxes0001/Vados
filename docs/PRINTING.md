# OVIS-1 printing guide — stationary tripod with hidden hub (planning)

> **No STL has been physically printed or fit-tested.** Masses are planning
> estimates (not slicer results); verify dimensions, layer strength and fit
> yourself. Projectiles are **6 mm plastic airsoft BBs only**; ANSI Z87.1/EN166
> eye protection, a controlled backstop and fixed wheel guards/enclosures are
> mandatory; never aim at people, eyes or pets; no metal/steel/glass BBs or
> other projectiles; no velocity/Joule claims.

## 0. Pre-print gates

1. **Print `fit_coupon` first** (90 × 70 × 8 mm) to check printer tolerance,
   the MG996R/SG90 pass-through gauges, the 608ZZ pocket, the 8 mm shaft bore
   and M3/M2 clearance/pilot holes.
2. **Do NOT final-print `tripod_hub`, `hub_bottom_cap`, `tilt_yoke`, `cradle`
   or any other MG996R-interface part yet.** Their MG996R geometry is the
   TowerPro **official-datasheet nominal envelope**, not a measurement of the
   supplied clone: case 40.9 × 20.0 × 37.0 mm, 5.7 mm spline projection, shaft
   axis 10.45 mm from case centre, ear span 54 × 20 mm, ear thickness 2.6 mm,
   ear underside 26.8 mm above the case bottom, and a modelled **4 × Ø4.0 mm
   ear-hole pattern at 50 mm along the length × 10 mm across** (the meshes
   model open keyhole/U-slot channels to the ear tips). Clone drawings vary
   (body 40.0–40.9, case 36.6–39, ear underside 26.6–28, overall 42.7–47.6
   with horn; the official middle view is simplified and `kernelcad_mg995.step`
   is only a plain case box). Caliper-measure the purchased MG996R case, ear
   span/width/thickness, hole spacing/diameter, shaft position and supplied
   horn/spline; update `cad/params.py`, re-run CAD, and print/fit
   `pan_mount_test_coupon` (28 × 62 × 4 mm, four rounded-square ±1 mm slots on
   the 50 × 10 mm ear pattern and a 0.3 mm per-side case opening) before
   committing filament to final parts.
3. **S20 assorted hardware contents, lengths, stock and prices are
   UNVERIFIED.** Check screws, washers, pins and retainers against the coupons
   and CAD holes. Planned MG996R/base hardware in this revision:
   - pan ears: **4× M3×8 pan-head self-tapping + 4× 0.5 mm washers**, entering
     from below into the `tripod_hub` overhead clamp-bar blind pilots (5.4 mm
     deep, 0.6 mm back wall; no nuts, no split mounts);
   - bottom cap: **3× M3×8 countersunk** from below at 30°/150°/300° on r38
     into the hub blind bosses (Ø6 × 1.65 mm countersink, 1.35 mm cap material
     under the flush head; 5.0 mm engagement, 1.5 mm tip clear, 2.5 mm back
     wall);
   - legs: **6× M3×10** (2 per leg) radially through the 5.4 mm leg roots into
     the hub pad blind pilots (4.6 mm engagement, 0.4 mm tip clear, 0.7 mm
     back wall);
   - shell bottom lugs: **4× M3×6 pan-head** into the turntable lobe pilots
     (3.0 mm grip/engagement, 1.8 mm tip clear, 0.7 mm back wall);
   - tilt yoke base: **4× M3×6 pan-head** in 2.0 mm counterbores into the
     turntable platform pilots (4.0 mm engagement, 0.8 mm tip clear, 0.7 mm
     back wall);
   - tilt ears: **4× M3×10 pan-head self-threading + 4× 0.5 mm washers** into
     the yoke's blind Ø2.6 × 8.0 mm pilots (1.2 mm tip clear).
   The old pan 4× M3×12 + 4× nuts + 8× washers and the Lazy Susan bearing
   (S05) are no longer used.
4. Print the **24 unique STL bodies** from `cad/exports/stl/` (also in
   `OVIS-1_STLs/`): **21 installed bodies = 26 installed prints**, plus
   3 print-only/optional bodies. All fit a 220×220×250 mm bed as exported
   (sorted dimensions and masses in `docs/MASS_REPORT.md`). STL exports are
   normalized to bed XY centre, min Z=0. The five left-hand mirrored bodies
   (`shield_left`, `pod_module_left`, `pod_feed_pusher_left`,
   `pod_feed_crank_left`, `slide_crank_left`) are **distinct installed
   parts, qty 1 each** — do not skip them. Print-only/optional bodies are
   `fit_coupon`, `pan_mount_test_coupon` and
   `foot_pad_stationary_optional` (qty 0 installed mass).

## 1. Printable bodies, materials and quantities

Mass column is the **total for the listed qty** (CAD volume × density ×
planning factor), matching `docs/MASS_REPORT.md`.

| STL | Material | Qty | Est. mass (g) for qty | Notes |
|---|---|---:|---:|---|
| `shell_left` | White PLA+ | 1 | 12.9 | Ovoid shell half, world Z70–240, includes eye slit/side bay features |
| `shell_right` | White PLA+ | 1 | 13.4 | Mirror shell half; X=0 seam, no front apron |
| `shield_right` | White PLA+ | 1 | 10.5 | Right curved lateral shield |
| `shield_left` | White PLA+ | 1 | 10.5 | Left curved lateral shield (distinct YZ mirror, installed) |
| `turntable` | PETG | 1 | 21.3 | Low-profile rotating plate (body Z119–133.5): rim world Z68–70, platform top world Z73.5, boss/horn pocket down to world Z59 |
| `tilt_yoke` | PETG | 1 | 26.5 | MG996R tilt pedestal + 608ZZ support; **HOLD final print until servo measured/coupon fitted** |
| `cradle` | PETG | 1 | 29.8 | Tilting cradle with chamfered rear beam, T-rails, slide shelves, pivots, camera supports; **verify horn/ear fit first** |
| `camera_mount` | PLA+ | 1 | 2.3 | Camera/LED bar and brackets; fence feed-crank clearance |
| `tripod_hub` | PETG | 1 | 46.8 | Fixed hidden hub Ø86 mm, world Z3–68: top bearing ring, 3 leg pads, overhead pan clamp bars, cap bosses, 220° notch — **HOLD final print until servo measured/coupon fitted** |
| `hub_bottom_cap` | PETG | 1 | 10.4 | Flush 3 mm floor cap, world Z0–3, 3 countersunk holes + 220° notch — **HOLD final print until servo measured/coupon fitted** |
| `pan_mount_test_coupon` | PETG | test 1 (0 installed) | 0.0 | Print first: 4 × rounded-square slots and case opening on the 50 × 10 mm MG996R ear pattern |
| `leg_stationary` | Black PETG | 3 | 19.5 | Tripod legs at 30°/150°/270°, radial hub pads to r65 mm foot centres |
| `petal` | White PLA+ | 3 | 19.2 | Leg shield petals at 30°/150°/270°, world Z1–87; **rear petal centred 270°**; hides the hub |
| `foot_pad_stationary_optional` | TPU | opt. 3 (0 installed) | 0.0 | Optional 2 mm foot pads; not included in installed mass |
| `pod_module_right` | PETG | 1 | 21.4 | Right pod body: vertical BB channel, sliding magazine gate track, flywheel bay |
| `pod_module_left` | PETG | 1 | 21.4 | Left pod body (pure YZ mirror, installed; no tilt-bearing notch) |
| `pod_guard_cover` | PETG | 2 (one STL) | 6.4 | Removable wheel guard planning part; print twice, mirror one for left; not proven containment |
| `pod_feed_pusher_right` | PETG | 1 | 1.4 | Right pusher + sliding 6.2 mm magazine gate (rest pose) |
| `pod_feed_pusher_left` | PETG | 1 | 1.4 | Left pusher + sliding gate (YZ mirror, installed) |
| `pod_feed_crank_right` | PETG | 1 | 0.2 | 12 mm radius feed crank at rest |
| `pod_feed_crank_left` | PETG | 1 | 0.2 | Left 12 mm feed crank (YZ mirror, installed) |
| `slide_crank_right` | PETG | 1 | 0.5 | 26 mm Scotch-yoke crank for right slide |
| `slide_crank_left` | PETG | 1 | 0.5 | 26 mm Scotch-yoke crank for left slide (YZ mirror, installed) |
| `fit_coupon` | PETG | test 1 (0 installed) | 0.0 | Print first for tolerance/servo/bearing/shaft/M3/M2 fit |

Planning factors used for masses: shell/display 0.32, structural 0.48, TPU pads
0.90. Total estimated installed printed mass **276.4 g**
(PLA+ 68.8 g, PETG 207.6 g); the three print-only/optional bodies are excluded
from installed mass. Nozzle/support/waste/purge are not included. Print all
structural parts in the specified material or verify substitutes; print
temperature/cooling/tolerance are printer-specific.

## 2. Orientation, supports and finish notes

- Print `fit_coupon` and `pan_mount_test_coupon` first, then inspect layer
  adhesion, bridge/slot quality and screw/pin fit. Use 0.2 mm layers, sufficient
  walls (≥3 perimeters for structure), and dry filament.
- **Shell halves:** print with the X=0 seam face on the bed where practical to
  keep the outer white ovoid clean; verify eye slits and side pod bays are
  open/clear. No front apron belongs on this revision. Five internal seam lug
  pairs and M3 pilots/clearances are modeled; four internal bottom lugs at
  15°/165°/195°/345° bolt to the turntable lobes. Clean pilot holes and check
  M3×10 seam-screw fit/head clearance and M3×6 bottom-lug screw heads (they sit
  at r42.7, outside the r39 tilt-yoke base) before final assembly.
- **Shields:** curved white PLA+ panels are 2.5 mm thick; orient for clean outer
  curvature and layer strength. Check fit against shell bays/petals through the
  slide range; do not force or warp them.
- **Petals:** white PLA+ lofted annular-sector shells (3 pcs) with two inboard
  bosses and vertical M3 clearance holes. Print one, verify orientation/angle,
  boss/leg-bracket alignment and hole fit, then print three. Confirm rear petal
  centre at 270°. The petal inner screen (r79.4 at hub bottom, r71.25 at hub
  top) leaves 34.4 / 26.25 mm radial gaps to the r45 leg-pad face; inspect for
  stray blobs on the inner screen that would reveal or rub the hub.
- **Legs:** black PETG; each leg has a 5.4 mm root (r45–50.4) that bolts
  radially to a hub pad with 2× M3×10 (root clearance bores are cut after the
  beam union in CAD). Check foot contact/flatness on all three, radial screw
  head/washer clearance against the petal, and optional 2 mm foot pads.
- **Tripod hub (HOLD):** print upright (cap side down or as sliced) in PETG;
  inspect the three radial pad faces (blind pilots from r45 to r40.0, 5.0 mm
  deep, 0.7 mm back wall), the overhead clamp-bar undersides (world Z49.9) and
  r12.5 horn notch, the top bearing ring (body Z125.5–128, Ø31.2 hole), the
  three cap bosses and the 220° harness notch. Clean the four ear pilots
  (Ø2.6 × 5.4 mm) and test-thread M3×8 only after measuring the purchased
  servo. Deburr the top ring bearing face; lubricant/wear ring is an unverified
  bench item. Do not install heat-set inserts unless you re-check the 0.6 mm
  clamp-bar back wall.
- **Hub bottom cap (HOLD):** 3 mm PETG plate with Ø6 mm × 1.65 mm countersinks
  at 30°/150°/300° on r38; verify the 1.35 mm material under each flush head
  and the 220° notch alignment. Check it sits flat with all three feet before
  powering anything.
- **Turntable / tilt yoke / cradle (yoke/cradle HOLD):** PETG structural parts;
  check bearing/servo bores, tilt ear pilot holes (Ø2.6 × 8.0 mm deep with
  0.7 mm upper back wall), the 4 yoke-base counterbores (Ø6.2 × 2.0 mm at r32),
  the 4 shell-lug pilots (r42.7), driver-access holes, T-rail profile and slot
  surfaces. The cradle rear beam has a 45° × 3 mm lower-rear chamfer to clear
  the raised yoke base (body Z137.5) at +20°. Deburr T-rails; do not
  over-tighten fasteners into plastic. For the tilt ears, both upper and lower
  clamp blocks sit on the same −X datum side; dry-fit the purchased servo with
  the 0.5 mm washers and M3×10 pan-head screws only after measuring its
  ears/holes.
- **Pan stack in hub:** with the cap off, the vertical pan MG996R must drop
  straight up in its final orientation until both ears touch the overhead
  clamp-bar undersides (world Z49.9); CAD 30-step insertion sweep is clear.
  Check the purchased servo ears align with the four blind bar pilots (X±5,
  Y+14.55 / −35.45 mm), the horn/rib clears the r12.5 notch, and the washers
  under the M3×8 heads clear the hub pads and wall boards.
- **Pods/guards/pushers/cranks:** PETG; clean BB channels, wheel bays, crank
  slots and top pusher slot. The magazine tube is open at the top and inside
  the bore below the loading tower; the sliding gate blade (Z206.4–207.5,
  below the upper flywheel minimum Z207.8) has a 6.2 mm hole that aligns at
  rest and blocks the bore after 0.3 mm of push. Deburr the blade/track and
  verify the gate slides freely in the pod cutout before fitting the pusher.
  Verify cranks/slot plate/shoe fit and pin retention before any powered
  motion. Guards are planning parts only; validate physical containment before
  any spin-up.
- **No old mobile-base or visible-base parts exist** in the current export
  set: no drum, plug, hip discs, guide bushings, drive links, test rig,
  `base_tray`, `base_deck`, `pan_mount_left`, `pan_mount_right` or floor
  ballast plate. Do not print deleted or stale STLs from the broader source
  tree; use `OVIS-1_STLs/` or the 24 current files in `cad/exports/stl/`, and
  regenerate exports from `cad/build.py` if needed.

## 3. Post-print inspection before assembly

- Weigh every printed part (multi-qty rows: total of all copies) and record
  actual vs estimated mass; re-evaluate COM in `docs/MASS_REPORT.md`
  calculations if significantly different. There is no floor ballast plate, so
  the stand depends on the tripod stance and trim ballast; CAD ballast-free COM
  is 30.1 mm inside the support triangle (estimate only).
- Check all 24 STL files are from the current source (`cad/build.py` export
  run) and inspect watertightness if your slicer reports issues.
- Dry-fit: shell halves + petals + legs + hub + cap (cap off first for pan
  insertion); hub electronics envelopes and harness through the 220° notch;
  pan clamp bars and tilt yoke/cradle only after measuring the purchased
  MG996R and fitting the coupons; pods/shields/cranks on T-rails through
  0–52 mm; feed pushers/cranks and sliding gate through 0–24 mm; camera mount
  bar clearance above feed cranks.
- Fit and retention of the captive 35.2 g tilt trim ballast is safety-critical;
  verify its cradle pocket does not allow it to fall out when tilted/panning.
  Check the flush hub cap countersunk screws cannot scratch the table or work
  loose, and that no wire is pinched at the 220° notch.
- **No physical print/fit/strength test has been run.** See
  `docs/OPEN_ISSUES.md` and `docs/ASSEMBLY.md`.
