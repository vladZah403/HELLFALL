"""What only one level has: two or three things for each (inside Blender): see things.py."""
import math

from goods import TAU, arc, round_
from kit import STAINS
from mathutils import Vector as V
from stuff import bolts, ringed, rubble, spike, turned


def wheel(k, x, y, z, r, wide, hub="steel"):
    """A tyre on an axle along x."""
    k.lathe((x, y, z), [(-wide, r * 0.55), (-wide, r * 0.9), (-wide * 0.7, r), (wide * 0.7, r), (wide, r * 0.9), (wide, r * 0.55), (-wide, r * 0.55)], "rubber", n=24, axis="x")
    k.cyl((x - wide * 0.8, y, z), (x + wide * 0.8, y, z), r * 0.57, hub, n=16)
    for i in range(5):
        a = i * TAU / 5
        for s in (-1, 1):
            k.cyl((x + s * wide * 0.8, y + math.sin(a) * r * 0.33, z + math.cos(a) * r * 0.33), (x + s * (wide * 0.8 + 0.012), y + math.sin(a) * r * 0.33, z + math.cos(a) * r * 0.33), r * 0.06, "gun", n=6)
    for i in range(14):  # treads
        a = i * TAU / 14
        k.box((x, y + math.sin(a) * r, z + math.cos(a) * r), (wide * 0.8, 0.012, 0.018), "rubber", 0.004, turned=(-math.degrees(a) + 90, 0, 0))


