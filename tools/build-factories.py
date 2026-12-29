"""Northgate industrial district: 18 named factories that fill whole street blocks.

Run: blender --background --factory-startup --python-exit-code 3 --python tools/build-factories.py
Front is -z; CityLookSetup turns every works to face north (+z). Sizes: LARGE 43.5 x 68.5, LONG 18.5 x 68.5,
WIDE 43.5 x 18.5, SMALL 18.5 x 18.5. Writes factories.json with the address, sign and chimneys of each works.
"""
from pathlib import Path
town_ = (Path(__file__).resolve().parent / "build-town.py").read_text(encoding="utf-8")
FACTORY = True
exec(compile(town_.split("\nSMALL, SHALLOW")[0].replace("__file__", repr(str(Path(__file__).resolve()))), "build-town.py", "exec"))
ASPHALT, CONCRETE, YELLOW, RED = "#74777a", "#b9b8b0", "#e3bd4a", "#c0332c"

# ---------------------------------------------------------------- shared industrial parts
def branch(k, a, b, r, colour, n=8, mat="solid", r2=None):
    a, b = Vector(a), Vector(b); d = (b - a).normalized(); u = d.cross(Vector((0, 1, 0)) if abs(d.y) < .9 else Vector((1, 0, 0))).normalized(); v = d.cross(u); r2 = r if r2 is None else r2
    R = lambda c, q: [c + (u * math.cos(i * math.tau / n) + v * math.sin(i * math.tau / n)) * q for i in range(n)]
    p, q = R(a, r), R(b, max(r2, .001)); m = (a + b) / 2
    for i in range(n): j = (i + 1) % n; k.poly([p[i], p[j], q[j], q[i]], colour, mat, m)
    k.poly(p, colour, mat, m); k.poly(q, colour, mat, m)
def put(target, source, x, y, z, turn=0, scale=1):
    # Shared vehicles and furniture are only noted down here; the city places one common model at each spot.
    ref = getattr(source, "ref", None); notes = ([(*ref, 0, 0, 0, 0, 1)] if ref else []) + getattr(source, "props", [])
    if getattr(target, "baked", False) and ref: put(target, bake(*ref), x, y, z, turn, scale); notes = []
    for name, tint, px, py, pz, pt, ps in notes: a, b = math.cos(turn) * scale, math.sin(turn) * scale; target.props = getattr(target, "props", []) + [(name, tint, x + px * a - pz * b, y + py * scale, z + px * b + pz * a, turn + pt, ps * scale)]
    c, s = math.cos(turn) * scale, math.sin(turn) * scale
    for mat, (v, f, col, uv) in source.parts.items():
        V, F, C, U = target.parts.setdefault(mat, ([], [], [], [])); base_ = len(V)
        V += [Vector((x + p.x * c - p.z * s, y + p.y * scale, z + p.x * s + p.z * c)) for p in v]; F += [tuple(base_ + i for i in q) for q in f]; C += col; U += uv
def save_props(k):
    """Places of the shared props in this model, in Unity's mirrored x."""
    (OUT / f"{k.name}-props.json").write_text(json.dumps({"items": [{"model": m, "tint": t.lstrip("#"), "x": round(-x, 3), "y": round(y, 3), "z": round(z, 3), "yaw": round(math.degrees(a) % 360, 2), "scale": round(s, 3)} for m, t, x, y, z, a, s in getattr(k, "props", [])]}))
def with_props(k):
    """Everything as plain geometry, for the preview pictures."""
    if not getattr(k, "props", None): return k
    full = Kit(k.name + "-shown"); put(full, Kit("none"), 0, 0, 0); full.parts = {m: tuple(list(q) for q in p) for m, p in k.parts.items()}
    for m, t, x, y, z, a, s in k.props: put(full, bake(m, t), x, y, z, a, s)
    return full
exec(compile((Path(__file__).resolve().parent / "props_kit.py").read_text(encoding="utf-8"), "props_kit.py", "exec"))
def ground_text(k, text, x, y, z, size, colour, turn=0, mat="solid"):
    """Letters painted on the ground or a roof; upright for someone looking towards +z at turn 0."""
    t = Kit("t"); lettering(Side(t, 0, 0, 1, 0, "F"), text, 0, 0, size, colour); (v, f, c, uv) = t.parts["lit"]; a, b = math.cos(turn), math.sin(turn)
    for q in f: k.poly([(x + v[i].x * a - v[i].y * b, y, z + v[i].x * b + v[i].y * a) for i in q], colour, mat, (x, y - 5, z))
def wheel(k, x, y, z, r, w=.3): branch(k, (x - w / 2, y, z), (x + w / 2, y, z), r, "#26292b", 10); branch(k, (x - w / 2 - .02, y, z), (x + w / 2 + .02, y, z), r * .5, STEEL, 8)
def fence(k, hw, hd, gates=(), y=.12, colour="#7d868a"):
    """Post-and-rail boundary; gates are (centre x, width) openings in the front."""
    def run(ax, a0, a1, fixed):
        n = max(1, round((a1 - a0) / 2.6))
        for i in range(n + 1): v = a0 + (a1 - a0) * i / n; k.box((v, y + .8, fixed) if ax else (fixed, y + .8, v), (.08, 1.6, .08), colour)
        for h in (.35, .95, 1.5): k.box(((a0 + a1) / 2, y + h, fixed) if ax else (fixed, y + h, (a0 + a1) / 2), (a1 - a0, .05, .04) if ax else (.04, .05, a1 - a0), colour)
    run(False, -hd, hd, -hw); run(False, -hd, hd, hw); run(True, -hw, hw, hd); at = -hw
    for x, w in sorted(gates):
        run(True, at, x - w / 2, -hd); at = x + w / 2
        for e in (-1, 1): k.box((x + e * w / 2, y + 1, -hd), (.3, 2, .3), CONCRETE)
        k.box((x - w / 2 + .5, y + .55, -hd + .5), (.35, 1, .35), YELLOW); k.box((x + .3, y + 1, -hd + .5), (w - 1, .1, .1), WHITE); [k.box((x - w / 2 + 1.2 + i * 1.2, y + 1, -hd + .5), (.5, .11, .11), RED) for i in range(int((w - 1.6) / 1.2))]
    run(True, at, hw, -hd)
def yard(k, hw, hd, gates):
    k.box((0, .06, 0), (hw * 2, .12, hd * 2), ASPHALT); fence(k, hw - .15, hd - .15, gates)
    for x, w in gates: k.box((x, .125, -hd + 2.2), (w - .6, .012, .18), WHITE); ground_text(k, "IN", x + w / 4, .127, -hd + 3.4, 1, WHITE); ground_text(k, "OUT", x - w / 4, .127, -hd + 3.4, 1, WHITE)
