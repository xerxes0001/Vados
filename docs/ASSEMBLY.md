# OVIS-1 stationary tripod assembly guide (planning)

> **Read `docs/SAFETY.md` first.** Nothing below has been physically built or
> tested. Projectiles are **6 mm plastic airsoft BBs only**; ANSI Z87.1/EN166
> eye protection, a controlled backstop and fixed wheel guards/enclosures are
> mandatory; never aim at people, eyes or pets; no metal/steel/glass BBs or
> other projectiles; no velocity or Joule claims.

## 0. Pre-print gates

1. **Print `fit_coupon` first** (90 × 70 × 8 mm) to check printer tolerances,
   the 608ZZ pocket, shaft bore, MG996R/SG90 gauge openings and M3/M2 holes.
2. **Do not final-print `tripod_hub`, `hub_bottom_cap`, `tilt_yoke`, `cradle`
   or other MG996R-interface parts yet.** The CAD uses the TowerPro
   **official-datasheet nominal** MG996R envelope (not a measurement of the
   supplied clone): case 40.9 × 20.0 × 37.0 mm, spline projection 5.7 mm,
   shaft offset 10.45 mm from case centre, ear span 54 × 20 mm, ear thickness
   2.6 mm, ear underside 26.8 mm above case bottom, and **4 × Ø4.0 mm ear
   holes at 50 mm (length) × 10 mm (width) spacing** (refs model open
   keyhole/U-slot channels to the ear tips). Clone drawings vary, and the
   official middle view is simplified. Caliper-measure the purchased MG996R
   (case, ears, holes, shaft, supplied horn/spline), update `cad/params.py`,
   re-run CAD, and print/fit `pan_mount_test_coupon` (28 × 62 × 4 mm, four
   rounded-square ±1 mm slots and a 0.3 mm per-side case opening on the same
   datasheet ear pattern) before final-printing these parts. The coupon does
   **not** verify ear thickness/underside height or horn/spline fit — measure
   those with calipers.
3. **S20 hardware contents, lengths, stock and prices are UNVERIFIED.** Check
   every M3/M2 screw, nut, washer, pin and retainer against CAD holes and the
   coupons before relying on the BOM allowance.
4. **Firmware/software are legacy and unreconciled.** Before any powered
   motion, disable/remove legacy hinge/deploy/mobility logic and map channels
   to ch0 pan, ch1 tilt, ch2 parallel feed, ch3/ch4 slide; **ch9 remains
   reserved/unused**. Do not connect ch9 to a servo.
5. Excluded: rotary gel feeder (`586944f`) and unrelated portal/stepper/tilt/
   gel work. No mobile base, drive drum, hip servos, belly disc, old tray/deck
   or test rig.

## 1. Printable parts (24 bodies: 21 installed bodies / 26 installed prints + 3 print-only/optional)

Sources: `cad/assembly.py` (`all_printable_parts()`), `cad/exports/stl/`,
`OVIS-1_STLs/`, `docs/MASS_REPORT.md`, `docs/gallery/parts.png`.

| Group | Parts and qty |
|---|---|
| Appearance | `shell_left` qty 1, `shell_right` qty 1, `shield_right` qty 1, `shield_left` qty 1 (distinct YZ mirror, installed), `petal` qty 3, `camera_mount` qty 1 |
| Hidden stand | `tripod_hub` qty 1 (HOLD), `hub_bottom_cap` qty 1 (HOLD), `leg_stationary` qty 3 |
| Structure | `turntable` qty 1, `tilt_yoke` qty 1 (HOLD), `cradle` qty 1 (HOLD) |
| Pods/slides | `pod_module_right` qty 1, `pod_module_left` qty 1 (installed mirror), `pod_guard_cover` qty 2 (one STL; print twice, mirror one for left), `pod_feed_pusher_right` qty 1, `pod_feed_pusher_left` qty 1, `pod_feed_crank_right` qty 1, `pod_feed_crank_left` qty 1, `slide_crank_right` qty 1, `slide_crank_left` qty 1 |
| Print-only/optional | `pan_mount_test_coupon` (test print 1), `fit_coupon` (test print 1), `foot_pad_stationary_optional` (optional qty 3 if used); qty 0 installed mass |

