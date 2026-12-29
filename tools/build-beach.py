"""Seabright beach: the bay beside the pier, its boardwalks, bar, huts and loungers, and the planked pier and marina.

Run: blender --background --factory-startup --python-exit-code 3 --python tools/build-beach.py
Places are city coordinates; W(x) mirrors x because Unity does. Writes Beach.glb and beach.json (people and palms).
"""
from pathlib import Path
works_ = (Path(__file__).resolve().parent / "build-factories.py").read_text(encoding="utf-8"); TRANSPORT = True
head_, tail_ = works_.split("\nmotors(); steel();")
exec(compile(head_.replace("__file__", repr(str(Path(__file__).resolve()))) + "\ndef check(" + tail_.split("\ndef check(")[1].split('\nif __name__ ==')[0], "build-factories.py", "exec"))
R = random.Random(41); k = Kit("Beach", 5); k.weighted = True; places, palms = [], []
W = lambda x: -x
def step(a, b, x): t = max(0, min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t)
# The same curve as Shoreline.hlsl and BusinessBeach.cs.
def shore(x): return 307 + math.sin(x / 84) * 8 + math.cos(x / 39) * 3 + 26 * step(-238, -195, x) * (1 - step(-122, -84, x))
def bay(x): return step(-238, -205, x) * (1 - step(-112, -84, x))
def ground(x, z):
    d = shore(x) - z
    if d <= 0: return -.2 + d * .07
    dunes = noise.noise(Vector((x / 9, z / 6, 3))) * .10 + noise.noise(Vector((x / 3.1, z / 2.3, 9))) * .035
    h = -.2 + .36 * step(0, 8, d) + step(5, 14, d) * (.10 + dunes) + .22 * step(10, 20, d) * (1 - step(289, 294, z)) * bay(x)
    return .04 + (h - .04) * step(288.4, 290.4, z)

# ---------------------------------------------------------------- sand
xs = [x for x in range(-950, -240, 10)] + [-240 + i * 1.25 for i in range(int(166 / 1.25) + 1)] + [x for x in range(-72, 951, 6)]
def zrow(x): e = shore(x); return [268, 280, 288.4] + [288.4 + (e + 9 - 288.4) * ((i + 1) / 34) for i in range(34)]
grid_ = [[(x, ground(x, z), z) for z in zrow(x)] for x in xs]; tone = rgb("#dcc79c")
for a, b in zip(grid_, grid_[1:]):
    for i in range(len(a) - 1):
        q = [a[i], b[i], b[i + 1], a[i + 1]]; m = sum(p[2] for p in q) / 4; k.poly([(W(p[0]), p[1], p[2]) for p in q], tone, "sand", (W(q[0][0]), -90, m))

# ---------------------------------------------------------------- timber
OAKS = ["#a58a69", "#9b7f5f", "#b09672", "#93785a", "#a88f70", "#8c7356"]
def deck(x0, x1, z0, z1, top, across=True, wide=.235, thick=.06, edge=True):
    """Separate boards with gaps, uneven tones and the odd raised end; across = boards run along x."""
    n = round(((z1 - z0) if across else (x1 - x0)) / wide); s = ((z1 - z0) if across else (x1 - x0)) / n
    for i in range(n):
        c = (z0 if across else x0) + s * (i + .5); y = top - thick / 2 + R.uniform(-.006, .006); col = mul(rgb(R.choice(OAKS)), R.uniform(.86, 1.12)); j = R.uniform(-.03, .03)
        k.box((W((x0 + x1) / 2 + j if across else c), y, c if across else (z0 + z1) / 2 + j), ((x1 - x0) if across else s - .014, thick, s - .014 if across else (z1 - z0)), col)
    if edge:
        for s_ in (0, 1):
            if across: k.box((W(x1 - .12 if s_ else x0 + .12), top - .2, (z0 + z1) / 2), (.12, .26, z1 - z0), "#6d5842")
            else: k.box((W((x0 + x1) / 2), top - .2, z1 - .12 if s_ else z0 + .12), (x1 - x0, .26, .12), "#6d5842")
def post(x, z, y0, y1, r=.17, cap=True):
    k.tube((W(x), y0, z), r, y1 - y0, "#5f4d3b", 9, r * .94); k.tube((W(x), -.55, z), r * 1.06, .75, "#38372c", 9)
    if cap: k.tube((W(x), y1, z), r * 1.12, .05, "#cfc7b4", 9, r * .8)
def rope(a, b, sag=.25, r=.022, c="#d9cba6", n=6):
    pts = [(W(a[0] + (b[0] - a[0]) * i / n), a[1] + (b[1] - a[1]) * i / n - sag * math.sin(math.pi * i / n), a[2] + (b[2] - a[2]) * i / n) for i in range(n + 1)]
    for p, q in zip(pts, pts[1:]): branch(k, p, q, r, c, 5)
# Fishing pier.
deck(-73.5, -66.5, 287, 385.5, 1.575); deck(-87, -53, 385.5, 398.5, 1.575, False)
def rail(ax, az, bx, bz, top=1.575):
    n = max(1, round(math.hypot(bx - ax, bz - az) / 2.4)); pts = [(ax + (bx - ax) * i / n, az + (bz - az) * i / n) for i in range(n + 1)]
    for x, z in pts: k.box((W(x), top + .55, z), (.11, 1.1, .11), "#7d6751"); k.box((W(x), top + 1.12, z), (.16, .05, .16), "#cfc7b4")
    for p, q in zip(pts, pts[1:]):
        k.box((W((p[0] + q[0]) / 2), top + 1.02, (p[1] + q[1]) / 2), (abs(q[0] - p[0]) + .14, .07, abs(q[1] - p[1]) + .14), "#a98e6c")
        for h in (.35, .7): rope((p[0], top + h, p[1]), (q[0], top + h, q[1]), .07, .016, "#d9cba6", 3)
