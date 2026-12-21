"""The weapons in hand, all made the same way: python tools/make_guns.py [name ... | icons]

1. a weapon and the hands are sculpted from simple 3D shapes in real metres;
2. one camera sees them all: the player's eye, a little above and behind, the
   barrel going away towards the middle of the screen;
3. the picture is taken SCALE times too big and made smaller without smoothing;
   only then come the palette, the dither and the outline.
Frames differ by movement alone: the kick turns the arm about its elbow and the
hand with the weapon about the wrist, the slide runs back. The light is fixed
to the weapon, so its colours change only when the shot lights it up.
"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from clay import BAYER, Clay, turn  # noqa: E402
from make_art import outline, sheet  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "assets/weapons"
SCALE = 3

# the camera: the same for every weapon and frame
W, H = 400, 188  # the hud shows the lower 156 rows under the crosshair, the rest is room for the flash
FOCAL = 420.0  # sprite pixels per metre at one metre
ROW = 12  # the frame begins this far below the point the barrel goes to
AIM = 46  # the row of the crosshair in the game

PAINT = {
    "gun": "0b0d0f 191e22 2a3238 3e4951 56636b 72828a 93a3a9 bccace", "shine": "56636b 93a3a9 c4d2d6 eef6f4 ffffff", "black": "030405 07090a 0d1012 15191c 20262a",
    "amber": ("glow", "a05010 ffb02e ffe9a0"), "olive": "0e130a 1f2a14 34431f 4b5e2c 66793b 88994f a9b970",
    "dark": "050607 0d1012 171b1e 24292d 343b40 495258",
    "steel": "1c2024 343c41 525d64 74828a 9aa8ad c2cfd1 e8f0ee", "rubber": "070809 101214 1b1f22 292e32 3b4247",
    "wood": "1c0c05 351a0c 552e16 77451f 9a6030 bc8248", "brass": "4a2e0a 7a5216 aa7a22 d4a236 f2cc62", "red": "3c0a08 6c1610 9c261a c4402c",
    "skin": "3a1a12 5c2e1f 7e4631 9e6146 ba7d5d d29b78 e8bd9c", "nail": "7c4a3a a87460 cc9c86 ecc8b4",
    "cloth": "0c0f08 191e12 282f1c 384228 4b5736 616e48", "cuff": "0d1009 1a2012 29311d 3a4529 4c5936",
    "cyan": ("glow", "0f6f80 2fc0cc 9af6f6 f0ffff"), "lime": ("glow", "3c8a10 8ae02c e4ffa0"),
}
SEEN = np.zeros(3)  # the eye in the figure's own space, at rest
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
    # the grip leans back; it ends inside the hand
    lean = turn("x", -15)
    c.box((0, -0.054, -0.024), (0.0132, 0.036, 0.0235), "rubber", edge=0.004, rot=lean)
    c.box((-0.0128, -0.054, -0.024), (0.0032, 0.03, 0.019), "wood", edge=0.002, rot=lean)


def finger(c, points, r0, r1, nail=None):
    """One smooth finger through its joints."""
    n = len(points) - 1
    for i in range(n):
        a, b = r0 + (r1 - r0) * i / n, r0 + (r1 - r0) * (i + 1) / n
        c.limb(points[i], points[i + 1], a, b, "skin")
    if nail:
        c.ball(nail[0], nail[1], "nail", "paint")


def right_hand(c, elbow):
    """Returns where the forearm goes: from the palm through the wrist to the elbow.
    Round a pistol's grip: the palm behind it on the right, the thumb along the left side."""
    finger(c, [(0.031, -0.04, -0.016), (0.0275, -0.0365, -0.052), (0.0185, -0.0385, -0.079), (0.0065, -0.0425, -0.083)], 0.0108, 0.0082)
    for i, (dy, dz, k) in enumerate(((0, 0, 1.0), (-0.0195, 0.005, 0.97), (-0.038, 0.011, 0.86))):
        y = -0.059 + dy
        finger(c, [(0.032, y + 0.003, -0.012 + dz), (0.0285, y + 0.001, -0.045 + dz), (0.012, y, -0.0605 + dz), (-0.0125, y, -0.0585 + dz),
                   (-0.0225, y - 0.001, -0.042 + dz), (-0.0215, y - 0.002, -0.027 + dz)], 0.0109 * k, 0.0082 * k)
    # the back of the hand
    c.limb((0.03, -0.046, -0.012), (0.0275, -0.098, 0.004), 0.0135, 0.012, "skin")
    c.limb((0.0225, -0.05, 0.012), (0.0215, -0.092, 0.022), 0.0185, 0.018, "skin")
    c.limb((0.014, -0.036, 0.014), (-0.008, -0.036, 0.0115), 0.0105, 0.0105, "skin")  # between thumb and forefinger
    # the thumb
    finger(c, [(0.015, -0.072, 0.034), (-0.0125, -0.043, 0.017), (-0.0235, -0.0325, -0.014), (-0.0215, -0.0305, -0.044)], 0.0125, 0.0082,
           ((-0.0245, -0.0245, -0.043), (0.005, 0.0045, 0.0085)))
    return (0.021, -0.082, 0.026), (0.047, -0.09, 0.053), elbow


