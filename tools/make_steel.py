"""Weapons built in Blender out of polygons with hard edges (tools/blender/NAME.py), as pictures for the hand.

  python tools/make_steel.py look NAME OUT.png [LEVEL] [FRAME]   one frame, lit about as in the game
  python tools/make_steel.py icons                               the panel and what lies on the floor
  python tools/make_steel.py NAME...                             all frames of a weapon, plain and improved

Blender gives for every ray the colour, where the surface faces, how open and how far it is; the hand
(tools/hands.py) is laid over that and the rest is as in make_arms.py. BLENDER names the program."""

import json
import os
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import make_arms as arms  # noqa: E402
import make_guns as guns  # noqa: E402
from clay import Clay  # noqa: E402

BLENDER = os.environ.get("BLENDER") or str(Path(os.environ["LOCALAPPDATA"]) / "Programs/blender-portable/blender-4.5.18-windows-x64/blender.exe")
STEEL = json.loads((arms.ROOT / "tools/blender/guns.json").read_text(encoding="utf-8"))
MADE = "steel_part"  # what the hand lies on; the numbers of the surface come from Blender
arms.STUFF[MADE] = ("505050", 0.4, 0, "", 0)


def held(name):
    """What the fingers close round: the pump or the grip alone, as a plain solid."""
    own = STEEL[name]

    def build(c, slide):
        for at, half, edge, goes, *leans in own["held"]:
            c.box((at[0], at[1], at[2] + slide * goes), half, MADE, edge=edge, **({"rot": guns.turn("x", leans[0])} if leans else {}))
        for a, b, r in own.get("round", []):
            c.tube(a, b, r, MADE)
    return build


for _n, _g in STEEL.items():
    guns.GUNS[_n] = {**guns.GUNS.get(_n, {}), "build": held(_n), "muzzle": tuple(_g["muzzle"]), "window": tuple(_g["window"]), "butt": tuple(_g["butt"]),
                     "frames": [tuple(f) for f in _g["frames"]], "away": _g.get("away", {})}
    arms.CONF["own"][_n] = {**arms.CONF["own"].get(_n, {}), **_g["view"]}
    arms.HOLDS[_n] = [(side, tuple(at), {k: tuple(v) if isinstance(v, list) else v for k, v in own.items()}, goes) for side, at, own, goes in _g["hands"]]
    arms.heavy.GUNS.pop(_n, None)


def names():
    return Clay({k: "000000" for k in list(guns.PAINT) + [k for k in arms.STUFF if k not in guns.PAINT]}).names


def blender(name, job, **more):
    """What it sees: for every frame of the job the passes C colour, S rough / kind / number, N, O, Z, A."""
    with tempfile.TemporaryDirectory() as folder:
        job["out"] = folder.replace("\\", "/")
        (Path(folder) / "job.json").write_text(json.dumps(job), encoding="utf-8")
        run = subprocess.run([BLENDER, "-b", "--factory-startup", "--python-exit-code", "1", "--python", str(arms.ROOT / f"tools/blender/{name}.py"), "--", f"{folder}/job.json"], capture_output=True, text=True, encoding="utf-8", errors="replace", env={**os.environ, **more})
        if run.returncode:
            sys.exit((run.stdout + run.stderr)[-3000:])
        return [dict(np.load(f"{folder}/frame{n}.npz")) for n in range(len(job["frames"]))]


FAR = 20.0  # metres: from there nothing has perspective
WAYS = {"left": ((0, 0, 1), (0, 1, 0), (-1, 0, 0)), "right": ((0, 0, -1), (0, 1, 0), (1, 0, 0)), "top": ((1, 0, 0), (0, 0, -1), (0, 1, 0)),
        "bottom": ((1, 0, 0), (0, 0, 1), (0, -1, 0)), "front": ((-1, 0, 0), (0, 1, 0), (0, 0, -1)), "back": ((1, 0, 0), (0, 1, 0), (0, 0, 1))}  # right, up, to the eye


def seen_from(name, way, per_metre, scale=1):
    """The whole weapon from far away: colour (alpha: there), kind, facing (of the weapon), open, and the place of every point."""
    aim, mid = np.array(WAYS[way], float), np.array((0, 0.0, -0.09))
    w, h = round((0.24 if way in ("top", "bottom", "front", "back") else 0.82) * per_metre), round((0.82 if way in ("top", "bottom") else 0.36) * per_metre)
    got = blender(name, {"level": 0, "w": w, "h": h, "scale": scale, "focal": per_metre * FAR, "left": -w / 2, "top": -h / 2, "aim": aim.tolist(), "at": (-(aim @ mid) + (0, 0, -FAR)).tolist(),
                         "frames": [{"slide": 0, "matrix": np.eye(4).tolist()}]}, WHOLE="1")[0]
    j, i = np.mgrid[0:h * scale, 0:w * scale]
    z = got["Z"][..., 0]
    p = np.dstack([((i + 0.5) / scale - w / 2) / (per_metre * FAR) * z, -((j + 0.5) / scale - h / 2) / (per_metre * FAR) * z, FAR - z]) @ aim + mid
    return got, got["A"][..., 0] > 0.5, p


