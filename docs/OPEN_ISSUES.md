# OVIS-1 open issues, gates and unverified work

Status snapshot: **CAD/source planning snapshot published in standalone Vados
(public `main`); source working tree remains uncommitted.** `cad/verification.json`
reports `PASS_CAD_SOURCE_VERIFIED` with 0 CAD failures and all 19 targets true
(including `hidden_hub_no_visible_base_deck`, `no_floor_ballast_plate` and
`hidden_hub_checks`), but physical/electrical/firmware gates below remain
**OPEN**. The standalone Vados publication is a planning snapshot, not a
build-ready or safe-to-power release.

## P0 — hard gates before printing/powering

| ID | Gate / issue | Required action |
|---|---|---|
| G1 | **MG996R interfaces are official-datasheet nominal, not measured on the purchased clone** | CAD uses case 40.9 × 20.0 × 37.0 mm, spline 5.7 mm, shaft offset 10.45 mm, ear span 54 × 20 mm, ear thickness 2.6 mm, ear underside 26.8 mm, and modelled **4 × Ø4.0 mm holes at 50 mm along × 10 mm across** (open keyhole/U-slot channels in refs). Clone drawings vary (body 40.0–40.9, case 36.6–39, ear underside 26.6–28, overall 42.7–47.6 with horn; official middle view simplified and `kernelcad_mg995.step` is only a plain case box). Caliper-measure the purchased MG996R case/ears/holes/shaft and supplied horn/spline; update `params.py`; re-run CAD/checks; print/fit `pan_mount_test_coupon` and `fit_coupon`; only then final-print `tripod_hub`, `hub_bottom_cap`, `tilt_yoke`, `cradle` or any other horn/ear-fit part |
| G2 | **S20 assorted hardware UNVERIFIED** | Confirm actual screw/nut/washer/pin lengths, contents, stock and prices; check all fits against `fit_coupon` and CAD holes; no reliance on the ₹210 allowance as a quote. Planned MG996R/base hardware: 4× M3×8 pan-head self-tapping + 4× 0.5 mm washers (pan ears from below into hub clamp-bar 5.4 mm blind pilots); 3× M3×8 countersunk (bottom cap into hub bosses, flush at floor); 3 legs × 2× M3×10 (leg roots into hub pad pilots); 4× M3×6 pan-head (shell bottom lugs into turntable lobes); 4× M3×6 pan-head (yoke base in 2.0 mm counterbores into turntable platform pilots); 4× M3×10 pan-head + 4× 0.5 mm washers (tilt ears into 8.0 mm blind pilots). The old pan 4× M3×12 + 4× nuts + 8× washers are no longer used |
| G3 | **Firmware/software legacy mismatch (do not power)** | Included legacy firmware/software still contain wing-hinge/deploy, hip/disc/mobility and `walk` semantics. Reconcile to stationary channels: ch0 pan MG996R, ch1 tilt MG996R, ch2 parallel feed SG90s, ch3/ch4 slide SG90s, **ch9 reserved/unused**. Remove/disable old ch9 deploy and mobile-base logic; update host protocol/telemetry/tests while preserving the unrelated gel path/`OVIS_TWIN_BARREL_LAYOUT` switch |
| G4 | **No physical build/test has run** | Print fit coupons and parts; measure masses/COM; bench-check every subsystem with current-limited supplies and wheels/links removed; see `docs/CALIBRATION.md` and `docs/SAFETY.md` |
| G5 | **Safety controls unbuilt/unverified** | Build and meter 2-pole NC E-stop, DPST-NO ARM relay (pole A feed only, pole B motor VM), 5 A/10 A fuses, dividers, bulk caps, relay flyback, PWM pulldown. Verify both rails cut in hardware and logic stays powered |
| G6 | **Electronics retention and harness inside the hub are unmodelled** | Five wall-mounted board envelopes (PCA9685, ESP32-S3 CAM, dual motor driver, buck 5V/3V3, 74AHCT125) clear hub/cap/pan/turntable/shell and each other by CAD, but the mounting method (VHB/ties/brackets), insulation, wire routing and the 220° notch strain relief are bench items. Verify nothing rubs the rotating pan servo/horn, turntable boss or cap screws before powering |

## P1 — mechanical/geometry checks pending physical fit

- **Hidden hub + pan stack:** fixed PETG `tripod_hub` Ø86 mm (r43, 3.5 mm wall,
  cavity Ø79), world Z3–68; overhead clamp bars body Z109.9–115.9 (world
  49.9–55.9): front bar X±9/Y10.2–19.5 + rib X±3.2, rear chord bar X±16,
  Y−43…−31, r12.5 horn notch, 4 blind Ø2.6 × 5.4 mm ear pilots at
  X±5, Y+14.55/−35.45. Vertical pan MG996R body Z80.5–117.5 / world
  20.5–57.5, case centre Y−10.45, ear slab world Z47.3–49.9, horn top world
  Z63.5; 4× M3×8 pan-head + 0.5 mm washer from below (4.9 mm engagement,
  0.5 mm tip clear, 0.6 mm back wall). Straight-up 30-step insertion sweep
  through the open hub bottom (cap off) is clear; no lower lands. Verify
  against the measured servo, the printed hub, screw/washer stock and pan
  ±80° with wiring/horn. The old tray/deck/split pan mounts and 200 g floor
  ballast plate are removed; static stability is ballast-free (CAD 30.1 mm
  margin) and must be re-checked with actual masses.
