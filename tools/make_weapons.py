"""Sculpts and draws the weapons in hand and everything that lies on the floor:
python tools/make_weapons.py [name ...]
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from clay import Clay, turn  # noqa: E402
from make_art import blob, outline, sheet  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent / "assets"
MODELS = Path(__file__).resolve().parent / "models"  # pictures drawn from models by render_gun.gd
GUN = "08090b 191d21 2c3237 434c52 5f6a71 828f95 a9b5b8"
MATS = {"gun": GUN, "dark": "050506 0e1012 1a1d20 2a2e32 3e4449", "glove": "120b08 2a1c15 44301f 5f4631 7c6045 9b7c5c",
        "sleeve": "0c0e0a 1d2119 31372b 474f3f 5f6954", "brass": "2c1a06 5f3c0e 96661a c8942a f0c860",
        "olive": "0b0f06 1f2912 38481f 566a2e 7a8f46 a3b56c",
        "red": "200606 4c100c 821f16 b8382a e0694a", "wood": "140a06 301a0e 55301a 7c4c2a a06c40",
        "cyan": ("glow", "0f6f80 2fc0cc 9af6f6 f0ffff"), "amber": ("glow", "a05010 ffb02e ffe9a0")}


def arm(c, hand, elbow, side):
    """A glove round something, a sleeve from below."""
    h, e = np.array(hand, float), np.array(elbow, float)
    c.limb(e, h + (e - h) * 0.28, 0.062, 0.043, "sleeve")
    c.limb(h + (e - h) * 0.3, h, 0.04, 0.037, "glove")
    c.ball(h, (0.044, 0.036, 0.05), "glove")


def fingers(c, at, side, along=0.026, r=0.0135, wrap=0.045):
    """Four fingers over an upright side, knuckles up."""
    x, y, z = at
    for i in range(4):
        zz = z - 0.04 + i * along
        c.limb((x + side * 0.01, y + 0.018, zz), (x - side * wrap * 0.4, y + 0.034, zz), r, r, "glove", "hard")
        c.limb((x - side * wrap * 0.4, y + 0.034, zz), (x - side * wrap, y + 0.01, zz), r, r * 0.9, "glove", "hard")


def pistol(kick, pump, hot):
    c = Clay(MATS)
    y, z = -0.125, -0.62
    c.box((0, y, z), (0.027, 0.026, 0.2), "gun", edge=0.008)
    c.box((0, y + 0.027, z), (0.014, 0.004, 0.2), "dark")
    c.box((0, y + 0.036, z - 0.18), (0.005, 0.012, 0.012), "amber")
    for s in (-1, 1):
        c.box((s * 0.016, y + 0.034, z + 0.18), (0.007, 0.012, 0.012), "dark")
        c.ball((s * 0.016, y + 0.037, z + 0.194), 0.0045, "amber", "hard")
        for i in range(5):
            c.box((s * 0.029, y, z + 0.1 + i * 0.018), (0.004, 0.02, 0.004), "dark")
    c.tube((0, y, z - 0.22), (0, y, z - 0.19), 0.016, "dark", inner=0.009)
    c.box((0, y - 0.004, z + 0.2), (0.02, 0.018, 0.006), "dark")
    c.box((0, y - 0.003, z + 0.207), (0.013, 0.009, 0.003), "cyan")
    c.box((0, y - 0.07, z + 0.13), (0.022, 0.06, 0.035), "dark", rot=turn("x", -14))
    arm(c, (0.012, y - 0.085, z + 0.15), (0.17, y - 0.28, z + 0.44), 1)
    fingers(c, (0.02, y - 0.075, z + 0.14), 1, 0.02, 0.0125, 0.045)
    c.limb((0.034, y - 0.035, z + 0.15), (0.03, y - 0.022, z + 0.05), 0.014, 0.011, "glove", "hard")
    return c


def shotgun(kick, pump, hot):
    """Three barrels side by side and a drum: the scattergun."""
    c = Clay(MATS)
    y, z = -0.15, -0.7
    for x, dy in ((-0.034, 0), (0.034, 0), (0, 0.024)):
        c.tube((x, y + dy, z - 0.36), (x, y + dy, z + 0.2), 0.0245, "gun", inner=0.015)
        c.tube((x, y + dy, z - 0.366), (x, y + dy, z - 0.32), 0.03, "dark", inner=0.016)
    c.box((0, y + 0.054, z - 0.34), (0.005, 0.01, 0.008), "amber")
    for zz in (-0.16, 0.06):
        c.box((0, y + 0.004, z + zz), (0.064, 0.034, 0.012), "dark", edge=0.01)
    c.box((0, y - 0.01, z + 0.25), (0.054, 0.034, 0.07), "gun", edge=0.014)
    c.box((0, y + 0.026, z + 0.25), (0.018, 0.004, 0.05), "dark")
    for i in range(3):
        c.tube((0.05, y + 0.006, z + 0.2 + i * 0.038), (0.068, y + 0.006, z + 0.2 + i * 0.038), 0.014, "red")
        c.tube((0.064, y + 0.006, z + 0.2 + i * 0.038), (0.071, y + 0.006, z + 0.2 + i * 0.038), 0.0145, "brass")
    slide = -0.1 + pump * 0.14
    c.box((0, y - 0.036, z + slide), (0.072, 0.034, 0.1), "wood", edge=0.016)
    for i in range(5):
        c.box((0, y - 0.045, z + slide - 0.07 + i * 0.035), (0.075, 0.028, 0.005), "dark")
    arm(c, (-0.06, y - 0.075, z + slide + 0.02), (-0.2, y - 0.36, z + slide + 0.3), -1)
    fingers(c, (-0.08, y - 0.05, z + slide + 0.0), -1, 0.03, 0.0165, 0.0)
    c.limb((0, y - 0.03, z + 0.36), (0.05, y - 0.13, z + 0.5), 0.034, 0.044, "wood", "hard")
    arm(c, (0.046, y - 0.092, z + 0.39), (0.2, y - 0.3, z + 0.6), 1)
    return c


def shotgun_hands(i, over):
    """The left hand on the pump of the model's frame i: the arm under the gun, or the fingers over it."""
    f = json.loads((MODELS / "shotgun_hands.json").read_text())["frames"][i]
    palm, side, along = (np.array(f[k], float) for k in ("palm", "side", "along"))
    c = Clay(MATS)
    if over:
        for k in range(4):  # from under the pump up its side
            a = palm + along * (k - 1.5) * 0.03
            b = side + along * (k - 1.5) * 0.03
            c.limb(a + (b - a) * 0.45, a + (b - a) * 0.8, 0.013, 0.012, "glove", "hard")
    else:
        arm(c, palm, palm + np.array([-0.17, -0.3, 0.3]), -1)
        c.limb(palm, palm + (side - palm) * 0.35, 0.03, 0.03, "glove")
    return c


