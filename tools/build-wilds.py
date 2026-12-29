"""Mountains, forest and a lake around the city, with a rail tunnel through the southern range.

Run: blender --background --factory-startup --python-exit-code 3 --python tools/build-wilds.py
Written in city coordinates; x is flipped on export because Unity mirrors it. The city, airport, sea and
flight paths stay clear: nothing starts to rise until it is outside the CLEAR rectangles.
"""
from pathlib import Path
import sys
import numpy as np
base_ = (Path(__file__).resolve().parent / "build-factories.py").read_text(encoding="utf-8")
TRANSPORT = True
head_, tail_ = base_.split("\nmotors(); steel();")
exec(compile(head_.replace("__file__", repr(str(Path(__file__).resolve()))) + "\ndef check(" + tail_.split("\ndef check(")[1].split('\nif __name__ ==')[0], "build-factories.py", "exec"))
rng = np.random.default_rng(27)
# x0, z0, x1, z1. City with airport, sea, open rail line, and the final approach to the runway.
CLEAR = [(-292, -290, 575, 300), (-585, 272, 625, 932), (262, -470, 294, -280), (225, -395, 425, -280)]
LAKE = (-135, -425, 62, 4.0); TUNNEL = -470; NORTH = 957; DECK = 6.5
def away(x, z): return np.min([np.hypot(np.maximum(0, np.maximum(a - x, x - c)), np.maximum(0, np.maximum(b - z, z - d))) for a, b, c, d in CLEAR], axis=0)
def noise_(x, z, s, seed): return np.vectorize(lambda a, b: noise.noise(Vector((a / s + seed * 17.3, b / s - seed * 9.1, seed * 3.7))))(x, z)
def smooth(a, b, v): t = np.clip((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def height(x, z):
    d = away(x, z); wx, wz = x + noise_(x, z, 170, 7) * 60, z + noise_(x, z, 170, 8) * 60
    ridge = (1 - np.abs(noise_(wx, wz, 330, 1)) * 1.7) ** 2 * .62 + (1 - np.abs(noise_(wx, wz, 140, 2)) * 1.6) ** 2 * .27 + (noise_(x, z, 60, 3) * .5 + .5) * .13
    hills = smooth(6, 150, d) * (9 + noise_(x, z, 95, 4) * 9) + smooth(4, 60, d) * 1.2
    h = -.6 + smooth(0, 18, d) * 1.1 + hills + smooth(45, 330, d) * (34 + 190 * np.clip(ridge, 0, 1) ** 1.35)
    lx, lz, r, level = LAKE; q = np.hypot(x - lx, (z - lz) * 1.35) + noise_(x, z, 45, 5) * 14; rim = smooth(r, r + 120, q); h = np.where(q < r + 120, (level - 2.6) * (1 - rim) + (h + np.maximum(0, level + 2 - h) * (1 - smooth(r + 40, r + 118, q))) * rim, h)
    # The flight path west of the homes passes at 85 metres; hills under it stay well below.
    h = np.where(x < -290, np.minimum(h, 48 + np.maximum(0, -400 - x) * .95), h)
    cover = smooth(60, 22, np.abs(x - 278)) * smooth(TUNNEL + 1, TUNNEL - 3, z); h = np.maximum(h, cover * (15 + noise_(x, z, 40, 6) * 3) - .6 * (1 - cover))
    far = smooth(66, 24, np.abs(x - 278)) * smooth(NORTH - 1, NORTH + 3, z); return np.maximum(h, far * (23 + noise_(x, z, 40, 6) * 3) - .6 * (1 - far))
def dirs(a, b, step, extra): return np.unique(np.concatenate([np.arange(a, b + 1, step), extra]).round(2))
xs, zs = dirs(-1500, 1500, 23, [250, 264, 292, 306, *np.arange(LAKE[0] - 104, LAKE[0] + 105, 8)]), dirs(-1400, 1360, 23, [TUNNEL + 1, TUNNEL - 3, NORTH - 1, NORTH + 3, *np.arange(LAKE[1] - 80, LAKE[1] + 81, 8)])   # finer round the lake, so its banks curve
# Straight grid lines would show on the slopes, so points wander a little, except at the tunnel mouth.
gx, gz = np.meshgrid(xs, zs); quiet = (np.abs(gx - 278) < 45) & ((np.abs(gz - TUNNEL) < 40) | (np.abs(gz - NORTH) < 40)); room = lambda a: np.minimum(np.diff(a, prepend=a[0] - 23), np.diff(a, append=a[-1] + 23)) * .3; gx = gx + np.where(quiet, 0, rng.uniform(-1, 1, gx.shape) * room(xs)[None, :]); gz = gz + np.where(quiet, 0, rng.uniform(-1, 1, gz.shape) * room(zs)[:, None]); gy = height(gx, gz); gd = away(gx, gz)
wild = Kit("Wilds", 3); G1, G2, WOOD, SCREE, ROCK, SNOW = (np.array(rgb(c)) for c in ("#557b3b", "#688a45", "#41683a", "#8b8770", "#7f807c", "#eef2f4"))
steps = 0
for j in range(len(zs) - 1):
    for i in range(len(xs) - 1):
        q = [(gx[j + b, i + a], gy[j + b, i + a], gz[j + b, i + a]) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))]
        if max(gd[j:j + 2, i:i + 2].flat) <= 0: continue
        for t in (((0, 1, 2), (0, 2, 3)) if (i + j) % 2 else ((0, 1, 3), (1, 2, 3))):
            p = [Vector(q[n]) for n in t]; n = (p[1] - p[0]).cross(p[2] - p[0]).normalized(); up = abs(n.y); m = sum(p, Vector()) / 3; v = noise.noise(Vector((m.x / 70, m.z / 70, 2)))
            c = G1 + (G2 - G1) * np.clip(v + .5, 0, 1); c = c + (WOOD - c) * np.clip((m.y - 8) / 30, 0, .8); c = c * (1 - .3 * np.exp(-max(0, gd[j, i] - 20) / 210) * smooth(5, 40, gd[j, i]))
            c = c + (np.array(rgb("#54603a")) - c) * (1 - smooth(8, 130, float(gd[j:j + 2, i:i + 2].mean())))   # starts in the tone of the city turf
            c = c + (np.array(rgb("#5e5334")) - c) * .62 * smooth(9, 34, float(gd[j:j + 2, i:i + 2].mean())) * (1 - smooth(190, 330, float(gd[j, i]))) * np.clip(1.1 + v, .5, 1)   # leaf litter under the jungle
            if m.y > 62 + v * 26 or up < .74 and m.y > 24: c = SCREE if up > .8 and m.y < 105 else ROCK
            if m.y > 128 + v * 26 and up > .5: c = SNOW
            wild.poly([(-a.x, a.y, a.z) for a in p], tuple(c * rng.uniform(.93, 1.07)), "solid", (-m.x, m.y - 50, m.z)); steps += 1
