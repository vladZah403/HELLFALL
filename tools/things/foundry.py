"""What the foundry worked with (inside Blender), and what is left of Orth, who was a man before he was the warden. See things.py.
The face looks to +z."""
import math

import kit
from stuff import turned

TAU = math.tau


def wheel(k, x, y, z, r, wide=0.05, mat="iron"):
    """A wheel on rails, its axle along x."""
    k.lathe((x, y, z), [(-wide, 0), (-wide, r), (wide * 0.4, r), (wide * 0.4, r * 1.16), (wide, r * 1.16), (wide, 0)], mat, axis="x", n=20)


def ladle(k, whole):
    """A ladle of liquid iron on a car; whoever breaks it lets it out."""
    kit.FINE = 2.0
    b = k.box
    b((0, 0.42, 0), (0.62, 0.07, 0.8), "gun", 0.015)
    for x in (-0.5, 0.5):
        for z in (-0.52, 0.52):
            wheel(k, x, 0.2, z, 0.18)
        b((x * 1.32, 0.95, 0), (0.05, 0.5, 0.16), "yellow", 0.01)
        b((x * 1.32, 1.4, 0), (0.07, 0.09, 0.2), "gun", 0.015)
        k.cyl((x * 1.1, 1.38, 0), (x * 1.5, 1.38, 0), 0.07, "steel", n=14)
    first = len(k.parts)
    k.lathe((0, 0, 0), [(-0.62, 0), (-0.62, 0.36), (-0.52, 0.44), (0.42, 0.54), (0.46, 0.58), (0.5, 0.58), (0.5, 0.46), (0.3, 0.44)], "rust", n=26)
    for y in (-0.3, 0.12):
        k.lathe((0, y, 0), [(-0.05, 0.47 + (y + 0.3) * 0.1), (-0.05, 0.52 + (y + 0.3) * 0.1), (0.05, 0.53 + (y + 0.3) * 0.1), (0.05, 0.47 + (y + 0.3) * 0.1)], "gun", n=26)
    if whole:
        k.lathe((0, 0.38, 0), [(0, 0), (0, 0.45), (0.01, 0)], "coal", n=24)
        for i in range(5):
            a = i * 1.3
            b((0.24 * math.cos(a), 0.394, 0.24 * math.sin(a)), (0.08, 0.006, 0.05), "rust", 0.0, turned=(0, a * 57, 0))
    b((0, 0.48, 0.55), (0.12, 0.05, 0.12), "rust", 0.02, turned=(-14, 0, 0))
    k.put(first, turned("x", 0 if whole else 52), (0, 1.22, 0))
    k.cyl((0.82, 1.38, 0), (0.88, 1.38, 0), 0.2, "red", n=20)
    k.cyl((0.88, 1.52, 0), (1.0, 1.52, 0), 0.02, "steel", n=8)


