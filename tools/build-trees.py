"""City trees: real branches carrying thousands of separate leaves.

Run: blender --background --factory-startup --python-exit-code 3 --python tools/build-trees.py
Three detail levels per tree. Leaves are geometry (no transparency), shaded with
normals that follow the crown, so foliage looks soft and stays cheap to draw.
"""
import sys
from pathlib import Path
source = (Path(__file__).resolve().parent / "build-city-look.py").read_text(encoding="utf-8")
exec(compile(source.split("clear()\nkits = [")[0], "build-city-look.py", "exec"))

class Tree:
    def __init__(self, seed): self.v, self.f, self.c, self.n, self.rnd = [], [], [], [], random.Random(seed)
    def face(self, pts, color, normals, shades=None):
        base = len(self.v)
        for i, p in enumerate(pts): self.v.append(Vector(p)); self.c.append(mul(color, shades[i] if shades else 1)); self.n.append(normals[i].normalized())
        self.f.append(tuple(range(base, base + len(pts))))
    def limb(self, a, b, ra, rb, color, sides):
        a, b = Vector(a), Vector(b); d = (b - a).normalized(); u = d.cross(Vector((.3, .1, 1))).normalized(); w = d.cross(u)
        for i in range(sides):
            n0, n1 = (u * math.cos(t) + w * math.sin(t) for t in (i * math.tau / sides, (i + 1) * math.tau / sides))
            k = self.rnd.uniform(.82, 1.12); self.face([a + n0 * ra, a + n1 * ra, b + n1 * rb, b + n0 * rb], mul(color, k), [n0, n1, n1, n0], [.8, .8, 1, 1])
    def blade(self, at, along, out, size, width, color, soft):
        """One folded leaf: two triangles meeting at the mid-rib."""
        side = along.cross(out)
        if side.length < .01: return
        side = side.normalized() * size * width; tip = at + along * size; mid = at + along * size * .45 + out * size * .1
        flat = soft + out * .35
        self.face([at, mid + side, tip], color, [flat + side * .5] * 3, [.8, 1, 1.08]); self.face([at, tip, mid - side], mul(color, .9), [flat - side * .5] * 3, [.8, 1.08, 1])
    def direction(self):
        z = self.rnd.uniform(-1, 1); a = self.rnd.uniform(0, math.tau); r = math.sqrt(1 - z * z); return Vector((r * math.cos(a), z, r * math.sin(a)))
    def core(self, at, r, color, sub, seed):
        import bmesh
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1)
        for fc in bm.faces:
            pts, ns = [], []
            for v in fc.verts:
                p = v.co.normalized(); q = p * r * (1 + .3 * noise.noise(p * 2.3 + Vector((seed, 0, 1)))); pts.append(at + Vector((q.x, q.y * .85, q.z))); ns.append(p)
            if (pts[1] - pts[0]).cross(pts[2] - pts[0]).dot(ns[0]) < 0: pts.reverse(); ns.reverse()
            self.face(pts, mul(color, self.rnd.uniform(.8, 1.2)), ns, [.75 + .3 * n.y for n in ns])
        bm.free()
    def object(self, name):
        me = bpy.data.meshes.new(name); me.from_pydata([(p.x, -p.z, p.y) for p in self.v], [], self.f)
        attr = me.color_attributes.new("Color", "FLOAT_COLOR", "CORNER"); me.uv_layers.new()
        for l in me.loops: attr.data[l.index].color = (*self.c[l.vertex_index], 1)
        me.color_attributes.active_color = attr; me.materials.append(bpy.data.materials.get("leaf") or material("leaf")); me.shade_smooth()
        me.normals_split_custom_set_from_vertices([(n.x, -n.z, n.y) for n in self.n])
        o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); return o

