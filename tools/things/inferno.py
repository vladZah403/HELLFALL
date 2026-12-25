"""What stands in hell (inside Blender): the gate with the horned skull, the throne, ribs of something huge, stakes. See things.py."""
import math

from goods import round_
from more import candle, skull
from stuff import rubble, spike


def horn(k, points, r, mat="bone"):
    """A tapering curve through the points, rings on it."""
    n = len(points) - 1
    for i in range(n):
        a, b = points[i], points[i + 1]
        k.cyl(a, b, r * (1 - i / n) + 0.02, mat, r2=r * (1 - (i + 1) / n) + 0.02, n=12, bevel=0.0)


def bent(a, b, c, n=9):
    """Points on a curve from a to c that is drawn to b."""
    return [tuple((1 - t) ** 2 * p + 2 * t * (1 - t) * q + t * t * w for p, q, w in zip(a, b, c)) for t in (i / n for i in range(n + 1))]


def hellgate(k):
    """A skull with horns, as large as a house, half in the rock; one goes in below its teeth. The wall is behind it at z = -0.5."""
    skull(k, (0, 5.35, -0.9), 23.0, 0, 3400)
    for s in (-1, 1):
        k.cyl((s * 0.64, 5.74, 0.5), (s * 0.65, 5.74, 0.79), 0.27, "hot", 0.25, n=16)  # fire in its eyes
        horn(k, bent((s * 1.35, 6.5, -0.2), (s * 3.6, 6.3, 0.3), (s * 3.9, 9.2, 0.7)), 0.46, "ore")
        horn(k, bent((s * 0.85, 7.0, -0.1), (s * 1.7, 7.8, 0.4), (s * 1.6, 9.0, 0.9)), 0.24, "ore")
        horn(k, bent((s * 1.5, 4.6, -0.1), (s * 2.7, 4.2, 0.6), (s * 2.4, 3.0, 1.0)), 0.26, "ore")
        k.box((s * 2.15, 0.25, -0.1), (0.62, 0.25, 0.5), "ore", 0.06)  # two pillars of what it has eaten
        k.box((s * 2.15, 2.15, -0.2), (0.42, 1.75, 0.36), "ore", 0.08)
        k.box((s * 2.15, 3.95, -0.12), (0.6, 0.16, 0.48), "ore", 0.06)
        for i in range(3):
            for j in range(2):
                skull(k, (s * 2.15 - 0.2 + j * 0.4, 0.85 + i * 1.0, 0.2), 2.3, (j * 2 - 1) * 14, 240)
        for y in (0.66, 3.7):
            k.box((s * 2.15, y, -0.16), (0.47, 0.05, 0.41), "gun", 0.012)
        spike(k, (s * 2.15, 4.08, 0.1), (s * 0.15, 1, 0.1), 0.9, 0.16, "gun", 6)
    k.box((0, 3.62, -0.2), (1.75, 0.2, 0.34), "ore", 0.06)
    for i in range(9):  # teeth over whoever goes in
        x = -1.44 + i * 0.36
        horn(k, [(x, 3.5, 0.02), (x * 0.98, 3.5 - (0.3 + 0.12 * (i % 3)) * 0.6, 0.08), (x * 0.95, 3.5 - (0.42 + 0.14 * (i % 3)), 0.1)], 0.13)


def rib(k):
    """One rib of something that lay down here; it bends to +z."""
    horn(k, bent((0, -0.1, 0), (0, 5.6, -0.9), (0, 6.2, 2.7), 12), 0.3)
    k.box((0, 0.08, 0), (0.5, 0.12, 0.45), "ore", 0.08)
    rubble(k, [(0.42, 0.1, 0.3, 0.14), (-0.4, 0.08, 0.36, 0.12), (0.1, 0.1, -0.5, 0.15), (-0.46, 0.09, -0.24, 0.13)], "ore")


