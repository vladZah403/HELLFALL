"""What stands in the ice mine (inside Blender): the shift that froze, and what it worked with. See things.py. The face looks to +z."""
import math

import kit
from stuff import rubble, spike, turned

TAU = math.tau


def frozen(k, whole):
    """A miner whom the ice caught standing: he shields his face, up to the chest he is inside it."""
    kit.FINE = 2.0
    if whole:
        import things
        things.person(k, "worker", {"hips": (0, 0.98, 0.0), "chest": (0.02, 1.4, 0.03), "neck": (0.02, 1.6, 0.05), "head": (0.0, 1.72, 0.12),
                                    "elbowL": (0.38, 1.5, 0.2), "handL": (0.14, 1.78, 0.36), "elbowR": (-0.4, 1.28, 0.12), "handR": (-0.52, 1.5, 0.36),
                                    "kneeL": (0.13, 0.55, 0.12), "footL": (0.14, 0.12, 0.0), "toeL": (0.16, 0.06, 0.14), "kneeR": (-0.12, 0.54, 0.04), "footR": (-0.16, 0.12, -0.08), "toeR": (-0.18, 0.06, 0.06)},
                      (0, 0.1, 1), (0.1, 0.35, 1), eyes_open=True, lies=False)
    for i, (x, z, h, dx, dz, r) in enumerate(((0.02, -0.26, 1.72, 0.0, -0.02, 0.27), (0.33, -0.08, 1.24, 0.06, 0.0, 0.21), (-0.34, -0.1, 1.36, -0.07, -0.03, 0.22), (0.2, 0.22, 0.92, 0.04, 0.05, 0.19), (-0.17, 0.25, 0.78, -0.05, 0.08, 0.18), (0.42, 0.26, 0.5, 0.16, 0.14, 0.12), (-0.44, 0.22, 0.56, -0.2, 0.1, 0.12))):
        spike(k, (x, -0.02, z), (dx, 1, dz), h if whole else 0.16 + 0.07 * (i * 5 % 4), r, "ice", n=5 + i % 2, seed=i * 1.7)
    if whole:  # hoarfrost on what stands out of it
        for x, y, z, r in ((0.0, 1.87, 0.08, 0.12), (0.22, 1.56, 0.0, 0.1), (-0.2, 1.53, 0.0, 0.1)):
            k.lathe((x, y, z), [(-0.02, r), (0.02, r * 0.8), (0.04, 0.01)], "frost", n=9)
    else:
        rubble(k, [(0.3 * math.cos(i * 0.8), 0.05, 0.3 * math.sin(i * 0.8), 0.06 + 0.02 * (i % 3)) for i in range(9)], "ice", 1.0)
    k.lathe((0, 0, 0), [(-0.01, 0.001), (-0.01, 0.6), (0.02, 0.56), (0.05, 0.4), (0.07, 0.001)], "frost", n=16)


def stalagmite(k, whole):
    """Ice that dripped for years: smooth cones, rings of drops."""
    kit.FINE = 2.0
    for i, (x, z, h, r) in enumerate(((0, 0, 2.05, 0.27), (0.33, 0.12, 1.1, 0.19), (-0.3, 0.14, 1.42, 0.2), (0.08, 0.34, 0.6, 0.15), (-0.12, -0.32, 0.85, 0.17))):
        if not whole:
            h = 0.22 + 0.1 * (i * 3 % 4)
        rows = 9 if whole else 3
        k.loft([[(x + math.cos(j * TAU / 9 + i) * q, y, z + math.sin(j * TAU / 9 + i) * q) for j in range(9)] for y, q in
                ((h * t / rows, max(0.012, r * ((1 - t / rows) ** 0.75 if whole else 1 - 0.1 * t) * (1.0 + 0.13 * (t % 2)))) for t in range(rows + 1))], "ice", 0.004)
        if whole:
            k.lathe((x, h * 0.62, z), [(-0.03, r * 0.52), (0.0, r * 0.62), (0.03, r * 0.5)], "frost", n=9)
    if not whole:
        rubble(k, [(0.4 * math.cos(i * 0.9), 0.05, 0.38 * math.sin(i * 0.9), 0.05 + 0.02 * (i % 3)) for i in range(8)], "ice", 0.4)
    k.lathe((0, 0, 0), [(-0.01, 0.001), (-0.01, 0.55), (0.03, 0.5), (0.06, 0.001)], "frost", n=16)


