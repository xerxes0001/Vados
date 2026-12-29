#include "servos.h"
#include <Wire.h>
#include <math.h>

static float clampf(float v, float lo, float hi) {
  if (v < lo) return lo;
  if (v > hi) return hi;
  return v;
}

ServoBank::ServoBank() : pwm_(PCA9685_I2C_ADDR) {}

uint16_t ServoBank::pulseToTicks(float microseconds) const {
  float us = clampf(microseconds, (float)SERVO_US_MIN, (float)SERVO_US_MAX);
  float ticks = (us / 20000.0f) * 4096.0f;
  if (ticks < 0) ticks = 0;
  if (ticks > 4095) ticks = 4095;
  return (uint16_t)lroundf(ticks);
}

void ServoBank::writeUs(uint8_t channel, float us) {
  if (!ready_) return;
  pwm_.setPWM(channel, 0, pulseToTicks(us));
}

void ServoBank::writeMotorPwm(bool on) {
  // Driver PWM/enable only: motor power is separately hardware-gated by the
  // ARM/E-stop rail.  analogWrite(0) must be verified as off on the driver.
  analogWrite(PIN_FLYWHEEL_PWM, on ? FLYWHEEL_PWM_DUTY : 0);
}

void ServoBank::writePanTilt(float panDeg, float tiltDeg) {
  float usPan = PAN_CENTER_US + panDeg * PAN_US_PER_DEG;
  float usTilt = TILT_CENTER_US + tiltDeg * TILT_US_PER_DEG;
  writeUs(CH_PAN, usPan);
  writeUs(CH_TILT, usTilt);
}

void ServoBank::writeHips() {
  // PCA9685 channel order per brief:
  // ch5 front-left hip, ch6 front-right hip, ch7 rear hip.
  // Array order is FR (0), FL (1), REAR (2).
  writeUs(CH_HIP_FRONT_RIGHT, HIP_CENTER_US + hipDeg_[0] * HIP_US_PER_DEG);
  writeUs(CH_HIP_FRONT_LEFT,  HIP_CENTER_US + hipDeg_[1] * HIP_US_PER_DEG);
  writeUs(CH_HIP_REAR,        HIP_CENTER_US + hipDeg_[2] * HIP_US_PER_DEG);
}

bool ServoBank::begin() {
  // Set the brief-mandated I2C pins before touching the expander.  Some
  // Adafruit_PWMServoDriver versions call Wire.begin() internally from
  // begin(), which can re-select board-default pins on ESP32; re-assert our
  // GPIO1/GPIO2 pins immediately after begin() before configuring PWM.
  Wire.begin(PIN_I2C_SDA, PIN_I2C_SCL);
  Wire.setClock(400000);
  pwm_.begin();
  Wire.begin(PIN_I2C_SDA, PIN_I2C_SCL);
  Wire.setClock(400000);
  pwm_.setOscillatorFrequency(PCA9685_OSC_HZ);
  pwm_.setPWMFreq(SERVO_PWM_HZ);
  pinMode(PIN_FLYWHEEL_PWM, OUTPUT);
  analogWrite(PIN_FLYWHEEL_PWM, 0);
  ready_ = true;
  setAllSafe();
  return true;
}

void ServoBank::setAllSafe() {
  panDeg_ = 0.0f;
  tiltDeg_ = 0.0f;
  for (uint8_t i = 0; i < 3; ++i) hipDeg_[i] = 0.0f;
  discDown_ = false;
  writePanTilt(0.0f, 0.0f);
  writeUs(CH_FEED, FEED_REST_US);
  writeMotorPwm(false);
  writeUs(CH_DEPLOY, DEPLOY_STOW_US);
  writeUs(CH_WING_LEFT, WING_CLOSED_US);
  writeUs(CH_WING_RIGHT, WING_CLOSED_US);
  writeHips();
  writeUs(CH_BELLY_DISC, DISC_STOW_US);
}

void ServoBank::update(const ControllerOutput& out) {
  if (!ready_) return;

  // Aim: freeze (hold last commanded pulse) whenever aim is frozen.
  if (out.hasAimTarget && !out.freezeAim) {
    panDeg_ = clampf(out.panTarget, PAN_MIN_DEG, PAN_MAX_DEG);
    tiltDeg_ = clampf(out.tiltTarget, TILT_MIN_DEG, TILT_MAX_DEG);
  }
  writePanTilt(panDeg_, tiltDeg_);

  // Feed/pusher servo: logic only pushes during the launch feed pulse while
  // ARMED with fresh link/no E-stop.  The ARM/E-stop rail also hardware-cuts
  // this servo's +5 V when disarmed or E-stopped.
  bool launchAllowed = out.armed && out.state == SafetyState::Armed &&
                       out.linkFresh && !out.estopPressed;
  bool feed = launchAllowed && out.feedActive;
  writeUs(CH_FEED, feed ? FEED_PUSH_US : FEED_REST_US);

  // Twin counter-rotating flywheel motors: firmware PWM only while the
  // launcher sequence is active; motor +5 V is also hardware-gated by ARM/
  // E-stop.  Any fault/disarm immediately forces PWM off.
  bool motors = launchAllowed && out.flywheelOn;
  writeMotorPwm(motors);

  // Wings use the controller's staged command: stay open while the carriage
  // stows, then close after DEPLOY_SETTLE_MS.  Boot/safe state is closed.
  bool wingsOpen = out.flapsOpen;
  writeUs(CH_WING_LEFT, wingsOpen ? WING_OPEN_US : WING_CLOSED_US);
  writeUs(CH_WING_RIGHT, wingsOpen ? WING_OPEN_US : WING_CLOSED_US);

  // Shared carriage deploy MG996R (ch9, E-stop-switched rail, not ARM-gated).
  // Controller commands stow on boot/disarm/fault/E-stop and deploy out only
  // after wings are open-settled while armed.
  bool deployOut = out.deployOut && !out.freezeAim;
  writeUs(CH_DEPLOY, deployOut ? DEPLOY_OUT_US : DEPLOY_STOW_US);

  // Walking: only the manual/ARM/fresh/no-estop safety machine can set
  // walkState/discDown/hipTargets.  Hips slew only while marked moving so the
  // 100 ms stagger is preserved; abort/settled freezes hip angles.
  if (out.walkDiscDown != discDown_) {
    discDown_ = out.walkDiscDown;
  }
  writeUs(CH_BELLY_DISC, discDown_ ? DISC_DOWN_US : DISC_STOW_US);

  // Slew rate = 35 deg / 350 ms = 100 deg/s.  main.cpp calls update at 50 Hz
  // (20 ms), so max 2 deg per update.
  const float maxStepDeg = (WALK_HIP_DEG / (WALK_HIP_MOVE_MS / 1000.0f)) * 0.020f;
  for (uint8_t i = 0; i < 3; ++i) {
    if (out.movingHips[i]) {
      float target = clampf(out.hipTargets[i], -WALK_HIP_DEG, WALK_HIP_DEG);
      float diff = target - hipDeg_[i];
      if (fabsf(diff) <= maxStepDeg) hipDeg_[i] = target;
      else hipDeg_[i] += (diff > 0 ? maxStepDeg : -maxStepDeg);
    }
  }
  writeHips();
}
