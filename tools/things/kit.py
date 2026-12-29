"""Runs inside Blender: things built of parts, their paint and dirt baked into one picture. See tools/make_models.py.
Coordinates are those of the game: metres, +y up, a thing looks along +z."""
import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "blender"))
import shapes  # noqa: E402


def rgb(h):
    return tuple(((int(h[i:i + 2], 16) / 255 + 0.055) / 1.055) ** 2.4 if int(h[i:i + 2], 16) > 10 else int(h[i:i + 2], 16) / 255 / 12.92 for i in (0, 2, 4))


# paint: colour, what shows where it is worn off, how much of that, how dirty; "glow": it shines by itself
STUFF = {
    "white": ("c9c4b4", "6b6a66", 0.7, 0.7), "gun": ("3a4146", "8d979c", 0.8, 0.5), "dark": ("17191c", "4a5056", 0.4, 0.3),
    "steel": ("7d888d", "c9d2d4", 0.8, 0.6), "brass": ("b07a26", "f0cc70", 0.8, 0.5), "olive": ("4c5a2c", "8a8f86", 0.8, 0.7),
    "drab": ("566044", "8a8f86", 0.5, 0.7), "red": ("8f2016", "7d7a76", 0.9, 0.8), "yellow": ("c4941c", "77736a", 0.8, 0.7),
    "wood": ("6b4526", "a5784a", 0.6, 0.7), "rubber": ("1d2023", "34393e", 0.4, 0.6), "teal": ("2f5a5e", "47787c", 0.3, 0.8),
    "shell": ("9c2418", "c0503c", 0.4, 0.3), "rust": ("4c2614", "8c5430", 0.7, 0.8), "copper": ("9a5630", "e09a68", 0.7, 0.4),
    "sheet": ("b9b5a6", "d6d3c6", 0.0, 0.5), "skin": ("a5826c", "b4917a", 0.0, 0.5), "meat": ("5a100c", "96241c", 0.3, 0.6), "stencil": ("d8d2b8", "77736a", 0.6, 0.6),
    "cloth": ("39434b", "56626b", 0.15, 0.6), "coat": ("bdb9aa", "d6d3c6", 0.0, 0.6), "hair": ("2c1c12", "4a3322", 0.5, 0.4), "bone": ("c9bd9c", "e4dcc4", 0.4, 0.8),
    "gold": ("c08a22", "f4d070", 0.7, 0.6), "stone": ("6f6a62", "9a948a", 0.5, 0.9), "flesh": ("8a5a4a", "b07a66", 0.3, 0.6), "ore": ("4a4238", "6e6455", 0.4, 0.8), "web": ("8a7a5e", "c4b48c", 0.3, 0.8),
    "armor": ("4e5e24", "8f9a50", 0.55, 0.6), "suit": ("2b2936", "474456", 0.25, 0.4), "tan": ("b0691c", "dca04c", 0.5, 0.5), "vest": ("24262c", "50545c", 0.5, 0.4), "grey": ("66686f", "9a9ca4", 0.4, 0.4), "trousers": ("43362c", "65564a", 0.25, 0.5), "shoe": ("2f2f38", "565664", 0.4, 0.5), "wings": ("b01c22", "d8484a", 0.2, 0.2), "fatigue": ("333d20", "56633a", 0.25, 0.5), "orange": ("d8701a", "8a6a4a", 0.6, 0.4),  # the player, see hero.py
    "ice": ("3f86b0", "c4ecff", 0.9, 0.15), "frost": ("bfeaff", "ffffff", 0.2, 0.0), "brine": ("1f7a3c", "1f7a3c", 0, 0, "glow"), "plasma": ("1f9fd8", "1f9fd8", 0, 0, "glow"), "hot": ("d4f6ff", "d4f6ff", 0, 0, "glow"),
    "ruby": ("ff3020", "ff3020", 0, 0, "glow"), "sapphire": ("2f78ff", "2f78ff", 0, 0, "glow"), "violet": ("c050ff", "c050ff", 0, 0, "glow"), "lit": ("fff0c0", "fff0c0", 0, 0, "glow"),
    "green": ("2fc878", "2fc878", 0, 0, "glow"), "coal": ("ff8a24", "ff8a24", 0, 0, "glow"), "amber": ("ffb02e", "ffb02e", 0, 0, "glow"),
}
BLOOD = rgb("4a0806")
# paint in five steps, from the seam to the edge that catches the light: whom Vlad drew
TOON = {
    "moss": ("0d1308", "202f0c", "384d18", "4b6521", "748f3a"), "tar": ("07070a", "14151b", "22242d", "323542", "4c5162"), "black": ("0a0b0f", "1d1f27", "30333f", "434857", "6a7182"),
    "chrome": ("23262f", "565c6b", "8b92a2", "b9c0cc", "f0f4f8"), "iron": ("111319", "2c303a", "474d5b", "626a7a", "949cac"), "orange": ("4a2206", "9c540e", "d98216", "f3a52a", "ffd878"), "crimson": ("320606", "78100f", "b01a18", "d6302a", "f47a66"),
    "face": ("42200f", "8c5034", "bf7f57", "d99c72", "f3c7a0"), "brow": ("090605", "150e0b", "231812", "33241b", "4a372a"), "eyeball": ("8c8f98", "c4c8d0", "e6e9ee", "f4f6f8", "ffffff"), "iris": ("0a1a38", "12336c", "1f55a8", "2f74d4", "7ab4ff"),
    "brassy": ("4a3208", "8e6614", "c8962a", "e8bc4a", "fff0a8"), "timber": ("24120a", "4e2a16", "7c4624", "9c6034", "c88e58"),
    "gut": ("260304", "5c0909", "8e1210", "b81f18", "e84a38"), "bone5": ("4a3e2a", "9a8a66", "d2c4a0", "ece2c4", "fffbe8"),
    "bone6": ("1d1712", "5a4a36", "9a8662", "cdbb94", "ece0c0"), "horn5": ("120a08", "2c1c14", "4a3222", "6e4e34", "a07c54"), "rock5": ("0b090a", "1e1a1b", "332c2c", "4b4140", "6e605a"), "rust5": ("140b07", "301b0f", "563319", "7f4e25", "aa7539"),
    "fur": ("0b0807", "1d1512", "33261f", "4b3a30", "6c5648"), "pink": ("2c100e", "5e2a26", "94504a", "bc7a70", "e0aaa0"),
    "safety5": ("3a1204", "80300a", "c25414", "e2701e", "ffae62"), "navy5": ("0b0d14", "1c202c", "2f3546", "424a5e", "67718a"), "slate5": ("0e1014", "23272f", "3a404b", "525a67", "7e8795"), "sun5": ("4a2c04", "9a6408", "d89a18", "f2bc34", "ffe58a"),  # the workers, see crew.py
    "sand5": ("140b0a", "2e1b16", "4a2c22", "684232", "90604a"), "dune5": ("1e110e", "3c231b", "5a372a", "744a39", "946450"),
    "cross5": ("063018", "0f6434", "1fa058", "34c878", "a4f4c4"), "teal5": ("06201d", "124640", "1f6e64", "2f9084", "6cc4b6"), "ivory5": ("4a4434", "8f8668", "c9bf9a", "e6dfc2", "fffbea"), "amber5": ("4a1404", "a23a08", "ee7414", "ff9e34", "ffdc94"), "glass5": ("050a16", "10203c", "1f3f70", "3466a4", "9cc8ff"), "ice5": ("23464a", "4e8a8e", "8cc6c6", "bfe6e2", "ffffff"),
    "cyr5": ("0a2452", "1558a0", "2a96dc", "66ccf6", "dcf8ff"), "pale5": ("0a0f1c", "1c2740", "38496a", "566a8c", "90a6c4"), "field5": ("0a0e0a", "161e14", "252f20", "36432c", "586846"),  # the Dispatcher, see dispatcher.py
    "white5": ("4c4e66", "8a8da6", "bcc0d2", "dde0ea", "ffffff"), "dry5": ("0c0505", "1f0a09", "381210", "571d18", "7a3228"), "husk5": ("16130f", "3f392e", "6d6452", "978b72", "c4b99c"), "brown5": ("15100c", "332921", "4e4136", "665748", "8c7a66"), "hair5": ("20222b", "454954", "6a707d", "8f96a3", "c4cad4"),
}
STUFF |= {n: (c, "", 0, 0, "toon") for n, c in TOON.items()} | {"lampglass": ("ffc23a", "ffc23a", 0, 0, "glow")}


