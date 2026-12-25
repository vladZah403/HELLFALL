"""A figure of figures.py or make_monsters.py becomes a real body: mesh, skin, skeleton, movements, wounds and the place where
it is cut in two. Blender does what Blender is good at.

python tools/bodies/sculpt.py NAME ... [--faces=9000] [--look]     (BLENDER = path of blender.exe, if it is not the portable one)

1. the distances to the clay on a grid              -> Blender (body.py): the mesh, fewer faces, its unwrapping
2. every texel asks the clay for its colour; the bones are found by how the parts move (rigging.py)
                                                    -> Blender: skeleton, movements, assets/bodies/NAME.glb and a .blend
--look: only tells which bones it finds.
"""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
import figures as F  # noqa: E402
import make_monsters as M  # noqa: E402
import rigging  # noqa: E402
from bones import at, unit  # noqa: E402
from clay import BAYER, Clay, hexes, turn  # noqa: E402

V = np.array
ROOT = HERE.parent.parent
MELT = 0.02
LONG = {"idle": 3.0}  # seconds; all others 1
KEYS = {"idle": 12, "walk": 24, "wind": 12, "strike": 10, "pain_1": 6, "pain_2": 6, "death_1": 24, "death_2": 24}
UPRIGHT = [(0, 0.8, -0.6)] * 2


# ---------- how each stands for the sculptor: nothing touches what it is not grown to ----------

def horned(**more):
    return lambda: F.HORNED.pose((0, 0.95, -0.1), foot=[(-0.27, 0.055, 0.0), (0.27, 0.055, 0.0)], sole=[(0, 0), (0, 0)], shank=UPRIGHT,
                                 hand=[("chest", -0.62, -0.22, 0.12), ("chest", 0.62, -0.22, 0.12)], reach=[(-0.55, -0.75, 0.35), (0.55, -0.75, 0.35)], **more)


def sealed(free=(-0.6, -0.2, 0.12), gun=(0.5, -0.26, 0.44)):
    return lambda: F.SEALED.pose((0, 1.0, 0.009), foot=[(-0.24, 0.16, 0.0), (0.24, 0.16, 0.0)], sole=[(0, 0), (0, 0)], hand=[("chest", *free), ("chest", *gun)])


def tank():
    return F.TANK.pose((0, 0.94, -0.04), foot=[(-0.4, 0.17, 0.0), (0.4, 0.17, 0.0)], sole=[(0, 0), (0, 0)],
                       hand=[("chest", -1.05, -0.55, 0.2), ("chest", 1.05, -0.55, 0.2)], gape=0.4)


HOW = {  # the pose of the mesh, faces, texels, metres between the points of the grid
    "hunter": (horned(gape=0.7), 15000, 1024, 0.004), "stalker": (horned(gape=0.7), 14000, 1024, 0.0042),
    "caller": (horned(gape=0.3), 14000, 1024, 0.0045), "bishop": (horned(gape=0.3), 16000, 1024, 0.0045),
    "shooter": (sealed(), 14000, 1024, 0.0043), "sniper": (sealed(), 14000, 1024, 0.0045), "warder": (sealed((-0.52, -0.14, 0.46), (0.5, -0.26, 0.4)), 15000, 1024, 0.0045),
    "brute": (tank, 15000, 1024, 0.006), "lord": (tank, 17000, 1024, 0.006),
    "crawler": (lambda: F.crawler_moves("idle", 0.0), 12000, 1024, 0.0045),
    "moth": (None, 9000, 1024, 0.0045), "burster": (None, 11000, 1024, 0.0055), "warden": (None, 16000, 1024, 0.0085),
}


# ---------- the figure in every pose ----------

