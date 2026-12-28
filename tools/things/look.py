"""Runs inside Blender: how a model looks before it is baked: look.py -- OUT.png DEGREES[,DEGREES] MODULE.FUNCTION [WORD ...] [+ MODULE.FUNCTION ...]
One column for each model, one row for each side it is seen from; the paint is the one that will be baked."""
import importlib
import math
import os
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kit  # noqa: E402
from bakery import materials, settle  # noqa: E402

out, turns, *rest = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
s = settle()
all_, wide, tall = [], 2.0 if "standing" not in " ".join(rest) else 1.15, 1.95
models = [m.split() for m in " ".join(rest).split(" + ")]
turns = [float(t) for t in turns.split(",")]
if wide == 2.0:
    tall = 1.95
low = 0.06
if os.environ.get("LOOK"):  # for large ones: LOOK=wide,tall,how far below the floor
    wide, tall, low = (float(q) for q in os.environ["LOOK"].split(","))
for row, turn in enumerate(turns):
    for col, (what, *words) in enumerate(models):
        module, name = what.split(".")
        k = kit.Kit()
        getattr(importlib.import_module(module), name)(k, *(w != "broken" and w for w in words))
        o = k.joined(f"m{row}_{col}")
        o.data.transform(Matrix.Rotation(math.radians(turn), 4, "Y"))
        o.location = Vector((col * wide, -row * tall, -row * 6.0))
        all_.append(o)
for m in materials(all_):
    t = m.node_tree
    t.links.new(t.nodes["paint"].outputs[0], next(q for q in t.nodes if q.type == "OUTPUT_MATERIAL").inputs[0])
cam = bpy.data.objects.new("eye", bpy.data.cameras.new("eye"))
s.collection.objects.link(cam)
s.camera, cam.data.type = cam, "ORTHO"
w, h = wide * len(models), tall * len(turns)
cam.data.ortho_scale = max(w, h)
pitch = math.radians(8)
mid = Vector(((len(models) - 1) * wide / 2, tall / 2 - low - (len(turns) - 1) * tall / 2, 0))
cam.matrix_world = Matrix.Translation(mid) @ Matrix.Translation((0, 0, 40.0))
cam.data.clip_end = 200
s.cycles.samples = 12
s.render.resolution_x, s.render.resolution_y = int(330 * w * min(1, 2 / wide)), int(330 * h * min(1, 2 / wide))
s.render.resolution_percentage = 100
s.render.film_transparent = True
s.view_settings.view_transform = "Standard"
s.render.image_settings.file_format = "PNG"
s.render.filepath = out
bpy.ops.render.render(write_still=True)
