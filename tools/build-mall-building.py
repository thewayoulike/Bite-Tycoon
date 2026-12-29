"""Willow Galleria: one mall building in three joined parts (hall, east wing, entrance tower).

Run: blender --background --factory-startup --python-exit-code 3 --python tools/build-mall-building.py
Original design from the mall's name: pearl ribbed walls cut by glowing willow-leaf windows,
and a glass entrance tower wrapped in woven bronze, like a willow basket.
World metres; plan from tools/mall-campus.json. The hall hides when the player walks inside.
"""
from pathlib import Path
campus = (Path(__file__).resolve().parent / "build-mall-campus.py").read_text(encoding="utf-8")
exec(compile(campus.split('k = World("MallCampus", 17)')[0], "build-mall-campus.py", "exec"))
PEARL, WARM, BRONZE, DARK, GOLD, GLASSY = "#ece8de", "#f0c98a", "#a8834f", "#2c4744", "#f6d79c", "#5f8b93"
TOP = 22.0

def leaf_at(leaf, u):
    c, y, a, b, tilt = leaf; s = max(-1, min(1, (u - c) / a)); h = b * (1 - abs(s) ** 1.7); return y + tilt * s - h, y + tilt * s + h

def facade(k, start, end, out, leaves=(), canopy=2.0, shops=True):
    (ax, az), (bx, bz) = start, end; L = math.hypot(bx - ax, bz - az); tx, tz = (bx - ax) / L, (bz - az) / L; nx, nz = out
    P = lambda u, y, o: (ax + tx * u + nx * o, y, az + tz * u + nz * o); back = P(L / 2, 11, -40)
    q = lambda pts, col, mat="solid", sh=None: k.poly(pts, col, mat, back, sh)
    cuts = {0, L} | {leaf[0] + s * leaf[2] for leaf in leaves for s in (-1, 1)}; n = round(L / 1.05); grid = sorted(cuts | {i * L / n for i in range(n + 1)}); grid = [g for i, g in enumerate(grid) if g in cuts or all(abs(g - c) > .35 for c in cuts)]
    top = lambda u: TOP + .9 + 1.5 * math.sin(math.pi * u / L) ** 2; base = 4.7
    strip = lambda u0, u1, y0, y1, o, col, mat: q([P(u0, y0, o), P(u1, y0, o), P(u1, y1, o), P(u0, y1, o)], col, mat)
    for i, (u0, u1) in enumerate(zip(grid, grid[1:])):
        mid = (u0 + u1) / 2; o = .5 if i % 2 else .36; tone = mul(rgb(PEARL), k.rnd.uniform(.95, 1.03)); spans = sorted((leaf for leaf in leaves if abs(mid - leaf[0]) < leaf[2]), key=lambda v: v[1])
        low0 = low1 = base
        for leaf in spans + [None]:
            (h0, up0), (h1, up1) = (leaf_at(leaf, u0), leaf_at(leaf, u1)) if leaf else ((top(u0), 0), (top(u1), 0))
            q([P(u0, low0, o), P(u1, low1, o), P(u1, h1, o), P(u0, h0, o)], tone, "solid", [.9, .9, 1.04, 1.04])
            for u, a, b in ((u0, low0, h0), (u1, low1, h1)):
                if b - a > .05: k.poly([P(u, a, .3), P(u, b, .3), P(u, b, o), P(u, a, o)], mul(tone, .8), "solid", P(mid, a, o - .2))
            if not leaf: continue
            # Warm light runs round the edge of every leaf.
            for a, b, far in ((h0, h1, 20), (up0, up1, -20)): k.poly([P(u0, a, .06), P(u1, b, .06), P(u1, b, .62), P(u0, a, .62)], GOLD, "lit", P(mid, a - far, 0)); w = .16 if far > 0 else -.16; q([P(u0, a - w, .63), P(u1, b - w, .63), P(u1, b, .63), P(u0, a, .63)], BRONZE)
            q([P(u0, h0, .08), P(u1, h1, .08), P(u1, up1, .08), P(u0, up0, .08)], mul(rgb(GLASSY), k.rnd.uniform(.8, 1.2)), "glass", [.8, .8, 1.15, 1.15])
            for f in range(1, 5):
                y = f * 4.4 + .5; m0, m1 = max(h0, h1), min(up0, up1)
                if m0 < y < m1: strip(u0, u1, y - .14, y + .14, .13, BRONZE, "solid")
                a, b = max(m0, y + .5), min(m1, y + 3.2)
                if b - a > .8 and k.rnd.random() < .45: strip(u0 + .1, u1 - .1, a, b, .11, k.rnd.choice([WARM, "#f3dcb0", "#e8b98c"]), "lit")
            k.box(P(u1, (h1 + up1) / 2, .16), (.07 + abs(nx) * .06, max(.05, up1 - h1), .07 + abs(nz) * .06), BRONZE)
            low0, low1 = up0, up1
    # Glazed ground floor under one continuous lit canopy.
    bays = max(1, round(L / 3.1)); w = L / bays
    for i in range(bays):
        a, b = i * w, (i + 1) * w
        if shops:
            lit = i % 3 == 1; strip(a + .12, b - .12, .55, 4.3, .1, WARM if lit else "#6b929b", "lit" if lit else "glass"); strip(a, b, .1, .55, .16, DARK, "solid")
            if lit:   # A dressed shop window: clothes on stands, goods on a plinth and a framed offer.
                tone_ = k.rnd.choice(["#b5523f", "#3f7f78", "#7a5f8f", "#c98a3c"]); m_ = (a + b) / 2; k.box(P(m_, .8, .2), (w - .5 if abs(tx) > .5 else .3, .3, w - .5 if abs(tz) > .5 else .3), "#8a6a48")
                for d_, c_ in ((-.72, tone_), (-.18, "#efe6d4")): p_ = P(m_ + d_ * w / 3.1, 0, .22); k.tube((p_[0], .95, p_[2]), .03, .55, "#5d5145", 6); k.tube((p_[0], 1.45, p_[2]), .17, .5, c_, 10, .11); k.tube((p_[0], 1.95, p_[2]), .12, .42, c_, 10, .15); k.tube((p_[0], 2.37, p_[2]), .15, .05, c_, 10, .05); k.tube((p_[0], 2.44, p_[2]), .055, .2, "#d8c3a6", 8, .075)
                for d_, h_ in ((.5, .34), (.82, .24)): k.box(P(m_ + d_ * w / 3.1, .95 + h_ / 2, .24), (.26, h_, .2) if abs(tx) > .5 else (.2, h_, .26), k.rnd.choice(["#d9a441", "#7d8f6a", "#efe6d4", tone_]))
                strip(m_ + .28 * w, m_ + .4 * w, 1.9, 3.1, .15, "#f7f1e2", "solid"); strip(m_ + .295 * w, m_ + .385 * w, 2.35, 3.0, .16, tone_, "solid")
        else: strip(a, b, .1, 4.3, .1, mul(rgb(PEARL), .72), "solid")
        k.box(P(a, 2.3, .22), (.22, 4.4, .22), BRONZE)
    strip(0, L, 4.25, 4.75, .4, DARK, "solid")
    if canopy:
        size = (L if abs(tx) > .5 else canopy, .26, L if abs(tz) > .5 else canopy); k.box(P(L / 2, 4.55, canopy / 2 + .1), size, PEARL, bottom=True); strip(0, L, 4.44, 4.62, canopy + .13, GOLD, "lit")