def hammer(k):
    """A steam hammer, half as high again as a man; it stopped above a glowing piece."""
    kit.FINE = 3.0
    b = k.box
    b((0, 0.2, 0), (0.95, 0.2, 0.6), "iron", 0.03)
    for s in (-1, 1):
        k.loft([[(s * x0 - 0.13, y, -0.3), (s * x0 + 0.13, y, -0.3), (s * x0 + 0.13, y, 0.3), (s * x0 - 0.13, y, 0.3)] for x0, y in ((0.78, 0.4), (0.66, 1.4), (0.46, 2.2), (0.42, 2.5))], "gun", 0.02)
        for y in (0.7, 1.2, 1.7):
            k.cyl((s * (0.86 - y * 0.12), y, 0.3), (s * (0.86 - y * 0.12), y, 0.34), 0.04, "steel", n=6)
    b((0, 2.45, 0), (0.62, 0.14, 0.34), "gun", 0.025)
    k.cyl((0, 2.55, 0), (0, 3.25, 0), 0.27, "rust", n=22)
    for y in (2.62, 2.92, 3.22):
        k.cyl((0, y - 0.03, 0), (0, y + 0.03, 0), 0.31, "steel", n=22)
    k.cyl((0, 3.24, 0), (0, 3.3, 0), 0.3, "gun", n=22)
    k.cyl((0, 1.6, 0), (0, 2.5, 0), 0.085, "steel", n=16)
    b((0, 1.42, 0), (0.33, 0.24, 0.27), "steel", 0.03)
    b((0, 1.15, 0), (0.24, 0.05, 0.22), "gun", 0.01)
    b((0, 0.6, 0), (0.33, 0.2, 0.28), "steel", 0.03)
    b((0.06, 0.86, 0.02), (0.36, 0.06, 0.1), "coal", 0.02, turned=(0, 12, 0))
    k.tube([(0.28, 3.05, 0.0), (0.6, 3.05, 0.0), (0.92, 2.6, -0.1), (0.95, 1.6, -0.22), (0.95, 0.4, -0.24)], 0.05, "copper", n=8)
    k.cyl((-0.62, 1.5, 0.36), (-0.86, 1.05, 0.62), 0.022, "steel", n=8)
    k.cyl((-0.86, 1.05, 0.62), (-0.9, 0.98, 0.66), 0.04, "red", n=10)
    k.cyl((0.0, 2.45, 0.35), (0.0, 2.45, 0.385), 0.1, "stencil", n=18)
    b((0.02, 2.47, 0.39), (0.006, 0.05, 0.002), "red", 0.0, turned=(0, 0, -40))


def rolls(k):
    """The stand of the rolling mill: two rollers, a glowing sheet between them."""
    kit.FINE = 3.0
    b = k.box
    b((0, 0.12, 0), (1.25, 0.12, 0.75), "iron", 0.02)
    for s in (-1, 1):
        b((s * 1.0, 1.05, -0.32), (0.16, 0.85, 0.12), "yellow", 0.02)
        b((s * 1.0, 1.05, 0.32), (0.16, 0.85, 0.12), "yellow", 0.02)
        b((s * 1.0, 1.95, 0), (0.19, 0.12, 0.48), "gun", 0.02)
        k.cyl((s * 1.0, 1.4, 0), (s * 1.0, 2.25, 0), 0.07, "steel", n=14)
        k.cyl((s * 1.0, 2.2, 0), (s * 1.0, 2.26, 0), 0.24, "red", n=20)
        for y in (0.62, 1.18):
            b((s * 1.0, y, 0), (0.13, 0.2, 0.19), "gun", 0.02)
    for y in (0.62, 1.18):
        k.cyl((-0.86, y, 0), (0.86, y, 0), 0.24, "steel", n=26)
        for x in (-0.86, 0.86):
            k.cyl((x - 0.03, y, 0), (x + 0.03, y, 0), 0.27, "iron", n=26)
        k.cyl((1.1, y, 0), (1.45, y, 0), 0.08, "steel", n=12)
    b((0, 0.9, 0.1), (0.62, 0.028, 0.9), "coal", 0.006)
    b((0, 0.76, 0.86), (0.75, 0.03, 0.05), "gun", 0.006)
    for x in (-0.4, 0.4):
        b((x, 0.42, 0.86), (0.04, 0.34, 0.04), "gun", 0.006)
    b((1.45, 0.9, 0), (0.09, 0.52, 0.26), "teal", 0.02)


