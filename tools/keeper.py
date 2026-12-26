"""The warden of the core, 3.5 m: what kept the reactor and grew together with it. Raw muscle under burnt black plates,
the broken ring of the reactor on its back, a fire in a cage of ribs, the skull of a bull. The poses are those of make_monsters.py."""
from math import cos, pi, radians, sin

import numpy as np

import figures as F
import finery
from clay import turn

V = np.array
SIDES = (-1, 1)
STEPS, WIND, STRIKE, PAIN, OPEN, THROW = 4, 4, 5, 6, 12, 13


def unit(v):
    return V(v, float) / np.linalg.norm(v)


def frame(a, b, front=(0, 0, 1)):
    """A limb from a down to b: y goes up along it, z to its front. For put(): the origin is a."""
    y = unit(V(a, float) - V(b, float))
    z = V(front, float) - y * (V(front, float) @ y)
    z = unit(z)
    return np.stack([np.cross(y, z), y, z], 1), V(a, float)


def plated(c, m, r, way, reach, cuts=(), thick=0.026, edge=6.0):
    """A plate of black iron with a rusty rim."""
    r = V(r, float)
    c.plate(m, r, "plate", way, reach, thick=thick, cuts=cuts)
    c.plate(m, r + 0.012, "trim", way, reach, hole=reach - edge, thick=thick * 0.85, cuts=cuts)


