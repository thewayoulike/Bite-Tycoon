"""The player's hotels and apartment buildings, one storey at a time.

Run: blender --background --factory-startup --python-exit-code 3 --python tools/build-towers.py
Each look is one GLB holding a ground floor (base), three upper storeys (a, b, c) and a roof.
BusinessTowers.cs stacks them, so a building shows exactly the floors the player has opened.
Front is -z. Everything stays inside the 16.8 m plot. Ground floor 3.3 m, upper storeys 2.9 m.
"""
from pathlib import Path
source = (Path(__file__).resolve().parent / "build-city-look.py").read_text(encoding="utf-8")
# Reuse the kit helpers without rebuilding the city models.
exec(compile(source.split("clear()\nkits = [")[0], "build-city-look.py", "exec"))
report.clear()

W, D, CZ, G, FH = 15.4, 13.4, .5, 3.3, 2.9   # body, its centre, ground floor and storey heights
BRONZE, WARM = "#a07c48", "#e9cf98"
LOOKS = {
    "heritage": dict(wall="#a9644b", mat="masonry", trim="#efe3cb", frame="#33403f", accent="#2f5a50", base="#d9cbb0", slate="#4c5a64"),
    "modern": dict(wall="#e9e7e0", mat="solid", trim="#fbfaf5", frame="#2f3a40", accent=BRONZE, base="#4b555a", slate="#2f3a40"),
    "garden": dict(wall="#d8cbb0", mat="solid", trim="#f6efdf", frame="#5a4a3a", accent="#a4794e", base="#b9ab90", slate="#6c8a4e"),
}
HOTEL = {  # Hotels take their own colours so the two kinds never read as the same building.
    "heritage": dict(wall="#e3d3b3", mat="solid", accent="#7a3540", base="#c9b58f", slate="#46525c"),
    "modern": dict(wall="#59666c", accent="#c08a4a", trim="#eeeae0"),
    "garden": dict(wall="#eee8da", accent="#8c6a46", base="#7f8f78"),
}

def sides(k, y, h, c, solid=True, inset=0):
    if solid: k.box((0, y + h / 2, CZ), (W - inset, h, D - inset), c["wall"], c["mat"])
    return {s: Side(k, 0, CZ, W - inset, D - inset, s) for s in "FBLR"}

def tall(s, u, y, w, h, c, lit, panes=2, frame=.09):
    """Full-height window: deep frame, glass set back behind it, one opening light."""
    k = s.k
    for e in (-1, 1): s.box(u + e * (w / 2 + frame / 2), y, .07, frame, h + frame * 2, .18, c["frame"])
    s.box(u, y + h / 2 + frame / 2, .07, w, frame, .18, c["frame"]); s.box(u, y - h / 2 - frame / 2, .1, w + .2, frame, .24, c["trim"])
    tone = k.rnd.uniform(.82, 1.2)
    s.pane(u, y, .03, w, h, WARM if lit else mul(rgb("#557480"), tone), "lit" if lit else "glass")
    if not lit and k.rnd.random() < .6:   # curtains drawn to the edges
        for e in (-1, 1): s.pane(u + e * (w / 2 - w * .09), y, .038, w * .16, h, "#d9d2c2", "solid")
    for i in range(1, panes): s.box(u + w * (i / panes - .5), y, .06, .05, h, .07, c["frame"])

def rail(s, u, y, w, o, c, style):
    """Balcony balustrade standing on y, o metres out from the wall."""
    if style == "heritage":
        n = max(4, round(w / .2))
        for i in range(n + 1): s.box(u + w * (i / n - .5), y + .47, o, .03, .9, .03, c["frame"])
    elif style == "modern": s.box(u, y + .5, o, w, .85, .04, "#9fb8bd", "glass")
    else:
        for i in range(4): s.box(u, y + .2 + i * .21, o, w, .13, .05, c["accent"])
    s.box(u, y + .97, o, w + .06, .07, .1, c["accent"] if style == "modern" else c["frame"])

