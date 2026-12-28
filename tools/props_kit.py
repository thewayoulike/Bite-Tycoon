# Rounded, detailed vehicles and furniture shared by the factories, airport and railway.
# Run inside build-factories.py, which supplies Kit, Side, lettering, branch, mul and rgb.
# A prop is a small Kit with .ref = (model, tint): put() stores its place, and the city shows one shared copy there.
# "tint" is the paint each copy brings, "gloss" is lacquer with its own colour, "soft" is cloth, rubber and plastic.
import bmesh as _bm
Q = 0                      # detail being built: 0 close, 1 street, 2 far away
RUBBER, TRIM, SEAT, CHROME, LENS, REDLENS, GLASSY = "#1d1f20", "#2b3033", "#3a4146", "#c4cacc", "#fff4d8", "#c8281f", "#26343c"
SMOOTH_ANGLE = math.radians(47)

def _smooth_objects(self, suffix="", smooth=()):
    """Joins neighbouring faces so curves shade as curves, while real corners stay crisp."""
    made = _flat_objects(self, suffix, smooth)
    for o in made:
        b = _bm.new(); b.from_mesh(o.data); _bm.ops.remove_doubles(b, verts=b.verts, dist=.0004); b.to_mesh(o.data); b.free()
        o.data.shade_smooth(); o.data.set_sharp_from_angle(angle=SMOOTH_ANGLE)
        if getattr(self, "weighted", False):
            w = o.modifiers.new("w", "WEIGHTED_NORMAL"); w.keep_sharp = True; w.weight = 100
            bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data = me
    return made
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
    _bevel(bm, min(r, min(size) * .48)); _emit(k, bm, at, turn, colour, mat)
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
    lathe(k, (x, y, z), [(-h, rim), (-h, r * .9), (-h * .72, r), (h * .72, r), (h, r * .9), (h, rim)], RUBBER, 26)
    if Q == 2: lathe(k, (x, y, z), [(h + .004, rim), (h + .004, 0)] if e > 0 else [(-h - .004, 0), (-h - .004, rim)], hub, 20, mat="gloss"); return
    face = lambda pr, c, m="gloss": lathe(k, (x, y, z), pr if e > 0 else [(-s, q) for s, q in reversed(pr)], c, 22, mat=m)
    face([(h, rim), (h * 1.03, rim * .97), (h * .55, rim * .86), (h * .5, 0)], "#4a5053"); face([(h * .5, rim * .3), (h * .95, rim * .24), (h, 0)], hub)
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
def _car(rows, glassrows, wheels, doors, roof_, van=False):
    """rows: z, half width, underside, belt, top, cabin 0-1. The skin is one continuous surface, with glass set flush."""
    k = Kit("car"); R = .33; arch = R + .055; zs = {r[0] for r in rows}
    for c in wheels: zs |= {round(c + math.sin(a) * arch, 4) for a in (i * math.pi / (2 * (6, 3, 2)[Q]) for i in range(-(6, 3, 2)[Q], (6, 3, 2)[Q] + 1))} | {c - arch - .002, c + arch + .002}
    if Q == 0: zs |= {q for d in doors for q in (d, d + .014)} | {a[0] + (b[0] - a[0]) * i / 4 for a, b in zip(rows, rows[1:]) if b[0] - a[0] > .3 for i in (1, 2, 3)}
    zs |= {q for g in glassrows for q in g}; zs = sorted(zs); zs = [z for i, z in enumerate(zs) if i == 0 or z - zs[i - 1] > .0008]; rings = []
    for z in zs:
        w, yb, belt, top, c = _at(rows, z)
        for q in wheels:
            if abs(z - q) <= arch: yb = max(yb, R + math.sqrt(max(0, arch * arch - (z - q) ** 2)))
        h = belt - yb; L = lambda a, b: a + (b - a) * c; rh = w * roof_
        rings.append([(w - .34, yb), (w - .05, yb), (w - .005, yb + h * .16), (w + .008, yb + h * .5), (w - .004, belt - min(.09, h * .3)), (w - .045, belt), (L(w - .13, w - .08), L(belt + (top - belt) * .5, belt + .022)), (L(w * .66, rh), L(top - .012, top - .075)), (L(w * .42, rh - .11), L(top - .002, top - .012)), (0, top)])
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
                if (Vector(p[2]) - Vector(p[0])).cross(Vector(p[3]) - Vector(p[1])).length > 1e-7: k.poly(p if e > 0 else p[::-1], col, mat)
    for rg, z, e in ((rings[0], zs[0], -1), (rings[-1], zs[-1], 1)):
        for a, b, col, mat in ((0, 3, TRIM, "soft"), (3, N - 1, WHITE, "tint")):
            for j in range(a, b): p = [(rg[j][0], rg[j][1], z), (rg[j + 1][0], rg[j + 1][1], z), (-rg[j + 1][0], rg[j + 1][1], z), (-rg[j][0], rg[j][1], z)]; k.poly(p if e < 0 else p[::-1], col, mat) if (Vector(p[0]) - Vector(p[1])).length > 1e-5 else None
    F, B = zs[0], zs[-1]; yb, belt, top = _at(rows, F)[1:4]; W = max(r[1] for r in rows)
    k.box((0, .33, (F + B) / 2), (1.1, .26, B - F - .5), "#17191a", "soft", bottom=True)
    for z in wheels: [tyre(k, e * (W - .13), R, z, R, .21) for e in (-1, 1)]
    if Q < 2:
        rbox(k, (0, yb + .17, F - .005), (.95, .16, .05), "#141617", .02); rbox(k, (0, yb + .055, F + .0), (1.16, .05, .06), CHROME if not van else TRIM, .02, "gloss"); rbox(k, (0, yb + .1, B + .005), (1.3, .14, .06), TRIM, .03)
        for z, y, c in ((F - .035, yb + .17, "#f4f2ea"), (B + .02, _at(rows, B)[1] + .33, "#f0c94a")): rbox(k, (0, y, z), (.46, .11, .015), c, .005, "gloss")
        for e in (-1, 1):   # mirrors
            zc = min(z for z, *_ in rows if _at(rows, z)[4] > .3) if False else doors[0] + .14; w, _, bl, _, _ = _at(rows, zc); rbox(k, (e * (w + .1), bl + .1, zc), (.17, .12, .09), WHITE, .035, "tint"); rbox(k, (e * (w + .1), bl + .1, zc + .048), (.13, .085, .006), "#9fb4bd", .002, "glass"); rbox(k, (e * (w + .0), bl + .05, zc), (.1, .035, .05), TRIM, .012)
    if Q == 0:
        for i in range(3): rbox(k, (0, yb + .125 + i * .045, F - .032), (.9, .012, .012), CHROME, .004, "gloss") if i != 1 else None
        for e in (-1, 1):
            for d, d2 in zip(doors, doors[1:]): w, _, bl, _, _ = _at(rows, d2 - .16); rbox(k, (e * (w + .004), bl - .13, d2 - .17), (.03, .03, .16), CHROME, .012, "gloss")
            rbox(k, (e * .5, _at(rows, B)[1] + .02, B - .03), (.09, .05, .1), CHROME, .02, "gloss"); w, y, *_ = _at(rows, 0); rbox(k, (e * (w - .02), y + .02, 0), (.05, .06, wheels[1] - wheels[0] - 2 * arch - .06), TRIM, .02)
    return k
