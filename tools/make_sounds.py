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
q = t(0.62)
save("shotgun", low(noise(0.62), 500 + 6500 * np.exp(-q * 14)) * np.exp(-q * 8) * 2.4 + sweep(0.62, 260, 40, 8) * np.exp(-q * 9) * 1.3, 0.95)
q = t(0.16)
save("rifle", low(noise(0.16), 1300 + 7000 * np.exp(-q * 40)) * np.exp(-q * 30) * 1.8 + sweep(0.16, 330, 90, 8) * np.exp(-q * 30), 0.7)
q = t(0.5)
save("lance", (np.sign(sweep(0.5, 1900, 130, 7)) * 0.4 + sweep(0.5, 950, 64, 6) + low(noise(0.5), 5200) * np.exp(-q * 22)) * np.exp(-q * 8), 0.75)
q = t(0.3)
save("bolt", (sweep(0.3, 1250, 320, 5) + 0.4 * np.sign(sweep(0.3, 620, 170, 5))) * np.exp(-q * 11), 0.5)


def notes(freqs, each, shape=0.35):
    x = np.zeros(int(SR * (each * len(freqs) + 0.14)))
    for i, f in enumerate(freqs):
        n = t(each + 0.12)
        tone = (np.sin(2 * np.pi * f * n) + shape * np.sign(np.sin(2 * np.pi * f * n))) * np.exp(-n * 13)
        a = int(SR * each * i)
        x[a:a + len(tone)] += tone
    return x


save("pickup", notes([660, 990], 0.055), 0.35)
save("key", notes([523, 659, 988], 0.08), 0.42)
save("secret", notes([392, 494, 587, 784, 988], 0.1, 0.2), 0.45)
save("locked", notes([150, 112], 0.11, 0.9), 0.4)


def voice(seconds, f0, f1, rough, grit, formants, wobble=0.0, rate=0.0):
    """A throat: a buzzing tone with noise, shaped by two resonances."""
    q = t(seconds)
    f = np.interp(q / seconds, [0, 0.25, 1], [f0, max(f0, f1) * 1.08, f1]) * (1 + wobble * np.sin(2 * np.pi * rate * q))
    phase = 2 * np.pi * np.cumsum(f * (1 + rough * low(noise(seconds), 60))) / SR
    x = ((phase / np.pi) % 2 - 1) * (1 - grit) + noise(seconds) * grit
    y = np.zeros_like(x)
    for hz, width in formants:
        r = np.exp(-np.pi * width / SR)
        a, b = 2 * r * np.cos(2 * np.pi * hz / SR), -r * r
        u = v = 0.0
        out = np.empty_like(x)
        for i in range(len(x)):
            u, v = x[i] + a * u + b * v, u
            out[i] = u
        y += out / np.max(np.abs(out))
    return y * np.minimum(1, q * 40) * np.minimum(1, (seconds - q) / (seconds * 0.45))


VOICES = {  # length, pitch from and to, roughness, noise, resonances, trembling
    "hiss": ((0.45, 210, 130), 0.5, 0.75, [(1900, 420), (3600, 700)], 0.3, 31),
    "static": ((0.5, 120, 95), 1.2, 0.5, [(620, 160), (1500, 260)], 0.25, 47),
    "shriek": ((0.6, 520, 330), 0.7, 0.35, [(1150, 180), (2600, 340)], 0.12, 17),
    "roar": ((0.95, 78, 52), 1.6, 0.4, [(310, 120), (780, 200)], 0.16, 21),
    "warden": ((1.7, 58, 34), 1.9, 0.45, [(210, 90), (560, 160), (1300, 300)], 0.2, 13),
}
for name, ((n, f0, f1), rough, grit, formants, wobble, rate) in VOICES.items():
    for what, k, a, b in (("wake", 1.0, 1.0, 1.15), ("attack", 0.6, 1.3, 1.0), ("pain", 0.45, 1.5, 0.9), ("death", 1.35, 1.15, 0.45)):
        save(f"{name}_{what}", voice(n * k, f0 * a, f1 * b, rough, grit, formants, wobble, rate), 0.6)
