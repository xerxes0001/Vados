# OVIS-1 wiring notes — stationary tripod (planning)

> **Nothing in this file has been wired, powered or measured.** All nets are
> planning definitions for the stationary 6 mm BB OVIS-1 revision. Read
> [`docs/SAFETY.md`](../../docs/SAFETY.md) and
> [`docs/OPEN_ISSUES.md`](../../docs/OPEN_ISSUES.md) before buying or connecting
> hardware. Projectiles are **6 mm plastic airsoft BBs only**; ANSI Z87.1/EN166
> eye protection, a controlled backstop and fixed wheel guards/enclosures are
> mandatory; never aim at people, eyes or pets; no metal/steel/glass BBs or
> other projectiles; **no velocity or Joule claims**.

Authoritative net list: [`wiring_table.csv`](wiring_table.csv) (72 rows).
Schematic: [`ovis1_schematic.svg`](ovis1_schematic.svg) /
[`ovis1_schematic.pdf`](ovis1_schematic.pdf) (generated from
[`generate_schematic.py`](generate_schematic.py)). Power estimates:
[`../power/power_budget.md`](../power/power_budget.md).

## 1. Component and channel map

| Function | Part | PCA9685 channel | Power source |
|---|---|---:|---|
| Pan | 1× MG996R (ch0) | 0 | E-stop-switched 5 V servo rail |
| Tilt | 1× MG996R (ch1) | 1 | E-stop-switched 5 V servo rail |
| Per-pod feed ×2 | 2× SG90 in parallel | 2 | **ARM relay pole A NO** (+5 V only when E-stop closed and ARM on) |
| Left lateral slide | 1× SG90 (part of pod shield T-rail slide) | 3 | E-stop-switched 5 V servo rail |
| Right lateral slide | 1× SG90 | 4 | E-stop-switched 5 V servo rail |
| Reserved | none | 5–8 | Do not populate; no mobile-base actuators in this design |
| **Reserved/unused** | **none** | **9** | **Do not populate or wire a servo; legacy deploy is removed from CAD and firmware must be reconciled** |

- **6 servos total** (2 MG996R + 4 SG90), all signal wires from one PCA9685 at
  I2C address `0x40` on GPIO1/2, logic VCC 3.3 V only.
- **Electronics location:** the PCA9685, ESP32-S3 CAM board, dual motor driver,
  buck 5V/3V3 and 74AHCT125 are modelled as wall-mounted envelopes inside the
  fixed `tripod_hub` around the vertical pan servo (PCA9685 at −8°, ESP32 at
  188°, driver at 90°, buck at 60°, shifter at 120°). Cad clears them by
  0.25 mm to cap top/top ring; retention (VHB/ties/brackets), insulation,
  strain relief and the harness path are **unmodelled bench items**. The main
  harness exits through the **220° notch** in the hub wall bottom and
  `hub_bottom_cap` rim. Verify leads clear the rotating turntable, pan servo
  and cap screws before powering.
- **Four 5 V brushed motors + four Ø26×9 mm flywheels** in two side pods on
  lateral T-rail slides. Each pod has its upper/lower pair on one H-bridge
  channel (one polarity reversed for counter-rotation).
- Slide SG90s are fixed in the cradle shelves at axes X±60, Y−16.5 mm; feed
  SG90s move with each pod at Y−4 mm and share the ch2 signal and ARM-relayed
  +5 V. Pod harnesses must tolerate **52 mm per-side slide travel**.

## 2. Supplies and protection

Three external supplies, all mains adapters outside the printed enclosure:

1. **Servo rail — 5 V 5 A adapter** → 5 A fuse (S11) → latching 2-pole NC
   E-stop pole A → +5 V servo rail distribution → 2200 µF ≥10 V low-ESR bulk
   cap → pan/tilt/slide SG90s, optional PCA9685 V+, ARM relay coil via physical
   ARM switch, and (through ARM relay pole A NO only) the two parallel feed
   SG90s.
2. **Motor rail — 5 V ≥10 A adapter** → 10 A fuse (S25) → E-stop pole B →
   motor rail → 1500 µF ≥10 V low-ESR + four 100 nF motor caps → ARM relay pole
   B NO → four-motor dual H-bridge driver VM → four motors.
3. **Logic — separate USB charger 5 V ≥2 A** → ESP32-S3-WROOM CAM board, PCA9685
   VCC (3.3 V), motor-driver logic (verify required voltage), 74AHCT125 and
   WS2812 ring. Logic remains powered when both E-stop poles open so E-stop/
   fault telemetry stays available.

All current, thermal, adapter, fuse-holder, E-stop contact and relay-contact
ratings are **UNVERIFIED planning assumptions**. Measure actual motor inrush,
stall/loaded current, servo currents and 5 V sag under load. Never bypass a fuse
or the E-stop.

## 3. Safety/control nets

