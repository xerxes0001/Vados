# OVIS-1 open issues, gates and unverified work

Status snapshot: **CAD/source planning revision, all changes uncommitted.**
`cad/verification.json` reports `PASS_CAD_SOURCE_VERIFIED` with 0 CAD failures,
but physical/electrical/firmware gates below remain **OPEN**.

## P0 — hard gates before printing/powering

| ID | Gate / issue | Required action |
|---|---|---|
| G1 | **`base_deck`, `pan_mount_left/right` use PROVISIONAL TYPICAL_UNMEASURED MG996R ears** | Measure the purchased MG996R case, ear span/width/thickness, hole spacing/diameter and shaft position; update `params.py`; re-run CAD/checks; print `pan_mount_test_coupon`; only then final-print deck/mounts |
| G2 | **S20 assorted hardware UNVERIFIED** | Confirm actual screw/nut/washer/pin lengths, contents, stock and prices; check all fits against `fit_coupon` and CAD holes; no reliance on the ₹210 allowance as a quote |
| G3 | **Firmware/software legacy mismatch (do not power)** | Existing uncommitted firmware/software still contain legacy wing-hinge/deploy, hip/disc/mobility and `walk` semantics. Reconcile to stationary channels: ch0 pan MG996R, ch1 tilt MG996R, ch2 parallel feed SG90s, ch3/ch4 slide SG90s, **ch9 reserved/unused**. Remove/disable old ch9 deploy and mobile-base logic; update host protocol/telemetry/tests while preserving the unrelated gel path/`OVIS_TWIN_BARREL_LAYOUT` switch |
| G4 | **No physical build/test has run** | Print fit coupons and parts; measure masses/COM; bench-check every subsystem with current-limited supplies and wheels/links removed; see `docs/CALIBRATION.md` and `docs/SAFETY.md` |
| G5 | **Safety controls unbuilt/unverified** | Build and meter 2-pole NC E-stop, DPST-NO ARM relay (pole A feed only, pole B motor VM), 5 A/10 A fuses, dividers, bulk caps, relay flyback, PWM pulldown. Verify both rails cut in hardware and logic stays powered |

## P1 — mechanical/geometry checks pending physical fit

- **MG996R pan stack:** compact `base_deck` Ø108 × 4 mm sits at world Z56–60;
  pan servo/ear stack must clear low tray/ballast/legs after real servo
  measurement. Verify pan ±80° with wiring and horn.
- **Tilt yoke/cradle:** CAD tilt poses −10°/+20° passed at closed/open slide
  positions; physically verify clearance of shell service seam, harness,
  cradle buttresses (top world Z220) and camera arms (world Z203.5) with real
  servo horn and trim ballast retained. Check 10.12 mm CAD tilt-group COM
  balance on actual parts (target ≤15 mm).
- **Twin pod wheel gap/guards:** 5.6 mm dry gap / 0.4 mm planned compression
  on 6 mm plastic BBs is CAD planning only. Verify wheel concentricity,
  balance, shaft retention, counter-rotation and guard containment before
  spin-up. Printed `pod_guard_cover` is not yet proven as a wheel guard.
- **Slide T-rails:** 52 mm travel, 40 mm closed/11 mm open overlap, pin-in-slot
  clearances and crank/hub clearance to moving feed SG90 case passed CAD.
  Print rails/shoes/cranks/slot plates and verify smooth manual travel, pin
  retention, no binding, no shield/shell/petal rub through 0–52 mm.
- **Feed mechanism:** 24 mm pusher stroke and crank poses 0/12/24 mm passed CAD
  after vertical-axis rotation fix. Verify printed pusher shoe/channel fit,
  pin retention in top slot, both feed SG90s moving synchronously in parallel,
  and no BB jamming with actual 6 mm plastic BBs.
