"""What makes the monsters worth a second look: chains, trophies, seams, candles, rivets, laid over the figures of
figures.py and make_monsters.py. Each of them has the same number of parts in every pose."""
from math import cos, pi, radians, sin

import numpy as np

import figures as F
from bones import SIDES, at, between, bone, unit
from clay import hexes, turn

V = np.array
IRON = "0c0b0c 1f1c1c 38322f 57493f 7d6450 a88a6c d6bd98"
STEEL = "090b0d 1a1f23 323a40 515c63 78858b a5b1b4 d2dada"
RAG = "120504 270c09 43160f 63241a 86382a"
PAPER = "2a2114 5a4a30 94805a c4b088 e8dab4"
WAX = "4a3a24 8a7448 c4ac78 ece0b0"


def new(c, title, shades, feel=("metal", 0.12), glows=False):
    c.names.append(title)
    c.ramps.append(hexes(shades))
    c.glows.append(glows)
    if not hasattr(c, "feel"):
        c.feel = {}
    c.feel = {**c.feel, title: feel}


def lit(c, title, shades, fire):
    got = F.ember(shades, fire)
    new(c, title, got[1] if isinstance(got, tuple) else got, ("bone", 0.05), isinstance(got, tuple))


def chained(c, points, mat, r=0.0065, link=0.036):
    """A chain along points: every second link stands on edge."""
    points = [V(q, float) for q in points]
    way = [points[0]]
    for a, e in zip(points, points[1:]):
        n = max(1, round(np.linalg.norm(e - a) / link))
        way += [a + (e - a) * i / n for i in range(1, n + 1)]
    for i, (a, e) in enumerate(zip(way, way[1:])):
        u = unit(e - a)
        p = np.cross(u, (0.31, 0.2, 0.93))
        p /= np.linalg.norm(p)
        w = (p if i % 2 else np.cross(u, p)) * r * 1.7
        for k in SIDES:
            c.limb(a + w * k - u * r, e + w * k + u * r, r, r, mat, "hard")


def skull(c, m, r, mat="bone", dark="dark", frame=None):
    """A small skull that looks along z of `frame`."""
    t = np.eye(3) if frame is None else frame
    q = lambda *w: V(m, float) + t @ (V(w, float) * r)  # noqa: E731
    c.ball(q(0, 0, 0), (r, r * 1.02, r * 1.05), mat, "hard", t)
    c.box(q(0, -0.85, 0.35), (r * 0.52, r * 0.42, r * 0.52), mat, edge=r * 0.2, rot=t)
    for k in SIDES:
        c.ball(q(k * 0.4, -0.02, 0.92), (r * 0.28, r * 0.3, r * 0.32), dark, "paint", t)
    c.ball(q(0, -0.42, 1.0), (r * 0.13, r * 0.22, r * 0.26), dark, "paint", t)
    for x in (-0.26, 0.0, 0.26):
        c.limb(q(x, -0.75, 0.88), q(x, -1.15, 0.86), r * 0.045, r * 0.045, dark, "paint")


def candle(c, foot, tall, r, wax="wax", flame="flame"):
    foot = V(foot, float)
    c.limb(foot, foot + (0, tall, 0), r * 1.1, r, wax, "hard")
    for a, k in ((0.4, 0.55), (2.5, 0.8), (4.4, 0.4)):  # it has run down
        q = foot + (cos(a) * r * 0.95, tall, sin(a) * r * 0.95)
        c.limb(q, q - (0, tall * k, 0), r * 0.36, r * 0.44, wax, "hard")
    c.limb(foot + (0, tall + r * 0.9, 0), foot + (0, tall + r * 4.2, 0), r * 0.68, r * 0.08, flame, "hard")


def seal(c, top, long, way, paper="paper", wax="ruby"):
    """A strip of written paper under a blob of wax. `way`: where it looks."""
    top, way = V(top, float), unit(V(way, float))
    side = unit(np.cross((0, 1, 0), way))
    for x in (-0.013, 0.0, 0.013):
        F.chain(c, [top + side * x, top + side * x + (0, -long * 0.5, 0) + way * 0.012, top + side * x * 1.1 + (0, -long * (1.0 - 9 * abs(x)), 0) + way * 0.004], (0.0095, 0.0095), paper, "hard")
    for i in range(4):
        q = top + (0, -long * (0.24 + 0.16 * i), 0) + way * 0.02
        c.limb(q - side * 0.013, q + side * (0.013 - 0.005 * (i % 2)), 0.0028, 0.0028, "dark", "paint")
    c.ball(top + way * 0.008, (0.021, 0.021, 0.014), wax, "hard")


# ---------- the tank and what lies under the ice ----------

def brute(c, p):
    new(c, "iron", IRON)
    new(c, "bone", F.BONE, ("bone", 0.12))
    new(c, "copper", "1c0a04 4a2210 7e4020 b0643a dc946a f4c8a0")
    b = F.TANK
    low, high = b.pelvis(p), b.trunk(p)
    hips, chest, head, belly = b.hips0, b.chest0, b.head0, V((0, 1.15, 0.07))
    with c.put(*b.skull(p)):  # horns of iron, a ring in the grating, more slits
        for s in SIDES:
            F.chain(c, [head + (s * 0.1, 0.085, 0.02), head + (s * 0.2, 0.125, 0.06), head + (s * 0.235, 0.19, 0.16), head + (s * 0.2, 0.235, 0.25)], (0.04, 0.034, 0.022, 0.004), "trim", "hard")
            for t in (0.35, 0.75):
                m = head + (s * (0.1 + 0.1 * t), 0.085 + 0.04 * t, 0.02 + 0.04 * t)
                c.tube(m - V((s, 0.4, 0.4)) * 0.008, m + V((s, 0.4, 0.4)) * 0.008, 0.045, "iron")
            for y in (0.055, 0.085):
                c.limb(head + (s * 0.03, y, 0.15), head + (s * 0.075, y + 0.02, 0.128), 0.0055, 0.0055, "dark", "paint")
            c.ball(head + (s * 0.105, -0.06, 0.12), 0.013, "trim", "hard")
    with c.put(*high):
        for s in SIDES:  # pipes from the chimneys over the shoulder into the furnace
            way = [chest + q for q in ((s * 0.16, 0.36, -0.3), (s * 0.24, 0.42, -0.08), (s * 0.27, 0.34, 0.2), (s * 0.25, 0.14, 0.37), (s * 0.19, 0.0, 0.4))]
            F.chain(c, way, (0.026, 0.026), "copper", "hard")
            for q in way[1:]:
                c.ball(q, 0.036, "iron", "hard")
            for i in range(5):  # rivets along the breast plate
                c.ball(F.on_ball(chest, (0.548, 0.378, 0.383), s * (22 + 14 * i), 0.47 - 0.05 * i, 0.004), 0.0135, "trim", "hard")
        for x, y, a in ((-0.31, -0.02, 24), (0.36, 0.02, -30)):  # blows it has taken
            q = F.on_ball(chest, (0.545, 0.375, 0.38), x * 130, y, 0.004)
            for d in (-0.03, 0.0, 0.03):
                w = V((sin(radians(a)), cos(radians(a)), 0)) * (0.075 - abs(d))
                c.limb(q + (d, 0, 0) - w, q + (d, 0, 0) + w, 0.0065, 0.003, "dark", "paint")
        for s, y, z in ((-1, 0.34, -0.44), (1, 0.27, -0.5)):  # skulls on the spikes of its back
            skull(c, chest + (s * 0.075, y + 0.09, z - 0.04), 0.052, frame=turn("y", 180 - s * 30))
    with c.put(*low):  # a chain round the hips, skulls on it, rags
        ring = [F.on_ball(hips + (0, 0.05, 0.01), (0.4, 0.2, 0.345), a, 0.0) - (0, 0.04 * abs(sin(radians(a * 3))), 0) for a in range(-120, 121, 20)]
        chained(c, ring, "iron", 0.0105, 0.062)
        for a, drop in ((-34, 0.12), (0, 0.15), (34, 0.11)):
            m = F.on_ball(hips + (0, 0.02, 0.01), (0.42, 0.2, 0.36), a, 0.0)
            chained(c, [m, m - (0, drop - 0.05, 0)], "iron", 0.007, 0.04)
            skull(c, m - (0, drop, -0.012), 0.05, frame=turn("y", a))
    for j, s in enumerate(SIDES):
        arm, leg = b.arm(p, j), b.leg(p, j)
        shoulder, elbow, fist = arm[0]
        with bone(c, 1, arm):  # fire in slits of the forearm, thorns on the knuckles, a shackle
            u = unit(fist - elbow)
            out = V((s, 0.1, 0.35)) - u * (V((s, 0.1, 0.35)) @ u)
            out = unit(out)
            side = unit(np.cross(u, out))
            m = elbow + (fist - elbow) * 0.48
            for x in (-0.07, 0.0, 0.07):
                q = m + out * (0.206 - abs(x) * 0.35) + side * x
                c.limb(q - u * 0.085, q + u * 0.085, 0.017, 0.017, "dark", "paint")
                c.limb(q - u * 0.07, q + u * 0.07, 0.0085, 0.0085, "fire", "paint")
            for x in (-0.115, -0.04, 0.04, 0.115):
                q = fist + side * x + u * 0.1 + out * 0.12
                c.limb(q, q + out * 0.075 + u * 0.02, 0.023, 0.003, "trim", "hard")
            q = elbow + (fist - elbow) * 0.9 - out * 0.03
            c.tube(q - u * 0.022, q + u * 0.022, 0.185, "iron", inner=0.14)
            chained(c, [q + side * 0.17, q + side * 0.185 - (0, 0.1, 0), q + side * 0.18 - (0, 0.2, 0)], "iron", 0.0095, 0.055)
        with bone(c, 0, leg):
            hip, knee = leg[0][:2]
            mid = (hip + knee) / 2
            for y in (0.13, 0.04, -0.06):
                c.ball(mid + (s * 0.19, y, 0.12), 0.0145, "trim", "hard")
        with bone(c, 1, leg):
            knee, ankle = leg[0][1:3]
            shin = (knee + ankle) / 2 + (0, -0.03, 0)
            for x in (-0.05, 0.0, 0.05):
                c.limb(shin + (s * 0.03 + x, 0.07, 0.178 - abs(x) * 0.4), shin + (s * 0.03 + x, -0.05, 0.178 - abs(x) * 0.4), 0.008, 0.008, "dark", "paint")