def moulds(k, whole):
    """Four moulds in the sand, three filled and still glowing."""
    kit.FINE = 2.0
    b = k.box
    b((0, 0.06, 0), (0.95, 0.06, 0.62), "stone", 0.02)
    for i, (x, z) in enumerate(((-0.48, -0.3), (0.46, -0.3), (-0.48, 0.3), (0.46, 0.3))):
        first = len(k.parts)
        for s in (-1, 1):
            b((s * 0.36, 0.16, 0), (0.04, 0.15, 0.24), "iron", 0.012)
            b((0, 0.16, s * 0.2), (0.4, 0.15, 0.04), "iron", 0.012)
        full = whole and i != 3
        b((0, 0.2 if full else 0.06, 0), (0.33, 0.02, 0.17), "coal" if full else "dark", 0.0)
        if full:
            b((0.12, 0.222, 0.05), (0.1, 0.004, 0.04), "rust", 0.0, turned=(0, 30 * i, 0))
        k.put(first, turned("y", (4, -5, -3, 8 if whole else 40)[i]), (x, 0.11, z))
    k.cyl((0.95, 0.14, 0.62), (0.2, 0.5, -0.2), 0.02, "steel", n=8)
    k.lathe((0.16, 0.47, -0.24), [(0, 0.05), (0.02, 0.1), (0.1, 0.12), (0.1, 0.1), (0.03, 0.0)], "iron", n=14)


def hooks(k, whole):
    """A rail with hooks and chains; the pieces that hang on it are no iron."""
    kit.FINE = 2.0
    for x in (-0.95, 0.95):
        k.cyl((x, 0, 0), (x, 2.2, 0), 0.04, "gun", n=10)
        k.box((x, 0.03, 0), (0.06, 0.03, 0.34), "gun", 0.008)
        k.cyl((x, 0.9, 0), (x, 0.06, 0.3), 0.02, "gun", n=8)
    k.cyl((-1.05, 2.16, 0), (1.05, 2.16, 0), 0.045, "steel", n=12)
    for i, x in enumerate((-0.68, -0.23, 0.22, 0.67)):
        long = (0.5, 0.32, 0.6, 0.4)[i]
        for j in range(round(long / 0.09)):
            k.lathe((x, 2.08 - j * 0.09, 0), [(-0.012, 0.026), (0, 0.045), (0.012, 0.026)], "iron", axis="x" if j % 2 else "z", n=10)
        y = 2.08 - long
        k.tube([(x, y + 0.04, 0), (x, y - 0.1, 0), (x + 0.05, y - 0.19, 0), (x + 0.11, y - 0.13, 0), (x + 0.1, y - 0.07, 0)], 0.014, "steel", n=6)
        if i in ((0, 3) if whole else (0,)):
            k.grown([((x + 0.05, y - 0.18, 0), (x + 0.04, y - 0.5, 0.02), 0.09, 0.13), ((x + 0.04, y - 0.5, 0.02), (x + 0.02, y - 0.85, 0), 0.13, 0.07)], "meat", faces=500, ripple=0.012)
            k.cyl((x + 0.05, y - 0.13, 0), (x + 0.05, y - 0.06, 0), 0.022, "bone", n=8)
        if i == 2:
            k.box((x + 0.06, y - 0.36, 0), (0.16, 0.17, 0.02), "steel", 0.008, turned=(0, 14, 5))
    if not whole:
        k.tube([(0.67, 1.7, 0), (0.7, 1.0, 0.1), (0.6, 0.1, 0.3), (0.2, 0.03, 0.42)], 0.02, "iron", n=6)


