"""Makes the lit surfaces of the walls and floors: python tools/make_walls.py [name ...]

Every surface is modelled as a height map in centimetres and a paint job over it;
from these come three seamless pictures in assets/surfaces:
NAME.png the colour, NAME_n.png the relief (a normal map), NAME_m.png what the
light does with it (red: how open a place is, green: how rough, blue: how much of
a metal), and NAME_e.png for what shines by itself. 128 pixels to the metre.

`look FILE.png name ...` shows surfaces lit from the side instead of saving them.
A texture of assets/textures without a surface of its own gets its relief from
its brightness, so that every level can be lit.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets/surfaces"
PX = 128  # pixels to the metre
CM = 100 / PX  # centimetres of a pixel


# ---------- a sheet that has no edges ----------

class Sheet:
    """A piece of wall of w x h metres that goes on into itself at every edge."""

    def __init__(self, w, h, color, rough=0.75, metal=0.0, seed=1):
        self.W, self.H = int(w * PX), int(h * PX)
        self.y, self.x = np.mgrid[0:self.H, 0:self.W] + 0.5
        self.h = np.zeros((self.H, self.W))
        self.c = np.ones((self.H, self.W, 3)) * hexes(color)
        self.rough = np.full((self.H, self.W), float(rough))
        self.metal = np.full((self.H, self.W), float(metal))
        self.glow = np.zeros((self.H, self.W, 3))
        self.seed = seed

    # what a shape is: distances in centimetres, negative inside

    def _dx(self, x):
        return (self.x - x * PX + self.W / 2) % self.W - self.W / 2

    def _dy(self, y):
        return (self.y - y * PX + self.H / 2) % self.H - self.H / 2

    def box(self, x0, y0, x1, y1, r=0.0):
        """Metres from the upper left corner; r: how round its corners are, in centimetres."""
        px = np.abs(self._dx((x0 + x1) / 2)) * CM - (x1 - x0) * 50 + r
        py = np.abs(self._dy((y0 + y1) / 2)) * CM - (y1 - y0) * 50 + r
        return np.hypot(np.maximum(px, 0), np.maximum(py, 0)) + np.minimum(np.maximum(px, py), 0) - r

    def disc(self, x, y, r):
        return np.hypot(self._dx(x), self._dy(y)) * CM - r

    def line(self, x0, y0, x1, y1, r):
        """Measured from its middle, so that it may be as long as the whole sheet."""
        ax, ay, bx, by = self._dx((x0 + x1) / 2), self._dy((y0 + y1) / 2), (x1 - x0) * PX, (y1 - y0) * PX
        t = np.clip((ax * bx + ay * by) / max(bx * bx + by * by, 1e-9), -0.5, 0.5)
        return np.hypot(ax - t * bx, ay - t * by) * CM - r

    # what is done with it

    def up(self, d, height, slope=0.8):
        """Raises the inside of a shape; its edge slopes over so many centimetres."""
        self.h += height * step(slope / 2, -slope / 2, d)
        return self

    def paint(self, mask, color, rough=None, metal=None):
        mask = np.clip(mask, 0, 1)
        self.c = self.c * (1 - mask[..., None]) + hexes(color) * mask[..., None]
        if rough is not None:
            self.rough = self.rough * (1 - mask) + rough * mask
        if metal is not None:
            self.metal = self.metal * (1 - mask) + metal * mask
        return self

    def tone(self, by):
        self.c = self.c * np.clip(1 + by, 0, 3)[..., None]
        return self

    def shine(self, mask, color):
        self.glow = np.maximum(self.glow, np.clip(mask, 0, 1)[..., None] * hexes(color))
        return self

    # noise

    def noise(self, per_metre, octaves=4, seed=0, gain=0.5, stretch=1.0):
        """Seamless, 0..1; stretch > 1 makes it long from top to bottom."""
        out, a, total = np.zeros_like(self.h), 1.0, 0.0
        for k in range(octaves):
            nx = max(1, round(self.W / PX * per_metre * 2 ** k))
            ny = max(1, round(self.H / PX * per_metre / stretch * 2 ** k))
            g = np.random.default_rng(self.seed * 1000 + seed * 17 + k).random((ny, nx))
            out += a * _spread(_spread(g, self.H, 0), self.W, 1)
            total += a
            a *= gain
        out /= total
        return np.clip((out - 0.5) * 1.7 + 0.5, 0, 1)

    def cells(self, per_metre, seed=0, wander=0.0):
        """Distances to the nearest and the second nearest of scattered points in centimetres, and which it is;
        wander: how many centimetres the borders between them stray from straight lines."""
        r = np.random.default_rng(self.seed * 77 + seed)
        n = max(4, int(self.W * self.H / PX ** 2 * per_metre ** 2))
        pts = r.random((n, 2)) * (self.W, self.H)
        wx, wy = self.x, self.y
        if wander:
            wx = wx + (self.noise(3, 5, seed + 50, 0.6) - 0.5) * 2 * wander / CM
            wy = wy + (self.noise(3, 5, seed + 51, 0.6) - 0.5) * 2 * wander / CM
        best, second, who = np.full(self.h.shape, 1e9), np.full(self.h.shape, 1e9), np.zeros(self.h.shape, int)
        reach = int(PX / per_metre * 3.5 + wander / CM) + 1  # farther away a point is never among the nearest two
        for i, (px, py) in enumerate(pts):
            at = np.ix_(*((int(p) + np.arange(-reach, reach + 1)) % size if 2 * reach < size else np.arange(size)
                          for p, size in ((py, self.H), (px, self.W))))
            d = np.hypot((wx[at] - px + self.W / 2) % self.W - self.W / 2, (wy[at] - py + self.H / 2) % self.H - self.H / 2) * CM
            near = d < best[at]
            second[at] = np.where(near, best[at], np.minimum(second[at], d))
            best[at], who[at] = np.where(near, d, best[at]), np.where(near, i, who[at])
        return best, second, r.random(n)[who]

    def blur(self, a, cm):
        s = cm / CM
        fy, fx = np.fft.fftfreq(self.H)[:, None], np.fft.rfftfreq(self.W)[None]
        return np.fft.irfft2(np.fft.rfft2(a) * np.exp(-2 * (np.pi * s) ** 2 * (fx * fx + fy * fy)), a.shape)

    def run_down(self, source, fall=0.97, seed=5):
        """What a source lets run down the wall."""
        keep = fall - 0.05 * self.noise(14, 2, seed, stretch=0.2)
        out, line = np.zeros_like(self.h), np.zeros(self.W)
        for turn in range(2):
            for y in range(self.H):
                line = np.maximum(source[y], line * keep[y])
                out[y] = line
        return out

    # the years

    def weather(self, bare="8d979b", rust="6a3416", wear=0.5, rusty=0.4, dirt=0.5, runs=0.4, seed=3):
        """Edges lose their paint, seams gather dirt and rust, both run down."""
        convex = np.clip((self.h - self.blur(self.h, 1.6)) / 0.28, 0, 1)
        hollow = np.clip((self.blur(self.h, 2.6) - self.h) / 0.4, 0, 1)
        n = self.noise(5, 5, seed)
        fine = self.noise(26, 3, seed + 1)
        self.tone((self.noise(1.2, 3, seed + 2) - 0.5) * 0.34 + (fine - 0.5) * 0.16)
        chips = step(0.62, 0.8, convex * (0.55 + 0.5 * wear) + n * 0.45 * wear + fine * 0.18 - 0.12)
        chips = np.maximum(chips, step(0.86, 0.93, n * 0.7 + fine * 0.36) * wear)
        around = np.clip(self.blur(chips, 1.4) * 2.2, 0, 1) * step(0.35, 0.75, self.noise(9, 3, seed + 4))
        self.paint(around * rusty * 1.4, rust, 0.9, 0.0)
        self.paint(chips, bare, 0.42, 0.9)
        self.h -= chips * 0.06
        source = np.clip(hollow * step(0.5, 0.8, n) + around * 0.8, 0, 1)
        self.paint(self.run_down(source * (fine > 0.5), 0.985, seed + 6) * runs * (0.4 + 0.6 * fine), rust, 0.88, 0.0)
        self.tone(-hollow * dirt * 0.75)
        self.rough = np.clip(self.rough + hollow * 0.2 + (fine - 0.5) * 0.12, 0.08, 1)
        return self

    # the pictures

    def relief(self):
        gx = (np.roll(self.h, -1, 1) - np.roll(self.h, 1, 1)) / (2 * CM)
        gy = (np.roll(self.h, -1, 0) - np.roll(self.h, 1, 0)) / (2 * CM)
        n = np.stack([-gx, gy, np.ones_like(gx)], 2)
        return n / np.linalg.norm(n, axis=2)[..., None]

    def openness(self):
        out = np.ones_like(self.h)
        for cm, k in ((1.5, 0.5), (5, 0.28), (14, 0.12)):
            out -= np.clip(self.blur(self.h, cm) - self.h, 0, None) * k / (0.5 + cm * 0.1)
        return np.clip(out, 0.12, 1)

    def save(self, name):
        OUT.mkdir(parents=True, exist_ok=True)
        keep(self.c, f"{name}.png")
        keep(self.relief() * 0.5 + 0.5, f"{name}_n.png", 1)
        keep(np.stack([self.openness(), self.rough, self.metal], 2), f"{name}_m.png")
        if self.glow.max() > 0:
            keep(self.glow, f"{name}_e.png")

    def lit(self):
        """A quick look: a warm lamp at the upper left, a cold one at the right."""
        n, spot = self.relief(), np.clip(self.c, 0, 1) ** 2.2
        out = spot * 0.03 * self.openness()[..., None]
        for (lx, ly, lz), color, power in (((0.15, 0.1, 0.55), (1.0, 0.62, 0.3), 1.5), ((0.95, 0.5, 0.5), (0.42, 0.4, 1.0), 1.6)):
            to = np.stack([lx * self.W - self.x, -(ly * self.H - self.y), np.full_like(self.h, lz * PX * 2)], 2) / PX
            far = np.linalg.norm(to, axis=2)
            to /= far[..., None]
            half = to + (0, 0, 1)
            half /= np.linalg.norm(half, axis=2)[..., None]
            gloss = 2 / np.maximum(self.rough ** 4, 1e-3)
            sheen = np.clip((n * half).sum(2), 0, 1) ** gloss * (gloss + 2) / 30
            tint = 0.04 * (1 - self.metal[..., None]) + spot * self.metal[..., None]
            k = np.clip((n * to).sum(2), 0, 1) * power / (1 + far ** 2)
            out += (spot * (1 - 0.7 * self.metal[..., None]) + tint * sheen[..., None]) * k[..., None] * np.array(color) * self.openness()[..., None] * 2.2
        return np.clip(out + self.glow ** 2.2, 0, 1) ** (1 / 2.2)


def _spread(g, n, axis):
    g = np.moveaxis(g, axis, 0)
    t = np.arange(n) * len(g) / n
    i, f = t.astype(int), (t % 1).reshape(-1, *[1] * (g.ndim - 1))
    f = f * f * f * (f * (f * 6 - 15) + 10)
    return np.moveaxis(g[i] * (1 - f) + g[(i + 1) % len(g)] * f, 0, axis)


def step(a, b, v):
    t = np.clip((v - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def hexes(h):
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)]) / 255


def keep(a, name, normal=2):
    """Saves a picture and tells Godot to pack it for the graphics card, with smaller copies for the distance."""
    Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype("uint8")).save(OUT / name)
    note = OUT / f"{name}.import"
    if not note.exists():
        note.write_text(f'''[remap]

importer="texture"
type="CompressedTexture2D"

[deps]

source_file="res://assets/surfaces/{name}"

[params]

compress/mode=2
compress/high_quality=true
compress/normal_map={normal}
mipmaps/generate=true
detect_3d/compress_to=0
''', encoding="utf-8", newline="\n")


# ---------- parts ----------

def rivets(s, points, r=1.5, height=0.7):
    for x, y in points:
        d = s.disc(x, y, 0)
        s.h += height * np.sqrt(np.clip(1 - (d / r) ** 2, 0, 1))
        s.h -= 0.12 * step(r + 1.1, r + 0.1, d) * (d > r)


def around(x0, y0, x1, y1, inset, every):
    """Points along the inside of a rectangle."""
    a, b, c, d = x0 + inset, y0 + inset, x1 - inset, y1 - inset
    nx, ny = max(1, round((c - a) / every)), max(1, round((d - b) / every))
    out = [(a + (c - a) * i / nx, y) for i in range(nx + 1) for y in (b, d)]
    return out + [(x, b + (d - b) * i / ny) for i in range(1, ny) for x in (a, c)]


def grille(s, x0, y0, x1, y1, every=0.055, deep=2.2):
    s.up(s.box(x0 - 0.03, y0 - 0.03, x1 + 0.03, y1 + 0.03, 1.5), 0.6)
    inside = step(0.4, -0.4, s.box(x0, y0, x1, y1, 1))
    t = ((s.y / PX - y0) / every) % 1
    slat = np.where(t < 0.62, t / 0.62, 0) * deep  # each one leans out at its lower edge
    s.h += inside * (slat - deep)
    s.tone(-inside * (t >= 0.62) * 0.6)


def stripes(s, d, light="c9971f", dark="17181a", width=0.16):
    """Yellow and black at 45 degrees, painted inside a shape; seamless on whole metres."""
    band = ((s.x + s.y) / PX / width) % 2 < 1
    inside = step(0.25, -0.25, d)
    s.paint(inside * band, light, 0.6, 0.0)
    s.paint(inside * ~band, dark, 0.6, 0.0)


# ---------- surfaces: metres wide and high ----------

def wall_metal():
    s = Sheet(4, 4, "3d4754", 0.55, 0.25, 11)
    r = np.random.default_rng(4)
    for x in range(4):
        for y0, y1 in (((0, 1.25), (1.25, 2.0), (2.0, 3.25), (3.25, 4.0)) if x % 2 else ((0, 0.75), (0.75, 2.0), (2.0, 2.75), (2.75, 4.0))):
            d = s.box(x + 0.012, y0 + 0.012, x + 0.988, y1 - 0.012, 2.5)
            s.up(d, 1.5 + r.uniform(-0.25, 0.35), 1.2)
            s.tone(step(0.5, -0.5, d) * r.uniform(-0.12, 0.12))
            s.up(s.box(x + 0.1, y0 + 0.1, x + 0.9, y1 - 0.1, 5), -0.5, 1.4)
            rivets(s, around(x, y0, x + 1, y1, 0.055, 0.22), 1.25, 0.6)
            if y1 - y0 < 1 and r.random() < 0.75:
                grille(s, x + 0.24, y0 + 0.2, x + 0.76, y1 - 0.2)
    s.up(s.line(0, 2.0, 4, 2.0, 3.2), 1.6, 1.6)
    return s.weather(wear=0.55, rusty=0.5, dirt=0.6, runs=0.45)


def wall_pipes():
    """The wall behind the pipes: poured concrete, wet and stained; the pipes are real."""
    s = Sheet(4, 4, "4a4b50", 0.86, 0.0, 21)
    for y in np.arange(0, 4, 0.25):
        s.h += np.random.default_rng(int(y * 8)).uniform(-0.18, 0.18) * step(0.5, -0.5, s.box(-0.1, y, 4.1, y + 0.25))
        s.up(s.line(0, y, 4, y, 0.25), -0.35, 0.5)
    for x in (0.0, 2.0):
        s.up(s.line(x, 0, x, 4, 0.5), -0.9, 0.7)
    for x in (0.5, 1.5, 2.5, 3.5):
        for y in (0.6, 1.9, 3.2):
            s.up(s.disc(x, y, 2.2), -1.3, 0.8)
    return concrete(s, wet=0.8)


def concrete(s, wet=0.3, moss=0.0):
    pores = s.cells(9, 3)[0]
    s.h += (s.noise(3, 5, 1) - 0.5) * 0.9 - step(0.9, 0.3, pores + s.noise(8, 2, 2) * 1.6) * 0.5
    d1, d2, _ = s.cells(0.8, 9, 14)
    where = step(0.46, 0.7, s.noise(1.1, 2, 6))  # a crack opens in the middle and closes towards its ends
    crack = step(1.0, 0.3, (d2 - d1) / (0.15 + 1.5 * where)) * step(0.02, 0.2, where)
    s.h -= crack * 0.9
    s.tone((s.noise(1.4, 5, 7) - 0.5) * 0.55 + (s.noise(30, 2, 8) - 0.5) * 0.2 - crack * 0.5)
    hollow = np.clip((s.blur(s.h, 2.5) - s.h) / 0.5, 0, 1)
    runs = s.run_down(hollow * (s.noise(6, 3, 9) > 0.62), 0.988, 10)
    s.paint(runs * 0.5, "26221f", 0.6)
    damp = step(0.52, 0.74, s.noise(0.8, 4, 12))
    s.tone(-damp * wet * 0.4 - hollow * 0.4)
    s.rough = np.clip(s.rough - damp * wet * 0.5, 0.12, 1)
    if moss:
        s.paint(step(0.55, 0.8, s.noise(2, 5, 13)) * moss, "2c3a22", 0.95)
    return s


def wall_hazard():
    s = Sheet(2, 2, "3a424c", 0.55, 0.25, 31)
    for y0, y1 in ((0, 0.5), (0.5, 1.5), (1.5, 2.0)):
        for x in (0, 1):
            s.up(s.box(x + 0.012, y0 + 0.012, x + 0.988, y1 - 0.012, 2), 1.4, 1.1)
            rivets(s, around(x, y0, x + 1, y1, 0.05, 0.2), 1.2, 0.55)
    stripes(s, s.box(-0.1, 0.62, 2.1, 1.38))
    s.up(s.box(-0.1, 0.56, 2.1, 0.62), 1.0, 1.0).up(s.box(-0.1, 1.38, 2.1, 1.44), 1.0, 1.0)
    return s.weather(wear=0.8, rusty=0.5, dirt=0.6, runs=0.5)


def wall_block():
    s = Sheet(4, 4, "55504f", 0.88, 0.0, 41)
    r = np.random.default_rng(8)
    warp = (s.noise(6, 3, 30) - 0.5) * 3.2
    for row in range(8):
        for k in range(4):
            x = k + (0.5 if row % 2 else 0.0)
            d = s.box(x + 0.012, row * 0.5 + 0.012, x + 0.988, row * 0.5 + 0.488, 3) + warp * 0.6
            s.up(d, 2.2 + r.uniform(-0.6, 0.6), 1.8)
            inside = step(0.6, -0.6, d)
            s.tone(inside * r.uniform(-0.18, 0.16))
            s.h += inside * ((s.x - (x + 0.5) * PX) * r.uniform(-1, 1) + (s.y - (row + 0.5) * PX / 2) * r.uniform(-1, 1)) / PX * 0.0
    return concrete(s, wet=0.35, moss=0.25)


def floor_slab():
    s = Sheet(4, 4, "4c4a4c", 0.82, 0.0, 51)
    r = np.random.default_rng(12)
    for x in range(2):
        for y in range(2):
            d = s.box(x * 2 + 0.012, y * 2 + 0.012, x * 2 + 1.988, y * 2 + 1.988, 2) + (s.noise(8, 2, 33) - 0.5) * 1.2
            s.up(d, 1.6 + r.uniform(-0.3, 0.3), 1.5)
            s.tone(step(0.5, -0.5, d) * r.uniform(-0.1, 0.1))
            for px, py in ((0.12, 0.12), (1.88, 0.12), (0.12, 1.88), (1.88, 1.88)):
                s.up(s.disc(x * 2 + px, y * 2 + py, 3), -1.2, 0.8)
    concrete(s, wet=1.0)
    s.tone(-step(0.62, 0.85, s.noise(1.0, 4, 60)) * 0.45)  # oil
    return s


def floor_grate():
    """Bars a hand apart in steel frames of one metre; nothing under them."""
    s = Sheet(2, 2, "4a545c", 0.5, 0.55, 61)
    s.h -= 6
    hole = np.ones_like(s.h, bool)
    fx, fy = (s.x / PX * 8) % 1, (s.y / PX * 8) % 1
    for f, high in ((fx, 5.6), (fy, 4.9)):
        d = np.abs(f - 0.5) * 12.5
        s.h = np.maximum(s.h, -6 + high * step(1.9, 1.3, d))
        hole &= d > 1.8
    frame = np.full_like(s.h, 1e9)
    for k in range(2):
        frame = np.minimum(frame, np.minimum(s.line(k, 0, k, 2, 4.5), s.line(0, k, 2, k, 4.5)))
    s.h = np.where(frame < 0.5, np.maximum(s.h, 0.9 * step(0.5, -0.5, frame)), s.h)
    hole &= frame > 0.3
    rivets(s, [(x + a, y + b) for x in range(2) for y in range(2) for a, b in ((0, 0), (0.5, 0), (0, 0.5))], 1.5, 0.6)
    s.weather(wear=0.75, rusty=0.6, dirt=0.3, runs=0.0)
    s.paint(hole, "050506", 1.0, 0.0)
    return s


def floor_lift():
    """Tread plate: raised lozenges, every other one turned."""
    s = Sheet(2, 2, "434c55", 0.46, 0.55, 71)
    n = 16
    cx, cy = np.floor(s.x / PX / 2 * n), np.floor(s.y / PX / 2 * n)
    u, v = (s.x / PX / 2 * n) % 1 - 0.5, (s.y / PX / 2 * n) % 1 - 0.5
    turn = np.where((cx + cy) % 2 == 0, 1, -1)
    a, b = (u + turn * v) / 2 ** 0.5, (u - turn * v) / 2 ** 0.5
    s.h += 0.75 * step(0.0, 0.05, 0.13 - np.hypot(a / 3.6, b) - 0.0)
    for x in range(2):
        for y in range(2):
            s.up(np.abs(s.box(x, y, x + 1, y + 1)) - 0.5, -1.1, 0.8)
            rivets(s, [(x + 0.05, y + 0.05), (x + 0.95, y + 0.05), (x + 0.05, y + 0.95), (x + 0.95, y + 0.95)], 1.5, 0.5)
    return s.weather(wear=0.9, rusty=0.45, dirt=0.5, runs=0.0)


def ceil_panel():
    s = Sheet(4, 4, "33363d", 0.7, 0.1, 81)
    for x in range(2):
        for y in range(4):
            s.up(s.box(x * 2 + 0.02, y + 0.02, x * 2 + 1.98, y + 0.98, 2), 1.6, 1.4)
            s.up(s.box(x * 2 + 0.2, y + 0.2, x * 2 + 1.8, y + 0.8, 4), -0.7, 1.6)
            rivets(s, around(x * 2, y, x * 2 + 2, y + 1, 0.07, 0.31), 1.2, 0.5)
    return s.weather(wear=0.35, rusty=0.5, dirt=0.7, runs=0.0)


def ceil_lamp():
    """Tubes behind bars."""
    s = Sheet(2, 2, "2f333a", 0.6, 0.3, 82)
    for x in range(2):
        for y in range(2):
            s.up(s.box(x + 0.03, y + 0.03, x + 0.97, y + 0.97, 3), 2.0, 1.4)
            s.up(s.box(x + 0.1, y + 0.14, x + 0.9, y + 0.86, 3), -4.0, 1.6)
            rivets(s, around(x, y, x + 1, y + 1, 0.065, 0.29), 1.2, 0.5)
    s.weather(wear=0.4, rusty=0.4, dirt=0.6, runs=0.0)
    for x in range(2):
        for y in range(2):
            for k in (0.3, 0.5, 0.7):
                d = s.line(x + 0.18, y + k, x + 0.82, y + k, 3.4)
                s.paint(step(0.4, -0.4, d), "e8ecff", 0.3, 0.0)
                s.shine(step(0.5, -1.6, d), "dfe6ff")
            for k in np.linspace(0.16, 0.84, 6):
                bar = s.line(x + k, y + 0.1, x + k, y + 0.9, 0.7)
                on = step(0.3, -0.3, bar)
                s.glow *= (1 - on)[..., None]
                s.paint(on, "2a2d33", 0.5, 0.6)
    return s


def crate():
    """A steel-bound box, one metre."""
    s = Sheet(2, 2, "5a4427", 0.82, 0.0, 91)
    for x in range(2):
        for y in range(2):
            for k in range(5):
                s.up(s.box(x + 0.02, y + k * 0.2 + 0.006, x + 0.98, y + k * 0.2 + 0.194, 0.6), 1.2, 0.9)
    grain = s.noise(3, 5, 3, stretch=0.12)
    s.h += (grain - 0.5) * 0.7
    s.tone((grain - 0.5) * 0.8 + (s.noise(1.5, 3, 5) - 0.5) * 0.3)
    for x in range(2):
        for y in range(2):
            rim = np.maximum(s.box(x + 0.012, y + 0.012, x + 0.988, y + 0.988, 1.5), -s.box(x + 0.12, y + 0.12, x + 0.88, y + 0.88))
            s.up(rim, 1.6, 0.8)
            s.paint(step(0.3, -0.3, rim), "3f4750", 0.5, 0.5)
            rivets(s, around(x, y, x + 1, y + 1, 0.065, 0.29), 1.3, 0.5)
    return s.weather(wear=0.6, rusty=0.5, dirt=0.6, runs=0.2)


def container(color, seed):
    """The side of a freight container: folded steel, painted once, long ago."""
    s = Sheet(4, 4, color, 0.6, 0.15, seed)
    t = (s.x / PX / 0.25) % 1  # a fold every quarter of a metre
    fold = np.clip(np.minimum(t, 1 - t) * 6 - 0.6, 0, 1)
    s.h += fold * 3.4
    s.tone((fold - 0.6) * 0.16 + (s.noise(0.7, 4, seed + 1) - 0.5) * 0.35)
    for x in (0.0, 2.0):  # where two sheets are welded
        s.up(s.box(x - 0.05, -0.1, x + 0.05, 4.1, 1), 1.4, 1.2)
    return s.weather(bare="7d8286", rust="6e3512", wear=0.75, rusty=0.75, dirt=0.65, runs=0.8, seed=seed)


def container_red():
    return container("7c2a1e", 131)


def container_blue():
    return container("24506e", 141)


def container_green():
    return container("3c5a34", 151)


def riser():
    """The front of a step."""
    s = Sheet(2, 2, "454a50", 0.6, 0.35, 95)
    for y in np.arange(0, 2, 0.25):
        s.up(s.box(-0.1, y + 0.01, 2.1, y + 0.24, 1), 1.0, 0.9)
        s.up(s.box(-0.1, y + 0.01, 2.1, y + 0.055, 1), 0.8, 0.8)
    return s.weather(wear=0.9, rusty=0.5, dirt=0.6, runs=0.1)


def lift_side():
    s = Sheet(2, 2, "3b434c", 0.55, 0.35, 96)
    for x in (0, 0.5, 1.0, 1.5):
        s.up(s.box(x + 0.02, 0, x + 0.48, 2, 1), 1.4, 1.1)
        s.up(s.box(x + 0.15, -0.1, x + 0.35, 2.1), -0.9, 1.2)
    stripes(s, s.box(-0.1, 0.0, 2.1, 0.2))
    return s.weather(wear=0.7, rusty=0.5, dirt=0.6, runs=0.4)


def door(color, lamp, lit):
    """One leaf, two metres wide; the picture is stretched to the height of the door."""
    s = Sheet(2, 2, "323940", 0.5, 0.4, 101)
    s.up(s.box(0.02, 0.02, 1.98, 1.98, 3), 1.5, 1.2)
    for x0, x1 in ((0.08, 0.96), (1.04, 1.92)):
        s.up(s.box(x0, 0.1, x1, 0.62, 5), 1.3, 1.4).up(s.box(x0, 0.72, x1, 1.5, 5), 1.3, 1.4)
        d = s.box(x0 + 0.08, 0.8, x1 - 0.08, 1.42, 4)
        s.up(d, -1.0, 1.2)
        rivets(s, around(x0, 0.1, x1, 0.62, 0.05, 0.2) + around(x0, 0.72, x1, 1.5, 0.05, 0.2), 1.2, 0.5)
        grille(s, x0 + 0.24, 0.26, x1 - 0.24, 0.48)
        if color:
            s.paint(step(0.3, -0.3, d) * 0.9, color, 0.5, 0.1)
    s.up(s.line(1.0, 0, 1.0, 2, 1.2), -2.4, 0.9)
    stripes(s, s.box(0.06, 1.6, 1.94, 1.84))
    s.weather(wear=0.7, rusty=0.4, dirt=0.6, runs=0.4)
    plate = s.box(0.72, 0.9, 1.28, 1.16, 3)
    s.up(plate, 1.8, 0.9).paint(step(0.3, -0.3, plate), "1a1c20", 0.4, 0.3)
    d = s.box(0.79, 0.96, 1.21, 1.10, 2)
    s.paint(step(0.3, -0.3, d), lamp, 0.3, 0.0)
    s.shine(step(0.4, -1.0, d), lit)
    return s


def wall_door():
    return door("", "7d4a14", "ffa63c")


def wall_door_red():
    return door("8c2014", "b3211a", "ff4a2c")


def wall_door_blue():
    return door("1d4486", "1a56b3", "4a8cff")


def gate(color, lamp, lit):
    """Two heavy leaves for a passage of three metres and more, one picture for the whole gate."""
    s = Sheet(4, 4, "2d343b", 0.5, 0.42, 161)
    s.up(s.box(0.03, 0.03, 3.97, 3.97, 4), 1.6, 1.2)
    for x0, x1, way in ((0.14, 1.86, 1), (2.14, 3.86, -1)):
        s.up(s.box(x0, 0.16, x1, 3.2, 6), 1.4, 1.4)
        well = s.box(x0 + 0.16, 0.34, x1 - 0.16, 3.02, 6)
        s.up(well, -2.0, 1.4)
        if color:
            s.paint(step(0.3, -0.3, well) * 0.85, color, 0.5, 0.12)
        a, b = (x0 + 0.2, x1 - 0.2) if way > 0 else (x1 - 0.2, x0 + 0.2)
        for y0, y1 in ((0.4, 1.66), (2.96, 1.7)):  # the braces meet at the lock
            s.up(s.line(a, y0, b, y1, 7), 2.6, 1.2)
        for y in (0.98, 2.42):
            s.up(s.box(x0 + 0.02, y - 0.09, x1 - 0.02, y + 0.09, 3), 2.2, 1.0)
        rivets(s, around(x0, 0.16, x1, 3.2, 0.08, 0.31), 1.6, 0.6)
        grille(s, x0 + 0.5, 0.42, x1 - 0.5, 0.72)
    s.up(s.line(2.0, 0, 2.0, 4, 1.8), -3.0, 1.0)
    stripes(s, s.box(0.1, 3.34, 3.9, 3.84))
    s.weather(wear=0.75, rusty=0.5, dirt=0.65, runs=0.5)
    wheel = s.box(1.42, 1.3, 2.58, 2.06, 5)
    s.up(wheel, 3.0, 1.2).paint(step(0.3, -0.3, wheel), "1a1c20", 0.45, 0.35)
    rivets(s, around(1.42, 1.3, 2.58, 2.06, 0.07, 0.2), 1.2, 0.5)
    d = s.box(1.6, 1.5, 2.4, 1.86, 3)
    s.paint(step(0.3, -0.3, d), lamp, 0.3, 0.0)
    s.shine(step(0.4, -1.0, d), lit)
    return s


def wall_gate():
    return gate("", "7d4a14", "ffa63c")


def wall_gate_red():
    return gate("8c2014", "b3211a", "ff4a2c")


def wall_gate_blue():
    return gate("1d4486", "1a56b3", "4a8cff")


def wall_tech():
    """Machines behind panels: screens, lamps, cables."""
    s = Sheet(4, 4, "333a44", 0.5, 0.3, 111)
    r = np.random.default_rng(21)
    lamps = []
    for x in range(4):
        y = 0.0
        while y < 3.99:
            high = min(4 - y, [0.5, 1.0, 0.75, 0.5][r.integers(4)])
            d = s.box(x + 0.015, y + 0.015, x + 0.985, y + high - 0.015, 2)
            s.up(d, 1.6 + r.uniform(-0.5, 0.8), 1.1)
            s.tone(step(0.5, -0.5, d) * r.uniform(-0.2, 0.12))
            what = r.integers(4)
            if what == 0 and high >= 0.5:
                grille(s, x + 0.15, y + 0.12, x + 0.85, y + high - 0.12)
            elif what == 1 and high >= 0.75:
                lamps.append(("screen", x, y, high))
            else:
                lamps.append(("lamps", x, y, high))
                rivets(s, around(x, y, x + 1, y + high, 0.05, 0.3), 1.1, 0.45)
            y += high
    s.weather(wear=0.45, rusty=0.25, dirt=0.6, runs=0.25)
    for what, x, y, high in lamps:
        if what == "screen":
            d = s.box(x + 0.14, y + 0.14, x + 0.86, y + high - 0.2, 3)
            s.up(d, -1.4, 0.9)
            s.paint(step(0.3, -0.3, d), "04110f", 0.15, 0.0)
            rows = (np.floor(s.y / 6) % 2 == 0) & (np.random.default_rng(x * 7 + int(y * 4)).random((s.H, s.W))[(s.y // 6).astype(int) % s.H, (s.x // 5).astype(int) % s.W] > 0.45)
            s.shine(step(-1.5, -3, d) * rows * 0.55, "3fd9b0")
        else:
            for k in range(3):
                d = s.disc(x + 0.2 + k * 0.11, y + high * 0.5, 1.7)
                on = r.random() < 0.6
                s.up(d, 0.9, 0.7).paint(step(0.3, -0.3, d), ["aa3a18", "b07818", "1c7c70"][k], 0.3, 0.0)
                if on:
                    s.shine(step(0.3, -0.5, d), ["ff5a2a", "ffb03a", "3ae0c0"][k])
    return s


def timber():
    """Rough beams of old spruce, along the picture's width."""
    s = Sheet(2, 2, "6a4a2c", 0.86, 0.0, 311)
    grain = s.noise(3, 5, 3, stretch=9.0)
    s.h += (grain - 0.5) * 1.1
    s.tone((grain - 0.5) * 0.9 + (s.noise(1.0, 3, 5) - 0.5) * 0.4)
    for y in range(8):
        s.up(s.line(0, y * 0.25, 2, y * 0.25, 0.7), -1.1, 0.8)
    r = np.random.default_rng(12)
    for _ in range(12):  # knots
        x, y = r.random() * 2, (r.integers(8) + 0.5) * 0.25
        s.paint(step(2.6, 0.6, np.hypot((s.x / PX - x) * 100, (s.y / PX - y) * 170)) * 0.8, "2c1a0e", 0.9)
    return s.weather(bare="b08a58", rust="2a1a10", wear=0.5, rusty=0.2, dirt=0.7, runs=0.0)


