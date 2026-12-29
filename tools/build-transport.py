"""Eastport airport, Eastgate railway and their vehicles.

Run: blender --background --factory-startup --python-exit-code 3 --python tools/build-transport.py
Places are written in city coordinates: X(world x) turns them into kit space, because Unity mirrors x.
Surfaces "road", "paving" and "marks" become the city's own street materials; "clear" is see-through glazing.
"""
from pathlib import Path
import sys
works_ = (Path(__file__).resolve().parent / "build-factories.py").read_text(encoding="utf-8")
TRANSPORT = True
head_, tail_ = works_.split("\nmotors(); steel();")
exec(compile(head_.replace("__file__", repr(str(Path(__file__).resolve()))) + "\ndef check(" + tail_.split("\ndef check(")[1].split('\nif __name__ ==')[0], "build-factories.py", "exec"))
AX = 440.; RX = 278.
NAVY, TEAL = "#24507a", "#1f7f86"
def flat(k, x0, z0, x1, z1, y, colour, mat="marks", thick=0):
    if thick: k.box(((x0 + x1) / 2, y - thick / 2, (z0 + z1) / 2), (abs(x1 - x0), thick, abs(z1 - z0)), colour, mat)
    else: k.poly([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], colour, mat, (x0, y - 5, z0))

