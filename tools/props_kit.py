# Rounded, detailed vehicles and furniture shared by the factories, airport and railway.
# Run inside build-factories.py, which supplies Kit, Side, lettering, branch, mul and rgb.
# A prop is a small Kit with .ref = (model, tint): put() stores its place, and the city shows one shared copy there.
# "tint" is the paint each copy brings, "gloss" is lacquer with its own colour, "soft" is cloth, rubber and plastic.
import bmesh as _bm
Q = 0                      # detail being built: 0 close, 1 street, 2 far away
RUBBER, TRIM, SEAT, CHROME, LENS, REDLENS, GLASSY = "#1d1f20", "#2b3033", "#3a4146", "#c4cacc", "#fff4d8", "#c8281f", "#26343c"
PARTS = {"#141617": 1, "#15181a": 1, LENS: 2, REDLENS: 3, "#f4f2ea": 4, "#f0c94a": 4}
SMOOTH_ANGLE = math.radians(47)

def _smooth_objects(self, suffix="", smooth=()):
    """Joins neighbouring faces so curves shade as curves, while real corners stay crisp."""
    made = _flat_objects(self, suffix, smooth); tree = _around(self) if getattr(self, "shaded", False) else None
    for o in made:
        b = _bm.new(); b.from_mesh(o.data); _bm.ops.remove_doubles(b, verts=b.verts, dist=.0004); b.to_mesh(o.data); b.free()
        o.data.shade_smooth(); o.data.set_sharp_from_angle(angle=SMOOTH_ANGLE)
        if tree: _shade(o.data, tree)
        if getattr(self, "weighted", False):
            w = o.modifiers.new("w", "WEIGHTED_NORMAL"); w.keep_sharp = True; w.weight = 100
            bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data = me
    return made
def _around(k):
    """Everything of one vehicle, with the road under it, for measuring how open each corner is to the sky."""
    from mathutils.bvhtree import BVHTree
    V, F = [], []
    for mat, (v, f, *_) in k.parts.items(): n = len(V); V += v; F += [tuple(n + i for i in q) for q in f]
    n = len(V); g = getattr(k, "ground", 0); V += [Vector(p) for p in ((-9, g, -40), (9, g, -40), (9, g, 40), (-9, g, 40))]; F.append((n, n + 1, n + 2, n + 3)); return BVHTree.FromPolygons(V, F)
_RAYS = [Vector((math.cos(i * 2.39996) * math.sqrt(1 - y * y), y, math.sin(i * 2.39996) * math.sqrt(1 - y * y))) for i in range(40) for y in ((i + .5) / 20 - 1,)]
def _shade(me, tree, reach=.9):
    """Ambient occlusion goes into the alpha of the vertex colour."""
    col = me.color_attributes.active_color.data; open_ = {}
    for v in me.vertices:
        n = Vector((v.normal.x, v.normal.z, -v.normal.y)); at = Vector((v.co.x, v.co.z, -v.co.y)) + n * .012; total = hit = 0
        for d in _RAYS:
            w = d.dot(n)
            if w < .12: continue
            total += w; h = tree.ray_cast(at, d, reach)
            if h[0] is not None: hit += w * (1 - (h[3] / reach) ** 1.5)
        open_[v.index] = max(.12, 1 - hit / max(.01, total))
    for l in me.loops: c = col[l.index].color; col[l.index].color = (c[0], c[1], c[2], open_[l.vertex_index])
def _tile(k, mat, start, tile, at):
    """Gives everything added to a surface since `start` one of the parts drawn by tools/build-vehicle-details.py."""
    v, f, c, uv = k.parts[mat]
    for i in range(start, len(v)): a, b = at(v[i]); uv[i] = (100 + tile + min(.985, max(.015, a)), b)
def _count(k, mat): return len(k.parts[mat][0]) if mat in k.parts else 0
if "_flat_objects" not in globals(): _flat_objects = Kit.objects; Kit.objects = _smooth_objects

# ---------------------------------------------------------------- rounded shapes
def _emit(k, bm, at, turn, colour, mat):
    c, s = math.cos(turn), math.sin(turn); bm.normal_update()
    for f in bm.faces:
        p = [v.co for v in f.verts]; k.poly([(at[0] + v.x * c - v.z * s, at[1] + v.y, at[2] + v.x * s + v.z * c) for v in p], colour, mat)
    bm.free()
def _bevel(bm, r):
    if r > 0 and Q < 2: _bm.ops.bevel(bm, geom=list(bm.edges), offset=r, segments=2 if Q == 0 else 1, profile=.5, affect="EDGES", clamp_overlap=True)
def rbox(k, at, size, colour, r=.05, mat="soft", turn=0):
    bm = _bm.new(); _bm.ops.create_cube(bm, size=1)
    for v in bm.verts: v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    n = _count(k, mat); _bevel(bm, min(r, min(size) * .48)); _emit(k, bm, at, turn, colour, mat)
    face = PARTS.get(colour) if isinstance(colour, str) else None
    if colour in ("#f4f2ea", "#f0c94a") and size[2] > .03: face = None
    if colour in ("#15181a", "#141617") and not (size[0] > .6 and size[2] <= .06): face = None
    if colour == LENS and size[0] < .16: face = None
    if face:
        side = 1 if at[2] > 0 else -1; _tile(k, mat, n, face, lambda p: ((p.x - at[0]) / size[0] * side + .5, (p.y - at[1]) / size[1] * .97 + .5))
def profile(k, pts, half, colour, r=.06, mat="tint", x=0, at=(0, 0, 0), turn=0):
    """A side view (z, y) pulled across the width and rounded on every edge."""
    bm = _bm.new(); a = [bm.verts.new((x - half, y, z)) for z, y in pts]; b = [bm.verts.new((x + half, y, z)) for z, y in pts]; n = len(pts)
    bm.faces.new(a); bm.faces.new(b[::-1]); [bm.faces.new((a[i], b[i], b[(i + 1) % n], a[(i + 1) % n])) for i in range(n)]
    _bm.ops.recalc_face_normals(bm, faces=bm.faces); _bevel(bm, r); _emit(k, bm, at, turn, colour, mat)
def lathe(k, at, prof, colour, n=20, axis="x", mat="soft"):
    """prof = [(along, radius)], turned about an axis."""
    n = max(6, int(n * (1, .6, .4)[Q])); at = Vector(at); u, v, w = {"x": ((1, 0, 0), (0, 1, 0), (0, 0, 1)), "y": ((0, 1, 0), (0, 0, 1), (1, 0, 0)), "z": ((0, 0, 1), (1, 0, 0), (0, 1, 0))}[axis]; u, v, w = Vector(u), Vector(v), Vector(w)
    P = lambda s, r, i: at + u * s + (v * math.cos(i * math.tau / n) + w * math.sin(i * math.tau / n)) * r
    for (s0, r0), (s1, r1) in zip(prof, prof[1:]):
        for i in range(n):
            q = [P(s0, r0, i), P(s0, r0, i + 1), P(s1, r1, i + 1), P(s1, r1, i)]
            if r0 < .001: q = q[1:]
            elif r1 < .001: q = q[:3]
            if s1 >= s0 and not (s1 == s0 and r1 > r0): q = q
            k.poly(q, colour, mat)
def pipe(k, pts, r, colour, n=8, mat="soft"):
    if Q == 2 and r < .04: return
    for a, b in zip(pts, pts[1:]): branch(k, a, b, r, colour, max(4, n - 3 * Q), mat)
def ringpipe(k, at, R, r, colour, tilt=0, n=16):
    pts = [Vector((math.cos(a) * R, math.sin(a) * R * math.sin(tilt), math.sin(a) * R * math.cos(tilt))) + Vector(at) for a in (i * math.tau / n for i in range(n + 1))]; pipe(k, pts, r, colour, 6)
def tyre(k, x, y, z, r, w=.22, hub=CHROME, spokes=5):
    """Rounded tyre with sidewalls, a dished rim and spokes on the outside."""
    e = 1 if x > 0 else -1; h = w / 2; rim = r * .64
    m = _count(k, "soft"); lathe(k, (x, y, z), [(-h, rim), (-h * 1.02, r * .8), (-h, r * .92), (-h * .78, r * .99), (-h * .5, r), (h * .5, r), (h * .78, r * .99), (h, r * .92), (h * 1.02, r * .8), (h, rim)], RUBBER, 32)
    v, f, c, uv = k.parts["soft"]
    for i in range(m, len(v), 4):   # tread round the outside, raised rings on the walls
        q = v[i:i + 4]; flat_ = all(math.hypot(p.y - y, p.z - z) > r * .95 for p in q); a = [math.atan2(p.z - z, p.y - y) / math.tau for p in q]; a = [t + 1 if max(a) - t > .5 else t for t in a]
        for j, p in enumerate(q): d = math.hypot(p.y - y, p.z - z); uv[i + j] = (105 + min(.985, max(.015, (p.x - x) / w * .9 + .5)), a[j] * 9) if flat_ else (106 + min(.985, max(.015, (d - rim) / (r - rim))), a[j] * 4)
    if Q == 2: lathe(k, (x, y, z), [(h + .004, rim), (h + .004, 0)] if e > 0 else [(-h - .004, 0), (-h - .004, rim)], hub, 20, mat="gloss"); return
    face = lambda pr, c, m="gloss": lathe(k, (x, y, z), pr if e > 0 else [(-s, q) for s, q in reversed(pr)], c, 22, mat=m)
    m = _count(k, "gloss"); face([(h * .3, rim * .86), (h * .3, 0)], "#8d9698"); _tile(k, "gloss", m, 8, lambda p: ((p.y - y) / rim / 1.8 + .5, (p.z - z) / rim / 1.8 + .5))
    face([(h, rim), (h * 1.03, rim * .97), (h * .55, rim * .86), (h * .3, rim * .84)], "#aeb6b9"); face([(h * .3, rim * .3), (h * .95, rim * .24), (h, 0)], hub)
    for i in range(spokes):
        a = i * math.tau / spokes; q = Vector((x + e * h * .72, y, z)); d = Vector((0, math.cos(a), math.sin(a))); t = Vector((0, -math.sin(a), math.cos(a))); o = Vector((e * h * .22, 0, 0)); b, c = rim * .16, rim * .11
        p = [q + d * rim * .15 - t * b, q + d * rim * .15 + t * b, q + d * rim * .93 + t * c, q + d * rim * .93 - t * c]; k.poly([v + o for v in p], hub, "gloss", q - o * 9)
        for m in (0, 2) if Q == 0 else (): j = (m + 3) % 4; A, B = (p[1], p[2]) if m == 0 else (p[3], p[0]); k.poly([A + o, B + o, B - o, A - o], mul(rgb(hub), .8), "gloss", q)

# ---------------------------------------------------------------- cars
def _ease(rows, a, b, z):
    """Monotone curve through the rows, so roofs and bonnets have no kinks."""
    i = rows.index(a); h = b[0] - a[0]; t = (z - a[0]) / max(1e-9, h); out = []
    slope = lambda j, c: (rows[j + 1][c] - rows[j][c]) / max(1e-9, rows[j + 1][0] - rows[j][0])
    def tangent(j, c):
        if j in (0, len(rows) - 1): return slope(min(j, len(rows) - 2), c)
        p, q = slope(j - 1, c), slope(j, c); return 0 if p * q <= 0 else 2 * p * q / (p + q)
    for c in range(1, len(a)):
        if c == 5: out.append(a[c] + (b[c] - a[c]) * t); continue
        m0, m1 = tangent(i, c) * h, tangent(i + 1, c) * h; out.append((2 * t ** 3 - 3 * t * t + 1) * a[c] + (t ** 3 - 2 * t * t + t) * m0 + (3 * t * t - 2 * t ** 3) * b[c] + (t ** 3 - t * t) * m1)
    return out
def _at(rows, z):
    for a, b in zip(rows, rows[1:]):
        if a[0] <= z <= b[0] + 1e-9: return _ease(rows, a, b, z)
        if False: t = (z - a[0]) / max(1e-9, b[0] - a[0]); return [p + (q - p) * t for p, q in zip(a[1:], b[1:])]
    return list(rows[-1][1:])
