"""What stands in the ice mine (inside Blender): tents of the shift, pumps, the feet of the headframe. See things.py."""
import math

from goods import TAU, round_
from stuff import bolts, ringed, rubble


def tent(k, whole):
    """A tent for two of canvas, open in front, a sleeping bag in it."""
    b = k.box
    b((0, 0.012, 0), (1.0, 0.012, 1.25), "drab", 0.004)
    if not whole:
        k.loft([[(-1.0 + 2.0 * i / 14, 0.05 + 0.16 * abs(math.sin(i * 1.3 + z * 2.2)) + 0.1 * math.cos(z), z) for i in range(15)] + [(1.0 - 2.0 * i / 14, 0.03, z) for i in range(15)] for z in (-1.2, -0.7, -0.2, 0.3, 0.8, 1.2)], "orange", 0.0)
        k.cyl((-0.7, 0.2, -0.9), (0.6, 0.34, 0.9), 0.02, "steel", n=8)
        return
    high = lambda z: 1.42 - 0.07 * math.sin((z + 1.2) / 2.4 * math.pi)  # noqa: E731  it sags in the middle
    for s in (-1, 1):  # two walls of canvas, blown in a little
        rows = []
        for i in range(9):
            z = -1.2 + i * 0.3
            line = [(s * (t * 0.98 - 0.06 * math.sin(t * math.pi) * (1 + 0.5 * math.sin(i * 1.9))), high(z) * (1 - t) + 0.02, z) for t in (0, 0.2, 0.4, 0.6, 0.8, 1.0)]
            rows.append(line + [(x - s * 0.02, y - 0.012, z) for x, y, z in reversed(line)])
        k.loft(rows, "orange", 0.0)
        for z in (-1.15, 0.0, 1.15):  # ropes and pegs
            k.cyl((s * 0.62, 0.55, z), (s * 1.22, 0.02, z * 1.06), 0.006, "bone", n=5)
            k.cyl((s * 1.2, 0.0, z * 1.06), (s * 1.26, 0.1, z * 1.06), 0.013, "steel", n=6)
        k.loft([[(s * 0.95, 0.03, 1.2), (s * 0.03, 1.38, 1.2), (s * 0.62, 0.62, 1.32), (s * 1.02, 0.04, 1.36)], [(s * 0.95, 0.03, 1.215), (s * 0.03, 1.38, 1.215), (s * 0.62, 0.62, 1.335), (s * 1.02, 0.04, 1.375)]], "drab", 0.0)  # the flaps, tied back
    k.loft([[(-0.97, 0.02, z), (0.97, 0.02, z), (0.0, 1.41, z)] for z in (-1.2, -1.185)], "orange", 0.0)
    k.cyl((0, 1.42, -1.3), (0, 1.42, 1.3), 0.022, "steel", n=8)
    for z in (-1.22, 1.22):
        k.cyl((0, 0.0, z), (0, 1.5, z), 0.024, "steel", n=8)
    k.grown([((-0.42, 0.13, -0.85), (-0.42, 0.13, 0.75), 0.2, 0.26), ((-0.42, 0.16, -0.95), (-0.42, 0.17, -0.8), 0.13, 0.15)], "teal", voxel=0.03, faces=700, ripple=0.012)
    b((0.45, 0.16, -0.5), (0.2, 0.15, 0.28), "drab", 0.03)  # a pack, a lamp on it
    k.cyl((0.45, 0.31, -0.5), (0.45, 0.33, -0.5), 0.06, "gun", n=12)
    k.cyl((0.45, 0.33, -0.5), (0.45, 0.47, -0.5), 0.045, "lit", n=12)
    k.cyl((0.45, 0.47, -0.5), (0.45, 0.5, -0.5), 0.06, "gun", n=12)
    b((0, 1.02, -1.206), (0.2, 0.075, 0.006), "white", 0.002)


