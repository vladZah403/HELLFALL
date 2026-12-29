"""The things of the game, part by part (inside Blender): see kit.py and tools/make_models.py."""
import math

from goods import GOODS
import crew
import scientist
import trooper
from kit import STAINS
from mathutils import Matrix
from mathutils import Vector as V
from agony import PLACES as AGONY
from church import PLACES as CHURCH
from more import PLACES as MORE
from dead import PLACES as DEAD
from dispatcher import PLACES as DISPATCHER
from radioroom import PLACES as RADIOROOM
from field import PLACES as FIELD
from choir import PLACES as CHOIR
from fort import PLACES as FORT
from foundry import PLACES as FOUNDRY
from gehenna import PLACES as GEHENNA
from icemine import PLACES as ICEMINE
from inferno import PLACES as INFERNO
from living import PLACES as LIVING
from sound import PLACES as SOUND
from labwork import PLACES as LABWORK
from pit import PLACES as PIT
from rites import PLACES as RITES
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

def face(k, eyes_open=False):
    """Round 0, it looks along z."""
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


def head(k, war, eyes_open=False):
    """Round 0, the face looks along z."""
    face(k, eyes_open)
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


def ground(k, first=0):
    """The parts from `first` on come to lie on the floor."""
    low = min((o.matrix_world @ c.co).y for o in k.parts[first:] for c in o.data.vertices)
    for o in k.parts[first:]:
        o.data.transform(Matrix.Translation((0, 0.004 - low, 0)))


def person(k, kit, at, front, head_to=None, eyes_open=False, wound=None, lost=None, lies=True, more=()):
    """Somebody who does not get up again. `at`: where the joints are; `front`: which way the chest looks. `kit`: "soldier" or "doctor"."""
    if kit in crew.ROLES:
        crew.fallen(k, kit, at, front, head_to, lost, eyes_open, wound, more)
    else:
        (trooper if kit == "soldier" else scientist).fallen(k, at, front, head_to, lost, eyes_open, wound, more)
    if lies:
        ground(k)


def part(k, kit, what, *where):
    """What was torn off, on the floor."""
    first = len(k.parts)
    if kit in crew.ROLES:
        crew.limb(k, kit, what, *where)
    else:
        (trooper if kit == "soldier" else scientist).limb(k, what, *where)
    ground(k, first)


def rolled(k, at, up, look):
    """A head."""
    first = len(k.parts)
    trooper.rolled(k, at, up, look)
    ground(k, first)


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
    war = kit == "soldier"
    person(k, kit, {"hips": (0, 0.17, 0.05), "chest": (0.02, 0.19, -0.35), "neck": (0.03, 0.17, -0.57), "head": (0.06, 0.15, -0.71),
                    "elbowL": (0.5, 0.09, -0.32), "handL": (0.64, 0.06, -0.56), "elbowR": (-0.4, 0.1, -0.22), "handR": (-0.15, 0.33, -0.08),
                    "kneeL": (0.2, 0.12, 0.48), "footL": (0.24, 0.09, 0.9), "toeL": (0.31, 0.2, 0.96), "kneeR": (-0.2, 0.4, 0.36), "footR": (-0.24, 0.1, 0.64), "toeR": (-0.28, 0.07, 0.76)},
           (0, 1, 0), (0.5, 1, 0.1), wound=((0.0, 0.33 if war else 0.31, -0.12), 0.1, (0, 1, 0)), lost={"L": "fore"} if war else {"l": "foot"}, more=[((0.68, 0.08, -0.1), 0.15)] if war else [])
    if war:
        part(k, kit, "arm", (0.66, 0.08, -0.12), (0.84, 0.06, 0.1))


