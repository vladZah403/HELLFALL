"""Makes the lurker from a figure by Vasian-Digital3D (CC BY 4.0, see CREDITS.md): python tools/bodies/lurker.py lurker.glb
Its film of movements is cut into those of the game, its steps are our own, its skin becomes pixels in the shades of the others."""
import io
import json
import struct
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parent.parent)]
import sculpt  # noqa: E402

V = np.array
ROOT, HERE = sculpt.ROOT, sculpt.HERE
SKIN, FACES, WAIST = 512, 9500, 1.2
SIZE = 0.78  # in the game, of what it was made in; all other lengths here are in the old size
BAYER = sculpt.BAYER


def turned(v):
    """The matrices of turns round the vectors v (..., 3), as long as the angle."""
    v = V(v, float)
    a = np.linalg.norm(v, axis=-1)[..., None, None]
    n = v / np.maximum(a[..., 0], 1e-12)
    k = np.zeros(v.shape[:-1] + (3, 3))
    k[..., 0, 1], k[..., 0, 2], k[..., 1, 2] = -n[..., 2], n[..., 1], -n[..., 0]
    k -= np.swapaxes(k, -1, -2)
    return np.eye(3) + np.sin(a) * k + (1 - np.cos(a)) * (k @ k)


def vector(m):
    """The other way round."""
    a = np.arccos(np.clip((np.trace(m, axis1=-2, axis2=-1) - 1) / 2, -1, 1))
    v = np.stack([m[..., 2, 1] - m[..., 1, 2], m[..., 0, 2] - m[..., 2, 0], m[..., 1, 0] - m[..., 0, 1]], -1)
    long = np.linalg.norm(v, axis=-1, keepdims=True)
    half = np.stack([(m[..., i, i] + 1) / 2 for i in range(3)], -1)  # half a turn: the axis from the diagonal
    v = np.where((long < 1e-5) & (a[..., None] > 1), np.sqrt(np.maximum(half, 0)), v / np.maximum(long, 1e-9))
    return v * a[..., None]


# ---------- movements: every pose is where each bone's own point is and how it is turned ----------

class Film:
    def __init__(self, d):
        self.names = [str(n) for n in d["names"]]
        self.heads, f = d["heads"], d["frames"]
        self.p = np.einsum("fbij,bj->fbi", f[..., :3, :3], self.heads) + f[..., :3, 3]
        u, _s, vt = np.linalg.svd(f[..., :3, :3])
        self.r = u @ vt
        self.hip = self.find("Pelvis")
        self.up = [self.parent(n) for n in self.names]
        self.toes = [k for k, n in enumerate(self.names) if "_Toe" in n or "_Foot" in n]

    def find(self, what):
        return next(k for k, n in enumerate(self.names) if what in n)

    def parent(self, name):
        def one(what):
            return next((k for k, n in enumerate(self.names) if what in n), None)
        side = "L" if "_L_" in name else "R"
        for part, up in (("Pelvis", None), ("Spine2", "Spine1"), ("Spine1", "Spine_"), ("Spine_", "Pelvis"), ("Neck", "Spine2"), ("Head", "Neck"), ("Clavicle", "Neck"),
                         ("UpperArm", f"_{side}_Clavicle"), ("Forearm", f"_{side}_UpperArm"), ("Hand", f"_{side}_Forearm"), ("Finger5", f"_{side}_Hand"),
                         ("Thigh", "Pelvis"), ("Calf", f"_{side}_Thigh"), ("Foot", f"_{side}_Calf"), ("Toe", f"_{side}_Foot")):
            if part in name:
                return one(up) if up else None
        for part in ("Tentacle", "Finger"):
            if part in name:
                n = name.split(part)[1].split("_")[0]
                if part == "Tentacle":
                    return one(f"_{side}_Tentacle{int(n) - 1}_") if int(n) > 1 else one("Head")
                return one(f"_{side}_Finger{n[0]}_") if len(n) > 1 else one(f"_{side}_Hand")
        raise KeyError(name)

    def pose(self, f):
        """A frame, its hips over the middle."""
        f = float(np.clip(f, 0, len(self.p) - 1))
        a, b = int(f), min(int(f) + 1, len(self.p) - 1)
        out = mix((self.p[a], self.r[a]), (self.p[b], self.r[b]), f - a)
        return out[0] - out[0][self.hip] * (1, 0, 1), out[1]

    def below(self, k):
        out = [k]
        for i in range(len(self.names)):
            j = self.up[i]
            while j is not None and j != k:
                j = self.up[j]
            if j == k:
                out.append(i)
        return out

    def turn(self, pose, k, axis, degrees):
        """Turns a bone, and all that hangs on it, round its own point."""
        p, r = pose[0].copy(), pose[1].copy()
        m = turned(V(axis, float) * np.radians(degrees))
        some = self.below(k)
        p[some] = (p[some] - p[k]) @ m.T + p[k]
        r[some] = m @ r[some]
        return p, r


