"""The people who worked in the complex (inside Blender), after Vlad's sheets: dock worker, foreman, security guard, medic, hazmat, welder.
One body in the blocks of trooper.py and scientist.py; ROLES says what each wears. fallen() lays them down by their joints."""
import math

from mathutils import Vector as V
from scientist import fist, wings
from trooper import bar, block, frame, hole, stained, stump, visage

UP, AHEAD = (0, 1, 0), (0, 0, 1)
PLAIN = ((1, 0, 0), UP, AHEAD)
BEHIND = ((-1, 0, 0), UP, (0, 0, -1))
ROLES = {  # paint of the sleeves, trousers, body, gloves, boots, knees; bare: the forearms; band: what shines on the cuffs
    "worker": {"arm": "safety5", "leg": "safety5", "body": "safety5", "glove": "tar", "boot": "black", "knee": "iron", "bare": True, "band": "chrome"},
    "foreman": {"arm": "navy5", "leg": "navy5", "body": "navy5", "glove": "brown5", "boot": "brown5", "knee": "brown5", "bare": False, "band": "chrome"},
    "guard": {"arm": "navy5", "leg": "navy5", "body": "navy5", "glove": "tar", "boot": "black", "knee": "iron", "bare": True, "band": None},
    "medic": {"arm": "white5", "leg": "slate5", "body": "teal5", "glove": "tar", "boot": "brown5", "knee": "teal5", "bare": False, "band": "teal5"},
    "hazmat": {"arm": "ivory5", "leg": "ivory5", "body": "ivory5", "glove": "tar", "boot": "sun5", "knee": "iron", "bare": False, "band": None},
    "welder": {"arm": "safety5", "leg": "safety5", "body": "safety5", "glove": "brown5", "boot": "tar", "knee": "iron", "bare": False, "band": None},
}


def around(lon, h, wide, deep):
    """A place on the trunk: its frame and where it is; lon in degrees from the front."""
    a = math.radians(lon)
    return ((math.cos(a), 0, -math.sin(a)), UP, (math.sin(a), 0, math.cos(a))), V((math.sin(a) * wide, h, math.cos(a) * deep))


def badge(k, f, at, s=1.0):
    """The red sign of the workers with its white mark."""
    f = tuple(V(q) for q in f)
    at = V(at)
    block(k, f, at, (0.036 * s, 0.036 * s, 0.005), "crimson", 0.003, 0.94, 0.15)
    p = lambda u, v, d: tuple(at + f[0] * u * s + f[1] * v * s + f[2] * d)  # noqa: E731
    for a, b in (((-0.02, 0.016), (-0.008, -0.02)), ((-0.008, -0.02), (0.022, 0.004)), ((0.022, 0.004), (-0.002, 0.012))):
        d = V((b[0] - a[0], b[1] - a[1], 0)).normalized() * 0.0045
        k.loft([[p(q[0] - d.y, q[1] + d.x, z), p(q[0] + d.y, q[1] - d.x, z), p(q[0] + d.y, q[1] - d.x, z + 0.003), p(q[0] - d.y, q[1] + d.x, z + 0.003)] for q, z in ((a, 0.0045), (b, 0.0045))], "white5", 0.0)


def cross(k, f, at, s, mat="cross5"):  # green, as on the medkits: the red one belongs to the Red Cross
    f, at = tuple(V(q) for q in f), V(at)
    a, b = 0.0145 * s, 0.043 * s
    k.loft([[tuple(at + f[0] * u + f[1] * v + f[2] * d) for u, v in ((-a, -b), (a, -b), (a, -a), (b, -a), (b, a), (a, a), (a, b), (-a, b), (-a, a), (-b, a), (-b, -a), (-a, -a))] for d in (-0.004, 0.005)], mat, 0.0)


# ---------- the limbs ----------

def sleeve(k, r, shoulder, elbow, front, x, whole=True):
    top = shoulder + (shoulder - elbow).normalized() * 0.062
    bar(k, top, shoulder.lerp(elbow, 1.04 if whole else 0.84), front, [(0.0, 0.034, 0.04), (0.07, 0.06, 0.066), (0.2, 0.077, 0.083), (0.35, 0.077, 0.082), (0.8, 0.066, 0.069), (1.0, 0.06, 0.063)], r["arm"], 0.008, 0.52)
    f = frame(shoulder, elbow, V(front))
    out = f[0] if f[0].dot(V(shoulder)) * x > 0 else -f[0]
    at = shoulder.lerp(elbow, 0.36)
    side = (f[2] * -1 if out.dot(f[0]) > 0 else f[2], f[1], out)
    if r["name"] in ("worker", "foreman", "welder"):
        badge(k, side, at + out * 0.077, 0.95)
    elif r["name"] == "guard":
        block(k, side, at + out * 0.076, (0.042, 0.05, 0.006), "crimson", 0.004, 0.9, 0.3)
        wings(k, side, at + out * 0.084, 0.62)
    elif r["name"] == "medic":
        block(k, side, shoulder.lerp(elbow, 0.22) + out * 0.074, (0.064, 0.082, 0.02), "white5", 0.007, 0.8, 0.3)
        cross(k, side, shoulder.lerp(elbow, 0.22) + out * 0.096, 0.85)
    elif r["name"] == "hazmat":
        block(k, side, at + out * 0.076, (0.03, 0.03, 0.004), "sun5", 0.002, 0.95, 0.3)
        block(k, side, at + out * 0.081, (0.012, 0.012, 0.003), "black", 0.001, 0.9, 0.3)
    if r["name"] == "foreman":  # the reflecting bands
        bar(k, shoulder.lerp(elbow, 0.62), shoulder.lerp(elbow, 0.8), front, [(0.0, 0.072, 0.076), (1.0, 0.071, 0.074)], "safety5", 0.003, 0.52)