class Nodes:
    """Short words for the arithmetic of a material."""

    def __init__(self, tree):
        self.t = tree

    def new(self, kind, out=0, **values):
        n = self.t.nodes.new("ShaderNode" + kind)
        for k, v in values.pop("own", {}).items():
            setattr(n, k, v)
        for k, v in values.items():
            self.put(v, n.inputs[int(k[1:]) if k[1:].isdigit() else k])
        return n.outputs[out]

    def put(self, v, socket):
        if isinstance(v, bpy.types.NodeSocket):
            self.t.links.new(v, socket)
        else:
            socket.default_value = (*v, 1.0) if isinstance(v, tuple) and len(v) == 3 and socket.type == "RGBA" else v

    def do(self, what, a, b=0.0):
        return self.new("Math", own={"operation": what}, _0=a, _1=b)

    def step(self, v, low, high, a=0.0, b=1.0):
        return self.new("MapRange", own={"interpolation_type": "SMOOTHSTEP"}, Value=v, **{"From Min": low, "From Max": high, "To Min": a, "To Max": b})

    def mix(self, k, a, b, how="MIX"):
        return self.new("MixRGB", own={"blend_type": how}, Fac=k, Color1=a, Color2=b)

    def noise(self, where, scale, detail=4.0, rough=0.6):
        return self.new("TexNoise", Vector=where, Scale=scale, Detail=detail, Roughness=rough)


