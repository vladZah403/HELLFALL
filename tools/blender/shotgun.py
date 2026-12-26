"""The shotgun, for Blender. Blued steel, a wooden pump and stock, rubber at the end. `level` 1: a second barrel.
Run by tools/make_steel.py: blender -b --python tools/blender/shotgun.py -- job.json"""

import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import shapes  # noqa: E402
from shapes import Gun, chamfered, shoot  # noqa: E402

STUFF = {  # colour as it is seen (not linear), rough, metal, surface
    "blued": ((0.115, 0.13, 0.155), 0.36, 1, "steel"), "dark": ((0.075, 0.08, 0.09), 0.43, 1, "steel"),
    "steel": ((0.25, 0.265, 0.285), 0.42, 1, "steel"), "screw": ((0.33, 0.34, 0.36), 0.35, 1, "steel"),
    "wood": ((0.30, 0.155, 0.075), 0.64, 0, "wood"), "rubber": ((0.045, 0.045, 0.05), 0.85, 0, "rubber"),
    "black": ((0.012, 0.012, 0.014), 0.9, 0, ""), "shell": ((0.31, 0.05, 0.04), 0.6, 0, ""), "brass": ((0.34, 0.235, 0.085), 0.46, 1, "steel"),
    "drum": ((0.19, 0.2, 0.135), 0.5, 1, "steel"), "burnt": ((0.235, 0.15, 0.13), 0.4, 1, "steel"), "hot": ((1.0, 0.45, 0.12), 0.4, 2, ""), "oil": ((0.36, 0.055, 0.03), 0.5, 0, ""), "fire": ((0.5, 0.2, 0.035), 0.6, 0, ""),
}
B, T = 0.0185, -0.0125  # the heights of the barrel and of the tube under it
PUMP = -0.318


def body(g, level):
    pair = [-0.0136, 0.0136] if level == 1 else [0.0]
    wide = 0.0136 if level == 1 else 0.0
    # barrels: a crown at the muzzle, a flat rib on small feet, a bead
    for x in pair:
        g.pipe((x, B, 0), -0.4708, -0.196, 0.0119, 0.0092, "blued", lip=0.0012, n=48)
        g.lathe((x, B, 0), [(-0.196, 0.0119), (-0.196, 0.0142), (-0.214, 0.0142), (-0.217, 0.0119), (-0.196, 0.0119)], "dark", n=48)
    top = B + 0.0119
    if level == 1:  # the web between the barrels
        g.box((0, B, -0.332), (0.0042, 0.0026, 0.134), "dark", 0.0004)
        top = B + 0.0052  # the rib lies low between them
    for i in range(9):
        g.box((0, top + 0.001, -0.449 + i * 0.0292), (0.0024, 0.0022, 0.0028), "dark", 0.0003)
    teeth = [g.box((0, top + 0.0052, -0.452 + i * 0.0082), (0.02, 0.0005, 0.0009), "black", 0) for i in range(29)]
    g.box((0, top + 0.0038, -0.333), (0.0034 - wide * 0.03, 0.0013, 0.1305), "blued", 0.0003, cuts=teeth)
    g.lathe((0, top + 0.0052, -0.4565), [(0, 0.0024), (0.0022, 0.0022), (0.0036, 0.0011)], "brass", 0.0003, n=20, axis="y")
    # the tube for the shells: its cap is knurled
    g.lathe((0, T, 0), [(-0.452, 0.0112), (-0.196, 0.0112)], "dark", n=40)
    cuts = [g.box((math.cos(a) * 0.0135, T + math.sin(a) * 0.0135, -0.4535), (0.0011, 0.0011, 0.0062), "black", 0, turned=(0, 0, math.degrees(a) + 45)) for a in (math.pi * 2 * k / 18 for k in range(18))]
    g.lathe((0, T, 0), [(-0.4465, 0.013), (-0.4605, 0.013), (-0.4632, 0.0108), (-0.4632, 0.0002), (-0.4465, 0.0002)], "steel", n=36, cuts=cuts)
    # a clamp holds barrel and tube together, one screw through it
    w = 0.0148 + wide
    g.bar([(-w, B - 0.004), (-w, B + 0.006), (-w + 0.004, B + 0.0128), (w - 0.004, B + 0.0128), (w, B + 0.006), (w, B - 0.004), (0.0138, T + 0.006), (0.0138, T - 0.009), (0.0085, T - 0.0142), (-0.0085, T - 0.0142), (-0.0138, T - 0.009), (-0.0138, T + 0.006)], -0.437, -0.4275, "dark", 0.0007)
    g.screw((-0.0142, 0.003, -0.4323), 0.0032, turned=35)


