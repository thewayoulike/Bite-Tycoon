"""The 3D pictures on the game's buttons, drawn from simple shapes.

Run: blender --background --factory-startup --python-exit-code 3 --python tools/build-icons.py
Writes public/ui/<screen>.webp.
"""
import bpy,math
from pathlib import Path
from mathutils import Vector
OUT=Path(__file__).resolve().parents[1]/"public/ui"
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
mats={}
def M(c,metal=0,rough=.32,glow=0,alpha=1):
    k=(c,metal,rough,glow,alpha)
    if k in mats:return mats[k]
    m=bpy.data.materials.new("m");m.use_nodes=True;p=m.node_tree.nodes["Principled BSDF"].inputs
    rgb=tuple((int(c[i:i+2],16)/255)**2.2 for i in(0,2,4))+(1,);p["Base Color"].default_value=rgb;p["Metallic"].default_value=metal;p["Roughness"].default_value=rough;p["Coat Weight"].default_value=.5
    if glow:p["Emission Color"].default_value=rgb;p["Emission Strength"].default_value=glow
    mats[k]=m;return m
def fin(o,m,b):
    o.data.materials.append(m)
    if b:
        x=o.modifiers.new("b","BEVEL");x.width=b;x.segments=4;x.limit_method="ANGLE"
    for p in o.data.polygons:p.use_smooth=True
    x=o.modifiers.new("n","WEIGHTED_NORMAL") if b else None
    return o
def box(x,y,z,a,b,c,m,bev=.05,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,z),rotation=rot);o=bpy.context.object;o.scale=(a,b,c);bpy.ops.object.transform_apply(location=False,rotation=False);return fin(o,m,bev)
def cyl(x,y,z,r,h,m,bev=.03,rot=(0,0,0),r2=None,v=48):
    bpy.ops.mesh.primitive_cone_add(vertices=v,radius1=r,radius2=r if r2 is None else r2,depth=h,location=(x,y,z),rotation=rot);return fin(bpy.context.object,m,bev)
def ball(x,y,z,r,m,s=(1,1,1)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=24,radius=r,location=(x,y,z));o=bpy.context.object;o.scale=s;return fin(o,m,0)
W,G,R,B,GR,D,P,WO,CY=M("fff6e2"),M("ffc02e",.55,.25),M("e8463a"),M("2f8fe8"),M("3cb95a"),M("2b3550"),M("8f5ae0"),M("b9783f",0,.5),M("66e0ff",0,.1,.6)
H=math.pi/2
def city():
    for x,h,c in((-.55,1.0,B),(.02,1.65,W),(.58,.8,R)):
        box(x,0,h/2-.8,.5,.55,h,c)
        for i in range(int(h/.3)):
            for d in(-.11,.11):box(x+d,-.285,-.62+i*.3,.11,.03,.15,M("ffd75e",0,.3,1.2),.01)
    box(0,0,-.86,1.9,1.0,.12,GR)
def ops():
    box(0,0,0,1.25,.14,1.65,WO,.08);box(0,-.09,-.06,1.05,.05,1.36,W,.03);box(0,-.12,.74,.5,.14,.22,G,.05)
    for i in range(3):
        box(-.32,-.13,.36-i*.4,.2,.05,.2,GR,.03);box(.16,-.13,.36-i*.4,.55,.04,.1,D,.02)
def menu():
    for s in(-1,1):box(s*.42,-.02,0,.86,.1,1.35,R,.05,(0,0,s*.35));box(s*.41,-.1,0,.76,.06,1.22,W,.03,(0,0,s*.35))
    for s in(-1,1):
        for i in range(4):box(s*.42,-.17,.38-i*.25,.45,.03,.07,D if i else G,.01,(0,0,s*.35))
def staff():
    ball(0,0,.42,.40,M("f0b58c",0,.5));cyl(0,0,-.42,.62,.75,B,.15,r2=.36)
    cyl(0,0,.78,.40,.26,W,.05);ball(0,0,1.0,.36,W,(1,1,.55));ball(-.27,0,.98,.25,W);ball(.27,0,.98,.25,W)
    for s in(-1,1):ball(s*.14,-.37,.45,.05,D)
    box(0,-.42,-.2,.3,.08,.13,R,.04)
def crew():
    ball(0,0,.42,.40,M("f0b58c",0,.5));cyl(0,0,-.42,.62,.75,GR,.15,r2=.36)
    ball(0,.03,.6,.42,G,(1,1,.72));cyl(0,-.3,.6,.34,.07,G,.03)
    for s in(-1,1):ball(s*.14,-.37,.42,.05,D)
    box(0,-.42,-.2,.3,.08,.13,W,.04)
def stock():
    box(0,0,-.1,1.35,1.35,1.2,M("d9a05b",0,.6),.05);box(0,0,-.1,.3,1.37,1.22,M("f3e0b3"),.01);box(-.36,-.69,-.42,.3,.03,.22,W,.01)
def up():
    box(0,0,-.42,.5,.42,.85,GR,.06);bpy.ops.mesh.primitive_cone_add(vertices=3,radius1=.85,radius2=.85,depth=.42,location=(0,0,.28),rotation=(H,0,0));fin(bpy.context.object,GR,.07)
