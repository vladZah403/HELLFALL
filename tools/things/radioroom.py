"""The post of the dispatcher under the cathedral (inside Blender): the real one, dead for long, and the set he spoke through.
He wears what the other wears in the last scene (dispatcher.py): the cap, the headset, the uniform. But he is only a man, dried up,
and where his heart was there is a hole. The player understands it at the very end."""
import math
import random

from mathutils import Matrix, Vector as V

from dispatcher import head, other, torn, tree_of, tunic
from scientist import fist
from stuff import chair
from trooper import bar, block, boot, stained


def turned(k, first, pitch, at, about=(0, 0, 0), yaw=0.0):
    m = Matrix.Rotation(math.radians(yaw), 3, "Y") @ Matrix.Rotation(math.radians(pitch), 3, "X")
    axes = [tuple(m.col[i]) for i in range(3)]
    k.put(first, axes, tuple(V(at) - m @ V(about)))


def operator(k, *_):
    stained([])
    chair(k, True)
    # his legs: one stands, the other has slipped away
    first = len(k.parts)
    for x, knee, ankle, toes in ((1, (0.15, 0.53, 0.44), (0.17, 0.12, 0.4), (0.25, 0, 1)), (-1, (-0.17, 0.5, 0.45), (-0.24, 0.11, 0.72), (-0.45, 0.25, 1))):
        hip, knee, ankle = V((x * 0.095, 0.55, 0.0)), V(knee), V(ankle)
        up = (0, 1, 0.1)
        bar(k, hip, knee, up, [(0.0, 0.092, 0.08), (0.3, 0.09, 0.082), (0.7, 0.072, 0.068), (1.0, 0.062, 0.064)], "field5", 0.01, 0.5)
        front = (x * 0.2, 0.25, 1)
        bar(k, knee + V((0, 0.02, 0)), knee.lerp(ankle, 0.72), front, [(0.0, 0.06, 0.066), (0.3, 0.062, 0.07), (0.8, 0.06, 0.066), (0.94, 0.07, 0.074), (1.0, 0.06, 0.062)], "field5", 0.01, 0.5)
        bar(k, knee.lerp(ankle, 0.66), ankle, front, [(0.0, 0.058, 0.062), (0.1, 0.064, 0.069), (0.9, 0.054, 0.062), (1.0, 0.052, 0.06)], "tar", 0.006, 0.5)
        boot(k, ankle, toes, (ankle - knee) * -1)
    other(k, first, {"orange": "black"})
    # his body sank back against the chair
    first = len(k.parts)
    tunic(k)
    for o in k.parts[first:]:
        for q in o.data.vertices:
            if q.co.y < 0.93:  # he sits on the skirt of it
                q.co.y = 0.93 - (0.93 - q.co.y) * 0.25
    heart = V((0.055, 1.31, 0.15))
    torn(k, heart, (0.15, 0.05, 1.0), 0.096, 3, 0.016)
    k.lathe((heart.x, heart.y, heart.z - 0.012), [(0.002, 0.0), (0.002, 0.086), (0.012, 0.076), (0.006, 0.0)], "dry5", axis="z", n=9)
    k.lathe((heart.x + 0.004, heart.y + 0.004, heart.z + 0.004), [(0.0, 0.0), (0.0, 0.06), (0.006, 0.052), (0.006, 0.0)], "tar", axis="z", n=9)
    dice = random.Random(5)
    for i in range(7):  # the ribs are broken outward
        a = i * 0.9 + 0.4
        p = heart + V((math.cos(a) * 0.078, math.sin(a) * 0.078, -0.012))
        q = p + V((math.cos(a) * 0.022, math.sin(a) * 0.022, 0.045))
        k.horn([tuple(p), tuple(p.lerp(q, 0.6)), tuple(q)], [0.012, 0.01, 0.004], "bone6", n=5, smooth=1)
    for i in range(9):  # what ran down, black by now
        x = dice.uniform(-0.06, 0.055)
        long = dice.uniform(0.05, 0.24)
        top = V((heart.x + x, heart.y - 0.07, 0.158))
        k.horn([tuple(top), tuple(top + V((0.004, -long * 0.5, -0.006))), tuple(top + V((0.0, -long, -0.022)))], [0.011, 0.008, 0.003], "dry5" if i % 3 == 0 else "tar", n=5, smooth=1)
    other(k, first, {"pale5": "husk5"})
    turned(k, first, -13, (0, 0.53, -0.04), (0, 0.95, 0.0))
    lean = Matrix.Rotation(math.radians(-13), 3, "X")
    where = lambda p: V((0, 0.53, -0.04)) + lean @ (V(p) - V((0, 0.95, 0)))  # noqa: E731
    # the head has fallen back to his shoulder
    first = len(k.parts)
    head(k, where((-0.03, 1.7, -0.01)), (-0.38, 0.12, 1.0), (-0.42, 1.0, -0.12))
    keep, gone = k.parts[first:], []
    for o in keep:  # no light and no crystals: only a man; the skin dried
        name = o.data.materials[0].name
        if name in ("plasma", "cyr5"):
            gone.append(o)
        elif name in ("hot", "iris"):
            k.repaint(o, "tar")
        elif name == "pale5":
            k.repaint(o, "husk5")
    for o in gone:
        k.parts.remove(o)
        import bpy
        bpy.data.objects.remove(o)
    # his arms: the right one in his lap with the torn wire, the left one hangs down
    first = len(k.parts)
    for x, elbow, wrist, way, back in ((-1, (-0.33, 0.78, -0.02), (-0.13, 0.66, 0.2), (0.75, -0.2, 0.6), (0, 1, 0.2)), (1, (0.34, 0.74, -0.16), (0.36, 0.46, -0.1), (0.05, -1, 0.1), (1, 0, 0.1))):
        shoulder, elbow, wrist = where((x * 0.215, 1.45, 0.0)), V(elbow), V(wrist)
        top = where((x * 0.14, 1.5, 0.0))
        bar(k, top, shoulder + (elbow - shoulder) * 0.22, (0, 0, 1), [(0.0, 0.05, 0.075), (0.3, 0.062, 0.084), (0.65, 0.068, 0.08), (1.0, 0.062, 0.07)], "field5", 0.014, 0.6)
        bar(k, shoulder, elbow, (0, 0, 1), [(0.0, 0.054, 0.062), (0.12, 0.064, 0.07), (0.45, 0.058, 0.064), (1.0, 0.052, 0.056)], "field5", 0.009, 0.5)
        bar(k, elbow + (shoulder - elbow).normalized() * 0.02, elbow.lerp(wrist, 0.9), (0, 0, 1), [(0.0, 0.05, 0.054), (0.3, 0.052, 0.055), (0.8, 0.04, 0.043), (0.82, 0.048, 0.051), (1.0, 0.047, 0.05)], "field5", 0.008, 0.5)
        bar(k, elbow.lerp(wrist, 0.86), wrist, (0, 0, 1), [(0.0, 0.028, 0.028), (1.0, 0.024, 0.022)], "husk5", 0.004)
        hand = len(k.parts)
        fist(k, wrist, way, back, x)
        other(k, hand, {"face": "husk5"})
    k.tube([(-0.05, 0.665, 0.3), (0.0, 0.68, 0.33), (0.07, 0.6, 0.4), (0.06, 0.4, 0.46), (0.02, 0.1, 0.52), (0.12, 0.012, 0.62), (0.3, 0.012, 0.6)], 0.008, "black", n=6)  # he cut it himself
    for i in range(3):
        k.cyl((0.3, 0.012, 0.6), (0.33, 0.012 + 0.008 * i, 0.585 + 0.014 * i), 0.0025, "copper", n=5)


