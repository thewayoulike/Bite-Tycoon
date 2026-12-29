"""Town-centre and civic buildings: bakery, bank, garage, market, fire station, school, clinic, library,
petrol station and the public buildings along the civic avenue.

Run: blender --background --factory-startup --python-exit-code 3 --python tools/build-town.py
Front is -z, every side and roof is finished. Unity mirrors x, so lettering and layouts read correctly there.
Each model stays inside LIMITS (half width, front, back); CityLookSetup.cs places them without scaling.
"""
from pathlib import Path
source_ = (Path(__file__).resolve().parent / "build-storefronts.py").read_text(encoding="utf-8")
exec(compile(source_.split("\nlooks = [diner()")[0].replace("__file__", repr(str(Path(__file__).resolve()))), "build-storefronts.py", "exec"))
report.clear()
SLATE, CLAY, WHITE, INK = "#56636b", "#b0603f", "#f6f1e4", "#27343a"

def base(k, half, z0, z1, colour="#c9c1b0"):
    k.box((0, .05, (z0 + z1) / 2), (half * 2, .1, z1 - z0), colour)
    for i in range(1, round(half)): k.box((-half + i * 2, .105, (z0 + z1) / 2), (.04, .012, z1 - z0 - .1), mul(rgb(colour), .84))

def walls(k, cx, cz, w, d, h, wall, mat="masonry", y=.1, plinth="#8f877a"):
    s = body(k, cx, cz, w, d, y, h, wall, mat); k.box((cx, y + .3, cz), (w + .16, .6, d + .16), plinth, ground=.8); return s

def panes(s, y, n, w, h, frame, trim=STONE, lit=3, span=.94, **kw):
    for i in range(n): pane(s, (i + .5 - n / 2) * s.w * span / n, y, w, h, frame, (i * 2 + ord(s.which)) % lit == 0, trim=trim, **kw)

def band(k, s, y, h, colour, o=.1, mat="solid", which="FBLR"):
    for q in which: s[q].box(0, y, o, s[q].w + o * 2, h, .24, colour, mat, bottom=True)

def quoins(s, h, colour=STONE, which="FBLR"):
    for q in which:
        for e in (-1, 1):
            for j in range(int(h / .62)): s[q].box(e * (s[q].w / 2 - (.36 if j % 2 else .25)), .55 + j * .62, .05, .72 if j % 2 else .5, .54, .12, colour)

def pitched(k, cx, cz, w, d, y, rise, colour, wall, along="x", over=.3, rows=9, mat="solid"):
    """Gabled roof laid in rows of slates or tiles, with a capped ridge and closed ends."""
    if along == "x": T = lambda a, h, b: (cx + b, h, cz + a); W_, L = d, w
    else: T = lambda a, h, b: (cx + a, h, cz + b); W_, L = w, d
    a, b = W_ / 2 + over, L / 2 + over; low = y - over * rise / (W_ / 2); m = max(4, round(L / 1.1))
    for e in (-1, 1):
        for i in range(rows):
            t0, t1 = i / rows, (i + 1) / rows; a0, a1 = e * a * (1 - t0), e * a * (1 - t1); y0, y1 = low + (y + rise - low) * t0, low + (y + rise - low) * t1
            for j in range(m):
                b0, b1 = -b + 2 * b * j / m, -b + 2 * b * (j + 1) / m
                k.poly([T(a0, y0 + .15, b0), T(a0, y0 + .15, b1), T(a1, y1 + .09, b1), T(a1, y1 + .09, b0)], mul(rgb(colour), k.rnd.uniform(.86, 1.13)), center=(cx, -30, cz))
            k.poly([T(a0, y0 + .15, -b), T(a0, y0 + .15, b), T(a0, y0 + .04, b), T(a0, y0 + .04, -b)], mul(rgb(colour), .55), center=(cx, y0, cz))
        k.poly([T(e * a, low + .05, -b), T(e * a, low + .05, b), T(0, y + rise + .05, b), T(0, y + rise + .05, -b)], "#d9d2c2", center=(cx, 99, cz))
        for q in (-1, 1): k.hull([[T(e * a, low - .06, q * b), T(0, y + rise - .06, q * b), T(0, y + rise + .2, q * b), T(e * a, low + .2, q * b)], [T(e * a, low - .06, q * (b - .1)), T(0, y + rise - .06, q * (b - .1)), T(0, y + rise + .2, q * (b - .1)), T(e * a, low + .2, q * (b - .1))], [T(e * a, low + .2, q * b), T(0, y + rise + .2, q * b), T(0, y + rise + .2, q * (b - .1)), T(e * a, low + .2, q * (b - .1))]], WHITE)
    for q in (-1, 1): k.poly([T(-W_ / 2, y - .02, q * L / 2), T(W_ / 2, y - .02, q * L / 2), T(0, y + rise, q * L / 2)], wall, mat, (cx, y, cz))
    for j in range(m): p = T(0, y + rise + .16, -b + (j + .5) * 2 * b / m); k.box(p, (.32, .16, 2 * b / m - .05) if along == "z" else (2 * b / m - .05, .16, .32), mul(rgb(colour), .8))

def awn(colour, s, *a, **kw):
    """Striped awning in a fixed colour (the storefront ones take the player's paint)."""
    global PAINT
    keep, PAINT = PAINT, colour; stripes(s, *a, **kw); PAINT = keep
    v, f, c, uv = s.k.parts.pop("paint"); V, F, C, U = s.k.parts.setdefault("solid", ([], [], [], [])); n = len(V); V += v; F += [tuple(n + i for i in q) for q in f]; C += c; U += uv

def slats(sd, u, y, w, h, wood="#a9754a"):
    sd.box(u, y, .03, w, h, .06, mul(rgb(wood), .55)); n = round(w / .2)
    for i in range(n): sd.box(u + ((i + .5) / n - .5) * w, y, .1, .12, h, .1, mul(rgb(wood), sd.k.rnd.uniform(.88, 1.15)))

def ball(k, at, r, colour, mat="solid", n=10, squash=1, half=False, stretch=(1, 1)):
    x, y, z = at; rows = n // 2; lo = 0 if half else -math.pi / 2
    P = lambda i, j: (x + math.cos(math.tau * i / n) * math.cos(lo + (math.pi / 2 - lo) * j / rows) * r * stretch[0], y + math.sin(lo + (math.pi / 2 - lo) * j / rows) * r * squash, z + math.sin(math.tau * i / n) * math.cos(lo + (math.pi / 2 - lo) * j / rows) * r * stretch[1])
    for j in range(rows):
        for i in range(n):
            q = [P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1)]; q = q[:3] if j == rows - 1 else q[1:] if j == 0 and not half else q
            k.poly(q, colour, mat, (x, y, z))

def clock(s, u, y, r, o=.06):
    k = s.k; disc = lambda rad, off, c, m="solid": k.poly([s.p(u + math.cos(i * math.tau / 20) * rad, y + math.sin(i * math.tau / 20) * rad, off) for i in range(20)], c, m, s.p(u, y, off - 1))
    disc(r * 1.14, o, "#c9a35c"); disc(r, o + .03, "#fbf4e0", "lit")
    for i in range(12): a = i * math.tau / 12; s.box(u + math.cos(a) * r * .82, y + math.sin(a) * r * .82, o + .045, .08, .08, .02, INK)
    for a, l in ((math.pi * .5, .72), (math.pi * .17, .5)):
        c, n = math.cos(a), math.sin(a); k.poly([s.p(u - n * .04, y + c * .04, o + .07), s.p(u + n * .04, y - c * .04, o + .07), s.p(u + c * r * l + n * .02, y + n * r * l - c * .02, o + .07), s.p(u + c * r * l - n * .02, y + n * r * l + c * .02, o + .07)], INK, center=s.p(u, y, 0))

def sign(s, text, y, size, board, letters="#fff3d6", o=.16, u=0, width=None):
    """Letters on a board with a thin gilt edge."""
    w = width or len(text) * size * .68 + size * .9; s.box(u, y, o, w, size * 1.6, .18, board, bottom=True)
    for e in (-1, 1): s.box(u, y + e * size * .8, o + .02, w + .1, .07, .22, "#c9a35c", bottom=True)
    lettering(s, text, y - size * .02, o + .1, size, letters, u=u)

def flag(k, x, z, h, colour, y=0):
    k.tube((x, y, z), .07, h, "#e6e6e0", 8, .04); ball(k, (x, y + h + .06, z), .11, "#c9a35c", n=8)
    for i in range(5):
        a, b = x + .06 + i * .36, x + .06 + (i + 1) * .36; w = lambda v: math.sin(v * 2.6) * .13
        for e in (-1, 1): k.poly([(a, y + h - 1.25, z + w(a - x)), (b, y + h - 1.25, z + w(b - x)), (b, y + h - .1, z + w(b - x)), (a, y + h - .1, z + w(a - x))], colour if i % 2 else mul(rgb(colour), .88), center=(a, y + h, z - e * 5))

def column(k, x, z, y, h, r=.34, colour=WHITE):
    k.box((x, y + .12, z), (r * 2.9, .24, r * 2.9), colour); k.tube((x, y + .24, z), r * 1.1, h - .6, colour, 14, r * .92); k.tube((x, y + h - .4, z), r * 1.2, .16, colour, 14, r * 1.3); k.box((x, y + h - .12, z), (r * 3, .24, r * 3), colour)

