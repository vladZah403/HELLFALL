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
    skin = ["2c120c 4e261a 743f2c 98583e b97656 d3967a e9bda0", "2c120c 4e261a 743f2c 98583e b97656 d3967a e9bda0",
            "2a120e 4b261c 6f3e2e 925640 b17358 cb927a e2b8a0", "281310 48261f 6a3d32 8a5444 a7705c c08e7c d8b2a0",
            "261412 442722 623c36 80524a 9b6c60 b48a7e ccaca0", "1e1614 383030 504640 6a5e54 84776a 9c9082 b4a898"][stage]
    c = Clay({"skin": skin, "olive": "0b0f06 1a230f 2f3c1b 485a28 64793a 86994f a9b970", "steel": "0c0e10 1f252a 39434a 5a676e 85949a b4c0c2 dce4e4",
              "dark": "050506 0e1012 1a1d20 2a2e32 3e4449", "hair": "0c0705 1c100a 301c12 48301f", "white": "6a6660 a8a49a dcd8cc f4f2ea",
              "iris": "0c1c22 1c4450 2c6a78", "lip": "3a120e 5c2018 7c3426 98483a", "mouth": "100202 240606 3a0c0a", "blood": "260303 4c0706 7a0f0c a81c14 d03a28",
              "bruise": "1e0c18 3a1c2c 583242 724858", "stubble": "24140e 422a20 62422f 805a44 98705a b08a72 c4a48c",
              "lamp": ("glow", "a05010 ffb02e fff0b0") if not dead else "241406 4a2c0c 6a4414"})
    turned = {"left": -27.0, "right": 27.0}.get(look, 0.0)
    # neck, shoulders, collar
    c.limb((0, -0.1, -0.05), (0, 0.3, -0.02), 0.19, 0.17, "skin")
    # the head
    c.ball((0, 0.56, -0.02), (0.3, 0.36, 0.33), "skin")
    c.ball((0, 0.33, 0.07), (0.225, 0.18, 0.235), "skin")
    c.ball((0, 0.215, 0.19), (0.1, 0.07, 0.09), "skin")  # the chin
    for s in (-1, 1):
        c.ball((s * 0.17, 0.455, 0.2), (0.085, 0.065, 0.08), "skin")  # the cheekbones
        c.limb((s * 0.2, 0.655, 0.23), (s * 0.05, 0.63, 0.3), 0.036, 0.04, "skin")  # the brow
    c.limb((0, 0.6, 0.29), (0.012, 0.455, 0.365), 0.03, 0.046, "skin")  # the nose, broken once
    for s in (-1, 1):
        c.ball((s * 0.036, 0.44, 0.34), (0.03, 0.026, 0.035), "skin")
    c.ball((0, 0.3, 0.1), (0.25, 0.155, 0.27), "stubble", "paint")
    c.ball((0, 0.35, 0.3), (0.075, 0.04, 0.1), "stubble", "paint")
    # the eyes
    shift = {"left": -0.02, "right": 0.02}.get(look, 0.0)
    for s in (-1, 1):
        shut = dead or pain or (stage >= 3 and s == 1)
        at = (s * 0.116, 0.553, 0.252)
        if shut:
            c.box((s * 0.116, 0.548, 0.29), (0.062, 0.009, 0.08), "hair", "paint", edge=0, rot=turn("z", s * (-14 if pain else 6)))
        else:
            narrow = 0.72 if grin or stage >= 2 else 1.0
            c.ball((at[0], at[1], 0.262), (0.07, 0.044 * narrow, 0.05), "dark", "hard")
            c.ball(at, (0.06, 0.034 * narrow, 0.068), "white", "hard")
            c.ball((at[0] + shift + s * -0.004, at[1] + 0.002, 0.32), (0.026, 0.03 * narrow, 0.03), "iris", "paint")
            c.ball((at[0] + shift + s * -0.004, at[1] + 0.002, 0.32), (0.012, 0.014, 0.03), "dark", "paint")
        tilt = -0.028 if pain or grin else -0.012
        c.limb((s * 0.2, 0.637, 0.25), (s * 0.055, 0.637 + tilt, 0.325), 0.017, 0.022, "hair", "hard")
    # the mouth
    if pain:
        c.ball((0, 0.31, 0.29), (0.088, 0.06, 0.1), "mouth", "paint")
        c.box((0, 0.345, 0.3), (0.062, 0.014, 0.1), "white", "paint", edge=0)
        c.box((0, 0.272, 0.3), (0.045, 0.009, 0.1), "white", "paint", edge=0)
    elif grin:
        c.ball((0, 0.327, 0.29), (0.12, 0.042, 0.1), "lip", "paint")
        c.ball((0, 0.327, 0.29), (0.104, 0.028, 0.1), "white", "paint")
        c.box((0, 0.327, 0.3), (0.1, 0.0045, 0.1), "mouth", "paint", edge=0)
        for i in range(-2, 3):
            c.box((i * 0.036, 0.327, 0.3), (0.0035, 0.03, 0.1), "mouth", "paint", edge=0)
    else:
        c.ball((0, 0.325, 0.29), (0.082, 0.026, 0.1), "lip", "paint")
        c.box((0, 0.327 - 0.004 * stage, 0.3), (0.08, 0.0065, 0.1), "mouth", "paint", edge=0)
        if stage >= 3:
            c.ball((0.01, 0.32, 0.3), (0.05, 0.018, 0.1), "mouth", "paint")
    c.limb((-0.215, 0.5, 0.2), (-0.15, 0.36, 0.3), 0.009, 0.009, "lip", "paint")  # an old scar
    # what the fight did
    def run(points, r):
        for a, b in zip(points, points[1:]):
            c.limb(a, b, r, r * 0.85, "blood", "paint")
    if stage >= 1:
        run([(0.06, 0.45, 0.36), (0.055, 0.4, 0.34), (0.07, 0.37, 0.33)], 0.014)
        c.ball((-0.18, 0.43, 0.26), (0.05, 0.03, 0.08), "blood", "paint")
    if stage >= 2:
        run([(0.13, 0.7, 0.28), (0.165, 0.62, 0.3), (0.2, 0.52, 0.28), (0.19, 0.42, 0.28)], 0.019)
        c.ball((-0.12, 0.5, 0.3), (0.075, 0.03, 0.08), "bruise", "paint")
    if stage >= 3:
        c.ball((0.12, 0.545, 0.32), (0.09, 0.055, 0.1), "bruise", "paint")
        c.box((0.116, 0.548, 0.29), (0.062, 0.009, 0.1), "hair", "paint", edge=0)
        run([(-0.03, 0.44, 0.38), (-0.035, 0.37, 0.34), (-0.05, 0.29, 0.31), (-0.05, 0.2, 0.28)], 0.021)
        run([(0.19, 0.42, 0.28), (0.17, 0.3, 0.26), (0.13, 0.2, 0.26)], 0.02)
    if stage >= 4:
        run([(-0.17, 0.7, 0.25), (-0.19, 0.58, 0.28), (-0.17, 0.45, 0.28), (-0.19, 0.3, 0.24)], 0.027)
        run([(0.05, 0.7, 0.33), (0.03, 0.6, 0.35), (0.04, 0.5, 0.38)], 0.02)
        run([(0.05, 0.31, 0.34), (0.07, 0.2, 0.3), (0.06, 0.1, 0.2)], 0.022)
    # the helmet
    c.ball((0, 0.84, -0.04), (0.385, 0.28, 0.4), "olive", "hard")
    c.box((0, 0.745, 0.335), (0.17, 0.022, 0.035), "dark", edge=0.015)
    c.box((0, 1.0, 0.02), (0.045, 0.12, 0.34), "olive", edge=0.03)
    c.box((0, 0.87, 0.335), (0.075, 0.05, 0.045), "steel", edge=0.015)
    c.ball((0, 0.87, 0.375), (0.052, 0.036, 0.03), "lamp", "hard")
    for s in (-1, 1):
        c.box((s * 0.335, 0.53, -0.02), (0.05, 0.13, 0.11), "dark", edge=0.03)
        c.box((s * 0.375, 0.53, 0.0), (0.03, 0.07, 0.065), "steel", edge=0.02)
        c.limb((s * 0.3, 0.42, 0.06), (s * 0.12, 0.17, 0.17), 0.017, 0.017, "dark", "hard")  # the strap
        c.ball((s * 0.25, 0.8, 0.27), (0.02, 0.02, 0.03), "steel", "hard")
    c.limb((-0.36, 0.45, 0.06), (-0.2, 0.27, 0.32), 0.013, 0.013, "dark", "hard")
    c.ball((-0.175, 0.265, 0.33), (0.036, 0.028, 0.028), "dark", "hard")
    if stage >= 2:  # a dent and scratches
        c.limb((-0.24, 0.93, 0.26), (-0.1, 0.8, 0.36), 0.014, 0.008, "steel", "paint")
    if stage >= 4:
        c.limb((0.3, 0.9, 0.2), (0.14, 0.76, 0.35), 0.03, 0.02, "blood", "paint")
    spin = turn("y", turned)
    if dead:
        spin = turn("z", 13) @ turn("x", 14)
    elif pain:
        spin = turn("z", -6) @ turn("x", -7)
    return outline(c.stand(FACE[0], FACE[1], 61.0, 0.0, (spin, np.array([0, 0.02 if not dead else -0.05, 0])), pitch=2.0, grain=0.05, foot=-1))