All five left-hand mirrored bodies (`shield_left`, `pod_module_left`,
`pod_feed_pusher_left`, `pod_feed_crank_left`, `slide_crank_left`) are
**installed qty 1** distinct STLs, not optional alternates. Print masses are
estimates only.

## 2. Hidden hub, pan servo, bottom cap, legs and petals

There is **no floor tray, no base deck, no split pan mount and no steel floor
ballast plate**. The fixed `tripod_hub` encloses the vertical pan MG996R and
the five wall-mounted electronics; the flush `hub_bottom_cap` closes it at the
floor; the three legs bolt radially to the hub pads; the petals hide the hub.

1. **Legs first (bench):** bolt the three black PETG `leg_stationary` prints
   at **30°/150°/270°** to the hub's three radial pads (pad face r45, body
   Z84–110) with **2× M3×10 per leg** (6 total) entering radially from
   outside through the 5.4 mm leg roots into the blind r45→r40.0 hub pilots:
   4.6 mm engagement, 0.4 mm tip clear, 0.7 mm back wall. Each leg reaches a
   rounded foot centred on r65 mm (Ø130 mm circle), world Z0–56. Dry-fit all
   three feet on a flat surface; optional 2 mm TPU foot pads sit under the
   feet. Do not over-tighten self-threading screws into PETG.
2. **Pan MG996R (ch0) insertion** — only after caliper measurement and coupon
   fit:
   - Leave `hub_bottom_cap` off. Drop the **vertical MG996R straight up** in
     its final orientation through the open hub bottom (cavity Ø79) until its
     two ears touch the undersides of the integral **overhead clamp bars**
     (body Z109.9 / **world Z49.9**). There are no lower lands; the CAD
     30-step straight-up insertion sweep has zero hub interference.
   - Shaft axis on the hub Z axis, case centre offset to **Y−10.45 mm** (case
     body Y−30.45…+9.55, body Z80.5–117.5 / **world Z20.5–57.5**; ear slab
     world **Z47.3–49.9**). The front bar (+Y) has the central radial rib;
     the rear chord bar is at −Y, so orientation is keyed: the front ear
     (with Y+14.55 holes) sits under the ribbed front bar.
   - Confirm the four ear holes align with the blind bar pilots (X±5;
     Y+14.55/−35.45 mm) and the horn/rib passes the r12.5 clearance notch.
   - Fasten from **below** with **4× M3×8 pan-head self-tapping screws + one
     0.5 mm washer each** through the ear into the 5.4 mm blind bar pilots:
     grip 3.1 mm, engagement 4.9 mm, tip clear 0.5 mm, bar top wall 0.6 mm.
     No nuts or split mount parts. Verify the washer/head envelope does not
     touch the hub pads (CAD ear-tip/washer check passed).
   - Route the pan servo lead out through the **220° harness notch**.
3. **Bottom cap:** attach `hub_bottom_cap` (r43 × 3 mm, world **Z0–3**) to
   the hub bottom with **3× M3×8 countersunk screws** from below at
   **30°/150°/300°** on r38 into the internal bosses: Ø6 × 1.65 mm csk leaves
   1.35 mm cap material under the flush head; 5.0 mm engagement, 1.5 mm tip
   clear, 2.5 mm back wall. Align the **220° notch** with the hub wall notch
   so the harness exits cleanly without pinching. The cap rim is the floor
   contact ring; check it sits flat with all three feet.
