"""The part of lurker.py that runs inside Blender: takes the bought-in figure apart. Out: its corners in our axes (y up, looks along +z)
with the few bones that matter, and where these are in every frame of its long film of movements."""
import re
import sys

import bpy
import numpy as np
from mathutils import Matrix

src, work, faces, size = sys.argv[sys.argv.index("--") + 1:]
TURN = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float)
BIG = np.eye(4)
BIG[:3, :3] = TURN
KEEP = re.compile(r"Bip001_(Pelvis|Spine\d?|Neck|Head)_|Bip001_[LR]_(Clavicle|UpperArm|Forearm|Hand|Finger\d1?|Thigh|Calf|Foot|Toe\d)_|Ab_[LR]_(Tentacle\d|Finger5)_\d+$")

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
sc = bpy.context.scene
arm = next(o for o in sc.objects if o.type == "ARMATURE")
o = next(q for q in sc.objects if q.type == "MESH" and len(q.data.polygons) > 5000)
own = {b.name: b for b in arm.data.bones}
kept = [n for n in own if KEEP.match(n) and not n.endswith("Compensation")]


def home(name):
    b = own.get(name)
    while b and b.name not in kept:
        b = b.parent
    return b.name if b else kept[0]


# the thin cards of fur go: their picture is mostly holes
image = next(n.image for n in o.data.materials[0].node_tree.nodes if n.type == "TEX_IMAGE" and n.image.depth == 32)
w, h = image.size
alpha = np.array(image.pixels[:], "float32").reshape(h, w, 4)[..., 3]
uv = o.data.uv_layers.active.data
thin = []
for p in o.data.polygons:
    at = np.mean([tuple(uv[k].uv) for k in p.loop_indices], axis=0) % 1.0
    thin.append(alpha[int(at[1] * (h - 1)), int(at[0] * (w - 1))] < 0.4)
print("body: thin faces", sum(thin), "of", len(thin))
bpy.context.view_layer.objects.active = o
for q in sc.objects:
    q.select_set(q == o)
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_mode(type="FACE")
bpy.ops.mesh.select_all(action="DESELECT")
bpy.ops.object.mode_set(mode="OBJECT")
for p, t in zip(o.data.polygons, thin):
    p.select = bool(t)
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.delete(type="FACE")
bpy.ops.object.mode_set(mode="OBJECT")

# so do the hairs: loose bits of a few faces
up = list(range(len(o.data.vertices)))


def top(k):
    while up[k] != k:
        up[k] = up[up[k]]
        k = up[k]
    return k


for e in o.data.edges:
    up[top(e.vertices[0])] = top(e.vertices[1])
isle = [top(p.vertices[0]) for p in o.data.polygons]
count = {k: isle.count(k) for k in set(isle)}
print("body: loose parts", sorted(count.values()))
for p, k in zip(o.data.polygons, isle):
    p.select = count[k] < 150
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.delete(type="FACE")
bpy.ops.object.mode_set(mode="OBJECT")
for m in list(o.modifiers):
    if m.type == "ARMATURE":
        m.show_viewport = m.show_render = False
k = o.modifiers.new("fewer", "DECIMATE")
k.ratio = float(faces) / len(o.data.polygons)
k.use_collapse_triangulate = True
bpy.ops.object.modifier_move_to_index(modifier="fewer", index=0)
bpy.ops.object.modifier_apply(modifier="fewer")
for layer in list(o.data.uv_layers)[1:]:
    o.data.uv_layers.remove(layer)

names = {g.index: home(g.name) for g in o.vertex_groups}
world = np.array(o.matrix_world)
co = np.array([v.co for v in o.data.vertices])
co = (co @ world[:3, :3].T + world[:3, 3]) @ TURN
weights = np.zeros((len(co), len(kept)))
for v in o.data.vertices:
    for g in v.groups:
        weights[v.index, kept.index(names[g.group])] += g.weight
# claws as thick as those of the others
normal = np.array([v.normal for v in o.data.vertices]) @ world[:3, :3].T @ TURN
normal /= np.maximum(np.linalg.norm(normal, axis=1), 1e-9)[:, None]
claw = weights[:, ["Finger" in n for n in kept]].sum(1)
co += normal * (0.013 * claw)[:, None]
back = np.linalg.inv(world[:3, :3])
for v, q in zip(o.data.vertices, (co @ TURN.T - world[:3, 3]) @ back.T):
    v.co = q
low = np.sort(weights, 1)[:, -4][:, None]
weights[weights < low] = 0
weights /= np.maximum(weights.sum(1), 1e-9)[:, None]

aw = np.array(arm.matrix_world)
rest = {n: np.linalg.inv(np.array(own[n].matrix_local)) for n in kept}
heads = np.array([(aw @ np.append(np.array(own[n].head_local), 1))[:3] for n in kept]) @ TURN
frames = []
for f in range(0, 720):
    sc.frame_set(f)
    frames.append([BIG.T @ aw @ np.array(arm.pose.bones[n].matrix) @ rest[n] @ np.linalg.inv(aw) @ BIG for n in kept])

# a clean mesh under a new name, as the rig stage of body.py wants it
m = o.data.copy()
m.transform(o.matrix_world)
m.materials.clear()
new = bpy.data.objects.new("body", m)
for q in list(bpy.data.objects):
    if q is not new:
        bpy.data.objects.remove(q)
bpy.context.collection.objects.link(new)
for g in list(new.vertex_groups):
    new.vertex_groups.remove(g)
for a in list(bpy.data.actions):
    bpy.data.actions.remove(a)
for a in list(bpy.data.armatures):
    bpy.data.armatures.remove(a)
for f in m.polygons:
    f.use_smooth = True
m.calc_loop_triangles()
tris = np.array([t.vertices for t in m.loop_triangles])
layer = m.uv_layers.active.data
np.savez(work + "/mesh.npz", co=co, tri=tris, uv=np.array([[tuple(layer[k].uv) for k in t.loops] for t in m.loop_triangles]))
np.savez(work + "/film.npz", frames=np.array(frames), names=np.array(kept), heads=heads, weights=weights)
m.transform(Matrix.Scale(float(size), 4))  # the files above keep the size it was made in
bpy.ops.wm.save_as_mainfile(filepath=work + "/mesh.blend")
print("body: faces", len(tris), "corners", len(co), "bones", len(kept), "height", co[:, 1].min(), co[:, 1].max())
