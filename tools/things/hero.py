"""The player himself (inside Blender), and his comrades who came down before him. As the pictures of the menu show him: green plates over a dark suit, a helmet with a comb and
a lamp, ear cups and a microphone, a strap with buckles, two bottles in a case on his back. He looks along +z; see ride.py.

soldier() builds one from where his joints are; what he has `lost` is a stump, limb() and skull() make what lies beside."""
import math

import things
from kit import STAINS
from mathutils import Vector as V


def on(centre, radii, lon, lat, out=0.0):
    """A place on an egg: `lon` degrees round it (0 = before him, 90 = his left), `lat` up."""
    a, b = math.radians(lon), math.radians(lat)
    way = V((math.sin(a) * math.cos(b), math.sin(b), math.cos(a) * math.cos(b)))
    return V(centre) + V((way.x * (radii[0] + out), way.y * (radii[1] + out), way.z * (radii[2] + out)))


def plate(k, centre, radii, outline, thick=0.024, mat="armor", bevel=0.006):
    """A plate that lies on an egg; `outline`: its corners in degrees. Its middle stands out, its rim is cut at a slant."""
    mid = [sum(p[i] for p in outline) / len(outline) for i in (0, 1)]
    ring = lambda share, out: [tuple(on(centre, radii, mid[0] + (p[0] - mid[0]) * share, mid[1] + (p[1] - mid[1]) * share, out)) for p in outline]  # noqa: E731
    k.loft([ring(0.97, -0.012), ring(1.0, 0.0), ring(0.99, thick * 0.55), ring(0.82, thick), ring(0.3, thick * 1.2)], mat, bevel)


def bolt(k, at, way, r=0.009):
    at, way = V(at), V(way).normalized()
    k.cyl(at - way * 0.006, at + way * 0.006, r, "steel", n=6, bevel=0.002)


def sleeve(k, a, b, r0, r1, mat="armor", n=8, thick=0.013):
    """A hard shell round an arm or a leg."""
    a, b = V(a), V(b)
    way = (b - a).normalized()
    side = way.cross(V((0, 0, 1))).normalized()
    up = side.cross(way)
    ring = lambda t, r: [tuple(a.lerp(b, t) + (side * math.cos(math.tau * (i + 0.5) / n) + up * math.sin(math.tau * (i + 0.5) / n)) * r) for i in range(n)]  # noqa: E731
    k.loft([ring(0.0, r0 - thick), ring(0.0, r0 + thick * 0.4), ring(0.08, r0 + thick), ring(0.5, (r0 + r1) / 2 + thick), ring(0.92, r1 + thick), ring(1.0, r1 + thick * 0.4), ring(1.0, r1 - thick)], mat, 0.004)


def helmet(k):
    """Round the middle of the head."""
    first = len(k.parts)
    k.lathe((0, 0, 0), [(0.03, 0.1), (0.022, 0.121), (0.034, 0.128), (0.062, 0.126), (0.1, 0.108), (0.13, 0.076), (0.147, 0.036), (0.15, 0.001), (0.136, 0.001), (0.13, 0.04), (0.112, 0.076), (0.07, 0.1), (0.03, 0.1)], "armor", n=20)
    k.put(first, ((1, 0, 0), (0, 1, 0), (0, 0, 1.14)), (0, 0.004, -0.008))
    egg, size = (0, 0.02, -0.008), (0.128, 0.134, 0.146)
    for a, b in ((100, 260),):  # it comes down behind, over the neck
        for i in range(6):
            lo, hi = a + (b - a) * i / 6, a + (b - a) * (i + 1) / 6
            plate(k, egg, (0.119, 0.12, 0.132), [(lo + 1, -36), (hi - 1, -36), (hi - 1, 12), (lo + 1, 12)], 0.012, "armor", 0.003)
    for i in range(7):  # the comb
        la = 22 + i * 22
        p, q = [on(egg, size, 0, x, 0.004) for x in (la, la + 21)]
        way = q - p
        k.box(tuple((p + q) / 2), (0.021, 0.0105, way.length / 2 + 0.002), "olive", 0.005, turned=(-math.degrees(math.atan2(way.y, way.z)), 0, 0))
    k.box((0, 0.062, 0.141), (0.03, 0.02, 0.012), "steel", 0.005, turned=(-14, 0, 0))  # the lamp
    k.box((0, 0.063, 0.152), (0.02, 0.0115, 0.004), "amber", 0.002, turned=(-14, 0, 0))
    k.box((0, 0.03, 0.137), (0.055, 0.006, 0.014), "dark", 0.004)
    for lon in (-48, 48, -118, 118):
        p = on(egg, size, lon, 12, 0.002)
        bolt(k, p, p - V(egg))
    for x in (-1, 1):  # ear cups
        k.box((x * 0.108, -0.018, 0.004), (0.024, 0.05, 0.04), "suit", 0.014, steps=2)
        k.box((x * 0.132, -0.016, 0.006), (0.008, 0.03, 0.022), "steel", 0.005)
        k.box((x * 0.104, 0.03, 0.0), (0.018, 0.03, 0.018), "dark", 0.006)
        k.tube([(x * 0.094, -0.05, 0.03), (x * 0.066, -0.092, 0.05), (0, -0.108, 0.062)], 0.006, "dark", n=4)
    k.tube([(-0.122, -0.036, 0.036), (-0.1, -0.052, 0.078), (-0.052, -0.063, 0.112)], 0.0055, "gun", n=6)
    k.box((-0.036, -0.064, 0.116), (0.02, 0.0095, 0.0095), "dark", 0.004, turned=(0, 22, 0))


