# OVIS-1 calibration and bench-verification plan

> **NOT RUN — planning procedure only.** No servo, motor, flywheel, feed slide
> or launcher has been powered or calibrated. Projectiles are **6 mm plastic
> airsoft BBs only**; ANSI Z87.1/EN166 eye protection, a controlled backstop and
> fixed wheel guards/enclosures are mandatory; never aim at people, eyes or
> pets; no metal/steel/glass BBs or other projectiles; **no velocity/Joule
> claims**.

## 0. Hard prerequisites (do not skip)

1. Read [`SAFETY.md`](SAFETY.md) and [`OPEN_ISSUES.md`](OPEN_ISSUES.md).
2. **Do not final-print MG996R-interface parts yet** (`tripod_hub`,
   `hub_bottom_cap`, `tilt_yoke`, `cradle` and any horn/spline/ear-fit part)
   until the purchased MG996R is measured and CAD re-run. The current
   geometry is the TowerPro **official-datasheet nominal envelope** (case
   40.9 × 20.0 × 37.0 mm, spline 5.7 mm, shaft offset 10.45 mm, ear span
   54 × 20 mm, ear thickness 2.6 mm, ear underside 26.8 mm, modelled
   **4 × Ø4.0 mm** ear-hole pattern at **50 mm along × 10 mm across**, modelled
   as open keyhole/U-slot channels), not a measurement of the supplied clone.
   Clone drawings vary (body 40.0–40.9, case 36.6–39, ear underside 26.6–28,
   overall 42.7–47.6 with horn; the official middle view is simplified).
   Caliper-measure the real case/ears/holes/shaft/supplied horn/spline, update
   `cad/params.py`, re-run CAD/checks, and print/fit `pan_mount_test_coupon`
   and `fit_coupon` (28 × 62 × 4 mm pan coupon with the same four rounded-square
   5.4 mm slots, 1.7 mm fillets and a 0.3 mm per-side case opening (mounts
   use 0.25 mm per-side case clearance)). Verify S20 fasteners/pins too.
3. **Firmware/software are legacy (unreconciled)**. They still contain old
   wing-hinge/deploy and mobility/hip/disc logic and may drive ch9. Do not power
   electronics from them. Reconcile to the stationary channel map first:
   - **ch0** pan MG996R
   - **ch1** tilt MG996R
   - **ch2** two per-pod feed SG90s in parallel (same pulse)
   - **ch3** left lateral slide SG90
   - **ch4** right lateral slide SG90
   - **ch5–8** unpopulated; **ch9 reserved/unused — no servo**
   - Preserve intended launch timing **350 ms spin-up → 250 ms feed pulse
     (1500/1050 µs) → 150 ms coast/retract**, and the physical/hardware E-stop,
     ARM-relay, GPIO38/39, GPIO42 FIRE and GPIO47 PWM safety architecture.
4. Use a current-limited 5 V bench supply and **disconnect all servo horns,
   linkages, slides, feed pushers and flywheels** for initial electrical tests.
   Keep microSD slot EMPTY (GPIO38/39 sense). No BBs loaded.
5. Verify E-stop cuts both rails, ARM relay cuts feed SG90 +5 V and motor VM,
   logic stays up, sense voltages ≤3.3 V and PWM=0/off before connecting loads.

## 1. Servo electrical pre-check (no horns)

- Power only the logic (USB 5 V) and check PCA9685 I2C address `0x40`, 3.3 V
  logic, LED ring brightness/current (≤25% cap) and relay/E-stop sense levels.
- Apply E-stop-switched servo rail with MG996R/SG90 signal only at neutral
  planning pulse (typically 1500 µs; **verify each servo's safe neutral before
  connecting its horn**). Do not assume purchased clones match.
- Confirm ch0/ch1/ch2/ch3/ch4 behave as commands; confirm **ch9 stays unused**
  (no signal routed/connected). Measure servo idle current, a slow loaded sweep
  current and rail sag; verify 5 A fuse/E-stop rating. The feed pair is powered
  only through ARM relay pole A; check ARM off removes their +5 V.

## 2. Pan (ch0) and tilt (ch1) endpoints

1. Fit horns only after measuring the MG996R against the hub clamp bars/cap
   and the tilt yoke/cradle (straight-up pan insertion with cap off; 4× M3×8
   + 0.5 mm washers from below into the overhead clamp-bar blind pilots);
   verify case/ears/horn clearance and the supplied horn
   bolt pattern/spline coupling (only a nominal Ø24 × 3.5 mm disc envelope is
   modelled). Do not rely on the servo horn as a mechanical stop until
   bench-verified.
2. With pods/shields removed or restrained and harness slack checked, sweep
   small pulse steps around neutral and find mechanical limits:
   - intended CAD range: **pan ±80°**, **tilt −10°…+20°**;
   - stop before any hard stop/buzz/stall; choose software/mechanical travel
     limits with margin inside the first contact point.
3. Record actual pulse endpoints, direction signs, deadband and backlash for
   the real servo. Update firmware/model config and re-run host checks. Verify
   shell/yoke/cradle/camera/arm/harness clearance through the full range;
   CAD checks only prove geometry at modeled poses.
4. Confirm tilt holds with 35.2 g trim ballast at the rear cradle shelf, or
   adjust captive trim only after weighing the actual cradle group; target COM
   within 15 mm of tilt axis (CAD estimate 10.5 mm). Do not rely on servo
   holding torque as a safety stop.

