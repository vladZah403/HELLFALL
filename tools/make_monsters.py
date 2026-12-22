"""Sculpts and draws HELLFALL's monsters: python tools/make_monsters.py [name ...]

A sheet has 12 columns: 4 steps, wind-up, strike, pain, 5 of dying (the warden
has 2 more: it opens its ribs, it throws fire); and 8 rows:
the monster turned by 45 degrees each (the first one looks at the player).
Dying is drawn in the first row only. NAME_n.png beside it is for the lamps: red and
green where a pixel faces, blue 1 what glows, 0.5 the outline, where the light draws a rim.
"""
import sys
from concurrent.futures import ProcessPoolExecutor
from math import cos, pi, sin
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from clay import Clay, turn  # noqa: E402
from make_art import outline  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "assets/sprites"
STEPS, WIND, STRIKE, PAIN, DEATH, OPEN, THROW = 4, 4, 5, 6, 7, 12, 13
COLUMNS = 12

STEEL = "0c0e10 1f252a 39434a 5a676e 85949a b4c0c2"
BONE = "1d1712 4a3d2e 7d6b50 ab9875 d2c19c f0e6c8"
DARK = "070708 121215 202126 33353c 4a4d55"


def both(f):
    for side in (-1, 1):
        f(side)


def crawler(act, k):
    """A low six-legged thing with a split shell; hunts in packs."""
    c = Clay({"shell": "0b0d08 1f2614 3a4820 5c6f2c 86983c b3bd5c", "flesh": "1a0c0e 42191c 6f2b2a 9a4738",
              "bone": BONE, "eye": ("glow", "c46a10 ffb020 ffe680"), "leg": "0a0907 1c1a12 343020 524c30 77704a"})
    up = {WIND: 0.1, STRIKE: 0.16}.get(act, 0.0)
    out = {STRIKE: 0.16, PAIN: -0.12}.get(act, 0.0)
    both(lambda s: c.ball((s * 0.12, 0.4, -0.12), (0.19, 0.17, 0.36), "shell", "hard", turn("z", -s * 14)))
    c.ball((0, 0.3, -0.06), (0.22, 0.13, 0.34), "flesh")
    c.ball((0, 0.32 + up, 0.3 + out), (0.17, 0.13, 0.17), "shell")
    for x, y in ((-0.08, 0.06), (0.08, 0.06), (0, 0.1), (-0.13, 0.01), (0.13, 0.01)):
        c.ball((x, 0.31 + up + y, 0.43 + out), 0.034 if y < 0.05 else 0.045, "eye", "hard")
    gape = 0.12 if act in (WIND, STRIKE, PAIN) else 0.04
    both(lambda s: c.limb((s * 0.09, 0.22 + up, 0.4 + out), (s * (0.05 + gape), 0.14 + up, 0.62 + out), 0.04, 0.012, "bone", "hard"))
    for n, z in enumerate((0.2, -0.06, -0.32)):
        for s in (-1, 1):
            swing = sin(k * pi / 2 + (n + (s > 0)) * pi)
            lift = max(0, cos(k * pi / 2 + (n + (s > 0)) * pi)) * 0.1 if act < STEPS else 0
            if act == STRIKE and n == 0:
                swing, lift = 1.5, 0.3
            foot = (s * 0.62, 0.02 + lift, z * 1.9 + swing * 0.12)
            knee = (s * 0.46, 0.5 + lift * 0.5, z * 1.45 + swing * 0.05)
            c.limb((s * 0.15, 0.3, z), knee, 0.05, 0.038, "leg", "hard")
            c.limb(knee, foot, 0.038, 0.012, "leg", "hard")
    for z in (-0.02, -0.18, -0.34):
        c.limb((0, 0.52, z), (0, 0.64, z - 0.09), 0.035, 0.008, "bone", "hard")
    return c


