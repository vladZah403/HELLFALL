"""What lasts a moment (inside Blender): fire, a blast, blood, sparks, smoke, and the small pieces that fly about. See things.py.
A picture of a film is a model of its own; all but the pieces are a metre wide, the game makes them larger or smaller."""
import math

from goods import TAU
from mathutils import Vector

FIRE = ("fire1", "fire2", "fire3", "fire4")  # from the hottest


def way(i, n):
    """The i-th of n directions, spread evenly over a ball."""
    y = 1 - 2 * (i + 0.5) / n
    a, r = i * 2.39996, math.sqrt(1 - y * y)
    return Vector((math.cos(a) * r, y, math.sin(a) * r))


def ball(k, at, r, mat, n=8, flat=1.0):
    k.lathe(tuple(at), [(-r * flat, 0.001), (-r * 0.62 * flat, r * 0.76), (0.0, r), (r * 0.62 * flat, r * 0.76), (r * flat, 0.001)], mat, n=n)


def tongue(k, x, z, high, r, lean, phase, base=0.0):
    """One flame: bright at its foot, red at its tip; it bends more the higher it gets."""
    def ring(t, wide):
        dx = lean[0] * t * t + 0.11 * math.sin(phase + t * 3.4) * t
        dz = lean[1] * t * t + 0.09 * math.cos(phase * 1.0 + t * 2.7) * t
        return [(x + dx + math.cos(a * TAU / 7 + t) * r * wide, base + high * t, z + dz + math.sin(a * TAU / 7 + t) * r * wide) for a in range(7)]
    cuts = [ring(t, w) for t, w in ((0.0, 0.62), (0.13, 1.0), (0.3, 0.94), (0.54, 0.62), (0.78, 0.3), (1.0, 0.02))]
    for part, mat in ((cuts[0:3], "fire1"), (cuts[2:4], "fire2"), (cuts[3:5], "fire3"), (cuts[4:6], "fire4")):
        k.loft(part, mat, 0.0)


def flame(k, i):
    """Eight pictures that go round; its foot is at 0."""
    p = i * TAU / 8
    tongue(k, 0.0, 0.0, 0.94 + 0.09 * math.sin(p), 0.19, (0.05 * math.sin(p), 0.0), p)
    for q in range(6):
        a = q * TAU / 6 + 0.4
        s = p + q * 2.1
        tongue(k, math.cos(a) * 0.17, math.sin(a) * 0.17, 0.58 + 0.15 * math.sin(s), 0.125, (math.cos(a) * 0.1, math.sin(a) * 0.1), s)
    for q in range(3):  # bits that tear off and rise
        t = ((i + q * 8 / 3) % 8) / 8
        a = q * 2.4 + 1.0
        r = 0.05 * (1 - t * 0.7)
        k.lathe((math.cos(a) * 0.17, 0.66 + 0.42 * t, math.sin(a) * 0.17), [(-r, 0.001), (0, r * 0.8), (r * 2.0, 0.001)], "fire3" if t < 0.5 else "fire4", n=5)


def explosion(k, i):
    """Ten pictures: a white flash, lumps of fire that roll out, cool and fall apart into soot."""
    far = (0.05, 0.1, 0.17, 0.23, 0.27, 0.3, 0.33, 0.36, 0.4, 0.43)[i]
    big = (0.09, 0.13, 0.16, 0.175, 0.18, 0.165, 0.135, 0.1, 0.066, 0.036)[i]
    paint = (("fire1",) * 4, ("fire1", "fire1", "fire2", "fire1"), ("fire1", "fire2", "fire2", "fire2"), ("fire2", "fire3", "fire2", "fire1"), ("fire3", "fire2", "fire3", "fire2"),
             ("fire3", "fire4", "fire3", "fire2"), ("fire4", "tar", "fire4", "fire3"), ("tar", "tar", "fire4", "tar"), ("tar",) * 4, ("tar",) * 4)[i]
    if i < 7:
        ball(k, (0, 0, 0), (0.12, 0.17, 0.21, 0.22, 0.22, 0.2, 0.14)[i], ("fire1", "fire1", "fire1", "fire1", "fire2", "fire2", "fire4")[i], 9)
    for q in range(20):
        d = way(q, 20)
        at, r = d * far * (0.85 + 0.3 * abs(math.sin(q * 1.9))) + Vector((0, 0.01 * i, 0)), big * (0.7 + 0.5 * abs(math.sin(q * 2.7 + 1)))
        if paint[q % 4] == "tar":  # crusts of soot
            k.box(tuple(at), (r * 0.6, r * 0.36, r * 0.5), "tar", r * 0.2, turned=(q * 47 + i * 9, q * 83, q * 29))
        else:
            up = (d + Vector((0, 0.45, 0))).normalized()  # it licks outwards and up
            x = up.orthogonal().normalized()
            y = up.cross(x)
            long = 0.42 + 0.05 * i
            mats = paint[q % 4], FIRE[min(3, FIRE.index(paint[q % 4]) + (1 if i > 2 and q % 2 else 0))]
            ring = lambda a, w: [tuple(at + up * a * r + (x * math.cos(n * TAU / 7 + a) + y * math.sin(n * TAU / 7 + a)) * w * r) for n in range(7)]  # noqa: E731,B023
            k.loft([ring(-0.9, 0.35), ring(-0.45, 0.88), ring(0.1, 1.0), ring(0.55, 0.78)], mats[0], 0.0)
            k.loft([ring(0.55, 0.78), ring(0.55 + 0.35 * long, 0.42), ring(0.7 + 0.8 * long, 0.03)], mats[1], 0.0)
    if 0 < i < 6:  # splinters of light, then of stone
        for q in range(14):
            d = way(q, 14)
            d = Vector((d.z, d.x, d.y))
            a = 0.2 + 0.06 * i
            k.cyl(tuple(d * a), tuple(d * min(0.5, a + 0.13)), 0.02, "fire1" if i < 3 else "fire2", 0.002, n=4)
    if 2 < i < 9:
        for q in range(9):
            d = way(q * 2 + 1, 18)
            k.box(tuple(d * (0.3 + 0.022 * i) - Vector((0, 0.003 * i * i, 0))), (0.018, 0.013, 0.015), "rock5", 0.003, turned=(q * 40, q * 70 + i * 30, 0))


