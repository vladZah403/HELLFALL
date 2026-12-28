"""What the soldiers of the plateau dug in with (inside Blender): the gate, the tower, the tents, the guns. See things.py. The face looks to +z."""
import math

from mathutils import Vector as V

import kit
from stuff import rubble, turned

TAU = math.tau
SACKS = ("web", "ore", "drab")


def sack(k, at, way, long=0.21, seed=0, fat=0.088):
    """One bag of sand, `way`: where its length goes."""
    p, d = V(at), V(way).normalized() * long * 0.5
    k.grown([(p - d, p + d, fat, fat), (p - d * 0.9 - V((0, 0.012, 0)), p + d * 0.9 - V((0, 0.012, 0)), fat * 1.08, fat * 1.05)], SACKS[seed % 5 % 3], voxel=0.03, faces=70, soft=2, ripple=0.004)


def girder(k, a, b, w, mat="rust"):
    """An iron profile: a web between two flanges."""
    a, b = V(a), V(b)
    way = (b - a).normalized()
    side = way.cross(V((0, 1, 0)) if abs(way.y) < 0.9 else V((1, 0, 0))).normalized()
    out = way.cross(side)
    for q, (u, v) in ((0.0, (w * 0.28, w)), (w, (w, w * 0.22)), (-w, (w, w * 0.22))):
        ring = lambda m: [tuple(m + out * q + side * s * u + out * t * v) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))]  # noqa: E731,B023
        k.loft([ring(a), ring(b)], mat, w * 0.08)


def barrier(k):
    """The boom of the gate stands open, its end is bitten off."""
    kit.FINE = 2.0
    b = k.box
    b((0, 0.1, 0), (0.36, 0.1, 0.3), "stone", 0.02)
    b((0, 0.62, 0), (0.17, 0.44, 0.15), "white", 0.014)
    b((0, 0.62, 0.154), (0.12, 0.3, 0.006), "red", 0.004)
    k.words("STOP", (0, 0.7, 0.162), 0.09, "white")
    k.cyl((-0.02, 1.12, -0.2), (-0.02, 1.12, 0.24), 0.05, "gun", n=12)
    first = len(k.parts)
    for i in range(9):  # red and white, towards the end bent
        b((0.2 + i * 0.36, 0.0 + 0.004 * i * i, 0.2), (0.182, 0.055, 0.032), "red" if i % 2 else "white", 0.008, turned=(0, 0, 0.45 * i))
    for i in range(4):
        k.cyl((3.24, 0.28 + 0.03 * (i - 1.5), 0.2), (3.36 + 0.05 * (i % 3), 0.31 + 0.05 * (i - 1.5), 0.2 + 0.02 * (i % 2)), 0.016, "steel", 0.002, n=5)
    b((-0.4, 0.0, 0.2), (0.24, 0.05, 0.03), "gun", 0.008)
    b((-0.62, -0.06, 0.2), (0.13, 0.19, 0.09), "gun", 0.014)
    k.put(first, turned("z", 52), (0, 1.12, 0))
    k.cyl((0.1, 1.06, -0.05), (0.1, 1.2, -0.05), 0.06, "ruby", n=10)


def wire(k):
    """A coil of barbed wire between two stakes; something ran into it."""
    kit.FINE = 2.0
    for x in (-0.95, 0.95):
        k.cyl((x, 0, 0), (x + 0.03, 1.0, 0.02), 0.028, "rust", n=7)
        k.cyl((x, 0.0, 0.4), (x, 0.66, 0.04), 0.018, "rust", n=6)
    turns, n = 9, 16
    way = [(-1.0 + 2.0 * i / (turns * n), 0.44 + 0.42 * math.sin(i * TAU / n) * (1 - 0.12 * math.sin(i * 0.05)), 0.42 * math.cos(i * TAU / n)) for i in range(turns * n + 1)]
    k.tube(way, 0.009, "steel", n=4, smooth=1)
    for i in range(0, turns * n, 4):  # barbs
        p = V(way[i])
        d = V((0.5 * math.sin(i), math.cos(i * 1.7), math.sin(i * 0.9))).normalized() * 0.05
        k.cyl(p - d, p + d, 0.006, "steel", 0.006, n=4)
    for y in (0.3, 0.72):
        k.tube([(-0.95, y, 0), (-0.3, y - 0.04, 0.05), (0.4, y - 0.05, -0.02), (0.96, y, 0)], 0.007, "steel", n=4)
    k.loft([[(-0.1 + 0.05 * i + 0.02 * math.sin(i * 2), 0.72 - 0.05 * abs(math.sin(i * 1.3)) - d, 0.36 + 0.03 * math.sin(i * 1.9)) for i in range(7)] for d in (0.0, 0.16, 0.34)], "drab", 0.0)
    k.tube([(0.3, 0.8, 0.2), (0.34, 0.6, 0.34), (0.32, 0.34, 0.42), (0.36, 0.2, 0.4)], 0.02, "meat", n=6)


