"""Four monsters: what they look like and how they move. Used by make_monsters.py; to look at them:
python tools/figures.py FILE.png NAME [--yaw=0,45] [--only=walk,death:5-7] [--fine=1] [--sharp=1] [--zoom=3] [--what=wound]
--what: "wound", "lower" (cut in two, what stands) or "upper" (what flies off: --only=death), for those that have WOUNDS and CUTS.

A shape is made from its bones at rest (see bones.py), so a pose moves every part with its pattern.
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from math import cos, pi, radians, sin
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bones import SIDES, Body, at, axes, between, blend, bone, keyed, rot, slerp, stride, unit  # noqa: E402
from clay import Clay, hexes, turn  # noqa: E402
from make_art import outline, rim  # noqa: E402

V = np.array
BONE = "1d1712 4a3d2e 7d6b50 ab9875 d2c19c ece0c0 fbf6e2"
FRAMES = {"idle": 6, "walk": 12, "wind": 4, "strike": 4, "pain": 4, "death": 12, "death2": 12}


def both(f):
    for side in SIDES:
        f(side)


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


def ember(shades, fire):
    """What glows goes out: its shades grow dark, at last it does not shine any more."""
    if fire > 0.98:
        return ("glow", shades)
    dark = " ".join("".join("%02x" % round(int(h[i:i + 2], 16) * (0.16 + 0.84 * fire) * (1 if i == 0 else 0.35 + 0.65 * fire)) for i in (0, 2, 4)) for h in shades.split())
    return ("glow", dark) if fire > 0.12 else dark


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


# ---------- the horned one ----------

HORNED = Body(hips=(0, 0.95, -0.1), chest=(0, 1.29, 0.075), head=(0, 1.52, 0.31), hip=(0.115, 0.95, -0.11), knee=(0.225, 0.64, 0.17), ankle=(0.205, 0.33, -0.17),
              toe=(0.22, 0.055, 0.03), shoulder=(0.225, 1.435, 0.07), elbow=(0.44, 1.12, -0.06), wrist=(0.43, 0.87, 0.17))


def trophies(c, p):
    """What the horned one has gathered: plates of bone grown out of the hide, quills, a torn chain on each wrist, skulls on its belt."""
    for title, shades, feel in (("iron", "0c0b0c 1f1c1c 38322f 57493f 7d6450 a88a6c d6bd98", ("metal", 0.12)), ("rag", "120504 270c09 43160f 63241a 86382a", ("cloth", 0.16)),
                                ("tongue", "2a0508 5c0d12 951f20 c84a3c", ("sinew", 0.1))):
        c.names.append(title)
        c.ramps.append(hexes(shades))
        c.glows.append(False)
        c.feel[title] = feel
    b = HORNED
    low, high, skull = b.pelvis(p), b.trunk(p), b.skull(p)
    hips, chest, head = b.hips0, b.chest0, b.head0
    girdle = chest + (0, 0.13, -0.005)
    with c.put(*high):
        for s in SIDES:  # three plates over each shoulder, the upper one with thorns
            m = girdle + (s * 0.225, 0.025, 0)
            for i, (tip, reach) in enumerate(((20, 50), (58, 46), (92, 40))):
                way = (s * sin(radians(tip)), cos(radians(tip)), 0.05)
                c.plate(m, V((0.092, 0.088, 0.092)) - 0.007 * i, "bone", way, reach, thick=0.009)
            for z, up, out in ((-0.045, 0.1, 0.05), (0.0, 0.135, 0.075), (0.045, 0.085, 0.055)):
                a = m + (s * 0.035, 0.075, z)
                chain(c, [a, a + (s * out * 0.5, up * 0.6, z * 0.3 - 0.01), a + (s * out * 0.75, up, z * 0.6 - 0.035)], (0.017, 0.011, 0.002), "horn", "hard")
        for i in range(5):  # broken ends of ribs on its back
            for s in SIDES:
                a = on_ball(chest + (0, 0.1 - i * 0.05, 0), (0.165, 0.1, 0.143), s * 150, 0)
                c.limb(a, a + (s * 0.03, 0.012, -0.055 + 0.005 * i), 0.012, 0.003, "bone", "hard")
        for a, e in (((-0.1, 0.1, 0.11), (0.04, -0.06, 0.15)), ((0.13, 0.05, 0.1), (0.07, -0.09, 0.13)), ((-0.14, -0.02, 0.09), (-0.05, -0.1, 0.14))):  # old cuts, stitched
            a, e = chest + a, chest + e
            c.limb(a, e, 0.009, 0.006, "tongue", "paint")
        # a strap from the shoulder to the hip with rings on it
        strap = [on_ball(chest + (0, 0.02, 0), (0.193, 0.2, 0.166), yaw, h) for yaw, h in ((-150, 0.62), (-60, 0.72), (-28, 0.42), (6, 0.02), (36, -0.38), (72, -0.62), (140, -0.4))]
        chain(c, strap, (0.015, 0.015), "rag", "hard")
        for q in strap[2:5]:
            c.ball(q + (0, 0, 0.012), (0.019, 0.019, 0.01), "iron", "hard")
            c.ball(q + (0, 0, 0.022), (0.009, 0.009, 0.006), "dark", "paint")
    with c.put(*low):  # the belt: rags in front and behind, three small skulls
        ring = [on_ball(hips + (0, 0.025, 0), (0.135, 0.08, 0.108), a, 0) for a in range(0, 361, 30)]
        chain(c, ring, (0.0165, 0.0165), "rag", "hard")
        for z, long in ((1, 0.27), (-1, 0.34)):
            for i, x in enumerate((-0.062, -0.021, 0.021, 0.062)):
                a = hips + (x, 0.015, z * (0.105 - abs(x) * 0.35))
                far = long * (0.72, 1.0, 0.84, 0.6)[i]
                chain(c, [a, a + (x * 0.15, -far * 0.5, z * 0.028), a + (x * 0.4, -far, z * 0.012)], (0.022, 0.02, 0.007), "rag", "hard")
        for x, y in ((-0.095, -0.03), (0.0, -0.045), (0.095, -0.03)):
            m = hips + (x, y, 0.135 - abs(x) * 0.42)
            c.limb(m + (0, 0.05, -0.012), m, 0.006, 0.006, "iron", "hard")
            c.ball(m, (0.03, 0.031, 0.031), "bone", "hard")
            c.box(m + (0, -0.026, 0.012), (0.017, 0.013, 0.017), "bone", edge=0.006)
            for k in SIDES:
                c.ball(m + (k * 0.012, 0.0, 0.027), (0.0085, 0.009, 0.01), "dark", "paint")
            c.ball(m + (0, -0.013, 0.03), (0.004, 0.007, 0.008), "dark", "paint")
    with c.put(*skull):
        tilt = turn("x", 26)
        q = lambda *w: head + tilt @ V(w, float) * 1.14  # noqa: E731
        for s in SIDES:
            horn = [q(s * 0.055, 0.08, -0.02), q(s * 0.135, 0.145, -0.085), q(s * 0.235, 0.22, -0.13), q(s * 0.3, 0.335, -0.115), q(s * 0.285, 0.45, -0.02)]
            for k, (a, e) in enumerate(zip(horn, horn[1:])):  # rings on the horns
                r0, r1 = (0.049, 0.045, 0.038, 0.028, 0.016)[k:k + 2]
                for t in (0.2, 0.5, 0.8):
                    m, u = a + (e - a) * t, unit(e - a)
                    c.tube(m - u * 0.006, m + u * 0.006, r0 + (r1 - r0) * t + 0.0055, "horn")
            m, u = horn[2] * 0.45 + horn[3] * 0.55, unit(horn[3] - horn[2])
            if s > 0:  # one horn is bound with iron
                c.tube(m - u * 0.02, m + u * 0.02, 0.043, "iron")
            for i in range(3):  # thorns along the jaw and over the brow
                a = q(s * (0.092 - 0.012 * i), -0.028 - 0.004 * i, 0.015 + 0.055 * i)
                c.limb(a, a + tilt @ V((s * 0.045, -0.03, -0.045 + 0.008 * i)), 0.013 - 0.002 * i, 0.002, "horn", "hard")
                a = q(s * (0.085 - 0.022 * i), 0.066 + 0.004 * i, 0.05 + 0.028 * i)
                c.limb(a, a + tilt @ V((s * 0.012, 0.045 - 0.008 * i, -0.01)), 0.0125, 0.002, "horn", "hard")
            for way in (((0.03, 0.12, 0.02), (0.05, 0.105, 0.05), (0.035, 0.09, 0.075)), ((0.02, 0.06, 0.15), (0.034, 0.035, 0.2), (0.024, 0.02, 0.25))):  # cracks
                chain(c, [q(s * x, y, z) for x, y, z in way], (0.0045, 0.003), "dark", "paint")
        gape = 0.035 + 0.06 * p["gape"]
        for s in SIDES:  # teeth of the lower jaw
            for i in range(5):
                t = i / 4
                w = V((s * (0.045 - 0.031 * t), -0.075 - gape * (0.5 + 0.5 * t), 0.12 + 0.155 * t))
                c.limb(q(*w), q(*(w + (s * 0.003, 0.03 + 0.016 * (i == 4), 0.006))), 0.0085, 0.002, "claw", "hard")
        chain(c, [q(0, -0.062 - gape * 0.4, 0.15), q(0.004, -0.07 - gape * 0.7, 0.25), q(0.012, -0.095 - gape * 1.1, 0.335), q(0.02, -0.15 - gape * 1.2, 0.355)], (0.019, 0.017, 0.012, 0.004), "tongue", "hard")
    for j, s in enumerate(SIDES):
        arm, leg = b.arm(p, j), b.leg(p, j)
        shoulder, elbow, wrist = arm[0]
        with bone(c, 1, arm):  # quills on the forearm, an iron with a torn chain
            u = unit(wrist - elbow)
            out = V((s * 1.0, 0.1, -0.5), float)
            out = unit(out - u * (out @ u))
            for i in range(4):
                a = elbow + (wrist - elbow) * (0.2 + 0.17 * i) + out * 0.03
                chain(c, [a, a + out * 0.045 - u * 0.03, a + out * (0.075 - 0.008 * i) - u * 0.085], (0.014, 0.009, 0.002), "horn", "hard")
            m = elbow + (wrist - elbow) * 0.88
            c.tube(m - u * 0.024, m + u * 0.024, 0.043, "iron")
            c.tube(m - u * 0.03, m - u * 0.022, 0.048, "iron")
            c.tube(m + u * 0.022, m + u * 0.03, 0.048, "iron")
            if s > 0:
                a = m + out * 0.05
                for i in range(5):
                    e = a + V((0.0, -0.036, 0.004 * (-1) ** i))
                    wide = V((0.011, 0, 0)) if i % 2 else V((0, 0, 0.011))
                    for k in SIDES:
                        c.limb(a + wide * k, e + wide * k, 0.0062, 0.0062, "iron", "hard")
                    a = e + (0, 0.006, 0)
        with bone(c, 0, leg):  # scales of bone on the thigh
            hip, knee, hock = leg[0][:3]
            for i in range(3):
                m = hip + (knee - hip) * (0.3 + 0.2 * i) + V((s * 0.055, 0, 0.055)) * (1 - 0.18 * i)
                c.ball(m, (0.034, 0.045, 0.026), "bone", "hard")
        with bone(c, 1, leg):
            c.limb(knee + (0, 0.01, 0.045), knee + (s * 0.01, 0.075, 0.115), 0.021, 0.003, "horn", "hard")
            u = unit(hock - knee)
            for i in range(3):
                a = knee + (hock - knee) * (0.25 + 0.2 * i) + (0, 0.02, 0.035)
                c.limb(a, a - u * 0.03 + (0, 0.01, 0.045), 0.012, 0.002, "horn", "hard")


def hunter(p, plain=False):
    """A long skull with swept horns on a body of sinews; three claws on each hand."""
    c = Clay({"skin": "08070c 15121b 262029 3a313e 524656 6f6072 938294", "sinew": "160507 330b0d 561614 7c261e a0402e c26448",
              "bone": BONE, "horn": "0e0a08 231a14 3f3024 60492f 86694a ae9068 d0b88e", "claw": "14100e 352c24 63563f 978664 c8b88e efe6c6",
              "eye": ember("7a1402 c83a06 f47212 ffb040", p["fire"]), "dark": "050405 0c0a0c 161216 221c22"})
    c.feel = {"skin": ("hide", 0.2), "sinew": ("sinew", 0.2), "bone": ("bone", 0.13), "horn": ("horn", 0.14)}
    b = HORNED
    low, high, skull = b.pelvis(p), b.trunk(p), b.skull(p)
    # legs that bend backwards, on three toes
    for j, s in enumerate(SIDES):
        leg = b.leg(p, j)
        hip, knee, hock, foot = leg[0]
        with bone(c, 0, leg):
            strands(c, hip, knee, 0.082, 0.045, "skin", 4, 1.4, 45)
            chain(c, bow(hip + (s * 0.05, -0.02, -0.04), knee + (s * 0.02, 0.05, -0.05), (s * 0.03, -0.02, -0.05)), (0.036, 0.018), "sinew", "hard")
            chain(c, bow(hip + (-s * 0.02, -0.06, 0.05), knee + (-s * 0.03, 0.05, -0.01), (-s * 0.02, 0.0, 0.02)), (0.026, 0.015), "sinew", "hard")
            c.ball(knee + (0, 0.012, 0.024), (0.04, 0.052, 0.034), "bone", "hard")
        with bone(c, 1, leg):
            strands(c, knee, hock, 0.044, 0.022, "skin", 3, 1.35, 20)
            chain(c, bow(knee + (0, -0.035, -0.045), hock + (0, 0.06, -0.014), (0, -0.01, -0.035)), (0.034, 0.012), "sinew", "hard")
            c.limb(hock, hock + (0, 0.06, -0.11), 0.021, 0.004, "claw", "hard")
        with bone(c, 2, leg):
            strands(c, hock, foot, 0.034, 0.036, "skin", 3, 1.05)
            chain(c, bow(hock + (0, 0.0, 0.03), foot + (0, 0.05, 0.04), (0, 0, 0.012), 4), (0.012, 0.014), "sinew", "hard")
        with c.put(p["sole"][j], leg[1][3]):
            for x, far in ((-0.075, 0.15), (0.0, 0.185), (0.075, 0.15)):
                toe = V((x * 0.8, 0.0, far * 0.55))
                c.limb((0, 0, 0), toe, 0.03, 0.022, "skin")
                chain(c, [toe, toe + (x * 0.35, 0.016, 0.05), toe + (x * 0.5, -0.03, 0.12)], (0.021, 0.018, 0.004), "claw", "hard")
    # the pelvis, the waist where only sinews are left, the chest
    hips, chest = b.hips0, b.chest0
    with c.put(*low):
        c.ball(hips, (0.115, 0.07, 0.085), "skin")
        both(lambda s: chain(c, [hips + (s * 0.02, -0.055, 0.07), hips + (s * 0.075, -0.01, 0.08), hips + (s * 0.12, 0.06, 0.04), hips + (s * 0.115, 0.085, -0.02)], (0.014, 0.02, 0.024, 0.016), "bone", "hard"))
    mid = between(low, high)
    with c.along(*mid):
        chain(c, bow(at(low, hips + (0, 0.02, -0.03)), at(high, chest + (0, -0.05, -0.1)), mid[0] @ (0, 0, -0.03), 4), (0.045, 0.05), "skin")
        for x in (-0.062, -0.021, 0.021, 0.062):  # the belly
            chain(c, bow(at(low, hips + (x * 0.8, 0.01, 0.055 - abs(x) * 0.3)), at(high, chest + (x * 1.25, -0.1, 0.1 - abs(x) * 0.3)), mid[0] @ (0, 0, -0.045), 4), (0.02, 0.024), "sinew", "hard")
    for i in range(7):  # a comb along the spine
        t = i / 6
        q = hips * (1 - t) + (chest + (0, 0.16, -0.05)) * t + (0, 0.02, -0.075 - 0.05 * sin(pi * t))
        with c.put(*(low if t < 0.2 else mid if t < 0.6 else high)):
            c.limb(q, q + (0, 0.045 + 0.05 * sin(pi * t), -0.07 - 0.04 * sin(pi * t)), 0.024, 0.005, "horn", "hard")
    girdle = chest + (0, 0.13, -0.005)
    with c.put(*high):
        c.ball(chest, (0.135, 0.17, 0.115), "sinew")
        c.ball(chest + (0, 0.01, -0.03), (0.15, 0.165, 0.105), "skin")
        for i in range(6):  # the ribs come round from the back and hang lower in front
            y, w = 0.115 - i * 0.043, (0.158, 0.178, 0.184, 0.178, 0.162, 0.138)[i]
            for s in SIDES:
                way = [on_ball(chest + (0, y, 0), (w, 0.1, 0.143 - abs(i - 2) * 0.006), s * a, 0) - (0, d, 0) for a, d in ((168, -0.03), (125, -0.01), (85, 0.012), (48, 0.03), (22 + i * 4, 0.036))]
                chain(c, way, (0.016, 0.012), "bone", "hard")
        chain(c, bow(chest + (0, 0.13, 0.13), chest + (0, -0.09, 0.143), (0, 0, 0.012), 4), (0.018, 0.012), "bone", "hard")
        for s in SIDES:  # the shoulders
            chain(c, [girdle + (s * 0.015, 0.015, 0.1), girdle + (s * 0.12, 0.05, 0.065), girdle + (s * 0.21, 0.035, 0.01)], (0.015, 0.013, 0.018), "bone", "hard")
            chain(c, [girdle + (s * 0.03, 0.1, -0.03), girdle + (s * 0.12, 0.075, -0.03), girdle + (s * 0.21, 0.03, -0.02)], (0.045, 0.042, 0.04), "skin")
            chain(c, [girdle + (s * 0.05, -0.02, 0.09), girdle + (s * 0.13, 0.0, 0.07), girdle + (s * 0.2, 0.0, 0.02)], (0.03, 0.036, 0.03), "sinew", "hard")
            c.ball(girdle + (s * 0.225, 0.025, 0), (0.07, 0.066, 0.068), "skin")
    head = b.head0
    with c.along(*high):
        chain(c, bow(at(high, girdle + (0, 0.0, -0.02)), at(skull, head + (0, 0.0, -0.04)), high[0] @ (0, 0.02, -0.02), 4), (0.055, 0.045), "skin")
        for x in (-0.055, -0.02, 0.02, 0.055):
            c.limb(at(high, girdle + (x, 0.03, 0.06 - abs(x) * 0.4)), at(skull, head + (x * 0.8, -0.05, -0.02)), 0.016, 0.018, "sinew", "hard")
    # the skull: long as a horse's, it hangs down; fires deep in it
    with c.put(*skull):
        tilt = turn("x", 26)
        q = lambda *w: head + tilt @ V(w, float) * 1.14  # noqa: E731
        c.ball(q(0, 0.03, 0), (0.105, 0.097, 0.114), "bone", "hard")
        chain(c, [q(0, 0.02, 0.05), q(0, -0.015, 0.18), q(0, -0.045, 0.33)], (0.074, 0.052, 0.038), "bone", "hard")
        c.limb(q(0, 0.064, 0.09), q(0, -0.012, 0.34), 0.017, 0.011, "bone", "hard")
        for s in SIDES:
            chain(c, [q(s * 0.095, 0.045, 0.03), q(s * 0.08, 0.068, 0.085), q(s * 0.03, 0.055, 0.115)], (0.02, 0.018, 0.013), "bone", "hard")  # the brow
            chain(c, [q(s * 0.09, -0.022, 0.02), q(s * 0.08, -0.03, 0.09), q(s * 0.045, -0.035, 0.17)], (0.022, 0.017, 0.011), "bone", "hard")
            c.ball(q(s * 0.058, 0.018, 0.1), (0.044, 0.035, 0.05), "dark", "paint")
            c.ball(q(s * 0.057, 0.018, 0.104), (0.03, 0.021, 0.04), "eye", "paint")
            c.ball(q(s * 0.018, -0.024, 0.358), (0.011, 0.022, 0.024), "dark", "paint")
            for i in range(6):  # teeth
                w = V((s * (0.044 - i * 0.005), -0.055 - i * 0.005, 0.125 + i * 0.04))
                c.limb(q(*w), q(*(w + (0, -0.036 - 0.014 * (i == 4), 0.006))), 0.0095, 0.002, "claw", "hard")
            # the horns: back, out and up, their tips to the front
            horn = [q(s * 0.055, 0.08, -0.02), q(s * 0.135, 0.145, -0.085), q(s * 0.235, 0.22, -0.13), q(s * 0.3, 0.335, -0.115), q(s * 0.285, 0.45, -0.02), q(s * 0.225, 0.515, 0.07)]
            chain(c, horn, (0.049, 0.045, 0.038, 0.028, 0.016, 0.003), "horn", "hard")
            chain(c, [q(s * 0.075, 0.055, -0.05), q(s * 0.155, 0.04, -0.12), q(s * 0.2, 0.075, -0.18)], (0.024, 0.016, 0.003), "horn", "hard")
        gape = 0.035 + 0.06 * p["gape"]
        both(lambda s: chain(c, [q(s * 0.062, -0.05, 0.01), q(s * 0.045, -0.08 - gape * 0.5, 0.12), q(s * 0.012, -0.085 - gape, 0.28)], (0.022, 0.017, 0.014), "bone", "hard"))
        c.ball(q(0, -0.065 - gape * 0.4, 0.13), (0.034, 0.02, 0.1), "sinew", "hard")
    # long arms, a spike at the elbow, claws like sickles
    for j, s in enumerate(SIDES):
        arm = b.arm(p, j)
        shoulder, elbow, wrist = arm[0]
        with bone(c, 0, arm):
            strands(c, shoulder, elbow, 0.05, 0.03, "skin", 3, 1.35, 30)
            chain(c, bow(shoulder + (0, -0.03, 0.045), elbow + (0, 0.02, 0.025), (0, 0, 0.03)), (0.026, 0.014), "sinew", "hard")
        with bone(c, 1, arm):
            c.limb(elbow, elbow + (elbow - wrist) * 0.5 + (0, 0.02, -0.05), 0.028, 0.004, "claw", "hard")
            strands(c, elbow, wrist, 0.036, 0.023, "skin", 3, 1.4, 60)
            chain(c, bow(elbow + (s * 0.014, -0.03, 0.03), wrist, (s * 0.024, 0, 0.022)), (0.025, 0.01), "sinew", "hard")
        wrist, reach = arm[1][2], unit(p["reach"][j])
        side = unit(np.cross(reach, p["flat"][j] if "flat" in p else (0, 0.4, 1.0)))
        palm = wrist + reach * 0.06
        c.limb(wrist, palm, 0.03, 0.038, "skin")
        front = np.cross(side, reach)
        for i, x in enumerate((-0.044, 0.0, 0.044)):
            a = palm + side * x + reach * 0.03
            e = a + reach * 0.085 + side * x * 1.0 + front * 0.03
            c.limb(a, e, 0.022, 0.018, "skin")
            tip = e + reach * (0.25 + 0.04 * (i == 1)) + side * x * 1.1 - front * 0.07
            chain(c, bow(e, tip, front * 0.05, 5), (0.021, 0.02, 0.016, 0.01, 0.002), "claw", "hard")
        thumb = palm - side * 0.055 * s + front * 0.02
        chain(c, [palm, thumb, thumb + reach * 0.13 + front * 0.03], (0.022, 0.018, 0.003), "claw", "hard")
    if not plain:
        trophies(c, p)
    return c


def hunter_moves(name, t):
    """The pose of the horned one at `t` 0..1 of a movement."""
    b = HORNED
    upright = [(0, 0.8, -0.6), (0, 0.8, -0.6)]

    def idle(breath):
        return b.pose((0, 0.925 - 0.006 * breath, -0.1), (0, 2), (4, 2 - 3.5 * breath), (0, -2 + 2 * breath),
                      foot=[(-0.22, 0.055, 0.13), (0.24, 0.055, -0.09)], sole=[(-6, 0), (10, 0)], shank=upright,
                      hand=[("chest", -0.42, -0.41 + 0.02 * breath, 0.13), ("chest", 0.42, -0.4 + 0.02 * breath, 0.07)], reach=[(0.1, -0.8, 0.6), (-0.1, -0.8, 0.6)])
    if name == "idle":
        return idle(t)
    if name == "walk":
        feet, shanks, soles, hands, reach = [], [], [], [], []
        for j, s in enumerate(SIDES):
            z, y, k = stride(t + 0.5 * j, 0.38, 0.4, -0.5, 0.3)
            if k < 1:
                a, toes = 40 - 62 * k, 40 * max(0.0, (k - 0.65) / 0.35)
            else:
                k -= 1
                a = -22 - 40 * sin(min(1, k / 0.35) * pi / 2) if k < 0.35 else -62 + 104 * smooth((k - 0.35) / 0.6)
                toes = 40 + 40 * sin(min(1, k / 0.3) * pi / 2) if k < 0.3 else 80 - 95 * smooth((k - 0.3) / 0.6)
            feet.append((s * 0.17, 0.055 + y, z - 0.03))
            shanks.append((0, cos(radians(a)), -sin(radians(a))))
            soles.append((0, toes))
            w = -cos(2 * pi * (t + 0.5 * j))
            hands.append(("chest", s * (0.4 - 0.05 * w), -0.36 + 0.1 * abs(w), 0.1 + 0.27 * w))
            reach.append((-s * 0.15, -0.72 + 0.3 * w, 0.62 + 0.2 * w))
        w, up = cos(2 * pi * t), -cos(4 * pi * (t - 0.17))
        return b.pose((0, 0.915 + 0.032 * up, -0.07), (9 * w, 10, -4 * sin(2 * pi * t)), (-11 * w, 13 - 2 * up, 3 * sin(2 * pi * t)), (-2 * w, 1 + 2 * up),
                      foot=feet, sole=soles, shank=shanks, hand=hands, reach=reach)
    crouch = b.pose((0, 0.82, -0.12), (0, 12), (0, 22), (0, -10), foot=[(-0.24, 0.055, 0.2), (0.25, 0.055, -0.2)], sole=[(-8, 0), (12, 0)], shank=upright,
                    hand=[("chest", -0.5, -0.3, -0.2), ("chest", 0.5, -0.3, -0.2)], reach=[(-0.3, -0.7, -0.2), (0.3, -0.7, -0.2)], gape=0.4)
    raised = b.pose((0, 0.9, -0.2), (0, -6), (0, -17), (0, -14), foot=[(-0.25, 0.055, 0.2), (0.26, 0.055, -0.24)], sole=[(-10, 0), (14, 0)], shank=upright,
                    hand=[("chest", -0.42, 0.5, 0.12), ("chest", 0.42, 0.5, 0.12)], reach=[(0.22, 0.74, 0.6), (-0.22, 0.74, 0.6)],
                    elbow=[("chest", -1, 0.1, -0.35), ("chest", 1, 0.1, -0.35)], gape=1.0)
    if name == "wind":
        return keyed([(0.0, idle(0)), (0.33, crouch), (0.66, blend(crouch, raised, 0.7)), (1.0, raised)], t)
    swing = b.pose((0, 0.84, 0.08), (0, 10), (-14, 16, 6), (0, -6), foot=[(-0.24, 0.055, 0.42), (0.25, 0.055, -0.3)], sole=[(-6, 0), (10, 8)], shank=[(0, 0.8, -0.6), (0, 0.95, -0.3)],
                   hand=[("chest", -0.24, 0.0, 0.52), ("chest", 0.3, 0.22, 0.46)], reach=[(0.42, -0.35, 0.8), (-0.3, 0.25, 0.9)],
                   elbow=[("chest", -1, 0.0, -0.2), ("chest", 1, 0.1, -0.2)], gape=1.0)
    struck = b.pose((0, 0.76, 0.14), (0, 20), (12, 36, -5), (0, -8), foot=[(-0.24, 0.055, 0.46), (0.25, 0.07, -0.42)], sole=[(-6, 0), (10, 26)], shank=[(0, 0.75, -0.65), (0, 1, 0.05)],
                    hand=[("chest", 0.06, -0.36, 0.42), ("chest", -0.04, -0.2, 0.5)], reach=[(0.5, -0.72, 0.42), (-0.55, -0.6, 0.55)],
                    elbow=[("chest", -1, 0.0, 0.1), ("chest", 1, 0.1, 0.1)], gape=0.7)
    if name == "strike":
        return keyed([(0.0, swing), (0.5, struck), (1.0, blend(struck, idle(0), 0.5))], t)
    hurt = b.pose((-0.03, 0.86, -0.2), (12, -8, -4), (30, -20, -9), (24, -30, -12), foot=[(-0.24, 0.055, 0.1), (0.27, 0.055, -0.36)], sole=[(-8, 0), (24, 0)], shank=upright,
                  hand=[("chest", -0.5, 0.06, 0.16), ("chest", 0.3, -0.2, 0.3)], reach=[(-0.7, 0.5, 0.35), (-0.5, 0.5, 0.5)],
                  elbow=[("chest", -0.4, -0.9, -0.2), ("chest", 1, -0.4, -0.2)], gape=1.0)
    bent = b.pose((0.03, 0.8, -0.16), (-10, 10, 4), (-26, 30, 7), (-30, 6, 10), foot=[(-0.26, 0.055, -0.28), (0.24, 0.055, 0.16)], sole=[(-20, 0), (8, 0)], shank=upright,
                  hand=[("chest", -0.1, -0.3, 0.3), ("chest", 0.56, -0.1, 0.0)], reach=[(0.8, -0.1, 0.3), (0.7, -0.4, 0.3)], gape=0.8)
    if name == "pain":
        return hurt if t < 0.5 else bent
    if name == "death":  # thrown back, it turns and comes down on its back, its head to the left
        limp = lambda f: b.pose((0.44 * f, 0.13, 0.0), (80, -87, 0, -8), (78, -86, 0, -14), (12, -14, 78),  # noqa: E731
                                foot=[("hips", -0.2, -0.74, 0.03 + 0.25 * (1 - f)), ("hips", 0.26, -0.44, 0.06 + 0.25 * (1 - f))], sole=[("hips", -20, 60), ("hips", 40, 50)],
                                shank=[("hips", 0.1, 0.8, -0.3), ("hips", 0.2, 0.7, -0.5)], knee=[("hips", -0.7, 0.1, 0.7), ("hips", 0.4, 0.1, 1)],
                                hand=[("chest", -0.5, -0.1, 0.09 + 0.12 * (1 - f)), ("chest", 0.5, 0.3, -0.05 + 0.3 * (1 - f))],
                                reach=[("chest", -0.75, -0.6, 0.0), ("chest", 0.5, 0.8, 0.05)], elbow=[("chest", -0.3, 1, 0.1), ("chest", 0.3, -1, 0.1)],
                                flat=[("chest", 0, 0, 1), ("chest", 0, 0, 1)], gape=0.9, fire=0.0, spine=-26, neck=-30)
        fall = b.pose((0.12, 0.52, -0.16), (46, -46, 0, 4), (50, -58, 0, 8), (40, -46, 10), foot=[(-0.12, 0.075, 0.24), (0.36, 0.06, 0.08)], sole=[(20, -14), (30, 0)], shank=upright,
                      hand=[("chest", -0.52, 0.1, 0.26), ("chest", 0.5, 0.2, 0.22)], reach=[("chest", -0.6, 0.5, 0.5), ("chest", 0.5, 0.7, 0.4)], gape=1.0, fire=0.5)
        back = b.pose((0.0, 0.8, -0.24), (22, -18), (32, -34, -6), (26, -40, -8), foot=[(-0.2, 0.055, 0.16), (0.3, 0.055, -0.1)], sole=[(4, 0), (24, 0)], shank=upright,
                      hand=[("chest", -0.56, 0.12, 0.22), ("chest", 0.54, 0.0, 0.2)], reach=[(-0.6, 0.6, 0.5), (0.6, 0.5, 0.5)], gape=1.0)
        hit = b.pose((0.36, 0.17, 0.0), (72, -82, 0, 8), (72, -84, 0, 10), (26, -34, 44), foot=[("hips", -0.22, -0.68, 0.3), ("hips", 0.24, -0.44, 0.4)], sole=[("hips", -10, 40), ("hips", 20, 40)],
                     shank=[("hips", 0.1, 0.8, -0.3), ("hips", 0.2, 0.7, -0.5)], knee=[("hips", -0.4, 0.2, 1), ("hips", 0.4, 0.2, 1)],
                     hand=[("chest", -0.52, 0.2, 0.2), ("chest", 0.5, 0.0, 0.26)], reach=[("chest", -0.7, 0.4, 0.5), ("chest", 0.4, 0.2, 0.8)], flat=[("chest", 0, 0, 1), ("chest", 0, 0, 1)], gape=1.0, fire=0.2, spine=-22, neck=-20)
        for q in (hurt, back, fall):
            q["flat"] = [V((0, 0.4, 1.0))] * 2
        return keyed([(0.0, hurt), (0.2, back), (0.5, fall), (0.72, hit), (0.86, limp(0.8)), (1.0, limp(1.0))], t)
    # it sinks to its knees, then over on its side
    sink = b.pose((0.02, 0.62, -0.1), (-6, 6), (-16, 26, 4), (-20, 26, 8), foot=[(-0.24, 0.055, -0.22), (0.24, 0.055, 0.1)], sole=[(-10, 20), (8, 0)], shank=[(0, 0.7, -0.7), (0, 0.8, -0.6)],
                  hand=[("chest", -0.12, -0.32, 0.28), ("chest", 0.44, -0.34, 0.08)], reach=[(0.8, -0.1, 0.3), (0.3, -0.9, 0.2)], flat=[(0, 0.4, 1.0)] * 2, gape=0.6)
    kneel = b.pose((0.02, 0.44, -0.12), (0, 4), (-8, 12, 6), (-14, 34, 12), foot=[(-0.2, 0.07, -0.42), (0.2, 0.07, -0.4)], sole=[(0, 80), (0, 80)], shank=[(0, 0.42, 0.9), (0, 0.42, 0.9)],
                   knee=[(-0.3, -0.4, 1), (0.3, -0.4, 1)], hand=[("chest", -0.36, -0.42, 0.04), ("chest", 0.38, -0.42, 0.06)], reach=[(0.05, -1, 0.15), (-0.05, -1, 0.15)], flat=[(0, 0.4, 1.0)] * 2, gape=0.5, fire=0.7)
    tip = b.pose((0.08, 0.34, -0.06), (-6, 6, 34), (-10, 6, 50), (-10, 14, 58), foot=[(-0.02, 0.07, -0.4), (0.4, 0.09, -0.3)], sole=[(0, 80), (0, 70)], shank=[(0, 0.42, 0.9), (0.1, 0.42, 0.9)],
                 knee=[(-0.3, -0.4, 1), (0.3, -0.2, 1)], hand=[("chest", -0.44, 0.16, 0.24), ("chest", 0.34, -0.2, 0.34)], reach=[("chest", -0.6, 0.6, 0.3), ("chest", -0.2, -0.7, 0.6)], flat=[(0, 0.6, 0.8)] * 2, gape=0.7, fire=0.4)
    lies = lambda f: b.pose((0.2 + 0.22 * f, 0.17 + 0.05 * (1 - f), 0.0), (4, -12, 82), (0, -18, 88), (10, -14, 98 - 8 * (1 - f)),  # noqa: E731
                            foot=[("hips", -0.06, -0.6, 0.3), ("hips", 0.06 + 0.12 * (1 - f), -0.76, 0.02)], sole=[("hips", 0, 50), ("hips", 0, 80)], shank=[("hips", 0, 0.75, -0.5), ("hips", 0, 0.85, -0.3)],
                            knee=[("hips", 0, 0.1, 1), ("hips", -0.2, 0.1, 1)], hand=[("chest", -0.14, 0.42, 0.26), ("chest", -0.06 + 0.2 * (1 - f), -0.2, 0.42)],
                            reach=[("chest", 0.0, 0.8, 0.55), ("chest", -0.3, -0.45, 0.8)], elbow=[("chest", -0.3, -0.2, 1), ("chest", 0.6, -0.4, 0.4)], flat=[("chest", 1, 0, 0), ("chest", 1, 0, 0)], gape=0.8, fire=0.0)
    bent["flat"] = [V((0, 0.4, 1.0))] * 2
    return keyed([(0.0, bent), (0.22, sink), (0.45, kneel), (0.66, tip), (0.84, lies(0.8)), (1.0, lies(1.0))], t)


# ---------- the tank ----------

TANK = Body(hips=(0, 0.94, -0.04), chest=(0, 1.44, 0.19), head=(0, 1.65, 0.58), hip=(0.22, 0.88, -0.05), knee=(0.34, 0.5, 0.13), ankle=(0.34, 0.17, -0.02),
            shoulder=(0.56, 1.68, 0.13), elbow=(0.88, 1.2, 0.08), wrist=(0.8, 0.72, 0.36))


def brute(p):
    """Hunched under its own shoulders, black armour grown to its shape; a furnace burns in its chest."""
    c = Clay({"plate": "060709 101216 1b1e24 2a2e36 3e444e 5a626d 848d96", "trim": "140c07 2c1c0e 4c3218 704d26 986f3a bf9858",
              "hide": "0a0606 170d0c 281715 3b2420 52352d 6d4b3f", "dark": "040405 0a0a0c 131316 1f1f24 303037",
              "fire": ember("4a0c02 8a2004 c8440a f07616 ffb044", p["fire"])})
    c.feel = {"plate": ("metal", 0.08), "trim": ("metal", 0.1), "hide": ("hide", 0.2)}
    b = TANK
    low, high = b.pelvis(p), b.trunk(p)
    for j, s in enumerate(SIDES):
        leg = b.leg(p, j)
        hip, knee, ankle = leg[0]
        with bone(c, 0, leg):
            strands(c, hip, knee, 0.2, 0.13, "hide", 4, 1.1, 45)
            mid = (hip + knee) / 2
            c.plate(mid + (s * 0.02, 0.0, 0.0), (0.205, 0.24, 0.215), "plate", (s * 0.35, 0.0, -1), 62, thick=0.016, cuts=[((0, 1, 0), 0.1), ((0, -1, 0), 0.12)])
            for dy, wide in ((0.06, 0.215), (-0.05, 0.2)):  # two plates on the thigh
                c.plate(mid + (s * 0.02, dy, 0.02), (wide, 0.2, wide), "plate", (s * 0.75, 0.0, 0.8), 66, cuts=[((0, -1, 0), 0.09)], thick=0.016)
            c.plate(knee + (0, 0.01, 0.0), (0.15, 0.14, 0.16), "plate", (s * 0.15, 0.1, 1), 62, thick=0.018)
            c.limb(knee + (0, 0.02, 0.14), knee + (s * 0.01, 0.1, 0.25), 0.04, 0.008, "trim", "hard")
        with bone(c, 1, leg):
            strands(c, knee, ankle, 0.13, 0.1, "hide", 3, 1.15)
            shin = (knee + ankle) / 2 + (0, -0.03, 0)
            c.plate(shin, (0.155, 0.21, 0.165), "plate", (s * 0.25, 0.0, 1), 98, thick=0.018, cuts=[((0, 1, 0), 0.14), ((0, -1, 0), 0.14)])
            c.plate(shin, (0.17, 0.225, 0.18), "trim", (s * 0.25, 0.0, 1), 98, thick=0.014, cuts=[((0, 1, 0), -0.105), ((0, -1, 0), 0.145)])
        with c.put(p["sole"][j], leg[1][2]):
            foot = V((0, -0.09, 0.07))
            c.ball(foot + (0, 0.02, 0), (0.155, 0.1, 0.22), "plate", "hard")
            for x in (-0.095, 0.0, 0.095):
                c.limb(foot + (x, -0.02, 0.14), foot + (x * 1.25, -0.045, 0.27), 0.055, 0.03, "plate", "hard")
                c.limb(foot + (x * 1.25, -0.04, 0.25), foot + (x * 1.35, -0.07, 0.34), 0.03, 0.008, "trim", "hard")
    hips, belly, chest = b.hips0, V((0, 1.15, 0.07)), b.chest0
    with c.put(*low):
        c.ball(hips, (0.32, 0.2, 0.25), "hide")
        for a in (-52, 0, 52):  # plates that hang from the belt
            way = V((sin(radians(a)), 0, cos(radians(a))))
            c.plate(hips + (0, -0.06, 0.02), (0.36, 0.42, 0.31), "plate", way + (0, -0.28, 0), 31 if a else 27, thick=0.016, cuts=[((0, 1, 0), 0.05)])
            c.plate(hips + (0, -0.06, 0.02), (0.365, 0.425, 0.315), "trim", way + (0, -0.28, 0), 31 if a else 27, hole=25 if a else 21, thick=0.014, cuts=[((0, 1, 0), 0.05)])
        for a in (130, 180, 230):  # and behind
            way = V((sin(radians(a)), 0, cos(radians(a))))
            c.plate(hips + (0, -0.04, 0.0), (0.37, 0.42, 0.33), "plate", way + (0, -0.24, 0), 30, thick=0.016, cuts=[((0, 1, 0), 0.07)])
            c.plate(hips + (0, -0.04, 0.0), (0.375, 0.425, 0.335), "trim", way + (0, -0.24, 0), 30, hole=25, thick=0.014, cuts=[((0, 1, 0), 0.07)])
    with c.put(*between(low, high)):
        c.ball(belly, (0.36, 0.27, 0.3), "hide")
        for i in range(3):  # bands round the belly, one over the other
            y, w = -0.13 + i * 0.095, 0.375 + i * 0.012
            c.plate(belly + (0, y, 0.0), (w, 0.2, w - 0.05), "plate", (0, 0, 1), 82, thick=0.016, cuts=[((0, 1, 0), 0.052), ((0, -1, 0), 0.052)])
            both(lambda s: c.ball(on_ball(belly + (0, y, 0), (w, 0.2, w - 0.05), s * 60, 0.0, 0.012), 0.017, "trim", "hard"))
    with c.put(*high):
        c.ball(chest, (0.5, 0.33, 0.33), "hide")
        c.ball(chest + (0, 0.2, -0.26), (0.44, 0.27, 0.28), "hide")
        # the furnace: a ring of iron, curved bars, fire behind them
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
        for s in SIDES:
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
        for s in SIDES:  # chimneys
            a, e = chest + (s * 0.19, 0.3, -0.36), chest + (s * 0.27, 0.7, -0.52)
            c.tube(a, e, 0.07, "dark", inner=0.045)
            c.ball(e - (e - a) * 0.1, 0.05, "fire", "hard")
            for t in (0.3, 0.62, 0.97):
                q = a + (e - a) * t
                c.tube(q - (e - a) * 0.04, q + (e - a) * 0.03, 0.083, "trim" if t > 0.9 else "plate", inner=0.05)
        c.ball(chest + (0, 0.17, 0.22), (0.16, 0.13, 0.18), "hide")
    # the head sits low between the shoulders
    with c.put(*b.skull(p)):
        head = b.head0
        c.ball(head, (0.115, 0.125, 0.13), "dark", "hard")
        c.plate(head + (0, 0.01, 0), (0.13, 0.145, 0.15), "plate", (0, 1, -0.1), 80, thick=0.016)
        c.plate(head + (0, 0.012, 0), (0.137, 0.154, 0.161), "trim", (0, 1, -0.1), 80, hole=71, thick=0.012)
        c.limb(head + (0, 0.145, -0.1), head + (0, 0.085, 0.15), 0.026, 0.02, "plate", "hard")
        down = -0.045 * p["gape"]  # the jaw, fire behind its grating
        c.box(head + (0, -0.09 + down, 0.075), (0.088, 0.05, 0.09), "plate", edge=0.022)
        c.box(head + (0, -0.078 + down * 0.5, 0.165), (0.066, 0.026 - down * 0.5, 0.02), "fire", "paint", edge=0.004)
        for x in (-0.05, -0.0167, 0.0167, 0.05):
            c.limb(head + (x, -0.045, 0.168), head + (x, -0.112 + down, 0.166), 0.0085, 0.0085, "dark", "hard")
        for s in SIDES:
            c.ball(head + (s * 0.053, 0.002, 0.125), (0.04, 0.02, 0.028), "fire", "hard", turn("z", s * 20))
            chain(c, [head + (s * 0.13, 0.03, 0.02), head + (s * 0.122, -0.05, 0.075), head + (s * 0.095, -0.1, 0.14)], (0.03, 0.028, 0.022), "plate", "hard")
            chain(c, [head + (s * 0.095, -0.115 + down, 0.13), head + (s * 0.118, -0.09 + down, 0.2), head + (s * 0.108, -0.02 + down, 0.235)], (0.02, 0.016, 0.004), "trim", "hard")  # tusks
    # the shoulders: three plates one over the other; arms like pillars, iron fists
    for j, s in enumerate(SIDES):
        arm = b.arm(p, j)
        shoulder, elbow, fist = arm[0]
        with c.put(*high):
            c.ball(shoulder, 0.24, "hide")
        with bone(c, 0, arm):
            follows = c.place
            strands(c, shoulder, elbow, 0.19, 0.13, "hide", 4, 1.15, 45)
        pad = slerp(high[0], follows[0], 0.35)  # the plates are lifted by the arm
        with c.put(pad, arm[1][0] - pad @ shoulder):
            for i, (d, y, r) in enumerate(((0.1, -0.13, 0.27), (0.05, -0.03, 0.3), (-0.02, 0.05, 0.33))):
                m, way = shoulder + (s * d, y, 0), (s * (0.95 - i * 0.12), 0.35 + i * 0.35, 0.12)
                c.plate(m, (r, r * 0.86, r * 1.06), "plate", way, 72, thick=0.022)
                c.plate(m, (r + 0.008, r * 0.86 + 0.008, r * 1.06 + 0.008), "trim", way, 72, hole=66, thick=0.02)
            for a in (-50, 0, 50):  # spikes on the uppermost
                n = unit((s * 0.5, 0.86, sin(radians(a)) * 0.9))
                q = shoulder + (-s * 0.02, 0.05, 0) + n * (0.33, 0.285, 0.35)
                c.limb(q, q + n * 0.12, 0.034, 0.006, "trim", "hard")
        with bone(c, 1, arm):
            strands(c, elbow, fist, 0.13, 0.11, "hide", 3, 1.2)
            u = unit(fist - elbow)
            m = elbow + (fist - elbow) * 0.48
            out = V((s, 0.1, 0.35)) - u * (V((s, 0.1, 0.35)) @ u)
            c.plate(m, (0.2, 0.29, 0.21), "plate", out, 112, thick=0.022, cuts=[(u, 0.17), (-u, 0.17)])
            c.plate(m, (0.21, 0.3, 0.22), "trim", out, 112, thick=0.02, cuts=[(u, 0.175), (-u, -0.135)])
            c.plate(m, (0.21, 0.3, 0.22), "trim", out, 112, thick=0.02, cuts=[(u, -0.135), (-u, 0.175)])
            c.ball(elbow + (s * 0.05, 0.0, -0.05), 0.13, "plate", "hard")
            out = unit(out)
            side = unit(np.cross(u, out))
            c.ball(fist, (0.155, 0.15, 0.165), "plate", "hard")
            c.plate(fist, (0.175, 0.17, 0.185), "plate", out - u * 0.3, 78, thick=0.02)
            for x in (-0.115, -0.04, 0.04, 0.115):  # the fingers curl under
                a = fist + side * x + u * 0.1 + out * 0.09
                chain(c, [a, a + u * 0.1 - out * 0.05, a + u * 0.09 - out * 0.17], (0.047, 0.043, 0.036), "plate", "hard")
                c.ball(a + out * 0.03, 0.032, "trim", "hard")
            c.limb(fist + side * 0.14 - out * 0.05, fist + side * 0.13 + u * 0.13 - out * 0.11, 0.045, 0.038, "plate", "hard")
    finery.brute(c, p)
    return c


def brute_moves(name, t):
    b = TANK

    def idle(breath):
        return b.pose((0, 0.92 - 0.006 * breath, -0.04), (0, 0), (3, 2 - 3 * breath), (0, 1.5 * breath), foot=[(-0.35, 0.17, 0.1), (0.36, 0.17, -0.1)], sole=[(-10, 0), (12, 0)],
                      hand=[("chest", -0.82, -0.7 + 0.02 * breath, 0.2), ("chest", 0.82, -0.7 + 0.02 * breath, 0.12)])
    if name == "idle":
        return idle(t)
    if name == "walk":
        feet, soles, hands = [], [], []
        for j, s in enumerate(SIDES):
            z, y, k = stride(t + 0.5 * j, 0.6, 0.36, -0.4, 0.14)
            toes = -14 * (1 - k / 0.2) if k < 0.2 else 26 * max(0, (k - 0.7) / 0.3) if k < 1 else 26 - 40 * smooth(k - 1)
            feet.append((s * 0.31, 0.17 + y + (0.05 * max(0, (k - 0.7) / 0.3) if k < 1 else 0.05 * (2 - k)), z))
            soles.append((-s * 6, toes))
            w = -cos(2 * pi * (t + 0.5 * j))
            hands.append(("chest", s * (0.8 - 0.05 * w), -0.68 + 0.07 * abs(w), 0.17 + 0.26 * w))
        w, o, up = cos(2 * pi * t), sin(2 * pi * t), -cos(4 * pi * (t - 0.05))
        return b.pose((-0.06 * o, 0.905 + 0.025 * up, -0.03), (9 * w, 3, -4 * o), (-12 * w, 6 - 2 * up, 6 * o), (-3 * w, 2, 2 * o), foot=feet, sole=soles, hand=hands)
    crouch = b.pose((0, 0.82, -0.08), (0, 6), (0, 16), (0, -8), foot=[(-0.4, 0.17, 0.16), (0.4, 0.17, -0.16)], sole=[(-14, 0), (14, 0)],
                    hand=[("chest", -0.92, -0.5, -0.12), ("chest", 0.92, -0.5, -0.12)], gape=0.3)
    raised = b.pose((0, 0.9, -0.14), (0, -5), (0, -14), (0, -8), foot=[(-0.4, 0.17, 0.18), (0.4, 0.17, -0.2)], sole=[(-14, 0), (14, 0)],
                    hand=[("chest", -0.5, 0.92, 0.12), ("chest", 0.5, 0.92, 0.12)], elbow=[("chest", -1, 0.1, -0.2), ("chest", 1, 0.1, -0.2)], gape=1.0)
    if name == "wind":
        return keyed([(0.0, idle(0)), (0.33, crouch), (0.66, blend(crouch, raised, 0.7)), (1.0, raised)], t)
    swing = b.pose((0, 0.84, 0.06), (0, 8), (0, 14), (0, -6), foot=[(-0.4, 0.17, 0.34), (0.4, 0.17, -0.22)], sole=[(-14, 0), (14, 0)],
                   hand=[("chest", -0.34, 0.36, 0.76), ("chest", 0.34, 0.36, 0.76)], elbow=[("chest", -1, 0, 0.2), ("chest", 1, 0, 0.2)], gape=1.0)
    struck = b.pose((0, 0.74, 0.12), (0, 16), (0, 32), (0, -14), foot=[(-0.42, 0.17, 0.36), (0.42, 0.18, -0.34)], sole=[(-14, 0), (14, 14)],
                    hand=[("chest", -0.3, -0.42, 0.74), ("chest", 0.3, -0.42, 0.74)], elbow=[("chest", -1, 0, 0.2), ("chest", 1, 0, 0.2)], gape=0.8)
    if name == "strike":
        return keyed([(0.0, swing), (0.5, struck), (1.0, blend(struck, idle(0), 0.45))], t)
    hurt = b.pose((-0.04, 0.87, -0.14), (8, -6, -3), (18, -14, -6), (14, -16, -8), foot=[(-0.36, 0.17, 0.1), (0.4, 0.17, -0.3)], sole=[(-10, 0), (20, 0)],
                  hand=[("chest", -0.98, -0.3, 0.1), ("chest", 0.72, -0.34, 0.42)], gape=1.0)
    bent = b.pose((0.04, 0.82, -0.1), (-8, 8, 3), (-20, 20, 6), (-20, 4, 8), foot=[(-0.4, 0.17, -0.24), (0.36, 0.17, 0.12)], sole=[(-20, 0), (8, 0)],
                  hand=[("chest", -0.42, -0.3, 0.5), ("chest", 0.96, -0.4, 0.0)], gape=0.7)
    if name == "pain":
        return hurt if t < 0.5 else bent
    if name == "death":  # over backwards like a tree, its head to the left
        back = b.pose((-0.02, 0.86, -0.24), (22, -18), (30, -26, -6), (24, -30, -8), foot=[(-0.3, 0.17, 0.12), (0.42, 0.17, -0.1)], sole=[(4, -4), (26, 0)],
                      hand=[("chest", -1.0, 0.0, 0.24), ("chest", 0.98, 0.0, 0.3)], gape=1.0, fire=0.9)
        fall = b.pose((0.16, 0.62, -0.2), (48, -48, 0, 4), (52, -56, 0, 6), (40, -44, 10), foot=[(-0.08, 0.18, 0.36), (0.52, 0.17, 0.1)], sole=[(24, -24), (40, 0)],
                      hand=[("chest", -0.94, 0.3, 0.36), ("chest", 0.9, 0.36, 0.4)], gape=1.0, fire=0.7)
        hit = b.pose((0.42, 0.36, 0.0), (74, -84, 0, -8), (74, -86, 0, -14), (24, -34, 44), foot=[("hips", -0.36, -0.62, 0.34), ("hips", 0.34, -0.5, 0.42)], sole=[("hips", 0, 20), ("hips", 0, 20)],
                     knee=[("hips", -0.3, 0, 1), ("hips", 0.3, 0, 1)], hand=[("chest", -0.98, 0.1, 0.02), ("chest", 0.94, 0.2, 0.1)], elbow=[("chest", -0.3, 0.6, 0.6), ("chest", 0.3, 0.6, 0.6)], gape=1.0, fire=0.45)
        lies = lambda f: b.pose((0.5, 0.33 + 0.03 * (1 - f), 0.0), (80, -87, 0, -5), (80, -88, 0, -9), (8, -12, 68),  # noqa: E731
                                foot=[("hips", -0.34, -0.74, 0.12 + 0.2 * (1 - f)), ("hips", 0.36, -0.46, 0.06 + 0.2 * (1 - f))], sole=[("hips", -20, 40), ("hips", 20, 30)],
                                knee=[("hips", -0.8, 0, 0.6), ("hips", 0.3, 0, 1)], hand=[("chest", -0.92, -0.34, 0.12 + 0.2 * (1 - f)), ("chest", 0.9, -0.1, -0.5 + 0.2 * (1 - f))],
                                elbow=[("chest", -0.3, 0.8, 0.3), ("chest", 0.3, 0.8, 0.3)], gape=0.9, fire=0.15 if f == 1 else 0.3, neck=-24)
        return keyed([(0.0, hurt), (0.22, back), (0.5, fall), (0.72, hit), (0.86, lies(0.6)), (1.0, lies(1.0))], t)
    # it sinks to its knees and drops on its face: the back with its chimneys is seen
    sink = b.pose((0.0, 0.72, -0.06), (-4, 6), (-12, 22, 4), (-14, 16, 6), foot=[(-0.38, 0.17, -0.2), (0.36, 0.17, 0.14)], sole=[(-10, 16), (10, 0)],
                  hand=[("chest", -0.5, -0.42, 0.44), ("chest", 0.88, -0.56, 0.1)], gape=0.7, fire=0.9)
    kneel = b.pose((0.0, 0.52, -0.08), (-6, 2), (-14, 10, 3), (-18, 28, 6), foot=[(-0.34, 0.12, -0.42), (0.34, 0.12, -0.4)], sole=[(0, 74), (0, 74)], knee=[(-0.3, -0.5, 1), (0.3, -0.5, 1)],
                   hand=[("chest", -0.8, -0.72, 0.06), ("chest", 0.8, -0.72, 0.08)], gape=0.5, fire=0.7)
    tip = b.pose((0.04, 0.5, -0.04), (-30, 34), (-40, 46), (-44, 40), foot=[(0.02, 0.12, -0.52), (0.5, 0.12, -0.3)], sole=[(-30, 80), (-30, 80)], knee=[(-0.6, -0.5, 1), (0.1, -0.5, 1)],
                 hand=[("chest", -0.76, -0.1, 0.56), ("chest", 0.76, -0.1, 0.56)], gape=0.7, fire=0.5)
    down = lambda f: b.pose((0.38, 0.3 + 0.04 * (1 - f), -0.16), (-62, 82), (-64, 84, 0, 4), (-60, 60, 4),  # noqa: E731
                            foot=[("hips", -0.3, -0.7, -0.05), ("hips", 0.34, -0.66, 0.05)], sole=[("hips", -10, 70), ("hips", 10, 70)], knee=[("hips", -0.6, 0, 1), ("hips", 0.6, 0, 1)],
                            hand=[("chest", -0.8, 0.5, 0.16), ("chest", 0.9, -0.3, 0.2)], elbow=[("chest", -1, 0, -0.3), ("chest", 1, 0.4, -0.3)], gape=0.8, fire=0.15 if f == 1 else 0.3, spine=-12, neck=-20)
    return keyed([(0.0, bent), (0.22, sink), (0.45, kneel), (0.66, tip), (0.84, down(0.5)), (1.0, down(1.0))], t)


# ---------- the spider ----------

THORAX, WAIST, NAPE = V((0, 0.33, 0.08)), V((0, 0.33, -0.05)), V((0, 0.35, 0.22))
LEGS = [(n, s, angle, long) for n, (angle, long) in enumerate(((28, 1.06), (66, 0.97), (112, 0.95), (150, 1.1))) for s in SIDES]


def crawler_frames(p):
    """The forepart, the belly that hangs behind it, the head."""
    r = rot(*p["turn"])
    fore = (r, p["body"] - r @ THORAX)
    r = rot(*p["belly"])
    hind = (r, at(fore, WAIST) - r @ WAIST)
    r = rot(*p["head"])
    return fore, hind, (r, at(fore, NAPE) - r @ NAPE)


def crawler_root(fore, n, s):
    return at(fore, THORAX + (s * 0.13, -0.02, 0.13 - n * 0.09))


def crawler(p):
    """Eight legs, a black shell; its belly is a lantern behind dark ribs."""
    c = Clay({"shell": "050506 0d0e10 191b1e 292d30 40474a 616b6c 939d98", "leg": "060505 100e0e 1e1a19 322b28 4b413b 6b5f55 978878",
              "flesh": "140607 2c0d0e 4c1b18 6e2f25 8f4b38", "fang": "120d0b 382a20 6b543c 9f8460 d0ba92 f2e6c8",
              "eye": ember("7a1402 d04808 f88418 ffbe50", p["fire"]), "belly": ember("3c0c02 7c2204 bc4808 ea7a14 ffb23c", p["fire"])})
    c.feel = {"shell": ("shell", 0.14), "leg": ("hide", 0.14), "flesh": ("sinew", 0.16)}
    fore, hind, skull = crawler_frames(p)
    thorax, belly = THORAX, V((0, 0.55, -0.29))
    # the belly: fire inside, ribs of shell outside, a ridge of plates on top
    with c.put(*hind):
        k = p["swell"]
        c.ball(belly, V((0.215, 0.19, 0.28)) * k, "belly", "hard")
        for i in range(7):
            z = -0.268 + i * 0.079
            r = (1 - (z / 0.312) ** 2) ** 0.5
            for s in SIDES:
                way = [belly + (sin(radians(a)) * 0.235 * r * s, cos(radians(a)) * 0.21 * r, z + 0.03 * sin(radians(a))) for a in (4, 34, 64, 94, 124, 150)]
                chain(c, way, (0.032, 0.028, 0.022, 0.017, 0.013, 0.008), "shell", "hard")
            top = belly + (0, 0.2 * r + 0.005, z)
            c.limb(top, top + (0, 0.05 + 0.035 * r, -0.055), 0.03, 0.005, "shell", "hard")
        for y, wide, r in ((0.86, 36, 0.022), (0.5, 40, 0.025), (0.12, 38, 0.022), (-0.2, 30, 0.018)):  # bands across its front
            way = [on_ball(belly + (0, 0, 0.0), (0.222, 0.2, 0.288), a, y - 0.12 * (a / 70) ** 2) for a in np.linspace(-wide, wide, 7)]
            chain(c, way, (r * 0.55, r * 0.85, r, r * 1.05, r, r * 0.85, r * 0.55), "shell", "hard")
        c.ball(belly + (0, -0.02, -0.29), (0.07, 0.06, 0.06), "shell", "hard")
        both(lambda s: c.limb(belly + (s * 0.03, -0.05, -0.3), belly + (s * 0.05, -0.1, -0.38), 0.022, 0.006, "shell", "hard"))
    c.limb(at(fore, thorax + (0, 0.02, -0.12)), at(hind, belly + (0, -0.06, 0.2)), 0.055, 0.05, "flesh")
    # the forepart: a cracked shield
    with c.put(*fore):
        c.ball(thorax, (0.155, 0.095, 0.19), "flesh")
        c.plate(thorax + (0, -0.01, 0), (0.19, 0.14, 0.23), "shell", (0, 1, 0.1), 84, thick=0.018)
        for a in (-62, -22, 22, 62):
            n = V((sin(radians(a)), 0.75, -cos(radians(a)) * 0.6))
            q = thorax + unit(n) * (0.18, 0.14, 0.2)
            c.limb(q, q + n * 0.07, 0.026, 0.005, "shell", "hard")
        chain(c, [thorax + (0, 0.13, -0.1), thorax + (0, 0.145, 0.03), thorax + (0, 0.11, 0.17)], (0.022, 0.026, 0.02), "shell", "hard")
        for x in (-0.05, 0.05):  # its underside, seen when it lies on its back
            chain(c, [thorax + (x, -0.085, -0.12), thorax + (x * 0.8, -0.1, 0.0), thorax + (x, -0.085, 0.12)], (0.03, 0.036, 0.028), "shell", "hard")
    # the head: a wedge with eight eyes
    with c.put(*skull):
        head = thorax + (0, 0.02, 0.23)
        c.ball(head, (0.115, 0.085, 0.095), "shell", "hard")
        c.plate(head + (0, 0.01, -0.01), (0.13, 0.105, 0.115), "shell", (0, 1, -0.1), 52, thick=0.014)
        for yaw, high, r in ((24, 0.12, 0.027), (62, 0.2, 0.018), (43, 0.72, 0.0135), (10, 0.8, 0.0125)):
            both(lambda s: c.ball(on_ball(head, (0.118, 0.088, 0.098), s * yaw, high, 0.004), r, "eye", "hard"))
        gape = 0.06 * p["gape"]
        for s in SIDES:  # the fangs and the feelers
            a = head + (s * 0.05, -0.05, 0.075)
            e = a + (s * (0.012 + gape), -0.055, 0.07)
            c.limb(a, e, 0.04, 0.034, "flesh", "hard")
            chain(c, [e, e + (s * 0.018, -0.06, 0.045), e + (-s * (0.012 - gape * 0.4), -0.125, 0.03)], (0.027, 0.021, 0.003), "fang", "hard")
            a = head + (s * 0.1, -0.05, 0.03)
            chain(c, [a, a + (s * 0.075, 0.035, 0.1), a + (s * 0.055, -0.07, 0.2), a + (s * 0.03, -0.12, 0.2)], (0.024, 0.021, 0.015, 0.006), "leg", "hard")
    # the legs: up to a high knee, down to a point
    for (n, s, _angle, _long), (_root, knee, shin, tip) in zip(LEGS, p["legs"]):
        root = crawler_root(fore, n, s)
        out = unit(tip - root)
        up = unit(knee - (root + tip) / 2)
        with c.along(axes(knee - root, V((up[2], 0.1, -up[0]))), root):
            c.ball(root, 0.05, "leg", "hard")
            chain(c, bow(root, knee, up * 0.05, 4), (0.034, 0.042, 0.038, 0.03), "leg", "hard")
        with c.along(axes(shin - knee, V((up[2], 0.1, -up[0]))), knee):
            c.ball(knee, 0.036, "shell", "hard")
            chain(c, bow(knee, shin, out * 0.02, 4), (0.032, 0.034, 0.028, 0.023), "leg", "hard")
        with c.along(axes(tip - shin, V((up[2], 0.1, -up[0]))), shin):
            c.ball(shin, 0.026, "shell", "hard")
            chain(c, [shin, (shin + tip) / 2 + out * 0.025, tip], (0.023, 0.017, 0.004), "leg", "hard")
        for i in (0.3, 0.6, 0.9):  # thorns
            q = root + (knee - root) * i + up * (0.05 * 4 * i * (1 - i) + 0.03)
            c.limb(q, q + up * 0.05 + out * 0.01, 0.011, 0.002, "shell", "hard")
            q = knee + (shin - knee) * i
            c.limb(q, q + out * 0.05 + up * 0.02, 0.01, 0.002, "shell", "hard")
    finery.crawler(c, p)
    return c


def crawler_moves(name, t):
    full = lambda a: V(tuple(a) + (0.0,) * (4 - len(a)), float)  # noqa: E731

    def pose(body, turned=(0, 0), belly=(0, 0), head=(0, 0), legs=None, gape=0.0, fire=1.0, swell=1.0):
        """`legs`: for each of the eight its three joints, made from where it is rooted; the root is kept with them."""
        p = {"body": V(body, float), "turn": full(turned), "belly": full(belly), "head": full(head), "gape": gape, "fire": fire, "swell": swell}
        fore = crawler_frames(p)[0]
        roots = [crawler_root(fore, n, s) for n, s, _a, _long in LEGS]
        p["legs"] = [np.stack([root, *legs(fore, root, n, s, V((s * sin(radians(a)), 0, cos(radians(a)))) * 0.69 * long)]) for root, (n, s, a, long) in zip(roots, LEGS)]
        return p

    def stand(root, foot, high=1.0):
        lift = max(0.0, foot[1] - 0.015)
        return root * 0.62 + foot * 0.38 + (0, 0.36 * high + lift * 0.2, 0), root * 0.16 + foot * 0.84 + (0, 0.23 * high, 0), foot

    def firm(wide=1.0, shift=(0, 0, 0), high=1.0, moved=None):
        """All legs on the ground; `moved`: further shifts of some, by (pair, side)."""
        return lambda fore, root, n, s, way: stand(root, V((0, 0.015, 0.08)) + way * (wide, 1, wide) + shift + ((moved or {}).get((n, s), (0, 0, 0))), high)

    def idle(breath):
        return pose((0, 0.325 + 0.012 * breath, 0.08), (0, 0), (0, -2 + 4 * breath), (0, 2 - 4 * breath), firm(moved={(1, 1): (0, 0, 0.06), (2, -1): (0, 0, -0.06), (0, -1): (0, 0, 0.05 * breath)}), swell=1.0 + 0.03 * breath)
    if name == "idle":
        return idle(t)
    if name == "walk":
        def going(fore, root, n, s, way):
            z, y, _k = stride(t + 0.5 * ((n + (s > 0)) % 2) + 0.05 * n, 0.58, 0.17, -0.17, 0.13)
            return stand(root, V((0, 0.015 + y, 0.08 + z)) + way)
        w = 2 * pi * t
        return pose((0.012 * sin(w), 0.335 + 0.014 * cos(2 * w), 0.08), (4 * sin(w), 2 * cos(2 * w), 3 * cos(w)), (-7 * sin(w), 3 * sin(2 * w), -4 * cos(w)), (3 * sin(w), 0), going)
    def claws(fore, root, n, s, way):
        if n == 0:
            return root + (s * 0.16, 0.26, 0.12), root + (s * 0.3, 0.6, 0.2), root + (s * 0.24, 0.93, 0.34)
        if n == 1:
            return root + (s * 0.28, 0.25, 0.1), root + (s * 0.5, 0.44, 0.18), root + (s * 0.6, 0.68, 0.3)
        return firm(1.08, (0, 0, -0.05))(fore, root, n, s, way)
    crouch = pose((0, 0.23, 0.0), (0, 8), (0, -14), (0, -10), firm(1.1), gape=0.3)
    raised = pose((0, 0.5, -0.04), (0, -36), (0, -50), (0, -22), claws, gape=1.0, swell=1.1)
    if name == "wind":
        return keyed([(0.0, idle(0)), (0.33, crouch), (0.66, blend(crouch, raised, 0.65)), (1.0, raised)], t)
    reach = lambda y, z: (lambda fore, root, n, s, way: (root + (s * 0.16, 0.2, 0.22), V((s * 0.24, 0.3 + y, 0.62 + z)), V((s * 0.16, 0.02 + y, 0.88 + z))) if n == 0 else firm(1.0, (0, 0, 0.06 if n == 1 else -0.08))(fore, root, n, s, way))  # noqa: E731
    leap = pose((0, 0.42, 0.2), (0, -8), (0, 8), (0, -4), reach(0.3, 0.1), gape=1.0)
    bite = pose((0, 0.3, 0.27), (0, 12), (0, 14), (0, 14), reach(0.0, 0.12), gape=0.6)
    if name == "strike":
        return keyed([(0.0, leap), (0.5, bite), (1.0, blend(bite, idle(0), 0.6))], t)
    hurt = pose((0.03, 0.3, -0.04), (12, -14, 16), (-14, -8, -8), (20, -24, 10), firm(1.1, moved={(0, -1): (-0.08, 0.3, -0.1), (1, -1): (-0.1, 0.2, 0), (0, 1): (0.05, 0.12, -0.12)}), gape=1.0)
    bent = pose((-0.03, 0.2, -0.02), (-14, 8, -12), (16, -12, 10), (-18, 6, -8), firm(1.18, moved={(2, 1): (0.1, 0.22, 0), (3, 1): (0.05, 0.14, -0.05)}), gape=0.8)
    if name == "pain":
        return hurt if t < 0.5 else bent
    if name == "death":  # over on its back, and the legs draw together
        def curled(k, wild=0.0):
            def legs(fore, root, n, s, way):
                w = unit(way)
                r0 = THORAX + V((s * 0.13, -0.02, 0.13 - n * 0.09))
                sway = 0.05 * (-1) ** (n + (s > 0)) * wild
                return (at(fore, r0 + w * (0.3 - 0.1 * k) + (0, -0.12 - 0.1 * k + sway, 0)), at(fore, r0 + w * (0.5 - 0.42 * k) + (0, -0.36 - 0.02 * k - sway, 0)),
                        at(fore, r0 + w * (0.62 - 0.72 * k) + (0, -0.6 + 0.32 * k, 0.03 * (-1) ** n)))
            return legs
        thrown = pose((0.05, 0.62, -0.04), (20, -10, -100), (10, 6, -90), (24, -20, -96), curled(0.05, 1.0), gape=1.0, fire=0.9)
        lands = pose((0.08, 0.25, 0.04), (34, 8, -172), (30, 40, -176), (34, 24, -176), curled(0.0, 0.8), gape=1.0, fire=0.6)
        shut = lambda k, f: pose((0.08, 0.2, 0.06), (36, 4, -180), (32, 44, -182), (38, 20, -182), curled(k, 0.4 * (1 - k)), gape=0.6, fire=f)  # noqa: E731
        return keyed([(0.0, hurt), (0.28, thrown), (0.52, lands), (0.76, shut(0.55, 0.35)), (1.0, shut(1.0, 0.14))], t)
    # its legs give way to all sides
    flat = lambda k: (lambda fore, root, n, s, way: (root + way * 0.42 * (1, 1, 1) + (0, 0.17 * (1 - k) + 0.05, 0), root + way * 0.86 + (0, 0.14 * (1 - k) - 0.04, 0.02), V((0, 0.02, 0.08)) + way * (1.24 + 0.08 * (-1) ** n) + (0, 0, 0.06 * s * (-1) ** n)))  # noqa: E731
    slack = pose((0, 0.17, 0.05), (-8, 6, -6), (10, -20, 4), (-14, 12, -10), firm(1.25, high=0.62), gape=1.0, fire=0.7)
    lies = lambda k, f: pose((0, 0.13 - 0.02 * k, 0.05), (-12, 4, -4), (16, -26, 6), (-24, 16, -14), flat(k), gape=0.8, fire=f, swell=0.94)  # noqa: E731
    return keyed([(0.0, bent), (0.3, slack), (0.6, lies(0.4, 0.45)), (1.0, lies(1.0, 0.14))], t)


# ---------- the sealed one ----------

SEALED = Body(hips=(0, 1.0, 0.009), chest=(0, 1.26, 0.024), head=(0, 1.62, 0.059), hip=(0.11, 0.9, -0.01), knee=(0.165, 0.5, 0.08), ankle=(0.165, 0.16, 0.0),
              shoulder=(0.26, 1.36, 0.024), elbow=(0.385, 1.08, -0.03), wrist=(0.37, 0.84, 0.13))
SEALED.arm0[1][1], SEALED.arm0[2][1] = V((0.345, 1.13, 0.0)), V((0.3, 0.93, 0.52))  # there it has its gun: from the elbow to the muzzle


def shooter(p, plain=False):
    """Somebody sealed in a heavy suit, straps, a tank on the back; a discharge gun instead of the right hand."""
    c = Clay({"suit": "120a06 2a170b 4c2a12 76441b 9d6128 bf8340 dfae6e", "rubber": "050506 0e0f11 1a1c1f 2a2d31 41464b 646b70",
              "strap": "0c0806 1f150f 382719 543b26 755638 99764f", "steel": "090b0d 1a1f23 323a40 515c63 78858b a5b1b4 d2dada",
              "tank": "0c1210 1c2a26 32463f 4f685d 728d7f 9fb6a7", "glass": ember("052c36 0a5260 18909e 5cd4da", p["fire"]),
              "volt": ember("083c50 1080a0 38c4e0 a8f4ff", p["fire"])})
    c.feel = {"suit": ("cloth", 0.17), "strap": ("hide", 0.1), "tank": ("metal", 0.12), "steel": ("metal", 0.1)}
    b, hot = SEALED, p["gape"]
    low, high, skull = b.pelvis(p), b.trunk(p), b.skull(p)

    def folds(a, e, r, n, mat="suit", deep=0.18):
        """Rolls of cloth across a limb."""
        a, e = V(a, float), V(e, float)
        u = (e - a) * 0.42 / n
        for i in range(n):
            q = a + (e - a) * (i + 0.5) / n + V((0.012 * (-1) ** i, 0, 0.008 * (-1) ** (i // 2)))
            c.limb(q - u, q + u, r * (1 + deep * (i % 2)), r * (1 + deep * ((i + 1) % 2)), mat, "hard" if i % 2 else "soft")

    for j, s in enumerate(SIDES):
        leg = b.leg(p, j)
        hip, knee, ankle = leg[0]
        with bone(c, 0, leg):
            c.limb(hip, knee, 0.118, 0.092, "suit")
            folds(hip + (0, -0.06, 0), hip + (0, -0.2, 0.03), 0.115, 3)
            mid = (hip + knee) / 2
            if s < 0:  # a pocket on the thigh
                c.box(mid + (s * 0.105, 0.0, 0.03), (0.035, 0.085, 0.07), "suit", edge=0.018, rot=turn("z", 8))
                c.box(mid + (s * 0.118, 0.055, 0.03), (0.036, 0.026, 0.074), "strap", edge=0.01, rot=turn("z", 8))
            else:  # and a holster
                c.box(mid + (s * 0.11, 0.0, 0.02), (0.03, 0.1, 0.05), "strap", edge=0.015, rot=turn("z", -8))
            c.tube(mid + (0, 0.055, 0), mid + (0, 0.02, 0.005), 0.121, "strap")
        with bone(c, 1, leg):
            c.ball(knee, 0.092, "suit")
            folds(knee + (0, -0.08, -0.02), ankle + (0, 0.06, 0), 0.088, 4)
            c.limb(knee, ankle, 0.09, 0.076, "suit")
            c.plate(knee, (0.105, 0.115, 0.115), "rubber", (0, 0.05, 1), 64, thick=0.018)
            both(lambda q: c.limb(knee + (0.1 * q, 0.03, 0), knee + (0.07 * q, 0.035, -0.08), 0.014, 0.014, "strap", "hard"))
            c.tube(ankle + (0, 0.055, 0), ankle + (0, 0.03, 0), 0.101, "strap")
        with c.put(p["sole"][j], leg[1][2]):  # boots: shaft, toe cap, sole
            foot = V((0, -0.09, 0.05))
            c.tube((0, 0.04, 0), (0, -0.08, 0), 0.093, "rubber")
            c.ball(foot + (0, 0.02, 0.05), (0.088, 0.075, 0.13), "rubber", "hard")
            c.plate(foot + (0, 0.02, 0.05), (0.094, 0.08, 0.137), "steel", (0, 0.2, 1), 52, thick=0.01)
            c.box(foot + (0, -0.045, 0.03), (0.092, 0.022, 0.155), "rubber", edge=0.012)
    waist, chest = b.hips0, b.chest0
    with c.put(*low):
        c.ball(waist + (0, -0.04, 0), (0.205, 0.13, 0.165), "suit")
        # the belt with pouches
        c.tube(waist + (0, -0.01, 0), waist + (0, 0.05, 0), 0.212, "strap")
        c.box(waist + (0, 0.02, 0.205), (0.045, 0.036, 0.014), "steel", edge=0.008)
        for x, z in ((-0.12, 0.175), (0.125, 0.17), (0.195, 0.07), (-0.2, 0.06)):
            c.box(waist + (x, -0.01, z), (0.042, 0.05, 0.034), "strap", edge=0.014, rot=turn("y", x * 320))
            c.box(waist + (x, 0.025, z + 0.008), (0.045, 0.016, 0.036), "rubber", edge=0.008, rot=turn("y", x * 320))
    with c.along(*between(low, high)):
        folds(at(low, waist + (0, 0.02, 0)), at(high, chest + (0, -0.08, 0)), 0.19, 3, deep=0.09)
    with c.put(*high):
        c.ball(chest, (0.245, 0.2, 0.18), "suit")
        c.ball(chest + (0, 0.1, 0), (0.27, 0.12, 0.17), "suit")
        # straps over the shoulders, a box with dials on the breast
        for s in SIDES:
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
        a, e = chest + (0, -0.27, -0.27), chest + (0, 0.2, -0.27)
        c.tube(a, e, 0.115, "tank")
        c.ball(e, (0.115, 0.07, 0.115), "tank", "hard")
        c.ball(a, (0.115, 0.05, 0.115), "tank", "hard")
        for y in (-0.17, 0.09):
            c.tube(chest + (0, y, -0.27), chest + (0, y + 0.045, -0.27), 0.124, "strap")
        c.tube(e, e + (0, 0.12, 0), 0.032, "steel")
        c.tube(e + (-0.055, 0.1, 0), e + (0.055, 0.1, 0), 0.02, "rubber")
        c.box(chest + (0, -0.03, -0.185), (0.16, 0.2, 0.03), "rubber", edge=0.02)
        both(lambda s: c.tube(chest + (s * 0.15, -0.2, -0.25), chest + (s * 0.15, 0.09, -0.25), 0.045, "steel"))
        neck = chest + (0, 0.2, 0.01)
        c.tube(neck + (0, -0.035, 0), neck + (0, 0.02, 0), 0.155, "steel")
        c.tube(neck + (0, 0.015, 0), neck + (0, 0.045, 0), 0.138, "rubber")
        for a in range(0, 360, 45):
            c.ball(neck + (sin(radians(a + 22)) * 0.155, -0.008, cos(radians(a + 22)) * 0.155), 0.0155, "steel", "hard")
        both(lambda s: c.ball(chest + (s * 0.26, 0.1, 0), (0.108, 0.103, 0.108), "suit"))
    # the helmet: a dome, a window behind bars
    head = b.head0
    with c.put(*skull):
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
    for s in SIDES:  # hoses from the filter over the shoulders to the tank
        way = [at(skull, head + (s * 0.035, -0.135, 0.15)), at(skull, head + (s * 0.12, -0.2, 0.17)), at(high, head + (s * 0.215, -0.17, 0.05)), at(high, head + (s * 0.2, -0.12, -0.12)), at(high, chest + (s * 0.05, 0.23, -0.27))]
        pts = [way[0]]
        for i in range(len(way) - 1):
            pts += [way[i] + (way[i + 1] - way[i]) * k for k in (0.34, 0.67, 1.0)]
        chain(c, pts, [0.024 if i % 2 else 0.0195 for i in range(len(pts))], "rubber", "hard")
    # the free arm
    arm = b.arm(p, 0)
    shoulder, elbow, hand = arm[0]
    with bone(c, 0, arm):
        folds(shoulder, elbow, 0.083, 4)
    with bone(c, 1, arm):
        c.limb(elbow, hand, 0.08, 0.062, "suit")
        folds(elbow + (hand - elbow) * 0.15, elbow + (hand - elbow) * 0.75, 0.072, 3)
        c.ball(elbow + (-0.02, 0, -0.03), (0.075, 0.08, 0.07), "rubber", "hard")
        u = unit(hand - elbow)
        c.tube(hand - u * 0.075, hand - u * 0.01, 0.075, "rubber")
        c.ball(hand + u * 0.03, (0.055, 0.06, 0.06), "rubber", "hard")
        for x in (-0.036, -0.012, 0.012, 0.036):
            chain(c, [hand + u * 0.06 + (0, 0, x), hand + u * 0.12 + (0.015, 0, x), hand + u * 0.125 + (0.045, 0, x)], (0.0185, 0.017, 0.014), "rubber", "hard")
    # the gun: body, coils with light between them, two prongs
    arm = b.arm(p, 1)
    shoulder, root, aim = arm[0]
    with bone(c, 0, arm):
        folds(shoulder + (0, -0.01, 0), root, 0.09, 3)
        c.ball(root, 0.095, "suit")
    d = unit(aim - root)
    long = np.linalg.norm(aim - root)
    with bone(c, 1, arm):
        gun = c.place
        c.tube(root, root + d * 0.07, 0.1, "strap")
        c.tube(root + d * 0.06, root + d * (long - 0.2), 0.082, "steel")
        c.box(root + d * 0.17 + (0, 0.085, 0), (0.035, 0.035, 0.075), "rubber", edge=0.012)
        c.tube(root + d * (long - 0.24), aim - d * 0.02, 0.052 + 0.012 * hot, "volt")
        for i in range(4):
            q = root + d * (long - 0.23 + i * 0.062)
            c.tube(q, q + d * 0.03, 0.095 - i * 0.004, "rubber" if i % 2 else "steel", inner=0.045)
        side = unit(np.cross(d, (0, 1, 0)))
        top = np.cross(side, d)
        for q in (side, -side, top):
            chain(c, [aim - d * 0.05 + q * 0.08, aim + d * 0.05 + q * 0.078, aim + d * 0.12 + q * 0.045], (0.02, 0.018, 0.008), "steel", "hard")
        c.ball(aim + d * 0.04, 0.04 + 0.045 * hot, "volt", "hard")
    way = bow(at(gun, root + d * 0.12 - (0, 0.09, 0)), at(high, chest + (0.17, -0.12, -0.24)), high[0] @ (0.1, -0.16, -0.02), 12)
    chain(c, way, [0.021 if i % 2 else 0.017 for i in range(len(way))], "rubber", "hard")
    if not plain:
        finery.shooter(c, p)
    return c


def shooter_moves(name, t):
    b = SEALED

    def idle(breath):
        return b.pose((0, 0.985 - 0.004 * breath, 0.009), (0, 0), (4, 1 - 2.5 * breath), (-2, 1.5 * breath), foot=[(-0.17, 0.16, 0.12), (0.18, 0.16, -0.08)], sole=[(-10, 0), (14, 0)],
                      hand=[("chest", -0.36, -0.41 + 0.012 * breath, 0.13), ("chest", 0.28, -0.3 + 0.015 * breath, 0.49)])
    if name == "idle":
        return idle(t)
    if name == "walk":
        feet, soles = [], []
        for j, s in enumerate(SIDES):
            z, y, k = stride(t + 0.5 * j, 0.58, 0.3, -0.34, 0.12)
            heel = max(0, (k - 0.65) / 0.35) if k < 1 else 1 - smooth((k - 1) / 0.7)
            feet.append((s * 0.14, 0.16 + y + 0.05 * heel, z))
            soles.append((s * 5, -16 * max(0, 1 - k / 0.2) + 30 * heel - (14 * smooth((k - 1.5) / 0.5) if k > 1.5 else 0)))
        w, o, up = cos(2 * pi * t), sin(2 * pi * t), -cos(4 * pi * (t - 0.04))
        return b.pose((-0.025 * o, 0.965 + 0.018 * up, 0.0), (7 * w, 3, -3 * o), (-6 * w, 5 - up, 2.5 * o), (-1.5 * w, 2, o), foot=feet, sole=soles,
                      hand=[("chest", -0.36 + 0.03 * w, -0.4 + 0.05 * abs(w), 0.08 - 0.22 * w), ("chest", 0.28, -0.3 + 0.012 * up, 0.49)])
    braced = dict(foot=[(-0.2, 0.16, 0.24), (0.2, 0.16, -0.2)], sole=[(-8, 0), (24, 0)])
    lift = b.pose((0, 0.94, -0.02), (4, 4), (8, 8), (0, 4), hand=[("chest", -0.14, -0.26, 0.42), ("chest", 0.26, -0.12, 0.58)], gape=0.35, **braced)
    aimed = b.pose((0, 0.93, 0.0), (6, 4), (14, 6), (2, 6, -7), hand=[("chest", -0.02, -0.04, 0.42), ("chest", 0.12, 0.11, 0.7)], elbow=[("chest", -0.6, -1, 0.1), ("chest", 0.8, -0.8, -0.3)], gape=1.0, **braced)
    if name == "wind":
        return keyed([(0.0, idle(0)), (0.33, lift), (0.66, blend(lift, aimed, 0.75)), (1.0, aimed)], t)
    kick = b.pose((0, 0.92, -0.08), (4, -2), (10, -12), (4, -8, -5), hand=[("chest", -0.1, 0.02, 0.36), ("chest", 0.16, 0.3, 0.56)], elbow=[("chest", -0.6, -1, 0.1), ("chest", 0.8, -0.8, -0.3)], gape=1.0, **braced)
    if name == "strike":
        return keyed([(0.0, kick), (0.5, blend(kick, aimed, 0.6)), (1.0, blend(aimed, idle(0), 0.6))], t)
    hurt = b.pose((-0.03, 0.93, -0.08), (10, -6, -4), (26, -16, -8), (24, -22, -10), foot=[(-0.18, 0.16, 0.1), (0.24, 0.16, -0.26)], sole=[(-6, 0), (26, 0)],
                  hand=[("chest", -0.46, 0.02, 0.24), ("chest", 0.46, -0.28, 0.42)])
    bent = b.pose((0.03, 0.88, -0.06), (-8, 10, 3), (-20, 28, 6), (-22, 20, 8), foot=[(-0.2, 0.16, -0.18), (0.2, 0.16, 0.14)], sole=[(-14, 0), (10, 0)],
                  hand=[("chest", -0.06, -0.14, 0.26), ("chest", 0.42, -0.36, 0.4)])
    if name == "pain":
        return hurt if t < 0.5 else bent
    if name == "death":  # over backwards; the tank rolls it on its side, its lights go out
        back = b.pose((0, 0.86, -0.22), (24, -20), (34, -34, -6), (28, -38, -8), foot=[(-0.16, 0.16, 0.12), (0.28, 0.16, -0.06)], sole=[(4, -6), (26, 0)],
                      hand=[("chest", -0.5, 0.1, 0.24), ("chest", 0.5, 0.0, 0.46)], fire=0.9)
        fall = b.pose((0.12, 0.56, -0.18), (50, -50), (54, -58), (44, -46, 8), foot=[(0.0, 0.17, 0.26), (0.38, 0.16, 0.06)], sole=[(24, -30), (40, 0)],
                      hand=[("chest", -0.48, 0.18, 0.28), ("chest", 0.46, 0.2, 0.46)], fire=0.7)
        hit = b.pose((0.38, 0.32, 0.0), (74, -84), (74, -84, 0, -6), (40, -52, 34), foot=[("hips", -0.16, -0.72, 0.3), ("hips", 0.16, -0.62, 0.42)], sole=[("hips", -10, 10), ("hips", 10, 10)],
                     knee=[("hips", -0.3, 0, 1), ("hips", 0.3, 0, 1)], hand=[("chest", -0.46, 0.2, 0.16), ("chest", 0.5, 0.16, 0.44)], fire=0.5)
        lies = lambda f: b.pose((0.42, 0.2 + 0.05 * (1 - f), 0.02), (82, -84, 0, -40), (82, -86, 0, -48 * f), (6, -12, 80),  # noqa: E731
                                foot=[("hips", -0.1, -0.78, 0.1), ("hips", 0.12, -0.6, 0.24)], sole=[("hips", -20, 30), ("hips", 20, 20)], knee=[("hips", -0.2, 0, 1), ("hips", 0.3, 0, 1)],
                                hand=[("chest", -0.28, 0.34, 0.36), ("chest", 0.3, -0.34, 0.5 - 0.06 * f)], elbow=[("chest", -1, -0.2, 0.4), ("chest", 1, 0, 0.1)], fire=0.0 if f == 1 else 0.3, neck=-12)
        return keyed([(0.0, hurt), (0.2, back), (0.48, fall), (0.7, hit), (0.86, lies(0.6)), (1.0, lies(1.0))], t)
    # it goes down on its knees and falls on its face: the tank is seen
    sink = b.pose((0.0, 0.7, -0.06), (-4, 6), (-12, 24, 4), (-14, 26, 6), foot=[(-0.18, 0.18, -0.24), (0.18, 0.16, 0.12)], sole=[(-10, 30), (10, 0)],
                  hand=[("chest", -0.06, -0.16, 0.27), ("chest", 0.42, -0.46, 0.3)], fire=0.9)
    kneel = b.pose((0.0, 0.52, -0.08), (-4, 2), (-10, 12, 4), (-14, 34, 8), foot=[(-0.16, 0.1, -0.36), (0.16, 0.1, -0.34)], sole=[(0, 80), (0, 80)], knee=[(-0.2, -0.6, 1), (0.2, -0.6, 1)],
                   hand=[("chest", -0.34, -0.42, 0.1), ("chest", 0.4, -0.5, 0.22)], fire=0.6)
    tip = b.pose((0.06, 0.48, -0.04), (-36, 36), (-46, 52), (-48, 46), foot=[(0.1, 0.1, -0.46), (0.4, 0.1, -0.26)], sole=[(-36, 84), (-36, 84)], knee=[(-0.6, -0.6, 1), (-0.1, -0.6, 1)],
                 hand=[("chest", -0.36, 0.12, 0.42), ("chest", 0.38, -0.1, 0.56)], fire=0.35)
    down = lambda f: b.pose((0.42, 0.19 + 0.04 * (1 - f), -0.14), (-66, 84), (-68, 86, 0, 6), (-52, 70, 10),  # noqa: E731
                            foot=[("hips", -0.18, -0.8, -0.02), ("hips", 0.2, -0.76, 0.02)], sole=[("hips", -20, 70), ("hips", 24, 70)], knee=[("hips", -0.5, 0, 1), ("hips", 0.5, 0, 1)],
                            hand=[("chest", -0.34, 0.46, 0.1), ("chest", 0.62, 0.22, 0.12)], elbow=[("chest", -1, 0, -0.2), ("chest", 1, 0.2, -0.2)], fire=0.0 if f == 1 else 0.2, neck=-20)
    return keyed([(0.0, bent), (0.22, sink), (0.45, kneel), (0.66, tip), (0.84, down(0.5)), (1.0, down(1.0))], t)


# ---------- the one behind a shield ----------

def warder(p):
    """The same suit in black and blue, and before it a door of steel with a slit, held by the free arm."""
    c = shooter(p, plain=True)
    c.ramps[c.names.index("suit")] = hexes("06080d 10151f 1c2535 2c394e 42536c 60748e 8a9db4")
    c.ramps[c.names.index("tank")] = hexes("0c0a08 262018 4a3c22 7a6028 ac8a38 dcbc62")
    for title, shades in (("plate", "0a0c0e 1a1f24 30383f 4c575f 6e7b84 98a5ac c8d2d6"), ("warn", "2a1c04 5c4008 94690e c4921c e8bc44")):
        c.names.append(title)
        c.ramps.append(hexes(shades))
        c.glows.append(False)
    c.feel = {**c.feel, "plate": ("metal", 0.14)}
    b = SEALED
    high = b.trunk(p)
    hand = b.arm(p, 0)[1][2]
    with c.put(high[0], hand + high[0] @ V((0.05, -0.12, 0.1))):
        c.box((0, 0, 0), (0.33, 0.62, 0.03), "plate", edge=0.02)
        for s in SIDES:  # bent back at its edges
            c.box((s * 0.36, 0, -0.045), (0.075, 0.6, 0.026), "plate", edge=0.02, rot=turn("y", s * 38))
            c.box((s * 0.2, 0.0, 0.034), (0.02, 0.6, 0.014), "steel", edge=0.006)
        c.box((0, 0.4, 0.03), (0.17, 0.045, 0.02), "rubber", edge=0.006)
        c.box((0, 0.4, 0.045), (0.14, 0.018, 0.014), "volt", edge=0.003)
        for y in (-0.6, 0.6):
            c.box((0, y, 0.01), (0.34, 0.035, 0.035), "steel", edge=0.01)
        for i in range(-3, 4):
            c.box((i * 0.12, -0.36, 0.034), (0.03, 0.15, 0.02), "warn", "paint", edge=0, rot=turn("z", -32))
        for x in (-0.27, 0.27):
            for y in (-0.5, -0.12, 0.2, 0.52):
                c.ball((x, y, 0.034), 0.022, "steel", "hard")
        c.limb((-0.16, 0.12, 0.034), (0.02, -0.1, 0.034), 0.012, 0.006, "rubber", "paint")  # somebody tried an axe
    finery.warder(c, p)
    return c


def warder_moves(name, t):
    """Of the shooter, but the free arm keeps the shield up until something throws it aside."""
    p = shooter_moves(name, t)
    if name in ("idle", "walk", "wind", "strike"):
        b = SEALED
        r, shift = b.trunk(p)
        out = 0.12 * sin(pi * min(1, t)) if name == "strike" else 0.0
        p["hand"][0] = r @ (b.chest0 + V((-0.1, -0.2, 0.36 + out))) + shift
    return p


# ---------- the one with the long gun ----------

def sniper(p):
    """The suit in ash and black under a torn cape and a hood; one red lens, a long barrel with a glass on it."""
    c = shooter(p, plain=True)
    fire = p["fire"]
    for title, shades in (("suit", "07080a 121518 202529 30373c 444d52 5e686c 808a8c"), ("tank", "0a0b0c 16191b 262b2e 3a4145 545d61 757f82"),
                          ("glass", "2a0202 7a0806 e02414 ff8a5a"), ("volt", "2a0202 8a0a08 f03018 ffb088")):
        glows = title in ("glass", "volt")
        shades = ember(shades, fire) if glows else shades
        i = c.names.index(title)
        c.ramps[i] = hexes(shades[1] if isinstance(shades, tuple) else shades)
        c.glows[i] = isinstance(shades, tuple)
    c.names.append("cape")
    c.ramps.append(hexes("0b0a07 1b1910 302c1c 4a442c 675f40 8a8058"))
    c.glows.append(False)
    c.feel = {**c.feel, "cape": ("cloth", 0.2)}
    b = SEALED
    low, high, skull = b.pelvis(p), b.trunk(p), b.skull(p)
    head, chest = b.head0, b.chest0
    with c.put(*skull):  # the hood leaves the lens free
        c.plate(head + (0, 0.015, -0.012), (0.196, 0.205, 0.205), "cape", (0, 0.42, -1), 112, thick=0.03)
        c.ball(head + (0, 0.005, 0.175), 0.05, "glass", "hard")
        c.tube(head + (0, 0.005, 0.13), head + (0, 0.005, 0.185), 0.068, "rubber", inner=0.045)
    for i in range(11):  # and the cape hangs from the shoulders in strips, over the tank
        a = radians(-112 + 22.4 * i)
        x, z = sin(a), -cos(a)
        short = (0.0, 0.14, 0.05, 0.2, 0.02, 0.1)[i % 6]
        top = at(high, chest + (x * 0.27, 0.18, z * 0.2))
        mid = at(high, chest + (x * 0.36, -0.16, z * 0.42))
        end = at(low, b.hips0 + (x * 0.4, -0.38 + short, z * 0.46))
        c.limb(top, mid, 0.066, 0.076, "cape")
        c.limb(mid, end, 0.074, 0.034, "cape", "hard" if i % 2 else "soft")
    with c.put(*high):
        for s in SIDES:
            c.ball(chest + (s * 0.24, 0.15, -0.01), (0.15, 0.1, 0.16), "cape")
    arm = b.arm(p, 1)
    _shoulder, root, aim = arm[0]
    d = unit(aim - root)
    with bone(c, 1, arm):
        tip = aim + d * 0.62
        c.tube(aim - d * 0.05, tip, 0.034, "steel")
        for k in (0.12, 0.2, 0.28):
            c.tube(aim + d * k, aim + d * (k + 0.035), 0.052, "rubber")
        c.tube(tip - d * 0.02, tip + d * 0.1, 0.055, "steel", inner=0.028)
        up = unit(np.cross(unit(np.cross(d, (0, 1, 0))), d))
        a = root + d * 0.2 + up * 0.155
        c.tube(a, a + d * 0.26, 0.042, "rubber")
        c.tube(a + d * 0.25, a + d * 0.31, 0.054, "steel")
        c.ball(a + d * 0.312, 0.036, "volt", "hard")
    finery.sniper(c, p)
    return c


# ---------- the one nobody sees ----------

def stalker(p):
    """The horned one's kin that lives in the dark: the colour of ice, quills of glass down its back."""
    c = hunter(p, plain=True)
    fire = p["fire"]
    for title, shades in (("skin", "060a10 101a26 1e3040 32506a 4e7690 78a4b8 b0d4dc"), ("sinew", "0a1018 16283a 28485c 46707e 74a0a6 a8ccc8"),
                          ("horn", "0a141c 183244 2c5a72 4c8ca4 80c0cc c0ecec"), ("claw", "101c24 28485a 4c7e92 80b4c0 b8dee0 ecffff"), ("eye", "04303a 08808c 30dcdc c8fff4")):
        got = ember(shades, fire) if title == "eye" else shades
        i = c.names.index(title)
        c.ramps[i] = hexes(got[1] if isinstance(got, tuple) else got)
        c.glows[i] = isinstance(got, tuple)
    b = HORNED
    with c.put(*b.trunk(p)):
        m = b.chest0
        for i in range(6):
            y = 0.2 - 0.085 * i
            for s in ((-1, 1) if i % 2 else (0,)):
                a = m + (s * 0.075, y, -0.115 + 0.012 * i)
                e = a + V((s * 0.13, 0.17 - 0.02 * i, -0.3 + 0.03 * i))
                chain(c, [a, (a + e) / 2 + (0, 0.035, 0), e], (0.03, 0.02, 0.003), "horn", "hard")
    finery.stalker(c, p)
    return c


