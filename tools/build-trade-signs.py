"""Rooftop symbols that show what each city business sells, readable from the air.

Run: blender --background --factory-startup --python-exit-code 3 --python tools/build-trade-signs.py
One GLB; each object is named solid-<trade>. Symbols stand on y = 0, about 2.7 m tall, and read from both sides.
"""
from pathlib import Path
source = (Path(__file__).resolve().parent / "build-city-look.py").read_text(encoding="utf-8")
exec(compile(source.split("clear()\nkits = [")[0], "build-city-look.py", "exec"))
report.clear()
WHITE, RED, BLUE, GREEN, GOLD, DARK, BROWN, PINK, GREY, TEAL, ORANGE, CREAM = "#fbf8ef", "#d2413a", "#2f78b8", "#3f9a55", "#e9b23c", "#2b3438", "#9a6338", "#ec8fb0", "#dfe7e9", "#2f9a94", "#ee8a35", "#f3dfb4"

PALE = "barber clinic hardware bookshop salon gym dentist bank garage cafe laundry sports tailor restaurant spa icecream".split()

class Icon(Kit):
    def shape(self, pts, color, t=.36):
        """Extrude a flat outline (convex, or star-shaped about its middle) by thickness t."""
        n = len(pts); cx, cy = sum(p[0] for p in pts) / n, sum(p[1] for p in pts) / n
        for i in range(n):
            a, b = pts[i], pts[(i + 1) % n]
            for z in (-t / 2, t / 2): self.poly([(cx, cy, z), (*a, z), (*b, z)], color, center=(cx, cy, 0))
            self.poly([(*a, -t / 2), (*b, -t / 2), (*b, t / 2), (*a, t / 2)], mul(rgb(color), .8), center=(cx, cy, 0))
    def disc(self, x, y, r, color, t=.36, ry=None, n=20): self.shape([(x + math.cos(i * math.tau / n) * r, y + math.sin(i * math.tau / n) * (ry or r)) for i in range(n)], color, t)
    def bar(self, x, y, w, h, color, t=.36, turn=0):
        c, s = math.cos(turn), math.sin(turn); self.shape([(x + a * w / 2 * c - b * h / 2 * s, y + a * w / 2 * s + b * h / 2 * c) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], color, t)
    def ring(self, x, y, r, width, color, t=.36, a0=0, a1=math.tau, n=20):
        for i in range(n):
            a, b = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n
            self.shape([(x + math.cos(q) * k, y + math.sin(q) * k) for q, k in ((a, r), (b, r), (b, r - width), (a, r - width))], color, t)

