"""The weapons in hand, all made the same way: python tools/make_guns.py [name ...]

1. a weapon and the hands are sculpted from simple 3D shapes in real metres;
2. one camera sees them all: the player's eye, a little above and behind, the
   barrel going away towards the middle of the screen;
3. the picture is taken SCALE times too big and made smaller without smoothing;
   only then come the palette, the dither and the outline.
Frames differ by movement alone: the kick turns the arm about its elbow, the
slide runs back. The light is fixed to the weapon, so its colours never change.
"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from clay import BAYER, Clay, turn  # noqa: E402
from make_art import blob, outline, sheet  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "assets/weapons"
SCALE = 3

# the camera: the same for every weapon and frame
W, H = 216, 156
FOCAL = 420.0  # sprite pixels per metre at one metre
ROW = 44  # the frame begins this far below the point the barrel goes to

PAINT = {
    "gun": "0b0d0f 191e22 2a3238 3e4951 56636b 72828a 93a3a9 bccace", "dark": "050607 0d1012 171b1e 24292d 343b40 495258",
    "steel": "1c2024 343c41 525d64 74828a 9aa8ad c2cfd1 e8f0ee", "rubber": "070809 101214 1b1f22 292e32 3b4247",
    "wood": "1c0c05 351a0c 552e16 77451f 9a6030 bc8248", "brass": "4a2e0a 7a5216 aa7a22 d4a236 f2cc62", "red": "3c0a08 6c1610 9c261a c4402c",
    "skin": "3a1a12 5c2e1f 7e4631 9e6146 ba7d5d d29b78 e8bd9c", "nail": "7c4a3a a87460 cc9c86 ecc8b4",
    "cloth": "0c0f08 191e12 282f1c 384228 4b5736 616e48", "cuff": "0d1009 1a2012 29311d 3a4529 4c5936",
    "cyan": ("glow", "0f6f80 2fc0cc 9af6f6 f0ffff"), "lime": ("glow", "3c8a10 8ae02c e4ffa0"),
}
SUN = np.array((-0.5, 0.8, 0.42)) / np.linalg.norm((-0.5, 0.8, 0.42))


def pistol(c, slide):
    """An automatic 19 cm long. The back of its slide is at 0, the barrel along -z."""
    s = slide
    c.box((0, 0, -0.095 + s), (0.0142, 0.0145, 0.095), "gun", edge=0.0035)
    c.box((0, 0.0142, -0.1 + s), (0.0062, 0.0012, 0.082), "steel", edge=0.0005)
    for i in range(6):  # the grooves to pull it by
        c.box((0, 0.001, -0.012 - i * 0.0068 + s), (0.0149, 0.0118, 0.0014), "dark", edge=0.0005)
    c.box((0.0085, 0.0105, -0.088 + s), (0.0065, 0.0048, 0.018), "dark", edge=0.001)
    c.tube((0.007, 0.0085, -0.074), (0.007, 0.0085, -0.104), 0.0058, "brass")
    c.box((-0.0143, 0.003, -0.135 + s), (0.0006, 0.0018, 0.035), "red", edge=0.0002)
    c.tube((0, 0.001, -0.198), (0, 0.001, -0.06), 0.0072, "steel")
    for x in (-1, 1):  # the sights
        c.box((x * 0.0058, 0.0195, -0.012 + s), (0.0033, 0.0048, 0.0045), "dark", edge=0.0008)
        c.ball((x * 0.0058, 0.0205, -0.0072 + s), 0.0019, "lime", "hard")
    c.box((0, 0.019, -0.18 + s), (0.0019, 0.0048, 0.006), "dark", edge=0.0006)
    c.ball((0, 0.0215, -0.1738 + s), 0.0019, "lime", "hard")
    c.box((0, -0.001, 0.0005 + s), (0.0118, 0.0115, 0.0015), "dark", edge=0.001)
    c.box((0, -0.002, 0.002 + s), (0.0078, 0.0055, 0.001), "cyan", edge=0.0004)
    # the frame, the guard, the trigger
    c.box((0, -0.0195, -0.092), (0.0122, 0.0068, 0.086), "dark", edge=0.002)
    c.box((0, -0.028, -0.14), (0.0095, 0.004, 0.03), "rubber", edge=0.0015)
    ring = [(0, -0.026, -0.094), (0, -0.046, -0.092), (0, -0.054, -0.078), (0, -0.054, -0.056), (0, -0.05, -0.044)]
    for a, b in zip(ring, ring[1:]):
        c.limb(a, b, 0.0032, 0.0032, "dark", "hard")
    c.limb((0, -0.026, -0.068), (0, -0.044, -0.073), 0.0028, 0.0024, "steel", "hard")
    # the grip leans back
    lean = turn("x", -15)
    c.box((0, -0.07, -0.022), (0.0128, 0.048, 0.0235), "rubber", edge=0.004, rot=lean)
    for x in (-1, 1):
        c.box((x * 0.0125, -0.07, -0.022), (0.0032, 0.041, 0.019), "wood", edge=0.002, rot=lean)
    c.box((0, -0.12, -0.009), (0.0145, 0.005, 0.026), "steel", edge=0.002, rot=lean)


def finger(c, points, r0, r1, nail=None):
    """One smooth finger through its joints."""
    n = len(points) - 1
    for i in range(n):
        a, b = r0 + (r1 - r0) * i / n, r0 + (r1 - r0) * (i + 1) / n
        c.limb(points[i], points[i + 1], a, b, "skin")
    if nail:
        c.ball(nail[0], nail[1], "nail", "paint")


def right_hand(c, elbow):
    """Round a pistol's grip: the palm behind it on the right, the thumb along the left side."""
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
    forearm(c, (0.021, -0.082, 0.026), (0.047, -0.09, 0.053), elbow)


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


