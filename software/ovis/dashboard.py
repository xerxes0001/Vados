"""OVIS-1 dashboard: optional PySide6 UI plus a stdlib-testable core.

``DashboardCore`` is pure standard library: it builds only protocol-valid
commands (mode/aim/flaps/heartbeat) and consumes telemetry.  It deliberately
has no arm/fire/trigger/shoot method; there is no UI or network fire control.

The PySide6 UI and OpenCV live MJPEG view are imported lazily inside the
``run_*`` entry points so importing this module works without those optional
dependencies installed.
"""

from __future__ import annotations

import importlib.util
import math
import queue
import socket
import sys
import threading
import time
from dataclasses import dataclass
from typing import Any, Callable, Mapping, Sequence

from . import protocol
from .tracking import TrackingController

PAN_MIN, PAN_MAX = protocol.PAN_MIN, protocol.PAN_MAX
TILT_MIN, TILT_MAX = protocol.TILT_MIN, protocol.TILT_MAX


def _clamp(value: float, lo: float, hi: float) -> float:
    return lo if value < lo else hi if value > hi else value


def has_pyside6() -> bool:
    try:
        return importlib.util.find_spec("PySide6") is not None
    except (ImportError, ValueError):
        return False


def has_cv2() -> bool:
    try:
        return importlib.util.find_spec("cv2") is not None
    except (ImportError, ValueError):
        return False


@dataclass
class DashboardConfig:
    token: str
    host: str = "192.168.4.1"
    udp_port: int = protocol.UDP_PORT
    telemetry_port: int = protocol.TELEMETRY_PORT
    stream_url: str = "http://192.168.4.1:81/stream"
    audio: bool = False


