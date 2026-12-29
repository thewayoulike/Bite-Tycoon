"""Beach clothes for nineteen adults of the cast: the same bodies, rebuilt barefoot in swim shorts, bikinis, one-piece suits with shorts, and rash vests.

1. blender --background --factory-startup --python-exit-code 3 --python tools/build-beach-cast.py     (bodies and clothes, into artifacts/beach-source)
2. python tools/individual-unity-cast.py beach                                                       (their own face, skin, eyes and hair)
The clothes are cut from MakeHuman's smooth "tights" layer, eased outwards, and the skin underneath is removed.
"""
from pathlib import Path
HERE = Path(__file__).resolve().parents[1] / 'artifacts/cast-build'
__file__ = str(HERE / 'build_expanded_cast.py')  # The generator finds its assets from its own place.
source = Path(__file__).read_text(encoding='utf-8')
head, loop = source.split("start,end=(list(map(int")
exec(compile(head, 'expanded', 'exec'))
import bmesh
TARGET = HERE.parent / 'beach-source'; TARGET.mkdir(exist_ok=True)
#        name: (style, main colour, second colour)
LOOKS = {'amira': ('suit', '1f4f63', '1f4f63'), 'sofia': ('bikini', 'c2503f', 'c2503f'), 'mei': ('bikini', '2f7f78', '2f7f78'), 'elena': ('suit', '22304a', '22304a'), 'chloe': ('bikini', 'd9a441', 'd9a441'), 'nina': ('bikini', 'e6e0d2', '2f6f9a'), 'leila': ('bikini', '22304a', '22304a'), 'julia': ('bikini', 'c2607a', 'c2607a'), 'zara': ('suit', '7a3a5c', '2b2f38'), 'lucia': ('suit', '3f6fa8', 'eae4d6'), 'freya': ('vest', 'e2795a', '27474f'),
         'noah': ('shorts', '24507a', 'f0eadc'), 'daniel': ('shorts', 'c8452f', 'f0eadc'), 'marcus': ('shorts', 'e0a93a', '2b3440'), 'ravi': ('vest', '2f7f98', '2b3440'), 'leo': ('shorts', '2f7f78', 'e8c46a'), 'omar': ('shorts', '38506e', 'd8705a'), 'ethan': ('shorts', '4f7a5a', 'f0eadc'), 'samir': ('vest', 'e9e4d6', '7a3440')}
