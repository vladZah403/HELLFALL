"""The grenade launcher, for Blender. A wide barrel, a drum of six chambers that turns behind it, sand-coloured plates on dark steel.
The "slide" of a frame is how many degrees the drum has turned. `level` 1: a box that arms the sticky charges, their lamps are lit.
Run by tools/make_steel.py."""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from shapes import chamfered, guard, letter, play, rail, stock  # noqa: E402

STUFF = {
    "blued": ((0.115, 0.13, 0.155), 0.38, 1, "steel"), "dark": ((0.075, 0.08, 0.09), 0.44, 1, "steel"),
    "steel": ((0.27, 0.28, 0.30), 0.43, 1, "steel"), "screw": ((0.33, 0.34, 0.36), 0.36, 1, "steel"),
    "sand": ((0.235, 0.195, 0.125), 0.64, 0, ""), "rubber": ((0.05, 0.05, 0.054), 0.85, 0, "rubber"), "olive": ((0.11, 0.125, 0.07), 0.64, 0, ""),
    "black": ((0.012, 0.012, 0.014), 0.9, 0, ""), "brass": ((0.34, 0.235, 0.085), 0.46, 1, "steel"), "lamp": ((1.0, 0.16, 0.05), 0.4, 2, ""), "fire": ((1.0, 0.5, 0.12), 0.4, 2, ""), "red": ((0.3, 0.05, 0.03), 0.6, 0, ""), "burnt": ((0.2, 0.12, 0.1), 0.42, 1, "steel"),
}
B, F, M = 0.0195, -0.0205, -0.152  # the barrel, the fore-end, the middle of the drum along the weapon


def front(g):
    g.pipe((0, B, 0), -0.4708, -0.2, 0.0232, 0.0188, "blued", lip=0.0016, n=60)
    g.lathe((0, B, 0), [(-0.4665, 0.0225), (-0.4665, 0.0272), (-0.4485, 0.0272), (-0.4455, 0.0232), (-0.4665, 0.0225)], "dark", 0.0008, n=60)
    # a plate over the barrel with slots, sand-coloured
    cuts = [g.box((x * 0.0262, B + 0.0105, -0.41 + i * 0.027), (0.008, 0.0026, 0.0092), "black", 0.001) for x in (-1, 1) for i in range(7)]
    cuts += [g.box((0, B + 0.0275, -0.41 + i * 0.027), (0.0034, 0.005, 0.0092), "black", 0.001) for i in range(7)]
    g.bar([(-0.0262, B - 0.002), (-0.0262, B + 0.0155), (-0.0148, B + 0.0268), (0.0148, B + 0.0268), (0.0262, B + 0.0155), (0.0262, B - 0.002)], -0.4295, -0.2145, "sand", 0.0009, cuts=cuts)
    for z in (-0.4275, -0.2165):
        g.bar(chamfered(0.0272, 0.0278, 0.0258, 0.0116, 0.0105, 0, B), z - 0.0034, z + 0.0034, "dark", 0.0007)
    for x in (-1, 1):
        for z in (-0.4205, -0.2235):
            g.screw((x * 0.0262, B + 0.003, z), 0.0019, way=x, turned=z * 5000)
    g.box((0, B + 0.0318, -0.4275), (0.0015, 0.005, 0.0034), "steel", 0.0004)
    # the grip: rubber with deep ribs
    rings = []
    for i in range(10):
        z = -0.377 + i * 0.0142
        for dz, k in ((-0.0045, 1), (0.0035, 1), (0.0048, 0.9), (0.0084, 0.9)):
            rings.append([(x, y, z + dz) for x, y in chamfered(0.0218 * k, 0.0125, 0.0178 * k, 0.005, 0.009, 0, F)])
    g.loft(rings, "rubber", 0.0004)
    g.bar(chamfered(0.0205, 0.0125, 0.0168, 0.005, 0.0086, 0, F), -0.386, -0.38, "dark", 0.0006)


