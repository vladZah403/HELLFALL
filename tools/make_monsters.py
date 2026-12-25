"""Sculpts and draws HELLFALL's monsters: python tools/make_monsters.py [name ... | name:whole | name:hurt | name:cut]

Rows are the monster turned by 45 degrees each, the first one looks at the player.
Those of figures.py have bones and many pictures: 30 columns (6 of rest, 12 steps, 4 of
winding up, 4 of the blow, twice 2 of pain), a ninth row holds two ways to die, 12 pictures each.
The others have 12 columns: 4 steps, wind-up, strike, pain, 5 of dying in the first row
only (the warden has 2 more: it opens its ribs, it throws fire), then 4 half steps.
NAME_hurt.png is the same sheet with wounds. NAME_cut.png: 8 columns, the first row a body without its
upper part falls, the second row that part turns over in the air (7), then lies.
NAME_n.png beside a sheet is for the lamps: red and green where a pixel faces, blue 1 what
glows, 0.5 the outline, where the light draws a rim.
"""
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from math import cos, pi, sin
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from clay import Clay, hexes, turn  # noqa: E402
from figures import CUTS, FIGURES, FLIES, FRAMES, GORE, HOLE, ROOM, WOUNDS, carve, drop, picture, smooth  # noqa: E402
import finery  # noqa: E402
from make_art import outline, rim  # noqa: E402

OUT = Path(os.environ.get("OUT", Path(__file__).resolve().parent.parent / "assets/sprites"))
STEPS, WIND, STRIKE, PAIN, DEATH, OPEN, THROW = 4, 4, 5, 6, 7, 12, 13
COLUMNS = 12

STEEL = "0c0e10 1f252a 39434a 5a676e 85949a b4c0c2"
BONE = "1d1712 4a3d2e 7d6b50 ab9875 d2c19c f0e6c8"
DARK = "070708 121215 202126 33353c 4a4d55"


def both(f):
    for side in (-1, 1):
        f(side)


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
        finery.warden_limb(c, s, hip, knee, hock, False)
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
    finery.warden(c, core, mid, head, wide, gape, ring, bob, fwd)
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
        finery.warden_limb(c, s, shoulder, elbow, wrist, True)
        c.limb(wrist, tip, 0.13, 0.02, "bone", "hard")
        for x in (-0.12, 0.12):
            c.limb(wrist, np.array(wrist) * 0.45 + np.array(tip) * 0.55 + (x * 1.6, 0, 0.05), 0.07, 0.015, "bone", "hard")
    return c


def moth(act, k):
    """A dried husk under four torn wings; circles overhead and dives claws first."""
    c = Clay({"husk": "0d0a08 2b2018 523d2c 7d6046 a88862 d0b48a", "wing": "120a10 30192a 57304a 84506a b3808c dcb4a8", "bone": BONE,
              "eye": ("glow", "2a9a20 7cf04a e8ffc0"), "vein": "0a0608 1c0f18 341a2a 4c2a3c"})
    flap = {WIND: 62, STRIKE: 22, PAIN: -38}.get(act, round(np.interp(k % 4, range(5), (48, 8, -34, 4, 48))))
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
    finery.moth(c, y, head, tail, dive)
    both(lambda s: c.limb(head + (s * 0.05, -0.08, 0.08), head + (s * (0.02 + gape), -0.2, 0.15), 0.028, 0.008, "bone", "hard"))
    for s in (-1, 1):
        a = np.radians(flap)
        for length, width, z, lag in ((0.44, 0.21, 0.0, 0.0), (0.33, 0.17, -0.16, -0.5)):
            b = a + lag * (1 if flap > 0 else -0.6)
            root = np.array((s * 0.1, y + 0.12, z))
            out = np.array((s * cos(b), sin(b), -0.16 if not dive else -0.5))
            c.ball(root + out * length, (length, 0.016, width), "wing", "hard", turn("z", s * np.degrees(b)) @ turn("x", -48))
            finery.moth_wing(c, s, root, out, length, width)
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
    finery.burster(c, big, head)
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
}