def garden(k, cx, cz, a, b, turn, y):
    """A leaf-shaped roof garden with a pale vein path."""
    c, s = math.cos(turn), math.sin(turn); R = lambda u, v: (cx + u * c - v * s, y, cz + u * s + v * c); n = 12; edge = [(-a + 2 * a * i / n, b * (1 - abs(2 * i / n - 1) ** 1.7)) for i in range(n + 1)]
    for i in range(n):
        (u0, v0), (u1, v1) = edge[i], edge[i + 1]; pts = [R(u0, -v0), R(u1, -v1), R(u1, v1), R(u0, v0)]
        k.poly(pts, k.rnd.choice(["#6c8a4e", "#64824a", "#749355"]), "leaf", (cx, y - 5, cz))
        for v in (-1, 1): p0, p1 = R(u0, v * v0), R(u1, v * v1); k.poly([p0, p1, (p1[0], y + .35, p1[2]), (p0[0], y + .35, p0[2])], PEARL, "solid", (cx, y, cz))
    for i in range(1, n): u = edge[i][0]; p = R(u, 0); k.box((p[0], y + .06, p[2]), (1.0, .06, 1.0), "#e0d6c0", turn=turn)
    for _ in range(int(a * b * 1.1)):
        u = k.rnd.uniform(-.85, .85) * a; v = b * (1 - abs(u / a) ** 1.7) * k.rnd.choice((-1, 1)) * k.rnd.uniform(.35, .85); p = R(u, v); shrub(k, (p[0], y, p[2]), k.rnd.uniform(.4, .85), k.rnd.choice([None, None, None, "#c77c86", "#d8b65a"]))

