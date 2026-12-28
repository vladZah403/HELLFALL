"""What stands in hell (inside Blender): the wall with the names, the scales, the tree of bones, the mouth, the heart, the bench where
bones are put together, the post with chains. See things.py. The face looks to +z."""
import math

import kit
from choir import old_head
from church import boards
from more import candle
from stuff import rubble, turned

TAU = math.tau
NAMES = ("KAROV", "LINDT", "ORSON", "BRAUN", "MIRTA", "SOKOL", "WEISS", "ADAMS", "NOVAK", "REIN", "FALK", "HOLM")


def names(k, whole):
    """A slab of black stone with twelve names cut into it, eleven bleed; under them there is room for one more."""
    kit.FINE = 2.0
    b = k.box
    b((0, 0.07, 0.02), (0.78, 0.07, 0.24), "rock5", 0.03)
    if not whole:
        k.loft([[(-0.66, 0.14, z), (0.66, 0.14, z), (0.66, 0.6, z), (0.3, 0.86, z), (0.02, 0.62, z), (-0.3, 0.98, z), (-0.66, 0.72, z)] for z in (-0.1, 0.06)][::-1], "rock5", 0.01)
        rubble(k, [(-0.4, 0.08, 0.42, 0.13), (0.1, 0.09, 0.5, 0.15), (0.5, 0.07, 0.4, 0.11), (0.3, 0.06, 0.66, 0.09)], "rock5")
        return
    k.loft([[(-0.68, 0.14, z), (0.68, 0.14, z), (0.68, 1.86, z), (0.4, 2.08, z), (0.0, 2.2, z), (-0.4, 2.08, z), (-0.68, 1.86, z)] for z in (-0.1, 0.06)][::-1], "rock5", 0.014)
    for s in (-1, 1):
        k.horn([(s * 0.7, 0.14, 0.0), (s * 0.82, 0.9, 0.02), (s * 0.78, 1.7, 0.04), (s * 0.5, 2.24, 0.1), (s * 0.24, 2.4, 0.2)], [0.09, 0.075, 0.065, 0.045, 0.008], "horn5", n=8)
    old_head(k, (0, 1.97, 0.07), 1.7, 0, "ruby")
    for n, name in enumerate(NAMES):
        x, y = (-0.33, 0.33)[n % 2], 1.64 - (n // 2) * 0.17
        k.words(name, (x, y, 0.066), 0.115, "crimson" if n != 11 else "bone5", deep=0.004)
        if n % 3 == 0:
            k.box((x - 0.12 + 0.03 * n, y - 0.1, 0.064), (0.007, 0.06, 0.003), "crimson", 0.0)
    k.words("13", (0, 0.56, 0.066), 0.17, "ruby", deep=0.004)
    b((0, 0.42, 0.066), (0.3, 0.008, 0.004), "ruby", 0.0)
    for x, h in ((-0.6, 0.16), (-0.44, 0.09), (0.46, 0.2), (0.62, 0.11)):
        candle(k, (x, 0.14, 0.18), 0.032, h)


def scales(k, whole):
    """The scales where they were judged: a heart weighs more than a skull."""
    kit.FINE = 3.0
    b = k.box
    k.lathe((0, 0, 0), [(0, 0.44), (0.09, 0.44), (0.14, 0.32), (0.22, 0.3), (0.28, 0.12)], "rock5", bevel=0.008, n=8)
    if not whole:
        k.horn([(0, 0.26, 0), (0.05, 0.6, 0.02), (0.02, 0.9, 0.04)], [0.09, 0.08, 0.05], "bone6")
        k.lathe((0.6, 0.05, 0.3), [(0, 0.02), (0.02, 0.2), (0.1, 0.3), (0.12, 0.31), (0.1, 0.28)], "gun", n=16)
        rubble(k, [(-0.4, 0.06, 0.3, 0.1), (0.2, 0.05, 0.5, 0.08)], "rock5")
        return
    for j in range(9):  # a spine carries them
        y = 0.3 + j * 0.2
        k.lathe((0.02 * math.sin(j * 1.4), y, 0), [(0, 0.05), (0.03, 0.09), (0.1, 0.075), (0.15, 0.095), (0.18, 0.05)], "bone6", n=10)
        for s in (-1, 1):
            k.horn([(s * 0.06, y + 0.08, -0.02), (s * 0.17, y + 0.1, -0.05), (s * 0.22, y + 0.03, -0.08)], [0.028, 0.02, 0.004], "bone5", n=6)
    old_head(k, (0, 2.24, 0.02), 2.0, 0, "amber")
    first = len(k.parts)
    k.horn([(-1.0, 0.1, 0), (-0.6, 0.0, 0), (0, 0.04, 0), (0.6, 0.0, 0), (1.0, 0.1, 0)], [0.012, 0.05, 0.075, 0.05, 0.012], "horn5")
    k.put(first, turned("z", -11), (0, 2.02, 0.02))
    for x, top, y in ((-0.96, 2.2, 1.26), (0.96, 1.84, 0.7)):
        for i in range(3):
            a = i * TAU / 3 + 0.4
            k.cyl((x, top, 0.02), (x + math.cos(a) * 0.3, y + 0.1, 0.02 + math.sin(a) * 0.3), 0.009, "gun", n=5)
        k.lathe((x, y, 0.02), [(0, 0.001), (0.0, 0.1), (0.04, 0.24), (0.1, 0.33), (0.115, 0.33), (0.06, 0.22), (0.03, 0.001)], "gun", n=20)
    old_head(k, (-0.96, 1.4, 0.04), 1.7, 25)
    k.grown([((0.92, 0.88, 0.02), (1.0, 0.94, 0.03), 0.13, 0.12), ((0.96, 0.8, 0.03), (0.96, 0.76, 0.03), 0.08, 0.05), ((1.0, 1.0, 0.02), (1.06, 1.1, 0.0), 0.04, 0.035), ((0.9, 1.0, 0.02), (0.88, 1.12, 0.03), 0.045, 0.035)], "meat", voxel=0.014, faces=900)
    for q in (0, 1):
        b((0.9 + q * 0.12, 0.72 - q * 0.02, 0.33), (0.007, 0.06 + q * 0.03, 0.004), "crimson", 0.0)


def bonetree(k):
    """It grew where the dead were thrown: a trunk of spines, on its branches heads that still glow."""
    kit.FINE = 4.0
    k.grown([((math.cos(a) * 0.16, 0.12, math.sin(a) * 0.16), (math.cos(a) * 0.62, 0.0, math.sin(a) * 0.56), 0.1, 0.035) for a in (0.3, 1.5, 2.6, 3.9, 5.2)] + [((0, 0.05, 0), (0.05, 0.9, 0.03), 0.24, 0.15), ((0.05, 0.9, 0.03), (-0.04, 1.7, 0.0), 0.15, 0.12)], "bone5", voxel=0.03, faces=1500, ripple=0.012)
    limbs = (((-0.04, 1.6, 0), (-0.5, 2.1, 0.1), (-0.95, 2.35, 0.1), (-1.15, 2.8, 0.0)), ((-0.04, 1.65, 0), (0.4, 2.2, -0.1), (0.85, 2.3, -0.1), (1.2, 2.75, 0.05)), ((-0.03, 1.7, 0), (-0.1, 2.4, 0.05), (0.15, 2.9, 0.1), (0.05, 3.45, 0.0)),
             ((0.0, 1.35, 0.05), (0.35, 1.6, 0.35), (0.62, 1.66, 0.52), (0.8, 1.95, 0.6)), ((-0.02, 1.4, 0), (-0.4, 1.6, -0.35), (-0.7, 1.75, -0.5), (-0.86, 2.1, -0.52)))
    for way in limbs:
        k.horn(way, [0.1, 0.065, 0.045, 0.008], "bone6", n=8)
        for (ax, ay, az), (bx, by, bz) in zip(way[1:], way[2:]):
            for t in (0.2, 0.7):
                x, y, z = ax + (bx - ax) * t, ay + (by - ay) * t, az + (bz - az) * t
                k.horn([(x, y, z), (x + 0.1, y + 0.16, z + 0.07), (x + 0.12, y + 0.32, z + 0.05)], [0.026, 0.016, 0.003], "bone6", n=5)
    for i, (x, y, z, long) in enumerate(((-0.95, 2.33, 0.1, 0.62), (0.85, 2.28, -0.1, 0.5), (0.1, 2.8, 0.1, 0.55), (0.62, 1.64, 0.52, 0.42), (-0.7, 1.72, -0.5, 0.4), (-0.5, 2.08, 0.1, 0.8))):
        k.cyl((x, y, z), (x, y - long, z), 0.008, "gun", n=5)
        old_head(k, (x, y - long - 0.1, z), 1.45, 40 * i - 60, "amber" if i % 2 == 0 else "ruby")


def maw(k):
    """The floor has a mouth here. It is fed."""
    kit.FINE = 3.0
    ring = lambda r, y, wave: [(math.cos(i * TAU / 28) * r * (1 + wave * math.sin(i * TAU / 28 * 5)), y, math.sin(i * TAU / 28) * r * 0.86 * (1 + wave * math.sin(i * TAU / 28 * 5))) for i in range(28)]  # noqa: E731
    k.loft([ring(0.98, 0.0, 0.05), ring(0.9, 0.12, 0.05), ring(0.76, 0.24, 0.04), ring(0.62, 0.26, 0.03), ring(0.52, 0.16, 0.02), ring(0.46, 0.03, 0.0)][::-1], "meat", 0.0)
    k.lathe((0, 0.03, 0), [(0, 0.001), (0.0, 0.47)], "amber", n=20)
    for row, (r, n, high) in enumerate(((0.6, 15, 0.34), (0.49, 11, 0.24))):
        for i in range(n):
            a = i * TAU / n + row * 0.2
            c, s, h = math.cos(a), math.sin(a) * 0.86, high * (1 + 0.3 * math.sin(i * 2.3))
            k.horn([(c * r, 0.18, s * r), (c * r * 0.96, 0.18 + h * 0.6, s * r * 0.96), (c * r * 0.72, 0.18 + h, s * r * 0.72)], [0.05, 0.034, 0.004], "bone6", n=6)
    k.grown([((0.0, 0.1, 0.1), (0.12, 0.22, 0.34), 0.12, 0.1), ((0.12, 0.22, 0.34), (0.26, 0.26, 0.66), 0.1, 0.075), ((0.26, 0.26, 0.66), (0.42, 0.08, 0.98), 0.075, 0.035)], "flesh", voxel=0.02, faces=700)
    for a in (0.7, 2.4, 3.6, 5.3):
        k.horn([(math.cos(a) * 0.86, 0.1, math.sin(a) * 0.74), (math.cos(a) * 1.05, 0.07, math.sin(a) * 0.92), (math.cos(a + 0.2) * 1.22, 0.0, math.sin(a + 0.2) * 1.06)], [0.07, 0.05, 0.012], "gut", n=7)


def heart(k, whole):
    """What beats behind the walls: a heart as large as a man, held by its own vessels in a cage of ribs."""
    kit.FINE = 3.0
    k.grown([((math.cos(a) * 0.1, 0.16, math.sin(a) * 0.1), (math.cos(a) * 0.5, 0.0, math.sin(a) * 0.46), 0.09, 0.03) for a in (0.4, 1.7, 2.9, 4.1, 5.4)] + [((0, 0.05, 0), (0, 0.42, 0), 0.2, 0.12)], "flesh", voxel=0.022, faces=900)
    for s in (-1, 1):
        for j, z in enumerate((-0.2, 0.0, 0.2)):
            k.horn([(s * 0.1, 0.3, z), (s * 0.56, 0.6 + j * 0.02, z * 1.3), (s * 0.6, 1.16, z * 1.4), (s * (0.26 if whole else 0.62), 1.72 if whole else 1.4, z * 1.1)], [0.05, 0.045, 0.036, 0.008], "bone6", n=7)
    if not whole:
        k.grown([((0, 0.45, 0), (0.1, 0.55, 0.05), 0.18, 0.12), ((0.2, 0.05, 0.4), (0.35, 0.05, 0.45), 0.09, 0.06)], "meat", voxel=0.02, faces=500)
        return
    k.grown([((-0.12, 1.16, 0.0), (0.0, 0.74, 0.04), 0.27, 0.14), ((0.14, 1.18, 0.02), (0.02, 0.74, 0.04), 0.25, 0.14), ((0.0, 0.7, 0.04), (0.02, 0.4, 0.0), 0.12, 0.07)], "crimson", voxel=0.02, faces=1700, ripple=0.008)
    for way in (((-0.1, 1.36, 0), (-0.2, 1.62, 0.02), (-0.44, 1.78, 0.0)), ((0.06, 1.38, 0), (0.08, 1.7, -0.02), (0.34, 1.9, -0.04)), ((0.24, 1.3, 0.04), (0.42, 1.44, 0.1), (0.5, 1.3, 0.2))):
        k.horn(way, [0.085, 0.075, 0.05], "gut", n=8)
    for a, b, c in (((-0.3, 1.2, 0.18), (-0.12, 0.95, 0.27), (0.0, 0.66, 0.17)), ((0.3, 1.16, 0.18), (0.16, 0.98, 0.26), (0.08, 0.76, 0.19)), ((-0.05, 1.34, 0.18), (0.0, 1.1, 0.27), (-0.12, 0.95, 0.27))):
        k.horn([a, b, c], [0.014, 0.02, 0.008], "amber", n=6)


def bonebench(k, whole):
    """A joiner's bench; what is put together on it are people, from what is left of several."""
    kit.FINE = 2.0
    b = k.box
    if not whole:
        boards(k, [(-0.4, 0.1, 0.5, 20, 6), (0.35, -0.1, 0.45, -30, 4), (0.0, 0.3, 0.4, 70, 0)])
        old_head(k, (0.4, 0.1, 0.36), 1.1, 60)
        return
    for x in (-0.82, 0.82):
        for z in (-0.28, 0.28):
            b((x, 0.4, z), (0.05, 0.4, 0.05), "wood", 0.01)
        b((x, 0.2, 0), (0.035, 0.04, 0.26), "wood", 0.006)
    for z in (-0.24, 0.0, 0.24):
        b((0, 0.83, z), (1.0, 0.035, 0.115), "wood", 0.008)
    b((0.2, 0.868, 0.05), (0.42, 0.003, 0.2), "crimson", 0.0)
    old_head(k, (-0.66, 0.95, 0.02), 1.15, 80)
    for j in range(8):  # a spine and the ribs of one side, the others wait
        x = -0.46 + j * 0.085
        k.lathe((x, 0.9, 0.0), [(-0.03, 0.03), (0.0, 0.04), (0.03, 0.03)], "bone6", n=8, axis="x")
        if j < 6:
            k.horn([(x, 0.91, 0.03), (x + 0.02, 1.02, 0.13), (x + 0.03, 0.9, 0.24)], [0.014, 0.013, 0.007], "bone6", n=6)
            if j < 2:
                k.horn([(x, 0.91, -0.03), (x + 0.02, 1.02, -0.13), (x + 0.03, 0.9, -0.24)], [0.014, 0.013, 0.007], "bone6", n=6)
    for s in (-1, 1):
        k.horn([(0.24, 0.89, s * 0.04), (0.42, 0.9, s * 0.1), (0.62, 0.89, s * 0.09)], [0.035, 0.02, 0.032], "bone6", n=7)
    first = len(k.parts)  # a saw, a hammer, a box of ribs under the bench
    b((0, 0, 0), (0.2, 0.004, 0.045), "steel", 0.0)
    b((0.25, 0, 0), (0.06, 0.014, 0.05), "wood", 0.006)
    k.put(first, turned("y", 24), (0.72, 0.876, 0.2))
    k.cyl((0.78, 0.89, -0.22), (0.5, 0.89, -0.26), 0.013, "wood", n=6)
    b((0.79, 0.9, -0.22), (0.028, 0.028, 0.06), "gun", 0.005)
    b((-0.3, 0.14, 0.0), (0.34, 0.14, 0.2), "wood", 0.01)
    for i in range(9):
        k.horn([(-0.56 + i * 0.065, 0.24, -0.06), (-0.54 + i * 0.065, 0.42 + 0.03 * (i % 3), 0.0), (-0.5 + i * 0.065, 0.38, 0.12)], [0.014, 0.013, 0.006], "bone5", n=5)
    candle(k, (-0.9, 0.865, -0.24), 0.034, 0.13)
    candle(k, (-0.8, 0.865, -0.28), 0.028, 0.07)


def shackles(k, whole):
    """A post of black iron, on it two arms are left, whoever they belonged to went on without them."""
    kit.FINE = 2.0
    b = k.box
    k.lathe((0, 0, 0), [(0, 0.36), (0.1, 0.36), (0.16, 0.24), (0.2, 0.2)], "rock5", bevel=0.01, n=6)
    top = 2.3 if whole else 1.0
    b((0, 0.16 + top / 2, 0), (0.1, top / 2, 0.1), "gun", 0.02)
    for y in (0.5, 0.9) + ((1.5, 2.1) if whole else ()):
        b((0, y, 0), (0.125, 0.04, 0.125), "rust5", 0.01)
    if not whole:
        b((0.4, 0.09, 0.3), (0.42, 0.08, 0.08), "gun", 0.02, turned=(0, 30, 4))
        return
    b((0, 2.5, 0), (0.16, 0.04, 0.16), "rust5", 0.01)
    k.lathe((0, 2.54, 0), [(0, 0.12), (0.14, 0.05), (0.4, 0.001)], "gun", n=4)
    for s, drop in ((-1, 0.5), (1, 0.75)):
        for j in range(int(drop / 0.075)):
            first = len(k.parts)
            k.lathe((0, 0, 0), [(-0.008, 0.02), (-0.008, 0.034), (0.008, 0.034), (0.008, 0.02), (-0.008, 0.02)], "gun", n=8, axis="x" if j % 2 else "z")
            k.put(first, turned("y", 0), (s * (0.15 + 0.02 * j), 2.06 - j * 0.066, 0.1))
        x, y = s * (0.17 + 0.02 * int(drop / 0.075)), 2.02 - int(drop / 0.075) * 0.066
        k.lathe((x, y, 0.1), [(-0.03, 0.05), (-0.03, 0.066), (0.03, 0.066), (0.03, 0.05), (-0.03, 0.05)], "rust5", n=12)
        k.grown([((x, y + 0.08, 0.1), (x + s * 0.02, y - 0.24, 0.11), 0.038, 0.05), ((x, y + 0.1, 0.1), (x - s * 0.01, y + 0.17, 0.11), 0.042, 0.03)] + [((x + q * 0.018, y + 0.16, 0.11), (x + q * 0.03, y + 0.26, 0.13), 0.012, 0.009) for q in (-1, 0, 1)], "skin", voxel=0.009, faces=600)
        k.lathe((x + s * 0.02, y - 0.26, 0.11), [(-0.03, 0.001), (-0.02, 0.05), (0.02, 0.053)], "crimson", n=10)
    for x, y, h in ((-0.05, 1.2, 0.16), (0.0, 1.08, 0.1), (0.05, 1.26, 0.22)):  # what ran down
        b((x, y, 0.102), (0.012, h, 0.003), "crimson", 0.0)


PLACES = {"bonetree": [(bonetree,)], "maw": [(maw,)]}
PLACES |= {name: [(build, True), (build, False)] for name, build in (("names", names), ("scales", scales), ("heart", heart), ("bonebench", bonebench), ("shackles", shackles))}
