"""Heavy weapons for the hand: short, thick, near the eye, in big plain parts of few colours, so that they read at a glance.
make_arms.py takes their shapes, their paint and where they stand from here; -z ahead, +y up, metres."""

import numpy as np

import make_guns as guns
from clay import turn

STUFF = {  # colour, rough, metal, relief, how deep
    "plate": ("7a8087", 0.5, 0, "steel", 0.7), "iron": ("33383e", 0.5, 0, "steel", 0.6), "enamel": ("414a26", 0.3, 0, "steel", 0.3),
    "gilt": ("a5782c", 0.32, 0, "steel", 0.4), "grip": ("1a1b1e", 0.75, 0, "steel", 0.3), "cartridge": ("8c170e", 0.52, 0, "steel", 0.15),
    "pale": ("4f5762", 0.34, 0, "steel", 0.14),
}
PUMP = -0.318


def hull(c, at, half, corner, mat, edge=0.003, kind="hard"):
    """A long body along the barrel: seen from the front its corners are round by `corner`, its two ends only by `edge`."""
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
    b, s = 0.006, slide  # the height of the barrel
    # the barrel: a round nose that stays where it is when the slide goes back
    hull(c, (0, b, -0.225), (0.0165, 0.0165, 0.034), 1, "iron", 0.004)
    hull(c, (0, b, -0.2535), (0.0195, 0.0195, 0.0085), 1, "gilt", 0.006)
    c.tube((0, b, -0.2632), (0, b, -0.25), 0.0105, "hole", "paint")
    # the slide: one smooth body, a gilt band before its grooves
    hull(c, (0, b, -0.112 + s), (0.0255, 0.0275, 0.112), 0.0135, "pale", 0.007)
    hull(c, (0, b, -0.212 + s), (0.0272, 0.0292, 0.008), 0.015, "iron", 0.006)
    hull(c, (0, b, -0.066 + s), (0.0268, 0.0288, 0.0042), 0.0146, "gilt", 0.004)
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
    c.limb((0.0125, b + 0.0265, -0.108 + s), (0.0125, b + 0.0265, -0.08 + s), 0.0075, 0.0075, "hole", "paint")  # where the cases fly out
    # the sights: a bead ahead, two behind
    hull(c, (0, b + 0.0295, -0.2 + s), (0.0042, 0.005, 0.008), 0.004, "iron", 0.003)
    c.ball((0, b + 0.0365, -0.198 + s), 0.0046, "gilt", "hard")
    for x in (-1, 1):
        hull(c, (x * 0.0105, b + 0.0305, -0.018 + s), (0.005, 0.0065, 0.008), 0.0042, "iron", 0.0035)
        c.ball((x * 0.0105, b + 0.032, -0.0098 + s), 0.0026, "gilt", "hard")
    # its back, which the player sees most: a dark plate, a pin with a gilt ring, the hammer
    hull(c, (0, b, 0.001 + s), (0.0205, 0.0222, 0.0032), 0.0115, "iron", 0.003)
    c.tube((0, b + 0.004, 0.002 + s), (0, b + 0.004, 0.0062 + s), 0.0082, "gilt")
    c.tube((0, b + 0.004, 0.006 + s), (0, b + 0.004, 0.0068 + s), 0.0046, "hole", "paint")
    c.limb((0, -0.024, -0.003), (0, -0.014, 0.0085), 0.0048, 0.0056, "plate", "hard")
    # the frame, the guard, the trigger
    hull(c, (0, -0.027, -0.1375), (0.0205, 0.0115, 0.0835), 0.0085, "iron", 0.006)
    hull(c, (0, -0.027, -0.045), (0.0165, 0.0115, 0.036), 0.0085, "iron", 0.006)
    hull(c, (0, -0.04, -0.186), (0.015, 0.009, 0.03), 0.0075, "grip", 0.006)
    ring = [(0, -0.034, -0.128), (0, -0.056, -0.124), (0, -0.064, -0.106), (0, -0.064, -0.078), (0, -0.056, -0.056)]
    for p, q in zip(ring, ring[1:]):
        c.limb(p, q, 0.0048, 0.0048, "iron", "hard")
    c.limb((0, -0.034, -0.09), (0, -0.053, -0.096), 0.0036, 0.003, "gilt", "hard")
    for x in (-1, 1):
        c.ball((x * 0.0205, -0.026, -0.135), (0.003, 0.005, 0.005), "plate", "hard")
    lean = turn("x", -15)
    c.box(guns.grip(0.045), (0.0142, 0.055, 0.0235), "grip", edge=0.007, rot=lean)
    c.box(guns.grip(0.1025, 0, 0.001), (0.0165, 0.0052, 0.0275), "plate", edge=0.0035, rot=lean)


GUNS = {
    "pistol": {"build": pistol, "muzzle": (0, 0.006, -0.262), "barrel": 0.2, "window": (0.0125, 0.034, -0.094)},
    "shotgun": {
        "build": shotgun, "muzzle": (0, 0.022, -0.4215), "barrel": 0.23, "window": (0.0235, 0.058, -0.108), "butt": (0, -0.03, 0.12),
        "frames": [(0, 0, 0), (1.6, 0.012, 0), (0.9, 0.005, 0.011), (1.2, 0.003, 0.03), (1.7, 0.004, 0.05), (2.0, 0.005, 0.062)],
    },
}
HOLDS = {
    "pistol": [("R", (0, -0.092, 0.001), {"arm": (0.3, -0.42, 0.85), "ahead": (0, 0.06, -1), "palm": (-1, 0, 0), "reach": 0.086, "lift": 52}, 0)],
    "shotgun": [("L", (0, -0.023, PUMP + 0.002), {"arm": (-0.8, -0.5, 0.35), "reach": 0.1, "lift": 24}, 1)],
}