def shoulders():
    """The collar and the plates in front of the neck: they do not turn with the head."""
    c = Clay({"olive": "0b0f06 1a230f 2f3c1b 485a28 64793a 86994f a9b970", "dark": "050506 0e1012 1a1d20 2a2e32 3e4449", "steel": "0c0e10 1f252a 39434a 5a676e 85949a b4c0c2"})
    for s in (-1, 1):
        c.ball((s * 0.52, -0.02, -0.02), (0.27, 0.2, 0.25), "olive", "hard")
        c.box((s * 0.24, 0.05, 0.12), (0.13, 0.08, 0.13), "dark", edge=0.04, rot=turn("z", s * -24))
        c.ball((s * 0.42, 0.08, 0.2), 0.03, "steel", "hard")
    c.box((0, -0.04, 0.2), (0.3, 0.07, 0.09), "olive", edge=0.03)
    return outline(c.stand(FACE[0], FACE[1], 61.0, pitch=2.0, foot=-1))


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
    """The soldier from behind, a shotgun at the hip."""
    c = Clay({"olive": "080b05 161e0d 27321a 3a4a22 52662e 6d843e 9cae62", "dark": "040405 0a0c0e 14181b 20262a 333b40 4c565c", "steel": "0c0e10 1f252a 39434a 5a676e 85949a b4c0c2",
              "cloth": "0a0d07 181e10 262e1a 364026 4a5634 667448", "wood": "140904 2a150a 452412 63371c 83502a", "lamp": ("glow", "a05010 ffb02e fff0b0"), "red": "240505 541010 8a1e16 c03c26"})
    for s in (-1, 1):
        c.limb((s * 0.13, 0.95, 0), (s * 0.21, 0.52, 0.05 * s), 0.15, 0.115, "cloth")
        c.limb((s * 0.21, 0.52, 0.05 * s), (s * 0.25, 0.12, -0.02), 0.11, 0.09, "cloth")
        c.box((s * 0.25, 0.12, 0.02), (0.1, 0.13, 0.15), "dark", edge=0.04)
        c.ball((s * 0.21, 0.52, 0.09 * s + 0.05), (0.11, 0.12, 0.09), "olive", "hard")
        c.box((s * 0.24, 0.32, -0.09), (0.075, 0.12, 0.04), "olive", edge=0.03)
        c.ball((s * 0.33, 1.47, 0), (0.17, 0.15, 0.17), "olive", "hard")
    c.ball((0, 1.05, 0), (0.24, 0.24, 0.17), "cloth")
    c.box((0, 1.33, 0), (0.27, 0.24, 0.17), "olive", edge=0.07)
    c.box((0, 0.98, 0), (0.25, 0.045, 0.185), "dark", edge=0.02)
    c.box((0, 1.33, -0.21), (0.18, 0.2, 0.09), "dark", edge=0.04)
    for s in (-1, 1):
        c.tube((s * 0.09, 1.17, -0.3), (s * 0.09, 1.47, -0.3), 0.06, "steel")
        c.tube((s * 0.09, 1.4, -0.3), (s * 0.09, 1.43, -0.3), 0.066, "red")
        c.box((s * 0.17, 0.92, -0.17), (0.06, 0.07, 0.05), "olive", edge=0.02)
    c.box((0, 1.52, -0.29), (0.05, 0.02, 0.03), "lamp", edge=0.01)
    c.ball((0, 1.72, 0.01), (0.15, 0.17, 0.17), "dark", "hard")
    c.ball((0, 1.79, -0.01), (0.19, 0.17, 0.21), "olive", "hard")
    c.box((0, 1.71, -0.02), (0.2, 0.025, 0.21), "olive", edge=0.02)
    for s in (-1, 1):
        c.box((s * 0.19, 1.69, 0.01), (0.03, 0.06, 0.05), "steel", edge=0.015)
    c.limb((0.35, 1.42, 0), (0.46, 1.12, -0.06), 0.095, 0.08, "cloth")
    c.limb((0.46, 1.12, -0.06), (0.34, 1.02, 0.2), 0.075, 0.065, "cloth")
    c.limb((-0.35, 1.42, 0.02), (-0.44, 1.16, 0.14), 0.095, 0.08, "cloth")
    c.limb((-0.44, 1.16, 0.14), (-0.62, 1.1, 0.36), 0.075, 0.065, "cloth")
    c.tube((0.5, 0.97, 0.06), (-0.98, 1.22, 0.5), 0.034, "steel")
    c.tube((-0.42, 1.09, 0.34), (-0.72, 1.14, 0.42), 0.055, "wood")
    c.box((0.24, 1.015, 0.14), (0.17, 0.055, 0.045), "dark", edge=0.02, rot=turn("y", -16) @ turn("z", -9))
    c.limb((0.5, 0.98, 0.06), (0.78, 0.86, -0.03), 0.045, 0.06, "wood", "hard")
    return outline(c.stand(250, 300, 146.0, 180.0, melt=0.025, pitch=3.0, grain=0.05, foot=2))