def forearm(k, r, elbow, hand, front, x, back, whole=True):
    skin = r["bare"]
    bar(k, elbow.lerp(hand, -0.12), elbow.lerp(hand, 0.45 if skin else 0.86), front, [(0.0, 0.05, 0.053), (0.1, 0.061, 0.064), (0.25, 0.066, 0.068), (0.85, 0.06, 0.062), (1.0, 0.055, 0.057)], r["arm"], 0.007, 0.52)
    if skin:
        bar(k, elbow.lerp(hand, 0.34), elbow.lerp(hand, 0.47), front, [(0.0, 0.064, 0.066), (0.15, 0.069, 0.071), (0.85, 0.069, 0.071), (1.0, 0.062, 0.064)], r["arm"], 0.004, 0.52)
        if r["band"]:
            bar(k, elbow.lerp(hand, 0.385), elbow.lerp(hand, 0.43), front, [(0.0, 0.0715, 0.0735), (1.0, 0.0715, 0.0735)], r["band"], 0.002, 0.52)
        bar(k, elbow.lerp(hand, 0.42), elbow.lerp(hand, 0.84), front, [(0.0, 0.05, 0.052), (0.3, 0.052, 0.054), (1.0, 0.038, 0.036)], "face", 0.006, 0.52)
    elif r["name"] == "medic":
        f = frame(elbow, hand, V(back))
        block(k, f, elbow.lerp(hand, 0.5) + f[2] * 0.06, (0.052, 0.09, 0.02), "white5", 0.007, 0.76, 0.3)
    if not whole:
        return
    long = 0.2 if r["name"] in ("welder", "hazmat") else 0.12
    way = (hand - elbow).normalized()
    bar(k, hand - way * long, hand + way * 0.015, front, [(0.0, 0.058, 0.06), (0.16, 0.06, 0.062), (0.8, 0.046, 0.046), (1.0, 0.036, 0.034)], r["glove"], 0.005, 0.54)
    first = len(k.parts)
    fist(k, hand, way, back, x)
    gloved(k, first, r["glove"])


def gloved(k, first, mat):
    """The bare hand of scientist.py in a glove."""
    for o in k.parts[first:]:
        k.repaint(o, mat)


def leg(k, r, hip, knee, foot, ahead, gone):
    bar(k, hip, hip.lerp(knee, 0.84 if gone == "shin" else 1.05), ahead, [(0.0, 0.098, 0.112), (0.25, 0.106, 0.114), (0.8, 0.088, 0.094), (1.0, 0.08, 0.086)], r["leg"], 0.009, 0.52)
    f = frame(hip, knee, V(ahead))
    if r["name"] in ("foreman", "guard", "medic"):  # pockets
        for x in (-1, 1):
            block(k, (f[2] * -x, f[1], f[0] * x), hip.lerp(knee, 0.56) + f[0] * x * 0.095, (0.05, 0.06, 0.016), r["leg"], 0.005, 0.88, 0.12)
    if gone == "shin":
        return
    bar(k, knee, knee.lerp(foot, 0.8), ahead, [(0.0, 0.077, 0.083), (0.12, 0.084, 0.09), (0.5, 0.08, 0.087, 0.0, -0.006), (0.9, 0.077, 0.081), (1.0, 0.072, 0.076)], r["leg"], 0.008, 0.52)
    f = frame(knee, foot, V(ahead))
    block(k, f, knee + f[2] * 0.084 - f[1] * 0.004, (0.064, 0.084, 0.026), r["knee"], 0.008, 0.68, 0.32)
    block(k, f, knee + f[2] * 0.107 - f[1] * 0.004, (0.038, 0.05, 0.01), r["knee"], 0.004, 0.8, 0.3)
    if r["band"] in ("chrome",):
        bar(k, knee.lerp(foot, 0.56), knee.lerp(foot, 0.66), ahead, [(0.0, 0.085, 0.091, 0, -0.004), (1.0, 0.083, 0.088, 0, -0.004)], "chrome", 0.003, 0.52)


def boot(k, r, ankle, way, up):
    """High, of one colour, a dark sole."""
    way, up = V(way).normalized(), V(up)
    up = (up - way * up.dot(way)).normalized()
    x = up.cross(way)
    foot = V(ankle) - up * 0.11
    p = lambda u, h, d: tuple(foot + x * u + up * h + way * d)  # noqa: E731
    mat = r["boot"]
    bar(k, foot + up * 0.25, foot + up * 0.1, way, [(0.0, 0.074, 0.08), (0.15, 0.078, 0.084), (1.0, 0.066, 0.074)], mat, 0.006, 0.54)
    k.loft([[p(-w, 0.0, d), p(w, 0.0, d), p(w, 0.034, d), p(-w, 0.034, d)] for d, w in ((-0.108, 0.048), (-0.08, 0.064), (0.0, 0.058), (0.115, 0.073), (0.18, 0.063), (0.21, 0.038))], "tar", 0.005)
    k.loft([[p(-w * 0.8, 0.032, d), p(w * 0.8, 0.032, d), p(w, 0.032 + (h - 0.032) * 0.45, d), p(w * 0.72, h, d), p(-w * 0.72, h, d), p(-w, 0.032 + (h - 0.032) * 0.45, d)] for d, w, h in ((-0.1, 0.05, 0.12), (-0.05, 0.06, 0.16), (0.035, 0.058, 0.145), (0.095, 0.064, 0.106), (0.155, 0.062, 0.086), (0.197, 0.04, 0.06))], mat, 0.006)
    for d, h in ((0.055, 0.138), (0.084, 0.117)):
        k.box((0, 0, 0), (0.03, 0.005, 0.006), "iron", 0.002)
        k.put(len(k.parts) - 1, (tuple(x), tuple(up), tuple(way)), p(0, h, d))


# ---------- the trunk, standing ----------

