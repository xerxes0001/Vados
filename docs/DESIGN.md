# OVIS-1 stationary tripod design

> **Scope:** CAD/source planning revision only. No physical print, fit-up,
> servo measurement, wiring, power or launch has been tested. Projectiles are
> **6 mm plastic airsoft BBs only**; ANSI Z87.1/EN166 eye protection, a
> controlled backstop and wheel guards/enclosures are mandatory; never aim at
> people, eyes or pets; no metal/steel/glass BBs or other projectiles; no
> velocity or Joule claims. Excluded: rotary gel feeder (`586944f`) and all
> unrelated portal/stepper/tilt/gel work.

## 1. Reference-driven silhouette

OVIS-1 matches the supplied **backside reference**:
- low white egg/ovoid body on three black legs;
- three white elongated shield petals, one per leg, with the **rear petal
  centred at 270°**;
- no tall base drum or exposed mobile-base mechanism;
- two curved white side shields covering the side pod bays, now carried by
  **lateral T-rail slides** instead of hinges.

All printed parts are authored in the legacy body frame (shell Z130–300) and
placed in world coordinates with `P.BODY_Z_SHIFT = -60.0`; world floor is Z0
and the shell spans world Z70–240. Total height is **240 mm**.

## 2. Stand, tripod legs and petals

- **Low floor tray:** `base_tray` is a dark PETG disc r61 × 3.5 mm at world
  Z0–3.5 with three foot notches. It carries the steel ballast plate; it is not
  a tall drum and has no plug/seat.
- **Ballast:** steel plate Ø121 × 3.0 mm, CAD mass 200.6 g, resting on the tray.
  A captive 35.2 g trim ballast sits in the tilting cradle rear shelf to trim
  tilt balance.
- **Compact deck:** `base_deck` is Ø108 × 4 mm at world Z56–60, immediately
  under the pan servo stack. **PROVISIONAL:** its pan-mount interface and
  `pan_mount_left/right` use `PROVISIONAL TYPICAL_UNMEASURED` MG996R ear
  dimensions. Print `pan_mount_test_coupon` first; do **not** final-print
  `base_deck` or either pan mount until the real MG996R is measured and CAD is
  re-run.
- **Three tripod legs:** black PETG `leg_stationary` qty 3 at angles
  30°/150°/270°. Each has a local +X root under the deck/beam and reaches a
  rounded foot centred on r65 mm (Ø130 mm foot-centre circle); world Z0–56.
- **Three shield petals:** white PLA+ `petal` qty 3, lofted annular-sector
  shells, world Z1–87, mounted at 30°/150°/270°. The rear petal is centred at
  270°. Petal bbox is approximately `[-78.35, 78.35, -83.00, 65.18, 1, 87]` mm.
  Each petal has two inboard bosses with vertical M3 clearance holes at body
  Z87.5/112.5 mm; two integral bracket plates on the matching leg sit directly
  below with blind M3 pilots, clamped by **2× M3×8 vertical screws per petal**
  (6 total; 5 mm boss + 3 mm pilot engagement, 1.5 mm pilot back wall). The boss/bracket interface is modelled as face contact; the
  fastener hardware remains unverified (S20 gate).

## 3. Shell and service access

The white PLA+ shell is split into left/right halves along the X=0 seam. It is
a lofted ovoid, nominal 150 × 140 × 170 mm; finished world bbox width 131.79 mm,
depth 129.72 mm, height 170 mm, Z70–240. The loft is reduced locally by the
side pod bays and the front service aperture. Features:
- twin vertical front eye slits: camera on robot-right, WS2812 ring on
  robot-left; no front apron;
- side pod bays opening into the shell for stowed pods and rail travel;
- internal ring ribs and a rear service/cable seam;
- five internal seam lug pairs along the X=0 split (body Z170/200/230/260
  rear, Z278 front): the left lug has an M3 clearance hole and the right lug a
  blind M3 pilot, fastened by **5× M3×10** screws entering from the left
  interior. The lugs are modelled in the two shell halves; screw heads,
  thread retention and physical seam alignment remain bench checks;
- side shield panels cover the bays when closed and slide outboard with the
  pods; they are functional covers, **not** wheel guards.

## 4. Lateral shields and T-rail slide

There is **no hinge or wing mechanism**. Each side has a shield + barrel pod
module riding outboard on a fixed-cradle T-rail:

| Parameter | Value |
|---|---|
| Shield panels | White PLA+, world Z88–214, curved to shell offset 4.5 mm inner / 7.0 mm outer (2.5 mm thick) |
| Closed width | 164.87 mm overall (bbox ±82.44 mm) |
| Open width | 268.87 mm overall (bbox ±134.44 mm) |
| Travel | **52 mm per side** (`SHIELD_TRAVEL = 52.0`) |
| Fixed T-rail | X18–66 mm; pod shoe local X3–58 mm |
| Rail overlap | 40 mm closed / **11 mm open** (≥10 mm target) |
| Slide SG90s | One per side in fixed cradle shelves at X±60, Y−16.5 mm, body Z212–234.5; ch3/ch4 |
| Scotch-yoke | Crank radius 26 mm (`SHIELD_YOKE_RADIUS`), 180° rotation = 52 mm travel; pin Z238.3–244.8 engages pod-top slot plate Z237–241 |
| Slot plate | Trimmed to Y−45.5…−12.5 mm, slot Y−45.0…−14.0 mm, X pod_x±2.8 mm; stays inside shell bay Y≥−46 mm and clears shell through all slide offsets |
| Crank hub | Radius 5.5 mm at Y−16.5; clears moving feed SG90 case (min Y−10.1) by 0.9 mm |
| Pod module | One per side including shield L-arms; stowed bbox X3.0–71.59 mm, open bbox X55.0–123.59 mm; open pod body centre X±86 mm |
| Shield mounting | Two integral pod-module L-arms (beam from bottom/top wall to outboard flange, Y6±4 mm; screw axes body Z175/242.5 mm) with M3 clearance holes through 3.2 mm flanges, ending 0.3 mm from blind-pilot bosses on the shield inner face; **2× M3×8 per shield** (4 total), screwed from inboard before the guard cover |
| Guard-cover mounting | Four M3 clearance holes per cover aligned with blind M3 pilots in pod-module bosses/ribs; **4× M3×8 per pod** (8 total), screwed from outside |

The fixed cradle carries the T-rails, slide SG90 shelves and camera/tilt
supports. Cradle side buttresses are trimmed to world Z220 for slide/feed
clearance; camera arms and camera-mount bottoms are at world Z263.5 to clear
the feed-crank sweep. The sheet is CAD-planning geometry; the pin/slot and
crank poses were checked at slide offsets 0/13/26/39/52 mm with the final
vertical-axis rotation fix.

## 5. Twin 6 mm BB barrel pods

There are two separate pods, one per side:
- closed pod centres X = **±34 mm**; open centres X = **±86 mm** after the
  52 mm outboard slide.
- **Four 5 V brushed motors** and **four vertical flywheels** (two
  counter-rotating wheels per pod), wheels Ø26 × 9 mm planning envelope.
- Dry wheel gap **5.6 mm** vs 6.0 mm plastic BB (0.4 mm planned compression);
  wheel centres body Z189.2 / 220.8 mm (world Z129.2 / 160.8 mm; average body Z205 mm = tilt-axis height).
- Vertical BB guide channel half-X 3.3 mm, channel body Z201.7–208.3 mm (world
  Z141.7–148.3 mm); magazines body Y2.5–13.5 mm, Z208.3–252.0 mm; planned
  staging Y8 mm to the wheel nip.
- Removable `pod_guard_cover` per pod encloses the wheels on the rotating
  assembly; it is containment planning only and **not** a substitute for a
  controlled backstop and eye protection.
- The twin barrel check swept both BB channels against printed parts (except
  modeled pusher shoes) and non-flywheel refs: **0 failures**. Wheel balance,
  pinch force, rotation direction, containment, feed reliability and any
  velocity/Joule number are **UNRUN**.

## 6. Per-pod feed mechanism

- One SG90 per pod sits on top of each moving pod at local Y−4.0 mm
  (`POD_FEED_SERVO_Y`), body Z238–260.5 mm (case Y−10.1…+2.1 mm).
- Both feed SG90s are wired **in parallel on PCA9685 ch2** with the same
  planning pulse 1500 µs rest / 1050 µs push (preserved launch timing:
  **350 ms spin-up → 250 ms feed pulse → 150 ms coast/retract**).
- Crank radius 12 mm, pusher stroke **24 mm**; pusher shoe rides in the BB
  channel, top slot shifted to Y−18…−14 mm, X-local px−2.4…px+14.4 mm to track
  the pin through 0–24 mm stroke.
- Feed poses 0/12/24 mm: pusher/crank vs parts, refs and each other checked,
  0 failures. The earlier crank rotation-axis bug was fixed (vertical axis
  must use two points with the same X/Y, not `(cx, cy, 0)→(0,0,1)`).

## 7. Pan, tilt and camera

- **Pan:** MG996R ch0, ±80°, low stack above the compact deck; lazy-Susan
  turntable envelope; fixed base/legs/petals stay stationary.
- **Tilt:** MG996R ch1 plus one 608ZZ bearing and shaft; tilt axis at body
  Z205 (world Z145), range −10°…+20°. Tilt cradle group includes pods, shields,
  feed/slide servos, wheels, camera/LED and trim ballast: CAD mass 299.13 g,
  COM (Y,Z) = [7.24, 152.06] mm, **10.12 mm from tilt axis** (target ≤15 mm).
