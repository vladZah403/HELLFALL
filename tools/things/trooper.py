"""The player (inside Blender), after Vlad's sheet "SOLDIER - MODEL REFERENCE": few, large, faceted blocks. Every limb is a bar with
eight sides whose girth is told along the way; between the green ones dark joints. The paint is in steps (kit.py, "toon").
He stands on the origin and looks along +z; 1.84 metres. fallen() lays his comrades down by their joints, without what they lost."""
import math

from kit import STAINS
from mathutils import Vector as V

CUT = 0.56  # how much of a side the corners leave


def frame(a, b, front):
    """Of a bar from a (above) to b: across, up, ahead."""
    y = (V(a) - V(b)).normalized()
    z = V(front) - y * V(front).dot(y)
    z = z.normalized() if z.length > 1e-3 else y.orthogonal().normalized()
    return y.cross(z), y, z


def ring(mid, x, z, wide, deep, cut=CUT):
    """Eight corners: a rectangle without its corners."""
    return [tuple(mid + x * (wide * u) + z * (deep * v)) for u, v in ((-cut, -1), (cut, -1), (1, -cut), (1, cut), (cut, 1), (-cut, 1), (-1, cut), (-1, -cut))]


def bar(k, a, b, front, girth, mat, bevel=0.007, cut=CUT):
    """From a to b; girth: [share of the way, half its width, half its depth, moved aside, moved ahead]."""
    a, b = V(a), V(b)
    x, y, z = frame(a, b, front)
    k.loft([ring(a.lerp(b, g[0]) + x * (g[3] if len(g) > 3 else 0) + z * (g[4] if len(g) > 4 else 0), x, z, g[1], g[2], cut) for g in girth], mat, bevel)


def ribs(k, a, b, front, r0, r1, n=3):
    """A joint: dark rings one after the other."""
    for i in range(n):
        t0, t1 = i / n, (i + 1) / n
        r = r0 + (r1 - r0) * (t0 + t1) / 2
        bar(k, V(a).lerp(V(b), t0), V(a).lerp(V(b), t1), front, [(0.0, r * 0.88, r * 0.88), (0.22, r, r), (0.78, r, r), (1.0, r * 0.88, r * 0.88)], "tar", 0.004)


def block(k, frame_, at, half, mat, bevel=0.007, taper=0.8, front_cut=0.25):
    """A slab that lies on something: large behind, smaller before. half: across, up, out."""
    x, y, z = (V(f) for f in frame_)
    at = V(at)
    out = lambda w, h, d: [tuple(at + x * (half[0] * w * u) + y * (half[1] * h * v) + z * (half[2] * d)) for u, v in ((-1 + front_cut, -1), (1 - front_cut, -1), (1, -1 + front_cut), (1, 1 - front_cut), (1 - front_cut, 1), (-1 + front_cut, 1), (-1, 1 - front_cut), (-1, -1 + front_cut))]  # noqa: E731
    k.loft([out(0.97, 0.97, -1), out(1, 1, -0.6), out(1, 1, 0.25), out(taper, taper, 1)], mat, bevel)


def glove(k, wrist, way, back, side, closed=0.55):
    """Blocks: the palm, four fingers in two pieces, a thumb. `side`: 1 the left hand."""
    way, back = V(way).normalized(), V(back)
    back = (back - way * back.dot(way)).normalized()
    x = way.cross(back) * side  # towards the thumb
    w = V(wrist)
    bar(k, w, w + way * 0.095, back, [(0.0, 0.034, 0.028), (0.25, 0.046, 0.031), (0.9, 0.05, 0.028), (1.0, 0.046, 0.024)], "tar", 0.005)
    block(k, (x, way, back), w + way * 0.05 + back * 0.028, (0.032, 0.028, 0.009), "black", 0.003)
    block(k, (x, way, back), w + way * 0.052 + back * 0.037, (0.018, 0.007, 0.004), "orange", 0.002)
    turn = lambda v, a: v * math.cos(a) - back * math.sin(a)  # noqa: E731
    for i in range(4):
        a = w + way * 0.094 + x * (0.036 - i * 0.024) - back * 0.002
        long = (0.05, 0.056, 0.052, 0.042)[i]
        d0 = turn(way, closed * 1.1)
        b = a + d0 * long
        d1 = turn(way, closed * 2.9)
        bar(k, a, b, back, [(0.0, 0.0115, 0.013), (0.85, 0.0115, 0.0125), (1.0, 0.01, 0.011)], "tar", 0.003)
        bar(k, b, b + d1 * long * 0.75, back, [(0.0, 0.0108, 0.012), (0.8, 0.0105, 0.0115), (1.0, 0.008, 0.009)], "tar", 0.003)
    a = w + way * 0.03 + x * 0.044
    b = a + (way * 0.7 + x * 0.6 - back * 0.35 * (1 + closed)).normalized() * 0.046
    bar(k, a, b, back, [(0.0, 0.015, 0.016), (1.0, 0.013, 0.014)], "tar", 0.003)
    bar(k, b, b + (way * 0.8 - x * 0.1 - back * 0.7 * closed).normalized() * 0.036, back, [(0.0, 0.0125, 0.013), (1.0, 0.009, 0.01)], "tar", 0.003)