def trunk(k, r, neck=True):
    who = r["name"]
    top = lambda h: (0, h, 0)  # noqa: E731
    bar(k, top(1.0), top(0.8), AHEAD, [(0.0, 0.182, 0.132), (0.3, 0.194, 0.142), (0.68, 0.168, 0.13), (1.0, 0.075, 0.095)], r["leg"], 0.01, 0.6)
    bar(k, top(1.52), top(0.96), AHEAD, [(0.0, 0.1, 0.07), (0.09, 0.17, 0.1), (0.17, 0.2, 0.118), (0.3, 0.208, 0.136), (0.68, 0.18, 0.128), (1.0, 0.182, 0.134)], r["body"], 0.01, 0.58)
    bar(k, top(1.585), top(1.485), AHEAD, [(0.0, 0.08, 0.082), (0.3, 0.09, 0.09), (1.0, 0.118, 0.09)], {"medic": "teal5", "worker": "tar", "guard": "tar", "welder": "brown5"}.get(who, r["body"]), 0.006)
    if neck:
        bar(k, top(1.63), top(1.5), AHEAD, [(0.0, 0.054, 0.058), (1.0, 0.06, 0.064)], "tar" if who in ("hazmat", "welder") else "face", 0.004)
    # the belt and what hangs on it
    belt = "brown5" if who in ("foreman", "welder") else "black"
    bar(k, top(1.035), top(0.97), AHEAD, [(0.0, 0.188, 0.14), (0.15, 0.197, 0.149), (0.85, 0.197, 0.149), (1.0, 0.188, 0.14)], belt, 0.005, 0.62)
    block(k, PLAIN, (0, 1.003, 0.154), (0.046, 0.034, 0.01), "chrome", 0.005, 0.88, 0.14)
    block(k, PLAIN, (0, 1.003, 0.163), (0.028, 0.018, 0.005), "iron", 0.003, 0.9, 0.1)
    for lon in {"worker": (58, 128), "foreman": (52, -52, 84), "guard": (48, -48, 80, -80, 125, -125), "medic": (50, -50, 82, -82, 130), "hazmat": (60, -60), "welder": (-70, 100)}[who]:
        f, at = around(lon, 0.985, 0.202, 0.162)
        block(k, f, at, (0.042, 0.062, 0.032), belt, 0.007, 0.9, 0.16)
        block(k, f, at + V((0, 0.034, 0)) + V(f[2]) * 0.024, (0.044, 0.026, 0.014), belt, 0.005, 0.92, 0.12)
        k.cyl(tuple(at + V((0, 0.018, 0)) + V(f[2]) * 0.034), tuple(at + V((0, 0.018, 0)) + V(f[2]) * 0.046), 0.008, "chrome", n=6, bevel=0.002)
    OUTFITS[who](k)


def straps(k, mat, buckle="iron", wide=0.024, at=0.1):
    """Two over the shoulders, down to the belt before and behind."""
    for s in (1, -1):
        for x in (-1, 1):
            k.loft([[(x * (a + u * wide), h, s * (d + e)) for u, e in ((-1, 0), (1, 0), (1, 0.014), (-1, 0.014))] for h, d, a in ((1.03, 0.137, at - 0.005), (1.2, 0.132, at), (1.36, 0.136, at + 0.004), (1.46, 0.112, at + 0.01), (1.522, 0.05, at + 0.012), (1.532, -0.004, at + 0.012))], mat, 0.004)
            block(k, PLAIN if s > 0 else BEHIND, (x * at, 1.3, s * 0.152), (wide * 1.25, 0.017, 0.006), buckle, 0.003, 0.9, 0.1)


def of_worker(k):
    straps(k, "tar")
    k.loft([[(-0.006, h, z), (0.006, h, z), (0.006, h, z + 0.006), (-0.006, h, z + 0.006)] for h, z in ((1.05, 0.131), (1.33, 0.135), (1.46, 0.1))], "tar", 0.001)
    for x in (-1, 1):
        block(k, PLAIN, (x * 0.052, 1.37, 0.136), (0.03, 0.032, 0.006), "safety5", 0.003, 0.94, 0.08)
    bar(k, (0, 1.2, 0), (0, 1.165, 0), AHEAD, [(0.0, 0.19, 0.1395), (1.0, 0.188, 0.1385)], "chrome", 0.002, 0.58)
    badge(k, BEHIND, (0, 1.36, -0.138), 1.5)


def of_foreman(k):
    # the vest: open at the neck, two bright bands round it
    bar(k, (0, 1.4, 0), (0, 0.95, 0), AHEAD, [(0.0, 0.212, 0.146), (0.3, 0.212, 0.15), (0.75, 0.202, 0.15), (1.0, 0.212, 0.158)], "safety5", 0.008, 0.6)
    for s in (1, -1):
        for x in (-1, 1):
            k.loft([[(x * (a + u * 0.052), h, s * (d + e)) for u, e in ((-1, 0), (1, 0), (1, 0.018), (-1, 0.018))] for h, d, a in ((1.36, 0.136, 0.125), (1.46, 0.112, 0.128), (1.525, 0.05, 0.13), (1.538, -0.004, 0.13))], "safety5", 0.005)
            k.loft([[(x * (a + u * 0.017), h, s * (d + e)) for u, e in ((-1, 0), (1, 0), (1, 0.006), (-1, 0.006))] for h, d, a in ((1.2, 0.151, 0.12), (1.36, 0.154, 0.125), (1.46, 0.13, 0.128), (1.53, 0.066, 0.13), (1.555, -0.004, 0.13))], "chrome", 0.002)
    for h in (1.2, 1.06):
        bar(k, (0, h + 0.019, 0), (0, h - 0.019, 0), AHEAD, [(0.0, 0.212, 0.1555), (1.0, 0.213, 0.1575)], "chrome", 0.002, 0.6)
    k.box((0, 1.15, 0.157), (0.006, 0.2, 0.003), "navy5", 0.001)
    for x in (-1, 1):
        block(k, PLAIN, (x * 0.115, 1.125, 0.162), (0.052, 0.045, 0.01), "safety5", 0.004, 0.92, 0.1)
        block(k, PLAIN, (x * 0.115, 1.158, 0.17), (0.054, 0.014, 0.006), "safety5", 0.003, 0.92, 0.1)
    block(k, PLAIN, (0.128, 1.36, 0.172), (0.027, 0.058, 0.018), "moss", 0.005, 0.9, 0.1)  # the radio
    block(k, PLAIN, (0.128, 1.38, 0.19), (0.018, 0.018, 0.003), "black", 0.002, 0.9, 0.1)
    k.cyl((0.145, 1.41, 0.17), (0.147, 1.5, 0.166), 0.006, "black", n=6)
    badge(k, BEHIND, (0, 1.33, -0.158), 1.9)