# ---------- the one who calls the dead ----------

def caller(p, grand=False):
    """Skin and bone in a torn robe, a crown of splinters, pale fire between its hands. `grand`: the bishop of the
    cathedral, in gold, a burning ring behind its head."""
    fire = ("2a0a3c 6a1c94 b45cf0 eccbff", "4a1204 b03a08 ff9a2a fff0b0")[grand]
    c = Clay({"robe": "0a060e 1a1024 2c1c3a 44305a 624a7e 8a70a4" if not grand else "120406 2e0a0e 521418 7c2422 a8402e d06e48",
              "skin": "1c1a1c 3c383a 625c5a 8c847c b4aa9c d8d0c0", "bone": BONE, "gold": "1c0c06 4a2a10 8a5a18 c08a2a e8bc50 ffe89c",
              "fire": ember(fire, p["fire"]), "dark": "050406 0e0a12 1a1420"})
    c.feel = {"robe": ("cloth", 0.2), "skin": ("sinew", 0.14), "bone": ("bone", 0.12), "gold": ("metal", 0.1)}
    b, hot = HORNED, p["gape"]
    low, high, skull = b.pelvis(p), b.trunk(p), b.skull(p)
    lean = (p["foot"][0] + p["foot"][1]) / 2 - at(low, b.hips0 + (0, -0.9, 0))
    lean = V((np.clip(lean[0], -0.08, 0.08), 0, np.clip(lean[2], -0.1, 0.1)))
    for i in range(16):  # the robe hangs in strips, some torn short
        a = 2 * pi * i / 16
        x, z = sin(a), cos(a)
        short = (0.0, 0.1, 0.03, 0.16, 0.0, 0.06)[i % 6]
        knee = at(low, b.hips0 + (x * 0.2, -0.45, z * 0.19)) + lean * 0.5
        foot = at(low, b.hips0 + (x * (0.33 - short * 0.3), -0.9 + short, z * (0.32 - short * 0.3))) + lean
        c.limb(at(low, b.hips0 + (x * 0.11, 0.05, z * 0.11)), knee, 0.07, 0.066, "robe")
        c.limb(knee, foot, 0.064, 0.03, "robe", "hard" if i % 2 else "soft")
    with c.put(*low):
        c.tube(b.hips0 + (0, 0.02, 0), b.hips0 + (0, 0.08, 0), 0.155, "gold" if grand else "bone")
        for x in (-0.05, 0.05):
            chain(c, [b.hips0 + (x, 0.03, 0.15), b.hips0 + (x * 1.3, -0.2, 0.2), b.hips0 + (x * 1.4, -0.42, 0.22)], (0.018, 0.016, 0.012), "gold" if grand else "bone", "hard")
        c.ball(b.hips0 + (0, 0.04, 0.17), (0.05, 0.055, 0.04), "bone", "hard")
    with c.put(*high):
        m = b.chest0
        c.ball(m + (0, 0.02, -0.01), (0.17, 0.2, 0.13), "skin")
        c.limb(m + (0, -0.1, -0.03), m + (0, -0.32, -0.12), 0.1, 0.1, "robe")
        for k in range(5):
            for s in SIDES:
                c.limb(m + (s * 0.15, 0.13 - k * 0.055, 0.03), m + (s * 0.02, 0.09 - k * 0.055, 0.135), 0.016, 0.012, "bone", "hard")
        if grand:
            c.ball(m + (0, -0.02, 0.1), (0.075, 0.09, 0.05), "fire", "hard")
        for s in SIDES:  # the mantle
            for k in range(4):
                a = m + (s * (0.1 + k * 0.045), 0.2 - k * 0.02, -0.02)
                c.limb(a, a + (s * 0.05, -0.24 - 0.03 * (k % 2), 0.1 - k * 0.06), 0.06, 0.02, "robe", "hard")
            c.plate(m + (s * 0.21, 0.16, 0), (0.1, 0.09, 0.11), "gold" if grand else "bone", (s, 0.9, 0.1), 70, thick=0.014)
            c.limb(m + (s * 0.24, 0.22, 0), m + (s * 0.36, 0.4, -0.05), 0.026, 0.006, "bone", "hard")
    for j, s in enumerate(SIDES):
        arm = b.arm(p, j)
        shoulder, elbow, hand = arm[0]
        with bone(c, 0, arm):
            c.limb(shoulder, elbow, 0.06, 0.045, "robe")
        with bone(c, 1, arm):
            c.limb(elbow, hand, 0.034, 0.026, "skin")
            for k in range(5):  # a wide sleeve
                a = 2 * pi * k / 5
                c.limb(elbow, elbow * 0.35 + hand * 0.65 + (0.07 * sin(a), 0, 0.07 * cos(a)), 0.05, 0.022, "robe")
        end, r = arm[1][2], unit(p["reach"][j]) if "reach" in p else unit(arm[1][2] - arm[1][1])
        side = unit(np.cross(r, (0, 0, 1.0)) + V((0, 0, 1e-3)))
        c.ball(end, 0.035, "skin")
        for k in (-1.5, -0.5, 0.5, 1.5):
            mid = end + r * 0.09 + side * k * 0.026
            c.limb(end, mid, 0.016, 0.013, "skin", "hard")
            c.limb(mid, mid + r * 0.09 + side * k * 0.012, 0.013, 0.004, "bone", "hard")
    head = b.head0
    with c.put(*skull):
        c.ball(head + (0, 0.02, -0.04), (0.115, 0.14, 0.13), "robe")  # a hood
        both(lambda s: c.limb(head + (s * 0.08, 0.08, 0.02), head + (s * 0.07, -0.16, 0.0), 0.05, 0.05, "robe"))
        c.ball(head + (0, 0.0, 0.05), (0.075, 0.105, 0.08), "bone", "hard")
        c.limb(head + (0, -0.07, 0.07), head + (0, -0.17 - 0.03 * hot, 0.1), 0.045, 0.02, "bone", "hard")
        for s in SIDES:
            c.ball(head + (s * 0.033, 0.02, 0.112), (0.024, 0.028, 0.03), "dark", "paint")
            c.ball(head + (s * 0.033, 0.016, 0.118), 0.014, "fire", "hard")
        for k in range(-3, 4):  # the crown
            a = radians(k * 24)
            c.limb(head + (sin(a) * 0.1, 0.06 + cos(a) * 0.09, -0.03), head + (sin(a) * 0.24, 0.08 + cos(a) * (0.32 if k % 2 else 0.24), -0.08), 0.018, 0.004, "gold" if grand and k % 2 == 0 else "bone", "hard")
        if grand:
            ring = [head + (sin(a) * 0.36, 0.06 + cos(a) * 0.36, -0.16) for a in np.linspace(0, 2 * pi, 25)]
            chain(c, ring, (0.022, 0.022), "gold", "hard")
            for k in range(12):
                a = 2 * pi * k / 12
                c.ball(head + (sin(a) * 0.36, 0.06 + cos(a) * 0.36, -0.14), 0.03, "fire", "hard")
    if not grand:
        finery.caller(c, p)
    if hot > 0.35 and p["fire"] > 0.6:
        hands = [b.arm(p, j)[1][2] for j in (0, 1)]
        c.ball((hands[0] + hands[1]) / 2 + (0, 0.1, 0.06), 0.05 + 0.11 * hot, "fire", "hard")
    return c


