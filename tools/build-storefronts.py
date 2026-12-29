"""The player's own restaurants, cafes and supermarkets, finished on every side and on the roof.

Run: blender --background --factory-startup --python-exit-code 3 --python tools/build-storefronts.py
Front is -z. The front glazing is clear, so the real dining room or sales floor shows behind it.
Every shell keeps the footprint of the room inside it; BusinessStorefronts.cs places them.
"paint" surfaces are near white and take the owner's chosen colour in the game.
Markets have three parts: base, upper (one per extra sales floor) and roof.
Restaurants and cafes are always one floor. Their parts are base, plus either closed (a plain
roof) or terrace (the rooftop terrace, which the game opens at restaurant level 5).
"""
from pathlib import Path
source = (Path(__file__).resolve().parent / "build-city-look.py").read_text(encoding="utf-8")
exec(compile(source.split("clear()\nkits = [")[0], "build-city-look.py", "exec"))
report.clear()

F, R = -8.0, 9.94                       # front glass line and rear wall
CZ, D = (F + R) / 2, R - F
H, T = 4.95, .2                         # ground floor height, wall thickness
WARM, BRASS, STEEL, DARK, STONE = "#ffe3ad", "#c9a35c", "#c8cfd1", "#2e373a", "#efe7d6"
PAINT = "#f4f4f4"

def shell(k, W, half, back, wall, mat, floor="#a77d55"):
    """Pavement, floor, ceiling and three solid walls. The front is left open for glazing."""
    k.box((0, .035, (back - 9.94) / 2), (half * 2, .07, back + 9.94), "#c9c1b0")
    for i in range(1, 12): k.box((-half + i * half / 6, .072, -9), (.035, .01, 1.85), "#a89f8e")
    k.box((0, .072, -9), (half * 2 - .1, .01, .035), "#a89f8e")
    k.box((0, .22, CZ), (W + .16, .44, D + .1), "#8f887a", ground=.8)
    k.box((0, .438, CZ), (W - .4, .012, D - .3), floor)
    k.box((0, H - .08, CZ), (W - .3, .16, D), "#efe9dc", bottom=True)
    for x in (-W / 4, 0, W / 4): k.box((x, H - .19, CZ - 1), (.22, .06, 11), WARM, "lit", bottom=True)
    for e in (-1, 1): k.box((e * (W / 2 - T / 2), H / 2, CZ), (T, H, D), wall, mat, .82)
    k.box((0, H / 2, R - .07), (W, H, .14), wall, mat, .82)
    k.box((0, 2.6, R - .15), (W - .6, 4.2, .02), "#e4d9c3")
    return {q: Side(k, 0, CZ, W, D, q) for q in "FBLR"}

def front(s, W, bays, frame, head=3.95, sill=.75, door=2, bulk=PAINT, bulkmat="paint", mull=.14):
    """Glazed front: clear panes, transoms, a panelled stall riser and double doors in the middle."""
    step = (W - .5) / bays; mid = bays // 2
    for i in range(bays):
        u = (i + .5 - bays / 2) * step
        if i == mid:
            s.pane(u, (.46 + head) / 2, .0, step - .1, head - .46, "#d5e2e2", "clear")
            for e in (-1, 0, 1): s.box(u + e * (step / 2 - .1) if e else u, 1.75, .04, .1, 2.6, .14, frame)
            s.box(u, 3.06, .04, step, .12, .16, frame); s.box(u, .56, .04, step - .1, .2, .1, frame)
            for e in (-1, 1): s.box(u + e * .16, 1.6, .14, .05, 1, .05, BRASS)
        else:
            s.pane(u, (sill + head) / 2, 0, step - .1, head - sill, "#d5e2e2", "clear")
            s.box(u, (sill + .44) / 2, .04, step, sill - .44, .2, bulk, bulkmat); s.box(u, sill, .08, step + .02, .09, .3, frame)
            s.box(u, (sill + .44) / 2, .16, step - .5, (sill - .44) * .55, .04, mul(rgb(bulk), .82), bulkmat)
            s.box(u, 3.12, .02, step - .1, .07, .08, frame)
    for i in range(bays + 1): s.box((i - bays / 2) * step, (head + .44) / 2, .04, mull, head - .44, .2, frame)
    s.box(0, head, .04, W - .4, .12, .22, frame)

def pane(s, u, y, w, h, frame, lit=False, cols=2, rows=1, trim=None, o=0, curtain=True):
    k = s.k
    if trim: s.box(u, y, o + .03, w + .42, h + .42, .08, trim)
    s.box(u, y, o + .05, w + .16, h + .16, .1, frame)
    s.pane(u, y, o + .105, w, h, WARM if lit else mul(rgb("#557480"), k.rnd.uniform(.85, 1.2)), "lit" if lit else "glass")
    if curtain and not lit:
        for e in (-1, 1): s.pane(u + e * w * .42, y, o + .112, w * .15, h, "#d9d2c2", "solid")
    for i in range(1, cols): s.box(u + w * (i / cols - .5), y, o + .12, .055, h, .04, frame)
    for i in range(1, rows): s.box(u, y + h * (i / rows - .5), o + .12, w, .05, .04, frame)
    s.box(u, y - h / 2 - .14, o + .1, w + .34, .1, .2, trim or frame)

def door(s, u, frame, lamp=True, w=1.15):
    s.box(u, 1.55, .04, w + .24, 2.3, .1, frame); s.box(u, 1.5, .1, w, 2.12, .06, PAINT, "paint")
    for y in (1.05, 2): s.box(u, y, .14, w * .7, .68, .03, "#d9d9d9", "paint")
    s.box(u + w * .36, 1.5, .17, .06, .2, .07, BRASS); s.box(u, .3, .12, w + .5, .28, .24, "#a79f90")
    s.box(u, 2.86, .12, w + .7, .09, .24, frame, bottom=True)
    if lamp: s.box(u + w * .5 + .34, 2.35, .1, .16, .3, .16, WARM, "lit", bottom=True)

def stripes(s, u, y, w, reach, drop, n=None, other="#fbf6ea", ends=True):
    """Striped canvas awning with a scalloped valance."""
    n = n or max(5, round(w / .42)); c = s.p(u, y - 2, 0); step = w / n
    for i in range(n):
        a, b = u - w / 2 + i * step, u - w / 2 + (i + 1) * step; col, mat = ((PAINT, "paint") if i % 2 == 0 else (other, "solid"))
        s.k.poly([s.p(a, y, .05), s.p(b, y, .05), s.p(b, y - drop, reach), s.p(a, y - drop, reach)], col, mat, c)
        low = y - drop - .2; m = (a + b) / 2
        s.k.poly([s.p(a, y - drop, reach), s.p(b, y - drop, reach), s.p(b, low, reach), s.p(m + step * .25, low - .09, reach), s.p(m - step * .25, low - .09, reach), s.p(a, low, reach)], mul(rgb(col), .9), mat, s.p(u, y - drop, 0))
        s.k.poly([s.p(a, y - .04, .05), s.p(b, y - .04, .05), s.p(b, y - drop - .04, reach), s.p(a, y - drop - .04, reach)], mul(rgb(col), .6), mat, s.p(u, y + 3, 0))
    if ends:
        for e in (-1, 1): q = u + e * w / 2; s.k.poly([s.p(q, y, .05), s.p(q, y - drop, reach), s.p(q, y - drop - .2, reach), s.p(q, y - drop, .05)], mul(rgb(PAINT), .85), "paint", s.p(u, y - 1, .1))

def lamp(s, u, y):
    s.box(u, y + .28, .12, .06, .08, .26, DARK); s.box(u, y + .2, .24, .24, .06, .24, DARK, bottom=True); s.box(u, y, .24, .16, .3, .16, WARM, "lit", bottom=True); s.box(u, y - .18, .24, .2, .05, .2, DARK, bottom=True)

def planter(k, x, z, w=1.6, d=.6, h=.55, colour="#7a5a40", y=.07, blooms=("pink", "white", "yellow", "violet")):
    k.box((x, y + h / 2, z), (w, h, d), colour); k.box((x, y + h, z), (w + .08, .07, d + .08), mul(rgb(colour), 1.25))
    n = max(2, round(w / .5))
    for i in range(n): shrub(k, (x + ((i + .5) / n - .5) * w * .92, y + h, z), .3, None, 1, blooms[i % len(blooms)])

