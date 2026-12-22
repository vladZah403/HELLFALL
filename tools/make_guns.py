"""The weapons in hand, all made the same way: python tools/make_guns.py [name ... | icons | fire | look name FILE]

1. a weapon and the hands are sculpted from simple 3D shapes in real metres;
2. a camera sees it, its numbers are in data/config.json, "gun": the middle of
   the screen is where the crosshair is, the muzzle has its place at the lower
   right, the barrel is turned to the left and its line, drawn on, goes through
   the crosshair. The pistol has a camera of its own there, as near and as wide
   as the level's: from afar such a short weapon seems to point at the ceiling;
3. the picture is taken SCALE times too big and made smaller without smoothing;
   only then come the palette, the dither and the outline.
Frames differ by movement alone: the bolt runs back, the muzzle climbs a little.
The push of the recoil, the flash and the flying cases are the hud's. The light
is fixed to the weapon, so its colours change only when the shot lights it up.
"fire" makes the flashes and the cartridge cases, "look" shows the first frame
quickly, with the lines it has to keep to.
"""
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from clay import BAYER, Clay, turn  # noqa: E402
from make_art import outline, rim, sheet  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets/weapons"
SCALE = 3

CONF = json.loads((ROOT / "data/config.json").read_text(encoding="utf-8"))["gun"]
ROWS = CONF["rows"]  # the screen is so many pixels of these pictures high
LEFT, TOP, W, H = CONF["canvas"]  # the part of it a picture shows, from the crosshair

PAINT = {
    "gun": "0b0d0f 191e22 2a3238 3e4951 56636b 72828a 93a3a9 bccace", "shine": "56636b 93a3a9 c4d2d6 eef6f4 ffffff", "black": "030405 07090a 0d1012 15191c 20262a",
    "amber": ("glow", "a05010 ffb02e ffe9a0"), "olive": "0e130a 1f2a14 34431f 4b5e2c 66793b 88994f a9b970",
    "dark": "050607 0d1012 171b1e 24292d 343b40 495258",
    "steel": "1c2024 343c41 525d64 74828a 9aa8ad c2cfd1 e8f0ee", "rubber": "070809 101214 1b1f22 292e32 3b4247",
    "wood": "1c0c05 351a0c 552e16 77451f 9a6030 bc8248", "groove": "0e0603 1f0e06 331a0c 4a2a14 613a1e",
    "blued": "05070a 0c1116 151c23 202932 2e3943 414e58 5f6f79 98aab3", "shell": "4a0a08 841610 b8281a e0483a f0806a", "brass": "4a2e0a 7a5216 aa7a22 d4a236 f2cc62", "red": "3c0a08 6c1610 9c261a c4402c",
    "skin": "3a1a12 5c2e1f 7e4631 9e6146 ba7d5d d29b78 e8bd9c", "nail": "7c4a3a a87460 cc9c86 ecc8b4",
    "seam": "080a05 10140b 191e12 232a18", "cloth": "0c0f08 191e12 282f1c 384228 4b5736 616e48", "cuff": "0d1009 1a2012 29311d 3a4529 4c5936",
    "cyan": ("glow", "0f6f80 2fc0cc 9af6f6 f0ffff"), "lime": ("glow", "3c8a10 8ae02c e4ffa0"),
    "plasma": ("glow", "0b5468 0b5468 0b5468 0b5468 1888a2 36c2d0 86eeee f0ffff"), "hot": ("glow", "7ceef2 c8ffff ffffff"), "spent": "04181e 08303a 0e4a56 1a6a78 3a98a4", "scarlet": "2a0806 52120c 861f12 b5381e d9603a f09a70",
    "yellow": "3e2a04 6e4c08 a87a10 d8a81e f4ce48 fff0a0", "bone": "2a2822 4a473e 6e6a5e 949080 b8b4a2 dcd8c8",
}
SUN = np.array((-0.5, 0.8, 0.42)) / np.linalg.norm((-0.5, 0.8, 0.42))


class Bigger:
    """Adds shapes to a figure `k` times as large, seen from the point `at`."""

    def __init__(self, c, k, at):
        self.c, self.k, self.at = c, k, np.array(at, float)

    def p(self, q):
        return (np.array(q, float) - self.at) * self.k + self.at

    def box(self, at, half, mat, kind="hard", edge=0.001, rot=None):
        self.c.box(self.p(at), np.array(half) * self.k, mat, kind, edge * self.k, rot)

    def tube(self, a, b, r, mat, kind="hard"):
        self.c.tube(self.p(a), self.p(b), r * self.k, mat, kind)

    def ball(self, at, r, mat, kind="hard"):
        self.c.ball(self.p(at), np.array(r) * self.k, mat, kind)

    def limb(self, a, b, ra, rb, mat, kind="hard"):
        self.c.limb(self.p(a), self.p(b), ra * self.k, rb * self.k, mat, kind)


def grip(down, side=0.0, ahead=0.0):
    """A point of the pistol's grip: so far down its middle line, to the right of it, ahead of it."""
    return np.array((side, -0.0261, -0.0315)) + np.array((0, -0.966, 0.259)) * down + np.array((0, -0.259, -0.966)) * ahead


def pistol(c, slide):
    """An automatic 24 cm long. The back of its slide is at 0, the barrel along -z."""
    g = Bigger(c, 1.28, (0, -0.026, 0))
    s = slide
    g.box((0, 0, -0.095 + s), (0.0142, 0.0145, 0.095), "gun", edge=0.003)
    g.box((0, 0.0142, -0.1 + s), (0.0058, 0.0012, 0.08), "steel", edge=0.0005)
    for x in (-1, 1):  # worn, shining edges
        g.box((x * 0.0128, 0.0131, -0.1 + s), (0.0009, 0.0009, 0.084), "shine", edge=0.0004)
        g.box((x * 0.0142, -0.0085, -0.112 + s), (0.0006, 0.0011, 0.068), "steel", edge=0.0003)
        for i in range(6):  # the grooves to pull it by
            g.box((x * 0.0139, 0.0015, -0.0115 - i * 0.0082 + s), (0.0012, 0.0108, 0.0021), "black", edge=0.0004)
    g.box((-0.0143, 0.0035, -0.125 + s), (0.0007, 0.0022, 0.045), "red", edge=0.0003)
    # the window for the cases, the barrel shines in it
    g.box((0.0035, 0.0137, -0.082 + s), (0.0086, 0.0024, 0.0215), "black", edge=0.0006)
    g.tube((0.0035, 0.0128, -0.064 + s), (0.0035, 0.0128, -0.1 + s), 0.0046, "brass" if s < 0.03 else "black")
    g.tube((0, 0.001, -0.197), (0, 0.001, -0.06), 0.0072, "steel")
    for x in (-1, 1):  # the sights
        g.box((x * 0.0062, 0.0192, -0.012 + s), (0.0035, 0.0046, 0.0045), "dark", edge=0.0008)
        g.ball((x * 0.0062, 0.0202, -0.0074 + s), 0.002, "lime")
    g.box((0, 0.019, -0.18 + s), (0.0021, 0.0046, 0.006), "dark", edge=0.0006)
    g.ball((0, 0.0212, -0.1738 + s), 0.002, "lime")
    g.box((0, -0.001, 0.0005 + s), (0.0122, 0.0118, 0.0015), "black", edge=0.001)  # the charge: four strips
    for i in range(4):
        g.box((-0.0084 + i * 0.0056, -0.001, 0.002 + s), (0.0019, 0.0075, 0.001), "cyan", edge=0.0003)
    # the frame, the guard, the trigger
    g.box((0, -0.0195, -0.092), (0.0122, 0.0066, 0.086), "dark", edge=0.002)
    g.box((-0.0122, -0.0175, -0.05), (0.001, 0.0022, 0.013), "steel", edge=0.0005)  # the catch
    g.ball((-0.0122, -0.0195, -0.105), 0.0024, "steel")
    g.box((0, -0.028, -0.145), (0.0095, 0.004, 0.03), "rubber", edge=0.0015)
    ring = [(0, -0.026, -0.094), (0, -0.044, -0.092), (0, -0.051, -0.078), (0, -0.051, -0.056), (0, -0.046, -0.044)]
    for a, b in zip(ring, ring[1:]):
        g.limb(a, b, 0.003, 0.003, "dark")
    g.limb((0, -0.026, -0.068), (0, -0.041, -0.073), 0.0026, 0.0022, "steel")
    # the grip leans back, the end of the magazine shows below the hand
    lean = turn("x", -15)
    c.box(grip(0.038), (0.0132, 0.048, 0.0235), "rubber", edge=0.004, rot=lean)
    c.box(grip(0.04, -0.0128), (0.0032, 0.04, 0.019), "wood", edge=0.002, rot=lean)
    c.box(grip(0.0885, 0, 0.001), (0.0145, 0.0042, 0.0262), "dark", edge=0.0018, rot=lean)