def boot(k, ankle, way, up=(0, 1, 0)):
    """`way`: where the toes are, `up`: where the shin is."""
    way, up = V(way).normalized(), V(up)
    up = (up - way * up.dot(way)).normalized()
    x = up.cross(way)
    foot = V(ankle) - up * 0.12
    p = lambda u, h, d: tuple(foot + x * u + up * h + way * d)  # noqa: E731
    slab = lambda rows, mat, bevel=0.006: k.loft([[p(-w * 0.7, h0, d), p(w * 0.7, h0, d), p(w, (h0 * 0.6 + h1 * 0.4), d), p(w * 0.8, h1, d), p(-w * 0.8, h1, d), p(-w, (h0 * 0.6 + h1 * 0.4), d)] for d, w, h0, h1 in rows], mat, bevel)  # noqa: E731
    sole = [(-0.115, 0.05), (-0.09, 0.068), (0.0, 0.062), (0.12, 0.078), (0.19, 0.068), (0.222, 0.042)]
    k.loft([[p(-w, 0.0, d), p(w, 0.0, d), p(w, 0.036, d), p(-w, 0.036, d)] for d, w in sole], "black", 0.005)
    slab([(-0.1, 0.05, 0.034, 0.12), (-0.05, 0.062, 0.034, 0.175), (0.04, 0.06, 0.034, 0.165), (0.1, 0.062, 0.034, 0.118), (0.15, 0.058, 0.034, 0.092)], "tar")
    slab([(0.108, 0.072, 0.034, 0.1), (0.13, 0.074, 0.034, 0.108), (0.18, 0.064, 0.034, 0.09), (0.21, 0.044, 0.034, 0.062)], "orange", 0.007)  # the cap
    slab([(-0.118, 0.045, 0.034, 0.085), (-0.1, 0.06, 0.034, 0.094), (-0.055, 0.066, 0.034, 0.088)], "orange", 0.006)
    for d, h in ((0.05, 0.158), (0.085, 0.132)):  # straps over the instep
        k.loft([[p(-0.066, 0.05, d + t), p(0.066, 0.05, d + t), p(0.062, h, d + t), p(-0.062, h, d + t)] for t in (-0.013, 0.013)], "black", 0.004)


def thigh(k, hip, knee, ankle, front, x, whole=True):
    hip, knee, ankle, front = V(hip), V(knee), V(ankle), V(front)
    bar(k, hip, hip.lerp(knee, 0.8), front, [(0.0, 0.098, 0.115, 0.0, 0.0), (0.18, 0.116, 0.128, x * 0.008), (0.55, 0.114, 0.12, x * 0.01), (0.9, 0.095, 0.1), (1.0, 0.084, 0.09)], "moss", 0.009, 0.5)
    if whole:
        ribs(k, hip.lerp(knee, 0.79), knee.lerp(ankle, 0.12), front, 0.08, 0.078)
        f = frame(knee, ankle, front)
        block(k, f, knee + f[2] * 0.09 - f[1] * 0.005, (0.066, 0.088, 0.038), "moss", 0.009, 0.62, 0.34)  # the knee


def shin(k, knee, ankle, front, whole=True):
    knee, ankle, front = V(knee), V(ankle), V(front)
    f = frame(knee, ankle, front)
    bar(k, knee.lerp(ankle, 0.14), knee.lerp(ankle, 0.8), front, [(0.0, 0.074, 0.078), (0.16, 0.092, 0.096, 0.0, -0.006), (0.42, 0.094, 0.1, 0.0, -0.012), (0.75, 0.074, 0.078, 0.0, -0.004), (1.0, 0.066, 0.068)], "moss", 0.009, 0.5)
    if whole:
        bar(k, knee.lerp(ankle, 0.78), knee.lerp(ankle, 0.94), front, [(0.0, 0.072, 0.074), (0.2, 0.084, 0.086), (0.8, 0.084, 0.086), (1.0, 0.074, 0.076)], "moss", 0.007)  # the band over the boot
        at = knee.lerp(ankle, 0.86)
        block(k, f, at + f[2] * 0.09, (0.04, 0.027, 0.01), "chrome", 0.004, 0.86, 0.1)
        block(k, f, at + f[2] * 0.099, (0.028, 0.0165, 0.006), "orange", 0.003, 0.9, 0.05)


