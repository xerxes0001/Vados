#!/usr/bin/env python3
"""Generate the OVIS-1 stationary tripod vector wiring/safety block schematic.

This is a planning block diagram, not a mains-construction drawing or a
manufacturing netlist. The authoritative net list is wiring_table.csv.
Nothing shown has been built, measured or powered. It shows the stationary
twin-pod design: 2x MG996R (pan/tilt) + 4x SG90 (2 lateral slide + 2 parallel
feed), four flywheel motors, separate external 5 V servo/motor adapters and USB
logic, 2-pole NC E-stop cutting both +5 V rails in hardware, DPST-NO ARM relay
gating feed SG90 pair +5 V and motor driver VM only, PCA9685 channels ch0-ch4
(ch9 reserved/unused), physical FIRE, GPIO38/39 sense dividers and GPIO47 PWM.

Run from repo root:
    python3 hardware/wiring/generate_schematic.py
"""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

OUT = Path(__file__).resolve().parent
CSV = OUT / "wiring_table.csv"
NET_COUNT = sum(1 for line in CSV.read_text().splitlines()[1:] if line.strip())

BG = "#f7f8fa"
fig, ax = plt.subplots(figsize=(20, 14), dpi=150)
fig.patch.set_facecolor(BG)
ax.set_facecolor(BG)
ax.set_xlim(0, 200)
ax.set_ylim(0, 140)
ax.axis("off")

RED = "#c0392b"
BLK = "#111827"
ORG = "#d97706"
GRN = "#15803d"
BLU = "#2563eb"
PUR = "#7c3aed"
CYN = "#0e7490"
GREY = "#475569"


def box(x, y, w, h, title, lines=None, fc="#ffffff", ec="#334155",
        title_color="#0f172a", lw=1.5, title_size=9.5, body_size=7.4):
    ax.add_patch(FancyBboxPatch(
        (x, y), w, h, boxstyle="round,pad=0.25,rounding_size=0.9",
        fc=fc, ec=ec, lw=lw, zorder=2))
    ax.text(x + w / 2, y + h - 1.4, title, ha="center", va="top",
            fontsize=title_size, fontweight="bold", color=title_color, zorder=3)
    if lines:
        ax.text(x + w / 2, y + h - 4.6, "\n".join(lines), ha="center", va="top",
                fontsize=body_size, color=BLK, linespacing=1.30, zorder=3)


def arrow(x1, y1, x2, y2, color=BLK, lw=1.7, style="-|>", ls="-", rad=0.0):
    ax.add_patch(FancyArrowPatch(
        (x1, y1), (x2, y2), arrowstyle=style, mutation_scale=11,
        lw=lw, color=color, zorder=1, linestyle=ls,
        connectionstyle=f"arc3,rad={rad}"))


def note(x, y, text, color=BLK, size=7.8, ha="left", weight="normal"):
    ax.text(x, y, text, color=color, fontsize=size, ha=ha, va="center",
            fontweight=weight, zorder=4)


ax.text(100, 136.0,
        "OVIS-1 stationary tripod — planned wiring & safety interlocks",
        ha="center", va="center", fontsize=16.5, fontweight="bold", color=BLK)
ax.text(100, 131.6,
        "PLANNING ONLY — UNBUILT / UNMEASURED / NOT POWERED  |  6 mm plastic airsoft BBs only; ANSI Z87.1/EN166 eye protection, controlled backstop, fixed wheel guards mandatory; no metal/steel/glass BBs; never aim at people/eyes/pets; NO velocity/Joule claims",
        ha="center", va="center", fontsize=8.2, color=RED, fontweight="bold")
ax.text(100, 128.5,
        f"Source: hardware/wiring/wiring_table.csv ({NET_COUNT} planning nets) + docs/WIRING.md + hardware/power/power_budget.md  |  All adapter/fuse/relay/E-stop DC current ratings are planning assumptions — verify before power.",
        ha="center", va="center", fontsize=8.0, color=GREY)

# --- Servo rail chain (top-left/middle) --------------------------------------
box(3, 103, 27, 17, "5 V 5 A servo adapter",
    ["External, mains outside", "enclosure", "UNVERIFIED rating"], ec=RED)
box(36, 103, 20, 17, "5 A fuse + holder",
    ["S11; rated >=5 A DC", "verify DC rating"], ec=RED)