# The lake's water is laid by CityDistricts.Lake, which measures how deep it is over this ground.
# Stone portals with two arches: the trains drive straight into the mountain at both ends of the line.
whole = wild; wild = Kit("portal", 3); px, pz = -278, TUNNEL + 1.5; W, H = 34, 14
def slab(x0, x1, y0, y1, z, c, mat="solid"): wild.poly([(px + x0, y0, z), (px + x1, y0, z), (px + x1, y1, z), (px + x0, y1, z)], c, mat, (px, y0, z - 9))
slab(-W / 2, W / 2, 0, H, pz, "#a39a88"); wild.box((px, H + .4, pz - 1), (W + 1.4, .9, 4), "#8b8373"); [wild.box((px + e * W / 2, H / 2, pz - .6), (2.2, H + 2.4, 4), "#8f8777") for e in (-1, 1)]
for e in (-1, 1):
    cx = px + e * 3.5; arch = lambda g, z: [(cx - 3.1 * g, 0, z), (cx + 3.1 * g, 0, z)] + [(cx + math.cos(a) * 3.1 * g, 4.9 + math.sin(a) * 3.1 * g, z) for a in (i * math.pi / 12 for i in range(13))]
    wild.poly(arch(1.13, pz + .06), "#cfc6b3", center=(cx, 3, pz - 9)); wild.poly(arch(1, pz + .12), "#14181a", center=(cx, 3, pz - 9))