def left_hand(c, elbow):
    """Under the fore-end of a long weapon: the palm below, the thumb up its left side."""
    for i, z in enumerate((-0.327, -0.307, -0.287, -0.268)):
        k = (0.95, 1.0, 0.97, 0.86)[i]
        finger(c, [(0.004, -0.053, z), (0.027, -0.045, z), (0.034, -0.022, z), (0.029, 0.0, z - 0.002), (0.02, 0.011, z - 0.003)], 0.0108 * k, 0.0082 * k)
    c.limb((-0.004, -0.052, -0.322), (-0.004, -0.054, -0.268), 0.0155, 0.017, "skin")
    c.limb((-0.02, -0.046, -0.31), (-0.017, -0.053, -0.262), 0.013, 0.0165, "skin")
    finger(c, [(-0.02, -0.052, -0.25), (-0.034, -0.032, -0.272), (-0.0335, -0.011, -0.3), (-0.0285, 0.002, -0.322)], 0.0145, 0.0085,
           ((-0.0345, 0.0045, -0.32), (0.0045, 0.005, 0.0085)))
    return (-0.014, -0.058, -0.262), (-0.043, -0.079, -0.226), elbow


def forearm(c, palm, wrist, elbow):
    """The wrist, a rolled cuff, the sleeve: the same on every weapon. It ends behind the edge of the picture."""
    palm, wrist, elbow = (np.array(p, float) for p in (palm, wrist, elbow))
    u = (elbow - wrist) / np.linalg.norm(elbow - wrist)
    c.limb(palm, wrist, 0.026, 0.0245, "skin")
    c.limb(wrist, wrist + u * 0.05, 0.0245, 0.029, "skin")
    c.limb(wrist + u * 0.006, wrist + u * 0.021, 0.0365, 0.0375, "cuff", "hard")
    c.limb(wrist + u * 0.019, elbow, 0.035, 0.056, "cloth", "hard")
    side = np.cross(u, (0, 1, 0))
    for i, at in enumerate((0.045, 0.07, 0.1)):  # folds
        m = wrist + u * at
        tilt = u * 0.012 * (-1) ** i
        c.limb(m - side * 0.026 - tilt + np.array((0, 0.022, 0)), m + side * 0.022 + tilt + np.array((0, 0.026, 0)), 0.0115, 0.009, "cloth", "hard")


