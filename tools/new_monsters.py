"""The new figures of four monsters, for a look before they are animated and take the place of the older ones:
python tools/new_monsters.py look FILE.png [name ...] [--row=0] [--act=1] [--fine=2]
python tools/new_monsters.py sheet DIR [name ...]   one picture of each, from 8 sides, in sheets like those of the game
The figures have the poses of make_monsters.py.
"""
import sys
from concurrent.futures import ProcessPoolExecutor
from math import cos, pi, radians, sin
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from clay import Clay, turn  # noqa: E402
from make_art import outline, rim  # noqa: E402
from make_monsters import COLUMNS, PAIN, STEPS, STRIKE, WIND, both  # noqa: E402

V = np.array
BONE = "1d1712 4a3d2e 7d6b50 ab9875 d2c19c ece0c0 fbf6e2"


def chain(c, points, radii, mat, kind="soft"):
    """Limbs from point to point; `radii`: one for every point, or the first and the last."""
    n = len(points)
    if len(radii) == 2:
        radii = [radii[0] + (radii[1] - radii[0]) * i / (n - 1) for i in range(n)]
    for i in range(n - 1):
        c.limb(points[i], points[i + 1], radii[i], radii[i + 1], mat, kind)


def bow(a, b, by, n=5):
    """`n` points from a to b on an arc that bends by the vector `by`."""
    a, b, by = V(a, float), V(b, float), V(by, float)
    return [a + (b - a) * t + by * 4 * t * (1 - t) for t in np.linspace(0, 1, n)]


def on_ball(middle, radii, yaw, height, lift=0.0):
    """A point on an ellipsoid: `yaw` 0 in front, 90 on its right hand side as seen; `height` -1..1."""
    r = (1 - min(1, height * height)) ** 0.5
    n = V((sin(radians(yaw)) * r, height, cos(radians(yaw)) * r))
    return V(middle) + n * V(radii) + n * lift


def walk(act, k):
    """How far a foot is ahead (-1..1) and how high the body bobs."""
    return (sin(k * pi / 2), abs(cos(k * pi / 2))) if act < STEPS else (0.45, 0.5)


def strands(c, a, b, r0, r1, mat, n=3, belly=1.35, start=0.0, kind="hard"):
    """A limb of `n` muscles round a bone, thickest in the upper half."""
    a, b = V(a, float), V(b, float)
    u = (b - a) / np.linalg.norm(b - a)
    p = np.cross(u, (0.2, 0.1, 1.0))
    p /= np.linalg.norm(p)
    q = np.cross(u, p)
    ts = (0.0, 0.2, 0.42, 0.7, 1.0)
    size = [(r0 + (r1 - r0) * t) * (1 + (belly - 1) * sin(pi * t ** 0.75)) for t in ts]
    for i in range(n):
        w = radians(start + 360 * i / n)
        out = p * cos(w) + q * sin(w)
        chain(c, [a + (b - a) * t + out * s * 0.5 for t, s in zip(ts, size)], [s * 0.58 for s in size], mat, kind)


# ---------- the horned one ----------