def turned(k, x, y, z, rings, colour, n=20, mat="solid"):
    """A smooth turned shape from (height, radius) pairs."""
    for (h0, r0), (h1, r1) in zip(rings, rings[1:]):
        for i in range(n):
            a, b = math.tau * i / n, math.tau * (i + 1) / n; P = lambda t, h, r: (x + math.cos(t) * r, y + h, z + math.sin(t) * r); q = [P(a, h0, r0)] + ([P(b, h0, r0)] if r0 > .001 else []) + ([P(b, h1, r1)] if r1 > .001 else []) + [P(a, h1, r1)]
            c = (x, y + (h0 + h1) / 2 - (r0 - r1 if abs(h1 - h0) < .02 else 0) * 0 - (9 if abs(h1 - h0) < .015 else 0), z); k.poly(q, colour, mat, c)

def topiary(k, x, z, h=1.5, colour="#3f484c", y=.07):
    """A clipped bay tree: glazed pot with a rolled rim on feet, soil, two twined stems and a dense round head of leaves."""
    r = k.rnd; turned(k, x, y, z, [(0, .19), (.03, .21), (.30, .28), (.38, .29), (.385, .325), (.44, .335), (.455, .31), (.45, .285), (.40, .28)], colour); k.tube((x, y + .36, z), .275, .045, "#3d2c20", 14, .26)
    for i in range(16): a = i * 2.4; q = .06 + (i % 5) * .045; k.box((x + math.cos(a) * q, y + .412, z + math.sin(a) * q), (.05, .02, .035), ("#6d5340", "#57422f", "#7d6049")[i % 3], turn=a)
    stem = lambda t, s_: (x + math.sin(t * 5 + s_) * .032, y + .4 + t * (h - .72), z + math.cos(t * 5 + s_) * .032)
    for s_ in (0, math.pi):
        for i in range(7): p, q = Vector(stem(i / 7, s_)), Vector(stem((i + 1) / 7, s_)); ring = lambda c: [c + Vector((math.cos(v) * .019, 0, math.sin(v) * .019)) for v in (0, 1.257, 2.513, 3.77, 5.027)]; A, B = ring(p), ring(q); [k.poly([A[v], A[(v + 1) % 5], B[(v + 1) % 5], B[v]], "#5d4631", center=(p + q) / 2) for v in range(5)]
    c, R_ = Vector((x, y + h - .12, z)), .33; turned(k, x, c.y, z, [(-.27, .02), (-.20, .19), (0, .27), (.20, .19), (.27, .02)], "#24391d", 12, "leaf")
    for i in range(420):
        v = 1 - 2 * (i + .5) / 420; a = i * 2.39996; o = Vector((math.cos(a) * math.sqrt(1 - v * v), v, math.sin(a) * math.sqrt(1 - v * v))); p = c + o * R_ * r.uniform(.8, .97); d = (o + Vector((r.uniform(-1, 1), r.uniform(-.5, .9), r.uniform(-1, 1))) * .8).normalized(); e = d.cross(o).normalized() * .017; L = r.uniform(.05, .085)
        k.poly([p, p + d * L * .5 + e, p + d * L, p + d * L * .5 - e], mul(rgb(("#3c5e2b", "#4d7436", "#5f8842", "#456a31")[i % 4]), r.uniform(.8, 1.2) * (.82 + .25 * max(0, o.y))), "leaf", c)

def ac(k, x, y, z, w=1.7, d=1.2, h=1.05, fans=2):
    """Rooftop unit: louvred casing, fans in rings, feet."""
    for e in (-1, 1): k.box((x, y + .08, z + e * d * .35), (w, .16, .12), "#5a6062")
    k.box((x, y + .16 + h / 2, z), (w, h, d), "#c3c8c8", ground=.85)
    for i in range(6):
        for e in (-1, 1): k.box((x, y + .32 + i * (h - .3) / 5, z + e * d / 2), (w * .86, .05, .05), "#8d9596")
    for i in range(fans):
        u = x + ((i + .5) / fans - .5) * w; r = min(w / fans, d) * .4
        k.tube((u, y + .16 + h, z), r, .1, "#8d9596", 14); k.tube((u, y + .262 + h, z), r * .82, .01, "#33393b", 14)
        for j in range(4): k.box((u, y + .285 + h, z), (r * 1.5, .02, .1), "#aab1b2", turn=j * math.pi / 4)

def duct(k, x, y, z0, z1, tall=1.5):
    """Kitchen extract: a run across the roof and a cowled flue."""
    k.box((x, y + .5, (z0 + z1) / 2), (.6, .5, abs(z1 - z0)), "#b8bfc0")
    n = max(2, int(abs(z1 - z0) / .8))
    for i in range(n + 1): k.box((x, y + .5, z0 + (z1 - z0) * i / n), (.68, .58, .07), "#929a9b")
    k.tube((x, y, z1), .34, tall, "#b8bfc0", 12); k.tube((x, y + tall, z1), .5, .12, "#929a9b", 12); k.tube((x, y + tall + .22, z1), .5, .26, "#7d8586", 12, .08)

def skylight(k, x, y, z, w=1.8, d=2.4, lit=False):
    k.box((x, y + .16, z), (w + .24, .32, d + .24), "#d9d5c8"); a, b, m = w / 2, d / 2, y + .75
    k.hull([[(x - a, y + .32, z - b), (x - a, y + .32, z + b), (x, m, z + b), (x, m, z - b)], [(x + a, y + .32, z - b), (x + a, y + .32, z + b), (x, m, z + b), (x, m, z - b)],
            [(x - a, y + .32, z - b), (x + a, y + .32, z - b), (x, m, z - b)], [(x - a, y + .32, z + b), (x + a, y + .32, z + b), (x, m, z + b)]], WARM if lit else "#7fa3ae", "lit" if lit else "glass")
    k.box((x, m, z), (.09, .07, d + .06), "#e9e5d8")
    for i in range(4):
        zz = z + (i / 3 - .5) * d
        for e in (-1, 1): k.hull([[(x, m + .03, zz - .03), (x, m + .03, zz + .03), (x + e * a, y + .35, zz + .03), (x + e * a, y + .35, zz - .03)]], "#e9e5d8")

def deck(k, cx, cz, w, d, y, wall, coping, para=.65, colour="#9a9b95", mat="solid"):
    """Flat roof: seamed membrane, parapets with coping, outlets and a walkway."""
    t = .24; k.box((cx, y + .04, cz), (w - .1, .1, d - .1), colour, bottom=True)
    for i in range(1, int(w / 1.6)): k.box((cx - w / 2 + i * 1.6, y + .095, cz), (.05, .012, d - .5), mul(rgb(colour), .82))
    for e in (-1, 1):
        k.box((cx + e * (w / 2 - t / 2), y + para / 2, cz), (t, para, d), wall, mat); k.box((cx, y + para / 2, cz + e * (d / 2 - t / 2)), (w, para, t), wall, mat)
        k.box((cx + e * (w / 2 - t / 2), y + para + .04, cz), (t + .12, .09, d + .12), coping); k.box((cx, y + para + .04, cz + e * (d / 2 - t / 2)), (w + .12, .09, t + .12), coping)
    for i in range(5): k.box((cx - w * .36, y + .11, cz - d * .3 + i * d * .14), (.9, .04, .9), mul(rgb(colour), 1.18))

def solar(k, cx, cz, y, cols=3, rows=2):
    """Tilted panels on slim frames, finished underneath as well."""
    for i in range(cols):
        for j in range(rows):
            x, z = cx + (i - (cols - 1) / 2) * 2, cz + (j - (rows - 1) / 2) * 1.9; q = [(x - .9, y + .2, z - .7), (x + .9, y + .2, z - .7), (x + .9, y + .75, z + .7), (x - .9, y + .75, z + .7)]
            k.poly(q, "#2d4766", "glass", (x, y - 3, z)); k.poly([(a, b - .05, c) for a, b, c in q], "#c9cfd0", center=(x, y + 9, z))
            for e in (-1, 0, 1): k.poly([(x + e * .6 - .02, y + .215, z - .69), (x + e * .6 + .02, y + .215, z - .69), (x + e * .6 + .02, y + .765, z + .69), (x + e * .6 - .02, y + .765, z + .69)], "#9fb0bd", center=(x, y - 3, z))
            for e in (-1, 1): k.box((x + e * .8, y + .36, z + .62), (.06, .72, .06), "#8d9596"); k.box((x + e * .8, y + .1, z - .62), (.06, .2, .06), "#8d9596")

