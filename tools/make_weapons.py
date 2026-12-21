"""Draws the weapons in hand (from the pictures render_guns.gd takes of their models)
and sculpts everything that lies on the floor:
python tools/make_weapons.py [name ...]
"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from clay import Clay, turn  # noqa: E402
from make_art import blob, outline, sheet  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent / "assets"
MODELS = Path(__file__).resolve().parent / "models"  # pictures drawn from models by render_guns.gd
GUN = "08090b 191d21 2c3237 434c52 5f6a71 828f95 a9b5b8"
MATS = {"gun": GUN, "dark": "050506 0e1012 1a1d20 2a2e32 3e4449",
        "brass": "2c1a06 5f3c0e 96661a c8942a f0c860",
        "olive": "0b0f06 1f2912 38481f 566a2e 7a8f46 a3b56c",
        "red": "200606 4c100c 821f16 b8382a e0694a", "wood": "140a06 301a0e 55301a 7c4c2a a06c40",
        "cyan": ("glow", "0f6f80 2fc0cc 9af6f6 f0ffff"), "amber": ("glow", "a05010 ffb02e ffe9a0")}


FIRE = ["ffffff", "fff2a8", "ffc23c", "f07a18"]
COLD = ["ffffff", "c8ffff", "4fdcec", "1a8aa8"]
# name: size, where the muzzle is in the picture, the flash's colours, frames: (kick, flash size).
# The guns and hands are drawn from 3D models by render_guns.gd, frame by frame as listed there.
HELD = {
    "pistol": ((180, 156), (90, 31), FIRE, [(0, 0), (1, 23), (1.6, 13), (0.6, 0)]),
    "shotgun": ((216, 156), (108, 29), FIRE, [(0, 0), (1.4, 36), (2.4, 22), (1.2, 0), (0.6, 0), (0.4, 0), (0.2, 0), (0.1, 0)]),
    "rifle": ((216, 156), (108, 36), FIRE, [(0, 0), (0.5, 21), (0.9, 15)]),
    "lance": ((216, 156), (108, 33), COLD, [(0, 0), (0.8, 33), (1.6, 21), (0.8, 0), (0.2, 0)]),
    "launcher": ((216, 156), (108, 24), FIRE, [(0, 0), (1.6, 28), (2.8, 18), (1.6, 0), (0.7, 0)]),
}


def held(job):
    name, i = job
    (w, h), muzzle, colors, frames = HELD[name]
    kick, flash = frames[i]
    gun = outline(Image.open(MODELS / f"{name}_gun.png").convert("RGBA").crop((i * w, 0, i * w + w, h)))
    img = Image.new("RGBA", (w, h))
    if flash:
        fire = blob(84, flash, 20 + i, colors, 0, 0.9)
        x, y = muzzle[0] - 42, muzzle[1] - 42 + int(kick * 3)
        img.alpha_composite(fire.crop((0, max(0, -y), 84, 84)), (x, max(0, y)))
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


def thing(name):
    if name in THINGS:
        f, (w, h) = THINGS[name]
        return name, outline(f().stand(w, h, 48.0, 18.0, foot=2, pitch=16))
    return name, outline(Image.open(MODELS / f"{name}_side.png").convert("RGBA"))  # a gun, from its model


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
        frames = dict(pool.map(held, [(n, i) for n in guns for i in range(len(HELD[n][3]))]))
        for n in guns:
            sheet([frames[n, i] for i in range(len(HELD[n][3]))]).save(ROOT / f"weapons/{n}.png")
        for n, img in pool.map(thing, things):
            img.save(ROOT / f"sprites/{n}.png")
    icons = [outline(Image.open(MODELS / f"{n}_icon.png").convert("RGBA")) for n in HELD]  # for the panel, by their numbers
    (ROOT / "ui").mkdir(exist_ok=True)
    sheet(icons).save(ROOT / "ui/weapons.png")
    effects()
    sheet([outline(charge(k).stand(16, 18, 48.0, 25.0, foot=2, pitch=16)) for k in (True, False)]).save(ROOT / "sprites/charge.png")
    print("weapons:", *guns, "\nthings:", *things)


if __name__ == "__main__":
    main(sys.argv[1:])