def portico(k, z, w, h, n, depth=1.9, y=.9, rise=1.7, stone=WHITE, roof_="#8f9896"):
    """Columned entrance with steps and a pediment, facing -z from the wall at z."""
    for i in range(4): k.box((0, y * (i + 1) / 8, z - depth / 2 - .2 - (3 - i) * .12), (w + .7 - i * .12, y * (i + 1) / 4, depth + .9 - (0) * i - .0), mul(rgb("#cfc8b8"), .92 + i * .03)) if i == 3 else k.box((0, y * (i + 1) / 8, z - depth - .25 - (3 - i) * .28), (w + .6, y * (i + 1) / 4, .62), mul(rgb("#cfc8b8"), .92 + i * .03))
    for i in range(n): column(k, ((i + .5) / n - .5) * w, z - depth + .35, y, h, .3)
    k.box((0, y + h + .32, z - depth / 2), (w + .3, .66, depth + .3), stone, bottom=True); k.box((0, y + h + .7, z - depth / 2 - .06), (w + .7, .16, depth + .5), mul(rgb(stone), .93), bottom=True)
    a, q0, q1, yy = w / 2 + .3, z - depth - .18, z + .1, y + h + .78
    for e in (-1, 1): k.hull([[(e * a, yy, q0), (0, yy + rise, q0), (0, yy + rise + .2, q0), (e * (a + .1), yy + .16, q0)], [(e * (a + .1), yy + .16, q0), (0, yy + rise + .2, q0), (0, yy + rise + .2, q1), (e * (a + .1), yy + .16, q1)], [(e * a, yy, q0), (e * a, yy, q1), (e * (a + .1), yy + .16, q1), (e * (a + .1), yy + .16, q0)]], roof_)
    k.poly([(-a, yy, q0 + .12), (a, yy, q0 + .12), (0, yy + rise, q0 + .12)], mul(rgb(stone), .9), center=(0, yy, q0 + 4))

def shutter(s, u, w, h, colour, frame, windows=False, y=.1):
    """Sectional door with ribs and, if wanted, a row of glass."""
    s.box(u, y + h / 2, .03, w + .36, h + .2, .12, frame); n = round(h / .42)
    for i in range(n):
        yy = y + (i + .5) * h / n; s.box(u, yy, .1, w, h / n - .05, .06, mul(rgb(colour), 1.05 if i % 2 else .94))
        if windows and i in (n - 3, n - 2):
            for j in range(4): s.pane(u + (j - 1.5) * w / 4.2, yy, .14, w / 4.2 - .16, h / n - .14, "#7fa3ae")

def tree_box(k, x, z, h=1.5): topiary(k, x, z, h, "#5a4636", .1)
def bin_(k, x, z, c="#3f6b4f"): k.box((x, .72, z), (.95, 1.1, .8), c); k.box((x, 1.31, z), (1.05, .1, .9), mul(rgb(c), .7))
def bikes(k, x, z, n=4):
    for i in range(n):
        a = x + i * .62; k.box((a, .5, z), (.05, .8, .05), STEEL); k.box((a, .9, z + .35), (.05, .05, .75), STEEL)
        if i % 3 != 1:
            for e in (-.42, .5):
                for j in range(10): t = j * math.tau / 10; k.box((a + .2, .43 + math.sin(t) * .32, z + e + math.cos(t) * .32), (.04, .1, .1), DARK)
            c = ("#b5423a", "#2f6f8a", "#d9a441")[i % 3]; k.box((a + .2, .72, z + .04), (.05, .06, .8), c); k.box((a + .2, .95, z - .3), (.05, .5, .05), c); k.box((a + .2, 1.02, z + .42), (.18, .06, .24), DARK)

# ---------------------------------------------------------------- town-centre shops (16.4 x 16)
def bakery():
    k = Kit("TownBakery", 51); base(k, 8.2, -8, 7.6); cream, sage = "#efdcb4", "#7f9a83"
    # Left: gabled bakehouse. Right: florist with a glasshouse on its flat roof.
    s = walls(k, -3.3, .4, 9, 12.6, 5.6, cream, "solid"); f = s["F"]; pitched(k, -3.3, .4, 9, 12.6, 5.7, 3.3, CLAY, cream, "z", rows=10); quoins(s, 5.4)
    f.box(0, 2.1, .06, 8.2, 3.7, .12, "#6b4128"); f.pane(-2.3, 2.15, .14, 3, 2.4, WARM, "lit"); f.pane(2.3, 2.15, .14, 3, 2.4, WARM, "lit"); f.pane(0, 1.75, .14, 1.2, 2.9, "#5d7680")
    for u in (-3.85, -.75, .75, 3.85): f.box(u, 2, .16, .16, 3.6, .16, "#8a5634")
    for e in (-1, 1):
        for r in range(2):
            f.box(e * 2.3, 1.15 + r * .75, .24, 2.8, .06, .3, "#a9804f", bottom=True)
            for i in range(6): x, y, z = f.p(e * 2.3 + (i - 2.5) * .44, 1.25 + r * .75, .26); ball(k, (x, y, z), .17, ("#c98a45", "#b8752f", "#d9a35c")[(i + r) % 3], squash=.7, n=8)
    awn("#c25b4a", f, 0, 3.98, 8.4, 1.3, .55); sd = f; pane(sd, -2, 5, 1.1, 1.1, WHITE, True, 2, 2, STONE); pane(sd, 2, 5, 1.1, 1.1, WHITE, False, 2, 2, STONE); pane(sd, 0, 7, 1.2, 1.3, WHITE, True, 2, 2, STONE)
    sign(f, "BAKERY", 4.5, .46, "#6b4128", o=.14)
    for u in (-3, 0, 3): pane(s["L"], u * 1.4, 2.7, 1.6, 1.8, WHITE, u == 0, 2, 3, STONE); s["L"].box(u * 1.4, 1.42, .2, 1.9, .26, .28, "#7a5a40", bottom=True)
    for u in (-3, 0, 3):
        for j in range(4): shrub(k, s["L"].p(u * 1.4 + (j - 1.5) * .45, 1.52, .2), .18, None, 1, ("red", "white", "pink", "yellow")[j])
    chimney(k, -5.6, 7, 3.6, 3.2); chimney(k, -1.2, 7, 3.6, 3.2); b = s["B"]; door(b, -2.6, "#6b4128"); pane(b, 1.8, 2.6, 2, 1.6, WHITE, True, 3, 2, STONE); pane(b, 0, 6.6, 1.2, 1.3, WHITE, False, 2, 2, STONE)
    for z in (-3, 1.2): # roof windows
        for e in (-1, 1): x = -3.3 + e * 2.4; k.hull([[(x - e * .75, 8.15, z - .55), (x - e * .75, 8.15, z + .55), (x + e * .75, 7.05, z + .55), (x + e * .75, 7.05, z - .55)]], "#7fa3ae", "glass")
    g = walls(k, 4.6, .9, 6.9, 11.6, 4.7, sage, "solid"); f = g["F"]; f.box(0, 2.05, .06, 6.3, 3.6, .12, "#33493f")
    for u in (-2.05, 2.05): f.pane(u, 2.2, .14, 1.9, 2.8, "#8fb0a8" if u < 0 else WARM, "glass" if u < 0 else "lit")
    f.pane(0, 1.85, .14, 1.5, 3, "#5d7680"); f.box(0, 4.2, .12, 6.9, .7, .24, "#33493f"); awn("#5d8a6b", f, 0, 3.78, 6.4, 1.2, .5)
    lettering(f, "FLORIST", 4.2, .26, .5, "#fff3d6")
    for i, z in enumerate((-6, -6.65)):   # tiered flower stand on the pavement
        for e in (-1, 1): planter(k, 4.6 + e * 2.05, z, 2.1, .55, .75 - i * .3, "#a9804f", .1, ("pink", "yellow", "white", "red") if e < 0 else ("violet", "white", "red", "pink"))
    for u in (-3, 0, 3): pane(g["R"], u, 2.6, 1.8, 1.7, WHITE, u > 0, 3, 2, STONE)
    door(g["B"], 1.2, "#33493f"); pane(g["B"], -1.6, 2.6, 1.6, 1.4, WHITE, True, 2, 2, STONE); deck(k, 4.6, .9, 7, 11.7, 4.8, sage, STONE, .5)
    gx, gz, gw, gd = 4.7, 2.6, 4.8, 6.4; k.box((gx, 5.25, gz), (gw, .7, gd), STONE)
    for e in (-1, 1):
        k.box((gx + e * gw / 2, 6.3, gz), (.05, 1.5, gd), "#9cc3c4", "glass"); k.box((gx, 6.3, gz + e * gd / 2), (gw, 1.5, .05), "#9cc3c4", "glass"); k.poly([(gx - gw / 2, 7.05, gz + e * gd / 2), (gx + gw / 2, 7.05, gz + e * gd / 2), (gx, 8.3, gz + e * gd / 2)], "#9cc3c4", "glass", (gx, 7, gz)); k.poly([(gx + e * gw / 2, 7.05, gz - gd / 2), (gx + e * gw / 2, 7.05, gz + gd / 2), (gx, 8.3, gz + gd / 2), (gx, 8.3, gz - gd / 2)], "#a9cfd0", "glass", (gx, 0, gz))
        for i in range(6):
            z = gz + (i / 5 - .5) * gd; k.box((gx + e * gw / 2, 6.3, z), (.09, 1.5, .09), WHITE); k.hull([[(gx + e * (gw / 2 + .04), 7.09, z - .04), (gx + e * (gw / 2 + .04), 7.09, z + .04), (gx, 8.37, z + .04), (gx, 8.37, z - .04)]], WHITE)
        for i in range(4): k.box((gx + (i / 3 - .5) * gw, 6.3, gz + e * gd / 2), (.08, 1.5, .08), WHITE)
        k.box((gx + e * gw / 2, 7.05, gz), (.14, .1, gd + .1), WHITE)
    k.box((gx, 8.36, gz), (.16, .12, gd + .16), WHITE); ac(k, 6.5, 4.9, -2.6, 1.5, 1.1, .8, 1)
    tree_box(k, -7.4, -6.7); tree_box(k, .7, -6.7); return k

