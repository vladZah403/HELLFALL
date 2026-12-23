"""Heavy weapons for the hand: short, thick, near the eye, in big plain parts of few colours, so that they read at a glance.
make_arms.py takes their shapes, their paint and where they stand from here; -z ahead, +y up, metres."""

import numpy as np

import make_guns as guns
from clay import turn

STUFF = {  # colour, rough, metal, relief, how deep
    "plate": ("7a8087", 0.5, 0, "steel", 0.7), "iron": ("33383e", 0.5, 0, "steel", 0.6), "enamel": ("414a26", 0.3, 0, "steel", 0.3),
    "gilt": ("a5782c", 0.32, 0, "steel", 0.4), "grip": ("1a1b1e", 0.75, 0, "steel", 0.3), "cartridge": ("8c170e", 0.52, 0, "steel", 0.15),
    "navy": ("16294f", 0.3, 0, "steel", 0.2), "white": ("8d9599", 0.34, 0, "steel", 0.14), "sand": ("6b5a34", 0.42, 0, "steel", 0.3),
    "rust": ("6e2412", 0.36, 0, "steel", 0.35),
    "pale": ("262b32", 0.36, 0, "steel", 0.22),
}
PUMP = -0.318
SLIM = ((0.56, 0.94), (0, -0.03, 0))  # the pistol without its grip: how thin, how long, about which point
GRIP = (0.0105, 0.0135)  # half as wide and half as deep as the grip of the pistol is


class Slim:
    """Adds shapes to a figure thinner and shorter than they are written, seen from the point `at`."""

    def __init__(self, c, by, at):
        self.c, self.by, self.at = c, np.array((by[0], by[0], by[1])), np.array(at, float)

    def p(self, q):
        return (np.array(q, float) - self.at) * self.by + self.at

    def tube(self, a, b, r, *more):
        self.c.tube(self.p(a), self.p(b), r * self.by[0], *more)

    def ball(self, at, r, *more):
        self.c.ball(self.p(at), np.array(r) * self.by[0], *more)

    def limb(self, a, b, ra, rb, *more):
        self.c.limb(self.p(a), self.p(b), ra * self.by[0], rb * self.by[0], *more)


def hull(c, at, half, corner, mat, edge=0.003, kind="hard"):
    """A long body along the barrel: seen from the front its corners are round by `corner`, its two ends only by `edge`."""
    if isinstance(c, Slim):
        at, half, corner, edge, c = c.p(at), np.array(half) * c.by, corner * c.by[0], edge * c.by[0], c.c
    at, half = np.array(at, float), np.array(half, float)
    corner = min(corner, half[0], half[1])

    def f(p):
        q = np.abs(p - at)
        a = q[:, :2] - (half[:2] - corner)
        a = np.linalg.norm(np.maximum(a, 0), axis=1) + np.minimum(a.max(1), 0) - corner + edge
        b = q[:, 2] - half[2] + edge
        return np.minimum(np.maximum(a, b), 0) + np.hypot(np.maximum(a, 0), np.maximum(b, 0)) - edge
    return c._add(f, mat, kind, at, np.linalg.norm(half))