# name: the builder, where its zero is before the eye, the muzzle, the elbow, frames of (kick in degrees, slide in metres, flash in pixels)
GUNS = {
    "pistol": (pistol, right_hand, (0.018, -0.15, -0.56), (0, 0.001, -0.2), (0.27, -0.185, 0.27), [(0, 0, 0), (2.2, 0.036, 18), (1.2, 0.014, 0)]),
}
FIRE = ["ffffff", "fff2a8", "ffc23c", "f07a18"]


def look(c, at, kick, elbow):
    """Every ray's shade and material, -1 where it meets nothing. A coarse look first finds
    the rays that pass near the weapon."""
    _s, met = trace(c, at, kick, elbow, 1, None)
    near = met >= 0
    for _ in range(3):
        near[1:] |= near[:-1]
        near[:-1] |= near[1:]
        near[:, 1:] |= near[:, :-1]
        near[:, :-1] |= near[:, 1:]
    return trace(c, at, kick, elbow, SCALE, np.repeat(np.repeat(near, SCALE, 0), SCALE, 1))


def trace(c, at, kick, elbow, scale, wanted):
    w, h = W * scale, H * scale
    j, i = np.mgrid[0:h, 0:w].reshape(2, -1)
    v = np.stack([((i + 0.5) / scale - W / 2) / FOCAL, -(ROW + (j + 0.5) / scale) / FOCAL, np.full(len(i), -1.0)], 1)
    v /= np.linalg.norm(v, axis=1)[:, None]
    rot = turn("x", kick)
    pivot = np.array(elbow, float)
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
        return shade, mat.reshape(h, w)
    hit = np.flatnonzero(mat == 0)
    p = o[hit] + v[hit] * t[hit, None]
    d0, m = c.field(p, 0.0022)
    n = np.stack([c.field(p + np.eye(3)[k] * 0.0005, 0.0022)[0] - d0 for k in range(3)], 1)
    n /= np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]
    m = c.painted(p, m)
    eye = -np.array(at, float) - p  # as it is at rest
    eye /= np.linalg.norm(eye, axis=1)[:, None]
    facing = np.clip((n * eye).sum(1), 0, 1)
    s = 0.12 + 0.66 * np.clip(n @ SUN, 0, 1) + 0.14 * facing + 0.12 * np.clip(n[:, 1], 0, 1) + 0.12 * np.clip(n[:, 0], 0, 1)
    room = np.clip(c.field(p + n * 0.012, 0.0022)[0] / 0.012, 0, 1)  # dark where things meet
    s *= 0.5 + 0.5 * room
    half = SUN + eye
    half /= np.linalg.norm(half, axis=1)[:, None]
    metal = np.isin(m, [c.names.index(x) for x in ("gun", "steel", "dark", "brass")])
    s += np.where(metal, 0.34 * np.clip((n * half).sum(1), 0, 1) ** 30, 0)
    cloth = np.isin(m, [c.names.index(x) for x in ("cloth", "cuff")])
    s += np.where(cloth, 0.05 * np.sin(p[:, 0] * 190 + 3 * np.sin(p[:, 2] * 90)) * np.sin(p[:, 2] * 170 + p[:, 1] * 120), 0)
    wood = m == c.names.index("wood")
    s += np.where(wood, 0.08 * np.sin(p[:, 1] * 900 + 4 * np.sin(p[:, 2] * 130)), 0)
    mat[hit], shade[hit] = m, s
    return shade.reshape(h, w), mat.reshape(h, w)


