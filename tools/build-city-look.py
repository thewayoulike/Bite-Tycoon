"""City look kit: commercial buildings, homes and street furniture.
Trees come from tools/build-trees.py.

Run: blender --background --factory-startup --python tools/build-city-look.py
Models use vertex colours and four shared surfaces (solid, masonry, glass, lit),
so Unity can draw the whole kit with the existing Shared City materials.
Script space is x right, y up, front facing -z. Sizes are metres.
"""
import bpy, math, random, json
from pathlib import Path
from mathutils import Vector, noise

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "UnityComparison/Assets/Prototype/Art/CityLook"
PREVIEW = ROOT / "artifacts/city-look"
OUT.mkdir(parents=True, exist_ok=True)
PREVIEW.mkdir(parents=True, exist_ok=True)
report = []

def rgb(h):
    h = h.lstrip("#")
    v = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((c + .055) / 1.055) ** 2.4 if c > .04045 else c / 12.92 for c in v)

def mul(c, k): return tuple(min(1, x * k) for x in c)

# Real edges are never knife sharp: boxes get a small bevel that catches the light. Heavy scenes set this to 0.
CHAMFER = .05

class Kit:
    def __init__(self, name, seed=1):
        self.name, self.parts, self.rnd = name, {}, random.Random(seed)

    def poly(self, pts, color, mat="solid", center=None, shades=None, uv=None):
        verts, faces, cols, uvs = self.parts.setdefault(mat, ([], [], [], []))
        c = rgb(color) if isinstance(color, str) else color
        v = [Vector(p) for p in pts]
        n = (v[1] - v[0]).cross(v[2] - v[0])
        order = list(range(len(v)))
        if center is not None and n.dot(sum(v, Vector()) / len(v) - Vector(center)) < 0: order.reverse()
        ax = max(range(3), key=lambda i: abs(n[i]))
        a, b = [(2, 1), (0, 2), (0, 1)][ax]
        base = len(verts)
        for i in order:
            verts.append(v[i]); cols.append(mul(c, shades[i] if shades else 1)); uvs.append(uv[i] if uv else (v[i][a] / 2, v[i][b] / 2))
        faces.append(tuple(range(base, base + len(v))))

    def box(self, at, size, color, mat="solid", ground=1, bottom=False, turn=0):
        """ground < 1 darkens the lower edge, giving soft contact shading."""
        x, y, z = at; w, h, d = (s / 2 for s in size)
        ca, sa = math.cos(turn), math.sin(turn)
        if CHAMFER and min(size) >= .09 and max(size) >= .45 and mat in ("solid", "masonry", "soft", "paint", "tint"): return self.bevelled(at, size, color, mat, ground, bottom, ca, sa)
        P = lambda i, j, k: (x + i * w * ca - k * d * sa, y + j * h, z + i * w * sa + k * d * ca)
        for f in (((-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1)), ((-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)),
                  ((-1, -1, -1), (-1, -1, 1), (-1, 1, 1), (-1, 1, -1)), ((1, -1, -1), (1, -1, 1), (1, 1, 1), (1, 1, -1)),
                  ((-1, 1, -1), (1, 1, -1), (1, 1, 1), (-1, 1, 1))) + ((((-1, -1, -1), (1, -1, -1), (1, -1, 1), (-1, -1, 1)),) if bottom else ()):
            self.poly([P(*p) for p in f], color, mat, at, [ground if p[1] < 0 else 1 for p in f])

    def bevelled(self, at, size, color, mat, ground, bottom, ca, sa):
        x, y, z = at; w, h, d = (s / 2 for s in size); c = min(CHAMFER, min(size) * .2)
        P = lambda i, j, k: (x + i * ca - k * sa, y + j, z + i * sa + k * ca); lo = -h + (c if bottom else 0)
        def face(pts): self.poly([P(*p) for p in pts], color, mat, at, [ground if p[1] < 0 else 1 for p in pts])
        for s in (-1, 1):
            face([(-w + c, lo, s * d), (w - c, lo, s * d), (w - c, h - c, s * d), (-w + c, h - c, s * d)]); face([(s * w, lo, -d + c), (s * w, lo, d - c), (s * w, h - c, d - c), (s * w, h - c, -d + c)])
            for t in (-1, 1): face([(s * w, lo, t * (d - c)), (s * (w - c), lo, t * d), (s * (w - c), h - c, t * d), (s * w, h - c, t * (d - c))])
        for e in (1, -1) if bottom else (1,):
            face([(-w + c, e * h, -d + c), (w - c, e * h, -d + c), (w - c, e * h, d - c), (-w + c, e * h, d - c)])
            for s in (-1, 1):
                face([(-w + c, e * (h - c), s * d), (w - c, e * (h - c), s * d), (w - c, e * h, s * (d - c)), (-w + c, e * h, s * (d - c))]); face([(s * w, e * (h - c), -d + c), (s * w, e * (h - c), d - c), (s * (w - c), e * h, d - c), (s * (w - c), e * h, -d + c)])
                for t in (-1, 1): face([(s * w, e * (h - c), t * (d - c)), (s * (w - c), e * (h - c), t * d), (s * (w - c), e * h, t * (d - c))])

    def tube(self, at, r, h, color, n=8, top=None, mat="solid"):
        x, y, z = at; t = r if top is None else top
        ring = lambda rr, yy: [(x + math.cos(i * math.tau / n) * rr, yy, z + math.sin(i * math.tau / n) * rr) for i in range(n)]
        a, b, mid = ring(r, y), ring(t, y + h), (x, y + h / 2, z)
        for i in range(n):
            j = (i + 1) % n
            self.poly([a[i], a[j], b[j], b[i]] if t > .001 else [a[i], a[j], (x, y + h, z)], color, mat, mid)
        if t > .001: self.poly(b, color, mat, mid)

    def hull(self, faces, color, mat="solid"):
        pts = [Vector(p) for f in faces for p in f]
        mid = sum(pts, Vector()) / len(pts)
        for f in faces: self.poly(f, color, mat, mid)

    def objects(self, suffix="", smooth=()):
        made = []
        for mat, (verts, faces, cols, uvs) in self.parts.items():
            me = bpy.data.meshes.new(mat + suffix)
            me.from_pydata([(v[0], -v[2], v[1]) for v in verts], [], faces)
            attr = me.color_attributes.new("Color", "FLOAT_COLOR", "CORNER"); uv = me.uv_layers.new()
            for l in me.loops:
                attr.data[l.index].color = (*cols[l.vertex_index], 1); uv.data[l.index].uv = uvs[l.vertex_index]
            me.color_attributes.active_color = attr
            m = bpy.data.materials.get(mat) or material(mat)
            me.materials.append(m)
            if mat in smooth: me.shade_smooth()
            o = bpy.data.objects.new(mat + suffix, me); bpy.context.collection.objects.link(o); made.append(o)
        return made