def pose_of(name, title, q):
    way = title.split("_")[0]
    moves = F.FIGURES[name][1]
    if way == "idle":
        pose = moves("idle", 0.5 - 0.5 * np.cos(2 * np.pi * q))
        for part, far in (("skull", 24.0), ("chest", 5.0)):
            if part in pose:
                pose[part] = pose[part] + V((far * np.sin(2 * np.pi * q), 0, 0, 0))
    elif way == "pain":
        rest, hurt = moves("idle", 0.0), moves("pain", 0.0 if title[-1] == "1" else 1.0)
        pose = {k: F.blend(v, rest[k], 0.75 * F.smooth(max(0, q - 0.25) / 0.75)) if k in rest else v for k, v in hurt.items()}
    else:
        pose = moves("death2" if title == "death_2" else way, q)
    pose.pop("staff", None)  # it keeps its staff when it falls
    return pose


class Still:
    """What rigging.py asks of a figure, between two others and turned as a whole."""
    def __init__(self, a, b=None, k=0.0, pose=None):
        r, s = pose or (np.eye(3), np.zeros(3))
        self.parts, self.homes, self.places = a.parts, a.homes, a.places
        self.marks = [((p * (1 - k) + (q[0] if q else p) * k) @ r.T + s, e) for (p, e), q in zip(a.marks, b.marks if b else [None] * len(a.marks))]


def plain_pose(name, title, q):
    """The three that are made without bones have only a few poses; the rest lies between them."""
    f = M.MONSTERS[name][0]
    own = f(M.WIND, 0), f(M.STRIKE, 0), f(M.PAIN, 0)
    ease = F.smooth
    if title == "walk":
        return Still(f(0, q * 4))
    if title == "idle":
        return Still(f(0, 0, breath=0.5 - 0.5 * np.cos(2 * np.pi * q))) if name == "warden" else Still(f(0, q * 4 if name == "moth" else 0))
    rest = f(0, 0)
    if title == "wind":
        return Still(rest, own[0], ease(q))
    if title == "strike":
        return Still(own[1], rest, 0.0 if name == "moth" else ease((q - 0.5) * 2) * 0.7) if q > 0.25 else Still(own[0], own[1], ease(q * 4))
    if title in ("open", "throw"):
        shown = f(M.OPEN, 0), f(M.THROW, 0)
        return Still(rest, shown[0], ease(q)) if title == "open" else Still(shown[0], shown[1], ease(q * 4)) if q < 0.25 else Still(shown[1], rest, ease((q - 0.5) * 2) * 0.7)
    if title.startswith("pain"):
        return Still(own[2], rest, 0.75 * ease(max(0, q - 0.25) / 0.75))
    k = q * 4  # it falls through five poses
    a, b = M.dying(name, int(min(3, k))), M.dying(name, int(min(3, k)) + 1)
    t = k - int(min(3, k))
    r = F.slerp(a[0], b[0], t)
    if title == "death_2" and name != "moth":  # half round while it falls
        r = turn("y", 55 * ease(q)) @ r
    return Still(own[2], pose=(r, a[1] * (1 - t) + b[1] * t))


def figure(name):
    """At rest, and in all its movements: {title: figures}."""
    F.Clay = M.Clay = rigging.Marked
    keys = dict(KEYS)
    if name in F.FIGURES:
        shape = F.FIGURES[name][0]
        rest = shape(HOW[name][0]())
        return rest, {title: [shape(pose_of(name, title, q)) for q in np.linspace(0, 1, n + 1)] for title, n in keys.items()}
    if name == "warden":
        keys |= {"open": 10, "throw": 10}
    f = M.MONSTERS[name][0]
    rest = f(M.PAIN, 0) if name == "burster" else f(0, {"moth": 0.9, "warden": 1.0}[name])
    rest.feel = {"warden": {"hide": ("hide", 0.18), "bone": ("bone", 0.13), "steel": ("metal", 0.12)}, "moth": {"husk": ("sinew", 0.14), "wing": ("hide", 0.12)},
                 "burster": {"skin": ("hide", 0.16), "vein": ("sinew", 0.1)}}[name]
    return rest, {title: [plain_pose(name, title, q) for q in np.linspace(0, 1, n + 1)] for title, n in keys.items()}