def bankpost():
    k = Kit("TownBank", 52); base(k, 8.2, -8, 7.6, "#d3ccbd"); stone, brick = "#ddd5c2", "#a65f49"
    s = walls(k, -2.2, 1.1, 11.3, 12.4, 7.6, stone, "solid", plinth="#b3ab9a"); f = s["F"]; quoins(s, 7.4, WHITE)
    for q in "BLR":
        for y, h in ((2.9, 2.6), (6, 1.5)): panes(s[q], y, 4, 1.35, h, INK, WHITE, 4)
    for u in (-3.9, 3.9): pane(f, u, 3.1, 1.5, 3, INK, u < 0, 2, 4, WHITE); pane(f, u, 6.4, 1.5, 1.2, INK, u > 0, 2, 1, WHITE)
    f.box(0, 2.5, .08, 2.6, 3.6, .2, WHITE); f.box(0, 2.4, .16, 2, 3.2, .12, "#4b3a2c"); 
    for e in (-1, 1): f.box(e * .16, 2.3, .25, .06, .9, .06, BRASS)
    band(k, s, 7.5, .5, WHITE, .22); band(k, s, 4.75, .22, WHITE, .1, which="BLR")
    k2 = Kit("x"); portico(k2, -5.1, 6.6, 5.3, 4, 1.6, .8, 1.5); k2.box((0, 6.42, -6.87), (6.6, .5, .06), WHITE); lettering(Side(k2, 0, -6.87, 6.6, .06, "F"), "CITY BANK", 6.4, .04, .5, "#7a5a28"); place(k, k2, -2.2, 0)
    tiles(k, -2.2, 1.1, 11.3, 12.2, 7.85, 2.6, "#6f9488", .15, 1.8)
    # Clock cupola.
    k.box((-2.2, 10.5, 1.1), (3, 1.4, 3), WHITE); k.box((-2.2, 11.3, 1.1), (3.4, .2, 3.4), WHITE, bottom=True); c = walls(k, -2.2, 1.1, 2.5, 2.5, 2.3, stone, "solid", 11.3, WHITE)
    for q in "FBLR": clock(c[q], 0, 12.7, .82)
    k.box((-2.2, 13.7, 1.1), (3, .22, 3), WHITE, bottom=True); k.tube((-2.2, 13.8, 1.1), 1.45, .9, "#6f9488", 12, 1.1); ball(k, (-2.2, 14.6, 1.1), 1.12, "#6f9488", n=12, half=True); k.tube((-2.2, 15.6, 1.1), .1, 1.2, BRASS, 6, .02)
    # Post office wing in red brick.
    p = walls(k, 5.65, 1.9, 4.6, 10.6, 4.9, brick); pf = p["F"]; pf.box(0, 2.1, .06, 4, 3.7, .12, "#8e2f35"); pf.pane(-1, 2.25, .14, 1.7, 2.7, WARM, "lit"); pf.pane(1, 1.9, .14, 1.3, 3.2, "#5d7680"); sign(pf, "POST OFFICE", 4.4, .46, "#a8322f", o=.14, width=4.4)
    for u in (-3, 0, 3): pane(p["R"], u, 2.7, 1.5, 1.9, WHITE, u == 0, 2, 3, STONE)
    shutter(p["B"], 0, 2.6, 2.8, "#8e2f35", INK); deck(k, 5.65, 1.9, 4.7, 10.7, 5, brick, STONE, .6, mat="masonry"); ac(k, 5.8, 5.1, 5, 1.6, 1.2, .9, 1); skylight(k, 5.6, 5.1, .6, 1.5, 2.6, True)
    k.tube((4.2, .1, -5), .34, 1.35, "#c23a32", 14); k.tube((4.2, 1.45, -5), .4, .12, "#c23a32", 14); ball(k, (4.2, 1.55, -5), .33, "#c23a32", squash=.5, half=True); k.box((4.2, 1.2, -5.33), (.36, .07, .06), INK)
    for x in (-7.4, 2.7, 7.4): tree_box(k, x, -5.4, 1.6)
    return k

def open_bay(k, cx, cz, w, d, h, x, wide, high, deep, wall, mat="masonry", lining="#d8d6cc", skirt="#b5423a"):
    """A building with a real room behind one open door in its front: solid blocks round it, then floor, lining, lights and back wall."""
    f, l, r, back = cz - d / 2, cx - w / 2, cx + w / 2, cz - d / 2 + deep; a, b = x - wide / 2, x + wide / 2
    for x0, x1, z0, z1 in ((l, a, f, back), (b, r, f, back), (l, r, back, cz + d / 2)): walls(k, (x0 + x1) / 2, (z0 + z1) / 2, x1 - x0, z1 - z0, h, wall, mat)
    m = f + deep / 2; k.box((x, (high + .1 + h + .1) / 2, m), (wide, h - high, deep), wall, mat, bottom=True); k.box((x, .125, m), (wide, .03, deep), "#7d7c77"); k.box((x, high + .05, m), (wide, .1, deep - .1), lining, bottom=True)
    for e in (-1, 1):
        k.box((x + e * (wide / 2 - .03), high / 2, m), (.06, high, deep - .1), lining); k.box((x + e * (wide / 2 - .07), .75, m), (.04, 1.2, deep - .1), skirt); k.box((x + e * (wide / 2 - .2), .145, m), (.1, .012, deep - .1), "#e3bd4a")
        n = int(deep / 2.4); [k.box((x + e * .75, high - .03, f + (i + .5) * deep / n), (.22, .07, 1.5), WARM, "lit", bottom=True) for i in range(n)]
    k.box((x, high / 2, back - .05), (wide - .1, high, .06), "#c9c6bb"); return {q: Side(k, cx, cz, w, d, q) for q in "FBLR"}

def garage():
    k = Kit("TownGarage", 53); base(k, 8.2, -8, 7.6, "#a3a39d"); wall, red = "#e6e2d6", "#b5423a"
    s = open_bay(k, 1.6, 1.5, 12.8, 12, 5.6, 1.6, 3.4, 4, 7.2, wall, "solid", skirt=red); f = s["F"]
    for i, u in enumerate((-4.2, 0, 4.2)):
        if i == 1:   # one bay stands open with a car up on the lift
            # The car itself is the hatchback of props_kit.py, set on these arms by CityDistricts.Town.
            for e in (-1, 1): f.box(u + e * 1.78, 2.1, .03, .16, 4, .14, INK)
            x = 1.6 + u; z = -2.1
            for e in (-1, 1):
                k.box((x + e * 1.42, 1.75, z), (.2, 3.3, .34), "#d9a441"); k.box((x + e * 1.42, .17, z), (.36, .06, .6), "#3b4144"); k.box((x + e * 1.27, 1.2, z), (.14, .3, .3), "#3b4144")
                for t in (-1, 1): k.hull([[(x + e * 1.25, y, z + t * .06), (x + e * 1.25, y, z + t * .2), (x + e * .55, y, z + t * .98), (x + e * .55, y, z + t * .82)][::o] for y, o in ((1.24, 1), (1.14, -1))] + [[(x + e * 1.25, 1.14, z + t * q), (x + e * .55, 1.14, z + t * w_), (x + e * .55, 1.24, z + t * w_), (x + e * 1.25, 1.24, z + t * q)] for q, w_ in ((.06, .82), (.2, .98))], "#d9a441"); k.box((x + e * .6, 1.3, z + t * .9), (.16, .12, .16), "#2b2f30")
            k.box((x - .95, .62, 2.35), (1.2, 1, .5), red); [k.box((x - .95, .32 + q * .24, 2.08), (1.1, .03, .03), STEEL) for q in range(4)]; k.box((x + .8, 1.9, 2.55), (1.5, 1.2, .06), "#59646a"); [k.box((x + .25 + q * .28, 1.9 + (q % 2) * .2, 2.5), (.07, .5, .04), STEEL) for q in range(5)]; k.box((x + .8, 1, 2.3), (1.5, .1, .6), "#8a6a48"); [k.box((x + .8 + e * .68, .55, 2.3), (.08, .86, .5), "#59646a") for e in (-1, 1)]
        else: shutter(f, u, 3.4, 3.8, red, INK, True)
        f.box(u, 4.35, .2, 3.9, .14, .5, INK, bottom=True)
    band(k, s, 5.35, .5, red, .1); band(k, s, 5.05, .1, WHITE, .12)
    for q in "LR": panes(s[q], 3.2, 4, 1.9, 1.5, INK, None, 3, cols=3, rows=2, curtain=False)
    b = s["B"]; panes(b, 3.4, 5, 1.7, 1.2, INK, None, 4, cols=3, curtain=False); door(b, 0, INK)
    sign(f, "CITY GARAGE", 5.2, .56, INK, o=.24)
    # Saw-tooth workshop roof.
    y = 5.7
    for j in range(4):
        z0 = -4.4 + j * 2.95; z1 = z0 + 2.9; a = 6.4; P = lambda e, yy, z: (1.6 + e * a, yy, z)
        k.hull([[P(-1, y, z0), P(1, y, z0), P(1, y + 1.7, z0 + .3), P(-1, y + 1.7, z0 + .3)], [P(-1, y + 1.7, z0 + .3), P(1, y + 1.7, z0 + .3), P(1, y, z1), P(-1, y, z1)], [P(-1, y, z0), P(-1, y + 1.7, z0 + .3), P(-1, y, z1)], [P(1, y, z0), P(1, y + 1.7, z0 + .3), P(1, y, z1)]], "#c5cac8")
        for i in range(8): u = 1.6 - a + (i + .5) * a / 4; q = a / 8 - .07; k.poly([(u - q, y + .22, z0 - .01), (u + q, y + .22, z0 - .01), (u + q, y + 1.55, z0 + .24), (u - q, y + 1.55, z0 + .24)], WARM if (i + j) % 4 == 0 else "#7fa3ae", "lit" if (i + j) % 4 == 0 else "glass", (u, y, z0 + 4))
        for i in range(12): u = 1.6 - a + (i + .5) * a / 6; k.hull([[(u - .03, y + 1.74, z0 + .32), (u + .03, y + 1.74, z0 + .32), (u + .03, y + .04, z1), (u - .03, y + .04, z1)]], "#9aa2a3")
    # Glass office and cycle shop in the corner.
    o = walls(k, -6.4, -.5, 3.4, 11, 4.4, INK, "solid"); 
    for q in "FL": n = 2 if q == "F" else 6; [o[q].pane((i + .5 - n / 2) * o[q].w * .96 / n, 2.35, .05, o[q].w * .96 / n - .12, 3.2, WARM if i % 3 == 0 else "#7197a2", "lit" if i % 3 == 0 else "glass") for i in range(n)]
    deck(k, -6.4, -.5, 3.5, 11.1, 4.5, INK, red, .4); sign(o["F"], "CYCLES", 4.2, .5, red, o=.14, width=3.3)
    tower_ = lambda x, z, n: [k.tube((x, .1 + i * .26, z), .42, .24, "#2b2d2e", 12) for i in range(n)]
    tower_(7.5, -5.5, 5); tower_(6.6, -5.7, 3); tower_(7.5, -6.6, 2); bikes(k, -7.7, -7.1, 4)
    k.box((-3, .9, -6.7), (.5, 1.6, .35), WHITE); k.box((-3, 1.3, -6.9), (.36, .4, .04), "#5fd0a0", "lit"); k.box((-3, 1.8, -6.7), (.6, .12, .45), "#2f8f6a"); bin_(k, -7.4, 5.9); return k

