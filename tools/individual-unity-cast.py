"""Make every Unity character a person of their own: face, skin, eyes, hair and outfit.

Four source hairstyles (bob01, bob02, braid01, short03) hang over one eye. This swaps them for open styles
fitted to each head, and varies cut, parting and colour so no two people look alike.
Each face is reshaped smoothly (jaw, chin, nose, mouth, eyes, brows) and gets its own skin tone and eye colour,
and each outfit its own colours and pattern. Bodies, heights, animation and the rig are untouched.
Always starts from artifacts/hair-source, so it can be run again.
"""
from pathlib import Path
import colorsys, copy, hashlib, io, json, shutil, struct, sys
from multiprocessing import Pool
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
CAST, SOURCE = ROOT / 'public/models/unity-cast', ROOT / 'artifacts/hair-source'
SOURCE.mkdir(parents=True, exist_ok=True)
BEACH, SWIM = ROOT / 'public/models/unity-beach', ROOT / 'artifacts/beach-source'  # The same people in beach clothes, from tools/build-beach-cast.py.
text = (ROOT / 'src/people-preview/castCatalog.ts').read_text(encoding='utf-8')
people = {p['id']: p for p in json.loads(text[text.index('['):text.rindex(']') + 1])}
NOT_HAIR = ('base', 'eyebrow', 'low-poly', 'suit', 'shoes')
TYPES = {5126: '<f4', 5123: '<u2', 5125: '<u4', 5121: '<u1'}
WIDTH = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}