def skull(k, at, s=1.0, yaw=0.0, faces=420, eyes=None, jaw=True):
    """Of a man, 17 cm: heavy brows, hollow eyes and temples, cheekbones, teeth one by one, a crack. `eyes`: what burns in them."""
    first = len(k.parts)
    limbs = [((0, 0.04, -0.036), (0, 0.037, 0.0), 0.066, 0.06), ((0, -0.006, 0.036), (0, -0.034, 0.052), 0.029, 0.024)]
    for q in (-1, 1):
        limbs += [((q * 0.05, 0.026, 0.034), (q * 0.012, 0.031, 0.06), 0.013, 0.013), ((q * 0.052, -0.008, 0.03), (q * 0.027, -0.022, 0.054), 0.013, 0.012), ((q * 0.06, 0.0, -0.012), (q * 0.052, -0.008, 0.03), 0.009, 0.01)]
    fine = faces > 300
    o = k.grown(limbs, "bone6", voxel=0.0045, faces=99999, soft=2)
    k.hollow(o, [((q * 0.0265, 0.008, 0.07), (0.0195, 0.0165, 0.034), True) for q in (-1, 1)] + [((q * 0.0055, -0.017, 0.082), (0.0065, 0.0125, 0.022), True) for q in (-1, 1)] + [((q * 0.086, 0.02, 0.022), (0.034, 0.03, 0.034), False) for q in (-1, 1)] + [((q * 0.05, -0.036, 0.062), (0.023, 0.016, 0.026), False) for q in (-1, 1)])
    k.fewer(o, faces)
    o.data.set_sharp_from_angle(angle=math.radians(28))
    for q in (-1, 1):  # teeth above
        for i in range(4 if fine else 3):
            a = q * (0.14 + 0.3 * i)
            k.box((math.sin(a) * 0.027, -0.0585 + 0.001 * i, 0.046 + math.cos(a) * 0.026), (0.0036, 0.0085 - 0.001 * (i > 2), 0.0035), "bone6", 0.001, turned=(0, math.degrees(a), 0))
        if eyes:
            k.lathe((q * 0.0265, 0.006, 0.043), [(-0.007, 0.001), (-0.005, 0.0075), (0.0, 0.0105), (0.004, 0.0085), (0.0065, 0.001)], eyes, n=10)
    if jaw:
        k.grown([((q * 0.05, -0.012, -0.004), (q * 0.044, -0.062, 0.012), 0.009, 0.011) for q in (-1, 1)] + [((q * 0.044, -0.062, 0.012), (q * 0.016, -0.083, 0.062), 0.011, 0.012) for q in (-1, 1)] + [((-0.016, -0.083, 0.062), (0.016, -0.083, 0.062), 0.0125, 0.0125)],
                "bone6", voxel=0.005, faces=max(90, faces // 4), soft=2)
        for q in (-1, 1):
            for i in range(3):
                a = q * (0.15 + 0.32 * i)
                if (q, i) != (1, 1):  # one is gone
                    k.box((math.sin(a) * 0.024, -0.0705, 0.044 + math.cos(a) * 0.026), (0.0034, 0.0065, 0.0032), "bone6", 0.001, turned=(0, math.degrees(a), 0))
    if fine:
        for way in (((0.012, 0.1, 0.02), (0.018, 0.08, 0.05), (0.008, 0.062, 0.062), (0.02, 0.046, 0.066)), ((0.018, 0.08, 0.05), (0.036, 0.072, 0.04))):
            k.tube([tuple(o.closest_point_on_mesh(p)[1]) for p in way], 0.0014, "tar", n=4, smooth=2)
    k.put(first, [[c * s for c in row] for row in turned("y", yaw)], at)


def candle(k, at, r, high, lit=True):
    x, y, z = at
    k.lathe((x, y, z), [(0, 0.001), (0, r * 1.25), (high * 0.15, r), (high * 0.9, r), (high, r * 0.75), (high * 0.97, 0.001)], "bone", n=12)
    for i in range(3):
        a = i * 2.2 + x * 9
        k.cyl((x + math.cos(a) * r * 0.95, y + high * 0.92, z + math.sin(a) * r * 0.95), (x + math.cos(a) * r, y + high * (0.35 + 0.15 * i), z + math.sin(a) * r), r * 0.22, "bone", n=6)
    if lit:
        k.lathe((x, y + high, z), [(0.0, 0.001), (0.008, r * 0.4), (0.022, r * 0.5), (0.045, r * 0.25), (0.068, 0.001)], "amber", n=8)
    else:
        k.cyl((x, y + high * 0.95, z), (x, y + high + 0.014, z), 0.003, "dark", n=4)


# ---------- the dock ----------


def forklift(k, hot):
    """It looks along +z, where its forks are."""
    b, c = k.box, k.cyl
    b((0, 0.42, -0.25), (0.4, 0.2, 0.52), "yellow", 0.03)
    b((0, 0.62, -0.62), (0.43, 0.26, 0.2), "gun", 0.05)  # the weight at the back
    b((0, 0.72, -0.3), (0.36, 0.12, 0.2), "yellow", 0.03)
    for i in range(5):  # slits of the engine
        for s in (-1, 1):
            b((s * 0.402, 0.36 + i * 0.045, -0.42), (0.006, 0.012, 0.13), "coal" if hot else "dark", 0.002)
    for s in (-1, 1):
        for i in range(5):  # bars that warn, at the back
            b((s * (0.05 + i * 0.075), 0.5, -0.823), (0.02, 0.07, 0.003), "yellow", 0.001, turned=(0, 0, s * 30))
        wheel(k, s * 0.42, 0.24, 0.3, 0.24, 0.085)
        wheel(k, s * 0.4, 0.2, -0.62, 0.2, 0.075)
        b((s * 0.42, 0.49, 0.3), (0.1, 0.018, 0.27), "yellow", 0.01)
        for z, lean in ((0.2, 0.07), (-0.58, 0.05)):  # posts of the roof
            k.tube([(s * 0.36, 0.55, z), (s * 0.36, 1.3, z - lean * 0.6), (s * 0.34, 2.0, z - lean)], 0.022, "gun", n=8)
        c((s * 0.25, 1.88, 0.18), (s * 0.25, 1.88, 0.24), 0.055, "gun", 0.065, n=14)
        c((s * 0.25, 1.88, 0.241), (s * 0.25, 1.88, 0.25), 0.052, "lit", n=14)
        # the mast, its chain, the forks
        b((s * 0.27, 1.08, 0.62), (0.035, 0.98, 0.045), "gun", 0.006)
        b((s * 0.2, 1.05, 0.6), (0.022, 0.92, 0.03), "steel", 0.005)
        for i in range(22):
            b((s * 0.09, 0.35 + i * 0.075, 0.6), (0.012, 0.026, 0.006 if i % 2 else 0.014), "steel", 0.003)
        b((s * 0.2, 0.42, 0.7), (0.05, 0.28, 0.018), "steel", 0.005)
        k.loft([[(s * 0.2 - 0.05, 0.13, z), (s * 0.2 + 0.05, 0.13, z), (s * 0.2 + 0.05, 0.13 + t, z), (s * 0.2 - 0.05, 0.13 + t, z)] for z, t in ((0.69, 0.045), (1.2, 0.036), (1.48, 0.012))], "steel", 0.003)
    for y in (0.3, 0.6):
        b((0, y, 0.675), (0.33, 0.035, 0.016), "gun", 0.005)
    for y in (0.2, 1.1, 2.03):
        b((0, y, 0.62), (0.3, 0.035, 0.03), "gun", 0.006)
    c((0, 0.25, 0.57), (0, 1.1, 0.57), 0.032, "steel", n=12)
    for i in range(6):  # the roof
        b((0, 2.02, -0.6 + i * 0.145), (0.35, 0.012, 0.018), "gun", 0.004)
    for s in (-1, 1):
        b((s * 0.35, 2.02, -0.24), (0.016, 0.018, 0.4), "gun", 0.004)
    # the seat, the wheel, levers, the bottle of gas
    b((0, 0.88, -0.28), (0.19, 0.045, 0.18), "rubber", 0.025)
    b((0, 1.12, -0.47), (0.18, 0.2, 0.04), "rubber", 0.025, turned=(-10, 0, 0))
    b((0, 0.78, 0.16), (0.3, 0.2, 0.06), "yellow", 0.02)
    c((0, 0.95, 0.14), (0, 1.1, 0.04), 0.014, "gun")
    first = len(k.parts)
    ringed(k, -0.01, 0.01, 0.125, 0.148, "dark", 20)
    b((0, 0, 0), (0.13, 0.006, 0.014), "dark", 0.003)
    k.put(first, turned("x", 34), (0, 1.11, 0.03))
    for i, m in enumerate(("red", "dark", "dark")):
        c((0.15 + i * 0.05, 0.95, 0.14), (0.15 + i * 0.05, 1.08, 0.12), 0.006, "steel", n=6)
        c((0.15 + i * 0.05, 1.08, 0.12), (0.15 + i * 0.05, 1.11, 0.116), 0.014, m, n=8)
    k.lathe((0, 1.01, -0.65), [(-0.27, 0.001), (-0.27, 0.07), (-0.22, 0.125), (0.2, 0.125), (0.26, 0.07), (0.26, 0.001)], "coal" if hot else "white", n=20, axis="x")
    for x in (-0.12, 0.12):
        ringed(k, x - 0.015, x + 0.015, 0.124, 0.133, "gun", 20, (0, 1.01, -0.65), "x")
    k.tube([(0.27, 1.01, -0.65), (0.33, 1.0, -0.6), (0.33, 0.8, -0.5), (0.3, 0.7, -0.4)], 0.012, "rubber")
    k.words("SECTOR 0", (0.412, 0.56, -0.18), 0.075, "dark", face=(1, 0, 0))
    k.words("SECTOR 0", (-0.412, 0.56, -0.18), 0.075, "dark", face=(-1, 0, 0))
    k.lathe((-0.28, 2.035, -0.5), [(0, 0.001), (0, 0.045), (0.07, 0.04), (0.09, 0.001)], "amber", n=12)


def reel(k, whole):
    """A drum of cable, standing on its rims; its axle along x."""
    r = 0.56
    for s in (-1, 1):
        if not whole and s > 0:
            break
        for i in range(8):  # boards of the disc
            w = -r + 0.07 + i * 0.14
            h = math.sqrt(max(0.01, r * r - w * w))
            k.box((s * 0.33, r, w), (0.022, h, 0.066), "wood", 0.006)
        for i in range(12):
            a = i * TAU / 12 + 0.26
            k.box((s * 0.33, r + math.sin(a) * (r - 0.03), math.cos(a) * (r - 0.03)), (0.03, 0.03, 0.14), "wood", 0.006, turned=(90 - math.degrees(a), 0, 0))
        for a in (0.4, 0.4 + math.pi / 2):
            k.box((s * 0.36, r, 0), (0.014, r * 0.92, 0.05), "wood", 0.006, turned=(math.degrees(a), 0, 0))
        ringed(k, s * 0.375 - 0.012, s * 0.375 + 0.012, 0.055, 0.12, "steel", 16, (0, r, 0), "x")
        bolts(k, [(s * 0.375, r + math.sin(a) * 0.3, math.cos(a) * 0.3) for a in (0.4, 1.97, 3.54, 5.11)], (s * 0.015, 0, 0), 0.02)
    if whole:
        for j, q in enumerate((0.3, 0.345, 0.39)):
            for i in range(9 - (j == 2) * 3):
                x = -0.27 + i * 0.0675
                ringed(k, x - 0.031, x + 0.031, q - 0.03, q + 0.016, "rubber" if j < 2 or i % 4 else "yellow", 24, (0, r, 0), "x")
        k.tube([(0.2, r + 0.1, 0.4), (0.22, 0.3, 0.52), (0.2, 0.035, 0.62), (0.32, 0.03, 0.8), (0.5, 0.03, 0.72)], 0.03, "rubber", n=10)
        k.words("6 KV", (0.381, r + 0.2, 0.0), 0.12, "stencil", face=(1, 0, 0))
        return
    for i in range(6):  # it lies in coils, the boards round it
        q = 0.25 + 0.05 * (i % 3)
        way = [(0.15 + math.cos(a) * q * 1.3, 0.035 + 0.05 * i + 0.01 * math.sin(a * 3 + i), math.sin(a + i) * q) for a in (j * TAU / 9 for j in range(9))]
        k.tube(way, 0.03, "rubber", n=8)
    for i in range(6):
        k.box((0.2 + 0.09 * (i % 3), 0.03 + 0.03 * (i % 2), -0.4 + i * 0.16), (0.3 - 0.03 * (i % 3), 0.02, 0.062), "wood", 0.006, turned=(0, i * 33, 4 * (i % 3)))


# ---------- the laboratories ----------


def scanner(k, whole):
    """A ring that looks through the body, its table comes out along +z; somebody was on it."""
    b = k.box
    STAINS["sheet"] = [((0.05, 0.95, 0.7), 0.3), ((-0.1, 0.95, 1.05), 0.2)]
    ringed(k, -0.42, 0.12, 0.42, 0.93, "white", 40, (0, 1.0, -0.2), "z")
    ringed(k, 0.12, 0.17, 0.44, 0.88, "teal", 40, (0, 1.0, -0.2), "z")
    ringed(k, 0.165, 0.18, 0.45, 0.48, "plasma" if whole else "dark", 40, (0, 1.0, -0.2), "z")
    ringed(k, 0.165, 0.176, 0.78, 0.8, "gun", 40, (0, 1.0, -0.2), "z")
    b((0, 0.12, -0.35), (0.72, 0.12, 0.3), "white", 0.03)
    for i in range(12):  # parts of the ring, behind them it glows
        a = i * TAU / 12
        p = (math.cos(a) * 0.64, 1.0 + math.sin(a) * 0.64, -0.022)
        b(p, (0.1, 0.055, 0.008), "steel" if i % 3 else "gun", 0.006, turned=(0, 0, math.degrees(a) + 90))
        if i % 3 == 0:
            b((p[0], p[1], p[2] + 0.01), (0.05, 0.012, 0.004), "green" if whole else "dark", 0.001, turned=(0, 0, math.degrees(a) + 90))
    b((0.62, 1.52, 0.02), (0.15, 0.1, 0.018), "dark", 0.008, turned=(0, 0, -8))  # its screen
    b((0.62, 1.52, 0.04), (0.13, 0.08, 0.003), "sapphire" if whole else "gun", 0.001, turned=(0, 0, -8))
    b((0, 0.38, 0.95), (0.2, 0.38, 0.28), "white", 0.03)
    b((0, 0.05, 0.95), (0.3, 0.05, 0.4), "gun", 0.02)
    b((0, 0.8, 0.5), (0.25, 0.035, 0.98), "gun", 0.015)
    b((0, 0.855, 0.5), (0.24, 0.03, 0.95), "teal", 0.025)
    b((0, 0.9, 1.3), (0.15, 0.035, 0.12), "sheet", 0.03)
    k.grown([((-0.17 + 0.085 * i, 0.885, 0.35 + 0.02 * (i % 2)), (-0.17 + 0.085 * i, 0.885, 1.1 - 0.05 * (i % 3)), 0.03, 0.03) for i in range(5)], "sheet", faces=900, ripple=0.012)
    for z in (0.4, 0.98):  # belts, torn
        k.tube([(-0.26, 0.82, z), (-0.2, 0.92, z), (-0.08, 0.93, z + 0.03)], 0.014, "dark")
        k.tube([(0.26, 0.82, z), (0.3, 0.6, z + 0.02), (0.28, 0.42, z + 0.05)], 0.014, "dark")
    if not whole:
        rubble(k, [(-0.5 + i * 0.17, 0.02, 0.15 + 0.12 * (i % 3), 0.03 + 0.01 * (i % 2)) for i in range(7)], "white")
        for i in range(4):
            k.tube([(0.5 - i * 0.05, 1.5 - i * 0.1, 0.0), (0.55 - i * 0.08, 1.35 - i * 0.1, 0.14), (0.45 - i * 0.03, 1.1 - i * 0.12, 0.12 + 0.03 * i)], 0.009, "red" if i % 2 else "copper", n=6)


def desk(k, whole):
    """A bench of glasses: a microscope, flasks, a screen, papers."""
    b, c = k.box, k.cyl
    b((0, 0.88, 0), (0.78, 0.025, 0.34), "white", 0.008)
    b((-0.5, 0.44, -0.02), (0.25, 0.42, 0.29), "teal", 0.01)
    b((0.7, 0.44, -0.02), (0.05, 0.42, 0.29), "teal", 0.01)
    b((0.1, 0.55, -0.28), (0.6, 0.3, 0.015), "teal", 0.004)
    for i in range(3):
        b((-0.5, 0.2 + i * 0.25, 0.275), (0.22, 0.105, 0.01), "white", 0.006)
        c((-0.57, 0.25 + i * 0.25, 0.3), (-0.43, 0.25 + i * 0.25, 0.3), 0.009, "steel", n=6)
    # the microscope
    b((-0.45, 0.92, 0.06), (0.09, 0.018, 0.12), "gun", 0.01)
    k.tube([(-0.45, 0.93, -0.03), (-0.45, 1.08, -0.07), (-0.45, 1.22, -0.02)], 0.026, "white", n=10)
    b((-0.45, 1.02, 0.07), (0.07, 0.008, 0.07), "dark", 0.003)
    c((-0.45, 1.06, 0.07), (-0.45, 1.2, 0.05), 0.022, "steel", n=12)
    c((-0.45, 1.2, 0.05), (-0.45, 1.36, 0.13), 0.026, "white", 0.02, n=12)
    c((-0.45, 1.36, 0.13), (-0.45, 1.39, 0.145), 0.024, "dark", n=12)
    c((-0.48, 1.05, -0.06), (-0.42, 1.05, -0.06), 0.034, "steel", n=12)
    # a screen
    b((0.5, 0.92, -0.14), (0.1, 0.012, 0.07), "dark", 0.005)
    c((0.5, 0.92, -0.16), (0.5, 1.05, -0.17), 0.018, "dark")
    b((0.5, 1.2, -0.16), (0.23, 0.155, 0.02), "dark", 0.01, turned=(-6, -8, 0))
    first = len(k.parts)
    b((0, 0, 0), (0.205, 0.13, 0.002), "gun", 0.001)
    if whole:
        for i in range(5):
            b((-0.05 + 0.02 * (i % 2), 0.09 - i * 0.04, 0.004), (0.12 - 0.02 * (i % 3), 0.007, 0.001), "green", 0.0)
        b((0.14, 0.0, 0.004), (0.035, 0.08, 0.001), "sapphire", 0.0)
    k.put(first, turned("y", -8), (0.5, 1.2, -0.134))
    b((0.47, 0.915, 0.12), (0.2, 0.01, 0.07), "dark", 0.005)
    for r in range(3):
        for i in range(9):
            b((0.31 + i * 0.04, 0.928, 0.075 + r * 0.04), (0.015, 0.005, 0.014), "gun", 0.003)
    for i, (x, z, t) in enumerate(((0.0, 0.2, 14), (0.08, 0.17, -20), (-0.2, 0.24, 50))):
        b((x, 0.908 + i * 0.003, z), (0.075, 0.001, 0.105), "sheet", 0.0, turned=(0, t, 0))
    # glasses
    glasses = ((-0.18, -0.12, 0.065, "brine"), (0.0, -0.17, 0.05, "violet"), (0.13, -0.08, 0.055, "amber"), (-0.05, 0.02, 0.04, "ruby"))
    for i, (x, z, r, m) in enumerate(glasses):
        if whole:
            k.lathe((x, 0.905, z), [(0, 0.001), (0, r), (0.01, r * 1.04), (r * 0.9, r * 0.68)], m, n=16)
            k.lathe((x, 0.905, z), [(r * 0.9, r * 0.7), (r * 1.7, r * 0.3), (r * 2.7, r * 0.28), (r * 2.75, r * 0.38), (r * 2.8, r * 0.38), (r * 2.8, r * 0.2), (r * 1.7, r * 0.2)], "ice", n=16)
        else:
            for j in range(5):
                a = j * TAU / 5 + i
                k.loft([[(x + math.cos(a + q) * r, 0.905 + y, z + math.sin(a + q) * r) for q in (-0.4 * w, 0.4 * w, 0.0)] for y, w in ((0, 1), (0.02 + 0.02 * (j % 3), 0.1))], "ice", 0.0)
            k.lathe((x, 0.904, z), [(0, 0.001), (0, r * 1.5), (0.003, r * 1.4), (0.004, 0.001)], m, n=14)
    b((-0.09, 0.98, -0.25), (0.13, 0.008, 0.03), "wood", 0.003)  # a rack of test tubes
    for s in (-1, 1):
        b((-0.09 + s * 0.125, 0.95, -0.25), (0.008, 0.05, 0.03), "wood", 0.003)
    for i in range(6):
        if whole or i % 2:
            c((-0.19 + i * 0.04, 0.91, -0.25), (-0.19 + i * 0.04, 1.02, -0.25), 0.012, ("green", "ice", "ruby")[i % 3], n=8)


# ---------- the plateau ----------


def sandbags(k):
    """A nest: a bow of sacks, a box of rounds, a helmet left on top."""
    for row in range(5):
        n = 8 - (row > 3) * 3
        for i in range(n):
            a = (i - (n - 1) / 2 + 0.5 * (row % 2)) * 0.27
            x, z = math.sin(a) * 1.05, math.cos(a) * 1.05 - 0.75
            t = -a
            d = V((math.cos(t), 0, math.sin(t))) * 0.1
            p = V((x, 0.085 + row * 0.148, z))
            k.grown([(p - d, p + d, 0.086, 0.086), (p - d * 0.9 + V((0, -0.01, 0)), p + d * 0.9 + V((0, -0.01, 0)), 0.092, 0.09)], ("web", "ore", "drab")[(i * 2 + row) % 5 % 3], voxel=0.018, faces=170, ripple=0.006)
            for s in (-1, 1):
                q = p + d * s * 1.75
                k.cyl(q, q + d * s * 0.35, 0.018, "wood", 0.034, n=7)
    k.box((0.25, 0.1, -0.1), (0.15, 0.1, 0.09), "olive", 0.01)
    k.box((0.25, 0.21, -0.1), (0.155, 0.014, 0.095), "olive", 0.006)
    k.words("5.56", (0.25, 0.11, -0.0095), 0.07, "stencil")
    for i in range(13):  # spent cases
        a = i * 2.4
        p = V((-0.15 + math.cos(a) * 0.045 * math.sqrt(i) * 2, 0.012, -0.05 + math.sin(a) * 0.035 * math.sqrt(i) * 2))
        k.cyl(p, p + V((math.cos(a * 3) * 0.045, 0, math.sin(a * 3) * 0.045)), 0.009, "brass", n=8)
    k.lathe((-0.12, 0.79, 0.27), [(0.0, 0.125), (0.0, 0.142), (0.03, 0.128), (0.09, 0.11), (0.13, 0.062), (0.143, 0.001)], "drab", n=20)


def dish(k, whole):
    """An ear for the sky on three legs, its box beside it."""
    for i in range(3):
        a = i * TAU / 3 + 0.5
        k.cyl((0, 0.86, 0), round_(0.55, a, 0.03), 0.024, "steel", n=8)
        k.box(round_(0.56, a, 0.012), (0.06, 0.012, 0.06), "gun", 0.004, turned=(0, math.degrees(a), 0))
        k.cyl(round_(0.27, a, 0.45), round_(0.27, a + TAU / 3, 0.45), 0.01, "steel", n=6)
    k.cyl((0, 0.8, 0), (0, 1.12, 0), 0.055, "gun", n=14)
    k.box((0, 1.12, 0), (0.1, 0.07, 0.09), "olive", 0.012)
    first = len(k.parts)
    R = 0.72
    prof = [(0.42 * (r / R) ** 2, r) for r in (0.001, 0.18, 0.36, 0.54, 0.66, R)]
    if whole:
        k.lathe((0, 0, 0), prof + [(y - 0.025, r + (0.012 if r == R else 0)) for y, r in reversed(prof)], "white", n=32, axis="z")
        ringed(k, 0.4, 0.43, R - 0.01, R + 0.02, "gun", 32, axis="z")
    else:  # half of its plates are gone
        for i in range(12):
            if i in (1, 2, 3, 6):
                continue
            a = i * TAU / 12
            k.loft([[(math.cos(a + d) * r, math.sin(a + d) * r, y + f) for d, f in ((-0.25, 0), (0, 0), (0.25, 0), (0.25, -0.022), (0, -0.022), (-0.25, -0.022))] for y, r in prof[1:]], "white", 0.0)
    for i in range(8):
        a = i * TAU / 8 + 0.2
        k.tube([(math.cos(a) * r, math.sin(a) * r, y - 0.04) for y, r in prof[1:]], 0.013, "gun", n=6)
    ringed(k, -0.1, 0.03, 0.02, 0.2, "gun", 16, axis="z")
    for i in range(3):
        a = i * TAU / 3 + 0.5
        k.cyl((math.cos(a) * 0.6, math.sin(a) * 0.6, 0.3), (0, 0, 0.72 if whole else 0.6), 0.01, "steel", n=6)
    k.cyl((0, 0, 0.62), (0, 0, 0.76), 0.05, "gun", 0.035, n=12)
    k.cyl((0, 0, 0.76), (0, 0, 0.775), 0.025, "ruby" if whole else "dark", n=10)
    k.put(first, turned("x", -38 if whole else 12), (0, 1.22, 0.08))
    k.box((0.42, 0.2, -0.32), (0.2, 0.2, 0.13), "olive", 0.015, turned=(0, 15, 0))  # the box
    first = len(k.parts)
    k.box((-0.05, 0.04, 0), (0.1, 0.07, 0.004), "green" if whole else "dark", 0.002)
    for i in range(3):
        k.cyl((0.11, 0.09 - i * 0.055, 0), (0.11, 0.09 - i * 0.055, 0.012), 0.016, ("ruby" if whole else "dark", "steel", "steel")[i], n=8)
    k.put(first, turned("y", 15), (0.455, 0.22, -0.19))
    k.tube([(0.35, 0.3, -0.38), (0.2, 0.5, -0.3), (0.06, 0.9, -0.1), (0, 1.1, -0.08)], 0.014, "rubber")


# ---------- the forge ----------


def anvil(k):
    """An anvil on a block, a hammer on it, a bar that has not gone cold."""
    k.lathe((0, 0, 0), [(0, 0.001), (0, 0.31), (0.05, 0.3), (0.45, 0.28), (0.47, 0.27), (0.47, 0.001)], "wood", n=14)
    for y in (0.09, 0.37):
        ringed(k, y, y + 0.045, 0.27, 0.312, "gun", 28)
    k.box((0, 0.51, 0), (0.17, 0.04, 0.12), "gun", 0.012)
    k.loft([[(x * w, y, z * d) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w, d in ((0.54, 0.15, 0.11), (0.6, 0.09, 0.07), (0.66, 0.1, 0.075), (0.71, 0.2, 0.1))], "gun", 0.006)
    k.box((-0.02, 0.76, 0), (0.24, 0.055, 0.1), "steel", 0.008)
    k.cyl((0.2, 0.765, 0), (0.5, 0.79, 0), 0.075, "steel", 0.012, n=16)  # the horn
    k.box((-0.17, 0.816, 0.04), (0.018, 0.002, 0.018), "dark", 0.0)
    k.box((0.05, 0.832, -0.03), (0.3, 0.015, 0.02), "coal", 0.004, turned=(0, 22, 0))
    k.box((-0.05, 0.86, 0.045), (0.05, 0.036, 0.036), "steel", 0.006, turned=(0, -35, 0))
    k.cyl((-0.05, 0.86, 0.045), (0.2, 0.85, 0.23), 0.014, "wood", n=8)
    for s in (-1, 1):  # tongs lean on the block
        k.tube([(0.1 + s * 0.05, 0.03, 0.42), (0.1 + s * 0.02, 0.35, 0.34), (0.1 - s * 0.02, 0.45, 0.32), (0.1 - s * 0.03, 0.56, 0.29)], 0.01, "gun", n=6)
    rubble(k, [(math.cos(i * 2.4) * (0.34 + 0.02 * i), 0.012, math.sin(i * 2.4) * (0.34 + 0.02 * i), 0.018) for i in range(9)], "rust")


def ingots(k):
    """Bars on bearers, the upper ones still glow."""
    for x in (-0.42, 0.42):
        k.box((x, 0.05, 0), (0.06, 0.05, 0.42), "wood", 0.01)
    def bar(x, y, z, along, mat):
        first = len(k.parts)
        k.loft([[(-w, h, -q), (w, h, -q), (w, h, q), (-w, h, q)] for h, w, q in ((0, 0.075, 0.38), (0.1, 0.055, 0.35))], mat, 0.008)
        k.words("07", (0, 0.1015, 0.2), 0.07, "dark", face=(0, 1, 0))
        k.put(first, turned("y", 90 if along else 0), (x, y, z))
    for i in range(5):
        bar(-0.36 + i * 0.18, 0.1, 0, False, "gun")
    for i in range(4):
        bar(0, 0.204, -0.27 + i * 0.18, True, "rust" if i % 2 else "gun")
    for i in range(3):
        bar(-0.2 + i * 0.19, 0.308, 0.01 * i, False, "coal" if i != 1 else "rust")
    bar(0.02, 0.412, 0.02, True, "amber")
    k.tube([(0.5, 0.02, 0.5), (0.3, 0.02, 0.52), (0.1, 0.02, 0.47), (-0.1, 0.02, 0.5)], 0.014, "steel")


def pillar(k, whole):
    """A pillar of basalt that fire has split, held by iron; `whole`: else only its foot and its pieces."""
    def side(y0, y1, r, seed, mat="ore"):
        rows = []
        for t in range(5):
            y = y0 + (y1 - y0) * t / 4
            rows.append([round_(r * (1 + 0.05 * math.sin(i * 2.9 + seed + t * 1.7)), i * TAU / 10, y) for i in range(10)])
        k.loft(rows, mat, 0.012)
    k.box((0, 0.12, 0), (0.5, 0.12, 0.5), "stone", 0.03)
    k.box((0, 0.27, 0), (0.44, 0.05, 0.44), "stone", 0.02)
    side(0.3, 2.75 if whole else 0.44, 0.36, 0.0)
    if whole:
        for y in (0.55, 1.45, 2.35):
            ringed(k, y, y + 0.13, 0.36, 0.41, "rust", 20)
            bolts(k, [round_(0.4, i * TAU / 6 + 0.3, y + 0.065) for i in range(6)], (0, 0.0, 0.0001), 0.02)
            for i in range(6):
                a = i * TAU / 6 + 0.3
                k.cyl(round_(0.4, a, y + 0.065), round_(0.435, a, y + 0.065), 0.024, "steel", n=6)
        k.box((0, 2.82, 0), (0.44, 0.07, 0.44), "stone", 0.02)
        k.box((0, 2.95, 0), (0.5, 0.07, 0.5), "stone", 0.03)
        for i in range(9):  # it glows where it is split
            a = i * 2.2
            y = 0.72 + 0.62 * (i % 3) + 0.05 * i
            way = [(a + 0.07 * math.sin(t * 2.4 + i), y + t * 0.09) for t in range(6)]
            k.loft([[round_(0.36 + f, b + q, v) for q, f in ((-w, 0.0), (w, 0.0), (w, 0.03), (-w, 0.03))] for t, (b, v) in enumerate(way) for w in (0.006 + 0.05 * math.sin(math.pi * (t + 0.15) / 5.3),)], "coal", 0.0)
        for s in (-1, 1):  # chains hang from it
            for i in range(9):
                ringed(k, -0.008, 0.008, 0.02, 0.036, "steel", 8, (s * 0.3, 2.3 - i * 0.055, 0.32), "z" if i % 2 else "x")
        return
    k.lathe((0, 0, 0), [(0.44, 0.001), (0.45, 0.2), (0.44, 0.28)], "coal", n=12)
    rubble(k, [(math.sin(i * 2.4) * (0.3 + 0.045 * i), 0.09, math.cos(i * 2.4) * (0.3 + 0.045 * i), 0.15 - 0.006 * i) for i in range(12)], "ore")
    rubble(k, [(0.55, 0.13, 0.4, 0.2), (-0.62, 0.12, 0.1, 0.18), (0.1, 0.12, -0.68, 0.17)], "stone", 2.0)
    ringed(k, 0.0, 0.1, 0.36, 0.41, "rust", 20, (0.35, 0.02, 0.5))


# ---------- the cathedral ----------


def organ(k):
    """Pipes of brass and bone grown into flesh; it plays by itself at night."""
    b = k.box
    b((0, 0.45, -0.2), (0.95, 0.45, 0.28), "wood", 0.02)
    b((0, 0.94, -0.18), (1.0, 0.04, 0.32), "wood", 0.015)
    for i in range(7):  # carved panels
        b((-0.78 + i * 0.26, 0.45, 0.085), (0.1, 0.32, 0.012), "rust", 0.012)
        skull(k, (-0.78 + i * 0.26, 0.6, 0.1), 0.8, 0, 260)
    for r in range(2):  # the keys are teeth
        b((0, 0.8 + r * 0.075, 0.2 - r * 0.08), (0.48, 0.02, 0.09), "wood", 0.008)
        for i in range(22):
            b((-0.44 + i * 0.042, 0.83 + r * 0.075, 0.21 - r * 0.08), (0.017, 0.012, 0.07), "bone6", 0.006)
            if i % 7 not in (2, 6):
                b((-0.42 + i * 0.042, 0.85 + r * 0.075, 0.18 - r * 0.08), (0.009, 0.012, 0.04), "dark", 0.003)
    n = 15
    for i in range(n):
        t = (i - (n - 1) / 2) / ((n - 1) / 2)
        high = 2.1 + 0.75 * math.cos(t * 4.4) - 0.25 * abs(t)
        x, r = t * 0.88, 0.05 + 0.012 * math.cos(t * 4.4)
        z = -0.2 + 0.09 * (i % 2)
        m = "bone6" if i % 5 == 2 else "brass"
        k.cyl((x, 0.96, z), (x, 1.12, z), 0.018, m, r, n=14)
        k.lathe((x, 0, z), [(1.12, r), (high, r), (high, r - 0.012), (1.13, r - 0.012), (1.12, r)], m, n=16)
        b((x, 1.24, z + r * 0.93), (r * 0.55, 0.03, 0.012), "dark", 0.004)
        b((x, 1.285, z + r), (r * 0.62, 0.008, 0.012), m, 0.003)
        ringed(k, high - 0.03, high, r, r + 0.01, "gold", 16, (x, 0, z))
    for x in (-0.99, 0.99):  # towers at the ends
        b((x, 1.3, -0.2), (0.05, 0.38, 0.13), "wood", 0.012)
        spike(k, (x, 1.66, -0.2), (0, 1, 0), 0.5, 0.06, "wood", 8)
    k.grown([((-1.0 + 0.17 * i, 0.98 + 0.05 * math.sin(i * 2.0), -0.12), (-0.84 + 0.17 * i, 1.02 + 0.06 * math.sin(i * 2 + 2), -0.06), 0.06, 0.045) for i in range(12)]
            + [((-0.9 + 0.36 * i, 1.0, -0.08), (-0.86 + 0.36 * i, 1.4 + 0.1 * (i % 3), -0.1), 0.04, 0.014) for i in range(6)]
            + [((s * 0.95, 0.95, 0), (s * 1.02, 0.02, 0.12), 0.06, 0.09) for s in (-1, 1)], "meat", voxel=0.016, faces=2600, ripple=0.014)
    for x in (-0.86, -0.72, 0.74, 0.88):
        candle(k, (x, 0.98, 0.07), 0.022, 0.1 + 0.05 * (abs(x) > 0.8))
    b((0, 0.45, 0.68), (0.36, 0.03, 0.13), "wood", 0.012)  # the seat
    for s in (-1, 1):
        b((s * 0.3, 0.22, 0.68), (0.025, 0.22, 0.11), "wood", 0.01)


def candles(k, lit):
    """A stand of black iron, seven candles, wax down its arms."""
    for i in range(3):
        a = i * TAU / 3 + 0.5
        k.tube([(0, 0.2, 0), round_(0.12, a, 0.16), round_(0.22, a, 0.03), round_(0.27, a, 0.02)], 0.018, "gun", n=8)
    k.lathe((0, 0, 0), [(0.14, 0.001), (0.15, 0.04), (0.2, 0.03), (0.6, 0.018), (0.64, 0.035), (0.68, 0.018), (1.1, 0.018), (1.14, 0.04), (1.18, 0.02), (1.3, 0.02), (1.3, 0.001)], "gun", n=14)
    skull(k, (0, 0.86, 0.045), 0.9, 0, 420)
    places = [(0, 1.42, 0)]
    for s in (-1, 1):
        for j, (x, y) in enumerate(((0.14, 1.36), (0.27, 1.3), (0.4, 1.24))):
            k.tube([(0, 1.12 - 0.08 * j, 0), (s * x * 0.6, 1.06 - 0.07 * j, 0), (s * x, 1.13 - 0.03 * j, 0), (s * x, y, 0)], 0.012, "gun", n=8)
            places.append((s * x, y, 0))
    k.cyl((0, 1.28, 0), (0, 1.42, 0), 0.014, "gun")
    for i, (x, y, z) in enumerate(places):
        if not lit and i in (1, 4, 5):
            continue
        k.lathe((x, y, z), [(0, 0.001), (0, 0.03), (0.018, 0.052), (0.024, 0.05), (0.012, 0.001)], "gun", n=12)
        candle(k, (x, y + 0.012, z), 0.021, (0.13 + 0.04 * (i * 3 % 4)) * (1 if lit else 0.5), lit)
        k.cyl((x + 0.03, y + 0.01, z + 0.02), (x + 0.032, y - 0.05 - 0.02 * (i % 3), z + 0.02), 0.009, "bone6", 0.004, n=6)


# ---------- the mine ----------


def minecart(k):
    """A tub on its piece of rail, full of ore that shines."""
    for s in (-1, 1):  # rails along z
        k.box((s * 0.3, 0.075, 0), (0.014, 0.03, 0.95), "rust", 0.004)
        k.box((s * 0.3, 0.108, 0), (0.026, 0.008, 0.95), "steel", 0.003)
    for i in range(4):
        k.box((0, 0.025, -0.72 + i * 0.48), (0.46, 0.028, 0.075), "wood", 0.01, turned=(0, (i * 37 % 7) - 3, 0))
    for z in (-0.33, 0.33):
        k.cyl((-0.36, 0.23, z), (0.36, 0.23, z), 0.022, "gun")
        for s in (-1, 1):
            k.lathe((s * 0.3, 0.23, z), [(-0.03, 0.001), (-0.03, 0.115), (0.02, 0.115), (0.02, 0.14), (0.035, 0.14), (0.035, 0.001)] if s < 0 else [(-0.035, 0.001), (-0.035, 0.14), (-0.02, 0.14), (-0.02, 0.115), (0.03, 0.115), (0.03, 0.001)], "gun", n=20, axis="x")
    k.box((0, 0.33, 0), (0.26, 0.04, 0.56), "gun", 0.01)
    rows = [(0.36, 0.27, 0.48), (0.55, 0.38, 0.6), (0.92, 0.42, 0.66)]
    k.loft([[(-w, y, -d), (w, y, -d), (w, y, d), (-w, y, d)] for y, w, d in rows], "rust", 0.02)
    for s in (-1, 1):  # edges and ribs
        k.box((s * 0.42, 0.92, 0), (0.025, 0.028, 0.68), "gun", 0.008)
        k.box((0, 0.92, s * 0.66), (0.44, 0.028, 0.025), "gun", 0.008)
        for z in (-0.35, 0, 0.35):
            k.tube([(s * 0.385, 0.55, z), (s * 0.41, 0.74, z), (s * 0.43, 0.9, z)], 0.016, "gun", n=6)
            bolts(k, [(s * 0.405, 0.66, z + 0.06), (s * 0.42, 0.84, z + 0.06)], (s * 0.014, 0.002, 0), 0.013)
        k.box((0, 0.36, s * 0.62), (0.05, 0.035, 0.09), "steel", 0.008)
        ringed(k, -0.014, 0.014, 0.025, 0.048, "gun", 14, (0, 0.36, s * 0.74))
    k.words("07", (0, 0.72, 0.655), 0.2, "stencil")
    for i in range(26):
        a, r = i * 2.4, 0.066 * math.sqrt(i)
        rubble(k, [(math.cos(a) * r * 1.0, 1.03 - r * 0.42 + 0.02 * (i % 3), math.sin(a) * r * 1.6, 0.085 + 0.02 * (i % 3))], "ore", i)
    for i, (x, z, w, d) in enumerate(((0.05, 0.1, 0.1, 0.1), (-0.16, -0.2, -0.3, -0.1), (0.2, -0.1, 0.4, 0.1), (-0.1, 0.36, -0.1, 0.4), (0.12, -0.42, 0.2, -0.3))):
        spike(k, (x, 0.97, z), (w, 1, d), 0.28 - 0.02 * i, 0.045, "plasma" if i % 2 else "ice", 6, i)
    k.cyl((-0.1, 1.05, 0.25), (-0.4, 1.32, 0.5), 0.016, "wood", n=8)  # a pick stuck in it
    k.tube([(-0.55, 1.18, 0.4), (-0.42, 1.34, 0.52), (-0.24, 1.38, 0.62)], 0.018, "steel", n=6)


def drill(k, whole):
    """A rig over a hole in the ice: three legs, a motor, a screw as long as a man."""
    for i in range(3):
        a = i * TAU / 3 + math.pi / 3
        k.cyl((0, 2.15, 0), round_(0.62, a, 0.04), 0.032, "yellow", n=10)
        k.box(round_(0.63, a, 0.02), (0.075, 0.02, 0.075), "gun", 0.006, turned=(0, math.degrees(a), 0))
        k.cyl(round_(0.33, a, 1.0), round_(0.33, a + TAU / 3, 1.0), 0.014, "steel", n=6)
        bolts(k, [round_(0.63 + d, a, 0.035) for d in (-0.05, 0.05)], (0, 0.014, 0), 0.013)
    k.cyl((0, 2.05, 0), (0, 2.22, 0), 0.1, "gun", n=16)
    ringed(k, 2.22, 2.26, 0.02, 0.06, "steel", 12)
    lean = 0 if whole else 14
    first = len(k.parts)
    k.cyl((0, 0.0, 0), (0, 1.25, 0), 0.03, "steel", n=10)
    for i in range(30):  # the screw
        a, y = i * 0.7, 0.08 + i * 0.033
        r = 0.13 * min(1.0, 0.35 + i * 0.12)
        k.loft([[tuple(V(round_(q, a + d, y + d * 0.047 + t))) for q, t in ((0.025, 0), (r, 0), (r, 0.012), (0.025, 0.018))] for d in (0, 0.37, 0.74)], "steel", 0.0)
    k.cyl((0, -0.1, 0), (0, 0.08, 0), 0.004, "gun", 0.05, n=8)
    k.cyl((0, 1.2, 0), (0, 1.3, 0), 0.055, "gun", n=12)
    k.cyl((0, 1.3, 0), (0, 1.68, 0), 0.15, "yellow", n=24, bevel=0.012)
    for i in range(12):
        k.box(round_(0.152, i * TAU / 12, 1.5), (0.008, 0.13, 0.012), "gun", 0.003, turned=(0, i * 30, 0))
    k.cyl((0, 1.68, 0), (0, 1.75, 0), 0.11, "gun", 0.07, n=20)
    k.box((0, 1.47, 0.17), (0.075, 0.1, 0.03), "gun", 0.01)
    k.box((0, 1.5, 0.203), (0.05, 0.035, 0.004), "plasma" if whole else "dark", 0.001)
    for s in (-1, 1):
        k.cyl((s * 0.14, 1.36, 0), (s * 0.36, 1.32, 0.04), 0.014, "steel", n=8)
        k.cyl((s * 0.27, 1.336, 0.03), (s * 0.38, 1.316, 0.045), 0.022, "rubber", n=10)
    k.put(first, turned("z", lean), (0.0 if whole else 0.2, 0.05, 0))
    if whole:
        k.cyl((0, 1.8, 0), (0, 2.06, 0), 0.02, "steel", n=8)
    k.tube([(0.1, 1.72, -0.06), (0.32, 1.5, -0.25), (0.42, 0.6, -0.4), (0.5, 0.05, -0.5), (0.7, 0.03, -0.42)], 0.024, "rubber", n=10)
    ringed(k, -0.0, 0.03, 0.1, 0.24, "frost", 18)
    rubble(k, [(math.cos(i * 2.4) * (0.22 + 0.018 * i), 0.03, math.sin(i * 2.4) * (0.22 + 0.018 * i), 0.05 - 0.002 * i) for i in range(13)], "frost")


# ---------- hell ----------


def cage(k):
    """A cage of iron, too low to stand in; who sat there is still there."""
    r = 0.42
    for y in (0.05, 0.75, 1.45):
        ringed(k, y, y + 0.045, r - 0.02, r + 0.022, "rust", 28)
    k.cyl((0, 0.03, 0), (0, 0.07, 0), r, "gun", n=28)
    for i in range(14):
        a = i * TAU / 14
        k.tube([round_(r, a, 0.05), round_(r, a, 1.45), round_(r * 0.72, a, 1.72), round_(0.05, a, 1.87)], 0.013, "gun" if i % 4 else "rust", n=8)
        if i % 2:
            k.cyl(round_(r + 0.01, a, 1.47), round_(r + 0.12, a, 1.55), 0.016, "gun", 0.002, n=6)
    k.cyl((0, 1.84, 0), (0, 1.94, 0), 0.06, "gun", 0.03, n=12)
    ringed(k, -0.014, 0.014, 0.045, 0.075, "gun", 16, (0, 2.0, 0), "z")
    k.box((0, 0.8, r + 0.035), (0.06, 0.075, 0.025), "gun", 0.01)
    k.cyl((0, 0.79, r + 0.06), (0, 0.79, r + 0.064), 0.014, "dark", n=8)
    # he sits against the bars, his knees drawn up, one arm hangs out
    k.tube([(0, 0.1, -0.2), (0, 0.35, -0.27), (0, 0.62, -0.24), (0, 0.74, -0.17)], 0.024, "bone6", n=8)
    for i in range(6):
        y, w = 0.36 + i * 0.05, 0.13 - 0.008 * abs(i - 2)
        for s in (-1, 1):
            k.tube([(0, y + 0.03, -0.25), (s * w, y + 0.01, -0.2), (s * w * 0.9, y - 0.02, -0.08), (s * 0.02, y - 0.01, -0.05)], 0.0095, "bone6", n=6)
    k.box((0, 0.5, -0.045), (0.016, 0.12, 0.007), "bone6", 0.005)
    limbs = [((-0.08, 0.12, -0.18), (0.08, 0.12, -0.18), 0.045, 0.045)]
    for s in (-1, 1):
        limbs += [((s * 0.09, 0.13, -0.15), (s * 0.13, 0.46, 0.1), 0.022, 0.026), ((s * 0.13, 0.46, 0.1), (s * 0.11, 0.1, 0.2), 0.022, 0.018), ((s * 0.11, 0.095, 0.2), (s * 0.12, 0.09, 0.3), 0.02, 0.014), ((s * 0.03, 0.66, -0.17), (s * 0.17, 0.66, -0.18), 0.014, 0.024)]
    limbs += [((-0.17, 0.65, -0.18), (-0.2, 0.42, -0.04), 0.019, 0.017), ((-0.2, 0.42, -0.04), (-0.1, 0.46, 0.12), 0.015, 0.014),
              ((0.17, 0.65, -0.18), (0.26, 0.62, 0.08), 0.019, 0.017), ((0.26, 0.62, 0.08), (0.3, 0.55, 0.46), 0.015, 0.013), *(((0.3, 0.55, 0.46), (0.28 + 0.018 * i, 0.46, 0.5 + 0.004 * i), 0.009, 0.006) for i in range(4))]
    k.grown(limbs, "bone6", voxel=0.009, faces=2200)
    skull(k, (0.02, 0.81, -0.12), 1.15, 14, 800)
    k.grown([((-0.2, 0.08, 0.05), (0.15, 0.08, 0.1), 0.03, 0.025), ((-0.1, 0.08, -0.1), (0.2, 0.08, -0.05), 0.03, 0.03)], "meat", faces=500, ripple=0.012)


def cauldron(k, whole):
    """A pot of something that boils; over it a hook."""
    first = len(k.parts)
    prof = [(0.0, 0.001), (0.01, 0.16), (0.08, 0.31), (0.22, 0.4), (0.38, 0.41), (0.5, 0.36), (0.54, 0.4), (0.575, 0.41), (0.575, 0.35), (0.5, 0.32), (0.4, 0.34)]
    k.lathe((0, 0, 0), prof + [(0.4, 0.3), (0.2, 0.3), (0.05, 0.1), (0.05, 0.001)], "gun", n=32)
    for i in range(10):
        a = i * TAU / 10
        k.cyl(round_(0.395, a, 0.3), round_(0.43, a, 0.3), 0.022, "steel", 0.012, n=8)
    for s in (-1, 1):
        ringed(k, -0.016, 0.016, 0.05, 0.08, "steel", 16, (s * 0.44, 0.42, 0), "z")
    arc(k, 0.402, 0.0, 0.3, 0.2, 0.42, 0.01, "rust")
    skull(k, (0, 0.33, 0.42), 1.1, 0, 420)
    if whole:
        k.lathe((0, 0, 0), [(0.42, 0.001), (0.47, 0.345), (0.48, 0.34), (0.492, 0.2), (0.485, 0.001)], "brine", n=28)
        for i in range(13):  # bubbles
            a, r = i * 2.4, 0.075 * math.sqrt(i)
            k.grown([((math.cos(a) * r, 0.485, math.sin(a) * r), (math.cos(a) * r, 0.49, math.sin(a) * r), 0.03 + 0.012 * (i % 3), 0.03)], "green" if i % 2 else "brine", voxel=0.012, faces=70)
        k.cyl((0.1, 0.5, 0.05), (0.27, 0.8, 0.2), 0.02, "bone6", 0.015, n=8)
        k.grown([((-0.12, 0.49, 0.1), (-0.13, 0.6, 0.12), 0.022, 0.026), *(((-0.13, 0.6, 0.12), (-0.17 + 0.025 * i, 0.68 + 0.008 * (i % 2), 0.13), 0.011, 0.007) for i in range(4))], "meat", voxel=0.009, faces=320)
        k.put(first, turned("y", 0), (0, 0.24, 0))
    else:
        k.put(first, turned("x", 72), (0, 0.4, -0.1))
        k.grown([((0, 0.0, 0.35), (0.1, 0.0, 0.62), 0.05, 0.035), ((0.0, 0.0, 0.4), (-0.28, 0.0, 0.6), 0.045, 0.03), ((0, 0, 0.5), (0.35, 0, 0.45), 0.04, 0.03)], "brine", faces=400)
    for i in range(3):
        a = i * TAU / 3 + 0.5
        k.tube([round_(0.27, a, 0.34), round_(0.42, a, 0.22), round_(0.4, a, 0.02)] if whole else [round_(0.4, a, 0.03), round_(0.46, a, 0.04), round_(0.55, a + 0.3, 0.02)], 0.026, "gun", n=8)
    for i in range(16):  # the fire below
        a, r = i * 2.4, 0.055 * math.sqrt(i)
        rubble(k, [(math.cos(a) * r, 0.03 + 0.02 * (i % 2), math.sin(a) * r, 0.036 + 0.008 * (i % 3))], "coal" if i % 2 else "dark", i)
    for t in (20, 80, 140):
        k.box((0, 0.04, 0), (0.36, 0.022, 0.026), "wood", 0.006, turned=(0, t, 0))


def skulls(k, whole):
    """A heap of skulls with candles on it."""
    n = 0
    rows = ((7, 0.36, 0.07), (6, 0.27, 0.18), (4, 0.17, 0.29), (1, 0.0, 0.41)) if whole else ((9, 0.44, 0.07), (4, 0.2, 0.07))
    k.lathe((0, 0, 0), [(0, 0.001), (0, 0.34), (0.1, 0.26), (0.3 if whole else 0.08, 0.05), (0.31 if whole else 0.09, 0.001)], "dark", n=14)
    for m, r, y in rows:
        for i in range(m):
            a = i * TAU / m + y * 7
            x, _, z = round_(r, a)
            skull(k, (x, y, z), 1.0 + 0.12 * ((n * 7) % 3 - 1), math.degrees(a) + (n * 53 % 50) - 25 if r else 0, 190)
            n += 1
    if whole:
        for x, y, z, h in ((0.0, 0.5, -0.02, 0.1), (0.2, 0.34, 0.12, 0.08), (-0.2, 0.34, 0.1, 0.12), (0.36, 0.15, 0.24, 0.09), (-0.38, 0.14, 0.18, 0.07)):
            candle(k, (x, y - 0.02, z), 0.02, h)
    else:
        rubble(k, [(math.cos(i * 2.4) * 0.09 * math.sqrt(i), 0.02, math.sin(i * 2.4) * 0.09 * math.sqrt(i), 0.03) for i in range(24)], "bone6")


def injection(k):
    """A steel table, on it the stand of the injector."""
    b, c = k.box, k.cyl
    b((0, 0.83, 0), (0.72, 0.022, 0.36), "tar", 0.008)
    b((0, 0.79, 0), (0.68, 0.02, 0.32), "slate5", 0.004)
    b((0, 0.26, 0), (0.64, 0.012, 0.29), "slate5", 0.004)
    for x in (-0.65, 0.65):
        for z in (-0.3, 0.3):
            c((x, 0.0, z), (x, 0.8, z), 0.024, "iron", n=10)
    b((-0.3, 0.36, 0.0), (0.2, 0.09, 0.16), "white5", 0.01)
    b((-0.3, 0.38, 0.162), (0.05, 0.014, 0.003), "crimson", 0.0)
    b((-0.3, 0.38, 0.162), (0.014, 0.05, 0.003), "crimson", 0.0)
    b((0.46, 0.862, -0.06), (0.13, 0.008, 0.19), "chrome", 0.004)
    for i in range(3):
        c((0.39 + i * 0.06, 0.876, -0.16), (0.39 + i * 0.06, 0.876, 0.04), 0.008, "chrome", n=8)
    # as large as in tools/scenes/dose.py: there the hands take it
    c((0, 0.852, 0.04), (0, 0.864, 0.04), 0.042, "black", n=24)
    c((0, 0.864, 0.04), (0, 0.913, 0.04), 0.023, "black", n=20)


def injector(k, left):
    """As in tools/scenes/dose.py, where the hands take it; its needle down, the middle of it 12.5 cm high. `left`: how much is in it, 0 to 1."""
    b, c = k.box, k.cyl
    mid = 0.125
    c((0, mid - 0.125, 0), (0, mid - 0.086, 0), 0.0017, "chrome", n=8)
    k.lathe((0, mid, 0), [(-0.088, 0.007), (-0.066, 0.0155)], "steel", n=20)
    c((0, mid - 0.066, 0), (0, mid - 0.054, 0), 0.0175, "gun", n=20)
    c((0, mid - 0.054, 0), (0, mid + 0.036, 0), 0.0125, "black", n=20)
    if left:
        c((0, mid - 0.0545, 0), (0, mid - 0.0535 + 0.09 * left, 0), 0.0148, "plasma", n=20)
    c((0, mid + 0.036, 0), (0, mid + 0.052, 0), 0.0175, "gun", n=20)
    for i in range(3):  # ribs that hold the glass
        a = i * TAU / 3
        b((math.cos(a) * 0.016, mid - 0.009, math.sin(a) * 0.016), (0.0018, 0.046, 0.0018), "steel", 0.0005)
    c((0, mid + 0.052, 0), (0, mid + (0.07 if left == 1 else 0.058), 0), 0.0095, "crimson", n=16)


PLACES = {
    "injection": [(injection,)], "injector": [(injector, 1), (injector, 0.66), (injector, 0.33), (injector, 0.1)],
    "forklift": [(forklift, False), (forklift, True)], "reel": [(reel, True), (reel, False)], "scanner": [(scanner, True), (scanner, False)], "desk": [(desk, True), (desk, False)],
    "sandbags": [(sandbags,)], "dish": [(dish, True), (dish, False)], "anvil": [(anvil,)], "ingots": [(ingots,)], "pillar": [(pillar, True), (pillar, False)], "organ": [(organ,)], "candles": [(candles, True), (candles, False)],
    "minecart": [(minecart,)], "drill": [(drill, True), (drill, False)], "cage": [(cage,)], "cauldron": [(cauldron, True), (cauldron, False)], "skulls": [(skulls, True), (skulls, False)],
}
