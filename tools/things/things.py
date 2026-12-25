"""The things of the game, part by part (inside Blender): see kit.py and tools/make_models.py."""
import math

from goods import GOODS
from kit import STAINS
from mathutils import Vector as V
from more import PLACES as MORE
from stuff import PLACES


def ring(n, r, start=0.0):
    return [(math.cos(start + i * 2 * math.pi / n) * r, math.sin(start + i * 2 * math.pi / n) * r) for i in range(n)]


def medkit(k, big):
    q = 1.0 if big else 0.72
    b = lambda at, half, mat, bevel=0.004, **more: k.box([v * q for v in at], [v * q for v in half], mat, bevel * q, **more)  # noqa: E731
    b((0, 0.115, 0), (0.27, 0.108, 0.12), "white", 0.022, steps=2)
    b((0, 0.292, 0), (0.27, 0.056, 0.12), "white", 0.022, steps=2)
    b((0, 0.23, 0), (0.262, 0.012, 0.112), "dark", 0.002)
    for y in (0.214, 0.246):  # the lips of both halves
        b((0, y, 0), (0.276, 0.006, 0.126), "steel", 0.002)
    for s in (-1, 1):
        for y in (0.012, 0.34):
            for z in (-1, 1):  # corners shod with steel
                b((s * 0.25, y, z * 0.1), (0.027, 0.016, 0.027), "steel", 0.006)
        b((s * 0.17, 0.262, 0.127), (0.026, 0.022, 0.006), "steel", 0.003)
        b((s * 0.17, 0.222, 0.131), (0.018, 0.034, 0.005), "gun", 0.003)
        b((s * 0.17, 0.192, 0.137), (0.012, 0.006, 0.006), "steel", 0.002)
        b((s * 0.274, 0.15, 0), (0.004, 0.045, 0.06), "gun", 0.003)
        b((s * 0.17, 0.232, -0.124), (0.035, 0.024, 0.008), "steel", 0.003)
        b((s * 0.085, 0.354, 0), (0.02, 0.012, 0.022), "steel", 0.004)
    k.tube([(x * q, y * q, 0) for x, y in ((-0.085, 0.355), (-0.078, 0.398), (-0.045, 0.412), (0.045, 0.412), (0.078, 0.398), (0.085, 0.355))], 0.0115 * q, "gun")
    k.cyl((-0.048 * q, 0.412 * q, 0), (0.048 * q, 0.412 * q, 0), 0.0175 * q, "rubber", n=12)
    for z in (-1, 1):  # the cross is seen from every side
        b((0, 0.112, z * 0.121), (0.094, 0.09, 0.003), "gun", 0.002)
        b((0, 0.112, z * 0.126), (0.025, 0.076, 0.004), "green", 0.002)
        b((0, 0.112, z * 0.126), (0.076, 0.025, 0.004), "green", 0.002)
    for x in (-0.17, 0.17):
        b((x, 0.3495, 0), (0.016, 0.002, 0.05), "green", 0.001)
        b((x, 0.3495, 0), (0.05, 0.002, 0.016), "green", 0.001)
    k.words("MED", (0.0, 0.3 * q, 0.1215 * q), 0.062 * q, "red")
    k.words("07", (0.2 * q, 0.07 * q, 0.1215 * q), 0.045 * q, "gun")


def shells(k):
    for x, half in ((-0.232, (0.008, 0.065, 0.118)), (0.232, (0.008, 0.065, 0.118))):
        k.box((x, 0.065, 0), half, "wood", 0.003)
    for z in (-0.112, 0.112):
        for y in (0.034, 0.098):
            k.box((0, y, z), (0.24, 0.029, 0.008), "wood", 0.003)
    k.box((0, 0.012, 0), (0.228, 0.01, 0.108), "wood", 0.002)
    for x in (-0.178, 0.178):
        for z in (-1, 1):
            k.box((x, 0.066, z * 0.1225), (0.017, 0.069, 0.003), "gun", 0.001)
            for y in (0.03, 0.1):
                k.cyl((x, y, z * 0.125), (x, y, z * 0.1295), 0.0065, "steel", n=8)
        k.box((x, 0.0015, 0), (0.017, 0.0015, 0.125), "gun", 0.0)
    k.words("12 CAL", (0, 0.066, 0.1205), 0.052, "stencil")
    for row, z in enumerate((-0.066, 0.0, 0.066)):
        for i in range(6):
            if (row, i) in ((2, 4), (1, 1)):  # somebody took these already
                continue
            x = -0.178 + i * 0.0712
            y = (0.03, 0.018, 0.0)[row] + 0.006 * math.sin(i * 2.3 + row)
            k.lathe((x, 0, z), [(0.02, 0.029), (0.172 + y, 0.029), (0.172 + y, 0.0315), (0.226 + y, 0.0315), (0.226 + y, 0.035), (0.234 + y, 0.035), (0.234 + y, 0.012), (0.231 + y, 0.011), (0.231 + y, 0.001)], "brass", n=14)
            k.lathe((x, 0, z), [(0.03, 0.001), (0.03, 0.0305), (0.171 + y, 0.0305), (0.171 + y, 0.001)], "shell", n=14)
    for x, z, a in ((0.02, 0.19, 24), (-0.13, 0.17, -50)):  # two lie before the box
        d = (math.cos(math.radians(a)), math.sin(math.radians(a)))
        p = lambda t: (x + d[0] * t, 0.032, z + d[1] * t)  # noqa: E731
        k.cyl(p(-0.06), p(0.035), 0.03, "shell", n=14)
        k.cyl(p(0.032), p(0.08), 0.0315, "brass", n=14)
        k.cyl(p(0.08), p(0.087), 0.035, "brass", n=14)
        k.cyl(p(0.087), p(0.089), 0.011, "steel", n=10)


