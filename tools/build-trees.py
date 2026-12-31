"""City trees: fractal branches, each splitting into thinner ones down to the twigs, which carry leaf sprays.

Run: blender --background --factory-startup --python-exit-code 3 --python tools/build-trees.py
Three detail levels per tree, all grown from the same skeleton. Leaf sprays are cards cut out by
the alpha of LeafSprigs.png (tools/build-leaf-sprigs.py); wood keeps its texture place at zero.
"""
import sys
from pathlib import Path
source = (Path(__file__).resolve().parent / "build-city-look.py").read_text(encoding="utf-8")
exec(compile(source.split("clear()\nkits = [")[0], "build-city-look.py", "exec"))

class Tree:
    def __init__(self, seed): self.v, self.f, self.c, self.n, self.uv, self.rnd = [], [], [], [], [], random.Random(seed)
    def face(self, pts, color, normals, shades=None, uvs=None):
        base = len(self.v)
        for i, p in enumerate(pts): self.v.append(Vector(p)); self.c.append(mul(color, shades[i] if shades else 1)); self.n.append(normals[i].normalized()); self.uv.append(uvs[i] if uvs else (0, 0))
        self.f.append(tuple(range(base, base + len(pts))))
    def limb(self, a, b, ra, rb, color, sides):
        a, b = Vector(a), Vector(b); d = (b - a).normalized(); u = d.cross(Vector((.3, .1, 1))).normalized(); w = d.cross(u)
        for i in range(sides):
            n0, n1 = (u * math.cos(t) + w * math.sin(t) for t in (i * math.tau / sides, (i + 1) * math.tau / sides))
            k = self.rnd.uniform(.82, 1.12); self.face([a + n0 * ra, a + n1 * ra, b + n1 * rb, b + n0 * rb], mul(color, k), [n0, n1, n1, n0], [.8, .8, 1, 1])
    def stem(self, chain, color, sides, smooth=1, birch=False, flare=0, seed=0):
        """Trunk or branch in one piece: a tube along points with a thickness, curved between them, with bark laid around it.
        Bark has u below -1 (leaves have it above 0, plain colour at 0); birch has v below 0."""
        P = [Vector(p) for p, _ in chain]; R = [q for _, q in chain]; path = []
        for i in range(len(P) - 1):
            a, b, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
            for k in range(smooth): t = k / smooth; path.append((b * 1.0 + (c - a) * .5 * t + (a - b * 2.5 + c * 2 - d * .5) * t * t + (b * 1.5 - a * .5 - c * 1.5 + d * .5) * t ** 3, R[i] + (R[i + 1] - R[i]) * t))
        path.append((P[-1], R[-1])); n = len(path); around = max(1, round(math.tau * max(R) / .5)); first = len(self.v); far = .0; u = None
        phase = [random.Random(seed * 31 + j).uniform(0, math.tau) for j in range(3)]
        for i, (at, rad) in enumerate(path):
            way = (path[min(n - 1, i + 1)][0] - path[max(0, i - 1)][0]).normalized()
            u = (u - way * u.dot(way)).normalized() if u is not None else way.cross(Vector((.3, .1, 1))).normalized(); w = way.cross(u)
            if i: far += (at - path[i - 1][0]).length * around / (math.tau * max(.05, (rad + path[i - 1][1]) / 2))
            root = flare * math.exp(-max(0, at.y) / .24); steep = (path[min(n - 1, i + 1)][1] - path[max(0, i - 1)][1]) / max(.02, (path[min(n - 1, i + 1)][0] - path[max(0, i - 1)][0]).length) - root * rad / .24
            for j in range(sides + 1):
                t = math.tau * j / sides; lobes = math.sin(3 * t + phase[0]) * .6 + math.sin(5 * t + phase[1]) * .4; slope = math.cos(3 * t + phase[0]) * 1.8 + math.cos(5 * t + phase[1]) * 2
                # Roots spread in folds; higher up the stem is only a little out of round.
                fold = root * .55 + (.045 if rad > .05 else 0); grown = rad * (1 + root + fold * lobes); out = u * math.cos(t) + w * math.sin(t); turn = w * math.cos(t) - u * math.sin(t)
                self.v.append(at + out * grown); self.n.append((out - turn * slope * fold / (1 + root) - way * steep).normalized()); self.uv.append((-1.01 - around * j / sides, -.01 - far if birch else .01 + far))
                self.c.append(mul(color, (.72 if i == 0 and not flare else 1) * (1 - .3 * min(1, root))))
        for i in range(n - 1):
            for j in range(sides): a = first + i * (sides + 1) + j; self.f.append((a, a + 1, a + sides + 2, a + sides + 1))
    def blade(self, at, along, out, size, width, color, soft):
        """One folded leaf: two triangles meeting at the mid-rib."""
        side = along.cross(out)
        if side.length < .01: return
        side = side.normalized() * size * width; tip = at + along * size; mid = at + along * size * .45 + out * size * .1
        flat = soft + out * .35
        self.face([at, mid + side, tip], color, [flat + side * .5] * 3, [.8, 1, 1.08]); self.face([at, tip, mid - side], mul(color, .9), [flat - side * .5] * 3, [.8, 1.08, 1])
    def spray(self, at, along, out, size, cell, color, soft, width=1):
        """One leaf spray: a card folded a little along its twig."""
        side = along.cross(out)
        if side.length < .01: return
        side = side.normalized() * size * .5 * width; dip = out.normalized() * size * -.13; end = along * size; u, v = cell % 4 / 4, 1 - (cell // 4 + 1) / 2
        for e in (-1, 1):
            p = [at, at + side * e + dip, at + end + side * e + dip * 1.5, at + end - out.normalized() * size * .06]; t = [(u + .125, v + .004), (u + .125 + e * .121, v + .004), (u + .125 + e * .121, v + .496), (u + .125, v + .496)]; m = [soft, soft + side.normalized() * e * .45, soft + side.normalized() * e * .45, soft]; k = [.86, .92, 1.06, 1.06]
            if e < 0: p, t, m, k = p[::-1], t[::-1], m[::-1], k[::-1]
            self.face(p, color, m, k, t)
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
        attr = me.color_attributes.new("Color", "FLOAT_COLOR", "CORNER"); layer = me.uv_layers.new()
        for l in me.loops: attr.data[l.index].color = (*self.c[l.vertex_index], 1); layer.data[l.index].uv = self.uv[l.vertex_index]
        me.color_attributes.active_color = attr; me.materials.append(bpy.data.materials.get("spray") or material("spray")); me.shade_smooth()
        me.normals_split_custom_set_from_vertices([(n.x, -n.z, n.y) for n in self.n])
        o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); return o