q = t(1.5)
save("alarm", np.tanh(3 * np.sin(2 * np.pi * np.cumsum(470 + 150 * np.sign(np.sin(2 * np.pi * 2.7 * q))) / SR)) * np.minimum(1, (1.5 - q) * 2), 0.4)
q = t(1.1)
save("slam", low(noise(1.1), 110 + 2200 * np.exp(-q * 12)) * np.exp(-q * 5) * 2.4 + sweep(1.1, 96, 24, 5) * np.exp(-q * 4) * 1.5, 0.95)
q = t(0.55)
save("fire", low(noise(0.55), 500 + 2600 * np.exp(-q * 7)) * np.exp(-q * 6) * 2 + sweep(0.55, 340, 80, 5) * np.exp(-q * 8) * 0.7, 0.65)
q = t(0.4)
save("switch", low(noise(0.4), 2400) * (np.exp(-q * 60) + 0.8 * np.exp(-np.abs(q - 0.16) * 70)) * 1.6 + sweep(0.4, 190, 70) * np.exp(-q * 16), 0.6)
save("click", notes([880], 0.03, 0.6), 0.25)
# later additions go here: every sound above keeps its own noise
q = t(0.42)
save("launcher", low(noise(0.42), 260 + 2400 * np.exp(-q * 30)) * np.exp(-q * 12) * 2.2 + sweep(0.42, 170, 46, 9) * np.exp(-q * 10) * 1.5, 0.85)
q = t(0.16)
save("bounce", (np.sin(2 * np.pi * 1320 * q) + 0.6 * np.sin(2 * np.pi * 2090 * q)) * np.exp(-q * 44) + low(noise(0.16), 2600) * np.exp(-q * 70) * 1.2, 0.4)
for what, k, a, b in (("wake", 1.0, 1.0, 1.25), ("attack", 1.1, 1.2, 1.7), ("pain", 0.5, 1.5, 0.9), ("death", 1.5, 1.2, 0.4)):
    save(f"flutter_{what}", voice(0.46 * k, 760 * a, 560 * b, 0.6, 0.45, [(1700, 260), (4100, 600)], 0.35, 58), 0.5)
for what, k, a, b in (("wake", 1.0, 1.0, 1.3), ("attack", 1.2, 0.9, 2.2), ("pain", 0.5, 1.4, 0.8), ("death", 0.7, 1.6, 0.5)):
    save(f"gurgle_{what}", voice(0.62 * k, 130 * a, 95 * b, 1.4, 0.3, [(420, 90), (980, 180)], 0.5, 12), 0.6)
q = t(0.12)
save("casing", (np.sin(2 * np.pi * 3900 * q) + 0.7 * np.sin(2 * np.pi * 5700 * q)) * (np.exp(-q * 70) + 0.5 * np.exp(-np.abs(q - 0.055) * 130)), 0.22)
q = t(0.24)
save("swing", low(noise(0.24), 500 + 2600 * np.exp(-((q - 0.09) / 0.05) ** 2)) * np.exp(-((q - 0.1) / 0.06) ** 2), 0.4)
q = t(0.26)
save("smack", low(noise(0.26), 1500) * np.exp(-q * 34) * 2 + sweep(0.26, 210, 58, 8) * np.exp(-q * 18) * 1.3, 0.85)
q = t(0.2)
save("crack", low(noise(0.2), 4200) * (np.exp(-q * 90) + 0.6 * np.exp(-np.abs(q - 0.035) * 120)) * 1.8 + sweep(0.2, 640, 150, 8) * np.exp(-q * 30) * 0.6, 0.7)
q = t(0.16)
save("splat", low(noise(0.16), 900) * np.exp(-q * 36), 0.35)
q = t(0.7)
save("gib", low(noise(0.7), 300 + 2300 * np.exp(-q * 13)) * (np.exp(-q * 9) + 0.5 * np.exp(-np.abs(q - 0.17) * 26) + 0.35 * np.exp(-np.abs(q - 0.33) * 24)) * 2.2
     + sweep(0.7, 150, 40, 7) * np.exp(-q * 11), 0.85)