def upper_arm(k, shoulder, elbow, wrist, front, whole=True):
    shoulder, elbow, wrist, front = V(shoulder), V(elbow), V(wrist), V(front)
    bar(k, shoulder, shoulder.lerp(elbow, 0.82), front, [(0.0, 0.06, 0.066), (0.4, 0.068, 0.073), (0.85, 0.07, 0.074), (1.0, 0.061, 0.063)], "moss", 0.008, 0.5)
    if whole:
        ribs(k, shoulder.lerp(elbow, 0.8), elbow.lerp(wrist, 0.2), front, 0.064, 0.064)


def forearm(k, elbow, wrist, front, x, back, closed, whole=True):
    elbow, wrist, front = V(elbow), V(wrist), V(front)
    bar(k, elbow.lerp(wrist, 0.18), elbow.lerp(wrist, 0.96), front, [(0.0, 0.062, 0.064), (0.14, 0.078, 0.08), (0.45, 0.078, 0.08), (0.86, 0.06, 0.062), (0.88, 0.068, 0.07), (1.0, 0.066, 0.068)], "moss", 0.008, 0.5)
    f = frame(elbow, wrist, V(back))
    block(k, f, elbow.lerp(wrist, 0.36) + f[2] * 0.08, (0.05, 0.085, 0.018), "moss", 0.007, 0.74, 0.3)
    way = (wrist - elbow).normalized()
    if whole:
        bar(k, wrist - way * 0.012, wrist + way * 0.02, front, [(0.0, 0.05, 0.05), (1.0, 0.042, 0.04)], "tar", 0.003)
        glove(k, wrist + way * 0.012, way, back, x, closed)


def pauldron(k, x):
    """A cap of a few large faces that comes down over the arm, its rim is a step."""
    rows = []
    for h, inn, out, deep in ((1.36, 0.215, 0.39, 0.112), (1.385, 0.19, 0.408, 0.136), (1.455, 0.168, 0.4, 0.144), (1.52, 0.162, 0.362, 0.128), (1.562, 0.165, 0.3, 0.094), (1.58, 0.18, 0.25, 0.05)):
        mid, wide = (inn + out) / 2, (out - inn) / 2
        rows.append([(x * (mid + wide * u), h - (0.03 * (u + 1) if h < 1.4 else 0), deep * v) for u, v in ((-0.6, -1), (0.45, -1), (1, -0.5), (1, 0.5), (0.45, 1), (-0.6, 1), (-1, 0.5), (-1, -0.5))])
    k.loft(rows, "moss", 0.01)
    rim = []
    for h, grow in ((1.345, 0.0), (1.35, 0.013), (1.392, 0.016), (1.4, 0.004)):
        inn, out, deep = 0.205, 0.407 + grow, 0.134 + grow
        mid, wide = (inn + out) / 2, (out - inn) / 2
        rim.append([(x * (mid + wide * u), h - 0.03 * (u + 1), deep * v) for u, v in ((-0.6, -1), (0.45, -1), (1, -0.5), (1, 0.5), (0.45, 1), (-0.6, 1), (-1, 0.5), (-1, -0.5))])
    k.loft(rim, "moss", 0.006)
    stripe = [(0.412, 1.40), (0.408, 1.455), (0.371, 1.523), (0.308, 1.567), (0.255, 1.585)]  # over the middle, from the rim up
    k.loft([[(x * (a + d), h + e, z) for z, d, e in ((-0.014, 0.0, 0.0), (0.014, 0.0, 0.0), (0.014, -0.02, -0.014), (-0.014, -0.02, -0.014))] for a, h in stripe], "orange", 0.002)
    for z in (-0.088, 0.088):
        k.cyl((x * 0.392, 1.383, z), (x * 0.414, 1.381, z * 1.03), 0.009, "chrome", n=6, bevel=0.002)