LEVELS = 3
def skeleton(rnd, height, trunk, spread, crown, r0, angle, wobble, lift, droop, limbs):
    """The branches as whole stems [(point, thickness, generation), ...] and the twig ends as (at, way, scaffold)."""
    cy, ch = crown; middle = Vector((0, cy, 0)); wood, ends = [], []
    def room(p, d):          # how far it is to the edge of the crown this way
        q = Vector(((p.x - middle.x) / spread, (p.y - cy) / ch, (p.z - middle.z) / spread)); w = Vector((d.x / spread, d.y / ch, d.z / spread)); a, b, c = w.dot(w), q.dot(w), q.dot(q) - 1
        return max(0, (-b + math.sqrt(max(0, b * b - a * c))) / a)
    def turned(d, a, roll):
        side = d.cross(Vector((.31, .2, .93))).normalized(); other = d.cross(side); return (d * math.cos(a) + (side * math.cos(roll) + other * math.sin(roll)) * math.sin(a)).normalized()
    def grow(p, d, L, r, level, scaffold, stem=None):
        parts = 3 if level < 2 else 2; q = p; way = d; r1 = r
        if stem is None: stem = [(p - d * r * .5, r * 1.5, level), (p + d * r * 1.7, r * 1.08, level)]; wood.append(stem)   # a branch starts inside its parent, with a thick collar
        for i in range(parts):
            bend = wobble * (1 if level < 3 else 1.3); way = (way + Vector((rnd.uniform(-bend, bend), rnd.uniform(-bend, bend) + (lift if level < 3 else -droop), rnd.uniform(-bend, bend)))).normalized(); n = q + way * L / parts; r2 = r1 * .86; stem.append((n, r2, level)); q, r1 = n, r2
            if level >= 3: ends.append((n, turned(way, rnd.uniform(.5, 1), rnd.uniform(0, math.tau)), scaffold))   # leaves all along the thin wood, not only at its tips
            # Side shoots along the way keep the inside of the crown alive.
            if level in (2, 3) and i < parts - 1 or level == 1 and i > 0: a = rnd.uniform(0, math.tau); shoot = turned(way, rnd.uniform(.7, 1.1), a); ends.append((q, shoot, scaffold)) if level == 3 else grow(q, shoot, min(L * .55, room(q, shoot) * .5), r1 * .5, max(3, level + 2), scaffold)
        if level >= 4: ends.append((q, way, scaffold)); return
        n = 3 if level == 1 or rnd.random() < .45 else 2; roll = rnd.uniform(0, math.tau)
        for i in range(n):
            # One child carries on in the same stem, the others lean away; together they are as thick as what they grew from.
            a = angle * (rnd.uniform(.25, .5) if i == 0 else rnd.uniform(.8, 1.25)); c = turned(way, a, roll + i * math.tau / n + rnd.uniform(-.4, .4)); free = room(q, c); grow(q, c, max(.16, min(L * rnd.uniform(.66, .86), free * (.62 if level < 3 else .85))), r1 * (.86 if i == 0 else .62), level + 1, scaffold, stem if i == 0 else None)
    lean = Vector((rnd.uniform(-.13, .13), 0, rnd.uniform(-.13, .13))); r = r0 * 1.12; bole = [(Vector((0, -.12, 0)), r * 1.12, 0)]; wood.append(bole)
    for i in range(1, 6): f = i / 5; bole.append((Vector((lean.x * f + rnd.uniform(-.035, .035), trunk * f, lean.z * f + rnd.uniform(-.035, .035))), r * (1.1 - .2 * f), 0))
    def along(y):            # where the middle of the trunk is at this height, and how thick
        for (a, ra, _), (b, rb, _) in zip(bole, bole[1:]):
            if a.y <= y <= b.y: t = (y - a.y) / max(.001, b.y - a.y); return a.lerp(b, t), ra + (rb - ra) * t
        return bole[-1][0], bole[-1][1]
    top, thick = bole[-1][0], bole[-1][1]
    # The trunk runs on into the leading limb; the others leave it at different heights, the lowest widest.
    d = Vector((rnd.uniform(-.14, .14), 1, rnd.uniform(-.14, .14))).normalized(); grow(top, d, room(top, d) * .46, thick * .86, 1, limbs - 1, bole)
    for i in range(limbs - 1):
        a = i * 2.39996 + rnd.uniform(-.3, .3); tilt = angle * rnd.uniform(1.05, 1.5) * (1.1 - .3 * i / limbs); d = Vector((math.cos(a) * math.sin(tilt), math.cos(tilt), math.sin(a) * math.sin(tilt)))
        at, here = along(trunk * .86 + i / max(1, limbs - 2) * min(1.25, trunk * .55)); grow(at, d, room(at, d) * .46, min(thick * .56, here * .8), 1, i)
    return wood, ends