class DashboardCore:
    """Network/UI-independent dashboard state and command builder.

    Only ``next_command`` creates network traffic; it emits the protocol
    command fields (v, seq, token, mode, pan, tilt, flaps, hb, walk) and has
    no parameter or code path for arm/fire/trigger/shoot.  Walking requests
    are manual-only one-shot pulses (``none`` -> direction -> ``none``).
    """

    def __init__(
        self,
        token: str,
        *,
        host: str = "192.168.4.1",
        udp_port: int = protocol.UDP_PORT,
        telemetry_port: int = protocol.TELEMETRY_PORT,
    ):
        self.token = protocol.validate_token(token)
        self.host = host
        self.udp_port = int(udp_port)
        self.telemetry_port = int(telemetry_port)

        self.seq = 0
        self.commands_sent = 0
        self.mode = "stow"
        self.pan = 0.0
        self.tilt = 0.0
        self.flaps = "closed"
        self.tracking_enabled = False
        self.click_lock: tuple[float, float] | None = None
        self.pending_walk = "none"
        self.last_telemetry: dict | None = None
        self.link_ok = False
        self.events: list[str] = []
        self._prev_state: str | None = None
        self._prev_estop: bool = False
        self._prev_latched: bool = False
        self._prev_shots: int = 0
        self._prev_walk_state: str | None = None
        self._prev_walk_steps: int = 0

    # -- event log ---------------------------------------------------------

    def _log_event(self, now_ms: int, text: str) -> None:
        self.events.append(f"t={int(now_ms)}ms {text}")
        if len(self.events) > 500:
            del self.events[:-500]

    # -- outgoing commands (no arm/fire path) ------------------------------

    def next_command(self, *, hb: bool = True) -> bytes:
        """Return the next framed command datagram with the next sequence.

        A pending walk request is included for exactly one datagram and then
        automatically returns to ``"none"`` so the robot sees a clean
        none->direction edge and one press equals at most one step.
        """
        walk = self.pending_walk if self.mode == "manual" else "none"
        self.pending_walk = "none"
        frame = protocol.build_command(
            self.seq,
            self.token,
            self.mode,
            pan=self.pan,
            tilt=self.tilt,
            flaps=self.flaps,
            hb=bool(hb),
            walk=walk,
        )
        self.seq = protocol.next_seq(self.seq)
        self.commands_sent += 1
        return frame

    # -- manual-only walking controls (no network arm/fire path) -----------

    def request_walk(self, kind: str) -> None:
        """Queue one manual walking step (sent on the next command frame)."""
        if kind not in ("forward", "back", "turn_left", "turn_right"):
            raise ValueError("kind must be forward/back/turn_left/turn_right")
        if self.mode != "manual":
            raise ValueError("walking requires manual mode")
        self.pending_walk = kind

    def halt_walk(self) -> None:
        """Queue a halt/settle request; effective only in manual mode."""
        if self.mode != "manual":
            raise ValueError("walking requires manual mode")
        self.pending_walk = "halt"

    # -- operator aim/tracking controls ------------------------------------

    def stow(self) -> None:
        self.mode = "stow"
        self.pan = 0.0
        self.tilt = 0.0
        self.flaps = "closed"
        self.tracking_enabled = False
        self.click_lock = None
        self.pending_walk = "none"

    def deploy(self) -> None:
        self.mode = "track"
        self.flaps = "open"
        self.tracking_enabled = True
        self.pending_walk = "none"

    def set_manual(self, pan_deg: float, tilt_deg: float) -> None:
        self.pan, self.tilt = self._validated_aim(pan_deg, tilt_deg)
        self.mode = "manual"
        self.flaps = "open"
        self.tracking_enabled = False

    def set_tracking(self, enabled: bool) -> None:
        self.tracking_enabled = bool(enabled)
        if self.tracking_enabled:
            self.mode = "track"
            self.flaps = "open"
            self.pending_walk = "none"
        else:
            self.mode = "manual"
            if self.flaps != "open":
                self.flaps = "open"

    def set_aim(self, pan_deg: float, tilt_deg: float) -> None:
        """Update aim from the laptop tracker without changing the mode."""
        self.pan, self.tilt = self._validated_aim(pan_deg, tilt_deg)

    def set_click_lock(self, clicked: tuple[float, float] | None) -> None:
        if clicked is None:
            self.click_lock = None
            return
        if len(clicked) != 2:
            raise ValueError("clicked must be (x, y)")
        x, y = float(clicked[0]), float(clicked[1])
        if not (math.isfinite(x) and math.isfinite(y)):
            raise ValueError("clicked coordinates must be finite")
        if x < 0 or y < 0:
            raise ValueError("clicked coordinates must be non-negative")
        self.click_lock = (x, y)

    @staticmethod
    def _validated_aim(pan_deg: float, tilt_deg: float) -> tuple[float, float]:
        if isinstance(pan_deg, bool) or isinstance(tilt_deg, bool):
            raise ValueError("aim values must be numbers")
        pan = float(pan_deg)
        tilt = float(tilt_deg)
        if not (math.isfinite(pan) and math.isfinite(tilt)):
            raise ValueError("aim values must be finite")
        return (
            _clamp(pan, PAN_MIN, PAN_MAX),
            _clamp(tilt, TILT_MIN, TILT_MAX),
        )

    # -- incoming telemetry (read-only status) -----------------------------

    def handle_telemetry(
        self,
        data: bytes | bytearray | memoryview | Mapping[str, Any],
        *,
        now_ms: int | None = None,
    ) -> dict:
        """Parse and apply telemetry; raises ProtocolError if malformed."""
        if isinstance(data, (bytes, bytearray, memoryview)):
            telemetry = protocol.parse_telemetry(data)
        elif isinstance(data, Mapping):
            telemetry = dict(data)
        else:
            raise protocol.TelemetryError("telemetry must be framed bytes or a mapping")
        if now_ms is None:
            raw_ts = telemetry.get("ts_ms", 0)
            now_ms = int(raw_ts) if isinstance(raw_ts, (int, float)) else 0

        self.last_telemetry = telemetry
        self.link_ok = True

        state = telemetry.get("state")
        if isinstance(state, str) and state != self._prev_state:
            if self._prev_state is not None:
                self._log_event(now_ms, f"state {self._prev_state}->{state}")
            else:
                self._log_event(now_ms, f"state {state}")
            self._prev_state = state

        estop = bool(telemetry.get("estop", telemetry.get("estop_pressed", False)))
        if estop != self._prev_estop:
            self._log_event(now_ms, "ESTOP pressed" if estop else "ESTOP released")
            self._prev_estop = estop
        latched = bool(
            telemetry.get("estop_latched", telemetry.get("estop", False))
        )
        if latched != self._prev_latched:
            self._log_event(now_ms, "ESTOP latched" if latched else "ESTOP latch cleared")
            self._prev_latched = latched

        shots = telemetry.get("shots", telemetry.get("shot_count"))
        if isinstance(shots, int) and not isinstance(shots, bool) and shots >= 0:
            if shots > self._prev_shots:
                self._log_event(now_ms, f"shot count {self._prev_shots}->{shots}")
            self._prev_shots = shots

        walk_state = telemetry.get("walk_state")
        if isinstance(walk_state, str) and walk_state != self._prev_walk_state:
            self._log_event(now_ms, f"walk {walk_state}")
            self._prev_walk_state = walk_state
        walk_steps = telemetry.get("walk_steps", telemetry.get("walk_step_count"))
        if (
            isinstance(walk_steps, int)
            and not isinstance(walk_steps, bool)
            and walk_steps >= self._prev_walk_steps
        ):
            if walk_steps > self._prev_walk_steps:
                self._log_event(
                    now_ms,
                    f"walk steps {self._prev_walk_steps}->{walk_steps}",
                )
            self._prev_walk_steps = walk_steps
        return telemetry

    def mark_link_timeout(self, now_ms: int = 0) -> None:
        if self.link_ok:
            self.link_ok = False
            self._log_event(now_ms, "link timeout")

    @property
    def shots(self) -> int:
        return self._prev_shots

    @property
    def state_label(self) -> str:
        if not self.link_ok:
            return "NO LINK"
        if self.last_telemetry is None:
            return "NO TELEMETRY"
        return str(self.last_telemetry.get("state", "UNKNOWN"))

    def snapshot(self) -> dict:
        t = self.last_telemetry or {}
        return {
            "host": self.host,
            "udp_port": self.udp_port,
            "telemetry_port": self.telemetry_port,
            "mode": self.mode,
            "pan": self.pan,
            "tilt": self.tilt,
            "flaps": self.flaps,
            "tracking_enabled": self.tracking_enabled,
            "seq": self.seq,
            "commands_sent": self.commands_sent,
            "link_ok": self.link_ok,
            "state": self.state_label,
            "armed": bool(t.get("armed", t.get("arm", False))),
            "estop": bool(t.get("estop", t.get("estop_pressed", False))),
            "estop_latched": bool(t.get("estop_latched", False)),
            "link_fresh": bool(t.get("link", False)),
            "flaps_state": str(t.get("flaps", "closed")),
            "deploy": str(t.get("deploy", "stowed")),
            "deploy_out": bool(t.get("deploy_out", False)),
            "deploy_settled": bool(t.get("deploy_settled", False)),
            "shots": self.shots,
            "pending_walk": self.pending_walk,
            "walk_state": str(t.get("walk_state", "idle")),
            "walk_kind": str(t.get("walk_kind", "none")),
            "walk_steps": self._prev_walk_steps,
            "walk_disc_down": bool(t.get("walk_disc_down", False)),
            "walk_hip_targets": t.get("walk_hip_targets", []),
            "walk_moving_hips": t.get("walk_moving_hips", []),
            "walk_manual_only": True,
            "events": list(self.events),
        }


