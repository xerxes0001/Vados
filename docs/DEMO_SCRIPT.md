# OVIS-1 demonstration script — stationary 6 mm BB sentry study

> **Current demo is CAD/source only.** No physical robot exists in this
> repository build. Do not imply a powered demonstration has run. Any future
> powered demo is gated by `docs/OPEN_ISSUES.md` G1–G5 and `docs/SAFETY.md`.
> Projectiles are **6 mm plastic airsoft BBs only**; ANSI Z87.1/EN166 eye
> protection, controlled backstop and fixed wheel guards/enclosures are
> mandatory; never aim at people, eyes or pets; no metal/steel/glass BBs or
> other projectiles; **no velocity/Joule claims**.

## 1. Opening (30 seconds)

- Show `docs/gallery/reference_rear.png` beside
  `docs/reference/reference_photo.jpg`.
- State the goal: rebuild OVIS-1 to match the backside reference — low white
  egg body on **three black legs**, each covered by a white shield petal, with
  the **rear petal centred at 270°**.
- State plainly what changed: the tall mobile base/drum, hip/belly-disc
  hardware and old test rig were removed; hinged side wings were replaced by
  **lateral T-rail slides** that carry each shield + barrel pod fully outboard
  **52 mm per side** (closed width 164.87 mm → open 268.87 mm).
- State scope and gates: 6 mm plastic BBs only; no physical print/test, no
  measured hardware, no firmware flash/power, no velocity/Joule claim; MG996R
  geometry is the official-datasheet nominal envelope (not the purchased
  clone); S20 hardware unverified; firmware/software legacy unreconciled.

## 2. CAD walkthrough (2–3 minutes)

1. **Hidden hub/tripod:** `hero.png`/`rear_iso.png`: fixed PETG `tripod_hub`
   Ø86 mm (world Z3–68) hidden behind the three petals, flush 3 mm
   `hub_bottom_cap` (world Z0–3, 3× countersunk M3×8), three PETG legs bolted
   radially to hub pads (2× M3×10 each) on an r65 mm circle; no tray, deck,
   pan block or floor ballast plate. Powered MG996R waist pan sits vertically
   inside the hub and drives the low-profile turntable (world Z68–70).
2. **Petals:** `reference_rear.png` / `parts.png`: `petal` qty 3 at
   30°/150°/270°, world Z1–87, rear petal centred at 270°.
3. **Body:** shell halves world Z70–240, 240 mm total height, twin eye slits,
   side pod bays, no front apron.
4. **Lateral slide:** `open_front.png`, `top.png`, `twin_pods.png`: closed vs
   open shield positions; fixed cradle T-rails X18–66 mm; 52 mm per-side travel;
   T-rail overlap 42.5 mm closed / 11 mm open; slide SG90 ch3/ch4 at X±60,
   Y−16.5 mm, 26 mm Scotch yoke in pod-top slot. Explain that CAD sweeps at
   offsets 0/13/26/39/52 mm had 0 failures.
5. **Twin pods/feed:** two pods at X±34 mm closed / X±86 mm open; four 5 V
   motors + four Ø26×9 mm flywheels; dry wheel gap 5.6 mm vs 6 mm plastic BB
   (0.4 mm planned compression). Per-pod feed SG90s at Y−4 mm both wired in
   parallel on ch2; 12 mm crank, 24 mm stroke; 1500/1050 µs planning pulse.
6. **Balance/verification:** `docs/MASS_REPORT.md`: printed estimate 276.4 g
   (PLA+ 68.8 g, PETG 207.6 g), total 645.6 g, ballast-free COM
   `[-0.45, 2.4, 111.26]` mm, support margin 30.1 mm; tilt cradle group
   294.71 g, COM 10.5 mm from tilt axis with 35.2 g trim ballast. Clarify
   these are CAD estimates. Show `cad/verification.json`: 19/19 targets true
   including the hidden-hub, 30-step straight-up pan insertion and
   datasheet-nominal MG996R pan/tilt/coupon checks (not a physical servo
   measurement).

## 3. Host software/model evidence (show with caveat)

- Run `PYTHONPATH=software python3 -m unittest discover -s software/tests` and
  show tests pass as **host software-model tests only**.
- Explain the legacy mismatch up front: the included legacy host showcase
  (`docs/SIMULATION.md`) still shows old wing/deploy/mobility behavior from the
  previous iteration; it is **not** reconciled to this stationary CAD and is
  not evidence of current firmware or hardware behavior. `docs/simulation_report.json`
  was removed. PCA9685 ch9 deploy is **reserved/unused**. The target channels
  are ch0 pan, ch1 tilt, ch2 parallel feed, ch3/ch4 slide.
- Do not run legacy firmware or connect ch9/servos from it. No powered motion
  demo is possible until firmware/software reconciliation is completed.

## 4. Planned sequence explanation only (do not claim it ran)

Show the preserved planning sequence in `docs/DESIGN.md` / `docs/SAFETY.md`:
**350 ms spin-up → 250 ms feed pulse (1500/1050 µs) → 150 ms coast/retract**.
Explain hardware safety architecture: 2-pole NC E-stop cuts both +5 V rails;
DPST-NO ARM relay gates only feed SG90 +5 V (pole A) and motor VM (pole B);
physical FIRE on GPIO42 only; no network arm/fire path; wheel guards/backstop/
eye protection mandatory. State that timings, feed and containment are UNRUN.

## 5. Q&A / close

- Known open gates: measure the purchased MG996R and print/fit coupons →
  re-run CAD and finalize `tripod_hub`, `hub_bottom_cap`, `tilt_yoke`,
  `cradle` and other MG996R-interface parts; verify S20; verify hub
  electronics retention/harness through the 220° notch; reconcile
  firmware/software channel map + remove old deploy/mobility logic; print/fit;
  electrical/E-stop/relay bench tests; wheels/feed/launch under guards/backstop/
  eye protection.
- Explicit non-claims: no physical tests, no velocity/Joule measurement, no
  safety certification, no gel feeder (`586944f` excluded). The standalone
  Vados snapshot is published as a planning source release; it is not a
  build-ready or physically validated release.
- Point to `docs/OPEN_ISSUES.md`, `docs/SAFETY.md`, `docs/DESIGN.md`,
  `docs/ASSEMBLY.md`, `docs/CALIBRATION.md`, `docs/WIRING.md`.
