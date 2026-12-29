"""Runs inside Blender: the hands of the player at the very end: he is on his knees, his hands on the ground turn blue, cyrite grows out of them.
end.py -- OUT_FOLDER SHARE [SHARE ...]: one picture for each share 0..1 of the way (0 whole, 0.5 blue, 1 grown over), for paint.py.
end.py -- OUT_FOLDER film FIRST STEP [mask]: the film of the game, every STEP-th of its pictures from FIRST on; mask: over_NUMBER.png, without the ground.
It is seen from 0.57 metres above the ground, 59 degrees down, 60 degrees wide: scripts/game/finale.gd stands there.
The arms, how a hand is laid and what is written beside the pictures are those of dose.py: its parts are taken from there."""
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve()
words = sys.argv[sys.argv.index("--") + 1:]
sys.argv = [*sys.argv[:sys.argv.index("--") + 1], words[0]]
text = (HERE.parent / "dose.py").read_text(encoding="utf-8").replace("elbow.y + 24, elbow.z - 4", "elbow.y + 24, elbow.z + 5")  # the shoulders are over the hands
part = lambda a, b: text[text.index(a):text.index(b)]  # noqa: E731
DOSE = {"__file__": str(HERE.parent / "dose.py"), "__name__": "dose"}
for a, b in (("import math", "SHOW, OVER = "), ("# ---------- the injector", "injector = bpy"), ("def lamp(", "# the sleeve is olive"), ("# the sleeve is olive", "def show(sec)")):
    exec(compile(part(a, b).replace('lamp("AREA", (30', 'shine = None\nlamp("AREA", (30') if a == "def lamp(" else part(a, b), a, "exec"), DOSE)
globals().update({n: v for n, v in DOSE.items() if not n.startswith("__")})
from mathutils.bvhtree import BVHTree  # noqa: E402

FLOOR = -40.0
CRYSTAL, GROUND = DOSE["paint"]("crystal", (0.1, 0.75, 0.8), 0.4), DOSE["paint"]("ground", (0.16, 0.08, 0.06), 0.9)
bpy.ops.mesh.primitive_plane_add(size=900, location=(0, -100, FLOOR))
bpy.context.object.data.materials.append(GROUND)
dice = random.Random(4)
for i in range(60):  # stones, so that one sees it is ground
    x, y, r = dice.uniform(-60, 60), dice.uniform(-110, -20), dice.uniform(0.5, 1.8)
    if words[1] == "film" or abs(abs(x) - 13) < 9 and y > -52:
        continue
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=r, location=(x, y, FLOOR), rotation=(x, y, r))
    bpy.context.object.scale.z = 0.5
    bpy.context.object.data.materials.append(GROUND)
for d in mesh.color_attributes["part"].data:  # both hands turn, not only the left one
    d.color = (d.color[0], 1.0 - d.color[0], 0, 1)


def flat_hand(hand):
    """The angles that stretch the four fingers on the ground; at rest they are bent. A little unevenly: they claw at it."""
    out = hand.angles(0.0, 0.15)
    for f, name in enumerate(("point", "middle", "ring", "pink")):
        at = [JOINT[named(hand.side, f"{name}{i}")] for i in (1, 2, 3)]
        lean = [math.degrees(math.atan2((b - a).dot(hand.palm), (b - a).dot(hand.ahead))) for a, b in zip(at, at[1:])]
        lean.append(lean[1] + 14)
        was = 0.0
        for i, goal in enumerate(((2, 20, 34), (-4, 16, 30), (0, 20, 36), (4, 24, 40))[f]):
            out[f * 3 + i] = goal - lean[i] - was
            was = goal - lean[i]
        print(hand.side, name, [round(q) for q in lean])
    return out


FLAT = {1: flat_hand(L), -1: flat_hand(R)}


def laid(x, deep):
    s = 1 if x > 0 else -1
    k = key(0, (x, -36, deep), (-0.1 * s, -1, 0.0), DOWN, (x + 1.5 * s, -17, deep + 15), 0.03, -0.2)
    k["angles"] = FLAT[s]
    return k