def pauldron(k, x):
    """The shoulder: a faceted dome and a second plate that comes out from under it."""
    first = len(k.parts)
    k.lathe((0, 0, 0), [(-0.062, 0.128), (-0.066, 0.142), (-0.045, 0.151), (0.02, 0.147), (0.075, 0.116), (0.108, 0.062), (0.116, 0.001), (0.1, 0.001), (0.06, 0.1), (0.0, 0.13), (-0.062, 0.128)], "armor", 0.005, n=10)
    k.lathe((0.008, 0, 0), [(-0.115, 0.108), (-0.119, 0.121), (-0.1, 0.131), (-0.05, 0.13), (-0.05, 0.115), (-0.115, 0.108)], "olive", 0.004, n=10)
    k.lathe((0, 0, 0), [(-0.05, 0.151), (-0.05, 0.156), (-0.036, 0.156), (-0.036, 0.15), (-0.05, 0.151)], "olive", 0.002, n=10)
    k.tube([(0.052, -0.02, 0.146), (0.052, 0.062, 0.108), (0.052, 0.103, 0.0), (0.052, 0.062, -0.108), (0.052, -0.02, -0.146)], 0.0085, "orange", n=6)
    for i in (-1, 0, 1):  # three slots
        k.box((0.143, 0.004, i * 0.026), (0.012, 0.021, 0.0065), "dark", 0.002, turned=(0, 0, 14))
    for z in (-1, 1):
        bolt(k, (0.03, 0.055, z * 0.124), (0.1, 0.45, z), 0.011)
    tilt = math.radians(-24)
    k.put(first, ((x * math.cos(tilt), math.sin(tilt), 0), (-x * math.sin(tilt), math.cos(tilt), 0), (0, 0, 1)), (x * 0.285, 1.505, -0.002))


def bottle(k, x, y0, y1, z, r, band, cap="gun"):
    k.cyl((x, y0, z), (x, y1, z), r, "steel", n=16, bevel=r * 0.16)
    k.cyl((x, y0 - 0.008, z), (x, y0 + 0.02, z), r * 1.07, "gun", n=16, bevel=0.003)
    k.cyl((x, y1 - (0.03 if cap == "gun" else 0.045), z), (x, y1 + 0.004, z), r * 1.07, cap, n=16, bevel=0.003)
    k.cyl((x, y1 - 0.058, z), (x, y1 - 0.036, z), r * 1.09, band, n=16)


def breast(k):
    """The dark vest of the ranks."""
    k.loft([[(x * w, 1.375 + y * h, z) for x, y in ((-1, -0.8), (-0.8, -1), (0.8, -1), (1, -0.8), (1, 0.6), (0.66, 1), (-0.66, 1), (-1, 0.6))] for w, h, z in ((0.19, 0.165, 0.1), (0.2, 0.175, 0.14), (0.19, 0.17, 0.192), (0.165, 0.148, 0.206))], "vest", 0.008)
    k.box((0, 1.375, 0.205), (0.1, 0.122, 0.007), "gun", 0.005)
    for x in (-0.047, 0.047):
        bottle(k, x, 1.275, 1.465, 0.226, 0.036, "steel", "red")
        k.box((x, 1.33, 0.22), (0.043, 0.01, 0.026), "gun", 0.003)
    for x in (-1, 1):
        k.box((x * 0.142, 1.47, 0.196), (0.016, 0.022, 0.006), "orange" if x > 0 else "steel", 0.003)
        k.tube([(x * 0.13, 1.51, 0.16), (x * 0.14, 1.575, 0.05), (x * 0.14, 1.565, -0.05), (x * 0.13, 1.5, -0.14)], 0.02, "vest", n=6)
    plate(k, (0, 1.36, 0.0), (0.244, 0.25, 0.176), [(-26, -34), (26, -34), (30, -46), (-30, -46)], 0.03, "olive")


