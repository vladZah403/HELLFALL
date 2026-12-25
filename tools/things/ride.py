"""What is seen only between two levels: the cage and who rides in it (inside Blender): see things.py, scripts/ui/ride.gd."""
import math

import things



def hoist(k):
    """The cage of the shaft, 3 metres wide. Its middle stands on the origin."""
    b, c = k.box, k.cyl
    w, top = 1.45, 3.05
    b((0, 0.0, 0), (w + 0.06, 0.05, w + 0.06), "gun", 0.015)
    for i in range(13):  # the grate of its floor
        b((-w + 0.12 + i * (2 * w - 0.24) / 12, 0.065, 0), (0.028, 0.02, w - 0.05), "steel", 0.004)
    for i in range(4):
        b((0, 0.06, -w + 0.3 + i * 0.78), (w - 0.05, 0.014, 0.02), "gun", 0.003)
    for s in (-1, 1):
        for t in (-1, 1):
            b((s * w, top / 2, t * w), (0.065, top / 2, 0.065), "rust", 0.01)
            b((s * (w - 0.02), 0.2, t * (w - 0.02)), (0.12, 0.12, 0.12), "gun", 0.02)
            b((s * (w - 0.02), top - 0.14, t * (w - 0.02)), (0.12, 0.1, 0.12), "gun", 0.02)
        for y, r in ((0.55, 0.022), (1.08, 0.032)):  # rails: at the sides and behind, the front is open
            c((s * w, y, -w), (s * w, y, w), r, "steel", n=8)
            c((s * w, y, w), (s * 0.55, y, w), r, "steel", n=8)
            c((s * w, y, -w), (s * 0.55, y, -w), r, "steel", n=8)
        for t in (-1, 1):
            c((s * 0.55, 0.05, t * w), (s * 0.55, 1.1, t * w), 0.028, "steel", n=8)
        for i in range(8):  # stripes that warn, along the floor
            for t in (-1, 1):
                b((s * (0.12 + i * 0.18), 0.0, t * (w + 0.066)), (0.05, 0.045, 0.004), "yellow", 0.001, turned=(0, 0, 0))
                b((t * (w + 0.066), 0.0, s * (0.12 + i * 0.18)), (0.004, 0.045, 0.05), "yellow", 0.001)
        c((s * w, 1.15, -w), (s * w, top - 0.2, w), 0.016, "gun", n=6)  # braces
        c((s * w, 1.15, w), (s * w, top - 0.2, -w), 0.016, "gun", n=6)
        for y in (0.35, top - 0.3):  # shoes and wheels that run on the rails of the shaft
            b((s * (w + 0.13), y, 0), (0.08, 0.16, 0.13), "gun", 0.02)
            c((s * (w + 0.2), y, -0.05), (s * (w + 0.2), y, 0.05), 0.1, "steel", n=16)
    for t in (-1, 1):
        b((0, top, t * w), (w + 0.08, 0.09, 0.07), "rust", 0.012)
        b((t * w, top, 0), (0.07, 0.09, w + 0.08), "rust", 0.012)
    for i in range(6):  # half a roof: one sees who stands below
        b((-w + 0.24 + i * 0.5, top + 0.06, 0), (0.05, 0.03, w), "gun", 0.006)
    b((0, top + 0.17, 0), (w + 0.1, 0.11, 0.16), "rust", 0.02)
    for s in (-1, 1):  # what it hangs from
        c((s * 0.34, top + 0.42, -0.07), (s * 0.34, top + 0.42, 0.07), 0.2, "steel", n=22)
        c((s * 0.34, top + 0.42, -0.1), (s * 0.34, top + 0.42, 0.1), 0.05, "gun", n=12)
        b((s * 0.34, top + 0.33, 0.1), (0.05, 0.17, 0.014), "gun", 0.006)
        b((s * 0.34, top + 0.33, -0.1), (0.05, 0.17, 0.014), "gun", 0.006)
    c((0.0, top, 0.0), (0.0, top - 0.24, 0.0), 0.014, "dark", n=6)  # the lamp
    k.lathe((0, top - 0.42, 0), [(0.2, 0.03), (0.17, 0.08), (0.06, 0.17), (0.04, 0.175), (0.05, 0.15), (0.16, 0.05)], "gun", n=20)
    k.lathe((0, top - 0.46, 0), [(0.0, 0.001), (0.015, 0.05), (0.07, 0.075), (0.13, 0.05), (0.15, 0.001)], "amber", n=14)
    b((w - 0.08, 1.35, 0.75), (0.05, 0.16, 0.1), "yellow", 0.015)  # the box with the switches
    for i, m in enumerate(("red", "lit")):
        c((w - 0.14, 1.42 - i * 0.12, 0.75), (w - 0.16, 1.42 - i * 0.12, 0.75), 0.03, m, n=10)


