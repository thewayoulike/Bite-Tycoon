"""Forest trees: the city's leafy trees with two lighter levels for the hills, plus a tall jungle tree.

Run: blender --background --factory-startup --python-exit-code 3 --python tools/build-forest.py
Every level shares one skeleton, so a tree holds its outline while the view moves away.
The near levels of the seven city species come from tools/build-trees.py and are not exported twice.
"""
from pathlib import Path
source_ = (Path(__file__).resolve().parent / "build-trees.py").read_text(encoding="utf-8")
def swap(a, b):
    global source_
    assert source_.count(a) == 1, a; source_ = source_.replace(a, b)
swap("LEVELS = 3", "LEVELS = 4")
listed_ = source_.split("specs = [", 1)[1].split("]\nfor make in specs")[0]
exec(compile(source_.split("clear(); everything = []")[0], "build-trees.py", "exec"))

# ---------------------------------------------------------------- jungle
def trunk_(t, h, r0, r1, colour, sides, rings, flare=2.4, lean=(0, 0), roots=5):
    """Fluted bark that spreads into buttress roots at the ground."""
    # One skin from the roots to the crown: shared points, soft light, and bark laid around it (see Tree.stem for the bark's place).
    wood = rgb(colour); ph = t.rnd.uniform(0, 6); first = len(t.v); around = max(2, round(math.tau * r0 / .75)); bow = (t.rnd.uniform(-.16, .16), t.rnd.uniform(-.16, .16))
    def P(i, q):
        a = i * math.tau / sides; y = h * q ** 1.6; spread = math.exp(-y / 1.5); r = (r0 + (r1 - r0) * (y / h) ** .8) * (1 + spread * flare * (.45 + .55 * max(0, math.cos(roots * a + ph)))) * (1 + .06 * math.cos(3 * a + ph * 2 + y * .25) + .03 * math.cos(7 * a + y * .5)); bend = math.sin(y / h * math.pi * 1.6) * r0
        return Vector((math.cos(a) * r + lean[0] * (y / h) ** 2 + bow[0] * bend, y - .25, math.sin(a) * r + lean[1] * (y / h) ** 2 + bow[1] * bend))
    for j in range(rings + 1):
        q = j / rings
        for i in range(sides + 1):
            at = P(i, q); round_ = P(i + .2, q) - P(i - .2, q); up = P(i, min(1, q + .02)) - P(i, max(0, q - .02)); n = up.cross(round_).normalized(); a = i * math.tau / sides
            if n.x * math.cos(a) + n.z * math.sin(a) < 0: n = -n
            t.v.append(at); t.n.append(n); t.uv.append((-1.01 - around * i / sides, .01 + h * q ** 1.6 / .75)); t.c.append(mul(wood, .62 + .38 * min(1, j / rings * 5)))
    for j in range(rings):
        for i in range(sides): a = first + j * (sides + 1) + i; t.f.append((a, a + sides + 1, a + sides + 2, a + 1))
def crown_(t, pads, count, size, leaf, tones, lo, hi, cores, detail, cell=1):
    """Clumps of leaf sprigs around shaded hearts."""
    total = sum(r * r for _, r in pads); middle = Vector((0, lo, 0))
    for i, (at, r) in enumerate(pads):
        if cores < 99 and (i % cores == 0 or i == len(pads) - 1): t.core(at, r * (.34 if detail == 0 else .5 if detail == 1 else .74), mul(tones[i % len(tones)], .42 if detail < 2 else .5), 1, 40 + i)
        for _ in range(int(count * r * r / total)):
            d = t.direction(); d.y = abs(d.y) * .9 - .25; d.normalize(); p = at + Vector((d.x, d.y * .82, d.z)) * r * t.rnd.uniform(.72, 1.08)
            if any(j != i and (p - q).length < s * .55 for j, (q, s) in enumerate(pads)): continue
            out = (d * .7 + Vector((0, .55, 0))).normalized(); way = t.direction(); along = (way - out * way.dot(out) * .75 + Vector((0, -.22, 0))).normalized(); up = (p.y - lo) / (hi - lo); c = mul(t.rnd.choice(tones), (.52 + .5 * up + .16 * d.y) * t.rnd.uniform(.82, 1.18)); s = leaf * size * t.rnd.uniform(.75, 1.25)
            # The city trees' own leaf sprays, cut out of the picture of real leaves.
            t.spray(p - along * s * .3, along, out, s, cell, c, (d * .8 + out * .4 + Vector((0, .15, 0))).normalized())
