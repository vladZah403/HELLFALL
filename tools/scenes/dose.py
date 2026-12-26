"""Runs inside Blender: the hands of the player at the end of the laboratories: he takes the injector off the table and uses it.
dose.py -- OUT_FOLDER [EVERY [FROM TO]]: pictures of every n-th of the 24 frames a second. The arms are those of tools/hands.py.

World as in the model of the arms: about a centimetre, he looks along -y, +x is his left, +z up. A hand is laid by its
wrist, the way its knuckles point and the way its palm looks; the elbow follows. Between the keys everything glides.
"""
import math
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Quaternion, Vector as V

ROOT = Path(__file__).resolve().parents[2]
args = sys.argv[sys.argv.index("--") + 1:]
out, every = args[0], int(args[1]) if len(args) > 1 else 2
FPS, LONG = 24, 10.0
TOP = -21.0  # the table

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(ROOT / "tools/models/first_person_arms.glb"))
s = bpy.context.scene
rig = next(o for o in bpy.data.objects if o.type == "ARMATURE")
arms = next(o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith("Object"))
for o in [o for o in bpy.data.objects if o.name.startswith("Icosphere")]:
    bpy.data.objects.remove(o)
M = rig.matrix_world.copy()
REST = {b.name: M @ b.matrix_local for b in rig.data.bones}
UP = {b.name: b.parent.name if b.parent else None for b in rig.data.bones}
JOINT = {n: m.translation.copy() for n, m in REST.items()}


def named(side, part):
    return next(n for n in REST if n.startswith(f"{side}_{part}_"))


def basis(ahead, palm):
    a = ahead.normalized()
    p = (palm - a * palm.dot(a)).normalized()
    return Matrix((a, p, a.cross(p))).transposed()


def spin(axis, degrees, at):
    return Matrix.Translation(at) @ Matrix.Rotation(math.radians(degrees), 4, axis) @ Matrix.Translation(-at)


class Hand:
    def __init__(self, side):
        self.side = side
        j = lambda part: JOINT[named(side, part)]
        self.wrist, self.elbow, self.shoulder = j("wrist"), j("elbow"), j("arm")
        self.ahead = (j("middle1") - self.wrist).normalized()
        self.across = (j("pink1") - j("point1")).normalized()
        n = self.ahead.cross(self.across)
        self.palm = (n if n.z < 0 else -n).normalized()
        self.rest = basis(self.ahead, self.palm)

    def pose(self, key):
        """key: wrist, ahead, palm, elbow, curl of the four fingers 0..1, thumb 0..1 -> how each bone moves in the world."""
        turn = basis(key["ahead"], key["palm"]) @ self.rest.transposed()
        hand = Matrix.Translation(key["wrist"]) @ turn.to_4x4() @ Matrix.Translation(-self.wrist)
        # the forearm: along the line from the elbow to the wrist, turned half as the hand is
        way = (key["wrist"] - key["elbow"]).normalized()
        old = (self.wrist - self.elbow).normalized()
        swing = old.rotation_difference(way)
        full = (swing.inverted() @ turn.to_quaternion())
        axis = V((full.x, full.y, full.z)).dot(old)
        twist = Quaternion(old, 2 * math.atan2(axis, full.w))
        half = Quaternion().slerp(twist if twist.w >= 0 else -twist, 0.55)
        fore = Matrix.Translation(key["wrist"]) @ (swing @ half).to_matrix().to_4x4() @ Matrix.Translation(-self.wrist)
        elbow = fore @ self.elbow
        behind = V((elbow.x * 1.1, elbow.y + 24, elbow.z - 4))
        lift = (self.elbow - self.shoulder).rotation_difference(elbow - behind)
        upper = Matrix.Translation(elbow) @ lift.to_matrix().to_4x4() @ Matrix.Translation(-self.elbow)
        moved = {named(self.side, "arm"): upper, named(self.side, "elbow"): fore, named(self.side, "wrist"): hand, named(self.side, "palm"): hand}
        flex = self.ahead.cross(self.palm)  # a turn about it brings the tips to the palm
        for f, name in enumerate(("point", "middle", "ring", "pink")):
            m, c = hand, key["curl"] + 0.06 * f * key["curl"]
            for i, most in ((1, 78), (2, 98), (3, 62)):
                b = named(self.side, f"{name}{i}")
                m = m @ spin(flex, most * c, JOINT[b])
                moved[b] = m
        m = hand
        for i, (a, b_) in enumerate(((22, 26), (8, 34), (4, 52))):
            b = named(self.side, f"thumb{i + 1}")
            bone = JOINT[named(self.side, f"thumb{min(i + 2, 3)}")] - JOINT[named(self.side, f"thumb{min(i + 1, 2)}")]
            m = m @ spin(bone.cross(self.across).normalized(), b_ * key["thumb"], JOINT[b]) @ spin(flex, a * key["thumb"], JOINT[b])
            moved[b] = m
        return moved, hand


