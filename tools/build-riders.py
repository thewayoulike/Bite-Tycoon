"""People in cars: twelve of the game's own characters, seated, photographed from 16 sides and two heights.

Run: blender --background --factory-startup --python-exit-code 3 --python tools/build-riders.py
Writes Art/Textures/VehicleRiders.png. VehicleFinish.hlsl (Riders) stands these pictures on the seats.
Columns: the side seen, column 0 from the front, then turning by 22.5 degrees. Rows: seven drivers, five passengers; the lower twelve seen from higher up.
Alpha: 0 nothing, 0.72 the person, 1 the shirt (which the shader may dye).
"""
import bpy, math, sys
import numpy as np
from pathlib import Path
from mathutils import Matrix, Vector
ROOT = Path(__file__).resolve().parents[1]; CAST = ROOT / "public/models/unity-cast"; OUT = ROOT / "UnityComparison/Assets/Prototype/Art/Textures/VehicleRiders.png"
DRIVERS = ("noah", "sofia", "marcus", "lucia", "ravi", "grace", "leo"); PASSENGERS = ("julia", "ethan", "zara", "daniel", "mei")
SIDES, CELL, OVER, WIDE = 16, 128, 3, .84   # one cell shows WIDE metres
HEAD_AT = .24; PIVOT = .12                  # the head lies this far above the middle of the cell, the middle this far ahead of the head

def load(name, driver):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=str(CAST / f"{name}.glb"))
    rig = next(o for o in bpy.data.objects if o.type == "ARMATURE"); rig.animation_data_clear(); scene = bpy.context.scene
    for b in rig.pose.bones: b.matrix_basis = Matrix.Identity(4)
    up = lambda: bpy.context.view_layer.update(); up(); W = rig.matrix_world
    at = lambda n: W @ rig.pose.bones[n].head
    def turn(n, q):   # turn a bone and everything on it about its own joint, in world space
        b = rig.pose.bones[n]; h = at(n); m = Matrix.Translation(h) @ q.to_matrix().to_4x4() @ Matrix.Translation(-h); b.matrix = W.inverted() @ m @ W @ b.matrix; up()
    def aim(n, child, way): turn(n, (at(child) - at(n)).rotation_difference(Vector(way)))
    size = 1.7 / (max((o.matrix_world @ Vector(c)).z for o in bpy.data.objects if o.type == "MESH" for c in o.bound_box) or 1); F = Vector((0, -1, 0))
    aim("spine_01", "neck_01", (0, .16, 1))   # leaning back a little
    aim("neck_01", "head", (0, -.12, 1))
    for s, e in (("l", 1), ("r", -1)):
        side = 1 if at(f"upperarm_{s}").x > 0 else -1; aim(f"thigh_{s}", f"calf_{s}", (side * .12, -1, .12)); aim(f"calf_{s}", f"foot_{s}", (0, -.35, -1))
        head = at("head"); S = at(f"upperarm_{s}"); a = (at(f"lowerarm_{s}") - S).length; b = (at(f"hand_{s}") - at(f"lowerarm_{s}")).length
        H = Vector((side * .165, head.y - .40 / size, head.z - .30 / size)) if driver else Vector((side * .11, head.y - .34 / size, head.z - .52 / size))
        d = H - S; L = min(d.length, (a + b) * .985); d.normalize(); H = S + d * L; k = (a * a - b * b + L * L) / (2 * L); out = Vector((side * .55, .1, -1)); out = (out - d * out.dot(d)).normalized()
        elbow = S + d * k + out * math.sqrt(max(a * a - k * k, 0)); aim(f"upperarm_{s}", f"lowerarm_{s}", elbow - S); aim(f"lowerarm_{s}", f"hand_{s}", H - at(f"lowerarm_{s}"))
        way = Vector((-side * .25, -.45, .75)) if driver else Vector((-side * .3, -1, -.15)); aim(f"hand_{s}", f"middle_01_{s}", way)
        for f in ("index", "middle", "ring", "pinky"):
            for j, bend in ((1, .7), (2, 1.0), (3, .7)):
                n = f"{f}_0{j}_{s}"; axis = Vector((1, 0, 0)); from mathutils import Quaternion as Q; turn(n, Q(axis, bend * (1 if driver else .35)))
    head = at("head") * size; bodies = []
    deps = bpy.context.evaluated_depsgraph_get()
    for o in [o for o in bpy.data.objects if o.type == "MESH"]:
        if "shoes" in o.name.lower() or not o.data.polygons or not any(m.type == "ARMATURE" for m in o.modifiers): continue
        me = bpy.data.meshes.new_from_object(o.evaluated_get(deps)); me.transform(Matrix.Scale(size, 4) @ o.matrix_world); bodies.append((o.name, me))
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    return bodies, head + Vector((0, 0, .075))

def light(scene):
    ids = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items]; scene.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in ids else "BLENDER_EEVEE"
    scene.eevee.taa_render_samples = 24; scene.render.film_transparent = True; scene.view_settings.view_transform = "Standard"; scene.render.image_settings.color_mode = "RGBA"; scene.render.image_settings.color_depth = "8"
    w = scene.world or bpy.data.worlds.new("w"); scene.world = w; w.use_nodes = True; bg = w.node_tree.nodes["Background"].inputs; bg[0].default_value = (1, 1, 1, 1); bg[1].default_value = .55

