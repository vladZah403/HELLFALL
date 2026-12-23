"""The flamethrower, for Blender. A flared mouth in a cage, a small flame that always burns beside it, two bottles on its back,
a dial. The "slide" of a frame is its heat: 0 only the small flame, 1 and 2 while it blows. `level` 1: a wide crown and a third bottle.
Run by tools/make_steel.py."""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from shapes import chamfered, guard, letter, play, rail, stock  # noqa: E402

STUFF = {
    "blued": ((0.115, 0.125, 0.14), 0.4, 1, "steel"), "dark": ((0.075, 0.078, 0.085), 0.45, 1, "steel"),
    "steel": ((0.26, 0.265, 0.275), 0.44, 1, "steel"), "screw": ((0.33, 0.34, 0.36), 0.36, 1, "steel"), "burnt": ((0.115, 0.075, 0.065), 0.5, 1, "steel"),
    "rust": ((0.23, 0.062, 0.03), 0.64, 0, ""), "rubber": ((0.05, 0.05, 0.054), 0.85, 0, "rubber"), "white": ((0.42, 0.41, 0.37), 0.62, 0, ""),
    "black": ((0.012, 0.012, 0.014), 0.9, 0, ""), "brass": ((0.34, 0.235, 0.085), 0.46, 1, "steel"), "copper": ((0.36, 0.16, 0.075), 0.46, 1, "steel"),
    "hot": ((1.0, 0.45, 0.12), 0.4, 2, ""), "flame": ((1.0, 0.66, 0.25), 0.4, 2, ""),
}
B, F = 0.0185, -0.0145


def mouth(g, heat, level):
    # inside: the nozzle; outside: a cage with slots that widens forwards
    g.pipe((0, B, 0), -0.4405, -0.2, 0.0098, 0.0068, "burnt", n=40)
    cuts = []
    for k in range(8):
        a = math.radians(k * 45 + 22.5)
        cuts.append(g.box((math.cos(a) * 0.021, B + math.sin(a) * 0.021, -0.428), (0.012, 0.0036, 0.0165), "black", 0.001, turned=(0, 0, k * 45 + 22.5)))
    g.lathe((0, B, 0), [(-0.394, 0.0095), (-0.394, 0.0158), (-0.4, 0.0178), (-0.4565, 0.0232), (-0.4708, 0.0238), (-0.4708, 0.0212), (-0.456, 0.0206), (-0.404, 0.0155), (-0.394, 0.0095)], "burnt", 0.0006, n=56, cuts=cuts)
    g.lathe((0, B, 0), [(-0.4708, 0.0208), (-0.4708, 0.025), (-0.4625, 0.025), (-0.4625, 0.0208), (-0.4708, 0.0208)], "steel", 0.0007, n=56)
    if heat:
        g.lathe((0, B, 0), [(-0.452, 0.0002), (-0.452, 0.0165), (-0.405, 0.0125), (-0.405, 0.0002)], "hot", 0, n=40)
    if level:
        slots = [g.box((math.cos(a) * 0.034, B + math.sin(a) * 0.034, -0.4768), (0.0085, 0.0028, 0.012), "black", 0, turned=(0, 0, math.degrees(a))) for a in (2 * math.pi * k / 12 for k in range(12))]
        g.lathe((0, B, 0), [(-0.4485, 0.0238), (-0.4485, 0.0272), (-0.4842, 0.0345), (-0.4842, 0.0318), (-0.4625, 0.0248), (-0.4485, 0.0238)], "steel", 0.0006, n=60, cuts=slots)
    # the pipe: flat rings, a clamp
    for i in range(8):
        z = -0.376 + i * 0.0118
        g.bar(chamfered(0.0148, 0.0148, 0.0148, 0.0062, 0.0062, 0, B), z - 0.0021, z + 0.0021, "dark", 0.0006)
    g.lathe((0, B, 0), [(-0.29, 0.0002), (-0.29, 0.0128), (-0.198, 0.0128), (-0.198, 0.0002)], "blued", n=40)
    g.bar(chamfered(0.0165, 0.0165, 0.0165, 0.007, 0.007, 0, B), -0.262, -0.252, "steel", 0.0008)
    # the small flame on a bent copper pipe
    path = [(-0.0215, 0.013, -0.2), (-0.0235, 0.0145, -0.26), (-0.0255, 0.0175, -0.33), (-0.0305, 0.0225, -0.385), (-0.033, 0.0275, -0.418)]
    g.loft([[(x + math.cos(a) * 0.0027, y + math.sin(a) * 0.0027, z) for a in (2 * math.pi * k / 12 for k in range(12))] for x, y, z in path], "copper", 0)
    g.lathe((-0.0333, 0.0278, 0), [(-0.437, 0.0034), (-0.437, 0.0052), (-0.417, 0.0052), (-0.415, 0.0036), (-0.415, 0.0002), (-0.43, 0.0002), (-0.437, 0.0034)], "steel", 0.0005, n=24)
    tall = 0.0035 * heat
    g.loft([[(-0.0333 + math.cos(a) * r, 0.0285 + lift + math.sin(a) * r, z) for a in (2 * math.pi * k / 10 for k in range(10))] for z, r, lift in ((-0.436, 0.0024, 0), (-0.442, 0.0038, 0.002), (-0.449, 0.0028, 0.007 + tall), (-0.453, 0.0004, 0.014 + tall * 2))], "flame", 0)
    cuts = [g.box((0, F - 0.0165, -0.366 + i * 0.0125), (0.03, 0.0021, 0.0018), "black", 0) for i in range(12)]
    g.bar(chamfered(0.019, 0.0105, 0.0165, 0.0052, 0.0082, 0, F), -0.378, -0.2, "rubber", 0.0008, cuts=cuts)
    g.bar(chamfered(0.0172, 0.0098, 0.0152, 0.005, 0.0076, 0, F), -0.3825, -0.377, "dark", 0.0006)


