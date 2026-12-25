"""The pistol, for Blender. Made to the two hands that hold it (tools/models/pistol_grip.json): the trigger is at 0, 0, 0.
Dark steel with slots, a flat wall at the back with the hammer in it, a steel tube with three holes under the barrel,
a grip with a honeycomb. `level` 1: a compensator and a long magazine. Run by tools/make_steel.py."""

import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Matrix

sys.path.insert(0, str(Path(__file__).resolve().parent))
from shapes import Gun, chamfered, shoot  # noqa: E402

STUFF = {
    "blued": ((0.15, 0.18, 0.225), 0.40, 1, "steel"), "dark": ((0.095, 0.107, 0.128), 0.45, 1, "steel"),
    "steel": ((0.36, 0.37, 0.385), 0.45, 1, "steel"), "screw": ((0.33, 0.34, 0.36), 0.36, 1, "steel"),
    "comb": ((0.135, 0.085, 0.05), 0.72, 0, "rubber"), "rubber": ((0.05, 0.045, 0.042), 0.85, 0, "rubber"),
    "black": ((0.012, 0.012, 0.014), 0.9, 0, ""), "lens": ((1.0, 0.2, 0.08), 0.4, 2, ""), "orange": ((0.5, 0.2, 0.035), 0.62, 0, ""), "brass": ((0.34, 0.235, 0.085), 0.46, 1, "steel"),
}
BORE = 0.0375
LOW, HIGH, BACK, FRONT = 0.0225, 0.0505, 0.071, -0.129  # the slide
W = 0.0136


def slide(g, back):
    mid, up = (LOW + HIGH) / 2, (HIGH - LOW) / 2
    cuts = [g.box((0.0095, HIGH - 0.0045, -0.006 + back), (0.0085, 0.0085, 0.0215), "black", 0)]  # the window
    for x in (-1, 1):
        for i in range(6):  # to grip it at the back
            cuts.append(g.box((x * W, mid - 0.001, 0.0605 - i * 0.0052 + back), (0.0011, up * 0.72, 0.0012), "black", 0, turned=(12, 0, 0)))
        for i in range(5):  # slots before the window
            cuts.append(g.box((x * W, mid + 0.001, -0.048 - i * 0.0145 + back), (0.0022, 0.0068, 0.0019), "black", 0))
        cuts.append(g.box((x * W, LOW + 0.0042, -0.034 + back), (0.0005, 0.0005, 0.092), "black", 0))
    for dz in (-0.0026, 0.0026):  # a small engraved H
        cuts.append(g.box((-W, mid + 0.0025, 0.0225 + dz + back), (0.0004, 0.0038, 0.0006), "black", 0))
    cuts.append(g.box((-W, mid + 0.0025, 0.0225 + back), (0.0004, 0.0006, 0.0026), "black", 0))
    cuts.append(g.box((-W, mid - 0.0046, -0.0085 + back), (0.0011, 0.0042, 0.0205), "black", 0))  # a panel let into the left side
    g.box((-W + 0.0006, mid - 0.0046, -0.0085 + back), (0.0009, 0.0035, 0.0198), "orange", 0.0004)
    for z in (-0.0245, 0.0075):
        g.screw((-W - 0.0002, mid - 0.0046, z + back), 0.0015, turned=z * 3000)
    cuts.append(g.box((0, LOW + 0.0085, BACK + back), (0.0043, 0.0108, 0.0075), "black", 0))  # room for the hammer
    for x in (-1, 1):  # the wall at the back is flat, a groove runs round it
        cuts.append(g.box((x * 0.0102, mid - 0.0005, BACK + back), (0.0004, up - 0.006, 0.0006), "black", 0))
    cuts.append(g.box((0, HIGH - 0.0065, BACK + back), (0.0102, 0.0004, 0.0006), "black", 0))
    g.bar(chamfered(W, up, up, 0.0052, 0.0012, 0, mid), FRONT + back, BACK + back, "blued", 0.0006, cuts=cuts)
    g.box((0.0078, HIGH - 0.0092, -0.006 + back * 0.15), (0.005, 0.0045, 0.0205), "steel", 0.0006)  # the barrel in the window
    # a flat top with a low rib, the sights stand on it
    g.box((0, HIGH + 0.0006, -0.035 + back), (0.0046, 0.0009, 0.084), "dark", 0.0003)
    notch = g.box((0, HIGH + 0.0078, 0.054 + back), (0.0021, 0.0034, 0.02), "black", 0)
    ramp = g.box((0, HIGH + 0.0105, 0.0395 + back), (0.02, 0.0042, 0.0075), "black", 0, turned=(-32, 0, 0))
    g.box((0, HIGH + 0.0036, 0.0535 + back), (0.0098, 0.0042, 0.0135), "steel", 0.0008, cuts=[notch, ramp])
    for x in (-1, 1):
        g.box((x * 0.0056, HIGH + 0.0056, 0.0661 + back), (0.0009, 0.0009, 0.0003), "orange", 0)
        g.screw((x * 0.0062, HIGH + 0.0055, 0.0485 + back), 0.0014, axis="y", way=1, turned=25 * x)
    g.loft([[(x * 0.0016, HIGH + 0.0012, z + back), (x * 0.0016, HIGH + h, z + back), (-x * 0.0016, HIGH + h, z + back), (-x * 0.0016, HIGH + 0.0012, z + back)] for x, z, h in ((1, -0.1215, 0.0035), (1, -0.1135, 0.0072), (1, -0.1105, 0.0072))], "steel", 0.0003)
    g.box((0, HIGH + 0.0053, -0.1103 + back), (0.0009, 0.0009, 0.0003), "orange", 0)