def strapped(k, egg, size):
    p = on(egg, size, 18, 26, 0.036)
    k.box(tuple(p), (0.03, 0.019, 0.01), "steel", 0.004, turned=(-22, 18, 0))
    k.box(tuple(p + V((0.003, 0.002, 0.01))), (0.021, 0.011, 0.004), "amber", 0.002, turned=(-22, 18, 0))
    for x in (0.078, 0.146):
        bottle(k, x, 1.2, 1.345, 0.222 - (x - 0.078) * 0.42, 0.029, "orange")
        k.box((x, 1.27, 0.2 - (x - 0.078) * 0.42), (0.036, 0.016, 0.02), "rubber", 0.004)
    # the strap, from his right shoulder to the left hip
    way = [on(egg, (0.246, 0.25, 0.204), lon, lat, 0.012) for lon, lat in ((-46, 50), (-38, 34), (-28, 18), (-17, 2), (-6, -14), (6, -30), (20, -46))]
    for i, (a, b) in enumerate(zip(way, way[1:])):
        first, d = len(k.parts), (b - a)
        out = ((a + b) / 2 - V(egg)).normalized()
        y = d.normalized()
        x = y.cross(out).normalized()
        buckle = i in (1, 3)
        k.box((0, 0, 0), (0.03, d.length / 2 + 0.004, 0.007), "rubber", 0.003)
        if buckle:
            k.box((0, 0, 0.008), (0.037, 0.026, 0.008), "steel", 0.005)
            k.box((0, 0, 0.015), (0.022, 0.012, 0.004), "dark", 0.002)
        else:
            k.box((0, 0.012, 0.007), (0.031, 0.009, 0.003), "orange" if i in (2, 5) else "suit", 0.002)
        k.put(first, (tuple(x), tuple(y), tuple(x.cross(y))), tuple((a + b) / 2))


def trunk(k, vest):
    """What he wears on the body, standing: his hips at 0.98. `vest`: that of the ranks, dark, two bottles on it; else the player's plates and strap."""
    # breast, belly and sides
    egg, size = (0, 1.36, 0.0), (0.244, 0.25, 0.176)
    for x in (-1, 1):
        if not vest:
            plate(k, egg, size, [(x * a, b) for a, b in ((4, 34), (30, 40), (56, 30), (62, 6), (40, -10), (4, -6))], 0.034)
        plate(k, egg, size, [(x * a, b) for a, b in ((5, -10), (36, -14), (44, -30), (30, -44), (5, -42))], 0.026)
        plate(k, egg, size, [(x * a, b) for a, b in ((46, -14), (74, -8), (84, -28), (66, -44), (48, -32))], 0.022, "olive")
        plate(k, (0, 1.04, 0.0), (0.17, 0.2, 0.142), [(x * a, b) for a, b in ((14, 18), (52, 20), (60, -2), (38, -30), (14, -22))], 0.02)
        if not vest:
            bolt(k, on(egg, size, x * 50, 24, 0.036), on((0, 0, 0), (1, 1, 1), x * 50, 24))
    if vest:
        breast(k)
    else:
        strapped(k, egg, size)
    for x in (-1, 1):
        plate(k, (0, 0.99, 0.0), (0.18, 0.17, 0.148), [(180 + x * a, b) for a, b in ((4, 14), (44, 16), (56, -8), (38, -36), (6, -34))], 0.018, "olive")
    # collar, belt
    first = len(k.parts)
    k.lathe((0, 0, 0), [(0.0, 0.098), (-0.004, 0.118), (0.045, 0.104), (0.075, 0.094), (0.075, 0.08), (0.0, 0.098)], "suit", 0.004, n=16)
    k.put(first, ((1, 0, 0), (0, 0.97, -0.2), (0, 0.2, 0.97)), (0, 1.54, -0.012))
    k.lathe((0, 0, 0), [(1.045, 0.128), (1.045, 0.15), (1.1, 0.15), (1.1, 0.128), (1.045, 0.128)], "rubber", 0.004, n=24)
    k.box((0, 1.072, 0.154), (0.045, 0.028, 0.008), "steel", 0.005)
    k.box((0, 1.072, 0.162), (0.026, 0.014, 0.004), "dark", 0.002)
    for lon in (52, 88, 128, 160, -52, -88, -128, -160):
        a = math.radians(lon)
        first = len(k.parts)
        big = abs(lon) in (128, 52)
        k.box((0, 0, 0), (0.036, 0.045, 0.024), "drab" if big else "suit", 0.009)
        k.box((0, 0.022, 0.022), (0.034, 0.018, 0.007), "olive" if big else "rubber", 0.004)
        k.box((0, 0.008, 0.03), (0.006, 0.007, 0.003), "steel", 0.002)
        k.put(first, ((math.cos(a), 0, -math.sin(a)), (0, 1, 0), (math.sin(a), 0, math.cos(a))), (math.sin(a) * 0.168, 1.055, math.cos(a) * 0.168))
    for x in (1, -1):
        pauldron(k, x)