def _car(rows, glassrows, wheels, doors, roof_, van=False, R=.33, spokes=5, grille=True, hub=CHROME):
    """rows: z, half width, underside, belt, top, cabin 0-1. The skin is one continuous surface, with glass set flush."""
    k = Kit("car"); arch = R + .055; zs = {r[0] for r in rows}
    for c in wheels: zs |= {round(c + math.sin(a) * arch, 4) for a in (i * math.pi / (2 * (6, 3, 2)[Q]) for i in range(-(6, 3, 2)[Q], (6, 3, 2)[Q] + 1))} | {c - arch - .002, c + arch + .002}
    if Q == 0: zs |= {q for d in doors for q in (d, d + .014)} | {a[0] + (b[0] - a[0]) * i / 4 for a, b in zip(rows, rows[1:]) if b[0] - a[0] > .3 for i in (1, 2, 3)}
    zs |= {q for g in glassrows for q in g}; zs = sorted(zs); zs = [z for i, z in enumerate(zs) if i == 0 or z - zs[i - 1] > .0008]; rings = []
    for z in zs:
        w, yb, belt, top, c = _at(rows, z)
        for q in wheels:
            if abs(z - q) <= arch: yb = max(yb, R + math.sqrt(max(0, arch * arch - (z - q) ** 2)))
        h = belt - yb; L = lambda a, b: a + (b - a) * c; rh = w * roof_
        rings.append([(w - .34, yb), (w - .05, yb), (w - .005, yb + h * .16), (w + .008, yb + h * .5), (w - .004, belt - min(.09, h * .3)), (w - .045, belt), (L(w - .13, w - .08), L(belt + (top - belt) * .5, belt + .022)), (L(w * .83, rh), L(top - .014, top - .075)), (L(w * .765, rh - .055), L(top - .004, top - .022)), (0, top)])
    N = 10
    for i in range(len(zs) - 1):
        z0, z1 = zs[i], zs[i + 1]; m = (z0 + z1) / 2; glass_ = any(a - 1e-4 <= m <= b + 1e-4 for a, b in glassrows); c0, c1 = _at(rows, z0)[4], _at(rows, z1)[4]; slope = abs(c1 - c0) > 1e-5; line = Q == 0 and any(d <= m <= d + .014 for d in doors); front = m < 0
        for j in range(N - 1):
            col, mat = WHITE, "tint"
            if j == 0: col, mat = "#17191a", "soft"
            elif j == 1: col, mat = TRIM, "soft"
            elif j == 6 and glass_: col, mat = GLASSY, "glass"
            elif j == 8 and slope and glass_ or (j == 8 and slope and van and front): col, mat = GLASSY, "glass"
            elif j == 5 and glass_ and c0 + c1 > 1.2: col, mat = "#1b1f21", "gloss"
            elif line and 2 <= j <= 4: col, mat = "#101213", "soft"
            elif j == 3 and m < zs[0] + .34: col, mat = LENS, "lit"
            elif j in (3, 4) and m > zs[-1] - (.12 if van else .22): col, mat = REDLENS, "gloss"
            a, b, c, d = rings[i][j], rings[i][j + 1], rings[i + 1][j + 1], rings[i + 1][j]
            for e in (1, -1):
                p = [(e * a[0], a[1], z0), (e * b[0], b[1], z0), (e * c[0], c[1], z1), (e * d[0], d[1], z1)]
                if (Vector(p[2]) - Vector(p[0])).cross(Vector(p[3]) - Vector(p[1])).length > 1e-7:
                    t = _count(k, mat); k.poly(p if e > 0 else p[::-1], col, mat)
                    if col == LENS: lo, hi = min(q[1] for q in p), max(q[1] for q in p); _tile(k, mat, t, 2, lambda q: ((q.z - zs[0]) / .34, (q.y - lo) / max(.01, hi - lo)))
                    elif col == REDLENS: _tile(k, mat, t, 3, lambda q: ((zs[-1] - q.z) / .22, (q.y - yb0) / .4)) if (yb0 := _at(rows, zs[-1])[1] + .1) else None
    for rg, z, e in ((rings[0], zs[0], -1), (rings[-1], zs[-1], 1)):
        for a, b, col, mat in ((0, 3, TRIM, "soft"), (3, N - 1, WHITE, "tint")):
            for j in range(a, b): p = [(rg[j][0], rg[j][1], z), (rg[j + 1][0], rg[j + 1][1], z), (-rg[j + 1][0], rg[j + 1][1], z), (-rg[j][0], rg[j][1], z)]; k.poly(p if e < 0 else p[::-1], col, mat) if (Vector(p[0]) - Vector(p[1])).length > 1e-5 else None
    F, B = zs[0], zs[-1]; yb, belt, top = _at(rows, F)[1:4]; W = max(r[1] for r in rows)
    k.box((0, .33, (F + B) / 2), (1.1, .26, B - F - .5), "#17191a", "soft", bottom=True)
    for z in wheels: [tyre(k, e * (W - .13), R, z, R, .21 if R < .345 else .25, hub, spokes) for e in (-1, 1)]
    if Q < 2:
        if grille: rbox(k, (0, yb + .17, F - .005), (.95, .16, .05), "#141617", .02); rbox(k, (0, yb + .055, F + .0), (1.16, .05, .06), CHROME if not van else TRIM, .02, "gloss")
        rbox(k, (0, yb + .1, B + .005), (1.3, .14, .06), TRIM, .03)
        for z, y, c in ((F - .035, yb + .17, "#f4f2ea"), (B + .02, _at(rows, B)[1] + .33, "#f0c94a")): rbox(k, (0, y, z), (.46, .11, .015), c, .005, "gloss")
        for e in (-1, 1):   # mirrors
            zc = min(z for z, *_ in rows if _at(rows, z)[4] > .3) if False else doors[0] + .14; w, _, bl, _, _ = _at(rows, zc); rbox(k, (e * (w + .1), bl + .1, zc), (.17, .12, .09), WHITE, .035, "tint"); rbox(k, (e * (w + .1), bl + .1, zc + .048), (.13, .085, .006), "#9fb4bd", .002, "glass"); rbox(k, (e * (w + .0), bl + .05, zc), (.1, .035, .05), TRIM, .012)
    if Q == 0:
        for i in range(3): rbox(k, (0, yb + .125 + i * .045, F - .032), (.9, .012, .012), CHROME, .004, "gloss") if grille and i != 1 else None
        for e in (-1, 1):
            for d, d2 in zip(doors, doors[1:]): w, _, bl, _, _ = _at(rows, d2 - .16); rbox(k, (e * (w + .004), bl - .13, d2 - .17), (.03, .03, .16), CHROME, .012, "gloss")
            rbox(k, (e * .5, _at(rows, B)[1] + .02, B - .03), (.09, .05, .1), CHROME, .02, "gloss"); w, y, *_ = _at(rows, 0); rbox(k, (e * (w - .02), y + .02, 0), (.05, .06, wheels[1] - wheels[0] - 2 * arch - .06), TRIM, .02)
    return k
def _sedan(): return _car([(-2.14, .60, .30, .60, .625, 0), (-2.10, .73, .25, .63, .67, 0), (-1.99, .82, .21, .68, .735, 0), (-1.72, .86, .20, .75, .80, 0), (-1.2, .875, .20, .80, .87, 0), (-.86, .885, .19, .84, .925, 0), (-.12, .895, .19, .885, 1.40, 1), (.30, .895, .19, .895, 1.43, 1), (.82, .89, .19, .905, 1.40, 1), (1.42, .875, .20, .905, 1.0, .06), (1.5, .87, .21, .90, .985, 0), (1.95, .82, .24, .88, .955, 0), (2.08, .75, .28, .85, .92, 0), (2.12, .66, .33, .80, .86, 0)], [(-.86, .27), (.35, 1.42)], (-1.32, 1.30), (-.68, .30, 1.0), .66)
def _hatch(): return _car([(-1.98, .60, .32, .64, .67, 0), (-1.94, .74, .26, .67, .72, 0), (-1.82, .83, .22, .73, .79, 0), (-1.5, .865, .21, .80, .87, 0), (-1.02, .88, .20, .86, .96, 0), (-.34, .895, .20, .91, 1.50, 1), (.3, .895, .20, .93, 1.55, 1), (1.25, .885, .20, .95, 1.51, 1), (1.72, .85, .24, .95, 1.10, .3), (1.88, .82, .27, .92, .98, 0), (1.95, .75, .31, .86, .92, 0)], [(-1.02, .12), (.2, 1.02), (1.10, 1.72)], (-1.24, 1.24), (-.82, .15, .92), .7)
def _van(): return _car([(-2.34, .66, .34, .74, .79, 0), (-2.30, .80, .27, .78, .85, 0), (-2.18, .90, .23, .85, .94, 0), (-1.85, .94, .22, .95, 1.10, 0), (-1.62, .95, .22, .99, 1.20, .02), (-.95, .96, .22, 1.04, 1.96, 1), (-.7, .96, .22, 1.05, 2.04, 1), (.6, .96, .22, 1.05, 2.08, 1), (2.2, .955, .23, 1.05, 2.06, 1), (2.32, .93, .27, 1.04, 2.0, 1), (2.36, .90, .32, 1.02, 1.93, 1)], [(-1.62, -.38)], (-1.55, 1.42), (-1.36, -.3, .82), .84, True)

# Bodies of their own: a wedge with its engine behind the seats, a long-bonneted coupe, a big saloon, a tall estate car, a pickup and a taxi.
def _shut(k, rows, z, y=.02): w, yb, belt, top, c = _at(rows, z); return w, yb, belt, top
def _sport():
    rows = [(-2.24, .66, .20, .40, .42, 0), (-2.17, .84, .15, .45, .485, 0), (-1.95, .935, .13, .57, .61, 0), (-1.45, .975, .13, .735, .765, 0), (-1.0, .955, .13, .745, .775, 0), (-.74, .945, .13, .755, .82, 0), (.10, .94, .13, .80, 1.115, 1), (.42, .95, .13, .835, 1.13, 1), (.72, .97, .13, .865, 1.09, 1), (1.5, 1.0, .14, .905, .955, .06), (1.85, .985, .16, .915, .94, 0), (2.08, .93, .24, .90, .92, 0), (2.15, .85, .31, .86, .875, 0)]
    k = _car(rows, [(-.74, .40), (.80, 1.42)], (-1.36, 1.33), (-.52, .52), .70, R=.35, spokes=10, grille=False, hub="#3b4144")
    rbox(k, (0, .15, -2.16), (1.62, .03, .26), "#121415", .012); rbox(k, (0, .245, -2.215), (.62, .11, .05), "#121415", .03); rbox(k, (0, .2, 2.12), (1.5, .14, .2), "#121415", .03)
    for e in (-1, 1):
        rbox(k, (e * .62, .30, -2.12), (.36, .15, .09), "#121415", .04); rbox(k, (e * .975, .52, .74), (.05, .30, .34), "#121415", .05); rbox(k, (e * .96, .17, 0), (.07, .07, 1.7), "#121415", .02); rbox(k, (e * .38, .755, -1.32), (.26, .02, .34), "#121415", .008)
        rbox(k, (e * .66, 1.02, 1.98), (.05, .2, .12), "#121415", .02)
        if Q < 2:
            for u in (.5, .74): lathe(k, (e * u, .72, 2.115), [(0, .085), (.05, .08), (.06, .0)], REDLENS, 16, "z", "gloss"); lathe(k, (e * u, .72, 2.10), [(0, .10), (.045, .10), (.045, .085)], CHROME, 16, "z", "gloss")
            for u in (.16, .30): lathe(k, (e * u, .30, 2.12), [(0, .055), (.12, .055), (.12, .04), (.04, .04)], CHROME, 14, "z", "gloss")
        if Q == 0: [rbox(k, (e * .33, .985 - i * .012, 1.02 + i * .11), (.34, .014, .05), "#121415", .004) for i in range(5)]
    rbox(k, (0, 1.13, 2.02), (1.72, .035, .30), WHITE, .015, "tint"); return k
def _coupe():
    rows = [(-2.32, .62, .25, .53, .55, 0), (-2.25, .80, .20, .60, .635, 0), (-2.02, .90, .16, .69, .735, 0), (-1.45, .945, .15, .80, .845, 0), (-.85, .925, .15, .82, .87, 0), (-.40, .915, .15, .835, .91, 0), (.34, .91, .15, .865, 1.25, 1), (.62, .92, .15, .88, 1.265, 1), (.95, .94, .15, .905, 1.22, 1), (1.78, .965, .17, .925, .985, .06), (2.02, .94, .20, .915, .95, 0), (2.2, .86, .27, .885, .915, 0), (2.26, .74, .33, .84, .865, 0)]
    k = _car(rows, [(-.40, .58), (.74, 1.70)], (-1.42, 1.38), (-.24, .92), .68, R=.35, spokes=7, grille=False)
    rbox(k, (0, .40, -2.285), (.96, .25, .08), "#121415", .07); rbox(k, (0, .535, -2.30), (1.0, .02, .07), CHROME, .008, "gloss"); rbox(k, (0, .27, 2.22), (1.2, .13, .12), "#121415", .03); rbox(k, (0, .985, 2.03), (1.5, .03, .2), WHITE, .012, "tint")
    if Q < 2: [rbox(k, (0, .34 + i * .055, -2.325), (.9, .012, .015), CHROME, .004, "gloss") for i in range(3)]
    for e in (-1, 1):
        rbox(k, (e * .945, .62, -.72), (.03, .14, .3), "#121415", .012); rbox(k, (e * .95, .62, -.72), (.03, .016, .28), CHROME, .005, "gloss"); rbox(k, (e * .3, .865, -1.1), (.12, .03, .7), "#121415", .01)
        if Q < 2: [lathe(k, (e * u, .30, 2.22), [(0, .05), (.11, .05), (.11, .036), (.04, .036)], CHROME, 14, "z", "gloss") for u in (.42, .55)]
    return k