def beam(k, a, b, r, color, mat="solid"):
    a, b = Vector(a), Vector(b); d = (b - a).normalized(); u = d.cross(Vector((0, 1, .01))).normalized() * r; w = d.cross(u.normalized()) * r
    for s0, s1 in ((u + w, u - w), (u - w, -u - w), (-u - w, -u + w), (-u + w, u + w)): k.poly([a + s0, a + s1, b + s1, b + s0], color, mat, (a + b) / 2)
def units(k, x, z, n):
    for i in range(n): k.box((x + i * 2.4, TOP + .8, z), (1.9, 1.3, 2.6), "#b9bebd"); k.tube((x + i * 2.4, TOP + 1.45, z), .62, .14, "#5f6768", 10)

# ---------------------------------------------------------------- hall and entrance tower
k = hall = World("MallHall", 5); x0, z0, x1, z1 = -32.7, -108.2, 10.8, -68.4
k.box(((x0 + x1) / 2, TOP - .1, (z0 + z1) / 2), (x1 - x0, .4, z1 - z0), "#cfcabd")
# Hollow, so the same walls and windows are what the player sees from inside.
for pts, back in (([(4.2, .1, z1), (x1, .1, z1), (x1, TOP, z1), (4.2, TOP, z1)], (0, 9, -90)), *[([(x1, .1, a), (x1, .1, b), (x1, TOP, b), (x1, TOP, a)], (0, 9, -80)) for a, b in ((-90.2, -80.5), (-72.8, z1))]):  # open way to the wing between them
    k.poly(pts, "#dedad0", "solid", back)
facade(k, (x0, z1), (4.2, z1), (0, 1), [(9.2, 10.6, 8.4, 4.3, 1.6), (27.6, 10.8, 8.4, 4.3, 1.6)], 1.7)
facade(k, (x0, z0), (x0, z1), (-1, 0), [(7.6, 11.5, 6, 4.4, 1.6), (20.2, 11.5, 6, 4.4, 1.6), (32.6, 11.5, 6, 4.4, 1.6)], .7)
facade(k, (x1, z0), (x0, z0), (0, -1), [(11.5, 11.6, 8.5, 3.6, 1.4), (32, 11.6, 8.5, 3.6, 1.4)], 0, False)
facade(k, (x1, -90.2), (x1, z0), (1, 0), [], 0, False)
# Glass vault over the atrium, with a lit indoor garden under it.
c = -11.2; r = 5.2; a0, a1 = z0 + 3, z1 - 3; k.box((c, TOP + .14, (a0 + a1) / 2), (r * 2, .1, a1 - a0), "#f3e2bd", "lit")
for i in range(5): z = a0 + 4 + i * 6.4; k.tube((c, TOP + .1, z), 1.5, .7, PEARL, 12); shrub(k, (c, TOP + .7, z), 1.2); shrub(k, (c + 2.8, TOP + .2, z + 2.6), .7); shrub(k, (c - 2.8, TOP + .2, z + 2.6), .7)
for i in range(14):
    p, q_ = ((c + math.cos(t) * r, TOP + .1 + math.sin(t) * 4.2) for t in (math.pi * i / 14, math.pi * (i + 1) / 14)); k.poly([(*p, a0), (*q_, a0), (*q_, a1), (*p, a1)], "#bfe0e4", "clear", (c, 0, (a0 + a1) / 2))
    for j in range(9): z = a0 + (a1 - a0) * j / 8; beam(k, (*p, z), (*q_, z), .09, BRONZE)
