"""How they lie on each level, each in another way, and what fell out of their hands."""
import math
import random

import kit

UP = (0, 1, 0)


def rime(k, spots):
    """Hoarfrost on what looks up."""
    for x, y, z, r in spots:
        k.lathe((x, y, z), [(-0.03, r), (0.012, r * 0.85), (0.03, r * 0.3), (0.034, 0.002)], "frost", n=9)


def kneels(k, who):
    """He sat down on his heels to rest, and froze."""
    import things
    things.person(k, who, {"hips": (0, 0.31, -0.06), "chest": (0.0, 0.7, 0.05), "neck": (0.0, 0.89, 0.13), "head": (0.03, 0.96, 0.24),
                           "elbowL": (0.36, 0.5, 0.18), "handL": (0.1, 0.36, 0.34), "elbowR": (-0.36, 0.5, 0.16), "handR": (-0.13, 0.32, 0.36),
                           "kneeL": (0.18, 0.12, 0.33), "footL": (0.15, 0.1, -0.05), "toeL": (0.15, 0.05, -0.18), "kneeR": (-0.18, 0.12, 0.33), "footR": (-0.15, 0.1, -0.05), "toeR": (-0.15, 0.05, -0.18)},
                  (0, -0.12, 1), (0.1, -0.75, 1))
    rime(k, ((0.03, 1.13, 0.2, 0.1), (0.24, 0.84, 0.03, 0.09), (-0.24, 0.84, 0.03, 0.09), (0.17, 0.2, 0.26, 0.06)))


def curled(k, who):
    """On his side, his knees drawn up, as one sleeps in the cold."""
    import things
    things.person(k, who, {"hips": (-0.06, 0.2, 0.16), "chest": (0.0, 0.22, -0.26), "neck": (0.07, 0.2, -0.45), "head": (0.17, 0.17, -0.55),
                           "elbowL": (0.32, 0.36, -0.2), "handL": (0.42, 0.2, -0.38), "elbowR": (0.3, 0.09, -0.22), "handR": (0.46, 0.07, -0.44),
                           "kneeL": (0.3, 0.3, 0.05), "footL": (0.16, 0.22, 0.38), "toeL": (0.26, 0.2, 0.46), "kneeR": (0.32, 0.1, 0.12), "footR": (0.1, 0.09, 0.42), "toeR": (0.2, 0.07, 0.52)},
                  (1, 0, 0), (1, -0.1, 0.35))
    rime(k, ((-0.05, 0.42, -0.2, 0.1), (-0.08, 0.36, 0.14, 0.1), (0.14, 0.33, -0.56, 0.09)))


def crawls(k, who):
    """He dragged himself on, one leg stayed behind."""
    import things
    things.person(k, who, {"hips": (0, 0.17, 0.12), "chest": (0.02, 0.2, -0.28), "neck": (0.04, 0.22, -0.48), "head": (0.05, 0.24, -0.62),
                           "elbowL": (-0.27, 0.1, -0.62), "handL": (-0.12, 0.06, -0.94), "elbowR": (0.42, 0.09, -0.4), "handR": (0.36, 0.06, -0.72),
                           "kneeL": (-0.38, 0.12, 0.22), "footL": (-0.3, 0.09, 0.6), "toeL": (-0.38, 0.06, 0.7), "kneeR": (0.14, 0.11, 0.54), "footR": (0.16, 0.09, 0.95), "toeR": (0.2, 0.06, 1.06)},
                  (0, -1, 0), (0.15, -0.5, -1), lost={"r": "shin"}, more=[((0.15, 0.08, 0.6), 0.22)])