for s in (-1, 1): rail(-70 + s * 3.42, 290, -70 + s * 3.42, 385.4); rail(-70 + s * 3.42, 385.6, -70 + s * 16.9, 385.6); rail(-70 + s * 16.9, 385.6, -70 + s * 16.9, 398.4)
rail(-86.9, 398.4, -53.1, 398.4)
for z in range(292, 386, 6):
    for s in (-1, 1): post(-70 + s * 3.1, z, -2.6, 1.3, .19, False)
    k.box((W(-70), 1.22, z), (6.8, .24, .2), "#5f4d3b"); [branch(k, (W(-70 - s * 3), 1.1, z), (W(-70 + s * 3), -.7, z), .05, "#5f4d3b", 5) for s in (-1, 1)]
for x in range(-85, -52, 5):
    for z in (387, 397): post(x, z, -2.6, 1.3, .19, False)
for z in range(300, 385, 14):      # lamps and lifebuoys along the pier
    x = -73.2; k.tube((W(x), 1.57, z), .05, 2.9, "#2f3b3f", 7, .035); k.box((W(x + .22), 4.46, z), (.5, .06, .12), "#2f3b3f"); k.tube((W(x + .42), 4.24, z), .11, .2, WARM, 8, .07, "lit")
    ringpipe(k, (W(-66.62), 2.15, z + 4), .3, .06, "#e6532f", math.pi / 2, 12) if False else None
for x, z, t in ((-72, 351, 1), (-68, 363, -1), (-72, 377, 1)):   # anglers' corners
    k.box((W(x), 1.92, z), (.62, .1, .5), "#8c6f4e"); [k.box((W(x + a * .24), 1.74, z + b * .18), (.05, .34, .05), "#5a4a3a") for a in (-1, 1) for b in (-1, 1)]
    branch(k, (W(x - t * .9), 2.1, z), (W(x - t * 4.6), 4.2, z + 1), .022, "#33413f", 6, "solid", .006); rope((x - t * 4.6, 4.2, z + 1), (x - t * 5.4, -.15, z + 1.1), 0, .005, "#dfe6e4", 2); k.tube((W(x), 1.57, z + .8), .15, .3, "#3f7f8c", 10, .19)
# Marina.
deck(-5, 81, 330.5, 335.5, .975, False); deck(-6.5, -1.5, 289.5, 330.5, .975)
for i, x in enumerate((8, 25, 42, 59, 76)):
    deck(x - 1, x + 1, 335.5, 365.5, .975)
    for z in (338, 347, 356, 365):
        for s in (-1, 1): post(x + s * 1.15, z, -2.6, 1.75 if s > 0 else 1.45, .16)
    for z in (342, 352, 361):      # cleats with a coil of rope, and a power post
        k.box((W(x + .75), 1.06, z), (.07, .1, .1), "#3f474a"); k.box((W(x + .75), 1.12, z), (.09, .05, .4), "#4b5457"); [ring for ring in (k.tube((W(x + .45), .975 + .035 * j, z + .4), .17 - .02 * j, .035, "#d9cba6", 10) for j in range(2))]
    k.box((W(x - .8), 1.45, 344), (.22, .95, .22), "#e9e6dc"); k.box((W(x - .8), 1.95, 344), (.26, .08, .26), "#2f5f7a"); k.box((W(x - .8), 1.7, 343.88), (.12, .08, .02), WARM, "lit")
for x in range(-4, 82, 7): post(x, 330.3, -2.6, 1.5, .16); post(x + 3, 335.7, -2.6, .9, .16, False)
for z in range(296, 330, 6): post(-6.7, z, -2.6, 1.5, .15); post(-1.3, z, -2.6, 1.5, .15); rope((-6.7, 1.4, z), (-6.7, 1.4, min(330, z + 6)), .3); rope((-1.3, 1.4, z), (-1.3, 1.4, min(330, z + 6)), .3)
# From the bow and stern of every berth in CityLife.cs to the piles of its jetty.
for bx, bz, px, pz in ((10.05, 339.2, 9.15, 338), (10.05, 342.8, 9.15, 347), (22.25, 346, 23.85, 338), (22.25, 354, 23.85, 356), (27.05, 340.2, 26.15, 338), (27.05, 343.8, 26.15, 347), (44.75, 347, 43.15, 347), (44.75, 355, 43.15, 356), (56.25, 346, 57.85, 347), (56.25, 354, 57.85, 356), (61.4, 340.6, 60.15, 338), (61.4, 345.6, 60.15, 347), (73.35, 348.5, 74.85, 347), (73.35, 359.5, 74.85, 356), (5.4, 346, 6.85, 347), (5.4, 354, 6.85, 356)): rope((bx, .68, bz), (px, 1.1, pz), .22, .028)