def _luxury():
    rows = [(-2.44, .78, .32, .74, .77, 0), (-2.40, .88, .26, .82, .875, 0), (-2.22, .935, .21, .87, .935, 0), (-1.85, .95, .20, .90, .97, 0), (-1.1, .955, .19, .92, 1.0, 0), (-.80, .955, .19, .925, 1.015, 0), (-.10, .955, .19, .95, 1.47, 1), (.45, .955, .19, .96, 1.51, 1), (1.08, .955, .19, .965, 1.47, 1), (1.74, .95, .20, .965, 1.07, .06), (1.86, .945, .21, .96, 1.045, 0), (2.24, .91, .24, .945, 1.015, 0), (2.40, .84, .28, .92, .975, 0), (2.45, .74, .33, .87, .91, 0)]
    k = _car(rows, [(-.80, .42), (.50, 1.12), (1.18, 1.70)], (-1.50, 1.48), (-.58, .46, 1.24), .68, R=.365, spokes=12, grille=False)
    rbox(k, (0, .68, -2.46), (.72, .46, .08), CHROME, .03, "gloss"); rbox(k, (0, .67, -2.485), (.62, .37, .06), "#141617", .015); rbox(k, (0, .36, -2.43), (1.4, .1, .07), "#141617", .03); rbox(k, (0, .36, 2.44), (1.3, .05, .05), CHROME, .02, "gloss")
    if Q < 2: [rbox(k, (-.27 + i * .06, .67, -2.52), (.018, .36, .02), CHROME, .006, "gloss") for i in range(10)]
    for e in (-1, 1):
        rbox(k, (e * .955, .40, 0), (.03, .035, 2.0), CHROME, .012, "gloss"); pipe(k, [(e * .925, .985, -.62), (e * .915, .995, .5), (e * .91, .995, 1.6)], .014, CHROME, 6, "gloss")
        if Q < 2: rbox(k, (e * .56, .33, 2.45), (.2, .07, .08), CHROME, .03, "gloss")
    if Q < 2: branch(k, (0, .95, -2.36), (0, 1.03, -2.38), .012, CHROME, 6, "gloss")
    return k
def _suv():
    rows = [(-2.28, .78, .44, .88, .91, 0), (-2.24, .90, .37, .96, 1.02, 0), (-2.05, .955, .32, 1.02, 1.085, 0), (-1.6, .97, .31, 1.05, 1.13, 0), (-1.12, .975, .30, 1.07, 1.165, 0), (-.58, .975, .30, 1.09, 1.69, 1), (0, .975, .30, 1.10, 1.755, 1), (1.3, .975, .30, 1.12, 1.745, 1), (1.96, .955, .31, 1.13, 1.67, 1), (2.2, .94, .35, 1.12, 1.22, .1), (2.32, .87, .42, 1.06, 1.13, 0)]
    k = _car(rows, [(-1.12, .10), (.18, 1.0), (1.08, 1.82), (1.96, 2.2)], (-1.42, 1.42), (-.90, .14, 1.04), .84, R=.41, spokes=6, grille=False)
    rbox(k, (0, .80, -2.29), (1.02, .26, .07), "#141617", .04); rbox(k, (0, .50, -2.27), (1.5, .18, .1), "#2a2e30", .05); rbox(k, (0, .43, -2.32), (.8, .08, .05), CHROME, .02, "gloss"); rbox(k, (0, .50, 2.31), (1.56, .2, .1), "#2a2e30", .05); rbox(k, (0, 1.70, 2.08), (1.4, .04, .24), WHITE, .015, "tint")
    if Q < 2: [rbox(k, (0, .74 + i * .06, -2.33), (.96, .02, .015), CHROME, .006, "gloss") for i in range(3)]
    for e in (-1, 1):
        rbox(k, (e * 1.0, .37, 0), (.16, .05, 1.8), "#2a2e30", .02); pipe(k, [(e * .70, 1.73, -.35), (e * .70, 1.81, -.2), (e * .70, 1.82, 1.5), (e * .70, 1.74, 1.7)], .022, CHROME, 6, "gloss")
        for z in (-1.42, 1.42):
            a = [math.pi * i / (10, 6, 3)[Q] for i in range((10, 6, 3)[Q] + 1)]; pipe(k, [(e * .975, .41 + math.sin(t) * .475, z + math.cos(t) * .475) for t in a], .035, "#2a2e30", 6)
    return k
def _pickup():
    rows = [(-2.44, .80, .46, .92, .95, 0), (-2.40, .92, .39, 1.0, 1.06, 0), (-2.16, .965, .34, 1.06, 1.125, 0), (-1.7, .98, .33, 1.09, 1.17, 0), (-1.2, .985, .32, 1.10, 1.195, 0), (-.64, .985, .32, 1.12, 1.72, 1), (-.1, .985, .32, 1.13, 1.785, 1), (.56, .985, .32, 1.14, 1.76, 1), (.74, .985, .32, 1.14, 1.18, .05), (.8, .985, .32, 1.14, 1.15, 0), (2.38, .975, .35, 1.14, 1.15, 0), (2.44, .94, .40, 1.12, 1.13, 0)]
    k = _car(rows, [(-1.2, .0), (.08, .50), (.56, .74)], (-1.52, 1.52), (-.98, .04, .70), .84, R=.42, spokes=6, grille=False)
    rbox(k, (0, .84, -2.45), (1.16, .30, .07), CHROME, .04, "gloss"); rbox(k, (0, .84, -2.475), (1.06, .22, .05), "#141617", .02); rbox(k, (0, .55, -2.45), (1.72, .16, .14), CHROME, .05, "gloss"); rbox(k, (0, .55, 2.45), (1.7, .15, .14), CHROME, .05, "gloss")
    rbox(k, (0, 1.155, 1.60), (1.56, .03, 1.52), "#1b1e20", .008); rbox(k, (0, 1.24, 2.38), (1.86, .2, .07), WHITE, .03, "tint"); rbox(k, (0, 1.24, .84), (1.86, .2, .07), WHITE, .03, "tint")
    for e in (-1, 1): rbox(k, (e * .90, 1.24, 1.61), (.1, .2, 1.56), WHITE, .03, "tint"); rbox(k, (e * .90, 1.35, 1.61), (.11, .03, 1.58), "#2a2e30", .01); rbox(k, (e * 1.0, .39, -.1), (.16, .05, 1.7), "#2a2e30", .02)
    if Q < 2: [rbox(k, (0, 1.175, .98 + i * .16), (1.5, .015, .05), "#33393c", .004) for i in range(9)]; rbox(k, (-.38, 1.33, 1.25), (.62, .32, .5), "#b98a56", .02); rbox(k, (.34, 1.30, 1.42), (.5, .26, .82), "#3a6f8a", .05); pipe(k, [(-.6, 1.24, 2.1), (.1, 1.30, 1.7)], .04, "#c9862f", 7)
    return k
def _taxi():
    k = _sedan(); rbox(k, (0, 1.50, .2), (.62, .17, .2), "#f4f2ea", .05, "lit"); rbox(k, (0, 1.415, .2), (.7, .03, .26), "#15181a", .01)
    if Q < 2: [rbox(k, (0, 1.50, .2 + e * .104), (.36, .08, .006), "#15181a", .002) for e in (-1, 1)]
    for e in (-1, 1):
        for i in range(14 if Q == 0 else 7 if Q == 1 else 0): rbox(k, (e * .897, .60 + .045 * (i % 2), -.76 + i * (1.6 / (14 if Q == 0 else 7))), (.012, .045, .11 if Q == 0 else .2), "#15181a", .002)
    return k
# City lorries short enough for the town streets.
def _boxtruck():
    k = Kit("boxtruck"); _cab(k); _chassis(k, 2.0, (-3.05, .85)); _tail(k, 2.0); rbox(k, (0, 2.24, -.12), (2.36, 2.46, 4.2), "#f1eee3", .05, "gloss"); profile(k, [(-3.7, 2.98), (-2.42, 3.46), (-2.30, 3.46), (-2.30, 2.98)], .96, WHITE, .08)
    for e in (-1, 1):
        rbox(k, (e * 1.185, 1.55, -.12), (.02, .5, 4.18), WHITE, .006, "tint"); rbox(k, (e * 1.18, 1.06, -.12), (.05, .12, 4.22), "#b9bfbf", .02, "gloss"); _mudguard(k, e * .99, .85, .56, .34)
        for z in (-2.2, 1.96): rbox(k, (e * 1.17, 2.24, z), (.06, 2.46, .06), "#b9bfbf", .02, "gloss")
        if Q < 2: rbox(k, (e * .86, .64, -.9), (.46, .46, .9), "#3b4144", .06)
    if Q < 2: [rbox(k, (0, 1.16 + i * .235, 1.985), (2.1, .215, .03), "#d9d6cb", .01, "gloss") for i in range(10)]
    return k
def _tipper():
    k = Kit("tipper"); _cab(k); _chassis(k, 2.0, (-3.05, .85)); _tail(k, 2.0); c = "tint"
    profile(k, [(-2.2, 1.12), (-2.2, 2.5), (-3.3, 3.12), (-3.3, 3.2), (-2.1, 2.62), (-2.0, 2.62), (-2.0, 1.12)], 1.12, WHITE, .02, c); rbox(k, (0, 1.12, -.05), (2.3, .1, 4.1), WHITE, .02, c); rbox(k, (0, 1.78, 2.0), (2.3, 1.2, .08), WHITE, .02, c)
    for e in (-1, 1):
        rbox(k, (e * 1.13, 1.78, -.05), (.07, 1.3, 4.1), WHITE, .02, c); rbox(k, (e * 1.16, 2.44, -.05), (.12, .1, 4.14), WHITE, .03, c); _mudguard(k, e * .99, .85, .56, .34); rbox(k, (e * .86, .64, -.9), (.46, .46, .9), "#3b4144", .06)
        [rbox(k, (e * 1.185, 1.78, -1.7 + i * .82), (.05, 1.26, .09), WHITE, .015, c) for i in range(5)]
    n = (9, 6, 3)[Q]; H = lambda i, j: 2.16 + .42 * math.sin(math.pi * i / n) * math.sin(math.pi * j / n) + (.05 * math.sin(i * 2.3 + j * 3.1) if 0 < i < n and 0 < j < n else 0); P = lambda i, j: (-1.09 + 2.18 * i / n, H(i, j), -1.98 + 3.92 * j / n)
    for i in range(n):
        for j in range(n): k.poly([P(i, j), P(i, j + 1), P(i + 1, j + 1), P(i + 1, j)], mul(rgb("#8a7a63"), .9 + .16 * ((i * 7 + j * 5) % 4) / 3), "soft", (0, -9, 0))
    return k

# ---------------------------------------------------------------- lorries, buses and the fire engine
def _mudguard(k, x, z, r, w, c=TRIM):
    n = (8, 4, 2)[Q]; a = [math.pi * i / n for i in range(n + 1)]
    for p, q in zip(a, a[1:]):
        P = lambda t, e, g: (x + e * w / 2, .5 + math.sin(t) * (r + g), z + math.cos(t) * (r + g)); k.hull([[P(p, -1, .04), P(p, 1, .04), P(q, 1, .04), P(q, -1, .04)], [P(p, -1, 0), P(p, 1, 0), P(q, 1, 0), P(q, -1, 0)]] + [[P(p, e, 0), P(p, e, .04), P(q, e, .04), P(q, e, 0)] for e in (-1, 1)], c, "soft")