def lord(c, p):
    new(c, "iron", IRON)
    new(c, "gold", "1c0c06 4a2a10 8a5a18 c08a2a e8bc50 ffe89c", ("metal", 0.1))
    b, gape = F.TANK, p["gape"]
    low, high = b.pelvis(p), b.trunk(p)
    hips, chest = b.hips0, b.chest0
    with c.put(*high):  # the irons that held it: a collar, two torn chains
        ring = [chest + (sin(a) * 0.235, 0.27 + 0.02 * cos(a), -0.03 + cos(a) * 0.235) for a in np.linspace(0, 2 * pi, 17)]
        F.chain(c, ring, (0.032, 0.032), "iron", "hard")
        for i in range(0, 16, 2):
            q = ring[i]
            c.limb(q, q + unit(q - chest - (0, 0.27, -0.03)) * 0.085, 0.02, 0.003, "iron", "hard")
        for s in SIDES:
            a = chest + (s * 0.2, 0.25, 0.1)
            chained(c, [a, a + (s * 0.09, -0.16, 0.14), a + (s * 0.13, -0.36, 0.17), a + (s * 0.12, -0.5 - 0.1 * (s > 0), 0.16)], "iron", 0.0125, 0.07)
            for i in range(4):  # small teeth round the eye
                w = radians(40 + 33 * i)
                q = chest + (s * sin(w) * 0.215, -0.06 + cos(w) * 0.235, 0.29)
                c.limb(q, q + (-s * sin(w) * 0.085, -cos(w) * 0.085, 0.035), 0.016, 0.002, "bone", "hard")
            for i in range(5):  # horny scales down the flank
                q = F.on_ball(chest + (0, 0.04, -0.06), (0.47, 0.33, 0.29), s * (92 + 9 * (i % 2)), 0.5 - 0.27 * i)
                c.limb(q, q + (s * 0.06, 0.045, -0.02), 0.036, 0.005, "horn", "hard")
    with c.put(*b.skull(p)):  # more eyes over the brow, gold on the horns, a beard of bone
        h = b.head0 + (0, 0.07, -0.05)
        for s in SIDES:
            for x, y, z, r in ((0.048, 0.108, 0.142, 0.017), (0.088, 0.122, 0.108, 0.013), (0.028, 0.142, 0.112, 0.011)):
                c.ball(h + (s * x, y, z), r * 1.6, "dark", "paint")
                c.ball(h + (s * x, y, z + 0.004), r, "eye", "hard")
            for (x, y, z), r in (((0.3, 0.27, -0.077), 0.094), ((0.515, 0.18, -0.014), 0.076)):
                m = h + (s * x, y, z)
                d = unit(V((s * 0.15, 0.03 if x < 0.4 else -0.12, 0.02 if x < 0.4 else 0.07)))
                c.tube(m - d * 0.02, m + d * 0.02, r, "gold")
            down = 0.03 + 0.085 * gape
            for i in range(4):
                q = h + (s * (0.1 - i * 0.024), -0.14 - down * (0.6 + 0.12 * i), 0.09 + i * 0.045)
                c.limb(q, q + (s * 0.012, -0.075 - 0.02 * (i == 3), 0.012), 0.017, 0.002, "bone", "hard")
    with c.put(*low):  # skulls of those who came before
        for i, x in enumerate((-0.27, -0.14, 0.0, 0.14, 0.27)):
            m = hips + (x, 0.02 - 0.035 * (i % 2), 0.27 - abs(x) * 0.5)
            skull(c, m, 0.048, frame=turn("y", x * 160))
        chained(c, [hips + (x, 0.085, 0.275 - abs(x) * 0.45) for x in (-0.31, -0.15, 0.0, 0.15, 0.31)], "iron", 0.0095, 0.055)
    for j, s in enumerate(SIDES):
        arm, leg = b.arm(p, j), b.leg(p, j)
        shoulder, elbow, fist = arm[0]
        with bone(c, 0, arm):  # thorns down the arm
            for i in range(3):
                q = shoulder + (elbow - shoulder) * (0.35 + 0.2 * i) + (s * 0.13, 0, -0.06)
                c.limb(q, q + (s * 0.09, 0.05, -0.05), 0.03, 0.003, "horn", "hard")
        with bone(c, 1, arm):
            u = unit(fist - elbow)
            side = unit(np.cross(u, (0.1, 0.2, 1.0)))
            m = elbow + (fist - elbow) * 0.82
            c.tube(m - u * 0.034, m + u * 0.034, 0.128, "iron")
            for k in (-0.04, 0.04):
                c.tube(m + u * (k - 0.007), m + u * (k + 0.007), 0.14, "iron")
            chained(c, [m + side * s * 0.13, m + side * s * 0.15 - (0, 0.13, 0), m + side * s * 0.14 - (0, 0.27, 0)], "iron", 0.0115, 0.064)
            for i in range(3):
                q = elbow + (fist - elbow) * (0.2 + 0.17 * i) - (0, 0, 0.09)
                c.limb(q, q - u * 0.05 - (0, 0, 0.085), 0.028, 0.003, "horn", "hard")
        with bone(c, 0, leg):
            hip, knee = leg[0][:2]
            for i in range(3):
                q = hip + (knee - hip) * (0.35 + 0.2 * i) + (s * 0.14, 0, 0.02)
                c.limb(q, q + (s * 0.075, 0.05, 0.02), 0.034, 0.004, "horn", "hard")


