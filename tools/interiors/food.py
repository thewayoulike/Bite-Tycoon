"""Fresh produce, bakery, meat and served dishes. Real sizes in metres."""
from shapes import *
S, C = math.sin, math.cos

def skin(base, blush=None, axis=(0, 1, 0), speck=.12, h=.05):
    b = lin(base); l = lin(blush) if blush else b
    def f(v): t = .5 + .5 * (v.x * axis[0] + v.y * axis[1] + v.z * axis[2]) / h + noise.noise(v * 40) * .35; return mul(mix(b, l, t), 1 + noise.noise(v * 160) * speck)
    return f
def stalk(k, x, y, z, h=.022): k.tube([(x, y - .008, z), (x + .002, y + h * .6, z), (x + .008, y + h, z)], .0022, "#5d4328", "soft", 5)
def fruit(k, x, y, z, r, col, dimple=.18, e=1, tall=1, surf="gloss"):
    n, m = 14, 10; prof = []
    for j in range(m + 1):
        b = -math.pi / 2 + math.pi * j / m; rr = max(.0002, C(b)) * r; yy = S(b) * r * tall
        if S(b) > .6: yy -= (S(b) - .6) / .4 * dimple * r * 1.5 * (1 - C(b))
        if S(b) < -.7: yy += (-S(b) - .7) / .3 * dimple * r * .6
        prof.append((rr, y + yy))
    k.lathe(x, z, prof, col, surf, n, cap=False)
def sprig(k, x, y, z, r, cols, n=7, up=.6, w=.45):
    for i in range(n):
        a = i * 2.4; d = Vector((C(a), 0, S(a))); s = Vector((-S(a), 0, C(a))) * r * w; o = Vector((x, y, z)); c = cols[i % len(cols)]
        k.mesh([o, o + d * r * .55 + s + Vector((0, r * up, 0)), o + d * r + Vector((0, r * up * .7, 0)), o + d * r * .55 - s + Vector((0, r * up, 0))], [(0, 1, 2), (0, 2, 3)], c, "leaf")
def apple(k, x=0, y=.04, z=0, r=.04, c="#b3261e", b="#d8a23a"): fruit(k, x, y, z, r, skin(b, c, (.5, .4, .2), .15, r), .3); stalk(k, x, y + r * .75, z)
def citrus(k, x=0, y=.04, z=0, r=.04, c="#ee8a1c"): fruit(k, x, y, z, r, skin(c, None, speck=.16), .06); k.ball(x, y + r * .97, z, r * .12, r * .05, r * .12, "#6d7a33", n=6, m=3)
def lemon(k, x=0, y=.03, z=0):
    with k.at(x, y, z, ry=25, rz=90): k.lathe(0, 0, [(.0015, -.05), (.008, -.045), (.016, -.036), (.027, -.018), (.0305, 0), (.027, .018), (.016, .036), (.008, .044), (.001, .048)], skin("#f3cf2c", "#e6b91c", speck=.1), "gloss", 14, cap=False)
def pear(k, x=0, y=0, z=0): k.lathe(x, z, [(.001, y + .004), (.02, y), (.034, y + .014), (.038, y + .032), (.033, y + .052), (.02, y + .074), (.014, y + .088), (.007, y + .096), (.001, y + .094)], skin("#a9b63c", "#c98f3a", (.7, .1, 0), .22, .04), "gloss", 14, cap=False); stalk(k, x, y + .092, z)
def tomato(k, x=0, y=.034, z=0, r=.037):
    fruit(k, x, y, z, r, skin("#cf2a18", "#e2502a", (0, 1, 0), .04, r), .22, 1, .84); k.tube([(x, y + r * .6, z), (x + .004, y + r * 1.05, z)], .0025, "#4b7a2c", "leaf", 5)
    for i in range(5): a = i * 1.257; k.mesh([(x, y + r * .72, z), (x + C(a + .25) * r * .3, y + r * .8, z + S(a + .25) * r * .3), (x + C(a) * r * .72, y + r * .72, z + S(a) * r * .72), (x + C(a - .25) * r * .3, y + r * .8, z + S(a - .25) * r * .3)], [(0, 1, 2, 3)], "#4f8a2f", "leaf")
def banana(k, n=5):
    for i in range(n):
        with k.at(0, .012, (i - (n - 1) / 2) * .024, ry=(i - (n - 1) / 2) * 7, rx=(i - (n - 1) / 2) * 5):
            pts, rs = [], []
            for j in range(13): t = j / 12; a = -1.05 + t * 2.0; pts.append((S(a) * .105, (1 - C(a)) * .105 + .006, 0)); rs.append(.0035 + .0135 * min(1, S(math.pi * min(.97, max(.04, t))) ** .45))
            k.tube(pts, rs, lambda v: mix("#7d6a24", "#f0c62e", min(1, (.098 - abs(v.x)) * 60)) if abs(v.x) > .08 else mul("#f0c62e", 1 + noise.noise(v * 50) * .18), "gloss", 6)
    k.ball(.1, .068, 0, .014, .01, .04, "#6b5722", n=8, m=5)
def grapes(k, x=0, y=0, z=0, c="#6a3464", n=30):
    for i in range(n): t = i / n; a = i * 2.4; r = .043 * (1 - t) ** .6 * (.45 + .55 * ((i * 7) % 5) / 4); k.ball(x - .06 + t * .12, y + .014 + (i % 3) * .015 * (1 - t * .7), z + S(a) * r, .0125, .0135, .0125, mul(c, .8 + .5 * ((i * 13) % 7) / 6), "gloss", 8, 5)
    k.tube([(x - .055, y + .045, z), (x - .085, y + .06, z)], .003, "#7b6a3a", "soft", 5)
def strawberry(k, x, y, z, r=.016, ry=0):
    with k.at(x, y, z, ry=ry, rz=100): k.lathe(0, 0, [(.0005, -r * 1.35), (r * .45, -r * 1.05), (r * .85, -r * .25), (r, r * .45), (r * .7, r * .95), (.0005, r)], lambda v: mul("#c81f22", 1.5 if noise.noise(v * 420) > .42 else .95), "gloss", 9, cap=False); sprig(k, 0, r * .95, 0, r * .9, ["#4c8a33"], 5, .15)
