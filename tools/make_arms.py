"""The weapons in hand for the lamps of the game: python tools/make_arms.py [name ... | fire | icons | look name FILE [frame]]

The shapes are those of make_guns.py. But nothing of the light is in the pictures: each says what a pixel is made of,
and shaders/arms.gdshader lights it with the lamps of the room, their shadows and the flash of the shot. For each
weapon three sheets, its frames side by side, one pixel to a pixel of the room's picture (data/config.json, "arms"):
  NAME.png    colour; alpha 1, or 0.8 where it glows by itself
  NAME_n.png  where it faces: red right, green up; blue: metres from the eye
  NAME_m.png  red: rough; green: metal 1/3, on the outline + 2/3; blue: open to the light (0 in a fold)
With PARTS=1 or 2 before the command: the weapon with its first part, with both: NAME1.png, NAME2.png.
data/arms.json: where the muzzle is, the flash burns, the cases fly out, in pixels from the crosshair.
"""
import copy
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hands  # noqa: E402
import clay  # noqa: E402
import heavy  # noqa: E402
import make_guns as guns  # noqa: E402
from clay import Clay, turn  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets/arms"
CONF = json.loads((ROOT / "data/config.json").read_text(encoding="utf-8"))["arms"]
ROWS = CONF["rows"]
FINE = 2  # pixels of a picture to one of the rows: a sharp screen shows the room at 1080 of them
SCALE = 4
WEAPONS = ["shotgun", "rifle", "pistol", "lance", "launcher", "burner", "cutter"]

# colour, how rough, metal, its surface (see BUMP) and how deep
STUFF = {
    "blued": ("1b1f25", 0.27, 1, "steel", 0.16), "steel": ("5b6167", 0.27, 1, "steel", 0.6), "dark": ("16181b", 0.42, 1, "steel", 0.6), "shine": ("7b8288", 0.2, 1, "steel", 0.3),
    "gun": ("20242a", 0.3, 1, "steel", 0.25), "black": ("060607", 0.8, 0, "", 0), "coat": ("101317", 0.22, 1, "steel", 0.16), "stripe": ("5c0d08", 0.6, 0, "grain", 0.3), "hole": ("020203", 1.0, 0, "", 0), "rubber": ("0d0d0e", 0.85, 0, "grain", 0.5),
    "wood": ("3a1c0e", 0.72, 0, "wood", 0.8), "groove": ("120804", 0.9, 0, "", 0), "shell": ("6a100c", 0.55, 0, "grain", 0.3), "brass": ("8a6326", 0.3, 1, "steel", 0.4),
    "skin": ("17181b", 0.7, 0, "glove", 0.9), "nail": ("17181b", 0.7, 0, "glove", 0.9), "cuff": ("111214", 0.8, 0, "weave", 0.7), "cloth": ("1a1f18", 0.92, 0, "folds", 1.0), "seam": ("08090a", 0.9, 0, "", 0),
    "scarlet": ("8c140c", 0.45, 0, "grain", 0.4), "hot": ("ff8a2a", 0.5, 0, "", 0), "tooth": ("a9b0b4", 0.18, 1, "", 0),
    "slide": ("0d0f12", 0.46, 1, "steel", 0.5), "plasma": ("147c9a", 0.4, 0, "", 0), "volt": ("65e8fe", 0.4, 0, "", 0), "spent": ("04181e", 0.25, 0, "", 0), "drab": ("1b2013", 0.5, 0, "steel", 0.8), "yellow": ("8a5a08", 0.5, 0, "grain", 0.4),
}
STUFF["orange"] = ("c4500c", 0.3, 0, "steel", 0.3)  # the paint of the cutter
STUFF |= {  # the hands of tools/hands.py: the first three have their colours in the model
    "flesh": ("7a5540", 0.5, 0, "", 0), "leather": ("17181b", 0.6, 0, "", 0), "sleeve": ("1a1f18", 0.92, 0, "", 0),
    "shell_pad": ("15171a", 0.34, 0, "grain", 0.35), "strap": ("0e0f11", 0.8, 0, "weave", 0.5),
}
GLOWS = ("hot", "plasma", "volt")
FORE = (-0.93, -0.12, 0.35)  # the way the left forearm goes, as the eye sees it


def _lean():
    yaw, pitch, roll = CONF["own"]["cutter"]["pose"]
    aim = turn("z", roll) @ turn("y", yaw) @ turn("x", pitch)
    return aim.T @ turn("z", 30) @ aim


LEAN = _lean()  # the arm of the cutter has a bend, so that both hands are in sight while the disc keeps its slant


def leaned(p):
    bend = np.array((0.006, 0.03, -0.215))
    return LEAN @ (np.array(p, float) - bend) + bend


# hand, the middle of what it holds, half as wide as that is, where the fingers point, where the palm looks, the forearm
# (as the eye sees it), the thumb before it bends (degrees), 1 if it goes with the bolt
HOLDS = {
    "shotgun": [("L", (0, -0.0095, guns.PUMP + 0.004), {"arm": FORE, "reach": 0.1, "lift": 20}, 1)],
    "rifle": [("L", (0, -0.0135, -0.303), {"arm": FORE, "reach": 0.092, "lift": 20}, 0)],
    "lance": [("L", (0, -0.0135, -0.299), {"arm": FORE, "reach": 0.096, "lift": 20}, 0)],
    "launcher": [("L", (0, -0.0165, -0.317), {"arm": FORE, "reach": 0.104, "lift": 20}, 0)],
    "pistol": [("R", (0, -0.08, -0.012), {"arm": (0.16, -0.26, 0.95), "ahead": (0, 0.06, -1), "palm": (-1, 0, 0), "reach": 0.086, "lift": 20}, 0)],
    "cutter": [("R", leaned((0.0, 0.004, 0.004)), {"ahead": LEAN @ (0.0, 0.12, -1), "palm": LEAN @ (-1, 0, 0), "reach": 0.08, "lift": 22}, 0),
               ("L", leaned((-0.134, -0.044, -0.165)), {"ahead": LEAN @ (0.5, 0.42, -0.8), "palm": LEAN @ (0, -0.9, -0.42), "reach": 0.086, "lift": 42}, 0)],
}
STUFF |= heavy.STUFF
HOLDS |= heavy.HOLDS
HANDS = {}  # (weapon, frame) -> the hands as they lie there
SLEEVE = {"shotgun": (-0.93, -0.12, 0.35), "rifle": (-0.93, -0.12, 0.35), "lance": (-0.93, -0.12, 0.35), "launcher": (-0.93, -0.12, 0.35)}  # the way the forearm goes, where it differs: so near the eye its folds are to be seen
guns.BAYER = np.zeros_like(guns.BAYER)  # the flash has no pattern of dots either


