# OVIS-1 safety rules and gates

> **Nothing in this repository has been physically built, wired, powered or
> fired.** This document defines mandatory rules for any future bench or field
> test, not a claim that those tests have passed.

## 1. Non-negotiable projectile scope

- **Projectiles: 6 mm plastic airsoft BBs only.**
- **No metal, steel, glass, ceramic, hardened or coated BBs**, no darts, no
  pellets, no improvised projectiles, no handfuls/loose material.
- **No velocity or Joule claims** are made or implied. Do not use this
  repository as evidence of a safe or unsafe muzzle energy.
- Never aim at people, pets, eyes, faces or any living thing. Never look into
  a barrel/channel while flywheels or feed servos are powered.

## 2. Mandatory protective equipment and range

Before any spin-up/feed/launch test:
1. **ANSI Z87.1 / EN166 eye protection** for the operator and every person in
   the test area.
2. A **controlled backstop** rated to stop the projectiles and contain
   ricochets (heavy fabric/curtain over a solid box, inspected before every
   session). Do not fire into open space or toward walls that can bounce BBs.
3. **Wheel guards/enclosures fitted** around both flywheel pairs: printed
   `pod_guard_cover` is only a planning guard; verify physical containment,
   fastener retention and no exposed rotating wheel/open pinch path before
   spin-up. Add a shatter/ricochet barrier around the target path as needed.
4. A marked, controlled test area with a clear firing line; no bystanders in
   front of the pods; account for BBs and stop firing immediately on any
   containment damage, unusual noise, smoke or loss of control.
5. Fire only with the robot secured so recoil/vibration cannot tip or walk the
   stand into an unsafe direction.

## 3. Power and hardware safety gates

- **Do not final-print MG996R-interface parts yet** (`tripod_hub`,
  `hub_bottom_cap`, `tilt_yoke`, `cradle` or any horn/spline/ear-fit part).
  Their geometry is the TowerPro **official-datasheet nominal** MG996R
  envelope (case 40.9 × 20.0 × 37.0 mm, spline 5.7 mm, shaft offset 10.45 mm,
  ear span 54 × 20 mm, ear thickness 2.6 mm, ear underside 26.8 mm, modelled
  **4 × Ø4.0 mm holes at 50 mm along × 10 mm across** as open keyhole/U-slot
  channels), **not a measurement of the purchased clone**. Clone drawings vary
  (body 40.0–40.9, case 36.6–39, ear underside 26.6–28, overall 42.7–47.6 with
  horn; official middle view simplified and `kernelcad_mg995.step` is only a
  plain case box). Caliper-measure the purchased case/ears/holes/shaft and
  supplied horn/spline; update `cad/params.py`; re-run CAD; print/fit
  `pan_mount_test_coupon` and `fit_coupon` before final-printing any
  MG996R-interface part.
- **S20 assorted-hardware contents, lengths, stock and prices are UNVERIFIED.**
  Verify every screw, pin, retainer and threaded interface physically.
- Use **separate external supplies:** 5 V 5 A servo rail, 5 V ≥10 A motor rail
  (planning estimates, measure inrush/stall), and 5 V ≥2 A USB logic. Mains
  adapters stay outside the printed enclosure. Keep mains wiring protected;
  never modify a mains adapter without proper insulation/enclosure.
- **2-pole latching NC E-stop** must cut both +5 V rails in hardware (pole A
  servo rail, pole B motor rail) while logic stays powered. Verify both poles
  open and the contacts are rated for the actual DC current. Release does not
  re-arm; require an explicit off→on ARM edge after clearing faults.
- **DPST-NO ARM relay** gates only feed SG90 +5 V (pole A) and the four-motor
  driver VM (pole B). Pan/tilt/slide SG90s and MG996Rs receive E-stop-switched
  servo power. Add flyback diodes, fuses, bulk capacitors and the 100 kΩ PWM
  pulldown as specified in `docs/WIRING.md`. Verify relay/fuse/contact DC
  ratings; never bypass a fuse or E-stop.
- First power-up only with **all servo horns/linkages disconnected, flywheels
  removed, wheel power disconnected, and no BBs loaded**. Use a current-limited
  supply and check polarity, 3.3 V logic levels, GPIO38/39 dividers and E-stop
  cuts before connecting anything mechanical.
- **MicroSD slot must stay empty:** GPIO38/39 are used for ARM/E-stop sense.

## 4. Mechanical hazards

- The lateral shields/pods move 52 mm per side and carry pinch hazards at the
  T-rails, slide cranks and slot plates. Keep hands/fingers/cables clear while
  any servo is powered; remove servo horns before endpoint calibration.
- Tilt moves −10°/+20° and pan ±80°; feed pushers move 24 mm inside the BB
  channels. Verify harness service loops and no finger traps before powered
  motion. Pinch points around flywheel nips and feed cranks can cut or crush.
- The hidden-hub revision has **no floor ballast plate**; only the captive
  cradle trim ballast (35.2 g) must be physically retained against
  falling/tilting. Secure it before any test.
- The stand is a stationary tripod on the flush `hub_bottom_cap` rim and three
  r65 mm legs; confirm ballast-free COM/support margin physically (CAD
  estimate 30.1 mm) and prevent tipping/vibration. Do not operate on a
  soft/uneven surface near the edge of a table. Check the 3 cap countersunk
  screws are flush and retained, and that hub-mounted electronics/harness
  cannot touch the rotating pan/turntable or exit the 220° notch.

## 5. Firmware/software gate (currently closed)

The included legacy pre-existing firmware/software still contain old
wing-hinge/deploy and mobility (hip/disc) states. In this stationary CAD:
- PCA9685 channels used are ch0 pan, ch1 tilt, ch2 parallel feed SG90s,
  ch3/ch4 slide SG90s; **ch9 deploy is reserved/unused**.
- There is no mobile base, no hip/disc actuators and no hinged wing linkage.
- **Do not power servos/motors from this legacy firmware until it is
  reconciled** to the stationary channel map, the legacy deploy/mobility code
  is disabled/removed, and the slide/feed interlocks are bench-verified.

## 6. Launch/feed planning sequence and abort behavior

The intended timing (preserved from the prior launcher design, **unverified on
hardware**) is:
1. **350 ms spin-up** — four motors on, feed rest;
2. **250 ms feed pulse** — feed SG90s at 1050 µs (rest 1500 µs), motors on;
3. **150 ms coast/retract** — feed returns rest, motors coast, then motors off.

Boot state must be disarmed, motors off, feed at rest, slides closed, no
network arm/fire path; physical FIRE only on GPIO42. E-stop, ARM loss, loss of
fresh heartbeat (>300 ms) or fault must cut motor/feed drive immediately.
Bench-verify the abort path with wheels removed, no BBs, and current-limited
supplies before any guarded live test.

## 7. Scope exclusions and honesty

- Rotary gel feeder (`586944f`) is excluded; unrelated portal/stepper/tilt/gel
  work and pre-existing gel firmware edits are not part of this OVIS-1 6 mm BB
  build or the standalone Vados snapshot.
- Physical tests not run: print/fit, purchased MG996R measurement/endpoints,
  relay/E-stop cuts, motor/flywheel spin direction and balance,
  pinch/compression, feed reliability, containment, camera FOV, harness
  routing, velocity/Joule measurement, or any live firing. See
  `docs/OPEN_ISSUES.md`.
