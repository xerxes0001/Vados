#include "protocol.h"
#include "config.h"
#include <ArduinoJson.h>
#include <math.h>
#include <stdio.h>
#include <string.h>

uint32_t ovisCrc32(const uint8_t* data, size_t len) {
  uint32_t crc = 0xFFFFFFFFUL;
  for (size_t i = 0; i < len; ++i) {
    crc ^= data[i];
    for (uint8_t b = 0; b < 8; ++b) {
      crc = (crc & 1UL) ? ((crc >> 1) ^ 0xEDB88320UL) : (crc >> 1);
    }
  }
  return crc ^ 0xFFFFFFFFUL;
}

String ovisCrc32Hex(const uint8_t* data, size_t len) {
  char buf[9];
  snprintf(buf, sizeof(buf), "%08x", (unsigned)ovisCrc32(data, len));
  return String(buf);
}

bool ovisDecodeFrame(const uint8_t* datagram, size_t len, String& payloadOut) {
  if (datagram == nullptr || len == 0 || len > OVIS_MAX_FRAME_BYTES) return false;
  if (datagram[len - 1] != '\n') return false;
  size_t bodyLen = len - 1;
  for (size_t i = 0; i < bodyLen; ++i) {
    if (datagram[i] == '\n' || datagram[i] == '\r') return false;
  }
  const uint8_t* p1 = (const uint8_t*)memchr(datagram, '|', bodyLen);
  if (!p1) return false;
  size_t pos1 = (size_t)(p1 - datagram);
  const uint8_t* p2 = (const uint8_t*)memchr(datagram + pos1 + 1, '|', bodyLen - pos1 - 1);
  if (!p2) return false;
  size_t pos2 = (size_t)(p2 - datagram);
  // No third pipe.
  if (memchr(datagram + pos2 + 1, '|', bodyLen - pos2 - 1) != nullptr) return false;
  if (pos1 != 4 || memcmp(datagram, "OVIS1", 5) != 0) return false;
  if (pos2 - pos1 - 1 != 8) return false;
  for (size_t i = pos1 + 1; i < pos2; ++i) {
    uint8_t c = datagram[i];
    if (!((c >= '0' && c <= '9') || (c >= 'a' && c <= 'f'))) return false;
  }
  size_t payloadStart = pos2 + 1;
  size_t payloadLen = bodyLen - payloadStart;
  if (payloadLen == 0) return false;
  String crcField;
  crcField.reserve(8);
  for (size_t i = pos1 + 1; i < pos2; ++i) crcField += (char)datagram[i];
  String expected = ovisCrc32Hex(datagram + payloadStart, payloadLen);
  if (crcField != expected) return false;
  payloadOut = String();
  payloadOut.reserve(payloadLen);
  for (size_t i = 0; i < payloadLen; ++i) payloadOut += (char)datagram[payloadStart + i];
  return true;
}

static bool isAsciiSpace(char c) {
  return c == ' ' || c == '\t' || c == '\n' || c == '\r';
}

static bool isForbiddenName(const char* key) {
  if (!key) return false;
  size_t n = strlen(key);
  while (n > 0 && isAsciiSpace(key[0])) { ++key; --n; }
  while (n > 0 && isAsciiSpace(key[n - 1])) { --n; }
  char buf[16];
  if (n == 0 || n >= sizeof(buf)) return false;
  for (size_t i = 0; i < n; ++i) {
    char c = key[i];
    if (c >= 'A' && c <= 'Z') c = (char)(c - 'A' + 'a');
    buf[i] = c;
  }
  buf[n] = '\0';
  return (strcmp(buf, "arm") == 0 || strcmp(buf, "fire") == 0 ||
          strcmp(buf, "trigger") == 0 || strcmp(buf, "shoot") == 0);
}