def bishop_moves(name, t):
    """It holds its staff in its right hand and spreads the other arm; to call and to throw it spreads both."""
    b = HORNED
    if name in ("death", "death2"):
        return {**hunter_moves(name, t), "staff": 0.0}
    upright = [(0, 0.8, -0.6), (0, 0.8, -0.6)]

    def stand(breath, sway=0.0, lean=0.0):
        return b.pose((0, 0.95 + 0.012 * breath, -0.05), (2 * sway, 1 + lean), (4 * sway, -2 - 2 * breath + lean), (-3 * sway, 8 - 2 * breath),
                      foot=[(-0.16, 0.055, 0.06), (0.16, 0.055, -0.04)], sole=[(0, 0), (0, 0)], shank=upright,
                      hand=[("chest", -0.47, -0.12 + 0.015 * breath, 0.24), ("chest", 0.6, -0.02 + 0.05 * breath, 0.2)], reach=[(-0.1, 0.1, 0.9), (0.7, 0.45, 0.5)],
                      elbow=[("chest", -1, -0.5, -0.2), ("chest", 0.6, -1, -0.2)], flat=[(0, 0.4, 1.0), (0, 1.0, 0.5)])
    if name == "idle":
        return stand(t)
    if name == "walk":  # it glides, the robe sways
        return stand(sin(2 * pi * t), sin(2 * pi * t), 5)
    gather = b.pose((0, 0.92, -0.06), (0, 8), (0, 16), (0, 14), foot=[(-0.17, 0.055, 0.08), (0.17, 0.055, -0.08)], sole=[(0, 0), (0, 0)], shank=upright,
                    hand=[("chest", -0.3, -0.05, 0.4), ("chest", 0.26, -0.08, 0.4)], reach=[(0.3, 0.2, 0.9), (-0.4, 0.3, 0.8)], flat=[(0, 0.4, 1.0)] * 2, gape=0.3)
    spread = b.pose((0, 0.99, -0.12), (0, -4), (0, -14), (0, -10), foot=[(-0.17, 0.055, 0.08), (0.17, 0.055, -0.08)], sole=[(0, 0), (0, 0)], shank=upright,
                    hand=[("chest", -0.62, 0.34, 0.1), ("chest", 0.62, 0.34, 0.1)], reach=[(-0.3, 0.7, 0.4), (0.4, 0.75, 0.4)],
                    elbow=[("chest", -1, -0.5, -0.3), ("chest", 1, -0.5, -0.3)], flat=[(0, 0.3, 1.0)] * 2, gape=1.0)
    if name == "wind":
        return keyed([(0.0, stand(0)), (0.33, gather), (0.66, blend(gather, spread, 0.7)), (1.0, spread)], t)
    cast = b.pose((0, 0.93, 0.02), (0, 8), (-6, 16), (0, 0), foot=[(-0.17, 0.055, 0.16), (0.17, 0.055, -0.14)], sole=[(0, 0), (0, 0)], shank=upright,
                  hand=[("chest", -0.36, 0.1, 0.5), ("chest", 0.3, 0.16, 0.52)], reach=[(0.1, 0.2, 0.95), (-0.1, 0.3, 0.95)], flat=[(0, 1.0, 0.2)] * 2, gape=1.0)
    if name == "strike":
        return keyed([(0.0, blend(spread, cast, 0.6)), (0.4, cast), (1.0, blend(cast, stand(0), 0.5))], t)
    hurt = b.pose((-0.03, 0.9, -0.16), (8, -8), (20, -18, -6), (16, -24, -10), foot=[(-0.2, 0.055, 0.08), (0.2, 0.055, -0.2)], sole=[(0, 0), (0, 0)], shank=upright,
                  hand=[("chest", -0.5, 0.1, 0.18), ("chest", 0.5, 0.2, 0.2)], reach=[(-0.3, 0.6, 0.5), (0.6, 0.6, 0.3)], flat=[(0, 0.4, 1.0)] * 2, gape=1.0)
    return hurt if t < 0.5 else blend(hurt, gather, 0.6)