def hunter(act, k):
    """A long skull with swept horns on a body of sinews; three claws on each hand."""
    c = Clay({"skin": "08070c 15121b 262029 3a313e 524656 6f6072 938294", "sinew": "160507 330b0d 561614 7c261e a0402e c26448",
              "bone": BONE, "horn": "0e0a08 231a14 3f3024 60492f 86694a ae9068 d0b88e", "claw": "14100e 352c24 63563f 978664 c8b88e efe6c6",
              "eye": ("glow", "7a1402 c83a06 f47212 ffb040"), "dark": "050405 0c0a0c 161216 221c22"})
    c.feel = {"skin": ("hide", 0.2), "sinew": ("sinew", 0.2), "bone": ("bone", 0.13), "horn": ("horn", 0.14)}
    s0, up = walk(act, k)
    bob = up * 0.045 if act < STEPS else {WIND: -0.04, STRIKE: -0.14}.get(act, 0.0)
    fwd = {STRIKE: 0.2, PAIN: -0.16}.get(act, 0.02)
    # legs that bend backwards, on three toes
    for s in (-1, 1):
        z = s * s0 * 0.32
        lift = max(0, cos(k * pi / 2) * s) * 0.15 if act < STEPS else 0
        hip, knee = V((s * 0.115, 0.95 + bob, -0.11)), V((s * 0.225, 0.64 + lift + bob * 0.5, 0.17 + z * 0.6))
        hock, foot = V((s * 0.205, 0.33 + lift, -0.17 + z)), V((s * 0.22, 0.055 + lift, 0.03 + z))
        strands(c, hip, knee, 0.082, 0.045, "skin", 4, 1.4, 45)
        chain(c, bow(hip + (s * 0.05, -0.02, -0.04), knee + (s * 0.02, 0.05, -0.05), (s * 0.03, -0.02, -0.05)), (0.036, 0.018), "sinew", "hard")
        chain(c, bow(hip + (-s * 0.02, -0.06, 0.05), knee + (-s * 0.03, 0.05, -0.01), (-s * 0.02, 0.0, 0.02)), (0.026, 0.015), "sinew", "hard")
        c.ball(knee + (0, 0.012, 0.024), (0.04, 0.052, 0.034), "bone", "hard")
        strands(c, knee, hock, 0.044, 0.022, "skin", 3, 1.35, 20)
        chain(c, bow(knee + (0, -0.035, -0.045), hock + (0, 0.06, -0.014), (0, -0.01, -0.035)), (0.034, 0.012), "sinew", "hard")
        c.limb(hock, hock + (0, 0.06, -0.11), 0.021, 0.004, "claw", "hard")
        strands(c, hock, foot, 0.034, 0.036, "skin", 3, 1.05)
        chain(c, bow(hock + (0, 0.0, 0.03), foot + (0, 0.05, 0.04), (0, 0, 0.012), 4), (0.012, 0.014), "sinew", "hard")
        for x, far in ((-0.075, 0.15), (0.0, 0.185), (0.075, 0.15)):
            toe = foot + (x * 0.8, 0.0, far * 0.55)
            c.limb(foot, toe, 0.03, 0.022, "skin")
            chain(c, [toe, toe + (x * 0.35, 0.016, 0.05), toe + (x * 0.5, -0.03, 0.12)], (0.021, 0.018, 0.004), "claw", "hard")
    # the pelvis, the waist where only sinews are left, the chest
    hips, chest = V((0, 0.95 + bob, -0.1)), V((0, 1.29 + bob, 0.055 + fwd))
    c.ball(hips, (0.115, 0.07, 0.085), "skin")
    both(lambda s: chain(c, [hips + (s * 0.02, -0.055, 0.07), hips + (s * 0.075, -0.01, 0.08), hips + (s * 0.12, 0.06, 0.04), hips + (s * 0.115, 0.085, -0.02)], (0.014, 0.02, 0.024, 0.016), "bone", "hard"))
    chain(c, bow(hips + (0, 0.02, -0.03), chest + (0, -0.05, -0.1), (0, 0, -0.03), 4), (0.045, 0.05), "skin")
    for x in (-0.062, -0.021, 0.021, 0.062):  # the belly
        chain(c, bow(hips + (x * 0.8, 0.01, 0.055 - abs(x) * 0.3), chest + (x * 1.25, -0.1, 0.1 - abs(x) * 0.3), (0, 0, -0.045), 4), (0.02, 0.024), "sinew", "hard")
    c.ball(chest, (0.135, 0.17, 0.115), "sinew")
    c.ball(chest + (0, 0.01, -0.03), (0.15, 0.165, 0.105), "skin")
    for i in range(6):  # the ribs come round from the back and hang lower in front
        y, w = 0.115 - i * 0.043, (0.158, 0.178, 0.184, 0.178, 0.162, 0.138)[i]
        for s in (-1, 1):
            way = [on_ball(chest + (0, y, 0), (w, 0.1, 0.143 - abs(i - 2) * 0.006), s * a, 0) - (0, d, 0) for a, d in ((168, -0.03), (125, -0.01), (85, 0.012), (48, 0.03), (22 + i * 4, 0.036))]
            chain(c, way, (0.016, 0.012), "bone", "hard")
    chain(c, bow(chest + (0, 0.13, 0.13), chest + (0, -0.09, 0.143), (0, 0, 0.012), 4), (0.018, 0.012), "bone", "hard")
    for i in range(7):  # a comb along the spine
        t = i / 6
        at = hips * (1 - t) + (chest + (0, 0.16, -0.05)) * t + (0, 0.02, -0.075 - 0.05 * sin(pi * t))
        c.limb(at, at + (0, 0.045 + 0.05 * sin(pi * t), -0.07 - 0.04 * sin(pi * t)), 0.024, 0.005, "horn", "hard")
    # the shoulders, the neck
    girdle = chest + (0, 0.13, -0.005)
    for s in (-1, 1):
        chain(c, [girdle + (s * 0.015, 0.015, 0.1), girdle + (s * 0.12, 0.05, 0.065), girdle + (s * 0.21, 0.035, 0.01)], (0.015, 0.013, 0.018), "bone", "hard")
        chain(c, [girdle + (s * 0.03, 0.1, -0.03), girdle + (s * 0.12, 0.075, -0.03), girdle + (s * 0.21, 0.03, -0.02)], (0.045, 0.042, 0.04), "skin")
        chain(c, [girdle + (s * 0.05, -0.02, 0.09), girdle + (s * 0.13, 0.0, 0.07), girdle + (s * 0.2, 0.0, 0.02)], (0.03, 0.036, 0.03), "sinew", "hard")
    head = V((0, 1.52 + bob, 0.29 + fwd))
    chain(c, bow(girdle + (0, 0.0, -0.02), head + (0, 0.0, -0.04), (0, 0.02, -0.02), 4), (0.055, 0.045), "skin")
    for x in (-0.055, -0.02, 0.02, 0.055):
        c.limb(girdle + (x, 0.03, 0.06 - abs(x) * 0.4), head + (x * 0.8, -0.05, -0.02), 0.016, 0.018, "sinew", "hard")
    # the skull: long as a horse's, it hangs down; fires deep in it
    tilt = turn("x", {WIND: 14, STRIKE: 10, PAIN: -8}.get(act, 26))
    at = lambda *q: head + tilt @ V(q, float) * 1.14  # noqa: E731
    c.ball(at(0, 0.03, 0), (0.105, 0.097, 0.114), "bone", "hard")
    chain(c, [at(0, 0.02, 0.05), at(0, -0.015, 0.18), at(0, -0.045, 0.33)], (0.074, 0.052, 0.038), "bone", "hard")
    c.limb(at(0, 0.064, 0.09), at(0, -0.012, 0.34), 0.017, 0.011, "bone", "hard")
    for s in (-1, 1):
        chain(c, [at(s * 0.095, 0.045, 0.03), at(s * 0.08, 0.068, 0.085), at(s * 0.03, 0.055, 0.115)], (0.02, 0.018, 0.013), "bone", "hard")  # the brow
        chain(c, [at(s * 0.09, -0.022, 0.02), at(s * 0.08, -0.03, 0.09), at(s * 0.045, -0.035, 0.17)], (0.022, 0.017, 0.011), "bone", "hard")
        c.ball(at(s * 0.058, 0.018, 0.1), (0.044, 0.035, 0.05), "dark", "paint")
        c.ball(at(s * 0.057, 0.018, 0.104), (0.03, 0.021, 0.04), "eye", "paint")
        c.ball(at(s * 0.018, -0.024, 0.358), (0.011, 0.022, 0.024), "dark", "paint")
        for i in range(6):  # teeth
            q = V((s * (0.044 - i * 0.005), -0.055 - i * 0.005, 0.125 + i * 0.04))
            c.limb(at(*q), at(*(q + (0, -0.036 - 0.014 * (i == 4), 0.006))), 0.0095, 0.002, "claw", "hard")
        # the horns: back, out and up, their tips to the front
        horn = [at(s * 0.055, 0.08, -0.02), at(s * 0.135, 0.145, -0.085), at(s * 0.235, 0.22, -0.13), at(s * 0.3, 0.335, -0.115), at(s * 0.285, 0.45, -0.02), at(s * 0.225, 0.515, 0.07)]
        chain(c, horn, (0.049, 0.045, 0.038, 0.028, 0.016, 0.003), "horn", "hard")
        chain(c, [at(s * 0.075, 0.055, -0.05), at(s * 0.155, 0.04, -0.12), at(s * 0.2, 0.075, -0.18)], (0.024, 0.016, 0.003), "horn", "hard")
    gape = 0.085 if act in (WIND, STRIKE, PAIN) else 0.035
    both(lambda s: chain(c, [at(s * 0.062, -0.05, 0.01), at(s * 0.045, -0.08 - gape * 0.5, 0.12), at(s * 0.012, -0.085 - gape, 0.28)], (0.022, 0.017, 0.014), "bone", "hard"))
    c.ball(at(0, -0.065 - gape * 0.4, 0.13), (0.034, 0.02, 0.1), "sinew", "hard")
    # long arms, a spike at the elbow, claws like sickles
    for s in (-1, 1):
        shoulder = girdle + (s * 0.225, 0.015, 0.0)
        if act == WIND:
            elbow, wrist, reach = V((s * 0.45, 1.5, 0.02)), V((s * 0.4, 1.76, 0.2)), V((-s * 0.25, 0.7, 0.66))
        elif act == STRIKE:
            elbow, wrist, reach = V((s * 0.36, 1.12, 0.36)), V((s * 0.18, 0.99, 0.62)), V((-s * 0.3, -0.75, 0.6))
        elif act == PAIN:
            elbow, wrist, reach = V((s * 0.48, 1.3, -0.06)), V((s * 0.62, 1.12, 0.12)), V((s * 0.5, -0.5, 0.6))
        else:
            z = s * s0
            elbow, wrist, reach = V((s * 0.44, 1.12 + bob, -0.06 - z * 0.1)), V((s * 0.43, 0.87 + bob, 0.17 - z * 0.14)), V((s * 0.02, -0.8, 0.6))
        c.ball(shoulder + (0, 0.01, 0), (0.07, 0.066, 0.068), "skin")
        strands(c, shoulder, elbow, 0.05, 0.03, "skin", 3, 1.35, 30)
        chain(c, bow(shoulder + (0, -0.03, 0.045), elbow + (0, 0.02, 0.025), (0, 0, 0.03)), (0.026, 0.014), "sinew", "hard")
        c.limb(elbow, elbow + (V(elbow) - wrist) * 0.5 + (0, 0.02, -0.05), 0.028, 0.004, "claw", "hard")
        strands(c, elbow, wrist, 0.036, 0.023, "skin", 3, 1.4, 60)
        chain(c, bow(elbow + (s * 0.014, -0.03, 0.03), wrist, (s * 0.024, 0, 0.022)), (0.025, 0.01), "sinew", "hard")
        reach = reach / np.linalg.norm(reach)
        side = np.cross(reach, (0, 0.4, 1.0))
        side /= np.linalg.norm(side)
        palm = wrist + reach * 0.06
        c.limb(wrist, palm, 0.03, 0.038, "skin")
        front = np.cross(side, reach)
        for j, x in enumerate((-0.044, 0.0, 0.044)):
            a = palm + side * x + reach * 0.03
            b = a + reach * 0.085 + side * x * 1.0 + front * 0.03
            c.limb(a, b, 0.022, 0.018, "skin")
            tip = b + reach * (0.25 + 0.04 * (j == 1)) + side * x * 1.1 - front * 0.07
            chain(c, bow(b, tip, front * 0.05, 5), (0.021, 0.02, 0.016, 0.01, 0.002), "claw", "hard")
        thumb = palm - side * 0.055 * s + front * 0.02
        chain(c, [palm, thumb, thumb + reach * 0.13 + front * 0.03], (0.022, 0.018, 0.003), "claw", "hard")
    return c


