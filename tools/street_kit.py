# Street furniture and seafront items with real parts, read by tools/build-street.py after props_kit.py.
# Every item is built three times: Q = 0 close, 1 street, 2 far away.
IRON, GREEN, STEEL, OAK, STONE_, SOIL, WARM = "#23292b", "#24483b", "#8d979b", "#a8794c", "#b9b2a4", "#4a382a", "#fff0c4"
def _ring_of(n, r, y=0): return [(math.cos(i * math.tau / n) * r, y, math.sin(i * math.tau / n) * r, i * math.tau / n) for i in range(n)]
def _slab(k, pts, colour, mat="soft", under=False):
    """A thin plate seen from both sides."""
    k.poly(pts, colour, mat); k.poly(pts[::-1], colour, mat)
def _ball(k, at, r, colour, mat, n=18, squash=1):
    m = (9, 6, 4)[Q]; lathe(k, at, [(-math.cos(i * math.pi / m) * r * squash, math.sin(i * math.pi / m) * r) for i in range(m + 1)], colour, n, "y", mat)

def _litterbin():
    """Slatted round bin with a liner, posting gap and domed hood."""
    k = Kit("bin"); lathe(k, (0, 0, 0), [(0, .27), (.05, .27), (.08, .23)], IRON, 20, "y", "gloss")
    lathe(k, (0, 0, 0), [(.08, .235), (.76, .245)], "#171b1c", 18, "y")
    if Q < 2:
        for x, y, z, a in _ring_of((18, 12)[Q], .262, .42): rbox(k, (x, y, z), (.02, .68, (.07, .1)[Q]), GREEN, .006, "gloss", a)
        for y in (.16, .68): lathe(k, (0, y, 0), [(-.02, .268), (-.015, .28), (.015, .28), (.02, .268)], IRON, 20, "y", "gloss")
        for x, y, z, a in _ring_of(4, .25): pipe(k, [(x, .74, z), (x, 1.0, z)], .014, IRON, 6, "gloss")
        lathe(k, (0, 0, 0), [(.735, .275), (.80, .262), (.80, .225), (.6, .2)], "#d9dcd8", 20, "y")            # folded edge of the bag
        rbox(k, (.268, .47, 0), (.035, .17, .17), "#e9e4d3", .01, "gloss"); rbox(k, (.284, .47, 0), (.012, .1, .1), "#2f7a4b", .004)
    else: lathe(k, (0, 0, 0), [(.08, .275), (.78, .275), (1.0, .2)], GREEN, 14, "y", "gloss")
    lathe(k, (0, 0, 0), [(.99, .0), (.985, .29), (1.01, .3), (1.07, .25), (1.12, .15), (1.14, 0)], GREEN, 22, "y", "gloss")
    if Q == 0: lathe(k, (0, 0, 0), [(1.135, .05), (1.15, .06), (1.15, 0)], STEEL, 12, "y", "gloss")
    return k

def _bench_of(length):
    """Timber slats on curved iron ends. People face -x."""
    k = Kit("bench"); legs = (-1, 0, 1) if length > 2 else (-1, 1)
    for x, y in ((-.25, .445), (-.15, .455), (-.05, .457), (.05, .455), (.15, .445)): rbox(k, (x, y, 0), (.08, .035, length), OAK if x not in (-.05,) else "#9c6f45", .01)
    for x, y in ((.225, .57), (.25, .665), (.275, .76), (.30, .855)): rbox(k, (x, y, 0), (.03, .078, length), OAK if y != .665 else "#9c6f45", .01)
    for e in legs:
        z = e * (length / 2 - .16); m = "gloss"
        pipe(k, [(-.3, .0, z), (-.27, .1, z), (-.25, .28, z), (-.27, .42, z), (.18, .425, z), (.235, .53, z), (.33, .92, z)], .024, IRON, 7, m)
        pipe(k, [(.17, .42, z), (.19, .22, z), (.25, .08, z), (.31, 0, z)], .024, IRON, 7, m)
        if Q < 2: pipe(k, [(-.24, .2, z), (0, .27, z), (.19, .2, z)], .014, IRON, 6, m)
        if e: pipe(k, [(-.27, .42, z), (-.29, .56, z), (-.24, .65, z), (-.1, .675, z), (.12, .66, z), (.26, .68, z)], .02, IRON, 7, m)
        if Q == 0: [lathe(k, (x, 0, z), [(0, .05), (.015, .05), (.02, .03)], IRON, 8, "y", m) for x in (-.3, .31)]
    return k