def _sedan(): return _car([(-2.14, .60, .30, .60, .625, 0), (-2.10, .73, .25, .63, .67, 0), (-1.99, .82, .21, .68, .735, 0), (-1.72, .86, .20, .75, .80, 0), (-1.2, .875, .20, .80, .87, 0), (-.86, .885, .19, .84, .925, 0), (-.12, .895, .19, .885, 1.40, 1), (.30, .895, .19, .895, 1.43, 1), (.82, .89, .19, .905, 1.40, 1), (1.42, .875, .20, .905, 1.0, .06), (1.5, .87, .21, .90, .985, 0), (1.95, .82, .24, .88, .955, 0), (2.08, .75, .28, .85, .92, 0), (2.12, .66, .33, .80, .86, 0)], [(-.86, .27), (.35, 1.42)], (-1.32, 1.30), (-.68, .30, 1.0), .66)
def _hatch(): return _car([(-1.98, .60, .32, .64, .67, 0), (-1.94, .74, .26, .67, .72, 0), (-1.82, .83, .22, .73, .79, 0), (-1.5, .865, .21, .80, .87, 0), (-1.02, .88, .20, .86, .96, 0), (-.34, .895, .20, .91, 1.50, 1), (.3, .895, .20, .93, 1.55, 1), (1.25, .885, .20, .95, 1.51, 1), (1.72, .85, .24, .95, 1.10, .3), (1.88, .82, .27, .92, .98, 0), (1.95, .75, .31, .86, .92, 0)], [(-1.02, .12), (.2, 1.02), (1.10, 1.72)], (-1.24, 1.24), (-.82, .15, .92), .7)
def _van(): return _car([(-2.34, .66, .34, .74, .79, 0), (-2.30, .80, .27, .78, .85, 0), (-2.18, .90, .23, .85, .94, 0), (-1.85, .94, .22, .95, 1.10, 0), (-1.62, .95, .22, .99, 1.20, .02), (-.95, .96, .22, 1.04, 1.96, 1), (-.7, .96, .22, 1.05, 2.04, 1), (.6, .96, .22, 1.05, 2.08, 1), (2.2, .955, .23, 1.05, 2.06, 1), (2.32, .93, .27, 1.04, 2.0, 1), (2.36, .90, .32, 1.02, 1.93, 1)], [(-1.62, -.38)], (-1.55, 1.42), (-1.36, -.3, .82), .84, True)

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
        for i in range(n): z = -4.0 + i * 1.36; rbox(k, (e * 1.27, 2.05, z), (.014, 1.0, 1.26), WARM if i == 4 else GLASSY, .005, "lit" if i == 4 else "glass")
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

PROPS = {"CarSedan": _sedan, "CarHatch": _hatch, "CarVan": _van, "Lorry": _lorry, "Tanker": _tanker, "FireEngine": _fire, "Bus": _bus, "BaggageTug": _tug, "BaggageTrolley": _trolley, "Pushback": _pushback, "BeltLoader": _belt, "AircraftStairs": _stairs, "SeatRow": _seats, "ParkBench": _bench, "Pallet": _pallet, "Drum": _drum, "Suitcase": _suitcase, "Container": _container}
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