# ---------------------------------------------------------------------------
# Optional PySide6 UI (imported lazily)
# ---------------------------------------------------------------------------


class _TelemetryReceiver(threading.Thread):
    """Background UDP listener for CRC-framed telemetry."""

    def __init__(self, port: int, out_queue: "queue.Queue[tuple[str, Any]]"):
        super().__init__(daemon=True)
        self.port = int(port)
        self.out_queue = out_queue
        self._stop_event = threading.Event()
        self._sock: socket.socket | None = None

    def run(self) -> None:  # pragma: no cover - requires live network/UI
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            sock.bind(("0.0.0.0", self.port))
            sock.settimeout(0.25)
            self._sock = sock
        except OSError as exc:
            self.out_queue.put(("error", f"telemetry bind failed: {exc}"))
            return
        try:
            while not self._stop_event.is_set():
                try:
                    data, _addr = sock.recvfrom(protocol.MAX_FRAME_BYTES + 1)
                except socket.timeout:
                    continue
                except OSError:
                    break
                self.out_queue.put(("packet", data))
        finally:
            try:
                sock.close()
            except OSError:
                pass

    def stop(self) -> None:
        self._stop_event.set()
        sock = self._sock
        if sock is not None:
            try:
                sock.close()
            except OSError:
                pass


