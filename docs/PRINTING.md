# OVIS-1 printing guide — stationary tripod (planning)

> **No STL has been physically printed or fit-tested.** Masses are planning
> estimates (not slicer results); verify dimensions, layer strength and fit
> yourself. Projectiles are **6 mm plastic airsoft BBs only**; ANSI Z87.1/EN166
> eye protection, a controlled backstop and fixed wheel guards/enclosures are
> mandatory; never aim at people, eyes or pets; no metal/steel/glass BBs or
> other projectiles; no velocity/Joule claims.

## 0. Pre-print gates

1. **Print `fit_coupon` first** to check printer tolerance and M3/pin fits.
2. **Do NOT final-print `base_deck`, `pan_mount_left` or `pan_mount_right`**
   yet. Their MG996R ear geometry is **`PROVISIONAL TYPICAL_UNMEASURED`**.
   Measure the purchased MG996R (case, ear span/thickness, hole spacing/size,
   shaft position), update `cad/params.py`, re-run CAD, and print
   `pan_mount_test_coupon` before committing filament to the final parts.
3. **S20 assorted hardware contents, lengths, stock and prices are
   UNVERIFIED.** Check screws, washers, pins and retainers against the coupon
   and CAD holes.
4. Print the **26 STL bodies** listed below from `cad/exports/stl/`; 23 are
   installed bodies (28 installed prints) and 3 are print-only coupons/optional
   pads. All fit a 220×220×250 mm bed as exported. STL exports are normalized
   to bed XY centre, min Z=0. The left-hand mirrored bodies are separate STLs
   with qty 1 — do not double-print the right-hand STL for those.

## 1. Printable bodies, materials and quantities

| STL | Material | Qty | Est. mass (g) / part | Notes |
|---|---|---:|---:|---|
| `shell_left` | White PLA+ | 1 | 12.7 | Ovoid shell half, world Z70–240, includes eye slit/side bay features |
| `shell_right` | White PLA+ | 1 | 13.2 | Mirror shell half; X=0 seam, no front apron |
| `shield_right` | White PLA+ | 1 | 10.5 | Right curved lateral shield |
| `shield_left` | White PLA+ | 1 | 10.5 | Left curved lateral shield (mirrored body, qty 1) |
| `turntable` | PETG | 1 | 25.5 | Pan bearing/stack structure |
| `tilt_yoke` | PETG | 1 | 23.6 | Tilt MG996R + 608ZZ support |
| `cradle` | PETG | 1 | 31.0 | Fixed-cradle T-rails, slide shelves, camera/tilt supports |
| `camera_mount` | PLA+ | 1 | 2.3 | Camera/LED bar and brackets; fence feed-crank clearance |
| `base_tray` | PETG | 1 | 22.7 | Low r61 × 3.5 mm floor tray with three foot notches; no drum |
| `base_deck` | PETG | 1 | 16.6 | Ø108 × 4 mm low deck — **PROVISIONAL MG996R interface** |
| `pan_mount_left` | PETG | 1 | 2.6 | **PROVISIONAL MG996R ear mount — do not final-print yet** |
| `pan_mount_right` | PETG | 1 | 2.6 | **PROVISIONAL MG996R ear mount — do not final-print yet** |
| `pan_mount_test_coupon` | PETG | print first | — | Small fit coupon for real MG996R ears/slots; not installed |
| `leg_stationary` | Black PETG | 3 | 6.0 | Tripod legs at 30°/150°/270°, r65 mm foot centres |
| `petal` | White PLA+ | 3 | 6.4 | Leg shield petals at 30°/150°/270°; **rear petal centred 270°** |
| `foot_pad_stationary_optional` | TPU | optional 3 | — | Optional 2 mm foot pads; excluded from installed mass |
| `pod_module_right` | PETG | 1 | 21.4 | Right pod body including vertical BB channel/flywheel bay |
| `pod_module_left` | PETG | 1 | 21.4 | Left pod body (mirrored body, qty 1) |
| `pod_guard_cover` | PETG | 2 | 3.2 | Removable wheel guard cover planning part; not proven containment |
| `pod_feed_pusher_right` | PETG | 1 | 1.4 | Right per-pod pusher + sliding gate |
| `pod_feed_pusher_left` | PETG | 1 | 1.4 | Left per-pod pusher + sliding gate (mirrored body, qty 1) |
| `pod_feed_crank_right` | PETG | 1 | 0.2 | Right 12 mm radius feed crank |
| `pod_feed_crank_left` | PETG | 1 | 0.2 | Left 12 mm radius feed crank (mirrored body, qty 1) |
| `slide_crank_right` | PETG | 1 | 0.5 | Right 26 mm Scotch-yoke crank |
| `slide_crank_left` | PETG | 1 | 0.5 | Left 26 mm Scotch-yoke crank (mirrored body, qty 1) |
| `fit_coupon` | PETG | print first | — | Tolerance/fastener coupon; not installed |