# ---------------------------------------------------------------- airliner: nose towards -z, wheels 1.9 below its origin
def airliner(name, tail, belly):
    k = Kit(name, 5); n = 40; k.shaded = True; k.ground = -1.9; W_ = "#f4f5f2"
    prof = [(-15, .05, -.35), (-14.6, .55, -.3), (-13.8, 1.05, -.2), (-13.15, 1.3, -.13), (-12.6, 1.5, -.08), (-11, 1.8, 0), (-6, 1.85, 0), (0, 1.85, 0), (5.5, 1.85, 0), (8.5, 1.62, .2), (11.5, 1.05, .62), (13.8, .55, .95), (14.8, .16, 1.15)]
    ring = lambda z, r, y: [(math.cos(i * math.tau / n) * r, 1.35 + y + math.sin(i * math.tau / n) * r, z) for i in range(n)]
    for (z0, r0, y0), (z1, r1, y1) in zip(prof, prof[1:]):
        a, b = ring(z0, r0, y0), ring(z1, r1, y1)
        for i in range(n): j = (i + 1) % n; cockpit = z0 == -13.8 and 2 <= i <= 17; k.poly([a[i], a[j], b[j], b[i]], "#26343c" if cockpit else belly if i in range(n * 5 // 8 - 1, n * 7 // 8 + 1) else W_, "glass" if cockpit else "solid", (0, 1.35 + (y0 + y1) / 2, (z0 + z1) / 2))
    for e in (-1, 1):
        for i in range(30):   # cabin windows and doors
            z = -10.4 + i * .62
            if i in (0, 1, 14, 28, 29): continue
            k.poly([(e * 1.845, 1.72, z - .13), (e * 1.845, 1.72, z + .13), (e * 1.80, 2.06, z + .13), (e * 1.80, 2.06, z - .13)], "#33454f", "glass", (0, 1.7, z))
        for z in (-10.15, -1.7, 7.15): x = 1.87 if z < 7 else 1.79; k.hull([[(e * x, .95, z - .42), (e * x, .95, z + .42), (e * (x - .12), 2.35, z + .42), (e * (x - .12), 2.35, z - .42)]], "#c3cccf") if False else k.poly([(e * x, .98, z - .4), (e * x, .98, z + .4), (e * (x - .09), 2.3, z + .4), (e * (x - .09), 2.3, z - .4)], "#bcc7cb", center=(0, 1.6, z))
        k.poly([(e * 1.876, 1.18, -9.4), (e * 1.876, 1.18, 6.6), (e * 1.868, 1.42, 6.6), (e * 1.868, 1.42, -9.4)], tail, center=(0, 1.3, 0))
        # Swept wing with winglet, flap line, engine and pylon.
        def slab_(pts, t0, t1, c):
            top = [(e * x, y + (t0 if x < 5 else t1) / 2, z) for x, y, z in pts]; low = [(x, y - (t0 if abs(x) < 5 else t1), z) for x, y, z in top]; k.hull([top, low] + [[top[i], top[(i + 1) % 4], low[(i + 1) % 4], low[i]] for i in range(4)], c)
        slab_([(1.2, .75, -3.6), (13, 1.5, 3.4), (13, 1.5, 4.7), (1.2, .75, 2.6)], .42, .12, "#d3dadc"); slab_([(12.9, 1.5, 3.4), (13.5, 3.1, 4.6), (13.5, 3.1, 5.2), (12.9, 1.5, 4.7)], .1, .1, tail)
        k.hull([[(e * 2, 1.0, 1.9), (e * 12.6, 1.62, 4.35), (e * 12.6, 1.62, 4.44), (e * 2, 1.0, 2.05)]], "#9aa5a8")
        slab_([(.4, 2.75, 10.6), (4.9, 3.0, 13.2), (4.9, 3.0, 14.2), (.4, 2.75, 13.4)], .2, .1, "#d3dadc")
        x = e * 4.6; branch(k, (x, -.15, -3.7), (x, -.15, -.6), .92, "#eceeea", 16, r2=.7); branch(k, (x, -.15, -4), (x, -.15, -3.7), .82, "#c9ced0", 16, r2=.95); branch(k, (x, -.15, -4.02), (x, -.15, -3.95), .74, "#26343c", 16); branch(k, (x, -.15, -4.3), (x, -.15, -4), .05, STEEL, 8, r2=.28); branch(k, (x, -.15, -.6), (x, -.15, .3), .48, "#7d868a", 12, r2=.25); k.box((x, .72, -1.9), (.24, .9, 2.6), "#d3dadc")
        # Main gear.
        k.box((e * 2.1, -.5, 1.4), (.2, 1.9, .2), STEEL); [wheel(k, e * 2.1 + o, -1.42, 1.4, .48, .26) for o in (-.26, .26)]
        k.box((e * 13.5, 3.12, 4.9), (.12, .12, .3), RED if e > 0 else "#3fbf6a", "lit")
    fin = [(0, 2.9, 8.6), (0, 7.4, 13.4), (0, 7.4, 15), (0, 2.6, 13.8)]
    for e in (-1, 1): k.poly([(e * (.2 if i in (0, 3) else .08), y, z) for i, (_, y, z) in enumerate(fin)], tail, center=(-e, 5, 12)); k.poly([(e * .15, 4.9, 12.4), (e * .13, 5.9, 13.45), (e * .13, 5.9, 14.2), (e * .15, 4.9, 13.9)], "#f4f5f2", center=(-e, 5, 12))
    k.poly([(-.2, 2.9, 8.6), (.2, 2.9, 8.6), (.08, 7.4, 13.4), (-.08, 7.4, 13.4)], mul(rgb(tail), .8), center=(0, 4, 13)); k.poly([(-.08, 7.4, 13.4), (.08, 7.4, 13.4), (.08, 7.4, 15), (-.08, 7.4, 15)], tail, center=(0, 0, 14)); k.poly([(-.2, 2.6, 13.8), (.2, 2.6, 13.8), (.08, 7.4, 15), (-.08, 7.4, 15)], mul(rgb(tail), .8), center=(0, 4, 12))
    k.box((0, -.5, -10.6), (.16, 1.7, .16), STEEL); [wheel(k, o, -1.5, -10.6, .4, .2) for o in (-.18, .18)]; k.box((0, 3.26, -2), (.1, .3, .7), WHITE); k.box((0, -.52, 0), (.2, .12, .3), RED, "lit")
    for q in "LR":   # titles wrapped round the fuselage so no letter sinks into it
        t = Kit("t"); lettering(Side(t, 0, 0, 3.72, 0, q), "EASTPORT AIR", 2.5, 0, .7, NAVY, u=-5 if q == "L" else 5); (v, f, c, uv) = t.parts["lit"]; e = 1 if v[0].x > 0 else -1
        for g in f: k.poly([(e * (math.sqrt(max(.01, 1.85 ** 2 - (v[i].y - 1.35) ** 2)) + .035), v[i].y, v[i].z) for i in g], NAVY, "lit", (0, 1.35, v[g[0]].z))
    return k

# ---------------------------------------------------------------- airfield vehicles (front -z)
def tug(colour="#e3bd4a"): return prop("BaggageTug", colour)
def lightplane(c): # small propeller plane, nose -z
    k = Kit("light"); branch(k, (0, 1.3, -2.6), (0, 1.3, .4), .5, WHITE, 10, r2=.62); branch(k, (0, 1.3, .4), (0, 1.55, 4), .62, WHITE, 10, r2=.12); k.box((0, 1.95, -.4), (.95, .6, 1.5), "#3d525c", "glass"); k.box((0, 2.3, -.3), (10, .14, 1.4), WHITE, bottom=True); [k.box((e * 4.4, 2.31, -.3), (1.2, .16, 1.42), c, bottom=True) for e in (-1, 1)]; k.box((0, 1.6, 3.6), (3.2, .1, .8), WHITE, bottom=True); k.hull([[(0.05, 1.6, 3), (.05, 2.9, 3.8), (.05, 2.9, 4.4), (.05, 1.6, 4.2)], [(-.05, 1.6, 3), (-.05, 2.9, 3.8), (-.05, 2.9, 4.4), (-.05, 1.6, 4.2)]], c); k.box((0, 1.3, -2.75), (.12, 1.9, .06), DARK); branch(k, (0, 1.3, -3), (0, 1.3, -2.6), .05, c, 8, r2=.3); [wheel(k, x, .3, z, .3, .16) for x, z in ((-.9, 0), (.9, 0), (0, -2))]; [k.box((e * .7, .8, 0), (.06, .9, .06), STEEL) for e in (-1, 1)]; return k

# ---------------------------------------------------------------- Eastport airport
# ---------------------------------------------------------------- inside the terminal
SCREEN, FRAME, OAK, CLEAN = "#10181d", "#23292c", "#a87f55", "#eceae3"
FLIGHTS = (("10:05", "LISBON", "EA 214", "BOARDING"), ("10:20", "OSLO", "EA 077", "GATE 3"), ("10:45", "ATHENS", "EA 391", "ON TIME"), ("11:10", "DUBLIN", "EA 128", "ON TIME"), ("11:25", "CAIRO", "EA 560", "DELAYED"), ("11:50", "MADRID", "EA 302", "ON TIME"), ("12:15", "VIENNA", "EA 448", "ON TIME"))
def screen(k, x, y, z, w, h, side="F", lines=(), size=.09, colour="#e9f3f5"):
    """A thin dark monitor with real lines of text on it."""
    rbox(k, (x, y, z), (w, h, .05), FRAME, .012); s = Side(k, x, z, w, .05, side); s.box(0, y, .004, w - .05, h - .05, .008, SCREEN, "gloss")
    for i, t in enumerate(lines): lettering(s, t, y + (len(lines) / 2 - .5 - i) * size * 1.45, .014, size, colour if i else "#ffd27a")
def check_in(k, x, y, z, n):
    """Three staffed desks under a sign on posts, with bag scales, a belt behind and a roped queue. Passengers stand at -z."""
    k.box((x, y + .01, z + .2), (6.3, .02, 3.2), "#8d9496", "soft")
    for i in range(3):
        cx = x + (i - 1) * 2.0; a = cx - .32
        rbox(k, (a, y + .06, z), (1.16, .12, .62), FRAME, .01); rbox(k, (a, y + .56, z), (1.2, .92, .66), CLEAN, .03)
        for j in range(9): rbox(k, (a - .5 + j * .125, y + .56, z - .345), (.085, .84, .03), mul(rgb(OAK), .9 + .2 * k.rnd.random()), .008)   # slatted oak front
        rbox(k, (a, y + 1.10, z - .20), (1.3, .045, .42), "#2b3134", .015, "gloss"); rbox(k, (a, y + .80, z + .28), (1.24, .035, .5), OAK, .01)   # shelf for the traveller, desk for the clerk
        k.box((a, y + 1.02, z - .355), (1.16, .035, .02), "#fff0cf", "lit")
        rbox(k, (a + .28, y + .84, z + .26), (.05, .1, .05), FRAME, .01); screen(k, a + .28, y + 1.06, z + .24, .5, .32, "B", ("CHECK-IN", "EA %d" % (214 + n * 31 + i)), .06)
        rbox(k, (a - .22, y + .83, z + .32), (.42, .02, .15), FRAME, .006); rbox(k, (a - .5, y + .87, z + .05), (.16, .12, .2), CLEAN, .02); k.box((a - .5, y + .94, z - .02), (.1, .1, .004), "#f7f7f2")
        # Bag scale beside the desk and the short belt that carries cases through.
        b = cx + .68; rbox(k, (b, y + .14, z - .12), (.68, .26, 1.0), "#7d868a", .02); rbox(k, (b, y + .29, z - .12), (.58, .04, .94), "#1d2123", .01)
        for j in range(9): k.box((b, y + .312, z - .54 + j * .105), (.56, .006, .02), "#343a3d", "soft")
        for e in (-1, 1): rbox(k, (b + e * .33, y + .36, z - .12), (.03, .16, 1.0), "#c3cacc", .008, "gloss")
        rbox(k, (b, y + .29, z + .75), (.58, .04, .8), "#1d2123", .01); rbox(k, (b, y + .14, z + .75), (.62, .26, .8), "#7d868a", .02); rbox(k, (b + .24, y + .75, z - .56), (.05, .8, .05), "#c3cacc", .01, "gloss"); rbox(k, (b + .18, y + 1.13, z - .57), (.22, .13, .05), FRAME, .01); lettering(Side(k, b + .18, z - .57, .22, .05, "F"), "%.1f" % (14.5 + (n * 3 + i) * 1.1 % 9), y + 1.13, .006, .085, "#9df0a8")
    rbox(k, (x, y + .16, z + 1.35), (6.2, .3, .62), "#7d868a", .02); rbox(k, (x, y + .33, z + 1.35), (6.2, .04, .5), "#1d2123", .01); [rbox(k, (x, y + .42, z + 1.35 + e * .29), (6.2, .14, .04), "#c3cacc", .01, "gloss") for e in (-1, 1)]
    for u, c in ((-1.9, "#a3482f"), (.6, "#2f5f8a"), (2.3, "#4f6b4a")): put(k, prop("Suitcase", c), x + u, y + .35, z + 1.35, .1)
    # The sign stands on two posts and says where each desk flies to.
    for e in (-1, 1): k.tube((x + e * 3.12, y, z + .5), .055, 3.3, "#b9c1c4", 10, mat="gloss"); k.tube((x + e * 3.12, y, z + .5), .14, .03, "#b9c1c4", 12, mat="gloss")
    rbox(k, (x, y + 2.95, z + .5), (6.4, .62, .16), "#1b2a3a", .03, "gloss")
    for i in range(3):
        t, city, code, _ = FLIGHTS[(n * 3 + i) % 7]; cx = x + (i - 1) * 2.05
        for q in "FB":
            s = Side(k, x, z + .5, 6.4, .16, q); u = (cx - x); s.box(u, y + 2.95, .006, 1.9, .5, .012, SCREEN, "gloss"); d = -1 if q == "B" else 1
            s.box(u - d * .72, y + 2.95, .016, .36, .4, .008, "#f2c14b", "soft"); lettering(s, str(n * 3 + i + 1), y + 2.95, .024, .3, "#1b1f22", u=u - d * .72); lettering(s, city, y + 3.05, .018, .2, "#ffffff", u=u + d * .2); lettering(s, code + "  " + t, y + 2.82, .018, .13, "#ffd27a", u=u + d * .2)
    # Belts between posts lead the queue to the middle desk.
    posts = [(-2.7, -2.0), (-2.7, -3.6), (-.9, -3.6), (.9, -3.6), (2.7, -3.6), (2.7, -2.0), (-1.35, -2.7), (0, -2.7), (1.35, -2.7)]
    for u, w in posts: k.tube((x + u, y, z + w), .15, .025, "#30363a", 12, .13, "gloss"); k.tube((x + u, y + .02, z + w), .026, .93, "#b9c1c4", 8, mat="gloss"); k.tube((x + u, y + .9, z + w), .036, .09, "#30363a", 8)
    for a, b in ((0, 1), (1, 2), (3, 4), (4, 5), (6, 7), (7, 8)):
        (u0, w0_), (u1, w1_) = posts[a], posts[b]; rbox(k, (x + (u0 + u1) / 2, y + .9, z + (w0_ + w1_) / 2), (max(.008, abs(u1 - u0)), .05, max(.008, abs(w1_ - w0_))), "#2f6f8a", .002)
def flight_board(k, x, z):
    """The big departures board: a slim cabinet hung from the deck above, seven flights in columns."""
    k.box((x, 4.5, z), (6.2, 2.7, .22), FRAME, "soft", bottom=True); [k.tube((x + e * 2.6, 5.85, z), .04, .5, "#b9c1c4", 8, mat="gloss") for e in (-1, 1)]
    for q in "FB":
        s = Side(k, x, z, 6.2, .22, q); d = -1 if q == "B" else 1; s.box(0, 4.5, .006, 6, 2.5, .01, SCREEN, "gloss"); s.box(0, 5.53, .014, 6, .36, .008, "#1f4e6b", "soft"); lettering(s, "DEPARTURES", 5.53, .022, .24, "#ffffff", u=-d * 1.9)
        for i, (t, city, code, state) in enumerate(FLIGHTS):
            y = 5.16 - i * .29
            for text, u, c in ((t, -2.5, "#ffd27a"), (city, -1.25, "#ffffff"), (code, .35, "#cfe3ea"), (state, 2.0, "#ff8d6b" if state == "DELAYED" else "#9df0a8")): lettering(s, text, y, .014, .17, c, u=u * d)
SHOPS = {"books": ("PAGE & PLANE", "#7a2f2a", "#cdb08a"), "cafe": ("RUNWAY CAFE", "#23493c", "#e8dcc4"), "gifts": ("EASTPORT GIFTS", "#3c2a55", "#ece6dd"), "duty": ("DUTY FREE", "#1c2024", "#f2efe8")}
def bottle(k, x, y, z, c, h=.3): k.tube((x, y, z), .042, h * .62, c, 7, .04, "gloss"); k.tube((x, y + h * .62, z), .04, h * .16, c, 7, .015, "gloss"); k.tube((x, y + h * .78, z), .016, h * .22, "#d8b25a", 6, mat="gloss")
def airside_shop(k, X, z, kind):
    """An open shop: glazed front with a wide doorway, lit shelves full of goods, a till, and the name over the door."""
    name, dark, wall_ = SHOPS[kind]; y = 6.475; b_, f_ = 467.35, 472.0; r = random.Random(kind); mid = (b_ + f_) / 2; deep = f_ - b_
    k.box((X(mid), y + .012, z), (deep, .024, 9), {"books": "#8a6242", "cafe": "#6f7370", "gifts": "#cfc7ba", "duty": "#dedbd3"}[kind], "gloss" if kind == "duty" else "soft")
    k.box((X(b_ - .06), y + 1.6, z), (.12, 3.2, 9), wall_, "soft"); [k.box((X(mid), y + 1.6, z + e * 4.44), (deep, 3.2, .12), wall_, "soft") for e in (-1, 1)]
    k.box((X(mid + .05), y + 3.26, z), (deep + .3, .14, 9.2), "#e4e2dc", "soft", bottom=True); [k.box((X(b_ + .9 + i * 1.35), y + 3.15, z), (.12, .05, 8), "#fff1d4", "lit", bottom=True) for i in range(3)]
    s = Side(k, X(mid), z, deep, 9, "L"); s.box(0, y + 2.86, 0, 9.1, .66, .16, dark, "gloss", bottom=True); lettering(s, name, y + 2.86, .09, .42, "#fff0cf"); s.box(0, y + 2.5, .02, 9.1, .04, .2, "#d8b25a", "gloss", bottom=True)
    for e in (-1, 1):   # glazing each side of a three metre doorway
        s.box(e * 3, y + .1, 0, 3, .2, .1, FRAME); s.pane(e * 3, y + 1.35, .01, 3, 2.3, "#a3c9d3", "clear"); [s.box(e * u, y + 1.3, .01, .06, 2.5, .1, FRAME) for u in (1.5, 3, 4.47)]
    goods = lambda c, q=1: mul(rgb(c), r.uniform(.8, 1.1) * q); bright = ("#b8473a", "#2f6f8a", "#d9a441", "#4f8f6a", "#6a3550", "#e6e3da", "#24374a", "#c9703f")
    def shelves(u0, u1, rows, fill, wood="#6d4f38"):   # along the back wall; o is measured from it into the room
        w_, c_ = u1 - u0, (u0 + u1) / 2; B = lambda u, h, o, su, sh, so, col, mat="soft": k.box((X(b_ + o), y + h, z + u), (so, sh, su), col, mat, bottom=True)
        for i in range(rows + 1): B(c_, .12 + i * 2.2 / rows, .2, w_, .035, .4, wood)
        for i in range(int(w_ / 1.45) + 2): B(min(u1, u0 + i * w_ / (int(w_ / 1.45) + 1)), 1.22, .2, .04, 2.3, .4, wood)
        for i in range(rows): B(c_, .10 + (i + 1) * 2.2 / rows, .37, w_, .015, .02, "#fff0cf", "lit"); fill(u0 + .06, u1 - .06, .14 + i * 2.2 / rows, B, i)
    def till(wx, u):
        k.box((X(wx), y + .5, z + u), (.62, 1, 1.7), dark, "soft"); rbox(k, (X(wx), y + 1.03, z + u), (.72, .06, 1.8), "#d9cfbf", .015, "gloss"); rbox(k, (X(wx - .05), y + 1.2, z + u + .35), (.06, .28, .36), FRAME, .012); rbox(k, (X(wx), y + 1.09, z + u + .35), (.2, .05, .2), FRAME, .01); rbox(k, (X(wx + .1), y + 1.1, z + u - .1), (.12, .06, .09), "#30363a", .01)
    if kind == "books":
        def fill(a, b, h, B, i):
            u = a
            while u < b - .05:
                w_ = r.uniform(.035, .075); t = r.uniform(.24, .34)
                if r.random() < .06: B(u + .12, h + .16, .28, .22, .32, .03, goods(r.choice(bright))); u += .27; continue
                B(u + w_ / 2, h + t / 2, .23, w_ - .004, t, .24, goods(r.choice(bright), .85)); u += w_
        shelves(-4.3, 4.3, 5, fill)
        for u in (-1.2, 1.3):
            rbox(k, (X(470), y + .38, z + u), (1.0, .76, 1.7), "#6d4f38", .03)
            for a in range(3):
                for b in range(5): n_ = r.randint(2, 6); [k.box((X(469.68 + a * .32), y + .775 + q * .032, z + u - .66 + b * .33), (.22, .028, .28), goods(r.choice(bright)), "soft") for q in range(n_)]
        till(470.8, 3.5)
    elif kind == "cafe":
        k.box((X(468.95), y + .55, z), (.7, 1.1, 5.6), dark, "soft"); rbox(k, (X(468.95), y + 1.12, z), (.84, .06, 5.7), "#d9cfbf", .015, "gloss"); [rbox(k, (X(469.32), y + .56, z - 2.7 + j * .2), (.03, .98, .15), mul(rgb(OAK), r.uniform(.88, 1.1)), .006) for j in range(28)]
        k.box((X(469.05), y + 1.5, z - 1.2), (.5, .02, 2.2), "#dfe6e6", "gloss"); k.poly([(X(469.32), y + 1.15, z - 2.3), (X(469.32), y + 1.15, z - .1), (X(469.3), y + 1.5, z - .1), (X(469.3), y + 1.5, z - 2.3)], "#a3c9d3", "clear", (X(468), y + 1.3, z - 1.2))
        for a in range(2):
            for b in range(11): c = ("#c98a4a", "#b5733a", "#e9d6b0", "#6b3d26", "#c0503f")[(a * 2 + b // 2) % 5]; lathe(k, (X(468.95 + a * .2), y + 1.16, z - 2.15 + b * .19), [(0, .05), (.03, .075), (.07, .05), (.085, 0)], goods(c), 8, "y")
        rbox(k, (X(468.8), y + 1.42, z + 1.1), (.5, .5, .95), "#c9ced0", .05, "gloss"); rbox(k, (X(469.02), y + 1.33, z + 1.1), (.1, .06, .8), FRAME, .01); [k.tube((X(469.0), y + 1.15, z + .8 + j * .3), .035, .08, "#f7f4ec", 8, .045) for j in range(3)]; [k.tube((X(468.75), y + 1.67, z + .75 + j * .11), .035, .08, "#f7f4ec", 8, .045) for j in range(7)]
        till(469.1, 2.4)
        for j in range(3):
            rbox(k, (X(467.42), y + 2.25, z - 2.6 + j * 2.6), (.04, .85, 2.3), "#20302a", .01); s2 = Side(k, X(467.42), z - 2.6 + j * 2.6, .04, 2.3, "L")
            for i, t in enumerate((("COFFEE", "ESPRESSO  2.10", "LATTE  3.20", "MOCHA  3.60"), ("BAKERY", "CROISSANT  2.40", "MUFFIN  2.80", "BAGEL  3.50"), ("LUNCH", "SOUP  4.90", "WRAP  5.60", "SALAD  6.20"))[j]): lettering(s2, t, y + 2.53 - i * .2, .006, .15 if i else .18, "#f7f1df" if i else "#ffc96b")
        shelves(-4.35, -3.1, 4, lambda a, b, h, B, i: [B(a + .1 + q * .16, h + .11, .2, .11, .22, .12, goods(r.choice(("#6b3d26", "#d9a441", "#23493c")))) for q in range(int((b - a) / .16))])
        for u in (-3, -1.9, 3.1):
            k.tube((X(471), y, z + u), .22, .03, FRAME, 14); k.tube((X(471), y, z + u), .035, .74, FRAME, 8); k.tube((X(471), y + .73, z + u), .36, .035, OAK, 18, mat="soft"); k.tube((X(471.1), y + .77, z + u), .035, .08, "#f7f4ec", 8, .045)
            for e in (-1, 1): k.tube((X(471 + e * .62), y, z + u), .16, .02, FRAME, 10); k.tube((X(471 + e * .62), y, z + u), .025, .46, FRAME, 6); lathe(k, (X(471 + e * .62), y + .45, z + u), [(0, .15), (.03, .19), (.07, .17), (.08, 0)], "#8a4a34", 14, "y")
    elif kind == "gifts":
        def fill(a, b, h, B, i):
            u = a + .08
            while u < b - .1:
                c = goods(r.choice(bright)); x_ = X(b_ + .22); q = (i + int(u * 3)) % 3
                if q == 0: B(u, h + .1, .22, .16, .17, .16, c); B(u, h + .1, .22, .03, .175, .165, "#f3e3b8")
                elif q == 1: k.tube((x_, y + h + .02, z + u), .05, .12, c, 9, mat="gloss"); B(u + .06, h + .08, .22, .02, .06, .02, c)
                else: lathe(k, (x_, y + h + .02, z + u), [(0, .05), (.06, .085), (.13, .07), (.17, .075), (.24, .06), (.27, 0)], c, 9, "y")   # soft toys
                u += .22
        shelves(-4.3, 4.3, 5, fill, "#d9d3c7")
        for u in (-1.6, 1.0): k.tube((X(470.1), y, z + u), .3, .04, FRAME, 14); k.tube((X(470.1), y, z + u), .04, 1.75, "#b9c1c4", 8, mat="gloss"); [k.box((X(470.1) + math.cos(a * .785 + t) * .2, y + .5 + t * .3, z + u + math.sin(a * .785 + t) * .2), (.015, .16, .11), goods(r.choice(bright)), "soft", turn=a * .785 + t) for a in range(8) for t in range(5)]
        till(470.8, 3.5)
    else:
        tones = ("#7a4a1e", "#1f3b2c", "#b98232", "#2a1a14", "#c9d3cf", "#5b1f2a")
        def fill(a, b, h, B, i):
            n_ = int((b - a) / .125)
            for q in range(n_):
                u = a + .06 + q * .125; group = (q // 6 + i) % 6
                if (q // 12) % 2: B(u, h + .09, .24, .085, .15 + .05 * (group % 3), .06, goods(("#d9b8c4", "#22262a", "#cdb06a", "#8fb1c0", "#efe9e0", "#5b4a78")[group]), "gloss")
                else: bottle(k, X(b_ + .24), y + h + .02, z + u, goods(tones[group]))
        shelves(-4.3, 4.3, 5, fill, "#cfcac0")
        for u in (-1.7, 1.2):
            rbox(k, (X(470), y + .4, z + u), (.9, .8, 1.5), "#22262a", .02, "gloss"); rbox(k, (X(470), y + .83, z + u), (.94, .05, 1.54), "#d8b25a", .01, "gloss")
            [bottle(k, X(469.72 + a * .28), y + .855, z + u - .6 + b * .2, goods(tones[(a + u > 0) * 2 + b // 3]), .32) for a in range(3) for b in range(7)]
        till(470.8, 3.5)

def airport():
    k = Kit("Airport", 9); X = lambda wx: AX - wx; tar, pale, white, gold = "#50585c", "#a9aca6", "#f1f0e6", "#e3bd4a"
    F = lambda x0, z0, x1, z1, y, c, mat="marks", thick=0: flat(k, X(x0), z0, X(x1), z1, y, c, mat, thick)
    T = lambda s, wx, y, z, size, c, turn=0, mat="marks": ground_text(k, s, X(wx), y, z, size, c, turn, mat)
    # Airfield: runway, taxiways and apron cut into real grass.
    F(355, -206, 381, 106, .17, tar, "road", .16); F(397, -206, 411, 106, .16, "#666e70", "road", .15)
    for z in (-198, -138, -55, 28, 98): F(380, z - 6, 398, z + 6, .155, "#666e70", "road", .14)
    F(410, -136, 464.6, 26, .165, pale, "solid", .155); F(410, -196, 500, -152, .15, pale, "solid", .14); F(410, -153, 428, -135, .16, "#666e70", "road", .15)
    for z in range(-130, 26, 9): F(411, z, 463, z + .07, .171, "#8d918c")
    for x in range(418, 463, 9): F(x, -136, x + .07, 26, .171, "#8d918c")
    for e in (-1, 1):
        F(368 + e * 10.8, -204, 368 + e * 10.4, 104, .176, white)
        for z0, z1 in ((-201, -189), (89, 101)):
            for i in range(5): F(368 + e * (1.5 + i * 1.8), z0, 368 + e * (2.6 + i * 1.8), z1, .176, white)
        for z in (-160, 58): F(368 + e * 5, z - 8, 368 + e * 7.6, z + 8, .176, white)
        for z in (-142, -128, 26, 40): [F(368 + e * (4.4 + i * 1.5), z - 4, 368 + e * (5.2 + i * 1.5), z + 4, .176, white) for i in range(3)]
        F(404 + e * 6.4, -205, 404 + e * 6.2, 105, .168, gold)
    for z in range(-172, 70, 12): F(367.7, z, 368.3, z + 6.5, .176, white)
    T("36", 368, .177, -183.5, 5.5, white, 0); T("18", 368, .177, 83.5, 5.5, white, math.pi)
    F(403.85, -205, 404.15, 105, .168, gold)
    for z in (-198, -138, -55, 28, 98):
        F(381, z - .14, 404, z + .14, .166, gold)
        for i in range(4): F(383.4 + i * .5, z - 6, 383.6 + i * .5, z + 6, .17, gold)
        k.box((X(386), .75, z + 8), (.3, 1, 2.6), "#26292b"); [lettering(Side(k, X(386), z + 8, .3, 2.6, q), "A" + str(1 + (-198, -138, -55, 28, 98).index(z)), .75, .02, .8, gold) for q in "LR"]
    # Lamps on their own stalks: runway edge, threshold and approach, taxi blue.
    def stud(wx, z, c, h=.35): k.box((X(wx), .15 + h / 2, z), (.12, h, .12), "#5c676b"); k.box((X(wx), .2 + h, z), (.3, .2, .3), c, "lit")
    for z in range(-204, 106, 14): stud(356, z, "#fff3cf"); stud(380, z, "#fff3cf")
    for z in range(-200, 100, 20): stud(396.4, z, "#4a8fe0", .25); stud(411.6, z, "#4a8fe0", .25) if z < -140 or z > 28 else None
    for i in range(11): stud(357 + i * 2.2, -207, "#3fbf6a"); stud(357 + i * 2.2, 107, "#d84a3a")
    for r in range(5): [stud(368 + (i - 2) * 1.6, -212 - r * 4.4, "#fff3cf", .6) for i in range(5)]
    for i in range(4): k.box((X(350 - i * 1.6), .5, -150), (1, .5, .8), "#d9632f"); k.box((X(350 - i * 1.6), .5, -150.42), (.7, .3, .04), WHITE if i < 2 else RED, "lit")
    # Windsock, radar and instrument-landing array.
    branch(k, (X(346), 0, -40), (X(346), 6.4, -40), .1, RED, 8); [branch(k, (X(346) - .2 - i * .8, 6.1 - i * .12, -40), (X(346) - 1 - i * .8, 5.98 - i * .12, -40), .5 - i * .07, RED if i % 2 == 0 else WHITE, 10, r2=.43 - i * .07) for i in range(5)]
    k.tube((X(340), 0, -100), 1.1, 7, WHITE, 12, .8); k.box((X(340), 7.1, -100), (3, .2, 3), STEEL, bottom=True); k.tube((X(340), 7.2, -100), .3, 1.2, "#5c676b", 8); k.box((X(340), 9.1, -100), (6.4, 1.7, .5), "#d9632f", bottom=True, turn=.5); [k.box((X(340), 8.45 + i * .43, -100), (6.5, .07, .56), WHITE, turn=.5) for i in range(4)]
    for i in range(9): k.box((X(360 + i * 2), 1, 118), (.16, 2, .16), "#d9632f"); k.box((X(360 + i * 2), 2, 118), (1.4, .12, 1), "#d9632f", bottom=True)
    # Perimeter fence with a security gate.
    def rail(x0, z0, x1, z1):
        n = max(1, round(math.hypot(x1 - x0, z1 - z0) / 5))
        for i in range(n + 1): t = i / n; k.box((X(x0 + (x1 - x0) * t), 1.2, z0 + (z1 - z0) * t), (.09, 2.4, .09), "#8a9497")
        for h in (.4, 1.2, 2, 2.4): k.box((X((x0 + x1) / 2), h, (z0 + z1) / 2), (abs(x1 - x0) + .05, .05, abs(z1 - z0) + .05), "#8a9497")
    rail(328, -231, 328, 128); rail(328, -231, 512, -231); rail(328, 128, 436, 128); rail(436, 34, 436, 128); rail(436, 34, 462, 34); rail(512, -231, 512, -108)

    # Terminal. Floor levels match the passengers who walk through it (forecourt .57, concourse .95).
    z0, z1, w0, w1 = -98, 2, 465, 498; cz = (z0 + z1) / 2
    k.box((X((w0 + w1) / 2), .55, cz), (w1 - w0 + 1, .8, z1 - z0 + 1), "#ddd9cc"); 
    for z in range(z0 + 5, z1, 5): F(w0, z, w1, z + .05, .957, "#c4bfb0", "solid")
    k.box((X(474), 6.3, cz), (17, .35, z1 - z0 - 2), "#d9d6c9", bottom=True)   # departures level
    bays_ = 14; dz = (z1 - z0) / bays_
    H = lambda wx: 11.4 + 5.2 * math.sin((wx - 458) / 48 * math.pi * .92 + .12) + (wx - 458) * .05     # one long wave from airside to forecourt
    xs = [458 + i * 2.6 for i in range(20)]
    for i in range(19):
        a, b = xs[i], xs[i + 1]; sky = i in (5, 6, 11, 12)
        for j in range(bays_):
            p, q = z0 - 2 + j * (z1 - z0 + 4) / bays_, z0 - 2 + (j + 1) * (z1 - z0 + 4) / bays_; g = sky and 0 < j < bays_ - 1; g_ = .5 if g else 0
            k.poly([(X(a), H(a) + .35, p + g_), (X(b), H(b) + .35, p + g_), (X(b), H(b) + .35, q - g_), (X(a), H(a) + .35, q - g_)], "#a9cdd6" if g else ("#eef0ec" if (i + j) % 2 else "#e6e9e5"), "clear" if g else "solid", (X(a), 0, cz))
            if g: [k.poly([(X(a), H(a) + .35, u0), (X(b), H(b) + .35, u0), (X(b), H(b) + .35, u1), (X(a), H(a) + .35, u1)], "#eef0ec", center=(X(a), 0, cz)) for u0, u1 in ((p, p + g_), (q - g_, q))]
        if not sky: k.poly([(X(a), H(a), z0 - 2), (X(b), H(b), z0 - 2), (X(b), H(b), z1 + 2), (X(a), H(a), z1 + 2)], "#c9a877", center=(X(a), 99, cz))
        for z in (z0 - 2, z1 + 2): k.hull([[(X(a), H(a) - .1, z), (X(b), H(b) - .1, z), (X(b), H(b) + .42, z), (X(a), H(a) + .42, z)]], WHITE)
    for x in (xs[0], xs[19]): k.box((X(x), H(x) + .16, cz), (.3, .5, z1 - z0 + 4), WHITE, bottom=True)
    for j in range(bays_ + 1):   # roof ribs and branching columns
        z = z0 + j * dz
        for i in range(19): a, b = xs[i], xs[i + 1]; k.hull([[(X(a), H(a) + .5, z - .12), (X(b), H(b) + .5, z - .12), (X(b), H(b) + .5, z + .12), (X(a), H(a) + .5, z + .12)]], "#c3cccf")
        for wx in (467, 481, 495): k.tube((X(wx), .95, z), .24, H(wx) - 4.6, WHITE, 10); [branch(k, (X(wx), H(wx) - 3.7, z), (X(wx + e * 4), H(wx + e * 4) - .05, z), .13, WHITE, 6) for e in (-1, 1)]
    for wx, e in ((w0, 1), (w1, -1)):
        for j in range(bays_ * 2):
            p, q = z0 + j * dz / 2, z0 + (j + 1) * dz / 2; doors = wx == w1 and j in (7, 8, 19, 20)
            k.poly([(X(wx), 3.7 if doors else .95, p), (X(wx), 3.7 if doors else .95, q), (X(wx), H(wx), q), (X(wx), H(wx), p)], "#a3c9d3", "clear", (X((w0 + w1) / 2), 5, (p + q) / 2)); k.box((X(wx), (H(wx) + .95) / 2, p), (.16, H(wx) - .95, .1), "#c3cccf")
        for y in (3.7, 6.4, 9.2): k.box((X(wx), y, cz), (.14, .1, z1 - z0), "#c3cccf", bottom=True)
    for z in (z0, z1):
        for i in range(12): a, b = w0 + i * 2.75, w0 + (i + 1) * 2.75; k.poly([(X(a), .95, z), (X(b), .95, z), (X(b), H(b), z), (X(a), H(a), z)], "#a3c9d3", "clear", (X(481), 5, cz)); k.box((X(a), (H(a) + .95) / 2, z), (.1, H(a) - .95, .14), "#c3cccf")
        for y in (3.7, 6.4, 9.2): k.box((X(481.5), y, z), (33, .1, .14), "#c3cccf", bottom=True)
    # Inside: check-in islands, security, shops, seats, baggage belts and departure boards.
    for n in range(6):
        z = -82 + n * 8; check_in(k, X(489.5), .95, z, n)
        for r in range(2): [put(k, prop("SeatRow", "#2f6f8a"), X(471.5 + r * 2.2), .95, z + e * 1.3) for e in (-1, 1)]
    for z in (-30, -18): k.tube((X(474), .95, z), 3, .55, "#8a9497", 20); k.tube((X(474), 1.5, z), 2.4, .1, "#33393c", 20); k.tube((X(474), 1.5, z), 1.3, .9, "#d9d6c9", 16); [put(k, prop("Suitcase", c), X(474) + math.cos(a) * 1.85, 1.6, z + math.sin(a) * 1.85, a + 1.57) for a, c in zip((0, 1.1, 2.3, 3.4, 4.6, 5.5), ("#a3482f", "#2f5f8a", "#4f6b4a", "#33393c", "#d9a441", "#6a3550"))]
    flight_board(k, X(480), -8)
    for i, kind in enumerate(("books", "cafe", "gifts", "duty")): airside_shop(k, X, -84 + i * 12, kind)
    for j in range(8): k.box((X(490), 9.8, z0 + 8 + j * 12), (.3, .1, 6), WARM, "lit", bottom=True)
    # Name over the forecourt, on both long sides, and a control-room style lift core.
    k.box((X(507.4), 14.2, cz), (.5, 3, 50), NAVY, bottom=True); k.box((X(507.4), 12.6, cz), (.6, .14, 50.2), "#f0d9a2", bottom=True); [k.box((X(506.6), 13, cz + i * 8), (1.6, .2, .2), WHITE) for i in range(-3, 4)]
    lettering(Side(k, X(507.4), cz, .5, 50, "L"), "EASTPORT AIRPORT", 14.2, .03, 2.9, "#fff3d6"); k.box((X(457.6), 13.2, cz), (.4, 2.4, 36), NAVY, bottom=True); lettering(Side(k, X(457.6), cz, .4, 36, "R"), "WELCOME TO EASTPORT", 13.2, .03, 1.9, "#fff3d6")

    # Gates: three jet bridges with rotundas, aircraft stands and marked lead-in lines.
    for n, z in enumerate((-73, -45, -17)):
        door_ = (446.2, z - 1.95 - .9); k.box((X(464), 4.4, z - 9), (3, 2.8, 3), "#dfe3e2", bottom=True); k.tube((X(460.8), .1, z - 9), .7, 3, "#8a9497", 10); k.tube((X(460.8), 3, z - 9), 1.9, 2.9, "#dfe3e2", 16); k.tube((X(460.8), 5.9, z - 9), 2, .2, NAVY, 16)
        a, b = Vector((X(459.4), 4.4, z - 8.4)), Vector((X(448.4), 3.95, z - 3.6)); d = (b - a).normalized(); sde = Vector((-d.z, 0, d.x)); up = Vector((0, 1, 0))
        for t0, t1, w_, c in ((0, .56, 1.25, "#dfe3e2"), (.5, 1, 1.45, "#eef0ec")):
            p, q = a.lerp(b, t0), a.lerp(b, t1); P = lambda o, e, h: tuple(o + sde * e * w_ + up * h)
            k.hull([[P(p, -1, -1.3), P(p, 1, -1.3), P(q, 1, -1.3), P(q, -1, -1.3)], [P(p, -1, 1.35), P(p, 1, 1.35), P(q, 1, 1.35), P(q, -1, 1.35)], [P(p, -1, -1.3), P(p, -1, 1.35), P(p, 1, 1.35), P(p, 1, -1.3)], [P(q, -1, -1.3), P(q, -1, 1.35), P(q, 1, 1.35), P(q, 1, -1.3)]] + [[P(p, e, -1.3), P(q, e, -1.3), P(q, e, 1.35), P(p, e, 1.35)] for e in (-1, 1)], c)
            for e in (-1, 1): k.poly([tuple(p.lerp(q, .06) + sde * e * (w_ + .02) + up * -.35), tuple(p.lerp(q, .94) + sde * e * (w_ + .02) + up * -.35), tuple(p.lerp(q, .94) + sde * e * (w_ + .02) + up * .75), tuple(p.lerp(q, .06) + sde * e * (w_ + .02) + up * .75)], "#7fb0bd", "glass", tuple((p + q) / 2)); k.poly([tuple(p + sde * e * (w_ + .03) + up * -1.05), tuple(q + sde * e * (w_ + .03) + up * -1.05), tuple(q + sde * e * (w_ + .03) + up * -.75), tuple(p + sde * e * (w_ + .03) + up * -.75)], TEAL, center=tuple((p + q) / 2))
        k.box((b.x + .5, 3.95, b.z + .5), (3.2, 3, 2.6), "#eef0ec", bottom=True, turn=.35); k.box((b.x + .6, 5.5, b.z + .6), (3.5, .2, 2.9), NAVY, turn=.35); m = a.lerp(b, .78); [k.box((m.x + e * .8, 1.6, m.z), (.3, 3, .3), "#8a9497") for e in (-1, 1)]; k.box((m.x, .7, m.z), (2.8, .5, .9), "#5c676b"); [wheel(k, m.x + e * 1.2, .5, m.z, .45, .3) for e in (-1, 1)]
        k.box((X(462.6), 8.4, z), (.3, 2.4, 2.4), "#e3bd4a", bottom=True); [lettering(Side(k, X(462.6), z, .3, 2.4, q), str(n + 1), 8.4, .02, 2, INK) for q in "R"]
        F(404, z - .15, 452, z + .15, .175, gold); F(450.4, z - 2, 450.8, z + 2, .176, RED); T(str(n + 1), 455, .177, z + 5, 3, gold, math.pi / 2)
        for e in (-1, 1): F(422, z + e * 13.7, 452, z + e * 13.85, .175, RED); [k.tube((X(451.6), .16, z + e * 3), .2, .6, "#d9632f", 8, .04)]
        # Ground crew vehicles at every stand.
        put(k, prop("BeltLoader", "#e6e3da"), X(433), .17, z + 5.4, 0); put(k, tug(), X(421.7), .17, z + 7.4, math.pi / 2); [put(k, prop("BaggageTrolley", "#2f6f8a"), X(425.3 + i * 3.4), .17, z + 7.4 + .0, math.pi / 2) for i in range(2)]
        put(k, prop("Pushback", NAVY), X(455.6), .17, z + .4, -math.pi / 2)
    put(k, lorry("#e6e3da", "#d9632f", tanker=True), X(441), .17, -62.4, math.pi / 2); put(k, lorry(TEAL, "#f1f0e6", "CATERING"), X(436), .17, -30.6, -math.pi / 2); put(k, prop("Bus", TEAL), X(456), .17, 12, 0); put(k, prop("AircraftStairs", NAVY), X(418), .17, 14, .4); put(k, prop("AircraftStairs", TEAL), X(421), .17, 16, .2)
    for i in range(6): k.box((X(414 + (i % 3) * 3), .95, 20 + (i // 3) * 2.6 - .6), (2.4, 1.6, 2), "#c9ced0"); k.box((X(414 + (i % 3) * 3), .95, 20 + (i // 3) * 2.6 - .6), (2.44, .12, 2.04), NAVY)
    for z in (-132, -88, -31, 23): k.tube((X(461.6), .1, z), .22, 15, "#8a9497", 8, .12); k.box((X(461.6), 15, z), (.5, .3, 3.4), "#5c676b", bottom=True); [k.box((X(461.6) + .3, 14.9, z - 1.2 + i * .8), (.25, .5, .55), WARM, "lit", bottom=True) for i in range(4)]

    # Public side: forecourt, lawns, taxi rank, bus stop and drop-off canopy.
    F(498.5, -103, 518, 7, .57, "#cdc7b8", "paving", .5); F(509, 6, 514, 46, .57, "#cdc7b8", "paving", .5); F(503, 41, 514, 45, .57, "#cdc7b8", "paving", .5)
    for z in (-73, -23):
        cx = X(515); lathe(k, (cx, .57, z), [(0, 2.06), (.05, 2.1), (.46, 2.1), (.5, 2.17), (.58, 2.18), (.62, 2.13), (.62, 1.86), (.58, 1.82), (.48, 1.82)], "#b9b2a4", 56, "y", "masonry")
        lathe(k, (cx, .57, z), [(.48, 1.83), (.54, 1.5), (.62, .8), (.66, .3), (.66, 0)], "#4a382a", 30, "y")   # bare earth, a little higher in the middle
        height = lambda q: .57 + .66 - .1 * (q / 1.8) ** 2 - .06 * max(0, q - 1.4)
        for i in range(260): a, q = i * 2.39996, 1.76 * math.sqrt((i + .5) / 260); k.box((cx + math.cos(a) * q, height(q) + .008, z + math.sin(a) * q), (.05, .03, .04), ("#5d4736", "#3f2f23", "#6d5340")[i % 3], turn=a * 3)
        spots = []
        for i in range(46):   # rings of one colour each, packed so the earth only shows between the stems
            ring, n, q = (0, 1, 0) if i < 1 else (1, 6, .44) if i < 7 else (2, 12, .92) if i < 19 else (3, 27, 1.42)
            a = math.tau * (i - (0, 1, 7, 19)[ring]) / n + ring * .3; q += k.rnd.uniform(-.05, .05); shrub(k, (cx + math.cos(a) * q, height(q) - .03, z + math.sin(a) * q), (.36, .34, .32, .25)[ring] * k.rnd.uniform(.9, 1.12), None, 2 if ring < 3 else 1, ("red", "red", "yellow" if i % 2 else "white", ("violet", "pink", "violet", "white")[i % 4])[ring])
        groundcover(k, [(cx + math.cos(i * 2.4) * k.rnd.uniform(1.55, 1.78), height(1.66) - .02, z + math.sin(i * 2.4) * k.rnd.uniform(1.55, 1.78)) for i in range(90)], .1)
    for z in (-60, -36):   # canopies over the doors
        for wx in (501, 508.6): [k.box((X(wx), 2.6, z + e * 8), (.26, 4.2, .26), WHITE) for e in (-1, 1)]
        k.box((X(505), 4.9, z), (12, .3, 20), "#eef0ec", bottom=True); k.box((X(505), 5.08, z), (11, .06, 19), "#a9cdd6", "glass"); k.box((X(505), 4.7, z), (.3, .08, 17), WARM, "lit", bottom=True); k.box((X(511.1), 4.9, z), (.2, .9, 20), NAVY, bottom=True); lettering(Side(k, X(511.1), z, .2, 20, "L"), "DEPARTURES" if z < -50 else "ARRIVALS", 4.9, .02, .78, "#fff3d6")
    for i in range(12): z = -96 + i * 8.6; k.tube((X(517.2), .57, z), .13, .8, "#33393c", 8)
    for z in (-88, -48, -8): put(k, prop("ParkBench"), X(516.4), .57, z)
    F(518, -241, 526, 141, .19, tar, "road", .18); [F(521.9, z, 522.1, z + 4.5, .198, white) for z in range(-228, 126, 10)]
    for z in (-100, -48, 4): [F(518.4 + i * 1.1, z - 1.8, 518.95 + i * 1.1, z + 1.8, .199, white) for i in range(7)]
    for z in (-237.5, 137.5): F(290, z - 3.2, 526, z + 3.2, .185, tar, "road", .17); [F(x, z - .08, x + 4.5, z + .08, .193, white) for x in range(292, 516, 10)]
    for i, z in enumerate((-84, -78, -72)): put(k, minicar("#e0b03a", style="CarSedan"), X(519.6), .19, z, 0); k.box((X(519.6), 1.78, z + .4), (.7, .2, .3), "#fff3d6", "lit")
    T("TAXI", 519.6, .2, -65, 1.1, gold, 0); put(k, prop("Bus", "#c0392b"), X(519.8), .19, -18, 0); k.box((X(515.6), 2, -16), (1.4, .14, 5), "#33454f", bottom=True); [k.box((X(515), 1.3, -16 + e * 2.2), (.1, 1.5, .1), INK) for e in (-1, 1)]; k.box((X(515), 1.4, -16), (.05, 1.2, 4.4), "#9cc3c4", "glass"); k.tube((X(516.8), .57, -12), .06, 2.6, INK, 6); k.box((X(516.8), 3, -12), (.1, .7, .7), "#c0392b")
    for z in (-110, -80, -50, -20, 10, 40, 70): k.tube((X(516.9 if z < 8 and z > -104 else 517.4), .1, z), .12, 7.4, "#5c676b", 8, .07); k.box((X(518.2), 7.5, z), (2.6, .12, .3), "#5c676b", bottom=True); k.box((X(519), 7.42, z), (.9, .06, .28), WARM, "lit", bottom=True)
    # Car park: bays line up with the parked cars the game puts here (rows at z 44 and 64).
    F(461, 36, 510, 72, .165, "#5b6265", "road", .155); F(503, 50, 518.5, 57, .17, "#5b6265", "road", .16)
    for z in (44, 64): [F(463.6 + i * 3.2, z - 3, 463.7 + i * 3.2, z + 3, .176, white) for i in range(13)]
    k.box((X(483), .4, 54), (40, .36, 1.6), "#8f877a"); [shrub(k, (X(465 + i * 2), .55, 54), .5, None, 1, (None, "yellow", None, "white")[i % 4]) for i in range(19)]
    k.box((X(503.5), 1.2, 51), (.6, 1.6, .5), gold); k.box((X(503.5), 1.2, 53.6), (.12, .12, 5), WHITE); [k.box((X(503.5), 1.2, 51.8 + i * 1.1), (.14, .14, .5), RED) for i in range(4)]; k.box((X(507.5), 3.4, 48.4), (2.6, 2.6, .3), "#2f6fb0", bottom=True); [lettering(Side(k, X(507.5), 48.4, 2.6, .3, q), "P", 3.4, .02, 2.2, WHITE) for q in "FB"]; k.box((X(507.5), 1.2, 48.4), (.2, 2, .2), STEEL)

    # Control tower.
    tx, tz = X(493), -118; k.box((tx, 2.2, tz), (11, 4.2, 9), "#e6e3da"); s = walls(k, tx, tz, 11, 9, 4.2, "#e6e3da", "solid"); [panes(s[q], 2.4, 4, 1.7, 1.7, INK, None, 3) for q in "FBLR"]; deck(k, tx, tz, 11.1, 9.1, 4.3, "#e6e3da", TEAL, .5)
    k.tube((tx, 4.2, tz), 2.9, 18, "#ecebe4", 16, 2.2); [k.tube((tx, y, tz), 2.75 - (y - 6) * .04, .3, TEAL, 16) for y in (8, 13, 18)]; [k.box((tx, 6.5 + i * 3.6, tz - 2.72 + i * .13), (.7, 1.4, .1), "#33454f", "glass") for i in range(4)]
    k.tube((tx, 21.6, tz), 2.3, 1.8, "#c3cccf", 16, 4.9); k.tube((tx, 23.4, tz), 5, .5, WHITE, 16); k.tube((tx, 23.9, tz), 4.2, 2.9, "#6fa3b0", 16, 4.9, "glass"); [branch(k, (tx + math.cos(a) * 4.24, 23.9, tz + math.sin(a) * 4.24), (tx + math.cos(a) * 4.94, 26.8, tz + math.sin(a) * 4.94), .07, WHITE, 5) for a in (i * math.tau / 16 for i in range(16))]
    k.tube((tx, 26.8, tz), 5.4, .5, WHITE, 16); k.tube((tx, 27.3, tz), 3, .8, "#c3cccf", 16); k.tube((tx, 28.1, tz), .1, 6, RED, 6, .04); k.box((tx, 34.2, tz), (.3, .3, .3), RED, "lit"); k.tube((tx + 1.7, 28.1, tz), .7, .3, WHITE, 12, .95); [k.box((tx + math.cos(a) * 4.9, 24.5, tz + math.sin(a) * 4.9), (.06, 1, .06), STEEL) for a in (i * math.tau / 20 for i in range(20))]
    # Two aircraft hangars: one open, with a light plane inside.
    for i, wx in enumerate((437, 473)):
        hx, hz = X(wx), -174; m = 14; r = 14.5; pts = [(-math.cos(math.pi * j / m) * r, 4.6 + math.sin(math.pi * j / m) * 7.4) for j in range(m + 1)]
        for e in (-1, 1): k.box((hx + e * r, 2.4, hz), (.4, 4.8, 26), "#b9c4c6"); k.box((hx + e * (r + .02), 1, hz), (.5, 2, 26.1), "#8f8d85")
        for j in range(m):
            (a, ya), (b, yb) = pts[j], pts[j + 1]; g = j in (4, 9)
            k.poly([(hx + a, ya, hz - 13), (hx + b, yb, hz - 13), (hx + b, yb, hz + 13), (hx + a, ya, hz + 13)], "#8fb6c0" if g else ("#d5dbda" if j % 2 else "#c5cdcc"), "glass" if g else "solid", (hx, 0, hz)); k.poly([(hx + a, ya - .15, hz - 13), (hx + b, yb - .15, hz - 13), (hx + b, yb - .15, hz + 13), (hx + a, ya - .15, hz + 13)], "#8a9497", center=(hx, 99, hz))
            for z in (-13, -6.5, 0, 6.5, 13): k.hull([[(hx + a, ya + .1, hz + z - .15), (hx + b, yb + .1, hz + z - .15), (hx + b, yb + .1, hz + z + .15), (hx + a, ya + .1, hz + z + .15)]], "#9aa5a8")
            for z in (hz - 13, hz + 12.6): 
                if z < hz or True: k.hull([[(hx + a, 9.2 if z > hz and min(ya, yb) > 9.2 else (4.6 if z < hz else max(4.6, min(ya, yb) - 0)), z), (hx + b, 9.2 if z > hz and min(ya, yb) > 9.2 else (4.6 if z < hz else max(4.6, min(ya, yb) - 0)), z), (hx + b, yb, z), (hx + a, ya, z)]], TEAL if z > hz else "#b9c4c6")
        k.box((hx, 2.4, hz - 12.9), (2 * r, 4.7, .3), "#b9c4c6"); sg = Side(k, hx, hz, 29, 26, "B"); lettering(sg, "HANGAR " + str(i + 1), 10.3, -.2 + .26, 1.3, "#fff3d6")
        for j in range(8):
            u = (j - 3.5) * 3.55; op = i == 1 and 2 <= j <= 5
            if op: continue
            sg.box(u, 3.1 if j in (0, 7) else 4.6, -.7, 3.4, 6 if j in (0, 7) else 9, .2, "#8fa3a8" if j % 2 else "#9fb1b5"); sg.pane(u, 5 if j in (0, 7) else 6.4, -.58, 2.6, 1.6, "#6f98a5"); [sg.box(u + (q - 1.5) * .85, 2.4, -.58, .06, 4, .06, "#7a8d92") for q in range(4)]
        if i == 1: put(k, lightplane(TEAL), hx, .15, hz + 3, math.pi)
        F(wx - 14, -187, wx + 14, -161, .158, "#b5b7b0", "solid")
    put(k, lightplane(RED), X(454.5), .15, -157, 2.4); put(k, lightplane("#d9a441"), X(421), .15, -164.5 + 5, 2.9)
    # Rescue station, cargo shed and fuel farm on the quiet side.
    s = walls(k, X(494), -170, 11, 15, 5.4, "#b8543f", "solid"); [shutter(s["R"], u, 3.4, 4, RED, WHITE, True) for u in (-4.6, 0, 4.6)]; deck(k, X(494), -170, 11.1, 15.1, 5.5, "#b8543f", WHITE, .5); sign(s["B"], "AIRPORT RESCUE", 4.8, .6, RED); solar(k, X(494), -170, 5.55, 4, 3); put(k, prop("FireEngine", RED), X(483.6 + 1), .15, -155.8, -math.pi / 2)
    for i in range(3): k.tube((X(480 + i * 8.4), .1, -205), 3.4, 5.4, "#eceeea", 20); k.tube((X(480 + i * 8.4), 5.5, -205), 3.4, .8, "#dfe3e2", 20, .4); k.tube((X(480 + i * 8.4), 3.4, -205), 3.45, .5, TEAL, 20); branch(k, (X(480 + i * 8.4), .6, -201.8), (X(480 + i * 8.4), .6, -198.6), .16, RED, 8)
    branch(k, (X(478), .6, -198.6), (X(499), .6, -198.6), .16, RED, 8); k.box((X(488.4), .35, -205), (29, .5, .3), CONCRETE); [k.box((X(488.4), .45, -205 + e * 5.6), (28, .7, .3), CONCRETE) for e in (-1, 1)]
    s = hall(k, X(484), -218.5, 38, 13, 7, "#d9dfe0", NAVY, "flat"); docks(k, s["B"], (-14, -8, -2, 4, 10), NAVY, (), line=3); sign(s["B"], "EASTPORT CARGO", 5.95, .7, NAVY)
    return k

# ---------------------------------------------------------------- Eastgate railway
DECK, CLIMB = 6.5, (142, 300)      # the line climbs to this height for the sea bridge; BusinessSharedCity.TrackRise uses the same curve
def rise(z): t = min(1, max(0, (z - CLIMB[0]) / (CLIMB[1] - CLIMB[0]))); return DECK * t * t * (3 - 2 * t)
def lift(k):
    """Cuts long faces into short lengths over the climb and raises everything on the line."""
    cuts = [CLIMB[0] + i * (CLIMB[1] - CLIMB[0]) / 18 for i in range(19)]
    for mat, (v, f, c, u) in list(k.parts.items()):
        V, F, C, U = [], [], [], []
        for q in f:
            work = [[(v[i], c[i], u[i]) for i in q]]
            lo, hi = min(p[0].z for p in work[0]), max(p[0].z for p in work[0])
            for z in cuts if hi > CLIMB[0] and hi - lo > 2 else ():
                if not lo < z < hi: continue
                nxt = []
                for poly in work:
                    sides = ([], [])
                    for a, b in zip(poly, poly[1:] + poly[:1]):
                        da, db = a[0].z - z, b[0].z - z
                        if da <= 0: sides[0].append(a)
                        if da >= 0: sides[1].append(a)
                        if da * db < 0: t = da / (da - db); m = (a[0].lerp(b[0], t), tuple(x + (y - x) * t for x, y in zip(a[1], b[1])), tuple(x + (y - x) * t for x, y in zip(a[2], b[2]))); sides[0].append(m); sides[1].append(m)
                    nxt += [w for w in sides if len(w) > 2]
                work = nxt
            for poly in work: n = len(V); V += [Vector((p.x, p.y + rise(p.z), p.z)) for p, _, _ in poly]; C += [w[1] for w in poly]; U += [w[2] for w in poly]; F.append(tuple(range(n, n + len(poly))))
        k.parts[mat] = (V, F, C, U)
def bridge(k):
    """Stone viaduct over the beach, then nine steel bow trusses on stone piers across the bay."""
    X = lambda wx: RX - wx; w0, w1 = 267.9, 288.1; mid = X(278); stone, pale, steel, plate = "#b3a78f", "#cfc5ae", "#9c4a3a", "#7f3b2f"; H = DECK
    beam = lambda a, b, r, c=steel, n=4: branch(k, a, b, r, c, n)
    # Low earth-retaining walls, then arches as soon as there is height for them.
    side = lambda wx, e, a, b, y0, y1, c, mat="masonry": k.poly([(X(wx), y0(a), a), (X(wx), y0(b), b), (X(wx), y1(b), b), (X(wx), y1(a), a)], c, mat, (mid, 0, a))
    top = lambda z: rise(z) + .02
    for wx in (w0, w1):
        for i in range(10): a, b = 142 + i * 7.4, 149.4 + i * 7.4; side(wx, 0, a, b, lambda z: -.6, top, stone)
    A0 = 216.; n = 7; span = (300 - A0) / n
    for s_ in range(n):
        a, b = A0 + s_ * span, A0 + (s_ + 1) * span; p = 1.1; m = (a + b) / 2; half = (b - a) / 2 - p; crown = rise(a) - .9; base = max(0, crown - half); arc = lambda z: base + (crown - base) * math.sqrt(max(0, 1 - ((z - m) / half) ** 2)); st = [m - half * math.cos(i * math.pi / 14) for i in range(15)]
        for wx in (w0, w1):
            for u, v in ((a, a + p), (b - p, b)): side(wx, 0, u, v, lambda z: -1.2, top, stone)
            for u, v in zip(st, st[1:]):
                side(wx, 0, u, v, arc, top, stone); o = .06 if wx > 278 else -.06; q = lambda z, g: (X(wx + o), arc(z) + g, z)   # pale voussoirs
                k.poly([q(u, 0), q(v, 0), (X(wx + o), arc(v) + .42, v), (X(wx + o), arc(u) + .42, u)], pale, "masonry", (mid, 0, m))
        for u, v in zip(st, st[1:]): k.poly([(X(w0), arc(u), u), (X(w1), arc(u), u), (X(w1), arc(v), v), (X(w0), arc(v), v)], mul(rgb(stone), .72), "masonry", (mid, 99, m))
        for u in (a + p, b - p): k.poly([(X(w0), -1.2, u), (X(w1), -1.2, u), (X(w1), base, u), (X(w0), base, u)], mul(rgb(stone), .8), "masonry", (mid, 0, u + (-1 if u < m else 1)))
    for wx in (w0, w1):   # coping stones up the ramp
        for i in range(32): a, b = 142 + i * 158 / 32, 142 + (i + 1) * 158 / 32; k.hull([[(X(wx) + e * .3, top(a) + .14, a), (X(wx) + e * .3, top(b) + .14, b), (X(wx) + e * .3, top(b) - .14, b), (X(wx) + e * .3, top(a) - .14, a)] for e in (-1, 1)] + [[(X(wx) - .3, top(a) + .14, a), (X(wx) + .3, top(a) + .14, a), (X(wx) + .3, top(b) + .14, b), (X(wx) - .3, top(b) + .14, b)]], pale)
    N, z0, z1 = 9, 300., 948.; L = (z1 - z0) / N; k.box((mid, H - .28, (z0 + z1 + 10) / 2), (19.4, .5, z1 - z0 + 10), "#6d7375", bottom=True)
    for i in range(N + 1):   # piers with rounded cutwaters, a base course and a cap
        z = z0 + i * L; r = 1.7
        for y0, y1, g, c in ((-3, .5, 1.35, mul(rgb(stone), .78)), (.5, 4.3, 1, stone), (4.3, 4.85, 1.22, pale)):
            ring = [(mid + e * (9 + math.sin(t) * r * g * 1.25), z + math.cos(t) * r * g * e) for e in (1, -1) for t in (j * math.pi / 8 for j in range(9))]; cc = (mid, (y0 + y1) / 2, z)
            for a, b in zip(ring, ring[1:] + ring[:1]): k.poly([(a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], y1, b[1]), (a[0], y1, a[1])], c, "masonry" if g == 1 else "solid", cc)
            k.poly([(a, y1, b) for a, b in ring], c, center=cc)
        for e in (-1, 1): k.box((mid + e * 9.9, 5.05, z), (1.3, .5, 1.5), "#4a5255"); k.tube((mid + e * 11, 4.85, z), .08, 4.6, "#4a5255", 8, .05); k.tube((mid + e * 11, 9.45, z), .2, .42, "#fff3cf", 10, .14, "lit")
    P = 10
    for i in range(N):
        a = z0 + i * L + .5; d = (L - 1) / P; bow = lambda j: H + .2 + 12.2 * (4 * (j / P) * (1 - j / P)) ** .8
        for e in (-1, 1):
            x = mid + e * 10.15; k.box((x, H - .5, a + (L - 1) / 2), (.45, 1.3, L - 1), steel, bottom=True); [k.box((x, H + o, a + (L - 1) / 2), (.75, .1, L - 1), plate, bottom=True) for o in (-1.12, .16)]
            pts = [Vector((x, bow(j), a + j * d)) for j in range(P + 1)]
            for j in range(P): beam(pts[j], pts[j + 1], .36)
            for j in range(1, P):
                q = pts[j]; beam((x, H, q.z), q, .17); k.box((x, q.y - .1, q.z), (.62, .9, 1.1), plate, bottom=True); k.box((x, H + .3, q.z), (.62, .7, .9), plate); j2 = j + 1 if j < P / 2 else j - 1
                if 0 < j2 < P: beam((x, H + .2, q.z), pts[j2], .11); beam((x, H + .2, pts[j2].z), q, .11)
        for j in range(P + 1): k.box((mid, H - .85, a + j * d), (20.2, .6, .34), plate, bottom=True)
        for j in range(3, P - 2):   # overhead bracing, clear of the wires
            y = bow(j) - .1; beam((mid - 10.15, y, a + j * d), (mid + 10.15, y, a + j * d), .2)
            if j < P - 3: y2 = bow(j + 1) - .1; beam((mid - 10.15, y, a + j * d), (mid + 10.15, y2, a + (j + 1) * d), .09); beam((mid + 10.15, y, a + j * d), (mid - 10.15, y2, a + (j + 1) * d), .09)
def rails():
    k = Kit("Railway", 12); X = lambda wx: RX - wx; bed, stone, white = "#857d72", "#c9c3b4", "#f1f0e6"
    F = lambda x0, z0, x1, z1, y, c, mat="marks", thick=0: flat(k, X(x0), z0, X(x1), z1, y, c, mat, thick)
    def track(wx, z0, z1):
        n = int((z1 - z0) / 20)
        for i in range(n):   # ballast shoulders in short lengths so the shade varies
            a, b = z0 + (z1 - z0) * i / n, z0 + (z1 - z0) * (i + 1) / n; c = mul(rgb(bed), k.rnd.uniform(.94, 1.06)); x = X(wx); k.poly([(x - 1.75, .2, a), (x + 1.75, .2, a), (x + 1.75, .2, b), (x - 1.75, .2, b)], c, center=(x, -9, a)); [k.poly([(x + e * 1.75, .2, a), (x + e * 1.75, .2, b), (x + e * 2.5, .02, b), (x + e * 2.5, .02, a)], mul(c, .85), center=(x, -9, a)) for e in (-1, 1)]
        for i in range(int((z1 - z0) / .9)): z = z0 + .5 + i * .9; k.box((X(wx), .2, z), (2.5, .14, .26), ("#8f8a80", "#99948a", "#878278")[i * 7 % 3])
        for e in (-1, 1): k.box((X(wx) + e * .72, .31, (z0 + z1) / 2), (.07, .1, z1 - z0), "#8a5f48"); k.box((X(wx) + e * .72, .375, (z0 + z1) / 2), (.075, .03, z1 - z0), "#cfd6d8")
    F(268.6, -800, 287.4, 962, .035, "#8d8a7b", "solid"); track(274.5, -800, 962); track(281.5, -800, 962); track(288.5, -212, -127)
    for e in (-1, 1): branch(k, (X(281.5 + e * .72), .37, -226), (X(288.5 + e * .72), .37, -212), .045, "#cfd6d8", 6)
    for i in range(10): t = (i + .5) / 10; k.box((X(281.5 + 7 * t), .23, -226 + 14 * t), (2.6, .1, .3), "#9c988d")
    k.box((X(288.5), .8, -126.4), (2.4, 1.1, .4), RED); [k.box((X(288.5) + e * .7, 1, -126.64), (.4, .3, .1), WHITE, "lit") for e in (-1, 1)]
    # Overhead line: portals every 40 m with catenary and contact wires.
    for n, z in enumerate(range(-780, 940, 40)):
        if z == 60: [k.box((X(wx), 7.15, z + .6), (.12, 1.3, .12), "#7d8a8e") for wx in (274.5, 281.5)]   # hangs from the footbridge
        else:
            w0_, w1_ = (268.7, 288.2) if z == 100 else (271, 285); mid, wide_ = (w0_ + w1_) / 2, w1_ - w0_; st = wide_ / 7
            for wx in (w0_, w1_): k.box((X(wx), 3.6, z), (.24, 7.2, .24), "#7d8a8e"); k.box((X(wx), .3, z), (.7, .5, .7), CONCRETE)
            k.box((X(mid), 7.1, z), (wide_ + .3, .22, .22), "#7d8a8e", bottom=True); k.box((X(mid), 6.5, z), (wide_ + .3, .12, .12), "#7d8a8e", bottom=True); [branch(k, (X(w0_ + i * st), 6.5 if i % 2 else 7.1, z), (X(w0_ + (i + 1) * st), 7.1 if i % 2 else 6.5, z), .04, "#7d8a8e", 4) for i in range(7)]
        for wx in (274.5, 281.5):
            k.tube((X(wx), 5.95, z), .09, .55, "#8a4a34", 8); m = 5
            for i in range(m):
                a, b = i / m, (i + 1) / m; s = lambda t: 5.95 - 4 * .45 * t * (1 - t); k.hull([[(X(wx) - .02, s(a), z + a * 40), (X(wx) + .02, s(a), z + a * 40), (X(wx) + .02, s(b), z + b * 40), (X(wx) - .02, s(b), z + b * 40)], [(X(wx), s(a) - .02, z + a * 40), (X(wx), s(a) + .02, z + a * 40), (X(wx), s(b) + .02, z + b * 40), (X(wx), s(b) - .02, z + b * 40)]], "#33393c")
            k.box((X(wx), 5.1, z + 20), (.03, .03, 40), "#33393c", bottom=True)
    # Colour-light signals, relay boxes and mile posts.
    for i, (wx, z) in enumerate(((271.6, -230), (284.4, -95), (271.6, 30), (284.4, 150), (271.6, 190), (284.4, -320), (271.6, -420), (284.4, 330))):
        k.tube((X(wx), .1, z), .09, 4.4, "#5c676b", 8); k.box((X(wx), 4.4, z), (.55, 1.7, .3), "#1f2628", bottom=True); [k.box((X(wx), 4.95 - j * .5, z + e * .17), (.3, .3, .05), ("#d84a3a", "#e3b03a", "#3fbf6a")[j] if j == (2 if i % 3 else 0) else "#33393c", "lit" if j == (2 if i % 3 else 0) else "solid", bottom=True) for j in range(3) for e in (-1, 1)]; k.box((X(wx + (1.3 if wx > 280 else -1.3)), .7, z + 2), (.9, 1.2, 1.3), "#9aa5a8"); k.box((X(wx + (1.3 if wx > 280 else -1.3)), 1.34, z + 2), (1, .1, 1.4), "#7d8a8e")
    # Lineside fence away from the station and the crossings.
    for wx, spans in ((268.4, ((-700, -243), (-232, 50), (143, 950))), (287.8, ((-700, -243), (-120, 40), (143, 950)))):
        for a, b in spans:
            n = round((b - a) / 5); [k.box((X(wx), .65, a + (b - a) * i / n), (.08, 1.3, .08), "#8a9497") for i in range(n + 1)]; [k.box((X(wx), h, (a + b) / 2), (.05, .05, b - a), "#8a9497") for h in (.5, 1.2)]
    # Level crossings with lowered-arm barriers, lamps and rubber decking.
    for z in (-237.5, 137.5):
        F(268.6, z - 3.2, 287.4, z + 3.2, .39, "#5b6265", "road", .36); [k.poly([(X(a), .39, z - 3.2), (X(a), .39, z + 3.2), (X(b), .15, z + 3.2), (X(b), .15, z - 3.2)], "#5b6265", "road", (X(a), -9, z)) for a, b in ((268.6, 263.5), (287.4, 292.5))]; [F(x, z - 3.2, x + .12, z + 3.2, .4, white) for x in (269.6, 286.3)]
        for wx, e in ((269, 1), (287, -1)):
            for q in (-1,):
                zz = z - e * 3.9; k.box((X(wx), .8, zz), (.6, 1.5, .6), "#d9d6c9"); branch(k, (X(wx), 1.4, zz), (X(wx) , 6.6, zz + e * 1.6), .1, WHITE, 6); [branch(k, (X(wx), 1.9 + j * 1.3, zz + e * (.15 + j * .4)), (X(wx), 2.45 + j * 1.3, zz + e * (.32 + j * .4)), .115, RED, 6) for j in range(4)]
                k.tube((X(wx) - .9, .1, zz), .08, 3, "#5c676b", 6); k.box((X(wx) - .9, 2.9, zz), (.12, .5, 1.3), "#1f2628", bottom=True); [k.box((X(wx) - .9 + o, 2.9, zz + d * .36), (.05, .3, .3), RED if d > 0 else "#33393c", "lit" if d > 0 else "solid", bottom=True) for d in (-1, 1) for o in (-.08, .08)]
                [branch(k, (X(wx) - .9 + .0, 3.5 - .4, zz - d * .6), (X(wx) - .9, 3.5 + .4, zz + d * .6), .06, WHITE, 4) for d in (-1, 1)]
    # Station: two long platforms, canopies, footbridge with lifts, and the ticket hall.
    zc, z0, z1 = 92, 58, 126
    for wx, w_, e in ((270.1, 3.6, 1), (286.4, 4.4, -1)):
        k.box((X(wx), .58, zc), (w_, 1.06, z1 - z0), "#b0a899"); F(wx - w_ / 2, z0, wx + w_ / 2, z1, 1.13, stone, "paving"); edge = wx + e * w_ / 2; F(edge - e * .12 - .1, z0, edge - e * .12 + .1, z1, 1.142, white); F(edge - e * .95 - .22, z0, edge - e * .95 + .22, z1, 1.142, "#e3bd4a")
        for i in range(9): z = z0 + 6 + i * 7; F(wx - w_ / 2, z, wx + w_ / 2, z + .04, 1.136, "#a9a294")
        for q in (z0, z1): d = -1 if q == z0 else 1; k.hull([[(X(wx) - w_ / 2, 1.12, q), (X(wx) + w_ / 2, 1.12, q), (X(wx) + w_ / 2, .12, q + d * 5), (X(wx) - w_ / 2, .12, q + d * 5)], [(X(wx) - w_ / 2, 1.12, q), (X(wx) - w_ / 2, .1, q), (X(wx) - w_ / 2, .1, q + d * 5)], [(X(wx) + w_ / 2, 1.12, q), (X(wx) + w_ / 2, .1, q), (X(wx) + w_ / 2, .1, q + d * 5)]], "#b9b2a2")
        # Butterfly canopy on ornate green columns.
        px = wx - e * .7
        for z in range(68, 118, 8): k.tube((X(px), 1.12, z), .14, 3.7, "#2f5f50", 10, .1); k.tube((X(px), 1.12, z), .26, .4, "#2f5f50", 10); [branch(k, (X(px), 3.6, z), (X(px + d * 1.5), 4.86, z), .06, "#2f5f50", 6) for d in (-1, 1)]
        for d in (-1, 1): x0_, x1_ = X(px), X(px + d * (1.75 if d == -e else 2.1)); k.hull([[(x0_, 4.75, 64), (x1_, 5.15, 64), (x1_, 5.15, 120), (x0_, 4.75, 120)], [(x0_, 4.6, 64), (x1_, 5, 64), (x1_, 5, 120), (x0_, 4.6, 120)], [(x1_, 5, 64), (x1_, 5.15, 64), (x1_, 5.15, 120), (x1_, 5, 120)]], "#5b7f74"); [k.box((x1_, 4.86, 64.5 + i * 1.02), (.08, .34, .6), WHITE, bottom=True) for i in range(55)]; [k.hull([[((x0_ * 3 + x1_) / 4, 4.87, z), ((x0_ + x1_ * 3) / 4, 5.07, z), ((x0_ + x1_ * 3) / 4, 5.07, z + 5), ((x0_ * 3 + x1_) / 4, 4.87, z + 5)]], "#a9cdd6", "glass") for z in range(65, 116, 8)]
        k.box((X(px), 4.55, 92), (.12, .08, 52), WARM, "lit", bottom=True)
        for z in (72, 88, 104): [put(k, prop("ParkBench"), X(px) + d * .36, 1.13, z + 4, 0 if d < 0 else math.pi) for d in (-1, 1)]
        for z in (76, 108): k.box((X(px), 3.9, z), (.14, .75, 4.6), NAVY, bottom=True); [lettering(Side(k, X(px), z, .14, 4.6, q), "EASTGATE", 3.9, .02, .66, WHITE) for q in "LR"]
        k.box((X(px), 3.75, 93), (.2, .9, 2.4), "#1f2628", bottom=True); [k.box((X(px) + d * .11, 3.95 - i * .3, 93), (.02, .16, 2), "#ffb84d", "lit", bottom=True) for d in (-1, 1) for i in range(3)]
        for z in (66, 118): t = Kit("bin"); bin_(t, 0, 0, "#2f5f50"); put(k, t, X(px + e * -.7), 1.12, z)
        k.box((X(px - e * .6), 2.1, 100), (.7, 1.9, 1), "#c0392b"); k.box((X(px - e * .6), 2.4, 100.52), (.5, .9, .04), "#bfe3dc", "lit")
        put(k, _planter(), X(px), 1.12, 84); put(k, _planter(), X(px), 1.12, 101.4)
    # Footbridge.
    bz = 61.4; y = 7.9
    k.box((X(278.2), y, bz), (19.6, .3, 2.6), "#5b7f74", bottom=True); [k.box((X(278.2), y + .75, bz + d * 1.3), (19.6, 1.3, .08), "#9cc3c4", "glass") for d in (-1, 1)]; [k.box((X(278.2), y + h, bz + d * 1.3), (19.6, .12, .14), "#2f5f50", bottom=True) for d in (-1, 1) for h in (.1, 1.42, 3)]; [k.box((X(268.8 + i * 2.35), y + 1.5, bz + d * 1.3), (.1, 3, .1), "#2f5f50") for i in range(9) for d in (-1, 1)]
    k.hull([[(X(268), y + 3, bz - 1.7), (X(288.4), y + 3, bz - 1.7), (X(288.4), y + 3.7, bz), (X(268), y + 3.7, bz)], [(X(268), y + 3.7, bz), (X(288.4), y + 3.7, bz), (X(288.4), y + 3, bz + 1.7), (X(268), y + 3, bz + 1.7)], [(X(268), y + 3, bz - 1.7), (X(268), y + 3, bz + 1.7), (X(268), y + 3.7, bz)], [(X(288.4), y + 3, bz - 1.7), (X(288.4), y + 3, bz + 1.7), (X(288.4), y + 3.7, bz)]], "#5b7f74")
    for wx in (269.4, 287.2):
        for i in range(20): k.box((X(wx), 1.25 + i * .345, 73.2 - i * .55), (1.7, .12, .58), "#b9b2a2", bottom=True)
        [branch(k, (X(wx) + d * .85, 2.2, 73.5), (X(wx) + d * .85, 9, 62.7), .05, "#2f5f50", 5) for d in (-1, 1)]; [k.box((X(wx) + d * .8, 4, 63), (.16, 7.8, .16), "#2f5f50") for d in (-1, 1)]
        s = walls(k, X(wx + (-.1 if wx < 280 else .1)), 58.6, 2, 2.6, 11.4, "#c9c3b4", "solid"); [s[q].pane(0, 6, .05, 1.2, 9, "#7fb0bd", "glass") for q in "FB"]; k.box((X(wx), 11.6, 58.6), (2.3, .3, 2.9), "#2f5f50")
    # Ticket hall with a clock tower, arched windows and a glazed porch towards the forecourt (east side).
    hx, hz = X(297), 92; brick = "#b0614a"; F(289, 60, 312, 126, .2, "#cdc7b8", "paving", .18)
    s = walls(k, hx, hz, 12, 34, 6.6, brick, "masonry", .2); quoins(s, 6.4, "#e8dfcb")
    def arch(sd, u, w, h, lit, y0=1.3):
        r = w / 2; col, mat = (WARM, "lit") if lit else ("#6d93a0", "glass"); P = lambda g, d: [sd.p(u + a * g, y0 + b * (g if b > 0 else 1) - (d if b == 0 else 0), .05 + (.05 if g == 1 else 0)) for a, b in [(-r, 0), (r, 0)] + [(math.cos(t * math.pi / 10) * r, h + math.sin(t * math.pi / 10) * r) for t in range(11)]]
        k.poly(P(1.13, .14), "#e8dfcb", center=sd.p(u, 2, -3)); k.poly(P(1, 0), col, mat, sd.p(u, 2, -3)); [sd.box(u + i * w / 1.2, y0 + h / 2 + .2, .12, .07, h + .3, .04, WHITE) for i in (-.33, .33)]; [sd.box(u, y0 + h * i, .12, w, .06, .04, WHITE) for i in (.4, .85)]
    for q in "LR":
        for i, u in enumerate((-14, -10.6, -7.2, 7.2, 10.6, 14)): arch(s[q], u, 1.9, 2.5, i % 2 == 0)
    for q in "FB": arch(s[q], -3, 1.9, 2.5, True); arch(s[q], 3, 1.9, 2.5, False)
    band(k, s, 6.7, .4, "#e8dfcb", .2); pitched(k, hx, hz, 12, 34, 6.95, 3.6, SLATE, brick, "z", mat="masonry", rows=9)
    c = walls(k, hx, hz, 13.4, 9.6, 8.4, brick, "masonry", .2); quoins(c, 8.2, "#e8dfcb", "LR"); pitched(k, hx, hz, 13.4, 9.6, 8.6, 2.8, SLATE, brick, "x", mat="masonry")
    for q in "LR": sd = c[q]; [arch(sd, u, 2.2, 3.4, u == 0) for u in (-3, 0, 3)]; sd.box(0, 3.6 - .2, 1.3, 9.4, .2, 2.6, "#2f5f50", bottom=True); [sd.box(u, 1.9, 2.4, .16, 3, .16, "#2f5f50") for u in (-4.4, -1.5, 1.5, 4.4)]; sign(sd, "EASTGATE STATION", 7.4, .66, NAVY, width=8.6)
    t = walls(k, hx, hz + 12.6, 4.2, 4.2, 15.5, brick, "masonry", .2); quoins(t, 15.2, "#e8dfcb")
    for q in "FBLR": clock(t[q], 0, 13.4, 1.25); arch(t[q], 0, 1.1, 2, True, 8.6)
    band(k, t, 15.6, .45, "#e8dfcb", .28); tiles(k, hx, hz + 12.6, 4.2, 4.2, 15.95, 4, "#6f9488", .35); k.tube((hx, 19.9, hz + 12.6), .08, 1.8, BRASS, 6, .02)
    for z in (80, 86): chimney(k, hx + 3.4, 8.2, z, 2.6, brick)
    # Link from the ticket hall to the platform, forecourt parking, taxis and cycle racks.
    F(288.4, 88, 291.2, 96, 1.13, stone, "paving", .95); [k.box((X(291.4 + i * .0), .3 + 0, 92), (.01, .01, .01), stone)] if False else None
    F(304.2, 62, 312, 126, .205, "#5b6265", "road"); F(289, 126, 312, 134.4, .19, "#5b6265", "road", .17); F(303, 134, 312, 135, .19, "#5b6265", "road", .17)
    for i in range(12): F(306.4, 66 + i * 3, 311.6, 66.1 + i * 3, .212, white)
    for i in range(11):
        if i not in (2, 5, 9): put(k, minicar(CARS[i % 6], i % 5 == 4), X(309), .21, 67.5 + i * 3, math.pi / 2)
    [put(k, minicar("#e0b03a", style="CarSedan"), X(305.4), .21, 106 + i * 5.4, 0) for i in range(2)]; put(k, prop("Bus", TEAL), X(309.6), .21, 116, 0); t = Kit("bikes"); bikes(t, 0, 0, 5); put(k, t, X(301.6), .2, 66)
    for z in (66, 78, 106, 120): k.tube((X(303.9), .2, z), .1, 5, "#2f5f50", 8, .06); k.box((X(303.9), 5.3, z), (.5, .6, .5), WARM, "lit"); k.box((X(303.9), 5.7, z), (.7, .12, .7), "#2f5f50")
    for z in (76, 100, 122): tree_box(k, X(303.4), z, 1.7)
    # Freight yard beside the siding: container stacks, travelling crane and a loading ramp.
    F(290.6, -214, 312, -126, .13, "#8d918c", "solid", .11); cs = ("#c0503f", "#2f6f8a", "#d9a441", "#4f8f6a", "#e6e3da", "#5b4a78")
    def container(x, y, z, c, turn=0): put(k, prop("Container", c), x, y, z)
    for r in range(3):
        for i in range(8):
            for j in range(1 if r == 0 and i == 4 else 1 + (i * 5 + r * 3) % 3): container(X(299.6 + r * 4.2), .13 + j * 2.52, -206 + i * 10, cs[(i + r * 2 + j) % 6])
    # The travelling crane is its own model with moving parts (GantryCrane in street_kit.py).
    lift(k); bridge(k); return k
def _planter(): p = Kit("p", 3); planter(p, 0, 0, .9, 1.6, .5, "#2f5f50", 0, ("red", "white", "pink", "yellow")); return p

# ---------------------------------------------------------------- trains, front towards -z at z = 0 and running back to +z
def passenger():
    k = Kit("PassengerTrain", 21); L, G = 12.6, .5; n = 5; body_, line = "#eef0ec", TEAL
    for c in range(n):
        z0 = c * (L + G); z1 = z0 + L; nose = c == 0; back = c == n - 1; a, b = z0 + (3 if nose else 0), z1 - (3 if back else 0)
        sec = [(-1.3, .75), (-1.38, 1.5), (-1.36, 2.6), (-1.1, 3.35), (-.6, 3.65), (.6, 3.65), (1.1, 3.35), (1.36, 2.6), (1.38, 1.5), (1.3, .75)]
        for i in range(10):
            (xa, ya), (xb, yb) = sec[i], sec[(i + 1) % 10]; col = line if i in (0, 8) else "#cfd6d6" if i in (3, 4, 5) else body_; k.poly([(xa, ya, a), (xb, yb, a), (xb, yb, b), (xa, ya, b)], col, center=(0, 2, (a + b) / 2))
        for zz, end in ((a, nose), (b, back)):
            if not end: k.poly([(x, y, zz) for x, y in sec], "#8a9497", center=(0, 2, (a + b) / 2)); continue
            d = -1 if zz == a else 1; rows = [(0, sec)] + [(t, [(x * (1 - .34 * t * t), .75 + (y - .75) * (1 - .52 * t ** 1.6), 0)[:2] for x, y in sec]) for t in (.35, .7, 1)]
            for (t0, s0), (t1, s1) in zip(rows, rows[1:]):
                for i in range(10): j = (i + 1) % 10; glassy = i in (3, 4, 5) and t0 > .01; k.poly([(*s0[i], zz + d * t0 * 3), (*s0[j], zz + d * t0 * 3), (*s1[j], zz + d * t1 * 3), (*s1[i], zz + d * t1 * 3)], "#26343c" if glassy else line if i in (0, 8) else body_, "glass" if glassy else "solid", (0, 1.6, zz - d))
            k.poly([(x, y, zz + d * 3) for x, y in rows[-1][1]], line, center=(0, 1.5, zz)); [k.box((e * .55, 1.15, zz + d * 3.02), (.34, .2, .06), WARM if nose else RED, "lit") for e in (-1, 1)]; k.box((0, .75, zz + d * 2.9), (.5, .3, .7), "#33393c")
        for e in (-1, 1):
            m = int((b - a - 1.2) / 1.45)
            for i in range(m):
                z = a + .6 + (i + .5) * (b - a - 1.2) / m; dr = i in (1, m - 2); w_ = (b - a - 1.2) / m
                if dr: k.box((e * 1.375, 2, z), (.05, 2.3, w_ - .16), "#d9a441"); [k.box((e * 1.405, 2.35, z + q * w_ / 4.6), (.03, 1, .42), "#33454f", "glass") for q in (-1, 1)]; k.box((e * 1.41, 2, z), (.03, 2.3, .04), INK)
                else: k.box((e * 1.375, 2.2, z), (.05, .95, w_ - .14), "#33454f", "glass")
            k.box((e * 1.38, 1.55, (a + b) / 2), (.04, .1, b - a), "#d9a441")
        k.box((0, .72, (z0 + z1) / 2), (2.2, .34, L - 1.4), "#33393c", bottom=True)
        for z in (z0 + 2.4, z1 - 2.4): k.box((0, .55, z), (2, .3, 2.6), "#474f52"); [branch(k, (e * .72 - .07, .78 - .0, z + q * .9), (e * .72 + .07, .78, z + q * .9), .4, "#26292b", 10) for e in (-1, 1) for q in (-1, 1)]
        ac(k, 0, 3.62, (a + b) / 2, 1.3, 2.4, .32, 2)
        if c in (1, 3): z = z0 + 2.6; k.box((0, 3.75, z), (1, .16, 1.4), "#5c676b"); branch(k, (0, 3.8, z), (0, 4.45, z + 1), .05, RED, 5); branch(k, (0, 4.45, z + 1), (0, 5.05, z), .05, RED, 5); k.box((0, 5.06, z), (1.7, .06, .3), "#33393c", bottom=True)
        if c < n - 1: k.box((0, 2.1, z1 + G / 2), (2.1, 2.5, G + .1), "#33393c", bottom=True)
        for q in "LR":
            if c == 2: lettering(Side(k, 0, (a + b) / 2, 2.76, b - a, q), "EASTGATE EXPRESS", 1.13, .02, .4, WHITE)
    return k
def freight():
    global Q; Q = 1
    try: return _freight()
    finally: Q = 0
def _freight():
    """Diesel locomotive and eight wagons; every vehicle is its own piece so the train can bend over hills."""
    cars = []
    def new(z): k = Kit("car"); k.baked = True; k.at = z; k.weighted = True; cars.append(k); return k
    red, cream, dark = "#b8452c", "#f3e6c4", "#2b3033"
    k = new(6.7); L = 12.4; z = 0; underframe(k, 0, L, "#2b3033")
    # Rounded cab with a raked windscreen in two panes.
    profile(k, [(-6.15, 1.16), (-6.32, 1.75), (-6.12, 2.62), (-5.62, 3.72), (-5.2, 3.95), (-3.3, 3.95), (-3.3, 1.16)], 1.4, red, .14, "gloss"); F = lambda y, o: -6.12 + (y - 2.62) * .5 / 1.1 - o
    profile(k, [(-6.17, 1.2), (-6.345, 1.75), (-6.26, 2.14), (-5.6, 2.14), (-5.6, 1.2)], 1.408, "#e8b93a", .14, "gloss")
    for e in (-1, 1):
        k.poly([(e * .06, 2.72, F(2.72, .012)), (e * 1.2, 2.72, F(2.72, .012)), (e * 1.14, 3.56, F(3.56, .012)), (e * .06, 3.56, F(3.56, .012))], "#15181a", "soft", (0, 2.5, 0)); k.poly([(e * .11, 2.77, F(2.77, .022)), (e * 1.14, 2.77, F(2.77, .022)), (e * 1.09, 3.51, F(3.51, .022)), (e * .11, 3.51, F(3.51, .022))], GLASSY, "glass", (0, 2.5, 0)); branch(k, (e * .3, 2.76, F(2.76, .05)), (e * .75, 3.3, F(3.3, .05)), .014, "#101213", 4, "soft")
        rbox(k, (e * .86, 1.78, -6.3), (.46, .3, .1), "#15181a", .05); [lathe(k, (e * (.86 + u), 1.78, -6.33), [(-.04, 0), (-.03, .085), (0, .095)], LENS, 14, "z", "lit") for u in (-.11, .11)]
        X = e * 1.41; [k.poly([(X, 2.62, a), (X, 2.62, b), (X, 3.42, b), (X, 3.42, a + (.28 if a < -5.5 else 0))], "#15181a", "soft", (0, 2.5, -4.7)) for a, b in ((-5.86, -5.0), (-4.75, -3.95))]; [k.poly([(X + e * .008, 2.68, a + .06), (X + e * .008, 2.68, b - .05), (X + e * .008, 3.36, b - .05), (X + e * .008, 3.36, a + (.3 if a < -5.5 else .05))], GLASSY, "glass", (0, 2.5, -4.7)) for a, b in ((-5.86, -5.0), (-4.75, -3.95))]
        [pipe(k, [(e * 1.46, 1.4, zz), (e * 1.46, 3.2, zz)], .022, CHROME, 7, "gloss") for zz in (-3.86, -3.46)]; rbox(k, (e * 1.405, 2.2, -3.66), (.012, 2.0, .34), mul(rgb(red), .8), .004, "gloss")
        # Walkway with a proper handrail beside the engine room.
        rbox(k, (e * 1.27, 1.3, 1.45), (.34, .06, 9.2), "#4a5255", .015); pipe(k, [(e * 1.4, 2.35, -3.1), (e * 1.4, 2.35, 5.9)], .026, "#e8b93a", 7, "gloss"); [pipe(k, [(e * 1.4, 1.3, -3.0 + i * 1.48), (e * 1.4, 2.35, -3.0 + i * 1.48)], .022, "#e8b93a", 6, "gloss") for i in range(7)]
        for i in range(6): zz = -2.3 + i * 1.42; rbox(k, (e * 1.105, 2.2, zz), (.02, 1.5, 1.22), mul(rgb(red), .93), .008, "gloss"); [rbox(k, (e * 1.125, 1.62 + j * .13, zz), (.02, .035, .9), mul(rgb(red), .62), .006) for j in range(4)]; rbox(k, (e * 1.13, 2.5, zz + .5), (.02, .14, .04), CHROME, .008, "gloss")
        rbox(k, (e * .84, .82, 0), (.62, .56, 2.6), dark, .12); rbox(k, (e * 1.105, 3.12, 1.4), (.03, .12, 8.9), cream, .01, "gloss")
        pipe(k, [(e * .4, 4.02, -5.0), (e * .4, 4.02, -4.5)], .045, BRASS, 8, "gloss"); lathe(k, (e * .4, 4.02, -5.2), [(0, .12), (.2, .05)], BRASS, 12, "z", "gloss")
    profile(k, [(0, 0)] * 0 or [(-3.35, 1.16), (-3.35, 3.5), (6.0, 3.5), (6.12, 3.3), (6.12, 1.16)], 1.09, red, .16, "gloss"); rbox(k, (0, 3.56, 1.4), (1.5, .12, 9), "#4a4f50", .05); rbox(k, (0, 1.75, 6.13), (2.0, .7, .04), "#e8b93a", .02, "gloss")
    for zz in (-1.4, .6, 3.4): lathe(k, (0, 3.6, zz), [(0, .78), (.2, .74), (.2, .66), (.08, .62), (.08, 0)], "#3a4043", 26, "y", "gloss"); [rbox(k, (0, 3.8, zz), (1.42, .03, .04), "#6f787b", .008, "gloss", a * math.pi / 4) for a in range(4)]; lathe(k, (0, 3.7, zz), [(0, .16), (.12, .14), (.12, 0)], "#6f787b", 14, "y", "gloss")
    lathe(k, (0, 3.6, 5.1), [(0, .34), (.42, .3), (.42, .22), (.2, .2)], "#23282a", 18, "y"); rbox(k, (0, 4.02, -4.2), (.9, .16, .9), "#d9d4c4", .06, "gloss")
    for q in "LR": lettering(Side(k, 0, 1.4, 2.3, 9, q), "EASTPORT CARGO", 2.72, .02, .56, "#fff3d6")
    cols = ("#2f6f8a", "#4f8f6a", "#d2963a", "#a8483a")
    for n in range(8):
        k = new(18 + n * 10.6); underframe(k, 0, 9.5)
        if n in (0, 1, 4): [container(k, 0, 1.23, q * 2.36, cols[(n + (q > 0)) % 4], 4.6) for q in (-1, 1)]
        elif n in (2, 5):
            c = "#dfe3e1" if n == 2 else "#33424b"; lathe(k, (0, 2.5, 0), [(-4.5, 0), (-4.46, .55), (-4.3, .95), (-4.05, 1.2), (-3.9, 1.27), (3.9, 1.27), (4.05, 1.2), (4.3, .95), (4.46, .55), (4.5, 0)], c, 36, "z", "gloss"); [lathe(k, (0, 2.5, zz), [(-.05, 1.27), (-.05, 1.31), (.05, 1.31), (.05, 1.27)], "#8d9698", 36, "z", "gloss") for zz in (-3.1, -1.1, 1.1, 3.1)]; lathe(k, (0, 2.5, 0), [(-.45, 1.272), (-.45, 1.28), (.45, 1.28), (.45, 1.272)], "#d2963a" if n == 5 else TEAL, 36, "z", "gloss")
            lathe(k, (0, 3.7, 0), [(0, .42), (.28, .42), (.34, .34), (.34, 0)], "#8d9698", 20, "y", "gloss"); rbox(k, (0, 3.83, 0), (.7, .04, 6.6), "#7d868a", .012); [rbox(k, (e * .9, 1.42, zz), (.5, .5, .4), dark, .05) for e in (-1, 1) for zz in (-3.1, 3.1)]
            for e in (-1, 1): [pipe(k, [(e * 1.34, 1.2, u), (e * 1.34, 2.7, u), (e * .95, 3.5, u), (e * .5, 3.95, u)], .022, CHROME, 6, "gloss") for u in (-.2, .2)]; [pipe(k, [(e * 1.34, 1.35 + i * .27, -.2), (e * 1.34, 1.35 + i * .27, .2)], .016, CHROME, 5, "gloss") for i in range(6)]; pipe(k, [(e * .42, 4.4, -3.2), (e * .42, 4.4, 3.2)], .02, CHROME, 6, "gloss"); [pipe(k, [(e * .42, 3.75, u), (e * .42, 4.4, u)], .018, CHROME, 5, "gloss") for u in (-3.2, -1.1, 1.1, 3.2)]
        elif n in (3, 6):
            c = "#8a4f3a" if n == 3 else "#566066"
            for e in (-1, 1):
                k.hull([[(e * .78, 1.3, -3.6), (e * .78, 1.3, 3.6), (e * 1.3, 2.0, 4.3), (e * 1.3, 2.0, -4.3)], [(e * 1.3, 2.0, -4.3), (e * 1.3, 2.0, 4.3), (e * 1.3, 3.15, 4.5), (e * 1.3, 3.15, -4.5)]], c, "gloss"); rbox(k, (e * 1.33, 3.17, 0), (.14, .13, 9.1), mul(rgb(c), 1.15), .04, "gloss"); [profile(k, [(zz - .05, 1.35), (zz + .05, 1.35), (zz + .05, 3.12), (zz - .05, 3.12)], .06, mul(rgb(c), .85), .015, "gloss", x=e * 1.34) for zz in (-3.9, -2.6, -1.3, 0, 1.3, 2.6, 3.9)]
                k.poly([(-1.3, 3.15, e * 4.5), (1.3, 3.15, e * 4.5), (1.3, 2.0, e * 4.3), (.78, 1.3, e * 3.6), (-.78, 1.3, e * 3.6), (-1.3, 2.0, e * 4.3)], c, "gloss", (0, 2.4, 0)); rbox(k, (0, 3.17, e * 4.52), (2.7, .13, .12), mul(rgb(c), 1.15), .04, "gloss"); [pipe(k, [(u, 1.2, e * 4.66), (u, 3.1, e * 4.66)], .02, CHROME, 6, "gloss") for u in (.7, 1.05)]; [pipe(k, [(.7, 1.45 + i * .3, e * 4.66), (1.05, 1.45 + i * .3, e * 4.66)], .016, CHROME, 5, "gloss") for i in range(6)]
            # Heaped stone or coal with loose lumps on top.
            base = "#9a9384" if n == 3 else "#2f3234"; P = lambda i, j: Vector((-1.24 + i * 2.48 / 8, 2.92 + max(0, 1 - abs(i - 4) / 4.2) * (.42 + .22 * math.sin(j * .9)) + (noise.noise(Vector((i * .7, j * .7, n))) * .14 if 0 < i < 8 else 0), -4.4 + j * 8.8 / 24))
            [k.poly([P(i, j), P(i, j + 1), P(i + 1, j + 1), P(i + 1, j)], mul(rgb(base), k.rnd.uniform(.8, 1.2)), "solid") for i in range(8) for j in range(24)]; [ball(k, tuple(P(k.rnd.randint(1, 7), k.rnd.randint(1, 23))), k.rnd.uniform(.07, .16), mul(rgb(base), k.rnd.uniform(.85, 1.3)), n=5) for _ in range(22)]
        else:
            for zz in (-3.3, 0, 3.3): [rbox(k, (e * 1.24, 2.0, zz + u), (.1, 1.6, .12), "#4f6b7a", .02, "gloss") for e in (-1, 1) for u in ((0,) if zz == 0 else (0,))]
            rbox(k, (0, 1.26, 0), (2.4, .07, 9.4), "#4f6b7a", .02, "gloss"); rbox(k, (0, 2.84, 0), (2.5, .1, 9.4), "#4f6b7a", .03, "gloss"); [put(k, bake(m, cols[(i + h * 2) % 4], 1), 0, 1.3 + h * 1.6, -2.35 + i * 4.7) for h in (0, 1) for i, m in enumerate(("CarSedan", "CarHatch"))]; [pipe(k, [(e * 1.24, 3.2, -4.6), (e * 1.24, 3.2, 4.6)], .025, CHROME, 6, "gloss") for e in (-1, 1)]; [pipe(k, [(e * 1.24, 2.88, -4.6 + i * 1.84), (e * 1.24, 3.2, -4.6 + i * 1.84)], .02, CHROME, 5, "gloss") for e in (-1, 1) for i in range(6)]
    return cars
def train_objects(cars):
    """One object per vehicle and surface, named car<number>@<centre>, each turning about its own middle."""
    made = []
    for n, k in enumerate(cars):
        k.shaded = True
        for o in k.objects(): o.name = o.data.name = f"car{n}@{k.at:.2f}@{o.data.materials[0].name.split('.')[0]}"; made.append(o)
    return made
def split_cars(k, n, pitch):
    """Cuts the finished passenger train into its carriages."""
    cars = []
    for c in range(n): q = Kit("car"); q.at = (c + .5) * pitch - .25; q.weighted = True; cars.append(q)
    for mat, (v, f, col, uv) in k.parts.items():
        for face in f:
            m = sum(v[i].z for i in face) / len(face); q = cars[max(0, min(n - 1, int(m / pitch)))]; V, F, C, U = q.parts.setdefault(mat, ([], [], [], [])); b = len(V); V += [v[i] - Vector((0, 0, q.at)) for i in face]; F.append(tuple(range(b, b + len(face)))); C += [col[i] for i in face]; U += [uv[i] for i in face]
    return cars

if __name__ == "__main__":
    planes = [airliner("AirlinerTeal", TEAL, "#c3ccce"), airliner("AirlinerCoral", "#c8553d", "#c9ced0")]
    if "railway" in sys.argv:   # "-- railway" builds only the line, station and yard
        rl = rails(); clear(); export(rl.name, rl.objects("-base")); save_props(rl); print("RAILWAY_READY"); sys.exit(0)
    if "airport" in sys.argv: ap = airport(); clear(); export(ap.name, ap.objects("-base")); save_props(ap); print("AIRPORT_READY"); sys.exit(0)
    if "--" in sys.argv:   # "-- vehicles" builds only the planes and trains
        for k in planes: clear(); export(k.name, k.objects("-base")); save_props(k)
        clear(); export("PassengerTrain", train_objects(split_cars(passenger(), 5, 13.1))); clear(); export("FreightTrain", train_objects(freight())); print("VEHICLES_READY"); sys.exit(0)
    ap, rl, pt, ft = airport(), rails(), passenger(), freight(); built = planes + [ap, rl]
    for k in built: clear(); export(k.name, k.objects("-base")); save_props(k)
    clear(); export("PassengerTrain", train_objects(split_cars(pt, 5, 13.1))); clear(); export("FreightTrain", train_objects(ft))
    print("TRANSPORT_READY", json.dumps(report)); show = Kit("parked")
    for z, p in zip((-73, -45, -17), (planes[0], planes[1], planes[0])): put(show, p, AX - 436, 2.07, z, -math.pi / 2)
    ground = Kit("ground"); ground.poly([(-400, 0, -400), (400, 0, -400), (400, 0, 305), (-400, 0, 305)], "#66834f", center=(0, -9, 0)); ground.poly([(-900, -.2, 305), (900, -.2, 305), (900, -.2, 1000), (-900, -.2, 1000)], "#2f7f98", center=(0, -9, 0))
    scene([ap, show, ground], [(0, 0)] * 3, [("airport-over.png", (-165, 120, 190), (10, 0, -40)), ("airport-apron.png", (52, 26, -4), (-6, 4, -48)), ("airport-front.png", (-105, 24, -10), (-50, 6, -48)), ("airport-tower.png", (-6, 26, -108), (-40, 8, -168)), ("airport-gate.png", (30, 9, -52), (0, 3, -66))])
    show = Kit("trains"); put(show, pt, RX - 274.5, 0, 62, 0); [put(show, c, RX - 281.5, rise(180 + c.at), 180 + c.at) for c in ft]
    scene([rl, show, ground], [(0, 0)] * 3, [("railway-over.png", (-62, 42, 156), (-2, 3, 88)), ("railway-platform.png", (6, 8, 132), (-6, 3, 90)), ("railway-city.png", (52, 26, 50), (-10, 4, 92)), ("railway-yard.png", (-58, 30, -108), (-14, 2, -170)), ("railway-train.png", (18, 5, 46), (3, 2, 66)), ("freight-front.png", (-14, 6.5, 168), (-3, 3.4, 190)), ("freight-side.png", (-20, 9, 206), (-4, 4, 226)), ("freight-tail.png", (-17, 11, 285), (-4, 7, 262)), ("bridge-shore.png", (-70, 30, 250), (0, 8, 340)), ("bridge-side.png", (-120, 26, 420), (0, 8, 440)), ("bridge-deck.png", (-3.5, 13, 296), (-3.5, 9, 420))])
