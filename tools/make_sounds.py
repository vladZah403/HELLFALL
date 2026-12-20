"""Synthesizes HELLFALL's own sounds into assets/sounds: python tools/make_sounds.py"""
import wave
from pathlib import Path

import numpy as np

OUT = Path(__file__).resolve().parent.parent / "assets/sounds"
SR = 22050
R = np.random.default_rng(7)


def t(s):
    return np.arange(int(SR * s)) / SR


def low(x, hz):
    """One-pole low-pass; `hz` a number or a curve."""
    k = 1 - np.exp(-2 * np.pi * np.broadcast_to(hz, x.shape) / SR)
    y, v = np.empty_like(x), 0.0
    for i in range(len(x)):
        v += k[i] * (x[i] - v)
        y[i] = v
    return y


def sweep(s, f0, f1, curve=4.0):
    q = t(s)
    f = f1 + (f0 - f1) * np.exp(-q / s * curve)
    return np.sin(2 * np.pi * np.cumsum(f) / SR)


def save(name, x, level=0.85):
    n = min(len(x), int(SR * 0.004))
    x[:n] *= np.linspace(0, 1, n)
    m = int(SR * 0.02)
    x[-m:] *= np.linspace(1, 0, m)
    x = np.tanh(x * 1.4)
    x = x / np.max(np.abs(x)) * level
    OUT.mkdir(parents=True, exist_ok=True)
    with wave.open(str(OUT / f"{name}.wav"), "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(SR)
        f.writeframes((x * 32767).astype("<i2").tobytes())


def noise(s):
    return R.uniform(-1, 1, len(t(s)))


q = t(0.34)
save("pistol", low(noise(0.34), 900 + 7000 * np.exp(-q * 26)) * np.exp(-q * 15) * 1.6 + sweep(0.34, 420, 58, 9) * np.exp(-q * 17), 0.8)
q = t(1.3)
save("boom", low(noise(1.3), 160 + 3600 * np.exp(-q * 6)) * np.exp(-q * 3.4) * 2.2 + sweep(1.3, 130, 28, 5) * np.exp(-q * 4) * 1.2, 0.95)
q = t(0.14)
save("ricochet", low(noise(0.14), 3800) * np.exp(-q * 46) + 0.25 * sweep(0.14, 3100, 1500) * np.exp(-q * 34), 0.4)
q = t(0.3)
save("mover_start", low(noise(0.3), 700) * np.exp(-q * 12) * 1.4 + sweep(0.3, 60, 92) * 0.7 * np.exp(-q * 5), 0.55)
save("mover_stop", low(noise(0.3), 500) * np.exp(-q * 20) * 1.8 + sweep(0.3, 120, 44) * np.exp(-q * 14), 0.6)
q = t(0.22)
save("hurt", low(noise(0.22), 1200) * np.exp(-q * 18) + sweep(0.22, 240, 105) * np.exp(-q * 12), 0.6)
q = t(0.09)
save("step", low(noise(0.09), 520) * np.exp(-q * 48), 0.3)
save("denied", np.sign(np.sin(2 * np.pi * 92 * t(0.16))) * 0.5 * np.exp(-t(0.16) * 8), 0.3)
print(sorted(p.name for p in OUT.glob("*.wav")))