HALO = (0, 0.1, -0.17)  # where the ring behind its head stands; the game turns it (assets/sprites/halo.png)


def bishop(p):
    """The bishop of the cathedral: a tall skull with deep sockets under a mitre of bone, gold on its robe, a staff that burns."""
    c = Clay({"robe": "0e0306 26080c 44101a 661a1e 8a2e26 b4543a", "under": "0a0608 1a1012 2c1c1c 443029 5e463a 7c6250",
              "skin": "1c1a1c 3c383a 625c5a 8c847c b4aa9c d8d0c0", "bone": BONE, "gold": "1c0c06 4a2a10 8a5a18 c08a2a e8bc50 ffe89c",
              "fire": ember("4a1204 b03a08 ff9a2a fff0b0", p["fire"]), "dark": "020202 050304 0a0607", "wood": "0c0806 1e120c 38241a 543a28 70523a"})
    c.feel = {"robe": ("cloth", 0.2), "under": ("cloth", 0.2), "skin": ("sinew", 0.14), "bone": ("bone", 0.12), "gold": ("metal", 0.1), "wood": ("bone", 0.1)}
    b, hot = HORNED, p["gape"]
    low, high, skull = b.pelvis(p), b.trunk(p), b.skull(p)
    lean = (p["foot"][0] + p["foot"][1]) / 2 - at(low, b.hips0 + (0, -0.9, 0))
    lean = V((np.clip(lean[0], -0.08, 0.08), 0, np.clip(lean[2], -0.1, 0.1)))
    for i in range(18):  # the robe falls in pleats, wider below, its hem torn; the darker cloth under it shows between them
        a = 2 * pi * i / 18
        x, z = sin(a), cos(a)
        short = (0.0, 0.06, 0.02, 0.12, 0.0, 0.04)[i % 6]
        knee = at(low, b.hips0 + (x * 0.19, -0.45, z * 0.18)) + lean * 0.5
        foot = at(low, b.hips0 + (x * (0.37 - short * 0.3), -0.92 + short, z * (0.35 - short * 0.3))) + lean
        mat = "robe" if i % 3 else "under"
        c.limb(at(low, b.hips0 + (x * 0.1, 0.06, z * 0.1)), knee, 0.062, 0.062, mat)
        c.limb(knee, foot, 0.06, 0.034, mat, "hard" if i % 2 else "soft")
        if i % 3 == 1:
            c.limb(foot + (0, 0.05, 0), foot + (0, 0.02, 0), 0.04, 0.036, "gold", "hard")
    with c.put(*low):
        c.tube(b.hips0 + (0, 0.03, 0), b.hips0 + (0, 0.08, 0), 0.15, "gold")
        # a long stole down its front, gilt, with small skulls
        for x in (-0.065, 0.065):
            chain(c, [b.hips0 + (x, 0.05, 0.15), b.hips0 + (x * 1.15, -0.22, 0.215), b.hips0 + (x * 1.4, -0.56, 0.31)], (0.036, 0.034, 0.036), "under", "hard")
            chain(c, [b.hips0 + (x, 0.05, 0.172), b.hips0 + (x * 1.15, -0.22, 0.24), b.hips0 + (x * 1.4, -0.56, 0.335)], (0.014, 0.014, 0.016), "gold", "hard")
            c.ball(b.hips0 + (x * 1.4, -0.58, 0.335), (0.034, 0.04, 0.03), "bone", "hard")
    with c.put(*high):
        m = b.chest0
        c.ball(m + (0, 0.02, -0.01), (0.16, 0.2, 0.12), "skin")
        c.limb(m + (0, -0.1, -0.03), m + (0, -0.32, -0.12), 0.1, 0.1, "under")
        for k in range(5):
            for s in SIDES:
                c.limb(m + (s * 0.14, 0.12 - k * 0.055, 0.04), m + (s * 0.018, 0.085 - k * 0.055, 0.135), 0.015, 0.012, "bone", "hard")
        c.ball(m + (0, -0.02, 0.09), (0.05, 0.075, 0.05), "fire", "hard")
        for s in SIDES:  # the cope: over the shoulders and down the back, its edges gilt
            for k in range(5):
                a = m + (s * (0.09 + k * 0.042), 0.21 - k * 0.018, -0.03)
                c.limb(a, a + (s * 0.06, -0.36 - 0.03 * (k % 2), 0.06 - k * 0.06), 0.06, 0.026, "robe", "hard")
            chain(c, [m + (s * 0.07, 0.22, 0.09), m + (s * 0.14, 0.02, 0.155), m + (s * 0.16, -0.2, 0.14)], (0.022, 0.018), "gold", "hard")
            c.plate(m + (s * 0.21, 0.17, 0), (0.095, 0.08, 0.1), "gold", (s, 0.9, 0.1), 70, thick=0.014)
            c.limb(m + (s * 0.13, 0.2, -0.1), m + (s * 0.12, 0.36, -0.12), 0.05, 0.02, "robe", "hard")  # a high collar behind the head
        for k in range(4):
            c.limb(m + ((k - 1.5) * 0.09, 0.18, -0.12), m + ((k - 1.5) * 0.12, -0.5, -0.2), 0.07, 0.04, "robe")
    for j, s in enumerate(SIDES):
        arm = b.arm(p, j)
        shoulder, elbow, hand = arm[0]
        with bone(c, 0, arm):
            c.limb(shoulder, elbow, 0.062, 0.05, "robe")
        with bone(c, 1, arm):
            c.limb(elbow, hand, 0.032, 0.025, "skin")
            for k in range(6):  # a wide sleeve, open below
                a = 2 * pi * k / 6
                c.limb(elbow, elbow * 0.3 + hand * 0.7 + (0.085 * sin(a), 0, 0.085 * cos(a)), 0.05, 0.02, "robe")
                c.ball(elbow * 0.3 + hand * 0.7 + (0.085 * sin(a), 0, 0.085 * cos(a)), 0.02, "gold", "hard")
        end = arm[1][2]
        r = unit(p["reach"][j]) if "reach" in p else unit(end - arm[1][1])
        side = unit(np.cross(r, (0, 0, 1.0)) + V((0, 0, 1e-3)))
        c.ball(end, 0.035, "skin")
        if j == 0 and p.get("staff", 1.0) > 0.5:  # the staff: black wood, a gilt crook with fire in it; the fingers lie round it
            grip = end + r * 0.045
            top, foot = grip + V((-0.02, 0.86, 0.03)), grip + V((0.02, -0.9, -0.02))
            foot[1] = max(foot[1], 0.03)
            c.limb(foot, top, 0.019, 0.02, "wood", "hard")
            for y in (0.16, 0.56, 0.8):
                q = grip + (top - grip) * y
                c.ball(q, (0.032, 0.022, 0.032), "gold", "hard")
            hook = [top + (sin(a) * 0.135, 0.12 - cos(a) * 0.13, 0) for a in np.linspace(0, -1.62 * pi, 12)]
            chain(c, hook, (0.024, 0.014), "gold", "hard")
            c.ball(top + (0, 0.13, 0), 0.056 + 0.03 * hot, "fire", "hard")
            for k in range(4):
                c.limb(grip + (-0.03, 0.035 - k * 0.024, 0.02), grip + (0.02, 0.03 - k * 0.024, 0.04), 0.013, 0.012, "bone", "hard")
            continue
        for k in (-1.5, -0.5, 0.5, 1.5):
            mid = end + r * 0.09 + side * k * 0.032
            c.limb(end, mid, 0.016, 0.013, "skin", "hard")
            c.limb(mid, mid + r * 0.09 + side * k * 0.018, 0.013, 0.005, "bone", "hard")
    h = b.head0 + (0, 0.05, 0)
    with c.put(*skull):
        # the skull, larger than a man's: a broad brow, sockets like pits, cheekbones, a row of teeth
        c.limb(h + (0, -0.16, -0.06), h + (0, -0.02, -0.03), 0.05, 0.07, "skin")
        c.ball(h + (0, 0.05, 0.0), (0.115, 0.125, 0.13), "bone", "hard")
        c.ball(h + (0, -0.045, 0.06), (0.074, 0.075, 0.075), "bone", "hard")
        for s in SIDES:
            c.limb(h + (s * 0.095, 0.035, 0.09), h + (s * 0.018, 0.045, 0.145), 0.022, 0.018, "bone", "hard")  # the brow
            c.limb(h + (s * 0.1, -0.03, 0.05), h + (s * 0.052, -0.058, 0.122), 0.022, 0.02, "bone", "hard")  # the cheek
            c.ball(h + (s * 0.048, -0.004, 0.118), (0.036, 0.034, 0.05), "dark", "paint")
            c.ball(h + (s * 0.046, -0.006, 0.112), 0.013, "fire", "hard")
            c.limb(h + (s * 0.088, -0.04, 0.01), h + (s * 0.05, -0.165 - 0.05 * hot, 0.085), 0.02, 0.018, "bone", "hard")  # the jaw
        c.limb(h + (0, -0.035, 0.135), h + (0, -0.062, 0.137), 0.012, 0.018, "dark", "paint")
        c.ball(h + (0, -0.125 - 0.02 * hot, 0.09), (0.046, 0.022 + 0.03 * hot, 0.06), "dark", "paint")
        c.limb(h + (-0.045, -0.172 - 0.05 * hot, 0.1), h + (0.045, -0.172 - 0.05 * hot, 0.1), 0.022, 0.022, "bone", "hard")
        for k in range(-2, 3):
            c.limb(h + (k * 0.017, -0.098, 0.132 - abs(k) * 0.006), h + (k * 0.017, -0.122, 0.132 - abs(k) * 0.006), 0.009, 0.007, "bone", "hard")
            c.limb(h + (k * 0.016, -0.158 - 0.05 * hot, 0.122 - abs(k) * 0.006), h + (k * 0.016, -0.138 - 0.05 * hot, 0.122 - abs(k) * 0.006), 0.008, 0.006, "bone", "hard")
        # the mitre: a gilt band, two tall horns of cloth and gold that meet in points
        for k in range(12):
            a = 2 * pi * k / 12
            c.ball(h + (sin(a) * 0.112, 0.115, cos(a) * 0.122 - 0.005), (0.036, 0.026, 0.034), "gold", "hard")
        for z in (0.07, -0.08):
            for s in SIDES:
                c.limb(h + (s * 0.075, 0.13, z), h + (s * 0.05, 0.27, z * 0.8), 0.05, 0.036, "robe", "hard")
                c.limb(h + (s * 0.105, 0.14, z), h + (s * 0.075, 0.27, z * 0.8), 0.018, 0.016, "gold", "hard")
                c.limb(h + (s * 0.075, 0.27, z * 0.8), h + (0, 0.42, z * 0.55), 0.018, 0.012, "gold", "hard")
            c.limb(h + (0, 0.13, z), h + (0, 0.38, z * 0.6), 0.052, 0.016, "robe", "hard")
            c.limb(h + (0, 0.15, z * 1.6), h + (0, 0.33, z * 1.15), 0.014, 0.012, "gold", "hard")
            c.limb(h + (-0.035, 0.25, z * 1.4), h + (0.035, 0.25, z * 1.4), 0.013, 0.013, "gold", "hard")
    finery.bishop(c, p)
    if hot > 0.35 and p["fire"] > 0.6:
        end = b.arm(p, 1)[1][2]
        c.ball(V(end) + (0, 0.16, 0.06), 0.04 + 0.08 * hot, "fire", "hard")
    return c