L, R = Hand("L"), Hand("R")


def key(t, wrist, ahead, palm, elbow, curl, thumb):
    return {"t": t, "wrist": V(wrist), "ahead": V(ahead).normalized(), "palm": V(palm).normalized(), "elbow": V(elbow), "curl": curl, "thumb": thumb}


DOWN, IN_L, IN_R = (0, 0, -1), (-1, 0, -0.3), (1, 0, -0.3)
LEFT = [
    key(0.0, (24, 2, -30), (-0.1, -1, 0.1), DOWN, (30, 28, -34), 0.25, 0.1),
    key(0.8, (19, -28, -14), (-0.15, -1, -0.25), DOWN, (27, -4, -14), 0.12, 0.0),
    key(1.1, (19, -29, TOP + 5), (-0.15, -1, -0.12), DOWN, (27, -4, -12), 0.1, 0.0),
    key(3.6, (19, -28.5, TOP + 5), (-0.15, -1, -0.12), DOWN, (27, -4, -12), 0.14, 0.0),
    key(4.6, (1, -37, -13), (-1, -0.42, 0.22), (0.0, 0.5, 0.86), (25, -24, -19), 0.3, 0.1),
    key(5.3, (0, -37, -12), (-1, -0.42, 0.22), (0.0, 0.5, 0.86), (25, -24, -18), 0.75, 0.5),
    key(5.6, (0, -37, -13), (-1, -0.42, 0.2), (0.0, 0.5, 0.86), (25, -24, -19), 0.95, 0.8),
    key(7.4, (0, -37, -12.5), (-1, -0.42, 0.22), (0.0, 0.5, 0.86), (25, -24, -18.5), 0.9, 0.8),
    key(8.4, (4, -36, -10), (-0.8, -0.6, 0.4), (-0.1, 0.6, 0.8), (26, -20, -18), 0.15, 0.0),
    key(9.1, (4, -36, -10), (-0.8, -0.6, 0.4), (-0.1, 0.6, 0.8), (26, -20, -18), 0.95, 0.8),
    key(10.0, (24, 0, -34), (-0.2, -1, 0.1), DOWN, (30, 28, -36), 0.6, 0.4),
]
STAB = V((13.0, -31.0, -11.0))  # on the sleeve of the left forearm
RIGHT = [
    key(0.0, (-24, 4, -32), (0.1, -1, 0.1), DOWN, (-30, 30, -34), 0.3, 0.1),
    key(1.3, (-17, -22, -12), (0.25, -1, -0.2), DOWN, (-27, 0, -16), 0.12, 0.0),
    key(2.0, (-11, -30, TOP + 7.2), (0.1, -1, -0.32), DOWN, (-26, -6, -14), 0.16, 0.0),
    key(2.4, (-11, -30, TOP + 6.0), (0.1, -1, -0.32), DOWN, (-26, -6, -14), 0.62, 0.55),
    key(3.3, (-9, -33, -9), (0.75, -0.75, 0.25), (0.65, 0.65, 0.1), (-25, -10, -20), 0.64, 0.6),
    key(4.2, (-9, -33, -8), (0.8, -0.7, 0.25), (0.6, 0.7, 0.1), (-25, -10, -19), 0.64, 0.6),
    key(4.9, (2, -27, 1), (0.85, -0.5, 0.05), (0.45, 0.88, 0.0), (-20, -10, -8), 0.64, 0.5),
    key(5.3, (3, -27, 5.7), (0.85, -0.5, 0.05), (0.45, 0.88, 0.0), (-20, -10, -6), 0.64, 0.3),
    key(5.45, (3.5, -27.5, 1.0), (0.85, -0.5, 0.0), (0.45, 0.88, 0.0), (-20, -10, -8), 0.66, 0.3),
    key(5.9, (3.5, -27.5, 0.8), (0.85, -0.5, 0.0), (0.45, 0.88, 0.0), (-20, -10, -8), 0.66, 0.85),
    key(7.3, (3.5, -27.5, 1.0), (0.85, -0.5, 0.0), (0.45, 0.88, 0.0), (-20, -10, -8), 0.66, 0.85),
    key(7.7, (-6, -28, -1), (0.7, -0.7, 0.1), (0.5, 0.7, -0.2), (-24, -8, -12), 0.6, 0.4),
    key(8.3, (-16, -26, -10), (0.3, -1, 0.0), (0.5, 0.0, -0.8), (-27, -4, -20), 0.1, 0.0),
    key(9.0, (-24, -4, -32), (0.1, -1, 0.1), DOWN, (-30, 24, -34), 0.3, 0.1),
    key(10.0, (-24, 4, -34), (0.1, -1, 0.1), DOWN, (-30, 30, -36), 0.3, 0.1),
]
GRAB, PRESS, EMPTY, DROP = 2.4, 5.7, 7.2, 8.05


