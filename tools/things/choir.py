"""What the brothers of the cathedral left (inside Blender): the bell that fell, the font, where they preached, wrote and prayed.
See things.py. The face looks to +z."""
import math

import kit
from church import BOOKS, arch, boards
from more import candle, skull
from stuff import rubble, spike, turned

TAU = math.tau


def bell(k, whole):
    """It fell through the floor of the tower and stands on its rim, a piece broken out; the yoke lies on it."""
    kit.FINE = 2.0
    a0 = 1.15  # where the crack is
    n = 30
    rim = lambda i: 0.0 if whole and abs(i - 4) > 2 else (0.0 if not whole and i % 5 else 0.2 * (3 - abs(i - 4)) if whole else 0.1)  # noqa: E731
    rows = ((0.02, 0.78), (0.1, 0.8), (0.2, 0.74), (0.34, 0.66), (0.42, 0.665), (0.46, 0.63), (0.78, 0.55), (1.08, 0.49), (1.13, 0.505), (1.18, 0.48), (1.3, 0.42), (1.37, 0.27), (1.4, 0.05))
    if not whole:
        rows = rows[:6]
    ring = lambda y, r, up: [(math.cos(i * TAU / n + a0) * r, max(y, rim(i) if up else y), math.sin(i * TAU / n + a0) * r) for i in range(n)]  # noqa: E731
    k.loft([ring(y, r, j < 5) for j, (y, r) in enumerate(rows)] + ([ring(y, r - 0.07, j < 2) for j, (y, r) in enumerate(((0.44, 0.66), (0.2, 0.72), (0.02, 0.76)))] if not whole else []), "brass", 0.004)
    if not whole:
        rubble(k, [(0.7 * math.cos(i * 1.1), 0.06, 0.62 * math.sin(i * 1.1), 0.09 + 0.02 * (i % 3)) for i in range(7)], "brass", 0.6)
        return
    k.tube([(math.cos(4 * TAU / n + a0) * 0.655, 0.42, math.sin(4 * TAU / n + a0) * 0.655), (math.cos(3.6 * TAU / n + a0) * 0.6, 0.64, math.sin(3.6 * TAU / n + a0) * 0.6), (math.cos(4.4 * TAU / n + a0) * 0.55, 0.84, math.sin(4.4 * TAU / n + a0) * 0.55), (math.cos(4.0 * TAU / n + a0) * 0.51, 1.04, math.sin(4.0 * TAU / n + a0) * 0.51)], 0.014, "dark", n=6)
    k.lathe((0, 0.01, 0), [(0, 0.001), (0, 0.68), (0.4, 0.58), (1.0, 0.44), (1.2, 0.001)], "dark", n=20)
    for i in range(8):  # crosses round its waist
        first = len(k.parts)
        k.box((0, 0.76, 0.562), (0.016, 0.12, 0.012), "gold", 0.004)
        k.box((0, 0.8, 0.556), (0.06, 0.016, 0.012), "gold", 0.004)
        k.put(first, turned("y", i * 45 + 10))
    for s in (-1, 1):
        k.tube([(s * 0.05, 1.38, 0), (s * 0.13, 1.47, 0), (s * 0.12, 1.57, 0), (0, 1.6, 0)], 0.032, "brass", n=8)
    k.box((0.1, 1.68, 0.02), (0.62, 0.09, 0.1), "wood", 0.016, turned=(0, 14, 7))
    for x in (-0.3, 0.45):
        k.box((x, 1.65 + x * 0.12, 0.02 - x * 0.24), (0.035, 0.105, 0.115), "gun", 0.008, turned=(0, 14, 7))
    k.tube([(0.66, 1.72, -0.12), (0.8, 1.2, -0.1), (0.86, 0.4, 0.1), (0.8, 0.04, 0.4), (0.4, 0.03, 0.82), (0.0, 0.03, 0.86)], 0.024, "drab", n=7)
    rubble(k, [(0.86 * math.cos(i * 0.9 + 0.4), 0.05, 0.84 * math.sin(i * 0.9 + 0.4), 0.05 + 0.025 * (i % 3)) for i in range(7)], "stone", 0.3)


