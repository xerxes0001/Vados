# OVIS-1 power budget — stationary tripod (planning only)

> **NOT MEASURED / NOT BUILT.** Every number below is a planning estimate to
> choose adapter/fuse/connector classes and plan bench measurements. Nothing has
> been wired or powered. All BOM prices/ratings are `UNVERIFIED_PRICE`.
> Projectiles are **6 mm plastic airsoft BBs only**; ANSI Z87.1/EN166 eye
> protection, controlled backstop and fixed wheel guards/enclosures are
> mandatory; never aim at people, eyes or pets; no metal/steel/glass BBs or
> other projectiles; **no velocity/Joule claims**.

## 1. Architecture

Three separate external supplies (mains adapters outside printed enclosure):

| Rail | Planning source | Loads |
|---|---|---|
| **Servo rail** | 5 V 5 A adapter (S09) → 5 A fuse (S11) → 2-pole NC E-stop pole A → +2200 µF | 2× MG996R (pan ch0, tilt ch1), 2× slide SG90 (ch3/ch4), optional PCA9685 V+, ARM relay coil via physical ARM switch; **feed SG90 pair only via ARM relay pole A NO** |
| **Motor rail** | 5 V ≥10 A adapter (S24) → 10 A fuse (S25) → E-stop pole B → +1500 µF + 4×100 nF | ARM relay pole B NO → four-motor dual H-bridge VM → 4× 5 V brushed motors (two pods × upper/lower pairs) |
| **Logic rail** | USB charger 5 V ≥2 A (S10) | ESP32-S3-WROOM CAM, PCA9685 VCC 3.3 V, motor-driver logic, 74AHCT125, WS2812 ring (≤25%) |

- Single star ground; logic stays powered when E-stop opens both +5 V power
  rails so fault/ESTOP telemetry remains available.
- **No mobile base, no hip/belly-disc motors, no feed-bridge/deploy servo, no
  wearable tether** is part of this design. 6 servos total: 2 MG996R + 4 SG90.
- PCA9685 ch0 pan, ch1 tilt, ch2 parallel feed SG90 pair, ch3/ch4 slide SG90s;
  **ch9 reserved/unused**; ch5–8 unpopulated. Do not connect an actuator to
  ch9.
- All ratings/fuse/time assumptions remain unverified; confirm E-stop/relay
  contacts are rated for **DC**, not only AC. Prefer ≥15 A DC motor contact
  rating.

## 2. Servo rail estimate (5 V, planning)

| Load | Count | Idle/typical | Loaded estimate | Stall planning (per servo) | Supply path |
|---|---:|---:|---:|---:|---|
| MG996R pan/tilt | 2 | ~10–20 mA each | ~0.4–1.0 A each while moving/holding load | ~2.0–2.5 A each | E-stop-switched servo rail |
| SG90 slide (ch3/ch4) | 2 | ~5–15 mA each | ~0.2–0.4 A each moving pod/shield | ~0.6–0.8 A each | E-stop-switched servo rail |
| SG90 feed pair (ch2) | 2 | ~5–15 mA each | ~0.2–0.4 A each during 250 ms pulse | ~0.6–0.8 A each (~1.2–1.6 A pair) | **ARM relay pole A NO only** |
| ARM relay coil | 1 | ~30–70 mA when ARM on | same | — | E-stop-switched servo rail via ARM switch |

Planning observations (all to be measured):
- Normal slide/pan/tilt motion with one or two actuators active is expected
  around ~0.5–2.5 A; feed pulse adds the SG90 pair ~0.4–1.6 A.
- **Simultaneous stall of all actuators exceeds the 5 A adapter/fuse** (sum of
  individual stall estimates ~5–8 A). The 5 A fuse protects the rail; do not
  intentionally stall multiple servos, do not bypass the fuse, and choose a
  verified adapter/contacts/cables with margin after measuring actual peak
  current. The feed pair is powered only when armed and should not share a
  simultaneous stall condition with slides/pan/tilt.
- Servo rail is **not** a motor supply; keep motor inrush off it. PCA9685 V+
  can be supplied from this rail only with correct polarity/protection.
- Verify wiring voltage drop under load at the farthest servo (slide pods) and
  at PCA9685; 18 AWG main bus, short 22 AWG pigtails. Keep MG996R supply leads
  short/split as needed, measure brown-outs.
- The 2-pole latching NC E-stop pole A and 5 A fuse must open the whole servo
  rail including pan/tilt/slide and ARM relay coil; the feed pair must also
  become unpowered on E-stop via relay pole A coil loss.

## 3. Motor rail estimate (5 V, planning)

