"""Packaged groceries, household goods, electronics and shop stock. Real sizes in metres."""
import json
from pathlib import Path
from food import *
WORK = Path(__file__).resolve().parents[2] / "artifacts/interiors"
CELL = json.loads((WORK / "cells.json").read_text()); PRODUCTS = json.loads((WORK / "products.json").read_text(encoding="utf-8"))
from_labels = {}
exec((Path(__file__).parent / "labels.py").read_text(encoding="utf-8").split("BOLD = ")[1].join(["BOLD = ", ""]).split("\ndef pack")[0], from_labels)
BOLD = from_labels["BOLD"]
def col(p): return BOLD.get(p["id"], p["color"])
# ---------------------------------------------------------------- packs
def bottle(k, cell, liquid, cap="#f4f4f0", r=.036, h=.26, neck=.013, x=0, z=0, label=(.3, .62), shoulder=.72, clear=False):
    a, b = h * label[0], h * label[1]; s = h * shoulder
    prof = [(r * .85, 0), (r, .006), (r, a), (r * 1.012, a), (r * 1.012, b), (r, b), (r, s), (r * .82, s + (h - s) * .3), (neck, s + (h - s) * .62), (neck, h - .012)]
    k.lathe(x, z, prof, liquid, "gloss", 16, cell, (3, 4)); k.lathe(x, z, [(neck * 1.25, h - .02), (neck * 1.25, h + .004), (neck * 1.1, h + .006), (.0005, h + .006)], cap, "gloss", 12)