def balcony(s, u, y, w, deep, c, style, plants=True):
    k = s.k
    s.box(u, y + .02, deep / 2, w, .17, deep, c["trim"], bottom=True)
    rail(s, u, y + .1, w - .08, deep - .06, c, style)
    for e in (-1, 1):
        if style == "heritage":
            for i in range(1, 5): s.box(u + e * (w / 2 - .05), y + .57, deep * i / 5, .03, .9, .03, c["frame"])
            s.box(u + e * (w / 2 - .05), y + 1.07, deep / 2, .07, .07, deep, c["frame"])
            s.box(u + e * w * .36, y - .2, deep * .35, .14, .32, deep * .6, c["trim"])
        else: s.box(u + e * (w / 2 - .04), y + .57, deep / 2, .05, .9, deep - .1, "#9fb8bd" if style == "modern" else c["accent"], "glass" if style == "modern" else "solid")
    if plants:
        x, yy, z = s.p(u + w * k.rnd.choice((-.36, .36)), y + .1, deep * .55)
        k.tube((x, yy, z), .17, .32, "#b56b4c", 7, .22); shrub(k, (x, yy + .28, z), .3)

def base(kind, style, c):
    k = Kit("base", 3); hotel = kind == "Hotel"; stone = c["base"]
    k.box((0, .1, 0), (16.7, .2, 16.7), "#bdb5a5"); k.box((0, .28, CZ), (W + .3, .24, D + .3), "#8f887a")
    s = {q: Side(k, 0, CZ, W, D, q) for q in "FBLR"}
    k.box((0, G - .14, CZ), (W, .28, D), c["trim"], bottom=True)
    # Lobby you can see into, closed off by a panelled wall in front of the lifts and stores.
    k.box((0, .4, CZ), (W - .1, .05, D - .1), "#a79c89"); k.box((0, 1.7, 5.6), (W - .4, 2.7, .2), "#c8b594"); k.box((0, 1.6, 5.46), (3.4, 2.3, .1), c["accent"])
    for x in (-5, 0, 5): k.box((x, G - .33, -.5), (.3, .08, 8), "#ffe9bd", "lit", bottom=True)
    # Corner piers and window piers.
    for key in "FBLR":
        n = 5 if key in "FB" else 4; sd = s[key]
        for i in range(n + 1):
            u = (i / n - .5) * (sd.w - .7); sd.box(u, G / 2 + .1, -.02, .7 if i in (0, n) else .34, G - .2, .5, stone, "solid")
            if style == "heritage": sd.box(u, .55, .06, .82 if i in (0, n) else .46, .5, .56, c["trim"])
        step = (sd.w - .7) / n
        for i in range(n):
            u = (i + .5 - n / 2) * step; door = i == n // 2 and key == "F"; back = key == "B" and i in (0, 4)
            if back:   # service doors and a slatted bin store
                sd.box(u, 1.65, -.05, step - .34, 2.5, .12, c["wall"], c["mat"]); sd.box(u, 1.45, .05, 1.5, 2.1, .1, c["frame"])
                for j in range(6): sd.box(u, .65 + j * .3, .12, 1.4, .07, .04, mul(rgb(c["frame"]), 1.5))
                continue
            sd.pane(u, 1.75, -.02, step - .34, 2.5, "#c9dcdd", "clear")
            sd.box(u, 2.55, 0, step - .34, .07, .1, c["frame"])
            if door or key == "B" and i == 2:
                for e in (-1, 0, 1): sd.box(u + e * .95, 1.45, .03, .08, 2.2, .1, BRONZE)
                sd.box(u, 2.5, .03, 2, .12, .12, BRONZE)
                for e in (-1, 1): sd.box(u + e * .14, 1.4, .12, .05, .8, .05, "#d9b36a")
            else:
                sd.box(u, .55, 0, step - .34, .3, .14, c["frame"])
                if style == "heritage" and key != "F": sd.awning(u, 2.95, step - .5, c["accent"], .55, .4)
        sd.box(0, G - .16, .1, sd.w + .3, .34, .5, c["trim"], bottom=True)
    # Entrance canopy: its front edge carries the illuminated business name.
    f = s["F"]; reach = 2.05; edge = "#d8c9a8" if style == "heritage" else c["trim"]
    f.box(0, 3.12, reach / 2, 10.8, .3, reach, edge, bottom=True); f.box(0, 2.95, reach / 2, 10.4, .05, reach - .3, "#ffe9bd", "lit", bottom=True)
    for u in (-5, -1.75, 1.75, 5) if hotel else (-5, 5):
        x, _, z = f.p(u, 0, reach - .35)
        if style == "modern": k.box((x, 1.6, z), (.16, 2.8, .3), BRONZE)
        else: k.tube((x, .2, z), .24, .3, c["trim"], 10); k.tube((x, .5, z), .15, 2.3, BRONZE if hotel else c["trim"], 10); k.tube((x, 2.75, z), .15, .22, c["trim"], 10, .26)
    if hotel: f.box(0, .215, 1.1, 2.6, .03, 2, "#8a3434")
    f.box(0, .28, .7, 4.4, .2, 1, "#a79f90")
    for u in (-7, 7, -3.3, 3.3):
        x, _, z = f.p(u, 0, 1.15 if abs(u) > 4 else .8); k.tube((x, .2, z), .3, .5, c["accent"] if style != "modern" else "#3f484c", 9, .38); shrub(k, (x, .68, z), .46, None, 1, k.rnd.choice(["pink", "white", "violet", "yellow"]))
    b = s["B"]
    b.box(0, 3.12, .55, 4.6, .18, 1.1, c["accent"], bottom=True)
    for u in (-3.3, 3.3):
        x, _, z = b.p(u, 0, .7); k.box((x, .45, z), (2, .5, .7), stone)
        for i in range(4): shrub(k, (x - .75 + i * .5, .66, z), .3, None, 1, ["pink", "white", "yellow", "violet"][i])
    return k