def blood(k, i):
    """Five pictures of a splash: threads that burst out of one place, tear into drops and fall."""
    t = i / 4
    if i < 3:
        threads = []
        for q in range(15):
            d, long = way(q, 15), (0.1 + 0.11 * i) * (0.35 + 0.95 * abs(math.sin(q * 2.9 + 0.4)))
            threads.append(((0, 0, 0), tuple(d * long - Vector((0, 0.05 * t * long, 0))), (0.075, 0.06, 0.03)[i], (0.016, 0.011, 0.007)[i]))
        k.grown(threads, "spilt", voxel=0.0085, faces=700, soft=1)
    for q in range(24):
        d = way(q, 24)
        quick = 0.45 + 0.6 * abs(math.sin(q * 3.3))
        at = d * (0.13 + 0.32 * t) * quick + Vector((0, -0.2 * t * t, 0))
        fly = (d * quick + Vector((0, -0.9 * t, 0))).normalized()
        r = 0.021 * (1 - 0.45 * t) * (0.5 + 0.8 * abs(math.sin(q * 1.3)))
        rings = [[tuple(at + fly * a * r + (x * math.cos(n * TAU / 5) + y * math.sin(n * TAU / 5)) * w * r) for n in range(5)]
                 for x in [fly.orthogonal().normalized()] for y in [fly.cross(x)] for a, w in ((1.3, 0.05), (0.7, 0.8), (0.0, 1.0), (-2.0, 0.5), (-4.5, 0.03))]
        k.loft(rings, "spilt" if q % 4 else "gut", 0.0)


def spark(k, i):
    """Five pictures of a shock: a star, a ring that grows, splinters. It looks along +z."""
    t = i / 4
    if i < 3:
        ball(k, (0, 0, 0), (0.15, 0.1, 0.045)[i], "hot", 6)
    for q in range(12):
        d = way(q, 12)
        a, long = 0.02 + 0.4 * t, (0.28, 0.24, 0.17, 0.1, 0.05)[i] * (0.7 + 0.5 * abs(math.sin(q * 2.2)))
        k.cyl(tuple(d * a), tuple(d * min(0.5, a + long)), 0.026 * (1 - 0.7 * t), "hot" if q % 2 else "plasma", 0.002, n=4)
    if 0 < i < 4:
        r = 0.16 + 0.1 * i
        ring = [(math.cos(a * TAU / 18) * r, math.sin(a * TAU / 18) * r, 0.0) for a in range(19)]
        for a, b in zip(ring, ring[1:]):
            k.cyl(a, b, 0.014 * (1.2 - 0.25 * i), "plasma", n=4)


def puff(k, i):
    """Five pictures of a shot that meets a wall: a star of hot metal and what flies from it."""
    t = i / 4
    if i < 3:
        ball(k, (0, 0, 0), (0.15, 0.13, 0.06)[i], "fire1", 6)
    for q in range(16):
        d = way(q, 16)
        a, long = 0.02 + 0.42 * t, (0.3, 0.34, 0.2, 0.1, 0.05)[i] * (0.6 + 0.5 * abs(math.sin(q * 2.9)))
        end = d * min(0.5, a + long) - Vector((0, 0.1 * t * t, 0))
        k.cyl(tuple(d * a - Vector((0, 0.07 * t * t, 0))), tuple(end), 0.034 * (1 - 0.7 * t), "fire2" if q % 3 else "fire1" if i < 2 else "fire3", 0.002, n=4)


