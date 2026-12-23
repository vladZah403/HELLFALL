"""Composes and synthesizes HELLFALL's own music: python tools/make_music.py [dock lab plateau forge]

Every level has two loops of the same length and tempo, played together: "calm"
while nobody is after the player, "fight" as soon as someone is. The game fades
between them.
"""
import sys
import wave
from pathlib import Path

import numpy as np

OUT = Path(__file__).resolve().parent.parent / "assets/music"
SR = 32000
STEP = BARS = N = 0
R = np.random.default_rng(1993)


def tempo(bpm, bars):
    global STEP, BARS, N
    STEP = 60 / bpm / 4  # a sixteenth
    BARS = bars
    N = int(round(SR * STEP * 16 * bars))


def hz(note):
    """Semitones from D2."""
    return 73.416 * 2 ** (note / 12)


def band(x, lo, hi, soft=0.35):
    """Keeps lo..hi Hz with gentle edges."""
    f = np.fft.rfftfreq(len(x), 1 / SR)
    g = np.ones_like(f)
    if lo:
        g *= 1 / (1 + (lo / np.maximum(f, 1)) ** (2 / soft))
    if hi:
        g *= 1 / (1 + (f / hi) ** (2 / soft))
    return np.fft.irfft(np.fft.rfft(x) * g, len(x))


def put(track, x, step, gain=1.0):
    """Adds a sound at a step of the loop; what rings over the end goes on at the start."""
    i = (int(round(step * STEP * SR)) + np.arange(len(x))) % N
    np.add.at(track, i, x * gain)


def saw(f, n, detune=0.0):
    ph = np.arange(n) / SR * f * (1 + detune) + R.random()
    return 2 * (ph % 1) - 1


def guitar(root, length, muted, detune):
    """One hit of root, fifth and octave; the drive comes later, on the whole track."""
    n = int(length * STEP * SR)
    q = np.arange(n) / SR
    x = sum(g * saw(hz(root + i), n, detune * (1 + i / 40)) for i, g in ((0, 1.0), (7, 0.8), (12, 0.5)))
    env = np.exp(-q * 17) if muted else np.exp(-q * 1.3)
    return x * env * np.minimum(1, q * 400) * np.minimum(1, (n - np.arange(n)) / (SR * 0.006))


def bass(root, length):
    n = int(length * STEP * SR)
    q = np.arange(n) / SR
    x = np.sin(2 * np.pi * hz(root - 12) * q) + 0.45 * saw(hz(root - 12), n)
    return x * np.exp(-q * 2.2) * np.minimum(1, q * 300) * np.minimum(1, (n - np.arange(n)) / (SR * 0.01))


def kick():
    q = np.arange(int(SR * 0.26)) / SR
    return np.sin(2 * np.pi * (46 * q + 5.2 * (1 - np.exp(-q * 34)))) * np.exp(-q * 13) + 0.35 * R.uniform(-1, 1, len(q)) * np.exp(-q * 260)


def snare():
    q = np.arange(int(SR * 0.26)) / SR
    body = np.sin(2 * np.pi * (182 * q + 1.4 * (1 - np.exp(-q * 50)))) * np.exp(-q * 24)
    return 0.8 * body + band(R.uniform(-1, 1, len(q)), 1300, 9500) * np.exp(-q * 17) * 1.5


def hat(open_=False):
    q = np.arange(int(SR * (0.24 if open_ else 0.06))) / SR
    return band(R.uniform(-1, 1, len(q)), 6500, None) * np.exp(-q * (13 if open_ else 70))


def clang(f, decay):
    """Struck metal: partials that do not fit each other."""
    q = np.arange(int(SR * 2.2)) / SR
    return sum(np.sin(2 * np.pi * f * k * q + k) * np.exp(-q * decay * (1 + k * 0.25)) / (1 + k * 0.4) for k in (1, 2.76, 5.4, 8.93, 1.51))


