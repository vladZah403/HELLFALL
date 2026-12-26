"""Hard-edged building blocks for Blender: every part is a polygon mesh with flat faces and a narrow bevel.
Coordinates are those of the game: metres, -z ahead, +y up, +x to the right."""

import math
import os

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector


def material(name, base, rough, metal, kind=""):
    """Plain surface numbers written into passes (C colour, S rough / metal / number of the material); the game lights it.
    `kind`: "wood" long fibres, "steel" fine brushing, "rubber" a dull grain. No relief: a flat face stays flat."""
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.pass_index = len(bpy.data.materials)
    t = m.node_tree
    t.nodes.clear()
    new = t.nodes.new
    out, plain = new("ShaderNodeOutputMaterial"), new("ShaderNodeBsdfDiffuse")
    t.links.new(plain.outputs[0], out.inputs[0])
    where, stretch, noise = new("ShaderNodeTexCoord"), new("ShaderNodeMapping"), new("ShaderNodeTexNoise")
    size, scale, much = {"wood": ((1, 1, 0.04), 380, 0.55), "steel": ((1, 1, 0.03), 900, 0.16), "rubber": ((1, 1, 1), 900, 0.25)}.get(kind, ((1, 1, 1), 300, 0.05))
    stretch.inputs["Scale"].default_value = size
    noise.inputs["Scale"].default_value, noise.inputs["Detail"].default_value = scale, 3.0
    t.links.new(where.outputs["Object"], stretch.inputs[0])
    t.links.new(stretch.outputs[0], noise.inputs["Vector"])
    ramp = new("ShaderNodeMapRange")
    ramp.inputs["From Min"].default_value, ramp.inputs["From Max"].default_value = 0.3, 0.7
    ramp.inputs["To Min"].default_value, ramp.inputs["To Max"].default_value = 1 - much * 0.6, 1 + much * 0.6
    t.links.new(noise.outputs[0], ramp.inputs[0])
    tint = new("ShaderNodeVectorMath")
    tint.operation = "SCALE"
    tint.inputs[0].default_value = base
    t.links.new(ramp.outputs[0], tint.inputs["Scale"])
    colour, numbers, pack = new("ShaderNodeOutputAOV"), new("ShaderNodeOutputAOV"), new("ShaderNodeCombineXYZ")
    colour.aov_name, numbers.aov_name = "C", "S"
    t.links.new(tint.outputs[0], colour.inputs[0])
    pack.inputs[0].default_value, pack.inputs[1].default_value, pack.inputs[2].default_value = rough, metal, m.pass_index
    t.links.new(pack.outputs[0], numbers.inputs[0])
    return m


