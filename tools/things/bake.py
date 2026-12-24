"""Runs inside Blender for one thing: bake.py -- NAME SIZE OUTDIR. Models it (things.py), unwraps it, bakes its paint, where it
faces and what glows; then looks at it from the front for the picture that is shown far away."""
import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kit  # noqa: E402
import things  # noqa: E402

name, size, out, view = sys.argv[sys.argv.index("--") + 1:]
size, out, view = int(size), Path(out), json.loads(view)
bpy.ops.wm.read_factory_settings(use_empty=True)
s = bpy.context.scene
s.render.engine, s.cycles.samples, s.cycles.use_denoising = "CYCLES", 24, False
s.render.threads_mode, s.render.threads = "FIXED", 4
s.view_settings.view_transform = "Standard"

frames = []
for i, (build, *words) in enumerate(things.THINGS[name]):
    k = kit.Kit()
    build(k, *words)
    frames.append(k.joined(f"f{i}"))
    frames[-1].location.x = i * 10.0
bpy.ops.object.select_all(action="DESELECT")
for o in frames:
    o.select_set(True)
    if not o.data.uv_layers:
        o.data.uv_layers.new()
bpy.context.view_layer.objects.active = frames[0]
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=2.0 / size, scale_to_bounds=False)
bpy.ops.object.mode_set(mode="OBJECT")


def baked(which, how):
    img = bpy.data.images.new(which, size, size, alpha=False, float_buffer=True)
    img.colorspace_settings.name = "Non-Color"
    for m in {q for o in frames for q in o.data.materials}:
        t = m.node_tree
        ends = next(n for n in t.nodes if n.type == "OUTPUT_MATERIAL")
        t.links.new(t.nodes[which].outputs[0], ends.inputs[0])
        n = t.nodes.new("ShaderNodeTexImage")
        n.image = img
        t.nodes.active = n
    bpy.ops.object.bake(type=how, margin=6, use_clear=True)
    a = np.empty(size * size * 4, "float32")
    img.pixels.foreach_get(a)
    return a.reshape(size, size, 4)[::-1, :, :3], img


colour, paint = baked("paint", "EMIT")
shine, _ = baked("shine", "EMIT")
faces, _ = baked("plain", "NORMAL")
np.savez(out / "baked.npz", colour=colour, shine=shine[..., 0], faces=faces)

# far away: the picture
scale, per = 6, view["per"]
w, h = view["w"], view["h"]
s.render.film_transparent, s.cycles.samples, s.cycles.pixel_filter_type, s.cycles.filter_width = True, 1, "BLACKMAN_HARRIS", 0.01
s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = w * scale, h * scale, 100
layer = s.view_layers[0]
layer.use_pass_normal = layer.use_pass_emit = True
for m in {q for o in frames for q in o.data.materials}:
    t = m.node_tree
    n = t.nodes.new("ShaderNodeTexImage")
    n.image, n.interpolation = paint, "Closest"
    glow = t.nodes["shine"].inputs[0].default_value[0]
    e = t.nodes.new("ShaderNodeEmission")
    t.links.new(n.outputs[0], e.inputs[0])
    t.links.new(e.outputs[0], next(q for q in t.nodes if q.type == "OUTPUT_MATERIAL").inputs[0])
    m.pass_index = 1 + int(glow > 0.5)
layer.use_pass_material_index = True
cam = bpy.data.objects.new("eye", bpy.data.cameras.new("eye"))
s.collection.objects.link(cam)
s.camera, cam.data.type, cam.data.sensor_fit = cam, "ORTHO", "HORIZONTAL"
cam.data.ortho_scale = w / per
s.use_nodes = True
t = s.node_tree
t.nodes.clear()
layers, files = t.nodes.new("CompositorNodeRLayers"), t.nodes.new("CompositorNodeOutputFile")
files.base_path = str(out)
files.format.file_format, files.format.color_depth, files.format.color_mode = "OPEN_EXR", "32", "RGBA"
files.file_slots.clear()
for slot, socket in (("C", "Emit"), ("N", "Normal"), ("A", "Alpha"), ("I", "IndexMA")):
    files.file_slots.new(slot)
    t.links.new(layers.outputs[socket], files.inputs[slot])
turned, pitch = math.radians(view["turned"]), math.radians(view["pitch"])
rot = Matrix.Rotation(-turned, 4, "Y") @ Matrix.Rotation(-pitch, 4, "X")
got = {}
for i in range(len(frames)):
    mid = rot @ Matrix.Translation((0, (h / 2 - view["foot"]) / per, 20.0))
    cam.matrix_world = Matrix.Translation((i * 10.0, 0, 0)) @ mid
    for q, o in enumerate(frames):
        o.hide_render = q != i
    s.frame_set(i)
    bpy.ops.render.render()
    for slot in "CNAI":
        img = bpy.data.images.load(str(out / f"{slot}{i:04d}.exr"))
        img.colorspace_settings.name = "Non-Color"
        a = np.empty(len(img.pixels), "float32")
        img.pixels.foreach_get(a)
        got[f"{slot}{i}"] = a.reshape(h * scale, w * scale, 4)[::-1]
np.savez(out / "seen.npz", rot=np.array(rot.to_3x3()), **got)

for o in frames:
    o.location.x, o.hide_render = 0.0, False
    o.data.materials.clear()
    o.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(out / "model.glb"), export_format="GLB", use_selection=True, export_yup=False, export_tangents=True, export_materials="NONE", export_animations=False)
print("thing:", name, [len(o.data.polygons) for o in frames], "faces", [tuple(round(q, 2) for q in o.dimensions) for o in frames])