def halo(k, n=12):
    """The ring behind its head, turned a little farther with every picture: gold, twelve rays, small fires on it."""
    c = Clay({"gold": "1c0c06 4a2a10 8a5a18 c08a2a e8bc50 ffe89c", "bone": BONE, "fire": ember("4a1204 b03a08 ff9a2a fff0b0", 1.0)})
    c.feel = {"gold": ("metal", 0.1)}
    y, by = 0.8, 2 * pi / 6 * k / n
    for r, w in ((0.4, 0.024), (0.3, 0.012)):
        chain(c, [(sin(a) * r, y + cos(a) * r, 0) for a in np.linspace(0, 2 * pi, 33)], (w, w), "gold", "hard")
    for i in range(12):
        a = by + 2 * pi * i / 12
        d = V((sin(a), cos(a), 0))
        c.limb((0, y, 0) + d * 0.3, (0, y, 0) + d * (0.6 if i % 2 == 0 else 0.5), 0.02, 0.004, "gold" if i % 2 == 0 else "bone", "hard")
        c.ball((0, y, 0.02) + d * 0.4, 0.036 if i % 2 == 0 else 0.022, "fire" if i % 2 == 0 else "gold", "hard")
    return c


# ---------- the one under the ice ----------

def web(c, a, b, d, thick, mat, kind="hard"):
    """A thin skin stretched between three points."""
    a, b, d = V(a, float), V(b, float), V(d, float)
    ba, db, ad = b - a, d - b, a - d
    n = np.cross(ba, ad)

    def f(p):
        pa, pb, pd = p - a, p - b, p - d
        inside = (np.sign(pa @ np.cross(ba, n)) + np.sign(pb @ np.cross(db, n)) + np.sign(pd @ np.cross(ad, n))) >= 2.0
        edge = np.minimum.reduce([((e * np.clip(q @ e / (e @ e), 0, 1)[:, None] - q) ** 2).sum(1) for e, q in ((ba, pa), (db, pb), (ad, pd))])
        return np.sqrt(np.where(inside, (pa @ n) ** 2 / (n @ n), edge)) - thick
    m = (a + b + d) / 3
    return c._add(f, mat, kind, m, max(np.linalg.norm(q - m) for q in (a, b, d)) + thick)