def font(k, whole):
    """A basin of stone on a foot; what is in it is not water."""
    kit.FINE = 2.0
    k.box((0, 0.05, 0), (0.42, 0.05, 0.42), "stone", 0.012)
    k.lathe((0, 0.1, 0), [(0, 0.34), (0.05, 0.33), (0.08, 0.24), (0.14, 0.18), (0.4, 0.15), (0.46, 0.2), (0.5, 0.001)], "stone", n=8)
    for i in range(4):
        first = len(k.parts)
        arch(k, 0, 0.18, 0.2, 0.07, 0.32, "stone", 0.012)
        k.put(first, turned("y", i * 90))
    if not whole:
        rubble(k, [(0.4 * math.cos(i * 1.2), 0.1 + 0.4 * (i == 0), 0.4 * math.sin(i * 1.2) * (i > 0), 0.1 + 0.02 * (i % 3)) for i in range(7)], "stone", 0.9)
        return
    k.lathe((0, 0.56, 0), [(0, 0.12), (0.04, 0.22), (0.14, 0.4), (0.26, 0.47), (0.32, 0.48), (0.34, 0.46), (0.34, 0.4), (0.26, 0.37), (0.22, 0.001)], "stone", n=24)
    k.cyl((0, 0.8, 0), (0, 0.85, 0), 0.385, "meat", n=24)
    for i in range(8):
        a = i * TAU / 8 + 0.2
        if i % 2:
            skull(k, (math.cos(a) * 0.45, 0.76, math.sin(a) * 0.45), 0.85, 90 - math.degrees(a), 240)
        else:
            k.box((math.cos(a) * 0.465, 0.74, math.sin(a) * 0.465), (0.05, 0.05, 0.012), "gold", 0.006, turned=(0, 90 - math.degrees(a), 0))
    for a, long in ((0.9, 0.4), (2.0, 0.26), (3.9, 0.34), (5.3, 0.2)):  # it ran over
        k.tube([(math.cos(a) * 0.42, 0.9, math.sin(a) * 0.42), (math.cos(a) * 0.49, 0.89, math.sin(a) * 0.49), (math.cos(a) * 0.485, 0.8, math.sin(a) * 0.485), (math.cos(a) * (0.485 - long * 0.5), 0.9 - long, math.sin(a) * (0.485 - long * 0.5))], 0.016, "meat", n=6)
    k.grown([((0.1, 0.84, 0.05), (0.2, 0.94, 0.12), 0.03, 0.026), ((0.2, 0.94, 0.12), (0.29, 0.99, 0.17), 0.026, 0.022)] + [((0.29, 0.99, 0.17), (0.36 + 0.02 * j, 1.0 - 0.035 * j, 0.14 + 0.045 * j), 0.011, 0.008) for j in range(4)], "face", voxel=0.007, faces=500, soft=2)  # a hand


def pulpit(k, whole):
    """Three steps up to where one preached; an eagle of bone carries the book."""
    kit.FINE = 2.0
    b = k.box
    b((0, 0.06, 0), (0.62, 0.06, 0.62), "wood", 0.014)
    if not whole:
        b((-0.4, 0.42, 0.3), (0.3, 0.36, 0.03), "wood", 0.01, turned=(-14, 24, 6))
        boards(k, [(0.2, 0.3, 0.5, 20, 10), (-0.2, -0.3, 0.46, -40, 4), (0.4, -0.2, 0.4, 75, 0), (0.1, 0.5, 0.3, 5, 0)])
        return
    k.lathe((0, 0.1, 0), [(0, 0.36), (0.06, 0.34), (0.12, 0.2), (0.5, 0.16), (0.6, 0.3), (0.7, 0.52), (0.72, 0.001)], "wood", n=8)
    for i in range(6):  # five walls of six, the back is open
        first = len(k.parts)
        if i != 3:
            b((0, 1.26, 0.47), (0.27, 0.44, 0.022), "wood", 0.008)
            arch(k, 0, 0.92, 0.5, 0.15, 0.62, "gold" if i == 0 else "wood", 0.014)
            if i in (0, 1, 5):
                skull(k, (0, 1.2, 0.515), 1.2, 0, 300)
            b((0, 1.72, 0.48), (0.3, 0.032, 0.065), "wood", 0.012)
            b((0, 0.84, 0.48), (0.29, 0.03, 0.05), "wood", 0.01)
        k.cyl((0.272, 0.8, 0.472), (0.272, 1.76, 0.472), 0.036, "wood", n=8)
        spike(k, (0.272, 1.76, 0.472), (0, 1, 0), 0.12, 0.04, "gold", 6)
        k.put(first, turned("y", i * 60))
    b((0, 1.86, 0.5), (0.24, 0.018, 0.17), "wood", 0.008, turned=(24, 0, 0))
    for s in (-1, 1):
        b((s * 0.1, 1.895, 0.5), (0.1, 0.016, 0.14), "bone6", 0.004, turned=(24, 0, s * -5))
        for j in range(5):
            b((s * 0.1, 1.965 - j * 0.026, 0.41 + j * 0.044), (0.07, 0.003, 0.006), "dark", 0.0, turned=(24, 0, s * -5))
        k.horn([(s * 0.1, 1.76, 0.56), (s * 0.3, 1.86, 0.55), (s * 0.44, 2.04, 0.5), (s * 0.48, 2.2, 0.44)], (0.04, 0.035, 0.022, 0.006), "bone", n=7)
    b((0, 0.98, 0.52), (0.09, 0.16, 0.004), "crimson", 0.003)
    for x, h in ((-0.27, 0.16), (0.27, 0.1)):
        candle(k, (x, 1.76, 0.42), 0.03, h)
    for i in range(3):
        b((0, 0.12 + i * 0.2, -0.62 + i * 0.13), (0.26, 0.03, 0.12), "wood", 0.01)