def hedgehog(k):
    """Three beams welded crosswise: no engine passes."""
    kit.FINE = 2.0
    c = V((0, 0.56, 0))
    for d in ((1, 0.72, 0.25), (-0.72, 0.72, 0.72), (-0.2, 0.72, -1)):
        d = V(d).normalized() * 0.86
        girder(k, c - d, c + d, 0.075)
    for s in (-1, 1):
        k.box((0.0, 0.56 + s * 0.05, 0.06), (0.12, 0.014, 0.12), "gun", 0.004, turned=(18 * s, 30, 0))


def bagwall(k):
    """Two metres of wall, breast-high, a gap to shoot through."""
    kit.FINE = 2.0
    for row in range(7):
        n = 7
        for i in range(n):
            x = -0.86 + i * 0.285 + 0.14 * (row % 2) - 0.07
            if row > 4 and i in (3, 4) or row == 6 and i in (0, 6):
                continue
            for z in ((-0.13, 0.13) if row < 5 else (0.0,)):
                sack(k, (x, 0.085 + row * 0.148, z + 0.02 * math.sin(i * 2.1 + row)), (1, 0.03 * math.sin(i + row), 0.12 * math.sin(i * 1.7 + row)), 0.2, i * 2 + row + (z > 0))
    k.box((-0.55, 0.09, 0.42), (0.2, 0.09, 0.11), "olive", 0.01, turned=(0, 14, 0))
    for i in range(16):  # spent cases
        a = i * 2.4
        p = V((0.3 + math.cos(a) * 0.05 * math.sqrt(i) * 1.6, 0.012, 0.42 + math.sin(a) * 0.03 * math.sqrt(i) * 1.6))
        k.cyl(p, p + V((math.cos(a * 3) * 0.045, 0, math.sin(a * 3) * 0.045)), 0.009, "brass", n=7)


def bagpost(k):
    """A pole of the great tent, sand round its foot."""
    kit.FINE = 2.0
    k.cyl((0, 0, 0), (0, 2.5, 0), 0.035, "steel", n=10)
    k.cyl((0, 2.42, 0), (0, 2.5, 0), 0.06, "gun", n=10)
    for row in range(3):
        for i in range(5 - row):
            a = i * TAU / (5 - row) + row * 0.6
            r = 0.23 - 0.045 * row
            sack(k, (math.cos(a) * r, 0.085 + row * 0.14, math.sin(a) * r), (-math.sin(a), 0, math.cos(a)), 0.17, i + row * 2, 0.08)


