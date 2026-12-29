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
- no tall base drum, no exposed floor tray, flat deck or pan block, and no
  mobile-base mechanism; the compact tripod hub is hidden behind the petals;
- two curved white side shields covering the side pod bays, now carried by
  **lateral T-rail slides** instead of hinges.

All printed parts are authored in the legacy body frame (shell Z130–300) and
placed in world coordinates with `P.BODY_Z_SHIFT = -60.0`; world floor is Z0
and the shell spans world Z70–240. Total height is **240 mm**.

## 2. Hidden hub base, pan servo, tripod legs and petals

The powered MG996R waist pan is retained, but it lives inside a compact fixed
hub that is hidden behind the three shield petals.

- **Fixed `tripod_hub`:** black/dark PETG, Ø86 mm (r43), 3.5 mm wall (cavity
  Ø79, inner r39.5), world **Z3–68** (body Z63–128). It carries:
  - a **top bearing ring** body Z125.5–128 (2.5 mm thick) with an r15.6 centre
    hole; the rotating turntable plate bears on its top face at body Z128;
  - three integral radial **leg-mounting pads** at 30°/150°/270° (r39.3–45,
    body Z84–110, local Y ±10), each with two blind M3 pilots from the r45
    face inward to r40.0 (5.0 mm deep, 0.7 mm back wall);
  - integral **overhead ear clamp bars** (see §7);
  - three internal **cap-screw bosses** (r4, body Z63–72) and a 220° harness
    exit notch through the wall bottom (body Z63–66).
- **Hub bottom cap:** PETG `hub_bottom_cap`, r43 × 3 mm, world **Z0–3**,
  sits flush on the floor as the bottom contact and closes the hub. It is
  fastened from below with **3× M3×8 countersunk screws** at 30°/150°/300° on
  r38 (Ø6 mm × 1.65 mm countersink leaves 1.35 mm cap material under the
  head). Screws engage 5.0 mm into the 6.5 mm blind bosses (1.5 mm tip clear,
  2.5 mm back wall). A matching **220° harness notch** (radial r33–43,
  half-width 4 mm) is cut through the wall bottom and cap rim. The 30°
  position was chosen to avoid the pan rear ear path, the ESP32 at 188° and
  the PCA9685 at −8°.
- **No floor ballast plate:** the old 200.6 g steel floor plate, `base_tray`,
  `base_deck` and split `pan_mount_left/right` are removed. Only the captive
  35.2 g trim ballast on the tilting cradle rear shelf remains for tilt
  balance; static stability is recomputed ballast-free (§8).
- **Three tripod legs:** black PETG `leg_stationary` qty 3 at angles
  30°/150°/270°. Each 5.4 mm root (r45–50.4, body Z84–110) bolts radially to a
  hub pad with **2× M3×10** through root clearance bores (cut after the beam
  union so the angled leg beam cannot block them): 4.6 mm engagement, 0.4 mm
  tip clear, 0.7 mm back wall. Each leg reaches a rounded foot centred on
  r65 mm (Ø130 mm foot-centre circle); world Z0–56.
- **Three shield petals:** white PLA+ `petal` qty 3, lofted annular-sector
  shells, world Z1–87, mounted at 30°/150°/270°. The rear petal is centred at
  270°. Each petal has two inboard bosses with vertical M3 clearance holes at
  body Z87.5/112.5 mm; two integral bracket plates on the matching leg sit
  directly below with blind M3 pilots, clamped by **2× M3×8 vertical screws
  per petal** (6 total; 5 mm boss + 3 mm pilot engagement, 1.5 mm pilot back
  wall). The boss/bracket interface is modelled as face contact; the fastener
  hardware remains unverified (S20 gate). The petal inner screen is r79.4 at
  the hub bottom and r71.25 at the hub top, leaving **34.4 mm / 26.25 mm**
  radial gaps to the r45 leg-pad face, so the hub, cap and pan are not visible
  as a protruding base from the side/rear.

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
  interior;
- **four internal bottom lugs** at 15°/165°/195°/345° (body Z133.5–136.5,
  3.0 mm thick, r41–43.2-ish ring sector matching the turntable lobes) that
  bolt the rotating shell to the turntable lobes with **4× M3×6 pan-head**
  from above (3.0 mm lug grip, 3.0 mm engagement in 4.8 mm blind lobe pilots,
  1.8 mm tip clear, 0.7 mm back wall);
- side shield panels cover the bays when closed and slide outboard with the
  pods; they are functional covers, **not** wheel guards.