# ---------- the tank ----------

def brute(act, k):
    """Hunched under its own shoulders, black armour grown to its shape; a furnace burns in its chest."""
    c = Clay({"plate": "060709 101216 1b1e24 2a2e36 3e444e 5a626d 848d96", "trim": "140c07 2c1c0e 4c3218 704d26 986f3a bf9858",
              "hide": "0a0606 170d0c 281715 3b2420 52352d 6d4b3f", "dark": "040405 0a0a0c 131316 1f1f24 303037",
              "fire": ("glow", "4a0c02 8a2004 c8440a f07616 ffb044")})
    c.feel = {"plate": ("metal", 0.08), "trim": ("metal", 0.1), "hide": ("hide", 0.2)}
    s0, up = walk(act, k)
    if act >= STEPS:
        s0 = 0.3
    roll = s0 * 0.045 if act < STEPS else 0.0
    bob = up * 0.03 if act < STEPS else {WIND: 0.03, STRIKE: -0.1}.get(act, 0.0)
    fwd = {STRIKE: 0.16, PAIN: -0.12}.get(act, 0.0)
    for s in (-1, 1):
        z = s * s0 * 0.24
        lift = max(0, cos(k * pi / 2) * s) * 0.09 if act < STEPS else 0
        hip, knee, ankle = V((s * 0.22, 0.88 + bob, -0.05)), V((s * 0.34, 0.5 + lift, z * 0.6 + 0.13)), V((s * 0.34, 0.17 + lift, z - 0.02))
        strands(c, hip, knee, 0.2, 0.13, "hide", 4, 1.1, 45)
        strands(c, knee, ankle, 0.13, 0.1, "hide", 3, 1.15)
        mid = (hip + knee) / 2
        c.plate(mid + (s * 0.02, 0.0, 0.0), (0.205, 0.24, 0.215), "plate", (s * 0.35, 0.0, -1), 62, thick=0.016, cuts=[((0, 1, 0), 0.1), ((0, -1, 0), 0.12)])
        for i, (dy, wide) in enumerate(((0.06, 0.215), (-0.05, 0.2))):  # two plates on the thigh
            c.plate(mid + (s * 0.02, dy, 0.02), (wide, 0.2, wide), "plate", (s * 0.75, 0.0, 0.8), 66, cuts=[((0, -1, 0), 0.09)], thick=0.016)
        c.plate(knee + (0, 0.01, 0.0), (0.15, 0.14, 0.16), "plate", (s * 0.15, 0.1, 1), 62, thick=0.018)
        c.limb(knee + (0, 0.02, 0.14), knee + (s * 0.01, 0.1, 0.25), 0.04, 0.008, "trim", "hard")
        shin = (knee + ankle) / 2 + (0, -0.03, 0)
        c.plate(shin, (0.155, 0.21, 0.165), "plate", (s * 0.25, 0.0, 1), 98, thick=0.018, cuts=[((0, 1, 0), 0.14), ((0, -1, 0), 0.14)])
        c.plate(shin, (0.17, 0.225, 0.18), "trim", (s * 0.25, 0.0, 1), 98, thick=0.014, cuts=[((0, 1, 0), -0.105), ((0, -1, 0), 0.145)])
        foot = ankle + (0, -0.09, 0.07)
        c.ball(foot + (0, 0.02, 0), (0.155, 0.1, 0.22), "plate", "hard")
        for x in (-0.095, 0.0, 0.095):
            c.limb(foot + (x, -0.02, 0.14), foot + (x * 1.25, -0.045, 0.27), 0.055, 0.03, "plate", "hard")
            c.limb(foot + (x * 1.25, -0.04, 0.25), foot + (x * 1.35, -0.07, 0.34), 0.03, 0.008, "trim", "hard")
    hips, belly, chest = V((roll * 0.4, 0.94 + bob, -0.04)), V((roll * 0.7, 1.15 + bob, 0.07 + fwd * 0.5)), V((roll, 1.44 + bob, 0.19 + fwd))
    c.ball(hips, (0.32, 0.2, 0.25), "hide")
    c.ball(belly, (0.36, 0.27, 0.3), "hide")
    c.ball(chest, (0.5, 0.33, 0.33), "hide")
    c.ball(chest + (0, 0.2, -0.26), (0.44, 0.27, 0.28), "hide")
    for a in (-52, 0, 52):  # plates that hang from the belt
        way = V((sin(radians(a)), 0, cos(radians(a))))
        c.plate(hips + (0, -0.06, 0.02), (0.36, 0.42, 0.31), "plate", way + (0, -0.28, 0), 31 if a else 27, thick=0.016, cuts=[((0, 1, 0), 0.05)])
        c.plate(hips + (0, -0.06, 0.02), (0.365, 0.425, 0.315), "trim", way + (0, -0.28, 0), 31 if a else 27, hole=25 if a else 21, thick=0.014, cuts=[((0, 1, 0), 0.05)])
    for i in range(3):  # bands round the belly, one over the other
        y, w = -0.13 + i * 0.095, 0.375 + i * 0.012
        c.plate(belly + (0, y, 0.0), (w, 0.2, w - 0.05), "plate", (0, 0, 1), 82, thick=0.016, cuts=[((0, 1, 0), 0.052), ((0, -1, 0), 0.052)])
        both(lambda s: c.ball(on_ball(belly + (0, y, 0), (w, 0.2, w - 0.05), s * 60, 0.0, 0.012), 0.017, "trim", "hard"))
    # the furnace: a ring of iron, curved bars, fire behind them
    for a in (130, 180, 230):  # and behind
        way = V((sin(radians(a)), 0, cos(radians(a))))
        c.plate(hips + (0, -0.04, 0.0), (0.37, 0.42, 0.33), "plate", way + (0, -0.24, 0), 30, thick=0.016, cuts=[((0, 1, 0), 0.07)])
        c.plate(hips + (0, -0.04, 0.0), (0.375, 0.425, 0.335), "trim", way + (0, -0.24, 0), 30, hole=25, thick=0.014, cuts=[((0, 1, 0), 0.07)])
    f = chest + (0, -0.1, 0.335)
    c.ball(f + (0, 0, -0.04), (0.19, 0.175, 0.115), "fire", "hard")
    ring = [f + (sin(a) * 0.205, cos(a) * 0.19, 0.035 - abs(sin(a)) * 0.05) for a in np.linspace(0, 2 * pi, 17)]
    chain(c, ring, (0.036, 0.036), "plate", "hard")
    for a in range(0, 360, 45):
        c.ball(f + (sin(radians(a + 22)) * 0.205, cos(radians(a + 22)) * 0.19, 0.07 - abs(sin(radians(a + 22))) * 0.05), 0.0155, "trim", "hard")
    for x in (-0.105, -0.035, 0.035, 0.105):
        h = 0.185 * (1 - (x / 0.2) ** 2) ** 0.5
        chain(c, bow(f + (x, h, 0.02), f + (x * 0.7, -h, 0.02), (0, 0, 0.085), 5), (0.0165, 0.0165), "dark", "hard")
    # the breast plates close round it, the back plate over the hump
    for s in (-1, 1):
        c.plate(chest, (0.53, 0.36, 0.365), "plate", (s * 0.8, 0.34, 0.75), 56, thick=0.02, cuts=[((-s, -0.55, 0), -0.1)])
        c.plate(chest, (0.54, 0.37, 0.375), "trim", (s * 0.8, 0.34, 0.75), 56, hole=51, thick=0.017, cuts=[((-s, -0.55, 0), -0.1)])
        c.plate(chest + (0, 0.03, 0.0), (0.545, 0.375, 0.385), "plate", (s * 0.62, 0.78, 0.62), 40, thick=0.018, cuts=[((-s, 0, 0), -0.13)])  # a second one from the collar
        c.plate(chest + (0, 0.03, 0.0), (0.552, 0.382, 0.392), "trim", (s * 0.62, 0.78, 0.62), 40, hole=35.5, thick=0.014, cuts=[((-s, 0, 0), -0.13)])
        for i in range(3):  # slits that let the heat out
            q = [on_ball(chest, (0.545, 0.375, 0.38), s * (47 + i * 10), y) for y in (-0.08, -0.5)]
            c.limb(q[0], q[1], 0.018, 0.018, "dark", "paint")
            c.limb(q[0] * 0.8 + q[1] * 0.2, q[0] * 0.2 + q[1] * 0.8, 0.0085, 0.0085, "fire", "paint")
        for a, y in ((30, 0.08), (36, -0.62), (84, -0.3), (62, 0.1)):
            c.ball(on_ball(chest, (0.535, 0.365, 0.37), s * a, y, 0.012), 0.0175, "trim", "hard")
    for i in range(4):
        c.plate(chest + (0, 0.2 - i * 0.13, -0.24 + i * 0.015), (0.48 - i * 0.02, 0.29, 0.32), "plate", (0, 0.5 - i * 0.12, -1), 78, thick=0.018, cuts=[((0, -1, 0.2), 0.02)])
        c.limb(chest + (0, 0.33 - i * 0.13, -0.5 + i * 0.012), chest + (0, 0.38 - i * 0.13, -0.6 + i * 0.012), 0.04, 0.007, "trim", "hard")
    # chimneys
    for s in (-1, 1):
        a, b = chest + (s * 0.19, 0.3, -0.36), chest + (s * 0.27, 0.7, -0.52)
        c.tube(a, b, 0.07, "dark", inner=0.045)
        c.ball(b - (b - a) * 0.1, 0.05, "fire", "hard")
        for t in (0.3, 0.62, 0.97):
            q = a + (b - a) * t
            c.tube(q - (b - a) * 0.04, q + (b - a) * 0.03, 0.083, "trim" if t > 0.9 else "plate", inner=0.05)
    # the head sits low between the shoulders
    head = chest + (roll * 0.4, 0.21, 0.39)
    c.ball(chest + (0, 0.17, 0.22), (0.16, 0.13, 0.18), "hide")
    c.ball(head, (0.115, 0.125, 0.13), "dark", "hard")
    c.plate(head + (0, 0.01, 0), (0.13, 0.145, 0.15), "plate", (0, 1, -0.1), 80, thick=0.016)
    c.plate(head + (0, 0.012, 0), (0.137, 0.154, 0.161), "trim", (0, 1, -0.1), 80, hole=71, thick=0.012)
    c.limb(head + (0, 0.145, -0.1), head + (0, 0.085, 0.15), 0.026, 0.02, "plate", "hard")
    c.box(head + (0, -0.09, 0.075), (0.088, 0.05, 0.09), "plate", edge=0.022)  # the jaw, fire behind its grating
    c.box(head + (0, -0.078, 0.165), (0.066, 0.026, 0.02), "fire", "paint", edge=0.004)
    for x in (-0.05, -0.0167, 0.0167, 0.05):
        c.limb(head + (x, -0.045, 0.168), head + (x, -0.112, 0.166), 0.0085, 0.0085, "dark", "hard")
    for s in (-1, 1):
        c.ball(head + (s * 0.053, 0.002, 0.125), (0.04, 0.02, 0.028), "fire", "hard", turn("z", s * 20))
        chain(c, [head + (s * 0.13, 0.03, 0.02), head + (s * 0.122, -0.05, 0.075), head + (s * 0.095, -0.1, 0.14)], (0.03, 0.028, 0.022), "plate", "hard")
        chain(c, [head + (s * 0.095, -0.115, 0.13), head + (s * 0.118, -0.09, 0.2), head + (s * 0.108, -0.02, 0.235)], (0.02, 0.016, 0.004), "trim", "hard")  # tusks
    # the shoulders: three plates one over the other; arms like pillars, iron fists
    for s in (-1, 1):
        shoulder = chest + (s * 0.56, 0.24, -0.06)
        if act == WIND:
            elbow, fist = V((s * 0.88, 2.0, 0.06)), V((s * 0.56, 2.36, 0.24))
        elif act == STRIKE:
            elbow, fist = V((s * 0.76, 1.3, 0.5)), V((s * 0.3, 0.84, 0.8))
        elif act == PAIN:
            elbow, fist = V((s * 1.0, 1.45, -0.05)), V((s * 1.05, 1.06, 0.2))
        else:
            elbow, fist = V((s * 0.88, 1.2 + bob, 0.08 - s * s0 * 0.1)), V((s * 0.8, 0.72 + bob, 0.36 - s * s0 * 0.16))
        c.ball(shoulder, 0.24, "hide")
        strands(c, shoulder, elbow, 0.19, 0.13, "hide", 4, 1.15, 45)
        for i, (d, y, r) in enumerate(((0.1, -0.13, 0.27), (0.05, -0.03, 0.3), (-0.02, 0.05, 0.33))):
            m, way = shoulder + (s * d, y, 0), (s * (0.95 - i * 0.12), 0.35 + i * 0.35, 0.12)
            c.plate(m, (r, r * 0.86, r * 1.06), "plate", way, 72, thick=0.022)
            c.plate(m, (r + 0.008, r * 0.86 + 0.008, r * 1.06 + 0.008), "trim", way, 72, hole=66, thick=0.02)
        for a in (-50, 0, 50):  # spikes on the uppermost
            n = V((s * 0.5, 0.86, sin(radians(a)) * 0.9))
            n = n / np.linalg.norm(n)
            q = shoulder + (-s * 0.02, 0.05, 0) + n * (0.33, 0.285, 0.35)
            c.limb(q, q + n * 0.12, 0.034, 0.006, "trim", "hard")
        strands(c, elbow, fist, 0.13, 0.11, "hide", 3, 1.2)
        u = (fist - elbow) / np.linalg.norm(fist - elbow)
        m = elbow + (fist - elbow) * 0.48
        out = V((s, 0.1, 0.35)) - u * (V((s, 0.1, 0.35)) @ u)
        c.plate(m, (0.2, 0.29, 0.21), "plate", out, 112, thick=0.022, cuts=[(u, 0.17), (-u, 0.17)])
        c.plate(m, (0.21, 0.3, 0.22), "trim", out, 112, thick=0.02, cuts=[(u, 0.175), (-u, -0.135)])
        c.plate(m, (0.21, 0.3, 0.22), "trim", out, 112, thick=0.02, cuts=[(u, -0.135), (-u, 0.175)])
        c.ball(elbow + (s * 0.05, 0.0, -0.05), 0.13, "plate", "hard")
        side = np.cross(u, out)
        side /= np.linalg.norm(side)
        out = out / np.linalg.norm(out)
        c.ball(fist, (0.155, 0.15, 0.165), "plate", "hard")
        c.plate(fist, (0.175, 0.17, 0.185), "plate", out - u * 0.3, 78, thick=0.02)
        for x in (-0.115, -0.04, 0.04, 0.115):  # the fingers curl under
            a = fist + side * x + u * 0.1 + out * 0.09
            chain(c, [a, a + u * 0.1 - out * 0.05, a + u * 0.09 - out * 0.17], (0.047, 0.043, 0.036), "plate", "hard")
            c.ball(a + out * 0.03, 0.032, "trim", "hard")
        c.limb(fist + side * 0.14 - out * 0.05, fist + side * 0.13 + u * 0.13 - out * 0.11, 0.045, 0.038, "plate", "hard")
    return c


