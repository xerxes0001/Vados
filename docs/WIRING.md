# OVIS-1 stationary wiring and power summary

> **Status: design/source only — nothing has been physically wired, powered or
> measured.** Projectiles are **6 mm plastic airsoft BBs only**; ANSI Z87.1/EN166
> eye protection, a controlled backstop and fixed wheel guards/enclosures are
> mandatory before any powered launcher test; never aim at people, eyes or pets;
> no metal/steel/glass BBs or other projectiles; **no velocity/Joule claims**.

This is the orientation page. The authoritative planning net list is
[`hardware/wiring/wiring_table.csv`](../hardware/wiring/wiring_table.csv)
(72 nets), with detailed notes and interlock tables in
[`hardware/wiring/wiring.md`](../hardware/wiring/wiring.md), the generated
schematic
[`hardware/wiring/ovis1_schematic.svg`](../hardware/wiring/ovis1_schematic.svg) /
[`.pdf`](../hardware/wiring/ovis1_schematic.pdf) and the power estimates in
[`hardware/power/power_budget.md`](../hardware/power/power_budget.md).

## 1. Stationary architecture

- **Two 6 mm BB barrel pods**, one per side, each carried **fully outboard on a
  lateral T-rail slide** with its curved white shield (52 mm travel per side).
  There is **no hinged wing, carriage deploy servo or mobile base**.
- Each pod has a vertical upper+lower counter-rotating flywheel pair: two 5 V
  brushed motors + two Ø26×9 mm wheels, **four motors/four flywheels total**.
- **2× MG996R** (pan ch0, tilt ch1) and **4× SG90** (left/right slide ch3/ch4;
  two per-pod feed SG90s wired **in parallel on ch2**) = **6 servos total**.
- One PCA9685 at I2C 0x40 on GPIO1/2. **Channel map:** ch0 pan MG996R, ch1 tilt
  MG996R, ch2 parallel feed SG90 pair, ch3 left slide SG90, ch4 right slide
  SG90. **ch5–8 have no actuators** in this stationary design; **ch9 deploy is
  reserved/unused — do not populate or wire a servo to ch9**.
- **Electronics bay:** the PCA9685, ESP32-S3 CAM board, dual motor driver,
  buck 5V/3V3 and 74AHCT125 are wall-mounted envelopes inside the fixed
  `tripod_hub` around the vertical pan servo (CAD clearance 0.25 mm to cap
  top/top ring, 0 obstacles). Board retention (VHB/ties/printed brackets),
  insulation and strain relief are **unmodelled bench items**; the main
  harness exits through the **220° notch** in the hub wall bottom and
  `hub_bottom_cap` rim.
- Intended launch/feed timing (planning, unverified): spin-up **350 ms** →
  feed pulse **250 ms** (ch2 rest 1500 µs → push 1050 µs) → coast/retract
  **150 ms** → idle. See §4 for the firmware gate.

## 2. Power architecture (planning only; external supplies)

Three separate external supplies, mains adapters outside the printed enclosure:

1. **Servo rail:** 5 V 5 A adapter → 5 A fuse → latching **2-pole NC E-stop
   pole A** → 5 V servo rail (+2200 µF ≥10 V) → pan MG996R, tilt MG996R,
   left/right slide SG90s, optional PCA9685 V+, ARM relay coil via physical ARM
   switch, and **the feed SG90 pair only through ARM relay pole A NO**.
2. **Motor rail:** separate 5 V **≥10 A** adapter → **10 A fuse** → E-stop
   **pole B** → motor rail (+1500 µF ≥10 V low-ESR + 100 nF across each of four
   motors) → **ARM relay pole B NO** → four-motor dual H-bridge driver VM →
   four motors. Planning estimates ~1.6–4.8 A loaded, ~6–10 A stall/start;
   verify measured inrush and driver ratings (**≥3 A continuous/channel, ≥5 A
   peak/channel, ≥10 A total peak** planning; do not assume a small TB6612-class
   board is adequate).
3. **Logic:** separate USB charger 5 V ≥2 A → ESP32-S3-WROOM CAM, PCA9685 VCC
   (3.3 V only), motor-driver logic (verify voltage), 74AHCT125 and WS2812
   ring. Single star ground.

All adapter current ratings, fuse/contact/relay DC ratings, caps and thermal
margins are **UNVERIFIED planning assumptions**.

## 3. Hardware safety and sensing

- **2-pole latching NC E-stop** cuts both +5 V rails in hardware while USB logic
  stays powered and reports `ESTOP`. Contacts planning: pole A ≥5 A DC, pole B
  ≥10 A DC (prefer ≥15 A DC); verify DC ratings. Release does not auto-arm.
