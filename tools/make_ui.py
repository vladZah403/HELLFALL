"""Draws what the panel and the menu are made of: the soldier's face, the steel
panel, the name of the game and the picture behind the menu.
    python tools/make_ui.py [panel logo splash]
The weapon icons are made by make_guns.py.
"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import figures  # noqa: E402
import make_arms as arms  # noqa: E402
from bones import unit  # noqa: E402
from clay import Clay, turn  # noqa: E402
from make_art import crunch, outline, ramp, rng  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent / "assets"
# ---------- the panel ----------

def steel(w, h, seed):
    r = rng(seed)
    v = np.full((h, w), 0.36)
    v += np.repeat(r.random((h, 1)) - 0.5, w, 1) * 0.05 + (r.random((h, w)) - 0.5) * 0.06
    for _ in range(w // 9):  # scratches
        x, y, n = r.integers(0, w - 14), r.integers(3, h - 3), r.integers(4, 14)
        for i in range(n):
            v[min(h - 1, y + i // 3), x + i] += 0.12
    v += np.linspace(0.12, -0.14, h)[:, None]
    v[0:2] += 0.34
    v[2:4] -= 0.3
    v[-2:] -= 0.2
    return v


GILT = ["1c0f05", "4a2a0e", "8a5a20", "c98f38", "f2cf7c", "fff3c4"]
IRON = ["060708", "14181b", "262d31", "3e484d", "66737a", "9fadb2"]
PLATE = (136, 46)


def plate(right):
    """Dark steel with cut corners, a gilt edge, two sunk fields and rivets."""
    w, h = PLATE
    yy, xx = np.mgrid[0:h, 0:w]
    if right:
        xx = w - 1 - xx
    cut = np.minimum.reduce([xx + yy - 3, (w - 1 - xx) + yy - 11, xx + (h - 1 - yy) - 3, (w - 1 - xx) + (h - 1 - yy) - 3, xx, yy, w - 1 - xx, h - 1 - yy])  # how far inside the edge
    v = steel(w, h, 21 + right) * 0.8
    rgb = ramp(IRON, v)
    lit = np.clip(0.75 - yy / h * 0.5 + (xx < 40) * 0.12, 0, 1)
    gilt = ramp(GILT, lit + (rng(4).random((h, w)) - 0.5) * 0.12)
    rgb[cut == 1] = gilt[cut == 1]
    rgb[cut == 0] = (8, 7, 6)
    rgb[cut == 2] = ramp(IRON, np.full((h, w), 0.08))[cut == 2]
    fields = [(7, 7, 73, 25), (78, 7, 129, 25), (7, 27, 129, 40)] if not right else [(5, 6, 72, 29), (73, 6, 130, 25), (7, 30, 129, 41)]
    true_x = np.mgrid[0:h, 0:w][1]
    for x0, y0, x1, y1 in fields:
        inside = (true_x >= x0) & (true_x < x1) & (yy >= y0) & (yy < y1)
        rgb[inside] = np.stack([9 + 4 * (yy % 2), 11 + 5 * (yy % 2), 13 + 5 * (yy % 2)], -1)[inside]
        rgb[inside & (yy == y0)] = (3, 3, 4)
        under = (true_x >= x0) & (true_x < x1) & (yy == y1)
        rgb[under] = (92, 104, 110)
    a = np.dstack([crunch(rgb, 7), np.where(cut >= 0, 255, 0)])
    a[(cut > 2), 3] = 238
    for x, y in ((4, 23), (131, 23), (75, 4), (75, 42)):
        a[y - 1:y + 1, x - 1:x + 1, :3] = (214, 160, 78)
        a[y, x, :3] = (74, 42, 14)
    return a.astype("uint8")


def frame():
    """A square of the same steel for the soldier's face."""
    w = PLATE[1]
    yy, xx = np.mgrid[0:w, 0:w]
    cut = np.minimum.reduce([xx + yy - 3, 2 * (w - 1) - xx - yy - 3, xx + (w - 1 - yy) - 3, (w - 1 - xx) + yy - 3, xx, yy, w - 1 - xx, w - 1 - yy])
    rgb = ramp(IRON, steel(w, w, 23) * 0.8)
    gilt = ramp(GILT, np.clip(0.8 - yy / w * 0.5, 0, 1) + (rng(5).random((w, w)) - 0.5) * 0.12)
    rgb[cut == 1] = gilt[cut == 1]
    rgb[cut == 0] = (8, 7, 6)
    rgb[cut == 2] = ramp(IRON, np.full((w, w), 0.08))[cut == 2]
    rgb[cut >= 4] = np.stack([9 + 4 * (yy % 2), 11 + 5 * (yy % 2), 13 + 5 * (yy % 2)], -1)[cut >= 4]
    return np.dstack([crunch(rgb, 7), np.where(cut >= 0, 255, 0)]).astype("uint8")