def _lantern_post():
    """Classic town lamp: fluted post, ladder bar and a six-sided glass lantern."""
    k = Kit("lantern"); m = "gloss"
    lathe(k, (0, 0, 0), [(0, .17), (.07, .17), (.1, .135), (.42, .115), (.47, .13), (.52, .085), (.58, .095), (.63, .06), (1.5, .052), (1.53, .066), (1.57, .05), (2.62, .038), (2.66, .065), (2.71, .065), (2.76, .035), (2.86, .04), (2.9, .1)], IRON, 14, "y", m)
    if Q < 2:
        pipe(k, [(-.27, 2.58, 0), (.27, 2.58, 0)], .013, IRON, 6, m); [_ball(k, (e * .28, 2.58, 0), .024, IRON, m, 8) for e in (-1, 1)]
        for x, y, z, a in _ring_of(6, 1): pipe(k, [(x * .105, 2.9, z * .105), (x * .185, 3.3, z * .185)], .011, IRON, 4, m)
        for x, y, z, a in _ring_of(8, .066): pipe(k, [(x, .64, z), (x * .82, 1.48, z * .82)], .007, IRON, 4, m) if Q == 0 else None
    p, q = _ring_of(6, .1, 2.91), _ring_of(6, .178, 3.29)
    for i in range(6): j = (i + 1) % 6; k.poly([p[i][:3], p[j][:3], q[j][:3], q[i][:3]], WARM, "lit" , (0, 3.1, 0))
    lathe(k, (0, 0, 0), [(3.28, 0), (3.28, .215), (3.31, .22), (3.36, .17), (3.43, .13), (3.45, .06), (3.5, .065), (3.53, .02), (3.62, .012), (3.64, 0)], IRON, 12, "y", m); return k

def _arm_lamp():
    """Road lamp: tapered column with a door, swept arm and a flat LED head."""
    k = Kit("armlamp"); c = "#2c3638"; m = "gloss"
    lathe(k, (0, 0, 0), [(0, .16), (.04, .16), (.05, .1), (1.05, .095), (1.12, .07), (4.0, .05), (4.05, .058), (4.09, .045)], c, 14, "y", m)
    if Q == 0: rbox(k, (.095, .62, 0), (.02, .4, .1), "#1f2729", .006, m); [lathe(k, (x * .125, .04, z * .125), [(0, .018), (.03, .018), (.03, 0)], STEEL, 6, "y", m) for x, _, z, _ in _ring_of(4, 1)]
    pipe(k, [(0, 4.05, 0), (.03, 4.3, 0), (.13, 4.5, 0), (.32, 4.6, 0), (.6, 4.63, 0)], .036 if Q < 2 else .045, c, 8, m)
    rbox(k, (.86, 4.62, 0), (.62, .075, .26), c, .035, m); rbox(k, (.72, 4.67, 0), (.26, .05, .17), c, .02, m)
    if Q < 2: [rbox(k, (.86 + i * .07, 4.665, 0), (.02, .035, .2), "#3a4649", .005, m) for i in range(4)]
    k.box((.89, 4.575, 0), (.44, .02, .2), WARM, "lit", bottom=True); return k

def _seafront_lamp():
    """Promenade lamp: a tall white column with two scrolled arms and opal globes."""
    k = Kit("seafront"); c = "#2f5560"; m = "gloss"
    lathe(k, (0, 0, 0), [(0, .24), (.08, .24), (.12, .19), (.6, .16), (.68, .19), (.74, .11), (.86, .12), (.92, .075), (2.3, .064), (2.34, .085), (2.4, .06), (4.0, .046), (4.05, .08), (4.12, .08), (4.18, .045), (4.5, .035), (4.55, .06), (4.62, .02), (4.72, 0)], c, 16, "y", m)
    for e in (-1, 1):
        pipe(k, [(0, 3.75, 0), (e * .2, 3.82, 0), (e * .42, 4.0, 0), (e * .55, 4.22, 0), (e * .62, 4.3, 0)], .024 if Q < 2 else .04, c, 7, m)
        if Q == 0: pipe(k, [(e * .05, 4.1, 0), (e * .22, 4.16, 0), (e * .33, 4.08, 0), (e * .3, 3.98, 0), (e * .22, 4.0, 0)], .013, c, 6, m)
        lathe(k, (e * .62, 4.28, 0), [(0, .03), (.03, .1), (.07, .11), (.09, .08)], c, 12, "y", m); _ball(k, (e * .62, 4.53, 0), .19, WARM, "lit", 16)
        lathe(k, (e * .62, 4.7, 0), [(0, .08), (.03, .06), (.07, .012), (.12, 0)], c, 10, "y", m)
    if Q < 2: # painted lifebelt-style parish plate
        rbox(k, (0, 1.55, .075), (.2, .26, .02), "#e9e4d3", .008, m); rbox(k, (0, 1.55, .088), (.15, .04, .008), c, .002)
    return k

