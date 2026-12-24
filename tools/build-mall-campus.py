"""Willow Galleria campus: car park, forecourt and planting.

Run: blender --background --factory-startup --python-exit-code 3 --python tools/build-mall-campus.py
Everything is drawn in world metres (x east, y up, z north) from tools/mall-campus.json.
The mall building itself is drawn by BusinessMallArchitecture.cs.
"""
import json, math, sys
from pathlib import Path
source = (Path(__file__).resolve().parent / "build-city-look.py").read_text(encoding="utf-8")
# Reuse the kit helpers without rebuilding the city models.
exec(compile(source.split("clear()\nkits = [")[0], "build-city-look.py", "exec"))
PLAN = json.loads((ROOT / "tools/mall-campus.json").read_text(encoding="utf-8"))

class World(Kit):
    # Unity's glTF importer mirrors x, so mirror here and keep world coordinates below.
    def poly(self, pts, color, mat="solid", center=None, shades=None, uv=None):
        super().poly([(-p[0], p[1], p[2]) for p in pts], color, mat, None if center is None else (-center[0], center[1], center[2]), shades, uv)

k = World("MallCampus", 17)
STONE, FRAME, BRONZE, NAVY, PAVE, KERB, ASPHALT, WHITE = "#e2d8c4", "#425a59", "#aa8f61", "#304b49", "#cfc4ae", "#aaa99f", "#494c51", "#d8d7cb"
def slab(x0, z0, x1, z1, top, color, mat="solid", bottom=0): k.box(((x0 + x1) / 2, (top + bottom) / 2, (z0 + z1) / 2), (x1 - x0, top - bottom, z1 - z0), color, mat)
def paint(x0, z0, x1, z1, color=WHITE, y=.058): slab(x0, z0, x1, z1, y, color, "marks", y - .012)
def put(src, x, z, turn=0): place(k, src, -x, z, turn)

# ---------------------------------------------------------------- ground
L = PLAN["lot"]; (cx0, cz0, cx1, cz1), south, rear = PLAN["cuts"]; T = .11
slab(cx0, L["z0"], cx1, cz1, .045, ASPHALT, "road")
slab(rear[0], rear[1], rear[2], south[3], T, PAVE, "paving"); slab(rear[2], south[1], south[2], south[3], T, PAVE, "paving"); slab(cx0 + .2, south[3], cx1, L["z0"], T, PAVE, "paving")
slab(cx0 + .2, L["z1"], cx1 - .15, cz1 - .2, T, PAVE, "paving")
gaps = sorted(tuple(a) for a in L["aisles"]); edge = L["z0"]
for a, b in gaps + [(L["z1"], None)]:
    if a - edge > .1:
        for x0, x1 in ((cx0 + .2, L["x0"]), (L["x1"], cx1 - .15)): slab(x0, edge, x1, a, T, PAVE, "paving")
        for x in (L["x0"], L["x1"]): slab(x - .1, edge, x + .1, a, .16, KERB)
    if b: edge = b
half = L["walkWidth"] / 2; W = L["walk"]; edge = L["z0"]
for a, b in gaps + [(L["z1"], None)]:
    if a - edge > .1:
        slab(W - half, edge, W + half, a, T, PAVE, "paving")
        for s in (-1, 1): slab(W + s * half - .07, edge, W + s * half + .07, a, .16, KERB)
    if b: edge = b
slab(11.4, -109.2, 15.1, -91.2, .16, "#6c8a4e", "leaf")