def gore_on(stage):
    """Blood that has run over the plate."""
    w, h = PLATE
    r = rng(40)
    a = np.zeros((h, w, 4))
    for n in range(5 + stage * 9):
        x, y, s = r.integers(4, w - 4), int(r.random() ** 2 * 30) + 2, r.random() * (1.5 + stage) + 1
        yy, xx = np.mgrid[0:h, 0:w]
        blot = np.hypot(xx - x, (yy - y) * 1.2) < s + 0.8 * np.sin(np.arctan2(yy - y, xx - x) * 5 + n)
        blot |= (abs(xx - x) < 1) & (yy >= y) & (yy < y + r.integers(3, 6 + stage * 7))
        tone = [(96, 8, 8), (132, 14, 10), (64, 4, 6)][n % 3]
        a[blot] = (*tone, 225)
        a[(np.hypot(xx - x + s * 0.4, yy - y + s * 0.4) < 0.9) & blot] = (222, 70, 48, 235)
    a[np.array(plate(0))[..., 3] == 0] = 0
    readable = [(7, 7, 73, 25), (78, 7, 129, 25), (7, 27, 129, 40)]
    for x0, y0, x1, y1 in readable:
        a[y0:y1, x0:x1, 3] *= 0.42
    return a.astype("uint8")


def digits():
    font = ImageFont.truetype(str(ROOT / "fonts/pressstart2p.ttf"), 8)
    out = np.zeros((16, 160, 4), "uint8")
    for i in range(10):
        small = Image.new("L", (8, 8))
        ImageDraw.Draw(small).text((0, 0), str(i), 255, font)
        m = np.array(small.resize((16, 16), 0)) > 128
        tone = np.repeat(np.linspace(1.0, 0.62, 16)[:, None], 16, 1)
        tone[1:][m[1:] & ~m[:-1]] = 1.0
        tone[:-1][m[:-1] & ~m[1:]] = 0.42
        shade = np.zeros_like(m)
        shade[1:, 1:] = m[:-1, :-1]
        x = i * 16
        out[:, x:x + 16][shade] = (6, 6, 8, 255)
        out[:, x:x + 16][m] = np.dstack([tone * 255] * 3 + [np.full((16, 16), 255)])[m]
    Image.fromarray(out, "RGBA").save(ROOT / "ui/digits.png")


