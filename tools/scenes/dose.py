"""Runs inside Blender: the hands of the player at the end of the laboratories: he takes the injector off the table and uses it.
dose.py -- OUT_FOLDER [EVERY [FROM TO [mask]]]: pictures of every n-th of the 24 frames a second; mask: only over_NUMBER.png, what of them
(a hole where the injector is: the game shows its own there) stands before the table and the shadow it throws, and eye.json, where he looks from: the game shows its own table under the hands. A word more, `walk`: his hands on the way there, a round without end. The arms are those of tools/hands.py.

World as in the model of the arms: about a centimetre, he looks along -y, +x is his left, +z up. A hand is laid by its
wrist, the way its knuckles point and the way its palm looks; the elbow follows. Between the keys everything glides.
The fingers of the right hand bend until their skin touches the glass (`settle_grip`), the thumb until it is on the button.
"""
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector as V

ROOT = Path(__file__).resolve().parents[2]
args = sys.argv[sys.argv.index("--") + 1:]
out, every = args[0], int(args[1]) if len(args) > 1 else 2
FPS, LONG = 24, 9.8
ROUND = 2.5  # seconds of one round of `walk`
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
        moved |= {b: hand @ m for b, m in self.bent(key["angles"] if "angles" in key else self.angles(key["curl"], key["thumb"])).items()}
        return moved, hand

    def angles(self, curl, thumb):
        """Degrees of each joint of the four fingers, and of the thumb: two for each of its three."""
        out = []
        for f in range(4):
            c = curl * (1 + 0.06 * f)
            out += [78 * c, 98 * c, 62 * c]
        return np.array(out + [22 * thumb, 26 * thumb, 8 * thumb, 34 * thumb, 4 * thumb, 52 * thumb], float)

    def bent(self, angles):
        """How the bones of the fingers move against the hand."""
        flex, moved = self.ahead.cross(self.palm), {}  # a turn about it brings the tips to the palm
        for f, name in enumerate(("point", "middle", "ring", "pink")):
            m = Matrix.Identity(4)
            along = JOINT[named(self.side, f"{name}2")] - JOINT[named(self.side, f"{name}1")]
            own = along.cross(self.palm).normalized()
            for i in range(3):
                b = named(self.side, f"{name}{i + 1}")
                m = m @ spin(own, angles[f * 3 + i], JOINT[b])
                moved[b] = m
        m = Matrix.Identity(4)
        for i in range(3):
            b = named(self.side, f"thumb{i + 1}")
            bone = JOINT[named(self.side, f"thumb{min(i + 2, 3)}")] - JOINT[named(self.side, f"thumb{min(i + 1, 2)}")]
            m = m @ spin(bone.cross(self.across).normalized(), angles[13 + i * 2], JOINT[b]) @ spin(flex, angles[12 + i * 2], JOINT[b])
            moved[b] = m
        return moved


L, R = Hand("L"), Hand("R")


def key(t, wrist, ahead, palm, elbow, curl, thumb):
    return {"t": t, "wrist": V(wrist), "ahead": V(ahead).normalized(), "palm": V(palm).normalized(), "elbow": V(elbow), "curl": curl, "thumb": thumb}


DOWN = (0, 0, -1)
LEFT = [
    key(0.0, (25, 4, -32), (-0.1, -1, 0.1), DOWN, (31, 30, -36), 0.25, 0.1),
    key(1.1, (20, -26, TOP + 12), (-0.15, -1, -0.1), DOWN, (28, -3, -13), 0.14, 0.0),
    key(1.7, (20, -28, TOP + 8.8), (-0.15, -1, -0.02), DOWN, (28, -4, -13), 0.08, 0.0),
    key(4.3, (20, -28, TOP + 8.8), (-0.15, -1, -0.02), DOWN, (28, -4, -13), 0.1, 0.0),
    key(5.6, (3.5, -39, -17), (-1, -0.42, 0.1), (0.0, 0.5, 0.86), (26, -27, -20), 0.85, 0.7),
    key(6.4, (3, -39.5, -17.5), (-1, -0.42, 0.05), (0.0, 0.5, 0.86), (26, -28, -20.5), 1.0, 0.9),
    key(8.4, (3, -39.5, -17.5), (-1, -0.42, 0.05), (0.0, 0.5, 0.86), (26, -28, -20.5), 1.0, 0.9),
    key(9.6, (4, -36, -11), (-0.8, -0.6, 0.4), (-0.1, 0.6, 0.8), (26, -20, -18), 0.12, 0.0),
    key(10.4, (5, -34, -12), (-0.75, -0.65, 0.35), (-0.1, 0.6, 0.8), (26, -18, -19), 0.62, 0.5),
    key(11.5, (24, 0, -34), (-0.2, -1, 0.1), DOWN, (30, 28, -36), 0.4, 0.3),
]
STAND = V((-9.0, -36.0, TOP + 13.6))  # the middle of the injector before he takes it
FROM_RIGHT = ((0.1, -1, 0.0), (1, 0.1, 0))  # ahead, palm