def material(name):
    m = bpy.data.materials.new(name); m.use_nodes = True
    n = m.node_tree.nodes; p = n["Principled BSDF"]
    c = n.new("ShaderNodeVertexColor"); c.layer_name = "Color"
    m.node_tree.links.new(c.outputs[0], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = .18 if name == "glass" else .75
    p.inputs["Metallic"].default_value = .5 if name == "glass" else 0
    return m

# ---------------------------------------------------------------- facade parts
class Side:
    """One wall of a body: u runs along the wall, y up, o outwards."""
    def __init__(self, k, cx, cz, w, d, which):
        self.k = k; self.which = which; self.w = w if which in "FB" else d
        s = {"F": (0, -1), "B": (0, 1), "L": (-1, 0), "R": (1, 0)}[which]
        self.n = s; self.t = (1, 0) if which in "FB" else (0, 1)
        off = d / 2 if which in "FB" else w / 2
        self.o = (cx + s[0] * off, cz + s[1] * off)
    def p(self, u, y, o): return (self.o[0] + self.t[0] * u + self.n[0] * o, y, self.o[1] + self.t[1] * u + self.n[1] * o)
    def box(self, u, y, o, su, sy, so, color, mat="solid", **kw):
        self.k.box(self.p(u, y, o), (su, sy, so) if self.which in "FB" else (so, sy, su), color, mat, **kw)
    def pane(self, u, y, o, su, sy, color, mat="glass"):
        a, b = su / 2, sy / 2; uv = None
        if mat in ("glass", "lit"):
            # Each pane knows its width, height and a number of its own, so the shader can put a room behind it (BuildingGlass.hlsl).
            tag = int(abs(math.sin(u * 12.9 + y * 78.2 + self.o[0] * 3.7 + self.o[1] * 9.1)) * 997) % 16 + 16 * min(40, round(sy * 4)); across = min(60, max(1, round(su * 4)))
            uv = [(40 * (tag + 1) + x, 40 * (across + 1) + v) for x, v in ((-a, -b), (a, -b), (a, b), (-a, b))]
        self.k.poly([self.p(u - a, y - b, o), self.p(u + a, y - b, o), self.p(u + a, y + b, o), self.p(u - a, y + b, o)],
                    color, mat, self.p(u, y, o - 1), [.82, .82, 1.12, 1.12], uv)
    def awning(self, u, y, width, color, reach=1.15, drop=.55):
        """Striped canvas over a frame: it sags a little, has thickness, closed ends and a scalloped edge."""
        n = max(4, round(width / .34)); n += n % 2; c = self.p(u, y - 1.6, .3); main = rgb(color) if isinstance(color, str) else color; pale = rgb("#f3ead6") if sum(main) < 1.5 else mul(main, .72)
        rows = [(0, 0), (.5, .56), (1, 1)]; at = lambda x, r, low=0: self.p(x, y - drop * r[1] - low, .02 + (reach - .02) * r[0])
        for i in range(n):
            a, b = u - width / 2 + width * i / n, u - width / 2 + width * (i + 1) / n; tone = main if i % 2 == 0 else pale
            for r, q in zip(rows, rows[1:]): self.k.poly([at(a, r), at(b, r), at(b, q), at(a, q)], tone, center=c); self.k.poly([at(a, r, .035), at(b, r, .035), at(b, q, .035), at(a, q, .035)], mul(tone, .5), center=self.p(u, y + 9, .3))
            m = (a + b) / 2; e = rows[-1]; self.k.poly([at(a, e), at(b, e), at(b, e, .15), at(b - (b - a) * .22, e, .22), at(m, e, .245), at(a + (b - a) * .22, e, .22), at(a, e, .15)], mul(tone, .88), center=c)
        for s in (-1, 1):
            x = u + s * width / 2; self.k.poly([at(x, rows[0]), at(x, rows[1]), at(x, rows[2]), at(x, rows[2], .15), at(x, rows[0], drop + .1)], mul(main, .78), center=c)
            self.box(x - s * .03, y - drop - .06, reach / 2, .035, .035, reach, "#3a3f41")

GLASS, LIT = "#48626e", "#b9a679"
def window(s, u, y, w, h, trim, sill=True, bars=1, frame=.12):
    k = s.k
    s.box(u, y, .03, w + frame * 2, h + frame * 2, .1, trim)
    if k.rnd.random() < .22: s.pane(u, y, .095, w, h, LIT, "lit")
    else: s.pane(u, y, .095, w, h, mul(rgb(GLASS), k.rnd.uniform(.8, 1.25)))
    for i in range(bars): s.pane(u + w * ((i + 1) / (bars + 1) - .5), y, .105, .06, h, trim, "solid")
    if sill: s.box(u, y - h / 2 - frame - .04, .1, w + .42, .1, .26, trim)

def shopfront(s, height, frame, fascia, awning=None, bays=4, door=True):
    w = s.w - .7; b = w / bays
    s.box(0, .3, .08, w, .6, .16, mul(rgb(frame), .85))
    for i in range(bays):
        u = -w / 2 + b * (i + .5)
        if door and i == bays // 2:
            s.pane(u, (height - .8) / 2 + .1, .14, b * .62, height - .9, "#5d7680")
            s.box(u - b * .1, 1.3, .18, .05, .7, .06, "#c9a35c")
        else: s.pane(u, height / 2 + .1, .1, b - .18, height - 1.35, LIT if (i * 7 + bays) % 3 == 0 else "#5d7680", "lit" if (i * 7 + bays) % 3 == 0 else "glass")
        s.box(u - b / 2, height / 2, .12, .16, height, .24, frame)
        if awning and i != bays // 2: s.awning(u, height - .45, b - .25, awning)
    s.box(w / 2, height / 2, .12, .16, height, .24, frame)
    s.box(0, height - .18, .16, s.w + .06, .62, .34, fascia)

def cornice(k, cx, cz, w, d, y, color, out=.35, h=.4):
    k.box((cx, y, cz), (w + out * 2, h, d + out * 2), color, bottom=True)
    k.box((cx, y - h * .8, cz), (w + out, h * .6, d + out), mul(rgb(color), .88), bottom=True)

def roof(k, cx, cz, w, d, y, wall, deck="#8d908a", parapet=.7, plant=True, green=False):
    t = .28
    k.box((cx, y + .03, cz), (w - .1, .08, d - .1), "#6c8a4e" if green else deck)
    for sx in (-1, 1): k.box((cx + sx * (w / 2 - t / 2), y + parapet / 2, cz), (t, parapet, d), wall)
    for sz in (-1, 1): k.box((cx, y + parapet / 2, cz + sz * (d / 2 - t / 2)), (w, parapet, t), wall)
    for sx in (-1, 1): k.box((cx + sx * (w / 2 - t / 2), y + parapet + .04, cz), (t + .12, .08, d + .12), "#d8d3c6")
    for sz in (-1, 1): k.box((cx, y + parapet + .04, cz + sz * (d / 2 - t / 2)), (w + .12, .08, t + .12), "#d8d3c6")
    if plant:
        k.box((cx + w * .2, y + 1.05, cz + d * .2), (w * .24, 2.1, d * .24), mul(rgb(wall), .92)); k.box((cx + w * .2, y + 2.16, cz + d * .2), (w * .27, .14, d * .27), "#d8d3c6")
        for i in range(3):
            x, z = cx - w * .28 + i * 1.7, cz + d * .27
            k.box((x, y + .5, z), (1.2, .95, 1.1), "#b9beBd"); k.tube((x, y + .98, z), .38, .1, "#5f6768", 8)
    if green:
        for i in range(9):
            a = k.rnd
            shrub(k, (cx + a.uniform(-.38, .38) * w, y + .15, cz - a.uniform(.02, .4) * d), a.uniform(.35, .7))

def solar(k, cx, cz, y, cols=3, rows=2):
    for i in range(cols):
        for j in range(rows):
            x, z = cx + (i - (cols - 1) / 2) * 2, cz + (j - (rows - 1) / 2) * 1.9
            k.poly([(x - .9, y + .2, z - .7), (x + .9, y + .2, z - .7), (x + .9, y + .75, z + .7), (x - .9, y + .75, z + .7)], "#2d4766", "glass", (x, y - 3, z))
            k.box((x, y + .3, z + .6), (1.5, .6, .06), "#a7adad")

def tank(k, x, y, z):
    for a in (-.75, .75):
        for b in (-.75, .75): k.box((x + a, y + .8, z + b), (.12, 1.6, .12), "#4a4a46")
    k.tube((x, y + 1.6, z), 1.15, 2, "#8f6b4a", 10); k.tube((x, y + 3.6, z), 1.28, .75, "#5f5147", 10, 0)

BLOOMS = {"pink": (["#e58aa6", "#f0a9bd", "#d66c90"], "#f2cf5b", 6), "yellow": (["#f2c23e", "#f6d566", "#e9a92f"], "#8a5a2b", 8), "white": (["#fbf8ef", "#f1efe6"], "#f0bf3c", 9),
          "red": (["#d2453f", "#e2604f", "#b93538"], "#5a2a24", 5), "violet": (["#8d6fc4", "#a58ad6", "#7557ad"], "#f3dd7a", 5)}
def shrub(k, at, r, color=None, detail=1, kind=None):
    """A leafy clump of many small folded leaves; with a colour (or kind) it carries stems and open flowers with layered, cupped petals."""
    rnd, (x, y, z) = k.rnd, at; under = (x, y - 3 * r, z)
    if color and not kind: red, green, blue = rgb(color); kind = None if green > red else "yellow" if green > blue * 1.6 and green > red * .5 else rnd.choice(["pink", "violet", "red"]) if detail == 1 else "pink"
    greens = ["#4a6f36", "#5a7f3e", "#3f6231", "#6b8e49", "#547a3f"]; count = 84 if detail > 1 else 32
    k.tube((x, y, z), r * .5, r * .38, "#2f4a26", 7, r * .42, "leaf"); k.tube((x, y + r * .38, z), r * .42, r * .3, "#35542b", 7, r * .1, "leaf")
    for i in range(count):
        a = i * 2.39996 + rnd.uniform(-.3, .3); lift = -.2 + 1.65 * ((i + .5) / count) ** 1.25; d = Vector((math.cos(a) * math.cos(lift), math.sin(lift), math.sin(a) * math.cos(lift))); side = Vector((-math.sin(a), 0, math.cos(a))) * r * rnd.uniform(.085, .13)
        root = Vector((x, y + r * .28, z)) + d * r * rnd.uniform(.38, .5); reach = r * rnd.uniform(.3, .46); mid = root + d * reach * .5 + Vector((0, r * .05, 0)); tip = root + d * reach - Vector((0, reach * rnd.uniform(.05, .3), 0)); c = mul(rgb(greens[i % 5]), rnd.uniform(.78, 1.2)); low = Vector((0, r * .035, 0))
        k.poly([root, mid + side, tip], c, "leaf", under, [.6, 1, 1.15]); k.poly([root, tip, mid - side - low], c, "leaf", under, [.6, 1.1, .86])   # folded along the middle
    if not kind: return
    petals, eye, _ = BLOOMS[kind]; heads = 13 if detail > 1 else 6; n = {"white": 8, "yellow": 8}.get(kind, 5); layers = 2 if detail > 1 else 1
    for i in range(heads):
        a = i * 2.39996 + rnd.uniform(-.4, .4); out = r * (.10 + .74 * math.sqrt(i / heads)); up = r * rnd.uniform(.98, 1.3) - out * .42; c = Vector((x + math.cos(a) * out, y + up, z + math.sin(a) * out)); size = r * rnd.uniform(.19, .29)
        lean = Vector((math.cos(a) * out / r * .8 + rnd.uniform(-.25, .25), 1, math.sin(a) * out / r * .8 + rnd.uniform(-.25, .25))).normalized(); u = lean.cross(Vector((.2, .1, 1))).normalized(); w = lean.cross(u); hue = mul(rgb(rnd.choice(petals)), rnd.uniform(.86, 1.06))
        foot = Vector((x + math.cos(a) * out * .5, y + r * .4, z + math.sin(a) * out * .5)); s = u * r * .022; k.poly([foot - s, foot + s, c + s, c - s], "#4f7a3c", "leaf", c - lean * 9)
        for layer in range(layers):
            z_, turn = (1, .72)[layer], i + layer * math.pi / n; wide = math.tan(math.pi / n) * (.62 if n > 6 else .95)
            for j in range(n):   # round-ended petals, darker at the heart, cupped and drooping at the rim
                t = math.tau * j / n + turn; d = u * math.cos(t) + w * math.sin(t); e = w * math.cos(t) - u * math.sin(t); L = size * z_ * rnd.uniform(.9, 1.08); cup = lean * L * (.16 + layer * .3); tone = rnd.uniform(.92, 1.06)
                k.poly([c + d * L * .08, c + d * L * .5 + e * L * wide * .52 + cup * .8, c + d * L * .88 + e * L * wide * .46 + cup, c + d * L + cup * .72, c + d * L * .88 - e * L * wide * .46 + cup, c + d * L * .5 - e * L * wide * .52 + cup * .8], mul(hue, tone), "solid", under, [.42, .84, 1.04, 1.1, 1.04, .84])
        q = [c + (u * math.cos(v) + w * math.sin(v)) * size * .17 + lean * size * .10 for v in (0, 1.257, 2.513, 3.77, 5.027)]; top = c + lean * size * .24
        for v in range(5): k.poly([q[v], q[(v + 1) % 5], top], eye, "solid", under, [.7, .7, 1.1])
def groundcover(k, spots, size=.1):
    """Low leaves over soil. spots = where they stand, as (x, y, z)."""
    for x, y, z in spots:
        a = k.rnd.uniform(0, math.tau)
        for i in range(3):
            b = a + i * 2.1; d = Vector((math.cos(b), .55, math.sin(b))) * size * k.rnd.uniform(.7, 1.3); e = Vector((-math.sin(b), 0, math.cos(b))) * size * .34; p = Vector((x, y, z)); k.poly([p, p + d * .55 + e, p + d, p + d * .55 - e], mul(rgb(("#4a6f36", "#5f8441", "#6d8f4a")[i]), k.rnd.uniform(.8, 1.15)), "leaf", (x, y - 5, z), [.55, 1, 1.12, 1])

def body(k, cx, cz, w, d, y, h, color, mat="masonry", ground=.8):
    k.box((cx, y + h / 2, cz), (w, h, d), color, mat, ground)
    return {s: Side(k, cx, cz, w, d, s) for s in "FBLR"}

def grid(sides, y0, floors, fh, trim, cols=4, w=1.3, h=1.7, which="FBLR", **kw):
    for key in which:
        s = sides[key]; n = cols if key in "FB" else max(2, round(cols * s.w / sides["F"].w))
        for f in range(floors):
            for c in range(n): window(s, (c - (n - 1) / 2) * s.w * .92 / n, y0 + fh * (f + .52), w, h, trim, **kw)

# ---------------------------------------------------------------- commercial
def walkup(name, seed, wall, trim, shop, awn, floors=4, cols=4):
    k = Kit(name, seed); w, d, g = 14, 13.5, 4; top = g + floors * 3.2
    s = body(k, 0, 0, w, d, 0, top, wall)
    shopfront(s["F"], g, shop, shop, awn)
    grid(s, g, floors, 3.2, trim, cols, 1.35, 1.85, "F"); grid(s, g, floors, 3.2, trim, cols, 1.2, 1.7, "BLR", sill=False)
    for f in range(1, floors): s["F"].box(0, g + f * 3.2, .06, w, .16, .14, trim)
    for u in (-w / 2 + .25, w / 2 - .25): s["F"].box(u, (g + top) / 2, .08, .5, top - g, .18, mul(rgb(wall), 1.12), "masonry")
    cornice(k, 0, 0, w, d, top, trim, .45, .5)
    for i in range(9): s["F"].box((i - 4) * 1.6, top - .55, .25, .2, .5, .45, trim)
    roof(k, 0, 0, w, d, top + .2, wall); tank(k, -3.8, top + .25, 2)
    return k

def deco(name="CommercialDeco"):
    k = Kit(name, 5); wall, trim, metal = "#d9c7a4", "#f0e7d2", "#3b6a66"
    s = body(k, 0, 0, 14.4, 14.4, 0, 15.2, wall, "solid"); shopfront(s["F"], 4.4, metal, metal, None, 5)
    grid(s, 4.6, 3, 3.3, trim, 5, 1.3, 2.1, sill=False)
    roof(k, 0, 0, 14.4, 14.4, 15.2, trim, plant=False)
    s2 = body(k, 0, .4, 11, 11, 15.2, 16.5, wall, "solid", .88); grid(s2, 15.4, 5, 3.2, trim, 4, 1.25, 2.1, sill=False)
    s3 = body(k, 0, .4, 7.6, 7.6, 31.7, 6.8, wall, "solid", .9); grid(s3, 31.9, 2, 3.1, trim, 3, 1.1, 2, sill=False)
    for sd, y0, h, ww in ((s, 4.6, 11.2, 14.4), (s2, 15.2, 17.1, 11), (s3, 31.7, 7.3, 7.6)):
        for key in "FBLR":
            n = {14.4: 6, 11: 5, 7.6: 4}[ww]
            for i in range(n): sd[key].box((i / (n - 1) - .5) * (ww * .955), y0 + h / 2, .12, .32, h, .3, trim)
    roof(k, 0, .4, 11, 11, 31.7, trim, plant=False)
    k.box((0, 38.9, .4), (8.2, .5, 8.2), metal); k.tube((0, 39.1, .4), 2.9, 2.6, metal, 8, .5); k.tube((0, 41.7, .4), .12, 3.4, "#c9a35c", 6, .03)
    return k

def curtain(name, seed, frame, tint, floors, podium):
    k = Kit(name, seed); g = 4.6; fh = 3.3
    s = body(k, 0, 0, 15, 15, 0, g, podium, "solid"); shopfront(s["F"], g, "#363f42", podium, None, 5)
    for key in "LR": shopfront(s[key], g, "#363f42", podium, None, 5, False)
    roof(k, 0, 0, 15, 15, g, podium, plant=False, green=True, parapet=.5)
    w = 12.6; top = g + floors * fh; s = body(k, 0, .8, w, w, g, floors * fh, frame, "solid", .92)
    for key in "FBLR":
        sd = s[key]; n = 6
        for f in range(floors):
            for c in range(n):
                u = (c - (n - 1) / 2) * w / n; lit = k.rnd.random() < .13
                sd.pane(u, g + fh * (f + .5) + .1, .04, w / n - .1, fh - .62, LIT if lit else mul(rgb(tint), k.rnd.uniform(.84, 1.18)), "lit" if lit else "glass")
        for c in range(n + 1): sd.box((c - n / 2) * w / n, (g + top) / 2, .1, .12, floors * fh, .28, frame)
        for f in range(floors + 1): sd.box(0, g + f * fh, .08, w + .2, .3, .2, "#e4e3dc")
    roof(k, 0, .8, w, w, top, frame, parapet=1.1); solar(k, -1.5, -2, top + .1, 3, 2)
    return k

def balconies(name, seed, wall, accent, floors):
    k = Kit(name, seed); g, fh, w, d = 4, 3.05, 14, 12.6; top = g + floors * fh
    s = body(k, 0, .7, w, d, 0, top, wall, "solid"); shopfront(s["F"], g, "#4a4f4c", accent, None, 4)
    for key in "FB":
        for f in range(floors):
            y = g + f * fh
            for i in range(4):
                u = (i - 1.5) * 3.4; window(s[key], u, y + 1.35, 2.1, 2.25, "#f4f1e8", False, 1, .08)
                if (i + f) % 4 != 3 or key == "B":
                    s[key].box(u, y + .02, .68, 2.9, .16, 1.36, "#ece8dd", bottom=True)
                    s[key].box(u, y + .58, 1.33, 2.9, .92, .05, "#8fa6a8", "glass")
                    for e in (-1, 1): s[key].box(u + e * 1.43, y + .58, .68, .05, .92, 1.3, accent)
                    if k.rnd.random() < .5: shrub(k, s[key].p(u + k.rnd.uniform(-.8, .8), y + .1, 1), .3)
    grid(s, g, floors, fh, "#f4f1e8", 4, 1.1, 1.5, "LR", sill=False)
    for key in "LR": s[key].box(0, (g + top) / 2, .05, 2.1, top - g, .12, accent)
    cornice(k, 0, .7, w, d, top, "#f4f1e8", .3, .3); roof(k, 0, .7, w, d, top + .1, wall, green=True)
    return k

def loft(name="CommercialLoft"):
    k = Kit(name, 9); wall, frame = "#a5654c", "#2f3839"; g, fh, floors, w, d = 4.4, 3.8, 4, 15, 14; top = g + fh * floors
    s = body(k, 0, 0, w, d, 0, top, wall); shopfront(s["F"], g, frame, "#d9cdb4", "#33514c", 4)
    for key in "FBLR":
        n = 4
        for f in range(floors):
            for c in range(n):
                u = (c - 1.5) * s[key].w * .235; y = g + fh * (f + .5)
                window(s[key], u, y, 2.5, 2.6, frame, key == "F", 3, .08); s[key].pane(u, y + .35, .108, 2.5, .07, frame, "solid")
                if key == "F": s[key].box(u, y + 1.58, .05, 3, .28, .16, "#d9cdb4")
        for c in range(n + 1): s[key].box((c - 2) * s[key].w * .235, (g + top) / 2, .07, .5, top - g, .16, mul(rgb(wall), .9), "masonry")
    cornice(k, 0, 0, w, d, top, "#d9cdb4", .3, .45); roof(k, 0, 0, w, d, top + .2, wall); tank(k, -4, top + .3, 2.5); solar(k, 0, -3.6, top + .3, 4, 1)
    return k

def mansard(name, seed, wall, slate, shop, awn):
    k = Kit(name, seed); g, fh, floors, w, d = 4.2, 3.3, 3, 14.2, 13.2; top = g + fh * floors; trim = "#f3ecdc"
    s = body(k, 0, 0, w, d, 0, top, wall, "solid"); shopfront(s["F"], g, shop, shop, awn, 5)
    grid(s, g, floors, fh, trim, 5, 1.2, 2.15, "F"); grid(s, g, floors, fh, trim, 4, 1.1, 1.9, "BLR", sill=False)
    for f in range(floors):
        for i in range(5): s["F"].box((i - 2) * w * .184, g + fh * f + .72, .32, 1.7, .55, .06, "#343a3c")
    for y in (g, g + fh): s["F"].box(0, y + .1, .1, w + .1, .22, .24, trim)
    cornice(k, 0, 0, w, d, top, trim, .5, .5)
    a, b, c, e = w / 2 + .1, d / 2 + .1, w / 2 - 1.3, d / 2 - 1.3; y0, y1 = top + .2, top + 3.4
    k.hull([[(-a, y0, -b), (a, y0, -b), (c, y1, -e), (-c, y1, -e)], [(-a, y0, b), (a, y0, b), (c, y1, e), (-c, y1, e)],
            [(-a, y0, -b), (-a, y0, b), (-c, y1, e), (-c, y1, -e)], [(a, y0, -b), (a, y0, b), (c, y1, e), (c, y1, -e)], [(-c, y1, -e), (c, y1, -e), (c, y1, e), (-c, y1, e)]], slate)
    for z, key in ((-1, "F"), (1, "B")):
        for i in range(4):
            x = (i - 1.5) * 3.1; k.box((x, y0 + 1.35, z * (d / 2 - .55)), (1.5, 2.2, 1.5), trim); k.box((x, y0 + 2.52, z * (d / 2 - .55)), (1.75, .16, 1.75), slate)
            s[key].pane(x, y0 + 1.35, .22, .95, 1.55, GLASS)
    for x in (-5, 5): k.box((x, y1 + .5, 2), (.9, 2, 1.6), "#a5654c", "masonry"); k.box((x, y1 + 1.55, 2), (1.1, .14, 1.8), trim)
    k.box((0, y1 + .06, 0), (2 * c + .3, .14, 2 * e + .3), trim)
    return k

def bank(name="CommercialBank"):
    k = Kit(name, 13); stone, trim = "#d6cfbd", "#ece7da"; w, d, h = 15, 14, 12.5
    s = body(k, 0, .6, w, d, 0, h, stone, "solid"); k.box((0, .3, -.1), (w + .8, .6, d + 1.5), "#bdb6a5")
    for f, y in enumerate((3.1, 7.2)):
        for key in "FBLR":
            for i in range(5): window(s[key], (i - 2) * 2.8, y + .6, 1.35, 2.7, trim, key == "F", 1)
    for key in "FLR":
        for i in range(6): s[key].box((i - 2.5) * 2.8 * (.98 if key == "F" else .93), 5.3, .28, .62, 9.4, .5, trim); s[key].box((i - 2.5) * 2.8 * (.98 if key == "F" else .93), 10, .3, .85, .35, .62, trim)
    s["F"].pane(0, 2.2, .3, 2, 3.4, "#4b3a2c", "solid"); s["F"].box(0, 4.05, .4, 2.8, .3, .7, trim)
    cornice(k, 0, .6, w, d, h - .5, trim, .6, .7); s["F"].box(0, 11, .22, 13.8, .75, .4, "#c2b89f")
    roof(k, 0, .6, w, d, h, trim, parapet=1.1); k.tube((0, h + .1, .6), 2.7, 1, trim, 12); k.tube((0, h + 1.1, .6), 2.5, 1.5, "#5f8f82", 12, 1.3); k.tube((0, h + 2.6, .6), 1.3, .5, "#5f8f82", 12, .2)
    return k

def terrace(name="CommercialTerrace"):
    k = Kit(name, 17); wall, wood = "#e6e0d2", "#a47a50"
    for i in range(4):
        fh = 6.6 if i else 4.4; y = 0 if not i else 4.4 + (i - 1) * 6.6; d = 14.6 - i * 2.9; cz = i * 1.45; w = 15 - i * .9
        s = body(k, 0, cz, w, d, y, fh, wall, "solid", .85)
        if not i: shopfront(s["F"], 4.4, "#4a4f4c", wood, None, 5)
        else:
            grid(s, y, 2, 3.3, "#fbf8ef", 5, 1.9, 2.3, sill=False, bars=1)
            for u in range(6): s["F"].box((u - 2.5) * w * .184, y + 3.3, .12, .28, 6.4, .26, wood)
        roof(k, 0, cz, w, d, y + fh, wall, plant=i == 3, parapet=.55)
        if i < 3:
            for j in range(8): shrub(k, ((j - 3.5) * w * .115, y + fh + .15, cz - d / 2 + .85), k.rnd.uniform(.42, .72))
            k.box((0, y + fh + .3, cz - d / 2 + .8), (w * .93, .5, .9), wood)
    return k

ROW_WARM = (("#d99e84", "#f6eee0", "#3f5f63", "#f0e2c4", 10.9), ("#8fb0ab", "#f6f1e4", "#7a4438", "#c9574a", 13.9), ("#e3c67d", "#fbf4e2", "#3d5444", "#51755e", 10.9))
ROW_COOL = (("#e9e2d2", "#fffaf0", "#2f5a50", "#51755e", 7.9), ("#b8694f", "#f3e9d6", "#2f3839", "#e9dcc0", 10.9), ("#9fb4c0", "#f6f1e4", "#5b3f4d", "#d08b4a", 7.9))
def row(name="CommercialRow", shops=ROW_WARM):
    k = Kit(name, 21)
    for i, (wall, trim, shop, awn, h) in enumerate(shops):
        x, w = (i - 1) * 4.95, 4.9; s = body(k, x, 0, w, 13, 0, h, wall, "solid"); shopfront(s["F"], 3.9, shop, shop, awn, 3)
        n = round((h - 3.9) / 3); grid(s, 3.9, n, 3, trim, 2, 1.15, 1.75, "FB")
        if i != 1: grid(s, 3.9, n, 3, trim, 4, 1.1, 1.6, "L" if i == 0 else "R", sill=False)
        cornice(k, x, 0, w - .5, 13, h, trim, .28, .4); roof(k, x, 0, w, 13, h + .2, wall, plant=False)
        k.box((x + 1.2, h + 1.1, 2), (.8, 1.8, 1.2), "#a5654c", "masonry"); k.box((x - 1, h + .6, -2), (1.1, .8, 1.1), "#b9bebd")
    return k

def market(name="CommercialMarket"):
    k = Kit(name, 25); w, d, h = 15.4, 14.6, 5.6; s = body(k, 0, 0, w, d, 0, h, "#bb7a5a"); shopfront(s["F"], 4.5, "#2f3f3d", "#2f5a50", "#e9dcc0", 5)
    for key in "LRB":
        for i in range(4): window(s[key], (i - 1.5) * 3.4, 2.9, 2.2, 2.4, "#efe6d2", True, 2)
    roof(k, 0, 0, w, d, h, "#bb7a5a", "#c9c2b0", .75, True)
    s["F"].box(0, h + .1, .1, w + .3, .4, .3, "#efe6d2")
    return k

def lettering(s, text, y, o, size, color, upright=False, u=0):
    """Flat sign letters, readable from outside the wall."""
    rx, rz = s.n[1], -s.n[0]; x0, _, z0 = s.p(u, 0, o)
    for row_, chars in enumerate(text if upright else [text]):
        cu = bpy.data.curves.new("sign", "FONT"); cu.body = chars; cu.size = size; cu.resolution_u = 4; cu.align_x = "CENTER"; cu.align_y = "CENTER"
        ob = bpy.data.objects.new("sign", cu); bpy.context.collection.objects.link(ob); me = ob.to_mesh()
        for f in me.polygons:
            pts = [me.vertices[i].co for i in f.vertices]
            s.k.poly([(x0 + rx * q.x, y - row_ * size * .92 + q.y, z0 + rz * q.x) for q in pts], color, "lit", s.p(u, y, o - 1))
        ob.to_mesh_clear(); bpy.data.objects.remove(ob); bpy.data.curves.remove(cu)

def hotel(name, seed, wall, trim, accent, floors):
    k = Kit(name, seed); g, fh, w, d = 5, 3.1, 14.6, 12.4; top = g + floors * fh
    s = body(k, 0, .8, w, d, 0, top, wall, "solid"); shopfront(s["F"], g, "#2c3335", accent, None, 5)
    for key in "LR": shopfront(s[key], g, "#2c3335", accent, None, 4, False)
    # Paired rooms between full-height piers, with a glazed stair bay in the middle.
    for key in "FB":
        for f in range(floors):
            for u in (-5.7, -3.4, 3.4, 5.7): window(s[key], u, g + fh * (f + .52), 1.6, 2, trim, True, 0)
            s[key].pane(0, g + fh * (f + .5), .05, 3.2, fh - .35, LIT if (f * 5 + seed) % 3 == 0 else "#5d7f8a", "lit" if (f * 5 + seed) % 3 == 0 else "glass")
            s[key].box(0, g + fh * (f + 1), .1, 3.4, .3, .2, trim)
        for u in (-7.05, -1.85, 1.85, 7.05): s[key].box(u, (g + top) / 2, .14, .4, top - g, .3, accent)
    grid(s, g, floors, fh, trim, 4, 1.2, 1.8, "LR", sill=False, bars=0)
    f = s["F"]; f.box(0, g - .55, 1.3, 5.6, .32, 2.6, accent, bottom=True); f.box(0, g - .75, 1.3, 5.2, .08, 2.3, LIT, "lit", bottom=True)
    for u in (-2.5, 2.5): k.tube(f.p(u, 0, 2.35), .11, g - .6, "#c9a35c", 8)
    f.box(0, .03, 1.5, 2.4, .06, 2.6, "#8a3434")
    cornice(k, 0, .8, w, d, top, trim, .4, .45); roof(k, 0, .8, w, d, top + .2, wall, parapet=.9)
    f.box(0, top + 1.5, -.3, 9, .16, .16, "#3a4042")
    for u in (-3.6, 0, 3.6): f.box(u, top + 1.2, -.3, .16, 2.2, .16, "#3a4042")
    f.box(0, top + 2.5, -.3, 9, 2, .2, accent); lettering(f, "HOTEL", top + 2.5, -.18, 2.1, "#fff1c9")
    return k

def store(name, seed, stone, metal, awn):
    """Department store: tall display windows on every floor and a rounded glass corner."""
    k = Kit(name, seed); g, fh, floors, w, d = 4.8, 3.7, 2, 15, 14; top = g + floors * fh; trim = "#f3eee2"
    s = body(k, 0, 0, w, d, 0, top, stone, "solid"); shopfront(s["F"], g, metal, metal, awn, 5)
    for key in "LR": shopfront(s[key], g, metal, metal, awn, 5, False)
    for key in "FBLR":
        n = 5; sd = s[key]; step = sd.w * .94 / n
        for f in range(floors):
            for c in range(n):
                u = (c - 2) * step; lit = (c * 3 + f * 2 + seed) % 5 == 0
                sd.pane(u, g + fh * (f + .52), .05, step - .7, fh - .8, LIT if lit else mul(rgb("#5d7f8a"), k.rnd.uniform(.88, 1.15)), "lit" if lit else "glass")
                sd.box(u, g + fh * (f + .52), .07, .08, fh - .8, .1, metal); sd.box(u, g + fh * (f + .03), .12, step - .5, .32, .2, metal)
        for c in range(n + 1): sd.box((c - 2.5) * step, (g + top) / 2, .16, .55, top - g, .34, trim)
    cornice(k, 0, 0, w, d, top, trim, .5, .6); roof(k, 0, 0, w, d, top + .2, trim, parapet=.9)
    k.tube((-w / 2 + .9, 0, -d / 2 + .9), 1.75, top + 1.6, "#6f929c", 12, mat="glass")
    for y in (.1, g - .3, g + fh, top + 1.3): k.tube((-w / 2 + .9, y, -d / 2 + .9), 1.95, .4, trim, 12)
    k.tube((-w / 2 + .9, top + 1.7, -d / 2 + .9), 1.95, 1.5, metal, 12, .15)
    return k

def showroom(name, seed, frame, accent):
    """Two glazed sales floors under a deep flat roof."""
    k = Kit(name, seed); w, d, h = 14.6, 12.6, 8.4
    s = body(k, 0, .8, w, d, 0, h, "#59666a", "solid")
    for key in "FLR":
        sd = s[key]; n = 6; step = sd.w / n
        for f, (y, hh) in enumerate(((2.15, 3.7), (6.2, 3.5))):
            for c in range(n):
                lit = (c + f * 2 + seed) % 3 == 0
                sd.pane((c - 2.5) * step, y, .05, step - .1, hh, LIT if lit else mul(rgb("#7197a2"), k.rnd.uniform(.9, 1.12)), "lit" if lit else "glass")
        for c in range(n + 1): sd.box((c - 3) * step, h / 2, .12, .14, h, .26, frame)
        sd.box(0, 4.2, .14, sd.w + .2, .5, .34, "#ebe7dc")
    grid(s, .4, 2, 3.9, "#ebe7dc", 4, 1.5, 1.5, "B")
    k.box((0, h + .3, .3), (w + 1.6, .6, d + 2.4), "#ebe7dc", bottom=True); k.box((0, h + .02, .3), (w + 1.2, .08, d + 2), accent, bottom=True)
    f = s["F"]; f.box(-5, h / 2 + .6, .5, 2.6, h + 1.2, 1, accent); f.box(1.2, 3.3, 1, 4.2, .2, 2, accent, bottom=True)
    roof(k, 0, .8, w - 1, d - 1, h + .6, "#ebe7dc", parapet=.45); solar(k, -1, -2.4, h + .7, 5, 1)
    return k

def arcade(name, seed, wall, accent, awn):
    """Arched ground-floor arcade with a dining terrace and parasols above."""
    k = Kit(name, seed); trim = "#f5eee0"; w, d = 15, 14.4
    s = body(k, 0, 1.2, w, d - 2.4, 0, 9.4, wall); shopfront(s["F"], 4.4, accent, accent, None, 5)
    for i in range(6): k.box(((i - 2.5) * 2.88, 2.2, -d / 2 + .35), (.6, 4.4, .6), trim, ground=.8)
    for i in range(5):
        x = (i - 2) * 2.88
        for j in range(6):
            a, b = math.pi * j / 6, math.pi * (j + 1) / 6; r = 1.14
            P = lambda t, yy=None: (x + math.cos(t) * r, 3.35 + math.sin(t) * r if yy is None else yy, -d / 2 + .08)
            k.poly([P(a), P(b), P(b, 4.75), P(a, 4.75)], trim, center=(x, 4, 4))
    k.box((0, 4.75, -d / 2 + 1.2), (w + .3, .4, 2.6), trim, bottom=True)
    for i in range(13): k.box(((i - 6) * 1.2, 5.4, -d / 2 + .1), (.07, .9, .07), accent)
    k.box((0, 5.88, -d / 2 + .1), (w, .1, .14), accent)
    for x in (-5.4, -1.8, 1.8, 5.4):
        k.tube((x, 4.95, -d / 2 + 1.25), .42, .7, "#8c6a4a", 8); k.tube((x, 5.6, -d / 2 + 1.25), .04, 1.7, "#e8e2d4", 6); k.tube((x, 6.9, -d / 2 + 1.25), 1.25, .55, awn, 8, .05)
    grid(s, 4.9, 1, 4.2, trim, 5, 1.7, 2.7, "F"); grid(s, 0, 2, 4.5, trim, 4, 1.4, 2, "BLR")
    cornice(k, 0, 1.2, w, d - 2.4, 9.4, trim, .4, .5); roof(k, 0, 1.2, w, d - 2.4, 9.6, wall, green=True)
    return k

# ---------------------------------------------------------------- homes
def gable(k, cx, cz, w, d, y, rise, slate, wall, over=.35, along="z"):
    """Pitched roof with thickness. Ridge runs along z (front to back) or x."""
    T = (lambda a, h, b: (cx + a, h, cz + b)) if along == "z" else (lambda a, h, b: (cx + b, h, cz + a))
    if along == "x": w, d = d, w
    a, b = w / 2, d / 2; drop = over * rise / a
    for s in (-1, 1):
        k.hull([[T(0, y + rise + .16, -b - over), T(0, y + rise + .16, b + over), T(s * (a + over), y - drop + .16, b + over), T(s * (a + over), y - drop + .16, -b - over)],
                [T(s * (a + over), y - drop + .16, -b - over), T(s * (a + over), y - drop + .16, b + over), T(s * (a + over), y - drop, b + over), T(s * (a + over), y - drop, -b - over)],
                [T(0, y + rise, -b - over), T(0, y + rise, b + over), T(s * (a + over), y - drop, b + over), T(s * (a + over), y - drop, -b - over)],
                [T(0, y + rise + .16, -b - over), T(s * (a + over), y - drop + .16, -b - over), T(s * (a + over), y - drop, -b - over), T(0, y + rise, -b - over)],
                [T(0, y + rise + .16, b + over), T(s * (a + over), y - drop + .16, b + over), T(s * (a + over), y - drop, b + over), T(0, y + rise, b + over)]], slate)
        k.poly([T(-a, y, s * b), T(a, y, s * b), T(0, y + rise, s * b)], wall, center=T(0, y, 0))

def hip(k, cx, cz, w, d, y, rise, slate, over=.4):
    a, b = w / 2 + over, d / 2 + over; r = max(0, b - a) + .3
    k.hull([[(cx - a, y, cz - b), (cx + a, y, cz - b), (cx, y + rise, cz - r)], [(cx - a, y, cz + b), (cx + a, y, cz + b), (cx, y + rise, cz + r)],
            [(cx - a, y, cz - b), (cx - a, y, cz + b), (cx, y + rise, cz + r), (cx, y + rise, cz - r)], [(cx + a, y, cz - b), (cx + a, y, cz + b), (cx, y + rise, cz + r), (cx, y + rise, cz - r)]], slate)
    k.box((cx, y - .06, cz), (2 * a, .16, 2 * b), "#f1ecdf", bottom=True)

def home(name, style, wall, slate, door, trim="#f5f0e4"):
    k = Kit(name, style * 7 + len(name)); w, d = 5.8, 6.2; h = 5.5 if style != 1 else 3.3
    k.box((0, .15, 0), (w + .3, .5, d + .3), "#a49c8c")
    mat = "masonry" if style in (3,) else "solid"
    s = body(k, 0, 0, w, d, .2, h, wall, mat, .84); f = s["F"]; top = h + .2; levels = 1 if style == 1 else 2
    for lv in range(levels):
        y = 1.75 + lv * 2.65
        for key in "FBLR":
            for u in ((-1.65, 1.65) if key != "F" or lv else (-1.65,)):
                window(s[key], u, y, 1.15, 1.35, trim, key == "F")
                if key == "F" and style in (0, 2, 4):
                    for e in (-1, 1): s[key].box(u + e * .9, y, .05, .34, 1.5, .08, door)
    if levels == 2: f.box(0, 3, .03, w + .05, .14, .1, trim)
    for u in (-w / 2, w / 2):
        for key in "FB": s[key].box(u, top / 2, 0, .2, top - .3, .1, trim)
    f.box(1.3, 1.45, .06, 1.35, 2.35, .12, trim); f.box(1.3, 1.4, .1, 1, 2.1, .12, door); f.box(1.65, 1.35, .18, .07, .07, .06, "#c9a35c")
    f.box(1.3, .2, .75, 1.9, .3, 1.4, "#b7b0a2"); f.box(1.3, .08, 1.6, 1.6, .16, .4, "#b7b0a2")
    if style == 0: gable(k, 0, 0, w, d, top, 2.3, slate, wall); f.pane(0, top + .85, .03, .7, .8, GLASS); gable(k, 1.3, -d / 2 - .75, 2, 1.3, 2.95, .65, slate, trim, .12)
    if style == 1:
        hip(k, 0, 0, w, d, top, 2.1, slate); f.box(0, 2.95, .85, w + .3, .16, 1.75, slate, bottom=True)
        for u in (-2.7, 0, 2.7): f.box(u, 1.6, 1.55, .16, 2.7, .16, trim)
        f.box(0, .22, .85, w + .2, .22, 1.7, "#a98c68")
    if style == 2:
        gable(k, 0, 0, w, d, top, 2.1, slate, wall, along="x")
        for u in (-1.5, 1.5): k.box((u, top + .85, -d / 2 + 1), (1.25, 1.35, 1.5), wall); gable(k, u, -d / 2 + 1, 1.25, 1.5, top + 1.5, .55, slate, wall, .12); f.pane(u, top + .85, -.24, .72, .85, GLASS)
        f.box(1.3, 2.85, .6, 2.1, .14, 1.2, slate, bottom=True)
        for u in (.4, 2.2): f.box(u, 1.55, 1.1, .12, 2.6, .12, trim)
    if style == 3: hip(k, 0, 0, w, d, top, 2, slate); f.box(-1.65, 1.6, .4, 1.9, 2.3, .8, trim); f.pane(-1.65, 1.75, .81, 1.6, 1.5, GLASS); f.box(-1.65, 2.82, .42, 2.1, .16, .95, slate); f.box(1.3, 2.8, .45, 1.9, .14, .9, trim, bottom=True)
    if style == 4:
        k.box((-1.6, top / 2 + .1, -d / 2 - .55), (2.5, h, 1.2), wall, mat, .84); gable(k, -1.6, -d / 2 - .2, 2.5, 2, top + .05, 1.5, slate, trim, .22)
        g = Side(k, -1.6, -d / 2 - .55, 2.5, 1.2, "F"); window(g, 0, 1.75, 1.5, 1.4, trim, True, 2); window(g, 0, 4.4, 1.3, 1.35, trim); gable(k, 0, 0, w, d, top, 2.2, slate, wall, along="x")
    if style == 5:
        k.box((0, top + .1, 0), (w + .5, .26, d + .5), "#efece4", bottom=True); k.box((1.2, top + 1.3, .8), (3, 2.2, 3.6), "#8c6a4a"); k.box((1.2, top + 2.46, .8), (3.4, .18, 4), "#efece4", bottom=True)
        Side(k, 1.2, .8, 3, 3.6, "F").pane(0, top + 1.3, .03, 2.3, 1.5, GLASS); f.box(-1.65, 3, .05, 2.4, 5.3, .1, "#8c6a4a"); f.pane(-1.65, 4.4, .12, 1.9, 1.7, GLASS); f.pane(-1.65, 1.7, .12, 1.9, 1.9, "#b9a679", "lit"); solar(k, -1.4, 1.2, top + .2, 1, 2)
    elif style != 1: k.box((-1.9, top + 1.7, 1.2), (.7, 2.6, .8), "#9a5f49", "masonry"); k.box((-1.9, top + 3.05, 1.2), (.86, .14, .96), "#d8d3c6")
    for u in (-2.4, -1.6, -.8): shrub(k, (u, 0, -d / 2 - (.55 if style != 4 else 1.6)), .36, k.rnd.choice([None, None, "#c77c86", "#d8b65a"]))
    return k

# ---------------------------------------------------------------- street furniture
def street():
    k = Kit("StreetLamp"); dark = "#2f3a3b"
    k.tube((0, 0, 0), .19, .35, dark, 8, .13); k.tube((0, .35, 0), .075, 4.3, dark, 8, .055); k.box((.42, 4.6, 0), (.95, .07, .07), dark, bottom=True); k.box((.85, 4.5, 0), (.55, .11, .24), dark); k.box((.85, 4.42, 0), (.46, .06, .18), "#fff0c4", "lit", bottom=True); yield k
    k = Kit("StreetPlanter", 3); k.box((0, .3, 0), (2.2, .6, .85), "#b5ad9d", ground=.8); k.box((0, .61, 0), (2, .06, .65), "#54432f")
    for i in range(6): shrub(k, ((i - 2.5) * .35, .62, .07 * (-1) ** i), .25, None, 2, ["pink", "white", "yellow", "violet", "red", "white"][i])
    yield k
    k = Kit("StreetBench")
    # Narrow timber slats on curved iron ends with arm rests.
    for i in range(5): k.box((0, .46 - (i == 0) * .012, -.22 + i * .1), (1.7, .03, .08), "#a47a50", bottom=True)
    for i in range(4): k.hull([[(e * .85, .56 + i * .11 + a, .235 + i * .025 + a * .22 + b) for a, b in ((0, 0), (.08, 0), (.08, .028), (0, .028))] for e in (-1, 1)] + [[(e * .85, .56 + i * .11 + a, .235 + i * .025 + a * .22 + b) for e, a in ((-1, 0), (1, 0), (1, .08), (-1, .08))] for b in (0, .028)] + [[(e * .85, .56 + i * .11 + a, .235 + i * .025 + a * .22 + b) for e, b in ((-1, 0), (1, 0), (1, .028), (-1, .028))] for a in (0, .08)], "#a47a50")
    def bar(x, pts, w=.022):
        for (z0, y0), (z1, y1) in zip(pts, pts[1:]):
            l = math.hypot(z1 - z0, y1 - y0) or 1; nz, ny = -(y1 - y0) / l * w, (z1 - z0) / l * w; q = [(y0 + ny, z0 + nz), (y1 + ny, z1 + nz), (y1 - ny, z1 - nz), (y0 - ny, z0 - nz)]
            k.hull([[(x + e * w, a, b) for a, b in q] for e in (-1, 1)] + [[(x - w, *q[i]), (x + w, *q[i]), (x + w, *q[(i + 1) % 4]), (x - w, *q[(i + 1) % 4])] for i in range(4)], dark)
    for x in (-.68, .68): bar(x, ((-.27, 0), (-.24, .2), (-.25, .43), (.2, .43), (.26, .6), (.36, 1.0))); bar(x, ((.2, .43), (.22, .2), (.32, 0))); bar(x, ((-.25, .43), (-.26, .62), (-.18, .67), (.27, .66)))
    yield k
    k = Kit("StreetShelter"); k.box((0, 2.55, 0), (3.6, .12, 1.5), "#e6e3da", bottom=True)
    for x in (-1.7, 1.7): k.box((x, 1.25, .6), (.09, 2.5, .09), dark); k.box((x, 1.25, -.4), (.09, 2.5, .09), dark)
    k.box((0, 1.4, .62), (3.3, 1.9, .04), "#8fa9ad", "glass"); k.box((0, .5, .3), (2.4, .08, .4), "#a47a50", bottom=True); k.box((1.72, 1.4, .1), (.07, 1.7, .9), "#d9a441", "lit"); yield k

def place(target, source, x, z, turn=0):
    c, s = math.cos(turn), math.sin(turn)
    for mat, (v, f, col, uv) in source.parts.items():
        V, F, C, U = target.parts.setdefault(mat, ([], [], [], [])); base = len(V)
        V += [Vector((x + p.x * c - p.z * s, p.y + .02, z + p.x * s + p.z * c)) for p in v]; F += [tuple(base + i for i in q) for q in f]; C += col; U += uv

def street_sets():
    lamp, planter, bench, shelter = list(street())
    for name, items in (("StreetSetA", ((planter, -6.2, -8, 0), (planter, 6.2, -8, 0), (bench, -3.6, -8, 0))),
                        ("StreetSetB", ((bench, 5.6, -8, 0), (planter, -6, -8, 0), (bench, 3.2, -8, 0))),
                        ("StreetSetC", ((shelter, -5.6, -8.2, 0), (planter, 6.2, -8, 0)))):
        k = Kit(name)
        for sx in (-1, 1): place(k, lamp, sx * 8.95, -8.95, 0 if sx < 0 else math.pi)
        for src, x, z, turn in items: place(k, src, x, z, turn)
        yield k

# ---------------------------------------------------------------- output
def clear():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    for m in list(bpy.data.meshes): bpy.data.meshes.remove(m)

def export(name, objs):
    for o in bpy.data.objects: o.select_set(o in objs)
    bpy.context.view_layer.objects.active = objs[0]
    tris = sum(len(p.vertices) - 2 for o in objs for p in o.data.polygons)
    lods = {f"LOD{i}": sum(len(p.vertices) - 2 for o in objs if o.name.split(".")[0].endswith(f"LOD{i}") for p in o.data.polygons) for i in range(3)}
    bpy.ops.export_scene.gltf(filepath=str(OUT / f"{name}.glb"), export_format="GLB", use_selection=True, export_yup=True, export_animations=False, export_vertex_color="ACTIVE", export_all_vertex_colors=False)
    report.append({"name": name, "triangles": tris, **({k: v for k, v in lods.items()} if lods["LOD0"] else {})})

clear()
kits = [walkup("CommercialBrick", 1, "#b0694f", "#efe4cd", "#2f4f4a", "#e8dcc0"), walkup("CommercialBuff", 2, "#cbb084", "#f5eedd", "#6b3a34", "#a8483c", 5, 5), deco(),
        curtain("CommercialGlass", 3, "#4b5b62", "#6f9aab", 8, "#d6d1c5"), curtain("CommercialOffice", 4, "#ded9cd", "#4f7c86", 6, "#8c6a4a"), balconies("CommercialFlats", 6, "#efe9dc", "#b0764e", 6), balconies("CommercialFlatsSage", 8, "#a9b8a2", "#4c5f58", 5),
        loft(), mansard("CommercialMansard", 10, "#eadcc0", "#4f5f6b", "#28423f", "#7d2f35"), mansard("CommercialMansardRose", 12, "#d8a894", "#5d5a60", "#3c3a44", "#e9dcc0"), bank(), terrace(), row(), market(),
        row("CommercialRowCool", ROW_COOL), hotel("CommercialHotel", 31, "#e6dcc6", "#fbf5e6", "#2f5a50", 6), hotel("CommercialHotelRose", 32, "#b9796a", "#f3e6d4", "#3a3f52", 5), store("CommercialStore", 33, "#d8cdb8", "#2f4f4a", "#a8483c"),
        store("CommercialStoreGrey", 34, "#b9bfbe", "#4a3b36", "#d3a24c"), showroom("CommercialShowroom", 35, "#2f3839", "#b5523f"), arcade("CommercialArcade", 36, "#c98e6c", "#2f5a50", "#e8c468"),
        # More low-rise shops, restaurants and offices, so the district does not repeat itself.
        store("CommercialStoreSage", 37, "#a9b8a2", "#35524b", "#c98a3c"), showroom("CommercialShowroomTeal", 38, "#e4e0d4", "#2f7f78"), arcade("CommercialArcadeCream", 39, "#e6d9bd", "#7a3b34", "#a8483c"), arcade("CommercialArcadeBlue", 40, "#8fa6ae", "#2f4454", "#f0e3c4"),
        curtain("CommercialOfficeLow", 41, "#d6d1c4", "#5f8f9a", 3, "#8c6a4a"), curtain("CommercialOfficeBrick", 42, "#8a5344", "#6f9aab", 3, "#d6c7a8")]
homes = [home("HomeCottage", 0, "#eef0e6", "#5c666c", "#3f6b73"), home("HomeCottageSage", 0, "#aebfa4", "#6a5a50", "#f2ead6"), home("HomeBungalow", 1, "#e8d3a4", "#7b5a4a", "#a8483c"), home("HomeBungalowBlue", 1, "#9db7c1", "#4f5a62", "#e2b659"),
         home("HomeDormer", 2, "#f3ead8", "#8a5a48", "#4c6b52"), home("HomeDormerGrey", 2, "#b7bfc0", "#48545c", "#b5523f"), home("HomeBrick", 3, "#b87358", "#4f5a62", "#2e4c55"), home("HomeBrickBuff", 3, "#cdb48a", "#6a5a50", "#7a3b34"),
         home("HomeCross", 4, "#d9b9a0", "#5c666c", "#7a4438"), home("HomeCrossWhite", 4, "#f2efe6", "#3f4a52", "#35606a"), home("HomeModern", 5, "#f0ece2", "#5c666c", "#8c6a4a")]
everything = []
for k in kits + homes + list(street_sets()): objs = k.objects(); export(k.name, objs); everything.append((k.name, objs))
(PREVIEW / "models.json").write_text(json.dumps(report, indent=1))
print("CITY_LOOK_READY", json.dumps(report))

# ---------------------------------------------------------------- contact sheets
sc = bpy.context.scene
engines = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items]
sc.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in engines else engines[0]
sc.eevee.taa_render_samples = 16
sc.view_settings.view_transform = "Standard"
sc.world = bpy.data.worlds.new("w"); sc.world.use_nodes = True; sc.world.node_tree.nodes["Background"].inputs[0].default_value = (.55, .68, .82, 1); sc.world.node_tree.nodes["Background"].inputs[1].default_value = .75
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); sun.data.energy = 3; sun.rotation_euler = (.75, .15, -.6); sc.collection.objects.link(sun)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 50; cam.data.clip_end = 900
me = bpy.data.meshes.new("floor"); me.from_pydata([(-400, -400, 0), (400, -400, 0), (400, 400, 0), (-400, 400, 0)], [], [(0, 1, 2, 3)]); fl = bpy.data.objects.new("floor", me); fm = bpy.data.materials.new("floor"); fm.use_nodes = True; fm.node_tree.nodes["Principled BSDF"].inputs[0].default_value = (.35, .36, .33, 1); me.materials.append(fm); sc.collection.objects.link(fl)
def sheet(file, prefix, gap, per, dist, height, aim):
    chosen = [(n, o) for n, o in everything if n.startswith(prefix)]
    for _, objs in everything:
        for o in objs: o.hide_render = True
    rows = math.ceil(len(chosen) / per)
    for i, (n, objs) in enumerate(chosen):
        for o in objs:
            if "LOD" in o.name and "LOD0" not in o.name: continue
            o.hide_render = False; o.location = ((i % per - (per - 1) / 2) * gap, -(i // per) * gap * 1.5, 0)
    cam.location = (dist * .28, dist, height); target = Vector((0, -(rows - 1) * gap * .6, aim)); cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
    sc.render.resolution_x, sc.render.resolution_y = 1500, 850; sc.render.filepath = str(PREVIEW / file); bpy.ops.render.render(write_still=True)
sun.rotation_euler = (-.75, .25, -.5)
sheet("commercial.png", "Commercial", 24, 7, 235, 125, 4); sheet("homes.png", "Home", 9.5, 6, 74, 26, 2.5); sheet("street.png", "Street", 21, 3, 70, 22, 0)
print("CITY_LOOK_PREVIEWS")