def pipes(s, us, h, colour):
    for u in us:
        s.box(u, h / 2, .1, .11, h - .2, .11, colour); s.box(u, h - .1, .12, .3, .26, .22, colour)
        for y in (1, 2.6, 4): s.box(u, y, .1, .17, .06, .15, colour)

def rear(s, W, frame, sign=True):
    """Staff door, delivery doors, meter boxes and a bin store."""
    door(s, -W * .22, frame); w = 2.3; u = W * .14
    s.box(u, 1.7, .03, w + .3, 2.7, .1, frame)
    for i in range(9): s.box(u, .6 + i * .27, .09, w, .24, .05, mul(rgb("#aab2b2"), 1.05 if i % 2 else .92))
    s.box(u, 3.2, .16, w + .8, .1, .32, frame, bottom=True)
    s.box(W * .33, 1.2, .1, .5, .7, .18, "#8d9596"); s.box(W * .37, 1.1, .1, .3, .5, .18, "#a9b0b0")
    for i, c in enumerate(("#3f6b4f", "#3a4a58")): s.box(-W * .38 + i * .75, .62, .14, .62, .95, .26, c); s.box(-W * .38 + i * .75, 1.13, .15, .68, .08, .28, mul(rgb(c), .7))

def tiles(k, cx, cz, w, d, y, rise, colour, over=.3, ridge=None):
    """Hipped roof covered in rows of clay or slate tiles."""
    a, b = w / 2 + over, d / 2 + over; r = max(0, b - a) if ridge is None else ridge; n = 13
    k.box((cx, y - .07, cz), (2 * a, .16, 2 * b), STONE, bottom=True)
    lerp = lambda p, q, t: tuple(p[i] + (q[i] - p[i]) * t for i in range(3))
    top0, top1 = (cx, y + rise, cz - r), (cx, y + rise, cz + r)
    faces = [((cx - a, y, cz - b), (cx + a, y, cz - b), top0, top0), ((cx + a, y, cz + b), (cx - a, y, cz + b), top1, top1), ((cx - a, y, cz + b), (cx - a, y, cz - b), top0, top1), ((cx + a, y, cz - b), (cx + a, y, cz + b), top1, top0)]
    for p0, p1, q1, q0 in faces:
        for i in range(n):
            t0, t1 = i / n, (i + 1) / n; a0, b0, a1, b1 = lerp(p0, q0, t0), lerp(p1, q1, t0), lerp(p0, q0, t1), lerp(p1, q1, t1)
            lip = lambda p: (p[0], p[1] + .07, p[2]); m = max(1, round(math.dist(a0, b0) / .75))
            for j in range(m):
                c = mul(rgb(colour), k.rnd.uniform(.84, 1.14)); u, v = j / m, (j + 1) / m
                k.poly([lip(lerp(a0, b0, u)), lip(lerp(a0, b0, v)), lerp(a1, b1, v), lerp(a1, b1, u)], c, center=(cx, y - 6, cz))
            k.poly([a0, b0, lip(b0), lip(a0)], mul(rgb(colour), .5), center=(cx, y - 1, cz))
    for p, q in ((faces[0][0], top0), (faces[0][1], top0), (faces[1][0], top1), (faces[1][1], top1), (top0, top1)):
        m = max(1, round(math.dist(p, q) / .45))
        for i in range(m): x, yy, z = lerp(p, q, (i + .5) / m); k.box((x, yy + .1, z), (.26, .14, .26), mul(rgb(colour), .8 if i % 2 else 1.05), turn=.78)

def chimney(k, x, y, z, h, colour="#a5654c"):
    k.box((x, y + h / 2, z), (.95, h, .8), colour, "masonry"); k.box((x, y + h, z), (1.15, .16, 1), STONE)
    for e in (-1, 1): k.tube((x + e * .23, y + h + .08, z), .15, .42, "#b56b4c", 9, .12)

def parasol(k, x, y, z, r=1.05):
    k.tube((x, y, z), .22, .08, DARK, 10); k.tube((x, y, z), .035, 2.1, "#e8e2d4", 6); n = 8
    for i in range(n):
        a, b = math.tau * i / n, math.tau * (i + 1) / n; P = lambda t, yy, q=r: (x + math.cos(t) * q, yy, z + math.sin(t) * q); c, m = (PAINT, "paint") if i % 2 else ("#fbf6ea", "solid")
        k.poly([P(a, y + 1.95), P(b, y + 1.95), (x, y + 2.45, z)], c, m, (x, y, z)); k.poly([P(a, y + 1.95), P(b, y + 1.95), P(b, y + 1.8), P(a, y + 1.8)], mul(rgb(c), .88), m, (x, y + 1.85, z))
        k.poly([P(a, y + 1.93), P(b, y + 1.93), (x, y + 2.4, z)], mul(rgb(c), .6), m, (x, y + 9, z))

def rod(k, a, b, r, colour, n=6):
    a, b = Vector(a), Vector(b); d = (b - a).normalized(); u = d.cross(Vector((0, 1, 0)) if abs(d.y) < .9 else Vector((1, 0, 0))).normalized(); v = d.cross(u); R_ = lambda c: [c + (u * math.cos(i * math.tau / n) + v * math.sin(i * math.tau / n)) * r for i in range(n)]; p, q = R_(a), R_(b)
    for i in range(n): k.poly([p[i], p[(i + 1) % n], q[(i + 1) % n], q[i]], colour, center=(a + b) / 2)

def cafe_chair(k, x, y, z, a, wood="#a8784a"):
    """A bentwood cafe chair: turned seat, splayed legs with a ring, and a curved back. a = the way the back stands."""
    out, side = Vector((math.cos(a), 0, math.sin(a))), Vector((-math.sin(a), 0, math.cos(a))); at = Vector((x, y, z)); P = lambda o, s_, h: at + out * o + side * s_ + Vector((0, h, 0)); dark = mul(rgb(wood), .8)
    turned(k, x, y + .44, z, [(0, .17), (.012, .195), (.03, .2), (.042, .185), (.036, 0)], wood, 18)
    for s_ in (-1, 1): rod(k, P(-.13, s_ * .13, .45), P(-.18, s_ * .18, 0), .014, dark); rod(k, P(.13, s_ * .13, .45), P(.21, s_ * .17, 0), .014, dark)
    ring = [P(math.cos(t * math.tau / 12) * .155, math.sin(t * math.tau / 12) * .155, .2) for t in range(13)]; [rod(k, p, q, .008, dark, 4) for p, q in zip(ring, ring[1:])]
    for w_, top, c in ((.17, .90, wood), (.095, .80, dark)):   # outer hoop and the smaller one inside it
        bow = [P(.15 + .07 * min(1, math.sin(t * math.pi / 10) * 1.3), -math.cos(t * math.pi / 10) * w_, .46 + (top - .46) * min(1, math.sin(t * math.pi / 10) * 1.18) ** .8) for t in range(11)]; [rod(k, p, q, .013, c, 5) for p, q in zip(bow, bow[1:])]

def table(k, x, y, z, top="#d8c3a0", seats=2):
    turned(k, x, y, z, [(0, .24), (.015, .24), (.03, .1), (.06, .034), (.66, .028), (.70, .09), (.71, .1)], DARK, 16); turned(k, x, y + .71, z, [(0, .39), (.012, .42), (.032, .42), (.04, .41), (.041, 0)], top, 26)
    turned(k, x, y + .751, z, [(0, .065), (.008, .07), (.01, .03), (.012, .03), (.06, .042), (.062, .036), (.045, .03), (.045, 0)], "#f5f0e4", 14)
    for i in range(seats): a = math.tau * i / seats; cafe_chair(k, x + math.cos(a) * .72, y, z + math.sin(a) * .5, a)

def bay(s, u, y, w, h, frame, lit): pane(s, u, y, w, h, frame, lit, 2, 2, STONE)

# ---------------------------------------------------------------- restaurants and cafes
W, HALF, BACK = 17.08, 8.9, 10.35
TOP = 5.3                                # walking level of every restaurant roof

