# OVIS-1 judging notes — stationary 6 mm BB sentry revision

> **Status:** CAD/source planning snapshot published in the standalone Vados
> repository, with **no physical print, fit, wiring, power, motion or firing
> test**. Projectiles are **6 mm plastic airsoft BBs only**; ANSI Z87.1/EN166
> eye protection, a controlled backstop and fixed wheel guards/enclosures are
> mandatory; never aim at people, eyes or pets; no metal/steel/glass BBs or
> other projectiles; **no velocity or Joule claims**.

## 1. How this revision meets the rebuild goal

| Goal / criterion | Current evidence | Honest status |
|---|---|---|
| Match backside reference silhouette | `docs/gallery/reference_rear.png`, `docs/REFERENCE.md`; closed height 240 mm, low white egg body on three black legs, three white shield petals, **rear petal centred 270°** | CAD render only; no physical photo |
| Remove old mobile base/drum and hide the base | No drum, plug, hip/disc parts, walking exports, docs or gallery images remain; old visible floor tray, deck, split pan mounts and 200 g floor ballast plate are removed and replaced by the fixed `tripod_hub` (OD 86, world Z3–68) + flush `hub_bottom_cap` (world Z0–3), hidden inside the three shield petals (26.25–34.4 mm radial gap) | CAD/source; legacy firmware/software code remains and is explicitly gated |
| Keep powered waist pan rotation | MG996R ch0 stays vertical inside the fixed hub; straight-up insertion with cap off, 4× M3×8 + 0.5 mm washers from below into overhead clamp bars, rotating elliptical turntable world Z68–70 drives shell/yoke/pods; pan ±80° CAD sweep | CAD only; servo unmeasured/unpowered |
| Three white shield-like leg petals on three black legs | `petal` qty 3 and `leg_stationary` qty 3 at 30°/150°/270°; petal world Z1–87; legs bolt radially to hub pads (2× M3×10 per leg) | CAD/STL only; fit/strength unprinted |
| Replace hinged wings with lateral rail slides carrying shield + pod fully outboard | Fixed cradle T-rails X18–66 mm; 52 mm per-side travel; closed width 164.87 mm → open 268.87 mm; rail overlap 11 mm open; SG90 ch3/ch4 Scotch yokes; no hinge linkage | CAD slide checks 0 failures at 0/13/26/39/52 mm; no powered motion |
| Compact hidden stand / stable tripod (ballast-free) | Fixed hub + cap + 3 radial leg pads; no floor ballast plate; 35.2 g captive tilt trim only; CAD COM margin **30.1 mm** inside the r65 mm foot triangle | Estimates, not measured |
| MG996R pan/tilt mounting geometry | Official-datasheet nominal envelope: case 40.9 × 20.0 × 37.0, spline 5.7, shaft offset 10.45, ear span 54 × 20, ear 2.6 thick, ear underside 26.8, modelled 4 × Ø4.0 holes at 50 × 10 mm; hub overhead clamp bars with 4× blind 5.4 mm pilots + r12.5 horn notch; 3× countersunk cap screws; tilt shared −X datum, M3×10 + 0.5 mm washers into 8.0 mm blind pilots; yoke base 4× M3×6 in counterbores into turntable platform; shell lugs 4× M3×6; pan/tilt/coupon/hub CAD checks pass | **Datasheet nominal, not a measurement of the purchased clone**; print `pan_mount_test_coupon` + `fit_coupon`, caliper-measure the real servo, re-run CAD before final MG996R-interface prints (`tripod_hub`, `hub_bottom_cap`, `tilt_yoke`, `cradle`) |
| Twin 6 mm BB pods/feed | Separate pods X±34 mm closed / X±86 mm open; four motors/four Ø26×9 mm flywheels; dry gap 5.6 mm (0.4 mm planned compression); per-pod feed SG90s parallel on ch2, 24 mm stroke | CAD planning checks only; feed/launch/velocity UNRUN |
| Source/CAD verification | `cad/verification.json`: **`PASS_CAD_SOURCE_VERIFIED`, 0 failures**; 24 valid single-solid watertight STLs/per-part STEP + 2 assembly STEPs; static/tilt/pan/slide/feed/shield-bay/attachment/twin-channel/hidden-hub/MG996R-pan/tilt/coupon checks pass; all 19 targets true | Full single-command `cad/build.py` run after last geometry edit (see `docs/MASS_REPORT.md`/verification status) |
| Safety scope and hardware interlocks | `docs/SAFETY.md`, `docs/WIRING.md`, `hardware/wiring/wiring_table.csv` (72 nets): 2-pole E-stop cuts both +5 V rails, ARM relay gates only feed SG90 +5 V and motor VM, physical FIRE only, fuses, sense dividers, guards mandatory | Wiring/interlocks unbuilt and unmeasured |
| Budget honesty | `BOM.csv` 26 rows (S05 removed at ₹0), internal caps total **₹7,930** (+₹200 reserve = **₹8,130**) vs ₹8,000 target → **₹70 under before reserve / ₹130 over with reserve**; priced lines `UNVERIFIED_PRICE`, no invented links | Planning caps, not quotes |
| Documentation and media | Updated README, design/reference/assembly/safety/wiring/calibration/printing/budget/gallery/open-issues/protocol/demo/judging docs; CAD gallery renders | Remaining legacy host showcase/model mismatch documented, not hidden |

