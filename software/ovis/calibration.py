"""Camera FOV and camera-to-blaster offset calibration.

Stored as a small JSON file::

    {"schema":"ovis1-calibration","version":1,
     "frame_width":640,"frame_height":480,
     "hfov_deg":62.0,"vfov_deg":48.0,
     "camera_to_blaster_pan_deg":0.0,
     "camera_to_blaster_tilt_deg":0.0,"notes":""}

Angle conventions (matching tracking.py): pan positive = right, tilt positive
= up, image y grows downward.

* Pixel -> relative camera angle uses a linear FOV mapping centred on the
  frame centre: pan = (px - W/2) * hfov / W, tilt = -(py - H/2) * vfov / H.
* ``camera_to_blaster_*`` is a *correction added* to a camera-derived angle
  to obtain the blaster aim: blaster = camera + relative + offset, clamped to
  pan +/-80 deg and tilt -10..+20 deg.
"""

from __future__ import annotations

import json
import math
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Any, Mapping

SCHEMA = "ovis1-calibration"
VERSION = 1
REQUIRED_FIELDS = (
    "hfov_deg",
    "vfov_deg",
    "camera_to_blaster_pan_deg",
    "camera_to_blaster_tilt_deg",
    "frame_width",
    "frame_height",
)
OPTIONAL_FIELDS = ("notes",)
ALL_FIELDS = frozenset(REQUIRED_FIELDS + OPTIONAL_FIELDS)

PAN_LIMITS = (-80.0, 80.0)
TILT_LIMITS = (-10.0, 20.0)
MAX_PAN_OFFSET_DEG = 45.0
MAX_TILT_OFFSET_DEG = 30.0
MAX_FRAME_DIM = 10000


class CalibrationError(ValueError):
    """Raised for invalid calibration values or files."""