def barrel(g, level):
    g.pipe((0, BORE, 0), -0.134, -0.02, 0.0072, 0.0049, "steel", lip=0.0008, n=40)
    if level == 2:  # a silencer: a long smooth tube with rings of slots
        slots = [g.box((math.cos(a) * 0.0152, BORE + math.sin(a) * 0.0152, z), (0.0021, 0.0009, 0.0125), "black", 0, turned=(0, 0, math.degrees(a))) for z in (-0.168, -0.212) for a in (2 * math.pi * k / 16 for k in range(16))]
        g.lathe((0, BORE, 0), [(-0.1325, 0.0002), (-0.1325, 0.0118), (-0.139, 0.0118), (-0.142, 0.015), (-0.2375, 0.015), (-0.2405, 0.0128), (-0.2405, 0.0052), (-0.2, 0.0052), (-0.2, 0.0002)], "dark", 0.0005, n=56, cuts=slots)
        for z in (-0.1475, -0.19, -0.2335):
            g.lathe((0, BORE, 0), [(z - 0.0022, 0.0146), (z - 0.0022, 0.0158), (z + 0.0022, 0.0158), (z + 0.0022, 0.0146), (z - 0.0022, 0.0146)], "steel", 0.0004, n=56)
        g.lathe((0, BORE, 0), [(-0.1365, 0.0116), (-0.1365, 0.0134), (-0.1335, 0.0134), (-0.1335, 0.0116), (-0.1365, 0.0116)], "orange", 0.0003, n=48)
        return
    if level == 3:  # a heavy barrel with a rib, vents and a weight under it
        mid, up = (LOW + HIGH) / 2, (HIGH - LOW) / 2
        cuts = [g.lathe((0, BORE, 0), [(-0.25, 0.0078), (-0.12, 0.0078)], "black", 0, n=32)]
        for i in range(4):
            cuts += [g.box((x * W, BORE + 0.002, -0.147 - i * 0.0172), (0.0035, 0.0042, 0.0052), "black", 0.0008) for x in (-1, 1)]
        cuts += [g.box((x * 0.0062, HIGH + 0.001, -0.2085), (0.0026, 0.006, 0.0055), "black", 0, turned=(0, x * 24, 0)) for x in (-1, 1)]
        g.bar(chamfered(W + 0.0004, up + 0.0008, up + 0.0006, 0.006, 0.0032, 0, mid), -0.2205, -0.1315, "steel", 0.0008, cuts=cuts)
        g.bar(chamfered(0.0098, 0.0075, 0.0082, 0.001, 0.0045, 0, 0.0118), -0.2145, -0.1265, "blued", 0.0008)
        for z in (-0.1355, -0.2165):
            g.bar(chamfered(W + 0.0014, up + 0.0014, up + 0.0012, 0.0062, 0.0034, 0, mid), z - 0.0022, z + 0.0022, "brass", 0.0004)
        g.box((0, HIGH + 0.0022, -0.17), (0.0036, 0.0016, 0.044), "dark", 0.0004)
        return
    if not level:
        return
    # the compensator: a block as wide as the slide, gas leaves it through slots upwards and to the sides
    mid, up = (LOW + HIGH) / 2 + 0.0002, (HIGH - LOW) / 2 + 0.0006
    cuts = [g.lathe((0, BORE, 0), [(-0.18, 0.0056), (-0.12, 0.0056)], "black", 0, n=32)]
    for i in range(3):
        z = -0.1425 - i * 0.0098
        cuts += [g.box((0, HIGH, z), (0.0072, 0.0075, 0.0026), "black", 0), g.box((0, BORE + 0.001, z), (0.03, 0.0042, 0.0022), "black", 0)]
    g.bar(chamfered(W + 0.0008, up, up, 0.0056, 0.0035, 0, mid), -0.1735, -0.1315, "steel", 0.0008, cuts=cuts)
    g.bar(chamfered(W + 0.0012, up + 0.0004, up + 0.0004, 0.0058, 0.0037, 0, mid), -0.1375, -0.1335, "dark", 0.0005)
    for x in (-1, 1):
        g.screw((x * (W + 0.0008), LOW + 0.0058, -0.168), 0.0019, way=x, turned=40)