def trim():
    """Heavy steel for pillars, beams and frames: smooth, bolted every half metre."""
    s = Sheet(2, 2, "343a42", 0.48, 0.5, 141)
    s.h += (s.noise(2, 4, 1) - 0.5) * 0.5
    for y in (0.0, 1.0):
        s.up(s.line(0, y, 2, y, 0.5), -0.9, 0.6)
    for y in np.arange(0.25, 2, 0.5):
        rivets(s, [(x + dx, y + dy) for x in np.arange(0.25, 2, 0.5) for dx, dy in ((-0.13, 0), (0.13, 0))], 1.4, 0.7)
    return s.weather(wear=0.6, rusty=0.6, dirt=0.5, runs=0.25)


def pipe():
    """Painted pipe, along the picture's width; seams every metre."""
    s = Sheet(2, 2, "4b5a50", 0.42, 0.3, 151)
    s.h += (s.noise(3, 4, 1) - 0.5) * 0.25
    for x in (0.0, 1.0):
        s.up(s.line(x, 0, x, 2, 1.1), 0.6, 0.5)
    s.paint(step(0.4, -0.4, s.box(0.42, -0.1, 0.62, 2.1)), "b07a1c", 0.5, 0.0)
    return s.weather(wear=0.75, rusty=0.8, dirt=0.3, runs=0.0)


