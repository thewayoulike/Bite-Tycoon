"""Bark, one square that repeats: red is the height of cracked bark, green the dark marks of birch, blue the slow change of tone.

Run: python tools/build-bark.py     (used by the spray material, see CityLookSetup.cs and SharedCity.shader)
"""
from pathlib import Path
import numpy as np
from PIL import Image
N = 1024; rng = np.random.default_rng(11); OUT = Path(__file__).resolve().parents[1] / "UnityComparison/Assets/Prototype/Art/CityLook/Bark.png"
fy, fx = np.meshgrid(np.fft.fftfreq(N) * N, np.fft.fftfreq(N) * N, indexing="ij")
def cloud(x, y):           # smooth noise that repeats, with about x blobs across and y up
    f = np.fft.fft2(rng.normal(size=(N, N))) * np.exp(-((fx / x) ** 2 + (fy / y) ** 2)); v = np.fft.ifft2(f).real; return (v - v.mean()) / v.std()
Y, X = np.meshgrid(np.arange(N) / N, np.arange(N) / N, indexing="ij"); step = lambda a, b, v: np.clip((v - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((v - a) / (b - a), 0, 1))
# Two sets of wandering cracks that part and meet again leave long lozenge-shaped plates between them.
def cracks(count, warp): d = X * count + warp; return np.abs(d - np.round(d)) * 2
a = cracks(9, cloud(1.6, 1.8) * .22 + cloud(5, 7) * .12 + cloud(24, 40) * .035); b = cracks(8, cloud(1.6, 2) * .30 + cloud(5, 8) * .13 + cloud(26, 44) * .035 + .5)
deep = np.clip(.42 + .13 * cloud(4, 5), .15, .8); gap = np.minimum(step(.03, 1, a / deep * .62), step(.03, 1, b / np.clip(deep[::-1, ::-1], .15, .8) * .62))
# Plates also break across, here and there.
row = Y * 13 + cloud(5, 3) * .8; row = np.abs(row - np.round(row)) * 2; gap *= 1 - .75 * (1 - step(.03, .28, row)) * step(.2, 1.1, cloud(7, 9))
plate = gap * (.76 + .07 * cloud(34, 8) + .05 * cloud(110, 26)); ridge = np.clip(plate + .03 * cloud(200, 90), 0, 1)
marks = np.zeros((N, N))
for _ in range(210):       # birch: short dark dashes across the stem, and a few big scars
    big = rng.random() < .07; cx, cy = rng.random(2); w = rng.uniform(.03, .12) if not big else rng.uniform(.07, .15); h = rng.uniform(.0025, .006) if not big else rng.uniform(.018, .045)
    dx = (X - cx + .5) % 1 - .5; dy = (Y - cy + .5) % 1 - .5; dy = dy + (np.abs(dx) * .35 if big else 0); marks = np.maximum(marks, (1 - step(.55, 1.1, np.sqrt((dx / w) ** 2 + (dy / h) ** 2) + .16 * cloud(60, 60) if big else np.sqrt((dx / w) ** 2 + (dy / h) ** 2))) * rng.uniform(.55, 1))
tone = np.clip(.5 + .17 * cloud(4, 3) + .08 * cloud(18, 9), 0, 1)
Image.fromarray((np.dstack([ridge, np.clip(marks, 0, 1), tone]) * 255).astype(np.uint8)).save(OUT); print("BARK_READY", OUT.stat().st_size, ridge.mean().round(2))