def storey(kind, style, c, n):
    k = Kit("abc"[n], 40 + n * 7 + len(style)); hotel = kind == "Hotel"; r = k.rnd
    y, mid = 0, 1.42
    s = sides(k, 0, FH, c)
    light = lambda p=.2: r.random() < p
    if style == "modern":
        for key in "FBLR":
            sd = s[key]; bays = (6 if hotel else 5) if key in "FB" else 4; step = sd.w / bays
            for i in range(bays):
                u = (i + .5 - bays / 2) * step
                if key in "LR" and i in (0, 3) and not hotel: tall(sd, u, mid, step * .42, 1.9, c, light(), 1); continue
                tall(sd, u, mid, step - .55, 2.3, c, light(), 2 if hotel else 3)
            sd.box(0, FH - .06, .16, sd.w + .5, .24, .5, c["trim"], bottom=True)
            if hotel:
                for i in range(bays + 1): sd.box((i - bays / 2) * step * .985, FH / 2, .3, .1, FH, .42, c["accent"])
        if not hotel:
            for key, deep in (("F", 1.75), ("B", 1.1)):   # full-width balconies, divided between homes
                sd = s[key]; w = W + .3
                sd.box(0, FH - .03, deep / 2, w, .2, deep, c["trim"], bottom=True); sd.box(0, .5, deep - .06, w - .1, .84, .04, "#9fb8bd", "glass"); sd.box(0, .95, deep - .06, w, .06, .1, c["accent"])
                for e in (-1, 1): sd.box(e * (w / 2 - .04), .5, deep / 2, .04, .84, deep, "#9fb8bd", "glass")
                for i in (-1, 1): sd.box(i * W / 5 * 1.5, FH / 2, deep / 2, .1, FH - .2, deep - .25, c["accent"])
                for i in range(3):
                    x, yy, z = sd.p((i - 1) * 5 + r.uniform(-1.4, 1.4), .06, deep * .55); k.tube((x, yy, z), .2, .4, "#4b555a", 7, .25); shrub(k, (x, yy + .34, z), .36)
    elif style == "heritage":
        for key in "FBLR":
            sd = s[key]; n_ = 5 if key in "FB" else 4; step = (sd.w - .8) / n_
            for i in range(n_):
                u = (i + .5 - n_ / 2) * step; out = key in "FB" and i in (1, 3)
                if out and not hotel: tall(sd, u, 1.32, 1.7, 2.2, c, light(), 2); balcony(sd, u, 0, 2.7, 1.45 if key == "F" else 1.05, c, style)
                else:
                    tall(sd, u, 1.5, 1.3, 1.75, c, light(), 2); sd.box(u, 2.56, .08, 1.75, .24, .22, c["trim"]); sd.box(u, 2.6, .13, .26, .34, .26, c["trim"])
                    if hotel and key in "FB":   # shallow French balcony with flowers
                        rail(sd, u, .42, 1.6, .34, c, style); sd.box(u, .44, .2, 1.7, .1, .36, c["trim"], bottom=True)
                        x, yy, z = sd.p(u, .5, .24)
                        for j in range(3): shrub(k, (x + (j - 1) * .42, yy, z), .17, None, 1, ["pink", "white", "red"][(j + i) % 3])
            for e in (-1, 1):   # stone quoins at the corners
                for j in range(4): sd.box(e * (sd.w / 2 - (.32 if j % 2 else .22)), FH * (j + .5) / 4, .05, .62 if j % 2 else .42, FH / 4 - .06, .14, c["trim"])
            sd.box(0, FH - .08, .07, sd.w + .12, .2, .2, c["trim"])
    else:
        for key in "FBLR":
            sd = s[key]; n_ = 4; step = (sd.w - .6) / n_
            for i in range(n_):
                u = (i + .5 - n_ / 2) * step; shift = (i + n) % 2
                tall(sd, u, 1.38, step * .5, 2.15, c, light(), 2)
                e = -1 if shift else 1   # timber sun screen, slid to one side or the other
                for j in range(5): sd.box(u + e * (step * .33 + j * .12 - .12), 1.45, .16, .06, 2.4, .12, c["accent"])
                if key in "FB" and (not hotel and shift or hotel and i in (0, 3) and n != 1):
                    balcony(sd, u, 0, step - .35, 1.6 if key == "F" else 1.05, c, style, False)
                    for j in range(3):
                        x, yy, z = sd.p(u + (j - 1) * .8, .12, (1.6 if key == "F" else 1.05) - .28); shrub(k, (x, yy + .2, z), .33, None, 1, [None, "white", None, "pink", "violet"][(i + j + n) % 5])
                elif key in "FB" or not shift:
                    sd.box(u, .2, .24, step * .56, .3, .42, c["accent"], bottom=True)
                    for j in range(3): x, yy, z = sd.p(u + (j - 1) * .5, .3, .26); shrub(k, (x, yy, z), .26, None, 1, [None, "pink", "white", "yellow"][(i + j) % 4])
            sd.box(0, FH - .07, .1, sd.w + .3, .2, .3, c["trim"], bottom=True)
    return k