# ---------- the eight-legged one ----------

def crawler(c, p):
    new(c, "web", "3a3428 6e6450 a89c80 dcd2b4", ("bone", 0.06))
    fore, hind, head_at = F.crawler_frames(p)
    thorax, belly = F.THORAX, V((0, 0.55, -0.29))
    with c.put(*hind):
        k = p["swell"]
        for i in range(12):  # hot blisters between the ribs
            a, h = -80 + 160 * (i * 7 % 12) / 11, 0.75 - 0.22 * (i % 6)
            c.ball(F.on_ball(belly, V((0.215, 0.19, 0.28)) * k, a, h, 0.002), 0.017 + 0.006 * (i % 3), "eye", "hard")
        for i in range(5):  # a second row of thorns on both sides of the ridge
            z = -0.2 + i * 0.09
            r = (1 - (z / 0.312) ** 2) ** 0.5
            for s in SIDES:
                q = belly + (s * 0.14 * r, 0.175 * r, z)
                c.limb(q, q + (s * 0.055, 0.06, -0.05), 0.02, 0.002, "shell", "hard")
        for a in (-0.09, 0.0, 0.1):  # threads that trail from its end
            q = belly + (a * 0.4, -0.07, -0.33)
            F.chain(c, [q, q + (a * 0.4, -0.1, -0.09), q + (a, -0.24, -0.1), q + (a * 1.3, -0.36, -0.17)], (0.006, 0.003), "web", "hard")
    with c.put(*fore):  # a skull drawn on its shield by nature, small thorns round the rim
        top = lambda x, z: thorax + V((x, 0.142 * max(0.0, 1 - (x / 0.2) ** 2 - (z / 0.24) ** 2) ** 0.5 - 0.004, z))  # noqa: E731
        for s in SIDES:
            c.ball(top(s * 0.05, 0.03), (0.034, 0.02, 0.036), "belly", "paint")
            F.chain(c, [top(s * 0.105, 0.09), top(s * 0.125, 0.0), top(s * 0.08, -0.075), top(s * 0.03, -0.1)], (0.0085, 0.006), "fang", "paint")
            for i in range(5):
                a = radians(35 + 27 * i)
                q = thorax + (s * sin(a) * 0.188, 0.01, cos(a) * 0.226)
                c.limb(q, q + (s * sin(a) * 0.05, 0.02, cos(a) * 0.05), 0.0165, 0.002, "shell", "hard")
        for x in (-0.034, -0.012, 0.012, 0.034):
            c.limb(top(x, -0.075), top(x, -0.115), 0.0055, 0.004, "fang", "paint")
    with c.put(*head_at):
        head = thorax + (0, 0.02, 0.23)
        gape = 0.06 * p["gape"]
        for s in SIDES:
            for i in range(4):  # teeth between the fangs, bristles on the brow
                q = head + (s * (0.012 + 0.02 * i), -0.06 + 0.004 * i, 0.088 - 0.008 * i)
                c.limb(q, q + (s * gape * 0.3, -0.036 + 0.005 * i, 0.014), 0.0085, 0.0015, "fang", "hard")
                q = F.on_ball(head, (0.13, 0.105, 0.115), s * (12 + 25 * i), 0.72)
                c.limb(q, q + (s * 0.012, 0.05, 0.022), 0.007, 0.0015, "leg", "hard")
    for (n, s, _angle, _long), (_root, knee, shin, tip) in zip(F.LEGS, p["legs"]):  # hair on the legs, rings of shell
        root = F.crawler_root(fore, n, s)
        out, up = unit(tip - root), unit(knee - (root + tip) / 2)
        for a, e, r in ((root, knee, 0.038), (knee, shin, 0.03)):
            u = unit(e - a)
            for i in range(5):
                q = a + (e - a) * (0.18 + 0.16 * i)
                w = unit(np.cross(u, up)) * (-1) ** i
                c.limb(q + w * r * 0.7, q + w * (r + 0.04) + out * 0.012, 0.0055, 0.0012, "leg", "hard")
            m = a + (e - a) * 0.5 + (up * 0.05 if r > 0.035 else out * 0.02)
            c.tube(m - u * 0.012, m + u * 0.012, r + 0.008, "shell")


# ---------- the sealed ones ----------

def suit(c, p):
    """What all three of them carry."""
    new(c, "brass", "1c0e04 4a2c0c 86581c c08c38 ecc470 fff0b8", ("metal", 0.1))
    new(c, "hazard", "2a1c04 5c4008 94690e c4921c e8bc44", ("metal", 0.1))
    b = F.SEALED
    low, high, top = b.pelvis(p), b.trunk(p), b.skull(p)
    waist, chest, head = b.hips0, b.chest0, b.head0
    with c.put(*high):
        for s in SIDES:  # plates on the shoulders with a stripe, screws
            m = chest + (s * 0.262, 0.115, 0)
            for i, (reach, up) in enumerate(((52, 0.9), (48, 0.3))):
                c.plate(m, V((0.128, 0.122, 0.128)) - 0.006 * i, "steel", (s, up, 0.12), reach, thick=0.013)
            for a in (-40, 0, 40):
                c.ball(m + unit(V((s * 0.8, 0.55, sin(radians(a)) * 0.9))) * 0.128, 0.0105, "rubber", "hard")
            for k in (-1, 0, 1):
                q = m + unit(V((s * 0.62, 0.8, k * 0.34))) * 0.128
                c.limb(q - (s * 0.012, 0, 0.012), q + (s * 0.014, -0.008, 0.012), 0.0095, 0.0095, "hazard", "paint")
        q = chest + (0.055, -0.005, 0.233)  # the dials have hands, lamps under them
        c.ball(q, (0.011, 0.011, 0.004), "volt", "hard")
        for i in range(4):
            c.ball(chest + (-0.066 + i * 0.022, -0.066, 0.222), 0.0062, "volt" if i % 2 else "brass", "hard")
        for s in SIDES:
            F.chain(c, [chest + (s * 0.085, -0.06, 0.2), chest + (s * 0.135, -0.13, 0.2), chest + (s * 0.17, -0.16, 0.12), chest + (s * 0.19, -0.1, -0.02)], (0.0105, 0.0105), "brass" if s > 0 else "rubber", "hard")
        k = chest + (-0.17, -0.02, 0.187)  # a knife on the strap, its handle down
        c.box(k, (0.02, 0.06, 0.012), "rubber", edge=0.006, rot=turn("z", 6))
        c.limb(k + (0.005, 0.065, 0.004), k + (0.012, 0.13, 0.002), 0.0115, 0.0125, "strap", "hard")
        c.box(k + (0.006, 0.066, 0.002), (0.024, 0.006, 0.012), "brass", edge=0.003)
        for y in (-0.13, -0.02, 0.09):  # ribs and a gauge on the tank
            c.tube(chest + (0, y, -0.27), chest + (0, y + 0.012, -0.27), 0.121, "steel")
        c.box(chest + (0.02, 0.03, -0.386), (0.05, 0.035, 0.008), "hazard", edge=0.004)
        c.limb(chest + (0.02, 0.05, -0.396), chest + (0.02, 0.012, -0.396), 0.0055, 0.003, "rubber", "paint")
    with c.put(*top):
        for s in SIDES:  # screws round the window, a hose along the jaw, vents
            for a in (25, 70, 110, 155):
                w = radians(a)
                c.ball(head + (s * sin(w) * 0.123, cos(w) * 0.1, 0.13 - 0.035 * abs(sin(w))), 0.0085, "brass", "hard")
            for i in range(3):
                c.limb(head + (s * 0.13, -0.055 - 0.02 * i, 0.075 - 0.01 * i), head + (s * 0.095, -0.075 - 0.02 * i, 0.125 - 0.01 * i), 0.0055, 0.0055, "rubber", "paint")
            c.tube(head + (s * 0.182, 0, 0), head + (s * 0.196, 0, 0), 0.03, "brass")
        F.chain(c, F.bow(head + (0, 0.17, 0.07), head + (0, 0.1, -0.15), (0, 0.045, 0), 5), (0.013, 0.013), "rubber", "hard")
        c.limb(head + (-0.13, 0.08, -0.06), head + (-0.155, 0.3, -0.09), 0.0058, 0.0035, "steel", "hard")  # an antenna
        c.ball(head + (-0.155, 0.3, -0.09), 0.0085, "volt", "hard")
    with c.put(*low):  # grenades and a lamp on the belt
        for x in (-0.052, 0.062):
            q = waist + (x * 1.25, -0.055, 0.212)
            c.ball(q, (0.024, 0.032, 0.024), "tank", "hard")
            c.tube(q + (0, 0.026, 0), q + (0, 0.046, 0), 0.0105, "brass")
            F.chain(c, [q + (0.008, 0.044, 0), q + (0.026, 0.03, 0.006), q + (0.026, -0.01, 0.008)], (0.0045, 0.0045), "steel", "hard")
    for j, s in enumerate(SIDES):
        leg = b.leg(p, j)
        hip, knee, ankle = leg[0]
        with bone(c, 1, leg):  # a plate on the shin
            m = (knee + ankle) / 2 + (0, -0.01, 0)
            c.plate(m, (0.1, 0.15, 0.108), "steel", (s * 0.1, 0, 1), 56, thick=0.012, cuts=[((0, 1, 0), 0.1), ((0, -1, 0), 0.1)])
            for y in (-0.06, 0.06):
                c.ball(m + (s * 0.01, y, 0.105), 0.0095, "brass", "hard")
        with bone(c, 0, leg):  # a patch, sewn on
            m = hip + (knee - hip) * 0.45 + (s * -0.01, 0, 0.115)
            c.box(m, (0.036, 0.034, 0.008), "strap", edge=0.006, rot=turn("z", 14 * s))
            for x, y in ((-0.036, 0.0), (0.036, 0.0), (0, 0.034), (0, -0.034)):
                c.limb(m + (x * 0.8, y * 0.8, 0.008), m + (x * 1.25, y * 1.25, 0.006), 0.0035, 0.0035, "rubber", "paint")