def bullets(k):
    k.box((0, 0.108, 0), (0.194, 0.106, 0.092), "olive", 0.012, steps=2)
    for y in (0.055, 0.165):
        k.box((0, y, 0), (0.198, 0.006, 0.096), "olive", 0.003)
    k.box((0, 0.212, 0), (0.2, 0.005, 0.098), "gun", 0.002)
    k.box((0, 0.297, -0.115), (0.2, 0.088, 0.013), "olive", 0.006, turned=(-14, 0, 0))  # the lid stands open
    k.box((0, 0.297, -0.1), (0.17, 0.06, 0.004), "gun", 0.002, turned=(-14, 0, 0))
    for x in (-0.13, 0.13):
        k.cyl((x - 0.03, 0.214, -0.1), (x + 0.03, 0.214, -0.1), 0.01, "steel", n=10)
    for s in (-1, 1):
        k.box((s * 0.199, 0.13, 0), (0.006, 0.03, 0.05), "gun", 0.003)
        k.tube([(s * 0.203, 0.14, -0.04), (s * 0.217, 0.11, -0.036), (s * 0.219, 0.1, 0), (s * 0.217, 0.11, 0.036), (s * 0.203, 0.14, 0.04)], 0.0055, "steel", n=6)
    k.box((0, 0.186, 0.099), (0.028, 0.028, 0.004), "steel", 0.002)
    k.box((0, 0.17, 0.106), (0.018, 0.022, 0.004), "gun", 0.002)
    k.words("5.56", (-0.075, 0.11, 0.0925), 0.055, "stencil")
    k.words("LINK", (0.1, 0.11, 0.0925), 0.036, "stencil")
    k.box((0, 0.02, 0.0935), (0.194, 0.01, 0.002), "yellow", 0.0)

    def round_(at, d):
        """One cartridge, its point along d."""
        p = lambda t: tuple(a + b * t for a, b in zip(at, d))  # noqa: E731
        k.cyl(p(-0.05), p(-0.046), 0.0135, "brass", n=10)
        k.cyl(p(-0.044), p(0.018), 0.0135, "brass", n=10)
        k.cyl(p(0.018), p(0.028), 0.0135, "brass", 0.0085, n=10)
        k.cyl(p(0.028), p(0.043), 0.0085, "copper", 0.0075, n=10)
        k.cyl(p(0.043), p(0.062), 0.0075, "copper", 0.0012, n=10)

    # the belt comes out of the box, over its edge and down the front
    way = [(0.12 - i * 0.031, 0.222 + 0.012 * math.sin(i * 1.1), 0.0) for i in range(8)]
    for i, (x, y, z) in enumerate(way):
        round_((x, y, z), (0, 0, 1))
        k.box((x, y + 0.001, z - 0.012), (0.0175, 0.0145, 0.008), "gun", 0.002)
    for i in range(9):
        a = -0.1 - i * 0.0
        y = 0.232 - i * 0.027
        round_((a - 0.012 + 0.006 * math.sin(i), max(0.018, y), 0.122 + 0.01 * (i == 0) + 0.03 * max(0, i - 7)), (1, 0, 0))
        k.box((a - 0.016, max(0.018, y), 0.122 + 0.03 * max(0, i - 7)), (0.008, 0.0165, 0.0145), "gun", 0.002)


def barrel(k, hot):
    r = 0.285
    profile = [(0.02, 0.001), (0.02, r - 0.02), (0.0, r - 0.012), (0.0, r + 0.006), (0.022, r + 0.008), (0.03, r)]
    for y in (0.3, 0.6):  # rolled ribs
        for i in range(-4, 5):
            profile.append((y + i * 0.007, r + 0.017 * math.cos(i / 4 * math.pi / 2) ** 2))
    profile += [(0.87, r), (0.878, r + 0.008), (0.9, r + 0.006), (0.9, r - 0.012), (0.88, r - 0.018), (0.88, 0.001)]
    k.lathe((0, 0, 0), profile, "red", n=36)
    k.lathe((0, 0, 0), [(0.365, r + 0.0008), (0.365, r + 0.0022), (0.535, r + 0.0022), (0.535, r + 0.0008), (0.365, r + 0.0008)], "yellow", n=36)
    for i in range(12):  # slanting bars on the band
        a, d = 2 * math.pi * i / 12, 0.16
        rows = []
        for t in range(4):
            y, b = 0.367 + 0.166 * t / 3, a + d * t / 3 * 1.5
            rows.append([(math.sin(b + q) * (r + f), y, math.cos(b + q) * (r + f)) for q, f in ((-0.09, 0.0), (0.0, 0.0), (0.09, 0.0), (0.09, 0.0032), (0.0, 0.0034), (-0.09, 0.0032))])
        k.loft(rows, "dark", 0.0)
    # the lid: two plugs, a dent of a lever, a rim
    k.cyl((0.13, 0.88, 0.08), (0.13, 0.905, 0.08), 0.045, "coal" if hot else "steel", n=16, bevel=0.0)
    k.cyl((0.13, 0.9, 0.08), (0.13, 0.918, 0.08), 0.03, "gun", n=6)
    k.cyl((-0.15, 0.88, -0.1), (-0.15, 0.897, -0.1), 0.026, "steel", n=12)
    # a plate with the sign of fire
    face = [(math.sin(q) * (r + 0.004), math.cos(q) * (r + 0.004)) for q in (-0.36, -0.18, 0, 0.18, 0.36)]
    k.loft([[(x, y, z) for x, z in face] + [(x * 0.985, y, z * 0.985) for x, z in reversed(face)] for y in (0.655, 0.835)], "stencil", 0.0)
    k.loft([[(x * w * 0.5, y, math.sqrt(max(0.0, (r + 0.0065) ** 2 - (x * w * 0.5) ** 2)) - d) for x, d in ((-1, 0), (0, 0), (1, 0), (1, 0.004), (0, 0.004), (-1, 0.004))]
            for y, w in ((0.672, 0.05), (0.69, 0.088), (0.715, 0.1), (0.74, 0.084), (0.765, 0.055), (0.79, 0.036), (0.82, 0.004))], "red", 0.0)
    if hot:
        for i in range(7):  # it tears open along its height
            a = i * 0.93 + 0.4
            y0 = 0.14 + 0.52 * ((i * 0.37) % 1.0)
            way = [(a + 0.05 * math.sin(t * 2.2 + i), y0 + t * 0.045) for t in range(6)]
            k.loft([[(math.sin(b + q) * (r + f), y, math.cos(b + q) * (r + f)) for q, f in ((-w, 0.0), (w, 0.0), (w, 0.019), (-w, 0.019))]
                    for t, (b, y) in enumerate(way) for w in (0.004 + 0.032 * math.sin(math.pi * (t + 0.15) / 5.3),)], "coal", 0.0)


