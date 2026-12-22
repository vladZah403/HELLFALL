"""A tiny sculpting kit: figures of balls, limbs and boxes, turned into pixel
pictures with a few shades per material. Used by make_monsters.py.

Figures stand at the origin, look along +z, x to their left hand side as seen
by the viewer's right, y up; metres.
"""
from contextlib import contextmanager
from math import pi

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


def _waves(p, f, twist=2.0):
    x, y, z = p[:, 0] * f, p[:, 1] * f, p[:, 2] * f
    return np.sin(x + twist * np.sin(y * 0.7 + 1.3)) * np.sin(y + twist * np.sin(z * 0.8 + 0.4)) * np.sin(z + twist * np.sin(x * 0.6 + 2.1))


FEEL = {  # how a surface is: -1 low .. 1 high
    "hide": lambda p: 0.55 * _waves(p, 34) + 0.45 * _waves(p, 78, 3.0),
    "sinew": lambda p: np.sin(p[:, 0] * 95 + 3 * np.sin(p[:, 1] * 21) + p[:, 2] * 60) * 0.7 + 0.3 * _waves(p, 60),
    "bone": lambda p: 0.5 * _waves(p, 26) - 0.9 * (np.abs(_waves(p, 17, 3.4)) < 0.035),  # cracks
    "horn": lambda p: np.sin((p[:, 1] - p[:, 2] * 0.5) * 210) * 0.8 + 0.2 * _waves(p, 60),
    "metal": lambda p: 0.4 * _waves(p, 22) + 0.9 * (_waves(p, 71, 3.0) > 0.52) - 0.6 * (_waves(p, 47, 3.0) < -0.5),  # worn, pitted
    "cloth": lambda p: 0.75 * _waves(p, 21, 3.0) + 0.4 * np.sin(p[:, 1] * 62 + 2.6 * np.sin(p[:, 0] * 15 + 1) + 1.7 * np.sin(p[:, 2] * 18)),  # folds
    "shell": lambda p: 0.7 * np.sin(p[:, 2] * 74 + 2.4 * np.sin(p[:, 0] * 16)) + 0.3 * _waves(p, 52),
}