SIGNS = [  # . nothing, # full, + dark, o light
    "............ ....####.... ....#oo#.... ....#o##.... .####o#####. .#oooo####+. .####o####+. .+++##+++++. ....####.... ....###+.... ....+++..... ............",
    ".....##..... ...##oo##... .##oo##oo##. .#o######o#. .#o######+#. .#o######+#. .##o####+##. ..#o####+#.. ..##o##+##.. ...##oo##... ....####.... .....##.....",
    "............ ............ ..###..###.. .#oo##oo##.. .o#..##..#o. .#...##...#. .#...##...#. .##.####.##. ..####..###. ...++....++. ............ ............",
    "...######... ..#oo####+.. ..#oo####+.. ..#oo####+.. ..#oo####+.. ..#oo####+.. ..#oo####+.. ..#oo####+.. ..+++++++++. ..#oooo###+. ..########+. ............",
    ".....##..... ....#oo#.... ...#oo##+... ...#oo##+... ...#oo##+... ...+++++++.. ...#oo##+... ...#oo##+... ...#oo##+... ...#oo##+... ...######+.. ............",
    "......###... .....#o#.... ....#o#..... ...#o#...... ..#oo####... ..#####oo#.. .....#o#.... ....#o#..... ...#o#...... ..#o#....... ..##........ ............",
    "....###..##. ....#+###.#. ...#####..#. ..#oo###+.#. .#oo####+#.. .#o##+###+.. .####+###+.. .+++++++++.. .####+###+.. ..###+##+... ...####+.... ............",
    ".....#...... .....##..... ....###..#.. ..#.####.#.. ..####o###.. .####oo###+. .###ooo###+. .###ooo##++. .+##oo###+.. ..+###o##+.. ...+++++.... ............",
]


def signs():
    out = np.zeros((12, 12 * len(SIGNS), 4), "uint8")
    for i, rows in enumerate(SIGNS):
        for y, row in enumerate(rows.split()):
            for x, c in enumerate(row):
                if c != ".":
                    g = {"#": 205, "+": 110, "o": 255}[c]
                    out[y, i * 12 + x] = (g, g, g, 255)
    Image.fromarray(out, "RGBA").save(ROOT / "ui/signs.png")


def drops():
    """Splashes on the glass before the eyes: a blot, spatter around it, a run downwards."""
    out = Image.new("RGBA", (64 * 6, 64))
    yy, xx = np.mgrid[0:64, 0:64].astype(float)
    for i in range(6):
        r = rng(70 + i)
        f = np.zeros((64, 64))
        spots = [(32, 26, 7 + r.random() * 5)] + [(32 + r.normal() * 12, 26 + r.normal() * 9, 0.8 + r.random() ** 2 * 4) for _ in range(20)]
        for x, y, s in spots:
            f = np.maximum(f, s - np.hypot(xx - x, yy - y) + 0.6 * np.sin(np.arctan2(yy - y, xx - x) * 6 + x))
            if s > 3:
                n = r.integers(8, 26)
                run = np.where((yy > y) & (yy < y + n), 1.4 - abs(xx - x - 0.8 * np.sin(yy * 0.4)), -9)
                f = np.maximum(f, np.maximum(run, 2.0 - np.hypot(xx - x, yy - y - n)))
        a = np.zeros((64, 64, 4), "uint8")
        a[f > 0] = (74, 4, 5, 215)
        a[f > 1.2] = (112, 8, 8, 228)
        a[f > 3.2] = (140, 14, 11, 236)
        light = (f > 1.4) & (np.roll(np.roll(f, 2, 0), 2, 1) < 1.2)
        a[light] = (206, 52, 38, 235)
        out.paste(Image.fromarray(a, "RGBA"), (i * 64, 0))
    out.save(ROOT / "ui/drops.png")


