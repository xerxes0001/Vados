# OVIS-1 troubleshooting guide — stationary tripod (planning)

> **No physical build/test has been run.** These are bench-planning checks, not
> proven fixes. Read `docs/SAFETY.md` first: projectiles are **6 mm plastic
> airsoft BBs only**; ANSI Z87.1/EN166 eye protection, a controlled backstop
> and fixed wheel guards/enclosures are mandatory; never aim at people, eyes or
> pets; no metal/steel/glass BBs or other projectiles; **no velocity/Joule
> claims**.

## 1. First response to any fault

1. Press the **physical 2-pole NC E-stop** (cuts both +5 V rails) and turn ARM
   off. Do not reach into pods/shields/cranks while powered.
2. Remove all 6 mm plastic BBs, wait for flywheels to stop, disconnect external
   adapters before handling wiring or mechanisms.
3. Inspect for smoke/heat/swollen caps/damaged prints; find the cause before
   reconnecting. Treat a blown 10 A motor fuse as a fault (motor rail is not
   separately sensed). Release of E-stop never authorizes auto re-arm.

## 2. CAD/export/doc issues

| Symptom | Check / action |
|---|---|
| `cad/verification.json` status/failures unexpected | Run targeted `cad/checks.py` functions or full `cad/build.py` (~15 min on phone); check geometry changed after provisional MG996R measurement |
| STL missing or old part in export tree | Current stationary export has **23 STL bodies**; old mobile-base/wing-era files are deleted. Export with `PYTHONPATH=cad python3 cad/build.py --skip-checks`; verify `docs/MASS_REPORT.md` table and `cad/exports/stl/` |
| `.stl`/`.step` mismatch after edit | Re-export both STL and STEP; all printable STLs must be single solids, watertight, fit 220×220×250 mm bed |
| Gallery image does not match current geometry | Re-render with `PYTHONPATH=cad:tools python3 cad/gallery.py --only <file>`; `parts.png` should be re-rendered after any STL/geometry change |
| `base_deck`/pan mounts don't fit MG996R | **Expected gate:** those parts are `PROVISIONAL TYPICAL_UNMEASURED`. Measure real MG996R ear/case/hole geometry, update `params.py`, re-run checks, print `pan_mount_test_coupon` before final parts |

## 3. Mechanical fit/travel issues

| Symptom | Check / action |
|---|---|
| Lateral shields/pods bind on T-rails | Deburr T-rail/shoe; check rail overlap (40 mm closed/11 mm open), shoe/rail orientation, crank pin engagement in slot (Y−45.0…−14.0 mm, X pod_x±2.8, Z237–241); verify pin Z238.3–244.8 and hub/case clearance through 0–52 mm |
| Slide SG90 stalls/buzzes at endpoints | Unplug horn/link, find mechanical limits with current-limited supply; calibrate safe ch3/ch4 pulses with margin; verify crank/slot geometry and no shield/shell/petal rub. Do not drive through hard stops |
| Pod/shield hits shell or petal when sliding | Check slide pose/alignment; CAD checks passed at offsets 0/13/26/39/52 mm but physical print/assembly tolerance and harness may differ. Check slot plate Y−45.5…−12.5 and bay Y≥−46; trim/align only after confirming no CAD/design bug |
| Feed pusher jams or crank collides | Verify feed SG90 axis Y−4 mm, crank radius 12 mm, 24 mm stroke, pusher top slot Y−18…−14 and X-local px−2.4…px+14.4; check camera arms/mount bottom world Z203.5 clearance and both feed SG90s move same direction (mirror horn mounting may be needed) |
| Petals/legs don't sit on floor or rear petal not centered | Check leg angles 30°/150°/270°; **rear petal must centre at 270°**; check foot centring on r65 mm circle, base tray foot notches and optional 2 mm TPU pads; inspect print warping |
| Tilt drifts/does not hold | Weigh cradle group and check COM vs CAD estimate (10.12 mm from tilt axis with 35.2 g trim; target ≤15 mm); secure captive trim ballast, verify 608ZZ/tilt MG996R installation and harness drag, confirm no shell/service seam collision through −10°…+20° |
| Robot tips or feels unstable | Verify ballast plate (~200.6 g) flat/retained on tray, all three feet coplanar on r65 mm circle, COM estimated 32.06 mm inside support triangle; check actual masses/assembly. Do not operate near table edge |
| Wheel gap/pinch wrong | Dry gap planning 5.6 mm vs 6 mm plastic BB (0.4 mm planned compression). Verify wheel Ø26×9 mm, shaft retention/concentricity and upper/lower spacing with 6 mm plastic BBs only; **never** use metal/steel/glass BBs or other projectiles |