def shotgun(c, slide):
    b, t = 0.022, -0.021  # the heights of the barrel and of the tube
    # the brake on the muzzle: a thick ring with slots
    hull(c, (0, b, -0.397), (0.0285, 0.0285, 0.0225), 1, "plate", 0.008)
    c.tube((0, b, -0.4235), (0, b, -0.405), 0.0145, "hole", "paint")
    for turned in (90, 135, 180):  # the top, its left shoulder, the left side
        x, y = np.cos(np.radians(turned)), np.sin(np.radians(turned))
        for z in (-0.4045, -0.392):
            along = np.array((-y, x, 0)) * 0.0085
            c.limb(np.array((x * 0.0285, b + y * 0.0285, z)) - along, np.array((x * 0.0285, b + y * 0.0285, z)) + along, 0.0028, 0.0028, "hole", "paint")
    hull(c, (0, b, -0.3725), (0.0305, 0.0305, 0.0052), 1, "gilt", 0.005)
    # the round jacket of the barrel with its holes
    hull(c, (0, b, -0.287), (0.0245, 0.0245, 0.085), 1, "iron", 0.004)
    for k, turned in enumerate((90, 135, 180)):
        x, y = np.cos(np.radians(turned)), np.sin(np.radians(turned))
        for i in range(5):
            c.ball((x * 0.0245, b + y * 0.0245, -0.352 + i * 0.028 + (k % 2) * 0.014), 0.0068, "hole", "paint")
    c.limb((0, b + 0.029, -0.404), (0, b + 0.031, -0.384), 0.0042, 0.0052, "iron", "hard")  # the sight
    c.ball((0, b + 0.0385, -0.394), 0.0052, "gilt", "hard")
    # the tube with the shells under it
    c.tube((0, t, -0.4), (0, t, -0.19), 0.0165, "plate")
    hull(c, (0, t, -0.4), (0.0195, 0.0195, 0.0105), 1, "gilt", 0.006)
    # the pump: smooth, with soft ribs
    p = PUMP + slide
    hull(c, (0, t - 0.002, p), (0.0295, 0.0235, 0.052), 0.021, "grip", 0.009)
    for i in range(5):
        hull(c, (0, t - 0.002, p - 0.031 + i * 0.0155), (0.0315, 0.0255, 0.0045), 0.0225, "grip", 0.0042)
    for z in (-0.05, 0.05):
        hull(c, (0, t - 0.002, p + z), (0.0312, 0.0252, 0.005), 0.0222, "plate", 0.0045)
    for x in (-1, 1):
        c.limb((x * 0.0245, t + 0.012, p + 0.05), (x * 0.0245, t + 0.012, p + 0.14), 0.0042, 0.0042, "plate", "hard")
    # the receiver: one smooth body, olive in the middle between gilt bands
    hull(c, (0, 0.005, -0.095), (0.0345, 0.0475, 0.11), 0.021, "plate", 0.012)
    hull(c, (0, 0.005, -0.196), (0.0305, 0.0435, 0.018), 0.021, "iron", 0.01)
    hull(c, (0, 0.005, -0.095), (0.0368, 0.0498, 0.088), 0.0225, "enamel", 0.004)
    for z in (-0.183, -0.007):
        hull(c, (0, 0.005, z), (0.0388, 0.0518, 0.0058), 0.0245, "gilt", 0.0055)
    hull(c, (0, 0.005, 0.012), (0.0368, 0.0498, 0.014), 0.0235, "iron", 0.01)
    for x in (-1, 1):
        for z in (-0.169, -0.021):
            c.ball((x * 0.0365, 0.027, z), (0.0035, 0.0055, 0.0055), "plate", "hard")
        c.limb((x * 0.0372, 0.027, -0.0715), (x * 0.0372, 0.027, -0.0525), 0.0026, 0.0026, "gilt", "hard")  # the letter of the game
        for z in (-0.0725, -0.0515):
            c.limb((x * 0.0372, 0.0175, z), (x * 0.0372, 0.0365, z), 0.003, 0.003, "gilt", "hard")
        for i in range(4):  # slots for the air
            z = -0.15 + i * 0.0135
            c.limb((x * 0.0368, 0.019, z + 0.0035), (x * 0.0368, 0.035, z - 0.0035), 0.0032, 0.0032, "hole", "paint")
    # a low rib along its back
    hull(c, (0, 0.0545, -0.095), (0.0105, 0.0075, 0.1), 0.0062, "plate", 0.006)
    for i in range(12):
        c.box((0, 0.0625, -0.178 + i * 0.015), (0.0085, 0.0022, 0.0021), "iron", "paint", edge=0.001)
    c.limb((0.0275, 0.0485, -0.132), (0.0275, 0.0485, -0.084), 0.0085, 0.0085, "hole", "paint")  # where the shells fly out
    if slide < 0.035:
        c.limb((0.0265, 0.0465, -0.13 + slide), (0.0265, 0.0465, -0.086 + slide), 0.0068, 0.0068, "plate", "hard")
    # five shells at its side
    hull(c, (-0.039, -0.021, -0.095), (0.006, 0.016, 0.088), 0.005, "grip", 0.004)
    for i in range(5):
        z = -0.163 + i * 0.034
        c.tube((-0.053, -0.05, z), (-0.053, 0.0005, z), 0.0138, "cartridge")
        c.tube((-0.053, -0.001, z), (-0.053, 0.0135, z), 0.0148, "gilt")
        c.tube((-0.053, 0.013, z), (-0.053, 0.0147, z), 0.0055, "iron")
    hull(c, (-0.053, -0.022, -0.095), (0.0168, 0.0068, 0.0875), 0.0062, "iron", 0.006)
    # its back: a pale plate with four bolts
    hull(c, (0, 0.005, 0.0245), (0.0305, 0.0435, 0.0055), 0.0195, "plate", 0.005)
    for x in (-1, 1):
        for y in (-0.026, 0.036):
            c.ball((x * 0.0205, y, 0.0295), (0.0046, 0.0046, 0.0032), "gilt", "hard")
    # a ribbed pad for the shoulder: the camera is too near for a stock
    hull(c, (0, 0.001, 0.0315), (0.0135, 0.0225, 0.006), 0.0125, "grip", 0.005)
    for y in (-0.0095, 0.001, 0.0115):
        c.limb((-0.0075, y, 0.0375), (0.0075, y, 0.0375), 0.0022, 0.0022, "iron", "hard")