static bool scanForbidden(JsonVariantConst value, String& errorOut, int depth = 0) {
  if (depth > 12) { errorOut = "JSON nesting too deep"; return true; }
  if (value.is<JsonObjectConst>()) {
    JsonObjectConst obj = value.as<JsonObjectConst>();
    for (JsonPairConst kv : obj) {
      const char* key = kv.key().c_str();
      if (isForbiddenName(key)) {
        errorOut = String("forbidden key '") + key + "'";
        return true;
      }
      if (scanForbidden(kv.value(), errorOut, depth + 1)) return true;
    }
  } else if (value.is<JsonArrayConst>()) {
    JsonArrayConst arr = value.as<JsonArrayConst>();
    for (JsonVariantConst item : arr) {
      if (scanForbidden(item, errorOut, depth + 1)) return true;
    }
  }
  return false;
}

bool ovisContainsForbiddenKey(const uint8_t* json, size_t len, String& errorOut) {
  JsonDocument doc;
  DeserializationError err = deserializeJson(doc, json, len);
  if (err) { errorOut = String("invalid JSON: ") + err.c_str(); return true; }
  return scanForbidden(doc.as<JsonVariantConst>(), errorOut);
}

static bool isTokenHex16(const String& s) {
  if (s.length() != 16) return false;
  for (size_t i = 0; i < 16; ++i) {
    char c = s[i];
    if (!((c >= '0' && c <= '9') || (c >= 'a' && c <= 'f'))) return false;
  }
  return true;
}

bool walkRequestFromString(const String& s, WalkRequest& out) {
  if (s == "none") { out = WalkRequest::None; return true; }
  if (s == "forward") { out = WalkRequest::Forward; return true; }
  if (s == "back") { out = WalkRequest::Back; return true; }
  if (s == "turn_left") { out = WalkRequest::TurnLeft; return true; }
  if (s == "turn_right") { out = WalkRequest::TurnRight; return true; }
  if (s == "halt") { out = WalkRequest::Halt; return true; }
  return false;
}

const char* walkRequestName(WalkRequest w) {
  switch (w) {
    case WalkRequest::Forward: return "forward";
    case WalkRequest::Back: return "back";
    case WalkRequest::TurnLeft: return "turn_left";
    case WalkRequest::TurnRight: return "turn_right";
    case WalkRequest::Halt: return "halt";
    default: return "none";
  }
}