box(62, 101, 31, 21, "2-pole NC E-STOP — pole A",
    ["Latching; cuts servo +5 V", "Pole A contacts >=5 A DC", "USB logic stays up", "Release does NOT re-arm"], ec=RED, lw=2.0)
box(99, 103, 32, 17, "E-stop-switched 5 V servo rail",
    ["+2200 uF >=10 V low-ESR", "GPIO39 10k/15k sense divider", "Direct branches: pan, tilt,", "left/right slide SG90s; ARM coil"], ec=ORG)
arrow(30, 111.5, 36, 111.5, RED)
arrow(56, 111.5, 62, 111.5, RED)
arrow(93, 111.5, 99, 111.5, RED)

# --- Motor rail chain (top-right) --------------------------------------------
box(137, 103, 27, 17, "5 V >=10 A motor adapter",
    ["External, mains outside", "Measure 4-motor inrush", "Planning >=10 A"], ec=RED)
box(169, 103, 24, 17, "10 A fuse + holder",
    ["S25; rated >=10 A DC", "NOT separately sensed", "Blown fuse = fault"], ec=RED)
box(137, 78, 27, 18, "2-pole NC E-STOP — pole B",
    ["Same latching E-stop", "Cuts motor +5 V", "Pole B >=10 A DC", "prefer >=15 A DC"], ec=RED, lw=2.0)
box(169, 78, 24, 18, "ARM relay pole B NO",
    ["COM from E-stop rail", "NO -> motor driver VM only", "Contact >=10 A DC", "prefer >=15 A DC"], ec=PUR, lw=2.0)
box(137, 50, 27, 21, "Four-motor dual H-bridge VM",
    [">=3 A cont / >=5 A pk per ch", ">=10 A total peak planning", "+1500 uF >=10 V + 4x100 nF", "GPIO47 PWM with 100k pulldown", "PWM=0/floating = OFF"], ec=GRN)
box(169, 50, 24, 21, "4x 5 V brushed motors",
    ["Left pod: upper+lower pair", "Right pod: upper+lower pair", "Parallel per H-bridge ch", "Lower leads reversed for", "counter-rotation (verify)"], ec=GRN)
arrow(164, 111.5, 169, 111.5, RED)
arrow(181, 103, 181, 96, RED)
# E-stop link between pole A and pole B boxes (mechanical common actuator)
arrow(93, 101, 137, 87, RED, lw=1.5, style="-", ls="--")
note(115, 93.2, "same 2-pole latching E-stop actuator", RED, 7.4, ha="center")
arrow(164, 87, 169, 87, RED)
arrow(181, 78, 181, 71, RED)
arrow(164, 60.5, 169, 60.5, RED)

# --- ARM relay coil / feed branch --------------------------------------------
box(99, 73, 32, 21, "Physical ARM switch + relay coil",
    ["Coil fed ONLY from E-stop-switched", "servo rail via physical ARM switch", "Flyback diode; no GPIO can arm", "ARM sense via 10k/15k to GPIO38"], ec=PUR)
arrow(99, 84, 131, 84, PUR)  # rail -> ARM switch/coil
box(62, 73, 31, 21, "ARM relay pole A NO -> feed SG90 pair",
    ["+5 V ONLY to both feed SG90s", "(PCA9685 ch2 signal parallel)", "Unpowered when ARM off/E-stop", "Contact >=3 A DC verify"], ec=PUR, lw=2.0)
arrow(131, 76, 93, 76, PUR)
box(36, 62, 20, 21, "2x feed SG90",
    ["Per-pod", "planning:", "1500 us rest", "1050 us push", "24 mm stroke"], ec=BLU)
arrow(62, 72, 56, 72, PUR)

# --- Logic / controller (middle-lower) ---------------------------------------
box(3, 48, 54, 46, "USB logic supply 5 V >=2 A -> ESP32-S3-WROOM CAM + logic",
    ["Separate USB charger (S10); stays up on E-stop",
     "PCA9685 VCC = 3.3 V only, I2C GPIO1/2 @ 0x40",
     "Camera FPC onboard (verify FNK0085 pin map)",
     "74AHCT125 + WS2812 ring GPIO41, <=25% brightness",
     "GPIO38 = ARM-sense (10k/15k)  |  GPIO39 = E-stop servo-rail sense (10k/15k)",
     "GPIO42 = physical FIRE button to GND, 30 ms debounce + 100 nF",
     "GPIO47 = motor driver PWM/EN, 100k pulldown; verify boot OFF",
     "microSD slot MUST stay EMPTY (GPIO38/39 are SD signals)",
     "NO network arm/fire path; physical ARM + FIRE only"], ec=BLU, title_size=8.7, body_size=7.25)