def sign(k, c, y):
    """Rooftop HOTEL letters readable from the street in front and from the mall behind."""
    for key in "FB":
        s = Side(k, 0, CZ, 8.4, 1.1, key)
        s.box(0, y + 1.15, 0, 8.4, 1.9, .2, c["accent"]); s.box(0, y + 2.13, 0, 8.6, .1, .3, "#e8c987"); s.box(0, y + .17, 0, 8.6, .1, .3, "#e8c987"); lettering(s, "HOTEL", y + 1.12, .14, 2, "#fff1c9")
    for u in (-3.6, 0, 3.6): k.box((u, y + .6, CZ), (.16, 1.4, .9), "#3a4042")

def crown(kind, style, c):
    k = Kit("roof", 77); hotel = kind == "Hotel"; w, d = W, D
    if style == "heritage":
        cornice(k, 0, CZ, w, d, .32, c["trim"], .42, .42)
        for key in "FBLR":
            sd = Side(k, 0, CZ, w, d, key)
            for i in range(13): sd.box((i - 6) * sd.w / 13, -.12, .24, .18, .42, .42, c["trim"])
        a, b, e, f = w / 2 + .1, d / 2 + .1, w / 2 - 1.2, d / 2 - 1.2; y0, y1 = .5, 3.3; P = lambda x, y, z: (x, y, z + CZ)
        k.hull([[P(-a, y0, -b), P(a, y0, -b), P(e, y1, -f), P(-e, y1, -f)], [P(-a, y0, b), P(a, y0, b), P(e, y1, f), P(-e, y1, f)], [P(-a, y0, -b), P(-a, y0, b), P(-e, y1, f), P(-e, y1, -f)],
                [P(a, y0, -b), P(a, y0, b), P(e, y1, f), P(e, y1, -f)], [P(-e, y1, -f), P(e, y1, -f), P(e, y1, f), P(-e, y1, f)]], c["slate"])
        # Slate courses, so the slope is not one flat sheet.
        for j in range(1, 6):
            t = j / 6; k.box((0, y0 + (y1 - y0) * t, CZ), (2 * (a + (e - a) * t) + .05, .05, 2 * (b + (f - b) * t) + .05), mul(rgb(c["slate"]), .78 if j % 2 else 1.25))
        for key in "FBLR":
            sd = Side(k, 0, CZ, w, d, key); n = 4 if key in "FB" else 3
            for i in range(n):
                u = (i + .5 - n / 2) * sd.w / (n + .4); sd.box(u, 1.75, -.6, 1.5, 2, 1.4, c["trim"]); tall(sd, u, 1.7, .95, 1.35, c, (i + n) % 3 == 0, 2, .07)
                sd.box(u, 2.86, -.5, 1.85, .2, 1.75, c["slate"]); sd.box(u, 3.02, -.5, 1.2, .16, 1.75, c["slate"])
        k.box((0, y1 + .05, CZ), (2 * e + .3, .14, 2 * f + .3), c["trim"])
        for x, z in ((-5, 3.4), (5, 3.4), (-5, -2.6), (5, -2.6)):
            k.box((x, y1 + .65, z), (.9, 1.3, 1.5), "#a5654c", "masonry"); k.box((x, y1 + 1.35, z), (1.1, .14, 1.7), c["trim"])
            for q in (-.4, .4): k.tube((x, y1 + 1.4, z + q), .16, .4, "#b56b4c", 7, .13)
        if hotel: sign(k, c, y1 + .1)
        else: k.box((0, y1 + .5, 1.6), (3, .8, 2.4), "#b9bebd"); solar(k, 0, -1.8, y1 + .1, 3, 1)
    elif style == "modern":
        roof(k, 0, CZ, w + .3, d + .3, .05, c["trim"], "#a9aaa4", .75, plant=False)
        k.box((0, 1.55, 3.1), (9.4, 2.9, 5), c["wall"] if hotel else "#4b555a")   # rooftop lounge
        lounge = {q: Side(k, 0, 3.1, 9.4, 5, q) for q in "FBLR"}
        for key in "FBLR":
            n = 5 if key in "FB" else 3; sd = lounge[key]
            for i in range(n): tall(sd, (i + .5 - n / 2) * sd.w / n, 1.45, sd.w / n - .35, 2.2, c, i % 2 == 0, 1)
        k.box((0, 3.1, 2.7), (10.6, .26, 7), c["trim"], bottom=True); k.box((0, 2.94, 2.7), (10.2, .06, 6.6), "#ffe9bd", "lit", bottom=True)
        for i in range(9): k.box((-4.8 + i * 1.2, 2.85, -2.7), (.1, .16, 3.8), c["accent"], bottom=True)   # pergola over the terrace
        for x in (-4.8, 0, 4.8): k.box((x, 1.4, -4.4), (.14, 2.8, .14), c["accent"])
        k.box((0, 2.75, -4.4), (9.9, .16, .14), c["accent"], bottom=True); k.box((0, .14, -2.6), (10, .1, 4.6), "#a98a62")
        for x in (-3, 0, 3):
            k.box((x, .5, -2.6), (1.9, .5, .8), "#f1ecdf"); k.box((x, .85, -2.2), (1.9, .5, .2), "#d8cdb8")
        for x in (-6.7, 6.7):
            for z in (-4.4, -2.6, -.8, 1): k.box((x, .4, z), (.8, .6, 1.5), "#4b555a"); shrub(k, (x, .68, z), .5, None, 1, k.rnd.choice([None, "white", "pink"]))
        solar(k, 0, 3.4, 3.2, 4, 2)
        if hotel: rooftop(k, c)
    else:
        roof(k, 0, CZ, w + .2, d + .2, .05, c["wall"], "#b3a88f", .7, plant=False)
        k.box((0, .16, CZ), (w - .7, .16, d - .7), "#5f8246", "leaf")
        k.box((0, .27, CZ), (1.7, .08, d - .8), "#d7ccb6"); k.box((0, .27, -1.2), (w - .8, .08, 1.7), "#d7ccb6")
        k.box((0, 1.5, 4.2), (4.6, 2.8, 3.4), c["wall"]); k.box((0, 3, 4), (5.6, .22, 4.6), c["accent"], bottom=True)
        tall(Side(k, 0, 4.2, 4.6, 3.4, "F"), 0, 1.4, 2.6, 2.1, c, True, 3); tall(Side(k, 0, 4.2, 4.6, 3.4, "B"), 0, 1.5, 3, 1.5, c, False, 3)
        for i in range(7): k.box((0, 2.7, -4.4 + i * .85), (4.4, .1, .12), c["accent"], bottom=True)
        for x in (-2, 2):
            for z in (-4.4, .7): k.box((x, 1.45, z), (.14, 2.5, .14), c["accent"])
        for sx in (-1, 1):
            for z, size in ((-4, 1.05), (3.6, 1.2), (1.4, .85)):   # small roof trees
                x = sx * (5.3 if z != 1.4 else 3.9); k.tube((x, .2, z), .1, 1.3, "#6b5038", 6, .07); shrub(k, (x, 1.2, z), size, None, 2); shrub(k, (x + .3, 1.75, z - .2), size * .7)
            for i in range(9): shrub(k, (sx * (2.2 + (i % 5) * 1.15), .24, (-5.4, 6.4)[i > 4] + k.rnd.uniform(-.2, .2)), k.rnd.uniform(.34, .5), None, 1, ["pink", "white", None, "yellow", "violet"][(i * 2 + (sx > 0)) % 5])
        if hotel: rooftop(k, c)
    return k