## 2. Verification highlights to show judges

- `cad/verification.json` summary: `PASS_CAD_SOURCE_VERIFIED`, 0 failures;
  **24 unique printable bodies** valid single solids and fit 220×220×250 mm bed
  (**21 installed bodies = 26 installed prints**, plus 3 print-only/optional);
  24 watertight/consistent-winding STL exports and 24 per-part STEP + 2
  assembly STEP outputs in `cad/exports/`; 19/19 verification targets true.
- Static clearances closed/open, tilt −10°/+20° and pan ±80° closed/open pose
  groups, slide offsets 0/13/26/39/52 mm (including posed slide cranks),
  feed stroke 0/12/24 mm, shield bays, twin BB channels and attachment-feature
  probes: 0 failures. Pin-in-slot true; open rail overlap 11 mm. Exact pair
  counts are in `cad/verification.json`.
- Hidden-hub check: hub/cap/turntable/shell/yoke contacts and static overlap
  pairs; 5 wall-mounted electronics envelopes vs hub/cap/pan/turntable/shell
  and each other (0 obstacles, 0.25 mm minimum z-clearance); 3 leg roots × 2
  blind pad pilots + post-union root bores; 4 shell-lug M3×6 into turntable
  lobes; 4 yoke-base M3×6 in counterbores into platform pilots; petal hiding
  gap 26.25 mm minimum.
- MG996R pan/tilt/coupon CAD checks (datasheet nominal, **not measurement**):
  pan overhead-bar pilots/back walls/ring material, 4× M3×8 + washer stack, no
  protrusion, 30-step straight-up insertion sweep (zero hub interference),
  hub-cavity ear-tip clearance; 3× countersunk cap screws (holes, countersink
  slices, pilot probes/back walls) and 220° harness notch; tilt 4 ear pilots
  on shared −X datum, driver-access paths, spline bore, horn notch, tilt
  sweep; coupons match mounts and include MG996R/SG90/608ZZ/shaft/M3/M2 gauges.
- Mass/COM estimates (no floor ballast): printed **276.4 g** (PLA+ 68.8 g,
  PETG 207.6 g), hardware refs 369.2 g, total **645.6 g**, COM
  `[-0.45, 2.4, 111.26]` mm, support margin **30.1 mm**; tilt cradle group
  294.71 g, COM 10.5 mm from tilt axis (≤15 mm target), trim ballast 35.2 g.
  All CAD estimates.
- Geometry: 240 mm height; shell finished 131.79 × 129.72 × 170 mm (world
  Z70–240); shields world Z88–214; closed/open widths 164.87/268.87 mm; tripod
  foot centres r65 mm; rear petal at 270°; hub world Z3–68 with flush cap
  world Z0–3 and turntable world Z68–70.
- Host Python tests are software-model checks only; no MCU firmware has been
  compiled or flashed. See `software/README.md` for the latest command/result.