# (step in the bar, semitones from D, length, muted)
RIFF_A = [[(0, 0, 1, 1), (1, 0, 1, 1), (3, 0, 1, 1), (4, 3, 2, 0), (7, 0, 1, 1), (8, 0, 1, 1), (10, 5, 2, 0), (12, 6, 1.5, 0), (14, 1, 2, 0)],
          [(0, 0, 1, 1), (1, 0, 1, 1), (3, 0, 1, 1), (4, 8, 2, 0), (7, 0, 1, 1), (9, 0, 1, 1), (10, 6, 1.5, 0), (12, 3, 1.5, 0), (14, 1, 1, 0), (15, 0, 1, 1)]]
RIFF_B = [[(0, -2, 6, 0), (6, -2, 1, 1), (7, -2, 1, 1), (8, 3, 5, 0), (13, 1, 3, 0)], [(0, 0, 6, 0), (6, 0, 1, 1), (7, 0, 1, 1), (8, 6, 4, 0), (12, 5, 2, 0), (14, 1, 2, 0)]]
RIFF_C = [[(i, n, 1, 1) for i, n in enumerate((0, 0, 12, 0, 0, 11, 0, 0, 8, 0, 0, 6, 0, 5, 3, 1))]]
# the laboratories: slower, more air between the blows, a step lower
RIFF_D = [[(0, -2, 2, 1), (3, -2, 1, 1), (6, 4, 3, 0), (10, -2, 1, 1), (11, -2, 1, 1), (13, 3, 2.5, 0)],
          [(0, -2, 2, 1), (3, -2, 1, 1), (6, 5, 2, 0), (8, 4, 2, 0), (11, -2, 1, 1), (12, 1, 3.5, 0)]]
RIFF_E = [[(0, -4, 8, 0), (8, 1, 6, 0), (14, 3, 2, 0)], [(0, -2, 10, 0), (11, -2, 1, 1), (12, 4, 4, 0)]]
# the warden: a gallop that never stops
RIFF_F = [[(i, 0, 1, 1) for i in (0, 2, 3, 4, 6, 7)] + [(8, 6, 2, 0), (10, 0, 1, 1), (11, 0, 1, 1), (12, 5, 2, 0), (14, 1, 2, 0)],
          [(i, 0, 1, 1) for i in (0, 2, 3, 4, 6, 7)] + [(8, 8, 2, 0), (10, 0, 1, 1), (11, 0, 1, 1), (12, 3, 1.5, 0), (14, 6, 2, 0)]]
RIFF_G = [[(0, 1, 4, 0), (4, 1, 1, 1), (5, 1, 1, 1), (6, 1, 1, 1), (8, 6, 4, 0), (12, 4, 4, 0)], [(0, 0, 4, 0), (4, 0, 1, 1), (5, 0, 1, 1), (6, 0, 1, 1), (8, 3, 3, 0), (11, 1, 5, 0)]]
RIFF_H = [[(i, n, 1, 1) for i, n in enumerate((0, 12, 0, 11, 0, 12, 0, 8, 0, 12, 0, 6, 0, 8, 5, 1))]]
# the plateau: rides through the storm on two chords
RIFF_I = [[(0, 0, 1, 1), (2, 0, 1, 1), (3, 0, 1, 1), (4, 3, 2, 0), (6, 0, 1, 1), (8, 0, 1, 1), (10, 0, 1, 1), (11, 0, 1, 1), (12, 5, 2, 0), (14, 3, 2, 0)],
          [(0, -2, 1, 1), (2, -2, 1, 1), (3, -2, 1, 1), (4, 1, 2, 0), (6, -2, 1, 1), (8, -4, 3, 0), (11, -4, 1, 1), (12, -2, 4, 0)]]