def smoke(k, i):
    """Four clouds; only seen from the front: smoke lets the light through, so the game takes their pictures."""
    limbs = []
    for q in range(17):
        d = way(q, 17)
        a = 0.33 * (0.55 + 0.45 * abs(math.sin(q * 2.3 + i * 1.7)))
        at = Vector((d.x * math.cos(i) - d.z * math.sin(i), d.y, d.x * math.sin(i) + d.z * math.cos(i))) * a
        r = 0.1 + 0.075 * abs(math.sin(q * 1.7 + i * 2.9))
        limbs.append((tuple(at), tuple(at * 1.02), r, r))
    k.grown(limbs, "white5", voxel=0.018, faces=5000, soft=1)


def splat(k, i):
    """Blood on a floor, seen from above: three splashes and a pool."""
    if i == 3:
        k.grown([(((math.cos(a * TAU / 9) * 0.2), 0, math.sin(a * TAU / 9) * 0.2), (0, 0, 0), 0.2 + 0.035 * math.sin(a * 2.6), 0.3) for a in range(9)], "spilt", voxel=0.012, faces=3500, soft=4)
        for v in k.parts[-1].data.vertices:
            v.co.y *= 0.1
        return
    limbs = [((0, 0, 0), (0.05, 0, 0.02), 0.13, 0.1)]
    for q in range(13):
        a = q * TAU / 13 + math.sin(q * 3.1 + i * 2.0) * 0.3
        long = 0.18 + 0.26 * abs(math.sin(q * 2.3 + i * 1.3))
        limbs.append(((0, 0, 0), (math.cos(a) * long, 0, math.sin(a) * long), 0.05, 0.007))
        if q % 2:
            e = min(0.46, long + 0.09)
            r = 0.014 + 0.016 * abs(math.sin(q + i))
            limbs.append(((math.cos(a) * e, 0, math.sin(a) * e),) * 2 + (r, r))
    k.grown(limbs, "spilt", voxel=0.0075, faces=3500, soft=1)
    for v in k.parts[-1].data.vertices:
        v.co.y *= 0.3


def bit(k, kind):
    """The small pieces, in the order of Litter: case, shell, meat, meat, bone, ember, scrap, drop. Their middle is at 0."""
    if kind == 0:
        k.lathe((0, 0, 0), [(-0.055, 0.001), (-0.055, 0.018), (-0.048, 0.018), (-0.046, 0.014), (-0.042, 0.0175), (0.022, 0.0165), (0.034, 0.011), (0.055, 0.011), (0.055, 0.008), (0.03, 0.001)], "brassy", n=8, axis="z")
    elif kind == 1:
        k.lathe((0, 0, 0), [(-0.062, 0.001), (-0.062, 0.027), (-0.055, 0.027), (-0.053, 0.023), (-0.02, 0.023)], "brassy", n=9, axis="z")
        k.lathe((0, 0, 0), [(-0.02, 0.022), (0.06, 0.022), (0.06, 0.016), (0.03, 0.001)], "crimson", n=9, axis="z")
    elif kind in (2, 3):
        s = 1.0 if kind == 2 else 0.8
        k.grown([((-0.03 * s, 0, 0), (0.03 * s, 0.01, 0.012), 0.032 * s, 0.024 * s), ((0, 0, 0), (0.01, -0.02, -0.035 * s), 0.026, 0.016)], "gut", voxel=0.008, faces=90, soft=1)
        if kind == 3:
            k.cyl((-0.02, 0.0, 0.0), (0.06, 0.022, 0.012), 0.009, "bone6", 0.007, n=5)
    elif kind == 4:
        k.cyl((-0.05, 0, 0), (0.045, 0.004, 0), 0.0105, "bone6", 0.009, n=5)
        for x, z in ((-0.053, 0.01), (-0.053, -0.01), (0.048, 0.009)):
            ball(k, (x, 0.0, z), 0.0145, "bone6", 5)
        k.cyl((0.048, 0.004, -0.006), (0.066, 0.008, -0.014), 0.008, "crimson", 0.002, n=4)
    elif kind == 5:
        k.lathe((0, 0, 0), [(-0.02, 0.001), (0.0, 0.017), (0.024, 0.001)], "fire1", n=4)
        k.box((0.012, 0.0, 0.004), (0.012, 0.009, 0.01), "fire3", 0.002, turned=(20, 40, 0))
    elif kind == 6:
        k.box((0, 0, 0), (0.034, 0.008, 0.024), "iron", 0.003, turned=(0, 14, 10))
        k.box((0.02, 0.012, 0.004), (0.016, 0.014, 0.007), "rust5", 0.003, turned=(30, 20, 50))
    else:
        ball(k, (0, 0, 0), 0.02, "gut", 6)
        k.cyl((0, 0.006, 0), (0, 0.05, 0), 0.0165, "gut", 0.002, n=6)


EFFECTS = {"flame": [(flame, i) for i in range(8)], "explosion": [(explosion, i) for i in range(10)], "blood": [(blood, i) for i in range(5)], "spark": [(spark, i) for i in range(5)],
           "puff": [(puff, i) for i in range(5)], "smoke": [(smoke, i) for i in range(4)], "splat": [(splat, i) for i in range(4)], "bits": [(bit, i) for i in range(8)]}
