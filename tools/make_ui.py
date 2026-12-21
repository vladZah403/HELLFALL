"""Draws what the panel and the menu are made of: the soldier's face, the steel
panel, the name of the game and the picture behind the menu.
    python tools/make_ui.py [face panel logo splash]
The weapon icons are taken by render_guns.gd and finished by make_weapons.py.
"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import make_monsters  # noqa: E402
from clay import Clay, turn  # noqa: E402
from make_art import crunch, outline, ramp, rivet, rng  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent / "assets"
FACE = (92, 68)
LOOKS = ["ahead", "left", "right", "pain", "grin"]  # the columns; a row for each fifth of health lost, the last is death


def face(stage, look):
    dead = stage == 5
    pain, grin = look == "pain", look == "grin"
    # paler with every wound, but never darker than 70 % of the healthy one
    skin = ["4a2114 744028 9a5c3e bd7a56 d8986e ecb68e fcd8b4", "4a2014 743c28 9a583e bc7656 d69470 eab290 f8d2b4",
            "47201a 70392c 965444 b87260 d2907c e6ae9a f4ceba", "442420 6a3e36 8e5a50 b07a6e cc988a e0b6a6 f0d4c6",
            "42282a 66443f 88625a aa8278 c6a094 dabcae ecd8cc", "3a302e 584a46 78665f 98867c b4a298 cabab0 dcd0c6"][stage]
    c = Clay({"skin": skin, "olive": "11160a 232e14 3a4922 556a30 728840 90a456 b4c67a", "steel": "15191c 2c343a 4a565e 6c7a82 98a6ab c4d0d2 ecf2f0",
              "dark": "07080a 13171a 22272b 353c42 4d565d", "hair": "120a07 24150d 3c2417", "white": "8a867c c4c0b4 eeeae0 ffffff",
              "iris": "0c1c22 1c5060 38829a", "lip": "4a1812 742c22 9a4434 b85e4a", "mouth": "180304 340808 540e0c", "tongue": "5c1414 8e2824 b84a40",
              "blood": "4a0405 7a0a08 a81410 cc2418 e84430", "bruise": "2c1230 4c2450 6a386c 865086", "crease": "4a2114 5e2e1e 744028",
              "stubble": "3a1e14 5e3826 825640 a47456 be8e6c d4a888 e4c4a4",
              "lamp": ("glow", "a05010 ffb02e fff0b0") if stage < 3 else "1a1006 34200c 52340f"})
    turned = {"left": -27.0, "right": 27.0}.get(look, 0.0)
    low = 0.05 if pain else 0.0  # the jaw drops
    c.limb((0, -0.12, -0.05), (0, 0.28, -0.02), 0.19, 0.17, "skin")
    c.ball((0, 0.55, -0.02), (0.3, 0.36, 0.33), "skin")
    c.ball((0, 0.32 - low, 0.07), (0.225, 0.18, 0.235), "skin")
    c.ball((0, 0.205 - low, 0.19), (0.11, 0.07, 0.09), "skin")
    for s in (-1, 1):
        c.ball((s * 0.17, 0.445 + (0.02 if pain or grin else 0), 0.2), (0.09, 0.065, 0.085), "skin")
        c.limb((s * 0.2, 0.635, 0.23), (s * 0.05, 0.61 - (0.02 if grin or pain else 0), 0.3), 0.034, 0.04, "skin")
    c.limb((0, 0.585, 0.29), (0.012, 0.45, 0.365), 0.03, 0.046, "skin")  # the nose, broken once
    for s in (-1, 1):
        c.ball((s * 0.036, 0.435, 0.34), (0.03, 0.026, 0.035), "skin")
    c.ball((0, 0.28 - low, 0.1), (0.25, 0.15, 0.27), "stubble", "paint")
    # the eyes and the brows say what he feels
    shift = {"left": -0.02, "right": 0.02}.get(look, 0.0)
    swollen = stage >= 3  # his left eye
    droop = 0.62 if stage == 4 else (0.8 if stage >= 2 else 1.0)
    for s in (-1, 1):
        if s == 1 and stage in (2, 3, 4):
            c.ball((0.125, 0.512, 0.28), (0.1, 0.075, 0.12), "bruise", "paint")
        if swollen and s == 1 and not dead:
            c.ball((0.122, 0.515, 0.25), (0.072, 0.045, 0.062), "bruise")
        if dead or pain or (swollen and s == 1):
            if pain:  # squeezed: two folds that meet at the outer corner
                for dz in (0.04, 0.0, -0.04):
                    c.limb((s * 0.05, 0.49, 0.32 + dz), (s * 0.19, 0.522, 0.25 + dz), 0.016, 0.014, "hair", "paint")
                    c.limb((s * 0.055, 0.55, 0.32 + dz), (s * 0.19, 0.522, 0.25 + dz), 0.013, 0.014, "hair", "paint")
                c.limb((s * 0.195, 0.525, 0.25), (s * 0.235, 0.555, 0.2), 0.009, 0.009, "crease", "paint")
                c.limb((s * 0.195, 0.515, 0.25), (s * 0.235, 0.49, 0.2), 0.009, 0.009, "crease", "paint")
            else:
                c.limb((s * 0.06, 0.512, 0.33), (s * 0.18, 0.51, 0.27), 0.0125, 0.0125, "hair", "paint")
        else:
            tall = droop * (0.72 if grin else 1.0)
            at = np.array((s * 0.116, 0.522, 0.254))
            c.ball(at + (0, 0, 0.008), (0.073, 0.046 * tall, 0.052), "crease", "hard")
            c.ball(at, (0.067, 0.04 * tall, 0.072), "white", "hard")
            c.ball(at + (shift - s * 0.004, 0, 0.07), (0.029, 0.034 * tall, 0.03), "iris", "paint")
            c.ball(at + (shift - s * 0.004, 0, 0.07), (0.014, 0.017, 0.03), "hair", "paint")
        if grin:
            a, b = 0.645, 0.573
        elif pain:
            a, b = 0.612, 0.594
        elif stage >= 3:
            a, b = 0.598, 0.625  # worn out: the inner ends go up
        else:
            a, b = 0.622, 0.612
        c.limb((s * 0.205, a, 0.245), (s * 0.05, b, 0.335), 0.0185, 0.024, "hair", "hard")
    if grin or pain:  # folds over the nose
        for x in (-0.016, 0.016):
            c.limb((x, 0.625, 0.33), (x * 0.7, 0.58, 0.34), 0.0075, 0.0075, "crease", "paint")
        for s in (-1, 1):
            c.limb((s * 0.06, 0.445, 0.35), (s * 0.14, 0.33, 0.3), 0.01, 0.01, "crease", "paint")
    # the mouth
    red = stage >= 3
    if pain:
        c.ball((0, 0.262, 0.28), (0.118, 0.105, 0.14), "lip", "paint")
        c.ball((0, 0.262, 0.28), (0.1, 0.088, 0.14), "mouth", "paint")
        c.ball((0, 0.21, 0.28), (0.062, 0.034, 0.14), "tongue", "paint")
        c.box((0, 0.328, 0.29), (0.066, 0.018, 0.14), "white", "paint", edge=0)
        c.box((0, 0.186, 0.29), (0.04, 0.009, 0.14), "white", "paint", edge=0)
    elif grin:
        c.ball((0, 0.315, 0.28), (0.148, 0.066, 0.14), "lip", "paint")
        c.ball((0, 0.315, 0.28), (0.13, 0.05, 0.14), "white", "paint")
        c.box((0, 0.314, 0.29), (0.128, 0.0055, 0.14), "mouth", "paint", edge=0)
        for i in range(-3, 4):
            c.box((i * 0.034, 0.315, 0.29), (0.0038, 0.05, 0.14), "mouth", "paint", edge=0)
        if stage >= 2:
            c.box((0.034 * 1.5, 0.337, 0.29), (0.0165, 0.02, 0.14), "mouth", "paint", edge=0)  # a tooth is gone
    else:
        wide = 0.085 + 0.006 * stage
        c.ball((0, 0.315, 0.28), (wide, 0.028, 0.12), "lip", "paint")
        if stage < 2:
            c.box((0, 0.316, 0.29), (wide, 0.0075, 0.14), "mouth", "paint", edge=0)
        else:  # he breathes through it
            c.ball((0, 0.306, 0.28), (0.05 + 0.008 * stage, 0.012 + 0.008 * stage, 0.14), "mouth", "paint")
            c.box((0, 0.313 + 0.007 * stage, 0.29), (0.04, 0.0075, 0.14), "white", "paint", edge=0)
    c.limb((-0.22, 0.49, 0.2), (-0.15, 0.36, 0.3), 0.009, 0.009, "lip", "paint")  # an old scar

    def run(points, size, deep=True):
        for a, b in zip(points, points[1:]):
            for dz in (0.05, 0.0, -0.05, -0.1) if deep else (0.0,):  # it lies on the skin, wherever that is
                c.limb((a[0], a[1], a[2] + dz), (b[0], b[1], b[2] + dz), size, size * 0.8, "blood", "paint")
    if stage >= 1:  # the nose bleeds, a plaster on the cheek
        run([(0.03, 0.425, 0.36), (0.038, 0.37, 0.34), (0.034, 0.3, 0.33)], 0.018)
        if stage < 4:
            for a, b in (((-0.235, 0.4, 0.2), (-0.135, 0.455, 0.28)), ((-0.21, 0.46, 0.22), (-0.16, 0.395, 0.27))):
                for dz in (0.03, -0.03, -0.08):
                    c.limb((a[0], a[1], a[2] + dz), (b[0], b[1], b[2] + dz), 0.024, 0.024, "white", "paint")
    if stage >= 2:  # a blow over the eye, it runs down the cheek
        run([(0.085, 0.622, 0.32), (0.19, 0.6, 0.27)], 0.017)
        run([(0.205, 0.6, 0.25), (0.23, 0.49, 0.23), (0.21, 0.37, 0.23), (0.185, 0.25, 0.22)], 0.022)
    if stage >= 3:  # mouth and nose, the chin is red
        run([(-0.025, 0.42, 0.36), (-0.045, 0.34, 0.33), (-0.06, 0.2 - low, 0.28), (-0.055, 0.1, 0.22)], 0.024)
        run([(0.05, 0.29, 0.33), (0.065, 0.18 - low, 0.28), (0.055, 0.06, 0.2)], 0.026)
        run([(0.16, 0.45, 0.25), (0.155, 0.36, 0.25), (0.135, 0.25, 0.25)], 0.019)
        run([(-0.06, 0.2 - low, 0.27), (0.06, 0.19 - low, 0.27)], 0.027)
    if stage >= 4:  # from under the helmet over the whole face
        run([(-0.215, 0.68, 0.22), (-0.225, 0.52, 0.22), (-0.2, 0.36, 0.24), (-0.15, 0.2, 0.22)], 0.03)
        run([(-0.15, 0.68, 0.28), (-0.165, 0.6, 0.28), (-0.17, 0.47, 0.28), (-0.13, 0.34, 0.28)], 0.021)
        run([(-0.01, 0.68, 0.34), (0.015, 0.58, 0.35), (-0.015, 0.5, 0.37), (-0.06, 0.42, 0.34)], 0.021)
    # the helmet sits low, with a peak and a strap
    c.ball((0, 0.785, -0.04), (0.375, 0.265, 0.4), "olive", "hard")
    c.box((0, 0.695, -0.05), (0.375, 0.03, 0.33), "olive", edge=0.028)
    c.ball((0, 0.715, 0.27), (0.29, 0.032, 0.2), "olive", "hard", rot=turn("x", 4))
    c.ball((0, 0.704, 0.275), (0.285, 0.022, 0.19), "dark", "hard", rot=turn("x", 4))
    c.box((0, 0.755, 0.325), (0.3, 0.02, 0.06), "dark", "paint", edge=0)
    c.box((0, 0.94, 0.0), (0.04, 0.1, 0.32), "olive", edge=0.03)
    c.box((0, 0.835, 0.335), (0.08, 0.055, 0.045), "steel", edge=0.015)
    c.ball((0, 0.835, 0.38), (0.056, 0.04, 0.03), "lamp", "hard")
    for s in (-1, 1):
        c.box((s * 0.33, 0.52, -0.02), (0.05, 0.13, 0.11), "dark", edge=0.03)
        c.box((s * 0.37, 0.52, 0.0), (0.03, 0.07, 0.065), "steel", edge=0.02)
        strap = [(s * 0.305, 0.42, 0.05), (s * 0.235, 0.24 - low * 0.6, 0.14), (s * 0.1, 0.135 - low, 0.225), (0, 0.128 - low, 0.25)]
        for a, b in zip(strap, strap[1:]):
            c.limb(a, b, 0.021, 0.021, "dark", "hard")
        c.ball((s * 0.27, 0.8, 0.25), (0.022, 0.022, 0.03), "steel", "hard")
    c.box((0.115, 0.145 - low, 0.225), (0.03, 0.025, 0.02), "steel", edge=0.008)  # its buckle
    if stage >= 2:
        c.limb((-0.27, 0.9, 0.2), (-0.12, 0.79, 0.35), 0.017, 0.01, "steel", "paint")
    if stage >= 3:  # cracked
        for a, b in (((0.12, 0.99, 0.1), (0.2, 0.89, 0.24)), ((0.2, 0.89, 0.24), (0.14, 0.82, 0.32)), ((0.2, 0.89, 0.24), (0.29, 0.83, 0.2))):
            c.limb(a, b, 0.014, 0.014, "hair", "paint")
    if stage >= 4:
        run([(-0.12, 0.93, 0.24), (-0.2, 0.84, 0.28), (-0.215, 0.74, 0.3), (-0.2, 0.68, 0.4)], 0.03)
        run([(-0.2, 0.9, 0.2), (-0.12, 0.8, 0.34), (-0.1, 0.69, 0.42)], 0.02)
        run([(-0.26, 0.86, 0.15), (-0.28, 0.72, 0.2)], 0.022)
    tilt = {3: 5.0, 4: 10.0}.get(stage, 0.0)  # the head hangs
    spin = turn("z", -tilt) @ turn("y", turned) @ turn("x", tilt * 0.7)
    if dead:
        spin = turn("z", 17) @ turn("x", 14)
    elif pain:
        spin = turn("z", -7 - tilt * 0.5) @ turn("x", -5)
    img = c.stand(FACE[0], FACE[1], 65.0, 0.0, (spin, np.array([0, -0.015 if not dead else -0.07, 0])), pitch=2.0, grain=0.04, foot=0)
    return outline(rimmed(img))


def rimmed(img):
    """A light edge along the figure: it stands out from the dark panel."""
    a = np.array(img, float)
    solid = a[..., 3] > 0
    gone = np.pad(~solid, 1)
    gone[-1] = False
    gone[60:] = False  # not down at the neck
    near = (gone[1:-1, :-2] | gone[1:-1, 2:] | gone[:-2, 1:-1]) & solid
    a[near, :3] = a[near, :3] * 0.42 + np.array((236, 240, 214)) * 0.58
    return Image.fromarray(a.astype("uint8"), "RGBA")


def shoulders():
    """The collar and the plates in front of the neck: they do not turn with the head."""
    c = Clay({"olive": "0b0f06 1a230f 2f3c1b 485a28 64793a 86994f a9b970", "dark": "050506 0e1012 1a1d20 2a2e32 3e4449", "steel": "0c0e10 1f252a 39434a 5a676e 85949a b4c0c2"})
    for s in (-1, 1):
        c.ball((s * 0.52, -0.02, -0.02), (0.27, 0.2, 0.25), "olive", "hard")
        c.box((s * 0.24, 0.05, 0.12), (0.13, 0.08, 0.13), "dark", edge=0.04, rot=turn("z", s * -24))
        c.ball((s * 0.42, 0.08, 0.2), 0.03, "steel", "hard")
    c.box((0, -0.04, 0.2), (0.3, 0.07, 0.09), "olive", edge=0.03)
    return outline(rimmed(c.stand(FACE[0], FACE[1], 61.0, pitch=2.0, foot=-1)))


def one_face(job):
    return job, face(job[1], LOOKS[job[0]])


def faces(pool):
    w, h = FACE
    sheet = Image.new("RGBA", (w * 5, h * 6))
    front = shoulders()
    for (x, y), img in pool.map(one_face, [(x, y) for y in range(6) for x in range(5 if y < 5 else 1)]):
        sheet.alpha_composite(img, (x * w, y * h))
        sheet.alpha_composite(front, (x * w, y * h))
    sheet.save(ROOT / "ui/face.png")


# ---------- the panel, two of its pixels to one of the hud's ----------

BOXES = [(8, 144), (150, 266), (274, 366), (374, 490), (496, 632)]  # health, armour, face, ammunition, weapon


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


def panel():
    w, h = 640, 80
    v = steel(w, h, 5)
    for x0, x1 in BOXES:
        v[6:75, x0 - 2:x1 + 2] -= 0.17
        v[75:77, x0 - 2:x1 + 2] += 0.22
        v[6:77, x1:x1 + 2] += 0.12
        v[4:6, x0 - 4:x1 + 4] += 0.16
        for x, y in ((x0 - 1, 7), (x1 - 1, 7), (x0 - 1, 73), (x1 - 1, 73)):
            v[y:y + 2, x:x + 2] += 0.2
    rgb = ramp(["08090b", "1a1f23", "2f373c", "4b565c", "7c8a90", "b8c4c6"], v)
    for x0, x1 in BOXES:
        yy, xx = np.mgrid[8:74, x0:x1]
        glass = np.stack([10 + 5 * (yy % 2), 14 + 7 * (yy % 2), 16 + 7 * (yy % 2)], -1).astype(float)
        far = np.minimum(np.minimum(xx - x0, x1 - 1 - xx), np.minimum(yy - 8, 73 - yy))
        glass *= np.clip(0.45 + far / 14, 0, 1)[..., None]
        rgb[8:74, x0:x1] = glass
    out = Image.fromarray(crunch(rgb, 7).astype("uint8"), "RGB")
    out.save(ROOT / "ui/panel.png")
    v = steel(64, h, 9)  # the steel beside it, side by side as often as needed
    v[8:72, 0:2] -= 0.2
    v[8:72, 2:4] += 0.14
    for y in (12, 66):
        for x in (8, 54):
            rivet(v, x, y)
            rivet(v, x + 1, y)
    for y in range(26, 56, 6):
        v[y:y + 3, 16:50] -= 0.24
        v[y + 3, 16:50] += 0.16
    Image.fromarray(crunch(ramp(["08090b", "1a1f23", "2f373c", "4b565c", "7c8a90", "b8c4c6"], v), 7).astype("uint8"), "RGB").save(ROOT / "ui/panel_side.png")
    v = steel(96, 28, 12)  # a button: drawn in nine parts
    v[4:24, 4:92] -= 0.16
    v[4:5, 4:92] -= 0.12
    v[23:24, 4:92] += 0.14
    for x in (1, 93):
        v[12:14, x:x + 2] += 0.3
    for name, tone in (("button", ["060708", "15191c", "262d32", "3d474d", "68757b", "a4b0b3"]), ("button_lit", ["0c0403", "2c0d07", "561a0c", "8a3214", "d4641e", "ffc05a"])):
        Image.fromarray(crunch(ramp(tone, v), 7).astype("uint8"), "RGB").save(ROOT / f"ui/{name}.png")


# ---------- the name ----------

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
    c = Clay({"olive": "0c1008 1c2612 303f1d 48592a 62763a 80964e a2b66c", "dark": "050607 0e1113 1b2024 2b3238 414b52 5e6a72", "steel": "0e1113 22292e 3e4950 627078 8f9da3 bccaCD e4ecea",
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
    # the shotgun: stock, grip, receiver, tube, pump, barrel, all seen from its side
    up, out = np.array((-0.35, 1.13, 0.0)), np.array((-0.81, 0.17, -0.02))
    u = (out - up) / np.linalg.norm(out - up)
    v = np.array((-u[1], u[0], 0.0))  # across, towards the leg
    v = v if v[0] > 0 else -v
    lean = turn("z", np.degrees(np.arctan2(u[1], u[0])))
    place = lambda along, across, deep=0.0: up + u * along + v * across + np.array((0, 0, deep - 0.09))  # noqa: E731
    c.limb(place(-0.06, 0.035), place(0.14, 0.012), 0.047, 0.03, "wood", "hard")
    c.box(place(-0.095, 0.04), (0.014, 0.055, 0.026), "dark", edge=0.008, rot=lean)
    c.limb(place(0.15, 0.012), place(0.19, 0.065), 0.028, 0.024, "wood", "hard")
    c.box(place(0.28, 0.0), (0.12, 0.042, 0.027), "steel", edge=0.012, rot=lean)
    c.box(place(0.29, -0.008, -0.028), (0.045, 0.014, 0.008), "dark", edge=0.004, rot=lean)
    c.tube(place(0.38, -0.018), place(1.06, -0.018), 0.0195, "steel")
    c.tube(place(0.38, 0.022), place(0.93, 0.022), 0.017, "dark")
    c.tube(place(0.55, 0.022), place(0.73, 0.022), 0.034, "wood")
    for i in range(4):
        c.tube(place(0.572 + i * 0.042, 0.022), place(0.584 + i * 0.042, 0.022), 0.0365, "strap")
    c.box(place(0.91, 0.002), (0.012, 0.045, 0.022), "steel", edge=0.006, rot=lean)
    c.ball(place(1.045, -0.044), 0.011, "lamp", "hard")
    return c.stand(250, 300, 146.0, 180.0, melt=0.018, pitch=3.0, grain=0.05, foot=2)


def beast(job):
    name, act, k, yaw, w, h, ppm, breath = job
    figure = make_monsters.MONSTERS[name][0]
    c = figure(act, k, ring=False, breath=breath) if name == "warden" else figure(act, k)
    return c.stand(w, h, ppm, yaw, melt=0.03, pitch=-2.0 if name == "warden" else 4.0)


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
    for i, picture in enumerate(pool.map(beast, [("warden", 4, 0, -6.0, 330, 300, 80.0, b / 3) for b in range(4)])):
        whole = Image.new("RGBA", (W, H))
        whole.alpha_composite(dimmed(picture, (20, 4, 5), 0.5, 1, (255, 132, 44)), (255, 0))
        boss.paste(finish(whole), (0, i * H))
    boss.save(ROOT / "ui/splash_boss.png")
    # everyone before it
    cast = [("hunter", 1, 1, 30.0, 110, 120, 52.0, 0), ("brute", 1, 1, 24.0, 130, 140, 47.0, 0), ("hunter", 3, 3, -34.0, 110, 120, 50.0, 0),
            ("crawler", 0, 0, 20.0, 90, 60, 52.0, 0), ("shooter", 1, 1, -28.0, 100, 120, 48.0, 0), ("moth", 3, 3, -30.0, 90, 70, 36.0, 0)]
    at = [(376, 188), (302, 178), (520, 190), (344, 268), (566, 190), (556, 40)]
    front = Image.new("RGBA", (W, H))
    for picture, p, much in zip(pool.map(beast, cast), at, (0.62, 0.55, 0.6, 0.45, 0.62, 0.74)):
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
    names = names or ["face", "panel", "logo", "splash"]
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
