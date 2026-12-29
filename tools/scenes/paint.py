"""The pictures of a scene in the paint of the game: every stuff in five flat tones, a dark line round it.
python paint.py IN_FOLDER OUT_FOLDER [OVER_FOLDER]: with the third only what stands before the table, and its shadow. Takes what dose.py wrote there, NUMBER.png with flat_, faces_, far_, glow_NUMBER.png."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

# flat colour of the stuff in the scene (linear) -> its tones from the shadow to the edge that catches the light
STUFFS = {
    "sleeve": ((0.12, 0.19, 0.06), "080b0a 121a16 1e2a22 2e3d31 4c5f4c"),
    "leather": ((0.045, 0.045, 0.055), "050507 0c0d11 16171d 24262e 40444f"),
    "skin": ((0.6, 0.32, 0.18), "33180c 6e3c26 9c6444 c08660 e2b48c"),
    "sick": ((0.24, 0.31, 0.55), "0a1a38 16407c 2a6cb8 4a9ae0 a4dcff"),
    "steel": ((0.32, 0.35, 0.38), "1a1e26 3a414e 667080 949eac d4dce4"),
    "dark": ((0.03, 0.035, 0.04), "07070a 121419 20232b 343844 545a68"),
    "red": ((0.55, 0.05, 0.03), "320606 78100f b01a18 d6302a f47a66"),
    "table": ((0.16, 0.2, 0.23), "0e1218 1a212b 28323f 374454 4e5e70"),
    "wall": ((0.07, 0.1, 0.12), "080b10 0d1219 131a23 1a232e 24303d"),
    "crystal": ((0.1, 0.75, 0.8), "0a2452 1558a0 2a96dc 66ccf6 dcf8ff"),
    "ground": ((0.16, 0.08, 0.06), "0c0809 1a1012 2a1a1a 3c2624 5a3a34"),
    "glass": ((0.6, 0.85, 1.0), "10203c 1f3f70 3466a4 6ca0d4 c4e4ff"),
}
STEPS = (0.13, 0.32, 0.62, 1.05)  # of the light on it
GLOW = "0f7ac8 1f9ce4 36bcf8 86e2ff"
LINE = (6, 7, 11)
BRUISED = "1c1030 4a2768 7e4a98 aa70c0 d8a8e4"  # half way from healthy to sick: straight on it would be grey


def tones(text):
    return np.array([[int(c[i:i + 2], 16) for i in (0, 2, 4)] for c in text.split()], float)


def linear(img):
    a = np.asarray(img, float)
    a = a[..., :3] / (65535 if a.max() > 255 else 255) if a.ndim == 3 else a / (65535 if a.max() > 255 else 255)
    return np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)


def smooth(a, size):
    """Large quiet patches instead of many small ones."""
    img = Image.fromarray((np.clip(a, 0, 1) * 255).astype("uint8"))
    return np.asarray(img.filter(ImageFilter.GaussianBlur(size)).filter(ImageFilter.MedianFilter(5)), float) / 255


def paint(folder, no, over=None):
    got = {n: linear(Image.open(folder / f"{n}{no}.png").convert("RGB")) for n in ("", "flat_", "glow_", "faces_")}
    far = np.asarray(Image.open(folder / f"far_{no}.png"), float)
    far = far[..., 0] if far.ndim == 3 else far
    far = far / (65535 if far.max() > 255 else 255)
    flat = got["flat_"]
    names = list(STUFFS)
    what = np.argmin([np.linalg.norm(np.sqrt(flat) - np.sqrt(np.array(STUFFS[n][0])), axis=-1) for n in names], axis=0)
    what = np.array(Image.fromarray(what.astype("uint8")).filter(ImageFilter.ModeFilter(5)))
    # between healthy and sick skin there is no other stuff: how far it is, one number for the whole hand
    a, b = (np.array(STUFFS[n][0]) for n in ("skin", "sick"))
    part = ((flat - a) @ (b - a)) / ((b - a) @ (b - a))
    near = np.linalg.norm(flat - a - np.clip(part, 0, 1.05)[..., None] * (b - a), axis=-1) < 0.04
    turned = near & (part > 0.04)
    ill = float(np.median(part[turned])) if turned.sum() > 60 else 0.0
    turned = np.asarray(Image.fromarray((turned * 255).astype("uint8")).filter(ImageFilter.ModeFilter(5))) > 0
    what[turned] = names.index("sick")
    own = np.array([STUFFS[n][0] for n in names])[what]
    own[turned] = a + (b - a) * ill
    light = got[""].sum(-1) / np.maximum(own.sum(-1), 0.02)
    light = smooth(np.clip(light, 0, 1.6) / 1.6, 1.6) * 1.6
    step = np.digitize(light, STEPS)
    ramps = np.array([tones(STUFFS[n][1]) for n in names])
    ways = (tones(STUFFS["skin"][1]), tones(BRUISED), ramps[names.index("sick")].copy())
    k = min(1.0, ill) * 2
    ramps[names.index("sick")] = ways[0] + (ways[1] - ways[0]) * k if k < 1 else ways[1] + (ways[2] - ways[1]) * (k - 1)
    out = ramps[what, step]
    glow = got["glow_"][..., 2]
    lit = np.asarray(Image.fromarray(((glow > 0.25) * 255).astype("uint8")).filter(ImageFilter.ModeFilter(5))) > 0
    inner = smooth(lit.astype(float), 3.0)
    out = np.where(lit[..., None], tones(GLOW)[np.digitize(inner, (0.62, 0.8, 0.94))], out)
    # the line: where one stuff meets another, or something nearer ends before something farther
    hand = ~np.isin(what, [names.index("table"), names.index("wall")]) | lit
    ids = np.where(lit, 99, what)
    edge = np.zeros(ids.shape, bool)
    for dy, dx in ((0, 1), (1, 0), (1, 1), (1, -1)):
        o = lambda a: np.roll(a, (dy, dx), (0, 1))
        here = ((ids != o(ids)) & (hand | o(hand))) | (np.abs(far - o(far)) > 0.02) & (hand | o(hand))
        edge |= here
    edge[[0, -1]] = edge[:, [0, -1]] = False
    grown = np.asarray(Image.fromarray((edge * 255).astype("uint8")).filter(ImageFilter.MaxFilter(3))) > 0
    out = np.where(grown[..., None], LINE, out)
    if not over:
        return Image.fromarray(out.astype("uint8"))
    there = np.asarray(Image.open(over / f"over_{no}.png"), float)[..., 3] / 255
    solid = (there > 0.9) & ~np.isin(what, [names.index("table"), names.index("wall"), names.index("ground")])
    solid = np.asarray(Image.fromarray((solid * 255).astype("uint8")).filter(ImageFilter.ModeFilter(3))) > 0
    round_it = np.asarray(Image.fromarray((solid * 255).astype("uint8")).filter(ImageFilter.MaxFilter(5))) > 0
    shade = smooth(np.where(solid, 0.0, there), 2.0)
    alpha = np.where(shade > 0.62, 150, np.where(shade > 0.3, 84, 0))  # two flat steps
    out = np.where(solid[..., None], out, LINE)
    alpha = np.where(round_it, 255, alpha)
    return Image.fromarray(np.dstack([out, alpha]).astype("uint8"))


if __name__ == "__main__":
    source, target = map(Path, sys.argv[1:3])
    over = Path(sys.argv[3]) if len(sys.argv) > 3 else None
    target.mkdir(parents=True, exist_ok=True)
    for p in sorted(source.glob("[0-9]*.png")):
        paint(source, p.stem, over).save(target / p.name)
