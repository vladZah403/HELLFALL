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
SIZE = {**dict.fromkeys(("soldier_horned", "soldier_walled", "medic_grown", "poured", "slag_floats", "slag_climbs", "wheel", "stretcher_bench", "feet_up", "offering", "worker_bows", "medic_bows", "canister", "box", "tank", "tank_empty", "microscope", "centrifuge", "fumehood", "fridge", "pen", "manipulator", "board", "decon", "bodycart", "stove", "sofa", "basin", "bags", "sign", "radio", "searchlight", "helmets", "kitchen", "cross", "stones", "table", "stacks", "hung", "med", "ammo", "console", "terminal", "shop", "bottle", "statue", "crystal", "locker", "generator", "pallet", "bed", "rack", "cart", "coffin", "cocoon", "overturned", "vendor", "jars", "post", "forklift", "reel", "scanner", "desk", "injection", "sandbags", "dish", "anvil", "ingots", "organ", "candles", "minecart", "drill", "cage", "cauldron", "skulls", "pillar", "rider", "pew", "altar", "booth", "shelf", "tent", "pump", "rib", "throne", "stake", "recorder", "loudspeaker", "frozen", "stalagmite", "lamprack", "sled", "crusher", "conveyor", "bunks", "dryer", "bell", "font", "pulpit", "lectern", "monk", "robes", "ossuary", "penance", "barrier", "wire", "hedgehog", "bagwall", "bagpost", "stretcher", "mgun", "mortar", "ammostack", "maptable", "flagpole", "hammer", "rolls", "coalheap", "ladle", "moulds", "hooks", "grinder", "quench", "timeclock", "aprons", "growth", "harness", "names", "scales", "maw", "heart", "bonebench", "shackles"), 1024), "bonetree": 2048, "dispatcher": 2048, "operator": 2048, "station": 1024, "roof": 2048, "armytent": 2048, "towertop": 2048, "boulder": 2048, "wing": 1024, "engine": 1024, "rover": 2048, "mast": 1024, "hoist": 2048, "hellgate": 2048, "headframe": 2048, "rat": 256, "bolt": 256, "medkit_small": 512, "gurney": 1024, "barrel": 1024, "bench": 1024}  # of the paint; 512 for the rest
FLOOR = ("medkit", "medkit_small", "shells", "bullets", "armor", "armor_big", "cells", "fuel", "grenades", "rage", "shield", "double", "part")  # seen more from above
SIDEWAYS = {"box": 33.0, "forklift": 35.0, "minecart": 30.0, "ingots": 30.0, "reel": 60.0}
CANVAS = {"tape": (40, 32), "recorder": (72, 92), "loudspeaker": (80, 190), "medkit_small": (48, 36), "medkit": (54, 42), "shells": (48, 36), "bullets": (44, 38), "barrel": (52, 80), "gurney": (152, 84), "bench": (124, 140), "soldier_back": (120, 60), "doctor_back": (120, 60), "soldier_face": (120, 60), "doctor_face": (120, 60),
          "soldier_sits": (90, 84), "doctor_sits": (90, 84), "soldier_half": (110, 50), "soldier_headless": (120, 60), "gore_arm": (40, 24), "gore_leg": (50, 30), "gore_head": (34, 30), "gore_sleeve": (40, 24), "doctor_nailed": (128, 160), "body_bag": (130, 44), "doctor_dying": (90, 84), "soldier_dying": (90, 84),
          **{f"{who}_{how}": size for who in ("worker", "foreman", "guard", "medic", "hazmat", "welder") for how, size in (("sits", (104, 84)), ("lies", (124, 60)))},
          **{f"{who}_{how}": size for who in ("medic", "guard", "foreman") for how, size in (("headless", (124, 66)), ("limbless", (132, 60)))}, "medic_nailed": (132, 164), "guard_nailed": (132, 164),
          "armor": (60, 51), "armor_big": (60, 51), "cells": (30, 46), "fuel": (36, 45), "grenades": (48, 36), "charge": (24, 28), "key_red": (36, 48), "pass": (36, 48), "plan": (48, 32), "journal": (40, 48), "handle": (30, 56), "key_blue": (36, 48),
          "rage": (48, 46), "shield": (44, 44), "double": (46, 44), "part": (44, 46), "canister": (50, 86),
          "boulder": (270, 232), "stones": (156, 88), "wing": (236, 252), "engine": (270, 140), "rover": (320, 220), "bags": (150, 70), "sign": (110, 176), "radio": (140, 116), "searchlight": (110, 152), "mast": (160, 270), "helmets": (134, 164), "kitchen": (150, 158), "cross": (110, 116),
          "box": (78, 74), "tank": (68, 172), "tank_empty": (84, 172), "table": (136, 72), "microscope": (118, 124), "centrifuge": (88, 122), "fumehood": (128, 222), "fridge": (130, 158), "pen": (112, 124), "manipulator": (90, 150), "board": (138, 152), "decon": (108, 194), "bodycart": (158, 124), "stove": (150, 168), "sofa": (166, 76), "basin": (122, 166), "stacks": (124, 158), "chair": (76, 72), "brazier": (54, 72), "post": (56, 156), "hung": (52, 222), "med": (44, 104), "ammo": (44, 104), "bones": (60, 32), "console": (72, 100), "terminal": (72, 100), "shop": (72, 100),
          "bottle": (56, 96), "statue": (84, 162), "crystal": (90, 124), "locker": (88, 140), "generator": (92, 112), "pallet": (88, 98), "bed": (130, 124), "rack": (64, 148), "cart": (112, 90), "coffin": (144, 82),
          "cocoon": (84, 122), "overturned": (140, 76), "vendor": (72, 146), "jars": (80, 122), "extinguisher": (30, 50),
          "forklift": (170, 182), "reel": (110, 104), "scanner": (160, 160), "desk": (126, 112), "injection": (116, 92), "injector": (12, 32), "dispatcher": (90, 146), "operator": (90, 104), "station": (142, 124), "sandbags": (170, 80), "dish": (118, 156), "anvil": (90, 84), "ingots": (92, 62), "organ": (172, 226), "candles": (78, 132), "minecart": (112, 120), "drill": (112, 180), "cage": (84, 166), "cauldron": (96, 96), "skulls": (84, 66), "pillar": (92, 236), "hoist": (250, 280), "rider": (90, 146), "pew": (160, 96), "altar": (164, 116), "booth": (142, 214), "shelf": (124, 194), "tent": (190, 124), "pump": (150, 118), "footing": (66, 70), "hellgate": (620, 700), "rib": (150, 470), "throne": (250, 390), "stake": (90, 228), "headframe": (420, 760), "rat": (44, 24), "bolt": (72, 72), "fireball": (96, 96), "halo": (100, 100),
          "frozen": (100, 156), "stalagmite": (100, 164), "lamprack": (108, 160), "sled": (170, 84), "crusher": (160, 160), "conveyor": (172, 88), "bunks": (156, 148), "dryer": (144, 148), "bell": (152, 150), "font": (92, 96), "pulpit": (112, 184), "lectern": (96, 124), "monk": (84, 108), "robes": (150, 164), "ossuary": (160, 168), "penance": (128, 164),
          "names": (150, 190), "scales": (210, 194), "maw": (190, 76), "heart": (116, 150), "bonebench": (156, 96), "shackles": (84, 224), "bonetree": (190, 268), "hammer": (160, 256), "rolls": (222, 182), "coalheap": (170, 134), "ladle": (146, 146), "moulds": (156, 62), "hooks": (168, 178), "grinder": (88, 134), "quench": (176, 112), "timeclock": (110, 152), "aprons": (160, 188), "growth": (92, 224), "harness": (152, 192), "barrier": (330, 310), "wire": (172, 92), "hedgehog": (130, 100), "bagwall": (166, 96), "bagpost": (60, 194), "stretcher": (176, 136), "mgun": (124, 104), "mortar": (116, 98), "ammostack": (176, 96), "maptable": (136, 104),
          "soldier_kneels": (90, 96), "worker_kneels": (90, 96), "soldier_curled": (116, 84), "worker_curled": (116, 84), "soldier_crawls": (124, 60), "worker_hugs": (90, 88), "frozen_low": (110, 124),
          "wheel": (190, 190), "stretcher_bench": (110, 150), "feet_up": (110, 210), "offering": (110, 150), "worker_bows": (90, 70), "medic_bows": (90, 70), "soldier_bows": (90, 70),
          "soldier_horned": (120, 176), "soldier_walled": (120, 96), "medic_grown": (120, 170), "poured": (110, 180), "slag_floats": (120, 50), "slag_climbs": (100, 84),
          "dropped_rifle": (116, 44), "dropped_shotgun": (110, 44), "dropped_cases": (110, 40), "flagpole": (290, 410), "roof": (520, 236), "armytent": (270, 160), "towertop": (236, 480)}
ROUND = ("bolt", "fireball", "halo")  # their middle is at 0, not their feet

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


def make(name):
    if name in GUNS:
        with tempfile.TemporaryDirectory() as folder:
            said = blender("gunbake", name, "1024", folder, str(GUNS[name]))
            keep(folder, f"gun_{name}_3d")
            return said
    size, (w, h) = SIZE.get(name, 1024 if name.endswith(("_sits", "_lies", "_headless", "_limbless", "_nailed")) or name == "frozen_low" or name.endswith(("_hugs", "_curled", "_kneels")) or name.startswith(("soldier_", "doctor_", "body_")) else 512), CANVAS[name]
    low = name in FLOOR
    view = {"per": PER, "w": w, "h": h, "foot": h // 2 if name in ROUND else 3, "turned": SIDEWAYS.get(name, 18.0 if low else 0.0), "pitch": 16 if low else 8}
    with tempfile.TemporaryDirectory() as folder:
        said = blender("bake", name, str(size), folder, json.dumps(view))
        keep(folder, name)
        got = dict(np.load(f"{folder}/seen.npz"))
        both = [flat(got, i, w, h) for i in range(sum(q.startswith("C") for q in got))]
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