def rifle(kick, pump, hot):
    """A stubby automatic with a coil shroud and a counter on its back."""
    c = Clay(MATS)
    y, z = -0.14, -0.68
    c.tube((0, y + 0.004, z - 0.36), (0, y + 0.004, z), 0.014, "dark", inner=0.008)
    c.tube((0, y + 0.004, z - 0.33), (0, y + 0.004, z - 0.02), 0.026, "gun", inner=0.018)
    for i in range(6):
        c.tube((0, y + 0.004, z - 0.31 + i * 0.05), (0, y + 0.004, z - 0.293 + i * 0.05), 0.0315, "dark")
    c.box((0, y - 0.004, z + 0.15), (0.042, 0.044, 0.17), "gun", edge=0.012)
    c.box((0, y + 0.048, z + 0.1), (0.012, 0.016, 0.17), "dark")
    for s in (-1, 1):
        c.box((s * 0.043, y + 0.008, z + 0.12), (0.006, 0.012, 0.12), "dark")
        c.box((s * 0.046, y - 0.022, z + 0.16), (0.005, 0.006, 0.09), "amber")
    c.box((0, y + 0.074, z - 0.04), (0.004, 0.012, 0.008), "amber")
    c.box((0, y + 0.006, z + 0.325), (0.032, 0.026, 0.006), "dark")
    c.box((0, y + 0.01, z + 0.334), (0.024, 0.015, 0.003), "amber")
    c.box((-0.066, y - 0.016, z + 0.13), (0.035, 0.03, 0.045), "brass", edge=0.012)
    c.box((0, y - 0.05, z - 0.06), (0.03, 0.016, 0.08), "dark", edge=0.01)
    arm(c, (-0.02, y - 0.07, z - 0.04), (-0.17, y - 0.36, z + 0.2), -1)
    fingers(c, (-0.034, y - 0.055, z - 0.05), -1, 0.025, 0.0145, 0.0)
    c.box((0.0, y - 0.08, z + 0.24), (0.02, 0.05, 0.028), "dark", rot=turn("x", -14))
    arm(c, (0.016, y - 0.085, z + 0.26), (0.18, y - 0.29, z + 0.5), 1)
    fingers(c, (0.024, y - 0.075, z + 0.25), 1, 0.02, 0.013, 0.045)
    return c