def panel():
    w, h = PLATE
    both = Image.new("RGBA", (w * 2, h * 4))
    for right in (0, 1):
        both.paste(Image.fromarray(plate(right), "RGBA"), (w * right, 0))
    for stage in (1, 2, 3):
        both.paste(Image.fromarray(gore_on(stage), "RGBA"), (0, h * stage))
    both.save(ROOT / "ui/plates.png")
    Image.fromarray(frame(), "RGBA").save(ROOT / "ui/frame.png")
    digits()
    signs()
    drops()
    for name, rim_tones, fill, glow in (("button", ("2a1c0a", "7a561e", "b98a38"), (15, 18, 21), 0), ("button_lit", ("5a2c08", "e0982c", "ffe08a"), (58, 24, 9), 46)):
        img = Image.new("RGBA", (96, 28), (0, 0, 0, 0))  # dark steel in a gilt rim with cut corners, like the plates; drawn in nine parts
        px, r = img.load(), np.random.default_rng(3)
        for y in range(28):
            for x in range(96):
                to = min(x, y, 95 - x, 27 - y)
                corner = min(min(x, 95 - x) + min(y, 27 - y) - 4, to)
                if corner < 0:
                    continue
                if corner == 0 or corner == 3:
                    c = (4, 5, 6)
                elif corner < 3:
                    h = rim_tones[2 if (corner == 1) == (y < 14) else 1]
                    c = [int(h[i:i + 2], 16) for i in (0, 2, 4)]
                else:
                    k = 1.25 - y / 28 * 0.6 + r.uniform(-0.05, 0.05) - 0.12 * (y % 2)
                    c = tuple(int(min(255, q * k + glow * max(0, 1 - abs(y - 14) / 14) * (0.8, 0.35, 0.08)[n])) for n, q in enumerate(fill))
                px[x, y] = (*(int(q) for q in c), 255)
        img.save(ROOT / f"ui/{name}.png")


def logo():
    font = ImageFont.truetype(str(ROOT / "fonts/pressstart2p.ttf"), 8)
    small = Image.new("L", (64, 8))
    ImageDraw.Draw(small).text((0, 0), "HELLFALL", 255, font)
    k = 6
    big = np.array(small.resize((64 * k, 8 * k), 0)) > 128
    pad = 14
    m = np.pad(big, ((pad, pad + 14), (pad, pad)))
    h, w = m.shape
    r = rng(3)
    # the letters drip and are chipped
    for x in range(w):
        col = np.flatnonzero(m[:, x])
        if len(col) and x % 3 == 0 and r.random() < 0.5:
            n = int(r.random() ** 2 * 15)
            m[col[-1]:col[-1] + n, x:x + 2 + (n < 5)] = True
    for _ in range(110):
        y, x = r.integers(pad, h - pad), r.integers(pad, w - pad)
        if m[y, x] and not m[max(0, y - 3):y + 4, max(0, x - 3):x + 4].all():
            m[y:y + 2, x:x + 2] = False
    mask = Image.fromarray((m * 255).astype("uint8"))
    near = np.array(mask.filter(ImageFilter.GaussianBlur(1.6)), float) / 255
    gy, gx = np.gradient(near)
    yy, xx = np.mgrid[0:h, 0:w]
    down = np.clip((yy - pad) / (8 * k), 0, 1)
    v = 0.86 - 0.62 * down - 2.0 * gy * -1 * 0.9 - 0.9 * gx * -1 * 0.6
    v += (r.random((h, w)) - 0.5) * 0.1
    crack = np.abs(np.sin(xx * 0.11 + 2.2 * np.sin(yy * 0.13)) + np.sin(yy * 0.17 + 1.7 * np.sin(xx * 0.07)))
    v -= 0.26 * (crack < 0.07)
    face_rgb = ramp(["1c0202", "5a0a06", "a41c0c", "e0481a", "ff9030", "ffd870", "fff6d0"], v)
    out = np.zeros((h, w, 4))
    deep = m.copy()
    for i in range(1, 6):  # the letters are thick
        deep[i:] |= m[:-i]
    around = np.array(Image.fromarray((deep * 255).astype("uint8")).filter(ImageFilter.MaxFilter(5))) > 0
    out[around] = (8, 2, 2, 255)
    out[deep] = (58, 8, 6, 255)
    out[m, :3] = crunch(face_rgb, 16)[m]
    out[m, 3] = 255
    Image.fromarray(out.astype("uint8"), "RGBA").save(ROOT / "ui/logo.png")


