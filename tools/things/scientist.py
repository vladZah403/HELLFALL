"""The people of the laboratories (inside Blender), after Vlad's sheet "SCIENTIST - MODEL REFERENCE", in the blocks of trooper.py: grey
hair, black glasses, a dark shirt with a badge, a long white coat with the red wings, brown trousers, heavy shoes."""
import math

from mathutils import Vector as V
from trooper import bar, block, frame, hole, stained, stump, visage

FEATHERS = ((0.05, 0.013), (0.037, 0.0), (0.024, -0.013))


def wings(k, f, at, s):
    """The sign of the place."""
    first = len(k.parts)
    for x in (-1, 1):
        for long, h in FEATHERS:
            k.loft([[(x * 0.006, h - 0.0045, z), (x * (0.006 + long), h + 0.006, z), (x * (0.012 + long), h + 0.0155, z), (x * 0.006, h + 0.0045, z)] for z in (-0.002, 0.002)], "crimson", 0.0)
    k.loft([[(0, -0.036, z), (0.009, 0.004, z), (0, 0.016, z), (-0.009, 0.004, z)] for z in (-0.002, 0.0025)], "crimson", 0.0)
    k.put(first, tuple(tuple(V(a) * s) for a in f), tuple(at))


def head(k, at, up, look, awake=False):
    first = len(k.parts)
    up, look = V(up).normalized(), V(look)
    look = (look - up * look.dot(up)).normalized()
    visage(k, False, awake, False)
    for x in (-1, 1):
        for sx, sy, w, h in ((0, 0.018, 0.0275, 0.0042), (0, -0.018, 0.0275, 0.0036), (0.026, 0, 0.004, 0.019), (-0.026, 0, 0.004, 0.019)):  # the glasses
            k.box((x * 0.037 + sx, 0.001 + sy, 0.111 - abs(x * 0.037 + sx) * 0.16), (w, h, 0.005), "black", 0.0015, turned=(0, x * 8, 0))
        k.box((x * 0.085, 0.006, 0.045), (0.0035, 0.005, 0.058), "black", 0.001)
        block(k, ((0, 0, x), (0, 1, 0), (x, 0, 0)), (x * 0.09, -0.012, -0.012), (0.017, 0.028, 0.01), "face", 0.004, 0.7)  # ears
        block(k, ((0, 0, x), (0, 1, 0), (x, 0, 0)), (x * 0.086, 0.028, 0.024), (0.014, 0.034, 0.006), "hair5", 0.004, 0.8)
    k.box((0, 0.004, 0.115), (0.011, 0.004, 0.004), "black", 0.001)
    k.loft([[(-w * 0.62, h, z0), (w * 0.62, h, z0), (w, h, z0 * 0.45 + z1 * 0.1), (w, h, z1 * 0.55), (w * 0.6, h, z1), (-w * 0.6, h, z1), (-w, h, z1 * 0.55), (-w, h, z0 * 0.45 + z1 * 0.1)] for h, w, z0, z1 in ((-0.055, 0.052, -0.084, -0.05), (-0.01, 0.08, -0.104, -0.03), (0.04, 0.09, -0.11, 0.03), (0.075, 0.089, -0.104, 0.078), (0.105, 0.076, -0.084, 0.07), (0.126, 0.05, -0.052, 0.04), (0.133, 0.02, -0.024, 0.012))], "hair5", 0.007)
    for x, h, z, long, wide, yaw, up_ in ((-0.056, 0.084, 0.05, 0.05, 0.02, -34, 14), (-0.024, 0.098, 0.056, 0.054, 0.021, -16, 20), (0.01, 0.102, 0.055, 0.056, 0.021, 6, 24), (0.042, 0.094, 0.05, 0.05, 0.02, 26, 16), (0.066, 0.076, 0.038, 0.044, 0.017, 44, 6),
                                          (-0.048, 0.116, -0.004, 0.05, 0.022, -20, 8), (0.0, 0.131, -0.012, 0.054, 0.024, 8, 6), (0.046, 0.118, -0.008, 0.05, 0.022, 26, 4), (-0.03, 0.1, -0.075, 0.044, 0.026, 170, -38), (0.03, 0.098, -0.077, 0.044, 0.026, 190, -38)):  # locks, combed to one side
        a, b = math.radians(yaw), math.radians(up_)
        way = V((math.sin(a) * math.cos(b), math.sin(b), math.cos(a) * math.cos(b)))
        at_ = V((x, h, z))
        bar(k, at_ - way * long * 0.4, at_ + way * long * 0.62, (0, 1, 0), [(0.0, wide * 0.7, 0.008), (0.35, wide, 0.0165), (0.75, wide * 0.85, 0.014), (1.0, wide * 0.3, 0.004)], "hair5", 0.004, 0.5)
    k.put(first, tuple(tuple(a * 1.06) for a in (up.cross(look), up, look)), tuple(at))


