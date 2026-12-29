"""The Dispatcher of the last scene (inside Blender), after Vlad's words: a man in the uniform of the squad, but without its armour; where
the plates were, cyrite has mended him: crystals on the shoulder, the breast, the arm and the knee, veins of light between them.
Known by: the peaked cap that leaves his face in the shadow with two lights in it, the headset of the radio post, the crystals.
He stands on the origin and looks along +z; 1.9 metres with the cap. For the game he is made of parts that scripts/world/dispatcher.gd turns
round his joints: each is a frame of the model "dispatcher", in the order of PARTS."""
import math
import random
from pathlib import Path

import bpy
from mathutils import Matrix, Vector as V
from mathutils.bvhtree import BVHTree

from scientist import fist
from stuff import spike
from trooper import bar, block, boot, frame, stained, visage

HEART = Path(__file__).resolve().parents[2] / "assets/scenes/heart.glb"
UP, AHEAD = V((0, 1, 0)), V((0, 0, 1))


def other(k, first, paints):
    for o in k.parts[first:]:
        name = o.data.materials[0].name
        if name in paints:
            k.repaint(o, paints[name])


def cluster(k, at, way, wide, long, n, seed):
    """Crystals that grow out of him: the longest in the middle, the others lean away from it."""
    dice, at, way = random.Random(seed), V(at), V(way).normalized()
    x = way.orthogonal().normalized()
    y = way.cross(x)
    for i in range(n):
        a, far = i * 2.4 + seed, math.sqrt(i / n)
        off = x * math.cos(a) * far + y * math.sin(a) * far
        h = long * (1.0 - 0.62 * far) * dice.uniform(0.8, 1.15)
        spike(k, at + off * wide - way * (0.02 + 0.2 * h), way + off * 0.62, h * 1.2, h * dice.uniform(0.14, 0.2) + 0.004, "cyr5", 6, seed + i * 1.3)


def torn(k, at, way, wide, seed, deep=0.012):
    """The cloth burst there: a ragged dark hole with its edge turned out."""
    dice, at, way = random.Random(seed), V(at), V(way).normalized()
    x = way.orthogonal().normalized()
    y = way.cross(x)
    far = [wide * dice.uniform(0.85, 1.35) for _ in range(11)]
    ring = lambda share, up: [tuple(at + (x * math.cos(i * math.tau / 11) + y * math.sin(i * math.tau / 11)) * f * share + way * up) for i, f in enumerate(far)]  # noqa: E731
    k.loft([ring(1.0, -0.03), ring(1.12, 0.0), ring(1.0, deep), ring(0.86, deep * 0.4)], "tar", 0.002)


def tree(k):
    """What stands there so far, to lay veins on."""
    points, faces = [], []
    for o in k.parts:
        n = len(points)
        points += [v.co.copy() for v in o.data.vertices]
        faces += [tuple(n + i for i in p.vertices) for p in o.data.polygons]
    return BVHTree.FromPolygons(points, faces)


def vein(k, skin, line, r=0.0048, eye=AHEAD, mat="plasma"):
    """A crack of light along the points, seen from `eye`; lies on what is there."""
    eye, laid = V(eye).normalized(), []
    for a, b in zip(line, line[1:]):
        a, b = V(a), V(b)
        for i in range(4):
            q = a.lerp(b, i / 4)
            hit = skin.ray_cast(q + eye * 0.6, -eye, 1.0)[0]
            if hit and (not laid or (hit - laid[-1]).length < 0.09):
                laid.append(hit)
    if len(laid) > 2:
        k.horn([tuple(p + eye * r * 0.3) for p in laid], [r * (1.0 - 0.6 * i / len(laid)) for i in range(len(laid))], mat, n=4, smooth=1)