def held_key(t, where, look, elbow, grip, press):
    """As key(), but `where` is the middle of the injector; grip 0 open .. 1 round the glass, press: the thumb on the button."""
    return {"t": t, "wrist": V(where), "ahead": V(look[0]).normalized(), "palm": V(look[1]).normalized(), "elbow": V(elbow), "grip": grip, "press": press}


SHOW, OVER = ((0.55, -0.85, 0.1), (0.82, 0.55, 0.1)), ((0.85, -0.5, 0.05), (0.45, 0.88, 0.0))


def right_keys(stab):
    """`stab`: the middle of the injector when its nose is on the sleeve."""
    back = V((0.5, 0.6, 3.6))
    return [
        held_key(0.0, (-26, 0, -30), FROM_RIGHT, (-32, 32, -36), 0.35, 0.0),
        held_key(1.6, STAND + V((-9, 3, 2)), FROM_RIGHT, (-29, -4, -15), 0.0, 0.0),
        held_key(2.4, STAND, FROM_RIGHT, (-27, -8, -14), 0.05, 0.0),
        held_key(3.0, STAND, FROM_RIGHT, (-27, -8, -14), 1.0, 0.0),
        held_key(4.0, (-5, -36, -4), SHOW, (-26, -10, -18), 1.0, 0.0),
        held_key(4.8, (-4, -35.5, -3.4), SHOW, (-26, -10, -18), 1.0, 0.2),
        held_key(5.35, stab + back * 1.7, OVER, (-23, -9, -14), 1.0, 0.6),
        held_key(6.25, stab + back * 1.1, OVER, (-23, -9, -13.5), 1.0, 0.6),
        held_key(6.55, stab, OVER, (-23, -9, -15), 1.0, 0.7),
        held_key(6.9, stab, OVER, (-23, -9, -15), 1.0, 1.0),
        held_key(8.3, stab, OVER, (-23, -9, -15), 1.0, 1.0),
        held_key(9.0, stab + V((-9, 2, 3)), SHOW, (-26, -8, -16), 1.0, 0.2),
        held_key(9.6, (-20, -30, -12), FROM_RIGHT, (-30, -4, -20), 0.0, 0.0),
        held_key(10.5, (-28, -4, -34), FROM_RIGHT, (-34, 26, -36), 0.3, 0.0),
        held_key(11.5, (-28, 2, -36), FROM_RIGHT, (-34, 30, -38), 0.3, 0.0),
    ]


GRAB, PRESS, EMPTY, DROP = 3.0, 6.75, 8.2, 9.2


def slopes(x, y):
    """Of a smooth line through all keys that never swings past one (Fritsch and Carlson)."""
    h, d = np.diff(x), np.diff(y) / np.diff(x)
    m = np.zeros(len(x))
    for i in range(1, len(x) - 1):
        if d[i - 1] * d[i] > 0:
            a, b = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
            m[i] = (a + b) / (a / d[i - 1] + b / d[i])
    return m


_lines = {}


def at(keys, t):
    if id(keys) not in _lines:
        x = np.array([k["t"] for k in keys])
        names = [n for n in keys[0] if n != "t"]
        _lines[id(keys)] = keys, x, {n: [(y, slopes(x, y)) for y in np.array([list(k[n]) if isinstance(k[n], V) else [k[n]] for k in keys], float).T] for n in names}
    _, x, lines = _lines[id(keys)]
    i = int(np.clip(np.searchsorted(x, t) - 1, 0, len(x) - 2))
    h = x[i + 1] - x[i]
    u = min(1.0, max(0.0, (t - x[i]) / h))
    line = lambda y, m: (1 + 2 * u) * (1 - u) ** 2 * y[i] + u * (1 - u) ** 2 * h * m[i] + u * u * (3 - 2 * u) * y[i + 1] + u * u * (u - 1) * h * m[i + 1]
    k = {n: V([line(*c) for c in cs]) if len(cs) == 3 else float(line(*cs[0])) for n, cs in lines.items()}
    k["ahead"].normalize()
    return k