def fist(k, wrist, way, back, x):
    """A bare hand."""
    way, back = V(way).normalized(), V(back)
    back = (back - way * back.dot(way)).normalized()
    side, w = way.cross(back) * x, V(wrist)
    bar(k, w - way * 0.02, w + way * 0.085, back, [(0.0, 0.026, 0.024), (0.3, 0.033, 0.024), (0.9, 0.042, 0.021), (1.0, 0.039, 0.018)], "face", 0.004)
    for i in range(4):
        a = w + way * 0.084 + side * (0.031 - i * 0.0205)
        d = (way - back * 0.45).normalized()
        long = (0.048, 0.055, 0.051, 0.041)[i]
        bar(k, a, a + d * long, back, [(0.0, 0.0098, 0.0108), (1.0, 0.009, 0.0098)], "face", 0.002)
        bar(k, a + d * long, a + d * long + (way * 0.4 - back).normalized() * long * 0.7, back, [(0.0, 0.0092, 0.01), (1.0, 0.007, 0.008)], "face", 0.002)
    a = w + way * 0.022 + side * 0.034
    bar(k, a, a + (way * 0.8 + side * 0.6 - back * 0.4).normalized() * 0.062, back, [(0.0, 0.0125, 0.013), (1.0, 0.0085, 0.0095)], "face", 0.002)


def shoe(k, ankle, way, up):
    way, up = V(way).normalized(), V(up)
    up = (up - way * up.dot(way)).normalized()
    x = up.cross(way)
    foot = V(ankle) - up * 0.1
    p = lambda u, h, d: tuple(foot + x * u + up * h + way * d)  # noqa: E731
    k.loft([[p(-w, 0.0, d), p(w, 0.0, d), p(w, 0.03, d), p(-w, 0.03, d)] for d, w in ((-0.1, 0.044), (-0.075, 0.058), (0.0, 0.053), (0.11, 0.066), (0.17, 0.056), (0.2, 0.032))], "tar", 0.005)
    k.loft([[p(-w * 0.8, 0.028, d), p(w * 0.8, 0.028, d), p(w, 0.028 + (h - 0.028) * 0.45, d), p(w * 0.7, h, d), p(-w * 0.7, h, d), p(-w, 0.028 + (h - 0.028) * 0.45, d)] for d, w, h in ((-0.092, 0.044, 0.1), (-0.045, 0.054, 0.135), (0.035, 0.053, 0.128), (0.09, 0.058, 0.094), (0.15, 0.056, 0.076), (0.188, 0.036, 0.055))], "black", 0.006)
    for d, h in ((0.05, 0.121), (0.078, 0.104)):
        k.box((0, 0, 0), (0.026, 0.005, 0.006), "iron", 0.002)
        k.put(len(k.parts) - 1, (tuple(x), tuple(up), tuple(way)), p(0, h, d))


def sleeve(k, elbow, hand, front, x, back, whole=True):
    elbow, hand = V(elbow), V(hand)
    bar(k, elbow, elbow.lerp(hand, 0.84), front, [(0.0, 0.056, 0.058), (0.12, 0.062, 0.064), (0.6, 0.056, 0.058), (1.0, 0.052, 0.054)], "white5", 0.007, 0.5)
    if whole:
        bar(k, elbow.lerp(hand, 0.78), elbow.lerp(hand, 0.98), front, [(0.0, 0.058, 0.06), (0.1, 0.064, 0.066), (0.9, 0.065, 0.067), (1.0, 0.058, 0.06)], "white5", 0.005, 0.5)
        fist(k, hand, hand - elbow, back, x)


def trouser(k, knee, foot, front, whole=True):
    bar(k, knee, V(knee).lerp(V(foot), 0.93 if whole else 0.78), front, [(0.0, 0.074, 0.08), (0.1, 0.08, 0.085), (0.5, 0.075, 0.08, 0.0, -0.006), (0.9, 0.074, 0.078), (1.0, 0.07, 0.074)], "brown5", 0.008, 0.52)