# ---------- wounds, and where it is cut ----------

def spots_of(name, p):
    if name not in F.FIGURES:
        return M.PLAIN[name][0]
    b, out = F.BODIES[name], []
    for where, by, r in F.WOUNDS[name]:
        if where == "chest":
            out.append((at(b.trunk(p), b.chest0 + by), r))
        else:
            hip, knee = b.leg(p, where)[1][:2]
            out.append((hip * 0.55 + knee * 0.45 + b.pelvis(p)[0] @ V(by), r))
    return out


def sides(name, c, p, co, nearest):
    """For every corner: how far it is above the cut. An arm goes with its shoulder, the head with the chest."""
    if name not in F.FIGURES:
        o, way, _spine = M.PLAIN[name][1]
        o, n = V(o, float), unit(V(way, float))
        out = (co - o) @ n
        if name != "moth":
            arm = V([abs(m[0]) > {"warden": 0.6, "burster": 0.42}[name] and m[1] > {"warden": 0.9, "burster": 0.5}[name] for m, _r in c.balls])[nearest]
            out = np.where(arm, np.maximum(out, 0.2), out)
        return out, o
    b = F.BODIES[name]
    chest = b.trunk(p)
    point, way, _spine = F.CUTS[name]
    n, o = chest[0] @ unit(V(way)), at(chest, b.chest0 + point)
    out = (co - o) @ n
    part = np.zeros(len(c.parts))
    if name != "crawler":
        skull = b.skull(p)[1]
        part[[k for k, home in enumerate(c.homes) if home and np.allclose(home[1], skull)]] = 1
        hips = b.pelvis(p)
        part[[k for k, (place, (m, _r)) in enumerate(zip(c.places, c.balls)) if place is not None and np.allclose(place[1], hips[1]) and np.allclose(place[0], hips[0]) and not np.allclose(hips[0], chest[0])]] = -1
        part[[k for k, (m, _r) in enumerate(c.balls) if m[1] < b.hips0[1] - 0.12 and abs(m[0]) < 0.5]] = -1
    for line in F.limbs(b, name, p):
        for k in F.along(c, line, {"brute": 0.2, "lord": 0.2, "crawler": 0.07}.get(name, 0.13)):
            part[k] = 1 if (line[0] - o) @ n > 0 else -1
    own = part[nearest]
    return np.where(own > 0, np.maximum(out, 0.2), np.where(own < 0, np.minimum(out, -0.2), out)), o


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
        v = np.full(on.sum(), 0.6) if c.glows[k] else shade[on]
        out[y[on], x[on]] = ramp[np.clip(np.floor(v * len(ramp) + dither[on] * 0.34), 0, len(ramp) - 1).astype(int)]
        relief[y[on], x[on], 2] = 255 * c.glows[k]
    relief[y, x, :2] = (n[:, :2] * 0.5 + 0.5) * 255
    print("texels used: %d%%" % (100 * len(p) / SKIN ** 2))
    return Image.fromarray(out[::-1]), Image.fromarray(relief[::-1]), (p, y, x)


def blender(stage, work, *more):
    exe = os.environ.get("BLENDER") or next((Path(os.environ["LOCALAPPDATA"]) / "Programs/blender-portable").glob("*/blender.exe"))
    r = subprocess.run([str(exe), "-b", "--factory-startup", "--python-exit-code", "1", "-P", str(HERE / "body.py"), "--", stage, str(work), *map(str, more)], capture_output=True, text=True, encoding="utf8", errors="replace")
    print("\n".join(q for q in r.stdout.splitlines() if q.startswith("body:")))
    if r.returncode:
        sys.exit(r.stdout[-3000:] + r.stderr[-3000:])


