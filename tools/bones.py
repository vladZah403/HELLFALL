"""Joints and poses for the figures of figures.py. A shape is made once, standing at rest; a pose says where the
joints are, and what belongs to a bone goes along with it.

Metres; x to the right of who looks at the figure, y up, z to the front. Both sides are kept in lists: the one
at -x first. Angles are (yaw, pitch, roll, twist) in degrees: a positive yaw turns to +x, a positive pitch leans
forward, a positive roll lifts the side at +x, twist turns round the own axis before everything else.
"""
from math import cos, pi, sin

import numpy as np

from clay import turn

V = np.array
SIDES = (-1, 1)


def rot(yaw=0.0, pitch=0.0, roll=0.0, twist=0.0):
    return turn("y", yaw) @ turn("x", pitch) @ turn("z", roll) @ turn("y", twist)


def unit(v):
    v = V(v, float)
    return v / max(np.linalg.norm(v), 1e-9)


def axes(way, hinge):
    """How a bone along `way` is turned that bends round `hinge`."""
    u = unit(way)
    x = unit(hinge - u * (hinge @ u))
    return np.stack([x, u, np.cross(x, u)], 1)


def hinge(a, b, c):
    """The axis of the joint b between a and c."""
    u = unit(c - a)
    out = b - a - u * ((b - a) @ u)
    return np.cross(unit(out), u)


def bend(a, c, l1, l2, to):
    """Bones of the lengths l1 and l2 from a to c, the joint between them points to `to`: the joint, the end, the axis."""
    d = c - a
    n = np.linalg.norm(d)
    u = unit(d)
    n = min(max(n, abs(l1 - l2) * 1.02), (l1 + l2) * 0.998)
    x = (l1 * l1 - l2 * l2 + n * n) / (2 * n)
    out = unit(to - u * (to @ u))
    return a + u * x + out * max(0.0, l1 * l1 - x * x) ** 0.5, a + u * n, np.cross(out, u)


def slerp(a, b, t):
    r = a.T @ b
    angle = np.arccos(np.clip((np.trace(r) - 1) / 2, -1, 1))
    if angle < 1e-4:
        return a
    x, y, z = V((r[2, 1] - r[1, 2], r[0, 2] - r[2, 0], r[1, 0] - r[0, 1])) / (2 * sin(angle))
    k = V([[0, -z, y], [z, 0, -x], [-y, x, 0]])
    return a @ (np.eye(3) + sin(angle * t) * k + (1 - cos(angle * t)) * (k @ k))


def blend(a, b, t):
    """Between two poses."""
    if isinstance(a, dict):
        return {k: blend(a[k], b[k], t) for k in a}
    if isinstance(a, list):
        return [blend(x, y, t) for x, y in zip(a, b)]
    if isinstance(a, np.ndarray) and a.shape == (3, 3):
        return slerp(a, b, t)
    return a + (b - a) * t


def keyed(keys, t):
    """`keys`: (time, pose) in order."""
    for (t0, a), (t1, b) in zip(keys, keys[1:]):
        if t <= t1:
            return blend(a, b, (t - t0) / (t1 - t0))
    return keys[-1][1]




def stride(phase, duty, ahead, behind, high):
    """A foot in its cycle: how far to the front, how high, and 0..1 through its time on the ground or 1..2 in the air."""
    u = phase % 1.0
    if u < duty:
        k = u / duty
        return ahead + (behind - ahead) * k, 0.0, k
    k = (u - duty) / (1 - duty)
    return behind + (ahead - behind) * k * k * (3 - 2 * k), high * sin(pi * k ** 0.85), 1 + k


