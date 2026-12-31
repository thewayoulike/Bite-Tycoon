"""Leaf sprays for the trees: a twig with its leaves, one square per species, cut out by the alpha channel.

Run: python tools/build-leaf-sprigs.py     (then tools/build-trees.py uses the squares by number)
Grey is the light and shade of the leaves (the tree gives the colour), alpha is where there is leaf at all.
"""
import math, random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
OUT = Path(__file__).resolve().parents[1] / "UnityComparison/Assets/Prototype/Art/CityLook/LeafSprigs.png"
CELL, S = 512, 2; N = CELL * S

def outline(kind):
    """Half a leaf from stalk (0,0) to tip (0,1), as (half width, along)."""
    if kind == "maple": return [(0, 0), (.20, .02), (.13, .10), (.42, .10), (.33, .22), (.58, .40), (.40, .42), (.44, .56), (.24, .52), (.26, .74), (.12, .72), (0, 1)]
    if kind == "plane": return [(0, 0), (.24, .0), (.44, .14), (.36, .26), (.56, .50), (.34, .52), (.30, .62), (.22, .80), (.10, .84), (0, 1)]
    if kind == "oak": return [(0, 0), (.04, .10), (.22, .20), (.07, .29), (.34, .40), (.10, .49), (.42, .62), (.14, .70), (.34, .84), (.14, .97), (0, 1)]
    if kind == "birch": return [(0, 0), (.22, .10), (.34, .26), (.30, .42), (.22, .60), (.11, .80), (0, 1)]
    if kind == "bush": return [(0, 0), (.14, .14), (.22, .36), (.21, .60), (.12, .84), (0, 1)]
    return [(0, 0), (.20, .03), (.36, .18), (.40, .38), (.32, .60), (.16, .82), (0, 1)]   # linden: a heart

def leaf(draw_g, draw_a, at, angle, size, kind, tone, rnd):
    half = outline(kind)
    if kind == "oak":   # round lobes, not teeth
        for _ in range(2): half = [half[0]] + [p for a, b in zip(half, half[1:]) for p in ((a[0] * .75 + b[0] * .25, a[1] * .75 + b[1] * .25), (a[0] * .25 + b[0] * .75, a[1] * .25 + b[1] * .75))] + [half[-1]]
    ca, sa = math.cos(angle), math.sin(angle); curl = rnd.uniform(.78, 1)
    P = lambda x, y: (at[0] + (x * curl * ca + y * sa) * size, at[1] - (-x * curl * sa + y * ca) * size)
    g = lambda v: max(0, min(255, int(v)))
    left, right = [P(-x, y) for x, y in half], [P(x, y) for x, y in half]
    draw_g.polygon(left, fill=g(tone * .88)); draw_g.polygon(right, fill=g(tone * 1.06)); draw_a.polygon(left, fill=255); draw_a.polygon(right, fill=255)
    vein = g(tone * 1.24); draw_g.line([P(0, 0), P(0, .95)], fill=vein, width=3 * S)
    for q in (.2, .36, .52, .68):
        w = max(x for x, y in half if abs(y - q) < .22) * .72
        for e in (-1, 1): draw_g.line([P(0, q), P(e * w, q + .16)], fill=g(tone * (1.13 if e < 0 else 1.2)), width=S)

def blossom(draw_g, draw_a, at, size, tone, rnd):
    turn = rnd.uniform(0, 6)
    for i in range(5):
        a = turn + i * math.tau / 5; c = (at[0] + math.cos(a) * size * .5, at[1] + math.sin(a) * size * .5); r = size * .44; v = int(min(255, tone * rnd.uniform(.94, 1.08)))
        for d, f in ((draw_g, v), (draw_a, 255)): d.ellipse((c[0] - r, c[1] - r, c[0] + r, c[1] + r), fill=f)
    r = size * .18; draw_g.ellipse((at[0] - r, at[1] - r, at[0] + r, at[1] + r), fill=int(tone * .62))

def fir(seed):
    """A flat bough of needles: a twig with shorter and shorter side twigs, needles on both sides of all of them."""
    rnd = random.Random(seed); grey, alpha = Image.new("L", (N, N), 120), Image.new("L", (N, N), 0); dg, da = ImageDraw.Draw(grey), ImageDraw.Draw(alpha)
    def twig(x, y, a, long, w, tone):
        n = int(long / (N * .0085))
        for i in range(n):
            q = i / n; px, py = x + math.sin(a) * long * q, y - math.cos(a) * long * q; size = N * .058 * (1 - .45 * q) * rnd.uniform(.8, 1.15)
            for e in (-1, 1): b = a + e * rnd.uniform(.72, 1.02); end = (px + math.sin(b) * size, py - math.cos(b) * size); v = int(max(40, min(255, tone * rnd.uniform(.72, 1.24)))); dg.line([(px, py), end], fill=v, width=int(S * 3.4)); da.line([(px, py), end], fill=255, width=int(S * 3.4))
        tip = (x + math.sin(a) * long, y - math.cos(a) * long); [d.line([(x, y), tip], fill=f, width=int(w)) for d, f in ((dg, 78), (da, 255))]
    for i in range(9):
        q = .10 + .80 * i / 9
        for e in (-1, 1): twig(N * .5, N * (.985 - .90 * (q + .02 * e)), e * rnd.uniform(.80, .98), N * .47 * (1 - q) ** .75 * rnd.uniform(.88, 1.05) + N * .03, S * 3, 138 + 40 * q)
    twig(N * .5, N * .985, 0, N * .90, S * 5, 186); return finish(grey, alpha)