for r_ in range(5): [wild.box((px + (i - 4) * 3.7 + (r_ % 2) * 1.8, 9.2 + r_ * .95, pz + .02), (3.4, .82, .1), mul(rgb("#a39a88"), .9 + ((i * 3 + r_) % 4) * .06)) for i in range(9)]
sg = Kit("t"); lettering(Side(sg, px, pz, W, 0, "B"), "NORTHGATE TUNNEL", 10.8, .3, 1.5, "#fff3d6"); v, f, c, u = sg.parts["lit"]; wild.box((px, 10.8, pz + .1), (18.5, 2.2, .3), "#3f4c52"); [wild.poly([v[i] for i in q], "#fff3d6", "lit", (px, 10.8, pz - 9)) for q in f]
put(whole, wild, 0, 0, 0); put(whole, wild, -556, DECK, pz + NORTH - 1.5, math.pi)
whole.box((px, DECK / 2 - 1.5, NORTH + 1), (W + 1.4, DECK + 3, 6), "#8b8373"); wild = whole

# ---------------------------------------------------------------- forest: only places are stored; the game draws shared trees there
KINDS = ["GiantA", "GiantB", "Palm", "PalmLow", "Plane", "Pine", "Spruce", "Kapok", "Banana", "Taro", "Fern", "Bush"]
FAR = [0, 0, 0, 0, 0, 0, 0, 0, 260, 150, 130, 300]   # low plants stop being drawn at this distance
n = 105000; tx, tz = rng.uniform(-1300, 1250, n), rng.uniform(-1150, 1250, n); td = away(tx, tz); keep = td > 7; tx, tz, td = tx[keep], tz[keep], td[keep]
grove = noise_(tx, tz, 85, 11) * .5 + .5; chance = np.clip(1.35 * np.exp(-td / 210), .1, 1) * np.clip((grove - .22) * 2.6, .12, 1); keep = rng.random(len(tx)) < chance * .86; tx, tz, td = tx[keep], tz[keep], td[keep]
ty = height(tx, tz); e_ = 5; slope = np.hypot(height(tx + e_, tz) - ty, height(tx, tz + e_) - ty) / e_; lq = np.hypot(tx - LAKE[0], (tz - LAKE[1]) * 1.35)
keep = (ty > .25) & (ty < 118) & (slope < 1.1) & ((lq > LAKE[2] + 70) | (ty > LAKE[3] + .7)) & ~((np.abs(tx - 278) < 24) & ((np.abs(tz - TUNNEL) < 14) | (np.abs(tz - NORTH) < 16))); tx, ty, tz, td = tx[keep], ty[keep], tz[keep], td[keep]
trees = []
for x, y, z, d in zip(tx, ty, tz, td):
    high = y > 52 + rng.uniform(-22, 18); v = noise.noise(Vector((x / 55, z / 55, 9)))
    # Species grow in loose groups; conifers take over with height, giants stand out above the lowland canopy.
    kind = (5 if rng.random() < .6 else 6) if high else 7 if rng.random() < .06 and d > 40 else int(rng.choice(5, p=(.36, .24, .22, .1, .08) if v > 0 else (.22, .38, .2, .1, .1)))
    size = rng.uniform(1.45, 2.25) * (1.3 if d > 420 else 1) * (1.15 if high else 1)
    if kind < 4: size = rng.uniform(.95, 1.5) * (1.15 if d > 420 else 1)     # jungle trees are already modelled tall
    if 225 < x < 425 and z > -520: size *= .6          # low under the flight path
    trees.append((kind, round(float(x), 1), round(float(y) - .25, 1), round(float(z), 1), round(float(size), 2)))