def fallen(k, at, front, look=None, lost=None, awake=False, wound=None, more=()):
    v = {n: V(p) for n, p in at.items()}
    lost = lost or {}
    spine = (v["chest"] - v["hips"]).normalized()
    front = V(front)
    front = (front - spine * front.dot(spine)).normalized()
    side = spine.cross(front)
    to = lambda x, y, z: v["hips"] + side * x + spine * (y - 0.95) + front * z  # noqa: E731
    cuts, later, tails = [], [], []
    for q, x in (("L", 1), ("R", -1)):
        shoulder, elbow, hand = to(x * 0.205, 1.4, 0), v["elbow" + q], v["hand" + q]
        gone = lost.get(q)
        if gone == "arm":
            cuts.append((to(x * 0.245, 1.36, 0), side * x - spine * 0.7, 0.064))
        else:
            later.append((bar, shoulder, shoulder.lerp(elbow, 0.84 if gone == "fore" else 1.04), front, [(0.0, 0.062, 0.068), (0.25, 0.072, 0.076), (0.8, 0.062, 0.064), (1.0, 0.056, 0.058)], "white5", 0.008, 0.5))
            if gone == "fore":
                cuts.append((shoulder.lerp(elbow, 0.86), elbow - shoulder, 0.055))
            else:
                back = front if abs((hand - elbow).normalized().dot(front)) < 0.85 else spine
                later.append((sleeve, elbow, hand, front, x, back, gone != "hand"))
                if gone == "hand":
                    cuts.append((elbow.lerp(hand, 0.86), hand - elbow, 0.046))
        hip, knee, foot = to(x * 0.09, 0.9, 0), v["knee" + q], v["foot" + q]
        gone = lost.get(q.lower())
        tails.append([hip.lerp(knee, t) for t in (0.0, 0.3, 0.62)])
        if gone == "leg":
            cuts.append((to(x * 0.085, 0.84, 0), -spine, 0.088))
            continue
        a, b = (knee - hip).normalized(), (foot - knee).normalized()
        ahead = (a - b) if (a - b).length > 0.25 else front
        later.append((bar, hip, hip.lerp(knee, 0.84 if gone == "shin" else 1.05), ahead, [(0.0, 0.088, 0.1), (0.3, 0.096, 0.104), (0.8, 0.082, 0.088), (1.0, 0.076, 0.082)], "brown5", 0.008, 0.52))
        if gone == "shin":
            cuts.append((hip.lerp(knee, 0.86), knee - hip, 0.074))
            continue
        later.append((trouser, knee, foot, ahead, gone != "foot"))
        if gone == "foot":
            cuts.append((knee.lerp(foot, 0.8), foot - knee, 0.062))
        else:
            later.append((shoe, foot, v["toe" + q] - foot, knee - foot))
    if lost.get("head"):
        cuts.append((to(0, 1.56, 0), spine, 0.055))
    stained(cuts, [*more, *([(wound[0], wound[1] * 2.6), (V(wound[0]) - spine * 0.2 + side * 0.06, wound[1] * 1.7)] if wound else [])])
    for build, *more in later:
        build(k, *more)
    # the skirt of the coat: one piece round both thighs, open in front
    rows, gap = [], []
    for t, (a, b) in enumerate(zip(*tails)):
        mid, across = (a + b) / 2, a - b
        wide = min(across.length / 2, 0.24) + (0.1, 0.112, 0.128)[t]
        across.normalize()
        down = (sum(((q[2] - q[0]) for q in tails), V((0, 0, 0)))).normalized() if t else -spine
        out = across.cross(-down).normalized()
        if out.dot(front) < -0.2:
            out = -out
        deep = (0.128, 0.128, 0.132)[t]
        rows.append([tuple(mid + across * wide * u + out * deep * w) for u, w in ((-0.55, -1), (0.55, -1), (1, -0.5), (1, 0.45), (0.5, 1), (-0.5, 1), (-1, 0.45), (-1, -0.5))])
        half = (0.03, 0.06, 0.092)[t]
        gap.append([tuple(mid + across * half * u + out * (deep + d)) for u, d in ((-1, -0.02), (1, -0.02), (1, 0.006), (-1, 0.006))])
    k.loft(rows, "white5", 0.008)
    k.loft(gap, "brown5", 0.002)
    first = len(k.parts)  # standing
    up, ahead = (0, 1, 0), (0, 0, 1)
    bar(k, (0, 1.5, 0), (0, 0.9, 0), ahead, [(0.0, 0.1, 0.066), (0.06, 0.19, 0.1), (0.28, 0.2, 0.13), (0.68, 0.172, 0.122), (1.0, 0.186, 0.13)], "white5", 0.01, 0.56)
    k.loft([[(-w, h, z), (w, h, z), (w, h, z + 0.012), (-w, h, z + 0.012)] for h, w, z in ((0.95, 0.036, 0.122), (1.1, 0.046, 0.117), (1.33, 0.062, 0.128), (1.44, 0.06, 0.104), (1.505, 0.05, 0.066))], "tar", 0.004)
    block(k, ((1, 0, 0), up, ahead), (0, 0.965, 0.136), (0.044, 0.022, 0.009), "black", 0.003, 0.92, 0.08)
    block(k, ((1, 0, 0), up, ahead), (0, 0.965, 0.147), (0.021, 0.0175, 0.005), "chrome", 0.002, 0.9, 0.08)
    for x in (-1, 1):
        k.loft([[(x * a, h, z + d) for a, d in ((w0, 0), (w1, -0.004), (w1, 0.014), (w0, 0.016))] for h, w0, w1, z in ((1.08, 0.044, 0.062, 0.12), (1.27, 0.054, 0.108, 0.13), (1.325, 0.06, 0.124, 0.126), (1.34, 0.062, 0.094, 0.127), (1.47, 0.052, 0.098, 0.088), (1.515, 0.05, 0.086, 0.05))], "white5", 0.004)
        k.loft([[(x * a, h, z + d) for a, d in ((w0, 0), (w1, -0.004), (w1, 0.012), (w0, 0.012))] for h, w0, w1, z in ((1.5, 0.004, 0.012, 0.09), (1.47, 0.016, 0.048, 0.104), (1.52, 0.032, 0.062, 0.066))], "black", 0.003)
        a = math.radians(x * 38)
        f = ((math.cos(a), 0, -math.sin(a)), up, (math.sin(a), 0, math.cos(a)))
        at = V((math.sin(a) * 0.185, 0.985, math.cos(a) * 0.137))
        block(k, f, at, (0.044, 0.05, 0.007), "white5", 0.003, 0.94, 0.08)
        block(k, f, at + V((0, 0.042, 0)) + V(f[2]) * 0.004, (0.048, 0.012, 0.009), "white5", 0.003, 0.94, 0.08)
        k.cyl((x * 0.046, 1.46, 0.112), (x * 0.008, 1.265, 0.152), 0.0036, "chrome", n=5)
    block(k, ((1, 0, 0), up, ahead), (0, 1.222, 0.15), (0.03, 0.042, 0.004), "eyeball", 0.002, 0.95, 0.08)
    k.box((0, 1.232, 0.1555), (0.015, 0.018, 0.0015), "crimson", 0.0)
    k.box((0, 1.2, 0.1555), (0.021, 0.004, 0.0015), "black", 0.0)
    wings(k, ((0.86, 0, -0.5), up, (0.5, 0, 0.86)), (0.124, 1.365, 0.13), 0.85)
    wings(k, ((-1, 0, 0), up, (0, 0, -1)), (0, 1.33, -0.134), 1.95)
    block(k, ((1, 0, 0), up, (0, 0, -1)), (0, 1.02, -0.128), (0.07, 0.018, 0.007), "white5", 0.003, 0.95, 0.06)
    bar(k, (0, 1.535, -0.01), (0, 1.465, -0.014), ahead, [(0.0, 0.074, 0.07), (0.3, 0.084, 0.08), (1.0, 0.11, 0.084)], "white5", 0.005)
    if not lost.get("head"):
        bar(k, (0, 1.6, 0.004), (0, 1.47, -0.006), ahead, [(0.0, 0.052, 0.056), (1.0, 0.056, 0.06)], "face", 0.004)
    k.put(first, (tuple(side), tuple(spine), tuple(front)), tuple(v["hips"] - spine * 0.95))
    if not lost.get("head"):
        head(k, v["head"], v["head"] - v["neck"], look or front, awake)
    for p, way, r in cuts:
        stump(k, p, way, r)
    if wound:
        hole(k, *wound, side)


def limb(k, what, a, b, c=None, up=(0, 1, 0)):
    a, b = V(a), V(b)
    cut = (a.lerp(b, 0.0), a - b, 0.052 if what == "arm" else 0.07)
    stained([cut])
    if what == "arm":
        sleeve(k, a, b, up, 1, up)
    else:
        trouser(k, a, b, up)
        shoe(k, b, V(c) - b, a - b)
    stump(k, *cut)


def tablet(k, at, turn):
    k.box(at, (0.1, 0.01, 0.135), "black", 0.006, turned=(0, turn, 0))
    k.box((at[0], at[1] + 0.0105, at[2]), (0.084, 0.001, 0.117), "sapphire", 0.0, turned=(0, turn, 0))