def shooter(c, p):
    suit(c, p)
    b = F.SEALED
    arm = b.arm(p, 1)
    _s, root, aim = arm[0]
    d = unit(aim - root)
    with bone(c, 1, arm):  # fins and cables on the discharge gun
        side = unit(np.cross(d, (0, 1, 0)))
        up = np.cross(side, d)
        for k in SIDES:
            F.chain(c, [root + d * 0.08 + side * k * 0.085 + up * 0.03, root + d * 0.18 + side * k * 0.115 + up * 0.05, root + d * 0.3 + side * k * 0.1 + up * 0.03], (0.0105, 0.0105), "brass", "hard")
            for i in range(3):
                q = root + d * (0.12 + 0.045 * i) + side * k * 0.08 - up * 0.02
                c.box(q, (0.005 + 0.012 * abs(side[0]), 0.03, 0.012), "rubber", edge=0.003)
        c.box(root + d * 0.17 + up * 0.13, (0.02, 0.014, 0.05), "steel", edge=0.005)
        c.ball(root + d * 0.23 + up * 0.13, 0.0105, "volt", "hard")
        for i in range(3):
            q = root + d * (0.1 + 0.05 * i) - up * 0.085
            c.tube(q, q + d * 0.02, 0.034, "brass")


def warder(c, p):
    suit(c, p)
    new(c, "iron", IRON)
    new(c, "bone", F.BONE, ("bone", 0.12))
    new(c, "dark", "040405 0a0a0c 131316 1f1f24")
    b = F.SEALED
    high = b.trunk(p)
    hand = b.arm(p, 0)[1][2]
    with c.put(high[0], hand + high[0] @ V((0.05, -0.12, 0.1))):
        for x in (-0.24, -0.08, 0.08, 0.24):  # spikes on the lower edge, teeth on the upper
            c.limb((x, -0.62, 0.0), (x * 1.03, -0.72, 0.01), 0.026, 0.004, "iron", "hard")
            c.limb((x, 0.62, 0.0), (x, 0.69, 0.0), 0.02, 0.004, "iron", "hard")
        for k in SIDES:  # chains crossed over it, a skull nailed where they meet
            chained(c, [(k * 0.3, 0.3, 0.05), (k * 0.1, 0.07, 0.062), (0.0, -0.02, 0.066)], "iron", 0.0095, 0.054)
            chained(c, [(k * 0.3, -0.2, 0.05), (k * 0.12, -0.09, 0.062), (0.0, -0.02, 0.066)], "iron", 0.0095, 0.054)
            c.ball((k * 0.3, 0.3, 0.05), 0.024, "steel", "hard")
            c.ball((k * 0.3, -0.2, 0.05), 0.024, "steel", "hard")
            c.box((k * 0.36, 0.28, -0.02), (0.05, 0.1, 0.02), "hazard", edge=0.006, rot=turn("y", k * 38))
        skull(c, (0.0, 0.015, 0.085), 0.07)
        for x, y in ((-0.2, -0.05), (0.23, 0.12), (0.12, -0.24), (-0.12, 0.27)):  # where it was shot at
            c.ball((x, y, 0.034), (0.026, 0.026, 0.008), "steel", "hard")
            c.ball((x, y, 0.041), (0.014, 0.014, 0.006), "dark", "paint")
        for i in range(3):
            c.limb((-0.27 + 0.02 * i, 0.06 - 0.05 * i, 0.034), (-0.17 + 0.02 * i, 0.14 - 0.05 * i, 0.034), 0.006, 0.002, "dark", "paint")


def sniper(c, p):
    suit(c, p)
    new(c, "bone", F.BONE, ("bone", 0.12))
    new(c, "dark", "040405 0a0a0c 131316 1f1f24")
    b = F.SEALED
    low, high, top = b.pelvis(p), b.trunk(p), b.skull(p)
    chest, head, waist = b.chest0, b.head0, b.hips0
    with c.put(*high):  # a belt of long cartridges, a string of small skulls
        way = [F.on_ball(chest + (0, 0.02, 0), (0.262, 0.23, 0.215), a, h) for a, h in ((-62, 0.66), (-38, 0.42), (-12, 0.1), (14, -0.24), (38, -0.55), (62, -0.8))]
        F.chain(c, way, (0.018, 0.018), "strap", "hard")
        for a, e in zip(way, way[1:]):
            for t in (0.2, 0.55, 0.9):
                q = a + (e - a) * t
                n = unit(q - chest) * 0.02
                u = unit(np.cross(e - a, n))
                c.limb(q + n - u * 0.03, q + n + u * 0.022, 0.0095, 0.0095, "brass", "hard")
                c.limb(q + n + u * 0.022, q + n + u * 0.045, 0.007, 0.0015, "steel", "hard")
        for i, x in enumerate((-0.13, -0.045, 0.045, 0.13)):
            skull(c, chest + (x, 0.115 - 0.028 * (1.5 - abs(i - 1.5)), 0.205 - abs(x) * 0.25), 0.0235)
        for s in SIDES:  # feathers and splinters in the cape
            for i in range(3):
                q = chest + (s * (0.2 + 0.045 * i), 0.23 - 0.02 * i, -0.06)
                c.limb(q, q + (s * (0.045 + 0.02 * i), 0.11 - 0.02 * i, -0.075), 0.0125, 0.002, "bone", "hard")
    with c.put(*top):  # the red eye has rings and two small ones beside it, the hood a seam
        c.tube(head + (0, 0.005, 0.18), head + (0, 0.005, 0.2), 0.062, "brass", inner=0.046)
        for x, y in ((-0.07, 0.045), (0.074, 0.035), (0.066, -0.035)):
            c.tube(head + (x, y, 0.13), head + (x * 1.05, y, 0.182), 0.0185, "rubber")
            c.ball(head + (x * 1.05, y, 0.182), 0.0125, "glass", "hard")
        for i in range(7):
            a = radians(-66 + 22 * i)
            q = head + (sin(a) * 0.19, 0.03 + cos(a) * 0.195, 0.045)
            c.limb(q - (0, 0, 0.018), q + (0, 0, 0.016), 0.0055, 0.0055, "strap", "paint")
    for i in range(9):  # rags and leaves tied to the cape
        a = radians(-96 + 24 * i)
        x, z = sin(a), -cos(a)
        q = at(high, chest + (x * 0.4, -0.02 - 0.09 * (i % 3), z * 0.42))
        way = q + V((x * 0.05, -0.11 - 0.03 * (i % 2), z * 0.05))
        c.limb(q, way, 0.021, 0.004, "cape", "hard")
    arm = b.arm(p, 1)
    _s, root, aim = arm[0]
    d = unit(aim - root)
    with bone(c, 1, arm):  # cloth round the long barrel, notches for every kill, a claw hung on it
        side = unit(np.cross(d, (0, 1, 0)))
        for i in range(5):
            q = aim + d * (0.38 + 0.028 * i)
            c.limb(q - side * 0.012, q + side * 0.012 + d * 0.014, 0.043, 0.041, "cape", "hard")
        for i in range(6):
            q = root + d * (0.1 + 0.024 * i) + side * 0.082
            c.limb(q - (0, 0.018, 0), q + (0, 0.018, 0), 0.0045, 0.0045, "dark", "paint")
        q = aim + d * 0.36 - (0, 0.04, 0)
        chained(c, [q, q - (0, 0.09, 0)], "steel", 0.0045, 0.026)
        c.limb(q - (0, 0.09, 0), q - (0.012, 0.16, -0.02), 0.013, 0.002, "bone", "hard")


