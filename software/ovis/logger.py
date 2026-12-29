"""CSV event logging for detections, controller state and shots.

Only numeric bounding boxes and status metadata are written.  Frames, images,
crops, face embeddings, names or any other biometric payloads are never
logged (there is no API that accepts them).
"""

from __future__ import annotations

import csv
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable, TextIO

from .controller_model import ControllerOutput
from .tracking import Detection

DETECTIONS_HEADER = (
    "timestamp_iso",
    "timestamp_ms",
    "frame_width",
    "frame_height",
    "track_id",
    "label",
    "confidence",
    "x1",
    "y1",
    "x2",
    "y2",
    "selected",
)
STATE_HEADER = (
    "timestamp_iso",
    "timestamp_ms",
    "state",
    "armed",
    "flywheel_on",
    "feed_active",
    "launch_phase",
    "launch_remaining_ms",
    "shots_fired",
    "mode",
    "pan_target",
    "tilt_target",
    "flaps_open",
    "deploy_out",
    "deploy_settled",
    "link_fresh",
    "heartbeat_fault",
    "estop_pressed",
    "estop_latched",
    "freeze_aim",
    "fire_release_required",
    "walk_state",
    "walk_kind",
    "walk_step_count",
    "walk_disc_down",
)
SHOTS_HEADER = ("timestamp_iso", "timestamp_ms", "shot_index", "source")

PHYSICAL_FIRE_SOURCE = "physical_fire_button"


def _iso_ms(timestamp_ms: float) -> str:
    return datetime.fromtimestamp(
        float(timestamp_ms) / 1000.0, tz=timezone.utc
    ).isoformat(timespec="milliseconds")


class EventLogger:
    """Append-only CSV logger creating three fixed files in *log_dir*."""

    def __init__(self, log_dir: str | Path):
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)
        self.detections_path = self.log_dir / "detections.csv"
        self.state_path = self.log_dir / "state.csv"
        self.shots_path = self.log_dir / "shots.csv"
        self._det_file, self._det_writer = self._open(self.detections_path, DETECTIONS_HEADER)
        self._state_file, self._state_writer = self._open(self.state_path, STATE_HEADER)
        self._shots_file, self._shots_writer = self._open(self.shots_path, SHOTS_HEADER)
        self._seen_shots = 0
        self._closed = False

    @staticmethod
    def _open(path: Path, header: tuple[str, ...]) -> tuple[TextIO, "csv.writer"]:
        handle = path.open("w", newline="", encoding="utf-8")
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(header)
        handle.flush()
        return handle, writer

    def _ensure_open(self) -> None:
        if self._closed:
            raise RuntimeError("EventLogger is closed")

    def log_detections(
        self,
        timestamp_ms: float,
        frame_width: int,
        frame_height: int,
        detections: Iterable[Detection],
        selected: Detection | None = None,
    ) -> int:
        """Log detection boxes (no pixels/frames).  Returns rows written."""
        self._ensure_open()
        iso = _iso_ms(timestamp_ms)
        count = 0
        for det in detections:
            is_selected = int(
                selected is det or (selected is not None and det == selected)
            )
            self._det_writer.writerow(
                (
                    iso,
                    timestamp_ms,
                    int(frame_width),
                    int(frame_height),
                    "" if det.track_id is None else int(det.track_id),
                    det.label,
                    f"{float(det.confidence):.4f}",
                    f"{float(det.x1):.2f}",
                    f"{float(det.y1):.2f}",
                    f"{float(det.x2):.2f}",
                    f"{float(det.y2):.2f}",
                    is_selected,
                )
            )
            count += 1
        self._det_file.flush()
        return count

    def log_state(self, timestamp_ms: float, output: ControllerOutput) -> None:
        self._ensure_open()
        self._state_writer.writerow(
            (
                _iso_ms(timestamp_ms),
                timestamp_ms,
                output.state,
                int(output.armed),
                int(output.flywheel_on),
                int(output.feed_active),
                output.launch_phase,
                output.launch_remaining_ms,
                output.shots_fired,
                output.mode,
                "" if output.pan_target is None else f"{output.pan_target:.3f}",
                "" if output.tilt_target is None else f"{output.tilt_target:.3f}",
                int(output.flaps_open),
                int(output.deploy_out),
                int(output.deploy_settled),
                int(output.link_fresh),
                int(output.heartbeat_fault),
                int(output.estop_pressed),
                int(output.estop_latched),
                int(output.freeze_aim),
                int(output.fire_release_required),
                output.walk_state,
                output.walk_kind,
                int(output.walk_step_count),
                int(output.walk_disc_down),
            )
        )
        self._state_file.flush()

    def log_shot(
        self,
        timestamp_ms: float,
        shot_index: int,
        source: str = PHYSICAL_FIRE_SOURCE,
    ) -> None:
        """Log one shot event.  Only the physical FIRE button is valid."""
        self._ensure_open()
        if source != PHYSICAL_FIRE_SOURCE:
            raise ValueError(
                f"shots may only originate from {PHYSICAL_FIRE_SOURCE!r}"
            )
        if isinstance(shot_index, bool) or not isinstance(shot_index, int) or shot_index < 1:
            raise ValueError("shot_index must be a positive integer")
        self._shots_writer.writerow(
            (_iso_ms(timestamp_ms), timestamp_ms, shot_index, source)
        )
        self._shots_file.flush()

    def log_controller_step(
        self,
        timestamp_ms: float,
        output: ControllerOutput,
        detections: Iterable[Detection] | None = None,
        *,
        frame_width: int | None = None,
        frame_height: int | None = None,
        selected: Detection | None = None,
    ) -> None:
        """Log state, optional detections and any newly incremented shots."""
        self.log_state(timestamp_ms, output)
        if detections is not None and frame_width is not None and frame_height is not None:
            self.log_detections(
                timestamp_ms, frame_width, frame_height, detections, selected
            )
        if output.shots_fired < self._seen_shots:
            self._seen_shots = output.shots_fired
        while self._seen_shots < output.shots_fired:
            self._seen_shots += 1
            self.log_shot(timestamp_ms, self._seen_shots)

    def close(self) -> None:
        if not self._closed:
            for handle in (self._det_file, self._state_file, self._shots_file):
                handle.flush()
                handle.close()
            self._closed = True

    def __enter__(self) -> "EventLogger":
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        self.close()
