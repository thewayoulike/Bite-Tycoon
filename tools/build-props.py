"""Shared vehicles, airport equipment and outdoor furniture, each in three detail levels.

Run: blender --background --factory-startup --python-exit-code 3 --python tools/build-props.py
The shapes live in tools/props_kit.py.
"""
from pathlib import Path
works_ = (Path(__file__).resolve().parent / "build-factories.py").read_text(encoding="utf-8"); TRANSPORT = True
head_, tail_ = works_.split("\nmotors(); steel();")
exec(compile(head_.replace("__file__", repr(str(Path(__file__).resolve()))) + "\ndef check(" + tail_.split("\ndef check(")[1].split('\nif __name__ ==')[0], "build-factories.py", "exec"))
def far(k):
    """Seen from hundreds of metres one surface is enough beside the paint."""
    out = Kit(k.name)
    for mat, (v, f, c, u) in k.parts.items():
        V, F, C, U = out.parts.setdefault("tint" if mat == "tint" else "solid", ([], [], [], [])); n = len(V); V += v; F += [tuple(n + i for i in q) for q in f]; C += c; U += u
    return out
# Every vehicle carries its own soft shade in the corners. "-- cars boats" after the command builds only those.
import sys
VEHICLES = [n for n in PROPS if n in ("Motorboat", "FishingBoat", "Yacht", "Sailboat", "Rowboat", "CarSedan", "CarHatch", "CarVan", "CarSport", "CarCoupe", "CarLuxury", "CarSuv", "CarPickup", "CarTaxi", "CarClassic", "CarFifties", "BoxTruck", "Tipper", "Lorry", "Tanker", "FireEngine", "Bus", "BaggageTug", "BaggageTrolley", "Pushback", "BeltLoader", "AircraftStairs")]
VEHICLES += list(TWO_WHEELS)
wanted_ = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
for name in (VEHICLES if "vehicles" in wanted_ else list(TWO_WHEELS) if "bikes" in wanted_ else wanted_ or PROPS):
    clear(); objs = []
    for d in range(3):
        k = shape(name, d); k = far(k) if d == 2 else k; k.weighted = True; k.shaded = name in VEHICLES and d < 2; k.ground = -.25 if name in VEHICLES[:5] else 0
        for o in k.objects(): o.name = f"LOD{d}-{o.data.materials[0].name.split('.')[0]}"; objs.append(o)
    export("Prop" + name, objs); print(name, [sum(len(p.vertices) - 2 for o in objs if o.name.startswith(f"LOD{d}") for p in o.data.polygons) for d in range(3)])
def rideable(name, t, wheels=True):
    """A bicycle with its loose wheels and crank in place, for the picture."""
    k = bake(name, t, 0)
    if name in ("Bicycle", "Racer"): put(k, bake("BikeWheel", t, 0), 0, .345, -.53, 0); put(k, bake("BikeWheel", t, 0), 0, .345, .50, 0); put(k, bake("BikeCrank", t, 0), 0, .28, .07, 0)
    return k
if wanted_ == ["bikes"]:
    ground = Kit("g"); ground.poly([(-60, 0, -60), (60, 0, -60), (60, 0, 60), (-60, 0, 60)], "#8d8f8c", center=(0, -5, 0)); show = Kit("bikes"); show.weighted = True
    for i, (name, t) in enumerate((("Bicycle", "#2f6f5a"), ("Racer", "#c0392b"), ("Motorbike", "#8e1f1c"), ("Sportbike", "#1f5fb0"), ("Scooter", "#7fb8a8"))): put(show, rideable(name, t), i * 1.7, 0, 0, 1.15)
    for i, name in enumerate(("Helmet", "CycleHelmet")): put(show, bake(name, "#d9d6cc", 0), 1 + i * .5, .15, -2.2, .4)
    scene([show, ground], [(0, 0)] * 2, [("bikes-a.png", (.2, 1.3, -4.2), (1.0, .5, 0)), ("bikes-b.png", (4.4, 1.4, -4.4), (5.1, .5, 0)), ("bikes-c.png", (1.2, .7, -3.6), (1.2, .12, -2.2))], lens=34); print("PROPS_READY"); raise SystemExit