def shooter(act, k):
    """Somebody sealed in a containment suit with a discharge cannon for an arm."""
    c = Clay({"suit": "140d08 3a2412 69421c 97652a c08a3e dcb265", "steel": STEEL, "rubber": DARK,
              "glow": ("glow", "18a0b0 5ce6e6 d8ffff")})
    s0 = sin(k * pi / 2) if act < STEPS else 0.35
    lean = {PAIN: -0.12, WIND: 0.03, STRIKE: -0.04}.get(act, 0.03)
    for s in (-1, 1):
        z = s * s0 * 0.26
        lift = max(0, cos(k * pi / 2) * s) * 0.1 if act < STEPS else 0
        knee = (s * 0.17, 0.5 + lift * 0.6, z * 0.5 + 0.09)
        c.limb((s * 0.12, 0.92, 0), knee, 0.125, 0.1, "suit")
        c.limb(knee, (s * 0.17, 0.14 + lift, z), 0.1, 0.085, "suit")
        c.ball((s * 0.17, 0.08 + lift, z + 0.06), (0.1, 0.085, 0.17), "rubber", "hard")
        c.ball((knee[0], knee[1], knee[2] + 0.07), (0.08, 0.09, 0.05), "rubber", "hard")
    c.ball((0, 1.12, lean * 0.5), (0.25, 0.3, 0.2), "suit")
    c.ball((0, 1.32, lean), (0.3, 0.17, 0.2), "suit")
    c.box((0, 0.93, 0.01), (0.23, 0.045, 0.19), "rubber")
    c.box((0.02, 1.2, 0.2 + lean * 0.7), (0.12, 0.1, 0.045), "steel")
    c.box((0.02, 1.2, 0.25 + lean * 0.7), (0.07, 0.025, 0.04), "glow", "paint")
    both(lambda s: c.limb((s * 0.1, 1.42, -0.23), (s * 0.1, 1.04, -0.23), 0.09, 0.09, "steel", "hard"))
    c.ball((0, 1.62, 0.02 + lean), (0.19, 0.2, 0.2), "steel")
    c.ball((0, 1.62, 0.17 + lean), (0.145, 0.1, 0.1), "glow", "paint")
    c.box((0, 1.62, 0.2 + lean), (0.012, 0.12, 0.1), "steel", "paint")
    both(lambda s: c.limb((s * 0.1, 1.5, 0.17 + lean), (s * 0.16, 1.28, 0.2 + lean), 0.03, 0.03, "rubber", "hard"))
    # the free arm
    hand = (-0.4, 0.84, 0.12 - s0 * 0.14) if act != PAIN else (-0.5, 1.25, 0.2)
    c.limb((-0.29, 1.36, lean), (-0.41, 1.08, 0), 0.1, 0.08, "suit")
    c.limb((-0.41, 1.08, 0), hand, 0.08, 0.07, "suit")
    c.ball(hand, 0.085, "rubber", "hard")
    # the cannon
    aim = {WIND: (0.24, 1.26, 0.56), STRIKE: (0.24, 1.32, 0.48), PAIN: (0.46, 0.9, 0.4)}.get(act, (0.34, 0.92, 0.46))
    c.limb((0.29, 1.36, lean), (0.4, 1.12, 0.02), 0.11, 0.1, "suit")
    d = np.array(aim) - (0.4, 1.12, 0.02)
    d /= np.linalg.norm(d)
    a = np.array((0.4, 1.12, 0.02))
    c.tube(a, aim, 0.1, "steel")
    c.tube(a + d * 0.12, a + d * 0.2, 0.125, "rubber")
    c.tube(a + d * 0.3, a + d * 0.36, 0.12, "rubber")
    c.ball(np.array(aim) + d * 0.02, 0.06 if act not in (WIND, STRIKE) else 0.11, "glow", "hard")
    return c


