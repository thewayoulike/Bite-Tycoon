"""Street furniture, planting and seafront items, each in three detail levels. Shapes: tools/street_kit.py.

Run: blender --background --factory-startup --python-exit-code 3 --python tools/build-street.py [-- names... | -- look]
"""
from pathlib import Path
import sys
here = Path(__file__).resolve().parent; props = (here / "build-props.py").read_text(encoding="utf-8")
exec(compile(props.split("# Every vehicle carries")[0].replace("__file__", repr(str(here / "build-props.py"))), "build-props.py", "exec"))
exec(compile((here / "street_kit.py").read_text(encoding="utf-8"), "street_kit.py", "exec"))
wanted = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
if "look" not in wanted:
    for name in wanted or STREET:
        clear(); objs = []
        for d in range(3):
            k = shape(name, d); k = far(k) if d == 2 and name not in ("GardenHedge",) else k; k.weighted = True
            for o in k.objects(): o.name = f"LOD{d}-{o.data.materials[0].name.split('.')[0]}"; objs.append(o)
        export("Prop" + name, objs); print("STREET", name, [sum(len(p.vertices) - 2 for o in objs if o.name.startswith(f"LOD{d}") for p in o.data.polygons) for d in range(3)])
show = Kit("show"); show.weighted = True; ground = Kit("g"); ground.poly([(-60, 0, -60), (60, 0, -60), (60, 0, 60), (-60, 0, 60)], "#b3aea2", center=(0, -5, 0))
for name, x, z, turn in (("LitterBin", 0, 0, -1.2), ("LongBench", 1.9, 0, 1.57), ("TownLamp", 3.8, .3, 0), ("FlowerTub", -1.4, .2, 0), ("GardenHedge", 6, 0, 0), ("Mailbox", 8, 0, 3.14), ("WheelieBin", 8.9, 0, .3), ("DoorstepPot", 9.9, 0, 0), ("FlowerBed", 12.6, 0, 0), ("TreePit", 16, 0, 0), ("BusShelter", 20, 0, 0), ("TrafficSignal", 23.4, 0, 3.14), ("RoadLamp", 25, 0, 0), ("SeafrontLamp", 28, 0, 0), ("Lighthouse", 45, 16, 0), ("GantryCrane", 80, 0, 0)): put(show, bake(name, WHITE, 0), x, 0, z, turn)
for name, y in (("CraneTrolley", 11.6), ("CraneHook", 7)): put(show, bake(name, WHITE, 0), 78, y, 0)
scene([show, ground], [(0, 0)] * 2, [("street-a.png", (1.2, 1.7, -4.6), (1.1, .75, 0)), ("street-b.png", (8, 1.8, -4.6), (8.2, .6, 0)), ("street-c.png", (13.6, 2.2, -4.4), (14, .3, 0)), ("street-d.png", (20.5, 2, -6.5), (21, 1.7, 0)), ("street-e.png", (26, 2.4, -7), (26, 2.6, 0)), ("street-f.png", (30, 5, -12), (45, 9, 16)), ("street-g.png", (62, 12, -20), (80, 6.5, 0))])
print("STREET_READY")
