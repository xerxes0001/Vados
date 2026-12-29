# OVIS-1 build brief (working name, internal)

**Project:** **OVIS-1** — a compact, original three-legged sentry-pod exhibit for YantraUtsav '27, inspired by the reference photo of a white egg-shaped pod with dark vertical eye slits, side shield wings and three legs. It is a **new, original design**; do not copy Valve/Aperture assets, game audio, paid STLs, or ZAMASU.

## Source briefs and conflict resolution

The user supplied two briefs and one reference photo:

1. `Sentry turret master build prompt.md` — full 520 mm, 3-board, stepper, Portal-inspired pod on a tripod.
2. `Sentry turret master build prompt (1).md` — compact 300 mm, ₹8,000, one ESP32-S3-WROOM CAM, servos, no handheld controller.
3. Reference photo `IMG-20261226-WA0046.jpg` — white ovoid pod, twin vertical dark eye slits, large white side wing shields on black hinges, front white petal/leg fairing, three legs, tabletop scale.

**Decision: build the compact profile** because it matches the photo, the ₹8,000 budget and a realistic phone/laptop build. Borrow the full brief's rigour wherever compatible: strict safety interlocks, physical-only firing, boot-disarmed, 300 ms heartbeat, non-blocking firmware, PD tracking, calibration, event log, webcam-only simulation, fit coupons, automated checks, documentation and judging pack.

Resolved values where the briefs differ:

| Item | Resolved compact value |
|---|---|
| Name | **OVIS-1** (working name; original) |
| Overall height | 300 mm ± 10 mm |
| Feet circle | Ø220 mm, three legs at 120°, one foot at −Y (backward) |
| Legs | Z 0–60 mm; printed PETG struts with rubber/felt feet (16 mm-equivalent section) |
| Base drum | Ø130 mm, Z 60–120 mm, holds 200 g ballast + MG996R pan servo |
| Pan bearing | Generic 80 mm OD × 55 mm ID × 8 mm H lazy-susan bearing, Z 120–130 (turntable envelope) |
| Turntable | Ø100 mm, Z 120–130 mm, plate + skirt; pan horn drives it, bearing carries load |
| Shell | 150 W × 140 D × 170 H mm outer, Z 130–300 mm, wall 2 mm + ribs, white PLA+ |
| Wings open width | 210 mm (each wing out +30 mm; hinge pivots near rear vertical edge, SG90 each side) |
| Tilt axis | Z = 205 mm (75 mm above shell bottom 130) |
| Cradle outer width | 71 mm (structural cradle between pivots) |
| Tilt drive | MG996R on right side of fixed inner yoke, 608ZZ bearing on left side |
| Cradle | PETG, holds stock compact blaster envelope ≤140 Y × 45 X × 90 Z mm, ≤200 g; camera/LED eye module; trigger MG996R; counterweight pocket |
| Eye/face | Twin vertical slit motif at front upper shell: **right slit = OV2640/OV5640 camera lens, left slit = WS2812 LED ring**; `docs/DESIGN.md` must state this compact-profile adaptation |
| Front apron | Removable/printable white front petal fairing from shell lower front down to about Z=25 mm, visual identity from photo; **remove for live firing** (it covers the front service aperture; blaster muzzle has clear path when removed) |
| Blaster ref envelope | X −22.5…+22.5, Y −50…+90 (centre +20, muzzle protrudes 20 through front), Z 150…240; loaded ≤200 g. Counterweight pocket in cradle rear adjusts combined COM within 15 mm of tilt axis |
| Pan limits | ±80° (firmware + CAD sweep check at −80, 0, +80) |
| Tilt limits | −10° to +20° (firmware + CAD sweep check at −10, 0, +20) |
| Flaps | closed and open, SG90 each side, 0.5 s target opening |
| Servos | 3 × MG996R (pan, tilt, trigger), 2 × SG90 (left/right wing); bodies ~40.7×19.7×42.9 and ~22.8×12.2×29 mm — coupon/verify before final print |
| Bearing | 608ZZ 8×22×7; pocket Ø22.15 × 7.1 (fit coupon before shell/cradle) |
| M3 clearance | Ø3.4; M3 self-tapping pilot Ø2.6; sliding clearance 0.25/side; print layer 0.2 |
| Printer bed | 220 × 220 × 250 mm assumed |
| Filament | Target < 600 g PLA+ final parts (report solid volume + expected slicer mass); PETG for brackets/cradle/yoke/turntable, PLA+ white for shell/wings/apron; 2 walls 15% infill except brackets 4 walls 30% |
| Budget | Purchase cap ₹8,000; planned ≤₹6,800 + ₹1,200 reserve per compact table. Never invent prices/links: mark unverified items explicitly |

