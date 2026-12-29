// OVIS-1 ESP32-S3-WROOM CAM (Freenove FNK0085) firmware.
//
// STATUS: SOURCE ONLY - NOT COMPILED OR FLASHED in the repository build
// environment (PlatformIO/toolchain unavailable).  Bench-test with wheels/
// flywheels removed first, verify GPIO38/39 senses, ARM/E-stop hardware-cut
// behaviour and motor driver PWM=0-off, then calibrate PCA9685 endpoints and
// feed linkage before installing flywheels or loading 6 mm plastic BBs.
//
// Launcher (twin-barrel twin-barrel layout): two side pods, each with a
// counter-rotating vertical flywheel pair (two 5 V brushed motors per pod,
// four wheels total) around a 6 mm plastic-BB-only channel; one shared SG90
// ganged pusher advances the bottom BB from each pod's gravity magazine into
// both spinning nips simultaneously (one FIRE = twin volley).  A shared
// carriage holds both pods on rails and is deployed by one MG996R on PCA9685
// ch9 after the wing shields open.  Physical FIRE starts one fixed sequence:
// spin-up -> feed pulse -> retract/coast -> idle.
//
// Safety architecture:
//  - Boot DISARMED; network commands can only set mode/aim/flaps/manual walk.
//  - No network arm/fire path: protocol rejects arm/fire/trigger/shoot keys at
//    any depth; flywheel motors and feed SG90 are hardware power-gated by
//    the ARM/E-stop rail and driven only by a physical FIRE button edge while
//    ARMED, wings open-settled and the carriage deployed-settled.
//  - E-stop hardware cuts all servo + motor +5 V; logic stays powered and
//    reports it; firmware also cuts motor PWM and returns the feed servo to rest.
//  - Heartbeat >300 ms or ARM loss freezes aim, cuts motors/feed, blocks
//    walking/fire until fresh heartbeat and an ARM off->on cycle.

#include <Arduino.h>
#include <WiFi.h>
#include <WiFiUdp.h>
#include <esp_camera.h>
#include <esp_http_server.h>
#include <Adafruit_NeoPixel.h>

#include "config.h"
#include "protocol.h"
#include "safety.h"
#include "servos.h"

static String gBootToken;
static String gApSsid;
static CommandReceiver* gReceiver = nullptr;
static SafetyController gSafety;
static ServoBank gServos;
static Adafruit_NeoPixel gLed(LED_RING_COUNT, PIN_LED_RING, NEO_GRB + NEO_KHZ800);
static WiFiUDP gCmdUdp;
static WiFiUDP gTeleUdp;
static httpd_handle_t gHttpServer = nullptr;
static bool gCameraOk = false;
static IPAddress gLastClientIp;
static bool gHaveClient = false;
static uint32_t gTeleSeq = 0;
static uint32_t gRxOk = 0;
static uint32_t gRxErrors = 0;
static String gLastProtocolError;
static ControllerOutput gLastOut;
static bool gHaveOut = false;

// ---------------- LED ring (<=25% brightness hard cap) ----------------
static void updateLed(const ControllerOutput& out, bool haveOut) {
  // Hard cap: never allow brightness above 63/255 (24.7%, <=25%).
  uint8_t bright = LED_MAX_BRIGHTNESS;
  if (bright > 63) bright = 63;
  gLed.setBrightness(bright);
  uint8_t r = 0, g = 0, b = 0;
  if (!haveOut) { r = 10; g = 20; b = 50; }
  else if (out.state == SafetyState::Estop) { r = 120; g = 0; b = 0; }
  else if (out.heartbeatFault) { r = 70; g = 30; b = 0; }
  else if (out.state == SafetyState::Armed) {
    if (out.flywheelOn) { r = 150; g = out.feedActive ? 50 : 20; b = 0; }
    else if (out.walkState != "idle") { r = 0; g = 80; b = 25; }
    else { r = 95; g = 68; b = 0; }
  } else { r = 0; g = 40; b = 72; }
  for (uint16_t i = 0; i < LED_RING_COUNT; ++i) {
    gLed.setPixelColor(i, gLed.Color(r, g, b));
  }
  gLed.show();
}