def _leaves(k, rnd, count, place, size, greens):
    for _ in range(count):
        at, out = place(); at, out = Vector(at), Vector(out).normalized(); a = out.cross(Vector((rnd() - .5, rnd() - .5, rnd() - .5))).normalized(); b = out.cross(a); s = size * (.75 + rnd() * .6)
        c = greens[int(rnd() * len(greens))]; _slab(k, [at - a * s, at + b * s * .5 + out * .02, at + a * s, at - b * s * .5 + out * .02], c, "leaf")
def _clipped(length, height, width, seed=3):
    """A clipped hedge: twiggy rounded body with real leaves on the outside."""
    k = Kit("hedge"); rnd = random.Random(seed).random; l, w = length / 2, width / 2; n = (14, 8, 3)[Q]; arc = 7 if Q < 2 else 4
    def P(i, j):
        t = math.pi * j / arc; x = -l + length * i / n; b = .93 + .07 * math.sin(x * 5.1 + j * 1.7); end = .86 if i in (0, n) else 1
        return (x * (1 if end == 1 else .97), min(1, math.sin(t) * 1.6) * height * b * (.96 if end < 1 else 1), max(-1, min(1, math.cos(t) * 1.45)) * w * b * end)
    dark = "#35502d" if Q < 2 else "#55763c"
    for i in range(n):
        for j in range(arc): k.poly([P(i, j), P(i, j + 1), P(i + 1, j + 1), P(i + 1, j)], dark, "leaf", (0, height * .4, 0))
    for i in (0, n): k.poly([P(i, j) for j in range(arc + 1)], dark, "leaf", (0, height * .4, 0))
    def spot():
        pick = rnd() * (2 * height + width + .5 * width)
        if pick < width: return (rnd() * length - l, height * .97, (pick - w) * .95), (rnd() - .5, 1, rnd() - .5)
        if pick < width + .5 * width: e = 1 if rnd() < .5 else -1; return (e * l, rnd() * height, (rnd() - .5) * width * .9), (e, rnd() * .6, rnd() - .5)
        e = 1 if rnd() < .5 else -1; return (rnd() * length - l, .03 + rnd() * height * .95, e * w * .96), (rnd() * .8 - .4, rnd() * .7, e)
    area = length * (2 * height + width); _leaves(k, rnd, int(area * (330, 90, 0)[Q]), spot, (.05, .085, 0)[Q], ["#4c7238", "#5d8442", "#6d9350", "#3f6331"]); return k

def _flowers(k, spots, r, kinds):
    for i, (x, y, z) in enumerate(spots):
        if Q == 2: _ball(k, (x, y + r * .5, z), r, "#5c7f45", "leaf", 8, .8)
        else: shrub(k, (x, y, z), r, None, 2 - Q, kinds[i % len(kinds)])
def _bed():
    """A raised stone bed with soil and mixed flowers."""
    k = Kit("bed")
    for e in (-1, 1): rbox(k, (0, .2, e * .68), (4, .4, .16), STONE_, .03); rbox(k, (e * 1.92, .2, 0), (.16, .4, 1.22), STONE_, .03); rbox(k, (0, .415, e * .68), (4.06, .05, .22), "#cbc4b6", .015); rbox(k, (e * 1.92, .415, 0), (.22, .05, 1.2), "#cbc4b6", .015)
    k.poly([(-1.85, .34, -.6), (1.85, .34, -.6), (1.85, .34, .6), (-1.85, .34, .6)], SOIL, "soft", (0, -5, 0))
    _flowers(k, [(-1.6 + i * .53, .34, (-.27, .27)[i % 2]) for i in range(7)] + [(-1.33 + i * .9, .34, (.3, -.3)[i % 2]) for i in range(3)], .3, ["white", "pink", "yellow", "violet", "white", "red"]); return k