def pistol(c, slide):
    """A thick automatic of pale steel. The back of its slide is at 0; its grip is the old one, the hand knows it."""
    whole, c = c, Slim(c, *SLIM)
    b, s = 0.0105, slide / SLIM[0][1]  # the height of the barrel
    # the barrel: a round nose that stays where it is when the slide goes back
    hull(c, (0, b, -0.225), (0.0165, 0.0165, 0.034), 1, "iron", 0.004)
    hull(c, (0, b, -0.2535), (0.0195, 0.0195, 0.0085), 1, "gilt", 0.006)
    c.tube((0, b, -0.2632), (0, b, -0.25), 0.0105, "hole", "paint")
    # the slide: one smooth body, a gilt band before its grooves
    hull(c, (0, b, -0.112 + s), (0.0255, 0.0255, 0.112), 0.0135, "pale", 0.007)
    hull(c, (0, b, -0.212 + s), (0.0272, 0.0272, 0.008), 0.015, "iron", 0.006)
    hull(c, (0, b, -0.066 + s), (0.0268, 0.0268, 0.0042), 0.0146, "gilt", 0.004)
    for x in (-1, 1):
        for i in range(4):  # the grooves to pull it by
            z = -0.05 + i * 0.0115 + s
            c.limb((x * 0.0256, b - 0.011, z + 0.003), (x * 0.0256, b + 0.013, z - 0.003), 0.003, 0.003, "hole", "paint")
        for i in range(3):  # slots for the air
            z = -0.187 + i * 0.0145 + s
            c.limb((x * 0.0256, b - 0.002, z + 0.003), (x * 0.0256, b + 0.012, z - 0.003), 0.0034, 0.0034, "hole", "paint")
        c.limb((x * 0.026, b + 0.004, -0.119 + s), (x * 0.026, b + 0.004, -0.103 + s), 0.0022, 0.0022, "gilt", "hard")  # the letter of the game
        for z in (-0.12, -0.102):
            c.limb((x * 0.026, b - 0.005, z + s), (x * 0.026, b + 0.013, z + s), 0.0026, 0.0026, "gilt", "hard")
    c.limb((0.0125, b + 0.0245, -0.108 + s), (0.0125, b + 0.0245, -0.08 + s), 0.0075, 0.0075, "hole", "paint")  # where the cases fly out
    # the sights: a bead ahead, two behind
    hull(c, (0, b + 0.0275, -0.2 + s), (0.0042, 0.005, 0.008), 0.004, "iron", 0.003)
    c.ball((0, b + 0.0345, -0.198 + s), 0.0046, "gilt", "hard")
    for x in (-1, 1):
        hull(c, (x * 0.0105, b + 0.0285, -0.018 + s), (0.005, 0.0065, 0.008), 0.0042, "iron", 0.0035)
        c.ball((x * 0.0105, b + 0.03, -0.0098 + s), 0.0026, "gilt", "hard")
    # its back, which the player sees most: a dark plate, a pin with a gilt ring
    hull(c, (0, b, 0.001 + s), (0.0205, 0.0205, 0.0032), 0.0115, "iron", 0.003)
    c.tube((0, b + 0.004, 0.002 + s), (0, b + 0.004, 0.0062 + s), 0.0082, "gilt")
    c.tube((0, b + 0.004, 0.006 + s), (0, b + 0.004, 0.0068 + s), 0.0046, "hole", "paint")
    # the frame, the guard, the trigger
    hull(c, (0, -0.025, -0.1375), (0.0205, 0.0115, 0.0835), 0.0085, "iron", 0.006)
    hull(c, (0, -0.0225, -0.043), (0.0155, 0.0085, 0.04), 0.0075, "iron", 0.006)
    hull(c, (0, -0.04, -0.186), (0.015, 0.009, 0.03), 0.0075, "grip", 0.006)
    ring = [(0, -0.034, -0.128), (0, -0.056, -0.124), (0, -0.064, -0.106), (0, -0.064, -0.078), (0, -0.056, -0.056)]
    for p, q in zip(ring, ring[1:]):
        c.limb(p, q, 0.0048, 0.0048, "iron", "hard")
    c.limb((0, -0.034, -0.09), (0, -0.053, -0.096), 0.0036, 0.003, "gilt", "hard")
    for x in (-1, 1):
        c.ball((x * 0.0205, -0.026, -0.135), (0.003, 0.005, 0.005), "plate", "hard")
    c, lean = whole, turn("x", -15)
    x, z = GRIP
    c.box(guns.grip(0.045, 0, z - 0.0235), (x, 0.055, z), "grip", edge=min(x, z) * 0.75, rot=lean)
    c.box(guns.grip(0.1025, 0, z - 0.0235), (x + 0.002, 0.0052, z + 0.002), "plate", edge=0.0045, rot=lean)


def letter(c, x, y, z, mat="gilt"):
    """The letter of the game on both sides of a body, half as wide as `x`."""
    for k in (-1, 1):
        c.limb((k * x, y, z - 0.0095), (k * x, y, z + 0.0095), 0.0026, 0.0026, mat, "hard")
        for q in (z - 0.0105, z + 0.0105):
            c.limb((k * x, y - 0.0095, q), (k * x, y + 0.0095, q), 0.003, 0.003, mat, "hard")


def slots(c, x, y, z, n, step=0.0135):
    for k in (-1, 1):
        for i in range(n):
            q = z + i * step
            c.limb((k * x, y - 0.008, q + 0.0035), (k * x, y + 0.008, q - 0.0035), 0.0032, 0.0032, "hole", "paint")


def back(c, y, half, corner, mat="plate"):
    """The end of a long weapon, near the eye: a plate, four bolts, a ribbed pad."""
    x, h = half
    hull(c, (0, y, 0.0245), (x, h, 0.0055), corner, mat, 0.005)
    for a in (-1, 1):
        for b in (-1, 1):
            c.ball((a * (x - 0.01), y + b * (h - 0.012), 0.0295), (0.0046, 0.0046, 0.0032), "gilt", "hard")
    hull(c, (0, y - 0.004, 0.0315), (0.0125, h * 0.5, 0.006), 0.0115, "grip", 0.005)