// ---------------- Camera + single-client MJPEG stream ----------------
static bool initCamera() {
  camera_config_t config = {};
  config.ledc_channel = LEDC_CHANNEL_0;
  config.ledc_timer = LEDC_TIMER_0;
  config.pin_d0 = CAM_PIN_D0;
  config.pin_d1 = CAM_PIN_D1;
  config.pin_d2 = CAM_PIN_D2;
  config.pin_d3 = CAM_PIN_D3;
  config.pin_d4 = CAM_PIN_D4;
  config.pin_d5 = CAM_PIN_D5;
  config.pin_d6 = CAM_PIN_D6;
  config.pin_d7 = CAM_PIN_D7;
  config.pin_xclk = CAM_PIN_XCLK;
  config.pin_pclk = CAM_PIN_PCLK;
  config.pin_vsync = CAM_PIN_VSYNC;
  config.pin_href = CAM_PIN_HREF;
  config.pin_sccb_sda = CAM_PIN_SIOD;
  config.pin_sccb_scl = CAM_PIN_SIOC;
  config.pin_pwdn = CAM_PIN_PWDN;
  config.pin_reset = CAM_PIN_RESET;
  config.xclk_freq_hz = 20000000;
  config.pixel_format = PIXFORMAT_JPEG;
  config.frame_size = CAM_FRAME_SIZE;
  config.jpeg_quality = CAM_JPEG_QUALITY;
  config.fb_count = 2;
  config.grab_mode = CAMERA_GRAB_LATEST;
  config.fb_location = CAMERA_FB_IN_PSRAM;
  esp_err_t err = esp_camera_init(&config);
  if (err != ESP_OK) {
    Serial.printf("Camera init failed: 0x%x\n", err);
    return false;
  }
  return true;
}

static esp_err_t streamHandler(httpd_req_t* req) {
  if (!gCameraOk) {
    httpd_resp_send_err(req, HTTPD_500_INTERNAL_SERVER_ERROR, "camera unavailable");
    return ESP_FAIL;
  }
  httpd_resp_set_type(req, "multipart/x-mixed-replace;boundary=ovis1frame");
  httpd_resp_set_hdr(req, "Cache-Control", "no-store");
  while (true) {
    camera_fb_t* fb = esp_camera_fb_get();
    if (!fb) {
      Serial.println("Camera frame capture failed");
      break;
    }
    char part[96];
    int len = snprintf(part, sizeof(part),
                       "--ovis1frame\r\nContent-Type: image/jpeg\r\nContent-Length: %u\r\n\r\n",
                       (unsigned)fb->len);
    esp_err_t e1 = httpd_resp_send_chunk(req, part, len);
    esp_err_t e2 = httpd_resp_send_chunk(req, (const char*)fb->buf, fb->len);
    esp_err_t e3 = httpd_resp_send_chunk(req, "\r\n", 2);
    esp_camera_fb_return(fb);
    if (e1 != ESP_OK || e2 != ESP_OK || e3 != ESP_OK) break;
    // Modest pacing; camera driver already paces frames.
    delay(15);
  }
  return ESP_OK;
}

static esp_err_t rootHandler(httpd_req_t* req) {
  const char* html =
      "<!doctype html><html><head><meta name=viewport content='width=device-width,initial-scale=1'>"
      "<title>OVIS-1</title></head><body style='background:#101418;color:#ddd;font-family:sans-serif'>"
      "<h2>OVIS-1 camera (WPA2 AP single client)</h2>"
      "<p>Status/telemetry + controls live on UDP 4210/4211. Camera is read-only MJPEG.</p>"
      "<img src='/stream' style='max-width:100%;border:1px solid #333'>"
      "<p>No arm/fire controls exist over Wi-Fi. FIRE and ARM are physical switches/buttons only.</p>"
      "</body></html>";
  httpd_resp_set_type(req, "text/html");
  httpd_resp_send(req, html, HTTPD_RESP_USE_STRLEN);
  return ESP_OK;
}

static void startHttpServer() {
  httpd_config_t config = HTTPD_DEFAULT_CONFIG();
  config.server_port = 80;
  config.lru_purge_enable = true;
  if (httpd_start(&gHttpServer, &config) != ESP_OK) {
    Serial.println("HTTP server start failed");
    gHttpServer = nullptr;
    return;
  }
  httpd_uri_t rootUri = {};
  rootUri.uri = "/";
  rootUri.method = HTTP_GET;
  rootUri.handler = rootHandler;
  httpd_register_uri_handler(gHttpServer, &rootUri);
  httpd_uri_t streamUri = {};
  streamUri.uri = "/stream";
  streamUri.method = HTTP_GET;
  streamUri.handler = streamHandler;
  httpd_register_uri_handler(gHttpServer, &streamUri);
}