def waves(p, f, twist=2.0):
    x, y, z = p[:, 0] * f, p[:, 1] * f, p[:, 2] * f
    return np.sin(x + twist * np.sin(y * 0.7 + 1.3)) * np.sin(y + twist * np.sin(z * 0.8 + 0.4)) * np.sin(z + twist * np.sin(x * 0.6 + 2.1))


def folds(p, arm):
    """Cloth lies in rings round an arm that bends, deeper near the wrist."""
    way, wrist = arm
    along = (p - wrist) @ way
    side = np.cross(way, (0, 1, 0))
    a = (p - wrist) @ side
    big = np.sin(along * 125 + 2.2 * np.sin(a * 42 + 0.6) + 1.3 * np.sin(along * 38))
    return 0.75 * np.sign(big) * np.abs(big) ** 0.7 + 0.3 * np.sin(along * 260 + a * 90) + 0.08 * waves(p, 900)


BUMP = {  # how high a surface is, -1 .. 1; metres of its deepest part
    "steel": (lambda p, arm: 0.5 * waves(p, 260) + 0.35 * np.sin(p[:, 0] * 1900 + 3 * np.sin(p[:, 2] * 60)) * (waves(p, 70) > 0.1) - 0.7 * (waves(p, 210, 3) > 0.86), 0.00035),
    "grain": (lambda p, arm: waves(p, 700), 0.0003),
    "wood": (lambda p, arm: np.sin(p[:, 1] * 2100 + 2.5 * np.sin(p[:, 2] * 34 + p[:, 0] * 60) + p[:, 0] * 900) * 0.45 + 0.4 * waves(p * (1, 1, 0.12), 420) + 0.25 * waves(p, 90), 0.0003),
    "glove": (lambda p, arm: 0.3 * waves(p, 900) + 0.7 * waves(p, 95, 3), 0.0008),
    "weave": (lambda p, arm: np.sin(((p - arm[1]) @ arm[0]) * 700), 0.0006),
    "folds": (folds, 0.005),
}


def cutter(c, phase):
    """A hand saw for metal: a bare toothed disc on a short arm, an engine with a grip like the pistol's,
    painted orange. `phase`: how far the disc has turned, in teeth."""
    mid, r, n = np.array((-0.012, 0.03, -0.335)), 0.128, 18
    c.tube(mid - (0.0022, 0, 0), mid + (0.0022, 0, 0), r - 0.012, "gun")
    c.tube(mid - (0.0026, 0, 0), mid + (0.0026, 0, 0), r - 0.012, "steel", inner=r - 0.026)
    c.tube(mid - (0.0032, 0, 0), mid + (0.0032, 0, 0), r * 0.62, "dark", inner=r * 0.5)
    for i in range(n):
        a = 2 * np.pi * (i + phase) / n
        u, v = np.array((0, np.sin(a), np.cos(a))), np.array((0, np.cos(a), -np.sin(a)))
        c.limb(mid + u * (r - 0.017), mid + u * r + v * 0.012, 0.0085, 0.0022, "tooth", "hard")
    for a in np.linspace(0, 2 * np.pi, 5)[:4] + 2 * np.pi * phase / n:
        c.ball(mid + np.array((-0.004, np.sin(a) * 0.052, np.cos(a) * 0.052)), 0.007, "black", "paint")
    c.tube(mid - (0.016, 0, 0), mid + (0.02, 0, 0), 0.026, "gun")
    c.tube(mid - (0.02, 0, 0), mid - (0.014, 0, 0), 0.014, "steel")
    c.box((0.006, 0.03, -0.215), (0.0125, 0.024, 0.06), "orange", edge=0.006)
    c.box((-0.0065, 0.03, -0.215), (0.003, 0.0085, 0.05), "gilt", edge=0.001)

    # behind the bend of the arm
    def limb(a, b, *own):
        c.limb(leaned(a), leaned(b), *own)

    def box(at, half, paint, edge):
        c.box(leaned(at), half, paint, edge=edge, rot=LEAN)

    # the engine: a drum with ribs
    box((0.0, 0.028, -0.147), (0.031, 0.038, 0.034), "orange", 0.012)
    for i in range(4):
        box((0.0, 0.028, -0.172 + i * 0.0165), (0.0345, 0.0405, 0.0042), "gun", 0.006)
    c.tube(leaned((-0.034, 0.034, -0.147)), leaned((-0.042, 0.034, -0.147)), 0.02, "steel")
    c.tube(leaned((-0.041, 0.034, -0.147)), leaned((-0.044, 0.034, -0.147)), 0.0105, "hole", "paint")
    # the loop behind: two arms and the upright grip
    limb((0, 0.068, -0.12), (0, -0.074, -0.12), 0.0115, 0.0115, "gun", "hard")
    limb((0, 0.068, -0.12), (0, 0.072, 0.004), 0.0105, 0.0115, "gun", "hard")
    limb((0, -0.074, -0.12), (0, -0.07, 0.004), 0.0105, 0.0115, "gun", "hard")
    limb((0, 0.068, 0.004), (0, -0.066, 0.004), 0.0158, 0.0158, "rubber", "hard")
    # the bar on its left for the other hand
    limb((0, 0.01, -0.165), (0, -0.044, -0.165), 0.0115, 0.0115, "gun", "hard")
    limb((0, -0.044, -0.165), (-0.078, -0.044, -0.165), 0.0095, 0.0095, "steel", "hard")
    limb((-0.084, -0.044, -0.165), (-0.184, -0.044, -0.165), 0.0148, 0.0148, "rubber", "hard")
    c.tube(leaned((-0.078, -0.044, -0.165)), leaned((-0.084, -0.044, -0.165)), 0.0185, "gun")
    c.tube(leaned((-0.192, -0.044, -0.165)), leaned((-0.199, -0.044, -0.165)), 0.0178, "gun")


