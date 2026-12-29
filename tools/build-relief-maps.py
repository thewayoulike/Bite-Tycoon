"""Cracks and chips for walls and rocks: python tools/build-relief-maps.py

Each picture tiles. Red and green hold the surface tilt, blue holds how open the surface is
(1 on the face, darker inside cracks). Faces stay flat between breaks on purpose: soft waves
all over a wall are what make it look wrapped in plastic."""
from pathlib import Path
import numpy as np
from PIL import Image

N = 1024
OUT = Path(__file__).resolve().parents[1] / "UnityComparison/Assets/Prototype/Art/Textures"
yy, xx = np.meshgrid(np.arange(N) / N, np.arange(N) / N, indexing="ij")
smooth = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))

def noise(cells, seed, x=xx, y=yy):
    g = np.random.default_rng(seed).random((cells, cells)); u, v = (x % 1) * cells, (y % 1) * cells
    i, j = u.astype(int), v.astype(int); f, h = u - i, v - j; f = f * f * (3 - 2 * f); h = h * h * (3 - 2 * h); i %= cells; j %= cells; a, b = (i + 1) % cells, (j + 1) % cells
    return (g[j, i] * (1 - f) + g[j, a] * f) * (1 - h) + (g[b, i] * (1 - f) + g[b, a] * f) * h
def fbm(cells, seed, octaves=4, **k): return sum(noise(cells * 2 ** n, seed + n, **k) * .5 ** n for n in range(octaves)) / sum(.5 ** n for n in range(octaves))
def plates(count, seed, x, y):
    """Nearest plate, and the distance to the crack between it and its neighbour."""
    p = np.random.default_rng(seed).random((count, 2)); first = np.full((N, N), 9.); second = first.copy(); who = np.zeros((N, N), int)
    for n, (a, b) in enumerate(p):
        dx, dy = np.abs(x % 1 - a), np.abs(y % 1 - b); d = np.hypot(np.minimum(dx, 1 - dx), np.minimum(dy, 1 - dy)); near = d < first
        second = np.where(near, first, np.minimum(second, d)); who = np.where(near, n, who); first = np.where(near, d, first)
    return who, second - first, p
def save(name, height, open_, metres):
    step = metres / N; dx = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) / (2 * step); dy = (np.roll(height, -1, 0) - np.roll(height, 1, 0)) / (2 * step)
    # Rows run downwards in the file but upwards on the wall.
    tilt = np.stack([-dx, dy], -1); length = np.linalg.norm(tilt, axis=-1, keepdims=True); tilt /= np.sqrt(1 + length ** 2)
    Image.fromarray((np.dstack([tilt * .5 + .5, np.clip(open_, 0, 1)]) * 255 + .5).astype(np.uint8)).save(OUT / name)
    print(name, "flat share %.2f" % (length < .08).mean(), "mean tilt %.3f" % length.mean())

# Walls, 6.4 m across. A few wandering cracks and broken patches; most of the face stays true.
wx, wy = xx + (fbm(5, 11) - .5) * .16 + (fbm(24, 15, 3) - .5) * .025, yy + (fbm(5, 21) - .5) * .16 + (fbm(24, 25, 3) - .5) * .025
_, edge, _ = plates(9, 5, wx, wy); where = smooth(.46, .60, fbm(3, 31, 3)); width = .0035 + .006 * fbm(8, 41, 2)
crack = (1 - smooth(0, 1, edge / width)) * where
_, edge2, _ = plates(34, 8, wx, wy); crack = np.maximum(crack, (1 - smooth(0, 1, edge2 / .0045)) * smooth(.60, .68, fbm(4, 51, 3)) * .7)
spot = fbm(9, 61, 5) + crack * .035; chip = smooth(.665, .682, spot)
rough = fbm(60, 71, 3) - .5
save("WallCracks.png", -.030 * crack - .022 * chip + rough * (.0035 + .016 * chip), 1 - .62 * crack - .20 * chip, 6.4)

# Rock, 14 m across. Broken plates, each leaning its own way, split by deep joints.
rx, ry = xx + (fbm(4, 111) - .5) * .14 + (fbm(20, 115, 3) - .5) * .03, yy + (fbm(4, 121) - .5) * .14 + (fbm(20, 125, 3) - .5) * .03
height, joints = np.zeros((N, N)), np.zeros((N, N))
for count, seed, lean, deep, wide in ((13, 3, .55, .34, .016), (70, 4, .16, .11, .008)):
    who, edge, p = plates(count, seed, rx, ry); lean_ = np.random.default_rng(seed + 50).uniform(-1, 1, (count, 3))
    ax = (rx - p[who, 0] + .5) % 1 - .5; ay = (ry - p[who, 1] + .5) % 1 - .5; line = 1 - smooth(0, 1, edge / wide)
    height += (ax * lean_[who, 0] + ay * lean_[who, 1]) * 14 * lean * .5 + lean_[who, 2] * lean * .25 - line * deep; joints = np.maximum(joints, line * (1 if count < 20 else .6))
grit = fbm(48, 131, 4) - .5; strata = np.abs(fbm(6, 141, 4, y=yy * 3) - .5)
height += grit * .10 - strata * .5
save("RockCracks.png", height, 1 - .6 * joints - .25 * smooth(.02, 0, strata), 14)

# How far each surface really sinks in, 1 on the face and 0 at the deepest point: red walls, green rock,
# blue brick, alpha loose stones. The shader looks along these to give nearby surfaces real depth.
level = lambda h, low, high: np.clip((h - np.percentile(h, low)) / (np.percentile(h, high) - np.percentile(h, low)), 0, 1)
wall = 1 - np.clip(crack + .7 * chip * (.75 + rough), 0, 1)
rock = level(height, 1, 99)
# The brick picture only comes with its tilt, so its height is added up from that.
tilt = np.asarray(Image.open(OUT / "brick_wall_003_nor_gl.jpg").convert("RGB"), float) / 127.5 - 1; z = np.maximum(tilt[..., 2], .2)
gx, gy = -tilt[..., 0] / z, tilt[..., 1] / z; fx, fy = np.meshgrid(np.fft.fftfreq(N), np.fft.fftfreq(N)); f2 = fx ** 2 + fy ** 2; f2[0, 0] = 1
brick = np.real(np.fft.ifft2((-1j * fx * np.fft.fft2(gx - gx.mean()) - 1j * fy * np.fft.fft2(gy - gy.mean())) / (2 * np.pi * f2) * (np.hypot(fx, fy) > 3 / N)))
who, edge, p = plates(210, 77, xx + (fbm(9, 81) - .5) * .05, yy + (fbm(9, 91) - .5) * .05); pick = np.random.default_rng(99).random(210)[who]
stone = np.where(pick < .42, smooth(.004, .034, edge) ** .5 * (.45 + pick * 1.3), 0) * (1 - .18 * fbm(40, 101, 3))
Image.fromarray((np.dstack([wall, rock, level(brick, 3, 90), np.clip(stone, 0, 1)]) * 255 + .5).astype(np.uint8), "RGBA").save(OUT.parents[1] / "Resources/SurfaceHeights.png")