def gurney(k, whole):
    for z in (-0.25, 0.25):  # the frame
        k.tube([(-0.86, 0.62, z), (-0.8, 0.62, z), (0.8, 0.62, z), (0.86, 0.62, z)], 0.016, "steel")
        k.cyl((-0.62, 0.3, z * 0.9), (0.62, 0.3, z * 0.9), 0.012, "steel", n=8)
        for s in (-1, 1):
            k.cyl((s * 0.66, 0.15, z), (s * 0.42, 0.61, z), 0.014, "steel", n=8)
            k.cyl((s * 0.36, 0.3, z * 0.92), (s * 0.7, 0.61, z * 0.92), 0.011, "gun", n=8)
            k.cyl((s * 0.66, 0.105, z), (s * 0.66, 0.18, z), 0.018, "gun", n=8)  # the fork
            for w in (-1, 1):
                k.box((s * 0.66, 0.095, z + w * 0.021), (0.013, 0.042, 0.003), "gun", 0.001)
            k.lathe((s * 0.66, 0.066, z), [(-0.015, 0.03), (-0.015, 0.058), (-0.009, 0.066), (0.009, 0.066), (0.015, 0.058), (0.015, 0.03), (-0.015, 0.03)], "rubber", n=18, axis="z")
            k.cyl((s * 0.66, 0.066, z - 0.013), (s * 0.66, 0.066, z + 0.013), 0.031, "steel", n=12)
    for s in (-1, 1):
        k.cyl((s * 0.85, 0.62, -0.25), (s * 0.85, 0.62, 0.25), 0.016, "steel", n=8)
        k.cyl((s * 0.62, 0.3, -0.225), (s * 0.62, 0.3, 0.225), 0.012, "steel", n=8)
        k.tube([(s * 0.86, 0.62, -0.16), (s * 0.94, 0.65, -0.15), (s * 0.95, 0.655, 0.0), (s * 0.94, 0.65, 0.15), (s * 0.86, 0.62, 0.16)], 0.012, "gun")
    k.box((0, 0.3, 0), (0.6, 0.008, 0.215), "steel", 0.002)
    bed = k.box((0, 0.638, 0), (0.83, 0.012, 0.245), "gun", 0.004)
    soft = k.box((0, 0.69, 0), (0.82, 0.042, 0.255), "teal", 0.024, steps=3)
    if whole:
        STAINS["sheet"] = [((-0.3, 0.92, 0.03), 0.2), ((-0.12, 0.84, 0.12), 0.15), ((-0.62, 0.9, 0.05), 0.11), ((-0.25, 0.66, 0.29), 0.14), ((0.3, 0.8, -0.05), 0.07)]
        STAINS["skin"] = [((-0.17, 0.4, 0.36), 0.07), ((-0.2, 0.62, 0.34), 0.08)]
        dead = k.grown([((-0.64, 0.8, 0), (-0.6, 0.81, 0), 0.085, 0.09), ((-0.5, 0.78, 0), (-0.42, 0.78, 0), 0.05, 0.08), ((-0.4, 0.79, -0.13), (-0.4, 0.79, 0.13), 0.07, 0.07),
                        ((-0.34, 0.79, 0), (-0.02, 0.77, 0), 0.115, 0.1), ((0.0, 0.76, -0.07), (0.38, 0.79, -0.09), 0.08, 0.056), ((0.0, 0.76, 0.07), (0.38, 0.77, 0.1), 0.08, 0.056),
                        ((0.38, 0.79, -0.09), (0.74, 0.75, -0.08), 0.054, 0.036), ((0.38, 0.77, 0.1), (0.74, 0.75, 0.09), 0.054, 0.036),
                        ((0.75, 0.76, -0.08), (0.77, 0.86, -0.09), 0.036, 0.028), ((0.75, 0.76, 0.09), (0.77, 0.86, 0.11), 0.036, 0.028),
                        ((-0.38, 0.78, -0.2), (-0.1, 0.77, -0.2), 0.045, 0.036), ((-0.1, 0.77, -0.2), (0.12, 0.78, -0.12), 0.036, 0.03)], "skin", faces=900)
        k.drape([bed, soft, dead], (-0.86, 0.9), 0.43, 0.96, "sheet")
        k.parts.remove(dead)
        import bpy
        bpy.data.objects.remove(dead)
        # an arm hangs out
        hand = (-0.16, 0.36, 0.375)
        k.grown([((-0.3, 0.735, 0.2), (-0.23, 0.7, 0.33), 0.045, 0.043), ((-0.23, 0.7, 0.33), (-0.18, 0.5, 0.365), 0.041, 0.029), ((-0.18, 0.5, 0.365), (-0.165, 0.42, 0.37), 0.027, 0.022),
                 ((-0.165, 0.41, 0.37), hand, 0.026, 0.028)]
                + [((hand[0] + d, hand[1], hand[2] + 0.004), (hand[0] + d * 1.25, hand[1] - long, hand[2] - 0.012), 0.0115, 0.008) for d, long in ((-0.024, 0.07), (-0.008, 0.085), (0.009, 0.08), (0.024, 0.062))]
                + [((-0.15, 0.4, 0.385), (-0.128, 0.345, 0.4), 0.012, 0.009)], "skin", voxel=0.006, faces=900, soft=3)
        k.tube([(-0.187, 0.5, 0.334), (-0.212, 0.5, 0.366), (-0.182, 0.498, 0.396), (-0.15, 0.5, 0.366), (-0.187, 0.5, 0.334)], 0.004, "stencil", n=4)  # the band of the clinic
    else:
        STAINS["teal"] = [((-0.3, 0.73, 0.02), 0.27), ((0.1, 0.73, -0.05), 0.22), ((0.45, 0.73, 0.05), 0.16)]
        k.grown([((-0.32, 0.73, 0.03), (-0.2, 0.735, -0.02), 0.07, 0.05), ((-0.1, 0.73, 0.08), (0.02, 0.735, 0.1), 0.045, 0.035), ((0.12, 0.735, -0.06), (0.3, 0.73, -0.1), 0.05, 0.03)], "meat", faces=500)
        for x, z, a in ((-0.45, -0.1, 0.4), (0.2, 0.05, -0.5), (0.48, -0.02, 0.9)):
            d = (math.cos(a) * 0.08, math.sin(a) * 0.08)
            k.grown([((x - d[0], 0.745, z - d[1]), (x + d[0], 0.745, z + d[1]), 0.012, 0.012), ((x - d[0], 0.745, z - d[1] - 0.01), (x - d[0], 0.745, z - d[1] + 0.012), 0.016, 0.016)], "sheet", voxel=0.006, faces=160, soft=2)
    if whole:
        for x in (-0.55, 0.45):  # belts
            for s in (-1, 1):
                k.box((x, 0.6, s * 0.262), (0.022, 0.05, 0.002), "dark", 0.0)
                k.box((x, 0.565, s * 0.266), (0.028, 0.014, 0.004), "steel", 0.002)