def rooftop(wall, mat, frame, wood="#b08a5e", pergola=False, pot="#5a4636"):
    """The rooftop terrace: stair house, decking, glass balustrade, tables, plants and lights."""
    t = Kit("terrace", 41); y = TOP; z0, z1 = -7.3, 3.3; mid = (z0 + z1) / 2
    t.box((0, y + .05, mid), (W - .7, .1, z1 - z0), wood)
    for i in range(22): t.box((-8 + i * .76, y + .105, mid), (.035, .012, z1 - z0), mul(rgb(wood), .68))
    top = y + 1.32
    for e in (-1, 1):   # balustrade on the parapet, all round the terrace
        t.box((e * 8.36, y + .92, mid), (.04, .72, z1 - z0), "#bcd3d6", "glass"); t.box((e * 8.36, top, mid), (.1, .07, z1 - z0 + .1), frame, bottom=True)
        for i in range(6): t.box((e * 8.36, y + .85, z0 + i * (z1 - z0) / 5), (.08, .9, .08), frame)
    for z, x0, x1 in ((z0 - .45, -8.36, 8.36), (z1 + .1, -1.4, 8.36)):
        t.box(((x0 + x1) / 2, y + .8, z), (x1 - x0, .8, .04), "#bcd3d6", "glass"); t.box(((x0 + x1) / 2, top, z), (x1 - x0 + .1, .07, .1), frame, bottom=True); n = round((x1 - x0) / 2.2)
        for i in range(n + 1): t.box((x0 + (x1 - x0) * i / n, y + .75, z), (.08, 1.15, .08), frame)
    # Stair house where guests come up from the dining room.
    x, z, w, d, h = -4.6, 6.1, 5.2, 4.4, 2.75
    t.box((x, y + h / 2, z), (w, h, d), wall, mat); st = {q: Side(t, x, z, w, d, q) for q in "FBLR"}; t.box((x, y + h + .08, z), (w + .5, .18, d + .5), STONE, bottom=True)
    f = st["F"]; pane(f, -.2, y + 1.22, 3.2, 2.1, frame, True, 4, curtain=False)
    for e in (-1, 1): f.box(e * .2 - .2, y + 1.15, .17, .05, .6, .05, BRASS)
    f.box(-.2, y + 2.5, .6, 3.8, .12, 1.2, PAINT, "paint", bottom=True); lamp(f, 2.1, y + 1.7); pane(st["L"], 0, y + 1.5, 2, 1.1, frame, False, 2); pane(st["B"], 0, y + 1.6, 2.4, 1, frame, True, 2)
    # A small bar beside the stairs. The game places the tables the owner has bought (BusinessRooftops.cs).
    t.box((1.5, y + .65, 2.5), (4.4, 1.1, .7), wood); t.box((1.5, y + 1.23, 2.45), (4.7, .08, .95), STONE, bottom=True)
    for i in range(4): t.tube((-.1 + i * 1.05, y + .1, 1.75), .16, .62, frame, 8, .04); t.tube((-.1 + i * 1.05, y + .72, 1.75), .2, .07, "#b98a55", 10)
    if pergola:
        for a in (-7.9, 0, 7.9):
            for b in (-4.1, -.9): t.box((a, y + 1.4, b), (.15, 2.7, .15), "#8a6646")
        for b in (-4.1, -.9): t.box((0, y + 2.8, b), (15.6, .18, .15), "#8a6646", bottom=True)
        for i in range(22): t.box(((i - 10.5) * .72, y + 2.95, -2.5), (.08, .13, 4.1), "#9a7552", bottom=True)
        for i in range(18): shrub(t, ((i - 8.5) * .84, y + 2.98, -4 + (i % 3) * .5), .3, None, 1, (None, "pink", None, "white", "violet", None)[i % 6])
    for i in range(6): planter(t, -6.9 + i * 2.76, z0 + .1, 2, .45, .5, pot, y + .1)
    for e in (-1, 1):
        for i in range(3): planter(t, e * 7.85, -5 + i * 3.1, .45, 1.9, .5, pot, y + .1); 
        topiary(t, e * 7.7, 2.6, 1.6, pot, y + .1)
    for z in (-4.1, 1.1):   # strings of warm bulbs
        for a in (-8, 0, 8): t.box((a, y + 1.65, z), (.08, 3.2, .08), frame)
        for i in range(17):
            a = -8 + i; t.box((a, y + 3.18 - .28 * (1 - (abs(a) % 8 / 4 - 1) ** 2), z), (.12, .15, .12), WARM, "lit", bottom=True)
            if i < 16: b = a + 1; q = lambda v: y + 3.26 - .28 * (1 - (abs(v) % 8 / 4 - 1) ** 2); t.hull([[(a, q(a), z - .015), (b, q(b), z - .015), (b, q(b) + .03, z), (a, q(a) + .03, z)], [(a, q(a), z + .015), (b, q(b), z + .015), (b, q(b) + .03, z), (a, q(a) + .03, z)]], frame)
    return t

def plant(k, y=TOP):
    """Kitchen plant along the back of the roof, clear of the stair house."""
    ac(k, 6.4, y, 8.2, 2, 1.4); ac(k, 6.6, y, 5.6, 1.5, 1.2, .9, 1); duct(k, .6, y, 5.2, 8.2, 1.7); ac(k, 3.2, y, 8.2, 1.6, 1.2, .9, 1)

def quiet(k, colour=None):
    """A roof nobody uses yet: daylight for the dining room and solar panels."""
    for x in (-5.4, 0, 5.4): skylight(k, x, TOP, -4.6, 2, 2.6, x == 0)
    solar(k, -4.4, 1.6, TOP, 3, 3); solar(k, 4.4, 1, TOP, 3, 2); k.box((-6.6, TOP + .3, 7.6), (1.3, .6, 1.3), "#b9c0c0"); k.box((-6.6, TOP + .64, 7.6), (1.5, .08, 1.5), "#d8dcdb")