def station(k, whole=True):
    """The set: a steel desk against the wall, three cabinets with dials, the microphone, the lamp; nothing glows any more. Its front is +z."""
    b = k.box
    b((0, 0.75, 0.0), (0.92, 0.02, 0.4), "steel", 0.008)
    for x in (-0.72, 0.72):
        b((x, 0.37, -0.02), (0.17, 0.36, 0.34), "olive", 0.012)
        for i in range(3):
            b((x, 0.17 + i * 0.22, 0.325), (0.145, 0.095, 0.012), "olive", 0.006)
            b((x, 0.17 + i * 0.22, 0.345), (0.045, 0.01, 0.01), "steel", 0.004)
    b((0, 0.45, -0.3), (0.56, 0.26, 0.012), "gun", 0.006)
    # the cabinets
    b((-0.5, 1.03, -0.14), (0.3, 0.26, 0.2), "gun", 0.014)
    b((0.12, 1.12, -0.15), (0.3, 0.35, 0.2), "olive", 0.014)
    b((0.62, 0.98, -0.14), (0.18, 0.21, 0.19), "gun", 0.014)
    for x, y in ((-0.64, 1.15), (-0.36, 1.15), (0.0, 1.33), (0.24, 1.33)):  # dials, their glass is blind
        k.cyl((x, y, 0.05), (x, y, 0.075), 0.082, "steel", n=20, bevel=0.004)
        k.cyl((x, y, 0.07), (x, y, 0.079), 0.068, "ivory5", n=20)
        b((x + 0.014, y + 0.012, 0.081), (0.003, 0.036, 0.002), "tar", 0.0, turned=(0, 0, 50))
    for i in range(6):  # knobs and switches
        k.cyl((-0.74 + i * 0.096, 0.93, 0.055), (-0.74 + i * 0.096, 0.93, 0.095), 0.022, "black", n=10, bevel=0.004)
    for i in range(5):
        b((-0.08 + i * 0.1, 1.17, 0.058), (0.024, 0.036, 0.01), "ivory5" if i != 3 else "tar", 0.003)
        b((-0.08 + i * 0.1, 1.175, 0.074), (0.008, 0.018, 0.01), "black", 0.003, turned=(25 if i % 2 else -25, 0, 0))
    b((0.12, 0.96, 0.056), (0.24, 0.12, 0.008), "tar", 0.004)  # the loudspeaker
    for i in range(7):
        b((0.12, 0.865 + i * 0.032, 0.066), (0.225, 0.006, 0.006), "steel", 0.002)
    b((0.62, 1.05, 0.055), (0.13, 0.085, 0.01), "tar", 0.004)  # it was smashed with something: the glass is out, wires hang from it
    for i, (x, y) in enumerate(((0.54, 1.08), (0.6, 1.01), (0.68, 1.09), (0.7, 1.0))):
        k.tube([(x, y, 0.06), (x + 0.02, y - 0.03, 0.13), (x - 0.02, y - 0.13 - 0.03 * i, 0.15), (x + 0.03, y - 0.19, 0.17)], 0.006, ("rust5", "black", "copper", "black")[i], n=5)
    # the microphone lies on its side, its wire ends in the air
    k.cyl((-0.1, 0.775, 0.24), (-0.1, 0.8, 0.24), 0.06, "black", n=14, bevel=0.004)
    k.tube([(-0.1, 0.8, 0.24), (-0.14, 0.86, 0.26), (-0.24, 0.85, 0.3), (-0.31, 0.81, 0.31)], 0.009, "steel", n=6)
    k.cyl((-0.3, 0.815, 0.31), (-0.37, 0.795, 0.315), 0.027, "gun", n=12, bevel=0.006)
    k.tube([(-0.04, 0.78, 0.24), (0.06, 0.776, 0.3), (0.16, 0.775, 0.38), (0.19, 0.7, 0.42), (0.18, 0.56, 0.42)], 0.007, "black", n=6)
    # what he wrote down, a mug, the lamp
    for i, (x, z, t) in enumerate(((0.34, 0.2, 12), (0.38, 0.23, -8), (0.33, 0.25, 30), (-0.72, 0.27, -20))):
        b((x, 0.774 + i * 0.003, z), (0.075, 0.0015, 0.105), "ivory5", 0.0, turned=(0, t, 0))
        for j in range(5):
            b((x, 0.7765 + i * 0.003, z - 0.07 + j * 0.03), (0.052, 0.0008, 0.003), "tar", 0.0, turned=(0, t, 0))
    k.lathe((-0.5, 0.77, 0.12), [(0.0, 0.0), (0.0, 0.036), (0.01, 0.04), (0.09, 0.04), (0.09, 0.034), (0.02, 0.034), (0.02, 0.0)], "white5", n=14)
    k.cyl((0.8, 0.77, 0.08), (0.8, 0.79, 0.08), 0.07, "black", n=14, bevel=0.004)
    k.tube([(0.8, 0.79, 0.08), (0.84, 1.0, 0.05), (0.8, 1.26, 0.1), (0.72, 1.32, 0.18)], 0.011, "black", n=6)
    k.lathe((0.68, 1.27, 0.21), [(0.075, 0.0), (0.075, 0.02), (0.06, 0.045), (0.0, 0.09), (0.0, 0.082), (0.05, 0.04), (0.055, 0.0)], "olive", n=16)
    for x in (-0.5, 0.12):  # to the ceiling
        k.tube([(x, 1.28 if x < 0 else 1.46, -0.2), (x - 0.03, 1.54 if x > 0 else 1.45, -0.3), (x + 0.05, 1.62, -0.38)], 0.014, "black", n=6)


PLACES = {"operator": [(operator,)], "station": [(station,)]}