def can(k, cell, r=.037, h=.105, x=0, z=0, y=0): k.lathe(x, z, [(r * .93, y), (r, y + .004), (r, y + .007), (r, y + h - .007), (r, y + h - .004), (r * .93, y + h), (r * .9, y + h - .003), (.0005, y + h - .003)], "#c9ced0", "metal", 18, cell, (2, 3))
def jar(k, cell, fill, lid="#d8b04a", r=.038, h=.11): k.lathe(0, 0, [(r * .9, 0), (r, .006), (r, h * .2), (r * 1.012, h * .2), (r * 1.012, h * .66), (r, h * .66), (r, h * .76), (r * .86, h * .84)], fill, "gloss", 18, cell, (3, 4)); k.lathe(0, 0, [(r * .92, h * .83), (r * .92, h * .99), (r * .86, h), (.0005, h)], lid, "metal", 18)
def tub(k, cell, c, r=.05, h=.1, lid="#f7f5ee"): k.lathe(0, 0, [(r * .8, 0), (r * .98, h * .9)], c, "print", 20, cell, (0, 1)); k.lathe(0, 0, [(r * 1.05, h * .88), (r * 1.05, h * .97), (r, h), (.0005, h)], lid, "gloss", 20)
def pouch(k, cell, c, w=.14, h=.21, d=.07, crimp=True):
    """Pillow bag: flat sealed ends and a full middle, printed front and back."""
    n, m = 8, 10; g = [[(-(i / n - .5) * w * (1 - .05 * S(math.pi * j / m)), j / m * h, (1 - (2 * i / n - 1) ** 4) ** .5 * (S(math.pi * min(1, max(0, j / m))) ** .55) * d / 2 + .001 * S(i * 3 + j * 5)) for i in range(n + 1)] for j in range(m + 1)]
    for s in (-1, 1):
        p = [(x, y, z * s) for row in g for x, y, z in row]; f = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(m) for i in range(n)]
        k.mesh(p, f, "#ffffff", "print", [[cell_uv(cell, (v % (n + 1)) / n if s < 0 else 1 - (v % (n + 1)) / n, (v // (n + 1)) / m) for v in q] for q in f], (0, h / 2, 0))
    if crimp: k.box(0, h, 0, w * .98, .014, .003, mul(c, .8), "gloss"); k.box(0, .004, 0, w * .98, .01, .003, mul(c, .8), "gloss")
def sack(k, cell, c, w=.13, h=.19, d=.075): k.carton(0, 0, 0, w, h * .88, d, cell, c); k.box(0, h * .91, 0, w * .97, .02, d * .6, mul(c, .92)); k.box(0, h * .97, 0, w * .95, .018, d * .22, mul(c, .8))
def gable(k, cell, c, w=.072, h=.235):
    b = h * .78; k.carton(0, 0, 0, w, b, w, cell, "#ffffff"); q = w / 2
    k.mesh([(-q, b, -q), (q, b, -q), (q, b, q), (-q, b, q), (-q, h * .95, 0), (q, h * .95, 0)], [(0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5)], c, "gloss", None, (0, b, 0)); k.box(0, h * .97, 0, w, .02, .004, c, "gloss"); k.lathe(0, 0, [(.013, 0), (.013, .014), (.0005, .014)], c, "gloss", 10) if False else None
    with k.at(0, h * .87, -w * .28, rx=-52): k.lathe(0, 0, [(.014, 0), (.014, .013), (.0005, .013)], c, "gloss", 12)
def jug(k, cell, c, cap="#f0b52a", w=.17, h=.27, d=.09):
    k.box(.0, h * .42, 0, w, h * .84, d, c, "gloss", .022); k.decal(.0, h * .36, -d / 2 - .001, w * .72, h * .5, cell); k.decal(.0, h * .36, d / 2 + .001, w * .72, h * .5, cell, "B"); k.decal(w / 2 + .001, h * .36, 0, d * .6, h * .5, cell, "R", (.2, 0, .8, 1)); k.decal(-w / 2 - .001, h * .36, 0, d * .6, h * .5, cell, "L", (.2, 0, .8, 1))
    k.tube([(-w * .36, h * .8, 0), (-w * .4, h * .98, 0), (-w * .05, h * 1.0, 0), (w * .05, h * .8, 0)], .012, c, "gloss", 8); k.lathe(w * .26, 0, [(.026, h * .82), (.026, h * .98), (.022, h), (.0005, h)], cap, "gloss", 14)
def spray(k, cell, c):
    k.lathe(0, 0, [(.034, 0), (.037, .006), (.037, .04), (.0375, .04), (.0375, .13), (.037, .13), (.03, .165), (.013, .2), (.013, .215)], c, "gloss", 16, cell, (3, 4)); k.box(-.004, .238, 0, .075, .036, .026, "#f4f4f0", "gloss", .008); k.box(.046, .243, 0, .024, .016, .016, "#d8452c", "gloss", .004); k.tube([(.02, .226, 0), (.032, .205, 0), (.026, .186, 0)], .0045, "#d8452c", "gloss", 6)
def pump(k, cell, c, cap="#2f3a3c"): k.lathe(0, 0, [(.032, 0), (.035, .005), (.035, .022), (.0355, .022), (.0355, .115), (.035, .115), (.033, .128), (.014, .14), (.014, .15)], c, "gloss", 18, cell, (3, 4)); k.tube([(0, .15, 0), (0, .182, 0)], .006, cap, "gloss", 8); k.box(.012, .186, 0, .05, .011, .018, cap, "gloss", .004)
def squeeze(k, cell, c, cap="#ffffff"): k.lathe(0, 0, [(.021, 0), (.022, .004), (.022, .026), (.028, .028)], cap, "gloss", 16); k.ball(0, .1, 0, .034, .078, .02, c, "gloss", 16, 8, .6); k.decal(0, .105, -.0215, .046, .07, cell); k.decal(0, .105, .0215, .046, .07, cell, "B"); k.decal(.0345, .1, 0, .026, .06, cell, "R", (.2, 0, .8, 1)); k.decal(-.0345, .1, 0, .026, .06, cell, "L", (.2, 0, .8, 1))
def rolls(k, cell, n=2, tall=.11, r=.052, rows=1):
    for a in range(n):
        for b in range(rows): x, y = (a - (n - 1) / 2) * r * 2.02, b * tall * 1.02; k.lathe(x, 0, [(r, y), (r, y + tall), (r * .42, y + tall), (r * .42, y + tall - .02), (.0005, y + tall - .02)], lambda v: mul("#f4f3ee", 1 + .04 * S(v.y * 300)), "soft", 20); k.lathe(x, 0, [(r * .44, y + tall + .0006), (r * .38, y + tall + .0006)], "#a88558", "soft", 14, cap=False)
    k.decal(0, tall * rows * .5, -r - .002, r * 2 * n * .62, tall * rows * .62, cell); k.decal(0, tall * rows * .5, r + .002, r * 2 * n * .62, tall * rows * .62, cell, "B")
def folded(k, c, cell=None, n=3, w=.25, d=.19, t=.03):
    for i in range(n): k.box(.004 * S(i * 4), t * (i + .5), .003 * C(i * 5), w, t * .96, d, mul(c, (1, .82, 1.18)[i % 3]), r=t * .42)
    if cell is not None: k.decal(0, t * n * .5, -d / 2 - .003, w * .34, t * n * .7, cell); k.decal(w / 2 + .005, t * n * .5, 0, w * .3, t * n * .7, cell, "R"); k.decal(-w / 2 - .005, t * n * .5, 0, w * .3, t * n * .7, cell, "L")
def sleeve(k, cell, c, w=.2, d=.14, h=.03): tray(k, w, d); k.box(0, h, 0, w * .97, .001, d * .97, "#ffffff", "clear"); k.box(w * .27, h * .55, 0, w * .36, h * 1.12, d * 1.02, c); k.decal(w * .27, h * 1.13, 0, w * .36, d, cell, "U"); k.decal(w * .27, h * .5, -d * .52, w * .36, h * 1.0, cell, "F", (0, .35, 1, .65))
def product(p):
    i, c, cell, f = p["id"], col(p), CELL["p:" + p["id"]], p["form"]; k = Item("product_" + i, len(i)); 
    fresh = {"apples": lambda: [apple(k, (a - .5) * .075 + (b % 2) * .01, .037 + (n) * .058, (b - .5) * .075) for n, (a, b) in ((0, (0, 0)), (0, (1, 0)), (0, (0, 1)), (0, (1, 1)))] + [apple(k, 0, .092, 0, c="#a8231f")],
        "oranges": lambda: [citrus(k, (a - .5) * .08, .04, (b - .5) * .08) for a in (0, 1) for b in (0, 1)] + [citrus(k, 0, .098, 0)], "lemons": lambda: [lemon(k, (a - .5) * .08, .031, (b - .5) * .065) for a in (0, 1) for b in (0, 1)] + [lemon(k, 0, .078, 0)],
        "pears": lambda: [pear(k, (a - 1) * .076, 0, (a % 2) * .05 - .02) for a in range(3)], "tomatoes": lambda: [tomato(k, (a - .5) * .076, .032, (b - .5) * .076) for a in (0, 1) for b in (0, 1)] + [tomato(k, 0, .085, 0)], "bananas": lambda: banana(k), "grapes": lambda: grapes(k), "strawberries": lambda: strawberries(k), "blueberries": lambda: blueberries(k),
        "avocados": lambda: (avocado(k, -.03, .02, 60), halfavo(k, .04, -.01)), "onions": lambda: [onion(k, *q) for q in ((-.04, -.02), (.038, -.026), (0, .042))], "broccoli": lambda: broccoli(k), "cucumber": lambda: [cucumber(k, z) for z in (-.024, .024)], "peppers": lambda: [pepper(k, *q) for q in ((-.045, -.02, "#c8261c"), (.04, -.026, "#f0b51f"), (0, .046, "#3f8a33"))],
        "mushrooms": lambda: mushrooms(k), "carrots": lambda: carrots(k), "lettuce": lambda: lettuce(k), "potatoes": lambda: [potato(k, *q) for q in ((-.045, .025, -.03, 1, 20), (.045, .025, -.02, .95, -30), (0, .024, .045, 1.05, 80), (0, .066, 0, .92, 10))]}
    if i in fresh: fresh[i](); return k
    if i == "bread": tin(k)
    elif i == "wholegrain_bread": tin(k, ("#8f5a2a", "#5a3315"), True)
    elif i == "bagels": [bagel(k, (a - .5) * .1, .02 + (n % 2) * .036, (b - .5) * .095) for n in (0, 1) for a in (0, 1) for b in (0,)] + [bagel(k, (a - .5) * .1, .02, .048) for a in (0, 1)]
    elif i == "croissants": croissant(k, 0, 0, -.045); croissant(k, .01, 0, .05, 170); croissant(k, 0, .045, 0, 60)
    elif i == "rolls": [bun(k, (a - 1) * .072, 0, (b - .5) * .072, .036) for a in range(3) for b in (0, 1)]
    elif i == "muffins": [muffin(k, (a - .5) * .085, 0, (b - .5) * .085) for a in (0, 1) for b in (0, 1)]
    elif i in ("tortillas", "pitta"): [k.lathe(.002 * S(n * 4), 0, [(.0005, n * .009), (.1, n * .009), (.102, n * .009 + .004), (.098, n * .009 + .008), (.0005, n * .009 + .0085)], lambda v: mix("#ecd3a0", "#a8733a", noise.noise(v * 55) * 1.6), "soft", 24) for n in range(7)]; k.decal(0, .0655, 0, .1, .1, cell, "U")
    elif i == "milk": gable(k, cell, "#2f6fb0")
    elif i in ("oat_milk", "juice", "orange_juice"): gable(k, cell, mul(c, .8))
    elif i == "eggs": eggs(k)
    elif i == "cheese": cheese(k)
    elif i == "butter": k.carton(0, 0, 0, .12, .05, .07, cell, c); k.decal(0, .0508, 0, .12, .07, cell, "U")
    elif i in ("yogurt", "hummus"): tub(k, cell, c, .046, .07 if i == "hummus" else .1)
    elif i == "ice_cream": tub(k, cell, c, .062, .11, "#f3dfb0")
    elif i == "mozzarella": tray(k, .16, .12, "#e8eef0"); [k.ball(a, .03, 0, .034, .028, .034, "#fbf9f0", "gloss", 14, 8) for a in (-.036, .036)]; film(k, cell, .16, .12, .05)
    elif i == "fresh_pasta": tray(k, .18, .13, "#2f4a56"); [k.tube([(-.07 + a * .02 + .008 * S(t + a), .012 + .006 * (a % 3), -.05 + t * .02) for t in range(6)], .0042, "#efc35c", "soft", 5) for a in range(8)]; film(k, cell, .18, .13)
    elif i in ("chicken", "turkey"): sleeve(k, cell, c); breast(k, -.05, -.028, .008, 10); breast(k, -.045, .03, .008, -8)
    elif i in ("beef", "lamb"): sleeve(k, cell, c); steak(k, -.045, .009, -.005, .95 if i == "beef" else .6, ry=15); i == "lamb" and steak(k, -.05, .009, .042, .6, ry=-20)
    elif i == "minced_beef": sleeve(k, cell, c); mince(k)
    elif i == "chicken_sausages": sleeve(k, cell, c); [sausage(k, -.045 + a * .029, .022, x=-.03) for a in range(4)]
    elif i == "salmon": sleeve(k, cell, c); fillet(k, -.035, .008, -.028); fillet(k, -.035, .008, .03)
    elif i == "fish": tray(k, .3, .13, "#dfeaee"); [k.ball(((a * 37) % 27) / 100 - .13, .012, ((a * 53) % 11) / 100 - .05, .013, .008, .012, "#eaf5f8", "gloss", 6, 4) for a in range(26)]; fish(k, 0, .03, -.028, .95); fish(k, .004, .034, .03, .95, 4)
    elif i == "prawns": tray(k, .18, .13, "#dfeaee"); [prawn(k, (a % 4 - 1.5) * .04, .018, (a // 4 - 1) * .038, a * 70) for a in range(12)]; film(k, cell, .18, .13)
    elif i in ("water", "cola"):
        for a in range(3):
            for b in range(2): (bottle(k, cell, "#bfe0ec", "#2f7fb5", .032, .22, x=(a - 1) * .066, z=(b - .5) * .066) if i == "water" else can(k, cell, .033, .122, (a - 1) * .067, (b - .5) * .067))
    elif i == "sparkling_water": bottle(k, cell, "#7fc0a4", "#2f6b5a", .037, .29)
    elif i == "lemonade": bottle(k, cell, "#f4e27a", "#e2b42a", .037, .28)
    elif i == "smoothie": bottle(k, cell, "#c84a6a", "#ffffff", .032, .19, .017, shoulder=.78)
    elif i == "olive_oil": bottle(k, cell, "#5f6b22", "#22301c", .032, .28, .011, shoulder=.62, label=(.18, .5))
    elif i == "cooking_oil": bottle(k, cell, "#ecc03a", "#d8452c", .04, .27)
    elif i == "cream": bottle(k, cell, "#fbf5e4", "#3b7fc0", .03, .15, .015, label=(.2, .6))
    elif i == "soap": pump(k, cell, "#9fd0c0")
    elif i in ("body_wash", "baby_wash"): pump(k, cell, c, "#ffffff")
    elif i in ("shampoo", "conditioner", "pet_shampoo", "sunscreen"): squeeze(k, cell, c, "#2f4a56" if i == "shampoo" else "#ffffff")
    elif i == "dish_soap": bottle(k, cell, "#58c06a", "#ffffff", .035, .23, .014)
    elif i == "surface_cleaner": spray(k, cell, "#43b98a")
    elif i == "toilet_cleaner": bottle(k, cell, "#2a63b8", "#f4f4f0", .037, .26, .012, shoulder=.66, label=(.15, .55))
    elif i in ("detergent", "softener"): jug(k, cell, c)
    elif i == "deodorant": can(k, cell, .026, .13); k.lathe(0, 0, [(.0265, .128), (.0265, .165), (.022, .17), (.0005, .17)], "#f4f4f0", "gloss", 16)
    elif f == "can": can(k, cell, .042 if i == "tuna" else .037, .046 if i == "tuna" else .108); i == "tuna" and can(k, cell, .042, .046, y=.047)
    elif i == "candle": k.lathe(0, 0, [(.037, 0), (.039, .004), (.039, .015), (.0395, .015), (.0395, .065), (.039, .065), (.039, .085), (.036, .085), (.036, .074), (.0005, .074)], "#e8dff0", "gloss", 20, cell, (3, 4)); k.tube([(0, .074, 0), (0, .086, 0)], .0012, "#2a2a2a", "soft", 5); k.ball(0, .092, 0, .003, .007, .003, "#ffd070", "lit", 7, 5)
    elif i == "baby_food": [k.lathe(x, 0, [(.026, 0), (.028, .004), (.028, .01), (.0284, .01), (.0284, .05), (.028, .05), (.025, .058)], q, "gloss", 14, cell, (3, 4)) or k.lathe(x, 0, [(.027, .057), (.027, .068), (.0005, .069)], "#4fa35c", "metal", 14) for x, q in ((-.06, "#e8a03a"), (0, "#a8c05a"), (.06, "#c86a4a"))]
    elif f == "jar": jar(k, cell, {"honey": "#d98a12", "jam": "#8a1522", "peanut_butter": "#b5793a", "pasta_sauce": "#b0301a", "hot_chocolate": "#5a3220", "spice_mix": "#b5441f"}.get(i, c), r=.027 if i == "spice_mix" else .038, h=.09 if i == "spice_mix" else .14 if i == "pasta_sauce" else .11)
    elif i in ("crisps", "popcorn", "rice_cakes", "sweets"): pouch(k, cell, c)
    elif i in ("frozen_fries", "frozen_vegetables", "frozen_berries", "frozen_dumplings", "nuts", "dried_fruit", "pet_treats", "pasta"): pouch(k, cell, c, .15, .2, .055)
    elif i in ("nappies", "sanitary_pads"): s = 1.5 if i == "nappies" else 1; k.box(0, .075 * s, 0, .15 * s, .15 * s, .09 * s, "#ffffff", "gloss", .02); [k.decal(0, .075 * s, g * (.045 * s + .001), .125 * s, .125 * s, cell, a) for g, a in ((-1, "F"), (1, "B"))]; [k.decal(g * (.075 * s + .001), .075 * s, 0, .06 * s, .125 * s, cell, a, (.2, 0, .8, 1)) for g, a in ((-1, "L"), (1, "R"))]
    elif i == "baby_wipes": k.box(0, .03, 0, .19, .06, .1, "#f4f7f6", "gloss", .02); k.decal(0, .0605, 0, .15, .08, cell, "U"); k.decal(0, .03, -.0505, .15, .045, cell, crop=(0, .4, 1, .9)); k.decal(.0955, .03, 0, .06, .045, cell, "R", crop=(0, .4, 1, .9)); k.decal(-.0955, .03, 0, .06, .045, cell, "L", crop=(0, .4, 1, .9))
    elif i in ("dog_food", "cat_food", "cat_litter"): sack(k, cell, c, .2, .3, .1)
    elif i == "coffee": coffee_bag(k, cell, c)
    elif i == "toothbrushes": [(k.box(x, .1, 0, .009, .17, .007, q, "gloss", .003), k.box(x, .178, -.007, .009, .022, .01, "#ffffff")) for x, q in ((-.018, "#2f8fc0"), (.018, "#e2475c"))]; k.box(0, .1, .006, .08, .2, .002, "#eef4f5"); k.decal(0, .05, -.006, .078, .09, cell); k.decal(0, .1, .0075, .078, .19, cell, "B")
    elif i == "sponges": [k.box(0, .02 + a * .04, 0, .11, .03, .07, q, r=.005) or k.box(0, .038 + a * .04, 0, .11, .008, .07, "#3f7a3f") for a, q in enumerate(("#f3d24a", "#e88aa6", "#7ac0d8"))]
    elif f == "bag": sack(k, cell, c, .11, .18, .065)
    elif i == "toilet_paper": rolls(k, cell, 3, .1, .052, 2)
    elif i == "paper_towels": rolls(k, cell, 2, .24, .058)
    elif i == "tea": k.carton(0, 0, 0, .13, .1, .075, cell, c); k.decal(0, .1008, 0, .13, .075, cell, "U")
    elif i == "chocolate":
        for a in range(4):
            with k.at((a - 1.5) * .003, 0, (a - 1.5) * .017, rx=-6): k.box(0, .085, 0, .08, .17, .011, "#4b2a1c", "gloss", .002); k.decal(0, .08, -.0062, .076, .135, cell); k.decal(0, .08, .0062, .076, .135, cell, "B"); k.box(0, .163, 0, .078, .015, .0095, "#d8b45a", "metal")
    elif i in ("biscuits", "crackers"):
        for a in (-1, 1):
            with k.at(0, .032, a * .034, rz=90): k.lathe(0, 0, [(.026, -.1), (.03, -.094), (.03, .094), (.026, .1)], c, "print", 16, cell, (1, 2))
        with k.at(0, .083, 0, rz=90): k.lathe(0, 0, [(.026, -.1), (.03, -.094), (.03, .094), (.026, .1)], c, "print", 16, cell, (1, 2))
    elif i in ("frozen_pizza", "frozen_meal"): w = .25 if i == "frozen_pizza" else .19; [k.box(0, .02 + a * .04, 0, w, .038, w * .8, mul(c, .9)) or k.decal(0, .02 + a * .04, -w * .4 - .001, w, .036, cell, crop=(0, .55, 1, .85)) or k.decal(w / 2 + .001, .02 + a * .04, 0, w * .8, .036, cell, "R", (0, .55, 1, .85)) or k.decal(-w / 2 - .001, .02 + a * .04, 0, w * .8, .036, cell, "L", (0, .55, 1, .85)) for a in range(3)]; k.decal(0, .1208, 0, w, w * .8, cell, "U")
    elif i in ("foil", "food_wrap", "baking_paper"): [k.box(0, .025 + a * .05, 0, .27, .046, .046, c) or k.decal(0, .025 + a * .05, -.0238, .27, .046, cell, crop=(0, .52, 1, .86)) or k.decal(.1358, .025 + a * .05, 0, .046, .046, cell, "R") or k.decal(-.1358, .025 + a * .05, 0, .046, .046, cell, "L") for a in range(2)]
    elif i == "food_containers": [k.box(0, .025 + a * .058, 0, .19 - a * .03, .046, .13 - a * .02, "#dcebef", "gloss", .01) or k.box(0, .05 + a * .058, 0, .196 - a * .03, .009, .136 - a * .02, ("#3b8fa4", "#e2695a", "#6fa83a")[a], "gloss", .003) for a in range(3)]
    elif i == "mugs": [mug(k, x, q) for x, q in ((-.052, "#e8e2d2"), (.052, "#5f8f8a"))]
    elif i == "plates": [k.lathe(0, 0, [(.06, a * .012), (.115, a * .012 + .013), (.112, a * .012 + .016), (.06, a * .012 + .005), (.0005, a * .012 + .005)], ("#f4f1ea", "#dfe8e6")[a % 2], "gloss", 28) for a in range(5)]
    elif i in ("tea_towels", "bath_towel", "tshirt", "kids_pyjamas"): folded(k, {"tea_towels": "#b5cfc6", "bath_towel": "#e6d8c0", "tshirt": "#5f7f9c", "kids_pyjamas": "#c78aa8"}[i], cell, 3, .24, .18, .036 if i == "bath_towel" else .026)
    elif i == "socks": [k.box((a - 1) * .062, .09, 0, .052, .16, .03, q, r=.014) or k.box((a - 1) * .062, .16, 0, .054, .022, .032, mul(q, 1.5), r=.008) for a, q in enumerate(("#8f9aab", "#e8e2d2", "#5f6f86"))]; k.box(0, .1, 0, .186, .06, .034, "#ffffff"); k.decal(0, .1, -.0178, .18, .056, cell, crop=(0, .5, 1, .86)); k.decal(0, .1, .0178, .18, .056, cell, "B", crop=(0, .5, 1, .86))
    elif i == "slippers": [k.box(x, .012, 0, .085, .022, .24, "#5b4636", r=.01) or k.ball(x, .034, -.055, .044, .034, .07, "#9d8192", n=14, m=7) or k.ball(x, .03, .03, .034, .01, .06, "#f3e9dc", n=10, m=5) for x in (-.052, .052)]
    elif i == "notebook": [k.box(.003 * S(a * 5), .008 + a * .016, 0, .15, .014, .2, "#f6f1e2") or k.box(.003 * S(a * 5), .0155 + a * .016, 0, .153, .0016, .203, q, "gloss") for a, q in enumerate(("#c14f3a", "#2f5f66", "#e2b04a", "#5a3f63"))]; k.decal(0, .0651, 0, .13, .13, cell, "U")
    elif i in ("pens", "pencils"): k.box(0, .055, 0, .085, .11, .022, c); k.decal(0, .055, -.0115, .085, .11, cell); k.decal(0, .055, .0115, .085, .11, cell, "B"); [k.tube([((a - 3) * .0115, .1, 0), ((a - 3) * .0115, .15, 0), ((a - 3) * .0115, .166, 0)], [.0045, .0045, .0008], q, "gloss", 6) for a, q in enumerate(("#e2475c", "#f0b52a", "#f6e05a", "#4fa35c", "#3b8fc4", "#7a5cc0", "#2a2a2a"))]
    elif i == "tape": [k.lathe((a - 1) * .07, 0, [(.018, 0), (.032, 0), (.032, .022), (.018, .022), (.018, 0)], q, "gloss", 20, cap=False) for a, q in enumerate(("#d8c08a", "#dfe8ea", "#c9853c"))]; k.lathe(0, 0, [(.018, .024), (.034, .024), (.034, .05), (.018, .05), (.018, .024)], "#5f8fb5", "gloss", 20, cap=False)
    elif i == "gift_wrap": [k.tube([((a - 1.5) * .046, 0, .02 * S(a * 3)), ((a - 1.5) * .046, .34, .02 * S(a * 3))], .021, q, "gloss", 12) for a, q in enumerate(("#c8392c", "#3f6b46", "#e2b04a", "#7a5cc0"))]; k.box(0, .16, -.02, .19, .05, .045, "#ffffff"); k.decal(0, .16, -.0435, .1, .05, cell, crop=(0, .4, 1, .7))
    elif i == "greeting_card": [k.box((a - 1) * .035, .085, .012 * a, .11, .15, .003, "#ffffff") or k.decal((a - 1) * .035, .085, .012 * a - .002, .11, .15, (CELL["art2"], CELL["art6"], cell)[a]) for a in (2, 1, 0)]
    elif i == "flowers": bouquet(k, ("#e79aac", "#f6e2ea", "#c8506a"))
    else:
        w, h, d = {"cereal": (.19, .28, .065), "toothpaste": (.19, .045, .042), "salt": (.075, .13, .05), "dishwasher_tabs": (.17, .2, .07), "tissues": (.22, .08, .11), "bandages": (.1, .07, .035), "bin_bags": (.13, .08, .06), "granola_bars": (.16, .12, .05), "fish_fingers": (.2, .14, .05), "baby_cereal": (.13, .18, .06), "baby_bottle": (.09, .18, .08)}.get(i, (.14, .19, .07))
        if h < .06: [k.carton(0, a * h * 1.02, 0, w, h, d, cell, c) for a in range(3)]
        else: k.carton(0, 0, 0, w, h, d, cell, c)
        if i == "tissues": k.mesh([(-.04, h, -.01), (.04, h, .01), (.03, h + .06, .012), (-.01, h + .075, -.008), (-.045, h + .05, .006)], [(0, 1, 2, 3, 4)], "#ffffff")
    return k
def mug(k, x=0, c="#e8e2d2", z=0, fill="#5a321c"): k.lathe(x, z, [(.03, 0), (.036, .004), (.037, .088), (.034, .088), (.033, .072), (.0005, .072)], lambda v: lin(fill) if v.y > .07 and math.hypot(v.x - x, v.z - z) < .03 else lin(c), "gloss", 18); k.tube([(x, .072, z - .035), (x, .07, z - .056), (x, .045, z - .062), (x, .022, z - .054), (x, .018, z - .035)], .0052, c, "gloss", 7)
def coffee_bag(k, cell, c, w=.12, h=.22, d=.07): k.box(0, h * .43, 0, w, h * .86, d, c, "gloss", .008); [k.decal(0, h * .42, g * (d / 2 + .001), w * .86, h * .6, cell, a) for g, a in ((-1, "F"), (1, "B"))]; [k.decal(g * (w / 2 + .001), h * .42, 0, d * .8, h * .6, cell, a, (.2, 0, .8, 1)) for g, a in ((-1, "L"), (1, "R"))]; k.box(0, h * .91, 0, w * .95, h * .1, d * .38, c, "gloss", .008); k.box(0, h * .97, 0, w, .016, d * .42, "#e8dcc0", "metal", .003)
def bloom(k, x, y, z, r, c, kind=0):
    if kind == 0:   # rose
        for i in range(9): a = i * 2.4; q = r * (.12 + .75 * i / 9); k.ball(x + C(a) * q * .7, y + r * (.42 - .42 * i / 9), z + S(a) * q * .7, r * .5, r * .42, r * .5, mul(c, 1.25 - .5 * (i % 3) / 3), "soft", 7, 5)
    elif kind == 1:   # daisy
        for i in range(9): a = i * .698; k.mesh([(x + C(a) * r * .2, y, z + S(a) * r * .2), (x + C(a + .24) * r * .75, y + r * .18, z + S(a + .24) * r * .75), (x + C(a) * r, y + r * .1, z + S(a) * r), (x + C(a - .24) * r * .75, y + r * .18, z + S(a - .24) * r * .75)], [(0, 1, 2, 3)], c)
        k.ball(x, y + r * .06, z, r * .27, r * .16, r * .27, "#e8b52a", n=8, m=5)
    else:   # tulip
        for i in range(6): a = i * 1.047; k.mesh([(x, y - r * .4, z), (x + C(a - .5) * r * .55, y + r * .2, z + S(a - .5) * r * .55), (x + C(a) * r * .4, y + r * 1.05, z + S(a) * r * .4), (x + C(a + .5) * r * .55, y + r * .2, z + S(a + .5) * r * .55)], [(0, 1, 2, 3)], mul(c, 1 + .2 * (i % 2)))
def bouquet(k, cs, h=.3, paper_="#efe3cc", kind=None, wrap=True):
    if wrap: k.lathe(0, 0, [(.022, 0), (.03, h * .3), (.085, h * .72)], lambda v: mul(paper_, 1 + .12 * S(math.atan2(v.z, v.x) * 9)), "soft", 22, cap=False); k.lathe(0, 0, [(.032, h * .27), (.032, h * .34)], "#b5523f", "gloss", 14, cap=False)
    for i in range(12): a = i * 2.4; r = .08 * math.sqrt(i / 12); y = h * (.92 - .16 * (i / 12) ** 2); k.tube([(C(a) * .012, h * .25, S(a) * .012), (C(a) * r, y, S(a) * r)], .0025, "#4f7a35", "leaf", 4, False); bloom(k, C(a) * r, y, S(a) * r, .034, cs[i % len(cs)], i % 3 if kind is None else kind)
    for i in range(9): a = i * 2.4 + 1; sprig(k, C(a) * .055, h * .7, S(a) * .055, .055, ["#4f7a35", "#6b9a48"], 3, .8)

# ---------------------------------------------------------------- electronics, 1:1
WHITE, DARK_, SILVER, INK = "#eceeec", "#1c2226", "#b9c0c4", "#2c3438"
def tv(k, w=1.45, stand=True):
    h = w * .575; y = h / 2 + (.09 if stand else 0); k.box(0, y, 0, w, h, .035, "#14181b", "gloss", .008); k.box(0, y, .03, w * .6, h * .5, .04, "#1c2226", "soft", .01); k.decal(0, y + .004, -.0185, w * .975, h * .94, CELL["screen0"], crop=(0, .1, 1, .67 + .1), surf="print")
    if stand: [k.box(g * w * .33, .05, 0, .035, .1, .025, SILVER, "metal", .004) or k.box(g * w * .33, .008, 0, .05, .016, .26, SILVER, "metal", .004) for g in (-1, 1)]
def console(k):
    k.box(0, .2, 0, .1, .4, .26, WHITE, "gloss", .03); k.box(0, .2, 0, .06, .41, .27, DARK_, "gloss", .02); k.box(0, .3, -.1365, .006, .16, .002, "#7fd0ff", "lit"); k.box(-.012, .16, -.136, .004, .12, .003, "#000000"); gamepad(k, .24, -.02)
    k.box(-.27, .1, .02, .14, .19, .016, "#22428f"); k.decal(-.27, .1, .011, .14, .19, CELL["goods22"]); 
def gamepad(k, x=0, z=0, c=WHITE):
    k.box(x, .035, z, .13, .032, .065, c, "gloss", .015); [k.ball(x + g * .056, .028, z - .028, .023, .02, .042, c, "gloss", 12, 7) for g in (-1, 1)]; [k.lathe(x + g * .024, z - .012, [(.0085, .05), (.0085, .059), (.0005, .06)], DARK_, "gloss", 10) for g in (-1, 1)]
    [k.ball(x - .043 + C(a) * .011, .052, z + .014 + S(a) * .011, .0042, .003, .0042, q, "gloss", 7, 4) for a, q in ((0, "#e2475c"), (1.57, "#4fc06a"), (3.14, "#3b8fc4"), (4.71, "#f6b52a"))]; k.box(x + .043, .052, z + .014, .026, .005, .008, DARK_); k.box(x + .043, .052, z + .014, .008, .005, .026, DARK_)
def slate(k, x, w, h, cell, crop):
    with k.at(x, .012, 0, rx=22): k.box(0, h / 2, 0, w, h, .008, DARK_, "gloss", .003); k.decal(0, h / 2, -.0046, w * .92, h * .93, cell, crop=crop); k.box(0, h * .9, .006, w * .3, h * .1, .005, SILVER, "metal", .002)
    k.box(x, .006, .02, w * .8, .012, .1, "#dfe4e4", "gloss", .003); k.tube([(x, .012, .05), (x, .05, .035)], .006, SILVER, "metal", 6)
def phones(k): [slate(k, (a - 1) * .13, .075, .155, CELL["screen1"], ((.0, 0, .52, 1), (.2, 0, .72, 1), (.48, 0, 1, 1))[a]) for a in range(3)]
def tablets(k): [slate(k, x, .2, .27, CELL[c], (.12, 0, .88, 1)) for x, c in ((-.14, "screen1"), (.14, "art1"))]
def laptop(k, x=0, z=0, c=SILVER):
    with k.at(x, 0, z):
        k.box(0, .009, 0, .34, .016, .235, c, "metal", .004); k.box(0, .0176, .03, .29, .001, .11, "#2a3034"); [k.box(-.13 + a * .0237, .0188, -.008 + b * .024, .02, .0018, .02, "#101416") for a in range(12) for b in range(4)]; k.box(0, .0176, -.068, .1, .001, .062, mul(c, .8), "metal")
        with k.at(0, .016, .118, rx=14): k.box(0, .108, 0, .34, .216, .007, c, "metal", .003); k.decal(0, .108, -.0042, .325, .2, CELL["screen2"], crop=(0, .1, 1, .9))
def headphones(k):
    k.lathe(0, 0, [(.06, 0), (.062, .008), (.01, .014), (.008, .24), (.0005, .25)], SILVER, "metal", 20); k.tube([(C(a) * .088, .165 + S(a) * .1, 0) for a in (math.pi * i / 14 for i in range(15))], .0085, DARK_, "gloss", 9)
    for g in (-1, 1):
        with k.at(g * .088, .145, 0, rz=90): k.lathe(0, 0, [(.038, -.016), (.042, -.008), (.042, .008), (.036, .016), (.0005, .016)], INK, "gloss", 20); k.lathe(0, 0, [(.014, g * .017), (.04, g * .02), (.036, g * .034), (.02, g * .034)], "#4a3a32", "soft", 20)
def washer(k, c=WHITE):
    k.box(0, .43, 0, .6, .84, .58, c, "gloss", .012); k.box(0, .775, -.291, .58, .11, .012, "#dfe3e3", "gloss", .004)
    with k.at(0, .4, -.292, rx=-90): k.lathe(0, 0, [(.2, 0), (.2, .025), (.178, .034), (.15, .024)], SILVER, "metal", 30, cap=False); k.lathe(0, 0, [(.152, .022), (.1, .05), (.0005, .058)], "#27333b", "gloss", 26, cap=False); k.lathe(0, 0, [(.1, .052), (.0005, .06)], "#4a5f6c", "gloss", 20, cap=False)
    with k.at(.02, .775, -.297, rx=-90): k.lathe(0, 0, [(.034, 0), (.032, .024), (.0005, .025)], SILVER, "metal", 20)
    k.box(.19, .775, -.298, .15, .05, .004, "#cfd6d6", "gloss"); k.decal(-.19, .778, -.2985, .15, .055, CELL["screen4"], crop=(.1, .66, .9, .92)); [k.lathe(a * .24, b * .22, [(.025, 0), (.025, .015)], INK, "soft", 8) for a in (-1, 1) for b in (-1, 1)]
def fridge(k, c="#d5dadb"):
    k.box(0, .93, .02, .7, 1.84, .62, c, "gloss", .012); k.box(0, 1.23, -.315, .69, 1.2, .05, c, "metal", .012); k.box(0, .31, -.315, .69, .58, .05, c, "metal", .012); k.box(0, .615, -.31, .69, .012, .04, "#20262a")
    k.tube([(.29, .75, -.34), (.29, .77, -.385), (.29, 1.3, -.385), (.29, 1.32, -.34)], .012, SILVER, "metal", 8); k.tube([(.29, .2, -.34), (.29, .22, -.385), (.29, .52, -.385), (.29, .54, -.34)], .012, SILVER, "metal", 8); k.box(-.12, 1.32, -.342, .17, .26, .006, "#20262a", "gloss", .01); k.box(-.12, 1.25, -.3455, .12, .09, .003, "#3a4348", "gloss"); k.box(-.12, 1.41, -.3455, .1, .03, .003, "#8fe0ff", "lit")
def microwave(k): k.box(0, .14, 0, .48, .27, .34, "#c2c8ca", "metal", .01); k.box(-.0 + .06, .14, -.172, .34, .23, .008, "#15191c", "gloss", .004); k.box(.06, .14, -.177, .25, .14, .002, "#39424a", "gloss"); k.decal(-.175, .14, -.1715, .1, .22, CELL["screen4"], crop=(.1, 0, .9, .95)); k.tube([(-.1, .06, -.176), (-.1, .07, -.2), (-.1, .21, -.2), (-.1, .22, -.176)], .007, SILVER, "metal", 7); [k.box(a * .18, .004, b * .11, .03, .01, .03, INK) for a in (-1, 1) for b in (-1, 1)]
def kettle(k, c=SILVER): k.lathe(0, 0, [(.085, 0), (.088, .012), (.075, .022)], INK, "gloss", 22); k.lathe(0, 0, [(.078, .022), (.082, .04), (.074, .12), (.056, .19), (.05, .2), (.02, .208), (.0005, .21)], c, "metal", 24); k.ball(0, .216, 0, .013, .011, .013, INK, "gloss", 9, 6); k.tube([(-.055, .19, 0), (-.105, .19, 0), (-.13, .15, 0), (-.125, .07, 0), (-.085, .05, 0)], .0115, INK, "gloss", 9); k.tube([(.06, .13, 0), (.088, .165, 0), (.105, .185, 0)], [.022, .014, .009], c, "metal", 10)
def toaster(k, c="#c8392c", toast=True):
    k.box(0, .1, 0, .28, .18, .17, c, "gloss", .035); k.box(0, .012, 0, .27, .02, .16, INK, "gloss", .006); [k.box(0, .1895, z, .2, .004, .026, "#14181a") for z in (-.032, .032)]; toast and [k.box(0, .2, z, .125, .05, .014, "#d9a052", r=.006) for z in (-.032, .032)]
    k.box(.144, .12, 0, .01, .03, .035, INK, "gloss", .004); k.box(.141, .1, 0, .003, .1, .008, "#14181a")
    with k.at(.14, .05, .045, rz=-90): k.lathe(0, 0, [(.014, 0), (.013, .012), (.0005, .013)], SILVER, "metal", 14)
def vacuum(k): k.box(0, .035, -.08, .27, .05, .13, INK, "gloss", .016); k.box(0, .035, -.146, .25, .02, .012, "#c8392c", "gloss"); k.tube([(0, .05, -.05), (0, .14, .0), (0, .75, .12)], .015, SILVER, "metal", 9); k.lathe(0, .2, [(.0005, .7), (.045, .7), (.052, .73), (.052, .9), (.045, .93)], "#c8392c", "gloss", 18); k.box(0, .87, .135, .055, .2, .09, INK, "gloss", .02); k.tube([(0, .97, .14), (0, 1.03, .19), (0, 1.0, .26), (0, .88, .25)], .015, INK, "gloss", 9); k.tube([(.0, .93, .2), (0, 1.0, .2)], .035, INK, "gloss", 14)

# ---------------------------------------------------------------- shop stock
def ball_(k, kind, r=.11):
    if kind == "football":
        gold = (1 + 5 ** .5) / 2; caps = [Vector(v).normalized() for a in (-1, 1) for b in (-gold, gold) for v in ((0, a, b), (a, b, 0), (b, 0, a))]
        k.ball(0, r, 0, r, r, r, lambda v: "#1b2024" if max((v - Vector((0, r, 0))).normalized().dot(c) for c in caps) > .925 else "#f6f6f2", "gloss", 30, 20)
    elif kind == "basketball": k.ball(0, r * 1.08, 0, r * 1.08, r * 1.08, r * 1.08, "#d2691e", "soft", 20, 14); q = r * 1.085; [k.tube([(C(t) * q, q + S(t) * q, 0) if a == 0 else (0, q + S(t) * q, C(t) * q) if a == 1 else (C(t) * q, q, S(t) * q) for t in (math.tau * i / 24 for i in range(25))], .0022, "#1b1512", "soft", 4, False) for a in range(3)]
    elif kind == "tennis": k.ball(0, .034, 0, .034, .034, .034, "#cfe23a", "soft", 14, 10); k.tube([(.0345 * C(t) * (1 - .25 * C(2 * t) ** 2) ** .5, .034 + .0165 * C(2 * t), .0345 * S(t) * (1 - .25 * C(2 * t) ** 2) ** .5) for t in (math.tau * i / 24 for i in range(25))], .0013, "#ffffff", "soft", 4, False)
    else: k.ball(0, r, 0, r, r, r, lambda v: ("#f2c23e", "#2f6fae", "#ffffff")[int((math.atan2(v.z, v.x) + math.pi) / math.tau * 5.99) % 3], "gloss", 24, 14)
def shirt(k, y=0, print_=None, surf="tint", c="#ffffff", d=.05, long=False):
    """Garment with a full chest, sloping shoulders, open neck and real sleeves. Neck at y."""
    n = 20; L = .66; secs = [(0, .085, .55), (-.022, .13, .7), (-.05, .185, .85), (-.12, .2, 1), (-.25, .198, 1.05), (-.42, .2, 1), (-L + .02, .208, 1), (-L, .206, .95)]
    p = [(C(t_) * w * (1 + .012 * S(t_ * 5 + q * 9)), y + q + (.028 * abs(C(t_)) ** 2 if j == 0 else 0) - (.03 if j == 0 and S(t_) < 0 else 0) * abs(S(t_)), S(t_) * d * .55 * e * (1 + .1 * S(t_ * 7 + q * 16))) for j, (q, w, e) in enumerate(secs) for t_ in (math.tau * i / n for i in range(n))]
    k.mesh(p, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(secs) - 1) for i in range(n)], lambda v: mul(c, 1 + .07 * S(v.x * 42 + v.y * 9)), surf, None, (0, y - .3, 0))
    ring = p[:n]; k.tube(ring + [ring[0]], .0065, mul(c, .8), surf, 5, False)
    for g in (-1, 1):
        path = [(.15, -.075, .07), (.215, -.12, .075), (.27, -.2, .07)] + ([(.3, -.36, .055), (.315, -.56, .042)] if long else [(.292, -.245, .072)]); m = 12; q = []
        for i, (a, b, r) in enumerate(path):
            u = Vector(path[min(i + 1, len(path) - 1)][:2]) - Vector(path[max(i - 1, 0)][:2]); u.normalize(); q += [(g * (a - u.y * r * C(t_)), y + b + u.x * r * C(t_), S(t_) * d * .5 * (r / .075)) for t_ in (math.tau * z / m for z in range(m))]
        k.mesh(q, [(j * m + i, j * m + (i + 1) % m, (j + 1) * m + (i + 1) % m, (j + 1) * m + i) for j in range(len(path) - 1) for i in range(m)], mul(c, .95), surf)
    if print_ is not None: k.decal(0, y - .23, -d * .62, .15, .15, print_)
def hanger(k, y): k.tube([(-.17, y - .05, 0), (0, y + .012, 0), (.17, y - .05, 0), (-.17, y - .05, 0)], .005, "#b58a55", "soft", 6); k.tube([(0, y + .01, 0), (0, y + .06, 0), (.018, y + .078, 0), (.02, y + .1, 0), (0, y + .112, 0), (-.018, y + .1, 0)], .0025, SILVER, "metal", 6)
def shoe(k, x=0, z=0, c="#ffffff", sole="#f4f4f0", surf="tint", a=0):
    with k.at(x, 0, z, ry=a):
        out = [(.034 * C(t) * (1 + .22 * (S(t) < 0) * -S(t)), .135 * S(t)) for t in (math.tau * i / 20 for i in range(20))]; k.slab(out, 0, .026, sole, "soft"); k.slab([(p * 1.02, q * 1.015) for p, q in out], .02, .031, "#e8702a", "gloss")
        secs = [(-.13, .012, .034), (-.1, .032, .054), (-.05, .036, .072), (-.01, .033, .094), (.03, .031, .112), (.08, .031, .112), (.115, .028, .11), (.13, .012, .08)]; p = [(C(t) * w, .03 + max(0, S(t)) * (h - .03), zz) for zz, w, h in secs for t in (math.pi * i / 8 for i in range(9))]
        k.mesh(p, [(i * 9 + j, i * 9 + j + 1, (i + 1) * 9 + j + 1, (i + 1) * 9 + j) for i in range(7) for j in range(8)], c, surf, None, (0, .05, 0)); [k.box(0, .078 + i * .0115, -.045 + i * .0165, .042, .003, .006, "#ffffff") for i in range(4)]; k.ball(0, .108, .075, .024, .008, .042, "#26282a", n=12, m=5); k.box(0, .07, .131, .02, .05, .004, "#e8702a", "gloss")
def dumbbell(k, x=0, z=0, r=.045, c="#2f6fae"): 
    with k.at(x, r, z, rz=90): k.lathe(0, 0, [(.0005, -.09), (r, -.09), (r, -.045), (.014, -.045), (.014, .045), (r, .045), (r, .09), (.0005, .09)], c, "gloss", 6)
def racket(k):
    k.tube([(C(t) * .115, .5 + S(t) * .15, 0) for t in (math.tau * i / 28 for i in range(29))], .009, "#c8392c", "gloss", 7, False); [k.tube([(x, .5 - .15 * math.sqrt(1 - (x / .115) ** 2), 0), (x, .5 + .15 * math.sqrt(1 - (x / .115) ** 2), 0)], .0011, "#f4f4ea", "soft", 3, False) for x in [(a - 5) * .02 for a in range(11)]]; [k.tube([(-.115 * math.sqrt(1 - (y / .15) ** 2), .5 + y, 0), (.115 * math.sqrt(1 - (y / .15) ** 2), .5 + y, 0)], .0011, "#f4f4ea", "soft", 3, False) for y in [(a - 6) * .021 for a in range(13)]]
    [k.tube([(g * .05, .365, 0), (g * .012, .25, 0)], .008, "#c8392c", "gloss", 6) for g in (-1, 1)]; k.tube([(0, .26, 0), (0, .17, 0), (0, 0, 0)], [.013, .016, .017], "#1b2024", "soft", 8)
def bear(k, c="#b5793a"):
    f = lambda v: mul(c, 1 + noise.noise(v * 220) * .35); k.ball(0, .1, 0, .075, .09, .065, f, n=16, m=10); k.ball(0, .1, -.03, .052, .066, .045, "#e6c79a", n=12, m=8); k.ball(0, .225, 0, .064, .058, .058, f, n=16, m=10); k.ball(0, .212, -.047, .03, .024, .026, "#e6c79a", n=12, m=7); k.ball(0, .222, -.072, .01, .007, .006, "#22160e", "gloss", 8, 5)
    for g in (-1, 1): k.ball(g * .048, .278, 0, .024, .024, .014, f, n=10, m=7); k.ball(g * .024, .238, -.05, .0068, .0075, .006, "#130c08", "gloss", 8, 5); k.ball(g * .078, .135, -.024, .026, .05, .028, f, n=10, m=7); k.ball(g * .05, .034, -.062, .034, .032, .055, f, n=11, m=7); k.ball(g * .05, .034, -.112, .02, .02, .008, "#e6c79a", n=9, m=5)
    k.ball(0, .172, -.05, .012, .01, .01, "#c8392c", "gloss", 8, 5); [k.ball(g * .024, .172, -.05, .02, .014, .008, "#c8392c", "gloss", 9, 5) for g in (-1, 1)]
def truck(k, c="#d8392c"): k.box(0, .055, 0, .26, .025, .11, INK); k.box(-.085, .11, 0, .08, .1, .105, c, "gloss", .014); k.box(-.1, .13, 0, .055, .04, .108, "#a8d0e0", "gloss", .006); k.box(.045, .115, 0, .15, .085, .11, "#f2c23e", "gloss", .01); [k.box(x, .12, -.056, .01, .08, .006, "#d09a22", "gloss") for x in (0, .045, .09)]; [wheel(k, x, .038, z, .036, .026) for x in (-.08, .035, .095) for z in (-.055, .055)]
def wheel(k, x, y, z, r, w, c="#1b1e20"):
    with k.at(x, y, z, rx=90): k.lathe(0, 0, [(.0005, -w / 2), (r * .55, -w / 2), (r, -w / 2), (r, w / 2), (r * .55, w / 2), (.0005, w / 2)], c, "soft", 16); k.lathe(0, 0, [(r * .5, -w / 2 - .002), (r * .5, w / 2 + .002)], SILVER, "metal", 12)
def blocks(k): [k.box(x, y, z, .06, .06, .06, q, "gloss", .008) for x, y, z, q in ((-.07, .03, 0, "#d8392c"), (0, .03, .01, "#2f6fae"), (.07, .03, -.005, "#f2c23e"), (-.035, .092, .005, "#4fa35c"), (.035, .092, 0, "#7a5cc0"), (0, .153, .003, "#e8702a"))]
def ringstack(k): k.lathe(0, 0, [(.07, 0), (.072, .012), (.0005, .014)], "#e6c79a", "soft", 20); [bagel_(k, .026 + i * .027, .042 - i * .006, .0145, q) for i, q in enumerate(("#d8392c", "#e8902a", "#f2c23e", "#4fa35c", "#2f6fae"))]; k.ball(0, .17, 0, .02, .02, .02, "#d8392c", "gloss", 12, 8)
def bagel_(k, y, r, t, c): k.lathe(0, 0, [(r + C(a) * t, y + S(a) * t) for a in (math.tau * i / 8 for i in range(9))], c, "gloss", 18, cap=False)
def duck(k): k.ball(0, .045, 0, .062, .042, .046, "#f6cf2a", "gloss", 16, 9); k.ball(-.034, .105, 0, .034, .034, .032, "#f6cf2a", "gloss", 14, 9); k.ball(-.069, .1, 0, .016, .007, .018, "#ea7a1e", "gloss", 9, 5); [k.ball(-.056, .114, g * .021, .005, .006, .004, "#16100a", "gloss", 7, 5) for g in (-1, 1)]; k.ball(.055, .068, 0, .022, .018, .02, "#f6cf2a", "gloss", 9, 6)
def toybox(k, n, w=.2, h=.2, d=.08): k.carton(0, 0, 0, w, h, d, CELL["goods%d" % n], from_labels_color(n))
def from_labels_color(n): return ["#ffffff", "#f6b52a", "#2f6fae", "#4fa35c", "#d63b3b", "#8fd0e0", "#f3d6dc", "#e6ece6", "#f3c65a", "#1f2f5f", "#d8392c", "#f3b8c6", "#3fa0a8", "#7a5cc0", "#6b4630", "#b5563a", "#4f7a6b", "#f0cfd2", "#26384d", "#e8702a", "#f3ead2", "#e6ecd8", "#22428f", "#c8392c"][n]
def books(k, n, w=.5, h=.24, d=.17):   # one printed cell shows eight spines
    for i in range(8): r = ((i * 7 + n * 3) % 5) / 5; hh = h * (.82 + .18 * r); x = (3.5 - i) * w / 8; k.box(x, hh / 2, r * .02, w / 8 - .002, hh, d - .02 * r, "#efe6d2"); u = i / 8; k.decal(x, hh / 2, r * .02 - (d - .02 * r) / 2 - .001, w / 8 - .002, hh, CELL[f"spines{n % 4}"], crop=(u, 0, u + .125, 1)); k.decal(x, hh / 2, r * .02 + (d - .02 * r) / 2 + .001, w / 8 - .002, hh, CELL[f"spines{(n + 1) % 4}"], "B", crop=(u, 0, u + .125, 1))
def bookstack(k, n=4): [(k.box(0, .014 + i * .03, 0, .16 - .008 * i, .024, .22 - .008 * i, "#f3ecd9"), k.box(0, .027 + i * .03, 0, .164 - .008 * i, .003, .224 - .008 * i, q), k.box(0, .0015 + i * .03, 0, .164 - .008 * i, .003, .224 - .008 * i, q), k.box(.082 - .004 * i, .014 + i * .03, 0, .003, .027, .224 - .008 * i, q)) for i, q in enumerate(("#2f4a5f", "#c14f3a", "#3f6b46", "#e6dcc4", "#7a5cc0")[:n])]; k.decal(0, .0288 + (n - 1) * .03, 0, .155 - .008 * n, .215 - .008 * n, CELL["cover%d" % (n % 6)], "U")
def bookface(k, n):
    with k.at(0, 0, 0, rx=14): k.box(0, .12, 0, .16, .24, .028, "#f3ecd9"); k.decal(0, .12, -.0148, .162, .242, CELL[f"cover{n}"]); k.box(0, .12, .0146, .162, .242, .002, "#444444")
def wine(k, n=20, glass_="#1f3320", x=0): bottle(k, CELL[f"goods{n}"], glass_, "#5a1f2a" if n == 20 else "#c9a24a", .0375, .3, .0135, x=x, label=(.18, .48), shoulder=.6)
def wineglass(k, x=0, z=0, fill="#5a1220"): k.lathe(x, z, [(.034, 0), (.033, .003), (.005, .008), (.004, .08), (.018, .092), (.038, .125), (.036, .175), (.031, .195)], "#ffffff", "clear", 18, cap=False); fill and k.lathe(x, z, [(.006, .088), (.03, .106), (.036, .126), (.0005, .127)], fill, "gloss", 16, cap=False)
def medicine(k, n): k.carton(0, 0, 0, .105, .075, .035, CELL[f"goods{n}"], from_labels_color(n)); k.carton(.0, .0755, .002, .105, .075, .035, CELL[f"goods{n}"], from_labels_color(n))
def pillbottle(k, n): k.lathe(0, 0, [(.028, 0), (.03, .004), (.03, .014), (.0303, .014), (.0303, .07), (.03, .07), (.028, .08)], "#c8772a", "gloss", 18, CELL[f"goods{n}"], (3, 4)); k.lathe(0, 0, [(.031, .078), (.031, .1), (.0005, .101)], "#ffffff", "gloss", 18)
def cosmetics(k): k.lathe(-.07, 0, [(.032, 0), (.034, .005), (.034, .03)], "#f0cfd2", "gloss", 18); k.lathe(-.07, 0, [(.035, .03), (.035, .05), (.0005, .051)], "#d8b45a", "metal", 18); k.carton(.0, 0, .02, .06, .12, .04, CELL["goods17"], "#f0cfd2"); k.lathe(.065, 0, [(.02, 0), (.021, .07), (.008, .078), (.008, .09)], "#26384d", "gloss", 14); k.lathe(.065, 0, [(.011, .088), (.011, .115), (.0005, .117)], "#d8b45a", "metal", 12); k.tube([(-.02, .008, -.045), (.045, .008, -.052)], .008, "#a8262c", "gloss", 9)