def shaking(k, t, much, no):
    """He is badly wounded: the hands tremble softly until it works."""
    wave = lambda a: math.sin(t * 11 + a) * 0.6 + math.sin(t * 17.3 + a * 2.1) * 0.4
    k["wrist"] = k["wrist"] + V((wave(no), wave(no + 2), wave(no + 4))) * 0.13 * much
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


rod(-12.5, -8.6, 0.17, STEEL, n=8)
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

THICK = 1.86  # of the glass with its ribs

# ---------- the grip: bent until the skin touches ----------
_names = [b.name for b in rig.data.bones]
_rest = np.array([[*(arms.matrix_world @ v.co), 1.0] for v in arms.data.vertices])
_weight = np.zeros((len(_rest), len(_names)))
for v in arms.data.vertices:
    for g in v.groups:
        n = arms.vertex_groups[g.group].name
        if n in REST:
            _weight[v.index, _names.index(n)] = g.weight
_weight /= np.maximum(_weight.sum(1, keepdims=True), 1e-9)


def skin(angles, only):
    """Where the skin of the right hand is, against the hand at rest; `only`: rows of _rest."""
    moved = R.bent(angles)
    m = np.array([np.array(moved.get(n) or moved.get(UP[n] or "") or Matrix.Identity(4)) for n in _names])
    return np.einsum("vb,bij,vj->vi", _weight[only], m, _rest[only])[:, :3]


def of(*parts):
    cols = [i for i, n in enumerate(_names) if any(n.startswith(f"R_{p}") for p in parts)]
    return np.where(_weight[:, cols].sum(1) > 0.5)[0]


flat = R.ahead.cross(R.palm)
flat = flat if flat.dot(R.across) > 0 else -flat
needle = (flat + R.across).normalized()  # between the line of the knuckles and square to the fingers
side = (R.palm - needle * R.palm.dot(needle)).normalized()
knuckles = (JOINT[named("R", "point1")] + JOINT[named("R", "pink1")]) / 2
axis = np.array(needle)
palm_skin = _rest[of("wrist", "palm")][:, :3]


def gap(points, middle):
    """How far from the glass; beyond its ends nothing touches."""
    d = points - np.array(middle)
    along = d @ axis
    far = np.linalg.norm(d - along[:, None] * axis, axis=1) - THICK
    return np.where((along > -7.0) & (along < 6.6), far, 9.0)


middle = knuckles - R.ahead * 0.9 + R.palm * 6.0 + needle * 1.6
while gap(palm_skin, middle).min() > 0.05:
    middle = middle - side * 0.05
IN_HAND = Matrix.Translation(middle) @ Matrix((side, (-needle).cross(side), -needle)).transposed().to_4x4()


def settle_grip():
    grip = R.angles(0.0, 0.0)
    for f, name in enumerate(("point", "middle", "ring", "pink")):
        parts, free = [of(f"{name}{q}") for q in (1, 2, 3)], 0
        while free < 3:  # all joints together; where a part of it touches, that and those before it stay
            was = grip.copy()
            for i in range(free, 3):
                grip[f * 3 + i] = min(grip[f * 3 + i] + (1.0, 1.3, 0.8)[i], (88, 108, 75)[i])
            on = [i for i in range(free, 3) if gap(skin(grip, parts[i]), middle).min() < 0.03]
            if on:
                grip = was
                free = max(on) + 1
            elif (grip == was).all():
                break
    rows, tip = of("thumb"), of("thumb3", "thumb4")
    end = np.array(JOINT[named("R", "thumb3")])
    tip = tip[np.argsort(-np.linalg.norm(_rest[tip][:, :3] - end, axis=1))[:25]]
    dice = np.random.default_rng(3)

    def thumb(goal):
        def cost(a):
            g = grip.copy()
            g[12:] = a
            p = skin(g, rows)
            d = p - np.array(middle)
            through = np.maximum(0.0, 0.05 - gap(p, middle)).max()
            on_top = np.linalg.norm(d + (d @ axis * -1)[:, None] * axis, axis=1) < 0.95
            top = -(d @ axis)
            pushed = np.where(on_top & (top > 4), np.maximum(0, goal[1] - top), 0).max()
            return np.linalg.norm(skin(g, tip).mean(0) - goal[0]) + through * 30 + pushed * 30 + np.abs(a).sum() * 0.002
        best = np.array([10.0, 10, 5, 10, 0, 10])
        low, wide = cost(best), 28.0
        for i in range(900):
            new = np.clip(best + dice.normal(0, wide, 6) * (dice.random(6) < 0.5), (-45, -30, -25, -20, -10, -10), (60, 70, 40, 70, 20, 80))
            c = cost(new)
            if c < low:
                best, low = new, c
            wide = max(2.0, wide * 0.996)
        print("thumb", round(float(low), 2), best.round())
        return best
    c = np.array(middle)
    rest_on = grip.copy()
    rest_on[12:] = thumb((c - axis * 5.4 + np.array(side) * 2.7, 7.2))  # beside the button
    press_on = grip.copy()
    press_on[12:] = thumb((c - axis * 6.5, 5.85))  # on it
    print("grip", grip[:12].round())
    return rest_on, press_on