def cable():
    s = Sheet(1, 1, "121316", 0.55, 0.0, 161)
    s.h += np.sin(s.x / PX * 2 * np.pi * 24) * 0.12
    s.tone((s.noise(4, 3, 1) - 0.5) * 0.6)
    return s


def acid():
    """A slow liquid with scum on it; it lights the room itself."""
    s = Sheet(4, 4, "0c2a10", 0.12, 0.0, 121)
    d1, d2, _ = s.cells(2.2, 1, 7)
    warp = s.noise(3, 4, 2)
    web = step(5.5, 0.5, d2 - d1 + (warp - 0.5) * 9)
    s.h += web * 0.5 + (s.noise(4, 3, 3) - 0.5) * 0.8
    s.paint(web, "3b7a1a", 0.4)
    s.shine(web * 0.75 + step(0.5, 0.9, warp) * 0.25, "7de02a")
    for x, y, r in np.random.default_rng(5).random((26, 3)):
        d = s.disc(x * 4, y * 4, 2 + r * 5)
        s.h += 0.5 * step(0.6, -0.6, np.abs(d) - 0.4)
        s.shine(step(0.6, -0.4, np.abs(d) - 0.3), "c8ff6a")
    return s


def wall_nave():
    """The cathedral: tall niches with pointed tops between ribs of black stone, bones laid into them."""
    s = Sheet(4, 4, "4b4348", 0.82, 0.0, 141)
    r = np.random.default_rng(14)
    for row in range(8):
        for k in range(8):
            d = s.box(k * 0.5 + (0.25 if row % 2 else 0) + 0.008, row * 0.5 + 0.008, k * 0.5 + (0.25 if row % 2 else 0) + 0.492, row * 0.5 + 0.492, 2)
            s.up(d, 1.0 + r.uniform(-0.3, 0.3), 1.2)
            s.tone(step(0.5, -0.5, d) * r.uniform(-0.14, 0.12))
    for k in range(4):
        side = np.maximum(s.disc(k + 0.5 - 0.3, 1.1, 62), s.disc(k + 0.5 + 0.3, 1.1, 62))  # two arcs meet in a point
        low = np.maximum(s.box(k + 0.18, 1.1, k + 0.82, 3.5, 0), -1e9)
        niche = np.minimum(np.where(s._dy(1.1) < 0, side, 1e9), low)
        inside = step(0.6, -0.6, niche)
        s.h = s.h * (1 - inside) - 5.0 * inside
        s.tone(-inside * 0.45)
        s.up(np.abs(niche) - 2.6, 2.4, 2.0)
        for n in range(15):  # skulls and long bones behind one another
            x, y = k + 0.5 + r.uniform(-0.22, 0.22), 1.35 + (n % 8) * 0.27 + r.uniform(-0.05, 0.05)
            if n % 3 == 0:
                d = s.disc(x, y, 0)
                s.h += 4.5 * np.sqrt(np.clip(1 - (d / 7.5) ** 2, 0, 1))
                s.paint(step(7.6, 6.6, d), "9a8c70", 0.7)
                for e in (-0.026, 0.026):
                    eye = step(2.1, 1.3, s.disc(x + e, y + 0.01, 0))
                    s.h -= eye * 2.2
                    s.paint(eye, "0c0808", 0.9)
            else:
                a = r.uniform(-0.5, 0.5)
                d = s.line(x - 0.14, y - a * 0.12, x + 0.14, y + a * 0.12, 1.9)
                bone = step(0.3, -0.6, d) * inside
                s.h += bone * 2.0
                s.paint(bone, "83775e", 0.75)
    for x in range(4):
        s.up(s.box(x - 0.09, -0.1, x + 0.09, 4.1, 3), 3.2, 3.0)
        s.up(s.line(x, 0, x, 4, 2.2), 1.6, 2.0)
    s.up(s.box(-0.1, 3.72, 4.1, 3.9, 2), 2.6, 1.6)
    return concrete(s, wet=0.9)