# ---------- the spider ----------

def crawler(act, k):
    """Eight legs, a black shell; its belly is a lantern behind dark ribs."""
    c = Clay({"shell": "050506 0d0e10 191b1e 292d30 40474a 616b6c 939d98", "leg": "060505 100e0e 1e1a19 322b28 4b413b 6b5f55 978878",
              "flesh": "140607 2c0d0e 4c1b18 6e2f25 8f4b38", "fang": "120d0b 382a20 6b543c 9f8460 d0ba92 f2e6c8",
              "eye": ("glow", "7a1402 d04808 f88418 ffbe50"), "belly": ("glow", "3c0c02 7c2204 bc4808 ea7a14 ffb23c")})
    c.feel = {"shell": ("shell", 0.14), "leg": ("hide", 0.14), "flesh": ("sinew", 0.16)}
    rise = {WIND: 0.12, STRIKE: 0.1}.get(act, 0.0)
    out = {STRIKE: 0.16, PAIN: -0.1, WIND: -0.05}.get(act, 0.0)
    pump = 0.01 * sin(k * pi) if act < STEPS else 0.0
    thorax, belly = V((0, 0.33 + rise * 0.6, 0.08 + out)), V((0, 0.55 + pump + rise * 0.3, -0.29 + out * 0.6))
    # the belly: fire inside, ribs of shell outside, a ridge of plates on top
    c.ball(belly, (0.215, 0.19, 0.28), "belly", "hard")
    for i in range(7):
        z = -0.268 + i * 0.079
        r = (1 - (z / 0.312) ** 2) ** 0.5
        for s in (-1, 1):
            way = [belly + (sin(radians(a)) * 0.235 * r * s, cos(radians(a)) * 0.21 * r, z + 0.03 * sin(radians(a))) for a in (4, 34, 64, 94, 124, 150)]
            chain(c, way, (0.032, 0.028, 0.022, 0.017, 0.013, 0.008), "shell", "hard")
        top = belly + (0, 0.2 * r + 0.005, z)
        c.limb(top, top + (0, 0.05 + 0.035 * r, -0.055), 0.03, 0.005, "shell", "hard")
    for y, wide, r in ((0.86, 36, 0.022), (0.5, 40, 0.025), (0.12, 38, 0.022), (-0.2, 30, 0.018)):  # bands across its front
        way = [on_ball(belly + (0, 0, 0.0), (0.222, 0.2, 0.288), a, y - 0.12 * (a / 70) ** 2) for a in np.linspace(-wide, wide, 7)]
        chain(c, way, (r * 0.55, r * 0.85, r, r * 1.05, r, r * 0.85, r * 0.55), "shell", "hard")
    c.ball(belly + (0, -0.02, -0.29), (0.07, 0.06, 0.06), "shell", "hard")
    both(lambda s: c.limb(belly + (s * 0.03, -0.05, -0.3), belly + (s * 0.05, -0.1, -0.38), 0.022, 0.006, "shell", "hard"))
    c.limb(thorax + (0, 0.02, -0.12), belly + (0, -0.06, 0.2), 0.055, 0.05, "flesh")
    # the forepart: a cracked shield
    c.ball(thorax, (0.155, 0.095, 0.19), "flesh")
    c.plate(thorax + (0, -0.01, 0), (0.19, 0.14, 0.23), "shell", (0, 1, 0.1), 84, thick=0.018)
    for a in (-62, -22, 22, 62):
        n = V((sin(radians(a)), 0.75, -cos(radians(a)) * 0.6))
        q = thorax + n / np.linalg.norm(n) * (0.18, 0.14, 0.2)
        c.limb(q, q + n * 0.07, 0.026, 0.005, "shell", "hard")
    chain(c, [thorax + (0, 0.13, -0.1), thorax + (0, 0.145, 0.03), thorax + (0, 0.11, 0.17)], (0.022, 0.026, 0.02), "shell", "hard")
    # the head: a wedge with eight eyes
    head = thorax + (0, 0.02 + rise * 0.3, 0.23)
    c.ball(head, (0.115, 0.085, 0.095), "shell", "hard")
    c.plate(head + (0, 0.01, -0.01), (0.13, 0.105, 0.115), "shell", (0, 1, -0.1), 52, thick=0.014)
    for yaw, high, r in ((24, 0.12, 0.027), (62, 0.2, 0.018), (43, 0.72, 0.0135), (10, 0.8, 0.0125)):
        both(lambda s: c.ball(on_ball(head, (0.118, 0.088, 0.098), s * yaw, high, 0.004), r, "eye", "hard"))
    gape = 0.06 if act in (WIND, STRIKE, PAIN) else 0.0
    for s in (-1, 1):  # the fangs and the feelers
        a = head + (s * 0.05, -0.05, 0.075)
        b = a + (s * (0.012 + gape), -0.055, 0.07)
        c.limb(a, b, 0.04, 0.034, "flesh", "hard")
        chain(c, [b, b + (s * 0.018, -0.06, 0.045), b + (-s * (0.012 - gape * 0.4), -0.125, 0.03)], (0.027, 0.021, 0.003), "fang", "hard")
        a = head + (s * 0.1, -0.05, 0.03)
        chain(c, [a, a + (s * 0.075, 0.035, 0.1), a + (s * 0.055, -0.07, 0.2), a + (s * 0.03, -0.12, 0.2)], (0.024, 0.021, 0.015, 0.006), "leg", "hard")
    # the legs: up to a high knee, down to a point
    for n, (angle, long) in enumerate(((28, 1.06), (66, 0.97), (112, 0.95), (150, 1.1))):
        for s in (-1, 1):
            step = k * pi / 2 + (n + (s > 0)) * pi
            swing = sin(step) * 9 if act < STEPS else 5 * (-1) ** n
            lift = max(0, cos(step)) * 0.09 if act < STEPS else 0
            w = radians(angle + swing)
            way = V((s * sin(w), 0, cos(w)))
            root = thorax + (s * 0.13, -0.02, 0.13 - n * 0.09)
            reach = V((1.0, 1, 1.0)) * long
            if n == 0 and act in (WIND, STRIKE):
                knee = root + way * 0.26 + (s * 0.05, 0.34 if act == WIND else 0.24, 0.05)
                shin = knee + way * 0.12 + (0, 0.13 if act == WIND else -0.06, 0.2)
                tip = shin + (0, 0.04 if act == WIND else -0.24, 0.24)
            else:
                foot = V((0, 0.015 + lift, 0.08 + out * 0.3)) + way * 0.69 * reach
                knee = root * 0.62 + foot * 0.38 + (0, 0.36 + lift * 0.6, 0)
                shin = root * 0.16 + foot * 0.84 + (0, 0.23 + lift * 0.2, 0)
                tip = foot
            c.ball(root, 0.05, "leg", "hard")
            chain(c, bow(root, knee, (0, 0.05, 0), 4), (0.034, 0.042, 0.038, 0.03), "leg", "hard")
            c.ball(knee, 0.036, "shell", "hard")
            chain(c, bow(knee, shin, way * 0.02, 4), (0.032, 0.034, 0.028, 0.023), "leg", "hard")
            c.ball(shin, 0.026, "shell", "hard")
            chain(c, [shin, (shin + tip) / 2 + way * 0.025, tip], (0.023, 0.017, 0.004), "leg", "hard")
            up = V((0, 1, 0)) - way * 0.2
            for t in (0.3, 0.6, 0.9):  # thorns
                q = root + (knee - root) * t + (0, 0.05 * 4 * t * (1 - t) + 0.03, 0)
                c.limb(q, q + up * 0.05 + way * 0.02, 0.011, 0.002, "shell", "hard")
                q = knee + (shin - knee) * t
                c.limb(q, q + way * 0.05 + (0, 0.02, 0), 0.01, 0.002, "shell", "hard")
    return c