def rifle(c, slide):
    """A short automatic: a heavy dark shroud with deep holes round the barrel, a drum on its left, a back that
    runs out smooth like a drop. One red stripe, nothing else on it has a colour."""
    b = 0.016  # the height of the barrel
    # the brake: a thick ring, slots, the bore
    c.tube((0, b, -0.468), (0, b, -0.428), 0.0165, "coat")
    c.tube((0, b, -0.4708), (0, b, -0.4655), 0.0178, "steel", inner=0.0098)
    c.tube((0, b, -0.4712), (0, b, -0.4652), 0.0098, "hole", "paint")
    for i in range(2):
        c.box((-0.0135, b + 0.004, -0.4545 + i * 0.0135), (0.009, 0.0105, 0.0036), "hole", "paint", edge=0.001)
    c.tube((0, b, -0.43), (0, b, -0.38), 0.0105, "steel")
    # the shroud: rings at its ends, three rows of holes, each with a worn lip
    c.tube((0, b, -0.402), (0, b, -0.232), 0.0212, "coat")
    c.tube((0, b, -0.4055), (0, b, -0.3945), 0.0232, "steel")
    c.tube((0, b, -0.249), (0, b, -0.236), 0.0236, "steel")
    for i in range(5):
        z = -0.3795 + i * 0.0275
        for row, a in enumerate((178, 128, 78)):
            at = z + (0.01375 if row == 1 else 0)
            if at > -0.26:
                continue
            x, y = np.cos(np.radians(a)), np.sin(np.radians(a))
            c.limb((x * 0.0208, b + y * 0.0208, at - 0.004), (x * 0.0208, b + y * 0.0208, at + 0.004), 0.0079, 0.0079, "steel", "paint")
            c.limb((x * 0.0212, b + y * 0.0212, at - 0.004), (x * 0.0212, b + y * 0.0212, at + 0.004), 0.0064, 0.0064, "hole", "paint")
    c.box((0, b + 0.0265, -0.4), (0.0034, 0.0085, 0.0062), "dark", edge=0.0014)  # the front sight
    # the fore-end the hand holds
    c.box((0, -0.0135, -0.2952), (0.0152, 0.0145, 0.05), "rubber", edge=0.006)
    # the receiver: one smooth body, higher in the middle, thinner to the back
    line = [((0, 0.013, -0.228), 0.0235), ((0, 0.0155, -0.15), 0.0258), ((0, 0.0145, -0.06), 0.0262), ((0, 0.008, 0.02), 0.0235), ((0, -0.002, 0.1), 0.0175)]
    for (p, r), (q, s) in zip(line, line[1:]):
        c.limb(p, q, r, s, "coat", "hard")
    c.box((0, 0.006, -0.13), (0.0225, 0.021, 0.098), "coat", edge=0.009)
    # the stripe on its left shoulder, over the drum where it is seen; the bolt runs under it
    up = np.array((np.cos(np.radians(128)), np.sin(np.radians(128)), 0))
    for (p, r), (q, t) in zip(line[:3], line[1:4]):
        c.limb(np.array(p) + up * r, np.array(q) + up * t, 0.0034, 0.0034, "stripe", "paint")
    c.box((-0.0245, 0.0045, -0.11), (0.0016, 0.0042, 0.048), "hole", "paint", edge=0.001)
    c.box((-0.027, 0.0045, -0.142 + slide), (0.0065, 0.0044, 0.0078), "steel", edge=0.0018)
    # a low rib along its back, the rear sight grows out of it
    c.box((0, 0.0405, -0.12), (0.0072, 0.0042, 0.1), "dark", edge=0.0024)
    c.limb((0, 0.043, -0.108), (0, 0.0405, -0.03), 0.0098, 0.0055, "coat", "hard")
    c.box((0.0165, 0.0345, -0.15), (0.0085, 0.0045, 0.022), "black", "paint", edge=0.001)  # where the cases fly out
    # the drum behind the hand: dark, ribbed
    d = np.array((-0.0435, 0.008, -0.2015))
    c.box(d + (0.019, 0.002, 0), (0.0125, 0.0135, 0.0165), "dark", edge=0.003)
    c.tube(d + (0, 0, -0.021), d + (0, 0, 0.0185), 0.0256, "dark")
    for z in (-0.025, -0.0065, 0.012):
        c.tube(d + (0, 0, z), d + (0, 0, z + 0.0075), 0.0274, "coat")
    c.tube(d + (0, 0, 0.018), d + (0, 0, 0.0225), 0.0166, "steel", inner=0.0105)
    c.ball(d + (0, 0, 0.0195), 0.0055, "steel", "hard")
    # what the edge of the screen hides
    c.box((0, -0.057, -0.042), (0.0132, 0.045, 0.0235), "rubber", edge=0.004, rot=turn("x", -15))


guns.GUNS["rifle"] = {**guns.GUNS["rifle"], "build": rifle, "window": (0.018, 0.037, -0.15)}
class Repaint:
    """Takes the shapes of a figure of make_guns.py in other materials; what has None is left out."""

    def __init__(self, c, others):
        self.c, self.others = c, others

    def _to(self, shape, before, mat, *more, **own):
        mat = self.others.get(mat, mat)
        if mat:
            getattr(self.c, shape)(*before, mat, *more, **own)

    def box(self, at, half, mat, *more, **own):
        self._to("box", (at, half), mat, *more, **own)

    def ball(self, at, r, mat, *more, **own):
        self._to("ball", (at, r), mat, *more, **own)

    def tube(self, a, b, r, mat, *more, **own):
        self._to("tube", (a, b, r), mat, *more, **own)

    def limb(self, a, b, ra, rb, mat, *more, **own):
        self._to("limb", (a, b, ra, rb), mat, *more, **own)


# Dark metal everywhere, and one thing on each that has a colour: a red line, the light of the charge, a yellow ring.
OTHERS = {
    "pistol": {"gun": "slide", "steel": "dark", "shine": "steel", "lime": None, "cyan": None, "red": "stripe", "wood": "rubber"},
    "lance": {"gun": "coat", "scarlet": "coat", "bone": "dark", "brass": "steel", "amber": None, "lime": None, "hot": "volt", "black": "hole"},
    "launcher": {"gun": "coat", "olive": "drab", "brass": "steel", "scarlet": "dark", "amber": None, "lime": None, "black": "hole"},
}


def repainted(name):
    own = guns.GUNS[name]["build"]

    def build(c, slide):
        own(Repaint(c, OTHERS[name]), slide)
        if name == "pistol":  # its back is what the player sees most: a plate, the pin in it, the hammer below, the red line
            g = guns.Bigger(c, 1.28, (0, -0.026, 0))
            g.box((0, -0.0005, 0.0015 + slide), (0.0098, 0.0098, 0.0014), "dark", edge=0.001)
            g.tube((0, 0.003, 0.0025 + slide), (0, 0.003, 0.0042 + slide), 0.0036, "steel")
            g.tube((0, 0.003, 0.004 + slide), (0, 0.003, 0.0046 + slide), 0.0018, "hole")
            g.box((0, 0.0112, 0.0022 + slide), (0.0072, 0.0011, 0.0012), "stripe", edge=0.0005)
            g.limb((0, -0.0165, 0.001), (0, -0.0085, 0.0062), 0.0034, 0.0042, "steel")
    return build


def right_glove(c, palm, to):
    """The seams of the right glove as they are seen from behind, and the strap round its wrist."""
    for x in (-0.012, 0.03):
        c.tube(palm + (x, 0, 0), palm + (x + 0.0016, 0, 0), 0.075, "seam", "paint")
    c.tube(palm - to * 0.0235, palm - to * 0.022, 0.075, "seam", "paint")
    c.tube(palm + to * 0.0, palm + to * 0.013, 0.06, "rubber", "paint")
    c.limb(palm + (-0.002, 0.0165, -0.012), palm + (0.022, 0.0165, -0.012), 0.0105, 0.0105, "rubber", "hard")  # a pad over the knuckles