def fore(c, y, z, x=0.0295, h=0.0235, long=0.05, ribs=5):
    """What the left hand holds: smooth, with soft ribs."""
    hull(c, (0, y, z), (x, h, long), 0.021, "grip", 0.009)
    for i in range(ribs):
        hull(c, (0, y, z - 0.0155 * (ribs - 1) / 2 + i * 0.0155), (x + 0.002, h + 0.002, 0.0045), 0.0225, "grip", 0.0042)


def rifle(c, slide):
    """An automatic: a slim barrel in three fat rings, a round drum at its left side, a dark blue body."""
    b, t = 0.02, -0.021
    hull(c, (0, b, -0.404), (0.0225, 0.0225, 0.0175), 1, "plate", 0.006)
    c.tube((0, b, -0.4225), (0, b, -0.405), 0.0115, "hole", "paint")
    for turned in (90, 135, 180):
        x, y = np.cos(np.radians(turned)), np.sin(np.radians(turned))
        c.limb((x * 0.0225, b + y * 0.0225, -0.411), (x * 0.0225, b + y * 0.0225, -0.399), 0.0034, 0.0034, "hole", "paint")
    c.tube((0, b, -0.39), (0, b, -0.2), 0.0145, "iron")
    for i in range(5):  # rings that cool it
        hull(c, (0, b, -0.371 + i * 0.0255), (0.0235, 0.0235, 0.0062), 1, "gilt" if i == 0 else "iron", 0.005)
    c.limb((0, b + 0.024, -0.372), (0, b + 0.03, -0.37), 0.0042, 0.0046, "iron", "hard")
    c.ball((0, b + 0.0365, -0.37), 0.0048, "gilt", "hard")
    hull(c, (0, t + 0.012, -0.29), (0.0155, 0.02, 0.085), 0.01, "iron", 0.006)
    fore(c, t - 0.002, -0.314)
    # the body
    hull(c, (0, 0.005, -0.095), (0.0305, 0.0435, 0.11), 0.019, "plate", 0.012)
    hull(c, (0, 0.005, -0.196), (0.0285, 0.0395, 0.02), 0.019, "iron", 0.01)
    hull(c, (0, 0.005, -0.095), (0.0328, 0.0458, 0.088), 0.0205, "navy", 0.004)
    for z in (-0.183, -0.007):
        hull(c, (0, 0.005, z), (0.0348, 0.0478, 0.0058), 0.0225, "gilt", 0.0055)
    hull(c, (0, 0.005, 0.012), (0.0328, 0.0458, 0.014), 0.0215, "iron", 0.01)
    letter(c, 0.0332, 0.024, -0.036)
    slots(c, 0.0328, 0.024, -0.084, 2)
    c.limb((-0.0325, 0.035, -0.166), (-0.0325, 0.035, -0.088), 0.0036, 0.0036, "hole", "paint")  # the bolt in its slot
    c.limb((-0.0325, 0.035, -0.156 + slide), (-0.0435, 0.037, -0.156 + slide), 0.0048, 0.0062, "plate", "hard")
    # two rails and a rear sight on its back
    for x in (-0.0095, 0.0095):
        hull(c, (x, 0.052, -0.1), (0.0044, 0.0055, 0.082), 0.004, "plate", 0.004)
    hull(c, (0, 0.056, -0.034), (0.0135, 0.0095, 0.0095), 0.006, "iron", 0.005)
    c.limb((0.0255, 0.0435, -0.132), (0.0255, 0.0435, -0.098), 0.0078, 0.0078, "hole", "paint")
    # the drum: its round back looks at the player
    d = np.array((-0.0595, -0.0185, -0.135))
    hull(c, d + (0.02, 0.004, 0), (0.018, 0.017, 0.022), 0.008, "iron", 0.006)
    hull(c, d, (0.0385, 0.0385, 0.034), 1, "iron", 0.009)
    for z in (-0.019, 0.019):
        hull(c, d + (0, 0, z), (0.0405, 0.0405, 0.0048), 1, "plate", 0.0045)
    hull(c, d + (0, 0, 0.033), (0.0235, 0.0235, 0.0042), 1, "navy", 0.004)
    hull(c, d + (0, 0, 0.037), (0.0095, 0.0095, 0.004), 1, "gilt", 0.004)
    for a in range(0, 360, 60):
        x, y = np.cos(np.radians(a + 30)) * 0.0305, np.sin(np.radians(a + 30)) * 0.0305
        c.ball(d + (x, y, 0.0335), 0.0036, "hole", "paint")
    back(c, 0.005, (0.0265, 0.0395), 0.0175)