def lance(kick, pump, hot):
    """The volt lance: two prongs with a caged discharge between them."""
    c = Clay(MATS)
    y, z = -0.15, -0.7
    for s in (-1, 1):
        c.limb((s * 0.05, y, z + 0.12), (s * 0.068, y + 0.012, z - 0.16), 0.02, 0.017, "gun", "hard")
        c.limb((s * 0.068, y + 0.012, z - 0.16), (s * 0.03, y + 0.02, z - 0.4), 0.017, 0.006, "gun", "hard")
        for i in range(4):
            c.ball((s * (0.054 + i * 0.004), y + 0.004, z + 0.06 - i * 0.06), 0.0255, "brass", "hard")
    r = [0.02, 0.034, 0.014][hot]
    for i in range(4):
        c.ball((0, y + 0.012, z - 0.28 + i * 0.1), r * (0.7 + 0.15 * i), "cyan", "hard")
    c.limb((0, y + 0.012, z - 0.28), (0, y + 0.012, z + 0.1), r * 0.4, r * 0.5, "cyan", "hard")
    c.box((0, y - 0.004, z + 0.22), (0.07, 0.046, 0.12), "gun", edge=0.02)
    c.box((0, y + 0.04, z + 0.22), (0.034, 0.012, 0.1), "dark", edge=0.006)
    for i in range(3):
        c.box((0, y + 0.05, z + 0.16 + i * 0.06), (0.026, 0.006, 0.016), "cyan")
    c.box((0, y, z + 0.34), (0.05, 0.034, 0.012), "dark", edge=0.01)
    c.tube((0, y, z + 0.345), (0, y, z + 0.356), 0.024, "cyan")
    for s in (-1, 1):
        c.limb((s * 0.078, y - 0.01, z + 0.12), (s * 0.084, y - 0.02, z + 0.3), 0.014, 0.014, "red", "hard")
    arm(c, (-0.066, y - 0.056, z + 0.12), (-0.18, y - 0.36, z + 0.36), -1)
    fingers(c, (-0.075, y - 0.035, z + 0.11), -1, 0.027, 0.0155, 0.0)
    arm(c, (0.05, y - 0.07, z + 0.31), (0.22, y - 0.29, z + 0.56), 1)
    return c


def launcher(kick, pump, hot):
    """A short wide barrel over a drum of five charges, welded from pipes."""
    c = Clay(MATS)
    y, z = -0.15, -0.68
    c.tube((0, y + 0.048, z - 0.3), (0, y + 0.048, z + 0.1), 0.054, "gun", inner=0.04)
    for zz in (-0.305, -0.14, 0.02):
        c.tube((0, y + 0.048, z + zz), (0, y + 0.048, z + zz + 0.035), 0.06, "dark", inner=0.041)
    c.tube((0, y + 0.048, z - 0.06), (0, y + 0.048, z - 0.035), 0.0545, "olive")
    c.box((0, y + 0.112, z - 0.28), (0.005, 0.014, 0.008), "amber")
    for s in (-1, 1):
        c.box((s * 0.02, y + 0.07, z + 0.2), (0.006, 0.016, 0.012), "dark")
    c.tube((0, y - 0.034, z + 0.07), (0, y - 0.034, z + 0.21), 0.084, "olive", inner=0.02)
    for i in range(5):
        a = np.radians(i * 72 + 90 + pump * 72)
        x, dy = np.cos(a) * 0.056, np.sin(a) * 0.056
        c.tube((x, y - 0.034 + dy, z + 0.2), (x, y - 0.034 + dy, z + 0.222), 0.023, "brass")
        c.ball((x, y - 0.034 + dy, z + 0.222), 0.011, "amber", "hard")
        c.limb((x * 1.62, y - 0.034 + dy * 1.62, z + 0.08), (x * 1.62, y - 0.034 + dy * 1.62, z + 0.2), 0.012, 0.012, "dark", "hard")
    c.box((0, y - 0.04, z + 0.28), (0.04, 0.04, 0.055), "gun", edge=0.012)
    c.box((0, y + 0.002, z + 0.28), (0.018, 0.005, 0.045), "dark")
    c.box((0, y - 0.06, z - 0.08), (0.034, 0.02, 0.07), "wood", edge=0.012)
    arm(c, (-0.024, y - 0.085, z - 0.06), (-0.18, y - 0.36, z + 0.2), -1)
    fingers(c, (-0.04, y - 0.066, z - 0.07), -1, 0.027, 0.0155, 0.0)
    c.box((0, y - 0.09, z + 0.3), (0.02, 0.05, 0.028), "dark", rot=turn("x", -14))
    arm(c, (0.016, y - 0.098, z + 0.32), (0.18, y - 0.3, z + 0.56), 1)
    fingers(c, (0.024, y - 0.088, z + 0.31), 1, 0.02, 0.0135, 0.045)
    return c