def smaller(shade, mat, c):
    """SCALE x SCALE rays to a pixel. No colours are mixed: a pixel takes the material most of
    its rays met, its shade falls on a step of that palette."""
    h, w = H, W
    m = mat.reshape(h, SCALE, w, SCALE).transpose(0, 2, 1, 3).reshape(h, w, -1)
    s = shade.reshape(h, SCALE, w, SCALE).transpose(0, 2, 1, 3).reshape(h, w, -1)
    votes = np.stack([(m == k).sum(2) for k in range(-1, len(c.names))], 2)
    best = votes.argmax(2) - 1
    own = m == best[..., None]
    mean = (s * own).sum(2) / np.maximum(own.sum(2), 1)
    out = np.zeros((h, w, 4), "uint8")
    dither = np.tile(BAYER, (h // 4 + 1, w // 4 + 1))[:h, :w]
    for k, ramp in enumerate(c.ramps):
        on = best == k
        v = np.maximum(mean[on], 0.62) if c.glows[k] else mean[on]
        out[on, :3] = ramp[np.clip(np.floor(v * len(ramp) + dither[on] * 0.55), 0, len(ramp) - 1).astype(int)]
        out[on, 3] = 255
    return Image.fromarray(out)


def frame(job):
    name, i = job
    gun, hand, at, muzzle, elbow, frames = GUNS[name]
    kick, slide, flash = frames[i]
    c = Clay(PAINT)
    gun(c, slide)
    hand(c, elbow)
    img = outline(smaller(*look(c, at, kick, elbow), c))
    if flash:  # it comes out of the muzzle and goes away from the eye, so the weapon covers its root
        p = turn("x", kick) @ (np.array(muzzle, float) - elbow) + elbow + np.array(at)
        x, y = W / 2 + p[0] / -p[2] * FOCAL, -p[1] / -p[2] * FOCAL - ROW
        fire = Image.new("RGBA", (W, H))
        r = 32
        fire.alpha_composite(blob(r * 2, flash, 21, FIRE, 0, 0.9), (int(x) - r, max(0, int(y - flash * 0.5) - r)))
        fire.alpha_composite(img)
        img = fire
        print(f"{name}: the muzzle at {x:.0f}, {y:.0f}")
    return img


def main(names):
    jobs = [(n, i) for n in names or GUNS for i in range(len(GUNS[n][5]))]
    with ProcessPoolExecutor(6) as pool:
        done = dict(zip(jobs, pool.map(frame, jobs)))
    for n in names or GUNS:
        sheet([done[n, i] for i in range(len(GUNS[n][5]))]).save(OUT / f"{n}.png")


if __name__ == "__main__":
    main(sys.argv[1:])