def head(k, at, look, up=(0, 1, 0)):
    first = len(k.parts)
    up, look = V(up).normalized(), V(look)
    look = (look - up * look.dot(up)).normalized()
    visage(k, False, True, False)
    for o in k.parts[first:]:  # narrow lights deep under the brow
        if o.data.materials[0].name in ("eyeball", "iris"):
            for q in o.data.vertices:
                q.co.y = 0.001 + (q.co.y - 0.003) * 0.55
    other(k, first, {"face": "pale5", "eyeball": "tar", "iris": "hot", "brow": "tar"})
    for x in (-1, 1):
        bar(k, (x * 0.05, 0.036, 0.09), (x * 0.05, 0.012, 0.096), (0, 0, 1), [(0.0, 0.036, 0.012), (1.0, 0.032, 0.012)], "pale5", 0.004)  # the brow
        block(k, ((0.9, 0, -0.45 * x), (0, 1, 0), (0.45 * x, 0, 0.9)), (x * 0.06, -0.034, 0.07), (0.021, 0.013, 0.013), "pale5", 0.004, 0.6)  # the bone of the cheek
        block(k, ((0.9, 0, -0.45 * x), (0, 1, 0), (0.45 * x, 0, 0.9)), (x * 0.055, -0.068, 0.072), (0.016, 0.02, 0.007), "tar", 0.003, 0.6)  # hollow under it
    for a, b, c, r_, q in ((0.07, -0.1, 0.05, 0.02, 1), (0.078, -0.045, 0.045, 0.021, 2), (0.052, -0.118, 0.085, 0.017, 3), (0.086, -0.01, 0.02, 0.02, 4), (0.064, -0.07, 0.074, 0.016, 5)):  # plates of cyrite on his left
        spike(k, (a - 0.012, b - 0.018, c - 0.012), (0.7, 0.9, 0.35), 0.06, r_, "cyr5", 5, q * 1.7)
    for x in (-1, 1):
        block(k, ((0, 0, x), (0, 1, 0), (x, 0, 0)), (x * 0.087, 0.0, -0.022), (0.03, 0.055, 0.007), "hair5", 0.004, 0.8)  # shaved sides
        bar(k, (x * 0.086, -0.01, -0.004), (x * 0.122, -0.01, -0.004), (0, 0, 1), [(0.0, 0.04, 0.036), (0.6, 0.04, 0.036), (1.0, 0.03, 0.027)], "black", 0.005)
    # the cap: a band, a crown that rises before, the peak
    ring = lambda h, w, z0, z1: [(-w * 0.62, h, z0), (w * 0.62, h, z0), (w, h, z0 * 0.5), (w, h, z1 * 0.5), (w * 0.6, h, z1), (-w * 0.6, h, z1), (-w, h, z1 * 0.5), (-w, h, z0 * 0.5)]  # noqa: E731
    k.loft([ring(0.04, 0.091, -0.108, 0.1), ring(0.085, 0.093, -0.11, 0.104)], "tar", 0.004)
    crown = [ring(0.083, 0.095, -0.112, 0.106), ring(0.112, 0.122, -0.132, 0.128), ring(0.13, 0.118, -0.126, 0.126), ring(0.14, 0.08, -0.09, 0.09)]
    k.loft([[(x, h + max(0.0, z) * 0.3 * (h > 0.09), z) for x, h, z in r] for r in crown], "field5", 0.006)
    k.loft([[(-w, h, z), (w, h, z), (w * 0.96, h + 0.009, z), (-w * 0.96, h + 0.009, z)] for z, h, w in ((0.08, 0.046, 0.078), (0.118, 0.036, 0.074), (0.15, 0.016, 0.054), (0.162, 0.006, 0.034))], "black", 0.003)
    k.box((0, 0.093, 0.112), (0.013, 0.013, 0.004), "brassy", 0.003, turned=(0, 0, 45))
    k.tube([(0.112, 0.005, -0.004), (0.114, 0.1, -0.012), (0.075, 0.165, -0.015), (0.0, 0.182, -0.015), (-0.075, 0.165, -0.015), (-0.114, 0.1, -0.012), (-0.112, 0.005, -0.004)], 0.007, "black", n=6)
    way = [(-0.118, -0.024, 0.008), (-0.108, -0.066, 0.062), (-0.054, -0.082, 0.114)]
    for a, b in zip(way, way[1:]):
        k.cyl(a, b, 0.0045, "iron", n=6)
    k.box((-0.044, -0.082, 0.119), (0.016, 0.009, 0.009), "black", 0.003, turned=(0, 20, 0))
    skin = tree_of(k.parts[first:])
    for line in ([(0.075, -0.13, 0), (0.06, -0.08, 0), (0.064, -0.045, 0), (0.05, -0.018, 0)], [(0.06, -0.08, 0), (0.034, -0.07, 0), (0.026, -0.05, 0)], [(-0.03, -0.135, 0), (-0.042, -0.1, 0), (-0.036, -0.066, 0)]):
        vein(k, skin, line, 0.0028)
    k.put(first, tuple(tuple(a * 1.08) for a in (up.cross(look), up, look)), tuple(at))


