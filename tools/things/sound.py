"""What speaks (inside Blender): the cassette, the recorder that plays it, the loudspeaker on its post. See things.py."""
import math

from stuff import turned

TAU = math.tau


def hub(k, x, y, z, r, mat="white5", teeth=6):
    """A reel seen from the front: a ring with teeth that look inward."""
    k.lathe((x, y, z), [(-0.006, r * 0.62), (-0.006, r), (0.006, r), (0.006, r * 0.62), (-0.006, r * 0.62)], mat, n=16, axis="z")
    for i in range(teeth):
        a = i * TAU / teeth + 0.3
        k.box((x + math.cos(a) * r * 0.52, y + math.sin(a) * r * 0.52, z), (r * 0.17, r * 0.1, 0.005), mat, 0.0, turned=(0, 0, math.degrees(a)))


def cassette(k, at=(0, 0.2, 0), s=1.0, name="13"):
    """Upright, both sides alike; as large as the cards, or nobody would see it."""
    x0, y0, z0 = at
    p = lambda x, y, z: (x0 + x * s, y0 + y * s, z0 + z * s)  # noqa: E731
    h = lambda *a: tuple(q * s for q in a)  # noqa: E731
    k.box(p(0, 0, 0), h(0.24, 0.152, 0.03), "iron", 0.014 * s)
    k.loft([[p(-w, -0.15, z), p(w, -0.15, z), p(w - 0.03, -0.066, z), p(-w + 0.03, -0.066, z)] for z, w in ((-0.044, 0.165), (0.044, 0.165))], "iron", 0.006 * s)
    for side in (1, -1):
        z = side * 0.031
        k.box(p(0, 0.032, z), h(0.208, 0.094, 0.004), "white5", 0.004 * s)
        k.box(p(0, 0.1, z + side * 0.003), h(0.208, 0.022, 0.003), "crimson", 0.0)
        k.box(p(0, -0.044, z + side * 0.003), h(0.208, 0.012, 0.003), "orange", 0.0)
        k.box(p(0, 0.018, z + side * 0.003), h(0.142, 0.04, 0.004), "tar", 0.006 * s)
        k.box(p(0, 0.018, z + side * 0.006), h(0.04, 0.026, 0.002), "amber", 0.0)
        for x, r in ((-0.09, 0.034), (0.09, 0.034)):
            hub(k, *p(x, 0.018, z + side * 0.008), r * s)
        for x in (-0.215, 0.215):
            for y in (-0.13, 0.13):
                k.cyl(p(x, y, z - side * 0.004), p(x, y, z + side * 0.003), 0.011 * s, "chrome", n=6)
        for x in (-0.1, 0.1):
            k.cyl(p(x, -0.112, side * 0.04), p(x, -0.112, side * 0.047), 0.017 * s, "tar", n=8)
        k.words(name, p(side * -0.165, 0.1, z + side * 0.0075), 0.038 * s, "white5", face=(0, 0, side))
    k.box(p(0, -0.153, 0), h(0.1, 0.004, 0.02), "brown5", 0.0)  # the tape itself