## Electronics (compact, one board)

- **Board:** Freenove ESP32-S3-WROOM CAM (FNK0085, ESP32-S3-WROOM-1, 8 MB PSRAM, OV2640/OV5640 camera) on the tilting cradle. Runs camera, WPA2 AP + MJPEG, UDP server port 4210, all five servos, LED ring, physical inputs, safety logic.
- **Power:** 5 V 5 A adapter → 5 A fuse → latching NC E-stop → 5 V servo rail. Separate USB charger (5 V ≥2 A) powers the ESP32-S3 CAM and LED ring (LED ring through 74AHCT125 level shifter from GPIO41; brightness ≤25%). All grounds common at one star point. E-stop cuts only servo side; logic stays powered and reports ESTOP.
- **ARM hardware gate:** ARM key/toggle switch feeds a 5 V relay module coil (from E-stop-switched servo rail). Relay NO contacts switch +5 V to the **trigger MG996R only**. ARM off → trigger servo unpowered. ARM-switched trigger rail is divided to 3.3 V and sensed on the ARM GPIO. E-stop pressed → relay drops → trigger unpowered and ARM sense low. Pan/tilt/SG90s remain powered until E-stop (needed to hold/stow).
- **Pin map (resolved conflicts stated):**
  - Pan servo: GPIO1
  - Tilt servo: GPIO2 (Freenove onboard LED is on GPIO2 — tolerable flicker; note / optional LED removal)
  - Trigger servo: GPIO14
  - Left wing SG90: GPIO21
  - Right wing SG90: GPIO47
  - LED ring data: GPIO41 (→ 74AHCT125 → ring DIN)
  - FIRE physical button: GPIO42 (to GND, internal pull-up, 2 m cable, 30 ms debounce)
  - ARM sense: GPIO38 (divider from ARM-switched 5 V trigger rail → ≤3.3 V)
  - E-stop sense: GPIO39 (divider from E-stop-switched 5 V servo rail → ≤3.3 V)
  - **Conflict notes:** On Freenove FNK0085, camera uses 4–18 (SIOD 4, SIOC 5, VSYNC 6, HREF 7, Y4 8, Y3 9, Y5 10, Y2 11, Y6 12, PCLK 13, XCLK 15, Y9 16, Y8 17, Y7 18). GPIO38/39 are SD_CMD/SD_CLK for the 1-bit microSD slot → **microSD must remain empty/unused**; if a different board routes 38/39 differently, stop and remap. GPIO2 onboard LED; GPIO48 onboard WS2812 unused. GPIO 0/3/45/46 are strapping pins and are avoided. Verify against exact purchased board datasheet before wiring.
- **Protocol:** UDP 4210; datagram ASCII `OVIS1|<crc32hex>|<compact-json>\n`; JSON command fields `v,seq,token,mode,pan,tilt,flaps,hb`. Command JSON **never** contains arm/fire fields; any packet containing `arm`, `fire`, `trigger` or `shoot` keys is rejected. Sequence must strictly increase (uint32 wrap-aware); CRC32 IEEE over exact JSON bytes; session token 16 hex chars generated per boot, printed on serial. Telemetry CRC-framed JSON to sender port 4211 at ~20 Hz. Dashboard never sends fire/arm.
- **Safety rules:** Boot disarmed, servos at rest, flaps closed. Physical FIRE button only: falling-edge/release requirement? Exact rule = a new press (released→pressed 30 ms debounced) while ARMED, heartbeat fresh, no fault/estop, triggers one 250 ms pull then release; holding never repeats. Arm requires physical ARM off→on transition after boot, E-stop release, or heartbeat loss; E-stop press latches ESTOP in logic; heartbeat loss >300 ms freezes aim, releases trigger, blocks fire until ARM cycled off→on + heartbeat returns. No tracking/Wi-Fi path to trigger servo. Mechanical linkage must release fully with power off; padded pushrod with adjustable end stops; compute torque margin (MG996R ~9.4 kg·cm at 4.8 V, ≥2× over measured pull force × lever arm).

## Firmware files (owner: fw worker)