def pump(g, slide):
    z0, z1 = PUMP - 0.066 + slide, PUMP + 0.066 + slide
    # wood: an eight-sided grip, thinner at its ends, with deep cuts for the fingers
    def ring(z, w, up, down):
        return [(x, y, z) for x, y in chamfered(w, up, down, 0.0062, 0.0082, 0, T)]
    rings = [ring(z0, 0.0166, 0.0128, 0.0162), ring(z0 + 0.007, 0.0198, 0.0132, 0.0192)]
    for i in range(7):
        z = z0 + 0.0185 + i * 0.0143
        rings += [ring(z - 0.0024, 0.0198, 0.0132, 0.0192), ring(z - 0.0012, 0.0178, 0.0132, 0.0172), ring(z + 0.0012, 0.0178, 0.0132, 0.0172), ring(z + 0.0024, 0.0198, 0.0132, 0.0192)]
    rings += [ring(z1 - 0.007, 0.0198, 0.0132, 0.0192), ring(z1, 0.0168, 0.0128, 0.0162)]
    g.loft(rings, "wood", 0.0004)
    for z in (z0 - 0.0014, z1 + 0.0014):  # steel at both ends
        g.bar(chamfered(0.0152, 0.0122, 0.0148, 0.005, 0.0066, 0, T), z - 0.0016, z + 0.0016, "dark", 0.0004)
    for x in (-1, 1):  # two bars to the bolt
        g.box((x * 0.0136, T + 0.0045, z1 + 0.05), (0.0011, 0.0038, 0.05), "steel", 0.0003)


def receiver(g, slide, level):
    w, up, down = 0.0198, 0.0312, 0.0295
    y = 0.0045
    port = g.box((0.0145, y + up - 0.004, -0.1435), (0.0088, 0.0095, 0.0275), "black", 0)
    seams = [g.box((x * w, y - 0.0145, -0.138), (0.0005, 0.0005, 0.08), "black", 0) for x in (-1, 1)]  # the frame of the trigger is a part of its own
    low = [g.box((x * w, y - 0.0255, -0.0985), (0.0006, 0.011, 0.0005), "black", 0) for x in (-1, 1)]
    letter = []
    for dz in (-0.0032, 0.0032):  # a small engraved H
        letter.append(g.box((-w, y + 0.0125, -0.0825 + dz), (0.0004, 0.0046, 0.0007), "black", 0))
    letter.append(g.box((-w, y + 0.0125, -0.0825), (0.0004, 0.0007, 0.0032), "black", 0))
    for at, half in (((-w + 0.00005, y + 0.0125, -0.0857), (0.0002, 0.0044, 0.0006)), ((-w + 0.00005, y + 0.0125, -0.0793), (0.0002, 0.0044, 0.0006)), ((-w + 0.00005, y + 0.0125, -0.0825), (0.0002, 0.0006, 0.003))):
        g.box(at, half, "steel", 0)  # bare metal at the bottom of the cut
    g.bar(chamfered(w, up, down, 0.0075, 0.003, 0, y), -0.2005, -0.0705, "blued", 0.0007, cuts=[port, *seams, *low, *letter])
    g.box((0.012, y + up - 0.0098, -0.1435), (0.007, 0.0012, 0.027), "black", 0)  # the dark inside
    g.box((0.0138, y + up - 0.0056, -0.1435 + slide), (0.0056, 0.0034, 0.0255), "steel", 0.0006)  # the bolt
    g.box((0.0208, y + up - 0.0075, -0.153 + slide), (0.004, 0.0022, 0.0034), "steel", 0.0005)  # its handle
    # the front ring, a rail on top with cuts across
    wide = 0.0136 if level == 1 else 0.0
    if level == 1:
        g.bar(chamfered(w + 0.0075, 0.0145, 0.0145, 0.0065, 0.004, 0, B), -0.2068, -0.19, "blued", 0.0008)
    g.bar(chamfered(w + 0.0006, up + 0.0006, down - 0.002, 0.0078, 0.003, 0, y), -0.2035, -0.198, "dark", 0.0006)
    cuts = [g.box((0, y + up + 0.0044, -0.188 + i * 0.0092), (0.02, 0.0013, 0.0021), "black", 0) for i in range(12)]
    g.bar([(-0.0052, y + up - 0.0004), (-0.0052, y + up + 0.0014), (-0.0068, y + up + 0.0028), (-0.0056, y + up + 0.0044), (0.0056, y + up + 0.0044), (0.0068, y + up + 0.0028), (0.0052, y + up + 0.0014), (0.0052, y + up - 0.0004)], -0.195, -0.079, "dark", 0.0003, cuts=cuts)
    for z, h, r in ((-0.186, 0.003, 0.0034), (-0.0765, -0.007, 0.003)):
        g.screw((-w, y + h, z), r, turned=z * 4000)
    for z, h in ((-0.122, -0.021), (-0.0845, -0.021)):  # pins
        g.lathe((-w, y + h, z), [(0.0003, 0.0002), (0.0003, 0.0023), (-0.0006, 0.0019), (-0.0006, 0.0002)], "steel", 0.0002, n=20, axis="x")
    # the catch of the bolt, the safety, the guard and the trigger
    g.box((-w - 0.0012, y - 0.009, -0.0885), (0.0016, 0.0024, 0.0062), "steel", 0.0005, turned=(8, 0, 0))
    g.lathe((0, y + up, -0.0762), [(-0.001, 0.0044), (0.0022, 0.0044), (0.003, 0.0034), (0.003, 0.0002), (-0.001, 0.0002)], "steel", 0.0003, n=24, axis="y")
    g.band([(y - down + 0.001, -0.148), (y - down - 0.012, -0.1465), (y - down - 0.0245, -0.139), (y - down - 0.0285, -0.124), (y - down - 0.0275, -0.1), (y - down - 0.0165, -0.083), (y - down + 0.002, -0.0755)], 0.0052, 0.0026, "dark")
    g.band([(y - down, -0.111), (y - down - 0.009, -0.1125), (y - down - 0.0185, -0.1185)], 0.0026, 0.0034, "steel")