def lance(c, charge):
    """It throws lightning: two fat prongs, a coil of light between white rings, a tank of light on its back.
    `charge`: 0 ready, 1 the moment of the shot, 2 empty, 3 half full again."""
    b, t = 0.02, -0.021
    light = ("plasma", "volt", "spent", "plasma")[charge]
    for x in (-1, 1):
        way = [(x * 0.0275, b, -0.318), (x * 0.0285, b, -0.36), (x * 0.021, b, -0.4), (x * 0.0125, b, -0.42)]
        for i, (m, n) in enumerate(zip(way, way[1:])):
            c.limb(m, n, 0.0108 - i * 0.0018, 0.009 - i * 0.0018, "plate", "hard")
        c.ball(way[-1], 0.0068, "gilt", "hard")
        c.tube((x * 0.0284, b, -0.352), (x * 0.0284, b, -0.362), 0.013, "gilt")
    if charge != 2:
        spark = [(0, b, -0.318), (0.005, b + 0.003, -0.34), (-0.005, b - 0.002, -0.362), (0.004, b + 0.002, -0.384), (0, b, -0.405)]
        for i, (m, n) in enumerate(zip(spark, spark[1:])):
            c.limb(m, n, 0.0085 - i * 0.0014, 0.0071 - i * 0.0014, "volt", "hard")
    # the coil
    c.tube((0, b, -0.33), (0, b, -0.2), 0.0255, light)
    hull(c, (0, b, -0.325), (0.036, 0.036, 0.0085), 1, "white", 0.007)
    for i in range(4):
        hull(c, (0, b, -0.3 + i * 0.0245), (0.0325, 0.0325, 0.0058), 1, "white", 0.005)
    hull(c, (0, t + 0.004, -0.27), (0.0155, 0.017, 0.07), 0.01, "iron", 0.006)
    fore(c, t - 0.006, -0.29, h=0.0215)
    # the body
    hull(c, (0, 0.005, -0.095), (0.0335, 0.0445, 0.11), 0.026, "iron", 0.012)
    hull(c, (0, 0.005, -0.095), (0.0365, 0.0475, 0.088), 0.0285, "white", 0.006)
    for z in (-0.186, -0.004):
        hull(c, (0, 0.005, z), (0.0385, 0.0495, 0.0062), 0.0305, "iron", 0.0058)
    hull(c, (0, 0.005, 0.012), (0.0355, 0.0465, 0.014), 0.0275, "iron", 0.01)
    for k in (-1, 1):  # windows with the charge behind them
        c.limb((k * 0.0362, 0.009, -0.158), (k * 0.0362, 0.009, -0.092), 0.0118, 0.0118, "iron", "paint")
        for i in range(4):
            z = -0.156 + i * 0.0205
            c.limb((k * 0.0368, 0.004, z + 0.002), (k * 0.0368, 0.014, z - 0.002), 0.005, 0.005, light, "paint")
        for z in (-0.17, -0.022):
            c.ball((k * 0.0365, 0.028, z), (0.0035, 0.005, 0.005), "gilt", "hard")
    letter(c, 0.0372, 0.012, -0.046)
    # the tank on its back
    y = 0.066
    c.tube((0, y, -0.172), (0, y, -0.028), 0.0165, light)
    for z in (-0.172, -0.1, -0.028):
        hull(c, (0, y, z), (0.0205, 0.0205, 0.0072), 1, "iron" if z == -0.1 else "white", 0.006)
        hull(c, (0, 0.052, z), (0.013, 0.01, 0.0062), 0.005, "iron", 0.004)
    c.ball((0, y, -0.018), (0.0125, 0.0125, 0.0075), "gilt", "hard")
    for x in (-1, 1):  # pipes from the tank to the coil
        way = [(x * 0.009, y, -0.178), (x * 0.017, y - 0.006, -0.196), (x * 0.018, 0.05, -0.215)]
        for m, n in zip(way, way[1:]):
            c.limb(m, n, 0.0048, 0.0048, "gilt", "hard")
    rope = [(-0.034, -0.018, -0.196), (-0.047, -0.031, -0.165), (-0.05, -0.036, -0.12), (-0.047, -0.031, -0.075), (-0.035, -0.02, -0.045)]
    for m, n in zip(rope, rope[1:]):
        c.limb(m, n, 0.0068, 0.0068, "grip", "hard")
    for q in (rope[0], rope[-1]):
        c.ball(q, 0.0105, "gilt", "hard")
    back(c, 0.005, (0.0295, 0.0405), 0.0225)


