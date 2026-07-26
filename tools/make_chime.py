"""Generate the attention chime from scratch (no external audio asset).

Synthesizes a short two-tone bell (a rising major third, 880 Hz + 1108 Hz,
with an exponential decay envelope) and writes it to sounds/chime.wav. Having
this generator committed means the chime has clear, reproducible provenance:
no third-party recording, no attribution question.

Run:  .\\.venv\\Scripts\\python.exe .\\tools\\make_chime.py
"""
from __future__ import annotations

import wave
from pathlib import Path

import numpy as np

OUT = Path(__file__).resolve().parent.parent / "sounds" / "chime.wav"

SAMPLE_RATE = 44100
DURATION_S = 0.4
# A perfect-fifth-ish two-note bell: A5 then C#6, layered together.
FREQUENCIES = (880.0, 1108.73)
DECAY = 6.0  # higher = faster exponential decay


def make_chime() -> np.ndarray:
    t = np.linspace(0, DURATION_S, int(SAMPLE_RATE * DURATION_S), endpoint=False)
    envelope = np.exp(-DECAY * t)
    tone = sum(np.sin(2 * np.pi * f * t) for f in FREQUENCIES) / len(FREQUENCIES)
    samples = tone * envelope
    # Normalize to just under full scale, then convert to 16-bit PCM.
    peak = np.max(np.abs(samples)) or 1.0
    samples = samples / peak * 0.9
    return (samples * 32767).astype(np.int16)


def main() -> None:
    samples = make_chime()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(OUT), "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)  # 16-bit
        f.setframerate(SAMPLE_RATE)
        f.writeframes(samples.tobytes())
    print(f"Wrote {OUT} ({len(samples) / SAMPLE_RATE:.2f}s, {OUT.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