for _name in OTHERS:
    guns.GUNS[_name] = {**guns.GUNS[_name], "build": repainted(_name)}
guns.GUNS["cutter"] = {
    "build": cutter, "hands": [(guns.right_hand, 0, {}, (0.2, -0.62, 0.75), 0)], "muzzle": (-0.012, 0.03, -0.463), "barrel": 0.3,
    "window": (0, 0, 0), "butt": (0, 0, 0), "frames": [(0, 0, 0), (0, 0, 0.34), (0, 0, 0.67)],
}
for _n, _g in heavy.GUNS.items():
    guns.GUNS[_n] = {**guns.GUNS.get(_n, {}), **_g}


class View(guns.View):
    """make_guns.View in the pixels of the room's picture; `pose` in the config turns a thing freely instead of along its barrel."""

    def __init__(self, name):
        cam = {**CONF, **CONF["own"].get(name, {})}
        self.muzzle, self.focal, self.far = cam["muzzle"], cam["focal"], cam["distance"]
        self.left, self.top, self.w, self.h = cam["canvas"]
        self.shift = cam.get("shift", (0, 0))  # the finished picture is moved so far on the screen
        x, y = (self.muzzle[0] - 0.5) * ROWS * 16 / 9, (self.muzzle[1] - 0.5) * ROWS
        if "pose" in cam:
            yaw, pitch, roll = cam["pose"]
            self.aim = turn("z", roll) @ turn("y", yaw) @ turn("x", pitch)
        else:
            self.aim = turn("y", cam["turn"]) @ turn("x", np.degrees(np.arctan(y / x * np.sin(np.radians(cam["turn"])))))
        self.at = np.array((x / self.focal * self.far, -y / self.focal * self.far, -self.far)) - self.aim @ np.array(guns.GUNS[name]["muzzle"])


def glove(c, z, aside=0.005):
    """What makes a glove of the hand: seams round the joints of the thumb, a pad on its back, a strap at the wrist."""
    line = [np.array(q) + (-aside, 0, z) for q in ((-0.066, -0.045, 0.03), (-0.0425, -0.0315, 0.0), (-0.0345, -0.0165, -0.0275), (-0.0275, -0.0065, -0.0495), (-0.0245, -0.0025, -0.0645))]
    for a, b, at, r in ((0, 1, 0.55, 0.03), (1, 2, 0.05, 0.03), (1, 2, 0.75, 0.026), (2, 3, 0.45, 0.024), (3, 4, 0.1, 0.022)):
        u = (line[b] - line[a]) / np.linalg.norm(line[b] - line[a])
        m = line[a] + (line[b] - line[a]) * at
        c.tube(m - u * 0.0011, m + u * 0.0011, r, "seam", "paint")
        c.limb(m + u * 0.0045 + (-0.009, 0.004, 0), m + u * 0.0045 + (0.004, 0.009, 0), 0.0085, 0.0075, "skin")
    c.limb(line[1] + (-0.0125, 0.004, 0.004), line[2] + (-0.0085, 0.0035, 0.004), 0.0062, 0.0052, "rubber", "hard")
    c.limb(line[2] + (-0.008, 0.004, -0.006), line[3] + (-0.0065, 0.0035, 0.003), 0.0052, 0.0044, "rubber", "hard")


def hold(name, frames):
    """Lays the hands on a weapon at rest; in the other frames they go with it, but the elbow stays where it is."""
    g, view = guns.GUNS[name], View(name)
    c = Clay({k: "000000" for k in list(guns.PAINT) + [k for k in STUFF if k not in guns.PAINT]})
    g["build"](c, g["frames"][0][2])
    if name == "pistol":  # the thumb keeps out of the way of the slide
        g["build"](c, max(f[2] for f in g["frames"]))
    out = {i: [] for i in frames}
    for side, at, own, goes in HOLDS[name]:
        own = dict(own)
        if "taken" in own:
            h = hands.Taken(side, own["taken"])
            h.lift_thumb(lambda p: c.field(p, 0.0022)[0], (-1, 0, 0))
        else:
            h = None
        arm = view.aim.T @ hands.unit(own.pop("arm")) if "arm" in own else -np.array(own.get("ahead", (0, 0, -1)))
        ahead = own.pop("ahead", -arm)
        h = h or hands.grip(side, lambda p: c.field(p, 0.0022)[0], ahead, own.pop("palm", (0, 1, 0)), at, arm=arm, **own)
        print(name, side, hands.distance(h, lambda p: c.field(p, 0.0022)[0]), {k: round(float(v)) for k, v in h.said.items()})
        elbow = h.joint_at("elbow")
        for i in frames:
            up, back, slide = g["frames"][i]
            pose, m = guns.Pose(up, back, g["butt"]), np.eye(4)
            m[:3, :3], m[:3, 3] = pose.rot, pose.to((0, 0, slide * goes))
            n = copy.copy(h)
            n.turns, n.lay = dict(h.turns), m @ h.lay
            off = np.array(g.get("away", {}).get(str(i), (0, 0, 0)), float) if side == "L" else np.zeros(3)  # the left hand lets go
            n.lay[:3, 3] += off
            n.point_arm(elbow + off * 1.2 - n.joint_at("wrist"))
            out[i].append(n)
    return {(name, i): v for i, v in out.items()}


def take(them):
    HANDS.update(them)


def figure(name, i, with_hands=True):
    """The shapes of a frame, where they are, the pose, and the forearm: its way and its wrist."""
    g = guns.GUNS[name]
    view = View(name)
    slide = g["frames"][i][2]
    up, back, _s = g["frames"][i]
    pose = guns.Pose(up, back, g["butt"])
    c = Clay({k: "000000" for k in list(guns.PAINT) + [k for k in STUFF if k not in guns.PAINT]})
    g["build"](c, slide)
    if name in heavy.GUNS:
        heavy.parts(name, c, slide, PARTS)
    arms = []
    for hand, z, size, to, goes in ([] if name in HOLDS else g["hands"]):
        to = np.array(SLEEVE.get(name, to), float)
        to = view.aim.T @ (np.array(to) / np.linalg.norm(to))
        arms.append((*hand(c, z + slide * goes, to, **size), to, slide * goes))
        if name == "pistol":
            right_glove(c, arms[-1][0], to)
        if hand is guns.left_hand:
            glove(c, z + slide * goes, *([size["wide"] - 0.0152] if name in OTHERS else []))
    c.parts = [((lambda f: lambda p: f(pose.rest(p)))(f), m, k) for f, m, k in c.parts]
    c.balls = [(pose.to(middle), radius) for middle, radius in c.balls]
    arm = (np.array((0, 0, 1.0)), np.zeros(3))
    for palm, wrist, to, gone in arms:
        guns.forearm(c, pose.to(palm), pose.to(wrist), np.array(wrist) - (0, 0, gone) + to * 0.33)
        arm = (to, pose.to(wrist))
    if with_hands:
        for h in HANDS.get((name, i), []):
            hands.armour(c, h)
    return c, view, pose, arm