def giant(name, seed, h, spread, greens, bark, flat, clumps, r0):
    made = []; tones = [rgb(g) for g in greens]; rnd = random.Random(seed); pads = []; lean = (rnd.uniform(-.6, .6), rnd.uniform(-.6, .6))
    for i in range(clumps): a = i * 2.39996 + rnd.uniform(-.3, .3); q = math.sqrt((i + .5) / clumps); pads.append((Vector((lean[0] + math.cos(a) * q * spread, h + flat * (1 - q * q) + rnd.uniform(-1.1, .7), lean[1] + math.sin(a) * q * spread)), rnd.uniform(.85, 1.2) * spread * .43))
    pads.append((Vector((lean[0], h + flat * .7, lean[1])), spread * .5)); pads += [(p + Vector((p.x * -.1, -1.7 + rnd.uniform(-.4, .3), p.z * -.1)), r * .72) for p, r in pads[2:clumps:3]]; pads.append(pads.pop(clumps)); lo, hi = h - 2.6, h + flat + 2.4
    for lod, (count, size, sides, rings, cores) in enumerate(((1900, 1.0, 24, 14, 99), (720, 1.55, 13, 6, 99), (230, 2.6, 6, 3, 1), (64, 4.6, 4, 1, 3))):
        t = Tree(seed * 10 + lod); trunk_(t, h - .6, r0, r0 * .5, bark, sides, rings, 2.4 if lod < 3 else .5, lean)
        if lod < 2:
            top = Vector((lean[0] * .72, h - 2.4, lean[1] * .72))
            for at, r in pads[:-1]: t.stem([(top - Vector((0, .5, 0)), r0 * .5), (top.lerp(at, .12) + Vector((0, .05, 0)), r0 * .36), (top.lerp(at, .5) + Vector((0, -.3, 0)), r0 * .22), (at, r0 * .07)], rgb(bark), 8 if lod == 0 else 4, 3 if lod == 0 else 1, False, 0, seed)
            # Vines: one climbing the trunk, others hanging free from the boughs.
            for v in range(9 if lod == 0 else 5):
                at, r = pads[(v * 3) % clumps]; x, z = at.x * .92, at.z * .92; L = t.rnd.uniform(.35, .85) * h; n = 14 if lod == 0 else 5; w = .022 if lod == 0 else .04
                for i in range(n):
                    y0, y1 = at.y - L * i / n, at.y - L * (i + 1) / n; s0, s1 = math.sin(i * .9 + v) * .07, math.sin((i + 1) * .9 + v) * .07; t.face([(x + s0 - w, y0, z), (x + s1 - w, y1, z), (x + s1 + w, y1, z), (x + s0 + w, y0, z)], rgb("#4d6130"), [Vector((0, .4, 1))] * 4)
                    for _ in range(3 if lod == 0 else 2): d = t.direction(); d.y = -.4; t.blade(Vector((x + s0, y0, z)), d.normalized(), Vector((0, 1, 0)), .3 if lod == 0 else .55, .5, mul(tones[(v + i) % len(tones)], t.rnd.uniform(.7, 1)), Vector((d.x, .6, d.z)))
            if lod == 0:
                for i in range(46): q = i / 46; a = q * 9; y = q * h * .7; rr = r0 * (1 - .4 * q) * (1 + 1.1 * math.exp(-y / 1.15)) + .03; d = Vector((math.cos(a), 0, math.sin(a))); at = d * rr + Vector((lean[0] * (y / h) ** 2, y, lean[1] * (y / h) ** 2)); [t.blade(at, (Vector((-d.z, 0, d.x)) * e + Vector((0, t.rnd.uniform(-.6, .4), 0)) + d * .4).normalized(), d, .3, .55, mul(t.rnd.choice(tones), t.rnd.uniform(.65, .95)), d) for e in (-1, 1)]
        crown_(t, pads, count, size, 1.35, tones, lo, hi, cores, lod, 1 if name.endswith('A') else 7); made.append(t.object(f"leaf_LOD{lod}"))
    return name, made