ground = Kit("g"); ground.poly([(-60, 0, -60), (60, 0, -60), (60, 0, 60), (-60, 0, 60)], "#8d8f8c", center=(0, -5, 0)); show = Kit("show"); show.weighted = True; tints = ("#c0392b", "#2f6f9a", "#e6e3da", "#3a7d4f", "#2f6fb0", RED, TEAL if "TEAL" in globals() else "#1f7f86", "#e3bd4a", "#2f6f8a", "#24507a", "#e6e3da", "#24507a", "#2f6f8a", WHITE, "#c0392b", "#2f6f9a", "#a3482f", "#2f5f8a")
NEW = ("CarClassic", "CarFifties", "CarSport", "CarCoupe", "CarLuxury", "CarSuv", "CarPickup", "CarTaxi", "BoxTruck", "Tipper")
PROPS_ = [n for n in PROPS if n not in VEHICLES[:5] and n not in NEW]
spots = ((-9, 0), (-6, 0), (-3, 0), (2, 1), (6, 1), (10, 1), (14.5, 1.4), (-9, 9), (-6, 9), (-2.4, 9.4), (1.4, 9), (5.4, 9), (8.6, 14), (11, 14), (13, 14), (15, 14), (17, 13), (22, 16))
for (x, z), name, t in zip(spots, PROPS_, tints): put(show, bake(name, t, 0), x, 0, z, .5)
scene([show, ground], [(0, 0)] * 2, [("props-cars.png", (-13, 3.4, -9), (-5, .7, 0)), ("props-lorries.png", (3, 4.5, -14), (8, 1.4, 1)), ("props-airport.png", (-9, 4, 1.5), (-3.6, .9, 9)), ("props-small.png", (7.5, 1.9, 10.6), (11.3, .5, 14)), ("props-close.png", (-13.2, 1.7, -3.6), (-8.6, .65, .2)), ("props-bus.png", (11.5, 3.2, -9), (14.6, 1.6, 1)), ("props-stairs.png", (9.5, 2.6, 14.5), (4, 1.4, 9)), ("props-back.png", (3, 6, 21), (-2, .6, 5)), ("props-all.png", (3, 17, -22), (3, 0, 4))], lens=38)
fleet = Kit("fleet"); fleet.weighted = True
for (x, z, turn), name, t in zip(((-9, -2, .4), (-3, 0, .5), (7, 5, .55), (18, 3, .5), (-13, -4, .4)), VEHICLES[:5], ("#2f6f9a", "#2f5f7a", "#f3f2ec", "#f3f2ec", "#e6dcc6")): put(fleet, bake(name, t, 0), x, 0, z, turn)
sea = Kit("sea"); sea.poly([(-90, 0, -90), (90, 0, -90), (90, 0, 90), (-90, 0, 90)], "#2f7f98", center=(0, -5, 0))
scene([fleet, sea], [(0, 0)] * 2, [("boats-all.png", (-10, 9, -26), (3, 2, 0)), ("boats-close.png", (-14, 3.4, -9), (-7, .8, -1))])
cars = Kit("cars"); cars.weighted = True
for i, (name, t) in enumerate((("CarSport", "#c4161c"), ("CarCoupe", "#8d979c"), ("CarLuxury", "#1d2226"), ("CarSuv", "#e6e3da"), ("CarPickup", "#2f5f8a"), ("CarTaxi", "#e8b01c"), ("BoxTruck", "#2f6f9a"), ("Tipper", "#d9862f"))): put(cars, bake(name, t, 0), i * 3.3, 0, 0, .5); put(cars, bake(name, t, 0), i * 3.3, 0, 14, 3.6)
scene([cars, ground], [(0, 0)] * 2, [("cars-new1.png", (2, 2.3, -9), (4.6, .6, 0)), ("cars-new2.png", (14, 3.2, -11), (18, 1.1, 0)), ("cars-new3.png", (2, 2.3, 5), (4.6, .6, 14)), ("cars-new4.png", (14, 3.2, 3), (18, 1.1, 14))], lens=34)
print("PROPS_READY")