class Gun:
    """Collects the parts of one weapon."""

    def __init__(self, stuff):
        self.stuff, self.parts = stuff, []

    def add(self, bm, mat, bevel=0.0006, steps=2, cuts=()):
        """A mesh becomes a part; `cuts`: other parts (not drawn) that are taken away from it."""
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        mesh = bpy.data.meshes.new(mat)
        bm.to_mesh(mesh)
        bm.free()
        o = bpy.data.objects.new(mat, mesh)
        bpy.context.scene.collection.objects.link(o)
        mesh.materials.append(material(mat, *self.stuff[mat]))
        for cut in cuts:
            b = o.modifiers.new("cut", "BOOLEAN")
            b.operation, b.object, b.solver = "DIFFERENCE", cut, "EXACT"
            cut.hide_render = True
        if bevel:
            b = o.modifiers.new("bevel", "BEVEL")
            b.width, b.segments, b.limit_method, b.angle_limit = bevel, steps, "ANGLE", math.radians(28)
            b.use_clamp_overlap, b.harden_normals = True, True
        for p in mesh.polygons:
            p.use_smooth = True
        mesh.set_sharp_from_angle(angle=math.radians(28))
        self.parts.append(o)
        return o

    def loft(self, rings, mat, bevel=0.0006, **more):
        """`rings`: lists of as many points each, one after the other; closed at both ends."""
        bm = bmesh.new()
        rows = [[bm.verts.new(p) for p in ring] for ring in rings]
        n = len(rows[0])
        for a, b in zip(rows, rows[1:]):
            for i in range(n):
                bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
        bm.faces.new(rows[0])
        bm.faces.new(rows[-1])
        return self.add(bm, mat, bevel, **more)

    def bar(self, outline, z0, z1, mat, bevel=0.0006, **more):
        """An outline in x, y drawn along the barrel."""
        return self.loft([[(x, y, z) for x, y in outline] for z in (z0, z1)], mat, bevel, **more)

    def box(self, at, half, mat, bevel=0.0006, turned=(0, 0, 0), **more):
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=2.0)
        turn = Matrix.Rotation(math.radians(turned[2]), 4, "Z") @ Matrix.Rotation(math.radians(turned[1]), 4, "Y") @ Matrix.Rotation(math.radians(turned[0]), 4, "X")
        bm.transform(Matrix.Translation(at) @ turn @ Matrix.Diagonal((*half, 1)))
        return self.add(bm, mat, bevel, **more)

    def lathe(self, at, profile, mat, bevel=0.0004, n=40, axis="z", **more):
        """`profile`: (along, radius) from end to end, turned round an axis; a radius of 0 closes it, otherwise it is a ring."""
        bm = bmesh.new()
        rows = []
        for z, r in profile:
            ring = []
            for i in range(n):
                a = 2 * math.pi * (i + 0.5) / n
                x, y = math.cos(a) * r, math.sin(a) * r
                ring.append(bm.verts.new(Vector(at) + Vector({"z": (x, y, z), "x": (z, x, y), "y": (x, z, y)}[axis])))
            rows.append(ring)
        closed = profile[0] == profile[-1]
        if closed:
            for v in rows.pop():
                bm.verts.remove(v)
            rows.append(rows[0])
        for a, b in zip(rows, rows[1:]):
            for i in range(n):
                bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
        if not closed:
            bm.faces.new(rows[0])
            bm.faces.new(rows[-1])
        return self.add(bm, mat, bevel, **more)

    def pipe(self, at, z0, z1, r, bore, mat, lip=0.0, **more):
        """A tube open at its front end (z0), with a crown of `lip`."""
        return self.lathe(at, [(z1, 0.0004), (z1, r), (z0 + lip, r), (z0, r - lip * 0.6), (z0, bore), (z0 + 0.03, bore), (z0 + 0.03, 0.0004)], mat, **more)

    def screw(self, at, r, mat="screw", axis="x", way=-1, turned=20):
        """A flat head with a slot, let into a side."""
        head = self.lathe(at, [(0, 0.0002), (0, r), (way * 0.0009, r), (way * 0.0009, 0.0002)], mat, 0.00025, n=24, axis=axis)
        a = math.radians(turned)
        half = {"x": (0.0006, 0.00042, r * 0.86), "y": (0.00042, 0.0006, r * 0.86)}[axis]
        off = {"x": (way * 0.0009, 0, 0), "y": (0, way * 0.0009, 0)}[axis]
        slot = self.box((0, 0, 0), half, "black", 0)
        slot.data.transform(Matrix.Translation(Vector(at) + Vector(off)) @ Matrix.Rotation(a, 4, "X" if axis == "x" else "Y"))
        cut = head.modifiers.new("slot", "BOOLEAN")
        cut.operation, cut.object, cut.solver = "DIFFERENCE", slot, "EXACT"
        head.modifiers.move(len(head.modifiers) - 1, 0)
        slot.hide_render = True
        return head

    def band(self, way, wide, thick, mat, bevel=0.0005):
        """A flat strip of metal bent along `way`, points in y, z; `wide` across the weapon."""
        q = [Vector(p) for p in way]
        rings = []
        for i, p in enumerate(q):
            d = (q[min(i + 1, len(q) - 1)] - q[max(i - 1, 0)]).normalized()
            n = Vector((-d.y, d.x)) * thick / 2
            rings.append([(-wide, *(p + n)), (wide, *(p + n)), (wide, *(p - n)), (-wide, *(p - n))])
        return self.loft(rings, mat, bevel)