def _cab(k, crew=False):
    """Forward-control cab: raked windscreen, rounded corners, deep bumper."""
    b = -1.35 if crew else -2.28; profile(k, [(-4.18, .62), (-4.24, 1.62), (-3.98, 2.86), (-3.72, 3.0), (b, 3.0), (b, .72), (-2.5, .72), (-2.52, 1.02), (-3.62, 1.02), (-3.62, .62)], 1.16, WHITE, .11)
    S = lambda y, o=.012: -4.24 + (y - 1.62) * .26 / 1.24 - o   # the raked face
    def pane_(x0, x1, y0, y1, c, o, mat="glass"): k.poly([(x0, y0, S(y0, o)), (x1, y0, S(y0, o)), (x1, y1, S(y1, o)), (x0, y1, S(y1, o))], c, mat, (0, 2, 0))
    pane_(-1.05, 1.05, 1.72, 2.74, "#15181a", .012, "soft"); pane_(-.99, .99, 1.78, 2.68, GLASSY, .02)
    for e in (-1, 1):
        X = e * 1.172; sd = lambda z0, z1, y0, y1, c, mat, o=0: k.poly([(X + e * o, y0, z0), (X + e * o, y0, z1), (X + e * o, y1, z1), (X + e * o, y1, z0 + (y1 - y0) * .2 * (z0 < -3.6))], c, mat, (0, 2, -3)); sd(-3.98, -2.72, 1.78, 2.68, "#15181a", "soft"); sd(-3.9, -2.8, 1.84, 2.62, GLASSY, "glass", .006)
        if crew: sd(-2.4, -1.55, 1.84, 2.62, GLASSY, "glass", .006)
        rbox(k, (e * .84, .92, -4.27), (.46, .24, .07), "#15181a", .03); rbox(k, (e * .9, .93, -4.31), (.24, .17, .04), LENS, .03, "lit"); rbox(k, (e * .62, .93, -4.31), (.13, .13, .04), "#e8a13a", .03, "gloss"); _mudguard(k, e * 1.02, -3.05, .56, .34)
        if Q < 2: rbox(k, (e * 1.42, 2.25, -4.06), (.2, .5, .1), TRIM, .04); rbox(k, (e * 1.42, 2.25, -4.0), (.15, .42, .01), "#9fb4bd", .003, "glass"); pipe(k, [(e * 1.14, 2.62, -4.0), (e * 1.42, 2.6, -4.08)], .02, TRIM, 6); pipe(k, [(e * 1.14, 1.95, -4.06), (e * 1.42, 1.98, -4.08)], .02, TRIM, 6)
        if Q == 0: rbox(k, (e * 1.18, 1.58, -2.72), (.03, .05, .2), CHROME, .015, "gloss"); [rbox(k, (e * 1.172, 1.9, z), (.008, 1.9, .014), "#101213", .002) for z in (-2.6, -4.02)]; pipe(k, [(e * 1.2, 1.3, -2.56), (e * 1.2, 2.3, -2.56)], .018, CHROME, 6, "gloss"); branch(k, (e * .5 - .28, 1.76, S(1.76, .035)), (e * .5 + .2, 2.2, S(2.2, .035)), .012, "#101213", 4, "soft")
    rbox(k, (0, .6, -4.2), (2.34, .34, .22), TRIM, .06); rbox(k, (0, 1.32, -4.235), (1.5, .4, .04), "#15181a", .03)
    if Q < 2: [rbox(k, (0, 1.2 + i * .12, -4.262), (1.42, .035, .02), CHROME, .008, "gloss") for i in range(3)]; rbox(k, (0, 2.86, -4.12), (2.1, .07, .3), "#1b1f21", .03); rbox(k, (0, .62, -4.325), (.52, .12, .015), "#f4f2ea", .004, "gloss")
def _chassis(k, back, axles):
    for e in (-1, 1): rbox(k, (e * .42, .86, (back - 4) / 2 + .1), (.12, .22, back + 3.6), TRIM, .02)
    for z in axles:
        for e in (-1, 1):
            tyre(k, e * .99, .5, z, .5, .28, "#d9dcda", 6 if z > 0 else 8)
            if z > 0 and Q < 2: lathe(k, (e * .68, .5, z), [(-.13, .32), (-.13, .46), (-.1, .5), (.1, .5), (.13, .46), (.13, .32)], RUBBER, 18)
        if Q < 2: branch(k, (-.9, .5, z), (.9, .5, z), .07, TRIM, 6, "soft")
def _tail(k, back):
    rbox(k, (0, .62, back - .02), (2.2, .14, .12), TRIM, .03)
    for e in (-1, 1):
        rbox(k, (e * .88, .8, back + .02), (.4, .16, .05), REDLENS, .025, "gloss")
        if Q < 2: rbox(k, (e * .66, .8, back + .03), (.1, .13, .05), "#e8a13a", .02, "gloss"); rbox(k, (e * .99, .36, back - .42), (.36, .46, .02), RUBBER, .005)
    if Q < 2: rbox(k, (0, .8, back + .045), (.5, .12, .012), "#f0c94a", .004, "gloss")
def _lorry():
    k = Kit("lorry"); _cab(k); _chassis(k, 4.2, (-3.05, 2.0, 3.12)); _tail(k, 4.2); cream = "#f1eee3"
    rbox(k, (0, 2.32, 1.2), (2.4, 2.62, 6), cream, .05, "gloss"); profile(k, [(-3.75, 2.98), (-2.55, 3.62), (-2.42, 3.62), (-2.42, 2.98)], .98, WHITE, .1)   # wind deflector
    for e in (-1, 1):
        rbox(k, (e * 1.2, 1.09, 1.2), (.05, .16, 6.02), WHITE, .02, "tint"); rbox(k, (e * 1.2, 3.58, 1.2), (.05, .1, 6.02), "#b9bfbf", .02, "gloss")
        for z in (-1.79, 4.19): rbox(k, (e * 1.19, 2.32, z), (.07, 2.62, .07), "#b9bfbf", .025, "gloss")
        _mudguard(k, e * .99, 2.56, .56, .34) if False else [_mudguard(k, e * .99, z, .55, .34) for z in (2.0, 3.12)]
        if Q < 2: lathe(k, (e * .86, .62, -1.2), [(0, 0), (0, .3), (1.1, .3), (1.1, 0)][::1], "#a9b1b3", 16, "z", "gloss") if e > 0 else rbox(k, (e * .86, .64, -.7), (.5, .5, .9), "#3b4144", .06); [rbox(k, (e * 1.12, y, .5), (.04, .1, 1.9), "#aab2b4", .015, "gloss") for y in (.5, .78)]
        if Q == 0: [rbox(k, (e * 1.206, 2.32, -1.2 + i * .8), (.012, 2.35, .02), "#d5d2c7", .004, "gloss") for i in range(7)]; [rbox(k, (e * 1.215, 1.22, -1.4 + i * 1.7), (.012, .05, .1), "#e8a13a", .005, "lit") for i in range(4)]
    if Q < 2:   # rear doors with lock rods
        rbox(k, (0, 2.32, 4.205), (.02, 2.45, .02), "#7f8686", .004)
        for e in (-1, 1): [pipe(k, [(e * u, 1.1, 4.23), (e * u, 3.52, 4.23)], .02, CHROME, 6, "gloss") for u in (.3, .82)]; [rbox(k, (e * 1.1, y, 4.21), (.12, .1, .03), "#8d9596", .01, "gloss") for y in (1.4, 2.3, 3.2)]
    return k
def _tanker():
    k = Kit("tanker"); _cab(k); _chassis(k, 4.2, (-3.05, 2.0, 3.12)); _tail(k, 4.2); lathe(k, (0, 2.2, 1.15), [(-3.15, 0), (-3.12, .55), (-2.95, .95), (-2.7, 1.12), (2.7, 1.12), (2.95, .95), (3.12, .55), (3.15, 0)], "#d8dddd", 30, "z", "gloss")
    for z in (-1.3, .3, 1.9, 3.5): lathe(k, (0, 2.2, z), [(-.05, 1.12), (-.05, 1.16), (.05, 1.16), (.05, 1.12)], WHITE, 30, "z", "tint")
    for e in (-1, 1):
        [_mudguard(k, e * .99, z, .55, .34) for z in (2.0, 3.12)]; rbox(k, (e * .8, 1.2, 1.15), (.2, .16, 5.6), TRIM, .04)
        if Q < 2: branch(k, (e * 1.02, 1.06, -1.6), (e * 1.02, 1.06, 3.9), .09, "#8d9596", 8, "gloss"); pipe(k, [(e * .4, 3.62, -1.5), (e * .4, 3.62, 3.8)], .02, CHROME, 6, "gloss")
    rbox(k, (0, 3.33, 1.15), (.7, .05, 5), "#8d9596", .015)
    if Q < 2: [lathe(k, (0, 3.33, z), [(0, .27), (.14, .27), (.18, .2), (.18, 0)], "#b9c0c0", 16, "y", "gloss") for z in (-.6, 1.2, 2.9)]; [pipe(k, [(x, .9, 4.34), (x, 3.5, 4.34)], .02, CHROME, 6, "gloss") for x in (-.22, .22)]; [pipe(k, [(-.22, 1.1 + i * .32, 4.34), (.22, 1.1 + i * .32, 4.34)], .016, CHROME, 5, "gloss") for i in range(8)]
    return k
def _fire():
    k = Kit("fire"); _cab(k, True); _chassis(k, 4.2, (-3.05, 2.5)); _tail(k, 4.2); rbox(k, (0, 1.95, 1.45), (2.36, 2.05, 5.5), WHITE, .07, "tint"); rbox(k, (0, 1.22, 1.45), (2.38, .16, 5.52), "#f3f1e8", .02, "gloss"); rbox(k, (0, 3.1, -3.3), (1.9, .16, .4), "#20262a", .05); rbox(k, (0, 3.02, 1.5), (2.1, .08, 5.2), "#9aa3a5", .02, "gloss")
    for e in (-1, 1):
        rbox(k, (e * .6, 3.12, -3.3), (.62, .17, .36), "#4a9be0", .07, "lit"); _mudguard(k, e * .99, 2.5, .56, .34); [pipe(k, [(e * .38, 3.32, -1), (e * .38, 3.42, 4.4)], .05, CHROME, 8, "gloss")]
        for i, z in enumerate((-.35, .95, 3.55)):
            w = 1.15; rbox(k, (e * 1.185, 2.12, z), (.03, 1.3, w), "#c3c9ca", .01, "gloss")
            if Q == 0: [rbox(k, (e * 1.205, 1.6 + j * .13, z), (.012, .02, w - .06), "#8d9596", .003) for j in range(9)]
            if Q < 2: rbox(k, (e * 1.21, 1.52, z), (.03, .05, .3), CHROME, .012, "gloss")
    if Q < 2: [pipe(k, [(-.38, 3.33 + i * .008, -.8 + i * .42), (.38, 3.33 + i * .008, -.8 + i * .42)], .025, CHROME, 6, "gloss") for i in range(13)]; lathe(k, (-.9, 3.06, .2), [(0, .2), (.3, .16), (.36, 0)], "#d8b25a", 12, "y", "gloss")
    return k
def _bus():
    """City bus: tinted skirt, white upper body, deep windscreen, two doors on the kerb side."""
    k = Kit("bus"); profile(k, [(-4.78, .34), (-4.86, 1.3), (-4.62, 2.95), (-4.4, 3.08), (4.62, 3.08), (4.8, 2.9), (4.84, .34)], 1.25, "#f1f0e9", .14, "gloss"); profile(k, [(-4.8, .3), (-4.875, 1.28), (4.852, 1.28), (4.852, .3)], 1.262, WHITE, .12)
    S = lambda y, o: -4.86 + (y - 1.3) * .24 / 1.65 - o
    for x, y0, y1, c, o, mat in ((1.12, 1.32, 2.5, GLASSY, .016, "glass"), (.95, 2.58, 2.86, "#15181a", .016, "soft"), (.78, 2.62, 2.82, "#ffb84d", .026, "lit")): k.poly([(-x, y0, S(y0, o)), (x, y0, S(y0, o)), (x, y1, S(y1, o)), (-x, y1, S(y1, o))], c, mat, (0, 2, 0))
    rbox(k, (0, 2.1, 4.845), (2, .95, .03), GLASSY, .01, "glass"); rbox(k, (0, .5, -4.86), (2.42, .3, .16), TRIM, .06); rbox(k, (0, .5, 4.85), (2.42, .3, .14), TRIM, .06)
    for e in (-1, 1):
        rbox(k, (e * 1.256, 2.05, .1), (.02, 1.12, 8.9), "#15181a", .008); n = 7
        for i in range(n): z = -4.0 + i * 1.36; rbox(k, (e * 1.27, 2.05, z), (.014, 1.0, 1.26), GLASSY, .005, "glass")
        for z in (-2.95, 2.85):
            tyre(k, e * 1.1, .48, z, .48, .3, "#d9dcda", 6); r = .56; t = [i * math.pi / 10 for i in range(11)]; k.poly([(e * 1.268, .3, z + r), *[(e * 1.268, .46 + math.sin(a) * r, z + math.cos(a) * r) for a in t], (e * 1.268, .3, z - r)], "#141617", "soft", (0, 1, z))
        rbox(k, (e * .92, .92, -4.86), (.42, .2, .08), LENS, .05, "lit"); rbox(k, (e * 1.05, 1.0, 4.85), (.16, .5, .05), REDLENS, .03, "gloss")
        if Q < 2: rbox(k, (e * 1.46, 2.25, -4.92), (.16, .42, .12), "#15181a", .05); pipe(k, [(e * 1.2, 2.78, -4.7), (e * 1.46, 2.5, -4.92)], .03, "#15181a", 6)
    for z in (-4.1, .08):   # doors
        rbox(k, (-1.272, 1.42, z), (.03, 2.24, 1.1), "#15181a", .01); [rbox(k, (-1.29, 1.45, z + e * .26), (.014, 2.0, .46), "#40545e", .01, "glass") for e in (-1, 1)]
    if Q < 2: rbox(k, (0, 3.14, 1.6), (1.7, .2, 2.4), "#dfe2df", .08, "gloss"); rbox(k, (0, 3.14, -2), (1.4, .16, 1.5), "#dfe2df", .07, "gloss"); rbox(k, (0, .72, -4.95), (.52, .12, .015), "#f4f2ea", .004, "gloss")
    if Q == 0: [branch(k, (e * .55 - .1, 1.36, S(1.36, .04)), (e * .55 + .3, 1.95, S(1.95, .04)), .014, "#101213", 4, "soft") for e in (-1, 1)]; [rbox(k, (0, 3.245, 1.0 + i * .24), (1.4, .02, .05), "#9aa3a5", .004) for i in range(6)]
    return k