def shoot(path, high):
    scene = bpy.context.scene; cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); scene.collection.objects.link(cam); scene.camera = cam; cam.data.type = "ORTHO"; cam.data.ortho_scale = SIDES * WIDE
    p = math.radians(38 if high else 10); mid = Vector(((SIDES - 1) * WIDE / 2, 0, 0)); cam.location = mid + Vector((0, -math.cos(p) * 6, math.sin(p) * 6)); cam.rotation_euler = (mid - cam.location).to_track_quat("-Z", "Y").to_euler()
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); sun.data.energy = 2.1; sun.data.use_shadow = False; sun.rotation_euler = (math.radians(38), math.radians(-24), 0); scene.collection.objects.link(sun)
    scene.render.resolution_x, scene.render.resolution_y = SIDES * CELL * OVER, CELL * OVER; scene.render.filepath = str(path); bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(str(path)); a = np.array(im.pixels[:], np.float32).reshape(CELL * OVER, SIDES * CELL * OVER, 4)[::-1]; bpy.data.images.remove(im)
    for o in (cam, sun): bpy.data.objects.remove(o)
    return a

def shrink(a): h, w = a.shape[0] // OVER, a.shape[1] // OVER; return a.reshape(h, OVER, w, OVER, -1).mean((1, 3))
def sheet(name, driver, tmp):
    bodies, head = load(name, driver); scene = bpy.context.scene; light(scene); rows = []; shirts = []
    for label, me in bodies:
        for m in me.materials:
            cloth = m and "shirt" in m.name.lower(); shirts.append(m.name) if cloth else None
            if m and cloth: m["cloth"] = 1
        for i in range(SIDES):   # the person turns in steps before the same camera
            o = bpy.data.objects.new(label, me); scene.collection.objects.link(o); o.matrix_world = Matrix.Translation((i * WIDE, 0, 0)) @ Matrix.Rotation(math.radians(i * 360 / SIDES), 4, "Z") @ Matrix.Translation((-head.x, -head.y + PIVOT, -head.z + HEAD_AT))
    looks = [shoot(tmp / "a.png", h) for h in (0, 1)]
    for m in bpy.data.materials:   # the same again with the shirt white and the rest black
        old = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None) if m.use_nodes else None
        if not old: continue
        for link in [l for l in m.node_tree.links if l.to_node == old and l.to_socket.name != "Alpha"]: m.node_tree.links.remove(link)
        v = 1 if m.get("cloth") else 0; old.inputs["Base Color"].default_value = (0, 0, 0, 1); old.inputs["Emission Color"].default_value = (v, v, v, 1); old.inputs["Emission Strength"].default_value = 1; old.inputs["Specular IOR Level"].default_value = 0
    out = []
    for h, look in enumerate(looks):
        mask = shoot(tmp / "b.png", h); a = look[..., 3:]; small = shrink(np.concatenate([look[..., :3] * a, a, (mask[..., :1] > .4) * a], 2)); cover = small[..., 3]; rgb = small[..., :3] / np.maximum(cover, 1e-4)[..., None]; cloth = small[..., 4] / np.maximum(cover, 1e-4)
        # Shirts keep only their folds; the shader gives the colour.
        grey = rgb @ np.array([.3, .59, .11], np.float32); worn = cloth > .5; mean = np.median(grey[worn & (cover > .9)]) if worn.any() else 1; rgb = np.where(cloth[..., None] > .01, rgb * (1 - cloth[..., None]) + np.clip(grey / mean * .62, .12, .95)[..., None] * cloth[..., None], rgb)
        rgb = np.where(cloth[..., None] < .5, rgb * np.array([1.05, 1, .90], np.float32), rgb)   # grey hair a touch warm: pure grey means shirt
        for _ in range(6):   # colour runs on past the edge, so no dark rim appears when it is made smaller
            full = np.pad(rgb * (cover > .02)[..., None], ((1, 1), (1, 1), (0, 0))); n = np.pad((cover > .02).astype(np.float32), 1); shifts = [(slice(1 + y, full.shape[0] - 1 + y), slice(1 + x, full.shape[1] - 1 + x)) for y in (-1, 0, 1) for x in (-1, 0, 1)]
            total = sum(full[s] for s in shifts); many = sum(n[s] for s in shifts); empty = (cover <= .02) & (many > 0); rgb[empty] = total[empty] / many[empty][:, None]; cover = np.where(empty, .021, cover)
        cover[cover <= .0211] = 0; out.append(np.concatenate([np.clip(rgb, 0, 1), (cover * (.72 + .28 * (cloth > .5)))[..., None]], 2))
    print(name, "shirts", sorted(set(shirts))); return out

tmp = Path(sys.argv[sys.argv.index("--") + 1]) if "--" in sys.argv else ROOT / "artifacts/cast-build"; tmp.mkdir(parents=True, exist_ok=True)
people = [(n, True) for n in DRIVERS] + [(n, False) for n in PASSENGERS]; low, high = zip(*(sheet(n, d, tmp) for n, d in people)); atlas = np.concatenate([*low, *high], 0)
im = bpy.data.images.new("riders", atlas.shape[1], atlas.shape[0], alpha=True); im.alpha_mode = "CHANNEL_PACKED"; im.pixels = atlas[::-1].ravel(); im.filepath_raw = str(OUT); im.file_format = "PNG"; im.save(); print("RIDERS_READY", atlas.shape)