def grinder(k, whole):
    """Two grinding wheels on a pillar, a lamp, a bucket of water."""
    kit.FINE = 1.5
    b = k.box
    b((0, 0.04, 0), (0.3, 0.04, 0.26), "iron", 0.012)
    b((0, 0.48, 0), (0.13, 0.42, 0.13), "teal", 0.02)
    b((0, 0.98, 0), (0.24, 0.14, 0.15), "teal", 0.03)
    k.cyl((-0.48, 1.0, 0), (0.48, 1.0, 0), 0.028, "steel", n=10)
    for s in (-1, 1):
        k.cyl((s * 0.34, 1.0, 0), (s * 0.42, 1.0, 0), 0.2, "stone", n=24)
        k.cyl((s * 0.425, 1.0, 0), (s * 0.44, 1.0, 0), 0.07, "steel", n=12)
        b((s * 0.38, 1.12, -0.12), (0.065, 0.12, 0.12), "gun", 0.02)
        b((s * 0.38, 0.88, 0.24), (0.08, 0.012, 0.05), "steel", 0.003)
    b((0, 0.98, 0.155), (0.05, 0.05, 0.008), "yellow", 0.004)
    k.cyl((0, 0.98, 0.16), (0, 0.98, 0.185), 0.022, "ruby" if whole else "dark", n=10)
    k.tube([(0, 1.1, -0.1), (0, 1.45, -0.12), (0.06, 1.6, 0.05), (0.1, 1.52, 0.16)], 0.014, "gun", n=6)
    k.lathe((0.11, 1.42, 0.18), [(0, 0.1), (0.1, 0.03), (0.1, 0)], "yellow", n=16)
    k.cyl((0.11, 1.418, 0.18), (0.11, 1.424, 0.18), 0.075, "lit" if whole else "dark", n=14)
    k.lathe((0.36, 0, 0.3), [(0, 0.1), (0.22, 0.14), (0.22, 0.125), (0.05, 0.1), (0.05, 0)], "steel", n=16)
    if whole:
        k.cyl((0.36, 0.17, 0.3), (0.36, 0.175, 0.3), 0.125, "ice", n=16)


def quench(k, whole):
    """A tub of water where the hot iron was put; tongs hold a blade as long as a man."""
    kit.FINE = 2.0
    b = k.box
    for z in (-0.42, 0.42):
        b((0, 0.42, z), (0.95, 0.36, 0.03), "gun", 0.012)
    for x in (-0.95, 0.95):
        b((x, 0.42, 0), (0.03, 0.36, 0.45), "gun", 0.012)
    b((0, 0.1, 0), (0.95, 0.03, 0.42), "gun", 0.008)
    b((0, 0.78, 0.44), (1.0, 0.03, 0.035), "steel", 0.008)
    b((0, 0.78, -0.44), (1.0, 0.03, 0.035), "steel", 0.008)
    for x in (-0.6, 0, 0.6):
        b((x, 0.42, 0.46), (0.035, 0.34, 0.02), "rust", 0.006)
    b((0, 0.66 if whole else 0.2, 0), (0.92, 0.008, 0.4), "ice", 0.0)
    if whole:
        for i in range(7):
            k.cyl((-0.7 + i * 0.22, 0.668, 0.25 * math.sin(i * 2.1)), (-0.7 + i * 0.22, 0.674, 0.25 * math.sin(i * 2.1)), 0.05 + 0.02 * (i % 3), "frost", n=12)
    k.loft([[(x, y - w, -0.012), (x + 0.02, y + w, -0.012), (x + 0.02, y + w, 0.012), (x, y - w, 0.012)] for x, y, w in ((-0.5, 0.55, 0.1), (0.3, 0.86, 0.12), (1.0, 1.13, 0.05), (1.18, 1.2, 0.01))], "steel", 0.003)
    b((-0.62, 0.52, 0), (0.12, 0.05, 0.02), "coal" if whole else "gun", 0.004, turned=(0, 0, 21))
    k.cyl((1.06, 0.0, 0.52), (1.06, 1.3, 0.38), 0.022, "steel", n=8)
    k.cyl((0.96, 0.0, 0.5), (1.12, 1.3, 0.4), 0.022, "steel", n=8)
    if not whole:
        b((-0.2, 0.2, 0.47), (0.2, 0.06, 0.01), "dark", 0.0, turned=(0, 0, 25))