def torn(p, y, x, skin, spots):
    """The same skin with holes in it; where they are nothing glows (alpha)."""
    out = np.dstack([np.array(skin), np.full(skin.size[::-1], 255, "uint8")])[::-1].copy()
    dither = BAYER[y % 4, x % 4]
    wave = 0.1 * np.sin(p[:, 0] * 90) * np.sin(p[:, 1] * 80 + 1) + 0.08 * np.sin(p[:, 2] * 130 + p[:, 1] * 60)
    for q, r in spots:
        d = np.linalg.norm(p - q, axis=1) / r + wave
        for shades, lo, hi in ((F.GORE, 0.95, 1.35), (F.HOLE, -1, 0.95)):
            ramp, on = hexes(shades), (d >= lo) & (d < hi)
            v = (1.0 - (d[on] - lo) / (hi - lo)) if lo > 0 else np.clip(d[on], 0, 1) ** 2
            out[y[on], x[on], :3] = ramp[np.clip(np.floor(v * len(ramp) + dither[on] * 0.5), 0, len(ramp) - 1).astype(int)]
            out[y[on], x[on], 3] = 0
    return Image.fromarray(out[::-1])


def make(name, faces=0):
    global SKIN, FINE
    bind, few, SKIN, FINE = HOW[name]
    c, moves = figure(name)
    some, carries = rigging.bones(c, [q for m in moves.values() for q in m], bind is None, 2.6 if name == "crawler" else 1.0)
    print(name, "parts", len(c.parts), "bones", len(some), flush=True)
    if "--look" in sys.argv:
        return
    out = ROOT / "assets/bodies"
    out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        field, lo = grid(c)
        np.savez(work / "grid.npz", field=field, lo=lo, fine=FINE)
        blender("mesh", work, faces or few)
        mesh = dict(np.load(work / "mesh.npz"))
        skin, relief, (p, y, x) = paint(c, mesh, c.feel)
        skin.save(out / f"{name}.png")
        relief.save(out / f"{name}_n.png")
        stands = bind() if bind else None
        torn(p, y, x, skin, spots_of(name, stands)).save(out / f"{name}_w.png")
        w, nearest, spots = rigging.weights(c, carries, some, mesh["co"])
        side, middle = sides(name, c, stands, mesh["co"], nearest)
        names = [f"bone_{i:02}" for i in range(len(some))]
        data = {"weights": w, "ends": V([[q, q + (0, 0.06, 0)] for q in spots]), "names": V(names), "up": V([""] * len(names)), "side": side}
        k = 0
        for title, poses in moves.items():
            n = len(poses)
            m = np.zeros((n, len(some), 4, 4))
            m[..., 3, 3] = 1
            for j, (r, s) in enumerate(some):
                m[:, j, :3, :3], m[:, j, :3, 3] = r[k:k + n], s[k:k + n]
            data["move_" + title], data["time_" + title] = m, np.linspace(0, LONG.get(title, 1.0), n)
            k += n
        np.savez(work / "rig.npz", **data)
        blender("rig", work, out / f"{name}.glb", HERE / f"{name}.blend", out / f"{name}.png")
    upper = mesh["co"][side > 0]
    facts = ROOT / "data/bodies.json"
    known = json.loads(facts.read_text("utf-8")) if facts.exists() else {}
    mid = (upper.min(0) + upper.max(0)) / 2
    core = upper[np.abs(upper[:, 0] - middle[0]) < 0.4 * np.ptp(upper[:, 0])]
    known[name] = {"middle": [round(float(q), 3) for q in (middle[0], mid[1], middle[2])], "behind": round(float(middle[2] - np.percentile(core[:, 2], 4)), 3), "size": 1.0}
    facts.write_text("{\n" + ",\n".join(f'"{k}": {json.dumps(v)}' for k, v in sorted(known.items())) + "\n}\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    for one in [a for a in sys.argv[1:] if not a.startswith("--")]:
        make(one, next((int(a[8:]) for a in sys.argv if a.startswith("--faces=")), 0))