q = t(0.36)
save("heart", (np.exp(-q * 26) + 0.75 * np.exp(-np.abs(q - 0.15) * 34)) * np.sin(2 * np.pi * 52 * q) + low(noise(0.36), 110) * np.exp(-q * 20) * 0.8, 0.7)
q = t(3.6)
save("thunder", low(noise(3.6), 90 + 900 * np.exp(-q * 4)) * (np.exp(-q * 1.3) + 0.7 * np.exp(-np.abs(q - 0.8) * 3)) * (0.7 + 0.3 * np.sin(q * 17 + 2 * np.sin(q * 5))) * 2.6, 0.85)
q = t(0.5)
save("fuse", np.sign(np.sin(2 * np.pi * np.cumsum(500 + 1500 * (q / 0.5) ** 2) / SR)) * 0.35 * (0.3 + 0.7 * q / 0.5) + low(noise(0.5), 2600) * q, 0.5)
q = t(0.36)  # the pump of the shotgun: back, forward
back, forth = np.exp(-np.abs(q - 0.06) * 75), np.exp(-np.abs(q - 0.24) * 95)
save("pump", low(noise(0.36), 1500 + 2600 * forth) * (back + 1.25 * forth) * 2.2
     + 0.3 * (np.sin(2 * np.pi * 1180 * q) + 0.6 * np.sin(2 * np.pi * 2630 * q)) * (back ** 3 + forth ** 3), 0.5)
q = t(0.13)  # a shot meets flesh, or armour
save("thud", low(noise(0.13), 380 + 2600 * np.exp(-q * 90)) * np.exp(-q * 42) * 2.4 + sweep(0.13, 190, 62, 7) * np.exp(-q * 34) * 1.2, 0.6)
q = t(0.2)
save("clang", (np.sin(2 * np.pi * 1730 * q) + 0.7 * np.sin(2 * np.pi * 2590 * q + 0.6) + 0.4 * np.sin(2 * np.pi * 4170 * q)) * np.exp(-q * 38) * 0.6
     + low(noise(0.2), 900 + 3000 * np.exp(-q * 90)) * np.exp(-q * 50) * 1.8 + sweep(0.2, 240, 90, 7) * np.exp(-q * 40) * 0.8, 0.5)
# steps: "step" is stone, these are the other floors
for i, k in enumerate((1.0, 0.93, 1.08), 1):
    q = t(0.17)
    save(f"step_metal_{i}", low(noise(0.17), 650) * np.exp(-q * 52) * 1.5
         + sum(g * np.sin(2 * np.pi * f * k * q + f) for f, g in ((412, 0.3), (907, 0.2), (1466, 0.12), (2390, 0.05))) * np.exp(-q * 34), 0.3)
    q = t(0.14)
    grit = low(noise(0.14), 3200 * k) - low(noise(0.14), 600)
    save(f"step_sand_{i}", grit * np.exp(-np.abs(q - 0.03) * 44) * (0.6 + 0.4 * low(noise(0.14), 90) * 6), 0.2)
    q = t(0.13)
    save(f"step_wood_{i}", sweep(0.13, 200 * k, 96 * k) * np.exp(-q * 34) + low(noise(0.13), 950) * np.exp(-q * 62) * 1.1, 0.3)
    q = t(0.22)
    save(f"step_wet_{i}", low(noise(0.22), 700 + 2100 * np.exp(-q * 24)) * np.exp(-np.abs(q - 0.03) * 26) * 1.4
         + 0.35 * np.sin(2 * np.pi * np.cumsum(420 * k + 2600 * k * q) / SR) * np.exp(-np.abs(q - 0.1) * 46), 0.32)

# far away, from time to time
q = t(2.8)
save("far_groan", sum(g * np.sin(2 * np.pi * np.cumsum(84 * m * (1 + 0.05 * np.sin(q * 1.9 + m) - 0.03 * q)) / SR) for m, g in ((1, 1.0), (1.58, 0.7), (2.37, 0.5), (3.11, 0.3), (4.63, 0.14)))
     * (0.35 + low(np.abs(noise(2.8)), 9) * 1.3) * np.minimum(1, q / 0.5) * np.minimum(1, (2.8 - q) / 1.3), 0.6)
q = t(1.6)
save("far_clank", sum(g * np.sin(2 * np.pi * 296 * m * q) * np.exp(-q * d) for m, g, d in ((1, 0.8, 3.4), (2.76, 0.5, 5), (5.4, 0.25, 8), (8.93, 0.1, 13)))
     + sweep(1.6, 130, 48, 9) * np.exp(-q * 9), 0.55)