def bays(k, x, z, n, w=2.6, d=4.6, cars=(), along="x"):
    for i in range(n + 1): k.box((x + i * w, .126, z) if along == "x" else (x, .126, z + i * w), (.09, .012, d) if along == "x" else (d, .012, .09), WHITE)
    for i, c in cars: put(k, minicar(c, i % 4 == 3), *((x + (i + .5) * w, .12, z) if along == "x" else (x, .12, z + (i + .5) * w)), 0 if along == "x" else math.pi / 2)
def lamp_mast(k, x, z, h=7): k.tube((x, .1, z), .09, h, "#5c676b", 6, .06); [k.box((x + e * .6, h + .1, z), (.9, .1, .3), WARM, "lit", bottom=True) for e in (-1, 1)]; k.box((x, h + .18, z), (1.9, .08, .1), "#5c676b")
def silo(k, x, z, r, h, colour=STEEL, y=.12, legs=0, bands=4, n=16):
    for e in range(4 if legs else 0): a = e * math.tau / 4 + .78; k.box((x + math.cos(a) * r * .75, y + legs / 2, z + math.sin(a) * r * .75), (.22, legs, .22), "#5c676b")
    if legs: k.tube((x, y + legs - 1, z), r * .25, 1, mul(rgb(colour), .8), n, r)
    b = y + legs; k.tube((x, b, z), r, h, colour, n); [k.tube((x, b + (i + .5) * h / bands, z), r + .05, .1, mul(rgb(colour), .78), n) for i in range(bands)]
    k.tube((x, b + h, z), r + .06, r * .55, mul(rgb(colour), .9), n, .25); k.tube((x, b + h + r * .55, z), .3, .4, "#5c676b", 8)
    for e in (-1, 1): k.box((x + e * .22, b + h / 2, z - r - .16), (.05, h, .05), "#5c676b")
    for i in range(int(h / .6)): k.box((x, b + .3 + i * .6, z - r - .16), (.44, .04, .04), "#5c676b")
def globe(k, x, z, r, colour=WHITE):
    ball(k, (x, r + 1.6, z), r, colour, n=16); [branch(k, (x + math.cos(a) * r * .9, .1, z + math.sin(a) * r * .9), (x + math.cos(a) * r * .86, r + 1.3, z + math.sin(a) * r * .86), .12, "#5c676b", 6) for a in (i * math.tau / 6 for i in range(6))]; k.tube((x, r + 1.5, z), r + .06, .16, mul(rgb(colour), .7), 16)
def stack(k, x, z, h, r=.85, colour="#a65f49", bands=RED, y=.12, smoke=True):
    k.tube((x, y, z), r * 1.7, 1.6, CONCRETE, 14, r * 1.5); k.tube((x, y + 1.6, z), r * 1.35, h - 1.6, colour, 14, r)
    for i in range(3): t = 1 - i * .11; rr = r * 1.35 + (r - r * 1.35) * t; k.tube((x, y + h * t - 1.1, z), rr + .05, 1.1, bands if i % 2 == 0 else WHITE, 14, rr + .03)
    k.tube((x, y + h, z), r * 1.12, .25, "#3a3f42", 14)
    if smoke: k.smoke.append((x, y + h + .3, z, r))
def hall(k, cx, cz, w, d, h, wall, trim, roof_="flat", rib=True, glaze=True, y=.12):
    """Production hall: plinth, ribbed cladding, a glazed band and a sawtooth, barrel, gabled or flat roof."""
    s = body(k, cx, cz, w, d, y, y + h, wall, "solid"); k.box((cx, y + .6, cz), (w + .16, 1.2, d + .16), "#8f8d85", ground=.8)
    for q in "FBLR":
        n = round(s[q].w / 1.1)
        if rib: [s[q].box((i + .5 - n / 2) * s[q].w / n, y + h / 2 + .6, .03, .12, h - 1.2, .08, mul(rgb(wall), .88)) for i in range(n)]
        s[q].box(0, y + h - .3, .08, s[q].w + .2, .6, .2, trim, bottom=True)
        m = max(2, round(s[q].w / 3.4))
        if glaze:
            for i in range(m): lit = (i * 3 + ord(q)) % 5 == 0; s[q].box((i + .5 - m / 2) * s[q].w / m, y + h - 1.75, .06, s[q].w / m - .5, 1.35, .1, "#4c585d"); [s[q].pane((i + .5 - m / 2) * s[q].w / m + e * (s[q].w / m - .6) / 4, y + h - 1.75, .13, (s[q].w / m - .6) / 2 - .06, 1.15, WARM if lit else "#7197a2", "lit" if lit else "glass") for e in (-1, 1)]
    t = y + h
    if roof_ == "saw":
        n = max(2, round(d / 5)); p = d / n
        for i in range(n):
            z0, z1 = cz - d / 2 + i * p, cz - d / 2 + (i + 1) * p; a = w / 2; P = lambda e, yy, z: (cx + e * a, yy, z)
            k.hull([[P(-1, t, z0), P(1, t, z0), P(1, t + 2.2, z0 + .4), P(-1, t + 2.2, z0 + .4)], [P(-1, t + 2.2, z0 + .4), P(1, t + 2.2, z0 + .4), P(1, t, z1), P(-1, t, z1)], [P(-1, t, z0), P(-1, t + 2.2, z0 + .4), P(-1, t, z1)], [P(1, t, z0), P(1, t + 2.2, z0 + .4), P(1, t, z1)]], "#b9c0bf")
            m = round(w / 2.2)
            for j in range(m): u = cx - a + (j + .5) * w / m; g = w / m / 2 - .08; lit = (i + j) % 5 == 0; k.poly([(u - g, t + .3, z0 + .03), (u + g, t + .3, z0 + .03), (u + g, t + 2, z0 + .34), (u - g, t + 2, z0 + .34)], WARM if lit else "#7fa3ae", "lit" if lit else "glass", (u, t, z0 + 4))
            for j in range(m + 1): u = cx - a + j * w / m; k.hull([[(u - .05, t + 2.26, z0 + .42), (u + .05, t + 2.26, z0 + .42), (u + .05, t + .06, z1), (u - .05, t + .06, z1)]], "#929a9b")
    elif roof_ in ("barrel", "gable"):
        n = 12 if roof_ == "barrel" else 2; rise = w * (.2 if n == 12 else .24); a = w / 2 + .3
        pts = [(-math.cos(math.pi * i / n) * a, t + math.sin(math.pi * i / n) * rise) for i in range(n + 1)]
        for i in range(n):
            (x0, y0), (x1, y1) = pts[i], pts[i + 1]; sky = n == 12 and i in (4, 7); k.poly([(cx + x0, y0, cz - d / 2 - .3), (cx + x1, y1, cz - d / 2 - .3), (cx + x1, y1, cz + d / 2 + .3), (cx + x0, y0, cz + d / 2 + .3)], "#8fb6c0" if sky else mul(rgb("#aab3b4"), 1.05 if i % 2 else .95), "glass" if sky else "solid", (cx, 0, cz))
            m = round(d / 2)
            for j in range(m + 1): z = cz - d / 2 + j * d / m; k.hull([[(cx + x0, y0 + .05, z - .05), (cx + x1, y1 + .05, z - .05), (cx + x1, y1 + .05, z + .05), (cx + x0, y0 + .05, z + .05)]], "#8b9596")
            for e in (-1, 1): z = cz + e * d / 2; k.poly([(cx + x0, t, z), (cx + x1, t, z), (cx + x1, y1, z), (cx + x0, y0, z)] if 0 < i < n - 1 or n == 2 else [(cx + x0, t, z), (cx + x1, t, z), (cx + (x1 if i == 0 else x0), max(y0, y1), z)], wall, center=(cx, t, cz))
        for j in range(3 if d > 16 else 1): z = cz + (j - (1 if d > 16 else 0)) * d / 3.4; k.box((cx, t + rise + .5, z), (1.6, .8, 2.4), "#8c989a"); k.box((cx, t + rise + .98, z), (2, .16, 2.8), "#6f7b7e")
    else:
        deck(k, cx, cz, w + .1, d + .1, t, wall, trim, .6); nx, nz = max(1, int(w / 9)), max(1, int(d / 11))
        for i in range(nx):
            for j in range(nz):
                X, Z = cx + (i + .5 - nx / 2) * w / nx, cz + (j + .5 - nz / 2) * d / nz
                if (i + j) % 3 == 0: skylight(k, X, t + .1, Z, 2, 3.4, (i + j) % 2 == 0)
                elif (i + j) % 3 == 1: solar(k, X, Z, t + .15, 4, 2)
                else: ac(k, X, t + .1, Z, 2.4, 1.6, 1.2, 2)
    return s
