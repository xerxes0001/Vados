# OVIS-1 judging notes — stationary 6 mm BB sentry revision

> **Status:** CAD/source planning revision, **uncommitted**, with no physical
> print, fit, wiring, power, motion or firing test. Projectiles are **6 mm
> plastic airsoft BBs only**; ANSI Z87.1/EN166 eye protection, a controlled
> backstop and fixed wheel guards/enclosures are mandatory; never aim at
> people, eyes or pets; no metal/steel/glass BBs or other projectiles; **no
> velocity or Joule claims**.

## 1. How this revision meets the rebuild goal

| Goal / criterion | Current evidence | Honest status |
|---|---|---|
| Match backside reference silhouette | `docs/gallery/reference_rear.png`, `docs/REFERENCE.md`; closed height 240 mm, low white egg body on three black legs, three white shield petals, **rear petal centred 270°** | CAD render only; no physical photo |
| Remove old mobile base/drum completely | No drum, plug, hip/disc parts, walking exports, docs or gallery images remain; BOM has 26 stationary S rows only; assembly refs have 6 servos (2 MG996R + 4 SG90), 4 motors/flywheels | CAD/BOM/docs source; legacy firmware/software code remains and is explicitly gated |
| Three white shield-like leg petals on three black legs | `petal` qty 3 and `leg_stationary` qty 3 at 30°/150°/270°; petal world Z1–87; low ballast tray | CAD/STL only; fit/strength unprinted |
| Replace hinged wings with lateral rail slides carrying shield + pod fully outboard | Fixed cradle T-rails X18–66 mm; 52 mm per-side travel; closed width 164.87 mm → open 268.87 mm; rail overlap 11 mm open; SG90 ch3/ch4 Scotch yokes; no hinge linkage | CAD slide checks 0 failures at 0/13/26/39/52 mm; no powered motion |
| Compact stationary stand / stable tripod | Low tray r61 × 3.5 mm, compact deck Ø108 × 4 mm, 200.6 g base ballast, 35.2 g captive tilt trim; CAD COM margin 32.06 mm | Estimates, not measured |
| Twin 6 mm BB pods/feed | Separate pods X±34 mm closed / X±86 mm open; four motors/four Ø26×9 mm flywheels; dry gap 5.6 mm (0.4 mm planned compression); per-pod feed SG90s parallel on ch2, 24 mm stroke | CAD planning checks only; feed/launch/velocity UNRUN |
| Source/CAD verification | `cad/verification.json`: **`PASS_CAD_SOURCE_VERIFIED`, 0 failures**; 23 valid single-solid watertight STLs/STEP parts + assembly STEPs; static/tilt/pan/slide/feed/shield-bay/attachment/twin-channel checks pass; all 17 targets true | Full single-command `cad/build.py` run after last geometry edit (707.7 s) |
| Safety scope and hardware interlocks | `docs/SAFETY.md`, `docs/WIRING.md`, `hardware/wiring/wiring_table.csv` (72 nets): 2-pole E-stop cuts both +5 V rails, ARM relay gates only feed SG90 +5 V and motor VM, physical FIRE only, fuses, sense dividers, guards mandatory | Wiring/interlocks unbuilt and unmeasured |
| Budget honesty | `BOM.csv` 26 rows, internal caps total ₹8,130 (+₹200 reserve = ₹8,330) vs ₹8,000 target → **over target by ₹330 with reserve**; all prices `UNVERIFIED_PRICE`, no invented links | Planning caps, not quotes |
| Documentation and media | Updated README, design/reference/assembly/safety/wiring/calibration/printing/budget/gallery/open-issues/protocol/demo/judging docs; CAD gallery renders | Remaining legacy host showcase/model mismatch documented, not hidden |

## 2. Verification highlights to show judges

- `cad/verification.json` summary: `PASS_CAD_SOURCE_VERIFIED`, 0 failures;
  23 unique printable bodies valid single solids and fit 220×220×250 mm bed;
  23 watertight/consistent-winding STL exports and 23 per-part STEP + 3
  assembly STEP outputs in `cad/exports/`; 17/17 verification targets true.