# ---------- the picture behind the menu ----------

W, H = 640, 360


def marine():
    """The soldier from behind, the shotgun in the right hand, down along the leg."""
    c = Clay({**arms.shades(), "olive": "0c1008 1c2612 303f1d 48592a 62763a 80964e a2b66c", "dark": "050607 0e1113 1b2024 2b3238 414b52 5e6a72", "steel": "0e1113 22292e 3e4950 627078 8f9da3 bccaCD e4ecea",
              "cloth": "0c0f08 1a2011 2a331d 3d4829 53603a 6d7a4e", "wood": "1c0c05 3a1c0c 60341a 8a5228 b07640", "strap": "120d08 261c10 3e2f1b 5a4729 7c663e",
              "lamp": ("glow", "a05010 ffb02e fff0b0"), "red": "3c0a08 7a1812 b03020 d85a3c", "skin": "3a1a12 6a3826 9a5c40 c48660 e0ac88"})

    def folds(a, b, size, n, mat="cloth"):
        """Rings where the cloth gathers."""
        a, b = np.array(a, float), np.array(b, float)
        for i in range(n):
            m = a + (b - a) * (i + 0.5) / n
            tilt = 0.035 * (-1) ** i
            c.limb(m + (-size * 0.55, tilt, -size * 0.62), m + (size * 0.55, -tilt, -size * 0.62), size * 0.3, size * 0.24, mat, "hard")
    for s in (-1, 1):  # the legs
        hip, knee, foot = (s * 0.115, 0.95, 0), (s * 0.185, 0.53, 0.03 * s), (s * 0.215, 0.14, -0.02)
        c.limb(hip, knee, 0.13, 0.098, "cloth")
        c.limb(knee, foot, 0.095, 0.072, "cloth")
        folds((s * 0.135, 0.86, 0), (s * 0.175, 0.62, 0), 0.115, 3)
        folds((s * 0.2, 0.42, 0), (s * 0.215, 0.24, -0.01), 0.085, 3)
        c.box((s * 0.215, 0.1, 0.02), (0.075, 0.11, 0.13), "dark", edge=0.035)
        c.box((s * 0.215, 0.225, -0.01), (0.08, 0.018, 0.085), "strap", edge=0.01)
        c.ball((s * 0.185, 0.53, 0.03 * s + 0.05), (0.1, 0.105, 0.08), "olive", "hard")
        c.box((s * 0.185, 0.53, -0.055), (0.095, 0.014, 0.05), "strap", edge=0.008)
        c.box((s * 0.16, 0.76, 0), (0.125, 0.016, 0.125), "strap", edge=0.01)
    c.box((-0.27, 0.76, 0.0), (0.04, 0.085, 0.06), "dark", edge=0.015)  # the holster
    # the body: a narrow waist, a plate, a harness over it
    c.ball((0, 1.05, 0), (0.185, 0.22, 0.14), "cloth")
    folds((0, 1.12, 0), (0, 1.02, 0), 0.17, 2)
    c.box((0, 1.35, 0), (0.215, 0.2, 0.145), "olive", edge=0.07)
    c.box((0, 0.965, 0), (0.205, 0.04, 0.155), "strap", edge=0.015)
    c.box((0, 0.965, -0.155), (0.035, 0.032, 0.015), "steel", edge=0.008)
    for s in (-1, 1):
        c.limb((s * 0.15, 1.54, -0.13), (s * 0.1, 1.42, -0.17), 0.024, 0.024, "strap", "hard")
        c.limb((s * 0.13, 1.18, -0.16), (s * 0.17, 1.0, -0.14), 0.022, 0.022, "strap", "hard")
        c.box((s * 0.155, 0.905, -0.13), (0.045, 0.055, 0.04), "olive", edge=0.015)
        c.box((s * 0.155, 0.935, -0.172), (0.045, 0.012, 0.006), "strap", edge=0.004)
        c.tube((s * 0.068, 1.2, -0.23), (s * 0.068, 1.44, -0.23), 0.046, "steel")
        c.tube((s * 0.068, 1.375, -0.23), (s * 0.068, 1.4, -0.23), 0.051, "red")
        c.ball((s * 0.068, 1.445, -0.23), (0.034, 0.03, 0.034), "steel", "hard")
    c.box((0, 1.32, -0.16), (0.135, 0.15, 0.06), "dark", edge=0.03)
    c.box((0, 1.25, -0.23), (0.13, 0.015, 0.055), "strap", edge=0.008)
    c.box((0, 1.5, -0.2), (0.045, 0.018, 0.03), "lamp", edge=0.01)
    # the head
    c.limb((0, 1.55, 0), (0, 1.66, 0.01), 0.07, 0.075, "skin")
    c.ball((0, 1.72, 0.01), (0.115, 0.14, 0.135), "skin", "hard")
    c.ball((0, 1.785, -0.005), (0.158, 0.14, 0.178), "olive", "hard")
    c.box((0, 1.73, -0.01), (0.162, 0.02, 0.172), "olive", edge=0.018)
    c.box((0, 1.752, -0.02), (0.152, 0.012, 0.166), "strap", edge=0.008)
    for s in (-1, 1):
        c.box((s * 0.142, 1.685, 0.01), (0.026, 0.05, 0.042), "dark", edge=0.012)
        c.limb((s * 0.13, 1.65, 0.0), (s * 0.05, 1.6, 0.07), 0.012, 0.012, "strap", "hard")
    # the arms: shoulder plates, folds, plates on the elbows, gloves
    left = [(0.255, 1.475, 0), (0.375, 1.2, -0.05), (0.33, 0.955, 0.1)]
    right = [(-0.255, 1.475, 0), (-0.385, 1.215, -0.07), (-0.43, 0.985, 0.03)]
    for side, (a, b, h) in ((1, left), (-1, right)):
        c.ball(a, (0.115, 0.105, 0.125), "olive", "hard", rot=turn("z", -side * 20))
        c.box((side * 0.285, 1.405, 0), (0.085, 0.016, 0.1), "strap", edge=0.01, rot=turn("z", side * 24))
        c.limb(a, b, 0.08, 0.064, "cloth")
        c.limb(b, h, 0.064, 0.05, "cloth")
        folds((a[0] * 0.75 + b[0] * 0.25, 1.38, 0), (b[0], 1.28, b[2]), 0.072, 2)
        folds((b[0] * 0.8 + h[0] * 0.2, 1.13, 0), (h[0], 1.04, h[2]), 0.06, 2)
        c.ball((b[0] + side * 0.012, b[1], b[2] - 0.045), (0.066, 0.075, 0.05), "olive", "hard")
        c.limb((h[0], h[1] + 0.035, h[2]), h, 0.056, 0.056, "strap", "hard")
        c.ball((h[0], h[1] - 0.05, h[2]), (0.052, 0.06, 0.055), "dark", "hard")
    # the heavy shotgun of the game, muzzle down along the leg
    n = len(c.parts), len(c.balls)
    arms.guns.GUNS["shotgun"]["build"](arms.Mirrored(c, {}), 0)
    ends = [(np.asarray(m), r) for m, r in c.balls[n[1]:]]
    low, high = np.min([m - r for m, r in ends], 0), np.max([m + r for m, r in ends], 0)
    k, mid = 1.12 / (high[2] - low[2]), (low + high) / 2
    way = -unit(np.array((-0.42, -0.9, 0.06)))
    side = unit(np.cross((0, 0, 1.0), way))
    to = np.stack([np.cross(side, way), side, way], 1)  # its muzzle points against `way`
    at = np.array((-0.585, 0.71, -0.09))
    c.parts[n[0]:] = [((lambda f: lambda p: f((p - at) @ to / k + mid) * k)(part[0]), *part[1:]) for part in c.parts[n[0]:]]
    c.balls[n[1]:] = [(to @ ((m - mid) * k) + at, r * k) for m, r in ends]
    return c.stand(250, 300, 146.0, 180.0, melt=0.018, pitch=3.0, grain=0.05, foot=2)