def roof(k):
    """The canvas of the great tent, five metres by four: back and one side hang down, the front is open."""
    kit.FINE = 3.0
    sag = lambda x, z: 2.96 - 0.44 * abs(z) / 2.0 - 0.1 * math.sin((x + 2.5) / 5.0 * TAU) ** 2 * (1 - abs(z) / 2.6) + 0.02 * math.sin(x * 5 + z * 3)  # noqa: E731
    rows = []
    for i in range(13):
        x = -2.55 + i * 5.1 / 12
        top = [(x, sag(x, z), z) for z in (-2.1, -1.6, -1.0, -0.5, 0.0, 0.5, 1.0, 1.6, 2.1)]
        rows.append(top + [(x, y - 0.03, z) for x, y, z in reversed(top)])
    k.loft(rows, "olive", 0.0)
    for z in (-2.1, 2.1):  # its hem, cut into tongues
        for i in range(17):
            x = -2.4 + i * 0.3
            k.box((x, sag(x, z) - 0.1, z), (0.135, 0.11 + 0.02 * (i % 3), 0.008), "olive" if i % 2 else "drab", 0.003)
    fold = lambda y, dz: [(-2.5 + 5.0 * i / 30, y, -2.06 + 0.05 * math.sin(i * 1.9) * (1.3 - y * 0.35) + dz) for i in range(31)]  # noqa: E731
    k.loft([fold(y, 0) + [tuple(q) for q in reversed(fold(y, 0.02))] for y in (0.03, 0.9, 1.8, 2.5)], "drab", 0.0)
    side = lambda y, dx: [(-2.5 + 0.05 * math.sin(i * 1.9) * (1.3 - y * 0.35) + dx, y, -2.0 + 2.9 * i / 18) for i in range(19)]  # noqa: E731
    k.loft([side(y, 0) + [tuple(q) for q in reversed(side(y, 0.02))] for y in (0.03, 0.9, 1.8, 2.5)], "drab", 0.0)
    k.cyl((-2.6, 2.93, 0), (2.6, 2.93, 0), 0.035, "steel", n=8)
    for x in (-2.5, 2.5):
        for z in (-2.1, 2.1):
            k.cyl((x, 2.5, z), (x * 1.3, 0.02, z * 1.36), 0.007, "bone", n=4)
            k.cyl((x * 1.3, 0.0, z * 1.36), (x * 1.32, 0.13, z * 1.38), 0.016, "steel", n=6)
    k.cyl((0.0, 2.88, 0), (0.0, 2.36, 0), 0.008, "rubber", n=5)
    k.lathe((0, 2.2, 0), [(0, 0.001), (0, 0.2), (0.03, 0.2), (0.15, 0.06), (0.17, 0.001)], "gun", n=18)
    k.cyl((0, 2.17, 0), (0, 2.2, 0), 0.1, "lit", n=14)


def armytent(k):
    """A tent for six, laced shut; a hand came out under it."""
    kit.FINE = 2.4
    arch_ = lambda z, s=1.0: [(math.cos(a) * 1.22 * s * (1 + 0.02 * math.sin(a * 9 + z * 3)), max(0.0, math.sin(a) ** 0.72 * (1.98 - 0.05 * math.cos(z * 4)) * s), z) for a in (math.pi * i / 18 for i in range(19))]  # noqa: E731
    k.loft([arch_(z, s) for z, s in ((-1.62, 0.96), (-1.6, 1.0), (-0.8, 0.985), (0.0, 1.0), (0.8, 0.985), (1.6, 1.0), (1.62, 0.96))], "olive", 0.0)
    for z in (-1.5, -0.5, 0.5, 1.5):  # its hoops
        k.tube([(x * 1.012, y * 1.012, z) for x, y, _ in arch_(z)][::2], 0.022, "drab", n=5, smooth=2)
    for s in (-1, 1):  # the flaps
        k.loft([[(s * 0.02, 0.03, z), (s * 0.02, 1.62, z), (s * 0.3, 1.5, z), (s * 0.5, 0.03, z)] for z in (1.63, 1.66)], "drab", 0.0)
        for i, z in enumerate((-1.5, -0.5, 0.5, 1.5)):
            k.cyl((s * 1.1, 0.9, z), (s * 1.62, 0.02, z), 0.007, "bone", n=4)
            k.cyl((s * 1.6, 0.0, z), (s * 1.66, 0.12, z), 0.015, "steel", n=6)
    for i in range(7):
        k.tube([(-0.07, 0.24 + i * 0.2, 1.68), (0.0, 0.3 + i * 0.2, 1.7), (0.07, 0.26 + i * 0.2, 1.68)], 0.008, "bone", n=4)
    k.words("4", (-0.78, 0.86, 1.66), 0.3, "stencil")
    k.grown([((0.24, 0.05, 1.6), (0.3, 0.05, 1.84), 0.042, 0.036)] + [((0.3, 0.05, 1.84), (0.26 + 0.035 * j, 0.03, 1.97 - 0.012 * abs(j - 1)), 0.014, 0.01) for j in range(4)], "face", voxel=0.009, faces=350, soft=2)
    k.lathe((0.3, 0.004, 1.86), [(0, 0.001), (0.004, 0.2), (0.0, 0.26)], "meat", n=12)