def grocer():
    k = Kit("TownGrocer", 54); base(k, 8.2, -8, 7.6, "#cfc9bb"); cedar, wall = "#a9754a", "#efe9dc"
    s = walls(k, 0, 1.6, 15.4, 11.6, 5, wall, "solid"); f = s["F"]; n = 7
    for i in range(n):
        u = (i - 3) * 2.12; lit = i % 2 == 0
        if i == 3: f.pane(u, 1.9, .1, 1.9, 3.5, "#5d7680"); f.box(u, 1.9, .12, .06, 3.5, .08, INK)
        else: f.pane(u, 2.2, .1, 1.94, 2.9, WARM if lit else "#7197a2", "lit" if lit else "glass"); f.box(u, .6, .1, 2, .5, .14, cedar)
    for i in range(n + 1): f.box((i - 3.5) * 2.12, 2, .14, .14, 3.9, .22, INK)
    f.box(0, 4.45, .1, 15.4, 1.1, .2, "#2f6b4a")
    # Folded timber canopy on branching posts.
    for i in range(6):
        x0, x1, m = -7.8 + i * 2.6, -7.8 + (i + 1) * 2.6, -7.8 + (i + .5) * 2.6
        for (a, ya), (b, yb) in (((x0, 5.35), (m, 6.15)), ((m, 6.15), (x1, 5.35))):
            for o, c in ((0, cedar), (.16, "#6f9150")): k.poly([(a, ya + o, -7.7), (b, yb + o, -7.7), (b, yb + o, 7.3), (a, ya + o, 7.3)], c, "leaf" if o else "solid", center=(a, ya + (9 if not o else -9), 0))
            for z in (-7.7, 7.3): k.poly([(a, ya, z), (b, yb, z), (b, yb + .16, z), (a, ya + .16, z)], WHITE, center=(a, ya, 0))
        for z in range(9): shrub(k, (m + k.rnd.uniform(-.9, .9), 5.8, -6.6 + z * 1.6), k.rnd.uniform(.24, .4), None, 1, (None, "yellow", None, None, "white", None, "violet", None, None)[(z + i) % 9])
    for x in (-6.5, -2.2, 2.2, 6.5):
        k.box((x, 1.7, -7.1), (.2, 3.3, .2), cedar)
        for e in (-1, 1): k.hull([[(x - .08, 3.2, -7.18), (x + .08, 3.2, -7.18), (x + e * 1.25 + .08, 5.5, -7.18), (x + e * 1.25 - .08, 5.5, -7.18)], [(x - .08, 3.2, -7.02), (x + .08, 3.2, -7.02), (x + e * 1.25 + .08, 5.5, -7.02), (x + e * 1.25 - .08, 5.5, -7.02)]], cedar)
    for q in "LR":
        for i in range(4): slats(s[q], (i - 1.5) * 2.9, 2.7, 1.3, 4.2) if i % 2 == 0 else pane(s[q], (i - 1.5) * 2.9, 2.8, 2.6, 2.2, INK, i == 1, 3)
    b = s["B"]; shutter(b, -3.4, 3, 3, "#aab2b2", INK); door(b, .6, INK); pane(b, 4.4, 3, 3, 1.4, INK, True, 3); bin_(k, 6.6, 7.1 - .1); bin_(k, 5.4, 7.1 - .1, "#3a4a58")
    crates(k, -4.6, -5.2); crates(k, 4.6, -5.2); planter(k, -7.1, -7, 1.6, .55, .5, y=.1); planter(k, 7.1, -7, 1.6, .55, .5, y=.1); return k

# ---------------------------------------------------------------- civic services
def firestation():
    k = Kit("TownFire", 55); base(k, 8.6, -8.2, 8.2, "#aaa79f"); brick, red = "#a5543f", "#c0332c"
    # The middle bay is a real room, open to the street; the engine in it is the vehicle from props_kit.py, parked by CityDistricts.Town.
    s = open_bay(k, -1.6, 1.3, 13, 12.6, 6.6, -1.6, 3.4, 4.5, 10.2, brick, skirt=red); f = s["F"]
    for i in range(5): x = -1.6 + (i - 2) * .62; k.box((x, 1.3, 5.02), (.54, 2, .2), "#59646a"); k.box((x, 1.75, 4.88), (.34, .8, .14), "#d9a441" if i % 2 else "#2f3a3d"); k.box((x, 2.5, 4.9), (.3, .24, .28), "#e3bd4a")   # lockers, coats and helmets
    for i, u in enumerate((-4.2, 0, 4.2)):
        if i == 1:
            for e in (-1, 1): f.box(u + e * 1.83, 2.35, -.02, .26, 4.6, .2, WHITE)
            f.box(u, 4.5, -.02, 3.9, .3, .2, WHITE, bottom=True)
            for y in range(3): f.box(u, 4.22 - y * .12, -.2 - y * .05, 3.36, .1, .06, red, bottom=True)   # the door, rolled up
        else: f.box(u, 2.35, -.02, 3.9, 4.6, .2, WHITE); shutter(f, u, 3.4, 4.2, red, INK, True)
        f.box(u, 4.85, .2, 4, .3, .36, WHITE, bottom=True); f.box(u, 5, .3, .4, .5, .3, WHITE)
        k.box((-1.6 + u, .115, -6.6), (3.4, .012, 3), "#8b8984"); [k.box((-1.6 + u + e * 1.8, .12, -6.6), (.1, .014, 3), "#e3bd4a") for e in (-1, 1)]
    sign(f, "FIRE & RESCUE", 5.85, .78, red); band(k, s, 6.65, .3, WHITE, .16)
    for q in "LR": panes(s[q], 2.6, 4, 1.4, 1.9, WHITE, STONE, 3, rows=2); panes(s[q], 5.3, 4, 1.4, 1.2, WHITE, STONE, 4)
    b = s["B"]; rear(b, 13, INK); panes(b, 5.2, 5, 1.4, 1.3, WHITE, STONE, 3); deck(k, -1.6, 1.3, 13.1, 12.7, 6.75, brick, WHITE, .7, mat="masonry"); solar(k, -3.6, -1.6, 6.9, 4, 2); ac(k, -4.6, 6.85, 5.2); skylight(k, 1.6, 6.85, 4.6, 2, 2.6, True)
    # Hose and training tower.
    t = walls(k, 6.4, 3.4, 3.8, 3.8, 12.6, brick)
    for q in "FBLR":
        for y in (3, 6.4, 9.6): pane(t[q], 0, y, 1.1, 1.6, WHITE, (y > 9) == (q in "FL"), 2, 2, STONE)
        t[q].box(0, 11.8, .06, 2.6, 1.1, .1, INK); [t[q].box((i - 2) * .5, 11.8, .14, .1, 1.1, .08, WHITE) for i in range(5)]
    band(k, t, 12.7, .4, WHITE, .2); tiles(k, 6.4, 3.4, 3.8, 3.8, 12.95, 1.9, SLATE, .3); flag(k, 6.4, 3.4, 3, red, 14.6)
    a = walls(k, 6.6, -1.6, 3.4, 6.2, 3.9, WHITE, "solid"); pane(a["F"], .6, 2.2, 1.4, 1.7, INK, True, 2); a["F"].box(-.9, 1.6, .08, 1, 2.6, .14, red); pane(a["R"], 0, 2.3, 3.6, 1.6, INK, False, 4); deck(k, 6.6, -1.6, 3.5, 6.3, 4, WHITE, red, .4)
    planter(k, 7, -5.6, 2.2, .6, .5, "#8e2f35", .1, ("white", "red")); tree_box(k, -7.9, 6.9 - .2); return k