// ---------------- UDP command receiver ----------------
static void processCommandPacket(uint32_t nowMs) {
  int packetSize = gCmdUdp.parsePacket();
  if (packetSize <= 0) return;
  uint8_t buffer[OVIS_MAX_FRAME_BYTES + 1];
  int len = gCmdUdp.read(buffer, sizeof(buffer));
  if (len <= 0 || len > (int)OVIS_MAX_FRAME_BYTES) {
    gRxErrors++;
    gLastProtocolError = "oversize/empty datagram";
    return;
  }
  OvisCommand cmd;
  String err;
  if (!ovisParseCommand(buffer, (size_t)len, cmd, err)) {
    gRxErrors++;
    gLastProtocolError = err;
    return;
  }
  if (gReceiver == nullptr || !gReceiver->accept(cmd, err)) {
    gRxErrors++;
    gLastProtocolError = err;
    return;
  }
  gRxOk++;
  gLastProtocolError = "";
  gLastClientIp = gCmdUdp.remoteIP();
  gHaveClient = true;
  if (cmd.heartbeat) {
    gSafety.receiveHeartbeat(nowMs);
  }
  gSafety.applyNetworkCommand(cmd);
}

// ---------------- Telemetry (CRC-framed, 20 Hz) ----------------
static void sendTelemetry(uint32_t nowMs, const ControllerOutput& out) {
  JsonDocument doc;
  doc["v"] = 1;
  doc["seq"] = gTeleSeq++;
  doc["ts_ms"] = nowMs;
  doc["token"] = gBootToken;
  doc["state"] = safetyStateName(out.state);
  doc["armed"] = out.armed;
  doc["flywheel_on"] = out.flywheelOn;
  doc["feed_active"] = out.feedActive;
  doc["launch_phase"] = out.launchPhase;
  doc["launch_remaining_ms"] = out.launchRemainingMs;
  doc["shots"] = out.shotsFired;
  doc["estop"] = out.estopPressed;
  doc["estop_latched"] = out.estopLatched;
  doc["link"] = out.linkFresh;
  doc["heartbeat_fault"] = out.heartbeatFault;
  doc["freeze_aim"] = out.freezeAim;
  doc["fire_release_required"] = out.fireReleaseRequired;
  doc["mode"] = out.mode;
  if (out.hasAimTarget) {
    doc["pan"] = out.panTarget;
    doc["tilt"] = out.tiltTarget;
  } else {
    doc["pan"] = nullptr;
    doc["tilt"] = nullptr;
  }
  doc["flaps"] = out.flapsOpen ? "open" : "closed";
  doc["deploy"] = out.deployOut ? "out" : "stowed";
  doc["deploy_out"] = out.deployOut;
  doc["deploy_settled"] = out.deploySettled;
  doc["walk_state"] = out.walkState;
  doc["walk_kind"] = out.walkKind;
  doc["walk_steps"] = out.walkStepCount;
  doc["walk_step_count"] = out.walkStepCount;
  doc["walk_disc_down"] = out.walkDiscDown;
  doc["disc_down"] = out.walkDiscDown;
  doc["walk_stagger_ms"] = WALK_STAGGER_MS;
  doc["walk_manual_only"] = true;

  JsonObject hipTargets = doc["walk_hip_targets"].to<JsonObject>();
  JsonObject hipDeg = doc["walk_hip_deg"].to<JsonObject>();
  JsonArray moving = doc["walk_moving_hips"].to<JsonArray>();
  for (uint8_t i = 0; i < 3; ++i) {
    const char* name = hipName(i);
    hipTargets[name] = out.hipTargets[i];
    hipDeg[name] = out.hipTargets[i];
    if (out.movingHips[i]) moving.add(name);
  }
  doc["camera_ok"] = gCameraOk;
  doc["ap_clients"] = WiFi.softAPgetStationNum();
  doc["rx_ok"] = gRxOk;
  doc["rx_errors"] = gRxErrors;
  String errText = gLastProtocolError;
  if (errText.length() > 160) errText = errText.substring(0, 160);
  doc["last_error"] = errText;
  doc["boot_token"] = gBootToken;
  doc["fw"] = FW_VERSION;

  String payload;
  serializeJson(doc, payload);
  String frame = buildTelemetryFrame(payload);
  if (gHaveClient) {
    gTeleUdp.beginPacket(gLastClientIp, UDP_TELEMETRY_PORT);
    gTeleUdp.write((const uint8_t*)frame.c_str(), frame.length());
    gTeleUdp.endPacket();
  }
}