The seam-lug screw heads, thread retention and physical seam alignment remain
bench checks.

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
| Rail overlap | 42.5 mm closed / **11 mm open** (≥10 mm target) |
| Slide SG90s | One per side in fixed cradle shelves at X±60, Y−16.5 mm, body Z212–234.5; ch3/ch4 |
| Scotch-yoke | Crank radius 26 mm (`SHIELD_YOKE_RADIUS`), 180° rotation = 52 mm travel; pin Z238.3–244.8 engages pod-top slot plate Z237–241 |
| Slot plate | Trimmed to Y−45.5…−12.5 mm, slot Y−45.0…−14.0 mm, X pod_x±2.8 mm; stays inside shell bay Y≥−46 mm and clears shell through all slide offsets |
| Crank hub | Radius 5.5 mm at Y−16.5; clears moving feed SG90 case (min Y−10.1) by 0.9 mm |
| Pod module | One per side including shield L-arms; stowed bbox X3.0–71.59 mm, open bbox X55.0–123.59 mm; open pod body centre X±86 mm |
| Shield mounting | Two integral pod-module L-arms (beam from bottom/top wall to outboard flange, Y6±4 mm; screw axes body Z175/242.5 mm) with M3 clearance holes through 3.2 mm flanges, ending 0.3 mm from blind-pilot bosses on the shield inner face; **2× M3×8 per shield** (4 total), screwed from inboard before the guard cover |
| Guard-cover mounting | Four M3 clearance holes per cover aligned with blind M3 pilots in pod-module bosses/ribs; **4× M3×8 per pod** (8 total), screwed from outside |

The fixed cradle carries the T-rails, slide SG90 shelves, camera/tilt supports
and the tilting pivot plates. Cradle side buttresses are trimmed to world
Z220; camera arms and camera-mount bottoms are at world Z263.5. The sheet is
CAD-planning geometry; the pin/slot and crank poses were checked at slide
offsets 0/13/26/39/52 mm with the final vertical-axis rotation fix.

## 5. Twin 6 mm BB barrel pods

There are two separate pods, one per side:
- closed pod centres X = **±34 mm**; open centres X = **±86 mm** after the
  52 mm outboard slide.
- **Four 5 V brushed motors** and **four vertical flywheels** (two
  counter-rotating wheels per pod), wheels Ø26 × 9 mm planning envelope.
- Dry wheel gap **5.6 mm** vs 6.0 mm plastic BB (0.4 mm planned compression);
  wheel centres body Z189.2 / 220.8 mm (world Z129.2 / 160.8 mm; average body
  Z205 mm = tilt-axis height).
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

### 7.1 Pan stack inside the hidden hub (MG996R ch0)

MG996R geometry here is the TowerPro **official-datasheet nominal** envelope,
not a measurement of the purchased clone. Caliper-measure the real servo,
update `cad/params.py`, re-run CAD and print/fit `pan_mount_test_coupon` +
`fit_coupon` before final-printing `tripod_hub` or `hub_bottom_cap`.

- **Insertion path:** with `hub_bottom_cap` removed, the pan MG996R drops
  **straight up** in its final orientation through the open hub bottom. The
  CAD 30-step sweep from Z−62.5 to 0 (body frame) reports zero interference
  against the hub. There are **no lower lands** that would block the case
  during straight insertion or twist-in.
- **Position:** body Z80.5–117.5 / world **Z20.5–57.5**; shaft axis on the Z
  axis with case centre offset **Y−10.45 mm** (case Y−30.45…+9.55); ear slab
  body Z107.3–109.9 / world **Z47.3–49.9**; nominal horn top body Z123.5 /
  world **Z63.5**.
- **Overhead clamp bars:** two integral bars inside the hub at body
  Z109.9–115.9 / world **Z49.9–55.9** (6 mm thick):
  - front bar X±9, Y10.2–19.5 (0.2 mm off the case side) joined to the hub
    wall by a central radial rib X±3.2 at 90° (between the 60°/120° wall
    boards);
  - rear chord bar X±16, Y−43…−31 clipped to the r43 hub outer radius (0.1 mm
    off the case);
  - an **r12.5 horn-clearance notch** passes through both bars on the Z axis
    (r12 nominal horn + 0.5 mm);
  - four blind Ø2.6 × **5.4 mm** pilots are cut upward from the bar
    undersides at the modelled ear-hole pattern: **X±5 mm, Y+14.55 and
    Y−35.45 mm** from the shaft axis, leaving a **0.6 mm** bar top wall.
- **Ear fastening:** **4× M3×8 pan-head self-tapping screws + 4× 0.5 mm
  washers** enter **from below** through the 2.6 mm ear into the blind bar
  pilots: grip 3.1 mm, engagement 4.9 mm, tip clear 0.5 mm, back wall 0.6 mm.
  No nuts, no split mount parts. `pan_mount_check` probes all four pilot
  bottoms, back walls, surrounding ring material and the below-bar washer/E-clip
  envelope; the leg pads were moved inside the cavity (X0 = 39.3, 0.2 mm lip)
  so the ear washer/clip region clears them.