def at(keys, t):
    b = next((i for i, k in enumerate(keys) if k["t"] >= t), len(keys) - 1)
    a = max(b - 1, 0)
    p, q = keys[a], keys[b]
    u = 0.0 if a == b else min(1.0, max(0.0, (t - p["t"]) / (q["t"] - p["t"])))
    u = u * u * (3 - 2 * u)
    mix = lambda n: p[n].lerp(q[n], u) if isinstance(p[n], V) else p[n] + (q[n] - p[n]) * u
    k = {n: mix(n) for n in ("wrist", "ahead", "palm", "elbow", "curl", "thumb")}
    k["ahead"].normalize()
    return k


def shaking(k, t, much, no):
    """He is badly wounded: the hands tremble until it works."""
    k["wrist"] = k["wrist"] + V((math.sin(t * 41 + no), math.sin(t * 37 + no * 2), math.sin(t * 47 + no * 3))) * 0.16 * much
    k["curl"] += math.sin(t * 33 + no) * 0.012 * much
    return k


# ---------- the injector: its axis is z, the needle down ----------
def paint(name, colour, rough=0.6, metal=0.0, glow=0.0, glass=False):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*colour, 1)
    b.inputs["Roughness"].default_value, b.inputs["Metallic"].default_value = rough, metal
    if glow:
        b.inputs["Emission Color"].default_value = (*colour, 1)
        b.inputs["Emission Strength"].default_value = glow
    if glass:
        b.inputs["Alpha"].default_value = 0.18
    return m


STEEL, DARK, BLUE = paint("steel", (0.32, 0.35, 0.38), 0.35, 0.8), paint("dark", (0.03, 0.035, 0.04)), paint("cyrite", (0.03, 0.42, 1.0), glow=5.0)
GLASS, RED = paint("glass", (0.6, 0.85, 1.0), 0.05, glass=True), paint("red", (0.55, 0.05, 0.03))
injector = bpy.data.objects.new("injector", None)
s.collection.objects.link(injector)


def rod(z0, z1, r, mat, r2=None, n=20):
    bpy.ops.mesh.primitive_cone_add(vertices=n, radius1=r, radius2=r if r2 is None else r2, depth=z1 - z0, location=(0, 0, (z0 + z1) / 2))
    o = bpy.context.object
    o.data.materials.append(mat)
    o.parent = injector
    return o


rod(-12.5, -8.6, 0.09, STEEL, n=8)
rod(-8.8, -6.6, 0.7, STEEL, 1.55)
rod(-6.6, -5.4, 1.75, DARK)
glass = rod(-5.4, 3.6, 1.5, GLASS)
fluid = rod(-5.3, 3.5, 1.25, BLUE)
rod(3.6, 5.2, 1.75, DARK)
for i in range(3):  # ribs that hold the glass
    a = i * math.tau / 3
    bpy.ops.mesh.primitive_cube_add(size=1, location=(math.cos(a) * 1.6, math.sin(a) * 1.6, -0.9))
    o = bpy.context.object
    o.scale = (0.35, 0.35, 9.2)
    o.data.materials.append(STEEL)
    o.parent = injector