def bottles(k, z, out):
    """Two of them, side by side; `out`: 1 on the breast, -1 on the back."""
    for x in (-0.056, 0.056):
        k.cyl((x, 1.21, z), (x, 1.37, z), 0.0375, "chrome", n=10, bevel=0.004)
        k.cyl((x, 1.2, z), (x, 1.222, z), 0.041, "iron", n=10, bevel=0.004)
        k.cyl((x, 1.366, z), (x, 1.4, z), 0.0415, "crimson", n=10, bevel=0.006)
        k.cyl((x, 1.4, z), (x, 1.415, z), 0.029, "crimson", n=10, bevel=0.005)
        k.box((x, 1.238, z + out * 0.037), (0.014, 0.007, 0.003), "crimson", 0.001)
        k.box((x, 1.315, z + out * 0.036), (0.045, 0.008, 0.006), "iron", 0.003)


def trunk(k, neck=True):
    up, ahead = (0, 1, 0), (0, 0, 1)
    top = lambda h: (0, h, 0)  # noqa: E731
    # hips, waist, the dark body under the vest
    bar(k, top(1.0), top(0.8), ahead, [(0.0, 0.185, 0.135), (0.3, 0.2, 0.145), (0.68, 0.17, 0.13), (1.0, 0.075, 0.095)], "moss", 0.01, 0.6)
    for x in (-1, 1):
        block(k, ((1, 0, 0), up, (0, 0, -1)), (x * 0.085, 0.915, -0.135), (0.074, 0.075, 0.03), "moss", 0.009, 0.7, 0.35)
    block(k, ((1, 0, 0), up, ahead), (0, 0.875, 0.118), (0.06, 0.075, 0.028), "moss", 0.007, 0.75, 0.35)
    bar(k, top(1.16), top(0.99), ahead, [(0.0, 0.178, 0.132), (0.5, 0.182, 0.137), (1.0, 0.184, 0.138)], "moss", 0.007, 0.6)
    bar(k, top(1.53), top(1.12), ahead, [(0.0, 0.15, 0.09), (0.12, 0.215, 0.125), (0.45, 0.23, 0.145), (0.85, 0.19, 0.138), (1.0, 0.172, 0.126)], "tar", 0.01, 0.6)
    # the vest: a dark shell before and behind
    for s in (1, -1):
        z = lambda d: s * d  # noqa: E731
        outline = ((-0.8, -1), (0.8, -1), (1, -0.78), (1, 0.55), (0.72, 1), (-0.72, 1), (-1, 0.55), (-1, -0.78))
        k.loft([[(u * w, 1.3 + v * h, z(d)) for u, v in outline] for w, h, d in ((0.19, 0.17, 0.09), (0.2, 0.182, 0.135), (0.196, 0.178, 0.178), (0.168, 0.152, 0.2))], "black", 0.01)
        k.loft([[(u * w, 1.303 + v * h, z(d)) for u, v in outline] for w, h, d in ((0.128, 0.12, 0.19), (0.128, 0.12, 0.208), (0.118, 0.11, 0.21))], "tar", 0.005)
        bottles(k, z(0.232), s)
        block(k, ((1, 0, 0), up, (0, 0, s)), (0.143, 1.418, z(0.19)), (0.022, 0.015, 0.008), "chrome", 0.003, 0.9, 0.1)
        block(k, ((1, 0, 0), up, (0, 0, s)), (0.143, 1.418, z(0.197)), (0.015, 0.009, 0.005), "orange", 0.002, 0.9, 0.05)
        block(k, ((1, 0, 0), up, (0, 0, s)), (0, 1.125, z(0.158)), (0.1, 0.03, 0.018), "moss", 0.006, 0.86)
        for x in (-1, 1):  # the green yoke over the shoulders
            k.loft([[(x * (0.125 + u * 0.036), h, z(d + e)) for u, e in ((-1, 0), (1, 0), (1, 0.024), (-1, 0.024))] for h, d in ((1.44, 0.168), (1.5, 0.14), (1.555, 0.075), (1.57, -0.004))], "moss", 0.007)
            block(k, ((1, 0, 0), up, (0, 0, s)), (x * 0.125, 1.462, z(0.187)), (0.027, 0.012, 0.007), "iron", 0.003, 0.9, 0.1)
    # belt
    bar(k, top(1.045), top(0.975), ahead, [(0.0, 0.19, 0.143), (0.15, 0.2, 0.152), (0.85, 0.2, 0.152), (1.0, 0.19, 0.143)], "black", 0.005, 0.62)
    block(k, ((1, 0, 0), up, ahead), (0, 1.01, 0.158), (0.058, 0.042, 0.012), "chrome", 0.006, 0.88, 0.14)
    block(k, ((1, 0, 0), up, ahead), (0, 1.01, 0.169), (0.036, 0.024, 0.006), "iron", 0.003, 0.9, 0.1)
    for lon, mat in ((44, "moss"), (-44, "moss"), (76, "black"), (-76, "black"), (122, "black"), (-122, "black"), (150, "moss"), (-150, "moss")):
        a = math.radians(lon)
        f = ((math.cos(a), 0, -math.sin(a)), up, (math.sin(a), 0, math.cos(a)))
        at = V((math.sin(a) * 0.204, 1.0, math.cos(a) * 0.166))
        out = V(f[2])
        block(k, f, at, (0.04, 0.055, 0.03), mat, 0.007, 0.9, 0.16)
        block(k, f, at + V((0, 0.032, 0)) + out * 0.022, (0.042, 0.024, 0.014), mat, 0.005, 0.92, 0.12)
        k.cyl(tuple(at + V((0, 0.016, 0)) + out * 0.03), tuple(at + V((0, 0.016, 0)) + out * 0.043), 0.008, "brassy" if mat == "moss" else "iron", n=6, bevel=0.002)
    # neck and collar
    if neck:
        bar(k, top(1.63), top(1.5), ahead, [(0.0, 0.062, 0.066), (0.5, 0.066, 0.07), (1.0, 0.085, 0.085)], "tar", 0.005)
    bar(k, top(1.585), top(1.52), ahead, [(0.0, 0.082, 0.088), (0.3, 0.092, 0.098), (1.0, 0.115, 0.108)], "black", 0.006)
    for x in (1, -1):
        pauldron(k, x)