def launcher(c, turned):
    """The thickest: a wide mouth, a fat drum of six charges whose brass looks at the player. `turned`: degrees of the drum."""
    b, m = 0.022, np.array((0, -0.004, -0.158))
    hull(c, (0, b, -0.4), (0.0405, 0.0405, 0.0185), 1, "iron", 0.009)
    c.tube((0, b, -0.42), (0, b, -0.395), 0.0265, "hole", "paint")
    hull(c, (0, b, -0.3785), (0.0385, 0.0385, 0.0058), 1, "gilt", 0.0055)
    hull(c, (0, b, -0.305), (0.0335, 0.0335, 0.085), 1, "sand", 0.004)
    for k, turned_to in enumerate((90, 135, 180)):
        x, y = np.cos(np.radians(turned_to)), np.sin(np.radians(turned_to))
        for i in range(3):
            c.ball((x * 0.0335, b + y * 0.0335, -0.352 + i * 0.034 + (k % 2) * 0.017), 0.0088, "hole", "paint")
    hull(c, (0, b, -0.234), (0.0375, 0.0375, 0.0085), 1, "iron", 0.007)
    c.limb((0, b + 0.039, -0.402), (0, b + 0.043, -0.396), 0.0048, 0.0052, "iron", "hard")
    c.ball((0, b + 0.05, -0.396), 0.0055, "gilt", "hard")
    fore(c, -0.03, -0.308, x=0.031, h=0.022)
    # the drum and its charges
    hull(c, m, (0.0635, 0.0635, 0.055), 1, "sand", 0.008)
    for z in (-0.045, 0.045):
        hull(c, m + (0, 0, z), (0.0665, 0.0665, 0.0085), 1, "iron", 0.007)
    for i in range(6):
        a = np.radians(90 + turned + i * 60)
        q = m + (np.cos(a) * 0.041, np.sin(a) * 0.041, 0)
        c.tube(q + (0, 0, 0.05), q + (0, 0, 0.0605), 0.0172, "gilt")
        c.tube(q + (0, 0, 0.06), q + (0, 0, 0.0625), 0.0112, "cartridge")
        c.tube(q + (0, 0, 0.062), q + (0, 0, 0.064), 0.005, "iron")
        a += np.radians(30)
        x, y = np.cos(a) * 0.0655, np.sin(a) * 0.0655
        c.limb(m + (x, y, -0.024), m + (x, y, 0.024), 0.0095, 0.0095, "hole", "paint")
    # the bridge over it and the body behind it
    hull(c, (0, 0.069, -0.14), (0.0145, 0.0095, 0.1), 0.007, "plate", 0.007)
    for i in range(11):
        c.box((0, 0.079, -0.222 + i * 0.016), (0.012, 0.0022, 0.0023), "iron", "paint", edge=0.001)
    hull(c, (0, 0.005, -0.032), (0.0315, 0.0525, 0.046), 0.021, "iron", 0.012)
    hull(c, (0, 0.005, -0.03), (0.0345, 0.0555, 0.026), 0.0235, "sand", 0.005)
    for z in (-0.058, -0.002):
        hull(c, (0, 0.005, z), (0.0365, 0.0575, 0.0056), 0.0255, "gilt", 0.0052)
    letter(c, 0.0352, 0.02, -0.03, "plate")
    hull(c, (0, 0.005, 0.014), (0.0335, 0.0535, 0.012), 0.0225, "iron", 0.009)
    back(c, 0.005, (0.0285, 0.0465), 0.0185)


def burner(c, heat):
    """It throws burning oil: a flared mouth in a cage, a small flame that always burns under it, two fat bottles behind.
    `heat`: 0 only the small flame, 1 and 2 while it blows."""
    b, t = 0.022, -0.021
    # the mouth: it widens forwards, soot inside, slots round it
    c.limb((0, b, -0.36), (0, b, -0.41), 0.022, 0.034, "iron", "hard")
    hull(c, (0, b, -0.4105), (0.0375, 0.0375, 0.0085), 1, "gilt", 0.007)
    c.tube((0, b, -0.4205), (0, b, -0.38), 0.0285, "hole", "paint")
    if heat:
        c.ball((0, b, -0.4), (0.024, 0.024, 0.014), "hot", "paint")
    for a in (90, 135, 180, 225):
        x, y = np.cos(np.radians(a)), np.sin(np.radians(a))
        c.limb((x * 0.0255, b + y * 0.0255, -0.372), (x * 0.031, b + y * 0.031, -0.392), 0.0058, 0.0066, "hot" if heat else "hole", "paint")
    # the pipe in its cooling rings
    c.tube((0, b, -0.365), (0, b, -0.2), 0.0195, "iron")
    for i in range(5):
        hull(c, (0, b, -0.35 + i * 0.026), (0.0275, 0.0275, 0.0062), 1, "plate" if i % 2 else "iron", 0.0055)
    # the small flame at the left, on a bent pipe
    pipe = [(-0.03, 0.002, -0.22), (-0.038, 0.004, -0.27), (-0.043, 0.012, -0.33), (-0.046, 0.022, -0.366)]
    for m, n in zip(pipe, pipe[1:]):
        c.limb(m, n, 0.0054, 0.0054, "gilt", "hard")
    c.tube((-0.0455, 0.02, -0.36), (-0.0465, 0.0265, -0.378), 0.0085, "iron")
    c.limb((-0.0468, 0.029, -0.381), (-0.047, 0.05 + heat * 0.004, -0.394), 0.0085, 0.0022, "hot", "hard")
    hull(c, (0, t + 0.004, -0.27), (0.0155, 0.017, 0.07), 0.01, "iron", 0.006)
    fore(c, t - 0.006, -0.29, h=0.0215)
    # the body
    hull(c, (0, 0.005, -0.095), (0.0335, 0.0445, 0.11), 0.024, "iron", 0.012)
    hull(c, (0, 0.005, -0.095), (0.0365, 0.0475, 0.088), 0.0265, "rust", 0.006)
    for z in (-0.186, -0.004):
        hull(c, (0, 0.005, z), (0.0385, 0.0495, 0.0062), 0.0285, "gilt", 0.0058)
    hull(c, (0, 0.005, 0.012), (0.0355, 0.0465, 0.014), 0.0255, "iron", 0.01)
    letter(c, 0.0372, 0.012, -0.03, "plate")
    # a dial at its left side: how much is in the bottles
    c.tube((-0.034, 0.016, -0.155), (-0.0415, 0.016, -0.155), 0.0158, "gilt")
    c.tube((-0.04, 0.016, -0.155), (-0.0425, 0.016, -0.155), 0.0122, "white")
    c.limb((-0.0432, 0.013, -0.152), (-0.0432, 0.0235, -0.1615), 0.0018, 0.0012, "scarlet", "paint")
    # two bottles on its back, side by side
    y = 0.067
    for x in (-0.0215, 0.0215):
        c.tube((x, y, -0.152), (x, y, -0.03), 0.0195, "cartridge")
        c.ball((x, y, -0.152), (0.0195, 0.0195, 0.016), "cartridge", "hard")
        c.ball((x, y, -0.03), (0.0195, 0.0195, 0.013), "cartridge", "hard")
        for z in (-0.135, -0.047):
            hull(c, (x, y, z), (0.0212, 0.0212, 0.0052), 1, "plate", 0.0045)
        c.tube((x, y, -0.185), (x, y, -0.165), 0.0075, "gilt")
        c.limb((x, y, -0.182), (x * 0.55, b + 0.024, -0.215), 0.005, 0.005, "gilt", "hard")
        c.tube((x, y, -0.019), (x, y, -0.012), 0.0085, "gilt")
    hull(c, (0, 0.056, -0.091), (0.03, 0.0085, 0.05), 0.006, "iron", 0.005)
    back(c, 0.005, (0.0295, 0.0405), 0.0225)