def docks(k, s, us, trim, vans=(), h=3.4, reach=5.3, line=6):
    """Loading doors with canopies, bumpers and lorries reversed up to them."""
    for i, u in enumerate(us):
        s.box(u, .12 + .5, .5, 3.3, 1, 1, CONCRETE); shutter(s, u, 2.9, h, "#aeb6b6", INK, False, 1.12); s.box(u, h + 1.55, .9, 3.8, .2, 1.9, trim, bottom=True); lettering(s, str(i + 1), h + 1.95, .16, .7, "#fff3d6", u=u)
        for e in (-1, 1): s.box(u + e * 1.3, .9, 1.05, .22, .6, .16, "#26292b"); x, _, z = s.p(u + e * 1.75, 0, .4 + line / 2); s.k.box((x, .127, z), (.12, .012, line) if s.which in "FB" else (line, .012, .12), YELLOW)
        if i < len(vans) and vans[i]: x, _, z = s.p(u, 0, reach); put(k, vans[i], x, .12, z, {"F": 0, "B": math.pi, "R": math.pi / 2, "L": -math.pi / 2}[s.which])
def office(k, cx, cz, w, d, floors, wall, trim, title=None, size=1, sub=None):
    h = floors * 3.5 + .5; s = walls(k, cx, cz, w, d, h, wall, "solid", .12); n = max(3, round(w / 2.2))
    for f_ in range(floors):
        y = .12 + 2 + f_ * 3.5
        for q in "FBLR":
            m = n if q in "FB" else max(2, round(d / 2.2)); s[q].box(0, y, .05, s[q].w - .3, 2, .1, INK)
            for i in range(m):
                lit = (i * 2 + f_ + ord(q)) % 4 == 0; s[q].pane((i + .5 - m / 2) * (s[q].w - .4) / m, y, .11, (s[q].w - .4) / m - .12, 1.8, WARM if lit else "#7197a2", "lit" if lit else "glass")
    s["F"].box(0, 1.7, .14, 2.4, 3.1, .12, trim); s["F"].pane(0, 1.55, .22, 1.9, 2.6, "#8fb7bd"); s["F"].box(0, 3.35, .9, 3.6, .22, 1.9, trim, bottom=True); band(k, s, .12 + h, .45, trim, .12)
    deck(k, cx, cz, w + .1, d + .1, h + .2, wall, trim, .5); ac(k, cx + w / 4, h + .3, cz + d / 8, 1.8, 1.3, 1, 2)
    if sub: sign(s["F"], sub, .12 + 3.72, min(.62, (w - 1) / len(sub) / .72), trim, o=.2)
    if title: standing(k, title, cx, h + .7, cz - d / 2 + .4, min(size, (w - .6) / (len(title) + 1.5) / .7), trim)
    return s
def standing(k, text, x, y, z, size, board, posts=True):
    """Big roof letters on a frame, readable from the street and from behind."""
    w = len(text) * size * .7 + size; k.box((x, y + size * 1.15, z), (w, size * 1.7, .3), board, bottom=True)
    for e in (-1, 1): k.box((x, y + size * 1.15 + e * size * .86, z), (w + .16, .12, .4), "#f0d9a2", bottom=True)
    for q in "FB": lettering(Side(k, x, z, w, .3, q), text, y + size * 1.12, .03, size, "#fff3d6")
    for i in range(max(2, int(w / 4))): u = x + ((i + .5) / max(2, int(w / 4)) - .5) * w * .9; k.box((u, y + .2, z + .1), (.16, 1, .16), "#5c676b"); branch(k, (u, y - .1, z + 1.3), (u, y + size, z + .15), .06, "#5c676b", 5)
def conveyor(k, a, b, colour="#d9a441"):
    branch(k, a, b, .55, colour, 6); n = 4
    for i in range(1, n): p = Vector(a).lerp(Vector(b), i / n); k.box((p.x, p.y / 2, p.z), (.2, p.y, .2), "#5c676b")
