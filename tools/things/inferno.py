"""What stands in hell (inside Blender): the gate with the horned skull, the throne, ribs of something huge, stakes. See things.py."""
import math

import kit
from more import candle, skull
from stuff import rubble, spike


def bent(a, b, c, n=9):
    """Points on a curve from a to c that is drawn to b."""
    return [tuple((1 - t) ** 2 * p + 2 * t * (1 - t) * q + t * t * w for p, q, w in zip(a, b, c)) for t in (i / n for i in range(n + 1))]


def horn(k, a, b, c, r, mat="horn5", rings=8, n=12):
    """It tapers from a to c; `rings`: the ridges it has grown in, fewer to its tip."""
    way = bent(a, b, c, rings * 2)
    radii = [r * (1 - (i / (rings * 2)) ** 1.5) * (1.0 if i % 2 else 0.86) + r * 0.03 for i in range(len(way))]
    k.horn(way, radii, mat, n, 2)


def block(k, at, half, seed, mat="rock5"):
    """A stone that is not quite square."""
    wave = lambda q: math.sin(seed * 12.9 + q * 78.2)  # noqa: E731
    k.box(at, tuple(h * (1 + 0.05 * wave(i)) for i, h in enumerate(half)), mat, min(half) * 0.22, turned=(wave(4) * 2.0, wave(5) * 4.0, wave(6) * 2.0))


def hellgate(k):
    """A skull with horns, as large as a house, half in the rock; one goes in below its teeth. The wall is behind it at z = -0.5."""
    kit.FINE = 5.0
    skull(k, (0, 5.75, -0.95), 23.0, 0, 3000, "coal", jaw=False)
    for s in (-1, 1):
        horn(k, (s * 1.2, 7.1, -0.5), (s * 3.9, 6.9, 0.2), (s * 3.8, 9.3, 0.9), 0.52)
        horn(k, (s * 0.7, 7.75, -0.5), (s * 1.7, 8.2, 0.2), (s * 1.6, 9.2, 0.8), 0.27, rings=5)
        horn(k, (s * 1.4, 5.0, -0.2), (s * 2.9, 4.7, 0.6), (s * 2.5, 3.2, 1.1), 0.28, rings=6)
        for i, (y, h, w) in enumerate(((0.24, 0.25, 0.64), (0.86, 0.38, 0.46), (1.62, 0.39, 0.42), (2.4, 0.4, 0.45), (3.16, 0.37, 0.42), (3.8, 0.27, 0.62))):  # two pillars of rough stone
            block(k, (s * 2.15, y, -0.16), (w, h, w * 0.86), i + 7 * s)
        for i, (x, y, big, yaw) in enumerate(((-0.16, 0.92, 2.6, -12), (0.17, 1.5, 2.4, 16), (-0.14, 2.12, 2.5, 8), (0.16, 2.72, 2.4, -14), (-0.05, 3.3, 2.5, 0))):  # who tried
            skull(k, (s * 2.15 + x, y, 0.2), big, yaw, 280, jaw=i % 2 == 0)
        for y in (1.24, 2.02, 3.0):
            k.box((s * 2.15, y, -0.16), (0.485, 0.055, 0.43), "rust5", 0.014)
            for x in (-0.36, 0.36):
                k.cyl((s * 2.15 + x, y, 0.26), (s * 2.15 + x, y, 0.32), 0.045, "iron", 0.03, n=6)
        for i in range(3):
            spike(k, (s * 2.15 + (i - 1) * 0.36, 4.0, 0.1), ((i - 1) * 0.35, 1, 0.15), 0.75 if i == 1 else 0.5, 0.1, "iron", 6)
        for i in range(9):  # chains from the brow to the pillars
            t, u = i / 9, (i + 1) / 9
            at = lambda q: (s * (0.95 + 1.2 * q), 5.0 - 0.95 * q - 0.75 * math.sin(q * math.pi), 0.62 - 0.25 * q)  # noqa: E731
            k.cyl(at(t), at(u), 0.05 if i % 2 else 0.075, "iron", n=6)
    for i in range(3):
        block(k, ((i - 1) * 1.12, 3.72, -0.2), (0.58, 0.24, 0.36), i + 30)
    for i in range(10):  # teeth over whoever goes in: they are its own upper jaw
        x, long = -1.44 + i * 0.32, 0.4 + 0.3 * abs(math.sin(i * 2.1))
        horn(k, (x, 3.6, 0.0), (x * 1.02, 3.5 - long * 0.5, 0.16), (x * 0.96, 3.5 - long, 0.06), 0.15, "bone6", 2, 8)