PARTS = int(os.environ.get("PARTS", 0))  # 1, 2: with what the player has screwed on, see heavy.parts()
LAYERS = 11  # material, colour 3, facing 3, distance, open, rough, metres along the ray


def tile(job):
    """A piece of a frame: for every ray what it met."""
    name, i, scale, rows, cols = job
    c, view, pose, arm = figure(name, i) if name in guns.GUNS else case(name, i)
    keep = []
    for (middle, radius), part in zip(c.balls, c.parts):
        x, y = view.seen(middle)
        r = view.reach(middle, radius)
        if cols.start - r < x - view.left < cols.stop + r and rows.start - r < y - view.top < rows.stop + r:
            keep.append(part)
    c.parts = keep
    w, h = len(cols) * scale, len(rows) * scale
    out = np.zeros((h * w, LAYERS), "float32")
    out[:, 0] = -1
    if any(kind != "paint" for _f, _m, kind in keep):
        look(c, view, pose, arm, scale, rows, cols, out)
    return out.reshape(h, w, LAYERS)


def look(c, view, pose, arm, scale, rows, cols, out):
    w, h = len(cols) * scale, len(rows) * scale
    j, i = np.mgrid[0:h, 0:w].reshape(2, -1)
    v = np.stack([(view.left + cols.start + (i + 0.5) / scale) / view.focal, -(view.top + rows.start + (j + 0.5) / scale) / view.focal, np.full(len(i), -1.0)], 1)
    v = v / np.linalg.norm(v, axis=1)[:, None] @ view.aim
    seen = -view.at @ view.aim
    t = np.full(len(v), view.far * 0.35)
    hit = np.zeros(len(v), bool)
    live, end = np.arange(len(v)), view.far * 1.25
    for _ in range(90):
        if not len(live):
            break
        d, _m = c.field(seen + v[live] * t[live, None], 0.0022)
        near = d < 0.0002
        hit[live[near]] = True
        t[live] += np.where(near, 0, np.maximum(d, 0.0002) * 0.92)
        live = live[~near & (t[live] < end)]
    hit = np.flatnonzero(hit)
    if not len(hit):
        return
    p = seen + v[hit] * t[hit, None]
    d0, m = c.field(p, 0.0022)
    e = 0.0011
    side = np.stack([[c.field(p + s * np.eye(3)[k] * e, 0.0022)[0] for s in (1, -1)] for k in range(3)])
    n = (side[:, 0] - side[:, 1]).T
    n /= np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]
    bend = np.clip((side.sum((0, 1)) - 6 * d0) / e * 0.5, -1, 1)  # an edge or a fold
    m = c.painted(p, m)
    close = np.clip(c.field(p + n * 0.006, 0.0022)[0] / 0.006, 0, 1)
    room = np.clip(c.field(p + n * 0.03, 0.0022)[0] / 0.03, 0, 1)
    open_ = (0.35 + 0.65 * close) * (0.35 + 0.65 * room)
    open_ = np.where(m == c.names.index("hole"), 0.04, open_)  # no lamp shines into it
    cloth = np.isin(m, [c.names.index(x) for x in ("cloth", "cuff", "seam")])
    q = np.where(cloth[:, None], p, pose.rest(p))  # its pattern goes with it
    colour, rough = np.zeros((len(p), 3)), np.zeros(len(p))
    for name in c.names:
        on = m == c.names.index(name)
        if not on.any():
            continue
        shade, r, metal, bump, deep = STUFF[name] if name in STUFF else ("303030", 0.6, 0, "", 0)
        base = np.array([int(shade[k:k + 2], 16) for k in (0, 2, 4)]) / 255
        k, high = np.ones(on.sum()), np.zeros(on.sum())
        if bump:
            f, metres = BUMP[bump]
            s = q[on]
            high = f(s, arm)
            slope = np.stack([f(s + np.eye(3)[a] * 0.0006, arm) - high for a in range(3)], 1) / 0.0006 * metres * deep
            if not cloth[on].any():
                slope = slope @ pose.rot.T
            slope -= (slope * n[on]).sum(1)[:, None] * n[on]
            far = np.linalg.norm(slope, axis=1)
            slope *= (np.minimum(far, 0.75) / np.maximum(far, 1e-9))[:, None]
            nn = n[on] - slope
            n[on] = nn / np.linalg.norm(nn, axis=1)[:, None]
            k = 1 + (0.1 if metal else 0.22) * high
        if name in ("plasma", "volt"):  # a light inside: strong in the middle, faint towards the rim
            k = 0.22 + 0.78 * np.clip(n[on] @ view.aim[2], 0, 1) ** 2.2 + 0.12 * waves(q[on], 150, 3)
        c0 = base * k[:, None]
        rr = np.full(on.sum(), r) + 0.07 * high
        if metal and name not in ("tooth", "shine", "brass"):  # bare metal where hands and holsters rub it, and only there
            worn = np.clip((bend[on] - 0.3) * 2.2, 0, 1) * np.clip(0.55 + 0.9 * waves(q[on], 190, 3), 0, 1)
            c0 = c0 * (1 - worn[:, None]) + np.array((0.5, 0.5, 0.5)) * worn[:, None]
            rr = rr - 0.06 * worn
        if name in ("skin", "nail"):  # seams and rubbed knuckles of the glove
            c0 = c0 * (1 + 0.5 * np.clip(bend[on], 0, 1))[:, None]
        colour[on], rough[on] = np.clip(c0, 0.008, 1), np.clip(rr, 0.12, 1)
    far = np.clip(0.3 - pose.rest(p)[:, 2], 0.12, 1.0)  # as if the eye were where a shoulder holds it
    out[hit, 0] = m
    out[hit, 1:4] = colour
    out[hit, 4:7] = n @ view.aim.T
    out[hit, 7], out[hit, 8], out[hit, 9], out[hit, 10] = far, open_, rough, t[hit]


def dressed(job):
    """Lays the hands over a finished frame of the weapon."""
    name, i, scale, whole = job
    c, view, pose, _arm = figure(name, i, False)
    for h in HANDS[name, i]:
        hands.draw(h, whole, view, scale, lambda p: c.field(p, 0.0022)[0], lambda p: np.clip(0.3 - pose.rest(p)[:, 2], 0.12, 1.0), c.names)
    if name == "cutter" or name in heavy.GUNS:  # their lamps are weaker for the sake of the disc and the pale paint: the gloves are paler instead
        glove = np.isin(whole[..., 0], [c.names.index(x) for x in ("leather", "sleeve", "shell_pad", "strap")])
        whole[glove, 1:4] *= 2.3
    return whole