# ---------------------------------------------------------------- car park
B, D, N = L["bay"], L["depth"], L["perHalf"]
for r, z in enumerate(L["rows"]):
    for side in (-1, 1):
        start = W + side * half
        for i in range(N + 1):
            x = start + side * i * B
            if 0 < i: paint(x - .05, z - D / 2, x + .05, z + D / 2)
        for i in range(N):
            x = start + side * (i + .5) * B; stop = z + (D / 2 - .45) * (1 if r in (0, 1, 3) else -1)
            k.box((x, .11, stop), (1.6, .12, .16), "#c9c6ba")
            if r == 4 and i < 2:   # accessible bays beside the walkway
                paint(x - 1.05, z - 2.1, x + 1.05, z + 1.6, "#3f6f9e", .054); paint(x - .32, z - .9, x + .32, z - .7, WHITE, .064); paint(x - .32, z - .9, x - .18, z + .7, WHITE, .064); paint(x + .1, z - 1.3, x + .24, z - .2, WHITE, .064)
            if r == 0 and side > 0 and i >= N - 4:   # electric-car bays
                paint(x - 1.05, z - 2.1, x + 1.05, z + 1.7, "#4f8f68", .054); k.box((x, .8, z + 2.2), (.36, 1.4, .24), "#e9ece8"); k.box((x, 1.15, z + 2.06), (.24, .3, .05), "#6fd39a", "lit")
        end = start + side * N * B; outer = L["x1"] if side > 0 else L["x0"]
        slab(min(end, outer) + .05, z - D / 2, max(end, outer) - .05, z + D / 2, .2, "#6c8a4e", "leaf")
        slab(min(end, outer), z - D / 2 - .06, max(end, outer), z + D / 2 + .06, .15, KERB)
    if r in (1, 3): paint(L["x0"] + 1, z - D / 2 - .05, W - half, z - D / 2 + .05); paint(W + half, z - D / 2 - .05, L["x1"] - 1, z - D / 2 + .05)
for a, b in gaps:
    mid = (a + b) / 2
    for i in range(6): paint(W - half, a + .35 + i * .93, W + half, a + .8 + i * .93)
    for x, way, lane in ((-1, 1, -1.35), (8, -1, 1.35), (18, 1, -1.35), (27, -1, 1.35)):
        z = mid + lane; paint(x - .7, z - .08, x + .7, z + .08)
        k.poly([(x + way * 1.5, .06, z), (x + way * .7, .06, z - .4), (x + way * .7, .06, z + .4)], WHITE, "marks", (x, -1, z))
    for x in (L["x0"] - .9, L["x1"] + .9): paint(x - .15, mid - 2.6, x + .15, mid - .1)
dark = "#2f3a3b"
for x in (-6.55, 31.75):
    for z in (-32.6, -48):
        k.tube((x, .1, z), .28, .55, "#b9b4a6", 8, .24); k.tube((x, .6, z), .09, 6.6, dark, 8, .06)
        for s in (-1, 1): k.box((x + s * .75, 7.15, z), (1.5, .08, .08), dark, bottom=True); k.box((x + s * 1.45, 7.12, z), (.8, .12, .34), dark); k.box((x + s * 1.45, 7.03, z), (.68, .06, .26), "#fff0c4", "lit", bottom=True)
def trolleys(x, z):
    k.box((x, 2.35, z), (2.1, .08, 4.3), "#8fa9ad", "glass", bottom=True)
    for sx in (-.98, .98):
        for sz in (-2, 2): k.box((x + sx, 1.2, z + sz), (.07, 2.3, .07), dark)
        for y in (.45, .95): k.box((x + sx, y, z), (.05, .05, 4.1), "#c98a3c")
    for i in range(6): k.box((x, .72, z - 1.5 + i * .42), (.62, .42, .3), "#a9b1b1"); k.box((x, 1.02, z - 1.32 + i * .42), (.64, .05, .05), "#c98a3c")
trolleys(W - half - B * 3.5, -45.6); trolleys(W + half + B * 3.5, -30.2)
# Entrance pylon at the head of the central walkway; Unity adds the lettering.
k.box((W, .45, -19.6), (2.3, .7, .9), "#b5ad9d"); k.box((W, 4.6, -19.6), (2.1, 8, .5), NAVY); k.box((W, 8.75, -19.6), (2.4, .3, .7), BRONZE, bottom=True)
for y in (3.2,): k.box((W, y, -19.6), (1.8, .06, .56), BRONZE)
for s in (-1, 1): k.box((W + s * 1.1, 4.6, -19.6), (.07, 8, .56), "#fff0c4", "lit")

