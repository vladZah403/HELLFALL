"""Runs inside Blender: gunbake.py -- NAME SIZE OUTDIR LEVELS. A weapon of tools/blender for the workshop, where it is turned round:
its shapes as they are, their bevels, wear and dirt baked into the paint. One mesh fN for every level (0 plain, 1.. modified)."""
import json
import math
import runpy
import sys
from pathlib import Path

import bpy

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import kit  # noqa: E402  (it puts tools/blender on the path)
import shapes  # noqa: E402
from bakery import bake, export, settle, unwrap  # noqa: E402

name, size, out, levels = sys.argv[sys.argv.index("--") + 1:]
size, out = int(size), Path(out)
kit.FINE = 0.16
LIT = 1.9  # the pictures for the hand are lit brighter than a thing in a room


def surface(title, base, rough, metal, more=""):
    seen = "".join(f"{min(255, round(255 * min(1.0, v * LIT) ** 0.9)):02x}" for v in base)
    bare = "".join(f"{min(255, round(255 * min(1.0, v * LIT * 1.5 + 0.12) ** 0.9)):02x}" for v in base)
    if metal == 2:
        return kit.material(title, "".join(f"{round(255 * v):02x}" for v in base), "ffffff", 0, 0, "glow")
    return kit.material(title, seen, bare, 0.75 if metal else 0.4, 0.45)


shapes.material = surface
shapes.WHOLE = True
plain_add = shapes.Gun.add
shapes.Gun.add = lambda self, bm, mat, bevel=0, steps=1, cuts=(): plain_add(self, bm, mat, 0, 1, cuts)
frames = []


def catch(jobs, *_view):
    """Instead of taking pictures: the parts as one mesh."""
    jobs[0]()
    k = kit.Kit()
    k.parts = [o for o in bpy.data.objects if o.type == "MESH" and o not in frames and not o.hide_render]
    frames.append(k.joined(f"f{len(frames)}"))


shapes.shoot = catch
old = bpy.data.objects.remove
settle()
for level in range(int(levels)):
    job = {"level": level, "w": 1, "h": 1, "scale": 1, "focal": 1, "left": 0, "top": 0, "aim": [], "at": [], "out": str(out),
           "frames": [{"slide": 0, "matrix": [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]]}]}
    (out / "job.json").write_text(json.dumps(job))
    sys.argv = ["blender", "--", str(out / "job.json")]
    kept = [(o.name, o.data) for o in frames]  # the scripts empty the scene before they build
    for o in frames:
        o.data.use_fake_user = True
    was, frames[:] = list(frames), []
    runpy.run_path(str(HERE.parent / f"blender/{name}.py"), run_name="__main__")
    new = frames[0]
    frames[:] = []
    for title, mesh in kept:
        o = bpy.data.objects.new(title, mesh)
        bpy.context.scene.collection.objects.link(o)
        frames.append(o)
    new.name = f"f{level}"
    frames.append(new)
for i, o in enumerate(frames):
    o.name = f"f{i}"
    o.location.x = i * 10.0
unwrap(frames, size)
bake(frames, size, out)
export(frames, out / "model.glb")
print("thing:", name, [len(o.data.polygons) for o in frames], "faces", [tuple(round(q, 2) for q in o.dimensions) for o in frames])