def finger(c, points, r0, r1, nail=None):
    """One smooth finger through its joints."""
    n = len(points) - 1
    for i in range(n):
        a, b = r0 + (r1 - r0) * i / n, r0 + (r1 - r0) * (i + 1) / n
        c.limb(points[i], points[i + 1], a, b, "skin")
    if nail:
        c.ball(nail[0], nail[1], "nail", "paint")


def right_hand(c, _z, to):
    """Round the pistol's grip, as large as the left hand; the forearm goes on from it along `to`, the wrist is straight.
    Three fingers come round the grip from the right, their tips on its left side; the forefinger is on the trigger
    inside the guard, the thumb along the left side of the frame. Returns the palm and the wrist."""
    palm = np.array((0.013, -0.06, 0.004)) + to * 0.046
    for i, (down, side, ahead) in enumerate(((0.002, 0.031, -0.006), (0.027, 0.032, -0.01), (0.0475, 0.031, -0.011), (0.0665, 0.0285, -0.012))):
        big = (1.0, 1.03, 0.98, 0.86)[i]
        k = grip(down, side, ahead)
        c.limb(palm, k, 0.0165, 0.0126 * big, "skin")
        c.ball(k, 0.0134 * big, "skin")
        if i:  # round the front of the grip and back along its left side
            bend, tip = grip(down + 0.001, -0.0225, 0.0285), grip(down + 0.004, -0.0245, 0.0035)
            finger(c, [k, grip(down, 0.0262, 0.0245), grip(down + 0.0005, 0.001, 0.0345), bend], 0.0118 * big, 0.0098 * big)
            c.ball(bend, 0.0104 * big, "skin")
            finger(c, [bend, tip], 0.0098 * big, 0.0088 * big, (tip + np.array((-0.0085, 0.0008, -0.0015)), (0.0034, 0.0056, 0.0072)))
        else:
            finger(c, [k, (0.0285, -0.0325, -0.064), (0.0195, -0.0405, -0.0975), (-0.0025, -0.0445, -0.1035)], 0.0118, 0.0084)
    # the palm behind the grip, its heel, the web over it
    c.limb(palm, grip(0.03, 0.006, -0.03), 0.024, 0.0195, "skin")
    c.limb(palm, grip(0.058, 0.006, -0.031), 0.0235, 0.0185, "skin")
    c.limb(palm + (-0.012, 0.002, -0.004), grip(0.042, -0.006, -0.033), 0.022, 0.0165, "skin")
    base, joint, tip = np.array((-0.0185, -0.0275, -0.0085)), np.array((-0.0285, -0.017, -0.0325)), np.array((-0.0282, -0.0075, -0.0545))
    finger(c, [base + (0.004, 0.0, 0.01), (0.004, -0.0285, 0.008), grip(0.002, 0.027, -0.012)], 0.0115, 0.0115)
    # the ball of the thumb, the thumb, its joint, its nail
    c.limb(palm + (-0.014, 0.012, -0.008), base, 0.0195, 0.0152, "skin")
    finger(c, [base, joint], 0.0146, 0.0112)
    c.ball(joint, 0.0122, "skin")
    finger(c, [joint, joint * 0.5 + tip * 0.5 + (0.0002, 0.0004, 0), tip], 0.0112, 0.0096, (tip + (-0.0066, 0.0046, -0.0012), (0.0062, 0.0058, 0.0086)))
    return palm, palm + to * 0.028


def left_hand(c, z=0.0, to=None, wide=0.0152):
    """Under the fore-end of a long weapon, its middle at `z`, half its width `wide`: it comes from the left, the palm
    below, four fingers up the right side, the thumb ahead along the left side. Returns the palm and the wrist."""
    def at(*q):
        return [(x + np.sign(x) * (wide - 0.0152) * min(1, abs(x) / 0.0245), y, d + z) for x, y, d in q]
    over = (wide - 0.0152) * 1.3  # round something wide the fingers do not reach as high
    wrist = (-0.082, -0.0535, 0.045)
    knuckles = ((-0.0405, -0.0455, -0.037), (-0.0335, -0.052, -0.0155), (-0.0225, -0.053, 0.0055), (-0.016, -0.05, 0.0255))
    for i, k in enumerate(knuckles):
        big = (1.0, 1.03, 0.98, 0.86)[i]
        c.limb(*at((-0.066, -0.0505, 0.034), k), 0.0165, 0.0126 * big, "skin")
        c.ball(at(k)[0], 0.0134 * big, "skin")
        d = k[2] - 0.003
        finger(c, at(k, (0.006, -0.042, d), (0.0275, -0.034, d), (0.0315, -0.012 - over, d - 0.001), (0.026, 0.005 - over * 2, d - 0.002)), 0.0118 * big, 0.0086 * big)
    # the ball of the thumb, the thumb, its joint, its nail
    c.limb(*at((-0.066, -0.045, 0.03), (-0.0425, -0.0315, 0.0)), 0.0185, 0.0152, "skin")
    finger(c, at((-0.0425, -0.0315, 0.0), (-0.0345, -0.0165, -0.0275)), 0.0146, 0.0112)
    c.ball(at((-0.0347, -0.0155, -0.029))[0], 0.0124, "skin")
    finger(c, at((-0.0345, -0.0165, -0.0275), (-0.0275, -0.0065, -0.0495), (-0.0245, -0.0025, -0.0645)), 0.0112, 0.0096,
           (at((-0.0303, 0.0048, -0.0652))[0], (0.0062, 0.0058, 0.0086)))
    return at((-0.066, -0.0505, 0.034), wrist)


def forearm(c, palm, wrist, elbow):
    """The wrist, a rolled cuff, the sleeve: the same on every weapon. It ends behind the edge of the picture."""
    palm, wrist, elbow = (np.array(p, float) for p in (palm, wrist, elbow))
    u = (elbow - wrist) / np.linalg.norm(elbow - wrist)
    c.limb(palm, wrist, 0.026, 0.0245, "skin")
    c.limb(wrist, wrist + u * 0.05, 0.0245, 0.029, "skin")
    c.limb(wrist + u * 0.006, wrist + u * 0.021, 0.0365, 0.0375, "cuff", "hard")
    c.limb(wrist + u * 0.019, elbow, 0.035, 0.056, "cloth", "hard")
    c.tube(wrist + u * 0.0125, wrist + u * 0.0145, 0.05, "seam", "paint")  # the seam of the cuff
    side = np.cross(u, (0, 1, 0))
    for i, at in enumerate((0.045, 0.07, 0.1)):  # folds
        m = wrist + u * at
        tilt = u * 0.012 * (-1) ** i
        c.limb(m - side * 0.026 - tilt + np.array((0, 0.022, 0)), m + side * 0.022 + tilt + np.array((0, 0.026, 0)), 0.0115, 0.009, "cloth", "hard")