def keeper(act, k, ring=True, breath=0.0):
    c = F.Clay({"hide": "0c0405 230a0b 451314 6c201c 94382c b8604a", "plate": "060709 111318 1d2027 2d323b 424953 606a76 8c97a2",
              "trim": "140b07 301b0f 563319 7f4e25 aa7539 d0a262", "bone": F.BONE, "steel": "090b0d 1a1f23 323a40 515c63 78858b a5b1b4 d2dada",
              "horn": "0c0807 201612 3c2c22 624a38 8c7052 b89a74 e0c8a0", "dark": "040405 0a0a0c 131316 1f1f24 303037", "sign": "2a1a04 5c3c08 946410 c89018 ecba38",
              "core": ("glow", "a83204 e86a10 ffb430 ffe88a fffbe0"), "ring": ("glow", "a8340c f07a18 ffd35c")})
    c.feel = {"hide": ("sinew", 0.2), "plate": ("metal", 0.09), "trim": ("metal", 0.12), "bone": ("bone", 0.13), "steel": ("metal", 0.12), "horn": ("horn", 0.16)}
    finery.new(c, "iron", finery.IRON)
    walks = act < STEPS
    s0 = sin(k * pi / 2) if walks else 0.4
    bob = abs(cos(k * pi / 2)) * 0.06 if walks else {WIND: 0.06, STRIKE: -0.3, OPEN: 0.05, PAIN: -0.08}.get(act, 0.0)
    bob += breath * 0.045
    fwd = {STRIKE: 0.34, PAIN: -0.2, OPEN: -0.14, THROW: 0.16}.get(act, 0.06)
    wide = {OPEN: 0.15, THROW: 0.17, PAIN: 0.06}.get(act, 0.0) + breath * 0.045
    # ---- legs like a bull's
    for s in SIDES:
        z = s * s0 * 0.46
        lift = max(0, cos(k * pi / 2) * s) * 0.2 if walks else 0
        hip, knee = V((s * 0.3, 1.42 + bob, -0.1)), V((s * 0.5, 0.98 + lift + bob * 0.5, 0.26 + z * 0.6))
        hock, foot = V((s * 0.5, 0.46 + lift, -0.2 + z)), V((s * 0.54, 0.12 + lift, 0.06 + z))
        F.strands(c, hip, knee, 0.27, 0.17, "hide", 5, 1.2, 30)
        F.strands(c, knee, hock, 0.17, 0.12, "hide", 4, 1.2, 45)
        c.limb(hock, foot, 0.13, 0.13, "hide", "hard")
        n = np.linalg.norm(hip - knee)
        with c.put(*frame(hip, knee)):
            for y, r in ((-0.74, 0.27), (-0.42, 0.31)):  # two plates on the thigh, the upper over the lower
                plated(c, (0, y * n, 0.02), (r, 0.27, r), (s * 0.6, 0.12, 1), 68, [((0, -1, 0), 0.15)])
            for x in (-0.13, 0.13):
                c.ball((s * 0.12 + x, -0.42 * n + 0.02, 0.315 - abs(s * 0.12 + x) * 0.45), 0.026, "trim", "hard")
        plated(c, knee + (0, 0, 0.0), (0.2, 0.21, 0.21), (s * 0.15, 0.15, 1), 64, edge=9)
        F.chain(c, [knee + (0, 0.05, 0.19), knee + (s * 0.02, 0.17, 0.33), knee + (s * 0.03, 0.31, 0.38)], (0.07, 0.045, 0.006), "horn", "hard")
        n = np.linalg.norm(knee - hock)
        with c.put(*frame(knee, hock)):
            plated(c, (0, -0.56 * n, 0), (0.2, 0.33, 0.21), (s * 0.2, 0, 1), 100, [((0, 1, 0), 0.15), ((0, -1, 0), 0.2)])
            c.limb((0, -0.36 * n, 0.2), (0, -0.8 * n, 0.2), 0.024, 0.018, "core", "paint")
        c.tube(hock + (0, 0.02, 0.02), hock + (s * 0.005, -0.06, 0.06), 0.165, "iron")
        for x in (-0.12, 0.0, 0.12):  # claws of horn
            F.chain(c, [foot + (x * 0.8, 0.0, 0.08), foot + (x * 1.35, -0.02, 0.25), foot + (x * 1.6, -0.1, 0.42)], (0.1, 0.07, 0.012), "horn", "hard")
        c.limb(foot + (0, 0.02, -0.06), foot + (0, -0.09, -0.24), 0.07, 0.012, "horn", "hard")
    # ---- hips, belly
    hips = V((0, 1.5 + bob, -0.1))
    c.ball(hips, (0.38, 0.25, 0.3), "hide")
    for a in (-62, 0, 62):  # plates that hang from the belt, the middle one with the stripes of the reactor
        way = V((sin(radians(a)), 0, cos(radians(a))))
        plated(c, hips + (0, -0.02, 0.02), (0.44, 0.56, 0.37), way + (0, -0.34, 0), 31 if a else 25, [((0, 1, 0), 0.06)])
    for x in (-0.09, 0.0, 0.09):
        c.limb(hips + (x - 0.05, -0.33, 0.34), hips + (x + 0.05, -0.16, 0.4), 0.022, 0.022, "sign", "paint")
    for a in (128, 180, 232):
        way = V((sin(radians(a)), 0, cos(radians(a))))
        plated(c, hips + (0, 0, 0), (0.43, 0.52, 0.38), way + (0, -0.24, 0), 31, [((0, 1, 0), 0.06)])
    belt = [F.on_ball(hips + (0, 0.05, 0), (0.46, 0.25, 0.385), a, 0.0) for a in range(0, 361, 24)]
    F.chain(c, belt, (0.035, 0.035), "iron", "hard")
    for a in (-52, -26, 26, 52):  # skulls on the belt
        q = F.on_ball(hips + (0, 0.02, 0.0), (0.485, 0.25, 0.425), a, 0.0)
        finery.skull(c, q - (0, 0.05, 0), 0.075, frame=turn("y", a))
    waist = V((0, 1.78 + bob, -0.04 + fwd * 0.5))
    c.limb(hips + (0, 0.1, 0), waist + (0, 0.26, fwd * 0.4), 0.29, 0.34, "hide")
    for s in SIDES:
        for i in range(3):
            c.ball(waist + (s * 0.12, -0.17 + i * 0.13, 0.22 + 0.02 * i), (0.115, 0.075, 0.09), "hide", "hard")
    # ---- the breast: it is open, in it burns the core between ribs
    chest = V((0, 2.36 + bob, -0.04 + fwd))
    core = V((0, 2.12 + bob, 0.24 + fwd))
    c.ball(chest, (0.6, 0.38, 0.37), "hide")
    c.ball(chest + (0, 0.16, -0.2), (0.54, 0.32, 0.32), "hide")
    c.ball(core + (0, 0, -0.03), (0.33, 0.34, 0.16), "dark", "hard")
    c.ball(core + (0, 0, 0.01), (0.215 if act not in (OPEN, THROW) else 0.285) + breath * 0.035, "core", "hard")
    for t in (-0.5, 0.5):  # the hoops that hold it
        F.chain(c, [core + (sin(a) * 0.3, cos(a) * 0.3 * cos(t), 0.05 + cos(a) * 0.3 * sin(t)) for a in np.linspace(0, 2 * pi, 17)], (0.022, 0.022), "iron", "hard")
    for n in range(5):
        y, r = 0.27 - n * 0.135, (0.92, 1.05, 1.08, 1.0, 0.82)[n]
        for s in SIDES:
            a, m = core + (s * 0.4 * r, y + 0.09, -0.12), core + (s * (0.37 * r + wide), y + 0.03, 0.17)
            e = core + (s * (0.075 + wide * 1.5), y - 0.05, 0.31 - n * 0.01)
            F.chain(c, [a, m, e], (0.06, 0.053, 0.012), "bone", "hard")
    for s in SIDES:
        for h, (rx, ry, rz), way, reach, cut in ((0.0, (0.66, 0.42, 0.43), (s * 0.85, 0.3, 0.6), 54, -0.27), (0.03, (0.68, 0.44, 0.45), (s * 0.6, 0.85, 0.5), 38, -0.17)):
            plated(c, chest + (0, h, 0), (rx, ry, rz), way, reach, [((-s, -0.35, 0), cut)])
        for i in range(3):  # slits that let the heat out
            q = [F.on_ball(chest, (0.67, 0.43, 0.44), s * (56 + i * 10), y) for y in (0.12, -0.42)]
            c.limb(q[0], q[1], 0.026, 0.026, "dark", "paint")
            c.limb(q[0] * 0.85 + q[1] * 0.15, q[0] * 0.15 + q[1] * 0.85, 0.013, 0.013, "core", "paint")
        for a, h in ((40, 0.3), (46, -0.5), (92, -0.25), (88, 0.3)):
            c.ball(F.on_ball(chest, (0.67, 0.43, 0.44), s * a, h, 0.01), 0.026, "trim", "hard")
        way = [chest + q for q in ((s * 0.3, 0.32, -0.36), (s * 0.4, 0.46, -0.08), (s * 0.41, 0.34, 0.26), (s * 0.37, 0.08, 0.4))]  # pipes from the ring to the core
        F.chain(c, F.bow(way[0], way[1], (0, 0.05, 0), 3) + way[2:], (0.042, 0.042), "steel", "hard")
        for q in way[1:]:
            c.ball(q, 0.058, "iron", "hard")
    for i in range(5):  # plates and horns down the back
        plated(c, chest + (0, 0.22 - i * 0.17, -0.2 + i * 0.035), (0.52 - i * 0.045, 0.34, 0.37 - i * 0.012), (0, 0.45 - i * 0.12, -1), 74, [((0, -1, 0.2), 0.03)])
        q = V((0, chest[1] + 0.36 - 0.18 * i, chest[2] - 0.53 + 0.045 * i))
        c.limb(q, q + (0, 0.13, -0.2), 0.065, 0.008, "horn", "hard")
    # ---- the ring of the reactor, broken at the top
    mid = V((0, 2.55 + bob, -0.62 + fwd * 0.6))
    big = 1.0
    for n in range(14 if ring else 0):
        if n in (0, 13, 4):
            continue
        a0, a1 = (radians((n + q) * 360 / 14 + 100) for q in (0.04, 0.96))
        o = V((cos((a0 + a1) / 2), sin((a0 + a1) / 2), 0))
        p, q = (mid + V((cos(a) * big, sin(a) * big, 0)) for a in (a0, a1))
        r = turn("z", np.degrees((a0 + a1) / 2) + 90)
        c.box(mid + o * big * 0.99, (0.215, 0.085, 0.115), "plate", edge=0.02, rot=r)
        c.box(mid + o * (big + 0.085), (0.13, 0.03, 0.125), "trim", edge=0.01, rot=r)
        for z in (-0.112, 0.112):
            c.limb(p * 0.8 + q * 0.2 + (0, 0, z), p * 0.2 + q * 0.8 + (0, 0, z), 0.034, 0.034, "ring", "hard")
        for e in (p, q):
            c.ball(e + (0, 0, 0.0), 0.085, "iron", "hard")
        if n % 2:
            c.limb(mid + o * (big + 0.1), mid + o * (big + 0.29), 0.05, 0.006, "iron", "hard")
    if ring:
        for s in SIDES:
            c.limb(chest + (s * 0.34, 0.08, -0.36), mid + (s * 0.9, 0.12, 0), 0.075, 0.06, "steel", "hard")
            c.limb(chest + (s * 0.24, -0.3, -0.3), mid + (s * 0.66, -0.7, 0), 0.06, 0.05, "steel", "hard")
        for n, drop in ((2, 0.42), (6, 0.5), (9, 0.36), (11, 0.52)):  # torn chains hang from it
            a = radians(n * 360 / 14 + 100)
            q = mid + (cos(a) * big, sin(a) * big - 0.08, 0.02)
            finery.chained(c, [q, q - (0, drop, 0)], "iron", 0.02, 0.11)
    # ---- the skull of a bull, fire in its eyes and its jaws
    head = V((0, 2.8 + bob, 0.4 + fwd * 1.3))
    for x in (-0.09, 0.0, 0.09):
        c.limb((x * 1.6, 2.5 + bob, 0.08 + fwd), head + (x, -0.03, -0.1), 0.14, 0.1, "hide", "hard")
    F.chain(c, [chest + (sin(a) * 0.29, 0.27 + 0.03 * cos(a), 0.09 + cos(a) * 0.27) for a in np.linspace(0, 2 * pi, 17)], (0.05, 0.05), "iron", "hard")  # a collar
    gape = 0.15 if act in (WIND, OPEN, THROW, PAIN) else 0.05
    with c.put(turn("x", 22), head):
        c.ball((0, 0.08, 0.0), (0.205, 0.17, 0.2), "bone", "hard")
        c.limb((0, 0.05, 0.1), (0, -0.05, 0.4), 0.135, 0.085, "bone", "hard")  # the long nose
        for s in SIDES:
            c.limb((s * 0.06, 0.155, 0.14), (s * 0.2, 0.115, 0.1), 0.045, 0.05, "bone", "hard")  # brows
            c.ball((s * 0.128, 0.062, 0.135), (0.062, 0.05, 0.06), "dark", "hard")
            c.ball((s * 0.13, 0.062, 0.162), (0.046, 0.034, 0.046), "core", "hard")
            c.ball((s * 0.048, -0.045, 0.462), (0.026, 0.036, 0.04), "dark", "paint")
            c.limb((s * 0.15, 0.0, 0.08), (s * 0.095, -0.075, 0.33), 0.05, 0.03, "bone", "hard")  # cheeks
            for i in range(6):
                q = V((s * (0.115 - 0.013 * i), -0.085 - 0.01 * i, 0.15 + 0.055 * i))
                c.limb(q, q + (0, -0.075 - 0.035 * (i == 4), 0.01), 0.023, 0.005, "bone", "hard")
            F.chain(c, [(s * 0.15, 0.17, -0.02), (s * 0.36, 0.23, -0.06), (s * 0.56, 0.3, 0.05), (s * 0.63, 0.49, 0.2), (s * 0.55, 0.68, 0.29)], (0.105, 0.095, 0.075, 0.046, 0.007), "horn", "hard")
            for x, y, z, r in ((0.27, 0.2, -0.043, 0.112), (0.47, 0.268, 0.005, 0.096)):
                m = V((s * x, y, z))
                d = unit((s * 1.0, 0.33, 0.25 if x > 0.4 else -0.1))
                c.tube(m - d * 0.024, m + d * 0.024, r, "iron")
            c.limb((s * 0.12, 0.22, -0.04), (s * 0.2, 0.4, -0.16), 0.045, 0.006, "horn", "hard")
            F.chain(c, [(s * 0.03, 0.25, 0.05), (s * 0.055, 0.17, 0.2), (s * 0.03, 0.1, 0.25)], (0.013, 0.006), "core", "paint")
        c.ball((0, -0.1, 0.2), (0.075, 0.05, 0.16), "core", "hard")  # the throat
        with c.put(turn("x", 100 * gape), (0, -0.1, 0.02)):
            for s in SIDES:
                c.limb((s * 0.13, 0, 0), (s * 0.055, -0.08, 0.34), 0.05, 0.045, "bone", "hard")
                for i in range(4):
                    q = V((s * (0.105 - 0.014 * i), -0.03 - 0.013 * i, 0.12 + 0.065 * i))
                    c.limb(q, q + (0, 0.07 + 0.045 * (i == 3), 0.01), 0.02, 0.004, "bone", "hard")
            c.limb((-0.05, -0.08, 0.34), (0.05, -0.08, 0.34), 0.046, 0.046, "bone", "hard")
    # ---- arms: three plates on the shoulder, a sleeve of iron, claws
    for s in SIDES:
        shoulder = V((s * 0.7, 2.5 + bob, fwd))
        if act == WIND:
            elbow, wrist, tip = (s * 1.04, 2.96 + breath * 0.03, 0.0), (s * 0.78, 3.4 + breath * 0.02, 0.16), (s * 0.42, 3.72, 0.62)
        elif act == STRIKE:
            elbow, wrist, tip = (s * 0.92, 1.86, 0.62), (s * 0.54, 1.3, 1.0), (s * 0.22, 0.42, 1.36)
        elif act == OPEN:
            elbow, wrist, tip = (s * 1.14, 2.2, -0.2), (s * 1.48, 2.46, 0.06), (s * 1.6, 2.98, 0.44)
        elif act == THROW:
            elbow, wrist, tip = (s * 1.0, 2.16, 0.36), (s * 0.86, 2.16, 0.86), (s * 0.62, 2.36, 1.42)
        elif act == PAIN:
            elbow, wrist, tip = (s * 1.12, 2.3, -0.1), (s * 1.24, 1.84, 0.1), (s * 1.48, 1.26, 0.3)
        else:
            z = s * s0
            elbow, wrist, tip = (s * 1.04, 1.96 + bob, -0.04 - z * 0.16), (s * 1.02, 1.4 + bob, 0.28 - z * 0.22), (s * 0.88, 0.66 + bob, 0.6 - z * 0.3)
        elbow, wrist, tip = V(elbow, float), V(wrist, float), V(tip, float)
        c.ball(shoulder, 0.27, "hide")
        F.strands(c, shoulder, elbow, 0.23, 0.16, "hide", 5, 1.2, 40)
        F.strands(c, elbow, wrist, 0.16, 0.13, "hide", 4, 1.25)
        up = unit(shoulder + (0, 0.3, 0) - elbow)  # the plates are lifted by the arm
        out = unit(V((s, 0.0, 0.1)) - up * (V((s, 0.0, 0.1)) @ up) * 0.6)
        for d, y, r in ((0.13, -0.17, 0.29), (0.08, -0.05, 0.33), (0.0, 0.05, 0.37)):
            plated(c, shoulder + out * d + up * y, (r, r * 0.86, r * 1.04), out * 0.9 + up * (0.35 + y * 2.4), 70, thick=0.03)
        for a in (-48, 0, 48):
            n = unit(out * 0.45 + up * 0.9 + V((0, 0, sin(radians(a)))))
            q = shoulder + up * 0.05 + n * (0.37, 0.32, 0.385)
            F.chain(c, [q, q + n * 0.13 + out * 0.01, q + n * 0.22 - out * 0.05], (0.058, 0.036, 0.006), "horn", "hard")
        n = np.linalg.norm(elbow - wrist)
        with c.put(*frame(elbow, wrist, (s * 0.9, 0.1, 0.6))):
            c.plate((0, -0.52 * n, 0), (0.235, 0.42, 0.235), "plate", (0, 0, 1), 125, thick=0.028, cuts=[((0, 1, 0), 0.2), ((0, -1, 0), 0.2)])
            for y in (0.19, -0.19):
                c.tube((0, -0.52 * n + y - 0.026, 0), (0, -0.52 * n + y + 0.026, 0), 0.232, "trim", inner=0.17)
                for a in range(-100, 101, 40):
                    c.ball((sin(radians(a)) * 0.236, -0.52 * n + y, cos(radians(a)) * 0.236), 0.024, "iron", "hard")
            for x in (-0.09, 0.0, 0.09):
                q = V((x, -0.52 * n, 0.255 - abs(x) * 0.3))
                c.limb(q - (0, 0.11, 0), q + (0, 0.11, 0), 0.027, 0.027, "dark", "paint")
                c.limb(q - (0, 0.09, 0), q + (0, 0.09, 0), 0.014, 0.014, "core", "paint")
            c.limb((0, 0.0, -0.1), (0, 0.1, -0.33), 0.085, 0.01, "horn", "hard")  # a thorn at the elbow
        c.ball(wrist, 0.165, "hide", "hard")
        reach = tip - wrist
        with c.put(*frame(wrist, tip, (s * 0.4, 0.1, 1))):
            n = np.linalg.norm(reach)
            plated(c, (0, -0.06, 0.0), (0.2, 0.2, 0.17), (0, -0.1, 1), 66, edge=9)
            for x, long in ((-0.15, 0.86), (-0.05, 1.0), (0.05, 1.0), (0.15, 0.88)):  # fingers, each ends in a claw
                q = V((x, -0.12, 0.05))
                a, b, e = q + (x * 0.3, -0.2 * n, 0.05), q + (x * 0.5, -0.42 * n * long, 0.04), V((x * 1.25, -n * long, -0.06))
                F.chain(c, [q, a, b], (0.066, 0.06, 0.05), "hide", "hard")
                c.ball(a, 0.07, "plate", "hard")
                F.chain(c, [b, b * 0.5 + e * 0.5 + (0, 0, 0.05), e], (0.055, 0.04, 0.006), "horn", "hard")
            F.chain(c, [(-s * 0.15, -0.02, 0.04), (-s * 0.27, -0.2 * n, 0.1), (-s * 0.26, -0.5 * n, 0.12)], (0.065, 0.05, 0.007), "horn", "hard")
    return c


def look(job):
    """One picture of him, in the light of the game."""
    from make_art import outline
    act, k, yaw = job
    c = keeper(act, k)
    img = c.statue(280, 330, 76.0, yaw, foot=14, feel=c.feel)
    return outline(F.lamps(img, c.relief))


if __name__ == "__main__":
    import sys
    from concurrent.futures import ProcessPoolExecutor
    from PIL import Image
    jobs = [(0, 1.0, 0), (0, 1.0, 35), (0, 1.0, 180)]
    with ProcessPoolExecutor(4) as pool:
        got = list(pool.map(look, jobs))
    whole = Image.new("RGB", (280 * len(got), 330), (46, 42, 54))
    for i, img in enumerate(got):
        whole.paste(img, (280 * i, 0), img)
    whole.resize((whole.width * 2, whole.height * 2), 0).save(sys.argv[1])
