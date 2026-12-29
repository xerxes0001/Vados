"""Lazy MediaPipe person detector and webcam-only simulation sources.

Importing this module never imports OpenCV, MediaPipe, numpy or PySide6.
``PersonDetector`` and ``WebcamSource`` raise ``DetectorUnavailableError``
with a clear message when their optional dependencies are absent.

``SyntheticPersonSource`` is a deterministic, image-free detections generator
used by the simulation CLI and tests.  No faces are recognised, stored or
logged; only plain bounding boxes labelled ``person`` leave the detector.
"""

from __future__ import annotations

import importlib.util
import math
from typing import Iterable

from .tracking import Detection


class DetectorUnavailableError(RuntimeError):
    """Optional camera/MediaPipe dependency is not installed or failed to open."""


def is_mediapipe_available() -> bool:
    """Return True if a MediaPipe distribution appears importable."""
    try:
        return importlib.util.find_spec("mediapipe") is not None
    except (ImportError, ValueError):
        return False


def is_opencv_available() -> bool:
    try:
        return importlib.util.find_spec("cv2") is not None
    except (ImportError, ValueError):
        return False


def filter_person_detections(detections: Iterable[Detection]) -> list[Detection]:
    """Keep only bounding boxes labelled ``person`` (case-insensitive)."""
    return [
        det
        for det in detections
        if isinstance(det, Detection) and det.label.strip().lower() == "person"
    ]


class PersonDetector:
    """MediaPipe Pose-based person-only detector (single person at a time).

    MediaPipe is imported lazily in ``__init__``.  Frames are expected as
    BGR numpy arrays; only a person bounding box is returned.
    """

    def __init__(
        self,
        *,
        min_detection_confidence: float = 0.5,
        model_complexity: int = 0,
    ):
        self.min_detection_confidence = float(min_detection_confidence)
        self.model_complexity = int(model_complexity)
        self._mp = None
        self._pose = None
        if not is_mediapipe_available():
            raise DetectorUnavailableError(
                "MediaPipe is not installed; live person detection is "
                "unavailable. Core tests/synthetic simulation use stdlib only."
            )
        try:
            import mediapipe as mp  # lazy optional dependency
        except Exception as exc:  # pragma: no cover - depends on environment
            raise DetectorUnavailableError(f"cannot import mediapipe: {exc}") from exc
        try:
            self._pose = mp.solutions.pose.Pose(
                static_image_mode=False,
                model_complexity=self.model_complexity,
                min_detection_confidence=self.min_detection_confidence,
                min_tracking_confidence=self.min_detection_confidence,
            )
        except Exception as exc:  # pragma: no cover - depends on environment
            raise DetectorUnavailableError(f"cannot initialise MediaPipe Pose: {exc}") from exc
        self._mp = mp

    def detect(self, frame_bgr, timestamp_ms: int | None = None) -> list[Detection]:
        """Detect at most one person and return a person-labelled bbox."""
        del timestamp_ms
        if self._pose is None:
            raise DetectorUnavailableError("PersonDetector is not initialised")
        try:
            import numpy as np  # lazy optional dependency
        except Exception as exc:  # pragma: no cover - depends on environment
            raise DetectorUnavailableError(f"numpy is required: {exc}") from exc
        shape = getattr(frame_bgr, "shape", None)
        if shape is None or len(shape) < 2:
            return []
        height, width = int(shape[0]), int(shape[1])
        if height <= 0 or width <= 0:
            return []
        try:
            rgb = np.ascontiguousarray(frame_bgr[:, :, ::-1])
            result = self._pose.process(rgb)
        except Exception:
            return []
        landmarks = getattr(result, "pose_landmarks", None)
        if landmarks is None:
            return []
        xs: list[float] = []
        ys: list[float] = []
        vis: list[float] = []
        for lm in landmarks.landmark:
            visibility = float(getattr(lm, "visibility", 1.0))
            if visibility < 0.3:
                continue
            xs.append(float(lm.x))
            ys.append(float(lm.y))
            vis.append(visibility)
        if not xs:
            return []
        x1 = max(0.0, min(1.0, min(xs))) * width
        x2 = max(0.0, min(1.0, max(xs))) * width
        y1 = max(0.0, min(1.0, min(ys))) * height
        y2 = max(0.0, min(1.0, max(ys))) * height
        if x2 - x1 < 1.0 or y2 - y1 < 1.0:
            return []
        confidence = max(0.0, min(1.0, sum(vis) / len(vis)))
        return [
            Detection(
                x1=x1,
                y1=y1,
                x2=x2,
                y2=y2,
                label="person",
                confidence=confidence,
                track_id=1,
            )
        ]

    def close(self) -> None:
        if self._pose is not None:
            try:
                self._pose.close()
            except Exception:
                pass
            self._pose = None

    def __enter__(self) -> "PersonDetector":
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        self.close()


