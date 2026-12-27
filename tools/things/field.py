"""What lies about on the plateau (inside Blender): rocks, the ship that came down, what the shift carried and dropped on its way.
See things.py. The face looks to +z."""
import math

import kit
from stuff import turned

TAU = math.tau


def stone(k, at, wide, tall, seed, n=11, mat="sand5", lean=0.0):
    """A rock worn by sand and wind: narrow at the foot, a few hard layers of uneven height, split from top to bottom."""
    wave = lambda q: math.sin(seed * 7.7 + q * 91.3)  # noqa: E731
    layers = max(2, round(tall / 0.62))
    cuts = [0.0]
    for i in range(layers):
        cuts.append(cuts[-1] + 1.0 + 0.6 * wave(i + 11))
    cuts = [c / cuts[-1] for c in cuts]
    rings = []

    def ring(t, out, i):
        belly = 0.84 + 0.3 * math.sin(math.pi * min(1.0, t * 1.15) ** 0.8) - 0.34 * t ** 3
        dx, dz = 0.1 * wave(i + 60) * wide[0] * t, 0.1 * wave(i + 70) * wide[1] * t
        points = []
        for j in range(n):
            r = belly * out * (1 + 0.2 * wave(j) + 0.09 * wave(j + i * 3) - (0.2 if j in (2, n // 2 + 2) else 0))
            y = tall * t * (1 + 0.07 * wave(j + 30) * (1 if t > 0.2 else 0)) - (0.045 * tall * abs(wave(j + 5)) if t == 1.0 else 0)
            points.append((at[0] + wide[0] * r * math.cos(j * TAU / n) + lean * t * tall + dx, at[1] + y, at[2] + wide[1] * r * math.sin(j * TAU / n) + dz))
        rings.append(points)
    for i in range(layers):
        lo, hi = cuts[i], cuts[i + 1]
        ring(lo + (hi - lo) * 0.08, 0.95, i * 2)
        ring(lo + (hi - lo) * 0.42, 1.03 + 0.05 * wave(i), i * 2 + 1)
        ring(hi, 0.98 if i < layers - 1 else 0.72, i * 2 + 1)
    k.loft(rings, mat, 0.045)


def drift(k, at, wide, tall, seed=0.0, n=20):
    """Sand that the wind laid down."""
    rings = []
    for t, y in ((1.0, 0.0), (0.86, 0.28), (0.62, 0.62), (0.34, 0.88), (0.08, 1.0)):
        rings.append([(at[0] + wide[0] * t * (1 + 0.09 * math.sin(j * 1.9 + seed)) * math.cos(j * TAU / n) + (1 - t) * wide[0] * 0.14, at[1] + tall * y, at[2] + wide[1] * t * math.sin(j * TAU / n)) for j in range(n)])
    k.loft(rings, "dune5", 0.0)


def boulder(k):
    """As high as two men, a smaller one leans on it."""
    kit.FINE = 3.0
    stone(k, (-0.15, -0.1, -0.1), (1.15, 0.95), 2.9, 1, 13, lean=0.05)
    stone(k, (0.85, -0.05, 0.45), (0.55, 0.5), 1.35, 4, 10, lean=-0.1)
    stone(k, (-0.95, -0.05, 0.6), (0.38, 0.32), 0.55, 6, 9)
    drift(k, (0, 0, 0.35), (1.7, 1.15), 0.2, 1.0)


def stones(k):
    """Three low ones with sand between them."""
    kit.FINE = 2.0
    stone(k, (-0.3, -0.05, -0.05), (0.55, 0.45), 0.9, 2, 10)
    stone(k, (0.38, -0.05, 0.12), (0.36, 0.33), 0.55, 5, 9)
    stone(k, (0.0, -0.03, 0.48), (0.2, 0.18), 0.25, 9, 8)
    drift(k, (0, 0, 0.1), (0.95, 0.7), 0.12, 2.0)


def wing(k):
    """The torn end of a wing stands in the sand: ribs, a red stripe, its number."""
    kit.FINE = 3.0
    first = len(k.parts)
    skin = lambda y, a, b, d: [(a, y, -d), (a + 0.12, y, -d * 1.6), (b - 0.12, y, -d * 1.2), (b, y, 0), (b - 0.12, y, d * 1.2), (a + 0.12, y, d * 1.6), (a, y, d)]  # noqa: E731
    k.loft([skin(0, -1.0, 1.0, 0.1), skin(1.0, -0.88, 0.98, 0.09), skin(2.0, -0.72, 0.94, 0.075)], "white", 0.012)
    k.loft([skin(2.02, -0.71, 0.94, 0.076), skin(2.34, -0.65, 0.92, 0.07)], "red", 0.01)
    k.loft([skin(2.36, -0.64, 0.92, 0.07), skin(2.9, -0.5, 0.86, 0.05)], "white", 0.01)
    k.box((0.05, 0.55, 0.15), (0.75, 0.012, 0.008), "dark", 0.0)
    k.box((0.1, 1.4, 0.135), (0.68, 0.012, 0.008), "dark", 0.0)
    for x in (-0.45, 0.1, 0.6):
        k.box((x, 1.0, 0.142), (0.008, 0.95, 0.006), "dark", 0.0)
    k.words("SZ-13", (0.18, 1.72, 0.137), 0.34, "red")
    for i, x in enumerate((-0.6, -0.25, 0.12, 0.45, 0.75)):  # torn off here
        k.box((x, 3.0 + 0.1 * math.sin(i * 2.4), 0), (0.02, 0.22, 0.04), "steel", 0.004, turned=(0, 0, 14 * math.sin(i * 3.1)))
    for i, x in enumerate((-0.4, 0.3)):
        k.tube([(x, 2.85, 0.02), (x + 0.06, 3.15, 0.08), (x + 0.22, 3.0, 0.2), (x + 0.26, 2.7, 0.22)], 0.018, ("rubber", "copper")[i], n=6)
    k.box((-0.3, 0.75, 0.155), (0.24, 0.16, 0.004), "gun", 0.003)
    k.put(first, turned("z", 11), (0.15, -0.15, 0))
    drift(k, (0.1, 0, 0.15), (1.5, 0.85), 0.38, 0.6)


def engine(k):
    """A burnt engine of the ship lies in its furrow: the ring of blades in front, the bell behind."""
    kit.FINE = 3.0
    first = len(k.parts)
    k.lathe((0, 0, 0), [(-1.25, 0.5), (-1.05, 0.62), (-0.2, 0.66), (0.55, 0.6), (0.95, 0.68), (1.05, 0.7), (1.05, 0.6), (0.7, 0.55), (0.7, 0)], "white", axis="z", n=26)
    k.lathe((0, 0, 0), [(0.3, 0.655), (0.3, 0.672), (0.44, 0.668), (0.44, 0.63)], "red", axis="z", n=26)
    k.lathe((0, 0, 0), [(0.7, 0), (0.98, 0.0), (0.96, 0.08), (0.8, 0.17), (0.7, 0.18)], "gun", axis="z", n=16)
    for i in range(14):
        a = i * TAU / 14
        k.box((0.37 * math.cos(a), 0.37 * math.sin(a), 0.8), (0.19, 0.045, 0.01), "steel" if i not in (3, 4) else "rust", 0.003, turned=(24, 0, math.degrees(a)))
    k.lathe((0, 0, 0), [(-1.2, 0.48), (-1.5, 0.36), (-1.95, 0.52), (-1.93, 0.47), (-1.5, 0.3), (-1.2, 0.3)], "rust", axis="z", n=22)
    for a in (40, 100, 150):
        k.tube([(0.66 * math.cos(math.radians(a)), 0.66 * math.sin(math.radians(a)), z) for z in (-0.95, -0.4, 0.15)], 0.03, "copper", n=8)
    k.box((0.2, 0.66, -0.35), (0.2, 0.05, 0.28), "gun", 0.01, turned=(0, 0, -17))
    k.box((0, 0.88, -0.1), (0.07, 0.28, 0.4), "gun", 0.01, turned=(8, 0, 12))
    k.put(first, turned("x", -9), (0, 0.5, 0.25))
    drift(k, (0, 0, 0.1), (1.25, 1.75), 0.34, 0.3)


def rover(k):
    """A car with six wheels, half under the sand; its door is open, nobody is in it."""
    kit.FINE = 3.0
    b = k.box
    first = len(k.parts)
    for x in (-0.82, 0.82):
        for z in (-1.15, 0.0, 1.15):
            k.lathe((x, 0.42, z), [(-0.15, 0.2), (-0.15, 0.38), (-0.1, 0.42), (0.1, 0.42), (0.15, 0.38), (0.15, 0.2)], "rubber", axis="x", n=20)
            k.lathe((x, 0.42, z), [(-0.12, 0), (-0.12, 0.2), (0.12, 0.2), (0.12, 0)], "steel", axis="x", n=12)
            for i in range(10):
                a = i * TAU / 10
                b((x, 0.42 + 0.42 * math.cos(a), z + 0.42 * math.sin(a)), (0.15, 0.022, 0.05), "dark", 0.004, turned=(math.degrees(a), 0, 0))
    b((0, 0.62, 0), (0.66, 0.16, 1.55), "gun", 0.02)
    b((0, 0.92, -0.75), (0.84, 0.16, 0.8), "yellow", 0.03)
    b((0, 1.12, -0.75), (0.78, 0.05, 0.74), "dark", 0.01)
    k.loft([[(-0.84, 0.76, z0), (0.84, 0.76, z0), (0.84, 1.16, z0), (0.72, 1.76, z1), (-0.72, 1.76, z1), (-0.84, 1.16, z0)] for z0, z1 in ((0.05, 0.1), (1.55, 1.15))], "yellow", 0.03)
    k.loft([[(-0.68, 1.2, 1.545), (0.68, 1.2, 1.545), (0.6, 1.66, 1.22), (-0.6, 1.66, 1.22)], [(-0.68, 1.21, 1.565), (0.68, 1.21, 1.565), (0.6, 1.67, 1.24), (-0.6, 1.67, 1.24)]], "ice", 0.004)
    b((0, 1.43, 1.4), (0.025, 0.3, 0.02), "gun", 0.004, turned=(-35, 0, 0))
    b((-0.8, 1.42, 0.62), (0.02, 0.2, 0.36), "dark", 0.004, turned=(0, 0, -11))
    b((-1.12, 1.15, 1.12), (0.36, 0.38, 0.03), "yellow", 0.02, turned=(0, -28, 0))  # the door
    b((-1.13, 1.36, 1.15), (0.25, 0.13, 0.02), "ice", 0.004, turned=(0, -28, 0))
    for x in (-0.55, 0.55):
        k.cyl((x, 0.95, 1.52), (x, 0.95, 1.62), 0.12, "gun", n=16)
        k.cyl((x, 0.95, 1.6), (x, 0.95, 1.63), 0.095, "lit" if x > 0 else "ice", n=16)
    b((0, 0.72, 1.62), (0.8, 0.07, 0.07), "gun", 0.015)
    for x in (-0.6, 0.6):
        b((x, 1.82, 0.62), (0.025, 0.035, 0.5), "steel", 0.006)
    k.cyl((0, 1.8, 0.35), (0, 1.94, 0.35), 0.07, "amber", n=14)
    b((-0.35, 1.36, -0.85), (0.32, 0.2, 0.36), "olive", 0.02)
    b((0.38, 1.3, -0.5), (0.26, 0.14, 0.2), "wood", 0.01)
    k.cyl((0.3, 1.18, -1.15), (0.3, 1.62, -1.15), 0.15, "red", n=16)
    k.tube([(0.72, 1.1, -1.4), (0.74, 1.9, -1.42), (0.76, 2.6, -1.5)], 0.012, "steel", n=5)
    k.words("07", (0.0, 0.93, -1.555), 0.24, "dark", face=(0, 0, -1))
    k.words("07", (0.845, 0.93, -0.75), 0.24, "dark", face=(1, 0, 0))
    k.put(first, turned("z", 7), (0.0, -0.2, 0.0))
    drift(k, (0.75, 0, -0.7), (1.05, 1.5), 0.85, 0.4)
    drift(k, (-0.5, 0, 0.5), (1.3, 1.5), 0.3, 2.2)


def suitcase(k, at, half, mat, yaw=0, lies=False, tag=True):
    first = len(k.parts)
    w, h, d = half
    k.box((0, h, 0), half, mat, 0.03, steps=2)
    k.box((0, h, 0), (w + 0.004, h + 0.004, 0.008), "dark", 0.002)
    for x in (-w * 0.6, w * 0.6):
        k.box((x, h, 0), (0.02, h + 0.008, d + 0.006), "brown5", 0.004)
        k.box((x, h * 1.45, d + 0.01), (0.026, 0.02, 0.006), "brass", 0.003)
    k.tube([(-0.08, 2 * h, 0), (-0.07, 2 * h + 0.05, 0), (0.07, 2 * h + 0.05, 0), (0.08, 2 * h, 0)], 0.012, "dark", n=6)
    if tag:
        k.box((0.1, 2 * h - 0.03, d + 0.012), (0.03, 0.045, 0.002), "sheet", 0.0, turned=(0, 0, 14))
    frame = turned("y", yaw)
    if lies:
        k.put(first, turned("x", -90), (0, d, -h))
        k.put(first, frame, at)
    else:
        k.put(first, frame, at)


def bags(k, whole):
    """Suitcases and packs put down in a row, a child's drawing on one; broken: clothes all over."""
    kit.FINE = 1.5
    suitcase(k, (-0.42, 0, -0.05), (0.27, 0.2, 0.1), "red", 8)
    suitcase(k, (0.12, 0, 0.0), (0.31, 0.24, 0.11), "teal", -6)
    if whole:
        suitcase(k, (0.1, 0.0, 0.4), (0.24, 0.17, 0.08), "tan", 24, True)
        k.box((0.08, 0.166, 0.42), (0.09, 0.002, 0.065), "sheet", 0.0, turned=(0, 38, 0))
        k.cyl((0.1, 0.169, 0.4), (0.1, 0.171, 0.4), 0.02, "yellow", n=10)
    first = len(k.parts)
    k.grown([((0, 0.16, 0), (0, 0.42, -0.02), 0.19, 0.15), ((-0.08, 0.12, 0.1), (0.08, 0.12, 0.1), 0.1, 0.1)], "olive", faces=600, ripple=0.012)
    k.box((0, 0.44, 0.04), (0.14, 0.03, 0.13), "drab", 0.025, turned=(12, 0, 0))
    k.box((0, 0.2, 0.2), (0.1, 0.08, 0.03), "drab", 0.02)
    for x in (-0.07, 0.07):
        k.box((x, 0.36, 0.15), (0.013, 0.1, 0.006), "dark", 0.002, turned=(10, 0, 0))
    k.cyl((-0.2, 0.55, -0.02), (0.2, 0.55, -0.02), 0.075, "navy5", n=14)
    k.put(first, turned("y", -20), (0.62, 0, 0.1))
    if not whole:
        for i, (x, z, m) in enumerate(((-0.2, 0.4, "shell"), (0.2, 0.5, "sheet"), (0.5, 0.55, "cloth"))):
            k.grown([((x - 0.16, 0.03, z), (x + 0.12, 0.04, z + 0.06), 0.05, 0.07), ((x, 0.03, z + 0.1), (x + 0.05, 0.03, z - 0.12), 0.05, 0.04)], m, faces=300, ripple=0.02)


def sign(k, whole):
    """A post with boards: the way down. All point the same way. Broken: it hangs by a nail."""
    kit.FINE = 1.5
    k.box((0, 1.05, 0), (0.05, 1.05, 0.05), "wood", 0.01)
    for i, (y, text, mat, tilt) in enumerate(((1.78, "DOWN", "yellow", 3), (1.36, "SHIFT 2", "white", -4), (0.98, "400 M", "white", 2))):
        if not whole and i:
            tilt = 62 if i == 1 else -38
        first = len(k.parts)
        k.loft([[(-0.42, -0.14, z), (0.4, -0.14, z), (0.6, 0, z), (0.4, 0.14, z), (-0.42, 0.14, z)] for z in (-0.016, 0.016)], mat, 0.006)
        k.words(text, (-0.02, 0, 0.0175), 0.17, "dark")
        for x in (-0.06, 0.06):
            k.cyl((x, 0.09, 0.012), (x, 0.09, 0.028), 0.012, "steel", n=8)
        k.put(first, turned("z", -tilt), (0.08, y, 0.07))
    k.cyl((0, 2.1, 0), (0, 2.24, 0), 0.05, "amber" if whole else "gun", n=12)
    drift(k, (0, 0, 0), (0.42, 0.36), 0.12)


def radio(k, whole):
    """The desk of the dispatcher: dials, a microphone, headphones laid down; dust on it all."""
    kit.FINE = 2.0
    b = k.box
    for x in (-0.78, 0.78):
        b((x, 0.36, 0), (0.04, 0.36, 0.34), "gun", 0.008)
    b((0, 0.74, 0.02), (0.86, 0.03, 0.4), "wood", 0.01)
    b((-0.5, 0.52, 0.0), (0.24, 0.18, 0.32), "teal", 0.01)
    for y in (0.44, 0.6):
        b((-0.5, y, 0.33), (0.2, 0.065, 0.008), "teal", 0.005)
        b((-0.5, y, 0.345), (0.05, 0.01, 0.01), "steel", 0.003)
    k.loft([[(x, 0.77, -0.36), (x, 0.77, -0.02), (x, 0.84, 0.0), (x, 1.42, -0.16), (x, 1.42, -0.36)] for x in (-0.8, 0.8)], "olive", 0.015)
    tilt = -16
    for i, x in enumerate((-0.58, -0.28)):
        k.cyl((x, 1.21, -0.115), (x, 1.215, -0.085), 0.115, "dark", n=22)
        k.cyl((x, 1.215, -0.088), (x, 1.217, -0.08), 0.098, "amber" if whole else "gun", n=22)
        b((x + 0.02, 1.235, -0.076), (0.004, 0.05, 0.002), "dark", 0.0, turned=(tilt, 0, -40 + 70 * i))
    b((0.28, 1.2, -0.095), (0.36, 0.13, 0.008), "dark", 0.004, turned=(tilt, 0, 0))
    b((0.28, 1.2, -0.086), (0.33, 0.1, 0.004), "brine" if whole else "gun", 0.002, turned=(tilt, 0, 0))
    if whole:
        for i in range(16):
            b((-0.02 + i * 0.04, 1.2, -0.08), (0.006, 0.012 + 0.07 * abs(math.sin(i * 1.7)), 0.002), "frost", 0.0, turned=(tilt, 0, 0))
    for i in range(12):
        x = -0.66 + i * 0.12
        k.cyl((x, 0.94, -0.03), (x, 0.952, 0.012), 0.026, "stencil" if i % 3 else "red", n=12)
        b((x, 1.03, -0.045), (0.012, 0.012, 0.008), ("green", "ruby", "amber")[i % 3] if whole else "gun", 0.002, turned=(tilt, 0, 0))
    k.cyl((0.1, 0.77, 0.2), (0.1, 0.79, 0.2), 0.08, "dark", n=16)
    k.tube([(0.1, 0.79, 0.2), (0.1, 0.93, 0.17), (0.1, 1.02, 0.22)], 0.012, "steel", n=6)
    k.cyl((0.1, 1.0, 0.2), (0.1, 1.07, 0.26), 0.035, "gun", n=12)
    if whole:
        k.tube([(0.42, 0.8, 0.16), (0.44, 0.84, 0.04), (0.6, 0.86, 0.02), (0.7, 0.84, 0.1), (0.68, 0.8, 0.2)], 0.014, "steel", n=6)
        for x, z in ((0.42, 0.19), (0.67, 0.23)):
            k.cyl((x, 0.77, z), (x, 0.82, z), 0.055, "rubber", n=14)
        k.tube([(0.67, 0.78, 0.28), (0.76, 0.775, 0.38), (0.86, 0.6, 0.42), (0.84, 0.3, 0.36)], 0.009, "dark", n=5)
        b((-0.3, 0.774, 0.2), (0.12, 0.004, 0.085), "sheet", 0.0, turned=(0, 10, 0))
        k.cyl((-0.62, 0.77, 0.2), (-0.62, 0.86, 0.2), 0.04, "white", n=14)
    else:
        for i in range(9):
            a = i * 2.4
            b((0.3 + 0.3 * math.cos(a), 0.775, 0.16 + 0.12 * math.sin(a)), (0.03, 0.003, 0.016), "frost", 0.0, turned=(0, a * 57, 0))
        k.tube([(0.3, 1.2, -0.07), (0.34, 1.05, 0.12), (0.5, 0.9, 0.2), (0.46, 0.79, 0.3)], 0.014, "rubber", n=6)


def searchlight(k, whole):
    """A lamp as large as a drum on three legs, its cable in the sand."""
    kit.FINE = 1.5
    for i in range(3):
        a = i * TAU / 3 + 0.5
        k.cyl((0, 1.05, 0), (0.55 * math.sin(a), 0.0, 0.55 * math.cos(a)), 0.03, "gun", n=8)
        k.cyl((0.5 * math.sin(a), 0, 0.5 * math.cos(a)), (0.5 * math.sin(a), 0.03, 0.5 * math.cos(a)), 0.08, "steel", n=12)
        k.cyl((0.0, 0.45, 0.0), (0.33 * math.sin(a), 0.42, 0.33 * math.cos(a)), 0.014, "steel", n=6)
    k.cyl((0, 0.4, 0), (0, 1.2, 0), 0.04, "steel", n=12)
    for s in (-1, 1):
        k.box((s * 0.36, 1.45, 0), (0.02, 0.26, 0.05), "gun", 0.006)
        k.cyl((s * 0.33, 1.6, 0), (s * 0.41, 1.6, 0), 0.05, "brass", n=12)
    k.box((0, 1.2, 0), (0.38, 0.025, 0.05), "gun", 0.006)
    first = len(k.parts)
    k.lathe((0, 0, 0), [(-0.3, 0), (-0.28, 0.14), (-0.16, 0.27), (0.18, 0.31), (0.26, 0.33), (0.26, 0.29), (0.2, 0.28)], "yellow", axis="z", n=26)
    k.cyl((0, 0, 0.18), (0, 0, 0.215), 0.285, "lit" if whole else "gun", n=26)
    for i in range(3):
        k.box((0, -0.15 + i * 0.15, 0.25), (0.28 if i == 1 else 0.24, 0.01, 0.01), "gun", 0.002)
    for i in range(4):
        k.box((0, 0.0, -0.24 + i * 0.05), (0.2 + i * 0.025, 0.2 + i * 0.025, 0.006), "gun", 0.003)
    k.put(first, turned("x", 8 if whole else -48), (0, 1.6, 0))
    k.tube([(0, 1.45, -0.28), (0.05, 0.8, -0.4), (0.2, 0.03, -0.45), (0.55, 0.02, -0.3), (0.75, 0.02, -0.5)], 0.016, "rubber", n=6)


def mast(k, whole):
    """It told the weather: cups that turn, a vane, boxes with instruments, wires to the ground."""
    kit.FINE = 2.0
    top = 3.3 if whole else 1.7
    for i in range(3):
        a = i * TAU / 3
        k.cyl((0.16 * math.sin(a), 0, 0.16 * math.cos(a)), (0.1 * math.sin(a), top, 0.1 * math.cos(a)), 0.018, "steel", n=8)
    for i in range(int(top / 0.3)):
        y, a = i * 0.3 + 0.1, i * TAU / 3
        k.cyl((0.15 * math.sin(a), y, 0.15 * math.cos(a)), (0.14 * math.sin(a + TAU / 3), y + 0.28, 0.14 * math.cos(a + TAU / 3)), 0.009, "steel", n=5)
    k.box((0, 1.2, 0.17), (0.2, 0.24, 0.1), "white", 0.012)
    for i in range(5):
        k.box((0, 1.04 + i * 0.08, 0.275), (0.16, 0.012, 0.012), "grey5" if "grey5" in kit.STUFF else "gun", 0.002)
    k.box((0, 0.7, 0.16), (0.14, 0.16, 0.07), "olive", 0.01)
    k.cyl((0.06, 0.74, 0.23), (0.06, 0.74, 0.24), 0.045, "amber" if whole else "gun", n=14)
    if whole:
        k.cyl((0, 3.25, 0), (0, 3.55, 0), 0.022, "gun", n=8)
        for i in range(3):
            a = i * TAU / 3
            x, z = 0.3 * math.sin(a), 0.3 * math.cos(a)
            k.cyl((0, 3.5, 0), (x, 3.5, z), 0.01, "steel", n=6)
            k.lathe((x, 3.5, z), [(-0.07, 0), (-0.05, 0.05), (0, 0.075), (0.06, 0.08)], "red", n=12)
        k.cyl((-0.42, 3.05, 0), (0.42, 3.05, 0), 0.014, "steel", n=6)
        k.box((-0.4, 3.12, 0), (0.12, 0.09, 0.008), "yellow", 0.004)
        k.cyl((0.42, 3.05, 0), (0.55, 3.05, 0), 0.04, "red", r2=0.002, n=8)
        k.cyl((0, 3.28, 0.09), (0, 3.36, 0.09), 0.04, "ruby", n=10)
        for i in range(3):
            a = i * TAU / 3 + 0.5
            k.cyl((0.1 * math.sin(a), 2.5, 0.1 * math.cos(a)), (0.95 * math.sin(a), 0.02, 0.95 * math.cos(a)), 0.006, "steel", n=5)
    else:
        k.cyl((0.0, 1.65, 0), (0.5, 0.95, 0.4), 0.03, "steel", n=8)
        k.cyl((0.5, 0.95, 0.4), (0.9, 0.05, 0.75), 0.03, "steel", n=8)
    drift(k, (0, 0, 0), (0.55, 0.5), 0.14)


def helmets(k, whole):
    """A rack by the lift with helmets for the surface; under every one a name. One place is empty."""
    kit.FINE = 1.5
    for x in (-0.8, 0.8):
        k.box((x, 0.95, -0.12), (0.03, 0.95, 0.03), "gun", 0.006)
        k.box((x, 0.02, 0.0), (0.04, 0.02, 0.22), "gun", 0.006)
    k.box((0, 1.0, -0.15), (0.78, 0.85, 0.01), "teal", 0.003)
    for row, y in enumerate((0.62, 1.12, 1.62)):
        k.box((0, y - 0.025, 0.02), (0.8, 0.014, 0.17), "steel", 0.005)
        k.box((0, y - 0.075, 0.185), (0.78, 0.035, 0.006), "white", 0.002)
        for i in range(4):
            x = -0.57 + i * 0.38
            k.box((x, y - 0.075, 0.193), (0.09, 0.009, 0.001), "dark", 0.0)
            if (row, i) == (1, 2) or (not whole and (row + i) % 2):
                continue
            first = len(k.parts)
            k.lathe((0, 0, 0), [(0, 0.1), (0.03, 0.125), (0.13, 0.135), (0.22, 0.11), (0.27, 0.05), (0.28, 0)], ("white", "orange", "white")[row], n=18)
            k.box((0, 0.135, 0.095), (0.09, 0.062, 0.045), "gun", 0.03, steps=2)
            k.box((0, 0.138, 0.118), (0.075, 0.048, 0.03), "tan" if i % 2 else "ice", 0.028, steps=2)
            for s in (-1, 1):
                k.cyl((s * 0.12, 0.1, 0), (s * 0.15, 0.1, 0), 0.035, "gun", n=10)
            k.put(first, turned("y", (-14, 8, 20, -6)[i]), (x, y, 0.03))
    for x in (-0.6, 0.6):
        k.box((x, 1.98, -0.12), (0.02, 0.14, 0.02), "gun", 0.004)
    k.box((0, 2.08, -0.06), (0.8, 0.09, 0.03), "yellow", 0.008)
    k.words("SURFACE", (0, 2.08, -0.028), 0.13, "dark")


def kitchen(k, whole):
    """The field kitchen of the camp: a boiler on two wheels, a chimney, a ladle, bowls that nobody took."""
    kit.FINE = 2.0
    b = k.box
    for x in (-0.55, 0.55):
        k.lathe((x, 0.36, -0.1), [(-0.05, 0.24), (-0.05, 0.36), (0.05, 0.36), (0.05, 0.24)], "rubber", axis="x", n=22)
        k.cyl((x - 0.03, 0.36, -0.1), (x + 0.03, 0.36, -0.1), 0.07, "gun", n=10)
        for i in range(6):
            a = i * TAU / 6
            k.cyl((x, 0.36, -0.1), (x, 0.36 + 0.27 * math.cos(a), -0.1 + 0.27 * math.sin(a)), 0.016, "steel", n=6)
    b((0, 0.62, 0), (0.46, 0.3, 0.5), "olive", 0.03)
    b((0, 0.52, 0.505), (0.2, 0.13, 0.012), "gun", 0.006)
    b((0, 0.52, 0.52), (0.15, 0.05, 0.004), "coal" if whole else "dark", 0.002)
    k.lathe((0, 0.9, 0.05), [(0, 0.36), (0.06, 0.38), (0.08, 0.36), (0.02, 0.33), (-0.1, 0.0)], "steel", n=26)
    if whole:
        k.lathe((0, 0.94, 0.05), [(0, 0), (0, 0.345), (0.006, 0)], "tan", n=24)
    k.cyl((0, 0.8, -0.4), (0, 1.9, -0.4), 0.07, "gun", n=14)
    k.lathe((0, 1.9, -0.4), [(0, 0.12), (0.03, 0.12), (0.12, 0.0)], "gun", n=14)
    k.tube([(0.1, 0.95, 0.1), (0.24, 1.2, 0.16), (0.32, 1.42, 0.2)], 0.013, "steel", n=6)
    b((-0.75, 0.72, 0.1), (0.24, 0.015, 0.36), "wood", 0.006)
    for i in range(3):
        for j in range(1 + i % 2 * 2):
            k.lathe((-0.75, 0.737 + j * 0.035, -0.12 + i * 0.22), [(0, 0.04), (0.055, 0.085), (0.055, 0.078), (0.006, 0.03)], "white", n=14)
    k.cyl((0, 0.36, -0.5), (0, 0.42, -1.05), 0.03, "gun", n=8)
    if not whole:
        k.lathe((0.5, 0.1, 0.55), [(0, 0), (0, 0.3), (0.05, 0.28), (0.05, 0)], "steel", n=20)


def cross(k, whole):
    """Boards tied together over a mound, tags on a chain, a helmet."""
    kit.FINE = 1.5
    drift(k, (0, 0, 0.35), (0.55, 0.95), 0.26, 1.4)
    tilt = 5 if whole else 38
    first = len(k.parts)
    k.box((0, 0.62, 0), (0.05, 0.72, 0.022), "timber", 0.01, turned=(0, 2, 0))
    k.box((0, 0.96, 0.03), (0.36, 0.05, 0.02), "timber", 0.01, turned=(0, 0, 4))
    for s in (-1, 1):
        k.box((0, 0.96, 0.03), (0.085, 0.014, 0.045), "bone", 0.004, turned=(0, 0, s * 42))
    k.tube([(-0.05, 1.3, 0.03), (-0.08, 1.1, 0.055), (0.0, 0.78, 0.06), (0.08, 1.1, 0.055), (0.05, 1.3, 0.03)], 0.006, "steel", n=5)
    for x, a in ((-0.012, -12), (0.02, 14)):
        k.box((x, 0.745, 0.064), (0.022, 0.034, 0.003), "steel", 0.006, turned=(0, 0, a))
    k.words("13", (0.23, 0.965, 0.052), 0.08, "dark")
    k.put(first, turned("z", tilt), (0, 0.02, -0.35))
    if whole:
        k.lathe((0.02, 0.24, 0.35), [(0, 0.17), (0.03, 0.155), (0.12, 0.135), (0.18, 0.07), (0.195, 0)], "olive", n=20)


ONCE = (("boulder", boulder), ("stones", stones), ("wing", wing), ("engine", engine), ("rover", rover))
PLACES = {name: [(build,)] for name, build in ONCE}
PLACES |= {name: [(build, True), (build, False)] for name, build in (
    ("bags", bags), ("sign", sign), ("radio", radio), ("searchlight", searchlight), ("mast", mast), ("helmets", helmets), ("kitchen", kitchen), ("cross", cross))}