def tree_of(parts):
    class Part:
        pass
    p = Part()
    p.parts = parts
    return tree(p)


LEGS = {1: ((0.095, 0.93, 0.0), (0.125, 0.5, 0.025), (0.14, 0.12, -0.02), (0.22, 0, 1)), -1: ((-0.095, 0.93, 0.0), (-0.125, 0.5, 0.045), (-0.14, 0.12, 0.02), (-0.2, 0, 1))}
ARMS = {1: ((0.215, 1.45, 0.0), (0.292, 1.17, -0.03), (0.305, 0.915, 0.045)), -1: ((-0.215, 1.45, 0.0), (-0.285, 1.17, -0.035), (-0.29, 0.915, 0.04))}


def thigh(k, x, *_):
    first = len(k.parts)
    hip, knee, front = V(LEGS[x][0]), V(LEGS[x][1]), V((x * 0.18, 0, 1))
    bar(k, hip, knee, front, [(0.0, 0.1, 0.12), (0.2, 0.108, 0.122, x * 0.006), (0.6, 0.094, 0.104, x * 0.006), (0.88, 0.076, 0.084), (1.0, 0.074, 0.082)], "field5", 0.01, 0.5)
    skin = tree_of(k.parts[first:])
    if x < 0:
        vein(k, skin, ((-0.13, 0.76, 0), (-0.11, 0.66, 0), (-0.14, 0.56, 0)), r=0.0055)
        vein(k, skin, ((-0.11, 0.66, 0), (-0.07, 0.6, 0)), r=0.004)
        torn(k, (-0.13, 0.55, 0.12), (-0.15, 0.1, 1.0), 0.045, 7)
        cluster(k, (-0.13, 0.55, 0.122), (-0.15, 0.25, 1.0), 0.042, 0.085, 9, 7)
    else:
        vein(k, skin, ((0.12, 0.74, 0), (0.15, 0.62, 0), (0.13, 0.52, 0)), r=0.0045)


def shin(k, x, *_):
    first = len(k.parts)
    _hip, knee, ankle, toes = (V(q) for q in LEGS[x])
    front = V((x * 0.18, 0, 1))
    bar(k, knee + UP * 0.02, knee.lerp(ankle, 0.72), front, [(0.0, 0.072, 0.08), (0.3, 0.078, 0.088, 0, -0.01), (0.8, 0.072, 0.08), (0.94, 0.082, 0.088), (1.0, 0.07, 0.074)], "field5", 0.01, 0.5)  # tucked into the boot
    bar(k, knee.lerp(ankle, 0.66), ankle, front, [(0.0, 0.066, 0.07), (0.1, 0.071, 0.076), (0.9, 0.058, 0.066), (1.0, 0.056, 0.064)], "tar", 0.006, 0.5)
    boot(k, ankle, toes)
    other(k, first, {"orange": "black"})
    if x < 0:
        vein(k, tree_of(k.parts[first:]), ((-0.14, 0.46, 0), (-0.13, 0.4, 0), (-0.16, 0.32, 0)), r=0.0045)


def upper(k, x, arm=None):
    first = len(k.parts)
    shoulder, elbow, _ = (V(q) for q in arm or ARMS[x])
    top = shoulder + V((-x * 0.075, 0.05, 0))
    bar(k, top, shoulder + (elbow - shoulder) * 0.22, (0, 0, 1), [(0.0, 0.05, 0.075), (0.3, 0.064, 0.086), (0.65, 0.071, 0.084), (1.0, 0.068, 0.076)], "field5", 0.014, 0.6)
    bar(k, shoulder, elbow, (0, 0, 1), [(0.0, 0.056, 0.064), (0.12, 0.07, 0.078), (0.45, 0.066, 0.072), (0.86, 0.057, 0.062), (1.0, 0.058, 0.062)], "field5", 0.009, 0.5)
    skin, at = tree_of(k.parts[first:]), shoulder.lerp
    if x > 0:
        vein(k, skin, (at(elbow, 0.2), at(elbow, 0.5) + V((0.012, 0, 0)), at(elbow, 0.96)), r=0.006)
        cluster(k, (0.27, 1.42, 0.03), (1.0, 0.25, 0.25), 0.05, 0.11, 7, 4)
    else:
        vein(k, skin, (at(elbow, 0.55), at(elbow, 0.96)), r=0.004)