def bench(k):
    """Where weapons are taken apart: a heavy table, a board of tools behind it, a lamp and a screen."""
    b, c = k.box, k.cyl
    for s in (-1, 1):
        for z in (-0.27, 0.27):
            b((s * 0.7, 0.4, z), (0.035, 0.4, 0.035), "gun", 0.006)
            b((s * 0.7, 0.012, z), (0.055, 0.012, 0.055), "steel", 0.004)
        b((s * 0.7, 0.2, 0), (0.02, 0.025, 0.25), "gun")
    b((0, 0.2, -0.27), (0.68, 0.025, 0.02), "gun")
    b((0, 0.225, 0), (0.67, 0.008, 0.27), "steel", 0.002)
    for i in range(4):  # the top: thick boards bound with steel
        b((0, 0.83, -0.255 + i * 0.17), (0.78, 0.03, 0.082), "wood", 0.007)
    b((0, 0.83, 0.345), (0.785, 0.036, 0.008), "gun", 0.003)
    for s in (-1, 1):
        b((s * 0.785, 0.83, 0), (0.008, 0.036, 0.345), "gun", 0.003)
    # drawers on the left, boxes of parts on the shelf
    b((-0.45, 0.62, 0.02), (0.2, 0.175, 0.29), "olive", 0.008)
    for y in (0.7, 0.56):
        b((-0.45, y, 0.315), (0.18, 0.06, 0.008), "olive", 0.005)
        k.tube([(-0.52, y, 0.322), (-0.5, y, 0.35), (-0.4, y, 0.35), (-0.38, y, 0.322)], 0.007, "steel", n=6)
    for x, w, h, m in ((0.05, 0.15, 0.1, "red"), (0.42, 0.17, 0.075, "drab"), (0.4, 0.13, 0.05, "wood")):
        b((x, 0.235 + h + (0.155 if m == "wood" else 0), 0.03), (w, h, 0.18), m, 0.01)
        b((x, 0.235 + h * 1.5 + (0.155 if m == "wood" else 0), 0.213), (w * 0.3, 0.012, 0.005), "steel", 0.002)
    # the board with tools
    b((0, 1.27, -0.32), (0.76, 0.4, 0.014), "drab", 0.004)
    for s in (-1, 1):
        b((s * 0.75, 1.26, -0.32), (0.025, 0.42, 0.024), "gun")
    b((0, 1.68, -0.32), (0.775, 0.02, 0.026), "gun")
    z = -0.292
    for i, (long, r) in enumerate(((0.2, 0.012), (0.17, 0.011), (0.145, 0.01), (0.12, 0.009))):  # spanners
        x, y = -0.62 + i * 0.075, 1.52
        b((x, y - long / 2, z), (r, long / 2, 0.005), "steel", 0.003)
        k.lathe((x, y, z), [(-0.006, r * 1.1), (-0.006, r * 2.2), (0.006, r * 2.2), (0.006, r * 1.1), (-0.006, r * 1.1)], "steel", n=12, axis="z")
        b((x, y - long - r, z), (r * 2, r * 1.3, 0.006), "steel", 0.003)
    for i, m in enumerate(("red", "yellow", "red")):  # screwdrivers
        x = -0.27 + i * 0.06
        c((x, 1.54, z + 0.01), (x, 1.45, z + 0.01), 0.016, m, 0.013, n=8)
        c((x, 1.45, z + 0.01), (x, 1.32 + i * 0.02, z + 0.01), 0.005, "steel", n=6)
    c((0.0, 1.55, z + 0.01), (0.0, 1.27, z + 0.01), 0.014, "wood", n=8)  # a hammer
    b((0.0, 1.56, z + 0.012), (0.06, 0.022, 0.02), "gun", 0.006)
    b((0.17, 1.44, z), (0.045, 0.012, 0.008), "gun", 0.003)  # a saw
    b((0.17, 1.33, z), (0.05, 0.1, 0.003), "steel", 0.001, turned=(0, 0, 6))
    b((-0.45, 1.13, z), (0.24, 0.03, 0.03), "gun", 0.004)  # a rail with bits and barrels
    for i in range(6):
        c((-0.64 + i * 0.075, 1.1, z + 0.02), (-0.64 + i * 0.075, 1.24 - 0.015 * (i % 3), z + 0.02), 0.013, ("steel", "brass", "gun")[i % 3], n=10)
    # the screen with the picture of a weapon
    b((0.47, 1.36, -0.285), (0.22, 0.16, 0.03), "gun", 0.01)
    b((0.47, 1.365, -0.252), (0.195, 0.13, 0.003), "dark", 0.0)
    for at, half in (((0.43, 1.38), (0.09, 0.009)), ((0.56, 1.37), (0.05, 0.02)), ((0.5, 1.34), (0.014, 0.022)), ((0.36, 1.38), (0.02, 0.004)),
                     ((0.47, 1.45), (0.16, 0.003)), ((0.4, 1.28), (0.08, 0.004)), ((0.36, 1.265), (0.04, 0.004)), ((0.6, 1.28), (0.03, 0.012))):
        b((*at, -0.248), (*half, 0.0015), "amber", 0.0)
    c((0.3, 1.215, -0.255), (0.3, 1.215, -0.245), 0.007, "green", n=8)
    k.tube([(0.47, 1.2, -0.3), (0.5, 1.05, -0.28), (0.6, 0.95, -0.3), (0.62, 0.86, -0.28)], 0.009, "rubber", n=6)
    # the vice on the corner
    v = 0.56
    c((v, 0.86, 0.16), (v, 0.885, 0.16), 0.075, "gun", n=16)
    b((v, 0.925, 0.13), (0.045, 0.045, 0.07), "teal", 0.01)
    b((v, 0.975, 0.12), (0.075, 0.032, 0.022), "teal", 0.008)
    b((v, 0.975, 0.21), (0.075, 0.032, 0.02), "teal", 0.008)
    for q in (0.144, 0.188):
        b((v, 0.99, q), (0.072, 0.016, 0.003), "steel", 0.001)
    c((v, 0.935, 0.19), (v, 0.935, 0.31), 0.014, "steel", n=10)
    c((v - 0.08, 0.935, 0.3), (v + 0.08, 0.935, 0.3), 0.007, "steel", n=8)
    c((v, 0.995, 0.02), (v, 0.995, 0.36), 0.013, "gun", n=12)  # a barrel held in it
    # what lies about: a mat with a pistol in pieces, cartridges, a can of oil
    b((-0.1, 0.8625, 0.1), (0.3, 0.003, 0.18), "rubber", 0.001)
    b((-0.18, 0.88, 0.06), (0.1, 0.014, 0.017), "gun", 0.004, turned=(0, 12, 0))
    b((-0.13, 0.876, 0.15), (0.075, 0.01, 0.015), "dark", 0.003, turned=(0, -20, 0))
    b((-0.02, 0.876, 0.19), (0.018, 0.011, 0.055), "rubber", 0.004, turned=(0, 30, 0))
    c((0.02, 0.873, 0.04), (0.12, 0.873, 0.02), 0.008, "steel", n=8)
    for i in range(5):
        c((0.08 + i * 0.026, 0.866, 0.13 + 0.01 * (i % 2)), (0.08 + i * 0.026, 0.9, 0.13 + 0.01 * (i % 2)), 0.008, "brass", n=8)
        c((0.08 + i * 0.026, 0.9, 0.13 + 0.01 * (i % 2)), (0.08 + i * 0.026, 0.915, 0.13 + 0.01 * (i % 2)), 0.007, "copper", 0.001, n=8)
    c((0.25, 0.86, -0.18), (0.25, 0.97, -0.18), 0.036, "yellow", n=14)
    c((0.25, 0.97, -0.18), (0.25, 1.0, -0.18), 0.036, "yellow", 0.01, n=14)
    k.tube([(0.25, 1.0, -0.18), (0.255, 1.04, -0.175), (0.31, 1.08, -0.15)], 0.004, "steel", n=4)
    # the lamp on a bent arm
    c((-0.62, 0.86, -0.18), (-0.62, 0.885, -0.18), 0.06, "gun", n=16)
    c((-0.62, 0.88, -0.18), (-0.68, 1.08, -0.16), 0.01, "steel", n=8)
    c((-0.68, 1.08, -0.16), (-0.5, 1.26, -0.05), 0.01, "steel", n=8)
    c((-0.68, 1.06, -0.16), (-0.68, 1.1, -0.16), 0.018, "gun", n=10)
    c((-0.5, 1.28, -0.05), (-0.46, 1.2, -0.02), 0.03, "red", 0.085, n=18)
    c((-0.468, 1.206, -0.026), (-0.457, 1.194, -0.018), 0.074, "amber", n=18)


# ---------- the dead ----------