def hunter(act, k):
    """Lean, bent forward, blades for hands and a mask of bone; runs around you."""
    c = Clay({"skin": "0b0710 221432 3f2552 613c72 875a92 ad83b0", "bone": BONE, "eye": ("glow", "d02818 ff6a30 ffd080"), "dark": DARK})
    s0 = sin(k * pi / 2) if act < STEPS else 0.5
    bob = abs(cos(k * pi / 2)) * 0.05 if act < STEPS else {WIND: -0.05, STRIKE: -0.14}.get(act, 0.0)
    fwd = {STRIKE: 0.2, PAIN: -0.16}.get(act, 0.04)
    for s in (-1, 1):
        z = s * s0 * 0.34
        lift = max(0, cos(k * pi / 2) * s) * 0.16 if act < STEPS else 0
        hip = (s * 0.12, 0.92 + bob, -0.12)
        knee = (s * 0.2, 0.68 + lift + bob * 0.5, 0.16 + z * 0.6)
        hock = (s * 0.2, 0.34 + lift, -0.16 + z)
        foot = (s * 0.21, 0.05 + lift, 0.06 + z)
        c.limb(hip, knee, 0.12, 0.075, "skin")
        c.limb(knee, hock, 0.07, 0.045, "skin")
        c.limb(hock, foot, 0.045, 0.05, "skin")
        for x in (-0.05, 0.05):
            c.limb(foot, (foot[0] + x, 0.02 + lift, foot[2] + 0.17), 0.035, 0.012, "bone", "hard")
    c.ball((0, 0.96 + bob, -0.1), (0.16, 0.15, 0.15), "skin")
    c.limb((0, 1.0 + bob, -0.08), (0, 1.26 + bob, 0.1 + fwd), 0.12, 0.17, "skin")
    c.ball((0, 1.28 + bob, 0.1 + fwd), (0.25, 0.18, 0.2), "skin")
    for y, z in ((1.08, -0.2), (1.24, -0.1), (1.38, 0.0)):
        c.limb((0, y + bob, z + fwd * 0.7), (0, y + 0.13 + bob, z - 0.16 + fwd * 0.7), 0.045, 0.008, "bone", "hard")
    for y in (1.12, 1.2, 1.28):
        both(lambda s: c.limb((s * 0.04, y + bob, 0.25 + fwd), (s * 0.2, y + 0.03 + bob, 0.15 + fwd), 0.018, 0.014, "bone", "hard"))
    head = np.array((0, 1.48 + bob, 0.3 + fwd))
    c.limb((0, 1.36 + bob, 0.14 + fwd), head, 0.09, 0.1, "skin")
    c.ball(head + (0, 0.01, 0.07), (0.125, 0.16, 0.12), "bone", "hard")
    c.ball(head + (0, -0.12, 0.1), (0.08, 0.07, 0.08), "dark", "hard")
    both(lambda s: c.ball(head + (s * 0.056, 0.025, 0.165), (0.044, 0.03, 0.035), "eye", "hard", turn("z", s * 28)))
    both(lambda s: c.limb(head + (s * 0.08, 0.12, 0.03), head + (s * 0.17, 0.3, -0.12), 0.036, 0.008, "bone", "hard"))
    for s in (-1, 1):
        shoulder = np.array((s * 0.27, 1.34 + bob, 0.1 + fwd))
        if act == WIND:
            elbow, wrist, tip = (s * 0.46, 1.52, 0.06), (s * 0.36, 1.74, 0.2), (s * 0.2, 2.02, 0.62)
        elif act == STRIKE:
            elbow, wrist, tip = (s * 0.36, 1.12, 0.4), (s * 0.17, 0.98, 0.64), (-s * 0.08, 0.56, 0.96)
        elif act == PAIN:
            elbow, wrist, tip = (s * 0.5, 1.3, -0.04), (s * 0.62, 1.1, 0.12), (s * 0.82, 0.7, 0.3)
        else:
            elbow, wrist, tip = (s * 0.44, 1.06 + bob, 0.02 - s * s0 * 0.1), (s * 0.38, 0.86 + bob, 0.26 - s * s0 * 0.14), (s * 0.34, 0.34 + bob, 0.5 - s * s0 * 0.2)
        c.limb(shoulder, elbow, 0.085, 0.055, "skin")
        c.limb(elbow, wrist, 0.055, 0.05, "skin")
        c.limb(wrist, tip, 0.06, 0.01, "bone", "hard")
    return c


