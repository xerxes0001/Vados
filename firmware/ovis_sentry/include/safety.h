#pragma once

#include <Arduino.h>
#include "config.h"
#include "protocol.h"

enum class SafetyState : uint8_t { Disarmed, Armed, Estop };

struct ControllerOutput {
  uint32_t nowMs = 0;
  SafetyState state = SafetyState::Disarmed;
  bool armed = false;
  bool flywheelOn = false;
  bool feedActive = false;
  String launchPhase = "idle";
  uint32_t launchRemainingMs = 0;
  uint32_t shotsFired = 0;
  String mode = "stow";
  bool hasAimTarget = false;
  float panTarget = 0.0f;
  float tiltTarget = 0.0f;
  bool flapsOpen = false;          // actual staged wing command (open pulse)
  bool deployOut = false;          // ch9 deploy command: false=stow, true=out
  bool deploySettled = false;      // true only after out settle completes (ch9)
  bool linkFresh = false;
  bool heartbeatFault = true;
  bool estopPressed = false;
  bool estopLatched = false;
  bool freezeAim = true;
  bool fireReleaseRequired = false;
  String walkState = "idle";
  String walkKind = "none";
  uint32_t walkStepCount = 0;
  bool walkDiscDown = false;
  float hipTargets[3] = {0.0f, 0.0f, 0.0f}; // FR, FL, REAR
  bool movingHips[3] = {false, false, false};
};

const char* hipName(uint8_t index);
const char* safetyStateName(SafetyState s);

class FireButtonDebouncer {
 public:
  explicit FireButtonDebouncer(uint32_t debounceMs = FIRE_DEBOUNCE_MS);
  bool update(uint32_t nowMs, bool rawPressed);
 private:
  uint32_t debounceMs_;
  bool initialized_ = false;
  bool raw_ = false;
  uint32_t rawSince_ = 0;
  bool stable_ = false;
};

class WalkSequencer {
 public:
  WalkSequencer();
  void tick(uint32_t nowMs, bool active, bool estopPressed,
            WalkRequest pending, bool hasPending, bool forceAbort);
  const String& state() const { return state_; }
  const String& kind() const { return kind_; }
  uint32_t stepCount() const { return stepCount_; }
  bool discDown() const { return discDown_; }
  float hipTarget(uint8_t idx) const { return hipTargets_[idx]; }
  bool hipMoving(uint8_t idx) const { return moving_[idx]; }
  bool isActiveState() const;
  void forceAbortNext() { forceAbortNext_ = true; }
 private:
  enum Phase : uint8_t {
    Idle, DiscDown, SwingAir, DiscUp, Push, RecoverHome, RecoverUp, Settled
  };
  Phase phase_ = Idle;
  String state_ = "idle";
  String kind_ = "none";
  uint32_t stepCount_ = 0;
  bool discDown_ = false;
  float hipTargets_[3] = {0, 0, 0};
  float swingTargets_[3] = {0, 0, 0};
  uint32_t delays_[3] = {0, 0, 0};
  bool activeHips_[3] = {true, true, true};
  bool moving_[3] = {false, false, false};
  uint32_t phaseStart_ = 0;
  bool forceAbortNext_ = false;

  static uint8_t dirIndex(WalkRequest w);
  void setState(Phase p, const char* name, uint32_t nowMs);
  void plan(WalkRequest w);
  void refreshMoving(uint32_t elapsed);
  void settle();
  void finishToIdle();
};

class SafetyController {
 public:
  SafetyController();
  void receiveHeartbeat(uint32_t nowMs);
  void applyNetworkCommand(const OvisCommand& cmd);
  ControllerOutput tick(uint32_t nowMs, bool armSense, bool fireRaw, bool estopPressed);
  bool isArmed() const { return armed_; }
  bool isEstopLatched() const { return estopLatched_; }
  uint32_t shotsFired() const { return shotsFired_; }
 private:
  FireButtonDebouncer fireDebouncer_;
  bool haveHeartbeat_ = false;
  uint32_t lastHeartbeatMs_ = 0;
  bool hadLinkFresh_ = false;
  bool armInitialized_ = false;
  bool armPrevSense_ = false;
  bool armCycleReady_ = false;
  bool armed_ = false;
  bool estopLatched_ = false;
  bool launchActive_ = false;
  uint32_t launchStartMs_ = 0;
  bool launchShotCounted_ = false;
  uint32_t shotsFired_ = 0;
  bool firePrevStable_ = false;
  bool fireReleaseRequired_ = false;
  String mode_ = "stow";
  float pan_ = 0.0f;
  float tilt_ = 0.0f;
  bool flapsOpen_ = false;         // network-requested wings open
  // Twin-barrel wing -> carriage deploy interlock state.
  bool wingOpenCmd_ = false;       // actual wing servo command (staged)
  bool wingsSettledOpen_ = false;
  uint32_t wingOpenSinceMs_ = 0;
  uint8_t deployState_ = 0;        // 0 stowed, 1 deploying, 2 deployed, 3 stowing
  bool deployOut_ = false;
  bool deploySettled_ = false;
  uint32_t deployStateSinceMs_ = 0;
  WalkSequencer walk_;
  WalkRequest prevWalk_ = WalkRequest::None;
  bool hasPendingWalk_ = false;
  WalkRequest pendingWalk_ = WalkRequest::None;
  bool hasQueuedWalk_ = false;
  WalkRequest queuedWalk_ = WalkRequest::None;
};