HOLD, PUSH = settle_grip()
OPEN = R.angles(0.1, 0.0)


def right_at(keys, sec, much=0.0):
    k = shaking(at(keys, sec), sec, much, 5)
    g = k["grip"]
    p = k["press"]
    k["angles"] = OPEN + (HOLD - OPEN) * g + (PUSH - HOLD) * p * g
    turn = basis(k["ahead"], k["palm"]) @ R.rest.transposed()
    k["wrist"] = k["wrist"] - turn @ (V(middle) - R.wrist)
    return k


# ---------- table, room, light, eye ----------
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, -52, TOP - 2))
table = bpy.context.object
table.scale = (110, 52, 4)
table.data.materials.append(paint("table", (0.16, 0.2, 0.23), 0.5, 0.6))
SETTING = []
for z, high, wide in ((TOP + 0.6, 1.2, 4.2), (TOP + 3.6, 5.0, 2.3)):  # what it stands in
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=wide, depth=high, location=(STAND.x, STAND.y, z))
    bpy.context.object.data.materials.append(DARK)
    SETTING.append(bpy.context.object.name)

bpy.ops.mesh.primitive_plane_add(size=600, location=(0, -150, 40), rotation=(math.pi / 2, 0, 0))
SETTING.append(bpy.context.object.name)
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
bare_skin = mixed("MIX", bare.outputs[0], (0.045, 0.045, 0.055, 1), (0.6, 0.32, 0.18, 1))  # flat: leather, skin, sleeve; paint.py puts the tones on
flat_paint = mixed("MIX", split.outputs[0], bare_skin, (0.12, 0.19, 0.06, 1))
t.links.new(mixed("MIX", sick.outputs[0], flat_paint, (0.05, 0.3, 0.75, 1)), bsdf.inputs["Base Color"])
for socket in ("Roughness", "Metallic", "Specular IOR Level"):
    for link in list(bsdf.inputs[socket].links):
        t.links.remove(link)
bsdf.inputs["Roughness"].default_value, bsdf.inputs["Metallic"].default_value, bsdf.inputs["Specular IOR Level"].default_value = 0.8, 0.0, 0.25

s.render.engine = "CYCLES"
s.cycles.samples, s.cycles.use_denoising = 10, True
s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = 800, 450, 100
s.view_settings.view_transform = "Standard"
s.render.image_settings.file_format = "PNG"

# beside each picture: its flat colours, where it faces and how far it is, for paint.py
layer = s.view_layers[0]
layer.use_pass_diffuse_color = layer.use_pass_normal = layer.use_pass_z = layer.use_pass_emit = True
s.use_nodes = True
c = s.node_tree
seen = next(n for n in c.nodes if n.type == "R_LAYERS")
files = c.nodes.new("CompositorNodeOutputFile")
files.base_path = out
files.format.file_format, files.format.color_depth = "PNG", "16"
files.file_slots.clear()
half = c.nodes.new("CompositorNodeMixRGB")
half.blend_type = "ADD"
twice = c.nodes.new("CompositorNodeMixRGB")
twice.blend_type = "MULTIPLY"
twice.inputs[0].default_value = half.inputs[0].default_value = 1.0
twice.inputs[2].default_value = half.inputs[2].default_value = (0.5, 0.5, 0.5, 1)
c.links.new(seen.outputs["Normal"], twice.inputs[1])
c.links.new(twice.outputs[0], half.inputs[1])
far = c.nodes.new("CompositorNodeMapRange")
far.inputs["From Min"].default_value, far.inputs["From Max"].default_value = 5.0, 105.0
c.links.new(seen.outputs["Depth"], far.inputs["Value"])
for name, socket in (("flat", seen.outputs["DiffCol"]), ("faces", half.outputs[0]), ("far", far.outputs[0]), ("glow", seen.outputs["Emit"])):
    files.file_slots.new(name + "_")
    c.links.new(socket, files.inputs[name + "_"])