def parts(name, c, slide, level):
    """What the player has screwed on: `level` 1 or 2 parts. The weapon under them stays as it is, and so does the hand."""
    if level < 1:
        return
    k = np.cos(np.radians(45))
    if name == "pistol":
        c, s = Slim(c, *SLIM), slide / SLIM[0][1]
        b = 0.0105
        # a brake before the muzzle
        hull(c, (0, b, -0.283), (0.0235, 0.0235, 0.021), 0.012, "plate", 0.005)
        c.tube((0, b, -0.3055), (0, b, -0.285), 0.0112, "hole", "paint")
        for z in (-0.292, -0.277):
            c.limb((-0.014, b + 0.0225, z), (0.014, b + 0.0225, z), 0.0034, 0.0034, "hole", "paint")
            c.limb((-0.0232, b - 0.004, z), (-0.0232, b + 0.013, z), 0.0034, 0.0034, "hole", "paint")
        if level > 1:  # a red heavy slide with a rib
            for x in (-1, 1):
                hull(c, (x * 0.0262, b - 0.0005, -0.158 + s), (0.0034, 0.0125, 0.03), 0.003, "scarlet", 0.0025)
            hull(c, (0, b + 0.0265, -0.138 + s), (0.0068, 0.0045, 0.045), 0.004, "gilt", 0.003)
    elif name == "shotgun":
        b, t = 0.022, -0.021
        # a crown on the muzzle that holds the pellets together
        hull(c, (0, b, -0.4215), (0.0335, 0.0335, 0.0125), 1, "iron", 0.006)
        c.tube((0, b, -0.437), (0, b, -0.42), 0.0175, "hole", "paint")
        for a in range(0, 360, 45):
            x, y = np.cos(np.radians(a)), np.sin(np.radians(a))
            c.limb((x * 0.0275, b + y * 0.0275, -0.43), (x * 0.0255, b + y * 0.0255, -0.45), 0.0062, 0.0024, "gilt", "hard")
        if level > 1:  # a second tube of shells at its left side
            c.tube((-0.034, t + 0.006, -0.39), (-0.034, t + 0.006, -0.185), 0.0125, "scarlet")
            for z in (-0.388, -0.2):
                hull(c, (-0.034, t + 0.006, z), (0.0152, 0.0152, 0.0075), 1, "gilt", 0.005)
            hull(c, (0, 0.0635, -0.12), (0.0085, 0.0045, 0.045), 0.004, "scarlet", 0.003)
    elif name == "rifle":
        b = 0.02
        # a longer barrel in a fourth, bright ring
        hull(c, (0, b, -0.436), (0.0195, 0.0195, 0.022), 1, "iron", 0.005)
        hull(c, (0, b, -0.4555), (0.0232, 0.0232, 0.0062), 1, "gilt", 0.005)
        c.tube((0, b, -0.4625), (0, b, -0.45), 0.0115, "hole", "paint")
        for z in (-0.443, -0.43):
            c.limb((-0.0195 * k - 0.006, b + 0.0195 * k - 0.006, z), (-0.0195 * k + 0.006, b + 0.0195 * k + 0.006, z), 0.003, 0.003, "hole", "paint")
        if level > 1:  # a tank that cools it, on the rails
            c.tube((0, 0.0695, -0.16), (0, 0.0695, -0.075), 0.0112, "volt")
            for z in (-0.16, -0.1175, -0.075):
                hull(c, (0, 0.0695, z), (0.0142, 0.0142, 0.0058), 1, "plate", 0.005)
            pipe = [(-0.006, 0.0695, -0.166), (-0.012, 0.062, -0.185), (-0.012, 0.047, -0.21)]
            for m, n in zip(pipe, pipe[1:]):
                c.limb(m, n, 0.0042, 0.0042, "gilt", "hard")
    elif name == "lance":
        b = 0.02
        # a third prong above
        way = [(0, b + 0.0275, -0.318), (0, b + 0.0295, -0.36), (0, b + 0.022, -0.4), (0, b + 0.0135, -0.422)]
        for i, (m, n) in enumerate(zip(way, way[1:])):
            c.limb(m, n, 0.0108 - i * 0.0018, 0.009 - i * 0.0018, "plate", "hard")
        c.ball(way[-1], 0.0068, "gilt", "hard")
        c.tube((0, b + 0.0284, -0.352), (0, b + 0.0284, -0.362), 0.013, "gilt")
        if level > 1:  # a smaller tank at each side of the large one
            for x in (-1, 1):
                c.tube((x * 0.0285, 0.0585, -0.145), (x * 0.0285, 0.0585, -0.05), 0.0095, "volt")
                for z in (-0.145, -0.05):
                    hull(c, (x * 0.0285, 0.0585, z), (0.0125, 0.0125, 0.006), 1, "gilt", 0.005)
    elif name == "launcher":
        b = 0.022
        # a collar with teeth round the mouth
        hull(c, (0, b, -0.424), (0.0445, 0.0445, 0.0105), 1, "plate", 0.007)
        c.tube((0, b, -0.4375), (0, b, -0.42), 0.0285, "hole", "paint")
        for a in range(0, 360, 60):
            x, y = np.cos(np.radians(a + 30)), np.sin(np.radians(a + 30))
            c.ball((x * 0.037, b + y * 0.037, -0.4335), 0.0052, "gilt", "hard")
        if level > 1:  # three small charges on the bridge
            hull(c, (0, 0.0835, -0.14), (0.0165, 0.0055, 0.062), 0.005, "iron", 0.004)
            for z in (-0.18, -0.14, -0.1):
                c.tube((0, 0.086, z), (0, 0.106, z), 0.0128, "scarlet")
                c.ball((0, 0.107, z), (0.0128, 0.0085, 0.0128), "gilt", "hard")
    elif name == "burner":
        b = 0.022
        # a second, wider mouth round the first
        hull(c, (0, b, -0.421), (0.0465, 0.0465, 0.0085), 1, "plate", 0.0065)
        c.tube((0, b, -0.432), (0, b, -0.41), 0.0345, "hole", "paint")
        for a in range(0, 360, 45):
            x, y = np.cos(np.radians(a)), np.sin(np.radians(a))
            c.limb((x * 0.0405, b + y * 0.0405, -0.427), (x * 0.0375, b + y * 0.0375, -0.445), 0.0052, 0.0026, "iron", "hard")
        if level > 1:  # a third bottle on top of the two
            y = 0.0985
            c.tube((0, y, -0.14), (0, y, -0.045), 0.0145, "gilt")
            for z in (-0.14, -0.045):
                c.ball((0, y, z), (0.0145, 0.0145, 0.0105), "gilt", "hard")
            for z in (-0.118, -0.067):
                hull(c, (0, y, z), (0.0162, 0.0162, 0.0048), 1, "iron", 0.004)
            c.limb((0, y, -0.148), (0, 0.075, -0.18), 0.0045, 0.0045, "plate", "hard")