FIRE = ["ffffff", "fff2a8", "ffc23c", "f07a18"]
COLD = ["ffffff", "c8ffff", "4fdcec", "1a8aa8"]
# name: figure, size, where the muzzle is in the picture, its colours, frames: (kick, pump, hot, flash)
HELD = {
    "pistol": (pistol, (120, 104), (60, 20), FIRE, [(0, 0, 0, 0), (1, 0, 1, 15), (1.6, 0, 1, 9), (0.6, 0, 0, 0)]),
    # the gun itself comes from tools/models (render_gun.gd draws the same frames), the arm from shotgun_hands
    "shotgun": (shotgun, (144, 104), (72, 21), FIRE, [(0, 0, 0, 0), (1.4, 0, 1, 24), (2.4, 0, 1, 15), (1.4, 0.15, 0, 0),
                                                       (0.8, 0.55, 0, 0), (0.5, 1, 0, 0), (0.3, 0.6, 0, 0), (0.1, 0.15, 0, 0)]),
    "rifle": (rifle, (144, 104), (72, 21), FIRE, [(0, 0, 0, 0), (0.5, 0, 1, 14), (0.9, 0, 1, 10)]),
    "lance": (lance, (144, 104), (72, 24), COLD, [(0, 0, 0, 0), (0.8, 0, 1, 22), (1.6, 0, 1, 14), (0.8, 0, 2, 0), (0.2, 0, 2, 0)]),
    "launcher": (launcher, (144, 104), (72, 13), FIRE, [(0, 0, 0, 0), (1.6, 0, 1, 19), (2.8, 0, 1, 12), (1.6, 0.35, 0, 0), (0.7, 0.75, 0, 0)]),
}


def held(job):
    name, i = job
    f, (w, h), muzzle, colors, frames = HELD[name]
    kick, pump, hot, flash = frames[i]
    if name == "shotgun":
        gun = shotgun_hands(i, False).in_hand(w, h)
        gun.alpha_composite(Image.open(MODELS / "shotgun_gun.png").convert("RGBA").crop((i * w, 0, i * w + w, h)))
        gun.alpha_composite(shotgun_hands(i, True).in_hand(w, h))
        gun = outline(gun)
    else:
        gun = outline(f(kick, pump, hot).in_hand(w, h, shift=(0, -0.006 * kick, 0.035 * kick)))
    img = Image.new("RGBA", (w, h))
    if flash:
        fire = blob(56, flash, 20 + i, colors, 0, 0.9)
        x, y = muzzle[0] - 28, muzzle[1] - 28 + int(kick * 2)
        img.alpha_composite(fire.crop((0, max(0, -y), 56, 56)), (x, max(0, y)))
    img.alpha_composite(gun)
    return job, img


# ---------- things on the floor, 48 pixels a metre ----------

def medkit(big):
    c = Clay({"white": "23211f 55524c 8f8b82 c2beb2 ecebe2", "green": ("glow", "147a44 2fc878 a8ffca"), "dark": "0c0d0e 1e2124 363c40"})
    k = 1.0 if big else 0.7
    c.box((0, 0.18 * k, 0), (0.27 * k, 0.17 * k, 0.13), "white", edge=0.03)
    c.box((0, 0.375 * k, 0), (0.1 * k, 0.03, 0.03), "dark")
    c.box((0, 0.18 * k, 0.13), (0.028 * k, 0.1 * k, 0.03), "green", "paint", edge=0)
    c.box((0, 0.18 * k, 0.13), (0.1 * k, 0.028 * k, 0.03), "green", "paint", edge=0)
    return c


