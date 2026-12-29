"""Webcam-only OVIS-1 simulation CLI and in-process fake robot link.

Simulation never talks to or moves real hardware.  It drives a synthetic (or
webcam) person-detection source into the tracking controller, sends real
protocol-framed commands through either an in-process fake firmware link or
real UDP, and logs/draws only metadata.  Run headless for deterministic tests::

    python3 -m ovis.sim --headless --seconds 10

The fake robot link uses the same ``CommandReceiver`` and ``ControllerModel``
as the real firmware reference: incoming commands can only aim/stow/track.
Shots can happen in simulation only when the *physical* FIRE input of the
fake controller is scripted (e.g. ``--demo-physical-fire``); no dashboard or
network command can cause a shot.
"""

from __future__ import annotations

import argparse
import json
import math
import socket
import sys
import time
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Callable, Iterable

from . import protocol
from .calibration import CalibrationError, load_calibration
from .controller_model import ControllerModel, ControllerOutput
from .detector import (
    DetectorUnavailableError,
    PersonDetector,
    SyntheticPersonSource,
    WebcamSource,
    filter_person_detections,
)
from .logger import EventLogger
from .sounds import SoundPlayer
from .tracking import Detection, TrackingController

DEFAULT_FPS = 20.0


# ---------------------------------------------------------------------------
# Fake firmware link and UDP transport
# ---------------------------------------------------------------------------


class FakeRobotLink:
    """In-process stand-in for the ESP32 firmware (protocol + safety model)."""

    def __init__(self, token: str):
        self.token = protocol.validate_token(token)
        self.receiver = protocol.CommandReceiver(self.token)
        self.controller = ControllerModel()
        self.physical_arm = False
        self.physical_fire = False
        self.estop_pressed = False
        self.telemetry_seq = 0
        self.last_output: ControllerOutput | None = None

    def receive_command(self, datagram: bytes, now_ms: int) -> ControllerOutput:
        """Validate one UDP command then tick the reference controller."""
        cmd = self.receiver.accept(datagram)  # raises ProtocolError if bad
        if cmd["hb"]:
            self.controller.receive_heartbeat(now_ms)
        self.controller.apply_network_command(cmd)
        out = self.controller.tick(
            now_ms,
            arm_switch=self.physical_arm,
            fire_raw=self.physical_fire,
            estop_pressed=self.estop_pressed,
        )
        self.last_output = out
        return out

    def build_telemetry(self, now_ms: int, out: ControllerOutput | None = None) -> bytes:
        out = out if out is not None else self.last_output
        if out is None:
            out = self.controller.tick(now_ms)
        seq = self.telemetry_seq
        self.telemetry_seq = protocol.next_seq(seq)
        fields = {
            "seq": seq,
            "ts_ms": now_ms,
            "state": out.state,
            "armed": out.armed,
            "flywheel_on": out.flywheel_on,
            "feed_active": out.feed_active,
            "launch_phase": out.launch_phase,
            "launch_remaining_ms": out.launch_remaining_ms,
            "shots": out.shots_fired,
            "estop": out.estop_pressed,
            "estop_latched": out.estop_latched,
            "link": out.link_fresh,
            "heartbeat_fault": out.heartbeat_fault,
            "freeze_aim": out.freeze_aim,
            "mode": out.mode,
            "pan": out.pan_target,
            "tilt": out.tilt_target,
            "flaps": "open" if out.flaps_open else "closed",
            "deploy": "out" if out.deploy_out else "stowed",
            "deploy_out": out.deploy_out,
            "deploy_settled": out.deploy_settled,
            "walk_state": out.walk_state,
            "walk_kind": out.walk_kind,
            "walk_steps": out.walk_step_count,
            "walk_disc_down": out.walk_disc_down,
            "walk_hip_targets": {
                hip: angle for hip, angle in out.walk_hip_targets
            },
            # Phase-2 dashboard/telemetry convenience aliases
            "walk_hip_deg": {
                hip: angle for hip, angle in out.walk_hip_targets
            },
            "disc_down": out.walk_disc_down,
            "walk_moving_hips": list(out.walk_moving_hips),
            "walk_stagger_ms": 100,
            "walk_manual_only": True,
        }
        return protocol.build_telemetry(fields)