def palm(name, seed, h, fronds, L, greens, bark="#8b7355"):
    made = []; tones = [rgb(g) for g in greens]; rnd = random.Random(seed); bend = (rnd.uniform(.5, 1.1), rnd.uniform(-.5, .5)); plan = [(i * 2.39996, rnd.uniform(.82, 1.1), (i / fronds)) for i in range(fronds)]
    for lod, (sides, rings, pairs, seg) in enumerate(((10, 18, 15, 9), (7, 6, 8, 5), (4, 2, 0, 3), (3, 1, 0, 2))):
        t = Tree(seed * 10 + lod); B = lambda q: Vector((bend[0] * q * q, h * q - .2, bend[1] * q * q)); top = B(1)
        r = lambda q: .24 * (1 - .5 * q) + .16 * math.exp(-q * h / .5); near_ = max(rings, 1) * (3 if lod == 0 else 1)
        # The rings old fronds leave: a soft swelling every hand's breadth, on one unbroken trunk.
        t.stem([(B(i / near_), r(i / near_) * ((1.07, .97, .93)[i % 3] if lod == 0 else 1)) for i in range(near_ + 1)], rgb(bark), sides + 2 if lod < 2 else sides, 1, False, 0, seed)
        if lod == 0: [t.core(top + Vector((math.cos(a) * .24, -.3, math.sin(a) * .24)), .15, rgb("#7a5a30"), 1, 3) for a in (0, 2.1, 4.2)]
        for a, k, age in plan:
            d = Vector((math.cos(a), 0, math.sin(a))); side = Vector((-d.z, 0, d.x)); rise_ = 1.05 - age * 1.1; l = L * k; S = lambda q: top + d * (l * (q - .12 * q * q)) + Vector((0, l * (rise_ * q * .75 - q * q * (.62 + .25 * age)), 0)); c = mul(tones[int(a * 7) % len(tones)], t.rnd.uniform(.86, 1.12) * (1 - .22 * age))
            if pairs:
                for i in range(seg): t.limb(S(i / seg), S((i + 1) / seg), .035 * (1 - i / seg) + .008, .035 * (1 - (i + 1) / seg) + .006, mul(c, 1.15), 3)
                for i in range(pairs):
                    q = .1 + .9 * (i + .5) / pairs; at = S(q); tip = (S(min(1, q + .05)) - S(q - .05)).normalized(); up = side.cross(tip).normalized(); up = up if up.y > 0 else -up; w = l * .34 * math.sin(math.pi * (.12 + .8 * q)) + .1
                    for e in (-1, 1): t.blade(at, (side * e + tip * .75 - up * .32).normalized(), up, w, .13 if lod == 0 else .24, mul(c, .88 + .3 * q), (up + side * e * .3).normalized())
            else:
                for i in range(seg):
                    q0, q1 = i / seg, (i + 1) / seg; a0, a1 = S(q0), S(q1); w = lambda q: l * .27 * math.sin(math.pi * (.1 + .85 * q))
                    for e in (-1, 1): p = [a0, a1, a1 + side * e * w(q1) - Vector((0, w(q1) * .4, 0)), a0 + side * e * w(q0) - Vector((0, w(q0) * .4, 0))]; t.face(p if e > 0 else p[::-1], mul(c, .86), [Vector((0, 1, 0)) + side * e * .3 + d * .2] * 4)
        made.append(t.object(f"leaf_LOD{lod}"))
    return name, made