- `firmware/ovis_sentry/platformio.ini` (Arduino framework, pinned platform/libs; versions are targets, not compiled here unless toolchain exists)
- `firmware/ovis_sentry/include/config.h`, `secrets.h.example`
- `firmware/ovis_sentry/src/main.cpp` plus clean modular `protocol.h/.cpp`, `safety.h/.cpp`, `motion.h/.cpp`, `camera_stream.h/.cpp` (or similarly clear)
- Non-blocking loop, task watchdog, WPA2 AP, MJPEG HTTP (single client), UDP protocol, servo slew/accel limits, LED animations, physical fire logic, E-stop/heartbeat handling.
- `firmware/README.md` with pin table, conflict notes, wiring assumptions, state machine, build/flash instructions, bench tests, and explicit uncompiled/unverified status.
- Do **not** claim compiled unless you actually run PlatformIO successfully. A Python reference controller in `software/ovis/controller_model.py` mirrors the safety state machine and is tested.

## Software files (owner: software worker)

- Python 3.11+ package `software/ovis/` with clean separation so core logic is testable without GUI deps:
  - `protocol.py`: CRC framing, command builder, telemetry parser, token/seq handling, rejection tests
  - `controller_model.py`: safety/fire state machine reference mirroring firmware
  - `tracking.py`: PD controller (dead band 3% width, rate limits 60°/s pan, 45°/s tilt; accel limits optional), largest/clicked target selection, target-lost hold 2 s then slow scan
  - `detector.py`: MediaPipe person detector filtered to "person" (lazy import), webcam-only simulation generator
  - `calibration.py`: FOV + camera-to-blaster offset calibration helpers/file format
  - `logger.py`: CSV detections/state/shots; never writes frames/faces
  - `sounds.py`: non-blocking WAV playback through laptop speaker (aplay/afplay/paplay/PowerShell fallback); original WAV assets in `software/audio/` (deploy, target_found, target_lost, disarmed, fault) — synthesized original tones or TTS if available, documented honestly
  - `dashboard.py`: PySide6 UI (lazy import; live video/telemetry, manual aim, deploy/stow, tracking toggle, link status, event log, fire count display — no fire control), `sim.py` / CLI webcam-only simulation mode (works with fake link and synthetic detections; can run `--headless --seconds N`)
  - `calibrate.py` CLI
- `software/tests/` using stdlib `unittest` (pytest not installed); all tests must run with `python3 -m unittest discover -s software/tests -v`. Tests prove no fire/arm path exists from dashboard/network, one press one shot, ARM cycle requirements, heartbeat timeout, PD/target loss/lock, calibration round trip, CSV no-image logging, and protocol round trips.
- `software/requirements.txt` pinned target versions (opencv-python, mediapipe, PySide6, numpy) with note that they are not installed in this environment; core tests must not require them.
- `software/README.md` usage, sim mode, limitations, measured-vs-expected.

## Hardware files (owner: hardware worker)

- `BOM.csv`: every item with qty, specification, limit INR, planned/verified price in INR, Indian supplier link, alternative, status (`UNVERIFIED_PRICE`, `LIMIT_ONLY`, or verified with date). Never invent a product link or price. At minimum use the compact table limits and add relay module/level shifter/608/lazy susan/camera board etc. within the cap; compute planned total + reserve ≤ ₹8,000.
- `hardware/wiring/wiring.md` + `hardware/wiring/wiring_table.csv`: wire colours, gauges (18 AWG servo power, 22 AWG signals), connectors, star ground, fuse, E-stop, ARM relay, dividers, level shifter, physical FIRE cable.
- `hardware/wiring/ovis1_schematic.svg` and `.pdf` (vector/PDF generated with Pillow/Matplotlib) showing power + signal + safety interlock; optionally `ovis1.kicad_sch` only if plausibly valid (mark unverified if KiCad unavailable).
- `hardware/power/power_budget.md` with component current table, realistic peak, worst-case servo stall >5 A warning, capacitor sizing (2200 µF across servo rail), adapter/fuse recommendation.
- `docs/SAFETY.md`, `docs/PROTOCOL.md`, `docs/CALIBRATION.md` can be written by hardware/software workers or orchestrator; coordinate via brief.
- Fit coupon CAD is owned by CAD worker (`cad/`).

## CAD files (owner: CAD worker)