def school(name="TownSchool", title="CEDAR PRIMARY SCHOOL", brick="#b8674c", slate=SLATE, seed=56):
    k = Kit(name, seed); base(k, 8.6, -8.2, 8.2, "#b9b4a6"); 
    s = walls(k, 0, 2.6, 16.2, 7.2, 6.6, brick); 
    for q in "FB":
        for y in (2.2, 5): panes(s[q], y, 7, 1.35, 1.7, WHITE, STONE, 4, rows=2)
    for q in "LR":
        for y in (2.2, 5): panes(s[q], y, 3, 1.35, 1.7, WHITE, STONE, 3, rows=2)
    band(k, s, 3.6, .2, STONE); band(k, s, 6.6, .3, WHITE, .14); pitched(k, 0, 2.6, 16.2, 7.2, 6.75, 2.7, slate, brick, "x", mat="masonry")
    c = walls(k, 0, .2, 5, 5.4, 7.6, brick); f = c["F"]; quoins(c, 7.4, which="F"); f.box(0, 1.8, .08, 2.8, 3.2, .16, WHITE); f.pane(0, 1.6, .18, 2.2, 2.8, "#2f6f8a"); f.box(0, 1.6, .2, .08, 2.8, .06, WHITE); f.box(0, 3.55, .7, 3.4, .2, 1.4, "#2f6f8a", bottom=True); clock(f, 0, 7, .62, .1)
    for e in (-1, 1): k.box((e * 1.5, 1.8, -3.75), (.14, 3.4, .14), WHITE)
    pitched(k, 0, .2, 5, 5.4, 7.7, 1.9, slate, brick, "z", mat="masonry"); sign(f, title, 4.55, .42 if len(title) > 14 else .55, "#24507a", width=min(9, len(title) * .3 + .8) if len(title) > 14 else None)
    k.box((0, 10.1, 2.6), (1.9, 1.2, 1.9), WHITE)   # bell turret
    for a in (-1, 1):
        for b in (-1, 1): k.box((a * .7, 11.3, 2.6 + b * .7), (.2, 1.4, .2), WHITE)
    k.tube((0, 11.2, 2.6), .42, .55, BRASS, 12, .18); tiles(k, 0, 2.6, 1.7, 1.7, 12, 1.5, "#6f9488", .2)
    for x in (-6.4, 6.4): chimney(k, x, 8.2, 4, 1.9, brick)
    # Playground: painted games, climbing frame, slide and a low fence.
    k.box((-5.6, .11, -5), (5.4, .02, 5), "#5f8f8a"); k.box((5.6, .11, -5), (5.4, .02, 5), "#c98a5a")
    for i in range(7): k.box((-7.4 + i * .6, .125, -6.6 + (i % 2) * .3), (.5, .012, .5), ("#e9c24a", "#e8e2d4")[i % 2])
    for a in (0, 1):
        for b in (0, 1): k.box((-6.8 + a * 2.2, 1, -4.8 + b * 1.5), (.1, 1.9, .1), "#c23a32")
    k.box((-5.7, 1.2, -4.05), (2.3, .1, 1.6), "#e9c24a", bottom=True); [k.box((-5.7, 1.95, z), (2.3, .08, .08), "#2f6f8a") for z in (-4.8, -3.3)]; k.hull([[(-4.6, 1.25, -4.5), (-4.6, 1.25, -3.6), (-3, .2, -3.6), (-3, .2, -4.5)], [(-4.6, 1.15, -4.5), (-4.6, 1.15, -3.6), (-3, .1, -3.6), (-3, .1, -4.5)]], "#2f8f6a")
    k.box((5.6, 1.7, -6.8), (.12, 3.2, .12), STEEL); k.box((5.6, 3.1, -6.6), (1.5, 1, .08), WHITE); k.box((5.6, 2.8, -6.5), (.5, .06, .4), "#d9632f")
    for i in range(35):
        x = -8.4 + i * .494
        if abs(x) > 1.6: k.box((x, .65, -8), (.07, 1.05, .07), INK)
    for e in (-1, 1): k.box((e * 5, 1.05, -8), (6.8, .07, .07), INK); k.box((e * 1.6, .85, -8), (.36, 1.5, .36), brick, "masonry")
    flag(k, 6.6, -1.9, 6.5, "#24507a"); return k

def clinic(name="TownClinic", title="PARKSIDE HEALTH CENTRE", tint="#2f8f9a", seed=57):   # shallow plot: 17 x 8.2
    k = Kit(name, seed); base(k, 8.5, -4.1, 4.1, "#c5c8c2"); wall = "#f2f1ea"
    s = walls(k, 1.2, .7, 13.8, 6, 6.4, wall, "solid"); f = s["F"]
    for q in "FB":
        for y in (2, 5): sd = s[q]; sd.box(0, y, .04, sd.w - .5, 1.9, .1, tint); [sd.pane((i - 4) * 1.45, y, .1, 1.3, 1.6, WARM if (i + int(y)) % 4 == 0 else "#7fa9b4", "lit" if (i + int(y)) % 4 == 0 else "glass") for i in range(9)]
    for y in (2, 5): pane(s["R"], 0, y, 3.4, 1.6, tint, y > 3, 4)
    band(k, s, 3.5, .3, tint, .08); deck(k, 1.2, .7, 13.9, 6.1, 6.5, wall, tint, .6); solar(k, 3.4, .4, 6.6, 4, 2); ac(k, -2.6, 6.6, 2.2)
    for i in range(9): shrub(k, (-4.6 + i * .5, 6.65, -1.5), .3, None, 1, (None, "white", None, "pink")[i % 4])
    # Rounded glass entrance drum.
    k.tube((-5.9, .1, -.3), 2.4, 7.4, "#a8c6cc", 24, mat="glass"); [k.tube((-5.9, y, -.3), 2.48, .22, WHITE, 24) for y in (.1, 3.5, 7.4)]; k.tube((-5.9, 7.6, -.3), 2.6, .24, tint, 24)
    for i in range(12): a = i * math.tau / 12; k.box((-5.9 + math.cos(a) * 2.42, 3.8, -.3 + math.sin(a) * 2.42), (.1, 7.3, .1), WHITE)
    for u, w, h in ((0, 1.9, .62), (0, .62, 1.9)): k.box((-5.9, 9, -.6), (w, h, .3), "#d43c3c", "lit")
    k.box((-5.9, 7.9, -.6), (.2, .5, .2), STEEL); k.box((-5.9, 2.9, -3.1), (3.4, .18, 1.8), WHITE, bottom=True); [k.box((-5.9 + e * 1.5, 1.5, -3.8), (.1, 2.7, .1), STEEL) for e in (-1, 1)]
    sign(f, title, 3.55, .5, tint, u=.4 if len(title) > 14 else 0, width=len(title) * .37 + .8); 
    for x in (0, 3, 6): planter(k, x, -3.4, 2, .6, .5, "#e6e3da", .1, ("white", "violet"))
    door(s["B"], -4.6, tint); return k

def library():
    k = Kit("TownLibrary", 58); base(k, 8.5, -4.1, 4.1, "#cfc8b8"); brick = "#b06a4e"
    s = walls(k, 0, 1.2, 16, 5.2, 5.6, brick); f = s["F"]; quoins(s, 5.4)
    def arch(sd, u, w, h, lit):
        y0 = 1.1; r = w / 2; col, mat = (WARM, "lit") if lit else ("#6d93a0", "glass"); pts = [(u - r, y0), (u + r, y0)] + [(u + math.cos(a * math.pi / 10) * r, y0 + h + math.sin(a * math.pi / 10) * r) for a in range(11)]
        g = 1.16; big = [(u + (a - u) * g, y0 + (b - y0) * 1.06 - (.12 if b == y0 else 0)) for a, b in pts]; sd.k.poly([sd.p(a, b, .06) for a, b in big], STONE, center=sd.p(u, 2, -2)); sd.k.poly([sd.p(a, b, .1) for a, b in pts], col, mat, sd.p(u, 2, -2))
        for i in (-.33, .33): sd.box(u + i * w / 1.2, y0 + h / 2 + .2, .12, .07, h + .3, .04, WHITE)
        for i in (.35, .75): sd.box(u, y0 + h * i, .12, w, .06, .04, WHITE)
    for q in "FB":
        for i, u in enumerate((-6.4, -3.9, 3.9, 6.4) if q == "F" else (-6.2, -3.1, 0, 3.1, 6.2)): arch(s[q], u, 1.7, 2.3, i % 2 == 0)
    for q in "LR": arch(s[q], -1.3, 1.5, 2.3, q == "L"); arch(s[q], 1.3, 1.5, 2.3, q == "R")
    band(k, s, 5.6, .36, STONE, .2); tiles(k, 0, 1.2, 16, 5.1, 5.85, 2.2, "#6f9488", .15, 0)
    portico(k, -1.4, 4.6, 3.9, 4, 1.35, .7, 1.1); f.pane(0, 2.3, .08, 1.7, 3, "#4b3a2c", "solid")
    k.box((0, 5.02, -2.92), (4.8, .5, .06), STONE); lettering(Side(k, 0, -2.92, 5, .06, "F"), "PUBLIC LIBRARY", 5.02, .02, .42, "#7a5a28")
    k.box((0, 8.2, 1.2), (4.4, 1.4, 2.6), WHITE); g = {q: Side(k, 0, 1.2, 4.4, 2.6, q) for q in "FBLR"}   # reading-room lantern
    for q in "FBLR": n = 5 if q in "FB" else 3; [g[q].pane((i + .5 - n / 2) * g[q].w / n, 8.25, .03, g[q].w / n - .12, 1, WARM, "lit") for i in range(n)]
    k.box((0, 8.98, 1.2), (4.9, .18, 3.1), "#6f9488", bottom=True); tiles(k, 0, 1.2, 4.4, 2.6, 9.1, .9, "#6f9488", .1, 0)
    for x in (-7.4, -5.1, 5.1, 7.4): planter(k, x, -3.2, 1.7, .6, .5, "#8f877a", .1)
    for e in (-1, 1): tree_box(k, e * 3.1, -3.5, 1.4)
    return k