def brute(act, k):
    """A walking furnace with presses for fists; slow, but nothing stops it."""
    c = Clay({"hide": "120807 33130f 5c241a 863c28 ad5f3e cc8a60", "steel": STEEL, "dark": DARK,
              "fire": ("glow", "d8480f ff9020 ffe27a"), "paint": "1a1208 4a3208 8a5c0c c88a18 e8b030"})
    s0 = sin(k * pi / 2) if act < STEPS else 0.3
    roll = s0 * 0.05 if act < STEPS else 0
    fwd = {STRIKE: 0.12, PAIN: -0.12}.get(act, 0.0)
    for s in (-1, 1):
        z = s * s0 * 0.24
        lift = max(0, cos(k * pi / 2) * s) * 0.09 if act < STEPS else 0
        c.limb((s * 0.24, 0.9, 0), (s * 0.32, 0.5 + lift, z * 0.6 + 0.08), 0.22, 0.17, "hide")
        c.limb((s * 0.32, 0.5 + lift, z * 0.6 + 0.08), (s * 0.32, 0.18 + lift, z), 0.17, 0.15, "hide")
        c.box((s * 0.32, 0.09 + lift, z + 0.05), (0.19, 0.09, 0.25), "steel")
        c.box((s * 0.32, 0.5 + lift, z * 0.6 + 0.22), (0.12, 0.13, 0.05), "steel")
    c.ball((roll, 1.06, 0.02), (0.42, 0.34, 0.34), "hide")
    c.ball((roll, 1.46, fwd), (0.55, 0.44, 0.38), "hide")
    # the furnace in the chest
    f = np.array((roll, 1.36, 0.36 + fwd))
    c.box(f, (0.27, 0.21, 0.07), "steel", edge=0.03)
    for y in (-0.1, 0.0, 0.1):
        c.box(f + (0, y, 0.07), (0.2, 0.031, 0.05), "fire", "paint", edge=0.0)
    both(lambda s: c.tube((s * 0.2 + roll, 1.7, -0.3), (s * 0.24 + roll, 2.2, -0.42), 0.08, "dark", inner=0.05))
    both(lambda s: c.ball((s * 0.24 + roll, 2.16, -0.41), 0.05, "fire", "hard"))
    head = np.array((roll * 1.5, 1.88, 0.24 + fwd))
    c.ball(head, (0.16, 0.17, 0.17), "hide")
    c.box(head + (0, -0.11, 0.07), (0.15, 0.07, 0.13), "steel", edge=0.03)
    both(lambda s: c.ball(head + (s * 0.065, 0.035, 0.15), (0.034, 0.022, 0.04), "fire", "hard"))
    for s in (-1, 1):
        shoulder = np.array((s * 0.56 + roll, 1.72, fwd))
        c.ball(shoulder + (s * 0.04, 0.08, 0), (0.3, 0.23, 0.3), "steel", "hard", turn("z", -s * 18))
        c.box(shoulder + (s * 0.1, 0.12, 0.26), (0.2, 0.03, 0.1), "paint", "paint")
        if act == WIND:
            elbow, fist = (s * 0.84, 2.02, 0.1), (s * 0.5, 2.42, 0.24)
        elif act == STRIKE:
            elbow, fist = (s * 0.74, 1.34, 0.46), (s * 0.3, 0.8, 0.82)
        elif act == PAIN:
            elbow, fist = (s * 0.95, 1.5, -0.05), (s * 1.05, 1.14, 0.2)
        else:
            elbow, fist = (s * 0.84, 1.3, 0.02 - s * s0 * 0.1), (s * 0.8, 0.84, 0.2 - s * s0 * 0.16)
        c.limb(shoulder, elbow, 0.21, 0.17, "hide")
        c.limb(elbow, fist, 0.16, 0.15, "hide")
        c.box(fist, (0.21, 0.19, 0.21), "steel", edge=0.04)
        c.box(np.array(fist) + (0, 0.0, 0.2), (0.17, 0.05, 0.06), "paint", "paint", edge=0.0)
        c.tube(np.array(elbow) + (s * 0.1, 0, 0), np.array(fist) + (s * 0.12, 0.1, 0), 0.04, "dark")
    return c