def on_face(k, kit):
    war = kit == "soldier"
    person(k, kit, {"hips": (0, 0.17, 0.1), "chest": (-0.02, 0.18, -0.3), "neck": (-0.02, 0.15, -0.52), "head": (0.02, 0.13, -0.66),
                    "elbowL": (-0.36, 0.08, -0.62), "handL": (-0.28, 0.06, -0.9), "elbowR": (0.44, 0.08, -0.14), "handR": (0.46, 0.06, 0.16),
                    "kneeL": (-0.15, 0.11, 0.52), "footL": (-0.13, 0.09, 0.93), "toeL": (-0.18, 0.06, 1.05), "kneeR": (0.34, 0.11, 0.4), "footR": (0.24, 0.09, 0.78), "toeR": (0.3, 0.06, 0.9)},
           (0, -1, 0), (0.9, -0.35, -0.2), wound=None if war else ((0.02, 0.31, -0.05), 0.085, (0, 1, 0)), lost={"r": "shin"} if war else {"R": "fore"}, more=[((0.64, 0.1, 0.66), 0.19)] if war else [((0.62, 0.07, 0.12), 0.14)])
    if war:
        part(k, kit, "leg", (0.62, 0.1, 0.62), (0.78, 0.09, 0.98), (0.88, 0.09, 1.06))
    else:
        part(k, kit, "arm", (0.62, 0.07, 0.12), (0.7, 0.06, 0.38))


def sitting(k, kit, alive=False):
    """Against a wall, which is behind."""
    war = kit == "soldier"
    face, look = ((0.0, 0.9, -0.01), (0.15, 0.1, 1)) if alive else ((0.05, 0.86, 0.06), (0.3, -0.8, 1))
    lost = {"l": "shin"} if war and alive else {"L": "arm"} if war else {"R": "hand"} if alive else {}
    person(k, kit, {"hips": (0, 0.18, 0.04), "chest": (0.01, 0.58, -0.05), "neck": (0.02, 0.78, -0.04), "head": face,
                    "elbowL": (0.38, 0.36, 0.0), "handL": (0.46, 0.08, 0.16), "elbowR": (-0.34, 0.36, 0.1), "handR": (-0.08, 0.34, 0.24),
                    "kneeL": (0.2, 0.42, 0.4), "footL": (0.22, 0.09, 0.68), "toeL": (0.26, 0.09, 0.81), "kneeR": (-0.18, 0.15, 0.52), "footR": (-0.26, 0.09, 0.94), "toeR": (-0.32, 0.21, 0.98)},
           (0, 0.12, 1), look, eyes_open=alive, wound=((-0.02, 0.36, 0.2 if war else 0.17), 0.08, (0, 0.2, 1)), lost=lost,
           more=[((0.44, 0.08, 0.32), 0.15)] if lost.get("L") else [((0.53, 0.1, 0.65), 0.18)] if lost.get("l") else [])
    if lost.get("L"):
        part(k, kit, "arm", (0.42, 0.08, 0.3), (0.58, 0.06, 0.52))
    if lost.get("l"):
        part(k, kit, "leg", (0.5, 0.1, 0.62), (0.76, 0.09, 0.9), (0.88, 0.09, 0.92))
    if not alive and war:  # the last magazine lies beside
        k.box((-0.5, 0.022, 0.26), (0.03, 0.02, 0.08), "black", 0.006, turned=(0, 25, 0))
        for i in range(4):
            k.cyl((-0.4 - 0.05 * i, 0.012, 0.36 + 0.04 * (i % 2)), (-0.43 - 0.05 * i, 0.012, 0.38 + 0.05 * (i % 2)), 0.009, "brassy", n=8)
    elif not war:
        scientist.tablet(k, (0.56, 0.012, 0.42), 32)  # still on