def toon(m, n, name, where, steps, much=0.3, base=0.6):
    """Flat colours with hard borders: which of the five is told by the seams, the edges and a few large strokes. A `base` right
    at a border (0.42, 0.6, 0.82) makes a camouflage of every large flat side."""
    soft = n.new("Bevel", own={"samples": 16}, Radius=0.011 * FINE)
    face = n.new("NewGeometry", out=3)
    edge = n.do("SUBTRACT", 1.0, n.new("VectorMath", out=1, own={"operation": "DOT_PRODUCT"}, _0=soft, _1=face))
    shut = n.do("SUBTRACT", 1.0, n.new("AmbientOcclusion", out=1, own={"samples": 16}, Distance=0.05 * FINE))
    sides = n.t.nodes.new("ShaderNodeSeparateXYZ")
    n.t.links.new(face, sides.inputs[0])
    lit = n.do("ADD", n.do("MULTIPLY", sides.outputs[1], 0.26), n.do("ADD", n.do("MULTIPLY", n.do("ABSOLUTE", sides.outputs[0]), -0.2), n.do("MULTIPLY", sides.outputs[0], -0.05)))  # from above; every side has a tone of its own
    grain = n.new("Mapping", Vector=where, Scale=(0.14, 1.0, 1.0)) if name == "wood" else where
    strokes = n.do("MULTIPLY", n.do("SUBTRACT", n.noise(grain, (14.0 if name == "wood" else 6.0) / FINE, 1.0, 0.4), 0.5), much)
    chips = n.step(n.noise(where, 46.0 / FINE, 2.0, 0.6), 0.74, 0.76, 0.0, 0.25)
    v = n.do("ADD", n.do("ADD", base, lit), strokes)
    v = n.do("ADD", v, n.do("MULTIPLY", n.step(edge, 0.03, 0.05), n.step(shut, 0.5, 0.35, 0.0, 0.27)))  # an edge that stands out is light
    v = n.do("SUBTRACT", v, n.step(shut, 0.4, 0.62, 0.0, 0.75))  # a seam is dark
    v = n.do("SUBTRACT", v, chips)
    c = ramp(n, v, steps)
    for at, r in STAINS.get(name, ()):
        far = n.new("VectorMath", out=1, own={"operation": "DISTANCE"}, _0=where, _1=at)
        wet = n.do("SUBTRACT", 1.0, n.do("ADD", n.do("DIVIDE", far, r), n.step(n.noise(where, 14.0), 0.3, 0.7, -0.45, 0.45)))
        c = n.mix(n.step(wet, 0.0, 0.03), c, ramp(n, v, ("200304", "4c0707", "7c0e0c", "a01812", "d23a2c")))
    out = n.t.nodes.new("ShaderNodeOutputMaterial")
    n.t.links.new(n.new("Emission", Color=c), out.inputs[0])
    n.t.nodes[-1].name = "paint"
    n.new("Emission", Color=(0.0, 0.0, 0.0))
    n.t.nodes[-1].name = "shine"
    n.new("BsdfDiffuse", Normal=n.new("Bevel", own={"samples": 8}, Radius=0.004 * FINE))
    n.t.nodes[-1].name = "plain"
    return m