def broadleaf(name, seed, height, trunk, spread, crown, greens, bark, cell, spray=.62, full=1.0, r0=.17, angle=.62, wobble=.12, lift=.05, droop=0, limbs=6):
    """crown = (centre height, half height). Every level shares one skeleton, so a tree keeps its outline while the view moves away."""
    cy, ch = crown; tones = [rgb(g) for g in greens]; bark_ = rgb(bark); lo, hi = cy - ch, cy + ch; made = []
    wood, ends = skeleton(random.Random(seed), height, trunk, spread, crown, r0, angle, wobble, lift, droop, limbs)
    groups = {}; [groups.setdefault(s, []).append(p) for p, _, s in ends]; middle = Vector((0, cy - ch * .3, 0))
    for lod, (cards, size, deepest, sides) in enumerate(((2900, .80, 9, 8), (900, 1.26, 3, 5), (170, 2.3, 1, 3), (48, 3.9, 0, 3))[:LEVELS]):
        t = Tree(seed * 10 + lod); cards = int(cards * full)
        for k, stem in enumerate(wood):
            part = [(p, q) for p, q, level in stem if level <= deepest]; own = stem[-1][2] if k == 0 else stem[0][2]
            if len(part) > 1 and stem[0][2] <= deepest: main = k == 0; t.stem(part, bark_, (16, 9, 5, 4)[lod] if main else max(3, (11, 7, 4, 3)[lod] - 2 * stem[0][2]), (3, 2, 1, 1)[lod] if stem[0][2] < 2 else 1, "Birch" in name, .75 if main else 0, seed + k)
        if lod > 1:              # far off, a dark heart closes the gaps the few big sprays leave
            for s, ps in groups.items(): c = sum(ps, Vector()) / len(ps); t.core(c, max(.35, (sum((p - c).length for p in ps) / len(ps)) * .95), mul(tones[s % len(tones)], .46 + .16 * (c.y - lo) / (hi - lo)), 1, seed + s)
        for n in range(cards):
            p, way, s = ends[n % len(ends)] if n < len(ends) or lod else t.rnd.choice(ends); far = p - middle; edge = min(1, math.sqrt((far.x / spread) ** 2 + (far.z / spread) ** 2 + (far.y / (ch * 1.25)) ** 2))
            if lod > 1: p, way, s = t.rnd.choice(ends); far = p - middle; edge = 1
            out = (far.normalized() * .75 + Vector((0, .35, 0)) + t.direction() * .35).normalized(); along = (way * .8 + t.direction() * .85 + far.normalized() * .45 + Vector((0, -.12 - droop * 2.2, 0))).normalized(); up = max(0, min(1, (p.y - lo) / (hi - lo)))
            # The inside of the crown and its underside are in shade of their own leaves.
            light = (.50 + .30 * up + .30 * edge ** 2) * t.rnd.uniform(.86, 1.14); k = spray * size * t.rnd.uniform(.78, 1.22); start = p - along * k * (.22 if lod < 2 else .5)
            t.spray(start, along, out, k, cell, mul(t.rnd.choice(tones), light), (far.normalized() * .8 + out * .4 + Vector((0, .15, 0))).normalized())
        made.append(t.object(f"leaf_LOD{lod}"))
    return name, made