def wall_flesh():
    """What has grown over the stone: sinews, folds, veins with a dull light in them."""
    s = Sheet(4, 4, "4a332f", 0.42, 0.0, 142)
    d1, d2, who = s.cells(1.5, 2, 16)
    s.h += 5.5 * np.sqrt(np.clip((d2 - d1) / 34, 0, 1)) + (s.noise(3, 4, 3, stretch=2.5) - 0.5) * 3.0
    s.tone((who - 0.5) * 0.35)
    fibre = np.sin((s.x / PX * 2 + s.noise(1.5, 3, 5, stretch=2.0) * 2.2) * 2 * np.pi * 7)
    s.h += fibre * 0.28
    s.tone(fibre * 0.07)
    hollow = step(9, 0, d2 - d1)
    s.paint(hollow * 0.75, "140a0a", 0.25)
    s.paint(step(0.6, 0.8, s.noise(2.2, 4, 8)) * 0.6, "86695a", 0.35)
    v1, v2, _ = s.cells(1.1, 21, 22)
    vein = step(2.6, 0.6, v2 - v1)
    s.h += vein * 1.3
    s.paint(vein * 0.8, "241420", 0.3)
    s.shine(step(1.2, 0.2, v2 - v1) * step(0.45, 0.7, s.noise(1.2, 2, 12)) * 0.45, "ff5a28")
    for x, y, k in np.random.default_rng(9).random((9, 3)):  # blisters
        d = s.disc(x * 4, y * 4, 0)
        w = 4 + 5 * k
        s.h += w * 0.55 * np.sqrt(np.clip(1 - (d / w) ** 2, 0, 1))
        s.paint(step(w, w * 0.5, d) * 0.8, "b07a50", 0.2)
    return s