def maptable(k, whole):
    """The map of the plateau, pins in it, one line of retreat; a lamp, a mug, dice."""
    kit.FINE = 2.0
    b = k.box
    if not whole:
        b((0.1, 0.3, 0.0), (0.8, 0.02, 0.46), "wood", 0.008, turned=(0, 8, 24))
        for x, z, t in ((-0.6, 0.3, 30), (0.4, -0.4, -50)):
            b((x, 0.03, z), (0.4, 0.025, 0.025), "wood", 0.006, turned=(0, t, 0))
        return
    for s in (-1, 1):  # trestles
        for q in (-1, 1):
            k.cyl((s * 0.62, 0.0, q * 0.36), (s * 0.62, 0.84, -q * 0.1), 0.024, "wood", n=7)
        b((s * 0.62, 0.36, 0), (0.02, 0.02, 0.24), "wood", 0.005)
    b((0, 0.86, 0), (0.86, 0.02, 0.5), "wood", 0.008)
    b((0.0, 0.884, 0.0), (0.74, 0.003, 0.42), "bone6", 0.001, turned=(0, 3, 0))
    for i, (x, z, r) in enumerate(((-0.4, -0.12, 0.2), (0.12, 0.1, 0.26), (0.46, -0.16, 0.14))):  # contour lines
        for j in range(3):
            q = r * (1 - 0.27 * j)
            k.tube([(x + math.cos(a) * q * (1 + 0.14 * math.sin(3 * a + i)), 0.889, z + math.sin(a) * q * 0.7 * (1 + 0.14 * math.cos(2 * a))) for a in (t * TAU / 14 for t in range(15))], 0.003, "rust", n=3, smooth=1)
    k.tube([(-0.62, 0.892, 0.2), (-0.3, 0.892, 0.14), (0.0, 0.892, -0.14), (0.3, 0.892, -0.02), (0.64, 0.892, 0.26)], 0.006, "crimson", n=4)
    for i in range(9):
        x, z = -0.56 + (i * 0.37) % 1.12, -0.3 + (i * 0.23) % 0.58
        k.cyl((x, 0.888, z), (x + 0.006, 0.945, z), 0.003, "steel", n=4)
        k.lathe((x + 0.006, 0.95, z), [(-0.012, 0.001), (0, 0.013), (0.012, 0.001)], "ruby" if i % 3 else "sapphire", n=8)
    k.lathe((0.68, 0.88, -0.34), [(0, 0.001), (0, 0.07), (0.02, 0.07), (0.03, 0.02), (0.16, 0.02), (0.16, 0.05), (0.27, 0.045), (0.29, 0.02), (0.3, 0.001)], "olive", n=14)
    k.cyl((0.68, 1.05, -0.34), (0.68, 1.13, -0.34), 0.05, "lit", n=12)
    k.lathe((-0.7, 0.88, -0.32), [(0, 0.001), (0, 0.045), (0.09, 0.048), (0.09, 0.04), (0.02, 0.001)], "white", n=12)
    k.box((-0.5, 0.9, 0.36), (0.14, 0.008, 0.012), "gun", 0.002, turned=(0, 24, 0))