def armor(plate="0c1618 1c3438 2f585e 4a838a 74b0b4 aadcdc"):
    c = Clay({"plate": plate, "dark": "08090a 16191b 2a2f32", "glow": ("glow", "2fc0cc 9af6f6")})
    c.box((0, 0.24, 0), (0.2, 0.22, 0.1), "plate", edge=0.07)
    c.box((0, 0.1, 0), (0.21, 0.025, 0.11), "dark", edge=0.02)
    for s in (-1, 1):
        c.box((s * 0.14, 0.47, 0), (0.055, 0.08, 0.08), "dark", edge=0.02)
        c.box((s * 0.25, 0.42, 0), (0.07, 0.09, 0.1), "plate", edge=0.03, rot=turn("z", s * 14))
        c.box((s * 0.1, 0.2, 0.12), (0.06, 0.012, 0.06), "dark", "paint", edge=0)
        c.box((s * 0.1, 0.28, 0.12), (0.06, 0.012, 0.06), "dark", "paint", edge=0)
    c.box((0, 0.36, 0.1), (0.04, 0.03, 0.02), "glow")
    return c


def shells():
    c = Clay({"red": MATS["red"], "brass": MATS["brass"], "box": MATS["wood"]})
    for i in range(5):
        x = -0.18 + i * 0.09
        c.tube((x, 0.06, 0), (x, 0.28, 0), 0.04, "red")
        c.tube((x, 0.02, 0), (x, 0.08, 0), 0.043, "brass")
    c.box((0, 0.06, 0.03), (0.25, 0.05, 0.08), "box", edge=0.012)
    return c


def bullets():
    c = Clay({"box": "10130c 262c1c 414a30 5f6b46 828f62", "brass": MATS["brass"], "dark": MATS["dark"]})
    c.box((0, 0.14, 0), (0.2, 0.13, 0.11), "box", edge=0.02)
    c.box((0, 0.14, 0.11), (0.2, 0.02, 0.02), "dark", "paint", edge=0)
    for i in range(6):
        c.limb((-0.15 + i * 0.06, 0.26, 0), (-0.15 + i * 0.06, 0.35, 0), 0.024, 0.012, "brass", "hard")
    return c


def cell():
    c = Clay({"gun": GUN, "cyan": MATS["cyan"], "dark": MATS["dark"]})
    c.tube((0, 0.04, 0), (0, 0.38, 0), 0.085, "cyan")
    for y in (0.0, 0.17, 0.34):
        c.tube((0, y, 0), (0, y + 0.07, 0), 0.115, "gun")
    c.box((0, 0.43, 0), (0.05, 0.03, 0.03), "dark")
    return c


def key(color):
    ramps = {"red": ("glow", "a01810 ff4a2a ffb090"), "blue": ("glow", "1848c0 4a90ff b8dcff")}
    c = Clay({"body": "121416 2b3034 4a5358 737f84 a2aeb0", "lit": ramps[color], "dark": MATS["dark"]})
    c.box((0, 0.3, 0), (0.13, 0.2, 0.03), "body", edge=0.015)
    c.box((0, 0.36, 0.03), (0.09, 0.09, 0.02), "lit", "paint", edge=0)
    c.box((0, 0.2, 0.03), (0.09, 0.02, 0.02), "lit", "paint", edge=0)
    c.box((0, 0.14, 0.03), (0.06, 0.015, 0.02), "dark", "paint", edge=0)
    return c


def charge(lit=True):
    """One charge of the launcher in the air."""
    c = Clay({"olive": MATS["olive"], "brass": MATS["brass"], "amber": MATS["amber"], "dark": MATS["dark"]})
    c.tube((0, 0.06, 0), (0, 0.2, 0), 0.075, "olive")
    c.ball((0, 0.21, 0), (0.07, 0.05, 0.07), "brass", "hard")
    c.tube((0, 0.1, 0), (0, 0.14, 0), 0.082, "dark")
    c.ball((0, 0.25, 0), 0.034, "amber" if lit else "dark", "hard")
    return c