def rooftop(k, c):
    """HOTEL letters on the parapet, front and back."""
    for key in "FB":
        s = Side(k, 0, CZ, W, D, key); s.box(0, 1.75, -.25, 8, 1.7, .18, c["accent"]); s.box(0, 2.63, -.25, 8.2, .08, .26, "#e8c987"); lettering(s, "HOTEL", 1.72, -.14, 1.8, "#fff1c9")
        for u in (-3.4, 3.4): s.box(u, .8, -.35, .14, 1.2, .14, "#3a4042")

looks = []
for kind in ("Apartments", "Hotel"):
    for style, colours in LOOKS.items():
        clear(); c = {**colours, **(HOTEL[style] if kind == "Hotel" else {})}
        parts = [base(kind, style, c)] + [storey(kind, style, c, n) for n in range(3)] + [crown(kind, style, c)]
        objs = [o for p in parts for o in p.objects("-" + p.name)]
        xs = [(v.co.x, v.co.y) for o in objs for v in o.data.vertices]
        reach = max(max(abs(a), abs(b)) for a, b in xs)
        if reach > 8.4: raise SystemExit(f"{kind} {style} leaves its plot: {reach:.2f}")
        export("Tower" + kind + style.capitalize(), objs); looks.append(parts)
print("TOWERS_READY", json.dumps(report))