for t in (0, .25, .5, .75, 1): p = (c + math.cos(math.pi * t) * r, TOP + .1 + math.sin(math.pi * t) * 4.2); beam(k, (*p, a0), (*p, a1), .09, BRONZE)
garden(k, -24.5, -80, 9.5, 4, math.pi / 2 + .12, TOP + .12); garden(k, -24.5, -99, 7.5, 3.6, math.pi / 2 - .1, TOP + .12); garden(k, 2.4, -97, 8.6, 3.6, math.pi / 2 + .1, TOP + .12); units(k, -.5, -84, 3); solar(k, 2.4, -78.5, TOP + .1, 4, 3)
# Tower: woven bronze round a clear glass drum, where the hall and the wing meet.
tx, tz, R, H = 9.6, -66.2, 6.6, 26.5; N = 30; at = lambda a, y, rr=R: (tx + math.cos(a) * rr, y, tz + math.sin(a) * rr)
for f in range(6): k.tube((tx, f * 4.4 + (.12 if f == 0 else .1), tz), R - .35, .34, "#f3ead8", N); k.tube((tx, f * 4.4 + .42, tz), R - .28, .12, GOLD, N, mat="lit")
k.tube((tx, .4, tz), 1.5, 25, "#f3e6c8", 16, mat="lit")
for f in range(5):                  # small trees on the balconies
    for a in (.7, 1.6, 2.5): p = at(a, f * 4.4 + .45, 4.3); k.tube(p, .45, .5, PEARL, 8); shrub(k, (p[0], p[1] + .5, p[2]), .8)
for i in range(N):
    a, b = math.tau * i / N, math.tau * (i + 1) / N; m_ = at((a + b) / 2, 0); lo_ = 4.6 if 9 < m_[0] < 16.2 and m_[2] > -62.6 else .1; k.poly([at(a, lo_), at(b, lo_), at(b, H), at(a, H)], "#bfe0e4", "clear", (tx, 13, tz))
    k.poly([at(a, H), at(b, H), (tx, H + 3.2, tz)], "#bfe0e4", "clear", (tx, H - 6, tz))
    for s in (-1, 1):
        if i % 2 == 0:
            pts = [at(a + s * .95 * j / 8, 5 + (H - 5) * j / 8, R + (.16 if s > 0 else .3)) for j in range(9)]
            for p, q_ in zip(pts, pts[1:]): beam(k, p, q_, .13, BRONZE if s > 0 else "#c9a368")
for y, w in ((5, .34), (H, .42)): 
    for i in range(N): a, b = math.tau * i / N, math.tau * (i + 1) / N; beam(k, at(a, y, R + .3), at(b, y, R + .3), w, PEARL); beam(k, at(a, y - .45, R + .3), at(b, y - .45, R + .3), .08, GOLD, "lit")
k.tube((tx, H + 3, tz), .16, 2.2, BRONZE, 8, .05)
def sprig(o, u, v, size, mat="lit"):
    """The mall's emblem: five willow leaves on a stem."""
    for ang, scale, col in ((0, 1.15, "#8fd17a"), (.75, 1, "#c9e08a"), (-.75, 1, "#6fc3a0"), (1.45, .78, "#f0c46a"), (-1.45, .78, "#f0c46a")):
        d = (math.sin(ang), math.cos(ang)); s = (d[1], -d[0]); L_ = size * scale; pts = []
        for i in range(9): t = i / 8; pts.append((t, .17 * math.sin(math.pi * t) ** .8))
        out = [o(u + d[0] * L_ * t + s[0] * L_ * w, v + d[1] * L_ * t + s[1] * L_ * w) for t, w in pts] + [o(u + d[0] * L_ * t - s[0] * L_ * w, v + d[1] * L_ * t - s[1] * L_ * w) for t, w in reversed(pts[1:-1])]
        k.poly(out, col, mat, o(u, v, -5))
# Main entrance: a glass porch on the walkway's axis, with a revolving door between two pairs of sliding doors.
ex, half_, F, B_ = 12.6, 3.7, -59.0, -61.5; pane = lambda pts, back: k.poly(pts, "#cfe3e4", "clear", back)
for s in (-1, 1):
    k.box((ex + s * half_, 2.3, F), (.34, 4.6, .34), BRONZE); k.box((ex + s * half_, .22, F), (.5, .44, .5), "#8d8576"); k.box((ex + s * half_, 2.3, B_), (.22, 4.6, .22), BRONZE); x = ex + s * half_
    pane([(x, .1, F), (x, .1, B_), (x, 4.5, B_), (x, 4.5, F)], (ex, 2, -60)); k.box((x, 2.7, (F + B_) / 2), (.1, .12, F - B_), BRONZE); k.box((x, .2, (F + B_) / 2), (.14, .24, F - B_), BRONZE)
