# OVIS-1 stationary tripod assembly guide (planning)

> **Read `docs/SAFETY.md` first.** Nothing below has been physically built or
> tested. Projectiles are **6 mm plastic airsoft BBs only**; ANSI Z87.1/EN166
> eye protection, a controlled backstop and fixed wheel guards/enclosures are
> mandatory; never aim at people, eyes or pets; no metal/steel/glass BBs or
> other projectiles; no velocity or Joule claims.

## 0. Pre-print gates

1. **Print `fit_coupon` first** to check printer tolerances/dimensions.
2. **Do not final-print `base_deck`, `pan_mount_left` or `pan_mount_right`**
   until the real MG996R is measured and `params.py`/CAD are re-run.
   Current ear values are `PROVISIONAL TYPICAL_UNMEASURED`. Print
   `pan_mount_test_coupon` and check the purchased servo ears/holes first.
3. **S20 hardware contents, lengths, stock and prices are UNVERIFIED.** Check
   every M2/M3 screw, washer, pin and retainer against CAD holes and the coupon
   before relying on the BOM allowance.
4. **Firmware/software are legacy and unreconciled** (pre-existing uncommitted
   code). Before any powered motion, disable/remove legacy hinge/deploy/mobility
   logic and map channels to ch0 pan, ch1 tilt, ch2 parallel feed, ch3/ch4
   slide; **ch9 remains reserved/unused**. Do not connect ch9 to a servo.
5. Excluded: rotary gel feeder (`586944f`) and unrelated portal/stepper/tilt/
   gel work. No mobile base, drive drum, hip servos, belly disc or test rig.

## 1. Printable parts (26 STL bodies; 23 installed bodies / 28 placed parts)

Sources: `cad/assembly.py` (`all_printable_parts()`), `cad/exports/stl/`,
`OVIS-1_STLs/README.txt`, `docs/PRINTING.md`.

| Group | Parts and qty |
|---|---|
| Appearance | `shell_left`, `shell_right`; `shield_right`, `shield_left` qty 1 each; `petal` qty 3; `camera_mount` |
| Stand | `base_tray`, `base_deck` (provisional), `pan_mount_left`, `pan_mount_right` (provisional), `pan_mount_test_coupon` (print-only), `leg_stationary` qty 3, optional `foot_pad_stationary_optional` |
| Structure | `turntable`, `tilt_yoke`, `cradle` |
| Pods/slides | `pod_module_right`, `pod_module_left` qty 1 each; `pod_guard_cover` qty 2 (one STL, mirror one); `pod_feed_pusher_right`/`_left` qty 1 each; `pod_feed_crank_right`/`_left` qty 1 each; `slide_crank_right`/`_left` qty 1 each |
| Test | `fit_coupon` (print-only) |

`shield_left`, `pod_module_left`, `pod_feed_pusher_left`, `pod_feed_crank_left`
and `slide_crank_left` are separate YZ-mirrored installed bodies with **qty 1**
each — do not also print a mirrored copy of the right-hand STL. The three
print-only/optional bodies (`pan_mount_test_coupon`, `fit_coupon`,
`foot_pad_stationary_optional`) have qty 0 and are excluded from installed
mass. Print masses are estimates only.

## 2. Stand, ballast and tripod

1. Place the **200.6 g steel ballast plate** on the low `base_tray` (r61 ×
   3.5 mm, world Z0–3.5) with the three foot notches aligned to 30°/150°/270°.
   Retain it against sliding/falling; do not substitute a tall drum or heavy
   loose weights.
2. Fit the three black PETG `leg_stationary` prints at **30°/150°/270°**,
   roots under the deck/beam, rounded feet on the r65 mm circle. Dry-fit all
   three feet on a flat surface; optional 2 mm TPU foot pads sit under the feet.
3. Assemble `base_deck` (Ø108 × 4 mm, world Z56–60) and the provisional
   `pan_mount_left/right` only after measuring the real MG996R. Verify the
   MG996R ear slots and M3 fasteners (planning tally within S20: 4× M3×12
   machine screws + 4× M3 nuts + 8× M3 washers for ears; 4× M3×8
   self-tapping/pan-head screws for mounts to deck r32 pilots) and confirm the
   servo case can be inserted without forcing or cracking the deck.
4. Fit the pan MG996R on ch0 with its horn/shaft free, then the lazy-Susan
   turntable envelope. Keep pan/servo leads clear of the tray and legs.

## 3. Shell and leg shield petals

1. Dry-fit `shell_left`/`shell_right` on the tilt/pan stack. The shell is
   nominal 150 × 140 × 170 mm, world Z70–240, with twin front eye slits
   (camera robot-right, LED robot-left), side pod bays and a front service
   aperture; there is **no front apron**.
2. Fit the three white PLA+ `petal` shells at 30°/150°/270°, world Z1–87,
   covering the upper leg roots. The **rear petal must be centred at 270°**
   (matches the backside reference). Each petal clamps to its leg with
   **2× M3×8 vertical screws per petal** (6 total) from above through the
   two petal bosses into blind M3 pilots in the integral leg bracket plates
   directly underneath (boss/bracket faces touch; 5 mm boss + 3 mm pilot
   engagement, 1.5 mm pilot back wall). Clean the pilots and verify
   thread retention and screw-head clearance before final assembly. Verify no
   rub against leg or tray through assembly and that each petal sits as a
   single clean shell.
