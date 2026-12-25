"""What lamps throw on the floor (Lamps, "pattern"): python tools/make_patterns.py -> assets/patterns/*.png"""
from pathlib import Path

import numpy as np
from PIL import Image

N = 256
y, x = (np.mgrid[0:N, 0:N] + 0.5) / N * 2 - 1
r, a = np.hypot(x, y), np.arctan2(y, x)
soft = lambda v, wide: np.clip(v / wide + 0.5, 0, 1)  # noqa: E731
fan = soft(np.cos(5 * a + 1.6 * r) + 0.15, 0.25) * soft(r - 0.16, 0.05)  # five bent blades and the hub
fan = np.maximum(fan, soft(r - 0.88, 0.03)) * soft(0.98 - r, 0.04)
bars = np.minimum(soft(np.abs((x * 4) % 1 - 0.5) * -1 + 0.38, 0.08), soft(np.abs((y * 4) % 1 - 0.5) * -1 + 0.38, 0.08)) * soft(0.96 - r, 0.06)
out = Path(__file__).resolve().parent.parent / "assets/patterns"
out.mkdir(exist_ok=True)
for name, light in (("fan", fan), ("grate", bars)):
    Image.fromarray((np.dstack([0.06 + 0.94 * light] * 3) * 255).astype("uint8")).save(out / f"{name}.png")