class Body:
    """One who goes on two legs. At rest: the middle of its joints; what has two sides is given for the one at +x."""

    def __init__(self, hips, chest, head, hip, knee, ankle, shoulder, elbow, wrist, toe=None):
        self.hips0, self.chest0, self.head0 = V(hips, float), V(chest, float), V(head, float)
        both = lambda q: [V(q, float) * (s, 1, 1) for s in SIDES]  # noqa: E731
        self.leg0 = [both(q) for q in (hip, knee, ankle) + ((toe,) if toe is not None else ())]
        self.arm0 = [both(q) for q in (shoulder, elbow, wrist)]

    def pose(self, hips, pelvis=(0, 0), chest=(0, 0), skull=(0, 0), foot=None, sole=None, knee=None, shank=None, hand=None, reach=None, elbow=None, flat=None, gape=0.0, fire=1.0, spine=0.0, neck=0.0):
        """Places and ways of limbs are given as (x, y, z) in the room, or as ("hips" or "chest", x, y, z) if they go along
        with that; one for each side. A joint whose way is not given bends as it does at rest. `spine`, `neck`: how much
        further they bend forward than what they join."""
        if knee is None:
            knee = [("hips", *self._out(self.leg0, j)) for j in (0, 1)]
        if elbow is None:
            elbow = [("chest", *self._out(self.arm0, j)) for j in (0, 1)]
        full = lambda a: V(tuple(a) + (0.0,) * (4 - len(a)), float)  # noqa: E731
        p = {"hips": V(hips, float), "pelvis": full(pelvis), "chest": full(chest), "skull": full(skull), "gape": gape, "fire": fire, "spine": spine, "neck": neck}
        frame = {"hips": self.pelvis(p), "chest": self.trunk(p)}

        def place(q):
            if isinstance(q[0], str):
                r, shift = frame[q[0]]
                m = self.hips0 if q[0] == "hips" else self.chest0
                return r @ (m + V(q[1:], float)) + shift
            return V(q, float)

        def way(q):
            return frame[q[0]][0] @ V(q[1:], float) if isinstance(q[0], str) else V(q, float)

        def turned(q):
            return frame[q[0]][0] @ rot(*q[1:]) if q and isinstance(q[0], str) else rot(*q)
        for name, value, what in (("foot", foot, place), ("sole", sole, turned), ("knee", knee, way), ("shank", shank, way),
                                  ("hand", hand, place), ("reach", reach, way), ("elbow", elbow, way), ("flat", flat, way)):
            if value is not None:
                p[name] = [what(q) for q in value]
        return p

    @staticmethod
    def _out(limb, j):
        a, b, c = (q[j] for q in limb[:3])
        u = unit(c - a)
        return unit(b - a - u * ((b - a) @ u))

    def pelvis(self, p):
        r = rot(*p["pelvis"])
        return r, p["hips"] - r @ self.hips0

    def trunk(self, p):
        """The chest: it bends over the hips."""
        r = rot(*p["chest"])
        spine = slerp(rot(*p["pelvis"]), r, 0.5) @ turn("x", p["spine"])
        return r, p["hips"] + spine @ (self.chest0 - self.hips0) - r @ self.chest0

    def skull(self, p):
        r, shift = self.trunk(p)
        at, was = r @ self.chest0 + shift, r
        r = rot(*p["skull"])
        at = at + slerp(was, r, 0.4) @ turn("x", p["neck"]) @ (self.head0 - self.chest0)
        return r, at - r @ self.head0

    def leg(self, p, j):
        """Bones from joint to joint, each: where it was at rest, where it is now, both with their axis."""
        r, shift = self.pelvis(p)
        rest = [q[j] for q in self.leg0]
        a, end = r @ rest[0] + shift, p["foot"][j]
        long = [np.linalg.norm(q - o) for o, q in zip(rest, rest[1:])]
        h0 = hinge(*rest[:3])
        if len(rest) == 4:  # it goes on its toes
            hock = end + unit(p["shank"][j]) * long[2]
            b, c, h = bend(a, hock, long[0], long[1], p["knee"][j])
            now = [a, b, c, c + (end - hock)]
        else:
            b, c, h = bend(a, end, long[0], long[1], p["knee"][j])
            now = [a, b, c]
        return rest, now, h0, h

    def arm(self, p, j, chest=None):
        r, shift = chest or self.trunk(p)
        rest = [q[j] for q in self.arm0]
        a = r @ rest[0] + shift
        b, c, h = bend(a, p["hand"][j], np.linalg.norm(rest[1] - rest[0]), np.linalg.norm(rest[2] - rest[1]), p["elbow"][j])
        return rest, [a, b, c], hinge(*rest), h


def bone(c, i, limb):
    """What is made inside was made for the i-th bone of a limb at rest."""
    rest, now, h0, h = limb
    r = axes(now[i + 1] - now[i], h) @ axes(rest[i + 1] - rest[i], h0).T
    return c.put(r, now[i] - r @ rest[i])


def at(frame, q):
    return frame[0] @ V(q, float) + frame[1]


def between(a, b, t=0.5):
    """A frame between two others."""
    return slerp(a[0], b[0], t), a[1] * (1 - t) + b[1] * t