def dying(name, n):
    """Where the body is in frame n of 5."""
    over = [12, 34, 62, 84, 88][n]
    if MONSTERS[name][2] == "over":
        r = turn("z", [20, 75, 130, 170, 178][n])
        return r, np.array([0, [0.12, 0.42, 0.62, 0.6, 0.58][n], 0])
    thick = {"warden": 0.85, "burster": 0.4}[name]
    return turn("x", -over), np.array([0, thick * sin(np.radians(over)), 0.1 * sin(np.radians(over))])


# wounds: where and how large; the cut: a point of the plane, to where the part that flies is, the spine
PLAIN = {
    "burster": ([((0.2, 0.95, 0.36), 0.12), ((-0.26, 0.72, 0.3), 0.1), ((0.1, 1.2, -0.25), 0.11)], ((0, 0.92, 0), (0.45, 1.0, 0.0), (0, 0.92, -0.2))),
    "moth": ([((0.08, 0.66, 0.17), 0.055), ((-0.1, 0.56, 0.1), 0.05), ((0.0, 0.42, -0.2), 0.05)], ((0, 0.62, 0), (1.0, 0.25, 0.0), (0, 0.62, 0))),
    "warden": ([((0.3, 2.3, 0.28), 0.16), ((-0.34, 2.16, 0.22), 0.14), ((0.1, 1.6, 0.14), 0.13), ((-0.4, 1.1, 0.2), 0.1), ((0.62, 2.55, 0.2), 0.12)],
               ((0, 1.72, 0), (0.4, 1.0, 0.0), (0, 1.72, -0.06))),
}


def torn(c, name, what):
    """The same as hurt() of figures.py, for those without bones."""
    for title, shades in (("gore", GORE), ("hole", HOLE), ("open bone", BONE)):
        c.names.append(title)
        c.ramps.append(hexes(shades))
        c.glows.append(False)
    spots, (o, way, spine) = PLAIN[name]
    if what == "wound":
        for q, r in spots:
            carve(c, lambda x, q=q, r=r: np.linalg.norm(x - q, axis=1) - r)
    else:
        o, n = np.array(o, float), np.array(way, float) / np.linalg.norm(way)
        flies = what == "upper"
        loose = {k for k, (m, r) in enumerate(c.balls) if (((np.asarray(m) - o) @ n > 0) != flies) and abs((np.asarray(m) - o) @ n) > np.max(r)}
        if not flies and name != "moth":  # no hand hangs in the air
            loose |= {k for k, (m, _r) in enumerate(c.balls) if abs(np.asarray(m)[0]) > {"warden": 0.6, "burster": 0.42}[name]}
        carve(c, (lambda x: (x - o) @ n) if flies else (lambda x: -((x - o) @ n)))
        drop(c, loose)
        side = np.cross(n, (0, 0, 1.0))
        side /= np.linalg.norm(side)
        c.box(o, (0.9, 0.018, 0.9), "gore", "paint", 0.001, rot=np.stack([side, n, np.cross(side, n)], 1))
        c.ball(spine, 0.1 if name == "warden" else 0.05, "open bone", "paint")
    if what == "wound":
        for q, r in spots:
            c.ball(q, r * 1.3, "gore", "paint")
            c.ball(q, r * 1.05, "hole", "paint")
    return c


def halves(job):
    """Picture `col` of one cut in two: what stands falls (row 0), the rest turns over in the air and lies (row 1)."""
    name, row, col = job
    f, _size, way = MONSTERS[name]
    k = SCALE.get(name, 2)
    w, h, foot = room(name)
    t = col / FLIES
    if row == 0:
        c = torn(f(PAIN, 0), name, "lower")
        over = 88 * smooth(t * 1.1)
        if way == "over":
            pose = turn("z", over), np.array([0, 0.5 * (1 - smooth(t * 1.4)) + 0.06, 0])
        else:
            pose = turn("x", -over), np.array([0, {"warden": 0.4, "burster": 0.36}[name] * sin(np.radians(over)), 0])
    else:
        c = torn(f(PAIN, 0), name, "upper")
        r = turn("z", 118 if col == FLIES else -360 / FLIES * col)
        mid = np.array(PLAIN[name][1][0], float) + (0, {"warden": 0.75, "burster": 0.25, "moth": 0.05}[name], 0)
        pose = r, np.array((0, h / 64, 0)) - r @ mid
    img = c.stand(w * k, h * k, 32.0 * k, 0, pose, foot=foot * k, lit=name != "warden")
    return (row, col), outline(img), rim(c.relief, img)