def broadleaf(name, seed, height, trunk, spread, crown, greens, bark, leaf, density=1.0, clumps=13, r0=.17, droop=0):
    """crown = (centre height, half height). Clumps of leaves sit on the ends of real limbs."""
    rnd = random.Random(seed); cy, ch = crown; pads = []
    for i in range(clumps):
        t = (i + .5) / clumps; y = 1 - 2 * t; a = i * 2.39996 + rnd.uniform(-.35, .35); ring = math.sqrt(max(0, 1 - y * y)); k = rnd.uniform(.62, .92)
        # Fuller below the middle, narrower at the top, like an open-grown street tree.
        pads.append((Vector((math.cos(a) * ring * spread * k, cy + y * ch * .78 + rnd.uniform(-.15, .2), math.sin(a) * ring * spread * k)), rnd.uniform(.78, 1.12) * spread * .47))
    pads.append((Vector((rnd.uniform(-.2, .2), cy + ch * .1, rnd.uniform(-.2, .2))), spread * .62)); lo, hi = cy - ch, cy + ch; made = []
    tones = [rgb(g) for g in greens]; wood = rgb(bark)
    for lod, (count, size, sub, sides) in enumerate(((1900, .98, 1, 7), (860, 1.45, 1, 5), (130, 2.9, 1, 3))):
        t = Tree(seed * 10 + lod); lean = Vector((rnd.uniform(-.12, .12), 0, rnd.uniform(-.12, .12))) if lod == 0 else lean
        fork = lean + Vector((0, trunk, 0)); t.limb((0, 0, 0), (lean.x * .2, .35, lean.z * .2), r0 * 1.7, r0 * 1.12, wood, sides); t.limb((lean.x * .2, .35, lean.z * .2), fork, r0 * 1.12, r0 * .8, wood, sides)
        if lod < 2:
            t.limb(fork, (lean.x, cy + ch * .35, lean.z), r0 * .75, r0 * .2, wood, max(4, sides - 2))
            for at, r in pads[:-1]:
                start = fork + Vector((0, max(0, (at.y - trunk) * .35), 0)); knee = start.lerp(at, .55) + Vector((0, -.12, 0)); t.limb(start, knee, r0 * .42, r0 * .24, wood, 4 if lod == 0 else 3)
                if lod == 0: t.limb(knee, at, r0 * .24, r0 * .08, wood, 3)
        for i, (at, r) in enumerate(pads):
            shade = .3 + .2 * (at.y - lo) / (hi - lo)
            # Up close a solid core reads as a dark ball, so shaded inner leaves fill the clump instead.
            if lod == 0:
                for _ in range(int(count * density * .02)):
                    d = t.direction(); p = at + Vector((d.x, d.y * .85, d.z)) * r * t.rnd.uniform(.15, .55); way = (t.direction() + Vector((0, -.3, 0))).normalized()
                    for turn in (way, t.direction()): t.blade(p, turn, d, leaf * size * t.rnd.uniform(1.1, 1.5), .5, mul(t.rnd.choice(tones), (shade + .12) * t.rnd.uniform(.85, 1.15)), d)
            elif lod == 1 or i % 2 == 0 or i == len(pads) - 1: t.core(at, r * (.4 if lod == 1 else 1.0), mul(tones[i % len(tones)], shade + (.15 if lod == 1 else .4)), sub, seed + i)
        total = sum(r * r for _, r in pads); middle = Vector((0, cy - ch * .25, 0))
        for i, (at, r) in enumerate(pads):
            for _ in range(int(count * density * r * r / total)):
                d = t.direction(); p = at + Vector((d.x, d.y * .85, d.z)) * r * (t.rnd.uniform(.6, .85) if t.rnd.random() < .35 else t.rnd.uniform(.85, 1.1))
                if any(j != i and (p - q).length < s * .62 for j, (q, s) in enumerate(pads)): continue
                out = (d * .8 + (p - middle).normalized() * .7).normalized(); way = t.direction(); along = (way - out * way.dot(out) * .7 + Vector((0, -.25 - droop, 0))).normalized()
                up = (p.y - lo) / (hi - lo); sun = (.6 + .42 * up + .12 * d.y) * min(1, .45 + .62 * (p - at).length / r); c = mul(t.rnd.choice(tones), sun * t.rnd.uniform(.84, 1.16)); s = leaf * size * t.rnd.uniform(.75, 1.25)
                if lod == 0:           # a sprig of three leaves
                    twist = t.direction() * .75
                    for turn in (along, (along + twist).normalized(), (along - twist).normalized()): t.blade(p, turn, out, s, .3, mul(c, t.rnd.uniform(.92, 1.08)), out)
                else: t.blade(p, along, out, s, .42, c, out)
        made.append(t.object(f"leaf_LOD{lod}"))
    return name, made

