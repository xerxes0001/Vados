# OVIS-1 — stationary twin-pod sentry robot

> **Status: CAD/source planning revision only — nothing physical has been printed,
> fitted, wired, powered or fired.** The standalone **Vados** snapshot is
> published at <https://github.com/xerxes0001/Vados>; the broader development
> working tree remains uncommitted and its unrelated portal/gel/stepper work is
> not part of Vados. This is a non-commercial fan/engineering CAD study; no
> Valve/Aperture assets, textures, logos, game audio, paid STLs or copied code
> are included.

OVIS-1 is rebuilt to match the **backside reference photo**: a low white egg
body on three black legs, each leg covered by a white elongated shield petal,
with the **rear petal centred at 270°**. The former mobile base/drum, hip
actuators, belly disc and test rig are removed. Each side has a white curved
shield and a 6 mm BB barrel pod carried fully outboard on a **lateral T-rail
slide** (52 mm travel per side); there are no hinged wings.

**Hidden-hub base (current revision):** the powered MG996R waist pan rotation
is retained, but the old visible `base_tray`, `base_deck`, split
`pan_mount_left/right` and 200 g floor ballast plate are gone. A compact fixed
`tripod_hub` (Ø86 mm, world Z3–68) with a flush screw-on `hub_bottom_cap`
(world Z0–3) encloses the vertical pan servo and five wall-mounted electronics
envelopes; it carries the three leg pads, the overhead pan-ear clamp bars and
the top bearing ring. Viewed from the side/rear the base is hidden behind the
three shield petals, with no visible flat tray, deck or pan block.

![OVIS-1 rear reference view](docs/gallery/reference_rear.png)

## Safety scope and gates (read first)

- **Projectiles: 6 mm plastic airsoft BBs only.** No metal, steel, glass or
  other BBs, and no darts, pellets or improvised projectiles.
- **Mandatory:** ANSI Z87.1 / EN166 eye protection, a controlled backstop and
  fixed wheel guards/enclosures before any spin-up. Never aim at people, eyes
  or pets. **No velocity or Joule claims are made.**
- **Do not final-print MG996R-interface parts yet:** `tripod_hub`,
  `hub_bottom_cap`, `tilt_yoke`, `cradle` and any other part fitted to the
  servo horn/spline/ears use the TowerPro **official-datasheet nominal**
  MG996R envelope (not a measurement of the purchased clone):
  case 40.9 × 20.0 × 37.0 mm, spline projection 5.7 mm, shaft offset 10.45 mm,
  ear span 54 × 20 mm, ear thickness 2.6 mm, ear underside 26.8 mm above the
  case bottom, and the modelled **4 × Ø4.0 mm hole pattern at 50 mm along ×
  10 mm across** (modelled open keyhole/U-slot channels). **Print
  `pan_mount_test_coupon` and `fit_coupon` first, caliper-measure the
  purchased MG996R case/ears/holes/shaft/horn, update `cad/params.py` and
  re-run CAD/checks before final-printing these parts.** Clone drawings vary
  (body 40.0–40.9, case 36.6–39, ear underside 26.6–28, overall 42.7–47.6 with
  horn; the official middle view is simplified and `kernelcad_mg995.step` is
  only a plain case box).
- **S20 assorted-hardware contents, lengths, stock and prices are UNVERIFIED.**
- **Firmware/software are legacy and NOT reconciled with this stationary CAD.**
  PCA9685 ch9 deploy is **reserved/unused**; old wing-hinge and mobility logic
  still exists in source and must be reconciled before any powered test. See
  `docs/OPEN_ISSUES.md`, `firmware/README.md` and `software/README.md`.
- **Excluded:** the rotary gel feeder (`586944f`) and unrelated
  portal/stepper/tilt/gel work are not part of this OVIS-1 6 mm BB design.

## Current geometry and mechanism