# ---------------------------------------------------------------- airport ground equipment
def _seat(k, z, y, w=.5):
    rbox(k, (0, y, z), (w * 2 if w < .4 else w, .12, .46), SEAT, .05); profile(k, [(z + .16, y), (z + .26, y), (z + .36, y + .52), (z + .26, y + .54)], w / 2, SEAT, .035, "soft")
def _tug():
    """Baggage tractor: low bonnet, open driver's place, canopy on slim posts."""
    k = Kit("tug"); profile(k, [(-1.62, .34), (-1.66, .78), (-1.5, .98), (-.42, 1.08), (-.3, 1.02), (-.22, .56), (.62, .56), (.7, .96), (1.5, .96), (1.58, .86), (1.58, .34)], .8, WHITE, .07); k.box((0, .4, 0), (1.3, .24, 2.8), "#17191a", "soft", bottom=True)
    rbox(k, (0, .48, -1.68), (1.66, .22, .12), TRIM, .05); rbox(k, (0, .48, 1.6), (1.6, .2, .1), TRIM, .04); rbox(k, (0, .82, -1.665), (.8, .2, .04), "#15181a", .02)
    for e in (-1, 1):
        rbox(k, (e * .6, .82, -1.67), (.22, .15, .05), LENS, .04, "lit"); rbox(k, (e * .64, .8, 1.585), (.2, .11, .03), REDLENS, .02, "gloss"); tyre(k, e * .74, .36, -1.02, .36, .24, "#e8e6de", 6); tyre(k, e * .74, .38, 1.04, .38, .28, "#e8e6de", 6); _mudguard(k, e * .75, 1.04, .33, .3) if False else None
        for z in (-.36, 1.0): pipe(k, [(e * .7, .95, z), (e * .7, 2.0, z + .03)], .032, TRIM, 8)
        if Q < 2: rbox(k, (e * .71, .6, .2), (.16, .05, .7), "#9aa3a5", .015)
    rbox(k, (0, 2.04, .33), (1.6, .09, 1.72), "#f1f0e9", .04, "gloss"); _seat(k, .42, .82, .56); lathe(k, (0, 2.09, .8), [(0, .09), (.1, .08), (.13, 0)], "#f0a030", 12, "y", "lit")
    if Q < 2: rbox(k, (0, 1.1, -.36), (1.3, .16, .14), "#1b1f21", .04); pipe(k, [(0, 1.0, -.34), (0, 1.22, -.08)], .025, TRIM); ringpipe(k, (0, 1.24, -.06), .19, .02, "#15181a", .95); k.poly([(-.66, 1.12, -.4), (.66, 1.12, -.4), (.66, 1.56, -.36), (-.66, 1.56, -.36)], "#9cc3c4", "glass", (0, 1.3, 1)); pipe(k, [(0, .44, 1.6), (0, .44, 1.86)], .035, CHROME, 6)
    if Q == 0: [rbox(k, (0, 1.045 - i * .0, -.7 - i * .14), (.7, .012, .05), "#15181a", .004) for i in range(4)]; [rbox(k, (0, .76 + i * .06, -1.69), (.74, .02, .015), CHROME, .005, "gloss") for i in range(3)]
    return k
def _case(k, x, y, z, w, h, d, c):
    rbox(k, (x, y + h / 2, z), (w, h, d), c, .055)
    if Q == 0:
        [rbox(k, (x + u * w * .27, y + h / 2, z), (.035, h * .9, d + .014), mul(rgb(c), .8), .01) for u in (-1, 0, 1)]; pipe(k, [(x - .09, y + h, z), (x - .08, y + h + .05, z), (x + .08, y + h + .05, z), (x + .09, y + h, z)], .012, "#1b1f21", 5); [lathe(k, (x + u * w * .36 - .02, y - .01, z + v * d * .3), [(0, .03), (.04, .03)], "#1b1f21", 8) for u in (-1, 1) for v in (-1, 1)]
def _trolley():
    k = Kit("trolley"); rbox(k, (0, .5, 0), (1.56, .1, 2.7), "#7d868a", .03); [rbox(k, (e * .78, .58, 0), (.05, .16, 2.72), WHITE, .02, "tint") for e in (-1, 1)]; [rbox(k, (0, .58, e * 1.35), (1.58, .16, .05), WHITE, .02, "tint") for e in (-1, 1)]
    for a in (-1, 1):
        for b in (-1, 1): tyre(k, a * .64, .24, b * .92, .24, .14, "#c9cfd0", 5); pipe(k, [(a * .74, .55, b * 1.28), (a * .74, 1.98, b * 1.28)], .028, "#8d9698", 7, "gloss")
    profile(k, [(-1.42, 1.97), (-1.42, 2.02), (1.42, 2.02), (1.42, 1.97)], .84, WHITE, .02) if Q == 2 else [k.poly([(e * a, y - (g > 0) * .03, -1.42), (e * b, w - (g > 0) * .03, -1.42), (e * b, w - (g > 0) * .03, 1.42), (e * a, y - (g > 0) * .03, 1.42)], c, m, (e * .4, g, 0)) for a, y, b, w in ((.84, 1.95, .5, 2.06), (.5, 2.06, 0, 2.1)) for e in (-1, 1) for c, m, g in ((WHITE, "tint", -9), ("#9aa3a5", "soft", 19))]
    if Q < 2: pipe(k, [(0, .44, -1.36), (0, .4, -1.98)], .03, TRIM, 6); ringpipe(k, (0, .4, -2.04), .06, .018, TRIM); [pipe(k, [(-.74, y, 1.28), (.74, y, 1.28)], .018, "#8d9698", 6, "gloss") for y in (.95, 1.35, 1.95)]
    cs = ("#8f3b2c", "#2d567d", "#2a2d30", "#4a6345", "#a8874a", "#5d3a5e")
    for i, (x, y, z, w, h, d) in enumerate(((-.38, .57, -.9, .62, .74, .34), (.36, .57, -.92, .66, .5, .4), (-.36, .57, -.36, .68, .56, .42), (.38, .57, -.32, .6, .78, .36), (-.38, .57, .24, .62, .68, .36), (.36, .57, .26, .68, .46, .46), (0, .57, .86, 1.1, .4, .5), (.36, 1.08, -.92, .6, .3, .4), (.36, 1.04, .26, .58, .36, .4), (-.1, .98, .86, .7, .34, .44))): _case(k, x, y, z, w, h, d, cs[(i * 5 + 1) % 6])
    return k
def _pushback():
    """Low aircraft tractor with a glazed cab and a towbar."""
    k = Kit("pushback"); profile(k, [(-2.2, .32), (-2.26, .92), (-2.1, 1.04), (2.1, 1.04), (2.26, .92), (2.2, .32)], 1.12, WHITE, .1); k.box((0, .36, 0), (1.7, .24, 4), "#17191a", "soft", bottom=True)
    profile(k, [(-1.15, 1.0), (-.92, 2.02), (.42, 2.02), (.62, 1.0)], .84, "#f1f0e9", .09, "gloss")
    S = lambda y, o: -1.15 + (y - 1) * .23 / 1.02 - o; T = lambda y, o: .62 - (y - 1) * .2 / 1.02 + o
    for f in (S, T): k.poly([(-.7, 1.16, f(1.16, .012)), (.7, 1.16, f(1.16, .012)), (.7, 1.86, f(1.86, .012)), (-.7, 1.86, f(1.86, .012))], GLASSY, "glass", (0, 1.4, -.25))
    for e in (-1, 1):
        k.poly([(e * .85, 1.16, -.94), (e * .85, 1.16, .48), (e * .85, 1.86, .34), (e * .85, 1.86, -.8)], GLASSY, "glass", (0, 1.4, 0)); rbox(k, (e * .856, 1.5, -.2), (.012, .74, .06), "#f1f0e9", .004, "gloss")
        for z in (-1.4, 1.4): tyre(k, e * 1.02, .44, z, .44, .3, "#e8e6de", 6); r = .5; k.poly([(e * 1.126, .32, z + r), *[(e * 1.126, .44 + math.sin(a) * r, z + math.cos(a) * r) for a in (i * math.pi / 10 for i in range(11))], (e * 1.126, .32, z - r)], "#141617", "soft", (0, .6, z))
        for z, c, m in ((-2.25, LENS, "lit"), (2.25, REDLENS, "gloss")): rbox(k, (e * .82, .78, z), (.3, .14, .05), c, .04, m)
        if Q < 2: pipe(k, [(e * .98, 1.02, .9), (e * .98, 1.3, .9), (e * .98, 1.3, 2.0), (e * .98, 1.02, 2.0)], .025, "#e3bd4a", 6)
    for z in (-2.25, 2.25): rbox(k, (0, .46, z), (2.28, .24, .14), "#e3bd4a", .05); [rbox(k, ((i - 2.5) * .38, .46, z + (.072 if z > 0 else -.072)), (.18, .2, .01), "#1b1f21", .003) for i in range(6)] if Q == 0 else None
    lathe(k, (0, 2.06, -.2), [(0, .1), (.12, .09), (.15, 0)], "#f0a030", 12, "y", "lit"); branch(k, (0, .5, -2.2), (0, .55, -4.6), .06, "#e3bd4a", 8, "gloss")
    if Q < 2: [tyre(k, e * .24, .16, -3.2, .16, .08, "#c9cfd0", 4) for e in (-1, 1)]; rbox(k, (0, .56, -4.66), (.5, .12, .16), "#c9962f", .03)
    return k
def _belt():
    k = Kit("belt"); profile(k, [(-2.0, .4), (-2.0, .84), (.5, .84), (.62, 1.0), (2.1, 1.0), (2.2, .86), (2.2, .4)], .82, WHITE, .07); k.box((0, .4, 0), (1.3, .22, 3.6), "#17191a", "soft", bottom=True); a, b = (1.12, 3.0), (2.5, -3.3)
    P = lambda t, o: (a[1] + (b[1] - a[1]) * t, a[0] + (b[0] - a[0]) * t + o); profile(k, [P(0, 0), P(0, .13), P(1, .13), P(1, 0)], .36, "#202426", .05, "soft")
    for e in (-1, 1):
        profile(k, [P(0, -.06), P(0, .2), P(1, .2), P(1, -.06)], .045, "#e3bd4a", .02, "gloss", x=e * .43)
        for z in (-1.2, 1.4): tyre(k, e * .74, .36, z, .36, .24, "#e8e6de", 6)
        rbox(k, (e * .6, .7, -2.01), (.24, .13, .04), LENS, .03, "lit"); rbox(k, (e * .62, .74, 2.21), (.2, .11, .03), REDLENS, .02, "gloss"); pipe(k, [(e * .4, .84, -1.1), (e * .4, 1.95, -1.3)], .045, CHROME, 7, "gloss")
        if Q < 2: pipe(k, [(e * .46, 1.6, 2.2), (e * .46, 2.35, 2.0), (e * .46, 3.2, -1.6), (e * .46, 2.75, -2.2)], .02, "#e3bd4a", 6)
    if Q == 0: [branch(k, (-.36, P(i / 14, .14)[1], P(i / 14, 0)[0]), (.36, P(i / 14, .14)[1], P(i / 14, 0)[0]), .018, "#3a4043", 5, "soft") for i in range(1, 14)]
    rbox(k, (-.62, 1.08, .9), (.42, .12, .46), SEAT, .04); profile(k, [(1.12, 1.1), (1.2, 1.1), (1.28, 1.62), (1.2, 1.64)], .2, SEAT, .03, "soft", x=-.62)
    if Q < 2: ringpipe(k, (-.62, 1.42, .42), .16, .018, "#15181a", .9); pipe(k, [(-.62, .95, .2), (-.62, 1.4, .42)], .022, TRIM)
    for i, c in enumerate(("#8f3b2c", "#2d567d", "#4a6345")): t = .22 + i * .24; z, y = P(t, .15); _case(k, 0, y, z, .56, .36, .5, c)
    return k