def wing(s, gape):
    """The joints of one wing, at rest: root, elbow, wrist and the tips of its four fingers."""
    up = 0.16 * gape
    return [TANK.chest0 + V(q) * (s, 1, 1) for q in ((0.2, 0.2, -0.3), (0.5, 0.26 + up, -0.5), (0.72, 0.86 + up * 1.6, -0.56), (1.24 + up, 0.98 + up * 2.4, -0.62),
                                                      (1.3 + up, 0.3 + up, -0.66), (1.0 + up, -0.3, -0.64), (0.56, -0.5, -0.56))]


def lord(p):
    """What lay under the ice: charred skin with fire in its cracks, ram's horns, torn wings; its ribs stand open like a
    mouth, and in there is one great eye."""
    c = Clay({"skin": "040304 0e0a0c 1c1417 2e2124 453235 624a4a 8a6d68", "flesh": "160304 330809 5a1212 82201a a83a2a cc6648",
              "horn": "0c0807 201612 3c2c22 624a38 8c7052 b89a74 e0c8a0", "bone": BONE, "wing": "0d0304 240809 42100f 641c17 8a3022 ac4c34",
              "fire": ember("5a0e02 a42a04 f0660c ffb42c fff0a0", p["fire"]), "eye": ember("7a1c02 d85a08 ffa81c ffe46a fffbd8", p["fire"]), "dark": "030203 080506 0e090b"})
    c.feel = {"skin": ("hide", 0.24), "flesh": ("sinew", 0.2), "horn": ("horn", 0.16), "bone": ("bone", 0.12), "wing": ("hide", 0.14)}
    b, gape = TANK, p["gape"]
    low, high = b.pelvis(p), b.trunk(p)

    def crack(points, out, r=0.011):
        """Fire where a thin wall along these points meets the skin; `out`: which way the skin is."""
        o = unit(V(out, float)) * 0.13
        for a, e in zip(points, points[1:]):
            web(c, a - o, e - o, e + o, r, "fire", "paint")
            web(c, a - o, e + o, a + o, r, "fire", "paint")
    # legs like a bull's: a thick thigh, a crest on the shin, a cloven hoof
    for j, s in enumerate(SIDES):
        leg = b.leg(p, j)
        hip, knee, ankle = leg[0]
        with bone(c, 0, leg):
            strands(c, hip, knee, 0.21, 0.12, "skin", 5, 1.25, 30)
            chain(c, bow(hip + (s * 0.06, -0.06, 0.13), knee + (0, 0.05, 0.1), (s * 0.02, 0, 0.07)), (0.07, 0.04), "flesh")
            crack([hip + (s * 0.17, -0.02, 0.12), hip * 0.6 + knee * 0.4 + (s * 0.15, 0, 0.13), hip * 0.4 + knee * 0.6 + (s * 0.04, 0, 0.17), knee + (s * 0.06, 0.06, 0.1)], (s, 0, 0.8))
            c.limb(knee + (0, 0.03, 0.08), knee + (s * 0.02, 0.12, 0.24), 0.05, 0.006, "horn", "hard")
        with bone(c, 1, leg):
            strands(c, knee, ankle, 0.115, 0.075, "skin", 4, 1.2)
            for t in (0.25, 0.5, 0.75):
                q = knee * (1 - t) + ankle * t
                c.limb(q + (0, 0, 0.07), q + (s * 0.01, 0.06, 0.17), 0.034, 0.006, "horn", "hard")
        with c.put(p["sole"][j], leg[1][2]):
            c.ball((0, -0.02, 0.02), (0.11, 0.1, 0.13), "skin")
            for x in (-0.062, 0.062):
                c.limb((x * 0.7, -0.06, 0.05), (x * 1.25, -0.115, 0.23), 0.075, 0.035, "horn", "hard")
    hips, belly, chest = b.hips0, V((0, 1.15, 0.07)), b.chest0
    with c.put(*low):
        c.ball(hips, (0.29, 0.18, 0.22), "skin")
        for a in range(-60, 61, 24):  # rags of its own hide hang from the hips
            way = V((sin(radians(a)), 0, cos(radians(a))))
            q = hips + way * (0.27, 1, 0.22) + (0, 0.05, 0)
            c.limb(q, q + way * 0.05 + (0, -0.34 - 0.1 * (abs(a) < 20), 0), 0.055, 0.016, "wing", "hard")
        for x in (-0.2, 0.0, 0.2):
            c.ball(hips + (x, 0.07, 0.235 - abs(x) * 0.35), (0.045, 0.05, 0.04), "bone", "hard")
        tail = [hips + q for q in ((0, 0.02, -0.18), (0.05, -0.14, -0.4), (0.16, -0.42, -0.54), (0.3, -0.66, -0.52), (0.42, -0.72, -0.4))]
        chain(c, tail, (0.1, 0.075, 0.052, 0.032, 0.012), "skin")
        c.limb(tail[-1], tail[-1] + (0.08, 0.06, 0.1), 0.045, 0.004, "horn", "hard")
    with c.put(*between(low, high)):
        c.ball(belly, (0.3, 0.27, 0.25), "skin")
        for x in (-0.11, 0.11):
            for y in (-0.13, -0.02):
                c.ball(belly + (x, y, 0.19), (0.1, 0.062, 0.075), "flesh")
        crack([belly + (0, -0.2, 0.25), belly + (0.015, -0.08, 0.27), belly + (0, 0.05, 0.27)], (0, 0, 1), 0.013)
    with c.put(*high):
        c.ball(chest + (0, 0.04, -0.06), (0.47, 0.33, 0.29), "skin")
        c.ball(chest + (0, 0.2, -0.24), (0.4, 0.26, 0.27), "skin")
        # the chest is open: a dark hole with an eye in it, ribs on both sides like teeth
        f = chest + (0, -0.06, 0.2)
        c.ball(f + (0, 0, 0.0), (0.225, 0.27, 0.13), "dark", "hard")
        c.ball(f + (0, 0.0, 0.055), (0.15, 0.155, 0.12), "eye", "hard")
        c.ball(f + (0, 0.0, 0.165), (0.026 + 0.022 * gape, 0.115, 0.03), "dark", "paint")
        wide = 0.035 + 0.1 * gape
        for s in SIDES:
            for i in range(6):
                y = 0.2 - i * 0.085
                r = (0.9, 1.0, 1.02, 1.0, 0.9, 0.74)[i]
                a, m, e = f + (s * 0.3 * r, y + 0.05, 0.02), f + (s * (0.26 * r + wide), y + 0.02, 0.19), f + (s * (0.05 + wide * 1.2), y - 0.04, 0.235)
                chain(c, [a, m, e], (0.034, 0.03, 0.006), "bone", "hard")
            c.ball(chest + (s * 0.36, 0.1, 0.1), (0.17, 0.16, 0.16), "flesh")  # what is left of the breast
            crack([chest + (s * 0.3, 0.27, 0.14), chest + (s * 0.41, 0.14, 0.24), chest + (s * 0.42, -0.03, 0.2), chest + (s * 0.36, -0.17, 0.2)], (s * 0.8, 0.2, 1), 0.014)
            crack([chest + (s * 0.41, 0.14, 0.24), chest + (s * 0.5, 0.18, 0.12)], (s * 0.6, 0.3, 1))
            crack([chest + (s * 0.12, 0.36, -0.3), chest + (s * 0.24, 0.16, -0.44), chest + (s * 0.17, -0.04, -0.4), chest + (s * 0.26, -0.22, -0.3)], (s * 0.3, 0.2, -1), 0.013)
        for i in range(6):  # a comb down the back, embers between the spines
            q = chest + (0, 0.4 - i * 0.13, -0.42 + abs(i - 1.5) * 0.025)
            c.limb(q, q + (0, 0.13, -0.2 + 0.02 * i), 0.05, 0.006, "horn", "hard")
            c.ball(q + (0, -0.06, -0.035), (0.03, 0.03, 0.035), "fire", "hard")
        # the wings: an arm, four fingers, torn skin between them
        for s in SIDES:
            root, joint, wrist, *tips = wing(s, gape)
            chain(c, [root, joint, wrist], (0.095, 0.062, 0.05), "skin")
            c.limb(wrist, wrist + (s * 0.02, 0.2, 0.06), 0.045, 0.004, "horn", "hard")
            ends = [*tips, root + (0, -0.2, 0)]
            for i, tip in enumerate(tips):
                chain(c, bow(wrist, tip, (s * 0.05, 0.05, -0.03), 4), (0.036, 0.01), "skin", "hard")
                c.limb(tip, tip + (tip - wrist) * 0.09, 0.012, 0.003, "horn", "hard")
                after = ends[i + 1]
                notch = (tip + after) / 2 * 0.72 + wrist * 0.28 if i < 3 else (tip + after) / 2 * 0.85 + wrist * 0.15
                web(c, wrist, tip, notch, 0.009, "wing")
                web(c, wrist, notch, after, 0.009, "wing")
            web(c, wrist, joint, root + (0, -0.2, 0), 0.009, "wing")
    # a heavy skull between horns that curl like a ram's, a fire burns over its brow
    with c.put(*b.skull(p)):
        h = b.head0 + (0, 0.07, -0.05)
        c.limb(h + (0, -0.12, -0.2), h + (0, 0, -0.06), 0.17, 0.13, "skin")
        c.ball(h + (0, 0.04, 0), (0.15, 0.14, 0.16), "bone", "hard")
        chain(c, [h + (0, 0.0, 0.08), h + (0, -0.05, 0.2), h + (0, -0.085, 0.27)], (0.105, 0.08, 0.058), "bone", "hard")
        down = 0.03 + 0.085 * gape
        c.ball(h + (0, -0.12 - down * 0.4, 0.13), (0.075, 0.03 + down * 0.5, 0.12), "fire", "paint")
        for s in SIDES:
            chain(c, [h + (s * 0.13, 0.055, 0.07), h + (s * 0.09, 0.085, 0.14), h + (s * 0.025, 0.045, 0.19)], (0.035, 0.034, 0.024), "bone", "hard")
            c.ball(h + (s * 0.074, 0.022, 0.142), (0.048, 0.034, 0.045), "dark", "paint")
            c.ball(h + (s * 0.07, 0.018, 0.142), (0.032, 0.018, 0.04), "fire", "hard")
            chain(c, [h + (s * 0.125, -0.06, 0.02), h + (s * 0.1, -0.13 - down * 0.6, 0.1), h + (s * 0.04, -0.15 - down, 0.23)], (0.04, 0.035, 0.028), "bone", "hard")
            for i in range(4):
                q = h + (s * (0.07 - i * 0.012), -0.105 - i * 0.008, 0.15 + i * 0.035)
                c.limb(q, q + (0, -0.05, 0.008), 0.013, 0.003, "bone", "hard")
                q = h + (s * (0.078 - i * 0.012), -0.12 - down, 0.12 + i * 0.033)
                c.limb(q, q + (0, 0.055, 0.004), 0.013, 0.003, "bone", "hard")
            horn = [h + V(q) * (s, 1, 1) for q in ((0.1, 0.12, 0.0), (0.22, 0.24, -0.06), (0.37, 0.29, -0.09), (0.5, 0.22, -0.04), (0.55, 0.08, 0.06), (0.48, -0.03, 0.17), (0.37, -0.02, 0.27), (0.34, 0.08, 0.34))]
            chain(c, horn, (0.082, 0.085, 0.08, 0.07, 0.057, 0.042, 0.024, 0.004), "horn", "hard")
            for i in range(1, 6):  # rings on them
                a, e = horn[i], horn[i + 1]
                u = unit(e - a)
                r = (0.094, 0.09, 0.08, 0.066, 0.05)[i - 1]
                for t in (0.15, 0.6):
                    c.tube(a + (e - a) * t - u * 0.012, a + (e - a) * t + u * 0.012, r - 0.012 * t, "horn")
            chain(c, [h + V(q) * (s, 1, 1) for q in ((0.05, 0.16, 0.03), (0.09, 0.32, 0.02), (0.07, 0.47, 0.07))], (0.045, 0.03, 0.004), "horn", "hard")
        c.ball(h + (0, 0.185, 0.06), (0.03, 0.05, 0.035), "fire", "hard")
    # arms with cracks of fire, hands with four claws like sickles
    for j, s in enumerate(SIDES):
        arm = b.arm(p, j)
        shoulder, elbow, fist = arm[0]
        with c.put(*high):
            c.ball(shoulder, (0.23, 0.22, 0.23), "skin")
            for i in range(3):
                q = shoulder + (s * (0.02 + i * 0.075), 0.2 - i * 0.045, -0.04)
                c.limb(q, q + (s * 0.07, 0.17 - i * 0.03, -0.05), 0.05, 0.006, "horn", "hard")
        with bone(c, 0, arm):
            strands(c, shoulder, elbow, 0.18, 0.11, "skin", 5, 1.25, 45)
            chain(c, bow(shoulder + (0, -0.06, 0.13), elbow + (0, 0.04, 0.07), (0, 0, 0.07)), (0.075, 0.035), "flesh")
            crack([shoulder + (s * 0.17, -0.02, 0.12), shoulder * 0.55 + elbow * 0.45 + (s * 0.15, 0, 0.1), elbow + (s * 0.07, 0.06, 0.09)], (s, 0, 0.7), 0.014)
        with bone(c, 1, arm):
            strands(c, elbow, fist, 0.13, 0.085, "skin", 4, 1.3)
            c.limb(elbow, elbow + (elbow - fist) * 0.42 + (0, 0.02, -0.08), 0.06, 0.006, "horn", "hard")
            crack([elbow + (s * 0.1, -0.06, 0.09), (elbow + fist) / 2 + (s * 0.1, 0, 0.09), fist + (s * 0.05, 0.06, 0.07)], (s, 0, 0.8), 0.014)
            u = unit(fist - elbow)
            out = unit(V((s, 0.1, 0.35)) - u * (V((s, 0.1, 0.35)) @ u))
            side = unit(np.cross(u, out))
            palm = fist + u * 0.05
            c.ball(palm, (0.12, 0.12, 0.13), "skin")
            for x in (-0.1, -0.033, 0.033, 0.1):
                a = palm + side * x + u * 0.07 + out * 0.04
                e = a + u * 0.11 + side * x * 0.7 + out * 0.03
                c.limb(a, e, 0.045, 0.036, "skin", "hard")
                chain(c, bow(e, e + u * 0.25 + side * x * 0.5 - out * 0.12, out * 0.06, 4), (0.038, 0.034, 0.02, 0.003), "horn", "hard")
            thumb = palm + side * 0.13 - out * 0.06
            c.limb(palm, thumb + u * 0.04, 0.05, 0.036, "skin", "hard")
            chain(c, [thumb + u * 0.04, thumb + u * 0.16 - out * 0.04, thumb + u * 0.24 - out * 0.12], (0.034, 0.024, 0.003), "horn", "hard")
    finery.lord(c, p)
    return c