def rib(k):
    """One rib of something that lay down here; it bends to +z. Flat as a rib is, gnawed, cracked."""
    kit.FINE = 3.0
    way = bent((0, -0.15, 0), (0, 5.6, -0.9), (0, 6.2, 2.7), 14)
    radii = [0.36, 0.3, 0.27, 0.25, 0.25, 0.26, 0.24, 0.25, 0.23, 0.22, 0.2, 0.17, 0.14, 0.09, 0.02]
    o = k.horn(way, radii, "bone6", 12, 2)
    for v in o.data.vertices:
        v.co.x *= 0.62
    for i, (a, h) in enumerate(((3, 2), (6, 3), (9, 2))):  # cracks, and what teeth have left
        for s in (-1, 1):
            k.tube([tuple(o.closest_point_on_mesh((s * 0.3, way[a + q][1], way[a + q][2] + 0.07 * (-1) ** q))[1]) for q in range(h)], 0.016, "tar", n=4, smooth=1)
    for i, (x, z, r) in enumerate(((0.32, 0.26, 0.2), (-0.34, 0.2, 0.22), (0.1, -0.36, 0.24), (-0.3, -0.24, 0.17), (0.38, -0.12, 0.16), (0.02, 0.42, 0.16))):  # the ground it has broken
        block(k, (x, r * 0.55, z), (r, r * 0.8, r * 0.85), i + 50)


def throne(k):
    """A chair for somebody three metres tall."""
    kit.FINE = 2.0
    b = k.box
    for i in range(3):
        block(k, ((i - 1) * 0.74, 0.13, 0.0), (0.4, 0.14, 0.98), i + 70)
    for i in range(2):
        block(k, ((i - 0.5) * 0.8, 0.62, 0.05), (0.42, 0.4, 0.62), i + 80)
    b((0, 1.06, 0.1), (0.74, 0.06, 0.62), "crimson", 0.04)
    for i, (y, h, w) in enumerate(((1.4, 0.42, 0.78), (2.2, 0.42, 0.72), (3.0, 0.42, 0.74), (3.62, 0.24, 0.62))):
        block(k, (0, y, -0.52), (w, h, 0.14), i + 90)
    b((0, 2.2, -0.36), (0.46, 1.05, 0.04), "crimson", 0.03)
    for i in range(3):
        for j in range(2):
            k.cyl(((j - 0.5) * 0.46, 1.55 + i * 0.62, -0.33), ((j - 0.5) * 0.46, 1.55 + i * 0.62, -0.29), 0.04, "brassy", 0.025, n=6)
    for s in (-1, 1):
        block(k, (s * 0.92, 0.95, 0.05), (0.15, 0.72, 0.62), 100 + s)
        k.horn([(s * 0.92, 1.76, -0.5), (s * 0.92, 1.8, 0.1), (s * 0.92, 1.78, 0.66)], [0.13, 0.085, 0.13], "bone6", 8)  # its arms are bones
        for x in (-0.07, 0.07):
            k.lathe((s * 0.92 + x, 1.78, 0.7), [(-0.11, 0.02), (-0.07, 0.09), (0.0, 0.115), (0.07, 0.09), (0.11, 0.02)], "bone6", n=8)
        skull(k, (s * 0.92, 2.05, 0.5), 2.2, s * 8, 460)
        for i in range(5):  # ribs round the back
            way = bent((s * 0.55, 1.45 + i * 0.5, -0.55), (s * 1.6, 1.6 + i * 0.53, -0.5), (s * 1.3, 2.05 + i * 0.57, 0.25), 6)
            k.horn(way, [0.09, 0.085, 0.08, 0.075, 0.06, 0.04, 0.008], "bone6", 8, 2)
        horn(k, (s * 0.42, 3.65, -0.5), (s * 1.8, 3.9, -0.45), (s * 1.5, 5.0, -0.05), 0.21, rings=6)
        candle(k, (s * 1.05, 0.26, 0.85), 0.05, 0.3)
        candle(k, (s * 0.9, 0.26, 0.92), 0.04, 0.2)
    skull(k, (0, 4.15, -0.45), 6.4, 0, 1300, "coal")
    for i in range(7):
        a = (i - 3) * 0.32
        skull(k, (math.sin(a) * 0.95, 0.4, 0.55 + math.cos(a) * 0.4), 1.6, math.degrees(a) + (i * 37 % 30) - 15, 260, jaw=i % 2 == 0)