def frame(g):
    """What the slide runs on, the tube and the body under the barrel, the guard, the trigger, the levers."""
    w = 0.0121
    seams = [g.box((x * w, 0.0125, 0.012), (0.0005, 0.011, 0.0005), "black", 0) for x in (-1, 1)]
    g.bar(chamfered(w, 0.0095, 0.009, 0.0008, 0.003, 0, 0.0131), -0.034, 0.0665, "dark", 0.0006, cuts=seams)
    g.bar(chamfered(0.0129, 0.0021, 0.0021, 0.0006, 0.0006, 0, 0.0204), -0.122, 0.0665, "blued", 0.0004)  # rails
    # the tube with three holes, held by two rings
    holes = [g.lathe((-0.0085, 0.0098, -0.0575 - i * 0.0185), [(-0.004, 0.0036), (0.004, 0.0036)], "black", 0, n=24, axis="x") for i in range(3)]
    holes += [g.lathe((0.0085, 0.0098, -0.0575 - i * 0.0185), [(-0.004, 0.0036), (0.004, 0.0036)], "black", 0, n=24, axis="x") for i in range(3)]
    g.pipe((0, 0.0098, 0), -0.1255, -0.033, 0.0082, 0.0056, "steel", lip=0.001, n=40, cuts=holes)
    for z in (-0.0445, -0.1075):
        g.bar(chamfered(0.0108, 0.0098, 0.0098, 0.003, 0.0045, 0, 0.0098), z - 0.0032, z + 0.0032, "dark", 0.0006)
        for x in (-1, 1):
            g.screw((x * 0.0108, 0.0098, z), 0.0021, way=x, turned=z * 5000)
    g.loft([[(x, y, z) for x, y in chamfered(0.0092, 0.0035, d, 0.001, 0.003, 0, 0.0005)] for z, d in ((-0.1165, 0.0045), (-0.106, 0.0085), (-0.036, 0.0098))], "blued", 0.0006)
    g.box((0, -0.0022, -0.1158), (0.0042, 0.0016, 0.0022), "orange", 0.0004)
    # the guard, the trigger
    g.band([(-0.0055, -0.036), (-0.0125, -0.0335), (-0.0178, -0.026), (-0.019, -0.012), (-0.0178, 0.003), (-0.012, 0.0105)], 0.0052, 0.0024, "dark")
    g.band([(0.0055, 0.001), (-0.0025, -0.0008), (-0.011, -0.0058)], 0.0028, 0.0034, "steel")
    # the tail over the hand
    g.loft([[(-0.0118, 0.0185, 0.063), (0.0118, 0.0185, 0.063), (0.0118, 0.006, 0.063), (-0.0118, 0.006, 0.063)], [(-0.0092, 0.0168, 0.078), (0.0092, 0.0168, 0.078), (0.0092, 0.011, 0.078), (-0.0092, 0.011, 0.078)],
            [(-0.0062, 0.0178, 0.0865), (0.0062, 0.0178, 0.0865), (0.0062, 0.0142, 0.0865), (-0.0062, 0.0142, 0.0865)]], "dark", 0.0009)
    # left: the catch of the slide, the safety; right: a pin; small inserts of colour
    g.box((-0.0133, 0.0158, 0.004), (0.0012, 0.0021, 0.0135), "steel", 0.0005, turned=(-5, 0, 0))
    g.box((-0.0139, 0.0174, 0.0145), (0.0016, 0.0024, 0.0036), "steel", 0.0005)
    for x in (-1, 1):
        g.lathe((x * w, 0.0142, 0.0535), [(0, 0.0002), (0, 0.0036), (x * 0.0018, 0.0033), (x * 0.0018, 0.0002)], "steel", 0.0003, n=24, axis="x")
        g.box((x * 0.0136, 0.0157, 0.0475), (0.0011, 0.0019, 0.0075), "steel", 0.0005, turned=(-10, 0, 0))
        g.box((x * w, 0.0143, 0.034), (0.0004, 0.0024, 0.0062), "orange", 0.0002)
        g.screw((x * w, 0.0125, -0.0215), 0.0024, way=x, turned=30)