- Static clearances: closed 136 part-part + 94 ref-part pairs; open 92 + 54;
  ref-ref 0 failures. Tilt −10°/+20° and pan ±80° closed/open pose groups:
  0 failures. Slide offsets 0/13/26/39/52 mm: moving group and actual posed
  slide cranks 0 failures, pin-in-slot true, rail overlap open 11 mm. Feed
  stroke 0/12/24 mm: 0 failures. Shield bays closed cover/open clear; twin BB
  channels clear; attachment-feature probes and provisional pan-mount checks
  0 failures.
- Mass/COM estimates: printed **265.1 g** (PLA+ 68.0 g, PETG 197.1 g),
  hardware refs 569.8 g, total **834.91 g**, COM `[0.39, 0.44, 84.02]` mm,
  support margin **32.06 mm**; tilt cradle group 299.13 g, COM 10.12 mm from
  tilt axis (≤15 mm target), trim ballast 35.2 g. All CAD estimates.
- Geometry: 240 mm height; shell finished 131.79 × 129.72 × 170 mm (world
  Z70–240); shields world Z88–214; closed/open widths 164.87/268.87 mm; tripod
  foot centres r65 mm; rear petal at 270°.
- Host Python tests are software-model checks only; no MCU firmware has been
  compiled or flashed. See `software/README.md` for the latest command/result.

## 3. Gates and limitations we disclose up front

1. **Provisional MG996R interfaces:** `base_deck`, `pan_mount_left/right` are
   `PROVISIONAL TYPICAL_UNMEASURED`; do not final-print until real MG996R is
   measured and CAD re-run; test with `pan_mount_test_coupon`.
2. **S20 assorted hardware UNVERIFIED:** contents, lengths, stock and prices.
3. **Firmware/software legacy mismatch (do not power):** existing pre-existing
   uncommitted firmware/software still contain old wing-hinge/deploy and
   hip/disc/mobility states. PCA9685 ch9 deploy is **reserved/unused** in this
   stationary CAD; intended mapping is ch0 pan, ch1 tilt, ch2 parallel feed,
   ch3/ch4 slide. Reconcile channel map/interlocks and remove old logic while
   preserving unrelated gel/portal work; firmware not compiled/flashed.
4. **No physical tests:** no print/fit/strength, servo measurement/endpoints,
   E-stop/relay/fuse hardware cuts, powered motion, wheel spin, feed, guards
   containment, camera FOV, harness routing, velocity/Joule measurement or
   firing. Safety scope is **6 mm plastic BBs only**, mandatory ANSI
   Z87.1/EN166 eye protection, controlled backstop and fixed wheel guards/
   enclosures; never aim at people/eyes/pets; no metal/steel/glass BBs or other
   projectiles; no velocity/Joule claims.
5. **Exclusions untouched:** rotary gel feeder (`586944f`) excluded; unrelated
   portal/stepper/tilt/gel work and pre-existing uncommitted gel firmware
   edits remain untouched. No commit/push/merge was performed.
6. **Simulation artifacts:** `docs/SIMULATION.md` is rewritten to state the
   legacy mismatch; `docs/simulation_report.json` is old host showcase output
   and must not be represented as current stationary-CAD/hardware evidence.
7. **Budget:** remaining stationary plan already exceeds ₹8,000 in internal
   caps by ₹330 including reserve; prices are unverified.

## 4. Suggested judge walkthrough

1. Reference comparison: `docs/reference/reference_photo.jpg` vs
   `docs/gallery/reference_rear.png` (rear petal 270°, low tripod, no drum).
2. Open slide proof: `docs/gallery/hero.png`, `open_front.png`, `top.png`,
   `twin_pods.png`; point to 52 mm travel and 268.87 mm open width.
3. CAD evidence: `cad/verification.json` / `docs/MASS_REPORT.md`.
4. Safety/wiring architecture: `docs/SAFETY.md`, `docs/WIRING.md`,
   `hardware/wiring/wiring_table.csv`.
5. State gates and non-claims before Q&A; do not power legacy firmware or
   present CAD/host simulations as physical tests.