# ---------------------------------------------------------------- buildings on the shore
def boards(x, z, w, h, d, y, colour, turn=0):
    b = Kit("b"); n = round(h / .22)
    b.box((0, h / 2, 0), (w - .06, h, d - .06), mul(rgb(colour), .8))
    for i in range(n): t = mul(rgb(colour), R.uniform(.92, 1.06)); b.box((0, (i + .5) * h / n, 0), (w, h / n - .012, d), t)
    for a in (-1, 1):
        for c in (-1, 1): b.box((a * w / 2, h / 2, c * d / 2), (.14, h, .14), "#f4efe2")
    return b
def pitched(b, w, d, h, rise, colour, over=.35):
    """Overlapping boards on both slopes, gables filled, white trim."""
    n = 7
    for s in (-1, 1):
        for i in range(n):
            t0, t1 = i / n, (i + 1.18) / n; run = w / 2 + over; p = lambda t: (s * run * (1 - t), h + rise * t * 1.0 - (over * rise / run) * (1 - t) + .05 + (.035 if t == t0 else 0)); (xa, ya), (xb, yb) = p(t0), p(min(1, t1)); c = mul(rgb(colour), R.uniform(.88, 1.1))
            b.poly([(xa, ya, -d / 2 - over), (xa, ya, d / 2 + over), (xb, yb, d / 2 + over), (xb, yb, -d / 2 - over)], c, center=(0, h - 3, 0)); b.poly([(xa, ya, -d / 2 - over), (xa, ya, d / 2 + over), (xa, ya - .07, d / 2 + over), (xa, ya - .07, -d / 2 - over)], mul(c, .6), center=(0, ya, 0))
        for e in (-1, 1): branch(b, (s * (w / 2 + over), h - over * rise / (w / 2 + over) + .02, e * (d / 2 + over)), (0, h + rise + .05, e * (d / 2 + over)), .05, "#f4efe2", 4)
    for e in (-1, 1): b.poly([(-w / 2, h, e * d / 2), (w / 2, h, e * d / 2), (0, h + rise - .02, e * d / 2)], mul(rgb(colour), 1.2), center=(0, h, 0))
def hut(x, z, colour, roof_, base):
    b = boards(0, 0, 2.1, 2.15, 2.2, 0, colour); pitched(b, 2.1, 2.2, 2.15, .85, roof_, .2); f = Side(b, 0, 0, 2.1, 2.2, "B")
    f.box(0, 1.02, .03, 1.02, 1.95, .08, "#f4efe2"); f.box(0, .98, .06, .86, 1.8, .06, mul(rgb(colour), .72)); f.box(.3, 1, .1, .05, .16, .05, BRASS); f.pane(0, 1.62, .1, .4, .34, "#5d7680"); f.box(0, 2.5, .04, .34, .3, .05, "#f4efe2")
    [f.box(u, .12, .35 + .3 * i, 1.2, .1, .3, "#a58a69") for i, u in enumerate((0, 0))]; [b.box((a * .85, -.12, c * .9), (.16, .5, .16), "#5f4d3b") for a in (-1, 1) for c in (-1, 1)]
    put(k, b, W(x), base, z)
for i, (c, r_) in enumerate((("#4f93a3", "#e9e4d6"), ("#e8c15a", "#b34a3c"), ("#d9705c", "#e9e4d6"), ("#8fb58d", "#5d6f73"), ("#f0ead9", "#3f7f8c"), ("#e2a07c", "#6b4a3f"), ("#5f7fa8", "#e9e4d6"), ("#d7879a", "#5d6f73"))): hut(-208 + i * 2.9, 292.4, c, r_, ground(-208 + i * 2.9, 292.4) + .22)
def boathouse(x, z, w, d, colour, roof_, word):
    b = boards(0, 0, w, 3.4, d, 0, colour); pitched(b, w, d, 3.4, 1.9, roof_, .5); f = Side(b, 0, 0, w, d, "B")
    for u in (-w * .24, w * .24): f.box(u, 1.5, .04, w * .36, 2.8, .1, "#f4efe2"); [f.box(u + (i - 2) * w * .066, 1.45, .08, w * .06, 2.6, .06, "#5d6f73") for i in range(5)]
    f.box(0, 3.35, .1, w * .7, .5, .1, "#2f4a55"); lettering(f, word, 3.22, .17, .3, "#fff3d6")
    for q in "LR": s_ = Side(b, 0, 0, w, d, q); [window(s_, u, 1.9, 1.1, 1.1, "#f4efe2") for u in (-d * .25, d * .25)]
    [b.box((a * w / 2 * .92, -.4, c * d / 2 * .92), (.3, 1.4, .3), "#5f4d3b") for a in (-1, 0, 1) for c in (-1, 1)]; put(k, b, W(x), .75, z)
deck(-39.5, -24.5, 290, 302.6, .75); boathouse(-32, 295.4, 10.5, 7.6, "#8fa99b", "#4f6a70", "BOAT HIRE")
boathouse(91, 305, 9.5, 7.6, "#c9b58c", "#7a4438", "BAIT & TACKLE")