RIFF_J = [[(0, 0, 6, 0), (6, 3, 2, 0), (8, 7, 5, 0), (13, 5, 3, 0)], [(0, -4, 6, 0), (6, -2, 2, 0), (8, 3, 5, 0), (13, 2, 3, 0)]]
HALF = (RIFF_B, RIFF_E)
SONGS = {  # beats a minute, the plan of the fight, how far the calm one is shifted, bells in it
    "dock": (126, [RIFF_A] * 8 + [RIFF_B] * 4 + [RIFF_A] * 4 + [RIFF_C] * 4 + [RIFF_B] * 4, 0, ()),
    "lab": (104, [RIFF_D] * 8 + [RIFF_E] * 4 + [RIFF_D] * 4 + [RIFF_E] * 4, -2, (0, 7, 8, 12, 15, 12, 8, 3)),
    "plateau": (138, [RIFF_I] * 8 + [RIFF_J] * 4 + [RIFF_I] * 4 + [RIFF_C] * 2 + [RIFF_J] * 4 + [RIFF_I] * 2, -1, (0, 3, 7, 10, 12, 10, 7, 3)),
    "ice": (116, [RIFF_J] * 4 + [RIFF_D] * 8 + [RIFF_J] * 4 + [RIFF_C] * 2 + [RIFF_D] * 4 + [RIFF_J] * 2, -3, (0, 7, 14, 15, 19, 15, 14, 7)),
    "hell": (160, [RIFF_H] * 4 + [RIFF_F] * 8 + [RIFF_J] * 4 + [RIFF_H] * 4 + [RIFF_G] * 4 + [RIFF_F] * 4, -4, (0, 1, 6, 7, 12, 7, 6, 1)),
    "forge": (152, [RIFF_F] * 8 + [RIFF_G] * 4 + [RIFF_F] * 4 + [RIFF_H] * 4 + [RIFF_G] * 4 + [RIFF_F] * 4 + [RIFF_H] * 4, 1, ()),
}


def fight(plan):
    gl, gr, low, drums = (np.zeros(N) for _ in range(4))
    k, s, h, o = kick(), snare(), hat(), hat(True)
    for bar, riff in enumerate(plan):
        at = bar * 16
        for step, note, length, muted in riff[bar % len(riff)]:
            put(gl, guitar(note, length, muted, 0.0022), at + step)
            put(gr, guitar(note, length, muted, -0.0027), at + step)
            put(low, bass(note, length), at + step)
        half = riff in HALF
        for step in ((0, 6, 10) if half else (0, 3, 8, 11) if bar % 2 else (0, 3, 7, 10)):
            put(drums, k, at + step, 1.0)
        for step in (8,) if half else (4, 12):
            put(drums, s, at + step, 0.85)
        for step in range(0, 16, 2):
            put(drums, o if step == 14 and bar % 4 == 1 else h, at + step, 0.34 if step % 4 else 0.46)
        if bar % 8 == 7:
            for i, step in enumerate((10, 11, 12, 13, 14, 15)):
                put(drums, s, at + step, 0.35 + i * 0.1)
        if bar % 8 == 0:
            put(drums, band(R.uniform(-1, 1, int(SR * 1.6)), 3500, None) * np.exp(-np.arange(int(SR * 1.6)) / SR * 2.8), at, 0.7)
    out = []
    for g in (gl, gr):
        g = np.tanh(band(g, 85, None) * 5.5)
        g = band(g, 95, 4300)  # the speaker box
        out.append(0.62 * g + 0.5 * band(g, 1100, 3600))
    low = np.tanh(band(low, 38, 900) * 1.6) * 0.27
    both = low + drums * 0.55 + band(drums, 1800, None) * 0.5
    return np.stack([out[0] + both, out[1] + both])