def _tub():
    k = Kit("tub"); lathe(k, (0, 0, 0), [(0, .3), (.05, .3), (.08, .26), (.14, .3), (.38, .46), (.46, .52), (.52, .53), (.54, .5), (.5, .46), (.46, .45), (.46, 0)], STONE_, 22, "y")
    if Q == 0: lathe(k, (0, .3, 0), [(-.02, .41), (0, .435), (.02, .43)], "#a59e90", 22, "y")
    k.poly([(x * .45, .47, z * .45) for x, _, z, _ in _ring_of(10, 1)], SOIL, "soft", (0, -5, 0))
    _flowers(k, [(0, .46, 0)] + [(x * .28, .46, z * .28) for x, _, z, _ in _ring_of(5, 1)], .24, ["red", "white", "pink", "yellow", "violet", "white"]); return k
def _tree_pit():
    """Bark mulch round a trunk, inside a low ring of setts."""
    k = Kit("pit"); n = (22, 14, 0)[Q]
    lathe(k, (0, 0, 0), [(0, .98), (.09, .97), (.11, .92), (.09, .8), (.07, .78)] if Q == 2 else [(0, .8), (.075, .79)], STONE_ if Q == 2 else SOIL, 20, "y")
    lathe(k, (0, 0, 0), [(.075, .8), (.13, .45), (.17, .12), (.17, 0)], "#5b4433", 18, "y")
    for i, (x, y, z, a) in enumerate(_ring_of(n, .89, .055) if n else ()): rbox(k, (x, y, z), (.16, .13, math.tau * .89 / n - .018), ("#a9a394", "#b8b1a2", "#9d9789")[i * 7 % 3], .02, "soft", a)
    rnd = random.Random(5).random
    for _ in range((70, 0, 0)[Q]): a, r = rnd() * math.tau, .15 + rnd() * .62; k.box((math.cos(a) * r, .1 + (.8 - r) * .09, math.sin(a) * r), (.09, .016, .03), ("#6d5340", "#4d392b", "#7d6049")[int(rnd() * 3)], "soft", turn=rnd() * 3)
    return k

def _shelter():
    """Bus shelter: steel frame, glass, curved roof, bench, lit poster and a stop flag. Opens towards -z."""
    k = Kit("shelter"); c = "#2f3a3d"; m = "gloss"
    roof = [(-.85, 2.42), (-.45, 2.56), (0, 2.62), (.45, 2.58), (.72, 2.48)]; profile(k, roof + [(z, y + .06) for z, y in roof[::-1]], 1.95, c, .012, m)
    for x in (-1.75, 1.75):
        for z in (.6, -.35): pipe(k, [(x, 0, z), (x, 2.5, z)], .04, c, 8, m)
        rbox(k, (x, 2.4, .12), (.05, .06, 1.2), c, .01, m)
    rbox(k, (0, 2.36, .6), (3.5, .06, .05), c, .01, m)
    for y in (.32, 2.2): rbox(k, (0, y, .6), (3.45, .04, .04), c, .008, m)
    for i in range(3): k.box((-1.15 + i * 1.15, 1.26, .6), (1.1, 1.82, .012), "#a9c3c7", "clear" if Q < 2 else "glass", bottom=True); rbox(k, (-1.72 + i * 1.15, 1.26, .6), (.035, 1.9, .035), c, .006, m)
    rbox(k, (1.75, 1.3, .12), (.1, 1.95, .86), c, .03, m)
    for e in (-1, 1):
        x = 1.75 + e * .056; k.poly([(x, .45, -.24), (x, .45, .48), (x, 2.16, .48), (x, 2.16, -.24)], "#f3e6c8", "lit", (1.75, 1.3, .12)); x += e * .004
        k.poly([(x, .9, -.18), (x, .9, .42), (x, 1.55, .42), (x, 1.55, -.18)], "#c9583f", "soft", (1.75, 1.3, .12)); k.poly([(x, 1.68, -.12), (x, 1.68, .36), (x, 1.82, .36), (x, 1.82, -.12)], "#2f5b63", "soft", (1.75, 1.3, .12)); k.poly([(x, .62, -.1), (x, .62, .34), (x, .72, .34), (x, .72, -.1)], "#2f5b63", "soft", (1.75, 1.3, .12))
    for i in range(4): rbox(k, (-.35, .5, .2 + i * .085), (2.4, .03, .07), OAK, .008)
    for x in (-1.35, -.35, .65): pipe(k, [(x, .48, .5), (x, .48, .2), (x, .1, .42), (x, 0, .42)], .022, c, 6, m)
    pipe(k, [(-2.25, 0, -.55), (-2.25, 2.75, -.55)], .035, STEEL, 8, m); rbox(k, (-2.25, 2.5, -.55), (.03, .5, .42), "#c0392b", .012, m); rbox(k, (-2.25, 2.5, -.55), (.036, .2, .3), "#f4f1e8", .004); rbox(k, (-2.25, 1.4, -.55), (.06, .5, .34), "#f4f1e8", .015); return k