def rifle(c, slide):
    """A short automatic: a bare barrel with a tall sight, a shroud with coils, a drum on
    its left, the counter on the back of its rear sight."""
    b = 0.016  # the height of the barrel
    # the brake with its slots, the barrel, the low front sight right on it
    c.box((0, b, -0.4505), (0.0145, 0.0135, 0.0175), "gun", edge=0.004)
    for i in range(3):
        c.box((0, b + 0.0015, -0.4612 + i * 0.0112), (0.03, 0.0078, 0.0028), "black", "paint", edge=0.0008)
        c.box((-0.0015, b + 0.02, -0.4612 + i * 0.0112), (0.0068, 0.02, 0.0028), "black", "paint", edge=0.0008)
    c.tube((0, b, -0.4708), (0, b, -0.4645), 0.0128, "steel")
    c.tube((0, b, -0.44), (0, b, -0.23), 0.0095, "steel")
    c.box((0, b + 0.002, -0.4195), (0.0098, 0.0128, 0.0098), "gun", edge=0.003)
    c.box((0, b + 0.0195, -0.4195), (0.005, 0.0068, 0.0092), "dark", edge=0.0014)
    c.box((0, b + 0.031, -0.4175), (0.0034, 0.0075, 0.0052), "dark", edge=0.001)
    c.ball((0, b + 0.0332, -0.4118), 0.0032, "lime", "hard")
    # the shroud: long slots, coils glint in them
    c.tube((0, b, -0.387), (0, b, -0.23), 0.0166, "gun")
    for z in (-0.393, -0.25):
        c.tube((0, b, z), (0, b, z + 0.0115), 0.0194, "steel")
    for i in range(4):
        z = -0.3625 + i * 0.0325
        for a in (172, 122, 72):
            x, y = np.cos(np.radians(a)) * 0.0166, np.sin(np.radians(a)) * 0.0166
            c.limb((x, b + y, z - 0.0066), (x, b + y, z + 0.0066), 0.0048, 0.0048, "black", "paint")
            for k in (-0.0062, 0.0004, 0.007):
                c.ball((x, b + y, z + k), (0.0034, 0.0034, 0.0018), "brass", "paint")
    # the fore-end
    c.box((0, -0.012, -0.2952), (0.0152, 0.0145, 0.0444), "rubber", edge=0.006)
    for i in range(5):
        c.box((-0.0148, -0.011, -0.331 + i * 0.018), (0.0014, 0.0095, 0.0042), "black", edge=0.0008)
    # the receiver
    c.box((0, 0.013, -0.09), (0.018, 0.0265, 0.15), "gun", edge=0.004)
    c.box((0, 0.013, -0.2415), (0.0192, 0.028, 0.0055), "steel", edge=0.003)
    c.box((0, 0.0395, -0.09), (0.0085, 0.0025, 0.146), "dark", edge=0.001)
    for i in range(17):  # the rail
        c.box((0, 0.043, -0.226 + i * 0.0165), (0.0092, 0.0026, 0.0048), "steel", edge=0.0008)
    for x in (-1, 1):
        c.box((x * 0.0163, 0.0376, -0.09), (0.0014, 0.0014, 0.146), "shine", edge=0.0006)
    # its left side: a red line under the edge, a groove for the bolt, rivets
    c.box((-0.018, 0.0282, -0.088), (0.0014, 0.0034, 0.142), "red", edge=0.0008)
    c.box((-0.018, 0.0185, -0.09), (0.0014, 0.0062, 0.058), "black", edge=0.0006)
    c.box((-0.0215, 0.0185, -0.138 + slide), (0.0052, 0.0045, 0.0085), "steel", edge=0.0014)
    for z in (-0.226, -0.155, 0.045):
        c.ball((-0.0178, 0.008, z), 0.0028, "steel", "hard")
    c.box((0.0115, 0.0385, -0.15), (0.0066, 0.0024, 0.024), "black", edge=0.0006)  # where the cases fly out
    c.limb((0.018, 0.031, -0.125 + slide), (0.032, 0.032, -0.121 + slide), 0.0042, 0.0052, "steel", "hard")
    # the drum behind the left hand
    d = np.array((-0.0405, 0.011, -0.194))
    c.box(d + (0.018, 0.002, 0), (0.0125, 0.0135, 0.0165), "dark", edge=0.003)
    c.tube(d + (0, 0, -0.0225), d + (0, 0, 0.0185), 0.0256, "olive")
    for z in (-0.026, -0.004, 0.0145):
        c.tube(d + (0, 0, z), d + (0, 0, z + 0.006), 0.0272, "dark")
    c.tube(d + (0, 0, 0.018), d + (0, 0, 0.0225), 0.0154, "steel")
    c.ball(d + (0, 0, 0.023), 0.0052, "brass", "hard")
    for i in range(6):
        a = i * np.pi / 3
        c.ball(d + (np.cos(a) * 0.0211, np.sin(a) * 0.0211, 0.02), 0.0032, "brass", "hard")
    # the rear sight: a block on the rail, two posts, the counter on its back
    c.box((0, 0.0635, -0.0935), (0.0148, 0.0195, 0.0165), "gun", edge=0.004)
    c.box((0, 0.064, -0.0768), (0.0132, 0.0168, 0.0016), "dark", edge=0.001)
    c.box((0, 0.0645, -0.0754), (0.0112, 0.0132, 0.0012), "amber", edge=0.0006)
    for i in range(2):
        c.box((-0.0036 + i * 0.0072, 0.0645, -0.0754), (0.0014, 0.02, 0.004), "black", "paint", edge=0.0003)
    c.tube((0.0148, 0.0625, -0.0935), (0.0215, 0.0625, -0.0935), 0.0066, "dark")
    c.tube((0.0215, 0.0625, -0.0935), (0.0325, 0.0625, -0.0935), 0.0098, "steel")
    for x in (-1, 1):
        c.box((x * 0.0095, 0.0865, -0.0885), (0.0038, 0.0072, 0.0048), "dark", edge=0.001)
        c.ball((x * 0.0095, 0.0885, -0.0832), 0.0031, "lime", "hard")
    # what the edge of the screen hides: the back, the guard, the trigger, the grip
    c.box((0, 0.012, 0.0635), (0.017, 0.024, 0.004), "dark", edge=0.002)
    ring = [(0, -0.013, -0.12), (0, -0.044, -0.118), (0, -0.05, -0.1), (0, -0.05, -0.076), (0, -0.045, -0.064)]
    for m, n in zip(ring, ring[1:]):
        c.limb(m, n, 0.0036, 0.0036, "dark", "hard")
    c.limb((0, -0.014, -0.09), (0, -0.04, -0.095), 0.003, 0.0026, "steel", "hard")
    c.box((0, -0.057, -0.042), (0.0132, 0.045, 0.0235), "rubber", edge=0.004, rot=turn("x", -15))