- `cad/params.py` — all dimensions/parameters in mm (including blaster measurements placeholders, servo bodies, pocket sizes, limits, centre of mass assumptions).
- `cad/` part modules, `cad/build.py` rebuilds all; `cad/checks/` automated checks; `cad/export/stl/*.stl` (one per printed part, print-oriented or clearly oriented), `cad/export/step/parts/*.step`, `cad/export/step/ovis1_assembly.step`; coupon `fit_coupon`.
- Printed parts (minimum): `base_drum`(s), `turntable`, `leg` (×3), `foot_pad` (×3, TPU optional; can be part of leg), `tilt_yoke`, `cradle`, `camera_mount` (or integrated), `shell_left`, `shell_right`, `wing_left`, `wing_right`, `front_apron`, `fit_coupon`, plus `ballast_tray`/brackets if useful. Each part one watertight body; every STL fits 220×220×250 bed; report volumes and PLA+/PETG masses.
- Reference envelopes (not printed): MG996R ×3, SG90 ×2, OV2640 camera, WS2812 ring, 608ZZ, 80 mm lazy susan, ESP32-S3 CAM board (approx 45×20×8?) — use documented typical dimensions and note assumptions, blaster envelope, 200 g ballast, relay/level shifter if space allows.
- Checks: STL watertight/winding + single component; fits print bed; static pairwise bbox/interference checks; moving vs static overlaps at pan {−80,0,+80} × tilt {−10,0,+20} × wing {closed,open} (at least representative combinations and say what was checked); cradle/blaster sweep clears yoke/shell/wings within modeled scope; envelope height 300±10, feet circle Ø220, wings open width ≈210, base Ø130, shell dimensions; COM inside support triangle (inradius 110? Wait feet circle Ø220 → inscribed support triangle inradius = 110/2? For equilateral triangle with circumradius 110, inradius 55 mm; compute correctly and check COM inside in all poses incl. tilt). Careful: prompt says feet circle Ø220; support triangle inradius = R/2 = 55 mm. State it.
- `verification.json` with pass/fail and measured numbers; `cad/README.md` or doc explaining scope/limits. No fake passes; if a check fails, fix or report honestly.
- Keep build under ~3–5 min; purge huge temp files.

## Reference code available (read-only helpers; do not copy design)

- `/root/projects/orcas-foam-turret-cad/cad/util.py`, `build.py`, `check_static.py` show CadQuery 2.8 patterns and check code.
- `/root/projects/orcas-foam-turret-cad/tools/render_lib.py` is a Pillow/NumPy CPU triangle renderer (can be reused/adapted for OVIS-1 renders later).
- Do not use any ORCAS/ZAMASU names or assets in OVIS-1.

## Working rules

- Run what you write; show outputs. Never claim a hardware test, compile, price or fit was verified unless it was.
- Separate simulated/software-verified results from physical tests still required.
- Do not ask the user; make reasonable documented assumptions and record open issues.
- Stay within your owned files. Do not edit `BRIEF.md` or other workers' files. Report what you wrote and exact commands/results.
- Phone constraints: avoid long heavy runs; cadquery builds use ~0.5–1 GB RAM. Run one heavy CadQuery build at a time.

---

# WALKING ADDENDUM (user-supplied, added after initial stationary tasks launched)

The user added a walking and waist-turn subsystem. **Build the stationary turret first, then add walking.** The stationary deliverables already in progress remain Phase 1. Phase 2 upgrades the same compact pod to walk on its three legs using a hidden belly disc. Everything below overrides earlier conflicts.

## Walking mechanical concept