class UdpLink:
    """Real UDP command sender + telemetry receiver on port 4211."""

    def __init__(
        self,
        host: str,
        port: int = protocol.UDP_PORT,
        telemetry_port: int = protocol.TELEMETRY_PORT,
        bind_host: str = "0.0.0.0",
    ):
        self.host = host
        self.port = int(port)
        self.send_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.recv_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.recv_sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.recv_sock.bind((bind_host, int(telemetry_port)))
        self.recv_sock.setblocking(False)
        self.telemetry_port = self.recv_sock.getsockname()[1]
        self.address = (host, self.port)
        self.sent = 0
        self.received = 0

    def send(self, datagram: bytes) -> None:
        self.send_sock.sendto(datagram, self.address)
        self.sent += 1

    def poll_telemetry(self, max_packets: int = 32) -> list[bytes]:
        packets: list[bytes] = []
        for _ in range(max_packets):
            try:
                data, _addr = self.recv_sock.recvfrom(protocol.MAX_FRAME_BYTES + 1)
            except (BlockingIOError, InterruptedError):
                break
            except OSError:
                break
            self.received += 1
            packets.append(data)
        return packets

    def close(self) -> None:
        for sock in (self.send_sock, self.recv_sock):
            try:
                sock.close()
            except OSError:
                pass


class WebcamDetectionSource:
    """Wraps WebcamSource + PersonDetector behind the sim source ``step`` API."""

    def __init__(self, webcam: WebcamSource, detector: PersonDetector):
        self.webcam = webcam
        self.detector = detector
        self.frame_width = webcam.width
        self.frame_height = webcam.height
        self.frames_read = 0

    def step(self, dt: float) -> list[Detection]:
        del dt
        ok, frame = self.webcam.read()
        if not ok or frame is None:
            return []
        self.frames_read += 1
        return filter_person_detections(self.detector.detect(frame))

    def close(self) -> None:
        try:
            self.detector.close()
        finally:
            self.webcam.close()

    def __enter__(self) -> "WebcamDetectionSource":
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        self.close()


# ---------------------------------------------------------------------------
# Simulation
# ---------------------------------------------------------------------------


@dataclass
class SimulationSummary:
    link: str
    source: str
    frames: int
    commands_sent: int
    telemetry_received: int
    telemetry_errors: int
    rejected_commands: int
    shots: int
    final_state: str
    final_pan_deg: float
    final_tilt_deg: float
    tracking_states: dict[str, int]
    events: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return asdict(self)


def _call_physical(fn: Callable[[int], bool] | None, now_ms: int, default: bool) -> bool:
    if fn is None:
        return default
    return bool(fn(now_ms))