def floor_nave():
    """Black and dark red marble in slabs of half a metre, gilt lines, much worn."""
    s = Sheet(4, 4, "2a262b", 0.28, 0.0, 143)
    r = np.random.default_rng(16)
    vein = step(0.06, 0.0, np.abs(s.noise(1.6, 5, 4) - 0.5))
    for z in range(4):
        for x in range(4):
            d = s.box(x + 0.006, z + 0.006, x + 0.994, z + 0.994, 1)
            s.up(d, 0.6 + r.uniform(-0.12, 0.12), 0.6)
            if (x + z) % 2:
                s.paint(step(0.3, -0.3, d), "451a1c", 0.28)
            s.tone(step(0.5, -0.5, d) * r.uniform(-0.2, 0.2))
            star = np.abs(s._dx(x + 0.5)) * CM + np.abs(s._dy(z + 0.5)) * CM - 20
            s.paint(step(0.4, -0.4, np.abs(star) - 0.9), "8a6a34", 0.4, 0.7)
    s.paint(vein * 0.35, "8c7c78")
    return concrete(s, wet=0.8)


def ichor():
    """Blood, deep and warm; what floats on it shines a little."""
    s = Sheet(4, 4, "3a0406", 0.08, 0.0, 144)
    d1, d2, _ = s.cells(1.7, 1, 12)
    warp = s.noise(2.5, 4, 2)
    web = step(7, 0.5, d2 - d1 + (warp - 0.5) * 12)
    s.h += web * 0.5 + (s.noise(3, 3, 3) - 0.5) * 0.9
    s.paint(web * 0.8, "7a1410", 0.3)
    s.shine(web * 0.35 + step(0.55, 0.95, warp) * 0.3, "c01c0c")
    return s