def money():
    for i,(x,n) in enumerate(((-.42,3),(.42,6))):
        for k in range(n):cyl(x+(k%2)*.04,0,-.75+k*.21,.42,.18,G,.04)
    cyl(-.30,-.35,.45,.48,.14,G,.04,(H,0,-.25));cyl(-.30,-.44,.45,.36,.05,M("ffdf7a",.4,.3),.02,(H,0,-.25))
def bank():
    box(0,0,-.72,1.8,1.1,.18,W);box(0,0,.36,1.6,1.0,.16,W)
    for x in(-.6,-.2,.2,.6):cyl(x,-.3,-.18,.12,.95,W,.02)
    box(0,.15,-.18,1.4,.5,.9,B);bpy.ops.mesh.primitive_cone_add(vertices=3,radius1=1.0,radius2=1.0,depth=1.0,location=(0,0,.62),rotation=(H,0,0));o=bpy.context.object;o.scale=(1,.5,1);bpy.ops.object.transform_apply(location=False,rotation=False);fin(o,G,.04)
def lab():
    cyl(0,0,-.35,.72,1.0,P,.08,r2=.24);cyl(0,0,.42,.22,.62,CY,.02);cyl(0,0,.74,.3,.12,W,.04)
    for x,z,r in((-.2,-.4,.12),(.18,-.15,.09),(.1,-.55,.14)):ball(x,-.56-(z+.35)*-.4,z,r,CY)
def sales():
    for x,h,c in((-.6,.5,B),(-.1,.9,G),(.4,1.4,GR)):box(x,0,h/2-.8,.4,.4,h,c)
    box(-.05,-.3,.55,1.2,.1,.11,R,.03,(0,-.62,0));cyl(.55,-.3,.98,.24,.14,R,.03,(H,.95,0),v=3)
def bookings():
    box(0,0,-.08,1.45,.22,1.3,W,.07);box(0,-.02,.52,1.47,.26,.34,R,.07)
    for x in(-.4,.4):cyl(x,-.02,.74,.07,.3,D,.02)
    for i in range(3):
        for j in range(3):box(-.42+i*.42,-.13,.14-j*.3,.26,.06,.19,G if (i,j)==(1,1) else B,.03)
def desk():
    box(0,0,-.15,1.6,.5,1.05,WO,.1);box(0,-.02,.05,1.63,.54,.12,M("7f4d24"),.02);box(0,-.3,.02,.26,.1,.24,G,.04)
    box(-.28,0,.52,.1,.16,.32,D,.03);box(.28,0,.52,.1,.16,.32,D,.03);box(0,0,.66,.66,.16,.1,D,.03)
def market():
    box(.12,.1,-.28,1.2,.8,.95,W,.04);bpy.ops.mesh.primitive_cone_add(vertices=4,radius1=1.05,radius2=.05,depth=.62,location=(.12,.1,.48),rotation=(0,0,math.pi/4));fin(bpy.context.object,R,.05)
    box(.34,-.32,-.42,.3,.06,.62,B,.02);box(-.12,-.32,-.2,.3,.05,.28,M("ffd75e",0,.3,1),.02)
    box(-.72,-.45,-.2,.09,.09,1.1,WO,.02);box(-.62,-.5,.3,.62,.07,.4,GR,.04);cyl(-.62,-.55,.3,.13,.05,G,.02,(H,0,0))
ids=[e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items];sc.render.engine="BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in ids else "BLENDER_EEVEE"
sc.eevee.taa_render_samples=48;sc.render.film_transparent=True;sc.view_settings.view_transform="Standard";sc.render.resolution_x=sc.render.resolution_y=192;sc.render.image_settings.file_format="WEBP";sc.render.image_settings.color_mode="RGBA";sc.render.image_settings.quality=90
w=bpy.data.worlds.new("w");sc.world=w;w.use_nodes=True;w.node_tree.nodes["Background"].inputs[0].default_value=(.8,.88,1,1);w.node_tree.nodes["Background"].inputs[1].default_value=.7
def sun(e,c,rx,rz):
    l=bpy.data.lights.new("s","SUN");l.energy=e;l.color=c;l.angle=.3;o=bpy.data.objects.new("s",l);o.rotation_euler=(math.radians(rx),0,math.radians(rz));sc.collection.objects.link(o)
sun(2.6,(1,.95,.85),48,-35);sun(1.4,(.6,.75,1),70,130)
c=bpy.data.objects.new("c",bpy.data.cameras.new("c"));sc.collection.objects.link(c);sc.camera=c;c.data.type="ORTHO";c.data.ortho_scale=2.5
keep=set(bpy.data.objects)
NAMES={city:"district",ops:"operations",menu:"prices",staff:"staff",crew:"crew",stock:"inventory",up:"upgrades",money:"financials",bank:"loans",lab:"lab",sales:"analysis",bookings:"bookings",desk:"desk",market:"market"}
for f in NAMES:
    f();mid=Vector((0,0,.12 if f in(staff,crew) else 0));flat=f in(ops,menu,up,bookings);yaw=-.32 if flat else -.55 if f is stock else -.42;pit=.22 if flat else .42
    c.location=mid+Vector((math.sin(yaw)*math.cos(pit),-math.cos(yaw)*math.cos(pit),math.sin(pit)))*8;c.rotation_euler=(mid-c.location).to_track_quat("-Z","Y").to_euler()
    sc.render.filepath=str(OUT/(NAMES[f]+".webp"));bpy.ops.render.render(write_still=True)
    for o in list(bpy.data.objects):
        if o not in keep:bpy.data.objects.remove(o)
print("ICONS_READY")