- **Shell/petals/legs:** print-fit shell halves, three petals at 30°/150°/270°
  (rear petal 270°), legs on r65 mm circle and tray notches. CAD now models
  five seam lug pairs (5× M3×10), two petal bosses + integral leg brackets
  (2× M3×8 per petal), two shield-to-pod L-arms/bosses (2× M3×8 per shield)
  and four guard-cover bosses per pod (4× M3×8 per cover). These are
  hole/pilot/contact geometry only: verify printed hole fit, screw lengths,
  thread retention, head clearance and seam alignment; verify no warping or
  layer weakness of petal/attachment shells.
- **Harness routing:** camera FPC, LED wiring, pan/tilt service loops, slide
  pod harness (must flex 52 mm per side) and feed/slide servo leads are not
  modeled; validate through full pan/tilt/slide motion with no snag or pinch.

## P1 — electrical/power planning

- All currents, motor inrush/stall, servo stall, adapter sizes, fuse/relay/
  E-stop DC ratings, capacitor values and thermal margins are **planning
  assumptions**, not measurements. Measure each motor's four-motor inrush and
  running current at VM, servo currents under load and 5 V rail sag.
- Motor rail/E-stop pole B/fuse is **not separately sensed** (only servo rail
  via GPIO39 and relay-switched feed node via GPIO38). If added sensing is
  required, use spare GPIO14 with a safe divider and open issue update; do not
  assume current sensing exists.
- Verify FNK0085 board pinout/camera DVP map in `firmware/config.h`; verify
  GPIO47 is free and PWM=0 is off; leave microSD slot empty (GPIO38/39).
- Verify relay module is wired for hardware coil break via physical ARM switch
  (no GPIO arm path), flyback diodes fitted, and 100 kΩ GPIO47 pulldown keeps
  motor driver off during boot/reset.
- Verify 74AHCT125 LED level shifter, WS2812 current at ≤25% brightness, and
  separate USB logic supply stays up when both E-stop poles open.

## P1 — software/firmware/telemetry

- Reconcile channel names/pulses: slide SG90 endpoints not calibrated
  (ch3/ch4); feed SG90 planning pulses 1500/1050 µs on ch2; pan/tilt MG996R
  endpoints bench-calibrated. Preserve launch timing **350 ms spin-up → 250 ms
  feed pulse → 150 ms coast/retract** unless bench measurements justify change.
- Decide intended slide/shield safety interlock: launch only when shields/pods
  are fully outboard or verify a safe alternative; document updated interlock
  in firmware/host model/tests. Current legacy interlock still targets old
  ch9 carriage deploy/wings and must not be used.
- Host protocol still exposes legacy `walk` field and deploy/mobility telemetry
  in source. Update protocol/model/logger/dashboard/showcase/tests to stationary
  semantics, or explicitly reject/ignore legacy fields without breaking
  existing unrelated work. Do not assume CAD channel names match legacy code.
- Firmware has never been compiled, flashed or run; host Python tests are only
  software-model checks. Run host tests after edits and record actual output.

## P1 — launcher safety/performance (all UNRUN)

- No spin-up, wheel pinch, 6 mm plastic BB feed, launch, velocity or Joule
  measurement has been made. **No velocity/Joule claims.** Safety scope is
  **6 mm plastic airsoft BBs only**, with ANSI Z87.1/EN166 eye protection, a
  controlled backstop and wheel guards/enclosures; never aim at people, eyes
  or pets; no metal/steel/glass BBs or other projectiles.
- Verify feed pulse 1500/1050 µs actually releases/retracts the printed pushers
  and does not stall SG90s; verify motor rail/off/coast timing with wheels
  guarded; verify both pods feed symmetrically.
- Verify camera FOV through front eye slits, LED ring visibility, exposure and
  focus through the slit aperture; camera/lens envelopes clear shell through
  full tilt.

## Scope boundary

- **Rotary gel feeder (commit `586944f`) is excluded** from this OVIS-1 6 mm
  BB design.
- Unrelated portal/stepper/tilt/gel work and pre-existing uncommitted gel
  firmware edits remain untouched; do not merge or overwrite them.
- No mobile base, base drum, plug, hip servos, belly disc, old walking docs/
  exports/gallery or hinged wing linkage is part of this revision.
- All work remains uncommitted; do not commit, push or merge until gates close.
