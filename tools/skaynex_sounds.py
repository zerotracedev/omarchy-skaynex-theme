#!/usr/bin/env python3
"""Synthesise the Skaynex sound theme: sounds/Skaynex/ (freedesktop sound theme).

Every sound is made here from sine partials: a fundamental, a quiet octave, and
one inharmonic partial at 2.76x that gives struck glass its ring, shaped by a
soft attack and an exponential decay, with a short room tail. Notes come from
one pentatonic scale, so any two sounds that play together still agree.

    python3 tools/skaynex_sounds.py
"""

from __future__ import annotations

import math
import random
import struct
import wave
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "sounds" / "Skaynex"
RATE = 44100
PEAK = 0.62  # leave headroom: system sounds should never be the loudest thing


def note(name: str) -> float:
    """Frequency of a note like 'C6' or 'F#5' (A4 = 440 Hz)."""
    steps = {"C": -9, "C#": -8, "D": -7, "D#": -6, "E": -5, "F": -4, "F#": -3, "G": -2, "G#": -1,
             "A": 0, "A#": 1, "B": 2}
    pitch, octave = name[:-1], int(name[-1])
    return 440.0 * 2 ** ((steps[pitch] + 12 * (octave - 4)) / 12)


@dataclass(frozen=True)
class Strike:
    """One struck-glass note at a time offset."""

    pitch: str
    at: float = 0.0          # seconds
    level: float = 1.0
    decay: float = 0.45      # seconds to fall to about a third
    brightness: float = 1.0  # weight of the glass partial


class Synth:
    def __init__(self, length: float):
        self.samples = [0.0] * int(RATE * length)

    def strike(self, s: Strike) -> "Synth":
        f = note(s.pitch)
        start = int(s.at * RATE)
        partials = ((1.0, 1.0), (2.0, 0.22), (2.76, 0.16 * s.brightness), (5.4, 0.04 * s.brightness))
        detune = 1.0015  # a second voice slightly sharp: the shimmer of a glass rim
        for i in range(start, len(self.samples)):
            t = (i - start) / RATE
            envelope = s.level * min(1.0, t / 0.004) * math.exp(-t / s.decay)
            if envelope < 1e-4:
                break
            value = 0.0
            for ratio, weight in partials:
                partial_decay = math.exp(-t * (ratio - 1) * 1.8)  # upper partials fade first
                value += weight * partial_decay * (math.sin(math.tau * f * ratio * t)
                                                   + 0.5 * math.sin(math.tau * f * ratio * detune * t))
            self.samples[i] += envelope * value / 1.5
        return self

    def click(self, at: float, level: float = 0.5, length: float = 0.03) -> "Synth":
        """A soft filtered noise transient (shutter, tick)."""
        rng = random.Random(7)
        start, previous = int(at * RATE), 0.0
        for i in range(start, min(len(self.samples), start + int(length * RATE))):
            t = (i - start) / RATE
            previous = 0.7 * previous + 0.3 * rng.uniform(-1, 1)  # one-pole low-pass
            self.samples[i] += level * previous * math.exp(-t / (length / 4))
        return self

    def room(self, delays=(0.031, 0.047, 0.071), feedback: float = 0.22) -> "Synth":
        """A short, quiet tail: a few feedback echoes, like a small bright room."""
        for delay in delays:
            offset = int(delay * RATE)
            for i in range(offset, len(self.samples)):
                self.samples[i] += feedback * self.samples[i - offset] * 0.5
        return self

    def write(self, path: Path) -> None:
        peak = max(1e-9, max(abs(v) for v in self.samples))
        fade = int(0.01 * RATE)
        data = bytearray()
        for i, value in enumerate(self.samples):
            if i > len(self.samples) - fade:
                value *= (len(self.samples) - i) / fade
            data += struct.pack("<h", int(max(-1.0, min(1.0, value / peak * PEAK)) * 32767))
        with wave.open(str(path), "wb") as handle:
            handle.setnchannels(1)
            handle.setsampwidth(2)
            handle.setframerate(RATE)
            handle.writeframes(bytes(data))


def chord(length: float, *strikes: Strike) -> Synth:
    synth = Synth(length)
    for s in strikes:
        synth.strike(s)
    return synth.room()