- **Horn/turntable:** the pan horn top is body Z123.5, meeting the ceiling
  (Z123.5) of the turntable boss's r12.5 horn pocket; the boss r14.5 drops
  through the hub ring hole r15.6 with a 1.1 mm radial gap. The nominal horn
  coupling/bolt pattern is a planning envelope only. Pan range **±80°**;
  fixed hub/cap/legs/petals stay stationary while shell, turntable, yoke,
  cradle, pods and shields rotate.

### 7.2 Turntable and attachments

- **Turntable:** low-profile PETG elliptical plate rx47.8 × ry43.8, body
  Z128–130 / world **68–70**, sitting on the hub top ring. It has a 5.5 mm
  thick raised central platform r40.5 up to body **Z133.5** (inside the open
  shell bottom), a bottom horn pocket r12.5, and a central horn-screw
  clearance hole r2.4 (planning).
- **Yoke-base pilots:** four blind Ø2.6 pilots at r32, 45°/135°/225°/315°,
  4.8 mm deep from Z133.5.
- **Shell-lug pilots:** four outer lobes at 15°/165°/195°/345° (r38–44.7,
  half-width 3.2) with blind Ø2.6 pilots 4.8 mm deep from Z133.5. Lobe
  screws sit at r42.7, outside the r39 yoke base, so the yoke base cannot
  cover the screw heads (checked).

### 7.3 Tilt stack (MG996R ch1 + 608ZZ)

- **Position:** case X−18.0…+19.0, Y±10, body Z195.0–235.9 / world
  135.0–175.9; spline +X on the tilt axis **body Z205 / world Z145**, X19.0–24.7
  (5.7 mm projection); ear slab X8.8–11.4 with tabs body Z188.45–195.0 and
  235.9–242.45 (world 128.45–135.0 and 175.9–182.45); ear holes at Y±5 mm and
  body Z190.45/240.45.
- **Yoke:** PETG `tilt_yoke` base r39 sits on the turntable platform (body
  Z133.5) and is bolted with **4× M3×6 pan-head** from above in **Ø6.2 ×
  2.0 mm counterbores** into the r32 platform blind pilots: grip 2.0 mm,
  engagement 4.0 mm, tip clear 0.8 mm, back wall 0.7 mm. The base top is
  body **Z137.5**.
- **Ear clamping:** both lower and upper clamp blocks sit on the **−X ear
  datum** (faces X=8.7, 0.1 mm gap to ear face X=8.8), so all four **M3×10
  pan-head self-threading screws** enter from +X with one **0.5 mm washer**
  per screw, clamp the 2.6 mm ear and engage blind Ø2.6 × 8.0 mm pilots (grip
  3.2 mm, engagement 6.8 mm, 1.2 mm tip clearance); the upper block leaves a
  0.7 mm back wall. Lower pilot holes are in the platform, upper pilots in
  the upper block. Driver access: Ø6 holes through the right pivot plate for
  lower ear screws at Y±5, body Z190.45; Ø5.5 hole through the widened right
  camera strut (Y to 9.0) for the Y=+5 upper screw at body Z240.45.
- **Left bearing / right pivot:** left 608ZZ bearing boss X−27…−20 (0.5 mm
  inboard of the left pod inner face X−27.5; 0.4 mm axial gap to the left
  pivot plate X−19.7…−18.5). Right pivot plate X19.5–22.0 has a Ø7 spline
  clearance bore and carries the supplied horn envelope, modelled as a
  nominal Ø24 × 3.5 mm disc at X22.1–25.6; a radial r12.3 notch (0.3 mm
  clearance) in the right slide-servo shelf clears the horn. **The supplied
  horn bolt pattern/spline coupling is not modelled** — verify it physically.
- **Cradle rear-beam chamfer:** the raised yoke base top (Z137.5) would
  collide with the cradle rear beam at +20° tilt, so the beam's lower-rear
  corner is chamfered 45° × 3 mm
  (`prism_yz([(-47,153),(-47,156),(-30,156),(-30,150),(-44,150)], -27, 27)`),
  leaving a sub-mm planning clearance (~0.8 mm analytic estimate) at +20°; the CAD tilt sweep reports 0 overlap at −10/0/+20° (boolean overlap only).
- **Towers/clearance:** fixed yoke towers span X0–8.7, Y±10.25–15 and body
  Z186.5–244.5. Tilt cradle group includes pods, shields, feed/slide servos,
  wheels, camera/LED and trim ballast: CAD mass 294.71 g, COM (Y,Z) =
  [7.54, 152.3] mm, **10.5 mm from tilt axis** (target ≤15 mm).
- **Camera mount:** bar body Z272–292 (world Z212–232) with side brackets
  lowered to body Z263.5 (world Z203.5); camera and WS2812 ring mounting holes
  modeled for eye height 282 mm body (world Z222). Camera FOV through the eye
  slits and cable routing are unverified.