import finery  # noqa: E402  (it needs what stands above)

FIGURES = {"hunter": (hunter, hunter_moves), "brute": (brute, brute_moves), "crawler": (crawler, crawler_moves),
           "shooter": (shooter, shooter_moves), "warder": (warder, warder_moves), "caller": (caller, hunter_moves), "sniper": (sniper, shooter_moves), "stalker": (stalker, hunter_moves), "bishop": (bishop, bishop_moves), "lord": (lord, brute_moves)}


# ---------- wounds, and a body cut in two ----------

GORE = "420609 7a0d10 b01c1a e0483a f6806a"  # the torn edge, bright: a body may be red already
HOLE = "0a0102 1e0305 3c070a 640d10"  # its inside, dark
# where (the chest, or a side's thigh from hip to knee), from its middle, how large
WOUNDS = {"hunter": [("chest", (0.1, 0.02, 0.12), 0.085), ("chest", (-0.2, 0.14, 0.06), 0.06), ("chest", (-0.13, -0.02, -0.06), 0.07),
                     (0, (-0.07, 0.0, 0.05), 0.06), (1, (0.07, -0.05, 0.05), 0.055)],
          "brute": [("chest", (0.27, 0.1, 0.2), 0.11), ("chest", (-0.3, -0.12, 0.14), 0.095), ("chest", (0.12, -0.28, 0.12), 0.085), ("chest", (-0.24, 0.16, -0.24), 0.1),
                    (0, (-0.1, 0.0, 0.1), 0.085), (1, (0.1, -0.05, 0.08), 0.075)],
          "shooter": [("chest", (0.1, 0.03, 0.15), 0.07), ("chest", (-0.12, -0.08, 0.14), 0.062), ("chest", (0.17, -0.14, 0.03), 0.055),
                      (0, (-0.03, 0.0, 0.11), 0.055), (1, (0.04, -0.05, 0.1), 0.055)],
          "crawler": [("chest", (0.09, 0.11, 0.08), 0.06), ("chest", (-0.12, 0.08, -0.03), 0.055), ("chest", (0.02, 0.12, -0.14), 0.05)]}
