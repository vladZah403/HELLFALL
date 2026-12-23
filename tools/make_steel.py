"""Weapons built in Blender out of polygons with hard edges (tools/blender/NAME.py), as pictures for the hand.

  python tools/make_steel.py look NAME OUT.png [LEVEL] [FRAME]   one frame, lit about as in the game
  python tools/make_steel.py NAME...                             all frames of a weapon, plain and improved

Blender gives for every ray the colour, where the surface faces, how open and how far it is; the hand
(tools/hands.py) is laid over that and the rest is as in make_arms.py. BLENDER names the program."""

import json
import os
import subprocess
import sys
import tempfile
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
    with tempfile.TemporaryDirectory() as folder:
        job["out"] = folder.replace("\\", "/")
        (Path(folder) / "job.json").write_text(json.dumps(job), encoding="utf-8")
        run = subprocess.run([BLENDER, "-b", "--factory-startup", "--python-exit-code", "1", "--python", str(arms.ROOT / f"tools/blender/{name}.py"), "--", f"{folder}/job.json"], capture_output=True, text=True, encoding="utf-8", errors="replace")
        if run.returncode:
            sys.exit((run.stdout + run.stderr)[-3000:])
        done = [dict(np.load(f"{folder}/frame{n}.npz")) for n in range(len(frames))]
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
        out[f] = a, got["S"][..., 1] > 0.5
    return out


def pictures(name, level, frames, scale, keep=""):
    out, arms.HANDS = {}, {}
    arms.HANDS.update(arms.hold(name, frames))
    for i, (whole, metal) in rendered(name, level, frames, scale, keep).items():
        whole = arms.dressed((name, i, scale, whole))
        k = max(1, scale // arms.FINE)
        three = arms.smaller(whole, Clay({n: "000000" for n in names()}), k)
        steel = metal & (whole[..., 0] == names().index(MADE))  # which part of it is bare metal is known for every ray
        h, w = steel.shape[0] // k, steel.shape[1] // k
        mostly = steel.reshape(h, k, w, k).mean((1, 3)) > 0.5
        made = np.array(three[2]).astype(float)
        made[..., 1] += np.where(mostly & (np.array(three[0])[..., 3] > 0), 85, 0)
        three[2] = Image.fromarray(np.clip(made, 0, 255).astype("uint8"))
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
    if args[0] == "look":
        return look(args[1], args[2], *map(int, args[3:]))
    points = arms.ROOT / "data/arms.json"
    where = json.loads(points.read_text(encoding="utf-8"))
    for name in args:
        g, view = guns.GUNS[name], arms.View(name)
        for level in range(STEEL[name]["levels"] + 1):
            done = pictures(name, level, list(range(len(g["frames"]))), arms.SCALE, str(arms.ROOT / f"tools/blender/{name}{level or ''}.blend"))
            for part, end in enumerate(("", "_n", "_m")):
                arms.sheet([done[i][part] for i in range(len(g["frames"]))]).save(arms.OUT / f"{name}{level or ''}{end}.png")
        shot = guns.Pose(*g["frames"][1][:2], g["butt"])
        spots = {"muzzle": g["muzzle"], "flash": shot.to(g["muzzle"]), "window": shot.to(g["window"])}
        if "muzzle1" in STEEL[name]:  # the first part makes it longer
            spots["flash1"] = shot.to(STEEL[name]["muzzle1"])
        dx, dy = view.shift
        where[name] = {"canvas": [view.left + dx, view.top + dy, view.w, view.h], **{k: [round(float(q + d), 1) for q, d in zip(view.seen(p), (dx, dy))] for k, p in spots.items()}}
    points.write_text(json.dumps(where, indent="\t") + "\n", encoding="utf-8", newline="\n")
    return None


if __name__ == "__main__":
    main(sys.argv[1:])
