"""The lightning thrower, for Blender. White ceramic plates over dark steel, a copper coil round a core of light, two flat
prongs, a glass tube with the charge on its back. The "slide" of a frame is its charge: 0 ready, 1 the shot, 2 empty, 3 half full.
`level` 1: a second coil and a third prong. Run by tools/make_steel.py."""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from shapes import chamfered, guard, letter, play, rail, stock  # noqa: E402

STUFF = {
    "blued": ((0.105, 0.12, 0.145), 0.38, 1, "steel"), "dark": ((0.07, 0.076, 0.088), 0.44, 1, "steel"),
    "steel": ((0.27, 0.285, 0.31), 0.43, 1, "steel"), "screw": ((0.33, 0.34, 0.36), 0.36, 1, "steel"),
    "white": ((0.40, 0.41, 0.40), 0.62, 0, ""), "rubber": ((0.045, 0.045, 0.05), 0.85, 0, "rubber"), "copper": ((0.40, 0.17, 0.075), 0.45, 1, "steel"),
    "black": ((0.012, 0.012, 0.014), 0.9, 0, ""), "brass": ((0.34, 0.235, 0.085), 0.46, 1, "steel"),
    "plasma": ((0.08, 0.49, 0.6), 0.4, 2, ""), "volt": ((0.4, 0.91, 1.0), 0.4, 2, ""), "spent": ((0.015, 0.075, 0.095), 0.3, 0, ""),
}
B, F = 0.0185, -0.0145