bool ovisParseCommand(const uint8_t* datagram, size_t len, OvisCommand& out, String& errorOut) {
  String payload;
  if (!ovisDecodeFrame(datagram, len, payload)) {
    errorOut = "bad frame magic/crc/newline/fields";
    return false;
  }
  JsonDocument doc;
  DeserializationError jerr = deserializeJson(doc, payload.c_str(), payload.length());
  if (jerr) { errorOut = String("invalid JSON: ") + jerr.c_str(); return false; }
  if (!doc.is<JsonObjectConst>()) { errorOut = "command must be JSON object"; return false; }
  // Forbidden-key scan must happen before any other field validation.
  if (scanForbidden(doc.as<JsonVariantConst>(), errorOut)) return false;

  JsonObjectConst obj = doc.as<JsonObjectConst>();
  bool hasV = false, hasSeq = false, hasToken = false, hasMode = false;
  bool hasPan = false, hasTilt = false, hasFlaps = false, hasHb = false;
  bool hasWalk = false;
  for (JsonPairConst kv : obj) {
    String k = kv.key().c_str();
    if (k == "v") hasV = true;
    else if (k == "seq") hasSeq = true;
    else if (k == "token") hasToken = true;
    else if (k == "mode") hasMode = true;
    else if (k == "pan") hasPan = true;
    else if (k == "tilt") hasTilt = true;
    else if (k == "flaps") hasFlaps = true;
    else if (k == "hb") hasHb = true;
    else if (k == "walk") hasWalk = true;
    else { errorOut = String("unexpected field '") + k + "'"; return false; }
  }
  if (!(hasV && hasSeq && hasToken && hasMode && hasPan && hasTilt && hasFlaps && hasHb)) {
    errorOut = "missing required command field";
    return false;
  }
  if (!obj["v"].is<int>() || obj["v"].as<int>() != 1) { errorOut = "v must be 1"; return false; }
  if (obj["seq"].is<bool>() || !obj["seq"].is<double>()) { errorOut = "seq must be integer"; return false; }
  double seqd = obj["seq"].as<double>();
  if (!isfinite(seqd) || seqd < 0.0 || seqd > 4294967295.0 || floor(seqd) != seqd) {
    errorOut = "seq out of range"; return false;
  }
  if (!obj["token"].is<const char*>()) { errorOut = "token must be string"; return false; }
  String token = String(obj["token"].as<const char*>());
  if (!isTokenHex16(token)) { errorOut = "token must be 16 lowercase hex"; return false; }
  if (!obj["mode"].is<const char*>()) { errorOut = "mode must be string"; return false; }
  String mode = String(obj["mode"].as<const char*>());
  if (!(mode == "stow" || mode == "manual" || mode == "track")) {
    errorOut = "invalid mode"; return false;
  }
  if (obj["pan"].is<bool>() || !obj["pan"].is<double>()) { errorOut = "pan must be number"; return false; }
  if (obj["tilt"].is<bool>() || !obj["tilt"].is<double>()) { errorOut = "tilt must be number"; return false; }
  double pan = obj["pan"].as<double>();
  double tilt = obj["tilt"].as<double>();
  if (!isfinite(pan) || pan < PAN_MIN_DEG || pan > PAN_MAX_DEG) { errorOut = "pan out of range"; return false; }
  if (!isfinite(tilt) || tilt < TILT_MIN_DEG || tilt > TILT_MAX_DEG) { errorOut = "tilt out of range"; return false; }
  if (!obj["flaps"].is<const char*>()) { errorOut = "flaps must be string"; return false; }
  String flaps = String(obj["flaps"].as<const char*>());
  if (!(flaps == "closed" || flaps == "open")) { errorOut = "invalid flaps"; return false; }
  if (!obj["hb"].is<bool>()) { errorOut = "hb must be bool"; return false; }

  WalkRequest walk = WalkRequest::None;
  if (hasWalk) {
    if (!obj["walk"].is<const char*>()) { errorOut = "walk must be string"; return false; }
    if (!walkRequestFromString(String(obj["walk"].as<const char*>()), walk)) {
      errorOut = "invalid walk"; return false;
    }
  }

  out.version = 1;
  out.seq = (uint32_t)seqd;
  out.token = token;
  out.mode = mode;
  out.pan = (float)pan;
  out.tilt = (float)tilt;
  out.flapsOpen = (flaps == "open");
  out.heartbeat = obj["hb"].as<bool>();
  out.walk = walk;
  return true;
}

CommandReceiver::CommandReceiver(const String& bootToken) : token_(bootToken) {}

bool CommandReceiver::isNewerSeq(uint32_t seq, uint32_t lastSeq) const {
  uint32_t diff = seq - lastSeq;
  return diff > 0 && diff < 0x80000000UL;
}

bool CommandReceiver::accept(const OvisCommand& cmd, String& errorOut) {
  if (cmd.token != token_) { errorOut = "token mismatch"; return false; }
  if (haveLastSeq_ && !isNewerSeq(cmd.seq, lastSeq_)) {
    errorOut = "duplicate/stale seq"; return false;
  }
  haveLastSeq_ = true;
  lastSeq_ = cmd.seq;
  return true;
}

String buildTelemetryFrame(const String& jsonPayload) {
  String frame;
  frame.reserve(jsonPayload.length() + 16);
  frame += "OVIS1|";
  frame += ovisCrc32Hex((const uint8_t*)jsonPayload.c_str(), jsonPayload.length());
  frame += "|";
  frame += jsonPayload;
  frame += "\n";
  return frame;
}