def conifer(name, seed, height, base, radius, greens, bark, droop):
    made = []; tones = [rgb(g) for g in greens]; wood = rgb(bark)
    for lod, (layers, arms, cards, heart) in enumerate(((19, 9, 4, .20), (13, 7, 2, .30), (8, 6, 1, .46), (6, 5, 1, .5))[:LEVELS]):
        t = Tree(seed * 10 + lod); t.stem([((0, height * f - .08 * (f == 0), 0), .175 * (1 - f) + .02) for f in (0, .08, .2, .45, .94)], wood, (12, 6, 3, 3)[lod], 1, False, .5, seed); n = 7 if lod < 2 else 5
        for i in range(n):              # a dark heart, seen only as depth between the boughs
            a, b = (math.tau * j / n for j in (i, i + 1)); r = radius * heart; p = [Vector((math.cos(a) * r, base + .25, math.sin(a) * r)), Vector((math.cos(b) * r, base + .25, math.sin(b) * r)), Vector((0, height * .93, 0))]
            t.face(p, mul(tones[0], .30 if lod < 2 else .5), [Vector((q.x, .3, q.z)) if abs(q.x) + abs(q.z) > .01 else Vector((0, 1, 0)) for q in p])
        for layer in range(layers):
            f = layer / layers; reach = radius * (1 - f) ** .82 + .16
            for arm in range(arms):
                # Boughs stand in loose whorls, none quite like the next.
                a = math.tau * (arm + .5 * (layer % 2)) / arms + t.rnd.uniform(-.2, .2); L = reach * t.rnd.uniform(.80, 1.12); y = base + (height - base) * f ** .92 + t.rnd.uniform(-.09, .09); d = Vector((math.cos(a), 0, math.sin(a))); side = Vector((-d.z, 0, d.x))
                c = mul(t.rnd.choice(tones), (.62 + .46 * f) * t.rnd.uniform(.84, 1.14)); fall = droop + .10 - .42 * f; way = (d + Vector((0, -fall, 0))).normalized(); up = (Vector((0, 1, 0)) + d * fall).normalized(); soft = (d * .8 + Vector((0, .75, 0))).normalized(); root = Vector((0, y, 0)) + d * (.05 * L)
                t.spray(root, way, up, L * (1.02 if lod < 2 else 1.12), 6, c, soft, .92 if lod < 2 else 1.25)
                for k in range(1, cards):   # more needles beside and under it, so a bough has thickness
                    e = -1 if k % 2 else 1; turn = (way + side * e * (.42 if k < 3 else .1) + Vector((0, -.10 * k, 0))).normalized(); t.spray(root + way * L * (.22 if k < 3 else .1), turn, up, L * (.72 if k < 3 else .80), 6, mul(c, .86 + .07 * k), soft, .95)
        for e in range(3 if lod < 2 else 2): d = Vector((math.cos(e * 1.05), 0, math.sin(e * 1.05))); t.spray(Vector((0, height * .86, 0)), Vector((0, 1, 0)), d, height * .15, 6, mul(tones[-1], 1.05), d, .5)
        made.append(t.object(f"leaf_LOD{lod}"))
    return name, made