def coal(k):
    """A heap of coal behind boards, a shovel in it, a barrow beside it."""
    kit.FINE = 2.0
    b = k.box
    rings = []
    for t, y in ((1.0, 0.0), (0.8, 0.32), (0.55, 0.62), (0.28, 0.84), (0.06, 0.92)):
        rings.append([(0.95 * t * math.cos(j * TAU / 16) * (1 + 0.1 * math.sin(j * 2.7 + y * 9)), y, 0.62 * t * math.sin(j * TAU / 16) * (1 + 0.12 * math.sin(j * 1.9 + y * 5))) for j in range(16)])
    k.loft(rings, "tar", 0.02)
    for i in range(26):
        a, t = i * 2.4, 0.35 + 0.62 * ((i * 0.37) % 1)
        s = 0.05 + 0.045 * ((i * 0.61) % 1)
        b((0.95 * t * math.cos(a), 0.92 * (1 - t) + 0.05, 0.62 * t * math.sin(a)), (s, s * 0.8, s), "black", s * 0.3, turned=(i * 40, i * 71, i * 23))
    b((0, 0.35, -0.66), (1.05, 0.35, 0.03), "timber", 0.012)
    for x in (-1.04, 1.04):
        b((x, 0.3, -0.25), (0.03, 0.3, 0.42), "timber", 0.012)
    k.cyl((0.3, 0.6, 0.1), (0.62, 1.55, 0.3), 0.02, "wood", n=8)
    b((0.24, 0.48, 0.06), (0.13, 0.17, 0.012), "steel", 0.01, turned=(-12, 0, -18))
    b((0.63, 1.57, 0.3), (0.07, 0.016, 0.016), "wood", 0.005)


def timeclock(k, whole):
    """The clock where the shift stamped its cards; one card is still in its place, his."""
    kit.FINE = 1.5
    b = k.box
    b((-0.38, 1.35, -0.06), (0.24, 0.42, 0.12), "wood", 0.02)
    k.cyl((-0.38, 1.52, 0.05), (-0.38, 1.52, 0.085), 0.18, "brass", n=26)
    k.cyl((-0.38, 1.52, 0.08), (-0.38, 1.52, 0.09), 0.155, "stencil", n=26)
    for i in range(12):
        a = i * TAU / 12
        b((-0.38 + 0.13 * math.sin(a), 1.52 + 0.13 * math.cos(a), 0.091), (0.005, 0.014, 0.001), "dark", 0.0, turned=(0, 0, -math.degrees(a)))
    b((-0.355, 1.545, 0.094), (0.006, 0.045, 0.002), "dark", 0.0, turned=(0, 0, -45))
    b((-0.38, 1.57, 0.094), (0.004, 0.065, 0.002), "red", 0.0)
    b((-0.38, 1.13, 0.07), (0.12, 0.03, 0.03), "gun", 0.006)
    k.cyl((-0.13, 1.2, 0.02), (-0.04, 1.2, 0.02), 0.022, "steel", n=8)
    b((0.32, 1.35, -0.1), (0.36, 0.55, 0.05), "teal", 0.01)
    k.words("SHIFT 2", (0.32, 1.83, -0.048), 0.1, "stencil")
    for r in range(4):
        for c in range(5):
            x, y = 0.05 + c * 0.135, 1.62 - r * 0.21
            b((x, y - 0.05, -0.035), (0.058, 0.045, 0.012), "gun", 0.003)
            if (r, c) == (1, 2):
                b((x, y + 0.03, -0.035), (0.046, 0.08, 0.003), "sheet", 0.0, turned=(0, 0, 3 if whole else 24))
                k.words("ORTH", (x, y + 0.055, -0.031), 0.035, "red")
    for x in (-0.56, 0.6):
        b((x, 0.68, -0.1), (0.03, 0.68, 0.03), "gun", 0.006)
    b((0.02, 0.78, -0.1), (0.6, 0.025, 0.04), "gun", 0.006)
    if not whole:
        b((-0.3, 1.5, 0.1), (0.1, 0.004, 0.002), "dark", 0.0, turned=(0, 0, 40))