button = rod(5.2, 7.0, 0.95, RED)
fluid_z = fluid.location.z

# where it lies in the fist: across the palm, the needle on the side of the little finger
knuckles = (JOINT[named("R", "point1")] + JOINT[named("R", "pink1")]) / 2
needle = R.across
side = R.palm - needle * R.palm.dot(needle)
side.normalize()
IN_HAND = Matrix.Translation(knuckles + R.palm * 2.9 + R.ahead * 0.6 + needle * 2.2) @ Matrix((side, (-needle).cross(side), -needle)).transposed().to_4x4()

# ---------- table, room, light, eye ----------
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, -52, TOP - 2))
table = bpy.context.object
table.scale = (110, 52, 4)
table.data.materials.append(paint("table", (0.16, 0.2, 0.23), 0.5, 0.6))
bpy.ops.mesh.primitive_plane_add(size=600, location=(0, -150, 40), rotation=(math.pi / 2, 0, 0))
bpy.context.object.data.materials.append(paint("wall", (0.07, 0.1, 0.12), 0.9))


def lamp(kind, where, power, colour, size=20.0):
    d = bpy.data.lights.new("lamp", kind)
    d.energy, d.color = power, colour
    if kind == "AREA":
        d.size = size
    o = bpy.data.objects.new("lamp", d)
    s.collection.objects.link(o)
    o.location = where
    o.rotation_euler = (V((0, -36, -14)) - V(where)).to_track_quat("-Z", "Y").to_euler()
    return o


lamp("AREA", (30, -50, 60), 60000, (1.0, 0.86, 0.68), 30)
lamp("AREA", (-60, -20, 40), 30000, (0.55, 0.75, 1.0), 40)
shine = lamp("POINT", (0, 0, 0), 2500, (0.1, 0.5, 1.0))
s.world = bpy.data.worlds.new("w")
s.world.use_nodes = True
s.world.node_tree.nodes["Background"].inputs[0].default_value = (0.05, 0.065, 0.08, 1)
eye = bpy.data.objects.new("eye", bpy.data.cameras.new("eye"))
s.collection.objects.link(eye)
s.camera = eye
eye.data.angle, eye.data.clip_end = math.radians(72), 1000

# the sleeve is olive in the game; the bare fingers turn blue with the cyrite
mesh = arms.data
part = mesh.color_attributes.new("part", "FLOAT_COLOR", "POINT")
W = arms.matrix_world
for i, v in enumerate(mesh.vertices):
    p = W @ v.co
    part.data[i].color = (1.0 if p.y > -27.2 else 0.0, 1.0 if p.x > 0 and p.y < -29 else 0.0, 0, 1)  # the sleeves; the hand that gets it
t = mesh.materials[0].node_tree
bsdf = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED")
colour = bsdf.inputs["Base Color"].links[0].from_socket
attr = t.nodes.new("ShaderNodeVertexColor")
attr.layer_name = "part"
split = t.nodes.new("ShaderNodeSeparateColor")
t.links.new(attr.outputs[0], split.inputs[0])


def mixed(kind, factor, a, b):
    n = t.nodes.new("ShaderNodeMix")
    n.data_type, n.blend_type = "RGBA", kind
    for v, socket in ((factor, n.inputs[0]), (a, n.inputs[6]), (b, n.inputs[7])):
        if isinstance(v, bpy.types.NodeSocket):
            t.links.new(v, socket)
        else:
            socket.default_value = v
    return n.outputs[2]