def lectern(k, whole):
    """A desk to stand at; somebody has written over every page."""
    kit.FINE = 2.0
    b = k.box
    b((0, 0.04, 0), (0.32, 0.04, 0.27), "wood", 0.012)
    if not whole:
        k.cyl((0, 0.08, 0), (0.05, 0.42, 0.03), 0.05, "wood", n=8)
        b((0.3, 0.12, 0.3), (0.33, 0.022, 0.24), "wood", 0.008, turned=(14, 30, 12))
        boards(k, [(-0.2, 0.24, 0.26, 50, 0), (0.1, -0.24, 0.3, -20, 0)])
        return
    k.lathe((0, 0.08, 0), [(0, 0.12), (0.05, 0.1), (0.1, 0.05), (0.4, 0.045), (0.46, 0.08), (0.52, 0.045), (0.92, 0.05), (0.98, 0.1), (1.0, 0.001)], "wood", n=10)
    b((0, 1.16, 0.0), (0.36, 0.022, 0.27), "wood", 0.008, turned=(28, 0, 0))
    b((0, 1.06, 0.255), (0.36, 0.035, 0.02), "wood", 0.006, turned=(28, 0, 0))
    first = len(k.parts)
    b((0, 0.012, 0), (0.3, 0.012, 0.2), "crimson", 0.004)
    for s in (-1, 1):
        k.loft([[(s * 0.004, 0.024, z), (s * 0.08, 0.062, z), (s * 0.2, 0.052, z), (s * 0.28, 0.03, z), (s * 0.28, 0.022, z), (s * 0.004, 0.016, z)][::s] for z in (-0.185, 0.185)], "bone6", 0.0)
        for j in range(8):
            b((s * 0.15, 0.0605, -0.15 + j * 0.043), (0.1 - 0.02 * (j * 3 % 4 == 1), 0.002, 0.006), "dark" if (j + s) % 5 else "crimson", 0.0, turned=(0, 0, s * -4))
    k.box((0.05, 0.05, 0.24), (0.012, 0.004, 0.09), "crimson", 0.0)
    k.put(first, turned("x", 28), (0, 1.18, -0.0))
    k.cyl((0.3, 1.2, -0.17), (0.36, 1.46, -0.22), 0.007, "bone", 0.002, n=6)
    for s, h in ((-1, 0.17), (1, 0.1)):
        k.tube([(s * 0.33, 1.12, -0.1), (s * 0.44, 1.12, -0.1), (s * 0.46, 1.2, -0.1)], 0.012, "gun", n=6)
        k.cyl((s * 0.46, 1.2, -0.1), (s * 0.46, 1.215, -0.1), 0.05, "gun", n=10)
        candle(k, (s * 0.46, 1.215, -0.1), 0.028, h)