def _stairs():
    k = Kit("stairs"); profile(k, [(-2.0, .4), (-2.1, .78), (-1.96, .98), (1.0, .98), (3.1, .8), (3.1, .4)], .9, "#f1f0e9", .08, "gloss"); rbox(k, (0, .62, .4), (1.83, .14, 4.8), WHITE, .02, "tint"); k.box((0, .4, .5), (1.4, .24, 4.4), "#17191a", "soft", bottom=True)
    for e in (-1, 1):
        for z in (-1.25, 2.3): tyre(k, e * .8, .38, z, .38, .24, "#d9dcda", 6)
        rbox(k, (e * .64, .8, -2.06), (.28, .15, .05), LENS, .04, "lit"); profile(k, [(2.95, .86), (2.95, 1.1), (-1.72, 3.18), (-2.9, 3.18), (-2.9, 2.98), (-1.78, 2.98)], .04, "#dfe3e2", .015, "gloss", x=e * .74)
        pipe(k, [(e * .74, 1.1, 2.9), (e * .74, 2.05, 2.8), (e * .74, 4.1, -1.7), (e * .74, 4.1, -2.86), (e * .74, 3.1, -2.86)], .032, CHROME, 8, "gloss"); k.poly([(e * .74, 1.3, 2.62), (e * .74, 1.95, 2.62), (e * .74, 4.0, -1.7), (e * .74, 3.25, -1.7)], "#a9ccd2", "glass", (0, 2, 0)); pipe(k, [(e * .5, .98, -1.4), (e * .5, 3.0, -2.2)], .06, CHROME, 8, "gloss")
    for i in range(12): z, y = 2.72 - i * .4, 1.02 + i * .18; rbox(k, (0, y, z), (1.42, .05, .42), "#8d9698", .015); rbox(k, (0, y + .028, z + .19), (1.42, .012, .035), "#e3bd4a", .003) if Q == 0 else None
    rbox(k, (0, 3.08, -2.3), (1.5, .1, 1.2), "#8d9698", .02); rbox(k, (0, 3.02, -2.92), (1.6, .3, .1), RUBBER, .04)
    return k
def _seats():
    """Four airport seats on a beam: shaped shells, padded, with arms and polished legs. People face -x."""
    k = Kit("seats"); rbox(k, (0, .36, 0), (.09, .07, 2.5), "#a9b1b3", .02, "gloss")
    for e in (-1, 1): pipe(k, [(0, .34, e * .8), (0, .05, e * .8)], .04, "#b9c0c2", 8, "gloss"); rbox(k, (0, .025, e * .8), (.66, .04, .09), "#b9c0c2", .018, "gloss")
    side = [(-.30, .40), (-.27, .45), (.10, .415), (.20, .46), (.34, .96), (.38, .96), (.27, .42), (.14, .35), (-.26, .385)]; pad = [(-.27, .455), (-.25, .49), (.09, .46), (.17, .49), (.30, .92), (.325, .93), (.215, .46), (.11, .425)]
    for i in range(4):
        z = (i - 1.5) * .62
        for pts, w, c, r, mat in ((side, .27, WHITE, .018, "tint"), (pad, .235, "#5d6a72", .014, "soft")):
            if Q == 2 and mat == "soft": continue
            bm = _bm.new(); a = [bm.verts.new((x, y, z - w)) for x, y in pts]; b = [bm.verts.new((x, y, z + w)) for x, y in pts]; n = len(pts); bm.faces.new(a); bm.faces.new(b[::-1]); [bm.faces.new((a[j], b[j], b[(j + 1) % n], a[(j + 1) % n])) for j in range(n)]; _bm.ops.recalc_face_normals(bm, faces=bm.faces); _bevel(bm, r) if Q == 0 else None; _emit(k, bm, (0, 0, 0), 0, c, mat)
    if Q < 2:
        for i in range(5): z = (i - 2) * .62; rbox(k, (-.03, .66, z), (.36, .035, .05), "#1f2426", .015); pipe(k, [(.08, .4, z), (.06, .65, z)], .016, "#b9c0c2", 6, "gloss")
    return k
def _bench():
    """Park bench: timber slats on curved iron ends. People face -x."""
    k = Kit("bench")
    for x, y in ((-.24, .45), (-.12, .455), (0, .45), (.12, .44)): rbox(k, (x, y, 0), (.1, .035, 1.7), "#a8794c", .012)
    for x, y in ((.235, .58), (.265, .70), (.295, .82)): rbox(k, (x, y, 0), (.03, .095, 1.7), "#a8794c", .012)
    for e in (-1, 1): z = e * .7; pipe(k, [(-.28, 0, z), (-.25, .3, z), (-.26, .42, z), (.17, .41, z), (.24, .52, z), (.32, .88, z)], .026, "#2b3134", 7); pipe(k, [(.17, .41, z), (.2, .2, z), (.3, 0, z)], .026, "#2b3134", 7); pipe(k, [(-.26, .42, z), (-.25, .64, z), (-.1, .67, z), (.27, .66, z)], .02, "#2b3134", 7)
    return k
def _suitcase(): k = Kit("case"); rbox(k, (0, .27, 0), (.72, .5, .32), WHITE, .07, "tint"); [rbox(k, (u * .2, .27, 0), (.04, .46, .335), "#24292b", .012) for u in (-1, 1)]; pipe(k, [(-.1, .52, 0), (-.08, .58, 0), (.08, .58, 0), (.1, .52, 0)], .014, "#1b1f21", 6); return k
def _pallet():
    """A slatted pallet with two layers of taped cartons under stretch wrap."""
    k = Kit("pallet"); wood = "#b08a58"
    for i in range(6): rbox(k, ((i - 2.5) * .22, .14, 0), (.17, .025, 1.2), wood, .006)
    for z in (-.52, 0, .52): rbox(k, (0, .1, z), (1.28, .05, .1), mul(rgb(wood), .85), .008); [rbox(k, (x, .045, z), (.12, .08, .1), mul(rgb(wood), .75), .008) for x in (-.54, 0, .54)]
    for l in range(2):
        for a in (-1, 1):
            for b in (-1, 1): x, y, z = a * .3, .155 + l * .46 + .22, b * .29; rbox(k, (x, y, z), (.575, .44, .555), "#c79f6c" if (l + a + b) % 3 else "#bb925f", .02); rbox(k, (x, y + .002, z), (.06, .445, .562), "#e2cfa6", .003) if Q < 2 else None
    rbox(k, (0, .86, 0), (1.2, .2, 1.16), WHITE, .02, "tint") if Q == 2 else [rbox(k, (0, y, 0), (1.2, .055, 1.165), WHITE, .012, "tint") for y in (.4, .86)]
    return k
def _drum():
    k = Kit("drum"); lathe(k, (0, 0, 0), [(0, 0), (0, .28), (.02, .3), (.28, .3), (.3, .315), (.32, .3), (.58, .3), (.6, .315), (.62, .3), (.86, .3), (.88, .31), (.9, .3), (.88, .28), (.87, 0)], WHITE, 22, "y", "tint")
    if Q < 2: lathe(k, (.17, .87, 0), [(0, .045), (.03, .045), (.03, 0)], CHROME, 10, "y", "gloss")
    return k

# ---------------------------------------------------------------- railway wagons
def container(k, x, y, z, c, l=6, mat="gloss"):
    """Corrugated shipping container with corner posts, castings and barred doors."""
    w, h = 2.38, 2.5; rbox(k, (x, y + h / 2, z), (w - .1, h - .06, l - .1), c, .02, mat); dark = mul(rgb(c), .82)
    for a in (-1, 1):
        for b in (-1, 1): rbox(k, (x + a * (w / 2 - .06), y + h / 2, z + b * (l / 2 - .06)), (.13, h, .13), c, .02, mat)
        for yy in (.06, h - .06): rbox(k, (x + a * (w / 2 - .05), y + yy, z), (.11, .12, l), c, .02, mat); rbox(k, (x, y + yy, z + a * (l / 2 - .05)), (w, .12, .11), c, .02, mat)
    if Q == 2: return
    n = int(l / (.3 if Q == 0 else .6)); s = (l - .3) / n
    for a in (-1, 1):   # pressed ribs with sloping sides
        X, O = x + a * (w / 2 - .05), a * .045
        for i in range(n): z0 = z - l / 2 + .15 + i * s; q = [(z0 + s * .1, 0), (z0 + s * .3, O), (z0 + s * .7, O), (z0 + s * .9, 0)]; [k.poly([(X + o0, y + .12, u0), (X + o1, y + .12, u1), (X + o1, y + h - .12, u1), (X + o0, y + h - .12, u0)], c if j != 0 else dark, mat, (x, y + 1, (u0 + u1) / 2)) for j, ((u0, o0), (u1, o1)) in enumerate(zip(q, q[1:]))]
    if Q == 0:
        for u in (-.82, -.32, .32, .82): pipe(k, [(x + u, y + .12, z + l / 2 + .01), (x + u, y + h - .12, z + l / 2 + .01)], .022, CHROME, 6, "gloss"); rbox(k, (x + u + .08, y + 1.05, z + l / 2 + .02), (.2, .05, .03), CHROME, .01, "gloss")
        rbox(k, (x, y + h / 2, z + l / 2 - .035), (.025, h - .2, .02), "#17191a", .003)
def _container(): k = Kit("container"); container(k, 0, 0, 0, WHITE, 6, "tint"); return k
def bogie(k, z, r=.42, gauge=.72, wheelbase=1.7, frame="#33393c"):
    for q in (-1, 1):
        zz = z + q * wheelbase / 2; branch(k, (-1.0, r + .38, zz), (1.0, r + .38, zz), .07, "#5c6467", 8, "gloss")
        for e in (-1, 1): lathe(k, (e * gauge, r + .38, zz), [(-.06, 0), (-.06, r), (-.02, r + .035), (.0, r), (.07, r), (.07, r * .84), (.03, r * .78), (.03, .14), (.09, .12), (.09, 0)] if e > 0 else [(-.09, 0), (-.09, .12), (-.03, .14), (-.03, r * .78), (-.07, r * .84), (-.07, r), (0, r), (.02, r + .035), (.06, r), (.06, 0)], "#6f787b", 22, mat="gloss"); rbox(k, (e * 1.0, r + .38, zz), (.16, .26, .3), "#23282a", .04)
    for e in (-1, 1):
        profile(k, [(z - wheelbase / 2 - .3, r + .46), (z - wheelbase / 2 + .3, r + .5), (z - .35, r + .24), (z + .35, r + .24), (z + wheelbase / 2 - .3, r + .5), (z + wheelbase / 2 + .3, r + .46), (z + wheelbase / 2 + .3, r + .6), (z - wheelbase / 2 - .3, r + .6)], .05, frame, .025, "soft", x=e * .98)
        if Q == 0: [lathe(k, (e * 1.0, r + .26, z + u), [(i * .05, .075 if i % 2 else .1) for i in range(7)], "#4a5255", 10, "y") for u in (-.18, .18)]