def _create_dashboard_window(config: DashboardConfig):
    """Build the real-link PySide6 window (caller has verified PySide6)."""
    from PySide6 import QtCore, QtGui, QtWidgets

    from .detector import PersonDetector
    from .sounds import SoundPlayer

    class VideoWorker(QtCore.QThread):
        frame_ready = QtCore.Signal(object)
        status = QtCore.Signal(str)

        def __init__(self, stream_url: str):
            super().__init__()
            self.stream_url = stream_url
            self._stop = False

        def run(self):  # pragma: no cover - requires cv2/network
            try:
                import cv2  # lazy optional dependency
            except Exception as exc:
                self.status.emit(f"OpenCV unavailable: {exc}")
                return
            cap = cv2.VideoCapture(self.stream_url)
            if not cap.isOpened():
                self.status.emit(f"cannot open MJPEG stream {self.stream_url}")
                cap.release()
                return
            while not self._stop:
                ok, frame = cap.read()
                if not ok or frame is None:
                    self.status.emit("MJPEG stream read failed")
                    break
                self.frame_ready.emit(frame)
                self.msleep(10)
            cap.release()

        def stop(self):
            self._stop = True
            self.wait(1500)

    class ClickableVideoLabel(QtWidgets.QLabel):
        clicked = QtCore.Signal(float, float)

        def mousePressEvent(self, event):
            pos = event.position()
            self.clicked.emit(float(pos.x()), float(pos.y()))
            super().mousePressEvent(event)

    class DashboardWindow(QtWidgets.QMainWindow):
        def __init__(self):
            super().__init__()
            self.setWindowTitle("OVIS-1 Dashboard (read-only arm/E-stop; no fire control)")
            self.core = DashboardCore(
                config.token,
                host=config.host,
                udp_port=config.udp_port,
                telemetry_port=config.telemetry_port,
            )
            self.sounds = SoundPlayer(enabled=config.audio, min_interval_ms=150.0)
            self._udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            self._queue: queue.Queue = queue.Queue()
            self._receiver = _TelemetryReceiver(config.telemetry_port, self._queue)
            self._receiver.start()
            self._detector: PersonDetector | None = None
            self._detector_failed = False
            self._tracker = TrackingController(frame_width=640, frame_height=480)
            self._last_frame = None
            self._last_frame_size = (640, 480)
            self._last_track_time: float | None = None
            self._last_telemetry_time: float | None = None
            self._prev_state_for_sound = "DISARMED"
            self._prev_track_label = None
            self._events_shown = 0
            self._link_error_logged = False
            self._build_ui()
            self.video = VideoWorker(config.stream_url)
            self.video.frame_ready.connect(self._on_frame)
            self.video.status.connect(self._on_video_status)
            self.video.start()
            self.timer = QtCore.QTimer(self)
            self.timer.timeout.connect(self._tick)
            self.timer.start(50)
            self._last_send = 0.0

        def _build_ui(self):
            root = QtWidgets.QWidget()
            self.setCentralWidget(root)
            layout = QtWidgets.QVBoxLayout(root)

            status_bar = QtWidgets.QHBoxLayout()
            self.link_label = QtWidgets.QLabel("LINK: LOST")
            self.arm_label = QtWidgets.QLabel("STATE: NO TELEMETRY")
            self.estop_label = QtWidgets.QLabel("E-STOP: --")
            self.flaps_label = QtWidgets.QLabel("FLAPS: --")
            self.shots_label = QtWidgets.QLabel("SHOTS: 0")
            for widget in (
                self.link_label, self.arm_label, self.estop_label,
                self.flaps_label, self.shots_label,
            ):
                widget.setStyleSheet("font-weight: bold; padding: 4px;")
                status_bar.addWidget(widget)
            status_bar.addStretch(1)
            layout.addLayout(status_bar)

            body = QtWidgets.QHBoxLayout()
            self.video_label = ClickableVideoLabel("Waiting for MJPEG stream...")
            self.video_label.setMinimumSize(640, 480)
            self.video_label.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
            self.video_label.setStyleSheet("background:#111; color:#aaa;")
            self.video_label.clicked.connect(self._on_video_click)
            body.addWidget(self.video_label, 3)

            panel = QtWidgets.QVBoxLayout()
            aim_group = QtWidgets.QGroupBox("Manual aim (no fire control)")
            aim_layout = QtWidgets.QVBoxLayout(aim_group)
            self.pan_slider = QtWidgets.QSlider(QtCore.Qt.Orientation.Horizontal)
            self.pan_slider.setRange(int(PAN_MIN), int(PAN_MAX))
            self.pan_value = QtWidgets.QLabel("Pan: 0°")
            self.tilt_slider = QtWidgets.QSlider(QtCore.Qt.Orientation.Horizontal)
            self.tilt_slider.setRange(int(TILT_MIN), int(TILT_MAX))
            self.tilt_value = QtWidgets.QLabel("Tilt: 0°")
            self.pan_slider.valueChanged.connect(
                lambda v: self.pan_value.setText(f"Pan: {v}°")
            )
            self.tilt_slider.valueChanged.connect(
                lambda v: self.tilt_value.setText(f"Tilt: {v}°")
            )
            self.apply_manual_btn = QtWidgets.QPushButton("Apply manual aim")
            self.apply_manual_btn.clicked.connect(self._apply_manual)
            aim_layout.addWidget(self.pan_value)
            aim_layout.addWidget(self.pan_slider)
            aim_layout.addWidget(self.tilt_value)
            aim_layout.addWidget(self.tilt_slider)
            aim_layout.addWidget(self.apply_manual_btn)
            panel.addWidget(aim_group)

            action_group = QtWidgets.QGroupBox("Deploy / tracking (no fire control)")
            action_layout = QtWidgets.QVBoxLayout(action_group)
            self.deploy_btn = QtWidgets.QPushButton("Deploy + track")
            self.stow_btn = QtWidgets.QPushButton("Stow")
            self.tracking_check = QtWidgets.QCheckBox("Tracking enabled")
            self.deploy_btn.clicked.connect(self._deploy)
            self.stow_btn.clicked.connect(self._stow)
            self.tracking_check.toggled.connect(self._toggle_tracking)
            action_layout.addWidget(self.deploy_btn)
            action_layout.addWidget(self.stow_btn)
            action_layout.addWidget(self.tracking_check)
            panel.addWidget(action_group)

            walk_group = QtWidgets.QGroupBox("Walking (manual only, floor area)")
            walk_layout = QtWidgets.QVBoxLayout(walk_group)
            self.walk_status = QtWidgets.QLabel("WALK: idle")
            walk_layout.addWidget(self.walk_status)
            walk_row = QtWidgets.QHBoxLayout()
            for label, kind in (("Fwd", "forward"), ("Back", "back"),
                                ("Turn L", "turn_left"), ("Turn R", "turn_right")):
                btn = QtWidgets.QPushButton(label)
                btn.clicked.connect(lambda _=False, k=kind: self._request_walk(k))
                walk_row.addWidget(btn)
            walk_layout.addLayout(walk_row)
            self.walk_halt_btn = QtWidgets.QPushButton("Halt / settle")
            self.walk_halt_btn.clicked.connect(self._halt_walk)
            walk_layout.addWidget(self.walk_halt_btn)
            panel.addWidget(walk_group)

            self.event_log = QtWidgets.QPlainTextEdit()
            self.event_log.setReadOnly(True)
            self.event_log.setMaximumBlockCount(300)
            self.event_log.setPlaceholderText("Event log...")
            panel.addWidget(QtWidgets.QLabel("Event log"))
            panel.addWidget(self.event_log, 1)
            body.addLayout(panel, 1)
            layout.addLayout(body, 1)

        # -- operator controls (never arm/fire) ---------------------------
        def _append_log(self, text: str):
            self.event_log.appendPlainText(text)

        def _deploy(self):
            self.core.deploy()
            self.tracking_check.blockSignals(True)
            self.tracking_check.setChecked(True)
            self.tracking_check.blockSignals(False)
            self._append_log("deploy requested (tracking on)")
            self.sounds.play("deploy")

        def _stow(self):
            self.core.stow()
            self.tracking_check.blockSignals(True)
            self.tracking_check.setChecked(False)
            self.tracking_check.blockSignals(False)
            self._append_log("stow requested")

        def _toggle_tracking(self, checked: bool):
            self.core.set_tracking(checked)
            self._append_log(f"tracking {'enabled' if checked else 'disabled'}")

        def _apply_manual(self):
            self.core.set_manual(self.pan_slider.value(), self.tilt_slider.value())
            self.tracking_check.blockSignals(True)
            self.tracking_check.setChecked(False)
            self.tracking_check.blockSignals(False)
            self._append_log(
                f"manual aim pan={self.core.pan:.1f} tilt={self.core.tilt:.1f}"
            )

        def _request_walk(self, kind: str):
            try:
                self.core.request_walk(kind)
            except ValueError as exc:
                self._append_log(f"walk request rejected: {exc}")
                return
            self._append_log(f"walk request {kind} (one step; manual only)")

        def _halt_walk(self):
            try:
                self.core.halt_walk()
            except ValueError as exc:
                self._append_log(f"walk halt rejected: {exc}")
                return
            self._append_log("walk halt/settle requested")

        def _on_video_click(self, x: float, y: float):
            w, h = self._last_frame_size
            lw = max(1, self.video_label.width())
            lh = max(1, self.video_label.height())
            fx = x / lw * w
            fy = y / lh * h
            self.core.set_click_lock((fx, fy))
            self._append_log(f"click lock at pixel ({fx:.0f}, {fy:.0f})")

        # -- video / tracking ---------------------------------------------
        def _on_video_status(self, text: str):
            self._append_log(f"video: {text}")
            self.video_label.setText(text)

        def _on_frame(self, frame):
            self._last_frame = frame
            try:
                h, w = frame.shape[:2]
                self._last_frame_size = (int(w), int(h))
                rgb = frame[:, :, ::-1].copy()
                image = QtGui.QImage(
                    rgb.data, int(w), int(h), int(rgb.strides[0]),
                    QtGui.QImage.Format.Format_RGB888,
                ).copy()
                pixmap = QtGui.QPixmap.fromImage(image).scaled(
                    self.video_label.size(),
                    QtCore.Qt.AspectRatioMode.KeepAspectRatio,
                    QtCore.Qt.TransformationMode.SmoothTransformation,
                )
                self.video_label.setPixmap(pixmap)
            except Exception:
                return
            if self.core.tracking_enabled:
                self._run_tracking_update()

        def _run_tracking_update(self):
            if self._detector is None and not self._detector_failed:
                try:
                    self._detector = PersonDetector()
                except Exception as exc:
                    self._detector_failed = True
                    self._append_log(f"person detector unavailable: {exc}")
            if self._detector is None or self._last_frame is None:
                return
            now = time.monotonic()
            dt = 0.05 if self._last_track_time is None else now - self._last_track_time
            dt = max(0.01, min(0.5, dt))
            self._last_track_time = now
            w, h = self._last_frame_size
            try:
                detections = self._detector.detect(self._last_frame)
                result = self._tracker.update(
                    dt, detections, clicked=self.core.click_lock,
                    frame_width=w, frame_height=h,
                )
            except Exception:
                return
            self.core.set_aim(result.pan_deg, result.tilt_deg)
            if result.state != self._prev_track_label:
                if result.state == "TRACK" and self._prev_track_label != "TRACK":
                    self.sounds.play("target_found")
                    self._append_log("tracking: target found")
                elif self._prev_track_label == "TRACK" and result.state != "TRACK":
                    self.sounds.play("target_lost")
                    self._append_log("tracking: target lost")
                self._prev_track_label = result.state

        # -- periodic network / telemetry ---------------------------------
        def _tick(self):
            now = time.monotonic()
            if now - self._last_send >= 0.1:
                self._last_send = now
                try:
                    frame = self.core.next_command(hb=True)
                    self._udp.sendto(frame, (config.host, config.udp_port))
                    self._link_error_logged = False
                except OSError as exc:
                    if not self._link_error_logged:
                        self._append_log(f"command send failed: {exc}")
                        self._link_error_logged = True
            while True:
                try:
                    kind, payload = self._queue.get_nowait()
                except queue.Empty:
                    break
                if kind == "packet":
                    try:
                        self.core.handle_telemetry(payload)
                        self._last_telemetry_time = time.monotonic()
                    except protocol.ProtocolError as exc:
                        self._append_log(f"bad telemetry rejected: {exc}")
                else:
                    self._append_log(str(payload))
            if (
                self._last_telemetry_time is not None
                and time.monotonic() - self._last_telemetry_time > 0.5
            ):
                self.core.mark_link_timeout()
            self._update_status()
            self._drain_events()

        def _update_status(self):
            snap = self.core.snapshot()
            if snap["link_ok"]:
                self.link_label.setText("LINK: OK")
                self.link_label.setStyleSheet("font-weight:bold;padding:4px;color:#1b8a2f;")
            else:
                self.link_label.setText("LINK: LOST")
                self.link_label.setStyleSheet("font-weight:bold;padding:4px;color:#b00020;")
            state = snap["state"]
            self.arm_label.setText(f"STATE: {state}")
            color = "#b00020" if state == "ESTOP" else ("#8a6d00" if state == "ARMED" else "#333")
            self.arm_label.setStyleSheet(f"font-weight:bold;padding:4px;color:{color};")
            estop_text = "PRESSED" if snap["estop"] else (
                "LATCHED" if snap["estop_latched"] else "CLEAR"
            )
            self.estop_label.setText(f"E-STOP: {estop_text}")
            t = self.core.last_telemetry or {}
            self.flaps_label.setText(f"FLAPS: {str(t.get('flaps', '--')).upper()}")
            self.shots_label.setText(f"SHOTS: {snap['shots']}")
            self.walk_status.setText(
                f"WALK: {snap['walk_state']} steps={snap['walk_steps']} "
                f"disc={'DOWN' if snap['walk_disc_down'] else 'up'}"
            )
            if state == "ESTOP" and self._prev_state_for_sound != "ESTOP":
                self.sounds.play("fault")
            elif self._prev_state_for_sound == "ARMED" and state != "ARMED":
                self.sounds.play("disarmed")
            self._prev_state_for_sound = state

        def _drain_events(self):
            events = self.core.events
            while self._events_shown < len(events):
                self.event_log.appendPlainText(events[self._events_shown])
                self._events_shown += 1

        def closeEvent(self, event):
            self.timer.stop()
            try:
                self.video.stop()
            except Exception:
                pass
            self._receiver.stop()
            try:
                self._udp.close()
            except OSError:
                pass
            if self._detector is not None:
                self._detector.close()
            self.sounds.close()
            super().closeEvent(event)

    return DashboardWindow()