def monk(k, whole):
    """He knelt down and did not get up again: a robe, folded hands of bone, under the hood a skull."""
    kit.FINE = 2.0
    fold = lambda y, w, d, z, deep=0.05: [(math.cos(i * TAU / 26) * w * (1 + deep * math.sin(i * TAU / 26 * 9 + y * 3)), y, z + math.sin(i * TAU / 26) * d * (1 + deep * math.sin(i * TAU / 26 * 9 + y * 3))) for i in range(26)]  # noqa: E731
    k.loft([fold(0.0, 0.4, 0.5, -0.08, 0.09), fold(0.05, 0.38, 0.48, -0.08, 0.09), fold(0.2, 0.32, 0.4, -0.06, 0.08), fold(0.42, 0.24, 0.26, 0.0, 0.06), fold(0.62, 0.2, 0.17, 0.05, 0.04), fold(0.84 if whole else 0.7, 0.23, 0.16, 0.08, 0.02)] + ([fold(1.0, 0.17, 0.13, 0.1, 0.0), fold(1.06, 0.08, 0.08, 0.12, 0.0)] if whole else []), "fur", 0.0)
    k.tube([(0.22, 0.56, 0.1), (0.1, 0.55, 0.225), (-0.1, 0.55, 0.225), (-0.21, 0.56, 0.1)], 0.02, "drab", n=7)
    k.tube([(0.06, 0.55, 0.235), (0.08, 0.36, 0.29), (0.07, 0.16, 0.36)], 0.016, "drab", n=7)
    if not whole:
        skull(k, (0.42, 0.09, 0.36), 1.2, 40, 420)
        rubble(k, [(0.3, 0.05, 0.5, 0.05), (-0.36, 0.04, 0.44, 0.04)], "bone", 0.5)
        return
    for s in (-1, 1):
        k.horn([(s * 0.2, 0.93, 0.08), (s * 0.27, 0.72, 0.16), (s * 0.17, 0.72, 0.32), (s * 0.06, 0.82, 0.38)], (0.09, 0.09, 0.085, 0.08), "fur", n=10)
        for j in range(4):
            k.cyl((s * 0.03, 0.83 + j * 0.012, 0.42 - j * 0.012), (s * 0.006, 0.99 - j * 0.02, 0.47 - j * 0.022), 0.011, "bone", 0.007, n=6)
    first = len(k.parts)
    skull(k, (0, 0, 0), 1.25, 0, 520, eyes="ruby")
    k.put(first, turned("x", 24), (0, 1.13, 0.24))
    k.loft([[(math.cos(a) * w, y + math.sin(a) * h, z) for a in (i * TAU / 16 for i in range(16))] for y, z, w, h in ((1.12, 0.27, 0.13, 0.155), (1.13, 0.2, 0.15, 0.17), (1.14, 0.1, 0.145, 0.165), (1.12, 0.0, 0.1, 0.12), (1.06, -0.09, 0.03, 0.04))] +
           [[(math.cos(a) * w, y + math.sin(a) * h, z) for a in (i * TAU / 16 for i in range(16))] for y, z, w, h in ((1.12, 0.12, 0.11, 0.13), (1.12, 0.265, 0.105, 0.13))], "fur", 0.0)
    for i in range(12):  # a rosary
        t = i / 11
        k.lathe((0.05 * math.cos(t * 6) + 0.02, 0.8 - 0.3 * math.sin(t * math.pi), 0.42 + 0.03 * math.sin(t * 5)), [(-0.012, 0.001), (0, 0.013), (0.012, 0.001)], "ruby" if i % 6 == 3 else "gold", n=6)
    candle(k, (0.3, 0.0, 0.46), 0.04, 0.13)
    candle(k, (-0.32, 0.0, 0.42), 0.035, 0.07)