def armour(k, mat, deep=0.0):
    """Plates before and behind."""
    outline = ((-0.72, -1), (0.72, -1), (1, -0.7), (1, 0.4), (0.7, 1), (-0.7, 1), (-1, 0.4), (-1, -0.7))
    for s in (1, -1):
        k.loft([[(u * w, 1.27 + v * h, s * d) for u, v in outline] for w, h, d in ((0.19, 0.19, 0.08), (0.198, 0.196, 0.13), (0.192, 0.19, 0.162 + deep), (0.166, 0.166, 0.178 + deep))], mat, 0.01)
        for x in (-1, 1):
            k.loft([[(x * (0.118 + u * 0.034), h, s * (d + e)) for u, e in ((-1, 0), (1, 0), (1, 0.022), (-1, 0.022))] for h, d in ((1.42, 0.148), (1.485, 0.116), (1.53, 0.06), (1.542, -0.004))], mat, 0.006)


def of_guard(k):
    armour(k, "tar")
    for s, f in ((1, PLAIN), (-1, BEHIND)):
        block(k, f, (0, 1.36, s * 0.181), (0.122, 0.034, 0.007), "black", 0.004, 0.96, 0.08)
        k.words("SECURITY", (0, 1.36, s * 0.1895), 0.054, "eyeball", face=(0, 0, s), deep=0.001)
        for h in (1.27, 1.22):
            block(k, f, (0, h, s * 0.181), (0.14, 0.012, 0.005), "black", 0.002, 0.96, 0.05)
    for x in (-0.1, 0, 0.1):
        block(k, PLAIN, (x, 1.15, 0.19), (0.04, 0.052, 0.02), "black", 0.006, 0.88, 0.14)
        block(k, PLAIN, (x, 1.18, 0.207), (0.042, 0.02, 0.008), "tar", 0.004, 0.92, 0.1)
    block(k, BEHIND, (-0.13, 1.43, -0.19), (0.026, 0.05, 0.016), "black", 0.004, 0.9, 0.1)
    k.cyl((0.135, 1.47, -0.19), (0.137, 1.62, -0.19), 0.006, "black", n=6)


def of_medic(k):
    armour(k, "white5")
    for x in (-1, 1):
        block(k, PLAIN, (x * 0.062, 1.13, 0.18), (0.056, 0.05, 0.012), "white5", 0.005, 0.86, 0.2)
    cross(k, PLAIN, (0, 1.33, 0.184), 1.35)
    block(k, PLAIN, (0.12, 1.36, 0.182), (0.022, 0.032, 0.004), "eyeball", 0.002, 0.95, 0.08)
    k.box((0.12, 1.367, 0.1875), (0.011, 0.013, 0.0015), "iris", 0.0)
    # the pack: three bottles below, its cross above
    block(k, BEHIND, (0, 1.27, -0.235), (0.14, 0.19, 0.06), "white5", 0.014, 0.88, 0.16)
    block(k, BEHIND, (0, 1.4, -0.285), (0.13, 0.055, 0.022), "white5", 0.009, 0.9, 0.14)
    cross(k, BEHIND, (0, 1.4, -0.31), 0.95)
    for x in (-0.07, 0, 0.07):
        k.cyl((x, 1.13, -0.31), (x, 1.25, -0.31), 0.028, "crimson", n=10, bevel=0.004)
        k.cyl((x, 1.248, -0.31), (x, 1.275, -0.31), 0.02, "chrome", n=10, bevel=0.003)
        k.cyl((x, 1.165, -0.31), (x, 1.18, -0.31), 0.0295, "iron", n=10)
    block(k, PLAIN, (0, 0.985, 0.165), (0.04, 0.03, 0.008), "tar", 0.004, 0.9, 0.1)


def of_hazmat(k):
    straps(k, "tar", "iron", 0.022, 0.105)
    bar(k, (0, 1.32, 0), (0, 1.282, 0), AHEAD, [(0.0, 0.212, 0.144), (1.0, 0.211, 0.144)], "tar", 0.003, 0.58)
    block(k, PLAIN, (0, 1.3, 0.15), (0.034, 0.03, 0.01), "iron", 0.004, 0.88, 0.14)
    for x, h in ((-0.145, 1.13), (0.145, 1.37)):
        block(k, PLAIN, (x, h, 0.134), (0.026, 0.026, 0.014), "sun5", 0.002, 0.95, 0.3)
        block(k, PLAIN, (x, h, 0.15), (0.012, 0.012, 0.003), "black", 0.001, 0.9, 0.3)
    block(k, BEHIND, (0, 1.29, -0.165), (0.14, 0.17, 0.03), "tar", 0.008, 0.92, 0.12)
    tanks(k, "sun5", "black", 0.066)