def throne(k):
    """A chair for somebody three metres tall."""
    b = k.box
    b((0, 0.12, 0), (1.15, 0.12, 0.95), "ore", 0.04)
    b((0, 0.62, 0.05), (0.8, 0.4, 0.62), "ore", 0.04)
    b((0, 1.05, 0.1), (0.78, 0.05, 0.66), "red", 0.03)
    b((0, 2.3, -0.52), (0.72, 1.5, 0.12), "ore", 0.04)
    b((0, 2.3, -0.39), (0.5, 1.1, 0.03), "red", 0.02)
    for s in (-1, 1):
        b((s * 0.88, 1.0, 0.05), (0.13, 0.75, 0.62), "ore", 0.03)
        b((s * 0.88, 1.8, 0.1), (0.18, 0.07, 0.72), "bone", 0.03)
        skull(k, (s * 0.88, 2.0, 0.72), 2.1, 0, 420)
        for i in range(5):  # ribs round the back
            horn(k, bent((s * 0.6, 1.5 + i * 0.5, -0.5), (s * 1.5, 1.7 + i * 0.52, -0.4), (s * 1.25, 2.1 + i * 0.55, 0.15), 6), 0.075)
        horn(k, bent((s * 0.5, 3.7, -0.5), (s * 1.7, 4.0, -0.4), (s * 1.5, 5.1, -0.1)), 0.17, "ore")
        candle(k, (s * 1.05, 0.24, 0.8), 0.05, 0.3)
        candle(k, (s * 0.88, 0.24, 0.88), 0.04, 0.2)
    skull(k, (0, 4.05, -0.4), 6.2, 0, 900)
    for s in (-1, 1):
        k.cyl((s * 0.171, 4.155, -0.08), (s * 0.174, 4.155, 0.056), 0.075, "hot", 0.07, n=12)
    for i in range(7):
        a = (i - 3) * 0.32
        skull(k, (math.sin(a) * 0.95, 0.36, 0.55 + math.cos(a) * 0.38), 1.5, math.degrees(a), 240)


def stake(k, whole):
    """A stake with three heads on it, chains round it."""
    k.cyl((0, 0, 0), (0.02, 2.5 if whole else 0.9, 0), 0.075, "wood", r2=0.05, n=9)
    rubble(k, [(0.16, 0.06, 0.08, 0.1), (-0.12, 0.06, 0.12, 0.09), (0.0, 0.06, -0.17, 0.1), (-0.17, 0.05, -0.06, 0.08)], "ore")
    if whole:
        spike(k, (0.02, 2.45, 0), (0, 1, 0), 0.55, 0.05, "gun", 6)
        for y, yaw, s in ((2.32, 0, 1.75), (1.92, 40, 1.6), (1.56, -35, 1.6)):
            _, _, z = round_(0.06, math.radians(yaw))
            skull(k, (math.sin(math.radians(yaw)) * 0.07, y, z), s, yaw, 380)
        k.box((0, 2.12, 0), (0.46, 0.035, 0.035), "wood", 0.008, turned=(0, 0, 7))
        for s in (-1, 1):
            k.cyl((s * 0.4, 2.12 - s * 0.05, 0), (s * 0.4, 1.5, 0.02), 0.012, "gun", n=6)
            skull(k, (s * 0.4, 1.42, 0.02), 1.3, s * 20, 300)
        k.cyl((0, 0.05, 0), (0, 1.3, 0), 0.082, "meat", r2=0.07, n=9)
    else:
        skull(k, (0.35, 0.09, 0.2), 1.6, 60, 380)
        skull(k, (-0.3, 0.09, 0.32), 1.5, -30, 380)
        k.cyl((-0.6, 0.05, -0.2), (0.7, 0.08, -0.34), 0.06, "wood", n=9)


PLACES = {"hellgate": [(hellgate,)], "rib": [(rib,)], "throne": [(throne,)], "stake": [(stake, True), (stake, False)]}