def broadplant(name, seed, count, L, width, stem, greens, arch=.75):
    """Banana-like plant: a few huge ribbed leaves arching from a fleshy stem."""
    made = []; tones = [rgb(g) for g in greens]
    for lod, (seg, ribs) in enumerate(((7, True), (4, False), (2, False), (2, False))):
        t = Tree(seed); 
        if stem: t.limb((0, -.1, 0), (0, stem, 0), .13, .08, rgb("#7f9a4a"), 8 if lod == 0 else 4)
        for n in range(count):
            a = n * 2.39996; d = Vector((math.cos(a), 0, math.sin(a))); side = Vector((-d.z, 0, d.x)); k = L * t.rnd.uniform(.75, 1.1); up_ = t.rnd.uniform(.75, 1.15); S = lambda q: Vector((0, stem, 0)) + d * k * (.1 * q + .75 * q * q * .9 + .18 * q) + Vector((0, k * (up_ * q - arch * q * q), 0)); W = lambda q: 0 if q < .16 else k * width * math.sin(math.pi * min(1, (q - .16) / .84) ** .8) ; c = mul(t.rnd.choice(tones), t.rnd.uniform(.85, 1.15))
            for i in range(seg):
                q0, q1 = i / seg, (i + 1) / seg; a0, a1 = S(q0), S(q1); t.limb(a0, a1, .025, .02, mul(c, 1.4), 3) if lod < 2 else None
                for e in (-1, 1):
                    f = Vector((0, .3, 0)); p = [a0, a1, a1 + side * e * W(q1) + f * W(q1), a0 + side * e * W(q0) + f * W(q0)]; nn = Vector((0, 1, 0)) - side * e * .3 + d * .15
                    if (p[2] - p[1]).length + (p[3] - p[0]).length > .01: t.face(p if e > 0 else p[::-1], mul(c, (.92 if i % 2 else 1.04) if ribs else 1), [nn] * 4, [1.12, 1.12, .9, .9] if e > 0 else [.9, .9, 1.12, 1.12])
        made.append(t.object(f"leaf_LOD{lod}"))
    return name, made
def fern(name, seed):
    made = []; tones = [rgb(g) for g in ("#4f8a34", "#5f9a3c", "#3f7a30")]
    for lod, (n, pairs) in enumerate(((11, 11), (9, 5), (7, 0), (7, 0))):
        t = Tree(seed)
        for i in range(n):
            a = i * 2.39996; d = Vector((math.cos(a), 0, math.sin(a))); side = Vector((-d.z, 0, d.x)); L = t.rnd.uniform(.95, 1.35); S = lambda q: d * L * q * .95 + Vector((0, L * (1.5 * q - 1.15 * q * q), 0)); c = mul(t.rnd.choice(tones), t.rnd.uniform(.85, 1.15))
            if pairs: [t.blade(S(.08 + .9 * j / pairs), (side * e + d * .55 - Vector((0, .2, 0))).normalized(), Vector((0, 1, 0)), L * .3 * (1 - .8 * j / pairs) + .04, .16 if lod == 0 else .3, mul(c, .8 + .35 * j / pairs), Vector((d.x * .3, 1, d.z * .3))) for j in range(pairs) for e in (-1, 1)]
            else: t.face([S(0), S(.55) + side * .17, S(1), S(.55) - side * .17], c, [Vector((0, 1, 0))] * 4)
        if lod == 0:   # grass between the fronds
            for _ in range(34): a = t.rnd.uniform(0, math.tau); r = t.rnd.uniform(.2, 1.3); p = Vector((math.cos(a) * r, -.05, math.sin(a) * r)); t.blade(p, Vector((t.rnd.uniform(-.3, .3), 1, t.rnd.uniform(-.3, .3))).normalized(), Vector((math.cos(a), 0, math.sin(a))), t.rnd.uniform(.25, .5), .06, mul(rgb("#5f9a34"), t.rnd.uniform(.75, 1.15)), Vector((0, 1, 0)))
        made.append(t.object(f"leaf_LOD{lod}"))
    return name, made