def tanks(k, mat, band, r):
    for x in (-0.072, 0.072):
        k.lathe((x, 0, -0.245), [(1.1, 0.02), (1.11, r * 0.8), (1.14, r), (1.42, r), (1.455, r * 0.75), (1.475, 0.026), (1.51, 0.022), (1.51, 0.001), (1.1, 0.001)], mat, 0.004, n=12)
        for h in (1.19, 1.36):
            k.cyl((x, h, -0.245), (x, h + 0.03, -0.245), r * 1.05, band, n=12, bevel=0.002)
        k.cyl((x, 1.5, -0.245), (x, 1.53, -0.245), 0.03, "iron", n=8, bevel=0.003)
    k.tube([(-0.072, 1.52, -0.245), (-0.1, 1.6, -0.2), (-0.13, 1.56, -0.08), (-0.1, 1.5, 0.08)], 0.012, "tar", n=8)


def of_welder(k):
    # the leather apron, to the knees, and its straps
    k.loft([[(-w, h, z), (w, h, z), (w * 1.02, h, z - 0.05), (w * 0.99, h, z + 0.012 - 0.05), (w * 0.8, h, z + 0.014), (-w * 0.8, h, z + 0.014), (-w * 0.99, h, z + 0.012 - 0.05), (-w * 1.02, h, z - 0.05)] for h, w, z in ((0.9, 0.2, 0.158), (1.0, 0.196, 0.158), (1.15, 0.176, 0.146), (1.33, 0.142, 0.15), (1.42, 0.12, 0.132))], "brown5", 0.005)
    straps(k, "brown5", "chrome", 0.018, 0.098)
    block(k, PLAIN, (0, 1.24, 0.162), (0.07, 0.05, 0.006), "brown5", 0.003, 0.95, 0.08)
    bar(k, (0, 1.03, 0), (0, 0.98, 0), AHEAD, [(0.0, 0.203, 0.171), (1.0, 0.203, 0.173)], "black", 0.004, 0.62)
    block(k, PLAIN, (0, 1.005, 0.18), (0.04, 0.032, 0.008), "chrome", 0.004, 0.88, 0.14)
    block(k, BEHIND, (0, 1.29, -0.16), (0.13, 0.15, 0.025), "brown5", 0.008, 0.92, 0.12)
    tanks(k, "slate5", "crimson", 0.062)


OUTFITS = {"worker": of_worker, "foreman": of_foreman, "guard": of_guard, "medic": of_medic, "hazmat": of_hazmat, "welder": of_welder}


# ---------- the heads, round the middle of the skull ----------

def ears(k):
    for x in (-1, 1):
        block(k, ((0, 0, x), UP, (x, 0, 0)), (x * 0.09, -0.012, -0.012), (0.017, 0.028, 0.01), "face", 0.004, 0.7)


def hair(k, mat="hair5"):
    k.loft([[(-w * 0.62, h, z0), (w * 0.62, h, z0), (w, h, z0 * 0.5), (w, h, z1), (-w, h, z1), (-w, h, z0 * 0.5)] for h, w, z0, z1 in ((-0.07, 0.056, -0.084, -0.045), (-0.01, 0.084, -0.106, -0.02), (0.05, 0.09, -0.112, 0.03))], mat, 0.006)


def cups(k, mat):
    """Over the ears."""
    for x in (-1, 1):
        bar(k, (x * 0.092, -0.014, 0.0), (x * 0.14, -0.014, 0.0), AHEAD, [(0.0, 0.05, 0.046), (0.55, 0.05, 0.046), (1.0, 0.038, 0.034)], mat, 0.007)
        bar(k, (x * 0.138, -0.014, 0.0), (x * 0.148, -0.014, 0.0), AHEAD, [(0.0, 0.026, 0.023), (1.0, 0.022, 0.019)], "iron", 0.003)


def hard_hat(k, mat, lamp=False):
    k.lathe((0, 0, 0), [(0.05, 0.09), (0.05, 0.12), (0.09, 0.119), (0.13, 0.103), (0.158, 0.07), (0.17, 0.03), (0.171, 0.001), (0.15, 0.001), (0.1, 0.09), (0.05, 0.09)], mat, 0.006, n=12)
    k.put(len(k.parts) - 1, ((1, 0, 0), UP, (0, 0, 1.12)), (0, 0, -0.004))
    k.loft([[(math.sin(a) * q * 0.93, h, math.cos(a) * q * (1.24 if math.cos(a) > 0 else 1.04)) for a in (math.tau * i / 16 for i in range(16))] for h, q in ((0.044, 0.126), (0.046, 0.146), (0.056, 0.146), (0.062, 0.124))], mat, 0.003)  # the brim
    for x in (-0.045, 0, 0.045):  # ribs over the top
        k.loft([[(x + u * 0.0095, h + v * 0.012, z) for u, v in ((-1, -1), (1, -1), (0.8, 1), (-0.8, 1))] for z, h in ((-0.118, 0.09), (-0.08, 0.142), (0.0, 0.168 if x == 0 else 0.157), (0.07, 0.146), (0.112, 0.1))], mat, 0.003)
    if lamp:
        bar(k, (0, 0.092, 0), (0, 0.066, 0), AHEAD, [(0.0, 0.119, 0.133), (1.0, 0.122, 0.136)], "black", 0.003, 0.62)
        block(k, PLAIN, (0, 0.085, 0.142), (0.04, 0.026, 0.014), "chrome", 0.004, 0.9, 0.12)
        block(k, PLAIN, (0, 0.085, 0.156), (0.026, 0.017, 0.006), "lampglass", 0.002, 0.9, 0.05)
    k.tube([(-0.098, 0.045, 0.02), (-0.088, -0.06, 0.03), (-0.04, -0.138, 0.05), (0.04, -0.138, 0.05), (0.088, -0.06, 0.03), (0.098, 0.045, 0.02)], 0.0055, "tar", n=6)  # under the chin


