"""The hands of the player: the arms of DJMaesen (bumstrum), CC-BY-4.0, see CREDITS.md, put on a weapon by their bones.

A hand is laid with its palm on the weapon, then every finger bends joint after joint until it touches (`Grip`), so there
is no gap and nothing goes through the wood. make_arms.py draws the weapon; `draw` lays the hand over it, nearer or
farther than each pixel of it, with the same things said of every pixel: colour, where it faces, how far, how open, how rough.
"""
import io
import json
import struct
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image

MODEL = Path(__file__).resolve().parent / "models/first_person_arms.glb"
KIND = {5121: "u1", 5123: "<u2", 5125: "<u4", 5126: "<f4"}
WIDE = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}
SIZE = 0.727  # of the hands: the model has a middle finger of 107 mm, a man has one of about 85
FINGERS = ("point", "middle", "ring", "pink")


def unit(v):
    v = np.asarray(v, float)
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


def about(axis, degrees, at=(0, 0, 0)):
    """A turn about a line through `at`, 4 x 4."""
    x, y, z = unit(axis)
    a = np.radians(degrees)
    k = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]])
    m = np.eye(4)
    m[:3, :3] = np.eye(3) + np.sin(a) * k + (1 - np.cos(a)) * k @ k
    m[:3, 3] = np.array(at, float) - m[:3, :3] @ np.array(at, float)
    return m


def move(m, p):
    return np.asarray(p, float) @ m[:3, :3].T + m[:3, 3]


def frame(ahead, palm):
    a = unit(ahead)
    p = unit(np.asarray(palm, float) - a * (a @ np.asarray(palm, float)))
    return np.stack([a, p, np.cross(a, p)], 1)