def visage(k, grim=True, awake=True, bloody=True):
    """The face, round the middle of the skull."""
    # the face: rings from the chin up; a ring: half its width at the back, at the cheeks, how far the front goes, how wide the front is
    rows = []
    for h, cheek, fore, nose in ((-0.132, 0.03, 0.082, 0.022), (-0.122, 0.044, 0.1, 0.034), (-0.09, 0.066, 0.1, 0.04), (-0.05, 0.079, 0.1, 0.044), (-0.012, 0.084, 0.1, 0.046), (0.03, 0.083, 0.094, 0.05), (0.07, 0.08, 0.09, 0.05)):
        rows.append([(-cheek * 0.8, h, -0.07), (cheek * 0.8, h, -0.07), (cheek, h, -0.01), (cheek * 0.94, h, 0.045), (nose, h, fore), (-nose, h, fore), (-cheek * 0.94, h, 0.045), (-cheek, h, -0.01)])
    k.loft(rows, "face", 0.006)
    k.loft([[(-0.011, 0.026, 0.088), (0.011, 0.026, 0.088), (0.007, 0.026, 0.106), (-0.007, 0.026, 0.106)], [(-0.019, -0.042, 0.09), (0.019, -0.042, 0.09), (0.0105, -0.038, 0.131), (-0.0105, -0.038, 0.131)], [(-0.016, -0.05, 0.09), (0.016, -0.05, 0.09), (0.008, -0.05, 0.12), (-0.008, -0.05, 0.12)]], "face", 0.003)
    for x in (-1, 1):
        if awake:
            k.box((x * 0.036, 0.003, 0.0955), (0.0195, 0.0095, 0.006), "eyeball", 0.003, turned=(0, x * 16, 0))
            k.box((x * 0.033, 0.003, 0.1015), (0.0075, 0.0092, 0.0025), "iris", 0.001, turned=(0, x * 16, 0))
        else:
            k.box((x * 0.036, -0.002, 0.099), (0.0195, 0.0022, 0.003), "brow", 0.001, turned=(0, x * 16, x * -6))
        k.box((x * 0.037, 0.0275 if grim else 0.032, 0.0985), (0.0265, 0.0075, 0.008), "brow", 0.002, turned=(0, x * 16, x * (17 if grim else 4)))
        if awake:
            k.box((x * 0.036, 0.0135, 0.1005), (0.0215, 0.0028, 0.0035), "brow", 0.001, turned=(0, x * 16, x * 8))
        if not bloody:
            continue
        k.box((x * 0.062, -0.036, 0.0755), (0.016, 0.012, 0.0022), "crimson", 0.001, turned=(0, x * 52, x * 24))  # not all of it is his own
        k.box((x * 0.056, -0.063, 0.081), (0.0055, 0.014, 0.002), "crimson", 0.001, turned=(0, x * 50, x * 10))
    k.box((0, -0.083, 0.1), (0.027, 0.0032, 0.003), "brow", 0.001)
    k.box((0, -0.096, 0.1), (0.018, 0.004, 0.0035), "face", 0.002)