def run_simulation(
    seconds: float = 5.0,
    *,
    fps: float = DEFAULT_FPS,
    source: Any | None = None,
    source_name: str = "synthetic",
    token: str | None = None,
    link: str = "fake",
    udp_host: str = "127.0.0.1",
    udp_port: int = protocol.UDP_PORT,
    telemetry_port: int = protocol.TELEMETRY_PORT,
    bind_host: str = "0.0.0.0",
    log_dir: str | Path | None = None,
    audio: bool = False,
    sound_player: Any | None = None,
    tracking_enabled: bool = True,
    frame_width: int = 640,
    frame_height: int = 480,
    seed: int = 0,
    click_lock: tuple[float, float] | None = None,
    tracker: TrackingController | None = None,
    physical_arm_fn: Callable[[int], bool] | None = None,
    physical_fire_fn: Callable[[int], bool] | None = None,
    estop_fn: Callable[[int], bool] | None = None,
) -> SimulationSummary:
    """Run a deterministic (or real-time webcam) simulation loop.

    The loop runs ``round(seconds * fps)`` frames.  Fake-link mode exercises
    command framing, token/sequence checks, heartbeat, controller state
    machine, telemetry framing and the tracking controller end to end.
    """
    if isinstance(seconds, bool) or not isinstance(seconds, (int, float)):
        raise ValueError("seconds must be a number")
    seconds = float(seconds)
    if not math.isfinite(seconds) or seconds <= 0:
        raise ValueError("seconds must be positive")
    if not math.isfinite(float(fps)) or fps <= 0:
        raise ValueError("fps must be positive")
    if link not in ("fake", "udp"):
        raise ValueError("link must be 'fake' or 'udp'")
    token = token if token is not None else protocol.generate_token()
    token = protocol.validate_token(token)

    owns_source = False
    if source is None:
        source = SyntheticPersonSource(
            frame_width=frame_width,
            frame_height=frame_height,
            seed=seed,
        )
        source_name = "synthetic"
        owns_source = True
    frame_width = int(getattr(source, "frame_width", frame_width))
    frame_height = int(getattr(source, "frame_height", frame_height))
    if tracker is None:
        tracker = TrackingController(
            frame_width=frame_width, frame_height=frame_height
        )

    frames = max(1, int(round(seconds * fps)))
    dt_s = 1.0 / float(fps)

    logger = EventLogger(log_dir) if log_dir is not None else None
    player = sound_player
    if player is None and audio:
        player = SoundPlayer(enabled=True, min_interval_ms=120.0)

    fake: FakeRobotLink | None = None
    udp: UdpLink | None = None
    if link == "fake":
        fake = FakeRobotLink(token)
    else:
        udp = UdpLink(
            udp_host,
            port=udp_port,
            telemetry_port=telemetry_port,
            bind_host=bind_host,
        )

    seq = 0
    commands_sent = 0
    telemetry_received = 0
    telemetry_errors = 0
    events: list[str] = []
    tracking_states: dict[str, int] = {}
    shots = 0
    final_state = "NO_TELEMETRY"
    prev_track_state: str | None = None
    prev_controller_state: str | None = None
    seen_shots = 0
    deploy_played = False
    last_telemetry: dict | None = None

    def play(sound: str) -> None:
        if player is not None:
            try:
                player.play(sound)
            except Exception:
                pass

    try:
        for index in range(frames):
            now_ms = int(round(index * 1000.0 / float(fps)))
            now_s = index * dt_s
            if hasattr(source, "detections_at"):
                detections = list(source.detections_at(now_s))
            else:
                detections = list(source.step(dt_s))

            if tracking_enabled:
                result = tracker.update(
                    dt_s,
                    detections,
                    clicked=click_lock,
                    frame_width=frame_width,
                    frame_height=frame_height,
                )
                mode = "track"
                pan = result.pan_deg
                tilt = result.tilt_deg
                flaps = "open" if result.state == "TRACK" else "closed"
                track_state = result.state
                selected = result.target
            else:
                mode = "stow"
                pan = 0.0
                tilt = 0.0
                flaps = "closed"
                track_state = "STOW"
                selected = None
            tracking_states[track_state] = tracking_states.get(track_state, 0) + 1

            if tracking_enabled and not deploy_played:
                events.append(f"t={now_ms}ms deploy")
                play("deploy")
                deploy_played = True
            if prev_track_state != "TRACK" and track_state == "TRACK":
                events.append(f"t={now_ms}ms target_found")
                play("target_found")
            elif prev_track_state == "TRACK" and track_state != "TRACK":
                events.append(f"t={now_ms}ms target_lost")
                play("target_lost")
            elif prev_track_state is not None and track_state != prev_track_state:
                events.append(f"t={now_ms}ms tracking {track_state.lower()}")
            prev_track_state = track_state

            datagram = protocol.build_command(
                seq,
                token,
                mode,
                pan=pan,
                tilt=tilt,
                flaps=flaps,
                hb=True,
            )
            seq = protocol.next_seq(seq)
            commands_sent += 1

            out: ControllerOutput | None = None
            if fake is not None:
                fake.physical_arm = _call_physical(physical_arm_fn, now_ms, False)
                fake.physical_fire = _call_physical(physical_fire_fn, now_ms, False)
                fake.estop_pressed = _call_physical(estop_fn, now_ms, False)
                out = fake.receive_command(datagram, now_ms)
                telemetry_bytes = fake.build_telemetry(now_ms, out)
                try:
                    telemetry = protocol.parse_telemetry(telemetry_bytes)
                    telemetry_received += 1
                    last_telemetry = telemetry
                except protocol.TelemetryError:
                    telemetry_errors += 1
                    telemetry = None
                final_state = out.state
                shots = out.shots_fired
                if logger is not None:
                    logger.log_controller_step(
                        now_ms,
                        out,
                        detections,
                        frame_width=frame_width,
                        frame_height=frame_height,
                        selected=selected,
                    )
            else:
                assert udp is not None
                udp.send(datagram)
                for packet in udp.poll_telemetry():
                    try:
                        telemetry = protocol.parse_telemetry(packet)
                    except protocol.TelemetryError:
                        telemetry_errors += 1
                        continue
                    telemetry_received += 1
                    last_telemetry = telemetry
                    shots = int(telemetry.get("shots", shots))
                    final_state = str(telemetry.get("state", final_state))
                if logger is not None:
                    logger.log_detections(
                        now_ms,
                        frame_width,
                        frame_height,
                        detections,
                        selected=selected,
                    )
                    while seen_shots < shots:
                        seen_shots += 1
                        logger.log_shot(now_ms, seen_shots)

            if last_telemetry is not None:
                state = str(last_telemetry.get("state", final_state))
                if prev_controller_state is not None and state != prev_controller_state:
                    events.append(
                        f"t={now_ms}ms state {prev_controller_state}->{state}"
                    )
                    if prev_controller_state == "ARMED" and state != "ARMED":
                        play("disarmed")
                    if state == "ESTOP":
                        play("fault")
                prev_controller_state = state
    finally:
        if udp is not None:
            udp.close()
        if logger is not None:
            logger.close()
        if owns_source and hasattr(source, "close"):
            source.close()

    if last_telemetry is not None:
        shots = max(shots, int(last_telemetry.get("shots", shots)))
    return SimulationSummary(
        link=link,
        source=source_name,
        frames=frames,
        commands_sent=commands_sent,
        telemetry_received=telemetry_received,
        telemetry_errors=telemetry_errors,
        rejected_commands=fake.receiver.rejected if fake is not None else 0,
        shots=shots,
        final_state=final_state,
        final_pan_deg=round(float(tracker.pan_deg), 3),
        final_tilt_deg=round(float(tracker.tilt_deg), 3),
        tracking_states=tracking_states,
        events=events,
    )


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python3 -m ovis.sim",
        description="OVIS-1 webcam-only simulation (synthetic or webcam person "
        "source; fake in-process link or real UDP). No real hardware.",
    )
    parser.add_argument("--headless", action="store_true", help="run without GUI")
    parser.add_argument("--seconds", type=float, default=5.0,
                        help="simulation duration in seconds (headless)")
    parser.add_argument("--fps", type=float, default=DEFAULT_FPS,
                        help="simulation frame rate (default 20)")
    parser.add_argument("--source", choices=("synthetic", "webcam"),
                        default="synthetic")
    parser.add_argument("--camera-index", type=int, default=0)
    parser.add_argument("--link", choices=("fake", "udp"), default="fake")
    parser.add_argument("--udp-host", default="127.0.0.1")
    parser.add_argument("--udp-port", type=int, default=protocol.UDP_PORT)
    parser.add_argument("--telemetry-port", type=int, default=protocol.TELEMETRY_PORT)
    parser.add_argument("--bind-host", default="0.0.0.0")
    parser.add_argument("--token", default=None,
                        help="16-hex session token (required for --link udp)")
    parser.add_argument("--log-dir", default=None,
                        help="write detections/state/shots CSV files here")
    parser.add_argument("--audio", action="store_true",
                        help="play synthesized WAV cues through laptop speaker")
    parser.add_argument("--no-track", action="store_true",
                        help="keep controller stowed instead of tracking")
    parser.add_argument("--click-lock", nargs=2, type=float, metavar=("X", "Y"),
                        default=None, help="only track person box containing pixel X Y")
    parser.add_argument("--calibration", default=None,
                        help="JSON calibration file providing FOV")
    parser.add_argument("--demo-physical-fire", action="store_true",
                        help="fake link only: script simulated physical ARM/FIRE "
                             "pins (never a network fire path)")
    return parser