def drum(g):
    """A drum of twenty shells at the left of the body: ribs like rays, a winder in front, a window that shows how many are left."""
    y, z0, z1 = -0.0665, -0.2, -0.151
    first = len(g.parts)
    g.box((0.034, y, -0.1755), (0.0145, 0.0165, 0.0195), "dark", 0.0008)  # its neck
    g.lathe((0, y, 0), [(z0, 0.0002), (z0, 0.0375), (z0 + 0.004, 0.0425), (z1 - 0.004, 0.0425), (z1, 0.0375), (z1, 0.0002)], "drum", 0.0006, n=48)
    for z in (z0 + 0.0125, z1 - 0.0125):
        g.lathe((0, y, 0), [(z - 0.0016, 0.0422), (z - 0.0016, 0.0439), (z + 0.0016, 0.0439), (z + 0.0016, 0.0422), (z - 0.0016, 0.0422)], "dark", 0.0003, n=48)
    for i in range(10):
        a = math.pi * 2 * (i + 0.5) / 10
        for z in (z0, z1):
            g.box((math.cos(a) * 0.0245, y + math.sin(a) * 0.0245, z), (0.0105, 0.0017, 0.0011), "steel", 0.0004, turned=(0, 0, math.degrees(a)))
    for z, w in ((z0, -1), (z1, 1)):
        g.lathe((0, y, 0), [(z, 0.0002), (z, 0.0098), (z + w * 0.0032, 0.0088), (z + w * 0.0032, 0.0002)], "steel", 0.0003, n=24)
    g.box((0, y, z0 - 0.0052), (0.0125, 0.0022, 0.0016), "brass", 0.0005, turned=(0, 0, 25))  # the winder
    for i in range(5):  # shells behind the window on its left side
        a = math.radians(72 + i * 16)
        g.lathe((math.cos(a) * 0.0405, y + math.sin(a) * 0.0405, 0), [(z0 + 0.0165, 0.0002), (z0 + 0.0165, 0.0043), (z1 - 0.0225, 0.0043), (z1 - 0.0225, 0.0002)], "shell", 0.0002, n=16)
        g.lathe((math.cos(a) * 0.0405, y + math.sin(a) * 0.0405, 0), [(z1 - 0.0225, 0.0002), (z1 - 0.0225, 0.0046), (z1 - 0.0165, 0.0046), (z1 - 0.0165, 0.0002)], "brass", 0.0002, n=16)
    for o in g.parts[first:]:  # at the left side: there the player sees it
        o.data.transform(Matrix.Translation((-0.0655, 0.0545, 0.0)) @ Matrix.Translation((0, 0, -0.172)) @ Matrix.Diagonal((1.0, 1.0, 1.2, 1)) @ Matrix.Translation((0, 0, 0.1755)))
    # a short brake at the muzzle: it kicks fast now
    cuts = [g.box((x * 0.012, B, z), (0.008, 0.0045, 0.0032), "black", 0) for x in (-1, 1) for z in (-0.4785, -0.4895)]
    g.lathe((0, B, 0), [(-0.462, 0.0121), (-0.462, 0.0158), (-0.4975, 0.0158), (-0.4995, 0.0142), (-0.4995, 0.0095), (-0.462, 0.0095), (-0.462, 0.0121)], "steel", 0.0004, n=36, cuts=cuts)