def draw(name):
    k = Icon(name); D, B, R, S = k.disc, k.bar, k.ring, k.shape; pi = math.pi
    # A roundel behind the symbol keeps it clear against roofs, trees and roads.
    pale = name in PALE; D(0, 1.4, 1.95, GOLD if pale else "#2b4a50", .1, None, 32); D(0, 1.4, 1.83, "#1f3f46" if pale else CREAM, .16, None, 32)
    if name == "barber":
        k.tube((0, .3, 0), .42, 2, WHITE, 16)
        for i in range(5):
            for j in range(16):
                a, b = j * math.tau / 16, (j + 1) * math.tau / 16; y = .35 + i * .36; P = lambda q, h: (math.cos(q) * .435, y + h + q * .05, math.sin(q) * .435)
                k.poly([P(a, 0), P(b, 0), P(b, .17), P(a, .17)], RED if i % 2 else BLUE, center=(0, y, 0))
        for y in (0, 2.3): k.tube((0, y, 0), .56, .3, GOLD, 16)
        k.tube((0, 2.6, 0), .3, .28, GOLD, 12, .08)
    elif name == "pharmacy": B(0, 1.35, 2.5, .85, GREEN); B(0, 1.35, .85, 2.5, GREEN, .37); B(0, 1.35, 1.9, .3, WHITE, .44); B(0, 1.35, .3, 1.9, WHITE, .45)
    elif name == "clinic": D(0, 1.35, 1.3, WHITE); B(0, 1.35, 1.7, .55, RED, .44); B(0, 1.35, .55, 1.7, RED, .45)
    elif name == "bakery":
        D(0, 1.25, 1.55, "#c9853f", .7, .85)
        for x in (-.8, -.25, .3, .85): B(x, 1.4, .16, .95, CREAM, .78, -.45)
    elif name == "florist":
        B(0, .75, .16, 1.5, GREEN); D(.42, .7, .42, GREEN, .25, .2)
        for i in range(6): D(math.cos(i * pi / 3) * .62, 1.85 + math.sin(i * pi / 3) * .62, .44, PINK, .3 + .02 * i)
        D(0, 1.85, .4, GOLD, .5)
    elif name == "laundry": B(0, 1.3, 2.1, 2.5, WHITE, .8); D(0, 1.1, .78, GREY, .9); D(0, 1.1, .58, BLUE, .98); B(0, 2.25, 1.8, .3, "#cfd6d8", .86); D(.65, 2.25, .12, RED, .94)
    elif name == "hardware": B(0, 1, .3, 2, BROWN); B(-.1, 2.2, 1.5, .55, GREY, .55); S([(.65, 2.47), (1.35, 1.95), (.65, 1.93)], GREY, .4)
    elif name == "bookshop":
        for e in (-1, 1): S([(0, .5), (e * 1.5, .8), (e * 1.5, 2.3), (0, 2)], WHITE, .34); S([(0, .32), (e * 1.62, .62), (e * 1.62, .82), (0, .52)], RED, .5)
        for e in (-1, 1):
            for j in range(4): B(e * .78, 1.05 + j * .3, 1, .09, GREY, .4, e * .2)
    elif name in ("petshop", "vet"):
        c = BROWN if name == "petshop" else TEAL; D(0, .85, .82, c, .45, .7)
        for x, y in ((-1, 1.65), (-.38, 2.15), (.38, 2.15), (1, 1.65)): D(x, y, .34, c, .45, .42)
        if name == "vet": B(0, .85, .85, .26, WHITE, .55); B(0, .85, .26, .85, WHITE, .56)
    elif name == "salon":
        for e in (-1, 1): R(e * .55, .55, .5, .16, PINK); B(e * -.12, 1.75, .24, 2, GREY, .3 + .02 * e, e * .28)
        D(0, 1.3, .12, GOLD, .44)
    elif name == "optician":
        for e in (-1, 1): R(e * .85, 1.3, .8, .2, DARK); D(e * .85, 1.3, .6, "#9fd0e0", .16); B(e * 1.75, 1.6, .3, .16, DARK, .5)
        R(0, 1.35, .22, .14, DARK, .36, 0, pi, 8)
    elif name == "electronics": B(0, 1.5, 2.9, 1.8, DARK); B(0, 1.5, 2.6, 1.5, "#4fb3e6", .42); B(0, .45, .3, .5, DARK); B(0, .15, 1.4, .2, DARK, .6); S([(-.3, 1.05), (-.3, 1.95), (.5, 1.5)], WHITE, .5)
    elif name == "clothing": S([(-.55, 0), (.55, 0), (.6, 2.3), (.3, 2.4), (0, 2.15), (-.3, 2.4), (-.6, 2.3)], BLUE); [B(e * .95, 1.85, .95, .6, BLUE, .34, -e * .5) for e in (-1, 1)]; B(0, .5, 1.12, .2, WHITE, .42)
    elif name == "gym":
        B(0, 1.3, 3, .2, GREY, .22)
        for e in (-1, 1): B(e * .95, 1.3, .34, 1.9, DARK, .7); B(e * 1.32, 1.3, .3, 1.35, RED, .6)
    elif name == "dentist":
        D(0, 1.75, 1, WHITE, .5, .75)
        for e in (-1, 1): S([(e * .95, 1.75), (e * .1, 1.5), (e * .25, .95), (e * .55, .1), (e * .8, .7)], WHITE, .48); D(e * .45, 2.15, .55, WHITE, .5, .42)
    elif name == "repair": B(0, 1.35, 1.4, 2.6, DARK); B(0, 1.45, 1.16, 2, "#4fb3e6", .42); D(0, .27, .12, WHITE, .44); B(0, 1.45, .28, 1.4, WHITE, .5, .75); R(.55, 2, .36, .17, WHITE, .5, 1.6, 6.2, 12)
    elif name == "estateagent": B(0, .85, 1.9, 1.6, CREAM); S([(-1.35, 1.55), (1.35, 1.55), (0, 2.7)], RED, .5); B(0, .55, .5, 1, BLUE, .44); B(.85, 2.2, .3, .8, BROWN, .3)
    elif name == "nursery": B(-.75, .55, 1.05, 1.05, RED, .7); B(.45, .55, 1.05, 1.05, BLUE, .7); B(-.15, 1.65, 1.05, 1.05, GOLD, .7); D(-.75, .55, .28, WHITE, .78); D(.45, .55, .28, WHITE, .78); D(-.15, 1.65, .28, WHITE, .78)
    elif name == "bank":
        B(0, .15, 2.9, .3, WHITE, .6); B(0, 1.85, 2.8, .25, WHITE, .55); S([(-1.5, 1.97), (1.5, 1.97), (0, 2.75)], GOLD, .55)
        for x in (-1.05, -.35, .35, 1.05): B(x, 1, .3, 1.5, WHITE, .4)
    elif name in ("garage", "driving"):
        c = RED if name == "garage" else BLUE; B(0, .8, 3, .75, c, .7); S([(-1, 1.15), (1.05, 1.15), (.65, 1.85), (-.65, 1.85)], c, .6); S([(-.75, 1.2), (.8, 1.2), (.52, 1.72), (-.52, 1.72)], "#bfe0ea", .68)
        for e in (-1, 1): D(e * .9, .42, .42, DARK, .84); D(e * .9, .42, .2, GREY, .9)
        if name == "driving": B(0, 2.35, .85, .7, WHITE, .3); B(-.14, 2.35, .13, .45, RED, .38); B(.03, 2.18, .4, .12, RED, .38)
        else: B(0, 2.3, 1.5, .22, GREY, .3, .35); R(.75, 2.6, .34, .16, GREY, .3, -1, 4.2, 12)
    elif name == "cafe": S([(-.95, 1.9), (.85, 1.9), (.65, .4), (-.75, .4)], WHITE, .6); R(.95, 1.25, .48, .17, WHITE, .3); B(-.05, .2, 2.3, .16, WHITE, .6); B(-.05, 1.82, 1.6, .16, BROWN, .66); [B(x, 2.4, .11, .6, GREY, .2, .2) for x in (-.5, -.05, .4)]
    elif name == "office": B(0, .95, 2.6, 1.7, BROWN, .6); B(0, 1.1, 2.62, .14, GOLD, .66); B(0, 1.05, .4, .4, GOLD, .7); R(0, 1.8, .62, .2, DARK, .36, 0, pi, 10)
    elif name == "toys":
        for e in (-1, 1): D(e * .72, 2.25, .38, BROWN); D(e * .72, 2.25, .2, CREAM, .44); D(e * .32, 1.75, .11, DARK, .72)
        D(0, 1.45, 1.05, BROWN, .5); D(0, 1.15, .46, CREAM, .6); D(0, 1.32, .15, DARK, .7); B(0, .3, 1.1, .35, RED, .5)
    elif name == "jeweller": R(0, .85, .85, .2, GOLD); S([(-.65, 2.2), (-.35, 2.6), (.35, 2.6), (.65, 2.2), (0, 1.55)], "#8fdcf0", .5); S([(-.28, 2.2), (0, 2.5), (.28, 2.2), (0, 1.65)], WHITE, .58)
    elif name == "furniture": B(0, .7, 2.6, .6, TEAL, .9); B(0, 1.45, 2.4, 1.1, TEAL, .4); [B(e * 1.4, .95, .45, 1.1, TEAL, .95) for e in (-1, 1)]; [B(e * 1.2, .2, .16, .4, BROWN, .5) for e in (-1, 1)]
    elif name == "music": [D(e * .75 - .1, .5, .45, DARK, .4, .34) for e in (-1, 1)]; [B(e * .75 + .22, 1.45, .18, 1.9, DARK) for e in (-1, 1)]; B(.22, 2.3, 1.68, .42, DARK, .37)
    elif name == "sports":
        D(0, 1.35, 1.3, WHITE, .5); S([(math.cos(pi / 2 + i * math.tau / 5) * .45, 1.35 + math.sin(pi / 2 + i * math.tau / 5) * .45) for i in range(5)], DARK, .58)
        for i in range(5): a = pi / 2 + i * math.tau / 5; D(math.cos(a) * 1.08, 1.35 + math.sin(a) * 1.08, .24, DARK, .56, None, 8); B(math.cos(a) * .68, 1.35 + math.sin(a) * .68, .5, .07, DARK, .54, a)
    elif name == "butcher": D(-.25, 1.55, 1.05, "#c4574c", .5, .85); D(-.25, 1.55, .72, PINK, .58, .55); B(.95, .75, 1.3, .3, CREAM, .34, -.7); D(1.35, .22, .24, CREAM); D(1.55, .45, .22, CREAM)
    elif name == "greengrocer": D(-.32, 1.05, .85, RED, .6, .95); D(.32, 1.05, .85, RED, .58, .95); B(.05, 2.15, .13, .6, BROWN, .2, -.2); D(.55, 2.3, .48, GREEN, .22, .22)
    elif name == "shoes": S([(-1.4, .35), (1.45, .35), (1.4, .8), (.4, 1.2), (-.35, 2), (-1.3, 2)], BROWN, .55); B(0, .2, 2.95, .3, WHITE, .62); [B(-.05 + j * .3, 1.62 - j * .26, .42, .09, WHITE, .62, .75) for j in range(3)]
    elif name == "tailor": B(0, .25, 1.6, .3, BROWN, .8); B(0, 2.35, 1.6, .3, BROWN, .8); B(0, 1.3, 1.15, 1.9, "#8d5fc0", .65); [B(0, .65 + j * .33, 1.2, .07, PINK, .7, .08) for j in range(5)]; B(1.25, 1.35, .1, 2.4, GREY, .12, -.25)
    elif name == "photo": B(0, 1.15, 2.7, 1.7, DARK, .5); B(-.5, 2.1, .9, .35, DARK, .45); D(.1, 1.12, .7, GREY, .62); D(.1, 1.12, .5, "#4fb3e6", .7); D(1.05, 1.72, .14, RED, .58)
    elif name == "gallery":
        D(0, 1.35, 1.4, BROWN, .3, 1.15); D(.65, .75, .27, CREAM, .36)
        for i, c in enumerate((RED, GOLD, GREEN, BLUE, PINK)): D(math.cos(.4 + i * .72) * .92, 1.4 + math.sin(.4 + i * .72) * .72, .23, c, .42)
    elif name == "spa": [D(math.cos(a) * .6, .65 + math.sin(a) * .8, .3, PINK, .3, .3) for a in ()]; [S([(0, .5), (math.cos(a) * 1 - math.sin(a) * .36, .5 + math.sin(a) * 1 + math.cos(a) * .36), (math.cos(a) * 1.95, .5 + math.sin(a) * 1.95), (math.cos(a) * 1 + math.sin(a) * .36, .5 + math.sin(a) * 1 - math.cos(a) * .36)], c, t) for a, c, t in ((.25, TEAL, .24), (pi - .25, TEAL, .24), (.85, PINK, .3), (pi - .85, PINK, .3), (pi / 2, WHITE, .4))]
    elif name == "icecream": S([(-.62, 1.3), (.62, 1.3), (0, 0)], "#d79a4e", .5); D(-.4, 1.65, .5, PINK, .6); D(.4, 1.65, .5, CREAM, .58); D(0, 2.15, .5, "#8a5a3c", .62); D(0, 2.68, .14, RED, .4)
    elif name == "restaurant":
        B(-.6, .8, .22, 1.6, GREY); B(-.6, 1.65, .8, .2, GREY); [B(-.6 + x, 2.15, .14, .9, GREY) for x in (-.33, 0, .33)]; B(.65, .6, .22, 1.2, GREY); S([(.5, 1.15), (.85, 1.15), (1, 1.9), (.8, 2.65), (.5, 2.65)], GREY, .3)
    else:   # shop: a full basket
        S([(-1.35, 1.35), (1.35, 1.35), (1, .15), (-1, .15)], RED, .8); R(0, 1.3, 1.05, .15, DARK, .24, 0, pi, 14); D(-.55, 1.6, .35, GREEN, .5); D(.05, 1.65, .36, ORANGE, .5); B(.65, 1.7, .32, .85, "#d9a45a", .5, -.25); [B(x, .75, .1, .95, WHITE, .86) for x in (-.75, -.25, .25, .75)]
    return k