def fore(k, x, arm=None, hand=True):
    first = len(k.parts)
    shoulder, elbow, wrist = (V(q) for q in arm or ARMS[x])
    bar(k, elbow + (shoulder - elbow).normalized() * 0.02, elbow.lerp(wrist, 0.9), (0, 0, 1), [(0.0, 0.056, 0.06), (0.3, 0.06, 0.063), (0.8, 0.046, 0.049), (0.82, 0.054, 0.057), (1.0, 0.052, 0.055)], "field5", 0.008, 0.5)
    bar(k, elbow.lerp(wrist, 0.86), wrist, (0, 0, 1), [(0.0, 0.034, 0.034), (1.0, 0.028, 0.026)], "pale5", 0.004)
    vein(k, tree_of(k.parts[first:]), (elbow, elbow.lerp(wrist, 0.35) + V((0.01 * x, 0, 0)), elbow.lerp(wrist, 0.75)), r=0.0055 if x > 0 else 0.004)
    if x > 0:
        f = frame(elbow, wrist, (1, 0, 0.35))
        mid = elbow.lerp(wrist, 0.4)
        torn(k, mid + f[2] * 0.052, f[2], 0.042, 5)
        cluster(k, mid + f[2] * 0.054, f[2] + f[1] * 0.5, 0.045, 0.13, 7, 5)
    if hand:
        palm(k, x)


def palm(k, x, *_):
    """Hanging down."""
    first = len(k.parts)
    fist(k, ARMS[x][2], V(ARMS[x][2]) - V(ARMS[x][1]), (x, 0, 0.25), x)
    other(k, first, {"face": "pale5"})


HOLDS = ((-0.215, 1.45, 0.0), (-0.27, 1.19, 0.08), (-0.15, 1.2, 0.33))  # the right arm that shows the heart


def grip(k, *_):
    """The right hand that holds something up."""
    first = len(k.parts)
    fist(k, HOLDS[2], (0.3, 0.42, 1.0), (0.1, -1, 0.5), -1)
    other(k, first, {"face": "pale5"})


def tunic(k):
    ring = lambda h, w, d, z=0.0: [(-w * 0.62, h, z - d), (w * 0.62, h, z - d), (w, h, z - d * 0.5), (w, h, z + d * 0.5), (w * 0.62, h, z + d), (-w * 0.62, h, z + d), (-w, h, z + d * 0.5), (-w, h, z - d * 0.5)]  # noqa: E731
    k.loft([ring(0.8, 0.205, 0.148), ring(0.9, 0.2, 0.146), ring(1.03, 0.166, 0.122)], "field5", 0.01)  # the skirt
    k.loft([ring(1.0, 0.166, 0.122), ring(1.12, 0.178, 0.13), ring(1.3, 0.215, 0.146), ring(1.42, 0.205, 0.134), ring(1.49, 0.165, 0.112), ring(1.535, 0.115, 0.085), ring(1.565, 0.08, 0.07)], "field5", 0.012)
    k.loft([ring(1.005, 0.176, 0.132), ring(1.055, 0.176, 0.132)], "black", 0.004)
    f = ((1, 0, 0), (0, 1, 0), (0, 0, 1))
    block(k, f, (0, 1.03, 0.137), (0.034, 0.03, 0.008), "brassy", 0.004, 0.9, 0.12)
    for h0, h1, z0, z1 in ((0.81, 1.0, 0.147, 0.125), (1.06, 1.3, 0.125, 0.146), (1.3, 1.5, 0.146, 0.108)):  # where it is buttoned
        k.loft([[(-0.02, h, z), (0.02, h, z), (0.018, h, z + 0.012), (-0.018, h, z + 0.012)] for h, z in ((h0, z0), (h1, z1))], "field5", 0.003)
    for h, z in ((1.12, 0.144), (1.21, 0.152), (1.3, 0.16), (1.39, 0.151)):
        k.cyl((0, h, z), (0, h, z + 0.007), 0.0095, "brassy", n=8, bevel=0.002)
    block(k, f, (-0.115, 1.315, 0.142), (0.05, 0.055, 0.012), "field5", 0.005, 0.92, 0.1)  # one pocket left, on his right
    block(k, f, (-0.115, 1.36, 0.148), (0.054, 0.018, 0.012), "field5", 0.004, 0.92, 0.1)
    k.cyl((-0.115, 1.35, 0.158), (-0.115, 1.35, 0.165), 0.007, "brassy", n=6, bevel=0.002)
    bar(k, (0, 1.66, 0.0), (0, 1.52, 0.0), (0, 0, 1), [(0.0, 0.054, 0.058), (1.0, 0.062, 0.066)], "pale5", 0.004)
    for x in (-1, 1):  # the collar stands open
        k.loft([[(x * (a - 0.006), h, z), (x * (a + 0.007), h, z), (x * (a + 0.007), h + up, z), (x * (a - 0.006), h + up, z)] for a, h, z, up in ((0.06, 1.535, -0.066, 0.065), (0.08, 1.53, 0.0, 0.066), (0.062, 1.515, 0.062, 0.064), (0.03, 1.492, 0.096, 0.05))], "field5", 0.004)
    bar(k, (-0.1, 1.55, 0.0), (-0.235, 1.505, 0.0), (0, 0, 1), [(0.0, 0.012, 0.024), (1.0, 0.012, 0.03)], "black", 0.003)  # the strap on the whole shoulder


