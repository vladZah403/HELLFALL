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


def wall_door():
    v = 0.4 + (noise(81, 16) - 0.5) * 0.08
    for y0 in (0, 22, 44):
        bevel(v, 2, y0, 62, min(y0 + 20, 64), 0.18, 0.26)
    v[:, :2] -= 0.25
    v[:, 62:] -= 0.25
    a = ramp(["0e0c0d", "2a2122", "51393a", "7c5650", "a98677"], v)
    a[27:37, 6:58] = hazard()[27:37, 6:58]
    a[8:14, 26:38] = rgb("b3211a")
    a[9:11, 27:33] = rgb("ff6a45")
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


TEXTURES = {f.__name__: f for f in (wall_block, wall_metal, wall_tech, wall_pipes, wall_hazard, wall_door, riser,
                                    lift_side, floor_slab, floor_grate, floor_lift, ceil_panel, ceil_lamp, acid)}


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


SPRITES = {"canister": lambda: sheet([canister(1.0), canister(1.3)]), "explosion": explosion, "puff": puff}


# ---------- the pistol in hand: 112x96, the muzzle up, the player's glove below ----------

def poly(d, pts, color):
    d.polygon(pts, fill=tuple(int(v) for v in rgb(color)) + (255,))


def pistol(flash=0, kick=0):
    img = Image.new("RGBA", (112, 112))
    d = ImageDraw.Draw(img)
    y = kick
    if flash:
        fire = blob(48, 15 if flash == 1 else 10, 20 + flash, ["ffffff", "fff2a8", "ffc23c", "f07a18"], 0, 0.9)
        img.alpha_composite(fire, (32, 2 + y))
    # sleeve and glove
    poly(d, [(60, 112), (64, 92 + y), (86, 88 + y), (104, 112)], "3a3f36")
    poly(d, [(70, 112), (73, 93 + y), (86, 90 + y), (97, 112)], "4d5447")
    poly(d, [(44, 80 + y), (50, 70 + y), (70, 70 + y), (80, 80 + y), (86, 96 + y), (70, 104 + y), (50, 104 + y), (42, 94 + y)], "3b2b22")
    for i in range(4):  # fingers round the grip
        fy = 74 + i * 7 + y
        poly(d, [(41 + i // 2, fy), (58, fy - 2), (60, fy + 3), (43 + i // 2, fy + 6)], "5c4433")
        d.line([(42 + i // 2, fy + 6), (59, fy + 4)], fill=(28, 19, 15, 255))
        d.line([(43 + i // 2, fy), (56, fy - 1)], fill=(124, 94, 70, 255))
    poly(d, [(66, 72 + y), (76, 74 + y), (84, 88 + y), (74, 94 + y), (64, 84 + y)], "6b5040")
    d.line([(67, 73 + y), (76, 75 + y), (83, 87 + y)], fill=(134, 102, 78, 255))
    # the slide: far end narrow, near end wide; lit top, dark sides
    poly(d, [(50, 28 + y), (62, 28 + y), (69, 64 + y), (43, 64 + y)], "2c3237")
    poly(d, [(52, 28 + y), (60, 28 + y), (64, 62 + y), (48, 62 + y)], "565f66")
    poly(d, [(53, 28 + y), (56, 28 + y), (55, 62 + y), (50, 62 + y)], "7f8a90")
    for k in range(5):
        d.line([(48 - k // 2, 46 + k * 3 + y), (51 - k // 2, 46 + k * 3 + y)], fill=(20, 23, 26, 255))
        d.line([(62 + k // 2, 46 + k * 3 + y), (65 + k // 2, 46 + k * 3 + y)], fill=(20, 23, 26, 255))
    d.rectangle([51, 25 + y, 61, 29 + y], fill=(34, 39, 43, 255))
    d.rectangle([55, 21 + y, 57, 27 + y], fill=(232, 163, 37, 255))
    # the back plate, the rear sight and the charge light
    d.rectangle([43, 62 + y, 69, 80 + y], fill=(38, 44, 49, 255))
    d.rectangle([44, 63 + y, 68, 65 + y], fill=(112, 122, 128, 255))
    d.rectangle([43, 57 + y, 48, 63 + y], fill=(24, 28, 31, 255))
    d.rectangle([64, 57 + y, 69, 63 + y], fill=(24, 28, 31, 255))
    d.rectangle([44, 58 + y, 46, 59 + y], fill=(232, 163, 37, 255))
    d.rectangle([66, 58 + y, 68, 59 + y], fill=(232, 163, 37, 255))
    d.rectangle([49, 68 + y, 63, 77 + y], fill=(18, 21, 24, 255))
    d.rectangle([51, 70 + y, 61, 75 + y], fill=(24, 98, 108, 255))
    d.rectangle([51, 70 + y, (54 if flash else 61), 72 + y], fill=(96, 226, 226, 255))
    d.line([(43, 80 + y), (69, 80 + y)], fill=(16, 18, 20, 255))
    return outline(img)


WEAPONS = {"pistol": lambda: sheet([pistol(), pistol(1, 5), pistol(2, 9), pistol(0, 4)])}


def main(names):
    for name, f in TEXTURES.items():
        if not names or name in names:
            save(f(), f"textures/{name}.png", 10 if name in ("ceil_lamp", "acid") else 14)
    for group, folder in ((SPRITES, "sprites"), (WEAPONS, "weapons")):
        for name, f in group.items():
            if not names or name in names:
                (ROOT / folder).mkdir(parents=True, exist_ok=True)
                f().save(ROOT / folder / f"{name}.png")


if __name__ == "__main__":
    main(sys.argv[1:])
