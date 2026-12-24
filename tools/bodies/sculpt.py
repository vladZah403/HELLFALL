"""A figure of figures.py becomes a real body: mesh, skin, skeleton, movements. Blender does what Blender is good at.

python tools/bodies/sculpt.py hunter [--faces=9000]     (BLENDER = path of blender.exe, if it is not the portable one)

1. the distances to the clay on a grid              -> Blender (body.py): the mesh, fewer faces, its unwrapping
2. every texel asks the clay for its colour,
   every corner which bones carry it                -> Blender: skeleton, movements, assets/bodies/NAME.glb and a .blend
"""
import os
import subprocess
import sys
import tempfile
from math import atan2, degrees
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import figures as F  # noqa: E402
from bones import SIDES, axes, between, unit  # noqa: E402
from clay import BAYER, Clay, turn  # noqa: E402

V = np.array
ROOT = HERE.parent.parent
FINE = 0.005  # metres between the points of the grid
MELT = 0.02
SKIN = 512  # texels
LONG = {"idle": 3.0, "walk": 1.0, "wind": 1.0, "strike": 1.0, "pain_1": 1.0, "pain_2": 1.0, "death_1": 1.0, "death_2": 1.0}  # seconds
KEYS = {"idle": 12, "walk": 24, "wind": 12, "strike": 10, "pain_1": 6, "pain_2": 6, "death_1": 24, "death_2": 24}
UP = {"spine": "pelvis", "chest": "spine", "neck": "chest", "skull": "neck", "jaw": "skull"}
for _s in "lr":
    UP.update({"thigh_" + _s: "pelvis", "shin_" + _s: "thigh_" + _s, "hock_" + _s: "shin_" + _s, "toes_" + _s: "hock_" + _s,
               "arm_" + _s: "chest", "fore_" + _s: "arm_" + _s, "hand_" + _s: "fore_" + _s})
ORDER = ["pelvis"] + list(UP)


def frames(b, p):
    """Where every bone is: (turned, shift), the same that the sculptor uses to put its parts."""
    low, high, skull = b.pelvis(p), b.trunk(p), b.skull(p)
    out = {"pelvis": low, "spine": between(low, high), "chest": high, "skull": skull}
    girdle = b.chest0 + (0, 0.13, -0.005)
    turned = between(high, skull)[0]
    out["neck"] = turned, high[0] @ girdle + high[1] - turned @ girdle
    hinge = b.head0 + turn("x", 26) @ V((0, -0.05, 0.01)) * 1.14
    r = skull[0] @ turn("x", degrees(atan2(0.12 + 0.06 * p["gape"], 0.28)))
    out["jaw"] = r, skull[0] @ hinge + skull[1] - r @ hinge
    for j, s in enumerate("lr"):
        rest, now, h0, h = b.leg(p, j)
        for i, name in enumerate(("thigh_", "shin_", "hock_")):
            r = axes(now[i + 1] - now[i], h) @ axes(rest[i + 1] - rest[i], h0).T
            out[name + s] = r, now[i] - r @ rest[i]
        out["toes_" + s] = p["sole"][j], now[3]
        rest, now, h0, h = b.arm(p, j)
        for i, name in enumerate(("arm_", "fore_")):
            r = axes(now[i + 1] - now[i], h) @ axes(rest[i + 1] - rest[i], h0).T
            out[name + s] = r, now[i] - r @ rest[i]
        reach = unit(p["reach"][j])
        side = unit(np.cross(reach, p["flat"][j] if "flat" in p else (0, 0.4, 1.0)))
        out["hand_" + s] = np.stack([side, np.cross(side, reach), reach], 1), now[2]
    return out