def _signal():
    """Traffic light body: footing, pole, black backboard with a white edge, hooded lamps and a push button. The lamps face +z."""
    k = Kit("signal"); m = "gloss"
    lathe(k, (0, 0, 0), [(0, .15), (.03, .15), (.05, .09), (.75, .085), (.8, .058), (3.78, .055), (3.82, .06), (3.87, 0)], "#59646a", 14, "y", m)
    rbox(k, (0, 3.11, .035), (.66, 1.36, .025), "#e9e9e2", .02, m); rbox(k, (0, 3.11, .045), (.6, 1.3, .03), "#14181a", .02, m); rbox(k, (0, 3.11, .1), (.4, 1.14, .14), "#1b2022", .035, m)
    for y in (3.46, 3.11, 2.76):
        lathe(k, (0, y, .165), [(0, .165), (.03, .165), (.035, .145)], "#0f1213", 18, "z", m); n = (10, 6, 4)[Q]
        for i in range(n): # hood over each lamp
            a, b = (math.radians(-20 + 220 * j / n) for j in (i, i + 1)); P = lambda t, z: (math.cos(t) * .165, y + math.sin(t) * .165, z); f = lambda t: .19 + .2 * max(.35, math.sin(t)); _slab(k, [P(a, .17), P(b, .17), P(b, f(b)), P(a, f(a))], "#14181a")
    if Q < 2:
        for y in (2.62, 3.6): rbox(k, (0, y, 0), (.13, .05, .13), "#59646a", .012, m)
        rbox(k, (0, 1.08, .1), (.13, .24, .1), "#e3b43c", .02, m); lathe(k, (0, 1.05, .15), [(0, .035), (.018, .032), (.02, 0)], "#d9dcd8", 12, "z", m); rbox(k, (0, 1.15, .152), (.09, .05, .006), "#1b2022", .002)
    return k

def _mailbox():
    """Country letterbox: ribbed steel body with rolled ends, a drop door with hinge and latch, a flag on a pivot, house number, and a chamfered post with a brace in a stone collar."""
    k = Kit("mail"); wood, steel, m = "#7a5a3c", "#3d5b6b", "gloss"
    rbox(k, (0, .46, 0), (.095, .92, .095), wood, .014); rbox(k, (0, .845, 0), (.15, .035, .44), "#8b6a48", .008); pipe(k, [(0, .56, -.04), (0, .82, -.2)], .022, "#6b4e34", 6); lathe(k, (0, 0, 0), [(0, .15), (.035, .145), (.06, .1), (.06, 0)], STONE_, 14, "y")
    n = (16, 9, 5)[Q]; low, r = .865, .115
    def ring(z, g=0): return [(r + g, low, z)] + [(math.cos(i * math.pi / n) * (r + g), low + .115 + math.sin(i * math.pi / n) * (r + g), z) for i in range(n + 1)] + [(-r - g, low, z)]
    cuts = [(-.265, .006), (-.25, .006), (-.248, 0)] + ([(z, g) for c in (-.15, 0, .15) for z, g in ((c - .012, 0), (c - .006, .004), (c + .006, .004), (c + .012, 0))] if Q == 0 else []) + [(.248, 0), (.25, .006), (.265, .006)]
    for (z0, g0), (z1, g1) in zip(cuts, cuts[1:]):
        a, b = ring(z0, g0), ring(z1, g1); [k.poly([a[i], a[(i + 1) % len(a)], b[(i + 1) % len(a)], b[i]], steel, m, (0, low + .1, (z0 + z1) / 2)) for i in range(len(a))]
    k.poly(ring(-.258), mul(rgb(steel), .85), m, (0, low + .1, 0)); k.poly(ring(.256), mul(rgb(steel), 1.12), m, (0, low + .1, 0))
    if Q < 2:
        lathe(k, (0, low + .115, .257), [(0, .085), (.006, .085), (.009, .078), (.009, 0)], mul(rgb(steel), 1.2), 20, "z", m); rbox(k, (0, low + .205, .275), (.045, .02, .03), CHROME, .006, m); rbox(k, (0, low + .012, .27), (.17, .018, .014), "#2a4350", .005, m)
        lathe(k, (.118, low + .13, .06), [(0, .017), (.012, .017), (.016, .01), (.016, 0)], CHROME, 10, "x", m); rbox(k, (.13, low + .2, .06), (.006, .16, .018), "#c22a20", .002, m); rbox(k, (.13, low + .262, .02), (.006, .048, .085), "#c22a20", .002, m)
        for e in (-1, 1): [rbox(k, (e * .121, low + .1, -.135 + j * .034), (.004, .05, .02), "#e9e4d3", .001) for j in range(3)]
        if Q == 0: [lathe(k, (e * .06, low - .022, z), [(0, .008), (.004, .008), (.005, 0)], CHROME, 6, "y", m) for e in (-1, 1) for z in (-.17, .17)]
    return k