# ---------------------------------------------------------------- public buildings on the civic avenue (17 x 16)
def townhall():
    k = Kit("CivicHall", 61); base(k, 8.6, -8.2, 8.2, "#d3ccbd"); stone = "#e3d9c1"
    s = walls(k, 0, 1.6, 16.5, 11, 7.8, stone, "solid", plinth="#b3ab9a"); f = s["F"]; quoins(s, 7.6, WHITE)
    for q in "FBLR":
        for y, h in ((2.5, 2.2), (5.8, 1.8)):
            n = 6 if q in "FB" else 4
            for i in range(n):
                u = (i + .5 - n / 2) * s[q].w * .93 / n
                if q == "F" and abs(u) < 3: continue
                pane(s[q], u, y, 1.3, h, INK, (i + int(y)) % 3 == 0, 2, 3, WHITE)
    f.pane(0, 2.6, .1, 2, 3.4, "#4b3a2c", "solid"); band(k, s, 4.3, .22, WHITE); band(k, s, 7.8, .5, WHITE, .25); portico(k, -3.9, 7, 5.4, 6, 1.9, .9, 1.7)
    tiles(k, 0, 1.6, 16.6, 10.8, 8.15, 2.7, SLATE, .15, 0)
    t = walls(k, 0, 1.6, 4, 4, 7, stone, "solid", 9.4, WHITE)
    for q in "FBLR": clock(t[q], 0, 14, 1.2); pane(t[q], 0, 11.3, 1.2, 1.8, INK, True, 2, 3, WHITE)
    band(k, t, 16.3, .4, WHITE, .3)
    for a in (-1, 1):
        for b in (-1, 1): k.tube((a * 1.8, 16.5, 1.6 + b * 1.8), .2, .8, WHITE, 8, .05)
    for i in range(8): a = i * math.tau / 8; k.tube((math.cos(a) * 1.35, 16.5, 1.6 + math.sin(a) * 1.35), .15, 1.7, WHITE, 8)
    k.tube((0, 18.2, 1.6), 1.7, .25, WHITE, 16); ball(k, (0, 18.4, 1.6), 1.55, "#6f9488", n=16, half=True, squash=1.2); k.tube((0, 20.2, 1.6), .12, 1.8, BRASS, 6, .02)
    k.box((0, 7.03, -6.02), (7, .5, .06), WHITE); lettering(Side(k, 0, -6.02, 7, .06, "F"), "TOWN HALL", 7.0, .05, .56, "#7a5a28")
    for x in (-6.6, 6.6): flag(k, x, -6, 8, "#24507a" if x < 0 else "#8e2f35"); planter(k, x * .75, -5.6, 2.6, .7, .55, "#b3ab9a", .1)
    for x in (-3.9, 3.9): chimney(k, x * 1.5, 9.2, 4, 2.2, stone)
    return k

def leisure():
    k = Kit("CivicLeisure", 62); base(k, 8.6, -8.2, 8.2, "#c5c8c2"); blue = "#2f6f9a"; wall = "#eef0ec"
    s = walls(k, 0, 1.2, 16.4, 13, 4.4, wall, "solid"); n = 16   # great curved roof over pool and courts
    pts = [(math.cos(math.pi * (1 - i / n)) * 8.6, 4.4 + math.sin(math.pi * i / n) * 4.6) for i in range(n + 1)]
    for i in range(n):
        (x0, y0), (x1, y1) = pts[i], pts[i + 1]; glassy = i in (6, 9)
        k.poly([(x0, y0, -5.9), (x1, y1, -5.9), (x1, y1, 8), (x0, y0, 8)], "#8fc0cf" if glassy else ("#dfe5e4" if i % 2 else "#cdd6d6"), "glass" if glassy else "solid", (0, -20, 0)); k.poly([(x0, y0 - .2, -5.9), (x1, y1 - .2, -5.9), (x1, y1, -5.9), (x0, y0, -5.9)], blue, center=(0, 4, 0)); k.poly([(x0, y0 - .2, 8), (x1, y1 - .2, 8), (x1, y1, 8), (x0, y0, 8)], blue, center=(0, 4, 0))
        for z, q in ((-5.35, -1), (7.72, 1)): a, b = (x0 * .95, 4.4 + (y0 - 4.4) * .95), (x1 * .95, 4.4 + (y1 - 4.4) * .95); k.poly([(a[0], 4.4, z), (b[0], 4.4, z), (b[0], b[1], z), (a[0], a[1], z)], (WARM if i % 5 == 2 else "#7fa9b4") if 1 < i < n - 2 else wall, ("lit" if i % 5 == 2 else "glass") if 1 < i < n - 2 else "solid", (0, 4, 1)); k.box((a[0], (4.4 + a[1]) / 2, z + q * .06), (.12, a[1] - 4.4, .12), WHITE)
        if i % 3 == 0: [k.box((x0, y0 + .03, z), (.1, .1, .1), WHITE) for z in (-4, 0, 4)]
    f = s["F"]; [f.pane((i - 3.5) * 2, 2.2, .06, 1.84, 3.3, WARM if i % 3 == 0 else "#7fa9b4", "lit" if i % 3 == 0 else "glass") for i in range(8)]; [f.box((i - 4) * 2, 2.2, .1, .14, 3.6, .16, WHITE) for i in range(9)]
    f.box(0, 3.9, 1, 7, .24, 2.2, blue, bottom=True); [f.box(e * 3.2, 1.9, 1.9, .16, 3.8, .16, WHITE) for e in (-1, 1)]; sign(f, "LEISURE CENTRE", 4.55, .62, blue, o=1.1)
    for q in "LR":
        panes(s[q], 2.4, 5, 2, 2, blue, None, 3, cols=2); [s[q].box((i - 2.5) * 2.5, 2.2, .1, .3, 4.4, .22, WHITE) for i in range(6)]
    b = s["B"]; rear(b, 16, blue); bikes(k, -8, -7.4, 6); planter(k, 6.6, -6.9, 2.6, .7, .5, "#e6e3da", .1); return k

def museum():
    k = Kit("CivicMuseum", 63); base(k, 8.6, -8.2, 8.2, "#d9d3c5"); stone = "#e8dfcb"
    s = walls(k, 0, 1.8, 16.6, 11.6, 6.8, stone, "solid", plinth="#c2baa8"); f = s["F"]
    for q in "FBLR":
        n = 8 if q in "FB" else 6
        for i in range(n + 1): s[q].box((i - n / 2) * s[q].w * .985 / n, 3.6, .12, .5, 6, .3, WHITE)
        for i in range(n):
            u = (i + .5 - n / 2) * s[q].w * .985 / n
            if q == "F" and abs(u) < 2.4: continue
            s[q].box(u, 3.4, .06, 1.2, 3.6, .08, "#b98a3f" if i % 2 else "#7a3b34"); s[q].box(u, 3.4, .11, .9, 3.2, .04, "#efe2c6" if i % 2 else "#c9a35c")
    f.pane(0, 2.5, .1, 3.2, 3.6, "#4b3a2c", "solid"); band(k, s, 6.9, .6, WHITE, .2); portico(k, -4, 5.6, 4.7, 4, 1.7, .9, 1.4); deck(k, 0, 1.8, 16.7, 11.7, 7.1, stone, WHITE, .7)
    for a, r, h in ((0, 3.4, 4.2),):   # glass pyramid over the main hall
        y = 7.3; k.box((0, y, 1.8), (2 * r + .5, .4, 2 * r + .5), WHITE)
        for i in range(4):
            q = [(-r, -r), (r, -r), (r, r), (-r, r)]; (x0, z0), (x1, z1) = q[i], q[(i + 1) % 4]
            for j in range(5):
                t0, t1 = j / 5, (j + 1) / 5; L = lambda x, z, t: (x * (1 - t), y + .2 + h * t, 1.8 + z * (1 - t)); k.poly([L(x0, z0, t0), L(x1, z1, t0), L(x1, z1, t1), L(x0, z0, t1)] if j < 4 else [L(x0, z0, t0), L(x1, z1, t0), (0, y + .2 + h, 1.8)], WARM if (i + j) % 4 == 1 else "#8fc0cf", "lit" if (i + j) % 4 == 1 else "glass", (0, y, 1.8)); m = L((x0 + x1) / 2, (z0 + z1) / 2, t0); k.box((m[0], m[1] + .02, m[2]), ((2 * r * (1 - t0), .07, .07) if z0 == z1 else (.07, .07, 2 * r * (1 - t0))), WHITE)
    ac(k, 6.6, 7.2, 5.6); ac(k, -6.6, 7.2, 5.6); f.box(0, 6.9, .5, 6, .7, .1, WHITE); k.box((0, 5.95, -5.82), (5.6, .5, .06), WHITE); lettering(Side(k, 0, -5.82, 5.6, .06, "F"), "MUSEUM", 5.93, .05, .56, "#7a5a28")
    for e in (-1, 1): k.box((e * 5.6, .6, -6.4), (1.2, 1, 1.8), "#c2baa8"); ball(k, (e * 5.6, 1.55, -6.3), .55, "#5f8f82", stretch=(.8, 1.3)); ball(k, (e * 5.6, 2.1, -6.95), .36, "#5f8f82")
    return k