def drum(g, turned, level):
    y = -0.0035
    cuts, r = [], 0.0275
    for i in range(6):
        a = math.radians(90 + turned + i * 60 + 30)
        cuts.append(g.lathe((math.cos(a) * 0.0525, y + math.sin(a) * 0.0525, M), [(-0.031, 0.0112), (0.027, 0.0112)], "black", 0, n=28))
    g.lathe((0, y, M), [(-0.0405, 0.0002), (-0.0405, 0.0445), (-0.0375, 0.0472), (0.0375, 0.0472), (0.0405, 0.0445), (0.0405, 0.0002)], "sand", 0.0007, n=72, cuts=cuts)
    for z in (-0.0345, 0.0345):
        g.lathe((0, y, M + z), [(-0.0036, 0.043), (-0.0036, 0.0484), (0.0036, 0.0484), (0.0036, 0.043), (-0.0036, 0.043)], "dark", 0.0006, n=72)
    g.lathe((0, y, M), [(0.04, 0.0002), (0.04, 0.0435), (0.0418, 0.0435), (0.0418, 0.0002)], "dark", 0.0004, n=72)
    for i in range(6):
        a = math.radians(90 + turned + i * 60)
        x, h = math.cos(a) * r, y + math.sin(a) * r
        g.lathe((x, h, M), [(0.041, 0.0002), (0.041, 0.0125), (0.0445, 0.0125), (0.0452, 0.0118), (0.0452, 0.0002)], "brass", 0.0004, n=36)
        g.lathe((x, h, M), [(0.045, 0.0058), (0.045, 0.0088), (0.0457, 0.0088), (0.0457, 0.0058), (0.045, 0.0058)], "olive", 0, n=36)
        g.lathe((x, h, M), [(0.045, 0.0002), (0.045, 0.0034), (0.0462, 0.003), (0.0462, 0.0002)], "lamp" if level == 1 else "fire" if level == 2 else "steel", 0.0003, n=24)
    g.lathe((0, y, M), [(0.041, 0.0002), (0.041, 0.0095), (0.0465, 0.0085), (0.0465, 0.0002)], "steel", 0.0006, n=36)


def body(g):
    # the bridge over the drum and the frame behind it
    rail(g, 0.0588, -0.2085, -0.066)
    g.loft([[(x, h, z) for x, h in ((-0.0098, a), (-0.0082, b), (0.0082, b), (0.0098, a))] for z, a, b in ((-0.217, 0.034, 0.0585), (-0.21, 0.0472, 0.0586), (-0.062, 0.0472, 0.0586), (-0.055, 0.034, 0.0585))], "blued", 0.0008)
    w, up, down, y = 0.0215, 0.0325, 0.0315, 0.0045
    g.bar(chamfered(w, up, down, 0.0095, 0.004, 0, y), -0.1065, -0.0505, "blued", 0.0008)
    marks = letter(g, w + 0.0016, y + 0.004, -0.076)
    for x in (-1, 1):
        g.box((x * (w + 0.0004), y + 0.001, -0.0785), (0.0012, 0.0165, 0.0185), "sand", 0.0009, cuts=marks if x < 0 else ())
        for z in (-0.092, -0.065):
            g.screw((x * (w + 0.0016), y - 0.0105, z), 0.0017, way=x, turned=z * 4000)
    g.bar(chamfered(w + 0.001, up + 0.0008, down - 0.002, 0.0098, 0.004, 0, y), -0.0555, -0.0495, "dark", 0.0006)
    g.box((-w - 0.0028, y + 0.0235, -0.082), (0.0036, 0.0028, 0.0105), "steel", 0.0006, turned=(10, 0, 0))  # it opens the drum
    g.box((0, y - 0.0445, M), (0.012, 0.0055, 0.062), "dark", 0.0012)
    # a rear sight that folds
    notch = g.box((0, 0.0735, -0.071), (0.0018, 0.0034, 0.02), "black", 0)
    g.box((0, 0.0688, -0.071), (0.0082, 0.0062, 0.0024), "dark", 0.0007, cuts=[notch])


def armer(g):
    """The box at its left side that sets the sticky charges: a lamp behind bars, an aerial."""
    x, y, z = -0.0365, 0.0265, -0.262
    slots = [g.box((x - 0.0095, y - 0.0045, z - 0.017 + i * 0.0055), (0.002, 0.0048, 0.0011), "black", 0) for i in range(4)]
    g.bar(chamfered(0.0098, 0.0128, 0.0128, 0.003, 0.003, x, y), z - 0.027, z + 0.027, "dark", 0.0009, cuts=slots)
    g.box((x + 0.0065, y - 0.004, z), (0.0085, 0.006, 0.019), "steel", 0.0008)
    g.box((x - 0.0098, y + 0.003, z + 0.0145), (0.0014, 0.0052, 0.0072), "lamp", 0.0006)
    g.box((x, y + 0.0128, z + 0.006), (0.0052, 0.0011, 0.013), "lamp", 0.0004)
    for i in range(3):
        g.box((x, y + 0.0138, z - 0.0015 + i * 0.0075), (0.0066, 0.0008, 0.001), "steel", 0.0002)
    g.lathe((x + 0.003, 0, z - 0.02), [(y + 0.012, 0.0002), (y + 0.012, 0.0028), (y + 0.018, 0.0022), (y + 0.018, 0.0011), (y + 0.045, 0.0008), (y + 0.045, 0.0002)], "steel", 0.0002, n=16, axis="y")
    for h in (-0.009, 0.009):
        g.screw((x - 0.0098, y + h * 1.05, z - 0.0225), 0.0014, turned=h * 5000)