def sprig(kind, seed, count, size, spread):
    if kind == "fir": return fir(seed)
    rnd = random.Random(seed); grey, alpha = Image.new("L", (N, N), 150), Image.new("L", (N, N), 0); dg, da = ImageDraw.Draw(grey), ImageDraw.Draw(alpha); foot, top = N * .97, N * .34
    X = lambda q: N * (.5 + .035 * math.sin(q * 4 + seed)); Y = lambda q: foot + (top - foot) * q
    def twig(a, b, w):
        for d, f in ((dg, 74), (da, 255)): d.line([a, b], fill=f, width=max(2, int(w)))
    for i in range(12): twig((X(i / 12), Y(i / 12)), (X((i + 1) / 12), Y((i + 1) / 12)), S * (6 - 4 * i / 12))
    made = []
    for i in range(count):
        q = .12 + .88 * i / (count - 1); side = -1 if i % 2 else 1; reach = spread * (1 - .55 * q) * rnd.uniform(.35, 1) * N if i < count - 1 else 0; lean = (.95 - .5 * q) * side + rnd.uniform(-.2, .2) if reach else 0
        at = (X(q) + math.sin(lean) * reach, Y(q) - math.cos(lean) * reach); at = (min(N * .8, max(N * .2, at[0])), max(N * .33, at[1])); twig((X(q), Y(q)), at, S * 2.4); made.append((at, lean + rnd.uniform(-.55, .55), q))
        if kind != "cherry" and reach > N * .1: mid = ((at[0] + X(q)) / 2, (at[1] + Y(q)) / 2); made.append((mid, lean + side * rnd.uniform(.5, 1.1), q))
    rnd.shuffle(made); made.sort(key=lambda m: m[2] + rnd.uniform(-.3, .3))
    for k, (at, a, q) in enumerate(made):
        tone = 128 + 74 * k / len(made) + rnd.uniform(-12, 12)
        if kind == "cherry": [blossom(dg, da, (at[0] + rnd.uniform(-1, 1) * N * .05, at[1] + rnd.uniform(-1, 1) * N * .05), size * N * rnd.uniform(.8, 1.15), tone + 34, rnd) for _ in range(3)]
        else: leaf(dg, da, at, a, size * N * rnd.uniform(.78, 1.12), kind, tone, rnd)
    return finish(grey, alpha)

def finish(grey, alpha):
    # Nothing may touch the edge of its square, or the next one shows through at a distance.
    rim = Image.new("L", (N, N), 0); ImageDraw.Draw(rim).rectangle((N * .015, N * .015, N * .985, N * .985), fill=255); alpha = Image.composite(alpha, Image.new("L", (N, N), 0), rim)
    # The colour runs on past the outline, so no pale or dark rim appears when the picture shrinks.
    wide = grey.copy(); hole = alpha.copy()
    for r in (4, 10, 24): soft = Image.composite(wide, Image.new("L", (N, N), 0), hole).filter(ImageFilter.GaussianBlur(r)); weight = hole.filter(ImageFilter.GaussianBlur(r)); fill = Image.eval(soft, lambda v: v); px = [min(255, int(a * 255 / b)) if b > 3 else 150 for a, b in zip(fill.tobytes(), weight.tobytes())]; near = Image.new("L", (N, N)); near.putdata(px); wide = Image.composite(wide, near, hole); hole = weight.point(lambda v: 255 if v > 3 else 0)
    return wide.resize((CELL, CELL), Image.LANCZOS), alpha.resize((CELL, CELL), Image.LANCZOS)

sheet = Image.new("RGBA", (CELL * 4, CELL * 2))
for n, (kind, count, size, spread) in enumerate([("maple", 9, .30, .34), ("linden", 10, .27, .32), ("oak", 10, .32, .30), ("birch", 14, .17, .32), ("plane", 8, .33, .34), ("cherry", 12, .052, .34), ("fir", 0, 0, 0), ("linden", 13, .21, .34)]):
    grey, alpha = sprig(kind, n * 7 + 3, count, size, spread); sheet.paste(Image.merge("RGBA", (grey, grey, grey, alpha)), (n % 4 * CELL, n // 4 * CELL))
sheet.save(OUT); print("SPRIGS_READY", sheet.size, OUT.stat().st_size)
