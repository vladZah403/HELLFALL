"""The automatic, for Blender. Dark steel with dark blue plates, a round drum at its left side, slots in the fore-end.
`level` 1: a jacket with holes round the barrel, it stays cool longer. Run by tools/make_steel.py."""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from shapes import chamfered, guard, letter, play, rail, scope, stock  # noqa: E402

STUFF = {
    "blued": ((0.115, 0.13, 0.155), 0.38, 1, "steel"), "dark": ((0.075, 0.08, 0.09), 0.44, 1, "steel"),
    "steel": ((0.27, 0.28, 0.30), 0.43, 1, "steel"), "screw": ((0.33, 0.34, 0.36), 0.36, 1, "steel"),
    "navy": ((0.06, 0.115, 0.235), 0.58, 0, ""), "rubber": ((0.05, 0.05, 0.054), 0.85, 0, "rubber"),
    "black": ((0.012, 0.012, 0.014), 0.9, 0, ""), "lens": ((0.15, 0.75, 1.0), 0.4, 2, ""), "brass": ((0.34, 0.235, 0.085), 0.46, 1, "steel"), "orange": ((0.5, 0.2, 0.035), 0.62, 0, ""),
}
B, F = 0.0185, -0.0125  # the heights of the barrel and of the fore-end


def three(g, turned):
    """Three barrels round an axle, a motor behind them with a belt of teeth."""
    r = 0.0128
    for k in range(3):
        a = math.radians(90 + turned + 120 * k)
        g.pipe((math.cos(a) * r, B + math.sin(a) * r, 0), -0.4708, -0.232, 0.0072, 0.0048, "steel", lip=0.0008, n=32)
    g.lathe((0, B, 0), [(-0.462, 0.0002), (-0.462, 0.0046), (-0.232, 0.0046), (-0.232, 0.0002)], "dark", n=24)
    for z, wide in ((-0.4545, 0.0062), (-0.372, 0.0045), (-0.296, 0.0045)):
        holes = [g.lathe((math.cos(a) * 0.0195, B + math.sin(a) * 0.0195, z), [(-0.02, 0.0036), (0.02, 0.0036)], "black", 0, n=20) for a in (math.radians(30 + turned + 120 * k) for k in range(3))]
        g.lathe((0, B, 0), [(z - wide, 0.0002), (z - wide, 0.0212), (z - wide + 0.001, 0.0222), (z + wide - 0.001, 0.0222), (z + wide, 0.0212), (z + wide, 0.0002)], "blued", 0.0005, n=48, cuts=holes)
    teeth = [g.box((math.cos(a) * 0.0252, B + math.sin(a) * 0.0252, -0.2475), (0.0022, 0.0014, 0.0062), "black", 0, turned=(0, 0, math.degrees(a))) for a in (math.radians(turned + 20 * k) for k in range(18))]
    g.lathe((0, B, 0), [(-0.2545, 0.0002), (-0.2545, 0.0245), (-0.2405, 0.0245), (-0.2405, 0.0002)], "steel", 0.0005, n=54, cuts=teeth)
    g.lathe((0, B, 0), [(-0.238, 0.0002), (-0.238, 0.0232), (-0.23, 0.0252), (-0.2, 0.0252), (-0.2, 0.0002)], "dark", 0.0008, n=48)
    g.lathe((-0.0235, B + 0.0185, 0), [(-0.262, 0.0002), (-0.262, 0.0086), (-0.258, 0.0098), (-0.205, 0.0098), (-0.205, 0.0002)], "navy", 0.0006, n=36)  # the motor
    g.lathe((-0.0235, B + 0.0185, 0), [(-0.268, 0.0002), (-0.268, 0.0042), (-0.262, 0.0042), (-0.262, 0.0002)], "brass", 0.0004, n=24)
    for z in (-0.25, -0.215):
        g.lathe((-0.0235, B + 0.0185, 0), [(z - 0.002, 0.0094), (z - 0.002, 0.0108), (z + 0.002, 0.0108), (z + 0.002, 0.0094), (z - 0.002, 0.0094)], "steel", 0.0003, n=36)