def bush(name, seed):
    made = []; tones = [rgb(g) for g in ("#3f6f2c", "#4c7f34", "#5b8f3a")]; rnd = random.Random(seed); pads = [(Vector((math.cos(i * 2.4) * .8 * (i > 0), .75 + rnd.uniform(-.15, .3) * (i > 0) + .25 * (i == 0), math.sin(i * 2.4) * .8 * (i > 0))), rnd.uniform(.7, .95)) for i in range(6)]
    for lod, (count, size) in enumerate(((260, 1), (120, 1.5), (45, 2.5), (45, 2.5))): t = Tree(seed); crown_(t, pads, count, size, .62, tones, -.4, 1.9, 1, lod, 7); made.append(t.object(f"leaf_LOD{lod}"))
    return name, made

clear(); jungle = []
specs = eval("[" + listed_ + "]")
wet = ["#4a7f30", "#5a9138", "#3d7030", "#6d9f42"]
extra = [lambda: giant("TreeGiantA", 11, 15.5, 5.2, wet, "#7a6248", 3.6, 13, .72), lambda: giant("TreeGiantB", 12, 12.6, 4.3, ["#5a8a36", "#6b9a3e", "#4b7a32"], "#8a7054", 3.8, 11, .6),
         lambda: palm("TreePalm", 13, 8.2, 15, 3.6, ["#4f8a34", "#5f9a3c", "#6fa844"]), lambda: palm("TreePalmLow", 14, 2.2, 13, 3.1, ["#4a8232", "#5b943a"], "#77603f"),
         lambda: broadplant("TreeBanana", 15, 9, 2.7, .17, 1.0, ["#5f9f38", "#6fae42", "#4f8f34"]), lambda: broadplant("TreeTaro", 16, 9, 1.25, .3, 0, ["#4c8a38", "#5a9a40"], .55), lambda: fern("TreeFern", 17), lambda: bush("TreeBush", 18)]
for make in specs + extra:
    name, objs = make()
    if name == "TreeCherry" or name[-1] == "B" and name[4:-1] in ("Maple", "Linden", "Oak", "Plane"): continue   # the city's own shapes
    keep = objs if make in extra else objs[2:]
    for o in objs:
        if o not in keep: bpy.data.objects.remove(o)
    export(name.replace("Tree", "Forest"), keep); print(name, [len(o.data.polygons) for o in keep]); jungle += [(name, o) for o in keep] if make in extra else []
print("FOREST_READY")
exec(compile("sc = bpy.context.scene" + (Path(__file__).resolve().parent / "build-city-look.py").read_text(encoding="utf-8").split("sc = bpy.context.scene", 1)[1].split("def sheet(")[0], "scene", "exec")); sun.rotation_euler = (-.75, .25, -.5); cam.data.lens = 34
for o in bpy.data.objects:
    if o.type == "MESH" and o.name != "floor": o.hide_render = True
for name, o in jungle:
    lod = int(o.name.split("LOD")[1][0]); i = [n for n, *_ in dict.fromkeys((n,) for n, _ in jungle)].index(name); o.hide_render = lod > 2; o.location = (((0, 13, 25, 34, 42, 47, 51, 55)[i] - 26), -lod * 16, 0)
fl.scale = (3, 3, 1); sc.render.resolution_x, sc.render.resolution_y = 1700, 1000
for file, c, t_ in (("jungle.png", (0, 44, 17), (0, -12, 6)), ("jungle-close.png", (18, 11, 2.2), (20, 0, 2)), ("jungle-giant.png", (-20, 20, 2), (-22, 0, 8))): cam.location = c; cam.rotation_euler = (Vector(t_) - cam.location).to_track_quat("-Z", "Y").to_euler(); sc.render.filepath = str(PREVIEW / file); bpy.ops.render.render(write_still=True)