def diner():
    """Chrome-and-enamel roadside diner."""
    k = Kit("base", 5); wall = "#f1ece0"; s = shell(k, W, HALF, BACK, wall, "solid", "#d8d4c8")
    for i in range(16):   # checkerboard floor just inside the glass
        for j in range(4):
            if (i + j) % 2: k.box((-8 + i * 1.03 + .5, .446, F + .7 + j * 1.03), (1.03, .012, 1.03), "#3b3f42")
    f = s["F"]; front(f, W, 7, STEEL, 3.9, .95)
    f.box(0, 4.45, .06, W, 1, .3, wall)
    for q in "FBLR":   # chrome ribs, a painted belt and a glowing line all the way round
        sd = s[q]; o = .3 if q == "F" else .06
        for i in range(3): sd.box(0, 4.16 + i * .1, o - .04, sd.w + .1, .055, .12, STEEL)
        if q != "F":
            for i in range(9): sd.box(0, .55 + i * .11, .05, sd.w + .08, .07, .1, mul(rgb(STEEL), 1.04 if i % 2 else .86))
            sd.box(0, 1.66, .06, sd.w + .1, .22, .12, PAINT, "paint"); sd.box(0, 1.82, .07, sd.w + .1, .05, .14, STEEL)
        sd.box(0, 5.02, .1, sd.w + .22, .26, .28, PAINT, "paint", bottom=True); sd.box(0, 5.22, .12, sd.w + .28, .08, .32, STEEL); sd.box(0, 4.84, .12, sd.w + .2, .06, .22, WARM, "lit", bottom=True)
    for e in (-1, 1):     # rounded glass-block corners
        for i in range(6): k.tube((e * (W / 2 - .12), .44 + i * .58, F + .1), .36, .54, "#a9c4c9" if i % 2 else "#c3d8da", 14, mat="glass")
        for i in range(7): k.tube((e * (W / 2 - .12), .42 + i * .58, F + .1), .39, .05, STEEL, 14)
    # Entrance: projecting canopy with rounded ends and bulbs.
    f.box(0, 3.55, .75, 4, .34, 1.5, PAINT, "paint", bottom=True)
    for e in (-1, 1): k.tube((e * 2, 3.38, F - .75), .75, .34, PAINT, 16, mat="paint"); k.tube((e * 2, 3.32, F - .75), .78, .06, STEEL, 16); k.tube((e * 2, 3.72, F - .75), .78, .05, STEEL, 16); k.tube((e * 1.75, .07, F - 1.3), .06, 3.3, STEEL, 10)
    for i in range(11): f.box((i - 5) * .38, 3.36, 1.35, .1, .06, .1, WARM, "lit", bottom=True)
    f.box(0, .26, .5, 3.2, .3, .9, "#a79f90")
    # Side and rear windows with booths' warm light.
    for q in "LR":
        for i in range(4): pane(s[q], (i - 1.5) * 4.1, 2.85, 2.7, 1.5, STEEL, i % 2 == 0, 3); s[q].box((i - 1.5) * 4.1, 3.85, .16, 3.1, .12, .24, PAINT, "paint", bottom=True)
    b = s["B"]; rear(b, W, STEEL)
    for u in (-6.9, 0, 6.9): pane(b, u, 3.3, 1.7, .9, STEEL, u == 0, 2)
    pipes(s["L"], (-8.7, 8.7), H, "#9aa2a3"); pipes(s["R"], (-8.7, 8.7), H, "#9aa2a3")
    # Roof: stepped centre fin, raised clerestory and kitchen plant.
    deck(k, 0, CZ, W + .1, D + .1, 5.2, wall, STEEL, .6)
    for i, (w, h) in enumerate(((7.4, .75), (5.6, 1.15), (3.8, 1.5))): k.box((0, 5.6 + h / 2, F + .3 + i * .1), (w, h, .3), PAINT if i % 2 == 0 else wall, "paint" if i % 2 == 0 else "solid"); k.box((0, 5.6 + h, F + .3 + i * .1), (w + .1, .07, .42), STEEL)
    c = Kit("closed", 6)
    c.box((0, 5.9, 1.2), (6.4, 1.3, 5.6), wall); cl = {q: Side(c, 0, 1.2, 6.4, 5.6, q) for q in "FBLR"}
    for q in "FBLR":
        for i in range(4): pane(cl[q], (i - 1.5) * cl[q].w / 4.3, 5.98, cl[q].w / 4.3 - .3, .62, STEEL, (i + ord(q)) % 2 == 0, 1, curtain=False)
    c.box((0, 6.62, 1.2), (7.1, .16, 6.3), STEEL, bottom=True); c.box((0, 6.74, 1.2), (6.6, .1, 5.8), PAINT, "paint")
    for x in (-5.8, 5.8): skylight(c, x, TOP, -4.4); skylight(c, x, TOP, 1.4)
    plant(k)
    for x in (-6.4, -4, 4, 6.4): planter(k, x, -9.2, 1.7, .55, .5, "#b4bcbe", blooms=("red", "white"))
    return "StorefrontDiner", [k, c, rooftop(wall, "solid", STEEL, "#a9adae", pot="#b4bcbe")]

def cafe():
    """One-floor brick corner cafe behind a stepped parapet."""
    k = Kit("base", 9); wall = "#b4735a"; s = shell(k, W, HALF, BACK, wall, "masonry"); frame = "#3a3230"
    top = H; f = s["F"]
    front(f, W, 7, PAINT, 3.8, .95); f.box(0, 4.42, .1, W + .1, .92, .3, PAINT, "paint")
    for i in range(8): f.box((i - 3.5) * 2.4, 2.4, .12, .3, 4, .2, PAINT, "paint"); f.box((i - 3.5) * 2.4, 3.98, .2, .42, .3, .3, "#dcdcdc", "paint")
    for u in (-5.95, 5.95): stripes(f, u, 3.98, 4.6, 1.5, .62)
    stripes(f, 0, 3.98, 2.9, 1.2, .5)
    for q in "FBLR":
        sd = s[q]; sd.box(0, H + .1, .1, sd.w + .28, .24, .34, STONE, bottom=True)
        if q != "F": sd.box(0, .75, .06, sd.w + .1, .7, .1, "#8f5744", "masonry")
        n = round(sd.w / 1.1)
        for i in range(n): sd.box((i + .5 - n / 2) * sd.w / n, H - .16, .12, .2, .3, .26, STONE)   # dentils under the cornice
        if q != "F":
            for i in range(5): sd.box((i - 2) * (sd.w - .5) / 4, 2.6, .06, .5, 4.4, .14, "#a3644d", "masonry")
    for q in "LR":
        sd = s[q]
        for i in range(4):
            u = (i - 1.5) * 4.36; pane(sd, u, 2.55, 2.5, 2.2, frame, i % 2 == 1, 3, 2, STONE); sd.box(u, 3.98, .14, .34, .42, .24, STONE); sd.box(u, 1.12, .15, 2.6, .26, .22, "#5a4636", bottom=True)
            for m in range(5): shrub(k, sd.p(u + (m - 2) * .5, 1.22, .1), .16, None, 1, ("red", "white", "pink", "yellow", "violet")[(i + m) % 5])
        for u in (-4.2, 0, 4.2): lamp(sd, u, 3.3)
    b = s["B"]; rear(b, W, frame)
    for u in (-6.9, 0, 6.9): pane(b, u, 2.9, 1.5, 1.5, frame, u == 0, 2, 2, STONE)
    pipes(b, (-8.3, 8.3), top, "#3a3230")
    deck(k, 0, CZ, W + .1, D + .1, TOP - .1, wall, STONE, .7, "#a39a8a", "masonry"); plant(k)
    for w, h in ((9.4, 1.05), (6.4, 1.5)): k.box((0, TOP + h / 2, F + .2 - (.06 if w < 7 else 0)), (w, h, .4), wall, "masonry"); k.box((0, TOP + h + .05, F + .2), (w + .24, .12, .6), STONE)
    for e in (-1, 1): k.box((e * 8.2, TOP + .6, F + .25), (.7, 1.2, .7), wall, "masonry"); k.box((e * 8.2, TOP + 1.24, F + .3), (.9, .12, .8), STONE); k.tube((e * 8.2, TOP + 1.3, F + .3), .2, .3, STONE, 10, .3)
    c = Kit("closed", 10); quiet(c)
    for x in (-6.2, -3.6, 3.6, 6.2): table(k, x, .07, -9.15)
    for x in (-1.9, 1.9, -8.25, 8.25): topiary(k, x, -9.3, 1.5, "#5a4636")
    return "StorefrontCafe", [k, c, rooftop(wall, "masonry", "#3a3230")]