def grenades():
    c = Clay({"olive": MATS["olive"], "brass": MATS["brass"], "amber": MATS["amber"], "box": MATS["wood"], "dark": MATS["dark"]})
    for i in range(3):
        x = -0.15 + i * 0.15
        c.tube((x, 0.08, 0), (x, 0.28, 0), 0.062, "olive")
        c.ball((x, 0.29, 0), (0.058, 0.045, 0.058), "brass", "hard")
        c.ball((x, 0.335, 0), 0.024, "amber", "hard")
    c.box((0, 0.08, 0.02), (0.25, 0.07, 0.1), "box", edge=0.014)
    c.box((0, 0.08, 0.125), (0.1, 0.03, 0.01), "dark", "paint", edge=0)
    return c


THINGS = {"medkit_small": (lambda: medkit(False), (32, 24)), "medkit": (lambda: medkit(True), (36, 28)), "armor": (armor, (40, 34)),
          "armor_big": (lambda: armor("1c0c06 4a2410 8a4a18 c07a24 e8a83c ffdc80"), (40, 34)),
          "shells": (shells, (32, 22)), "bullets": (bullets, (28, 24)), "cells": (cell, (20, 28)), "grenades": (grenades, (32, 24)),
          "key_red": (lambda: key("red"), (24, 30)), "key_blue": (lambda: key("blue"), (24, 30))}


def side_view(figure):
    """The held figure without its arms, turned to lie along the floor."""
    c = figure(0, 0, 0)
    gone = {c.names.index("glove"), c.names.index("sleeve")}
    c.parts = [p for p in c.parts if p[1] not in gone]
    return c.stand(64, 26, 62.0, 90.0, (np.eye(3), np.array([0, 0.33, 0.62])), pitch=14, foot=1)


def thing(name):
    if name in THINGS:
        f, (w, h) = THINGS[name]
        return name, outline(f().stand(w, h, 48.0, 18.0, foot=2, pitch=16))
    if name == "gun_shotgun":
        return name, outline(Image.open(MODELS / "gun_shotgun_side.png").convert("RGBA"))
    return name, outline(side_view(HELD[name[4:]][0]))


def effects():
    def bolt(seed, r):
        return blob(24, r, seed, ["ffffff", "d8ffff", "5ce6e6", "18808f"], 0, 0.5)
    cold = [["ffffff", "9af6f6", "2fc0cc"], ["9af6f6", "2fc0cc", "125a68"], ["2fc0cc", "125a68"], ["125a68", "0a3038"]]
    blood = [["8a1c14", "5c100c", "36080a"], ["7a1812", "4c0c0c", "2c0608"], ["6a1410", "3c0a0a"], ["4c0c0c", "2c0608"]]
    sheet([bolt(41, 8), bolt(42, 9.5)]).save(ROOT / "sprites/bolt.png")
    sheet([blob(20, r, 50 + i, cold[i], [0, 0.1, 0.4, 0.6][i], 0.7) for i, r in enumerate((5, 8, 9, 9))]).save(ROOT / "sprites/spark.png")
    sheet([blob(20, r, 60 + i, blood[i], [0, 0.3, 0.5, 0.66][i], 0.8) for i, r in enumerate((4.5, 7, 8.5, 9))]).save(ROOT / "sprites/blood.png")


def main(names):
    guns = [n for n in HELD if not names or n in names]
    things = [n for n in [*THINGS, "gun_shotgun", "gun_rifle", "gun_lance", "gun_launcher"] if not names or n in names]
    with ProcessPoolExecutor(8) as pool:
        frames = dict(pool.map(held, [(n, i) for n in guns for i in range(len(HELD[n][4]))]))
        for n in guns:
            sheet([frames[n, i] for i in range(len(HELD[n][4]))]).save(ROOT / f"weapons/{n}.png")
        for n, img in pool.map(thing, things):
            img.save(ROOT / f"sprites/{n}.png")
    effects()
    sheet([outline(charge(k).stand(16, 18, 48.0, 25.0, foot=2, pitch=16)) for k in (True, False)]).save(ROOT / "sprites/charge.png")
    print("weapons:", *guns, "\nthings:", *things)


if __name__ == "__main__":
    main(sys.argv[1:])
