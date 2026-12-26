"""The things of the game as real models, built and baked in Blender: python tools/make_models.py [NAME ...]
The weapons (pistol, shotgun ...) are those of tools/blender, for the workshop: assets/things/gun_NAME_3d.*

tools/things/things.py says what they are made of. From each come assets/things/NAME.glb (a mesh for every frame), NAME.png
(its paint), NAME_n.png (red, green: where a texel faces, blue: it glows) and the flat pictures assets/sprites/NAME(_n).png
that stand in for it far away. scripts/world/solid.gd shows them. BLENDER names the program, as in make_steel.py."""
import json
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from make_art import outline, rim, sheet  # noqa: E402
from make_steel import BLENDER  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT, FLAT = ROOT / "assets/things", ROOT / "assets/sprites"
PER = 72  # pixels to the metre in the flat pictures
SIZE = {**dict.fromkeys(("canister", "box", "tank", "hung", "med", "ammo", "console", "terminal", "shop", "bottle", "statue", "crystal", "locker", "generator", "pallet", "bed", "rack", "cart", "coffin", "cocoon", "overturned", "vendor", "jars", "post", "forklift", "reel", "scanner", "desk", "sandbags", "dish", "anvil", "ingots", "organ", "candles", "minecart", "drill", "cage", "cauldron", "skulls", "pillar", "rider", "pew", "altar", "booth", "shelf", "tent", "pump", "rib", "throne", "stake"), 1024), "hoist": 2048, "hellgate": 2048, "headframe": 2048, "rat": 256, "bolt": 256, "medkit_small": 512, "gurney": 1024, "barrel": 1024, "bench": 1024}  # of the paint; 512 for the rest
FLOOR = ("medkit", "medkit_small", "shells", "bullets", "armor", "armor_big", "cells", "fuel", "grenades", "rage", "shield", "double", "part")  # seen more from above
SIDEWAYS = {"box": 33.0, "forklift": 35.0, "minecart": 30.0, "ingots": 30.0, "reel": 60.0}
CANVAS = {"medkit_small": (48, 36), "medkit": (54, 42), "shells": (48, 36), "bullets": (44, 38), "barrel": (52, 80), "gurney": (152, 84), "bench": (124, 140), "soldier_back": (120, 60), "doctor_back": (120, 60), "soldier_face": (120, 60), "doctor_face": (120, 60),
          "soldier_sits": (90, 84), "doctor_sits": (90, 84), "soldier_half": (110, 50), "soldier_headless": (120, 60), "gore_arm": (40, 24), "gore_leg": (50, 30), "gore_head": (34, 30), "gore_sleeve": (40, 24), "doctor_nailed": (128, 160), "body_bag": (130, 44), "doctor_dying": (90, 84), "soldier_dying": (90, 84),
          "armor": (60, 51), "armor_big": (60, 51), "cells": (30, 46), "fuel": (36, 45), "grenades": (48, 36), "charge": (24, 28), "key_red": (36, 48), "key_blue": (36, 48),
          "rage": (48, 46), "shield": (44, 44), "double": (46, 44), "part": (44, 46), "canister": (50, 86),
          "box": (78, 74), "tank": (68, 172), "brazier": (54, 72), "post": (56, 156), "hung": (52, 222), "med": (44, 104), "ammo": (44, 104), "bones": (60, 32), "console": (72, 100), "terminal": (72, 100), "shop": (72, 100),
          "bottle": (56, 96), "statue": (84, 162), "crystal": (90, 124), "locker": (88, 140), "generator": (92, 112), "pallet": (88, 98), "bed": (130, 124), "rack": (64, 148), "cart": (112, 90), "coffin": (144, 82),
          "cocoon": (84, 122), "overturned": (140, 76), "vendor": (72, 146), "jars": (80, 122), "extinguisher": (30, 50),
          "forklift": (170, 182), "reel": (110, 104), "scanner": (160, 160), "desk": (126, 112), "sandbags": (170, 80), "dish": (118, 156), "anvil": (90, 84), "ingots": (92, 62), "organ": (172, 226), "candles": (78, 132), "minecart": (112, 120), "drill": (112, 180), "cage": (84, 166), "cauldron": (96, 96), "skulls": (84, 66), "pillar": (92, 236), "hoist": (250, 280), "rider": (90, 146), "pew": (160, 96), "altar": (164, 116), "booth": (142, 214), "shelf": (124, 194), "tent": (190, 124), "pump": (150, 118), "footing": (66, 70), "hellgate": (620, 700), "rib": (150, 470), "throne": (250, 390), "stake": (90, 228), "headframe": (420, 760), "rat": (44, 24), "bolt": (72, 72), "fireball": (96, 96), "halo": (100, 100),
          "flame": (72, 84), "explosion": (76, 76), "blood": (76, 84), "spark": (76, 76), "puff": (76, 76), "smoke": (64, 64), "splat": (64, 64), "bits": (16, 16)}
ROUND = ("bolt", "fireball", "halo", "explosion", "blood", "spark", "puff", "smoke", "splat", "bits")  # their middle is at 0, not their feet

SEEN = ("smoke", "splat")  # of these the game takes the pictures only
FILMS = ("flame", "explosion", "blood", "spark", "puff", "bits")

GUNS = {n: g["levels"] + 1 for n, g in json.loads((ROOT / "tools/blender/guns.json").read_text(encoding="utf-8")).items()}  # plain and with every part


def srgb(a):
    a = np.clip(a, 0, 1)
    return np.where(a < 0.0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - 0.055)