def linear(h): return tuple(((int(h[i:i + 2], 16) / 255 + .055) / 1.055) ** 2.4 for i in (0, 2, 4))
def garments(base, style, main, second, name):
    groups = {g.index: g.name for g in base.vertex_groups}; tights = {i for i, n in groups.items() if n == 'helper-tights'}; body_ = {i for i, n in groups.items() if n == 'body'}
    assert tights and body_, sorted(groups.values())[:60]
    me = base.data; weight = [{groups[g.group]: g.weight for g in v.groups} for v in me.vertices]
    skin_z = [v.co.z for v in me.vertices if 'body' in weight[v.index]]; low, high = min(skin_z), max(skin_z); H = high - low; at = lambda t: low + H * t
    arm = lambda w: sum(w.get(p + s, 0) for p in ('upperarm', 'lowerarm', 'hand') for s in ('_l', '_r')); fore = lambda w: sum(w.get(p + s, 0) for p in ('lowerarm', 'hand') for s in ('_l', '_r'))
    two = style == 'bikini'; at_slope = .85; hip_low, waist = at(.45 if two else .405 if style == 'suit' else .335), at(.565 if two else .61); top_ = at(.835)
    band_low, band_high, strap = at(.675), at(.765), (.036 * H, .056 * H); leg = lambda x, z: z - (at(.455) + at_slope * (abs(x) - .02 * H))  # a bikini's band, straps and leg line
    def piece(kind):
        o = base.copy(); o.data = me.copy(); o.name = o.data.name = ('beachsuit' if kind != 'bottom' else 'beachsuit-shorts'); bpy.context.collection.objects.link(o)
        for m in list(o.modifiers):
            if m.type != 'ARMATURE': o.modifiers.remove(m)
        b = bmesh.new(); b.from_mesh(o.data); d = b.verts.layers.deform.active; index = {n: g for g, n in groups.items()}
        W = lambda v: {groups[g]: w for g, w in v[d].items() if g in groups}
        def inside(v):
            w = W(v)
            if 'helper-tights' not in w: return False
            if kind == 'bottom': return arm(w) < .3
            if style == 'vest': return True
            return arm(w) < .85
        bmesh.ops.delete(b, geom=[f for f in b.faces if not all(inside(v) for v in f.verts)], context='FACES'); bmesh.ops.delete(b, geom=[v for v in b.verts if not v.link_faces], context='VERTS')
        def cut(co, no): bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=co, plane_no=no, clear_outer=True)
        if kind == 'bottom':
            cut((0, 0, hip_low), (0, 0, -1)); cut((0, 0, waist), (0, 0, 1))
            if not two: bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=(0, 0, waist - .02 * H), plane_no=(0, 0, 1))
            if two:
                for side in (1, -1): cut((side * .02 * H, 0, at(.455)), (side * at_slope, 0, -1))
        else:
            cut((0, 0, band_low if two else waist - .02 * H), (0, 0, -1)); cut((0, 0, top_), (0, 0, 1))
            if style == 'suit':
                for side in (1, -1): cut((side * .082 * H, 0, at(.80)), (side, 0, .12))
            if two:
                for x in (strap[0], strap[1], -strap[0], -strap[1]): bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=(x, 0, 0), plane_no=(1, 0, 0))
                bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=(0, 0, band_high), plane_no=(0, 0, 1))
                bmesh.ops.delete(b, geom=[f for f in b.faces if f.calc_center_median().z > band_high and not strap[0] < abs(f.calc_center_median().x) < strap[1]], context='FACES'); bmesh.ops.delete(b, geom=[v for v in b.verts if not v.link_faces], context='VERTS')
            if style == 'vest':
                arms = [v for v in me.vertices if weight[v.index].get('upperarm_l', 0) > .5 and 'helper-tights' in weight[v.index]]; far = max(abs(v.co.x) for v in arms); near = min(abs(v.co.x) for v in arms); X = near + (far - near) * .55
                cut((X, 0, 0), (1, 0, 0)); cut((-X, 0, 0), (-1, 0, 0))
        for _ in range(1 if two and kind == "bottom" else 9 if kind == 'bottom' else 5): bmesh.ops.smooth_vert(b, verts=[v for v in b.verts if not v.is_boundary], factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
        b.normal_update(); span = waist - hip_low
        for v in b.verts:
            if kind == 'bottom': t = (waist - v.co.z) / span; ease = H * ((.0045 if two else .004 if style == 'suit' else .0055) + (0 if two else .004 if style == 'suit' else .013) * max(0, t) ** 1.4); n = v.normal.copy(); n.z *= .2; v.co += n * ease
            else: v.co += v.normal * H * (.0045 if style == 'vest' else .0035)
        b.to_mesh(o.data); b.free()
        mats = [flat_material(name + ' swim ' + kind, linear(second if kind == 'bottom' and style != 'shorts' else main))]
        if kind == 'bottom': mats.append(flat_material(name + ' swim trim', linear(second if style == 'shorts' else main)))
        o.data.materials.clear(); [o.data.materials.append(m) for m in mats]
        if kind == 'bottom':
            for p in o.data.polygons:
                p.material_index = 0 if two else 1 if style != 'suit' and abs(p.normal.x) > .9 and abs(p.center.x) > .075 * H and p.center.z < waist - .02 * H or p.center.z > waist - .02 * H else 0
        return o
    made = [piece('bottom')] + ([piece('top')] if style != 'shorts' else [])
    # Skin under the cloth goes; a margin stays at every hem.
    m = .022 * H; hidden = set(); armline = .35 if style == 'suit' else 9
    for v in me.vertices:
        w = weight[v.index]
        if 'body' not in w: continue
        z = v.co.z
        if arm(w) < .3 and hip_low + m * (not two) < z < waist - m * .4 and (not two or leg(v.co.x, z) > m * .8): hidden.add(v.index)
        if two and band_low + m * .5 < z < band_high - m * .5 and arm(w) < .2: hidden.add(v.index)
        if style not in ('shorts', 'bikini') and waist - m < z < top_ - m * 1.6 and arm(w) < (.2 if style == 'suit' else .75) and fore(w) < .01: hidden.add(v.index)
    b = bmesh.new(); b.from_mesh(me); b.verts.ensure_lookup_table(); bmesh.ops.delete(b, geom=[f for f in b.faces if all(v.index in hidden for v in f.verts)], context='FACES'); b.to_mesh(me); b.free()
    return made
body = loop.split('\n', 1)[1]
body = body.replace("    if not start<=i<end:continue\n", "    if person['id'] not in LOOKS:continue\n    look=LOOKS[person['id']]\n").replace("    clothe(base,person,i)\n", "    garments(base,look[0],look[1],look[2],person['id'])\n")
shoe = next(l for l in body.split('\n') if l.strip().startswith("shoes='shoes04'")); body = body.replace(shoe + '\n', "    shoes='none'\n").replace("file=OUT/person['file']", "file=TARGET/person['file']").split("    person.update(faceSignature")[0]
exec(compile(body, 'beach', 'exec'))
print('BEACH_CAST_READY', len(list(TARGET.glob('*.glb'))))