def hugs(k, who):
    """Against a wall, his arms round his knees."""
    import things
    things.person(k, who, {"hips": (0, 0.17, 0.0), "chest": (0.0, 0.56, 0.08), "neck": (0.0, 0.75, 0.14), "head": (0.03, 0.81, 0.25),
                           "elbowL": (0.36, 0.44, 0.26), "handL": (0.07, 0.36, 0.47), "elbowR": (-0.36, 0.44, 0.24), "handR": (-0.06, 0.31, 0.49),
                           "kneeL": (0.13, 0.46, 0.33), "footL": (0.13, 0.1, 0.42), "toeL": (0.16, 0.06, 0.55), "kneeR": (-0.13, 0.45, 0.33), "footR": (-0.14, 0.1, 0.43), "toeR": (-0.18, 0.06, 0.56)},
                  (0, -0.1, 1), (0.25, -0.7, 1))
    rime(k, ((0.03, 0.99, 0.2, 0.1), (0.24, 0.72, 0.05, 0.08), (-0.24, 0.72, 0.05, 0.08), (0.13, 0.12, 0.56, 0.05)))


def reaches(k, whole):
    """The ice closed over his legs while he climbed out: one hand is still up."""
    import things
    from icemine import rubble, spike
    kit.FINE = 2.0
    if whole:
        things.person(k, "worker", {"hips": (0, 0.36, 0.05), "chest": (0.05, 0.74, -0.08), "neck": (0.08, 0.92, -0.14), "head": (0.12, 1.02, -0.2),
                                    "elbowL": (0.36, 1.02, -0.2), "handL": (0.42, 1.36, -0.3), "elbowR": (-0.3, 0.5, -0.24), "handR": (-0.36, 0.18, -0.4),
                                    "kneeL": (0.2, 0.12, 0.34), "footL": (0.2, 0.1, 0.7), "toeL": (0.2, 0.06, 0.82), "kneeR": (-0.16, 0.12, 0.36), "footR": (-0.18, 0.1, 0.72), "toeR": (-0.2, 0.06, 0.84)},
                      (0, 0.1, -1), (0.3, 0.6, -1), eyes_open=True, lies=False)
    for i, (x, z, h, dx, dz, r) in enumerate(((0.02, 0.36, 0.98, 0.0, 0.1, 0.25), (0.34, 0.2, 0.62, 0.15, 0.05, 0.18), (-0.34, 0.22, 0.74, -0.14, 0.06, 0.19), (0.1, 0.66, 0.6, 0.06, 0.2, 0.17), (-0.2, 0.62, 0.46, -0.1, 0.16, 0.15), (0.28, -0.1, 0.32, 0.2, -0.14, 0.11), (-0.12, -0.16, 0.28, -0.1, -0.2, 0.1))):
        spike(k, (x, -0.02, z), (dx, 1, dz), h if whole else 0.12 + 0.05 * (i * 5 % 4), r, "ice", n=5 + i % 2, seed=i * 2.3)
    if whole:
        rime(k, ((0.12, 1.19, -0.17, 0.1), (-0.17, 0.9, -0.06, 0.08)))
    else:
        rubble(k, [(0.3 * math.cos(i * 0.8), 0.05, 0.25 + 0.3 * math.sin(i * 0.8), 0.05 + 0.02 * (i % 3)) for i in range(9)], "ice", 1.0)
    k.lathe((0, 0, 0.25), [(-0.01, 0.001), (-0.01, 0.6), (0.02, 0.55), (0.05, 0.4), (0.07, 0.001)], "frost", n=15)


def strewn(k, n, wide, deep, mat="brassy", r=0.011, long=0.05, seed=1):
    """Empty cases."""
    dice = random.Random(seed)
    for _ in range(n):
        x, z, a = dice.uniform(-wide, wide), dice.uniform(-deep, deep), dice.uniform(0, math.tau)
        d = (math.cos(a) * long / 2, 0, math.sin(a) * long / 2)
        k.cyl((x - d[0], r, z - d[2]), (x + d[0], r, z + d[2]), r, mat, n=7)
        k.cyl((x + d[0] * 0.9, r, z + d[2] * 0.9), (x + d[0] * 1.02, r, z + d[2] * 1.02), r * 0.7, "tar", n=6)