3. Close the X=0 seam with **5× M3×10** screws entering from the left
   interior through the left-hand clearance lug into the blind right-hand
   pilot (body Z170/200/230/260 rear, Z278 front). The lugs/pilots are now
   modelled in the two shell halves; verify screw-head clearance, thread
   retention and seam alignment on the printed halves. Keep shell seam/harness
   service loops clear of the tilt yoke and rotating cradle.
4. Do not fit the old front apron or hinge/wing parts; they do not exist in
   this revision.

## 4. Tilt yoke, cradle and camera mount

1. Fit the tilt MG996R (ch1), one 608ZZ bearing and shaft into the `tilt_yoke`
   / `turntable` assembly. Tilt axis is body Z205 (world Z145), range
   −10°…+20°. Check the additive steel trim-ballast pocket at the rear cradle
   shelf (35.2 g planning) and secure the trim weight before motion.
2. Mount the fixed `cradle` on the tilt group. Confirm the T-rails (X18–66
   mm) and slide-servo shelves are clear and the cradle buttresses top out at
   world Z220. Camera arms/camera-mount interface end at world Z203.5; do not
   file them into the feed-crank sweep.
3. Fit the `camera_mount` bar (body Z272–292 / world Z212–232) with OV2640
   module on robot-right and WS2812 ring on robot-left at eye height body Z282.
   Route camera FPC/LED harness away from tilt/pan/slide pinch points; service
   loop and FOV through the slits remain bench checks.
4. Check tilt manually through −10°/0°/+20° with no wiring snagged; do not
   power until firmware reconciliation and unloaded bench checks are done.

## 5. Lateral shields, rails and pod modules

There are **no hinges**. Each side shield + barrel pod rides outboard on a
fixed-cradle T-rail:

1. Dry-fit `pod_module_right`/`_left` shoes on the cradle T-rails through
   **0–52 mm travel per side**. Stowed, the pod sits at X±34 mm; fully outboard
   the pod centre is X±86 mm. Check both pods slide fully outboard without
   binding and retain the shoes/keepers against dropping. Open rail overlap
   is 11 mm (closed 40 mm).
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
   pin into the pod-top slot plate (slot Y−45.0…−14.0 mm, X pod_x±2.8 mm;
   pin Z238.3–244.8 mm). Verify the pin travels from X±34 to X±86 mm with
   clearance and does not bind in the slot or hit the moving feed SG90 case.
4. Fit the `pod_guard_cover` over each pod's flywheel bay with **4× M3×8
   screws per cover** (8 total) from outside into the aligned blind pilots in
   the pod-module pads/ribs. The guard is a planning cover; verify physical
   containment, screw-head clearance and thread retention before any spin-up.
   Remove guards/wheels before first servo motion as directed below.

## 6. Twin pods, flywheels and feed mechanism

1. Install two 5 V brushed motors per pod (upper/lower counter-rotating pairs,
   four motors total) and four Ø26 × 9 mm flywheels. Planning dry gap 5.6 mm
   across each pod's wheel rims for 6.0 mm plastic BBs (0.4 mm planned
   compression). Keep wheels removed until electrical spin direction/balance is
   bench-verified; verify motor shaft hubs/collets and guard clearance.
2. Fit one feed SG90 per pod (both wired in parallel on ch2) at local Y−4 mm,
   body Z238–260.5 mm. Fit the per-pod crank (radius 12 mm) and pusher
   (`pod_feed_pusher_right`/`_left`) so the shoe sits in the BB guide channel
   and the pin tracks the pusher top slot (Y−18…−14 mm local, X-local
   px−2.4…px+14.4 mm) through the 24 mm stroke. Verify full stroke 0–12–24 mm
   by hand with no crank collision against camera arms or pod/slot plate.
3. Load **only 6 mm plastic airsoft BBs** after all dry checks. Gravity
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
- Verify continuity/polarity, divider voltages, E-stop/ARM cuts and PWM=0 off
  with a current-limited supply and **no servos/motors connected**, then with
  horns/links/wheels removed. Do not power from the legacy firmware until it is
  reconciled to this channel map (see `docs/DESIGN.md` §10).

## 8. Mechanical checks before any live test

- Dry-cycle pan ±80° and tilt −10°/+20° with servo horns free/current-limited;
  confirm no shell/yoke/cradle/wire collision.
- Slide shields/pods 0→52 mm slowly; confirm 11 mm open T-rail overlap, pin
  engagement, no shield/shell/petal/frame rub, and that both pods reach
  fully-outboard position.
- Feed stroke 0→24 mm both pods in parallel; verify pusher clearance and return;
  no BBs loaded initially.
- Verify ballast retention, COM/support stability and cradle trim balance with
  actual hardware; the CAD COM/mass numbers are only planning estimates.
- Verify wheel guards/containment, backstop, eye protection and firing zone
  before any spin-up. Stop immediately on fault/E-stop; never bypass interlocks.

## 9. Still to verify / do not rush

Print fit and layer strength, real MG996R dimensions and all servo endpoints,
S20 hardware contents, E-stop/relay/fuse DC cuts, four-motor current/thermal,
wheel balance/counter-rotation/pinch, 6 mm BB feeding, guard containment,
camera FOV/harness, firmware/software reconciliation, and any launch/velocity
measurement remain **UNRUN**. See `docs/OPEN_ISSUES.md`.
