"""Roughness and metalness for the vehicles: python tools/build-vehicle-finish.py

One tiling picture, 3 m across, plain data rather than colour:
  red    roughness of a painted panel: paint .5, a chip down to bare metal .2, rust .9
  green  metalness of that panel: paint and rust 0, a bare chip 1
  blue   roughness of unpainted metal: .2, dulled to .9 where it has rusted
  alpha  where road dirt settles first (dirt itself is .9 and not metal)
"""
from pathlib import Path
import numpy as np
from PIL import Image

N = 1024; PAINT, METAL, RUST = .5, .2, .9
OUT = Path(__file__).resolve().parents[1] / "UnityComparison/Assets/Prototype/Art/Textures/VehicleFinish.png"
yy, xx = np.meshgrid(np.arange(N) / N, np.arange(N) / N, indexing="ij")
smooth = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))
def noise(cells, seed):
    g = np.random.default_rng(seed).random((cells, cells)); u, v = xx * cells, yy * cells
    i, j = u.astype(int), v.astype(int); f, h = u - i, v - j; f = f * f * (3 - 2 * f); h = h * h * (3 - 2 * h); a, b = (i + 1) % cells, (j + 1) % cells
    return (g[j, i] * (1 - f) + g[j, a] * f) * (1 - h) + (g[b, i] * (1 - f) + g[b, a] * f) * h
def fbm(cells, seed, octaves=5): return sum(noise(cells * 2 ** n, seed + n) * .5 ** n for n in range(octaves)) / sum(.5 ** n for n in range(octaves))
def over(value, share, soft):
    """The highest `share` of a pattern, with a soft rim."""
    t = np.quantile(value, 1 - share); return smooth(t - soft, t + soft, value)

spots = fbm(26, 3) + .22 * fbm(90, 9, 3)
bare = over(spots, .085, .010); rust = over(spots, .058, .022)      # rust starts inside a chip, leaving a bright rim
nicks = over(fbm(110, 21, 3), .003, .01); bare = np.maximum(bare, nicks)
haze = (fbm(6, 31) - .5) * .10 + (fbm(90, 41, 2) - .5) * .05          # polish is never perfectly even
rough = PAINT + haze; rough = rough * (1 - bare) + (METAL + haze * .4) * bare; rough = rough * (1 - rust) + (RUST + haze * .3) * rust
metal = bare * (1 - rust)
tarnish = over(fbm(22, 51) + .2 * fbm(80, 57, 2), .035, .04); steel = (METAL + haze * .5) * (1 - tarnish) + RUST * tarnish
dirt = fbm(7, 61); dirt = (dirt - dirt.min()) / (dirt.max() - dirt.min())
Image.fromarray((np.clip(np.dstack([rough, metal, steel, dirt]), 0, 1) * 255 + .5).astype(np.uint8), "RGBA").save(OUT)
p = (bare < .01) & (rust < .01)
print("paint %.2f | bare chip %.2f metal %.2f | rust %.2f metal %.2f | clean metal %.2f" % (rough[p].mean(), rough[metal > .95].mean(), metal[metal > .95].mean(), rough[rust > .99].mean(), metal[rust > .99].mean(), steel[tarnish < .01].mean()))