def bistro():
    """Garden bistro: pale render, shutters, climbing roses and a tiled roof."""
    k = Kit("base", 13); wall = "#efe2c6"; s = shell(k, W, HALF, BACK, wall, "solid"); frame = "#4d4034"; f = s["F"]
    front(f, W, 7, "#f6f0e2", 3.75, .95, bulk="#d8c7a4", bulkmat="solid"); f.box(0, 4.4, .05, W, 1.1, .28, wall)
    for i in range(8): f.box((i - 3.5) * 2.42, 2.3, .06, .42, 3.9, .24, STONE); f.box((i - 3.5) * 2.42, 3.8, .12, .56, .22, .34, STONE)
    for q in "FBLR":
        sd = s[q]; sd.box(0, H - .1, .1, sd.w + .2, .28, .26, STONE, bottom=True)
        if q != "F": sd.box(0, .72, .05, sd.w + .08, .62, .12, "#b9a684")
        for e in (-1, 1):
            for j in range(7): sd.box(e * (sd.w / 2 - (.36 if j % 2 else .25)), .6 + j * .62, .05, .72 if j % 2 else .5, .54, .12, STONE)
    def shuttered(sd, u, y, w, h, lit):
        pane(sd, u, y, w, h, "#f6f0e2", lit, 2, 3, STONE)
        for e in (-1, 1):
            c = u + e * (w / 2 + .52); sd.box(c, y, .1, .62, h + .1, .08, PAINT, "paint")
            for j in range(9): sd.box(c, y - h / 2 + (j + .5) * h / 9, .15, .5, .06, .04, "#d4d4d4", "paint")
        sd.box(u, y - h / 2 - .34, .17, w + .1, .26, .22, "#7a5a40", bottom=True)
        for j in range(4): shrub(k, sd.p(u + (j - 1.5) * w * .26, y - h / 2 - .24, .13), .17, None, 1, ("pink", "white", "violet", "red")[j])
    for q in "LR":
        for i in range(4): shuttered(s[q], (i - 1.5) * 4.2, 2.6, 1.5, 1.9, i in (1, 2))
        for u in (-4.2, 0, 4.2): lamp(s[q], u, 2.9)
    b = s["B"]; rear(b, W, frame)
    for u in (-6.7, 0, 6.7): shuttered(b, u, 2.9, 1.2, 1.4, u == 0)
    # Vine-covered timber pergola along the front.
    for x in (-8.3, -4.9, -1.6, 1.6, 4.9, 8.3): k.box((x, 1.75, -9.72), (.16, 3.4, .16), "#8a6646"); k.box((x, .22, -9.72), (.26, .3, .26), STONE)
    k.box((0, 3.5, -9.72), (17.2, .18, .16), "#8a6646", bottom=True)
    for i in range(25): k.box(((i - 12) * .7, 3.64, -8.92), (.09, .13, 1.95), "#9a7552", bottom=True)
    for i in range(24):
        x = (i - 11.5) * .72 + k.rnd.uniform(-.2, .2); shrub(k, (x, 3.66 + k.rnd.uniform(0, .08), -9.45 + k.rnd.uniform(0, .9)), k.rnd.uniform(.24, .34), None, 1, (None, "pink", None, "white", "pink", None)[i % 6])
    for x in (-8.3, 8.3, -4.9, 4.9):
        for j in range(5): shrub(k, (x + k.rnd.uniform(-.1, .1), .3 + j * .66, -9.6), .2, None, 1, (None, "pink", None, "white", None)[j])
    for x in (-6.6, -3.3, 3.3, 6.6): table(k, x, .07, -8.95)
    c = Kit("closed", 14)
    # Tiled roof with dormers, cresting and chimneys.
    y = H + .12; tiles(c, 0, CZ, W + .04, D - .02, y, 4.1, "#b0603f", .2, 2.4)
    for e in (-1, 1):
        for z in (-3.2, 1.0, 5.2):   # side dormers
            x = e * 6; c.box((x, y + 1.6, z), (1.9, 1.9, 1.7), wall); sd = Side(c, x, z, 1.9, 1.7, "L" if e < 0 else "R"); pane(sd, 0, y + 1.75, .95, 1.1, "#f6f0e2", z == 1.0, 2, 2)
            c.hull([[(x - 1.15, y + 2.5, z - 1.08), (x + 1.15, y + 2.5, z - 1.08), (x + 1.15, y + 3.25, z), (x - 1.15, y + 3.25, z)], [(x - 1.15, y + 2.5, z + 1.08), (x + 1.15, y + 2.5, z + 1.08), (x + 1.15, y + 3.25, z), (x - 1.15, y + 3.25, z)],
                    [(x - 1.15, y + 2.5, z - 1.08), (x - 1.15, y + 2.5, z + 1.08), (x - 1.15, y + 3.25, z)], [(x + 1.15, y + 2.5, z - 1.08), (x + 1.15, y + 2.5, z + 1.08), (x + 1.15, y + 3.25, z)]], "#a0553a")
    for z, q in ((F + 2.3, "F"), (R - 2.3, "B")):
        for x in ((-3.6, 3.6) if q == "F" else (-3.4, 0, 3.4)):
            c.box((x, y + 1.55, z), (1.7, 1.8, 1.9), wall); sd = Side(c, x, z, 1.7, 1.9, q); pane(sd, 0, y + 1.7, .95, 1.1, "#f6f0e2", x > 0, 2, 2); gable(c, x, z, 1.75, 2, y + 2.45, .75, "#a0553a", wall, .18)
    chimney(c, -4.6, y + 1.6, 6.2, 3.3); chimney(c, 4.6, y + 1.6, 6.2, 3.3); duct(c, 2.2, y + 2, 6.9, 7, 2.6)
    t = rooftop(wall, "solid", "#4d4034", pergola=True, pot="#b56b4c"); deck(t, 0, CZ, W + .1, D + .1, TOP - .1, wall, STONE, .6, "#a39a8a"); plant(t)
    for q in "FLR":   # a skirt of clay tiles keeps the roof line of the closed building
        sd = Side(t, 0, CZ, W, D, q); n = round(sd.w / .42)
        for i in range(n):
            u = (i + .5 - n / 2) * sd.w / n; col = mul(rgb("#b0603f"), t.rnd.uniform(.84, 1.14)); a = sd.w / n / 2
            t.poly([sd.p(u - a, TOP + .62, .02), sd.p(u + a, TOP + .62, .02), sd.p(u + a, TOP - .12, .3), sd.p(u - a, TOP - .12, .3)], col, center=sd.p(u, TOP - .6, -.5))
            t.poly([sd.p(u - a, TOP - .12, .3), sd.p(u + a, TOP - .12, .3), sd.p(u + a, TOP - .2, .3), sd.p(u - a, TOP - .2, .3)], mul(col, .55), center=sd.p(u, TOP, 0))
    for x in (-1.7, 1.7): topiary(k, x, -8.75, 1.6, "#b56b4c")
    return "StorefrontBistro", [k, c, t]

def modern():
    """Dark-framed restaurant with cedar screens, a floating roof and a planted deck."""
    k = Kit("base", 17); wall = "#4a5254"; s = shell(k, W, HALF, BACK, wall, "solid"); cedar = "#a9754a"; f = s["F"]
    front(f, W, 5, "#23292b", 4.15, .55, bulk=cedar, bulkmat="solid", mull=.12); f.box(0, 4.55, .05, W, .8, .26, "#23292b")
    def slats(sd, u, y, w, h):
        sd.box(u, y, .03, w, h, .06, "#5f4129"); n = round(w / .17)
        for i in range(n): sd.box(u + ((i + .5) / n - .5) * w, y, .1, .1, h, .1, mul(rgb(cedar), k.rnd.uniform(.88, 1.15)))
    for q in "LR":
        sd = s[q]
        for i in range(3): slats(sd, (i - 1) * 6, 2.75, 2.5, 4.3)
        for i in (-1, 1): pane(sd, i * 3, 2.6, 3, 3.3, "#23292b", i < 0, 3)
        for e in (-1, 1): pane(sd, e * 8, 2.6, 1, 3.3, "#23292b", False, 1)
        sd.box(0, .6, .05, sd.w, .32, .12, "#6e7678")
    b = s["B"]; rear(b, W, "#23292b"); slats(b, 6.9, 2.75, 2.4, 4.3); slats(b, -6.9, 3.4, 2.4, 2.6); pane(b, -.9, 3.1, 1.8, 1.8, "#23292b", True, 2)
    for q in "FBLR": s[q].box(0, 5.12, .1, s[q].w + .3, .34, .5, "#f3f0e8", bottom=True); s[q].box(0, 4.92, .1, s[q].w + .1, .06, .2, WARM, "lit", bottom=True)
    f.box(0, 5.12, .8, W + .4, .34, 1.7, "#f3f0e8", bottom=True)
    for i in range(8): f.box((i - 3.5) * 2.2, 4.94, .95, .22, .04, .22, WARM, "lit", bottom=True)
    f.box(0, 3.6, .7, 3.6, .16, 1.4, PAINT, "paint", bottom=True)
    for e in (-1, 1): f.box(e * 1.72, 1.8, .7, .12, 3.5, 1.4, PAINT, "paint")
    deck(k, 0, CZ, W + .1, D + .1, 5.28, "#f3f0e8", "#23292b", .5, "#a9aaa4")
    plant(k); c = Kit("closed", 18); c.box((0, TOP + .08, -2.2), (W - 1, .16, 10.4), "#5f8246", "leaf")
    for i in range(48): shrub(c, (c.rnd.uniform(-7.6, 7.6), TOP + .14, c.rnd.uniform(-6.8, 2.6)), c.rnd.uniform(.26, .5), None, 1, (None, None, "yellow", None, "violet", "white")[i % 6])
    for x in (-3.4, 3.4): skylight(c, x, TOP + .1, -2.2, 2.2, 3, x < 0)
    solar(c, -4, 6.4, TOP, 3, 2)
    for x in (-6.8, -3.4, 3.4, 6.8): planter(k, x, -9.2, 2.2, .6, .6, "#23292b", blooms=("white", "violet"))
    return "StorefrontModern", [k, c, rooftop(wall, "solid", "#23292b", pergola=True, pot="#23292b")]

# ---------------------------------------------------------------- supermarkets
MW, MH, MB = 22.1, 11.3, 10.25
STOREY = 5.55                            # the sales floors in the game are this far apart