def exit_pad():
    s = Sheet(2, 2, "2f3a38", 0.45, 0.5, 131)
    s.up(s.box(0.03, 0.03, 1.97, 1.97, 6), 1.4, 1.2)
    s.weather(wear=0.7, rusty=0.2, dirt=0.4, runs=0.0)
    for r in (30, 62, 88):
        s.shine(step(0.5, -0.8, np.abs(s.disc(1, 1, r)) - 1.8), "4affb0")
    return s


def floor_pad():
    """It throws whoever steps on it: rings and arrows of amber light."""
    s = Sheet(2, 2, "2c2f36", 0.45, 0.6, 133)
    s.up(s.box(0.03, 0.03, 1.97, 1.97, 6), 1.4, 1.2)
    s.up(s.disc(1, 1, 90), 1.2, -1.6)
    s.weather(wear=0.8, rusty=0.25, dirt=0.4, runs=0.0)
    for r in (34, 88):
        s.shine(step(0.5, -0.8, np.abs(s.disc(1, 1, r)) - 2.2), "ffb030")
    for r in (52, 70):
        ring = step(0.5, -0.8, np.abs(s.disc(1, 1, r)) - 3.0)
        s.shine(ring * step(-0.1, 0.1, np.sin(np.arctan2(*(np.mgrid[0:ring.shape[0], 0:ring.shape[1]] - np.array(ring.shape)[:, None, None] / 2)) * 6 + r)), "ff7a18")
    return s