def side(name, w, h):
    """Its left side, where most is to be seen, the barrel turned to the right: colour, facing, rough and so on, as large as fits."""
    got, there, _p = seen_from(name, "left", 800)
    ys, xs = np.where(there)
    x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    k = min((w - 2) * 8 / (x1 - x0), (h - 2) * 8 / (y1 - y0))
    box = ((x0 + x1) / 2 - w * 4 / k, (y0 + y1) / 2 - h * 4 / k)
    j, i = np.mgrid[0:h * 8, 0:w * 8]
    j, i = (np.clip(((q + 0.5) / k + b).astype(int), 0, n - 1) for q, b, n in ((j, box[1], there.shape[0]), (i, box[0], there.shape[1])))
    n = got["N"] @ np.array(WAYS["left"], float).T
    part = lambda a: a[j, i][:, ::-1].reshape(h, 8, w, 8, -1)  # noqa: E731
    on = part(there[..., None]).astype(float)
    mean = lambda a: (part(a) * on).sum((1, 3)) / np.maximum(on.sum((1, 3)), 1)  # noqa: E731
    solid, kind = on.mean((1, 3))[..., 0] > 0.45, mean(got["S"])
    n = mean(n) * (-1, 1, 1)
    n /= np.maximum(np.linalg.norm(n, axis=2), 1e-9)[..., None]
    open_ = 0.25 + 0.75 * mean(got["O"])[..., 0]
    colour = np.dstack([mean(got["C"]), solid])
    face = np.dstack([n[..., 0] * 0.5 + 0.5, n[..., 1] * 0.5 + 0.5, np.ones_like(open_)]) * solid[..., None]
    made = np.dstack([kind[..., 0], np.where(np.abs(kind[..., 1] - 1) < 0.5, 1 / 3, 0), open_]) * solid[..., None]
    return [Image.fromarray((np.clip(q, 0, 1) * 255 + 0.5).astype("uint8")) for q in (colour, face, made)], kind[..., 1] > 1.5


def icons():
    """The row of weapons in the panel and those that lie on the floor, from the models in the hand."""
    from make_art import outline, rim
    order = ("pistol", "shotgun", "rifle", "lance", "launcher", "burner")
    row = Image.new("RGBA", (192 * len(order), 60))
    with ThreadPoolExecutor(3) as pool:
        both = list(pool.map(lambda n: (side(n, 192, 60), side(n, 96, 40) if n != "pistol" else None), order))
    for i, n in enumerate(order):
        three, glow = both[i][0]
        img = np.array(lit(three)).astype(float)
        plain = np.array(three[0]).astype(float)
        img[glow, :3] = plain[glow, :3]
        row.paste(outline(Image.fromarray(img.astype("uint8"))), (i * 192, 0))
        if n != "pistol":
            three, glow = both[i][1]
            low = 39 - np.where(np.array(three[0])[..., 3].any(1))[0].max() - 1  # it lies on the ground
            colour, face = (np.roll(np.array(q), low, 0) for q in three[:2])
            colour[..., :3] = np.clip((colour[..., :3] / 255.0) ** 0.72 * 255 * (0.55 + 0.45 * np.roll(np.array(three[2])[..., 2:], low, 0) / 255.0), 0, 255)
            face[..., 2] = 0
            face[colour[..., 3] == 0] = (128, 128, 0)
            img = Image.fromarray(colour)
            outline(img).save(arms.ROOT / f"assets/sprites/gun_{n}.png")
            rim(Image.fromarray(face), img).save(arms.ROOT / f"assets/sprites/gun_{n}_n.png")
    row.save(arms.ROOT / "assets/ui/weapons.png")


def lit(three):
    return arms.lit(three, (((-0.5, 0.7, 0.6), (1.0, 0.92, 0.82), 6.0), ((0.8, 0.4, 0.5), (0.55, 0.65, 1.0), 3.4)), (0.55, 0.57, 0.65))