def head(k, at=(0, 1.69, 0.012), up=(0, 1, 0), look=(0, 0, 1), awake=True):
    """The face in its helmet, half as large again as it would be in earnest."""
    first = len(k.parts)
    up, look = V(up).normalized(), V(look)
    look = (look - up * look.dot(up)).normalized()
    visage(k, True, awake)
    # the helmet: a cap of twelve sides, its brim, the comb
    k.lathe((0, 0, 0), [(0.036, 0.09), (0.036, 0.121), (0.075, 0.124), (0.12, 0.11), (0.15, 0.078), (0.163, 0.036), (0.165, 0.001), (0.145, 0.001), (0.1, 0.09), (0.036, 0.09)], "moss", 0.007, n=12)
    k.put(len(k.parts) - 1, ((1, 0, 0), (0, 1, 0), (0, 0, 1.13)), (0, 0, -0.004))
    k.lathe((0, 0, 0), [(0.026, 0.108), (0.026, 0.131), (0.05, 0.132), (0.056, 0.122), (0.05, 0.108), (0.026, 0.108)], "moss", 0.005, n=12)
    k.put(len(k.parts) - 1, ((1, 0, 0), (0, 1, 0), (0, 0, 1.13)), (0, 0, -0.004))
    k.loft([[(u * 0.026, h + v * 0.014, z) if abs(z) < 0.09 else (u * 0.026, h, z + (0.014 if z > 0 else -0.014) * v) for u, v in ((-1, 0), (1, 0), (0.8, 1), (-0.8, 1))] for z, h in ((-0.134, 0.075), (-0.118, 0.118), (-0.078, 0.15), (0.0, 0.17), (0.07, 0.151), (0.11, 0.12), (0.126, 0.085))], "moss", 0.005)
    bar(k, (0, 0.05, -0.085), (0, -0.075, -0.075), (0, 0, 1), [(0.0, 0.105, 0.05), (0.7, 0.1, 0.048), (0.72, 0.106, 0.054), (1.0, 0.098, 0.05)], "moss", 0.007, 0.62)  # over the neck
    block(k, ((1, 0, 0), (0, 1, 0), (0, 0, -1)), (0, 0.062, -0.142), (0.03, 0.022, 0.009), "moss", 0.004, 0.86, 0.15)
    block(k, ((1, 0, 0), (0, 0.97, -0.24), (0, 0.24, 0.97)), (0, 0.082, 0.14), (0.038, 0.026, 0.012), "chrome", 0.004, 0.9, 0.12)
    block(k, ((1, 0, 0), (0, 0.97, -0.24), (0, 0.24, 0.97)), (0, 0.0845, 0.151), (0.025, 0.0155, 0.006), "lampglass", 0.002, 0.9, 0.05)
    for x in (-1, 1):
        for a in (52, 128):
            r = math.radians(a)
            k.cyl((x * math.sin(r) * 0.118, 0.075, math.cos(r) * 0.134), (x * math.sin(r) * 0.13, 0.077, math.cos(r) * 0.147), 0.008, "chrome", n=6, bevel=0.002)
        # ear cups
        bar(k, (x * 0.1, -0.018, 0.0), (x * 0.148, -0.018, 0.0), (0, 0, 1), [(0.0, 0.054, 0.05), (0.55, 0.054, 0.05), (1.0, 0.042, 0.038)], "black", 0.007)
        bar(k, (x * 0.146, -0.018, 0.0), (x * 0.156, -0.018, 0.0), (0, 0, 1), [(0.0, 0.028, 0.025), (1.0, 0.024, 0.021)], "iron", 0.003)
        # the guard along the jaw
        k.loft([[(x * (a - 0.009), h - w, z), (x * (a + 0.009), h - w, z + 0.004), (x * (a + 0.009), h + w, z + 0.004), (x * (a - 0.009), h + w, z)] for a, h, z, w in ((0.094, -0.058, 0.022, 0.024), (0.084, -0.096, 0.054, 0.02), (0.054, -0.128, 0.09, 0.017), (0.0, -0.134, 0.108, 0.018))], "moss", 0.004)
    way = [(-0.142, -0.05, 0.03), (-0.112, -0.074, 0.088), (-0.062, -0.088, 0.128)]
    for a, b in zip(way, way[1:]):
        k.cyl(a, b, 0.0058, "iron", n=6)
    k.box((-0.05, -0.088, 0.131), (0.018, 0.01, 0.01), "black", 0.003, turned=(0, 20, 0))
    k.put(first, tuple(tuple(a * 1.12) for a in (up.cross(look), up, look)), tuple(at))