def conifer(name, seed, height, base, radius, greens, bark, droop):
    made = []; tones = [rgb(g) for g in greens]; wood = rgb(bark)
    for lod, (layers, arms, parts) in enumerate(((17, 11, 5), (11, 8, 2), (7, 6, 1))):
        t = Tree(seed * 10 + lod); t.limb((0, 0, 0), (0, height * .94, 0), .17, .03, wood, (7, 5, 3)[lod]); n = 8 if lod < 2 else 5
        for i in range(n):              # dark inner mass, hidden behind the boughs
            a, b = (math.tau * j / n for j in (i, i + 1)); r = radius * (.5 if lod < 2 else .68); p = [Vector((math.cos(a) * r, base + .1, math.sin(a) * r)), Vector((math.cos(b) * r, base + .1, math.sin(b) * r)), Vector((0, height * .97, 0))]
            t.face(p, mul(tones[0], .42 if lod < 2 else .62), [Vector((q.x, .3, q.z)) if q.length_squared > 0 and abs(q.x) + abs(q.z) > .01 else Vector((0, 1, 0)) for q in p])
        for layer in range(layers):
            f = layer / layers; y = base + (height - base) * f ** .92; reach = radius * (1 - f) ** .82 + .12
            for arm in range(arms):
                a = math.tau * (arm + .5 * (layer % 2)) / arms + t.rnd.uniform(-.16, .16); L = reach * t.rnd.uniform(.82, 1.14); d = Vector((math.cos(a), 0, math.sin(a))); side = Vector((-d.z, 0, d.x)); root = Vector((0, y + .12 * reach, 0))
                c = mul(t.rnd.choice(tones), (.66 + .42 * f) * t.rnd.uniform(.88, 1.12)); sag = droop * L
                spine = lambda q: root + d * L * q + Vector((0, -sag * q * q + .06 * L * q, 0))
                if parts == 1: t.blade(root, (spine(1) - root).normalized(), Vector((0, 1, 0)), L * 1.05, .48, c, (d + Vector((0, .55, 0))).normalized()); continue
                for k in range(parts):  # side sprays give the feathered outline
                    q = .22 + .78 * k / max(1, parts - 1) * .72; s = L * (.62 - .3 * q) * (1.35 if lod else 1); soft = (d + Vector((0, .6, 0))).normalized()
                    for e in (-1, 1): t.blade(spine(q), (d * .8 + side * e * .75 + Vector((0, -droop * .7, 0))).normalized(), Vector((0, 1, 0)), s, .27 if lod == 0 else .36, mul(c, .84 + .3 * q), soft)
                t.blade(spine(.55), (spine(1) - spine(.55)).normalized(), Vector((0, 1, 0)), L * .52, .26, mul(c, 1.12), (d + Vector((0, .6, 0))).normalized())
        made.append(t.object(f"leaf_LOD{lod}"))
    return name, made

clear(); everything = []
specs = [lambda: broadleaf("TreeMaple", 1, 7.4, 2.1, 2.45, (4.85, 2.35), ["#6f9440", "#7fa348", "#5d8438", "#8bad50"], "#6e5a49", .3),
         lambda: broadleaf("TreeLinden", 2, 7.8, 2.2, 1.95, (5.1, 2.7), ["#86a24a", "#78963f", "#97b058"], "#7c6c5b", .28, clumps=14),
         lambda: broadleaf("TreeOak", 3, 7.2, 1.9, 2.95, (4.6, 2.05), ["#58793a", "#678943", "#4c6c34", "#759449"], "#5f5040", .32, 1.15, 16, .22),
         lambda: broadleaf("TreeBirch", 4, 8.2, 2.5, 1.55, (5.35, 2.75), ["#9ab35c", "#8aa650", "#abc06c"], "#d5d0c4", .22, .95, 12, .11, .45),
         lambda: conifer("TreePine", 5, 8.4, 1.1, 2.0, ["#3f6446", "#4a7150", "#577c56"], "#66503f", .34),
         lambda: broadleaf("TreePlane", 6, 8.6, 2.9, 2.5, (5.8, 2.55), ["#7b9a4b", "#6a8b41", "#8fa95a"], "#a39a86", .34, 1, 14, .19),
         lambda: broadleaf("TreeCherry", 7, 5.6, 1.5, 2.15, (3.75, 1.6), ["#e3a9b6", "#eec3ca", "#d893a5", "#f3d6d8"], "#6b4a42", .2, 1.1, 12, .14),
         lambda: conifer("TreeSpruce", 8, 7.2, .5, 1.75, ["#4c6f62", "#5b7f70", "#44665a"], "#5e4b3c", .16)]
for make in specs: name, objs = make(); export(name, objs); everything.append((name, objs))
(PREVIEW / "trees.json").write_text(json.dumps(report, indent=1)); print("TREES_READY", [(r["name"], r["LOD0"], r["LOD1"], r["LOD2"]) for r in report])
exec(compile("sc = bpy.context.scene" + source.split("sc = bpy.context.scene", 1)[1].split("sun.rotation_euler = (-.75")[0], "sheets", "exec"))
sun.rotation_euler = (-.75, .25, -.5); sheet("trees.png", "Tree", 6.6, 8, 58, 13, 3.6)
for n, objs in everything:             # the middle level is what most town views show
    for o in objs: o.name = o.name.replace("LOD0", "NEAR").replace("LOD1", "LOD0", 1)
for n, objs in everything:
    for o in objs: o.hide_render = "NEAR" in o.name
sheet_objs = [(n, [o for o in objs if "NEAR" not in o.name]) for n, objs in everything]; hidden = [o for _, objs in everything for o in objs if "NEAR" in o.name]
everything = sheet_objs; sheet("trees-middle.png", "Tree", 6.6, 8, 58, 13, 3.6)