- **E-stop (S12, 2-pole latching NC):** opens +5 V servo rail (pole A) and +5 V
  motor rail (pole B) in hardware. It is not a logic input alone. Contacts
  planning: pole A ≥5 A DC, pole B ≥10 A DC (prefer ≥15 A DC); verify actual DC
  ratings. Twist-release; release does not re-arm.
- **ARM relay (S13, DPST-NO or two relays with parallel coils/flyback):** coil
  is fed from the E-stop-switched servo rail through the physical ARM key/toggle
  (S14). No GPIO can energize the coil. Pole A NO gates +5 V to the feed SG90
  pair only (A05–A08); pole B NO gates motor driver VM only (M06–M07). Use a
  flyback diode across the coil (A04).
- **ARM sense (A09–A11):** 10 kΩ top / 15 kΩ bottom divider from the
  ARM-relayed feed SG90 +5 V node to ESP32 GPIO38; nominal 3.0 V at 5.0 V.
  GPIO38 is also SD_CMD — **leave the microSD slot empty**.
- **E-stop/servo-rail sense (A12–A14):** 10 kΩ/15 kΩ divider from the
  E-stop-switched servo rail to GPIO39; nominal 3.0 V at 5.0 V. GPIO39 is also
  SD_CLK — leave microSD empty. A blown 5 A fuse or open E-stop pole A pulls
  this sense low and can be reported as `ESTOP`. The 10 A motor rail/fuse and
  E-stop pole B are **not separately sensed**.
- **FIRE (A15–A16):** physical momentary NO pushbutton from GPIO42 to
  star ground only; internal pull-up + 30 ms firmware debounce + 100 nF cap
  near ESP32. 2 m stationary cable with strain relief. No network arm/fire path.
- **Motor PWM (M10):** GPIO47 → driver PWM/EN, 3.3 V logic, with 100 kΩ pulldown
  to star near driver so reset/floating = off. Verify GPIO47 boot state and
  driver PWM=0-off before connecting motors.
- **LED ring:** GPIO41 → 74AHCT125 level shifter → WS2812 DIN with 330 Ω series
  resistor; shifter VCC and ring +5 V from USB logic supply; brightness cap
  ≤25% (`<=~0.24 A` worst-case planning). Tie unused shifter inputs low.
- **Camera:** onboard OV2640/OV5640 FPC connector; SCCB GPIO4/GPIO5, not shared
  with PCA9685 I2C GPIO1/GPIO2. Verify FNK0085 pin map before flashing.
- **Reserved:** PCA9685 ch5–8 and ch9 have **no actuator and no signal wire** in
  this stationary revision. Legacy firmware still emits old deploy/mobility
  commands; do not wire ch9 or power legacy firmware until reconciled.

## 4. Intended FIRE/feed sequence and interlock (planning)

The preserved planning sequence, **not tested on hardware**, is:

1. **350 ms spin-up** — flywheel motors on, feed rest;
2. **250 ms feed pulse** — both feed SG90s at ch2 pulse 1050 µs (rest 1500 µs),
   motors on;
3. **150 ms coast/retract** — feed returns rest, motors coast, then motors off.

One physical FIRE press starts at most one 750 ms sequence; holding does not
repeat and presses before ready are ignored, not queued. Boot is disarmed,
motors off, feed rest, shields closed. E-stop, ARM loss, fatal fault or link
heartbeat loss >300 ms aborts and removes motor/feed drive in hardware (E-stop/
ARM) or firmware/telemetry. The stationary slide/shield-ready interlock still
needs firmware reconciliation and bench verification; do not reuse the old
wing/ch9-deploy interlock.

## 5. Harness and bench-check notes

- 18 AWG flexible wire for servo/motor power (twisted motor leads), 22 AWG for
  signals/sense and short servo pigtails; verify connector/ferrule ratings.
- Keep motor leads/brushes away from I2C, camera FPC and sense/FIRE wires;
  place 100 nF caps at motors and bulk caps near distribution.
- Provide service loops for **pan ±80°, tilt −10°/+20° and slide 52 mm per
  side**. Pod wiring moves with each pod; feed SG90 pair shares ch2 and
  ARM-relayed +5 V; slide SG90 leads stay with the fixed cradle. Verify no
  snagging at T-rails, Scotch yokes, feed cranks, camera arms or shell/bay
  edges through full manual travel.
- **First power-up:** no servos/motors, no BBs, current-limited supplies. Verify
  polarity, E-stop and ARM relay hardware cuts, GPIO38/39 divider voltages,
  PWM=0-off and logic stay-up. Then bench-calibrate with horns/links/wheels
  removed and guards fitted. **No physical test has been run.**
- Firmware/software are legacy pre-existing code with old
  wing/deploy/mobility semantics; see [`docs/DESIGN.md`](../../docs/DESIGN.md)
  §10 and [`docs/OPEN_ISSUES.md`](../../docs/OPEN_ISSUES.md) G3.