def _create_sim_window(
    *,
    token: str,
    seconds: float,
    fps: float,
    source: Any,
    source_name: str,
    link: str,
    udp_host: str,
    udp_port: int,
    telemetry_port: int,
    bind_host: str,
    log_dir: str | None,
    audio: bool,
    tracking_enabled: bool,
    click_lock: tuple[float, float] | None,
    tracker: TrackingController | None,
    frame_width: int,
    frame_height: int,
    physical_arm_fn: Callable[[int], bool] | None,
    physical_fire_fn: Callable[[int], bool] | None,
):
    """Build interactive simulation window (PySide6 imported by caller)."""
    from PySide6 import QtCore, QtGui, QtWidgets

    from .logger import EventLogger
    from .sim import FakeRobotLink, UdpLink
    from .sounds import SoundPlayer

    class SimCanvas(QtWidgets.QWidget):
        def __init__(self):
            super().__init__()
            self.setMinimumSize(560, 420)
            self.detections: list = []
            self.tracker = None
            self.frame_size = (640, 480)
            self.track_state = "STOW"

        def update_scene(self, detections, tracker, frame_size, track_state):
            self.detections = list(detections)
            self.tracker = tracker
            self.frame_size = frame_size
            self.track_state = track_state
            self.update()

        def paintEvent(self, event):
            painter = QtGui.QPainter(self)
            painter.fillRect(self.rect(), QtGui.QColor("#121416"))
            fw, fh = self.frame_size
            w, h = self.width(), self.height()
            sx, sy = w / max(1, fw), h / max(1, fh)
            painter.setPen(QtGui.QPen(QtGui.QColor("#2c3a44")))
            painter.drawLine(w // 2, 0, w // 2, h)
            painter.drawLine(0, h // 2, w, h // 2)
            painter.setPen(QtGui.QPen(QtGui.QColor("#3ddc84"), 2))
            for det in self.detections:
                painter.drawRect(
                    int(det.x1 * sx), int(det.y1 * sy),
                    int(det.width * sx), int(det.height * sy),
                )
                painter.drawText(int(det.x1 * sx) + 4, max(14, int(det.y1 * sy) - 4), "person")
            if self.tracker is not None:
                aim_x = w / 2 + self.tracker.pan_deg / 80.0 * (w / 2)
                aim_y = h / 2 - self.tracker.tilt_deg / 20.0 * (h / 2)
                painter.setPen(QtGui.QPen(QtGui.QColor("#ffb000"), 2))
                painter.drawLine(w // 2, h // 2, int(aim_x), int(aim_y))
                painter.setBrush(QtGui.QColor("#ffb000"))
                painter.drawEllipse(QtCore.QPointF(aim_x, aim_y), 5, 5)
            painter.setPen(QtGui.QColor("#dddddd"))
            painter.drawText(10, 20, f"SIM ({source_name}) state={self.track_state}")

    class SimulationWindow(QtWidgets.QMainWindow):
        def __init__(self):
            super().__init__()
            self.setWindowTitle("OVIS-1 Simulation (synthetic/webcam, no hardware)")
            self.token = token
            self.tracker = tracker or TrackingController(
                frame_width=frame_width, frame_height=frame_height
            )
            self.source = source
            self.tracking_enabled = bool(tracking_enabled)
            self.click_lock = click_lock
            self.seconds = float(seconds)
            self.fps = float(fps)
            self.dt_s = 1.0 / self.fps
            self.max_frames = max(1, int(round(self.seconds * self.fps)))
            self.index = 0
            self.core = DashboardCore(token, host=udp_host,
                                      udp_port=udp_port, telemetry_port=telemetry_port)
            if self.tracking_enabled:
                self.core.deploy()
            self.fake = FakeRobotLink(token) if link == "fake" else None
            self.udp = None
            if link == "udp":
                self.udp = UdpLink(udp_host, port=udp_port,
                                   telemetry_port=telemetry_port, bind_host=bind_host)
            self.logger = EventLogger(log_dir) if log_dir else None
            self.sounds = SoundPlayer(enabled=audio, min_interval_ms=120.0)
            self.events_shown = 0
            self.prev_track_state = None
            self.prev_state = None
            self._build_ui()
            self.timer = QtCore.QTimer(self)
            self.timer.timeout.connect(self._step)
            self.timer.start(max(10, int(1000.0 / self.fps)))

        def _build_ui(self):
            root = QtWidgets.QWidget()
            self.setCentralWidget(root)
            layout = QtWidgets.QVBoxLayout(root)
            bar = QtWidgets.QHBoxLayout()
            self.link_label = QtWidgets.QLabel("LINK: --")
            self.state_label = QtWidgets.QLabel("STATE: NO TELEMETRY")
            self.estop_label = QtWidgets.QLabel("E-STOP: CLEAR")
            self.shots_label = QtWidgets.QLabel("SHOTS: 0")
            for w in (self.link_label, self.state_label, self.estop_label, self.shots_label):
                w.setStyleSheet("font-weight:bold;padding:4px;")
                bar.addWidget(w)
            bar.addStretch(1)
            layout.addLayout(bar)
            body = QtWidgets.QHBoxLayout()
            self.canvas = SimCanvas()
            body.addWidget(self.canvas, 3)
            panel = QtWidgets.QVBoxLayout()
            self.tracking_check = QtWidgets.QCheckBox("Tracking enabled")
            self.tracking_check.setChecked(self.tracking_enabled)
            self.tracking_check.toggled.connect(self._toggle_tracking)
            self.deploy_btn = QtWidgets.QPushButton("Deploy + track")
            self.stow_btn = QtWidgets.QPushButton("Stow")
            self.deploy_btn.clicked.connect(self._deploy)
            self.stow_btn.clicked.connect(self._stow)
            self.pan_slider = QtWidgets.QSlider(QtCore.Qt.Orientation.Horizontal)
            self.pan_slider.setRange(int(PAN_MIN), int(PAN_MAX))
            self.tilt_slider = QtWidgets.QSlider(QtCore.Qt.Orientation.Horizontal)
            self.tilt_slider.setRange(int(TILT_MIN), int(TILT_MAX))
            self.apply_manual_btn = QtWidgets.QPushButton("Apply manual aim")
            self.apply_manual_btn.clicked.connect(self._apply_manual)
            self.walk_status = QtWidgets.QLabel("WALK: idle")
            walk_row = QtWidgets.QHBoxLayout()
            for label, kind in (("Fwd", "forward"), ("Back", "back"),
                                ("Turn L", "turn_left"), ("Turn R", "turn_right")):
                btn = QtWidgets.QPushButton(label)
                btn.clicked.connect(lambda _=False, k=kind: self._request_walk(k))
                walk_row.addWidget(btn)
            walk_halt_btn = QtWidgets.QPushButton("Halt / settle")
            walk_halt_btn.clicked.connect(self._halt_walk)
            self.event_log = QtWidgets.QPlainTextEdit()
            self.event_log.setReadOnly(True)
            self.event_log.setMaximumBlockCount(300)
            for w in (self.tracking_check, self.deploy_btn, self.stow_btn,
                      QtWidgets.QLabel("Pan"), self.pan_slider,
                      QtWidgets.QLabel("Tilt"), self.tilt_slider,
                      self.apply_manual_btn, self.walk_status,
                      QtWidgets.QLabel("Event log"), self.event_log):
                panel.addWidget(w)
            panel.addLayout(walk_row)
            panel.addWidget(walk_halt_btn)
            panel.removeWidget(self.event_log)
            panel.addWidget(self.event_log)
            body.addLayout(panel, 1)
            layout.addLayout(body, 1)

        def _deploy(self):
            self.tracking_enabled = True
            self.tracking_check.blockSignals(True)
            self.tracking_check.setChecked(True)
            self.tracking_check.blockSignals(False)
            self.core.deploy()
            self.sounds.play("deploy")

        def _stow(self):
            self.tracking_enabled = False
            self.tracking_check.blockSignals(True)
            self.tracking_check.setChecked(False)
            self.tracking_check.blockSignals(False)
            self.core.stow()

        def _toggle_tracking(self, checked: bool):
            self.tracking_enabled = checked
            self.core.set_tracking(checked)

        def _apply_manual(self):
            self.tracking_enabled = False
            self.tracking_check.blockSignals(True)
            self.tracking_check.setChecked(False)
            self.tracking_check.blockSignals(False)
            self.core.set_manual(self.pan_slider.value(), self.tilt_slider.value())

        def _request_walk(self, kind: str):
            try:
                self.core.request_walk(kind)
            except ValueError as exc:
                self.event_log.appendPlainText(f"walk request rejected: {exc}")

        def _halt_walk(self):
            try:
                self.core.halt_walk()
            except ValueError as exc:
                self.event_log.appendPlainText(f"walk halt rejected: {exc}")

        def _step(self):
            if self.index >= self.max_frames:
                self.timer.stop()
                return
            now_ms = int(round(self.index * 1000.0 / self.fps))
            now_s = self.index * self.dt_s
            self.index += 1
            fw = int(getattr(self.source, "frame_width", frame_width))
            fh = int(getattr(self.source, "frame_height", frame_height))
            if hasattr(self.source, "detections_at"):
                detections = list(self.source.detections_at(now_s))
            else:
                detections = list(self.source.step(self.dt_s))
            if self.tracking_enabled:
                result = self.tracker.update(
                    self.dt_s, detections, clicked=self.click_lock,
                    frame_width=fw, frame_height=fh,
                )
                self.core.tracking_enabled = True
                self.core.mode = "track"
                self.core.flaps = "open" if result.state == "TRACK" else "closed"
                self.core.set_aim(result.pan_deg, result.tilt_deg)
                track_state = result.state
                selected = result.target
                if result.state != self.prev_track_state:
                    if result.state == "TRACK" and self.prev_track_state != "TRACK":
                        self.sounds.play("target_found")
                    elif self.prev_track_state == "TRACK" and result.state != "TRACK":
                        self.sounds.play("target_lost")
                    self.prev_track_state = result.state
            else:
                track_state = "STOW"
                selected = None
            datagram = self.core.next_command(hb=True)
            out = None
            if self.fake is not None:
                self.fake.physical_arm = bool(
                    physical_arm_fn(now_ms) if physical_arm_fn else False
                )
                self.fake.physical_fire = bool(
                    physical_fire_fn(now_ms) if physical_fire_fn else False
                )
                out = self.fake.receive_command(datagram, now_ms)
                telemetry_bytes = self.fake.build_telemetry(now_ms, out)
                self.core.handle_telemetry(telemetry_bytes)
                if self.logger:
                    self.logger.log_controller_step(
                        now_ms, out, detections, frame_width=fw,
                        frame_height=fh, selected=selected,
                    )
            elif self.udp is not None:
                self.udp.send(datagram)
                for packet in self.udp.poll_telemetry():
                    try:
                        self.core.handle_telemetry(packet)
                    except protocol.ProtocolError:
                        pass
                if self.logger:
                    self.logger.log_detections(now_ms, fw, fh, detections, selected)
            self.canvas.update_scene(detections, self.tracker, (fw, fh), track_state)
            self._update_ui()

        def _update_ui(self):
            snap = self.core.snapshot()
            self.link_label.setText("LINK: OK" if snap["link_ok"] else "LINK: LOST")
            self.state_label.setText(f"STATE: {snap['state']}")
            estop_text = "PRESSED" if snap["estop"] else (
                "LATCHED" if snap["estop_latched"] else "CLEAR"
            )
            self.estop_label.setText(f"E-STOP: {estop_text}")
            self.shots_label.setText(f"SHOTS: {snap['shots']}")
            self.walk_status.setText(
                f"WALK: {snap['walk_state']} steps={snap['walk_steps']} "
                f"disc={'DOWN' if snap['walk_disc_down'] else 'up'}"
            )
            while self.events_shown < len(self.core.events):
                self.event_log.appendPlainText(self.core.events[self.events_shown])
                self.events_shown += 1
            state = snap["state"]
            if state != self.prev_state:
                if state == "ESTOP":
                    self.sounds.play("fault")
                elif self.prev_state == "ARMED" and state != "ARMED":
                    self.sounds.play("disarmed")
                self.prev_state = state

        def closeEvent(self, event):
            self.timer.stop()
            if self.logger:
                self.logger.close()
            if self.udp:
                self.udp.close()
            self.sounds.close()
            super().closeEvent(event)

    return SimulationWindow()


def run_dashboard(config: DashboardConfig) -> int:
    """Run the real-link dashboard (requires PySide6 + OpenCV for video)."""
    if not has_pyside6():
        print(
            "PySide6 is not installed; dashboard UI unavailable. Core protocol / "
            "simulation still work headless.",
            file=sys.stderr,
        )
        return 2
    from PySide6 import QtWidgets  # lazy optional dependency

    try:
        protocol.validate_token(config.token)
    except protocol.ProtocolError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    app = QtWidgets.QApplication.instance() or QtWidgets.QApplication(sys.argv[:1])
    window = _create_dashboard_window(config)
    window.show()
    return int(app.exec())


def run_sim_gui(
    *,
    token: str,
    seconds: float,
    fps: float,
    source: Any,
    source_name: str,
    link: str,
    udp_host: str,
    udp_port: int,
    telemetry_port: int,
    bind_host: str,
    log_dir: str | None,
    audio: bool,
    tracking_enabled: bool,
    click_lock: tuple[float, float] | None,
    tracker: TrackingController | None,
    frame_width: int,
    frame_height: int,
    physical_arm_fn: Callable[[int], bool] | None,
    physical_fire_fn: Callable[[int], bool] | None,
) -> int:
    """Run the interactive PySide6 simulation window."""
    if not has_pyside6():
        return 2
    from PySide6 import QtWidgets  # lazy optional dependency

    app = QtWidgets.QApplication.instance() or QtWidgets.QApplication(sys.argv[:1])
    window = _create_sim_window(
        token=token, seconds=seconds, fps=fps, source=source,
        source_name=source_name, link=link, udp_host=udp_host,
        udp_port=udp_port, telemetry_port=telemetry_port, bind_host=bind_host,
        log_dir=log_dir, audio=audio, tracking_enabled=tracking_enabled,
        click_lock=click_lock, tracker=tracker, frame_width=frame_width,
        frame_height=frame_height, physical_arm_fn=physical_arm_fn,
        physical_fire_fn=physical_fire_fn,
    )
    return int(app.exec())


def main(argv: Sequence[str] | None = None) -> int:
    import argparse

    parser = argparse.ArgumentParser(
        prog="python3 -m ovis.dashboard",
        description="OVIS-1 dashboard (read-only telemetry, no fire/arm control)",
    )
    parser.add_argument("--token", required=True,
                        help="16-hex session token from firmware serial")
    parser.add_argument("--host", default="192.168.4.1")
    parser.add_argument("--udp-port", type=int, default=protocol.UDP_PORT)
    parser.add_argument("--telemetry-port", type=int, default=protocol.TELEMETRY_PORT)
    parser.add_argument("--stream-url", default="http://192.168.4.1:81/stream")
    parser.add_argument("--audio", action="store_true")
    args = parser.parse_args(list(argv) if argv is not None else None)
    return run_dashboard(
        DashboardConfig(
            token=args.token, host=args.host, udp_port=args.udp_port,
            telemetry_port=args.telemetry_port, stream_url=args.stream_url,
            audio=args.audio,
        )
    )


if __name__ == "__main__":
    raise SystemExit(main())