def main(argv: Iterable[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(list(argv) if argv is not None else None)
    if not math.isfinite(args.seconds) or args.seconds <= 0:
        print("error: --seconds must be positive", file=sys.stderr)
        return 2
    if not math.isfinite(args.fps) or args.fps <= 0:
        print("error: --fps must be positive", file=sys.stderr)
        return 2
    token: str | None = args.token
    try:
        if token is not None:
            protocol.validate_token(token)
    except protocol.ProtocolError as exc:
        print(f"error: invalid --token: {exc}", file=sys.stderr)
        return 2
    if args.link == "udp" and token is None:
        print("error: --link udp requires --token (printed on firmware serial)",
              file=sys.stderr)
        return 2
    if args.demo_physical_fire and args.link != "fake":
        print("error: --demo-physical-fire only applies to the fake link",
              file=sys.stderr)
        return 2
    if token is None:
        token = protocol.generate_token()

    frame_width, frame_height = 640, 480
    tracker: TrackingController | None = None
    if args.calibration:
        try:
            cal = load_calibration(args.calibration)
        except CalibrationError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 2
        frame_width, frame_height = cal.frame_width, cal.frame_height
        tracker = TrackingController(
            frame_width=frame_width,
            frame_height=frame_height,
            hfov_deg=cal.hfov_deg,
            vfov_deg=cal.vfov_deg,
        )

    source: Any = None
    webcam_source: WebcamDetectionSource | None = None
    try:
        if args.source == "webcam":
            try:
                webcam = WebcamSource(args.camera_index, width=frame_width,
                                      height=frame_height)
                detector = PersonDetector()
            except DetectorUnavailableError as exc:
                print(f"error: webcam source unavailable: {exc}", file=sys.stderr)
                return 2
            webcam_source = WebcamDetectionSource(webcam, detector)
            source = webcam_source
            frame_width, frame_height = webcam.width, webcam.height
        else:
            source = SyntheticPersonSource(
                frame_width=frame_width, frame_height=frame_height, seed=0
            )

        click_lock = tuple(args.click_lock) if args.click_lock else None
        arm_fn = fire_fn = None
        if args.demo_physical_fire:
            arm_fn = lambda t: t >= 400
            # Allow 450 ms wing settle + 450 ms deploy settle before FIRE.
            fire_fn = lambda t: 1400 <= t < 2200

        if args.headless:
            try:
                summary = run_simulation(
                    args.seconds,
                    fps=args.fps,
                    source=source,
                    source_name=args.source,
                    token=token,
                    link=args.link,
                    udp_host=args.udp_host,
                    udp_port=args.udp_port,
                    telemetry_port=args.telemetry_port,
                    bind_host=args.bind_host,
                    log_dir=args.log_dir,
                    audio=args.audio,
                    tracking_enabled=not args.no_track,
                    frame_width=frame_width,
                    frame_height=frame_height,
                    click_lock=click_lock,
                    tracker=tracker,
                    physical_arm_fn=arm_fn,
                    physical_fire_fn=fire_fn,
                )
            except (OSError, ValueError, protocol.ProtocolError) as exc:
                print(f"error: {exc}", file=sys.stderr)
                return 2
            print(json.dumps(summary.to_dict(), sort_keys=True))
            return 0

        # Interactive mode requires PySide6.
        from .dashboard import has_pyside6, run_sim_gui

        if not has_pyside6():
            print(
                "PySide6 is not installed; interactive dashboard unavailable. "
                "Run headless instead: python3 -m ovis.sim --headless --seconds 5",
                file=sys.stderr,
            )
            return 2
        return run_sim_gui(
            token=token,
            seconds=args.seconds,
            fps=args.fps,
            source=source,
            source_name=args.source,
            link=args.link,
            udp_host=args.udp_host,
            udp_port=args.udp_port,
            telemetry_port=args.telemetry_port,
            bind_host=args.bind_host,
            log_dir=args.log_dir,
            audio=args.audio,
            tracking_enabled=not args.no_track,
            click_lock=click_lock,
            tracker=tracker,
            frame_width=frame_width,
            frame_height=frame_height,
            physical_arm_fn=arm_fn,
            physical_fire_fn=fire_fn,
        )
    finally:
        if webcam_source is not None:
            webcam_source.close()


if __name__ == "__main__":
    raise SystemExit(main())
