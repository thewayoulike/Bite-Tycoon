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
for name in PROPS:
    clear(); objs = []
    for d in range(3):
        k = shape(name, d); k = far(k) if d == 2 else k; k.weighted = True
        for o in k.objects(): o.name = f"LOD{d}-{o.data.materials[0].name.split('.')[0]}"; objs.append(o)
    export("Prop" + name, objs); print(name, [sum(len(p.vertices) - 2 for o in objs if o.name.startswith(f"LOD{d}") for p in o.data.polygons) for d in range(3)])
ground = Kit("g"); ground.poly([(-60, 0, -60), (60, 0, -60), (60, 0, 60), (-60, 0, 60)], "#8d8f8c", center=(0, -5, 0)); show = Kit("show"); show.weighted = True; tints = ("#c0392b", "#2f6f9a", "#e6e3da", "#3a7d4f", "#2f6fb0", RED, TEAL if "TEAL" in globals() else "#1f7f86", "#e3bd4a", "#2f6f8a", "#24507a", "#e6e3da", "#24507a", "#2f6f8a", WHITE, "#c0392b", "#2f6f9a", "#a3482f", "#2f5f8a")
spots = ((-9, 0), (-6, 0), (-3, 0), (2, 1), (6, 1), (10, 1), (14.5, 1.4), (-9, 9), (-6, 9), (-2.4, 9.4), (1.4, 9), (5.4, 9), (8.6, 14), (11, 14), (13, 14), (15, 14), (17, 13), (22, 16))
for (x, z), name, t in zip(spots, PROPS, tints): put(show, bake(name, t, 0), x, 0, z, .5)
scene([show, ground], [(0, 0)] * 2, [("props-cars.png", (-13, 3.4, -9), (-5, .7, 0)), ("props-lorries.png", (3, 4.5, -14), (8, 1.4, 1)), ("props-airport.png", (-9, 4, 1.5), (-3.6, .9, 9)), ("props-small.png", (7.5, 1.9, 10.6), (11.3, .5, 14)), ("props-close.png", (-13.2, 1.7, -3.6), (-8.6, .65, .2)), ("props-bus.png", (11.5, 3.2, -9), (14.6, 1.6, 1)), ("props-stairs.png", (9.5, 2.6, 14.5), (4, 1.4, 9)), ("props-back.png", (3, 6, 21), (-2, .6, 5)), ("props-all.png", (3, 17, -22), (3, 0, 4))], lens=38)
print("PROPS_READY")