# the hands are painted as the people of the complex are: five flat tones and a dark line, the same as in tools/scenes/paint.py
TONES = {"sleeve": "080b0a 121a16 1e2a22 2e3d31 4c5f4c", "leather": "050507 0c0d11 16171d 24262e 40444f", "flesh": "33180c 63341f 8a5638 a86f4c c08a64"}
TONES |= {"shell_pad": TONES["leather"], "strap": TONES["leather"]}
TOON = 0.95  # their alpha: the shader gives them broad steps of light


def blurred(v, mask, size):
    """Only among the pixels of the mask."""
    r = int(size * 3)
    k = np.exp(-np.arange(-r, r + 1) ** 2 / (2.0 * size * size))
    line = lambda q: np.convolve(q, k / k.sum(), "same")
    f = lambda q: np.apply_along_axis(line, 1, np.apply_along_axis(line, 0, q))
    return f(np.where(mask, v, 0)) / np.maximum(f(mask.astype(float)), 1e-3)


def painted(colour, face, made, best, far, solid, names):
    kinds = {k: names.index(k) for k in TONES if k in names}
    hand = solid & np.isin(best, list(kinds.values()))
    if not hand.any():
        return
    part = np.full(best.shape, -1)
    for no, (k, i) in enumerate(kinds.items()):
        part[solid & (best == i)] = min(no, 1) if k in ("leather", "shell_pad", "strap") else no
    n = np.dstack([face[..., 0] * 2 - 1, face[..., 1] * 2 - 1])
    up = np.sqrt(np.clip(1 - (n ** 2).sum(2), 0, 1))
    light = (n[..., 0] * -0.42 + n[..., 1] * 0.72 + up * 0.55) * 0.5 + 0.5
    line = np.zeros(hand.shape, bool)
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            if dx * dx + dy * dy > 4:
                continue
            o = lambda q: np.roll(q, (dy, dx), (0, 1))
            line |= hand & (o(np.where(solid, part, -9)) != part)
            line |= hand & o(hand) & (o(far) - far > 0.012)  # a finger before another
    for k, i in kinds.items():
        own = solid & (best == i)
        if not own.any():
            continue
        v = blurred(light * (0.55 + 0.45 * made[..., 2]), own, 2.2)
        tones = np.array([[int(q[j:j + 2], 16) / 255 for j in (0, 2, 4)] for q in TONES[k].split()])
        colour[own, :3] = tones[np.digitize(v[own], (0.34, 0.5, 0.68, 0.84))]
        for q in (0, 1):  # the light sees large shapes, no folds and no grain
            face[..., q] = np.where(own, blurred(face[..., q], own, 3.0), face[..., q])
        made[own] = np.dstack([np.full(own.shape, 0.95), np.zeros(own.shape), 0.6 + 0.4 * blurred(made[..., 2], own, 3.0)])[own]
        colour[own, 3] = TOON
    colour[line, :3] = np.array((6, 7, 11)) / 255


def smaller(a, c, scale):
    """Rays to pixels: a pixel is made of what most of its rays met. No line round it: its outermost pixels face outwards, for the light."""
    h, w = a.shape[0] // scale, a.shape[1] // scale
    b = a.reshape(h, scale, w, scale, LAYERS).transpose(0, 2, 1, 3, 4).reshape(h, w, scale * scale, LAYERS)
    m = b[..., 0].astype(int)
    votes = np.stack([(m == k).sum(2) for k in range(-1, len(c.names))], 2)
    solid = (m >= 0).sum(2) * 2 > scale * scale
    votes[..., 0] = np.where(solid, -1, 99)
    best = votes.argmax(2) - 1
    own = (m == best[..., None]) & solid[..., None]
    mean = (b * own[..., None]).sum(2) / np.maximum(own.sum(2), 1)[..., None]
    n = mean[..., 4:7]
    pad = np.pad(solid, 2)
    x, y, near = np.zeros((h, w)), np.zeros((h, w)), np.zeros((h, w), bool)
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            s = ~pad[2 + dy:2 + dy + h, 2 + dx:2 + dx + w]
            x += s * dx
            y -= s * dy
            near |= s & (abs(dx) + abs(dy) == 1)
    edge = near & solid
    out = np.hypot(x, y)
    to = np.stack([x, y, np.zeros_like(x)], 2) / np.maximum(out, 1e-6)[..., None]
    n = np.where(edge[..., None], n * 0.35 + to * 0.8, n)
    n /= np.maximum(np.linalg.norm(n, axis=2), 1e-9)[..., None]
    glow = np.isin(best, [c.names.index(k) for k in GLOWS])
    metal = np.isin(best, [c.names.index(k) for k in STUFF if STUFF[k][2]])
    colour = np.dstack([mean[..., 1:4], np.where(solid, np.where(glow, 0.8, 1.0), 0.0)])
    face = np.dstack([n[..., 0] * 0.5 + 0.5, n[..., 1] * 0.5 + 0.5, mean[..., 7]])
    made = np.dstack([mean[..., 9], metal / 3 + edge * 2 / 3, mean[..., 8]])
    face[~solid], made[~solid] = (0.5, 0.5, 0), 0
    painted(colour, face, made, best, mean[..., 7], solid, c.names)
    return [Image.fromarray((np.clip(q, 0, 1) * 255 + 0.5).astype("uint8")) for q in (colour, face, made)]


