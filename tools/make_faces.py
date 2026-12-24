"""The soldier's faces for the panel, from the sheet that Vlad sent (tools/faces/faces.jpg): python tools/make_faces.py

Across what the face does, down how badly it is hurt, the last one is dead: 92 x 68 each, as scripts/ui/hud.gd wants it.
The dark ground goes: what is dark and hangs together with the upper edge or the sides of a cell.
"""
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
W, H = 92, 68
img = cv2.imdecode(np.fromfile(ROOT / "tools/faces/faces.jpg", "uint8"), cv2.IMREAD_COLOR)
out = np.zeros((H * 6, W * 5, 4), "uint8")
for row in range(6):
    for column in range(5 if row < 5 else 1):
        y0, y1 = round(row * img.shape[0] / 6), round((row + 1) * img.shape[0] / 6)
        cell = img[y0:y1, column * 160:column * 160 + 160]
        ground = np.median(cell[4:40, 2:20].reshape(-1, 3), 0)
        like = (np.abs(cell.astype(int) - ground).max(2) < 8).astype("uint8")
        _n, which = cv2.connectedComponents(like, connectivity=4)
        edge = np.unique(np.concatenate([which[:60, 0], which[:60, -1], which[0, :30], which[0, -30:]]))
        solid = (~(np.isin(which, edge) & (like > 0))).astype("uint8")
        n, which, stats, _c = cv2.connectedComponentsWithStats(solid)  # specks of the jpeg
        solid = np.isin(which, [i for i in range(1, n) if stats[i, 4] > 150]).astype("float32")
        small = cv2.resize(cell.astype("float32") * solid[..., None], (W, H), interpolation=cv2.INTER_AREA)
        a = cv2.resize(solid, (W, H), interpolation=cv2.INTER_AREA)
        small = small / np.maximum(a, 0.01)[..., None]
        small += (small - cv2.GaussianBlur(small, (0, 0), 1.0)) * 0.6  # what the smaller size took of its sharpness
        out[row * H:row * H + H, column * W:column * W + W] = np.dstack([np.clip(small, 0, 255), (a > 0.5) * 255]).astype("uint8")
cv2.imencode(".png", out)[1].tofile(ROOT / "assets/ui/face.png")