def head(k, war, eyes_open=False):
    """Round 0, the face looks along z."""
    k.grown([((0, 0.022, -0.012), (0, 0.03, 0.0), 0.083, 0.08), ((0, -0.03, 0.022), (0, -0.062, 0.05), 0.058, 0.034), ((0, 0.022, 0.06), (0, 0.022, 0.062), 0.034, 0.034),
             ((-0.03, 0.036, 0.074), (0.03, 0.036, 0.074), 0.0125, 0.0125), ((0, 0.026, 0.084), (0, -0.012, 0.102), 0.009, 0.0145), ((-0.012, -0.013, 0.092), (0.012, -0.013, 0.092), 0.0095, 0.0095),
             ((-0.04, -0.012, 0.066), (-0.036, -0.02, 0.068), 0.017, 0.016), ((0.04, -0.012, 0.066), (0.036, -0.02, 0.068), 0.017, 0.016),
             ((-0.017, -0.05, 0.079), (0.017, -0.05, 0.079), 0.0095, 0.0095), ((-0.014, -0.064, 0.078), (0.014, -0.064, 0.078), 0.0085, 0.0085),
             ((-0.083, 0.012, -0.004), (-0.088, -0.012, 0.0), 0.016, 0.01), ((0.083, 0.012, -0.004), (0.088, -0.012, 0.0), 0.016, 0.01)], "skin", voxel=0.005, faces=1300, soft=2)
    for x in (-0.031, 0.031):
        k.box((x, 0.017, 0.0835), (0.0125, 0.0055 if eyes_open else 0.0022, 0.004), "sheet" if eyes_open else "hair", 0.002)
        if eyes_open:
            k.box((x, 0.017, 0.087), (0.0045, 0.005, 0.0016), "dark", 0.001)
        k.box((x, 0.041, 0.0855), (0.0165, 0.0035, 0.004), "hair", 0.002, turned=(0, 0, -8 if x < 0 else 8))
    k.box((0, -0.057, 0.086), (0.0145, 0.002, 0.003), "dark", 0.001)
    if war:
        first = len(k.parts)
        k.lathe((0, 0, 0), [(0.028, 0.098), (0.022, 0.114), (0.03, 0.118), (0.06, 0.114), (0.095, 0.094), (0.118, 0.064), (0.13, 0.026), (0.131, 0.001), (0.119, 0.001), (0.119, 0.026), (0.106, 0.06), (0.085, 0.086), (0.055, 0.1), (0.028, 0.098)], "drab", n=28)
        k.lathe((0, 0, 0), [(0.04, 0.1165), (0.04, 0.1195), (0.056, 0.1175), (0.056, 0.1145), (0.04, 0.1165)], "cloth", n=28)
        k.put(first, ((1, 0, 0), (0, 1, 0), (0, 0, 1.12)), (0, 0, -0.008))
        k.box((0, 0.086, 0.106), (0.02, 0.016, 0.01), "gun", 0.004, turned=(-22, 0, 0))
        for x in (-1, 1):
            k.box((x * 0.121, 0.052, -0.01), (0.005, 0.012, 0.036), "gun", 0.003)
            k.tube([(x * 0.106, 0.03, 0.01), (x * 0.09, -0.03, 0.035), (x * 0.045, -0.088, 0.052), (0, -0.099, 0.056)], 0.005, "dark", n=4)
    else:
        k.grown([((0, 0.05, -0.03), (0, 0.056, 0.012), 0.082, 0.07), ((-0.05, 0.03, -0.03), (0.05, 0.03, -0.03), 0.052, 0.052), ((-0.04, 0.088, 0.045), (0.045, 0.08, 0.05), 0.024, 0.018)], "hair", voxel=0.008, faces=500, soft=1, ripple=0.006)
        for x in (-0.032, 0.032):
            k.lathe((x, 0.016, 0), [(0.0945, 0.0165), (0.0945, 0.0195), (0.0975, 0.0195), (0.0975, 0.0165), (0.0945, 0.0165)], "steel", n=14, axis="z")
            k.cyl((x * 1.6, 0.02, 0.094), (x * 2.7, 0.02, 0.0), 0.0022, "steel", n=5)
        k.cyl((-0.014, 0.02, 0.097), (0.014, 0.02, 0.097), 0.0022, "steel", n=5)


def hand(k, wrist, way, flat, mat):
    """Half closed, the back of it along `flat`."""
    way, flat = V(way).normalized(), V(flat)
    flat = (flat - way * flat.dot(way)).normalized()
    side, w = way.cross(flat), V(wrist)
    limbs = [(w - way * 0.012, w + way * 0.03, 0.03, 0.032), (w + way * 0.03 - side * 0.018, w + way * 0.07 - side * 0.022, 0.023, 0.018), (w + way * 0.03 + side * 0.018, w + way * 0.07 + side * 0.022, 0.023, 0.018)]
    for i, long in enumerate((0.062, 0.072, 0.068, 0.054)):
        a = w + way * 0.078 + side * (i - 1.5) * 0.0195
        b = a + way * long * 0.55 - flat * 0.006
        limbs += [(a, b, 0.0115, 0.0105), (b, b + way * long * 0.4 - flat * 0.022, 0.0105, 0.0085)]
    a = w + way * 0.02 + side * 0.03
    limbs += [(a, a + way * 0.032 + side * 0.022 - flat * 0.006, 0.014, 0.012), (a + way * 0.032 + side * 0.022 - flat * 0.006, a + way * 0.062 + side * 0.026 - flat * 0.012, 0.012, 0.009)]
    k.grown(limbs, mat, voxel=0.006, faces=500, soft=2)