def joints(b, p):
    """Where every bone begins and ends, for the skeleton."""
    f = frames(b, p)
    at = lambda n, q: f[n][0] @ V(q, float) + f[n][1]  # noqa: E731
    out = {"pelvis": (at("pelvis", b.hips0), at("pelvis", b.hips0 + (0, 0.1, 0)))}
    out["spine"] = out["pelvis"][1], at("chest", b.chest0 + (0, -0.1, -0.03))
    out["chest"] = out["spine"][1], at("chest", b.chest0 + (0, 0.13, -0.02))
    out["neck"] = out["chest"][1], at("skull", b.head0 + (0, 0, -0.04))
    out["skull"] = out["neck"][1], at("skull", b.head0 + turn("x", 26) @ V((0, 0, 0.3)))
    tilt = turn("x", 26)
    out["jaw"] = at("jaw", b.head0 + tilt @ V((0, -0.05, 0.01))), at("jaw", b.head0 + tilt @ V((0, -0.1, 0.3)))
    for j, s in enumerate("lr"):
        n = b.leg(p, j)[1]
        out["thigh_" + s], out["shin_" + s], out["hock_" + s] = (n[0], n[1]), (n[1], n[2]), (n[2], n[3])
        out["toes_" + s] = n[3], n[3] + p["sole"][j] @ V((0, 0, 0.15))
        n = b.arm(p, j)[1]
        out["arm_" + s], out["fore_" + s] = (n[0], n[1]), (n[1], n[2])
        out["hand_" + s] = n[2], n[2] + unit(p["reach"][j]) * 0.2
    return out


def bind_hunter(b):
    """As it stands for the sculptor: nothing touches what it is not grown to. No two bones are turned alike: see owners()."""
    return b.pose((0, 0.95, -0.1), (0, 1), (0, 3), (0, 5), foot=[(-0.27, 0.055, 0.0), (0.27, 0.055, 0.0)], sole=[(0, 0), (0, 0)], shank=[(0, 0.8, -0.6)] * 2,
                  hand=[("chest", -0.62, -0.22, 0.12), ("chest", 0.62, -0.22, 0.12)], reach=[(-0.55, -0.75, 0.35), (0.55, -0.75, 0.35)], gape=0.7)


BODIES = {"hunter": (F.HORNED, bind_hunter, {"jaw": 5})}  # its bones, how it stands, how many of the last parts of the skull are its jaw


def owners(c, f, jaw):
    """Which bone carries which part of the clay: the one that stands where the part was put."""
    same = lambda a, b: a is not None and np.allclose(a[0], b[0], atol=1e-6) and np.allclose(a[1], b[1], atol=1e-6)  # noqa: E731
    out = []
    for place, home, (middle, _r) in zip(c.places, c.homes, c.balls):
        name = next((n for n in ORDER if same(place, f[n])), None)
        if name is None:
            name = "spine" if same(home, f["spine"]) else "neck" if same(home, f["chest"]) else "hand_l" if middle[0] < 0 else "hand_r"
        out.append(name)
    skull = [i for i, n in enumerate(out) if n == "skull"]
    for i in skull[-jaw:]:
        out[i] = "jaw"
    return out


class Marked(Clay):
    """It remembers where each part was put."""
    def _add(self, *a):
        self.places = getattr(self, "places", [])
        self.places.append(self.place)
        return super()._add(*a)


def near_parts(c, lo, hi, room):
    """The clay with only those parts that reach into a box."""
    few = [i for i, (m, r) in enumerate(c.balls) if np.all(m + r + room > lo) and np.all(m - r - room < hi)]
    one = Clay({})
    one.names, one.ramps, one.glows = c.names, c.ramps, c.glows
    one.parts, one.balls, one.homes = [c.parts[i] for i in few], [c.balls[i] for i in few], [c.homes[i] for i in few]
    return one, few


def in_boxes(p, size):
    """Points in groups that lie together."""
    key = np.floor(p / size).astype(int)
    _u, back = np.unique(key, axis=0, return_inverse=True)
    order = np.argsort(back.ravel(), kind="stable")
    return np.split(order, np.flatnonzero(np.diff(back.ravel()[order])) + 1)


def grid(c):
    lo = np.min([m - r for m, r in c.balls], 0) - 0.03
    hi = np.max([m + r for m, r in c.balls], 0) + 0.03
    n = (np.ceil((hi - lo) / FINE / 16) * 16).astype(int)
    out = np.full(n, 0.03, "float32")
    for i in range(0, n[0], 16):
        for j in range(0, n[1], 16):
            for k in range(0, n[2], 16):
                a = lo + V((i, j, k)) * FINE
                one, few = near_parts(c, a, a + 16 * FINE, 0.03)
                if not any(kind != "paint" for _f, _m, kind in one.parts):
                    continue
                p = a + np.stack(np.mgrid[0:16, 0:16, 0:16], -1).reshape(-1, 3) * FINE
                out[i:i + 16, j:j + 16, k:k + 16] = np.clip(one.field(p, MELT)[0], -0.03, 0.03).reshape(16, 16, 16)
    return out, lo