def robes(k, whole):
    """A rail with the habits of the brothers; one of them is not empty."""
    kit.FINE = 2.0
    b = k.box
    b((0, 1.86, -0.14), (0.9, 0.07, 0.025), "wood", 0.01)
    b((0, 1.98, -0.1), (0.94, 0.025, 0.12), "wood", 0.01)
    b((0, 0.42, -0.05), (0.86, 0.03, 0.17), "wood", 0.01)
    for x in (-0.86, 0.86):
        b((x, 1.0, -0.12), (0.035, 1.0, 0.045), "wood", 0.01)
        b((x, 0.2, -0.05), (0.035, 0.2, 0.16), "wood", 0.01)
    for i, (x, mat, low) in enumerate(((-0.6, "fur", 0.6), (-0.2, "crimson", 0.55), (0.22, "fur", 0.62), (0.62, "crimson", 0.85))):
        k.tube([(x, 1.86, -0.12), (x, 1.84, 0.0), (x, 1.9, 0.02)], 0.012, "gun", n=6)
        if not whole and i in (1, 3):
            continue
        fold = lambda y, w, d, x=x, i=i: [(x + math.cos(a) * w * (1 + 0.1 * math.sin(a * 7 + i)), y, 0.0 + math.sin(a) * d * (1 + 0.16 * math.sin(a * 7 + i))) for a in (j * TAU / 21 for j in range(21))]  # noqa: E731
        k.loft([fold(low, 0.18, 0.1), fold(low + 0.3, 0.165, 0.09), fold(1.3, 0.15, 0.08), fold(1.56, 0.17, 0.08), fold(1.7, 0.1, 0.07), fold(1.8, 0.035, 0.03)], mat, 0.0)
        for s in (-1, 1):
            k.horn([(x + s * 0.13, 1.6, 0.01), (x + s * 0.19, 1.3, 0.05), (x + s * 0.17, 1.02, 0.07)], (0.055, 0.06, 0.07), mat, n=8)
        k.tube([(x - 0.15, 1.24, 0.06), (x, 1.21, 0.1), (x + 0.15, 1.24, 0.06)], 0.014, "drab", n=6)
        k.tube([(x + 0.04, 1.21, 0.1), (x + 0.06, 1.0, 0.115), (x + 0.05, 0.86, 0.12)], 0.011, "drab", n=6)
        if mat == "crimson":
            b((x, 1.5, 0.088), (0.012, 0.1, 0.006), "gold", 0.003)
            b((x, 1.53, 0.09), (0.045, 0.012, 0.006), "gold", 0.003)
    if whole:
        skull(k, (0.24, 1.72, 0.09), 1.1, 10, 420)
    for i, x in enumerate((-0.62, -0.42, 0.0, 0.18, 0.56)):  # sandals below
        b((x, 0.47, 0.0), (0.045, 0.014, 0.12), "wood", 0.006, turned=(0, 6 * (i % 3) - 6, 0))
        k.tube([(x - 0.045, 0.48, 0.04), (x, 0.53, 0.05), (x + 0.045, 0.48, 0.04)], 0.009, "rust", n=5)


def old_head(k, at, s, yaw, eyes=None):
    """A skull among hundreds: no jaw, a row of teeth in one piece."""
    first = len(k.parts)
    o = k.grown([((0, 0.04, -0.036), (0, 0.037, 0.0), 0.066, 0.06), ((0, -0.006, 0.036), (0, -0.034, 0.052), 0.031, 0.026)] + [((q * 0.055, -0.004, 0.02), (q * 0.03, -0.02, 0.054), 0.014, 0.013) for q in (-1, 1)], "bone6", voxel=0.0055, faces=99999, soft=2)
    k.hollow(o, [((q * 0.0265, 0.008, 0.07), (0.021, 0.018, 0.034), True) for q in (-1, 1)] + [((0, -0.017, 0.084), (0.0095, 0.0125, 0.02), True)])
    k.fewer(o, 130)
    k.box((0, -0.0585, 0.062), (0.024, 0.008, 0.012), "bone5", 0.0)
    if eyes:
        for q in (-1, 1):
            k.box((q * 0.0265, 0.006, 0.05), (0.008, 0.008, 0.008), eyes, 0.0)
    k.put(first, [[c * s for c in row] for row in turned("y", yaw)], at)