def rifle(c, slide):
    """A short automatic, 57 cm: a shroud with coils, a drum on its left, a counter on its back."""
    # the barrel, the brake, the shroud
    c.tube((0, 0.016, -0.47), (0, 0.016, -0.2), 0.0085, "steel")
    c.box((0, 0.016, -0.448), (0.0135, 0.0125, 0.022), "dark", edge=0.003)
    for i in range(3):
        c.box((0, 0.0175, -0.46 + i * 0.012), (0.0141, 0.0075, 0.0026), "steel", edge=0.0008)
    c.tube((0, 0.016, -0.415), (0, 0.016, -0.2), 0.0195, "gun")
    for z in (-0.418, -0.222):
        c.tube((0, 0.016, z), (0, 0.016, z + 0.012), 0.022, "steel")
    for i in range(6):  # its slots, the coils glint inside
        z = -0.392 + i * 0.028
        for x, y in ((-0.0178, 0.0175), (-0.0095, 0.0325), (0.0095, 0.0325)):
            c.ball((x, y, z), (0.0042, 0.0042, 0.0092), "black", "hard")
            c.ball((x * 1.03, y + (0.0006 if y > 0.02 else 0), z), (0.0031, 0.0031, 0.0052), "brass", "hard")
    c.box((0, -0.02, -0.295), (0.0175, 0.019, 0.066), "rubber", edge=0.005)  # the fore-end
    for i in range(5):
        c.box((-0.0172, -0.02, -0.345 + i * 0.022), (0.0012, 0.013, 0.004), "black", edge=0.0005)
    # the receiver
    c.box((0, 0.013, -0.055), (0.0225, 0.0265, 0.155), "gun", edge=0.004)
    c.box((0, 0.0395, -0.06), (0.0085, 0.0025, 0.14), "dark", edge=0.001)
    for i in range(12):  # the rail
        c.box((0, 0.043, -0.19 + i * 0.0205), (0.0095, 0.0024, 0.0058), "steel", edge=0.0008)
    for x in (-1, 1):
        c.box((x * 0.0205, 0.0375, -0.055), (0.0011, 0.0011, 0.148), "shine", edge=0.0005)
        c.box((x * 0.0062, 0.0525, 0.065), (0.0028, 0.0085, 0.004), "dark", edge=0.001)  # the rear sight
        c.ball((x * 0.0062, 0.055, 0.0692), 0.0021, "lime", "hard")
    c.box((0, 0.043, -0.405), (0.0024, 0.0125, 0.005), "dark", edge=0.0008)  # the front sight
    c.ball((0, 0.0535, -0.4), 0.0024, "lime", "hard")
    # its left side: a plate with a groove for the bolt, a lamp, rivets
    c.box((-0.0225, 0.021, 0.022), (0.0014, 0.0065, 0.048), "black", edge=0.0006)
    c.box((-0.0255, 0.021, -0.008 + slide), (0.0045, 0.0042, 0.011), "steel", edge=0.0012)
    c.box((-0.0225, 0.004, 0.022), (0.0012, 0.0017, 0.062), "red", edge=0.0005)
    for z in (-0.065, 0.075):
        c.ball((-0.0222, 0.032, z), 0.0025, "steel", "hard")
        c.ball((-0.0222, -0.004, z), 0.0025, "steel", "hard")
    c.box((0.009, 0.0385, -0.105), (0.0085, 0.0022, 0.022), "black", edge=0.0006)  # where the cases fly out
    # the drum, no wider than two hands' fingers, close to the receiver: the left hand is seen before it
    d = np.array((-0.0475, 0.0135, -0.082))
    c.box(d + (0.018, 0, 0), (0.012, 0.0125, 0.017), "dark", edge=0.003)
    c.tube(d + (0, 0, -0.021), d + (0, 0, 0.018), 0.0262, "olive")
    for z in (-0.024, -0.003, 0.0145):
        c.tube(d + (0, 0, z), d + (0, 0, z + 0.0055), 0.0276, "dark")
    c.tube(d + (0, 0, 0.018), d + (0, 0, 0.0222), 0.0155, "steel")
    c.ball(d + (0, 0, 0.0226), 0.0046, "brass", "hard")
    for i in range(6):
        a = i * np.pi / 3
        c.ball(d + (np.cos(a) * 0.0213, np.sin(a) * 0.0213, 0.0195), 0.0027, "brass", "hard")
    # the back with its counter
    c.box((0, 0.012, 0.101), (0.021, 0.024, 0.004), "dark", edge=0.002)
    c.box((0, 0.02, 0.1055), (0.0152, 0.0098, 0.0012), "amber", edge=0.0006)
    for i in range(4):
        c.box((-0.0096 + i * 0.0064, 0.02, 0.1068), (0.0012, 0.0066, 0.0008), "black", edge=0.0003)
    for i in range(2):
        c.box((0, 0.002 - i * 0.0065, 0.1055), (0.0145, 0.0016, 0.001), "steel", edge=0.0004)
    # the guard, the trigger, the grip as on the pistol
    ring = [(0, -0.013, -0.1), (0, -0.044, -0.098), (0, -0.05, -0.08), (0, -0.05, -0.056), (0, -0.045, -0.044)]
    for a, b in zip(ring, ring[1:]):
        c.limb(a, b, 0.0036, 0.0036, "dark", "hard")
    c.limb((0, -0.014, -0.07), (0, -0.04, -0.075), 0.003, 0.0026, "steel", "hard")
    c.box((0, -0.057, -0.022), (0.0132, 0.045, 0.0235), "rubber", edge=0.004, rot=turn("x", -15))