## 3. Lateral slide SG90s (ch3/ch4)

- Disconnect crank/slot from pods first; with servo horn free, command small
  pulse steps around neutral, find safe endpoints without stalling, and set
  **symmetric 0°–180°-class rotation mapping** to the intended 0–52 mm linear
  travel via the 26 mm-radius Scotch yoke. Exact SG90 pulse endpoints must be
  measured; no calibrated values are claimed yet.
- Fit horns/cranks and pods/shields on the fixed T-rails. Verify:
  - both sides slide **0→52 mm** outboard; closed overall width 164.87 mm / open
    268.87 mm envelope;
  - pin stays in slot plate (slot Y−45.0…−14.0 mm, Z237–241 pin Z238.3–244.8)
    and does not bind; open T-rail overlap ≥11 mm; no shield/shell/petal rub;
  - crank hub radius 5.5 mm at Y−16.5 clears moving feed SG90 case (min Y−10.1)
    through the full stroke; no cable pull/pinch.
- Set safe closed/open pulse limits with margin; determine whether shields
  must be fully open (pods outboard) for launch and encode that bench-verified
  interlock. Do not reuse legacy ch9 deploy/wing logic.
- Check E-stop/ARM behavior: slides are on E-stop-switched servo rail, not
  ARM-relay feed branch; expected boot/fault state is shields closed, but verify
  safe abort/stow behavior with power and no bind.

## 4. Per-pod feed SG90s (ch2 parallel)

- Two SG90s share PCA9685 ch2 and ARM-relayed +5 V; test each servo horn-free
  first to check they move the same direction/magnitude on the same pulse.
  Mechanical mirroring may require opposite horn mounting; verify the printed
  crank/pusher direction for each pod.
- Planning pulse is **1500 µs rest / 1050 µs push**, yielding **24 mm stroke**
  via the 12 mm crank radius. This is a planning starting point, not a
  calibrated limit. Slowly sweep around rest/push with no BBs and no flywheels
  to find mechanical endpoints; stop before stall and leave margin.
- Fit `pod_feed_pusher_right`/`_left` and cranks; verify 0→12→24 mm stroke,
  pusher shoe tracking in the BB channel/top slot (local Y−18…−14 mm,
  X-local px−2.4…+14.4 mm), return to rest, no crank collision with camera
  arms/mount (bottom world Z203.5) or slot plate. Inspect both feed SG90s at
  all slide positions 0–52 mm (they ride with pods).
- Feed only **6 mm plastic airsoft BBs** after guards/backstop/eye protection
  are ready; verify pusher doesn't crush/jam BBs and both pods feed reliably.
  CAD checks covered 0/12/24 mm poses only; physical feed is UNRUN.

## 5. Flywheel motor direction, current and containment

1. **Wheels removed**, guards in place or motor shafts clear. Current-limited
   motor rail, PWM low/off first. Verify GPIO47 pulldown keeps driver off in
   reset; verify ARM relay pole B removes VM and E-stop pole B cuts it.
2. Run each motor briefly at low duty and record direction/no-load current.
   Mount wheels and confirm upper/lower rims counter-rotate to drive a 6 mm BB
   toward +Y at both pods; swap leads only with power off. Verify wheel
   concentricity/balance and secure collets/shafts; do not run unbalanced
   wheels at full duty.
3. Measure all four motor currents at startup/low duty/loaded duty with wheels
   guarded. Measure inrush against the 10 A fuse/≥10 A adapter/relay/E-stop
   contacts; do not exceed verified ratings or bypass protection. If current
   is excessive, stop and re-evaluate motors/adapter/fuse/contact ratings.
4. Verify wheel guards/enclosures physically contain wheels and BB path;
   printed `pod_guard_cover` is not yet proven. **No velocity/Joule claim.**

## 6. Launch/feed timing integration (only after above)

With robot secured, backstop in place, ANSI Z87.1/EN166 eye protection on and
only 6 mm plastic BBs loaded:
- Intended timing: FIRE GPIO42 physical press → **350 ms spin-up** (motors on,
  feed rest) → **250 ms feed pulse** (ch2 rest 1500 µs to push planning
  1050 µs) → **150 ms coast/retract** (feed rest, motors coast, then off) →
  idle. One press = one sequence; hold must not repeat; too-early presses
  ignored, not queued.
- Verify E-stop mid-sequence cuts both rails immediately; ARM loss cuts feed
  +5 V and motor VM in hardware; heartbeat loss >300 ms aborts and disarms;
  recovery requires fresh link/ARM edge and never auto-fires.
- Record actual timings/pulses/currents and only then update firmware/model
  constants if bench data requires changes. Preserve 350/250/150 ms timing
  unless redesign/measurement forces a documented change.

## 7. Calibration log fields (proposed)

Record date, firmware/source revision, supply voltage/current limit, servo
channel/model, pulse µs, measured angle/mm, current (mA), rail voltage, ambient/
temperature, mechanical stop margin, observer, and pass/fail. Attach photos/
scope traces; note **not yet run** until actual data exists. Update
`docs/OPEN_ISSUES.md`, `docs/MASS_REPORT.md` (if masses measured) and
`cad/verification.json` only with truthful evidence.
