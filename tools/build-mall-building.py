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
            if lit: strip(a + .5, b - .5, 1, 2.6, .13, k.rnd.choice(["#b5523f", "#3f7f78", "#7a5f8f", "#c98a3c"]), "solid")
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
    a, b = math.tau * i / N, math.tau * (i + 1) / N; k.poly([at(a, .1), at(b, .1), at(b, H), at(a, H)], "#bfe0e4", "clear", (tx, 13, tz))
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
# Covered link from the tower doors to the car-park walkway.
for i in (-1, 1): beam(k, (tx + i * 2.6, 0, -59.0), (tx + i * 2.6, 3.7, -59.0), .1, BRONZE); beam(k, (tx + i * 1.2, 0, -59.55), (tx + i * 1.2, 3, -59.55), .07, BRONZE)
k.box((tx + 1.4, 3.8, -59.1), (8.6, .24, 2.6), PEARL, bottom=True); k.box((tx + 1.4, 3.72, -57.78), (8.6, .16, .06), GOLD, "lit")

# ---------------------------------------------------------------- east wing
k = wing = World("MallWing", 9); x0, z0, x1, z1 = 10.8, -89.6, 32.3, -61.6
k.box(((x0 + x1) / 2, TOP - .1, (z0 + z1) / 2), (x1 - x0, .4, z1 - z0), "#cfcabd")  # Hollow like the hall: shops fill it on every floor.
k.poly([(x0, .1, z1), (15.6, .1, z1), (15.6, TOP, z1), (x0, TOP, z1)], "#dedad0", "solid", (14, 9, -80))
facade(k, (15.6, z1), (x1, z1), (0, 1), [(8.4, 11.2, 7.3, 4.6, 1.8)], 3.0)
facade(k, (x1, z1), (x1, z0), (1, 0), [(7.6, 11.2, 6.4, 4.5, 1.7), (20.6, 11.2, 6.4, 4.5, 1.7)], 1.0)
facade(k, (x1, z0), (x0, z0), (0, -1), [], 0, False); facade(k, (x0, z0 + 21), (x0, z1), (-1, 0), [], 0, False)
sprig(lambda u, v, o=.72: (u, v, z1 + o), 24, 17.3, 3.4)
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