def pallets(k, x, z, n, colours, w=1.3):
    for i in range(n): X, Z = x + (i % 4) * (w + .35), z + (i // 4) * (w + .35); put(k, prop("Pallet", colours[i % len(colours)]), X, .12, Z, .04 * (i % 3 - 1)) if i % 3 != 2 else [put(k, prop("Drum", colours[(i + j) % len(colours)]), X + a * .33, .12, Z + b * .33) for j, (a, b) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1)))]
def hedge(k, x, z, w, d): k.box((x, .3, z), (w, .4, d), "#8f877a"); [shrub(k, (x + k.rnd.uniform(-w / 2, w / 2) * .9, .5, z + k.rnd.uniform(-d / 2, d / 2) * .7), k.rnd.uniform(.35, .55), None, 1, (None, "white", None, "yellow")[i % 4]) for i in range(int(max(w, d) * 1.6))]

# ---------------------------------------------------------------- giant products for the roofs (about 6 m)
def product(kind):
    k = Kit("product"); k.baked = True
    if kind == "car": put(k, minicar("#d8402f"), 0, 0, 0, math.pi / 2, 1.9); k.tube((0, -.3, 0), 4.6, .35, WHITE, 24)
    elif kind == "steel":
        for i, (x, y) in enumerate(((-1.3, 0), (1.3, 0), (0, 1.9))):
            for z in (0,): k.box((x, y + .15, z), (2, .3, 7), "#8295a0", bottom=True); k.box((x, y + .9, z), (.35, 1.3, 7), "#6d818c"); k.box((x, y + 1.65, z), (2, .3, 7), "#8295a0", bottom=True)
    elif kind == "can":
        for x, c, t in ((-2, "#c0392b", "SOUP"), (2, "#3a8f5a", "PEAS")): k.tube((x, 0, 0), 1.8, 4.6, c, 20); [k.tube((x, y, 0), 1.88, .25, STEEL, 20) for y in (0, 4.4)]; k.tube((x, 1.4, 0), 1.84, 1.8, "#f6ecd2", 20); [lettering(Side(k, x, 0, 3.7, 3.74, q), t, 2.3, .02, 1, c) for q in "FB"]
    elif kind == "chair":
        c = "#b5713c"; k.box((0, 2.4, 0), (3.6, .5, 3.6), "#4f8f8a", bottom=True); k.box((0, 4.6, 1.6), (3.6, 3.8, .5), "#4f8f8a"); [k.box((a * 1.6, 1.1, b * 1.6), (.4, 2.3, .4), c) for a in (-1, 1) for b in (-1, 1)]; [k.box((a * 1.9, 3.6, 0), (.4, .35, 3.4), c, bottom=True) for a in (-1, 1)]; [k.box((a * 1.9, 3, -1.4), (.35, 1, .35), c) for a in (-1, 1)]
    elif kind == "milk":
        k.tube((0, 0, 0), 1.7, 4, "#fbfaf4", 20); k.tube((0, 4, 0), 1.7, 1.4, "#fbfaf4", 20, .85); k.tube((0, 5.4, 0), .85, .8, "#fbfaf4", 20); k.tube((0, 6.1, 0), 1, .5, "#2f6fb0", 20); [lettering(Side(k, 0, 0, 3.4, 3.44, q), "MILK", 2.3, .02, 1.1, "#2f6fb0") for q in "FB"]
    elif kind == "beer":
        k.tube((0, 0, 0), 1.9, 4.6, "#e2a02c", 18); k.tube((0, 0, 0), 2, .5, "#f4e4bb", 18)
        for i in range(9): a = i * math.tau / 9; ball(k, (math.cos(a) * 1.4, 4.9, math.sin(a) * 1.4), .75, "#fffaf0", n=8)
        ball(k, (0, 5.2, 0), 1.2, "#fffaf0", n=10); [branch(k, p, q, .28, "#f4e4bb", 8) for p, q in (((1.8, 3.8, 0), (3.3, 3.6, 0)), ((3.3, 3.6, 0), (3.3, 1.3, 0)), ((3.3, 1.3, 0), (1.8, 1.1, 0)))]
    elif kind == "thread":
        for x, c in ((-2, "#c0407a"), (2, "#2f7f9a")): k.tube((x, 0, 0), 1.8, .5, "#d9b27a", 18); k.tube((x, .5, 0), 1.35, 3.6, c, 18); [k.tube((x, .7 + i * .45, 0), 1.42, .2, mul(rgb(c), 1.2), 18) for i in range(8)]; k.tube((x, 4.1, 0), 1.8, .5, "#d9b27a", 18)
    elif kind == "bottle":
        for x, c, h in ((-2.2, "#3f9a6a", 3), (0, "#4f9fc0", 4), (2.2, "#c98a3a", 2.6)): k.tube((x, 0, 0), 1, h, c, 16, mat="solid"); k.tube((x, h, 0), 1, .9, c, 16, .38); k.tube((x, h + .9, 0), .38, 1.1, c, 12); k.tube((x, h + 1.9, 0), .46, .25, "#f6ecd2", 12)
    elif kind == "chip":
        k.box((0, 2.9, 0), (5, 5, .8), "#24303a", bottom=True); [k.box((0, 2.9, e * .42), (2.6, 2.6, .06), "#3fb39a", "lit", bottom=True) for e in (-1, 1)]
        for i in range(6): [k.box((e * 2.9, .9 + i * .8, 0), (.9, .3, .3), "#d9b04a", bottom=True) for e in (-1, 1)]; k.box((-2 + i * .8, 5.7, 0), (.3, .8, .3), "#d9b04a")
    elif kind == "recycle":
        for i in range(3):
            a, b = math.pi / 2 + i * math.tau / 3, math.pi / 2 + (i + 1) * math.tau / 3; P = lambda t, r=2.6: Vector((math.cos(t) * r, 3 + math.sin(t) * r, 0)); p, q = P(a + .35), P(b - .55); branch(k, p, q, .45, "#3a9a5a", 8); branch(k, q, q + (q - p).normalized() * 1.5, 1, "#3a9a5a", 8, r2=.02)
        ring = [(math.cos(j * math.tau / 30) * 2.5, 3 + math.sin(j * math.tau / 30) * 2.5, .0) for j in range(31)]; [branch(k, a, b, .12, "#5c676b", 6) for a, b in zip(ring, ring[1:])]   # the hoop and stand that carry the arrows
        k.box((0, .1, 0), (3.2, .24, 1.6), "#5c676b"); [branch(k, (e * 1.2, .1, 0), (e * .9, .7, 0), .14, "#5c676b", 6) for e in (-1, 1)]
    elif kind == "parcel":
        k.box((0, 1.9, 0), (4.6, 3.8, 3.6), "#c89a5e", bottom=True); k.box((0, 1.9, 0), (.8, 3.86, 3.66), "#e9d3a0", bottom=True); k.box((0, 3.82, 0), (4.62, .06, .7), "#e9d3a0"); k.box((-1.4, 4.7, 0), (2.4, 1.8, 2.2), "#b98549"); [k.box((1.4, 1.1, e * 1.82), (1.2, .8, .04), WHITE, bottom=True) for e in (-1, 1)]
    elif kind == "bread":
        for i in range(6): x = -2.5 + i; ball(k, (x, 1.5, 0), 1.7, "#c9853c" if i % 2 else "#d39347", n=12, stretch=(.62, 1)); 
        for i in range(5): k.box((-2 + i, 3.1, 0), (.18, .3, 1.7), "#f0d4a0", turn=.5)
    elif kind == "ice":
        for x, c in ((-1.8, "#f3a9bd"), (1.8, "#fbf0cf")): k.tube((x, 0, 0), .05, 3.2, "#d9a15c", 14, 1.4); ball(k, (x, 3.9, 0), 1.6, c, n=14); ball(k, (x, 5.4, 0), 1.15, "#8a5a3a" if x < 0 else "#a9dcc4", n=12); ball(k, (x, 6.6, 0), .35, RED, n=8)
    elif kind == "book":
        k.box((0, .5, 0), (5.2, .9, 3.8), "#2f6f9a"); k.box((.1, .5, -.06), (5.1, .7, 3.84), "#f6f1e4"); k.box((.2, 1.4, .1), (4.8, .8, 3.6), "#c0503f"); k.box((.3, 1.4, 0), (4.7, .6, 3.66), "#f6f1e4")
        for e in (-1, 1): k.hull([[(0, 2.2, -1.9), (0, 2.2, 1.9), (e * 3, 3.6, 1.9), (e * 3, 3.6, -1.9)], [(0, 1.9, -1.9), (0, 1.9, 1.9), (e * 3, 3.3, 1.9), (e * 3, 3.3, -1.9)]], "#fbf7ea"); [k.hull([[(e * .5, 2.46 + 0, -1.5 + i * .5), (e * 2.6, 3.44, -1.5 + i * .5), (e * 2.6, 3.44, -1.3 + i * .5), (e * .5, 2.46, -1.3 + i * .5)]], "#7d868a") for i in range(7)]
    elif kind == "soap":
        k.box((0, 1, 0), (4.4, 1.8, 2.8), "#7cc4cf", bottom=True); [lettering(Side(k, 0, 0, 4.4, 2.8, q), "SOAP", 1, .02, 1, WHITE) for q in "FB"]; [ball(k, (x, y, z), r, c, n=12) for x, y, z, r, c in ((-1.2, 3, 0, 1.1, "#d6f0f4"), (.7, 3.4, .3, 1.4, "#e9f7f8"), (1.9, 2.5, -.4, .7, "#c3e6ee"), (-.3, 4.9, 0, .8, "#d6f0f4"))]
    elif kind == "robot":
        c = "#d9a441"; k.box((0, 2.6, 0), (2.6, 2.4, 1.8), c, bottom=True); k.box((0, 4.9, 0), (2, 1.6, 1.6), "#c0503f"); [k.box((a * .7, .7, 0), (.8, 1.5, 1), "#7d868a") for a in (-1, 1)]; [k.box((a * 1.8, 2.7, 0), (.6, 2, .7), "#7d868a", bottom=True) for a in (-1, 1)]; k.tube((0, 5.7, 0), .08, .8, STEEL, 6); ball(k, (0, 6.6, 0), .25, RED); k.tube((0, 3.75, 0), .42, .4, STEEL, 12); k.box((0, 3.3, 0), (3.3, .34, .4), STEEL)
        for z in (-1, 1): [k.box((a * .45, 5.1, z * .82), (.4, .4, .06), "#9fe4f0", "lit", bottom=True) for a in (-1, 1)]; k.box((0, 4.5, z * .82), (1, .18, .06), WHITE); k.box((0, 2.8, z * .92), (1.3, .9, .06), "#3fb39a", "lit", bottom=True)
    elif kind == "paint":
        for x, c in ((-2.2, "#2f7fc0"), (0, "#e0b03a"), (2.2, "#c0407a")): k.tube((x, 0, 0), 1, 2.4, STEEL, 16); k.tube((x, .7, 0), 1.03, 1.1, c, 16); k.tube((x, 2.35, 0), .9, .1, c, 16); k.box((x + .5, 1.9, -1.02), (.4, 1.1, .1), c)
    elif kind == "bolt":
        for z in (-.35, .35): k.poly([(.6, 6.4, z), (-1.6, 2.9, z), (-.1, 2.9, z), (-.8, 0, z), (1.7, 3.8, z), (.2, 3.8, z), (1.6, 6.4, z)], "#f2c53d", "lit", (0, 3, 0))
        p = [(.6, 6.4), (-1.6, 2.9), (-.1, 2.9), (-.8, 0), (1.7, 3.8), (.2, 3.8), (1.6, 6.4)]
        for i in range(7): (a, b), (c, d) = p[i], p[(i + 1) % 7]; k.poly([(a, b, -.35), (c, d, -.35), (c, d, .35), (a, b, .35)], "#c9922a", center=(.05, 3.3, 0))
    return k

# ---------------------------------------------------------------- the works
works = []
def start(key, title, makes, block, size, seed):
    k = Kit("Factory" + key, seed); k.smoke = []; k.title, k.makes, k.block, k.size = title, makes, block, size; works.append(k); return k
CARS = ("#c0392b", "#e6e3da", "#2f6f9a", "#d9a441", "#4f8f6a", "#33393c")
def staff(n, seed=0): return [(i, CARS[(i * 5 + seed) % 6]) for i in range(n) if (i * 7 + seed) % 4]

LARGE, LONG, WIDEB, SMALLB = (21.7, 34.2), (9.2, 34.2), (21.7, 9.2), (9.2, 9.2)

def motors():
    k = start("Motors", "NORTHGATE MOTORS", "CARS & VANS", (112.5, -225), LARGE, 81); yard(k, *LARGE, [(14.5, 9)])
    s = hall(k, -6.6, 6.5, 27.4, 50, 8, "#dfe3e2", "#b5342c", "saw"); office(k, -6.6, -25.4, 27.4, 9, 3, "#f1efe8", "#b5342c", "NORTHGATE MOTORS", 1.7, "CARS & VANS"); put(k, product("car"), -13.6, 11.6, -24.6)
    docks(k, s["R"], (-14, -8), "#b5342c", (lorry("#b5342c", "#f1efe8", "MOTORS"), None))
    for r in range(3): bays(k, 9.8 + r * 4.3, -2, 13, 2.5, 4, [(i, CARS[(i * 3 + r) % 6]) for i in range(13) if (i + r * 5) % 7], "z")
    bays(k, 9, -16.5, 4, 2.6, 4.6, staff(4, 1)); stack(k, 18.8, 32, 17, .8, "#c9cdc9"); lamp_mast(k, 8.2, -4); lamp_mast(k, 20.6, 14); hedge(k, -6.6, -32.4, 26, 1.4); return k
def steel():
    k = start("Steel", "EASTPORT STEEL", "BEAMS & GIRDERS", (212.5, -225), LARGE, 82); yard(k, *LARGE, [(14.5, 9)]); wall = "#8d7466"
    s = hall(k, -12, 7.5, 16, 48, 12, wall, "#3f4c52", "gable"); hall(k, 1.6, 15, 10.6, 33, 8.5, "#7e8a8e", "#d9a441", "gable"); office(k, -6.6, -25.4, 27.4, 8.4, 2, "#a5705a", "#3f4c52", "EASTPORT STEEL", 1.8, "BEAMS & GIRDERS"); put(k, product("steel"), -14, 8.2, -24.6, math.pi / 2)
    # Blast furnace with its hoist, hot-air stoves and gas main.
    x, z = 15, 24; k.tube((x, .1, z), 3.4, 5, "#7a4a3a", 16); k.tube((x, 5.1, z), 3.9, 6, "#8a5644", 16, 2.4); k.tube((x, 11.1, z), 2.4, 3, "#6d4637", 16, 1.6); k.tube((x, 14.1, z), 1.1, 3, "#5c676b", 12)
    for y in (5, 9, 13): k.tube((x, y, z), 4.5 - y * .1, .16, "#5c676b", 16); [k.box((x + math.cos(a) * (4.4 - y * .1), y + .6, z + math.sin(a) * (4.4 - y * .1)), (.07, 1.1, .07), YELLOW) for a in (i * math.tau / 12 for i in range(12))]
    k.box((x, 2, z - 3.35), (1.8, 2, .3), "#ffb34d", "lit"); [silo(k, 11 + i * 3.4, 15.5, 1.4, 9, "#9a9f9f", n=12) for i in range(3)]; branch(k, (x, 16, z), (11, 11.4, 15.5), .5, "#7a8488"); branch(k, (11, 11, 15.5), (17.8, 11, 15.5), .45, "#7a8488"); conveyor(k, (18.6, .6, 6), (15.6, 14, 21.6), "#7a5a46"); k.smoke.append((x, 17.2, z, 1.1))
    # Gantry crane over the finished steel.
    for zz in (-9, 2): [k.box((e, 4, zz), (.5, 7.8, .5), YELLOW) for e in (9, 20.4)]; k.box((14.7, 8, zz), (12.4, .8, .7), YELLOW, bottom=True)
    k.box((14.7, 8.7, -3.5), (1, .7, 12), "#c9962f", bottom=True); k.box((14.7, 6.9, -3.5), (.1, 3.1, .1), INK); k.box((14.7, 5.3, -3.5), (.7, .5, .5), YELLOW, bottom=True); k.box((14.7, 4.95, -3.5), (.16, .3, .16), INK)
    for i in range(6): k.box((10.6 + i * 1.5, .5 + (i % 3) * .1, -3.5), (.9, .7 + (i % 3) * .3, 9), "#8295a0" if i % 2 else "#a5705a")
    for i in range(4): branch(k, (11 + i * 2.4, 1, 7), (12.6 + i * 2.4, 1, 7), .9, "#a7b1b5", 12)
    docks(k, s["B"], (), "#3f4c52"); stack(k, -19.4, 32.4 - .6, 26, 1); stack(k, -15.4, 32.4 - .6, 22, 1); put(k, lorry("#3f4c52", "#8295a0", "STEEL"), 11.5, .12, -21, .0); bays(k, 15, -23, 2, 2.6, 4.6, staff(2, 2)); return k
def foods():
    k = start("Foods", "HARVEST FOODS", "SOUPS, BEANS & VEGETABLES", (112.5, -150), LARGE, 83); yard(k, *LARGE, [(14.5, 9)]); g = "#3a7d4f"
    s = hall(k, -6.6, 8, 27.4, 47, 8.5, "#efe9d6", g, "barrel"); office(k, -6.6, -25, 27.4, 9, 3, "#f6f0df", g, "HARVEST FOODS", 1.8, "SOUPS, BEANS & VEGETABLES"); put(k, product("can"), -14, 11.6, -24)
    docks(k, s["R"], (-17, -11.5, -6, -.5, 5), g, (lorry(g, "#f6f0df", "FOODS"), None, lorry("#d9632f", "#f6f0df", "FOODS"), lorry(g, "#f6f0df", "FOODS"), None))
    for i in range(3): silo(k, 11 + i * 4, 26.6, 1.7, 11, "#d5d9d3", legs=3)
    for i in range(2): silo(k, 13.2 + i * 4, 21, 1.6, 8, "#d5d9d3", legs=3)
    conveyor(k, (7, 8, 24), (11.2, 15.6, 26.6)); branch(k, (11.2, 16.2, 26.6), (19.2, 16.2, 26.6), .3, "#7a8488"); stack(k, 19.2, 32.2, 19, .8, "#d5cdb9", g); pallets(k, 15.6, 13, 6, ("#c0392b", "#3a8f5a", "#d9a441")); bays(k, 9, -16, 4, 2.6, 4.6, staff(4, 3)); hedge(k, -6.6, -32.2, 26, 1.4); return k
def power():
    k = start("Power", "NORTHGATE POWER STATION", "ELECTRICITY FOR THE CITY", (212.5, -150), LARGE, 84); yard(k, *LARGE, [(14.5, 9)]); c = "#2f5f8a"
    hall(k, -9, 1.5, 22, 28, 12, "#c7ccca", c, "flat"); hall(k, 6.2, 5, 7.6, 20, 17, "#9fa8a8", c, "flat"); office(k, -6.6, -25, 27.4, 8, 2, "#e9e7df", c, "NORTHGATE POWER", 1.7, "ELECTRICITY FOR THE CITY"); put(k, product("bolt"), -15, 8.4, -24, 0, 1.2)
    for x in (-11, 6): # cooling towers
        ps = [(7.8, 0), (6.7, 5), (5.7, 11), (5.2, 16), (5.3, 20), (5.7, 24)]
        for (r0, y0), (r1, y1) in zip(ps, ps[1:]): k.tube((x, .8 + y0, 24.8), r0, y1 - y0, mul(rgb("#d9d7cf"), .92 + y0 * .006), 28, r1)
        k.tube((x, 24.9, 24.8), 5.75, .35, "#b5b3ab", 28); k.tube((x, 25.1, 24.8), 5.2, .16, "#4c5558", 28); k.smoke.append((x, 24.5, 24.8, 2.6)); [k.box((x + math.cos(a) * 7.6, .5, 24.8 + math.sin(a) * 7.6), (.3, .9, .3), "#8f8d85") for a in (i * math.tau / 20 for i in range(20))]
    stack(k, 17, 24, 34, 1.5, "#d5d3cb"); branch(k, (10, 9, 12), (16.4, 9, 23), .9, "#8a9497", 10)
    for i in range(3): # transformers and pylons
        x, z = 14.5, -10 + i * 6; k.box((x, 1.2, z), (3.4, 2, 2.4), "#6f7d80"); [k.box((x + (j - 2.5) * .55, 1.2, z - 1.4), (.2, 1.7, .6), "#5c686b") for j in range(6)]; [(k.tube((x + e, 2.2, z), .16, 1.3, "#9a5a44", 8, .1), [k.tube((x + e, 2.4 + j * .3, z), .26, .08, "#9a5a44", 8) for j in range(3)]) for e in (-1, 0, 1)]
    for z in (-13.5, 8):
        for e in (-1, 1): branch(k, (17.6 + e * 1.4, .1, z), (18, 12, z), .12, "#8a9497", 5)
        for y in (8.5, 10.5): k.box((18, y, z), (5, .14, .14), "#8a9497", bottom=True)
    for e in (-2.3, 2.3): branch(k, (18 + e, 10.4, -13.5), (18 + e, 10.4, 8), .035, INK, 4)
    bays(k, 9, -18, 4, 2.6, 4.6, staff(4, 5)); return k

def long(key, title, makes, block, seed, wall, trim, item, roof_, floors=2, back=None, h=8, vans=1, word=None):
    """18.5 m wide works running the length of a block: offices, hall, loading yard, then plant."""
    k = start(key, title, makes, block, LONG, seed); yard(k, *LONG, [(5.4, 6)]); s = hall(k, -1.2, -3, 15, 31, h, wall, trim, roof_); office(k, -1.2, -24, 15, 8.6, floors, "#f1ede2", trim, title, 1.35, makes); t = floors * 3.5 + .9
    put(k, product(item), -4.9, t, -22, 0, .78); tk = lorry(trim, "#f1ede2", word); docks(k, s["B"], (-4.6, 0, 4.6), trim, (tk, None, tk) if vans else ()); bays(k, -8, -31.5, 3, 2.5, 4.4, staff(3, seed)); lamp_mast(k, 8, 13); hedge(k, 7.6, -8, 1.2, 22); back(k); return k
def dairy(k): [silo(k, -6.4 + i * 4.2, 29.6, 1.8, 9, "#eef0ec") for i in range(3)]; branch(k, (-6.4, 9.6, 29.6), (2, 9.6, 29.6), .22, "#8a9497"); put(k, lorry("#2f6fb0", "#e8ecec", tanker=True), 6.6, .12, 28)
def brew(k): [silo(k, -6.4 + i * 3.7, 30, 1.6, 7.5, "#c98a4a" if i < 2 else "#c9ced0") for i in range(4)]; [branch(k, (-7 + i * 1.1, .8, 25.4), (-7 + i * 1.1, .8, 26.7), .55, "#8a5634", 10) for i in range(5)]; branch(k, (-6.4, 8.2, 30), (4.7, 8.2, 30), .2, "#c98a4a"); stack(k, 7.4, 25.4, 18, .7)
def mill(k): stack(k, -6.6, 30, 25, 1.05, "#9a4f3c", WHITE); hall(k, 2.4, 29.4, 11, 7, 5, "#a65f49", "#6a3550", "gable"); pallets(k, -7.8, 24.3, 4, ("#c0407a", "#2f7f9a", "#e6ddc8"))
def glassw(k): [stack(k, x, 31, 20, .85, "#a65f49") for x in (-6.4, -2.8)]; [silo(k, 1.6 + i * 3.8, 30, 1.6, 6, "#d5c9a8", legs=2.6) for i in range(2)]; [k.box((-6.4 + i * 1.6, 1.1, 25), (.16, 1.9, 2.2), "#9fd0d6", "glass") for i in range(5)]
def timber(k):
    for r in range(3):
        for i in range(5 - r): branch(k, (-6 + i * 1.2 + r * .6, .7 + r * 1.05, 26.4), (-6 + i * 1.2 + r * .6, .7 + r * 1.05, 32.8), .58, "#8a6240", 9); [k.poly([(-6 + i * 1.2 + r * .6 + math.cos(a * math.tau / 9) * .5, .7 + r * 1.05 + math.sin(a * math.tau / 9) * .5, z) for a in range(9)], "#d9b27a", center=(0, 1, 29)) for z in (26.38, 32.82)]
    [k.box((3.2 + (i % 2) * 2.8, .55 + (i // 2) * .75, 29.6), (2.4, .6, 6.4), "#d2a468" if i % 3 else "#b98a50") for i in range(6)]; k.tube((8, .1, 24.8), .9, 8, "#8a9497", 12); k.tube((8, 8.1, 24.8), .9, 1.6, "#8a9497", 12, .2)
def tech(k): [ac(k, -6 + i * 4, .12, 30, 3, 2.4, 2.2, 2) for i in range(4)]; k.tube((6.4, .1, 25), .2, 13, STEEL, 8, .1); [k.tube((6.4 + .5, 9 + i * 1.6, 25), .6, .2, WHITE, 12) for i in range(2)]; [k.box((-7 + i * 3, 1.5, 26), (2.4, 2.6, 1.2), "#3f8f9a") for i in range(3)]
def scrap(k):
    for i, c in enumerate(("#3f7f9a", "#d9a441", "#4f8f5a", "#b5523f")): x = -6.8 + i * 3.4; k.box((x, 1, 29), (3, 1.8, 5.4), c); k.box((x, 1.85, 29), (2.7, .1, 5), "#33393c"); [ball(k, (x + k.rnd.uniform(-1, 1), 1.9, 29 + k.rnd.uniform(-2, 2)), k.rnd.uniform(.4, .75), k.rnd.choice(("#c9cdc9", "#a9804f", "#7fb0c0", "#d9d2c0", "#8a9497")), n=6) for _ in range(9)]
    [k.box((7.3, .55 + j * .95, 26 + i * 1.3), (1.3, .85, 1.2), ("#b9b0a0", "#8aa0a8", "#c9a35c")[(i + j) % 3]) for i in range(4) for j in range(3)]
def depot(k):
    for i, c in enumerate(("#d9632f", "#f1ede2", "#d9632f", "#f1ede2", "#d9632f")): put(k, minicar(c, True), -7 + i * 3, .12, 30.6, 0, 1.15)
    bays(k, -8.5, 30.6, 5, 3, 5.6); k.box((7.8, 1.6, 25), (1.4, 3, 1.8), WHITE); k.box((7.8, 3.3, 25), (2.4, .2, 2.8), "#d9632f", bottom=True)

def wide(key, title, makes, block, seed, wall, trim, item, roof_, word):
    k = start(key, title, makes, block, WIDEB, seed); yard(k, *WIDEB, [(-7, 7), (17, 7)]); s = hall(k, 5.4, 3.2, 31, 11.4, 7.6, wall, trim, roof_); office(k, -15.8, 2, 10.8, 13.6, 3, "#f3ede0", trim, None, 1, makes if len(makes) < 16 else None)
    put(k, product(item), -15.8, 11.4, 3.4); standing(k, title, 5.4, 7.9 if roof_ == "flat" else 7.6, -2.3, 1.6, trim); sign(s["F"], makes, 6.75, .62, trim, o=.2); tk = lorry(trim, "#f3ede0", word); docks(k, s["F"], (-11, -5.5, 5.5, 11), trim, (None, None, None, None)); put(k, tk, -5, .12, -6.4, math.pi / 2); put(k, tk, 9.6, .12, -6.4, -math.pi / 2); return k
def small(key, title, makes, block, seed, wall, trim, item, roof_, extra=None):
    k = start(key, title, makes, block, SMALLB, seed); yard(k, *SMALLB, [(4.6, 6.4)]); s = hall(k, -.4, 2.6, 16.4, 12, 7.8, wall, trim, roof_); standing(k, title, -.4, 8, -2.9, min(1.25, 15.5 / len(title) / .74), trim); sign(s["F"], makes, 4.9, min(.62, 13 / len(makes) / .72), trim, o=.2)
    put(k, product(item), -4.6, 8.4 if roof_ == "flat" else 9.4, 2.8, 0, .85); docks(k, s["F"], (3.9,), trim, line=4); f = s["F"]; f.box(-4.2, 1.7, .1, 2.6, 3.1, .14, trim); f.pane(-4.2, 1.6, .19, 2.1, 2.7, WARM, "lit"); pane(f, -1, 2.3, 2.4, 1.9, INK, False, 3); hedge(k, -5, -7.6, 6, 1.2); put(k, minicar(trim, True), 4.4, .12, -6.4, math.pi / 2, 1.2)
    if extra: extra(k)
    return k

motors(); steel(); foods(); power()
long("Furniture", "WILLOW FURNITURE", "CHAIRS & TABLES", (75, -225), 85, "#c9a878", "#5a4030", "chair", "saw", 2, timber, word="WILLOW")
long("Textile", "THREAD & CO", "CLOTH & CLOTHING", (75, -150), 86, "#b06a56", "#6a3550", "thread", "saw", 3, mill, word="THREAD")
long("Glass", "OAK GLASSWORKS", "BOTTLES & WINDOWS", (150, -225), 87, "#9fb5b4", "#2f6b62", "bottle", "gable", 2, glassw, word="GLASS")
long("Dairy", "GREENFIELD DAIRY", "MILK & CHEESE", (150, -150), 88, "#eef0ea", "#2f6fb0", "milk", "barrel", 2, dairy, word="DAIRY")
long("Recycling", "CITY RECYCLING", "PAPER, GLASS & METAL", (175, -225), 89, "#a9b89a", "#2f7a48", "recycle", "gable", 2, scrap, word="RECYCLE")
long("Electronics", "CIRCUIT HOUSE", "PHONES & TVS", (175, -150), 90, "#dfe5e8", "#23607a", "chip", "flat", 3, tech, word="CIRCUIT")
long("Parcels", "RAPID PARCELS", "SORTING & DELIVERY", (250, -225), 91, "#e9e2d2", "#d9632f", "parcel", "flat", 2, depot, word="RAPID")
long("Brewery", "SEABRIGHT BREWERY", "BEER & CIDER", (250, -150), 92, "#a65f49", "#6b4a1f", "beer", "gable", 3, brew, word="SEABRIGHT")
wide("Bakery", "MORNING CRUST", "BREAD & CAKES", (112.5, -100), 93, "#ecd9ae", "#8a4f22", "bread", "barrel", "BREAD"); wide("Frozen", "COLDWATER", "ICE CREAM & FROZEN FOOD", (212.5, -100), 94, "#e4eef1", "#2f7fa8", "ice", "flat", "FROZEN")
small("Print", "LANTERN PRINT", "BOOKS & PAPERS", (75, -100), 95, "#c9b79a", "#34495a", "book", "flat"); small("Soap", "FRESH FOLD", "SOAP & CLEANING", (150, -100), 96, "#dcebe8", "#2f8f8a", "soap", "flat")
small("Toys", "TIN ROBOT TOYS", "TOYS & GAMES", (175, -100), 97, "#e9c9a0", "#a8443a", "robot", "flat"); small("Paint", "ROSEWOOD PAINT", "PAINT & INKS", (250, -100), 98, "#dcd3e4", "#5b3a78", "paint", "flat", lambda k: [silo(k, 7.9, 1 + i * 3, 1, 4.6, ("#2f7fc0", "#e0b03a", "#c0407a")[i], n=12) for i in range(0)])

def check(kits):
    bad = False
    for k in kits:
        vs = [v for p in k.parts.values() for v in p[0]]; b = [f(getattr(v, a) for v in vs) for a in "xz" for f in (min, max)]; hw, hd = k.size
        if b[0] < -hw - .05 or b[1] > hw + .05 or b[2] < -hd - .05 or b[3] > hd + .05: print(f"OUT {k.name} x {b[0]:.2f} {b[1]:.2f} z {b[2]:.2f} {b[3]:.2f}"); bad = True
    return bad
def scene(kits, at, shots, res=(1800, 1000), lens=40):
    """Render finished kits at given (x, z, turn) positions; shots are (file, camera, target) in kit space."""
    clear(); sc = bpy.context.scene; ids = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items]
    sc.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in ids else ids[0]; sc.eevee.taa_render_samples = 16; sc.view_settings.view_transform = "Standard"; sc.render.resolution_x, sc.render.resolution_y = res
    sc.world = bpy.data.worlds.get("w") or bpy.data.worlds.new("w"); sc.world.use_nodes = True; bg = sc.world.node_tree.nodes["Background"].inputs; bg[0].default_value = (.55, .68, .82, 1); bg[1].default_value = .7
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); sun.data.energy = 3; sc.collection.objects.link(sun); cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = lens; cam.data.clip_end = 2000
    for i, (k, (x, z)) in enumerate(zip(kits, at)):
        for o in with_props(k).objects(f"-{i}"): o.location = (x, -z, 0)
    for file, c, t in shots:
        cam.location = (c[0], -c[2], c[1]); T = Vector((t[0], -t[2], t[1])); cam.rotation_euler = (T - cam.location).to_track_quat("-Z", "Y").to_euler(); face = 1 if c[2] < t[2] else -1; sun.rotation_euler = (-face * .75, .3, .4); sc.render.filepath = str(PREVIEW / file); bpy.ops.render.render(write_still=True)
if __name__ == "__main__" and "TRANSPORT" not in globals():
    bad = check(works)
    for k in works: clear(); export(k.name, k.objects("-base")); save_props(k)
    # Unity mirrors x, then every works is turned to face +z, so kit (x, z) lands at (block x + x, block z - z).
    (OUT / "factories.json").write_text(json.dumps({"works": [{"name": k.name, "title": k.title, "makes": k.makes, "x": k.block[0], "z": k.block[1], "width": k.size[0] * 2, "depth": k.size[1] * 2, "chimneys": [{"x": round(k.block[0] + x, 2), "top": round(y, 2), "z": round(k.block[1] - z, 2), "radius": r} for x, y, z, r in k.smoke]} for k in works]}, indent=1))
    print("FACTORIES_READY", json.dumps(report))
    pos = [(k.block[0] - 165, -(k.block[1] + 170)) for k in works]
    scene(works, pos, [("factories-front.png", (75, 105, -115), (5, 0, 5)), ("factories-near.png", (20, 34, -108), (-20, 4, -40)), ("factories-back.png", (-75, 95, 150), (0, 0, 10)), ("factories-side.png", (-20, 50, -62), (-52, 4, -10))])
    if bad: raise SystemExit("Factories leave their blocks")