# ---------- the one nobody sees ----------

def stalker(c, p):
    """All of glass and hunger."""
    lit(c, "vein", "083448 1078a0 3cd0e8 b8fcff", p["fire"])
    b = F.HORNED
    low, high, top = b.pelvis(p), b.trunk(p), b.skull(p)
    hips, chest, head = b.hips0, b.chest0, b.head0
    with c.put(*high):
        for s in SIDES:
            m = chest + (s * 0.23, 0.145, -0.01)
            for i in range(5):  # a sheaf of icicles on each shoulder
                a = radians(-60 + 30 * i)
                way = unit(V((s * (0.55 + 0.1 * (i % 2)), 0.8, sin(a) * 0.8)))
                q = m + way * 0.05
                F.chain(c, [q, q + way * 0.08, q + way * (0.15 + 0.05 * (i % 2)) + (0, 0, -0.03)], (0.024, 0.017, 0.002), "horn", "hard")
            for i in range(4):  # light runs under the skin along the ribs
                q = [F.on_ball(chest + (0, 0.0, 0), (0.18, 0.21, 0.152), s * a, 0.36 - 0.24 * i - 0.1 * (a / 90)) for a in (22, 48, 76, 104)]
                F.chain(c, q, (0.0075, 0.004), "vein", "paint")
        for a, h, r in ((8, 0.2, 0.024), (-14, -0.06, 0.018), (20, -0.2, 0.014)):
            c.ball(F.on_ball(chest, (0.17, 0.2, 0.146), a, h), r, "vein", "hard")
    with c.put(*top):
        tilt = turn("x", 26)
        q = lambda *w: head + tilt @ V(w, float) * 1.14  # noqa: E731
        for s in SIDES:
            for i in range(3):  # fins behind the jaw with a web of skin between them
                a = q(s * 0.082, -0.01 - 0.03 * i, -0.015 - 0.008 * i)
                e = a + V((s * (0.13 - 0.02 * i), 0.055 - 0.065 * i, -0.09))
                c.limb(a, e, 0.0115, 0.002, "horn", "hard")
                if i:
                    F.web(c, a, e, was, 0.005, "sinew")
                was = e
            c.ball(q(s * 0.062, 0.062, 0.062), 0.0125, "eye", "hard")  # a second pair of eyes, and a third
            c.ball(q(s * 0.044, 0.078, 0.036), 0.009, "eye", "hard")
            gape = 0.035 + 0.06 * p["gape"]
            for i in range(6):  # long teeth like needles
                t = i / 5
                w = V((s * (0.05 - 0.036 * t), -0.075 - gape * (0.5 + 0.5 * t), 0.11 + 0.165 * t))
                c.limb(q(*w), q(*(w + (s * 0.007, 0.045 + 0.012 * (i % 2), 0.012))), 0.0072, 0.0012, "claw", "hard")
            F.chain(c, [q(s * 0.035, -0.09 - gape, 0.17), q(s * 0.05, -0.17 - gape, 0.17), q(s * 0.04, -0.25 - gape, 0.14)], (0.0105, 0.002), "sinew", "hard")
    with c.put(*low):  # rags of frozen skin
        for i in range(7):
            a = radians(-78 + 26 * i)
            q = hips + (sin(a) * 0.125, 0.0, cos(a) * 0.105)
            c.limb(q, q + (sin(a) * 0.045, -0.12 - 0.05 * (i % 3), cos(a) * 0.05), 0.024, 0.002, "sinew", "hard")
    for j, s in enumerate(SIDES):
        arm, leg = b.arm(p, j), b.leg(p, j)
        shoulder, elbow, wrist = arm[0]
        with bone(c, 1, arm):  # a blade of ice along the forearm
            u = unit(wrist - elbow)
            out = V((s * 1.0, 0.1, -0.6), float)
            out = unit(out - u * (out @ u))
            a = elbow + out * 0.02 + u * 0.02
            for i in range(4):
                e = a + u * 0.055 * i
                c.limb(e, e + out * (0.11 - 0.014 * i) - u * (0.09 - 0.012 * i), 0.019, 0.002, "horn", "hard")
            F.chain(c, [elbow + (0, 0, 0.04), (elbow + wrist) / 2 + (0, 0, 0.045), wrist + (0, 0, 0.032)], (0.0065, 0.004), "vein", "paint")
        with bone(c, 0, leg):
            hip, knee = leg[0][:2]
            F.chain(c, [hip + (s * 0.05, -0.04, 0.085), hip * 0.5 + knee * 0.5 + (s * 0.055, 0, 0.065), knee + (s * 0.02, 0.05, 0.055)], (0.0075, 0.004), "vein", "paint")
        with bone(c, 1, leg):
            for i in range(3):
                q = knee + (leg[0][2] - knee) * (0.12 + 0.2 * i) + (0, 0.01, 0.035)
                c.limb(q, q + (s * 0.012, 0.055, 0.06 - 0.01 * i), 0.0145, 0.002, "horn", "hard")


# ---------- those who pray ----------