GUNS = {
    "burner": {"build": burner, "muzzle": (0, 0.022, -0.4215), "barrel": 0.23, "window": (0, 0.066, -0.1), "butt": (0, -0.03, 0.12),
               "frames": [(0, 0, 0), (0.3, 0.004, 1), (0.1, 0.002, 2)], "straight": False, "box": (0.6, 0.87), "hands": []},
    "pistol": {"build": pistol, "muzzle": tuple(Slim(None, *SLIM).p((0, 0.0105, -0.262))), "barrel": 0.2, "window": tuple(Slim(None, *SLIM).p((0.0125, 0.034, -0.094)))},
    "rifle": {"build": rifle, "muzzle": (0, 0.02, -0.4215), "barrel": 0.23, "window": (0.0235, 0.054, -0.115), "butt": (0, -0.03, 0.12)},
    "lance": {"build": lance, "muzzle": (0, 0.02, -0.4215), "barrel": 0.23, "window": (0, 0.066, -0.1), "butt": (0, -0.03, 0.12)},
    "launcher": {"build": launcher, "muzzle": (0, 0.022, -0.4185), "barrel": 0.23, "window": (0, 0.02, -0.1), "butt": (0, -0.03, 0.12)},
    "shotgun": {
        "build": shotgun, "muzzle": (0, 0.022, -0.4215), "barrel": 0.23, "window": (0.0235, 0.058, -0.108), "butt": (0, -0.03, 0.12),
        "frames": [(0, 0, 0), (1.6, 0.012, 0), (0.9, 0.005, 0.011), (1.2, 0.003, 0.03), (1.7, 0.004, 0.05), (2.0, 0.005, 0.062)],
    },
}
LONG = {"arm": (-0.8, -0.5, 0.35), "reach": 0.1, "lift": 24}
HOLDS = {
    "burner": [("L", (0, -0.027, -0.288), LONG, 0)],
    "rifle": [("L", (0, -0.023, -0.312), LONG, 0)],
    "lance": [("L", (0, -0.027, -0.288), LONG, 0)],
    "launcher": [("L", (0, -0.03, -0.306), {**LONG, "reach": 0.104}, 0)],
    "pistol": [("R", (0, -0.064, 0.014), {"arm": (0.62, -0.42, 0.66), "ahead": (-0.208, -0.253, -0.945), "palm": (-0.978, 0.0, 0.208), "reach": 0.07, "lift": 25, "press": 0.002, "big": 1.0, "along": (0.0, 0.22, -1.0)}, 0)],
    "shotgun": [("L", (0, -0.023, PUMP + 0.002), {"arm": (-0.8, -0.5, 0.35), "reach": 0.1, "lift": 24}, 1)],
}