def police():
    k = Kit("CivicPolice", 64); base(k, 8.6, -8.2, 8.2, "#b9b8b0"); brick, blue = "#b98d6a", "#1f3f6e"
    s = walls(k, -1.4, 1.6, 13.4, 11, 7.2, brick); f = s["F"]
    for q in "FBLR":
        for y in (2.2, 5.5):
            n = 5 if q in "FB" else 4
            for i in range(n):
                if q == "F" and y < 3 and i == 2: continue
                pane(s[q], (i + .5 - n / 2) * s[q].w * .94 / n, y, 1.5, 1.7, WHITE, (i + int(y)) % 3 == 0, 2, 2, STONE)
    f.box(0, 1.8, .08, 2.6, 3.2, .16, WHITE); f.pane(0, 1.7, .18, 2, 2.9, "#5d7680"); f.box(0, 3.55, .6, 3.8, .22, 1.3, blue, bottom=True); band(k, s, 7.2, .4, WHITE, .16); band(k, s, 3.85, .3, blue, .08, which="BLR"); sign(f, "POLICE", 4.15, .66, blue)
    for e in (-1, 1): f.box(e * 1.9, 2.8, .22, .34, .5, .34, "#4a9be0", "lit", bottom=True)
    deck(k, -1.4, 1.6, 13.5, 11.1, 7.4, brick, WHITE, .7, mat="masonry"); k.tube((-5, 7.5, 4), .12, 8, STEEL, 6, .05); [k.box((-5, 10 + i * 1.6, 4), (1.6 - i * .3, .06, .06), STEEL) for i in range(4)]; k.tube((-3.6, 7.5, 5), .5, .25, WHITE, 12, .75); solar(k, 1.4, 0, 7.5, 3, 3); ac(k, 2.6, 7.5, 5)
    g = walls(k, 6.7, 2.6, 3, 9, 3.6, WHITE, "solid"); shutter(g["F"], 0, 2.5, 2.7, blue, INK, True); pane(g["R"], 0, 2.2, 5, 1, INK, False, 5); deck(k, 6.7, 2.6, 3.1, 9.1, 3.7, WHITE, blue, .4)
    k.box((5.6, .62, -5.6), (1.9, .7, 4.3), WHITE); k.box((5.6, 1.2, -5.4), (1.6, .6, 2.3), "#48626e", "glass"); k.box((5.6, .7, -5.6), (1.94, .22, 4.32), blue); k.box((5.6, 1.6, -5.4), (1.3, .14, .3), "#4a9be0", "lit")
    for a in (-1, 1):
        for b in (-1, 1): k.box((5.6 + a * .85, .42, -5.6 + b * 1.35), (.26, .64, .64), DARK)
    flag(k, -7.4, -5.6, 7.5, blue); planter(k, -4.8, -4.9, 2.8, .7, .5, "#8f877a", .1); return k

def community(name="CivicCommunity", title="COMMUNITY HALL", wall="#dfe3d2", roof_="#9a5442", seed=65):
    k = Kit(name, seed); base(k, 8.6, -8.2, 8.2, "#c9c1b0"); wood = "#a9754a"
    s = walls(k, 0, 1.4, 10, 12.4, 5, wall, "solid"); f = s["F"]; pitched(k, 0, 1.4, 10, 12.4, 5.1, 4.2, roof_, wall, "z", .5, 12)
    for i in range(5): hh = 4.6 - abs(i - 2) * 1.15; pane(f, (i - 2) * 1.6, 4 + hh / 2 - .3 + .4, 1.4, hh, wood, i % 2 == 0, 1, 2, None, curtain=False)
    f.box(0, 1.8, .08, 3, 3, .16, wood); f.pane(-.68, 1.7, .18, 1.2, 2.6, WARM, "lit"); f.pane(.68, 1.7, .18, 1.2, 2.6, "#5d7680")
    k.box((0, 3.6, -5.9), (6.2, .2, 2.4), roof_, bottom=True); [k.box((x, 1.8, -6.9), (.2, 3.5, .2), wood) for x in (-2.9, 2.9)]; sign(Side(k, 0, -5.9, 6.2, 2.4, "F"), title, 3.95, .5, "#2f5a50", o=.06)
    for e in (-1, 1):
        w = walls(k, e * 6.7, 2.4, 3.5, 9, 3.4, wall, "solid"); q = "L" if e < 0 else "R"; panes(w[q], 2, 4, 1.5, 1.5, wood, STONE, 3, rows=2); pane(w["F"], 0, 2, 1.9, 1.5, wood, True, 2, 2, STONE); pane(w["B"], 0, 2, 1.9, 1.5, wood, False, 2, 2, STONE)
        k.hull([[(e * 5, 4.7, -2.4), (e * 5, 4.7, 7.2), (e * 8.55, 3.45, 7.2), (e * 8.55, 3.45, -2.4)], [(e * 5, 4.5, -2.4), (e * 5, 4.5, 7.2), (e * 8.55, 3.25, 7.2), (e * 8.55, 3.25, -2.4)], [(e * 5, 4.7, -2.4), (e * 8.55, 3.45, -2.4), (e * 8.55, 3.25, -2.4), (e * 5, 3.4, -2.4)], [(e * 5, 4.7, 7.2), (e * 8.55, 3.45, 7.2), (e * 8.55, 3.25, 7.2), (e * 5, 3.4, 7.2)], [(e * 8.55, 3.45, -2.4), (e * 8.55, 3.45, 7.2), (e * 8.55, 3.25, 7.2), (e * 8.55, 3.25, -2.4)]], mul(rgb(roof_), .92))
        for j in range(5): k.hull([[(e * 5.1, 4.73, -1.4 + j * 1.9), (e * 5.1, 4.73, -1.3 + j * 1.9), (e * 8.5, 3.53, -1.3 + j * 1.9), (e * 8.5, 3.53, -1.4 + j * 1.9)]], mul(rgb(roof_), .7))
    b = s["B"]; door(b, 0, wood); pane(b, -3, 2.6, 1.6, 1.6, wood, True, 2, 2, STONE); pane(b, 3, 2.6, 1.6, 1.6, wood, False, 2, 2, STONE); pane(b, 0, 6.2, 1.6, 1.6, wood, True, 2, 2, STONE)
    k.box((0, 9.7, 3), (1.4, 1.4, 1.4), WHITE); tiles(k, 0, 3, 1.4, 1.4, 10.4, 1.2, "#6f9488", .2)
    for x, z in ((-6, -5.2), (6, -5.2)): planter(k, x, z, 3, .8, .5, "#7a5a40", .1); table(k, x, .1, z - 1.6, seats=4)
    for x in (-7.9, 7.9): tree_box(k, x, -7.2, 1.7)
    return k

def theatre():
    k = Kit("CivicTheatre", 66); base(k, 8.6, -8.2, 8.2, "#c9bfae"); wall, red = "#e6cf9f", "#8e2f35"
    s = walls(k, 0, 1.2, 15.4, 9.6, 8.6, wall, "solid"); f = s["F"]; quoins(s, 8.4, WHITE)
    for i in range(5):
        u = (i - 2) * 2.8; f.box(u, 6.4, .06, 1.9, 3, .14, WHITE); f.pane(u, 6.4, .15, 1.4, 2.6, WARM if i % 2 == 0 else "#6d93a0", "lit" if i % 2 == 0 else "glass"); f.box(u, 6.4, .17, .07, 2.6, .05, red); f.pane(u, 1.9, .1, 2, 3, "#6b3a34" if i % 2 else "#5d7680", "solid" if i % 2 else "glass")
    for i in range(6): f.box((i - 2.5) * 2.8, 6.3, .2, .42, 3.8, .36, WHITE)
    f.box(0, 4, 1.1, 10.4, .8, 2.2, red, bottom=True); f.box(0, 3.55, 1.1, 10, .08, 2, WARM, "lit", bottom=True); sd = Side(k, 0, -4.7, 10.4, 2.2, "F"); lettering(sd, "GRAND THEATRE", 4, .06, .66, "#fff3d6")
    for i in range(22): sd.box((i - 10.5) * .48, 4.5, .06, .13, .13, .1, WARM, "lit", bottom=True); sd.box((i - 10.5) * .48, 3.5, .06, .13, .13, .1, WARM, "lit", bottom=True)
    band(k, s, 8.6, .5, WHITE, .26); k.box((0, 9.4, -3.4), (6, 1.4, .5), wall); ball(k, (0, 10, -3.4), 1.8, WHITE, n=14, half=True, squash=.8, stretch=(1, .16)); clock(Side(k, 0, -3.4, 6, .62, "F"), 0, 10.3, .62)
    tiles(k, 0, 1.2, 15.4, 9.4, 8.9, 2.3, SLATE, .1, 0); w = walls(k, 0, 6, 11, 4, 12.2, wall, "solid"); panes(w["B"], 7, 4, 1.4, 1.8, INK, WHITE, 3); shutter(w["B"], 0, 3, 3.4, red, INK); band(k, w, 12.2, .4, WHITE, .16); deck(k, 0, 6, 11.1, 4.1, 12.4, wall, WHITE, .5); ac(k, -3, 12.5, 6.1); ac(k, 2.4, 12.5, 6.1); sign(w["F"], "THEATRE", 11, 1.1, red)
    for q in "LR":
        for y in (2.4, 6): panes(s[q], y, 3, 1.3, 2, INK, WHITE, 3, rows=2)
        s[q].box(0, 4.2, .1, 2.4, 1.7, .1, red); s[q].box(0, 4.2, .16, 2.1, 1.4, .04, "#efe2c6")
    for x in (-7, 7): tree_box(k, x, -5.6, 1.8)
    return k