def case(k, mat="armor"):
    """The case on his back, two bottles in it."""
    k.loft([[(x * w, 1.365 + y * h, z) for x, y in ((-1, -0.78), (-0.78, -1), (0.78, -1), (1, -0.78), (1, 0.7), (0.72, 1), (-0.72, 1), (-1, 0.7))] for w, h, z in ((0.2, 0.2, -0.1), (0.212, 0.216, -0.13), (0.212, 0.216, -0.2), (0.19, 0.194, -0.222))], mat, 0.008)
    k.box((0, 1.355, -0.222), (0.128, 0.162, 0.008), "gun", 0.006)
    k.box((0, 1.355, -0.229), (0.115, 0.149, 0.004), "dark", 0.004)
    for x in (-0.056, 0.056):
        bottle(k, x, 1.225, 1.485, -0.246, 0.044, "ruby")
        k.box((x, 1.3, -0.24), (0.052, 0.012, 0.03), "gun", 0.004)
    k.box((0, 1.531, -0.226), (0.04, 0.011, 0.006), "red", 0.003)
    for x in (-1, 1):
        for y in (1.2, 1.53):
            bolt(k, (x * 0.165, y, -0.224), (0, 0, -1), 0.011)
        k.box((x * 0.168, 1.365, -0.222), (0.012, 0.1, 0.006), "olive", 0.004)


def stump(k, at, way, r):
    """Where something was torn off: flesh, a splintered bone, rags."""
    at, way = V(at), V(way).normalized()
    x = way.orthogonal().normalized()
    y = way.cross(x)
    ring = lambda i, share: x * math.cos(i) * r * share + y * math.sin(i) * r * share  # noqa: E731
    k.grown([(at - way * r * 0.5, at, r * 0.86, r * 0.8)] + [(at + ring(i * 0.9, 0.55), at + ring(i * 0.9 + 0.3, 0.62) + way * r * (0.2 + 0.35 * (i % 3) / 2), r * 0.34, r * 0.16) for i in range(7)], "meat", voxel=0.007, faces=700, soft=1, ripple=0.012)
    for i, long in ((0.4, 1.15), (3.0, 0.7)):
        a = at + ring(i, 0.16)
        k.cyl(tuple(a - way * r * 0.3), tuple(a + way * r * long), r * 0.24, "bone", r2=r * 0.1, n=7)
    for i in range(5):  # threads and rags
        a = at + ring(i * 1.3 + 0.5, 0.85)
        k.tube([tuple(a), tuple(a + way * r * 0.5 + ring(i * 1.3 + 0.5, 0.2)), tuple(a + way * r * (0.8 + 0.3 * (i % 2)) + ring(i * 1.3 + 0.9, 0.3) - V((0, r * 0.3, 0)))], r * (0.1 if i % 2 else 0.065), "meat" if i % 2 else "suit", n=4)


def frame(a, b, front):
    """Of a bar from a to b: across, along towards a, ahead."""
    y = (V(a) - V(b)).normalized()
    z = V(front) - y * V(front).dot(y)
    z = z.normalized() if z.length > 1e-3 else y.orthogonal().normalized()
    return y.cross(z), y, z