def ramp(n, v, steps):
    r = n.t.nodes.new("ShaderNodeValToRGB")
    r.color_ramp.interpolation = "CONSTANT"
    while len(r.color_ramp.elements) < 5:
        r.color_ramp.elements.new(0.5)
    for e, at, c in zip(r.color_ramp.elements, (0.0, 0.2, 0.42, 0.6, 0.82), steps):
        e.position, e.color = at, (*rgb(c), 1.0)
    n.t.links.new(v, r.inputs[0])
    return r.outputs[0]


def material(name, colour, bare, worn, dirty, kind=""):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.node_tree.nodes.clear()
    n = Nodes(m.node_tree)
    where = n.new("TexCoord", out=3)
    glow = kind == "glow"
    if FLAT and not kind:
        return toon(m, n, name, where, steps(colour, bare, worn), 0.2 if name == "wood" else 0.1, 0.65)
    if kind == "toon":
        return toon(m, n, name, where, colour)
    c = rgb(colour)
    soft = n.new("Bevel", own={"samples": 8}, Radius=0.009 * FINE)
    if not glow:
        grain = where
        if name == "wood":
            grain = n.new("Mapping", Vector=where, Scale=(0.12, 1.0, 1.0))
        fine, broad = n.noise(grain, 60.0 / FINE), n.noise(where, 7.0 / FINE)
        c = n.mix(1.0, c, n.new("CombineColor", **{k: n.step(fine, 0.25, 0.75, 0.72 if name == "wood" else 0.86, 1.14) for k in ("Red", "Green", "Blue")}), "MULTIPLY")
        edge = n.do("SUBTRACT", 1.0, n.new("VectorMath", out=1, own={"operation": "DOT_PRODUCT"}, _0=soft, _1=n.new("NewGeometry", out=3)))
        scratched = n.do("MULTIPLY", n.step(edge, 0.004, 0.06), n.step(n.noise(where, 26.0 / FINE), 0.34, 0.56))
        flakes = n.do("MULTIPLY", n.step(n.noise(where, 19.0 / FINE, 6.0, 0.7), 0.64, 0.67), 0.7)
        c = n.mix(n.do("MULTIPLY", n.do("MAXIMUM", scratched, flakes), worn), c, rgb(bare))
        shut = n.do("SUBTRACT", 1.0, n.new("AmbientOcclusion", out=1, own={"samples": 12}, Distance=0.09 * FINE))
        dirt = n.do("MULTIPLY", n.do("ADD", n.do("MULTIPLY", shut, 1.1), n.step(broad, 0.52, 0.72, 0.0, 0.5)), dirty)
        c = n.mix(n.do("MINIMUM", dirt, 0.85), c, rgb("1c140d"))
        for at, r in STAINS.get(name, ()):
            far = n.new("VectorMath", out=1, own={"operation": "DISTANCE"}, _0=where, _1=at)
            wet = n.do("SUBTRACT", 1.0, n.do("ADD", n.do("DIVIDE", far, r), n.step(n.noise(where, 16.0), 0.3, 0.7, -0.4, 0.4)))
            c = n.mix(n.step(wet, 0.0, 0.12, 0.0, 0.93), c, BLOOD)
    light = n.new("Emission", Color=c)
    n.t.nodes[-1].name = "paint"
    out = n.t.nodes.new("ShaderNodeOutputMaterial")
    n.t.links.new(light, out.inputs[0])
    shine = n.new("Emission", Color=(1.0, 1.0, 1.0) if glow else (0.0, 0.0, 0.0))
    n.t.nodes[-1].name = "shine"
    plain = n.new("BsdfDiffuse", Normal=soft)
    n.t.nodes[-1].name = "plain"
    m["ways"] = 1
    return m