# The Skaynex sounds, by freedesktop event name.
SOUNDS = {
    "bell": lambda: chord(0.35, Strike("E6", decay=0.09, level=0.7)),
    "audio-volume-change": lambda: chord(0.2, Strike("A6", decay=0.05, level=0.6, brightness=0.6)),
    "message-new-instant": lambda: chord(0.9, Strike("G5", decay=0.25), Strike("D6", at=0.09, decay=0.32)),
    "message": lambda: chord(0.9, Strike("D6", decay=0.3), Strike("A5", at=0.1, decay=0.3, level=0.8)),
    "complete": lambda: chord(1.2, Strike("C6", decay=0.25), Strike("E6", at=0.08, decay=0.28),
                              Strike("G6", at=0.16, decay=0.45)),
    "dialog-information": lambda: chord(0.9, Strike("A5", decay=0.35)),
    "dialog-warning": lambda: chord(1.0, Strike("E6", decay=0.22), Strike("C#6", at=0.16, decay=0.3)),
    "dialog-error": lambda: chord(1.0, Strike("A4", decay=0.18, brightness=1.6),
                                  Strike("A4", at=0.17, decay=0.3, brightness=1.6), Strike("D#5", at=0.17, decay=0.3, level=0.35)),
    "device-added": lambda: chord(0.8, Strike("E5", decay=0.18), Strike("B5", at=0.08, decay=0.3)),
    "device-removed": lambda: chord(0.8, Strike("B5", decay=0.18), Strike("E5", at=0.08, decay=0.3)),
    "power-plug": lambda: chord(0.8, Strike("C5", decay=0.2), Strike("G5", at=0.07, decay=0.3)),
    "power-unplug": lambda: chord(0.8, Strike("G5", decay=0.2), Strike("C5", at=0.07, decay=0.3)),
    "window-attention": lambda: chord(0.9, Strike("D6", decay=0.3), Strike("D6", at=0.2, decay=0.3, level=0.6)),
    "trash-empty": lambda: chord(1.0, Strike("G6", decay=0.12, level=0.6), Strike("D6", at=0.06, decay=0.14, level=0.6),
                                 Strike("A5", at=0.12, decay=0.18, level=0.6), Strike("E5", at=0.18, decay=0.3, level=0.6)),
    "screen-capture": lambda: Synth(0.5).click(0.0, 0.8).strike(Strike("A6", at=0.02, decay=0.12, level=0.5)).room(),
    "camera-shutter": lambda: Synth(0.5).click(0.0, 0.9).click(0.07, 0.6).room(),
    "alarm-clock-elapsed": lambda: chord(2.4, *(Strike(p, at=0.6 * k + 0.12 * j, decay=0.3)
                                                for k in range(3) for j, p in enumerate(("E6", "G6", "D7")))),
    # The Skaynex motif: a rising pentatonic line that settles, for login.
    "desktop-login": lambda: chord(2.2, Strike("C5", decay=0.35, level=0.8), Strike("G5", at=0.14, decay=0.4, level=0.85),
                                   Strike("D6", at=0.28, decay=0.5, level=0.9), Strike("E6", at=0.42, decay=1.0)),
    "service-login": lambda: chord(1.4, Strike("G5", decay=0.3), Strike("D6", at=0.12, decay=0.6)),
    "desktop-logout": lambda: chord(1.6, Strike("E6", decay=0.3, level=0.8), Strike("D6", at=0.14, decay=0.35, level=0.8),
                                    Strike("G5", at=0.28, decay=0.4, level=0.8), Strike("C5", at=0.42, decay=0.8)),
}
ALIASES = {
    "network-connectivity-established": "device-added",
    "network-connectivity-lost": "device-removed",
    "suspend-error": "dialog-error",
    "battery-low": "dialog-warning",
    "phone-incoming-call": "alarm-clock-elapsed",
}


def build() -> int:
    stereo = OUT / "stereo"
    stereo.mkdir(parents=True, exist_ok=True)
    for old in stereo.iterdir():
        old.unlink()
    for name, make in SOUNDS.items():
        make().write(stereo / f"{name}.wav")
    for alias, target in ALIASES.items():
        (stereo / f"{alias}.wav").symlink_to(f"{target}.wav")
    (OUT / "index.theme").write_text(
        "[Sound Theme]\nName=Skaynex\nComment=Struck glass, one pentatonic scale\nInherits=freedesktop\n"
        "Directories=stereo\n\n[stereo]\nOutputProfile=stereo\n", encoding="utf-8")
    return len(SOUNDS) + len(ALIASES)


if __name__ == "__main__":
    print(f"wrote {OUT.relative_to(ROOT)} ({build()} sounds)")