def recorder(k, plays):
    """A field recorder on an ammunition box: a grille, the window with the cassette, keys, a lamp."""
    b = k.box
    b((0, 0.2, 0), (0.37, 0.19, 0.2), "moss", 0.012)  # the box it stands on
    for x in (-0.3, 0.3):
        b((x, 0.2, 0), (0.03, 0.2, 0.212), "iron", 0.006)
    b((0, 0.36, 0), (0.385, 0.022, 0.215), "moss", 0.008)
    b((0, 0.31, 0.208), (0.05, 0.04, 0.012), "chrome", 0.005)
    k.words("X-0", (0, 0.17, 0.2005), 0.1, "white5")
    first = len(k.parts)
    b((0, 0.22, 0), (0.33, 0.2, 0.095), "orange", 0.022)
    b((0, 0.22, 0.088), (0.3, 0.172, 0.014), "black", 0.012)
    for x in (-0.325, 0.325):  # rubber corners
        for y in (0.035, 0.405):
            b((x, y, 0), (0.026, 0.036, 0.108), "tar", 0.01)
    k.lathe((-0.155, 0.235, 0.1), [(0.0, 0.092), (0.0, 0.118), (0.014, 0.118), (0.018, 0.104), (0.004, 0.092)], "chrome", n=12, axis="z")
    k.lathe((-0.155, 0.235, 0.1), [(0.0, 0.001), (0.004, 0.094), (0.001, 0.094)], "tar", n=12, axis="z")
    for i in range(-3, 4):  # its bars
        w = math.sqrt(max(0.0, 0.096 ** 2 - (i * 0.026) ** 2))
        b((-0.155, 0.235 + i * 0.026, 0.109), (w, 0.006, 0.005), "iron", 0.0)
    b((0.14, 0.255, 0.1), (0.142, 0.1, 0.008), "chrome", 0.008)  # the window
    b((0.14, 0.255, 0.105), (0.126, 0.084, 0.006), "amber" if plays else "tar", 0.004)
    cassette(k, (0.14, 0.258, 0.112), 0.46)
    for i in range(5):  # the keys; the one that is down plays
        down = plays and i == 1
        b((0.036 + i * 0.052, 0.105, 0.112 - 0.008 * down), (0.021, 0.026, 0.014), "crimson" if i == 0 else "white5", 0.005)
    k.cyl((-0.25, 0.09, 0.1), (-0.25, 0.09, 0.114), 0.016, "ruby" if plays else "crimson", n=8)
    for x in (-0.18, -0.09):
        k.cyl((x, 0.09, 0.1), (x, 0.09, 0.124), 0.026, "chrome", n=10)
        b((x, 0.103, 0.126), (0.004, 0.01, 0.002), "tar", 0.0)
    for x in (-0.27, 0.27):  # the handle
        k.cyl((x, 0.4, 0), (x, 0.47, 0), 0.016, "iron", n=8)
    k.tube([(-0.27, 0.465, 0), (-0.2, 0.505, 0), (0.2, 0.505, 0), (0.27, 0.465, 0)], 0.022, "tar", n=8, smooth=3)
    k.cyl((0.3, 0.4, -0.06), (0.43, 0.8, -0.09), 0.007, "chrome", n=6)
    k.cyl((0.43, 0.8, -0.09), (0.434, 0.812, -0.091), 0.013, "chrome", n=6)
    k.put(first, turned("x", -8), (0, 0.382, 0.0))


def loudspeaker(k):
    """A post with two horns that look to the front and to the sides, a box with a lamp and a cable."""
    b = k.box
    b((0, 0.03, 0), (0.17, 0.03, 0.17), "iron", 0.008)
    for x in (-0.13, 0.13):
        for z in (-0.13, 0.13):
            k.cyl((x, 0.06, z), (x, 0.082, z), 0.018, "chrome", n=6)
    k.cyl((0, 0.05, 0), (0, 2.42, 0), 0.045, "iron", 0.036, n=8)
    for i in range(4):
        k.lathe((0, 0.3 + i * 0.1, 0), [(0.0, 0.044), (0.0, 0.0505), (0.05, 0.0505), (0.05, 0.044)], "orange", n=8)
    b((0, 1.35, 0.07), (0.11, 0.16, 0.055), "moss", 0.01)
    b((0, 1.35, 0.128), (0.09, 0.135, 0.006), "iron", 0.006)
    k.cyl((0.045, 1.43, 0.13), (0.045, 1.43, 0.146), 0.017, "ruby", n=8)
    for i in range(3):
        b((-0.02, 1.36 - i * 0.045, 0.136), (0.05, 0.008, 0.003), "tar", 0.0)
    k.tube([(0.06, 1.5, 0.05), (0.1, 1.75, 0.03), (0.05, 2.0, 0.045), (0.05, 2.2, 0.03)], 0.012, "tar", n=6)
    b((0, 2.24, 0), (0.07, 0.07, 0.07), "black", 0.01)
    for a in (-38, 38):
        first = len(k.parts)
        k.lathe((0, 0, 0), [(0.0, 0.001), (0.0, 0.075), (0.11, 0.075), (0.13, 0.045), (0.2, 0.055), (0.3, 0.105), (0.38, 0.175), (0.42, 0.235), (0.44, 0.235), (0.44, 0.215), (0.4, 0.165), (0.31, 0.085), (0.2, 0.03), (0.2, 0.001)], "white5", n=10, axis="z")
        k.lathe((0, 0, 0), [(0.425, 0.228), (0.425, 0.246), (0.446, 0.246), (0.446, 0.22), (0.425, 0.228)], "crimson", n=10, axis="z")
        k.lathe((0, 0, 0), [(0.2, 0.001), (0.21, 0.05), (0.312, 0.088), (0.205, 0.001)], "tar", n=10, axis="z")
        k.cyl((0, 0, 0.2), (0, 0, 0.32), 0.03, "iron", 0.012, n=8)
        k.put(first, turned("y", a), (math.sin(math.radians(a)) * 0.05, 2.27, 0.03))
    b((0, 2.4, 0), (0.05, 0.03, 0.05), "iron", 0.008)


PLACES = {"tape": [(cassette,)], "recorder": [(recorder, True), (recorder, False)], "loudspeaker": [(loudspeaker,)]}