q = t(0.5)
drop = lambda at, f: np.sin(2 * np.pi * np.cumsum(f * (1 + 7 * np.clip(q - at, 0, 0.06))) / SR) * (q > at) * np.exp(-(q - at) * 48)
save("far_drip", drop(0.0, 980) + 0.4 * drop(0.21, 1240), 0.4)
q = t(0.62)
save("far_beeps", sum(np.sin(2 * np.pi * f * q) * np.exp(-((q - at) / 0.028) ** 2) for at, f in ((0.07, 1180), (0.21, 1180), (0.35, 1570))), 0.3)

# the air of a place: loops without a seam. All noise is filtered in a circle, every tremble fits in a whole number of times
LONG = 12
q = t(LONG)


def ring(lo, hi):
    """Noise from lo to hi Hz, its end goes on at its start; of loudness 1."""
    f = np.fft.rfftfreq(len(q), 1 / SR)
    x = np.fft.irfft(np.fft.rfft(R.normal(0, 1, len(q))) * (f > 0) / (1 + (lo / np.maximum(f, 0.01)) ** 6) / (1 + (f / hi) ** 6), len(q))
    return x / np.std(x)


def hum(hz):
    return np.sin(2 * np.pi * round(hz * LONG) / LONG * q)


def many(count, sound, strong=3.0):
    """Strewn over the loop, most of them faint."""
    x = np.zeros(len(q))
    for _ in range(count):
        one = sound() * R.random() ** strong
        x[(R.integers(len(q)) + np.arange(len(one))) % len(q)] += one
    return x


def bubble(lo, hi, short, long):
    s = R.uniform(short, long)
    b = t(s)
    return np.sin(2 * np.pi * np.cumsum(R.uniform(lo, hi) * (1 + 0.8 * b / s)) / SR) * np.sin(np.pi * b / s) ** 2