def warden(act, k, ring=True, breath=0.0):
    """The keeper of the core, 3.5 m: bone grown through a broken reactor. A
    cracked ring stands behind its back, the core burns in a cage of ribs.
    The picture of the menu shows it without the ring, breathing."""
    c = Clay({"hide": "0a0a0c 1d1a20 38303a 5a4a52 85706e b49c8c", "bone": BONE, "steel": STEEL, "dark": DARK,
              "core": ("glow", "d8480f ff9020 ffe27a fffbe0"), "ring": ("glow", "a8340c f07a18 ffd35c")})
    s0 = sin(k * pi / 2) if act < STEPS else 0.4
    bob = abs(cos(k * pi / 2)) * 0.06 if act < STEPS else {WIND: 0.06, STRIKE: -0.3, OPEN: 0.05, PAIN: -0.08}.get(act, 0.0)
    bob += breath * 0.045
    fwd = {STRIKE: 0.34, PAIN: -0.2, OPEN: -0.14, THROW: 0.16}.get(act, 0.06)
    wide = {OPEN: 0.15, THROW: 0.17, PAIN: 0.06}.get(act, 0.0) + breath * 0.045
    for s in (-1, 1):
        z = s * s0 * 0.46
        lift = max(0, cos(k * pi / 2) * s) * 0.2 if act < STEPS else 0
        hip, knee = (s * 0.26, 1.42 + bob, -0.1), (s * 0.46, 1.0 + lift + bob * 0.5, 0.26 + z * 0.6)
        hock, foot = (s * 0.46, 0.5 + lift, -0.22 + z), (s * 0.5, 0.1 + lift, 0.1 + z)
        c.limb(hip, knee, 0.24, 0.16, "hide")
        c.limb(knee, hock, 0.15, 0.1, "hide")
        c.limb(hock, foot, 0.1, 0.12, "bone", "hard")
        c.ball(np.array(knee) + (0, 0.02, 0.1), (0.14, 0.18, 0.1), "bone", "hard")
        for x in (-0.13, 0, 0.13):
            c.limb(foot, (foot[0] + x, 0.04 + lift, foot[2] + 0.34), 0.07, 0.02, "bone", "hard")
    c.ball((0, 1.5 + bob, -0.1), (0.34, 0.26, 0.28), "hide")
    c.limb((0, 1.55 + bob, -0.12), (0, 2.1 + bob, 0.0 + fwd), 0.2, 0.28, "hide")
    c.ball((0, 2.36 + bob, -0.04 + fwd), (0.56, 0.36, 0.34), "hide")
    # the core and its ribs
    core = np.array((0, 2.02 + bob, 0.2 + fwd))
    c.ball(core, (0.25 if act not in (OPEN, THROW) else 0.33) + breath * 0.035, "core", "hard")
    for n, y in enumerate((-0.26, -0.1, 0.06, 0.22)):
        for s in (-1, 1):
            a, b = core + (s * 0.36, y + 0.08, -0.2), core + (s * (0.34 + wide), y, 0.14)
            c.limb(a, b, 0.05, 0.045, "bone", "hard")
            c.limb(b, core + (s * (0.07 + wide * 1.5), y - 0.05, 0.3 - n * 0.015), 0.045, 0.02, "bone", "hard")
    # the ring of the reactor, broken at the top
    mid = np.array((0, 2.5 + bob, -0.46 + fwd * 0.6))
    for n in range(14 if ring else 0):
        a0, a1 = np.radians(n * 360 / 14 + 100), np.radians((n + 1) * 360 / 14 + 100)
        if n in (0, 13, 4):
            continue
        p, q = (mid + (cos(a) * 0.92, sin(a) * 0.92, 0) for a in (a0, a1))
        c.limb(p, q, 0.085, 0.085, "steel", "hard")
        if n % 2:
            c.limb(p + (0, 0, 0.07), q + (0, 0, 0.07), 0.04, 0.04, "ring", "hard")
            c.limb(p - (0, 0, 0.07), q - (0, 0, 0.07), 0.04, 0.04, "ring", "hard")
    if ring:
        both(lambda s: c.limb((s * 0.3, 2.3 + bob, -0.2 + fwd), mid + (s * 0.86, 0.1, 0), 0.06, 0.05, "steel", "hard"))
        c.limb((0, 1.8 + bob, -0.2 + fwd), mid + (0, -0.88, 0), 0.06, 0.05, "steel", "hard")
    # a long skull without eyes, a slit of fire in it
    head = np.array((0, 2.78 + bob, 0.34 + fwd * 1.3))
    c.limb((0, 2.5 + bob, 0.1 + fwd), head, 0.17, 0.14, "hide")
    c.ball(head + (0, 0.06, 0.04), (0.19, 0.2, 0.27), "bone", "hard", turn("x", 20))
    c.box(head + (0, 0.05, 0.27), (0.13, 0.026, 0.1), "core", "paint", edge=0.0)
    gape = 0.12 if act in (WIND, OPEN, THROW, PAIN) else 0.03
    c.limb(head + (0, -0.12, 0.02), head + (0, -0.16 - gape, 0.26), 0.1, 0.06, "bone", "hard")
    for s in (-1, 1):
        a = head + (s * 0.14, 0.16, -0.04)
        b = a + (s * 0.26, 0.16, -0.12)
        c.limb(a, b, 0.07, 0.055, "bone", "hard")
        c.limb(b, b + (s * 0.02, 0.34, 0.12), 0.055, 0.012, "bone", "hard")
    for s in (-1, 1):
        shoulder = np.array((s * 0.62, 2.52 + bob, fwd))
        c.ball(shoulder + (s * 0.02, 0.06, 0), (0.25, 0.22, 0.25), "bone", "hard", turn("z", -s * 24))
        if act == WIND:
            elbow, wrist, tip = (s * 0.98, 2.96 + breath * 0.03, 0.0), (s * 0.72, 3.4 + breath * 0.02, 0.16), (s * 0.42, 3.72, 0.62)
        elif act == STRIKE:
            elbow, wrist, tip = (s * 0.86, 1.86, 0.62), (s * 0.5, 1.3, 1.0), (s * 0.22, 0.42, 1.36)
        elif act == OPEN:
            elbow, wrist, tip = (s * 1.08, 2.2, -0.2), (s * 1.44, 2.46, 0.06), (s * 1.6, 2.98, 0.44)
        elif act == THROW:
            elbow, wrist, tip = (s * 0.94, 2.16, 0.36), (s * 0.82, 2.16, 0.86), (s * 0.62, 2.36, 1.42)
        elif act == PAIN:
            elbow, wrist, tip = (s * 1.06, 2.3, -0.1), (s * 1.2, 1.84, 0.1), (s * 1.48, 1.26, 0.3)
        else:
            z = s * s0
            elbow, wrist, tip = (s * 0.98, 1.98 + bob, -0.02 - z * 0.16), (s * 0.94, 1.44 + bob, 0.3 - z * 0.22), (s * 0.82, 0.62 + bob, 0.62 - z * 0.3)
        c.limb(shoulder, elbow, 0.18, 0.12, "hide")
        c.limb(elbow, wrist, 0.13, 0.11, "hide")
        c.tube(np.array(elbow) * 0.7 + np.array(wrist) * 0.3, np.array(elbow) * 0.25 + np.array(wrist) * 0.75, 0.15, "steel")
        c.limb(wrist, tip, 0.13, 0.02, "bone", "hard")
        for x in (-0.12, 0.12):
            c.limb(wrist, np.array(wrist) * 0.45 + np.array(tip) * 0.55 + (x * 1.6, 0, 0.05), 0.07, 0.015, "bone", "hard")
    return c