def person(k, kit, at, front, head_to=None, legless=False, eyes_open=False, wound=None):
    """Somebody who does not get up again. `at`: where the joints are; `front`: which way the chest looks. `kit`: "soldier" or "doctor".
    `wound`: (place, radius, which way, ribs)."""
    v = {n: V(p) for n, p in at.items()}
    war = kit == "soldier"
    front = V(front).normalized()
    spine = (v["chest"] - v["hips"]).normalized()
    side = spine.cross(front).normalized()
    front = side.cross(spine)
    long = (v["chest"] - v["hips"]).length
    to = lambda x, y, z: v["hips"] + side * x + spine * y + front * z  # noqa: E731
    coat = "cloth" if war else "coat"
    if wound:
        p, r, way, ribs = V(wound[0]), wound[1], V(wound[2]).normalized(), wound[3]
        for m in (coat, "drab", "teal"):
            STAINS[m] = [(tuple(p), r * 2.3), (tuple(p + spine * -0.14 + side * 0.05), r * 1.4)] + ([(tuple(v["footL"]), 0.1), (tuple(v["elbowR"]), 0.09)] if m == coat else [])
        STAINS["skin"] = [(tuple(v["head"] + front * 0.02 + side * 0.06), 0.06), (tuple(v["neck"]), 0.05)]
    # what he wears: one body of cloth
    joints = {q: v["chest"] + side * (0.175 if q == "L" else -0.175) + spine * 0.055 for q in "LR"}
    limbs = [(to(-0.07, 0.0, 0.0), to(0.07, 0.0, 0.0), 0.095, 0.095), (to(0, 0.03, 0), to(0, long * 0.55, 0), 0.112, 0.12), (to(-0.055, long * 0.95, 0), to(0.055, long * 0.95, 0), 0.118, 0.118),
             (joints["L"], joints["R"], 0.066, 0.066), (to(0, long + 0.08, 0), v["neck"], 0.075, 0.058)]
    for q in "LR":
        limbs += [(joints[q], v["elbow" + q], 0.064, 0.05), (v["elbow" + q], v["hand" + q], 0.051, 0.039)]
    legs = [] if legless else [q for n in "LR" for hip in (v["hips"] + side * (0.082 if n == "L" else -0.082),) for q in ((hip, v["knee" + n], 0.088, 0.063), (v["knee" + n], v["foot" + n], 0.062, 0.05))]
    k.grown(limbs + (legs if war else []), coat, voxel=0.013, faces=4200 if war else 3000, soft=3, ripple=0.012)
    if legs and not war:
        k.grown(legs, "dark", voxel=0.013, faces=1500, soft=3, ripple=0.012)
    first = len(k.parts)
    if war:
        for z in (1, -1):  # plates of the vest, their straps, the pouches
            k.box((0, long * 0.95, z * 0.118), (0.138, 0.145, 0.024), "drab", 0.018, steps=2)
            k.box((0, long * 0.95 + 0.06, z * 0.144), (0.1, 0.012, 0.004), "olive", 0.002)
            k.box((0, long * 0.95 + 0.025, z * 0.144), (0.1, 0.012, 0.004), "olive", 0.002)
        for x in (-0.1, 0.1):
            k.tube([(x, long * 0.95 + 0.12, 0.125), (x, long + 0.13, 0.04), (x, long + 0.13, -0.04), (x, long * 0.95 + 0.12, -0.125)], 0.017, "drab", n=6)
            k.box((x * 1.42, long * 0.8, 0), (0.012, 0.03, 0.1), "olive", 0.006)
        for i, x in enumerate((-0.094, 0.0, 0.094)):
            k.box((x, long * 0.95 - 0.09, 0.152), (0.038, 0.052, 0.022), "olive", 0.01)
            k.box((x, long * 0.95 - 0.055, 0.17), (0.034, 0.018, 0.008), "drab", 0.004)
            k.box((x, long * 0.95 - 0.066, 0.18), (0.007, 0.007, 0.003), "brass", 0.002)
        k.box((-0.085, long * 0.95 + 0.07, 0.15), (0.026, 0.042, 0.014), "gun", 0.006)  # the radio
        k.cyl((-0.1, long * 0.95 + 0.1, 0.15), (-0.1, long * 0.95 + 0.2, 0.145), 0.004, "dark", n=6)
        k.box((0.075, long * 0.95 + 0.075, 0.147), (0.034, 0.018, 0.004), "stencil", 0.001)
        k.lathe((0, 0, 0), [(0.012, 0.128), (0.012, 0.142), (0.056, 0.142), (0.056, 0.128), (0.012, 0.128)], "rubber", 0.004, n=24)
        k.box((0, 0.034, 0.142), (0.032, 0.026, 0.006), "brass", 0.004)
        k.box((-0.15, -0.03, 0.02), (0.026, 0.075, 0.042), "rubber", 0.012)  # a holster
        for x, h in ((0.13, 0.03), (0.1, 0.03)):
            k.box((x, h - 0.03, -0.1), (0.032, 0.042, 0.03), "olive", 0.01)
    else:
        k.box((0, long * 0.96, 0.122), (0.042, 0.125, 0.012), "teal", 0.01)
        k.loft([[(x * w, y, 0.137 + z) for x, z in ((-1, 0), (1, 0), (1, 0.005), (-1, 0.005))] for y, w in ((long + 0.09, 0.014), (long + 0.07, 0.009), (long * 0.7, 0.021), (long * 0.64, 0.003))], "red", 0.0)
        for x in (-1, 1):  # lapels, a pocket with pens, the badge
            k.box((x * 0.06, long + 0.0, 0.126), (0.022, 0.105, 0.008), "coat", 0.004, turned=(0, 0, x * -13))
        k.box((0.1, long * 0.92, 0.118), (0.034, 0.036, 0.006), "coat", 0.003, turned=(0, 22, 0))
        for i, m in enumerate(("red", "gun", "brass")):
            k.cyl((0.088 + i * 0.013, long * 0.92 + 0.01, 0.13 - i * 0.004), (0.088 + i * 0.013, long * 0.92 + 0.054, 0.13 - i * 0.004), 0.004, m, n=6)
        k.box((-0.09, long * 0.9, 0.126), (0.028, 0.019, 0.003), "stencil", 0.001, turned=(0, -20, 0))
    k.put(first, (side, spine, front), v["hips"])
    if not war and not legless:  # the tails of the coat
        for x in (-1, 1):
            a = to(x * 0.09, -0.02, 0.0)
            knee = v["kneeL" if x > 0 else "kneeR"]
            k.grown([(a, a.lerp(knee, 0.4) + side * x * 0.03 - front * 0.02, 0.1, 0.085)], "coat", voxel=0.014, faces=500, soft=2, ripple=0.018)
    # the head
    look = V(head_to) if head_to else front
    look.normalize()
    up = v["head"] - v["neck"]
    up = (up - look * up.dot(look)).normalized()
    k.grown([(v["neck"] - spine * 0.03, v["head"] - up * 0.04, 0.05, 0.047)], "skin", voxel=0.008, faces=200, soft=1)
    first = len(k.parts)
    head(k, war, eyes_open)
    k.put(first, (up.cross(look), up, look), v["head"])
    for q in "LR":
        way = (v["hand" + q] - v["elbow" + q]).normalized()
        back = front if abs(way.dot(front)) < 0.8 else spine
        hand(k, v["hand" + q] + way * 0.015, way, back, "rubber" if war else "skin")
        first = len(k.parts)
        k.lathe((0, 0, 0), [(-0.016, 0.034), (-0.016, 0.044), (0.014, 0.043), (0.014, 0.034), (-0.016, 0.034)], "drab" if war else "coat", n=12)
        x = way.orthogonal().normalized()
        k.put(first, (x, way, x.cross(way)), v["hand" + q])
        if legless:
            continue
        foot, toe = v["foot" + q], v["toe" + q]
        way = (toe - foot).normalized()
        shin = (v["knee" + q] - foot).normalized()
        up = (shin - way * shin.dot(way))
        up = up.normalized() if up.length > 0.2 else front
        first = len(k.parts)
        k.grown([((0, 0.0, -0.045), (0, -0.005, 0.03), 0.047, 0.045), ((0, -0.01, 0.03), (0, -0.018, 0.115), 0.043, 0.036)] + ([((0, 0.02, -0.03), (0, 0.12, -0.03), 0.05, 0.055)] if war and abs(shin.dot(up)) > 0.7 else []), "dark", voxel=0.01, faces=500, soft=2)
        k.loft([[(x * w, y, z) for x, y in ((-1, -0.062), (1, -0.062), (1, -0.044), (-1, -0.044))] for z, w in ((-0.095, 0.03), (-0.075, 0.042), (0.0, 0.037), (0.09, 0.046), (0.135, 0.036), (0.155, 0.018))], "rubber", 0.003)
        if war:
            for i in range(4):
                k.cyl((-0.02, 0.036 - i * 0.006, 0.026 + i * 0.018), (0.02, 0.036 - i * 0.006, 0.026 + i * 0.018), 0.0035, "stencil", n=5)
        k.put(first, (up.cross(way), up, way), foot)
        if war:
            thigh, shin = (v["knee" + q] - v["hips"]).normalized(), (foot - v["knee" + q]).normalized()
            out = (thigh - shin)
            out = out.normalized() if out.length > 0.25 else front
            along = (shin + thigh)
            along = (along - out * along.dot(out)).normalized()
            first = len(k.parts)
            k.box((0, 0, 0.054), (0.047, 0.06, 0.013), "gun", 0.012, steps=2)
            k.box((0, 0.012, 0.069), (0.03, 0.028, 0.004), "dark", 0.003)
            for y in (-0.036, 0.036):
                k.lathe((0, y, 0), [(-0.009, 0.062), (-0.009, 0.0665), (0.009, 0.0665), (0.009, 0.062), (-0.009, 0.062)], "dark", n=16)
            k.put(first, (along.cross(out), along, out), v["knee" + q])
    if wound:
        p, r, way, ribs = V(wound[0]), wound[1], V(wound[2]).normalized(), wound[3]
        x = side
        y = way.cross(x).normalized()
        k.grown([(p + x * math.cos(a) * r * 0.62 + y * math.sin(a) * r * 0.62, p + x * math.cos(a + 0.7) * r * 0.55 + y * math.sin(a + 0.7) * r * 0.55, r * 0.34, r * 0.28) for a in (i * 1.05 for i in range(6))]
                + [(p - way * r * 0.35, p - way * r * 0.3, r * 0.6, r * 0.5)], "meat", voxel=0.008, faces=600, soft=1, ripple=0.01)
        for i in range(3 if ribs else 0):
            q = p + way * r * 0.38 + y * (i - 1) * r * 0.5
            k.grown([(q - x * r * 0.8 - way * r * 0.2, q - x * r * 0.15 + way * r * 0.12, 0.0095, 0.01), (q + x * r * 0.95 - way * r * 0.2, q + x * r * (0.3 - 0.1 * i) + way * r * 0.1, 0.0095, 0.007)], "bone", voxel=0.005, faces=140, soft=1)