def fiery(g):
    """Two flasks of oil at its left side, a burnt mouth with vents that glow."""
    for y in (0.0385, 0.0125):
        g.lathe((-0.0385, y, 0), [(-0.362, 0.0002), (-0.362, 0.0062), (-0.355, 0.0112), (-0.262, 0.0112), (-0.255, 0.0062), (-0.255, 0.0002)], "red", 0.0006, n=36)
        for z in (-0.342, -0.275):
            g.lathe((-0.0385, y, 0), [(z - 0.003, 0.0106), (z - 0.003, 0.0122), (z + 0.003, 0.0122), (z + 0.003, 0.0106), (z - 0.003, 0.0106)], "steel", 0.0004, n=36)
        g.lathe((-0.0385, y, 0), [(-0.3715, 0.0002), (-0.3715, 0.0042), (-0.3615, 0.0042), (-0.3615, 0.0002)], "brass", 0.0004, n=6)
        way = [(-0.0385, y, -0.371), (-0.0385, y - 0.001, -0.388), (-0.0345, y - 0.002, -0.404), (-0.027, y - 0.003, -0.414)]
        g.loft([[(a + math.cos(q) * 0.0026, b + math.sin(q) * 0.0026, c) for q in (2 * math.pi * k / 12 for k in range(12))] for a, b, c in way], "brass", 0)
    for z in (-0.342, -0.275):
        g.box((-0.0285, 0.0255, z), (0.0042, 0.0135, 0.0036), "dark", 0.0006)
    vents = [g.box((math.cos(a) * 0.032, B + math.sin(a) * 0.032, -0.474), (0.0085, 0.0034, 0.0115), "black", 0.0008, turned=(0, 0, math.degrees(a))) for a in (2 * math.pi * k / 8 for k in range(8))]
    g.lathe((0, B, 0), [(-0.4925, 0.0205), (-0.4925, 0.0288), (-0.4885, 0.0305), (-0.459, 0.0305), (-0.455, 0.0274), (-0.455, 0.0205), (-0.4925, 0.0205)], "burnt", 0.0006, n=60, cuts=vents)
    g.lathe((0, B, 0), [(-0.485, 0.0192), (-0.485, 0.0225), (-0.462, 0.0225), (-0.462, 0.0192), (-0.485, 0.0192)], "fire", 0, n=48)


def cluster(g):
    """Four mouths in one block, a belt of small charges at its left side."""
    holes = [g.lathe((x * 0.0128, B + y * 0.0128, 0), [(-0.53, 0.0092), (-0.475, 0.0092)], "black", 0, n=32) for x in (-1, 1) for y in (-1, 1)]
    g.bar(chamfered(0.0275, 0.0275, 0.0275, 0.0095, 0.0095, 0, B), -0.4985, -0.4545, "blued", 0.0009, cuts=holes)
    for x in (-1, 1):
        for y in (-1, 1):
            g.lathe((x * 0.0128, B + y * 0.0128, 0), [(-0.5055, 0.0092), (-0.5055, 0.0118), (-0.4965, 0.0118), (-0.4965, 0.0092), (-0.5055, 0.0092)], "steel", 0.0005, n=36)
    g.bar(chamfered(0.0288, 0.0288, 0.0288, 0.0098, 0.0098, 0, B), -0.464, -0.4595, "sand", 0.0006)
    g.box((-0.0295, 0.0265, -0.302), (0.0016, 0.0085, 0.0665), "dark", 0.0006)
    for i in range(6):
        z = -0.3565 + i * 0.0218
        g.lathe((-0.0385, 0, z), [(0.008, 0.0002), (0.008, 0.0088), (0.0325, 0.0088), (0.0385, 0.0062), (0.0425, 0.0002)], "olive", 0.0005, n=32, axis="y")
        g.lathe((-0.0385, 0, z), [(0.0255, 0.0084), (0.0255, 0.0096), (0.0295, 0.0096), (0.0295, 0.0084), (0.0255, 0.0084)], "brass", 0.0003, n=32, axis="y")
        g.lathe((-0.0385, 0, z), [(0.0035, 0.0002), (0.0035, 0.0062), (0.0082, 0.0062), (0.0082, 0.0002)], "steel", 0.0003, n=24, axis="y")


def build(g, turned, level):
    front(g)
    drum(g, turned, level)
    body(g)
    if level == 2:
        fiery(g)
    if level == 3:
        cluster(g)
    if level == 1:
        armer(g)
    stock(g, w=0.0185)


play(STUFF, build)
