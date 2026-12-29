"""OVIS-1 UDP wire protocol: CRC32 framing, commands, telemetry.

Wire format (ASCII prefix + exact JSON bytes)::

    OVIS1|<crc32hex>|<compact-json>\n

* ``crc32hex`` is the IEEE CRC32 (``zlib.crc32``) of the exact JSON bytes,
  formatted as 8 lowercase hex digits.
* Commands are sent to UDP 4210.  Telemetry is CRC-framed JSON sent back to
  the sender port 4211 at ~20 Hz.
* Command JSON fields are ``v, seq, token, mode, pan, tilt, flaps, hb`` plus
  an optional Phase-2 ``walk`` request (``none``, ``forward``, ``back``,
  ``turn_left``, ``turn_right``, ``halt``; default ``none``).  Walking is a
  manual-only mobility request, never a trigger command.
  Arm/fire/trigger/shoot keys are *never* produced by ``build_command`` and
  any inbound command containing one (at any nesting depth) is rejected.

This module is standard-library only.
"""

from __future__ import annotations

import hmac
import json
import math
import re
import secrets
import zlib
from typing import Any, Mapping

MAGIC = "OVIS1"
PROTOCOL_VERSION = 1
UDP_PORT = 4210
TELEMETRY_PORT = 4211
MAX_FRAME_BYTES = 1024

ALLOWED_MODES = ("stow", "manual", "track")
FLAP_STATES = ("closed", "open")
WALK_STATES = ("none", "forward", "back", "turn_left", "turn_right", "halt")
CORE_COMMAND_FIELDS = frozenset(
    {"v", "seq", "token", "mode", "pan", "tilt", "flaps", "hb"}
)
OPTIONAL_COMMAND_FIELDS = frozenset({"walk"})
COMMAND_FIELDS = CORE_COMMAND_FIELDS | OPTIONAL_COMMAND_FIELDS
FORBIDDEN_KEYS = frozenset({"arm", "fire", "trigger", "shoot"})

PAN_MIN, PAN_MAX = -80.0, 80.0
TILT_MIN, TILT_MAX = -10.0, 20.0
UINT32_MAX = 0xFFFFFFFF
SEQ_HALF = 0x80000000

_TOKEN_RE = re.compile(r"^[0-9a-f]{16}$")
_CRC_RE = re.compile(rb"^[0-9a-f]{8}$")


class ProtocolError(ValueError):
    """Base class for all protocol/validation failures."""


class FrameFormatError(ProtocolError):
    """Datagram is not a well-formed ``OVIS1|<crc>|<json>\\n`` frame."""


class ChecksumError(ProtocolError):
    """Frame CRC32 does not match the JSON payload."""


class ForbiddenKeyError(ProtocolError):
    """A command contained a forbidden arm/fire/trigger/shoot key."""


class TokenMismatchError(ProtocolError):
    """Command session token does not match the boot session token."""


class SequenceError(ProtocolError):
    """Command sequence number was duplicate, stale or out of range."""


class FieldValidationError(ProtocolError):
    """Command field is missing, extra, has the wrong type or is out of range."""


class TelemetryError(ProtocolError):
    """Telemetry frame was malformed or not a JSON object."""


# ---------------------------------------------------------------------------
# CRC32 framing
# ---------------------------------------------------------------------------


def crc32_hex(payload: bytes) -> str:
    """IEEE CRC32 of *payload*, as 8 lowercase hex characters."""
    return f"{zlib.crc32(payload) & 0xFFFFFFFF:08x}"


def _as_bytes(payload: bytes | bytearray | memoryview) -> bytes:
    if not isinstance(payload, (bytes, bytearray, memoryview)):
        raise FrameFormatError("payload must be bytes")
    return bytes(payload)


def encode_frame(payload: bytes | bytearray | memoryview) -> bytes:
    """Wrap exact payload bytes in the OVIS-1 CRC32 frame."""
    data = _as_bytes(payload)
    if not data:
        raise FrameFormatError("payload must not be empty")
    if b"\n" in data or b"|" in data:
        raise FrameFormatError("payload must not contain '|' or newline bytes")
    frame = b"%s|%s|%s\n" % (
        MAGIC.encode("ascii"),
        crc32_hex(data).encode("ascii"),
        data,
    )
    if len(frame) > MAX_FRAME_BYTES:
        raise FrameFormatError("frame exceeds maximum datagram size")
    return frame