def pose(deep):
    moved = L.pose(laid(14, deep))[0] | R.pose(laid(-14, deep))[0]
    done = {}
    for n in ORDER:
        up = UP[n]
        mine = moved.get(n, done[up][1] if up else Matrix.Identity(4))
        done[n] = (back @ mine @ REST[n], mine)
        rest = rig.data.bones[n].matrix_local
        rig.pose.bones[n].matrix_basis = (rig.data.bones[up].matrix_local.inverted() @ rest).inverted() @ done[up][0].inverted() @ done[n][0] if up else rest.inverted() @ done[n][0]
    bpy.context.view_layer.update()
    o = arms.evaluated_get(bpy.context.evaluated_depsgraph_get())
    m = o.to_mesh()
    points, faces = [arms.matrix_world @ v.co for v in m.vertices], [tuple(p.vertices) for p in m.polygons]
    o.to_mesh_clear()
    return points, faces, done


points, _, _ = pose(0.0)
low = min(p.z for p in points if p.y < -39)
points, faces, done = pose(FLOOR - low - 0.25)
skin_ = BVHTree.FromPolygons(points, faces)
print("lowest", round(low, 2), "elbows", [round(c, 1) for c in done[named("L", "elbow")][0].translation])


def on(p):
    hit = skin_.ray_cast(V((p[0], p[1], 40)), V((0, 0, -1)))
    return hit[0], hit[1]


def spike(at, way, long, r, turn):
    way = way.normalized()
    x = way.orthogonal().normalized()
    y = way.cross(x)
    ps, fs, n = [], [], 6
    for t_, w in ((-0.15, 0.8), (0.1, 1.0), (0.7, 0.85), (1.0, 0.03)):
        ps += [at + way * long * t_ + (x * math.cos(turn + i * math.tau / n) + y * math.sin(turn + i * math.tau / n)) * r * w * (1 + 0.15 * math.sin(i * 2.3 + turn)) for i in range(n)]
    for q in range(3):
        fs += [(q * n + i, q * n + (i + 1) % n, q * n + n + (i + 1) % n, q * n + n + i) for i in range(n)]
    fs.append(tuple(range(3 * n, 4 * n)))
    me = bpy.data.meshes.new("spike")
    me.from_pydata(ps, [], fs)
    o = bpy.data.objects.new("spike", me)
    o.hide_render = long < 0.12
    me.materials.append(CRYSTAL)
    s.collection.objects.link(o)
    return o


made = []
joint = lambda side, name: (arms.matrix_world @ rig.matrix_world.inverted() @ (rig.matrix_world @ rig.pose.bones[named(side, name)].matrix)).translation  # noqa: E731


def where(side, name):
    return done[named(side, name)][1] @ JOINT[named(side, name)]