# name: the builder, the hands, how far its zero is from the eye, how far it is turned to the left, the muzzle,
# the window for the cases, frames of (degrees about the elbow, degrees about the wrist, metres back, slide, flash in pixels, a case flies)
GUNS = {
    "pistol": (pistol, [(right_hand, (0.2, -0.235, 0.24))], (0.088, -0.15, -0.56), 17.0, (0, 0.0086, -0.252), (0.006, 0.03, -0.1),
               [(0, 0, 0, 0, 0, False), (0.5, 1.5, 0.006, 0.006, 28, False), (1.5, 7.0, 0.012, 0.044, 0, True), (0.7, 2.5, 0.005, 0.0, 0, False), (0, 0, 0, 0, 0, False)]),
    "rifle": (rifle, [(right_hand, (0.19, -0.24, 0.26)), (left_hand, (-0.3, -0.3, 0.02))], (0.11, -0.162, -0.62), 8.5, (0, 0.016, -0.47), (0.009, 0.045, -0.105),
              [(0, 0, 0, 0, 0, False), (0.25, 0.5, 0.008, 0.012, 27, False), (0.4, 1.1, 0.014, 0.046, 0, True), (0.15, 0.4, 0.005, 0.01, 0, False)]),
}
FIRE = ["ffffff", "ffffff", "fff6c0", "ffd860", "ff9a28", "e8601a"]
WARM = np.array((255, 176, 72), float)


def about(rot, pivot):
    """Turns what was sculpted so far."""
    pivot = np.array(pivot, float)

    def wrap(f):
        return lambda p: f((p - pivot) @ rot + pivot)
    return wrap


def look(c, at, rot, pivot, hand, fire):
    """Every ray's shade and material, -1 where it meets nothing. A coarse look first finds
    the rays that pass near the weapon."""
    _s, met, _w = trace(c, at, rot, pivot, hand, fire, 1, None)
    near = met >= 0
    for _ in range(3):
        near[1:] |= near[:-1]
        near[:-1] |= near[1:]
        near[:, 1:] |= near[:, :-1]
        near[:, :-1] |= near[:, 1:]
    return trace(c, at, rot, pivot, hand, fire, SCALE, np.repeat(np.repeat(near, SCALE, 0), SCALE, 1))


def trace(c, at, rot, pivot, hand, fire, scale, wanted):
    """`rot` about `pivot` puts the figure before the eye, `hand` = (rotation, pivot) of the wrist,
    `fire` is where a flash burns, in the figure's own space."""
    w, h = W * scale, H * scale
    j, i = np.mgrid[0:h, 0:w].reshape(2, -1)
    v = np.stack([((i + 0.5) / scale - W / 2) / FOCAL, -(ROW + (j + 0.5) / scale) / FOCAL, np.full(len(i), -1.0)], 1)
    v /= np.linalg.norm(v, axis=1)[:, None]
    pivot = np.array(pivot, float)
    # a point p of the weapon is seen at rot (p - pivot) + pivot + at
    o = np.tile((-np.array(at) - pivot) @ rot + pivot, (len(v), 1))
    v = v @ rot
    t = np.full(len(v), 0.12)
    mat = np.full(len(v), -1)
    shade = np.zeros(len(v))
    live = np.arange(len(v)) if wanted is None else np.flatnonzero(wanted)
    for _ in range(90):
        if not len(live):
            break
        d, _m = c.field(o[live] + v[live] * t[live, None], 0.0022)
        near = d < 0.0002
        mat[live[near]] = 0
        t[live] += np.where(near, 0, np.maximum(d, 0.0002) * 0.92)
        live = live[~near & (t[live] < 1.1)]
    if wanted is None:
        return shade, mat.reshape(h, w), shade
    hit = np.flatnonzero(mat == 0)
    p = o[hit] + v[hit] * t[hit, None]
    d0, m = c.field(p, 0.0022)
    n = np.stack([c.field(p + np.eye(3)[k] * 0.0005, 0.0022)[0] - d0 for k in range(3)], 1)
    n /= np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]
    m = c.painted(p, m)
    warm = np.zeros(len(p))
    if fire is not None:  # soft light, it reaches round the edges
        to = np.array(fire) - p
        far = np.linalg.norm(to, axis=1)
        warm = np.clip(((n * to).sum(1) / far + 0.75) / 1.75, 0, 1) / (1 + (far / 0.23) ** 2) * 1.35
    room = np.clip(c.field(p + n * 0.012, 0.0022)[0] / 0.012, 0, 1)  # dark where things meet
    arm = np.isin(m, [c.names.index(x) for x in ("cloth", "cuff")])  # the rest moves with the wrist: its light stays
    n = np.where(arm[:, None], n, n @ hand[0])
    p = np.where(arm[:, None], p, (p - hand[1]) @ hand[0] + hand[1])
    eye = SEEN - p  # as it is at rest
    eye /= np.linalg.norm(eye, axis=1)[:, None]
    facing = np.clip((n * eye).sum(1), 0, 1)
    s = 0.12 + 0.66 * np.clip(n @ SUN, 0, 1) + 0.14 * facing + 0.12 * np.clip(n[:, 1], 0, 1) + 0.12 * np.clip(n[:, 0], 0, 1)
    s *= 0.5 + 0.5 * room
    half = SUN + eye
    half /= np.linalg.norm(half, axis=1)[:, None]
    metal = np.isin(m, [c.names.index(x) for x in ("gun", "steel", "dark", "brass", "shine")])
    s += np.where(metal, 0.42 * np.clip((n * half).sum(1), 0, 1) ** 30, 0)
    cloth = np.isin(m, [c.names.index(x) for x in ("cloth", "cuff")])
    s += np.where(cloth, 0.05 * np.sin(p[:, 0] * 190 + 3 * np.sin(p[:, 2] * 90)) * np.sin(p[:, 2] * 170 + p[:, 1] * 120), 0)
    wood = m == c.names.index("wood")
    s += np.where(wood, 0.08 * np.sin(p[:, 1] * 900 + 4 * np.sin(p[:, 2] * 130)), 0)
    glow = np.zeros(len(v))
    mat[hit], shade[hit], glow[hit] = m, s + 0.3 * warm, warm
    return shade.reshape(h, w), mat.reshape(h, w), glow.reshape(h, w)


