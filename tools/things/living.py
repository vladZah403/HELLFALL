"""What moves (inside Blender): rats, the shots of the enemies, the bishop's ring; and the tower over the mine. See things.py."""
import math

from goods import TAU
from mathutils import Vector


def rat(k, pose):
    """35 cm with its tail; it looks along +z. 0 and 1: it sits and sniffs, 2 and 3: it runs."""
    runs, up = pose > 1, 0.055 if pose == 1 else 0.0
    long = 0.03 if pose == 2 else -0.012 if pose == 3 else -0.02
    head = Vector((0, 0.088 + up + (0.012 if runs else 0.0), 0.135 + long - up * 0.5))
    hump = 0.074 if runs else 0.082
    k.grown([((0, hump, -0.075 - long), (0, hump + 0.012 + up * 0.35, 0.03), 0.056, 0.048), ((0, hump + 0.012 + up * 0.35, 0.03), tuple(head), 0.045, 0.031), (tuple(head), tuple(head + Vector((0, -0.017, 0.062))), 0.029, 0.011)], "fur", voxel=0.006, faces=700, soft=2)
    k.lathe(tuple(head + Vector((0, -0.018, 0.071))), [(-0.007, 0.001), (0, 0.008), (0.007, 0.001)], "tar", n=6)
    for s in (-1, 1):
        ear = head + Vector((s * 0.026, 0.026, -0.008))
        k.cyl(tuple(ear), tuple(ear + Vector((s * 0.004, 0.008, 0.007))), 0.021, "pink", 0.019, n=8)
        k.lathe(tuple(head + Vector((s * 0.019, 0.007, 0.034))), [(-0.006, 0.001), (0, 0.0065), (0.006, 0.001)], "ruby", n=6)
        for z, much in ((-0.085 - long, 1.0), (0.045, 0.8)):
            swing = 0.0 if not runs else (0.055 if (pose == 2) == (z > 0) else -0.045)
            if z > 0 and pose == 1:  # its hands before its breast
                k.horn([(s * 0.03, 0.115, 0.05), (s * 0.034, 0.108, 0.085), (s * 0.016, 0.125, 0.1)], [0.014, 0.011, 0.007], "pink", 8, 1)
                continue
            k.horn([(s * 0.04 * much, 0.062, z), (s * 0.052 * much, 0.034, z + swing * 0.4), (s * 0.05 * much, 0.01, z + swing)], [0.026 * much, 0.016, 0.009], "fur", 8, 1)
            k.box((s * 0.05 * much, 0.006, z + swing + 0.012), (0.01, 0.006, 0.02), "pink", 0.003)
        for i in range(2):
            a = head + Vector((s * 0.01, -0.012, 0.055))
            k.cyl(tuple(a), tuple(a + Vector((s * 0.042, 0.008 - i * 0.012, 0.008))), 0.0014, "bone6", 0.0008, n=4)
    w = 0.035 * (1 if pose % 2 else -1)
    k.horn([(0, 0.07, -0.12 - long), (w, 0.03, -0.19 - long), (-w, 0.018 + (0.03 if runs else 0), -0.27 - long), (w * 0.6, 0.014 + (0.05 if runs else 0), -0.34 - long)], [0.014, 0.01, 0.007, 0.003], "pink", 8, 3)


def bolt(k, turn):
    """A star of cold fire, 70 cm: a splinter of ice that burns. It flies along +z."""
    k.lathe((0, 0, 0), [(-0.12, 0.001), (-0.08, 0.075), (0.0, 0.11), (0.08, 0.07), (0.13, 0.001)], "hot", n=8, axis="z")
    for i in range(13):
        y = 1 - 2 * (i + 0.5) / 13
        a = i * 2.4 + turn * 0.7
        d = Vector((math.cos(a) * math.sqrt(1 - y * y), y, math.sin(a) * math.sqrt(1 - y * y)))
        long = 0.2 + 0.15 * abs(math.sin(i * 1.7 + turn * 2.0))
        k.cyl(tuple(d * 0.06), tuple(d * long), 0.036, "plasma" if i % 3 else "hot", 0.002, n=5)
    k.horn([(0, 0, -0.05), (0.02, 0.015, -0.24), (-0.01, 0, -0.42)], [0.075, 0.045, 0.004], "plasma", 8, 1)