def trunk(k, *_):
    first = len(k.parts)
    tunic(k)
    skin = tree_of(k.parts[first:])
    v = lambda *p, **m: vein(k, skin, p, **m)  # noqa: E731
    v((0.12, 1.33, 0), (0.09, 1.25, 0), (0.105, 1.17, 0), (0.07, 1.09, 0), r=0.0065)
    v((0.105, 1.2, 0), (0.05, 1.18, 0), (-0.03, 1.21, 0), (-0.09, 1.17, 0), r=0.0055)
    v((0.12, 1.36, 0), (0.06, 1.4, 0), (0.04, 1.47, 0), (0.045, 1.55, 0), (0.03, 1.62, 0), r=0.006)
    v((-0.03, 1.21, 0), (-0.05, 1.27, 0), (-0.04, 1.35, 0), (-0.09, 1.42, 0), (-0.16, 1.44, 0), r=0.0045)
    v((0.16, 1.32, 0), (0.18, 1.24, 0), (0.15, 1.15, 0), r=0.0045)
    v((0.06, 0.98, 0), (0.09, 0.9, 0), (0.07, 0.83, 0), r=0.005)
    torn(k, (0.232, 1.505, 0.0), (0.6, 1.0, 0.05), 0.07, 1, 0.004)
    cluster(k, (0.225, 1.5, 0.0), (0.5, 1.0, 0.05), 0.085, 0.25, 14, 1)  # for the plate on the shoulder
    torn(k, (0.115, 1.32, 0.148), (0.12, 0.0, 1.0), 0.05, 2, 0.006)
    cluster(k, (0.115, 1.32, 0.15), (0.25, 0.12, 1.0), 0.062, 0.135, 16, 2)  # for the breast plate
    torn(k, (-0.1, 1.42, -0.135), (-0.1, 0.2, -1.0), 0.06, 9)
    cluster(k, (-0.1, 1.42, -0.135), (-0.2, 0.6, -1.0), 0.07, 0.17, 7, 9)


def heart(k, at, high, turn=0.0):
    """That of the vision, but blue: it still beats in his hand."""
    was = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(HEART))
    for o in [o for o in bpy.data.objects if o not in was]:
        if o.type == "MESH":
            mesh = o.data.copy()
            mesh.transform(o.matrix_world)
            mesh.transform(Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, -1, 0, 0), (0, 0, 0, 1))))
            mesh.transform(Matrix.Translation(at) @ Matrix.Rotation(math.radians(turn), 4, "Y") @ Matrix.Scale(high / 3.6, 4))
            k.skin(mesh, "plasma" if o.name.startswith("veins") else "cyr5", o.name.startswith("veins"))
        bpy.data.objects.remove(o)


def cap_and_face(k, *_):
    head(k, (0, 1.715, 0.012), (0, 0, 1))


def torn_out(k, *_):
    """Round 0, so that it can beat."""
    heart(k, (0, 0, 0), 0.165, 12)


PARTS = [(trunk,), (cap_and_face,), (thigh, 1), (shin, 1), (thigh, -1), (shin, -1), (upper, 1), (fore, 1), (upper, -1), (fore, -1, None, False), (palm, -1), (grip,), (torn_out,)]


def dispatcher(k, takes=False):
    """All of him, to look at."""
    stained([])
    for build, *words in PARTS[:8]:
        build(k, *words)
    arm = HOLDS if takes else None
    upper(k, -1, arm)
    fore(k, -1, arm, not takes)
    if takes:
        grip(k)
        heart(k, (-0.115, 1.365, 0.4), 0.165, 12)


PLACES = {"dispatcher": PARTS}