def shotgun(c, slide):
    """A pump gun: blued steel and wood, the tube under the barrel, spare shells on its left side.
    The pump and the bolt come back together, `slide` metres."""
    b, t = 0.0185, -0.0105  # the heights of the barrel and of the tube
    c.tube((0, b, -0.4708), (0, b, -0.2), 0.0122, "blued")
    c.tube((0, b, -0.4708), (0, b, -0.4595), 0.0142, "steel")
    c.box((0, b + 0.0142, -0.332), (0.0036, 0.0018, 0.124), "dark", edge=0.0008)  # the rib on its feet, a low bead
    for i in range(9):
        c.box((0, b + 0.012, -0.447 + i * 0.028), (0.0028, 0.0024, 0.005), "dark", edge=0.0006)
    c.ball((0, b + 0.0178, -0.4525), 0.0044, "brass", "hard")
    c.tube((0, t, -0.452), (0, t, -0.2), 0.0116, "dark")
    c.tube((0, t, -0.4575), (0, t, -0.4425), 0.0136, "steel")
    c.box((0, 0.004, -0.4365), (0.0132, 0.0225, 0.0052), "blued", edge=0.003)  # holds both together
    c.ball((-0.0134, 0.004, -0.4365), 0.0034, "steel", "hard")
    # the pump, its two bars
    p = PUMP + slide
    c.box((0, t + 0.001, p), (0.0205, 0.0182, 0.0635), "wood", edge=0.0105)
    for i in range(8):
        c.box((0, t + 0.001, p - 0.0475 + i * 0.0135), (0.0225, 0.0118, 0.0022), "groove", "paint", edge=0.0006)
    for z in (-0.0635, 0.0635):
        c.box((0, t + 0.001, p + z), (0.0168, 0.0152, 0.0028), "dark", edge=0.0014)
    for x in (-1, 1):
        c.box((x * 0.0128, t + 0.0055, p + 0.107), (0.0017, 0.0036, 0.05), "steel", edge=0.0006)
    # the receiver
    c.box((0, 0.004, -0.136), (0.0195, 0.0335, 0.066), "blued", edge=0.0055)
    c.box((0, 0.004, -0.2015), (0.0207, 0.0345, 0.0042), "steel", edge=0.003)
    c.box((0, 0.0378, -0.131), (0.0042, 0.0012, 0.059), "dark", edge=0.0006)
    for x in (-1, 1):
        c.box((x * 0.0168, 0.0357, -0.133), (0.0013, 0.0013, 0.058), "shine", edge=0.0005)
    c.box((0.0128, 0.0352, -0.148), (0.0078, 0.0045, 0.027), "black", "paint", edge=0.0006)  # where the shells fly out
    if slide < 0.05:
        c.box((0.0128, 0.0368, -0.148 + slide), (0.006, 0.0016, 0.024), "steel", edge=0.0008)
    else:
        c.tube((0.0128, 0.0345, -0.171), (0.0128, 0.0345, -0.131), 0.0058, "shell")
    # spare shells in a strip
    c.box((-0.0205, 0.002, -0.137), (0.0022, 0.0175, 0.062), "rubber", edge=0.001)
    for i in range(5):
        z = -0.186 + i * 0.0245
        c.tube((-0.0318, -0.03, z), (-0.0318, 0.0185, z), 0.0102, "shell")
        c.tube((-0.0318, 0.0178, z), (-0.0318, 0.0268, z), 0.0109, "brass")
        c.tube((-0.0318, 0.0265, z), (-0.0318, 0.0275, z), 0.0042, "steel")
    c.box((-0.0318, -0.007, -0.137), (0.0122, 0.0062, 0.0615), "rubber", edge=0.002)
    # the wood behind it, the guard, the trigger
    c.box((0, 0.0335, -0.066), (0.0085, 0.0035, 0.016), "dark", edge=0.0015)
    c.limb((0, 0.006, -0.074), (0, -0.042, 0.09), 0.0238, 0.0215, "wood", "hard")
    c.limb((0, -0.042, 0.09), (0, -0.075, 0.27), 0.0235, 0.034, "wood", "hard")
    c.box((0, -0.0745, 0.292), (0.019, 0.05, 0.011), "rubber", edge=0.004)
    ring = [(0, -0.028, -0.145), (0, -0.054, -0.14), (0, -0.059, -0.12), (0, -0.057, -0.092), (0, -0.036, -0.075)]
    for m, n in zip(ring, ring[1:]):
        c.limb(m, n, 0.0034, 0.0034, "dark", "hard")
    c.limb((0, -0.028, -0.11), (0, -0.05, -0.116), 0.003, 0.0026, "steel", "hard")


def lance(c, charge):
    """It throws lightning: two prongs, behind them a coil with the light of the charge between its discs, a tank of
    glass on the back of the receiver. `charge`: 0 ready, 1 the moment of the shot, 2 empty, 3 half full again."""
    b = 0.016
    light = ("plasma", "hot", "spent", "plasma")[charge]
    for x in (-1, 1):  # the prongs bend towards each other; their ends are bright and worn
        way = [(x * 0.0242, b, -0.326), (x * 0.0236, b, -0.386), (x * 0.0165, b, -0.436), (x * 0.0098, b, -0.4708)]
        for i, (m, n) in enumerate(zip(way, way[1:])):
            c.limb(m, n, 0.0086 - i * 0.0016, 0.007 - i * 0.0016, "steel", "hard")
        c.ball(way[-1], 0.004, "shine", "hard")
        c.tube((x * 0.0239, b, -0.352), (x * 0.0238, b, -0.36), 0.0112, "brass")
        c.tube((x * 0.0238, b, -0.369), (x * 0.0237, b, -0.375), 0.0106, "brass")
        c.tube((x * 0.0205, b, -0.408), (x * 0.0192, b, -0.4155), 0.0088, "dark")
    if charge != 2:  # what jumps between them
        spark = [(0, b, -0.33), (0.0035, b + 0.002, -0.356), (-0.0042, b - 0.001, -0.38), (0.003, b + 0.002, -0.402), (-0.002, b, -0.424), (0.001, b, -0.442)]
        for i, (m, n) in enumerate(zip(spark, spark[1:])):
            c.limb(m, n, 0.0066 - i * 0.0011, 0.0055 - i * 0.0011, light, "hard")
    # the coil: discs with the light between them, three bars hold it together
    c.tube((0, b, -0.338), (0, b, -0.258), 0.0236, light)
    for i in range(3):
        c.tube((0, b, -0.3115 + i * 0.0225), (0, b, -0.306 + i * 0.0225), 0.0282, "brass")
    c.tube((0, b, -0.3395), (0, b, -0.3315), 0.0302, "steel")
    for a in (168, 318):
        x, y = np.cos(np.radians(a)) * 0.0272, np.sin(np.radians(a)) * 0.0272
        c.limb((x, b + y, -0.334), (x, b + y, -0.256), 0.0032, 0.0032, "dark", "hard")
    # the fore-end for the hand, the collar behind the coil
    c.box((0, -0.0135, -0.302), (0.0165, 0.0125, 0.0465), "rubber", edge=0.006)
    c.box((0, b - 0.002, -0.2515), (0.0268, 0.0312, 0.0098), "steel", edge=0.006)
    for y in (-1, 1):
        c.ball((-0.0262, b - 0.002 + y * 0.0196, -0.2515), 0.0036, "dark", "hard")
    # the receiver: light plates on dark steel, a red one on its left side with the charge behind three slits
    c.box((0, 0.012, -0.095), (0.0205, 0.0275, 0.148), "gun", edge=0.005)
    for x in (-1, 1):
        c.box((x * 0.0212, 0.0175, -0.1645), (0.0028, 0.0158, 0.0545), "scarlet", edge=0.0022)
    for i in range(3):
        c.box((-0.0236, 0.0185, -0.193 + i * 0.0205), (0.0014, 0.0092, 0.0056), "black", edge=0.0008)
        c.box((-0.0243, 0.0185, -0.193 + i * 0.0205), (0.0012, 0.0074, 0.0034), light, edge=0.0006)
    for z in (-0.2135, -0.1155):
        for y in (0.0065, 0.0285):
            c.ball((-0.0239, y, z), 0.0024, "steel", "hard")
    c.box((-0.0212, 0.0175, -0.058), (0.0026, 0.0158, 0.0445), "bone", edge=0.002)
    c.box((-0.0236, 0.0245, -0.06), (0.0012, 0.0024, 0.036), "scarlet", edge=0.0006)
    for i in range(4):
        c.box((-0.0236, 0.0105, -0.09 + i * 0.013), (0.0012, 0.0042, 0.0034), "dark", edge=0.0006)
    # the tank on top: glass full of light in a cradle with three clamps, two pipes run from it to the coil
    c.box((0, 0.0405, -0.128), (0.0125, 0.0042, 0.082), "dark", edge=0.002)
    c.tube((0, 0.0555, -0.196), (0, 0.0555, -0.066), 0.0122, light)
    c.limb((-0.0052, 0.0648, -0.19), (-0.0052, 0.0648, -0.072), 0.0015, 0.0015, "hot" if charge != 2 else "steel", "paint")
    for z in (-0.2, -0.134, -0.068):
        c.tube((0, 0.0555, z), (0, 0.0555, z + 0.0082), 0.0152, "steel")
        c.box((0, 0.0455, z + 0.0041), (0.0145, 0.0072, 0.0041), "steel", edge=0.0012)
    c.ball((0, 0.0555, -0.057), (0.0118, 0.0118, 0.0062), "brass", "hard")
    for x in (-1, 1):
        c.limb((x * 0.0072, 0.0545, -0.2), (x * 0.0142, 0.0435, -0.234), 0.0036, 0.0036, "brass", "hard")
        c.limb((x * 0.0142, 0.0435, -0.234), (x * 0.0142, 0.0405, -0.252), 0.0036, 0.0036, "brass", "hard")
    # a cable hangs along its left side
    rope = [(-0.0215, -0.0085, -0.232), (-0.0335, -0.0185, -0.2), (-0.0355, -0.0225, -0.16), (-0.0325, -0.0195, -0.12), (-0.0215, -0.0095, -0.092)]
    for m, n in zip(rope, rope[1:]):
        c.limb(m, n, 0.0046, 0.0046, "rubber", "hard")
    for z in (-0.232, -0.092):
        c.tube((-0.026, -0.0095, z - 0.006), (-0.026, -0.0095, z + 0.006), 0.0078, "steel")
    # its back with three lamps, the grip
    c.box((0, 0.014, 0.0565), (0.0195, 0.0265, 0.005), "steel", edge=0.003)
    for i, m in enumerate(("scarlet", "amber", "lime")):
        c.ball((-0.0095 + i * 0.0095, 0.0425, 0.018), 0.0042, m, "hard")
    c.box((0, 0.0385, 0.018), (0.0165, 0.0034, 0.0135), "dark", edge=0.0016)
    ring = [(0, -0.013, -0.075), (0, -0.044, -0.073), (0, -0.05, -0.055), (0, -0.05, -0.031), (0, -0.045, -0.019)]
    for m, n in zip(ring, ring[1:]):
        c.limb(m, n, 0.0036, 0.0036, "dark", "hard")
    c.box((0, -0.057, 0.003), (0.0132, 0.045, 0.0235), "rubber", edge=0.004, rot=turn("x", -15))


