"""Heavy weapons for the hand: short, thick, near the eye, in big plain parts of few colours, so that they read at a glance.
make_arms.py takes their shapes, their paint and where they stand from here; -z ahead, +y up, metres."""

from make_guns import turn

STUFF = {  # colour, rough, metal, relief, how deep
    "plate": ("7a8087", 0.5, 0, "steel", 0.7), "iron": ("33383e", 0.5, 0, "steel", 0.6), "enamel": ("7e120b", 0.36, 0, "steel", 0.3),
    "gilt": ("a5782c", 0.32, 0, "steel", 0.4), "grip": ("1a1b1e", 0.75, 0, "steel", 0.3), "cartridge": ("8c170e", 0.45, 0, "steel", 0.15),
}
PUMP = -0.318


def shotgun(c, slide):
    b, t = 0.022, -0.021  # the heights of the barrel and of the tube
    c.tube((0, b, -0.42), (0, b, -0.19), 0.0185, "iron")
    # the brake on the muzzle: a block with slots
    c.box((0, b, -0.397), (0.0265, 0.0265, 0.0215), "plate", edge=0.0065)
    c.box((0, b, -0.4185), (0.0225, 0.0225, 0.003), "iron", edge=0.004)
    c.tube((0, b, -0.4235), (0, b, -0.409), 0.0135, "hole", "paint")
    for z in (-0.4065, -0.3935):
        c.box((-0.0265, b, z), (0.0022, 0.0165, 0.0032), "hole", "paint", edge=0.0008)
        c.box((0, b + 0.0265, z), (0.0165, 0.0022, 0.0032), "hole", "paint", edge=0.0008)
    c.box((0, b, -0.3725), (0.0285, 0.0285, 0.0042), "gilt", edge=0.004)
    # the jacket of the barrel with its windows
    c.box((0, b, -0.287), (0.0225, 0.0225, 0.083), "iron", edge=0.005)
    for i in range(5):
        z = -0.348 + i * 0.03
        c.box((-0.0225, b + 0.004, z), (0.0018, 0.0085, 0.0095), "hole", "paint", edge=0.003)
        c.box((0, b + 0.0225, z), (0.0095, 0.0018, 0.0095), "hole", "paint", edge=0.003)
    c.box((0, b + 0.031, -0.392), (0.0042, 0.0075, 0.013), "iron", edge=0.0015)  # the sight
    c.ball((0, b + 0.0405, -0.394), 0.005, "gilt", "hard")
    # the tube with the shells under it
    c.tube((0, t, -0.4), (0, t, -0.19), 0.0165, "plate")
    c.tube((0, t, -0.408), (0, t, -0.388), 0.0195, "gilt")
    # the pump: a block with thick ribs
    p = PUMP + slide
    c.box((0, t - 0.002, p), (0.0285, 0.0225, 0.05), "grip", edge=0.007)
    for i in range(4):
        c.box((0, t - 0.002, p - 0.0285 + i * 0.019), (0.031, 0.025, 0.0048), "grip", edge=0.006)
    for z in (-0.05, 0.05):
        c.box((0, t - 0.002, p + z), (0.0305, 0.0245, 0.0045), "plate", edge=0.0055)
    for x in (-1, 1):
        c.box((x * 0.0245, t + 0.012, p + 0.09), (0.003, 0.005, 0.05), "plate", edge=0.001)
    # the receiver: one heavy block
    c.box((0, 0.005, -0.095), (0.0335, 0.0475, 0.108), "plate", edge=0.0075)
    c.box((0, 0.005, -0.2), (0.0375, 0.0515, 0.0075), "iron", edge=0.006)
    c.box((0, 0.005, 0.01), (0.0375, 0.0515, 0.0085), "iron", edge=0.006)
    for x in (-1, 1):  # a red field in a gilt frame on each side
        c.box((x * 0.0335, 0.0275, -0.095), (0.0035, 0.0205, 0.093), "gilt", edge=0.002)
        c.box((x * 0.0365, 0.0275, -0.095), (0.0025, 0.0165, 0.089), "enamel", edge=0.0018)
        for z in (-0.176, -0.014):
            c.ball((x * 0.0385, 0.0275, z), 0.0052, "plate", "hard")
        c.box((x * 0.0385, 0.0275, -0.062), (0.0018, 0.0028, 0.0085), "gilt", edge=0.0006)  # the letter of the game
        for z in (-0.0725, -0.0515):
            c.box((x * 0.0385, 0.0275, z), (0.0018, 0.0112, 0.0032), "gilt", edge=0.0006)
        for i in range(4):  # slots for the air
            c.box((x * 0.0388, 0.0275, -0.154 + i * 0.0135), (0.0014, 0.0095, 0.0036), "hole", "paint", edge=0.001, rot=turn("x", -24))
        c.box((x * 0.0195, 0.0525, -0.095), (0.0105, 0.0035, 0.094), "enamel", edge=0.002)
    c.box((0, 0.056, -0.095), (0.0085, 0.006, 0.098), "iron", edge=0.0015)
    for i in range(9):
        c.box((0, 0.0625, -0.179 + i * 0.021), (0.0095, 0.0042, 0.0062), "plate", edge=0.0012)
    c.box((0.0235, 0.0545, -0.108), (0.0085, 0.0035, 0.031), "hole", "paint", edge=0.001)  # where the shells fly out
    if slide < 0.035:
        c.box((0.0235, 0.0562, -0.108 + slide), (0.007, 0.002, 0.028), "plate", edge=0.001)
    # five shells at its side
    c.box((-0.0375, -0.021, -0.095), (0.005, 0.016, 0.09), "grip", edge=0.002)
    for i in range(5):
        z = -0.163 + i * 0.034
        c.tube((-0.053, -0.05, z), (-0.053, 0.0005, z), 0.0138, "cartridge")
        c.tube((-0.053, -0.001, z), (-0.053, 0.0135, z), 0.0148, "gilt")
        c.tube((-0.053, 0.013, z), (-0.053, 0.0147, z), 0.0055, "iron")
    c.box((-0.053, -0.022, -0.095), (0.0165, 0.0065, 0.0875), "iron", edge=0.0025)
    # what the shoulder holds
    c.limb((0, 0.0, 0.01), (0, -0.05, 0.12), 0.03, 0.034, "grip", "hard")


GUNS = {
    "shotgun": {
        "build": shotgun, "muzzle": (0, 0.022, -0.4215), "barrel": 0.23, "window": (0.0235, 0.058, -0.108), "butt": (0, -0.03, 0.12),
        "frames": [(0, 0, 0), (1.6, 0.012, 0), (0.9, 0.005, 0.011), (1.2, 0.003, 0.03), (1.7, 0.004, 0.05), (2.0, 0.005, 0.062)],
    },
}
HOLDS = {
    "shotgun": [("L", (0, -0.023, PUMP + 0.002), {"arm": (-0.8, -0.5, 0.35), "reach": 0.1, "lift": 24}, 1)],
}