WOUNDS |= {"sniper": WOUNDS["shooter"], "stalker": WOUNDS["hunter"], "warder": WOUNDS["shooter"], "caller": WOUNDS["hunter"][:3], "bishop": WOUNDS["hunter"][:3], "lord": WOUNDS["brute"]}
CUTS = {"hunter": ((0.0, -0.03, 0.0), (0.85, 1.0, 0.0), (0.0, -0.02, -0.075)), "brute": ((0.0, -0.16, 0.0), (0.4, 1.0, 0.0), (0.0, -0.16, -0.14)),
        "shooter": ((0.0, -0.05, 0.0), (0.8, 1.0, 0.0), (0.0, -0.04, -0.06)), "crawler": ((0.0, 0.0, 0.0), (1.0, 0.2, 0.0), (0.0, 0.03, 0.0))}  # a point of the plane, to where the upper part is, the spine; from the chest


class Spider:
    """The forepart of the eight-legged one, asked for as if it were a chest."""
    chest0 = THORAX

    @staticmethod
    def trunk(p):
        return crawler_frames(p)[0]


CUTS |= {"sniper": CUTS["shooter"], "stalker": CUTS["hunter"], "warder": CUTS["shooter"], "caller": CUTS["hunter"], "bishop": CUTS["hunter"], "lord": CUTS["brute"]}
BODIES = {"lord": TANK, "sniper": SEALED, "stalker": HORNED, "warder": SEALED, "caller": HORNED, "bishop": HORNED, "hunter": HORNED, "brute": TANK, "shooter": SEALED, "crawler": Spider}


def limbs(b, name, p):
    """The arms, or all legs of a spider: joint after joint."""
    if name == "crawler":
        return [list(q) for q in p["legs"]]
    out = []
    for j in (0, 1):
        a, e, w = b.arm(p, j)[1]
        out.append([a, e, w, w + unit(p["reach"][j] if "reach" in p else w - e) * 0.35])
    for s in SIDES if name == "lord" else ():
        root, joint, wrist, *tips = (at(b.trunk(p), q) for q in wing(s, p["gape"]))
        out += [[root, joint, wrist, tip, (tip + wrist) / 2] for tip in tips] + [[root, (tips[3] + wrist) / 2, (tips[2] + tips[3]) / 2, (tips[1] + tips[2]) / 2, (tips[0] + tips[1]) / 2]]
    return out


def carve(c, away, spare=()):
    """Takes away what `away` covers (a distance, negative inside) from every part but the spared ones."""
    c.parts = [part if k in spare else ((lambda f: lambda p: np.maximum(f(p), -away(p)))(part[0]), *part[1:]) for k, part in enumerate(c.parts)]


def along(c, line, near=0.13):
    """Which parts have their middle beside the line."""
    def far(m):
        return min(np.linalg.norm(m - a - np.clip((m - a) @ (b - a) / max((b - a) @ (b - a), 1e-9), 0, 1) * (b - a)) for a, b in zip(line, line[1:]))
    return {k for k, (m, _r) in enumerate(c.balls) if far(m) < near}


def drop(c, gone):
    keep = [k for k in range(len(c.parts)) if k not in gone]
    c.parts, c.balls, c.homes = ([q[k] for k in keep] for q in (c.parts, c.balls, c.homes))


def hurt(c, name, p, what):
    """What fights did to a finished figure: "wound", or cut in two, of which "lower" or "upper" is left. All of it goes
    along with the pose. First everything is carved, then painted."""
    for title, shades in (("gore", GORE), ("hole", HOLE), ("open bone", BONE)):
        c.names.append(title)
        c.ramps.append(hexes(shades))
        c.glows.append(False)
    c.feel = {**c.feel, "gore": ("sinew", 0.16)}
    b = BODIES[name]
    chest = b.trunk(p)
    spots = []
    for where, by, r in WOUNDS[name]:
        if where == "chest":
            spots.append((at(chest, b.chest0 + by), r))
        else:
            hip, knee = b.leg(p, where)[1][:2]
            spots.append((hip * 0.55 + knee * 0.45 + b.pelvis(p)[0] @ V(by), r))
    for q, r in spots:
        carve(c, lambda x, q=q, r=r: np.linalg.norm(x - q, axis=1) - r)
    if what != "wound":
        point, way, spine = CUTS[name]
        n, o, up = chest[0] @ unit(V(way)), at(chest, b.chest0 + point), chest[0][:, 1]
        skull = b.skull(p)[1] if name != "crawler" else V((9.0, 9.0, 9.0))  # a spider's head is cut along with the rest
        head = {k for k, home in enumerate(c.homes) if home and np.allclose(home[1], skull)}  # it hangs or turns past the plane, and still belongs to the upper part
        gone, whole = (set(), head) if what == "upper" else (head, set())
        for line in limbs(b, name, p):  # an arm goes with its shoulder, or its hand would hang in the air
            a = line[0]
            arm = along(c, line, {"brute": 0.2, "lord": 0.2, "crawler": 0.07}.get(name, 0.13))
            if ((a - o) @ n > 0) == (what == "upper"):
                whole |= arm
            else:
                gone |= arm
        if what == "lower":
            carve(c, lambda x: np.maximum(-((x - o) @ n), -0.3 - (x - o) @ up) if name != "crawler" else -((x - o) @ n), whole)  # below the hips nothing: a knee may be raised that far
        else:
            carve(c, lambda x: (x - o) @ n, whole)
        drop(c, gone - whole)
        side = unit(np.cross(n, (0, 0, 1.0)))
        c.box(o, (0.6, 0.012, 0.6), "gore", "paint", 0.001, rot=np.stack([side, n, np.cross(side, n)], 1))
        c.ball(at(chest, b.chest0 + spine), 0.034, "open bone", "paint")
    for q, r in spots:
        c.ball(q, r * 1.3, "gore", "paint")
        c.ball(q, r * 1.05, "hole", "paint")
    return c


FLIES = 7  # pictures of the upper part turning over once; one more shows it on the floor


def upper(name, i, fine=2, sharp=2):
    """The upper part of one cut in two, as it flies, or as it lies."""
    shape, moves = FIGURES[name]
    p = moves("pain", 0)
    p["fire"] = 0.0
    p["gape"] = 1.0
    c = hurt(shape(p), name, p, "upper")
    w, h, foot = ROOM
    lies = i == FLIES
    r = turn("z", 118 if lies else -360 / FLIES * i)
    img = c.statue(w * fine, h * fine, 32.0 * fine, 0, (r, V((0, 1.7, 0)) - r @ at(BODIES[name].trunk(p), BODIES[name].chest0 + (0, 0.2, 0.1))), foot=foot * fine,
                   scale=sharp, feel=c.feel, pitch=ABOVE if lies else LEVEL)
    img = tidy(img, 40)
    return outline(img), rim(c.relief, img)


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


LEVEL, ABOVE = -4.0, -24.0  # how it is looked at: a living one nearly level, one that lies on the floor from above
ROOM = (200, 124, 24)  # a picture is drawn on this many pixels (at 32 to the metre), its feet so high above the edge


def picture(name, move, i, yaw=0, fine=2, sharp=2, what="whole"):
    """One frame and its relief on a sheet with room all round: `fine` times 32 pixels to the metre. `what`: see hurt()."""
    if what == "upper":
        return upper(name, i, fine, sharp)
    n = FRAMES[move]
    t = i / n if move == "walk" else (i + 1) / n if move == "wind" else i / max(1, n - 1)
    shape, moves = FIGURES[name]
    if move == "idle":  # it breathes and looks to both sides
        p = moves("idle", 0.5 - 0.5 * cos(2 * pi * i / n))
        for part, far in (("skull", 24.0), ("chest", 5.0)):
            if part in p:
                p[part] = p[part] + V((far * sin(2 * pi * i / n), 0, 0, 0))
    elif move == "pain":  # two kinds, each struck and then half recovered
        p = moves("pain", 0.0 if i < 2 else 1.0)
        if i % 2:
            rest = moves("idle", 0.0)
            p = {k: blend(q, rest[k], 0.45) if k in rest else q for k, q in p.items()}
    else:
        p = moves(move, t)
    figure = shape(p) if what == "whole" else hurt(shape(p), name, p, what)
    dying = move.startswith("death")
    w, h, foot = ROOM
    img = figure.statue(w * fine, h * fine, 32.0 * fine, yaw, foot=foot * fine, scale=sharp, feel=figure.feel, pitch=LEVEL + (ABOVE - LEVEL) * smooth(t * 1.3) if dying else LEVEL, floor=dying)
    img = tidy(img, 40 if what == "lower" else 16)
    return outline(img), rim(figure.relief, img)


def tidy(img, least=16):
    """Without the specks that hang loose where the floor or a limb hides the rest."""
    a = np.array(img)
    left = {(y, x) for y, x in np.argwhere(a[..., 3] > 0).tolist()}
    while left:
        island, edge = set(), [left.pop()]
        while edge:
            y, x = edge.pop()
            island.add((y, x))
            for q in ((y + j, x + i) for j in (-1, 0, 1) for i in (-1, 0, 1)):
                if q in left:
                    left.remove(q)
                    edge.append(q)
        if len(island) < least:
            for q in island:
                a[q] = 0
    return Image.fromarray(a)


def _strip(job):
    return picture(*job)


def ring():
    """assets/sprites/halo.png, and where the ring stands in every picture of the bishop: data/halo.json (metres of the figure)."""
    out, n, size = Path(__file__).resolve().parent.parent, 12, 88
    row, relief = Image.new("RGBA", (size * n, size)), Image.new("RGB", (size * n, size), (128, 128, 0))
    for k in range(n):
        c = halo(k, n)
        img = c.statue(size, size, 64.0, 0, foot=size // 2 - 51, scale=2, feel=c.feel, pitch=0)
        row.paste(outline(img), (k * size, 0))
        relief.paste(rim(c.relief, img), (k * size, 0))
    row.save(out / "assets/sprites/halo.png")
    relief.save(out / "assets/sprites/halo_n.png")
    where = []
    for move in ("idle", "walk", "wind", "strike", "pain"):
        for i in range(FRAMES[move]):
            t = i / FRAMES[move] if move == "walk" else (i + 1) / FRAMES[move] if move == "wind" else i / (FRAMES[move] - 1)
            p = bishop_moves(move, 0.5 - 0.5 * cos(2 * pi * i / FRAMES[move]) if move == "idle" else t)
            where.append([round(float(q), 3) for q in at(HORNED.skull(p), HORNED.head0 + V((0, 0.05, 0)) + HALO)])
    (out / "data/halo.json").write_text(json.dumps(where) + "\n", encoding="utf-8", newline="\n")


def main(args):
    if args == ["ring"]:
        return ring()
    option = {a.split("=")[0]: a.split("=")[1] for a in args if a.startswith("--")}
    where, name = [a for a in args if not a.startswith("--")]
    fine, sharp, zoom = int(option.get("--fine", 1)), int(option.get("--sharp", 1)), int(option.get("--zoom", 3))
    moves = option.get("--only", ",".join(FRAMES)).split(",")
    what = option.get("--what", "whole")
    yaws = [int(y) for y in option.get("--yaw", "0").split(",")]
    lines = []
    for m in moves:
        m, _, some = m.partition(":")
        a, _, z = some.partition("-")
        span = range(int(a), int(z or a) + 1) if some else range(FRAMES[m])
        lines += [[(name, m, i, y, fine, sharp, what) for i in span] for y in (yaws if not m.startswith("death") else [0])]
    with ProcessPoolExecutor(8) as pool:
        done = iter(list(pool.map(_strip, [j for line in lines for j in line])))
    rows = [[next(done) for _ in line] for line in lines]
    half, up, down = 0, 0, 0  # what all of them need
    w, h, foot = (k * fine for k in ROOM)
    for img, _relief in (q for row in rows for q in row):
        x0, y0, x1, y1 = img.getbbox()
        half, up, down = max(half, w // 2 - x0, x1 - w // 2), max(up, h - foot - y0), max(down, y1 - (h - foot))
    print(name, "half", half, "up", up, "down", down, "of", w // 2, h - foot, foot)
    box = (w // 2 - half, h - foot - up, w // 2 + half, h - foot + down)
    size = (box[2] - box[0], box[3] - box[1])
    out = Image.new("RGBA", (size[0] * max(map(len, rows)), size[1] * len(rows)), (46, 44, 60, 255))
    for y, row in enumerate(rows):
        for x, (img, relief) in enumerate(row):
            out.alpha_composite(lamps(img, relief).crop(box), (x * size[0], y * size[1]))
    out.resize((out.width * zoom, out.height * zoom), 0).convert("RGB").save(where)
    return None


if __name__ == "__main__":
    main(sys.argv[1:])
