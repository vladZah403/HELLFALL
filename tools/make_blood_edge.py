"""Blood that runs into his eyes, for the scene at the end of the laboratories: python tools/make_blood_edge.py
assets/ui/blood_edge.png: STAGES pictures beside each other, each with more of it; uneven stains at the edges, the middle stays clear."""
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

STAGES, W, H = 6, 320, 180
dice = np.random.default_rng(11)


def noise(cell):
    a = dice.random((H // cell + 3, W // cell + 3))
    return np.asarray(Image.fromarray((a * 255).astype("uint8")).resize(((W // cell + 3) * cell, (H // cell + 3) * cell), Image.BICUBIC), float)[:H, :W] / 255


y, x = np.mgrid[0:H, 0:W]
rough = 0.55 * noise(34) + 0.3 * noise(15) + 0.15 * noise(7) - 0.5
SPLASHES = []  # where on the edge, how large, from which stage on: gaps stay between them
for n in range(30):
    a = dice.random() * 2 * (W + H)
    where = (a, 13) if a < W else (W, a - W) if a < W + H else (a - W - H, H - 13) if a < 2 * W + H else (0, a - 2 * W - H)
    SPLASHES.append((where, dice.uniform(9, 21) * (1.35 if n % 5 == 0 else 0.95), n / 30 * 4.2, dice.uniform(0.7, 1.5)))
drops = np.zeros((H, W))
for _ in range(90):  # flecks that flew farther in
    a, b = dice.random() * W, dice.random() * H
    r = dice.uniform(1.0, 4.5)
    if max(abs(a / W * 2 - 1), abs(b / H * 2 - 1) / 0.8) > 0.6:
        drops = np.maximum(drops, np.clip(1.6 - np.hypot(x - a, (y - b) * 0.85) / r, 0, 1) * dice.uniform(0.3, 1.0))
sheet = Image.new("RGBA", (W * STAGES, H))
for i in range(STAGES):
    much = 0.1 + 0.42 * (i + 1) / STAGES
    field = np.full((H, W), -1.0)
    for (px, py), r, born, flat in SPLASHES:
        if i >= int(born):
            size = r * (0.8 + 0.07 * (i - born))
            field = np.maximum(field, 1.0 - np.hypot((x - px) / flat, (y - py) * flat) / size)
    field += rough * 1.1
    wet = (field > 0) | (drops > 1.0 - much * 1.15)
    wet = np.asarray(Image.fromarray((wet * 255).astype("uint8")).filter(ImageFilter.ModeFilter(5))) > 0
    inside = np.asarray(Image.fromarray((wet * 255).astype("uint8")).filter(ImageFilter.MinFilter(3))) > 0
    thick = np.asarray(Image.fromarray((wet * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(7)), float) / 255
    out = np.zeros((H, W, 4), "uint8")
    out[wet] = (52, 3, 6, 235)
    out[inside] = (112, 9, 12, 205)
    out[inside & (thick > 0.72)] = (84, 5, 9, 222)
    out[inside & (thick > 0.9)] = (60, 3, 7, 236)
    out[inside & (thick > 0.62) & (thick < 0.7) & (rough > 0.56)] = (176, 28, 24, 215)  # wet light
    sheet.paste(Image.fromarray(out), (i * W, 0))
sheet.save(Path(__file__).resolve().parent.parent / "assets/ui/blood_edge.png")