def crew_sits(k, who):
    """Against a wall, which is behind; each in his own way."""
    slump = {"worker": (0.05, 1), "foreman": (-0.07, -1), "guard": (0.03, -1), "medic": (-0.05, 1), "hazmat": (0.06, -1), "welder": (0.0, 1)}[who]
    x, s = slump
    at = {"hips": (0, 0.18, 0.06), "chest": (x * 0.6, 0.58, -0.02), "neck": (x, 0.785, 0.0), "head": (x * 1.7, 0.885, 0.07),
          "elbowL": (0.36, 0.37, 0.05), "handL": (0.42, 0.09, 0.24), "elbowR": (-0.33, 0.36, 0.12), "handR": (-0.06, 0.32, 0.27),
          "kneeL": (0.2, 0.44, 0.42), "footL": (0.23, 0.11, 0.7), "toeL": (0.28, 0.1, 0.83), "kneeR": (-0.17, 0.15, 0.54), "footR": (-0.24, 0.11, 0.95), "toeR": (-0.3, 0.23, 1.0)}
    if s < 0:  # the other way round
        at = {(n[:-1] + ("R" if n[-1] == "L" else "L") if n[-1] in "LR" else n): (-p[0], p[1], p[2]) if n[-1] in "LR" else p for n, p in at.items()}
    lost = {"foreman": {"r": "shin"}, "guard": {"L": "fore"}, "welder": {"L": "hand"}}.get(who, {})
    if who == "medic":  # her hands over the wound
        at |= {"elbowL": (0.33, 0.38, 0.1), "handL": (0.07, 0.36, 0.29)}
    person(k, who, at, (0, 0.12, 1), (0.25 * s, -0.75, 1), wound=None if who == "welder" else ((x * 0.4 - 0.02, 0.41, 0.19), 0.075, (0, 0.2, 1)), lost=lost,
           more=[((-0.5 * s if who == "foreman" else 0.5, 0.08, 0.6), 0.17)] if lost else [])
    if who == "foreman":
        part(k, who, "leg", (0.52, 0.1, 0.5), (0.72, 0.1, 0.8), (0.84, 0.1, 0.86))
    elif who == "guard":
        part(k, who, "arm", (0.5, 0.07, 0.34), (0.66, 0.06, 0.56))
    crew.beside(k, who, (-0.5 if who != "medic" else 0.5, 0, 0.42), 28)


def crew_lies(k, who):
    """On the back or on the face."""
    if who in ("worker", "hazmat", "medic", "welder"):  # what is on their backs would hold the others up
        person(k, who, {"hips": (0, 0.17, 0.1), "chest": (0.03, 0.18, -0.3), "neck": (0.05, 0.16, -0.51), "head": (0.09, 0.14, -0.64),
                        "elbowL": (-0.3, 0.08, -0.6), "handL": (-0.12, 0.06, -0.86), "elbowR": (0.42, 0.08, -0.36), "handR": (0.5, 0.06, -0.64),
                        "kneeL": (-0.24, 0.11, 0.46), "footL": (-0.1, 0.1, 0.84), "toeL": (-0.16, 0.07, 0.96), "kneeR": (0.16, 0.11, 0.52), "footR": (0.2, 0.1, 0.94), "toeR": (0.26, 0.07, 1.06)},
               (0, -1, 0), (-0.8, -0.35, -0.3), lost={"worker": {"r": "foot"}, "hazmat": {}, "medic": {"R": "hand"}, "welder": {"r": "shin"}}[who], wound=((-0.1, 0.3, 0.02), 0.07, (0, 1, 0)) if who == "worker" else None,
               more=[((0.1, 0.05, -0.5), 0.22)] if who == "hazmat" else [((0.52, 0.1, 0.66), 0.17)] if who == "welder" else [])
        if who == "welder":
            part(k, who, "leg", (0.5, 0.1, 0.62), (0.66, 0.1, 0.96), (0.76, 0.1, 1.04))
        crew.beside(k, who, (0.62, 0, -0.1) if who != "medic" else (-0.6, 0, -0.2), -35)
        return
    person(k, who, {"hips": (0, 0.17, 0.05), "chest": (-0.02, 0.19, -0.35), "neck": (-0.03, 0.175, -0.56), "head": (-0.06, 0.16, -0.69),
                    "elbowL": (0.42, 0.09, -0.22), "handL": (0.22, 0.31, -0.06), "elbowR": (-0.48, 0.09, -0.42), "handR": (-0.62, 0.06, -0.68),
                    "kneeL": (0.24, 0.36, 0.38), "footL": (0.27, 0.11, 0.68), "toeL": (0.31, 0.08, 0.81), "kneeR": (-0.17, 0.12, 0.48), "footR": (-0.24, 0.1, 0.9), "toeR": (-0.33, 0.2, 0.95)},
           (0, 1, 0), (-0.5, 1, 0.1), wound=((0.04, 0.33, -0.1), 0.09, (0, 1, 0)), lost={"guard": {"r": "foot"}, "foreman": {"R": "fore"}}.get(who, {}))
    crew.beside(k, who, (0.6, 0, -0.5), 40)