def body(g):
    w, up, down, y = 0.0195, 0.0285, 0.0295, 0.0045
    seams = [g.box((x * w, y - 0.0175, -0.138), (0.0005, 0.0005, 0.08), "black", 0) for x in (-1, 1)]
    g.bar(chamfered(w, up, down, 0.0085, 0.003, 0, y), -0.2005, -0.0705, "blued", 0.0007, cuts=seams)
    g.bar(chamfered(w + 0.0012, up + 0.0008, down - 0.002, 0.0088, 0.004, 0, y), -0.2055, -0.1975, "dark", 0.0007)
    marks = letter(g, w + 0.0014, y + 0.003, -0.0865)
    for x in (-1, 1):
        g.box((x * (w + 0.0002), y + 0.002, -0.118), (0.0012, 0.0145, 0.0425), "rust", 0.0009, cuts=marks if x < 0 else ())
        for z in (-0.157, -0.079):
            for h in (-0.0095, 0.0135):
                g.screw((x * (w + 0.0014), y + h, z), 0.0016, way=x, turned=z * 4000 + h * 3000)
    # the dial: how much is in the bottles
    x, h, z = -w - 0.0012, y + 0.002, -0.127
    g.lathe((x, h, z), [(0.0005, 0.0002), (0.0005, 0.0125), (-0.0058, 0.0125), (-0.0066, 0.0115), (-0.0066, 0.0102), (-0.0052, 0.0102), (-0.0052, 0.0002)], "brass", 0.0004, n=40, axis="x")
    g.lathe((x, h, z), [(-0.005, 0.0002), (-0.005, 0.0103), (-0.0054, 0.0103), (-0.0054, 0.0002)], "white", 0, n=40, axis="x")
    for k in range(7):
        a = math.radians(-30 + k * 40)
        g.box((x - 0.0055, h + math.sin(a) * 0.0084, z + math.cos(a) * 0.0084), (0.0002, 0.0014, 0.0004), "black", 0, turned=(90 - math.degrees(a), 0, 0))
    g.box((x - 0.0058, h + 0.0028, z - 0.0018), (0.0003, 0.0056, 0.0006), "rust", 0, turned=(-32, 0, 0))
    guard(g, y - down)
    return y + up


def bottles(g, top, level):
    r, y = 0.0135, top + 0.0145
    g.box((0, top + 0.0025, -0.135), (0.0125, 0.0042, 0.05), "dark", 0.0009)
    places = [(-0.0142, y), (0.0142, y)] + ([(0, y + 0.0215)] if level else [])
    for n, (x, h) in enumerate(places):
        g.lathe((x, h, 0), [(-0.1935, 0.0002), (-0.1935, 0.0052), (-0.187, 0.0095), (-0.1785, r), (-0.0965, r), (-0.089, 0.0098), (-0.0845, 0.0052), (-0.0845, 0.0002)], "rust" if n < 2 else "brass", 0.0006, n=44)
        for z in (-0.169, -0.106):
            g.lathe((x, h, 0), [(z - 0.0034, r - 0.001), (z - 0.0034, r + 0.0012), (z + 0.0034, r + 0.0012), (z + 0.0034, r - 0.001), (z - 0.0034, r - 0.001)], "steel", 0.0005, n=44)
        g.lathe((x, h, 0), [(-0.086, 0.0002), (-0.086, 0.0062), (-0.0785, 0.0062), (-0.0785, 0.0002)], "brass", 0.0006, n=6)
        g.lathe((x, h, 0), [(-0.2, 0.0002), (-0.2, 0.0046), (-0.192, 0.0046), (-0.192, 0.0002)], "brass", 0.0005, n=6)
        way = [(x, h, -0.199), (x * 0.9, h - 0.001, -0.208), (x * 0.65, h - 0.009, -0.2155), (x * 0.45, B + 0.011, -0.219)]
        g.loft([[(a + math.cos(q) * 0.0027, b + math.sin(q) * 0.0027, c) for q in (2 * math.pi * k / 12 for k in range(12))] for a, b, c in way], "copper", 0)


def build(g, heat, level):
    mouth(g, heat, level)
    bottles(g, body(g), level)
    stock(g)


play(STUFF, build)