# ---------------------------------------------------------------- petrol station (18.8 square, shop at the back)
def petrol():
    k = Kit("TownPetrol", 67); teal, cream = "#1f6a6c", "#f0ece0"; k.box((0, .12, 0), (18.8, .24, 18.8), "#6f7170"); 
    for x in (-6, 6): k.box((x, .12, -10), (5, .2, 2.8), "#6f7170"); [k.box((x + e * 1, .245, -7.6), (.12, .012, 1.8), "#e8e4d6") for e in (-1, 1)]
    for x in range(-4, 5): k.box((x * 2.1, .243, 0), (.03, .008, 18.4), "#5c5e5d")
    k.box((0, .33, 6.6), (17.6, .2, 5.4), "#c5c0b2"); s = walls(k, -1.9, 6.7, 13.2, 4.8, 3.9, cream, "solid", .3); f = s["F"]; f.box(0, 2, .05, 12.6, 3.1, .1, "#23393b")
    for i in range(7): lit = i % 2 == 0; f.pane((i - 3) * 1.76, 2, .11, 1.62, 2.7, WARM if lit else "#7fa9b4", "lit" if lit else "glass")
    f.box(0, 2, .14, 1.9, 2.9, .12, teal); f.pane(0, 1.9, .21, 1.5, 2.5, "#8fb7bd"); f.box(0, 1.9, .23, .06, 2.5, .04, teal); f.box(0, 3.95, .3, 13.4, .8, .7, teal, bottom=True); f.box(0, 3.5, .34, 13, .07, .5, WARM, "lit", bottom=True); lettering(f, "EASTGATE MARKET & COFFEE", 3.95, .67, .58, "#fff3d6")
    for q in "LR": panes(s[q], 2.3, 2, 1.6, 1.4, INK, None, 2)
    rear(s["B"], 13, INK); deck(k, -1.9, 6.7, 13.3, 4.9, 4.2, cream, teal, .5); solar(k, -4.6, 6.7, 4.35, 3, 2); ac(k, 2.4, 4.3, 7); skylight(k, .2, 4.3, 6.6, 1.5, 2)
    # Car wash bay beside the shop.
    w = walls(k, 6.9, 6.7, 3.9, 4.8, 3.6, "#d7e3e4", "solid", .3); shutter(w["F"], 0, 2.9, 2.9, "#2f8fa0", INK, False, .3); w["F"].pane(0, 1.7, .16, 2.7, 2.5, "#7fc3cf"); [w["F"].box(-1.1 + i * .44, 1.8, .2, .16, 2.6, .08, ("#2f8fa0", "#e9c24a", "#c23a32")[i % 3]) for i in range(6)]; shutter(w["B"], 0, 2.9, 2.9, "#2f8fa0", INK, False, .3); deck(k, 6.9, 6.7, 4, 4.9, 3.9, "#d7e3e4", teal, .4); sign(w["F"], "CAR WASH", 3.75, .44, "#2f8fa0", width=3.8)
    # Canopy: thin roof with a rounded lit edge, solar on top and downlights below.
    cz = -2.5; k.box((0, 5, cz), (16.4, .5, 8.4), cream, bottom=True); 
    for e in (-1, 1): k.box((0, 5, cz + e * 4.25), (16.6, .7, .16), teal, bottom=True); k.box((e * 8.25, 5, cz), (.16, .7, 8.5), teal, bottom=True); k.box((0, 4.68, cz + e * 4.28), (16.6, .08, .2), WARM, "lit", bottom=True); k.box((e * 8.28, 4.68, cz), (.2, .08, 8.5), WARM, "lit", bottom=True)
    lettering(Side(k, 0, cz, 16.4, 8.66, "F"), "EASTGATE FUEL", 5, .03, .6, "#fff3d6"); lettering(Side(k, 0, cz, 16.66, 8.4, "L"), "FUEL", 5, .03, .6, "#fff3d6"); lettering(Side(k, 0, cz, 16.66, 8.4, "R"), "FUEL", 5, .03, .6, "#fff3d6")
    k.box((0, 5.28, cz), (15.8, .06, 7.8), "#c9ccc8"); [k.box((-7 + i * 2, 5.32, cz), (.05, .02, 7.6), "#a5aaa6") for i in range(8)]; [solar(k, x, cz, 5.25, 3, 3) for x in (-4.2, 4.2)]
    for x in (-3.6, 3.6):
        for z in (-5.2, .2): k.box((x, 2.5, z), (.34, 4.6, .34), cream); k.box((x, 1, z), (.42, 1.2, .42), teal); [k.box((x + e * 1.5, 4.72, z + g * 1), (.9, .05, .5), WARM, "lit", bottom=True) for e in (-1, 1) for g in (-1, 1)]
        k.box((x, .36, cz), (1.5, .24, 6.8), "#c5c0b2"); [k.box((x, .37, cz + e * 3.4), (1.52, .26, .14), "#e3bd4a") for e in (-1, 1)]
        for z in (cz - 1.3, cz + 1.3):
            k.box((x, 1.3, z), (.8, 1.7, .7), cream); k.box((x, .75, z), (.84, .6, .74), teal); k.box((x, 2.35, z), (.95, .45, .8), teal)
            for e in (-1, 1):
                k.box((x + e * .41, 1.75, z), (.03, .36, .46), "#bfe3dc", "lit"); k.box((x + e * .42, 1.35, z), (.04, .2, .3), INK)
                for g, c in ((-.22, "#2f8f4a"), (.0, INK), (.22, "#d9a441")): k.box((x + e * .5, 1.12, z + g), (.18, .3, .1), c)
        for z in (cz - 3, cz + 3): k.tube((x, .45, z), .1, .85, "#e3bd4a", 8); k.tube((x, 1.0, z), .105, .12, INK, 8)
        k.box((x, .95, cz), (.5, .9, .5), "#3f6b4f")
    k.box((-8.4, 3, -8.2), (.36, 5.6, .36), STEEL); k.box((-8.4, 4.4, -8.2), (1.7, 3.4, .5), teal)   # price sign, readable both ways
    for q in "FB": sd = Side(k, -8.4, -8.2, 1.7, .5, q); lettering(sd, "FUEL", 5.65, .02, .5, "#fff3d6"); [(sd.box(0, 4.85 - i * .68, .01, 1.45, .52, .03, INK), lettering(sd, t, 4.85 - i * .68, .04, .36, c)) for i, (t, c) in enumerate((("1.49", "#ffe08a"), ("1.59", "#9fe4a8"), ("24 H", "#fff3d6")))]
    for x in (-3, 0, 3): planter(k, x, -8.7, 2.4, .7, .4, "#c5c0b2", .24)
    k.box((8.7, .9, 1.5), (.5, 1.3, .5), "#c23a32"); k.box((8.7, 1.65, 1.5), (.56, .2, .56), INK); return k

SMALL, SHALLOW, WIDE = (8.25, -8.1, 7.75), (8.55, -4.15, 4.15), (8.65, -8.3, 8.3)
models = [(bakery(), SMALL), (bankpost(), SMALL), (garage(), SMALL), (grocer(), SMALL), (firestation(), WIDE), (school(), WIDE), (clinic(), SHALLOW), (library(), SHALLOW), (petrol(), (9.45, -11.5, 9.45)),
          (townhall(), WIDE), (leisure(), WIDE), (museum(), WIDE), (police(), WIDE), (community(), WIDE), (theatre(), WIDE), (school("CivicCollege", "EASTPORT COLLEGE", "#c49a6c", "#7a5448", 68), WIDE), (community("CivicArts", "ARTS CENTRE", "#d8b9a6", "#4f6b78", 69), WIDE)]
if __name__ == "__main__" and "FACTORY" not in globals():
    bad = False
    for k, (half, z0, z1) in models:
        vs = [v for p in k.parts.values() for v in p[0]]; b = [f(getattr(v, a) for v in vs) for a in "xz" for f in (min, max)]
        if b[0] < -half - .01 or b[1] > half + .01 or b[2] < z0 - .01 or b[3] > z1 + .01: print(f"OUT {k.name} leaves its plot: x {b[0]:.2f} {b[1]:.2f} z {b[2]:.2f} {b[3]:.2f}"); bad = True
        clear(); export(k.name, k.objects("-base"))
    print("TOWN_READY", json.dumps(report))
    def sheet(name, kits, gap, per, cams, res=(1800, 1150)):
        clear(); sc = bpy.context.scene; ids = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items]
        sc.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in ids else ids[0]; sc.eevee.taa_render_samples = 16; sc.view_settings.view_transform = "Standard"
        sc.world = bpy.data.worlds.get("w") or bpy.data.worlds.new("w"); sc.world.use_nodes = True; bg = sc.world.node_tree.nodes["Background"].inputs; bg[0].default_value = (.55, .68, .82, 1); bg[1].default_value = .7
        sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); sun.data.energy = 3; sc.collection.objects.link(sun); cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 50; cam.data.clip_end = 900
        rows = math.ceil(len(kits) / per)
        for i, k in enumerate(kits):
            for o in k.objects(f"-{i}"): o.location = ((i % per - (per - 1) / 2) * gap, (i // per - (rows - 1) / 2) * gap * 1.15, 0)
        sc.render.resolution_x, sc.render.resolution_y = res
        for tag, at in cams: face = 1 if at[1] > 0 else -1; sun.rotation_euler = (-face * .75, .3, .4); cam.location = at; cam.rotation_euler = (Vector((0, 0, 3)) - cam.location).to_track_quat("-Z", "Y").to_euler(); sc.render.filepath = str(PREVIEW / f"{name}-{tag}.png"); bpy.ops.render.render(write_still=True)
    ks = [k for k, _ in models]
    for i in range(0, len(ks), 6): sheet(f"town-{i // 6}", ks[i:i + 6], 23, 3, (("front", (24, 92, 62)), ("back", (-24, -92, 62))))
    print("TOWN_PREVIEWS")
    if bad: raise SystemExit("Town buildings leave their plots")