# Beach bar under palm thatch, open on the sea side.
def bar(x, z):
    b = Kit("bar"); b.weighted = True
    for i in range(38): b.box((-4.4 + (i + .5) * 8.8 / 38, .16, 0), (8.8 / 38 - .012, .08, 7), mul(rgb(R.choice(OAKS)), R.uniform(.9, 1.1)))
    for a in (-3.7, 0, 3.7):
        for c in (-2.8, 2.8): branch(b, (a, -.4, c), (a, 2.75, c), .11, "#7b6146", 8)
    b.box((0, .72, 1.1), (6.2, 1.02, .5), "#8c6a48"); [b.box((-3 + i * .3, .72, 1.37), (.27, .96, .04), mul(rgb("#b08d62"), R.uniform(.85, 1.1))) for i in range(21)]; b.box((0, 1.27, 1.15), (6.6, .08, .82), "#d6b98a"); b.box((0, 1.2, -2.5), (6, 2.2, .3), "#6b523a")
    for sh in range(3):
        b.box((0, 1.05 + sh * .5, -2.25), (5.8, .05, .34), "#c9a97c")
        for i in range(24): h = R.uniform(.2, .34); b.tube((-2.7 + i * .235, 1.08 + sh * .5, -2.25), .05, h, R.choice(["#2f6b43", "#c98a3c", "#8e2f35", "#dfe8e2", "#3f7f8c", "#e8c15a"]), 7, .025)
    for i in range(6): u = -2.6 + i * 1.04; b.tube((u, .2, 2.1), .19, .04, "#3a3f41", 10); b.tube((u, .2, 2.1), .03, .72, "#3a3f41", 6); b.tube((u, .9, 2.1), .19, .08, "#c9573f" if i % 2 else "#e9dcc0", 12)
    for lay in range(11):   # thatch: ragged overlapping skirts
        t = lay / 11; w_, d_ = 5.3 * (1 - t * .82), 4.4 * (1 - t * .9); y = 2.62 + 2.3 * t
        for (ax, az), (bx, bz) in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))):
            n = max(10, round(74 * (1 - t * .7))); u2, v2 = 5.3 * (1 - (t + .15) * .82), 4.4 * (1 - (t + .15) * .9)
            for i in range(n):
                p0, p1 = i / n, (i + 1) / n; L = lambda p, ww, dd: ((ax + (bx - ax) * p) * ww, (az + (bz - az) * p) * dd); a0, a1, c0, c1 = L(p0, w_, d_), L(p1, w_, d_), L(p0, max(.05, u2), max(.05, v2)), L(p1, max(.05, u2), max(.05, v2)); low = R.uniform(-.16, .04)
                b.poly([(a0[0], y + low, a0[1]), (a1[0], y + low, a1[1]), (c1[0], y + .4, c1[1]), (c0[0], y + .4, c0[1])], mul(rgb(R.choice(["#c4a469", "#b3925a", "#d1b47a", "#a88650"])), R.uniform(.85, 1.1)), center=(0, y - 3, 0))
    f = Side(b, 0, 0, 7.4, 8.8, "B"); f.box(0, 3.02, .12, 3.9, .72, .09, "#2f5a50"); f.box(0, 3.4, .12, 4.05, .07, .13, "#d6b98a"); f.box(0, 2.64, .12, 4.05, .07, .13, "#d6b98a"); lettering(f, "BEACH BAR", 2.84, .18, .4, "#fff3d6"); [branch(b, (u, 2.6, 4.4), (u, 3.5, 3.1), .04, "#7b6146", 5) for u in (-1.6, 1.6)]
    for i in range(11): t = i / 10; b.tube((-3.7 + 7.4 * t, 2.5 - .28 * math.sin(math.pi * t * 2) ** 2, 2.95), .045, .09, WARM, 6, .03, "lit")
    put(k, b, W(x), ground(x, z) + .02, z)
BAR = (-132, 300.5); bar(*BAR)
def table(x, z, c):
    y = ground(x, z); umbrella(x, z, 1.35, c, 0, 2.35); k.tube((W(x), y + .7, z), .48, .05, "#e9e2cf", 16)
    for a in range(3): t = a * 2.1 + .5; sx, sz = x + math.cos(t) * 1.02, z + math.sin(t) * 1.02; k.tube((W(sx), ground(sx, sz), sz), .2, .45, "#b08d62", 10); k.tube((W(sx), ground(sx, sz) + .45, sz), .22, .06, c, 12)
    places.append(("sit", x + math.cos(.5) * 1.02, y + .03, z + math.sin(.5) * 1.02, math.degrees(math.atan2(-math.cos(.5), -math.sin(.5)))))