def calm(shift, bells):
    """A drone, a slow pulse, metal somewhere far away."""
    q = np.arange(N) / SR
    turns = np.round(np.array([hz(n + shift) * k for n, k in ((0, 1), (12, 1), (19, 1), (12, 1.006), (25, 1))]) * N / SR) * SR / N  # whole turns: no seam
    slow = 2 * np.pi * np.arange(1, 6) * SR / N
    out = []
    for side in (0, 1):
        x = np.zeros(N)
        for i, f in enumerate(turns):
            swell = 0.5 + 0.5 * np.sin(slow[i] * q + i * 1.7 + side * 0.9)
            wave_ = np.sin(2 * np.pi * f * q + side * 0.6) + 0.3 * np.sin(4 * np.pi * f * q) + 0.14 * np.sin(6 * np.pi * f * q + i)
            x += wave_ * swell * (0.34, 0.2, 0.2, 0.2, 0.12)[i]
        air = band(R.normal(0, 1, N), 250, 1100)
        x += air / np.max(np.abs(air)) * 0.5 * (0.6 + 0.4 * np.sin(slow[1] * q + side * 2))
        out.append(x * 0.42)
    pulse = np.zeros(N)
    for bar in range(BARS):
        for step, gain in ((0, 1.0), (3, 0.55), (8, 0.35)):
            put(pulse, bass({0: 0, 1: 0, 2: 1, 3: -2}[bar // 2 % 4] + shift, 2.6), bar * 16 + step, gain)
    pulse = band(pulse, 36, 420) * 0.3
    far = [np.zeros(N), np.zeros(N)]
    for bar, f, side in ((2, 311, 0), (6, 233, 1), (9, 415, 1), (13, 277, 0), (17, 349, 0), (20, 208, 1), (22, 466, 0)):
        x = clang(f, 2.6)
        for echo in range(4):  # goes down the corridor and comes back
            put(far[(side + echo) % 2], band(x, 150, 2400 / (1 + echo)), bar * 16 + 4 + echo * 3, 0.085 * 0.55 ** echo)
    for i in range(BARS * 2 if bells else 0):  # drops of glass, every half bar
        q1 = np.arange(int(SR * 1.8)) / SR
        f = hz(bells[(i * 3 + i // 8) % len(bells)] + shift + 24)
        x = (np.sin(2 * np.pi * f * q1) + 0.35 * np.sin(2 * np.pi * f * 2.76 * q1) * np.exp(-q1 * 5)) * np.exp(-q1 * 3.2) * np.minimum(1, q1 * 200)
        for echo in range(3):
            put(far[(i + echo) % 2], x, i * 8 + echo * 3, 0.075 * 0.5 ** echo)
    return np.stack([out[0] + pulse + far[0], out[1] + pulse + far[1]])


def save(name, x, loudness):
    x = x * loudness / np.sqrt(np.mean(x ** 2))
    x = np.tanh(x * 1.05) / 1.05  # rounds the peaks
    OUT.mkdir(parents=True, exist_ok=True)
    with wave.open(str(OUT / f"{name}.wav"), "wb") as f:
        f.setnchannels(2)
        f.setsampwidth(2)
        f.setframerate(SR)
        f.writeframes((np.clip(x, -1, 1).T * 32700).astype("<i2").tobytes())
    seam = np.max(np.abs(x[:, 0] - x[:, -1]))
    usual = np.percentile(np.abs(np.diff(x)), 99.5)
    spec = np.abs(np.fft.rfft(x.mean(axis=0))) ** 2
    fr = np.fft.rfftfreq(N, 1 / SR)
    parts = [spec[(fr >= a) & (fr < b)].sum() / spec.sum() for a, b in ((20, 150), (150, 600), (600, 2500), (2500, 16000))]
    print(f"{name}: {N / SR:.1f} s, peak {np.max(np.abs(x)):.2f}, rms {np.sqrt(np.mean(x ** 2)):.3f}, seam {seam:.3f} (usual step {usual:.3f}),",
          "low/lowmid/mid/high " + "/".join(f"{p:.2f}" for p in parts))


if __name__ == "__main__":
    for song in sys.argv[1:] or SONGS:
        bpm, plan, shift, bells = SONGS[song]
        R = np.random.default_rng(1993)
        tempo(bpm, len(plan))
        save(f"{song}_fight", fight(plan), 0.2)
        save(f"{song}_calm", calm(shift, bells), 0.13)