olive = mixed("MULTIPLY", split.outputs[0], colour, (2.0, 2.7, 1.7, 1))
hue = t.nodes.new("ShaderNodeSeparateColor")
hue.mode = "HSV"
t.links.new(colour, hue.inputs[0])
skin = t.nodes.new("ShaderNodeMath")  # what has a colour is skin
skin.operation = "GREATER_THAN"
skin.inputs[1].default_value = 0.3
t.links.new(hue.outputs[1], skin.inputs[0])
sick = t.nodes.new("ShaderNodeMath")
sick.operation = "MULTIPLY"
bright = t.nodes.new("ShaderNodeMath")  # and the leather is dark
bright.operation = "GREATER_THAN"
bright.inputs[1].default_value = 0.12
t.links.new(hue.outputs[2], bright.inputs[0])
bare = t.nodes.new("ShaderNodeMath")
bare.operation = "MULTIPLY"
t.links.new(skin.outputs[0], bare.inputs[0])
t.links.new(bright.outputs[0], bare.inputs[1])
his = t.nodes.new("ShaderNodeMath")
his.operation = "MULTIPLY"
t.links.new(bare.outputs[0], his.inputs[0])
t.links.new(split.outputs[1], his.inputs[1])
t.links.new(his.outputs[0], sick.inputs[0])
t.links.new(mixed("MIX", sick.outputs[0], olive, (0.05, 0.3, 0.75, 1)), bsdf.inputs["Base Color"])

s.render.engine = "CYCLES"
s.cycles.samples, s.cycles.use_denoising = 10, True
s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = 800, 450, 100
s.view_settings.view_transform = "Standard"
s.render.image_settings.file_format = "PNG"

ORDER = []
for b in rig.data.bones:  # parents first
    ORDER.append(b.name)
back = M.inverted()


def show(sec):
    moved = {}
    much = 1.0 - min(1.0, max(0.0, (sec - 7.4) / 1.0))
    left, _ = L.pose(shaking(at(LEFT, sec), sec, much * (1.0 if sec < 5.4 else 2.2), 1))
    right, hand = R.pose(shaking(at(RIGHT, sec), sec, much, 5))
    moved |= left | right
    world = {}
    for n in ORDER:
        up = UP[n]
        mine = moved.get(n, world[up][1] if up else Matrix.Identity(4))
        world[n] = (back @ mine @ REST[n], mine)
        rest = rig.data.bones[n].matrix_local
        if up:
            local = (rig.data.bones[up].matrix_local.inverted() @ rest).inverted() @ world[up][0].inverted() @ world[n][0]
        else:
            local = rest.inverted() @ world[n][0]
        rig.pose.bones[n].matrix_basis = local
    held = hand @ IN_HAND
    if sec < GRAB:
        _, h = R.pose(at(RIGHT, GRAB))
        held = h @ IN_HAND
    elif sec > DROP:
        _, h = R.pose(at(RIGHT, DROP))
        fall = sec - DROP
        held = Matrix.Translation((-fall * 14, -fall * 6, -fall * fall * 490)) @ h @ IN_HAND @ Matrix.Rotation(fall * 5, 4, "X")
    injector.matrix_world = held
    full = 1.0 - min(1.0, max(0.0, (sec - PRESS) / (EMPTY - PRESS)))
    fluid.scale.z = max(full, 0.002)
    fluid.location.z = -5.3 + (fluid_z + 5.3) * full
    button.location.z = 6.1 - 1.2 * min(1.0, max(0.0, (sec - PRESS + 0.1) / 0.2))
    shine.location = held @ V((0, 0, -1)) + V((0, 4, 3))
    shine.data.energy = 2500 * full
    sick.inputs[1].default_value = 0.65 * min(1.0, max(0.0, (sec - PRESS - 0.4) / 1.5)) * (1.0 - 0.6 * min(1.0, max(0.0, (sec - 8.6) / 1.4)))
    sway = V((math.sin(sec * 1.3) * 0.5, 0, math.sin(sec * 1.9) * 0.6)) * (0.4 + much)
    jolt = max(0.0, 1.0 - abs(sec - 5.5) * 6) * 1.2
    eye.location = V((0, 6, 14)) + sway + V((0, 0, jolt))
    look = V((0, -38, -15)) if sec < 8.6 else V((0, -38, -15)).lerp(V((0, -60, 6)), min(1.0, (sec - 8.6) / 1.4))
    eye.rotation_euler = (look + sway * 0.6 - eye.location).to_track_quat("-Z", "Y").to_euler()


first, last = (int(float(a) * FPS) for a in args[2:4]) if len(args) > 3 else (0, int(LONG * FPS))
for f in range(first, last, every):
    show(f / FPS)
    s.render.filepath = f"{out}/{f:04d}.png"
    bpy.ops.render.render(write_still=True)