def weights(c, own, b, f, p):
    """How much each bone carries a corner: soft where two of them meet."""
    out = np.zeros((len(p), len(ORDER)))
    solid = [i for i, q in enumerate(c.parts) if q[2] != "paint"]
    far = np.full((len(p), len(ORDER)), 9.0)
    for i in solid:
        k = ORDER.index(own[i])
        far[:, k] = np.minimum(far[:, k], c.parts[i][0](p))
    best = far.argmin(1)
    near = np.exp(-np.maximum(0, far - far.min(1)[:, None]) / 0.012)
    for k, name in enumerate(ORDER):  # only its own bone and those it is joined to
        on = best == k
        kin = [i for i, n in enumerate(ORDER) if n == name or UP.get(name) == n or UP.get(n) == name]
        out[np.ix_(on, kin)] = near[np.ix_(on, kin)]
    at = lambda n, q: f[n][0] @ q + f[n][1]  # noqa: E731
    for name, a, e, first, last in (("spine", at("pelvis", b.hips0 + (0, 0.02, 0)), at("chest", b.chest0 + (0, -0.08, 0)), "pelvis", "chest"),
                                    ("neck", at("chest", b.chest0 + (0, 0.13, 0)), at("skull", b.head0 + (0, 0, -0.05)), "chest", "skull")):
        on = best == ORDER.index(name)
        t = np.clip((p[on] - a) @ (e - a) / ((e - a) @ (e - a)), 0, 1)
        out[on] = 0
        out[on, ORDER.index(first)], out[on, ORDER.index(name)], out[on, ORDER.index(last)] = np.maximum(0, 1 - 2 * t), 1 - abs(2 * t - 1), np.maximum(0, 2 * t - 1)
    out[out < 0.04] = 0
    return out / out.sum(1)[:, None]


def paint(c, mesh, feel):
    """The skin, texel by texel, as the pictures were painted; and its relief: a normal map whose blue tells what glows."""
    uv, tri = mesh["uv"] * SKIN, mesh["tri"]  # loops: three to a face
    where, face = np.zeros((SKIN, SKIN, 3)), np.full((SKIN, SKIN), -1)
    base = np.zeros((SKIN, SKIN, 3, 3))
    for i in range(len(tri)):
        a, b, d = uv[i]
        lo, hi = np.floor(uv[i].min(0) - 1).astype(int).clip(0, SKIN - 1), np.ceil(uv[i].max(0) + 1).astype(int).clip(0, SKIN - 1)
        x, y = np.meshgrid(np.arange(lo[0], hi[0] + 1), np.arange(lo[1], hi[1] + 1))
        q = np.stack([x + 0.5, y + 0.5], -1) - a
        m = np.stack([b - a, d - a], 1)
        det = np.linalg.det(m)
        if abs(det) < 1e-9:
            continue
        w = q @ np.linalg.inv(m).T
        w = np.concatenate([1 - w.sum(-1, keepdims=True), w], -1)
        inside = w.min(-1) >= -1e-6
        rim = (w.min(-1) * abs(det) / max(np.linalg.norm(b - a), np.linalg.norm(d - a), np.linalg.norm(d - b)) > -1.0) & (face[y, x] < 0)  # one texel beyond the seam
        w = np.clip(w, 0, 1)
        w /= w.sum(-1, keepdims=True)
        for on, mark in ((rim & ~inside, -2 - i), (inside, i)):
            face[y[on], x[on]] = mark
            where[y[on], x[on]] = w[on] @ mesh["co"][tri[i]]
            n, t = w[on] @ mesh["n"][i], w[on] @ mesh["t"][i]
            base[y[on], x[on]] = np.stack([t, np.cross(n, t) * mesh["sign"][i], n], -1)
    y, x = np.nonzero(face != -1)
    p = where[y, x]
    mat, shade, normal = np.zeros(len(p), int), np.zeros(len(p)), np.zeros((len(p), 3))
    for g in in_boxes(p, 0.08):
        one, _few = near_parts(c, p[g].min(0), p[g].max(0), 0.16)
        q = p[g]
        for _ in range(4):  # down or up to the clay itself
            d = one.field(q, MELT)[0]
            slope = np.stack([one.field(q + np.eye(3)[k] * 0.002, MELT)[0] - d for k in range(3)], 1)
            q = q - slope / np.maximum(np.linalg.norm(slope, axis=1), 1e-9)[:, None] * np.clip(d, -0.01, 0.01)[:, None]
        m, s, _z, n = one._carve(q, np.zeros(3), MELT, feel)
        lost = m < 0
        if lost.any():
            m[lost] = one.painted(q[lost], one.field(q[lost], MELT)[1])
            s[lost] = 0.45
        mat[g], shade[g], normal[g] = m, s, n
    b = base[y, x]
    b /= np.maximum(np.linalg.norm(b, axis=1), 1e-9)[:, None, :]
    n = np.einsum("nij,ni->nj", b, normal)
    n[n[:, 2] < 0.2] = (0, 0, 1)
    out, relief = np.zeros((SKIN, SKIN, 3), "uint8"), np.full((SKIN, SKIN, 3), (128, 128, 0), "uint8")
    dither = BAYER[y % 4, x % 4]
    for k, ramp in enumerate(c.ramps):
        on = mat == k
        v = np.full(on.sum(), 0.7) if c.glows[k] else shade[on]
        out[y[on], x[on]] = ramp[np.clip(np.floor(v * len(ramp) + dither[on] * 0.34), 0, len(ramp) - 1).astype(int)]
        relief[y[on], x[on], 2] = 255 * c.glows[k]
    relief[y, x, :2] = (n[:, :2] * 0.5 + 0.5) * 255
    print("texels used: %d%%" % (100 * len(p) / SKIN ** 2))
    return Image.fromarray(out[::-1]), Image.fromarray(relief[::-1])