# ---------------------------------------------------------------- on the sand
CANVAS = ["#d8483c", "#2f7f98", "#e8b53c", "#3f8f78", "#e2795a", "#3f6fa8"]; IVORY_ = "#f7f1e2"
def umbrella(x, z, r, c, tilt=.16, h=2.25):
    y = ground(x, z); b = Kit("u"); n = 16; b.tube((0, -.3, 0), .024, h + .42, "#efe9da", 7); b.tube((0, h + .1, 0), .03, .1, c, 7, .008)
    for i in range(n):
        a0, a1 = math.tau * i / n, math.tau * (i + 1) / n; tone = c if (i // 2) % 2 == 0 else IVORY_; rows = [(.02, h + .1), (.5 * r, h - .06), (r, h - .42)]; P = lambda a, q, d=0: (math.cos(a) * q[0], q[1] - d, math.sin(a) * q[0])
        for q0, q1 in zip(rows, rows[1:]): b.poly([P(a0, q1), P(a1, q1), P(a1, q0), P(a0, q0)], tone, "soft", (0, h - 2, 0)); b.poly([P(a0, q1, .02), P(a1, q1, .02), P(a1, q0, .02), P(a0, q0, .02)], mul(rgb(tone), .55), "soft", (0, h + 3, 0))
        m = (a0 + a1) / 2; e = rows[-1]; b.poly([P(a0, e), P(a1, e), P(a1, e, .1), P(m, e, .17), P(a0, e, .1)], mul(rgb(tone), .9), "soft", (0, h, 0))
        if i % 2 == 0: branch(b, (0, h * .72, 0), (math.cos(a0) * r * .5, h - .1, math.sin(a0) * r * .5), .008, "#d8d2c2", 4)
    ca, sa = math.cos(tilt), math.sin(tilt)
    for mat, (v, *_ ) in b.parts.items():
        for i, p in enumerate(v): v[i] = Vector((p.x, p.y * ca - p.z * sa, p.y * sa + p.z * ca))
    put(k, b, W(x), y, z)
def cloth(x, z, w, l, c, turn=0, lift=.03, base=None):
    """A towel that follows the sand, with a border and soft folds."""
    n = 7; ca, sa = math.cos(turn), math.sin(turn)
    def P(u, v): a, b = (u - .5) * w, (v - .5) * l; X, Z = x + a * ca - b * sa, z + a * sa + b * ca; return (W(X), (ground(X, Z) if base is None else base) + lift + .012 * math.sin(u * 9 + v * 13 + x), Z)
    for i in range(4):
        for j in range(n): q = [(i / 4, j / n), ((i + 1) / 4, j / n), ((i + 1) / 4, (j + 1) / n), (i / 4, (j + 1) / n)]; k.poly([P(*p) for p in q], IVORY_ if j in (1, n - 2) else c, "soft", (W(x), -9, z))
def lounger(x, z, c, towel=None, back=.55):
    """Slatted wood, a cushion and a raised head; the feet point to the sea."""
    y = ground(x, z); b = Kit("l")
    for a in (-1, 1): b.box((a * .32, .27, .1), (.05, .07, 1.35), "#b08d62"); [b.box((a * .3, .12, q), (.05, .3, .05), "#8c6a48") for q in (-.5, .7)]; branch(b, (a * .32, .29, -.55), (a * .32, .29 + math.sin(back) * .75, -.55 - math.cos(back) * .75), .025, "#b08d62", 5)
    for i in range(9): b.box((0, .32, -.5 + i * .155), (.66, .025, .11), mul(rgb("#c19c6d"), R.uniform(.88, 1.1)))
    rbox(b, (0, .37, .12), (.6, .08, 1.3), c, .03); m = Kit("m"); rbox(m, (0, .05, -.36), (.6, .08, .74), c, .03); rbox(m, (0, .12, -.6), (.42, .09, .2), IVORY_, .035)
    ca, sa = math.cos(-back), math.sin(-back)
    for mat, (v, f_, col, uv) in m.parts.items(): V, F, C, U = b.parts.setdefault(mat, ([], [], [], [])); o = len(V); V += [Vector((p.x, .33 + p.y * ca + p.z * sa, -.53 - p.y * sa * -1 + p.z * ca)) for p in v]; F += [tuple(o + i for i in q) for q in f_]; C += col; U += uv
    put(k, b, W(x), y, z)
def busy(x, z): return abs(x + 150) < 2.6 or (abs(x + 160) < 4.6 and abs(z - 313) < 4.5) or (abs(x - BAR[0]) < 11 and z < 309.5) or (x < -177 and z < 311) or shore(x) - z < 7.5
n_ = 0
for row, z in enumerate((302.2, 307.6, 313, 318.4)):
    for i in range(17):
        x = -197 + i * 5.3 + (row % 2) * 2.4 + R.uniform(-.35, .35); zz = z + R.uniform(-.4, .4)
        if x > -104 or busy(x, zz): continue
        c = CANVAS[(i * 2 + row) % 6]; umbrella(x, zz - .35, 1.25, c, R.uniform(.08, .24)); n_ += 1
        for s in (-1, 1):
            lx = x + s * .86; lounger(lx, zz + .25, IVORY_ if (i + row) % 2 else mul(rgb(c), .95), None, .5)
            if R.random() < .42: places.append(("lie", lx, ground(lx, zz) + .43, zz + 1.02, 0))
        k.box((W(x), ground(x, zz) + .19, zz + .1), (.34, .36, .34), "#b08d62"); k.tube((W(x + .05), ground(x, zz) + .37, zz + .1), .035, .13, R.choice(["#e8893c", "#8fc7d6", "#d8483c"]), 8, .045)
for i in range(24):       # towels nearer the water, some with their owners
    x = -203 + i * 4.1 + R.uniform(-1, 1); z = shore(x) - R.uniform(5.6, 7.4); t = R.uniform(-.35, .35); c = CANVAS[i % 6]
    if abs(x + 160) < 4 and z < 318 or x > -106: continue
    cloth(x, z, .95, 1.9, c, t)
    if i % 2 == 0: places.append(("lie" if i % 4 == 0 else "sit", x + (0 if i % 4 else math.sin(t) * -.8), ground(x, z) + (.06 if i % 4 == 0 else -.40), z + (.85 if i % 4 == 0 else 0), -math.degrees(t)))
    if i % 3 == 0: bx = x + .85; rbox(k, (W(bx), ground(bx, z) + .17, z - .4), (.5, .34, .32), ("#3f7f8c", "#e2795a", "#e8b53c")[i // 3 % 3], .05); rbox(k, (W(bx), ground(bx, z) + .37, z - .4), (.52, .07, .34), IVORY_, .025)
    if i % 5 == 1:         # sandcastle, bucket and ball
        sx, sz = x - 1.2, z + 1; g = ground(sx, sz); [k.tube((W(sx + a), g - .03, sz + b), .15, h, "#c9b080", 10, .11) for a, b, h in ((0, 0, .42), (.3, .12, .28), (-.26, .16, .3), (.04, .34, .26))]; k.tube((W(sx + .7), g, sz), .09, .18, "#d8483c", 10, .12)
        for u in range(6):
            for v in range(4): a0, a1, b0, b1 = math.tau * u / 6, math.tau * (u + 1) / 6, math.pi * v / 4, math.pi * (v + 1) / 4; S = lambda a, b: (W(sx - .8) + .17 * math.sin(b) * math.cos(a), g + .17 - .17 * math.cos(b), sz + .5 + .17 * math.sin(b) * math.sin(a)); k.poly([S(a0, b0), S(a1, b0), S(a1, b1), S(a0, b1)][: 4 if v else 4] if 0 < v < 3 else ([S(a0, b0), S(a1, b1), S(a0, b1)] if v == 0 else [S(a0, b0), S(a1, b0), S(a0, b1)]), CANVAS[u % 6] if u % 2 else IVORY_, "soft", (W(sx - .8), g + .17, sz + .5))
for x, z, c in ((-141.5, 306, "#2f7f98"), (-137, 307.6, "#d8483c"), (-127.5, 307.2, "#e8b53c"), (-123, 305.2, "#3f8f78")): table(x, z, c)
# Boardwalks laid on the sand.
def walk(x0, z0, x1, z1, w):
    n = round(math.hypot(x1 - x0, z1 - z0) / .22)
    for i in range(n):
        t = (i + .5) / n; x, z = x0 + (x1 - x0) * t, z0 + (z1 - z0) * t; along = abs(x1 - x0) > abs(z1 - z0); k.box((W(x), ground(x, z) + .05, z), (.205, .055, w + R.uniform(-.04, .04)) if along else (w + R.uniform(-.04, .04), .055, .205), mul(rgb(R.choice(OAKS)), R.uniform(.9, 1.15)))
walk(-150, 289, -150, 315, 2.3); walk(-210, 295.4, -151.2, 295.4, 1.7); walk(-148.8, 295.4, -106, 295.4, 1.7)
# Lifeguard tower.
def tower(x, z):
    b = Kit("t"); red = "#d8483c"
    for a in (-1.1, 1.1):
        for c in (-1.1, 1.1): branch(b, (a * 1.25, -.4, c * 1.25), (a, 2.1, c), .085, "#e9dfc9", 8)
    for a in (-1, 1): branch(b, (a * 1.35, .3, -1.35), (a * 1.15, 1.9, 1.15), .04, "#e9dfc9", 5); branch(b, (-1.3, .5, a * 1.3), (1.15, 1.9, a * 1.15), .04, "#e9dfc9", 5)
    for i in range(16): b.box((-1.75 + (i + .5) * 3.5 / 16, 2.14, .15), (.2, .07, 3.6), mul(rgb(R.choice(OAKS)), R.uniform(.9, 1.1)))
    h = boards(0, 0, 2.2, 1.95, 1.7, 0, red); pitched(h, 2.2, 1.7, 1.95, .55, "#e9e4d6", .4); f = Side(h, 0, 0, 2.2, 1.7, "B"); f.box(0, 1.1, .02, 1.7, 1.2, .08, IVORY_); f.pane(0, 1.12, .07, 1.5, 1, "#5d7680"); f.box(0, .3, .05, 1.5, .3, .06, IVORY_); lettering(f, "LIFEGUARD", .22, .09, .19, "#b4332a"); put(b, h, 0, 2.17, -.55)
    for a in (-1.7, 1.7): [b.box((a, 2.7, c), (.06, 1.05, .06), IVORY_) for c in (-.4, .7, 1.85)]; b.box((a, 3.2, .75), (.07, .06, 2.3), IVORY_); b.box((a, 2.75, .75), (.05, .05, 2.3), IVORY_)
    b.box((0, 3.2, 1.86), (3.4, .06, .07), IVORY_)
    for i in range(8): b.box((2.6 + 0 * i, .18 + i * .26, -1.7 + i * .3), (.9, .06, .26), "#a58a69")
    for a in (2.18, 3.02): branch(b, (a, 0, -1.9), (a, 2.15, .7), .05, "#e9dfc9", 5)
    b.box((2.2, 2.14, 1.1), (1.7, .07, 1), "#a58a69")
    b.tube((-1.9, 2.1, 1.9), .03, 3.2, IVORY_, 6); [b.poly([(-1.9 - i * .28, 5.2 + .05 * math.sin(i), 1.9 + .06 * math.sin(i * 1.7)), (-2.18 - i * .28, 5.2 + .05 * math.sin(i + 1), 1.9 + .06 * math.sin(i * 1.7 + 1.7)), (-2.18 - i * .28, 4.6 + .05 * math.sin(i + 1), 1.9 + .06 * math.sin(i * 1.7 + 1.7)), (-1.9 - i * .28, 4.6 + .05 * math.sin(i), 1.9 + .06 * math.sin(i * 1.7))], "#d8483c" if i < 9 else "#e8b53c", "soft") for i in range(4)]
    put(k, b, W(x), ground(x, z), z)
tower(-160, 313); places.append(("stand", -160.6, ground(-160, 313) + 2.19, 314.2, 0))
# Volleyball.
vx, vz = -188, 303.6; g = ground(vx, vz)
for s in (-1, 1): k.tube((W(vx), g - .2, vz + s * 4.6), .05, 2.75, "#e8b53c", 8); [rope((vx + s * 8, ground(vx + s * 8, vz) + .03, vz - 4), (vx + s * 8, ground(vx + s * 8, vz) + .03, vz + 4), 0, .02, "#2f6f9a", 3), rope((vx - 8, ground(vx, vz + s * 4) + .04, vz + s * 4), (vx + 8, ground(vx, vz + s * 4) + .04, vz + s * 4), 0, .02, "#2f6f9a", 4)]
for i in range(24): z = vz - 4.6 + i * .4; rope((vx, g + 1.55, z), (vx, g + 2.42, z), 0, .007, "#e9e4d6", 1)
for j in range(5): rope((vx, g + 1.55 + j * .215, vz - 4.6), (vx, g + 1.55 + j * .215, vz + 4.6), .03, .028 if j in (0, 4) else .007, IVORY_, 4)
for x, z, t in ((-192, 302, 90), (-191.5, 305.6, 90), (-184.4, 301.7, 270), (-184, 305.2, 270)): places.append(("stand", x, ground(x, z), z, t))
# Kayaks on a rack, surfboards, a hauled-out rowing boat, showers and bins.
def kayak(x, y, z, c, l=3.4, w=.36):
    n = 10; ring = lambda t: [(math.cos(a) * w * math.sin(math.pi * min(.96, max(.04, t))) ** .6, math.sin(a) * .19 * math.sin(math.pi * min(.96, max(.04, t))) ** .5 + .06 * (2 * t - 1) ** 2) for a in (math.tau * i / 10 for i in range(10))]
    rows = [[(W(x + (t - .5) * l), y + q, z + p) for p, q in ring(t)] for t in (i / n for i in range(n + 1))]
    for i in range(n):
        for j in range(10): e = (j + 1) % 10; m = (W(x + ((i + .5) / n - .5) * l), y, z); k.poly([rows[i][j], rows[i][e], rows[i + 1][e], rows[i + 1][j]], c, "soft", m)
    k.tube((W(x), y + .17, z), .2, .03, "#24302f", 12)
for i, c in enumerate(("#d8483c", "#e8b53c", "#2f7f98", "#e2795a")): kayak(-111, ground(-111, 299) + .45 + (i // 2) * .62, 299 + (i % 2) * .85, c)
for s in (-1, 1): [k.box((W(-111 + s * 1.2), ground(-111, 299) + .75, 299 + a), (.08, 1.5, .08), "#8c6a48") for a in (-.5, .45, 1.4)]; [k.box((W(-111 + s * 1.2), ground(-111, 299) + h, 299.45), (.07, .07, 2), "#8c6a48") for h in (.24, .86)]
for i, c in enumerate(("#3f8f78", "#e8b53c", "#d8483c", "#3f6fa8", "#e2795a")):
    b = Kit("s"); n = 12; pts = [(math.sin(math.pi * (j / n) ** .8) * .26, j / n * 2.1) for j in range(n + 1)]; out = [(p, y) for p, y in pts] + [(-p, y) for p, y in pts[-2:0:-1]]
    for e in (-.03, .03): b.poly([(p, y, e) for p, y in out], c if e > 0 else IVORY_, "soft", (0, 1, 0))
    for (p, y), (q, w_) in zip(out, out[1:] + out[:1]): b.poly([(p, y, -.03), (q, w_, -.03), (q, w_, .03), (p, y, .03)], IVORY_, "soft", (0, 1, 0))
    b.box((0, 1.05, .034), (.05, 1.7, .006), IVORY_, "soft"); put(k, b, W(-117.6 + i * .62), ground(-116, 297.4) + .02, 297.4, .1)
k.box((W(-116.3), ground(-116, 297.3) + 1.1, 297.25), (3.3, .07, .07), "#8c6a48"); [k.box((W(x), ground(-116, 297) + .6, 297.25), (.08, 1.2, .08), "#8c6a48") for x in (-118, -114.7)]
boat = prop("Rowboat", "#8a5f3c"); [put(k, boat, W(x), ground(x, z) + .22, z, t) for x, z, t in ((-103.5, 303.5, .5), (-100.6, 301.2, .8))]
for x in (-154.5, -145.5): g = ground(x, 297.6); k.tube((W(x), g, 297.6), .55, .06, "#cfcabd", 14); k.tube((W(x), g, 297.6), .05, 2.3, "#aeb8ba", 8); branch(k, (W(x), g + 2.25, 297.6), (W(x), g + 2.3, 298), .03, "#aeb8ba", 6); k.tube((W(x), g + 2.2, 298), .09, .05, "#aeb8ba", 10)
for x in (-172, -147.5, -121): g = ground(x, 296.9); k.tube((W(x), g, 296.9), .27, .85, "#3f7f8c", 12, .3); k.tube((W(x), g + .85, 296.9), .32, .06, "#e9e4d6", 12)
# Swimming area: a line of floats.
prev = None
for i in range(47):
    x = -206 + i * 2.1; z = shore(x) + 15 + 5 * math.sin(math.pi * i / 46); k.tube((W(x), -.27, z), .14, .3, "#e2553f" if i % 3 else "#f7f1e2", 9, .11)
    if prev: rope((prev[0], -.12, prev[1]), (x, -.12, z), .05, .015, "#e9e4d6", 2)
    prev = (x, z)
# Marram grass on the dunes and along the promenade.
def tuft(x, z, s):
    g = ground(x, z) - .04
    for i in range(11):
        a = R.uniform(0, math.tau); l = s * R.uniform(.6, 1.1); r0 = R.uniform(0, .12); q = R.uniform(.25, .6); w_ = .014 * s + .006; ca, sa = math.cos(a), math.sin(a); col = mul(rgb(R.choice(["#8d9a5c", "#a3a566", "#7b8c52", "#b8ac74"])), R.uniform(.85, 1.1)); P = lambda t, e: (W(x + ca * (r0 + q * l * t * t) - sa * e), g + l * (t - .22 * t * t), z + sa * (r0 + q * l * t * t) + ca * e)
        k.poly([P(0, -w_), P(0, w_), P(.55, w_ * .8), P(.55, -w_ * .8)], col, "leaf"); k.poly([P(.55, -w_ * .8), P(.55, w_ * .8), P(1, 0)], mul(col, 1.15), "leaf")
made = 0
for i in range(2600):
    x = R.uniform(-242, -82); z = R.uniform(289.8, 312); edge_ = max(step(-214, -230, x) if False else (1 - step(-232, -213, x)), step(-104, -92, x)); near = 1 - step(290.4, 293.6, z)
    if noise.noise(Vector((x / 5, z / 4, 0))) + .15 < .42 - max(edge_ * .75, near * .5) or shore(x) - z < 9 or abs(x + 150) < 2.2 or abs(x + 197.8) < 12.6 and z < 296.6 or abs(z - 295.4) < 1.5 and -211 < x < -105 or abs(x + 188) < 9 and 298 < z < 309.5: continue
    tuft(x, z, R.uniform(.5, .95)); made += 1
    if made > 560: break
# Low rope fence that keeps feet off the dunes.
for x0, x1 in ((-240, -214), (-103, -84)):
    p = None; x = x0
    while x <= x1:
        z = min(shore(x) - 8, 303); g = ground(x, z); k.box((W(x), g + .3, z), (.09, .9, .09), "#8c7356")
        if p: rope((p[0], p[1] + .62, p[2]), (x, g + .62, z), .12, .018)
        p = (x, g, z); x += 2.6
for x, z, s in [(-213, 297.5, 1), (-206, 299.5, .85), (-176.5, 292.4, 1.1), (-172, 298.6, .9), (-167, 291.8, 1), (-156, 292.2, .95), (-144.2, 292, 1.05), (-139.8, 297.6, .85), (-123.6, 297.8, 1), (-121, 292.2, .9), (-107.5, 293, 1.1), (-104, 298, .9), (-97, 294, 1), (-222, 294, 1.05), (-230, 297, .9), (-91, 299, .85), (-56, 291.5, 1), (-46, 292, .9), (-16, 291.6, 1), (22, 291.8, .9), (34, 291.4, 1.05), (58, 292, .95), (72, 291.5, 1), (104, 292, .9), (112, 291.6, 1)]: palms.append((x, ground(x, z) - .06, z, s))
for x, z, yaw in ((-196, 0, 90), (-176, 0, 270), (-128, 0, 90), (-118, 0, 270)): zz = shore(x) - 2.2; places.append(("walk", x, ground(x, zz), zz, yaw))
for x, off, yaw in ((-184, 1.2, 180), (-183, 1.4, 200), (-169, .9, 180), (-141, 1.2, 180), (-140.1, 1.5, 230), (-125, 1.1, 150)): z = shore(x) - off; places.append(("stand", x, ground(x, z), z, yaw))
places.append(("stand", -133.4, ground(*BAR) + .22, 300.2, 0)); places.append(("stand", -130.2, ground(*BAR) + .22, 300.2, 0))
clear(); objs = k.objects("-base"); export("Beach", objs); save_props(k)
(OUT / "beach.json").write_text(json.dumps({"places": [{"kind": a, "x": round(x, 2), "y": round(y, 3), "z": round(z, 2), "yaw": round(t % 360, 1)} for a, x, y, z, t in places], "palms": [{"x": x, "y": round(y, 3), "z": z, "scale": s} for x, y, z, s in palms]}))
print("BEACH_READY", json.dumps(report), n_, "umbrellas", made, "tufts", len(places), "people")
sea = Kit("sea"); sea.poly([(-300, -.2, 280), (300, -.2, 280), (300, -.2, 600), (-300, -.2, 600)], "#2f8fa0", center=(0, -50, 400))
scene([k, sea], [(0, 0)] * 2, [("beach-over.png", (158, 34, 352), (155, 0, 300)), ("beach-low.png", (142, 4.2, 326), (150, .8, 303)), ("beach-bar.png", (128, 5, 317), (133, 1.4, 300)), ("beach-tower.png", (168, 3.4, 325), (163, 2, 310)), ("beach-pier.png", (52, 14, 322), (72, 1, 340)), ("beach-huts.png", (196, 4.5, 309), (199, 1.2, 293))])