def launcher(c, turned):
    """Six charges in an olive drum behind a short wide barrel; `turned`: degrees of the drum, 60 to the next charge."""
    b, m = 0.0175, np.array((0, -0.0195, -0.158))  # the height of the barrel, the middle of the drum
    # the barrel: a steel ring at its mouth, holes to cool it, a yellow band
    c.tube((0, b, -0.4708), (0, b, -0.4545), 0.0302, "steel", inner=0.0225)
    c.tube((0, b, -0.4685), (0, b, -0.448), 0.0225, "black")
    c.tube((0, b, -0.4555), (0, b, -0.226), 0.0268, "olive")
    c.tube((0, b, -0.4385), (0, b, -0.4275), 0.0278, "yellow")
    for z in (-0.4445, -0.4215, -0.2465):
        c.tube((0, b, z), (0, b, z + 0.0052), 0.0288, "gun")
    for i in range(3):
        for a in (165, 128, 91):
            x, y = np.cos(np.radians(a)) * 0.0268, np.sin(np.radians(a)) * 0.0268
            z = -0.4 + i * 0.0155
            c.limb((x, b + y, z - 0.002), (x, b + y, z + 0.002), 0.0044, 0.0044, "black", "paint")
    c.box((0, b + 0.0305, -0.4365), (0.0042, 0.0062, 0.0085), "dark", edge=0.0014)  # the front sight
    c.ball((0, b + 0.0385, -0.4325), 0.0034, "lime", "hard")
    # the fore-end for the hand
    c.box((0, -0.0165, -0.318), (0.0182, 0.0115, 0.0485), "rubber", edge=0.006)
    for i in range(5):
        c.box((-0.0178, -0.0155, -0.352 + i * 0.0165), (0.0014, 0.0085, 0.0038), "black", edge=0.0008)
    # the drum turns about its own axis; the bottoms of the charges look back
    for z0, z1, r, mat in ((-0.0585, 0.0535, 0.0498, "olive"), (-0.0635, -0.0545, 0.0522, "gun"), (0.0445, 0.0525, 0.0522, "gun")):
        c.tube(m + (0, 0, z0), m + (0, 0, z1), r, mat)
    for i in range(6):
        a = np.radians(90 + turned + i * 60)
        x, y = np.cos(a), np.sin(a)
        q = m + (x * 0.0312, y * 0.0312, 0)
        c.tube(q + (0, 0, 0.05), q + (0, 0, 0.0565), 0.0158, "brass")
        c.tube(q + (0, 0, 0.056), q + (0, 0, 0.0585), 0.0092, "scarlet")
        c.tube(q + (0, 0, 0.058), q + (0, 0, 0.0602), 0.0036, "shine")
        a += np.radians(30)  # a groove between two charges
        x, y = np.cos(a) * 0.0528, np.sin(a) * 0.0528
        c.limb(m + (x, y, -0.034), m + (x, y, 0.026), 0.0088, 0.0088, "black", "paint")
        c.ball(m + (np.cos(a) * 0.0425, np.sin(a) * 0.0425, 0.0525), 0.0026, "steel", "hard")
    c.tube(m + (0, 0, 0.05), m + (0, 0, 0.066), 0.0088, "steel")
    # the bridge over the drum with the rail and the sight
    c.box((0, 0.0425, -0.156), (0.0102, 0.0062, 0.0905), "gun", edge=0.0024)
    for x in (-1, 1):
        c.box((x * 0.0092, 0.0482, -0.156), (0.0011, 0.0011, 0.088), "shine", edge=0.0005)
    for i in range(9):
        c.box((0, 0.0498, -0.231 + i * 0.0158), (0.0086, 0.0022, 0.0046), "steel", edge=0.0008)
    c.box((-0.0112, 0.0425, -0.2), (0.0012, 0.0034, 0.026), "yellow", edge=0.0006)
    c.box((0, 0.0565, -0.083), (0.0125, 0.0068, 0.0088), "dark", edge=0.002)
    for x in (-1, 1):
        c.box((x * 0.0112, 0.0735, -0.083), (0.0022, 0.0152, 0.0052), "gun", edge=0.001)
    c.box((0, 0.0895, -0.083), (0.0134, 0.0022, 0.0052), "gun", edge=0.001)
    for i in range(3):  # marks for the distance
        c.box((0, 0.0665 + i * 0.0075, -0.083), (0.0092 - i * 0.0022, 0.0009, 0.0012), "amber", edge=0.0004)
    # the frame behind the drum: a narrow post above, the lock below, the stock
    c.box((0, 0.0205, -0.0775), (0.0085, 0.0262, 0.0085), "gun", edge=0.0024)
    c.box((0, -0.0265, -0.0525), (0.0175, 0.0292, 0.0335), "gun", edge=0.005)
    c.box((-0.0178, -0.0225, -0.0525), (0.0014, 0.0068, 0.0205), "steel", edge=0.0008)
    c.ball((-0.0188, -0.0225, -0.0405), 0.0042, "scarlet", "hard")
    c.limb((0, -0.0165, -0.024), (0, -0.0325, 0.16), 0.0168, 0.0168, "steel", "hard")
    c.limb((0, -0.0165, 0.0), (0, -0.0235, 0.074), 0.0205, 0.0205, "rubber", "hard")
    ring = [(0, -0.052, -0.078), (0, -0.075, -0.075), (0, -0.081, -0.058), (0, -0.08, -0.034), (0, -0.07, -0.022)]
    for p, n in zip(ring, ring[1:]):
        c.limb(p, n, 0.0036, 0.0036, "dark", "hard")
    c.box((0, -0.088, -0.012), (0.0132, 0.042, 0.0225), "rubber", edge=0.004, rot=turn("x", -15))


