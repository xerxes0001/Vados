# OVIS-1 · Component field guide

[Home](../README.md) · [Part atlas](PARTS.md) · [Printing](PRINTING.md) · [Motion](MOTION.md) · [Validation](VALIDATION.md)

The [23 STL designs](PARTS.md) describe plastic shapes. This guide covers the hardware they refer to, from the bearing hidden in the upper frame to the cable plugs that need room behind a board. The S01–S26 records describe a proposed design. No physical build or powered test has been documented.

**Jump to:** [Photographs](#photo-identification) · [What printing omits](#what-printing-omits) · [S01–S26 inventory](#reading-the-project-inventory) · [Inventory gaps](#easily-overlooked-items-and-inventory-gaps) · [Retired references](#retired-replaced-or-never-included) · [Model vs component](#distinguishing-a-model-from-a-component) · [Photo record](#photo-record-for-a-future-build) · [Image credits](#image-credits)

Five things prevent the usual misreadings:

- **23 STLs are not a kit.** They are geometry for printed pieces; the camera board, servos, bearing, driver boards, power supplies, fasteners, motors and steel weights are not in the download.
- **S05 is retired.** The large Lazy Susan bearing has quantity zero. `turntable.stl` is a printed plate, not a bearing.
- **S01 is a camera board, not the bare ESP32-S3 board in the photograph.** Chip, radio module, development board and camera board are different levels of assembly.
- **There is no standalone flywheel.** S22 is four 26 × 9 mm wheels, two per side pod and one per motor. No flywheel STL is supplied.
- **Every quantity and fit is a plan.** No purchase, measurement or power test is recorded for this inventory.

## Photo identification

The four photographs are Wikimedia Commons examples of **component families**, not photographs of Vados parts or a completed build. Their credits and licences are in [Image credits](#image-credits).

| Motion | Mechanical support |
|---|---|
| ![Example small hobby servo](../media/components/Micro_servo.jpg) | ![Example radial ball bearing](../media/components/Ball_bearing.jpg) |
| **Hobby servo (family example).** Rectangular case, mounting ears, splined output with a removable cross horn, and a three-wire lead. The blue micro servo pictured is not identified as either S02 (MG996R) or S03 (SG90), and says nothing about torque, travel, gear material, dimensions or spline fit. The cranks and links on the CAD robot are separate printed shapes, not the horn shown here. | **Ball bearing (family example).** Inner and outer rings with rolling elements between them. The photo shows an **open** bearing with visible balls and cage; S04 is specifically a sealed 608ZZ, 8 × 22 × 7 mm. It is neither the retired S05 Lazy Susan bearing nor the broad printed `turntable.stl` plate. |

| Computing and sensing | Visual feedback |
|---|---|
| ![ESP32-S3 example photographed on paper](../media/components/ESP32-S3_on_paper.jpg) | ![Mini NeoPixel LED examples](../media/components/Mini_NeoPixel.jpg) |
| **ESP32-S3 development board (chip-family example).** A bare board carrying a WROOM-series module, USB sockets and pin headers, with no camera or lens fitted. It is **not** the S01 Freenove camera board; the table below separates the levels of hardware. | **Addressable LED breakouts (family example).** Loose miniature LED boards beside a coin—not a ring. S07 is a planned 16-LED ring; the photograph illustrates the idea of small addressable pixels, not its circular shape, diameter, pixel count or connector. |

### Chip, module, development board and camera board

“ESP32” is used loosely for several different things. S01 names a complete camera-board product, while the photograph shows a simpler development board.

| Level | What it is | What it is not, or what remains open |
|---|---|---|
| **ESP32-S3 chip** | The microcontroller family: processing, memory and wireless peripherals on a chip. | Not a board and not a camera. It has no USB socket, pins or image sensor until placed on a carrier. |
| **ESP32-S3-WROOM module** | A shielded surface-mount module containing the chip, memory variant, clock/radio support and antenna area. | Still a component for a carrier board, not a camera and not a plug-in development board by itself. |
| **ESP32-S3 development board (pictured)** | A breakout PCB around a WROOM module, adding USB ports, regulation, buttons and headers. The photograph has no camera or lens. | Not S01, and not an image sensor. Board name, USB bridge, pin map and dimensions are not established by the photo. |
| **S01 camera board** | The historical line names a Freenove ESP32-S3-WROOM CAM, FNK0085 family, with OV2640 or OV5640 camera, an ESP32-S3-WROOM-1 module and 8 MB PSRAM. | Exact revision, camera variant, pin/connector map, mounting holes, lens envelope and flex-cable clearance are unverified. Another ESP32-S3 camera module counts only if those details are checked. |
| **`camera_mount.stl`** | The printed carrier geometry that positions the camera module on the robot’s right and the LED ring on its left. | No sensor, lens, LED, board or cable. A clear-looking opening in a render does not establish field of view. |

## What printing omits

A beginner who downloads the 23 STLs gets shapes to slice, not a robot. No STL contains a servo, sensor, power supply, wire, bearing, screw, motor, flywheel, firmware or operating mechanism. The printed half is substantial, but it is only half of the plan.

| You get in the 23-STL download | You do not get |
|---|---|
| **23 mesh files:** 5 exterior covers, 6 base/upper-frame shapes, 9 internal pod/feed/slide shapes, and 3 test or optional pieces. In the animation, 20 designs appear as 25 placed instances. | **No S01–S17 or S21–S26 hardware.** The camera board, servo controller, LED ring, level shifter, servos, bearing, supplies, fuses, stop/arm/trigger controls, passives, motors, wheels, driver and steel ballast are absent. S18 and S19 are filament proposals, not shapes. |
| **The printed pieces named in the inventory:** shells, shields, petals, tripod core, legs, turntable, tilt yoke, cradle, camera carrier, pod modules, guard covers, feed cranks and pushers, slide cranks and the trim pocket. | **No ready mechanism or build data.** Fasteners, pins, horns, shaft hubs, wiring, connectors, board supports, insulation, print profiles, tolerances, calibration, software and tested fits are not included. |
| **Three extra prints:** `fit_coupon.stl`, `pan_mount_test_coupon.stl` and optional `foot_pad_stationary_optional.stl`. They are atlas entries only; the two coupons are not installed parts, and no measured coupon results are recorded. | **No complete flywheel set.** There is no flywheel STL among the 23 files. “Printed PETG/TPU or purchased” in S22 is only a planning option, not supplied geometry. |

**No standalone flywheel is hiding in the download.** S22 is a line of four Ø26 × 9 mm wheels: two per side pod, one on each S21 motor, arranged as upper/lower pairs. It is not a single loose wheel, a separate flywheel mechanism or an STL. The `pod_guard_cover.stl` pieces are printed covers, not wheels.

**Mesh review is not build review.** Nineteen of the 23 STLs match their source STEP volumes within 0.1%; `turntable`, `tilt_yoke` and both feed cranks are marked **Review**, and detailed surface checks and print guidance cover only the five exterior pieces. The project treats those five as cosmetic display pieces and records no physical print. The eight-second animation is a rendered group-motion sequence with a drawn BB effect, not a powered hardware demonstration. See the [printing guide](PRINTING.md) and [validation record](VALIDATION.md).

## Reading the project inventory

The cards below preserve all 26 stationary lines of the historical planning BOM, one card per line, in numerical order. Each line is recorded as a proposal, not as a purchase or a tested part. Prices, supplier links and availability claims were unverified and are deliberately omitted.

Read each card in three parts: **Function** (the conceptual job), **CAD context** (where that idea meets the retained geometry, drawings or photographs) and **Uncertainties** (what the evidence does not establish). Where historical notes disagree, the disagreement is reported rather than quietly resolved.

| Lines | Theme | What the group covers |
|---|---|---|
| [S01–S08](#s01s08--computing-motion-and-light) | Computing, motion and light | Camera board, six servos, a few mechanical supports, servo-signal control and the LED indicator |
| [S09–S17](#s09s17--power-protection-and-physical-controls) | Power, protection and physical controls | Separate power inputs, fuses, stop/arm hardware and small interface parts |
| [S18–S20](#s18s20--materials-and-workshop-hardware) | Materials and workshop hardware | Two filaments and the catch-all fastener/wire bundle |
| [S21–S25](#s21s25--launcher-drive-and-its-power) | Launcher drive and its power | Four motors, four wheels, the driver and the dedicated motor supply/protection |
| [S26](#s26--balance-trim) | Balance trim | One small steel ballast provision in the cradle |

### S01–S08 · Computing, motion and light

#### S01 · Camera board

**BOM line:** `1 board` · Freenove ESP32-S3-WROOM CAM (FNK0085) with OV2640/OV5640 camera; an alternative ESP32-S3 camera module is allowed only if verified.

- **Function.** Combines the main computing, wireless connectivity and camera capture on one board family. It is the conceptual “eye” and controller of the upper body.
- **CAD context.** One of five board envelopes in the rotating rear-upper shell bay (`esp32_s3_cam_board`, planned 27 × 52 × 10 mm). A separate camera module sits at the front right eye position on `camera_mount.stl`; the shell has a matching right-hand eye slit. The board envelope moves with the shell, while the eye carrier rides on the tilt cradle.
- **Uncertainties.** The photo shows a bare development board, not this camera board. Exact FNK0085 revision, sensor variant, pin/connector map, board outline, mounting holes, lens envelope, flex-cable path and field of view through the slit are unverified. The historical note requires the microSD slot to stay empty because its pins overlap control/sense functions. Nothing was flashed, powered or measured.

#### S02 · MG996R servos

**BOM line:** `2 pcs` · MG996R servo, 180° class, metal gear; torque and specification to be verified.

- **Function.** The two larger geared position servos serve the main body motions: waist **pan** (turning the upper body relative to the fixed tripod) and cradle **tilt** (moving the upper assembly about a horizontal axis). This stationary revision has no third MG996R for a trigger, deploy or hip.
- **CAD context.** The pan servo stands vertically inside `tripod_core` and couples conceptually to `turntable.stl`. The tilt servo sits on `tilt_yoke` at the tilt axis and couples to the right side of `cradle`; the left side uses the S04 bearing. `pan_mount_test_coupon` and `fit_coupon` are the printed interface checks.
- **Uncertainties.** CAD uses the TowerPro official-datasheet nominal envelope—40.9 × 20.0 × 37.0 mm case, 5.7 mm spline projection, 10.45 mm shaft offset, 54 × 20 mm ears and four Ø4.0 mm holes on a 50 × 10 mm pattern—plus a nominal horn disc. It is not a measurement of a purchased clone. Clone ears, holes and splines vary; the supplied horn’s bolt pattern is not modelled, and the notes leave pan ear/washer installation access unresolved. Travel, torque, current, endpoints and physical fit are untested.

#### S03 · SG90 micro servos

**BOM line:** `4 pcs` · SG90 micro servo, 9 g class: two for the lateral slides and two for per-pod feed.

- **Function.** Four smaller position servos with two distinct roles. Two **slide** servos would move each shield-plus-pod module outward; two **feed** servos would advance each pod’s pusher. The feed pair is planned to share one control channel and act together, not independently.
- **CAD context.** Slide servos sit on fixed shelves of the tilting `cradle` at the sides and act through `slide_crank_*` arms on T-rail shoes, with 52 mm travel planned per side. Feed servos ride on top of each `pod_module_*` and drive `pod_feed_crank_*` and `pod_feed_pusher_*` through a 24 mm planning stroke. The exterior covers on the moving modules are `shield_left.stl` and `shield_right.stl`.
- **Uncertainties.** All four use typical SG90 envelopes, including an assumed 5.3 mm shaft offset and 27 mm ear-hole spacing; actual clones vary and must be checked against the fit coupon. Torque, current, endpoints, stroke and push force are unmeasured. Slide-channel naming conflicts with legacy code, and the CAD rule that both modules be fully deployed before tilt is not implemented in that code. No feed action has been tested.

#### S04 · 608ZZ tilt bearing

**BOM line:** `1 pc` · 608ZZ ball bearing, 8 × 22 × 7 mm, steel, sealed; an equivalent 608-2RS or 608ZZ is conditional on verified dimensions.

- **Function.** The single rolling support on the left side of the tilt axis; the right side is carried by the tilt servo horn. It is the only rolling bearing in the stationary plan—there are no hip or base bearings.
- **CAD context.** A pocket in the left boss of `tilt_yoke` holds the bearing, and the left pivot plate of `cradle` forms the rotating interface. `fit_coupon.stl` includes a bearing pocket and 8 mm shaft gauge. The round plate named `turntable.stl` is a separate printed waist platform, not a bearing.
- **Uncertainties.** The photo shows an open bearing, not the specified sealed 608ZZ. CAD also includes a non-printed 8 mm “stub shaft” reference on this axis, but no separate BOM line or STL defines that shaft, its material or its retention. Axial play, load capacity, wear, lubrication and the printed pocket fit are unverified.

#### S05 · Lazy Susan bearing — retired

**BOM line:** `0 pcs` · Lazy Susan turntable bearing, 80 mm OD × 55 mm ID × 8 mm — marked **NOT USED**.

- **Function.** None in the current stationary revision. It was an earlier concept for a rolling bearing under the rotating waist; the open-tripod revision replaced it with a printed thrust/sliding interface.
- **CAD context.** The waist now uses `turntable.stl` resting on the top ring of `tripod_core`, with the pan servo providing motion and the printed boss/ring locating the parts. There is no large bearing in the 23 STLs.
- **Uncertainties.** This line is retired and is not a required part of the inventory. The printed contact’s friction, lubrication, wear life, tolerances and long-term location are unverified. A lubricant or wear ring is mentioned only as an unverified bench item, not a specified component.

#### S06 · PCA9685 PWM driver

**BOM line:** `1 module` · PCA9685 16-channel, 12-bit PWM driver module (I²C, address 0x40).

- **Function.** A servo-signal expansion board. It lets the main controller command several pulse-width-modulated servos over a shared serial bus. Five logical outputs cover six servos here: pan, tilt, left slide, right slide and the paired feed servos sharing one output. It is neither a power supply nor a motor driver.
- **CAD context.** Modelled only as a 25 × 12 × 62 mm envelope standing in the rotating rear-upper shell bay. Header height, plug access, actual board outline and mounting holes are not represented.
- **Uncertainties.** Only five channels have planned roles; the others are unused, apart from channel 9, which is a reserved legacy deploy channel with no actuator in this revision. Slide-channel labels conflict with legacy code. Logic levels, address jumpers, bus behaviour, heat, retention and cable access are untested, and the legacy firmware is not reconciled with this channel plan.

#### S07 · Addressable LED ring

**BOM line:** `1 pc` · WS2812/NeoPixel 16-LED ring, planning envelope about 28 mm OD × 18 mm ID; an equivalent 5 V addressable ring is the alternative.

- **Function.** A visible status cue made of individually addressable RGB pixels, intended for the robot-left front eye slit. It is a display output, not a sensor, camera or proven illumination source.
- **CAD context.** `camera_mount.stl` has separate provisions for the camera on the robot’s right and the ring on its left, behind the two shell eye slits. The ring is a separate electronic assembly, not part of the printed carrier.
- **Uncertainties.** The photo shows loose breakout LEDs, not a ring. Ring OD/ID, pixel count (16 is a planning figure), opening, connector position, edge clearance on `camera_mount.stl`, brightness limit and visibility through the slit are unverified. The ring envelope is explicitly planning-only.

#### S08 · 74AHCT125 level shifter

**BOM line:** `1 pc` · 74AHCT125 quad level shifter or breakout.

- **Function.** A logic-interface IC or small board that translates the controller’s 3.3 V digital output up to the 5 V logic level expected by addressable LED data. It sits conceptually between the controller and S07; it does not drive servos or motors.
- **CAD context.** Represented as a 15 × 8 × 20 mm envelope among the five rotating-shell board envelopes. Neither the LED ring nor `camera_mount.stl` includes the shifter.
- **Uncertainties.** A bare IC, perfboard build and breakout board have different footprints, pin order and decoupling needs. Logic margins, LED current, wire capacitance, unused-gate handling and thermal behaviour are planning notes only; no board has been selected, mounted or tested.

### S09–S17 · Power, protection and physical controls

#### S09 · 5 V servo adapter

**BOM line:** `1 pc` · 5 V 5 A DC power adapter, mains-powered and external.

- **Function.** The planned higher-current supply for the servo group—pan, tilt, slide servos and the relay/feed branch. It is one of three separate supplies in the historical architecture, alongside S10 logic and S24 motor power.
- **CAD context.** Deliberately outside the printed body, with no enclosure geometry. Any cable from it must cross moving joints to reach the rotating shell or fixed core; the adapter, cord, plug, strain relief and mounting are not modelled.
- **Uncertainties.** “5 V 5 A” is a planning rating, not a measured load. Servo stall and inrush, voltage sag, ripple, connector rating, fuse coordination and thermal margins are unmeasured. There is no battery, UPS or reserve power source anywhere in S01–S26.

#### S10 · USB logic supply and cable

**BOM line:** `1 set` · USB charger, 5 V at least 2 A, plus USB cable.

- **Function.** A separate logic supply for the controller/camera board, PWM board, LED chain and motor-driver logic. The intent is that logic can remain alive and report status while actuator power is cut; it is not a backup battery.
- **CAD context.** External to the printed body. The cable, entry through the shell’s rear pass and strain relief are not modelled, and none of the five internal board envelopes includes power leads. CAD also contains a 5 V/3.3 V buck-converter envelope with no dedicated S-line; see [inventory gaps](#easily-overlooked-items-and-inventory-gaps).
- **Uncertainties.** Actual current draw, the voltage each real board needs, cable resistance, connector type, isolation and whether diagnostics really survive a fault are unverified. No powered test has run.

#### S11 · 5 A servo fuse set

**BOM line:** `1 set` · 5 A servo fuse, inline or PCB fuse holder, and spare fuses.

- **Function.** Planned overcurrent protection for the servo supply branch, distinct from the 10 A motor fuse in S25. It is hardware protection, not a logic input.
- **CAD context.** No fuse, holder or fuse-box geometry is modelled. The electrical plan places it on the servo branch conceptually, but gives no physical location, access or enclosure in the printed parts.
- **Uncertainties.** Holder DC voltage/current rating, behaviour under servo inrush, interrupt capability and spare-fuse specification are unverified. No fuse has been fitted, blown or tested.

#### S12 · Two-pole emergency stop

**BOM line:** `1 pc` · Latching two-pole NC emergency-stop switch (or two ganged NC contact blocks); planning contact ratings at least 5 A DC on the servo pole and 10 A DC on the motor pole, preferably 15 A DC for the motor pole.

- **Function.** The intended primary stop: a mechanical, twist-release latching switch whose two normally closed poles remove both actuator power branches in hardware while leaving the logic supply alive. It is distinct from ARM (S13–S14) and FIRE (S17).
- **CAD context.** No switch geometry, panel, enclosure or tether appears in the 23 STLs or in the CAD collision envelopes.
- **Uncertainties.** Nothing has been wired or tested. DC contact ratings, simultaneity of both poles, release/re-arm behaviour, inductive-load behaviour, enclosure and accessibility are unverified. The note “no 1.5 m leash” means the older walking tether is gone, not that a stop system has been demonstrated. This is a planning concept, not a tested safety system.

#### S13 · Two-pole ARM relay

**BOM line:** `1 set` · Two-pole / DPST-NO 5 V relay (or two 5 V relays with parallel coils and flyback diodes).

- **Function.** A hardware enable gate. Its contacts are intended to pass power to two actuator branches—the paired feed servos and the motor driver—only when its coil is enabled through the physical ARM control. In the plan it is not a logic-controlled relay.
- **CAD context.** No relay board or footprint is modelled. It is a separate device from the PCA9685 (servo signals, S06) and from the motor driver (S23, motor power switching).
- **Uncertainties.** Contact DC ratings, coil current, flyback protection, two-pole simultaneity, mounting and thermal behaviour are unverified. Flyback diodes are mentioned in both S13 and S16, so a parts count can double-count them. No board has been chosen, connected or bench-tested.

#### S14 · ARM key or toggle

**BOM line:** `1 pc` · ARM key or toggle switch.

- **Function.** A physical, human-operated enable distinct from the stop switch and the trigger button. It is intended to authorise the S13 relay path; the plan has no network arming path and expects a fresh manual arming action after boot or a stop.
- **CAD context.** Not represented in CAD; no control panel, key access or enclosure geometry exists.
- **Uncertainties.** Contact rating, coil compatibility, key versus toggle style, panel mounting, cable length, debounce and reset behaviour are unspecified. No arming logic has been tested, and the legacy software is not reconciled with the stationary plan.

#### S15 · Bulk and decoupling capacitors

**BOM line:** `1 set` · Electrolytic bulk capacitors and decoupling set.

- **Function.** Energy reservoirs and local noise suppression: about 2200 µF on the servo branch, 1000–2200 µF on the motor branch, four 100 nF motor capacitors and smaller decoupling for logic/shifter. They smooth transient demand and switching noise; they do not replace adequate supplies.
- **CAD context.** None are modelled. The board envelopes include no capacitor diameter or height, so physical clearance inside the rotating shell is unknown.
- **Uncertainties.** All values and voltage ratings (10 V or higher, low-ESR bulk parts) are planning assumptions. Polarity, ripple current, ESR, surge, placement and thermal life are untested. The motor-bulk target differs between S15’s 1000–2200 µF range and the wiring notes’ 1500 µF figure.

#### S16 · Passives and connector kit

**BOM line:** `1 set` · Resistors, diodes, connectors and passives kit.

- **Function.** Small interface parts that make sensing and control practical: divider resistors to bring 5 V branch states within logic range, a debounce capacitor for the trigger, a motor-PWM pull-down, relay flyback protection, headers, connectors and heat-shrink. It is distinct from S08 (level translation) and S15 (bulk capacitance).
- **CAD context.** None are printed or individually modelled. Connector bodies, wire bends and their space are explicitly listed as unmodelled bench items.
- **Uncertainties.** The BOM’s 10 kΩ/15 kΩ dividers, 100 nF debounce capacitor and 100 kΩ pull-down are planning values, not measurements. Connector types, quantities, current ratings, crimp quality, logic-level margins, divider tolerance and flyback sizing are unverified; flyback parts overlap S13. No continuity or functional test is recorded.

#### S17 · Physical FIRE pushbutton

**BOM line:** `1 set` · Momentary normally open FIRE pushbutton plus 2 m stationary cable.

- **Function.** The planned single physical trigger input: a momentary normally open button on a trailing 2 m cable, separate from ARM and stop. It is unrelated to the playback buttons in the HTML viewer, which has no connection to hardware. The plan excludes a network firing path.
- **CAD context.** No button, cable or gland geometry appears in the STLs. The 2 m lead is a stationary control cable; it is not a tether holding the robot, unlike the earlier walking “leash” concept.
- **Uncertainties.** Button style, strain relief, connector, debounce and noise immunity are untested. The trigger is intended to depend on armed/fault-free state and the fully deployed slide pose, but legacy code lacks that interlock. No hardware trigger action has been tested, and this guide provides no procedure for doing so.

### S18–S20 · Materials and workshop hardware

#### S18 · White PLA+ filament

**BOM line:** `1 spool` · White PLA+ filament, 1.75 mm; “1 kg or enough” is a planning unit, not a measured requirement.

- **Function.** The proposed appearance material for the two shells, two side shields, three petals and `camera_mount.stl`. White is a design/reference choice; the renders simulate a finish and are not photographs of printed plastic.
- **CAD context.** These exterior designs are the best-characterised meshes in the repository, but the historical mass report’s roughly 74 g PLA+ share is only a volume-times-planning-factor estimate. The shell has no front service aperture or apron; `camera_mount.stl` is geometry only.
- **Uncertainties.** No spool has been weighed, no print profile validated and no exterior print recorded. Wall thickness, layer strength, colour match, warp, support marks and surface finish are unknown. The [printing guide](PRINTING.md) covers the five cosmetic exterior pieces only and does not qualify a structural or functional build.

#### S19 · PETG filament

**BOM line:** `1 spool` · PETG filament, 1.75 mm; “1 kg or enough” is likewise a planning unit.

- **Function.** The proposed structural material for `tripod_core`, the three legs, `turntable`, `tilt_yoke`, `cradle`, both pod modules and guard covers, feed and slide cranks, pushers, the trim-ballast pocket and the two fit coupons.
- **CAD context.** These parts carry the load paths and interfaces in CAD. The historical mass report’s roughly 178 g PETG share uses a 0.48 structural planning factor; it is not a slicer result.
- **Uncertainties.** No PETG part has been printed, measured or loaded. Layer orientation, hole shrinkage, thread strength, creep, impact and stiffness are unverified. The notes describe dark structural parts, but colour and exact print profile are proposals, not tested specifications.

#### S20 · Fasteners, wire and general hardware

**BOM line:** `1 set` · Fasteners, pins, wire, feet and general hardware: M2/M3 screws, nuts, washers, crank pins and retainers, 22 AWG signal wire, 18 AWG motor leads, connectors/ferrules, rubber/felt feet, crimps, heat-shrink and ties.

- **Function.** The catch-all bundle that would turn printed shapes and loose components into an assembly. It spans threaded fasteners, retaining pins, wiring, electrical connectors and foot friction/trim.
- **CAD context.** CAD models holes and pockets but not the hardware. The note’s itemised M3 tally reaches **45 screws and eight 0.5 mm washers** across pan/tilt ear mounts (8), leg roots (6), shell seam (5), shell bottom lugs (4), yoke base (4), shield arms (4), petals (6) and guard covers (8). M2 holes exist on `camera_mount.stl`, but no M2 screw tally is given. `foot_pad_stationary_optional.stl` is a separate optional TPU pad.
- **Uncertainties.** Nothing in the bundle is measured or checked; lengths, head clearances, thread engagement, wire lengths, pin retention and foot friction are unresolved. The line title includes “springs” and “braid”, yet the same note says no hinge pins, springs or carriage hardware are required and the content list names no braid. It also says nuts, M3×12 machine screws, floor-cap screws and 220° notch hardware are not needed. Treat “45 screws” as arithmetic in a planning note, not a validated kit list.

### S21–S25 · Launcher drive and its power

#### S21 · Brushed DC motors

**BOM line:** `4 pcs` · 5 V brushed DC motor, 130/180 class, for flywheel drive; about 20 × 22 mm planning envelope.

- **Function.** Four small brushed motors, two per side pod, intended to spin four separate wheels as upper/lower counter-rotating pairs. They are distinct from the six servos and are not an AEG motor or gearbox.
- **CAD context.** Modelled as simple cylindrical references outboard of the wheels inside each `pod_module_*`, with the guard cover over the pod. Terminals, suppression capacitors, wire routing and motor-to-wheel hubs are not detailed.
- **Uncertainties.** Shaft diameter/length, mounting, wheel fit, polarity/rotation pairing, speed, torque, no-load/loaded/stall current, heating and lifetime are unknown. No motor has been measured or spun; CAD checks geometry only, not whether a wheel pair can move anything.

#### S22 · Flywheels

**BOM line:** `4 pcs` · Flywheel, planning size 26 mm diameter × 9 mm wide; printed PETG/TPU or purchased.

- **Function.** Four wheels in total, not one standalone flywheel: two vertically stacked wheels in each side pod, each on its own S21 motor, intended to form an upper/lower counter-rotating pair. They are the rotating elements of the twin-pod subsystem, enclosed by printed `pod_module_*` housings and `pod_guard_cover.stl` panels.
- **CAD context.** Modelled only as reference cylinders at the wheel positions. There is **no flywheel STL among the 23 files**, so “printed PETG/TPU” is an option without supplied geometry. The 26 × 9 mm size and 5.6 mm dry gap against a 6.0 mm BB are planning geometry, not a tested nip.
- **Uncertainties.** No wheel has been measured, balanced, printed or spun. Hub/shaft fit, concentricity, balance, material choice, pinch behaviour, containment, feed reliability and launch outcome are unverified. The historical scope names 6 mm plastic BBs only and makes no velocity or energy claim. The S22 cell also contains the phrase “stowed spring Y32 mm”, which has no counterpart in current CAD or design notes; S20’s note says springs are not required, so it reads as an unexplained stale fragment rather than a specified part.
- **Do not misread this line.** S22 does not describe a complete launcher, a stand-alone wheel, a flywheel STL, or a spring-loaded mechanism.

#### S23 · Four-motor driver

**BOM line:** `1 module` · Four-motor dual H-bridge or MOSFET driver board (or two dual boards).

- **Function.** The power-switching interface for S21: a two-channel driver planned so each channel serves one pod’s pair of motors. It is distinct from the PCA9685 (servo signals, S06); it would handle the higher motor currents and direction.
- **CAD context.** Represented by one 8 × 24 × 18 mm planning envelope on the right rear flank inside the rotating shell, separate from the S06 and S01 envelopes. Its terminals, heatsink and actual board shape are not modelled.
- **Uncertainties.** Planning targets of at least 3 A continuous and 5 A peak per channel, 10 A total peak, flyback protection and 3.3 V-compatible logic are assumptions, not verified selections. Motor inrush, channel pairing/polarity, thermal rise, voltage drop and connector current ratings are untested. No board has been chosen, powered or loaded.

#### S24 · 5 V motor adapter

**BOM line:** `1 pc` · 5 V at least 10 A DC motor power adapter, mains-powered and external.

- **Function.** Dedicated motor supply, separate from S09 (servo) and S10 (logic). The BOM’s planning estimates are about 1.6–4.8 A loaded and 6–10 A stall for four motors; 10 A is a planning estimate, not a measurement.
- **CAD context.** External, unmodelled and outside the printed enclosure. Its cable, plug, entry, strain relief and physical placement are not in the 23 STLs.
- **Uncertainties.** Actual inrush may exceed the planning fuse and contact assumptions; the BOM itself warns that its current allowance may be too low. Supply sag, ripple, thermal margin, cord/connector rating, fuse-holder DC rating and coordination with S12/S25 are unverified. No motor supply has been operated.

#### S25 · 10 A motor fuse set

**BOM line:** `1 set` · 10 A motor fuse, inline or PCB holder, and spare fuses.

- **Function.** Overcurrent protection for the motor branch only, kept separate from the 5 A servo fuse (S11). It is hardware protection for the S24/S23 path, not a logic-controlled cut-off.
- **CAD context.** No fuse or holder geometry is modelled. The notes say the motor rail/fuse is not separately sensed, unlike the planned servo/ARM sense points.
- **Uncertainties.** Fuse-holder DC rating, 10 A time-current behaviour, motor start-up survival, interrupt rating and spare specification are unverified. No fuse has been installed, opened or fault-tested.

### S26 · Balance trim

#### S26 · Steel trim ballast

**BOM line:** `1 set` · Steel trim ballast for the captive rear cradle pocket, CAD planning mass 35.2 g (planning zone about X ±16, Y −46 to −39, Z 208–228 mm in the body frame).

- **Function.** Balance trim for the tilting cradle, not cosmetic trim. About 35 g of steel is planned for the rear cradle pocket to bring the cradle group’s centre of mass within the planned 15 mm tilt-axis target. The historical report estimates 10.84 mm from the axis; the BOM line states 10.5 mm.
- **CAD context.** The cradle includes a rear ballast shelf/pocket for this mass; CAD treats the ballast as a reference block, not printable geometry. The earlier roughly 200.6 g steel floor plate and floor tray were removed with the open tripod base. S26 now means only the rear cradle trim.
- **Uncertainties.** Piece shape, steel type, count and exact mass are unspecified; no dedicated fastener or retention method is listed. “Captive” is an intention, not a tested feature. Stability, centre-of-mass position, foot contact, tilt clearance and retention are CAD estimates only and remain unverified.

### Easily overlooked items and inventory gaps

These items sit between rows, appear only as geometry, or are missing from the 26-line inventory:

- **A 5 V/3.3 V buck converter with no BOM line.** CAD carries five board envelopes in the rotating rear-upper shell: S01, S06, S23, S08 and `buck_5v_3v3` (15 × 8 × 20 mm). No S-line specifies that converter, so its need, rating and ownership are unresolved.
- **The 8 mm stub shaft with no BOM line.** The notes and reference model put an 8 mm shaft through the S04 bearing into the left cradle pivot, but no S-line gives its material, retention or source, and no STL exists. `fit_coupon.stl` tests a hole size, not a shaft solution.
- **Flywheel hubs or collets.** S21 and S22 only say the motor shaft and wheel must match; no hub, adapter, collet or fastener is listed. A printed wheel would still need a modelled hub and verified shaft fit.
- **MG996R horns and fixing pattern.** The horns are assumed to come with the servos; CAD reduces them to a nominal disc. No separate line or STL covers their spline or screw pattern, and the coupling is unverified.
- **Board retention, insulation and harness support.** The S20 catch-all mentions ties and heat-shrink, but board standoffs or brackets, insulation and strain relief are not individually specified or modelled. Board retention and the harness path are described as unmodelled bench items; five envelope boxes passing clearance checks do not prove that real boards, connectors and wires fit.
- **Three external supplies, no battery.** S09, S10 and S24 are separate mains/USB units. No battery or UPS is listed, and the supplies have no enclosure, mounting, cable-entry or strain-relief geometry anywhere in the inventory or CAD.
- **Coupons and pad are not installed parts.** `fit_coupon.stl` and `pan_mount_test_coupon.stl` have zero installed quantity; `foot_pad_stationary_optional.stl` is optional. No measured coupon outcome is recorded, and the pan coupon does not verify ear thickness, underside height, spline or horn.

### Retired, replaced, or never included

Several historical names survive in old files, comments or legacy code, but are not part of the current stationary 23-STL release.

| Historical reference | Where it appeared | Status here |
|---|---|---|
| **S05 Lazy Susan bearing**, 80 × 55 × 8 mm | BOM, quantity 0 | Retired. Replaced by printed `turntable.stl` riding on `tripod_core`; no large rolling bearing is required. |
| **`base_tray.stl`, `base_deck.stl`, `pan_mount_left.stl`, `pan_mount_right.stl`** | Earlier stationary CAD revision | Removed before the open-tripod revision. None is among the 23 STLs. |
| **`tripod_hub.stl`, `hub_bottom_cap.stl`** | Intermediate hidden-hub revision | Also removed. The open `tripod_core.stl` takes their place; neither file is in the current download. |
| **Roughly 200.6 g floor ballast plate and floor tray** | Earlier base design | Removed. S26 now refers only to the 35.2 g rear cradle trim; the support-triangle estimate is CAD-only. |
| **Old pan-stack hardware:** 4× M3×12 screws, 4× nuts, 8× washers, plus floor-cap screws and the 220° hub notch | Earlier BOM and CAD | Superseded by the open-core mount. The current S20 line uses different fasteners and says none of those old parts is needed. |
| **Walking delta W01–W09:** mobile base and drive drum, four extra MG996R servos for three hips and a belly disc, six more 608ZZ bearings, guide rods, tether/leash and walking rig | Older repository direction | Not in the stationary BOM or the 23 STLs. “No 1.5 m leash” in S12 records this removal. |
| **Hinged wings, wing SG90s, carriage/deploy hardware, channel-9 deploy servo, trigger MG996R and earlier stock trigger** | Early sentry revision and legacy code | Replaced by lateral T-rail slides and the twin-pod plan. PCA9685 channel 9 has no actuator; legacy code still contains deploy logic and is not reconciled. No parts are supplied. |
| **Front apron, apron magnets and front service aperture** | Earlier wing/apron design and old turret remnants | Removed. The current closed shell has neither a service aperture nor a front apron; the current BOM mentions them only as explicit absences. |
| **Rotary gel feeder; portal, stepper, tilt-block and walking projects** | Separate work in the wider development history | Outside Vados and absent from S01–S26. The historical component scope names 6 mm plastic BBs, not gel beads. |

Two wording traps remain in the historical BOM itself. S22’s “stowed spring Y32 mm” has no matching spring, and S20’s title says “springs” and “braid” while its note says springs are not required and lists no braid. Neither should be turned into an extra part without fresh evidence. Some BOM coordinates also use body-frame values while the same cells call them “world”; use the [part atlas](PARTS.md) measurements for dimensions.

## Distinguishing a model from a component

![Historical frame models and camera carrier](../media/structure.png)

The image shows six retained CAD designs: `tripod_core`, `leg_stationary`, `turntable`, `tilt_yoke`, `cradle` and `camera_mount`. They are meshes arranged to resemble a frame, not photographs of hardware. A shape can be valid and still be the wrong thing to count as a component.

| Shape or part | What it is | What it is not |
|---|---|---|
| **`camera_mount.stl`** (thin bar with tabs and holes) | The printed carrier for the camera and LED ring, mounted on the tilt cradle at eye height. | Not S01, not an image sensor, not a lens, not the LED ring. Its holes and bar do not prove camera alignment, cable reach or field of view. |
| **`turntable.stl`** (shallow round plate) | Printed waist platform sitting on the fixed `tripod_core` ring and rotating with the shell/yoke group in the model. | Not S05, not a bearing, and not the fixed tripod core. Contact friction, retention and wear are unverified. The file is also marked **Review** in the atlas. |
| **`tilt_yoke.stl`** (upright on a round foot) | Upper-body pedestal seated on the turntable: carries the tilt MG996R, upper/lower ear clamps and the left bearing boss. | Not the moving cradle and not the bearing itself. Pocket fit, horn coupling and physical clearance are untested; the file is marked **Review**. |
| **`cradle.stl`** (open rectangular skeleton) | The tilting frame that carries the T-rails, slide servos, camera arms, ballast shelf and pivot plates. | Not an electronics tray with modelled board mounts; board retention is unplanned geometry. |
| **`leg_stationary.stl` × 3, `petal.stl` × 3 and `foot_pad_stationary_optional.stl`** | Three roles: the printed structural leg defines the tripod stance; the white petal is a cover on that leg; the optional pad is a separate TPU contact shape, quantity zero in the animation. | The petal is not the leg or a moving shield; the leg is not a walking hip; the pad is not included installed. None of their fits is measured. |
| **`pod_guard_cover.stl`** (broad plate with two scallops, two placed instances) | A printed cover over the wheel bay of each pod module. | Not a wheel, not a motor and not the exterior `shield_left`/`shield_right` covers. Its containment ability is unproven. |
| **S22 flywheel × 4** | Four reference cylinders inside the two pods, one per S21 motor. | Not a single standalone flywheel, not an STL and not a tested spinning assembly. |

Three swaps cause most confusion:

- **Camera carrier ≠ camera ≠ controller board.** The carrier is printed; S01 is a board and sensor; the photo is a different bare development board.
- **Leg ≠ petal ≠ pad; guard ≠ wheel.** An outer cover, a structural strut and an optional contact pad are three separate things, just as a guard cover does not spin.
- **Turntable ≠ tripod core ≠ bearing.** The plate rotates with the upper body; the open hub stays with the legs; the retired S05 bearing would have been a third, purchased rolling element.

The animation shows only group motion—upper-body pan, side-module slide and cover closure—plus a drawn BB overlay, all assigned in software. It has no collision solver, sensor feedback, launcher physics or hardware connection, and it does not demonstrate independent tilt, feed or wheel motion.

## Photo record for a future build

No physical build or measured component is documented in this repository. If a builder later wants evidence that another person can check, pair every photograph with numbers and a source identity. Useful fields are:

| Record | What to capture |
|---|---|
| **Identity** | S-line ID, maker, part number and revision; for S01 record the exact board revision, camera module marking and connector layout; for servos, record the case label and supplied horn. A photograph of packaging or a listing is not a measurement. |
| **Form and scale** | Top view with a rigid ruler or scale bar in the same plane; a side view showing protrusions, mounting ears, connectors, lens or shaft; a close-up of the connector area. For PCBs, photograph both sides. A coin beside a part is not a scale. |
| **Measured dimensions** | With calipers: case or board L × W × H, mounting-hole spacing and diameter, shaft or spline, horn pattern, bearing OD/ID/width, wheel OD/width and hub bore. Record the actual value and where it was taken; do not write only “fits”. |
| **Printed-part record** | STL filename, SHA-256 checksum, material and colour, slicer/profile reference, orientation and scale, measured extents, photos of the visible face and bed-facing underside, and coupon results. Use the [trial log](../data/print-log.csv) for print fields and measured values. |
| **Fit evidence** | Dry-fit observations with mating parts shown side-on, the actual fastener or pin used, visible gaps, rub marks, binding or cracking. Keep rejected coupons and negative results too. |
| **Boundary of the record** | A static fit photograph does not validate powered motion, electrical safety, feeding or launching. No such tests are recorded here, and this guide does not prescribe them. |

The atlas cards in [PARTS.md](PARTS.md) are rendered views at independently scaled sizes, not calibrated photographs. Use [Printing and inspection](PRINTING.md) for exterior print-log fields and [Validation](VALIDATION.md) for the checks already performed on the files.

## Image credits

The following Wikimedia Commons photographs were resized and re-encoded as JPEGs. Each copy remains under its linked Creative Commons Attribution–ShareAlike license. Follow the source links for the originals and their history.

| Original | Creator | License |
|---|---|---|
| [Micro servo](https://commons.wikimedia.org/wiki/File:Micro_servo.jpg) | oomlout | [CC BY-SA 2.0](https://creativecommons.org/licenses/by-sa/2.0/) |
| [Ball bearing](https://commons.wikimedia.org/wiki/File:Ball_bearing.jpg) | Solaris2006 | [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/) |
| [ESP32-S3 on paper](https://commons.wikimedia.org/wiki/File:ESP32-S3_on_paper.jpg) | VectorVoyager | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) |
| [Mini NeoPixel](https://commons.wikimedia.org/wiki/File:Mini_NeoPixel.jpg) | Tristan Robitaille | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) |

The [project license](../LICENSE) does not grant rights to third-party photographs. Part cards, [front and rear views](../media/front-rear.png), assembly images, sections and playback frames are digital illustrations derived from the project meshes.