def caller(c, p):
    lit(c, "flame", "2a0a3c 6a1c94 b45cf0 eccbff", p["fire"])
    for title, shades, feel in (("wax", WAX, ("bone", 0.06)), ("paper", PAPER, ("cloth", 0.1)), ("ruby", "20040c 4a0c1c 86182c c03c4c", ("bone", 0.05)), ("iron", IRON, ("metal", 0.12))):
        new(c, title, shades, feel)
    b = F.HORNED
    low, high, top = b.pelvis(p), b.trunk(p), b.skull(p)
    hips, m, head = b.hips0, b.chest0, b.head0
    with c.put(*high):
        for s in SIDES:  # candles burn on its shoulders
            for x, z, h in ((0.17, 0.055, 0.05), (0.215, 0.015, 0.075), (0.255, 0.05, 0.04), (0.2, -0.055, 0.055)):
                candle(c, m + (s * x, 0.225 - 0.12 * abs(x - 0.2), z), h, 0.0145)
            seal(c, m + (s * 0.13, 0.12, 0.14), 0.2 + 0.03 * s, (s * 0.35, 0, 1))
        beads = [F.on_ball(m + (0, 0.05, 0), (0.175, 0.2, 0.165), a, 0.55 - 0.95 * cos(radians(a * 1.25)) ** 2) for a in range(-72, 73, 12)]
        for i, q in enumerate(beads):
            c.ball(q, 0.0145 if i % 3 else 0.019, "bone", "hard")
        q = beads[len(beads) // 2] - (0, 0.045, -0.012)
        skull(c, q, 0.036)
        for i in range(4):  # its spine shows through the cloth
            a = m + (0, 0.14 - 0.075 * i, -0.13)
            c.limb(a, a + (0, 0.015, -0.055), 0.021, 0.004, "bone", "hard")
    with c.put(*low):  # a book of skin on a chain, keys, a hand that was somebody's
        q = hips + (-0.13, -0.03, 0.13)
        chained(c, [q + (0, 0.07, -0.02), q + (-0.01, -0.03, 0.02)], "iron", 0.0055, 0.03)
        c.box(q + (-0.012, -0.095, 0.03), (0.052, 0.065, 0.024), "robe", edge=0.006, rot=turn("y", -30))
        c.box(q + (-0.012, -0.095, 0.03), (0.046, 0.059, 0.0265), "paper", edge=0.004, rot=turn("y", -30))
        c.box(q + (-0.02, -0.095, 0.044), (0.05, 0.063, 0.012), "robe", edge=0.006, rot=turn("y", -30))
        c.ball(q + (-0.03, -0.095, 0.062), (0.018, 0.018, 0.008), "flame", "hard")
        q = hips + (0.135, 0.0, 0.125)
        for k in range(3):
            chained(c, [q + (0.012 * k, 0.03, 0), q + (0.02 * k, -0.08 - 0.03 * k, 0.03)], "iron", 0.0045, 0.026)
            c.limb(q + (0.02 * k, -0.08 - 0.03 * k, 0.03), q + (0.022 * k, -0.135 - 0.03 * k, 0.036), 0.0075, 0.0065, "iron", "hard")
    with c.put(*top):  # a nail through every other splinter, a third eye, a veil of beads
        c.ball(head + (0, 0.066, 0.118), (0.0145, 0.021, 0.014), "flame", "hard")
        for s in SIDES:
            F.chain(c, [head + (s * 0.05, -0.02, 0.118), head + (s * 0.055, -0.06, 0.112), head + (s * 0.045, -0.12, 0.105)], (0.0055, 0.003), "flame", "paint")  # it weeps
            for i in range(4):
                c.limb(head + (s * (0.01 + 0.011 * i), -0.088, 0.122 - 0.004 * i), head + (s * (0.01 + 0.011 * i), -0.112, 0.12 - 0.004 * i), 0.0062, 0.004, "bone", "hard")
            q = head + (s * 0.105, 0.045, 0.03)
            chained(c, [q, q + (s * 0.02, -0.09, 0.015), q + (s * 0.012, -0.17, 0.02)], "iron", 0.0045, 0.026)
            skull(c, q + (s * 0.012, -0.19, 0.022), 0.02)
        for k in range(-3, 4, 2):
            a = radians(k * 24)
            candle(c, head + (sin(a) * 0.115, 0.075 + cos(a) * 0.08, 0.035), 0.022, 0.0105)
    for j, s in enumerate(SIDES):
        arm = b.arm(p, j)
        shoulder, elbow, hand = arm[0]
        with bone(c, 1, arm):  # cords wound round the forearm
            u = unit(hand - elbow)
            for i in range(4):
                q = elbow + (hand - elbow) * (0.68 + 0.075 * i)
                c.tube(q - u * 0.005, q + u * 0.005, 0.036 - 0.001 * i, "ruby" if i % 2 else "iron")


def bishop(c, p):
    lit(c, "flame", "4a1204 b03a08 ff9a2a fff0b0", p["fire"])
    for title, shades, feel in (("wax", WAX, ("bone", 0.06)), ("paper", PAPER, ("cloth", 0.1)), ("ruby", "20040c 4a0c1c 86182c c03c4c", ("bone", 0.05))):
        new(c, title, shades, feel)
    b = F.HORNED
    low, high, top = b.pelvis(p), b.trunk(p), b.skull(p)
    hips, m, h = b.hips0, b.chest0, b.head0 + (0, 0.05, 0)

    def cross(q, r, way=1):
        c.limb(q + (0, r, 0), q - (0, r * 1.5, 0), r * 0.24, r * 0.2, "gold", "hard")
        c.limb(q - (r * 0.75, 0, 0), q + (r * 0.75, 0, 0), r * 0.22, r * 0.22, "gold", "hard")
        c.ball(q + (0, 0, 0.012 * way), r * 0.27, "ruby", "hard")

    with c.put(*high):
        for s in SIDES:
            for x, z, t in ((0.175, 0.05, 0.06), (0.215, 0.0, 0.09), (0.255, 0.045, 0.045), (0.2, -0.055, 0.07), (0.26, -0.03, 0.05)):
                candle(c, m + (s * x, 0.232 - 0.12 * abs(x - 0.2), z), t, 0.0155)
            for i in range(3):  # gems down the border of the cope, papers with seals
                q = [m + (s * 0.07, 0.22, 0.09), m + (s * 0.14, 0.02, 0.155), m + (s * 0.16, -0.2, 0.14)][i]
                c.ball(q + (0, 0, 0.02), 0.0165, "ruby", "hard")
                c.tube(q + (0, 0, 0.008), q + (0, 0, 0.022), 0.022, "gold")
            seal(c, m + (s * 0.185, 0.03, 0.12), 0.24, (s * 0.6, 0, 1))
            seal(c, m + (s * 0.215, -0.02, 0.06), 0.18, (s, 0, 0.5))
        chained(c, [m + (-0.12, 0.13, 0.15), m + (-0.05, 0.06, 0.175), m + (0.05, 0.06, 0.175), m + (0.12, 0.13, 0.15)], "gold", 0.0062, 0.034)
        skull(c, m + (0, 0.055, 0.19), 0.036, "gold")
        cross(m + (0, -0.12, -0.27), 0.11, -1)  # on its back
    with c.put(*low):
        for x in (-0.07, 0.07):
            for i in range(3):
                cross(hips + (x * (1.06 + 0.12 * i), -0.06 - 0.17 * i, 0.195 + 0.042 * i), 0.034)
        q = hips + (0.16, 0.03, 0.12)  # a censer on its chains
        e = q + (0.05, -0.3, 0.12)
        for a in (0.3, 2.4, 4.5):
            chained(c, [q, e + (cos(a) * 0.045, 0.045, sin(a) * 0.045)], "gold", 0.0045, 0.027)
        c.ball(e, (0.052, 0.04, 0.052), "gold", "hard")
        c.ball(e + (0, 0.02, 0), (0.043, 0.036, 0.043), "flame", "hard")
        c.tube(e + (0, 0.05, 0), e + (0, 0.062, 0), 0.036, "gold")
        c.limb(e + (0, 0.06, 0), e + (0, 0.1, 0), 0.027, 0.006, "gold", "hard")
        for i in range(9):  # small skulls and bells along the girdle
            a = radians(-100 + 25 * i)
            c.ball(hips + (sin(a) * 0.165, 0.028, cos(a) * 0.165), 0.0155, "ruby" if i % 2 else "gold", "hard")
    with c.put(*top):  # gems and a cross on the mitre, a chain from cheek to cheek, cracks
        for k in range(12):
            a = 2 * pi * k / 12
            c.ball(h + (sin(a) * 0.146, 0.115, cos(a) * 0.153 - 0.005), 0.0115, "ruby" if k % 2 else "bone", "hard")
        cross(h + (0, 0.24, 0.118), 0.05)
        candle(c, h + (0, 0.42, 0.0), 0.022, 0.014)
        for s in SIDES:
            q = h + (s * 0.108, 0.1, 0.03)
            chained(c, [q, q + (s * 0.03, -0.12, 0.01), q + (s * 0.022, -0.24, 0.02)], "gold", 0.0048, 0.028)
            c.ball(q + (s * 0.022, -0.26, 0.02), (0.0165, 0.02, 0.0165), "gold", "hard")
            F.chain(c, [h + (s * 0.03, 0.09, 0.128), h + (s * 0.045, 0.065, 0.13), h + (s * 0.034, 0.04, 0.142)], (0.0045, 0.003), "dark", "paint")
            F.chain(c, [h + (s * 0.05, -0.02, 0.142), h + (s * 0.056, -0.06, 0.13), h + (s * 0.05, -0.105, 0.115)], (0.0055, 0.003), "flame", "paint")


# ---------- those of make_monsters.py ----------

def moth(c, y, head, tail, dive):
    new(c, "fur", "0c0806 241a12 4a3726 7a6044 ac8e68 dcc49a", ("cloth", 0.3))
    for i in range(18):  # a collar of fur
        a = 2 * pi * i / 18
        q = V((sin(a) * 0.11, y + 0.045 + cos(a) * 0.115, 0.13))
        c.limb(q, q + (sin(a) * (0.075 + 0.02 * (i % 2)), cos(a) * 0.075, 0.045 - 0.05 * (i % 3)), 0.027, 0.003, "fur", "hard")
    for s in SIDES:
        for i in range(6):  # feelers like combs
            t = (i + 1) / 7
            q = head + (s * (0.04 + 0.12 * t), 0.1 + 0.2 * t, 0.02)
            for k in SIDES:
                c.limb(q, q + (s * 0.02 * k + 0.0, 0.03, 0.05 * (1 - 0.6 * t) * k), 0.0055, 0.0015, "vein", "hard")
        for x, h, z, r in ((0.035, 0.075, 0.105, 0.016), (0.105, -0.015, 0.075, 0.018), (0.022, 0.05, 0.125, 0.0105)):
            c.ball(head + (s * x, h, z), r, "eye", "hard")
        for i in range(3):  # teeth on the jaws
            q = head + (s * (0.045 - 0.006 * i), -0.11 - 0.03 * i, 0.1 + 0.018 * i)
            c.limb(q, q + (-s * 0.022, -0.004, 0.006), 0.007, 0.0015, "bone", "hard")
        for i in range(4):  # ribs that stand out of the husk
            a = V((s * 0.13, y + 0.03 - 0.035 * i, 0.06 - 0.055 * i))
            F.chain(c, [a, a + (s * 0.03, -0.055, 0.03), a + (-s * 0.045, -0.11, 0.05)], (0.0135, 0.004), "bone", "hard")
    for a, e in zip(tail, tail[1:]):
        for s in SIDES:
            q = (V(a) + V(e)) / 2
            c.limb(q + (s * 0.09, 0, 0), q + (s * 0.16, -0.05, -0.03), 0.017, 0.002, "bone", "hard")
            c.ball(q + (s * 0.075, 0.0, 0.06), 0.0175, "eye", "hard")


def moth_wing(c, s, root, out, length, width):
    """Veins, an eye drawn on it, a torn edge."""
    out = V((out[0], out[1], 0.0))  # in the plane of the wing
    end = root + out * length * 1.75
    down = turn("z", np.degrees(np.arctan2(out[1], out[0] * s)) * s) @ V((0, -0.743, -0.669))
    for t in (0.3, 0.48, 0.66, 0.84):
        q = root + (end - root) * t
        w = width * (1 - (2 * t - 0.95) ** 2) ** 0.5
        c.limb(q, q + down * w, 0.0085, 0.004, "vein", "hard")
        c.limb(q + down * w * 0.9, q + down * w * 1.25 + out * 0.03, 0.019, 0.002, "wing", "hard")
        c.limb(q, q - down * w * 0.8, 0.0075, 0.003, "vein", "hard")
    m = root + out * length * 1.12
    n = unit(np.cross(out, down)) * 0.013
    for k in SIDES:
        c.ball(m + n * k, (0.05, 0.035, 0.045), "vein", "paint")
    for k in SIDES:
        c.ball(m + n * k * 1.3, (0.027, 0.02, 0.025), "eye", "paint")


def burster(c, big, head):
    new(c, "iron", IRON)
    new(c, "gut", "2a0508 5c0d12 951f20 c84a3c e88a72", ("sinew", 0.1))
    m = V((0, 0.86, 0))
    on = lambda yaw, h, lift=0.0: F.on_ball(m, V((0.43, 0.42, 0.4)) * big, yaw, h, lift)  # noqa: E731
    for yaw, low, high in ((22, -0.55, 0.3), (-62, -0.2, 0.55), (140, -0.4, 0.5), (-150, -0.5, 0.2)):  # seams with staples of iron
        way = [on(yaw + 8 * sin(4 * t), low + (high - low) * t, 0.002) for t in np.linspace(0, 1, 7)]
        F.chain(c, way, (0.0125, 0.0125), "gut", "paint")
        for a, e in zip(way, way[1:]):
            q, u, n = (a + e) / 2, unit(e - a), unit((a + e) / 2 - m)
            w = np.cross(u, n) * 0.04
            c.limb(q - w + n * 0.006, q + w + n * 0.006, 0.0085, 0.0085, "iron", "hard")
            for k in SIDES:
                c.limb(q + w * k + n * 0.008, q + w * k * 1.05 - n * 0.012, 0.0095, 0.006, "iron", "hard")
    for i in range(16):  # boils round the glowing sacs
        q = on(i * 137.5 % 360, 0.72 - 1.35 * (i * 5 % 16) / 15)
        r = 0.024 + 0.012 * (i % 3)
        c.ball(q, r, "skin", "soft")
        c.ball(q + unit(q - m) * r * 0.75, r * 0.45, "gas", "hard")
    for s in SIDES:  # broken ribs come through, veins, a hose
        for i in range(3):
            a = on(s * (52 - 9 * i), 0.36 - 0.2 * i, -0.02)
            c.limb(a, a + unit(a - m) * 0.1 + (-s * 0.05, 0.03, 0.03), 0.025, 0.003, "bone", "hard")
        for yaw in (35, 78, 118):
            way = [on(s * (yaw + 10 * sin(5 * t)), 0.75 - 1.3 * t, 0.0) for t in np.linspace(0, 1, 6)]
            F.chain(c, way, (0.0145, 0.006), "vein", "hard")
    for i in range(4):  # its side is torn open: coils in it, between the ends of ribs
        a, e = on(-88 - 9 * (i % 2), 0.22 - 0.17 * i, -0.012), on(-126 + 9 * (i % 2), 0.16 - 0.17 * i, -0.012)
        F.chain(c, F.bow(a, e, unit((a + e) / 2 - m) * 0.045 - (0, 0.03, 0), 6), (0.036, 0.036), "gut", "hard")
    for yaw in (-78, -138):
        for i in range(4):
            a = on(yaw, 0.32 - 0.2 * i, -0.01)
            c.limb(a, a + unit(a - m) * 0.075 + (0, 0.0, 0.05 if yaw < -100 else -0.05), 0.022, 0.003, "bone", "hard")
    h = V(head)
    for s in SIDES:
        for i in range(4):  # teeth, small eyes, a clamp on the brow
            c.limb(h + (s * (0.01 + 0.016 * i), -0.03, 0.155 - 0.007 * i), h + (s * (0.01 + 0.016 * i), -0.055, 0.162 - 0.007 * i), 0.0085, 0.0015, "bone", "hard")
            c.limb(h + (s * (0.014 + 0.015 * i), -0.098, 0.15 - 0.007 * i), h + (s * (0.014 + 0.015 * i), -0.07, 0.156 - 0.007 * i), 0.0085, 0.0015, "bone", "hard")
        c.ball(h + (s * 0.105, 0.045, 0.09), 0.0155, "gas", "hard")
        c.ball(h + (s * 0.035, 0.085, 0.105), 0.0125, "gas", "hard")
        c.limb(h + (s * 0.06, 0.11, 0.03), h + (s * 0.11, 0.2, -0.02), 0.022, 0.003, "bone", "hard")


def warden(c, core, mid, head, wide, gape, ring, bob, fwd):
    new(c, "iron", IRON)
    new(c, "cable", "050506 101114 1e2024 31343a 4c5158")
    chest = V((0, 2.36 + bob, -0.04 + fwd))
    for s in SIDES:
        for i in range(3):  # cables from the ring into its back and its sides
            a = mid + (s * (0.55 + 0.12 * i), 0.5 - 0.42 * i, 0.04)
            e = chest + (s * (0.32 + 0.05 * i), 0.18 - 0.24 * i, -0.2)
            F.chain(c, F.bow(a, e, (s * 0.12, -0.2, -0.12), 7), (0.034, 0.028), "cable", "hard")
            c.ball(e, 0.052, "steel", "hard")
        for i in range(4):  # splinters of bone out of the breast, cracks that glow
            q = F.on_ball(chest, (0.56, 0.36, 0.34), s * (38 + 13 * i), 0.5 - 0.22 * i)
            c.limb(q, q + unit(q - chest) * (0.13 - 0.015 * i) + (0, 0.05, 0), 0.036, 0.004, "bone", "hard")
        F.chain(c, [F.on_ball(chest, (0.56, 0.36, 0.34), s * a, h) for a, h in ((30, 0.72), (44, 0.44), (36, 0.2), (52, -0.06), (46, -0.34))], (0.0155, 0.009), "core", "paint")
        F.chain(c, [F.on_ball(chest, (0.56, 0.36, 0.34), s * a, h) for a, h in ((44, 0.44), (64, 0.5), (80, 0.38))], (0.0125, 0.006), "core", "paint")
        c.limb(core + (s * (0.38 + wide * 0.6), 0.2, -0.05), core + (s * (0.4 + wide * 0.6), -0.24, -0.05), 0.03, 0.03, "steel", "hard")
        for y in (-0.2, 0.0, 0.17):
            c.ball(core + (s * (0.41 + wide * 0.6), y, 0.0), 0.03, "steel", "hard")
    for i in range(6):  # a spine of bone
        q = V((0, 2.62 - 0.17 * i + bob, -0.36 + fwd * (1 - 0.13 * i) + 0.022 * i))
        c.limb(q, q + (0, 0.1, -0.2 + 0.015 * i), 0.055, 0.006, "bone", "hard")
    if ring:
        for n in range(14):  # bolts and signs on the ring
            if n in (0, 13, 4):
                continue
            a = np.radians((n + 0.5) * 360 / 14 + 100)
            o = V((cos(a), sin(a), 0))
            q = mid + o * 0.91
            c.box(q, (0.07, 0.05, 0.11), "steel", edge=0.012, rot=turn("z", np.degrees(a) + 90))
            c.limb(q + o * 0.055, q + o * 0.15, 0.03, 0.006, "iron", "hard")
            for x in (-0.03, 0.03):
                c.ball(q + V((-o[1], o[0], 0)) * x + (0, 0, 0.112), 0.0145, "ring", "hard")
        for n, drop in ((2, 0.4), (6, 0.55), (9, 0.35), (11, 0.5)):  # torn chains hang from it
            a = np.radians(n * 360 / 14 + 100)
            q = mid + (cos(a) * 0.92, sin(a) * 0.92, 0.02)
            chained(c, [q, q - (0, drop, 0)], "iron", 0.0165, 0.095)
    h = V(head)
    for s in SIDES:
        for i in range(6):  # teeth above and below, long ones in front
            t = i / 5
            q = h + (s * (0.125 - 0.075 * t), -0.055 - 0.02 * t, 0.12 + 0.19 * t)
            c.limb(q, q + (0, -0.075 - 0.03 * (i % 2), 0.02), 0.0195, 0.003, "bone", "hard")
            q = h + (s * (0.08 - 0.045 * t), -0.11 - gape * t, 0.08 + 0.21 * t)
            c.limb(q, q + (s * 0.01, 0.065 + 0.03 * (i == 5), 0.015), 0.0165, 0.003, "bone", "hard")
        for i in range(3):  # a crown of small horns, cracks in the brow
            q = h + (s * (0.055 + 0.055 * i), 0.225 - 0.03 * i, 0.06 - 0.03 * i)
            c.limb(q, q + (s * 0.045, 0.15 - 0.02 * i, -0.06), 0.032, 0.004, "bone", "hard")
        F.chain(c, [h + (s * 0.03, 0.22, 0.18), h + (s * 0.06, 0.16, 0.245), h + (s * 0.05, 0.105, 0.275)], (0.0085, 0.005), "core", "paint")
        F.chain(c, [h + (s * 0.14, 0.02, 0.2), h + (s * 0.16, -0.04, 0.13), h + (s * 0.13, -0.09, 0.1)], (0.0095, 0.005), "core", "paint")
    for i in range(7):  # skulls round the hips on a chain
        a = radians(-84 + 28 * i)
        q = V((sin(a) * 0.36, 1.44 + bob - 0.03 * (i % 2), -0.1 + cos(a) * 0.32))
        skull(c, q, 0.068, frame=turn("y", np.degrees(a)))
    chained(c, [V((sin(a) * 0.35, 1.55 + bob, -0.1 + cos(a) * 0.31)) for a in np.linspace(-1.9, 1.9, 9)], "iron", 0.0145, 0.085)


def warden_limb(c, s, a, m, e, arm):
    """Rivets, sinews and thorns on an arm (shoulder, elbow, wrist) or a leg (hip, knee, hock)."""
    a, m, e = V(a, float), V(m, float), V(e, float)
    u, w = unit(m - a), unit(e - m)
    p = unit(np.cross(u, (0.2, 0.15, 1.0)))
    r0, r1 = (0.15, 0.12) if arm else (0.2, 0.12)
    for k in (-1, 0, 1):  # cords of muscle
        o = unit(p * k + np.cross(p, u) * 0.6)
        F.chain(c, [a + u * 0.05 + o * r0 * 0.8, (a + m) / 2 + o * r0 * 0.98, m - u * 0.03 + o * r1 * 0.7], (0.05, 0.03), "hide", "hard")
    for i in range(3):
        q = a + (m - a) * (0.3 + 0.22 * i) - (0, 0, r0 * 0.75)
        c.limb(q, q + (s * 0.03, 0.05, -0.13), 0.036, 0.004, "bone", "hard")
    if arm:  # bands round the steel, screws, a slit of light
        for t in (0.32, 0.72):
            q = m + (e - m) * t
            c.tube(q - w * 0.022, q + w * 0.022, 0.168, "iron")
            for i in range(6):
                o = turn("y", 60 * i) @ V((1.0, 0, 0))
                o = unit(o - w * (o @ w))
                c.ball(q + o * 0.17, 0.0165, "steel", "hard")
        o = unit(V((s, 0.2, 0.6)) - w * (V((s, 0.2, 0.6)) @ w))
        q = m + (e - m) * 0.52 + o * 0.148
        c.limb(q - w * 0.05, q + w * 0.05, 0.02, 0.02, "core", "hard")
    else:
        c.limb(m + (0, 0.05, 0.16), m + (s * 0.02, 0.2, 0.3), 0.055, 0.005, "bone", "hard")
        for i in range(3):
            q = m + (e - m) * (0.2 + 0.22 * i) + (0, 0.02, 0.1)
            c.limb(q, q + (s * 0.02, 0.05, 0.1), 0.034, 0.004, "bone", "hard")