def hammer(g, cocked):
    """In the middle of the wall, a ridged spur on top. The slide throws it back."""
    def ring(z, y, w, h):
        a = math.radians(-34 if cocked else 0)
        out = []
        for x, dy in ((-w, h), (w, h), (w, -h), (-w, -h)):
            py, pz = y + dy - 0.0205, z - 0.0655
            out.append((x, 0.0205 + py * math.cos(a) - pz * math.sin(a), 0.0655 + py * math.sin(a) + pz * math.cos(a)))
        return out
    cuts = []
    g.loft([ring(0.064, 0.0275, 0.0033, 0.0095), ring(0.0725, 0.0285, 0.0033, 0.0098)], "steel", 0.0006)
    g.loft([ring(0.0705, 0.0352, 0.0036, 0.0036), ring(0.0785, 0.0378, 0.0038, 0.0024), ring(0.0815, 0.0392, 0.0036, 0.0015)], "steel", 0.0005, cuts=cuts)


def grip(g, level):
    def ring(y, w, z, d, c=0.0075):
        return [(a, y, z + b) for a, b in ((-w, -d + c), (-w, d - c), (-w + c, d), (w - c, d), (w, d - c), (w, -d + c), (w - c, -d), (-w + c, -d))]
    g.loft([ring(0.0075, 0.0118, 0.0375, 0.0265), ring(-0.012, 0.0124, 0.0395, 0.0255), ring(-0.04, 0.0128, 0.0455, 0.0262), ring(-0.0715, 0.0134, 0.052, 0.0278)], "rubber", 0.001)
    # the honeycomb on both cheeks
    r = 0.0031
    for x in (-1, 1):
        for i in range(9):
            for k in range(8):
                y = -0.0085 - i * r * 1.86 * 1.12
                z = 0.0215 + (k + 0.5 * (i % 2)) * r * 2.15 - y * 0.235 - 0.003
                wide = 0.0122 + (-y - 0.012) * 0.017
                cell = [(math.cos(math.pi / 3 * q + math.pi / 6) * r * 0.98, math.sin(math.pi / 3 * q + math.pi / 6) * r * 0.98) for q in range(6)]
                g.loft([[(x * (wide - 0.0006), y + b, z + a) for a, b in cell], [(x * (wide + 0.0007), y + b * 0.86, z + a * 0.86) for a, b in cell]], "comb", 0)
        g.screw((x * 0.0126, -0.005, 0.0395), 0.0027, way=x, turned=20)
    if level == 1:
        g.loft([ring(-0.0715, 0.0112, 0.0525, 0.0235, 0.004), ring(-0.119, 0.0112, 0.0625, 0.0235, 0.004)], "dark", 0.0007)
        for k in range(5):
            y = -0.08 - k * 0.0072
            g.box((-0.0112, y, 0.0525 + (-y - 0.0715) * 0.21 + 0.006), (0.0004, 0.0011, 0.0058), "brass", 0)
        g.loft([ring(-0.119, 0.0128, 0.0625, 0.0255, 0.004), ring(-0.126, 0.0128, 0.064, 0.0255, 0.004)], "steel", 0.0008)
    else:
        g.loft([ring(-0.0715, 0.0125, 0.0522, 0.0265, 0.005), ring(-0.0775, 0.0125, 0.0535, 0.0265, 0.005)], "dark", 0.0008)