arrow(30, 94, 30, 98, BLU, lw=1.2, style="-", ls=":")
note(33, 96.5, "USB logic independent of E-stop", BLU, 7.0)
arrow(57, 61, 62, 68, BLU, lw=1.2, style="-", ls=":")

# --- PCA9685 channel map + actuators -----------------------------------------
box(98, 35, 45, 34, "PCA9685 channel map (I2C 0x40, 3.3 V logic)",
    ["ch0  Pan MG996R (5 V E-stop rail) -> +/-80 deg",
     "ch1  Tilt MG996R (5 V E-stop rail) -> -10/+20 deg",
     "ch2  Feed SG90 x2 PARALLEL (ARM-relayed +5 V)",
     "ch3  Left lateral slide SG90 (5 V E-stop rail)",
     "ch4  Right lateral slide SG90 (5 V E-stop rail)",
     "ch5-8  RESERVED / unpopulated (no base actuators)",
     "ch9  Legacy deploy RESERVED/UNUSED — NO SERVO"], ec=CYN, lw=2.0,
    title_size=9.2, body_size=7.25)
box(148, 35, 45, 34, "Actuator summary — stationary design",
    ["2x MG996R: pan ch0, tilt ch1",
     "4x SG90: 2 slide ch3/ch4 + 2 feed ch2 parallel",
     "6 servos total; no mobile-base servos",
     "4x 5 V brushed motors + 4x 26x9 mm flywheels",
     "2 side pods on 52 mm lateral T-rail slides",
     "Per-pod feed SG90 at Y-4 mm, crank r12, stroke 24 mm",
     "Slide SG90 at X+/-60, Y-16.5 mm, 26 mm Scotch yoke"], ec=GREY,
    title_size=9.2, body_size=7.25)
arrow(118, 94, 118, 69, CYN)
arrow(143, 52, 148, 52, CYN)
arrow(57, 56, 98, 52, BLU, lw=1.0, style="-", ls=":")
arrow(99, 97, 99, 94, ORG, lw=1.2, style="-", ls=":")

# --- FIRE / timing / gates banner --------------------------------------------
box(3, 5, 190, 27, "Preserved planning launch/feed timing & hard gates (NOT RUN on hardware)",
    ["Intended sequence: 350 ms spin-up -> 250 ms feed pulse (ch2 1500/1050 us, both feed SG90s) -> 150 ms coast/retract -> idle. Physical FIRE only; one press = one sequence; hold never repeats.",
     "Boot DISARMED; E-stop cuts both +5 V rails in hardware and latches ESTOP; heartbeat >300 ms or ARM loss aborts motors/feed and requires fresh link + ARM off->on cycle. Verify all cuts with meters before connecting loads.",
     "GATES: MG996R dimensions PROVISIONAL — measure real servo and re-run CAD before final-printing tripod_hub/hub_bottom_cap/tilt_yoke/cradle; print pan_mount_test_coupon + fit_coupon first. Electronics are wall-mounted envelopes inside the fixed tripod_hub (retention/routing unmodelled bench items); harness exits the 220° notch. S20 hardware contents/lengths/prices UNVERIFIED.",
     "LEGACY FIRMWARE/SOFTWARE STILL CONTAIN OLD WING/DEPLOY/MOBILITY STATES — do NOT power from them until reconciled to ch0 pan, ch1 tilt, ch2 parallel feed, ch3/ch4 slide, ch9 reserved/unused. Preserve unrelated gel/twin-layout work.",
     "No physical print/fit, servo endpoint, E-stop/relay/fuse, powered motion, wheel/feed, containment, camera FOV or velocity/Joule test has been run. 6 mm plastic BBs only; ANSI Z87.1/EN166 eye protection, controlled backstop and fixed wheel guards mandatory."],
    fc="#fff7ed", ec=RED, title_color=RED, lw=1.8, title_size=9.6, body_size=7.35)

fig.savefig(OUT / "ovis1_schematic.svg", bbox_inches="tight", facecolor=BG)
fig.savefig(OUT / "ovis1_schematic.pdf", bbox_inches="tight", facecolor=BG)
plt.close(fig)
print(f"Wrote {OUT / 'ovis1_schematic.svg'} and {OUT / 'ovis1_schematic.pdf'} ({NET_COUNT} nets)")