def _wheelie():
    """Household bin with a hinged lid, grip bar and wheels."""
    k = Kit("wheelie"); c = "#3b4a45"
    profile(k, [(-.26, .1), (.2, .1), (.31, .94), (-.29, .94)], .27, c, .03, "soft"); profile(k, [(-.32, .95), (.33, .95), (.3, 1.0), (.0, 1.05), (-.3, 1.0)], .3, "#2f6b45", .02, "soft")
    if Q < 2:
        pipe(k, [(-.24, .98, .36), (.24, .98, .36)], .018, c, 6); [rbox(k, (e * .24, .96, .33), (.03, .05, .08), c, .008) for e in (-1, 1)]; rbox(k, (0, .55, -.275), (.3, .3, .01), "#e6e2d6", .003)
        for e in (-1, 1): rbox(k, (e * .17, .5, -.262), (.03, .7, .03), mul(rgb(c), .85), .008)
    for e in (-1, 1): lathe(k, (e * .25, .11, .2), [(-.03, 0), (-.03, .11), (.03, .11), (.03, 0)], "#16191a", 14, "x")
    return k
def _doorstep_pot():
    k = Kit("pot"); lathe(k, (0, 0, 0), [(0, .19), (.02, .2), (.36, .29), (.42, .3), (.44, .27), (.38, .26), (.38, 0)], "#a9603f", 18, "y"); _flowers(k, [(0, .38, 0), (.13, .38, .09), (-.12, .38, .1), (.02, .38, -.15)], .24, ["white", "pink", "violet", "yellow"]); return k

