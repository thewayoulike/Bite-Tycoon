"""Realistic interior items for every business: furniture, food, packaging, electronics and shop stock.
First: npx tsx tools/export-retail-products.ts && python tools/interiors/labels.py
Then:  blender --background --factory-startup --python-exit-code 3 --python tools/build-interior-items.py"""
import bpy, sys, json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "tools/interiors")); sys.dont_write_bytecode = True
from furniture import *
ART = ROOT / "UnityComparison/Assets/Prototype/Art/Interiors"; PREVIEW = ROOT / "artifacts/interiors"
bpy.ops.wm.read_factory_settings(use_empty=True)
items = {}
failed = []
def make(name, build):
    k = Item(name, len(name))
    try: build(k); items[name] = k
    except Exception: import traceback; failed.append(name + ": " + " | ".join(traceback.format_exc().splitlines()[-6:]))
for p in PRODUCTS:
    if p["category"] not in ("Electronics", "Appliances"): make("product_" + p["id"], lambda k, p=p: k.__dict__.update(product(p).__dict__))
FACINGS = {}
def facing(p):
    """One shelf facing: a neat row of the same product, sized for a 41 cm wide, 43 cm high shelf space."""
    one = items["product_" + p["id"]]; vs = [v for q in one.parts.values() for v in q[0]]; lo, hi = [min(v[i] for v in vs) for i in range(3)], [max(v[i] for v in vs) for i in range(3)]; w, h, d = (hi[i] - lo[i] for i in range(3)); tris = sum(len(f) - 2 for q in one.parts.values() for f in q[1])
    s = min(.34 / h, .36 / w, .27 / d, 1.35); n = max(1, min(4, int(.385 / (w * s + .012)))); up = 2 if h * s * 2 < .345 and p["form"] in ("can", "box", "tray", "jar", "tub", "carton") else 1
    while n * up * tris > 2600 and up > 1: up -= 1
    while n * up * tris > 2600 and n > 1: n -= 1
    def build(k):
        for j in range(up):
            for i in range(n):
                with k.at((i - (n - 1) / 2) * (w * s + .012) - (lo[0] + hi[0]) / 2 * s, j * h * s - lo[1] * s, -(lo[2] + hi[2]) / 2 * s, s=s): merge(k, one)
    return build
for p in PRODUCTS:
    if p["category"] not in ("Electronics", "Appliances", "Produce"): make("facing_" + p["id"], facing(p))
DISHES = {"burger": burger, "burger_chicken": lambda k: burger(k, "#c78a3c", False), "pizza": pizza, "pizza_meat": lambda k: pizza(k, 1), "sushi": sushi, "sushi_avocado": lambda k: sushi(k, "#8fb84a"), "fries": fries, "sandwich": sandwich, "sandwich_green": lambda k: sandwich(k, "#a8c05a"), "hotdog": hotdog, "pie": pie, "pancakes": pancakes, "steak": lambda k: mains(k, "steak"), "fish": lambda k: mains(k, "fish"), "chicken": lambda k: mains(k, "chicken"), "salad": salad,
          "soup": lambda k: soup(k, "#cf5a24"), "soup_cream": lambda k: soup(k, "#e6c98a"), "soup_green": lambda k: soup(k, "#7f9a45"), "pasta": lambda k: pasta(k, "#b5321e"), "pasta_cream": lambda k: pasta(k, "#f0dfb8", True), "bowl": ricebowl, "bowl_curry": lambda k: ricebowl(k, "#c9762a"), "bowl_noodle": lambda k: ricebowl(k, "#8a4a26", False), "dessert": dessert, "dessert_chocolate": lambda k: dessert(k, ("#6b3d24", "#8a5232", "#f6e4b8")),
          "coffee": lambda k: cup(k), "coffee_milk": lambda k: cup(k, "#a5713f", "#f3e2c4"), "tea": lambda k: cup(k, "#a8561c"), "chocolate": lambda k: cup(k, "#4b2412", "#f6ead2"), "drink_cola": glass, "drink_orange": lambda k: glass(k, "#f09a24", "#ee8a1c"), "drink_lemon": lambda k: glass(k, "#f3e08a"), "drink_berry": lambda k: glass(k, "#d0506e", "#e2475c"),
          "croissant": lambda k: (plate(k, .11), at_h(k, .012, lambda: croissant(k, s=1.35))), "croissant_chocolate": lambda k: (plate(k, .11), at_h(k, .012, lambda: croissant(k, s=1.35)), k.lathe(.055, -.05, [(.018, .012), (.024, .035), (.022, .035), (.0005, .031)], "#3b1f14", "gloss", 14)), "cake": lambda k: (plate(k, .11), at_h(k, .012, lambda: slice_(k, body="#f0dfb8", ice="#f6e3e6", ry=25))), "cake_chocolate": lambda k: (plate(k, .11), at_h(k, .012, lambda: slice_(k, ry=25))), "plate": lambda k: mains(k, "chicken")}