def goggles(k, glass, rim="black", tall=0.026, at=0.004, far=0.008):
    k.loft([[(u * 0.078, at + v * (tall + 0.008), z + far - abs(u) * 0.03) for u, v in ((-1, -0.6), (-0.6, -1), (0.6, -1), (1, -0.6), (1, 0.6), (0.6, 1), (-0.6, 1), (-1, 0.6))] for z in (0.09, 0.117)], rim, 0.005)
    k.loft([[(u * 0.066, at + v * tall * 0.82, z + far - abs(u) * 0.027) for u, v in ((-1, -0.6), (-0.6, -1), (0.6, -1), (1, -0.6), (1, 0.6), (0.6, 1), (-0.6, 1), (-1, 0.6))] for z in (0.112, 0.121)], glass, 0.003)
    bar(k, (0, at + 0.012, -0.004), (0, at - 0.012, -0.004), AHEAD, [(0.0, 0.0925 + far * 0.6, 0.098 + far * 0.6), (1.0, 0.0925 + far * 0.6, 0.098 + far * 0.6)], rim, 0.003, 0.6)


def beard(k):
    k.loft([[(-w, h, 0.02), (w, h, 0.02), (w * 0.96, h, 0.058), (n, h, z), (-n, h, z), (-w * 0.96, h, 0.058)] for h, w, n, z in ((-0.158, 0.03, 0.02, 0.09), (-0.145, 0.052, 0.034, 0.112), (-0.1, 0.075, 0.042, 0.114), (-0.066, 0.085, 0.043, 0.109), (-0.02, 0.088, 0.075, 0.05))], "brown5", 0.006)
    k.box((0, -0.058, 0.111), (0.036, 0.008, 0.007), "brown5", 0.003)
    k.box((0, -0.081, 0.114), (0.024, 0.0032, 0.003), "brow", 0.001)


def head(k, r, at, up, look, awake=False):
    first = len(k.parts)
    up, look = V(up).normalized(), V(look)
    look = (look - up * look.dot(up)).normalized()
    who = r["name"]
    if who == "hazmat":  # a hood, a wide window, the mask with its filters
        k.lathe((0, 0, -0.004), [(-0.17, 0.09), (-0.12, 0.112), (-0.02, 0.124), (0.07, 0.122), (0.125, 0.096), (0.158, 0.05), (0.166, 0.001), (-0.17, 0.001)], "ivory5", 0.008, n=10)
        k.put(len(k.parts) - 1, ((1, 0, 0), UP, (0, 0, 1.06)), (0, 0, -0.006))
        k.loft([[(u * 0.088, 0.024 + v * 0.062, z - abs(u) * 0.04) for u, v in ((-1, -0.5), (-0.62, -1), (0.62, -1), (1, -0.5), (1, 0.55), (0.62, 1), (-0.62, 1), (-1, 0.55))] for z in (0.1, 0.138)], "tar", 0.007)
        k.loft([[(u * 0.074, 0.026 + v * 0.048, z - abs(u) * 0.036) for u, v in ((-1, -0.5), (-0.62, -1), (0.62, -1), (1, -0.5), (1, 0.55), (0.62, 1), (-0.62, 1), (-1, 0.55))] for z in (0.13, 0.144)], "amber5", 0.004)
        block(k, PLAIN, (0, -0.072, 0.13), (0.046, 0.045, 0.034), "tar", 0.008, 0.66, 0.3)
        k.cyl((0, -0.076, 0.155), (0, -0.08, 0.182), 0.022, "iron", n=10, bevel=0.003)
        for x in (-1, 1):
            k.cyl((x * 0.045, -0.08, 0.13), (x * 0.09, -0.1, 0.16), 0.032, "black", n=10, bevel=0.005)
            k.cyl((x * 0.088, -0.099, 0.158), (x * 0.097, -0.103, 0.164), 0.024, "iron", n=10, bevel=0.003)
    elif who == "welder":  # the mask is down
        visage(k, False, False, False)
        k.lathe((0, 0, 0), [(0.03, 0.09), (0.03, 0.113), (0.09, 0.112), (0.13, 0.094), (0.156, 0.05), (0.162, 0.001), (0.03, 0.001)], "black", 0.006, n=12)
        hair(k, "brown5")
        k.loft([[(-w, h, 0.01), (-w * 0.98, h, 0.075), (-w * 0.6, h, z), (w * 0.6, h, z), (w * 0.98, h, 0.075), (w, h, 0.01), (w * 0.9, h, 0.0), (-w * 0.9, h, 0.0)] for h, w, z in ((-0.185, 0.05, 0.11), (-0.165, 0.086, 0.14), (-0.06, 0.112, 0.158), (0.05, 0.12, 0.156), (0.11, 0.112, 0.138), (0.15, 0.08, 0.1))], "slate5", 0.009)
        block(k, PLAIN, (0, 0.022, 0.158), (0.07, 0.036, 0.012), "black", 0.005, 0.94, 0.12)
        block(k, PLAIN, (0, 0.022, 0.17), (0.055, 0.022, 0.004), "amber5", 0.002, 0.96, 0.06)
        for x in (-1, 1):
            k.cyl((x * 0.112, 0.045, 0.005), (x * 0.136, 0.045, 0.005), 0.027, "iron", n=8, bevel=0.004)
    else:
        visage(k, who == "foreman", awake, False)
        if who == "worker":
            ears(k)
            hair(k, "brown5")
            goggles(k, "glass5")
            hard_hat(k, "sun5", True)
        elif who == "foreman":
            hair(k, "brown5")
            beard(k)
            cups(k, "moss")
            hard_hat(k, "white5")
        elif who == "guard":
            hair(k, "tar")
            goggles(k, "black", "tar", 0.018, 0.004, 0.006)
            k.lathe((0, 0, 0), [(0.026, 0.09), (0.026, 0.108), (0.08, 0.113), (0.122, 0.104), (0.142, 0.07), (0.148, 0.001), (0.026, 0.001)], "navy5", 0.006, n=12)
            k.put(len(k.parts) - 1, ((1, 0, 0), UP, (0, 0, 1.08)), (0, 0, -0.004))
            k.loft([[(-w, h, z), (w, h, z), (w, h + 0.01, z), (-w, h + 0.01, z)] for z, w, h in ((0.09, 0.09, 0.034), (0.14, 0.083, 0.026), (0.182, 0.055, 0.012))], "navy5", 0.004)
            k.lathe((0, 0, 0), [(0.143, 0.014), (0.155, 0.01), (0.155, 0.001), (0.143, 0.001)], "navy5", 0.002, n=8)
            wings(k, ((1, 0, 0), (0, 0.98, -0.2), (0, 0.2, 0.98)), (0, 0.078, 0.122), 0.95)
            cups(k, "tar")
        else:  # the medic: a helmet, goggles pushed up
            k.lathe((0, 0, 0), [(0.03, 0.09), (0.03, 0.12), (0.075, 0.122), (0.12, 0.108), (0.15, 0.076), (0.162, 0.034), (0.164, 0.001), (0.03, 0.001)], "teal5", 0.007, n=12)
            k.put(len(k.parts) - 1, ((1, 0, 0), UP, (0, 0, 1.12)), (0, 0, -0.004))
            bar(k, (0, 0.05, -0.08), (0, -0.07, -0.07), AHEAD, [(0.0, 0.103, 0.05), (1.0, 0.096, 0.05)], "teal5", 0.007, 0.62)
            goggles(k, "ice5", "teal5", 0.026, 0.068, 0.03)
            cups(k, "teal5")
            k.tube([(-0.09, -0.02, 0.03), (-0.08, -0.08, 0.04), (-0.035, -0.138, 0.055), (0.035, -0.138, 0.055), (0.08, -0.08, 0.04), (0.09, -0.02, 0.03)], 0.006, "teal5", n=6)
    k.put(first, tuple(tuple(a * 1.08) for a in (up.cross(look), up, look)), tuple(at))