def underframe(k, z, l, c="#3a4043"):
    rbox(k, (0, 1.12, z), (2.3, .2, l), c, .03); rbox(k, (0, 1.0, z), (.5, .34, l - .4), "#2b3033", .03); [bogie(k, z + e * (l / 2 - 1.7)) for e in (-1, 1)]
    for e in (-1, 1):
        rbox(k, (0, 1.02, z + e * (l / 2 + .16)), (.2, .2, .5), "#23282a", .05)
        for x in (-.82, .82): lathe(k, (x, 1.1, z + e * l / 2), [(0, .07), (.3, .07), (.3, .2), (.36, .19), (.37, 0)] if e > 0 else [(-.37, 0), (-.36, .19), (-.3, .2), (-.3, .07), (0, .07)], "#5c6467", 16, "z", "gloss")
        if Q == 0: rbox(k, (e * 1.05, .86, z), (.06, .3, l * .32), "#2b3033", .02); [pipe(k, [(e * 1.14, .5, z + u * (l / 2 - .2) - .18), (e * 1.14, .5, z + u * (l / 2 - .2) + .18)], .02, CHROME, 6, "gloss") for u in (-1, 1)]; [pipe(k, [(e * 1.14, 1.1, z + u * (l / 2 - .2) + v * .18), (e * 1.14, .5, z + u * (l / 2 - .2) + v * .18)], .02, CHROME, 6, "gloss") for u in (-1, 1) for v in (-1, 1)]

# ---------------------------------------------------------------- boats: bow towards -z, the water at y = 0
TEAK, GEL, NAVYB = "#b98a56", "#f3f2ec", "#22384a"
def _hull(k, L, W, free, draft, sheer, colour, boot, transom=.82, flare=.1, stem=.9, deck=TEAK, cockpit=None, well=.55, mat="tint"):
    """Lofted hull with a raked stem, a chine, boot stripe, rubbing strake and laid deck. cockpit = (z0, z1) is let into the deck."""
    n = (30, 14, 7)[Q]; rows = []
    for i in range(n + 1):
        t = i / n; z = -L / 2 + L * t; w = W / 2 * min(1, math.sin(min(1, t / .55) * math.pi / 2) ** .72) * (1 - (1 - transom) * max(0, (t - .6) / .4) ** 2) if t > 0 else .015
        top = free + sheer * (1 - min(1, t / .75)) ** 1.8; keel = -draft * min(1, (t / .22)) ** .6 if t < .22 else -draft * (1 - .45 * max(0, (t - .6) / .4)); lean = -stem * (1 - min(1, t / .3)) ** 2
        rows.append([(0, keel, z), (w * (.72 - .1 * (1 - t)), keel * .42, z + lean * .35), (w * .9, .02, z + lean * .5), (w * .93, .11, z + lean * .55), (w * (.97 + flare * .2), top * .62, z + lean * .8), (w * (1 + flare * .3), top, z + lean)])
    bands = ((NAVYB if boot is None else boot, "gloss"), (NAVYB if boot is None else boot, "gloss"), (GEL, "gloss"), (colour, mat), (colour, mat))
    for a, b in zip(rows, rows[1:]):
        for j, (c, m) in enumerate(bands):
            for e in (-1, 1):
                p = [(e * q[0], q[1], q[2]) for q in (a[j], b[j], b[j + 1], a[j + 1])]; p = [q for i_, q in enumerate(p) if all((Vector(q) - Vector(o)).length > 1e-4 for o in p[:i_])]
                if len(p) > 2: k.poly(p if e < 0 else p[::-1], c, m)
    end = rows[-1]
    for j in range(5): k.poly([(-end[j][0], end[j][1], end[j][2]), (end[j][0], end[j][1], end[j][2]), (end[j + 1][0], end[j + 1][1], end[j + 1][2]), (-end[j + 1][0], end[j + 1][1], end[j + 1][2])][(1 if j == 0 else 0):], bands[j][0], bands[j][1], (0, .1, 0))
    rim = [(q[5][0], q[5][1], q[5][2]) for q in rows]; low = .06
    for a, b in zip(rim, rim[1:]):
        m = (a[2] + b[2]) / 2; hole = cockpit and cockpit[0] <= m <= cockpit[1]; ia, ib = max(.01, a[0] - .05), max(.01, b[0] - .05)
        for e in (-1, 1):
            if hole:
                s_ = .2; k.poly([(e * ia, a[1] - low, a[2]), (e * ib, b[1] - low, b[2]), (e * (ib - s_), b[1] - low, b[2]), (e * (ia - s_), a[1] - low, a[2])][::e], deck, "deck"); k.poly([(e * (ia - s_), a[1] - low, a[2]), (e * (ib - s_), b[1] - low, b[2]), (e * (ib - s_ - .03), free - well, b[2]), (e * (ia - s_ - .03), free - well, a[2])][::e], GEL, "gloss")
            else: k.poly([(e * ia, a[1] - low, a[2]), (e * ib, b[1] - low, b[2]), (0, b[1] - low + .03, b[2]), (0, a[1] - low + .03, a[2])][::e], deck, "deck")
        if hole: k.poly([(-(ia - .2), free - well, a[2]), (-(ib - .2), free - well, b[2]), (ib - .2, free - well, b[2]), (ia - .2, free - well, a[2])], deck, "deck", (0, -9, m))
    if cockpit:
        for z, e in ((cockpit[0], 1), (cockpit[1], -1)):
            q = min(rim, key=lambda p: abs(p[2] - z)); k.poly([(-(q[0] - .25), free - well, q[2]), (q[0] - .25, free - well, q[2]), (q[0] - .25, q[1] - low, q[2]), (-(q[0] - .25), q[1] - low, q[2])], GEL, "gloss", (0, 0, q[2] - e))
    for e in (-1, 1): pipe(k, [(e * p[0], p[1] - .01, p[2]) for p in rim[::1 if Q == 0 else 2]] + ([(e * rim[-1][0], rim[-1][1] - .01, rim[-1][2])] if Q else []), .035, "#e9e7df", 8, "gloss")
    pipe(k, [(-rim[-1][0], rim[-1][1] - .01, rim[-1][2]), (rim[-1][0], rim[-1][1] - .01, rim[-1][2])], .035, "#e9e7df", 8, "gloss"); return rim
def _rail(k, rim, z0, z1, h=.55, inset=.1):
    if Q == 2: return
    pts = [(p[0] - inset, p[1], p[2]) for p in rim if z0 <= p[2] <= z1]; pts = pts[::2] + ([pts[-1]] if len(pts) % 2 == 0 else [])
    for e in (-1, 1):
        for g in ((h, .016), (h * .5, .009)): pipe(k, [(e * max(0, p[0]), p[1] + g[0], p[2]) for p in pts], g[1], CHROME, 8, "gloss")
        [pipe(k, [(e * max(0, p[0]), p[1] - .05, p[2]), (e * max(0, p[0]), p[1] + h, p[2])], .013, CHROME, 6, "gloss") for p in pts]
def _house(k, z0, z1, w0, w1, y0, h, rake=.35, back=.08, roof=GEL, band=(.42, .86), over=.14, posts=4):
    """Cabin with rounded corners, a raked front and one dark band of windows all round."""
    P = lambda t, e, z, w: (e * w * (1 - .1 * t), y0 + h * t, z); zf = lambda t: z0 + rake * h * t; zb = lambda t: z1 - back * h * t
    def ring(t):
        c = .16; a, b, f, g = w0 * (1 - .1 * t), w1 * (1 - .1 * t), zf(t), zb(t); y = y0 + h * t; return [(-a + c, y, f), (a - c, y, f), (a, y, f + c), (b, y, g - c), (b - c, y, g), (-b + c, y, g), (-b, y, g - c), (-a, y, f + c)]
    for t0, t1, c, m in ((0, band[0], GEL, "gloss"), (band[0], band[1], GLASSY, "glass"), (band[1], 1, GEL, "gloss")):
        a, b = ring(t0), ring(t1)
        for i in range(8): j = (i + 1) % 8; k.poly([a[i], a[j], b[j], b[i]], c, m, (0, y0 + h / 2, (z0 + z1) / 2))
    if Q < 2:
        a, b = ring(band[0]), ring(band[1])
        for i in range(8): pipe(k, [a[i], b[i]], .022, GEL, 6, "gloss")
        for i in (0, 2, 4, 6):
            j = (i + 1) % 8
            for s in range(1, posts if i in (2, 6) else 2): t = s / (posts if i in (2, 6) else 2); pipe(k, [Vector(a[i]).lerp(Vector(a[j]), t), Vector(b[i]).lerp(Vector(b[j]), t)], .018, GEL, 6, "gloss")
    top = [(x * (1 + over / w0), y, z + (over * (1 if z > (z0 + z1) / 2 else -1))) for x, y, z in ring(1)]; hi = [(x * .96, y + .07, z * 1.0) for x, y, z in top]
    k.poly(hi, roof, "gloss", (0, 0, z0)); k.poly(top, roof, "gloss", (0, 99, z0)); [k.poly([top[i], top[(i + 1) % 8], hi[(i + 1) % 8], hi[i]], roof, "gloss", (0, y0 + h, (z0 + z1) / 2)) for i in range(8)]; return y0 + h + .07
def _helm(k, x, y, z):
    rbox(k, (x, y + .45, z), (.62, .9, .4), GEL, .08, "gloss"); rbox(k, (x, y + .93, z + .02), (.56, .05, .34), "#20262a", .02)
    if Q < 2: ringpipe(k, (x, y + .86, z + .3), .18, .016, "#20262a", 1.25); [lathe(k, (x + u * .15, y + .955, z - .02), [(0, .05), (.012, .05), (.014, 0)], CHROME, 12, "y", "gloss") for u in (-1, 0, 1)]
def _bench_(k, x, y, z, w, d, c="#ece4d2", back=1):
    rbox(k, (x, y + .2, z), (w, .4, d), GEL, .05, "gloss"); rbox(k, (x, y + .45, z), (w * .97, .12, d * .95), c, .05)
    if back: rbox(k, (x, y + .72, z + back * d * .46), (w * .97, .46, .12), c, .05)
def _outboard(k, x, y, z):
    rbox(k, (x, y + .55, z + .28), (.4, .5, .62), "#23282b", .13, "gloss"); rbox(k, (x, y + .3, z + .26), (.34, .08, .54), "#c4cacc", .03, "gloss"); rbox(k, (x, y - .2, z + .26), (.14, .9, .26), "#23282b", .05, "gloss"); rbox(k, (x, y - .62, z + .34), (.34, .03, .4), "#23282b", .012); rbox(k, (x, y + .25, z + .02), (.26, .5, .16), TRIM, .04)
def _ring_buoy(k, x, y, z, turn=0):
    c, s = math.cos(turn), math.sin(turn); n = 16
    for i in range(n if Q < 2 else 0): a, b = i * math.tau / n, (i + 1) * math.tau / n; P = lambda t: (x + math.cos(t) * .27 * c, y + math.sin(t) * .27, z + math.cos(t) * .27 * s); branch(k, P(a), P(b), .06, "#e4572e" if i % 4 else "#f4f2ea", 8, "soft")
def _fender(k, x, y, z): lathe(k, (x, y - .32, z), [(0, 0), (.04, .07), (.1, .1), (.42, .1), (.5, .06), (.54, 0)], "#e9e7df", 12, "y"); pipe(k, [(x, y + .2, z), (x, y + .42, z)], .008, "#e9e7df", 4)
def _motorboat():
    k = Kit("motorboat"); rim = _hull(k, 6.6, 2.3, .78, .42, .28, WHITE, None, .9, .2, .8, GEL, (-1.0, 2.75), .52); y = .26
    # wrap-round windscreen
    pts = [(-.92, .8, .1), (-.86, .86, -.75), (-.5, .9, -1.16), (.5, .9, -1.16), (.86, .86, -.75), (.92, .8, .1)]; up = [(p[0] * .9, p[1] + (.44 if 0 < i < 5 else .1), p[2] + .3) for i, p in enumerate(pts)]
    for i in range(5): k.poly([pts[i], pts[i + 1], up[i + 1], up[i]], "#7fa3ad", "glass", (0, .9, 1))
    pipe(k, up, .02, CHROME, 8, "gloss"); pipe(k, pts, .018, "#20262a", 6); _helm(k, .5, y - .1, -.75); rbox(k, (-.5, y + .2, -.75), (.62, .7, .4), GEL, .1, "gloss")
    for x in (-.5, .5): _bench_(k, x, y, .35, .56, .52)
    _bench_(k, 0, y, 2.35, 1.7, .56); _outboard(k, 0, .42, 3.3); _rail(k, rim, -3.3, -1.4, .34, .12)
    if Q < 2:
        for e in (-1, 1): [rbox(k, (e * .55, .83 if z > 0 else 1.0, z), (.18, .05, .05), CHROME, .02, "gloss") for z in (2.95, -2.5)]; _fender(k, e * 1.2, .62, .9)
        rbox(k, (0, 1.03, -2.9), (.14, .06, .1), LENS, .02, "lit"); pipe(k, [(.8, .7, 3.05), (.8, 1.6, 3.05)], .013, CHROME, 6, "gloss"); lathe(k, (.8, 1.6, 3.05), [(0, .04), (.07, .04), (.09, 0)], LENS, 10, "y", "lit")
    return k