def lamprack(k, whole):
    """Where the lamps were charged: a number for each man. Most hooks are empty."""
    kit.FINE = 2.0
    b = k.box
    b((0, 1.0, -0.16), (0.62, 0.95, 0.03), "teal", 0.01)
    for x in (-0.6, 0.6):
        b((x, 1.0, -0.08), (0.035, 0.97, 0.1), "gun", 0.01)
    b((0, 1.98, -0.06), (0.66, 0.04, 0.15), "gun", 0.012)
    b((0, 0.12, -0.02), (0.62, 0.12, 0.16), "gun", 0.012)
    there = (0, 2, 3, 7, 9, 12, 13) if whole else (3, 9)
    for i in range(15):
        x, y = -0.44 + (i % 5) * 0.22, 1.66 - (i // 5) * 0.48
        b((x, y - 0.2, 0.0), (0.09, 0.012, 0.13), "steel", 0.004)
        b((x, y + 0.13, -0.122), (0.05, 0.026, 0.004), "stencil", 0.002)
        k.cyl((x, y + 0.06, -0.13), (x, y + 0.06, -0.05), 0.008, "steel", n=6)
        if i in there:
            on = whole and i in (2, 9, 13)
            k.cyl((x, y - 0.185, 0.02), (x, y - 0.06, 0.02), 0.052, "yellow", n=12)
            k.cyl((x, y - 0.06, 0.02), (x, y + 0.0, 0.02), 0.042, "lit" if on else "dark", n=12)
            k.cyl((x, y + 0.0, 0.02), (x, y + 0.03, 0.02), 0.05, "gun", n=12)
            k.tube([(x - 0.045, y + 0.02, 0.02), (x, y + 0.09, 0.02), (x + 0.045, y + 0.02, 0.02)], 0.006, "steel", n=6)
        else:
            k.cyl((x, y - 0.185, 0.02), (x, y - 0.175, 0.02), 0.03, "ruby" if whole and i % 4 == 1 else "dark", n=10)
    k.tube([(-0.5, 0.24, 0.12), (-0.52, 0.5, 0.02), (-0.56, 0.9, -0.1)], 0.014, "rubber", n=6)
    if not whole:
        first = len(k.parts)
        k.cyl((0, 0, 0), (0, 0.2, 0), 0.05, "yellow", n=12)
        k.put(first, turned("z", 82), (0.2, 0.06, 0.28))


def sled(k, whole):
    """A hand sledge with two crates and a sack, the rope still tied to nobody."""
    kit.FINE = 2.0
    b = k.box
    for s in (-1, 1):
        k.tube([(s * 0.3, 0.3, 0.86), (s * 0.3, 0.08, 0.72), (s * 0.3, 0.03, 0.5), (s * 0.3, 0.03, -0.75)], 0.026, "steel", n=8)
        for z in (-0.55, 0.0, 0.5):
            k.cyl((s * 0.3, 0.03, z), (s * 0.27, 0.24, z), 0.024, "wood", n=8)
    for i in range(5):
        b((-0.26 + i * 0.13, 0.26, -0.05), (0.055, 0.016, 0.74), "wood", 0.005)
    k.cyl((-0.3, 0.29, 0.84), (0.3, 0.29, 0.84), 0.024, "wood", n=8)
    first = len(k.parts)
    b((0, 0.2, 0), (0.28, 0.2, 0.24), "olive", 0.012)
    for z in (-0.12, 0.12):
        b((0, 0.2, z), (0.287, 0.207, 0.022), "steel", 0.003)
    k.put(first, turned("y", 3) if whole else turned("z", 74), (0.0, 0.275, 0.3) if whole else (0.46, 0.27, 0.3))
    b((0.02, 0.4, -0.3), (0.24, 0.12, 0.2), "wood", 0.012, turned=(0, -5, 0))
    if whole:
        k.grown([((-0.12, 0.62, -0.3), (0.14, 0.62, -0.32), 0.13, 0.12)], "sheet", faces=500, ripple=0.012)
        for z in (-0.32, 0.3):
            k.tube([(-0.32, 0.27, z), (-0.3, 0.6 if z > 0 else 0.68, z), (0.0, 0.7 if z > 0 else 0.77, z), (0.3, 0.6 if z > 0 else 0.68, z), (0.32, 0.27, z)], 0.012, "tan", n=6)
    k.tube([(-0.2, 0.3, 0.86), (-0.12, 0.05, 1.0), (0.1, 0.02, 1.06), (0.22, 0.03, 0.95), (0.2, 0.3, 0.86)], 0.013, "tan", n=6)


def crusher(k, whole):
    """It broke the crystals small: a hopper over two toothed rollers, a flywheel at the side."""
    kit.FINE = 3.0
    b = k.box
    for x in (-0.55, 0.55):
        for z in (-0.4, 0.4):
            b((x, 0.45, z), (0.07, 0.45, 0.07), "gun", 0.012)
    b((0, 0.92, 0), (0.7, 0.06, 0.52), "yellow", 0.015)
    for s in (-1, 1):
        b((0, 1.1, s * 0.46), (0.66, 0.16, 0.04), "yellow", 0.01)
        b((s * 0.66, 1.1, 0), (0.04, 0.16, 0.48), "yellow", 0.01)
        z = s * 0.19
        k.cyl((-0.6, 1.1, z), (0.6, 1.1, z), 0.13, "iron", n=16)
        for i in range(6):
            for j in range(5):
                a = j * TAU / 5 + i * 0.5
                k.cyl((-0.5 + i * 0.2, 1.1 + math.sin(a) * 0.12, z + math.cos(a) * 0.12), (-0.5 + i * 0.2, 1.1 + math.sin(a) * 0.2, z + math.cos(a) * 0.2), 0.04, "steel", 0.008, n=5)
    # the hopper, open to the top
    ring = lambda y, w, d: [(-w, y, -d), (w, y, -d), (w, y, d), (-w, y, d)]  # noqa: E731
    outer, inner = ((1.24, 0.6, 0.42), (1.8, 0.86, 0.66)), ((1.8, 0.81, 0.61), (1.26, 0.56, 0.38))
    k.loft([ring(*q) for q in (*outer, *inner)], "rust", 0.01)
    if whole:
        for i, (x, z, h, r) in enumerate(((-0.4, 0.1, 0.5, 0.13), (0.1, -0.15, 0.62, 0.15), (0.45, 0.15, 0.45, 0.13), (-0.1, 0.25, 0.4, 0.11), (0.3, -0.3, 0.36, 0.1))):
            spike(k, (x, 1.4, z), (0.5 * math.sin(i * 2.0), 1, 0.5 * math.cos(i * 1.4)), h, r, "ice", seed=i)
        k.cyl((0.1, 1.42, 0.1), (0.14, 1.75, 0.0), 0.05, "plasma", n=6)
    k.cyl((0.7, 1.1, 0.19), (0.92, 1.1, 0.19), 0.05, "steel", n=10)
    k.lathe((0.88, 1.1, 0.19), [(-0.04, 0.3), (-0.04, 0.38), (0.04, 0.38), (0.04, 0.3), (-0.04, 0.3)], "crimson", axis="x", n=26)
    for i in range(3):
        a = i * TAU / 6
        k.cyl((0.88, 1.1 - 0.32 * math.sin(a), 0.19 - 0.32 * math.cos(a)), (0.88, 1.1 + 0.32 * math.sin(a), 0.19 + 0.32 * math.cos(a)), 0.026, "crimson", n=6)
    b((0, 0.5, 0), (0.42, 0.03, 0.55), "gun", 0.008, turned=(24, 0, 0))
    rubble(k, [(-0.3 + i * 0.12, 0.06, 0.55 + 0.1 * math.sin(i * 2.0), 0.05 + 0.02 * (i % 3)) for i in range(6)], "ice", 0.7)
    b((-0.7, 0.62, 0.25), (0.05, 0.17, 0.12), "teal", 0.01)
    k.cyl((-0.75, 0.68, 0.25), (-0.79, 0.68, 0.25), 0.035, "green" if whole else "dark", n=10)


def conveyor(k, whole):
    """A belt that stopped, its load still on it."""
    kit.FINE = 2.0
    b = k.box
    for s in (-1, 1):
        b((0, 0.72, s * 0.34), (1.05, 0.07, 0.03), "yellow", 0.008)
        for x in (-0.8, 0.8):
            b((x, 0.34, s * 0.34), (0.04, 0.34, 0.035), "gun", 0.008)
    for x in (-0.8, 0.8):
        k.cyl((x, 0.2, -0.34), (x, 0.2, 0.34), 0.02, "gun", n=6)
    for i in range(6):
        k.cyl((-0.9 + i * 0.36, 0.7, -0.33), (-0.9 + i * 0.36, 0.7, 0.33), 0.055, "steel", n=12)
    b((0 if whole else -0.45, 0.775, 0), (1.03 if whole else 0.55, 0.012, 0.28), "rubber", 0.004)
    if not whole:
        k.loft([[(0.1, 0.785, -0.28), (0.1, 0.785, 0.28), (0.1, 0.765, 0.28), (0.1, 0.765, -0.28)], [(0.35, 0.5, -0.26), (0.35, 0.5, 0.3), (0.33, 0.49, 0.3), (0.33, 0.49, -0.26)], [(0.42, 0.05, -0.22), (0.42, 0.05, 0.34), (0.4, 0.04, 0.34), (0.4, 0.04, -0.22)]], "rubber", 0.003)
    for i, (x, z, r) in enumerate(((-0.8, 0.05, 0.13), (-0.5, -0.1, 0.1), (-0.28, 0.1, 0.15), (0.08, -0.04, 0.12), (0.4, 0.08, 0.14), (0.72, -0.08, 0.11))):
        if whole or x < 0:
            spike(k, (x - r, 0.8 + r * 0.6, z), (1, 0.35 * math.sin(i * 2.0), 0.5 * math.cos(i * 3.0)), r * 2.3, r * 0.75, "ice", seed=i)
    b((0.98, 0.5, 0.42), (0.1, 0.14, 0.06), "teal", 0.01)
    k.cyl((0.98, 0.55, 0.48), (0.98, 0.55, 0.5), 0.03, "ruby" if whole else "dark", n=10)


def bunks(k, whole):
    """Two beds, one over the other: whoever slept above left in a hurry."""
    kit.FINE = 2.0
    b = k.box
    for x in (-0.95, 0.95):
        for z in (-0.38, 0.38):
            k.cyl((x, 0, z), (x, 1.78, z), 0.032, "gun", n=8)
        for y in (0.62, 1.7):
            k.cyl((x, y, -0.38), (x, y, 0.38), 0.022, "gun", n=8)
    for n, y in enumerate((0.38, 1.24)):
        b((0, y, 0), (0.95, 0.03, 0.38), "gun", 0.008)
        b((0, y + 0.09, 0), (0.9, 0.07, 0.35), "stencil", 0.03)
        b((-0.7, y + 0.2, 0), (0.17, 0.05, 0.25), "sheet", 0.03, turned=(0, 6 * n, 5))
    for i in range(3):
        k.cyl((0.72, 0.62 + i * 0.26, 0.4), (0.95, 0.62 + i * 0.26, 0.4), 0.014, "steel", n=6)
    k.cyl((0.72, 0.4, 0.4), (0.72, 1.3, 0.4), 0.018, "steel", n=6)
    # the blankets: one is made, the other hangs down
    b((0.25, 0.555, 0.02), (0.62, 0.02, 0.37), "drab", 0.012)
    k.loft([[(-0.3, 1.43, -0.3), (0.8, 1.43, -0.34), (0.8, 1.41, -0.34), (-0.3, 1.41, -0.3)], [(-0.25, 1.45, 0.1), (0.82, 1.44, 0.1), (0.82, 1.42, 0.1), (-0.25, 1.43, 0.1)],
            [(-0.15, 1.43, 0.42), (0.7, 1.43, 0.43), (0.7, 1.4, 0.41), (-0.15, 1.4, 0.4)], [(-0.1, 1.0, 0.47), (0.55, 1.12, 0.46), (0.55, 1.12, 0.44), (-0.1, 1.0, 0.45)], [(-0.02, 0.76, 0.44), (0.36, 0.9, 0.47), (0.36, 0.9, 0.45), (-0.02, 0.76, 0.42)]], "crimson", 0.006)
    for x, z in ((-0.55, 0.52), (-0.38, 0.55)):  # his boots
        b((x, 0.05, z), (0.05, 0.05, 0.13), "shoe", 0.015)
        k.cyl((x, 0.08, z - 0.07), (x, 0.24, z - 0.07), 0.05, "shoe", n=10)


def dryer(k, whole):
    """Jackets over a heater; they are stiff with ice now."""
    kit.FINE = 2.0
    b = k.box
    for x in (-0.8, 0.8):
        k.cyl((x, 0, 0), (x, 1.85, 0), 0.03, "gun", n=8)
        b((x, 0.025, 0), (0.04, 0.025, 0.28), "gun", 0.006)
    k.cyl((-0.86, 1.82, 0), (0.86, 1.82, 0), 0.026, "steel", n=8)
    b((0, 0.2, 0), (0.6, 0.14, 0.1), "rust", 0.012)
    for i in range(9):
        b((-0.52 + i * 0.13, 0.2, 0.1), (0.035, 0.12, 0.02), "coal" if whole and i in (3, 4, 5) else "iron", 0.006)
    for i, (x, mat) in enumerate(((-0.5, "safety5"), (0.02, "navy5"), (0.52, "safety5"))):
        if not whole and i == 1:
            continue
        ring = lambda y, w, d, x=x, i=i: [(x + math.cos(a) * w, y, math.sin(a) * d + 0.02 * math.sin(3 * a + i)) for a in (j * TAU / 14 for j in range(14))]  # noqa: E731
        k.loft([ring(0.92, 0.2, 0.09), ring(1.2, 0.18, 0.085), ring(1.5, 0.19, 0.09), ring(1.64, 0.14, 0.07), ring(1.72, 0.05, 0.045)], mat, 0.01)
        for s in (-1, 1):
            k.horn([(x + s * 0.15, 1.6, 0), (x + s * 0.23, 1.3, 0.03), (x + s * 0.21, 1.02, 0.06)], (0.062, 0.055, 0.05), mat, n=8)
        b((x, 1.28, 0.088), (0.185, 0.02, 0.012), "stencil", 0.004)
        k.tube([(x, 1.7, 0), (x, 1.79, 0), (x + 0.03, 1.85, 0), (x, 1.86, 0)], 0.009, "steel", n=6)
        for j in range(3):  # icicles at the hem
            k.cyl((x - 0.12 + j * 0.12, 0.93, 0.05), (x - 0.12 + j * 0.12, 0.8 - 0.04 * (j % 2), 0.05), 0.016, "frost", 0.002, n=6)
    for x in (-0.3, 0.26):
        for s in (-0.07, 0.07):
            b((x + s, 0.045, 0.32), (0.045, 0.045, 0.12), "shoe", 0.014)
            k.cyl((x + s, 0.07, 0.25), (x + s, 0.3, 0.24), 0.048, "shoe", n=10)


PLACES = {name: [(build, True), (build, False)] for name, build in (
    ("frozen", frozen), ("stalagmite", stalagmite), ("lamprack", lamprack), ("sled", sled), ("crusher", crusher), ("conveyor", conveyor), ("dryer", dryer))}
PLACES["bunks"] = [(bunks, True)]