@lru_cache(None)
def model():
    b = MODEL.read_bytes()
    n = struct.unpack("<I", b[12:16])[0]
    j, b = json.loads(b[20:20 + n]), b[28 + n:]

    def read(i):
        a = j["accessors"][i]
        v, c, t = j["bufferViews"][a["bufferView"]], WIDE[a["type"]], np.dtype(KIND[a["componentType"]])
        return np.ndarray((a["count"], c), t, b, v.get("byteOffset", 0) + a.get("byteOffset", 0), (v.get("byteStride") or t.itemsize * c, t.itemsize)).copy()

    world = {}

    def walk(i, m):
        node = j["nodes"][i]
        own = np.eye(4)
        if "matrix" in node:
            own = np.array(node["matrix"], float).reshape(4, 4).T
        else:
            x, y, z, w = node.get("rotation", (0, 0, 0, 1))
            own[:3, :3] = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                                    [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]) * np.array(node.get("scale", (1, 1, 1)))
            own[:3, 3] = node.get("translation", (0, 0, 0))
        world[i] = m @ own
        for k in node.get("children", []):
            walk(k, world[i])
    for r in j["scenes"][j.get("scene", 0)]["nodes"]:
        walk(r, np.eye(4))
    part, skin = j["meshes"][0]["primitives"][0], j["skins"][0]
    get = {k: read(i) for k, i in part["attributes"].items()}
    back = read(skin["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1)
    mats = np.stack([world[k] @ back[i] for i, k in enumerate(skin["joints"])])
    blend = np.einsum("vk,vkab->vab", get["WEIGHTS_0"].astype(float), mats[get["JOINTS_0"].astype(int)])
    names = [j["nodes"][k]["name"].rsplit("_", 1)[0] for k in skin["joints"]]

    def picture(i):
        v = j["bufferViews"][j["images"][i]["bufferView"]]
        o = v.get("byteOffset", 0)
        return np.asarray(Image.open(io.BytesIO(b[o:o + v["byteLength"]])).convert("RGB"), "float32") / 255
    return {"p": (np.einsum("vab,vb->va", blend[:, :3, :3], get["POSITION"]) + blend[:, :3, 3]) / 100 * SIZE, "n": unit(np.einsum("vab,vb->va", blend[:, :3, :3], get["NORMAL"])),
            "t": unit(np.einsum("vab,vb->va", blend[:, :3, :3], get["TANGENT"][:, :3])), "s": get["TANGENT"][:, 3], "uv": get["TEXCOORD_0"].astype(float),
            "joint": get["JOINTS_0"].astype(int), "weight": get["WEIGHTS_0"].astype(float), "faces": read(part["indices"]).reshape(-1, 3).astype(int),
            "names": names, "at": {nm: world[k][:3, 3] / 100 * SIZE for nm, k in zip(names, skin["joints"])}, "pictures": [picture(i) for i in range(3)]}


class Hand:
    """One arm of the model. `turns`: joint -> how it is turned where it lies in the model; `lay`: from the model to the weapon."""

    def __init__(self, side, big=1.0):
        m = model()
        self.side, self.size = side, SIZE * big
        keep = m["p"][m["faces"]][:, :, 0].mean(1) * (1 if side == "L" else -1) > 0
        used, faces = np.unique(m["faces"][keep], return_inverse=True)
        self.faces = faces.reshape(-1, 3)
        for k in ("p", "n", "t", "s", "uv", "joint", "weight"):
            setattr(self, k, m[k][used] * (big if k == "p" else 1))
        self.names = m["names"]
        self.j = {n[2:]: p * big for n, p in m["at"].items() if n.startswith(side)}
        wrist, middle = self.j["wrist"], self.j["middle1"]
        ahead = unit(middle - wrist)
        across = self.j["pink1"] - self.j["point1"]
        palm = np.cross(ahead, across) * (1 if side == "L" else -1)
        curl = self.j["middle4"] - self.j["middle2"]
        palm = palm if palm @ curl > 0 else -palm
        self.own = frame(ahead, palm)
        self.turns = {}
        self.lay = np.eye(4)
        self.most = self.weight.argmax(1)
        self.main = np.array([self.names[q][2:] if self.names[q].startswith(side) else "" for q in self.joint[np.arange(len(self.p)), self.most]])

    def point_arm(self, way):
        """The forearm turns about the wrist until it goes `way`; what is above the elbow goes straight on."""
        wrist, elbow = self.j["wrist"], self.j["elbow"]
        now, to = unit(elbow - wrist), unit(self.lay[:3, :3].T @ np.asarray(way, float))
        axis = np.cross(now, to)
        if np.linalg.norm(axis) > 1e-6:
            self.turns["elbow"] = about(axis, np.degrees(np.arctan2(np.linalg.norm(axis), now @ to)), wrist)

    def chain(self, name):
        """How each joint of the arm lies on the weapon."""
        out = {"wrist": self.lay, "palm": self.lay}
        wrist = self.lay @ self.turns.get("wrist", np.eye(4))
        out["wrist"] = out["palm"] = wrist
        for f in ("thumb", *FINGERS):
            m = wrist
            for k in "1234":
                m = m @ self.turns.get(f + k, np.eye(4))
                out[f + k] = m
        out["elbow"] = self.lay @ self.turns.get("elbow", np.eye(4))
        out["arm"] = out["elbow"] @ self.turns.get("arm", np.eye(4))
        return out if name is None else out[name]

    def posed(self, only=None):
        mats = self.chain(None)
        whole = np.stack([mats.get(n[2:], mats["arm"]) if n.startswith(self.side) else mats["arm"] for n in self.names])
        on = slice(None) if only is None else only
        blend = np.einsum("vk,vkab->vab", self.weight[on], whole[self.joint[on]])
        spin = blend[:, :3, :3]
        p = np.einsum("vab,vb->va", spin, self.p[on]) + blend[:, :3, 3]
        if only is not None:
            return p
        return p, unit(np.einsum("vab,vb->va", spin, self.n)), unit(np.einsum("vab,vb->va", spin, self.t))

    def joint_at(self, name):
        return move(self.chain(name if name in self.chain(None) else "arm"), self.j[name])

    def bones(self):
        """Limbs that fill the hand, for the shade it throws and for what it rests on: [from, to, radius, radius]."""
        out = []
        for f, r in zip(("thumb", *FINGERS), (0.0105, 0.0088, 0.0092, 0.0088, 0.0076)):
            r *= self.size
            q = [self.joint_at(f + k) for k in "1234"]
            out += [(q[0], q[1], r * 1.1, r), (q[1], q[2], r, r * 0.93), (q[2], q[3], r * 0.93, r * 0.8)]
        w = self.joint_at("wrist")
        out += [(w, self.joint_at(f + "1"), 0.017 * self.size, 0.012 * self.size) for f in FINGERS]
        out.append((self.joint_at("elbow"), w, 0.04 * self.size, 0.027 * self.size))
        return out


class Taken(Hand):
    """A hand whose pose is taken from a set (tools/models/NAME.json): joint -> from the model to the weapon."""

    def __init__(self, side, file, big=1.0):
        super().__init__(side, big)
        self.said = {}
        its = {k: np.vstack([m, (0, 0, 0, 1.0)]) for k, m in json.loads((MODEL.parent / file).read_text(encoding="utf-8"))["hands"][side].items()}
        self.lay = its["wrist"]
        self.rel = {k: np.linalg.inv(its["wrist"]) @ m for k, m in its.items()}
        self.point_arm(move(its["elbow"], self.j["elbow"]) - self.joint_at("wrist"))

    def chain(self, name):
        out = super().chain(None)
        if hasattr(self, "rel"):
            for f in ("thumb", *FINGERS):
                m = np.eye(4)
                for k in "1234":  # what is turned more goes along with the bones before it
                    m = m @ self.turns.get(f + k, np.eye(4))
                    out[f + k] = self.lay @ self.rel[f + k] @ m if k == "1" or f != "thumb" else self.lay @ self.rel[f + "1"] @ m @ np.linalg.inv(self.rel[f + "1"]) @ self.rel[f + k]
        return out if name is None else out[name]

    def lift_thumb(self, field, way, soft=0.0035):
        """The thumb leaves the thing: it turns about its root towards `way` until it lies on the side."""
        pads = np.flatnonzero(np.isin(self.main, ("thumb2", "thumb3", "thumb4")))
        q = self.j["thumb1"]
        turned = (self.lay @ self.rel["thumb1"])[:3, :3]
        axis = turned.T @ np.cross(self.joint_at("thumb3") - self.joint_at("thumb1"), np.asarray(way, float))
        for d in np.arange(0, 40, 0.5):
            self.turns["thumb1"] = about(axis, d, q)
            if field(self.posed(pads)).min() > -soft:
                break
        self.said["thumb"] = d


def longest(free):
    """The first and the last place of the longest row of True."""
    best, start = (0, 0), None
    for i, f in enumerate([*free, False]):
        if f and start is None:
            start = i
        elif not f and start is not None:
            if i - start > best[1] - best[0] + 1 or best == (0, 0):
                best = (start, i - 1)
            start = None
    return best


def grip(side, field, ahead, palm, at, reach=0.078, arm=None, lift=32, most=(95, 105, 75), skin=0.0003, along=None, press=0.0012, big=1.0):
    """A hand round a thing. `field`: metres to its surface; `ahead`, `palm`: where the fingers point and the palm looks;
    `at`: the middle of the thing under the palm, `reach` metres from the wrist; `arm`: where the forearm goes; `lift`: degrees the thumb stands up from the palm;
    `along`: the thumb lies at the side of the thing and points this way instead;
    `press`: how far the soft palm gives way; `big`: the hand itself, for a thing larger than life."""
    h = Hand(side, big)
    turned = frame(ahead, palm) @ h.own.T
    under = h.j["wrist"] + h.own[:, 0] * reach * h.size
    h.lay[:3, :3] = turned
    h.lay[:3, 3] = np.array(at, float) - turned @ under
    p_way = turned @ h.own[:, 1]
    # the palm comes up from below until it touches, the thumb stands off as it will
    way = 1 if side == "L" else -1
    h.turns["thumb1"] = about(h.own[:, 1], way * 45, h.j["thumb1"]) @ about(h.own[:, 0], way * lift, h.j["thumb1"])
    palm_on = np.flatnonzero(np.isin(h.main, ("wrist", "palm")))
    pts = h.posed(palm_on)
    lo = -0.09
    for step in (0.004, 0.0005):
        while lo < 0.06 and field(pts + p_way * (lo + step)).min() > -press:
            lo += step
    h.lay[:3, 3] += p_way * lo
    # the forearm turns about the wrist, what is above the elbow goes straight on
    wrist, elbow = h.j["wrist"], h.j["elbow"]
    if arm is not None:
        h.point_arm(arm)
    now, to = unit(h.j["arm"] - elbow), unit(elbow - wrist)
    h.turns["arm"] = about(np.cross(now, to), np.degrees(np.arccos(np.clip(now @ to, -1, 1))), elbow)
    said = {}
    for f in ("thumb", *FINGERS):
        q = [h.j[f + k] for k in "1234"]
        axis = unit(np.cross(q[1] - q[0], q[3] - q[2]))
        flat = unit(np.cross(h.own[:, 0], h.own[:, 1]))
        first = np.eye(4)
        if f != "thumb":
            axis = unit(axis * np.sign(axis @ flat) * 0.4 + flat)
        else:
            # first it stands off, then it is laid against the side of the thing
            way = 1 if side == "L" else -1
            pads = np.flatnonzero(np.char.startswith(h.main, "thumb"))
            for k, d in (("2", 6.0), ("3", 8.0)):
                h.turns["thumb" + k] = about(axis, d, q[int(k) - 1])
            leans, free = np.arange(60.0, -41.0, -1.0), []
            for lean in leans:
                h.turns["thumb1"] = about(h.own[:, 1], way * lean, q[0]) @ about(h.own[:, 0], way * lift, q[0])
                free.append(field(h.posed(pads)).min() >= skin)
            lean = leans[longest(free)[1]]
            first = about(h.own[:, 1], way * lean, q[0]) @ about(h.own[:, 0], way * lift, q[0])
            said["lean"] = lean
        on = [np.flatnonzero(h.main == f + k) for k in "123"]
        rate = (1.0, 1.0, 0.7) if f != "thumb" else (0.8, 1.0, 1.0)
        bent = np.array([-42.0, -28.0, -22.0] if f != "thumb" else [0.0, 6.0, 8.0])
        limit = np.array(most if f != "thumb" else (0, 45, 50), float)

        def put(d):
            for i, k in enumerate("123"):
                h.turns[f + k] = (first if i == 0 else np.eye(4)) @ about(axis, d[i], q[i])
        # it begins open, with nothing between it and the thing
        steps, free = np.arange(0.0, 90.0, 3.0), []
        for d in steps:
            put(np.minimum(bent + d * np.array(rate), limit))
            free.append(field(h.posed(np.concatenate(on))).min() >= skin)
        bent = np.minimum(bent + steps[longest(free)[0]] * np.array(rate), limit)
        # the whole finger closes; what touches stays, what is beyond it closes on
        fixed = 0
        while fixed < 3:
            step = 2.0
            while step > 0.2:
                new = bent.copy()
                new[fixed:] = np.minimum(new[fixed:] + step * np.array(rate)[fixed:], limit[fixed:])
                if (new == bent).all():
                    fixed = 3
                    break
                put(new)
                hits = [i for i in range(fixed, 3) if len(on[i]) and field(h.posed(on[i])).min() < skin]
                if not hits:
                    bent = new
                    continue
                step /= 2
            else:
                fixed = max(hits) + 1
        if f == "thumb" and bent[1] > 30:
            bent = np.array([0.0, 6.0, 8.0])  # it would close on nothing: it lies at ease
        put(bent)
        for k, d in zip("123", bent):
            said[f + k] = d
    if along is not None:
        lay_thumb(h, field, unit(along), skin, said)
    h.said = said
    return h


def lay_thumb(h, field, along, skin, said, soft=0.007):
    """Of all the ways the thumb can lie, the one that points `along` and is nearest to the thing. Its bones do not sink in,
    the flesh at its root gives way by `soft`."""
    q, way = [h.j["thumb" + k] for k in "1234"], 1 if h.side == "L" else -1
    axis, own = unit(np.cross(q[1] - q[0], q[3] - q[2])), unit(q[2] - q[0])
    root, pads = np.flatnonzero(h.main == "thumb1"), np.flatnonzero(np.isin(h.main, ("thumb2", "thumb3", "thumb4")))
    least, most = np.array((-5, -45, -50, -15, -20.0)), np.array((85, 85, 50, 45, 55.0))

    def put(v):
        lean, lift, twist, b2, b3 = v
        h.turns["thumb1"] = about(h.own[:, 1], way * lean, q[0]) @ about(h.own[:, 0], way * lift, q[0]) @ about(own, way * twist, q[0])
        h.turns["thumb2"], h.turns["thumb3"] = about(axis, b2, q[1]), about(axis, b3, q[2])

    def cost(v):
        put(v)
        gap, sunk = field(h.posed(pads)).min(), field(h.posed(root)).min()
        k, m, t = (h.joint_at("thumb" + i) for i in "234")
        w = (1 - unit(t - m) @ along) * 34 + (1 - unit(m - k) @ along) * 22
        return w + max(gap - skin, 0) * 500 + max(skin - gap, 0) * 5000 + max(-soft - sunk, 0) * 5000 + np.abs(v - (10, 25, 0, 6, 8)) @ (0.01, 0.01, 0.03, 0.02, 0.02)
    dice, best = np.random.default_rng(1), None
    for _ in range(5):  # thrown wide, then ever nearer to the best
        some = [least + (most - least) * dice.random(5) for _ in range(90)]
        some = sorted((cost(v), tuple(v)) for v in some)[:3]
        for c, v in some:
            v, width = np.array(v), 22.0
            while width > 0.7:
                near = np.clip(v + dice.normal(0, width, (14, 5)) * (dice.random((14, 5)) < 0.6), least, most)
                n = min((cost(u), tuple(u)) for u in near)
                if n[0] < c:
                    c, v = n[0], np.array(n[1])
                else:
                    width *= 0.62
            if best is None or c < best[0]:
                best = (c, v)
    put(best[1])
    said.update(zip(("lean", "lift", "twist", "bend2", "bend3"), best[1]), miss=best[0])


def distance(h, field):
    """For the check: how deep the hand goes into the thing, and how far each finger is from it, in millimetres."""
    p, _n, _t = h.posed()
    d = field(p) * 1000
    out = {"deepest": round(float(d.min()), 2)}
    for f in ("thumb", *FINGERS):
        out[f] = round(float(d[np.char.startswith(h.main, f)].min()), 2)
    out["palm"] = round(float(d[np.isin(h.main, ("wrist", "palm"))].min()), 2)
    return out


def raster(h, seen, view, w, h_px, scale):
    """Which triangle each ray meets first: its distance along the ray, triangle, weights. `seen`: points as the eye has them."""
    x = (seen[:, 0] / -seen[:, 2] * view.focal - view.left) * scale - 0.5
    y = (seen[:, 1] / seen[:, 2] * view.focal - view.top) * scale - 0.5
    near = 1 / np.maximum(-seen[:, 2], 0.02)
    depth, which, bary = np.zeros((h_px, w)), np.full((h_px, w), -1), np.zeros((h_px, w, 3))
    tri = h.faces
    ok = (seen[tri][:, :, 2] < -0.03).all(1)
    for t in np.flatnonzero(ok):
        a, b, c = tri[t]
        x0, x1 = max(0, int(np.ceil(min(x[a], x[b], x[c])))), min(w - 1, int(np.floor(max(x[a], x[b], x[c]))))
        y0, y1 = max(0, int(np.ceil(min(y[a], y[b], y[c])))), min(h_px - 1, int(np.floor(max(y[a], y[b], y[c]))))
        if x1 < x0 or y1 < y0:
            continue
        area = (x[b] - x[a]) * (y[c] - y[a]) - (x[c] - x[a]) * (y[b] - y[a])
        if abs(area) < 1e-9:
            continue
        gy, gx = np.mgrid[y0:y1 + 1, x0:x1 + 1]
        u = ((x[b] - gx) * (y[c] - gy) - (x[c] - gx) * (y[b] - gy)) / area
        v = ((x[c] - gx) * (y[a] - gy) - (x[a] - gx) * (y[c] - gy)) / area
        s = 1 - u - v
        z = u * near[a] + v * near[b] + s * near[c]
        spot = (slice(y0, y1 + 1), slice(x0, x1 + 1))
        win = (u >= -1e-6) & (v >= -1e-6) & (s >= -1e-6) & (z > depth[spot])
        if win.any():
            depth[spot] = np.where(win, z, depth[spot])
            which[spot] = np.where(win, t, which[spot])
            bary[spot] = np.where(win[..., None], np.stack([u * near[a], v * near[b], s * near[c]], 2) / np.maximum(z, 1e-9)[..., None], bary[spot])
    return depth, which, bary


def texel(img, uv):
    n = img.shape[0]
    x, y = (uv[:, 0] % 1) * n - 0.5, (uv[:, 1] % 1) * n - 0.5
    i, k = np.floor(x).astype(int), np.floor(y).astype(int)
    fx, fy = (x - i)[:, None], (y - k)[:, None]
    return (img[k % n, i % n] * (1 - fx) + img[k % n, (i + 1) % n] * fx) * (1 - fy) + (img[(k + 1) % n, i % n] * (1 - fx) + img[(k + 1) % n, (i + 1) % n] * fx) * fy


def capsules(p, bones):
    d = np.full(len(p), 9.0)
    for a, b, ra, rb in bones:
        ab = b - a
        t = np.clip((p - a) @ ab / max(ab @ ab, 1e-9), 0, 1)
        d = np.minimum(d, np.linalg.norm(p - a - t[:, None] * ab, axis=1) - ra - (rb - ra) * t)
    return d


def draw(h, out, view, scale, field, far, names):
    """Lays the hand over the picture `out` of the weapon (make_arms.LAYERS, the last one: metres along the ray)."""
    rows, w = out.shape[:2]
    p, n, t = h.posed()
    seen = p @ view.aim.T + view.at
    depth, which, bary = raster(h, seen, view, w, rows, scale)
    j, i = np.nonzero(which >= 0)
    if not len(j):
        return
    tri, wt = h.faces[which[j, i]], bary[j, i][:, :, None]
    mix = lambda q: (q[tri] * wt).sum(1)  # noqa: E731
    v = np.stack([(view.left + (i + 0.5) / scale) / view.focal, -(view.top + (j + 0.5) / scale) / view.focal, np.full(len(i), -1.0)], 1)
    ray = np.linalg.norm(v, axis=1) / depth[j, i]
    front = (out[j, i, 0] < 0) | (ray < out[j, i, 10])
    bones = h.bones()
    # the hand shades what lies under it
    gj, gi = np.nonzero(out[..., 0] >= 0)
    gv = np.stack([(view.left + (gi + 0.5) / scale) / view.focal, -(view.top + (gj + 0.5) / scale) / view.focal, np.full(len(gi), -1.0)], 1)
    gp = (unit(gv) * out[gj, gi, 10][:, None] - view.at) @ view.aim
    out[gj, gi, 8] *= 0.3 + 0.7 * np.clip(capsules(gp, bones) / 0.016, 0, 1) ** 0.7
    j, i, tri, wt, ray = j[front], i[front], tri[front], wt[front], ray[front]
    q, m, tan, uv = mix(p), unit(mix(n)), unit(mix(t)), mix(h.uv)
    colour_map, rough_map, normal_map = model()["pictures"]
    c, rough, bump = texel(colour_map, uv), texel(rough_map, uv), texel(normal_map, uv) * 2 - 1
    side = np.cross(m, tan) * np.sign(mix(h.s[:, None]))
    # what it is: skin is warm; the glove covers the hand, the rest is the sleeve
    skin = (c[:, 0] > c[:, 2] * 1.25 + 0.06) & (c[:, 0] > 0.2) | (c.mean(1) > 0.3)  # or the white gleam on a nail
    fore = mix(np.isin(np.array([x[2:] for x in h.names])[h.joint], ("elbow", "arm")).astype(float).__mul__(h.weight).sum(1)[:, None])[:, 0]
    cloth = ~skin & (fore > 0.5)
    deep = np.where(cloth, 1.7, np.where(skin, 1.0, 1.5))[:, None]
    m = unit(m + (tan * bump[:, :1] + side * bump[:, 1:2]) * deep * 0.8)
    grey = c.mean(1)[:, None]
    colour = np.where(skin[:, None], c * (0.62, 0.52, 0.47), np.where(cloth[:, None], (0.085, 0.098, 0.082) + grey * 0.55, (0.075, 0.079, 0.086) + grey * 0.75))
    hollow = rough_map[..., 0].mean() * 0 + rough[:, 0]  # baked: 1 open, 0 in a seam
    close = np.clip(field(q + m * 0.006) / 0.006, 0, 1)
    room = np.clip(field(q + m * 0.026) / 0.026, 0, 1)
    own = np.clip(capsules(q + m * 0.014, bones) / 0.012, 0, 1)
    k = j, i
    out[(*k, 0)] = np.where(skin, names.index("flesh"), np.where(cloth, names.index("sleeve"), names.index("leather")))
    out[j, i, 1:4] = colour
    out[j, i, 4:7] = m @ view.aim.T
    out[j, i, 7] = far(q)
    out[j, i, 8] = (0.3 + 0.7 * close) * (0.4 + 0.6 * room) * (0.45 + 0.55 * own) * (0.35 + 0.65 * hollow)
    out[j, i, 9] = np.where(skin, 0.5, np.where(cloth, 0.92, 0.64 + 0.18 * rough[:, 1]))
    out[j, i, 10] = ray


def armour(c, h):
    """The hard shell over the knuckles and the strap at the wrist, as shapes of the kit."""
    base = h.chain("wrist")
    own = base[:3, :3] @ h.own
    ahead, palm = own[:, 0], own[:, 1]
    across = unit(h.joint_at("pink1") - h.joint_at("point1"))
    pts, _n, _t = h.posed()
    back = pts[np.isin(h.main, ("wrist", "palm", "point1", "middle1", "ring1", "pink1"))]
    at = []
    for f in FINGERS:
        k = h.joint_at(f + "1") - ahead * 0.004 * h.size
        near = np.linalg.norm((back - k) - np.outer((back - k) @ palm, palm), axis=1) < 0.011 * h.size
        top = ((back[near] - k) @ -palm).max() if near.any() else 0.012 * h.size
        at.append(k - palm * (top - 0.0012 * h.size))
    turned = np.stack([across, -palm, np.cross(across, -palm)], 1)
    for k, big in zip(at, (1.0, 1.06, 1.0, 0.86)):
        c.ball(k - ahead * 0.003 * h.size, (0.0118 * h.size * big, 0.0052 * h.size, 0.0165 * h.size), "shell_pad", "hard", rot=turned)
    for a, b in zip(at, at[1:]):  # one plate carries them
        for z in (-0.013 * h.size, -0.006 * h.size, 0.001 * h.size):
            c.limb(a + ahead * z + palm * 0.0016 * h.size, b + ahead * z + palm * 0.0016 * h.size, 0.0048 * h.size, 0.0048 * h.size, "strap", "hard")
    # the strap follows the outline of the wrist
    fore = unit(h.joint_at("elbow") - h.joint_at("wrist"))
    mid = h.joint_at("wrist") + fore * 0.004 * h.size
    off = (pts - mid) @ fore
    ring = pts[(np.abs(off) < 0.014 * h.size) & np.isin(h.main, ("wrist", "elbow", "palm"))]
    flat = ring - mid - np.outer((ring - mid) @ fore, fore)
    u = unit(np.cross(fore, palm))
    v = np.cross(fore, u)
    x, y = flat @ u, flat @ v
    line = []
    for a in np.linspace(0, 2 * np.pi, 25)[:-1]:
        reach = (x * np.cos(a) + y * np.sin(a)).max()
        line.append((np.cos(a), np.sin(a), reach))
    dirs = np.array([q[:2] for q in line])
    far = np.array([q[2] for q in line])
    edge = []
    for i in range(len(line)):  # the corner between two sides of the hull
        k = (i + 1) % len(line)
        edge.append(np.linalg.solve(np.stack([dirs[i], dirs[k]]), np.array([far[i], far[k]])))
    for i in range(len(edge)):
        a, b = edge[i - 1], edge[i]
        for z in (-0.0075 * h.size, 0.0, 0.0075 * h.size):
            c.limb(mid + u * a[0] + v * a[1] + fore * z, mid + u * b[0] + v * b[1] + fore * z, 0.0036 * h.size, 0.0036 * h.size, "strap", "hard")
    k = int(np.argmin([(u * e[0] + v * e[1]) @ palm for e in edge]))  # its buckle on the back of the hand
    c.box(mid + u * edge[k][0] + v * edge[k][1] - palm * 0.001 * h.size, (0.0085 * h.size, 0.0048 * h.size, 0.0098 * h.size), "shell_pad", edge=0.002 * h.size, rot=turned)