def at_h(k, y, f):
    with k.at(0, y, 0): f()
for n, f in DISHES.items(): make("dish_" + n, f)
for n, f in {"tv": tv, "console": console, "smartphone": phones, "tablet": tablets, "laptop": laptop, "headphones": headphones, "washing_machine": washer, "fridge_appliance": fridge, "microwave": microwave, "kettle": kettle, "toaster": toaster, "vacuum": vacuum}.items(): make("tech_" + n, f)
F = {"sofa": sofa, "sofa_two": lambda k: sofa(k, 1.65, 2), "armchair": armchair, "chair": sidechair, "chair_wood": woodchair, "chair_office": officechair, "stool": stool, "chair_barber": barberchair, "table": table, "table_square": lambda k: table(k, .8, .8), "desk": desk, "coffeetable": coffeetable, "coffeetable_stone": lambda k: coffeetable(k, top=STONE, surf="gloss"), "coffeetable_dressing": coffeedressing,
     "nightstand": nightstand, "lamp": lamp, "floorlamp": floorlamp, "wardrobe": wardrobe, "dresser": dresser, "tvunit": tvunit, "bookcase": bookcase, "bed_single": lambda k: bed(k, 1.12), "bed_double": lambda k: bed(k, 1.65), "bed_king": lambda k: bed(k, 1.95, True), "rug0": lambda k: rugk(k, 0), "rug1": lambda k: rugk(k, 1), "rug2": lambda k: rugk(k, 2), "rug3": lambda k: rugk(k, 3),
     "plant_fiddle": fiddle, "plant_monstera": monstera, "plant_snake": snakeplant, "flowers": lobbyflowers, "shrubs": shrubbox, "vanity": vanity, "toilet": toilet, "shower": shower, "towelrail": towelrail, "bathmat": bathmat, "kitchen": kitchen, "pot": pot, "pan": pan, "tablesetting": tablesetting, "condiments": condiments, "candle": candlelight, "menu": menucard, "espresso": espresso, "grinder": grinder,
     "cakecase": cakecase, "breadrack": breadrack, "icecream": icecreamcase, "range": range_, "pantry": pantryshelf, "lantern": lantern, "pendant": pendant, "wine_red": wine, "wine_white": lambda k: wine(k, 21, "#a8b06a"), "wineglass": wineglass, "coffeebag0": lambda k: coffee_bag(k, CELL["goods14"], "#6b4630"), "coffeebag1": lambda k: coffee_bag(k, CELL["goods15"], "#b5563a"), "coffeebag2": lambda k: coffee_bag(k, CELL["goods16"], "#4f7a6b"),
     "reception": reception, "keyrack": keyrack, "suitcase": suitcase, "trolley": trolley, "mailboxes": mailboxes, "lockers": lockers, "parcel": parcel, "console": console_, "coffeestation": coffeestation, "minibar": minibar, "till": till, "checkout": checkout, "paperbag": paperbag, "clothesrail": clothesrail, "shirt": shirtdisplay, "foldtable": foldtable, "mannequin": mannequin, "mannequin_dress": lambda k: mannequin(k, "#a8452c", dress=True), "mannequin_sport": lambda k: mannequin(k, "#2f8f7a", "#22272a"),
     "shoewall": shoewall, "ballrack": ballrack, "dumbbells": dumbbellrack, "racket": racket, "football": lambda k: ball_(k, "football"), "basketball": lambda k: ball_(k, "basketball"), "bear": bear, "truck": truck, "blocks": blocks, "ringstack": ringstack, "duck": duck, "bookshop": bookshop, "bookstack": bookstack, "pharmacyshelf": pharmacyshelf, "toyshelf": toyshelf, "beautyshelf": beautyshelf, "groceryshelf": groceryshelf, "crates": crates, "florist": florist, "bouquet": lambda k: bouquet(k, ("#c8262f", "#e79aac", "#f6e2ea")),
     "salonstation": salonstation, "barberpole": barberpole, "cosmetics": cosmetics, "trolley_shop": cart, "basket": basket, "treadmill": treadmill, "bike": bike, "yogamats": yogamats, "buffet": buffet, "bench": bench, "pretzels": pretzelstand, "gifts": giftstand, "coats": coatrail, "vase": vase, "cactus": cactus, "indoortree": indoortree, "fruitbowl": fruitbowl, "cakedisplay": cakedisplay, "breadboard": lambda k: (k.box(0, .012, 0, .42, .022, .28, OAK, "timber", .006), at_h(k, .023, lambda: boule(k)))}