void setup() {
  Serial.begin(115200);
  delay(200);
  Serial.println();
  Serial.println("OVIS-1 firmware " FW_VERSION " (source only; not compiled/flashed by repo build)");

  // Physical safety inputs. microSD is intentionally NOT initialized: GPIO38/39
  // are ARM/ESTOP sense, so the microSD slot stays EMPTY.
  pinMode(PIN_FIRE_BUTTON, INPUT_PULLUP);  // button to GND; pressed = LOW
  pinMode(PIN_ESTOP_SENSE, INPUT);         // divider from E-stop-switched servo/motor rail; rail up=HIGH, off/broken=LOW=ESTOP
  pinMode(PIN_ARM_SENSE, INPUT);           // external divider from ARM-switched servo/motor rail
  pinMode(PIN_FLYWHEEL_PWM, OUTPUT);        // motor driver PWM/enable; keep off until armed launch
  analogWrite(PIN_FLYWHEEL_PWM, 0);
  pinMode(PIN_SPARE_14, INPUT_PULLDOWN);
  pinMode(PIN_SPARE_21, INPUT_PULLDOWN);

  // Boot token: fresh 16 lowercase hex chars per boot.
  char tok[24];
  snprintf(tok, sizeof(tok), "%08x%08x", (unsigned)esp_random(), (unsigned)esp_random());
  gBootToken = String(tok);
  gReceiver = new CommandReceiver(gBootToken);

  // Shared I2C bus (GPIO1/GPIO2) + PCA9685 PWM for all 10 servo channels; also
  // re-asserts flywheel motor PWM off, feed rest, deploy stow and wings closed
  // in setAllSafe().
  gServos.begin();

  // WS2812 ring behind left eye slit via 74AHCT125; brightness capped <=25%.
  gLed.begin();
  gLed.clear();
  updateLed(gLastOut, false);

  // Camera first, then WPA2 AP + MJPEG.
  gCameraOk = initCamera();
  String mac = WiFi.macAddress();
  mac.replace(":", "");
  gApSsid = String(AP_SSID_PREFIX) + mac.substring(mac.length() - 6);
  WiFi.mode(WIFI_AP);
  // WPA2-PSK AP with max_connection = 1 (single client).
  WiFi.softAP(gApSsid.c_str(), AP_PASSWORD, AP_CHANNEL, 0, AP_MAX_CLIENTS);
  Serial.print("AP SSID: ");
  Serial.println(gApSsid);
  Serial.print("AP IP: ");
  Serial.println(WiFi.softAPIP());
  Serial.print("Boot token: ");
  Serial.println(gBootToken);
  if (!gCameraOk) Serial.println("WARNING: camera init failed; UDP/protocol/safety still run");
  startHttpServer();

  gCmdUdp.begin(UDP_COMMAND_PORT);
  gTeleUdp.begin(UDP_TELEMETRY_PORT);
  Serial.println("UDP command 4210, telemetry 4211; boot DISARMED; await valid heartbeat + ARM cycle");
}

void loop() {
  static uint32_t lastServoMs = 0;
  static uint32_t lastTelemetryMs = 0;
  static uint32_t lastLedMs = 0;
  uint32_t now = millis();

  processCommandPacket(now);

  if ((uint32_t)(now - lastServoMs) >= 20) {
    lastServoMs = now;
    bool armSense = (digitalRead(PIN_ARM_SENSE) == ARM_SENSE_ACTIVE);
    bool fireRaw = (digitalRead(PIN_FIRE_BUTTON) == FIRE_PRESSED_LEVEL);
    bool estop = (digitalRead(PIN_ESTOP_SENSE) == ESTOP_PRESSED_LEVEL);
    gLastOut = gSafety.tick(now, armSense, fireRaw, estop);
    gHaveOut = true;
    gServos.update(gLastOut);
  }

  if ((uint32_t)(now - lastTelemetryMs) >= TELEMETRY_PERIOD_MS) {
    lastTelemetryMs = now;
    if (gHaveOut) sendTelemetry(now, gLastOut);
  }

  if ((uint32_t)(now - lastLedMs) >= 100) {
    lastLedMs = now;
    updateLed(gLastOut, gHaveOut);
  }
  delay(2);
}