class WebcamSource:
    """Lazy OpenCV webcam capture for simulation mode only."""

    def __init__(
        self,
        camera_index: int = 0,
        *,
        width: int = 640,
        height: int = 480,
        mirror: bool = True,
    ):
        self.camera_index = int(camera_index)
        self.width = int(width)
        self.height = int(height)
        self.mirror = bool(mirror)
        self._cv2 = None
        self._cap = None
        if not is_opencv_available():
            raise DetectorUnavailableError(
                "OpenCV (cv2) is not installed; webcam capture is unavailable."
            )
        try:
            import cv2  # lazy optional dependency
        except Exception as exc:  # pragma: no cover - depends on environment
            raise DetectorUnavailableError(f"cannot import cv2: {exc}") from exc
        cap = cv2.VideoCapture(self.camera_index)
        if not cap.isOpened():
            cap.release()
            raise DetectorUnavailableError(
                f"cannot open webcam index {self.camera_index}"
            )
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.width)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.height)
        self._cv2 = cv2
        self._cap = cap

    def read(self):
        if self._cap is None:
            return False, None
        ok, frame = self._cap.read()
        if ok and self.mirror:
            frame = self._cv2.flip(frame, 1)
        return ok, frame

    def close(self) -> None:
        if self._cap is not None:
            try:
                self._cap.release()
            except Exception:
                pass
            self._cap = None

    def __enter__(self) -> "WebcamSource":
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        self.close()


class SyntheticPersonSource:
    """Deterministic image-free moving person box for simulation/tests.

    One synthetic person sweeps horizontally across the frame following a
    sinusoidal path, with a small vertical bob.  ``set_present(False)`` (or an
    occlusion window) simulates the target being lost so hold/scan behaviour
    can be exercised without a camera.
    """

    def __init__(
        self,
        *,
        frame_width: int = 640,
        frame_height: int = 480,
        seed: int = 0,
        person_width_fraction: float = 0.16,
        person_height_fraction: float = 0.48,
        horizontal_amplitude_fraction: float = 0.28,
        present: bool = True,
        occlusion_windows: Iterable[tuple[float, float]] = (),
    ):
        if frame_width <= 0 or frame_height <= 0:
            raise ValueError("frame dimensions must be positive")
        if not (0.02 <= person_width_fraction <= 0.9):
            raise ValueError("person_width_fraction out of range")
        if not (0.05 <= person_height_fraction <= 0.95):
            raise ValueError("person_height_fraction out of range")
        if not (0.0 <= horizontal_amplitude_fraction <= 0.45):
            raise ValueError("horizontal_amplitude_fraction out of range")
        self.frame_width = int(frame_width)
        self.frame_height = int(frame_height)
        self.seed = int(seed)
        self.person_width_fraction = float(person_width_fraction)
        self.person_height_fraction = float(person_height_fraction)
        self.horizontal_amplitude_fraction = float(horizontal_amplitude_fraction)
        self._present = bool(present)
        self._windows = [(float(a), float(b)) for a, b in occlusion_windows]
        self._time_s = 0.0
        self._phase = (self.seed % 360) * math.pi / 180.0

    @property
    def time_s(self) -> float:
        return self._time_s

    def reset(self) -> None:
        self._time_s = 0.0

    def set_present(self, present: bool) -> None:
        self._present = bool(present)

    def _visible_at(self, t: float) -> bool:
        if not self._present:
            return False
        for start, end in self._windows:
            if start <= t < end:
                return False
        return True

    def detections_at(self, t: float) -> list[Detection]:
        if not self._visible_at(t):
            return []
        fw, fh = self.frame_width, self.frame_height
        omega = 2.0 * math.pi / 8.0  # 8 s horizontal sweep period
        norm_cx = 0.5 + self.horizontal_amplitude_fraction * math.sin(
            omega * t + self._phase
        )
        norm_cy = 0.5 + 0.07 * math.sin(1.7 * omega * t + 0.5 * self._phase)
        box_w = self.person_width_fraction * fw
        box_h = self.person_height_fraction * fh
        cx = min(max(norm_cx * fw, box_w / 2.0), fw - box_w / 2.0)
        cy = min(max(norm_cy * fh, box_h / 2.0), fh - box_h / 2.0)
        return [
            Detection(
                x1=cx - box_w / 2.0,
                y1=cy - box_h / 2.0,
                x2=cx + box_w / 2.0,
                y2=cy + box_h / 2.0,
                label="person",
                confidence=0.92,
                track_id=1,
            )
        ]

    def step(self, dt: float) -> list[Detection]:
        if dt < 0:
            raise ValueError("dt must be non-negative")
        self._time_s += float(dt)
        return self.detections_at(self._time_s)