NAMES = "barber pharmacy bakery florist laundry hardware bookshop petshop salon optician electronics clothing gym dentist repair estateagent bank garage cafe office toys jeweller furniture music sports clinic vet butcher greengrocer shoes tailor photo gallery spa icecream nursery driving restaurant shop".split()
clear(); objs = [o for n in NAMES for o in draw(n).objects("-" + n)]
export("TradeSymbols", objs); print("TRADE_SYMBOLS_READY", len(NAMES), json.dumps(report))
sc = bpy.context.scene; engines = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items]
sc.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in engines else engines[0]; sc.view_settings.view_transform = "Standard"
sc.world = bpy.data.worlds.new("w"); sc.world.use_nodes = True; sc.world.node_tree.nodes["Background"].inputs[0].default_value = (.35, .45, .5, 1)
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); sun.data.energy = 2.5; sun.rotation_euler = (.9, .2, .4); sc.collection.objects.link(sun)
for i, o in enumerate(objs): o.location = ((i % 10 - 4.5) * 4.2, 0, -(i // 10) * 3.7)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = "ORTHO"; cam.data.ortho_scale = 43
cam.location = (0, -40, -4); cam.rotation_euler = (math.pi / 2, 0, 0); sc.render.resolution_x, sc.render.resolution_y = 1500, 540
sc.render.filepath = str(PREVIEW / "trade-symbols.png"); bpy.ops.render.render(write_still=True)
