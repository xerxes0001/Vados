# OVIS-1 problem statement — stationary tripod rebuild

## 1. Brief

Rebuild the OVIS-1 sentry robot CAD and documentation so the **backside
silhouette matches the supplied reference photo**, while making the launcher
interface a compact stationary tripod with lateral rail-slide side modules.

### Reference interpretation

The reference is the **backside** of a low white egg-bodied robot:
- low white ovoid body, smooth rear silhouette;
- three black legs under the body;
- three **white elongated shield-like leg petals**, one over each leg;
- from the rear, one petal is centred at **270°** (straight back), the others
  at 30° and 150°;
- no tall base drum, exposed mobile-base mechanism or large side hinge wings
  are visible.

Functional details not visible in the photo are engineering additions, not
reference claims.

## 2. Required changes

1. **Remove the old mobile base completely:** no base drum, plug/seat, hip
   servos, belly disc, drive links, test rig, mobile-base exports, docs, BOM
   rows or gallery images. Keep only a low stationary stand/tripod.
2. **Three white shield petals + three black legs:** legs at 30°/150°/270° on
   an r65 mm foot-centre circle; white lofted petals at the same angles, world
   Z1–87, single printable body qty 3; **rear petal centred at 270°**.
3. **Replace hinged wings with lateral rail slides:** fixed-cradle T-rails
   carry each curved white shield and its 6 mm BB barrel pod **fully outboard**
   52 mm per side; no hinge or wing linkage. Closed overall width 164.87 mm →
   open 268.87 mm; open T-rail overlap ≥10 mm (measured CAD 11 mm).
4. **Preserve functional launcher architecture where compatible:** two side
   pods, four 5 V brushed motors/four Ø26×9 mm flywheels, vertical 6 mm BB
   channels/magazines, per-pod feed, pan ±80° and tilt −10°/+20°, twin eye
   slits, camera/LED. Remove the old ch9 carriage deploy; PCA9685 ch9 is
   **reserved/unused**.
5. **Preserve launch/feed timing unless redesign forces change:** 350 ms
   spin-up → 250 ms feed pulse (1500/1050 µs, two feed SG90s parallel on ch2)
   → 150 ms coast/retract.
6. **Update docs/BOM/gallery/report:** current stationary design, counts,
   masses, gates, safety scope, wiring/power plan and renders; no stale old
   base/wing/deploy feature documentation or images.
7. **Keep everything uncommitted:** do not commit, push or merge.

## 3. Constraints and safety scope

- **Projectiles: 6 mm plastic airsoft BBs only.** No metal/steel/glass BBs, no
  other projectiles.
- **ANSI Z87.1/EN166 eye protection, a controlled backstop and fixed wheel
  guards/enclosures** are mandatory; never aim at people, eyes or pets.
- **No velocity or Joule claims** may be made from CAD/source/planning.
- **Provisional MG996R interfaces:** do not final-print `base_deck` or
  `pan_mount_left/right` until the real MG996R is measured and CAD re-run;
  print `pan_mount_test_coupon` first.
- **S20 hardware contents, lengths, stock and prices are UNVERIFIED.**
- **Rotary gel feeder (`586944f`) is excluded.** Leave unrelated
  portal/stepper/tilt/gel work and pre-existing uncommitted gel firmware edits
  untouched.
- **Legacy firmware/software gate:** pre-existing uncommitted firmware/software
  still contain old wing/deploy/mobility semantics; do not power until
  reconciled to ch0 pan, ch1 tilt, ch2 parallel feed, ch3/ch4 slide and ch9
  reserved/unused.
- No physical print, fit-up, calibration, powered motion, feed or firing test
  is possible/claimed in this host-only revision; state that honestly.

## 4. Target deliverables

- Parametric CAD source, exported current STLs/STEP, `cad/verification.json`
  with truthful CAD/source status and explicit non-verification list.
- Updated README, BOM, design/reference/assembly/safety/wiring/calibration/
  printing/budget/gallery/open-issues/protocol/demo/judging docs.
- Updated CAD gallery including a backside closed reference render and open
  lateral-slide renders.
- Host Python tests passing after obsolete walking test removal; no claimed
  firmware compilation/flashing.
- Final honest report of completed changes, image path, gates, legacy mismatch,
  uncommitted status and lack of physical tests.