k.box((ex, .13, (F + B_) / 2 + .3), (half_ * 2, .06, F - B_ + 1.6), "#d9d0bd"); k.box((ex, .17, F + .75), (3.4, .03, 1.1), "#3b3a38"); k.box((ex, .17, B_ + .9), (5.6, .03, 1.3), "#3b3a38")
k.box((ex, 5.14, -60.2), (half_ * 2 + .7, 1.16, 2.8), PEARL, bottom=True); k.box((ex, 5.14, -58.78), (half_ * 2 - .5, .92, .06), DARK); k.box((ex, 4.53, -58.8), (half_ * 2 + .5, .07, .1), GOLD, "lit"); k.box((ex, 5.78, -60.1), (half_ * 2 + 1, .12, 3.1), BRONZE, bottom=True)
for x in (-2.7, -.9, .9, 2.7): k.tube((ex + x, 4.5, -60.2), .2, .05, "#fff2d2", 12, mat="lit")
# Glass over the doors, and the doors themselves.
k.box((ex, 2.72, F), (half_ * 2, .16, .2), BRONZE)
for x0_, x1_ in ((-3.55, -1.45), (1.45, 3.55), (-1.45, 1.45)): pane([(ex + x0_, 2.8, F), (ex + x1_, 2.8, F), (ex + x1_, 4.55, F), (ex + x0_, 4.55, F)], (ex, 3, B_))
for x in (-2.5, -1.45, 0, 1.45, 2.5): k.box((ex + x, 3.66, F), (.08, 1.8, .1), BRONZE)
for s in (-1, 1):
    k.box((ex + s * 1.45, 1.4, F), (.16, 2.6, .2), BRONZE)
    for q0, q1, o in ((1.56, 2.5, .05), (2.5, 3.5, -.05)):
        a, b = ex + s * q0, ex + s * q1; pane([(a, .16, F + o), (b, .16, F + o), (b, 2.62, F + o), (a, 2.62, F + o)], (ex, 1.4, B_)); m_ = (a + b) / 2
        for y in (.24, 2.58): k.box((m_, y, F + o), (abs(b - a), .12, .07), BRONZE)
        for e in (a, b): k.box((e, 1.4, F + o), (.07, 2.4, .07), BRONZE)
        h = ex + s * (2.5 + (.14 if q0 > 2 else -.14)); k.tube((h, .9, F + o + .1), .022, .9, "#d9dcdc", 8); [k.box((h, y, F + o + .06), (.03, .03, .1), "#d9dcdc") for y in (.98, 1.72)]
        k.box((m_, 1.35, F + o + .006), (abs(b - a) * .8, .035, .004), "#f3efe4")   # Stripe, so nobody walks into the glass.
Rr = 1.3; rz = F - .1; ring_ = lambda a, y, r=Rr: (ex + math.cos(a) * r, y, rz + math.sin(a) * r)
for i in range(24):
    a, b = math.tau * i / 24, math.tau * (i + 1) / 24; side_ = abs(math.cos((a + b) / 2)) > .72
    beam(k, ring_(a, 2.68), ring_(b, 2.68), .12, BRONZE); beam(k, ring_(a, .2), ring_(b, .2), .035, BRONZE)
    if side_: pane([ring_(a, .16), ring_(b, .16), ring_(b, 2.6), ring_(a, 2.6)], (ex, 1.4, rz))
k.tube((ex, 2.6, rz), 1.34, .2, PEARL, 24); k.tube((ex, .13, rz), 1.28, .04, "#4b4a47", 24); k.tube((ex, .16, rz), .055, 2.5, "#d9dcdc", 10)
for i in range(4):
    a = .45 + i * math.pi / 2; p, q_ = ring_(a, .2, .06), ring_(a, .2, 1.2); up = lambda v, y: (v[0], y, v[2]); mid_ = (ring_(a + .5, 1, .6))
    pane([up(p, .2), up(q_, .2), up(q_, 2.55), up(p, 2.55)], mid_); beam(k, up(q_, .2), up(q_, 2.55), .03, BRONZE)
    for y in (.24, 2.52): beam(k, up(p, y), up(q_, y), .035, BRONZE)
    beam(k, up(ring_(a, 1.05, .3), 1.05), up(ring_(a, 1.05, 1.05), 1.05), .02, "#d9dcdc")