def air(name, x, level=0.1):
    """`level`: how loud it is on the whole, not at its peak."""
    x = np.clip(x / np.std(x) * level, -0.98, 0.98)
    with wave.open(str(OUT / f"air_{name}.wav"), "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(SR)
        f.writeframes((x * 32767).astype("<i2").tobytes())


air("hall", ring(30, 95) * (1 + 0.25 * ring(0.1, 0.4)) + 0.5 * hum(49) + 0.3 * hum(98) + 0.1 * hum(147)
    + 0.6 * ring(180, 620) * (0.5 + 0.5 * hum(23 / 12)) ** 2 + 0.07 * ring(1800, 4200))
air("machines", 0.55 * hum(100) + 0.3 * hum(100.25) + 0.32 * hum(200) + 0.12 * hum(300) + 0.05 * hum(600)
    + 0.45 * ring(40, 120) + 0.14 * ring(500, 1400) * (1 + 0.5 * ring(0.1, 0.5)))
gust = [np.exp(0.7 * ring(0.08, 0.3)) for _ in range(3)]
air("wind", 0.8 * ring(110, 300) * gust[0] + 0.55 * ring(300, 700) * gust[1] + 0.2 * ring(700, 1600) * gust[2] + 0.1 * ring(800, 900) * gust[1] * gust[2])
air("fire", ring(35, 170) * (1 + 0.35 * ring(4, 12)) + 0.45 * ring(200, 800) * (1 + 0.5 * ring(5, 14))
    + 2.6 * many(150, lambda: low(noise(0.02), 4200) * np.exp(-t(0.02) * R.uniform(200, 600)), 4))
air("brew", 0.16 * ring(150, 500) + many(260, lambda: bubble(170, 600, 0.05, 0.13)))
air("flow", 0.25 * ring(400, 2200) * (1 + 0.45 * ring(0.5, 2)) + 0.8 * many(170, lambda: bubble(480, 1300, 0.03, 0.07)))
print(sorted(p.name for p in OUT.glob("*.wav")))

rough = noise(0.85)  # drawn as long as it once was: what comes after keeps its own noise
q = t(1.15)  # the cutter: the engine runs up, bites, labours, comes free
rough = np.resize(rough, len(q))
labour = 14 * np.sin(2 * np.pi * 9 * q) * ((q > 0.2) & (q < 0.9))  # bone, flesh, bone
turns = np.interp(q, [0, 0.14, 0.2, 0.55, 0.9, 0.96, 1.15], [150, 330, 215, 160, 185, 340, 190]) + labour
engine = np.sin(2 * np.pi * np.cumsum(turns) / SR)
teeth = np.sin(2 * np.pi * np.cumsum(turns * 7.03) / SR)
loud = np.interp(q, [0, 0.05, 0.16, 0.9, 1.0, 1.15], [0, 0.6, 1, 1, 0.6, 0])
bite = np.interp(q, [0, 0.15, 0.19, 0.88, 0.96, 1.15], [0, 0, 1, 1, 0, 0])
save("saw", (np.sign(engine) * 0.35 + 0.5 * engine + 0.3 * teeth) * loud + low(rough, 2600) * bite * (1.2 + np.sign(engine)) * 0.9, 0.8)
q = t(0.5)  # a gout of burning oil: it follows the last one before that has died away
save("burner", low(noise(0.5), 420 + 900 * np.sin(np.pi * q / 0.5)) * np.sin(np.pi * q / 0.5) ** 0.7 * 2.2 + low(noise(0.5), 90) * np.sin(np.pi * q / 0.5) * 3.0, 0.6)

# steam from an overheated barrel; its own noise, so that the sounds above stay as they are
R = np.random.default_rng(31)
q = t(1.1)
steam = noise(1.1)
save("steam", (steam - low(steam, 2600)) * (np.exp(-q * 2.6) * (1 - np.exp(-q * 60))) * (1 + 0.25 * np.sin(2 * np.pi * 23 * q)), 0.5)

# a sniper has its aim: two thin notes that rise, then the click of the lock
R = np.random.default_rng(32)
q = t(0.32)
rise = np.sin(2 * np.pi * np.cumsum(np.interp(q, [0, 0.12, 0.13, 0.26], [1500, 1750, 2350, 2600])) / SR)
save("lock", rise * np.interp(q, [0, 0.01, 0.1, 0.125, 0.135, 0.23, 0.27], [0, 1, 0.8, 0, 1, 0.8, 0]) * 0.6 + noise(0.32) * np.exp(-((q - 0.275) / 0.006) ** 2), 0.4)

# kills one after the other: a struck piece of iron with a fifth over it, played higher from kill to kill
q = t(0.5)
save("streak", sum(a * np.sin(2 * np.pi * f * q) * np.exp(-q * k) for f, a, k in ((392, 1.0, 9), (588, 0.7, 10), (1043, 0.35, 16), (1571, 0.2, 24))) * (1 - np.exp(-q * 900)), 0.35)

# five monsters that used to borrow the voices of others; own noise again
R = np.random.default_rng(33)
WHAT = (("wake", 1.0, 1.0, 1.15), ("attack", 0.6, 1.3, 1.0), ("pain", 0.45, 1.5, 0.9), ("death", 1.35, 1.15, 0.45))


def tail(x, s):
    return x[:int(SR * s)] if len(x) >= int(SR * s) else np.pad(x, (0, int(SR * s) - len(x)))


for what, k, a, b in WHAT:
    # sniper: a dry voice in a radio, a beep before it, the carrier breaks off at the end
    n = 0.62 * k + 0.16
    q = t(n)
    say = np.pad(voice(0.62 * k, 150 * a, 118 * b, 0.9, 0.3, [(760, 110), (1900, 200)], 0.3, 9), (int(SR * 0.12), 0))
    say = tail(np.tanh(say * 2.6), n)
    say = say - low(say, 520)  # a small speaker has no depth
    beep = np.sin(2 * np.pi * (1180 if what != "death" else 640) * q) * ((q < 0.07) | (q > n - 0.05))
    save(f"radio_{what}", say * 0.8 + beep * 0.3 + noise(n) * 0.07, 0.5)
    # stalker: breath and no tone, a rattle under it, swelling like something played backwards
    n = 0.9 * k
    q = t(n)
    breath = voice(n, 90 * a, 70 * b, 2.2, 0.93, [(880, 200), (2300, 380), (4300, 700)], 0.2, 7)
    rattle = 0.55 + 0.45 * np.sign(np.sin(2 * np.pi * np.cumsum(np.linspace(34, 15, len(q))) / SR))
    swell = (q / n) ** 1.6 * np.minimum(1, (n - q) * 22) if what in ("wake", "attack") else np.exp(-q * 3.0 / n)
    save(f"whisper_{what}", breath * (0.45 + 0.55 * rattle) * swell * 2.2, 0.55)
    # warder: deep, shut in an iron helmet that rings along
    n = 0.62 * k + 0.12
    q = t(n)
    deep = tail(voice(0.62 * k, 98 * a, 74 * b, 1.3, 0.35, [(260, 60), (540, 70), (1010, 90)], 0.15, 24), n)
    late = np.pad(deep, (int(SR * 0.021), 0))[:len(deep)]
    save(f"helm_{what}", low(deep + 0.7 * late, 1700) + 0.12 * sum(np.sin(2 * np.pi * f * q) * np.exp(-q * 11) for f in (317, 823, 1291)), 0.6)
    # caller: three throats sing one chord that does not fit
    n = 1.05 * k
    save(f"chant_{what}", sum(g * voice(n, 146 * a * f, 138 * b * f, 0.35, 0.16, [(430, 60), (1120, 110), (2500, 200)], 0.035, 5.5) for f, g in ((1.0, 1.0), (1.059, 0.7), (1.498, 0.6))), 0.55)
    # bishop: a whole choir over a very low bell
    n = 1.9 * k
    q = t(n)
    choir = sum(g * voice(n, 73 * a * f, 69 * b * f, 0.3, 0.14, [(390, 70), (870, 100), (2300, 200)], 0.03, 4.6 + f) for f, g in ((1.0, 1.0), (2.01, 0.6), (2.83, 0.5), (4.0, 0.3)))
    bell = sum(np.sin(2 * np.pi * 61 * f * q) * np.exp(-q * d) / (1 + f * 0.3) for f, d in ((1, 1.6), (2.4, 2.4), (5.1, 4), (8.2, 6)))
    save(f"choir_{what}", choir * 0.8 + bell * 0.7, 0.7)

# the one under the ice: lower than all of them, two voices that beat against each other, stone grinds along
R = np.random.default_rng(34)
for what, k, a, b in WHAT:
    n = 2.2 * k
    q = t(n)
    deep = sum(voice(n, f * a, f * 0.72 * b, 1.7, 0.4, [(150, 60), (410, 110), (980, 200)], 0.16, r) for f, r in ((44, 9), (47.5, 11)))
    grind = low(noise(n), 300) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 17 * q))) * 1.6
    save(f"depth_{what}", np.tanh((deep + grind * np.exp(-q * 1.5 / n)) * 1.3), 0.8)