- **DPST-NO ARM relay** coil is fed only from the E-stop-switched servo rail via
  the physical ARM switch (flyback diode; no GPIO can energize it). Pole A
  switches +5 V to the **feed SG90 pair only**; pole B switches the motor rail
  to **four-motor driver VM only**. Slide, pan and tilt servos stay on the
  E-stop-switched servo rail, not on the feed-only ARM branch.
- **Motor rail/fuse and E-stop pole B are not separately sensed** in this
  baseline. GPIO39 divider (10 kΩ top / 15 kΩ bottom) sees the E-stop-switched
  servo rail; GPIO38 divider sees the ARM-relayed feed SG90 +5 V node. Never
  exceed 3.3 V on any GPIO. Optional future motor-rail sense is not fitted.
- **Motor PWM:** GPIO47 → driver PWM/EN (3.3 V logic), **100 kΩ pulldown** to
  star so reset/floating = off; verify GPIO47 boot state and driver PWM=0-off.
- **FIRE:** physical GPIO42 pushbutton to GND only (internal pull-up, 30 ms
  debounce + 100 nF cap); 2 m stationary cable, no network arm/fire path.
- **MicroSD slot MUST stay empty:** GPIO38/39 are ARM/E-stop sense.

## 4. Firmware/software gate and intended interlock (currently OPEN)

The legacy pre-existing firmware/software are **legacy and not reconciled
with this stationary CAD**. They still contain old wing-hinge/deploy and
mobility states and still attempt ch9 deploy pulses. **Do not power servos or
motors from legacy firmware until it is reconciled** to the channel map above:
ch0 pan, ch1 tilt, ch2 parallel feed, ch3/ch4 slide, **ch9 reserved/unused**;
remove/disable old deploy and mobile-base logic; preserve 350/250/150 ms timing
and 1500/1050 µs feed pulse. Bench-verify the intended slide/shield-permit
interlock and abort behavior with horns removed, wheels removed, no BBs and
current-limited supplies.

| Condition | Hardware action | Intended firmware/telemetry behavior (needs reconciliation) |
|---|---|---|
| E-stop pressed | Cuts servo rail (incl. pan/tilt/slide/relay coil) and motor rail | USB logic stays up, reports `ESTOP`; no auto re-arm |
| ARM off | Relay poles open: feed SG90 +5 V and motor driver VM unpowered | Disarmed; abort launch; require ARM LOW→HIGH cycle + fresh link |
| ARM on | Feed SG90 +5 V and motor driver VM enabled (subject to E-stop) | Arms only after observed ARM-low and fresh heartbeat |
| FIRE press | Direct GPIO42→GND only; no network path | One press = one spin-up→feed→coast sequence only when armed, fresh, no E-stop/fault and intended slide/shield pose bench-verified; presses before ready are ignored |
| Heartbeat >300 ms lost | — (network/software) | Abort motors off/feed rest, freeze aim, disarm; require fresh link + ARM cycle |
| ARM loss during launch | Feed SG90 +5 V and motor VM cut in hardware | Abort launch immediately; fresh ARM cycle required |
| 5 A servo fuse opens | Servo rail/relay coil drop | GPIO39 LOW → ESTOP telemetry; logic stays up |
| 10 A motor fuse opens | Motor rail/driver VM drops; servos/logic stay up | **Not separately sensed**; treat as fault, inspect fuse |

## 5. Practical wiring and bench notes

- Use 18 AWG flexible wire for 5 A servo and ≥10 A motor paths (twisted motor
  leads), 22 AWG for signals/sense and short servo pigtails; verify connector/
  ferrule DC ratings and voltage drop.
- Keep motor leads/brushes away from I2C, camera FPC and FIRE/ARM/E-stop sense
  wires; put 100 nF caps close to each motor and 1500 µF near the driver.
- Route service loops through pan ±80°, tilt −10°…+20° and **slide ±52 mm**:
  camera FPC, LED ring, four motor leads, per-pod feed SG90 leads, slide SG90
  leads and slide-crank clearance. No harness or connector may snag on the
  T-rails, Scotch yokes, feed cranks or moving feed SG90 cases. Pod wiring must
  allow 52 mm per-side travel.
- Inside the hub, check that no wire or connector enters the pan servo's
  rotation envelope, the overhead ear clamp bars, the pan washers/E-clips or
  the turntable boss sweep, and that the cap (3× countersunk M3×8) clamps the
  harness at the 220° notch without cutting insulation. Do not coil stiff
  servo/motor leads against the wall-mounted boards.
- **No floor tray, deck, pan mounts or ballast plate wiring** exists in this
  revision; the five boards live in the hub and the only base fasteners are
  the 3 cap screws plus 3×2 leg screws.
- **No mobile base / no worn leash / no ch9 deploy actuator** is part of this
  build. All wiring, current, thermal, fuse, driver, servo, feed, launch and
  slide behavior remains **unbuilt and unbench-tested**; see
  `docs/OPEN_ISSUES.md` and `docs/SAFETY.md`.