def arm(k, elbow, hand, back):
    """The lower half: a guard, a glove."""
    elbow, hand = V(elbow), V(hand)
    sleeve(k, elbow.lerp(hand, 0.22), elbow.lerp(hand, 0.82), 0.07, 0.054)
    k.cyl(tuple(elbow.lerp(hand, 0.84)), tuple(elbow.lerp(hand, 0.97)), 0.05, "rubber", n=12, bevel=0.004)
    way = (hand - elbow).normalized()
    back = V(back) if abs(way.dot(V(back))) < 0.85 else way.orthogonal()
    things.hand(k, hand + way * 0.012, way, back, "rubber")


def leg(k, knee, foot, toe, ahead):
    """The lower half: a guard with straps, a boot."""
    knee, foot, toe = V(knee), V(foot), V(toe)
    sleeve(k, knee.lerp(foot, 0.22), knee.lerp(foot, 0.84), 0.088, 0.074)
    for y in (0.38, 0.68):
        p, way = knee.lerp(foot, y), (foot - knee).normalized() * 0.009
        k.cyl(tuple(p - way), tuple(p + way), 0.113 - y * 0.018, "rubber", n=8)
    way = (toe - foot).normalized()
    first = len(k.parts)
    k.box((0, 0, 0.096), (0.032, 0.02, 0.008), "steel", 0.004)
    k.box((0, 0, 0.105), (0.022, 0.0125, 0.003), "orange", 0.002)
    k.put(first, tuple(tuple(a) for a in frame(knee, foot, way)), tuple(knee.lerp(foot, 0.76)))
    up = (knee - foot).normalized()
    up = up - way * up.dot(way)
    up = up.normalized() if up.length > 0.2 else V(ahead)
    first = len(k.parts)
    k.grown([((0, 0.05, -0.012), (0, 0.0, -0.012), 0.072, 0.07), ((0, -0.015, -0.01), (0, -0.03, 0.115), 0.064, 0.052)], "suit", voxel=0.01, faces=500, soft=2)
    k.loft([[(x * w, y, z) for x, y in ((-1, -0.092), (1, -0.092), (1, -0.058), (-1, -0.058))] for z, w in ((-0.092, 0.04), (-0.07, 0.056), (0.01, 0.05), (0.1, 0.06), (0.155, 0.046), (0.18, 0.022))], "rubber", 0.004)
    k.lathe((0, -0.058, 0.112), [(0.0, 0.066), (0.03, 0.062), (0.05, 0.036), (0.056, 0.001), (0.0, 0.001), (0.0, 0.066)], "tan", 0.004, n=10)
    k.put(first, (tuple(up.cross(way)), tuple(up), tuple(way)), tuple(foot))


def knee_cap(k, hip, knee, foot, ahead):
    thigh, shin = (V(knee) - V(hip)).normalized(), (V(foot) - V(knee)).normalized()
    out = thigh - shin
    out = out.normalized() if out.length > 0.25 else V(ahead)
    along = thigh + shin
    along = (along - out * along.dot(out)).normalized() * -1
    first = len(k.parts)
    plate(k, (0, 0, 0), (0.096, 0.1, 0.1), [(a, b) for a, b in ((-58, 18), (-34, 50), (34, 50), (58, 18), (40, -46), (-40, -46))], 0.03)
    k.box((0, 0.004, 0.133), (0.02, 0.03, 0.006), "olive", 0.004)
    k.put(first, (tuple(along.cross(out)), tuple(along), tuple(out)), tuple(knee))


def skull(k, at, up, look, eyes_open=True):
    """His head in its helmet: where it is, its axes."""
    up, look = V(up).normalized(), V(look)
    look = (look - up * look.dot(up)).normalized()
    first = len(k.parts)
    things.face(k, eyes_open)
    for x in (-0.031, 0.031):  # he frowns
        k.box((x, 0.0385, 0.0895), (0.02, 0.0052, 0.005), "hair", 0.002, turned=(0, 0, 15 if x > 0 else -15))
        if eyes_open:
            k.box((x, 0.0165, 0.0885), (0.0035, 0.004, 0.0012), "teal", 0.0)
    helmet(k)
    k.put(first, tuple(tuple(a * 1.06) for a in (up.cross(look), up, look)), tuple(at))