def beast(job):
    name, move, t, yaw, w, h, ppm = job
    shape, moves = figures.FIGURES[name]
    return shape(moves(move, t)).stand(w, h, ppm, yaw, melt=0.012, pitch=4.0)


def dimmed(img, color, much, rim, rim_color):
    """Against the light: darker, with a lit edge."""
    a = np.array(img.convert("RGBA"), float)
    solid = a[..., 3] > 0
    a[..., :3] = a[..., :3] * (1 - much) + np.array(color) * much
    inner = np.array(Image.fromarray((solid * 255).astype("uint8")).filter(ImageFilter.MinFilter(rim * 2 + 1))) > 0
    up = np.zeros_like(solid)
    up[2:] = solid[:-2]
    edge = solid & ~inner & ~up | (solid & ~inner & (np.indices(solid.shape).sum(0) % 2 == 0))
    a[edge, :3] = a[edge, :3] * 0.25 + np.array(rim_color) * 0.75
    a[..., 3] = solid * 255
    return Image.fromarray(np.clip(a, 0, 255).astype("uint8"), "RGBA")


def splash(pool):
    r = rng(8)
    yy, xx = np.mgrid[0:H, 0:W].astype(float)
    n = np.zeros((H, W))
    for cells, k in ((5, 0.5), (11, 0.3), (23, 0.2)):  # clouds drawn out sideways
        g = Image.fromarray((r.random((cells * 2, cells)) * 255).astype("uint8")).resize((W, H), Image.BICUBIC)
        n += np.array(g, float) / 255 * k
    glow = np.exp(-(((xx - 420) / 210) ** 2 + ((yy - 215) / 120) ** 2))
    v = 0.05 + 0.34 * np.clip(yy / 250, 0, 1) ** 1.6 + 0.62 * glow + (n - 0.5) * 0.5 * (0.35 + glow)
    ring = np.abs(np.hypot((xx - 420) / 1.0, (yy - 190) / 1.0) - 142)
    v += 0.5 * np.exp(-ring / 5) + 0.16 * np.exp(-ring / 22)
    sky = ramp(["060204", "1a0508", "3c0a0a", "74160c", "b43a12", "ee7c24", "ffc860", "fff0c0"], v)
    img = Image.fromarray(crunch(sky, 12).astype("uint8"), "RGB").convert("RGBA")
    d = ImageDraw.Draw(img)
    for base, color, seed, rough in ((226, "2c0a0a", 1, 26), (250, "170607", 2, 34)):  # the ruins of the complex
        q = rng(seed)
        x = 0
        while x < W:
            w = int(q.integers(10, 46))
            top = base - int(q.random() ** 2 * rough * 2.4)
            d.rectangle([x, top, x + w, H], "#" + color)
            if q.random() < 0.5:
                d.line([x + w // 2, top, x + w // 2, top - int(q.integers(8, 30))], "#" + color, 2)
            if q.random() < 0.4:
                for wy in range(top + 6, base + 20, 9):
                    if q.random() < 0.5 and wy < 262:
                        d.rectangle([x + 4, wy, x + 6, wy + 2], "#c8581c")
            x += w
    d.rectangle([0, 282, W, H], "#0c0405")
    v = 0.1 + 0.42 * np.exp(-(((xx - 420) / 230) ** 2)) * np.exp(-(yy - 268) / 42) + (r.random((H, W)) - 0.5) * 0.07
    v -= 0.1 * ((yy - 268) % (4 + np.maximum(yy - 268, 0) // 8 * 2) < 1)
    ground = crunch(ramp(["060203", "220809", "4e120c", "9a3614", "f08a30"], v), 10)
    a = np.array(img)
    a[268:, :, :3] = ground[268:]
    img = Image.fromarray(a)
    def finish(img, step=8):
        """Darker towards the corners, few colours."""
        a = np.array(img.convert("RGBA"), float)
        a[..., :3] *= (1.0 - 0.45 * np.clip(np.hypot((xx - W / 2) / W, (yy - H / 2) / H) * 2 - 0.55, 0, 1))[..., None]
        a[..., :3] = crunch(a[..., :3], step)
        return Image.fromarray(np.clip(a, 0, 255).astype("uint8"), "RGBA")
    finish(img).convert("RGB").save(ROOT / "ui/splash.png")
    # the boss breathes: four pictures, each as large as the whole
    boss = Image.new("RGBA", (W, H * 4))
    for i, picture in enumerate(pool.map(beast, [("bishop", "wind", 0.36 + 0.06 * b / 3, -8.0, 330, 330, 124.0) for b in range(4)])):
        whole = Image.new("RGBA", (W, H))
        whole.paste(dimmed(picture, (20, 4, 5), 0.36, 1, (255, 132, 44)), (255, -6))
        boss.paste(finish(whole), (0, i * H))
    boss.save(ROOT / "ui/splash_boss.png")
    # everyone before it
    cast = [("brute", "walk", 0.1, 22.0, 150, 150, 50.0), ("caller", "wind", 0.9, 30.0, 110, 130, 50.0), ("hunter", "walk", 0.3, 32.0, 110, 120, 54.0), ("warder", "walk", 0.6, -26.0, 110, 120, 52.0),
            ("shooter", "strike", 0.5, -34.0, 100, 120, 50.0), ("crawler", "walk", 0.2, 24.0, 100, 70, 56.0), ("hunter", "wind", 0.8, -34.0, 110, 120, 52.0)]
    at = [(268, 164), (218, 172), (350, 190), (552, 188), (524, 182), (318, 262), (392, 168)]
    front = Image.new("RGBA", (W, H))
    for picture, p, much in sorted(zip(pool.map(beast, cast), at, (0.46, 0.5, 0.4, 0.4, 0.46, 0.34, 0.52)), key=lambda q: -q[2]):
        front.alpha_composite(dimmed(picture, (20, 4, 5), much, 1, (255, 132, 44)), p)
    fog = np.zeros((H, W, 4))
    fog[..., :3] = (150, 44, 16)
    fog[..., 3] = np.exp(-(((yy - 285) / 26) ** 2)) * 0.42 * (0.5 + n) * 255
    front.alpha_composite(Image.fromarray(fog.astype("uint8"), "RGBA"))
    front.alpha_composite(dimmed(outline(marine()), (12, 6, 6), 0.16, 1, (255, 150, 60)), (372, 72))
    finish(front).save(ROOT / "ui/splash_front.png")
    # the light behind the boss, added by the menu, now stronger, now weaker
    v = np.exp(-ring / 9) * 0.5 + np.exp(-((xx - 420) ** 2 + (yy - 200) ** 2) / 150 ** 2) * 0.42
    v *= np.clip((262 - yy) / 40, 0, 1)  # behind the ruins, not on the ground
    Image.fromarray(crunch(np.array((255, 120, 44)) * np.clip(v, 0, 1)[..., None], 10).astype("uint8"), "RGB").save(ROOT / "ui/splash_glow.png")


def main(names):
    names = names or ["panel", "logo", "splash"]
    (ROOT / "ui").mkdir(exist_ok=True)
    with ProcessPoolExecutor(8) as pool:
        if "face" in names:
            faces(pool)
        if "panel" in names:
            panel()
        if "logo" in names:
            logo()
        if "splash" in names:
            splash(pool)


if __name__ == "__main__":
    main(sys.argv[1:])