class Clay:
    def __init__(self, materials):
        """materials: name -> "dark .. light" hex shades, or ("glow", shades)."""
        self.names = list(materials)
        self.ramps = [hexes(m[1] if isinstance(m, tuple) else m) for m in materials.values()]
        self.glows = [isinstance(m, tuple) for m in materials.values()]
        self.parts = []  # (distance function, material, kind)
        self.balls = []  # for each a ball it is inside of: (middle, radius)
        self.homes = []  # for each where its pattern is at home: (turned, shift), or None
        self.place = self.home = None

    def _add(self, f, mat, kind, middle, radius):
        if self.place:
            turned, shift = self.place
            own, middle = f, turned @ middle + shift

            def f(p):
                return own((p - shift) @ turned)
        self.parts.append((f, self.names.index(mat), kind))
        self.balls.append((middle, float(radius)))
        self.homes.append(self.home or self.place)
        return self

    @contextmanager
    def put(self, turned, shift):
        """What is made inside is turned, then shifted, and its pattern goes along with it."""
        was = self.place
        a, b = was or (np.eye(3), np.zeros(3))
        self.place = (a @ turned, a @ np.array(shift, float) + b)
        yield
        self.place = was

    @contextmanager
    def along(self, turned, shift):
        """What is made inside stays where it is, only its pattern belongs to a thing turned and shifted like that."""
        was, self.home = self.home, (turned, np.array(shift, float))
        yield
        self.home = was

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

    def plate(self, c, r, mat, way, reach, hole=0.0, thick=0.014, kind="hard", rot=None, cuts=()):
        """A piece of a hollow ellipsoid: what lies between `hole` and `reach` degrees from the direction `way`.
        `cuts`: (direction, metres) from the middle, what is beyond is gone."""
        c, r = np.array(c, float), np.broadcast_to(np.array(r, float), 3)
        way = np.array(way, float) / np.linalg.norm(way)
        r0, r1 = np.radians(hole), np.radians(reach)
        cuts = [(np.array(n, float) / np.linalg.norm(n), far) for n, far in cuts]

        def f(p):
            q = p - c
            u = q if rot is None else q @ rot
            k, g = np.linalg.norm(u / r, axis=1), np.linalg.norm(u / (r * r), axis=1)
            d = np.abs(np.where(g > 1e-9, k * (k - 1) / np.maximum(g, 1e-9), -r.min())) - thick
            far = np.linalg.norm(q, axis=1)
            a = np.arccos(np.clip(q @ way / np.maximum(far, 1e-9), -1, 1))
            d = np.maximum(d, far * np.sin(np.clip(a - r1, -pi / 2, pi / 2)))
            if hole:
                d = np.maximum(d, far * np.sin(np.clip(r0 - a, -pi / 2, pi / 2)))
            for n, m in cuts:
                d = np.maximum(d, q @ n - m)
            return d
        return self._add(f, mat, kind, c, r.max() + thick)

    def field(self, p, melt):
        """Distance and material. `soft` parts melt together, `paint` only colours what it covers.
        self.who: which part is the nearest."""
        soft, hard, best, who = [], None, np.full(len(p), np.inf), np.zeros(len(p), int)
        for i, (f, _m, kind) in enumerate(self.parts):
            if kind == "paint":
                continue
            d = f(p)
            near = d < best
            best = np.where(near, d, best)
            who = np.where(near, i, who)
            if kind == "soft":
                soft.append(d)
            else:
                hard = d if hard is None else np.minimum(hard, d)
        out = hard if hard is not None else np.full(len(p), np.inf)
        if soft:
            s = np.array(soft)
            low = s.min(axis=0)
            out = np.minimum(out, low - melt * np.log(np.exp(-(s - low) / melt).sum(axis=0)))
        self.who = who
        return out, np.array([m for _f, m, _kind in self.parts])[who]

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

    def statue(self, w, h, ppm, yaw=0.0, pose=None, melt=0.02, pitch=9.0, foot=4, scale=2, feel=None, floor=False):
        """The same view for the lamps of the game, finer: `scale` x `scale` rays to a pixel, and a pixel takes what
        most of them met. The colours tell only of the thing itself: light edges, dark folds, its own pattern;
        `feel`: for a material how its surface is, see FEEL; `floor`: what is below it is not seen.
        Returns the picture and its relief (see shoot)."""
        rot, shift = pose if pose else (np.eye(3), np.zeros(3))
        cam, spin = turn("x", pitch), turn("y", yaw)
        view = cam.T @ spin @ rot  # from the figure to the screen: x right, y up, z to the eye
        off = cam.T @ spin @ shift
        W, H = w * scale, h * scale
        mat, shade, depth, face = np.full((H, W), -1), np.zeros((H, W)), np.full((H, W), np.inf), np.zeros((H, W, 3))
        spots = [(view @ m + off, r + melt * 2.5) for m, r in self.balls]
        whole, homes = self.parts, self.homes
        step = 24 * scale
        for y0 in range(0, H, step):
            for x0 in range(0, W, step):
                j, i = np.mgrid[y0:min(H, y0 + step), x0:min(W, x0 + step)].reshape(2, -1)
                sx, sy = (i + 0.5) / scale / ppm - w / 2 / ppm, (h - foot - (j + 0.5) / scale) / ppm
                seen = [n for n, (m, r) in enumerate(spots) if sx.min() - r < m[0] < sx.max() + r and sy.min() - r < m[1] < sy.max() + r]
                self.parts, self.homes = [whole[n] for n in seen], [homes[n] for n in seen]
                if not any(kind != "paint" for _f, _m, kind in self.parts):
                    continue
                o = (np.stack([sx, sy, np.full(len(i), 3.0)], 1) - off) @ view
                v = np.array([0, 0, -1.0]) @ view
                k, s, d, n = self._carve(o, v, melt, feel or {}, floor)
                mat[j, i], shade[j, i], depth[j, i], face[j, i] = k, s, d, n @ (spin @ rot).T
        self.parts, self.homes = whole, homes
        cut = lambda a: a.reshape(h, scale, w, scale, *a.shape[2:]).swapaxes(1, 2).reshape(h, w, scale * scale, *a.shape[2:])  # noqa: E731
        m, s, z, f = cut(mat), cut(shade), cut(depth), cut(face)
        best = np.stack([(m == k).sum(2) for k in range(-1, len(self.names))], 2).argmax(2) - 1
        own = m == best[..., None]
        count = np.maximum(own.sum(2), 1)
        s = (s * own).sum(2) / count
        f = (f * own[..., None]).sum(2)
        f /= np.maximum(np.linalg.norm(f, axis=2), 1e-9)[..., None]
        z = np.where(own, z, np.inf).min(2)
        pad = np.pad(z, 1, constant_values=np.inf)
        front = np.minimum.reduce([pad[1:-1, :-2], pad[1:-1, 2:], pad[:-2, 1:-1], pad[2:, 1:-1]])
        with np.errstate(invalid="ignore"):  # a dark line on what is behind an edge
            s = s - 0.24 * ((z - front) > 0.05)
        dither = np.tile(BAYER, (h // 4 + 1, w // 4 + 1))[:h, :w]
        out, relief = np.zeros((h, w, 4), "uint8"), np.zeros((h, w, 3))
        relief[..., :2] = 0.5
        for k, ramp in enumerate(self.ramps):
            on = best == k
            v = 0.12 + 0.86 * np.clip(f[on, 2], 0, 1) ** 1.6 + 0.4 * (s[on] - 0.6) if self.glows[k] else s[on]  # fire is hottest in its middle
            out[on, :3] = ramp[np.clip(np.floor(v * len(ramp) + dither[on] * 0.34), 0, len(ramp) - 1).astype(int)]
            out[on, 3] = 255
            relief[on, :2] = f[on, :2] * 0.5 + 0.5
            relief[on, 2] = self.glows[k]
        self.relief = Image.fromarray((relief * 255 + 0.5).astype("uint8"))
        return Image.fromarray(out)

    def _carve(self, o, v, melt, feel, floor=False):
        """Rays with one direction: material, shade, depth and the way the surface faces."""
        n = len(o)
        t, mat, shade, face = np.zeros(n), np.full(n, -1), np.zeros(n), np.zeros((n, 3))
        live, hit = np.arange(n), []
        for _ in range(80):
            if not len(live):
                break
            d, _m = self.field(o[live] + v * t[live, None], melt)
            near = d < 0.0015
            hit.append(live[near])
            t[live] += np.where(near, 0, np.maximum(d, 0.001) * 0.88)
            live = live[~near & (t[live] < 6.5)]
        i = np.concatenate(hit) if hit else np.zeros(0, int)
        if floor:
            i = i[o[i, 1] + v[1] * t[i] > -0.003]
        depth = np.full(n, np.inf)
        if not len(i):
            return mat, shade, depth, face
        depth[i] = t[i]
        p, e = o[i] + v * t[i, None], 0.007
        d0, m = self.field(p, melt)
        own = [id(q) if q else 0 for q in self.homes]  # which parts share a pattern
        homes = {id(q): q for q in self.homes if q}
        home = np.array(own)[self.who]
        side = np.stack([[self.field(p + s * np.eye(3)[k] * e, melt)[0] for s in (1, -1)] for k in range(3)])
        g = (side[:, 0] - side[:, 1]).T
        g /= np.maximum(np.linalg.norm(g, axis=1), 1e-9)[:, None]
        bend = np.clip((side.sum((0, 1)) - 6 * d0) / e * 0.55, -0.5, 0.5)  # an edge or a fold
        m = self.painted(p, m)
        close = np.clip(self.field(p + g * 0.028, melt)[0] / 0.028, 0, 1)
        room = np.clip(self.field(p + g * 0.12, melt)[0] / 0.12, 0, 1)
        s = 0.57 + 0.36 * bend + 0.16 * g[:, 1] - 0.3 * (1 - close) - 0.26 * (1 - room)
        for name, (kind, deep) in feel.items():
            f, mine = FEEL[kind], m == self.names.index(name)
            for h in np.unique(home[mine]):
                on = mine & (home == h)
                turned, shift = homes.get(h, (np.eye(3), np.zeros(3)))
                q = (p[on] - shift) @ turned
                a = f(q)
                s[on] += a * deep
                slope = np.stack([f(q + np.eye(3)[k] * 0.004) - a for k in range(3)], 1)  # and the lamps see it too
                q = g[on] - slope @ turned.T * deep * 2.2
                g[on] = q / np.maximum(np.linalg.norm(q, axis=1), 1e-9)[:, None]
        mat[i], shade[i], face[i] = m, s, g
        return mat, shade, depth, face

    def in_hand(self, w, h, zoom=1.0, shift=(0, 0, 0), melt=0.008, grain=0.04):
        """A picture of a weapon held before the eyes: it points along -z, the edge above is the crosshair."""
        j, i = np.mgrid[0:h, 0:w].reshape(2, -1)
        f = 205.0 * zoom
        v = np.stack([(i - w / 2 + 0.5) / f, -0.035 - (j + 0.5) / f, np.full(len(i), -1.0)], 1)
        v /= np.linalg.norm(v, axis=1)[:, None]
        o = np.zeros_like(v)
        return self.shoot(o, v, w, h, (np.eye(3), np.array(shift, float)), melt, 2.6, grain, (-0.45, 0.85, 0.5))