# ---------- the sealed one ----------

def shooter(act, k):
    """Somebody sealed in a heavy suit, straps, a tank on the back; a discharge gun instead of the right hand."""
    c = Clay({"suit": "120a06 2a170b 4c2a12 76441b 9d6128 bf8340 dfae6e", "rubber": "050506 0e0f11 1a1c1f 2a2d31 41464b 646b70",
              "strap": "0c0806 1f150f 382719 543b26 755638 99764f", "steel": "090b0d 1a1f23 323a40 515c63 78858b a5b1b4 d2dada",
              "tank": "0c1210 1c2a26 32463f 4f685d 728d7f 9fb6a7", "glass": ("glow", "052c36 0a5260 18909e 5cd4da"),
              "volt": ("glow", "083c50 1080a0 38c4e0 a8f4ff")})
    c.feel = {"suit": ("cloth", 0.17), "strap": ("hide", 0.1), "tank": ("metal", 0.12), "steel": ("metal", 0.1)}
    s0, up = walk(act, k)
    if act >= STEPS:
        s0 = 0.35
    lean = {PAIN: -0.12, WIND: 0.03, STRIKE: -0.05}.get(act, 0.03)
    bob = up * 0.02 if act < STEPS else 0.0

    def folds(a, b, r, n, mat="suit", deep=0.18):
        """Rolls of cloth across a limb."""
        a, b = V(a, float), V(b, float)
        for i in range(n):
            t = (i + 0.5) / n
            q = a + (b - a) * t + V((0.012 * (-1) ** i, 0, 0.008 * (-1) ** (i // 2)))
            u = (b - a) / np.linalg.norm(b - a) * (0.42 / n) * np.linalg.norm(b - a)
            c.limb(q - u, q + u, r * (1 + deep * (i % 2)), r * (1 + deep * ((i + 1) % 2)), mat, "hard" if i % 2 else "soft")

    for s in (-1, 1):
        z = s * s0 * 0.26
        lift = max(0, cos(k * pi / 2) * s) * 0.1 if act < STEPS else 0
        hip, knee, ankle = V((s * 0.11, 0.9 + bob, -0.01)), V((s * 0.165, 0.5 + lift * 0.6, z * 0.5 + 0.08)), V((s * 0.165, 0.16 + lift, z))
        c.limb(hip, knee, 0.118, 0.092, "suit")
        folds(hip + (0, -0.06, 0), hip + (0, -0.2, 0.03), 0.115, 3)
        folds(knee + (0, -0.08, -0.02), ankle + (0, 0.06, 0), 0.088, 4)
        c.limb(knee, ankle, 0.09, 0.076, "suit")
        c.plate(knee, (0.105, 0.115, 0.115), "rubber", (0, 0.05, 1), 64, thick=0.018)
        both(lambda q: c.limb(knee + (0.1 * q, 0.03, 0), knee + (0.07 * q, 0.035, -0.08), 0.014, 0.014, "strap", "hard"))
        foot = ankle + (0, -0.09, 0.05)
        c.tube(ankle + (0, 0.04, 0), ankle + (0, -0.08, 0), 0.093, "rubber")  # boots: shaft, toe cap, sole
        c.ball(foot + (0, 0.02, 0.05), (0.088, 0.075, 0.13), "rubber", "hard")
        c.plate(foot + (0, 0.02, 0.05), (0.094, 0.08, 0.137), "steel", (0, 0.2, 1), 52, thick=0.01)
        c.box(foot + (0, -0.045, 0.03), (0.092, 0.022, 0.155), "rubber", edge=0.012)
        c.tube(ankle + (0, 0.055, 0), ankle + (0, 0.03, 0), 0.101, "strap")
        if s < 0:  # a pocket on the thigh
            c.box((hip + knee) / 2 + (s * 0.105, 0.0, 0.03), (0.035, 0.085, 0.07), "suit", edge=0.018, rot=turn("z", 8))
            c.box((hip + knee) / 2 + (s * 0.118, 0.055, 0.03), (0.036, 0.026, 0.074), "strap", edge=0.01, rot=turn("z", 8))
        else:  # and a holster
            c.box((hip + knee) / 2 + (s * 0.11, 0.0, 0.02), (0.03, 0.1, 0.05), "strap", edge=0.015, rot=turn("z", -8))
        c.tube((hip + knee) / 2 + (0, 0.055, 0), (hip + knee) / 2 + (0, 0.02, 0.005), 0.121, "strap")
    waist, chest = V((0, 1.0 + bob, 0.0 + lean * 0.3)), V((0, 1.26 + bob, lean * 0.8))
    c.ball(waist + (0, -0.04, 0), (0.205, 0.13, 0.165), "suit")
    folds(waist + (0, 0.02, 0), chest + (0, -0.08, 0), 0.19, 3, deep=0.09)
    c.ball(chest, (0.245, 0.2, 0.18), "suit")
    c.ball(chest + (0, 0.1, 0), (0.27, 0.12, 0.17), "suit")
    # the belt with pouches, straps over the shoulders, a box with dials on the breast
    c.tube(waist + (0, -0.01, 0), waist + (0, 0.05, 0), 0.212, "strap")
    c.box(waist + (0, 0.02, 0.205), (0.045, 0.036, 0.014), "steel", edge=0.008)
    for x, z in ((-0.12, 0.175), (0.125, 0.17), (0.195, 0.07), (-0.2, 0.06)):
        c.box(waist + (x, -0.01, z), (0.042, 0.05, 0.034), "strap", edge=0.014, rot=turn("y", x * 320))
        c.box(waist + (x, 0.025, z + 0.008), (0.045, 0.016, 0.036), "rubber", edge=0.008, rot=turn("y", x * 320))
    for s in (-1, 1):
        way = [chest + q for q in ((s * 0.17, -0.2, 0.13), (s * 0.165, -0.05, 0.178), (s * 0.15, 0.1, 0.165), (s * 0.135, 0.2, 0.08), (s * 0.13, 0.21, -0.06), (s * 0.13, 0.1, -0.17))]
        for x in (-0.017, 0.0, 0.017):
            chain(c, [q + (x, 0, 0) for q in way], (0.013, 0.013), "strap", "hard")
        c.box(chest + (s * 0.158, 0.02, 0.182), (0.03, 0.02, 0.012), "steel", edge=0.006)
    c.box(chest + (0.0, -0.04, 0.185), (0.095, 0.075, 0.035), "steel", edge=0.014)
    c.box(chest + (-0.028, -0.025, 0.222), (0.045, 0.03, 0.01), "glass", "hard", edge=0.004)
    for y in (-0.005, -0.045):
        c.tube(chest + (0.055, y, 0.21), chest + (0.055, y, 0.232), 0.014, "rubber")
    c.box(chest + (-0.02, -0.085, 0.217), (0.055, 0.008, 0.008), "rubber", edge=0.003)
    # the tank on the back, its valve and its bands
    a, b = chest + (0, -0.27, -0.27), chest + (0, 0.2, -0.27)
    c.tube(a, b, 0.115, "tank")
    c.ball(b, (0.115, 0.07, 0.115), "tank", "hard")
    c.ball(a, (0.115, 0.05, 0.115), "tank", "hard")
    for y in (-0.17, 0.09):
        c.tube(chest + (0, y, -0.27), chest + (0, y + 0.045, -0.27), 0.124, "strap")
    c.tube(b, b + (0, 0.12, 0), 0.032, "steel")
    c.tube(b + (-0.055, 0.1, 0), b + (0.055, 0.1, 0), 0.02, "rubber")
    c.box(chest + (0, -0.03, -0.185), (0.16, 0.2, 0.03), "rubber", edge=0.02)
    both(lambda s: c.tube(chest + (s * 0.15, -0.2, -0.25), chest + (s * 0.15, 0.09, -0.25), 0.045, "steel"))
    # the helmet: a ring, a dome, a window behind bars
    neck, head = chest + (0, 0.2, 0.01), chest + (0, 0.36, 0.035)
    c.tube(neck + (0, -0.035, 0), neck + (0, 0.02, 0), 0.155, "steel")
    c.tube(neck + (0, 0.015, 0), neck + (0, 0.045, 0), 0.138, "rubber")
    for a in range(0, 360, 45):
        c.ball(neck + (sin(radians(a + 22)) * 0.155, -0.008, cos(radians(a + 22)) * 0.155), 0.0155, "steel", "hard")
    c.ball(head, (0.158, 0.165, 0.168), "suit", "hard")
    c.plate(head, (0.166, 0.173, 0.176), "steel", (0, 1, -0.1), 40, thick=0.012)
    c.ball(head + (0, 0.0, 0.085), (0.118, 0.095, 0.1), "glass", "hard")
    ring = [head + (sin(a) * 0.123, cos(a) * 0.1, 0.105 - 0.035 * abs(sin(a))) for a in np.linspace(0, 2 * pi, 17)]
    chain(c, ring, (0.0215, 0.0215), "steel", "hard")
    both(lambda s: chain(c, bow(head + (s * 0.042, 0.09, 0.12), head + (s * 0.042, -0.09, 0.12), (0, 0, 0.076), 5), (0.0085, 0.0085), "rubber", "hard"))
    c.tube(head + (0, -0.115, 0.1), head + (0, -0.135, 0.195), 0.045, "rubber")  # the filter
    c.tube(head + (0, -0.133, 0.19), head + (0, -0.136, 0.205), 0.036, "steel")
    both(lambda s: c.tube(head + (s * 0.15, 0.0, 0.0), head + (s * 0.185, 0.0, 0.0), 0.05, "steel"))
    c.tube(head + (0.12, 0.13, 0.03), head + (0.135, 0.145, 0.14), 0.036, "rubber")  # a lamp
    c.ball(head + (0.1355, 0.1455, 0.142), (0.03, 0.03, 0.01), "volt", "hard")
    for s in (-1, 1):  # hoses from the filter over the shoulders to the tank
        way = [head + (s * 0.035, -0.135, 0.15), head + (s * 0.12, -0.2, 0.17), head + (s * 0.215, -0.17, 0.05), head + (s * 0.2, -0.12, -0.12), b + (s * 0.05, 0.03, 0)]
        pts = [V(way[0])]
        for i in range(len(way) - 1):
            pts += [V(way[i]) + (V(way[i + 1]) - way[i]) * t for t in (0.34, 0.67, 1.0)]
        chain(c, pts, [0.024 if i % 2 else 0.0195 for i in range(len(pts))], "rubber", "hard")
    # the free arm
    shoulder = chest + (-0.26, 0.1, 0)
    elbow, hand = (V((-0.385, 1.08 + bob, -0.03)), V((-0.37, 0.84 + bob, 0.13 - s0 * 0.14))) if act != PAIN else (V((-0.46, 1.2, 0.0)), V((-0.52, 1.36, 0.2)))
    c.ball(shoulder, (0.105, 0.1, 0.105), "suit")
    folds(shoulder, elbow, 0.083, 4)
    c.limb(elbow, hand, 0.08, 0.062, "suit")
    folds(elbow + (hand - elbow) * 0.15, elbow + (hand - elbow) * 0.75, 0.072, 3)
    c.ball(elbow + (-0.02, 0, -0.03), (0.075, 0.08, 0.07), "rubber", "hard")
    u = (hand - elbow) / np.linalg.norm(hand - elbow)
    c.tube(hand - u * 0.075, hand - u * 0.01, 0.075, "rubber")
    c.ball(hand + u * 0.03, (0.055, 0.06, 0.06), "rubber", "hard")
    for x in (-0.036, -0.012, 0.012, 0.036):
        chain(c, [hand + u * 0.06 + (0, 0, x), hand + u * 0.12 + (0.015, 0, x), hand + u * 0.125 + (0.045, 0, x)], (0.0185, 0.017, 0.014), "rubber", "hard")
    # the gun: body, coils with light between them, two prongs
    root = V((0.345, 1.13 + bob, 0.0))
    aim = {WIND: V((0.2, 1.24, 0.6)), STRIKE: V((0.2, 1.31, 0.5)), PAIN: V((0.46, 0.9, 0.44))}.get(act, V((0.3, 0.93 + bob, 0.52)))
    d = (aim - root) / np.linalg.norm(aim - root)
    c.ball(chest + (0.26, 0.1, 0), (0.11, 0.105, 0.11), "suit")
    folds(chest + (0.26, 0.09, 0), root, 0.09, 3)
    c.ball(root, 0.095, "suit")
    long = np.linalg.norm(aim - root)
    c.tube(root, root + d * 0.07, 0.1, "strap")
    c.tube(root + d * 0.06, root + d * (long - 0.2), 0.082, "steel")
    c.box(root + d * 0.17 + (0, 0.085, 0), (0.035, 0.035, 0.075), "rubber", edge=0.012)
    hot = act in (WIND, STRIKE)
    c.tube(root + d * (long - 0.24), aim - d * 0.02, 0.052 if not hot else 0.064, "volt")
    for i in range(4):
        q = root + d * (long - 0.23 + i * 0.062)
        c.tube(q, q + d * 0.03, 0.095 - i * 0.004, "rubber" if i % 2 else "steel", inner=0.045)
    side = np.cross(d, (0, 1, 0))
    side /= np.linalg.norm(side)
    top = np.cross(side, d)
    for q in (side, -side, top):
        chain(c, [aim - d * 0.05 + q * 0.08, aim + d * 0.05 + q * 0.078, aim + d * 0.12 + q * 0.045], (0.02, 0.018, 0.008), "steel", "hard")
    c.ball(aim + d * 0.04, 0.04 if not hot else 0.085, "volt", "hard")
    way = bow(root + d * 0.12 - (0, 0.09, 0), chest + (0.17, -0.12, -0.24), (0.1, -0.16, -0.02), 12)
    chain(c, way, [0.021 if i % 2 else 0.017 for i in range(len(way))], "rubber", "hard")
    return c


NEW = {"hunter": (hunter, (64, 74)), "brute": (brute, (88, 92)), "crawler": (crawler, (52, 42)), "shooter": (shooter, (60, 68))}
def draw(job):
    """`fine` times 32 pixels to the metre."""
    name, row, act, fine = job
    f, (w, h) = NEW[name]
    figure = f(act, act if act < STEPS else 0)
    img = figure.statue(w * fine, h * fine, 32.0 * fine, row * 45.0, foot=2 * fine, feel=figure.feel)
    return outline(img), rim(figure.relief, img)


def lamps(img, relief, lights=((-0.6, 0.55, 0.58, 1.0, 0.72, 0.42, 1.5), (0.75, 0.35, 0.2, 0.42, 0.42, 1.0, 1.3)), dim=0.22):
    """About as the level lights it: a warm lamp on the left, a cold one on the right."""
    a, m = np.array(img).astype(float), np.array(relief).astype(float) / 255
    n = np.dstack([m[..., 0] * 2 - 1, m[..., 1] * 2 - 1, np.zeros(m.shape[:2])])
    n[..., 2] = np.sqrt(np.clip(1 - n[..., 0] ** 2 - n[..., 1] ** 2, 0, 1))
    glow, edge = m[..., 2] > 0.75, (m[..., 2] > 0.25) & (m[..., 2] <= 0.75)
    c = (a[..., :3] / 255) ** 2.2
    c[edge] = 0.5
    light = np.full(c.shape, dim) * ~edge[..., None]
    for x, y, z, r, g, b, k in lights:
        d = V((x, y, z)) / np.linalg.norm((x, y, z))
        f = (n * d).sum(2)
        s = np.where(edge, np.clip((f - 0.3) / 0.6, 0, 1), np.floor(np.clip((f + 0.35) / 1.35, 0, 1) * 6 + 0.5) / 6)
        light = light + s[..., None] * V((r, g, b)) * k
    out = np.where(glow[..., None], c * 2.0, c * light)
    a[..., :3] = np.clip(out, 0, 1) ** (1 / 2.2) * 255
    return Image.fromarray(a.astype("uint8"))


def main(args):
    option = {a.split("=")[0]: a.split("=")[1] for a in args if a.startswith("--")}
    what, where, *names = [a for a in args if not a.startswith("--")]
    names, fine = names or list(NEW), int(option.get("--fine", 2))
    if what == "look":
        rows = [int(r) for r in option.get("--row", "0,1,2,4").split(",")]
        acts = [int(r) for r in option.get("--act", "1").split(",")]
        jobs = [(n, r, a, fine) for n in names for a in acts for r in rows]
        k = int(option.get("--zoom", 3))
        with ProcessPoolExecutor(8) as pool:
            done = list(pool.map(draw, jobs))
        wide, high = max(d[0].width for d in done), max(d[0].height for d in done)
        out = Image.new("RGBA", (wide * len(rows), high * 2 * (len(jobs) // len(rows))), (46, 44, 60, 255))
        for i, (img, relief) in enumerate(done):
            x, y = i % len(rows) * wide, i // len(rows) * high * 2
            out.alpha_composite(img, (x, y))
            out.alpha_composite(lamps(img, relief), (x, y + high))
        out.resize((out.width * k, out.height * k), 0).convert("RGB").save(where)
        return
    jobs = [(n, r, int(option.get("--act", 1)), fine) for n in names for r in range(8)]
    with ProcessPoolExecutor(8) as pool:
        done = dict(zip(jobs, pool.map(draw, jobs)))
    for n in names:
        w, h = NEW[n][1]
        size = (w * fine * COLUMNS, h * fine * 8)
        a, b = Image.new("RGBA", size), Image.new("RGB", size, (128, 128, 0))
        for (m, r, *_), (img, relief) in done.items():
            if m == n:
                a.paste(img, (0, r * h * fine))
                b.paste(relief, (0, r * h * fine))
        a.save(Path(where) / f"{n}.png")
        b.save(Path(where) / f"{n}_n.png")


if __name__ == "__main__":
    main(sys.argv[1:])