- **Always supported by either the belly disc or all three feet** — never balances on two legs.
- **Legs:** the same three visible legs on a Ø220 mm foot circle, 120° apart, one foot pointing backward (−Y). **Each leg now has one MG996R swinging it about a vertical hip axis. Two 608ZZ bearings per hip carry the vertical/radial load; the servo only turns the leg** (servo spline couples to the bearing-supported vertical hip shaft; no servo-shaft side load). Feet Z 0–60 mm nominal, base drum Ø130 Z 60–120 mm retained. Front feet have rubber pads; rear foot has a smooth skid because it mostly drags during forward/reverse steps (expect slip).
- **Hidden belly disc:** a ~Ø90 mm disc under the base drum, centred on the pan axis, hidden when retracted (bottom ≈8 mm above the floor plane, feet on floor). One more MG996R drives the disc vertically through a crank and connecting rod, with **two guide rods** carrying side loads and preventing rotation. The disc travels down 18 mm relative to the body: first 8 mm to the floor, then **10 mm past the feet**, lifting all three feet ~10 mm off the floor. At the supporting position use an over-centre/hard-stop so the ~1.3 kg pod weight is carried by the stop when possible, not continuously by the MG996R; when power is lost while the disc supports, the pod must stay safely supported. When retracted, the unit rests on all three feet. Disc diameter must clear the three hips/legs and stay hidden inside the Ø130 base shadow.
- **Four walking servos:** 3 × hip MG996R + 1 × belly-disc MG996R, all MG996R. Together with pan, tilt, trigger MG996R and 2 × SG90 wings the pod now has **7 × MG996R + 2 × SG90 = 9 servos**.
- **Base layout:** the base drum must now accommodate pan MG996R, 3 hip MG996R with two 608 bearings each, the disc MG996R + crank + two guide rods, 200 g ballast, and wire routing. Retain base Ø130, Z 60–120 mm where feasible; document any necessary local boss below Z=60 for hip bearing housings, and keep the standing assembly within the 300 ± 10 mm height (walking on the disc raises the body ~10 mm: design standing height 300 mm and report the lifted top height, e.g. 310 mm, against the ±10 tolerance).
- **Walking step (non-blocking):**
  1. Lower disc 10 mm past the feet (disc supports; feet lifted off floor).
  2. Swing the legs forward in the air (front legs rotate symmetrically: right hip CCW / left hip CW by β; rear hip neutral or small reposition, documented).
  3. Raise disc so the body settles onto all three feet.
  4. Swing the legs back while feet are planted, pushing the body forward; rear foot skids. Result: body advances, legs return toward neutral.
- **Body turning:** with the disc supporting and legs in the air, swing all three legs by the same local hip angle; settle feet; swing all legs back to neutral while planted, so the body rotates. Target **≈20° of body turn per step**. **Waist turn only** = existing pan servo (turns the head/shell on the turntable), already supported ±80°.
- **Walking targets to measure later:** **2–3 cm/s** on a flat floor, **≈20° body turn per step**, one step cycle roughly 1–1.5 s, small slip. These are targets for bench measurement, never claim as verified without measuring.
- **Stagger servo starts** in firmware so inrush/peak current stays within the 5 V 5 A adapter rating: never start all hip/disc servos simultaneously; insert start offsets (e.g. 80–150 ms) and move the disc alone; document power budget and worst-case stall caveat. PCA9685 outputs cannot be physically disconnected per channel; staggering is command scheduling + slew limits.
- **Power/control leash:** replace the separate 2 m FIRE cable with a **1.5 m leash** carrying **18 AWG servo power wires (5 V + 0 V), the physical FIRE button, and the latching emergency stop**. Keep the separate USB charger for the ESP32-S3 CAM + LED ring, common star ground, 5 A fuse, and the ARM relay that cuts trigger-servo +5 V. Document 18 AWG voltage drop at current and measure rail at the pod. Keep all mains adapters outside the printed enclosure.
- **Leash pendant (optional printable):** a small `leash_pendant` housing the FIRE button, E-stop, and strain relief; only include if time allows, otherwise document inline cable glands.

## Walking controls and safety rules