def decode_frame(datagram: bytes | bytearray | memoryview) -> bytes:
    """Validate an OVIS-1 frame and return its exact payload bytes."""
    if not isinstance(datagram, (bytes, bytearray, memoryview)):
        raise FrameFormatError("datagram must be bytes")
    raw = bytes(datagram)
    if len(raw) > MAX_FRAME_BYTES:
        raise FrameFormatError("datagram exceeds maximum size")
    if not raw.endswith(b"\n"):
        raise FrameFormatError("frame must end with newline")
    body = raw[:-1]
    if b"\n" in body or b"\r" in body:
        raise FrameFormatError("frame contains embedded newline")
    parts = body.split(b"|")
    if len(parts) != 3:
        raise FrameFormatError("frame must have exactly 3 pipe-separated fields")
    magic, crc_hex, payload = parts
    if magic != MAGIC.encode("ascii"):
        raise FrameFormatError("bad magic")
    if not _CRC_RE.match(crc_hex):
        raise FrameFormatError("CRC field must be 8 lowercase hex characters")
    if not payload:
        raise FrameFormatError("empty JSON payload")
    expected = crc32_hex(payload).encode("ascii")
    if not hmac.compare_digest(crc_hex, expected):
        raise ChecksumError("CRC32 mismatch")
    return payload


# ---------------------------------------------------------------------------
# JSON helpers
# ---------------------------------------------------------------------------


def _reject_constant(value: str) -> Any:
    raise FrameFormatError(f"non-finite JSON constant not allowed: {value}")


def compact_json(obj: Any) -> bytes:
    """Canonical compact JSON bytes used for CRC32 calculation."""
    try:
        text = json.dumps(
            obj,
            separators=(",", ":"),
            sort_keys=True,
            ensure_ascii=True,
            allow_nan=False,
        )
    except (TypeError, ValueError) as exc:
        raise FrameFormatError(f"object is not JSON serialisable: {exc}") from exc
    return text.encode("utf-8")


def _loads(payload: bytes) -> Any:
    try:
        text = payload.decode("utf-8")
        return json.loads(text, parse_constant=_reject_constant)
    except ProtocolError:
        raise
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise FrameFormatError(f"invalid JSON payload: {exc}") from exc


def reject_forbidden_keys(obj: Any, path: str = "command") -> None:
    """Recursively reject dicts containing arm/fire/trigger/shoot keys.

    Key matching is case-insensitive after stripping surrounding whitespace.
    Lists are traversed so nested payloads cannot smuggle a forbidden key.
    """
    if isinstance(obj, Mapping):
        for key, value in obj.items():
            if not isinstance(key, str):
                raise FieldValidationError(f"{path}: non-string key")
            norm = key.strip().lower()
            if norm in FORBIDDEN_KEYS:
                raise ForbiddenKeyError(
                    f"forbidden key {key!r} at {path} (command JSON must never "
                    "carry arm/fire/trigger/shoot)"
                )
            reject_forbidden_keys(value, f"{path}.{key}")
    elif isinstance(obj, (list, tuple)):
        for index, item in enumerate(obj):
            reject_forbidden_keys(item, f"{path}[{index}]")


# ---------------------------------------------------------------------------
# Commands
# ---------------------------------------------------------------------------


def generate_token() -> str:
    """Generate a fresh 16-lowercase-hex-character session token."""
    return secrets.token_hex(8)


def validate_token(token: Any) -> str:
    if not isinstance(token, str) or not _TOKEN_RE.match(token):
        raise FieldValidationError("token must be 16 lowercase hex characters")
    return token


def _require_int(value: Any, name: str, lo: int, hi: int) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise FieldValidationError(f"{name} must be an integer")
    if not (lo <= value <= hi):
        raise FieldValidationError(f"{name} out of range [{lo}, {hi}]")
    return value


def _require_float(value: Any, name: str, lo: float, hi: float) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise FieldValidationError(f"{name} must be a number")
    val = float(value)
    if not math.isfinite(val):
        raise FieldValidationError(f"{name} must be finite")
    if not (lo <= val <= hi):
        raise FieldValidationError(f"{name} out of range [{lo}, {hi}]")
    return val


def validate_command_fields(cmd: Any) -> dict:
    """Validate a decoded command object; return a normalised dict copy.

    Rejects missing/extra fields (so no undocumented channel can exist),
    non-finite numbers, wrong types, out-of-range aim and unknown tokens.
    Forbidden keys are checked first so they raise ``ForbiddenKeyError``.
    """
    if not isinstance(cmd, Mapping):
        raise FieldValidationError("command must be a JSON object")
    reject_forbidden_keys(cmd)
    cmd = dict(cmd)
    missing = CORE_COMMAND_FIELDS - set(cmd)
    if missing:
        raise FieldValidationError(f"missing command fields: {sorted(missing)}")
    extra = set(cmd) - COMMAND_FIELDS
    if extra:
        raise FieldValidationError(f"unexpected command fields: {sorted(extra)}")
    if isinstance(cmd["v"], bool) or cmd["v"] != PROTOCOL_VERSION:
        raise FieldValidationError(f"v must be {PROTOCOL_VERSION}")
    seq = _require_int(cmd["seq"], "seq", 0, UINT32_MAX)
    token = validate_token(cmd["token"])
    mode = cmd["mode"]
    if not isinstance(mode, str) or mode not in ALLOWED_MODES:
        raise FieldValidationError(f"mode must be one of {ALLOWED_MODES}")
    pan = _require_float(cmd["pan"], "pan", PAN_MIN, PAN_MAX)
    tilt = _require_float(cmd["tilt"], "tilt", TILT_MIN, TILT_MAX)
    flaps = cmd["flaps"]
    if not isinstance(flaps, str) or flaps not in FLAP_STATES:
        raise FieldValidationError(f"flaps must be one of {FLAP_STATES}")
    hb = cmd["hb"]
    if not isinstance(hb, bool):
        raise FieldValidationError("hb must be a boolean")
    walk = cmd.get("walk", "none")
    if not isinstance(walk, str) or walk not in WALK_STATES:
        raise FieldValidationError(f"walk must be one of {WALK_STATES}")
    # Exact allowed field set is rebuilt here; never forwards caller extras.
    return {
        "v": PROTOCOL_VERSION,
        "seq": seq,
        "token": token,
        "mode": mode,
        "pan": pan,
        "tilt": tilt,
        "flaps": flaps,
        "hb": hb,
        "walk": walk,
    }


