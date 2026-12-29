// OVIS-1 firmware configuration (source only; NOT compiled/flashed in this repo build).
#pragma once

#include <Arduino.h>

// Optional local secrets override (copy secrets.h.example -> secrets.h):
#if __has_include("secrets.h")
#include "secrets.h"
#endif

// ---------------- Safety / build status ----------------
// Boot disarmed, no network arm/fire path, physical FIRE only.
#define FW_VERSION "0.2.0-source-uncompiled"

// ------ Pin map: brief-mandated direct safety/status GPIOs (servo PWM is I2C PCA9685) ------
#define PIN_I2C_SDA       1     // PCA9685 SDA
#define PIN_I2C_SCL       2     // PCA9685 SCL
#define PIN_LED_RING      41    // WS2812 data through 74AHCT125 level shifter
#define PIN_FIRE_BUTTON   42    // physical FIRE button to GND, internal pull-up; pressed = LOW
#define PIN_ARM_SENSE     38    // divided ARM-switched servo/motor rail sense (also SD_CMD: microSD EMPTY)
#define PIN_ESTOP_SENSE   39    // divider from E-stop-switched 5 V servo/motor rail: rail up=HIGH, E-stop/fuse loss=LOW (also SD_CLK: microSD EMPTY)
#define PIN_FLYWHEEL_PWM  47    // dual flywheel motor driver PWM/enable; physical ARM/E-stop rail gates motor power. ASSUMPTION: verify GPIO47 is free/usable on the actual FNK0085 board and that PWM=0 is off.
// Remaining spare GPIOs reserved by brief: 14, 21 (kept as inputs).
#define PIN_SPARE_14      14
#define PIN_SPARE_21      21

// FIRE button and E-stop electrical levels (documented in docs/WIRING.md):
#define FIRE_PRESSED_LEVEL   LOW   // button to GND with internal pull-up
#define ESTOP_PRESSED_LEVEL  LOW   // servo rail down / broken sense wire reads LOW = ESTOP (fail-safe)
#define ARM_SENSE_ACTIVE     HIGH

// ---------------- PCA9685 servo driver ----------------
#define PCA9685_I2C_ADDR     0x40
#define PCA9685_OSC_HZ       27000000UL
#define SERVO_PWM_HZ         50

// PCA9685 channels: the single source of PWM for all 10 servos.
// Twin-barrel layout: 3x MG996R (pan, tilt, deploy), 3x SG90 (wing L/R,
// shared twin-pusher feed), 3x MG996R walking hips, 1x MG996R belly disc.
enum ServoChannel : uint8_t {
  CH_PAN = 0,
  CH_TILT = 1,
  CH_FEED = 2,            // shared twin-pusher SG90 on moving carriage bridge
  CH_WING_LEFT = 3,
  CH_WING_RIGHT = 4,
  CH_HIP_FRONT_LEFT = 5,
  CH_HIP_FRONT_RIGHT = 6,
  CH_HIP_REAR = 7,
  CH_BELLY_DISC = 8,
  CH_DEPLOY = 9,          // shared barrel-carriage deploy MG996R (Scotch yoke)
  CH_COUNT = 10,
  CH_UNUSED = 15
};
// Default twin-barrel layout. Pre-existing uncommitted gel-layout code paths
// remain in safety.cpp behind this switch (set 0 for the legacy gel bench).
#define OVIS_TWIN_BARREL_LAYOUT 1

// The legacy deployment state cannot establish the stationary hardware state.
// Reject the incompatible build before it can produce a flashable image.
#if OVIS_TWIN_BARREL_LAYOUT
#error "OVIS-1 release hold: legacy controller incompatible with stationary CAD. See docs/RELEASE_STATUS.md"
#endif

// Safe power-on pulse defaults (microseconds).  Calibrate every endpoint on the
// bench with servo horns removed before attaching linkages.
#define SERVO_US_MIN         500
#define SERVO_US_MAX        2500
#define SERVO_US_NEUTRAL    1500

#define PAN_US_PER_DEG        8.0f
#define PAN_CENTER_US      1500
#define TILT_US_PER_DEG       8.0f
#define TILT_CENTER_US     1500

// Feed/pusher SG90 (shared twin pusher on carriage bridge): hardware
// power-gated by ARM/E-stop rail; logic pushes only during the launch feed
// pulse triggered by a physical FIRE edge.  Pulses are unchanged from the
// former MG996R feed (rest 1500 us, push 1050 us).  Keep mechanical stops so
// FEED_REST_US fully retracts/clears both BB guide channels.
#define FEED_REST_US       1500
#define FEED_PUSH_US       1050
// Flywheel motor driver: 0 = off, 255 = 100% PWM (no tachometer/closed loop).
// Counter-rotation is set by reversed motor wiring/strapping on the driver;
// the exact driver board input polarity must be bench-verified.
#define FLYWHEEL_PWM_DUTY   255