def hole(k, wound, side, spine):
    """Torn open: (place, how large, which way it looks)."""
    p, r, way = V(wound[0]), wound[1], V(wound[2]).normalized()
    x = side if abs(way.dot(side)) < 0.9 else spine
    y = way.cross(x).normalized()
    k.grown([(p + (x * math.cos(a) + y * math.sin(a)) * r * 0.62, p + (x * math.cos(a + 0.7) + y * math.sin(a + 0.7)) * r * 0.55, r * 0.34, r * 0.28) for a in (i * 1.05 for i in range(6))] + [(p - way * r * 0.35, p - way * r * 0.3, r * 0.6, r * 0.5)],
            "meat", voxel=0.008, faces=600, soft=1, ripple=0.01)
    for i in range(3):  # ribs
        q = p + way * r * 0.38 + y * (i - 1) * r * 0.5
        k.grown([(q - x * r * 0.8 - way * r * 0.2, q - x * r * 0.15 + way * r * 0.12, 0.0095, 0.01), (q + x * r * 0.95 - way * r * 0.2, q + x * r * (0.3 - 0.1 * i) + way * r * 0.1, 0.0095, 0.007)], "bone", voxel=0.005, faces=140, soft=1)


def soldier(k, at, front, look=None, lost=None, eyes_open=False, pack=True, wound=None, vest=True):
    """`at`: his joints, `front`: which way his chest looks, `lost`: {"L": "hand" | "fore" | "arm", "l": "foot" | "shin" | "leg", "head": True}
    (L, R his arms, l, r his legs), `wound`: (place, radius, which way)."""
    v = {n: V(p) for n, p in at.items()}
    lost = lost or {}
    spine = (v["chest"] - v["hips"]).normalized()
    front = V(front)
    front = (front - spine * front.dot(spine)).normalized()
    side = spine.cross(front)
    to = lambda x, y, z: v["hips"] + side * x + spine * (y - 0.98) + front * z  # noqa: E731
    cuts = []  # [where, which way, how thick]
    upper = [(to(-0.06, 0.98, 0), to(0.06, 0.98, 0), 0.128, 0.128), (to(0, 1.02, 0), to(0, 1.26, 0.005), 0.146, 0.16), (to(-0.085, 1.4, 0), to(0.085, 1.4, 0), 0.162, 0.162), (to(0, 1.5, -0.01), to(0, 1.59, 0.0), 0.095, 0.07)]
    lower = []
    later = []
    for q, x in (("L", 1), ("R", -1)):
        shoulder, elbow, hand = to(x * 0.235, 1.485, 0), v["elbow" + q], v["hand" + q]
        upper.append((to(0, 1.485, 0), shoulder, 0.09, 0.09))
        gone = lost.get(q)
        if gone == "arm":
            cuts.append((to(x * 0.3, 1.43, 0), side * x - spine * 0.7, 0.078))
        else:
            end = shoulder.lerp(elbow, 0.86) if gone == "fore" else elbow
            upper.append((shoulder, end, 0.093, 0.076))
            if gone == "fore":
                cuts.append((end + (elbow - shoulder).normalized() * 0.05, elbow - shoulder, 0.07))
            else:
                end = elbow.lerp(hand, 0.86) if gone == "hand" else hand
                upper.append((elbow, end, 0.074, 0.046))
                mid = shoulder.lerp(elbow, 0.42), shoulder.lerp(elbow, 0.88)
                sleeve(k, *mid, 0.088, 0.08, "olive")
                first = len(k.parts)
                k.lathe((0, 0, 0), [(-0.05, 0.001), (-0.045, 0.066), (0.0, 0.1), (0.045, 0.066), (0.05, 0.001)], "gun", 0.004, n=8, axis="x")
                k.put(first, tuple(tuple(a) for a in frame(elbow, hand, front)), tuple(elbow))
                if gone == "hand":
                    cuts.append((end, hand - elbow, 0.046))
                    sleeve(k, elbow.lerp(hand, 0.22), elbow.lerp(hand, 0.8), 0.07, 0.054)
                else:
                    later.append((arm, elbow, hand, front))
        hip, knee, foot = to(x * 0.1, 0.97, 0), v["knee" + q], v["foot" + q]
        gone = lost.get(q.lower())
        if gone == "leg":
            cuts.append((to(x * 0.1, 0.9, 0), -spine, 0.1))
            continue
        end = hip.lerp(knee, 0.88) if gone == "shin" else knee
        lower.append((hip, end, 0.132, 0.096))
        thigh = frame(hip, knee, front)
        first = len(k.parts)
        plate(k, (0, 0, 0), (0.122, 0.22, 0.122), [(x * a, b) for a, b in ((-24, 40), (70, 42), (92, 6), (66, -34), (-10, -36), (-32, 0))], 0.02)
        plate(k, (0, 0, 0), (0.122, 0.22, 0.122), [(x * a, b) for a, b in ((112, 38), (196, 40), (206, 0), (188, -34), (122, -34), (104, 0))], 0.017)
        k.put(first, tuple(tuple(a) for a in thigh), tuple(hip.lerp(knee, 0.5)))
        if gone == "shin":
            cuts.append((end + (knee - hip).normalized() * 0.06, knee - hip, 0.088))
            continue
        end = knee.lerp(foot, 0.85) if gone == "foot" else foot
        lower.append((knee, end, 0.092, 0.07))
        knee_cap(k, hip, knee, foot, front)
        if gone == "foot":
            cuts.append((end, foot - knee, 0.066))
            sleeve(k, knee.lerp(foot, 0.22), knee.lerp(foot, 0.8), 0.088, 0.076)
        else:
            later.append((leg, knee, foot, v["toe" + q], front))
    if lost.get("head"):
        cuts.append((v["neck"], v["neck"] - v["chest"], 0.062))
    red = [(tuple(p), r * 2.7) for p, _, r in cuts] + ([(tuple(wound[0]), wound[1] * 2.2)] if wound else [])
    if not vest or eyes_open and not cuts:
        red = []
    elif not lost.get("head"):
        ahead = V(look or front).normalized()
        red += [(tuple(v["head"] + ahead * 0.08 + side * 0.04), 0.05), (tuple(v["head"] + ahead * 0.07 - side * 0.05 - spine * 0.04), 0.035)]
    for m in ("suit", "fatigue", "armor", "olive", "skin", "vest"):
        STAINS[m] = red
    k.grown(upper, "suit", voxel=0.013, faces=3600, soft=3, ripple=0.014)
    if lower:
        k.grown(lower, "fatigue", voxel=0.013, faces=2400, soft=3, ripple=0.018)
    for build, *more in later:
        build(k, *more)
    first = len(k.parts)
    trunk(k, vest)
    if pack:
        case(k, "vest" if vest else "armor")
    k.put(first, (tuple(side), tuple(spine), tuple(front)), tuple(v["hips"] - spine * 0.98))
    if not lost.get("head"):
        k.grown([(v["neck"] - spine * 0.04, v["head"] - (v["head"] - v["neck"]) * 0.3, 0.064, 0.057)], "skin", voxel=0.008, faces=220, soft=1)
        skull(k, v["head"], v["head"] - v["neck"], look or front, eyes_open)
    for p, way, r in cuts:
        stump(k, p, way, r)
    if wound:
        hole(k, wound, side, spine)