PUMP = -0.343  # the middle of the shotgun's pump at rest
GUNS = {
    "pistol": {
        "build": pistol,
        "hands": [(right_hand, 0, {}, (0.16, -0.26, 0.95), 0)],
        "muzzle": (0, 0.0086, -0.2522),
        "barrel": 0.3,
        "window": (0.0045, 0.026, -0.105),
        "throws": 2,  # the frame in which the case flies out, if it is not the first
        "butt": (0.02, -0.06, 0.1),
        "frames": [(0, 0, 0), (5.5, 0.002, 0.006), (9, 0.004, 0.045), (6.2, 0.003, 0.036), (3.6, 0.002, 0.016), (1.6, 0.001, 0), (0.5, 0, 0)],
        "straight": True,  # a shot throws its muzzle straight up on the screen
        "box": (0.52, 0.64),
    },
    "rifle": {
        "build": rifle,
        "hands": [(left_hand, -0.303, {}, (-0.78, -0.5, 0.38), 0)],  # which, where along the weapon, its size, where the forearm goes as the eye sees it, if it goes with the bolt
        "muzzle": (0, 0.016, -0.4708),
        "barrel": 0.2308,  # from the muzzle to the receiver; a flash lights up the first quarter of it
        "window": (0.0115, 0.041, -0.15),  # where the cases fly out
        "butt": (0, -0.02, 0.14),  # it turns about this
        "frames": [(0, 0, 0), (0.35, 0.002, 0.016), (0.5, 0.003, 0.05)],  # degrees up, metres back, the bolt's way back
        "box": (0.6, 0.87),  # from where to where it is to stand, in parts of the screen's width
    },
    "shotgun": {
        "build": shotgun,
        "hands": [(left_hand, PUMP + 0.004, {"wide": 0.0205}, (-0.78, -0.5, 0.38), 1)],
        "muzzle": (0, 0.0185, -0.4708),
        "barrel": 0.2688,
        "window": (0.0128, 0.04, -0.148),
        "butt": (0, -0.02, 0.14),
        "frames": [(0, 0, 0), (0.8, 0.003, 0), (0.5, 0.001, 0.014), (1.1, 0.002, 0.038), (1.6, 0.003, 0.063), (1.8, 0.004, 0.079)],
        "box": (0.6, 0.87),
    },
    "lance": {
        "build": lance,
        "hands": [(left_hand, -0.299, {"wide": 0.0165}, (-0.78, -0.5, 0.38), 0)],
        "muzzle": (0, 0.016, -0.4708),
        "barrel": 0.2208,
        "window": (0, 0.055, -0.13),
        "butt": (0, -0.02, 0.14),
        "frames": [(0, 0, 0), (0.7, 0.003, 1), (0.4, 0.002, 1), (0.2, 0.001, 2), (0, 0, 3)],  # the last number: its charge
        "glare": (120, 236, 255),
        "box": (0.6, 0.87),
    },
    "launcher": {
        "build": launcher,
        "hands": [(left_hand, -0.317, {"wide": 0.0265}, (-0.78, -0.5, 0.38), 0)],
        "muzzle": (0, 0.0175, -0.4708),
        "barrel": 0.2448,
        "window": (0, 0.02, -0.1),
        "butt": (0, -0.02, 0.14),
        "frames": [(0, 0, 0), (1.3, 0.004, 0), (0.9, 0.003, 14), (0.5, 0.002, 36), (0.1, 0.0005, 54)],  # how far the drum has turned
        "box": (0.6, 0.87),
    },
}
FIRE = ["ffffff", "ffffff", "fff6c0", "ffd860", "ff9a28", "e8601a"]
WARM = np.array((255, 176, 72), float)


class View:
    """Where a weapon stands before the eye: its muzzle where data/config.json wants it, the line of its barrel
    through the middle of the screen. A weapon may have a camera of its own there."""

    def __init__(self, name):
        cam = {**CONF, **CONF["own"].get(name, {})}
        self.muzzle, self.focal, self.far = cam["muzzle"], cam["focal"], cam["distance"]
        x = (self.muzzle[0] - 0.5) * ROWS * 16 / 9
        y = (self.muzzle[1] - 0.5) * ROWS
        up = np.degrees(np.arctan(y / x * np.sin(np.radians(cam["turn"]))))
        self.aim = turn("y", cam["turn"]) @ turn("x", up)
        self.at = np.array((x / self.focal * self.far, -y / self.focal * self.far, -self.far)) - self.aim @ np.array(GUNS[name]["muzzle"])

    def seen(self, p):
        """Pixels from the crosshair."""
        q = self.aim @ np.array(p, float) + self.at
        return q[0] / -q[2] * self.focal, q[1] / q[2] * self.focal

    def reach(self, middle, radius):
        """How many pixels a ball takes up round its middle, at most: far from the crosshair it looks longer."""
        off = np.hypot(*self.seen(middle)) / self.focal
        near = max(0.05, -(self.aim @ middle + self.at)[2] - radius)
        return (radius + 0.02) * self.focal * max(1.1, np.hypot(1, off)) / near


class Pose:
    """How a shot moves the weapon and the hand on it: up about the butt, a little aside, and back."""

    def __init__(self, up, back, butt, side=0.0):
        self.rot, self.butt, self.back = turn("y", side) @ turn("x", up), np.array(butt, float), np.array((0, 0, back), float)

    def to(self, p):
        return self.rot @ (np.array(p, float) - self.butt) + self.butt + self.back

    def rest(self, p):
        return (p - self.butt - self.back) @ self.rot + self.butt


def pose_of(name, i):
    """How frame `i` holds the weapon. To go straight up on the screen the muzzle needs a turn, small as it is."""
    g = GUNS[name]
    up, back, _slide = g["frames"][i]
    side = 0.0
    if g.get("straight"):
        view = View(name)
        for _ in range(6):
            side += (view.seen(Pose(up, back, g["butt"], side).to(g["muzzle"]))[0] - view.seen(g["muzzle"])[0]) / 3
    return Pose(up, back, g["butt"], side)


def tile(job):
    """A piece of one frame, for one of the workers. A coarse look first finds the rays that pass near the weapon."""
    name, i, scale, rows, cols = job
    c, view, pose, fire = sculpt(name, i)
    keep = []
    for (middle, radius), part in zip(c.balls, c.parts):  # the parts that can be seen here, or darken what is
        x, y = view.seen(middle)
        r = view.reach(middle, radius)
        if cols.start - r < x - LEFT < cols.stop + r and rows.start - r < y - TOP < rows.stop + r:
            keep.append(part)
    c.parts = keep
    if not any(kind != "paint" for _f, _m, kind in keep):
        size = (len(rows) * scale, len(cols) * scale)
        return np.zeros(size), np.full(size, -1), np.zeros(size)
    near = None
    if scale > 1:
        wide = range(rows.start - 3, rows.stop + 3), range(cols.start - 3, cols.stop + 3)
        near = trace(c, view, pose, fire, 1, *wide, sketch=True)
        for _ in range(3):
            near[1:] |= near[:-1]
            near[:-1] |= near[1:]
            near[:, 1:] |= near[:, :-1]
            near[:, :-1] |= near[:, 1:]
        near = np.repeat(np.repeat(near[3:-3, 3:-3], scale, 0), scale, 1).ravel()
    return trace(c, view, pose, fire, scale, rows, cols, near)


def pictures(jobs, scale):
    """`jobs`: [(name, frame)]; the work is shared out in tiles."""
    down, across = ([round(size * k / n) for k in range(n + 1)] for size, n in ((H, 5), (W, 10)))
    tiles = [(range(a, b), range(p, q)) for a, b in zip(down, down[1:]) for p, q in zip(across, across[1:])]
    with ProcessPoolExecutor(int(os.environ.get("WORKERS", 6))) as pool:
        done = iter(pool.map(tile, [(n, i, scale, *t) for n, i in jobs for t in tiles], chunksize=2))
    out = {}
    for job in jobs:
        whole = np.zeros((H * scale, W * scale)), np.full((H * scale, W * scale), -1), np.zeros((H * scale, W * scale))
        for rows, cols in tiles:
            for to, piece in zip(whole, next(done)):
                to[rows.start * scale:rows.stop * scale, cols.start * scale:cols.stop * scale] = piece
        img, fire = smaller(*whole, Clay(PAINT), scale, np.array(GUNS[job[0]].get("glare", WARM), float))
        out[job] = outline(img), fire
    return out