4. **Electronics (bench, envelopes only):** five board envelopes fit against
   the inside hub wall around the pan servo, 0.25 mm clear of the cap top and
   top ring: PCA9685 at −8°, ESP32-S3 CAM at 188°, dual flywheel motor driver
   at 90°, buck 5V/3V3 at 60°, 74AHCT125 at 120°. Mounting method (VHB tape,
   zip ties or small printed brackets), insulation and wire routing are
   **unmodelled bench items**; keep the pan case/ears/washer swing clear and
   check leads do not foul the pan rotation before closing.
5. **Petals:** fit the three white PLA+ `petal` shells at 30°/150°/270°, world
   Z1–87, covering the legs and hiding the hub. The **rear petal must be
   centred at 270°** (matches the backside reference). Each petal clamps to
   its leg with **2× M3×8 vertical screws per petal** (6 total) from above
   through the two petal bosses into blind M3 pilots in the integral leg
   bracket plates directly underneath (boss/bracket faces touch; 5 mm boss +
   3 mm pilot engagement, 1.5 mm pilot back wall). Verify the petal inner
   screen clears the hub pads through assembly (CAD radial gaps 34.4 mm at
   hub bottom / 26.25 mm at hub top) and that each petal sits as a single
   clean shell.

## 3. Turntable and shell

1. **Turntable:** PETG `turntable` — elliptical plate rx47.8 × ry43.8, body
   Z128–130 / **world Z68–70** — bears on the hub top ring at body Z128. Its
   central boss r14.5 drops into the r15.6 hub ring hole and its r12.5 horn
   pocket (ceiling body Z123.5 / world Z63.5) fits the pan horn. Couple the
   pan horn/spline to this pocket per the supplied horn (nominal Ø24 × 3.5 mm
   disc envelope + planning Ø4.8 centre hole; **bolt pattern/spline coupling
   not modelled — verify physically**). Check turntable rotation ±80° by hand
   before fitting the shell; no tray/deck remains below it.
2. **Shell halves:** `shell_left`/`shell_right` are nominal 150 × 140 × 170 mm,
   world Z70–240, with twin front eye slits (camera robot-right, LED
   robot-left), side pod bays and a front service aperture; there is **no
   front apron**. Close the X=0 seam with **5× M3×10** screws entering from
   the left interior through the left-hand clearance lug into the blind
   right-hand pilot (body Z170/200/230/260 rear, Z278 front).
3. **Shell-to-turntable lugs:** four internal bottom lugs on the shell
   (body Z133.5–136.5, 3.0 mm thick, at 15°/165°/195°/345°) sit on the four
   turntable outer lobes (r38–44.7). Fasten from above/inside with **4× M3×6
   pan-head** through the lugs into the 4.8 mm blind lobe pilots: 3.0 mm grip,
   3.0 mm engagement, 1.8 mm tip clear, 0.7 mm back wall. The screw heads at
   r42.7 sit outside the r39 tilt-yoke base (checked), so fit the shell
   screws before or after the yoke without interference. Verify screw-head
   clearance, thread retention and seam alignment on the printed halves. Keep
   shell seam/harness service loops clear of the tilt yoke and rotating cradle.
4. Do not fit the old front apron or hinge/wing parts; they do not exist in
   this revision.

## 4. Tilt yoke, MG996R clamp, cradle and camera mount