| Item | Current stationary design |
|---|---|
| Overall closed bbox / height | height **240 mm**; closed width **164.87 mm**, open width **268.87 mm** (see `cad/verification.json` for exact bbox) |
| Shell | White PLA+ ovoid halves, nominal 150 × 140 × 170 mm; finished world Z70–240; twin front eye slits, no front apron; four internal bottom lugs bolt down into the turntable (4× M3×6) |
| Tripod | Three black PETG legs at **30°/150°/270°**, bolted radially to three integral hub pads (2× M3×10 per leg, 5.4 mm root into 5.0 mm blind pilots, 4.6 mm engagement, 0.4 mm tip clear, 0.7 mm back wall), rounded feet on r65 mm (Ø130 mm) circle |
| Petals | Three white PLA+ lofted shield-like leg petals at 30°/150°/270°, world Z1–87; one printable body qty 3; **rear petal centred at 270°**; two petal bosses + integral leg brackets with 2× M3×8 per petal |
| Hidden hub | Fixed PETG `tripod_hub` Ø86 mm (r43, 3.5 mm wall, cavity Ø79), world **Z3–68** (body Z63–128); top bearing ring body Z125.5–128 with Ø31.2 centre hole; three radial leg pads r39.3–45, body Z84–110; **no tray, deck, leg-root deck pilots or floor ballast plate** |
| Hub bottom cap | Removable PETG `hub_bottom_cap` r43 × 3 mm, world **Z0–3**, flush on the floor; **3× M3×8 countersunk screws** at 30°/150°/300° on r38 from below (Ø6 mm × 1.65 mm csk, 1.35 mm cap under head), **5.0 mm engagement** in 6.5 mm blind bosses (1.5 mm tip clear, 2.5 mm back wall); **220° cable/harness notch** (r33–43, ±4 mm) through wall bottom and cap rim |
| Pan mount | Integral **overhead clamp bars** inside `tripod_hub`, body Z109.9–115.9 / world **Z49.9–55.9** (6 mm thick): front bar X±9, Y10.2–19.5 plus central radial rib X±3.2 to the wall; rear chord bar X±16, Y−43…−31; **r12.5 horn-clearance notch** through both bars; 4 blind Ø2.6 pilots from below (5.4 mm deep, 0.6 mm back wall) at the datasheet-nominal ear-hole pattern (X±5; Y+14.55 / −35.45 relative to shaft axis) |
| Pan servo stack | Vertical MG996R (ch0) drops straight UP through the open hub bottom (cap off) in its final orientation: body Z80.5–117.5 / world Z20.5–57.5, shaft on Z axis, case centre offset Y−10.45; ear slab world Z47.3–49.9 clamped against the bar undersides by **4× M3×8 pan-head + 0.5 mm washer from below** (grip 3.1, engagement 4.9, tip clear 0.5, back wall 0.6); nominal horn top world **Z63.5**; 30-step straight-up insertion sweep zero interference; pan ±80° |
| Turntable | Low-profile PETG elliptical plate rx47.8 × ry43.8, body Z128–130 / world **Z68–70**, rotating on the hub top ring; boss r14.5 down to body Z119 through the r15.6 ring hole; r12.5 horn pocket; raised platform r40.5 to **body Z133.5** with 4 yoke pilots (r32, 45°/135°/225°/315°, 4.8 mm deep) and 4 outer shell-lug lobes (r38–44.7, 15°/165°/195°/345°, 4.8 mm deep) |
| Side shields | Two white PLA+ curved shields over the side pod bays, world Z88–214, radial offsets 4.5/7.0 mm; closed width **164.87 mm**; two integral pod L-arms/flanges + blind-pilot shield bosses with 2× M3×8 per shield |
| Lateral slide | Fixed cradle T-rails X18–66 mm; each shield + barrel pod rides fully outboard on a shoe; **52 mm travel per side**, open overall width **268.87 mm**; T-rail overlap closed 42.5 mm / open **11 mm** |
| Slide drive | One SG90 per side in the fixed cradle (axes X±60, Y−16.5 mm, body Z212–234.5), ch3/ch4, crank radius 26 mm in a pod-top Scotch-yoke slot; actual posed crank/slot checked through 0–52 mm |
| Twin pods | Two separate pods at X±34 mm closed (open centre X±86 mm), four 5 V brushed motors, four Ø26 × 9 mm flywheels, vertical 6 mm BB channel, dry wheel gap 5.6 mm (0.4 mm planned compression), removable guard covers with 4× M3×8 per pod into modeled pilots |
| Feed | One SG90 per pod on top of each pod at Y−4 mm, both wired **in parallel on ch2**; crank radius 12 mm, pusher stroke 24 mm; planning pulse 1500/1050 µs |
| Tilt mount | MG996R (ch1) case X−18.0…+19.0, Y±10, body Z195.0–235.9; spline +X body Z205 / world Z145, X19.0–24.7; both lower and upper clamp blocks on the **−X ear datum** (faces X=8.7, 0.1 mm gap to ear X=8.8), 4× M3×10 pan-head + 0.5 mm washers into blind Ø2.6 × 8.0 mm pilots (1.2 mm tip clearance), 0.7 mm upper back wall; left 608ZZ bearing boss X−27…−20; right pivot bore Ø7 and nominal Ø24 × 3.5 horn disc envelope with r12.3 horn notch in slide shelf; yoke base r39 sits on the turntable platform at body Z133.5 with **4× M3×6 pan-head in 2.0 mm counterbores** into the 4.8 mm platform pilots (4.0 engagement, 0.8 tip clear, 0.7 back wall) |
| Tilt group clearance | `tilt_yoke` base top body Z137.5; the cradle rear beam lower-rear corner is chamfered 45° × 3 mm so +20° tilt clears the raised base (CAD tilt sweep 0 overlap at +20°; sub-mm planning margin, not measured) |
| Pan / tilt range | MG996R ch0/ch1; pan ±80°, tilt −10°/+20°; tilt group COM 10.5 mm from tilt axis (target ≤15 mm) |
| Servo / motor count | **2× MG996R + 4× SG90 = 6 servos** (2 slide + 2 feed parallel); **4 motors + 4 flywheels**; reference refs only, no mobile-base hardware |
| Shell seam | Five internal lug pairs along X=0 split (body Z170/200/230/260 rear, Z278 front), left M3 clearance / right blind pilot, **5× M3×10** |
| Electronics bay | Five wall-mounted envelopes inside the fixed hub around the pan servo: PCA9685 (−8°), ESP32-S3 CAM (188°), dual flywheel motor driver (90°), buck 5V/3V3 (60°), 74AHCT125 (120°); 0.25 mm z-clearance to cap top/top ring; retention (VHB/ties/brackets) and harness routing are bench items; harness exits at the 220° notch |
| Printable bodies | **24 unique STLs: 21 installed bodies = 26 installed prints + 3 print-only/optional** (`fit_coupon`, `pan_mount_test_coupon`, `foot_pad_stationary_optional`); all 5 left-hand mirrored bodies are distinct installed qty-1 STLs |
| Mass / balance | Printed estimate **276.4 g** (PLA+ 68.8 g, PETG 207.6 g); hardware refs 369.2 g; total **645.6 g**; COM `[-0.45, 2.4, 111.26]` mm; **30.1 mm** inside support triangle; **no floor ballast plate** (trim ballast 35.2 g on cradle only) |
| Launch / feed timing | Preserved planning sequence: **350 ms spin-up → 250 ms feed pulse (1500/1050 µs) → 150 ms coast/retract**; not physically tested |