def pump(k, whole):
    """It keeps the water of the ice out of the mine: a drum, a flywheel, two pipes that go into the floor."""
    b = k.box
    b((0, 0.07, 0), (0.9, 0.07, 0.5), "gun", 0.016)
    for x in (-0.78, 0.78):
        for z in (-0.38, 0.38):
            bolts(k, [(x, 0.15, z)], (0, 0.03, 0), 0.028)
    k.lathe((-0.12, 0.62, 0), [(-0.5, 0.001), (-0.5, 0.26), (-0.42, 0.38), (0.4, 0.38), (0.48, 0.26), (0.48, 0.001)], "teal", n=28, axis="x")
    for x in (-0.46, -0.12, 0.2):
        k.lathe((x, 0.62, 0), [(-0.025, 0.36), (-0.025, 0.402), (0.025, 0.402), (0.025, 0.36)], "steel", n=28, axis="x")
    for x in (-0.42, 0.18):
        b((x, 0.24, 0), (0.06, 0.12, 0.34), "gun", 0.012)
    k.cyl((0.34, 0.62, 0), (0.72, 0.62, 0), 0.05, "steel", n=14)  # the wheel at its side
    k.lathe((0.64, 0.62, 0), [(-0.05, 0.42), (-0.05, 0.5), (0.05, 0.5), (0.05, 0.42), (-0.05, 0.42)], "red", n=32, axis="x")
    k.cyl((0.58, 0.62, 0), (0.7, 0.62, 0), 0.1, "gun", n=16)
    for i in range(5):
        a = i * TAU / 5 + 0.3
        k.cyl((0.64, 0.62, 0), (0.64, 0.62 + math.sin(a) * 0.45, math.cos(a) * 0.45), 0.028, "red", n=8)
    for z, x in ((-0.24, -0.5), (0.26, -0.02)):  # pipes
        k.tube([(x, 0.9, z * 0.4), (x, 1.32, z), (x - 0.1, 1.44, z * 1.4), (x - 0.24, 1.4, z * 2.0), (x - 0.26, 1.0, z * 2.1), (x - 0.26, 0.02, z * 2.1)], 0.085, "yellow", n=14)
        for y in (0.3, 0.8):
            ringed(k, y - 0.03, y + 0.03, 0.085, 0.125, "steel", 14, (x - 0.26, 0, z * 2.1))
        ringed(k, 1.05, 1.1, 0.08, 0.13, "steel", 14, (x, 0, z * 0.62))
    if whole:
        k.cyl((0.14, 1.0, 0.1), (0.14, 1.18, 0.16), 0.018, "steel", n=8)
        k.cyl((0.14, 1.22, 0.13), (0.14, 1.22, 0.19), 0.11, "gun", n=20)
        k.cyl((0.14, 1.22, 0.19), (0.14, 1.22, 0.197), 0.092, "lit", n=20)
        b((0.165, 1.25, 0.2), (0.006, 0.045, 0.003), "red", 0.0, turned=(0, 0, -38))
        b((-0.6, 0.62, 0.42), (0.13, 0.17, 0.04), "gun", 0.01)
        for i, m in enumerate(("green", "amber", "ruby")):
            k.cyl((-0.68 + i * 0.08, 0.7, 0.46), (-0.68 + i * 0.08, 0.7, 0.478), 0.022, m, n=10)
    else:
        rubble(k, [(0.5, 0.18, 0.4, 0.07), (-0.4, 1.0, 0.1, 0.08), (-0.1, 0.17, 0.46, 0.06)], "gun")
        k.cyl((0.14, 1.0, 0.1), (0.2, 1.3, 0.3), 0.018, "steel", n=8)


def footing(k):
    """A block of concrete under one leg of the headframe."""
    b = k.box
    b((0, 0.2, 0), (0.4, 0.2, 0.4), "stone", 0.03)
    b((0, 0.46, 0), (0.31, 0.07, 0.31), "stone", 0.02)
    b((0, 0.55, 0), (0.25, 0.022, 0.25), "gun", 0.006)
    for i in range(4):
        x, _, z = round_(0.27, i * TAU / 4 + TAU / 8)
        bolts(k, [(x, 0.575, z)], (0, 0.04, 0), 0.03)
    for s in (-1, 1):
        b((s * 0.15, 0.7, 0), (0.014, 0.14, 0.17), "gun", 0.004)
    b((0, 0.21, 0.402), (0.38, 0.05, 0.004), "yellow", 0.0)


PLACES = {"tent": [(tent, True), (tent, False)], "pump": [(pump, True), (pump, False)], "footing": [(footing,)]}