def wall_ice():
    """Old ice: large broken faces, white where it has cracked, dark and deep between; rime on what looks up."""
    s = Sheet(4, 4, "3d6480", 0.24, 0.0, 141)
    d1, d2, who = s.cells(1.5, 1, 9)
    e1, e2, _ = s.cells(4.5, 2, 5)
    deep = s.noise(0.8, 4, 3)
    s.h += who * 5.0 + (s.noise(1.5, 3, 4) - 0.5) * 5.0 + step(0, 14, d2 - d1) * 2.2
    s.tone((who - 0.5) * 0.55 + (deep - 0.5) * 0.7)
    s.paint(step(0.45, 0.8, deep) * 0.6, "14304c", 0.16)
    s.paint(step(3.2, 0.2, d2 - d1), "b8dcec", 0.5)
    s.paint(step(0.9, 0.0, e2 - e1) * step(0.45, 0.7, s.noise(1.5, 3, 5)) * 0.8, "9cc8dc", 0.4)
    slope = (np.roll(s.h, 6, 0) - s.h)
    s.paint(step(0.3, 1.6, -slope + (s.noise(9, 3, 6) - 0.5) * 1.2) * 0.75, "d4e6ee", 0.85)
    s.h += (s.noise(20, 3, 7) - 0.5) * 0.35
    s.c = s.c * 0.62 + s.c.mean(2, keepdims=True) * 0.38  # the lamps are blue already
    return s


def floor_snow():
    """Snow the wind has driven into low waves."""
    s = Sheet(4, 4, "77889a", 0.9, 0.0, 142)
    wave = s.noise(1.1, 4, 1, stretch=0.45)
    s.h += wave * 5.0 + s.noise(6, 3, 2) * 0.9 + s.noise(30, 2, 3) * 0.3
    s.tone((wave - 0.5) * 0.3 + (s.noise(28, 2, 4) - 0.5) * 0.14)
    s.paint(step(0.35, 0.1, wave) * 0.5, "4f667c", 0.7)
    s.paint(step(0.86, 0.95, s.noise(40, 1, 5)) * 0.5, "c4d2de", 0.35)
    return s