def moth(act, k):
    """A dried husk under four torn wings; circles overhead and dives claws first."""
    c = Clay({"husk": "0d0a08 2b2018 523d2c 7d6046 a88862 d0b48a", "wing": "120a10 30192a 57304a 84506a b3808c dcb4a8", "bone": BONE,
              "eye": ("glow", "2a9a20 7cf04a e8ffc0"), "vein": "0a0608 1c0f18 341a2a 4c2a3c"})
    flap = {WIND: 62, STRIKE: 22, PAIN: -38}.get(act, [48, 8, -34, 4][k % 4])
    dive = act == STRIKE
    y = 0.62 + (0.05 if act == WIND else 0) - (flap * 0.0012 if act < STEPS else 0)
    # the belly hangs when it hovers and trails when it dives
    tail = [(0, y - 0.12, -0.2), (0, y - 0.3, -0.3), (0, y - 0.46, -0.24)] if not dive else [(0, y + 0.04, -0.28), (0, y + 0.08, -0.5), (0, y + 0.1, -0.7)]
    for (p, q), r in zip(zip([(0, y, -0.06)] + tail, tail), (0.14, 0.12, 0.085)):
        c.limb(p, q, r, r * 0.8, "husk")
    for p in tail:
        c.ball(p, (0.125, 0.05, 0.1), "vein", "hard")
    c.limb(tail[-1], np.array(tail[-1]) + ((0, -0.14, 0.1) if not dive else (0, 0.0, -0.2)), 0.04, 0.008, "bone", "hard")
    c.ball((0, y + 0.02, 0.02), (0.17, 0.17, 0.2), "husk")
    both(lambda s: c.ball((s * 0.07, y + 0.15, -0.04), (0.09, 0.07, 0.14), "bone", "hard", turn("z", -s * 24)))
    head = np.array((0, y + (0.06 if not dive else -0.04), 0.24))
    c.ball(head, (0.12, 0.12, 0.13), "bone", "hard")
    both(lambda s: c.ball(head + (s * 0.07, 0.03, 0.08), (0.055, 0.065, 0.05), "eye", "hard", turn("z", s * 20)))
    both(lambda s: c.limb(head + (s * 0.04, 0.1, 0.02), head + (s * 0.16, 0.3, 0.02), 0.018, 0.008, "vein", "hard"))
    gape = 0.07 if act in (WIND, STRIKE, PAIN) else 0.02
    both(lambda s: c.limb(head + (s * 0.05, -0.08, 0.08), head + (s * (0.02 + gape), -0.2, 0.15), 0.028, 0.008, "bone", "hard"))
    for s in (-1, 1):
        a = np.radians(flap)
        for length, width, z, lag in ((0.44, 0.21, 0.0, 0.0), (0.33, 0.17, -0.16, -0.5)):
            b = a + lag * (1 if flap > 0 else -0.6)
            root = np.array((s * 0.1, y + 0.12, z))
            out = np.array((s * cos(b), sin(b), -0.16 if not dive else -0.5))
            c.ball(root + out * length, (length, 0.016, width), "wing", "hard", turn("z", s * np.degrees(b)) @ turn("x", -48))
            c.limb(root, root + out * length * 1.85 + (0, 0, 0.06), 0.026, 0.01, "vein", "hard")
            c.limb(root + out * length * 0.7, root + out * length * 1.5 - (0, width * 0.6, width * 0.5), 0.014, 0.006, "vein", "hard")
        for n, z in enumerate((0.1, -0.04)):
            hip = (s * 0.1, y - 0.1, z)
            if dive:
                knee, claw = (s * 0.2, y - 0.16, z + 0.26), (s * 0.1, y - 0.18, z + 0.52)
            elif act == WIND:
                knee, claw = (s * 0.26, y - 0.1, z + 0.14), (s * 0.24, y + 0.08, z + 0.34)
            else:
                knee, claw = (s * 0.2, y - 0.26, z + 0.08), (s * 0.12, y - 0.46, z + 0.02)
            c.limb(hip, knee, 0.035, 0.026, "husk", "hard")
            c.limb(knee, claw, 0.026, 0.008, "bone", "hard")
    return c