def chamfered(w, up, down, top, low, x=0.0, y=0.0):
    """The outline of a body: half as wide as `w`, its upper corners cut by `top`, its lower ones by `low`."""
    return [(x + a, y + b) for a, b in ((-w, -down + low), (-w, up - top), (-w + top, up), (w - top, up), (w, up - top), (w, -down + low), (w - low, -down), (-w + low, -down))]


def shoot(jobs, out, w, h, scale, focal, left, top, aim, at, samples=20):
    """Renders the scene once for every job (name, matrix of the weapon, prepare) into arrays: see tools/make_steel.py."""
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    s.cycles.samples, s.cycles.use_denoising, s.cycles.use_adaptive_sampling = samples, False, False
    s.cycles.pixel_filter_type, s.cycles.filter_width = "BLACKMAN_HARRIS", 0.01  # all rays through the middle of the pixel
    s.render.film_transparent = True
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = w * scale, h * scale, 100
    s.world = s.world or bpy.data.worlds.new("dark")
    s.world.light_settings.distance = 0.035
    layer = s.view_layers[0]
    layer.use_pass_normal = layer.use_pass_z = layer.use_pass_ambient_occlusion = True
    for n in ("C", "S"):
        layer.aovs.add().name = n
    cam = bpy.data.objects.new("eye", bpy.data.cameras.new("eye"))
    s.collection.objects.link(cam)
    s.camera = cam
    cam.data.sensor_fit, cam.data.sensor_width, cam.data.lens = "HORIZONTAL", w, focal
    cam.data.clip_start, cam.data.clip_end = 0.01, 50
    cam.data.shift_x, cam.data.shift_y = (left + w / 2) / w, -(top + h / 2) / w
    m = np.eye(4)
    m[:3, :3], m[:3, 3] = np.array(aim).T, -np.array(aim).T @ np.array(at)
    cam.matrix_world = Matrix(m.tolist())
    s.use_nodes = True
    t = s.node_tree
    t.nodes.clear()
    layers, files = t.nodes.new("CompositorNodeRLayers"), t.nodes.new("CompositorNodeOutputFile")
    files.base_path = out
    files.format.file_format, files.format.color_depth, files.format.color_mode = "OPEN_EXR", "32", "RGBA"
    files.file_slots.clear()
    for slot, socket in (("C", "C"), ("S", "S"), ("N", "Normal"), ("O", "AO"), ("Z", "Depth"), ("A", "Alpha")):
        files.file_slots.new(slot)
        t.links.new(layers.outputs[socket], files.inputs[slot])
    for number, prepare in enumerate(jobs):
        prepare()
        s.frame_set(number)
        bpy.ops.render.render()
        got = {}
        for slot in "CSNOZA":
            img = bpy.data.images.load(f"{out}/{slot}{number:04d}.exr")
            img.colorspace_settings.name = "Non-Color"
            a = np.empty(len(img.pixels), "float32")
            img.pixels.foreach_get(a)
            got[slot] = a.reshape(h * scale, w * scale, 4)[::-1, :, :3 if slot in "CSNO" else 1]
            bpy.data.images.remove(img)
        np.savez(f"{out}/frame{number}.npz", **got)


def rail(g, y, z0, z1, mat="dark", black="black"):
    """A rail with cuts across along the top of a body, which ends at `y`."""
    n = int((z1 - z0 - 0.006) / 0.0092)
    cuts = [g.box((0, y + 0.0044, z0 + 0.0065 + i * 0.0092), (0.02, 0.0013, 0.0021), black, 0) for i in range(n)]
    g.bar([(-0.0052, y - 0.0004), (-0.0052, y + 0.0014), (-0.0068, y + 0.0028), (-0.0056, y + 0.0044), (0.0056, y + 0.0044), (0.0068, y + 0.0028), (0.0052, y + 0.0014), (0.0052, y - 0.0004)], z0, z1, mat, 0.0003, cuts=cuts)