def _finite_number(value: Any, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise CalibrationError(f"{name} must be a number")
    val = float(value)
    if not math.isfinite(val):
        raise CalibrationError(f"{name} must be finite")
    return val


def _clamp(value: float, lo: float, hi: float) -> float:
    return lo if value < lo else hi if value > hi else value


@dataclass(frozen=True)
class Calibration:
    hfov_deg: float = 62.0
    vfov_deg: float = 48.0
    camera_to_blaster_pan_deg: float = 0.0
    camera_to_blaster_tilt_deg: float = 0.0
    frame_width: int = 640
    frame_height: int = 480
    notes: str = ""

    def __post_init__(self) -> None:
        hfov = _finite_number(self.hfov_deg, "hfov_deg")
        vfov = _finite_number(self.vfov_deg, "vfov_deg")
        if not (0.0 < hfov < 180.0):
            raise CalibrationError("hfov_deg must be within (0, 180)")
        if not (0.0 < vfov < 180.0):
            raise CalibrationError("vfov_deg must be within (0, 180)")
        pan_off = _finite_number(
            self.camera_to_blaster_pan_deg, "camera_to_blaster_pan_deg"
        )
        tilt_off = _finite_number(
            self.camera_to_blaster_tilt_deg, "camera_to_blaster_tilt_deg"
        )
        if abs(pan_off) > MAX_PAN_OFFSET_DEG:
            raise CalibrationError(
                f"camera_to_blaster_pan_deg must be within +/-{MAX_PAN_OFFSET_DEG}"
            )
        if abs(tilt_off) > MAX_TILT_OFFSET_DEG:
            raise CalibrationError(
                f"camera_to_blaster_tilt_deg must be within +/-{MAX_TILT_OFFSET_DEG}"
            )
        for name in ("frame_width", "frame_height"):
            value = getattr(self, name)
            if isinstance(value, bool) or not isinstance(value, int):
                raise CalibrationError(f"{name} must be an integer")
            if not (1 <= value <= MAX_FRAME_DIM):
                raise CalibrationError(f"{name} must be within [1, {MAX_FRAME_DIM}]")
        if not isinstance(self.notes, str):
            raise CalibrationError("notes must be a string")
        if len(self.notes) > 1000:
            raise CalibrationError("notes is too long (max 1000 chars)")
        object.__setattr__(self, "hfov_deg", hfov)
        object.__setattr__(self, "vfov_deg", vfov)
        object.__setattr__(self, "camera_to_blaster_pan_deg", pan_off)
        object.__setattr__(self, "camera_to_blaster_tilt_deg", tilt_off)

    # -- serialisation -----------------------------------------------------

    def to_dict(self) -> dict:
        return {
            "schema": SCHEMA,
            "version": VERSION,
            "frame_width": self.frame_width,
            "frame_height": self.frame_height,
            "hfov_deg": self.hfov_deg,
            "vfov_deg": self.vfov_deg,
            "camera_to_blaster_pan_deg": self.camera_to_blaster_pan_deg,
            "camera_to_blaster_tilt_deg": self.camera_to_blaster_tilt_deg,
            "notes": self.notes,
        }

    @classmethod
    def from_dict(cls, data: Any) -> "Calibration":
        if not isinstance(data, Mapping):
            raise CalibrationError("calibration JSON must be an object")
        if data.get("schema") != SCHEMA:
            raise CalibrationError(f"schema must be {SCHEMA!r}")
        if data.get("version") != VERSION:
            raise CalibrationError(f"version must be {VERSION}")
        allowed = ALL_FIELDS | {"schema", "version"}
        unknown = set(data) - allowed
        if unknown:
            raise CalibrationError(f"unknown calibration fields: {sorted(unknown)}")
        missing = [name for name in REQUIRED_FIELDS if name not in data]
        if missing:
            raise CalibrationError(f"missing calibration fields: {missing}")
        return cls(
            hfov_deg=data["hfov_deg"],
            vfov_deg=data["vfov_deg"],
            camera_to_blaster_pan_deg=data["camera_to_blaster_pan_deg"],
            camera_to_blaster_tilt_deg=data["camera_to_blaster_tilt_deg"],
            frame_width=data["frame_width"],
            frame_height=data["frame_height"],
            notes=data.get("notes", ""),
        )

    def with_updates(self, **changes: Any) -> "Calibration":
        """Return a validated copy with selected fields replaced."""
        return replace(self, **changes)

    # -- pixel <-> angle mapping ------------------------------------------

    def pixel_to_relative_angles(self, px: float, py: float) -> tuple[float, float]:
        """Map pixel (px, py) to (pan, tilt) degrees relative to camera axis."""
        px = _finite_number(px, "px")
        py = _finite_number(py, "py")
        pan = (px - self.frame_width / 2.0) * self.hfov_deg / self.frame_width
        tilt = -(py - self.frame_height / 2.0) * self.vfov_deg / self.frame_height
        half_h = self.hfov_deg / 2.0
        half_v = self.vfov_deg / 2.0
        return _clamp(pan, -half_h, half_h), _clamp(tilt, -half_v, half_v)

    def relative_angles_to_pixel(self, pan_deg: float, tilt_deg: float) -> tuple[float, float]:
        """Inverse of :meth:`pixel_to_relative_angles`."""
        pan_deg = _finite_number(pan_deg, "pan_deg")
        tilt_deg = _finite_number(tilt_deg, "tilt_deg")
        px = self.frame_width / 2.0 + pan_deg * self.frame_width / self.hfov_deg
        py = self.frame_height / 2.0 - tilt_deg * self.frame_height / self.vfov_deg
        return px, py

    def camera_to_blaster(
        self, camera_pan_deg: float, camera_tilt_deg: float
    ) -> tuple[float, float]:
        """Apply camera-to-blaster correction and clamp to gimbal limits."""
        cam_pan = _finite_number(camera_pan_deg, "camera_pan_deg")
        cam_tilt = _finite_number(camera_tilt_deg, "camera_tilt_deg")
        blaster_pan = cam_pan + self.camera_to_blaster_pan_deg
        blaster_tilt = cam_tilt + self.camera_to_blaster_tilt_deg
        return (
            _clamp(blaster_pan, PAN_LIMITS[0], PAN_LIMITS[1]),
            _clamp(blaster_tilt, TILT_LIMITS[0], TILT_LIMITS[1]),
        )

    def pixel_to_blaster_angles(
        self,
        px: float,
        py: float,
        camera_pan_deg: float = 0.0,
        camera_tilt_deg: float = 0.0,
    ) -> tuple[float, float]:
        """Map a pixel in the current camera frame to blaster pan/tilt."""
        rel_pan, rel_tilt = self.pixel_to_relative_angles(px, py)
        camera_pan = _finite_number(camera_pan_deg, "camera_pan_deg")
        camera_tilt = _finite_number(camera_tilt_deg, "camera_tilt_deg")
        # Camera aim plus target offset is the desired camera-frame target;
        # then apply the blaster correction.
        return self.camera_to_blaster(
            camera_pan + rel_pan, camera_tilt + rel_tilt
        )


def validate_calibration_dict(data: Any) -> Calibration:
    """Validate a raw calibration dict and return a ``Calibration``."""
    return Calibration.from_dict(data)


def save_calibration(cal: Calibration, path: str | Path) -> Path:
    """Write calibration JSON (UTF-8, trailing newline); returns the path."""
    if not isinstance(cal, Calibration):
        raise CalibrationError("cal must be a Calibration instance")
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(cal.to_dict(), indent=2, sort_keys=True) + "\n"
    target.write_text(text, encoding="utf-8")
    return target


def load_calibration(path: str | Path) -> Calibration:
    """Load and validate calibration JSON from *path*."""
    source = Path(path)
    try:
        text = source.read_text(encoding="utf-8")
    except OSError as exc:
        raise CalibrationError(f"cannot read calibration file: {exc}") from exc
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        raise CalibrationError(f"invalid calibration JSON: {exc}") from exc
    return Calibration.from_dict(data)