def stretcher(k):
    """A stretcher on trestles; the drip still runs, the blanket is flat."""
    kit.FINE = 2.0
    b = k.box
    for x in (-0.62, 0.62):
        for s in (-1, 1):
            k.cyl((x + 0.12 * s, 0.0, -0.28), (x - 0.12 * s, 0.6, -0.28), 0.016, "steel", n=6)
            k.cyl((x + 0.12 * s, 0.0, 0.28), (x - 0.12 * s, 0.6, 0.28), 0.016, "steel", n=6)
    for s in (-1, 1):
        k.cyl((-1.05, 0.62, s * 0.28), (1.05, 0.62, s * 0.28), 0.024, "wood", n=8)
    k.loft([[(x, 0.62 - 0.05 * math.sin((z + 0.28) / 0.56 * math.pi), z) for z in (-0.28, -0.14, 0, 0.14, 0.28)] + [(x, 0.6 - 0.05 * math.sin((z + 0.28) / 0.56 * math.pi), z) for z in (0.28, 0.14, 0, -0.14, -0.28)] for x in (-0.88, 0, 0.88)], "drab", 0.0)
    k.loft([[(x, 0.63 + 0.05 * math.sin(i * 1.1 + x * 5) * (abs(i - 4) < 4) + (0.03 if abs(i - 4) < 4 else -0.22), -0.31 + i * 0.0775) for i in range(9)] for x in (-0.44, -0.2, 0.1, 0.4, 0.8)], "sheet", 0.0)
    b((-0.7, 0.65, 0), (0.15, 0.045, 0.2), "white", 0.03)
    k.lathe((0.06, 0.7, 0.03), [(-0.02, 0.001), (0.0, 0.17), (-0.03, 0.22)], "meat", n=12)
    k.cyl((-0.92, 0, -0.36), (-0.92, 1.62, -0.36), 0.014, "steel", n=7)
    b((-0.92, 0.02, -0.36), (0.16, 0.02, 0.16), "gun", 0.006)
    k.tube([(-0.92, 1.62, -0.36), (-0.86, 1.68, -0.34), (-0.8, 1.6, -0.32)], 0.01, "steel", n=5)
    b((-0.8, 1.44, -0.32), (0.055, 0.12, 0.022), "ruby", 0.02)
    k.tube([(-0.8, 1.32, -0.32), (-0.78, 1.0, -0.36), (-0.6, 0.76, -0.24), (-0.4, 0.72, -0.1)], 0.007, "meat", n=5)


def mgun(k):
    """A heavy machine gun on three legs, its belt half shot away."""
    kit.FINE = 1.6
    b = k.box
    top = V((0, 0.82, 0))
    for a in (0.0, 2.3, -2.3):
        foot = V((math.sin(a + math.pi) * 0.56, 0.02, math.cos(a + math.pi) * 0.56))
        k.cyl(top, foot, 0.026, "drab", n=8)
        b(tuple(foot), (0.06, 0.02, 0.06), "gun", 0.006)
    k.cyl((0, 0.74, 0), (0, 0.92, 0), 0.05, "gun", n=12)
    b((0, 1.0, -0.12), (0.065, 0.085, 0.3), "gun", 0.012)
    b((0, 1.095, -0.1), (0.055, 0.018, 0.2), "steel", 0.006)
    k.cyl((0, 1.01, 0.18), (0, 1.01, 0.72), 0.046, "gun", n=14)
    for i in range(6):
        for j in range(6):
            a = j * TAU / 6 + i * 0.5
            k.cyl((math.cos(a) * 0.043, 1.01 + math.sin(a) * 0.043, 0.24 + i * 0.08), (math.cos(a) * 0.049, 1.01 + math.sin(a) * 0.049, 0.24 + i * 0.08), 0.012, "dark", n=6)
    k.cyl((0, 1.01, 0.72), (0, 1.01, 0.98), 0.021, "steel", n=10)
    k.lathe((0, 1.01, 0.98), [(0, 0.021), (0.02, 0.034), (0.09, 0.03), (0.09, 0.012), (0.03, 0.001)], "gun", axis="z", n=12)
    for s in (-1, 1):
        k.tube([(s * 0.05, 1.03, -0.42), (s * 0.1, 1.02, -0.5), (s * 0.1, 0.9, -0.52)], 0.017, "wood", n=7)
    b((0.0, 1.17, -0.02), (0.006, 0.05, 0.006), "steel", 0.0)
    b((0.24, 0.84, -0.06), (0.1, 0.11, 0.16), "olive", 0.01)  # the box, the belt
    for i in range(11):
        t = i / 10
        x, y = 0.24 - 0.17 * t, 0.96 + 0.09 * math.sin(t * math.pi * 0.9)
        k.cyl((x, y, -0.13), (x, y, 0.0), 0.009, "brass", n=6)
        k.cyl((x, y, 0.0), (x, y, 0.035), 0.007, "copper", 0.001, n=6)
    for i in range(22):
        a = i * 2.4
        p = V((-0.36 + math.cos(a) * 0.055 * math.sqrt(i), 0.012, -0.1 + math.sin(a) * 0.05 * math.sqrt(i)))
        k.cyl(p, p + V((math.cos(a * 3) * 0.06, 0, math.sin(a * 3) * 0.06)), 0.01, "brass", n=6)


