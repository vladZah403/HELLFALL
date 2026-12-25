"""The people of the laboratories (inside Blender), after Vlad's sheet: grey hair, black glasses, a dark shirt with a badge, a long
white coat with the red wings on breast and back, brown trousers, heavy shoes. Joints, front and `lost` as in hero.soldier()."""
import math

import things
from hero import frame, stump
from kit import STAINS
from mathutils import Vector as V


def wings(k, at, across, up, out, s):
    """The sign of the place: feathers on both sides of a point."""
    first = len(k.parts)
    for x in (-1, 1):
        for i, long in enumerate((0.05, 0.036, 0.022)):
            k.box((x * (0.008 + long / 2 + i * 0.002), 0.012 - i * 0.011, 0), (long / 2, 0.0042, 0.0016), "wings", 0.0006, turned=(0, 0, x * 14))
    k.loft([[(0, -0.034, z), (0.008, 0.004, z), (0, 0.012, z), (-0.008, 0.004, z)] for z in (-0.0016, 0.0018)], "wings", 0.0)
    k.put(first, tuple(tuple(V(a) * s) for a in (across, up, out)), tuple(at))


def skull(k, at, up, look, eyes_open=True):
    up, look = V(up).normalized(), V(look)
    look = (look - up * look.dot(up)).normalized()
    first = len(k.parts)
    things.face(k, eyes_open)
    for x in (-0.031, 0.031):
        k.box((x, 0.043, 0.0885), (0.019, 0.0048, 0.005), "grey", 0.002, turned=(0, 0, 9 if x > 0 else -9))
        for sx, sy, w, h in ((0, 0.0135, 0.0215, 0.0028), (0, -0.0135, 0.0215, 0.0022), (0.0205, 0, 0.0026, 0.0145), (-0.0205, 0, 0.0026, 0.0145)):  # the frame
            k.box((x * 1.06 + sx, 0.016 + sy, 0.0965), (w, h, 0.0034), "dark", 0.0012)
        k.box((x * 2.75, 0.022, 0.045), (0.0024, 0.0034, 0.05), "dark", 0.001)
    k.box((0, 0.02, 0.098), (0.012, 0.0026, 0.003), "dark", 0.001)
    k.grown([((0, 0.05, -0.028), (0, 0.062, 0.018), 0.084, 0.07), ((-0.052, 0.03, -0.03), (0.052, 0.03, -0.03), 0.05, 0.05), ((0, -0.02, -0.05), (0, 0.02, -0.05), 0.05, 0.055)]
            + [((x, 0.1 - abs(x) * 0.35, 0.05 - abs(x) * 0.3), (x + 0.022, 0.108 - abs(x) * 0.4, 0.0), 0.024, 0.026) for x in (-0.06, -0.035, -0.01, 0.015, 0.042)]
            + [((x * 0.084, 0.02, 0.03), (x * 0.086, -0.012, 0.026), 0.013, 0.008) for x in (-1, 1)], "grey", voxel=0.0075, faces=800, soft=1, ripple=0.007)
    k.put(first, tuple(tuple(a * 1.04) for a in (up.cross(look), up, look)), tuple(at))


def cuffed(k, elbow, hand, front):
    elbow, hand = V(elbow), V(hand)
    way = (hand - elbow).normalized()
    f = frame(elbow, hand, front)
    first = len(k.parts)
    k.lathe((0, 0, 0), [(-0.03, 0.046), (-0.032, 0.058), (0.02, 0.06), (0.024, 0.046), (-0.03, 0.046)], "coat", 0.004, n=10)
    k.put(first, tuple(tuple(a) for a in f), tuple(elbow.lerp(hand, 0.88)))
    back = V(front) if abs(way.dot(V(front))) < 0.85 else way.orthogonal()
    things.hand(k, hand + way * 0.012, way, back, "skin")


def shoe(k, knee, foot, toe, front):
    knee, foot, toe = V(knee), V(foot), V(toe)
    way = (toe - foot).normalized()
    up = (knee - foot).normalized()
    up = up - way * up.dot(way)
    up = up.normalized() if up.length > 0.2 else V(front)
    first = len(k.parts)
    k.grown([((0, 0.03, -0.012), (0, 0.0, -0.012), 0.062, 0.06), ((0, -0.014, -0.01), (0, -0.026, 0.11), 0.056, 0.046)], "shoe", voxel=0.01, faces=420, soft=2)
    k.loft([[(x * w, y, z) for x, y in ((-1, -0.084), (1, -0.084), (1, -0.056), (-1, -0.056))] for z, w in ((-0.08, 0.036), (-0.06, 0.05), (0.01, 0.045), (0.1, 0.054), (0.145, 0.042), (0.165, 0.02))], "rubber", 0.004)
    for i in range(3):
        k.cyl((-0.02, 0.036 - i * 0.012, 0.036 + i * 0.018), (0.02, 0.036 - i * 0.012, 0.036 + i * 0.018), 0.0035, "dark", n=5)
    k.put(first, (tuple(up.cross(way)), tuple(up), tuple(way)), tuple(foot))


