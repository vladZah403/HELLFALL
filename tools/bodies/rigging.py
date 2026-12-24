"""Finds the bones of a figure by itself: what the sculptor puts into one place moves together, so that is a bone.

A figure is made in many poses; of every part a few points are kept, and from how they move it is seen which of them are
one bone, which hang between two, and which go their own way (hands, jaws, the hem of a robe).
"""
import numpy as np

from clay import Clay

V = np.array
SAME, NEAR, MIXED = 0.012, 0.035, 0.03  # metres a point may be off to belong to a bone, to one that is close, to two


class Marked(Clay):
    """It remembers where each part was put, and points of it."""
    def __init__(self, materials):
        super().__init__(materials)
        self.places, self.marks = [], []
        self._own = None

    def _add(self, f, mat, kind, middle, radius):
        own, self._own = self._own, None
        points = own if own is not None else V(middle, float) + np.vstack([np.zeros(3), np.eye(3) * 0.05])
        if self.place:
            points = points @ self.place[0].T + self.place[1]
        elif own is None:
            points = points[:1]
        self.marks.append((points, own is not None and len(points) == 2))
        self.places.append(self.place)
        return super()._add(f, mat, kind, middle, radius)

    def limb(self, a, b, *more, **kw):
        self._own = V([a, b], float)
        return super().limb(a, b, *more, **kw)

    def ball(self, c, r, mat, kind="soft", rot=None):
        axes = np.diag(np.broadcast_to(V(r, float), 3)) @ (np.eye(3) if rot is None else rot.T)
        self._own = V(c, float) + np.vstack([np.zeros(3), axes, -axes])
        return super().ball(c, r, mat, kind, rot)


def fit(a, b, weight=None, scaled=False):
    """The turn, size and shift that bring the points a (n, 3) to b (k, n, 3): for each of the k."""
    w = np.ones(len(a)) if weight is None else weight
    w = w / w.sum()
    ma, mb = w @ a, np.einsum("n,kni->ki", w, b)
    da, db = a - ma, b - mb[:, None]
    h = np.einsum("n,ni,knj->kij", w, da, db)
    u, s, vt = np.linalg.svd(h)
    d = np.sign(np.linalg.det(np.einsum("kji,klj->kil", vt, u)))
    fix = np.stack([np.ones_like(d), np.ones_like(d), d], 1)
    r = np.einsum("kji,kj,klj->kil", vt, fix, u)
    size = np.clip((s * fix).sum(1) / max(1e-9, (w * (da ** 2).sum(1)).sum()), 0.6, 1.5) if scaled else np.ones(len(b))
    m = r * size[:, None, None]
    return m, mb - np.einsum("kij,j->ki", m, ma)


def move(bone, a):
    return np.einsum("kij,nj->kni", bone[0], a) + bone[1][:, None]


def off(bone, a, b):
    return np.linalg.norm(move(bone, a) - b, axis=2).max()