def burster(act, k):
    """A bag of glowing gas on two short legs. It has only one blow, its last."""
    big = {WIND: 1.16, STRIKE: 1.3, PAIN: 0.95}.get(act, 1.0 + 0.03 * sin(k * pi / 2))
    c = Clay({"skin": "120a0c 3a1e20 6a3834 965a48 bd8464 dcb088", "vein": "1a0610 4a1226 7e2438 a84450",
              "gas": ("glow", "8a7a10 d8d02a f4ff8a ffffe0"), "dark": DARK, "bone": BONE})
    for s in (-1, 1):
        z = s * (sin(k * pi / 2) if act < STEPS else 0.4) * 0.2
        lift = max(0, cos(k * pi / 2) * s) * 0.1 if act < STEPS else 0
        c.limb((s * 0.2, 0.55, 0), (s * 0.27, 0.28 + lift, z * 0.6 + 0.08), 0.15, 0.1, "skin")
        c.limb((s * 0.27, 0.28 + lift, z * 0.6 + 0.08), (s * 0.27, 0.08 + lift, z), 0.1, 0.09, "skin")
        c.ball((s * 0.27, 0.06 + lift, z + 0.07), (0.12, 0.07, 0.17), "dark", "hard")
    c.ball((0, 0.86, 0), np.array((0.43, 0.42, 0.4)) * big, "skin")
    c.ball((0, 1.12, -0.06), np.array((0.32, 0.25, 0.3)) * big, "skin")
    for x, y, z, r in ((0.02, 0.8, 0.36, 0.17), (-0.25, 0.98, 0.27, 0.11), (0.27, 0.94, 0.25, 0.12), (-0.36, 0.76, 0.05, 0.12), (0.37, 0.74, -0.04, 0.13),
                       (0.12, 1.1, -0.32, 0.14), (-0.16, 0.86, -0.36, 0.15), (0.16, 1.16, 0.2, 0.08), (-0.1, 0.62, 0.32, 0.08)):
        c.ball(np.array((x, y - 0.86, z)) * big + (0, 0.86, 0), r * (1.0 if act not in (WIND, STRIKE) else 1.25), "gas", "hard")
    both(lambda s: c.limb((s * 0.12, 1.28 * big, 0.1), (s * 0.3 * big, 0.6, 0.36 * big), 0.03, 0.02, "vein"))
    head = (0, 1.3 + (big - 1) * 0.7, 0.12 + (-0.1 if act == PAIN else 0))
    c.ball(head, (0.14, 0.13, 0.15), "skin")
    both(lambda s: c.ball((s * 0.06, head[1] + 0.03, head[2] + 0.12), 0.032, "gas", "hard"))
    c.ball((0, head[1] - 0.06, head[2] + 0.12), (0.07, 0.03 if act < STEPS else 0.06, 0.05), "dark", "paint")
    reach = {WIND: (0.62, 1.42, 0.05), STRIKE: (0.72, 1.5, 0.1), PAIN: (0.62, 0.7, 0.3)}.get(act, (0.52, 0.66, 0.2))
    for s in (-1, 1):
        swing = s * sin(k * pi / 2) * 0.1 if act < STEPS else 0
        elbow = (s * 0.56, (1.0 + reach[1]) / 2 - 0.05, 0.05)
        c.limb((s * 0.34 * big, 1.1, 0), elbow, 0.08, 0.06, "skin")
        c.limb(elbow, (s * reach[0], reach[1], reach[2] - swing), 0.06, 0.05, "skin")
        c.ball((s * reach[0], reach[1], reach[2] - swing), 0.06, "bone", "hard")
    return c


