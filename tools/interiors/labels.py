"""Draws the pack labels, book covers, screens and pictures into one 2048 px atlas. Made-up brands only.
Run: python tools/interiors/labels.py"""
import json, math, random, textwrap
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
ROOT = Path(__file__).resolve().parents[2]; WORK = ROOT / "artifacts/interiors"; ART = ROOT / "UnityComparison/Assets/Prototype/Art/Interiors"; ART.mkdir(parents=True, exist_ok=True)
S, N = 512, 128
products = [p for p in json.loads((WORK / "products.json").read_text(encoding="utf-8")) if p["category"] not in ("Electronics", "Appliances")]
def font(size, face="bold"):
    for f in {"bold": ("arialbd.ttf", "DejaVuSans-Bold.ttf"), "serif": ("georgiab.ttf", "DejaVuSerif-Bold.ttf"), "plain": ("arial.ttf", "DejaVuSans.ttf")}[face]:
        try: return ImageFont.truetype(f, size)
        except OSError: pass
    return ImageFont.load_default(size)
def rgb(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def tone(c, k): c = rgb(c) if isinstance(c, str) else c; return tuple(int(max(0, min(255, v * k if k <= 1 else 255 - (255 - v) / k))) for v in c)
def light(c): r, g, b = rgb(c) if isinstance(c, str) else c; return r * .3 + g * .59 + b * .11
def words(d, text, box, fill, face="bold", most=96, lines=3):
    x0, y0, x1, y1 = box
    for size in range(most, 15, -4):
        f = font(size, face)
        for wrap in range(1, lines + 1):
            parts = textwrap.wrap(text, max(3, math.ceil(len(text) / wrap) + (2 if wrap > 1 else 0)), break_long_words=False, break_on_hyphens=False); tall = size * 1.08 * len(parts)
            if len(parts) <= lines and tall <= y1 - y0 and max(d.textlength(p, font=f) for p in parts) <= x1 - x0:
                y = (y0 + y1 - tall) / 2
                for p in parts: d.text(((x0 + x1) / 2, y + size * .52), p, font=f, fill=fill, anchor="mm"); y += size * 1.08
                return
# ---- little pictures of what is in the pack, drawn in a 200 x 200 box
def pic(d, kind, x, y, s=1, c=None):
    def e(a, b, w, h, col, **k): d.ellipse([x + (a - w / 2) * s, y + (b - h / 2) * s, x + (a + w / 2) * s, y + (b + h / 2) * s], fill=col, **k)
    def r(a, b, w, h, col, q=8): d.rounded_rectangle([x + (a - w / 2) * s, y + (b - h / 2) * s, x + (a + w / 2) * s, y + (b + h / 2) * s], q * s, fill=col)
    def p(pts, col): d.polygon([(x + a * s, y + b * s) for a, b in pts], fill=col)
    def l(pts, col, w): d.line([(x + a * s, y + b * s) for a, b in pts], fill=col, width=max(1, int(w * s)), joint="curve")
    leaf = lambda a, b, k=1, col="#5f9a3a": p([(a, b), (a + 26 * k, b - 26 * k), (a + 62 * k, b - 22 * k), (a + 34 * k, b + 4 * k)], col)
    if kind == "milk": p([(-55, 80), (-55, -20), (-28, -80), (28, -80), (55, -20), (55, 80)], "#ffffff"); e(0, 40, 70, 70, "#a9cfe8"); e(-10, 30, 26, 20, "#ffffff")
    elif kind == "bowl": e(0, -5, 190, 70, "#fbf3dd"); [e(-62 + i * 21, -14 + (i * 13) % 22, 30, 24, ("#e0a53c", "#c9812a", "#efc05c")[i % 3]) for i in range(7)]; d.pieslice([x - 95 * s, y - 75 * s, x + 95 * s, y + 90 * s], 0, 180, fill="#4d7f9c")
    elif kind == "wheat":
        l([(0, 95), (0, -80)], "#b57f2c", 6)
        for i in range(5):
            for g in (-1, 1): p([(0, 30 - i * 26), (g * 40, 0 - i * 26), (g * 14, -8 - i * 26)], "#e2b04a")
    elif kind == "bread": r(0, 10, 170, 100, "#b9742e", 40); [l([(-45 + i * 42, -26), (-25 + i * 42, 34)], "#f0d49a", 12) for i in range(3)]
    elif kind == "beans": [(e(-60 + (i % 4) * 40, -30 + (i // 4) * 38, 44, 30, c or "#6b3d20"), l([(-74 + (i % 4) * 40, -30 + (i // 4) * 38), (-46 + (i % 4) * 40, -30 + (i // 4) * 38)], tone(c or "#6b3d20", .6), 4)) for i in range(12)]
    elif kind == "cup": e(0, 60, 180, 40, "#f1ebdf"); p([(-62, -30), (62, -30), (44, 55), (-44, 55)], "#ffffff"); e(0, -30, 124, 36, c or "#6b3d20"); [l([(a, -60), (a + 10, -80), (a, -98)], "#d8d2c6", 7) for a in (-22, 18)]
    elif kind == "leafy": [leaf(-10, 40 - i * 34, 1.2, ("#5f9a3a", "#86b84a", "#3f7a2e")[i % 3]) for i in range(3)]; [p([(10, 40 - i * 34), (-22, 10 - i * 34), (-68, 14 - i * 34), (-34, 46 - i * 34)], ("#86b84a", "#5f9a3a", "#6fa83a")[i % 3]) for i in range(3)]
    elif kind == "tomato": e(-30, 14, 120, 110, "#d23a22"); e(48, 28, 90, 84, "#e2502a"); leaf(-40, -34, 1, "#4f8a2f"); leaf(-34, -34, -.8, "#4f8a2f"); e(-52, -6, 24, 16, "#f08a6c")
    elif kind == "fruit": e(-36, 16, 110, 106, c or "#e8892a"); e(44, 26, 96, 92, tone(c or "#e8892a", 1.25)); leaf(-22, -34); e(-58, -4, 24, 16, "#ffffff")
    elif kind == "berry": [(e(a, b, 58, 60, c or "#c3222c"), e(a - 10, b - 12, 12, 10, "#ffffff")) for a, b in ((-48, 20), (8, 34), (52, 6), (-10, -22))]; leaf(-6, -46); leaf(-12, -46, -.8)
    elif kind == "choc": [r(-54 + (i % 3) * 54, -28 + (i // 3) * 54, 48, 48, ("#5a321c", "#6d3f24")[i % 2], 6) for i in range(6)]
    elif kind == "cookie": [(e(a, b, 100, 96, "#cf9246"), [e(a + 28 * math.cos(i * 2.4), b + 26 * math.sin(i * 2.4), 15, 13, "#54301a") for i in range(5)]) for a, b in ((-38, 0), (42, 22))]
    elif kind == "bubbles": [e(a, b, w, w, col) for a, b, w, col in ((-40, 30, 90, "#d8f0f6"), (36, 6, 110, "#bfe3ee"), (-20, -46, 60, "#e9f8fb"), (56, 66, 46, "#e9f8fb"))]; [e(a, b, w, w * .7, "#ffffff") for a, b, w in ((-56, 14, 20), (14, -20, 26))]
    elif kind == "drop": p([(0, -95), (56, 14), (-56, 14)], c or "#3b8fc4"); e(0, 32, 124, 124, c or "#3b8fc4"); e(-24, 40, 26, 40, "#d8f0f6")
    elif kind == "pasta": [l([(-90, -50 + i * 16), (-30, -58 + i * 16 + 12), (30, -46 + i * 16), (90, -56 + i * 16)], ("#efc35c", "#d9a53a")[i % 2], 10) for i in range(8)]
    elif kind == "rice": [d.line([(x + (a - 9) * s, y + (b + 6) * s), (x + (a + 9) * s, y + (b - 6) * s)], fill="#fffaf0", width=int(11 * s)) for i in range(34) for a, b in [(((i * 37) % 160) - 80, ((i * 53) % 120) - 60)]]
    elif kind == "fish": e(-10, 0, 150, 74, c or "#7fa3ad"); p([(56, 0), (100, -40), (100, 40)], tone(c or "#7fa3ad", .75)); e(-58, -8, 14, 14, "#1d2a30"); [d.arc([x + (-30 + i * 24) * s, y - 22 * s, x + (-6 + i * 24) * s, y + 22 * s], 100, 260, fill="#dfeaec", width=int(5 * s)) for i in range(3)]
    elif kind == "steak": e(0, 0, 180, 120, "#efd9c4"); e(-4, 0, 156, 98, "#b3322c"); l([(-50, -20), (-10, 10), (40, 0)], "#efd9c4", 9); e(46, 18, 26, 22, "#efd9c4")
    elif kind == "chick": e(0, 16, 120, 104, c or "#e8b13a"); e(-44, -40, 66, 64, c or "#e8b13a"); p([(-76, -44), (-104, -32), (-74, -24)], "#d8712a"); e(-52, -46, 11, 11, "#1d2a30")
    elif kind == "cheese": p([(-90, 10), (60, -50), (90, 10)], "#f6cf62"); r(0, 40, 180, 62, "#eeb53a", 4); [e(a, b, w, w * .8, "#c98d22") for a, b, w in ((-46, 38, 30), (10, 50, 22), (54, 30, 26))]
    elif kind == "jar": r(0, 16, 110, 120, c or "#d9912a", 22); r(0, -58, 96, 28, "#f1e6d0", 6); e(-26, 0, 14, 60, "#ffffff")
    elif kind == "chips": [(e(a, b, 78, 54, "#f0c451"), d.arc([x + (a - 34) * s, y + (b - 22) * s, x + (a + 26) * s, y + (b + 16) * s], 180, 330, fill="#fbe6a0", width=int(7 * s))) for a, b in ((-46, -22), (30, -30), (-10, 14), (52, 26), (-52, 40))]
    elif kind == "corn": [e(((i * 41) % 130) - 65, ((i * 29) % 110) - 58, 40, 36, ("#fff6dc", "#f7e3a4", "#ffffff")[i % 3]) for i in range(16)]
    elif kind == "nuts": [(p([(a, b - 34), (a + 24, b + 10), (a, b + 30), (a - 24, b + 10)], ("#b5753a", "#8f5527", "#cf9a5a")[i % 3])) for i, (a, b) in enumerate(((-60, 0), (-14, -18), (34, 4), (68, -14), (-32, 42), (22, 48)))]
    elif kind == "sweets": [(e(a, b, 50, 46, col), p([(a - 24, b), (a - 46, b - 16), (a - 46, b + 16)], col), p([(a + 24, b), (a + 46, b - 16), (a + 46, b + 16)], col)) for a, b, col in ((-40, -36, "#e2475c"), (42, -10, "#f0b52a"), (-36, 34, "#4fa35c"), (40, 58, "#7a5cc0"))]
    elif kind == "pizza": e(0, 0, 180, 176, "#c98a3c"); e(0, 0, 150, 146, "#f3c65a"); [e(48 * math.cos(i * 1.26), 46 * math.sin(i * 1.26), 34, 32, "#b5321e") for i in range(5)]; e(0, 0, 32, 30, "#b5321e")
    elif kind == "fries": [r(-44 + i * 18, -34 - (i * 17) % 26, 13, 92, "#f3c65a", 3) for i in range(6)]; p([(-62, -8), (62, -8), (46, 84), (-46, 84)], "#c8392c")
    elif kind == "ice": [e(a, b, 74, 72, col) for a, b, col in ((-34, -20, "#f3dfb0"), (34, -20, "#e79aac"), (0, -56, "#7a4a30"))]; p([(-72, 4), (72, 4), (52, 82), (-52, 82)], "#fff8ea")
    elif kind == "snow": [l([(-80 * math.cos(i * 1.047), -80 * math.sin(i * 1.047)), (80 * math.cos(i * 1.047), 80 * math.sin(i * 1.047))], "#ffffff", 13) for i in range(3)]; [e(58 * math.cos(i * 1.047), 58 * math.sin(i * 1.047), 24, 24, "#ffffff") for i in range(6)]
    elif kind == "peas": [e(((i * 47) % 150) - 75, ((i * 31) % 110) - 55, 34, 34, "#6fa83a") for i in range(11)]; [r(((i * 59) % 140) - 70, ((i * 43) % 100) - 50, 28, 26, "#ea7a1e", 5) for i in range(6)]; [r(((i * 71) % 140) - 70, ((i * 37) % 100) - 44, 24, 22, "#f3d24a", 7) for i in range(5)]
    elif kind == "roll": e(0, -46, 130, 46, "#ffffff"); r(0, 14, 130, 120, "#f7f7f2", 4); e(0, 74, 130, 46, "#e6e6df"); e(0, -46, 44, 16, "#b79a74")
    elif kind == "spark": [p([(a, b - q), (a + q * .22, b - q * .22), (a + q, b), (a + q * .22, b + q * .22), (a, b + q), (a - q * .22, b + q * .22), (a - q, b), (a - q * .22, b - q * .22)], "#ffffff") for a, b, q in ((-30, 14, 66), (44, -34, 44), (52, 50, 28))]
    elif kind == "plate": e(0, 0, 176, 172, "#ffffff"); e(0, 0, 120, 116, "#e6ebe8"); e(0, 0, 100, 96, "#f7f9f8")
    elif kind == "mint": leaf(-10, 26, 1.5, "#4fa37a"); p([(-6, 26), (-52, -16), (-98, -6), (-54, 34)], "#6fc09a"); e(0, 58, 40, 40, "#ffffff")
    elif kind == "heart": e(-32, -22, 74, 74, c or "#e2697c"); e(32, -22, 74, 74, c or "#e2697c"); p([(-66, -8), (66, -8), (0, 78)], c or "#e2697c")
    elif kind == "baby": e(0, 0, 150, 144, "#f8d9bd"); e(-28, -6, 14, 18, "#40302a"); e(28, -6, 14, 18, "#40302a"); d.arc([x - 28 * s, y + 6 * s, x + 28 * s, y + 46 * s], 20, 160, fill="#b5533f", width=int(8 * s)); d.arc([x - 20 * s, y - 100 * s, x + 24 * s, y - 56 * s], 60, 300, fill="#8a5a34", width=int(9 * s))
    elif kind == "paw": e(0, 34, 104, 84, c or "#5b3b26"); [e(a, b, 40, 52, c or "#5b3b26") for a, b in ((-62, -10), (-24, -50), (24, -50), (62, -10))]
    elif kind == "sun": [l([(56 * math.cos(i * .785), 56 * math.sin(i * .785)), (92 * math.cos(i * .785), 92 * math.sin(i * .785))], "#f6b52a", 14) for i in range(8)]; e(0, 0, 100, 100, "#f6c83a")
    elif kind == "cross": r(0, 0, 50, 150, "#d63b3b", 6); r(0, 0, 150, 50, "#d63b3b", 6)
    elif kind == "star": p([((88 if i % 2 == 0 else 36) * math.sin(i * .628), -(88 if i % 2 == 0 else 36) * math.cos(i * .628)) for i in range(10)], c or "#f6c83a")
    elif kind == "pencil": [p([(-60 + i * 32, 80), (-60 + i * 32, -40), (-47 + i * 32, -78), (-34 + i * 32, -40), (-34 + i * 32, 80)], col) for i, col in enumerate(("#e2475c", "#f0b52a", "#4fa35c", "#3b8fc4", "#7a5cc0"))]
    elif kind == "box": r(0, 18, 150, 100, "#bfe0e6", 14); r(0, -36, 166, 26, "#3b8fa4", 8)
    elif kind == "flame": p([(0, -90), (34, -30), (0, 6), (-30, -30)], "#f6a62a"); r(0, 52, 90, 92, "#fbf3df", 8); l([(0, 10), (0, -14)], "#40302a", 6)
    elif kind == "flower": [e(46 * math.cos(i * 1.047), 46 * math.sin(i * 1.047), 58, 58, c or "#e79aac") for i in range(6)]; e(0, 0, 50, 50, "#f6c83a")
PICTURE = {"bread": "bread", "milk": "milk", "juice": "fruit", "soap": "bubbles", "tea": "cup", "coffee": "beans", "cereal": "bowl", "chocolate": "choc", "flowers": "flower", "detergent": "bubbles", "biscuits": "cookie", "eggs": "chick", "chicken": "chick", "rice": "rice", "pasta": "pasta", "frozen_vegetables": "peas", "beef": "steak", "fish": "fish",
 "wholegrain_bread": "wheat", "bagels": "bread", "croissants": "bread", "rolls": "bread", "muffins": "berry", "tortillas": "wheat", "pitta": "bread", "yogurt": "bowl", "cheese": "cheese", "butter": "cheese", "cream": "milk", "mozzarella": "cheese", "oat_milk": "wheat", "hummus": "beans", "fresh_pasta": "pasta",
 "minced_beef": "steak", "lamb": "steak", "turkey": "chick", "salmon": "fish", "prawns": "fish", "chicken_sausages": "chick", "flour": "wheat", "sugar": "spark", "salt": "spark", "oats": "wheat", "lentils": "beans", "chickpeas": "beans", "beans": "beans", "tinned_tomatoes": "tomato", "tuna": "fish", "olive_oil": "leafy", "cooking_oil": "drop", "pasta_sauce": "tomato", "honey": "jar", "jam": "berry", "peanut_butter": "nuts", "spice_mix": "flame",
 "water": "drop", "sparkling_water": "drop", "cola": "star", "lemonade": "fruit", "orange_juice": "fruit", "smoothie": "berry", "hot_chocolate": "cup", "crisps": "chips", "popcorn": "corn", "nuts": "nuts", "dried_fruit": "fruit", "crackers": "cookie", "granola_bars": "wheat", "sweets": "sweets", "rice_cakes": "rice", "ice_cream": "ice", "frozen_pizza": "pizza", "frozen_fries": "fries", "frozen_berries": "berry", "fish_fingers": "fish", "frozen_dumplings": "snow", "frozen_meal": "bowl",
 "dish_soap": "bubbles", "surface_cleaner": "spark", "toilet_cleaner": "spark", "softener": "flower", "dishwasher_tabs": "plate", "toilet_paper": "roll", "paper_towels": "roll", "bin_bags": "spark", "sponges": "bubbles", "shampoo": "leafy", "conditioner": "flower", "body_wash": "bubbles", "toothpaste": "mint", "toothbrushes": "mint", "deodorant": "spark", "sanitary_pads": "flower", "tissues": "flower", "sunscreen": "sun", "bandages": "cross",
 "nappies": "baby", "baby_wipes": "baby", "baby_food": "fruit", "baby_cereal": "bowl", "baby_wash": "bubbles", "baby_bottle": "baby", "dog_food": "paw", "cat_food": "paw", "wet_pet_food": "paw", "pet_treats": "paw", "cat_litter": "paw", "pet_shampoo": "paw", "foil": "spark", "food_wrap": "box", "food_containers": "box", "baking_paper": "bread", "mugs": "cup", "plates": "plate", "notebook": "pencil", "pens": "pencil", "pencils": "pencil", "tape": "star", "greeting_card": "heart", "candle": "flame", "gift_wrap": "heart"}
BOLD = {"cola": "#c1272d", "crisps": "#d6452f", "detergent": "#2f6fb5", "cereal": "#e09a2a", "popcorn": "#c8392c", "coffee": "#4a2c1c", "chocolate": "#4b2a1c", "tea": "#3f6b46", "frozen_fries": "#2f6fa8", "ice_cream": "#4f8fb8", "frozen_pizza": "#2c6b45", "dog_food": "#a8452c", "cat_food": "#6a4c93", "washing": "#2f6fb5", "tinned_tomatoes": "#b5321e", "beans": "#2f8f9c", "chickpeas": "#c98a2a", "tuna": "#2c5f8c", "water": "#4aa0d0", "sparkling_water": "#2f8f7c", "lemonade": "#e8c42a", "orange_juice": "#ec8a1f", "juice": "#d9572a", "milk": "#3b7fc0", "nappies": "#3fa0a8", "surface_cleaner": "#2f9a6a", "dish_soap": "#3fa35c", "toilet_cleaner": "#2a5fae", "softener": "#8a6fc0", "rice": "#b5402c", "pasta": "#2f5f9c", "flour": "#c9a24a", "sweets": "#d8457c", "biscuits": "#b5642a", "fish_fingers": "#2c6fae", "frozen_vegetables": "#3f8f4c", "salmon": "#2f5f6b", "toothpaste": "#2f8fc0", "sunscreen": "#f0a52a", "wet_pet_food": "#7a4f9a", "bandages": "#e8b98a", "honey": "#d9912a", "peanut_butter": "#b5702a", "spice_mix": "#c1482a"}
def pack(p):
    c = BOLD.get(p["id"], p["color"]); c = c if light(c) < 190 else "#%02x%02x%02x" % tone(c, .8); i = Image.new("RGB", (S, S), rgb(c)); d = ImageDraw.Draw(i); v = sum(map(ord, p["id"])) % 5; dark, pale = tone(c, .55), tone(c, 6); name = p["name"].split(" · ")[0].upper(); brand = ("MARLOW & CO", "GARDEN LANE", "GOOD DAY", "WILLOW FARM", "EVERYDAY")[v]
    if v == 0: d.rectangle([0, 0, S, 96], fill=dark); d.ellipse([56, 210, 456, 610], fill=pale); art, tb, ink, by = (256, 380, 1.05), (26, 104, 486, 216), pale, 48
    elif v == 1: d.rectangle([0, 60, S, 292], fill=pale); d.rectangle([0, 292, S, 306], fill=dark); art, tb, ink, by = (256, 408, .86), (24, 74, 488, 280), dark, 30
    elif v == 2: d.polygon([(0, 210), (S, 130), (S, S), (0, S)], fill=pale); art, tb, ink, by = (256, 366, 1.1), (28, 62, 484, 172), pale, 34
    elif v == 3: d.rounded_rectangle([34, 34, 478, 478], 40, outline=pale, width=8); d.rectangle([0, 210, S, 330], fill=pale); art, tb, ink, by = (256, 130, .72), (24, 214, 488, 326), dark, 404
    else: d.ellipse([-90, -210, 602, 262], fill=pale); art, tb, ink, by = (256, 372, .95), (52, 60, 460, 214), dark, 36
    pic(d, PICTURE.get(p["id"], "star"), *art); words(d, name, tb, ink, most=104); words(d, brand, (90, by - 24, 422, by + 24), pale if v in (0, 2, 3) else dark, "serif", 38, 1)
    if v != 0: d.rounded_rectangle([396, 440, 494, 494], 10, fill="#ffffff"); [d.rectangle([404 + k * 7, 448, 404 + k * 7 + 2 + (k * 5) % 4, 486], fill="#1a1a1a") for k in range(12)]
    return i
def canvas(c): i = Image.new("RGB", (S, S), rgb(c)); return i, ImageDraw.Draw(i)
def spines(seed):   # a shelf's worth of book backs, eight to a cell
    i, d = canvas("#2a211b"); r = random.Random(seed); x = 0; tones = ["#7b2d2d", "#2f4a5f", "#d8c7a0", "#3f5f46", "#b5702a", "#5a3f63", "#1f2a33", "#a9b3ac", "#c14f3a", "#e6dcc4", "#2f7f78"]
    for k in range(8):
        w = 64; c = r.choice(tones); d.rectangle([x + 1, 0, x + w - 2, S], fill=rgb(c)); d.rectangle([x + 1, 0, x + 6, S], fill=tone(c, 1.4)); ink = "#f3e6c4" if light(c) < 130 else "#2a211b"
        [d.rectangle([x + 1, y, x + w - 2, y + 6], fill=ink) for y in (46, 466)]; t = Image.new("RGBA", (380, 54)); td = ImageDraw.Draw(t); words(td, r.choice(["THE LONG ROAD", "GARDENS", "RIVER HOUSE", "A SHORT HISTORY", "COOKING WELL", "NIGHT TRAIN", "MAPS", "THE BAKER", "SMALL TOWNS", "OCEAN"]), (4, 2, 376, 52), ink, "serif", 46, 1); t = t.rotate(-90, expand=True); i.paste(t, (x + 5, 66), t); x += w
    return i
def cover(k):
    a, b, title = [("#2f4a5f", "#e8b13a", "NIGHT TRAIN"), ("#c14f3a", "#f6e2bd", "THE BAKER"), ("#3f6b46", "#dfe6c4", "GARDENS"), ("#e6dcc4", "#a8452c", "RIVER HOUSE"), ("#7a5cc0", "#f3c6d6", "MOON CATS"), ("#2f8f9c", "#f6f1df", "OCEAN MAPS")][k]; i, d = canvas(a)
    pic(d, ("star", "bread", "leafy", "heart", "paw", "drop")[k], 256, 330, 1.25, b); words(d, title, (40, 40, 472, 200), b, "serif", 90, 2); d.rectangle([20, 20, 492, 492], outline=rgb(b), width=5); return i
def picture(k):
    r = random.Random(k)
    if k == 0:
        i, d = canvas("#e9c9a4"); d.ellipse([300, 90, 420, 210], fill="#f6efdc")
        for n, c in enumerate(("#c98d78", "#a86a5c", "#6f5560", "#45465a")): d.polygon([(0, S)] + [(x, 230 + n * 62 + 34 * math.sin(x / 70 + n * 2) + 16 * math.sin(x / 29 + n)) for x in range(0, S + 16, 16)] + [(S, S)], fill=c)
    elif k == 1:
        i, d = canvas("#bcd8df"); d.rectangle([0, 250, S, S], fill="#3f8296"); d.polygon([(0, S), (0, 420), (200, 380), (S, 460), (S, S)], fill="#ecd9ae"); [d.line([(r.randint(0, 440), y), (r.randint(60, 512), y)], fill="#8fc0c9", width=5) for y in range(270, 380, 16)]; d.polygon([(250, 110), (250, 290), (350, 290)], fill="#ffffff"); d.polygon([(240, 140), (240, 290), (180, 290)], fill="#e9685a"); d.polygon([(170, 300), (360, 300), (330, 336), (200, 336)], fill="#6b4630")
    elif k == 2:
        i, d = canvas("#f1e9da"); [d.line([(256, 480), (256 + 190 * math.cos(a), 480 - 380 * math.sin(a) + 60 * math.cos(a) ** 2)], fill="#5b7f5a", width=7) for a in (.7, 1.05, 1.4, 1.75, 2.1, 2.45)]
        for a in (.7, 1.05, 1.4, 1.75, 2.1, 2.45):
            for t in range(2, 9): x, y = 256 + 190 * math.cos(a) * t / 9, 480 - (380 * math.sin(a) - 60 * math.cos(a) ** 2) * t / 9; d.ellipse([x - 26, y - 11, x + 26, y + 11], fill=("#4f7a55", "#7fa37a", "#3b5f48")[t % 3])
    elif k == 3: i, d = canvas("#efe6d6"); [d.ellipse(b, fill=c) for b, c in (((60, 70, 330, 340), "#c86a4a"), ((210, 210, 460, 460), "#2f5f66"), ((90, 300, 260, 470), "#e2b04a"))]; d.line([(40, 440), (470, 90)], fill="#2a2a2a", width=8)
    elif k == 4:
        i, d = canvas("#26384d"); d.rectangle([0, 360, S, S], fill="#1b2836")
        for n in range(11): h = r.randint(90, 290); x = n * 47; d.rectangle([x, 400 - h, x + 42, 420], fill=("#3f5a74", "#55748c", "#2f475e")[n % 3]); [d.rectangle([x + 7 + 12 * a, 412 - h + 22 * b, x + 13 + 12 * a, 422 - h + 22 * b], fill="#f6d58a") for a in range(3) for b in range(h // 24) if r.random() < .55]
        d.ellipse([380, 40, 450, 110], fill="#f3e9c8")
    elif k == 5: i, d = canvas("#dfe4dc"); [d.rectangle(b, fill=c) for b, c in (((40, 40, 250, 300), "#d8a13a"), ((266, 40, 472, 170), "#33546b"), ((266, 186, 472, 472), "#b9563f"), ((40, 316, 250, 472), "#f4efe2"))]
    elif k == 6: i, d = canvas("#fff6e2"); pic(d, "sun", 400, 110, .9); d.rectangle([0, 390, S, S], fill="#86b84a"); d.rectangle([110, 250, 290, 410], fill="#e2695a"); d.polygon([(90, 250), (200, 150), (310, 250)], fill="#5a6f9c"); d.rectangle([180, 320, 225, 410], fill="#6b4630"); pic(d, "flower", 400, 380, .5)
    else: i, d = canvas("#f3efe6"); [d.arc([256 - q, 256 - q, 256 + q, 256 + q], 0, 360, fill=("#b59b63", "#7d8f86", "#d9c9a4")[(q // 26) % 3], width=12) for q in range(30, 230, 26)]
    return i
def screen(k):
    if k == 0:   # evening skyline film
        i, d = canvas("#1c3f66"); [d.rectangle([0, y, S, y + 8], fill=tuple(int(a + (b - a) * y / 400) for a, b in zip((24, 52, 104), (250, 150, 90)))) for y in range(0, 400, 8)]; d.ellipse([300, 240, 400, 340], fill="#ffe2a0")
        r = random.Random(3); [d.rectangle([n * 44, 400 - h, n * 44 + 40, 420], fill="#14233a") for n in range(12) for h in [r.randint(50, 200)]]; d.rectangle([0, 400, S, S], fill="#2f5f86"); [d.line([(230 + n * 9 - 60, 410 + n * 9), (430 - n * 5, 410 + n * 9)], fill="#ffcf8a", width=4) for n in range(10)]
    elif k == 1:   # phone
        i, d = canvas("#2a4f8f"); d.ellipse([-120, 200, 380, 700], fill="#5a8fd0"); d.ellipse([240, -60, 640, 340], fill="#e79aac"); words(d, "09:41", (90, 60, 422, 170), "#ffffff", most=110, lines=1); [d.rounded_rectangle([54 + (n % 4) * 106, 250 + (n // 4) * 112, 134 + (n % 4) * 106, 330 + (n // 4) * 112], 20, fill=("#4fc06a", "#f6b52a", "#e2475c", "#ffffff", "#3b8fc4", "#7a5cc0", "#20242a", "#f08a3c")[n]) for n in range(8)]
    elif k == 2:   # laptop desktop
        i, d = canvas("#23486e"); d.polygon([(0, 420), (170, 200), (300, 360), (400, 250), (S, 400), (S, S), (0, S)], fill="#3f7a8c"); d.rounded_rectangle([70, 60, 360, 300], 10, fill="#f7f9fb"); d.rectangle([70, 60, 360, 90], fill="#dfe6ec"); [d.rectangle([92, 112 + n * 24, 92 + (230 - (n * 37) % 90), 122 + n * 24], fill="#8fa3b5") for n in range(7)]; d.rounded_rectangle([300, 210, 470, 400], 10, fill="#ffffff"); [d.rectangle([322 + n * 34, 380 - h, 344 + n * 34, 382], fill=c) for n, (h, c) in enumerate(((60, "#3b8fc4"), (100, "#4fc06a"), (80, "#f6b52a"), (130, "#e2475c")))]; d.rectangle([0, 480, S, S], fill="#16283c")
    elif k == 3:   # till
        i, d = canvas("#f3f6f5"); d.rectangle([0, 0, S, 80], fill="#1f4a42"); words(d, "MARLOW TILL", (30, 10, 482, 70), "#ffffff", most=54, lines=1); [d.rounded_rectangle([24 + (n % 3) * 112, 104 + (n // 3) * 98, 122 + (n % 3) * 112, 188 + (n // 3) * 98], 12, fill=("#e8b13a", "#4fa3a0", "#e2695a", "#8fb85a", "#6f8fd0", "#d08fc0")[n % 6]) for n in range(12)]; d.rectangle([370, 104, 492, 380], fill="#ffffff"); [d.rectangle([382, 120 + n * 28, 470, 128 + n * 28], fill="#9aa8a4") for n in range(8)]; d.rounded_rectangle([370, 396, 492, 484], 12, fill="#2f9a5a"); words(d, "PAY", (376, 400, 486, 480), "#ffffff", most=60, lines=1)
    elif k == 4:   # appliance clock and buttons
        i, d = canvas("#1c2328"); d.rectangle([60, 40, 452, 170], fill="#0b1013"); words(d, "12:30", (70, 44, 442, 166), "#7ff0d0", most=120, lines=1); [d.rounded_rectangle([70 + (n % 3) * 130, 200 + (n // 3) * 76, 180 + (n % 3) * 130, 260 + (n // 3) * 76], 10, fill="#48545c") for n in range(12)]
    elif k == 5:   # treadmill
        i, d = canvas("#10181e"); d.line([(40, 300), (120, 220), (200, 260), (290, 140), (380, 190), (470, 90)], fill="#4fd08a", width=12); words(d, "5.2 KM", (40, 340, 472, 470), "#ffffff", most=110, lines=1)
    elif k == 6:   # game
        i, d = canvas("#5fb0e0"); d.rectangle([0, 400, S, S], fill="#6fa83a"); [d.rectangle([a, b, a + 60, b + 60], fill="#c98a3c", outline="#7a4a20", width=5) for a, b in ((120, 250), (180, 250), (340, 190), (0, 400), (60, 400), (300, 400))]; pic(d, "star", 210, 180, .4); d.ellipse([200, 330, 270, 400], fill="#e2475c"); words(d, "SCORE 1200", (250, 20, 500, 70), "#ffffff", most=40, lines=1)
    else: i, d = canvas("#142026"); words(d, "MENU", (40, 20, 472, 110), "#f3e6c4", "serif", 84, 1); [words(d, t, (40, 120 + n * 60, 472, 176 + n * 60), "#e9e4d6", "plain", 42, 1) for n, t in enumerate(("Espresso  2.80", "Flat white  3.60", "Croissant  3.20", "Soup & bread  6.50", "Cake slice  4.40", "Iced tea  3.10"))]
    return i
def goods(k):   # extra packs for chemists, toy shops, coffee shops and beauty counters
    rows = [("PAIN RELIEF", "#ffffff", "#c8392c", "cross"), ("VITAMIN C", "#f6b52a", "#ffffff", "fruit"), ("COLD & FLU", "#2f6fae", "#ffffff", "snow"), ("ALLERGY", "#4fa35c", "#ffffff", "flower"), ("FIRST AID", "#d63b3b", "#ffffff", "heart"), ("EYE DROPS", "#8fd0e0", "#1f4a63", "drop"), ("SKIN CREAM", "#f3d6dc", "#8a3f56", "flower"), ("MINERALS", "#e6ece6", "#2f6b5a", "leafy"),
            ("TEDDY & CO", "#f3c65a", "#6b3a1c", "paw"), ("SPACE SET", "#1f2f5f", "#f6c83a", "star"), ("RACE CARS", "#d8392c", "#ffffff", "sun"), ("TEA PARTY", "#f3b8c6", "#8a2f56", "cup"), ("ART BOX", "#3fa0a8", "#ffffff", "pencil"), ("PUZZLE 500", "#7a5cc0", "#ffffff", "flower"), ("HOUSE BLEND", "#6b4630", "#f3e6c4", "beans"), ("ETHIOPIA", "#b5563a", "#f6e2bd", "beans"), ("DECAF", "#4f7a6b", "#f3efe0", "beans"),
            ("ROSE CREAM", "#f0cfd2", "#7a3a4c", "flower"), ("HAIR SERUM", "#26384d", "#e8c98a", "drop"), ("TRAIL SHOES", "#e8702a", "#ffffff", "sun"), ("RESERVA", "#f3ead2", "#5a1f2a", "berry"), ("BIANCO", "#e6ecd8", "#4f6b3a", "leafy"), ("GAME WORLD", "#22428f", "#ffffff", "star"), ("ONE DAY SALE", "#c8392c", "#ffffff", "spark")]
    t, a, b, p = rows[k]; i, d = canvas(a); d.rectangle([0, 0, S, 40], fill=rgb(b)); d.rectangle([0, 472, S, S], fill=rgb(b)); words(d, t, (24, 56, 488, 210), b, most=100, lines=2); pic(d, p, 256, 340, 1); return i
def rug(k):
    a, b, c = (("#a8453a", "#e9d4a8", "#26384d"), ("#d9d3c4", "#8f9a92", "#5f7370"), ("#2f5359", "#d8c79a", "#8fb0a4"), ("#c9b08a", "#7a5a3c", "#efe3c8"))[k]; i, d = canvas(a)
    if k in (0, 2):
        d.rectangle([24, 24, 488, 488], outline=rgb(b), width=14); d.rectangle([56, 56, 456, 456], outline=rgb(c), width=18)
        for x in range(100, 440, 78):
            for y in range(100, 440, 78): d.polygon([(x, y - 32), (x + 32, y), (x, y + 32), (x - 32, y)], fill=b if (x + y) // 78 % 2 else c); d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=a)
    elif k == 1: [d.line([(x, 0), (x + 256, 256), (x, S)], fill=b if (x // 64) % 2 else c, width=12) for x in range(-512, 640, 64)]
    else: [d.rectangle([0, y, S, y + (22 if (y // 44) % 3 else 34)], fill=b if (y // 44) % 2 else c) for y in range(0, S, 44)]
    n = Image.effect_noise((S, S), 34).convert("RGB"); return Image.blend(i, n, .1)
def paper(k):   # magazine, newspaper, chalkboard, room-service card, notes, calendar
    if k == 0: i, d = canvas("#e8dccb"); d.ellipse([130, 170, 400, 520], fill="#c98d78"); d.ellipse([180, 130, 350, 330], fill="#e9b999"); words(d, "VOGLIA", (20, 14, 492, 130), "#a8262c", "serif", 130, 1)
    elif k == 1:
        i, d = canvas("#f1eee6"); words(d, "THE WILLOW POST", (20, 10, 492, 80), "#1d1d1d", "serif", 60, 1); d.rectangle([24, 96, 300, 300], fill="#8a8f90"); pic(d, "sun", 160, 200, .7); [d.rectangle([x, y, x + 140 - (y * 7) % 40, y + 6], fill="#6b6b6b") for x in (24, 184, 344) for y in range(320, 490, 16)]; [d.rectangle([324, y, 480, y + 6], fill="#6b6b6b") for y in range(100, 300, 16)]
    elif k == 2: i, d = canvas("#23302c"); d.rectangle([0, 0, S, S], outline=rgb("#8a5f3a"), width=22); words(d, "TODAY'S SPECIAL", (50, 40, 462, 180), "#f6efdc", "serif", 76, 2); words(d, "SOUP OF THE DAY", (60, 200, 452, 290), "#f3c65a", "plain", 50, 2); pic(d, "bowl", 256, 380, .9)
    elif k == 3: i, d = canvas("#f7f2e4"); words(d, "WELCOME", (40, 40, 472, 170), "#8a6a34", "serif", 84, 1); [d.rectangle([80, y, 432 - (y * 3) % 70, y + 8], fill="#b5aa92") for y in range(200, 440, 30)]
    elif k == 4: i, d = canvas("#ffffff"); d.rectangle([0, 0, S, 110], fill="#c8392c"); words(d, "DECEMBER", (30, 10, 482, 100), "#ffffff", most=80, lines=1); [words(d, str(n + 1), (20 + (n % 7) * 68, 130 + (n // 7) * 72, 80 + (n % 7) * 68, 190 + (n // 7) * 72), "#333333", "plain", 40, 1) for n in range(31)]
    else: i, d = canvas("#d9b98a"); d.rectangle([215, 0, 297, S], fill=rgb("#c9a470")); d.rounded_rectangle([40, 300, 230, 470], 8, fill="#ffffff"); words(d, "FRAGILE", (280, 330, 500, 440), "#a8452c", most=70, lines=1); [d.rectangle([60, y, 200, y + 9], fill="#666666") for y in (330, 356, 382, 420)]
    return i
cells, order = {}, []
def add(name, image): cells[name] = len(order); order.append(image)
for p in products: add("p:" + p["id"], pack(p))
for k in range(4): add(f"spines{k}", spines(k + 11))
for k in range(6): add(f"cover{k}", cover(k))
for k in range(8): add(f"art{k}", picture(k))
for k in range(8): add(f"screen{k}", screen(k))
for k in range(24): add(f"goods{k}", goods(k))
for k in range(4): add(f"rug{k}", rug(k))
for k in range(6): add(f"paper{k}", paper(k))
assert len(order) <= 256, len(order)
atlas = Image.new("RGB", (2048, 2048), "#ffffff")
for n, i in enumerate(order): atlas.paste(i.resize((N, N), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1, 60, 0)), (n % 16 * N, n // 16 * N))
atlas.save(ART / "Labels.png"); (WORK / "cells.json").write_text(json.dumps(cells)); print(len(order), "labels")
