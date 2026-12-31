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
    n = _count(k, mat); _bevel(bm, min(r, min(size) * .48) if r > .0025 else 0); _emit(k, bm, at, turn, colour, mat)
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
class _Skin:
    """The outside of a car as one smooth sheet: point(z, v) runs from the sill (v=1) over the shoulder (5), window (6-7) and roof edge (8) to the middle (9)."""
    def __init__(s, rows, wheels, roof_, R, crown=.035, crest=0, flare=.022, bow=.09, round_=.09, bulge=.03, glassrows=()):
        s.rows, s.wheels, s.roof, s.R, s.arch, s.crown, s.crest, s.flare, s.round, s.bulge, s.F, s.B = rows, wheels, roof_, R, R + .055, crown, crest, flare, round_, bulge, rows[0][0], rows[-1][0]
        cab = [z for z, *_, c in rows if c > .9]; s.c0, s.c1 = (min(cab), max(cab)) if cab else (0, 0); base = [z for z, *_, c in rows if c < .2]; s.a0, s.a1 = max([z for z in base if z < s.c0] or [s.F]), min([z for z in base if z > s.c1] or [s.B]); s.bow = bow; s.memo = {}
    def coarse(s, z):
        if z in s.memo: return s.memo[z]
        w, yb, belt, top, c = _at(s.rows, z); arch = s.arch; low = yb; swell = 0
        for q in s.wheels:
            if abs(z - q) <= arch: yb = max(yb, s.R + math.sqrt(max(0, arch * arch - (z - q) ** 2)))
            swell += s.flare * math.exp(-((z - q) / .42) ** 2)
        h = belt - yb; L = lambda a, b: a + (b - a) * c; rh = w * s.roof; f = s.crest * (1 - c)
        p = [(w - .34, yb), (w - .05 + swell * .6, yb), (w - .005 + swell, yb + h * .16), (w + .010 + swell, yb + h * .5), (w + .002 + swell * .6, belt - min(.09, h * .3)), (w - .040, belt), (L(w - .115, w - .075), L(belt + (top - belt) * .5 + f * .8, belt + .024)), (L(w * .80, rh + .004), L(top - .014 + f, top - .085)), (L(w * .62, rh - .070), L(top - .010 + f * .25, top - .020)), (0, top + s.crown * (1 - c) * (.4 + .6 * min(1, (z - s.F) / .5, (s.B - z) / .5)) + .012 * c)]
        s.memo[z] = p; return p
    def point(s, z, v, lift=0):
        if lift: return s.point(z, v) + s.normal(z, v) * lift
        r = s.round; inset = 0; zz = z
        for end, e in ((s.F, 1), (s.B, -1)):          # the last hand's breadth of nose and tail is turned round, not cut off
            d = (z - end) * e
            if d < r: t = 1 - max(0, d) / r; inset = r * .85 * (1 - math.sqrt(max(0, 1 - t * t)))
        p = s.coarse(z); i = max(0, min(8, int(v))); t = v - i; a, b = p[i], p[i + 1]
        if 1 <= i <= 4 or (i in (5, 6, 7) and False): q0 = p[i - 1] if i > 1 else (2 * a[0] - b[0], 2 * a[1] - b[1]); q3 = p[i + 2] if i < 4 else (2 * b[0] - a[0] - .02, 2 * b[1] - a[1]); x, y = [(2 * a[k] + (b[k] - q0[k]) * t + (2 * q0[k] - 5 * a[k] + 4 * b[k] - q3[k]) * t * t + (3 * a[k] - q0[k] - 3 * b[k] + q3[k]) * t ** 3) / 2 for k in (0, 1)]
        elif i == 8: x = a[0] * (1 - t); y = a[1] + (b[1] - a[1]) * (1 - (1 - t) ** 2.2)
        else: x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t; k = _at(s.rows, z)[4]; x += (.018 * k if i == 6 else .012 if i == 7 else .010 * (1 - k)) * 4 * t * (1 - t); y += (.016 if i == 7 else .010 * (1 - k)) * 4 * t * (1 - t)
        if inset: w = max(.05, p[3][0]); mid = (p[1][1] + p[9][1]) / 2; hh = max(.05, (p[9][1] - p[1][1]) / 2); x *= max(.1, 1 - inset / w); y = mid + (y - mid) * max(.1, 1 - inset / hh)
        # Windscreens are bent, and so are the edges of roof and bonnet beside them.
        u = min(1, abs(x) / max(.1, p[7][0])); ramp = lambda q0, q1: max(0, min(1, 1 - (q0 - z) / .45 if z < q0 else 1 - (z - q1) / .45 if z > q1 else 1)); zz += (1 - u * u) * s.bow * (ramp(s.a1, s.c1) if False else 0) - (1 - u * u) * s.bow * ramp(s.a0, s.c0) * (v > 7) + (1 - u * u) * s.bow * .6 * (max(0, min(1, 1 - (s.c1 - z) / .45 if z < s.c1 else 1 - (z - s.a1) / .30 if z > s.a1 else 1)) if s.a1 > s.c1 else 0) * (v > 7) * (s.a1 < s.B)
        return Vector((x, y, zz))
    def normal(s, z, v):
        z = max(s.F + .002, min(s.B - .002, z)); a = s.point(max(s.F, z - .012), v); b = s.point(min(s.B, z + .012), v); c = s.point(z, max(0, v - .06)); d = s.point(z, min(9, v + .06)); n = (d - c).cross(b - a)
        if n.length < 1e-9: return Vector((0, 1, 0))
        n.normalize(); m = s.point(z, v); return n if n.dot(Vector((m.x, m.y - .55, 0))) > 0 else -n
    def nose(s, x, y, e=-1):
        """z of the outside where the car is x wide at height y, coming from the front (-1) or back (1)."""
        end = s.F if e < 0 else s.B
        for i in range(140):
            z = end - e * i * .008; p = s.coarse(z); v = min((abs(1 + j * .25 - 0), 1 + j * .25) for j in (0,))[1]; best = min((abs(s.point(z, 1 + j * .5).y - y), 1 + j * .5) for j in range(17))[1]
            if s.point(z, best).x >= abs(x): return z
        return end
def _card(k, p, col, mat, uv=None, flip=False):
    if (Vector(p[2]) - Vector(p[0])).cross(Vector(p[-1]) - Vector(p[1])).length < 1e-9: return
    n = _count(k, mat); k.poly(p[::-1] if flip else p, col, mat)
    if uv: q = uv[::-1] if flip else uv; m = _count(k, mat) - n; k.parts[mat][3][n:n + m] = q[:m]
def _patch(k, s, z0, z1, v0, v1, col, mat, lift=.004, nz=5, nv=4, tile=0, shape=lambda t: (0, 1), sides=(1, -1)):
    """A piece laid on the skin: a lamp, a badge, a window seal. shape(t) gives its lower and upper edge along the way."""
    nz, nv = max(1, int(nz / (1, 2, 4)[Q])), max(1, int(nv / (1, 2, 4)[Q]))
    G = [[(s.point(z0 + (z1 - z0) * i / nz, v0 + (v1 - v0) * (lambda a, b: a + (b - a) * j / nv)(*shape(i / nz)), lift), ((100 + tile if tile else 0) + min(.985, max(.015, i / nz)) if tile else 0, j / nv * .97 + .015 if tile else 0)) for j in range(nv + 1)] for i in range(nz + 1)]
    for e in sides:
        for i in range(nz):
            for j in range(nv): q = [G[i][j], G[i][j + 1], G[i + 1][j + 1], G[i + 1][j]]; _card(k, [(p.x * e, p.y, p.z) for p, _ in q], col, mat, [u for _, u in q] if tile else None, e < 0)
def _seam(k, s, way, w, col, mat, lift=.0015, sides=(1, -1)):
    """A narrow ribbon along (z, v) places on the skin: panel gaps, chrome strips."""
    if Q == 2 or (Q == 1 and w < .012): return
    P = [s.point(z, v, lift) for z, v in way]; N = [s.normal(z, v) for z, v in way]; E = []
    for i, p in enumerate(P): d = (P[min(len(P) - 1, i + 1)] - P[max(0, i - 1)]); d = d.normalized() if d.length > 1e-6 else Vector((0, 0, 1)); o = d.cross(N[i]).normalized() * w * .5; E.append((p + o, p - o))
    for e in sides:
        for (a, b), (c, d) in zip(E, E[1:]):
            if lift > .008:                        # a raised strip has edges
                m, n = (a + b) / 2 + N[0] * 0, (c + d) / 2
            _card(k, [(p.x * e, p.y, p.z) for p in (a, b, d, c)], col, mat, None, e < 0)
