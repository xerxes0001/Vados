# OVIS-1 ESP32-S3 firmware — legacy source, NOT reconciled or powered

The default twin-layout configuration is deliberately blocked at compile time.
See the [release review](../docs/RELEASE_STATUS.md).

> **HARD GATE — DO NOT POWER SERVOS/MOTORS FROM THIS FIRMWARE.**
> This directory contains legacy pre-existing ESP32-S3 source from the
> previous twin-layout iteration (published only as an unreconciled planning
> snapshot in Vados). It has **not been compiled or flashed** in
> this stationary rebuild, and it is **not reconciled** with the current
> stationary CAD or wiring plan. Preserve unrelated pre-existing gel/portal/
> stepper/tilt work and the existing `OVIS_TWIN_BARREL_LAYOUT` / gel path when
> cleaning it up.
>
> Projectiles are **6 mm plastic airsoft BBs only**; ANSI Z87.1/EN166 eye
> protection, controlled backstop and fixed wheel guards/enclosures are
> mandatory; never aim at people, eyes or pets; no metal/steel/glass BBs or
> other projectiles; **no velocity/Joule claims**. Nothing here is hardware
> verified.

## 1. Known mismatch vs current stationary CAD/wiring

The stationary CAD removed the mobile base and ch9
carriage deploy and changed the side shields to lateral T-rail slides. The
current source still reflects the older layout:

| Current stationary requirement | Legacy source status |
|---|---|
| PCA9685 **ch0 pan MG996R** | `CH_PAN = 0` — aligns |
| PCA9685 **ch1 tilt MG996R** | `CH_TILT = 1` — aligns |
| PCA9685 **ch2 two parallel feed SG90s**, planning 1500/1050 µs | `CH_FEED = 2` exists, but old single/feed-bridge semantics and comments need review |
| PCA9685 **ch3 left slide SG90** | Source names `CH_WING_LEFT = 3` and still runs old wing-hinge state machine |
| PCA9685 **ch4 right slide SG90** | Source names `CH_WING_RIGHT = 4`; old wing-hinge logic |
| **ch5–8 unused** (no hips/belly disc in stationary design) | Legacy enum/sequencer still has `CH_HIP_FRONT_LEFT=5`, `CH_HIP_FRONT_RIGHT=6`, `CH_HIP_REAR=7`, `CH_BELLY_DISC=8` and mobility logic |
| **ch9 deploy reserved/unused** | Legacy `CH_DEPLOY = 9` still commands carriage deploy/wing interlock; must be removed/disabled and no servo wired to ch9 |
| Launch timing **350 ms spin-up → 250 ms feed pulse → 150 ms coast/retract** | Source retains 350/250/150 ms constants, but old wing/deploy settle interlock still gates FIRE |
| Hardware safety: boot disarmed, E-stop cuts both rails, ARM relay gates feed +5 V/motor VM, physical FIRE GPIO42 only, heartbeat >300 ms abort | Source has related safety logic, never compiled/flashed or hardware-bench-tested; must be reconciled and verified with meters/scopes before powering |

Also inspect/clean legacy terminology in `config.h`, `safety.h`, `safety.cpp`,
`servos.cpp`, `main.cpp` and `protocol.cpp` (protocol may still expose legacy
`walk`/deploy telemetry). Do **not** revert the pre-existing gel path or
twin-layout switch; make a deliberate, reviewed reconciliation.

## 2. Files

| File | Role |
|---|---|
| `platformio.ini` | PlatformIO target/board config (not built here) |
| `include/config.h` | Pin map, PCA9685 channels, timing constants, board assumptions; currently legacy channel comments/enums |
| `include/protocol.h`, `src/protocol.cpp` | UDP/CRC protocol and telemetry source (legacy fields) |
| `include/safety.h`, `src/safety.cpp` | Safety/fire/mobility state machine, E-stop/heartbeat/ARM handling; contains pre-existing gel path switch and legacy wing/deploy/mobility code |
| `include/servos.h`, `src/servos.cpp` | PCA9685 servo/motor PWM output code; currently includes old channels |
| `src/main.cpp` | Startup, GPIO/sense, FIRE/ARM handling and loop |
| `include/secrets.h.example` | Local secrets/Wi-Fi template; keep real secrets local/untracked |

## 3. Intended pin/channel architecture (for reconciliation)

- PCA9685 on I2C GPIO1 (SDA) / GPIO2 (SCL), address `0x40`, logic VCC 3.3 V.
  Channels: **ch0 pan, ch1 tilt, ch2 parallel feed pair, ch3/ch4 lateral slide
  SG90s**; ch5–8 unpopulated; **ch9 reserved/unused**.
- GPIO41 → 74AHCT125 → WS2812 ring; GPIO42 physical FIRE to GND (internal
  pull-up, 30 ms debounce + 100 nF); GPIO47 motor driver PWM/EN with 100 kΩ
  pulldown to star; GPIO38 ARM-sense divider; GPIO39 E-stop/servo-rail sense
  divider; **microSD slot must stay EMPTY** (GPIO38/39 are SD signals).
- Separate external 5 V 5 A servo rail (E-stop pole A), 5 V ≥10 A motor rail
  (E-stop pole B), and USB 5 V logic supply. DPST-NO ARM relay gates only feed
  SG90 pair +5 V (pole A) and four-motor VM (pole B). All current/fuse/contact
  ratings are planning assumptions; see `docs/WIRING.md`.
- Boot state must be disarmed, motors off, feed at rest, no network arm/fire
  path. E-stop/ARM loss/heartbeat loss/fault must abort immediately. Physical
  FIRE only; one press = one 350/250/150 ms sequence; hold never repeats.

## 4. Build/flash status and safe path forward

- **Not compiled, not flashed, no tests on MCU.** Do not run PlatformIO build
  and connect hardware as if verified; first reconcile code and review diff.
- Before any power-up: close CAD/hardware gates in `docs/OPEN_ISSUES.md`
  (measure the purchased MG996R, fit coupons and finalize all MG996R-interface
  parts; verify S20; reconcile channel map
  and remove/disable legacy wing/deploy/mobility logic; confirm slide/shield
  interlock and preserve 350/250/150 timing + 1500/1050 feed pulse). Preserve
  unrelated gel firmware edits and `OVIS_TWIN_BARREL_LAYOUT` path.
- Bench sequence: logic-only USB + current-limited supplies → check GPIO38/39
  divider voltages ≤3.3 V, E-stop both-pole cuts, ARM relay cuts feed +5 V/motor
  VM, PWM=0 off, microSD empty → servo horns/links/wheels removed → calibrate
  endpoints per `docs/CALIBRATION.md` → guards/backstop/eye protection only
  after all checks. **No powered test has been run.**