def stake(k, whole):
    """A stake with three heads on it, chains round it."""
    k.horn([(0, -0.02, 0), (0.03, 0.8, 0.01), (-0.01, 1.7, -0.01), (0.02, 2.5, 0)] if whole else [(0, -0.02, 0), (0.02, 0.4, 0), (0.05, 0.86, 0)], [0.085, 0.07, 0.065, 0.045] if whole else [0.085, 0.075, 0.03], "timber", 8)
    for i, (x, z, r) in enumerate(((0.16, 0.08, 0.11), (-0.13, 0.12, 0.1), (0.0, -0.17, 0.11), (-0.17, -0.07, 0.08))):
        block(k, (x, r * 0.5, z), (r, r * 0.7, r), i + 120)
    if whole:
        spike(k, (0.02, 2.45, 0), (0, 1, 0), 0.55, 0.05, "iron", 6)
        for y, yaw, s in ((2.32, 0, 1.75), (1.92, 40, 1.6), (1.54, -35, 1.6)):
            skull(k, (math.sin(math.radians(yaw)) * 0.07, y, math.cos(math.radians(yaw)) * 0.06), s, yaw, 420, jaw=yaw != 40)
        k.horn([(-0.46, 2.16, 0), (0, 2.1, -0.03), (0.46, 2.06, 0)], [0.03, 0.042, 0.03], "timber", 8)
        for y in (0.5, 1.15, 2.1):  # rope and iron
            k.cyl((0.015, y - 0.05, 0), (0.015, y + 0.05, 0), 0.085, "rust5" if y < 2 else "brown5", n=8, bevel=0.006)
        for s in (-1, 1):
            top = 2.11 - s * 0.045
            for i in range(8):
                k.cyl((s * 0.4, top - i * 0.075, 0), (s * 0.4, top - (i + 1) * 0.075, 0), 0.011 if i % 2 else 0.018, "iron", n=6)
            skull(k, (s * 0.4, 1.41, 0.02), 1.35, s * 20, 320, jaw=s > 0)
        for i in range(5):  # what has run down
            a = i * 1.3
            k.horn([(math.cos(a) * 0.06, 1.42 - 0.05 * i, math.sin(a) * 0.06), (math.cos(a) * 0.075, 0.9, math.sin(a) * 0.075), (math.cos(a) * 0.075, 0.55 - 0.08 * i, math.sin(a) * 0.075)], [0.022, 0.014, 0.018], "gut", 8, 1)
    else:
        skull(k, (0.35, 0.12, 0.2), 1.6, 60, 420, jaw=False)
        skull(k, (-0.3, 0.14, 0.32), 1.5, -30, 420)
        k.horn([(-0.6, 0.05, -0.2), (0.1, 0.08, -0.25), (0.7, 0.07, -0.34)], [0.055, 0.06, 0.02], "timber", 8)


PLACES = {"hellgate": [(hellgate,)], "rib": [(rib,)], "throne": [(throne,)], "stake": [(stake, True), (stake, False)]}