- **Hub bottom cap:** r43 × 3 mm, world Z0–3, flush on floor; 3× M3×8
  countersunk from below at 30°/150°/300° on r38 (csk Ø6 × 1.65 mm, 1.35 mm
  under head), 5.0 mm engagement into 6.5 mm bosses (1.5 mm tip clear, 2.5 mm
  back wall); 220° harness notch through hub wall bottom (body Z63–66) and
  cap rim. Verify flat floor contact with all three feet, flush screw heads
  (do not let them scratch the table), notch alignment and no harness pinch.
- **Leg roots / petals / shell lugs:** 3 legs at 30°/150°/270° bolt radially
  to hub pads with 2× M3×10 per leg (5.4 mm root, 4.6 mm engagement, 0.4 mm
  tip clear, 0.7 mm back wall; root clearance bores cut post-union); 2 petals/
  leg brackets use 2× M3×8 per petal; hub hidden inside the petal screen by
  34.4 mm radial gap at hub bottom / 26.25 mm at hub top. Shell bottom lugs
  at 15°/165°/195°/345° bolt to turntable lobes with 4× M3×6 (3.0 mm lug,
  3.0 mm engagement, 1.8 mm tip clear, 0.7 mm back wall). CAD checks are
  probes only; verify printed hole fit, thread retention, head clearance,
  leg-foot coplanarity on r65 mm circle and no petal/leg rub.
- **Tilt yoke/cradle:** MG996R case body Z195.0–235.9 (world 135.0–175.9),
  spline +X body Z205/world Z145; both lower/upper clamp blocks on −X ear datum
  (0.1 mm gap) with 4× M3×10 + 0.5 mm washers into 8.0 mm blind pilots (1.2 mm
  tip clearance; 0.7 mm upper back wall), Ø6 lower/Ø5.5 upper driver-access
  paths, left 608ZZ boss X−27…−20 (0.5 mm to left pod wall; 0.4 mm axial gap),
  right pivot Ø7 spline bore and nominal Ø24 × 3.5 mm horn disc envelope with
  r12.3 shelf notch. `tilt_yoke` base r39 (body Z133.5–137.5) bolts to the
  turntable platform with 4× M3×6 pan-head in 2.0 mm counterbores (4.0 mm
  engagement, 0.8 mm tip clear, 0.7 mm back wall); the cradle rear beam
  chamfer (45° × 3 mm) clears the raised base at +20° (CAD tilt sweep 0 overlap; sub-mm planning margin, not measured). CAD
  tilt poses −10°/+20° passed at closed/open slide positions; physically
  verify clearances, driver/bit access, supplied horn bolt pattern/spline
  coupling, shell service seam, harness, cradle buttresses (top world Z220),
  camera arms (world Z203.5), trim ballast retention and 10.5 mm CAD
  tilt-group COM balance (target ≤15 mm).
- **Twin pod wheel gap/guards:** 5.6 mm dry gap / 0.4 mm planned compression
  on 6 mm plastic BBs is CAD planning only. Verify wheel concentricity,
  balance, shaft retention, counter-rotation and guard containment before
  spin-up. Printed `pod_guard_cover` is not yet proven as a wheel guard.
- **Slide T-rails:** 52 mm travel, 42.5 mm closed/11 mm open overlap, pin-in-slot
  clearances and crank/hub clearance to moving feed SG90 case passed CAD.
  Print rails/shoes/cranks/slot plates and verify smooth manual travel, pin
  retention, no binding, no shield/shell/petal rub through 0–52 mm.
- **Feed mechanism:** 24 mm pusher stroke and crank poses 0/12/24 mm passed CAD
  after vertical-axis rotation fix. Verify printed pusher shoe/channel fit,
  pin retention in top slot (pusher top plate Z268–271, slot Y−18.2…−13.8,
  X-local px−2.4…px+14.4), both feed SG90s moving synchronously in parallel,
  and no BB jamming with actual 6 mm plastic BBs. Verify sliding gate blade
  (Z206.4–207.5, Ø6.2 gate hole open at rest, blocks after 0.3 mm stroke)
  slides freely in its track and blocks repeatably.
- **Shields and guards:** two shield-to-pod L-arms/bosses (2× M3×8 per shield)
  and four guard-cover bosses per pod (4× M3×8 per cover) are CAD probes.
  Verify printed hole fit, screw lengths, thread retention, head clearance and
  no warping/layer weakness of shield/attachment shells.
- **Harness routing:** camera FPC, LED wiring, pan/tilt service loops, slide
  pod harness (must flex 52 mm per side) and feed/slide servo leads are not
  modeled; validate through full pan/tilt/slide motion with no snag or pinch,
  including the hub-wall electronics and the 220° exit notch.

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
- The five hub-mounted board envelopes are footprint placeholders; check the
  actual board dimensions, mounting-hole/retention scheme, connector heights
  and heat in the closed hub against the CAD clearances (0.25 mm z-clearance
  is tight for VHB tape — measure the real stack).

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
- Unrelated portal/stepper/tilt/gel work and pre-existing gel firmware edits
  remain outside the standalone Vados snapshot and untouched in the broader
  working tree; do not merge or overwrite them.
- No mobile base, base drum, plug, hip servos, belly disc, old walking docs/
  exports/gallery, old floor tray/deck/split pan mounts/floor ballast or
  hinged wing linkage is part of this revision.
- Vados is published as a CAD/source planning snapshot. Keep it free of
  unrelated projects; keep physical and firmware gates open until real
  measurements/tests close them.