#define WING_CLOSED_US     1450
#define WING_OPEN_US       1650

// Twin-barrel shared carriage deploy MG996R on PCA9685 ch9 (printed crank +
// pin in transverse Scotch-yoke slot, DEPLOY_STROKE target 38 mm).  Pulses
// are within SERVO_US_MIN..SERVO_US_MAX but MUST be bench-calibrated with the
// crank/linkage disconnected first; mechanical stops must prevent overtravel.
// Startup/safe state is stowed; deploy is allowed only after wings settle open.
#define DEPLOY_STOW_US     1700
#define DEPLOY_OUT_US      1000

#define HIP_US_PER_DEG        6.0f
#define HIP_CENTER_US      1500

// Belly disc crank: stowed ~98.5 deg, extended ~56.0 deg -> 42.5 deg stroke.
// Tune these two pulses to the actual crank/link hard stops on the rough rig.
#define DISC_STOW_US       1650
#define DISC_DOWN_US       1400

// ---------------- Timing / safety limits ----------------
#define HEARTBEAT_TIMEOUT_MS 300
#define FIRE_DEBOUNCE_MS      30
// One physical FIRE press latches one launch: spin-up motors -> feed pulse ->
// retract/coast (motors still spinning) -> idle/motors off.  Planning values
// only; tune against real 5 V motors, wheels, 6 mm plastic BBs and feed
// linkage.  E-stop, heartbeat >300 ms loss or ARM loss aborts immediately.
#define FLYWHEEL_SPINUP_MS   350
#define FEED_PULSE_MS        250
// Gel layout: shields open first (motor off), then one short gearbox burst.
#define GEL_OPEN_MS          600
#define GEL_BURST_MS         300
#define FLYWHEEL_COAST_MS    150
#define LAUNCH_TOTAL_MS      (FLYWHEEL_SPINUP_MS + FEED_PULSE_MS + FLYWHEEL_COAST_MS)
// Twin-barrel wing/carriage sequencing (planning values; bench-verify with
// servo horns/linkages free first).  Opening wings waits WING_OPEN_SETTLE_MS
// before commanding deploy; deploy must settle DEPLOY_SETTLE_MS before FIRE
// is permitted.  Closing/faults stow the carriage first and only command
// wings closed after the same DEPLOY_SETTLE_MS stow settle.
#define WING_OPEN_SETTLE_MS  450
#define DEPLOY_SETTLE_MS     450
#define PAN_MIN_DEG         -80.0f
#define PAN_MAX_DEG          80.0f
#define TILT_MIN_DEG        -10.0f
#define TILT_MAX_DEG         20.0f

// Walking gait (Phase 2 addendum)
#define WALK_HIP_DEG          35.0f
#define WALK_TURN_DEG         35.0f
#define WALK_STAGGER_MS      100
#define WALK_DISC_MS         250
#define WALK_HIP_MOVE_MS     350

// ---------------- Wi-Fi AP + UDP + camera ----------------
#define AP_SSID_PREFIX       "OVIS-1-"
#ifndef AP_PASSWORD
#define AP_PASSWORD          "ovis1-turret"  // WPA2; >=8 chars. Override in secrets.h before deployment.
#endif
#define AP_CHANNEL           6
#define AP_MAX_CLIENTS       1

#define UDP_COMMAND_PORT     4210
#define UDP_TELEMETRY_PORT   4211
#define TELEMETRY_PERIOD_MS   50
#define MAX_FRAME_BYTES     1024

// LED ring: 74AHCT125 level shifts GPIO41 to 5 V; firmware caps brightness <=25%.
#define LED_RING_COUNT       16
#define LED_MAX_BRIGHTNESS   63   // 63/255 = 24.7%; hard cap in code <=63 (<=25%)

// Camera stream is WPA2 AP + single client only; no microSD because GPIO38/39
// are ARM/ESTOP sense and the SD slot must remain EMPTY.
// ASSUMPTION: verify this DVP pin map against the actual Freenove FNK0085
// board schematic/silkscreen before flashing.  Pins chosen avoid all brief-
// mandated GPIOs (1,2,38,39,41,42,14,21); GPIO47 is flywheel PWM.
#define CAM_PIN_PWDN        -1
#define CAM_PIN_RESET       -1
#define CAM_PIN_XCLK        15
#define CAM_PIN_SIOD         4
#define CAM_PIN_SIOC         5
#define CAM_PIN_D7          16
#define CAM_PIN_D6          17
#define CAM_PIN_D5          18
#define CAM_PIN_D4          12
#define CAM_PIN_D3          10
#define CAM_PIN_D2           8
#define CAM_PIN_D1           9
#define CAM_PIN_D0          11
#define CAM_PIN_VSYNC        6
#define CAM_PIN_HREF         7
#define CAM_PIN_PCLK        13

#define CAM_FRAME_SIZE      FRAMESIZE_QVGA
#define CAM_JPEG_QUALITY     12