- **Walking is manual only from the dashboard** (new walk controls: step forward, step back, turn left, turn right, halt/settle; one step per deliberate request/edge; mode must be manual). **Tracking never moves the legs** — no code path from `tracking.py` or the detector to walk commands; prove with a test.
- **Heartbeat loss >300 ms:** immediately stop any walking step, freeze hips, lower/complete the disc to its supporting position (**settle onto the disc**), block firing, disarm; reconnect alone never re-arms or resumes a step — require fresh heartbeat + physical ARM off→on cycle.
- **E-stop:** latching hardware cut of all 5 V servo power still applies, including walking servos. Mechanical safety: if E-stop hits with disc supporting, the disc over-centre stop holds the pod; if on feet, all three feet remain planted. Logic stays powered and reports `ESTOP`; require release + ARM cycle + fresh link before motion.
- **ARM switch:** hardware still cuts trigger-servo power. Walking steps additionally require ARM = on (operator key enables locomotion) and fresh heartbeat and no E-stop/fault; turning ARM off mid-step aborts safely (lower disc to support, stop hips) and blocks further steps until ARM is cycled. Firing while walking is allowed with the physical FIRE button under normal fire rules (armed, heartbeat fresh, no fault/estop, one new press = one 250 ms pull). Aim is steadiest on the disc.
- **Fire rule unchanged:** mechanical FIRE button only, nothing over Wi-Fi can arm/fire, tracking has no trigger path. Walk commands over UDP are allowed (manual mode only) and use the same CRC/token/seq framing; walk fields never fire.
- **Boot:** disarmed, trigger unpowered, wings closed, hips neutral, disc retracted, pan/tilt at rest; before power-up place legs on neutral witness marks and disc retracted by hand (no limit switches/homing specified). Do not auto-home/hot-move legs unexpectedly on boot. Document this setup step and risk.
- **Marked floor area only:** 1.5 m leash reach; never operate near table edges; range officer keeps the area clear. Walking on a table is prohibited; use a marked floor area with backstop for firing.
- **Build order gate:** deliver stationary turret first (Phase 1). Then provide a **rough walking test frame** (`walk_test_rig`, quick/draft print or scrap-wood frame with printed servo/bearing brackets) carrying the four walking servos, crank/guide rods/belly disc and a secured **1.3 kg dummy weight** (e.g. sealed water bottles/steel weights), to test lift/current/steps/turn before printing final walking legs. Include CAD for rough frame or brackets, assembly/test instructions, pass criteria (lift 1.3 kg without stall/reset, repeatable steps, step rate target, approximate turn angle, no tipping). Clearly mark this physical test as not yet run.

## Walking electronics resolution (pin conflict)

Adding four walking servos exhausts the Freenove ESP32-S3-WROOM CAM's free GPIOs (GPIO1,2,14,21,41,42,47 are all already used; 38/39 are SD-shared; 48 is onboard WS2812). Resolution: **add one PCA9685 16-channel 12-bit PWM driver (I2C, 0x40) and move all 9 servo PWM signals to it**:

| PCA9685 channel | Servo |
|---:|---|
| 0 | Pan MG996R |
| 1 | Tilt MG996R |
| 2 | Trigger MG996R (signal only; +5 V still through hardware ARM relay) |
| 3 | Left wing SG90 |
| 4 | Right wing SG90 |
| 5 | Front-left hip MG996R |
| 6 | Front-right hip MG996R |
| 7 | Rear hip MG996R |
| 8 | Belly-disc MG996R |
| 9–15 | unused |

- PCA9685 I2C **SDA = GPIO1, SCL = GPIO2** (pull-ups to 3.3 V; VCC = 3.3 V logic so PWM high ≈3.3 V; V+ terminal may carry main 5 V servo rail; trigger +5 V is still separately switched by the ARM relay; all grounds common). Alternatively power VCC at 3.3 V — verify MG996R/SG90 accept 3.3 V PWM in bench test. Freenove GPIO14, 21, 47 become spare/test pads. GPIO41 LED ring (via 74AHCT125), GPIO42 FIRE, GPIO38 ARM sense, GPIO39 E-stop sense stay unchanged. Document that this replaces the original direct-PWM pin table and why; also explain LEDC timer conflict avoidance with camera XCLK.
- 18 AWG leash power; 1.5 m leash carries FIRE + E-stop + servo supply; separate USB charger powers ESP32 + LED ring; star ground.
- Firmware must use PCA9685 PWM driver (e.g. Adafruit_PWMServoDriver library pinned, or a small I2C driver) with non-blocking trajectories and staggered starts.
- Protocol command JSON extension: optional `"walk"` field with values `"none"`, `"forward"`, `"back"`, `"turn_left"`, `"turn_right"`, `"halt"` (default none). Allowed only in manual mode; edge-triggered one step; never a fire/arm field. Forbidden keys remain `arm`, `fire`, `trigger`, `shoot` — any packet containing them is rejected. Telemetry adds `walk_state`, `walk_step_count`, `walk_hip_deg`, `disc_down`.
- Software reference model/tests add walking state machine, stagger scheduling, link-loss settle, no tracking→walk path, fire-during-walk allowed, ARM-off abort, E-stop behavior.
- Hardware BOM adds 4 × MG996R, 6 × extra 608ZZ (7 total incl. tilt), PCA9685, 2 guide rods/bushings, crank/linkage hardware, leash cable/gland/pendant (optional), extra filament. **Budget conflict must be reported explicitly**: the walking addendum likely exceeds the ₹8,000 cap under the compact limits. Keep stationary BOM within limits and add a clearly separated walking delta/options table; never hide the overage or invent prices.