# ---------------------------------------------------------------- contact sheet
clear(); sc = bpy.context.scene
engines = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items]
sc.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in engines else engines[0]
sc.eevee.taa_render_samples = 16; sc.view_settings.view_transform = "Standard"
sc.world = bpy.data.worlds.new("w"); sc.world.use_nodes = True; sc.world.node_tree.nodes["Background"].inputs[0].default_value = (.55, .68, .82, 1); sc.world.node_tree.nodes["Background"].inputs[1].default_value = .75
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); sun.data.energy = 3; sun.rotation_euler = (.75, .25, .5); sc.collection.objects.link(sun)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 45
me = bpy.data.meshes.new("floor"); me.from_pydata([(-400, -400, 0), (400, -400, 0), (400, 400, 0), (-400, 400, 0)], [], [(0, 1, 2, 3)]); sc.collection.objects.link(bpy.data.objects.new("floor", me))
for i, parts in enumerate(looks):
    floors = 5 if i < 3 else 4; y = 0
    for j, p in enumerate([parts[0]] + [parts[1 + n % 3] for n in range(floors)] + [parts[4]]):
        for o in p.objects(f"-{i}-{j}"): o.location = ((i % 3 - 1) * 23, (i // 3) * 0, y); o["row"] = i // 3
        y += G if not j else FH
sc.render.resolution_x, sc.render.resolution_y = 1600, 800
for name, front in (("front", -1), ("back", 1)):
    sun.rotation_euler = (front * -.75, .25, .5)
    for row_, kind in enumerate(("apartments", "hotel")):
        for o in bpy.data.objects:
            if "row" in o: o.hide_render = o["row"] != row_
        cam.location = (24, front * 62, 30); cam.rotation_euler = (Vector((1, 0, 9.5)) - cam.location).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = str(PREVIEW / f"towers-{kind}-{name}.png"); bpy.ops.render.render(write_still=True)
print("TOWER_PREVIEWS")
