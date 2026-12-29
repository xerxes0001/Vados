# OVIS-1 budget — stationary tripod baseline

> **NOT QUOTES / NOT PURCHASES.** Every priced line in `BOM.csv` is a planning
> allocation with `price_status = UNVERIFIED_PRICE` and a `TBD` supplier link
> (no supplier links invented); S05 is removed (`NOT_USED`, ₹0). Real local/online prices, shipping, taxes and
> stock are unknown. With the ₹200 contingency reserve the internal planning
> allocation is **₹130 over the ₹8,000 target** (₹70 under before reserve);
> do not pretend otherwise.

## 1. Planning cap table (S01–S26, `phase=stationary`)

| Category / group | Planning cap (₹, internal allocation) | Rows and scope |
|---|---:|---|
| Electronics | **2,580** | S01 ESP32-S3 CAM; S06 PCA9685 (ch0–ch4 used, ch9 reserved); S07 LED ring; S08 74AHCT125; S23 four-motor driver |
| Servos & mechanical | **1,490** | S02 2× MG996R (pan/tilt) 1,050; S03 4× SG90 (2 slide + 2 parallel feed) 330; S04 608ZZ 60; S05 lazy Susan 0 (**removed** — printed turntable bears on the tripod_hub top ring); S26 steel trim ballast 50 |
| Power | **1,120** | S09 5 V 5 A servo adapter 350; S10 USB logic charger 250; S11 5 A servo fuse 100; S15 bulk caps/decoupling 80; S24 5 V ≥10 A motor adapter 340 |
| Safety | **790** | S12 2-pole E-stop 210; S13 DPST-NO ARM relay 150; S14 ARM switch 120; S16 passives/connectors 150; S17 physical FIRE button 90; S25 10 A motor fuse 70 |
| Launcher | **540** | S21 four 5 V brushed motors 440; S22 four flywheels 100 |
| Fabrication & hardware | **1,410** | S18 white PLA+ 600; S19 PETG 600; S20 assorted hardware 210 |
| **Stationary planning cap subtotal** | **₹7,930** | 25 priced BOM lines + S05 at ₹0 (removed) |

- **Add ₹200 internal contingency reserve** → **₹8,130 planning total**.
- Against the **₹8,000 target**: **₹70 under before reserve / ₹130 over with
  reserve** in internal allocations alone.
- The hidden-hub revision removed the 80 mm Lazy Susan bearing (S05, ₹200) and
  the 200.6 g steel floor ballast plate from the base: the fixed `tripod_hub`
  and flush `hub_bottom_cap` replace the old tray/deck/split pan mounts, and
  the printed turntable rotates directly on the hub top ring. No new BOM row
  or price was added for the hub/cap (they use the existing PETG allowance).
- The mobile-base delta rows (W01–W09) have been **removed**; there is no
  mobile base, hip/ disc hardware, extra bearings, guide rods or leash in this
  build. No hidden add-on budget is claimed.
- High-current driver, ≥10 A adapter, fuse holder/contacts, servo currents and
  connectors may be understated. Measure before buying/using; do not treat any
  cap as a verified price or rating.

## 2. Cost-control levers (planning discussion, not savings claims)

1. Reuse verified owned MG996R/SG90/motors/bearings/fasteners where they match
   measurements; buy only after physical checks pass.
2. Print `fit_coupon` and `pan_mount_test_coupon` before committing filament
   to final MG996R-interface parts (`tripod_hub`, `hub_bottom_cap`,
   `tilt_yoke`, `cradle`); the CAD uses the TowerPro official-datasheet
   nominal MG996R envelope, not a measurement of the purchased clone, so
   caliper-measure the servo and re-run CAD before final parts.
3. Consolidate filament colors/materials where the design allows; current
   planning estimate is **276.4 g printed** (PLA+ 68.8 g, PETG 207.6 g),
   but slicer/support/waste masses are not measured.
4. Do not buy spares/parallel mobile hardware; excluded rotary gel feeder and
   portal/stepper work are out of scope.
5. Prices in `BOM.csv` remain `UNVERIFIED_PRICE`; replace only with real
   verified quotes before making a purchase decision.

## 3. Tooling and test cost caveats

- FDM printer, slicer, multimeter, current-limited supply, soldering/connectors
  and safety gear (ANSI Z87.1/EN166 eye protection, controlled backstop, guards)
  are assumed available/owned outside this BOM; their cost is not included.
- No purchase links are invented; no vendor, stock or price is verified.
- If actual quotes exceed the cap, reduce scope or choose verified lower-cost
  equivalents **after** torque/current/dimension checks — do not bypass fuses,
  E-stop/relay ratings, wheel guards or the 6 mm plastic-BB-only safety scope.