def limb(k, what, a, b, c=None, up=(0, 1, 0)):
    """What was torn off and lies somewhere: "arm" from a (torn) to the hand at b, "leg" to the foot at b with its toes at c."""
    a, b = V(a), V(b)
    if what == "arm":
        k.grown([(a, b, 0.072, 0.046)], "suit", voxel=0.012, faces=500, soft=2, ripple=0.012)
        arm(k, a, b, up)
    else:
        k.grown([(a, b, 0.09, 0.07)], "fatigue", voxel=0.012, faces=600, soft=2, ripple=0.014)
        leg(k, a, b, c, up)
    stump(k, a - (b - a).normalized() * (0.062 if what == "arm" else 0.078), a - b, 0.066 if what == "arm" else 0.084)


STANDS = {"hips": (0, 0.98, 0), "chest": (0, 1.38, 0), "neck": (0, 1.6, 0.0), "head": (0, 1.75, 0.03), "elbowL": (0.375, 1.2, 0.05), "handL": (0.17, 1.12, 0.31), "elbowR": (-0.385, 1.18, -0.04), "handR": (-0.15, 1.04, 0.2),
          "kneeL": (0.17, 0.55, 0.06), "footL": (0.21, 0.092, -0.01), "toeL": (0.26, 0.092, 0.12), "kneeR": (-0.16, 0.55, 0.03), "footR": (-0.21, 0.092, -0.05), "toeR": (-0.27, 0.092, 0.08)}


def hero(k):
    soldier(k, STANDS, (0, 0, 1), eyes_open=True, vest=False)