def punnet(k, w=.15, d=.11, h=.045, c="#dfe8ea"):
    k.box(0, .004, 0, w * .9, .004, d * .9, c, "gloss")
    for x, z, a, b in ((0, -d / 2, w, .003), (0, d / 2, w, .003), (-w / 2, 0, .003, d), (w / 2, 0, .003, d)): k.box(x, h / 2, z, a, h, b, c, "gloss")
    k.box(0, h, -d / 2 - .002, w + .01, .005, .006, c, "gloss"); k.box(0, h, d / 2 + .002, w + .01, .005, .006, c, "gloss")
def strawberries(k):
    punnet(k)
    for i in range(20): strawberry(k, ((i % 5) - 2) * .028 + (i // 10) * .012 - .004, .02 + (i // 10) * .022, ((i // 5) % 2 - .5) * .05 + S(i * 3) * .006, .0165, i * 77)
def blueberries(k):
    punnet(k, .13, .11, .04)
    for i in range(44): k.ball(((i % 7) - 3) * .017 + (i // 28) * .008, .014 + (i // 28) * .014 + .004 * S(i), ((i // 7) % 4 - 1.5) * .024, .0085, .008, .0085, mul("#33466f", .75 + .6 * ((i * 11) % 7) / 6), "gloss", 7, 5)
def avocado(k, x=0, z=0, ry=0):
    with k.at(x, .032, z, ry=ry, rz=80): k.lathe(0, 0, [(.001, -.05), (.02, -.044), (.032, -.022), (.031, .004), (.021, .03), (.012, .046), (.001, .052)], skin("#3d4f2a", "#28361f", speck=.5), "soft", 12, cap=False)
def halfavo(k, x=0, z=0):
    with k.at(x, .024, z, rx=-35): k.ball(0, 0, 0, .031, .022, .046, "#33451f", n=14, m=7); k.slab([(C(a / 8 * math.pi) * .0275, S(a / 8 * math.pi) * .042) for a in range(16)], .004, .0225, "#b9c55a", "gloss"); k.slab([(C(a / 8 * math.pi) * .021, S(a / 8 * math.pi) * .034) for a in range(16)], .02, .0232, "#dfe08c", "gloss"); k.ball(0, .022, -.006, .0135, .01, .0145, "#7a4a28", "gloss", 10, 6)
def onion(k, x=0, z=0, r=.036): k.lathe(x, z, [(.004, 0), (.016, .003), (r * .9, r * .5), (r, r * .95), (r * .82, r * 1.45), (r * .35, r * 1.8), (.004, r * 2.05), (.002, r * 2.35)], lambda v: mul("#c08a45", 1 + .25 * S(math.atan2(v.z - z, v.x - x) * 14)), "gloss", 14)
def broccoli(k, x=0, z=0):
    k.tube([(x, 0, z), (x, .045, z)], [.017, .021], "#a9bf6c", "soft", 9)
    for i in range(16): a = i * 2.4; r = .045 * math.sqrt(i / 15); k.ball(x + C(a) * r, .078 - r * .55, z + S(a) * r, .021, .018, .021, lambda v: mul("#3f7a2e", 1 + noise.noise(v * 300) * .7), "leaf", 8, 6, wob=.25)
def cucumber(k, z=0): k.tube([(-.13 + i * .026, .021 + .004 * S(i / 10 * 3.14), z) for i in range(11)], [.006, .015, .019, .021, .021, .021, .021, .021, .019, .015, .006], lambda v: mul("#2f6a2c", 1 + .35 * S(math.atan2(v.z - z, v.y - .021) * 7)), "gloss", 12)
def pepper(k, x, z, c):
    p = []
    for r, y in ((.004, .006), (.024, .0), (.034, .018), (.038, .045), (.034, .064), (.018, .07), (.006, .06)): p.append((r, y))
    k.lathe(x, z, p, lambda v: mul(c, 1 + .18 * C(4 * math.atan2(v.z - z, v.x - x))), "gloss", 16, cap=False); k.tube([(x, .058, z), (x + .003, .078, z), (x + .012, .09, z)], .005, "#3f7a2e", "gloss", 6)
def mushroom(k, x, z, r=.022): k.tube([(x, 0, z), (x, r, z)], [r * .42, r * .38], "#e9dfcb", "soft", 8); k.lathe(x, z, [(r * .4, r * .75), (r, r * .75), (r * .98, r * 1.05), (r * .7, r * 1.5), (.0005, r * 1.68)], skin("#d9c7a6", "#efe5d0", speck=.12, h=r), "soft", 12, cap=False)
def mushrooms(k):
    punnet(k, .15, .11, .035, "#3b6f9a")
    for i in range(11):
        with k.at(0, .008 + (i // 8) * .02, 0): mushroom(k, ((i % 4) - 1.5) * .035 + (i // 8) * .016, ((i // 4) % 2 - .5) * .044, .021)
def carrot(k, x=0, y=.014, z=0, ry=0):
    with k.at(x, y, z, ry=ry):
        k.tube([(-.1 + i * .022, 0, S(i) * .001) for i in range(9)], [.001, .005, .008, .0105, .0125, .014, .015, .0145, .008], lambda v: mul("#ea7a1e", 1 + .2 * S(v.x * 520)), "soft", 9)
        for i in range(5): a = (i - 2) * .22; k.tube([(.072, 0, 0), (.105, .008, S(a) * .03), (.15, .012 + .006 * (i % 2), S(a) * .07)], [.0022, .002, .0035], "#4f8a34", "leaf", 4); sprig(k, .13, .008, S(a) * .055, .02, ["#4f8a34", "#66a042"], 4, .3)
def carrots(k): [carrot(k, 0, .014 + (i // 3) * .022, (i % 3 - 1) * .03 + (i // 3) * .014, (i % 3 - 1) * 3) for i in range(5)]
def lettuce(k):
    k.ball(0, .055, 0, .05, .05, .05, "#9cbf57", "leaf", 10, 7, wob=.2)
    for i in range(22):
        a = i * 2.4; t = i / 22; tilt = .25 + t * .95; o = Vector((C(a) * .02, .01, S(a) * .02)); d = Vector((C(a) * S(tilt), C(tilt), S(a) * S(tilt))); s = Vector((-S(a), 0, C(a))); L = .085 + .025 * t; p = []
        for j, w in enumerate((.012, .04, .052, .03)):
            for q in (-1, 0, 1): p.append(o + d * L * j / 3 + s * w * q + d.cross(s) * (.012 * (abs(q) - .5) + .006 * S(j * 5 + q * 3 + i)))
        k.mesh(p, [(j * 3 + q, j * 3 + q + 1, j * 3 + q + 4, j * 3 + q + 3) for j in range(3) for q in range(2)], lambda v: mix("#c9db86", "#5d9a33", (v - o).length * 11), "leaf")
def potato(k, x=0, y=.024, z=0, s=1, ry=0):
    with k.at(x, y, z, ry=ry): k.ball(0, 0, 0, .042 * s, .027 * s, .031 * s, skin("#b48a53", "#c9a56c", speck=.35, h=.03), "soft", 12, 8, wob=.28)

# ---------------------------------------------------------------- bakery
CRUST, DARK, CRUMB = "#c8873c", "#8d4f1d", "#efd9a8"
def baked(top=.05, a=DARK, b=CRUST): return lambda v: mul(mix(CRUMB, mix(b, a, (v.y - top * .55) / (top * .6)), v.y / (top * .35)), 1 + noise.noise(v * 90) * .16)
def tin(k, c=(CRUST, DARK), seeds=False):
    k.box(0, .045, 0, .21, .085, .1, baked(.12, c[1], c[0]), r=.018); k.ball(0, .083, 0, .108, .036, .056, baked(.12, c[1], c[0]), n=18, m=8, e=.6)
    for i in range(3): k.tube([(-.05 + i * .05 - .012, .115, -.03), (-.05 + i * .05, .121, 0), (-.05 + i * .05 + .012, .115, .03)], [.002, .006, .002], CRUMB, "soft", 5)
    if seeds:
        for i in range(60): a = i * 2.4; r = math.sqrt(i / 60); k.ball(C(a) * r * .09, .118 - .03 * r ** 3, S(a) * r * .04, .0035, .0015, .002, "#e6cf98" if i % 3 else "#5c4025", n=5, m=3)
def boule(k):
    k.ball(0, .045, 0, .095, .055, .085, lambda v: mix(mul(DARK, .8), mix(CRUST, "#ead6ae", .5 + noise.noise(v * 60)), .2 + noise.noise(v * 25) * .35), n=18, m=9)
    for i in (-1, 0, 1): k.tube([(-.05, .087 - abs(i) * .008, i * .03), (0, .101 - abs(i) * .006, i * .03), (.05, .087 - abs(i) * .008, i * .03)], [.001, .007, .001], "#f1dfb8", "soft", 6)
def baguette(k, x=0, z=0, y=.03, L=.5):
    k.tube([(x + (-.5 + i / 12) * L, y, z) for i in range(13)], [.006] + [.03 * min(1, .55 + .16 * min(i, 12 - i)) for i in range(1, 12)] + [.006], baked(.06), "soft", 10)
    for i in range(5): t = (i - 2) * L * .16; k.tube([(x + t - .03, y + .027, z - .012), (x + t, y + .032, z), (x + t + .03, y + .027, z + .012)], [.001, .007, .001], CRUMB, "soft", 5)
def bagel(k, x=0, y=.02, z=0, r=.036):
    n, m = 18, 9; p = [(x + C(a) * (r + C(b) * r * .56), y + S(b) * r * .52, z + S(a) * (r + C(b) * r * .56)) for a in (math.tau * i / n for i in range(n)) for b in (math.tau * j / m for j in range(m))]
    f = [(i * m + j, ((i + 1) % n) * m + j, ((i + 1) % n) * m + (j + 1) % m, i * m + (j + 1) % m) for i in range(n) for j in range(m)]
    k.mesh(p, [q[::-1] for q in f], lambda v: mul(mix("#e2b878", "#a5642a", .5 + (v.y - y) / (r * .7)), 1 + noise.noise(v * 80) * .15), "gloss")
    for i in range(26): a = i * 2.4; b = r * (.8 + .4 * ((i * 7) % 5) / 4); k.ball(x + C(a) * b, y + r * .5, z + S(a) * b, .003, .0015, .002, "#f4e6c0", n=5, m=3)
def croissant(k, x=0, y=0, z=0, ry=0, s=1):
    with k.at(x, y, z, ry=ry, s=s):
        for i in range(9):
            t = (i - 4) / 4; a = t * 1.25; r = .031 * (1 - abs(t) ** 1.7 * .72); q = (S(a) * .068, r * .92, (1 - C(a)) * .068)
            with k.at(*q, ry=-math.degrees(a)): k.lathe_x(0, 0, [(r * .72, -.013), (r, -.004), (r * .97, .006), (r * .7, .013)], lambda v: mul(mix("#e4b063", "#9a5520", .35 + v.y / r * .5 + abs(v.x) * 16), 1 + noise.noise(v * 70) * .2), 12)
def lathe_x(self, y, z, prof, color, n=12):
    with self.at(0, y, z, rz=-90): self.lathe(0, 0, prof, lambda v: color(Vector((v.y, -v.x, v.z))), "gloss", n)
Item.lathe_x = lathe_x
def bun(k, x=0, y=0, z=0, r=.035, seeds=0, c=None):
    k.lathe(x, z, [(r * .8, y), (r, y + r * .25), (r * .93, y + r * .62), (r * .6, y + r * .93), (.0005, y + r * 1.03)], c or (lambda v: mul(mix("#e8bd76", "#b06a27", (v.y - y) / r * 1.1), 1 + noise.noise(v * 60) * .08)), "gloss", 16)
    for i in range(seeds): a = i * 2.4; q = r * .72 * math.sqrt(i / seeds); k.ball(x + C(a) * q, y + r * (1.02 - .55 * (q / r) ** 2.2), z + S(a) * q, .0032, .0016, .0021, "#f7ebc8", n=5, m=3)
def muffin(k, x=0, y=0, z=0, berry="#46507e"):
    n = 24; k.lathe(x, z, [(.022, y), (.031, y + .036)], lambda v: mul("#f0e6d2", 1 + .22 * S(math.atan2(v.z - z, v.x - x) * 12)), "soft", n); k.ball(x, y + .042, z, .039, .024, .039, skin("#cf9246", "#a9652a", h=.03, speck=.3), n=14, m=8, wob=.18)
    for i in range(7): a = i * 2.4; q = .027 * math.sqrt(i / 7); k.ball(x + C(a) * q, y + .063 - q * .3, z + S(a) * q, .006, .005, .006, berry, "gloss", 6, 4)
def donut(k, x=0, y=.016, z=0, icing="#e58aa6"):
    bagel_r = .03; bagel(k, x, y, z, bagel_r); n, m = 18, 5; p = [(x + C(a) * (bagel_r + C(b) * .0185), y + .002 + S(b) * .0185, z + S(a) * (bagel_r + C(b) * .0185)) for a in (math.tau * i / n for i in range(n)) for b in (.15 + 2.84 * j / m for j in range(m + 1))]; w = m + 1
    k.mesh(p, [(i * w + j, i * w + j + 1, ((i + 1) % n) * w + j + 1, ((i + 1) % n) * w + j) for i in range(n) for j in range(m)], icing, "gloss")
    for i in range(18): a = i * 2.4; q = bagel_r + .01 * S(i * 5); k.box(x + C(a) * q, y + .0205, z + S(a) * q, .006, .002, .002, ("#fff4dc", "#5cb0d8", "#f2c23e", "#8fcf6a")[i % 4])
def cake(k, x=0, y=0, z=0, r=.1, body="#5a3220", ice="#3b1f14", top="berry", h=.085):
    k.lathe(x, z, [(r, y), (r, y + h * .3), (r * 1.005, y + h * .3), (r * 1.005, y + h * .36), (r, y + h * .36), (r, y + h * .66), (r * 1.005, y + h * .66), (r * 1.005, y + h * .72), (r, y + h * .72), (r, y + h * .93), (r * .95, y + h), (.0005, y + h)], ice, "gloss", 28)
    for i in range(12):
        a = i * math.tau / 12; X, Z = x + C(a) * r * .8, z + S(a) * r * .8; k.lathe(X, Z, [(r * .13, y + h), (r * .15, y + h + r * .05), (r * .08, y + h + r * .13), (.0005, y + h + r * .2)], "#f7eddc" if body != "#f0dfb8" else "#f3b8c6", "gloss", 8, cap=False)
        if top == "berry" and i % 2 == 0: strawberry(k, X, y + h + r * .2, Z, r * .12, i * 60)
def slice_(k, x=0, y=0, z=0, body="#5a3220", ice="#3b1f14", ry=0, cream="#f7eddc"):
    with k.at(x, y, z, ry=ry):
        o = [(0, -.075), (.036, .03), (.019, .038), (0, .0405), (-.019, .038), (-.036, .03)]
        for y0, y1, c in ((0, .02, body), (.02, .026, cream), (.026, .046, body), (.046, .052, cream), (.052, .07, body), (.07, .078, ice)): k.slab(o, y0, y1, (lambda v, c=c: mul(c, 1 + noise.noise(v * 200) * .25)), "soft")
        k.lathe(0, .018, [(.011, .078), (.013, .083), (.006, .091), (.0005, .097)], cream, "gloss", 8); strawberry(k, 0, .1, .018, .011)

# ---------------------------------------------------------------- meat and fish
def tray(k, w=.2, d=.14, c="#22272a"):
    k.box(0, .004, 0, w, .008, d, c, "gloss", .003)
    for x, z, a, b in ((0, -d / 2, w, .006), (0, d / 2, w, .006), (-w / 2, 0, .006, d), (w / 2, 0, .006, d)): k.box(x, .013, z, a, .026, b, c, "gloss", .0025)
def film(k, cell=None, w=.2, d=.14, h=.034):
    k.box(0, h, 0, w * .97, .001, d * .97, "#ffffff", "clear")
    if cell is not None: k.decal(w * .24, h + .002, -d * .22, w * .42, d * .42, cell, "U")
MEAT, FAT = "#a32a28", "#efd9c4"
def steak(k, x=0, y=.01, z=0, s=1, cooked=False, ry=0):
    a, b = (MEAT, FAT) if not cooked else ("#6d3a20", "#a8733f")
    with k.at(x, y, z, ry=ry, s=s):
        o = [((.062 + .012 * S(t * 2 + .5)) * C(t), (.04 + .008 * C(t * 3)) * S(t)) for t in (math.tau * i / 22 for i in range(22))]; k.slab(o, 0, .017, b, "gloss"); q = [(p * .92, r * .88) for p, r in o]; k.slab(q, .001, .0186, lambda v: mix(a, b, (noise.noise(v * 95 + Vector((3, 0, 0))) - .18) * 4) if not cooked else mul(a, 1 + noise.noise(v * 120) * .5), "gloss")
        if cooked: [k.box((i - 2) * .02, .0192, 0, .0035, .0012, .062, "#2c1509") for i in range(5)]
def mince(k):
    for i in range(46): a = i * 2.4; r = .062 * math.sqrt(i / 46); k.tube([(C(a) * r * 1.15 - .012, .014 + (i % 3) * .005, S(a) * r * .75), (C(a) * r * 1.15, .019 + (i % 3) * .005, S(a) * r * .75 + .006), (C(a) * r * 1.15 + .013, .013 + (i % 3) * .005, S(a) * r * .75 - .003)], .0042, mix("#b3322c", "#e0a08c", ((i * 7) % 5) / 6), "gloss", 5)
def breast(k, x=0, z=0, y=.01, ry=0, cooked=False):
    with k.at(x, y, z, ry=ry): k.ball(0, .016, 0, .062, .019, .036, skin("#e3a892" if not cooked else "#c47a2f", "#f0c9b5" if not cooked else "#8e4a1a", h=.02, speck=.12), "gloss", 16, 8, wob=.3)
def drumstick(k, x=0, y=.02, z=0, ry=0):
    with k.at(x, y, z, ry=ry): k.tube([(-.055, 0, 0), (-.04, 0, 0), (-.02, .002, 0), (0, .003, 0), (.02, .002, 0), (.036, 0, 0)], [.008, .024, .029, .024, .013, .008], skin("#c8762c", "#8a4214", h=.02, speck=.35), "gloss", 12); k.tube([(.03, 0, 0), (.066, 0, 0)], .0055, "#f1e6d0", "soft", 7); k.ball(.069, 0, .004, .008, .008, .007, "#f1e6d0"); k.ball(.069, 0, -.004, .008, .008, .007, "#f1e6d0")
def sausage(k, z=0, y=.022, c="#b9583c", x=0, L=.12, r=.013): k.tube([(x + (-.5 + i / 8) * L, y + .004 * S(i / 8 * 3.14), z + .006 * S(i / 8 * 3.14)) for i in range(9)], [r * .4, r * .92, r, r, r, r, r, r * .92, r * .4], skin(c, mul(c, 1.3), h=.015), "gloss", 9)
def fillet(k, x=0, y=.01, z=0, ry=0, cooked=False):
    with k.at(x, y, z, ry=ry): k.box(0, .012, 0, .13, .024, .05, lambda v: mix("#ee7c4c" if not cooked else "#e39a68", "#fbd3b8", (S((v.x + abs(v.z) * .8) * 330) - .55) * 2.2), "gloss", .01); k.box(0, .001, 0, .126, .003, .046, "#8b9498", "gloss")
def prawn(k, x=0, y=.02, z=0, ry=0, c="#f08a62"):
    with k.at(x, y, z, ry=ry): k.tube([(C(.4 + i * .5) * .02, 0, S(.4 + i * .5) * .02) for i in range(9)], [.003, .008, .0085, .0082, .0075, .0065, .0055, .004, .007], lambda v: mix(c, "#fbd9c6", (S(math.atan2(v.z, v.x) * 9) - .1) * .9), "gloss", 7)
def fish(k, x=0, y=.026, z=0, s=1, ry=0):
    with k.at(x, y, z, ry=ry, s=s):
        n, sec = 10, [(-.13, .004, .002), (-.115, .017, .01), (-.085, .029, .017), (-.045, .036, .02), (0, .035, .019), (.045, .026, .014), (.08, .014, .008), (.1, .009, .004)]
        p = [(a, 0 + C(t) * b, S(t) * c) for a, b, c in sec for t in (math.tau * i / n for i in range(n))]; k.mesh([(q[0], q[2], q[1]) for q in p], [(i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n) for i in range(len(sec) - 1) for j in range(n)], lambda v: mul(mix("#dfe6e6", "#55717c", .5 + v.z * 26), 1 + .3 * S(v.x * 700) * S(v.z * 600)), "gloss", None, (0, 0, 0))
        for g in (1, -1): k.mesh([(.095, 0, 0), (.145, .002, g * .035), (.128, 0, 0)], [(0, 1, 2)], "#5c747c", "gloss")
        k.mesh([(-.03, .003, .033), (.03, .003, .03), (.02, .004, .054)], [(0, 1, 2)], "#5c747c", "gloss"); k.ball(-.103, .009, .006, .005, .003, .005, "#f2efe0", "gloss", 8, 4); k.ball(-.103, .0115, .006, .0028, .002, .0028, "#101418", "gloss", 6, 4)
def egg(k, x, y, z, c="#d9a877"): k.lathe(x, z, [(.0005, y), (.013, y + .004), (.0205, y + .016), (.0212, y + .025), (.017, y + .042), (.009, y + .052), (.0005, y + .055)], skin(c, mul(c, 1.12), speck=.06), "soft", 12, cap=False)
def eggs(k):
    k.box(0, .013, 0, .16, .026, .11, "#8e9aa0", r=.006)
    for i in range(6): egg(k, (i % 3 - 1) * .048, .012, (i // 3 - .5) * .048, ("#d9a877", "#c9925d", "#e3bb8d")[i % 3])
    with k.at(0, .026, .056, rx=-72): k.box(0, .006, .052, .16, .02, .104, "#8e9aa0", r=.006)
def cheese(k):
    o = [(-.08, -.04), (.07, -.045), (.075, .04), (-.075, .045)]; o = [(-.085, 0), (.06, -.05), (.072, 0), (.06, .05)]; k.slab(o, 0, .055, "#eeb53a", "soft"); k.slab([(.06, -.051), (.074, 0), (.06, .051), (.0565, 0)], 0, .056, "#c65a24", "gloss")
    for x, y, r in ((-.02, .02, .009), (.018, .036, .007), (.036, .015, .008), (-.045, .035, .005)): k.ball(x, y, -.0205 - (x + .02) * .345, r, r, .002, "#b97f1c")
    for x, z, r in ((0, 0, .01), (.03, .02, .007), (.02, -.022, .006)): k.ball(x, .0552, z, r, .0008, r, "#c98d22")

# ---------------------------------------------------------------- served dishes
CHINA = "#f4f1ea"
def plate(k, r=.125, rim=None):
    k.lathe(0, 0, [(r * .55, 0), (r * .6, .004), (r * .97, .014), (r, .017), (r * .98, .0195), (r * .7, .0095), (.0005, .0085)], CHINA, "gloss", 32)
    if rim: k.lathe(0, 0, [(r * .9, .0178), (r * .955, .0198)], rim, "gloss", 32, cap=False)
def cutlery(k, x=.155):
    st = "#cfd4d6"; k.box(-x, .003, .03, .008, .003, .1, st, "metal", .001); k.box(-x, .003, -.035, .006, .002, .04, st, "metal"); k.slab([(-x - .011, -.05), (-x + .011, -.05), (-x + .009, -.072), (-x - .009, -.072)], .002, .004, st, "metal")
    for i in range(4): k.box(-x - .0087 + i * .0058, .003, -.088, .0026, .002, .034, st, "metal")
    k.box(x, .003, .04, .01, .004, .085, st, "metal", .0015); k.slab([(x - .006, 0), (x + .008, 0), (x + .008, -.075), (x + .002, -.1), (x - .006, -.09)], .002, .0038, st, "metal")
def bowl(k, r=.09, c=CHINA, fill=None, h=.055): k.lathe(0, 0, [(r * .45, 0), (r * .5, .004), (r * .85, h * .5), (r, h), (r * .96, h + .002), (r * .8, h * .55), (r * .4, .01), (.0005, .009)], c, "gloss", 28); fill and k.lathe(0, 0, [(r * .9, h * .78), (.0005, h * .82)], fill, "gloss", 28, cap=False)
def leafbed(k, r, y, n=16, cols=("#5d9a33", "#86b84a", "#3f7a2e")): [sprig(k, C(i * 2.4) * r * math.sqrt(i / n), y, S(i * 2.4) * r * math.sqrt(i / n), .034, [cols[i % 3]], 3, .5) for i in range(n)]
def burger(k, meat="#5b2f1a", cheesy=True, s=1):
    plate(k); cutlery(k)
    with k.at(-.025, .009, 0, s=1.25 * s):
        k.lathe(0, 0, [(.042, 0), (.047, .006), (.046, .014), (.0005, .015)], "#d9a052", "soft", 18); sprig(k, 0, .014, 0, .055, ["#6fa83a", "#86bd4c"], 11, .08, .5); k.lathe(0, 0, [(.045, .015), (.049, .022), (.045, .031), (.0005, .032)], skin(meat, mul(meat, .6), speck=.6), "soft", 18)
        if cheesy: k.mesh([(-.05, .026, -.02), (-.02, .032, -.045), (.05, .024, .02), (.02, .032, .045), (0, .033, 0), (-.048, .031, .03), (.048, .031, -.03)], [(0, 1, 4), (1, 6, 4), (6, 2, 4), (2, 3, 4), (3, 5, 4), (5, 0, 4)], "#f2b01e", "gloss")
        k.lathe(0, 0, [(.041, .032), (.042, .038), (.0005, .039)], "#d23a22", "gloss", 16); bun(k, 0, .038, 0, .049, 40)
    for i in range(11): k_fry(k, .075 + .008 * S(i * 3), .013 + (i // 4) * .008, -.04 + (i % 4) * .024, i * 37 % 60 - 30)
def k_fry(k, x, y, z, ry, L=.055):
    with k.at(x, y, z, ry=ry): k.box(0, .0035, 0, L, .008, .008, lambda v: mix("#f2c65a", "#c98a2c", abs(v.x) * 34 - .3), "soft", .0015)
def fries(k):
    bowl(k, .075, CHINA, None, .05)
    for i in range(34): a = i * 2.4; r = .045 * math.sqrt((i % 17) / 17); k_fry2(k, C(a) * r, .035 + (i // 17) * .022, S(a) * r, i)
def k_fry2(k, x, y, z, i):
    with k.at(x, y, z, ry=i * 47, rz=35 + (i * 13) % 45): k.box(0, 0, 0, .065, .008, .008, lambda v: mix("#f4ca62", "#c98a2c", abs(v.x) * 30 - .3), "soft", .0015)
def pizza(k, kind=0):
    k.lathe(0, 0, [(.0005, .001), (.16, .001), (.165, .006), (.16, .01), (.0005, .01)], "#a9763f", "timber" if False else "soft", 30); k.lathe(0, 0, [(.13, .011), (.148, .014), (.152, .022), (.145, .031), (.134, .026), (.128, .02), (.0005, .021)], lambda v: mul(mix("#e2ad60", "#8d4b1a", noise.noise(v * 34) * 1.4 + .25), 1), "soft", 30)
    k.lathe(0, 0, [(.133, .0225), (.128, .0232), (.0005, .0236)], lambda v: mix("#b93217", "#f5cf6d", noise.noise(v * 42) * 2.2 + .72), "gloss", 40, cap=False); k.ball(0, .0235, 0, .118, .0022, .118, lambda v: mix("#b93217", "#f6d680", noise.noise(v * 36) * 2.5 + .62), "gloss", 40, 6)
    if kind: [k.lathe(C(i * 2.4) * .105 * math.sqrt((i + .5) / 13), S(i * 2.4) * .105 * math.sqrt((i + .5) / 13), [(.0145, .0245), (.0145, .0268), (.012, .0262), (.0005, .0262)], "#a5281b", "gloss", 12) for i in range(13)]
    for i in range(7): a = i * 2.4 + 1; sprig(k, C(a) * .032 * (i % 4), .027, S(a) * .032 * (i % 4), .017, ["#3f7a2e", "#5d9a33"], 2, .15, .6)
    for i in range(4): k.box(0, .0325, 0, .3, .0008, .0016, "#7b3a16") if False else None
def sushi(k, c="#ef7d4e"):
    k.box(0, .012, 0, .26, .012, .14, "#6b4527", "timber", .002); k.box(-.08, .004, 0, .014, .008, .12, "#50321c"); k.box(.08, .004, 0, .014, .008, .12, "#50321c")
    for i in range(3): x = -.085 + i * .046; k.ball(x, .031, -.03, .018, .013, .029, lambda v: mul("#f8f4e8", 1 + noise.noise(v * 330) * .12), "soft", 12, 7, .8); k.box(x, .046, -.03, .031, .008, .062, lambda v: mix(c, "#fbd9c6", (S((v.x + v.z) * 420) - .4)), "gloss", .003)
    for i in range(6):
        x, z = .058 + (i % 2) * .036, -.042 + (i // 2) * .038; k.lathe(x, z, [(.0155, .018), (.016, .043), (.0135, .0436)], "#1d2a20", "gloss", 14); k.lathe(x, z, [(.0138, .0436), (.0068, .0438)], "#faf6ea", "soft", 14, cap=False); k.lathe(x, z, [(.0068, .044), (.0005, .0445)], (c, "#86b84a")[i % 2], "gloss", 10, cap=False)
    k.ball(-.095, .026, .04, .013, .009, .012, "#9ac45a", n=9, m=5); [k.ball(-.06 + i * .008, .023, .043 + .003 * S(i * 4), .011, .002, .008, "#f3b6b8", "gloss", 7, 3) for i in range(5)]
    for z in (.058, .064): k.tube([(-.02, .021, z), (.12, .021, z + .002)], [.0022, .0034], "#2a1a12", "gloss", 6)
def sandwich(k, meat="#d98a78"):
    plate(k); cutlery(k)
    for x, ry in ((-.034, 0), (.036, 180)):
        with k.at(x, .01, 0, ry=ry): tri = [(-.034, -.05), (.034, 0), (-.034, .05)]; f = lambda s: [(a * s - (0 if s <= 1 else .001), b * s) for a, b in tri]; [k.slab(f(s), a, b, c, m) for s, a, b, c, m in ((1, 0, .013, baked(.02), "soft"), (1.07, .013, .017, "#7fb344", "leaf"), (1.02, .017, .024, meat, "gloss"), (1.03, .024, .028, "#f2c23e", "gloss"), (1.02, .028, .034, "#cf3a22", "gloss"), (1.06, .034, .037, "#6fa83a", "leaf"), (1, .037, .051, baked(.06), "soft"))]
def hotdog(k):
    plate(k); cutlery(k)
    for z in (-.018, .018): k.tube([(-.08 + i * .02, .026, z) for i in range(9)], [.008, .017, .019, .02, .02, .02, .019, .017, .008], baked(.05), "gloss", 10)
    sausage(k, 0, .037, "#a5432a", 0, .185, .0135); k.tube([(-.075 + i * .0075, .0512, .0075 * S(i * 1.5)) for i in range(21)], .0026, "#efb51d", "gloss", 6)
def pie(k):
    plate(k); k.lathe(0, 0, [(.072, .009), (.09, .036), (.096, .038), (.09, .043), (.0005, .046)], baked(.05), "soft", 28)
    for a in range(-3, 4):
        w = math.sqrt(max(0, .08 ** 2 - (a * .022) ** 2)); k.box(0, .047, a * .022, 2 * w, .004, .011, "#dda257", r=.0015); k.box(a * .022, .05, 0, .011, .004, 2 * w, "#d2934a", r=.0015)
    for i in range(30): a = i * 2.4; r = .076 * math.sqrt(i / 30); k.ball(C(a) * r, .0455, S(a) * r, .006, .0025, .006, "#a3202c", "gloss", 6, 4)
def pancakes(k):
    plate(k); cutlery(k); [k.ball(.002 * S(i * 3), .017 + i * .0125, .002 * C(i * 3), .062, .0072, .062, lambda v: mix("#e8bd76", "#a9682a", .5 + noise.noise(v * 40)) if abs(v.y - .017) % .0125 > .003 else lin("#f0d49a"), "soft", 20, 6, .75) for i in range(4)]
    k.box(.005, .067, 0, .022, .009, .02, "#f7df86", "gloss", .003)
    for i in range(9): a = i * .7; k.tube([(C(a) * .03, .0625, S(a) * .03), (C(a) * .058, .06, S(a) * .058), (C(a) * .065, .045 - .02 * (i % 3) / 2, S(a) * .065)], [.004, .0045, .0035], "#8a4110", "gloss", 6)
    [k.ball(C(i * 2) * .035, .066, S(i * 2) * .035, .007, .0065, .007, "#33466f", "gloss", 7, 5) for i in range(4)]
def greens(k, x=.06, z=0): [k.tube([(x - .02 + .003 * i, .014 + (i % 3) * .004, z - .04 + i * .009), (x + .035, .016 + (i % 3) * .004, z - .035 + i * .009)], [.0032, .0042], "#5f9a3a", "gloss", 6) for i in range(7)]; [k.ball(x + .005 + .02 * (i % 2), .021, z + .035 + .012 * (i // 2), .012, .011, .012, "#cf3a22", "gloss", 9, 6) for i in range(3)]
def roast(k, x, z, n=5): [k.ball(x + C(i * 2.2) * .02, .02, z + S(i * 2.2) * .02, .015, .011, .012, skin("#dca548", "#9c5a1f", h=.01, speck=.3), "soft", 9, 6, .8) for i in range(n)]
def mains(k, what):
    plate(k); cutlery(k)
    if what == "steak": steak(k, -.03, .01, 0, 1, True, 20); sprig(k, -.03, .029, 0, .025, ["#3f7a2e"], 4, .3)
    elif what == "fish": fillet(k, -.03, .01, -.01, 15, True); k.slab([(-.05 + C(a / 8 * math.pi) * .018, .04 + S(a / 8 * math.pi) * .018) for a in range(16)], .012, .016, "#e9c42a", "gloss", "#f8ec9c")
    else: drumstick(k, -.035, .034, -.02, 20); drumstick(k, -.03, .034, .035, -10)
    greens(k); roast(k, .01, .07 if what != "fish" else .075)
def salad(k):
    bowl(k, .1, CHINA, "#4f8a2f", .058); leafbed(k, .07, .043, 18); [k.ball(C(i * 2.1) * .05, .066, S(i * 2.1) * .05, .013, .012, .013, "#d23a22", "gloss", 9, 6) for i in range(5)]; [k.slab([(C(i * 1.7 + 1) * .055 + C(a / 6 * math.pi) * .014, S(i * 1.7 + 1) * .055 + S(a / 6 * math.pi) * .014) for a in range(12)], .062, .065, "#4b7a2c", "gloss", "#cfe0a0") for i in range(4)]; [k.box(C(i * 2.6) * .035, .068, S(i * 2.6) * .035, .014, .012, .014, "#faf6ea", r=.002) for i in range(5)]
def soup(k, c): bowl(k, .095, CHINA, c, .055); [k.tube([(C(a) * r, .0455, S(a) * r) for a, r in ((i * .5, .008 + i * .0036) for i in range(12))], .002, "#f7efdc", "gloss", 5)]; sprig(k, .01, .046, 0, .018, ["#3f7a2e", "#5d9a33"], 6, .25)
def pasta(k, sauce, white=False):
    bowl(k, .105, CHINA, "#ecc672", .05)
    for i in range(26): a = i * 2.4; r = .05 * math.sqrt(i / 26); k.tube([(C(a + t * .5) * (r + .016 * S(t * 1.3 + i)), .045 + .006 * S(t + i) + .014 * (1 - r / .05), S(a + t * .5) * (r + .016 * S(t * 1.3 + i))) for t in range(8)], .0028, "#f0cf7e", "gloss", 5)
    k.ball(0, .063, 0, .036, .012, .034, skin(sauce, mul(sauce, 1.4), speck=.4), "gloss", 14, 7, wob=.35); [k.ball(C(i * 2.1) * .02, .074, S(i * 2.1) * .02, .009, .008, .009, "#6d3a20", n=8, m=5) for i in range(0 if white else 4)]; sprig(k, 0, .075, 0, .02, ["#3f7a2e", "#5d9a33"], 5, .3)
def ricebowl(k, top="#6d3a20", rice=True):
    bowl(k, .09, "#2f4a56", "#f8f4e8" if rice else "#e7bb6a", .062); k.ball(0, .048, 0, .072, .018, .072, lambda v: mul("#fbf7ec" if rice else "#e9c274", 1 + noise.noise(v * 300) * .2), n=18, m=7)
    for i in range(9): k.box(-.03 + .016 * (i % 3), .068, -.03 + .02 * (i // 3), .02, .007, .014, skin(top, mul(top, 1.4), speck=.4), "gloss", .002)
    [k.ball(.035 + .012 * C(i * 2), .066, .012 * S(i * 2) + .02, .011, .01, .011, lambda v: mul("#4f8a2f", 1 + noise.noise(v * 300) * .6), "leaf", 7, 5) for i in range(4)]; [k.box(.03, .066, -.032 + i * .008, .032, .004, .005, "#ea7a1e", r=.001) for i in range(4)]; [k.ball(C(i * 2.4) * .045, .067, S(i * 2.4) * .04, .003, .0015, .002, "#f7ebc8", n=5, m=3) for i in range(14)]
def dessert(k, c=("#f6e4b8", "#e79aac", "#6b3d24")):
    k.lathe(0, 0, [(.036, 0), (.038, .004), (.006, .012), (.006, .04), (.03, .05), (.058, .085), (.0565, .086), (.028, .054), (.0005, .05)], "#dfeaec", "gloss", 22)
    for i in range(3): a = i * 2.09; k.ball(C(a) * .022, .089, S(a) * .022, .0245, .0235, .0245, (lambda v, c=c[i]: mul(c, 1 + noise.noise(v * 170) * .28)), "soft", 14, 9, wob=.1)
    k.ball(0, .117, 0, .02, .017, .02, "#fbf7ec", "gloss", 10, 6, wob=.3); k.ball(0, .137, 0, .009, .009, .009, "#b5151d", "gloss", 9, 6); k.tube([(.03, .09, .02), (.062, .15, .03)], .006, "#c98a3c", "soft", 7)
def cup(k, drink="#4a2614", foam=None, c=CHINA):
    k.lathe(0, 0, [(.04, 0), (.045, .003), (.072, .011), (.0725, .0125), (.04, .006), (.0005, .006)], c, "gloss", 26); k.lathe(0, 0, [(.022, .007), (.024, .01), (.036, .035), (.041, .066), (.039, .067), (.034, .036), (.02, .013), (.0005, .013)], c, "gloss", 24)
    k.lathe(0, 0, [(.0375, .058), (.0005, .0585)], lambda v: mix(drink, foam, 1.6 - abs(math.hypot(v.x, v.z) - .012) * 120 + noise.noise(v * 60)) if foam else drink, "gloss", 28, cap=False)
    if foam: k.mesh([(0, .0592, .02), (.014, .0592, .002), (.007, .0592, -.01), (0, .0592, -.004), (-.007, .0592, -.01), (-.014, .0592, .002)], [(0, 1, 2, 3), (0, 3, 4, 5)], "#fbf5e6", "gloss")
    k.tube([(.037, .052, 0), (.055, .055, 0), (.061, .042, 0), (.054, .027, 0), (.033, .024, 0)], .004, c, "gloss", 7); k.box(.02, .013, -.055, .07, .002, .006, "#cfd4d6", "metal", .0008); k.ball(-.02, .014, -.055, .011, .002, .007, "#cfd4d6", "metal", 9, 4)
def glass(k, drink="#7a3a16", fruit="#e9c42a"):
    k.lathe(0, 0, [(.0275, .003), (.034, .105)], drink, "gloss", 20); k.lathe(0, 0, [(.028, 0), (.0295, .004), (.0365, .13), (.0375, .13)], "#ffffff", "clear", 22); [k.box(.012 * C(i * 2.1), .104, .012 * S(i * 2.1), .017, .015, .017, "#e4f1f4", "gloss", .003) for i in range(3)]
    with k.at(.034, .13, 0, rz=80): k.lathe(0, 0, [(.02, -.002), (.02, .002)], fruit, "gloss", 14)
    k.tube([(-.012, .02, .005), (.004, .13, .004), (.012, .168, .002)], .003, "#d8453c", "gloss", 6)