def build_command_json(
    seq: int,
    token: str,
    mode: str,
    pan: float = 0.0,
    tilt: float = 0.0,
    flaps: str = "closed",
    hb: bool = False,
    walk: str = "none",
) -> dict:
    """Build a validated command dict.  There is intentionally no parameter
    for arm/fire/trigger/shoot and such keys can never appear in the output.
    ``walk`` is a manual-only mobility request."""
    cmd = {
        "v": PROTOCOL_VERSION,
        "seq": seq,
        "token": token,
        "mode": mode,
        "pan": pan,
        "tilt": tilt,
        "flaps": flaps,
        "hb": hb,
        "walk": walk,
    }
    return validate_command_fields(cmd)


def build_command(
    seq: int,
    token: str,
    mode: str,
    pan: float = 0.0,
    tilt: float = 0.0,
    flaps: str = "closed",
    hb: bool = False,
    walk: str = "none",
) -> bytes:
    """Build a framed command datagram."""
    cmd = build_command_json(seq, token, mode, pan, tilt, flaps, hb, walk)
    reject_forbidden_keys(cmd)
    return encode_frame(compact_json(cmd))


def parse_command(payload: bytes | bytearray | memoryview) -> dict:
    """Decode framed command bytes into a validated dict (no token/seq check)."""
    obj = _loads(decode_frame(payload))
    if not isinstance(obj, dict):
        raise FieldValidationError("command payload must be a JSON object")
    return validate_command_fields(obj)


def is_newer_seq(seq: int, last_seq: int | None) -> bool:
    """Strictly-increasing uint32 sequence test with wrap-around.

    Sequence 0 is valid after 0xFFFFFFFF (difference 1 mod 2^32).  Duplicates
    (difference 0) and values half a range or more behind are rejected.
    """
    if last_seq is None:
        return 0 <= seq <= UINT32_MAX
    diff = (seq - last_seq) & UINT32_MAX
    return 0 < diff < SEQ_HALF


def next_seq(seq: int) -> int:
    """Return the next uint32 sequence number (wraps to 0)."""
    return (seq + 1) & UINT32_MAX


class CommandReceiver:
    """Stateful receiver enforcing token and monotonic sequence per session."""

    def __init__(self, token: str):
        self.token = validate_token(token)
        self.last_seq: int | None = None
        self.accepted = 0
        self.rejected = 0

    def accept(self, datagram: bytes | bytearray | memoryview) -> dict:
        try:
            cmd = parse_command(datagram)
            if not hmac.compare_digest(cmd["token"], self.token):
                raise TokenMismatchError("command token does not match session")
            if not is_newer_seq(cmd["seq"], self.last_seq):
                raise SequenceError(
                    f"stale or duplicate seq {cmd['seq']} (last {self.last_seq})"
                )
        except ProtocolError:
            self.rejected += 1
            raise
        self.last_seq = cmd["seq"]
        self.accepted += 1
        return cmd


# ---------------------------------------------------------------------------
# Telemetry
# ---------------------------------------------------------------------------


def build_telemetry(fields: Mapping[str, Any]) -> bytes:
    """Build a CRC-framed telemetry datagram from a mapping."""
    if not isinstance(fields, Mapping):
        raise TelemetryError("telemetry fields must be a mapping")
    payload = dict(fields)
    payload.setdefault("v", PROTOCOL_VERSION)
    return encode_frame(compact_json(payload))


def parse_telemetry(datagram: bytes | bytearray | memoryview) -> dict:
    """Validate CRC framing and return the telemetry JSON object.

    Telemetry is read-only status and may contain keys such as ``arm`` or
    ``estop``; the forbidden-key rule applies to *commands* only.
    """
    try:
        obj = _loads(decode_frame(datagram))
    except ProtocolError as exc:
        raise TelemetryError(f"bad telemetry frame: {exc}") from exc
    if not isinstance(obj, dict):
        raise TelemetryError("telemetry payload must be a JSON object")
    return obj