def sight(g):
    """A bridge from the frame carries a wide glass with a red point over the slide, which runs under it."""
    for x in (-1, 1):
        g.loft([[(x * a, y, z) for a, z in ((0.0136, 0.02), (0.0162, 0.02), (0.0162, 0.044), (0.0136, 0.044))] for y in (0.018, HIGH + 0.0065)], "dark", 0.0007)
        g.screw((x * 0.0162, 0.026, 0.032), 0.0024, way=x, turned=35)
    y = HIGH + 0.0085
    g.box((0, y, 0.026), (0.0162, 0.0025, 0.026), "dark", 0.0008)
    hole = g.bar(chamfered(0.0112, 0.0098, 0.0098, 0.003, 0.002, 0, y + 0.0145), -0.02, 0.08, "black", 0)
    g.bar(chamfered(0.0142, 0.0126, 0.0126, 0.0045, 0.001, 0, y + 0.0145), 0.002, 0.018, "blued", 0.0008, cuts=[hole])
    g.box((0, y + 0.0145, 0.0095), (0.0006, 0.0006, 0.0006), "lens", 0)
    for a, b in (((0, 0.0048), (0.0005, 0.0022)), ((0, -0.0048), (0.0005, 0.0022)), ((0.0048, 0), (0.0022, 0.0005)), ((-0.0048, 0), (0.0022, 0.0005))):
        g.box((a[0], y + 0.0145 + a[1], 0.0095), (*b, 0.0004), "lens", 0)
    g.lathe((-0.0142, y + 0.0145, 0.01), [(0, 0.0002), (0, 0.0042), (-0.0038, 0.0038), (-0.0038, 0.0002)], "steel", 0.0004, n=24, axis="x")


def main():
    job = json.loads(Path(sys.argv[sys.argv.index("--") + 1]).read_text(encoding="utf-8"))
    level = job["level"]

    def scene(f):
        def prepare():
            for o in list(bpy.data.objects):
                if o.type == "MESH":
                    bpy.data.objects.remove(o, do_unlink=True)
            g = Gun(STUFF)
            slide(g, f["slide"])
            barrel(g, level)
            frame(g)
            hammer(g, f["slide"] > 0.012)
            grip(g, level)
            if level == 3:
                sight(g)
            for o in g.parts:
                o.matrix_world = Matrix(f["matrix"]) @ o.matrix_world
            if f.get("keep"):
                bpy.ops.wm.save_as_mainfile(filepath=f["keep"])
        return prepare
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    shoot([scene(f) for f in job["frames"]], job["out"], *(job[k] for k in ("w", "h", "scale", "focal", "left", "top", "aim", "at")))


main()