def mix(a, b, k):
    return a[0] * (1 - k) + b[0] * k, a[1] @ turned(vector(np.swapaxes(a[1], -1, -2) @ b[1]) * k)


def smooth(k):
    return k * k * (3 - 2 * k)


def moves(film, lowest):
    """{title: poses}; `lowest(pose)`: how high its lowest corner is."""
    stand = film.pose(240)
    x, y = V([1, 0, 0]), V([0, 1, 0])
    out = {}

    def ground(pose, k=1.0):
        return pose[0] - (0, lowest(pose) * k, 0), pose[1]

    n = 16
    idle = [film.pose(182 + 96 * i / (n - 1)) for i in range(n)]
    out["idle"] = [mix(q, idle[0], smooth(max(0.0, (i - 10) / (n - 1 - 10)))) for i, q in enumerate(idle)]
    legs = [[film.find(f"_{s}_{part}") for part in ("Thigh", "Calf", "Foot")] for s in "LR"]
    walk = []
    for i in range(25):
        t = i / 24 * 2 * np.pi
        q = film.turn(stand, film.find("Spine_"), x, 7)
        q = film.turn(q, film.find("Spine1"), y, 9 * np.sin(t))
        for side, (thigh, calf, foot) in enumerate(legs):
            u = t + np.pi * side
            swing = np.sin(u)  # 1: ahead
            lift = max(0.0, np.cos(u)) ** 1.3  # it comes forward
            q = film.turn(q, thigh, x, -34 * swing - 24 * lift + 4)
            q = film.turn(q, calf, x, 56 * lift + 8)
            q = film.turn(q, foot, x, 26 * max(0.0, -swing) * (1 - lift) - 24 * lift + 6 * swing)
            q = film.turn(q, film.find("_%s_UpperArm" % "LR"[side]), x, 24 * swing)
        for s, side in enumerate("LR"):
            for k in range(1, 9):
                q = film.turn(q, film.find(f"_{side}_Tentacle{k}_"), x, 5.0 * np.sin(2 * t - k * 0.7 + s))
        walk.append(ground(q))
    walk[-1] = walk[0]
    out["walk"] = walk
    out["wind"] = [mix(stand, film.pose(526 + 26 * k), min(1.0, k * 2.5)) for k in np.linspace(0, 1, 12)]
    out["strike"] = [film.pose(552 + 20 * k) for k in np.linspace(0, 1, 12)]
    out["pain_1"] = [mix(stand, film.pose(104 + 12 * k), min(1.0, 0.35 + k * 2)) for k in np.linspace(0, 1, 7)]
    out["pain_2"] = [mix(stand, film.pose(146 + 12 * k), min(1.0, 0.35 + k * 2)) for k in np.linspace(0, 1, 7)]
    lies = film.pose(719)
    for no, (first, yaw) in enumerate(((116, 0), (590, 150))):
        fall = []
        at = lies
        if yaw:
            m = turned((0, np.radians(yaw), 0))
            at = (lies[0] @ m.T, m @ lies[1])
        for k in np.linspace(0, 1, 25):
            a = mix(stand, film.pose(first), smooth(min(1.0, k / 0.3)))
            over = smooth(np.clip((k - 0.18) / 0.66, 0, 1)) ** 1.5
            q = mix(a, at, over)
            low = lowest(q)
            q = (q[0] - (0, low if low < 0 or k > 0.8 else low * over, 0), q[1])
            fall.append(q)
        for i, bump in ((21, 0.05), (22, 0.025)):
            fall[i] = (fall[i][0] + (0, bump, 0), fall[i][1])
        out[f"death_{no + 1}"] = fall
    return out


# ---------- skin ----------

def pictures(glb):
    b = Path(glb).read_bytes()
    n = struct.unpack("<I", b[12:16])[0]
    j, start = json.loads(b[20:20 + n]), 28 + n
    out = []
    for im in j["images"]:
        v = j["bufferViews"][im["bufferView"]]
        out.append(Image.open(io.BytesIO(b[start + v.get("byteOffset", 0):][:v["byteLength"]])))
    return out[0].convert("RGB"), out[2].convert("RGB")


