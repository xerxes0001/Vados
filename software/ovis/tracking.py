"""PD tracking, target selection, target-loss hold and slow scan.

All logic is deterministic, standard-library only and operates on abstract
detections (bounding boxes), never on images.  Sign conventions:

* pan positive = right (clockwise viewed from above), limits +/-80 deg
* tilt positive = up, limits -10..+20 deg
* image x grows right, image y grows down, so target below centre tilts down
* deadband = 3 % of frame width on each pixel axis (zero output inside it)
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Iterable, Sequence

DEADBAND_FRACTION = 0.03
PAN_LIMITS = (-80.0, 80.0)
TILT_LIMITS = (-10.0, 20.0)
PAN_RATE_LIMIT_DPS = 60.0
TILT_RATE_LIMIT_DPS = 45.0
PAN_ACCEL_LIMIT_DPS2 = 180.0
TILT_ACCEL_LIMIT_DPS2 = 135.0
TARGET_LOST_HOLD_S = 2.0
SCAN_RATE_DPS = 12.0
SCAN_SPAN_DEG = 35.0


@dataclass(frozen=True)
class Detection:
    """Person bounding box in pixel coordinates (x1,y1 top-left)."""

    x1: float
    y1: float
    x2: float
    y2: float
    label: str = "person"
    confidence: float = 1.0
    track_id: int | None = None

    def __post_init__(self) -> None:
        for name in ("x1", "y1", "x2", "y2", "confidence"):
            value = getattr(self, name)
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise ValueError(f"{name} must be numeric")
            if not math.isfinite(float(value)):
                raise ValueError(f"{name} must be finite")
        if self.x2 <= self.x1 or self.y2 <= self.y1:
            raise ValueError("bbox must have positive width and height (x2>x1, y2>y1)")
        if not (0.0 <= float(self.confidence) <= 1.0):
            raise ValueError("confidence must be within [0, 1]")

    @property
    def width(self) -> float:
        return float(self.x2 - self.x1)

    @property
    def height(self) -> float:
        return float(self.y2 - self.y1)

    @property
    def area(self) -> float:
        return self.width * self.height

    @property
    def cx(self) -> float:
        return (float(self.x1) + float(self.x2)) / 2.0

    @property
    def cy(self) -> float:
        return (float(self.y1) + float(self.y2)) / 2.0

    def contains(self, x: float, y: float) -> bool:
        return self.x1 <= x <= self.x2 and self.y1 <= y <= self.y2


def _is_person(det: Detection) -> bool:
    return isinstance(det, Detection) and det.label.strip().lower() == "person"


def select_target(
    detections: Iterable[Detection],
    clicked: tuple[float, float] | None = None,
) -> Detection | None:
    """Pick a person detection.

    * ``clicked=(x, y)``: pick the smallest person box containing the click;
      if the click hits nobody, return ``None`` (explicit un-lock).
    * otherwise pick the largest-area person box (ties: higher confidence,
      then earlier in the list).
    """
    persons = [d for d in detections if _is_person(d)]
    if not persons:
        return None
    if clicked is not None:
        if len(clicked) != 2:
            raise ValueError("clicked must be (x, y)")
        cx, cy = float(clicked[0]), float(clicked[1])
        hits = [d for d in persons if d.contains(cx, cy)]
        if not hits:
            return None
        return min(hits, key=lambda d: (d.area, -d.confidence))
    best = persons[0]
    for det in persons[1:]:
        if det.area > best.area or (
            det.area == best.area and det.confidence > best.confidence
        ):
            best = det
    return best


@dataclass(frozen=True)
class TrackOutput:
    state: str  # "TRACK", "HOLD" or "SCAN"
    pan_deg: float
    tilt_deg: float
    pan_vel_dps: float
    tilt_vel_dps: float
    target: Detection | None
    target_lost_s: float
    error_px: tuple[float, float] | None
    error_deg: tuple[float, float] | None
    deadband: bool


def _clamp(value: float, lo: float, hi: float) -> float:
    return lo if value < lo else hi if value > hi else value


class TrackingController:
    """Image-centred PD gimbal tracker with rate/acceleration limits."""

    def __init__(
        self,
        *,
        frame_width: int = 640,
        frame_height: int = 480,
        hfov_deg: float = 62.0,
        vfov_deg: float = 48.0,
        pan_min: float = PAN_LIMITS[0],
        pan_max: float = PAN_LIMITS[1],
        tilt_min: float = TILT_LIMITS[0],
        tilt_max: float = TILT_LIMITS[1],
        pan_rate_limit: float = PAN_RATE_LIMIT_DPS,
        tilt_rate_limit: float = TILT_RATE_LIMIT_DPS,
        pan_accel_limit: float = PAN_ACCEL_LIMIT_DPS2,
        tilt_accel_limit: float = TILT_ACCEL_LIMIT_DPS2,
        kp: float = 2.0,
        kd: float = 0.15,
        deadband_fraction: float = DEADBAND_FRACTION,
        target_lost_hold_s: float = TARGET_LOST_HOLD_S,
        scan_rate_dps: float = SCAN_RATE_DPS,
        scan_span_deg: float = SCAN_SPAN_DEG,
        initial_pan: float = 0.0,
        initial_tilt: float = 0.0,
    ):
        if frame_width <= 0 or frame_height <= 0:
            raise ValueError("frame dimensions must be positive")
        if not (0.0 < hfov_deg < 180.0 and 0.0 < vfov_deg < 180.0):
            raise ValueError("FOV must be within (0, 180) degrees")
        if pan_min >= pan_max or tilt_min >= tilt_max:
            raise ValueError("angle limits are empty")
        for name, value in (
            ("pan_rate_limit", pan_rate_limit),
            ("tilt_rate_limit", tilt_rate_limit),
            ("pan_accel_limit", pan_accel_limit),
            ("tilt_accel_limit", tilt_accel_limit),
        ):
            if value <= 0:
                raise ValueError(f"{name} must be positive")
        if kp < 0 or kd < 0:
            raise ValueError("gains must be non-negative")
        if not (0.0 <= deadband_fraction < 0.5):
            raise ValueError("deadband_fraction out of range")
        if target_lost_hold_s < 0 or scan_rate_dps < 0 or scan_span_deg < 0:
            raise ValueError("hold/scan parameters must be non-negative")

        self.frame_width = int(frame_width)
        self.frame_height = int(frame_height)
        self.hfov_deg = float(hfov_deg)
        self.vfov_deg = float(vfov_deg)
        self.pan_min = float(pan_min)
        self.pan_max = float(pan_max)
        self.tilt_min = float(tilt_min)
        self.tilt_max = float(tilt_max)
        self.pan_rate_limit = float(pan_rate_limit)
        self.tilt_rate_limit = float(tilt_rate_limit)
        self.pan_accel_limit = float(pan_accel_limit)
        self.tilt_accel_limit = float(tilt_accel_limit)
        self.kp = float(kp)
        self.kd = float(kd)
        self.deadband_fraction = float(deadband_fraction)
        self.target_lost_hold_s = float(target_lost_hold_s)
        self.scan_rate_dps = float(scan_rate_dps)
        self.scan_span_deg = float(scan_span_deg)

        self.pan_deg = _clamp(float(initial_pan), self.pan_min, self.pan_max)
        self.tilt_deg = _clamp(float(initial_tilt), self.tilt_min, self.tilt_max)
        self.pan_vel_dps = 0.0
        self.tilt_vel_dps = 0.0
        self._lost_s = 0.0
        self._prev_error_deg: tuple[float, float] | None = None
        self._prev_state = "HOLD"
        self._scan_dir = 1
        self._last_target: Detection | None = None

    # -- helpers -----------------------------------------------------------

    def deadband_px(self, frame_width: int | None = None) -> float:
        width = self.frame_width if frame_width is None else frame_width
        return self.deadband_fraction * width

    def reset(self, pan_deg: float = 0.0, tilt_deg: float = 0.0) -> None:
        self.pan_deg = _clamp(float(pan_deg), self.pan_min, self.pan_max)
        self.tilt_deg = _clamp(float(tilt_deg), self.tilt_min, self.tilt_max)
        self.pan_vel_dps = 0.0
        self.tilt_vel_dps = 0.0
        self._lost_s = 0.0
        self._prev_error_deg = None
        self._prev_state = "HOLD"
        self._scan_dir = 1
        self._last_target = None

    # -- control step ------------------------------------------------------

    def update(
        self,
        dt: float,
        detections: Sequence[Detection] = (),
        *,
        clicked: tuple[float, float] | None = None,
        frame_width: int | None = None,
        frame_height: int | None = None,
    ) -> TrackOutput:
        """Advance tracking by *dt* seconds for one frame's detections."""
        if isinstance(dt, bool) or not isinstance(dt, (int, float)):
            raise TypeError("dt must be a number")
        dt = float(dt)
        if not math.isfinite(dt) or dt <= 0:
            raise ValueError("dt must be positive and finite")
        fw = self.frame_width if frame_width is None else int(frame_width)
        fh = self.frame_height if frame_height is None else int(frame_height)
        if fw <= 0 or fh <= 0:
            raise ValueError("frame dimensions must be positive")

        target = select_target(detections, clicked)
        if target is not None:
            return self._track_step(dt, target, fw, fh)
        return self._lost_step(dt, fw, fh)

    def _track_step(
        self, dt: float, target: Detection, fw: int, fh: int
    ) -> TrackOutput:
        self._lost_s = 0.0
        self._last_target = target
        deadband = self.deadband_px(fw)
        dx = target.cx - fw / 2.0
        dy = target.cy - fh / 2.0
        err_x_px = 0.0 if abs(dx) <= deadband else dx
        err_y_px = 0.0 if abs(dy) <= deadband else dy
        in_deadband = err_x_px == 0.0 and err_y_px == 0.0

        # Pixel error -> degrees.  Linear FOV mapping matches calibration.py.
        err_x_deg = err_x_px * self.hfov_deg / fw
        err_y_deg = -err_y_px * self.vfov_deg / fh

        if in_deadband:
            d_x = 0.0
            d_y = 0.0
        elif self._prev_error_deg is not None:
            d_x = (err_x_deg - self._prev_error_deg[0]) / dt
            d_y = (err_y_deg - self._prev_error_deg[1]) / dt
            # Bound derivative contribution so a detection jump cannot spike.
            d_x = _clamp(d_x, -self.pan_rate_limit, self.pan_rate_limit)
            d_y = _clamp(d_y, -self.tilt_rate_limit, self.tilt_rate_limit)
        else:
            d_x = 0.0
            d_y = 0.0

        desired_pan_vel = _clamp(
            self.kp * err_x_deg + self.kd * d_x,
            -self.pan_rate_limit,
            self.pan_rate_limit,
        )
        desired_tilt_vel = _clamp(
            self.kp * err_y_deg + self.kd * d_y,
            -self.tilt_rate_limit,
            self.tilt_rate_limit,
        )

        self.pan_deg, self.pan_vel_dps = self._slew_axis(
            self.pan_deg,
            self.pan_vel_dps,
            desired_pan_vel,
            dt,
            self.pan_rate_limit,
            self.pan_accel_limit,
            self.pan_min,
            self.pan_max,
        )
        self.tilt_deg, self.tilt_vel_dps = self._slew_axis(
            self.tilt_deg,
            self.tilt_vel_dps,
            desired_tilt_vel,
            dt,
            self.tilt_rate_limit,
            self.tilt_accel_limit,
            self.tilt_min,
            self.tilt_max,
        )

        self._prev_error_deg = (err_x_deg, err_y_deg)
        self._prev_state = "TRACK"
        return TrackOutput(
            state="TRACK",
            pan_deg=self.pan_deg,
            tilt_deg=self.tilt_deg,
            pan_vel_dps=self.pan_vel_dps,
            tilt_vel_dps=self.tilt_vel_dps,
            target=target,
            target_lost_s=0.0,
            error_px=(err_x_px, err_y_px),
            error_deg=(err_x_deg, err_y_deg),
            deadband=in_deadband,
        )

    def _lost_step(self, dt: float, fw: int, fh: int) -> TrackOutput:
        del fw, fh
        self._prev_error_deg = None
        self._last_target = None
        self._lost_s += dt
        if self._lost_s <= self.target_lost_hold_s:
            # Hold last aim exactly for up to 2 s.
            self.pan_vel_dps = 0.0
            self.tilt_vel_dps = 0.0
            self._prev_state = "HOLD"
            return TrackOutput(
                state="HOLD",
                pan_deg=self.pan_deg,
                tilt_deg=self.tilt_deg,
                pan_vel_dps=0.0,
                tilt_vel_dps=0.0,
                target=None,
                target_lost_s=self._lost_s,
                error_px=None,
                error_deg=None,
                deadband=False,
            )

        # Slow scan after hold expiry: sweep pan within +/-scan_span_deg and
        # return tilt to 0.  Never exceeds pan/tilt rate limits or hard limits.
        scan_lo = max(self.pan_min, -self.scan_span_deg)
        scan_hi = min(self.pan_max, self.scan_span_deg)
        if self.pan_deg >= scan_hi:
            self._scan_dir = -1
        elif self.pan_deg <= scan_lo:
            self._scan_dir = 1
        old_pan = self.pan_deg
        old_tilt = self.tilt_deg
        scan_rate = min(self.scan_rate_dps, self.pan_rate_limit)
        steps = max(1, int(math.ceil(dt / 0.02)))
        h = dt / steps
        for _ in range(steps):
            step_len = scan_rate * h
            if self.pan_deg > scan_hi:
                self.pan_deg = max(scan_hi, self.pan_deg - step_len)
            elif self.pan_deg < scan_lo:
                self.pan_deg = min(scan_lo, self.pan_deg + step_len)
            elif self._scan_dir > 0:
                nxt = self.pan_deg + step_len
                if nxt >= scan_hi:
                    self.pan_deg = scan_hi
                    self._scan_dir = -1
                else:
                    self.pan_deg = nxt
            else:
                nxt = self.pan_deg - step_len
                if nxt <= scan_lo:
                    self.pan_deg = scan_lo
                    self._scan_dir = 1
                else:
                    self.pan_deg = nxt
            # Tilt slowly returns to 0 deg within rate limits.
            tilt_step = min(scan_rate, self.tilt_rate_limit) * h
            if self.tilt_deg > 0:
                self.tilt_deg = max(0.0, self.tilt_deg - tilt_step)
            elif self.tilt_deg < 0:
                self.tilt_deg = min(0.0, self.tilt_deg + tilt_step)
        self.pan_deg = _clamp(self.pan_deg, self.pan_min, self.pan_max)
        self.tilt_deg = _clamp(self.tilt_deg, self.tilt_min, self.tilt_max)
        self.pan_vel_dps = (self.pan_deg - old_pan) / dt
        self.tilt_vel_dps = (self.tilt_deg - old_tilt) / dt
        self._prev_state = "SCAN"
        return TrackOutput(
            state="SCAN",
            pan_deg=self.pan_deg,
            tilt_deg=self.tilt_deg,
            pan_vel_dps=self.pan_vel_dps,
            tilt_vel_dps=self.tilt_vel_dps,
            target=None,
            target_lost_s=self._lost_s,
            error_px=None,
            error_deg=None,
            deadband=False,
        )

    @staticmethod
    def _slew_axis(
        pos: float,
        vel: float,
        desired_vel: float,
        dt: float,
        rate_limit: float,
        accel_limit: float,
        lo: float,
        hi: float,
    ) -> tuple[float, float]:
        """Integrate a rate+acceleration-limited velocity over dt."""
        desired = _clamp(desired_vel, -rate_limit, rate_limit)
        vel = _clamp(vel, -rate_limit, rate_limit)
        steps = max(1, int(math.ceil(dt / 0.01)))
        h = dt / steps
        max_dv = accel_limit * h
        for _ in range(steps):
            dv = desired - vel
            if dv > max_dv:
                dv = max_dv
            elif dv < -max_dv:
                dv = -max_dv
            vel += dv
            pos += vel * h
            if pos <= lo:
                pos = lo
                if vel < 0:
                    vel = 0.0
            elif pos >= hi:
                pos = hi
                if vel > 0:
                    vel = 0.0
        return _clamp(pos, lo, hi), _clamp(vel, -rate_limit, rate_limit)