def crew_headless(k, who):
    """On the knees, then forward; somebody set the head down before the body, its face to it."""
    s = {"medic": 1, "guard": -1, "foreman": 1}[who]
    at = {"hips": (0, 0.21, 0.24), "chest": (0.04, 0.2, -0.17), "neck": (0.06, 0.17, -0.38), "head": (0.06, 0.16, -0.53),
          "elbowL": (-0.42, 0.09, -0.3), "handL": (-0.3, 0.06, -0.62), "elbowR": (0.44, 0.09, -0.06), "handR": (0.5, 0.06, 0.26),
          "kneeL": (-0.21, 0.12, 0.62), "footL": (-0.36, 0.11, 0.98), "toeL": (-0.47, 0.08, 1.03), "kneeR": (0.25, 0.13, 0.6), "footR": (0.14, 0.11, 0.98), "toeR": (0.1, 0.08, 1.1)}
    if s < 0:
        at = {(n[:-1] + ("R" if n[-1] == "L" else "L") if n[-1] in "LR" else n): (-p[0], *p[1:]) for n, p in at.items()}
    person(k, who, at, (0, -1, 0), lost={"head": True} | ({"R": "hand"} if who == "guard" else {}), more=[((0.05, 0.1, -0.62), 0.22)])
    first = len(k.parts)
    crew.rolled(k, who, (s * 0.12, 0.24, -0.95), (s * 0.1, 1, -0.12), (-0.15 * s, 0.05, 1))
    ground(k, first)
    crew.beside(k, who, (s * -0.62, 0, -0.5), 55)


def crew_limbless(k, who):
    """Only the trunk is left, on its back. The arms and legs were laid down in a row beside it: he had time."""
    away = {n: (0, 0.1, 0.5) for n in ("elbowL", "handL", "elbowR", "handR", "kneeL", "footL", "toeL", "kneeR", "footR", "toeR")}
    pack = 0.1 if who == "medic" else 0.0  # what she has on her back
    person(k, who, {"hips": (0, 0.17, 0.28), "chest": (0.02, 0.19 + pack, -0.12), "neck": (0.03, 0.175 + pack, -0.33), "head": (0.05, 0.16 + pack, -0.47), **away},
           (0, 1, 0), (0.5, 1, 0.15), wound=((0.0, 0.335 + pack * 0.7, 0.06), 0.085, (0, 1, 0)) if who == "foreman" else None, lost={"L": "arm", "R": "arm", "l": "leg", "r": "leg"})
    for x, turned in ((0.52, 0.02), (0.72, -0.03)):
        part(k, who, "arm", (x, 0.08, -0.2), (x + turned, 0.06, 0.08))
    for x, turned in ((-0.5, 0.03), (-0.74, -0.02)):
        part(k, who, "leg", (x, 0.1, -0.26), (x + turned, 0.1, 0.14), (x + turned * 2, 0.26, 0.17))