# ---------- all of it ----------

def fallen(k, who, at, front, look=None, lost=None, awake=False, wound=None, more=()):
    """As in trooper.py: the joints, which way the chest looks, what is lost, where the wound is."""
    r = {**ROLES[who], "name": who}
    v = {n: V(p) for n, p in at.items()}
    lost = lost or {}
    spine = (v["chest"] - v["hips"]).normalized()
    front = V(front)
    front = (front - spine * front.dot(spine)).normalized()
    side = spine.cross(front)
    to = lambda x, y, z: v["hips"] + side * x + spine * (y - 0.94) + front * z  # noqa: E731
    cuts, later, tails = [], [], []
    for q, x in (("L", 1), ("R", -1)):
        shoulder, elbow, hand = to(x * 0.222, 1.415, 0), v["elbow" + q], v["hand" + q]
        gone = lost.get(q)
        if gone == "arm":
            cuts.append((to(x * 0.255, 1.37, 0), side * x - spine * 0.7, 0.068))
        else:
            later.append((sleeve, r, shoulder, elbow, front, x, gone != "fore"))
            if gone == "fore":
                cuts.append((shoulder.lerp(elbow, 0.86), elbow - shoulder, 0.058))
            else:
                back = front if abs((hand - elbow).normalized().dot(front)) < 0.85 else spine
                later.append((forearm, r, elbow, hand, front, x, back, gone != "hand"))
                if gone == "hand":
                    cuts.append((elbow.lerp(hand, 0.86), hand - elbow, 0.046))
        hip, knee, foot = to(x * 0.095, 0.88, 0), v["knee" + q], v["foot" + q]
        gone = lost.get(q.lower())
        if not gone:
            tails.append([hip.lerp(knee, u) for u in (-0.1, 0.3, 0.64, 0.93)])
        if gone == "leg":
            cuts.append((to(x * 0.088, 0.84, 0), -spine, 0.094))
            continue
        a, b = (knee - hip).normalized(), (foot - knee).normalized()
        ahead = (a - b) if (a - b).length > 0.25 else front
        later.append((leg, r, hip, knee, foot, ahead, gone))
        if gone == "shin":
            cuts.append((hip.lerp(knee, 0.86), knee - hip, 0.078))
        elif gone == "foot":
            cuts.append((knee.lerp(foot, 0.8), foot - knee, 0.066))
        else:
            later.append((boot, r, foot, v["toe" + q] - foot, knee - foot))
    if lost.get("head"):
        cuts.append((to(0, 1.57, 0), spine, 0.058))
    stained(cuts, [*more, *([(wound[0], wound[1] * 2.4), (V(wound[0]) - spine * 0.2 + side * 0.06, wound[1] * 1.6)] if wound else [])])
    for build, *rest in later:
        build(k, *rest)
    if who == "welder" and len(tails) == 2:  # the apron goes on over his legs
        rows = []
        for t in range(4):
            a, b = tails[0][t], tails[1][t]
            across = a - b
            wide = min(across.length / 2, 0.2) + 0.085
            across.normalize()
            down = sum(((q[min(t + 1, 3)] - q[max(t - 1, 0)]) for q in tails), V((0, 0, 0))).normalized()
            out = across.cross(-down).normalized()
            if out.dot(front if t < 2 else rows_out) < 0:
                out = -out
            rows_out = out
            mid = (a + b) / 2 + out * 0.118
            rows.append([tuple(mid + across * wide * u + out * d) for u, d in ((-1, -0.05), (-0.8, 0.0), (0.8, 0.0), (1, -0.05), (1, -0.035), (0.8, 0.016), (-0.8, 0.016), (-1, -0.035))])
        k.loft(rows, "brown5", 0.004)
    first = len(k.parts)
    trunk(k, r, not lost.get("head"))
    k.put(first, (tuple(side), tuple(spine), tuple(front)), tuple(v["hips"] - spine * 0.94))
    if not lost.get("head"):
        head(k, r, v["head"], v["head"] - v["neck"], look or front, awake)
    for p, way, thick in cuts:
        stump(k, p, way, thick)
    if wound:
        hole(k, *wound, side)