ORDER = []
for b in rig.data.bones:  # parents first
    ORDER.append(b.name)
back = M.inverted()


def show(sec):
    moved = {}
    much = 1.0 - min(1.0, max(0.0, (sec - 8.2) / 1.0))
    left, _ = L.pose(shaking(at(LEFT, sec), sec, much, 1))
    right, hand = R.pose(right_at(RIGHT, sec, much))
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
        held = R.pose(right_at(RIGHT, GRAB))[1] @ IN_HAND
    elif sec > DROP:
        h = R.pose(right_at(RIGHT, DROP))[1]
        fall = sec - DROP
        held = Matrix.Translation((-fall * 14, -fall * 6, -fall * fall * 490)) @ h @ IN_HAND @ Matrix.Rotation(fall * 5, 4, "X")
    injector.matrix_world = held
    full = 1.0 - min(1.0, max(0.0, (sec - PRESS) / (EMPTY - PRESS)))
    fluid.scale.z = max(full, 0.002)
    fluid.location.z = -5.3 + (fluid_z + 5.3) * full
    button.location.z = 6.1 - 1.2 * min(1.0, max(0.0, (sec - PRESS + 0.1) / 0.25))
    shine.location = held @ V((0, 0, -1)) + V((0, 4, 3))
    shine.data.energy = 2500 * full
    sick.inputs[1].default_value = 0.65 * min(1.0, max(0.0, (sec - PRESS - 0.4) / 1.5)) * (1.0 - 0.6 * min(1.0, max(0.0, (sec - 10.0) / 1.4)))
    sway = V((math.sin(sec * 1.3) * 0.5, 0, math.sin(sec * 1.9) * 0.6)) * (0.4 + much)
    ease = lambda a, b: (lambda u: u * u * (3 - 2 * u))(min(1.0, max(0.0, (sec - a) / (b - a))))
    jolt = 0.9 * ease(6.45, 6.6) * (1 - ease(6.6, 7.3))
    eye.location = V((0, 6, 14)) + sway + V((0, 0, jolt))
    look = V((0, -38, -15)).lerp(V((0, -40, -11)), ease(5.0, 6.2) * (1 - ease(8.5, 9.5))).lerp(V((0, -60, 6)), ease(10.0, 11.5))
    eye.rotation_euler = (look + sway * 0.6 - eye.location).to_track_quat("-Z", "Y").to_euler()


def skin_now():
    bpy.context.view_layer.update()
    o = arms.evaluated_get(bpy.context.evaluated_depsgraph_get())
    m = o.to_mesh()
    p = np.empty(len(m.vertices) * 3)
    m.vertices.foreach_get("co", p)
    o.to_mesh_clear()
    return p.reshape(-1, 3) @ np.array(arms.matrix_world.to_3x3()).T + np.array(arms.matrix_world.translation)


# where the nose meets the sleeve: the left arm alone, looked at along the needle
RIGHT = right_keys(V((60, 60, 60)))
show(7.0)
bpy.context.view_layer.update()
turn = basis(V(OVER[0]).normalized(), V(OVER[1]).normalized()) @ R.rest.transposed()
down = (turn @ needle).normalized()
aim = V((13.5, -34.0, -20.0))
skins = skin_now()
near = skins[(skins[:, 0] > 2) & (skins[:, 2] > -40)]
d = near - np.array(aim)
line = np.linalg.norm(d - (d @ np.array(down))[:, None] * np.array(down), axis=1)
top = (d @ np.array(down))[line < 2.2].min()
RIGHT = right_keys(aim + down * float(top) - down * 8.5)
print("the needle goes", [round(v, 2) for v in down], "sleeve", round(float(top), 2))
_left, _right = of("wrist", "palm", "point", "middle", "ring", "pink", "thumb"), None
_right = _left
_left = np.where((_rest[:, 0] > 0) & (_rest[:, 1] < -28))[0]
for sec in np.arange(0.0, LONG, 0.5):  # does anything go through anything?
    show(float(sec))
    p = skin_now()
    q = np.array(injector.matrix_world.inverted())
    c = p[_right] @ q[:3, :3].T + q[:3, 3]
    far = np.linalg.norm(c[:, :2], axis=1) - 1.5
    far = far[(c[:, 2] > -5.4) & (c[:, 2] < 5.2)]
    on = p[:, 1] < -26
    print("at %4.1f: skin to glass %5.2f, left hand over the table %5.2f, right %5.2f" % (sec, far.min() if len(far) else 9, p[_left][:, 2].min() - TOP, p[_right][:, 2].min() - TOP))