def smaller(shade, mat, glow, c):
    """SCALE x SCALE rays to a pixel. No colours are mixed: a pixel takes the material most of
    its rays met, its shade falls on a step of that palette."""
    h, w = H, W
    m = mat.reshape(h, SCALE, w, SCALE).transpose(0, 2, 1, 3).reshape(h, w, -1)
    s = shade.reshape(h, SCALE, w, SCALE).transpose(0, 2, 1, 3).reshape(h, w, -1)
    votes = np.stack([(m == k).sum(2) for k in range(-1, len(c.names))], 2)
    best = votes.argmax(2) - 1
    own = m == best[..., None]
    g = (glow.reshape(h, SCALE, w, SCALE).transpose(0, 2, 1, 3).reshape(h, w, -1) * own).sum(2) / np.maximum(own.sum(2), 1)
    mean = (s * own).sum(2) / np.maximum(own.sum(2), 1)
    out = np.zeros((h, w, 4), "uint8")
    dither = np.tile(BAYER, (h // 4 + 1, w // 4 + 1))[:h, :w]
    lit = np.clip(np.floor(g * 5 + dither * 0.8), 0, 3) * 0.17  # the flash colours it in three steps
    for k, ramp in enumerate(c.ramps):
        on = best == k
        v = np.maximum(mean[on], 0.62) if c.glows[k] else mean[on]
        out[on, :3] = ramp[np.clip(np.floor(v * len(ramp) + dither[on] * 0.55), 0, len(ramp) - 1).astype(int)]
        out[on, :3] = out[on, :3] * (1 - lit[on, None]) + WARM * lit[on, None]
        out[on, 3] = 255
    return Image.fromarray(out)


def burst(size, radius, seed):
    """The flash: a white heart, a few tongues."""
    y, x = np.mgrid[0:size, 0:size] - size / 2 + 0.5
    r = np.random.default_rng(seed)
    a, d = np.arctan2(y, x), np.hypot(x, y)
    rim = np.full(a.shape, 0.55)
    for k in range(7):
        at = k / 7 * 2 * np.pi + r.uniform(-0.25, 0.25)
        off = np.abs((a - at + np.pi) % (2 * np.pi) - np.pi)
        rim = np.maximum(rim, 0.55 + r.uniform(0.25, 0.45) * np.clip(1 - off / 0.3, 0, 1) ** 1.3)
    v = d / (radius * rim)
    v += (np.tile(BAYER, (size // 4 + 1, size // 4 + 1))[:size, :size]) * 0.13
    colors = np.array([[int(h[i:i + 2], 16) for i in (0, 2, 4)] for h in FIRE])
    out = np.zeros((size, size, 4), "uint8")
    out[..., :3] = colors[np.clip((v * len(colors)).astype(int), 0, len(colors) - 1)]
    out[..., 3] = np.where(v < 1, 255, 0)
    return Image.fromarray(out)


def frame(job):
    global SEEN
    name, i = job
    gun, hands, at, left, muzzle, window, frames = GUNS[name]
    kick, flick, back, slide, flash, case = frames[i]
    at = np.array(at)
    # turned to the left until the barrel, drawn on, meets the line of the crosshair
    far = at[0] / np.tan(np.radians(left))
    slope = (ROW + AIM) / FOCAL
    up = np.degrees(np.arctan2(-slope * (far - at[2]) - at[1] - muzzle[1], np.hypot(far, at[0])))
    aim = turn("y", left) @ turn("x", up)
    SEEN = -at @ aim
    c = Clay(PAINT)
    gun(c, slide)
    arms = [f(c, elbow) for f, elbow in hands]
    _p, wrist, elbow = arms[0]  # the right arm leads
    turned = turn("x", flick)
    wrap = about(turned, wrist)
    c.parts = [(wrap(f), m, k) for f, m, k in c.parts]
    if case:
        a = np.array(window) + (0.034, 0.05, 0.02)
        c.tube(a - (0.011, -0.005, 0.004), a + (0.011, -0.005, 0.004), 0.0062, "brass")
    for a, b, e in arms:
        forearm(c, turned @ (np.array(a) - wrist) + wrist, turned @ (np.array(b) - wrist) + wrist, e)
    rot = aim @ turn("x", kick)
    shift = aim @ np.array(elbow) - np.array(elbow) + at + aim @ np.array((0, 0, back))
    ahead = turned @ (np.array(muzzle) + (0, 0.004, -0.045) - wrist) + wrist
    img = outline(smaller(*look(c, shift, rot, elbow, (turned, np.array(wrist)), ahead if flash else None), c))
    p = rot @ (ahead - elbow) + elbow + shift
    x, y = W / 2 + p[0] / -p[2] * FOCAL, -p[1] / -p[2] * FOCAL - ROW
    if flash:  # it burns before the muzzle, so the weapon covers a part of its edge only
        r = 48
        fire = Image.new("RGBA", (W + 2 * r, H + 2 * r))
        fire.alpha_composite(burst(r * 2, flash, 4), (int(x), int(y)))
        fire = fire.crop((r, r, r + W, r + H))
        fire.alpha_composite(img)
        img = fire
    print(f"{name} {i}: before the muzzle {x:.0f}, {y:.0f}; barrel up {up:.1f}")
    return img


# for the panel: which place in the row, pixels per metre, the middle and the lowest point of the weapon
ICONS = {"pistol": (0, 235, (0, -0.092, -0.12)), "rifle": (2, 205, (0, -0.103, -0.18))}


def icon(name):
    """From its right side, the barrel to the right."""
    _place, scale, middle = ICONS[name]
    c = Clay(PAINT)
    GUNS[name][0](c, 0)
    k = 6.0  # the kit's side view is made for things as large as a man
    c.parts = [((lambda f: lambda p: f(p / k) * k)(f), m, kind) for f, m, kind in c.parts]
    return outline(c.stand(128, 40, scale / k, -90.0, (np.eye(3), -np.array(middle) * k), melt=0.013, pitch=4.0, grain=0.02))


def icons():
    path = OUT.parent / "ui/weapons.png"
    row = Image.open(path).convert("RGBA")
    for name, (place, _s, _m) in ICONS.items():
        row.paste(icon(name), (place * 128, 0))
    row.save(path)


def main(names):
    if names == ["icons"]:
        return icons()
    jobs = [(n, i) for n in names or GUNS for i in range(len(GUNS[n][-1]))]
    with ProcessPoolExecutor(6) as pool:
        done = dict(zip(jobs, pool.map(frame, jobs)))
    for n in names or GUNS:
        sheet([done[n, i] for i in range(len(GUNS[n][-1]))]).save(OUT / f"{n}.png")


if __name__ == "__main__":
    main(sys.argv[1:])