def _lighthouse():
    """A masonry tower with bands, windows, a railed gallery and a glazed lamp room. y = 0 is the top of its round base."""
    k = Kit("lighthouse"); red, white = "#b8432f", "#efe8d8"
    R = lambda y: 2.35 - .95 * min(1, y / 12.6) ** .8; cuts = [0, 3.1, 6.2, 9.3, 12.4]
    lathe(k, (0, 0, 0), [(0, 3.2), (.22, 3.2), (.25, 2.9), (.5, 2.9), (.53, 2.35)], "#a9a28f", 36, "y")
    for i, (a, b) in enumerate(zip(cuts, cuts[1:])): lathe(k, (0, .5, 0), [(a + (b - a) * t / 4, R(a + (b - a) * t / 4)) for t in range(5)], white if i % 2 == 0 else red, 40, "y")
    lathe(k, (0, .5, 0), [(12.4, 1.4), (12.6, 1.55), (12.85, 2.15), (12.95, 2.35), (13.1, 2.35), (13.12, 0)], "#d8d3c4", 36, "y")
    for h in (13.55, 14.0): pipe(k, [(x, .5 + h, z) for x, _, z, _ in _ring_of(20, 2.22)] + [(2.22, .5 + h, 0)], .03, IRON, 6, "gloss")
    for x, _, z, _ in _ring_of((20, 12, 0)[Q], 2.22) if Q < 2 else (): pipe(k, [(x, 13.6, z), (x, 14.52, z)], .025, IRON, 5, "gloss")
    lathe(k, (0, .5, 0), [(13.1, 1.35), (13.7, 1.35), (13.74, 1.42), (13.8, 1.3)], white, 20, "y")
    ring, top = _ring_of(12, 1.28, 14.3), _ring_of(12, 1.28, 16.1)
    for i in range(12): j = (i + 1) % 12; k.poly([ring[i][:3], ring[j][:3], top[j][:3], top[i][:3]], "#a9c3c7", "clear" if Q < 2 else "glass", (0, 15, 0)); pipe(k, [ring[i][:3], top[i][:3]], .035 if i % 2 else .05, IRON, 5, "gloss")
    lathe(k, (0, 0, 0), [(14.2, .3), (14.5, .3), (14.6, .5), (14.9, .62), (15.2, .66), (15.5, .62), (15.8, .5), (15.9, 0)], WARM, 20, "y", "lit")
    lathe(k, (0, 0, 0), [(16.05, 0), (16.05, 1.55), (16.15, 1.6), (16.5, 1.35), (16.95, .85), (17.2, .4), (17.3, .2), (17.45, .22), (17.6, .16), (17.7, 0)], "#2f5560", 28, "y", "gloss"); pipe(k, [(0, 17.6, 0), (0, 18.9, 0)], .04, IRON, 6, "gloss")
    if Q < 2:
        for i, y in enumerate((3.3, 6.3, 9.3, 11.6)):
            a = (.4, 2.5, 4.4, .9)[i]; r = R(y - .5) + .01; c, s = math.cos(a), math.sin(a); rbox(k, (c * r, y, s * r), (.16, 1.15, .72), "#cfc8b8", .03, "soft", a); rbox(k, (c * (r + .07), y, s * (r + .07)), (.06, .95, .52), "#26343c", .01, "gloss", a); rbox(k, (c * (r + .11), y, s * (r + .11)), (.03, .95, .04), white, .005, "soft", a)
        a = -math.pi / 2; r = R(1) + .02; rbox(k, (0, 1.75, -r), (1.35, 2.5, .3), "#cfc8b8", .05); rbox(k, (0, 1.65, -r - .13), (1.0, 2.2, .1), "#2f5b63", .02, "gloss"); [rbox(k, (x, 1.65, -r - .185), (.03, 2.1, .02), "#24474e", .004) for x in (-.25, 0, .25)]; _ball(k, (.36, 1.6, -r - .21), .05, "#c9a14a", "gloss", 10)
        for n in range(2): rbox(k, (0, .1 + n * .18, -3.25 + n * .3), (1.9, .2, .5), "#bdb6a4", .03)
    return k

STREET = {"LitterBin": _litterbin, "ParkBench": lambda: _bench_of(1.7), "LongBench": lambda: _bench_of(2.5), "TownLamp": _lantern_post, "RoadLamp": _arm_lamp, "SeafrontLamp": _seafront_lamp, "GardenHedge": lambda: _clipped(2.5, 1.0, .7), "FlowerBed": _bed, "FlowerTub": _tub, "TreePit": _tree_pit, "BusShelter": _shelter, "TrafficSignal": _signal, "Mailbox": _mailbox, "WheelieBin": _wheelie, "DoorstepPot": _doorstep_pot, "Lighthouse": _lighthouse}
PROPS.update(STREET)