def mortar(k):
    """The tube still points at the sky; bombs in their box."""
    kit.FINE = 1.8
    k.lathe((0, 0.0, -0.3), [(0, 0.001), (0, 0.28), (0.03, 0.28), (0.05, 0.1), (0.09, 0.001)], "gun", n=16)
    k.cyl((0, 0.08, -0.3), (0, 1.12, 0.22), 0.062, "olive", n=16)
    k.cyl((0, 1.08, 0.2), (0, 1.14, 0.23), 0.072, "gun", n=16)
    k.cyl((0, 1.135, 0.228), (0, 1.145, 0.233), 0.05, "dark", n=12)
    k.box((0, 0.74, 0.05), (0.1, 0.03, 0.05), "gun", 0.008, turned=(26, 0, 0))
    for s in (-1, 1):
        k.cyl((s * 0.05, 0.74, 0.08), (s * 0.34, 0.02, 0.46), 0.018, "steel", n=7)
        k.cyl((s * 0.34, 0.0, 0.46), (s * 0.34, 0.03, 0.46), 0.05, "gun", n=8)
    k.box((0.5, 0.11, -0.14), (0.19, 0.11, 0.3), "wood", 0.01, turned=(0, 8, 0))
    for i in range(4):
        x, z = 0.4 + 0.12 * (i % 2) + 0.03, -0.32 + 0.2 * (i // 2)
        k.lathe((x, 0.2, z), [(0, 0.001), (0.0, 0.03), (0.04, 0.048), (0.12, 0.05), (0.2, 0.03), (0.23, 0.012), (0.24, 0.001)], "yellow" if i == 2 else "olive", n=12)
    k.lathe((-0.42, 0.05, 0.1), [(-0.14, 0.016), (-0.06, 0.03), (0.02, 0.05), (0.1, 0.03), (0.14, 0.001)], "olive", axis="x", n=12)


def ammostack(k):
    """Boxes of rounds under a net, shells for the gun beside them."""
    kit.FINE = 2.0
    b = k.box
    for i, (x, y, z, t) in enumerate(((-0.42, 0.16, 0.0, 2), (0.3, 0.16, -0.02, -3), (-0.4, 0.49, 0.0, -2), (0.32, 0.49, 0.02, 4), (-0.06, 0.82, 0.0, 9))):
        first = len(k.parts)
        b((0, 0, 0), (0.33, 0.145, 0.26), "olive", 0.01)
        for s in (-1, 1):
            b((s * 0.24, 0, 0), (0.024, 0.155, 0.27), "wood", 0.006)
            k.tube([(s * 0.335, 0.03, -0.08), (s * 0.375, 0.0, 0.0), (s * 0.335, 0.03, 0.08)], 0.012, "drab", n=5)
        k.words(("7.62", "HE", "7.62", "5.56", "12.7")[i], (0, 0.0, 0.264), 0.12, "stencil")
        k.put(first, turned("y", t), (x, y, z))
    for i in range(4):  # large shells, one lies
        first = len(k.parts)
        k.lathe((0, 0, 0), [(0, 0.001), (0, 0.075), (0.03, 0.068), (0.42, 0.066), (0.44, 0.058)], "brass", n=14)
        k.lathe((0, 0.44, 0), [(0, 0.058), (0.12, 0.056), (0.24, 0.03), (0.3, 0.001)], "olive" if i % 2 else "yellow", n=14)
        k.put(first, turned("z", 90) if i == 3 else turned("z", 0), (0.86, 0.076, 0.36) if i == 3 else (0.78 + 0.17 * (i % 2), 0.0, -0.16 + 0.17 * i))


def flagpole(k):
    """Their flag, shot through; nobody took it down."""
    kit.FINE = 2.4
    k.box((0, 0.12, 0), (0.24, 0.12, 0.24), "stone", 0.02)
    k.cyl((0, 0.2, 0), (0.06, 5.4, 0.0), 0.045, "steel", 0.028, n=10)
    k.lathe((0.06, 5.4, 0), [(0, 0.03), (0.04, 0.055), (0.09, 0.04), (0.11, 0.001)], "gold", n=12)
    k.tube([(0.07, 5.3, 0.05), (0.1, 3.0, 0.1), (0.05, 1.0, 0.06)], 0.006, "bone", n=4)
    b_ = lambda x, y: (x, y, 0.16 * math.sin(x * 3.1 + y) * min(1.0, x) + 0.02)  # noqa: E731
    torn = lambda j: (1.75, 1.5, 1.82, 1.2, 1.62, 1.35, 1.0)[j]  # noqa: E731
    k.loft([[b_(0.07 + (torn(j) - 0.07) * i / 12, 5.25 - j * 0.17 - 0.05 * math.sin(i * 0.5) - 0.16 * i / 12) for i in range(13)] for j in range(7)], "navy5", 0.0)
    k.loft([[tuple(V(b_(0.07 + (torn(j) - 0.07) * i / 12, 5.25 - j * 0.17 - 0.05 * math.sin(i * 0.5) - 0.16 * i / 12)) + V((0, 0, 0.012))) for i in range(13)] for j in (2, 3, 4)], "yellow", 0.0)


def towertop(k):
    """What stands on the block of the watch: planks, a rail with sandbags, a roof of tin, a ladder down."""
    kit.FINE = 2.6
    b = k.box
    for i in range(8):
        b((-1.14 + i * 0.326, 0.03, 0), (0.15, 0.03, 1.32), "wood", 0.01)
    for x in (-1.2, 1.2):
        for z in (-1.2, 1.2):
            b((x, 1.25, z), (0.055, 1.25, 0.055), "wood", 0.01)
    for y in (0.62, 1.02):
        for s in (-1, 1):
            b((0, y, s * 1.2), (1.2, 0.045, 0.02), "wood", 0.008)
            if s < 0:
                b((s * 1.2, y, 0), (0.02, 0.045, 1.2), "wood", 0.008)
    for i in range(8):  # bags along two rails
        for row in range(3):
            if (i + row) % 7 != 5:
                sack(k, (-1.02 + i * 0.285 + 0.1 * (row % 2), 0.15 + row * 0.15, 1.06), (1, 0, 0.1 * math.sin(i)), 0.2, i * 2 + row)
                sack(k, (-1.06, 0.15 + row * 0.15, -1.0 + i * 0.285 + 0.1 * (row % 2)), (0.1 * math.sin(i), 0, 1), 0.2, i + row * 2)
    wave = [(-1.5 + i * 0.1, 0.03 * (i % 2)) for i in range(31)]
    k.loft([[(x, 2.5 + q + 0.26 * (z + 1.5) / 3.0, z) for x, q in wave] + [(x, 2.48 + q + 0.26 * (z + 1.5) / 3.0, z) for x, q in reversed(wave)] for z in (-1.5, 1.5)], "rust", 0.0)
    for s in (-1, 1):
        b((s * 1.2, 2.56, 0), (0.04, 0.05, 1.45), "wood", 0.008, turned=(-5, 0, 0))
    first = len(k.parts)  # a lamp on the rail
    k.lathe((0, 0, 0), [(-0.24, 0), (-0.22, 0.12), (-0.12, 0.2), (0.16, 0.24), (0.2, 0.25), (0.2, 0.22)], "yellow", axis="z", n=22)
    k.cyl((0, 0, 0.13), (0, 0, 0.16), 0.215, "lit", n=22)
    k.put(first, [[c for c in r] for r in turned("y", -58)], (-0.98, 1.42, 0.9))
    k.cyl((-0.98, 1.05, 0.9), (-0.98, 1.22, 0.9), 0.03, "gun", n=8)
    for z in (-0.28, 0.28):
        k.cyl((1.34, -3.4, z), (1.3, 1.0, z), 0.026, "steel", n=7)
    for i in range(12):
        k.cyl((1.335, -3.2 + i * 0.33, -0.28), (1.335, -3.2 + i * 0.33, 0.28), 0.016, "steel", n=6)


PLACES = {n: [(f,)] for n, f in (("barrier", barrier), ("wire", wire), ("hedgehog", hedgehog), ("bagwall", bagwall), ("bagpost", bagpost), ("roof", roof), ("armytent", armytent), ("stretcher", stretcher),
                                 ("mgun", mgun), ("mortar", mortar), ("ammostack", ammostack), ("flagpole", flagpole), ("towertop", towertop))}
PLACES["maptable"] = [(maptable, True), (maptable, False)]
