"""The part of sculpt.py that runs inside Blender. Figures have y up and look along +z; Blender has z up and they look along -y."""
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix

stage, work, *more = sys.argv[sys.argv.index("--") + 1:]
work = Path(work)
TURN = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float)  # ours -> Blender's
FPS = 30


def clean():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps = FPS


def mesh():
    import openvdb
    d = np.load(work / "grid.npz")
    g = openvdb.FloatGrid(0.03)
    g.copyFromArray(d["field"])
    points, quads = g.convertToQuads(isovalue=0.0)
    points = (points * float(d["fine"]) + d["lo"]) @ TURN.T
    clean()
    m = bpy.data.meshes.new("body")
    m.from_pydata(points.tolist(), [], quads[:, ::-1].tolist())
    o = bpy.data.objects.new("body", m)
    bpy.context.collection.objects.link(o)
    bpy.context.view_layer.objects.active = o
    o.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.normals_make_consistent(inside=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    print("body: from the clay", len(m.polygons), "quads")
    k = o.modifiers.new("fewer", "DECIMATE")
    k.ratio = float(more[0]) / (2 * len(m.polygons))
    k.use_collapse_triangulate = True
    bpy.ops.object.modifier_apply(modifier="fewer")
    m = o.data
    bpy.ops.object.mode_set(mode="EDIT")  # crumbs that lost their body
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.delete_loose()
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=1.25, island_margin=0.004, area_weight=0.3, scale_to_bounds=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    m.shade_smooth()
    m.calc_tangents()
    n = len(m.polygons)
    get = lambda a, what, size: np.array([x for q in a for x in getattr(q, what)]).reshape(-1, size)  # noqa: E731
    np.savez(work / "mesh.npz", co=get(m.vertices, "co", 3) @ TURN, tri=get(m.polygons, "vertices", 3).astype(int),
             uv=np.array([tuple(q.uv) for q in m.uv_layers.active.data]).reshape(n, 3, 2), n=(get(m.loops, "normal", 3) @ TURN).reshape(n, 3, 3),
             t=(get(m.loops, "tangent", 3) @ TURN).reshape(n, 3, 3), sign=np.array([m.loops[3 * i].bitangent_sign for i in range(n)]))
    m.free_tangents()
    print("body: faces", n, "corners", len(m.vertices))
    bpy.ops.wm.save_as_mainfile(filepath=str(work / "mesh.blend"))


def rig():
    glb, blend, skin = more
    bpy.ops.wm.open_mainfile(filepath=str(work / "mesh.blend"))
    bpy.context.scene.render.fps = FPS
    d = np.load(work / "rig.npz")
    names, up = [str(n) for n in d["names"]], [str(n) for n in d["up"]]
    o = bpy.data.objects["body"]
    a = bpy.data.objects.new("rig", bpy.data.armatures.new("rig"))
    bpy.context.collection.objects.link(a)
    bpy.context.view_layer.objects.active = a
    bpy.ops.object.mode_set(mode="EDIT")
    for n, u, ends in zip(names, up, d["ends"]):
        e = a.data.edit_bones.new(n)
        e.head, e.tail = (TURN @ ends[0]).tolist(), (TURN @ ends[1]).tolist()
        if u:
            e.parent = a.data.edit_bones[u]
    bpy.ops.object.mode_set(mode="POSE")
    for k, n in enumerate(names):
        g = o.vertex_groups.new(name=n)
        for i in np.flatnonzero(d["weights"][:, k]):
            g.add([int(i)], float(d["weights"][i, k]), "REPLACE")
    cut = o.data.uv_layers.new(name="cut")  # how far above the cut
    side = d["side"]
    for loop, q in zip(o.data.loops, cut.data):
        q.uv = (float(side[loop.vertex_index]), 0.0)
    o.parent = a
    o.modifiers.new("rig", "ARMATURE").object = a
    mat = bpy.data.materials.new("skin")
    mat.use_nodes = True
    t = mat.node_tree.nodes.new("ShaderNodeTexImage")
    t.image, t.interpolation = bpy.data.images.load(skin), "Closest"
    t.image.pack()
    mat.node_tree.links.new(t.outputs[0], mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
    o.data.materials.append(mat)
    big = np.eye(4)
    big[:3, :3] = TURN
    a.animation_data_create()
    rest = {n: a.data.bones[n].matrix_local.copy() for n in names}
    for title in [k[5:] for k in d.files if k.startswith("move_")]:
        act = bpy.data.actions.new(title)
        act.use_fake_user = True
        a.animation_data.action = act
        last = {}
        for when, bones in zip(d["time_" + title], d["move_" + title]):
            now = {n: Matrix((big @ q @ big.T).tolist()) @ rest[n] for n, q in zip(names, bones)}
            for n, u in zip(names, up):
                b = a.pose.bones[n]
                b.rotation_mode = "QUATERNION"
                own = rest[n].inverted() @ now[n] if not u else (rest[u].inverted() @ rest[n]).inverted() @ (now[u].inverted() @ now[n])
                loc, turned, size = own.decompose()
                if n in last and last[n].dot(turned) < 0:
                    turned.negate()
                last[n] = turned
                b.location, b.rotation_quaternion, b.scale = loc, turned, size
                b.keyframe_insert("location", frame=when * FPS)
                b.keyframe_insert("rotation_quaternion", frame=when * FPS)
                b.keyframe_insert("scale", frame=when * FPS)
        a.animation_data.action = None
        track = a.animation_data.nla_tracks.new()
        track.name = title
        track.strips.new(title, 0, act)
        track.mute = True
    bpy.ops.object.mode_set(mode="OBJECT")
    for b in a.pose.bones:
        b.matrix_basis.identity()
    bpy.ops.export_scene.gltf(filepath=glb, export_format="GLB", export_animation_mode="NLA_TRACKS", export_tangents=True, export_materials="NONE",
                              export_force_sampling=True, export_optimize_animation_size=True, export_def_bones=False)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=blend, compress=True)
    print("body: movements", len(bpy.data.actions), "size", Path(glb).stat().st_size)


{"mesh": mesh, "rig": rig}[stage]()