def bones(bind, poses, whole=False, slack=1.0):
    """`bind`, `poses`: figures (Marked) in the pose of the mesh and in all others.
    Returns the bones: (turn, shift) of each in every pose, seen from the bind pose; and for each part what carries its
    two ends: [(bone, share), ...]. `whole`: a limb is never bent; `slack`: how generous it is with what stretches."""
    count = len(bind.parts)
    assert all(len(p.parts) >= count for p in poses), "a pose has fewer parts than the bind pose"
    found, carries = [], [[None, None] for _ in range(count)]

    def add(bone):
        for i, b in enumerate(found):
            if np.abs(b[0] - bone[0]).max() < 0.004 and np.abs(b[1] - bone[1]).max() < 0.004:
                return i
        found.append(bone)
        return len(found) - 1

    def rel(get, i):
        r0, s0 = get(bind)[i]
        r = np.stack([get(p)[i][0] @ r0.T for p in poses])
        return r, np.stack([get(p)[i][1] for p in poses]) - np.einsum("kij,j->ki", r, s0)
    nodes = []  # (part, which end or None, points at rest, points in every pose)
    for i, (points, ends) in enumerate(bind.marks):
        now = np.stack([p.marks[i][0] for p in poses])
        for e in ((0, 1) if ends and not whole else (None,)):
            nodes.append((i, e, points if e is None else points[e:e + 1], now if e is None else now[:, e:e + 1]))
    seats, homes = {}, {}
    for i in range(count):
        if bind.places[i] is not None:
            seats[i] = add(rel(lambda c: c.places, i))
    for i in range(count):
        if i not in seats and bind.homes[i] is not None:
            homes[i] = add(rel(lambda c: c.homes, i))

    def give(node, shares):
        for e in ((0, 1) if node[1] is None else (node[1],)):
            carries[node[0]][e] = shares
    left = []
    for node in nodes:
        i, _e, a, b = node
        if i in seats and off(found[seats[i]], a, b) < 0.03 and (_e is None or off(found[seats[i]], a, b) < SAME):
            give(node, [(seats[i], 1.0)])
            continue
        errors = [off(f, a, b) for f in found]
        best = int(np.argmin(errors)) if errors else -1
        if best >= 0 and errors[best] < SAME:
            give(node, [(best, 1.0)])
        elif i in homes and errors[homes[i]] < NEAR * slack:
            give(node, [(homes[i], 1.0)])
        elif best >= 0 and errors[best] < NEAR * slack and not whole:
            give(node, [(best, 1.0)])
        else:
            pair = None
            if found and not whole:
                at = np.stack([move(f, a) for f in found])
                for x in range(len(found)):
                    for y in range(x):
                        d = at[x] - at[y]
                        w = np.clip(((b - at[y]) * d).sum() / max(1e-9, (d * d).sum()), 0, 1)
                        far = np.linalg.norm(at[y] + w * d - b, axis=2).max()
                        if far < MIXED * slack and (pair is None or far < pair[0]):
                            pair = far, [(x, float(w)), (y, float(1 - w))]
            if pair:
                give(node, pair[1])
            else:
                left.append(node)
    # the rest: those that keep their distance to each other are one bone
    body = fit(np.vstack([m[0] for m in bind.marks]), np.concatenate([np.stack([p.marks[i][0] for p in poses]) for i in range(count)], 1))

    def solve(group):
        a, b = np.vstack([n[2] for n in group]), np.concatenate([n[3] for n in group], 1)
        m = a.mean(0)
        near = body if not found else min(found[:seat_count] or [body], key=lambda f: np.linalg.norm(move(f, a) - b, axis=2).mean())
        guess = V([m, m, m]) + np.eye(3) * 0.1  # only what the points leave open is taken from its neighbour
        bg = b.mean(1)[:, None] + np.einsum("kij,nj->kni", near[0] / np.cbrt(np.linalg.det(near[0]))[:, None, None], np.eye(3) * 0.1)
        w = np.concatenate([np.ones(len(a)), np.full(3, 0.02 * len(a))])
        return fit(np.vstack([a, guess]), np.concatenate([b, bg], 1), w, whole and len(a) > 6)
    seat_count = len(found)
    if slack > 1.0 and left:  # legs that stretch: what is left goes with the bone it fits best
        wrong = [[np.linalg.norm(move(f, n[2]) - n[3], axis=2).mean() for f in found] for n in left]
        print("bones: %d ends stretch, at most %.3f m on the average" % (len(left), max(map(min, wrong))))
        for node, far in zip(left, wrong):
            give(node, [(int(np.argmin(far)), 1.0)])
        left = []
    while left:
        group, rest = [left[0]], left[1:]
        for node in sorted(rest, key=lambda n: np.linalg.norm(n[2].mean(0) - left[0][2].mean(0))):
            trial = group + [node]
            bone = solve(trial)
            if all(off(bone, n[2], n[3]) < (0.02 if whole else 0.015) for n in trial):
                group = trial
        ids = {id(n) for n in group}
        left = [n for n in left if id(n) not in ids]
        k = add(solve(group))
        for node in group:
            give(node, [(k, 1.0)])
    used = sorted({k for ends in carries for e in ends for k, _w in e})
    new = {k: n for n, k in enumerate(used)}
    carries = [[[(new[k], w) for k, w in e] for e in ends] for ends in carries]
    return [found[k] for k in used], carries


def joined(some, spots, room=0.05):
    """Which bones meet: there is a point near both that they carry alike. `spots`: the middle of what each carries."""
    n = len(some)
    out = np.eye(n, dtype=bool)
    for i in range(n):
        for j in range(i):
            d, s = some[i][0] - some[j][0], some[i][1] - some[j][1]
            mid = (spots[i] + spots[j]) / 2
            m = np.einsum("kij,kil->jl", d, d) / len(d) + np.eye(3) * 0.002
            x = np.linalg.solve(m, -np.einsum("kij,ki->j", d, s) / len(d) + 0.002 * mid)
            out[i, j] = out[j, i] = np.sqrt((np.linalg.norm(d @ x + s, axis=1) ** 2).mean()) < room
    return out


def shares(c, carries, count, p):
    """For every point p: how much each bone would carry it if it belonged to a part; (parts, points, bones) is too much
    to keep, so it comes part by part: number, distance, shares."""
    for i, (f, _m, kind) in enumerate(c.parts):
        if kind == "paint":
            continue
        first, last = np.zeros(count), np.zeros(count)
        for to, e in ((first, carries[i][0]), (last, carries[i][1])):
            for k, w in e:
                to[k] += w
        points, ends = c.marks[i]
        t = np.zeros(len(p))
        if ends:
            ab = points[1] - points[0]
            t = np.clip((p - points[0]) @ ab / max(1e-9, ab @ ab), 0, 1)
        yield i, f(p), first * (1 - t)[:, None] + last * t[:, None]


def weights(c, carries, some, p):
    """How much each bone carries every corner, and which part is nearest to it."""
    n = len(some)
    spots = np.zeros((n, 3))
    much = np.zeros(n)
    for i, (points, _e) in enumerate(c.marks):
        for ends in carries[i]:
            for k, w in ends:
                spots[k] += w * points.mean(0)
                much[k] += w
    spots /= np.maximum(much, 1e-9)[:, None]
    meets = joined(some, spots)
    parts = list(shares(c, carries, n, p))
    d = np.stack([q[1] for q in parts])
    best = d.argmin(0)
    low = d.min(0)
    out, main = np.zeros((len(p), n)), np.zeros((len(p), n))
    for k, (_i, far, own) in enumerate(parts):
        main[best == k] = own[best == k]
        out = np.maximum(out, np.exp(-np.maximum(0, far - low) / 0.012)[:, None] * own)
    out *= meets[main.argmax(1)]
    out[out < 0.05] = 0
    small = np.sort(out, 1)[:, -4:-3] if n > 4 else 0
    out[out < small] = 0
    return out / out.sum(1)[:, None], V([q[0] for q in parts])[best], spots