Planning factors used for masses: shell/display 0.32, structural 0.48, TPU pads
0.90. Current installed CAD mass estimate **264.4 g** (PLA+ 68.5 g, PETG 196.0 g);
print-only coupons/optional pads are excluded. Nozzle/support/waste/purge are
not included. These are planning estimates, not slicer or scale results. Print
all structural parts in the specified material or verify substitutes; print
temperature/cooling/tolerance are printer-specific.

## 2. Orientation, supports and finish notes

- Print `fit_coupon` and `pan_mount_test_coupon` first, then inspect layer
  adhesion, bridge/slot quality and screw/pin fit. Use 0.2 mm layers, sufficient
  walls (≥3 perimeters for structure), and dry filament.
- **Shell halves:** print with the X=0 seam face on the bed where practical to
  keep the outer white ovoid clean; verify eye slits and side pod bays are
  open/clear. No front apron belongs on this revision. Five internal seam lug
  pairs and M3 pilots/clearances are modeled; clean the pilot holes and check
  M3×10 seam-screw fit/head clearance before final assembly.
- **Shields:** print `shield_left` and `shield_right` once each (distinct YZ-mirrored bodies); curved white PLA+ panels are 2.5 mm thick; orient for clean outer
  curvature and layer strength. Check fit against shell bays/petals through the
  slide range; do not force or warp them.
- **Petals:** white PLA+ lofted annular-sector shells (3 pcs) with two inboard
  bosses and vertical M3 clearance holes. Print one, verify orientation/angle,
  boss/leg-bracket alignment and hole fit, then print three. Confirm rear petal
  centre at 270°.
- **Legs:** black PETG; check foot contact/flatness on all three and foot pads.
- **Tilt yoke/cradle/turntable/base_tray/base_deck:** PETG structural parts;
  check bearing/servo bores, T-rail profile and slot surfaces. Deburr T-rails;
  do not over-tighten fasteners into plastic.
- **Pods/guards/pushers/cranks:** PETG; clean BB channels, wheel bays, crank
  slots and top pusher slot. Verify cranks/slot plate/shoe fit and pin retention
  before any powered motion. Guards are planning parts only; validate physical
  containment before any spin-up.
- **No old mobile-base parts exist** in the export tree: no drum, plug, hip
  discs, guide bushings, drive links or test rig. Do not print deleted/stale
  STLs; regenerate exports from `cad/build.py --skip-checks` if needed.

## 3. Post-print inspection before assembly

- Weigh every printed part and record actual vs estimated mass; re-evaluate COM
  in `docs/MASS_REPORT.md` calculations if significantly different.
- Check all 26 STL bodies/exports are from the current source (`cad/build.py`
  export run) and inspect watertightness if your slicer reports issues.
- Dry-fit: shell halves + petals + legs + tray; pan mounts only after measured
  MG996R; pods/shields/cranks on T-rails through 0–52 mm; feed pushers/cranks
  through 0–24 mm; camera mount bar clearance above feed cranks.
- Fit and retention of steel ballast plate (~200.6 g) and captive 35.2 g tilt
  trim ballast are safety-critical; verify captive pockets do not allow either
  to fall out when tilted/panning.
- **No physical print/fit/strength test has been run.** See
  `docs/OPEN_ISSUES.md` and `docs/ASSEMBLY.md`.