def crew_nailed(k, who):
    """On a wall with the arms spread, the head at his feet. The wall is behind."""
    person(k, who, {"hips": (0, 1.12, 0.02), "chest": (0, 1.54, 0.02), "neck": (0.0, 1.73, 0.03), "head": (0.03, 1.85, 0.08),
                    "elbowL": (0.45, 1.76, -0.03), "handL": (0.73, 1.96, -0.05), "elbowR": (-0.45, 1.74, -0.03), "handR": (-0.74, 1.92, -0.05),
                    "kneeL": (0.12, 0.73, 0.07), "footL": (0.08, 0.38, 0.0), "toeL": (0.1, 0.26, 0.1), "kneeR": (-0.1, 0.71, 0.08), "footR": (-0.05, 0.36, 0.02), "toeR": (-0.07, 0.24, 0.12)},
           (0, 0, 1), wound=((0, 1.2, 0.17), 0.1, (0, 0, 1)), lost={"head": True, "r": "shin"}, lies=False)
    for x, y in ((0.77, 2.0), (-0.78, 1.96)):
        k.cyl((x, y, -0.13), (x, y, 0.05), 0.012, "iron", n=8)
        k.cyl((x, y, 0.042), (x, y, 0.056), 0.026, "iron", n=8)
    for x, y, long in ((0.0, 1.14, 0.42), (0.06, 1.17, 0.26), (-0.05, 1.16, 0.34)):
        k.tube([(x, y, 0.21), (x * 1.2 + 0.015, y - long * 0.5, 0.215), (x * 1.5, y - long, 0.18)], 0.02, "gut", n=8, smooth=5)
    first = len(k.parts)
    crew.rolled(k, who, (0.26, 0.24, 0.24), (0.05, 1, -0.1), (0.1, 0.05, 1))
    ground(k, first)
    part(k, who, "leg", (-0.4, 0.1, 0.2), (-0.62, 0.1, 0.5), (-0.7, 0.24, 0.56))


def torn_half(k, kit):
    """Pulled out from under his own legs."""
    person(k, kit, {"hips": (0, 0.16, 0.1), "chest": (0, 0.18, -0.28), "neck": (0, 0.16, -0.5), "head": (0.02, 0.16, -0.64),
                    "elbowL": (-0.38, 0.08, -0.5), "handL": (-0.24, 0.06, -0.78), "elbowR": (0.42, 0.08, -0.38), "handR": (0.46, 0.06, -0.68),
                    **{n: (0, 0.1, 0.4) for n in ("kneeL", "footL", "toeL", "kneeR", "footR", "toeR")}},
           (0, -1, 0), (0.3, 0.2, -1), wound=((0, 0.15, 0.2), 0.14, (0, 0.2, 1)), lost={"l": "leg", "r": "leg"})
    for i in range(6):
        p = V((math.sin(i * 1.7) * 0.03, 0.1 - i * 0.01, 0.28 + i * 0.05))
        k.grown([(p - V((0, 0, 0.014)), p + V((0, 0, 0.014)), 0.022, 0.022), (p - V((0.032, 0, 0)), p + V((0.032, 0, 0)), 0.009, 0.009)], "bone5", voxel=0.006, faces=140, soft=1)
    for j, x in enumerate((-0.1, 0.02, 0.11)):
        k.tube([(x + 0.07 * math.sin(i * 1.3 + j), 0.03 + 0.012 * (i % 2), 0.24 + i * 0.11) for i in range(6)], 0.024, "gut", n=8, smooth=5)


def headless(k, kit):
    """On his knees he fell over; what he had on his shoulders lies before him."""
    person(k, kit, {"hips": (0, 0.2, 0.22), "chest": (0.03, 0.22, -0.18), "neck": (0.05, 0.19, -0.4), "head": (0.05, 0.18, -0.55),
                    "elbowL": (-0.42, 0.09, -0.2), "handL": (-0.5, 0.06, -0.5), "elbowR": (0.46, 0.09, -0.3), "handR": (0.34, 0.06, -0.58),
                    "kneeL": (-0.2, 0.12, 0.6), "footL": (-0.34, 0.09, 0.96), "toeL": (-0.44, 0.07, 1.02), "kneeR": (0.24, 0.13, 0.58), "footR": (0.12, 0.09, 0.92), "toeR": (0.08, 0.07, 1.04)},
           (0, -1, 0), lost={"head": True, "L": "hand"}, more=[((0.18, 0.1, -1.0), 0.13)])
    rolled(k, (0.3, 0.15, -1.0), (0.8, 0.5, 0.1), (-0.3, 0.45, 0.85))


