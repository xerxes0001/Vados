#pragma once

#include <Arduino.h>
#include <stdint.h>
#include <stddef.h>

// OVIS-1 wire protocol:
//   OVIS1|<8 lowercase hex crc32>|<compact-json>\n
// Commands: UDP 4210; telemetry: UDP 4211.
static constexpr size_t OVIS_MAX_FRAME_BYTES = 1024;
static constexpr uint32_t OVIS_MAGIC_VERSION = 1;

enum class WalkRequest : uint8_t {
  None = 0, Forward, Back, TurnLeft, TurnRight, Halt
};

struct OvisCommand {
  uint8_t version = 1;
  uint32_t seq = 0;
  String token;
  String mode;          // stow | manual | track
  float pan = 0.0f;
  float tilt = 0.0f;
  bool flapsOpen = false; // false=closed, true=open
  bool heartbeat = false;
  WalkRequest walk = WalkRequest::None;
};

uint32_t ovisCrc32(const uint8_t* data, size_t len);
String ovisCrc32Hex(const uint8_t* data, size_t len);
bool ovisDecodeFrame(const uint8_t* datagram, size_t len, String& payloadOut);
bool ovisParseCommand(const uint8_t* datagram, size_t len, OvisCommand& out, String& errorOut);
// Reject arm/fire/trigger/shoot keys at any JSON depth (case-insensitive, trimmed).
bool ovisContainsForbiddenKey(const uint8_t* json, size_t len, String& errorOut);

const char* walkRequestName(WalkRequest w);
bool walkRequestFromString(const String& s, WalkRequest& out);

class CommandReceiver {
 public:
  CommandReceiver(const String& bootToken);
  bool accept(const OvisCommand& cmd, String& errorOut);
  bool isNewerSeq(uint32_t seq, uint32_t lastSeq) const;
  const String& token() const { return token_; }
  uint32_t lastSeq() const { return haveLastSeq_ ? lastSeq_ : 0; }
 private:
  String token_;
  bool haveLastSeq_ = false;
  uint32_t lastSeq_ = 0;
};

String buildTelemetryFrame(const String& jsonPayload);