MONSTERS = {
    "burster": (burster, (64, 62), "back"),  # figure, picture size, the way it falls
    "moth": (moth, (72, 52), "over"),
    "warden": (warden, (136, 136), "back"),
    "crawler": (crawler, (52, 42), "over"), "shooter": (shooter, (60, 68), "back"),
    "hunter": (hunter, (64, 74), "back"), "brute": (brute, (88, 92), "back"),
}


def dying(name, n):
    """Where the body is in frame n of 5."""
    over = [12, 34, 62, 84, 88][n]
    if MONSTERS[name][2] == "over":
        r = turn("z", [20, 75, 130, 170, 178][n])
        return r, np.array([0, [0.12, 0.42, 0.62, 0.6, 0.58][n], 0])
    thick = {"warden": 0.85, "brute": 0.4, "shooter": 0.2, "hunter": 0.22, "burster": 0.4}[name]
    return turn("x", -over), np.array([0, thick * sin(np.radians(over)), 0.1 * sin(np.radians(over))])


SCALE = {"warden": 1}  # pixels: 32 to the metre, all others twice as many


def rim(relief, img):
    """The outline of a figure faces outwards."""
    a, solid = np.array(relief), np.array(img)[..., 3] > 0
    pad = np.pad(solid, 1)
    x, y, near = np.zeros(solid.shape), np.zeros(solid.shape), np.zeros(solid.shape, bool)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            s = pad[1 - dy:pad.shape[0] - 1 - dy, 1 - dx:pad.shape[1] - 1 - dx]
            x += s * dx
            y -= s * dy
            near |= s & (dx * dy == 0)
    on = near & ~solid
    n = np.maximum(np.hypot(x, y), 1e-6)
    a[on] = np.stack([x / n * 0.48 + 0.5, y / n * 0.48 + 0.5, np.full_like(x, 0.5)], 2)[on] * 255
    return Image.fromarray(a)


def draw(job):
    name, row, col = job
    f, (w, h), _ = MONSTERS[name]
    k = SCALE.get(name, 2)
    if col < DEATH or col >= OPEN:
        figure, pose = f(col, col if col < STEPS else 0), None
    else:
        figure, pose = f(PAIN, 0), dying(name, col - DEATH)
    img = figure.stand(w * k, h * k, 32.0 * k, row * 45.0, pose, foot=2 * k, lit=name != "warden")
    return job, outline(img), rim(figure.relief, img)


def main(names):
    names = names or list(MONSTERS)
    wide = {n: COLUMNS + 2 if n == "warden" else COLUMNS for n in names}
    jobs = [(n, r, c) for n in names for r in range(8) for c in range(wide[n]) if c < DEATH or c >= OPEN or r == 0]
    size = {n: (MONSTERS[n][1][0] * SCALE.get(n, 2), MONSTERS[n][1][1] * SCALE.get(n, 2)) for n in names}
    sheets = {n: (Image.new("RGBA", (size[n][0] * wide[n], size[n][1] * 8)), Image.new("RGB", (size[n][0] * wide[n], size[n][1] * 8), (128, 128, 0))) for n in names}
    with ProcessPoolExecutor(8) as pool:
        for (n, r, c), img, relief in pool.map(draw, jobs, chunksize=4):
            sheets[n][0].paste(img, (c * size[n][0], r * size[n][1]))
            sheets[n][1].paste(relief, (c * size[n][0], r * size[n][1]))
    for n, (s, relief) in sheets.items():
        s.save(OUT / f"{n}.png")
        relief.save(OUT / f"{n}_n.png")
        print(n, s.size)


if __name__ == "__main__":
    main(sys.argv[1:])