def steps(colour, bare, worn):
    """Five tones of a paint: its shade goes to violet as the monsters' does, its light to what shows where it is worn."""
    part = lambda h: [int(h[i:i + 2], 16) for i in (0, 2, 4)]  # noqa: E731
    c, b = part(colour), part(bare)
    tone = lambda k, cold: "".join("%02x" % min(255, round(q * k + w * cold)) for q, w in zip(c, (10, 6, 16)))  # noqa: E731
    top = [q * 1.22 * (1 - worn * 0.55) + w * worn * 0.62 + 14 for q, w in zip(c, b)]
    return tone(0.13, 0.7), tone(0.42, 0.9), tone(0.74, 0.5), tone(0.98, 0.2), "".join("%02x" % min(255, round(q)) for q in top)


FLAT = False  # all paint in five steps; the weapons in the hands keep their own
FINE = 1.0  # how large the scratches and the dirt are: smaller on a weapon that is seen from close by
STAINS = {}  # material -> [(place, radius)]: blood
shapes.material = material


class Kit(shapes.Gun):
    def __init__(self):
        super().__init__(STUFF)

    def add(self, bm, mat, bevel=0.004, steps=1, cuts=()):
        return super().add(bm, mat, bevel, steps, cuts)

    def loft(self, rings, mat, bevel=0.004, **more):
        return super().loft(rings, mat, bevel, **more)

    def box(self, at, half, mat, bevel=0.004, turned=(0, 0, 0), **more):
        return super().box(at, half, mat, bevel, turned, **more)

    def lathe(self, at, profile, mat, bevel=0.0, n=24, axis="y", **more):
        return super().lathe(at, profile, mat, bevel, n, axis, **more)

    def cyl(self, a, b, r, mat, r2=None, n=12, bevel=0.0):
        """A round bar from a to b."""
        a, b = Vector(a), Vector(b)
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=n, radius1=r, radius2=r if r2 is None else r2, depth=(b - a).length)
        bm.transform(Matrix.Translation((a + b) / 2) @ (b - a).to_track_quat("Z", "Y").to_matrix().to_4x4())
        return self.add(bm, mat, bevel)

    def tube(self, way, r, mat, n=8, smooth=4):
        """A bent bar along points."""
        curve = bpy.data.curves.new("way", "CURVE")
        curve.dimensions, curve.bevel_depth, curve.bevel_resolution, curve.use_fill_caps, curve.resolution_u = "3D", r, max(0, n // 4 - 1), True, smooth
        s = curve.splines.new("BEZIER")
        s.bezier_points.add(len(way) - 1)
        for p, at in zip(s.bezier_points, way):
            p.co, p.handle_left_type, p.handle_right_type = at, "AUTO", "AUTO"
        return self._turned("tube", curve, mat)

    def horn(self, way, radii, mat, n=8, smooth=3):
        """A bent bar whose thickness changes from point to point."""
        curve = bpy.data.curves.new("horn", "CURVE")
        curve.dimensions, curve.bevel_depth, curve.bevel_resolution, curve.use_fill_caps, curve.resolution_u = "3D", 1.0, max(0, n // 4 - 1), True, smooth
        s = curve.splines.new("BEZIER")
        s.bezier_points.add(len(way) - 1)
        for p, at, r in zip(s.bezier_points, way, radii):
            p.co, p.radius, p.handle_left_type, p.handle_right_type = at, r, "AUTO", "AUTO"
        return self._turned("horn", curve, mat)

    def words(self, text, at, size, mat, face=(0, 0, 1), deep=0.0006):
        """Letters lying on a side that looks along `face`."""
        curve = bpy.data.curves.new("words", "FONT")
        curve.body, curve.size, curve.align_x, curve.align_y, curve.extrude, curve.resolution_u = text, size, "CENTER", "CENTER", deep, 2
        o = self._turned("words", curve, mat)
        z = Vector(face)
        x = Vector((0, 1, 0)).cross(z).normalized() if abs(z.y) < 0.9 else Vector((1, 0, 0))
        o.data.transform(Matrix.Translation(at) @ Matrix((x, z.cross(x), z)).transposed().to_4x4())
        return o

    def _turned(self, name, curve, mat):
        o = bpy.data.objects.new(name, curve)
        bpy.context.scene.collection.objects.link(o)
        bpy.context.view_layer.update()
        mesh = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        bpy.data.objects.remove(o)
        return self.skin(mesh, mat)

    def skin(self, mesh, mat, smooth=True):
        o = bpy.data.objects.new(mat, mesh)
        bpy.context.scene.collection.objects.link(o)
        mesh.materials.clear()
        mesh.materials.append(material(mat, *STUFF[mat]))
        for p in mesh.polygons:
            p.use_smooth, p.material_index = smooth, 0
        if smooth:
            mesh.set_sharp_from_angle(angle=math.radians(40))
        self.parts.append(o)
        return o

    def grown(self, limbs, mat, voxel=0.012, faces=1500, soft=4, ripple=0.0):
        """Bars and balls (a, b, radius at a, radius at b) grown into one body; `ripple`: folds of cloth so high."""
        bm = bmesh.new()
        for a, b, r, q in limbs:
            a, b = Vector(a), Vector(b)
            for at, big in ((a, r), (b, q)):
                bmesh.ops.create_icosphere(bm, subdivisions=3, radius=big, matrix=Matrix.Translation(at))
            if (b - a).length > 1e-4:
                bmesh.ops.create_cone(bm, cap_ends=True, segments=20, radius1=r, radius2=q, depth=(b - a).length,
                                      matrix=Matrix.Translation((a + b) / 2) @ (b - a).to_track_quat("Z", "Y").to_matrix().to_4x4())
        mesh = bpy.data.meshes.new("grown")
        bm.to_mesh(mesh)
        bm.free()
        o = self.skin(mesh, mat)
        r = o.modifiers.new("one", "REMESH")
        r.mode, r.voxel_size, r.use_smooth_shade = "VOXEL", voxel, True
        s = o.modifiers.new("soft", "SMOOTH")
        s.factor, s.iterations = 0.5, soft
        if ripple:
            for size, much in ((0.075, 1.0), (0.03, 0.45)):
                t = bpy.data.textures.new("folds", "CLOUDS")
                t.noise_scale, t.noise_depth = size, 1
                d = o.modifiers.new("folds", "DISPLACE")
                d.texture, d.strength, d.mid_level, d.texture_coords = t, ripple * much * 2, 0.5, "LOCAL"
        self.fewer(o, faces)
        return o

    def hollow(self, o, holes, mat="tar"):
        """Dents in a grown body: ellipsoids (middle, radii, painted); a painted one is `mat` inside."""
        o.data.materials.append(material(mat, *STUFF[mat]))
        for v in o.data.vertices:
            for c, r, _p in holes:
                q = Vector([(v.co[i] - c[i]) / r[i] for i in range(3)])
                if 1e-6 < q.length < 1.0:
                    q = q.normalized()
                    v.co = [c[i] + q[i] * r[i] for i in range(3)]
        for f in o.data.polygons:
            if any(p and Vector([(f.center[i] - c[i]) / r[i] for i in range(3)]).length < 1.06 for c, r, p in holes):
                f.material_index = 1

    def fewer(self, o, faces):
        bpy.context.view_layer.update()
        o.data = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        o.modifiers.clear()
        tris = sum(len(p.vertices) - 2 for p in o.data.polygons)
        if tris > faces:
            d = o.modifiers.new("fewer", "DECIMATE")
            d.ratio = faces / tris
            bpy.context.view_layer.update()
            o.data = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
            o.modifiers.clear()
        for p in o.data.polygons:
            p.use_smooth = True

    def drape(self, over, x, z, y, mat, faces=2200, step=0.028, seconds=1.6):
        """A sheet (from -x to x, -z to z, or (low, high)) falls from the height y over the parts `over`."""
        (x0, x1), (z0, z1) = (q if isinstance(q, tuple) else (-q, q) for q in (x, z))
        nx, nz = round((x1 - x0) / step), round((z1 - z0) / step)
        points = [(x0 + (x1 - x0) * i / nx, y, z0 + (z1 - z0) * j / nz) for j in range(nz + 1) for i in range(nx + 1)]
        quads = [(j * (nx + 1) + i, (j + 1) * (nx + 1) + i, (j + 1) * (nx + 1) + i + 1, j * (nx + 1) + i + 1) for j in range(nz) for i in range(nx)]
        mesh = bpy.data.meshes.new("sheet")
        mesh.from_pydata(points, [], quads)
        o = self.skin(mesh, mat)
        s = bpy.context.scene
        s.gravity, s.render.fps, s.frame_start, s.frame_end = (0, -9.8, 0), 25, 1, round(seconds * 25)
        for q in over:
            c = q.modifiers.new("hard", "COLLISION")
            q.collision.thickness_outer, q.collision.cloth_friction = 0.008, 30.0
        k = o.modifiers.new("cloth", "CLOTH")
        k.settings.quality, k.settings.mass, k.settings.bending_stiffness = 8, 0.3, 0.4
        k.settings.tension_stiffness = k.settings.compression_stiffness = 12.0
        k.collision_settings.distance_min, k.collision_settings.use_self_collision = 0.006, False
        k.point_cache.frame_start, k.point_cache.frame_end = 1, s.frame_end
        for f in range(1, s.frame_end + 1):
            s.frame_set(f)
        o.data = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        o.modifiers.clear()
        for q in over:
            q.modifiers.remove(q.modifiers["hard"])
        t = o.modifiers.new("thick", "SOLIDIFY")
        t.thickness = 0.006
        self.fewer(o, faces)
        return o

    def put(self, first, frame, at=(0, 0, 0)):
        """The parts from number `first` on were built round 0: now they stand at `at`, their x, y, z along `frame`."""
        m = Matrix.Translation(at) @ Matrix(frame).transposed().to_4x4()
        for o in self.parts[first:]:
            o.data.transform(m)

    def repaint(self, o, mat):
        o.data.materials.clear()
        o.data.materials.append(material(mat, *STUFF[mat]))

    def joined(self, name):
        """All parts as one mesh."""
        bpy.context.view_layer.update()
        graph = bpy.context.evaluated_depsgraph_get()
        done = []
        for o in self.parts:
            if not o.hide_render:
                mesh = bpy.data.meshes.new_from_object(o.evaluated_get(graph))
                q = bpy.data.objects.new(name, mesh)
                bpy.context.scene.collection.objects.link(q)
                done.append(q)
        for o in list(bpy.data.objects):
            if o in self.parts or o.hide_render:
                bpy.data.objects.remove(o)
        bpy.ops.object.select_all(action="DESELECT")
        for q in done:
            q.select_set(True)
        bpy.context.view_layer.objects.active = done[0]
        bpy.ops.object.join()
        one = bpy.context.view_layer.objects.active
        one.name = name
        k = one.modifiers.new("tri", "TRIANGULATE")
        k.keep_custom_normals = True
        bpy.ops.object.modifier_apply(modifier="tri")
        return one