def rendered(name, level, frames, scale, keep=""):
    """The frames as Blender sees them, in the layers of make_arms.py."""
    view, g = arms.View(name), guns.GUNS[name]
    job = {"level": level, "w": view.w, "h": view.h, "scale": scale, "focal": view.focal, "left": view.left, "top": view.top, "aim": view.aim.tolist(), "at": view.at.tolist(), "frames": []}
    poses = []
    for i in frames:
        up, back, slide = g["frames"][i]
        pose = guns.Pose(up, back, g["butt"])
        m = np.eye(4)
        m[:3, :3], m[:3, 3] = pose.rot, pose.to((0, 0, 0))
        job["frames"].append({"slide": slide, "matrix": m.tolist(), "keep": keep if i == 0 else ""})
        poses.append(pose)
    done = blender(name, job)
    h, w = view.h * scale, view.w * scale
    j, i = np.mgrid[0:h, 0:w]
    v = np.stack([(view.left + (i + 0.5) / scale) / view.focal, -(view.top + (j + 0.5) / scale) / view.focal, np.full((h, w), -1.0)], 2)
    long = np.linalg.norm(v, axis=2)
    out = {}
    for f, got, pose in zip(frames, done, poses):
        a = np.zeros((h, w, arms.LAYERS), "float32")
        there = got["A"][..., 0] > 0.5
        ray = got["Z"][..., 0] * long
        p = ((v / long[..., None]) * np.where(there, ray, 1.0)[..., None] - view.at) @ view.aim
        a[..., 0] = np.where(there, names().index(MADE), -1)
        a[..., 1:4] = got["C"]
        a[..., 4:7] = got["N"] @ view.aim.T
        a[..., 7] = np.clip(0.3 - pose.rest(p.reshape(-1, 3))[:, 2].reshape(h, w), 0.12, 1.0)
        a[..., 8] = 0.12 + 0.88 * got["O"][..., 0]
        a[..., 9] = got["S"][..., 0]
        a[..., 10] = np.where(there, ray, 0)
        out[f] = a, got["S"][..., 1]
    return out


def pictures(name, level, frames, scale, keep=""):
    out, arms.HANDS = {}, {}
    arms.HANDS.update(arms.hold(name, frames))
    for i, (whole, kind) in rendered(name, level, frames, scale, keep).items():
        whole = arms.dressed((name, i, scale, whole))
        k = max(1, scale // arms.FINE)
        three = arms.smaller(whole, Clay({n: "000000" for n in names()}), k)
        own = whole[..., 0] == names().index(MADE)
        h, w = own.shape[0] // k, own.shape[1] // k
        mostly, glows = ((own & (np.abs(kind - q) < 0.5)).reshape(h, k, w, k).mean((1, 3)) > 0.5 for q in (1, 2))  # bare metal, light: known for every ray
        made = np.array(three[2]).astype(float)
        made[..., 1] += np.where(mostly & (np.array(three[0])[..., 3] > 0), 85, 0)
        three[2] = Image.fromarray(np.clip(made, 0, 255).astype("uint8"))
        colour = np.array(three[0])
        colour[glows & (colour[..., 3] > 0), 3] = 204  # the shader takes this for light
        three[0] = Image.fromarray(colour)
        out[i] = three
    return out


def look(name, to, level=0, frame=0):
    view = arms.View(name)
    big = Image.new("RGBA", (arms.ROWS * 16 // 9 * 2, arms.ROWS * 2), "#3a3648")
    img = arms.lit(pictures(name, level, [frame], arms.SCALE, os.environ.get("KEEP", ""))[frame])
    x, y = arms.ROWS * 8 // 9 + view.left + view.shift[0], arms.ROWS // 2 + view.top + view.shift[1]
    big.alpha_composite(img.crop((0, 0, min(img.width, big.width - x * 2), min(img.height, big.height - y * 2))), (x * 2, y * 2))
    big.convert("RGB").save(to)


def main(args):
    if args[0] == "icons":
        return icons()
    if args[0] == "look":
        return look(args[1], args[2], *map(int, args[3:]))
    points = arms.ROOT / "data/arms.json"
    where = {}
    for name in args:
        g, view = guns.GUNS[name], arms.View(name)
        for level in range(STEEL[name]["levels"] + 1):
            done = pictures(name, level, list(range(len(g["frames"]))), arms.SCALE, str(arms.ROOT / f"tools/blender/{name}{level or ''}.blend"))
            for part, end in enumerate(("", "_n", "_m")):
                arms.sheet([done[i][part] for i in range(len(g["frames"]))]).save(arms.OUT / f"{name}{level or ''}{end}.png")
        shot = guns.Pose(*g["frames"][1][:2], g["butt"])
        spots = {"muzzle": g["muzzle"], "flash": shot.to(g["muzzle"]), "window": shot.to(g["window"])}
        for n in range(1, STEEL[name]["levels"] + 1):  # some parts make it longer
            if f"muzzle{n}" in STEEL[name]:
                spots[f"flash{n}"] = shot.to(STEEL[name][f"muzzle{n}"])
        dx, dy = view.shift
        where[name] = {"canvas": [view.left + dx, view.top + dy, view.w, view.h], **{k: [round(float(q + d), 1) for q, d in zip(view.seen(p), (dx, dy))] for k, p in spots.items()}}
    where = json.loads(points.read_text(encoding="utf-8")) | where  # read late: weapons may be made side by side
    points.write_text(json.dumps(where, indent="\t") + "\n", encoding="utf-8", newline="\n")
    return None


if __name__ == "__main__":
    main(sys.argv[1:])
