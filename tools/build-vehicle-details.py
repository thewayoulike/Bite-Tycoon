"""Small vehicle parts as one picture, 4 x 2 tiles with the letters for number plates under them: python tools/build-vehicle-details.py

  red, green  which way the surface tilts (normal)     blue  shade in the hollows (ambient occlusion), or ink on a plate
  alpha       roughness
Tiles: 1 grille mesh, 2 headlamp, 3 tail lamp, 4 number plate, 5 tyre tread, 6 tyre wall, 7 louvres, 8 brake disc.
tools/props_kit.py puts them on the models: a texture position of 100 + tile + across.
"""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

N = 256; OUT = Path(__file__).resolve().parents[1] / "UnityComparison/Assets/Prototype/Art/Textures/VehicleDetails.png"
v, u = np.meshgrid((np.arange(N) + .5) / N, (np.arange(N) + .5) / N, indexing="ij"); v = 1 - v
step = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def tile(height, strength, rough, ink=None, wrap=False):
    h = np.pad(height, 1, mode="wrap" if wrap else "edge"); dx = (h[1:-1, 2:] - h[1:-1, :-2]) * strength; dy = (h[:-2, 1:-1] - h[2:, 1:-1]) * strength
    n = np.stack([-dx, -dy, np.ones_like(dx)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
    wide = height.copy()
    for _ in range(3): wide = sum(np.roll(wide, (a, b), (0, 1)) for a in (-5, 0, 5) for b in (-5, 0, 5)) / 9
    shade = np.clip(1 - np.maximum(0, wide - height) * 1.7, .12, 1) if ink is None else ink
    return np.dstack([n[..., 0] * .5 + .5, n[..., 1] * .5 + .5, shade, np.broadcast_to(rough, height.shape)])

# 1 honeycomb between slim bars
q = np.stack([u * 22, v * 7 * 1.0], -1); s = np.array([1, 1.732]); a = np.mod(q, s) - s / 2; b = np.mod(q + s / 2, s) - s / 2
near = np.where((a ** 2).sum(-1, keepdims=True) < (b ** 2).sum(-1, keepdims=True), a, b); hexa = np.maximum(np.abs(near[..., 0]), np.abs(near[..., 0]) * .5 + np.abs(near[..., 1]) * .866)
grille = tile(step(.33, .44, hexa), 5, np.where(hexa > .4, .35, .9))
# 2 headlamp: projector lens, reflector bowl with facets, daytime strip under it
def bowl(cx, r): d = np.hypot((u - cx) * 1.9, v - .54); return d / r
p, q2 = bowl(.32, .33), bowl(.73, .27); ang = np.arctan2(v - .54, (u - .73) * 1.9)
h = np.where(p < 1, np.where(p < .62, .55 + .45 * np.sqrt(np.clip(1 - (p / .62) ** 2, 0, 1)), .25 + .3 * p), np.where(q2 < 1, .15 + .6 * q2 ** 2 + .05 * np.sign(np.sin(ang * 9)), .85)); h = np.where((v < .14) & (v > .05), 1, h)
lamp = tile(h, 7, np.where((p < .62) | (q2 < 1), .08, .3))
# 3 tail lamp: fine prisms and two brighter bars
bars = (np.abs(v - .3) < .07) | (np.abs(v - .7) < .07)
tail = tile(np.abs(np.mod(u * 20, 1) - .5) * .5 + np.abs(np.mod(v * 12, 1) - .5) * .3 + bars * .6, 5, np.where(bars, .1, .22))
# 4 plate
im = Image.new("L", (N * 2, N * 2), 0); d = ImageDraw.Draw(im); d.rounded_rectangle((10, 14, N * 2 - 10, N * 2 - 14), 40, outline=150, width=12)
ink = np.asarray(im.resize((N, N), Image.LANCZOS)) / 255.; plate = tile(ink, 3, .32, 1 - ink)
# The letters and digits for the plates, 12 x 3 of them. The shader writes a number of its own on every vehicle.
cw, ch = 1024 / 12, 512 / 3; font = ImageFont.load_default(400); letters = Image.new("L", (1024, 512), 0)
for i, c in enumerate("ABCDEFGHJKLMNPRSTUVWXYZ0123456789"):
    big = Image.new("L", (900, 900), 0); w = ImageDraw.Draw(big); box = w.textbbox((0, 0), c, font=font, stroke_width=9); w.text((-box[0], -box[1]), c, 255, font=font, stroke_width=9, stroke_fill=255); big = big.crop((0, 0, box[2] - box[0], box[3] - box[1]))
    wide = int(cw * (.32 if c in "1J" and c == "1" else .74)); letters.paste(big.resize((wide, int(ch * .84)), Image.LANCZOS), (int((i % 12 + .5) * cw - wide / 2), int((i // 12 + .08) * ch)))
glyphs = np.asarray(letters) / 255.; glyphs = tile(glyphs, 2, .32, 1 - glyphs)
# 5 tread: ribs with slanted grooves (runs on round the tyre)
groove = lambda c, w_: 1 - step(w_, w_ + .02, np.abs(u - c)); slant = np.abs(np.mod(v * 6 + np.abs(u - .5) * 2.2, 1) - .5); cut = np.maximum.reduce([groove(.22, .02), groove(.41, .022), groove(.59, .022), groove(.78, .02), (1 - step(.06, .1, slant)) * (np.abs(u - .5) > .1)])
tread = tile(1 - cut, 6, .92, wrap=True)
# 6 sidewall: u runs from rim to tread; raised rings and lettering blocks
wall = .3 * step(.08, .12, u) * (1 - step(.16, .2, u)) + .35 * step(.74, .78, u) * (1 - step(.82, .86, u)) + .25 * (np.abs(u - .47) < .1) * (np.mod(v * 4, 1) < .55) * (np.mod(v * 32, 1) < .7) + .3 * (u > .88) * (np.mod(v * 14, 1) < .5)
side = tile(wall, 5, .86, wrap=True)
# 7 louvres
l = np.mod(v * 9, 1); louvre = tile(np.where((u > .04) & (u < .96), l * .8, 1), 6, np.where(l < .2, .9, .4))
# 8 brake disc, drilled
r = np.hypot(u - .5, v - .5) * 2; a = np.arctan2(v - .5, u - .5); holes = (np.abs(np.mod(a * 14 / np.pi + r * 5, 1) - .5) < .14) & (np.abs(np.mod(r * 7, 1) - .5) < .2) & (r > .5); disc = tile(1 - .8 * holes - .4 * (r < .45), 5, .25)
sheet = np.vstack([np.hstack([grille, lamp, tail, plate]), np.hstack([tread, side, louvre, disc]), glyphs])
Image.fromarray((np.clip(sheet, 0, 1) * 255 + .5).astype(np.uint8), "RGBA").save(OUT); print("wrote", OUT, sheet.shape)