def dragon(g):
    """A throat for burning shells: a jacket with holes round the barrel, burnt blue and gold, and a mouth with teeth."""
    r = 0.0172
    cuts = [g.lathe((math.cos(a) * r, B + math.sin(a) * r, -0.29 - k * 0.0215), [(-0.006, 0.0002), (-0.006, 0.0047), (0.006, 0.0047), (0.006, 0.0002)], "black", 0, n=12, axis="x" if abs(math.cos(a)) > 0.5 else "y")
            for k in range(7) for a in (0, math.pi / 2, math.pi)]
    g.lathe((0, B, 0), [(-0.272, 0.0148), (-0.272, r), (-0.4265, r), (-0.4265, 0.0148), (-0.272, 0.0148)], "burnt", 0.0003, n=40, cuts=cuts)
    for z in (-0.274, -0.4245):
        g.lathe((0, B, 0), [(z - 0.0028, 0.0145), (z - 0.0028, r + 0.0014), (z + 0.0028, r + 0.0014), (z + 0.0028, 0.0145), (z - 0.0028, 0.0145)], "brass", 0.0003, n=40)
    teeth = [g.box((math.cos(a) * 0.0225, B + math.sin(a) * 0.0225, -0.5195), (0.0052, 0.0052, 0.0068), "black", 0, turned=(0, 0, math.degrees(a) + 45)) for a in (math.pi * 2 * (k + 0.5) / 8 for k in range(8))]
    g.lathe((0, B, 0), [(-0.4465, 0.0121), (-0.4465, 0.0165), (-0.462, 0.0172), (-0.488, 0.0212), (-0.5215, 0.0258), (-0.5215, 0.0226), (-0.488, 0.0176), (-0.47, 0.0095), (-0.4465, 0.0095), (-0.4465, 0.0121)], "burnt", 0.0005, n=40, cuts=teeth)
    g.lathe((0, B, 0), [(-0.4745, 0.0002), (-0.4745, 0.0118), (-0.4735, 0.0118), (-0.4735, 0.0002)], "hot", 0, n=24)  # it still glows inside
    # a small bottle that feeds the flame, with its pipe
    g.lathe((0.0255, 0.0045, 0), [(-0.196, 0.0002), (-0.196, 0.0072), (-0.192, 0.0098), (-0.112, 0.0098), (-0.108, 0.0072), (-0.108, 0.0002)], "oil", 0.0004, n=28)
    for z in (-0.18, -0.124):
        g.lathe((0.0255, 0.0045, 0), [(z - 0.0025, 0.0096), (z - 0.0025, 0.0108), (z + 0.0025, 0.0108), (z + 0.0025, 0.0096), (z - 0.0025, 0.0096)], "steel", 0.0002, n=28)
    way = [(0.0255, 0.0045, -0.196), (0.0255, 0.007, -0.21), (0.0225, 0.0125, -0.222), (0.0205, 0.0165, -0.236), (0.0202, 0.0175, -0.272)]
    for p, q in zip(way, way[1:]):
        o = g.lathe((0, 0, 0), [(0, 0.0002), (0, 0.0021), (1, 0.0021), (1, 0.0002)], "brass", 0, n=12)
        d = Vector(q) - Vector(p)
        o.data.transform(Matrix.Translation(p) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Diagonal((1, 1, d.length * 1.04, 1)))


