"""The heart of the vision after the injection (scripts/world/vision.gd):
blender -b --factory-startup --python-exit-code 1 --python tools/scenes/heart.py -- assets/scenes/heart.glb
Three meshes: heart (hewn in flat faces), veins (dark cords on it), and its seen side is +z; about 3 units high."""
import math
import sys

import bpy
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree

out = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.read_factory_settings(use_empty=True)
P = lambda x, y, z: V((x, -z, y))  # noqa: E731  written as the game has it: y up, z to the eye


def ball(where, size, turn=0.0):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=20, location=P(*where), rotation=(0, turn, 0))
    o = bpy.context.object
    o.scale = (size[0], size[2], size[1])
    return o


def pipe(points, wide):
    """Through the points, as wide as `wide` at each; open and hollow at its end."""
    c = bpy.data.curves.new("pipe", "CURVE")
    c.dimensions, c.bevel_depth, c.bevel_resolution, c.use_fill_caps = "3D", 1.0, 5, True
    s = c.splines.new("NURBS")
    s.points.add(len(points) - 1)
    for p, q, r in zip(s.points, points, wide):
        p.co, p.radius = (*P(*q), 1), r
    s.use_endpoint_u, s.order_u, s.resolution_u = True, 3, 10
    o = bpy.data.objects.new("pipe", c)
    bpy.context.collection.objects.link(o)
    return o


def one(parts):
    bpy.ops.object.select_all(action="DESELECT")
    for o in parts:
        o.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.convert(target="MESH")
    bpy.ops.object.join()
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    return bpy.context.object


def apply(o, kind, **how):
    m = o.modifiers.new(kind, kind)
    for k, v in how.items():
        setattr(m, k, v)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.modifier_apply(modifier=m.name)


VESSELS = [  # the great ones; the first is where the cyrite comes in
    ([(-0.45, 0.35, 0.0), (-0.62, 0.95, 0.02), (-0.98, 1.45, 0.1), (-1.55, 1.85, 0.2)], (0.3, 0.27, 0.25, 0.25)),
    ([(-0.05, 0.3, 0.05), (-0.12, 1.0, 0.1), (0.1, 1.5, 0.0), (0.55, 1.5, -0.25), (0.72, 1.0, -0.5), (0.72, 0.2, -0.6)], (0.36, 0.34, 0.33, 0.31, 0.29, 0.25)),
    ([(0.0, 1.35, 0.0), (-0.12, 1.75, 0.0), (-0.16, 2.25, 0.02)], (0.16, 0.14, 0.13)),
    ([(0.24, 1.4, -0.08), (0.3, 1.8, -0.1), (0.42, 2.2, -0.12)], (0.14, 0.12, 0.11)),
    ([(0.25, 0.35, 0.4), (0.18, 0.85, 0.42), (0.5, 1.12, 0.28), (1.25, 1.22, 0.1)], (0.3, 0.28, 0.25, 0.22)),
    ([(0.6, 0.3, -0.2), (1.05, 0.5, -0.2), (1.7, 0.36, -0.15)], (0.2, 0.15, 0.13)),
    ([(-0.6, 0.1, -0.2), (-1.1, 0.12, -0.3), (-1.6, -0.05, -0.3)], (0.2, 0.15, 0.13)),
]
body = [
    ball((0.12, -0.35, 0.0), (0.92, 1.12, 0.78), 0.32), ball((0.42, -1.0, 0.1), (0.56, 0.72, 0.52), 0.42), ball((-0.38, -0.12, 0.18), (0.72, 0.82, 0.66), 0.2),
    ball((-0.55, 0.38, -0.05), (0.46, 0.42, 0.46)), ball((0.55, 0.36, -0.12), (0.46, 0.36, 0.44)),
] + [pipe(p, w) for p, w in VESSELS]
heart = one(body)
heart.name = "heart"
apply(heart, "REMESH", mode="VOXEL", voxel_size=0.045)
apply(heart, "SMOOTH", factor=0.5, iterations=7)
holes = []
for p, w in VESSELS[:1] + VESSELS[2:4] + VESSELS[4:]:  # cut off, one looks into them
    a, b = V(p[-2]), V(p[-1])
    d = (b - a).normalized()
    holes.append(pipe([b - d * 0.45, b - d * 0.1, b + d * 0.4], (w[-1] * 0.5, w[-1] * 0.72, w[-1] * 0.74)))
cutter = one(holes)
apply(heart, "BOOLEAN", object=cutter, operation="DIFFERENCE", solver="EXACT")
bpy.data.objects.remove(cutter)
smooth = heart.copy()
smooth.data = heart.data.copy()
apply(heart, "DECIMATE", ratio=min(1.0, 1500 / len(heart.data.polygons)))
apply(heart, "TRIANGULATE")

# the cords: drawn on the seen side, laid on the hewn faces
CORDS = [
    ([(0.05, 0.55), (0.12, 0.2), (0.02, -0.15), (0.2, -0.5), (0.22, -0.9), (0.42, -1.3), (0.5, -1.62)], 0.05),
    ([(0.02, -0.15), (-0.25, -0.3), (-0.38, -0.62), (-0.28, -0.9)], 0.034), ([(0.2, -0.5), (0.48, -0.55), (0.62, -0.82), (0.82, -0.95)], 0.034),
    ([(0.22, -0.9), (0.02, -1.05), (-0.02, -1.25)], 0.028), ([(0.12, 0.2), (0.42, 0.05), (0.68, -0.12), (0.82, -0.4)], 0.036),
    ([(-0.38, -0.62), (-0.58, -0.6), (-0.72, -0.4)], 0.024), ([(-0.5, 0.45), (-0.72, 0.1), (-0.85, -0.2)], 0.034), ([(0.62, -0.82), (0.6, -1.1)], 0.022),
]
tree = BVHTree.FromPolygons([v.co.copy() for v in heart.data.vertices], [tuple(p.vertices) for p in heart.data.polygons])
cords = []
for line, wide in CORDS:
    laid = []
    for (ax, ay), (bx, by) in zip(line, line[1:]):
        for i in range(6):
            u = i / 6
            hit = tree.ray_cast(P(ax + (bx - ax) * u, ay + (by - ay) * u, 4), P(0, 0, -1))[0]
            if hit:
                laid.append((hit.x, hit.z, -hit.y))
    if len(laid) > 3:
        cords.append(pipe(laid, [wide * (1.0 - 0.55 * i / len(laid)) for i in range(len(laid))]))
veins = one(cords)
veins.name = "veins"
apply(veins, "DECIMATE", ratio=0.3)
bpy.data.objects.remove(smooth)
for o in (heart, veins):
    o.data.materials.clear()
    for p in o.data.polygons:
        p.use_smooth = o is veins
    print(o.name, len(o.data.polygons), [round(v, 2) for v in o.dimensions])
bpy.ops.object.select_all(action="SELECT")
bpy.ops.export_scene.gltf(filepath=out, export_materials="NONE", export_texcoords=False)