- Closed/open tilt poses −10°/+20° and pan ±80° were checked; all pose groups
  had 0 CAD clearance failures.

## 8. Mass, balance and stability (CAD estimates)

| Quantity | CAD estimate |
|---|---:|
| Printed parts total | **276.4 g** (PLA+ 68.8 g, PETG 207.6 g) |
| Reference/hardware total | **369.2 g** |
| Total | **645.6 g** |
| COM (world XYZ) | `[-0.45, 2.4, 111.26]` mm |
| Support triangle | foot centres r65 mm at 30°/150°/270°; inradius 32.5 mm |
| COM radial offset from axis | 2.45 mm |
| COM margin inside support triangle | **30.1 mm** |
| Tilt cradle group | 294.71 g; COM YZ `[7.54, 152.3]` mm; 10.5 mm from tilt axis |
| Floor ballast | **none** (200 g plate removed) |
| Trim ballast | 35.2 g captive on the cradle rear shelf |

Removing the 200 g floor plate raises the COM and reduces the support margin
from the earlier 31.97 mm to **30.1 mm** — still inside the triangle as a CAD
estimate. These are **volume × density × planning factor estimates**, not
slicer or scale measurements. Print factors: shell/display 0.32, structural
0.48, TPU pads 0.90. Weigh all printed parts and purchased hardware before
powered/loaded tests; the robot is lighter at the feet and relies on the wide
r65 mm tripod stance.

## 9. Electrical architecture (planning only)

- **Electronics bay:** five wall-mounted board envelopes sit against the
  inside wall of the fixed `tripod_hub` around the pan servo: PCA9685 at −8°
  (25 × 12 mm, body Z63.25–125.25), ESP32-S3 CAM at 188° (25 × 8 mm,
  Z63.25–113.25), dual flywheel motor driver at 90° (18 × 8 mm, Z78–102),
  buck 5V/3V3 at 60° (15 × 8 mm, Z104–124) and 74AHCT125 at 120° (15 × 8 mm,
  Z104–124). CAD clears them against hub, cap, pan, turntable, shell and each
  other (0.25 mm z-clearance to cap top/top ring). Board retention (VHB tape,
  zip ties or small printed brackets), insulation, wire routing and the
  harness exit through the 220° notch are **bench items** not modeled as
  hardware.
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

The stationary CAD intentionally removed the mobile base, ch9 carriage deploy
and the old split pan mount. The **legacy pre-existing firmware and host
software were not rewritten** in this CAD pass (to preserve unrelated
gel/portal work and the twin-layout switch). They still contain:
- legacy wing-hinge/deploy state machine and ch9 deploy pulses;
- legacy mobility/hip/disc sequencer and `walk` protocol fields;
- older feed timing/interlock names.

Therefore, before any powered test:
1. measure the purchased MG996R, print/fit `pan_mount_test_coupon` and
   `fit_coupon`, and finalize/verify all MG996R-interface parts (`tripod_hub`,
   `hub_bottom_cap`, `tilt_yoke`, `cradle`, horn coupling);
2. reconcile firmware channels: ch0/ch1 pan/tilt, ch2 parallel feed, ch3/ch4
   slide SG90s, **ch9 reserved/unused**; remove or disable legacy wing-hinge,
   deploy and mobility logic; preserve 350/250/150 ms launch timing and
   1500/1050 µs feed pulse;
3. update host software protocol/telemetry/tests to match the stationary CAD;
4. bench-calibrate all endpoints with horns/linkages disconnected and guards
   fitted; only then consider spin-up/firing tests under the safety scope.

## 11. Verification summary and explicit non-claims

`cad/verification.json` reports **PASS_CAD_SOURCE_VERIFIED, 0 failures** with
all targets true (including `hidden_hub_no_visible_base_deck`,
`no_floor_ballast_plate` and `hidden_hub_checks`): **24 printable bodies**
valid single solids/bed-fit; 24 watertight/consistent-winding STLs; static
closed/open, tilt, pan, slide, feed, shield bay, attachment-feature, twin BB
channel, hidden-hub, and datasheet-nominal MG996R pan/tilt/coupon CAD checks
pass. See `docs/MASS_REPORT.md` for the detailed matrix.

Not verified: physical print/fit/strength, purchased MG996R/clone and
servo/motor/flywheel/bearing/shaft dimensions or current, supplied MG996R horn
bolt pattern/spline coupling, S20 hardware contents, electronics retention and
harness routing inside the hub, E-stop/ARM hardware cut, wiring continuity,
firmware compilation/flashing, powered motion, pinch/feed, containment,
velocity/Joule output, camera FOV, cable routing, gel-feeder exclusion
boundary, and all physical launch/safety tests.