def front(g, light, level):
    # the core and its coil: copper in turns between white rings
    g.lathe((0, B, 0), [(-0.352, 0.0002), (-0.352, 0.0118), (-0.196, 0.0118), (-0.196, 0.0002)], light, n=40)
    for i in range(14):
        z = -0.329 + i * 0.0088
        if i % 5 != 4 and i % 2 == 0:
            g.lathe((0, B, 0), [(z - 0.0026, 0.0115), (z - 0.0026, 0.0165), (z + 0.0026, 0.0165), (z + 0.0026, 0.0115), (z - 0.0026, 0.0115)], "copper", 0.0009, n=40)
    for z in (-0.3425, -0.2938, -0.2498, -0.2075):
        g.bar(chamfered(0.0205, 0.0205, 0.0205, 0.0085, 0.0085, 0, B), z - 0.0042, z + 0.0042, "white", 0.0009)
    if level == 1:  # a second coil, wider and before the first
        g.lathe((0, B, 0), [(-0.388, 0.0002), (-0.388, 0.0095), (-0.35, 0.0095), (-0.35, 0.0002)], light, n=40)
        for i in range(4):
            z = -0.3815 + i * 0.0088
            g.lathe((0, B, 0), [(z - 0.0028, 0.0125), (z - 0.0028, 0.0225), (z + 0.0028, 0.0225), (z + 0.0028, 0.0125), (z - 0.0028, 0.0125)], "copper", 0.001, n=44)
        g.bar(chamfered(0.0238, 0.0238, 0.0238, 0.0098, 0.0098, 0, B), -0.3935, -0.3868, "white", 0.0009)
    # the prongs: flat steel blades that come together, a copper tip on each
    ways = [] if level == 3 else [(-1, 0), (1, 0)] + ([(0, 1)] if level == 1 else [])
    for x, y in ways:
        def ring(z, r, t, w):  # t thick outwards, w wide along the side
            return [((x * (r + a)) + y * b, B + y * (r + a) + x * b, z) for a, b in ((-t, -w), (-t, w), (t, w), (t, -w))]
        g.loft([ring(-0.332, 0.0205, 0.0036, 0.0088), ring(-0.392, 0.0232, 0.0036, 0.0088), ring(-0.43, 0.0195, 0.0032, 0.0066), ring(-0.459, 0.0122, 0.0026, 0.0038)], "steel", 0.0007)
        g.loft([ring(-0.4555, 0.0128, 0.0032, 0.0046), ring(-0.4708, 0.0088, 0.0024, 0.0028)], "copper", 0.0006)
        g.loft([ring(-0.352, 0.0262, 0.0018, 0.0052), ring(-0.402, 0.0268, 0.0018, 0.0052)], "white", 0.0006)
        g.lathe((x * 0.0208, B + y * 0.0208, -0.417), [(-0.0062, 0.0002), (-0.0062, 0.0048), (0.0062, 0.0048), (0.0062, 0.0002)], "white", 0.0007, n=24)
    if level == 2:  # a burning glass before the tips, in a ring on four arms, and rings that lead to it
        for z, r in ((-0.4775, 0.0305), (-0.443, 0.0345)):
            g.lathe((0, B, 0), [(z - 0.0042, r - 0.0052), (z - 0.0042, r), (z + 0.0042, r), (z + 0.0042, r - 0.0052), (z - 0.0042, r - 0.0052)], "white" if r > 0.032 else "steel", 0.0008, n=60)
        g.lathe((0, B, 0), [(-0.4835, 0.0002), (-0.4822, 0.012), (-0.4785, 0.0255), (-0.4765, 0.0255), (-0.4728, 0.012), (-0.4715, 0.0002)], light, 0, n=48)
        for a in (math.radians(45 + 90 * k) for k in range(4)):
            c, s = math.cos(a), math.sin(a)
            g.loft([[(c * r - s * q, B + s * r + c * q, z) for r, q in ((far - 0.0022, -0.0028), (far - 0.0022, 0.0028), (far + 0.0018, 0.0028), (far + 0.0018, -0.0028))] for z, far in ((-0.345, 0.0225), (-0.41, 0.0335), (-0.481, 0.0318))], "copper", 0.0006)
    if level == 3:  # five horns like a fan, the lightning leaves each of them
        g.loft([[(x, B + y, z) for x, y in ((-w, -0.0075), (-w, 0.0075), (w, 0.0075), (w, -0.0075))] for z, w in ((-0.349, 0.0165), (-0.366, 0.0285), (-0.3785, 0.0325))], "white", 0.0012)
        for k in range(-2, 3):
            lean = k * 0.0105
            path = [(-0.372, k * 0.0115, 0.0042), (-0.405, k * 0.0115 + lean * 0.9, 0.0046), (-0.4405, k * 0.0115 + lean * 1.9, 0.0036), (-0.4585, k * 0.0115 + lean * 2.2, 0.0024)]
            g.loft([[(x + a, B + b, z) for a, b in ((-w, -w * 1.5), (-w, w * 1.5), (w, w * 1.5), (w, -w * 1.5))] for z, x, w in path], "steel", 0.0006)
            g.lathe((path[-1][1], B, 0), [(-0.4695, 0.0002), (-0.4675, 0.0042), (-0.463, 0.0052), (-0.4585, 0.0042), (-0.4565, 0.0002)], light, 0, n=24)
            g.lathe((path[0][1] + lean * 0.6, B, 0), [(-0.399, 0.0062), (-0.399, 0.0098), (-0.392, 0.0098), (-0.392, 0.0062), (-0.399, 0.0062)], "copper", 0.0007, n=28)
    if light != "spent" and level != 3:  # the spark between them
        r = [(0, B, -0.352), (0.004, B + 0.003, -0.374), (-0.004, B - 0.002, -0.396), (0.0045, B + 0.002, -0.419), (-0.003, B - 0.001, -0.44), (0, B, -0.462)]
        k = 0.0026 if light == "volt" else 0.0016
        g.loft([[(px + k * a, py + k * b, pz) for a, b in ((1, 0), (0, 1), (-1, 0), (0, -1))] for px, py, pz in r], "volt", 0)
    # what the left hand holds
    cuts = [g.box((0, F - 0.0165, -0.366 + i * 0.0125), (0.03, 0.0021, 0.0018), "black", 0) for i in range(12)]
    g.bar(chamfered(0.019, 0.0105, 0.0165, 0.0052, 0.0082, 0, F), -0.378, -0.2, "rubber", 0.0008, cuts=cuts)
    g.bar(chamfered(0.0172, 0.0098, 0.0152, 0.005, 0.0076, 0, F), -0.3825, -0.377, "dark", 0.0006)