def trace(c, view, pose, fire, scale, rows, cols, wanted=None, sketch=False):
    """`fire`: where a flash burns and how far along the weapon it lights; a sketch tells only which rays meet something."""
    w, h = len(cols) * scale, len(rows) * scale
    j, i = np.mgrid[0:h, 0:w].reshape(2, -1)
    v = np.stack([(LEFT + cols.start + (i + 0.5) / scale) / view.focal, -(TOP + rows.start + (j + 0.5) / scale) / view.focal, np.full(len(i), -1.0)], 1)
    v = v / np.linalg.norm(v, axis=1)[:, None] @ view.aim
    seen = -view.at @ view.aim  # the eye in the weapon's space
    t = np.full(len(v), view.far * 0.35)
    mat = np.full(len(v), -1)
    shade = np.zeros(len(v))
    live = np.arange(len(v)) if wanted is None else np.flatnonzero(wanted)
    end = view.far * 1.15
    for _ in range(90):
        if not len(live):
            break
        d, _m = c.field(seen + v[live] * t[live, None], 0.0022)
        near = d < 0.0002
        mat[live[near]] = 0
        t[live] += np.where(near, 0, np.maximum(d, 0.0002) * 0.92)
        live = live[~near & (t[live] < end)]
    if sketch:
        return mat.reshape(h, w) >= 0
    hit = np.flatnonzero(mat == 0)
    p = seen + v[hit] * t[hit, None]
    d0, m = c.field(p, 0.0022)
    n = np.stack([c.field(p + np.eye(3)[k] * 0.0005, 0.0022)[0] - d0 for k in range(3)], 1)
    n /= np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]
    m = c.painted(p, m)
    warm = np.zeros(len(p))
    if fire is not None:  # soft light, it reaches round the edges; the hands stay as they are
        to = np.array(fire[0]) - p
        warm = np.clip(((n * to).sum(1) / np.linalg.norm(to, axis=1) + 1.1) / 1.4, 0, 1) * np.clip(1 - (p[:, 2] - fire[1]) / fire[2], 0, 1) ** 0.5
        warm[np.isin(m, [c.names.index(x) for x in ("skin", "nail", "cloth", "cuff")])] = 0
    room = np.clip(c.field(p + n * 0.012, 0.0022)[0] / 0.012, 0, 1)  # dark where things meet
    arm = np.isin(m, [c.names.index(x) for x in ("cloth", "cuff")])  # the rest moves with the weapon: its light stays
    n = np.where(arm[:, None], n, n @ pose.rot)
    p = np.where(arm[:, None], p, pose.rest(p))
    eye = seen - p
    eye /= np.linalg.norm(eye, axis=1)[:, None]
    facing = np.clip((n * eye).sum(1), 0, 1)
    s = 0.12 + 0.66 * np.clip(n @ SUN, 0, 1) + 0.14 * facing + 0.12 * np.clip(n[:, 1], 0, 1) + 0.12 * np.clip(n[:, 0], 0, 1)
    s *= 0.5 + 0.5 * room
    half = SUN + eye
    half /= np.linalg.norm(half, axis=1)[:, None]
    metal = np.isin(m, [c.names.index(x) for x in ("gun", "steel", "dark", "brass", "shine", "blued")])
    s += np.where(metal, 0.42 * np.clip((n * half).sum(1), 0, 1) ** 30, 0)
    cloth = np.isin(m, [c.names.index(x) for x in ("cloth", "cuff")])
    s += np.where(cloth, 0.05 * np.sin(p[:, 0] * 190 + 3 * np.sin(p[:, 2] * 90)) * np.sin(p[:, 2] * 170 + p[:, 1] * 120), 0)
    wood = m == c.names.index("wood")
    s += np.where(wood, 0.08 * np.sin(p[:, 1] * 900 + 4 * np.sin(p[:, 2] * 130)), 0)
    glow = np.zeros(len(v))
    mat[hit], shade[hit], glow[hit] = m, s, warm
    return shade.reshape(h, w), mat.reshape(h, w), glow.reshape(h, w)