def letter(g, x, y, z, bare="steel"):
    """The cuts of a small engraved H on the left side of a body half as wide as `x`, bare metal at their bottom."""
    parts = (((0, -0.0032), (0.0046, 0.0007)), ((0, 0.0032), (0.0046, 0.0007)), ((0, 0), (0.0007, 0.0032)))
    cuts = [g.box((-x, y + a, z + b), (0.0004, h, w), "black", 0) for (a, b), (h, w) in parts]
    for (a, b), (h, w) in parts:
        g.box((-x + 0.00005, y + a, z + b), (0.0002, h - 0.0001, w - 0.0001), bare, 0)
    return cuts


WHOLE = bool(os.environ.get("WHOLE"))  # seen from the side or turned round, not in the hand: a short stock and a grip (gunbake.py, make_steel.py)


def hold(g, mat="rubber", end="dark"):
    """A pistol's grip behind the trigger, leaning back, with ribs for the fingers."""
    def ring(y, w, z, d, c=0.006):
        return [(a, y, z + b) for a, b in ((-w, -d + c), (-w, d - c), (-w + c, d), (w - c, d), (w, d - c), (w, -d + c), (w - c, -d), (-w + c, -d))]
    g.loft([ring(-0.014, 0.0125, -0.052, 0.022), ring(-0.032, 0.0118, -0.049, 0.0185), ring(-0.07, 0.0126, -0.0385, 0.0195), ring(-0.108, 0.0134, -0.027, 0.0215)], mat, 0.001)
    g.loft([ring(-0.108, 0.0138, -0.027, 0.022, 0.005), ring(-0.114, 0.0138, -0.0253, 0.022, 0.005)], end, 0.0008)
    for i in range(5):
        y = -0.042 - i * 0.012
        for x in (-1, 1):
            g.box((x * 0.0126, y, -0.0465 + (-0.032 - y) * 0.29), (0.0012, 0.0022, 0.0125), end, 0.0005)


def short_stock(g, mat="rubber", end="dark", w=0.0172):
    """A cap on the back of the body, a tube, and a light shoulder piece on it."""
    def ring(z, y, k, up, down, c):
        return [(a, b, z) for a, b in chamfered(w * k, up, down, c, c, 0, y)]
    g.loft([ring(-0.0705, 0.0045, 1.03, 0.027, 0.026, 0.0085), ring(-0.05, 0.004, 0.98, 0.024, 0.022, 0.0085), ring(-0.034, 0.005, 0.8, 0.017, 0.015, 0.0075)], end, 0.0008)
    g.lathe((0, 0.005, 0), [(-0.036, 0.0002), (-0.036, 0.0118), (0.1, 0.0118), (0.1, 0.0002)], "steel", 0.0005, n=32)
    for i in range(4):
        g.lathe((0, 0.005, 0), [(-0.024 + i * 0.012, 0.0108), (-0.024 + i * 0.012, 0.0128), (-0.018 + i * 0.012, 0.0128), (-0.018 + i * 0.012, 0.0108)], end, 0.0003, n=32)
    g.loft([ring(0.03, 0.005, 0.92, 0.0165, 0.0175, 0.007), ring(0.06, 0.004, 1.0, 0.018, 0.024, 0.008), ring(0.135, -0.002, 1.06, 0.025, 0.052, 0.009)], mat, 0.0008)
    g.bar(chamfered(w * 1.08, 0.026, 0.053, 0.009, 0.009, 0, -0.002), 0.135, 0.139, end, 0.0004)
    g.bar(chamfered(w * 1.06, 0.0255, 0.0525, 0.009, 0.009, 0, -0.002), 0.139, 0.152, "rubber", 0.002)
    hold(g, mat, end)


def stock(g, mat="rubber", end="dark", w=0.0172):
    if WHOLE:
        return short_stock(g, mat, end, w)

    def ring(z, y, k, up, down, c):
        return [(a, b, z) for a, b in chamfered(w * k, up, down, c, c, 0, y)]
    g.loft([ring(-0.0705, 0.0045, 1.03, 0.027, 0.026, 0.0085), ring(-0.05, 0.0, 0.96, 0.023, 0.024, 0.0085), ring(-0.01, -0.013, 0.94, 0.0195, 0.0235, 0.0085), ring(0.06, -0.032, 1.0, 0.022, 0.028, 0.009), ring(0.27, -0.074, 1.13, 0.034, 0.05, 0.009)], mat, 0.0008)
    g.bar(chamfered(w * 1.13, 0.034, 0.05, 0.009, 0.009, 0, -0.0745), 0.27, 0.274, end, 0.0004)
    g.bar(chamfered(w * 1.12, 0.0335, 0.0495, 0.009, 0.009, 0, -0.0748), 0.274, 0.292, "rubber", 0.002)