def tablet(k, at, turned=(0, 0, 0)):
    k.box(at, (0.095, 0.008, 0.13), "dark", 0.006, turned=turned)


def scientist(k, at, front, look=None, lost=None, eyes_open=False, wound=None):
    v = {n: V(p) for n, p in at.items()}
    lost = lost or {}
    spine = (v["chest"] - v["hips"]).normalized()
    front = V(front)
    front = (front - spine * front.dot(spine)).normalized()
    side = spine.cross(front)
    to = lambda x, y, z: v["hips"] + side * x + spine * (y - 0.98) + front * z  # noqa: E731
    ends = []
    cuts, coat, legs, later = [], [(to(-0.05, 1.0, 0), to(0.05, 1.0, 0), 0.122, 0.122), (to(0, 1.05, 0), to(0, 1.28, 0), 0.128, 0.138), (to(-0.07, 1.38, 0), to(0.07, 1.38, 0), 0.134, 0.134)], [], []
    for q, x in (("L", 1), ("R", -1)):
        shoulder, elbow, hand = to(x * 0.19, 1.44, 0), v["elbow" + q], v["hand" + q]
        coat.append((to(0, 1.44, 0), shoulder, 0.078, 0.078))
        gone = lost.get(q)
        if gone == "arm":
            cuts.append((to(x * 0.245, 1.4, 0), side * x - spine * 0.7, 0.07))
        else:
            end = shoulder.lerp(elbow, 0.86) if gone == "fore" else elbow
            coat.append((shoulder, end, 0.079, 0.064))
            if gone == "fore":
                cuts.append((end + (elbow - shoulder).normalized() * 0.045, elbow - shoulder, 0.06))
            else:
                end = elbow.lerp(hand, 0.8) if gone == "hand" else elbow.lerp(hand, 0.94)
                coat.append((elbow, end, 0.064, 0.05))
                if gone == "hand":
                    cuts.append((end + (hand - elbow).normalized() * 0.03, hand - elbow, 0.045))
                else:
                    later.append((cuffed, elbow, hand, front))
        hip, knee, foot = to(x * 0.085, 0.97, 0), v["knee" + q], v["foot" + q]
        gone = lost.get(q.lower())
        for z, r in ((-0.03, 0.118), (0.035, 0.104)):  # the coat hangs along the thigh, open before
            a = hip + side * x * 0.045 + front * z
            coat.append((a, a.lerp(knee + side * x * 0.05 + front * z, 0.42 if gone == "leg" else 0.74), r, r * 0.98))
        ends.append([hip.lerp(knee, t) + side * x * 0.03 - front * 0.06 for t in (0.2, 0.42) + (() if gone == "leg" else (0.62,))])
        if gone == "leg":
            cuts.append((to(x * 0.085, 0.86, 0), -spine, 0.09))
            continue
        end = hip.lerp(knee, 0.88) if gone == "shin" else knee
        legs.append((hip, end, 0.105, 0.08))
        if gone == "shin":
            cuts.append((end + (knee - hip).normalized() * 0.05, knee - hip, 0.072))
            continue
        end = knee.lerp(foot, 0.84) if gone == "foot" else knee.lerp(foot, 0.95)
        legs.append((knee, end, 0.08, 0.072))
        if gone == "foot":
            cuts.append((end + (foot - knee).normalized() * 0.03, foot - knee, 0.058))
        else:
            later.append((shoe, knee, foot, v["toe" + q], front))
    coat += [(a, b, 0.07, 0.07) for a, b in zip(*ends) if (a - b).length < 0.42]  # the back of the coat hangs between the thighs
    if lost.get("head"):
        cuts.append((v["neck"], v["neck"] - v["chest"], 0.055))
    red = [(tuple(p), r * 3.0) for p, _, r in cuts] + ([(tuple(wound[0]), wound[1] * 2.6), (tuple(V(wound[0]) - spine * 0.16 + side * 0.05), wound[1] * 1.6)] if wound else [])
    for m in ("coat", "trousers", "suit", "skin"):
        STAINS[m] = red
    k.grown(coat, "coat", voxel=0.013, faces=4200, soft=3, ripple=0.013)
    if legs:
        k.grown(legs, "trousers", voxel=0.013, faces=1800, soft=3, ripple=0.015)
    for build, *more in later:
        build(k, *more)
    first = len(k.parts)  # standing
    k.loft([[(x * w, y, z + d) for x, d in ((-1, 0), (1, 0), (1, 0.012), (-1, 0.012))] for y, w, z in ((1.0, 0.036, 0.122), (1.15, 0.042, 0.132), (1.32, 0.05, 0.142), (1.42, 0.056, 0.128), (1.49, 0.05, 0.085))], "suit", 0.003)
    k.box((0, 1.0, 0.134), (0.044, 0.02, 0.008), "rubber", 0.003)
    k.box((0, 1.0, 0.143), (0.021, 0.0165, 0.004), "steel", 0.002)
    for x in (-1, 1):
        k.loft([[(x * a, y, z + d) for a, d in ((w0, 0), (w1, 0.004), (w1, 0.014), (w0, 0.012))] for y, w0, w1, z in ((1.13, 0.036, 0.05, 0.131), (1.3, 0.036, 0.098, 0.138), (1.36, 0.045, 0.108, 0.133), (1.375, 0.05, 0.082, 0.132), (1.47, 0.05, 0.088, 0.088))], "coat", 0.003)
        k.box((x * 0.028, 1.475, 0.092), (0.03, 0.022, 0.007), "suit", 0.004, turned=(-38, 0, x * 26))
        k.tube([(x * 0.045, 1.49, 0.075), (x * 0.03, 1.38, 0.152), (0.004, 1.29, 0.162)], 0.0028, "steel", n=4)
        k.box((x * 0.1, 1.03, 0.104), (0.046, 0.05, 0.007), "coat", 0.004, turned=(0, x * 34, 0))
        k.box((x * 0.1, 1.076, 0.108), (0.048, 0.01, 0.007), "coat", 0.003, turned=(0, x * 34, 0))
    k.box((0.004, 1.248, 0.163), (0.026, 0.036, 0.003), "sheet", 0.002)
    k.box((0.004, 1.254, 0.1665), (0.0125, 0.0145, 0.0012), "wings", 0.0)
    k.box((0.004, 1.227, 0.1665), (0.018, 0.0032, 0.0012), "dark", 0.0)
    wings(k, (0.106, 1.352, 0.131), (0.86, 0, -0.5), (0, 1, 0), (0.5, 0, 0.86), 0.78)
    wings(k, (0, 1.33, -0.141), (-1, 0, 0), (0, 1, 0), (0, 0, -1), 1.75)
    k.box((0, 1.06, -0.13), (0.055, 0.016, 0.007), "coat", 0.004)
    k.lathe((0, 0, 0), [(1.455, 0.1), (1.45, 0.112), (1.5, 0.096), (1.52, 0.082), (1.515, 0.074), (1.455, 0.1)], "coat", 0.003, n=14)
    k.put(first, (tuple(side), tuple(spine), tuple(front)), tuple(v["hips"] - spine * 0.98))
    if not lost.get("head"):
        k.grown([(v["neck"] - spine * 0.05, v["head"] - (v["head"] - v["neck"]) * 0.3, 0.056, 0.05)], "skin", voxel=0.008, faces=220, soft=1)
        skull(k, v["head"], v["head"] - v["neck"], look or front, eyes_open)
    for p, way, r in cuts:
        stump(k, p, way, r)
    if wound:
        import hero
        hero.hole(k, wound, side, spine)


def limb(k, what, a, b, c=None, up=(0, 1, 0)):
    a, b = V(a), V(b)
    if what == "arm":
        k.grown([(a, a.lerp(b, 0.94), 0.062, 0.05)], "coat", voxel=0.012, faces=450, soft=2, ripple=0.012)
        cuffed(k, a, b, up)
    else:
        k.grown([(a, a.lerp(b, 0.95), 0.078, 0.07)], "trousers", voxel=0.012, faces=500, soft=2, ripple=0.014)
        shoe(k, a, b, c, up)
    stump(k, a - (b - a).normalized() * (0.052 if what == "arm" else 0.066), a - b, 0.056 if what == "arm" else 0.07)