class Glb:
    def __init__(self, path):
        raw = path.read_bytes(); n = struct.unpack_from('<I', raw, 12)[0]
        self.doc = json.loads(raw[20:20 + n]); self.bin = raw[28 + n:]
        self.hair = next(m for m in self.doc['meshes'] if not any(k in m['name'] for k in NOT_HAIR))
        self.base = next(m for m in self.doc['meshes'] if 'base' in m['name']); self.eyes = next(m for m in self.doc['meshes'] if 'low-poly' in m['name'])

    def read(self, index):
        a = self.doc['accessors'][index]; v = self.doc['bufferViews'][a['bufferView']]; t = np.dtype(TYPES[a['componentType']]); w = WIDTH[a['type']]
        at = v.get('byteOffset', 0) + a.get('byteOffset', 0); stride = v.get('byteStride', t.itemsize * w)
        rows = np.lib.stride_tricks.as_strided(np.frombuffer(self.bin, np.uint8, offset=at)[:stride * (a['count'] - 1) + t.itemsize * w], (a['count'], t.itemsize * w), (stride, 1))
        return np.ascontiguousarray(rows).view(t).reshape(a['count'], w)

    def part(self, mesh):
        p = mesh['primitives'][0]; return {k: self.read(i).copy() for k, i in p['attributes'].items()} | {'index': self.read(p['indices']).reshape(-1, 3).copy()}

    def image(self, mesh):
        m = self.doc['materials'][mesh['primitives'][0]['material']]; t = self.doc['textures'][m['pbrMetallicRoughness']['baseColorTexture']['index']]
        v = self.doc['bufferViews'][self.doc['images'][t['source']]['bufferView']]; return self.bin[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']]


def save(path, glb, hair, name, points, pictures, tints, textures):
    """Write the file again with the changed parts: hair, moved points per mesh, new pictures, material tints and cloth patterns."""
    doc = copy.deepcopy(glb.doc); out = bytearray(); views, accessors = [], []
    def view(data):
        while len(out) % 4: out.append(0)
        views.append({'buffer': 0, 'byteOffset': len(out), 'byteLength': len(data)}); out.extend(data); return len(views) - 1
    moved = {}
    def keep(i):
        if i not in moved:
            a = {k: v for k, v in glb.doc['accessors'][i].items() if k not in ('bufferView', 'byteOffset')}; a['bufferView'] = view(glb.read(i).tobytes()); accessors.append(a); moved[i] = len(accessors) - 1
        return moved[i]
    def add(data, kind):
        data = np.ascontiguousarray(data); code = next(k for k, v in TYPES.items() if np.dtype(v) == data.dtype); a = {'bufferView': view(data.tobytes()), 'componentType': code, 'count': len(data), 'type': kind}
        if kind == 'VEC3': a['min'], a['max'] = data.min(0).tolist(), data.max(0).tolist()
        accessors.append(a); return len(accessors) - 1
    kinds = {'POSITION': 'VEC3', 'NORMAL': 'VEC3', 'TEXCOORD_0': 'VEC2', 'JOINTS_0': 'VEC4', 'WEIGHTS_0': 'VEC4'}
    for mesh in doc['meshes']:
        if mesh['name'] == glb.hair['name']:
            p = mesh['primitives'][0]; p['attributes'] = {k: add(hair[k], kinds[k]) for k in kinds}; p['indices'] = add(hair['index'].astype('<u2').reshape(-1, 1), 'SCALAR'); mesh['name'] = name; continue
        for p in mesh['primitives']:
            p['attributes'] = {k: add(points[mesh['name']].astype('<f4'), 'VEC3') if k == 'POSITION' and mesh['name'] in points else keep(i) for k, i in p['attributes'].items()}; p['indices'] = keep(p['indices'])
    for skin in doc['skins']:
        if 'inverseBindMatrices' in skin: skin['inverseBindMatrices'] = keep(skin['inverseBindMatrices'])
    for a in doc.get('animations', []):
        for q in a['samplers']: q['input'], q['output'] = keep(q['input']), keep(q['output'])
    for i, image in enumerate(doc['images']):
        if i in pictures: image.update(bufferView=view(pictures[i][0]), mimeType=pictures[i][1])
        else: v = glb.doc['bufferViews'][image['bufferView']]; at = v.get('byteOffset', 0); image['bufferView'] = view(glb.bin[at:at + v['byteLength']])
    for i, tint in tints.items(): doc['materials'][i]['pbrMetallicRoughness']['baseColorFactor'] = [*tint, 1]
    for i, picture in textures.items():
        doc['images'].append({'name': 'cloth', 'mimeType': 'image/png', 'bufferView': view(picture)}); doc['textures'].append({'source': len(doc['images']) - 1, **({'sampler': 0} if doc.get('samplers') else {})})
        doc['materials'][i]['pbrMetallicRoughness']['baseColorTexture'] = {'index': len(doc['textures']) - 1}
    doc['bufferViews'], doc['accessors'] = views, accessors
    while len(out) % 4: out.append(0)
    doc['buffers'] = [{'byteLength': len(out)}]; js = json.dumps(doc, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4)
    path.write_bytes(struct.pack('<4sII', b'glTF', 2, 28 + len(js) + len(out)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(out), 0x004E4942) + bytes(out))


# How far each feature may move, in eye-to-eye distances (or as a share of its width).
FEATURES = {'face': (-.07, .07), 'jaw': (-.13, .13), 'cheek': (-.06, .08), 'nose_w': (-.24, .28), 'nose_out': (-.05, .11), 'nose_len': (-.09, .07), 'mouth_w': (-.16, .16), 'lips': (-.25, .4), 'smile': (.015, .075),
            'chin': (-.13, .15), 'chin_out': (-.05, .07), 'eye_gap': (-.035, .035), 'eye_size': (-.10, .14), 'ridge': (-.05, .03), 'brow_tilt': (-.02, .18), 'brow_up': (-.02, .10), 'brow_thick': (-.25, .45)}


def bump(v, middle, width): return np.exp(-((v - middle) / width) ** 2)
def rise(v, a, b): t = np.clip((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def reshaped(points, eye, gap, f, brow=False):
    """One smooth movement of the space around the head, so skin, eyes, brows and hair stay together."""
    u = (points.astype(float) - eye) / gap; x, y, z = u.T; d = np.zeros_like(u); side, wide = np.sign(x), np.abs(x); front, neck = rise(z, -1.2, -.1), rise(y, -3, -2.1)
    d[:, 0] += x * neck * (f['face'] * bump(y, -.2, 1) + f['jaw'] * bump(y, -1.45, .55) + f['cheek'] * bump(y, -.65, .35) * front)
    nose = bump(x, 0, .32) * bump(y, -.6, .34) * front; d[:, 0] += x * f['nose_w'] * nose; d[:, 2] += f['nose_out'] * nose; d[:, 1] += f['nose_len'] * bump(x, 0, .35) * bump(y, -.75, .3) * front
    mouth = bump(y, -1.15, .22) * bump(x, 0, .6) * front; d[:, 0] += x * f['mouth_w'] * mouth; d[:, 1] += (y + 1.15) * f['lips'] * mouth + f['smile'] * bump(wide, .42, .17) * bump(y, -1.15, .2) * front
    d[:, 1] -= f['chin'] * (1 - rise(y, -1.95, -1.2)) * neck * front; d[:, 2] += f['chin_out'] * bump(y, -1.8, .35) * bump(x, 0, .6) * front + f['ridge'] * bump(y, .35, .2) * front
    near = bump(wide, .5, .32) * bump(y, 0, .28) * front; d[:, 0] += side * near * (f['eye_gap'] + (wide - .5) * f['eye_size']); d[:, 1] += y * f['eye_size'] * near
    if brow:
        line = np.median(y); d[:, 1] += f['brow_up'] + f['brow_tilt'] * (.5 - wide) + (y - line) * f['brow_thick']; d[:, 2] += .025
    return points + (d * gap).astype(points.dtype)


def face(glb):
    """Matching points on the head (by texture position, which every body shares), and the eye line."""
    b = glb.part(glb.base); eye = glb.part(glb.eyes)['POSITION']; middle = (eye.min(0) + eye.max(0)) / 2
    uv = np.round(b['TEXCOORD_0'] * 20000).astype(int); near = b['POSITION'][:, 1] > middle[1] - .32
    return {tuple(k): p for k, p in zip(uv[near], b['POSITION'][near])}, middle


def nearest(cloud, points, k):
    far, near = [], []
    for part in np.array_split(points.astype('f4'), max(1, len(points) // 800)):
        d = ((part[:, None] - cloud[None].astype('f4')) ** 2).sum(-1); i = np.argpartition(d, k, 1)[:, :k]; near.append(i); far.append(np.sqrt(np.take_along_axis(d, i, 1)))
    return np.concatenate(far), np.concatenate(near)


def fitted(donor, wearer, mirror, cut, volume, joints, reshape):
    """The donor's hair, moved so that it sits on the wearer's head as it sat on the donor's."""
    h = donor.part(donor.hair); a, eye = face(donor); b, _ = face(wearer); shared = [k for k in a if k in b]
    assert len(shared) > 400, len(shared)
    pa = np.array([a[k] for k in shared], float); pb = reshape(np.array([b[k] for k in shared], float)); p = h['POSITION'].astype(float)
    if mirror:
        p[:, 0] = 2 * eye[0] - p[:, 0]; h['NORMAL'][:, 0] *= -1; h['index'] = h['index'][:, ::-1]
        swap = np.arange(len(joints))
        for i, n in enumerate(joints):
            other = n[:-2] + {'_l': '_r', '_r': '_l'}.get(n[-2:], n[-2:])
            if other in joints: swap[i] = joints.index(other)
        h['JOINTS_0'] = swap[h['JOINTS_0']].astype(h['JOINTS_0'].dtype)
    size = (pa[:, 1].max() - eye[1]) / .125
    if cut:  # a shorter length: everything under the line is drawn up to it and turned slightly in
        line = eye[1] - cut * size; low = p[:, 1] < line; under = line - p[low, 1]; deep = max(under.max(), .01) if low.any() else 1
        p[low, 1] = line - under / deep * .035 * size; turn = 1 - .30 * (under / deep) ** .7; p[low, 0] = eye[0] + (p[low, 0] - eye[0]) * turn; back = pa[:, 2].mean(); p[low, 2] = back + (p[low, 2] - back) * turn
        head = joints.index('head'); w = h['WEIGHTS_0']; j = h['JOINTS_0']; j[:] = 0; j[:, 0] = head; w[:] = 0; w[:, 0] = 1
    if volume != 1:
        crown = np.array([eye[0], eye[1] + .02, pa[:, 2].mean()]); up = p[:, 1] > eye[1]; p[up] = crown + (p[up] - crown) * np.array([volume, volume, volume])
    far, near = nearest(pa, p, 48); w = 1 / (far + .012) ** 2; w /= w.sum(1, keepdims=True)
    h['POSITION'] = (p + ((pb - pa)[near] * w[..., None]).sum(1)).astype('<f4'); return h


def dyed(png, colour, name):
    im = np.asarray(Image.open(io.BytesIO(png)).convert('RGBA')).astype(float); light = im[..., :3] @ [.3, .59, .11]; solid = im[..., 3] > 100
    strand = np.clip(light / max(light[solid].mean(), 1), 0, 2.4); strand = np.clip(1 + (strand - 1) * .75, .25, 2)
    im[..., :3] = np.clip(strand[..., None] * np.array(colour) * 255, 0, 255); out = io.BytesIO(); Image.fromarray(im.round().astype(np.uint8)).save(out, 'PNG', optimize=True); return out.getvalue()


# Average strand colour, as it looks on screen.
SHADES = {'black': '1c1a1b', 'soft black': '2a2421', 'espresso': '35261f', 'dark brown': '45301f', 'chestnut': '5a3621', 'brown': '664a31', 'auburn': '5c3427', 'copper': '74482f',
          'light brown': '725b44', 'dark blond': '87714f', 'blond': 'a08a64', 'pepper': '565350', 'grey': '86837f', 'silver': '9d9a96'}
DARK, LIGHT = ['black', 'soft black', 'espresso', 'dark brown', 'chestnut'], ['espresso', 'dark brown', 'chestnut', 'brown', 'auburn', 'light brown', 'dark blond', 'blond', 'copper', 'soft black']
# style: donor hair, length below the eyes (None keeps it)
STYLES = {'long': ('long01', None), 'shoulder': ('long01', .185), 'bob': ('long01', .125), 'tied': ('ponytail01', None), 'crop': ('short01', None), 'textured': ('short02', None), 'slick': ('short04', None), 'round': ('afro01', None)}
OPEN_WOMEN, OPEN_MEN = ['bob', 'shoulder', 'long', 'tied'], ['textured', 'crop', 'slick', 'textured', 'round', 'crop']
KEEP = {'long01': ['long', 'shoulder', 'bob'], 'braid01': ['tied', 'long', 'round', 'bob', 'shoulder'], 'short01': ['crop'], 'short02': ['textured'], 'short04': ['slick'], 'afro01': ['round'], 'ponytail01': ['tied']}


SKIN_LIGHT = ['e9c7ad', 'deb697', 'e2ba9b', 'd3a683', 'c79a76', 'edd0bb', 'd9ae8b', 'bd8d68', 'e5c0a6', 'cda07c']
SKIN_DARK = ['8f5e40', '7c4d33', '6b412c', '5b3625', 'a16d4b', '4e2f21', '976549', '734630', 'ab7854', '633b29']
EYES = {'brown': (.07, .60, .75), 'dark brown': (.06, .55, .48), 'hazel': (.11, .55, .95), 'green': (.27, .35, .95), 'blue': (.57, .42, 1.1), 'grey': (.58, .12, 1.05)}
TOPS = {'rose': '9d6477', 'sand': 'be9b68', 'slate': '5f8495', 'sage': '8c9d81', 'terracotta': 'b8775d', 'stone': 'b8b3a4', 'periwinkle': '7886a5', 'plum': '6f4a6e', 'navy': '2f4260', 'forest': '3f6650', 'burgundy': '7a3440', 'mustard': 'c49a3c',
        'teal': '2f7478', 'charcoal': '4a4f55', 'cream': 'e2dac6', 'sky': '8fb3cc', 'olive': '70733f', 'coral': 'c9705f', 'lilac': 'a995bd', 'denim': '4f6c90', 'mint': 'a3c4b0', 'chocolate': '6a4a38', 'white': 'e9e7e0', 'red': 'a83c3a'}
BOTTOMS = {'ink': '283845', 'umber': '474241', 'steel': '34444c', 'taupe': '6b6156', 'black': '232427', 'khaki': '8d7d5f', 'denim blue': '3c5272', 'grey': '6a6e72', 'dark green': '38473c', 'wine': '4d2f36'}
PATTERNS = ['plain', 'pinstripe', 'plain', 'check', 'knit', 'wide stripe', 'plain', 'plaid']
SHOES = {'as made': (1, 1, 1), 'black': (.38, .38, .4), 'tan': (1, .82, .62), 'navy': (.5, .56, .78), 'brown': (.72, .54, .42)}
def rgb(h): return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])


def cloth(colour, pattern, light):
    """A small woven picture for a shirt. Light marks on dark cloth and dark marks on light cloth."""
    n = 512; y, x = np.mgrid[0:n, 0:n]; mark = np.zeros((n, n))
    if pattern == 'pinstripe': mark = (x % 16 < 2) * .55
    elif pattern == 'wide stripe': mark = (y % 32 < 13) * .55
    elif pattern == 'check': mark = ((x % 32 < 16) * .24 + (y % 32 < 16) * .24)
    elif pattern == 'plaid': mark = (x % 64 < 20) * .22 + (y % 64 < 20) * .22 + (x % 64 == 42) * .35 + (y % 64 == 42) * .35
    elif pattern == 'knit': mark = ((x + (y // 4 % 2) * 4) % 8 < 3) * .16
    other = colour * .55 if light else colour + (1 - colour) * .55; im = colour * (1 - mark[..., None]) + other * mark[..., None]
    out = io.BytesIO(); Image.fromarray((im * 255).round().astype(np.uint8)).quantize(16).save(out, 'PNG', optimize=True); return out.getvalue()


def skinned(jpeg, tone):
    im = np.asarray(Image.open(io.BytesIO(jpeg)).convert('RGB')).astype(float) / 255; flat = im.reshape(-1, 3); body = flat[(flat.max(1) > .12) & (flat.max(1) - flat.min(1) > .05)]
    im = np.clip(im * (tone / np.median(body, 0)) ** .85, 0, 1); out = io.BytesIO(); Image.fromarray((im * 255).round().astype(np.uint8)).save(out, 'JPEG', quality=91, subsampling=0); return out.getvalue()


def iris(png, kind):
    im = np.asarray(Image.open(io.BytesIO(png)).convert('RGBA')).astype(float) / 255; c = im[..., :3]; top, low = c.max(-1), c.min(-1); sat = (top - low) / np.maximum(top, .01); part = rise(sat, .22, .42) * rise(top, .06, .16)
    h, q, v = EYES[kind]; target = np.stack([np.array(colorsys.hsv_to_rgb(h, q, 1))] * 1)[0] * np.clip(top * v * 1.15, 0, 1)[..., None]; im[..., :3] = c * (1 - part[..., None]) + target * part[..., None]
    out = io.BytesIO(); Image.fromarray((im * 255).round().astype(np.uint8)).save(out, 'PNG', optimize=True); return out.getvalue()


def small(data, size, kind='PNG'):
    im = Image.open(io.BytesIO(data)); im = im.convert('RGB' if kind == 'JPEG' else 'RGBA').resize((size, size), Image.LANCZOS); out = io.BytesIO(); im.save(out, kind, **({'quality': 90} if kind == 'JPEG' else {'optimize': True})); return out.getvalue()


def textures_of(material, replaced):
    pbr = material.get('pbrMetallicRoughness', {}); found = [pbr.get('metallicRoughnessTexture'), material.get('normalTexture'), material.get('occlusionTexture'), material.get('emissiveTexture')]
    found += [t for e in material.get('extensions', {}).values() if isinstance(e, dict) for t in e.values() if isinstance(t, dict) and 'index' in t]
    return [t for t in found + ([] if replaced else [pbr.get('baseColorTexture')]) if t]


def plans(all_):
    """Decide every look first, so that nothing repeats."""
    ids = sorted(all_); rng = np.random.default_rng(60); donors, turn, used, outfits, plan = {}, {}, set(), set(), {}
    for i in ids: donors.setdefault(all_[i].hair['name'], []).append(i)
    # Each feature is spread evenly over the whole cast, in a different order.
    spread = {k: a + (b - a) * (rng.permutation(len(ids)) + .5) / len(ids) for k, (a, b) in FEATURES.items()}
    groups = {}
    for n_, id_ in enumerate(ids):
        g = all_[id_]; was, person = g.hair['name'], people[id_]; age = person['ageYears']; seed = hashlib.sha256(id_.encode()).digest()
        base = g.doc['materials'][g.base['primitives'][0]['material']]; skin = g.doc['images'][g.doc['textures'][base['pbrMetallicRoughness']['baseColorTexture']['index']]['source']]['name']; dark = 'dark' in skin
        options = OPEN_WOMEN if was in ('bob01', 'bob02') else OPEN_MEN if was == 'short03' else KEEP[was]; n = turn[was] = turn.get(was, -1) + 1; m = groups[dark] = groups.get(dark, -1) + 1
        shades = ['silver', 'grey', 'pepper'] if age >= 62 else ['pepper', 'grey', 'espresso'] if age >= 50 else DARK if dark else LIGHT
        for tries in range(400):
            style = options[n % len(options)]; mirror = bool((n // len(options) + tries) % 2); shade = shades[(n * 3 + seed[0] + tries // 2) % len(shades)]
            if (style, mirror, shade, dark) not in used or tries > 60: break
        used.add((style, mirror, shade, dark)); hair, cut = STYLES[style]; role = person['role']
        for tries in range(400):
            top = list(TOPS)[(n_ * 7 + tries) % len(TOPS)]; bottom = list(BOTTOMS)[(n_ * 3 + seed[5] + tries) % len(BOTTOMS)]; pattern = PATTERNS[(n_ * 5 + seed[6] + tries // 3) % len(PATTERNS)]; shoe = list(SHOES)[(n_ + seed[7]) % len(SHOES)]
            if role in ('chef', 'waiter'): top, pattern, bottom = 'white', 'plain', ['black', 'ink', 'steel'][tries % 3]; shoe = list(SHOES)[tries // 3 % len(SHOES)]
            if role in ('cleaner', 'maintenance'): top, pattern = 'slate', 'plain'
            if top.split()[0] != bottom.split()[0] and (top, pattern, bottom, shoe) not in outfits: break
        outfits.add((top, pattern, bottom, shoe)); tones = SKIN_DARK if dark else SKIN_LIGHT; tone = rgb(tones[m % len(tones)]) * (.965 + .07 * rng.random()) * (1 + (rng.random(3) - .5) * .03) * (1 if dark else np.array([.95, .92, .89]))
        eyes = ['dark brown', 'brown', 'dark brown', 'hazel'][m % 4] if dark else ['brown', 'blue', 'hazel', 'dark brown', 'green', 'brown', 'grey'][m % 7]
        colour = colorsys.rgb_to_hsv(*rgb(SHADES[shade])); colour = colorsys.hsv_to_rgb(colour[0], min(1, colour[1] * (.88 + seed[1] / 255 * .24)), min(1, colour[2] * (.9 + seed[2] / 255 * .2)))
        donor = id_ if was == hair else min(donors[hair], key=lambda d: abs(people[d]['heightMetres'] - person['heightMetres']))
        plan[id_] = dict(was=was, style=style, hair=hair, cut=cut and cut * (.94 + seed[4] / 255 * .14), mirror=mirror, shade=shade, colour=colour, donor=donor, volume=.985 + seed[3] / 255 * .05 if hair in ('afro01', 'short02') else 1.035 if hair == 'ponytail01' else 1,
                         tone=tone, eyes=eyes, top=top, bottom=bottom, pattern=pattern, shoe=shoe, face={k: float(v[n_]) for k, v in spread.items()})
    return plan


def build(job):
    id_, p = job; swim = p.get('swim'); g, d = Glb((SWIM if swim else SOURCE) / f'{id_}.glb'), Glb(SOURCE / f"{p['donor']}.glb"); doc = g.doc; joints = [doc['nodes'][j]['name'] for j in doc['skins'][0]['joints']]
    ball = g.part(g.eyes)['POSITION']; _, eye = face(g); gap = 2 * np.abs(ball[:, 0] - eye[0]).mean(); reshape = lambda q, **k: reshaped(q, eye, gap, p['face'], **k)
    points = {m['name']: reshape(g.part(m)['POSITION'], brow='eyebrow' in m['name']) for m in doc['meshes'] if any(k in m['name'] for k in ('base', 'eyebrow', 'low-poly'))}
    hair = fitted(d, g, p['mirror'], p['cut'], p['volume'], joints, reshape)
    material = lambda m: m['primitives'][0]['material']; source = lambda m: doc['textures'][doc['materials'][material(m)]['pbrMetallicRoughness']['baseColorTexture']['index']]['source']
    pictures = {source(g.hair): (dyed(d.image(d.hair), p['colour'], ''), 'image/png'), source(g.base): (skinned(g.image(g.base), p['tone']), 'image/jpeg'), source(g.eyes): (iris(g.image(g.eyes), p['eyes']), 'image/png')}
    tints, textures = {}, {}
    if doc['materials'][material(g.hair)]['pbrMetallicRoughness'].get('baseColorFactor'): tints[material(g.hair)] = (1, 1, 1)
    for i, m in enumerate(doc['materials']):
        if m['name'] == id_ + ' shirt':
            c = rgb(TOPS[p['top']])
            if p['pattern'] == 'plain': tints[i] = tuple(float(v) for v in c ** 2.2)
            else: tints[i] = (1, 1, 1); textures[i] = cloth(c, p['pattern'], c.mean() > .5)
        elif m['name'] == id_ + ' trousers': tints[i] = tuple(float(v) for v in rgb(BOTTOMS[p['bottom']]) ** 2.2)
        elif 'shoes' in m['name']: tints[i] = SHOES[p['shoe']]
    # Small things need small pictures, and pictures nothing uses need none: people load faster and take far less memory.
    used = {doc['textures'][t['index']]['source'] for m in doc['meshes'] for q in m['primitives'] for t in textures_of(doc['materials'][q['material']], q['material'] in textures)}
    for i, image in enumerate(doc['images']):
        if i in pictures: continue
        v = doc['bufferViews'][image['bufferView']]; at = v.get('byteOffset', 0); data = g.bin[at:at + v['byteLength']]
        if i not in used: pictures[i] = (small(data, 1), 'image/png')
        elif 'shoes' in image['name']: pictures[i] = (small(data, 256, 'JPEG'), 'image/jpeg')
    pictures[source(g.eyes)] = (small(pictures[source(g.eyes)][0], 128), 'image/png')
    # Brows follow the hair, a little darker.
    brow = next(m for m in doc['meshes'] if 'eyebrow' in m['name']); pictures[source(brow)] = (small(dyed(g.image(brow), tuple(np.array(p['colour']) * .72), ''), 256), 'image/png')
    save((BEACH if swim else CAST) / f'{id_}.glb', g, hair, f"{p['hair']}-{p['style']}", points, pictures, tints, textures); return id_


def main():
    for f in CAST.glob('*.glb'):
        if not (SOURCE / f.name).exists(): shutil.copy2(f, SOURCE / f.name)
    plan = plans({f.stem: Glb(f) for f in SOURCE.glob('*.glb')})
    if 'beach' in sys.argv:
        BEACH.mkdir(exist_ok=True); ready = [f.stem for f in SWIM.glob('*.glb')]
        with Pool(8) as pool: print(len(pool.map(build, [(i, plan[i] | {'swim': True}) for i in ready])), 'people in beach clothes'); return
    with Pool(8) as pool: done = pool.map(build, plan.items(), chunksize=4)
    report = [{'id': i, **{k: v for k, v in p.items() if k not in ('colour', 'tone')}, 'tone': [round(float(v), 3) for v in p['tone']]} for i, p in plan.items()]
    (ROOT / 'artifacts/unity-comparison/cast-looks.json').write_text(json.dumps(report, indent=1))
    span = np.array([b - a for a, b in FEATURES.values()]); shapes = np.array([[p['face'][k] for k in FEATURES] for p in plan.values()]) / span; gaps = np.sqrt(((shapes[:, None] - shapes[None]) ** 2).sum(-1)); np.fill_diagonal(gaps, 9)
    print(len(done), 'people;', len({(p['top'], p['pattern'], p['bottom'], p['shoe']) for p in plan.values()}), 'different outfits;', len({(p['style'], p['mirror'], p['shade']) for p in plan.values()}), 'hair looks; closest two faces', round(float(gaps.min()), 2), 'apart, typical', round(float(np.median(gaps)), 2))


if __name__ == '__main__': main()