# Covered walkway: rolling roof from the pylon to the mall doors, joining car park and building.
wave = lambda z: 4.3 + .28 * math.sin((z + 57.8) * math.tau / 11.75); steps = [-57.9 + i * .98 for i in range(37)]
for z_, z1_ in zip(steps, steps[1:]):
    y0, y1 = wave(z_), wave(z1_); k.poly([(W - 1.6, y0, z_), (W + 1.6, y0, z_), (W + 1.6, y1, z1_), (W - 1.6, y1, z1_)], "#ece8de", "solid", (W, 0, z_)); k.poly([(W - 1.6, y0 - .2, z_), (W + 1.6, y0 - .2, z_), (W + 1.6, y1 - .2, z1_), (W - 1.6, y1 - .2, z1_)], "#cfcabd", "solid", (W, 9, z_))
    for s in (-1, 1): k.poly([(W + s * 1.6, y0 - .2, z_), (W + s * 1.6, y1 - .2, z1_), (W + s * 1.6, y1, z1_), (W + s * 1.6, y0, z_)], "#f6d79c", "lit", (W, y0, z_))
for z in (-52, -44.4, -36.2, -29, -22.8):
    k.tube((W, .1, z), .2, .4, "#b9b4a6", 10); k.tube((W, .4, z), .1, wave(z) - .7, BRONZE, 8)
    for s in (-1, 1): k.hull([[(W, wave(z) - 1.1, z - .06), (W, wave(z) - 1.1, z + .06), (W + s * 1.4, wave(z) - .2, z + .06), (W + s * 1.4, wave(z) - .2, z - .06)], [(W, wave(z) - .9, z - .06), (W, wave(z) - .9, z + .06), (W + s * 1.2, wave(z) - .2, z + .06), (W + s * 1.2, wave(z) - .2, z - .06)]], BRONZE)

# ---------------------------------------------------------------- forecourt
lamp, planter, bench, shelter = list(street())
k.tube((-2.6, .1, -62), 2.3, .5, "#cfc4ae", 24); k.tube((-2.6, .55, -62), 2.02, .1, "#6fa3b4", 24, mat="glass"); k.tube((-2.6, .6, -62), .32, 1.1, "#cfc4ae", 12, .2); k.tube((-2.6, 1.65, -62), .3, .16, "#cfc4ae", 16, .95); k.tube((-2.6, 1.79, -62), .8, .05, "#6fa3b4", 16, mat="glass")
for x in (-7.6, -4.4, -1.2, 2): put(planter, x, -59)
for x in (-6, 0.4): put(bench, x, -59.2, math.pi)
put(lamp, -8.2, -64.9, math.pi / 2)
for x in range(18, 32, 4): put(planter, x, -58.85)
for z in range(-106, -68, 9): put(planter, -33.95, z, math.pi / 2)
for i in range(10): shrub(k, (13.2 + (.8 if i % 2 else -.8), .15, -107.5 + i * 1.7), .75)
# Parasol tables between the fountain and the entrance.
for x, z, c in ((-6.6, -64.6, "#b5523f"), (-6.9, -61.6, "#e8dcc0"), (1.2, -65.1, "#e8dcc0")):
    k.tube((x, .1, z), .05, 2.5, dark, 6); k.tube((x, 2.35, z), 1.35, .5, c, 8, .05); k.tube((x, .1, z), .07, .72, dark, 6); k.tube((x, .8, z), .55, .06, "#a47a50", 10)
    for t in range(3): a = t * 2.1; k.tube((x + math.cos(a) * .95, .1, z + math.sin(a) * .95), .22, .46, "#a47a50", 8)

clear(); objs = k.objects(); export("MallCampus", objs)
print("MALL_CAMPUS_READY", json.dumps(report))