# The freight crane: a frame of welded box girders on wheels, a trolley, ropes one metre long and a spreader with its container.
YELLOW, YDARK = "#d9a52e", "#a97d1f"
def _crane():
    k = Kit("crane"); m = "gloss"; top = 11.6
    for e in (-1, 1):       # long girders with stiffeners, walkway and handrail
        z = e * 7; rbox(k, (0, top - .5, z), (19.2, 1.05, .5), YELLOW, .03, m); [rbox(k, (0, top - .5 + o, z), (19.3, .07, .72), YDARK, .015, m) for o in (-.53, .53)]
        if Q < 2:
            [rbox(k, (-9 + i * 1.5, top - .5, z + s * .27), (.06, .96, .08), YDARK, .01, m) for i in range(13) for s in (-1, 1)]; rbox(k, (0, top + .08, z), (19.2, .05, .1), "#8d979b", .01, m)
            [pipe(k, [(-9.4 + i * 1.88, top - .02, z + e * .62), (-9.4 + i * 1.88, top + 1.05, z + e * .62)], .022, YELLOW, 5, m) for i in range(11)]; [pipe(k, [(-9.4, top + h, z + e * .62), (9.4, top + h, z + e * .62)], .022, YELLOW, 5, m) for h in (.55, 1.05)]; rbox(k, (0, top - .06, z + e * .5), (19, .05, .5), "#6f797c", .01, m)
        for x in (-7.9, 7.9):   # splayed legs, wheels and buffers
            a, b = Vector((x, top - 1.0, z)), Vector((x * 1.0, .95, z)); d = 0
            profile(k, [(-.42, top - 1), (.42, top - 1), (.24, .9), (-.24, .9)], .3, YELLOW, .03, m, 0, (x, 0, z)); rbox(k, (x, .72, z), (.5, .46, 2.3), YDARK, .05, m)
            for w in (-.75, .75): lathe(k, (x, .3, z + w), [(-.11, 0), (-.11, .3), (.11, .3), (.11, 0)], "#2b3033", 16, "x", m)
            if Q < 2: rbox(k, (x, .74, z + e * 1.24), (.34, .34, .2), "#1d1f20", .05); [rbox(k, (x, 1.3 + i * .32, z - e * .34), (.42, .03, .03), "#8d979b", .005, m) for i in range(28)] if x > 0 and e > 0 else None
    for x in (-9.3, 9.3): rbox(k, (x, top - .5, 0), (.5, .9, 13.6), YELLOW, .03, m)
    for x in (-7.9, 7.9): rbox(k, (x, 1.25, 0), (.32, .5, 12.4), YELLOW, .03, m); [pipe(k, [(x, 1.5, e * 6.6), (x, 5.2, 0)], .09, YELLOW, 8, m) for e in ()]
    rbox(k, (7.9, 8.8, 5.6), (1.5, 1.9, 1.6), "#e6e3da", .06, m); rbox(k, (7.9, 9.05, 5.6), (1.53, .9, 1.63), "#26343c", .03, m); rbox(k, (7.9, 9.85, 5.6), (1.7, .1, 1.8), YDARK, .03, m)      # driver's cab
    if Q < 2: rbox(k, (0, top - .55, 7.29), (5, .62, .03), "#1f4f6b", .01, m); lettering(Side(k, 0, 0, 14.62, 14.62, "B"), "EASTGATE CARGO", top - .76, .02, .42, "#f4f1e8") if False else None
    return k
def _crane_trolley():
    k = Kit("trolley"); m = "gloss"
    for x in (-1.1, 1.1): rbox(k, (x, .28, 0), (.3, .36, 14.6), YDARK, .03, m)
    for e in (-1, 1): [lathe(k, (x, .2, e * 7), [(-.1, 0), (-.1, .2), (.1, .2), (.1, 0)], "#2b3033", 14, "x", m) for x in (-1.1, 1.1)]
    rbox(k, (0, .5, 0), (2.5, .08, 3.6), "#6f797c", .01, m); lathe(k, (0, .95, 0), [(-1.1, 0), (-1.1, .5), (-1.0, .5), (-1.0, .36), (1.0, .36), (1.0, .5), (1.1, .5), (1.1, 0)], "#59646a", 20, "z", m); rbox(k, (.75, .85, -1.45), (.7, .62, .6), "#2f6f8a", .06, m); rbox(k, (-.75, .85, 1.45), (.7, .7, .5), "#d9d6cc", .05, m)
    if Q < 2: [lathe(k, (0, .95, -1 + i * .12), [(-.05, .37), (0, .4), (.05, .37)], "#33393c", 16, "z") for i in range(1, 17)]
    return k
def _crane_ropes():
    k = Kit("ropes"); [branch(k, (x * .8, -1, z * 1.9), (x * .55, 0, z * .85), .022, "#2b3033", 5, "soft") for x in (-1, 1) for z in (-1, 1)]; return k
def _crane_hook():
    k = Kit("hook"); m = "gloss"; rbox(k, (0, .1, 0), (1.9, .22, 3.9), YELLOW, .03, m); rbox(k, (0, -.02, 0), (.5, .2, 6.0), YELLOW, .03, m); [rbox(k, (0, -.04, e * 2.92), (2.42, .2, .24), YDARK, .03, m) for e in (-1, 1)]
    [lathe(k, (x * .8, .2, z * 1.9), [(0, .14), (.12, .14), (.16, .05)], "#59646a", 12, "y", m) for x in (-1, 1) for z in (-1, 1)]; container(k, 0, -2.66, 0, "#b8472f", 6); return k
MACHINES = {"GantryCrane": _crane, "CraneTrolley": _crane_trolley, "CraneRopes": _crane_ropes, "CraneHook": _crane_hook}
PROPS.update(MACHINES); STREET.update(MACHINES)