def scope(g, y, z0, z1, r=0.0112, glass="lens"):
    """A telescope on two rings over a rail that ends at `y`; its rear glass glows."""
    h = y + r + 0.0065
    g.lathe((0, h, 0), [(z0, r * 0.98), (z0, r * 1.32), (z0 + 0.024, r * 1.32), (z0 + 0.034, r * 0.86), (z1 - 0.03, r * 0.86), (z1 - 0.022, r * 1.16), (z1, r * 1.16), (z1, r * 0.92), (z1 - 0.004, r * 0.92), (z1 - 0.004, 0.0002), (z0 + 0.006, 0.0002), (z0 + 0.006, r * 0.98), (z0, r * 0.98)], "dark", 0.0005, n=44)
    g.lathe((0, h, 0), [(z1 - 0.0042, 0.0002), (z1 - 0.0042, r * 0.9), (z1 - 0.003, r * 0.9), (z1 - 0.003, 0.0002)], glass, 0, n=36)
    g.lathe((0, h, 0), [(z0 + 0.0045, 0.0002), (z0 + 0.0045, r * 0.96), (z0 + 0.0062, r * 0.96), (z0 + 0.0062, 0.0002)], glass, 0, n=36)
    mid = (z0 + z1) / 2
    for z in (z0 + 0.043, z1 - 0.038):
        g.box((0, y + 0.004, z), (0.0072, 0.0058, 0.0055), "steel", 0.0007)
        g.lathe((0, h, 0), [(z - 0.005, r * 0.8), (z - 0.005, r * 1.06), (z + 0.005, r * 1.06), (z + 0.005, r * 0.8), (z - 0.005, r * 0.8)], "steel", 0.0005, n=40)
        g.screw((-0.0072, y + 0.004, z), 0.002, turned=z * 4000)
    g.lathe((0, h + r * 0.8, mid), [(0, 0.0002), (0, 0.0062), (0.0062, 0.0062), (0.0072, 0.005), (0.0072, 0.0002)], "steel", 0.0004, n=24, axis="y")
    g.lathe((-r * 0.8, h, mid), [(0, 0.0002), (0, 0.0062), (-0.0062, 0.0062), (-0.0072, 0.005), (-0.0072, 0.0002)], "steel", 0.0004, n=24, axis="x")


def guard(g, y, mat="dark", bare="steel"):
    """The guard and the trigger under a body that ends at `y`."""
    g.band([(y + 0.001, -0.148), (y - 0.012, -0.1465), (y - 0.0245, -0.139), (y - 0.0285, -0.124), (y - 0.0275, -0.1), (y - 0.0165, -0.083), (y + 0.002, -0.0755)], 0.0052, 0.0026, mat)
    g.band([(y, -0.111), (y - 0.009, -0.1125), (y - 0.0185, -0.1185)], 0.0026, 0.0034, bare)


def play(stuff, build):
    """Runs the job named on the command line: `build(gun, slide, level)` makes the weapon anew for every frame."""
    import json
    import sys

    job = json.loads(open(sys.argv[sys.argv.index("--") + 1], encoding="utf-8").read())

    def scene(f):
        def prepare():
            for o in list(bpy.data.objects):
                if o.type == "MESH":
                    bpy.data.objects.remove(o, do_unlink=True)
            g = Gun(stuff)
            build(g, f["slide"], job["level"])
            for o in g.parts:
                o.matrix_world = Matrix(f["matrix"]) @ o.matrix_world
            if f.get("keep"):
                bpy.ops.wm.save_as_mainfile(filepath=f["keep"])
        return prepare
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    shoot([scene(f) for f in job["frames"]], job["out"], *(job[k] for k in ("w", "h", "scale", "focal", "left", "top", "aim", "at")))
