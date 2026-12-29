#pragma once

#include <Arduino.h>
#include <Adafruit_PWMServoDriver.h>
#include "config.h"
#include "safety.h"

class ServoBank {
 public:
  ServoBank();
  bool begin();
  void update(const ControllerOutput& out);
  void setAllSafe();
  uint16_t pulseToTicks(float microseconds) const;
  float lastPanDeg() const { return panDeg_; }
  float lastTiltDeg() const { return tiltDeg_; }
  float lastHipDeg(uint8_t i) const { return hipDeg_[i]; }
  bool lastDiscDown() const { return discDown_; }
 private:
  Adafruit_PWMServoDriver pwm_;
  float panDeg_ = 0.0f;
  float tiltDeg_ = 0.0f;
  float hipDeg_[3] = {0.0f, 0.0f, 0.0f};
  bool discDown_ = false;
  bool ready_ = false;

  void writeUs(uint8_t channel, float us);
  void writeMotorPwm(bool on);
  void writePanTilt(float panDeg, float tiltDeg);
  void writeHips();
};