# Leaf colours of maple, linden, oak and plane.
M = ["#6f9440", "#7fa348", "#5d8438", "#8bad50"]; L = ["#86a24a", "#78963f", "#97b058"]; O = ["#58793a", "#678943", "#4c6c34", "#759449"]; P = ["#7b9a4b", "#6a8b41", "#8fa95a"]
clear(); everything = []
specs = [lambda: broadleaf("TreeMaple", 1, 7.4, 2.1, 2.45, (4.85, 2.35), M, "#6e5a49", 0),
         lambda: broadleaf("TreeLinden", 2, 7.8, 2.2, 1.95, (5.1, 2.7), L, "#7c6c5b", 1, .56, angle=.5, lift=.10, limbs=7),
         lambda: broadleaf("TreeOak", 3, 7.2, 1.9, 2.95, (4.6, 2.05), O, "#5f5040", 2, .66, 1.15, .22, .78, .24, .02, limbs=6),
         lambda: broadleaf("TreeBirch", 4, 8.2, 2.5, 1.55, (5.35, 2.75), ["#9ab35c", "#8aa650", "#abc06c"], "#d5d0c4", 3, .52, .95, .11, .42, .10, .10, .16, 7),
         lambda: conifer("TreePine", 5, 8.4, 1.1, 2.0, ["#3f6446", "#4a7150", "#577c56"], "#66503f", .34),
         lambda: broadleaf("TreePlane", 6, 8.6, 2.9, 2.5, (5.8, 2.55), P, "#a39a86", 4, .68, 1, .19, .6, .14),
         lambda: broadleaf("TreeCherry", 7, 5.6, 1.5, 2.15, (3.75, 1.6), ["#e3a9b6", "#eec3ca", "#d893a5", "#f3d6d8"], "#6b4a42", 5, .54, 1.25, .14, .72, .2),
         lambda: conifer("TreeSpruce", 8, 7.2, .5, 1.75, ["#4c6f62", "#5b7f70", "#44665a"], "#5e4b3c", .16),
         lambda: broadleaf("TreeMapleB", 21, 6.8, 1.9, 2.6, (4.5, 2.15), M[1:] + ["#94a84a"], "#6a5747", 0, limbs=5),
         lambda: broadleaf("TreeLindenB", 22, 8.3, 2.3, 1.8, (5.4, 2.9), L, "#76675a", 7, .56, angle=.46, lift=.12, limbs=8),
         lambda: broadleaf("TreeOakB", 23, 6.7, 1.7, 3.05, (4.25, 1.95), O, "#62523f", 2, .66, 1.15, .23, .84, .27, .01, limbs=5),
         lambda: broadleaf("TreePlaneB", 24, 8.1, 2.6, 2.65, (5.4, 2.45), P, "#a89f8a", 4, .68, 1, .19, .66, .16, limbs=5)]
for make in specs: name, objs = make(); export(name, objs); everything.append((name, objs))
(PREVIEW / "trees.json").write_text(json.dumps(report, indent=1)); print("TREES_READY", [(r["name"], r["LOD0"], r["LOD1"], r["LOD2"]) for r in report])
exec(compile("sc = bpy.context.scene" + source.split("sc = bpy.context.scene", 1)[1].split("sun.rotation_euler = (-.75")[0], "sheets", "exec"))
card = bpy.data.materials.get("spray"); nodes, links = card.node_tree.nodes, card.node_tree.links; image = nodes.new("ShaderNodeTexImage"); image.image = bpy.data.images.load(str(OUT / "LeafSprigs.png")); split = nodes.new("ShaderNodeSeparateXYZ"); place = nodes.new("ShaderNodeUVMap"); isleaf = nodes.new("ShaderNodeMath"); isleaf.operation = "LESS_THAN"; isleaf.inputs[1].default_value = .0005; most = nodes.new("ShaderNodeMath"); most.operation = "MAXIMUM"; hard = nodes.new("ShaderNodeMath"); hard.operation = "GREATER_THAN"; hard.inputs[1].default_value = .5
links.new(place.outputs[0], split.inputs[0]); links.new(split.outputs[0], isleaf.inputs[0]); links.new(image.outputs["Alpha"], most.inputs[0]); links.new(isleaf.outputs[0], most.inputs[1]); links.new(most.outputs[0], hard.inputs[0]); links.new(hard.outputs[0], next(n for n in nodes if n.type == "BSDF_PRINCIPLED").inputs["Alpha"])
sun.rotation_euler = (-.75, .25, -.5); sheet("trees.png", "Tree", 6.6, 8, 58, 13, 3.6)
for n, objs in everything:             # the middle level is what most town views show
    for o in objs: o.name = o.name.replace("LOD0", "NEAR").replace("LOD1", "LOD0", 1)
for n, objs in everything:
    for o in objs: o.hide_render = "NEAR" in o.name
sheet_objs = [(n, [o for o in objs if "NEAR" not in o.name]) for n, objs in everything]; hidden = [o for _, objs in everything for o in objs if "NEAR" in o.name]
everything = sheet_objs; sheet("trees-middle.png", "Tree", 6.6, 8, 58, 13, 3.6)