def long_barrel(g):
    """For one shot far away: a thick fluted barrel, a large brake, two legs folded under it."""
    flutes = [g.box((math.cos(a) * 0.0122, B + math.sin(a) * 0.0122, -0.335), (0.0022, 0.0016, 0.085), "black", 0.0004, turned=(0, 0, math.degrees(a))) for a in (2 * math.pi * k / 8 for k in range(8))]
    g.lathe((0, B, 0), [(-0.475, 0.0002), (-0.475, 0.0098), (-0.43, 0.0104), (-0.425, 0.0118), (-0.2, 0.0128), (-0.2, 0.0002)], "steel", 0.0004, n=48, cuts=flutes)
    cuts = [g.lathe((0, B, 0), [(-0.54, 0.0066), (-0.47, 0.0066)], "black", 0, n=32)] + [g.box((0, B, z), (0.03, 0.0068, 0.0046), "black", 0.0006, turned=(0, 0, 0)) for z in (-0.4835, -0.4985)]
    g.bar(chamfered(0.0188, 0.0135, 0.0135, 0.006, 0.006, 0, B), -0.5125, -0.469, "dark", 0.0009, cuts=cuts)
    g.lathe((0, B, 0), [(-0.4705, 0.0002), (-0.4705, 0.0122), (-0.4635, 0.0122), (-0.4635, 0.0002)], "orange", 0.0004, n=40)
    g.bar(chamfered(0.0178, 0.0152, 0.0172, 0.006, 0.004, 0, B), -0.424, -0.412, "dark", 0.0008)
    for x in (-1, 1):
        g.loft([[(x * (0.0215 + a), B - 0.0085 + b, z) for a, b in ((-0.0028, -0.0028), (-0.0028, 0.0028), (0.0028, 0.0028), (0.0028, -0.0028))] for z in (-0.418, -0.272)], "steel", 0.0006)
        g.box((x * 0.0215, B - 0.0085, -0.268), (0.0042, 0.0042, 0.0062), "rubber", 0.0012)


def barrel(g, level, turned=0):
    if level == 2:
        return three(g, turned)
    if level == 3:
        return long_barrel(g)
    g.pipe((0, B, 0), -0.4445, -0.196, 0.0084, 0.005, "steel", n=40)
    # the brake: a six-sided block, the gas leaves it to the sides and upwards
    cuts = [g.lathe((0, B, 0), [(-0.48, 0.0064), (-0.432, 0.0064)], "black", 0, n=32)]
    for i in range(3):
        z = -0.4625 + i * 0.0092
        cuts += [g.box((0, B, z), (0.03, 0.0046, 0.0023), "black", 0, turned=(12, 0, 0)), g.box((0, B + 0.012, z), (0.0046, 0.006, 0.0021), "black", 0)]
    g.bar(chamfered(0.0128, 0.0122, 0.0122, 0.0052, 0.0052, 0, B), -0.4708, -0.4365, "dark", 0.0008, cuts=cuts)
    g.lathe((0, B, 0), [(-0.437, 0.0002), (-0.437, 0.0106), (-0.4315, 0.0106), (-0.4315, 0.0002)], "steel", n=36)
    if level:
        holes = []
        for a in (90, 135, 180, 225, 45, 0):
            for i in range(8):
                x, y = math.cos(math.radians(a)), math.sin(math.radians(a))
                z = -0.4135 + i * 0.0262 + (0.0131 if a % 90 else 0)
                if z < -0.215:
                    holes.append(g.box((x * 0.0185, B + y * 0.0185, z), (0.006, 0.0036, 0.0078), "black", 0.0022, turned=(0, 0, a)))
        g.lathe((0, B, 0), [(-0.4285, 0.0158), (-0.4285, 0.0186), (-0.2, 0.0186), (-0.2, 0.0158), (-0.4285, 0.0158)], "blued", 0.0004, n=48, cuts=holes)
        g.lathe((0, B, 0), [(-0.4315, 0.0088), (-0.4315, 0.0202), (-0.4225, 0.0202), (-0.4225, 0.0088), (-0.4315, 0.0088)], "steel", 0.0007, n=48)
        g.lathe((0, B, 0), [(-0.4305, 0.0088), (-0.4305, 0.014), (-0.4295, 0.014), (-0.4295, 0.0088), (-0.4305, 0.0088)], "orange", 0.0002, n=48)
    else:  # rings that cool it, and the pipe for the gas over it
        for i in range(9):
            g.lathe((0, B, 0), [(-0.3995 + i * 0.0128, 0.0002), (-0.3995 + i * 0.0128, 0.0128), (-0.3947 + i * 0.0128, 0.0128), (-0.3947 + i * 0.0128, 0.0002)], "dark", 0.0005, n=40)
        g.lathe((0, B + 0.0155, 0), [(-0.408, 0.0002), (-0.408, 0.0038), (-0.196, 0.0038), (-0.196, 0.0002)], "steel", n=24)
        g.bar(chamfered(0.0066, 0.0125, 0.0125, 0.003, 0.003, 0, B + 0.0085), -0.4135, -0.4015, "dark", 0.0006)
    # the sight: a blade between two ears
    top = B + (0.0186 if level else 0.0205)
    z = -0.409
    g.box((0, top + 0.001, z), (0.0072, 0.0022, 0.0062), "dark", 0.0005)
    for x in (-1, 1):
        g.box((x * 0.0062, top + 0.0068, z), (0.0011, 0.0058, 0.005), "dark", 0.0004, turned=(0, 0, -x * 8))
    g.box((0, top + 0.0062, z), (0.0009, 0.0046, 0.0016), "steel", 0.0002)
    g.box((0, top + 0.0098, z + 0.0014), (0.0009, 0.0009, 0.0004), "orange", 0)