def _rod3(k, pts, r, col, mat, n=6, flat=1):
    """A smooth bent bar."""
    n = (n, max(3, n // 2 + 1), 3)[Q]; rings = []; up = Vector((0, 1, 0)); pts = [Vector(p) for p in pts]
    for i, p in enumerate(pts): d = (pts[min(len(pts) - 1, i + 1)] - pts[max(0, i - 1)]).normalized(); a = d.cross(up); a = a.normalized() if a.length > .05 else Vector((1, 0, 0)); b = a.cross(d).normalized(); rings.append([p + a * math.cos(j * math.tau / n) * r * flat + b * math.sin(j * math.tau / n) * r for j in range(n)])
    for i, (a, b) in enumerate(zip(rings, rings[1:])): c = (pts[i] + pts[i + 1]) / 2; [k.poly([a[j], a[(j + 1) % n], b[(j + 1) % n], b[j]], col, mat, c) for j in range(n)]
    for q, c in ((rings[0], pts[1]), (rings[-1], pts[-2])): k.poly(q, col, mat, c)
def _round_end(s, y, e, reach, out, n=9):
    """The outline of nose (-1) or tail (1) seen from above at one height, from one side round to the other."""
    end = s.F if e < 0 else s.B; half = []
    for i in range(n + 1):
        z = end - e * reach * (1 - i / n) ** 1.6; v = min((abs(s.point(z, 1 + j * .25).y - y), 1 + j * .25) for j in range(17))[1]; p = s.point(z, v); m = s.normal(z, v); m = Vector((m.x, 0, m.z + e * .3 * (i / n))).normalized(); half.append(Vector((p.x, y, z)) + m * out)
    w = half[-1].x; half += [Vector((w * (1 - (i / 3)), y, half[-1].z + e * s.bulge * (1 - (1 - i / 3) ** 2))) for i in range(1, 4)]; return half + [Vector((-p.x, p.y, p.z)) for p in half[-2::-1]]
def _bumper(k, s, y, h, e, reach, out, col, mat, thick=.05):
    """A bumper wrapped round the nose or tail, with a rounded face."""
    P = _round_end(s, y, e, reach, out); C = [(math.cos(a) * thick, math.sin(a) * h * .5) for a in ([-1.45, -1.0, -.45, 0, .45, 1.0, 1.45] if Q == 0 else [-1.4, -.5, .5, 1.4])]; rings = []
    for i, p in enumerate(P): d = (P[min(len(P) - 1, i + 1)] - P[max(0, i - 1)]).normalized(); o = Vector((d.z, 0, -d.x)); o = o if o.dot(Vector((p.x, 0, p.z * .5))) > 0 else -o; rings.append([p + o * a + Vector((0, b, 0)) for a, b in C])
    inside = Vector((0, y, (s.F + s.B) / 2))
    for a, b in zip(rings, rings[1:]):
        for j in range(len(C) - 1): k.poly([a[j], a[j + 1], b[j + 1], b[j]], col, mat, inside)
    if Q < 2: k.poly(rings[0], col, mat, inside); k.poly(rings[-1], col, mat, inside)
    return P
def _lamp(k, x, y, z, r, e, ring=CHROME, lens=LENS, mat="lit", deep=.03):
    """A round lamp in its bezel, looking forward (-1) or back (1)."""
    P = lambda pr: [(a * e, b) for a, b in pr]
    lathe(k, (x, y, z), P([(-.05, r * 1.16), (deep, r * 1.16), (deep + .012, r * 1.08), (deep + .008, r)]), ring, 22, "z", "gloss"); m = _count(k, mat)
    lathe(k, (x, y, z), P([(deep + .008, r), (deep + .020, r * .72), (deep + .030, r * .3), (deep + .032, 0)]), lens, 22, "z", mat)
    _tile(k, mat, m, 2 if lens == LENS else 3, lambda p: (.32 + (p.x - x) / r * .17, .54 + (p.y - y) / r * .32) if lens == LENS else ((p.x - x) / r / 2.1 + .5, (p.y - y) / r / 2.1 + .5))
def _hubcap(k, x, y, z, r, white=True):
    """Pressed chrome cap and a white wall, as on old saloons."""
    e = 1 if x > 0 else -1; h = .110; f = lambda pr, c, m="gloss": lathe(k, (x, y, z), [(a * e, b) for a, b in pr], c, 28, mat=m)
    if white: f([(h * 1.045, r * .90), (h * 1.055, r * .80), (h * 1.04, r * .68)], "#e8e4d8", "soft")
    f([(h * 1.02, r * .68), (h * 1.12, r * .64), (h * .98, r * .56), (h * 1.05, r * .46), (h * 1.32, r * .34), (h * 1.42, r * .16), (h * 1.44, 0)], CHROME)
def _car(rows, glassrows, wheels, doors, roof_, van=False, R=.33, spokes=5, grille=True, hub=CHROME, lamp="slim", tail="wrap", bumper="body", trim="#1b1f21", roofcol=None, crest=0, crown=.035, strip=None, caps=False, bulge=.03, tailh=.5, bow=.09, **more):
    """rows: z, half width, underside, belt, top, cabin 0-1. One continuous skin with curved panels, glass set flush, and everything else laid on it."""
    k = Kit("car"); s = _Skin(rows, wheels, roof_, R, crown, crest, bulge=bulge, bow=0 if van else bow, glassrows=glassrows, **more); k.skin = s; F, B, arch = s.F, s.B, s.arch; n = (7, 3, 2)[Q]
    zs = {F, B} | {q for g in glassrows for q in g} | ({r[0] for r in rows} if Q < 2 else {r[0] for r in rows[1:-1:2]} | {s.c0, s.c1, s.a0, s.a1})
    for c in wheels: zs |= {round(c + math.sin(i * math.pi / (2 * n)) * arch, 4) for i in range(-n, n + 1)} | {c - arch - .002, c + arch + .002}
    if Q < 2: zs |= {F + s.round * (1 - math.cos(a)) for a in ((.35, .7, 1.05, 1.57) if Q == 0 else (.8, 1.57))} | {B - s.round * (1 - math.cos(a)) for a in ((.35, .7, 1.05, 1.57) if Q == 0 else (.8, 1.57))}
    zs = sorted(zs); step = (.085, .30, 9)[Q]; zs = sorted(set(zs) | {a + (b - a) * i / m for a, b in zip(zs, zs[1:]) for m in (math.ceil((b - a) / step),) for i in range(1, m)}); keep = {q for g in glassrows for q in g} | {F, B}
    zs = [z for i, z in enumerate(zs) if i == 0 or z in keep or z - zs[i - 1] > (.012, .03, .05)[Q]]
    vs = [0, 1] + [1 + i * (.5, 1, 2)[Q] for i in range(1, (9, 5, 3)[Q])] + ([5.5, 6, 6.33, 6.67, 7, 7.5, 8, 8.12, 8.28, 8.5, 8.75, 9] if Q == 0 else [6, 7, 8, 8.4, 9] if Q == 1 else [6, 7, 8, 9])
    G = [[s.point(z, v) for v in vs] for z in zs]; roofcol_ = roofcol or WHITE; roofmat = "gloss" if roofcol else "tint"
    for i in range(len(zs) - 1):
        m = (zs[i] + zs[i + 1]) / 2; glass_ = any(a - 1e-4 <= m <= b + 1e-4 for a, b in glassrows); c0, c1 = _at(rows, zs[i])[4], _at(rows, zs[i + 1])[4]; slope = abs(c1 - c0) > 1e-4 and max(c0, c1) > .12; front = m < 0
        for j in range(len(vs) - 1):
            v = (vs[j] + vs[j + 1]) / 2; col, mat = WHITE, "tint"
            if v < 1: col, mat = "#17191a", "soft"
            elif 6 < v < 7 and glass_ and max(c0, c1) > .08: col, mat = GLASSY, "glass"
            elif v > 8 and slope and (glass_ or van and front): col, mat = GLASSY, "glass"
            elif 6 < v < 7 and c0 + c1 > 1.2 and any(abs(m - q) < .09 for q in doors[1:]) and any(a - .10 < m < b + .10 for a, b in glassrows): col, mat = "#1b1f21", "gloss"
            elif v > 7 and c0 + c1 > 1 or (v > 6 and roofcol and max(c0, c1) > .10): col, mat = roofcol_, roofmat
            a, b, c, d = G[i][j], G[i][j + 1], G[i + 1][j + 1], G[i + 1][j]
            for e in (1, -1): _card(k, [(p.x * e, p.y, p.z) for p in (a, b, c, d)], col, mat, None, e < 0)
    X = (6, 2, 1)[Q]          # nose and tail panels, slightly domed
    for g, e in ((G[0], -1), (G[-1], 1)):
        top = g[-1].y
        for j in range(1, len(vs) - 1):
            P = lambda q, t: (q.x * t, q.y, q.z + e * bulge * (1 - t * t) * min(1, (top - q.y) / .06 + .25))
            for i in range(-X, X): _card(k, [P(g[j], i / X), P(g[j + 1], i / X), P(g[j + 1], (i + 1) / X), P(g[j], (i + 1) / X)], WHITE, "tint", None, e > 0)
    W = max(r[1] for r in rows); k.box((0, .33, (F + B) / 2), (1.1, .26, B - F - .5), "#17191a", "soft", bottom=True)
    for z in wheels:
        for e in (-1, 1):
            tyre(k, e * (W - .125), R, z, R, .21 if R < .345 else .25, "#8d9698" if caps else hub, 4 if caps else spokes)
            if caps: _hubcap(k, e * (W - .125), R, z, R)
    if Q == 2: return k
    # Wheel arches with a rolled lip, sills, panel gaps.
    N = (16, 7)[Q]
    for q in wheels:
        lip = [s.point(q + math.sin(a) * arch * .995, 1) for a in (math.pi * (i / N - .5) for i in range(N + 1))]
        for e in (-1, 1): _rod3(k, [(e * (p.x + .004), p.y, p.z) for p in lip], .014, WHITE if bumper != "clad" else "#2a2e30", "tint" if bumper != "clad" else "soft", 6)
    line = lambda way, sides=(1, -1): _seam(k, s, way, .009, "#0c0d0e", "soft", sides=sides); span = lambda a, b, m: [a + (b - a) * i / m for i in range(m + 1)]
    if Q == 0:
        for d in doors: line([(d, v) for v in span(1.05, 6 if d in doors[1:] else 5.6, 12)])
        for a, b in zip(doors, doors[1:]): line([(z, 1.25) for z in span(a, b, 14)])
        hood = s.a0 - .05; nose = F + s.round + .06
        if hood - nose > .4 and not van: line([(z, 7.05) for z in span(nose, hood, 16)]); [line([(z, v) for v in span(7.05, 9, 10)]) for z in (nose, hood)]
        deck = s.a1 + .07
        if B - .12 - deck > .22 and not van and s.a1 < B: line([(z, 7.05) for z in span(deck, B - .11, 8)]); line([(deck, v) for v in span(7.05, 9, 10)])
        fz = min(B - .45, wheels[1] + .1); ring = [(fz + math.cos(a) * .075, 4.55 + math.sin(a) * .42) for a in span(0, math.tau, 14)]; line(ring, (1,))
    # Bright or black mouldings round the side windows, along the flanks and over the sills.
    lo, hi = min(g[0] for g in glassrows), max(g[1] for g in glassrows); lo = max(lo, s.a0); hi = min(hi, s.a1) if s.a1 > s.c1 else hi; hi = min(hi, s.c1 + (s.a1 - s.c1) * .92)
    for v, w in ((5.97, .020), (7.03, .013)): _seam(k, s, [(z, v) for z in span(lo + .02, hi, (22, 9)[Q])], w, trim, "gloss", .005)
    for a, b in glassrows:
        if Q == 0 and _at(rows, a)[4] > .9: _seam(k, s, [(a, v) for v in span(6, 7, 4)], .012, trim, "gloss", .004)
        if Q == 0 and _at(rows, b)[4] > .9: _seam(k, s, [(b, v) for v in span(6, 7, 4)], .012, trim, "gloss", .004)
    if Q == 0 and not van:     # rubber round windscreen and rear window
        for q in (s.a0, s.c0) + ((s.a1, s.c1) if s.a1 < B else ()): _seam(k, s, [(q, v) for v in span(8.02, 9, 8)], .016, trim, "gloss", .004)
    if strip:
        for v, a, b, w in strip: _seam(k, s, [(z, v) for z in span(a, b, (26, 9)[Q])], w, CHROME, "gloss", .009)
    # Lamps.
    bF, bB = _at(rows, F + .12), _at(rows, B - .12)
    if lamp == "slim":
        L = .36; sh = lambda t: (.18 + .30 * t * t, 1 - .22 * t); _patch(k, s, F + .012, F + L, 3.0, 4.62, "#101314", "gloss", .004, 8, 4, shape=sh); _patch(k, s, F + .02, F + L * .55, 3.25, 4.25, LENS, "lit", .009, 5, 3, 2, shape=lambda t: (.16 + .2 * t, .96 - .1 * t)); _patch(k, s, F + .03, F + L * .92, 4.36, 4.52, LENS, "lit", .010, 6, 1, 0)
    elif lamp == "tall":
        _patch(k, s, F + .012, F + .24, 2.75, 4.7, "#101314", "gloss", .004, 6, 5, shape=lambda t: (.05, .97)); _patch(k, s, F + .02, F + .17, 3.0, 4.45, LENS, "lit", .009, 4, 3, 2)
    if tail == "wrap":
        _patch(k, s, B - .012, B - .30, 3.35, 4.72, "#5e0f0c", "gloss", .004, 7, 4, shape=lambda t: (.0 + .42 * t * t, 1 - .1 * t), sides=(-1, 1)); _patch(k, s, B - .02, B - .25, 3.6, 4.55, REDLENS, "gloss", .008, 6, 3, 3, shape=lambda t: (.05 + .4 * t * t, .95 - .1 * t))
    elif tail == "tall":
        _patch(k, s, B - .015, B - .12, 3.2, 5.0, "#5e0f0c", "gloss", .004, 3, 6); _patch(k, s, B - .02, B - .105, 3.4, 4.7, REDLENS, "gloss", .008, 3, 4, 3)
    yF, yB = bF[1], bB[1]
    if bumper in ("body", "clad"):
        dark = "#2a2e30" if bumper == "clad" else TRIM
        if bumper == "clad": _bumper(k, s, yF + .12, .22, -1, .42, .004, dark, "soft", .05); _bumper(k, s, yB + .12, .22, 1, .42, .004, dark, "soft", .05)
        else:
            for y, e in ((yF, -1), (yB, 1)): _bumper(k, s, y + .13, .17, e, .42, .002, WHITE, "tint", .035); _bumper(k, s, y + .035, .07, e, .42, .012, dark, "soft", .03)
    elif bumper == "chrome":
        for y, e in ((yF + .13, -1), (yB + .14, 1)):
            P = _bumper(k, s, y, .125, e, .40, .055, CHROME, "gloss", .045)
            for x in (-.42, .42): z = min((abs(p.x - x), p.z) for p in P)[1]; rbox(k, (x, y + .03, z + e * .05), (.075, .19, .07), CHROME, .03, "gloss")
    pz = F - bulge - (.115 if bumper == "chrome" else .012); qz = B + bulge + .012
    rbox(k, (0, yF + (.13 if bumper == "chrome" else .15), pz), (.46, .11, .015), "#f4f2ea", .005, "gloss"); rbox(k, (0, yB + (bB[2] - yB) * tailh, qz), (.46, .11, .015), "#f0c94a", .005, "gloss")
    if grille:                  # a wide mouth with bars, under the lamps
        gy = yF + (bF[2] - yF) * .62; rbox(k, (0, gy, F - bulge + .012), (.92, .13, .05), "#141617", .025); [rbox(k, (0, gy - .035 + i * .035, F - bulge - .016), (.88, .010, .012), CHROME, .004, "gloss") for i in range(3 if Q == 0 else 1)]
    d0 = max(doors[0], s.a0 + .10) + .16
    for e in (-1, 1):            # door mirrors on a stalk, glass looking back
        p = s.point(d0, 5.6); c = (e * (p.x + .125), p.y + .095, d0); lathe(k, (c[0], c[1], c[2]), [(-.085, .0), (-.070, .030), (-.035, .052), (.02, .060), (.045, .058)], trim if bumper == "chrome" else WHITE, 14, "z", "gloss" if bumper == "chrome" else "tint"); rbox(k, (c[0], c[1], c[2] + .047), (.10, .085, .006), "#9fb4bd", .002, "glass"); _rod3(k, [(e * (p.x - .01), p.y + .01, d0), (e * (p.x + .07), p.y + .05, d0)], .014, trim, "gloss", 5)
    if Q == 0:
        for d, d2 in zip(doors, doors[1:]):
            z = d2 - .19; a, m, b = s.point(z - .085, 4.62), s.point(z, 4.62, .022), s.point(z + .085, 4.62); _patch(k, s, z - .07, z + .07, 4.42, 4.80, "#101314", "soft", .002, 3, 2)
            for e in (-1, 1): _rod3(k, [(e * p.x, p.y, p.z) for p in (a, s.point(z - .06, 4.62, .020), m, s.point(z + .06, 4.62, .020), b)], .010, CHROME if trim == CHROME or bumper == "chrome" else WHITE, "gloss" if trim == CHROME or bumper == "chrome" else "tint", 6)
        if not van:             # wipers lying at the foot of the windscreen
            for x in (-.42, .12): zc = s.a0 + .02; t = lambda x_, u: Vector((x_, *(lambda p: (p.y + .016, p.z))(s.point(zc + u, 9 - abs(x_) / max(.2, s.coarse(zc)[8][0]))))); _rod3(k, [t(x, -.01), t(x + .16, .035), t(x + .40, .045)], .007, "#101213", "soft", 4)
        for x in ((-.5, .5) if caps else (.5,)): _rod3(k, [(x, yB + .03, B - .28), (x, yB + .03, B + .035)], .028, CHROME, "gloss", 9)
        if grille: rbox(k, (0, _at(rows, F + .1)[2] - .045, F - bulge - .004), (.07, .07, .012), CHROME, .03, "gloss")
    return k
def _sedan(): return _car([(-2.14, .60, .30, .60, .625, 0), (-2.10, .73, .25, .63, .67, 0), (-1.99, .82, .21, .68, .735, 0), (-1.72, .86, .20, .75, .80, 0), (-1.2, .875, .20, .80, .87, 0), (-.86, .885, .19, .84, .925, 0), (-.12, .895, .19, .885, 1.40, 1), (.30, .895, .19, .895, 1.43, 1), (.82, .89, .19, .905, 1.40, 1), (1.42, .875, .20, .905, 1.0, .06), (1.5, .87, .21, .90, .985, 0), (1.95, .82, .24, .88, .955, 0), (2.08, .75, .28, .85, .92, 0), (2.12, .66, .33, .80, .86, 0)], [(-.86, .27), (.35, 1.42)], (-1.32, 1.30), (-.68, .30, 1.0), .66)
def _hatch(): return _car([(-1.98, .60, .32, .64, .67, 0), (-1.94, .74, .26, .67, .72, 0), (-1.82, .83, .22, .73, .79, 0), (-1.5, .865, .21, .80, .87, 0), (-1.02, .88, .20, .86, .96, 0), (-.34, .895, .20, .91, 1.50, 1), (.3, .895, .20, .93, 1.55, 1), (1.25, .885, .20, .95, 1.51, 1), (1.72, .85, .24, .95, 1.10, .3), (1.88, .82, .27, .92, .98, 0), (1.95, .75, .31, .86, .92, 0)], [(-1.02, .12), (.2, 1.02), (1.10, 1.72)], (-1.24, 1.24), (-.82, .15, .92), .7)
def _van(): return _car([(-2.34, .66, .34, .74, .79, 0), (-2.30, .80, .27, .78, .85, 0), (-2.18, .90, .23, .85, .94, 0), (-1.85, .94, .22, .95, 1.10, 0), (-1.62, .95, .22, .99, 1.20, .02), (-.95, .96, .22, 1.04, 1.96, 1), (-.7, .96, .22, 1.05, 2.04, 1), (.6, .96, .22, 1.05, 2.08, 1), (2.2, .955, .23, 1.05, 2.06, 1), (2.32, .93, .27, 1.04, 2.0, 1), (2.36, .90, .32, 1.02, 1.93, 1)], [(-1.62, -.38)], (-1.55, 1.42), (-1.36, -.3, .82), .84, True, lamp="tall", tail="tall")

# Bodies of their own: a wedge with its engine behind the seats, a long-bonneted coupe, a big saloon, a tall estate car, a pickup and a taxi.
def _shut(k, rows, z, y=.02): w, yb, belt, top, c = _at(rows, z); return w, yb, belt, top
def _sport():
    rows = [(-2.24, .66, .20, .40, .42, 0), (-2.17, .84, .15, .45, .485, 0), (-1.95, .935, .13, .57, .61, 0), (-1.45, .975, .13, .735, .765, 0), (-1.0, .955, .13, .745, .775, 0), (-.74, .945, .13, .755, .82, 0), (.10, .94, .13, .80, 1.115, 1), (.42, .95, .13, .835, 1.13, 1), (.72, .97, .13, .865, 1.09, 1), (1.5, 1.0, .14, .905, .955, .06), (1.85, .985, .16, .915, .94, 0), (2.08, .93, .24, .90, .92, 0), (2.15, .85, .31, .86, .875, 0)]
    k = _car(rows, [(-.74, .40), (.80, 1.42)], (-1.36, 1.33), (-.52, .52), .70, R=.35, spokes=10, grille=False, hub="#3b4144", tail=None, bumper=None, bulge=.012, flare=.045, crest=.02, tailh=.42)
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
    k = _car(rows, [(-.40, .58), (.74, 1.70)], (-1.42, 1.38), (-.24, .92), .68, R=.35, spokes=7, grille=False, bumper=None, bulge=0, flare=.035, crest=.015)
    rbox(k, (0, .40, -2.285), (.96, .25, .08), "#121415", .07); rbox(k, (0, .535, -2.30), (1.0, .02, .07), CHROME, .008, "gloss"); rbox(k, (0, .27, 2.22), (1.2, .13, .12), "#121415", .03); rbox(k, (0, .985, 2.03), (1.5, .03, .2), WHITE, .012, "tint")
    if Q < 2: [rbox(k, (0, .34 + i * .055, -2.325), (.9, .012, .015), CHROME, .004, "gloss") for i in range(3)]
    for e in (-1, 1):
        rbox(k, (e * .945, .62, -.72), (.03, .14, .3), "#121415", .012); rbox(k, (e * .95, .62, -.72), (.03, .016, .28), CHROME, .005, "gloss"); rbox(k, (e * .3, .865, -1.1), (.12, .03, .7), "#121415", .01)
        if Q < 2: [lathe(k, (e * u, .30, 2.22), [(0, .05), (.11, .05), (.11, .036), (.04, .036)], CHROME, 14, "z", "gloss") for u in (.42, .55)]
    return k
def _luxury():
    rows = [(-2.44, .78, .32, .74, .77, 0), (-2.40, .88, .26, .82, .875, 0), (-2.22, .935, .21, .87, .935, 0), (-1.85, .95, .20, .90, .97, 0), (-1.1, .955, .19, .92, 1.0, 0), (-.80, .955, .19, .925, 1.015, 0), (-.10, .955, .19, .95, 1.47, 1), (.45, .955, .19, .96, 1.51, 1), (1.08, .955, .19, .965, 1.47, 1), (1.74, .95, .20, .965, 1.07, .06), (1.86, .945, .21, .96, 1.045, 0), (2.24, .91, .24, .945, 1.015, 0), (2.40, .84, .28, .92, .975, 0), (2.45, .74, .33, .87, .91, 0)]
    k = _car(rows, [(-.80, .42), (.50, 1.12), (1.18, 1.70)], (-1.50, 1.48), (-.58, .46, 1.24), .68, R=.365, spokes=12, grille=False, lamp="tall", tail="tall", bulge=0, trim=CHROME)
    rbox(k, (0, .68, -2.46), (.72, .46, .08), CHROME, .03, "gloss"); rbox(k, (0, .67, -2.485), (.62, .37, .06), "#141617", .015); rbox(k, (0, .36, -2.43), (1.4, .1, .07), "#141617", .03); rbox(k, (0, .36, 2.44), (1.3, .05, .05), CHROME, .02, "gloss")
    if Q < 2: [rbox(k, (-.27 + i * .06, .67, -2.52), (.018, .36, .02), CHROME, .006, "gloss") for i in range(10)]
    for e in (-1, 1):
        rbox(k, (e * .955, .40, 0), (.03, .035, 2.0), CHROME, .012, "gloss"); pipe(k, [(e * .925, .985, -.62), (e * .915, .995, .5), (e * .91, .995, 1.6)], .014, CHROME, 6, "gloss")
        if Q < 2: rbox(k, (e * .56, .33, 2.45), (.2, .07, .08), CHROME, .03, "gloss")
    if Q < 2: branch(k, (0, .95, -2.36), (0, 1.03, -2.38), .012, CHROME, 6, "gloss")
    return k
def _suv():
    rows = [(-2.28, .78, .44, .88, .91, 0), (-2.24, .90, .37, .96, 1.02, 0), (-2.05, .955, .32, 1.02, 1.085, 0), (-1.6, .97, .31, 1.05, 1.13, 0), (-1.12, .975, .30, 1.07, 1.165, 0), (-.58, .975, .30, 1.09, 1.69, 1), (0, .975, .30, 1.10, 1.755, 1), (1.3, .975, .30, 1.12, 1.745, 1), (1.96, .955, .31, 1.13, 1.67, 1), (2.2, .94, .35, 1.12, 1.22, .1), (2.32, .87, .42, 1.06, 1.13, 0)]
    k = _car(rows, [(-1.12, .10), (.18, 1.0), (1.08, 1.82), (1.96, 2.2)], (-1.42, 1.42), (-.90, .14, 1.04), .84, R=.41, spokes=6, grille=False, lamp="tall", tail="tall", bumper="clad", bulge=0)
    rbox(k, (0, .80, -2.29), (1.02, .26, .07), "#141617", .04); rbox(k, (0, .50, -2.27), (1.5, .18, .1), "#2a2e30", .05); rbox(k, (0, .43, -2.32), (.8, .08, .05), CHROME, .02, "gloss"); rbox(k, (0, .50, 2.31), (1.56, .2, .1), "#2a2e30", .05); rbox(k, (0, 1.675, 2.08), (1.4, .04, .24), WHITE, .015, "tint")
    if Q < 2: [rbox(k, (0, .74 + i * .06, -2.33), (.96, .02, .015), CHROME, .006, "gloss") for i in range(3)]
    for e in (-1, 1):
        rbox(k, (e * 1.0, .37, 0), (.16, .05, 1.8), "#2a2e30", .02); pipe(k, [(e * .70, 1.73, -.35), (e * .70, 1.81, -.2), (e * .70, 1.82, 1.5), (e * .70, 1.74, 1.7)], .022, CHROME, 6, "gloss")
        for z in (-1.42, 1.42):
            a = [math.pi * i / (10, 6, 3)[Q] for i in range((10, 6, 3)[Q] + 1)]; pipe(k, [(e * .975, .41 + math.sin(t) * .475, z + math.cos(t) * .475) for t in a], .035, "#2a2e30", 6)
    return k
def _pickup():
    rows = [(-2.44, .80, .46, .92, .95, 0), (-2.40, .92, .39, 1.0, 1.06, 0), (-2.16, .965, .34, 1.06, 1.125, 0), (-1.7, .98, .33, 1.09, 1.17, 0), (-1.2, .985, .32, 1.10, 1.195, 0), (-.64, .985, .32, 1.12, 1.72, 1), (-.1, .985, .32, 1.13, 1.785, 1), (.56, .985, .32, 1.14, 1.76, 1), (.74, .985, .32, 1.14, 1.18, .05), (.8, .985, .32, 1.14, 1.15, 0), (2.38, .975, .35, 1.14, 1.15, 0), (2.44, .94, .40, 1.12, 1.13, 0)]
    k = _car(rows, [(-1.2, .0), (.08, .50), (.56, .74)], (-1.52, 1.52), (-.98, .04, .70), .84, R=.42, spokes=6, grille=False, lamp="tall", tail="tall", bumper=None, bulge=0)
    rbox(k, (0, .84, -2.45), (1.16, .30, .07), CHROME, .04, "gloss"); rbox(k, (0, .84, -2.475), (1.06, .22, .05), "#141617", .02); rbox(k, (0, .55, -2.45), (1.72, .16, .14), CHROME, .05, "gloss"); rbox(k, (0, .55, 2.47), (1.7, .15, .14), CHROME, .05, "gloss")
    rbox(k, (0, 1.155, 1.60), (1.56, .03, 1.52), "#1b1e20", .008); rbox(k, (0, 1.24, 2.38), (1.86, .2, .07), WHITE, .03, "tint"); rbox(k, (0, 1.24, .84), (1.86, .2, .07), WHITE, .03, "tint")
    for e in (-1, 1): rbox(k, (e * .90, 1.24, 1.61), (.1, .2, 1.56), WHITE, .03, "tint"); rbox(k, (e * .90, 1.35, 1.61), (.11, .03, 1.58), "#2a2e30", .01); rbox(k, (e * 1.0, .39, -.1), (.16, .05, 1.7), "#2a2e30", .02)
    if Q < 2: [rbox(k, (0, 1.175, .98 + i * .16), (1.5, .015, .05), "#33393c", .004) for i in range(9)]; rbox(k, (-.38, 1.33, 1.25), (.62, .32, .5), "#b98a56", .02); rbox(k, (.34, 1.30, 1.42), (.5, .26, .82), "#3a6f8a", .05); pipe(k, [(-.6, 1.24, 2.1), (.1, 1.30, 1.7)], .04, "#c9862f", 7)
    return k
def _front(k, s, bars, colour=CHROME):
    """Round lamps on the wings, a bright grille and a bonnet mascot, as on cars of the fifties."""
    F = s.F; y = _at(s.rows, F + .25)[2] - .115; x = s.point(F + .02, 3).x * .90; z = s.nose(x + .02, y) - .012
    for e in (-1, 1): _lamp(k, e * x, y, z, .088, -1); _lamp(k, e * (x - .03), y - .175, s.F - .012, .038, -1, deep=.015)
    if Q < 2 and bars == "bars":
        P = lambda q: [Vector((p.x * .80, p.y, p.z + (abs(p.x) / .8) ** 2 * .02)) for p in _round_end(s, q, -1, .10, .012, 5)]
        for i, w in ((0, .020), (1, .020), (2, .026)): _rod3(k, P(y - .20 + i * .062), w, colour, "gloss", 7, .7)
        [rbox(k, (i * .13, y - .14, F - s.bulge - .006), (.022, .15, .045), colour, .01, "gloss") for i in range(-3, 4)]
        rbox(k, (0, y - .14, F - s.bulge + .012), (.98, .19, .04), "#141617", .03)
    elif Q < 2:
        rbox(k, (0, y - .06, F - s.bulge + .010), (.60, .34, .05), "#141617", .10); [_rod3(k, [(i * .062, y + .11 - abs(i) * .008, F - s.bulge + .012), (i * .064, y - .06, F - s.bulge - .036), (i * .060, y - .22 + abs(i) * .008, F - s.bulge + .004)], .011, colour, "gloss", 6) for i in range(-4, 5)]
        _rod3(k, [(-.33, y - .2, F - s.bulge), (-.32, y + .06, F - s.bulge - .01), (-.16, y + .135, F - s.bulge - .01), (0, y + .15, F - s.bulge - .012), (.16, y + .135, F - s.bulge - .01), (.32, y + .06, F - s.bulge - .01), (.33, y - .2, F - s.bulge)], .016, colour, "gloss", 7)
    if Q == 0: a = [s.point(F + d, 9) for d in (.16, .24, .34)]; _rod3(k, [a[0] + Vector((0, .012, 0)), a[1] + Vector((0, .045, 0)), a[2] + Vector((0, .02, 0))], .016, colour, "gloss", 7); _rod3(k, [s.point(F + .32 + i * (s.a0 - F - .40) / 8, 9) + Vector((0, .003, 0)) for i in range(9)], .009, colour, "gloss", 6)
def _back(k, s, y, x, r=.062):
    for e in (-1, 1): z = s.nose(x, y, 1); _lamp(k, e * x, y, z + .008, r, 1, lens=REDLENS, mat="gloss"); rbox(k, (e * x, y - r * 1.9, z + .012), (.055, .045, .03), "#f4f2ea" if Q else LENS, .012, "gloss")
def _classic():
    """A roomy saloon of the early fifties: full wings, small high cabin in a second colour, chrome all round."""
    rows = [(-2.40, .74, .42, .74, .80, 0), (-2.30, .85, .35, .84, .935, 0), (-2.0, .905, .28, .905, 1.035, 0), (-1.5, .925, .25, .935, 1.09, 0), (-1.0, .925, .24, .95, 1.115, 0), (-.74, .925, .24, .955, 1.13, 0), (-.20, .92, .24, .97, 1.50, 1), (.28, .92, .24, .975, 1.555, 1), (.82, .92, .24, .97, 1.505, 1), (1.40, .915, .25, .955, 1.10, .05), (1.52, .91, .25, .95, 1.07, 0), (2.0, .88, .28, .905, .985, 0), (2.30, .81, .33, .84, .895, 0), (2.42, .70, .39, .76, .80, 0)]
    k = _car(rows, [(-.74, .22), (.30, 1.14)], (-1.44, 1.38), (-.52, .26, .98), .70, R=.36, grille=False, lamp=None, tail=None, bumper="chrome", trim=CHROME, roofcol="#ece6d6", crest=.030, crown=.030, strip=[(3.55, -1.00, .93, .030), (1.12, -.95, .92, .040)], caps=True, bulge=.05, flare=.018, bow=.13, round_=.17, tailh=.46); s = k.skin
    _front(k, s, "bars"); _back(k, s, .72, .60); return k
def _fifties():
    """A smaller rounded two-door with a sloping back and an upright grille."""
    rows = [(-2.22, .66, .42, .74, .80, 0), (-2.12, .78, .35, .84, .945, 0), (-1.85, .845, .28, .90, 1.05, 0), (-1.4, .875, .25, .92, 1.095, 0), (-.95, .88, .24, .935, 1.12, 0), (-.66, .88, .24, .94, 1.135, 0), (-.16, .88, .24, .955, 1.485, 1), (.28, .88, .24, .96, 1.54, 1), (.74, .88, .24, .955, 1.49, 1), (1.42, .87, .25, .93, 1.06, .05), (1.52, .86, .26, .92, 1.03, 0), (1.88, .80, .30, .86, .92, 0), (2.10, .70, .36, .77, .815, 0), (2.18, .60, .41, .70, .735, 0)]
    k = _car(rows, [(-.66, .40), (.48, 1.08)], (-1.34, 1.28), (-.46, .44), .69, R=.35, grille=False, lamp=None, tail=None, bumper="chrome", trim=CHROME, crest=.040, crown=.045, strip=[(3.5, -.90, .83, .022), (1.12, -.88, .82, .036)], caps=True, bulge=.05, flare=.030, bow=.13, round_=.18, tailh=.44); s = k.skin
    _front(k, s, "upright"); _back(k, s, .68, .50, .055); return k
def _taxi():
    k = _sedan(); rbox(k, (0, 1.50, .2), (.62, .17, .2), "#f4f2ea", .05, "lit"); rbox(k, (0, 1.415, .2), (.7, .03, .26), "#15181a", .01)
    if Q < 2: [rbox(k, (0, 1.50, .2 + e * .104), (.36, .08, .006), "#15181a", .002) for e in (-1, 1)]
    for e in (-1, 1):
        for i in range(14 if Q == 0 else 7 if Q == 1 else 0): rbox(k, (e * .897, .60 + .045 * (i % 2), -.76 + i * (1.6 / (14 if Q == 0 else 7))), (.012, .045, .11 if Q == 0 else .2), "#15181a", .002)
    return k
# ---------------------------------------------------------------- lorries, buses and the fire engine
AMBER, ALU, CREAM, GLOSSB = "#e8a13a", "#e0e4e4", "#f1eee3", "#1b1f21"
class _Box:
    """An upright body as one smooth sheet. point(a, y) runs round it at one height: 0 middle of the front, 1-2 its corner, 2-3 the side, 3-4 the rear corner, 5 middle of the back; below 0 is the other side."""
    def __init__(s, rows, bow=.1, back=.02, wheels=(), arch=.58, R=.5, top=.14, crown=.03): s.rows, s.bow, s.back, s.wheels, s.arch, s.R, s.top, s.crown, s.H = rows, bow, back, wheels, arch, R, top, crown, rows[-1][0]
    def end(s, y, rear, inset=0):
        w, F, B, rf, rb = _at(s.rows, max(s.rows[0][0], min(s.H, y))); w -= inset; r = max(.015, (rb if rear else rf) - inset); b = s.back if rear else s.bow; th = math.atan(2 * b / (w - r)); return w, (B - inset if rear else F + inset), r, b, th, w - r * (1 - math.sin(th)), b + r * math.cos(th)
    def raw(s, a, y, inset=0):
        if a < 0: p = s.raw(-a, y, inset); return Vector((-p.x, p.y, p.z))
        if a > 5: p = s.raw(10 - a, y, inset); return Vector((-p.x, p.y, p.z))
        if 2 < a < 3: f, b = s.end(y, 0, inset), s.end(y, 1, inset); return Vector((f[0], y, (f[1] + f[6]) * (3 - a) + (b[1] - b[6]) * (a - 2)))
        rear = a >= 3; w, E_, r, b, th, x1, cz = s.end(y, rear, inset); a = 5 - a if rear else a
        if a <= 1: x, d = x1 * a, b * a * a
        else: t = th + (math.pi / 2 - th) * (a - 1); x, d = w - r + r * math.sin(t), cz - r * math.cos(t)
        return Vector((x, y, E_ - d if rear else E_ + d))
    def normal(s, a, y):
        n = (s.raw(a + .02, y) - s.raw(a - .02, y)).cross(s.raw(a, min(s.H, y + .03)) - s.raw(a, max(s.rows[0][0], y - .03))).normalized(); p = s.raw(a, y); mid = (s.rows[0][2] + s.rows[0][3]) / 2
        return n if n.dot(Vector((p.x, 0, 0)) if 2 <= abs(a) <= 3 else Vector((p.x * .3, 0, 1 if p.z > mid else -1))) > 0 else -n
    def point(s, a, y, lift=0): p = s.raw(a, y); return p + s.normal(a, y) * lift * (1, 2.4, 4)[Q] if lift else p   # flatter faces far away need more room
    def across(s, x, y, rear=False):
        """Place on the front or back at x."""
        w, _, r, b, th, x1, cz = s.end(y, rear); q = abs(x); a = q / x1 if q <= x1 else 1 + (math.asin(max(-1, min(1, (q - w + r) / r))) - th) / (math.pi / 2 - th); a = 5 - a if rear else a; return a if x >= 0 else 10 - a if rear else -a
    def along(s, z, y):
        """Place on the side at z."""
        f, b = s.end(y, 0), s.end(y, 1); z0, z1 = f[1] + f[6], b[1] - b[6]
        if z < z0: return 1 + (math.acos(max(-1, min(1, (z0 - z) / f[2]))) - f[4]) / (math.pi / 2 - f[4])
        if z > z1: return 4 - (math.acos(max(-1, min(1, (z - z1) / b[2]))) - b[4]) / (math.pi / 2 - b[4])
        return 2 + (z - z0) / (z1 - z0)
    def low(s, z):
        return max([s.R + math.sqrt(s.arch ** 2 - (z - q) ** 2) for q in s.wheels if abs(z - q) < s.arch] or [-9])
def _shell(k, s, levels, paint, roofpaint=None, step=(.5, 1.6, 9), tail=None):
    """Builds the sheet: paint(y) gives the colour of each band between the levels; the roof edge is rolled over and closed."""
    n, c = (5, 3, 2)[Q], (6, 3, 2)[Q]; y0 = s.rows[0][0]; f, b = s.end(y0, 0), s.end(y0, 1); z0, z1 = f[1] + f[6], b[1] - b[6]
    zs = {z0, z1} | {q + math.sin(i * math.pi / (2 * m)) * s.arch * .9999 for m in ((8, 4, 2)[Q],) for q in s.wheels for i in range(-m, m + 1)} | {q + e * s.arch * 1.002 for q in s.wheels for e in (-1, 1)}; zs = sorted(z for z in zs if z0 <= z <= z1); zs = sorted(set(zs) | {p + (q - p) * i / m for p, q in zip(zs, zs[1:]) for m in (math.ceil((q - p) / step[Q]),) for i in range(1, m)})
    A = [i / n for i in range(n)] + [1 + i / c for i in range(c)] + [2 + (z - z0) / (z1 - z0) for z in zs] + [3 + i / c for i in range(1, c + 1)] + [4 + i / n for i in range(1, n + 1)]
    ys = sorted(set(levels) | {y0, s.H}); more = (.16, .5, 9)[Q]; ys = sorted(set(ys) | {p + (q - p) * i / m for p, q in zip(ys, ys[1:]) for m in (math.ceil((q - p) / more),) for i in range(1, m)}); G = []
    for y in ys:
        g = []
        for a in A: p = s.raw(a, y); l = s.low(p.z) if 2 <= a <= 3 else -9; g.append(s.raw(a, l) if l > y else p)
        G.append((y, g))
    m = (4, 2, 1)[Q]; roof = [(s.H + s.top * math.sin(t), [Vector((p.x, s.H + s.top * math.sin(t), p.z)) for p in (s.raw(a, s.H, s.top * (1 - math.cos(t))) for a in A)]) for t in (i * math.pi / 2 / m for i in range(1, m + 1))]
    F, B = s.rows[0][2], s.rows[0][3]
    def lay(q, col, mat, up=0):
        c_ = sum((Vector(p) for p in q), Vector()) / len(q)
        if len({(round(p[0], 4), round(p[1], 4), round(p[2], 4)) for p in q}) < 3: return
        inside = (0, c_.y - up, max(min(F + 1, (F + B) / 2), min(max(B - 1, (F + B) / 2), c_.z)))
        k.poly(q, col, mat, inside); k.poly([(-p[0], p[1], p[2]) for p in q], col, mat, inside)
    top = roofpaint or paint(s.H - .01)
    for (ya, ga), (yb, gb) in zip(G + roof[:-1], G[1:] + roof):
        col, mat = paint((ya + yb) / 2) if yb <= s.H + 1e-6 else top
        for i in range(len(A) - 1): lay([ga[i], ga[i + 1], gb[i + 1], gb[i]], *(tail[1:] if tail and A[i] >= 3 - 1e-6 and yb <= tail[0] + 1e-6 else (col, mat)), .05 if ya >= s.H - 1e-6 else 0)
    g = roof[-1][1]; X = (3, 2, 1)[Q]; ends = [p.z for a, p in zip(A, g) if a <= 1], [p.z for a, p in zip(A, g) if a >= 4]; soft = lambda z: max(0, min(1, (z - max(ends[0])) / .5, (min(ends[1]) - z) / .5)); P = lambda p, t: Vector((p.x * t, p.y + s.crown * (1 - (p.x * t / max(.1, g[len(g) // 2].x)) ** 2) * soft(p.z), p.z))
    for p, q in zip(g, g[1:]): [lay([P(p, i / X), P(p, (i + 1) / X), P(q, (i + 1) / X), P(q, i / X)], *top, 1) for i in range(X)]
    if Q < 2:                   # rolled lips of the wheel arches
        for q in s.wheels:
            N = (16, 8)[Q]; lip = [s.raw(s.along(q + math.sin(t) * s.arch, s.R + math.cos(t) * s.arch), max(y0, s.R + math.cos(t) * s.arch)) for t in (math.radians(100) * (2 * i / N - 1) for i in range(N + 1))]
            for e in (-1, 1): _rod3(k, [(e * (p.x + .002), p.y, p.z) for p in lip], .022, TRIM, "soft", 6)
def _pane(k, s, way, u0, u1, y0, y1, col, mat, lift=.006, r=.06, tile=0, rake=0, sides=(1, -1), n=(6, 3)):
    """A piece with rounded corners lying on the sheet: way 'f' front x, 'b' back x, 's' side z, 'a' round the corner, from the middle outwards."""
    if way == "s": place = lambda u, y: s.along(u + rake * (y - y0) * (u1 - u) / (u1 - u0), y); size = abs(u1 - u0)
    elif way == "a": place = lambda u, y: u; size = sum((s.raw(u0 + (u1 - u0) * (i + 1) / 12, y0) - s.raw(u0 + (u1 - u0) * i / 12, y0)).length for i in range(12))
    else: place = lambda u, y: s.across(u, y, way == "b"); size = abs(u1 - u0); sides = (1,)
    r = min(r, size * .49, (y1 - y0) * .49); m = (4, 2, 1)[Q]; ends = [r * (1 - math.cos(i * math.pi / 2 / m)) / size for i in range(m)] if Q < 2 and r > .008 else [0]; open_ = way == "a" and u0 == 0
    N = max(1, n[0] // (1, 2, 3)[Q]); T = sorted(set(([0] if open_ else ends) + [1 - t for t in ends] + [i / N for i in range(1, N) if (open_ or i / N > r / size * 1.15) and i / N < 1 - r / size * 1.15])); V = max(1, n[1] // (1, 2, 3)[Q]); G = []
    for t in T:
        d = min(1 if open_ else t, 1 - t) * size; cut = r - math.sqrt(max(0, r * r - (r - d) ** 2)) if d < r and Q < 2 else 0; row = []
        for j in range(V + 1): h = (y0 + cut) + (y1 - y0 - 2 * cut) * j / V; row.append((s.point(place(u0 + (u1 - u0) * t, h), h, lift), s.normal(place(u0 + (u1 - u0) * t, h), h), (t, (h - y0) / (y1 - y0))))
        G.append(row)
    start = _count(k, mat); seen = {}
    for e in sides:
        for a, b in zip(G, G[1:]):
            for j in range(V):
                q = [a[j], b[j], b[j + 1], a[j + 1]]; P = [Vector((p.x * e, p.y, p.z)) for p, _, _ in q]; c = sum(P, Vector()) / 4; o = a[j][1]
                if (P[2] - P[0]).cross(P[3] - P[1]).length < 1e-9: continue
                k.poly(P, col, mat, c - Vector((o.x * e, o.y, o.z)))
                for p, (_, _, uv) in zip(P, q): seen[tuple(round(v, 3) for v in p)] = uv
    if tile: _tile(k, mat, start, tile, lambda p: (lambda q: (q[0] if way != "f" else 1 - q[0], q[1] * .97 + .015))(seen.get(tuple(round(v, 3) for v in p), (.5, .5))))
def _hem(k, s, a1, prof, col, mat, rear=False):
    """A strip with a face of its own, wrapped round the nose or tail: bumpers, sun visor, steps. prof = [(out, y)]."""
    n = (18, 8, 4)[Q]; A = [a1 * (2 * i / n - 1) for i in range(n + 1)]; A = [5 + a for a in A] if rear else A; R = []
    for a in A: R.append([(lambda m: Vector((p.x, y, p.z)) + m * o)(Vector((v.x, 0, v.z)).normalized()) for o, y in prof for p, v in ((s.point(a, y), s.normal(a, y)),)])
    y = sum(q[1] for q in prof) / len(prof); c = lambda a: s.point(a, y) - s.normal(a, y) * .25
    for a, p, q in zip(A, R, R[1:]): [k.poly([p[j], p[j + 1], q[j + 1], q[j]], col, mat, c(a)) for j in range(len(prof) - 1)]
    if Q < 2: k.poly(R[0], col, mat, c(0 if not rear else 5)); k.poly(R[-1], col, mat, c(0 if not rear else 5))
def _wheel(k, x, z, r=.5, w=.28, steer=False, twin=False):
    """Lorry wheel: steel disc with hand holes, ring of nuts and hub; hollow at the back, domed in front."""
    e = 1 if x > 0 else -1; tyre(k, x, r, z, r, w, "#9aa2a4", 0)
    if Q == 2: return
    if twin: lathe(k, (x - e * w * 1.12, r, z), [(-w * .46, r * .62), (-w * .46, r * .92), (-w * .34, r), (w * .34, r), (w * .46, r * .92), (w * .46, r * .62)], RUBBER, 24)
    h, m = w / 2, r * .64; f = lambda pr, c, n=26, mat="gloss", at=(0, 0): lathe(k, (x, r + at[0], z + at[1]), [(a * e, b) for a, b in pr], c, n, mat=mat)
    f([(h * 1.02, m), (h * 1.05, m * .95), (h * .62, m * .90)], "#dfe3e3")
    d = [(h * .55, .90), (h * .62, .74), (h * .98, .62), (h * .98, .46), (h * 1.16, .42), (h * 1.24, .30), (h * 1.26, 0)] if steer else [(h * .50, .90), (h * .10, .76), (h * .02, .60), (h * .02, .46), (h * .72, .40), (h * .86, .28), (h * .88, 0)]
    f([(a, b * m) for a, b in d], "#dfe3e3"); level = h * .98 if steer else h * .02
    for i in range((10, 0)[Q]): t = i * math.tau / 10; f([(level, .017), (level + .03, .016), (level + .034, 0)], "#8d9698", 9, at=(math.cos(t) * m * .54, math.sin(t) * m * .54))
    for i in range((8, 0)[Q]): t = (i + .5) * math.tau / 8; b = h * (.80 if steer else .08); f([(b, .030), (b + .012, .028), (b + .010, 0)], "#17191a", 9, "soft", (math.cos(t) * m * .70, math.sin(t) * m * .70))
def _mudguard(k, x, z, r, w, c=TRIM):
    n = (14, 6, 3)[Q]; a = [math.pi * (.04 + .92 * i / n) for i in range(n + 1)]; P = lambda t, e, g: (x + e * w / 2, .5 + math.sin(t) * (r + g), z + math.cos(t) * (r + g))
    for p, q in zip(a, a[1:]): m = (x, .5, z); k.poly([P(p, -1, .03), P(p, 1, .03), P(q, 1, .03), P(q, -1, .03)], c, "soft", m); k.poly([P(p, -1, 0), P(p, 1, 0), P(q, 1, 0), P(q, -1, 0)], c, "soft", (x, .5 + math.sin(p) * 9, z + math.cos(p) * 9)); [k.poly([P(p, e, -.03), P(p, e, .03), P(q, e, .03), P(q, e, -.03)], c, "soft", m) for e in (-1, 1)]
def _mirror(k, s, x, y, z, root, h=.46):
    """Tall door mirror and the wide-angle one under it, on two bent arms."""
    for e in (-1, 1):
        rbox(k, (e * x, y, z), (.21, h, .13), GLOSSB, .055, "gloss"); rbox(k, (e * x, y, z + .066), (.165, h - .07, .008), "#9fb4bd", .003, "glass")
        if Q == 2: continue
        rbox(k, (e * x, y - h / 2 - .13, z), (.20, .19, .12), GLOSSB, .05, "gloss"); rbox(k, (e * x, y - h / 2 - .13, z + .061), (.155, .14, .008), "#9fb4bd", .003, "glass")
        for v, t in ((y + h * .32, .16), (y - h * .36, -.04)): p = s.point(s.along(root, v + t), v + t); _rod3(k, [(e * (p.x - .01), v + t, root), (e * (p.x + .10), v + t * .9, root - .03), (e * (x - .07), v, z)], .017, GLOSSB, "gloss", 6)
def _wipers(k, s, spots, y, reach, lean):
    if Q: return
    for x in spots:
        P = lambda u, v, o: s.point(s.across(u, v), v, o); _rod3(k, [P(x, y - .06, .02), P(x + lean * .5, y + reach * .45, .045), P(x + lean, y + reach * .8, .03)], .010, "#101213", "soft", 5); _rod3(k, [P(x + lean * (.35 + .75 * t), y + reach * (.25 + .85 * t), .026) for t in (0, .25, .5, .75, 1)], .011, "#101213", "soft", 4)
def _gaps(k, s, ways, w=.011): [_seam(k, s, way, w, "#0c0d0e", "soft", .002, sides) for way, sides in ways] if Q == 0 else None
def _run(a, b, n=10): return [a + (b - a) * i / n for i in range(n + 1)]
def _door(k, s, z0, z1, y0, y1, hinge=1, sides=(1, -1)):
    """Shut lines, pull handle and lock of a door."""
    if Q: return
    _gaps(k, s, [([(s.along(z0, y), y) for y in _run(y0, y1, 12)], sides), ([(s.along(z1, y), y) for y in _run(y0, y1, 12)], sides), ([(s.along(z, y0), y0) for z in _run(z0, z1)], sides), ([(s.along(z, y1), y1) for z in _run(z0, z1)], sides)])
    z = z1 - .22; y = y0 + .42; _pane(k, s, "s", z - .12, z + .12, y - .05, y + .05, "#101314", "soft", .004, .04, sides=sides)
    for e in sides: p = s.point(s.along(z, y), y); _rod3(k, [(e * (p.x + o), y + .015, z + u) for u, o in ((-.11, .0), (-.08, .035), (.08, .035), (.11, .0))], .014, WHITE, "tint", 6)
def _cab(k, crew=False, grille=CHROME):
    """Forward-control cab: one curved skin, wrapped windscreen, lamps let into the corners, visor, steps and mirrors."""
    b = -1.30 if crew else -2.26; T = (WHITE, "tint")
    s = _Box([(.50, 1.13, -4.13, b, .27, .05), (.95, 1.155, -4.20, b, .29, .05), (1.5, 1.165, -4.225, b, .30, .05), (1.85, 1.165, -4.18, b, .30, .05), (2.6, 1.14, -4.0, b, .28, .06), (2.88, 1.115, -3.92, b, .27, .07)], .10, .01, (-3.05,), .60, .5, .15, .03); k.skin = s
    _shell(k, s, (), lambda y: T); k.box((0, .74, (b - 3.9) / 2), (1.5, .44, b + 3.7), "#17191a", "soft", bottom=True)
    # Windscreen in its rubber, tinted across the top, and the visor over it.
    _pane(k, s, "a", 0, 1.50, 1.76, 2.70, "#0f1112", "soft", .008, .10, n=(12, 5)); _pane(k, s, "a", 0, 1.44, 1.81, 2.65, GLASSY, "glass", .016, .08, n=(12, 5))
    _hem(k, s, 1.42, [(0, 2.70), (.13, 2.68), (.155, 2.715), (.13, 2.75), (.02, 2.86), (0, 2.87)], GLOSSB, "gloss")
    for z0, z1, rake in ((-3.70, -2.60, .16),) + (((-2.28, -1.50, 0),) if crew else ()): _pane(k, s, "s", z0 - .05, z1 + .05, 1.77, 2.68, "#0f1112", "soft", .006, .10, rake=rake, n=(4, 4)); _pane(k, s, "s", z0, z1, 1.82, 2.63, GLASSY, "glass", .012, .08, rake=rake, n=(4, 4))
    if Q == 0: _seam(k, s, [(s.along(-3.42, y), y) for y in _run(1.84, 2.62, 5)], .022, "#0f1112", "soft", .014)
    _door(k, s, -3.80, -2.42, 1.16, 2.78); _door(k, s, -2.34, -1.42, .72, 2.78) if crew else None
    # Grille with bars, badge above, lamps wrapped round the corners.
    _pane(k, s, "f", -.80, .80, 1.17, 1.62, "#101314", "soft", .006, .07); _hem(k, s, .86, [(0, .90), (.02, .90), (.02, 1.10), (0, 1.10)], "#101314", "soft")
    for i in range((5, 3, 1)[Q]):
        y = 1.215 + i * (.36 / (4, 2, 1)[Q]) if Q < 2 else 1.4; _rod3(k, [s.point(s.across(x, y), y, .014) for x in _run(-.76, .76, (10, 4, 2)[Q])], .017, grille, "gloss", 6, .8)
    if Q == 0: _rod3(k, [s.point(s.across(x, 1.69), 1.69, .008) for x in _run(-.30, .30, 6)], .012, CHROME, "gloss", 6); p = s.point(0, 1.69, .008); lathe(k, (0, 1.69, p.z), [(.03, .062), (-.012, .062), (-.02, .05), (-.022, 0)], CHROME, 20, "z", "gloss")
    _pane(k, s, "a", .70, 1.90, .87, 1.14, "#101314", "gloss", .006, .05, n=(8, 3)); _pane(k, s, "a", .74, 1.24, .90, 1.11, LENS, "lit", .014, .04, 2, n=(6, 3)); _pane(k, s, "a", 1.32, 1.76, .92, 1.09, AMBER, "gloss", .014, .035, n=(5, 2))
    # Bumper in body colour with a dark apron, fog lamps, steps, plate.
    _hem(k, s, 1.93, [(0, .50), (.05, .49), (.085, .56), (.095, .68), (.08, .82), (.03, .855), (0, .86)], *T); _hem(k, s, 1.88, [(0, .36), (.03, .36), (.07, .42), (.075, .52), (0, .53)], TRIM, "soft"); f = s.point(0, .68).z
    rbox(k, (0, .665, f - .10), (.54, .13, .016), "#f4f2ea", .005, "gloss")
    if Q < 2:
        for e in (-1, 1):
            p = s.point(s.across(.70, .67), .67, .085); _lamp(k, e * .70, .67, p.z + .012, .062, -1, GLOSSB)
            rbox(k, (e * 1.12, .44, -3.80), (.16, .06, .24), "#8d9698", .02, "gloss"); p = s.point(s.along(-2.34, 1.9), 1.9); q = lambda y, o, z=-2.33: (e * (p.x + o), y, z); _rod3(k, [q(1.25, 0), q(1.29, .055), q(2.36, .055), q(2.40, -.005)], .017, CHROME, "gloss", 7) if not crew else None
            [_pane(k, s, "s", z, z + .11, 1.24, 1.29, AMBER, "lit", .010, .02, sides=(e,), n=(1, 1)) for z in (-2.36,)] if Q == 0 and not crew else None
        for x in (-.62, -.21, .21, .62): p = s.raw(s.across(x, 2.88), 2.88); rbox(k, (x, 3.0, p.z + .10), (.13, .045, .08), AMBER, .02, "lit") if not crew else None
    _wipers(k, s, (-.88, -.18), 1.82, .52, .58); _mirror(k, s, 1.42, 2.30, -4.02, -3.78); _wheel(k, -.99, -3.05, steer=True); _wheel(k, .99, -3.05, steer=True); return s
def _tank(k, x, y, z, r, l, col="#aab2b4", straps=True):
    """Round tank lying along the frame, with straps and a cap."""
    lathe(k, (x, y, z), [(-l / 2, 0), (-l / 2, r * .86), (-l / 2 + .03, r * .97), (-l / 2 + .06, r), (l / 2 - .06, r), (l / 2 - .03, r * .97), (l / 2, r * .86), (l / 2, 0)], col, 24, "z", "gloss")
    if straps and Q < 2: [lathe(k, (x, y, z + u * l), [(-.025, r), (-.025, r + .012), (.025, r + .012), (.025, r)], "#5d6568", 24, "z", "gloss") for u in (-.28, .28)]
def _chassis(k, back, axles, guard=True):
    rear = [z for z in axles if z > -2]; first, last = min(rear), max(rear)
    for e in (-1, 1): rbox(k, (e * .42, .90, (back - 4) / 2 + .1), (.10, .24, back + 3.6), TRIM, .02)
    for z in rear:
        [_wheel(k, e * .99, z, twin=True) for e in (-1, 1)]
        if Q < 2: branch(k, (-.9, .5, z), (.9, .5, z), .07, TRIM, 6, "soft"); lathe(k, (0, .5, z), [(-.2, 0), (-.16, .14), (0, .2), (.16, .14), (.2, 0)], TRIM, 14)
    if Q == 2: [rbox(k, (e * .86, .66, (-2.3 + first - .6) / 2), (.44, .46, first + 1.5), "#3b4144", .06) for e in (-1, 1)]; return
    a, b = -2.12, first - .68; m = (a + b) / 2
    # Between the axles: fuel tank with its cap, batteries, air bottles, and the side guard.
    l = min(1.25, (b - a) * .72); _tank(k, .84, .68, a + .1 + l / 2, .285, l); lathe(k, (.98, .90, a + .32), [(0, .05), (.06, .05), (.07, .035), (.07, 0)], "#17191a", 14, "y"); rbox(k, (-.86, .68, a + .42), (.44, .46, .68), "#33393c", .045); rbox(k, (-1.085, .68, a + .42), (.02, .34, .56), "#454d51", .008)
    _tank(k, -.92, .74, a + 1.12, .14, .52, "#3b4144", False); _tank(k, -.92, .46, a + 1.12, .12, .52, "#3b4144", False)
    if guard and b - (a + l + .2) > .35:
        z0, z1 = a + l + .22, b
        for e in (-1, 1): [rbox(k, (e * 1.13, y, (z0 + z1) / 2), (.03, .11, z1 - z0), ALU, .012, "gloss") for y in (.50, .76)]; [rbox(k, (e * 1.10, .74, z), (.04, .62, .05), TRIM, .01) for z in (z0 + .12, z1 - .12)]
    for z in rear:
        for e in (-1, 1): _mudguard(k, e * .97, z, .56, .56)
def _tail(k, back):
    """Rear beam with round lamps in a panel, reflectors, mud flaps and plate."""
    rbox(k, (0, .60, back - .04), (2.30, .16, .12), TRIM, .03); 
    if Q < 2: [rbox(k, (x, .60, back + .024), (.24, .10, .008), "#c8281f" if i % 2 else "#e9dc9a", .002, "gloss") for i, x in enumerate(-1.0 + .25 * j for j in range(9)) if abs(x) > .3]
    for e in (-1, 1):
        rbox(k, (e * .83, .84, back), (.60, .20, .07), "#17191a", .03)
        if Q == 2: rbox(k, (e * .85, .84, back + .03), (.4, .15, .03), REDLENS, .02, "gloss"); continue
        _lamp(k, e * 1.03, .84, back + .005, .068, 1, "#5d6568", REDLENS, "gloss"); _lamp(k, e * .86, .84, back + .005, .058, 1, "#5d6568", REDLENS, "gloss"); m = _count(k, "gloss"); lathe(k, (e * .70, .84, back), [(.03, .062), (.046, .058), (.054, .03), (.056, 0)], AMBER, 18, "z", "gloss"); rbox(k, (e * .59, .84, back + .035), (.06, .13, .02), "#f4f2ea", .01, "gloss")
        rbox(k, (e * .97, .40, back - .20), (.52, .46, .018), RUBBER, .005); rbox(k, (e * .97, .22, back - .188), (.40, .06, .006), "#d9d6cb", .002)
    if Q < 2: rbox(k, (0, .82, back + .025), (.52, .12, .014), "#f0c94a", .004, "gloss")
def _van_box(k, z0, z1, y0, y1, w=1.2, tape=True, skin=CREAM, shutter=False):
    """Insulated body: rolled front corners, aluminium edges and rails, reflective tape, lamps and working doors."""
    s = _Box([(y0, w, z0, z1, .13, .03), (y1 - .07, w, z0, z1, .13, .03)], .02, .0, top=.07, crown=.02); _shell(k, s, (y0 + .17,), lambda y: (WHITE, "tint") if y < y0 + .17 else (skin, "gloss"), step=(1, 3, 9)); m, l, h = (z0 + z1) / 2, z1 - z0, y1 - y0
    for e in (-1, 1):
        rbox(k, (e * (w - .004), y1 - .075, m + .08), (.045, .085, l - .16), ALU, .018, "gloss"); rbox(k, (e * (w - .002), y0 + .02, m + .08), (.05, .085, l - .14), ALU, .018, "gloss"); rbox(k, (e * (w - .03), (y0 + y1) / 2, z1 - .02), (.085, h - .04, .075), ALU, .02, "gloss")
        if Q < 2: n = int(l / .62); [rbox(k, (e * (w + .003), y0 + .215, z0 + .42 + (i + .5) * (l - .6) / n), (.006, .05, (l - .6) / n * .93), "#ece6c4", .001, "gloss") for i in range(n)]
        if Q == 0:
            for z in _run(z0 + .20, z1 - .14, max(2, int(l / .95))): rbox(k, (e * (w + .002), (y0 + y1) / 2 + .05, z), (.010, h - .34, .028), "#dcd8cc", .004, "gloss")
            for i in range(int(l / 1.4)): rbox(k, (e * (w + .02), y0 + .10, z0 + .7 + i * 1.4), (.02, .05, .11), AMBER, .009, "lit")
        rbox(k, (e * (w - .16), y1 - .07, z1 + .012), (.13, .05, .02), REDLENS, .008, "gloss")
    if Q == 2: return s
    if shutter:
        n = (12, 6)[Q]; H = (h - .42) / n; [_slat(k, (0, y0 + .16 + (i + .5) * H, z1 + .006), w * 2 - .26, H, "#d9d6cb") for i in range(n)]; rbox(k, (0, y0 + .13, z1 + .02), (w * 2 - .24, .07, .035), "#8d9596", .012, "gloss"); rbox(k, (0, y0 + .20, z1 + .045), (.34, .035, .03), CHROME, .012, "gloss"); rbox(k, (0, y1 - .17, z1 + .02), (w * 2 - .16, .13, .05), ALU, .02, "gloss")
    else:
        for e in (-1, 1):
            rbox(k, (e * (w / 2 - .02), (y0 + y1) / 2, z1 + .008), (w - .11, h - .16, .03), skin, .015, "gloss")
            for u in (.24, w - .24):
                pipe(k, [(e * u, y0 + .05, z1 + .055), (e * u, y1 - .05, z1 + .055)], .019, CHROME, 8, "gloss"); [rbox(k, (e * u, y, z1 + .04), (.085, .07, .05), "#8d9596", .012, "gloss") for y in (y0 + .10, y0 + h * .36, y1 - .10)]; rbox(k, (e * (u - .10), y0 + h * .27, z1 + .062), (.26, .034, .022), CHROME, .01, "gloss")
            [rbox(k, (e * (w - .10), y0 + h * t, z1 + .03), (.17, .07, .028), "#8d9596", .01, "gloss") for t in (.12, .38, .64, .90)]
        rbox(k, (0, (y0 + y1) / 2, z1 + .012), (.016, h - .16, .034), "#17191a", .002)
        if Q == 0: n = 10; [rbox(k, (e * (.12 + i * .1), y0 + .06, z1 + .026), (.092, .045, .004), "#c8281f" if i % 2 else "#e9e7df", .001, "gloss") for e in (-1, 1) for i in range(n)]
    return s
def _slat(k, at, w, h, col, turn=0):
    """One slat of a roller shutter, bowed outwards."""
    n = (3, 1)[Q > 0]; e = Vector((math.sin(turn), 0, math.cos(turn))); a = Vector((math.cos(turn), 0, -math.sin(turn))); P = lambda t, u: Vector(at) + a * u * w / 2 + Vector((0, (t - .5) * h, 0)) + e * (.010 * math.sin(math.pi * t) + .004); [k.poly([P(i / n, -1), P(i / n, 1), P((i + 1) / n, 1), P((i + 1) / n, -1)], col if i or n == 1 else mul(rgb(col), .84), "gloss", Vector(at) - e) for i in range(n)]
def _spoiler(k, y, x=.98, z1=-2.36):
    """Wind deflector swept from the cab roof to the top of the body."""
    s = _Box([(2.96, x + .06, -3.70, z1, .30, .06), (3.12, x + .04, -3.52, z1, .30, .06), (y - .22, x, -3.10, z1, .26, .06), (y - .07, x - .03, -2.90, z1, .24, .06)], .22, .0, top=.07, crown=.02); _shell(k, s, (), lambda q: (WHITE, "tint"))
def _boxtruck():
    k = Kit("boxtruck"); _cab(k); _chassis(k, 2.0, (-3.05, .85)); _tail(k, 2.0); _spoiler(k, 3.44); _van_box(k, -2.16, 1.98, 1.03, 3.46, 1.18, shutter=True); return k
def _tipper():
    k = Kit("tipper"); _cab(k); _chassis(k, 2.0, (-3.05, .85)); _tail(k, 2.0); c = "tint"; half = 1.14
    # Steel skip: sloping floor edge, pressed ribs, rolled rims, a hood over the cab.
    profile(k, [(-2.16, 1.16), (-2.16, 2.52), (-3.36, 3.17), (-3.36, 3.25), (-2.06, 2.62), (-2.06, 1.16)], half, WHITE, .02, c); rbox(k, (0, 1.17, -.03), (2.20, .12, 4.1), WHITE, .03, c); rbox(k, (0, 1.80, 2.0), (2.26, 1.24, .07), WHITE, .02, c)
    if Q < 2: [rbox(k, (x, 1.80, 2.045), (.09, 1.16, .06), WHITE, .02, c) for x in (-1.04, -.52, 0, .52, 1.04)]; [rbox(k, (0, y, 2.045), (2.2, .08, .05), WHITE, .02, c) for y in (1.24, 2.38)]; _rod3(k, [(-1.12, 2.46, 2.06), (1.12, 2.46, 2.06)], .035, "#8d9596", "gloss", 8); [rbox(k, (e * .5, 3.06, -2.98), (.07, .05, .8), WHITE, .02, c) for e in ()]
    for e in (-1, 1):
        rbox(k, (e * 1.10, 1.80, -.05), (.06, 1.30, 4.16), WHITE, .02, c); _rod3(k, [(e * 1.13, 2.47, -2.12), (e * 1.13, 2.47, 2.04)], .062, WHITE, c, 10); rbox(k, (e * 1.145, 1.22, -.05), (.07, .13, 4.16), WHITE, .03, c)
        for i in range(6): profile(k, [(z, y) for z, y in ((-1.98 + i * .78, 1.2), (-1.98 + i * .78 + .05, 1.2), (-1.98 + i * .78 + .05, 2.44), (-1.98 + i * .78, 2.44))], .045, WHITE, .02, c, x=e * 1.145)
        if Q < 2: [rbox(k, (e * 1.192, 1.22, -1.8 + i * .5), (.006, .05, .44), "#e9dc9a", .001, "gloss") for i in range(8)]; _rod3(k, [(e * .5, .95, -1.6), (e * .5, 1.14, -1.2)], .06, "#8d9596", "gloss", 8)
    n = (14, 7, 3)[Q]; H = lambda i, j: 2.10 + .46 * math.sin(math.pi * i / n) * math.sin(math.pi * j / n) + (.06 * math.sin(i * 2.3 + j * 3.1) + .03 * math.sin(i * 5.1 - j * 4.3) if 0 < i < n and 0 < j < n else 0); P = lambda i, j: (-1.08 + 2.16 * i / n, H(i, j), -2.06 + 4.02 * j / n)
    for i in range(n):
        for j in range(n): k.poly([P(i, j), P(i, j + 1), P(i + 1, j + 1), P(i + 1, j)], mul(rgb("#8a7a63"), .82 + .3 * ((i * 7 + j * 5 + i * j) % 5) / 4), "soft", (0, -9, 0))
    if Q == 0:
        for i in range(46): a, b = (i * .618) % 1, (i * .381 + .13) % 1; u, v = .08 + a * .84, .06 + b * .88; q = H(u * n, v * n); r = .05 + .06 * ((i * 7) % 5) / 4; rbox(k, (-1.08 + 2.16 * u, q + r * .2, -2.06 + 4.02 * v), (r * 2, r * 1.4, r * 1.7), mul(rgb("#968871"), .85 + .3 * ((i * 3) % 4) / 3), r * .5, "soft", i * 1.3)
    return k
def _lorry():
    k = Kit("lorry"); _cab(k); _chassis(k, 4.2, (-3.05, 2.0, 3.12)); _tail(k, 4.2); _spoiler(k, 3.62); s = _van_box(k, -1.82, 4.18, 1.04, 3.64)
    if Q < 2:                   # cooling unit on the front wall and the stack behind the cab
        rbox(k, (0, 1.75, -2.02), (1.5, .9, .34), "#dfe2df", .06, "gloss"); [_rod3(k, [(e * .98, .95, -2.05), (e * .98, 2.86, -2.05), (e * 1.0, 3.0, -2.0)], .055, CHROME, "gloss", 10) for e in (1,)]
    return k
def _tanker():
    k = Kit("tanker"); _cab(k); _chassis(k, 4.2, (-3.05, 2.0, 3.12)); _tail(k, 4.2); R = 1.13
    lathe(k, (0, 2.24, 1.16), [(-3.16, 0), (-3.13, .45), (-3.03, .80), (-2.88, 1.02), (-2.70, 1.11), (-2.60, R), (2.60, R), (2.70, 1.11), (2.88, 1.02), (3.03, .80), (3.13, .45), (3.16, 0)], "#e6eaea", 44, "z", "gloss")
    for z in (-1.40, -.45, .55, 1.55, 2.55, 3.65): b = z in (-1.40, 3.65); w = .07 if b else .03; lathe(k, (0, 2.24, z), [(-w, R), (-w * .7, R + .035), (w * .7, R + .035), (w, R)], WHITE if b else "#aab2b4", 44, "z", "tint" if b else "gloss")
    for e in (-1, 1):
        profile(k, [(-1.7, 1.10), (4.0, 1.10), (4.0, 1.22), (-1.7, 1.22)], .10, TRIM, .03, "soft", x=e * .62)
        if Q == 2: continue
        # painted belt, hose tubes, walkway rail
        m = (10, 5)[Q]; T = lambda t: Vector((e * math.cos(t) * (R + .006), 2.24 + math.sin(t) * (R + .006), 0)); [k.poly([T(a) + Vector((0, 0, -1.36)), T(b) + Vector((0, 0, -1.36)), T(b) + Vector((0, 0, 3.61)), T(a) + Vector((0, 0, 3.61))], WHITE, "tint", (0, 2.24, 1)) for a, b in zip(_run(-.34, -.06, m), _run(-.34, -.06, m)[1:])]
        _tank(k, e * 1.04, 1.16, 1.2, .10, 5.2, ALU); rail = [(e * .44, 3.30, -1.5), (e * .44, 3.62, -1.38), (e * .44, 3.62, 3.7), (e * .44, 3.30, 3.82)]; _rod3(k, rail, .02, CHROME, "gloss", 7); [_rod3(k, [(e * .44, 3.30, z), (e * .44, 3.62, z)], .016, CHROME, "gloss", 6) for z in (-.2, 1.1, 2.4)]
        rbox(k, (e * 1.10, .74, .85), (.10, .46, .50), "#c4cacc", .03, "gloss"); [lathe(k, (e * 1.14, .74, z), [(0, .07), (e * .06, .07), (e * .075, .05), (e * .075, 0)], CHROME, 14, "x", "gloss") for z in (.72, .98)]
        rbox(k, (e * 1.135, 2.24, -1.02), (.02, .34, .42), "#d9632f", .01, "gloss"); rbox(k, (e * 1.146, 2.24, -1.02), (.006, .02, .40), "#17191a", .001)
    rbox(k, (0, 3.36, 1.15), (.80, .035, 5.1), "#8d9596", .012)
    if Q < 2:
        for z in (-.7, 1.15, 3.0): lathe(k, (0, 3.36, z), [(0, .30), (.10, .30), (.12, .33), (.15, .33), (.18, .24), (.20, .08), (.20, 0)], "#c4cacc", 24, "y", "gloss"); [rbox(k, (math.cos(t) * .31, 3.49, z + math.sin(t) * .31), (.05, .05, .05), "#8d9596", .015, "gloss") for t in _run(0, math.tau, 6)[:-1]]
        [_rod3(k, [(x, .92, 4.44), (x, 3.30, 4.44), (x, 3.66, 4.25), (x, 3.66, 3.8)], .021, CHROME, "gloss", 7) for x in (-.22, .22)]; [_rod3(k, [(-.22, 1.05 + i * .29, 4.44), (.22, 1.05 + i * .29, 4.44)], .015, CHROME, "gloss", 5) for i in range(9)]
        rbox(k, (.72, 1.12, 4.24), (.42, .30, .02), "#d9632f", .01, "gloss"); rbox(k, (.72, 1.12, 4.252), (.40, .018, .006), "#17191a", .001); [rbox(k, (x, 1.02, 4.21), (.05, .50, .04), TRIM, .01) for x in (.60, .84)]
    return k
def _fire():
    k = Kit("fire"); c = _cab(k, True, "#dfe3e3"); _chassis(k, 4.2, (-3.05, 2.5), False); _tail(k, 4.24); W = 1.17; T = (WHITE, "tint"); PALE = "#f3f1e8"
    s = _Box([(.62, W, -1.24, 4.22, .06, .10), (2.92, W, -1.24, 4.22, .06, .10)], .0, .01, (2.5,), .62, top=.08, crown=.01); _shell(k, s, (1.17, 1.34), lambda y: (PALE, "gloss") if 1.17 < y < 1.34 else T, ("#aab2b4", "gloss"))
    _pane(k, c, "s", -4.0, -1.36, 1.44, 1.60, PALE, "gloss", .005, .01, n=(8, 1)); _pane(k, c, "s", -3.95, -1.36, 1.365, 1.405, "#f2c21e", "gloss", .005, .005, n=(8, 1)); _pane(k, s, "s", -1.16, 4.1, 1.08, 1.13, "#f2c21e", "gloss", .005, .005, n=(1, 1))
    # Lockers behind bright roller shutters.
    for z0, z1, y0 in ((-1.10, .10, .70), (.24, 1.74, .70), (1.88, 3.12, 1.42), (3.26, 4.04, .70)):
        for e in (-1, 1):
            m, w = (z0 + z1) / 2, z1 - z0; rbox(k, (e * (W + .004), (y0 + 2.86) / 2, m), (.035, 2.86 - y0, w), ALU, .012, "gloss"); n = (int((2.70 - y0) / .125), int((2.70 - y0) / .3), 1)[Q]; h = (2.70 - y0) / n
            if Q < 2: [_slat(k, (e * (W + .021), y0 + .05 + (i + .5) * h, m), w - .11, h, "#e0e4e4", e * math.pi / 2) for i in range(n)]; rbox(k, (e * (W + .045), y0 + .12, m), (.03, .045, w - .2), CHROME, .014, "gloss"); rbox(k, (e * (W + .02), 2.81, m), (.05, .09, w), "#8d9596", .025, "gloss")
    # Roof: rail, ladder on its frame, monitor; blue lights over the cab.
    _hem(k, c, .98, [(0, 2.88), (0, 2.88)], *T) if False else None
    for e in (-1, 1): _rod3(k, [(e * 1.06, 3.0, -1.1), (e * 1.06, 3.14, -1.0), (e * 1.06, 3.14, 4.0), (e * 1.06, 3.0, 4.1)], .026, CHROME, "gloss", 7)
    for y, x, z0, z1 in ((3.24, .40, -1.6, 4.35), (3.36, .32, -1.2, 4.35)):
        for e in (-1, 1): rbox(k, (e * x, y, (z0 + z1) / 2), (.045, .10, z1 - z0), "#e2e6e6", .015, "gloss")
        if Q < 2: [_rod3(k, [(-x, y, z), (x, y, z)], .019, "#c4cacc", "gloss", 6) for z in _run(z0 + .15, z1 - .15, (18, 9)[Q])]
    if Q < 2: [rbox(k, (0, 3.10, z), (1.2, .06, .08), "#8d9596", .02, "gloss") for z in (-.6, 1.6, 3.8)]; lathe(k, (.80, 3.02, 1.4), [(0, .14), (.12, .14), (.16, .08), (.24, .08), (.24, 0)], "#c8281f", 16, "y", "gloss"); _rod3(k, [(.80, 3.26, 1.5), (.80, 3.34, 1.2), (.80, 3.36, .7)], .055, CHROME, "gloss", 10)
    rbox(k, (0, 3.115, -3.30), (1.90, .06, .36), "#17191a", .025)
    for e in (-1, 1):
        lathe(k, (e * .30, 3.20, -3.30), [(0, .09), (e * .04, .105), (e * .56, .105), (e * .62, .08), (e * .64, 0)], "#3f8fe8", 16, "x", "lit")
        if Q < 2: rbox(k, (e * .52, 1.05, c.point(c.across(.52, 1.05), 1.05).z - .035), (.16, .09, .04), "#3f8fe8", .02, "lit"); lathe(k, (e * 1.02, 3.02, 4.06), [(0, .08), (.10, .08), (.14, .05), (.15, 0)], "#3f8fe8", 16, "y", "lit")
        if Q == 0: q = c.point(c.along(-2.38, 1.9), 1.9); [_rod3(k, [(e * (q.x + o), y, z) for y, o in ((1.30, 0), (1.34, .055), (2.44, .055), (2.48, -.005))], .017, "#f2c21e", "gloss", 7) for z in (-2.38,)]
    if Q == 2: return k
    # Back: chevrons round the pump locker, steps and handrails.
    n = 7
    for e in (-1, 1):
        for i in range(n): y = .98 + i * .27; p = [(e * .60, y), (e * 1.05, y - .30), (e * 1.05, y - .165), (e * .60, y + .135)]; k.poly([(x, max(.95, v), s.point(s.across(x, max(.95, v), True), max(.95, v), .006).z) for x, v in p], "#f2c21e", "gloss", (0, 1.9, 0))
        _rod3(k, [(e * 1.10, 1.2, 4.18), (e * 1.10, 1.25, 4.30), (e * 1.10, 2.6, 4.30), (e * 1.10, 2.65, 4.18)], .018, CHROME, "gloss", 7)
    rbox(k, (0, 1.80, 4.225), (1.10, 1.80, .03), ALU, .012, "gloss"); m = (13, 6)[Q]; [_slat(k, (0, .98 + (i + .5) * 1.62 / m, 4.236), 1.0, 1.62 / m, "#e0e4e4") for i in range(m)]; rbox(k, (0, 1.02, 4.27), (.9, .045, .03), CHROME, .014, "gloss"); rbox(k, (0, .50, 4.36), (2.2, .05, .26), "#8d9596", .02, "gloss")
    return k
def _bus():
    """City bus: one curved shell in two colours, a deep wrapped windscreen, flush dark windows and two glazed doors on the kerb side."""
    k = Kit("bus"); Wh = (-2.52, 2.78); up = "#f1f0e9"
    s = _Box([(.32, 1.225, -4.76, 4.76, .34, .22), (.8, 1.25, -4.85, 4.82, .36, .24), (1.4, 1.25, -4.86, 4.84, .36, .24), (2.2, 1.235, -4.80, 4.82, .35, .24), (2.86, 1.19, -4.68, 4.76, .33, .24)], .13, .04, Wh, .57, .48, .20, .045); k.skin = s
    _shell(k, s, (1.24, 2.84), lambda y: (WHITE, "tint") if y < 1.24 else (up, "gloss"), (up, "gloss"), tail=(2.84, WHITE, "tint")); k.box((0, .62, 0), (1.5, .5, 8.8), "#17191a", "soft", bottom=True); [_wheel(k, e * 1.08, z, .48, .28, z < 0) for e in (-1, 1) for z in Wh]
    # The paint sweeps up over the rear quarter.
    n = (14, 6, 2)[Q]
    for e in (-1, 1):
        for i in range(n): a, b = i / n, (i + 1) / n; z = lambda t: 1.9 + t * 2.74; h = lambda t: 1.235 + 1.605 * t * t * (3 - 2 * t); q = [(z(a), 1.235), (z(b), 1.235), (z(b), min(2.84, h(b))), (z(a), min(2.84, h(a)))]; m = (4, 2, 1)[Q]; [k.poly([(e * p.x, p.y, p.z) for p in (s.point(min(3, s.along(u, v0 + (v1 - v0) * j)), v0 + (v1 - v0) * j, .003) for u, v0, v1, j in ((z(a), 1.235, h(a), c / m), (z(b), 1.235, h(b), c / m), (z(b), 1.235, h(b), (c + 1) / m), (z(a), 1.235, h(a), (c + 1) / m)))], WHITE, "tint", (0, 1.8, z(a))) for c in range(m)]
    # Front: windscreen and number display behind one dark sheet, lamps in the corners, bumper, wipers.
    _pane(k, s, "a", 0, 1.62, 1.10, 2.84, "#0f1112", "soft", .008, .16, n=(12, 6)); _pane(k, s, "a", 0, 1.55, 1.16, 2.46, GLASSY, "glass", .016, .13, n=(12, 5)); _pane(k, s, "f", -.86, .86, 2.52, 2.78, "#191b1c", "soft", .016, .03, n=(8, 1))
    _pane(k, s, "f", -.30, .74, 2.575, 2.725, "#ffb84d", "lit", .022, .02, n=(5, 1)); _pane(k, s, "f", -.76, -.42, 2.575, 2.725, "#ffb84d", "lit", .022, .02, n=(2, 1))
    if Q == 0: _seam(k, s, [(0, y) for y in _run(1.17, 2.45, 6)], .014, "#0f1112", "soft", .018)
    _pane(k, s, "a", .66, 1.72, .70, 1.0, "#101314", "gloss", .006, .10, n=(8, 3)); f = s.point(0, .5).z
    if Q < 2:
        for x in (.80, 1.0): p = s.point(s.across(x, .85), .85); [_lamp(k, e * x, .85, p.z - (.004 if x < .9 else .012), .085, -1) for e in (-1, 1)]
    else: _pane(k, s, "a", .72, 1.3, .76, .94, LENS, "lit", .012, .04, 2)
    _pane(k, s, "a", 1.42, 1.66, .76, .95, AMBER, "gloss", .012, .03, n=(3, 2)); _hem(k, s, 1.95, [(0, .33), (.035, .31), (.06, .36), (.065, .50), (.045, .62), (0, .64)], TRIM, "soft"); _pane(k, s, "f", -.52, .52, .72, .96, "#101314", "soft", .006, .05); rbox(k, (0, .47, f - .075), (.54, .13, .016), "#f4f2ea", .005, "gloss")
    if Q < 2: [_rod3(k, [s.point(s.across(x, y), y, .012) for x in _run(-.48, .48, 6)], .011, CHROME, "gloss", 5) for y in (.78, .84, .90)]
    _wipers(k, s, (-.95, .10), 1.20, .85, .70)
    # Side windows: a dark band with separate panes; the kerb side leaves room for the doors.
    doors = ((-4.28, -3.22), (-.55, .75))
    for e in (-1, 1):
        stops = [-4.12, -3.0, -1.72, -.44, .84, 2.12, 3.40, 4.36] if e > 0 else [-3.10, -1.86, -.64, None, .84, 2.12, 3.40, 4.36]; blocks = [[z for z in stops]] if e > 0 else [[-3.10, -1.86, -.64], [.84, 2.12, 3.40, 4.36]]
        for b in blocks:
            _pane(k, s, "s", b[0], b[-1], 1.42, 2.56, "#0f1112", "soft", .006, .10, sides=(e,), n=(4, 4))
            for z0, z1 in zip(b, b[1:]):
                _pane(k, s, "s", z0 + .045, z1 - .03, 1.48, 2.50, GLASSY, "glass", .013, .07, sides=(e,), n=(2, 4))
                if Q == 0: _seam(k, s, [(s.along(z, 2.20), 2.20) for z in _run(z0 + .06, z1 - .045, 4)], .018, "#0f1112", "soft", .015, (e,)); [_seam(k, s, [(s.along(z, y), y) for y in _run(.62, 1.22, 5)], .008, "#0c0d0e", "soft", .004, (e,)) for z in (z0 + .01,) if abs(z - Wh[0]) > .62 and abs(z - Wh[1]) > .62]
        if Q == 0: _seam(k, s, [(s.along(z, 1.255), 1.255) for z in _run(-4.3, 4.45, 16)], .024, "#c4cacc", "gloss", .005, (e,)) if e > 0 else [_seam(k, s, [(s.along(z, 1.255), 1.255) for z in _run(a, b, 8)], .024, "#c4cacc", "gloss", .005, (e,)) for a, b in ((-3.18, -.60), (.80, 4.45))]; [_pane(k, s, "s", z, z + .12, .66, .71, AMBER, "lit", .012, .02, sides=(e,), n=(1, 1)) for z in (-1.7, 1.3, 3.9)]; 
    for z0, z1 in doors:
        _pane(k, s, "s", z0, z1, .38, 2.62, "#0f1112", "soft", .010, .05, sides=(-1,), n=(3, 5)); m = (z0 + z1) / 2
        for a, b in ((z0 + .05, m - .015), (m + .015, z1 - .05)):
            _pane(k, s, "s", a, b, .44, 2.56, "#2b3033", "gloss", .016, .06, sides=(-1,), n=(1, 5)); _pane(k, s, "s", a + .05, b - .05, .62, 2.48, GLASSY, "glass", .022, .05, sides=(-1,), n=(1, 5))
            if Q == 0: p = [s.point(s.along((a + b) / 2, y), y, o) for y, o in ((1.05, .02), (1.09, .06), (1.75, .06), (1.79, .02))]; _rod3(k, [(-q.x, q.y, q.z) for q in p], .014, "#f2c21e", "gloss", 6)
    _pane(k, s, "s", -3.05, -2.05, 2.62, 2.80, "#191b1c", "soft", .008, .02, sides=(-1,), n=(2, 1)); _pane(k, s, "s", -2.98, -2.2, 2.655, 2.765, "#ffb84d", "lit", .014, .01, sides=(-1,), n=(2, 1))
    # Back: window, engine louvres, stacked round lamps, bumper.
    _pane(k, s, "b", -.98, .98, 1.72, 2.62, "#0f1112", "soft", .008, .12, n=(6, 4)); _pane(k, s, "b", -.92, .92, 1.78, 2.56, GLASSY, "glass", .014, .09, n=(6, 4)); _pane(k, s, "b", -.74, .74, .78, 1.34, "#141617", "gloss", .010, .04, 7, n=(6, 3)); _hem(k, s, .98 if False else 1.95, [(0, .33), (.035, .31), (.06, .36), (.065, .52), (.045, .64), (0, .66)], TRIM, "soft", True)
    if Q == 0: _gaps(k, s, [([(s.across(x, 1.40, True), 1.40) for x in _run(0, .84, 6)], (1, -1)), ([(s.across(.84, y, True), y) for y in _run(.70, 1.40, 6)], (1, -1))])
    b = s.point(5, .5).z; rbox(k, (0, 1.52, s.point(5, 1.52).z + .012), (.54, .13, .016), "#f0c94a", .005, "gloss")
    for e in (-1, 1):
        x = .98
        for y, c, r in ((.84, REDLENS, .075), (1.04, AMBER, .066), (1.24, REDLENS, .075), (2.72, REDLENS, .045)) if Q < 2 else ((1.04, REDLENS, .1),):
            p = s.point(s.across(x, y, True), y)
            if c == AMBER: lathe(k, (e * x, y, p.z - .01), [(0, r * 1.16), (.03, r * 1.12), (.04, r), (.052, r * .5), (.054, 0)], AMBER, 20, "z", "gloss")
            else: _lamp(k, e * x, y, p.z - .012, r, 1, "#5d6568", REDLENS, "gloss")
    # Mirrors hang forward from the roof edge; air conditioning and hatches on top.
    for e in (-1, 1):
        rbox(k, (e * 1.44, 2.12, -4.94), (.20, .40, .13), GLOSSB, .055, "gloss"); rbox(k, (e * 1.44, 2.12, -4.873), (.155, .33, .008), "#9fb4bd", .003, "glass")
        if Q < 2: p = s.point(s.across(1.02, 2.80), 2.80); _rod3(k, [(e * p.x, 2.80, p.z), (e * 1.22, 2.80, -4.78), (e * 1.40, 2.68, -4.93), (e * 1.44, 2.32, -4.95)], .026, GLOSSB, "gloss", 8)
    for z0, z1, w, h in ((.5, 3.0, .84, .20), (-2.7, -1.3, .66, .13)): _shell(k, _Box([(3.04, w, z0, z1, .22, .22), (3.08 + h * .5, w - .03, z0 + .04, z1 - .04, .20, .20)], .05, .05, top=.07, crown=.02), (), lambda y: ("#dfe2df", "gloss"), step=(1, 3, 9))
    if Q == 0: [lathe(k, (0, 3.245, z), [(0, .30), (.03, .30), (.035, .26), (.02, .24), (.02, 0)], "#4a5256", 24, "y") for z in (1.15, 2.35)]; [rbox(k, (x, 3.268, z), (.46, .012, .02) if t else (.02, .012, .46), "#9aa3a5", .003, "gloss") for z in (1.15, 2.35) for x in (0,) for t in (0, 1)]; [rbox(k, (0, 3.12, z), (.62, .06, .62), "#cfd2cd", .03, "gloss") for z in (-.35,)]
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
# ---------------------------------------------------------------- two wheels
# The nose points to -z, like every road vehicle. Riders are placed by CityRiders.cs, which knows where saddle, grips and pedals are.
def _rod(k, pts, r, colour, n=8, mat="gloss"):
    """A tube that stays there when seen from far away, only a little stouter."""
    for a, b in zip(pts, pts[1:]): branch(k, a, b, max(r, (0, .011, .02)[Q]), colour, max(4, n - 2 * Q), mat)
def _hoop(k, at, R, r, colour, n=36, m=8, mat="soft", flat=1, part=(0, 1)):
    """A ring standing upright along the way ahead. part = which piece of the turn, for mudguards."""
    n = (n, n * 5 // 8, n // 3)[Q]; m = (m, 6, 4)[Q]; at = Vector(at); full = part == (0, 1); steps = max(3, round(n * (part[1] - part[0])))
    def P(i, j): a = math.tau * (part[0] + (part[1] - part[0]) * i / steps); b = math.tau * j / m; q = R + math.cos(b) * r; return at + Vector((math.sin(b) * r * flat, math.sin(a) * q, math.cos(a) * q))
    for i in range(steps):
        a = math.tau * (part[0] + (part[1] - part[0]) * (i + .5) / steps); c = at + Vector((0, math.sin(a) * R, math.cos(a) * R))
        for j in range(m): k.poly([P(i, j), P(i, j + 1), P(i + 1, j + 1), P(i + 1, j)], colour, mat, c)
def _blob(k, rows, colour, mat="tint", n=18, power=2.5, x=0, paint=None):
    """Rounded bodywork: rows of (z, lowest, highest, half width) joined into one smooth skin."""
    n = (n, 12, 8)[Q]; fine = []
    for i, (a, b) in enumerate(zip(rows, rows[1:])):
        for t in ((0, .25, .5, .75), (0, .5), (0,))[Q]: fine.append((a[0] + (b[0] - a[0]) * t, *_ease(rows, a, b, a[0] + (b[0] - a[0]) * t)))
    fine.append(rows[-1]); rings = []
    for z, lo, hi, w in fine:
        ring = []
        for j in range(n): a = math.tau * j / n; c, s_ = math.cos(a), math.sin(a); f = lambda v: math.copysign(abs(v) ** (2 / power), v); ring.append(Vector((x + f(c) * w, (lo + hi) / 2 + f(s_) * (hi - lo) / 2, z)))
        rings.append((ring, Vector((x, (lo + hi) / 2, z))))
    for (p, c), (q, d) in zip(rings, rings[1:]):
        for j in range(n):
            f = [p[j], p[(j + 1) % n], q[(j + 1) % n], q[j]]
            if (f[2] - f[0]).cross(f[3] - f[1]).length > 1e-8: k.poly(f, *(paint and paint(sum(f, Vector()) / 4) or (colour, mat)), (c + d) / 2)
    for (ring, c), e in ((rings[0], -1), (rings[-1], 1)): k.poly(ring, colour, mat, c - Vector((0, 0, e)))
def _spokewheel():
    """A bicycle wheel about its own axle, so it can turn."""
    k = Kit("bikewheel"); R = .345; _hoop(k, (0, 0, 0), R - .017, .018, RUBBER, 48); _hoop(k, (0, 0, 0), R - .042, .012, CHROME, 48, 6, "gloss", .9)
    lathe(k, (0, 0, 0), [(-.05, 0), (-.05, .016), (-.035, .026), (-.03, .014), (.03, .014), (.035, .026), (.05, .016), (.05, 0)], CHROME, 12, mat="gloss"); n = (28, 16, 8)[Q]
    for i in range(n):
        a = i * math.tau / n; b = a + (.5, -.5)[i // 2 % 2] * (1 if Q < 2 else 0); e = 1 if i % 2 else -1; branch(k, (e * .033, math.sin(b) * .024, math.cos(b) * .024), (e * .004, math.sin(a) * (R - .045), math.cos(a) * (R - .045)), (.0014, .0022, .005)[Q], "#c9cfd1", 3, "gloss")
    if Q == 0: rbox(k, (0, .16, 0), (.012, .035, .07), "#e08a1e", .004, "gloss")
    return k
def _crank():
    """Chainring, arms and pedals about the bottom bracket."""
    k = Kit("bikecrank"); lathe(k, (.045, 0, 0), [(-.002, .085), (-.002, .1), (.002, .1), (.002, .085), (-.002, .085)], "#7d868a", 28, mat="gloss"); lathe(k, (0, 0, 0), [(-.07, 0), (-.07, .017), (.07, .017), (.07, 0)], "#7d868a", 10, mat="gloss")
    if Q < 2: [branch(k, (.045, 0, 0), (.045, math.sin(i * math.tau / 5) * .088, math.cos(i * math.tau / 5) * .088), .006, "#7d868a", 4, "gloss") for i in range(5)]
    for e in (-1, 1): _rod(k, [(e * .07, 0, 0), (e * .078, e * .17, 0)], .011, CHROME, 6); rbox(k, (e * .125, e * .17, 0), (.09, .02, .075), "#1b1e20", .006)
    return k
def _cycle(racer):
    k = Kit("bicycle"); P = lambda y, z, x=0: (x, y, z); F, B, bb = (.345, -.53), (.345, .50), (.28, .07); steel = "#aeb6b9"; dark = "#1b1e20"
    if racer: seat, head, low, top = (.80, .205), (.80, -.345), (.655, -.305), (.76, .195)
    else: seat, head, low, top = (.74, .185), (.86, -.375), (.66, -.315), (.50, .125)
    r = .017 if racer else .019
    _rod(k, [P(*bb), P(*seat)], r, WHITE, 10, "tint"); _rod(k, [P(*low), P(*head)], .021, WHITE, 10, "tint"); _rod(k, [P(*bb), P(low[0] + .02, low[1] - .006)], .021, WHITE, 10, "tint")
    if racer: _rod(k, [P(*top), P(head[0] - .025, head[1] + .01)], .017, WHITE, 10, "tint")
    else: _rod(k, [P(.44, .11), P(.47, -.02), P(.58, -.16), P(low[0] + .09, low[1] - .025)], .019, WHITE, 10, "tint")
    for e in (-1, 1):
        _rod(k, [P(*bb, e * .02), P(.31, .22, e * .045), P(*B, e * .058)], .010, WHITE, 6, "tint"); _rod(k, [P(top[0] - .02, top[1], e * .014), P(.6 if racer else .47, .27, e * .045), P(*B, e * .058)], .008, WHITE, 6, "tint")
        _rod(k, [P(low[0] - .01, low[1] - .005, e * .02), P(low[0] - .03, low[1] - .012, e * .052), P(.46, -.45, e * .054), P(*F, e * .052)], .012, dark if racer else WHITE, 7, "gloss" if racer else "tint")
        if Q == 0: lathe(k, (e * .062, *B), [(-.008, .012), (.008, .012), (.008, 0)] if e > 0 else [(-.008, 0), (-.008, .012), (.008, .012)], CHROME, 8, mat="gloss"); lathe(k, (e * .056, *F), [(-.008, .012), (.008, .012), (.008, 0)] if e > 0 else [(-.008, 0), (-.008, .012), (.008, .012)], CHROME, 8, mat="gloss")
    # seat post and saddle
    top_ = .96; back = seat[1] + (top_ - seat[0]) * .32; _rod(k, [P(*seat), P(top_ - .05, back)], .013, CHROME, 8)
    s_ = dark if racer else "#6b4530"; wide = .07 if racer else .1; _blob(k, [(back - .19, top_ - .035, top_ - .012, .012), (back - .16, top_ - .045, top_, .024), (back - .04, top_ - .05, top_, .035), (back + .04, top_ - .055, top_ + .008, wide * .85), (back + .09, top_ - .05, top_ + .012, wide), (back + .12, top_ - .035, top_, wide * .75)], s_, "soft", 14)
    # steering
    if racer:
        _rod(k, [P(*head), P(.86, -.36), P(.885, -.45)], .015, dark, 8)
        for e in (-1, 1):
            _rod(k, [P(.885, -.45), P(.885, -.45, e * .2), P(.88, -.52, e * .21), P(.83, -.56, e * .215), P(.77, -.53, e * .215), P(.75, -.45, e * .215)], .0135, "#22262a", 8, "soft"); _rod(k, [P(.90, -.535, e * .21), P(.93, -.56, e * .21)], .015, dark, 6, "soft"); _rod(k, [P(.90, -.56, e * .212), P(.80, -.585, e * .212)], .005, CHROME, 5)
    else:
        _rod(k, [P(*head), P(1.0, -.42)], .014, CHROME, 8)
        for e in (-1, 1):
            _rod(k, [P(1.0, -.42), P(1.03, -.46, e * .10), P(1.05, -.44, e * .22), P(1.035, -.34, e * .28)], .011, CHROME, 8); _rod(k, [P(1.035, -.34, e * .28), P(1.02, -.21, e * .29)], .0165, s_, 8, "soft"); _rod(k, [P(1.03, -.42, e * .25), P(1.0, -.31, e * .33)], .005, CHROME, 5)
        for z, a, b in ((F[1], -.02, .33), (B[1], .02, .52)): _hoop(k, (0, .345, z), .372, .03, WHITE, 44, 6, "tint", 1, (.05, .43) if z < 0 else (-.03, .36))
        # carrier behind, wicker basket in front
        for e in (-1, 1): _rod(k, [P(.735, .28, e * .055), P(.735, .72, e * .065)], .006, steel, 5); _rod(k, [P(*B, e * .062), P(.735, .62, e * .065)], .005, steel, 5)
        [_rod(k, [P(.737, z, -.06), P(.737, z, .06)], .005, steel, 5) for z in (.34, .46, .58, .70)] if Q < 2 else None
        w = "#a87e4e"
        for i, y in enumerate((.80, .85, .90, .95, 1.0)): q = .72 + .07 * i; x, z = .17 * q, .12 * q; _rod(k, [(-x, y, -.60 - z), (x, y, -.60 - z), (x, y, -.60 + z), (-x, y, -.60 + z), (-x, y, -.60 - z)], .009 if i < 4 else .013, w if i % 2 else "#94693d", 5, "soft")
        rbox(k, (0, .795, -.60), (.25, .014, .175), "#8a6238", .004)
        for i in range(8 if Q == 0 else 4): a = i * math.tau / (8 if Q == 0 else 4) + .4; _rod(k, [(math.cos(a) * .12, .795, -.60 + math.sin(a) * .085), (math.cos(a) * .168, 1.0, -.60 + math.sin(a) * .118)], .008, w, 4, "soft")
    # chain, lamps
    if Q < 2: [_rod(k, [P(bb[0] + e * .095, bb[1], .045), P(B[0] + e * .035, B[1], .045)], .004, "#3a4043", 4) for e in (-1, 1)]
    lathe(k, (.045, *B), [(-.012, .042), (.012, .042), (.012, 0)], "#3a4043", 14, mat="gloss")
    lathe(k, (0, .74 if not racer else .9, -.47 if not racer else -.50), [(-.035, 0), (-.035, .026), (.0, .03), (.03, .018)], dark, 12, "z", "gloss"); lathe(k, (0, .74 if not racer else .9, -.47 if not racer else -.50), [(-.037, 0), (-.0365, .022)], LENS, 12, "z", "lit")
    rbox(k, (0, .70 if racer else .735, .245 if racer else .745), (.05, .04, .022), REDLENS, .008, "gloss"); return k
def _alloy(k, z, r, w, rim="#2b3033", discs=2):
    """A motorcycle wheel: fat round tyre, cast spokes and drilled discs."""
    at = (0, r, z); tube = r * .2; h = w / 2; n = 34; lathe(k, at, [(-h * .55, r * .68), (-h * .95, r * .78), (-h, r * .87), (-h * .72, r * .95), (-h * .3, r), (h * .3, r), (h * .72, r * .95), (h, r * .87), (h * .95, r * .78), (h * .55, r * .68)], RUBBER, n)
    lathe(k, at, [(-h * .62, r * .60), (-h * .62, r * .7), (h * .62, r * .7), (h * .62, r * .60), (-h * .62, r * .60)], rim, n, mat="gloss"); lathe(k, at, [(-h * .8, 0), (-h * .8, r * .17), (h * .8, r * .17), (h * .8, 0)], rim, 14, mat="gloss")
    for i in range(6):
        a = i * math.tau / 6; branch(k, (0, r + math.sin(a) * r * .14, z + math.cos(a) * r * .14), (0, r + math.sin(a + .22) * r * .62, z + math.cos(a + .22) * r * .62), .017, rim, 6 if Q == 0 else 4, "gloss")
    if Q < 2:
        for e in ((-1, 1) if discs == 2 else (-1,)): x = e * (h * .8 + .014); lathe(k, (x, r, z), [(-.003, r * .36), (-.003, r * .52), (.003, r * .52), (.003, r * .36), (-.003, r * .36)], "#b9c0c3", 30, mat="gloss"); rbox(k, (x + e * .012, r + r * .32, z + (r * .3 if z < 0 else -r * .3)), (.05, .1, .065), "#23272a", .014, "gloss")
def _plate(k, y, z): rbox(k, (0, y, z), (.2, .13, .012), "#f0c94a", .004, "gloss")
def _streetbike(sport=False):
    k = Kit("motorbike"); dark, grey, seatc = "#1b1e20", "#4a5154", "#25282a"; F, B, R = -.72, .70, .31; Rx = .017
    _alloy(k, F, R, .125); _alloy(k, B, R, .175, discs=1)
    # fork, yokes, mudguard
    for e in (-1, 1): _rod(k, [(e * .105, R, F), (e * .105, .60, F + .13)], .031, dark if not sport else "#c79a3a", 10); _rod(k, [(e * .105, .58, F + .12), (e * .105, .95, F + .275)], .023, CHROME, 10)
    for y, z in ((.72, F + .18), (.93, F + .265)): rbox(k, (0, y, z), (.27, .045, .09), dark, .016, "gloss")
    _hoop(k, (0, R, F), R + .03, .062, WHITE, 40, 7, "tint", 1, (.08, .42))
    # frame, engine with cooling fins, radiator, swingarm
    for e in (-1, 1):
        _rod(k, [(e * .05, .80, -.42), (e * .15, .70, -.16), (e * .16, .55, .20), (e * .12, .40, .26)], .027, dark, 8); _rod(k, [(e * .11, .43, .24), (e * .115, .36, .5), (e * .115, R, B)], .028, "#8d9698", 8); _rod(k, [(e * .12, .64, .16), (e * .1, .78, .48), (e * .06, .84, .72)], .017, dark, 6)
    rbox(k, (0, .40, .0), (.34, .24, .42), grey, .05, "gloss"); rbox(k, (0, .33, -.06), (.24, .16, .34), dark, .04, "gloss")
    for e in (-1, 1): lathe(k, (e * .17, .40, .05), [(0, .1), (.025, .095), (.035, .06), (.035, 0)] if e > 0 else [(-.035, 0), (-.035, .06), (-.025, .095), (0, .1)], "#6b7376", 18, mat="gloss")
    for i in range((7, 4, 1)[Q]): t = i / (7, 4, 1)[Q]; rbox(k, (0, .52 + t * .17, -.09 - t * .06), (.30, (.012, .02, .16)[Q], .23), "#7d868a" if i % 2 == 0 else grey, .005, "gloss")
    rbox(k, (0, .60, -.12), (.24, .20, .17), dark, .02, "gloss"); rbox(k, (0, .56, -.33), (.28, .24, .035), "#141718", .01)
    if Q == 0: [rbox(k, (0, .47 + i * .025, -.352), (.25, .006, .006), "#5b6468", .001, "gloss") for i in range(8)]
    # exhaust: headers sweep under the engine into a silencer on the right
    for u in (-.07, .0, .07): _rod(k, [(u, .60, -.20), (u, .52, -.36), (u, .32, -.36), (u * .6 + .03, .23, -.18), (.08, .22, .12)], .018, "#a58d78", 8)
    _rod(k, [(.08, .22, .10), (.13, .25, .30), (.17, .34, .46)], .026, "#a58d78", 9); lathe(k, (.185, .42, .60), [(-.19, .035), (-.17, .055), (.17, .06), (.19, .045), (.19, .03), (.15, .028)], "#30363a" if not sport else CHROME, 18, "z", "gloss")
    # tank, seat, tail
    _blob(k, [(-.42, .80, .90, .06), (-.36, .74, .965, .125), (-.22, .70, 1.0, .165), (-.06, .70, .975, .155), (.08, .71, .885, .10), (.13, .73, .84, .07)], WHITE); lathe(k, (0, .985, -.22), [(0, .035), (.022, .035), (.026, .028), (.026, 0)], CHROME, 16, "y", "gloss")
    up = .06 if sport else 0
    _blob(k, [(.04, .73, .83, .085), (.16, .72, .835, .125), (.32, .735, .845, .14), (.42, .77, .885 + up * .6, .125), (.62, .82 + up, .925 + up, .10), (.74, .86 + up, .92 + up, .06)], seatc, "soft")
    _blob(k, [(.18, .66, .74, .10), (.40, .70, .79 + up, .125), (.62, .77 + up, .85 + up, .115), (.80, .83 + up, .89 + up, .075), (.88, .86 + up, .895 + up, .04)], WHITE); rbox(k, (0, .855 + up, .865), (.11, .04, .035), REDLENS, .012, "gloss")
    _rod(k, [(0, .78, .74), (0, .60, .93)], .016, dark, 6); _plate(k, .58, .945); _hoop(k, (0, R, B), R + .035, .07, dark, 40, 6, "soft", 1, (.04, .30))
    # pegs, side stand, chain guard, rear spring
    for e in (-1, 1): _rod(k, [(e * .12, .40, .24), (e * .16, .36, .20)], .014, "#8d9698", 6); _rod(k, [(e * .15, .36, .20), (e * .25, .36, .20)], .013, dark, 7, "soft")
    _rod(k, [(-.13, .28, .05), (-.16, .12, .22)], .011, dark, 6); rbox(k, (-.145, .45, .5), (.02, .05, .34), dark, .01); _rod(k, [(0, .42, .36), (0, .68, .26)], .035, "#8d3a2c", 8)
    if sport:
        _blob(k, [(-.98, .78, .86, .04), (-.93, .70, .90, .13), (-.80, .62, .955, .205), (-.62, .58, .95, .225), (-.46, .60, .88, .20), (-.36, .64, .82, .16)], WHITE, n=26, paint=lambda c: (LENS, "lit") if -.965 < c.z < -.86 and abs(c.x) > .028 and .755 < c.y < .85 else ("#141718", "gloss") if c.z < -.93 else None)
        for e in (-1, 1): _blob(k, [(-.66, .46, .74, .012), (-.50, .30, .78, .028), (-.25, .22, .74, .032), (.02, .22, .56, .028), (.18, .26, .42, .01)], WHITE, x=e * .185)
        k.poly([(-.15, .93, -.80), (.15, .93, -.80), (.10, 1.10, -.60), (-.10, 1.10, -.60)], GLASSY, "gloss", (0, .8, -.5)); k.poly([(-.10, 1.10, -.60), (.10, 1.10, -.60), (.15, .93, -.80), (-.15, .93, -.80)], GLASSY, "gloss", (0, 1.4, -1))
        for e in (-1, 1): k.poly([(e * .15, .93, -.80), (e * .19, .94, -.60), (e * .10, 1.10, -.60)], GLASSY, "gloss", (0, .95, -.65)); _rod(k, [(e * .10, .96, F + .27), (e * .20, .97, -.45), (e * .24, .965, -.43)], .013, dark, 7); _rod(k, [(e * .22, .966, -.44), (e * .345, .95, -.385)], .018, "#141617", 8, "soft"); _rod(k, [(e * .18, .93, -.72), (e * .29, 1.03, -.70)], .009, dark, 5); rbox(k, (e * .32, 1.045, -.70), (.11, .06, .035), dark, .016, "gloss")
    else:
        lathe(k, (0, .90, -.62), [(-.055, 0), (-.05, .085)], LENS, 22, "z", "lit"); lathe(k, (0, .90, -.62), [(-.06, .088), (-.06, .1), (-.03, .102), (.05, .085), (.1, .04), (.1, 0)], CHROME, 22, "z", "gloss")
        for u in (-.05, .05): lathe(k, (u, 1.03, -.53), [(-.03, 0), (-.03, .036), (.015, .042), (.018, .036), (.018, 0)], dark, 16, "z", "gloss")
        for e in (-1, 1):
            _rod(k, [(0, 1.0, -.45), (e * .10, 1.03, -.46), (e * .20, 1.08, -.44), (e * .27, 1.085, -.41)], .0125, CHROME, 8); _rod(k, [(e * .26, 1.085, -.415), (e * .39, 1.07, -.355)], .018, "#141617", 8, "soft"); _rod(k, [(e * .25, 1.09, -.44), (e * .39, 1.075, -.42)], .006, CHROME, 5)
            _rod(k, [(e * .23, 1.09, -.43), (e * .28, 1.24, -.42)], .007, CHROME, 5); rbox(k, (e * .30, 1.27, -.42), (.13, .075, .025), dark, .02, "gloss"); rbox(k, (e * .17, .88, -.58), (.07, .035, .035), "#e08a1e", .012, "gloss"); rbox(k, (e * .14, .80, .80), (.07, .03, .03), "#e08a1e", .012, "gloss")
    return k
def _scooter():
    k = Kit("scooter"); dark, R = "#1f2325", .235; F, B = -.64, .58; _alloy(k, F, R, .10, CHROME, 1); _alloy(k, B, R, .11, CHROME, 1); cream = "#efe6d0"
    _hoop(k, (0, R, F), R + .045, .085, WHITE, 40, 8, "tint", .9, (.05, .50)); _rod(k, [(-.075, R, F), (-.075, .42, F + .08), (0, .55, F + .13)], .02, dark, 8); _rod(k, [(0, .5, F + .12), (0, 1.0, -.36)], .03, dark, 8)
    # leg shield, floor, body
    _blob(k, [(-.60, .50, .62, .05), (-.56, .42, .86, .15), (-.50, .30, .95, .225), (-.455, .27, .96, .235), (-.43, .28, .93, .21)], WHITE); _blob(k, [(-.47, .24, .33, .17), (-.30, .235, .285, .185), (.0, .235, .285, .185), (.16, .24, .36, .16)], WHITE)
    for u in (-.10, -.035, .035, .10): rbox(k, (u, .292, -.14), (.03, .012, .44), "#24282a", .004)
    _blob(k, [(.04, .27, .62, .10), (.12, .25, .70, .165), (.32, .30, .74, .20), (.58, .36, .74, .205), (.80, .48, .72, .15), (.90, .58, .68, .06)], WHITE)
    for e in (-1, 1): _blob(k, [(.18, .40, .56, .01), (.34, .34, .62, .045), (.58, .34, .62, .055), (.78, .44, .60, .03), (.84, .50, .57, .008)], WHITE, x=e * .185); rbox(k, (e * .232, .50, .56), (.02, .012, .30), CHROME, .004, "gloss")
    _blob(k, [(.05, .70, .76, .10), (.14, .70, .795, .135), (.34, .71, .805, .15), (.52, .725, .835, .145), (.72, .72, .825, .12), (.80, .72, .78, .06)], "#6b4530", "soft")
    # headset
    _blob(k, [(-.52, .98, 1.04, .05), (-.47, .94, 1.10, .11), (-.36, .95, 1.10, .12), (-.28, .97, 1.06, .07)], WHITE); lathe(k, (0, 1.02, -.50), [(-.03, 0), (-.025, .065)], LENS, 20, "z", "lit"); lathe(k, (0, 1.02, -.50), [(-.035, .066), (-.035, .078), (.01, .08)], CHROME, 20, "z", "gloss")
    for e in (-1, 1):
        _rod(k, [(e * .08, 1.03, -.39), (e * .24, 1.05, -.36)], .017, CHROME, 8); _rod(k, [(e * .22, 1.05, -.365), (e * .345, 1.045, -.32)], .02, "#141617", 8, "soft"); _rod(k, [(e * .2, 1.06, -.39), (e * .33, 1.055, -.375)], .006, CHROME, 5); _rod(k, [(e * .18, 1.07, -.39), (e * .24, 1.22, -.38)], .006, CHROME, 5)
        lathe(k, (e * .255, 1.255, -.38), [(-.012, 0), (-.012, .045), (.008, .05), (.012, .046), (.012, 0)], CHROME, 18, "z", "gloss"); rbox(k, (e * .17, .80, -.535), (.055, .035, .03), "#e08a1e", .012, "gloss"); rbox(k, (e * .10, .66, .865), (.05, .035, .03), "#e08a1e", .012, "gloss")
    rbox(k, (0, .655, .895), (.09, .05, .03), REDLENS, .014, "gloss"); _plate(k, .50, .905); _rod(k, [(0, .60, .86), (0, .46, .91)], .02, dark, 6)
    lathe(k, (.15, .22, .56), [(-.16, .03), (-.14, .05), (.13, .052), (.15, .035), (.15, 0)], "#5b6468", 14, "z", "gloss"); _rod(k, [(-.16, .74, .70), (-.16, .80, .86), (.16, .80, .86), (.16, .74, .70)], .011, CHROME, 7); rbox(k, (0, .42, .34), (.30, .22, .5), dark, .04); return k
def _roadhelmet():
    """Full helmet, about the middle of the head; the face looks to -z."""
    k = Kit("helmet"); n = (32, 18, 10)[Q]; rows = [(-.15, .085, .10), (-.135, .115, .135), (-.10, .135, .160), (-.045, .145, .168), (.01, .148, .166), (.07, .143, .156), (.11, .122, .130), (.14, .083, .088), (.158, .03, .03), (.16, 0, 0)]
    P = lambda r, i: Vector((math.sin(i * math.tau / n) * r[1], r[0], -math.cos(i * math.tau / n) * r[2] - (.01 if r[0] < 0 else 0)))
    for j, (a, b) in enumerate(zip(rows, rows[1:])):
        for i in range(n):
            f = [P(a, i), P(a, i + 1), P(b, i + 1), P(b, i)]; visor = j in (3, 4) and min(i + .5, n - i - .5) / n < .215; k.poly(f if b[1] else f[:3], "#12171a" if visor else WHITE, "gloss" if visor else "tint", (0, 0, 0))
    k.poly([P(rows[0], i) for i in range(n)], "#1b1e20", "soft", (0, 0, 0))
    rbox(k, (0, -.095, -.16), (.09, .03, .025), "#1b1e20", .008); return k
def _cyclehelmet():
    k = Kit("cyclehelmet"); _blob(k, [(-.165, .03, .055, .055), (-.13, .02, .105, .10), (-.05, .015, .15, .125), (.05, .0, .152, .122), (.12, -.015, .11, .09), (.155, .0, .055, .035)], WHITE, "tint", 36, 2.2, paint=lambda c: ("#14181a", "soft") if c.y > .07 and (abs(c.x) < .012 or .034 < abs(c.x) < .056) and abs(c.z % .1 - .05) < .034 else None)
    for e in (-1, 1): _rod(k, [(e * .108, .02, -.03), (e * .088, -.09, -.05), (0, -.135, -.075)], .005, "#1b1e20", 4, "soft")
    return k
TWO_WHEELS = {"Bicycle": lambda: _cycle(False), "Racer": lambda: _cycle(True), "BikeWheel": _spokewheel, "BikeCrank": _crank, "Motorbike": _streetbike, "Sportbike": lambda: _streetbike(True), "Scooter": _scooter, "Helmet": _roadhelmet, "CycleHelmet": _cyclehelmet}
PROPS = {**TWO_WHEELS, "Motorboat": _motorboat, "FishingBoat": _fishing, "Yacht": _yacht, "Sailboat": _sailboat, "Rowboat": _rowboat, "CarSedan": _sedan, "CarHatch": _hatch, "CarVan": _van, "CarSport": _sport, "CarCoupe": _coupe, "CarLuxury": _luxury, "CarSuv": _suv, "CarPickup": _pickup, "CarTaxi": _taxi, "CarClassic": _classic, "CarFifties": _fifties, "BoxTruck": _boxtruck, "Tipper": _tipper, "Lorry": _lorry, "Tanker": _tanker, "FireEngine": _fire, "Bus": _bus, "BaggageTug": _tug, "BaggageTrolley": _trolley, "Pushback": _pushback, "BeltLoader": _belt, "AircraftStairs": _stairs, "SeatRow": _seats, "ParkBench": _bench, "Pallet": _pallet, "Drum": _drum, "Suitcase": _suitcase, "Container": _container}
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