## 3. Gates and limitations we disclose up front

1. **MG996R interfaces are datasheet-nominal, not measured:** `tripod_hub`,
   `hub_bottom_cap`, `tilt_yoke`, `cradle` and other horn/ear-fit parts use the
   official TowerPro nominal envelope and a modelled 4 × Ø4.0 holes at
   50 × 10 mm pattern (open keyhole/U-slot channels in refs). Clone drawings
   vary (body 40.0–40.9, case 36.6–39, ear underside 26.6–28, overall 42.7–47.6
   with horn; official middle view is simplified and `kernelcad_mg995.step` is
   only a plain case box). Print/fit `pan_mount_test_coupon` and `fit_coupon`,
   caliper-measure the purchased servo, update `params.py`, re-run CAD and
   verify before final-printing MG996R-interface parts. Supplied horn bolt
   pattern/spline coupling is not modelled beyond a nominal Ø24 × 3.5 mm disc.
2. **S20 assorted hardware UNVERIFIED:** contents, lengths, stock and prices.
3. **Firmware/software legacy mismatch (do not power):** included legacy
   firmware/software still contain old wing-hinge/deploy and hip/disc/mobility
   states. PCA9685 ch9 deploy is **reserved/unused** in this stationary CAD;
   intended mapping is ch0 pan, ch1 tilt, ch2 parallel feed, ch3/ch4 slide.
   Reconcile channel map/interlocks and remove old logic while preserving
   unrelated gel/portal work; firmware not compiled/flashed.
4. **Hub electronics retention/routing unmodelled:** the five wall-mounted
   board envelopes clear the hub CAD, but mounting (VHB/ties/brackets),
   insulation, connector heights, heat and harness strain relief through the
   220° notch are bench items. Do not treat 0.25 mm CAD clearance as a
   finished mounting design.
5. **No physical tests:** no print/fit/strength, servo measurement/endpoints,
   E-stop/relay/fuse hardware cuts, powered motion, wheel spin, feed, guards
   containment, camera FOV, harness routing, velocity/Joule measurement or
   firing. Safety scope is **6 mm plastic BBs only**, mandatory ANSI
   Z87.1/EN166 eye protection, controlled backstop and fixed wheel guards/
   enclosures; never aim at people/eyes/pets; no metal/steel/glass BBs or other
   projectiles; no velocity/Joule claims.
6. **Exclusions untouched:** rotary gel feeder (`586944f`) excluded; unrelated
   portal/stepper/tilt/gel work and pre-existing gel firmware edits remain
   outside the standalone Vados snapshot.
7. **Simulation artifacts:** `docs/SIMULATION.md` states the legacy mismatch;
   `docs/simulation_report.json` was removed and must not be represented as
   current stationary-CAD/hardware evidence.
8. **Budget:** stationary plan is ₹70 under the ₹8,000 target before the ₹200
   contingency reserve and ₹130 over including reserve; S05 lazy Susan is
   removed; prices are unverified planning caps.

## 4. Suggested judge walkthrough

1. Reference comparison: `docs/reference/reference_photo.jpg` vs
   `docs/gallery/reference_rear.png` (rear petal 270°, low tripod, hub hidden
   behind petals, no visible tray/deck/drum).
2. Open slide proof: `docs/gallery/hero.png`, `open_front.png`, `top.png`,
   `twin_pods.png`; point to 52 mm travel and 268.87 mm open width.
3. CAD evidence: `cad/verification.json` / `docs/MASS_REPORT.md` (hidden-hub
   checks, pan insertion sweep, ballast-free COM).
4. MG996R gate evidence: `pan_mount_test_coupon` geometry/M3 slot checks and
   explicit "datasheet nominal, measure clone" gate in `docs/PRINTING.md` /
   `docs/OPEN_ISSUES.md`.
5. Safety/wiring architecture: `docs/SAFETY.md`, `docs/WIRING.md`,
   `hardware/wiring/wiring_table.csv`.
6. State gates and non-claims before Q&A; do not power legacy firmware or
   present CAD/host simulations as physical tests.
