"""A tiny sculpting kit: figures of balls, limbs and boxes, turned into pixel
pictures with a few shades per material. Used by make_monsters.py.

Figures stand at the origin, look along +z, x to their left hand side as seen
by the viewer's right, y up; metres.
"""
import numpy as np
from PIL import Image

BAYER = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) + 0.5) / 16 - 0.5


def hexes(text):
    return np.array([[int(h[i:i + 2], 16) for i in (0, 2, 4)] for h in text.split()], float)


def turn(axis, degrees):
    a = np.radians(degrees)
    c, s = np.cos(a), np.sin(a)
    return np.array({"x": [[1, 0, 0], [0, c, -s], [0, s, c]], "y": [[c, 0, s], [0, 1, 0], [-s, 0, c]],
                     "z": [[c, -s, 0], [s, c, 0], [0, 0, 1]]}[axis])


class Clay:
    def __init__(self, materials):
        """materials: name -> "dark .. light" hex shades, or ("glow", shades)."""
        self.names = list(materials)
        self.ramps = [hexes(m[1] if isinstance(m, tuple) else m) for m in materials.values()]
        self.glows = [isinstance(m, tuple) for m in materials.values()]
        self.parts = []  # (distance function, material, kind)
        self.balls = []  # for each a ball it is inside of: (middle, radius)

    def _add(self, f, mat, kind, middle, radius):
        self.parts.append((f, self.names.index(mat), kind))
        self.balls.append((middle, float(radius)))
        return self

    def ball(self, c, r, mat, kind="soft", rot=None):
        c, r = np.array(c, float), np.broadcast_to(np.array(r, float), 3)

        def f(p):
            q = p - c
            if rot is not None:
                q = q @ rot
            k = np.linalg.norm(q / r, axis=1)
            g = np.linalg.norm(q / (r * r), axis=1)
            return np.where(g > 1e-9, k * (k - 1) / np.maximum(g, 1e-9), -r.min())
        return self._add(f, mat, kind, c, r.max())

    def limb(self, a, b, ra, rb, mat, kind="soft"):
        a, b = np.array(a, float), np.array(b, float)
        ab, n = b - a, max(float((b - a) @ (b - a)), 1e-9)

        def f(p):
            t = np.clip(((p - a) @ ab) / n, 0, 1)
            return np.linalg.norm(p - a - t[:, None] * ab, axis=1) - (ra + (rb - ra) * t)
        return self._add(f, mat, kind, (a + b) / 2, n ** 0.5 / 2 + max(ra, rb))

    def box(self, c, half, mat, kind="hard", edge=0.015, rot=None):
        c, half = np.array(c, float), np.array(half, float) - edge

        def f(p):
            q = p - c
            if rot is not None:
                q = q @ rot
            q = np.abs(q) - half
            return np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(axis=1), 0) - edge
        return self._add(f, mat, kind, c, np.linalg.norm(half + edge))

    def tube(self, a, b, r, mat, kind="hard", inner=0.0):
        """A cylinder with flat ends, hollow if `inner`."""
        a, b = np.array(a, float), np.array(b, float)
        n = np.linalg.norm(b - a)
        u = (b - a) / n

        def f(p):
            q = p - a
            y = q @ u
            d = np.linalg.norm(q - y[:, None] * u, axis=1)
            side = d - r if not inner else np.maximum(d - r, inner - d)
            end = np.abs(y - n / 2) - n / 2
            return np.minimum(np.maximum(side, end), 0) + np.hypot(np.maximum(side, 0), np.maximum(end, 0))
        return self._add(f, mat, kind, (a + b) / 2, np.hypot(n / 2, r))

    def field(self, p, melt):
        """Distance and material. `soft` parts melt together, `paint` only colours what it covers."""
        soft, hard, best, mat = [], None, np.full(len(p), np.inf), np.zeros(len(p), int)
        for f, m, kind in self.parts:
            if kind == "paint":
                continue
            d = f(p)
            near = d < best
            best = np.where(near, d, best)
            mat = np.where(near, m, mat)
            if kind == "soft":
                soft.append(d)
            else:
                hard = d if hard is None else np.minimum(hard, d)
        out = hard if hard is not None else np.full(len(p), np.inf)
        if soft:
            s = np.array(soft)
            low = s.min(axis=0)
            out = np.minimum(out, low - melt * np.log(np.exp(-(s - low) / melt).sum(axis=0)))
        return out, mat

    def painted(self, p, mat):
        for f, m, kind in self.parts:
            if kind == "paint":
                mat = np.where(f(p) < 0, m, mat)
        return mat

    def shoot(self, origin, direction, w, h, pose, melt, reach, grain, light, lit=False):
        """March all rays at once; `pose` = (rotation, shift) puts the figure into the scene.
        `lit`: the lamps of the game will light the picture, so it has only faint shadows of its own.
        self.relief is made beside it: red and green where a pixel faces, blue what glows."""
        rot, shift = pose
        o = (origin - shift) @ rot
        v = direction @ rot
        t = np.zeros(len(o))
        live = np.ones(len(o), bool)
        hit = np.zeros(len(o), bool)
        for _ in range(60):
            i = np.flatnonzero(live)
            if not len(i):
                break
            d, _m = self.field(o[i] + v[i] * t[i, None], melt)
            hit[i[d < 0.002]] = True
            t[i] += np.maximum(d, 0.001) * 0.9
            live[i[(d < 0.002) | (t[i] > reach)]] = False
        rgba = np.zeros((w * h, 4), "uint8")
        i = np.flatnonzero(hit)
        depth = np.full(w * h, np.inf)
        if not len(i):
            return Image.fromarray(rgba.reshape(h, w, 4))
        depth[i] = t[i]
        p = o[i] + v[i] * t[i, None]
        e = 0.004
        d0, mat = self.field(p, melt)
        n = np.stack([self.field(p + np.eye(3)[k] * e, melt)[0] - d0 for k in range(3)], 1)
        n /= np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]
        mat = self.painted(p, mat)
        world = n @ rot.T
        key = np.array(light, float)
        key /= np.linalg.norm(key)
        room = np.clip(self.field(p + n * 0.09, melt)[0] / 0.09, 0, 1)
        facing = np.clip(-(world * direction[i]).sum(axis=1), 0, 1)
        if lit:
            shade = 0.36 + 0.3 * np.clip(world @ key, 0, 1) + 0.16 * facing + 0.1 * np.clip(world[:, 1], 0, 1)
        else:
            shade = 0.1 + 0.72 * np.clip(world @ key, 0, 1) + 0.14 * facing + 0.1 * np.clip(world[:, 1], 0, 1)
        way = np.full((w * h, 3), 0.5)
        way[:, 2] = 0
        way[i, :2] = world[:, :2] * 0.5 + 0.5
        way[i, 2] = np.array(self.glows, float)[mat]
        self.relief = Image.fromarray((way.reshape(h, w, 3) * 255 + 0.5).astype("uint8"))
        shade *= 0.45 + 0.55 * room
        g = np.sin(p[:, 0] * 41 + 2 * np.sin(p[:, 1] * 23)) * np.sin(p[:, 1] * 37 + 2 * np.sin(p[:, 2] * 29)) * np.sin(p[:, 2] * 43 + p[:, 0] * 17)
        shade += grain * g
        # a step down in depth draws a dark line on the part behind
        z = depth.reshape(h, w)
        pad = np.pad(z, 1, constant_values=np.inf)
        front = np.minimum.reduce([pad[1:-1, :-2], pad[1:-1, 2:], pad[:-2, 1:-1], pad[2:, 1:-1]])
        with np.errstate(invalid="ignore"):
            shade -= 0.2 * ((z - front).reshape(-1)[i] > 0.08)
        yy, xx = np.divmod(i, w)
        dither = BAYER[yy % 4, xx % 4]
        for k, ramp in enumerate(self.ramps):
            on = mat == k
            s = np.maximum(shade[on], 0.62) if self.glows[k] else shade[on]
            step = np.clip(np.floor(s * len(ramp) + dither[on] * 0.55), 0, len(ramp) - 1).astype(int)
            rgba[i[on], :3] = ramp[step]
        rgba[i, 3] = 255
        return Image.fromarray(rgba.reshape(h, w, 4))

    def stand(self, w, h, ppm, yaw=0.0, pose=None, melt=0.03, pitch=9.0, grain=0.07, foot=2, lit=False):
        """A picture from the side, as the player sees a figure; its feet `foot` pixels above the edge."""
        j, i = np.mgrid[0:h, 0:w].reshape(2, -1)
        cam = turn("x", pitch)
        o = np.stack([(i - w / 2 + 0.5) / ppm, (h - foot - j - 0.5) / ppm, np.full(len(i), 3.0)], 1) @ cam.T
        v = np.tile(np.array([0, 0, -1.0]) @ cam.T, (len(i), 1))
        rot, shift = pose if pose else (np.eye(3), np.zeros(3))
        spin = turn("y", yaw)
        return self.shoot(o, v, w, h, (spin @ rot, spin @ shift), melt, 6.5, grain, (-0.5, 0.8, 0.6), lit)

    def in_hand(self, w, h, zoom=1.0, shift=(0, 0, 0), melt=0.008, grain=0.04):
        """A picture of a weapon held before the eyes: it points along -z, the edge above is the crosshair."""
        j, i = np.mgrid[0:h, 0:w].reshape(2, -1)
        f = 205.0 * zoom
        v = np.stack([(i - w / 2 + 0.5) / f, -0.035 - (j + 0.5) / f, np.full(len(i), -1.0)], 1)
        v /= np.linalg.norm(v, axis=1)[:, None]
        o = np.zeros_like(v)
        return self.shoot(o, v, w, h, (np.eye(3), np.array(shift, float)), melt, 2.6, grain, (-0.45, 0.85, 0.5))