def remains(k):
    """What a shot leaves of the dead."""
    STAINS["cloth"] = STAINS["coat"] = [((0, 0.05, 0), 0.6)]
    lumps = []
    for i in range(15):
        a, r = i * 2.4, 0.08 + 0.03 * i
        p = V((math.cos(a) * r, 0.022, math.sin(a) * r * 0.9))
        lumps.append((p, p + V((math.cos(a * 1.7) * 0.06, 0.008, math.sin(a * 1.7) * 0.06)), 0.058 - 0.0022 * i, 0.034 - 0.0012 * i))
    k.grown(lumps, "meat", voxel=0.012, faces=2200, soft=1, ripple=0.014)
    for i in range(7):
        a = i * 1.9
        p, q = V((math.cos(a) * 0.1, 0.06, math.sin(a) * 0.14)), V((math.cos(a + 0.5) * 0.32, 0.075, math.sin(a + 0.5) * 0.34))
        k.grown([(p, q, 0.011, 0.01), (q, q + V((0.012, 0, 0.01)), 0.018, 0.015)], "bone", voxel=0.007, faces=160, soft=1)
    for a in (0.6, 3.4, 5.0):
        p = V((math.cos(a) * 0.36, 0.03, math.sin(a) * 0.36))
        k.grown([(p, p + V((0.09, 0.012, 0.05)), 0.042, 0.03), (p, p + V((-0.04, 0.0, 0.08)), 0.036, 0.022)], "cloth", voxel=0.011, faces=300, soft=1, ripple=0.018)


def on_back(k, kit):
    person(k, kit, {"hips": (0, 0.115, 0.05), "chest": (0.02, 0.145, -0.37), "neck": (0.03, 0.13, -0.58), "head": (0.06, 0.12, -0.71),
                    "elbowL": (0.46, 0.06, -0.3), "handL": (0.6, 0.05, -0.54), "elbowR": (-0.35, 0.075, -0.22), "handR": (-0.14, 0.27, -0.1),
                    "kneeL": (0.2, 0.09, 0.46), "footL": (0.24, 0.07, 0.86), "toeL": (0.31, 0.15, 0.94), "kneeR": (-0.2, 0.36, 0.34), "footR": (-0.24, 0.07, 0.6), "toeR": (-0.27, 0.05, 0.72)},
           (0, 1, 0), (0.5, 1, 0.1), wound=((0.0, 0.235, -0.12), 0.09, (0, 1, 0), True))


def on_face(k, kit):
    person(k, kit, {"hips": (0, 0.115, 0.1), "chest": (-0.02, 0.135, -0.32), "neck": (-0.02, 0.11, -0.54), "head": (0.02, 0.1, -0.67),
                    "elbowL": (-0.32, 0.06, -0.68), "handL": (-0.26, 0.05, -0.98), "elbowR": (0.4, 0.06, -0.16), "handR": (0.42, 0.05, 0.14),
                    "kneeL": (-0.14, 0.075, 0.5), "footL": (-0.12, 0.07, 0.9), "toeL": (-0.16, 0.05, 1.02), "kneeR": (0.34, 0.08, 0.38), "footR": (0.22, 0.07, 0.74), "toeR": (0.28, 0.05, 0.86)},
           (0, -1, 0), (0.9, -0.35, -0.2), wound=((0.02, 0.225, -0.05), 0.075, (0, 1, 0), False))
    for x, z in ((0.07, -0.24), (-0.09, -0.3)):
        k.grown([((x - 0.02, 0.29 if kit == "soldier" else 0.25, z), (x + 0.02, 0.29 if kit == "soldier" else 0.25, z + 0.01), 0.026, 0.022)], "meat", voxel=0.007, faces=160, soft=1, ripple=0.008)


def sitting(k, kit, alive=False):
    """Against a wall, which is behind."""
    face, look = ((0.0, 0.84, -0.03), (0.15, 0.1, 1)) if alive else ((0.05, 0.79, 0.04), (0.3, -0.8, 1))
    person(k, kit, {"hips": (0, 0.13, 0.02), "chest": (0.01, 0.52, -0.1), "neck": (0.02, 0.71, -0.09), "head": face,
                    "elbowL": (0.33, 0.33, -0.04), "handL": (0.42, 0.07, 0.12), "elbowR": (-0.28, 0.33, 0.06), "handR": (-0.06, 0.3, 0.17),
                    "kneeL": (0.18, 0.36, 0.36), "footL": (0.2, 0.07, 0.62), "toeL": (0.23, 0.05, 0.75), "kneeR": (-0.17, 0.11, 0.48), "footR": (-0.24, 0.07, 0.9), "toeR": (-0.3, 0.17, 0.94)},
           (0, 0.12, 1), look, eyes_open=alive, wound=((-0.02, 0.32, 0.075), 0.07, (0, 0.2, 1), not alive))
    if not alive and kit == "soldier":  # the last magazine lies beside
        k.box((0.5, 0.022, 0.26), (0.03, 0.02, 0.08), "gun", 0.006, turned=(0, 25, 0))
        for i in range(4):
            k.cyl((0.4 + 0.05 * i, 0.012, 0.36 + 0.04 * (i % 2)), (0.43 + 0.05 * i, 0.012, 0.38 + 0.05 * (i % 2)), 0.009, "brass", n=8)