def fireball(k, turn):
    """A lump of slag that burns, a metre wide; it flies along +z and draws its flames behind it."""
    for i in range(15):
        y = 1 - 2 * (i + 0.5) / 15
        a = i * 2.4 + turn * 0.35
        d = Vector((math.cos(a) * math.sqrt(1 - y * y), y, math.sin(a) * math.sqrt(1 - y * y)))
        k.box(tuple(d * 0.23), (0.092, 0.086, 0.05), "rock5", 0.024, turned=(i * 47 % 90, i * 83 % 180, i * 29 % 90))
    k.lathe((0, 0, 0), [(-0.27, 0.001), (-0.19, 0.19), (0.0, 0.265), (0.19, 0.19), (0.27, 0.001)], "coal", n=12, axis="z")
    k.lathe((0, 0, 0.03), [(-0.2, 0.001), (0.0, 0.2), (0.2, 0.17), (0.268, 0.001)], "lit", n=10, axis="z")
    for i in range(9):  # tongues of fire
        a, r = i * TAU / 9 + turn * 0.35, 0.2 if i % 2 else 0.13
        x, y, w = math.cos(a) * r, math.sin(a) * r, 0.05 * math.sin(i * 2.0 + turn * 3.0)
        long = 0.48 + 0.16 * math.sin(i * 2.7 + turn * 2.0)
        k.horn([(x, y, 0.02), (x * 1.25 + w, y * 1.25 + w, -0.26), (x * 0.7 - w, y * 0.7, -long)], [0.1, 0.075, 0.004], "coal" if i % 2 else "amber", 8, 2)