The old `base_tray`, `base_deck`, split pan mounts, 200 g floor ballast plate,
ch9 carriage deploy, hinged wings, base drum, hip/belly-disc hardware and their
BOM/gallery/docs are removed from this revision. See `docs/DESIGN.md` for the
full mechanical description.

## CAD/source verification summary

`cad/verification.json` (from a full single-command `cad/build.py` run after
the last geometry edit) reports **`PASS_CAD_SOURCE_VERIFIED`, 0 failures**
with all targets true (including the new `hidden_hub_no_visible_base_deck`,
`no_floor_ballast_plate` and `hidden_hub_checks` targets):

- **24 unique printable bodies** valid single BRep solids, fit the
  220×220×250 bed; all exported STLs watertight with consistent winding.
- Static clearance closed/open part-part, ref-part and ref-ref pairs;
  tilt −10°/+20° and pan ±80° at closed/open poses; slide offsets
  0/13/26/39/52 mm with pin-in-slot and rail overlap; feed strokes 0/12/24 mm;
  shield bays; attachment features; twin BB channels — **0 failures**.
- **Hidden hub check:** hub/cap/turntable/shell/yoke contact heights and static
  overlaps; radial leg-root pilot probes, root clearance bores and ring
  material; four shell-lug screws into turntable lobes and four yoke-base
  counterbored screws into the platform pilots; five wall-mounted electronics
  envelopes vs hub/cap/pan/turntable/shell and each other (0 overlaps, 0.25 mm
  minimum z-clearance at PCA9685); petals hide the hub (≥26.25 mm radial gap).
