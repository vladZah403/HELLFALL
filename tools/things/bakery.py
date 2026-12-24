"""Runs inside Blender: what bake.py and gunbake.py share, from unwrapping to the file for the game."""
import math

import bpy
import numpy as np


def settle():
    s = bpy.context.scene
    s.render.engine, s.cycles.samples, s.cycles.use_denoising = "CYCLES", 24, False
    s.render.threads_mode, s.render.threads = "FIXED", 4
    s.view_settings.view_transform = "Standard"
    return s


def only(frames):
    bpy.ops.object.select_all(action="DESELECT")
    for o in frames:
        o.select_set(True)
    bpy.context.view_layer.objects.active = frames[0]


def unwrap(frames, size):
    for o in frames:
        while o.data.uv_layers:
            o.data.uv_layers.remove(o.data.uv_layers[0])
        o.data.uv_layers.new(name="uv")
    only(frames)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=2.0 / size, scale_to_bounds=False)
    bpy.ops.object.mode_set(mode="OBJECT")


def materials(frames):
    return {q for o in frames for q in o.data.materials}


def bake(frames, size, out):
    """baked.npz: colour, shine, faces. Returns the picture of the paint."""
    done = {}
    for which, how in (("paint", "EMIT"), ("shine", "EMIT"), ("plain", "NORMAL")):
        img = bpy.data.images.new(which, size, size, alpha=False, float_buffer=True)
        img.colorspace_settings.name = "Non-Color"
        for m in materials(frames):
            t = m.node_tree
            ends = next(n for n in t.nodes if n.type == "OUTPUT_MATERIAL")
            t.links.new(t.nodes[which].outputs[0], ends.inputs[0])
            n = t.nodes.new("ShaderNodeTexImage")
            n.image = img
            t.nodes.active = n
        only(frames)
        bpy.ops.object.bake(type=how, margin=6, use_clear=True)
        a = np.empty(size * size * 4, "float32")
        img.pixels.foreach_get(a)
        done[which] = a.reshape(size, size, 4)[::-1, :, :3], img
    np.savez(out / "baked.npz", colour=done["paint"][0], shine=done["shine"][0][..., 0], faces=done["plain"][0])
    return done["paint"][1]


def export(frames, path):
    for o in frames:
        o.location.x, o.hide_render = 0.0, False
        o.data.materials.clear()
    only(frames)
    bpy.ops.export_scene.gltf(filepath=str(path), export_format="GLB", use_selection=True, export_yup=False, export_tangents=True, export_materials="NONE", export_animations=False)