def crates(k, x, z):
    """Fruit and vegetable stand beside the doors."""
    for r in range(2):
        y = .5 + r * .3; zz = z + r * .42
        for i in range(4):
            cx = x + (i - 1.5) * .78; k.box((cx, y, zz), (.72, .2, .46), "#a9804f"); c = ("#c8432f", "#e59a2f", "#6f9a3c", "#e8c53f", "#8a4a7a", "#d9642f", "#4f8a3c", "#c23a3a")[(i + r * 4) % 8]
            for a in range(4):
                for b in range(3): k.tube((cx - .24 + a * .16, y + .08, zz - .14 + b * .14), .075, .1, mul(rgb(c), k.rnd.uniform(.85, 1.15)), 6, .045)
        k.box((x, y / 2, zz + .1), (3.1, y, .3), "#7a5a40")

def trolleys(k, x, z):
    for i in range(6):
        q = x + i * .3
        for e in (-1, 1): k.box((q, .75, z + e * .26), (.7, .4, .03), "#b8c0c2"); k.box((q, .3, z + e * .22), (.7, .04, .04), "#8d9596")
        k.box((q, .56, z), (.7, .03, .52), "#b8c0c2"); k.box((q + .4, 1, z), (.05, .06, .56), PAINT, "paint")
        for e in (-1, 1):
            for g in (-1, 1): k.tube((q + g * .3, .1, z + e * .22), .06, .08, DARK, 6)

def market(name, hall):
    k = Kit("base", 23 if hall else 27); wall = "#e9e0cb" if not hall else "#b9785c"; mat = "solid" if not hall else "masonry"; cedar = "#a9754a"; frame = "#33403f"
    s = shell(k, MW, MH, MB, wall, mat, "#d9d5c8"); f = s["F"]; front(f, MW, 9, frame, 3.9, .75, bulk="#8f887a", bulkmat="solid")
    f.box(0, 4.75, .06, MW, 1.55, .3, PAINT, "paint"); f.box(0, 3.98, .16, MW + .06, .1, .4, STONE); f.box(0, 5.5, .14, MW + .1, .14, .42, STONE)
    for e in (-1, 1):
        f.box(e * (MW / 2 - .35), 2.75, .1, .7, 5.5, .36, wall, mat)
        for u in (4.9, 8.2): stripes(f, e * u, 3.86, 3.1, 1.35, .5)
    # Glazed entrance porch.
    f.box(0, 3.72, .85, 6, .22, 1.75, frame, bottom=True); f.box(0, 3.58, .85, 5.6, .05, 1.4, WARM, "lit", bottom=True)
    for e in (-1, 1): f.box(e * 2.85, 1.85, .85, .14, 3.6, 1.6, "#d5e2e2", "clear"); f.box(e * 2.85, 1.85, 1.62, .18, 3.6, .14, frame)
    f.box(0, .27, .45, 5, .32, .8, "#a79f90")
    crates(k, -5.9, -9.5); crates(k, 5.9, -9.5); trolleys(k, 8.4, -9.3); planter(k, -9.7, -9.35, 2, .6, .6, "#5a4636")
    for q in "LR":
        sd = s[q]; n = 5; step = sd.w / n
        for i in range(n):
            u = (i + .5 - n / 2) * step
            if i in (1, 3):    # big picture panels of produce
                sd.box(u, 2.6, .05, 2.9, 2.7, .1, frame); sd.box(u, 2.6, .1, 2.7, 2.5, .06, "#f3e6c4" if i == 1 else "#dbe7cf"); art(sd, u, 2.55, "carrot" if (i == 1) == (q == "L") else "apple")
            else: pane(sd, u, 3, 2.6, 1.7, frame, i == 2, 3, 1, STONE)
        for i in range(n + 1): sd.box((i - n / 2) * step * .985, STOREY / 2, .07, .36, STOREY, .18, mul(rgb(wall), .93), mat)
        sd.box(0, .66, .05, sd.w, .5, .12, "#8f887a"); sd.box(0, 4.85, .1, sd.w + .1, .4, .2, PAINT, "paint")
    b = s["B"]
    for u in (-6.6, -3): # loading bays
        b.box(u, 2, .05, 3.1, 3.3, .12, frame)
        for i in range(10): b.box(u, .55 + i * .3, .1, 2.8, .27, .05, mul(rgb("#aab2b2"), 1.06 if i % 2 else .92))
        b.box(u, .35, .14, 3, .5, .12, "#d8b23c")
        for e in (-1, 1): b.box(u + e * 1.35, .6, .17, .16, .5, .1, DARK)
        b.box(u, 3.85, .12, 3.6, .12, .2, frame, bottom=True)
    door(b, .4, frame); pane(b, 3.6, 3.1, 2.4, 1.4, frame, True, 3, 1, STONE); pane(b, 7.6, 3.1, 2.4, 1.4, frame, False, 3, 1, STONE)
    for i, c in enumerate(("#3f6b4f", "#3a4a58", "#3f6b4f", "#8a4a3a")): b.box(5 + i * .9, .62, .09, .7, .95, .18, c); b.box(5 + i * .9, 1.13, .09, .76, .08, .2, mul(rgb(c), .7))
    b.box(0, 4.85, .08, MW, .4, .16, PAINT, "paint"); pipes(b, (-10.4, 1.9, 10.4), STOREY, frame)
    k.box((0, STOREY - .3, CZ), (MW, .6, D), wall, mat); k.box((0, STOREY - .06, CZ), (MW + .2, .12, D + .08), STONE)

    up = Kit("upper", 31); g = 4.5; up.box((0, g / 2, CZ), (MW, g, D), wall, mat)
    for q in "FBLR":
        sd = Side(up, 0, CZ, MW, D, q); n = 9 if q == "F" else 7 if q == "B" else 6; step = (sd.w - .8) / n
        for i in range(n):
            u = (i + .5 - n / 2) * step
            pane(sd, u, 2.35, step - .5, 2.9 if q == "F" else 1.9, frame, (i * 2 + ord(q)) % 3 == 0, 2, 1, None if q == "F" else STONE, curtain=False)
        for i in range(n + 1): sd.box((i - n / 2) * step, g / 2, .1, .3, g, .2, cedar if q == "F" else mul(rgb(wall), .93), "solid" if q == "F" else mat)
        sd.box(0, .3, .14, sd.w + .06, .5, .2, PAINT, "paint"); sd.box(0, g - .08, .08, sd.w + .14, .16, .2, STONE)

    r = Kit("roof", 37)
    if hall:   # market hall: a long tiled roof with a glazed lantern along the ridge
        w, d = MW - 1.2, D - 1.2; deck(r, 0, CZ, MW + .1, D + .05, 0, wall, STONE, .55, mat=mat); y = .5; rise = 3.2; n = 12
        for e in (-1, 1):
            for i in range(n):
                x0, x1 = e * w / 2 * (1 - i / n), e * w / 2 * (1 - (i + 1) / n); y0, y1 = y + rise * i / n, y + rise * (i + 1) / n
                for j in range(20):
                    z0, z1 = CZ - d / 2 + j * d / 20, CZ - d / 2 + (j + 1) * d / 20
                    glassy = j % 5 in (2,) and 2 <= i <= 7
                    r.poly([(x0, y0 + (.04 if glassy else .08), z0), (x0, y0 + (.04 if glassy else .08), z1), (x1, y1, z1), (x1, y1, z0)], "#7fa3ae" if glassy else mul(rgb("#66757a"), r.rnd.uniform(.86, 1.12)), "glass" if glassy else "solid", (0, -20, CZ))
                r.poly([(x0, y0, CZ - d / 2), (x0, y0, CZ + d / 2), (x0, y0 + .08, CZ + d / 2), (x0, y0 + .08, CZ - d / 2)], "#3d474b", center=(0, y0, CZ))
        for z, q in ((CZ - d / 2, "F"), (CZ + d / 2, "B")):
            r.poly([(-w / 2, y, z), (w / 2, y, z), (0, y + rise, z)], wall, mat, (0, y, CZ)); sd = Side(r, 0, CZ, w, d, q)
            for i in range(-3, 4): hh = rise * (1 - abs(i) * 1.7 / (w / 2)) - .75; pane(sd, i * 1.7, y + .2 + hh / 2, 1.3, hh, frame, i % 2 == 0, 1, curtain=False)
        r.box((0, y + rise + .35, CZ), (2.4, .9, d - 3), frame); r.box((0, y + rise + .9, CZ), (3, .14, d - 2.4), "#66757a", bottom=True)
        for q in "LR":
            sd = Side(r, 0, CZ, 2.4, d - 3, q)
            for i in range(9): sd.pane((i - 4) * (d - 3.4) / 9, y + rise + .38, .03, (d - 3.4) / 9 - .2, .62, WARM if i % 2 else "#7fa3ae", "lit" if i % 2 else "glass")
    else:      # saw-tooth daylight roof, solar panels and refrigeration plant
        deck(r, 0, CZ, MW + .1, D + .05, 0, wall, STONE, .75, mat=mat)
        for j in range(3):
            z0 = -4.6 + j * 2.9; z1 = z0 + 2.2; a = 5.6; x = -4.2; y0, y1 = .1, 1.75; P = lambda e, y, z: (x + e * a, y, z)
            r.hull([[P(-1, y0, z0), P(1, y0, z0), P(1, y1, z0 + .35), P(-1, y1, z0 + .35)], [P(-1, y1, z0 + .35), P(1, y1, z0 + .35), P(1, y0, z1), P(-1, y0, z1)], [P(-1, y0, z0), P(-1, y1, z0 + .35), P(-1, y0, z1)], [P(1, y0, z0), P(1, y1, z0 + .35), P(1, y0, z1)]], "#dfe0da")
            for i in range(8):
                u = x - a + (i + .5) * a / 4; q = a / 8 - .08
                r.poly([(u - q, .3, z0 + .0), (u + q, .3, z0 + .0), (u + q, 1.62, z0 + .29), (u - q, 1.62, z0 + .29)], WARM if (i + j) % 3 == 0 else "#7fa3ae", "lit" if (i + j) % 3 == 0 else "glass", (u, .5, z0 + 3))
            for i in range(6): r.box((x - a + (i + .5) * a / 3, .95 - .02, (z0 + .35 + z1) / 2), (.05, .06, .05), "#9aa2a3")
        for j in range(3): solar(r, 5.8, -3.6 + j * 2, .15, 4, 1)
    for i in range(3): ac(r, 4 + i * 2.6 if not hall else (-9.6 + i * .001), .1, (6.2 if not hall else 2 + i * 2.6), 2.1 if not hall else 1, 1.5, 1.1, 2 if not hall else 1)
    if not hall: duct(r, -9.7, .1, 3.8, 8, 1.7); ac(r, -4, .1, 7.4, 3, 1.6, 1.3, 3); r.box((1.4, 1.2, 7.4), (2.4, 2.3, 2.6), wall, mat); r.box((1.4, 2.42, 7.4), (2.7, .14, 2.9), STONE); door_ = Side(r, 1.4, 7.4, 2.4, 2.6, "F"); door_.box(0, 1.1, .05, 1, 1.9, .08, frame)
    # Raised sign wall over the entrance.
    if not hall:
        for i, (w, h) in enumerate(((8.4, 1.6), (6.4, 2.1))): r.box((0, h / 2, F + .3 - i * .1), (w, h, .34), wall if i == 0 else cedar, mat if i == 0 else "solid"); r.box((0, h + .05, F + .3 - i * .1), (w + .16, .1, .46), STONE)
    return name, [k, up, r]