def texels(mesh, size=SKIN):
    """Which places of the body the texels show: places, rows from below, columns."""
    where, seen = np.zeros((size, size, 3)), np.zeros((size, size), bool)
    for corners, uv in zip(mesh["co"][mesh["tri"]], mesh["uv"]):
        q = uv % 1.0 * size - 0.5
        if np.ptp(q, 0).max() > size / 2:
            continue
        lo, hi = np.floor(q.min(0) - 1).astype(int), np.ceil(q.max(0) + 1).astype(int)
        x, y = np.meshgrid(np.arange(max(0, lo[0]), min(size, hi[0] + 1)), np.arange(max(0, lo[1]), min(size, hi[1] + 1)))
        m = np.column_stack([q[1] - q[0], q[2] - q[0]])
        if abs(np.linalg.det(m)) < 1e-9 or not x.size:
            continue
        w = (np.stack([x, y], -1) - q[0]) @ np.linalg.inv(m).T
        w = np.concatenate([1 - w.sum(-1, keepdims=True), w], -1)
        on = w.min(-1) > -0.15
        where[y[on], x[on]] = w[on] @ corners
        seen[y[on], x[on]] = True
    y, x = np.nonzero(seen)
    return where[y, x], y, x


def skins(glb, mesh, film, w):
    """Painted anew in the flat shades of the others: hide, bare meat, bone. Of its own skin only the large light and
    dark and the red of its jaws are left. What burns deep in them glows."""
    colour, relief = pictures(glb)
    n = SKIN // 2  # texels as large as those of the others
    soft, sharp = (np.asarray(colour.filter(ImageFilter.GaussianBlur(r)).resize((n, n), Image.BOX), float) / 255 for r in (9, 3))
    p, y, x = texels(mesh, n)
    row = n - 1 - y
    near = np.concatenate([((q[:, None] - mesh["co"][None]) ** 2).sum(-1).argmin(1) for q in np.array_split(p, len(p) // 400 + 1)])
    kinds = (("Finger", "Toe"), ("Tentacle",), ("Neck", "Head", "Clavicle", "Spine2"), ("UpperArm", "Forearm", "Hand"), ("Thigh", "Calf", "Foot"))
    of = V([next((i for i, words in enumerate(kinds) if any(q in b for q in words)), 5) for b in film.names])
    part = of[w.argmax(1)][near]
    s, c, grey = soft[row, x], sharp[row, x], V((0.3, 0.55, 0.15))
    red = c[:, 0] - np.maximum(c[:, 1], c[:, 2])
    lum = np.argsort(np.argsort(s @ grey)) / len(s)
    light = np.clip(0.2 + 0.5 * lum + 2.2 * ((c - s) @ grey), 0, 0.999)
    d = BAYER[row % 4, x % 4] * 0.35
    ramp = {k: sculpt.hexes(v) for k, v in {
        "hide": "110d13 221a25 362a38 4e3e4c 685660", "shell": "0b0810 181220 281e33 3c2f48", "meat": "2a0508 540c10 861a18 b03024",
        "bone": "4a3a30 86725a b8a684 ddd0ac", "jaw": "3c060a 78100e b4231a e2502a"}.items()}
    out = np.zeros((len(p), 3))

    def paint(name, where):
        r = ramp[name]
        out[where] = r[np.clip(np.floor(light * len(r) + d), 0, len(r) - 1).astype(int)][where]
    paint("hide", part >= 0)
    aside, trunk = np.abs(p[:, 0]), (part == 5) | (part == 2)
    front = trunk & (p[:, 2] > np.median(p[trunk, 2])) & (p[:, 1] > 1.2) & (p[:, 1] < 1.85) & (aside < 0.17)
    paint("meat", front)
    paint("bone", front & (np.sin((p[:, 1] - aside * 0.5) * 2 * np.pi / 0.105) > 0.15) & (aside > 0.02))
    paint("meat", ((part == 3) | (part == 4)) & (np.sin(p[:, 2] * 34 + p[:, 1] * 3) > 0.72))
    paint("bone", part == 0)
    jaws = part == 1
    paint("shell", jaws)
    inside, rim = jaws & (red > 0.16), jaws & (red > 0.115) & (red <= 0.16)
    paint("jaw", inside)
    paint("bone", rim)
    hot = inside & (light > np.percentile(light[inside], 88))
    out[hot] = (255, 138, 36)
    picture = np.zeros((n, n, 3))
    picture[:] = ramp["hide"][1]
    picture[row, x] = out
    r = np.asarray(relief.filter(ImageFilter.GaussianBlur(5)).resize((n, n), Image.BOX), float)
    r = 128 + (r - 128) * 0.7
    r[..., 2] = 0
    r[row[hot], x[hot], 2] = 255
    print("skin: inside %d%%, rim %d%%, glows %d%%" % tuple(100 * q.mean() for q in (inside, rim, hot)))
    return tuple(Image.fromarray(np.clip(q, 0, 255).astype("uint8")).resize((SKIN, SKIN), Image.NEAREST) for q in (picture, r))


def make(glb):
    out = ROOT / "assets/bodies"
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        import os
        import subprocess
        exe = os.environ.get("BLENDER") or next((Path(os.environ["LOCALAPPDATA"]) / "Programs/blender-portable").glob("*/blender.exe"))
        subprocess.run([str(exe), "-b", "--factory-startup", "--python-exit-code", "1", "-P", str(HERE / "lurker_mesh.py"), "--", str(Path(glb).resolve()), str(work), str(FACES), str(SIZE)], check=True)
        mesh, d = dict(np.load(work / "mesh.npz")), dict(np.load(work / "film.npz"))
        film, w, co = Film(d), d["weights"], mesh["co"]
        few = np.arange(0, len(co), 3)

        def lowest(pose):
            q = np.einsum("bij,nbj->nbi", pose[1], co[few][:, None] - film.heads[None]) + pose[0][None]
            return np.percentile((q * w[few][..., None]).sum(1)[:, 1], 0.4)
        all_moves = moves(film, lowest)
        toe = film.find("_L_Foot")
        steps = V([q[0][toe] for q in all_moves["walk"]])
        print("stride %.2f m" % (SIZE * 2 * np.ptp(steps[:, 2])))
        skin, relief = skins(glb, mesh, film, w)
        skin.save(out / "lurker.png")
        relief.save(out / "lurker_n.png")
        p, y, x = texels(mesh)
        spots = [(V(q, float), r) for q, r in (((0.1, 1.55, 0.2), 0.13), ((-0.18, 1.35, 0.1), 0.1), ((0.2, 0.95, 0.12), 0.1), ((-0.1, 1.75, -0.25), 0.14), ((0.05, 1.2, -0.2), 0.11), ((-0.25, 0.75, 0.05), 0.1), ((0.0, 2.1, 0.45), 0.13))]
        near = [(p[np.linalg.norm(p - q, axis=1).argmin()], r) for q, r in spots]
        sculpt.torn(p, y, x, skin, near).save(out / "lurker_w.png")
        main = [film.names[k] for k in w.argmax(1)]
        side = co[:, 1] - WAIST + 0.03 * np.sin(co[:, 0] * 40) + 0.02 * np.sin(co[:, 2] * 55)
        arm = V([any(q in n for q in ("Clavicle", "UpperArm", "Forearm", "Hand", "Finger", "Tentacle", "Head", "Neck")) for n in main])
        leg = V([any(q in n for q in ("Thigh", "Calf", "Foot", "Toe")) for n in main])
        side = np.where(arm, np.maximum(side, 0.2), np.where(leg, np.minimum(side, -0.05), side))
        names = [f"bone_{i:02}" for i in range(len(film.names))]
        data = {"weights": w, "ends": V([[q, q + (0, 0.06, 0)] for q in film.heads]) * SIZE, "names": V(names), "up": V([""] * len(names)), "side": side * SIZE}
        for title, poses in all_moves.items():
            m = np.zeros((len(poses), len(names), 4, 4))
            m[..., 3, 3] = 1
            for i, (at, r) in enumerate(poses):
                m[i, :, :3, :3] = r
                m[i, :, :3, 3] = (at - np.einsum("bij,bj->bi", r, film.heads)) * SIZE
            data["move_" + title], data["time_" + title] = m, np.linspace(0, sculpt.LONG.get(title, 1.0), len(poses))
        np.savez(work / "rig.npz", **data)
        sculpt.blender("rig", work, out / "lurker.glb", HERE / "lurker.blend", out / "lurker.png")
    upper = co[side > 0] * SIZE
    core = upper[np.abs(upper[:, 0]) < 0.35 * SIZE]
    facts = ROOT / "data/bodies.json"
    known = json.loads(facts.read_text("utf-8"))
    known["lurker"] = {"middle": [0.0, round(float((upper[:, 1].min() + upper[:, 1].max()) / 2), 3), 0.0], "behind": round(float(-np.percentile(core[:, 2], 4)), 3), "size": 1.0}
    facts.write_text("{\n" + ",\n".join(f'"{k}": {json.dumps(v)}' for k, v in sorted(known.items())) + "\n}\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    make(sys.argv[1])
