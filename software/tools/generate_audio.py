#!/usr/bin/env python3
"""Generate original synthesized OVIS-1 notification WAVs (stdlib only).

No text-to-speech engine (espeak/espeak-ng/flite/pico2wave) was available in
the build environment, so these are original tonal/robot-chirp cues, not
spoken words.  Usage:

    python3 software/tools/generate_audio.py [--out DIR]
"""

from __future__ import annotations

import argparse
import math
import struct
import wave
from pathlib import Path

SAMPLE_RATE = 22050
AMPLITUDE = 0.42


def _envelope(i: int, n: int, attack: float = 0.012, release: float = 0.03) -> float:
    t = i / SAMPLE_RATE
    duration = n / SAMPLE_RATE
    a = min(1.0, t / attack) if attack > 0 else 1.0
    r = min(1.0, (duration - t) / release) if release > 0 else 1.0
    return max(0.0, min(a, r))


def synth(note_fn, duration_s: float) -> bytes:
    n = int(round(duration_s * SAMPLE_RATE))
    samples = []
    phase = 0.0
    for i in range(n):
        t = i / SAMPLE_RATE
        freq, gain = note_fn(t, duration_s)
        phase += 2.0 * math.pi * freq / SAMPLE_RATE
        # Fundamental + a little 2nd/3rd harmonic = simple robot timbre.
        wave_val = (
            math.sin(phase)
            + 0.22 * math.sin(2.0 * phase)
            + 0.10 * math.sin(3.25 * phase)
        )
        value = AMPLITUDE * gain * _envelope(i, n) * wave_val / 1.25
        value = max(-1.0, min(1.0, value))
        samples.append(int(round(value * 32767)))
    return struct.pack("<%dh" % n, *samples)


def _chirp(t: float, dur: float, f0: float, f1: float, gain: float = 1.0, t0: float = 0.0, t1: float | None = None) -> tuple[float, float]:
    end = dur if t1 is None else t1
    if t < t0 or t >= end:
        return 0.0, 0.0
    u = (t - t0) / max(1e-6, end - t0)
    freq = f0 + (f1 - f0) * u
    return freq, gain * math.sin(math.pi * min(1.0, max(0.0, u)))


def deploy(t: float, dur: float) -> tuple[float, float]:
    if t < 0.22:
        return _chirp(t, dur, 392.0, 587.33, 0.85, 0.0, 0.22)
    return _chirp(t, dur, 587.33, 880.0, 0.9, 0.22, dur)


def target_found(t: float, dur: float) -> tuple[float, float]:
    if t < 0.14:
        return _chirp(t, dur, 659.25, 659.25, 0.95, 0.0, 0.14)
    return _chirp(t, dur, 987.77, 987.77, 0.95, 0.14, dur)


def target_lost(t: float, dur: float) -> tuple[float, float]:
    if t < 0.15:
        return _chirp(t, dur, 523.25, 523.25, 0.9, 0.0, 0.15)
    return _chirp(t, dur, 392.0, 329.63, 0.85, 0.15, dur)


def disarmed(t: float, dur: float) -> tuple[float, float]:
    return _chirp(t, dur, 329.63, 220.0, 0.95, 0.0, dur)


def fault(t: float, dur: float) -> tuple[float, float]:
    # Three alternating alarm pulses.
    pulse = dur / 3.0
    idx = int(t / pulse)
    local = t - idx * pulse
    if local > pulse * 0.68:
        return 0.0, 0.0
    freq = 880.0 if idx % 2 == 0 else 660.0
    return freq, 0.95


SOUNDS = {
    "deploy": (0.44, deploy),
    "target_found": (0.30, target_found),
    "target_lost": (0.34, target_lost),
    "disarmed": (0.30, disarmed),
    "fault": (0.54, fault),
}


def write_wav(path: Path, pcm: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(SAMPLE_RATE)
        wav.writeframes(pcm)


def generate_all(out_dir: Path) -> list[Path]:
    written = []
    for name, (duration, fn) in SOUNDS.items():
        path = out_dir / f"{name}.wav"
        write_wav(path, synth(fn, duration))
        written.append(path)
    return written


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--out",
        default=str(Path(__file__).resolve().parent.parent / "audio"),
        help="output directory",
    )
    args = parser.parse_args(argv)
    for path in generate_all(Path(args.out)):
        print(f"{path.name}: {path.stat().st_size} bytes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