def halo(k):
    """The ring behind the bishop's head, of gold; rays of gold and bone, small fires on it. Its middle is at 0."""
    for r, w, n in ((0.4, 0.024, 48), (0.3, 0.013, 36)):
        for i in range(n // 2):
            a, b = i * 2 * TAU / n, (i + 1) * 2 * TAU / n
            k.cyl((math.sin(a) * r, math.cos(a) * r, 0), (math.sin(b) * r, math.cos(b) * r, 0), w, "brassy", n=6)
    for i in range(12):
        a = i * TAU / 12
        x, y, long = math.sin(a), math.cos(a), 0.6 if i % 2 == 0 else 0.5
        k.cyl((x * 0.3, y * 0.3, 0), (x * long, y * long, 0), 0.022, "brassy" if i % 2 == 0 else "bone6", 0.003, n=6)
        k.box((x * 0.4, y * 0.4, 0), (0.05, 0.035, 0.034), "brassy", 0.01, turned=(0, 0, -math.degrees(a)))
        if i % 2 == 0:
            k.lathe((x * 0.4, y * 0.4, 0.034), [(-0.01, 0.001), (0.0, 0.03), (0.022, 0.018), (0.03, 0.001)], "amber", n=8, axis="z")
            k.lathe((x * 0.4, y * 0.4, -0.034), [(-0.03, 0.001), (-0.022, 0.018), (0.0, 0.03), (0.01, 0.001)], "amber", n=8, axis="z")


def headframe(k, r, high):
    """The tower over the shaft: four legs on their footings, a deck of planks, two wheels, the rope down to the cage."""
    import kit
    kit.FINE = 2.5
    on = lambda x, z, t: Vector((x * (r + (0.62 - r) * t), 0.55 + (high - 0.55) * t, z * (r + (0.62 - r) * t)))  # noqa: E731

    def girder(a, b, w, mat="rust5"):
        """An iron profile: a web between two flanges."""
        a, b = Vector(a), Vector(b)
        way = (b - a).normalized()
        side = way.cross(Vector((0, 1, 0)) if abs(way.y) < 0.9 else Vector((1, 0, 0))).normalized()
        out = way.cross(side)
        for q, (u, v) in ((0.0, (w * 0.28, w)), (w, (w, w * 0.22)), (-w, (w, w * 0.22))):
            ring = lambda m: [tuple(m + out * q + side * s * u + out * t * v) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))]  # noqa: E731,B023
            k.loft([ring(a), ring(b)], mat, w * 0.08)

    corners = ((1, 1), (1, -1), (-1, -1), (-1, 1))
    for i, u in enumerate(corners):
        v = corners[(i + 1) % 4]
        girder(on(*u, 0.0), on(*u, 1.0), 0.13, "iron")
        for t in (0.42, 0.66, 0.86):
            girder(on(*u, t), on(*v, t), 0.075)
            p = on(*u, t)
            k.box(tuple(p), (0.2, 0.15, 0.2), "iron", 0.03)
            for s in (-1, 1):
                for q in (-0.08, 0.08):
                    k.cyl((p.x + s * 0.2, p.y + q, p.z + q), (p.x + s * 0.235, p.y + q, p.z + q), 0.028, "chrome", n=6)
        for a, b in ((0.42, 0.66), (0.66, 0.86)):
            k.cyl(tuple(on(*u, a)), tuple(on(*v, b)), 0.04, "rust5", n=6)
            k.cyl(tuple(on(*v, a)), tuple(on(*u, b)), 0.04, "rust5", n=6)
    for i in range(9):  # the deck, a board is missing
        if i != 6:
            k.box((-0.96 + i * 0.24, high + 0.06, 0), (0.108, 0.045, 0.98), "wood", 0.012, turned=(0, (i * 7 % 3) - 1.0, 0))
    for x in (-1.05, 1.05):  # its railing
        for z in (-0.9, 0.0, 0.9):
            k.cyl((x, high, z), (x, high + 0.9, z), 0.03, "yellow", n=6)
        for y in (0.45, 0.9):
            k.cyl((x, high + y, -0.92), (x, high + y, 0.92), 0.026, "yellow", n=6)
    hub = Vector((0, high + 1.05, 0))
    for s in (-0.42, 0.42):
        girder((-0.75, high + 0.1, s), hub + Vector((0, 0, s)), 0.07, "iron")
        girder((0.75, high + 0.1, s), hub + Vector((0, 0, s)), 0.07, "iron")
        k.box(tuple(hub + Vector((0, 0, s))), (0.15, 0.13, 0.08), "iron", 0.03)
    k.cyl(tuple(hub - Vector((0, 0, 0.55))), tuple(hub + Vector((0, 0, 0.55))), 0.07, "chrome", n=10)
    for z in (-0.17, 0.17):  # two wheels with a groove
        rim = [hub + Vector((math.cos(i * TAU / 24) * 0.82, math.sin(i * TAU / 24) * 0.82, z)) for i in range(25)]
        for a, b in zip(rim, rim[1:]):
            for d in (-0.05, 0.05):
                k.cyl(tuple(a + Vector((0, 0, d))), tuple(b + Vector((0, 0, d))), 0.05, "crimson", n=6)
        for i in range(8):
            k.cyl(tuple(hub + Vector((0, 0, z))), tuple(hub + (rim[i * 3] - hub) + Vector((0, 0, 0))), 0.038, "crimson", 0.028, n=6)
        k.cyl(tuple(hub + Vector((0, 0, z - 0.1))), tuple(hub + Vector((0, 0, z + 0.1))), 0.17, "crimson", n=12, bevel=0.02)
        k.cyl((0.8 * (1 if z > 0 else -1) * 0.12, 2.0, z * 0.4), (0.1 * (1 if z > 0 else -1), high + 1.0, z), 0.026, "tar", n=6)
    k.box((0, 2.05, 0), (0.17, 0.09, 0.13), "iron", 0.03)
    for i in range(12):  # a ladder up one leg
        t = 0.05 + i * 0.075
        p = on(1, 1, t)
        k.cyl((p.x - 0.42, p.y, p.z + 0.08), (p.x - 0.02, p.y, p.z + 0.08), 0.02, "yellow", n=5)
    a, b = on(1, 1, 0.02), on(1, 1, 0.93)
    k.cyl((a.x - 0.42, a.y, a.z + 0.08), (b.x - 0.42, b.y, b.z + 0.08), 0.026, "yellow", n=6)
    for x, z in ((0.0, r * 0.52), (0.0, -r * 0.52)):  # lamps under the first beam
        y = 0.55 + (high - 0.55) * 0.42
        z = math.copysign(r + (0.62 - r) * 0.42, z)
        k.cyl((x, y - 0.06, z), (x, y - 0.26, z), 0.12, "iron", 0.2, n=10)
        k.lathe((x, y - 0.3, z), [(-0.06, 0.001), (-0.02, 0.09), (0.05, 0.11), (0.08, 0.001)], "lit", n=8)


PLACES = {"rat": [(rat, i) for i in range(4)], "bolt": [(bolt, 0), (bolt, 1)], "fireball": [(fireball, 0), (fireball, 1)], "halo": [(halo,)], "headframe": [(headframe, 2.0, 7.6)]}