def nailed(k, kit):
    """On a wall, the arms spread. The wall is behind."""
    person(k, kit, {"hips": (0, 1.12, 0.0), "chest": (0, 1.54, 0.0), "neck": (0.0, 1.73, 0.03), "head": (0.05, 1.83, 0.1),
                    "elbowL": (0.45, 1.78, -0.06), "handL": (0.72, 1.98, -0.08), "elbowR": (-0.45, 1.76, -0.06), "handR": (-0.73, 1.94, -0.08),
                    "kneeL": (0.1, 0.72, 0.05), "footL": (0.05, 0.36, -0.02), "toeL": (0.06, 0.24, 0.05), "kneeR": (-0.08, 0.7, 0.06), "footR": (-0.03, 0.34, 0.0), "toeR": (-0.04, 0.22, 0.07)},
           (0, 0, 1), (0.25, -0.9, 0.8), wound=((0, 1.27, 0.15), 0.1, (0, 0, 1)), lost={"l": "shin"}, lies=False)
    for x, y in ((0.77, 2.02), (-0.78, 1.98)):
        k.cyl((x, y, -0.15), (x, y, 0.03), 0.012, "iron", n=8)
        k.cyl((x, y, 0.022), (x, y, 0.036), 0.026, "iron", n=8)
    for x, y, long in ((0.0, 1.2, 0.46), (0.05, 1.23, 0.28), (-0.05, 1.22, 0.36)):
        k.tube([(x, y, 0.19), (x * 1.2 + 0.015, y - long * 0.5, 0.2), (x * 1.5, y - long, 0.16)], 0.02, "gut", n=8, smooth=5)


def gore(k, what):
    """Lies about by itself."""
    if what == "arm":
        part(k, "soldier", "arm", (-0.14, 0.08, -0.1), (0.14, 0.06, 0.08))
    elif what == "leg":
        part(k, "soldier", "leg", (-0.2, 0.1, -0.12), (0.14, 0.09, 0.1), (0.24, 0.12, 0.16))
    elif what == "head":
        rolled(k, (0, 0.15, 0), (0.75, 0.6, 0.2), (-0.2, 0.3, 0.9))
    else:
        part(k, "doctor", "arm", (-0.13, 0.08, 0.06), (0.13, 0.06, -0.06))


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


CREW = {f"{who}_{how}": [(build, who), (remains,)] for who in crew.ROLES for how, build in (("sits", crew_sits), ("lies", crew_lies))}
CREW |= {f"{who}_{how}": [(build, who), (remains,)] for who in ("medic", "guard", "foreman") for how, build in (("headless", crew_headless), ("limbless", crew_limbless))}
CREW |= {f"{who}_nailed": [(crew_nailed, who), (remains,)] for who in ("medic", "guard")}
THINGS = CREW | {  # the frames: what to build with which word
    "medkit": [(medkit, True)], "medkit_small": [(medkit, False)], "shells": [(shells,)], "bullets": [(bullets,)],
    "barrel": [(barrel, False), (barrel, True)], "gurney": [(gurney, True), (gurney, False)], "bench": [(bench,)],
    "soldier_back": [(on_back, "soldier"), (remains,)], "doctor_back": [(on_back, "doctor"), (remains,)],
    "soldier_face": [(on_face, "soldier"), (remains,)], "doctor_face": [(on_face, "doctor"), (remains,)], "soldier_sits": [(sitting, "soldier"), (remains,)], "doctor_sits": [(sitting, "doctor"), (remains,)],
    "soldier_half": [(torn_half, "soldier"), (remains,)], "soldier_headless": [(headless, "soldier"), (remains,)],
    "gore_arm": [(gore, "arm")], "gore_leg": [(gore, "leg")], "gore_head": [(gore, "head")], "gore_sleeve": [(gore, "sleeve")], "doctor_nailed": [(nailed, "doctor"), (remains,)], "body_bag": [(body_bag,), (remains,)],
    "doctor_dying": [(sitting, "doctor", True), (sitting, "doctor")], "soldier_dying": [(sitting, "soldier", True), (sitting, "soldier")],
}
THINGS.update(GOODS | PLACES | MORE | CHURCH | PIT | INFERNO | FIELD | LABWORK | ICEMINE | CHOIR | FORT | FOUNDRY | GEHENNA | LIVING | SOUND | DEAD | RITES | AGONY | DISPATCHER | RADIOROOM)

import ride  # noqa: E402  it needs hand() and face()

THINGS.update(ride.PLACES)