def fore(g, level):
    z0, z1 = -0.386, -0.2
    slots = []
    for x in (-1, 1):
        for i in range(5):
            slots.append(g.box((x * 0.0198, F + 0.0035, -0.369 + i * 0.033), (0.0035, 0.0028, 0.0112), "black", 0.001))
    slots += [g.box((0, F - 0.0192, z0 + 0.018 + i * 0.0125), (0.03, 0.0021, 0.0018), "black", 0) for i in range(13)]
    g.bar(chamfered(0.0195, 0.0132, 0.0192, 0.0062, 0.0082, 0, F), z0, z1, "rubber", 0.0008, cuts=slots)
    g.bar(chamfered(0.0178, 0.0125, 0.0178, 0.0058, 0.0076, 0, F), z0 - 0.0042, z0 + 0.001, "dark", 0.0006)
    g.box((-0.0146, F + 0.0136, -0.29), (0.0032, 0.0016, 0.082), "blued", 0.0004)


def body(g, slide):
    w, up, down, y = 0.0198, 0.0312, 0.0295, 0.0045
    way = g.box((-w, y + 0.0205, -0.142), (0.0042, 0.0022, 0.0335), "black", 0)  # the bolt's handle runs in it
    port = g.box((0.0165, y + 0.0165, -0.15), (0.0062, 0.0085, 0.0245), "black", 0)
    seams = [g.box((x * w, y - 0.0175, -0.138), (0.0005, 0.0005, 0.08), "black", 0) for x in (-1, 1)]
    g.bar(chamfered(w, up, down, 0.0075, 0.003, 0, y), -0.2005, -0.0705, "blued", 0.0007, cuts=[way, port, *seams])
    g.bar(chamfered(w + 0.0008, up + 0.0008, down - 0.002, 0.0078, 0.003, 0, y), -0.2045, -0.197, "dark", 0.0006)
    # a blue plate on each side, let in with four screws
    marks = letter(g, w + 0.0014, y + 0.0015, -0.086)
    g.box((-w - 0.0004, y + 0.0015, -0.0975), (0.001, 0.0128, 0.0228), "navy", 0.0008, cuts=marks)
    g.box((w + 0.0004, y - 0.004, -0.12), (0.001, 0.0075, 0.044), "navy", 0.0008)
    for z in (-0.1175, -0.0775):
        for h in (-0.0085, 0.0115):
            g.screw((-w - 0.0014, y + h, z), 0.0015, turned=z * 3000 + h * 4000)
    g.box((-w - 0.0062, y + 0.0205, -0.169 + slide), (0.0068, 0.0021, 0.0036), "steel", 0.0006)
    g.lathe((0, y + 0.0205, -0.169 + slide), [(-w - 0.0165, 0.0002), (-w - 0.0165, 0.0044), (-w - 0.0105, 0.0044), (-w - 0.0105, 0.0002)], "steel", 0.0006, n=28, axis="x")
    g.box((0.0165, y + 0.0165, -0.15 + slide * 0.7), (0.0036, 0.0074, 0.0235), "steel", 0.0006)
    rail(g, y + up, -0.196, -0.106)
    # the rear sight: two ears and a notch
    notch = g.box((0, y + up + 0.0118, -0.092), (0.0021, 0.0035, 0.02), "black", 0)
    g.box((0, y + up + 0.0052, -0.092), (0.0108, 0.0072, 0.0072), "dark", 0.0009, cuts=[notch])
    for x in (-1, 1):
        g.box((x * 0.0056, y + up + 0.0088, -0.0846), (0.0009, 0.0009, 0.0003), "orange", 0)
        g.lathe((0, y + up + 0.003, -0.092), [(x * 0.0108, 0.0002), (x * 0.0108, 0.0036), (x * 0.0138, 0.0036), (x * 0.0138, 0.0002)], "steel", 0.0004, n=24, axis="x")
    guard(g, y - down)