def smaller(shade, mat, glow, c, scale=SCALE, glare=WARM):
    """`scale` x `scale` rays to a pixel. No colours are mixed: a pixel takes the material most of its rays
    met, its shade falls on a step of that palette. Returns the picture and what the flash lights up on it."""
    h, w = H, W
    m = mat.reshape(h, scale, w, scale).transpose(0, 2, 1, 3).reshape(h, w, -1)
    s = shade.reshape(h, scale, w, scale).transpose(0, 2, 1, 3).reshape(h, w, -1)
    votes = np.stack([(m == k).sum(2) for k in range(-1, len(c.names))], 2)
    best = votes.argmax(2) - 1
    own = m == best[..., None]
    g = (glow.reshape(h, scale, w, scale).transpose(0, 2, 1, 3).reshape(h, w, -1) * own).sum(2) / np.maximum(own.sum(2), 1)
    mean = (s * own).sum(2) / np.maximum(own.sum(2), 1)
    dither = np.tile(BAYER, (h // 4 + 1, w // 4 + 1))[:h, :w]
    lit = np.clip(np.floor(g * 4 + dither * 0.8), 0, 3)  # three steps of light
    out, fire = np.zeros((h, w, 4), "uint8"), np.zeros((h, w, 4), "uint8")
    for k, ramp in enumerate(c.ramps):
        on = best == k
        v = np.maximum(mean[on], 0.62) if c.glows[k] else mean[on]
        grain = dither[on] * (0.0 if c.glows[k] else 0.55)
        out[on, :3] = ramp[np.clip(np.floor(v * len(ramp) + grain), 0, len(ramp) - 1).astype(int)]
        out[on, 3] = 255
        warm = ramp[np.clip(np.floor((v + 0.1 * lit[on]) * len(ramp) + grain), 0, len(ramp) - 1).astype(int)]
        part = 0.2 * lit[on, None]
        fire[on, :3] = warm * (1 - part) + glare * part
        fire[on, 3] = np.array((0, 150, 215, 255))[lit[on].astype(int)]
    return Image.fromarray(out), Image.fromarray(fire)


def sculpt(name, i):
    """The figure of one frame, where it is and what its flash lights."""
    g = GUNS[name]
    slide = g["frames"][i][2]
    view, pose = View(name), pose_of(name, i)
    c = Clay(PAINT)
    g["build"](c, slide)
    arms = []
    for hand, z, size, to, goes in g["hands"]:
        to = view.aim.T @ (np.array(to) / np.linalg.norm(to))
        arms.append((*hand(c, z + slide * goes, to, **size), to, slide * goes))
    c.parts = [((lambda f: lambda p: f(pose.rest(p)))(f), m, k) for f, m, k in c.parts]
    c.balls = [(pose.to(middle), radius) for middle, radius in c.balls]
    for palm, wrist, to, gone in arms:  # the elbow stays where it is
        forearm(c, pose.to(palm), pose.to(wrist), np.array(wrist) - (0, 0, gone) + to * 0.27)
    muzzle = pose.to(g["muzzle"])
    return c, view, pose, (muzzle + (0, 0.006, -0.03), muzzle[2], g["barrel"] * 0.25) if i == 1 else None


def burst(size, radius, seed):
    """The flash: a white heart, a few tongues of unlike length, sparks round it."""
    y, x = np.mgrid[0:size, 0:size] - size / 2 + 0.5
    r = np.random.default_rng(seed)
    a, d = np.arctan2(y, x), np.hypot(x, y)
    rim = np.full(a.shape, 0.5)
    count = 6 + seed % 3
    for k in range(count):
        at = (k + r.uniform(-0.25, 0.25)) / count * 2 * np.pi + seed
        off = np.abs((a - at + np.pi) % (2 * np.pi) - np.pi)
        rim = np.maximum(rim, 0.5 + r.uniform(0.2, 0.5) * np.clip(1 - off / r.uniform(0.24, 0.36), 0, 1) ** 1.3)
    v = d / (radius * rim)
    v += (np.tile(BAYER, (size // 4 + 1, size // 4 + 1))[:size, :size]) * 0.13
    colors = np.array([[int(h[i:i + 2], 16) for i in (0, 2, 4)] for h in FIRE])
    out = np.zeros((size, size, 4), "uint8")
    out[..., :3] = colors[np.clip((v * len(colors)).astype(int), 0, len(colors) - 1)]
    out[..., 3] = np.where(v < 1, 255, 0)
    for _ in range(7):
        q, w = r.uniform(0, 2 * np.pi), radius * r.uniform(0.86, 1.12)
        cx, cy = int(size / 2 + np.cos(q) * w), int(size / 2 + np.sin(q) * w)
        out[cy:cy + 2, cx:cx + 2] = (*colors[r.integers(2, 5)], 255)
    return Image.fromarray(out)


def volts(size, radius, seed):
    """The flash of the lance: a white heart and lightning that jumps out of it."""
    r = np.random.default_rng(seed)
    out = Image.new("RGBA", (size, size))
    d, mid = ImageDraw.Draw(out), size / 2
    arcs = []
    for k in range(7):
        a, far = 2 * np.pi * (k + r.uniform(-0.3, 0.3)) / 7 + seed, radius * r.uniform(0.55, 1.1)
        way = [(mid, mid)]
        for i in range(1, 6):
            q, b = far * i / 5, a + r.uniform(-0.34, 0.34)
            way.append((mid + np.cos(b) * q, mid + np.sin(b) * q))
        arcs.append(way)
        if r.random() < 0.6:  # it forks
            b = a + r.choice((-0.8, 0.8))
            arcs.append([way[3], (way[3][0] + np.cos(b) * radius * 0.26, way[3][1] + np.sin(b) * radius * 0.26)])
    for wide, color in ((7, "157a90"), (5, "35c8d4"), (3, "9af6f6"), (1, "ffffff")):
        fill = tuple(int(color[i:i + 2], 16) for i in (0, 2, 4)) + (255,)
        for way in arcs:
            for i, (m, n) in enumerate(zip(way, way[1:])):
                w = wide - i * 0.8 - (2 if len(way) == 2 else 0)
                if w >= 1:
                    d.line([m, n], fill=fill, width=round(w))
        s = radius * 0.17 + wide * 0.9
        d.ellipse([mid - s, mid - s, mid + s, mid + s], fill=fill)
    return out


def flashes():
    for k, (name, size) in enumerate(CONF["flash"]["size"].items()):
        draw = volts if name == "flash_volt" else burst
        sheet([draw(size, size * 0.42, seed + 50 * k) for seed in (4, 11, 21, 30)]).save(OUT / f"{name}.png")


def cases():
    """A cartridge case and a shell that turn over, once round."""
    for name, size in CONF["case"]["size"].items():
        frames = []
        for k in range(CONF["case"]["frames"]):
            c = Clay(PAINT)
            if name == "case_short":  # the pistol's: no neck
                c.tube((-0.5, 0, 0), (0.45, 0, 0), 0.24, "brass")
                c.tube((0.445, 0, 0), (0.455, 0, 0), 0.185, "black")
                c.tube((-0.5, 0, 0), (-0.43, 0, 0), 0.265, "brass")
                c.tube((-0.41, 0, 0), (-0.375, 0, 0), 0.245, "dark")
            elif name == "case":
                c.tube((-0.5, 0, 0), (0.28, 0, 0), 0.165, "brass")
                c.limb((0.26, 0, 0), (0.36, 0, 0), 0.15, 0.115, "brass", "hard")
                c.tube((0.34, 0, 0), (0.52, 0, 0), 0.118, "brass")
                c.tube((0.515, 0, 0), (0.525, 0, 0), 0.085, "black")
                c.tube((-0.5, 0, 0), (-0.45, 0, 0), 0.185, "brass")
                c.tube((-0.435, 0, 0), (-0.41, 0, 0), 0.17, "dark")
            else:  # its red end is open and burnt
                c.tube((-0.28, 0, 0), (0.52, 0, 0), 0.17, "shell")
                c.tube((-0.5, 0, 0), (-0.25, 0, 0), 0.18, "brass")
                c.tube((-0.5, 0, 0), (-0.45, 0, 0), 0.205, "brass")
                c.tube((0.515, 0, 0), (0.525, 0, 0), 0.125, "black")
            c.tube((-0.51, 0, 0), (-0.5, 0, 0), 0.06, "steel")
            spin = turn("z", 360 / CONF["case"]["frames"] * k + 20) @ turn("y", 38)
            frames.append(outline(c.stand(size, size, size * 0.72, 0.0, (spin, np.zeros(3)), melt=0.01, pitch=0.0, grain=0.03, foot=size // 2)))
        sheet(frames).save(OUT / f"{name}.png")


def guides(img, name):
    """The lines a weapon has to keep to: its box, the place of the muzzle, the line of the barrel."""
    big = Image.new("RGB", (ROWS * 16 // 9, ROWS), "#4a4f52")
    cx, cy = big.width // 2, ROWS // 2
    big.paste(img, (cx + LEFT, cy + TOP), img)
    d = ImageDraw.Draw(big)
    for x in GUNS[name]["box"]:
        d.line([(x * big.width, ROWS * 0.6), (x * big.width, ROWS)], "#ff40ff")
    d.line([(big.width * 0.55, 0.62 * ROWS), (big.width * 0.9, 0.62 * ROWS)], "#ff40ff")
    mx, my = np.array(View(name).muzzle) * big.size
    d.line([(cx, cy), (mx, my)], "#ffff40")
    d.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], outline="#ffffff")
    return big


def preview(name, path, i=0):
    """The first frame quickly: one ray to a pixel."""
    img, fire = pictures([(name, i)], 1)[name, i]
    if i == 1:
        img.alpha_composite(fire)
    a = np.array(img)[..., 3] > 0
    ys, xs = np.nonzero(a[: ROWS // 2 - TOP])  # what the screen shows of it
    wide = ROWS * 16 / 9
    print(f"{name}: x {0.5 + (LEFT + xs.min()) / wide:.3f}..{0.5 + (LEFT + xs.max() + 1) / wide:.3f}, "
          f"y {0.5 + (TOP + ys.min()) / ROWS:.3f}..{0.5 + (TOP + ys.max() + 1) / ROWS:.3f} of the screen")
    guides(img, name).crop((300, 180, 640, 360)).resize((1360, 720), 0).save(path)


# for the panel: which place in the row, pixels per metre, the middle and the lowest point of the weapon
SIDES = {"pistol": (pistol, 0, 235, (0, -0.122, -0.12)), "shotgun": (shotgun, 1, 156, (0, -0.157, -0.084)), "rifle": (rifle, 2, 196, (0, -0.103, -0.23)),
         "lance": (lance, 3, 206, (0, -0.103, -0.212)), "launcher": (launcher, 4, 186, (0, -0.134, -0.155))}


def icon(name, size=(128, 40), part=1.0, lit=False):
    """From its right side, the barrel to the right. `lit`: for the lamps of the level, with its second picture."""
    build, _place, scale, middle = SIDES[name]
    c = Clay(PAINT)
    build(c, 0)
    k = 6.0  # the kit's side view is made for things as large as a man
    c.parts = [((lambda f: lambda p: f(p / k) * k)(f), m, kind) for f, m, kind in c.parts]
    img = c.stand(*size, scale * part / k, -90.0, (np.eye(3), -np.array(middle) * k), melt=0.013, pitch=4.0, grain=0.02, lit=lit)
    return (outline(img), rim(c.relief, img)) if lit else outline(img)


def icons():
    path = ROOT / "assets/ui/weapons.png"
    row = Image.open(path).convert("RGBA")
    for name, (_b, place_no, _s, _m) in SIDES.items():
        row.paste(icon(name), (place_no * 128, 0))
    row.save(path)
    for name in ("shotgun", "rifle", "lance", "launcher"):  # as they lie on the floor
        img, relief = icon(name, (96, 40), 0.735, True)
        img.save(ROOT / f"assets/sprites/gun_{name}.png")
        relief.save(ROOT / f"assets/sprites/gun_{name}_n.png")


def main(names):
    if names == ["icons"]:
        return icons()
    if names == ["fire"]:
        flashes()
        return cases()
    if names[:1] == ["look"]:
        return preview(names[1], names[2], int((names + [0])[3]))
    names = names or list(GUNS)
    jobs = [(n, i) for n in names for i in range(len(GUNS[n]["frames"]))]
    done = pictures(jobs, SCALE)
    points = ROOT / "data/guns.json"  # where the flash burns and the cases fly out
    where = json.loads(points.read_text(encoding="utf-8")) if points.exists() else {}
    for n in names:
        g = GUNS[n]
        frames = [done[n, i][0] for i in range(len(g["frames"]))]
        sheet([*frames, done[n, 1][1]]).save(OUT / f"{n}.png")  # the last one: what the flash lights up
        view, shot, out = View(n), pose_of(n, 1), pose_of(n, g.get("throws", 1))
        spots = {"muzzle": g["muzzle"], "flash": shot.to(g["muzzle"]), "window": out.to(g["window"])}
        where[n] = {k: [round(float(v), 1) for v in view.seen(p)] for k, p in spots.items()}
    points.write_text(json.dumps(where, indent="\t") + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main(sys.argv[1:])