def stump(k, at, way, r):
    """Where something was torn off: flesh, two ends of bone, threads."""
    at, way = V(at), V(way).normalized()
    x = way.orthogonal().normalized()
    y = way.cross(x)
    ring_ = lambda i, share: x * math.cos(i) * r * share + y * math.sin(i) * r * share  # noqa: E731
    rows = []
    for d, w in ((-0.7, 0.98), (0.05, 0.94), (0.3, 0.7), (0.36, 0.3)):
        rows.append([tuple(at + ring_(i * math.tau / 10, w * (1.0 + 0.13 * (-1) ** i * (d > 0))) + way * r * (d + 0.16 * ((i * 7) % 3 - 1) * (d > 0))) for i in range(10)])
    k.loft(rows, "gut", 0.004)
    for i, long, thick in ((0.4, 1.35, 0.25), (3.2, 0.85, 0.17)):
        a = at + ring_(i, 0.24)
        k.cyl(tuple(a), tuple(a + way * r * long), r * thick, "bone5", r2=r * thick * 0.75, n=7, bevel=0.002)
        k.cyl(tuple(a + way * r * (long - 0.08)), tuple(a + way * r * (long + 0.05)), r * thick * 0.5, "gut", n=6)
    for i in range(5):
        a = at + ring_(i * 1.3 + 0.5, 0.78) + way * r * 0.1
        k.cyl(tuple(a), tuple(a + way * r * (0.5 + 0.35 * (i % 3) / 2) + ring_(i * 1.3 + 0.5, 0.25)), r * 0.15, "gut", r2=r * 0.07, n=5)


def hole(k, at, r, way, side):
    """Torn open, ribs across it."""
    at, way = V(at), V(way).normalized()
    x = V(side)
    x = (x - way * x.dot(way)).normalized()
    y = way.cross(x)
    rows = [[tuple(at + (x * math.cos(a) * 1.15 + y * math.sin(a)) * r * w * (1 + 0.16 * (-1) ** i) + way * r * d) for i, a in enumerate(math.tau * q / 12 for q in range(12))] for d, w in ((-0.5, 0.95), (0.14, 1.0), (0.24, 0.8), (0.1, 0.45))]
    k.loft(rows, "gut", 0.004)
    for i in range(3):
        q = at + way * r * 0.24 + y * (i - 1) * r * 0.5
        for s, long in ((-1, 0.78), (1, 0.62 - 0.12 * i)):
            k.cyl(tuple(q + x * s * r * 1.05 - way * r * 0.12), tuple(q + x * s * r * (1.05 - long) + way * r * 0.16), 0.0125, "bone5", r2=0.009, n=6, bevel=0.002)


def guts(k, ways, r=0.024):
    for way in ways:
        k.tube([tuple(p) for p in way], r, "gut", n=8, smooth=4)


def stained(cuts, more=()):
    """What bled is red round it."""
    for m in ("moss", "tar", "black", "chrome", "iron", "face", "white5", "brown5", "hair5", "safety5", "navy5", "slate5", "sun5", "teal5", "ivory5"):
        STAINS[m] = [(tuple(p), r * 2.6) for p, _, r in cuts] + [(tuple(p), r) for p, r in more]