| Item | Planning value | Notes |
|---|---:|---|
| Motors | 4× 5 V brushed, 130/180-class | Two per pod, upper/lower counter-rotating pairs; one H-bridge channel per pod pair in parallel |
| Loaded running | ~0.4–1.2 A/motor → **~1.6–4.8 A** total | Most uncertain number; load, wheel fit, voltage and stall differ |
| Stall/start worst case | ~1.5–2.5 A/motor → **~6–10 A** total | Brief inrush; must be measured with wheels removed and guarded |
| Adapter planning | **5 V ≥10 A** (S24) | Measure four-motor inrush; if >10 A use verified higher-current supply rather than bypassing fuse/contacts |
| Fuse | **10 A** blade/glass + holder rated ≥10 A (S25) | Plan startup survival; verify DC rating |
| E-stop pole B | ≥10 A DC planning, **prefer ≥15 A DC** | Verify actual DC contact rating |
| ARM relay pole B | ≥10 A DC planning, prefer ≥15 A DC | Switches driver VM only; separate from logic/servo rail |
| Bulk/decoupling | 1500 µF ≥10 V low-ESR near driver + 100 nF across each motor (4) | Keep motor leads twisted; observe polarity |
| Driver planning | **≥3 A continuous/channel, ≥5 A peak/channel, ≥10 A total peak** | Four-motor-capable dual H-bridge; small TB6612-class boards are not assumed adequate; verify thermal/current |
| PWM/off | GPIO47 → driver PWM/EN, 3.3 V logic; 100 kΩ pulldown to star | Verify GPIO47 boot state and that PWM=0/float turns motors off |

- Motor rail/fuse and E-stop pole B are **not separately sensed**. GPIO39 sees
  the servo rail only; a blown 10 A fuse or open motor pole stops motors with
  no dedicated telemetry bit. Treat as fault, inspect fuse, do not assume motor
  state from telemetry alone.
- Motor current is the largest uncertainty and launches are untested. No
  velocity/Joule or runtime claims are made.

## 4. Logic rail estimate (5 V, planning)

| Load | Planning estimate | Notes |
|---|---:|---|
| ESP32-S3-WROOM CAM + camera | ~0.15–0.50 A peak | Wi-Fi/camera bursts; measure board/camera |
| PCA9685 logic | ~0.01 A | VCC 3.3 V; servo loads on servo rail |
| Motor driver logic | ~0.01–0.05 A | Verify purchased driver logic voltage/current |
| 74AHCT125 + WS2812 ring | ≤~0.24 A worst case at ≤25% cap | 16 LEDs; firmware cap ≤25%; separate shifter decoupling |
| **Planning total / supply** | **≤~1.0 A peak / USB 5 V ≥2 A (S10)** | Keep separate from servo/motor rails; measure Wi-Fi/camera peak |

- USB logic ground joins the star at one point; do not daisy-chain logic and
  high-current returns. Keep motor leads/brushes away from camera FPC/I2C/sense.
- WS2812/74AHCT125 data from GPIO41 via level shifter; 330 Ω series near ring;
  brightness cap ≤25%; verify actual LED current/decoupling.
- Logic stays up on E-stop so GPIO38/39 sense and telemetry can report the
  fault. `ESTOP` must be latched in firmware and release must not auto-arm.

## 5. Timing/energy planning notes

Planning launch/feed sequence (preserved; **not bench-verified**):
**350 ms spin-up → 250 ms feed pulse (ch2 1500/1050 µs) → 150 ms coast/retract**
= 750 ms active sequence. Feed SG90 pair pulses on ch2; motors stay on through
the feed and coast. E-stop, ARM loss, fault or heartbeat timeout >300 ms must
abort promptly and de-energize motor/feed paths. No battery/runtime/energy
budget or muzzle-energy claim is included; this is a mains-powered stationary
bench design.

## 6. Verification checklist before applying power

1. No servos/motors connected; verify adapter polarities, fuse continuity,
   star ground, E-stop both-pole opening, ARM relay coil path via physical
   switch only, relay flyback diodes and GPIO47 pulldown.
2. Current-limited power logic only; check 3.3 V rails, GPIO38/39 divider
   voltages (≤3.3 V at 5.0–5.25 V), camera/LED drop, microSD **EMPTY**.
3. Add servo rail with horns disconnected; measure idle/current and confirm
   E-stop drops all servo power and GPIO39 LOW reports ESTOP. Confirm ARM OFF
   removes feed SG90 +5 V and motor VM; ARM ON restores only with fresh link.
4. Add motor rail with **wheels removed** and current limit; measure each
   motor's direction/current, then full four-motor inrush/loaded current with
   guards/fixtures. Do not fit wheels until electrical/thermal/fuse/relay/
   E-stop behavior is verified.
5. Only then proceed to guarded, backstop-protected, eye-protection tests under
   the 6 mm plastic-BB-only scope and `docs/SAFETY.md`/`docs/OPEN_ISSUES.md`
   gates. **No powered test has been run.**
