# OVIS-1 budget — stationary tripod baseline

> **NOT QUOTES / NOT PURCHASES.** Every line in `BOM.csv` is a planning
> allocation with `price_status = UNVERIFIED_PRICE` and a `TBD` supplier link
> (no supplier links invented). Real local/online prices, shipping, taxes and
> stock are unknown. This project is **already over the ₹8,000 target** in
> internal planning caps; do not pretend otherwise.

## 1. Planning cap table (S01–S26, `phase=stationary`)

| Category / group | Planning cap (₹, internal allocation) | Rows and scope |
|---|---:|---|
| Electronics | **2,580** | S01 ESP32-S3 CAM; S06 PCA9685 (ch0–ch4 used, ch9 reserved); S07 LED ring; S08 74AHCT125; S23 four-motor driver |
| Servos & mechanical | **1,690** | S02 2× MG996R (pan/tilt) 1,050; S03 4× SG90 (2 slide + 2 parallel feed) 330; S04 608ZZ 60; S05 lazy Susan 200; S26 steel trim ballast 50 |
| Power | **1,120** | S09 5 V 5 A servo adapter 350; S10 USB logic charger 250; S11 5 A servo fuse 100; S15 bulk caps/decoupling 80; S24 5 V ≥10 A motor adapter 340 |
| Safety | **790** | S12 2-pole E-stop 210; S13 DPST-NO ARM relay 150; S14 ARM switch 120; S16 passives/connectors 150; S17 physical FIRE button 90; S25 10 A motor fuse 70 |
| Launcher | **540** | S21 four 5 V brushed motors 440; S22 four flywheels 100 |
| Fabrication & hardware | **1,410** | S18 white PLA+ 600; S19 PETG 600; S20 assorted hardware 210 |
| **Stationary planning cap subtotal** | **₹8,130** | All 26 BOM lines |

- **Add ₹200 internal contingency reserve** → **₹8,330 planning total**.
- Against the **₹8,000 target**: **₹130 over before reserve / ₹330 over with
  reserve** in internal allocations alone.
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
   to the final shell/base/pan mounts; avoid reprints caused by unmeasured
   servo ears.
3. Consolidate filament colors/materials where the design allows; current
   planning estimate is only **265.1 g printed** (PLA+ 68.0 g, PETG 197.1 g),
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