def art(sd, u, y, kind):
    """Simple painted produce on the side walls."""
    k = sd.k; o = .15; blob = lambda pts, c: k.poly([sd.p(u + a, y + b, o) for a, b in pts], c, center=sd.p(u, y, o - 2)); ring = lambda x, yy, r, q=1: [(x + math.cos(i * math.tau / 18) * r, yy + math.sin(i * math.tau / 18) * r * q) for i in range(18)]
    if kind == "apple":
        o = .14; blob(ring(-.32, -.15, .68, 1.08), "#c8402f"); blob(ring(.32, -.15, .68, 1.08), "#c8402f"); o = .15; blob(ring(-.5, .1, .16, 1.5), "#e88a72"); blob([(-.04, .45), (.05, .45), (.14, .95), (.04, .95)], "#6b4a2c"); blob([(.1, .72), (.35, .98), (.75, .95), (.5, .68)], "#5f8f3c")
    else:
        for i, x in enumerate((-.55, 0, .55)):
            o = .14 + i * .004; blob([(x - .24, .35), (x + .24, .35), (x + .16, -.4), (x, -1.02), (x - .16, -.4)], ("#e07b28", "#ec8f35", "#d96f22")[i])
            for a in (-.22, 0, .22): blob([(x - .04, .33), (x + .04, .33), (x + a + .08, .98), (x + a - .08, .95)], "#5f8f3c")

looks = [diner(), cafe(), bistro(), modern()] + [market("StorefrontMarket", False), market("StorefrontMarketHall", True)]
bad = False
for name, kits in looks:
    clear(); single = "Market" not in name; objs = [o for p in kits for o in p.objects("-" + p.name)]
    half, back = (HALF, BACK) if single else (MH, MB)
    for p in kits:
        vs = [v for part in p.parts.values() for v in part[0]]; x0, x1 = min(v.x for v in vs), max(v.x for v in vs); z0, z1 = min(v.z for v in vs), max(v.z for v in vs)
        if x0 < -half - .002 or x1 > half + .002 or z0 < -9.942 or z1 > back + .002: print(f"OUT {name}/{p.name} leaves its footprint: {x0:.2f} {x1:.2f} {z0:.2f} {z1:.2f}"); bad = True
    export(name, objs)
if bad: raise SystemExit("Storefronts leave their footprint")
print("STOREFRONTS_READY", json.dumps(report))

# ---------------------------------------------------------------- contact sheet
clear(); sc = bpy.context.scene
engines = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items]
sc.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in engines else engines[0]
sc.eevee.taa_render_samples = 16; sc.view_settings.view_transform = "Standard"
sc.world = bpy.data.worlds.new("w"); sc.world.use_nodes = True; sc.world.node_tree.nodes["Background"].inputs[0].default_value = (.55, .68, .82, 1); sc.world.node_tree.nodes["Background"].inputs[1].default_value = .7
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); sun.data.energy = 3; sc.collection.objects.link(sun)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 50
me = bpy.data.meshes.new("floor"); me.from_pydata([(-400, -400, 0), (400, -400, 0), (400, 400, 0), (-400, 400, 0)], [], [(0, 1, 2, 3)]); sc.collection.objects.link(bpy.data.objects.new("floor", me))
for i, (name, kits) in enumerate(looks):
    y = 0
    for j, p in enumerate(kits):
        for o in p.objects(f"-{i}-{j}"): o.location = ((i % 2 * 2 - 1) * (11 if i < 4 else 13.5), 0, y if i > 3 else 0); o["row"] = i // 2; o["part"] = p.name
        y += STOREY if j == 0 else 4.5
sc.render.resolution_x, sc.render.resolution_y = 1700, 820
paint = bpy.data.materials.get("paint"); tint = paint.node_tree.nodes.new("ShaderNodeMix"); tint.data_type = "RGBA"; tint.blend_type = "MULTIPLY"; tint.inputs[0].default_value = 1; tint.inputs[7].default_value = (*rgb("#8c3b34"), 1)
v = next(n for n in paint.node_tree.nodes if n.type == "VERTEX_COLOR"); paint.node_tree.links.new(v.outputs[0], tint.inputs[6]); paint.node_tree.links.new(tint.outputs[2], paint.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
for q in ("clear",):
    m = bpy.data.materials.get(q)
    if m: m.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = .15
for name, face in (("front", -1), ("back", 1)):
    sun.rotation_euler = (face * -.75, .3, .4)
    for shot in range(5):   # restaurants closed, the supermarkets, then restaurants with their terrace open
        row_ = shot % 3
        for o in bpy.data.objects:
            if "row" in o: o.hide_render = o["row"] != row_ or o["part"] == ("closed" if shot > 2 else "terrace")
        cam.location = (16, face * 40, 23); cam.rotation_euler = (Vector((1, 0, 3.6 if row_ < 2 else 5.5)) - cam.location).to_track_quat("-Z", "Y").to_euler()
        if row_ == 2: cam.location = (20, face * 48, 29)
        sc.render.filepath = str(PREVIEW / f"storefronts-{shot}-{name}.png"); bpy.ops.render.render(write_still=True)
print("STOREFRONT_PREVIEWS")