1. **Tilt MG996R (ch1)** geometry is the official-datasheet nominal envelope
   and must be checked against the purchased servo before final assembly:
   - Case X−18.0…+19.0 mm (+0.5 mm shift so both case faces have 0.5 mm gaps
     to the cradle pivots), Y±10 mm, body Z195.0–235.9 / world Z135.0–175.9.
   - Spline along +X on the tilt axis **body Z205 / world Z145**, from
     X19.0 to X24.7 (5.7 mm projection); ear flange slab X8.8–11.4 mm with
     tabs at body Z188.45–195.0 and 235.9–242.45 (world 128.45–135.0 and
     175.9–182.45); ear holes at Y±5 mm and body Z190.45 / 240.45 mm.
   - **Yoke base on the turntable:** `tilt_yoke` base r39, body Z133.5–137.5
     (world Z73.5–77.5), bolts to the turntable raised platform with **4×
     M3×6 pan-head** at r32, 45°/135°/225°/315°, seated in **Ø6.2 × 2.0 mm
     counterbores** (2.0 mm clamp) into the 4.8 mm blind platform pilots:
     4.0 mm engagement, 0.8 mm tip clear, 0.7 mm back wall.
   - **608ZZ bearing/stub shaft (left):** the fixed yoke boss is X−27…−20
     (boss Ø28, 608ZZ pocket Ø22.15), sitting 0.5 mm inboard of the left pod
     inner wall X−27.5 so the left pod is a pure mirror with no notch. The
     8 mm stub shaft passes through the bearing and into the left cradle
     pivot plate (X−19.7…−18.5, Ø8.6 hole, 0.4 mm axial clearance to the boss).
   - **Right pivot/horn:** right cradle pivot plate X19.5–22.0 mm has a Ø7
     spline clearance bore and supports the supplied horn on its outer face;
     the horn envelope is modelled as a nominal Ø24 × 3.5 mm disc at
     X22.1–25.6 (0.1 mm gap to the plate). A radial notch (r12.3, 0.3 mm
     clearance) in the right slide-servo shelf clears the horn. **The supplied
     horn bolt pattern/spline coupling is not modelled** — verify it before
     running.
   - **Ear clamping:** both the lower and upper clamp blocks sit on the −X
     side of the single ear plane, with the datum faces at X=8.7 (0.1 mm gap
     to ear face X=8.8), so all four **M3×10 pan-head self-threading screws**
     enter from +X with a **0.5 mm washer** under each head, clamp the
     2.6 mm ear, cross the 0.1 mm gap, and engage blind Ø2.6 × **8.0 mm**
     pilots (grip 3.2 mm, engagement 6.8 mm, **1.2 mm tip clearance**;
     upper block X0–8.7, Z236–244.5, Y±15 leaves a **0.7 mm** back wall).
     Lower pilots are in the platform; upper pilots are in the upper block.
     Do not over-tighten self-threading screws into PETG.
   - **Driver access:** lower ear screw lines pass through Ø6 holes in the
     right pivot plate at Y±5, body Z190.45; the Y=+5 upper line passes
     through a Ø5.5 hole in the widened right camera strut (Y to 9.0) at
     body Z240.45. Check these paths with the actual driver bit.
2. Fit the tilt assembly on the `tilt_yoke` pedestal/turntable. Check the
   captive steel trim-ballast pocket at the rear cradle shelf (35.2 g
   planning) and secure the trim weight before motion. Tilt axis is body Z205
   (world Z145), range −10°…+20°. The cradle rear beam has a 45° × 3 mm
   lower-rear chamfer to clear the raised yoke base top (body Z137.5) at
   +20° (CAD tilt sweep 0 overlap; sub-mm planning margin, not measured); confirm no rub by hand through the full tilt range.
3. Mount the fixed `cradle` on the tilt group. Confirm the T-rails (X18–66
   mm) and slide-servo shelves are clear and the cradle buttresses top out at
   world Z220. Camera arms/camera-mount interfaces are above the feed-crank
   sweep. The cradle also carries the tilt-group pivot plates, slide shelves,
   ballast shelves and camera supports.
4. Fit the `camera_mount` bar with OV2640 module on robot-right and WS2812
   ring on robot-left at eye height. Route camera FPC/LED harness away from
   tilt/pan/slide pinch points; service loop and FOV through the slits remain
   bench checks.
5. Check tilt manually through −10°/0°/+20° with no wiring snagged; do not
   power until firmware reconciliation and unloaded bench checks are done.

## 5. Lateral shields, rails and pod modules

There are **no hinges**. Each side shield + barrel pod rides outboard on a
fixed-cradle T-rail:

1. Dry-fit `pod_module_right`/`_left` shoes on the cradle T-rails through
   **0–52 mm travel per side**. Stowed, the pod sits at X±34 mm; fully outboard
   the pod centre is X±86 mm. Check both pods slide fully outboard without
   binding and retain the shoes/keepers against dropping. Open rail overlap
   is 11 mm (closed 42.5 mm).
2. Fit each white curved shield to its pod module using the two integral pod
   L-arms (beams to 3.2 mm outboard flanges; screw axes body Z175/242.5 mm)
   and **2× M3×8 inboard screws per shield** through the flange clearance
   holes into the blind pilots in the shield inner-face bosses (4 total;
   0.3 mm modelled flange-to-boss clearance). Fit these screws before the
   guard cover is installed. It covers the side bay when closed (world
   Z88–214; closed overall width 164.87 mm; open 268.87 mm). Ensure the shield
   clears the shell and petal edges through the full stroke.
3. Fit the two slide SG90s (ch3 left, ch4 right) in the fixed cradle shelves
   at axes X±60, Y−16.5 mm, body Z212–234.5. Attach the `slide_crank` arms and
   pin into the pod-top Scotch-yoke slot plate (body Z237–241; Y-elongated slot
   X-local px±2.8 mm, Y−45.0…−14.0 mm; pin Z238.3–244.8 mm) — see
   `docs/DESIGN.md` for the exact slot geometry. Verify the pin travels from
   X±34 to X±86 mm with clearance and does not bind in the slot or hit the
   moving feed SG90 case.
4. Fit the `pod_guard_cover` over each pod's flywheel bay with **4× M3×8
   screws per cover** (8 total) from outside into the aligned blind pilots in
   the pod-module pads/ribs. The guard is a planning cover; verify physical
   containment, screw-head clearance and thread retention before any spin-up.
   Remove guards/wheels before first servo motion as directed below.

## 6. Twin pods, flywheels, sliding magazine gate and feed mechanism

1. Install two 5 V brushed motors per pod (upper/lower counter-rotating pairs,
   four motors total) and four Ø26 × 9 mm flywheels. Planning dry gap 5.6 mm
   across each pod's wheel rims for 6.0 mm plastic BBs (0.4 mm planned
   compression). Keep wheels removed until electrical spin direction/balance is
   bench-verified; verify motor shaft hubs/collets and guard clearance.
2. **Magazine/gate:** each pod has a vertical open-top loading tower
   (body Z208.3–252, bore X±3.3 around pod X, Y4.7–11.3 mm) whose top wall is
   opened over the bore so BBs can drop in. The feed pusher integrates a thin
   **sliding gate blade** (body Z206.4–207.5, below the upper flywheel minimum
   Z207.8) with a **Ø6.2 mm gate hole** aligned with the bore at feed rest;
   after **0.3 mm** of push stroke the blade blocks the bore so the next BB
   cannot drop into the channel until the pusher is home again. The blade
   slides in the pod track (rear guide tunnel Z205.0–206.2) and is joined to
   the pusher's high outboard arm via the vertical bridge inside the bore.
   Check the gate blade/track for flash and free sliding travel before
   loading BBs; the gate has no spring or separate servo.
3. Fit one feed SG90 per pod (both wired in parallel on PCA9685 ch2) at local
   Y−4 mm, body Z238–260.5 mm. Fit the per-pod crank (radius 12 mm) and
   pusher (`pod_feed_pusher_right`/`_left`) so the shoe sits in the BB guide
   channel and the pin tracks the pusher top slot (top plate Z268–271,
   X-local px−2.4…px+14.4 mm, Y−18.2…−13.8 mm) through the 24 mm stroke.
   Verify full stroke 0–12–24 mm by hand with no crank collision against
   camera arms/mounts or pod/slot plate, and confirm the gate opens only at
   rest and blocks during the push stroke.