- **Camera mount:** bar body Z272–292 (world Z212–232) with side brackets
  lowered to body Z263.5 (world Z203.5); camera and WS2812 ring mounting holes
  modeled for eye height 282 mm body (world Z222). Camera FOV through the eye slits and cable routing are unverified.
- Closed/open tilt poses −10°/+20° and pan ±80° were checked; all pose groups
  had 0 CAD clearance failures.

## 8. Mass, balance and stability (CAD estimates)

| Quantity | CAD estimate |
|---|---:|
| Printed parts total | **265.1 g** (PLA+ 68.0 g, PETG 197.1 g) |
| Reference/hardware total | **569.8 g** |
| Total | **834.91 g** |
| COM (world XYZ) | `[0.39, 0.44, 84.02]` mm |
| Support triangle | foot centres r65 mm at 30°/150°/270° |
| COM margin inside support triangle | **32.06 mm** |
| Tilt cradle group | 299.13 g; COM YZ `[7.24, 152.06]` mm; 10.12 mm from tilt axis |
| Base steel ballast | 200.6 g; trim ballast 35.2 g |

These are **volume × density × planning factor estimates**, not slicer or
scale measurements. Print factors: shell/display 0.32, structural 0.48, TPU
pads 0.90. Weigh all printed parts and purchased hardware before powered tests.

## 9. Electrical architecture (planning only)

- **PCA9685 channel plan:** ch0 pan MG996R, ch1 tilt MG996R, ch2 two parallel
  feed SG90s, ch3 left slide SG90, ch4 right slide SG90; **ch9 deploy is
  reserved/unused**; ch5–8 are not populated in this stationary CAD design.
- **2-pole latching NC E-stop:** cuts both +5 V rails in hardware (pole A
  servo rail, pole B motor rail); logic stays powered from a separate USB
  charger so E-stop/fault telemetry remains available.
- **DPST-NO ARM relay:** coil from E-stop-switched servo rail via physical ARM
  switch; pole A NO gates +5 V to the feed SG90 pair only; pole B NO gates
  four-motor driver VM. Pan/tilt/slide servos stay on the E-stop servo rail.
- **FIRE:** physical GPIO42 pushbutton only (momentary NO to GND, 30 ms
  debounce, 100 nF); no network arm/fire path. GPIO47 motor PWM with 100 kΩ
  pulldown; GPIO38/39 are 10k/15k ARM/E-stop sense dividers; microSD slot must
  remain empty.
- Exact net list: `hardware/wiring/wiring_table.csv`; details in
  `docs/WIRING.md` and `hardware/wiring/wiring.md`. All power/current/thermal/
  fuse/relay ratings are planning assumptions, not measurements.

## 10. Legacy firmware/software mismatch gate

The stationary CAD intentionally removed the mobile base and ch9 carriage
deploy. The **pre-existing uncommitted firmware and host software were not
rewritten** in this CAD pass (to preserve unrelated gel/portal work and
pre-existing gel/twin-layout edits). They still contain:
- legacy wing-hinge/deploy state machine and ch9 deploy pulses;
- legacy mobility/hip/disc sequencer and `walk` protocol fields;
- older feed timing/interlock names.

Therefore, before any powered test:
1. measure the real MG996R and finalize/verify `base_deck` + pan mounts;
2. reconcile firmware channels: ch0/ch1 pan/tilt, ch2 parallel feed, ch3/ch4
   slide SG90s, **ch9 reserved/unused**; remove or disable legacy wing-hinge,
   deploy and mobility logic; preserve 350/250/150 ms launch timing and
   1500/1050 µs feed pulse;
3. update host software protocol/telemetry/tests to match the stationary CAD;
4. bench-calibrate all endpoints with horns/linkages disconnected and guards
   fitted; only then consider spin-up/firing tests under the safety scope.

## 11. Verification summary and explicit non-claims

`cad/verification.json` reports **PASS_CAD_SOURCE_VERIFIED, 0 failures**:
23 printable bodies valid single solids/bed-fit; STL watertight/winding; static
closed/open, tilt, pan, slide, feed, shield bay, attachment-feature, twin BB
channel and provisional pan-mount CAD checks pass. See `docs/MASS_REPORT.md` for the detailed matrix.

Not verified: physical print/fit/strength, purchased servo/motor/flywheel/
bearing/shaft dimensions or current, S20 hardware contents, E-stop/ARM hardware
cut, wiring continuity, firmware compilation/flashing, powered motion,
pinch/feed, containment, velocity/Joule output, camera FOV, cable routing,
gel-feeder exclusion boundary, and all physical launch/safety tests.