def fallen(k, at, front, look=None, lost=None, awake=False, wound=None, more=()):
    """`at`: his joints, `front`: which way his chest looks, `lost`: {"L": "hand" | "fore" | "arm", "l": "foot" | "shin" | "leg", "head": True}
    (L, R his arms, l, r his legs), `wound`: (place, radius, which way), `more`: other places that are red: [place, radius]."""
    v = {n: V(p) for n, p in at.items()}
    lost = lost or {}
    spine = (v["chest"] - v["hips"]).normalized()
    front = V(front)
    front = (front - spine * front.dot(spine)).normalized()
    side = spine.cross(front)
    to = lambda x, y, z: v["hips"] + side * x + spine * (y - 0.93) + front * z  # noqa: E731
    cuts, later = [], []
    for q, x in (("L", 1), ("R", -1)):
        shoulder, elbow, hand = to(x * 0.272, 1.43, 0), v["elbow" + q], v["hand" + q]
        gone = lost.get(q)
        if gone == "arm":
            cuts.append((to(x * 0.315, 1.37, 0), side * x * 0.5 - spine, 0.075))
        else:
            later.append((upper_arm, shoulder, elbow, hand, front, gone != "fore"))
            if gone == "fore":
                cuts.append((shoulder.lerp(elbow, 0.84), elbow - shoulder, 0.062))
            else:
                back = front if abs((hand - elbow).normalized().dot(front)) < 0.85 else spine
                later.append((forearm, elbow, hand, front, x, back, 0.35, gone != "hand"))
                if gone == "hand":
                    cuts.append((elbow.lerp(hand, 0.98), hand - elbow, 0.058))
        hip, knee, foot = to(x * 0.098, 0.87, 0), v["knee" + q], v["foot" + q]
        gone = lost.get(q.lower())
        if gone == "leg":
            cuts.append((to(x * 0.09, 0.84, 0), -spine, 0.1))
            continue
        a, b = (knee - hip).normalized(), (foot - knee).normalized()
        ahead = (a - b) if (a - b).length > 0.25 else front
        later.append((thigh, hip, knee, foot, ahead, x, gone != "shin"))
        if gone == "shin":
            cuts.append((hip.lerp(knee, 0.82), knee - hip, 0.084))
            continue
        later.append((shin, knee, foot, ahead, gone != "foot"))
        if gone == "foot":
            cuts.append((knee.lerp(foot, 0.81), foot - knee, 0.066))
        else:
            later.append((boot, foot, v["toe" + q] - foot, knee - foot))
    if lost.get("head"):
        cuts.append((to(0, 1.6, 0), spine, 0.064))
    stained(cuts, [*more, *([(wound[0], wound[1] * 2.2)] if wound else [])])
    for build, *more in later:
        build(k, *more)
    first = len(k.parts)
    trunk(k, not lost.get("head"))
    k.put(first, (tuple(side), tuple(spine), tuple(front)), tuple(v["hips"] - spine * 0.93))
    if not lost.get("head"):
        head(k, v["head"], v["head"] - v["neck"], look or front, awake)
    for p, way, r in cuts:
        stump(k, p, way, r)
    if wound:
        hole(k, *wound, side)


def limb(k, what, a, b, c=None, up=(0, 1, 0)):
    """What was torn off and lies somewhere: "arm" from a (torn) to the wrist at b, "leg" to the ankle at b, its toes at c."""
    a, b = V(a), V(b)
    cut = (a.lerp(b, 0.16), a - b, 0.062 if what == "arm" else 0.076)
    stained([cut])
    if what == "arm":
        forearm(k, a, b, up, 1, up, 0.4)
    else:
        shin(k, a, b, up)
        boot(k, b, V(c) - b, a - b)
    stump(k, *cut)


def rolled(k, at, up, look):
    up = V(up).normalized()
    cut = (V(at) - up * 0.15, -up, 0.06)
    stained([cut])
    head(k, at, up, look, False)
    bar(k, V(at) - up * 0.06, V(at) - up * 0.15, look, [(0.0, 0.06, 0.064), (1.0, 0.06, 0.064)], "face", 0.004)
    stump(k, *cut)


def trooper(k):
    stained([])
    trunk(k)
    head(k)
    for x, knee, ankle, toes in ((1, (0.2, 0.475, 0.05), (0.262, 0.12, 0.0), (0.36, 0, 1)), (-1, (-0.185, 0.475, 0.015), (-0.262, 0.12, -0.07), (-0.46, 0, 1))):
        ahead = (x * 0.2, 0, 1)
        thigh(k, (x * 0.098, 0.87, 0.0), knee, ankle, ahead, x)
        shin(k, knee, ankle, ahead)
        boot(k, ankle, toes)
    for x, elbow, wrist, back, closed in ((1, (0.385, 1.165, 0.03), (0.2, 1.1, 0.27), (0.35, -0.55, 0.75), 0.75), (-1, (-0.4, 1.15, -0.06), (-0.215, 1.015, 0.165), (-0.75, 0.55, 0.35), 0.85)):
        upper_arm(k, (x * 0.272, 1.43, 0.0), elbow, wrist, (0, 0, 1))
        forearm(k, elbow, wrist, (0, 0, 1), x, back, closed)