def body(g, light):
    w, up, down, y = 0.0192, 0.0285, 0.0295, 0.0045
    g.bar(chamfered(w, up, down, 0.0085, 0.003, 0, y), -0.2005, -0.0705, "dark", 0.0007)
    # ceramic plates with a step between them, a window in the left one
    for x in (-1, 1):
        hole = g.box((x * (w + 0.002), y + 0.0055, -0.1605), (0.006, 0.0058, 0.0268), "black", 0)
        cuts = [hole] + (letter(g, w + 0.0032, y + 0.0035, -0.092, "dark") if x < 0 else [])
        g.loft([[(x * a, b, z) for a, b in ((w - 0.001, y + up - 0.0095), (w + 0.0032, y + up - 0.0125), (w + 0.0032, y - 0.0125), (w - 0.001, y - 0.0165))] for z in (-0.1965, -0.078)], "white", 0.0009, cuts=cuts)
        for i in range(4):
            g.box((x * (w + 0.0006), y + 0.0055, -0.1795 + i * 0.0127), (0.0016, 0.0044, 0.0046), light, 0.0006)
        for z in (-0.192, -0.0825):
            g.screw((x * (w + 0.0032), y - 0.0085, z), 0.0017, way=x, turned=z * 4000)
        g.box((x * (w + 0.0002), y - 0.0215, -0.135), (0.0009, 0.0036, 0.055), "blued", 0.0005)
    g.bar(chamfered(w + 0.0042, up + 0.0008, down - 0.002, 0.0098, 0.004, 0, y), -0.2055, -0.1985, "steel", 0.0007)
    g.bar(chamfered(w + 0.0036, up + 0.0004, down - 0.002, 0.0098, 0.004, 0, y), -0.0775, -0.0705, "steel", 0.0007)
    # the glass on its back, held by two blocks and a flat bar over it
    h = y + up + 0.0125
    g.lathe((0, h, 0), [(-0.184, 0.0002), (-0.184, 0.0092), (-0.092, 0.0092), (-0.092, 0.0002)], light, n=40)
    for z in (-0.1885, -0.138, -0.0875):
        g.bar(chamfered(0.0128, 0.0118, 0.0152, 0.0052, 0.002, 0, h), z - (0.0058 if z != -0.138 else 0.0025), z + (0.0058 if z != -0.138 else 0.0025), "dark" if z == -0.138 else "white", 0.0009)
    g.box((0, h + 0.0113, -0.138), (0.0026, 0.0014, 0.0505), "steel", 0.0004)
    g.lathe((0, h, 0), [(-0.082, 0.0002), (-0.082, 0.0078), (-0.0775, 0.0068), (-0.0775, 0.0002)], "brass", 0.0005, n=32)
    for x in (-1, 1):  # copper leads from the glass to the coil
        g.loft([[(x * (0.0062 + a), h + b + q, z) for a, b in ((-0.0021, -0.0021), (-0.0021, 0.0021), (0.0021, 0.0021), (0.0021, -0.0021))] for z, q in ((-0.193, 0), (-0.203, -0.001), (-0.2115, -0.0085))], "copper", 0.0007)
    guard(g, y - down)


def build(g, charge, level):
    light = ("plasma", "volt", "spent", "plasma")[int(charge)]
    front(g, light, level)
    body(g, light)
    # a cable at its left side
    path = [(-0.0225, -0.016, -0.2), (-0.031, -0.0245, -0.18), (-0.0325, -0.029, -0.14), (-0.031, -0.0255, -0.1), (-0.0215, -0.018, -0.08)]
    g.loft([[(x + math.cos(a) * 0.0042, y + math.sin(a) * 0.0042, z) for a in (2 * math.pi * k / 12 for k in range(12))] for x, y, z in path], "rubber", 0)
    for x, y, z in (path[0], path[-1]):
        g.lathe((x, y, z), [(-0.0045, 0.0002), (-0.0045, 0.0064), (0.0045, 0.0064), (0.0045, 0.0002)], "brass", 0.0006, n=24)
    stock(g)


play(STUFF, build)
