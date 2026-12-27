"""Sculpts what lies on the floor and draws what flies and burns:
python tools/make_things.py [name ... | look FILE]

Things have PPM pixels to the metre and a second picture, NAME_n.png, for the lamps
(see make_monsters.py). The effects are made of balls of fire and smoke, frame by
frame; scripts/game/battle.gd knows how many frames and how many metres they have.
"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from clay import BAYER, Clay, turn  # noqa: E402
from make_art import noise, outline, rgb, rim, rng, sheet  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "assets/sprites"
PPM = 72

PAINT = {
    "gun": "08090b 191d21 2c3237 434c52 5f6a71 828f95 a9b5b8", "dark": "050506 0e1012 1a1d20 2a2e32 3e4449",
    "steel": "1c2024 343c41 525d64 74828a 9aa8ad c2cfd1 e8f0ee", "brass": "2c1a06 5f3c0e 96661a c8942a f0c860",
    "olive": "0b0f06 1f2912 38481f 566a2e 7a8f46 a3b56c", "drab": "0a0d08 1a2114 2c3622 424e32 5c6946 7c8862", "red": "200606 4c100c 821f16 b8382a e0694a",
    "yellow": "2e2004 5e420a 96700e c89a1c ecc244 fff0a0", "white": "23211f 55524c 8f8b82 c2beb2 ecebe2",
    "wood": "140a06 301a0e 55301a 7c4c2a a06c40", "teal": "0c1618 1c3438 2f585e 4a838a 74b0b4 aadcdc",
    "gold": "1c0c06 4a2410 8a4a18 c07a24 e8a83c ffdc80", "rubber": "070809 101214 1b1f22 292e32 3b4247",
    "cyan": ("glow", "0f6f80 2fc0cc 9af6f6 f0ffff"), "amber": ("glow", "a05010 ffb02e ffe9a0"), "green": ("glow", "147a44 2fc878 a8ffca"),
    "ruby": ("glow", "a01810 ff4a2a ffb090"), "sapphire": ("glow", "1848c0 4a90ff b8dcff"),
    "flesh": "1c0c0a 40201a 6c3c30 966050 bc8874 d8ac98", "meat": "1a0403 3e0a08 6c1410 96241c c04436", "cloth": "0a0c0e 171b1f 272d32 3a4248 525c62",
    "rust": "160a06 2e160c 4c2614 6c3a1e 8c5430 a87048", "bone": "2a241a 5a5040 8c8068 bcb094 e4dcc4",
    "brine": ("glow", "0a3a1c 125c2a 1c8a3c 34b858 6ae08a"), "coal": ("glow", "3a0a04 7c1c08 d04a10 ff9a30 ffe08a"),
    "stone": "16171a 2c2e32 474a4f 666a6e 878b8c a8aba8", "ice": "0c2436 1a4a68 2f7c9e 5cb0cc 9cdcec e2fbff", "frost": ("glow", "1c5a80 3a9cc8 9ae4ff"),
    "violet": ("glow", "3a0a6c 8a34e0 d8a0ff"), "plasma": ("glow", "0b5468 0b5468 0b5468 0b5468 1888a2 36c2d0 86eeee f0ffff"), "hot": ("glow", "7ceef2 c8ffff ffffff"),
}


# ---------- on the floor ----------

def medkit(c, big):
    k = 1.0 if big else 0.72
    c.box((0, 0.18 * k, 0), (0.27 * k, 0.17 * k, 0.12), "white", edge=0.03)
    c.box((0, 0.235 * k, 0), (0.274 * k, 0.008, 0.124), "dark", edge=0.003)  # where it opens
    for s in (-1, 1):
        c.box((s * 0.17 * k, 0.24 * k, 0.12), (0.025 * k, 0.034 * k, 0.012), "steel", edge=0.004)
        for y in (0.045, 0.315):
            c.ball((s * 0.235 * k, y * k, 0.112), 0.012, "steel", "hard")
        c.limb((s * 0.085 * k, 0.345 * k, 0), (s * 0.07 * k, 0.405 * k, 0), 0.014, 0.014, "dark", "hard")
    c.limb((-0.07 * k, 0.405 * k, 0), (0.07 * k, 0.405 * k, 0), 0.017, 0.017, "rubber", "hard")
    c.box((0, 0.155 * k, 0.12), (0.032 * k, 0.1 * k, 0.012), "green", edge=0.003)
    c.box((0, 0.155 * k, 0.12), (0.1 * k, 0.032 * k, 0.012), "green", edge=0.003)


def armor(c, plate):
    c.box((0, 0.25, -0.02), (0.19, 0.23, 0.085), "rubber", edge=0.06)
    for s in (-1, 1):
        c.box((s * 0.092, 0.33, 0.055), (0.085, 0.105, 0.045), plate, edge=0.03, rot=turn("y", s * 12))
        c.box((s * 0.125, 0.475, 0.0), (0.042, 0.06, 0.075), "dark", edge=0.018)
        c.ball((s * 0.255, 0.43, 0), (0.082, 0.085, 0.1), plate, "hard")
        c.box((s * 0.262, 0.372, 0), (0.075, 0.012, 0.096), "gun", edge=0.006, rot=turn("z", s * -10))
        c.box((s * 0.205, 0.16, 0.0), (0.02, 0.09, 0.075), "dark", edge=0.01)
        c.box((s * 0.215, 0.18, 0.05), (0.014, 0.022, 0.03), "steel", edge=0.004)
    for i, (y, w) in enumerate(((0.185, 0.15), (0.12, 0.135), (0.058, 0.12))):  # the plates over the belly
        c.box((0, y, 0.05), (w, 0.028, 0.045), plate, edge=0.014)
    c.box((0, 0.335, 0.098), (0.034, 0.03, 0.012), "gun", edge=0.005)
    c.box((0, 0.335, 0.108), (0.022, 0.018, 0.008), "cyan", edge=0.003)


def shells(c):
    for row, z in ((0, -0.045), (1, 0.05)):
        for i in range(4):
            x = -0.15 + i * 0.1 + (0.01 if row else 0)
            top = 0.27 - row * 0.05
            c.tube((x, 0.06, z), (x, top, z), 0.041, "red")
            c.tube((x, top - 0.005, z), (x, top + 0.055, z), 0.044, "brass")
            c.tube((x, top + 0.05, z), (x, top + 0.058, z), 0.017, "steel")
    c.box((0, 0.065, 0.01), (0.235, 0.06, 0.12), "wood", edge=0.012)
    for x in (-0.18, 0.18):
        c.box((x, 0.065, 0.01), (0.02, 0.064, 0.124), "gun", edge=0.006)
    c.box((0, 0.065, 0.13), (0.075, 0.03, 0.006), "yellow", edge=0.002)


def bullets(c):
    c.box((0, 0.12, 0), (0.2, 0.115, 0.1), "olive", edge=0.018)
    c.box((0, 0.232, -0.045), (0.206, 0.016, 0.06), "olive", edge=0.008)
    c.box((0, 0.205, 0.0), (0.204, 0.008, 0.104), "dark", edge=0.003)
    c.box((0, 0.115, 0.1), (0.13, 0.03, 0.006), "yellow", edge=0.002)
    for i in range(5):
        c.box((-0.09 + i * 0.045, 0.115, 0.107), (0.008, 0.017, 0.004), "dark", edge=0.001)
    for s in (-1, 1):
        c.box((s * 0.178, 0.15, 0.1), (0.016, 0.05, 0.012), "steel", edge=0.004)
    for i in range(7):  # the belt hangs out over the edge
        x, y = -0.15 + i * 0.05, 0.262 + 0.018 * np.sin(i * 1.4)
        c.limb((x, y - 0.03, 0.04), (x, y + 0.05, 0.03), 0.0175, 0.016, "brass", "hard")
        c.limb((x, y + 0.05, 0.03), (x, y + 0.092, 0.027), 0.0135, 0.004, "steel", "hard")


def cells(c):
    c.tube((0, 0.05, 0), (0, 0.38, 0), 0.082, "plasma")
    for a in (0, 120, 240):
        with c.put(turn("y", a), (0, 0, 0)):
            c.limb((-0.028, 0.1, 0.082), (0.02, 0.17, 0.082), 0.008, 0.012, "hot", "paint")
            c.limb((0.02, 0.17, 0.082), (-0.018, 0.25, 0.082), 0.012, 0.012, "hot", "paint")
            c.limb((-0.018, 0.25, 0.082), (0.014, 0.34, 0.082), 0.012, 0.007, "hot", "paint")
    for y, h, r in ((0.0, 0.065, 0.112), (0.065, 0.018, 0.098), (0.35, 0.018, 0.098), (0.368, 0.052, 0.112)):
        c.tube((0, y, 0), (0, y + h, 0), r, "gun" if r > 0.1 else "steel")
    for a in (25, 155):
        x, z = np.cos(np.radians(a)) * 0.092, np.sin(np.radians(a)) * 0.092
        c.limb((x, 0.06, z), (x, 0.36, z), 0.013, 0.013, "steel", "hard")
    c.tube((0, 0.42, 0), (0, 0.45, 0), 0.05, "brass")
    c.box((0, 0.03, 0.11), (0.05, 0.016, 0.008), "yellow", edge=0.002)


def key(c, light):
    c.box((0, 0.3, 0), (0.135, 0.2, 0.022), "gun", edge=0.018)
    c.box((0, 0.3, 0.014), (0.115, 0.178, 0.014), "dark", edge=0.01)
    c.box((0, 0.385, 0.026), (0.09, 0.066, 0.01), light, edge=0.006)
    c.box((0, 0.265, 0.026), (0.095, 0.012, 0.008), light, edge=0.003)
    c.box((-0.055, 0.185, 0.026), (0.035, 0.035, 0.008), "brass", edge=0.004)
    for y in (0.17, 0.2):
        c.box((0.045, y, 0.026), (0.042, 0.007, 0.006), "steel", edge=0.002)
    c.tube((0, 0.47, -0.01), (0, 0.47, 0.03), 0.02, "steel")


def rage(c):
    """A heart torn out, still beating, in a cage of iron."""
    c.ball((-0.05, 0.27, 0), (0.105, 0.12, 0.1), "meat")
    c.ball((0.06, 0.29, 0), (0.09, 0.1, 0.09), "meat")
    c.limb((0, 0.26, 0), (0.02, 0.12, 0.01), 0.1, 0.035, "meat")
    for x, y, z in ((-0.06, 0.29, 0.085), (0.05, 0.24, 0.08), (0.0, 0.18, 0.07)):
        c.ball((x, y, z), 0.032, "ruby", "hard")
    c.limb((-0.03, 0.36, 0), (-0.08, 0.47, 0), 0.03, 0.022, "flesh")
    c.limb((0.05, 0.36, 0), (0.09, 0.45, -0.02), 0.026, 0.02, "meat")
    for a in range(0, 360, 60):
        x, z = np.cos(np.radians(a)) * 0.17, np.sin(np.radians(a)) * 0.17
        c.limb((x * 0.75, 0.05, z * 0.75), (x, 0.25, z), 0.011, 0.011, "rust", "hard")
        c.limb((x, 0.25, z), (x * 0.5, 0.42, z * 0.5), 0.011, 0.008, "rust", "hard")
    c.tube((0, 0.0, 0), (0, 0.05, 0), 0.15, "gun")


def part(c):
    """A piece of a weapon: a toothed ring of brass on a steel block, with a red handle."""
    c.box((0, 0.1, 0), (0.15, 0.05, 0.085), "gun", edge=0.014)
    c.box((0, 0.155, 0), (0.125, 0.014, 0.07), "steel", edge=0.006)
    c.tube((-0.03, 0.27, -0.05), (-0.03, 0.27, 0.05), 0.095, "brass")
    for a in range(0, 360, 45):
        x, y = np.cos(np.radians(a)), np.sin(np.radians(a))
        c.limb((-0.03 + x * 0.09, 0.27 + y * 0.09, 0), (-0.03 + x * 0.125, 0.27 + y * 0.125, 0), 0.026, 0.02, "brass", "hard")
    c.tube((-0.03, 0.27, -0.06), (-0.03, 0.27, 0.062), 0.045, "steel")
    c.tube((-0.03, 0.27, 0.05), (-0.03, 0.27, 0.066), 0.022, "dark", "paint")
    c.limb((0.105, 0.16, 0), (0.125, 0.33, 0), 0.02, 0.02, "steel", "hard")
    c.limb((0.125, 0.33, 0), (0.13, 0.4, 0), 0.03, 0.03, "ruby", "hard")


def ward(c):
    """A ball of cold light held by a ring of steel."""
    c.ball((0, 0.27, 0), 0.115, "plasma", "hard")
    c.ball((0, 0.27, 0.07), 0.06, "hot", "hard")
    for tilt in (0, 60, 120):
        with c.put(turn("z", tilt), (0, 0.27, 0)):
            for k in range(16):
                a, b = 2 * np.pi * k / 16, 2 * np.pi * (k + 1) / 16
                c.limb((np.cos(a) * 0.185, 0, np.sin(a) * 0.185), (np.cos(b) * 0.185, 0, np.sin(b) * 0.185), 0.014, 0.014, "steel", "hard")
    c.tube((0, 0.0, 0), (0, 0.04, 0), 0.1, "gun")
    c.tube((0, 0.04, 0), (0, 0.09, 0), 0.05, "brass")


def double(c):
    """A skull with burning eyes on two crossed shells."""
    for s in (-1, 1):
        c.limb((s * -0.18, 0.04, -0.03), (s * 0.12, 0.2, -0.03), 0.042, 0.042, "brass", "hard")
        c.limb((s * 0.12, 0.2, -0.03), (s * 0.19, 0.24, -0.03), 0.038, 0.01, "steel", "hard")
    c.ball((0, 0.33, 0), (0.125, 0.125, 0.13), "bone")
    c.box((0, 0.2, 0.04), (0.07, 0.05, 0.065), "bone", edge=0.02)
    for s in (-1, 1):
        c.ball((s * 0.05, 0.315, 0.105), (0.036, 0.038, 0.04), "dark", "paint")
        c.ball((s * 0.05, 0.315, 0.142), 0.026, "violet", "hard")
    c.ball((0, 0.255, 0.115), (0.014, 0.022, 0.02), "dark", "paint")
    for i in range(5):
        c.box((-0.044 + i * 0.022, 0.18, 0.103), (0.003, 0.028, 0.006), "dark", edge=0.001)


def charge(c, lit):
    """One charge of the launcher in the air."""
    c.tube((0, 0.06, 0), (0, 0.2, 0), 0.072, "olive")
    c.ball((0, 0.21, 0), (0.068, 0.055, 0.068), "yellow", "hard")
    c.tube((0, 0.13, 0), (0, 0.15, 0), 0.075, "yellow")
    c.tube((0, 0.045, 0), (0, 0.085, 0), 0.08, "brass")
    c.tube((0, 0.19, 0), (0, 0.202, 0), 0.08, "gun")
    c.ball((0, 0.262, 0), 0.03, "amber" if lit else "red", "hard")


def grenades(c):
    for i, x in enumerate((-0.16, 0.0, 0.16)):
        z = -0.02 if i != 1 else 0.02
        c.tube((x, 0.08, z), (x, 0.27, z), 0.062, "olive")
        c.tube((x, 0.2, z), (x, 0.222, z), 0.0655, "yellow")
        c.ball((x, 0.28, z), (0.06, 0.05, 0.06), "yellow", "hard")
        c.tube((x, 0.262, z), (x, 0.274, z), 0.068, "gun")
        c.ball((x, 0.335, z), 0.022, "red", "hard")
    c.box((0, 0.07, 0.01), (0.255, 0.068, 0.105), "wood", edge=0.012)
    for x in (-0.2, 0.2):
        c.box((x, 0.07, 0.01), (0.02, 0.072, 0.109), "gun", edge=0.006)
    c.box((0, 0.07, 0.115), (0.09, 0.03, 0.006), "dark", edge=0.002)


def fuel(c):
    """A red can of oil with a flame on it."""
    c.box((0, 0.17, 0), (0.15, 0.165, 0.075), "red", edge=0.03)
    for x in (-1, 1):
        c.box((x * 0.151, 0.17, 0), (0.006, 0.12, 0.05), "gun", edge=0.004)
    c.limb((-0.085, 0.4, 0), (0.05, 0.4, 0), 0.018, 0.018, "gun", "hard")
    for x in (-0.085, 0.05):
        c.limb((x, 0.33, 0), (x, 0.4, 0), 0.018, 0.018, "gun", "hard")
    c.tube((0.112, 0.33, 0), (0.112, 0.385, 0), 0.03, "yellow")
    c.ball((0, 0.145, 0.07), (0.06, 0.062, 0.016), "yellow", "hard")
    c.limb((0, 0.16, 0.074), (0.012, 0.262, 0.074), 0.042, 0.006, "yellow", "hard")
    c.limb((0.03, 0.15, 0.074), (0.052, 0.225, 0.074), 0.026, 0.005, "yellow", "hard")
    c.ball((0, 0.13, 0.083), (0.03, 0.034, 0.012), "red", "hard")


def canister(c, bright):
    """The energy cell that blows up: lightning in glass between steel caps."""
    c.tube((0, 0.15, 0), (0, 0.84, 0), 0.2, "hot" if bright else "plasma")
    way = [(-0.05, 0.2), (0.055, 0.31), (-0.045, 0.43), (0.06, 0.56), (-0.03, 0.67), (0.03, 0.8)]
    for turned in (0, 120, 240):
        with c.put(turn("y", turned), (0, 0, 0)):
            for m, n in zip(way, way[1:]):
                c.limb((m[0], m[1], 0.2), (n[0], n[1], 0.2), 0.017, 0.017, "cyan" if bright else "hot", "paint")
    for a in (22, 158, 270):
        x, z = np.cos(np.radians(a)) * 0.222, np.sin(np.radians(a)) * 0.222
        c.limb((x, 0.14, z), (x, 0.86, z), 0.024, 0.024, "gun", "hard")
    # the foot with yellow marks, the cap with a valve
    for y0, y1, r, m in ((0.0, 0.045, 0.285, "steel"), (0.04, 0.15, 0.262, "yellow"), (0.145, 0.185, 0.275, "gun"),
                         (0.82, 0.86, 0.275, "gun"), (0.855, 0.945, 0.255, "gun"), (0.94, 0.975, 0.235, "steel")):
        c.tube((0, y0, 0), (0, y1, 0), r, m)
    for i in range(11):
        a = np.radians(-10 + i * 360 / 11)
        c.box((np.cos(a) * 0.262, 0.095, np.sin(a) * 0.262), (0.034, 0.08, 0.034), "dark", "paint", edge=0, rot=turn("y", 90 - np.degrees(a)) @ turn("z", 32))
    c.tube((0, 0.97, 0), (0, 1.01, 0), 0.06, "brass")
    c.limb((-0.085, 1.025, 0), (0.085, 1.025, 0), 0.018, 0.018, "red", "hard")
    c.box((0, 0.9, 0.252), (0.062, 0.034, 0.012), "yellow", edge=0.004)
    c.limb((0, 0.922, 0.266), (0, 0.9, 0.266), 0.009, 0.007, "dark", "paint")
    c.ball((0, 0.88, 0.266), 0.009, "dark", "paint")


def barrel(c, hot):
    """Fuel: a red drum with a yellow band and the sign of fire."""
    c.tube((0, 0.03, 0), (0, 0.9, 0), 0.285, "red")
    for y in (0.045, 0.31, 0.6, 0.875):
        c.tube((0, y - 0.018, 0), (0, y + 0.018, 0), 0.305, "gun")
    c.tube((0, 0.36, 0), (0, 0.55, 0), 0.289, "yellow")
    for i in range(14):
        a = np.radians(-10 + i * 360 / 14)
        c.box((np.cos(a) * 0.287, 0.455, np.sin(a) * 0.287), (0.024, 0.13, 0.02), "dark", "paint", edge=0, rot=turn("y", 90 - np.degrees(a)) @ turn("z", 34))
    c.tube((0, 0.885, 0), (0, 0.9, 0), 0.27, "rust")
    c.tube((0.12, 0.9, 0.06), (0.12, 0.94, 0.06), 0.05, "coal" if hot else "steel")
    if hot:
        for a in (35, 80, 130, 190, 250, 310):
            c.limb((np.cos(np.radians(a)) * 0.288, 0.7, np.sin(np.radians(a)) * 0.288), (np.cos(np.radians(a + 12)) * 0.288, 0.85, np.sin(np.radians(a + 12)) * 0.288), 0.016, 0.026, "coal", "paint")
    c.ball((0.06, 0.74, 0.26), (0.07, 0.05, 0.04), "rust", "paint")


def box(c):
    """A crate of supplies: olive steel, wooden ribs, a lock."""
    c.box((0, 0.35, 0), (0.33, 0.33, 0.33), "olive", edge=0.02)
    for x in (-1, 1):
        for z in (-1, 1):
            c.box((x * 0.31, 0.35, z * 0.31), (0.045, 0.35, 0.045), "gun", edge=0.01)
    for y in (0.045, 0.655):
        for z in (-1, 1):
            c.box((0, y, z * 0.32), (0.33, 0.04, 0.035), "gun", edge=0.008)
            c.box((z * 0.32, y, 0), (0.035, 0.04, 0.33), "gun", edge=0.008)
    for s in (-1, 1):
        c.limb((-0.24, 0.12, s * 0.335), (0.24, 0.58, s * 0.335), 0.026, 0.026, "wood", "hard")
        c.limb((s * 0.335, 0.12, 0.24), (s * 0.335, 0.58, -0.24), 0.026, 0.026, "wood", "hard")
    c.box((0, 0.36, 0.345), (0.075, 0.075, 0.02), "yellow", edge=0.006)
    c.box((0, 0.36, 0.362), (0.04, 0.012, 0.01), "dark", "paint", edge=0)
    c.box((0, 0.36, 0.362), (0.012, 0.04, 0.01), "dark", "paint", edge=0)


def tank(c, whole, solid=False):
    """Somebody in a glass cylinder. `solid`: it floats in the middle, and the game puts the glass round it."""
    c.tube((0, 0, 0), (0, 0.1, 0), 0.42, "gun")
    c.tube((0, 0.1, 0), (0, 0.26, 0), 0.37, "steel")
    c.tube((0, 1.86, 0), (0, 1.98, 0), 0.38, "steel")
    c.tube((0, 1.98, 0), (0, 2.08, 0), 0.31, "gun")
    c.limb((0.12, 2.08, 0), (0.12, 2.2, 0), 0.05, 0.05, "rubber", "hard")
    for a in (20, 160, 270):
        x, z = np.cos(np.radians(a)) * 0.35, np.sin(np.radians(a)) * 0.35
        c.limb((x, 0.24, z), (x, 1.88, z), 0.022, 0.022, "gun", "hard")
    c.box((0, 0.18, 0.37), (0.1, 0.045, 0.02), "green" if whole else "red", edge=0.004)
    if whole:
        if not solid:
            c.tube((0, 0.26, 0), (0, 1.86, 0), 0.32, "brine")
        f = 0.0 if solid else 0.32  # painted on the glass: what floats in it
        paint = "hard" if solid else "paint"
        c.ball((0.02, 1.52, f), (0.085, 0.14, 0.05), "teal", paint)
        c.limb((0.05, 1.45, f), (0.1, 1.36, f), 0.045, 0.02, "teal", paint)  # a long jaw
        for x in (-0.02, 0.05):
            c.ball((x, 1.53, f + (0.045 if solid else 0.02)), (0.022, 0.014, 0.03), "ruby", paint)
        for i in range(6):
            c.limb((-0.05 - 0.01 * i, 1.4 - i * 0.09, f), (-0.13 - 0.01 * (i % 3), 1.45 - i * 0.09, f), 0.018, 0.005, "teal", paint)  # spines
        c.limb((0, 1.4, f), (-0.03, 0.95, f), 0.085, 0.06, "teal", paint)
        c.limb((-0.03, 0.95, f), (0.06, 0.66, f), 0.055, 0.03, "teal", paint)  # a tail in place of legs
        c.limb((0.06, 0.66, f), (-0.05, 0.42, f), 0.03, 0.01, "teal", paint)
        for s, far in ((-1, 0.16), (1, 0.2)):
            c.limb((s * 0.07, 1.34, f), (s * far, 1.12, f), 0.03, 0.024, "teal", paint)
            c.limb((s * far, 1.12, f), (s * (far - 0.06), 0.84, f), 0.024, 0.014, "teal", paint)
            for i in (-1, 0, 1):
                c.limb((s * (far - 0.06), 0.84, f), (s * (far - 0.06) + i * 0.035, 0.76, f), 0.01, 0.004, "bone", paint)
        for x, y in ((-0.2, 1.7), (0.17, 1.62), (-0.18, 0.7), (0.2, 0.5), (-0.1, 0.36)):
            c.ball((x, y, 0.1 if solid else 0.26), 0.02, "hot", paint)
    else:
        for i in range(11):  # what is left of the glass
            a, h = i * 0.571, 0.12 + 0.16 * abs(np.sin(i * 2.3))
            c.limb((np.cos(a) * 0.31, 0.25, np.sin(a) * 0.31), (np.cos(a) * 0.31, 0.26 + h, np.sin(a) * 0.31), 0.04, 0.006, "teal", "hard")
        c.tube((0, 0.25, 0), (0, 0.29, 0), 0.29, "brine")
        c.ball((0.05, 0.33, 0.02), (0.17, 0.08, 0.13), "teal")
        c.limb((0.1, 0.35, 0.1), (0.3, 0.26, 0.24), 0.04, 0.026, "teal")


def brazier(c):
    c.ball((0, 0.62, 0), (0.29, 0.16, 0.29), "rust", "hard")
    c.tube((0, 0.68, 0), (0, 0.76, 0), 0.31, "gun")
    c.tube((0, 0.74, 0), (0, 0.775, 0), 0.27, "coal")
    for a in range(3):
        x, z = np.cos(a * 2.094 + 0.5), np.sin(a * 2.094 + 0.5)
        c.limb((x * 0.2, 0.6, z * 0.2), (x * 0.3, 0.02, z * 0.3), 0.028, 0.022, "gun", "hard")
    c.limb((-0.18, 0.28, 0.02), (0.18, 0.28, 0.02), 0.014, 0.014, "gun", "hard")
    for x, z in ((0.1, 0.1), (-0.12, 0.05), (0.02, -0.1), (0.16, -0.05), (-0.04, 0.16)):
        c.ball((x, 0.8, z), 0.06, "coal", "hard")


def post(c, lit):
    """A work lamp on three legs."""
    for a in range(3):
        x, z = np.cos(a * 2.094 + 0.5), np.sin(a * 2.094 + 0.5)
        c.limb((0, 0.5, 0), (x * 0.3, 0.02, z * 0.3), 0.022, 0.022, "yellow", "hard")
    c.tube((0, 0.35, 0), (0, 1.7, 0), 0.028, "steel")
    c.tube((0, 0.95, 0), (0, 1.03, 0), 0.045, "gun")
    c.box((0, 1.72, 0), (0.3, 0.025, 0.03), "gun", edge=0.006)
    for x in (-0.17, 0.17):
        c.box((x, 1.87, 0), (0.135, 0.12, 0.07), "yellow", edge=0.02)
        c.box((x, 1.87, 0.066), (0.112, 0.097, 0.012), "hot" if lit and x > 0 else "amber" if lit else "dark", edge=0.004)
        for y in (1.83, 1.91):
            c.limb((x - 0.12, y, 0.085), (x + 0.12, y, 0.085), 0.008, 0.008, "gun", "hard")
    c.limb((0.03, 1.6, 0), (0.09, 0.9, 0.05), 0.012, 0.012, "rubber", "hard")


def hung(c):
    """One of ours, by the feet, from the ceiling. The chain goes on above the picture."""
    for i in range(12):
        y = 2.98 - i * 0.085
        if i % 2:
            c.box((0, y, 0), (0.012, 0.05, 0.03), "steel", edge=0.01)
        else:
            c.box((0, y, 0), (0.03, 0.05, 0.012), "steel", edge=0.01)
    c.limb((0, 2.02, 0), (0.05, 1.93, 0.02), 0.022, 0.022, "gun", "hard")
    for s in (-1, 1):
        c.limb((s * 0.035, 1.96, 0), (s * 0.05, 1.82, 0.01), 0.05, 0.05, "dark")  # boots, tied together
        c.limb((s * 0.05, 1.82, 0), (s * 0.075, 1.5, 0.03), 0.055, 0.075, "cloth")
        c.limb((s * 0.075, 1.5, 0.03), (s * 0.085, 1.18, 0), 0.075, 0.1, "cloth")
    c.limb((0, 1.16, 0), (0, 0.92, 0.01), 0.15, 0.14, "cloth")
    c.ball((0, 0.98, 0.1), (0.1, 0.13, 0.07), "meat")  # opened
    for y in (0.9, 0.95, 1.0):
        c.limb((-0.08, y, 0.14), (0.08, y + 0.01, 0.14), 0.012, 0.012, "bone", "hard")
    c.limb((0, 0.92, 0), (0, 0.72, 0), 0.145, 0.17, "olive")
    c.box((0, 0.8, 0.13), (0.11, 0.07, 0.03), "gun", edge=0.02)
    c.limb((0, 0.7, 0), (0, 0.6, 0.02), 0.06, 0.05, "flesh")
    c.ball((0, 0.5, 0.03), (0.088, 0.115, 0.1), "flesh")
    c.ball((0, 0.43, 0.02), (0.09, 0.06, 0.1), "dark")
    c.ball((0.03, 0.49, 0.11), (0.05, 0.05, 0.03), "meat", "paint")
    c.limb((-0.17, 0.72, 0), (-0.2, 0.46, 0.04), 0.055, 0.045, "cloth")
    c.limb((-0.2, 0.46, 0.04), (-0.16, 0.2, 0.08), 0.042, 0.034, "flesh")
    c.ball((-0.155, 0.14, 0.09), (0.036, 0.06, 0.03), "flesh")
    c.limb((0.17, 0.72, 0), (0.21, 0.5, 0.02), 0.055, 0.045, "cloth")
    c.ball((0.212, 0.47, 0.02), (0.045, 0.04, 0.045), "meat")  # this one ends here
    c.limb((0.212, 0.47, 0.02), (0.216, 0.41, 0.02), 0.014, 0.012, "bone", "hard")
    for x, y in ((-0.04, 0.36), (0.02, 0.33), (0.215, 0.36)):
        c.limb((x, y + 0.05, 0.08), (x, y - 0.02, 0.08), 0.008, 0.013, "meat", "hard")


def station(c, light, full):
    """A post on the wall side: hold out a hand and take what it has, once."""
    c.box((0, 0.05, 0), (0.24, 0.05, 0.18), "gun", edge=0.02)
    c.box((0, 0.5, -0.02), (0.15, 0.45, 0.1), "dark", edge=0.03)
    c.box((0, 1.0, 0.0), (0.23, 0.24, 0.13), "white" if light == "green" else "olive", edge=0.04)
    c.box((0, 1.05, 0.125), (0.165, 0.13, 0.015), light if full else "dark", edge=0.008)
    if light == "green":
        for half in ((0.09, 0.028, 0.01), (0.028, 0.09, 0.01)):
            c.box((0, 1.05, 0.142), half, "hot" if full else "gun", "paint", edge=0)
    else:
        for x in (-0.08, 0, 0.08):
            c.limb((x, 0.99, 0.142), (x, 1.09, 0.142), 0.024, 0.014, "hot" if full else "gun", "paint")
    c.box((0, 0.83, 0.13), (0.12, 0.03, 0.05), "steel", edge=0.01)
    for s in (-1, 1):
        c.limb((s * 0.2, 0.8, 0), (s * 0.17, 0.1, 0.05), 0.02, 0.02, "rubber", "hard")
        c.box((s * 0.215, 1.0, 0.03), (0.022, 0.2, 0.11), "steel", edge=0.01)
    c.ball((0, 1.27, 0), (0.05, 0.045, 0.05), light if full else "dark", "hard")


def console(c, whole, screen="sapphire"):
    """A desk with two screens; broken they are dark and the cover hangs open."""
    c.box((0, 0.36, -0.04), (0.38, 0.36, 0.2), "gun", edge=0.03)
    c.box((0, 0.3, 0.17), (0.3, 0.2, 0.02), "dark", edge=0.01)
    c.box((0, 0.76, 0.08), (0.42, 0.03, 0.26), "steel", edge=0.012, rot=turn("x", 14))
    for i in range(9):
        for j in range(3):
            c.box((-0.28 + i * 0.07, 0.83 - j * 0.017, 0.08 + j * 0.065), (0.024, 0.012, 0.02), ("amber" if (i * 5 + j * 3) % 7 == 0 else "white") if whole else "dark", edge=0.003)
    for s in (-1, 1):
        with c.put(turn("y", s * -14), (s * 0.2, 1.06, -0.1)):
            c.box((0, 0, 0), (0.19, 0.16, 0.05), "gun", edge=0.02)
            c.box((0, 0, 0.048), (0.16, 0.13, 0.01), screen if whole else "dark", edge=0.003)
            if whole:
                for k in range(4):
                    c.box((-0.05 + 0.02 * (k % 2), 0.08 - k * 0.05, 0.06), (0.08 - 0.015 * (k % 3), 0.009, 0.004), "hot", "paint", edge=0)
            else:
                for a in (20, 95, 160, 250, 320):
                    c.limb((0, 0, 0.062), (np.cos(np.radians(a)) * 0.13, np.sin(np.radians(a)) * 0.1, 0.062), 0.006, 0.012, "steel", "paint")
    if not whole:
        c.box((0.12, 0.2, 0.26), (0.16, 0.012, 0.12), "dark", edge=0.004, rot=turn("x", -24))
        for i in range(5):
            c.limb((-0.2 + i * 0.09, 0.36, 0.18), (-0.24 + i * 0.1, 0.1 + 0.03 * (i % 3), 0.28), 0.01, 0.008, "red" if i % 2 else "yellow", "hard")


def bottle(c, whole):
    """Two bottles of gas under pressure in a frame."""
    for s in (-1, 1):
        top = 1.02 if whole or s < 0 else 0.7
        c.tube((s * 0.15, 0.06, 0), (s * 0.15, top, 0), 0.128, "teal")
        c.tube((s * 0.15, 0.62, 0), (s * 0.15, 0.7, 0), 0.131, "white")
        if whole or s < 0:
            c.ball((s * 0.15, top, 0), (0.128, 0.1, 0.128), "teal", "hard")
            c.tube((s * 0.15, 1.08, 0), (s * 0.15, 1.19, 0), 0.035, "brass")
            c.limb((s * 0.15 - 0.05, 1.17, 0), (s * 0.15 + 0.05, 1.17, 0), 0.016, 0.016, "red", "hard")
        else:
            for a in range(0, 360, 45):
                x, z = np.cos(np.radians(a)), np.sin(np.radians(a))
                c.limb((s * 0.15 + x * 0.12, top - 0.04, z * 0.12), (s * 0.15 + x * 0.2, top + 0.1, z * 0.2), 0.035, 0.008, "steel", "hard")
    for y in (0.1, 0.48, 0.9):
        c.box((0, y, 0), (0.31, 0.02, 0.15), "gun", edge=0.01)
    c.box((0, 0.03, 0), (0.33, 0.03, 0.18), "gun", edge=0.01)
    c.box((0, 0.3, 0.14), (0.09, 0.09, 0.01), "yellow", edge=0.004)
    c.limb((0, 0.35, 0.153), (0, 0.29, 0.153), 0.012, 0.012, "dark", "paint")
    c.ball((0, 0.25, 0.153), 0.013, "dark", "paint")


def statue(c, whole):
    """A hooded mourner of stone on a pedestal, the face a hole; broken it ends at the knees."""
    c.box((0, 0.09, 0), (0.33, 0.09, 0.33), "stone", edge=0.03)
    c.box((0, 0.3, 0), (0.27, 0.16, 0.27), "stone", edge=0.02)
    c.box((0, 0.48, 0), (0.31, 0.04, 0.31), "stone", edge=0.015)
    c.box((0, 0.3, 0.275), (0.13, 0.06, 0.008), "gold", edge=0.004)
    high = 1.5 if whole else 0.86
    for i in range(12):  # the folds of the robe
        a = i * np.pi / 6
        x, z = np.cos(a), np.sin(a)
        k = (high - 0.5) / 1.0
        c.limb((x * 0.19, 0.52, z * 0.17), (x * (0.19 - 0.07 * k), high - (0.0 if whole else 0.12 * (i % 3) / 2), z * (0.17 - 0.06 * k)), 0.065, 0.055, "stone")
    c.limb((0, 0.55, 0), (0, high - 0.06, 0), 0.17, 0.12, "stone")
    if not whole:
        c.ball((0.24, 0.56, 0.2), (0.09, 0.07, 0.08), "stone", "hard")
        return
    c.ball((0, 1.5, 0), (0.24, 0.13, 0.16), "stone")
    for s in (-1, 1):
        c.limb((s * 0.22, 1.48, 0), (s * 0.2, 1.2, 0.12), 0.075, 0.07, "stone")
        c.limb((s * 0.2, 1.2, 0.12), (s * 0.03, 1.3, 0.24), 0.07, 0.04, "stone")
        c.limb((s * 0.2, 1.18, 0.1), (s * 0.19, 0.86, 0.13), 0.06, 0.02, "stone")
        for k in range(5):  # broken wings
            c.limb((s * 0.1, 1.5 - k * 0.07, -0.13), (s * (0.44 - k * 0.055), 1.84 - k * 0.17, -0.2), 0.04, 0.018, "stone", "hard")
    c.limb((0, 1.3, 0.24), (0, 1.42, 0.24), 0.045, 0.02, "stone")
    c.ball((0, 1.74, 0.0), (0.135, 0.17, 0.145), "stone")
    c.limb((0, 1.86, -0.02), (0, 1.96, -0.07), 0.07, 0.02, "stone")
    c.ball((0, 1.72, 0.1), (0.078, 0.11, 0.07), "dark", "paint")
    for x in (-0.032, 0.032):
        c.ball((x, 1.735, 0.15), 0.013, "ruby", "paint")


def crystal(c, whole):
    """Ice that has grown out of the floor, a light deep in it."""
    spikes = ((0, 0, 1.55, 0.03, 0.02, 0.17), (0.2, 0.08, 1.0, 0.16, 0.05, 0.12), (-0.19, 0.06, 1.18, -0.15, 0.03, 0.13), (0.06, 0.21, 0.72, 0.06, 0.17, 0.1),
              (-0.08, -0.18, 0.9, -0.06, -0.12, 0.12), (0.26, -0.12, 0.55, 0.14, -0.08, 0.09), (-0.28, -0.08, 0.5, -0.12, -0.04, 0.09))
    for i, (x, z, h, dx, dz, r) in enumerate(spikes):
        h = h if whole else 0.14 + 0.07 * (i % 3)
        c.limb((x, 0, z), (x + dx * h * 0.6, h * 0.74, z + dz * h * 0.6), r, r * 0.78, "ice", "hard")
        if whole:
            c.limb((x + dx * h * 0.6, h * 0.74, z + dz * h * 0.6), (x + dx * h, h, z + dz * h), r * 0.78, 0.008, "ice", "hard")
            c.limb((x + r * 0.7, 0.08, z + r * 0.72), (x + dx * h * 0.6 + r * 0.4, h * 0.66, z + dz * h * 0.6 + r * 0.6), 0.012, 0.03, "frost", "paint")
    c.ball((0, 0.02, 0), (0.42, 0.06, 0.36), "ice", "hard")


def bones(c):
    for i in range(9):
        a, r = i * 2.4, 0.08 + 0.03 * i
        x, z = np.cos(a) * r, np.sin(a) * r * 0.6
        b = a * 1.7
        c.limb((x - np.cos(b) * 0.11, 0.035 + 0.02 * (i % 3), z - np.sin(b) * 0.07), (x + np.cos(b) * 0.11, 0.05, z + np.sin(b) * 0.07), 0.022, 0.018, "bone")
    for i in range(4):
        c.limb((-0.12 + i * 0.05, 0.05, -0.05), (-0.1 + i * 0.055, 0.17 - 0.02 * i, 0.06), 0.013, 0.01, "bone")
    c.ball((0.13, 0.11, 0.08), (0.075, 0.085, 0.085), "bone")
    c.box((0.135, 0.055, 0.13), (0.04, 0.03, 0.035), "bone", edge=0.015)
    for x in (0.105, 0.16):
        c.ball((x, 0.115, 0.155), (0.018, 0.02, 0.02), "dark", "paint")
    c.ball((-0.05, 0.04, 0.03), (0.17, 0.035, 0.1), "meat")


def locker(c, full):
    """A steel locker for two; opened, the doors stand out and it is dark inside."""
    c.box((0, 0.06, 0), (0.34, 0.06, 0.22), "gun", edge=0.01)
    c.box((0, 0.95, -0.17), (0.34, 0.86, 0.03), "teal", edge=0.01)
    for s in (-1, 1):
        c.box((s * 0.32, 0.95, 0), (0.025, 0.86, 0.2), "teal", edge=0.01)
    for y in (0.11, 1.8):
        c.box((0, y, 0), (0.345, 0.03, 0.21), "gun", edge=0.01)
    c.box((0, 0.95, -0.02), (0.015, 0.84, 0.17), "gun", edge=0.005)
    if full:
        for s in (-1, 1):
            c.box((s * 0.162, 0.95, 0.185), (0.145, 0.82, 0.016), "teal", edge=0.008)
            for k in range(4):
                c.box((s * 0.162, 1.62 - k * 0.055, 0.204), (0.085, 0.011, 0.006), "dark", "paint", edge=0)
            c.box((s * 0.05, 0.95, 0.212), (0.014, 0.07, 0.014), "steel", edge=0.004)
        c.box((-0.162, 1.3, 0.205), (0.06, 0.04, 0.006), "yellow", "paint", edge=0)
        c.box((0.05, 1.09, 0.212), (0.016, 0.02, 0.01), "green", edge=0.003)
        return
    c.box((0, 1.4, -0.02), (0.3, 0.012, 0.15), "steel", edge=0.004)
    for s in (-1, 1):
        with c.put(turn("y", s * 72), (s * 0.33, 0.95, 0.2)):
            c.box((s * 0.14, 0, 0), (0.14, 0.82, 0.016), "teal", edge=0.008)
    c.limb((-0.17, 1.33, -0.05), (-0.17, 0.8, -0.02), 0.07, 0.1, "cloth")


def generator(c, hot):
    """A machine that still runs: two coils over an engine, too much current in it."""
    c.box((0, 0.07, 0), (0.56, 0.07, 0.36), "gun", edge=0.02)
    c.box((0, 0.42, -0.02), (0.48, 0.3, 0.28), "yellow", edge=0.04)
    c.box((0, 0.42, 0.262), (0.3, 0.2, 0.012), "dark", edge=0.004)
    for k in range(5):
        c.box((-0.2 + k * 0.1, 0.42, 0.276), (0.018, 0.17, 0.01), "steel", edge=0.004)
    for s in (-1, 1):
        c.tube((s * 0.26, 0.7, 0), (s * 0.26, 1.2, 0), 0.1, "coal" if hot else "plasma")
        for k in range(5):
            c.tube((s * 0.26, 0.74 + k * 0.1, 0), (s * 0.26, 0.785 + k * 0.1, 0), 0.155, "brass")
        c.ball((s * 0.26, 1.27, 0), (0.12, 0.09, 0.12), "steel", "hard")
        c.limb((s * 0.47, 0.5, 0.1), (s * 0.54, 0.12, 0.2), 0.035, 0.035, "rubber", "hard")
        for z in (-1, 1):
            c.box((s * 0.47, 0.36, z * 0.26), (0.05, 0.3, 0.04), "gun", edge=0.01)
    c.limb((-0.2, 1.27, 0), (0.2, 1.27, 0), 0.022, 0.022, "gun", "hard")
    c.box((0, 0.84, 0.08), (0.1, 0.12, 0.08), "gun", edge=0.02)
    c.ball((0, 0.86, 0.16), (0.05, 0.05, 0.02), "ruby" if hot else "green", "hard")


def pallet(c):
    """A stack of crates on a pallet, held by a net: it stops shots until it falls apart."""
    for x in (-0.42, 0, 0.42):
        c.box((x, 0.05, 0), (0.05, 0.05, 0.46), "wood", edge=0.01)
    for z in (-0.38, -0.13, 0.13, 0.38):
        c.box((0, 0.115, z), (0.5, 0.018, 0.09), "wood", edge=0.006)
    for x, y, z, w, h, d, t, m in ((-0.23, 0.36, 0.02, 0.21, 0.22, 0.38, 2, "wood"), (0.23, 0.34, 0.0, 0.22, 0.2, 0.4, -2, "olive"),
                                   (-0.1, 0.75, -0.02, 0.3, 0.17, 0.32, 5, "olive"), (0.32, 0.67, 0.05, 0.12, 0.12, 0.2, -9, "wood"), (-0.06, 1.06, 0.0, 0.2, 0.14, 0.22, -12, "wood")):
        with c.put(turn("y", t), (x, y, z)):
            c.box((0, 0, 0), (w, h, d), m, edge=0.012)
            for s in (-1, 1):
                c.box((s * w * 0.72, 0, 0), (0.028, h + 0.012, d + 0.012), "gun", edge=0.005)
            c.box((0, 0, d + 0.004), (w * 0.35, h * 0.4, 0.005), "yellow" if m == "olive" else "dark", "paint", edge=0)
    c.limb((-0.46, 0.14, 0.42), (-0.2, 0.94, 0.33), 0.012, 0.012, "rubber", "hard")
    c.limb((0.46, 0.14, 0.42), (0.12, 0.94, 0.33), 0.012, 0.012, "rubber", "hard")


def bed(c):
    """An operating table with its straps open and what was left on it."""
    c.tube((0, 0.0, 0), (0, 0.06, 0), 0.24, "gun")
    c.tube((0, 0.06, 0), (0, 0.6, 0), 0.07, "steel")
    c.box((0, 0.68, 0), (0.82, 0.05, 0.32), "steel", edge=0.02)
    c.box((0, 0.755, 0), (0.79, 0.04, 0.29), "white", edge=0.03)
    c.box((-0.62, 0.82, 0), (0.13, 0.04, 0.2), "white", edge=0.035)
    for x in (-0.3, 0.12, 0.52):
        c.box((x, 0.757, 0), (0.035, 0.044, 0.297), "rubber", edge=0.01)
        c.limb((x, 0.72, 0.31), (x + 0.03, 0.42, 0.35), 0.022, 0.018, "rubber", "hard")
        c.box((x + 0.03, 0.42, 0.352), (0.026, 0.02, 0.012), "brass", edge=0.004)
    for x, z, r in ((-0.1, 0.05, 0.17), (0.16, -0.07, 0.12), (0.34, 0.1, 0.09), (-0.34, 0.12, 0.08)):
        c.ball((x, 0.785, z), (r, 0.022, r * 0.8), "meat", "hard")
    c.limb((0.05, 0.75, 0.31), (0.06, 0.5, 0.325), 0.03, 0.008, "meat")
    c.limb((-0.7, 0.7, -0.26), (-0.7, 1.55, -0.26), 0.016, 0.016, "steel", "hard")
    c.limb((-0.7, 1.55, -0.26), (-0.5, 1.55, -0.26), 0.012, 0.012, "steel", "hard")
    c.box((-0.52, 1.42, -0.26), (0.06, 0.1, 0.025), "red", edge=0.02)


def rack(c, whole):
    """A cabinet of the machines that think; broken it is dark and its wires hang out."""
    c.box((0, 0.98, -0.06), (0.36, 0.95, 0.26), "gun", edge=0.02)
    c.box((0, 0.98, 0.19), (0.31, 0.88, 0.02), "dark", edge=0.006)
    c.box((0, 0.04, 0), (0.38, 0.04, 0.3), "gun", edge=0.01)
    for k in range(9):
        y = 0.24 + k * 0.185
        out = 0.03 if not whole and k in (2, 5) else 0.0
        c.box((0, y, 0.212 + out), (0.29, 0.07, 0.014 + out), "cloth" if k % 3 else "steel", edge=0.005)
        for i in range(6):
            lit = (i * 3 + k * 5) % 7
            c.box((-0.23 + i * 0.05, y + 0.02, 0.232 + out * 2), (0.012, 0.011, 0.005), ("green" if lit < 4 else "amber" if lit < 6 else "ruby") if whole else "dark", edge=0.002)
        c.box((0.17, y, 0.232 + out * 2), (0.08, 0.03, 0.005), "sapphire" if whole and k % 4 == 1 else "gun", edge=0.002)
    if not whole:
        for i in range(6):
            c.limb((-0.2 + i * 0.075, 1.2 - 0.09 * (i % 3), 0.25), (-0.24 + i * 0.09, 0.62 + 0.08 * (i % 2), 0.31), 0.012, 0.009, "red" if i % 2 else "yellow", "hard")


def cart(c):
    """A mine cart full of ore, blue ice shines between the stones."""
    for x in (-0.3, 0.3):
        for z in (-0.3, 0.3):
            c.tube((x, 0.13, z - 0.035), (x, 0.13, z + 0.035), 0.13, "steel")
            c.tube((x, 0.13, z - 0.045), (x, 0.13, z + 0.045), 0.045, "gun")
    c.box((0, 0.24, 0), (0.52, 0.045, 0.24), "gun", edge=0.01)
    for s in (-1, 1):
        c.box((0, 0.55, s * 0.33), (0.5, 0.28, 0.025), "rust", edge=0.008, rot=turn("x", s * 12))
        c.box((s * 0.5, 0.55, 0), (0.025, 0.28, 0.32), "rust", edge=0.008, rot=turn("z", s * -10))
        for x in (-0.42, 0, 0.42):
            c.box((x, 0.55, s * 0.355), (0.025, 0.28, 0.02), "gun", edge=0.006, rot=turn("x", s * 12))
        c.box((0, 0.82, s * 0.39), (0.56, 0.028, 0.03), "gun", edge=0.01)
        c.box((s * 0.55, 0.82, 0), (0.028, 0.028, 0.4), "gun", edge=0.01)
        c.box((s * 0.62, 0.25, 0), (0.08, 0.03, 0.05), "steel", edge=0.01)
    for i in range(13):
        a, r = i * 2.4, 0.09 * np.sqrt(i)
        c.ball((np.cos(a) * r * 1.3, 0.76 + 0.09 * (1 - r / 0.33) + 0.02 * (i % 3), np.sin(a) * r * 0.8), (0.11, 0.085, 0.1), "ice" if i % 4 == 1 else "stone", "hard")
    c.limb((0.1, 0.84, 0.02), (0.16, 1.04, 0.05), 0.05, 0.01, "frost", "hard")
    c.limb((-0.22, 0.8, -0.08), (-0.3, 0.98, -0.1), 0.045, 0.01, "frost", "hard")


def coffin(c, whole):
    """A coffin of stone with somebody carved on the lid; broken, the lid lies in pieces."""
    c.box((0, 0.06, 0), (0.92, 0.06, 0.44), "stone", edge=0.02)
    for s in (-1, 1):
        c.box((0, 0.36, s * 0.33), (0.84, 0.26, 0.05), "stone", edge=0.015)
        c.box((s * 0.79, 0.36, 0), (0.05, 0.26, 0.36), "stone", edge=0.015)
        for x in (-0.6, -0.2, 0.2, 0.6):
            c.box((x, 0.36, s * 0.383), (0.035, 0.2, 0.014), "stone", edge=0.006)
            if x < 0.5:
                c.box((x + 0.2, 0.38, s * 0.383), (0.05, 0.05, 0.008), "gold", edge=0.004)
    if whole:
        c.box((0, 0.66, 0), (0.89, 0.05, 0.42), "stone", edge=0.02)
        c.limb((-0.3, 0.74, 0), (0.62, 0.72, 0), 0.15, 0.07, "stone")
        c.ball((-0.55, 0.78, 0), (0.12, 0.1, 0.1), "stone")
        for s in (-1, 1):
            c.limb((-0.34, 0.8, s * 0.15), (0.0, 0.84, s * 0.03), 0.05, 0.035, "stone")
        c.limb((-0.05, 0.87, 0), (0.45, 0.82, 0), 0.02, 0.012, "gold", "hard")
        c.limb((0.0, 0.87, -0.09), (0.0, 0.87, 0.09), 0.016, 0.016, "gold", "hard")
        return
    c.box((0, 0.2, 0), (0.76, 0.04, 0.3), "dark", edge=0.01)
    c.box((0.42, 0.56, 0.1), (0.4, 0.045, 0.38), "stone", edge=0.02, rot=turn("z", -14) @ turn("y", 12))
    c.box((-0.6, 0.12, 0.46), (0.22, 0.05, 0.16), "stone", edge=0.03, rot=turn("y", 30))
    for i in range(5):
        c.limb((-0.5 + i * 0.12, 0.27, -0.12), (-0.44 + i * 0.1, 0.3, 0.14), 0.022, 0.018, "bone")


def cocoon(c, whole):
    """A sack of skin on threads, something moves in it; torn open it is only wet rags."""
    for i in range(9):
        a = i * 2 * np.pi / 9
        x, z = np.cos(a), np.sin(a)
        c.limb((x * 0.42, 0.02, z * 0.4), (x * 0.2, 0.3, z * 0.2), 0.035, 0.07, "meat")
    if not whole:
        for i in range(9):
            a = i * 2 * np.pi / 9
            x, z = np.cos(a), np.sin(a)
            c.limb((x * 0.24, 0.18, z * 0.24), (x * (0.34 + 0.05 * (i % 3)), 0.4 + 0.12 * (i % 2), z * 0.34), 0.06, 0.018, "flesh")
        c.ball((0, 0.12, 0), (0.24, 0.07, 0.24), "meat")
        return
    c.ball((0, 0.6, 0), (0.33, 0.46, 0.31), "flesh")
    c.ball((0.03, 0.98, 0), (0.2, 0.26, 0.19), "flesh")
    c.limb((0.03, 1.1, 0), (0.0, 1.36, 0), 0.1, 0.03, "meat")
    for i in range(10):  # veins
        a = i * 2 * np.pi / 10
        x, z = np.cos(a), np.sin(a)
        c.limb((x * 0.26, 0.24, z * 0.25), (np.cos(a + 0.3) * 0.33, 0.62, np.sin(a + 0.3) * 0.31), 0.022, 0.018, "meat", "hard")
        c.limb((np.cos(a + 0.3) * 0.33, 0.62, np.sin(a + 0.3) * 0.31), (x * 0.17, 1.08, z * 0.16), 0.018, 0.01, "meat", "hard")
    for x, y, z, r in ((0.08, 0.68, 0.28, 0.07), (-0.12, 0.52, 0.27, 0.055), (0.02, 0.92, 0.18, 0.045), (-0.24, 0.7, -0.17, 0.06), (0.26, 0.5, -0.14, 0.06)):
        c.ball((x, y, z), (r, r * 1.2, r * 0.6), "coal", "hard")


# ---------- the dead, and what stood about before ----------

def person(c, kit, at, front, head_to=None, armless=(), legless=False):
    """Somebody who does not get up again. `at`: where the joints are; `front`: which way the chest looks. `kit`: "soldier" or "doctor"."""
    v = {k: np.array(p, float) for k, p in at.items()}
    front = np.array(front, float) / np.linalg.norm(front)
    spine = v["chest"] - v["hips"]
    spine /= np.linalg.norm(spine)
    side = np.cross(spine, front)
    frame = np.stack([side, spine, front], 1)  # own x, y, z -> the world
    war = kit == "soldier"
    body, sleeve, leg = ("cloth", "cloth", "cloth") if war else ("white", "white", "dark")
    with c.put(frame, v["hips"]):
        long = np.linalg.norm(v["chest"] - v["hips"])
        c.ball((0, 0, 0), (0.15, 0.12, 0.1), leg)
        c.limb((0, 0.03, 0), (0, long * 0.6, 0.0), 0.115, 0.13, body)
        c.ball((0, long, 0), (0.185, 0.17, 0.115), body)
        if war:
            c.box((0, long * 0.98, 0.075), (0.15, 0.13, 0.05), "drab", edge=0.03)
            c.box((0, long * 0.98, -0.085), (0.14, 0.15, 0.045), "drab", edge=0.03)
            for x in (-0.1, 0, 0.1):
                c.box((x, long * 0.52, 0.12), (0.04, 0.055, 0.028), "drab", edge=0.012)
            c.box((0, 0.05, 0), (0.158, 0.026, 0.112), "rubber", edge=0.01)
            c.box((0, 0.05, 0.112), (0.03, 0.026, 0.01), "brass", edge=0.004)
        else:
            c.box((0, long * 0.95, 0.105), (0.035, 0.12, 0.022), "teal", edge=0.01)  # the shirt under the coat
            c.box((0, long * 0.9, 0.122), (0.014, 0.1, 0.012), "red", edge=0.005)
            if abs(spine[1]) < 0.5 or front[1] == 0:  # its tails; sitting, they lie under
                for x in (-1, 1):
                    c.box((x * 0.1, -0.13, 0.01), (0.08, 0.17, 0.095), "white", edge=0.03, rot=turn("z", x * 9))
            c.box((0.09, long * 0.85, 0.118), (0.032, 0.022, 0.008), "steel", edge=0.003)
    c.limb(v["chest"] + spine * 0.12, v["neck"], 0.062, 0.05, "flesh")
    look = front if head_to is None else np.array(head_to, float) / np.linalg.norm(head_to)
    up = v["head"] - v["neck"]
    up -= look * (up @ look)
    up /= np.linalg.norm(up)
    with c.put(np.stack([np.cross(up, look), up, look], 1), v["head"]):
        c.ball((0, 0, 0), (0.078, 0.108, 0.092), "flesh")
        c.ball((0, -0.012, 0.092), (0.016, 0.026, 0.022), "flesh")
        c.ball((0, -0.056, 0.078), (0.03, 0.018, 0.02), "dark", "paint")
        for x in (-0.03, 0.03):
            c.ball((x, 0.016, 0.084), (0.015, 0.011, 0.014), "dark", "paint")
        if war:
            c.ball((0, 0.035, -0.012), (0.1, 0.098, 0.112), "drab", "hard")
            c.box((0, 0.045, 0.092), (0.075, 0.014, 0.026), "drab", edge=0.01)
        else:
            c.ball((0, 0.045, -0.025), (0.084, 0.082, 0.088), "wood")
            for x in (-0.032, 0.032):
                c.box((x, 0.016, 0.1), (0.025, 0.018, 0.004), "steel", edge=0.003)
    for i, k in enumerate("LR"):
        joint = v["chest"] + side * (0.19 if k == "L" else -0.19) + spine * 0.06
        c.ball(joint, 0.075, "drab" if war else sleeve)
        if k in armless:
            c.limb(joint, joint + (v["elbow" + k] - joint) * 0.4, 0.06, 0.055, sleeve)
            c.ball(joint + (v["elbow" + k] - joint) * 0.45, 0.056, "meat")
            c.limb(joint + (v["elbow" + k] - joint) * 0.4, joint + (v["elbow" + k] - joint) * 0.72, 0.016, 0.013, "bone", "hard")
        else:
            c.limb(joint, v["elbow" + k], 0.06, 0.05, sleeve)
            c.limb(v["elbow" + k], v["hand" + k], 0.048, 0.036, sleeve)
            way = v["hand" + k] - v["elbow" + k]
            way /= np.linalg.norm(way)
            c.ball(v["hand" + k] + way * 0.045, 0.043, "rubber" if war else "flesh")
            for q in (-0.028, 0.0, 0.028):
                c.limb(v["hand" + k] + way * 0.07 + side * q, v["hand" + k] + way * 0.125 + side * q * 1.4, 0.014, 0.011, "rubber" if war else "flesh")
        joint = v["hips"] + side * (0.085 if k == "L" else -0.085)
        if legless:
            continue
        c.limb(joint, v["knee" + k], 0.085, 0.064, leg)
        c.limb(v["knee" + k], v["foot" + k], 0.06, 0.045, leg)
        way = v["toe" + k] - v["foot" + k]
        c.limb(v["foot" + k], v["foot" + k] + way, 0.052, 0.044, "dark")
        if war:
            c.ball(v["knee" + k] + front * 0.03, 0.062, "gun")


def torn_open(c, p, r, way=(0, 1, 0), ribs=True):
    p, way = np.array(p, float), np.array(way, float)
    c.ball(p, r, "meat")
    c.ball(p + way * r * 0.25, r * 0.94, "meat", "paint")
    if ribs:
        for i in range(3):
            q = p + way * r * 0.7 + np.array((0, 0, (i - 1) * r * 0.55))
            c.limb(q + np.array((-r * 0.8, 0, 0)), q + np.array((r * 0.8, 0.01, 0)), 0.012, 0.01, "bone", "hard")


def remains(c):
    """What a shot leaves of the dead."""
    for i in range(16):
        a, r = i * 2.4, 0.1 + 0.032 * i
        c.ball((np.cos(a) * r, 0.03, np.sin(a) * r), (0.1 - 0.003 * i, 0.045, 0.09 - 0.002 * i), "meat")
    for i in range(6):
        a = i * 1.9
        c.limb((np.cos(a) * 0.1, 0.05, np.sin(a) * 0.14), (np.cos(a + 0.5) * 0.34, 0.09, np.sin(a + 0.5) * 0.36), 0.02, 0.015, "bone")
    for a in (0.6, 3.4, 5.0):
        c.ball((np.cos(a) * 0.36, 0.05, np.sin(a) * 0.36), (0.09, 0.045, 0.07), "cloth")


def on_back(c, kit):
    if kit == "remains":
        return remains(c)
    person(c, kit, {"hips": (0, 0.12, 0.05), "chest": (0.02, 0.14, -0.37), "neck": (0.03, 0.13, -0.58), "head": (0.06, 0.13, -0.71),
                    "elbowL": (0.46, 0.06, -0.3), "handL": (0.6, 0.05, -0.54), "elbowR": (-0.35, 0.07, -0.22), "handR": (-0.13, 0.25, -0.08),
                    "kneeL": (0.2, 0.09, 0.46), "footL": (0.24, 0.06, 0.86), "toeL": (0.31, 0.13, 0.94), "kneeR": (-0.2, 0.36, 0.34), "footR": (-0.24, 0.07, 0.6), "toeR": (-0.27, 0.05, 0.72)},
           (0, 1, 0), (0.5, 1, 0.1))
    torn_open(c, (0.0, 0.2, -0.14), 0.09)


def on_face(c, kit):
    if kit == "remains":
        return remains(c)
    person(c, kit, {"hips": (0, 0.12, 0.1), "chest": (-0.02, 0.13, -0.32), "neck": (-0.02, 0.11, -0.54), "head": (0.02, 0.1, -0.67),
                    "elbowL": (-0.32, 0.06, -0.68), "handL": (-0.26, 0.05, -0.98), "elbowR": (0.4, 0.06, -0.16), "handR": (0.42, 0.05, 0.14),
                    "kneeL": (-0.14, 0.07, 0.5), "footL": (-0.12, 0.06, 0.9), "toeL": (-0.16, 0.04, 1.02), "kneeR": (0.34, 0.08, 0.38), "footR": (0.22, 0.06, 0.74), "toeR": (0.28, 0.04, 0.86)},
           (0, -1, 0), (0.9, -0.35, -0.2))
    for x, z, r in ((0.05, -0.28, 0.06), (-0.08, -0.12, 0.05), (0.02, 0.02, 0.045)):
        torn_open(c, (x, 0.24, z), r, ribs=False)


def sitting(c, kit, alive=False):
    """Against a wall, which is behind."""
    if kit == "remains":
        return remains(c)
    head, look = ((0.0, 0.84, -0.03), (0.15, 0.1, 1)) if alive else ((0.05, 0.79, 0.04), (0.3, -0.8, 1))
    person(c, kit, {"hips": (0, 0.13, 0.02), "chest": (0.01, 0.52, -0.1), "neck": (0.02, 0.71, -0.09), "head": head,
                    "elbowL": (0.33, 0.33, -0.04), "handL": (0.42, 0.06, 0.12), "elbowR": (-0.28, 0.33, 0.06), "handR": (-0.05, 0.3, 0.16),
                    "kneeL": (0.18, 0.36, 0.36), "footL": (0.2, 0.06, 0.62), "toeL": (0.23, 0.05, 0.75), "kneeR": (-0.17, 0.11, 0.48), "footR": (-0.24, 0.07, 0.9), "toeR": (-0.3, 0.17, 0.94)},
           (0, 0.12, 1), look)
    torn_open(c, (-0.02, 0.33, 0.1), 0.07, (0, 0.2, 1), ribs=not alive)
    if not alive and kit == "soldier":  # the last magazine lies beside
        c.box((0.5, 0.03, 0.26), (0.03, 0.025, 0.08), "gun", edge=0.008)


def torn_half(c, kit):
    """Pulled out from under his own legs."""
    if kit == "remains":
        return remains(c)
    person(c, kit, {"hips": (0, 0.1, 0.1), "chest": (0, 0.13, -0.28), "neck": (0, 0.12, -0.5), "head": (0.02, 0.12, -0.63),
                    "elbowL": (-0.32, 0.06, -0.56), "handL": (-0.2, 0.05, -0.86), "elbowR": (0.36, 0.06, -0.44), "handR": (0.4, 0.05, -0.74),
                    "kneeL": (0, 0, 0.3), "footL": (0, 0, 0.3), "toeL": (0, 0, 0.3), "kneeR": (0, 0, 0.3), "footR": (0, 0, 0.3), "toeR": (0, 0, 0.3)},
           (0, -1, 0), (0.3, 0.2, -1), legless=True)
    c.ball((0, 0.09, 0.16), (0.14, 0.085, 0.1), "meat")
    for i in range(5):
        c.ball((np.sin(i * 1.7) * 0.03, 0.09, 0.2 + i * 0.05), 0.026, "bone")
    for k, x in enumerate((-0.09, 0.02, 0.1)):
        pts = [(x + 0.06 * np.sin(j * 1.3 + k), 0.035, 0.2 + j * 0.1) for j in range(5)]
        for a, b in zip(pts, pts[1:]):
            c.limb(a, b, 0.028, 0.026, "meat")


def nailed(c, kit):
    """On a wall, the arms spread. The wall is behind."""
    if kit == "remains":
        return remains(c)
    person(c, kit, {"hips": (0, 1.12, -0.02), "chest": (0, 1.54, -0.03), "neck": (0.0, 1.75, 0.0), "head": (0.05, 1.82, 0.08),
                    "elbowL": (0.45, 1.78, -0.08), "handL": (0.72, 1.98, -0.1), "elbowR": (-0.45, 1.76, -0.08), "handR": (-0.73, 1.94, -0.1),
                    "kneeL": (0.1, 0.72, 0.04), "footL": (0.05, 0.36, -0.04), "toeL": (0.06, 0.24, 0.03), "kneeR": (-0.08, 0.7, 0.05), "footR": (-0.03, 0.34, -0.02), "toeR": (-0.04, 0.22, 0.05)},
           (0, 0, 1), (0.25, -0.9, 0.8))
    torn_open(c, (0, 1.32, 0.09), 0.09, (0, 0, 1), ribs=False)
    for x, y in ((0.75, 2.0), (-0.76, 1.96)):
        c.limb((x, y, -0.14), (x, y, 0.02), 0.018, 0.026, "rust", "hard")
    for x, y, long in ((0.0, 1.22, 0.4), (0.05, 1.25, 0.24), (-0.05, 1.24, 0.3)):
        c.limb((x, y, 0.12), (x * 1.5, y - long, 0.1), 0.022, 0.012, "meat")


def gurney(c, whole):
    """A stretcher on wheels, somebody under the sheet."""
    for x in (-0.68, 0.68):
        for z in (-0.24, 0.24):
            c.limb((x, 0.09, z), (x * 0.8, 0.6, z), 0.016, 0.016, "steel", "hard")
            c.tube((x, 0.07, z - 0.018), (x, 0.07, z + 0.018), 0.068, "rubber")
    c.box((0, 0.28, 0), (0.56, 0.014, 0.22), "steel", edge=0.005)
    c.box((0, 0.63, 0), (0.86, 0.03, 0.29), "steel", edge=0.012)
    c.box((0, 0.69, 0), (0.83, 0.035, 0.26), "teal", edge=0.03)
    if whole:
        c.ball((-0.62, 0.79, 0), (0.12, 0.11, 0.11), "white")
        c.limb((-0.45, 0.76, 0), (0.05, 0.76, 0), 0.17, 0.14, "white")
        for s in (-1, 1):
            c.limb((0.0, 0.75, s * 0.07), (0.66, 0.74, s * 0.08), 0.1, 0.07, "white")
            c.ball((0.71, 0.81, s * 0.08), (0.05, 0.085, 0.05), "white")
        c.box((-0.05, 0.71, 0), (0.78, 0.02, 0.29), "white", edge=0.02)
        for x, r in ((-0.3, 0.12), (-0.1, 0.07), (-0.62, 0.06)):
            c.ball((x, 0.9 if x > -0.5 else 0.86, 0.02), (r, 0.07, r * 0.9), "meat", "paint")
        c.limb((-0.2, 0.71, 0.27), (-0.16, 0.42, 0.33), 0.036, 0.03, "flesh")  # an arm hangs out
        c.ball((-0.155, 0.37, 0.335), (0.033, 0.055, 0.025), "flesh")
    else:
        for x, z, r in ((-0.3, 0.02, 0.2), (0.1, -0.05, 0.16), (0.45, 0.05, 0.12)):
            c.ball((x, 0.73, z), (r, 0.03, r * 0.8), "meat")


def body_bag(c, kit):
    if kit == "remains":
        return remains(c)
    c.limb((0, 0.1, -0.72), (0, 0.13, -0.3), 0.12, 0.19, "dark")
    c.limb((0, 0.13, -0.3), (0, 0.1, 0.3), 0.19, 0.15, "dark")
    c.limb((0, 0.1, 0.3), (0, 0.1, 0.84), 0.15, 0.1, "dark")
    c.box((0, 0.265, -0.05), (0.012, 0.03, 0.62), "brass", "paint", edge=0)
    for z in (-0.55, 0.62):
        c.box((0, 0.13, z), (0.19, 0.12, 0.02), "olive", "paint", edge=0)
    c.box((0.06, 0.3, -0.3), (0.05, 0.02, 0.035), "yellow", "paint", edge=0)


def overturned(c, whole):
    """A steel table on its side: somebody hid behind it."""
    if whole:
        c.box((0, 0.42, 0), (0.86, 0.4, 0.028), "steel", edge=0.012)
        c.box((0, 0.42, 0.03), (0.8, 0.34, 0.01), "gun", edge=0.005)
        for x in (-0.76, 0.76):
            for y in (0.12, 0.72):
                c.limb((x, y, -0.02), (x, y, -0.66), 0.022, 0.022, "gun", "hard")
        for x, y in ((-0.3, 0.5), (0.12, 0.62), (0.4, 0.36), (-0.55, 0.3), (0.22, 0.24)):
            c.ball((x, y, 0.04), (0.032, 0.032, 0.02), "dark", "paint")
        return
    c.box((-0.4, 0.05, 0.05), (0.42, 0.028, 0.36), "steel", edge=0.01, rot=turn("y", 14) @ turn("x", 5))
    c.box((0.48, 0.08, -0.06), (0.36, 0.028, 0.33), "gun", edge=0.01, rot=turn("y", -24) @ turn("z", 9))
    for a in (0.4, 2.2, 4.0):
        c.limb((np.cos(a) * 0.3, 0.09, np.sin(a) * 0.3), (np.cos(a + 0.4) * 0.8, 0.05, np.sin(a + 0.4) * 0.4), 0.02, 0.02, "gun", "hard")


def vendor(c, lit):
    """It still sells food."""
    c.box((0, 0.95, 0), (0.44, 0.95, 0.32), "red", edge=0.03)
    c.box((0, 0.04, 0), (0.43, 0.05, 0.3), "dark", edge=0.01)
    c.box((-0.1, 1.15, 0.32), (0.28, 0.56, 0.012), "dark", edge=0.01)
    for r in range(4):
        c.box((-0.1, 0.76 + r * 0.26, 0.325), (0.27, 0.012, 0.012), "steel", edge=0.002)
        for k in range(5):
            if lit or (r + k) % 3 == 0:
                c.box((-0.3 + k * 0.1, 0.84 + r * 0.26, 0.33), (0.034, 0.06, 0.012), ("yellow", "teal", "olive", "gold")[(r * 2 + k) % 4], edge=0.006)
    c.box((-0.1, 1.79, 0.325), (0.29, 0.06, 0.012), "amber" if lit else "dark", edge=0.006)
    c.box((0.31, 1.3, 0.325), (0.08, 0.13, 0.012), "gun", edge=0.005)
    c.box((0.31, 1.36, 0.338), (0.055, 0.03, 0.006), "green" if lit else "dark", edge=0.003)
    c.box((-0.1, 0.38, 0.325), (0.26, 0.1, 0.014), "gun", edge=0.01)


def jars(c, whole):
    """A shelf of what they kept in glasses."""
    for x in (-0.48, 0.48):
        c.box((x, 0.8, 0), (0.02, 0.8, 0.16), "gun", edge=0.005)
    for y in (0.2, 0.68, 1.16, 1.58):
        c.box((0, y, 0), (0.48, 0.018, 0.16), "steel", edge=0.004)
    for r, y in enumerate((0.22, 0.7, 1.18)):
        for k in range(4):
            x = -0.34 + k * 0.225
            if whole:
                c.tube((x, y, 0), (x, y + 0.27, 0), 0.078, "brine")
                c.tube((x, y + 0.27, 0), (x, y + 0.31, 0), 0.082, "gun")
                c.ball((x, y + 0.13, 0.055), (0.035, 0.05 + 0.012 * ((r + k) % 3), 0.035), "flesh" if (r + k) % 2 else "meat", "paint")
            elif (r * 3 + k) % 4 == 0:
                c.tube((x, y, 0), (x, y + 0.08, 0), 0.078, "teal")
    if not whole:
        for i in range(7):
            c.ball((-0.4 + i * 0.13, 0.02, 0.2 + 0.05 * (i % 3)), (0.06, 0.02, 0.05), "meat" if i % 2 else "teal")


def extinguisher(c, whole):
    c.tube((0, 0.04, 0), (0, 0.46, 0), 0.085, "red")
    c.ball((0, 0.46, 0), (0.085, 0.06, 0.085), "red", "hard")
    c.box((0, 0.27, 0.083), (0.045, 0.07, 0.008), "white", "paint", edge=0)
    if whole:
        c.limb((0, 0.5, 0), (0, 0.57, 0), 0.025, 0.02, "steel", "hard")
        c.box((0.03, 0.59, 0), (0.07, 0.012, 0.018), "dark", edge=0.004)
        c.limb((0.03, 0.55, 0.02), (0.11, 0.42, 0.05), 0.014, 0.014, "rubber", "hard")
        c.limb((0.11, 0.42, 0.05), (0.1, 0.2, 0.06), 0.014, 0.022, "rubber", "hard")


THINGS = {  # the canvas in pixels, then the frames: what to build with which word
    "medkit_small": ((48, 36), [(medkit, False)]), "medkit": ((54, 42), [(medkit, True)]), "armor": ((60, 51), [(armor, "teal")]),
    "armor_big": ((60, 51), [(armor, "gold")]), "shells": ((48, 36), [(shells,)]), "bullets": ((44, 38), [(bullets,)]), "cells": ((30, 42), [(cells,)]),
    "fuel": ((36, 45), [(fuel,)]), "grenades": ((48, 36), [(grenades,)]), "key_red": ((36, 45), [(key, "ruby")]), "key_blue": ((36, 45), [(key, "sapphire")]),
    "rage": ((48, 44), [(rage,)]), "shield": ((44, 44), [(ward,)]), "double": ((46, 44), [(double,)]), "part": ((44, 46), [(part,)]),
    "charge": ((24, 28), [(charge, True), (charge, False)]), "canister": ((50, 86), [(canister, False), (canister, True)]),
    "barrel": ((52, 80), [(barrel, False), (barrel, True)]), "box": ((78, 74), [(box,)]), "tank": ((68, 172), [(tank, True), (tank, False)]),
    "brazier": ((54, 72), [(brazier,)]), "post": ((56, 156), [(post, True), (post, False)]), "hung": ((48, 222), [(hung,)]),
    "med": ((44, 104), [(station, "green", True), (station, "green", False)]), "ammo": ((44, 104), [(station, "amber", True), (station, "amber", False)]), "bones": ((60, 32), [(bones,)]),
    "console": ((72, 100), [(console, True), (console, False)]), "terminal": ((72, 100), [(console, True, "green")]), "shop": ((72, 100), [(console, True, "amber")]), "bottle": ((56, 96), [(bottle, True), (bottle, False)]), "statue": ((80, 154), [(statue, True), (statue, False)]), "crystal": ((78, 124), [(crystal, True), (crystal, False)]),
    "locker": ((88, 140), [(locker, True), (locker, False)]), "generator": ((92, 112), [(generator, False), (generator, True)]), "pallet": ((88, 98), [(pallet,)]),
    "bed": ((130, 124), [(bed,)]), "rack": ((64, 148), [(rack, True), (rack, False)]), "cart": ((112, 90), [(cart,)]), "coffin": ((144, 82), [(coffin, True), (coffin, False)]),
    "cocoon": ((76, 108), [(cocoon, True), (cocoon, False)]),
    "soldier_back": ((120, 60), [(on_back, "soldier"), (on_back, "remains")]), "soldier_face": ((120, 60), [(on_face, "soldier"), (on_face, "remains")]),
    "soldier_sits": ((90, 84), [(sitting, "soldier"), (sitting, "remains")]), "soldier_half": ((110, 50), [(torn_half, "soldier"), (torn_half, "remains")]),
    "doctor_back": ((120, 60), [(on_back, "doctor"), (on_back, "remains")]), "doctor_face": ((120, 60), [(on_face, "doctor"), (on_face, "remains")]),
    "doctor_sits": ((90, 84), [(sitting, "doctor"), (sitting, "remains")]), "doctor_nailed": ((128, 160), [(nailed, "doctor"), (nailed, "remains")]),
    "doctor_dying": ((90, 84), [(sitting, "doctor", True), (sitting, "doctor")]), "soldier_dying": ((90, 84), [(sitting, "soldier", True), (sitting, "soldier")]),
    "body_bag": ((130, 44), [(body_bag, "whole"), (body_bag, "remains")]), "gurney": ((136, 78), [(gurney, True), (gurney, False)]),
    "overturned": ((140, 76), [(overturned, True), (overturned, False)]), "vendor": ((72, 146), [(vendor, True), (vendor, False)]),
    "jars": ((80, 122), [(jars, True), (jars, False)]), "extinguisher": ((30, 50), [(extinguisher, True), (extinguisher, False)]),
}
DEAD = ("soldier_", "doctor_", "body_bag")


def thing(name):
    (w, h), frames = THINGS[name]
    done = []
    for f, *word in frames:
        c = Clay(PAINT)
        f(c, *word)
        up = name in ("charge", "canister", "barrel", "tank", "post", "hung", "med", "ammo", "console", "terminal", "shop", "bottle", "statue", "crystal",
                      "locker", "generator", "pallet", "bed", "rack", "cart", "coffin", "cocoon", "gurney", "overturned", "vendor", "jars", "extinguisher") or name.startswith(DEAD)
        img = c.stand(w, h, PPM, 25.0 if name == "charge" else 33.0 if name == "box" else 0.0 if up else 18.0, foot=9 if name == "box" else 3, pitch=8 if up else 16, grain=0.03, lit=True)
        done.append((outline(img), rim(c.relief, img)))
    return name, sheet([d[0] for d in done]), sheet([d[1].convert("RGBA") for d in done]).convert("RGB")


# ---------- fire, smoke, blood ----------

HEAT = np.array([rgb(h) for h in ("fffbe4", "ffeb96", "ffc84a", "ff9a24", "ee6212", "bc3a0c", "7c2410", "4c1c14", "33201c", "262022", "1c1a1e")], float)


def boil(size, balls, seed):
    """Balls of fire, the farthest first: (x, y, radius, how cold 0..1, how torn 0..1)."""
    y, x = np.mgrid[0:size, 0:size] - size / 2 + 0.5
    f = 0.55 * noise(seed, 8, size) + 0.45 * noise(seed + 1, 16, size)
    fine = noise(seed + 2, 32, size)
    dither = np.tile(BAYER, (size // 4 + 1, size // 4 + 1))[:size, :size]
    out = np.zeros((size, size, 4), "uint8")
    for bx, by, r, cold, torn in balls:
        dx, dy = (x - bx) / r, (y - by) / r
        d = np.hypot(dx, dy) + (f - 0.5) * 0.55
        light = 0.24 * (dx * 0.5 + dy * 0.8)  # the smoke is darker below
        v = cold + 0.34 * np.clip(d, 0, 1) ** 1.5 + (f - 0.5) * 0.3 + light * np.clip(cold * 1.6, 0, 1)
        on = (d < 1) & (fine * 0.75 + (1 - np.clip(d, 0, 1)) * 0.45 > torn)
        out[on, :3] = HEAT[np.clip((v * len(HEAT) + dither).astype(int), 0, len(HEAT) - 1)][on]
        out[on, 3] = 255
    return Image.fromarray(out)


def explosion():
    size, frames = 128, []
    r = rng(5)
    lumps = [(r.uniform(0, 2 * np.pi), r.uniform(0.3, 1.0), r.uniform(0.7, 1.2), r.uniform(-0.12, 0.12)) for _ in range(15)]
    for t in range(10):
        k = t / 9
        spread, big = 44 * (1 - (1 - k) ** 2.4), 13 + 13 * min(1, k * 2.2) - 5 * k
        cold, torn = [-0.05, 0.0, 0.08, 0.18, 0.3, 0.43, 0.56, 0.68, 0.78, 0.86][t], [0, 0, 0, 0.05, 0.16, 0.3, 0.44, 0.56, 0.68, 0.8][t]
        balls = [(np.cos(a) * spread * far * 0.86, np.sin(a) * spread * far * 0.8 - 7 * k * k * 1.6, big * s, cold + own + 0.1 * far, torn) for a, far, s, own in lumps]
        balls.sort(key=lambda b: -b[3])
        balls.append((0, -6 * k, (15 + 16 * min(1, k * 2.5)) * (1 - 0.3 * k), cold - 0.08, torn))
        img = boil(size, balls, 300 + t)
        d = ImageDraw.Draw(img)
        if t < 6:  # sparks fly ahead
            for i in range(16):
                a, far = i * 0.393 + 0.2 * np.sin(i * 7), (18 + 48 * (1 - (1 - t / 6) ** 2)) * (0.75 + 0.25 * np.sin(i * 5.3))
                x, y = size / 2 + np.cos(a) * far, size / 2 + np.sin(a) * far * 0.95
                back = 7 if t < 3 else 3
                d.line([x, y, x - np.cos(a) * back, y - np.sin(a) * back], fill=tuple(int(v) for v in HEAT[1 + t // 2]) + (255,), width=2 if t < 4 else 1)
        frames.append(img)
    return sheet(frames)


def flame():
    """A fire that burns on, eight pictures round and round."""
    frames = []
    for t in range(8):
        balls = []
        for i in range(14):
            k = (i / 14 + t / 8) % 1.0  # every ball rises and starts again below
            balls.append((np.sin(i * 2.4 + k * 3) * (13 - 9 * k), 24 - 46 * k, 11 * (1 - 0.72 * k), -0.05 + 0.5 * k, max(0.0, k * 0.9 - 0.25)))
        balls.sort(key=lambda b: -b[3])
        frames.append(boil(64, balls, 340))
    return sheet(frames)


def fireball():
    """What the warden throws."""
    return sheet([boil(48, [(4 * s, 3, 15, 0.42, 0.3), (-5, -4 * s, 13, 0.3, 0.1), (3, 4 * s, 12, 0.2, 0), (0, 0, 10.5, -0.02, 0)], 330 + i) for i, s in enumerate((1, -1))])


def star(size, rays, seed, colors, heart, wide=3.0):
    """Rays of light from the middle: [(angle, from, to)], a round heart."""
    y, x = np.mgrid[0:size, 0:size] - size / 2 + 0.5
    v = np.hypot(x, y) / max(heart, 0.1)
    for a, near, far in rays:
        along, off = x * np.cos(a) + y * np.sin(a), np.abs(-x * np.sin(a) + y * np.cos(a))
        k = np.clip((along - near) / max(far - near, 0.1), 0, 1)
        v = np.minimum(v, np.where((along > near) & (along < far), off / (wide * (1 - k) + 0.4) * 0.9 + 0.25 * k, 9))
    out = np.zeros((size, size, 4), "uint8")
    out[..., :3] = np.array([rgb(h) for h in colors])[np.clip((v * len(colors)).astype(int), 0, len(colors) - 1)]
    out[..., 3] = np.where(v < 1, 255, 0)
    return Image.fromarray(out)


def puff():
    """A bullet meets a wall: a star of sparks, then bits that fly on."""
    r, hot = rng(12), ["fffbe4", "ffe27a", "ffb02e", "e8601a"]
    way = [(r.uniform(0, 2 * np.pi), r.uniform(0.6, 1.0)) for _ in range(9)]
    size = 32
    return sheet([star(size, [(a, f * near, f * far) for a, f in way], 0, hot, heart, wide) for near, far, heart, wide in
                  ((0, 9, 5.0, 3.0), (2, 14, 4.2, 2.6), (7, 15.5, 2.2, 1.8), (11, 16, 0.3, 1.2), (13.5, 16, 0.2, 0.8))])


def spark():
    """A charge meets a wall or a body: the same in cold colours, with a ring."""
    r, cold = rng(31), ["ffffff", "c8ffff", "5ce6e6", "18808f"]
    size, frames = 40, []
    way = [(r.uniform(0, 2 * np.pi), r.uniform(0.6, 1.0)) for _ in range(8)]
    for near, far, heart, wide, ring in ((0, 10, 7.5, 3.4, 0), (3, 16, 6.0, 2.8, 10), (9, 19, 3.0, 2.0, 14), (14, 19.5, 0.3, 1.3, 17), (17, 19.5, 0.2, 0.9, 0)):
        img = star(size, [(a, f * near, f * far) for a, f in way], 0, cold, heart, wide)
        if ring:
            ImageDraw.Draw(img).ellipse([size / 2 - ring, size / 2 - ring * 0.9, size / 2 + ring, size / 2 + ring * 0.9], outline=(47, 192, 204, 255), width=2 if ring < 13 else 1)
        frames.append(img)
    return sheet(frames)


def bolt():
    """What the suits shoot: a ball of cold light with a wild rim."""
    frames = []
    for i in range(2):
        r = rng(41 + i)
        rays = [(k * 0.9 + i * 0.45, 6, r.uniform(15, 22)) for k in range(7)]
        frames.append(star(48, rays, 0, ["ffffff", "ffffff", "c8ffff", "5ce6e6", "2fb4c2", "18808f"], 14 + i, 5.0))
    return sheet(frames)


def blood():
    """Drops burst out of the wound, stretch and fall."""
    r, size, red = rng(61), 48, [tuple(int(v) for v in rgb(h)) + (255,) for h in ("c0281c", "9a1a12", "74100c", "520a08", "380607")]
    drops = [(r.uniform(-1, 1), r.uniform(-1.1, 0.5), r.uniform(1.4, 3.6), int(r.integers(0, 4))) for _ in range(34)]
    frames = []
    for t, (far, big, left) in enumerate(((0.36, 1.25, 34), (0.66, 1.1, 34), (0.86, 0.9, 30), (1.0, 0.7, 22), (1.1, 0.5, 12))):
        img = Image.new("RGBA", (size, size))
        d = ImageDraw.Draw(img)
        if t < 3:
            for i in range(7 - t * 2):
                a, q = r.uniform(0, 6.3), r.uniform(0, 5 + t * 2)
                x, y, s = size / 2 + np.cos(a) * q, size / 2 + np.sin(a) * q, (6.5 - t * 1.6) * r.uniform(0.6, 1)
                d.ellipse([x - s, y - s, x + s, y + s], fill=red[1 + i % 3])
        for vx, vy, s, shade in drops[:left]:
            x, y = size / 2 + vx * far * 21, size / 2 + vy * far * 19 + 11 * (t / 4) ** 2
            s *= big
            tail = (vx * 3.0 * (1 - t / 5), (vy + t * 0.35) * 3.0)
            d.line([x, y, x - tail[0], y - tail[1]], fill=red[shade + 1], width=max(1, round(s * 0.8)))
            d.ellipse([x - s / 2, y - s / 2, x + s / 2, y + s / 2], fill=red[shade])
        frames.append(img)
    return sheet(frames)


# ---------- what stays behind ----------

RED = ["8a120e", "74100c", "5c0c0a", "460807", "340506"]


def blot(size, radius, seed, colors, rough=0.35, waves=(3, 5, 8, 13), hole=0.0):
    """A ragged spot: colours from the middle out."""
    y, x = np.mgrid[0:size, 0:size] - size / 2 + 0.5
    a, d, r = np.arctan2(y, x), np.hypot(x, y), rng(seed)
    edge = sum(r.uniform(0.3, 1) * np.sin(a * k + r.uniform(0, 6.3)) / k ** 0.6 for k in waves)
    reach = np.maximum(radius * (1 + rough * edge / 3), 0.1)
    n = noise(seed, 8, size) * 0.6 + noise(seed + 1, 16, size) * 0.4
    k = np.clip(((d / reach + (n - 0.5) * 0.5) * len(colors)).astype(int), 0, len(colors) - 1)
    out = np.zeros((size, size, 4), "uint8")
    out[..., :3] = np.array([rgb(c) for c in colors])[k]
    out[..., 3] = np.where((d < reach) & (n + d / radius * 0.3 > hole), 255, 0)
    return Image.fromarray(out)


def splat(seed):
    """Blood that hit a wall: a blot, rays that end in drops, fine spray."""
    img, r = blot(64, 12.5, seed, RED, 0.95), rng(seed + 90)
    d = ImageDraw.Draw(img)
    red = [tuple(int(v) for v in rgb(c)) + (255,) for c in RED]
    for i in range(13):
        a, near, far, s = r.uniform(0, 6.3), r.uniform(7, 12), r.uniform(15, 29), r.uniform(0.9, 2.3)
        x, y = 32 + np.cos(a) * far, 32 + np.sin(a) * far
        if i < 8:
            d.line([32 + np.cos(a) * near, 32 + np.sin(a) * near, x, y], fill=red[2 + i % 2], width=1 if i % 3 else 2)
        d.ellipse([x - s, y - s, x + s, y + s], fill=red[1 + i % 3])
    for _ in range(26):
        a, far = r.uniform(0, 6.3), r.uniform(13, 31)
        x, y, s = 32 + np.cos(a) * far, 32 + np.sin(a) * far, int(r.integers(0, 2))
        d.rectangle([x, y, x + s, y + s], fill=red[int(r.integers(1, 5))])
    return img


def hole(seed):
    """A bullet hole: black, a bright torn edge, cracks, dust round it."""
    img, r = blot(64, 7.5, seed, ["050405", "0a090a", "0f0d0e", "3a3634", "6b6460"], 0.7), rng(seed)
    d = ImageDraw.Draw(img)
    for i in range(5):
        a, x, y = r.uniform(0, 6.3), 32.0, 32.0
        for _k in range(int(r.integers(3, 6))):
            a += r.uniform(-0.6, 0.6)
            to = (x + np.cos(a) * 4, y + np.sin(a) * 4)
            if np.hypot(to[0] - 32, to[1] - 32) > 6:
                d.line([x, y, *to], fill=(12, 11, 12, 255))
            x, y = to
    return img


def drag(seed):
    """Somebody was dragged along here: streaks from the top of the cell to its foot."""
    y, x = np.mgrid[0:64, 0:64]
    fine, slow = noise(seed, 32, 64)[9][None, :], noise(seed + 1, 4, 64)
    side = (x - 31.5 - 3 * np.sin(y / 64 * 6.3)) / 14
    v = 1.0 - np.abs(side) ** 2.2 + (fine - 0.5) * 1.5 + (slow - 0.5) * 0.9 + (noise(seed + 2, 32, 64) - 0.5) * 0.3
    out = np.zeros((64, 64, 4), "uint8")
    out[..., :3] = np.array([rgb(c) for c in RED[::-1]])[np.clip((v * 3.2).astype(int), 0, 4)]
    out[..., 3] = np.where((v > 0.42) & (np.abs(side) < 1.25), 255, 0)
    return Image.fromarray(out)


def hand(seed):
    """A hand on a wall that slid down."""
    img, r = Image.new("RGBA", (64, 64)), rng(seed)
    d = ImageDraw.Draw(img)
    red = [tuple(int(v) for v in rgb(c)) + (255,) for c in RED]
    for x, top, long in ((23, 12, 20), (28, 8, 27), (33, 9, 32), (38, 13, 24)):  # the fingers and how far each slid
        for k in range(4):
            if k != 1 or r.uniform() < 0.6:
                d.line([x + k - 1, 24, x + k - 1, 30 + long * r.uniform(0.5, 1)], fill=red[2 + k % 2])
        d.line([x + 0.5, top + 2, x + 0.5, 23], fill=red[1], width=4)
        d.ellipse([x - 2, top, x + 3, top + 5], fill=red[0])
    d.ellipse([22, 20, 41, 35], fill=red[1])
    d.ellipse([26, 23, 37, 31], fill=red[3])
    d.line([22, 28, 14, 20], fill=red[1], width=4)
    d.ellipse([11, 17, 16, 22], fill=red[0])
    return img


def boots(seed):
    """Two steps in blood, a left one and a right one."""
    img, r = Image.new("RGBA", (64, 64)), rng(seed)
    d = ImageDraw.Draw(img)
    red = [tuple(int(v) for v in rgb(c)) + (255,) for c in RED]
    for x, y in ((21, 33), (36, 5)):
        d.ellipse([x, y, x + 9, y + 15], fill=red[2])
        d.rectangle([x + 2, y + 8, x + 7, y + 18], fill=red[2])
        d.ellipse([x + 1, y + 17, x + 8, y + 24], fill=red[1])
        for k in range(y + 2, y + 24, 3):  # the sole
            d.line([x, k, x + 10, k], fill=(0, 0, 0, 0))
        for _ in range(9):
            d.point([x + r.uniform(0, 9), y + r.uniform(0, 24)], fill=(0, 0, 0, 0))
    return img


def bare(seed):
    """Two steps of bare feet in blood, a left one and a right one: heel, the outer edge, the ball, five toes."""
    img, r = Image.new("RGBA", (64, 64)), rng(seed)
    d = ImageDraw.Draw(img)
    red = [tuple(int(v) for v in rgb(c)) + (255,) for c in RED]
    for x, y, s in ((25, 33, -1), (40, 5, 1)):  # s: where the little toe is
        d.ellipse([x - 3, y + 17, x + 3, y + 24], fill=red[1])
        d.line([x + s * 2, y + 19, x + s * 3, y + 9], fill=red[2], width=3)
        d.ellipse([x - 5, y + 5, x + 5, y + 12], fill=red[2])
        d.ellipse([x - s * 4 - 2, y - 1, x - s * 4 + 1, y + 3], fill=red[1])  # the big one
        for k in range(4):
            tx, ty = x - s * 1 + s * k * 2, y + (0, 0, 1, 3)[k]
            d.line([tx, ty, tx, ty + 1], fill=red[1])
        for _ in range(8):
            d.point([x + r.uniform(-5, 5), y + r.uniform(5, 24)], fill=(0, 0, 0, 0))
    return img


def soot():
    y, x = np.mgrid[0:64, 0:64] - 31.5
    a, d = np.arctan2(y, x), np.hypot(x, y)
    n = noise(63, 8, 64) * 0.6 + noise(64, 16, 64) * 0.4
    rays = 0.5 + 0.5 * np.sin(a * 11 + 3 * np.sin(a * 3))
    v = 1.18 - d / (23 + 8 * rays * n) + (n - 0.5) * 0.6
    out = np.zeros((64, 64, 4), "uint8")
    out[..., :3] = np.array((9, 8, 9)) + (n * 12)[..., None].astype(int)
    out[..., 3] = np.round(np.clip(v * 1.3, 0, 1) * 5) / 5 * 205 * (d < 31)
    return Image.fromarray(out)


def shadow():
    y, x = np.mgrid[0:64, 0:64] - 31.5
    out = np.zeros((64, 64, 4), "uint8")
    out[..., 3] = np.round(np.clip(1.25 - np.hypot(x, y) / 25, 0, 0.75) * 9) / 9 * 200
    return Image.fromarray(out)


def small(rows, colors):
    """A tiny thing drawn by hand in the middle of its cell: a digit is a colour."""
    img, x0, y0 = Image.new("RGBA", (64, 64)), 32 - len(rows[0]) // 2, 32 - len(rows) // 2
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch != ".":
                img.putpixel((x0 + x, y0 + y), tuple(int(v) for v in rgb(colors[int(ch)])) + (255,))
    return img


def litter():
    """Marks and pieces, cells of 64 pixels = 1 m; the order is that of scripts/world/litter.gd."""
    meat, brass = ["2a0605", "5c0d0a", "8a1a14", "b83a2a", "d8705a"], ["4a320c", "8a601a", "c8942a", "f6d678"]
    cells = [hole(41), hole(42), splat(51), splat(52), splat(53), blot(64, 27, 54, ["6a0d0a", "620c0a", "540a08", "440706", "340506"], 0.42, (2, 3, 5, 7)), soot(), shadow(),
             small(["..12", ".122", "1231", "011."], brass), small([".555", "2555", "2355", "234.", "11.."], [*brass, "8a1c14", "c23a26"]),
             small(["..111..", ".12321.", "1234321", "0123320", ".012210", "..000.."], meat), small([".110.", "12321", "13431", "01220", ".000."], meat),
             small(["11....", "1221..", ".1221.", "..1221", "....11"], ["6a6050", "b8ad96", "e6dcc4"]), small([".1.", "121", ".1."], ["ff9020", "ff9020", "ffe88c"]),
             small(["110.", ".121", "..10"], ["3a3a3c", "77787c", "a8aab0"]), small([".1", "12", "01"], ["520908", "8a120e", "b8281c"]),
             drag(71), hand(72), boots(73), bare(74)]
    out = Image.new("RGBA", (512, 192))
    for i, c in enumerate(cells):
        out.paste(c, (i % 8 * 64, i // 8 * 64))
    return out


def rat():
    """Sits, looks up, two steps of a run; from its side."""
    fur = ["0a0808", "241c1a", "3e322c", "5e4c42", "a07868", "ff5a2a"]
    poses = [["............", "....111.....", "..1233211...", ".12333332151", ".122333332240", "411221122110", ".44.........."],
             ["........111.", "....1112251.", "..123333224.", ".12333332110", ".1223333211.", "4112211221..", ".44........."],
             ["............", "............", "..11111111..", "4123333322511", ".1233333332240", ".11.11..11.1.", "11...1.1...1"],
             ["............", "...111111...", "412333332211.", ".12333333325140", "..1222222211.", "...11.1.11...", "...1.11..1..."]]
    out = Image.new("RGBA", (128, 24))
    for i, rows in enumerate(poses):
        for y, row in enumerate(rows):
            for x, ch in enumerate(row):
                if ch != ".":
                    for k in range(4):
                        px, py = i * 32 + x * 2 + k % 2, 24 - (len(rows) - y) * 2 + k // 2
                        if px < (i + 1) * 32:
                            out.putpixel((px, py), tuple(int(v) for v in rgb(fur[int(ch)])) + (255,))
    return out


EFFECTS = {"rat": rat, "flame": flame, "litter": litter, "explosion": explosion, "fireball": fireball, "puff": puff, "spark": spark, "bolt": bolt, "blood": blood}


def look(path):
    """All of it on one sheet, three times as large."""
    out, x, y, low = Image.new("RGBA", (420, 560), (84, 82, 98, 255)), 2, 2, 0
    pictures = [Image.open(OUT / f"{n}.png").convert("RGBA") for n in [*THINGS, "puff", "spark", "bolt", "blood", "fireball", "explosion"]]
    marks = Image.open(OUT / "litter.png").convert("RGBA")
    pictures[-1:-1] = [marks.crop((x, y, x + 256, y + 64)) for y in (0, 64, 128) for x in (0, 256)][:5]
    pictures[-1:] = [pictures[-1].crop((i * 384, 0, min(pictures[-1].width, i * 384 + 384), 128)).resize((192, 64), 0) for i in range(4)]
    for p in pictures:
        if x + p.width > out.width:
            x, y, low = 2, y + low + 2, 0
        out.alpha_composite(p, (x, y))
        x, low = x + p.width + 3, max(low, p.height)
    out.resize((out.width * 3, out.height * 3), 0).convert("RGB").save(path)


def main(names):
    if names[:1] == ["look"]:
        return look(names[1])
    with ProcessPoolExecutor(8) as pool:
        for name, img, relief in pool.map(thing, [n for n in THINGS if not names or n in names]):
            img.save(OUT / f"{name}.png")
            relief.save(OUT / f"{name}_n.png")
    for name, f in EFFECTS.items():
        if not names or name in names:
            f().save(OUT / f"{name}.png")


if __name__ == "__main__":
    main(sys.argv[1:])