def rifle(k):
    """It lies on its side where he let it go: his own, bent and empty."""
    first = len(k.parts)
    b = k.box
    b((0, 0.034, 0.0), (0.045, 0.028, 0.19), "iron", 0.008)
    b((0.012, 0.034, 0.32), (0.033, 0.026, 0.14), "black", 0.008)
    for i in range(4):
        b((0.012, 0.062, 0.22 + i * 0.055), (0.024, 0.003, 0.014), "tar", 0.001)
    k.cyl((0.018, 0.034, 0.44), (0.018, 0.034, 0.64), 0.014, "iron", n=10)
    k.cyl((0.018, 0.034, 0.62), (0.018, 0.034, 0.7), 0.022, "black", n=10, bevel=0.003)
    b((-0.004, 0.034, -0.3), (0.04, 0.024, 0.13), "black", 0.012)
    b((-0.02, 0.034, -0.42), (0.07, 0.027, 0.02), "tar", 0.006)
    b((-0.095, 0.032, -0.11), (0.06, 0.021, 0.03), "black", 0.008, turned=(0, -18, 0))
    b((-0.11, 0.028, 0.1), (0.075, 0.017, 0.036), "iron", 0.005, turned=(0, 14, 0))
    b((0.062, 0.034, 0.02), (0.012, 0.012, 0.12), "black", 0.004)
    b((0.03, 0.034, 0.58), (0.022, 0.006, 0.008), "black", 0.002)
    k.tube([(0.03, 0.02, 0.4), (0.2, 0.01, 0.3), (0.24, 0.01, 0.0), (0.12, 0.01, -0.22), (0.0, 0.02, -0.38)], 0.011, "brown5", n=6)
    a = math.radians(24)
    k.put(first, ((math.cos(a), 0, -math.sin(a)), UP, (math.sin(a), 0, math.cos(a))), (0, 0, 0))
    strewn(k, 14, 0.5, 0.45, seed=3)
    b((-0.34, 0.02, 0.24), (0.034, 0.017, 0.08), "black", 0.005, turned=(0, 40, 0))


def pump(k):
    """A shotgun, its red cases round it."""
    first = len(k.parts)
    b = k.box
    b((0, 0.036, 0), (0.04, 0.028, 0.14), "iron", 0.008)
    k.cyl((0.016, 0.036, 0.12), (0.016, 0.036, 0.62), 0.018, "iron", n=10)
    k.cyl((-0.022, 0.036, 0.12), (-0.022, 0.036, 0.54), 0.017, "black", n=10)
    b((-0.02, 0.036, 0.33), (0.034, 0.03, 0.09), "wood", 0.01)
    b((-0.03, 0.036, -0.2), (0.034, 0.024, 0.08), "wood", 0.01, turned=(0, 16, 0))
    b((-0.06, 0.036, -0.36), (0.056, 0.026, 0.11), "wood", 0.012, turned=(0, 8, 0))
    b((-0.074, 0.036, -0.475), (0.058, 0.027, 0.012), "tar", 0.004, turned=(0, 8, 0))
    a = math.radians(-32)
    k.put(first, ((math.cos(a), 0, -math.sin(a)), UP, (math.sin(a), 0, math.cos(a))), (0, 0, 0))
    strewn(k, 8, 0.45, 0.4, "crimson", 0.015, 0.07, seed=8)


def cases(k):
    """Where somebody stood and fired until nothing was left."""
    strewn(k, 34, 0.6, 0.5, seed=5)
    for x, z, a in ((-0.3, 0.2, 30), (0.36, -0.1, 100), (0.1, 0.36, 160)):
        k.box((x, 0.02, z), (0.034, 0.017, 0.085), "black", 0.005, turned=(0, a, 0))


def left(build, who):
    def gone(k, _=None):
        import things
        things.remains(k)
    return [(build, who), (gone, None)]


PLACES = {"soldier_kneels": left(kneels, "soldier"), "soldier_curled": left(curled, "soldier"), "soldier_crawls": left(crawls, "soldier"),
          "worker_hugs": left(hugs, "worker"), "worker_curled": left(curled, "worker"), "worker_kneels": left(kneels, "worker"),
          "frozen_low": [(reaches, True), (reaches, False)], "dropped_rifle": [(rifle,)], "dropped_shotgun": [(pump,)], "dropped_cases": [(cases,)]}