# lurker: a wet throat with two jaws, they clap together when it bites
R = np.random.default_rng(35)
for what, k, a, b in WHAT:
    n = 0.95 * k
    q = t(n)
    throat = voice(n, 82 * a, 58 * b, 2.0, 0.55, [(300, 80), (720, 130), (1650, 240)], 0.3, 21)
    wet = low(noise(n), 1500) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * np.cumsum(np.linspace(26, 11, len(q))) / SR))) * 1.1
    clap = sum(low(noise(n), 3200) * np.exp(-np.abs(q - at) * 85) for at in ((0.05, n * 0.45) if what in ("wake", "attack") else (0.03,)))
    save(f"maw_{what}", np.tanh((throat * 1.3 + wet * np.minimum(1, (n - q) * 9) * 0.7 + clap * 1.8) * 1.4), 0.6)

# what he hears of himself at the end of the laboratories: the ears after the blast, the breath of somebody badly hurt
R = np.random.default_rng(41)
q = t(6.5)
save("ringing", (np.sin(2 * np.pi * 3420 * q) + 0.5 * np.sin(2 * np.pi * 3427 * q) + 0.3 * np.sin(2 * np.pi * 5130 * q)) * np.minimum(1, q * 14) * np.exp(-q * 0.62) * 0.6, 0.22)
for i, (long, hz) in enumerate(((2.3, 1.0), (2.1, 1.08), (2.45, 0.94))):
    q = t(long)
    x = noise(long)
    draws = np.clip(np.sin(np.pi * np.clip(q / 0.85, 0, 1)), 0, 1) ** 1.3  # in, sharp; out, long and low, with a rattle
    leaves = np.clip(np.sin(np.pi * np.clip((q - 1.0) / (long - 1.05), 0, 1)), 0, 1) ** 0.8
    inward = low(x, 2600 * hz) - low(x, 900 * hz)
    outward = low(x, 1000 * hz) - low(x, 260 * hz)
    rattle = 0.75 + 0.25 * np.sign(np.sin(2 * np.pi * 23 * hz * q))
    save(f"breath_{i + 1}", inward * draws * 0.8 + outward * leaves * rattle * 1.2, 0.34)