def shells(g, level=0):
    """Four spare shells in a rubber strip on its left side."""
    x = -0.0315
    g.box((-0.0212, 0.003, -0.146), (0.0014, 0.0155, 0.0465), "dark", 0.0005)
    for h in (-0.0055, 0.0085):
        g.box((x + 0.0012, h, -0.146), (0.0106, 0.0032, 0.047), "rubber", 0.0009)
    for z in (-0.186, -0.106):
        g.screw((-0.0226, 0.0155, z), 0.0022, turned=60)
    for i in range(4):
        z = -0.1805 + i * 0.023
        g.lathe((x, 0, z), [(-0.026, 0.0002), (-0.026, 0.0084), (-0.0245, 0.0092), (0.0135, 0.0092), (0.0135, 0.0002)], "fire" if level == 3 else "shell", 0.0003, n=32, axis="y")
        g.lathe((x, 0, z), [(0.013, 0.0095), (0.0225, 0.0095), (0.0225, 0.0106), (0.0242, 0.0106), (0.0242, 0.0034), (0.0236, 0.0034), (0.0236, 0.0002), (0.013, 0.0002)], "brass", 0.0003, n=32, axis="y")


def stock(g):
    def ring(z, y, w, up, down, c):
        return [(a, b, z) for a, b in chamfered(w, up, down, c, c, 0, y)]
    if shapes.WHOLE:  # for the workshop: shorter, its neck bends down behind the trigger for the hand
        g.loft([ring(-0.0705, 0.0045, 0.0178, 0.027, 0.026, 0.0085), ring(-0.05, -0.001, 0.0165, 0.023, 0.027, 0.0085), ring(-0.015, -0.015, 0.0158, 0.0195, 0.0285, 0.0085), ring(0.025, -0.027, 0.0165, 0.02, 0.026, 0.0085), ring(0.155, -0.05, 0.0192, 0.031, 0.045, 0.009)], "wood", 0.0008)
        g.bar(chamfered(0.0192, 0.031, 0.045, 0.009, 0.009, 0, -0.0503), 0.155, 0.159, "dark", 0.0004)
        g.bar(chamfered(0.0189, 0.0305, 0.0445, 0.009, 0.009, 0, -0.0506), 0.159, 0.173, "rubber", 0.002)
        return
    g.loft([ring(-0.0705, 0.0045, 0.0178, 0.027, 0.026, 0.0085), ring(-0.05, 0.0, 0.0165, 0.023, 0.024, 0.0085), ring(-0.01, -0.013, 0.0162, 0.0195, 0.0235, 0.0085), ring(0.06, -0.032, 0.0172, 0.022, 0.028, 0.009), ring(0.27, -0.074, 0.0195, 0.034, 0.05, 0.009)], "wood", 0.0008)
    g.bar(chamfered(0.0195, 0.034, 0.05, 0.009, 0.009, 0, -0.0745), 0.27, 0.274, "dark", 0.0004)
    g.bar(chamfered(0.0192, 0.0335, 0.0495, 0.009, 0.009, 0, -0.0748), 0.274, 0.292, "rubber", 0.002)


def main():
    job = json.loads(Path(sys.argv[sys.argv.index("--") + 1]).read_text(encoding="utf-8"))
    level = job["level"]

    def scene(f):
        def prepare():
            for o in list(bpy.data.objects):
                if o.type == "MESH":
                    bpy.data.objects.remove(o, do_unlink=True)
            g = Gun(STUFF)
            body(g, level)
            pump(g, f["slide"])
            receiver(g, f["slide"], level)
            if level == 2:
                drum(g)
            else:
                shells(g, level)
            if level == 3:
                dragon(g)
            stock(g)
            for o in g.parts:
                o.matrix_world = Matrix(f["matrix"]) @ o.matrix_world
            if f.get("keep"):
                bpy.ops.wm.save_as_mainfile(filepath=f["keep"])
        return prepare
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    shoot([scene(f) for f in job["frames"]], job["out"], *(job[k] for k in ("w", "h", "scale", "focal", "left", "top", "aim", "at")))


main()