def aprons(k, whole):
    """What the founders wore: aprons of leather on hooks, masks above, boots below. The last pair is far too large."""
    kit.FINE = 2.0
    b = k.box
    b((0, 1.72, -0.12), (1.0, 0.07, 0.025), "wood", 0.01)
    b((0, 2.12, -0.06), (1.0, 0.02, 0.13), "wood", 0.008)
    for x in (-0.95, 0.95):
        b((x, 1.06, -0.13), (0.035, 1.06, 0.03), "wood", 0.01)
    b((0, 0.17, 0.0), (1.0, 0.02, 0.17), "wood", 0.008)
    for i, x in enumerate((-0.7, -0.24, 0.22, 0.7)):
        k.cyl((x, 1.72, -0.1), (x, 1.74, 0.0), 0.014, "steel", n=6)
        if whole or i % 2 == 0:
            w = 0.2 if i < 3 else 0.24
            k.loft([[(x - q * w - 0.01, y, -0.07 + bulge), (x - q * w * 0.4, y, -0.02 + bulge * 1.8), (x + q * w * 0.5, y, -0.03 + bulge), (x + q * w, y, -0.07 + bulge), (x, y, -0.09)] for y, q, bulge in ((1.7, 0.35, 0.0), (1.45, 0.62, 0.02), (1.3, 1.0, 0.03), (0.95, 1.02, 0.05), (0.62 if i < 3 else 0.5, 1.08, 0.04))], ("tan", "brown5", "tan", "brown5")[i], 0.008)
        if i != 2:
            b((x, 2.26, -0.03), (0.095, 0.125, 0.02), "gun", 0.03, turned=(-8, 0, 0), steps=2)
            b((x, 2.3, -0.004), (0.06, 0.028, 0.012), "ice", 0.006, turned=(-8, 0, 0))
        big = 1.0 if i < 3 else 1.75
        for s in (-1, 1):
            fx = x + s * 0.075 * big
            b((fx, 0.19 + 0.05 * big, 0.03 * big), (0.048 * big, 0.045 * big, 0.115 * big), "dark" if i < 3 else "brown5", 0.02 * big, steps=2)
            k.cyl((fx, 0.19 + 0.06 * big, -0.04 * big), (fx, 0.19 + 0.21 * big, -0.045 * big), 0.05 * big, "dark" if i < 3 else "brown5", n=14)


def growth(k, whole):
    """A board on which the doctor drew how tall Orth is, from month to month. The last mark is above the board."""
    kit.FINE = 2.0
    b = k.box
    b((0, 1.32, -0.05), (0.5, 1.3, 0.02), "stencil", 0.008)
    for x in (-0.5, 0.5):
        b((x, 1.4, -0.04), (0.025, 1.4, 0.035), "wood", 0.008)
    for i in range(25):
        y = 0.1 + i * 0.1
        b((-0.4 + (0.03 if i % 5 else 0.06) / 2, y, -0.028), (0.03 if i % 5 else 0.07, 0.005, 0.002), "dark", 0.0)
    k.words("ORTH", (0.08, 0.36, -0.029), 0.2, "dark")
    for y, text, mat in ((1.82, "1", "dark"), (1.98, "2", "dark"), (2.2, "3", "red"), (2.48, "4", "red")):
        b((0.05, y, -0.028), (0.32, 0.009, 0.002), mat, 0.0, turned=(0, 0, 1.5))
        k.words(text, (0.42, y + 0.02, -0.029), 0.12, mat)
    b((0.08, 2.86, -0.02), (0.36, 0.014, 0.006), "red", 0.0, turned=(0, 0, -3))
    b((0.0, 2.7, -0.045), (0.52, 0.05, 0.03), "wood", 0.008)
    k.tube([(-0.3, 2.5, -0.02), (-0.33, 1.9, 0.02), (-0.27, 1.3, 0.0)], 0.007, "brass", n=5)
    b((0.0, 0.06, 0.16), (0.42, 0.06, 0.26), "gun", 0.015)
    b((0.0, 0.124, 0.16), (0.36, 0.004, 0.21), "rubber", 0.0)
    if not whole:
        for i in range(4):
            b((0.1 + 0.05 * i, 1.4 - 0.12 * i, -0.028), (0.3, 0.008, 0.002), "dark", 0.0, turned=(0, 0, 58))