# Bay trees in tubs either side, and a lobby behind the glass.
for s in (-1, 1):
    for x, z, r in ((half_ + .75 if s < 0 else half_ + .55, F + .15, .85),): k.tube((ex + s * x, .1, z), .34, .62, "#7c7467", 16, .44); k.tube((ex + s * x, .7, z), .4, .03, "#43352a", 16); k.tube((ex + s * x, .7, z), .045, .8, "#6a4f38", 8); shrub(k, (ex + s * x, 1.35, z), r)
k.box((ex + .2, 1.3, B_ - .02), (1.5, 2.1, .12), DARK); k.box((ex + .2, 1.45, B_ + .05), (1.3, 1.5, .03), "#fff4da", "lit")
for i in range(5): k.box((ex + .2 - .1, 2.02 - i * .26, B_ + .075), (.8, .06, .01), ("#304b49", "#a8483c", "#3f7f78", "#7a5f8f", "#c98a3c")[i]); k.tube((ex + .2 + .47, 1.98 - i * .26, B_ + .07), .05, .02, DARK, 8)

# ---------------------------------------------------------------- east wing
k = wing = World("MallWing", 9); x0, z0, x1, z1 = 10.8, -89.6, 32.3, -61.6
k.box(((x0 + x1) / 2, TOP - .1, (z0 + z1) / 2), (x1 - x0, .4, z1 - z0), "#cfcabd")  # Hollow like the hall: shops fill it on every floor.
k.poly([(x0, .1, z1), (15.6, .1, z1), (15.6, TOP, z1), (x0, TOP, z1)], "#dedad0", "solid", (14, 9, -80))
facade(k, (15.6, z1), (x1, z1), (0, 1), [(8.4, 11.2, 7.3, 4.6, 1.8)], 3.0)
facade(k, (x1, z1), (x1, z0), (1, 0), [(7.6, 11.2, 6.4, 4.5, 1.7), (20.6, 11.2, 6.4, 4.5, 1.7)], 1.0)
facade(k, (x1, z0), (x0, z0), (0, -1), [], 0, False); facade(k, (x0, z0 + 21), (x0, z1), (-1, 0), [], 0, False)
sprig(lambda u, v, o=.56: (u, v, z1 + o), 24, 17.3, 3.4)
for i in range(3): x = 15 + i * 6; k.box((x, 2.1, z0 - .22), (4, 3.6, .2), "#7f8886"); k.box((x, 4.1, z0 - .8), (4.6, .16, 1.4), DARK, bottom=True)
garden(k, 21.5, -70.5, 9, 4.6, .18, TOP + .12); garden(k, 27, -82.5, 6, 2.8, math.pi / 2, TOP + .12); solar(k, 17, -80, TOP + .1, 4, 3); units(k, 14.6, -86.4, 3)
report.clear(); clear(); shown = []
for kit in (hall, wing): objs = kit.objects(); export(kit.name, objs); shown += objs
print("MALL_BUILDING_READY", json.dumps(report))
# Two quick views; +z (north, the car park) is Blender -y and x is mirrored.
exec(compile("sc = bpy.context.scene" + source.split("sc = bpy.context.scene", 1)[1].split("def sheet(")[0], "render", "exec")); sun.rotation_euler = (.7, .25, .5)
m = bpy.data.materials["clear"]; m.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = .22; m.surface_render_method = "BLENDED"
l = bpy.data.materials["lit"].node_tree; l.links.new(l.nodes["Color Attribute"].outputs[0] if "Color Attribute" in l.nodes else [n for n in l.nodes if n.type == "VERTEX_COLOR"][0].outputs[0], l.nodes["Principled BSDF"].inputs["Emission Color"]); l.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = .6
sc.render.resolution_x, sc.render.resolution_y = 1500, 850; cam.data.lens = 34
for file, eye, aim in (("mall-front", (18, -15, 34), (0, -80, 8)), ("mall-low", (-9, -30, 5), (6, -70, 11)), ("mall-side", (75, -35, 30), (8, -80, 8))):
    cam.location = (-eye[0], -eye[1], eye[2]); cam.rotation_euler = (Vector((-aim[0], -aim[1], aim[2])) - cam.location).to_track_quat("-Z", "Y").to_euler(); sc.render.filepath = str(PREVIEW / (file + ".png")); bpy.ops.render.render(write_still=True)