def floor_ice():
    """The frozen lake where it bears: dark, smooth, few white cracks deep in it."""
    s = Sheet(4, 4, "1c4058", 0.1, 0.0, 143)
    d1, d2, _ = s.cells(0.8, 1, 16)
    s.tone((s.noise(1.0, 4, 2) - 0.5) * 0.8)
    s.paint(step(1.4, 0.0, d2 - d1), "8fc0d4", 0.3)
    s.paint(step(0.62, 0.85, s.noise(1.6, 4, 3)) * 0.75, "a9bccb", 0.8)
    s.h += (s.noise(2, 3, 4) - 0.5) * 0.5 - step(0.8, 0.0, d2 - d1) * 0.4
    return s


def floor_thin():
    """And where it does not: pale, a web of cracks all over it, the water shines through."""
    s = Sheet(3, 3, "4a8ca4", 0.14, 0.0, 144)
    d1, d2, who = s.cells(1.9, 1, 6)
    e1, e2, _ = s.cells(5.0, 2, 4)
    s.tone((who - 0.5) * 0.4 + (s.noise(1.5, 3, 3) - 0.5) * 0.4)
    s.paint(step(2.6, 0.3, d2 - d1), "e4f6fc", 0.45)
    s.paint(step(0.9, 0.0, e2 - e1) * 0.75, "c0e4f0", 0.4)
    s.h += who * 0.8 - step(1.2, 0.0, d2 - d1) * 0.9
    s.shine(step(5.0, 1.0, d2 - d1) * 0.2, "38b4e0")
    return s


def from_picture(name):
    """An old 64 pixel texture: what is bright stands out."""
    a = np.array(Image.open(ROOT / f"assets/textures/{name}.png").convert("RGB")).astype(float) / 255
    s = Sheet(a.shape[1] / PX, a.shape[0] / PX, "000000", 0.72, 0.05)
    s.c = a
    v = a.mean(2)
    s.h = (v - s.blur(v, 12)) * 2.6
    bright = step(0.03, 0.3, a[..., 2] - a[..., 0]) if name == "wall_cryo" else step(0.35, 0.85, a.max(2))  # the water in the tanks, not the metal
    s.glow = a * (GLOWS.get(name, 0) * bright)[..., None]
    return s


GLOWS = {"wall_lab_dark": 0.7, "wall_cryo": 0.5, "wall_rack": 0.7, "wall_switch": 0.8, "wall_switch_on": 0.8, "wall_basalt": 0.9,
         "wall_furnace": 1.0, "ceil_lab_lamp": 1.0, "coolant": 0.6, "slag": 1.0}


def wall_hell():
    """Black rock that broke while it was still soft: tall splinters, fire deep in few of the gaps, split again and again."""
    s = Sheet(4, 4, "2a2224", 0.72, 0.0, 151)
    d1, d2, who = s.cells(1.9, 1, 10)
    e1, e2, small = s.cells(5.0, 2, 5)
    gap = np.where(d2 > 1e8, 50.0, d2 - d1)  # nobody near: the middle of a stone
    s.h += who * 7.0 + (s.noise(2, 4, 4, stretch=2.0) - 0.5) * 4.0 - step(5, 0, gap) * 3.0
    s.tone((who - 0.5) * 0.6 + (s.noise(1.2, 4, 3) - 0.5) * 0.5)
    s.paint(step(0.55, 0.85, s.noise(1.4, 4, 6)) * 0.5, "4a2a22", 0.6)
    s.paint(step(6, 0, gap) * 0.85, "0a0606", 0.9)
    hot = step(0.52, 0.72, s.noise(0.8, 3, 9))
    s.shine(step(2.8, 0.3, gap) * hot, "ff5a10")
    s.shine(step(1.0, 0.0, gap) * hot, "ffc050")
    s.h += small * 2.2 - step(1.6, 0, e2 - e1) * 1.2  # each of them has split again
    s.tone((small - 0.5) * 0.22 - step(1.4, 0, e2 - e1) * 0.35)
    s.h += (s.noise(18, 3, 7) - 0.5) * 0.7
    return s


def floor_hell():
    """Plates of cooled lava, bones trodden into them; in some gaps it still glows."""
    s = Sheet(4, 4, "2c2526", 0.8, 0.0, 152)
    d1, d2, who = s.cells(1.7, 1, 9)
    gap = np.where(d2 > 1e8, 50.0, d2 - d1)  # nobody near: the middle of a stone
    rope = np.sin((s.noise(1.0, 3, 5) * 5 + who * 3) * 2 * np.pi)
    s.h += who * 2.6 + rope * 0.45 + (s.noise(5, 4, 2) - 0.5) * 1.6 - step(4, 0, gap) * 2.2
    s.tone((who - 0.5) * 0.45 + rope * 0.07 + (s.noise(1.5, 4, 3) - 0.5) * 0.4)
    s.paint(step(5, 0, gap) * 0.8, "0c0706", 0.9)
    hot = step(0.56, 0.74, s.noise(0.7, 3, 8))
    s.shine(step(2.4, 0.3, gap) * hot, "f04c0c")
    s.shine(step(0.8, 0.0, gap) * hot, "ffb040")
    r = np.random.default_rng(3)
    for _ in range(9):
        x, z, a = r.random() * 4, r.random() * 4, r.random() * np.pi
        bone = step(0.5, -0.8, s.line(x - 0.11 * np.cos(a), z - 0.11 * np.sin(a), x + 0.11 * np.cos(a), z + 0.11 * np.sin(a), 1.7))
        s.h += bone * 1.2
        s.paint(bone * 0.8, "6e5c4c", 0.75)
    return s


SURFACES = [timber, trim, pipe, cable, wall_metal, wall_pipes, wall_hazard, wall_block, floor_slab, floor_grate, floor_lift, ceil_panel, ceil_lamp, crate, container_red, container_blue, container_green, riser, lift_side,
            wall_door, wall_door_red, wall_door_blue, wall_gate, wall_gate_red, wall_gate_blue, wall_tech, wall_nave, wall_flesh, floor_nave, ichor, acid, exit_pad, floor_pad, wall_ice, floor_snow, floor_ice, floor_thin, wall_hell, floor_hell]


def main(names):
    own = {f.__name__: f for f in SURFACES}
    if names[:1] == ["look"]:
        parts = [own[n]().lit() for n in names[2:]]
        high = max(p.shape[0] for p in parts)
        parts = [np.tile(p, (high // p.shape[0], high // p.shape[1], 1)) for p in parts]
        sheet = Image.new("RGB", (sum(p.shape[1] for p in parts) + 6 * (len(parts) - 1), high), "white")
        x = 0
        for p in parts:
            sheet.paste(Image.fromarray((p * 255).astype("uint8")), (x, 0))
            x += p.shape[1] + 6
        sheet.save(names[1])
        return
    for name in names or own:
        (own[name]() if name in own else from_picture(name)).save(name)
        print(name)
    if not names:
        for f in sorted((ROOT / "assets/textures").glob("*.png")):
            if f.stem not in own and f.stem != "sky":
                from_picture(f.stem).save(f.stem)
                print(f.stem, "(from its picture)")


if __name__ == "__main__":
    main(sys.argv[1:])