def harness(k, whole):
    """The armour they forged for him stands on its stand: a breast of plates twice as wide as a man, a helmet with holes for horns."""
    kit.FINE = 2.0
    b = k.box
    b((0, 0.05, 0), (0.5, 0.05, 0.36), "wood", 0.015)
    k.cyl((0, 0.05, 0), (0, 2.1, 0), 0.05, "wood", n=10)
    b((0, 1.72, 0), (0.62, 0.045, 0.045), "wood", 0.012)
    ring = lambda y, w, d: [(w * math.cos(a), y, d * math.sin(a)) for a in (i * TAU / 16 for i in range(16))]  # noqa: E731
    k.loft([ring(1.02, 0.4, 0.28), ring(1.25, 0.5, 0.34), ring(1.5, 0.6, 0.38), ring(1.72, 0.5, 0.3), ring(1.8, 0.24, 0.2)], "iron", 0.012)
    for i in range(3):
        y = 0.96 - i * 0.13
        k.loft([ring(y - 0.08, 0.44 + i * 0.03, 0.31 + i * 0.02), ring(y + 0.07, 0.41 + i * 0.02, 0.29 + i * 0.02)], "steel" if i % 2 else "iron", 0.01)
    b((0, 1.4, 0.375), (0.05, 0.26, 0.03), "brass", 0.012, turned=(6, 0, 0))
    k.cyl((0, 1.45, 0.38), (0, 1.45, 0.45), 0.095, "coal" if whole else "dark", n=18)
    k.lathe((0, 1.45, 0.385), [(0, 0.1), (0, 0.15), (0.05, 0.14), (0.05, 0.1)], "brass", axis="z", n=20)
    for s in (-1, 1):
        if whole or s < 0:
            for i in range(3):
                k.lathe((s * (0.62 + i * 0.05), 1.74 - i * 0.13, 0), [(-0.05, 0.26 - i * 0.02), (0.07, 0.22 - i * 0.02), (0.12, 0.1), (0.13, 0)], "iron" if i % 2 == 0 else "steel", n=16)
        for y in (1.2, 1.4, 1.6):
            k.cyl((s * 0.3, y, 0.33), (s * 0.3, y, 0.37), 0.025, "brass", n=8)
    first = len(k.parts)
    k.lathe((0, 0, 0), [(0, 0.2), (0.16, 0.23), (0.3, 0.2), (0.38, 0.1), (0.4, 0)], "iron", n=18)
    b((0, 0.12, 0.2), (0.13, 0.022, 0.05), "dark", 0.004)
    b((0, 0.04, 0.215), (0.025, 0.08, 0.02), "brass", 0.008)
    for s in (-1, 1):
        k.cyl((s * 0.1, 0.28, 0.06), (s * 0.17, 0.4, 0.09), 0.065, "brass", n=12)
        k.cyl((s * 0.13, 0.33, 0.07), (s * 0.172, 0.405, 0.091), 0.05, "dark", n=12)
    k.put(first, turned("y", 0) if whole else turned("x", 62), (0, 1.98, 0) if whole else (0.55, 0.2, 0.42))


PLACES = {"hammer": [(hammer,)], "rolls": [(rolls,)], "coalheap": [(coal,)]}
PLACES |= {name: [(build, True), (build, False)] for name, build in (
    ("ladle", ladle), ("moulds", moulds), ("hooks", hooks), ("grinder", grinder), ("quench", quench), ("timeclock", timeclock), ("aprons", aprons), ("growth", growth), ("harness", harness))}