## 4. Electrical/firmware issues (currently gated)

| Symptom | Check / action |
|---|---|
| Servos/motors move unexpectedly or ch9 deploys something | **Do not power legacy firmware!** Pre-existing firmware/software still contain old wing/deploy/mobility logic. Disconnect power; reconcile to stationary channels ch0 pan, ch1 tilt, ch2 parallel feed, ch3/ch4 slide, ch9 unused before retesting |
| Nothing arms | Verify boot DISARMED, fresh heartbeat <300 ms, ARM switch observed off→on (not held high at boot), E-stop released/normal, GPIO39/38 sense voltages ≤3.3 V, ARM relay coil only via physical switch via E-stop servo rail |
| E-stop does not cut motors/feed | If bench test fails, **stop**: verify 2-pole NC wiring, fuse/contact DC ratings, relay pole A feed-only and pole B motor VM-only. Never bypass E-stop/fuse. Measure with current-limited supply and no moving loads |
| Feed SG90 pair moves opposite directions | Both share ch2 and ARM-relayed +5 V. With power off, verify identical signal/polarity and mirrored horn/crank orientation per pod; calibrate linkage, not by swapping unrelated wiring |
| Logic dies when E-stop pressed | Logic must run from separate USB 5 V ≥2 A; check star ground/divider, ensure PCA9685 V+ separation and no back-feed. GPIO38/39 only tolerate ≤3.3 V; microSD slot must stay empty |
| Motors weak/reset/overheat | Measure 5 V rail sag/inrush/current under load, verify ≥10 A adapter/fuse/relay/E-stop pole B/contact ratings, 1500 µF + four 100 nF caps, twisted leads, driver ≥3 A cont/≥5 A peak/channel planning. Stop if wiring/contacts heat; motor rail not separately sensed—treat blown 10 A fuse as fault |
| LED ring flickers/blue | Verify 74AHCT125 powered from USB logic 5 V, 330 Ω series data, common star ground, brightness ≤25% cap, decoupling; keep motor leads away |
| Camera absent/bad image | Verify FNK0085 FPC seating/pin map, SCCB GPIO4/5 not shared with I2C GPIO1/2, separate USB supply current; test camera FOV/eye-slit clearance on bench. Firmware not compiled/flashed yet |

## 5. Host Python tests / simulation

- Run `PYTHONPATH=software python3 -m unittest discover -s software/tests`
  (currently **82 tests OK** after removing obsolete `test_walking.py`).
- These are host software-model tests only. The legacy `showcase` still models
  old wing/deploy/mobility states and is **not** current stationary evidence;
  `docs/simulation_report.json` was removed. See `docs/SIMULATION.md` and
  `docs/OPEN_ISSUES.md` G3.
- If a test fails after reconciliation edits, fix source/tests rather than
  suppressing failures; preserve unrelated gel/portal work.

## 6. When to stop and open an issue

Stop testing and update `docs/OPEN_ISSUES.md` if:
- a printed part cracks/delaminates, ballast retention fails, or a petal/leg
  foot is unstable;
- shield/pod travel binds or T-rail overlap/pin retention is insufficient;
- any part or wiring overheats/smokes, fuses blow repeatedly, or E-stop/ARM
  hardware cut does not work;
- firmware causes unintended motion, ch9 activity, or safety-state mismatch;
- any test would require defeating guards, backstop, eye protection, fuses or
  the **6 mm plastic airsoft BBs only** rule. **Never bypass safety controls.**