def grow(share):
    """Crystals and veins for this share of the way."""
    for o in made:
        bpy.data.objects.remove(o)
    made.clear()
    full = max(0.0, (share - 0.5) / 0.5)
    lit = min(1.0, share / 0.5)

    def born(dice):
        """Each begins at its own time and shoots out."""
        u = min(1.0, max(0.0, (full - 0.62 * dice.random()) / 0.38))
        u = 1.0 - (1.0 - u) ** 1.8
        return u * u * (3 - 2 * u)  # softly at both ends
    for side, sign in (("L", 1), ("R", -1)):
        dice = random.Random(11 + sign)
        wrist = where(side, "wrist")
        for f, name in enumerate(("point", "middle", "ring", "pink")):
            shaky = random.Random(f * 7 + sign)
            a, b, c = (where(side, f"{name}{i}") for i in (1, 2, 3))
            line = [wrist.lerp(a, u / 5) for u in range(1, 6)] + [a.lerp(b, u / 3) for u in range(1, 4)] + [b.lerp(c, u / 3) for u in range(1, 4)]
            got = [on(q)[0] for q in line]
            got = [q + V((shaky.uniform(-0.25, 0.25), 0, 0.08)) for q in got if q]
            far = lit * (len(got) - 1)  # the last piece grows, it does not jump
            whole = int(far)
            if whole < len(got) - 1:
                got = got[:whole + 1] + [got[whole].lerp(got[whole + 1], far - whole)]
            if lit > 0.03 and len(got) > 1:
                c_ = bpy.data.curves.new("vein", "CURVE")
                c_.dimensions, c_.bevel_depth, c_.bevel_resolution = "3D", 0.3, 1
                sp = c_.splines.new("POLY")
                sp.points.add(len(got) - 1)
                for p, q in zip(sp.points, got):
                    p.co = (*q, 1)
                o = bpy.data.objects.new("vein", c_)
                o.data.materials.append(BLUE)
                s.collection.objects.link(o)
                made.append(o)
            if full > 0.0:
                for at, long, n in ((a, 4.4, 3), (b, 2.2, 1), (c, 1.5, 1)):
                    for i in range(n):
                        q, up = on(at + V((dice.uniform(-0.7, 0.7), dice.uniform(-0.8, 0.8), 0)))
                        if q:
                            size = long * dice.uniform(0.55, 1.1) * born(dice)
                            made.append(spike(q, V((sign * 0.3 + dice.uniform(-0.5, 0.5), -0.9 + dice.uniform(-0.3, 0.3), 0.7)), size, 0.16 * size + 0.12, dice.random() * 6))
        if full > 0:
            for i in range(20):  # the back of the hand and the wrist, the longest there
                u = dice.random()
                q, up = on(wrist + V((dice.uniform(-3.0, 3.0), -7.5 * u + 2.0, 0)))
                if q:
                    size = dice.uniform(2.6, 8.5) * born(dice)
                    made.append(spike(q, V((sign * 0.3 + dice.uniform(-0.8, 0.8), 0.35 - 1.3 * u + dice.uniform(-0.3, 0.3), 0.7)), size, 0.13 * size + 0.15, dice.random() * 6))
            for i in range(26):  # and out of the ground round it
                a = dice.random() * math.tau
                size = dice.uniform(2.0, 7.5) * born(dice)
                at = V((wrist.x + math.cos(a) * dice.uniform(7, 10), wrist.y - 7 + math.sin(a) * dice.uniform(9, 13), FLOOR))
                made.append(spike(at, V((math.cos(a) * 1.1, math.sin(a) * 1.1, 0.7)), size, 0.16 * size + 0.15, a))
    sick.inputs[1].default_value = 0.65 * lit
    lamp_.data.energy = 9000 * share


lamp_ = lamp("POINT", (0, -40, FLOOR + 12), 0, (0.1, 0.5, 1.0))
eye.data.angle = math.radians(60)
eye.location = V((0, -7, 17))
eye.rotation_euler = (V((0, -41, FLOOR)) - eye.location).to_track_quat("-Z", "Y").to_euler()
FPS, LONG = 30, 7.5  # of the film


def way(sec):
    """The share at this second: his fingers turn blue, then it breaks out."""
    ease = lambda u: u * u * (3 - 2 * u)  # noqa: E731
    return 0.5 * ease(min(1.0, max(0.0, (sec - 0.6) / 2.7))) + 0.5 * min(1.0, max(0.0, (sec - 3.3) / 4.0))


if words[1] == "film":
    todo = [(f, way(f / FPS)) for f in range(int(words[2]), int(LONG * FPS), int(words[3]))]
else:
    todo = [(i, float(share)) for i, share in enumerate(words[1:])]
masks = "mask" in words
if masks:
    s.use_nodes = False
    s.render.film_transparent = True
    s.render.image_settings.color_mode = "RGBA"
    s.cycles.samples = 8
    for o in bpy.data.objects:
        if o.type == "MESH" and o.data.materials and o.data.materials[0] == GROUND:
            o.is_shadow_catcher = True
for i, share in todo:
    grow(share)
    s.frame_set(i)
    s.render.filepath = f"{out}/{'over_' if masks else ''}{i:04d}.png"
    bpy.ops.render.render(write_still=True)