def beast(job):
    name, act, k, yaw, w, h, ppm = job
    figure = make_monsters.MONSTERS[name][0]
    return figure(act, k).stand(w, h, ppm, yaw, melt=0.03, pitch=-2.0 if name == "warden" else 4.0)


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
    cast = [("warden", 4, 0, -6.0, 330, 300, 80.0), ("brute", 1, 1, 24.0, 130, 140, 47.0), ("hunter", 1, 1, 30.0, 110, 120, 52.0),
            ("hunter", 3, 3, -34.0, 110, 120, 50.0), ("crawler", 0, 0, 20.0, 90, 60, 52.0), ("shooter", 1, 1, -28.0, 100, 120, 48.0), ("moth", 1, 1, 15.0, 110, 80, 48.0),
            ("moth", 3, 3, -30.0, 90, 70, 36.0)]
    at = [(255, -4), (222, 178), (296, 196), (505, 190), (358, 262), (558, 190), (196, 60), (556, 40)]
    for picture, p, much in zip(pool.map(beast, cast), at, (0.5, 0.66, 0.6, 0.6, 0.5, 0.66, 0.66, 0.74)):
        img.alpha_composite(dimmed(picture, (20, 4, 5), much, 1, (255, 132, 44)), p)
    fog = np.array(img, float)
    haze = np.exp(-(((yy - 285) / 26) ** 2)) * 0.45 * (0.5 + n)
    fog[..., :3] = fog[..., :3] * (1 - haze[..., None]) + np.array((150, 44, 16)) * haze[..., None]
    img = Image.fromarray(np.clip(fog, 0, 255).astype("uint8"), "RGBA")
    img.alpha_composite(dimmed(marine(), (12, 6, 6), 0.3, 1, (255, 150, 60)), (372, 78))
    a = np.array(img.convert("RGB"), float)
    a *= (1.0 - 0.45 * np.clip(np.hypot((xx - W / 2) / W, (yy - H / 2) / H) * 2 - 0.55, 0, 1))[..., None]
    Image.fromarray(crunch(a, 8).astype("uint8"), "RGB").save(ROOT / "ui/splash.png")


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