def torn_half(k, kit):
    """Pulled out from under his own legs."""
    person(k, kit, {"hips": (0, 0.1, 0.1), "chest": (0, 0.135, -0.28), "neck": (0, 0.12, -0.5), "head": (0.02, 0.12, -0.63),
                    "elbowL": (-0.32, 0.06, -0.56), "handL": (-0.2, 0.05, -0.86), "elbowR": (0.36, 0.06, -0.44), "handR": (0.4, 0.05, -0.74),
                    "kneeL": (0, 0, 0.3), "footL": (0, 0, 0.3), "toeL": (0, 0, 0.31), "kneeR": (0, 0, 0.3), "footR": (0, 0, 0.3), "toeR": (0, 0, 0.31)},
           (0, -1, 0), (0.3, 0.2, -1), legless=True, wound=((0, 0.09, 0.17), 0.12, (0, 0.2, 1), False))
    for i in range(5):
        p = V((math.sin(i * 1.7) * 0.03, 0.085, 0.22 + i * 0.048))
        k.grown([(p - V((0, 0, 0.014)), p + V((0, 0, 0.014)), 0.02, 0.02), (p - V((0.03, 0, 0)), p + V((0.03, 0, 0)), 0.008, 0.008)], "bone", voxel=0.006, faces=140, soft=1)
    for j, x in enumerate((-0.09, 0.02, 0.1)):
        k.tube([(x + 0.06 * math.sin(i * 1.3 + j), 0.03 + 0.012 * (i % 2), 0.2 + i * 0.1) for i in range(5)], 0.023, "meat", n=8, smooth=5)


def nailed(k, kit):
    """On a wall, the arms spread. The wall is behind."""
    person(k, kit, {"hips": (0, 1.12, -0.02), "chest": (0, 1.54, -0.03), "neck": (0.0, 1.75, 0.0), "head": (0.05, 1.82, 0.08),
                    "elbowL": (0.45, 1.78, -0.08), "handL": (0.72, 1.98, -0.1), "elbowR": (-0.45, 1.76, -0.08), "handR": (-0.73, 1.94, -0.1),
                    "kneeL": (0.1, 0.72, 0.04), "footL": (0.05, 0.36, -0.04), "toeL": (0.06, 0.24, 0.03), "kneeR": (-0.08, 0.7, 0.05), "footR": (-0.03, 0.34, -0.02), "toeR": (-0.04, 0.22, 0.05)},
           (0, 0, 1), (0.25, -0.9, 0.8), wound=((0, 1.3, 0.085), 0.09, (0, 0, 1), False))
    for x, y in ((0.77, 2.02), (-0.78, 1.98)):
        k.cyl((x, y, -0.15), (x, y, 0.0), 0.012, "rust", n=8)
        k.cyl((x, y, -0.006), (x, y, 0.006), 0.026, "rust", n=8)
    for x, y, long in ((0.0, 1.22, 0.4), (0.05, 1.25, 0.24), (-0.05, 1.24, 0.3)):
        k.tube([(x, y, 0.12), (x * 1.2 + 0.015, y - long * 0.5, 0.135), (x * 1.5, y - long, 0.1)], 0.018, "meat", n=8, smooth=5)


def body_bag(k):
    first = k.grown([((0, 0.1, -0.74), (0, 0.13, -0.6), 0.1, 0.12), ((-0.06, 0.12, -0.38), (0.06, 0.12, -0.38), 0.15, 0.15), ((0, 0.12, -0.3), (0, 0.11, 0.1), 0.17, 0.15),
                     ((-0.05, 0.1, 0.1), (-0.06, 0.1, 0.7), 0.12, 0.085), ((0.05, 0.1, 0.1), (0.06, 0.1, 0.7), 0.12, 0.085), ((-0.05, 0.1, 0.78), (0.05, 0.1, 0.78), 0.1, 0.1)], "rubber", voxel=0.014, faces=3400, soft=5, ripple=0.02)
    del first
    top = [(0.0, 0.232, -0.7), (0.004, 0.262, -0.55), (0.0, 0.285, -0.38), (0.0, 0.298, -0.2), (0.0, 0.272, 0.05), (0.0, 0.23, 0.3), (0.0, 0.205, 0.55), (0.0, 0.212, 0.74)]
    k.tube(top, 0.009, "brass", n=8, smooth=4)
    k.box((0.0, 0.258, 0.12), (0.012, 0.008, 0.022), "steel", 0.003)
    for z, r in ((-0.5, 0.165), (0.0, 0.187), (0.55, 0.16)):  # straps with their buckles
        k.lathe((0, 0.108, z), [(-0.022, r), (-0.022, r + 0.007), (0.022, r + 0.007), (0.022, r), (-0.022, r)], "olive", n=24, axis="z")
        k.box((0.07, 0.108 + r * 0.93, z), (0.022, 0.005, 0.03), "steel", 0.003, turned=(0, 0, -22))
    k.box((0.075, 0.3, -0.31), (0.05, 0.003, 0.034), "stencil", 0.001, turned=(0, 8, -22))
    k.words("X-7", (0.077, 0.3045, -0.31), 0.034, "red", face=(0.37, 0.93, 0))


THINGS = {  # the frames: what to build with which word
    "medkit": [(medkit, True)], "medkit_small": [(medkit, False)], "shells": [(shells,)], "bullets": [(bullets,)],
    "barrel": [(barrel, False), (barrel, True)], "gurney": [(gurney, True), (gurney, False)], "bench": [(bench,)],
    "soldier_back": [(on_back, "soldier"), (remains,)], "doctor_back": [(on_back, "doctor"), (remains,)],
    "soldier_face": [(on_face, "soldier"), (remains,)], "doctor_face": [(on_face, "doctor"), (remains,)], "soldier_sits": [(sitting, "soldier"), (remains,)], "doctor_sits": [(sitting, "doctor"), (remains,)],
    "soldier_half": [(torn_half, "soldier"), (remains,)], "doctor_nailed": [(nailed, "doctor"), (remains,)], "body_bag": [(body_bag,), (remains,)],
    "doctor_dying": [(sitting, "doctor", True), (sitting, "doctor")], "soldier_dying": [(sitting, "soldier", True), (sitting, "soldier")],
}
THINGS.update(GOODS | PLACES | MORE)

import ride  # noqa: E402  it needs person()

THINGS.update(ride.PLACES)