def pictures(jobs, scale, size=None):
    """`jobs`: [(name, frame)]."""
    tiles = {}
    for name, i in jobs:
        view = View(name) if name in guns.GUNS else case(name, 0)[1]
        down, across = ([round(s * k / n) for k in range(n + 1)] for s, n in ((view.h, max(1, view.h // 50)), (view.w, max(1, view.w // 50))))
        tiles[name, i] = [(range(a, b), range(p, q)) for a, b in zip(down, down[1:]) for p, q in zip(across, across[1:])], view
    held = {}
    for name in {n for n, _i in jobs if n in HOLDS}:
        held |= hold(name, [i for n, i in jobs if n == name])
    take(held)
    with ProcessPoolExecutor(int(os.environ.get("WORKERS", 6)), initializer=take, initargs=(held,)) as pool:
        done = iter(pool.map(tile, [(n, i, scale, *t) for n, i in jobs for t in tiles[n, i][0]], chunksize=2))
        out = {}
        for job in jobs:
            parts, view = tiles[job]
            whole = np.zeros((view.h * scale, view.w * scale, LAYERS), "float32")
            for rows, cols in parts:
                whole[rows.start * scale:rows.stop * scale, cols.start * scale:cols.stop * scale] = next(done)
            out[job] = whole
        with_them = [job for job in jobs if job in held]
        for job, whole in zip(with_them, pool.map(dressed, [(*job, scale, out[job]) for job in with_them])):
            out[job] = whole
        for job in jobs:
            out[job] = smaller(out[job], figure(*job)[0] if job[0] in guns.GUNS else case(*job)[0], max(1, scale // FINE))
    return out


class Far:
    """A small thing seen from afar, in the middle of its picture."""

    def __init__(self, size, spin, metres):
        self.left = self.top = -size // 2
        self.w = self.h = size
        self.aim, self.far, self.focal = spin, 30.0, size * metres * 30.0
        self.at = np.array((0, 0, -self.far))

    seen, reach = guns.View.seen, guns.View.reach


def case(name, k):
    """What is thrown out, once round: the shell of the shotgun, the case of the rifle."""
    size, n = CONF["case"]["size"][name], CONF["case"]["frames"]
    c = Clay({k: "000000" for k in list(guns.PAINT) + [k for k in STUFF if k not in guns.PAINT]})
    s = 0.05
    if name == "case_short":  # the pistol's: no neck
        c.tube((-0.5 * s, 0, 0), (0.45 * s, 0, 0), 0.24 * s, "brass")
        c.tube((0.445 * s, 0, 0), (0.455 * s, 0, 0), 0.185 * s, "black")
        c.tube((-0.5 * s, 0, 0), (-0.43 * s, 0, 0), 0.265 * s, "brass")
    elif name == "case":
        c.tube((-0.5 * s, 0, 0), (0.28 * s, 0, 0), 0.165 * s, "brass")
        c.limb((0.26 * s, 0, 0), (0.36 * s, 0, 0), 0.15 * s, 0.115 * s, "brass", "hard")
        c.tube((0.34 * s, 0, 0), (0.52 * s, 0, 0), 0.118 * s, "brass")
        c.tube((-0.5 * s, 0, 0), (-0.45 * s, 0, 0), 0.185 * s, "brass")
        c.tube((0.515 * s, 0, 0), (0.525 * s, 0, 0), 0.085 * s, "black")
    else:
        c.tube((-0.28 * s, 0, 0), (0.52 * s, 0, 0), 0.17 * s, "shell")
        c.tube((-0.5 * s, 0, 0), (-0.25 * s, 0, 0), 0.18 * s, "brass")
        c.tube((-0.5 * s, 0, 0), (-0.45 * s, 0, 0), 0.205 * s, "brass")
        c.tube((0.515 * s, 0, 0), (0.525 * s, 0, 0), 0.125 * s, "black")
    view = Far(size, turn("z", 360 / n * k + 20) @ turn("y", 38), 0.8 / s)
    return c, view, guns.Pose(0, 0, (0, 0, 0)), (np.array((0, 0, 1.0)), np.zeros(3))


def sheet(frames):
    w, h = frames[0].size
    out = Image.new(frames[0].mode, (w * len(frames), h))
    for i, f in enumerate(frames):
        out.paste(f, (i * w, 0))
    return out


def lit(three, lamps=(((-0.5, 0.7, 0.5), (1.0, 0.55, 0.25), 2.6), ((0.8, 0.5, 0.1), (0.3, 0.4, 1.0), 2.0)), faint=(0.02, 0.02, 0.045)):
    """About as shaders/arms.gdshader draws it, for a look without the game."""
    a, f, m = (np.array(q).astype(float) / 255 for q in three)
    n = np.dstack([f[..., 0] * 2 - 1, f[..., 1] * 2 - 1, np.zeros(f.shape[:2])])
    n[..., 2] = np.sqrt(np.clip(1 - n[..., 0] ** 2 - n[..., 1] ** 2, 0, 1))
    c, rough, open_ = a[..., :3] ** 2.2, m[..., 0], m[..., 2]
    edge, metal = m[..., 1] > 0.5, np.mod(m[..., 1], 2 / 3 - 0.01) > 0.2
    out = c * np.array(faint) * open_[..., None]
    for way, colour, k in lamps:
        l_ = np.array(way) / np.linalg.norm(way)
        half = l_ + (0, 0, 1)
        half /= np.linalg.norm(half)
        nl, nh = np.clip(n @ l_, 0, 1), np.clip(n @ half, 0, 1)
        r2 = rough ** 4
        spec = r2 / (np.pi * (nh ** 2 * (r2 - 1) + 1) ** 2) * 0.25
        f0 = np.where(metal[..., None], c * 1.6 + 0.12, 0.04)
        part = c * np.where(metal, 0.15, 1)[..., None] * nl[..., None] / np.pi * 3 + f0 * (spec * nl)[..., None] + (edge * np.clip(n @ l_, 0, 1) ** 2 * 0.12)[..., None]
        out += part * np.array(colour) * k * open_[..., None]
    img = np.dstack([np.clip(out, 0, 1) ** (1 / 2.2), a[..., 3] > 0])
    return Image.fromarray((img * 255).astype("uint8"))


RAMPS = {  # for the panel and the floor, where the kit paints with its shades
    "coat": "0c0e11 15191d 22282d 323a41 48525a 65717a 8a979f b0bcc2", "slide": "0c0e11 15191d 22282d 323a41 48525a 65717a 8a979f b0bcc2", "hole": "020203 050607", "stripe": "3c0a08 6c1610 9c261a c4402c",
    "drab": "0b0d08 161a10 232a19 333c24 465231 5d6b42", "plasma": ("glow", "0b5468 1888a2 36c2d0 86eeee"), "volt": ("glow", "7ceef2 c8ffff"), "spent": "04181e 08303a",
}


class Mirrored(Repaint):
    """The other side of a thing: what it has on its left is seen from the right."""

    def _add(self, f, mat, kind, at, far):
        return self.c._add(lambda p: f(p * (-1, 1, 1)), mat, kind, np.array(at, float) * (-1, 1, 1), far)

    def _to(self, shape, before, mat, *more, **own):
        ends = 2 if shape in ("tube", "limb") else 1
        getattr(self.c, shape)(*(np.array(q, float) * (-1, 1, 1) for q in before[:ends]), *before[ends:], mat, *more, **own)


def shades():
    """Ramps for all the materials of the weapons, where the kit paints with its shades."""
    guns.PAINT.update(RAMPS)
    for mat, (colour, *_) in STUFF.items():  # the others get their shades from their one colour
        if mat not in guns.PAINT:
            c = np.array([int(colour[i:i + 2], 16) for i in (0, 2, 4)], float)
            guns.PAINT[mat] = " ".join("".join("%02x" % int(min(255, q)) for q in c * k + 255 * w) for k, w in ((0.3, 0), (0.55, 0), (0.85, 0.01), (1.2, 0.03), (1.6, 0.06), (2.1, 0.12)))
    return guns.PAINT


def icon(name, w, h, for_lamps=False):
    """A weapon from its right side, as large as the picture allows; `for_lamps`: with its second picture."""
    shades()
    guns.SIDES[name] = (lambda c, slide: guns.GUNS[name]["build"](Mirrored(c, {}), slide), 0, 1.0, (0, 0, 0))
    scale, mid = 100.0, np.array((0, -0.12, -0.12))
    for _ in range(3):  # looked at small first
        guns.SIDES[name] = (*guns.SIDES[name][:2], scale, tuple(mid))
        img = guns.icon(name, (w * 2, h * 4))
        x0, y0, x1, y1 = img.getbbox()
        scale *= min((w - 2) / (x1 - x0), (h - 2) / (y1 - y0))
    guns.SIDES[name] = (*guns.SIDES[name][:2], scale, tuple(mid))
    done = guns.icon(name, (w * 2, h * 4), 1.0, for_lamps)
    done = done if for_lamps else (done,)
    x0, y0, x1, y1 = done[0].getbbox()
    x, y = (x0 + x1 - w) // 2, (y0 + y1 - h) // 2 if not for_lamps else y1 - h
    return [part.crop((x, y, x + w, y + h)) for part in done]


def icons():
    """The row of weapons in the panel and those that lie on the floor, in the materials they have in the hand."""
    order = ("pistol", "shotgun", "rifle", "lance", "launcher", "burner")
    row = Image.new("RGBA", (192 * len(order), 60))
    for i, n in enumerate(order):
        row.paste(icon(n, 192, 60)[0], (i * 192, 0))
        if n != "pistol":
            img, relief = icon(n, 96, 40, True)
            img.save(ROOT / f"assets/sprites/gun_{n}.png")
            relief.save(ROOT / f"assets/sprites/gun_{n}_n.png")
    row.save(ROOT / "assets/ui/weapons.png")


def blaze(size, seed):
    """The flash of a shot: burning gas, white in the middle, long thin tongues and torn edges, sparks that fly ahead."""
    y, x = (np.mgrid[0:size, 0:size] - size / 2 + 0.5) / (size / 2)
    r = np.random.default_rng(seed)
    a, d = np.arctan2(y, x), np.hypot(x, y)
    wave = sum(np.sin(a * k + r.uniform(0, 7) + d * r.uniform(2, 6)) / k for k in (5, 9, 14, 23)) * 0.32
    heat = 1.05 - d / (0.36 + 0.07 * wave)
    count = 5 + seed % 3
    for k in range(count):
        at, far, thin = (k + r.uniform(-0.3, 0.3)) / count * 2 * np.pi + seed, r.uniform(0.55, 0.96), r.uniform(0.05, 0.1)
        along, off = x * np.cos(at) + y * np.sin(at), -x * np.sin(at) + y * np.cos(at)
        off = off + 0.035 * np.sin(along * 14 + k)
        k0 = np.clip(along / far, 0, 1)
        heat = np.maximum(heat, np.where(along > 0, 0.95 * (1 - k0) ** 0.8 - np.abs(off) / (thin * (1.15 - k0)) * 0.55, -1))
    heat += (np.tile(clay.BAYER, (size // 4 + 1, size // 4 + 1))[:size, :size] - 0.5) * 0.12
    tones = np.array([[int(h[i:i + 2], 16) for i in (0, 2, 4)] for h in ("8c2a0a", "d4500e", "f98a1c", "ffbc42", "ffe48c", "fff8dc", "ffffff")])
    out = np.zeros((size, size, 4), "uint8")
    out[..., :3] = tones[np.clip((heat * 1.25 * len(tones)).astype(int), 0, len(tones) - 1)]
    out[..., 3] = np.where(heat > 0.03, 255, 0)
    for _ in range(16):
        q, w, n = r.uniform(0, 2 * np.pi), r.uniform(0.5, 0.95) * size / 2, r.integers(1, 4)
        for i in range(n):  # a short streak
            cx, cy = int(size / 2 + np.cos(q) * (w - i)), int(size / 2 + np.sin(q) * (w - i))
            out[cy:cy + 2, cx:cx + 2] = (*tones[r.integers(2, 6)], 255)
    return Image.fromarray(out)


def main(names):
    if names == ["icons"]:
        return icons()
    if names[:1] == ["look"]:
        name, i = names[1], int((names + [0])[3])
        view = View(name)
        big = Image.new("RGBA", (ROWS * 16 // 9, ROWS), "#3a3648")
        big.alpha_composite(lit(pictures([(name, i)], 1)[name, i]).crop((0, 0, min(view.w, ROWS * 8 // 9 - view.left - view.shift[0]), min(view.h, ROWS // 2 - view.top - view.shift[1]))), (ROWS * 8 // 9 + view.left + view.shift[0], ROWS // 2 + view.top + view.shift[1]))
        return big.convert("RGB").resize((1920, 1080), 0).save(names[2])
    OUT.mkdir(exist_ok=True)
    if names == ["fire"]:
        for name, size in CONF["flash"]["size"].items():
            guns.sheet([guns.volts(size, size * 0.42, seed) if name == "lance" else blaze(size * 2, seed) for seed in (4, 11, 21, 30)]).save(OUT / f"flash_{name}.png")
        n = CONF["case"]["frames"]
        done = pictures([(name, k) for name in CONF["case"]["size"] for k in range(n)], SCALE)
        for name in CONF["case"]["size"]:
            for part, end in enumerate(("", "_n", "_m")):
                sheet([done[name, k][part] for k in range(n)]).save(OUT / f"{name}{end}.png")
        return None
    names = names or WEAPONS
    jobs = [(n, i) for n in names for i in range(len(guns.GUNS[n]["frames"]))]
    done = pictures(jobs, SCALE)
    points = ROOT / "data/arms.json"
    where = json.loads(points.read_text(encoding="utf-8")) if points.exists() else {}
    for n in names:
        g, view = guns.GUNS[n], View(n)
        for part, end in enumerate(("", "_n", "_m")):
            sheet([done[n, i][part] for i in range(len(g["frames"]))]).save(OUT / f"{n}{PARTS or ''}{end}.png")
        if PARTS:
            continue  # it stands where it stood
        shot = figure(n, 1)[2]
        spots = {"muzzle": g["muzzle"], "flash": shot.to(g["muzzle"]), "window": shot.to(g["window"])}
        dx, dy = view.shift
        where[n] = {"canvas": [view.left + dx, view.top + dy, view.w, view.h], **{k: [round(float(q + d), 1) for q, d in zip(view.seen(p), (dx, dy))] for k, p in spots.items()}}
    points.write_text(json.dumps(where, indent="\t") + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main(sys.argv[1:])