def rider(k):
    """He stands, the shotgun before him, two bottles of air on his back. Looks along +z."""
    things.person(k, "soldier", {"hips": (0, 0.98, 0), "chest": (0, 1.38, 0.01), "neck": (0, 1.58, 0.0), "head": (0, 1.71, 0.03),
                                 "elbowL": (0.33, 1.15, 0.02), "handL": (0.17, 1.1, 0.29), "elbowR": (-0.33, 1.13, -0.05), "handR": (-0.13, 1.0, 0.2),
                                 "kneeL": (0.15, 0.53, 0.04), "footL": (0.18, 0.09, -0.02), "toeL": (0.22, 0.05, 0.12),
                                 "kneeR": (-0.14, 0.53, 0.03), "footR": (-0.18, 0.09, -0.04), "toeR": (-0.23, 0.05, 0.1)}, (0, 0, 1), (0, -0.12, 1), eyes_open=True)
    b, c = k.box, k.cyl
    for s in (-1, 1):  # shoulders and knees of plate
        k.grown([((s * 0.2, 1.46, 0.0), (s * 0.27, 1.36, 0.0), 0.098, 0.085)], "olive", voxel=0.012, faces=500, soft=2)
        b((s * 0.262, 1.43, 0.0), (0.075, 0.01, 0.092), "drab", 0.006, turned=(0, 0, s * -38))
        c((s * 0.085, 1.15, -0.2), (s * 0.085, 1.5, -0.2), 0.062, "steel", n=18, bevel=0.012)
        c((s * 0.085, 1.5, -0.2), (s * 0.085, 1.56, -0.2), 0.03, "gun", n=12)
        for y in (1.22, 1.42):
            c((s * 0.085, y, -0.2), (s * 0.085, y + 0.035, -0.2), 0.066, "red" if y > 1.3 else "gun", n=18)
        k.tube([(s * 0.085, 1.56, -0.2), (s * 0.13, 1.62, -0.16), (s * 0.14, 1.55, -0.02), (s * 0.1, 1.45, 0.13)], 0.012, "rubber", n=6)
    b((0, 1.33, -0.145), (0.15, 0.17, 0.03), "drab", 0.02)
    b((0, 1.1, -0.16), (0.14, 0.05, 0.05), "olive", 0.015)
    # the shotgun, from his right hip up to the left
    first = len(k.parts)
    c((0, 0.02, 0.1), (0, 0.02, 0.62), 0.017, "gun", n=12)
    c((0, -0.018, 0.1), (0, -0.018, 0.56), 0.015, "gun", n=12)
    b((0, 0.0, 0.0), (0.024, 0.036, 0.13), "steel", 0.008)
    b((0, -0.02, 0.33), (0.03, 0.028, 0.1), "wood", 0.012)
    b((0, -0.045, -0.24), (0.021, 0.042, 0.14), "wood", 0.014, turned=(-10, 0, 0))
    for i in range(5):
        c((0.028, 0.0, -0.08 + i * 0.036), (0.05, 0.0, -0.08 + i * 0.036), 0.011, "red", n=8)
    yaw, up = math.radians(48), math.radians(14)
    way = (math.sin(yaw) * math.cos(up), math.sin(up), math.cos(yaw) * math.cos(up))
    side = (math.cos(yaw), 0.0, -math.sin(yaw))
    over = tuple(way[(i + 1) % 3] * side[(i + 2) % 3] - way[(i + 2) % 3] * side[(i + 1) % 3] for i in range(3))
    k.put(first, (side, over, way), (-0.12, 1.02, 0.23))


PLACES = {"hoist": [(hoist,)], "rider": [(rider,)]}