4. Load **only 6 mm plastic airsoft BBs** after all dry checks. Gravity
   magazines and vertical channels are planning geometry; feed reliability,
   wheel pinch, containment and firing are UNRUN. Keep a controlled backstop,
   eye protection and wheel guards in place for any live test.

## 7. Electrical wiring and first-power checks

Follow `hardware/wiring/wiring_table.csv`, `docs/WIRING.md` and the generated
schematic. Summary:
- Separate external supplies: 5 V 5 A servo rail, 5 V ≥10 A motor rail, USB
  logic (all unmeasured planning values).
- 2-pole latching NC E-stop cuts both +5 V rails in hardware. DPST-NO ARM
  relay gates only shared feed SG90 +5 V (pole A) and four-motor driver VM
  (pole B). Pan/tilt/slide servos are on the E-stop servo rail.
- PCA9685 channels: ch0 pan, ch1 tilt, ch2 two parallel feed SG90s, ch3/ch4
  slide SG90s; **ch9 reserved/unused**. GPIO1/2 I2C; GPIO41 LED via 74AHCT125;
  GPIO42 physical FIRE to GND; GPIO47 PWM with 100 kΩ pulldown; GPIO38/39
  10k/15k ARM/E-stop sense. Keep microSD slot EMPTY.
- **Electronics placement:** five wall-mounted envelopes inside the fixed hub
  (PCA9685 at −8°, ESP32-S3 CAM at 188°, dual motor driver at 90°, buck
  5V/3V3 at 60°, 74AHCT125 at 120°), 0.25 mm below/above cap/top ring, harness
  exiting through the 220° notch. Retention method, insulation and strain
  relief are bench items; verify leads clear the rotating turntable, pan
  servo/washers and leg roots.
- Verify continuity/polarity, divider voltages, E-stop/ARM cuts and PWM=0 off
  with a current-limited supply and **no servos/motors connected**, then with
  horns/links/wheels removed. Do not power from the legacy firmware until it is
  reconciled to this channel map (see `docs/DESIGN.md` §10).

## 8. Mechanical checks before any live test

- With the cap off and servo loose, re-check straight-up pan-servo insertion
  and ear-to-clamp-bar contact; then fit the 4 ear screws/washers and the cap
  (3 countersunk screws). Confirm the cap is flush/flat on the floor and all
  three feet contact together.
- Dry-cycle pan ±80° and tilt −10°/+20° with servo horns free/current-limited;
  confirm no shell/yoke/cradle/wire collision and no electronics lead rub
  inside the hub; confirm the harness moves freely through the 220° notch.
- Slide shields/pods 0→52 mm slowly; confirm 11 mm open T-rail overlap, pin
  engagement, no shield/shell/petal/frame rub, and that both pods reach
  fully-outboard position.
- Feed stroke 0→24 mm both pods in parallel; verify pusher clearance, sliding
  gate open-at-rest/blocked-on-push behavior, and return; no BBs loaded
  initially.
- Verify captive trim-ballast retention, **ballast-free COM/support stability**
  and cradle trim balance with actual hardware; the CAD COM/mass numbers
  (30.1 mm inside the support triangle, no floor ballast) are only planning
  estimates.
- Verify wheel guards/containment, backstop, eye protection and firing zone
  before any spin-up. Stop immediately on fault/E-stop; never bypass interlocks.

## 9. Still to verify / do not rush

Print fit and layer strength, real MG996R dimensions/coupon fit and all servo
endpoints, S20 hardware contents, electronics retention/harness inside the
hub, E-stop/relay/fuse DC cuts, four-motor current/thermal, wheel
balance/counter-rotation/pinch, 6 mm BB feeding, sliding gate repeatability,
guard containment, camera FOV/harness, firmware/software reconciliation, and
any launch/velocity measurement remain **UNRUN**. See `docs/OPEN_ISSUES.md`.