def blender(stage, work, *more):
    exe = os.environ.get("BLENDER") or next((Path(os.environ["LOCALAPPDATA"]) / "Programs/blender-portable").glob("*/blender.exe"))
    r = subprocess.run([str(exe), "-b", "--factory-startup", "--python-exit-code", "1", "-P", str(HERE / "body.py"), "--", stage, str(work), *map(str, more)], capture_output=True, text=True, encoding="utf8", errors="replace")
    print("\n".join(q for q in r.stdout.splitlines() if q.startswith("body:")))
    if r.returncode:
        sys.exit(r.stdout[-3000:] + r.stderr[-3000:])


def main():
    name = sys.argv[1]
    faces = next((int(a[8:]) for a in sys.argv if a.startswith("--faces=")), 9000)
    b, bind, more = BODIES[name]
    shape, moves = F.FIGURES[name]
    F.Clay = Marked
    p0 = bind(b)
    c, f0 = shape(p0), frames(b, p0)
    own = owners(c, f0, more["jaw"])
    print({n: own.count(n) for n in ORDER})
    out = ROOT / "assets/bodies"
    out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        field, lo = grid(c)
        np.savez(work / "grid.npz", field=field, lo=lo, fine=FINE)
        blender("mesh", work, faces)
        mesh = dict(np.load(work / "mesh.npz"))
        skin, relief = paint(c, mesh, c.feel)
        skin.save(out / f"{name}.png")
        relief.save(out / f"{name}_n.png")
        j = joints(b, p0)
        data = {"weights": weights(c, own, b, f0, mesh["co"]), "ends": V([j[n] for n in ORDER]), "names": V(ORDER), "up": V([UP.get(n, "") for n in ORDER])}
        for title, n in KEYS.items():
            way, t = title.split("_")[0], np.linspace(0, 1, n + 1)
            poses = []
            for q in t:
                if way == "idle":
                    pose = moves("idle", 0.5 - 0.5 * np.cos(2 * np.pi * q))
                    for part, far in (("skull", 24.0), ("chest", 5.0)):
                        pose[part] = pose[part] + V((far * np.sin(2 * np.pi * q), 0, 0, 0))
                elif way == "pain":
                    rest, hurt = moves("idle", 0.0), moves("pain", 0.0 if title[-1] == "1" else 1.0)
                    pose = {k: F.blend(v, rest[k], 0.75 * F.smooth(max(0, q - 0.25) / 0.75)) if k in rest else v for k, v in hurt.items()}
                else:
                    pose = moves("death2" if title == "death_2" else way, q)
                now = frames(b, pose)
                poses.append([np.block([[r @ f0[n][0].T, (s - r @ f0[n][0].T @ f0[n][1])[:, None]], [np.zeros((1, 3)), 1]]) for n in ORDER for r, s in [now[n]]])
            data["move_" + title] = V(poses)
            data["time_" + title] = t * LONG[title]
        np.savez(work / "rig.npz", **data)
        blender("rig", work, out / f"{name}.glb", HERE / f"{name}.blend", out / f"{name}.png")


if __name__ == "__main__":
    main()