def room(name):
    return (300, 220, 40) if name == "warden" else ROOM


SCALE = {"warden": 1}  # pixels: 32 to the metre, all others twice as many


def draw(job):
    name, row, col, what = job
    f, (w, h), _ = MONSTERS[name]
    k = SCALE.get(name, 2)
    more = COLUMNS + 2 if name == "warden" else COLUMNS
    if col >= more:  # the steps between the steps
        figure, pose = f(0, col - more + 0.5), None
    elif col < DEATH or col >= OPEN:
        figure, pose = f(col, col if col < STEPS else 0), None
    else:
        figure, pose = f(PAIN, 0), dying(name, col - DEATH)
    if what == "hurt":
        torn(figure, name, "wound")
    img = figure.stand(w * k, h * k, 32.0 * k, row * 45.0, pose, foot=2 * k, lit=name != "warden")
    return job, outline(img), rim(figure.relief, img)


DEATHS = ["death", "death2"]
ALIVE = [(m, i) for m in FRAMES if m not in DEATHS for i in range(FRAMES[m])]


def draw_figure(job):
    name, row, col, what = job
    move, i = ALIVE[col] if row < 8 else (DEATHS[col // FRAMES["death"]], col % FRAMES["death"])
    return (row, col), *picture(name, move, i, row * 45 if row < 8 else 0, what=what)


def draw_cut(job):
    name, row, col = job
    return (row, col), *picture(name, "death", col if row else col * (FRAMES["death"] - 1) / FLIES, what=("lower", "upper")[row])


def in_two(name, pool):
    """The sheet of a body cut in two. It falls as fit() lets one fall; the part that flies is in the middle of its picture."""
    done = {at: (img, relief) for at, img, relief in pool.map(draw_cut if name in FIGURES else halves, [(name, r, c) for r in range(2) for c in range(FLIES + 1)])}
    size = room(name)
    fine = done[0, 0][0].width // size[0]
    w, low = size[0] * fine, (size[1] - size[2]) * fine + fine
    box = {at: img.getbbox() for at, (img, _relief) in done.items()}
    end = box[0, FLIES]
    moved = {c: round((w - end[0] - end[2]) / 2 * smooth(c / FLIES)) for c in range(FLIES + 1)}
    half = max(max(w // 2 - box[0, c][0] - m, box[0, c][2] + m - w // 2) for c, m in moved.items())
    wide = max(half * 2, *(box[1, c][2] - box[1, c][0] for c in range(FLIES + 1)))
    high = max(max(min(low, b[3]) - b[1] for (r, _c), b in box.items() if r == 0), *(box[1, c][3] - box[1, c][1] for c in range(FLIES + 1)))
    wide, high = -(-wide // 8) * 8, -(-high // 8) * 8
    whole = sheet((wide, high), FLIES + 1, 2)
    for (r, c), pair in done.items():
        x0, y0, x1, y1 = box[r, c]
        if r == 0:
            x, y = w // 2 - wide // 2 - moved[c], max(low, y1) - high
        else:
            x, y = (x0 + x1 - wide) // 2, y1 - high if c == FLIES else (y0 + y1 - high) // 2
        for to, part in zip(whole, pair):
            to.paste(part.crop((x, y, x + wide, y + high)), (c * wide, r * high))
    return whole


def fit(pictures):
    """Cuts the room round the pictures of a figure away, as much as all of them allow. A body
    that falls slides into the middle and is lifted until its lowest pixel is on the floor."""
    fine = pictures[0, 0][0].width // ROOM[0]
    w, base = ROOM[0] * fine, (ROOM[1] - ROOM[2]) * fine
    box = {at: img.getbbox() for at, (img, _relief) in pictures.items()}
    low = max(b[3] for (row, _col), b in box.items() if row < 8)
    n = FRAMES["death"]
    shift = {at: (0, 0) for at in pictures}
    for col in range(n * len(DEATHS)):
        end = box[8, col // n * n + n - 1]
        shift[8, col] = (round((w - end[0] - end[2]) / 2 * smooth(col % n / (n - 1))), min(0, low - box[8, col][3]))
    half = max(max(w // 2 - b[0] - shift[at][0], b[2] + shift[at][0] - w // 2) for at, b in box.items())
    top = min(b[1] + shift[at][1] for at, b in box.items())
    half, high = -(-half // 4) * 4, -(-(low - top) // 8) * 8  # whole blocks, so that small copies do not mix neighbours
    print("  feet", low - base, "above the edge, half", half, "high", high)
    return (half * 2, high), {at: (w // 2 - half - x, low - high - y) for at, (x, y) in shift.items()}


def sheet(size, columns, rows):
    return Image.new("RGBA", (size[0] * columns, size[1] * rows)), Image.new("RGB", (size[0] * columns, size[1] * rows), (128, 128, 0))


def main(names):
    names = names or list(MONSTERS) + list(FIGURES)
    plain = [n for n in names if n in MONSTERS]
    full = [(n.split(":")[0], what) for n in names if n.split(":")[0] in FIGURES for what in ([n.split(":")[1]] if ":" in n else ["whole", "hurt", "cut"])]
    full = [(n, what) for n, what in full if what == "whole" or n in {"hurt": WOUNDS, "cut": CUTS}[what]]
    wide = {n: (COLUMNS + 2 if n == "warden" else COLUMNS) + STEPS for n in plain}
    size = {n: (MONSTERS[n][1][0] * SCALE.get(n, 2), MONSTERS[n][1][1] * SCALE.get(n, 2)) for n in plain}
    kinds = [(n, what) for n in plain for what in ("whole", "hurt")]
    sheets = {n if what == "whole" else n + "_hurt": sheet(size[n], wide[n], 8) for n, what in kinds}
    with ProcessPoolExecutor(8) as pool:
        for (n, r, c, what), img, relief in pool.map(draw, [(n, r, c, what) for n, what in kinds for r in range(8) for c in range(wide[n]) if c < DEATH or c >= OPEN or r == 0], chunksize=4):
            to = n if what == "whole" else n + "_hurt"
            sheets[to][0].paste(img, (c * size[n][0], r * size[n][1]))
            sheets[to][1].paste(relief, (c * size[n][0], r * size[n][1]))
        for n in plain:
            sheets[n + "_cut"] = in_two(n, pool)
        for n, what in full:
            if what == "cut":
                sheets[n + "_cut"] = in_two(n, pool)
                continue
            look, to = ("whole", n) if what == "whole" else ("wound", n + "_hurt")
            jobs = [(n, r, c, look) for r in range(8) for c in range(len(ALIVE))] + [(n, 8, c, look) for c in range(FRAMES["death"] * len(DEATHS))]
            pictures = {at: (img, relief) for at, img, relief in pool.map(draw_figure, jobs, chunksize=2)}
            (w, h), corner = fit(pictures)
            sheets[to] = sheet((w, h), len(ALIVE), 9)
            for (r, c), pair in pictures.items():
                x, y = corner[r, c]
                for whole, part in zip(sheets[to], pair):
                    whole.paste(part.crop((x, y, x + w, y + h)), (c * w, r * h))
    for n, (img, relief) in sheets.items():
        img.save(OUT / f"{n}.png")
        relief.save(OUT / f"{n}_n.png")
        print(n, img.size)


if __name__ == "__main__":
    main(sys.argv[1:])