# Undergrowth fills the forest floor wherever a player can look closely.
m = 60000; ux, uz = rng.uniform(-620, 560, m), rng.uniform(-560, 420, m); ud = away(ux, uz); keep = (ud > 4.5) & (ud < 150) & (rng.random(m) < np.clip(1.25 - ud / 130, .12, 1)); ux, uz, ud = ux[keep], uz[keep], ud[keep]; uy = height(ux, uz); us = np.hypot(height(ux + e_, uz) - uy, height(ux, uz + e_) - uy) / e_
for x, y, z, d, s in zip(ux, uy, uz, ud, us):
    if y < .3 or y > 60 or s > .9 or (math.hypot(x - LAKE[0], (z - LAKE[1]) * 1.35) < LAKE[2] + 70 and y < LAKE[3] + .35) or (abs(x - 278) < 24 and abs(z - TUNNEL) < 14): continue
    kind = int(rng.choice((8, 9, 10, 11), p=(.13, .2, .37, .3))); trees.append((kind, round(float(x), 1), round(float(y) - .12, 1), round(float(z), 1), round(float(rng.uniform(.9, 1.6) * (1.25 if kind == 11 else 1)), 2)))
clear(); count = len(trees); (OUT / "forest.json").write_text(json.dumps({"kinds": KINDS, "far": FAR, "trees": [n for t in trees for n in t]}, separators=(",", ":")))
print("WILDS trees", count, "land triangles", steps, "highest", round(float(gy.max())))
low = gd <= 0; assert gy[low].max() < 0, "Land rises inside the city or sea"; assert float(gy[(gx > 215) & (gx < 435) & (gz > -400) & (gz < -280)].max()) < 22, "Hills under the final approach"
export("Wilds", wild.objects("-land")); print("WILDS_READY", json.dumps(report))
ground = Kit("ground"); ground.poly([(-950, 0, -800), (950, 0, -800), (950, 0, 285), (-950, 0, 285)], "#66834f", center=(0, -9, 0)); ground.poly([(-620, -.2, 285), (580, -.2, 285), (580, -.2, 930), (-620, -.2, 930)], "#2f7f98", center=(0, -9, 0)); ground.box((-140, 6, 0), (840, 12, 560), "#c9c2b0")
def forest(eye):
    """The same trees and distances as the game."""
    levels = []
    for k in KINDS:
        found = {}
        for file in (f"Tree{k}", f"Forest{k}"):
            if not (OUT / f"{file}.glb").exists(): continue
            before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=str(OUT / f"{file}.glb"))
            for o in set(bpy.data.objects) - before:
                if o.type == "MESH": found[int(o.name.split("LOD")[1][0])] = o.data
                o.hide_render = True
        levels.append(found)
    for kind, x, y, z, size in trees:
        gap = (Vector((x, y, z)) - Vector(eye)).length
        if FAR[kind] and gap > FAR[kind]: continue
        level = 0 if gap < 45 else 1 if gap < 120 else 2 if gap < 330 else 3
        o = bpy.data.objects.new("wood", levels[kind][level]); o.location = (-x, -z, y); o.scale = (size * 1.28, size * 1.28, size); o.rotation_euler = (0, 0, (x * 13.37 + z * 7.91) % math.tau); bpy.context.collection.objects.link(o)
def look(shots):
    scene([wild, ground], [(0, 0)] * 2, [], lens=32)
    cam = bpy.context.scene.camera; cam.data.clip_end = 5000; sun = bpy.data.objects["sun"] if "sun" in bpy.data.objects else None
    for file, c, t in shots:
        for o in [o for o in bpy.data.objects if o.name.startswith("wood")]: bpy.data.objects.remove(o)
        forest(c)
        cam.location = (-c[0], -c[2], c[1]); T = Vector((-t[0], -t[2], t[1])); cam.rotation_euler = (T - cam.location).to_track_quat("-Z", "Y").to_euler(); sun.rotation_euler = (-.8, .35, .4); bpy.context.scene.render.filepath = str(PREVIEW / file); bpy.ops.render.render(write_still=True)
if '--quick' not in sys.argv: look([("wilds-town.png", (350, 280, 390), (90, 2, 35)), ("wilds-south.png", (60, 130, -190), (-120, 10, -430)), ("wilds-tunnel.png", (330, 40, -340), (270, 10, -480)), ("wilds-west.png", (-60, 120, 60), (-420, 20, -60)), ("wilds-jungle.png", (-262, 9, -30), (-330, 7, -36)), ("wilds-floor.png", (100, 6, -262), (110, 5, -330)), ("wilds-all.png", (900, 900, 900), (0, 0, -100))])