def _fishing():
    k = Kit("fishing"); rim = _hull(k, 10, 3.3, 1.05, .75, .75, WHITE, "#7c2f26", .86, .16, 1.1, "#a98256", (.9, 4.55), .55); top = _house(k, -2.2, .55, .95, 1.05, .98, 2.05, .16, .04, "#e6e2d6", (.5, .86), .16, 3); y = .5
    lathe(k, (.62, top - .05, -.1), [(0, .12), (.7, .12), (.74, .16), (.9, .16), (.9, .1)], "#2b3033", 14, "y"); pipe(k, [(0, top, -.6), (0, top + 2.3, -.6)], .045, "#d9d4c4", 8, "gloss"); pipe(k, [(-.6, top + 1.4, -.6), (.6, top + 1.4, -.6)], .025, "#d9d4c4", 8, "gloss")
    for e in (-1, 1):   # gallows, derrick and net drum aft
        pipe(k, [(e * 1.2, .95, 4.1), (e * 1.1, 3.0, 4.1), (0, 3.15, 4.1)], .055, "#e0a63a", 10, "gloss"); _ring_buoy(k, e * 1.12, 1.75, -.7, math.pi / 2); pipe(k, [(0, top + 2.2, -.6), (e * 1.1, 3.0, 4.1)], .011, "#20262a", 5)
    lathe(k, (-.8, y + .55, 3.5), [(0, .42), (.05, .42), (.05, .3), (1.55, .3), (1.55, .42), (1.6, .42)], "#3f7f6a", 20, "x"); [rbox(k, (x, y + .27, 3.5), (.08, .55, .3), "#8d9698", .02, "gloss") for x in (-.85, .85)]
    for i, (x, z, c) in enumerate(((-.8, 1.5, "#2f6f9a"), (-.8, 2.1, "#d9792f"), (.85, 1.5, "#d9792f"), (.85, 2.15, "#2f6f9a"), (-.8, 1.8, "#e8e6de"))): h = .3 if i < 4 else .62; rbox(k, (x, y + h - .13, z), (.72, .26, .5), c, .03)
    _rail(k, rim, -4.9, -2.2, .5); rbox(k, (0, 1.75, -4.2), (.4, .22, .4), TRIM, .06); rbox(k, (0, top + .12, -1.6), (.5, .16, .2), LENS, .05, "lit"); lathe(k, (0, top + 2.3, -.6), [(0, .06), (.1, .06), (.13, 0)], LENS, 10, "y", "lit")
    if Q < 2: rbox(k, (0, top + 1.0, -.6), (.95, .08, .14), GEL, .03, "gloss"); [_fender(k, e * 1.72, .8, z) for e in (-1, 1) for z in (-.8, 1.2, 3)]; rbox(k, (0, 1.95, .58), (.62, 1.5, .03), "#8a5a3a", .02)
    return k
def _yacht():
    k = Kit("yacht"); rim = _hull(k, 15, 4.2, 1.5, .85, .55, WHITE, None, .88, .2, 1.5, TEAK, (4.0, 7.0), .55); top = _house(k, -2.9, 3.9, 1.35, 1.7, 1.45, 1.75, .85, .1, GEL, (.3, .8), .2, 6)
    # flybridge with its own screen, seats and radar arch
    f = [(-1.2, top, -.6), (-.7, top, -1.05), (.7, top, -1.05), (1.2, top, -.6)]; g = [(p[0] * .95, top + .55, p[2] + .28) for p in f]
    for i in range(3): k.poly([f[i], f[i + 1], g[i + 1], g[i]], "#3a4f58", "glass", (0, top, 2))
    for e in (-1, 1):
        rbox(k, (e * 1.36, top + .22, 1.5), (.08, .45, 4.1), GEL, .03, "gloss"); profile(k, [(3.0, top), (3.6, top), (3.2, top + 1.35), (2.85, top + 1.35)], .06, GEL, .03, "gloss", x=e * 1.25)
        [(lathe(k, (e * 2.09, .98, z), [(-.09, .2), (.02, .2), (.02, .15)][::1], CHROME, 18, "x", "gloss"), lathe(k, (e * 2.095, .98, z), [(0, .155), (0, 0)] if e > 0 else [(0, 0), (0, .155)], GLASSY, 18, "x", "glass")) for z in (-.9, .4, 1.7, 3.0)] if Q < 2 else None; [_fender(k, e * 2.16, 1.1, z) for z in (-1.5, 1.5, 4.5)] if Q < 2 else None
    rbox(k, (0, top + 1.42, 3.05), (2.7, .14, .5), GEL, .05, "gloss"); lathe(k, (0, top + 1.5, 3.05), [(0, .3), (.12, .34), (.26, .22), (.3, 0)], GEL, 18, "y", "gloss"); _helm(k, .5, top - .1, -.4); _bench_(k, .5, top, .55, .8, .5); _bench_(k, 0, top, 2.4, 2.2, .55); _bench_(k, 0, .95, 6.55, 2.6, .6)
    rbox(k, (0, .28, 7.75), (3.3, .1, .95), TEAK, .03, "deck"); rbox(k, (0, 1.52 + .3, -4.6), (1.5, .16, 1.9), "#ece4d2", .07); _rail(k, rim, -7.4, 3.5, .62, .12)
    if Q < 2: pipe(k, [(.9, top + 1.4, 3.05), (1.0, top + 3.4, 3.3)], .012, GEL, 5, "gloss"); rbox(k, (0, 2.12, -6.7), (.16, .1, .5), CHROME, .03, "gloss"); [rbox(k, (e * .8, top + .06, -1.5), (.26, .08, .1), LENS, .03, "lit") for e in (-1, 1)]; pipe(k, [(0, 1.5, 7.3), (0, 2.6, 7.6)], .015, CHROME, 6, "gloss"); k.poly([(0, 2.1, 7.45), (0, 2.6, 7.6), (.08, 2.55, 8.2), (.08, 2.05, 8.1)], "#24507a", "soft"); k.poly([(0, 2.1, 7.45), (0, 2.6, 7.6), (.08, 2.55, 8.2), (.08, 2.05, 8.1)][::-1], "#24507a", "soft")
    return k
def _sailboat():
    k = Kit("sail"); rim = _hull(k, 10.4, 3.2, 1.0, .7, .3, WHITE, "#8e2f2f", .72, .1, 1.3, TEAK, (1.9, 4.6), .5); top = _house(k, -2.6, 1.8, .7, 1.05, .93, .62, 1.1, .1, GEL, (.35, .75), .02, 4); mast, head = -1.15, 13.6
    pipe(k, [(0, .9, mast), (0, head, mast)], .075, "#d5dadb", 12, "gloss"); pipe(k, [(0, 2.35, mast), (0, 2.25, 3.5)], .06, "#d5dadb", 10, "gloss"); pipe(k, [(0, 1.05, -5.9), (0, head - .5, mast)], .03, CHROME, 5, "gloss"); pipe(k, [(0, 1.0, 5.1), (0, head, mast)], .01, CHROME, 4, "gloss")
    for e in (-1, 1): pipe(k, [(e * 1.45, 1.0, mast + .3), (e * .7, 7, mast), (0, head - .6, mast)], .01, CHROME, 4, "gloss"); pipe(k, [(0, 7, mast), (e * .7, 7, mast)], .025, "#d5dadb", 6, "gloss"); _bench_(k, e * .92, .52, 3.2, .5, 2.4, back=0)
    def sail(luff, foot, peak, belly, side=1):
        n = (12, 6, 3)[Q]; m = n // 2 + 1
        def P(i, j):
            t, s = i / n, j / m; a = Vector(luff[0]).lerp(Vector(luff[1]), t); b = Vector(foot).lerp(Vector(peak), t); b.z += .55 * math.sin(math.pi * t) * (1 if side else 0); p = a.lerp(b, s); p.x += belly * math.sin(math.pi * s ** .8) * (1 - t * .6) * math.sin(math.pi * min(1, t * .9 + .12)); return p
        for i in range(n):
            for j in range(m):
                q = [P(i, j), P(i, j + 1), P(i + 1, j + 1), P(i + 1, j)]; c = "#f5f2e8" if i % 3 else "#e9e5d8"
                for w in (q, q[::-1]): k.poly(w, c, "soft")
    sail(((0, 2.45, mast + .1), (0, head - .3, mast + .1)), (0, 2.4, 3.3), (0, head - .3, mast + .25), .55); sail(((0, 1.35, -5.6), (0, head - 1.6, mast - .35)), (.75, 1.75, mast - .1), (0, head - 1.6, mast - .3), .6, 0)
    ringpipe(k, (0, 1.25, 4.15), .42, .018, CHROME, 1.35, 20); rbox(k, (0, .82, 4.0), (.16, .7, .16), GEL, .04, "gloss"); _rail(k, rim, -5.2, 4.9, .55, .08)
    if Q < 2: [lathe(k, (e * 1.15, .98, z), [(0, .1), (.05, .07), (.12, .07), (.16, .1), (.17, 0)], CHROME, 12, "y", "gloss") for e in (-1, 1) for z in (2.2, 3.4)]; [_fender(k, e * 1.6, .75, z) for e in (-1, 1) for z in (-.5, 1.6)]; lathe(k, (0, head, mast), [(0, .05), (.08, .05), (.1, 0)], LENS, 8, "y", "lit"); _ring_buoy(k, .9, 1.35, 5.0)
    return k
def _rowboat():
    """Clinker-built rowing boat with thwarts, ribs and a pair of oars."""
    k = Kit("row"); _hull(k, 4.4, 1.5, .48, .2, .3, WHITE, "#6d4a2e", .72, .22, .35, "#a87848", (-1.5, 2.0), .42)
    for z in (-1.0, .25, 1.45): rbox(k, (0, .36, z), (1.25 if z > -.9 else 1.0, .05, .28), "#b98a56", .015, "deck")
    for e in (-1, 1):
        if Q < 2: [pipe(k, [(e * .62, .46, z), (e * .5, .1, z)], .018, "#8a6238", 6) for z in (-.7, -.2, .3, .8, 1.3)]; pipe(k, [(e * .72, .5, .55), (e * .72, .62, .55)], .015, CHROME, 6, "gloss")
        pipe(k, [(e * .42, .46, -1.35), (e * .3, .44, 1.5)], .024, "#c79a62", 8); rbox(k, (e * .285, .44, 1.75), (.14, .02, .55), "#c79a62", .008)
    return k
PROPS = {"Motorboat": _motorboat, "FishingBoat": _fishing, "Yacht": _yacht, "Sailboat": _sailboat, "Rowboat": _rowboat, "CarSedan": _sedan, "CarHatch": _hatch, "CarVan": _van, "CarSport": _sport, "CarCoupe": _coupe, "CarLuxury": _luxury, "CarSuv": _suv, "CarPickup": _pickup, "CarTaxi": _taxi, "BoxTruck": _boxtruck, "Tipper": _tipper, "Lorry": _lorry, "Tanker": _tanker, "FireEngine": _fire, "Bus": _bus, "BaggageTug": _tug, "BaggageTrolley": _trolley, "Pushback": _pushback, "BeltLoader": _belt, "AircraftStairs": _stairs, "SeatRow": _seats, "ParkBench": _bench, "Pallet": _pallet, "Drum": _drum, "Suitcase": _suitcase, "Container": _container}
_built = {}
def shape(name, detail=1):
    """Finished geometry of a prop at one detail level."""
    global Q
    if (name, detail) not in _built:
        Q = detail
        try: _built[name, detail] = PROPS[name]()
        finally: Q = 0
    return _built[name, detail]
def prop(name, tint="#f1f0e9"): k = Kit(name); k.ref = (name, tint); return k
def bake(name, tint, detail=1):
    """The same prop as ordinary geometry, for giant roof signs, wagons and previews."""
    k = Kit(name); c = rgb(tint)
    for mat, (v, f, col, uv) in shape(name, detail).parts.items():
        V, F, C, U = k.parts.setdefault("gloss" if mat == "tint" else mat, ([], [], [], [])); n = len(V); V += v; F += [tuple(n + i for i in q) for q in f]; U += uv; C += [tuple(a * b / w for a, b, w in zip(q, c, rgb(WHITE))) for q in col] if mat == "tint" else col
    return k
def minicar(colour, van=False, style=None): return prop("CarVan" if van else style or ("CarSedan", "CarHatch")[sum(colour.encode()) % 2], colour)
def lorry(cab, box_=None, word=None, tanker=False):
    k = prop("Tanker" if tanker else "Lorry", cab)
    if word and not tanker:
        for q in "LR": lettering(Side(k, 0, 1.2, 2.44, 6, q), word, 2.45, .02, .72, "#33393c")
    return k
