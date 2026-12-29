"""Non-blocking WAV sound playback through the laptop speaker.

Tries local command-line audio players in order: aplay, paplay, afplay, then
Windows PowerShell's SoundPlayer.  Missing players, missing files, unsupported
sound names or subprocess errors never raise: playback simply returns False.
Audio assets are original synthesized robot tones in ``software/audio``.
"""

from __future__ import annotations

import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import Sequence

SOUND_NAMES = ("deploy", "target_found", "target_lost", "disarmed", "fault")
DEFAULT_AUDIO_DIR = Path(__file__).resolve().parent.parent / "audio"
BACKEND_ORDER = ("aplay", "paplay", "afplay", "powershell")

# Keep at most this many child players alive; prevents fork/process buildup on
# the phone/laptop if events fire quickly.
MAX_CONCURRENT_PLAYERS = 4


def powershell_command(path: str | Path) -> list[str]:
    """Build a PowerShell SoundPlayer playback command for *path*."""
    escaped = str(Path(path)).replace("'", "''")
    script = (
        "$p = New-Object Media.SoundPlayer '"
        + escaped
        + "'; $p.PlaySync()"
    )
    return ["powershell", "-NoProfile", "-NonInteractive", "-Command", script]


def command_for_backend(backend: str, path: str | Path) -> list[str] | None:
    """Return argv for a playback backend, or ``None`` if unknown."""
    p = str(Path(path))
    if backend == "aplay":
        return ["aplay", "-q", p]
    if backend == "paplay":
        return ["paplay", p]
    if backend == "afplay":
        return ["afplay", p]
    if backend == "powershell":
        return powershell_command(p)
    return None


class SoundPlayer:
    """Fire-and-forget WAV player with graceful degradation."""

    def __init__(
        self,
        audio_dir: str | Path | None = None,
        *,
        backend: str | None = None,
        enabled: bool = True,
        min_interval_ms: float = 0.0,
        max_concurrent: int = MAX_CONCURRENT_PLAYERS,
    ):
        self.audio_dir = Path(audio_dir) if audio_dir is not None else DEFAULT_AUDIO_DIR
        self.backend = backend
        self.enabled = bool(enabled)
        self.min_interval_ms = float(min_interval_ms)
        self.max_concurrent = int(max_concurrent)
        self._processes: list[subprocess.Popen] = []
        self._last_play_monotonic: dict[str, float] = {}
        self.played = 0
        self.skipped = 0

    def available_backend(self) -> str | None:
        """Return the configured/first available playback command name."""
        if self.backend is not None:
            return self.backend if command_for_backend(self.backend, "x.wav") else None
        for candidate in BACKEND_ORDER:
            if shutil.which(candidate):
                return candidate
        return None

    def sound_path(self, name: str) -> Path:
        return self.audio_dir / f"{name}.wav"

    def _reap(self) -> None:
        alive: list[subprocess.Popen] = []
        for proc in self._processes:
            try:
                if proc.poll() is None:
                    alive.append(proc)
            except Exception:
                # A broken mock/child must never break audio handling.
                continue
        self._processes = alive

    def play(self, name: str) -> bool:
        """Start playback of *name* without blocking; True if a player started."""
        if not self.enabled:
            self.skipped += 1
            return False
        if name not in SOUND_NAMES:
            self.skipped += 1
            return False
        self._reap()
        if self.max_concurrent > 0 and len(self._processes) >= self.max_concurrent:
            self.skipped += 1
            return False
        path = self.sound_path(name)
        try:
            if not path.is_file():
                self.skipped += 1
                return False
        except OSError:
            self.skipped += 1
            return False
        now = time.monotonic()
        if self.min_interval_ms > 0:
            last = self._last_play_monotonic.get(name)
            if last is not None and (now - last) * 1000.0 < self.min_interval_ms:
                self.skipped += 1
                return False
        backend = self.backend if self.backend is not None else self.available_backend()
        if backend is None:
            self.skipped += 1
            return False
        cmd = command_for_backend(backend, path)
        if cmd is None:
            self.skipped += 1
            return False
        try:
            proc = subprocess.Popen(
                cmd,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                stdin=subprocess.DEVNULL,
            )
        except (OSError, ValueError, subprocess.SubprocessError):
            self.skipped += 1
            return False
        self._last_play_monotonic[name] = now
        self._processes.append(proc)
        self.played += 1
        return True

    def close(self) -> None:
        """Reap finished players; does not block on still-playing sounds."""
        self._reap()