def limb(k, who, what, a, b, c=None, up=(0, 1, 0)):
    r = {**ROLES[who], "name": who}
    a, b = V(a), V(b)
    cut = (a, a - b, 0.055 if what == "arm" else 0.074)
    stained([cut])
    if what == "arm":
        forearm(k, r, a, b, up, 1, up)
    else:
        bar(k, a, a.lerp(b, 0.8), up, [(0.0, 0.077, 0.083), (0.5, 0.08, 0.087), (1.0, 0.072, 0.076)], r["leg"], 0.008, 0.52)
        boot(k, r, b, V(c) - b, a - b)
    stump(k, *cut)


def rolled(k, who, at, up, look):
    """The head of one of them, by itself."""
    up = V(up).normalized()
    cut = (V(at) - up * 0.15, -up, 0.058)
    stained([cut])
    head(k, {**ROLES[who], "name": who}, at, up, look)
    bar(k, V(at) - up * 0.06, V(at) - up * 0.15, look, [(0.0, 0.054, 0.058), (1.0, 0.056, 0.06)], "face", 0.004)
    stump(k, *cut)


def standing(k, who):
    """Only to look at, beside Vlad's sheet."""
    fallen(k, who, {"hips": (0, 0.94, 0), "chest": (0, 1.34, 0), "neck": (0, 1.55, 0), "head": (0, 1.69, 0.012),
                    "elbowL": (0.33, 1.15, 0.0), "handL": (0.37, 0.87, 0.07), "elbowR": (-0.33, 1.15, 0.0), "handR": (-0.37, 0.87, 0.07),
                    "kneeL": (0.13, 0.49, 0.03), "footL": (0.16, 0.11, 0.0), "toeL": (0.19, 0.11, 0.2), "kneeR": (-0.13, 0.49, 0.03), "footR": (-0.16, 0.11, 0.0), "toeR": (-0.19, 0.11, 0.2)}, AHEAD, awake=True)


# ---------- what they had in their hands ----------

def beside(k, who, at, turn):
    """On the floor."""
    first = len(k.parts)
    if who == "worker":  # a wrench
        k.box((0, 0.014, 0), (0.017, 0.01, 0.13), "chrome", 0.004)
        for z, s in ((0.155, 1), (-0.15, -1)):
            k.box((0, 0.014, z - s * 0.01), (0.036, 0.013, 0.022), "chrome", 0.005)
            for x in (-1, 1):
                k.box((x * 0.028, 0.014, z + s * 0.022), (0.011, 0.013, 0.02), "chrome", 0.004, turned=(0, x * s * -12, 0))
    elif who == "foreman":  # his clipboard
        k.box((0, 0.008, 0), (0.115, 0.006, 0.16), "brown5", 0.003)
        k.box((0.004, 0.0155, 0.008), (0.098, 0.0015, 0.134), "eyeball", 0.0)
        for i in range(6):
            k.box((-0.01, 0.0175, -0.08 + i * 0.034), (0.07 - 0.012 * (i % 3), 0.0008, 0.0035), "iron", 0.0)
        k.box((0, 0.02, -0.145), (0.042, 0.007, 0.018), "chrome", 0.003)
    elif who == "guard":  # his baton
        k.cyl((0, 0.021, -0.26), (0, 0.021, 0.2), 0.019, "tar", n=10, bevel=0.004)
        k.cyl((0, 0.021, 0.08), (0, 0.021, 0.21), 0.023, "black", n=10, bevel=0.004)
    elif who == "medic":  # a bottle and a bandage
        k.cyl((-0.06, 0.03, -0.05), (-0.06, 0.03, 0.08), 0.028, "crimson", n=10, bevel=0.004)
        k.cyl((-0.06, 0.03, 0.08), (-0.06, 0.03, 0.105), 0.019, "chrome", n=10, bevel=0.003)
        k.cyl((0.07, 0.035, -0.03), (0.07, 0.035, 0.04), 0.034, "white5", n=12, bevel=0.004)
        k.box((0.11, 0.004, 0.08), (0.028, 0.0025, 0.12), "white5", 0.001, turned=(0, 24, 0))
    elif who == "hazmat":  # a syringe with something green
        k.cyl((0, 0.024, -0.08), (0, 0.024, 0.08), 0.021, "brine", n=10, bevel=0.002)
        for z in (-0.088, 0.086):
            k.cyl((0, 0.024, z - 0.008), (0, 0.024, z + 0.008), 0.0245, "chrome", n=10, bevel=0.002)
        k.cyl((0, 0.024, 0.09), (0, 0.022, 0.17), 0.004, "chrome", n=6)
        k.cyl((0, 0.024, -0.095), (0, 0.024, -0.15), 0.007, "chrome", n=6)
        k.cyl((0, 0.024, -0.148), (0, 0.024, -0.156), 0.021, "iron", n=10, bevel=0.002)
    else:  # his torch, the hose still on it
        k.box((0, 0.024, -0.05), (0.018, 0.018, 0.07), "iron", 0.005)
        k.cyl((0, 0.03, 0.0), (0.0, 0.03, 0.12), 0.012, "brassy", n=8, bevel=0.002)
        k.cyl((0, 0.03, 0.115), (0.0, 0.014, 0.165), 0.014, "chrome", r2=0.007, n=8, bevel=0.002)
        k.tube([(0, 0.022, -0.115), (0.03, 0.014, -0.2), (0.12, 0.013, -0.22), (0.16, 0.013, -0.14)], 0.011, "crimson", n=8)
    a = math.radians(turn)
    k.put(first, ((math.cos(a), 0, -math.sin(a)), UP, (math.sin(a), 0, math.cos(a))), at)