walks = "walk" in args
if walks:  # one hand on the wound, the other feels its way
    LONG = ROUND
    table.hide_render = True
    for o in [*injector.children, *(bpy.data.objects[n] for n in SETTING)]:
        o.hide_render = True

    def show(sec, _table=show):
        _table(0.0)
        a = sec / ROUND * math.tau
        w = lambda n, by: math.sin(a * n + by)  # noqa: E731
        l = key(0, (13.5 + 0.5 * w(1, 0), -31 + 0.4 * w(2, 1), 1.0 + 0.9 * w(1, 0.6)), (-1, -0.12, 0.05), (0.05, 1, -0.15), (31, -14, -15), 0.34 + 0.05 * w(2, 0), 0.25)
        r = key(0, (-20 + 1.6 * w(1, 2.0), -38 + 1.6 * w(1, 0.8), 3.5 + 1.5 * w(1, 2.4) + 0.3 * w(3, 0)), (0.28, -1, 0.3), (0.45, -0.3, -1), (-28, -10, -14), 0.3 + 0.07 * w(2, 1.0), 0.15)
        moved = L.pose(l)[0] | R.pose(r)[0]
        done = {}
        for n in ORDER:
            up = UP[n]
            mine = moved.get(n, done[up][1] if up else Matrix.Identity(4))
            done[n] = (back @ mine @ REST[n], mine)
            rest = rig.data.bones[n].matrix_local
            local = (rig.data.bones[up].matrix_local.inverted() @ rest).inverted() @ done[up][0].inverted() @ done[n][0] if up else rest.inverted() @ done[n][0]
            rig.pose.bones[n].matrix_basis = local
        shine.data.energy = 0
        sick.inputs[1].default_value = 0.0
        eye.location = V((0, 6, 14))
        eye.rotation_euler = (V((0, -40, 12)) - eye.location).to_track_quat("-Z", "Y").to_euler()
masks = "mask" in args
if masks:
    import json
    s.use_nodes = False
    s.render.film_transparent = True
    s.render.image_settings.color_mode = "RGBA"
    s.cycles.samples = 8
    table.is_shadow_catcher = True
    GLASS.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 1.0
    for o in bpy.data.objects:
        if o.type == "MESH" and (o.name in SETTING or o.parent is injector):
            o.is_holdout = True
first, last = (int(float(a) * FPS) for a in args[2:4]) if len(args) > 3 else (0, int(LONG * FPS))
for f in range(first, last, every):
    show(f / FPS)
    s.frame_set(f)
    s.render.filepath = f"{out}/{'over_' if masks else ''}{f:04d}.png"
    bpy.ops.render.render(write_still=True)


def held():
    game = lambda v: (-v.y, v.z, -v.x)  # noqa: E731
    m = injector.matrix_world
    return *(v / 100 for v in game(m.translation - V((STAND.x, STAND.y, TOP)))), *game(m.to_3x3() @ V((0, 0, 1))), *game(m.to_3x3() @ V((1, 0, 0)))


def looks():
    """Where the eye is against the foot of the stand on the table, in metres: ahead, up, to the right; then degrees: to the right, up, leaning;
    where the middle of the injector is, metres, which way its button and its side look."""
    bpy.context.view_layer.update()
    here, m = eye.matrix_world.translation, eye.matrix_world.to_3x3()
    ahead, top = m @ V((0, 0, -1)), m @ V((0, 1, 0))
    yaw, pitch = math.atan2(-ahead.x, -ahead.y), math.asin(ahead.z)
    level = V((math.sin(yaw) * math.sin(pitch), math.cos(yaw) * math.sin(pitch), math.cos(pitch)))
    lean = math.atan2(level.cross(top).dot(ahead), top.dot(level))
    return [round(v, 4) for v in (-(here.y - STAND.y) / 100, (here.z - TOP) / 100, -(here.x - STAND.x) / 100, math.degrees(yaw), math.degrees(pitch), math.degrees(lean), *held())]


if masks:
    seen = []
    for f in range(int(LONG * FPS)):
        show(f / FPS)
        seen.append(looks())
    Path(out, "eye.json").write_text(json.dumps(seen))