- **MG996R pan stack in the hub** (datasheet-nominal, not a measurement of the
  purchased servo): overhead clamp bars, 4 ear pilots/back walls/ring
  material, 4× M3×8 + washer from below, straight-up 30-step insertion sweep
  with cap removed (zero hub interference), hub-cavity ear-tip clearance,
  no screw protrusion, 3× countersunk cap screws with pilot/back-wall probes
  and the 220° harness notch; tilt 4 ear pilots/datum faces/driver-access
  paths, spline bore/horn notch, tilt sweep; coupon slot/case/fit checks.
- Mass/COM/support stability (ballast-free) and cradle tilt-balance targets
  pass as CAD estimates. Full details and the explicit not-verified list are
  in `docs/MASS_REPORT.md`.

**Not verified:** no STL printed, no measured or powered hardware, no purchased
MG996R measurement, no servo bench calibration/endpoints, no flywheel
spin/pinch/guards test, no 6 mm BB feed or firing, no velocity/Joule claim,
camera FOV through slit, cable routing, electronics retention inside the hub,
S20 hardware fit, supplied MG996R horn bolt-pattern/spline coupling, or
firmware/software reconciliation. See `docs/OPEN_ISSUES.md`.

## Repository layout

- `cad/params.py` — current stationary/hidden-hub/lateral-slide/twin-pod
  parameters.
- `cad/parts_stationary.py` — shell, legs, petals, `tripod_hub`,
  `hub_bottom_cap`, turntable, lateral shields, pods, guards, cradle, yoke,
  cranks, coupons, camera mount.
- `cad/assembly.py`, `cad/refs.py` — placed world assembly and reference
  envelopes (2 MG996R with datasheet-nominal ear/horn envelopes, 4 SG90,
  4 motors, 4 flywheels, bearing/shaft, camera/LED, trim ballast, five
  wall-mounted electronics, no base ballast/tray).
- `cad/checks.py`, `cad/build.py`, `cad/gallery.py` — verification checks,
  STL/STEP export/report driver and CPU CAD gallery renderer.
- `cad/exports/stl/`, `cad/exports/step/` — exported current STL/STEP files.
  The obsolete base/tray/deck/pan-mount exports are deleted; current
  assemblies are `ovis1_stationary_assembly.step` and
  `ovis1_open_assembly.step`.
- `docs/` — design, reference, assembly, safety, wiring, calibration, printing,
  budget, issue gates, gallery, mass report and protocol/demo/judging notes.
- `hardware/wiring/`, `hardware/power/` — planning wiring table, generated
  schematic and power budget; **all unbuilt/unmeasured**.
- `firmware/ovis_sentry/` — ESP32 source, **uncompiled/unflashed and legacy**;
  preserve the legacy twin/gel layout switch and gel path.
- `software/` — host protocol/controller/dashboard/simulator/showcase; **legacy
  wing/deploy/mobility model retained as pre-existing work**, see caveat above.

## Gallery

Updated CAD renders in `docs/gallery/`:

- `reference_rear.png` — backside closed view matching the reference silhouette
- `hero.png` — open shields/pods, 3/4 rear view
- `open_front.png`, `front.png`, `side_right.png`, `rear_iso.png`, `top.png`
- `twin_pods.png`, `exploded.png` (hub → cap → legs/petals → turntable →
  yoke/cradle), `parts.png` (24 printable STL bodies)
- **Mechanism animation:** `mechanism_simulation.gif` / `.webp` / `.html` —
  closed → shields + barrel pods slide +52 mm/side → fully open → waist pan
  ±80° → close (`cad/mechanism_sim.py`)

All images are CPU software renders of CAD envelopes, **not photographs of a
physical build**. See `docs/GALLERY.md` for captions.

## Build/report commands (host only)

```bash
PYTHONPATH=cad:tools python3 cad/gallery.py --only reference_rear.png
PYTHONPATH=cad python3 cad/build.py            # full checks + exports (~12–15 min on phone)
PYTHONPATH=software python3 -m unittest discover -s software/tests
```

No mobile-base files remain in the main project. The standalone Vados snapshot
is published; do not treat it or this working tree as build-ready until the
physical and firmware gates above are closed.