def drum(g):
    """Its round back looks at the player: a steel lid with six windows, brass behind them."""
    x, y, z = -0.0565, -0.0135, -0.1455
    g.box((-0.028, y + 0.006, z), (0.0125, 0.0125, 0.019), "dark", 0.0012)
    ribs = [g.box((x + math.cos(a) * 0.0355, y + math.sin(a) * 0.0355, z), (0.0016, 0.0028, 0.0165), "black", 0, turned=(0, 0, math.degrees(a))) for a in (2 * math.pi * k / 20 for k in range(20))]
    g.lathe((x, y, 0), [(z - 0.0275, 0.0002), (z - 0.0275, 0.0325), (z - 0.0245, 0.0352), (z + 0.0245, 0.0352), (z + 0.026, 0.0335), (z + 0.026, 0.0002)], "blued", 0.0006, n=60, cuts=ribs)
    for a in (z - 0.0215, z + 0.0215):
        g.lathe((x, y, 0), [(a - 0.0028, 0.03), (a - 0.0028, 0.0364), (a + 0.0028, 0.0364), (a + 0.0028, 0.03), (a - 0.0028, 0.03)], "steel", 0.0006, n=60)
    holes = [g.lathe((x + math.cos(a) * 0.0212, y + math.sin(a) * 0.0212, z + 0.03), [(-0.0045, 0.0062), (0.004, 0.0062)], "black", 0, n=28) for a in (2 * math.pi * (k + 0.5) / 6 for k in range(6))]
    g.lathe((x, y, z), [(0.0262, 0.0002), (0.0262, 0.0306), (0.0282, 0.0306), (0.0296, 0.029), (0.0296, 0.0002)], "dark", 0.0004, n=60, cuts=holes)
    for k in range(6):
        a = 2 * math.pi * (k + 0.5) / 6
        cx, cy = x + math.cos(a) * 0.0212, y + math.sin(a) * 0.0212
        g.lathe((cx, cy, z), [(0.0255, 0.0002), (0.0255, 0.0052), (0.0272, 0.0052), (0.0272, 0.0002)], "brass", 0.0003, n=28)
        g.lathe((cx, cy, z), [(0.027, 0.0002), (0.027, 0.0017), (0.0275, 0.0017), (0.0275, 0.0002)], "dark", 0, n=20)
    g.lathe((x, y, z), [(0.029, 0.0002), (0.029, 0.0105), (0.0318, 0.0095), (0.0318, 0.0002)], "navy", 0.0005, n=40)
    g.lathe((x, y, z), [(0.031, 0.0002), (0.031, 0.0048), (0.0338, 0.0042), (0.0338, 0.0002)], "steel", 0.0004, n=32)


def build(g, slide, level):
    barrel(g, level, slide * 1200)
    if level == 3:
        scope(g, 0.0045 + 0.0312 + 0.0036, -0.213, -0.075, 0.0118)
    fore(g, level)
    body(g, slide)
    drum(g)
    stock(g)


play(STUFF, build)