for n in range(8): F[f"art{n}"] = lambda k, n=n: art(k, n)
for n, f in F.items(): make(n, f)
if failed: print("\n".join(failed)); raise SystemExit(f"{len(failed)} items failed")
only = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
objs, sizes = [], {}
for name, k in items.items():
    made = k.objects(); objs += made; vs = [v for q in k.parts.values() for v in q[0]]; lo, hi = [min(v[i] for v in vs) for i in range(3)], [max(v[i] for v in vs) for i in range(3)]
    sizes[name] = {"min": [round(v, 3) for v in lo], "max": [round(v, 3) for v in hi], "tris": sum(len(f) - 2 for q in k.parts.values() for f in q[1])}
for o in bpy.data.objects: o.select_set(True)
bpy.context.view_layer.objects.active = objs[0]
bpy.ops.export_scene.gltf(filepath=str(ART / "InteriorItems.glb"), export_format="GLB", use_selection=True, export_yup=True, export_animations=False, export_vertex_color="ACTIVE", export_all_vertex_colors=False)
(PREVIEW / "sizes.json").write_text(json.dumps(sizes, indent=0)); print("ITEMS", len(items), "triangles", sum(s["tris"] for s in sizes.values()))
print("heaviest", sorted(((s["tris"], n) for n, s in sizes.items()), reverse=True)[:14])
# ---------------------------------------------------------------- contact sheets
img = bpy.data.images.load(str(ART / "Labels.png")); wood = bpy.data.images.load(str(ROOT / "UnityComparison/Assets/Prototype/Art/Textures/wood_floor_Diffuse.jpg"))
for m in list(bpy.data.materials):
    m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; b = n["Principled BSDF"]; c = n.new("ShaderNodeVertexColor"); c.layer_name = "Color"; x = n.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; t = n.new("ShaderNodeTexImage"); uv = n.new("ShaderNodeUVMap"); l.new(uv.outputs[0], t.inputs[0]); l.new(c.outputs[0], x.inputs[6]); l.new(t.outputs[0], x.inputs[7]); l.new(x.outputs[2], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = .55
    if m.name == "item":
        t.image = img; s = n.new("ShaderNodeSeparateXYZ"); f = n.new("ShaderNodeMath"); f.operation = "FLOOR"; l.new(uv.outputs[0], s.inputs[0]); l.new(s.outputs[0], f.inputs[0])
        def when(code):
            q = n.new("ShaderNodeMath"); q.operation = "COMPARE"; q.inputs[1].default_value = code; q.inputs[2].default_value = .1; l.new(f.outputs[0], q.inputs[0]); return q.outputs[0]
        l.new(when(3), x.inputs[0]); l.new(when(2), b.inputs["Metallic"]); r = n.new("ShaderNodeMath"); r.operation = "MULTIPLY_ADD"; r.inputs[1].default_value = -.4; r.inputs[2].default_value = .65; a = n.new("ShaderNodeMath"); l.new(when(1), a.inputs[0]); l.new(when(2), a.inputs[1]); l.new(a.outputs[0], r.inputs[0]); l.new(r.outputs[0], b.inputs["Roughness"]); l.new(c.outputs[0], b.inputs["Emission Color"]); e = n.new("ShaderNodeMath"); e.operation = "MULTIPLY"; e.inputs[1].default_value = 1.5; l.new(when(5), e.inputs[0]); l.new(e.outputs[0], b.inputs["Emission Strength"])
    elif m.name == "timber": t.image = wood; x.inputs[0].default_value = .7
    elif m.name == "tint": l.new(c.outputs[0], b.inputs["Base Color"]); x.inputs[0].default_value = 1; g = n.new("ShaderNodeMix"); g.data_type = "RGBA"; g.blend_type = "MULTIPLY"; g.inputs[0].default_value = 1; g.inputs[7].default_value = (.24, .38, .4, 1); l.new(c.outputs[0], g.inputs[6]); l.new(g.outputs[2], b.inputs["Base Color"])
    else: m.blend_method = "BLEND"; b.inputs["Alpha"].default_value = .18
sc = bpy.context.scene; sc.render.engine = "BLENDER_EEVEE_NEXT"; sc.eevee.taa_render_samples = 16; sc.eevee.use_shadows = True; w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.85, .9, 1, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .55; sc.view_settings.view_transform = "Standard"
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); sun.data.energy = 3; sun.rotation_euler = (.7, -.35, -.35); bpy.context.collection.objects.link(sun)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); bpy.context.collection.objects.link(cam); sc.camera = cam; cam.data.type = "ORTHO"; sc.render.resolution_x, sc.render.resolution_y = 1800, 1200
floor = bpy.data.meshes.new("floor"); floor.from_pydata([(-200, -200, 0), (200, -200, 0), (200, 200, 0), (-200, 200, 0)], [], [(0, 1, 2, 3)]); fm = bpy.data.materials.new("floor"); fm.use_nodes = True; fm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.42, .4, .37, 1); floor.materials.append(fm); bpy.context.collection.objects.link(bpy.data.objects.new("floor", floor))
def sheet(file, names, cols, norm=None):
    chosen = {n: i for i, n in enumerate(names)}
    for o in objs: o.hide_render = o.name.split("-", 1)[1].split(".")[0] not in chosen
    rows = -(-len(names) // cols)
    for o in objs:
        n = o.name.split("-", 1)[1].split(".")[0]
        if n in chosen: s = sizes[n]; q = [s["max"][i] - s["min"][i] for i in range(3)]; k = 1 / max(q[0], q[2] * .8, q[1] * .85) * .84; i = chosen[n]; cx, cz = (s["max"][0] + s["min"][0]) / 2, (s["max"][2] + s["min"][2]) / 2; o.scale = (k, k, k); o.rotation_euler = (0, 0, math.pi); o.location = ((i % cols - (cols - 1) / 2) * 1.12 + cx * k, ((rows - 1) / 2 - i // cols) * 1.6 - cz * k, -s["min"][1] * k)
    cam.data.ortho_scale = max(cols * 1.14, rows * 1.55 * .76 * 1.5); cam.rotation_euler = (math.radians(50), 0, 0); d = 40; cam.location = (0, -d * math.sin(math.radians(50)), d * math.cos(math.radians(50)) + .3); sc.render.filepath = str(PREVIEW / f"sheet-{file}.png"); bpy.ops.render.render(write_still=True)
names = list(items); prods = [n for n in names if n.startswith("product_")]; dish = [n for n in names if n.startswith("dish_")]; tech = [n for n in names if n.startswith("tech_")]; face = [n for n in names if n.startswith("facing_")]; furn = [n for n in names if n not in prods + dish + tech + face]
sheets = {"products1": (prods[:72], 12), "products2": (prods[72:], 12), "facings": (face, 14), "dishes": (dish, 8), "tech": (tech, 5), "furniture1": (furn[:35], 7), "furniture2": (furn[35:70], 7), "furniture3": (furn[70:105], 7), "furniture4": (furn[105:], 7)}
for file, (n, c) in sheets.items():
    if not only or file in only: sheet(file, n, c)
(PREVIEW / "sheets.json").write_text(json.dumps({f: n for f, (n, _) in sheets.items()}))
