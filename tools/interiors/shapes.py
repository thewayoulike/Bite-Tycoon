"""Small modelling kit for realistic interior items. Script space: x right, y up, front -z, metres.
Unity's glTF importer mirrors x, so on a front face the reader's right is -x here."""
import bpy, math, random
from contextlib import contextmanager
from mathutils import Matrix, Vector, noise

CELLS = 16   # label atlas is a 16 x 16 grid
# Every finish shares one material: the whole part of u says how a face reflects light.
CODE = {"soft": 0, "gloss": 1, "metal": 2, "print": 3, "leaf": 4, "lit": 5}
def lin(h):
    if not isinstance(h, str): return tuple(h)
    h = h.lstrip("#"); return tuple(((c + .055) / 1.055) ** 2.4 if c > .04045 else c / 12.92 for c in (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)))
def mul(c, k): return tuple(min(1, max(0, x * k)) for x in lin(c))
def mix(a, b, t): a, b = lin(a), lin(b); t = min(1, max(0, t)); return tuple(p + (q - p) * t for p, q in zip(a, b))
def spow(x, e): return math.copysign(abs(x) ** e, x)

class Item:
    def __init__(self, name, seed=1): self.name, self.parts, self.rnd, self.m = name, {}, random.Random(seed), Matrix()
    @contextmanager
    def at(self, x=0, y=0, z=0, ry=0, rx=0, rz=0, s=1):
        old = self.m; self.m = old @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(ry), 4, "Y") @ Matrix.Rotation(math.radians(rx), 4, "X") @ Matrix.Rotation(math.radians(rz), 4, "Z")
        self.m = self.m @ (Matrix.Diagonal((*s, 1)) if isinstance(s, tuple) else Matrix.Scale(s, 4)); yield self; self.m = old
    def mesh(self, verts, faces, color, surf="soft", uvs=None, center=None):
        """color: hex, linear tuple, or function of the local point. center orients faces outwards."""
        code = CODE.get(surf); V, F, C, U = self.parts.setdefault("item" if code is not None else surf, ([], [], [], [])); base = len(V)
        if surf == "print": uvs = [[(u + 3, v) for u, v in q] for q in uvs]
        elif code is not None: uvs = [[(code + .5, .5)] * len(f) for f in faces]
        vs = [Vector(v) for v in verts]
        cs = [lin(color(v)) for v in vs] if callable(color) else [lin(color)] * len(vs); flip = self.m.determinant() < 0
        V += [self.m @ v for v in vs]; C += cs
        for n, f in enumerate(faces):
            f = list(f); uv = list(uvs[n]) if uvs else [((vs[i].x + vs[i].z) * .6, (vs[i].y + vs[i].z) * .6) for i in f]
            if center is not None:
                a, b, c = vs[f[0]], vs[f[1]], vs[f[2]]; nrm = (b - a).cross(c - a); mid = sum((vs[i] for i in f), Vector()) / len(f)
                if nrm.dot(mid - Vector(center)) < 0: f.reverse(); uv.reverse()
            if flip: f.reverse(); uv.reverse()
            F.append([base + i for i in f]); U.append(uv)
    # ---- solids
    def box(self, x, y, z, w, h, d, color, surf="soft", r=0, grain=None):
        hw, hh, hd = w / 2, h / 2, d / 2
        if r <= 0:
            p = [(x + i * hw, y + j * hh, z + k * hd) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)]
            fs = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
        else:
            r = min(r, hw * .98, hh * .98, hd * .98); ax = [[-q, -q + r, q - r, q] for q in (hw, hh, hd)]; p, idx, fs = [], {}, []
            def vid(i, j, k):
                if (i, j, k) not in idx:
                    q = Vector((ax[0][i], ax[1][j], ax[2][k])); inner = Vector([max(-e + r, min(e - r, t)) for t, e in zip(q, (hw, hh, hd))]); o = q - inner
                    if o.length > 1e-9: q = inner + o.normalized() * r
                    idx[(i, j, k)] = len(p); p.append((x + q.x, y + q.y, z + q.z))
                return idx[(i, j, k)]
            for s in (0, 3):
                for a in range(3):
                    for b in range(3):
                        fs += [(vid(s, a, b), vid(s, a + 1, b), vid(s, a + 1, b + 1), vid(s, a, b + 1)), (vid(a, s, b), vid(a + 1, s, b), vid(a + 1, s, b + 1), vid(a, s, b + 1)), (vid(a, b, s), vid(a + 1, b, s), vid(a + 1, b + 1, s), vid(a, b + 1, s))]
        uv = None
        if surf == "timber":   # grain follows the longest side
            g = grain if grain is not None else max(range(3), key=lambda i: (w, h, d)[i]); uv = []; off = self.rnd.random()
            for f in fs:
                span = [max(p[i][a] for i in f) - min(p[i][a] for i in f) for a in range(3)]; flat = min(range(3), key=lambda a: span[a]); o = [a for a in range(3) if a != flat]; u_, v_ = (o[0], o[1]) if o[1] == g else (o[1], o[0])
                uv.append([(p[i][u_] * .9 + off, p[i][v_] * .9 + off) for i in f])
        self.mesh(p, fs, color, surf, uv, (x, y, z))
    def ball(self, x, y, z, rx, ry, rz, color, surf="soft", n=12, m=8, e=1, wob=0):
        """Ellipsoid; e < 1 squares it off into a cushion or loaf, wob adds natural unevenness."""
        p, fs = [], []
        for j in range(m + 1):
            b = -math.pi / 2 + math.pi * j / m
            for i in range(n):
                a = math.tau * i / n; q = Vector((spow(math.cos(b), e) * spow(math.cos(a), e), spow(math.sin(b), e), spow(math.cos(b), e) * spow(math.sin(a), e)))
                k = 1 + wob * noise.noise(q * 2.2 + Vector((self.rnd.random() * 0 + x * 9, y * 9, z * 9))) if wob else 1; p.append((x + q.x * rx * k, y + q.y * ry * k, z + q.z * rz * k))
        for j in range(m):
            for i in range(n):
                q = [j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i]
                if j == 0: q = [0, q[2], q[3]]
                elif j == m - 1: q = [q[0], q[1], m * n]
                fs.append(q)
        self.mesh(p, fs, color, surf, None, (x, y, z))
    def lathe(self, x, z, profile, color, surf="gloss", n=16, cell=None, band=None, cap=True):
        """Revolve [(radius, y), ...]. Points repeated at one height stay crisp. band=(i, j) prints cell on those rings."""
        surf = "gloss" if surf == "print" else surf
        p = [(x + math.cos(math.tau * i / n) * r, y, z + math.sin(math.tau * i / n) * r) for r, y in profile for i in range(n)]; my = sum(y for _, y in profile) / len(profile); plain, printed, puv = [], [], []
        for j in range(len(profile) - 1):
            r0, y0 = profile[j]; r1, y1 = profile[j + 1]
            for i in range(n):
                k = (i + 1) % n; f = [j * n + i, j * n + k, (j + 1) * n + k, (j + 1) * n + i]; a = math.tau * (i + .5) / n
                dy, dr = y1 - y0, r1 - r0; out = Vector((math.cos(a) * dy, -dr, math.sin(a) * dy)); c0 = Vector(p[f[0]]); nrm = (Vector(p[f[1]]) - c0).cross(Vector(p[f[2]]) - c0)
                if nrm.length < 1e-12: nrm = (Vector(p[f[2]]) - c0).cross(Vector(p[f[3]]) - c0)
                if nrm.dot(out) < 0: f.reverse()
                if cell is not None and band and band[0] <= j < band[1]:
                    lo, hi = profile[band[0]][1], profile[band[1]][1]; q = []
                    for v in f:
                        i_ = v % n; i_ = n if i_ == 0 and i == n - 1 else i_; u = (i_ / n * 2 + .5) % 1; mid = ((i + .5) / n * 2 + .5) % 1
                        if u - mid > .5: u -= 1
                        if mid - u > .5: u += 1
                        q.append(cell_uv(cell, 1 - u, (p[v][1] - lo) / (hi - lo)))
                    printed.append(f); puv.append(q)
                else: plain.append(f)
        if plain: self.mesh(p, plain, color, surf)
        if printed: self.mesh(p, printed, "#ffffff", "print", puv)
        if cap:
            for j, s in ((0, -1), (len(profile) - 1, 1)):
                if profile[j][0] > .001: f = list(range(j * n, j * n + n)); self.mesh([p[i] for i in f], [list(range(n))], color, surf, None, (x, profile[j][1] - s, z))
    def tube(self, pts, r, color, surf="gloss", n=8, cap=True):
        pts = [Vector(q) for q in pts]; rs = r if isinstance(r, (list, tuple)) else [r] * len(pts); p, fs = [], []; u = None
        for i, q in enumerate(pts):
            t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
            u = (u - t * u.dot(t)).normalized() if u is not None and (u - t * u.dot(t)).length > .01 else t.cross(Vector((.13, 1, .07)) if abs(t.y) < .9 else Vector((1, 0, .1))).normalized(); w = t.cross(u)
            p += [q + (u * math.cos(math.tau * k / n) + w * math.sin(math.tau * k / n)) * rs[i] for k in range(n)]
        for i in range(len(pts) - 1):
            for k in range(n): f = (i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k); self.mesh_later(fs, f)
        self.mesh(p, fs, color, surf)
        if cap:
            for i, o in ((0, 1), (len(pts) - 1, -2)):
                if rs[i] > .001: self.mesh(p[i * n:i * n + n], [list(range(n))], color, surf, None, pts[i] * 2 - (pts[i] * 2 - pts[i + (1 if i == 0 else -1)]))
    @staticmethod
    def mesh_later(fs, f): fs.append(f)
    def slab(self, outline, y0, y1, color, surf="soft", top=None):
        """Upright prism from an (x, z) outline that is star-shaped about its middle."""
        n = len(outline); cx, cz = sum(a for a, _ in outline) / n, sum(b for _, b in outline) / n
        p = [(a, y0, b) for a, b in outline] + [(a, y1, b) for a, b in outline]; self.mesh(p, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], color, surf, None, (cx, (y0 + y1) / 2, cz))
        for y, o in ((y0, 1), (y1, -1)): self.mesh([(cx, y, cz)] + [(a, y, b) for a, b in outline], [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)], top if top and y == y1 else color, surf, None, (cx, y + o, cz))
    # ---- printed faces
    def decal(self, x, y, z, w, h, cell, face="F", crop=(0, 0, 1, 1), surf="print", tint="#ffffff"):
        n = {"F": (0, 0, -1), "B": (0, 0, 1), "L": (-1, 0, 0), "R": (1, 0, 0), "U": (0, 1, 0)}[face]; n = Vector(n); up = Vector((0, 1, 0)) if face != "U" else Vector((0, 0, 1)); right = up.cross(n) if face != "U" else Vector((-1, 0, 0)); c = Vector((x, y, z))
        p = [c + right * a * w / 2 + up * b * h / 2 for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; u0, v0, u1, v1 = crop
        self.mesh(p, [(0, 1, 2, 3)], tint, surf, [[cell_uv(cell, u, v) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))]], c - n)
    def carton(self, x, y, z, w, h, d, cell, color, r=0):
        """Printed carton standing on y: the label shows on every upright side."""
        self.box(x, y + h / 2, z, w, h, d, color, "soft")
        e = .0008; self.decal(x, y + h / 2, z - d / 2 - e, w, h, cell); self.decal(x, y + h / 2, z + d / 2 + e, w, h, cell, "B")
        c = (.12, 0, .88, 1); self.decal(x - w / 2 - e, y + h / 2, z, d, h, cell, "L", c); self.decal(x + w / 2 + e, y + h / 2, z, d, h, cell, "R", c)
    # ---- output
    def objects(self):
        made = []
        for surf, (V, F, C, U) in self.parts.items():
            me = bpy.data.meshes.new(surf); me.from_pydata([(v[0], -v[2], v[1]) for v in V], [], F); me.validate(clean_customdata=False)
            col = me.color_attributes.new("Color", "FLOAT_COLOR", "CORNER"); uv = me.uv_layers.new(); k = 0
            for poly in me.polygons:
                q = U[k] if k < len(U) else [(0, 0)] * poly.loop_total; k += 1
                for j, l in enumerate(poly.loop_indices): col.data[l].color = (*C[me.loops[l].vertex_index], 1); uv.data[l].uv = q[j] if j < len(q) else (0, 0)
            me.color_attributes.active_color = col; me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(40))
            me.materials.append(bpy.data.materials.get(surf) or bpy.data.materials.new(surf)); o = bpy.data.objects.new(surf + "-" + self.name, me); bpy.context.collection.objects.link(o); made.append(o)
        return made

def cell_uv(cell, u, v):
    u, v = .02 + .96 * u, .02 + .96 * v; return ((cell % CELLS + u) / CELLS, 1 - (cell // CELLS + 1 - v) / CELLS)
