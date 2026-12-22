"""Draws HELLFALL's own textures and sprites: python tools/make_art.py [name ...]

Walls and floors are 64x64 = 2x2 m, seamless. Every picture can be replaced by
a hand-drawn PNG of the same name and size; then leave that name out here.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent / "assets"
N = 64


def rng(seed):
    return np.random.default_rng(seed)


def noise(seed, cells, size=N):
    """Seamless value noise 0..1."""
    g = rng(seed).random((cells, cells))
    t = np.arange(size) * cells / size
    i, f = t.astype(int), t % 1
    f = f * f * (3 - 2 * f)
    j = (i + 1) % cells
    top = g[i][:, i] * (1 - f) + g[i][:, j] * f
    low = g[j][:, i] * (1 - f) + g[j][:, j] * f
    return top * (1 - f[:, None]) + low * f[:, None]


def fractal(seed):
    return 0.5 * noise(seed, 4) + 0.3 * noise(seed + 1, 8) + 0.2 * noise(seed + 2, 16)


def rgb(h):
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float)


def ramp(stops, v):
    """0..1 values -> colours between the stops."""
    v = np.clip(v, 0, 1) * (len(stops) - 1)
    i = np.minimum(v.astype(int), len(stops) - 2)
    s = np.array([rgb(c) for c in stops])
    f = (v - i)[..., None]
    return s[i] * (1 - f) + s[i + 1] * f


BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 - 0.47


def crunch(a, step=14):
    """Few shades with an ordered dither: the look of a small palette."""
    h, w = a.shape[:2]
    d = np.tile(BAYER, (h // 4 + 1, w // 4 + 1))[:h, :w, None]
    return np.clip(np.round(a / step + d * 0.55) * step, 0, 255)


def save(a, path, step=14):
    p = ROOT / path
    p.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(crunch(a, step).astype("uint8"), "RGB").save(p)


def bevel(v, x0, y0, x1, y1, hi=0.2, lo=0.24):
    """A raised block in a brightness map: light from above left."""
    v[y0, x0:x1] += hi
    v[y0:y1, x0] += hi * 0.7
    v[y1 - 1, x0:x1] -= lo
    v[y0:y1, x1 - 1] -= lo * 0.8


def rivet(v, x, y):
    v[y:y + 2, x:x + 2] += 0.22
    v[y + 1, x + 1] -= 0.3
    v[(y + 2) % N, x:x + 2] -= 0.2


def streaks(seed, count, start, length):
    """Dirt that ran down: 0..1 mask."""
    r, m = rng(seed), np.zeros((N, N))
    for _ in range(count):
        x, y, n = r.integers(N), r.integers(*start), int(r.integers(*length))
        for k in range(n):
            m[(y + k) % N, x] = max(m[(y + k) % N, x], 1 - k / n)
            if r.random() < 0.08:
                x = (x + r.integers(-1, 2)) % N
    return m


# ---------- walls ----------

def wall_block():
    v = 0.42 + (fractal(1) - 0.5) * 0.4
    r = rng(5)
    for row in range(4):
        y, shift = row * 16, 0 if row % 2 else 16
        for k in range(2):
            x = (k * 32 + shift) % N
            v[y:y + 16, x:x + 32][:, :] += r.uniform(-0.07, 0.07)
        for k in range(2):
            x = (k * 32 + shift) % N
            v[y, :] -= 0.0
            v[y + 1, :] += 0.05
            v[y:y + 16, x] -= 0.3
            v[y:y + 16, (x + 1) % N] += 0.08
        v[y, :] = v[y, :] * 0.45
        v[(y - 1) % N, :] -= 0.08
    v -= streaks(7, 9, (0, 40), (8, 30)) * 0.16
    a = ramp(["120f12", "2b2627", "4d4542", "766a60", "a39481"], v)
    moss = np.clip(fractal(30) * 1.8 - 1.05, 0, 1)[..., None] * np.linspace(0.15, 1, N)[:, None, None]
    return a * (1 - moss * 0.55) + rgb("33402a") * moss * 0.55


def wall_metal():
    v = 0.45 + (noise(11, 16) - 0.5) * 0.1 + (np.tile(rng(3).random((N, 1)), (1, N)) - 0.5) * 0.06
    for x0 in (0, 32):
        bevel(v, x0, 0, x0 + 32, 40)
        bevel(v, x0, 40, x0 + 32, 64)
        for x, y in ((3, 3), (27, 3), (3, 34), (27, 34), (3, 43), (27, 43), (3, 58), (27, 58)):
            rivet(v, x0 + x, y)
        v[46:58:3, x0 + 9:x0 + 23] -= 0.22
        v[47:59:3, x0 + 9:x0 + 23] += 0.08
    v -= streaks(12, 12, (4, 44), (6, 22)) * 0.14
    a = ramp(["0d1013", "20272c", "3c474d", "647178", "98a6a8"], v)
    rust = np.clip(fractal(40) * 2.1 - 1.25, 0, 1)[..., None]
    return a * (1 - rust * 0.7) + rgb("6b3a1c") * rust * 0.7


def wall_tech():
    v = 0.36 + (noise(21, 16) - 0.5) * 0.08
    bevel(v, 0, 0, 64, 12)
    bevel(v, 0, 12, 20, 64)
    bevel(v, 20, 12, 64, 44)
    bevel(v, 20, 44, 64, 64)
    for x in (2, 60):
        rivet(v, x, 4)
    v[16:60:4, 4:16] -= 0.2
    v[17:61:4, 4:16] += 0.07
    v[48:60, 24:60] -= 0.12
    a = ramp(["0b0d12", "1b2129", "343d48", "59646f", "8c979c"], v)
    # the screen: a dead green glow with lines of text
    a[16:40, 24:60] = rgb("04120d")
    r = rng(8)
    for row in range(18, 38, 3):
        x = 26
        while x < 56:
            n = int(r.integers(2, 8))
            if r.random() < 0.72:
                a[row, x:min(x + n, 58)] = rgb("2fae74") * r.uniform(0.55, 1.15)
            x += n + 2
    a[16:40:2, 24:60] *= 0.82
    for i, c in enumerate(("d2341f", "e8a325", "2fae74", "e8a325", "3a4148", "d2341f")):
        a[50:53, 26 + i * 6:29 + i * 6] = rgb(c)
        a[55:57, 26 + i * 6:29 + i * 6] = rgb("0b0d12")
    return np.clip(a, 0, 255)


def wall_pipes():
    v = 0.2 + (fractal(51) - 0.5) * 0.22
    a = ramp(["0c0a0a", "201a18", "3b302b", "5e4c40"], v + 0.1)
    for x, w, c in ((4, 14, "8a4a24"), (24, 8, "5d6a6c"), (38, 18, "6e5a3c")):
        t = (np.arange(w) + 0.5) / w
        shade = np.clip(1.12 - np.abs(t - 0.34) * 1.9, 0.16, 1.15)
        body = rgb(c)[None, None] * shade[None, :, None] * (0.8 + 0.4 * noise(60 + x, 16))[:, x:x + w, None]
        a[:, x:x + w] = body
        for y in (10, 42) if x != 24 else (26, 58):
            a[y:y + 6, x - 2:x + w + 2] = rgb(c)[None, None] * np.interp(np.arange(w + 4) / (w + 4), [0, .3, 1], [0.5, 1.25, 0.3])[None, :, None]
            a[y, x - 2:x + w + 2] *= 1.25
            a[y + 5, x - 2:x + w + 2] *= 0.55
    rust = streaks(55, 14, (0, 60), (8, 26))[..., None]
    return np.clip(a * (1 - rust * 0.45) + rgb("3a1a0c") * rust * 0.45, 0, 255)


def hazard(h=N):
    y, x = np.mgrid[0:h, 0:N]
    on = ((x + y) % 32) < 16
    a = np.where(on[..., None], rgb("d79a1e"), rgb("1a1714"))
    return a * (0.72 + 0.4 * fractal(70)[:h, :, None])


def wall_hazard():
    a = wall_metal() * 0.9
    a[24:40] = hazard()[24:40]
    a[23] *= 0.4
    a[40] *= 0.4
    return a


def wall_door(lamp="b3211a", lit="ff6a45", stripe=None):
    v = 0.4 + (noise(81, 16) - 0.5) * 0.08
    for y0 in (0, 22, 44):
        bevel(v, 2, y0, 62, min(y0 + 20, 64), 0.18, 0.26)
    v[:, :2] -= 0.25
    v[:, 62:] -= 0.25
    a = ramp(["0e0c0d", "2a2122", "51393a", "7c5650", "a98677"], v)
    a[27:37, 6:58] = hazard()[27:37, 6:58]
    a[8:14, 26:38] = rgb(lamp)
    a[9:11, 27:33] = rgb(lit)
    if stripe:  # the colour of its key
        on = hazard()[27:37, 6:58].sum(axis=2) > 200
        a[27:37, 6:58] = np.where(on[..., None], rgb(stripe), rgb("101214"))
        for x in (5, 56):
            a[14:52, x:x + 4] = rgb(stripe)
    return a


def wall_door_red():
    return wall_door("ff4a2a", "ffd0b8", "d8341c")


def wall_door_blue():
    return wall_door("3a80f0", "d0e6ff", "2c68d8")


def crate():
    """A steel-bound box, 1 m: four on the picture."""
    v = 0.42 + (fractal(161) - 0.5) * 0.3
    for x in (0, 32):
        for y in (0, 32):
            v[y + 5:y + 27, x + 5:x + 27] -= 0.1
            for k in range(5, 27):
                v[y + k, x + k] += 0.2
                v[y + k, x + min(k + 1, 26)] += 0.1
            bevel(v, x, y, x + 32, y + 32, 0.22, 0.3)
            bevel(v, x + 5, y + 5, x + 27, y + 27, -0.2, -0.12)
            for a, b in ((1, 1), (28, 1), (1, 28), (28, 28)):
                rivet(v, x + a, y + b)
    return ramp(["0f0c09", "2c241a", "51442f", "7c6a48", "a8946a"], v)


def exit_pad():
    a = floor_lift() * 0.6
    y, x = np.mgrid[0:N, 0:N] - 31.5
    d = np.maximum(np.abs(x), np.abs(y))
    for r in (28, 20, 12):
        a[np.abs(d - r) < 1.6] = rgb("7dffb0")
    a[d < 5] = rgb("d8ffe6")
    return a


def riser():
    v = 0.46 + (noise(91, 16) - 0.5) * 0.12
    a = ramp(["121212", "2c2c2d", "504e4b", "7d7870", "aaa294"], v)
    for y in range(0, N, 16):
        a[y:y + 2] *= 1.5
        a[y + 2] *= 0.6
        a[y + 15] *= 0.5
    return np.clip(a, 0, 255)


def lift_side():
    v = 0.4 + (noise(95, 16) - 0.5) * 0.1
    v[:, 14:18] -= 0.22
    v[:, 46:50] -= 0.22
    v[:, 18] += 0.14
    v[:, 50] += 0.14
    a = ramp(["0d1013", "232a2e", "424c50", "6b777a"], v)
    a[:8] = hazard()[:8]
    a[8] *= 0.4
    return a


# ---------- walls of the laboratory ----------

TILE = ["14181c", "3c474c", "76868a", "a9b8b8", "dbe6e2"]


def wall_lab():
    """Pale tiles over a dark skirting, stained where something leaked."""
    v = 0.66 + (noise(201, 16) - 0.5) * 0.08
    for x in range(0, N, 16):
        for y in range(0, 48, 16):
            v[y:y + 16, x:x + 16] += rng(x * 7 + y).uniform(-0.05, 0.05)
            bevel(v, x, y, x + 16, y + 16, 0.1, 0.24)
    v[48:] -= 0.34
    bevel(v, 0, 48, 64, 64, 0.16, 0.2)
    for x in (4, 58):
        rivet(v, x, 54)
    v -= streaks(203, 8, (0, 30), (10, 34)) * 0.2
    a = ramp(TILE, v)
    a[44:47] = rgb("2a7f8c")
    a[44] = rgb("58b8c4")
    grime = np.clip(fractal(210) * 2.2 - 1.3, 0, 1)[..., None]
    return a * (1 - grime * 0.5) + rgb("3a3020") * grime * 0.5


def wall_lab_dark():
    """Heavy panels with a strip of cold light."""
    v = 0.34 + (noise(221, 16) - 0.5) * 0.08
    for x0 in (0, 32):
        bevel(v, x0, 0, x0 + 32, 22)
        bevel(v, x0, 30, x0 + 32, 64)
        for x, y in ((3, 3), (27, 3), (3, 34), (27, 34), (3, 58), (27, 58)):
            rivet(v, x0 + x, y)
        v[40:54, x0 + 8:x0 + 24] -= 0.12
    v -= streaks(222, 8, (30, 50), (6, 20)) * 0.12
    a = ramp(["0a0d11", "1a242b", "34454e", "5d727a", "93a6aa"], v)
    a[22:30] = rgb("0b1216")
    a[24:28] = rgb("6fe6f0")
    a[25:27] = rgb("d8ffff")
    a[22:30, 30:34] = rgb("0b1216")
    return a


def wall_cryo():
    """Tanks with somebody in them: one is 1 m wide, 2 m tall."""
    a = wall_lab_dark() * 0.45
    y, x = np.mgrid[0:N, 0:32]
    for x0, seed in ((0, 1), (32, 2)):
        t = (x - 15.5) / 12
        glass = (np.abs(t) < 1) & (y > 7) & (y < 57)
        shine = np.clip(1.05 - np.abs(t + 0.35) * 0.9, 0.2, 1.1)
        fog = 0.7 + 0.5 * fractal(230 + seed)[:, :32] + 0.15 * np.sin(y * 0.25)
        body = ramp(["062028", "0f4a58", "2a94a4", "86e4ea"], np.clip(shine * fog * 0.72, 0, 1))
        bend = np.sin(y * 0.13 + seed) * 1.6  # the one inside hangs a little crooked
        who = (np.hypot((x - 15.5 - bend) / 3.6, (y - 18) / 4.6) < 1) | (np.hypot((x - 15.5 - bend) / 5.6, (y - 31) / 9.5) < 1) \
            | ((np.abs(np.abs(x - 15.5 - bend) - 2.6) < 1.7) & (y > 36) & (y < 51)) | ((np.abs(np.abs(x - 15.5 - bend) - 6.4) < 1.2) & (y > 25) & (y < 41 + seed * 2))
        body = np.where(who[..., None], body * 0.34, body)
        a[:, x0:x0 + 32] = np.where(glass[..., None], body, a[:, x0:x0 + 32])
        for top, bottom in ((0, 8), (56, 64)):
            a[top:bottom, x0 + 2:x0 + 30] = ramp(["12181c", "4a565c", "9aa8aa"], np.interp(np.arange(28) / 28, [0, 0.3, 1], [0.5, 1, 0.1]))[None] * np.linspace(1.1, 0.7, bottom - top)[:, None, None]
        for k in (9, 14, 21):
            yy, xx = (k * 13 + seed * 17) % 44 + 9, x0 + 8 + (k * 5 + seed * 3) % 16
            a[yy:yy + 2, xx:xx + 2] = rgb("c8ffff")
    return np.clip(a, 0, 255)


def wall_rack():
    """Machines that still count something."""
    a = wall_lab_dark() * 0.4
    r = rng(241)
    for x0 in (0, 32):
        a[2:62, x0 + 2:x0 + 30] = rgb("10151a")
        for y in range(4, 60, 7):
            a[y:y + 6, x0 + 4:x0 + 28] = rgb("232d34")
            a[y, x0 + 4:x0 + 28] = rgb("41525c")
            a[y + 3, x0 + 12:x0 + 26:2] = rgb("0a0e12")
            for k in range(3):
                c = ("3cf0b0", "3cf0b0", "ffb02e", "ff4a2a", "16323a")[int(r.integers(5))]
                a[y + 2:y + 4, x0 + 5 + k * 2] = rgb(c)
    return a


def wall_switch(on=False):
    """A lever box, one to the metre, seen once on the wall."""
    a = wall_metal() * 0.75
    lamp, dim = ("7dffb0", "1c5a3a") if on else ("ff4a2a", "5a1c12")
    for x0 in (0, 32):
        a[18:50, x0 + 6:x0 + 26] = rgb("d79a1e") * 0.9
        a[18, x0 + 6:x0 + 26] = rgb("ffd27a")
        a[49, x0 + 6:x0 + 26] = rgb("5a3c08")
        a[21:47, x0 + 9:x0 + 23] = rgb("15181a")
        a[23:27, x0 + 11:x0 + 21] = rgb(dim)
        a[24:26, x0 + 12:x0 + 20] = rgb(lamp)
        a[30:45, x0 + 14:x0 + 18] = rgb("2c3438")
        y = 39 if on else 29
        a[y:y + 5, x0 + 11:x0 + 21] = rgb("c8d2d2")
        a[y + 4, x0 + 11:x0 + 21] = rgb("5d6a6c")
    return np.clip(a, 0, 255)


def wall_switch_on():
    return wall_switch(True)


# ---------- walls of the foundry ----------

def wall_basalt():
    """Rough dark stone; the heat shines through the cracks."""
    f = fractal(301)
    v = 0.36 + (f - 0.5) * 0.7 + (noise(304, 16) - 0.5) * 0.2
    a = ramp(["0b0809", "1f1718", "3b2d2b", "5c4740", "856a5c"], v)
    crack = np.abs(noise(307, 4) - 0.5) + np.abs(noise(308, 8) - 0.5) * 0.35
    hot = np.clip(1 - crack * 13, 0, 1)
    warm = np.clip(1 - crack * 5, 0, 1)[..., None]
    a = a * (1 - warm * 0.4) + rgb("5a1c08") * warm * 0.4
    for k, c in ((0.25, "a8340c"), (0.5, "f07a18"), (0.8, "ffd35c")):
        a[hot > k] = rgb(c)
    return a


def wall_furnace():
    """Sooty bricks round a grate with fire behind it."""
    v = 0.4 + (fractal(321) - 0.5) * 0.35
    for row in range(8):
        y = row * 8
        v[y] -= 0.22
        for k in range(4):
            x = (k * 16 + (0 if row % 2 else 8)) % N
            v[y:y + 8, x] -= 0.2
            v[y + 1:y + 7, (x + 1) % N] += 0.08
    a = ramp(["0f0a09", "2e1c17", "5a3424", "8a5236", "b87a50"], v)
    y, x = np.mgrid[0:32, 0:40]
    fire = np.clip(0.35 + fractal(325)[:32, :40] * 0.5 + y / 70 - np.abs(x - 19.5) / 60, 0, 1)
    a[18:50, 12:52] = ramp(["7e1c08", "d8480f", "ff9020", "ffe27a"], fire)
    a[18:50, 12:52][:, ::8] = rgb("191415")
    a[18:50, 12:52][:, 1::8] = rgb("3c302c")
    for y0 in (15, 50):
        a[y0:y0 + 4, 9:55] = rgb("4c4442")
        a[y0, 9:55] = rgb("8a7c74")
        a[y0 + 3, 9:55] = rgb("1c1716")
    for x0 in (9, 52):
        a[19:50, x0:x0 + 3] = rgb("3a3230")
    return a


def wall_girder():
    """Black iron beams."""
    v = 0.3 + (noise(331, 16) - 0.5) * 0.14
    for x0 in (0, 32):
        bevel(v, x0, 0, x0 + 8, 64, 0.2, 0.2)
        bevel(v, x0 + 24, 0, x0 + 32, 64, 0.2, 0.2)
        for y in range(4, 64, 12):
            rivet(v, x0 + 3, y)
            rivet(v, x0 + 27, y)
        for k in range(64):
            c = x0 + 8 + (k if k < 32 else 63 - k) // 2
            v[k, c:c + 3] += 0.18
            v[k, min(c + 3, 63)] -= 0.16
    a = ramp(["0a0808", "211b1a", "443834", "6e5c52", "a08a78"], v)
    rust = np.clip(fractal(335) * 2.2 - 1.15, 0, 1)[..., None]
    return a * (1 - rust * 0.6) + rgb("7a3210") * rust * 0.6


# ---------- the plateau: open air ----------

def wall_rock():
    """Layers of red stone, worn by the wind."""
    y, x = np.mgrid[0:N, 0:N]
    bend = (fractal(501) - 0.5) * 16
    layers = noise(505, 16)[(y + bend).astype(int) % N, 3]
    v = 0.36 + (layers - 0.5) * 0.42 + (fractal(509) - 0.5) * 0.4 + (noise(513, 32) - 0.5) * 0.16
    lip = layers - np.roll(layers, 1, axis=0)
    v += np.clip(lip * 3, -0.2, 0.14)
    split = np.abs(noise(517, 4) - 0.5) + np.abs(noise(518, 16) - 0.5) * 0.3
    v -= np.clip(0.07 - split, 0, 1) * 4
    return ramp(["140b0b", "35201c", "5e382c", "8a5640", "b27c5c", "d0a27c"], v)


def floor_sand():
    y, x = np.mgrid[0:N, 0:N]
    wave_ = np.sin(2 * np.pi * (y * 6 / N + 0.9 * noise(521, 4) + x / N))
    v = 0.44 + wave_ * 0.07 + (fractal(525) - 0.5) * 0.3 + (noise(529, 32) - 0.5) * 0.14
    r = rng(530)
    for _ in range(26):
        px, py = r.integers(0, N, 2)
        v[py, px] += 0.22
        v[(py + 1) % N, px] -= 0.25
    return ramp(["1e1210", "42291f", "6a4531", "8f6446", "b28860"], v)


def wall_bunker():
    """Poured concrete: seams of the boards, bolts, water stains."""
    v = 0.5 + (fractal(541) - 0.5) * 0.28
    for y in range(0, N, 16):
        v[y] -= 0.16
        v[y + 1] += 0.06
    for y in (0, 32):
        bevel(v, 0, y, N, y + 32, 0.1, 0.2)
        for x in (6, 26, 38, 58):
            for dy in (7, 24):
                v[y + dy:y + dy + 2, x:x + 2] -= 0.3
    v[:, 32] -= 0.2
    stain = np.clip(noise(545, 16)[5][None, :] * 1.6 - 0.75, 0, 1) * np.linspace(0.2, 1, N)[:, None]
    a = ramp(["121212", "33312f", "5a5651", "827c74", "aaa296"], v - stain * 0.24)
    a[44:48] = a[44:48] * 0.35 + rgb("b07a1c") * 0.65 * (0.6 + 0.4 * fractal(549)[44:48, :, None])
    return a


def sky():
    """Storm clouds, 512 x 128, seamless from side to side; goes twice round the horizon."""
    def wide(seed, cells, rows):
        g = rng(seed).random((rows + 1, cells))
        u, w = np.arange(512) * cells / 512, np.arange(128) * rows / 128
        i, f, j, k = u.astype(int), u % 1, w.astype(int), (w % 1)[:, None]
        f, k = f * f * (3 - 2 * f), k * k * (3 - 2 * k)
        row = g[:, i] * (1 - f) + g[:, (i + 1) % cells] * f
        return row[j] * (1 - k) + row[j + 1] * k
    n = 0.5 * wide(601, 6, 6) + 0.28 * wide(602, 14, 12) + 0.14 * wide(603, 32, 26) + 0.08 * wide(604, 80, 60)
    y = np.linspace(0, 1, 128)[:, None]
    n = np.clip((n - 0.5) * 2.3 + 0.5, 0, 1)
    base = ramp(["1a1020", "38202a", "6e3030", "b4502c", "f08a3c", "ffc870"], np.repeat(y ** 1.25, 512, 1))
    dark = ramp(["0a080e", "160f17", "2a161c", "4a2422", "74382a"], np.repeat(y ** 1.3, 512, 1))
    k = np.clip(n * 2.4 - 0.75, 0, 1)[..., None]
    return base * (1 - k) + dark * k + (np.clip(n - 0.62, 0, 1) * 60)[..., None] * rgb("8a5a5a") / 255


def ridge():
    """What stands on the horizon: two rows of mountains and the towers of the sector; clear above."""
    a = np.zeros((128, 512, 4), "uint8")
    x = np.arange(512)
    for seed, base, tall, color in ((611, 108, 24, "38191a"), (612, 116, 17, "1a0c0f")):
        r = rng(seed)
        line = sum(np.sin(2 * np.pi * x * k / 512 + r.uniform(0, 6.3)) * r.uniform(0.4, 1) / k ** 0.8 for k in (3, 5, 9, 14, 23, 41))
        line = base - tall * (np.clip(line / 2.2, -1, 1) * 0.5 + 0.5)
        for i in x:
            a[int(line[i]):, i, :3] = rgb(color)
            a[int(line[i]):, i, 3] = 255
            if seed == 611:
                a[int(line[i]):int(line[i]) + 1, i, :3] = rgb("6a2f26")
    for at, wide, top in ((70, 9, 62), (82, 5, 78), (300, 13, 70), (318, 4, 54), (326, 7, 84)):
        a[top:, at:at + wide, :3] = rgb("0e0709")
        a[top:, at:at + wide, 3] = 255
        a[top:top + 1, at:at + wide, :3] = rgb("4a2220")
        a[top + 3:top + 4, at + wide // 2, :3] = rgb("ff4a2a")
        for y in range(top + 8, 104, 6):
            if (y * 7 + at) % 5 < 3:
                a[y, at + 1 + (y + at) % max(1, wide - 2), :3] = rgb("e8a040")
    return Image.fromarray(a)


# ---------- floors and ceilings ----------

def floor_slab():
    v = 0.36 + (fractal(101) - 0.5) * 0.36
    for x in (0, 32):
        for y in (0, 32):
            v[y:y + 32, x:x + 32] += rng(x + y * 3 + 1).uniform(-0.05, 0.05)
            bevel(v, x, y, x + 32, y + 32, 0.1, 0.2)
    crack = rng(104)
    x, y = 8.0, 20.0
    for _ in range(46):
        v[int(y) % N, int(x) % N] -= 0.24
        x, y = x + crack.uniform(0.2, 1.2), y + crack.uniform(-0.9, 1.1)
    return ramp(["100e0f", "272324", "453f3c", "6a6158", "8f8474"], v)


def floor_grate():
    a = np.tile(rgb("08090a"), (N, N, 1)) * (0.6 + noise(111, 8)[..., None])
    for k in range(0, N, 8):
        a[k:k + 3] = rgb("4a5357")
        a[k] = rgb("7c888a")
        a[k + 2] = rgb("23292c")
    for k in range(0, N, 16):
        a[:, k:k + 2] = rgb("5a6468")
        a[:, k + 2] = a[:, k + 2] * 0.5
    return a * (0.8 + 0.35 * fractal(113)[..., None])


def floor_lift():
    v = 0.42 + (noise(121, 16) - 0.5) * 0.1
    y, x = np.mgrid[0:N, 0:N]
    stud = ((x % 8 < 4) & ((y - x) % 8 == 0)) | ((x % 8 >= 4) & ((y + x) % 8 == 0))
    v[stud] += 0.2
    return ramp(["101214", "2b3134", "4c5558", "7a8586"], v)


def floor_tile():
    v = 0.56 + (fractal(401) - 0.5) * 0.2
    for x in range(0, N, 16):
        for y in range(0, N, 16):
            v[y:y + 16, x:x + 16] += -0.16 if (x + y) // 16 % 2 else 0.02
            bevel(v, x, y, x + 16, y + 16, 0.06, 0.14)
    stain = np.clip(fractal(405) * 2.4 - 1.35, 0, 1)[..., None]
    a = ramp(["12171a", "364046", "647378", "93a2a4", "c4d0ce"], v)
    return a * (1 - stain * 0.6) + rgb("2c1a16") * stain * 0.6


def floor_iron():
    """Cast plates with a raised edge, scorched."""
    v = 0.3 + (fractal(411) - 0.5) * 0.34
    for x in (0, 32):
        for y in (0, 32):
            bevel(v, x, y, x + 32, y + 32, 0.16, 0.2)
            v[y + 8:y + 24, x + 8:x + 24] -= 0.05
            for a, b in ((4, 4), (26, 4), (4, 26), (26, 26)):
                rivet(v, x + a, y + b)
    return ramp(["0c0909", "251c1a", "463732", "6d584c", "97806c"], v)


def ceil_lab():
    v = 0.4 + (noise(421, 16) - 0.5) * 0.06
    for x in (0, 32):
        for y in (0, 32):
            bevel(v, x, y, x + 32, y + 32, 0.08, 0.2)
    v[4:28:4, 36:60] -= 0.2
    return ramp(["10151a", "2c373d", "55646a", "84949a"], v)


def ceil_lab_lamp():
    a = ceil_lab()
    for y in (8, 40):
        a[y:y + 16, 4:60] = rgb("1c262c")
        a[y + 2:y + 14, 6:58] = rgb("a8f0f6")
        a[y + 5:y + 11, 8:56] = rgb("f0ffff")
    return a


def coolant():
    f = fractal(431)
    a = ramp(["04222e", "0a4a5c", "1a8498", "52cdd8", "c4ffff"], (0.5 + 0.5 * np.sin(f * 14)) * 0.85)
    for x, y, s in ((10, 40, 3), (34, 12, 2), (50, 48, 4)):
        yy, xx = np.mgrid[0:N, 0:N]
        a[np.abs(np.hypot(xx - x, yy - y) - s) < 0.8] = rgb("d8ffff")
    return a


def slag():
    """Molten metal with a crust that keeps breaking."""
    f = 0.6 * noise(441, 4) + 0.4 * noise(442, 8)
    v = np.abs(np.sin(f * 11))
    a = ramp(["fff0a0", "ffb02e", "f0660f", "9c2a08", "3a1410", "241010"], v * 1.05)
    return a


def ceil_panel():
    v = 0.26 + (fractal(131) - 0.5) * 0.18
    for x in (0, 32):
        bevel(v, x, 0, x + 32, 64, 0.08, 0.16)
        rivet(v, x + 3, 4)
        rivet(v, x + 27, 58)
    return ramp(["0b0b0d", "1d1d20", "343437", "525253"], v + 0.06)


def ceil_lamp():
    a = ceil_panel()
    for x in (4, 36):
        a[6:58, x:x + 24] = rgb("17181a")
        for k in (4, 14):
            tube = np.interp(np.arange(6), [0, 2, 3, 5], [0.62, 1, 1, 0.62])[None, :, None]
            a[9:55, x + k:x + k + 6] = rgb("fff3cf") * tube
        a[30:33, x:x + 24] = rgb("2a2c2e")
    return a


def acid():
    f = fractal(141)
    v = 0.5 + 0.5 * np.sin(f * 16)
    a = ramp(["0c2a08", "1c5a0e", "3f9a16", "8fdc2c", "d8ff7a"], v * 0.85)
    for x, y, s in ((12, 14, 3), (44, 30, 4), (24, 50, 2), (54, 56, 3)):
        yy, xx = np.mgrid[0:N, 0:N]
        d = np.hypot(xx - x, yy - y)
        a[np.abs(d - s) < 0.8] = rgb("e6ff9c")
        a[d < s - 0.8] = rgb("2a7010")
    return a


TEXTURES = {f.__name__: f for f in (wall_block, wall_metal, wall_tech, wall_pipes, wall_hazard, wall_door, wall_door_red, wall_door_blue, crate, exit_pad, riser,
                                    lift_side, floor_slab, floor_grate, floor_lift, ceil_panel, ceil_lamp, acid,
                                    wall_lab, wall_lab_dark, wall_cryo, wall_rack, wall_switch, wall_switch_on, wall_basalt, wall_furnace, wall_girder,
                                    wall_rock, wall_bunker, floor_sand, sky, floor_tile, floor_iron, ceil_lab, ceil_lab_lamp, coolant, slag)}


# ---------- sprites ----------

def outline(img, color=(8, 7, 9, 255)):
    a = np.array(img)
    solid = a[..., 3] > 0
    grow = np.zeros_like(solid)
    grow[1:] |= solid[:-1]
    grow[:-1] |= solid[1:]
    grow[:, 1:] |= solid[:, :-1]
    grow[:, :-1] |= solid[:, 1:]
    a[grow & ~solid] = color
    return Image.fromarray(a)


def shade_columns(d, x0, x1, y0, y1, color, light=0.32, gain=1.0):
    """An upright cylinder."""
    c = rgb(color)
    for x in range(x0, x1):
        t = (x - x0 + 0.5) / (x1 - x0)
        k = np.clip(1.25 - abs(t - light) * 1.9, 0.22, 1.25) * gain
        k = round(k * 6) / 6
        d.line([(x, y0), (x, y1 - 1)], fill=tuple(int(min(255, v * k)) for v in c) + (255,))


def canister(glow=1.0):
    """The energy cell that blows up: a glass core between steel caps."""
    img = Image.new("RGBA", (32, 48))
    d = ImageDraw.Draw(img)
    shade_columns(d, 5, 27, 4, 12, "6d757a")
    shade_columns(d, 8, 24, 1, 4, "8b9498")
    shade_columns(d, 7, 25, 12, 36, "1f9fb0", 0.4, glow)
    for x in (7, 15, 24):
        d.line([(x, 12), (x, 35)], fill=(38, 46, 50, 255))
    d.rectangle([12, 18, 13, 31], fill=(190, 255, 250, 255))
    d.rectangle([19, 15, 20, 24], fill=(120, 235, 235, 255))
    shade_columns(d, 5, 27, 36, 46, "6d757a")
    for k in range(5, 27):
        if (k // 3) % 2:
            d.line([(k, 39), (k, 42)], fill=(205, 140, 26, 255))
    d.line([(5, 11), (26, 11)], fill=(22, 25, 28, 255))
    d.line([(5, 36), (26, 36)], fill=(22, 25, 28, 255))
    return outline(img)


def sheet(frames):
    w, h = frames[0].size
    out = Image.new("RGBA", (w * len(frames), h))
    for i, f in enumerate(frames):
        out.paste(f, (i * w, 0))
    return out


def blob(size, radius, seed, colors, hole=0.0, rough=0.35):
    """A ragged ball of fire or smoke: colours from the middle out."""
    y, x = np.mgrid[0:size, 0:size] - size / 2 + 0.5
    ang, dist = np.arctan2(y, x), np.hypot(x, y)
    r = rng(seed)
    edge = sum(r.uniform(0.3, 1) * np.sin(ang * k + r.uniform(0, 6.3)) / k ** 0.6 for k in (3, 5, 8, 13))
    rim = radius * (1 + rough * edge / 3)
    n = noise(seed, 8, size) * 0.7 + noise(seed + 1, 16, size) * 0.3
    v = dist / np.maximum(rim, 0.1) + (n - 0.5) * 0.55
    a = np.zeros((size, size, 4), "uint8")
    k = np.clip((v * len(colors)).astype(int), 0, len(colors) - 1)
    a[..., :3] = np.array([rgb(c) for c in colors])[k]
    a[..., 3] = np.where((v < 1) & (dist < rim) & (n + dist / max(radius, 1) * 0.3 > hole), 255, 0)
    return Image.fromarray(a)


def explosion():
    hot = ["fffbe0", "ffe27a", "ffb02e", "f06a14", "a32c0c"]
    mid = ["ffd35c", "ff9020", "d8480f", "7e2410", "3a1a16"]
    cold = ["c24a12", "6e2a16", "3c2a28", "2a2426", "1c1a1c"]
    return sheet([blob(64, 12, 1, hot), blob(64, 23, 2, hot), blob(64, 29, 3, mid), blob(64, 30, 4, mid, 0.34),
                  blob(64, 30, 5, cold, 0.5), blob(64, 29, 6, cold, 0.68)])


def puff():
    return sheet([blob(16, 4, 11, ["fff6c8", "ffc04a", "c86a1c"]), blob(16, 5.5, 12, ["b8aea2", "8a8078", "5c544f"]),
                  blob(16, 6.5, 13, ["8a8078", "6a625c", "4a4440"], 0.4), blob(16, 7, 14, ["6a625c", "4a4440"], 0.6)])


def smoke():
    """Four clouds in grey, half transparent in steps, lighter on their upper left."""
    n = 64
    y, x = (np.mgrid[0:n, 0:n] - n / 2 + 0.5) / (n / 2)
    clouds = []
    for seed in (81, 84, 87, 90):
        f = 0.55 * noise(seed, 4, n) + 0.3 * noise(seed + 1, 8, n) + 0.15 * noise(seed + 2, 16, n)
        thick = np.clip(1.0 - np.hypot(x, y) * 1.02, 0, 1) ** 0.75 * np.clip((f - 0.27) * 2.6, 0, 1)
        light = np.clip(0.72 + (f - np.roll(f, (3, 3), (0, 1))) * 3.2 - y * 0.12 - x * 0.06, 0.45, 1)
        a = np.zeros((n, n, 4), "uint8")
        a[..., :3] = (np.round(light * 9) / 9 * 255)[..., None]
        a[..., 3] = np.round(thick * 7) / 7 * 255
        clouds.append(Image.fromarray(a))
    return sheet(clouds)


def fireball():
    """What the warden throws."""
    return sheet([blob(24, r, s, ["fffbe0", "ffe27a", "ffb02e", "f06a14", "a32c0c"], rough=0.5) for r, s in ((8.5, 21), (9.5, 22))])


def litter():
    """Marks and pieces, 16 cells of 32 pixels = 1 m; the order is that of scripts/world/litter.gd."""
    def fade(img, k):
        a = np.array(img)
        a[..., 3] = (a[..., 3] * k).astype("uint8")
        return Image.fromarray(a)

    def cell(pic):
        out = Image.new("RGBA", (32, 32))
        out.paste(pic, ((32 - pic.width) // 2, (32 - pic.height) // 2))
        return out

    def hole(seed):
        img = blob(12, 3.6, seed, ["0a090a", "0f0d0e", "2a2726", "57514c"], rough=0.8)
        return cell(img)

    blood = ["7a0f0c", "680c0a", "520908", "3c0606"]

    def splat(seed):
        img = blob(32, 8, seed, blood, rough=1.0)
        d, r = ImageDraw.Draw(img), rng(seed + 90)
        for _ in range(16):
            a, far = r.uniform(0, 6.3), r.uniform(6, 14.5)
            x, y, s = 16 + np.cos(a) * far, 16 + np.sin(a) * far, int(r.integers(0, 3 if far < 11 else 2))
            d.rectangle([x, y, x + s, y + s], fill=tuple(int(v) for v in rgb(blood[int(r.integers(1, 4))])) + (255,))
        return img

    def shadow():
        y, x = np.mgrid[0:32, 0:32] - 15.5
        v = np.clip(1.25 - np.hypot(x, y) / 12.5, 0, 0.75)
        a = np.zeros((32, 32, 4), "uint8")
        a[..., 3] = np.round(v * 6) / 6 * 200
        return Image.fromarray(a)

    def small(rows, colors):
        img = Image.new("RGBA", (len(rows[0]), len(rows)))
        for y, row in enumerate(rows):
            for x, ch in enumerate(row):
                if ch != ".":
                    img.putpixel((x, y), tuple(int(v) for v in rgb(colors[int(ch)])) + (255,))
        return cell(img)

    meat = ["2a0605", "6e100c", "a3241a", "cf5a44"]
    cells = [hole(41), hole(42), splat(51), splat(52), splat(53), blob(32, 14, 54, ["5e0b09", "560a08", "470807", "360605"], rough=0.5),
             fade(blob(32, 14.5, 61, ["060505", "0b0909", "121010", "1a1716"], rough=0.7), 0.72), shadow(),
             small(["12", "01"], ["7a5418", "c8942a", "f6d678"]), small(["22", "22", "01"], ["7a5418", "c8942a", "b3281a"]),
             small([".11.", "1231", "0221", ".00."], meat), small([".1.", "121", "022", ".00"], meat),
             small(["11..", ".12.", "..11"], ["6a6050", "b8ad96", "e6dcc4"]), small(["11", "11"], ["ff9020", "ffd35c"]),
             small(["10", ".1"], ["3a3a3c", "77787c"]), small(["1", "0"], ["520908", "8a120e"])]
    out = Image.new("RGBA", (256, 64))
    for i, c in enumerate(cells):
        out.paste(c, (i % 8 * 32, i // 8 * 32))
    return out


SPRITES = {"litter": litter, "ridge": ridge, "fireball": fireball, "canister": lambda: sheet([canister(1.0), canister(1.3)]), "explosion": explosion, "puff": puff,
           "smoke": smoke}


def main(names):
    for name, f in TEXTURES.items():
        if not names or name in names:
            save(f(), f"textures/{name}.png", 10 if name in ("ceil_lamp", "acid", "ceil_lab_lamp", "coolant", "slag") else 14)
    for group, folder in ((SPRITES, "sprites"),):
        for name, f in group.items():
            if not names or name in names:
                (ROOT / folder).mkdir(parents=True, exist_ok=True)
                f().save(ROOT / folder / f"{name}.png")


if __name__ == "__main__":
    main(sys.argv[1:])
