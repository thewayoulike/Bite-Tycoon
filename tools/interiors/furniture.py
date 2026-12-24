"""Furniture and fittings for every room type. Real sizes in metres, front facing -z, standing on y = 0.
'tint' surfaces are near-white cloth or paint; the game colours them per room."""
from goods import *
OAK, WALNUT, BEECH, BRASS, BLACK, STONE, PAINT = "#c79a63", "#7a4f30", "#dcb884", "#c9a55c", "#22272a", "#ece9e2", "#f4f2ec"
def legs(k, w, d, h, r=.022, c=WALNUT, splay=.03, surf="soft", taper=.6): [k.tube([(a * (w / 2 + splay), 0, b * (d / 2 + splay)), (a * w / 2, h, b * d / 2)], [r * taper, r], c, surf, 8) for a in (-1, 1) for b in (-1, 1)]
def cushion(k, x, y, z, w, h, d, c="#ffffff", surf="tint", e=.38, piping=True):
    k.ball(x, y, z, w / 2, h / 2, d / 2, lambda v: mul(c, 1 + .05 * noise.noise(v * 9) - .05 * max(0, 1 - abs(v.y - y) / (h * .2))), surf, 20, 9, e)
def pillow(k, x, y, z, w=.68, h=.17, d=.44, c="#fbf8f0", rx=0, surf="soft", ry=0):
    with k.at(x, y, z, rx=rx, ry=ry):
        n = 10; p = []; f = []
        for s in (-1, 1):
            for j in range(n + 1):
                for i in range(n + 1): a, b = 2 * i / n - 1, 2 * j / n - 1; puff = ((1 - a ** 4) * (1 - b ** 4)) ** .55; pinch = 1 - .07 * (1 - abs(a)) * abs(b) - .0 * a; p.append((a * w / 2 * (1 - .07 * (1 - b * b) * 0 - .05 * (1 - abs(b)) * (abs(a) > .99)), s * h / 2 * puff + .006 * S(a * 5 + b * 7) * puff, b * d / 2 * pinch))
            o = 0 if s < 0 else (n + 1) ** 2; f += [(o + j * (n + 1) + i, o + j * (n + 1) + i + 1, o + (j + 1) * (n + 1) + i + 1, o + (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)]
        k.mesh(p, f, c, surf, None, (0, 0, 0))
def drawerfront(k, x, y, z, w, h, c="#ffffff", surf="tint", pull=BRASS, r=.006): k.box(x, y, z, w, h, .02, c, surf, r); k.box(x, y + h * .28, z - .022, min(.16, w * .35), .012, .014, pull, "metal", .004)
# ---- seating
def sofa(k, w=2.2, seats=3):
    d = .92; k.box(0, .24, .02, w - .1, .2, d - .1, "#f3f3f3", "tint", .05); iw = w - .44
    for g in (-1, 1): k.box(g * (w / 2 - .11), .37, .0, .22, .46, d, "#ffffff", "tint", .08)
    k.box(0, .5, d / 2 - .13, w - .3, .66, .24, "#f6f6f6", "tint", .1)
    for i in range(seats): x = (i - (seats - 1) / 2) * iw / seats; cushion(k, x, .41, -.08, iw / seats * .995, .2, .72); cushion_back(k, x, .63, .2, iw / seats * .98, .46, .2)
    [k.tube([(a * (w / 2 - .16), 0, b * (d / 2 - .1)), (a * (w / 2 - .18), .15, b * (d / 2 - .12))], [.014, .024], WALNUT, "soft", 8) for a in (-1, 1) for b in (-1, 1)]
    pillow(k, -iw / 2 + .2, .64, .02, .42, .16, .42, "#e8dcc4", -72, ry=14); pillow(k, iw / 2 - .2, .64, .03, .42, .16, .42, "#c98a5a", -72, ry=-16); pillow(k, iw / 2 - .46, .61, .0, .36, .14, .34, "#e8dcc4", -70, ry=-6)
def cushion_back(k, x, y, z, w, h, d):
    with k.at(x, y, z, rx=-10): k.ball(0, 0, 0, w / 2, h / 2, d / 2, "#ffffff", "tint", 18, 9, .42)
def armchair(k):
    k.box(0, .25, .0, .7, .16, .68, "#f3f3f3", "tint", .05); cushion(k, 0, .39, -.05, .56, .18, .64)
    with k.at(0, .64, .27, rx=-12): k.box(0, 0, 0, .7, .66, .17, "#ffffff", "tint", .08); k.ball(0, -.02, -.1, .25, .25, .07, "#ffffff", "tint", 16, 8, .5)
    for g in (-1, 1): k.box(g * .34, .47, -.02, .13, .34, .68, "#fafafa", "tint", .06)
    legs(k, .52, .5, .18, .022); pillow(k, 0, .59, .06, .38, .14, .34, "#e8dcc4", -72)
def sidechair(k):   # desk and guest-room chair
    k.box(0, .455, -.01, .47, .09, .46, "#ffffff", "tint", .04)
    with k.at(0, .74, .23, rx=-10):
        n = 9; p = [((2 * i / n - 1) * .225, (j / 5 - .5) * .46, s * .025 - .05 * (2 * i / n - 1) ** 2 + (.0 if j else .01)) for s in (-1, 1) for j in range(6) for i in range(n + 1)]; w_ = n + 1; f = [(o + j * w_ + i, o + j * w_ + i + 1, o + (j + 1) * w_ + i + 1, o + (j + 1) * w_ + i) for o in (0, 6 * w_) for j in range(5) for i in range(n)]; rim = list(range(w_)) + [j * w_ + n for j in range(1, 6)] + [5 * w_ + i for i in range(n - 1, -1, -1)] + [j * w_ for j in range(4, 0, -1)]; f += [(rim[q], rim[(q + 1) % len(rim)], rim[(q + 1) % len(rim)] + 6 * w_, rim[q] + 6 * w_) for q in range(len(rim))]; k.mesh(p, f, "#ffffff", "tint")
    legs(k, .36, .34, .42, .018, WALNUT, .035)
def woodchair(k, c=OAK):
    k.box(0, .45, 0, .43, .035, .42, c, "timber", .012); k.box(0, .478, 0, .38, .03, .37, "#ffffff", "tint", .012); legs(k, .35, .33, .44, .018, c, .025)
    for g in (-1, 1): k.tube([(g * .185, .44, .175), (g * .19, .7, .2), (g * .18, .9, .235)], [.017, .015, .013], c, "soft", 8)
    [k.tube([((i - 4) * .046, y, .2 + (y - .66) * .15 + .028 * (1 - ((i - 4) / 4) ** 2)) for i in range(9)], .0, c) if False else k.mesh([((i - 4) * .046, y + q * .03, .2 + (y - .66) * .15 + .028 * (1 - ((i - 4) / 4) ** 2) + s * .007) for s in (-1, 1) for q in (-1, 1) for i in range(9)], [(i, i + 1, i + 10, i + 9) for i in range(8)] + [(18 + i, 19 + i, 28 + i, 27 + i) for i in range(8)] + [(9 + i, 10 + i, 28 + i, 27 + i) for i in range(8)] + [(i, i + 1, 19 + i, 18 + i) for i in range(8)], c) for y in (.62, .74, .86)]
def officechair(k):
    [k.tube([(0, .09, 0), (C(a) * .27, .06, S(a) * .27)], [.022, .014], BLACK, "gloss", 7) or k.ball(C(a) * .27, .03, S(a) * .27, .026, .03, .02, "#14181a", "gloss", 9, 6) for a in (math.tau * i / 5 for i in range(5))]; k.tube([(0, .08, 0), (0, .43, 0)], .026, SILVER, "metal", 10); k.box(0, .49, -.01, .5, .1, .48, "#ffffff", "tint", .045)
    with k.at(0, .84, .22, rx=-8): k.box(0, 0, 0, .45, .56, .07, "#ffffff", "tint", .034); k.box(0, -.3, .05, .06, .3, .03, BLACK, "gloss", .01)
    [k.box(g * .28, .68, 0, .05, .03, .26, BLACK, "soft", .014) or k.tube([(g * .24, .47, .02), (g * .29, .5, .02), (g * .285, .67, .02)], .013, BLACK, "gloss", 7) for g in (-1, 1)]
def stool(k): k.lathe(0, 0, [(.16, .7), (.17, .715), (.17, .745), (.14, .765), (.0005, .765)], "#ffffff", "tint", 22); [k.tube([(C(a) * .19, 0, S(a) * .19), (C(a) * .11, .7, S(a) * .11)], .013, BLACK, "metal", 7) for a in (math.pi / 4 + math.tau * i / 4 for i in range(4))]; k.tube([(C(t) * .16, .26, S(t) * .16) for t in (math.tau * i / 20 for i in range(21))], .009, BRASS, "metal", 6, False)
def barberchair(k):
    k.lathe(0, 0, [(.29, 0), (.3, .02), (.27, .045), (.06, .06), (.05, .3), (.08, .32), (.08, .36)], SILVER, "metal", 28); k.box(0, .43, -.01, .56, .15, .54, "#ffffff", "tint", .05)
    with k.at(0, .77, .27, rx=-12): k.box(0, 0, 0, .52, .56, .12, "#ffffff", "tint", .05); [k.box(0, y, -.062, .46, .008, .006, "#d0d0d0", "tint") for y in (-.12, .02, .16)]; k.box(0, .39, -.0, .3, .16, .1, "#ffffff", "tint", .045); k.box(0, .3, .03, .04, .16, .02, SILVER, "metal")
    [k.box(g * .32, .64, -.03, .08, .06, .44, "#ffffff", "tint", .028) or k.tube([(g * .29, .42, .12), (g * .33, .48, .12), (g * .33, .62, .1)], .016, SILVER, "metal", 8) or k.tube([(g * .29, .42, -.14), (g * .33, .48, -.14), (g * .33, .62, -.14)], .016, SILVER, "metal", 8) for g in (-1, 1)]
    [k.tube([(g * .12, .38, -.24), (g * .12, .17, -.46)], .014, SILVER, "metal", 7) for g in (-1, 1)]; k.box(0, .15, -.47, .36, .03, .18, SILVER, "metal", .008); k.box(0, .168, -.47, .3, .006, .13, BLACK)
# ---- tables and storage
def table(k, w=1.4, d=.85, h=.75, c=OAK): k.box(0, h - .018, 0, w, .036, d, c, "timber", .012); [k.box(0, h - .07, b * (d / 2 - .06), w - .2, .07, .02, c, "timber") for b in (-1, 1)]; [k.box(a * (w / 2 - .06), h - .07, 0, .02, .07, d - .2, c, "timber") for a in (-1, 1)]; [k.tube([(a * (w / 2 - .05), 0, b * (d / 2 - .05)), (a * (w / 2 - .065), h - .04, b * (d / 2 - .065))], [.018, .031], c, "soft", 10) for a in (-1, 1) for b in (-1, 1)]
def desk(k, w=1.4, d=.7): h = .75; k.box(0, h - .02, 0, w, .04, d, WALNUT, "timber", .01); [k.tube([(a * (w / 2 - .05), 0, b * (d / 2 - .05)), (a * (w / 2 - .05), h - .04, b * (d / 2 - .05))], .017, BRASS, "metal", 8) for a in (-1, 1) for b in (-1, 1)]; k.box(0, h - .1, .0, w - .1, .12, d - .06, WALNUT, "timber"); [drawerfront(k, (i - 1) * (w - .12) / 3, h - .1, -d / 2 + .025, (w - .16) / 3, .1, WALNUT, "timber") for i in range(3)]
def coffeetable(k, w=1.1, d=.65, top=OAK, surf="timber"):
    h = .42; o = [(w / 2 * spow(C(t), .55), d / 2 * spow(S(t), .55)) for t in (math.tau * i / 32 for i in range(32))]; k.slab(o, h - .035, h, top, surf); k.slab([(a * .84, b * .8) for a, b in o], .13, .15, top, surf); legs(k, w * .68, d * .6, h - .03, .02, WALNUT if surf == "timber" else BRASS, .05, "soft" if surf == "timber" else "metal")
def coffeedressing(k): k.box(-.16, .012, 0, .24, .02, .3, "#f3ecd9"); k.decal(-.16, .0225, 0, .23, .29, CELL["paper0"], "U"); k.box(-.16, .034, .01, .2, .018, .26, "#2f4a5f"); k.decal(-.16, .0435, .01, .19, .25, CELL["art1"], "U"); mug(k, .15, "#e8e2d2", -.08); k.lathe(.2, .12, [(.03, 0), (.045, .03), (.03, .1), (.022, .12)], "#5f8f8a", "gloss", 16); [k.tube([(.2, .1, .12), (.2 + C(a) * .05, .28 + .03 * (i % 3), .12 + S(a) * .05)], .002, "#8a7a55", "soft", 4) or k.ball(.2 + C(a) * .05, .29 + .03 * (i % 3), .12 + S(a) * .05, .011, .02, .011, "#e6d3a8", n=6, m=5) for i, a in enumerate((0, 1.3, 2.6, 3.9, 5.2))]
def nightstand(k):
    k.box(0, .33, 0, .48, .4, .4, WALNUT, "timber", .01); [drawerfront(k, 0, y, -.205, .44, .17, "#ffffff", "tint") for y in (.235, .425)]; legs(k, .38, .3, .14, .018); lamp(k, .02, .53, .04); k.box(-.13, .54, -.09, .11, .02, .16, "#2f4a5f"); k.decal(-.13, .5505, -.09, .1, .15, CELL["cover0"], "U"); k.lathe(.15, -.11, [(.026, .53), (.029, .62), (.027, .62), (.024, .54)], "#dfeef2", "gloss", 14)
def lamp(k, x=0, y=0, z=0, s=1): k.lathe(x, z, [(.05 * s, y), (.052 * s, y + .01), (.03 * s, y + .03 * s), (.055 * s, y + .1 * s), (.045 * s, y + .17 * s), (.012, y + .21 * s), (.01, y + .28 * s)], "#8fa8a0", "gloss", 20); k.lathe(x, z, [(.13 * s, y + .24 * s), (.095 * s, y + .44 * s)], "#ffe9c0", "lit", 24, cap=False); [k.lathe(x, z, [(r * s, y + q * s - .003), (r * s + .001, y + q * s + .003)], BRASS, "metal", 24, cap=False) for r, q in ((.131, .242), (.096, .438))]
def floorlamp(k): k.lathe(0, 0, [(.14, 0), (.145, .012), (.14, .022), (.012, .03), (.011, 1.4)], BRASS, "metal", 24); k.lathe(0, 0, [(.21, 1.3), (.15, 1.6)], "#ffe9c0", "lit", 28, cap=False)
def wardrobe(k, w=1.6, h=2.15, d=.6):
    k.box(0, h / 2 + .03, .01, w, h - .06, d - .02, WALNUT, "timber", .008); k.box(0, .03, .03, w - .06, .06, d - .1, BLACK); n = 3
    for i in range(n): x = (i - 1) * w / n; k.box(x, h / 2 + .03, -d / 2 + .002, w / n - .012, h - .1, .022, OAK if i != 1 else "#d8dfe0", "timber" if i != 1 else "metal", .005); k.tube([(x + (.2 if i == 0 else -.2), .95, -d / 2 - .028), (x + (.2 if i == 0 else -.2), 1.25, -d / 2 - .028)], .007, BRASS, "metal", 7)
    k.box(0, h + .015, 0, w + .03, .03, d + .02, WALNUT, "timber", .008)
def dresser(k, w=1.2): k.box(0, .47, 0, w, .7, .46, WALNUT, "timber", .01); [drawerfront(k, (a - .5) * w / 2 * .98, .25 + b * .22, -.235, w / 2 - .02, .205, "#ffffff", "tint") for a in (0, 1) for b in range(3)]; legs(k, w - .16, .34, .13, .02)
def tvunit(k): dresser_(k); tv_(k)
def dresser_(k): k.box(0, .3, 0, 1.6, .34, .42, WALNUT, "timber", .01); [k.box((i - 1) * .53, .3, -.213, .51, .3, .014, "#ffffff", "tint", .005) for i in range(3)]; legs(k, 1.4, .3, .14, .018)
def tv_(k):
    with k.at(0, .47, .02): tv(k, 1.15)
def bookcase(k, w=.95, h=1.85, d=.32):
    [k.box(g * w / 2, h / 2, 0, .03, h, d, OAK, "timber") for g in (-1, 1)]; k.box(0, h / 2, d / 2 - .008, w, h, .012, OAK, "timber"); ys = [.06 + i * (h - .08) / 5 for i in range(6)]; [k.box(0, y, 0, w, .026, d, OAK, "timber") for y in ys]
    for i in range(5):
        with k.at(-.2 if i % 2 else .2, ys[i] + .013, .02): books(k, i, .46, .25, .2)
        with k.at(.26 if i % 2 else -.26, ys[i] + .013, .0): (bookstack(k, 3), vase(k, .1), k.box(0, .09, .02, .14, .18, .015, WALNUT) or k.decal(0, .09, .0115, .12, .16, CELL["art1"]), cactus(k), bookstack(k, 2))[i if i != 0 else 0]
def vase(k, x=0, c="#c86a4a"): k.lathe(x, 0, [(.035, 0), (.055, .05), (.05, .1), (.022, .15), (.028, .175), (.022, .175)], c, "gloss", 20)
def cactus(k): k.lathe(0, 0, [(.035, 0), (.045, .07), (.04, .07), (.0005, .064)], "#c9764a", "soft", 16); k.lathe(0, 0, [(.02, .064), (.03, .1), (.028, .15), (.012, .18), (.0005, .184)], lambda v: mul("#4f8a5a", 1 + .3 * S(math.atan2(v.z, v.x) * 9)), "soft", 18); bloom(k, .008, .184, 0, .014, "#e2697c", 1)
def bed(k, w, lux=False):
    L = 2.12; h = .3; k.box(0, h / 2 + .06, 0, w, h - .06, L, WALNUT if not lux else "#ffffff", "timber" if not lux else "tint", .02); legs(k, w - .16, L - .2, .1, .024, WALNUT, 0); k.box(0, .4, .0, w - .03, .22, L - .06, "#f7f3ea", r=.06)
    # duvet: a soft sheet that hangs over both sides and the foot, with folds.
    n, m = 22, 20; p = []
    for j in range(m + 1):
        t = j / m; zz = .42 - t * (L * .5 + .42 + .22)
        for i in range(n + 1):
            a = 2 * i / n - 1; xx = a * (w / 2 + .27); over = max(0, abs(xx) - w / 2 + .015); foot = max(0, -zz - L / 2 + .02); y = .56 + .02 * S(xx * 9 + zz * 5) + .014 * S(zz * 13 - xx * 6)
            X = math.copysign(min(abs(xx), w / 2 + .035 + .014 * S(zz * 15)), xx) if over else xx; Z = max(zz, -L / 2 - .045 - .012 * S(xx * 14)) if foot else zz; y -= over * 1.02 + (foot * 1.1 if foot else 0) - (.03 if over or foot else 0) * 0; p.append((X, max(.12, y), Z))
    k.mesh(p, [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(m) for i in range(n)], lambda v: mul("#ffffff", 1 + .06 * S(v.x * 9 + v.z * 5)), "tint")
    k.box(0, .572, .4, w + .05, .04, .24, "#fbf8f0", r=.018); two = w > 1.3
    for x in ((-w * .245, w * .245) if two else (0,)): pillow(k, x, .64, .83, min(.72, w * .47 if two else .78), .19, .48, "#fbf8f0", -24); pillow(k, x, .68, .66, min(.66, w * .44 if two else .7), .16, .42, "#ffffff", -38, "tint")
    if two: pillow(k, 0, .69, .52, .5, .14, .28, "#d8b98a", -46)
    # throw across the foot of the bed
    q = []; [q.append((math.copysign(min(abs(xx), w / 2 + .052), xx), max(.2, .595 + .012 * S(xx * 9 + zz * 7) - max(0, abs(xx) - w / 2) * 1.05), zz)) for zz in (-.86, -.76, -.62, -.48, -.42) for xx in ((2 * i / 18 - 1) * (w / 2 + .3) for i in range(19))]; k.mesh(q, [(j * 19 + i, j * 19 + i + 1, (j + 1) * 19 + i + 1, (j + 1) * 19 + i) for j in range(4) for i in range(18)], "#c9a877" if lux else "#d9cdb8")
    H = 1.18 if lux else 1.0
    if lux: k.box(0, H / 2, L / 2 + .06, w + .22, H, .1, "#ffffff", "tint", .04); [k.box((i - 2.5) * (w + .16) / 6, H * .64, L / 2 + .002, (w + .16) / 6 - .012, H * .6, .05, "#ffffff", "tint", .022) for i in range(6)]
    else: k.box(0, H * .5, L / 2 + .035, w + .08, H, .045, WALNUT, "timber", .015); k.box(0, .74, L / 2 + .0, w - .1, .36, .07, "#ffffff", "tint", .03)
def rugk(k, n, w=2, d=1.4): k.box(0, .006, 0, w, .012, d, ("#a8453a", "#d9d3c4", "#2f5359", "#c9b08a")[n]); k.decal(0, .0128, 0, w, d, CELL[f"rug{n}"], "U"); [k.box(g * (w / 2 + .025), .004, (i - 17) * d / 35, .05, .005, .012, "#efe6d2") for g in (-1, 1) for i in range(35)]
def art(k, n, w=.7, h=.7): k.box(0, 0, 0, w + .05, h + .05, .03, (WALNUT, BLACK, OAK, BRASS)[n % 4], "timber" if n % 4 in (0, 2) else "metal", .004); k.box(0, 0, -.0155, w, h, .002, "#fbf8f0"); k.decal(0, 0, -.0172, w * .82, h * .82, CELL[f"art{n}"])
def plantpot(k, r=.16, h=.3, c=STONE): k.lathe(0, 0, [(r * .72, 0), (r, h), (r * .92, h), (r * .88, h * .88), (.0005, h * .88)], c, "gloss", 24); k.lathe(0, 0, [(r * .88, h * .89), (.0005, h * .91)], "#3a2a1f", "soft", 14, cap=False)
def bigleaf(k, base, tip, w, c, droop=.1, slits=False):
    b, t = Vector(base), Vector(tip); a = t - b; s = a.cross(Vector((0, 1, 0))); s = (s if s.length > .01 else Vector((1, 0, 0))).normalized(); p = []; prof = (.12, .75, 1, .85, .5, .0); m = len(prof)
    for j, q in enumerate(prof): u = j / (m - 1); mid = b + a * u + Vector((0, -droop * u * u, 0)); p += [mid - s * w * q + Vector((0, w * .28 * q, 0)), mid, mid + s * w * q + Vector((0, w * .28 * q, 0))]
    k.mesh(p, [(j * 3 + i, j * 3 + i + 1, j * 3 + i + 4, j * 3 + i + 3) for j in range(m - 1) for i in range(2)], lambda v: mix(mul(c, .75), mul(c, 1.35), (v - b).dot(a) / a.length_squared), "leaf")
def fiddle(k):
    plantpot(k, .19, .34, "#e4dfd4"); k.tube([(0, .28, 0), (.03, .7, .01), (-.02, 1.1, .02), (.02, 1.5, 0)], [.02, .017, .013, .008], "#6b4e35", "soft", 8); k.tube([(.02, .75, .01), (.16, 1.05, .08), (.2, 1.3, .1)], [.012, .009, .006], "#6b4e35", "soft", 7)
    for i in range(26): a = i * 2.4; y = .72 + i * .033; o = (.02, y, 0) if i % 3 else (.17, min(1.3, y), .08); q = .2 + .05 * S(i * 5); bigleaf(k, o, (o[0] + C(a) * q, o[1] + .15, o[2] + S(a) * q), .072, ("#3f6f3a", "#4f8544", "#5f9650")[i % 3], .05)
def monstera(k):
    plantpot(k, .2, .32, "#c9764a")
    for i in range(15): a = i * 2.4; r = .22 + .2 * (i / 15); y = 1.0 - .5 * (i / 15); o = (C(a) * r * .75, y, S(a) * r * .75); k.tube([(0, .28, 0), (o[0] * .5, y * .75, o[2] * .5), o], [.008, .007, .005], "#5f8f45", "soft", 6); bigleaf(k, o, (C(a) * (r + .2), y + .02, S(a) * (r + .2)), .13, ("#2f6b3a", "#3f7f45", "#568f4a")[i % 3], .12)
def snakeplant(k, c="#ece9e2"):
    plantpot(k, .15, .27, c)
    for i in range(14): a = i * 2.4; r = .1 * math.sqrt(i / 14); h = .45 + .32 * ((i * 7) % 5) / 5; x, z = C(a) * r, S(a) * r; s = Vector((-S(a), 0, C(a))) * .032; o = Vector((x, .24, z)); d = Vector((C(a) * .1, 0, S(a) * .1)); p = []; [p.extend((o + d * t + Vector((0, h * t, 0)) - s * w, o + d * t + Vector((0, h * t, 0)) + d * .08, o + d * t + Vector((0, h * t, 0)) + s * w)) for t, w in ((0, .7), (.35, 1), (.75, .8), (1, .02))]; k.mesh(p, [(j * 3 + q, j * 3 + q + 1, j * 3 + q + 4, j * 3 + q + 3) for j in range(3) for q in range(2)], lambda v: mix("#d8cf7a", "#3f6f4a", .75 + .5 * S(v.y * 60 + v.x * 20)), "leaf")
def flowervase(k): k.lathe(0, 0, [(.05, 0), (.07, .06), (.06, .14), (.036, .2), (.044, .23), (.038, .23)], "#dfe9ec", "gloss", 22); 
def lobbyflowers(k):
    flowervase(k)
    with k.at(0, .06, 0, s=1.5): bouquet(k, ("#f3e6ea", "#e79aac", "#e8c25a"), .3, wrap=False)
def shrubbox(k, w=1.6, d=.8):
    k.box(0, .28, 0, w, .56, d, "#e9e5da", "gloss", .02); k.box(0, .5, 0, w + .03, .04, d + .03, BRASS, "metal", .006); k.box(0, .555, 0, w - .08, .02, d - .08, "#3a2a1f")
    for i in range(int(w / .2)): x = -w / 2 + .14 + i * (w - .28) / max(1, int(w / .2) - 1); [bigleaf(k, (x, .56, .08 * S(i * 3)), (x + C(a) * .24, .86 + .14 * S(i * 2 + q), .08 * S(i * 3) + S(a) * .24), .055, ("#3f7a3a", "#5a9348", "#2f6b45")[(i + q) % 3], .08) for q, a in enumerate(i + math.tau * z / 7 for z in range(7))]; bloom(k, x + .05, .9 + .05 * S(i * 5), .14 * C(i * 4), .06, ("#e8899c", "#f3d26a", "#f6f0e6", "#b58ad0")[i % 4], i % 3)
# ---- bathrooms and kitchens
def vanity(k, w=1.3):
    k.box(0, .52, .02, w, .5, .5, "#ffffff", "tint", .008); [drawerfront(k, (a - .5) * w / 2, .4 + b * .24, -.24, w / 2 - .015, .22, "#ffffff", "tint") for a in (0, 1) for b in (0, 1)]; k.box(0, .785, 0, w + .03, .03, .55, STONE, "gloss", .008); k.lathe(0, 0, [(.12, .8), (.2, .87), (.215, .9), (.2, .9), (.1, .83), (.0005, .825)], "#ffffff", "gloss", 28)
    k.tube([(0, .8, .22), (0, 1.02, .22), (0, 1.06, .17), (0, 1.03, .08)], .012, SILVER, "metal", 9); k.box(0, 1.55, .262, w * .85, .95, .02, BRASS, "metal", .008); k.box(0, 1.55, .249, w * .81, .91, .006, "#cfdde2", "metal"); k.box(0, 2.1, .23, w * .5, .04, .06, "#fff0d0", "lit")
    with k.at(-w * .36, .8, .02, s=.8): pump(k, CELL["p:soap"], "#9fd0c0")
    with k.at(w * .34, .8, .06): folded(k, "#e6d8c0", None, 2, .22, .16, .03)
def toilet(k): k.box(0, .56, .26, .4, .36, .17, "#fbfbf8", "gloss", .03); k.box(0, .75, .26, .42, .03, .19, "#ffffff", "gloss", .012); k.lathe(0, 0, [(.11, 0), (.12, .02), (.1, .2), (.19, .36), (.2, .4), (.0005, .4)], "#fbfbf8", "gloss", 24); k.box(0, .2, .13, .2, .36, .26, "#fbfbf8", "gloss", .04); k.ball(0, .42, -.02, .2, .022, .24, "#ffffff", "gloss", 22, 6, .85); k.box(.1, .768, .26, .05, .008, .03, SILVER, "metal")
def shower(k, w=1.0): k.box(0, .04, 0, w, .08, .9, "#fbfbf8", "gloss", .02); k.box(0, .085, 0, .1, .006, .1, SILVER, "metal"); k.box(0, 1.1, -.44, w, 2.0, .01, "#ffffff", "clear"); [k.box(g * w / 2, 1.1, -.44, .025, 2.05, .03, SILVER, "metal") for g in (-1, 1)]; k.box(0, 2.12, -.44, w, .03, .03, SILVER, "metal"); k.tube([(0, .9, .42), (0, 2.0, .42), (0, 2.08, .34), (0, 2.05, .2)], .012, SILVER, "metal", 8); k.lathe(0, .2, [(.1, 2.02), (.1, 2.035), (.012, 2.05)], SILVER, "metal", 22); k.box(0, 1.05, .41, .2, .05, .04, SILVER, "metal", .01); [k.box(g * .3, 1.12, .4, .18, .02, .1, SILVER, "metal") for g in (1,)]
def towelrail(k): [k.tube([(g * .3, 1.2, .0), (g * .3, 1.2, -.08)], .009, SILVER, "metal", 7) for g in (-1, 1)]; k.tube([(-.32, 1.2, -.08), (.32, 1.2, -.08)], .009, SILVER, "metal", 8); [k.box(x, .98, -.08, .27, .48, .035, c, r=.014) for x, c in ((-.15, "#e6d8c0"), (.15, "#8fb0a8"))]
def bathmat(k): k.box(0, .012, 0, .75, .024, .5, "#dfe6e2", r=.01); [k.box(0, .025, (i - 5) * .045, .7, .006, .02, "#cdd8d3", r=.002) for i in range(11)]
def kitchen(k, w=3.1):
    """Base units with drawers, sink, hob and oven; wall cupboards, hood and everyday clutter. Back at z = +.3."""
    k.box(0, .05, .04, w, .1, .5, BLACK); k.box(0, .48, .02, w, .78, .56, "#ffffff", "tint"); k.box(0, .89, -.005, w + .02, .04, .63, STONE, "gloss", .008); k.box(0, 1.22, .292, w, .62, .016, "#dfe7e4", "gloss"); [k.box(0, 1.0 + i * .1, .283, w, .004, .003, "#b9c6c2") for i in range(5)]; [k.box(-w / 2 + .1 + i * .2, 1.22, .283, .004, .6, .003, "#b9c6c2") for i in range(int(w / .2))]
    n = 5; u = w / n
    for i in range(n):
        x = (i - 2) * u
        if i == 3: k.box(x, .47, -.262, u - .012, .6, .02, "#15191c", "gloss", .004); k.box(x, .45, -.274, u * .72, .32, .003, "#3a3f42", "gloss"); k.tube([(x - u * .36, .7, -.295), (x + u * .36, .7, -.295)], .009, SILVER, "metal", 7); [k.lathe(x + (q - 1.5) * .09, -.0, [(.0001, .0)], SILVER) if False else k.ball(x + (q - 1.5) * .1, .8, -.27, .016, .016, .014, SILVER, "metal", 10, 6) for q in range(4)]
        elif i % 2: [drawerfront(k, x, .2 + b * .255, -.262, u - .012, .245, "#ffffff", "tint") for b in range(3)]
        else: k.box(x, .48, -.262, u - .012, .76, .02, "#ffffff", "tint", .005); k.box(x + u * .3, .74, -.28, .012, .14, .014, BRASS, "metal", .004)
    x = u; k.box(x, .913, 0, .58, .008, .5, "#15191c", "gloss", .003); [k.tube([(x + a + C(t) * r, .918, b + S(t) * r) for t in (math.tau * i / 18 for i in range(19))], .003, "#5a6266", "metal", 5, False) for a, b, r in ((-.14, -.11, .075), (.14, -.11, .09), (-.14, .12, .09), (.14, .12, .075))]
    with k.at(x - .14, .918, .12): pot(k)
    with k.at(x + .14, .918, -.11): pan(k)
    x = -u; k.box(x, .912, -.0, .56, .006, .42, SILVER, "metal", .003); k.box(x, .908, -.01, .46, .012, .32, "#7d868a", "metal"); k.tube([(x, .91, .2), (x, 1.18, .2), (x, 1.25, .12), (x, 1.2, .02)], .013, SILVER, "metal", 9)
    k.box(0, 1.92, .13, w, .66, .33, "#ffffff", "tint", .005); [k.box((i - 2) * u, 1.92, -.04, u - .01, .64, .018, "#ffffff", "tint", .005) or k.box((i - 2) * u + u * .32, 1.68, -.056, .012, .12, .012, BRASS, "metal", .003) for i in range(n) if i != 3]; k.box(u, 1.72, -.04, u, .28, .36, SILVER, "metal", .01); k.box(0, 1.583, .1, w * .95, .012, .03, "#ffeabf", "lit")
    with k.at(-2 * u + .02, .91, .12): kettle(k)
    with k.at(-2 * u + .28, .91, .14): toaster(k)
    with k.at(0, .91, .16): [k.lathe((i - 1) * .1, 0, [(.04, 0), (.042, .12 + .03 * i), (.042, .13 + .03 * i), (.0005, .14 + .03 * i)], ("#e8e2d2", "#c86a4a", "#5f8f8a")[i], "gloss", 16) for i in range(3)]
    with k.at(2 * u, .91, -.02): k.box(0, .012, 0, .34, .022, .24, OAK, "timber", .006); [k.lathe(.0 + .05 * a, .02 * b, [(.0005, .023), (.03, .023), (.03, .03), (.0005, .032)], "#cf2a18", "gloss", 12) for a, b in ((-1, 1), (0, 0))]; k.box(.1, .026, 0, .022, .003, .19, SILVER, "metal")
    with k.at(2 * u + .02, .91, .2): [bottle(k, CELL[c], q, "#22301c", .024, .2, .009, x=a) for a, c, q in ((-.07, "p:olive_oil", "#5f6b22"), (0, "p:cooking_oil", "#ecc03a"))]
def pot(k, c=SILVER, lid=True, r=.1): k.lathe(0, 0, [(r * .95, 0), (r, .01), (r, .13), (r * 1.03, .135), (r * .96, .135)] + ([(r * .9, .145), (.0005, .16)] if lid else [(r * .95, .02), (.0005, .02)]), c, "metal", 24); [k.tube([(g * r, .1, -.03), (g * (r + .035), .105, 0), (g * r, .1, .03)], .006, BLACK, "gloss", 6) for g in (-1, 1)]; lid and k.ball(0, .172, 0, .016, .013, .016, BLACK, "gloss", 9, 6)
def pan(k, fill=True): k.lathe(0, 0, [(.095, 0), (.125, .04), (.12, .04), (.092, .006), (.0005, .006)], "#24282a", "metal", 26); k.tube([(.12, .035, 0), (.3, .06, 0)], [.009, .013], "#14181a", "gloss", 8); fill and [k.ball(C(a) * .042, .011, S(a) * .042, .034, .005, .03, "#fbf8ee", "gloss", 12, 5, wob=.3) or k.ball(C(a) * .042, .017, S(a) * .042, .013, .007, .013, "#f2ae1e", "gloss", 10, 5) for a in (0, 2.8)]
def tablesetting(k): plate(k, .12); cutlery(k, .15); k.box(-.21, .004, .0, .075, .006, .2, "#c86a4a", r=.002); wineglass(k, .15, -.13)
def condiments(k): k.lathe(-.035, 0, [(.018, 0), (.02, .06), (.016, .068)], "#ffffff", "gloss", 12); k.lathe(-.035, 0, [(.017, .066), (.017, .082), (.0005, .088)], SILVER, "metal", 12); k.lathe(.02, 0, [(.018, 0), (.02, .06), (.016, .068)], "#3a2a22", "gloss", 12); k.lathe(.02, 0, [(.017, .066), (.017, .082), (.0005, .088)], SILVER, "metal", 12); bottle(k, CELL["p:cola"], "#a8261c", "#ffffff", .026, .17, .009, x=.085, label=(.25, .6)); k.box(0, .05, .05, .16, .1, .035, WALNUT, "timber"); [k.box((i - 3) * .02, .08, .05, .012, .11, .024, "#fbf8f0") for i in range(7)]
def candlelight(k): k.lathe(0, 0, [(.035, 0), (.042, .07), (.039, .07), (.033, .01), (.0005, .01)], "#f0c58a", "lit", 16); 
def menucard(k): 
    with k.at(0, 0, 0, rx=12): k.box(0, .11, 0, .15, .22, .006, WALNUT); k.decal(0, .11, -.004, .14, .21, CELL["screen7"]); k.decal(0, .11, .004, .14, .21, CELL["screen7"], "B")
def espresso(k):
    k.box(0, .27, .04, .74, .42, .44, "#a8261f", "gloss", .03); k.box(0, .49, .03, .7, .03, .42, SILVER, "metal", .008); k.box(0, .06, -.02, .76, .05, .56, SILVER, "metal", .01); k.box(0, .088, -.17, .62, .006, .2, "#3a4044", "metal"); k.box(0, .4, -.195, .7, .15, .06, SILVER, "metal", .02); [k.box(g * .33, .03, b * .2, .04, .06, .04, INK) for g in (-1, 1) for b in (-1, 1)]
    for x in (-.17, .17): k.lathe(x, -.2, [(.042, .29), (.045, .345), (.03, .35)], SILVER, "metal", 18); k.lathe(x, -.2, [(.02, .245), (.036, .26), (.036, .292)], "#8d9598", "metal", 16); k.tube([(x, .27, -.24), (x, .262, -.38)], [.011, .015], "#1b1512", "gloss", 8); k.lathe(x, -.2, [(.018, .092), (.03, .15), (.027, .15), (.0005, .14)], "#ffffff", "gloss", 14)
    [k.tube([(g * .3, .36, -.22), (g * .32, .28, -.27), (g * .31, .14, -.25)], .006, SILVER, "metal", 7) for g in (-1, 1)]; k.lathe(0, -.226, [(.0005, .4)], SILVER) if False else k.ball(0, .41, -.226, .034, .034, .006, "#ffffff", "gloss", 16, 6); [k.box((i - 2) * .05 - .0 + (.12 if i > 2 else -.12) * 0 + .0, .345, -.226, .02, .02, .004, ("#4fc06a", "#ffffff", "#ffffff", "#ffffff", "#f6b52a")[i], "lit" if i in (0, 4) else "gloss") for i in range(5)]
    [k.lathe((a - 3) * .09, .02 + (b - .5) * .1, [(.022, .505), (.034, .56), (.031, .56), (.0005, .54)], "#fbf8f0", "gloss", 12) for a in range(7) for b in (0, 1)]
def grinder(k): k.box(0, .15, 0, .18, .3, .22, BLACK, "gloss", .02); k.lathe(0, 0, [(.04, .3), (.1, .44), (.1, .52), (.0005, .53)], "#ffffff", "clear", 18); k.lathe(0, 0, [(.038, .305), (.085, .42), (.0005, .43)], "#4a2a18", "soft", 16); k.box(0, .12, -.13, .08, .03, .08, SILVER, "metal", .006)
def cakecase(k, w=1.8):
    """Glazed counter display with real cakes, pastries and bread."""
    k.box(0, .3, 0, w, .6, .75, "#ffffff", "tint", .012); k.box(0, .06, -.0, w + .01, .12, .72, BLACK); k.box(0, .62, 0, w + .02, .04, .78, STONE, "gloss", .006); k.box(0, .98, .0, w - .06, .014, .5, "#ffffff", "clear"); k.box(0, 1.29, .06, w, .03, .56, STONE, "gloss", .006); k.box(0, .96, -.33, w, .64, .01, "#ffffff", "clear"); [k.box(g * w / 2, .96, -.0, .02, .66, .68, "#ffffff", "clear") for g in (-1, 1)]; k.box(0, 1.265, -.1, w - .1, .015, .03, "#fff0cf", "lit"); [k.box(g * w / 2, .96, -.335, .025, .66, .025, SILVER, "metal") for g in (-1, 1)]
    for i, f in enumerate((lambda: cake(k, r=.12), lambda: cake(k, r=.12, body="#f0dfb8", ice="#f6e3e6"), lambda: cake(k, r=.12, body="#8a2f2a", ice="#fbf5e6"), lambda: [slice_(k, (a - 1) * .1, 0, 0, ("#5a3220", "#f0dfb8", "#8a2f2a")[a], ("#3b1f14", "#f6e3e6", "#fbf5e6")[a]) for a in range(3)])):
        with k.at((i - 1.5) * w / 4.3, .64, -.05): k.lathe(0, 0, [(.05, 0), (.05, .004), (.012, .01), (.012, .03), (.15, .036), (.15, .042), (.0005, .042)], "#f4f1ea", "gloss", 24)
        with k.at((i - 1.5) * w / 4.3, .682, -.05): f()
    for i in range(4):
        with k.at((i - 1.5) * w / 4.3, .99, .0):
            k.box(0, .006, 0, .36, .012, .3, OAK, "timber"); [(croissant(k, (a - 1) * .11, .012, (b - .5) * .12, 10 * a), None) if i == 0 else muffin(k, (a - 1) * .1, .012, (b - .5) * .11) if i == 1 else donut(k, (a - 1) * .11, .03, (b - .5) * .12, ("#e58aa6", "#5a3220", "#f6ead2")[(a + b) % 3]) if i == 2 else bagel(k, (a - 1) * .11, .032, (b - .5) * .12) for a in range(3) for b in (0, 1)]
def breadrack(k, w=1.5):
    [k.box(g * w / 2, .95, 0, .04, 1.9, .5, OAK, "timber") for g in (-1, 1)]; k.box(0, .95, .24, w, 1.9, .02, WALNUT, "timber")
    for j in range(4):
        y = .35 + j * .42
        with k.at(0, y, 0, rx=-12): k.box(0, 0, 0, w - .04, .02, .46, OAK, "timber"); k.box(0, .03, -.225, w - .04, .05, .015, OAK, "timber"); pass
        for i in range(5):
            with k.at((i - 2) * w / 5.3, y + .012, 0, rx=-12): (boule(k) if (i + j) % 2 else tin(k)) if j in (1, 3) else [bagel(k, 0, .03, z) for z in (-.1, .02, .13)] if j == 0 and i % 2 else [bun(k, x, 0, z, .045) for x in (-.05, .05) for z in (-.11, 0, .11)] if j == 0 else baguette_(k)
def baguette_(k):
    with k.at(0, 0, 0, ry=90): baguette(k, 0, -.045, .03, .42); baguette(k, 0, .045, .03, .42)
def icecreamcase(k, w=1.8):
    k.box(0, .42, 0, w, .84, .8, "#ffffff", "tint", .02); k.box(0, .06, 0, w + .01, .12, .76, BLACK); k.box(0, .86, 0, w + .02, .04, .82, STONE, "gloss", .006); fl = ("#f6e4b8", "#e79aac", "#6b3d24", "#b8dcb0", "#fbf7ec", "#e8a03a", "#a88ac8", "#c84a5a", "#d8c0a0", "#8fcfd8")
    for i in range(10): x, z = (i % 5 - 2) * w / 5.3, (i // 5 - .5) * .32; k.box(x, .9, z, w / 5.6, .06, .28, SILVER, "metal", .01); k.ball(x, .935, z, w / 12.2, .045, .12, (lambda v, c=fl[i]: mul(c, 1 + noise.noise(v * 90) * .35)), "soft", 16, 7, .6, .22); k.tube([(x + .05, .95, z), (x + .1, 1.05, z + .05)], .007, SILVER, "metal", 6)
    k.box(0, 1.08, -.41, w, .4, .01, "#ffffff", "clear"); k.box(0, 1.28, -.2, w, .012, .42, "#ffffff", "clear"); [k.lathe(w / 2 - .16 + (a % 2) * .1, .3, [(.0005, 1.0 + a * .025), (.035, 1.14 + a * .025), (.032, 1.14 + a * .025)], "#d9a052", "soft", 12) for a in range(5)] if False else None
def range_(k, w=1.1):   # restaurant cooker
    k.box(0, .44, 0, w, .8, .75, SILVER, "metal", .01); k.box(0, .88, 0, w + .01, .04, .78, "#8d9598", "metal"); k.box(0, 1.02, .37, w, .26, .03, SILVER, "metal"); [k.box(g * w * .25, .4, -.385, w * .46, .5, .02, "#9aa2a6", "metal", .006) or k.box(g * w * .25, .42, -.397, w * .3, .22, .004, "#1b1f22", "gloss") or k.tube([(g * w * .25 - .18, .62, -.42), (g * w * .25 + .18, .62, -.42)], .01, "#dfe4e6", "metal", 7) for g in (-1, 1)]; [k.ball((i - 2.5) * w / 6.6, .76, -.385, .022, .022, .018, "#c8392c", "gloss", 10, 6) for i in range(6)]
    for i in range(6): x, z = (i % 3 - 1) * w / 3.2, (i // 3 - .5) * .36; k.box(x, .91, z, .28, .02, .02, INK, "metal"); k.box(x, .91, z, .02, .02, .28, INK, "metal"); k.lathe(x, z, [(.05, .9), (.05, .915), (.0005, .916)], "#3a3f42", "metal", 14); k.tube([(x + C(t) * .05, .922, z + S(t) * .05) for t in (math.tau * q / 12 for q in range(13))], .005, "#4aa0ff", "lit", 5, False) if i in (0, 2, 4) else None
    for i, f in ((0, lambda: pot(k, r=.11)), (2, lambda: pan(k)), (4, lambda: pot(k, "#c86a3a", False, .12)), (5, lambda: pan(k, False))):
        with k.at((i % 3 - 1) * w / 3.2, .922, (i // 3 - .5) * .36): f()
def pantryshelf(k, w=1.4):
    [k.box(g * w / 2, .75, z, .03, 1.5, .03, SILVER, "metal") for g in (-1, 1) for z in (-.2, .2)]
    for j in range(4):
        y = .2 + j * .42; k.box(0, y, 0, w, .025, .44, SILVER, "metal")
        for i in range(5):
            with k.at((i - 2) * w / 5.4, y + .013, 0): [lambda: jar(k, CELL["p:pasta_sauce"], "#b0301a", h=.14), lambda: can(k, CELL["p:tinned_tomatoes"], .05, .15), lambda: sack(k, CELL["p:flour"], "#c9a24a", .15, .24, .1), lambda: [k.lathe(0, 0, [(.06, 0), (.062, .16), (.05, .17)], "#f3ead8", "gloss", 16), k.lathe(0, 0, [(.063, .16), (.063, .19), (.0005, .19)], WALNUT, "soft", 16)], lambda: bottle(k, CELL["p:olive_oil"], "#5f6b22", "#22301c", .035, .29, .012), lambda: [plate(k, .1)] + [k.lathe(0, 0, [(.06, a * .012), (.1, a * .012 + .01), (.0005, a * .012 + .006)], CHINA, "gloss", 20) for a in range(8)]][(i + j * 2) % 6]()
def lantern(k): k.lathe(0, 0, [(.09, 0)] + [(.12 + .11 * S(math.pi * i / 12) + (.006 if i % 2 else 0), .03 + i * .04) for i in range(13)] + [(.09, .54)], "#ffe3ae", "lit", 26); [k.lathe(0, 0, [(.095, y), (.095, y + .03)], "#2a1a12", "gloss", 20) for y in (-.02, .53)]; k.tube([(0, .56, 0), (0, .9, 0)], .005, "#2a1a12", "soft", 5); k.tube([(0, -.02, 0), (0, -.16, 0)], [.012, .02], "#b5261e", "soft", 8)
def pendant(k): k.lathe(0, 0, [(.2, 0), (.19, .05), (.1, .16), (.03, .22), (.0005, .24)], BRASS, "metal", 26, cap=False); k.ball(0, .05, 0, .06, .06, .06, "#fff0cf", "lit", 14, 9); k.tube([(0, .22, 0), (0, 1.0, 0)], .005, BLACK, "soft", 5)
# ---- hotel and apartment lobbies
def reception(k, w=3.6):
    o = lambda s: [(x * s, z) for x, z in ((-w / 2, .35), (-w / 2, -.15), (-w / 2 + .25, -.4), (w / 2 - .25, -.4), (w / 2, -.15), (w / 2, .35))]; k.slab(o(1), .08, 1.02, WALNUT, "timber"); k.slab([(x * .97, z * .92) for x, z in o(1)], 0, .08, BLACK); k.slab([(x * 1.02, z * 1.08) for x, z in o(1)], 1.02, 1.07, STONE, "gloss"); [k.box((i - 11) * (w - .6) / 22, .55, -.412, .035, .86, .022, OAK, "timber") for i in range(23)]; k.box(0, .97, -.42, w - .5, .025, .02, "#ffe6b8", "lit")
    for x in (-w * .26, w * .26): k.box(x, 1.24, .12, .46, .28, .025, "#14181b", "gloss", .005); k.box(x, 1.09, .14, .2, .02, .14, SILVER, "metal"); k.box(x, 1.12, .14, .03, .1, .02, SILVER, "metal"); k.decal(x, 1.24, .1335, .44, .26, CELL["screen2"], "B"); k.box(x, 1.08, .28, .38, .014, .12, "#2c3438", "soft", .004)
    k.lathe(0, -.22, [(.05, 1.07), (.05, 1.078), (.038, 1.1), (.012, 1.115), (.012, 1.125), (.0005, 1.126)], BRASS, "metal", 20)
    with k.at(w * .43, 1.07, 0, s=.75): lobbyflowers(k)
    with k.at(-w * .43, 1.07, 0): lamp(k, s=1.1)
    with k.at(-.35, 1.07, -.25, ry=180) if False else k.at(-.35, 1.07, -.22): [k.box(0, .004 + i * .004, 0, .2, .004, .14, "#fbf8f0") for i in range(3)]; k.decal(0, .015, 0, .2, .14, CELL["paper3"], "U")
def keyrack(k, w=2.0): k.box(0, .6, 0, w, 1.2, .1, WALNUT, "timber", .01); [k.box((a - 4.5) * w / 10.6, .14 + b * .23, -.05, w / 12, .19, .03, "#3a2519") or ((a * 3 + b) % 4 and k.box((a - 4.5) * w / 10.6, .13 + b * .23, -.072, .012, .05, .006, BRASS, "metal")) for a in range(10) for b in range(5)]
def suitcase(k, c="#ffffff", h=.55, w=.4, d=.24, x=0, z=0, surf="tint"):
    with k.at(x, 0, z): k.box(0, h / 2 + .04, 0, w, h, d, c, surf, .045); [k.box((i - 2) * w / 6, h / 2 + .04, 0, .012, h * .84, d + .008, mul(c, .8), surf, .005) for i in range(5)]; [k.ball(a * w * .38, .02, b * d * .34, .02, .02, .014, BLACK, "gloss", 9, 6) for a in (-1, 1) for b in (-1, 1)]; k.tube([(-.08, h + .04, d * .3), (-.08, h + .3, d * .3), (.08, h + .3, d * .3), (.08, h + .04, d * .3)], .008, SILVER, "metal", 7); k.tube([(-.06, h + .035, -.02), (-.05, h + .07, -.02), (.05, h + .07, -.02), (.06, h + .035, -.02)], .009, BLACK, "soft", 7)
def trolley(k):
    k.box(0, .2, 0, 1.1, .05, .6, BRASS, "metal", .015); k.box(0, .228, 0, 1.04, .012, .54, "#7a1f2a"); [wheel(k, a * .45, .09, b * .24, .09, .035) for a in (-1, 1) for b in (-1, 1)]
    for b in (-1, 1): k.tube([(-.5, .2, b * .26), (-.5, 1.45, b * .26), (-.36, 1.72, b * .26), (0, 1.8, b * .26), (.36, 1.72, b * .26), (.5, 1.45, b * .26), (.5, .2, b * .26)], .018, BRASS, "metal", 9)
    k.tube([(0, 1.8, -.26), (0, 1.8, .26)], .018, BRASS, "metal", 9); suitcase_(k, -.28, "#2f4a5f", .56); suitcase_(k, .16, "#a8452c", .46); k.box(.17, .84, 0, .38, .2, .26, "#8a5f3a", r=.05); k.tube([(.06, .93, 0), (.1, 1.02, 0), (.24, 1.02, 0), (.28, .93, 0)], .01, "#5a3a20", "soft", 7)
def suitcase_(k, x, c, h):
    with k.at(x, .235, 0): suitcase(k, c, h - .04, .38, .26, surf="gloss")
def mailboxes(k, w=2.4): k.box(0, .6, 0, w, 1.2, .3, INK, "gloss", .01); [k.box((a - 2.5) * w / 6.2, .13 + b * .235, -.152, w / 6.6, .21, .012, "#c2a56a", "metal", .005) or k.box((a - 2.5) * w / 6.2, .19 + b * .235, -.16, w / 11, .014, .004, "#20262a") or k.ball((a - 2.5) * w / 6.2 + .12, .1 + b * .235, -.162, .009, .009, .006, "#5a4a26", "metal", 8, 5) for a in range(6) for b in range(5)]
def lockers(k, w=1.9): k.box(0, 1.0, 0, w, 2.0, .6, "#2f5f66", "gloss", .01); [k.box((a - 1.5) * w / 4.1, y, -.303, w / 4.4, h, .012, ("#e8b13a" if (a, b) in ((1, 2), (3, 0)) else "#4f8a90"), "gloss", .006) or k.box((a - 1.5) * w / 4.1 + .15, y, -.313, .016, .05, .008, SILVER, "metal") for a in range(4) if a != 2 for b, (y, h) in enumerate(((.33, .56), (.86, .42), (1.3, .38), (1.71, .36)))]; k.box(w / 8.2, 1.3, -.304, w / 4.4, .5, .01, BLACK, "gloss"); k.decal(w / 8.2, 1.33, -.311, .34, .34, CELL["screen3"]); k.box(w / 8.2, .6, -.303, w / 4.4, .8, .01, "#4f8a90", "gloss", .006)
def parcel(k, s=1): k.box(0, .12 * s, 0, .36 * s, .24 * s, .28 * s, "#c9a470"); k.decal(0, .2405 * s, 0, .36 * s, .28 * s, CELL["paper5"], "U"); k.decal(0, .12 * s, -.1405 * s, .36 * s, .24 * s, CELL["paper5"])
def console_(k): k.box(0, .8, 0, 1.4, .04, .4, WALNUT, "timber", .008); k.box(0, .16, 0, 1.3, .025, .34, WALNUT, "timber"); [k.tube([(a * .64, 0, b * .15), (a * .64, .8, b * .15)], .014, BRASS, "metal", 7) for a in (-1, 1) for b in (-1, 1)]
def coffeestation(k):
    k.box(0, .45, 0, 1.6, .86, .6, "#ffffff", "tint", .008); [k.box((i - 1) * .53, .45, -.303, .51, .74, .014, "#ffffff", "tint", .005) or k.box((i - 1) * .53 + .18, .7, -.318, .012, .14, .012, BRASS, "metal") for i in range(3)]; k.box(0, .9, 0, 1.66, .04, .66, STONE, "gloss", .006)
    with k.at(-.35, .92, .06, s=.82): espresso(k)
    with k.at(.2, .92, .1): [mug(k, (a % 3) * .09, ("#fbf8f0", "#c86a4a", "#5f8f8a")[a % 3], -(a // 3) * .11, "#ffffff") for a in range(6)]
    with k.at(.6, .92, 0): k.box(0, .006, 0, .3, .012, .26, OAK, "timber"); croissant(k, -.05, .012, -.05); croissant(k, .04, .012, .05, 40); muffin(k, .09, .012, -.07)
    with k.at(.12, .92, -.2): k.box(0, .02, 0, .14, .04, .09, WALNUT, "timber"); [k.box((i - 3) * .017, .05, 0, .012, .06, .06, ("#3f6b46", "#c8392c", "#e8b13a")[i % 3]) for i in range(7)]
def minibar(k): 
    k.box(0, .42, 0, .6, .82, .5, WALNUT, "timber", .008); k.box(0, .42, -.255, .54, .72, .02, "#15191c", "gloss", .004); k.box(0, .42, -.267, .46, .64, .003, "#2c3b42", "gloss"); [k.box(0, y, -.2685, .44, .006, .002, SILVER, "metal") for y in (.3, .52)]; [bottle_flat(k, (i % 5 - 2) * .08, .13 + (i // 5) * .215, ("#2f6b3a", "#8a1f2a", "#d8a02a", "#d9ecf2", "#c84a6a")[(i * 2) % 5]) for i in range(15)]; k.box(0, .845, 0, .64, .03, .54, STONE, "gloss", .006)
    with k.at(-.17, .86, .05): kettle(k)
    with k.at(.12, .86, .06): [mug(k, x, "#fbf8f0", 0, "#ffffff") for x in (-.05, .07)]
    with k.at(.12, .86, -.14): [k.box((i - 1.5) * .035, .02, 0, .028, .04, .05, ("#6b4630", "#c9a24a", "#3f6b46", "#c8392c")[i]) for i in range(4)]
def bottle_flat(k, x, y, c): k.box(x, y + .06, -.27, .04, .11, .003, c, "gloss", .0); k.box(x, y + .135, -.27, .014, .05, .003, c, "gloss")
# ---- shops
def till(k):
    k.box(0, .02, 0, .34, .04, .34, INK, "gloss", .01); k.box(0, .12, .04, .05, .2, .04, INK, "gloss")
    with k.at(0, .27, -.01, rx=-18): k.box(0, 0, 0, .36, .25, .025, "#14181b", "gloss", .008); k.decal(0, 0, .0135, .34, .23, CELL["screen3"], "B"); k.decal(0, 0, -.0135, .2, .12, CELL["screen3"], crop=(.7, .1, 1, .3))
    k.box(.27, .03, -.05, .1, .05, .17, "#2c3438", "gloss", .012); k.box(.27, .058, -.09, .07, .004, .05, "#8fe0c8", "lit"); k.box(-.27, .06, .03, .15, .12, .17, "#e6e9e8", "gloss", .015); k.box(-.27, .15, .0, .08, .07, .002, "#ffffff")
def checkout(k, w=2.0):
    k.box(0, .47, 0, w, .86, .7, "#ffffff", "tint", .012); k.box(0, .04, 0, w - .06, .08, .64, BLACK); k.box(0, .92, 0, w + .05, .045, .76, WALNUT, "timber", .01); [k.box((i - 9.5) * w / 20.5, .5, -.356, .03, .74, .014, OAK, "timber") for i in range(20)]
    with k.at(w * .22, .943, .05): till(k)
    with k.at(-w * .3, .943, 0): [paperbag(k, x, c) for x, c in ((-.13, "#c9a470"), (.1, "#e8dcc4"))]
def paperbag(k, x=0, c="#c9a470", s=1): k.box(x, .13 * s, 0, .19 * s, .26 * s, .09 * s, c); [k.tube([(x - .04 * s, .25 * s, z), (x - .035 * s, .31 * s, z), (x + .035 * s, .31 * s, z), (x + .04 * s, .25 * s, z)], .0032, "#7a5c3a", "soft", 5) for z in (-.043 * s, .043 * s)]; k.decal(x, .13 * s, -.0455 * s, .1 * s, .1 * s, CELL["art7"])
def clothesrail(k, w=1.5): 
    [k.tube([(g * w / 2, 0, -.22), (g * w / 2, .04, 0), (g * w / 2, 0, .22)], .016, BLACK, "metal", 8) or k.tube([(g * w / 2, .03, 0), (g * w / 2, 1.55, 0)], .014, BLACK, "metal", 9) for g in (-1, 1)]; k.tube([(-w / 2, 1.55, 0), (w / 2, 1.55, 0)], .014, BLACK, "metal", 9); k.box(0, .22, 0, w, .025, .34, OAK, "timber")
    n = 13; cs = ("#f3efe6", "#2f4a63", "#b5523f", "#8fa89a", "#e2b86a", "#4a4f55", "#d8a0a8")
    for i in range(n):
        with k.at((i - (n - 1) / 2) * (w - .2) / n, 1.46, 0, ry=82 + 6 * S(i * 3)): shirt(k, 0, None, "soft", cs[(i * 3 // 2) % 7], .06, i % 3 == 0); hanger(k, -.01)
    [shoe(k, (i - 2.5) * .22 + g * .045, 0, ("#ffffff", "#2f4a63", "#b5523f")[i % 3], surf="soft") for i in range(0) for g in (-1, 1)]
def shirtdisplay(k, c="#ffffff", n=None): shirt(k, 0, n, "tint", c, .09); hanger(k, -.01)
def foldtable(k, w=1.5):
    k.box(0, .74, 0, w, .04, .8, OAK, "timber", .01); k.box(0, .25, 0, w - .12, .03, .7, OAK, "timber"); [k.box(a * (w / 2 - .04), .37, b * .36, .05, .74, .05, OAK, "timber") for a in (-1, 1) for b in (-1, 1)]; cs = ("#f3efe6", "#2f4a63", "#b5523f", "#8fa89a", "#e2b86a", "#4a4f55")
    for i in range(8):
        with k.at((i % 4 - 1.5) * w / 4.2, .76, (i // 4 - .5) * .38): folded(k, cs[i % 6], None, 4 + i % 3, .27, .28, .026)
    for i in range(3):
        with k.at((i - 1) * w / 3.2, .265, 0): folded(k, cs[(i * 2 + 1) % 6], None, 5, .34, .32, .03)
def mannequin(k, top="#2f4a63", low="#c9b08a", dress=False):
    s = "#ece6da"; k.lathe(0, 0, [(.17, 0), (.17, .015), (.012, .022), (.012, .1)], SILVER, "metal", 24)
    if not dress: [k.tube([(g * .085, .07, 0), (g * .09, .48, .0), (g * .095, .86, 0)], [.05, .062, .09], low, "soft", 12) or k.ball(g * .085, .06, -.04, .042, .035, .1, "#4a3020", "gloss", 12, 7) for g in (-1, 1)]; k.ball(0, .92, 0, .165, .13, .11, low, n=18, m=9)
    else: k.lathe(0, 0, [(.27, .42), (.2, .75), (.135, 1.0), (.14, 1.05)], lambda v: mul(top, 1 + .15 * S(math.atan2(v.z, v.x) * 14)), "soft", 34); [k.tube([(g * .07, .06, 0), (g * .075, .45, 0)], [.035, .05], s, "gloss", 10) for g in (-1, 1)]
    k.lathe_s = None; p = [(.15, 1.0, .105), (.145, 1.1, .1), (.175, 1.3, .115), (.185, 1.4, .1), (.07, 1.48, .06)]; n = 18; v = [(C(t) * a, y, S(t) * b) for a, y, b in p for t in (math.tau * i / n for i in range(n))]; k.mesh(v, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(4) for i in range(n)], top, "soft", None, (0, 1.2, 0))
    for g in (-1, 1): k.ball(g * .19, 1.37, 0, .06, .062, .062, top, n=12, m=8); k.tube([(g * .2, 1.38, 0), (g * .245, 1.13, .02), (g * .23, .9, -.05)], [.052, .043, .03], top if not dress else s, "soft" if not dress else "gloss", 10); k.ball(g * .228, .85, -.06, .024, .05, .03, s, "gloss", 9, 6)
    k.tube([(0, 1.44, 0), (0, 1.56, 0)], [.05, .045], s, "gloss", 12); k.ball(0, 1.66, -.005, .076, .108, .092, s, "gloss", 18, 11)
def shoewall(k, w=1.7):
    k.box(0, .9, .14, w, 1.8, .04, "#ffffff", "tint"); cs = ("#ffffff", "#2f4a63", "#d8452c", "#e2b03a", "#3f8f7a", "#2a2d30")
    for j in range(4):
        y = .35 + j * .4; k.box(0, y, 0, w - .06, .025, .28, OAK, "timber", .004); k.box(0, y - .018, -.13, w - .1, .006, .012, "#fff0cf", "lit")
        for i in range(5):
            with k.at((i - 2) * w / 5.4, y + .013, 0, ry=62): shoe(k, 0, 0, cs[(i * 2 + j) % 6], surf="soft")
def ballrack(k, w=1.3):
    [k.box(g * w / 2, .6, 0, .035, 1.2, .4, BLACK, "metal") for g in (-1, 1)]
    for j in range(3):
        y = .14 + j * .4; [k.tube([(-w / 2, y, z), (w / 2, y, z)], .011, SILVER, "metal", 7) for z in (-.1, .1)]
        for i in range(5):
            with k.at((i - 2) * w / 5.4, y - .02, 0): ball_(k, ("football", "basketball", "beach")[(i + j) % 3], .112)
def dumbbellrack(k, w=1.1): [k.box(g * w / 2, .35, 0, .04, .7, .4, BLACK, "metal") for g in (-1, 1)]; [k.box(0, .22 + j * .32, 0, w, .03, .26, BLACK, "metal") or [dumb(k, (i - 2) * w / 5.5, .235 + j * .32, ("#2f6fae", "#c8392c", "#e8b13a", "#3f8f7a", "#22272a")[(i + j) % 5], .04 + .006 * i) for i in range(5)] for j in range(2)]
def dumb(k, x, y, c, r):
    with k.at(x, y, 0, ry=90): dumbbell(k, 0, 0, r, c)
def shelving(k, stock, w=1.6, h=1.9, levels=5, d=.36, back=True, c=OAK):
    [k.box(g * w / 2, h / 2, 0, .035, h, d, c, "timber") for g in (-1, 1)]; back and k.box(0, h / 2, d / 2 - .01, w, h, .014, c, "timber"); k.box(0, .05, .01, w, .1, d - .03, WALNUT, "timber"); k.box(0, h, 0, w + .04, .035, d + .02, c, "timber")
    for j in range(levels):
        y = .11 + j * (h - .13) / levels; k.box(0, y, 0, w, .024, d, c, "timber")
        with k.at(0, y + .012, 0): stock(j)
def bookshop(k): shelving(k, lambda j: [bk(k, (i - 1) * .52, i * 2 + j) if (i + j) % 4 else [bf(k, (i - 1) * .52 + (q - 1) * .165, (q + j) % 6) for q in range(3)] for i in range(3)])
def bk(k, x, n):
    with k.at(x, 0, .05): books(k, n, .5, .27, .2)
def bf(k, x, n):
    with k.at(x, 0, .02): bookface(k, n)
def pharmacyshelf(k): shelving(k, lambda j: [at_(k, (i - 5) * .142, -.05, lambda i=i: (pillbottle(k, (i + j) % 8) if j % 2 else medicine(k, (i // 2 + j) % 8))) for i in range(11)] + [at_(k, (i - 5) * .142, .08, lambda i=i: medicine(k, (i // 2 + j) % 8)) for i in range(11)], levels=6, c="#e9ece8")
def at_(k, x, z, f):
    with k.at(x, 0, z): f()
def toyshelf(k): shelving(k, lambda j: [at_(k, (i - 2) * .31, -.02, (lambda i=i, q=(i + j * 2) % 7: (bear(k) if q == 0 else truck(k) if q == 1 else blocks(k) if q == 2 else ringstack(k) if q == 3 else duck(k) if q == 4 else toybox(k, 8 + (i * 2 + j) % 6, .22, .24, .1)))) for i in range(5)], levels=5, w=1.7)
def beautyshelf(k): shelving(k, lambda j: [at_(k, (i - 3) * .21, -.02, (lambda i=i: cosmetics(k) if (i + j) % 2 else (pump(k, CELL["goods18"], "#26384d", BRASS) if j % 2 else squeeze(k, CELL["p:conditioner"], "#e6c8d8")))) for i in range(7)], levels=5, w=1.5, c="#efe6e2")
def groceryshelf(k): 
    ids = ("cereal", "pasta", "olive_oil", "honey", "coffee", "tea", "tinned_tomatoes", "biscuits", "crisps", "jam", "rice", "milk", "juice", "detergent", "peanut_butter"); by = {p["id"]: p for p in PRODUCTS}
    def row(j):
        for i in range(6):
            q = product(by[ids[(i // 2 + j * 3) % len(ids)]]); 
            with k.at((i - 2.5) * .26, 0, -.02): merge(k, q)
    shelving(k, row, levels=5, w=1.7)
def merge(k, other):
    for surf, (V, F, C_, U) in other.parts.items():
        v, f, c, u = k.parts.setdefault(surf, ([], [], [], [])); b = len(v); v += [k.m @ q for q in V]; c += C_; f += [[b + i for i in q] for q in F]; u += U
def crates(k, kinds=("apples", "oranges", "lettuce", "tomatoes", "bananas", "carrots"), w=1.8):
    by = {p["id"]: p for p in PRODUCTS}; [k.box(g * (w / 2 - .04), .3, 0, .06, .6, .8, OAK, "timber") for g in (-1, 1)]
    for i, name in enumerate(kinds):
        with k.at((i % 3 - 1) * w / 3.08, .55 + (i // 3) * .28, -.24 + (i // 3) * .42, rx=-16):
            k.box(0, .01, 0, w / 3.2, .02, .4, OAK, "timber"); [k.box(0, .045 + q * .05, z, w / 3.2, .04, .014, BEECH, "timber") for q in (0, 1) for z in (-.2, .2)]; [k.box(g * w / 6.4, .08, 0, .014, .14, .41, BEECH, "timber") for g in (-1, 1)]; k.box(0, .03, 0, w / 3.3, .04, .38, "#6b8f4a")
            for a in range(2):
                for b in range(2):
                    with k.at((a - .5) * .25, .05, (b - .5) * .18, ry=a * 40 + b * 70, s=1.25): merge(k, product(by[name]))
        with k.at((i % 3 - 1) * w / 3.08, .66 + (i // 3) * .28, -.47 + (i // 3) * .42): k.box(0, 0, 0, .16, .09, .008, "#23302c"); k.box(0, 0, -.005, .1, .012, .002, "#ffffff")
def florist(k, w=1.8):
    kinds = (("#c8262f", "#e2475c"), ("#f6c83a", "#f0a52a"), ("#f3e6ea", "#e79aac"), ("#8a6fc0", "#b58ad0"), ("#ffffff", "#f6f0d8"), ("#e8702a", "#f0a52a"))
    for i in range(6):
        y = .0 if i < 3 else .42
        with k.at((i % 3 - 1) * w / 3.1, y, -.22 if i < 3 else .25):
            k.lathe(0, 0, [(.1, 0), (.135, .27), (.128, .27), (.11, .1), (.0005, .1)], ("#8f9a9c", "#c9ced0")[i % 2], "metal", 20)
            for q in range(2):
                with k.at(.05 * C(q * 3.14 + .7), .12, .05 * S(q * 1.57 + .7), rz=-14 * C(q * 1.57 + .7), rx=14 * S(q * 1.57 + .7), s=1.15): bouquet(k, kinds[i], .34, ("#efe3cc", "#dfe6d2", "#e8d0d2")[q % 3], (0, 1, 2)[i % 3])
    k.box(0, .2, .25, w, .4, .42, OAK, "timber", .01)
def salonstation(k):
    k.box(0, .82, .06, 1.25, .05, .4, STONE, "gloss", .01); k.box(0, .66, .08, 1.2, .26, .34, WALNUT, "timber", .008); [drawerfront(k, (i - 1) * .4, .66, -.1, .38, .22, "#ffffff", "tint") for i in range(3)]; k.box(0, 1.55, .235, .96, 1.2, .03, BLACK, "metal", .012); k.box(0, 1.55, .216, .9, 1.14, .006, "#c8d6dc", "metal"); [k.ball(g * .52, 1.1 + i * .22, .2, .03, .03, .03, "#fff0cf", "lit", 12, 8) for g in (-1, 1) for i in range(5)]
    with k.at(-.42, .845, .02): cosmetics(k)
    with k.at(.38, .845, .06): pump(k, CELL["goods18"], "#26384d", BRASS)
    k.lathe(.18, .08, [(.035, .845), (.037, .96), (.033, .96), (.03, .86)], "#8fd0d8", "gloss", 14); [k.box(.18 + (i - 1) * .016, .98, .08, .012, .13, .004, q) for i, q in enumerate(("#22272a", "#c8392c", "#e8e2d2"))]; k.tube([(-.1, .87, 0), (-.1, .87, -.1)], .026, "#c8392c", "gloss", 12); k.tube([(-.1, .87, -.02), (-.1, .8, .03)], .014, "#22272a", "gloss", 8)
def barberpole(k): 
    n, m = 18, 26; p = [(C(math.tau * i / n) * .07, .16 + j * .6 / m, S(math.tau * i / n) * .07) for j in range(m + 1) for i in range(n)]
    for q, c in enumerate(("#c8262f", "#ffffff", "#2a5fae", "#ffffff")): k.mesh(p, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m) for i in range(n) if ((i + j) * 8 // n) % 4 == q], c, "gloss", None, (0, .46, 0))
    [k.lathe(0, 0, [(.05, y), (.085, y + .02), (.085, y + .08), (.05, y + .1)], SILVER, "metal", 20) for y in (.08, .74)]; k.ball(0, .9, 0, .06, .06, .06, "#fff0cf", "lit", 14, 9); k.box(0, .46, .1, .06, .8, .06, SILVER, "metal")
def cart(k):   # supermarket trolley
    [k.ball(a * .2, .05, b * .32, .05, .05, .018, BLACK, "gloss", 12, 7) for a in (-1, 1) for b in (-1, 1)]; [k.tube([(a * .2, .1, -.32), (a * .2, .14, .32), (a * .24, .95, .46)], .012, SILVER, "metal", 7) for a in (-1, 1)]; k.tube([(-.27, 1.0, .47), (.27, 1.0, .47)], .017, "#2f8f6a", "gloss", 9)
    A = [(-.18, .5, -.38), (.18, .5, -.38), (.24, .5, .36), (-.24, .5, .36)]; B = [(-.23, .84, -.46), (.23, .84, -.46), (.28, .96, .42), (-.28, .96, .42)]; A, B = [[Vector(q) for q in z] for z in (A, B)]
    for s in range(4): t = (s + 1) % 4; [k.tube([A[s].lerp(B[s], q / 5), A[t].lerp(B[t], q / 5)], .004, SILVER, "metal", 4, False) for q in range(6)]; [k.tube([A[s].lerp(A[t], q / 9), B[s].lerp(B[t], q / 9)], .003, SILVER, "metal", 4, False) for q in range(10)]
    [k.tube([A[0].lerp(A[3], q / 9), A[1].lerp(A[2], q / 9)], .003, SILVER, "metal", 4, False) for q in range(10)]
def basket(k): k.box(0, .012, 0, .4, .02, .26, "#2f8f6a", "gloss", .006); [k.box(0, .05 + i * .045, g * (.13 + i * .008), .4 + i * .016, .026, .01, "#2f8f6a", "gloss") or k.box(g * (.2 + i * .008), .05 + i * .045, 0, .01, .026, .26 + i * .016, "#2f8f6a", "gloss") for i in range(4) for g in (-1, 1)]; [k.tube([(-.19, .2, z), (-.16, .32 if z else .32, z * .3), (.16, .32, z * .3), (.19, .2, z)], .007, "#22272a", "gloss", 6) for z in (-.02, .02)]
# ---- shared rooms and mall halls
def treadmill(k):
    k.box(0, .13, 0, .78, .12, 1.7, "#2c3438", "gloss", .03); k.box(0, .194, .02, .5, .012, 1.56, "#14181a"); [k.box(g * .32, .2, 0, .11, .02, 1.6, SILVER, "metal", .006) for g in (-1, 1)]; [k.tube([(g * .34, .18, -.62), (g * .34, 1.15, -.76)], .03, "#3a4348", "gloss", 9) or k.tube([(g * .34, 1.0, -.74), (g * .33, 1.02, -.3)], .02, "#14181a", "soft", 8) for g in (-1, 1)]
    with k.at(0, 1.25, -.76, rx=-28): k.box(0, 0, 0, .74, .34, .06, "#2c3438", "gloss", .02); k.decal(0, .02, .0315, .5, .26, CELL["screen5"], "B")
def bike(k):
    k.box(0, .04, -.5, .5, .06, .1, INK, "gloss", .02); k.box(0, .04, .5, .5, .06, .1, INK, "gloss", .02); k.box(0, .09, 0, .1, .07, 1.0, INK, "gloss", .02)
    wheel_(k); k.tube([(0, .1, .2), (0, .8, .32)], .035, SILVER, "metal", 9); k.ball(0, .87, .33, .12, .05, .15, "#14181a", "soft", 14, 7); k.tube([(0, .4, -.3), (0, 1.05, -.42)], .035, "#c8392c", "gloss", 9); k.tube([(-.24, 1.12, -.34), (-.2, 1.08, -.44), (.2, 1.08, -.44), (.24, 1.12, -.34)], .017, "#14181a", "soft", 8); k.tube([(0, .4, -.3), (0, .32, .15)], .04, "#c8392c", "gloss", 9); k.box(0, 1.2, -.46, .22, .15, .03, "#14181a", "gloss", .008); k.decal(0, 1.2, -.444, .2, .13, CELL["screen5"], "B")
def wheel_(k):
    with k.at(0, .4, -.3, rz=90): k.lathe(0, 0, [(.0005, -.03), (.2, -.03), (.25, -.03), (.25, .03), (.2, .03), (.0005, .03)], "#3a4348", "metal", 28); k.lathe(0, 0, [(.06, -.05), (.06, .05)], SILVER, "metal", 14)
def yogamats(k): [k.tube([(-.3, .07 + (i // 3) * .13, ((i % 3) - 1) * .15 + (i // 3) * .07), (.3, .07 + (i // 3) * .13, ((i % 3) - 1) * .15 + (i // 3) * .07)], .065, c, "soft", 14) for i, c in enumerate(("#8a6fc0", "#3f8f7a", "#c8392c", "#2f6fae", "#e8b13a"))]
def buffet(k):
    w = 2.8; k.box(0, .44, 0, w, .84, .7, "#ffffff", "tint", .01); k.box(0, .88, 0, w + .05, .04, .76, STONE, "gloss", .008); fs = (lambda: [croissant(k, (a - 1) * .1, .02, (b - .5) * .12, a * 20) for a in range(3) for b in (0, 1)], lambda: [k.ball(C(a * 2.4) * .1 * math.sqrt(a / 12), .05, S(a * 2.4) * .08 * math.sqrt(a / 12), .03, .02, .03, "#f3c33a", "gloss", 9, 5) for a in range(12)], lambda: [sausage(k, (a - 2.5) * .035, .04, x=0) for a in range(6)], lambda: [strawberry(k, C(a * 2.4) * .09 * math.sqrt(a / 14), .05, S(a * 2.4) * .08 * math.sqrt(a / 14), .02, a * 50) for a in range(14)], lambda: [muffin(k, (a - 1) * .1, .02, (b - .5) * .11) for a in range(3) for b in (0, 1)])
    for i, f in enumerate(fs):
        with k.at((i - 2) * .54, .9, -.1): (k.box(0, .02, 0, .42, .04, .3, SILVER, "metal", .01) if i in (1, 2) else k.lathe(0, 0, [(.1, 0), (.2, .015), (.19, .02), (.0005, .018)], "#f4f1ea", "gloss", 26)); f()
    with k.at(-1.15, .9, .2): [k.lathe(x, 0, [(.05, 0), (.07, .02), (.07, .24), (.04, .28), (.04, .3)], c, "gloss", 18) for x, c in ((0, "#ee9a1f"), (.18, "#c84a5a"))]
    with k.at(.95, .9, .18): plate(k); [k.lathe(0, 0, [(.08, a * .014), (.125, a * .014 + .014), (.0005, a * .014 + .01)], CHINA, "gloss", 24) for a in range(10)]
def bench(k, w=2.2): [k.box(0, .43, (i - 2) * .115, w, .035, .095, OAK, "timber", .01) for i in range(5)]; [k.tube([(g * w * .4, 0, -.24), (g * w * .4, .4, -.2), (g * w * .4, .4, .2), (g * w * .4, 0, .24)], .02, BRASS, "metal", 8) for g in (-1, 1)]; k.tube([(-w * .4, .39, 0), (w * .4, .39, 0)], .014, BRASS, "metal", 7)
def pretzelstand(k): [k.box((i % 3 - 1) * .28, .015, (i // 3 - .5) * .28, .25, .02, .24, OAK, "timber") or [pretzel(k, (i % 3 - 1) * .28 + (a - .5) * .12, .035, (i // 3 - .5) * .28) for a in (0, 1)] for i in range(6)]
def pretzel(k, x, y, z): k.tube([(x + .05 * S(t) * 1.0, y + .006 * S(3 * t), z + .042 * S(2 * t + .5) * (1 if t < 9 else 1)) for t in (math.tau * i / 26 for i in range(27))], .011, "#a5602a", "gloss", 7, False); [k.box(x + .05 * S(t), y + .012, z + .042 * S(2 * t + .5), .004, .003, .004, "#ffffff") for t in range(9)]
def giftstand(k): [cosm(k, (i - 2) * .22, i) for i in range(5)]
def cosm(k, x, i):
    with k.at(x, 0, 0): (phonecase(k) if i % 2 == 0 else bear(k, "#c8a07a") if i == 1 else mug(k, 0, "#e2697c"))
def phonecase(k): [k.box((a - 1) * .07, .09, .03 * a, .062, .125, .008, q, "gloss", .004) or k.tube([((a - 1) * .07, 0, .03 * a), ((a - 1) * .07, .05, .03 * a)], .004, SILVER, "metal", 5) for a, q in enumerate(("#e2697c", "#3f8f7a", "#f2c23e"))]
def aboard(k): [k.box(0, .45, 0, .02, .02, .02, WALNUT)]; 
def coatrail(k): k.box(0, 0, 0, .9, .1, .025, WALNUT, "timber", .008); [k.tube([((i - 2) * .19, -.01, -.012), ((i - 2) * .19, -.02, -.06), ((i - 2) * .19, .015, -.075)], .007, BRASS, "metal", 7) for i in range(5)]; coat(k, -.19, "#c9a470"); coat(k, .19, "#2f4a63"); k.tube([(.0, -.03, -.06), (.03, -.3, -.07), (0, -.55, -.06)], [.02, .035, .03], "#c8392c", "soft", 9)
def coat(k, x, c): 
    with k.at(x, -.03, -.09, s=(.62, 1.15, 1)): shirt(k, 0, None, "soft", c, .12, True)

def indoortree(k):
    """Full ficus in a stone planter, for halls and courtyards. 2.7 m tall."""
    k.box(0, .28, 0, 1.1, .56, 1.1, "#e9e5da", "gloss", .04); k.box(0, .5, 0, 1.13, .04, 1.13, BRASS, "metal", .008); k.box(0, .56, 0, 1.0, .02, 1.0, "#3a2a1f"); k.tube([(0, .5, 0), (.05, 1.0, .02), (-.02, 1.45, 0), (.02, 1.9, 0)], [.055, .045, .035, .02], "#6b4e35", "soft", 9); r = random.Random(4)
    for i in range(7): a = i * 2.4; k.tube([(0, 1.2 + i * .09, 0), (C(a) * .3, 1.55 + i * .1, S(a) * .3), (C(a) * .5, 1.75 + i * .1, S(a) * .5)], [.02, .013, .006], "#6b4e35", "soft", 5)
    for i in range(190):
        y = 1 - 2 * (i + .5) / 190; a = i * 2.39996; h = math.sqrt(1 - y * y); q = .8 + .2 * r.random(); o = Vector((C(a) * h * .72 * q, 1.95 + y * .62 * q, S(a) * h * .72 * q)); d = Vector((C(a) * h, y * .5 + .1, S(a) * h)).normalized(); bigleaf(k, o, o + d * .2, .06, ("#3f7a3a", "#4f8f45", "#2f6b3a", "#6aa04f")[i % 4], .08)
    for i in range(10): a = i * .628; bigleaf(k, (C(a) * .3, .56, S(a) * .3), (C(a) * .5, .78, S(a) * .5), .06, "#5a9348", .08)
def fruitbowl(k):
    k.lathe(0, 0, [(.06, 0), (.07, .012), (.15, .07), (.145, .072), (.06, .02), (.0005, .018)], "#e8e2d2", "gloss", 26); by = {p["id"]: p for p in PRODUCTS}
    for i, (n, x, z, s) in enumerate((("apples", -.04, .02, .62), ("oranges", .05, -.03, .55), ("bananas", .0, .05, .6))):
        with k.at(x, .04, z, ry=i * 60, s=s): merge(k, product(by[n]))
def cakedisplay(k, w=1.4):
    """Glass counter-top case with cakes and pastries."""
    k.box(0, .02, 0, w, .04, .5, WALNUT, "timber", .008); k.box(0, .27, 0, w - .06, .012, .4, "#ffffff", "clear"); k.box(0, .28, -.245, w, .5, .008, "#ffffff", "clear"); [k.box(g * w / 2, .28, 0, .01, .5, .49, "#ffffff", "clear") for g in (-1, 1)]; k.box(0, .54, 0, w + .02, .02, .5, STONE, "gloss", .005); k.box(0, .525, -.2, w - .06, .01, .02, "#fff0cf", "lit")
    for i in range(3):
        with k.at((i - 1) * w / 3.2, .04, 0): (cake(k, r=.13), cake(k, r=.13, body="#f0dfb8", ice="#f6e3e6"), cake(k, r=.13, body="#8a2f2a", ice="#fbf5e6"))[i]
        with k.at((i - 1) * w / 3.2, .278, 0): [croissant(k, (a - .5) * .13, 0, (b - .5) * .14, 12 * a) if i == 0 else muffin(k, (a - .5) * .12, 0, (b - .5) * .13) if i == 1 else donut(k, (a - .5) * .13, .018, (b - .5) * .13, ("#e58aa6", "#5a3220", "#f6ead2", "#8fcfd8")[a * 2 + b]) for a in (0, 1) for b in (0, 1)]