def flat(got, i, w, h):
    """What the camera saw, in the pixels of the game."""
    part = lambda a: a.reshape(h, 6, w, 6, -1)  # noqa: E731
    on = part((got[f"A{i}"][..., :1] > 0.5).astype(float))
    mean = lambda a: (part(a) * on).sum((1, 3)) / np.maximum(on.sum((1, 3)), 1)  # noqa: E731
    there = on.mean((1, 3))[..., 0] > 0.45
    colour = srgb(mean(got[f"C{i}"][..., :3]))
    n = mean(got[f"N{i}"][..., :3]) @ got["rot"]
    n /= np.maximum(np.linalg.norm(n, axis=2), 1e-6)[..., None]
    glows = mean(got[f"I{i}"][..., :1])[..., 0] > 1.5
    img = np.dstack([colour, there]) * there[..., None]
    face = np.dstack([n[..., 0] * 0.5 + 0.5, n[..., 1] * 0.5 + 0.5, glows])
    face[~there] = (0.5, 0.5, 0)
    img, face = (Image.fromarray((np.clip(q, 0, 1) * 255 + 0.5).astype("uint8")) for q in (img, face))
    return outline(img), rim(face, img)


def blender(script, *words):
    run = subprocess.run([BLENDER, "-b", "--factory-startup", "--python-exit-code", "1", "--python", str(ROOT / f"tools/things/{script}.py"), "--", *words],
                         capture_output=True, text=True, encoding="utf-8", errors="replace")
    if run.returncode:
        raise RuntimeError((run.stdout + run.stderr)[-1800:])
    return re.search(r"thing: .*", run.stdout).group(0)


def keep(folder, title):
    a = dict(np.load(f"{folder}/baked.npz"))
    Image.fromarray((srgb(a["colour"]) * 255 + 0.5).astype("uint8")).save(OUT / f"{title}.png")
    Image.fromarray((np.clip(np.dstack([a["faces"][..., :2], a["shine"]]), 0, 1) * 255 + 0.5).astype("uint8")).save(OUT / f"{title}_n.png")
    shutil.copy(f"{folder}/model.glb", OUT / f"{title}.glb")


def seen(name, pictures):
    """Smoke has to let light through and blood lies flat on the walls: the game takes only the pictures of these models."""
    if name == "splat":  # four cells among the marks of litter.png
        whole = Image.open(FLAT / "litter.png").convert("RGBA")
        for i, img in enumerate(pictures):
            whole.paste(img, ((2 + i) * 64, 0))
        whole.save(FLAT / "litter.png")
        return
    whole = Image.new("RGBA", (256, 64))
    for i, img in enumerate(pictures):
        a = np.asarray(img.convert("RGBA")).astype(float) / 255
        grey, there = a[..., :3].mean(2), a[..., 3] > 0.5
        deep = there.astype(float)  # how far from its edge: thin outside, thick within, in four steps
        inside = there.copy()
        for _ in range(9):
            q = np.pad(inside, 1)
            inside = inside & q[:-2, 1:-1] & q[2:, 1:-1] & q[1:-1, :-2] & q[1:-1, 2:]
            deep += inside
        thick = np.floor(np.clip(deep / 10, 0, 1) ** 1.3 * 5 + 0.5) / 5 * (0.3 + 0.45 * grey)
        whole.paste(Image.fromarray((np.dstack([grey * 0.55 + 0.4] * 3 + [thick * there]) * 255).clip(0, 255).astype("uint8")), (i * 64, 0))
    whole.save(FLAT / "smoke.png")


def make(name):
    if name in GUNS:
        with tempfile.TemporaryDirectory() as folder:
            said = blender("gunbake", name, "1024", folder, str(GUNS[name]))
            keep(folder, f"gun_{name}_3d")
            return said
    size, (w, h) = SIZE.get(name, 1024 if name.startswith(("soldier_", "doctor_", "body_")) else 512), CANVAS[name]
    low = name in FLOOR
    view = {"per": 64 if name in SEEN else PER, "w": w, "h": h, "foot": h // 2 if name in ROUND else 0 if name == "flame" else 3, "turned": SIDEWAYS.get(name, 18.0 if low else 0.0),
            "pitch": 90 if name == "splat" else 0 if name in FILMS + SEEN else 16 if low else 8}
    with tempfile.TemporaryDirectory() as folder:
        said = blender("bake", name, str(size), folder, json.dumps(view))
        if name not in SEEN:
            keep(folder, name)
        got = dict(np.load(f"{folder}/seen.npz"))
        both = [flat(got, i, w, h) for i in range(sum(q.startswith("C") for q in got))]
        if name in SEEN:
            seen(name, [b[0] for b in both])
        if name in SEEN or name == "bits":
            return said
        sheet([b[0] for b in both]).save(FLAT / f"{name}.png")
        sheet([b[1].convert("RGBA") for b in both]).convert("RGB").save(FLAT / f"{name}_n.png")
        return said


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(3) as pool:
        wanted = sys.argv[1:] or list(CANVAS) + list(GUNS)
        failed = []
        for name, job in [(n, pool.submit(make, n)) for n in wanted]:  # one that fails does not stop the others
            try:
                print(job.result(), flush=True)
            except Exception as e:  # noqa: BLE001
                failed.append(name)
                print(f"FAILED: {name}: {str(e)[-700:]}", flush=True)
    sys.exit(f"failed: {' '.join(failed)}" if failed else 0)