def ossuary(k, whole):
    """A wall of skulls and long bones, stacked as wood is stacked."""
    kit.FINE = 2.0
    b = k.box
    b((0, 0.06, 0), (0.96, 0.06, 0.3), "stone", 0.012)
    b((0, 0.9 if whole else 0.45, -0.25), (0.94, 0.86 if whole else 0.4, 0.04), "dark", 0.004)
    high = 5 if whole else 2
    for x in (-0.9, 0.9):
        b((x, 0.95 if whole else 0.5, 0), (0.06, 0.86 if whole else 0.4, 0.28), "stone", 0.012)
    for r in range(high):
        y = 0.2 + r * 0.33
        for i in range(13):  # ends of bones
            x = -0.8 + i * 0.133 + 0.02 * (r % 2)
            for q in range(2):
                if abs(x) < 0.84:
                    k.cyl((x, y + q * 0.075 - 0.03, -0.2), (x, y + q * 0.075 - 0.03, 0.13 + 0.02 * ((i * 7 + q * 3 + r) % 3)), 0.046, "bone", n=5)
        for i in range(8):
            if (i * 5 + r * 3) % 11 != 4:
                old_head(k, (-0.73 + i * 0.208 + 0.02 * (r % 2), y + 0.19, 0.12), 1.05, (i * 37 + r * 11) % 24 - 12, eyes="ruby" if whole and (r, i) == (2, 4) else None)
    if whole:
        b((0, 1.86, 0), (1.0, 0.05, 0.33), "stone", 0.014)
        for i, (x, h) in enumerate(((-0.7, 0.14), (-0.58, 0.08), (0.1, 0.17), (0.22, 0.09), (0.74, 0.12))):
            candle(k, (x, 1.9, 0.1), 0.034, h, i != 1)
    else:
        rubble(k, [(-0.5, 0.06, 0.5, 0.06), (0.1, 0.05, 0.55, 0.05), (0.6, 0.06, 0.48, 0.07)], "bone", 0.2)
        for x, z in ((-0.3, 0.45), (0.36, 0.5)):
            skull(k, (x, 0.1, z), 1.1, 30 * x * 3, 240)


def penance(k, whole):
    """What they did to themselves with: scourges, a spiked collar, a bowl, a board to kneel on."""
    kit.FINE = 2.0
    b = k.box
    b((0, 1.3, -0.12), (0.72, 0.42, 0.025), "wood", 0.01)
    for y in (0.9, 1.7):
        b((0, y, -0.09), (0.78, 0.04, 0.035), "rust", 0.008)
    b((0, 0.05, 0.22), (0.5, 0.05, 0.24), "wood", 0.012)
    for i in range(9):  # nails to kneel on
        for j in range(3):
            k.cyl((-0.4 + i * 0.1, 0.1, 0.1 + j * 0.12), (-0.4 + i * 0.1, 0.155, 0.1 + j * 0.12), 0.012, "steel", 0.002, n=5)
    k.lathe((0, 0.104, 0.22), [(0, 0.001), (0.004, 0.16), (0.001, 0.2)], "meat", n=14)
    for n_, x in enumerate((-0.5, -0.2, 0.42)):
        if not whole and n_ != 1:
            continue
        k.cyl((x, 1.66, -0.02), (x, 1.36, 0.0), 0.022, "wood", n=8)
        k.lathe((x, 1.36, 0.0), [(-0.03, 0.02), (0, 0.032), (0.03, 0.02)], "gun", n=8)
        for j in range(5):
            dx = (j - 2) * 0.05
            k.tube([(x, 1.35, 0.0), (x + dx * 0.6, 1.15, 0.03 + 0.01 * (j % 2)), (x + dx, 0.95 - 0.05 * (j % 3), 0.02)], 0.009, "dark", n=5)
            spike(k, (x + dx, 0.95 - 0.05 * (j % 3), 0.02), (0, -1, 0.1), 0.05, 0.017, "steel", 5)
    if whole:
        k.tube([(0.1 + 0.13 * math.cos(i * TAU / 12), 1.42 + 0.13 * math.sin(i * TAU / 12), -0.05) for i in range(13)], 0.024, "gun", n=7, smooth=1)
        for i in range(12):
            a = i * TAU / 12
            spike(k, (0.1 + 0.13 * math.cos(a), 1.42 + 0.13 * math.sin(a), -0.05), (math.cos(a), math.sin(a), 0.4), 0.07, 0.014, "steel", 5)
    for x in (-0.68, 0.68):
        k.tube([(x, 1.7, -0.05), (x, 1.8, 0.04), (x, 1.88, 0.02)], 0.014, "gun", n=6)
        k.cyl((x, 1.88, 0.02), (x, 1.895, 0.02), 0.05, "gun", n=10)
        candle(k, (x, 1.895, 0.02), 0.032, 0.12 + 0.05 * (x > 0), whole)


PLACES = {name: [(build, True), (build, False)] for name, build in (
    ("bell", bell), ("font", font), ("pulpit", pulpit), ("lectern", lectern), ("monk", monk), ("robes", robes), ("ossuary", ossuary), ("penance", penance))}
