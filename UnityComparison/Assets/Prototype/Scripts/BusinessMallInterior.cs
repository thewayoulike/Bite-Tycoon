using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;

// Willow Galleria seen from inside: sixteen shops on every floor (eleven round the atrium,
// five in the east wing), a lift hall, and escalators that really join one floor to the next.
// Everything is placed in world metres measured from the hall's centre, like tools/mall-campus.json.
public sealed class MallMovingSteps : MonoBehaviour
{
    public const float X0=-19.4f,Rise0=-18.2f,Rise1=-10.6f,X1=-9.8f,Speed=.85f;
    public Transform[] steps;public bool up;public float lane;float moved;
    public static float Height(float x)=>Mathf.Clamp01((x-Rise0)/(Rise1-Rise0))*4.4f;
    void Update()
    {
        moved=Mathf.Repeat(moved+Time.deltaTime*Speed,X1-X0);
        for(int n=0;n<steps.Length;n++){
            float t=Mathf.Repeat(moved+n*(X1-X0)/steps.Length,X1-X0),x=up?X0+t:X1-t;
            steps[n].localPosition=new(x,Height(x),lane);
        }
    }
}
// Walks between points, stands still on the escalators, then starts again.
public sealed class MallRider : MonoBehaviour
{
    public BusinessActor actor;Vector3[] points;bool[] ride;int leg;float wait;
    public void Initialize(BusinessActor a,Vector3[] route,bool[] rides,int offset)
    {
        actor=a;if(points!=null)return;points=route;ride=rides;
        // Start spread along the walk, so a quiet mall never shows a queue of strollers.
        var walks=Enumerable.Range(0,points.Length-1).Where(n=>!ride[n]&&(points[n+1]-points[n]).sqrMagnitude>4).ToArray();
        leg=walks[offset%walks.Length];transform.localPosition=Vector3.Lerp(points[leg],points[leg+1],.15f+offset*.37f%.7f);actor.Direct(transform.localPosition);
        transform.localRotation=Quaternion.LookRotation(Vector3.Scale(points[leg+1]-points[leg],new(1,0,1)));
    }
    void Update()
    {
        if(points==null||actor.speed<=0)return;
        float dt=Mathf.Min(Time.deltaTime,.1f);
        if(wait>0){wait-=dt*actor.speed;return;}
        if(leg>=points.Length-1){leg=0;transform.localPosition=points[0];actor.Direct(points[0]);wait=2;return;}
        var to=points[leg+1];
        if(ride[leg]){
            var flat=to-transform.localPosition;flat.y=0;
            transform.localPosition=Vector3.MoveTowards(transform.localPosition,to,dt*1.05f*actor.speed);actor.Direct(transform.localPosition);
            if(flat.sqrMagnitude>.001f)transform.localRotation=Quaternion.Slerp(transform.localRotation,Quaternion.LookRotation(flat),dt*8);
        }else actor.Follow("mall-walk:"+leg,new[]{transform.localPosition,to},false,false);
        if((transform.localPosition-to).sqrMagnitude<.004f)leg++;
    }
}
public sealed partial class BusinessGameBridge
{
    // Slot 0-3 back row, 4-7 front row, 8-9 west side, 10 east side, 11-13 wing back, 14-15 wing front.
    // x, z, turn (shop fronts face their aisle) and width.
    static readonly Vector4[] GalleriaShops={
        new(-28.1f,-103.8f,180,8.6f),new(-19.5f,-103.8f,180,8.6f),new(-10.9f,-103.8f,180,8.6f),new(-2.3f,-103.8f,180,8.6f),
        new(-28.1f,-72.8f,0,8.6f),new(-19.5f,-72.8f,0,8.6f),new(-10.9f,-72.8f,0,8.6f),new(-2.3f,-72.8f,0,8.6f),
        new(-28.3f,-92.25f,-90,7.9f),new(-28.3f,-84.35f,-90,7.9f),new(6.4f,-92,90,7.9f),
        new(14.5f,-85.2f,180,7),new(21.5f,-85.2f,180,7),new(28.5f,-85.2f,180,7),new(20.2f,-66,0,7.8f),new(28.1f,-66,0,7.8f)};
    static readonly Rect GalleriaHall=Rect.MinMaxRect(-32.6f,-108.1f,10.75f,-68.5f),GalleriaWing=Rect.MinMaxRect(10.75f,-89.5f,32.2f,-61.7f);
    const float MallFloorTop=.46f;
    static Vector3 M(float x,float y,float z)=>new(x+11.2f,y,z+88.2f);
    // Up and down escalators change places on every floor, so each pair meets the next one.
    static float EscalatorUp(int floor)=>floor%2==0?-91.1f:-84.9f;
    static float EscalatorDown(int floor)=>floor%2==0?-84.9f:-91.1f;

    void GalleriaInterior(BusinessProperty p)
    {
        int floor=Mathf.Clamp(frame.floor,0,4);
        var live=new HashSet<string>();
        string key="galleria:"+floor+":"+string.Join(";",frame.units.Where(u=>u.floor==floor).Select(u=>u.index+u.type+u.tenant+u.occupied))+string.Join(",",frame.facilities??Array.Empty<string>());
        if(key!=roomKey){
            roomKey=key;var old=interior.transform.Find("Mall fitout");if(old){old.name="Retired mall fitout";old.gameObject.SetActive(false);Destroy(old.gameObject);}
            var root=Group(interior.transform,"Mall fitout");root.localRotation=Quaternion.Euler(0,180,0);
            var fixedParts=Group(root,"Fixed parts");
            GalleriaFloor(fixedParts,floor);
            foreach(var unit in frame.units)if(unit.floor==floor&&unit.slot>=0&&unit.slot<GalleriaShops.Length)GalleriaShop(root,unit);
            GalleriaEscalators(root,fixedParts,floor);
            GalleriaPublicSpace(fixedParts,floor);
            // Four high lamps light the hall and the wing evenly; brighter after dark.
            foreach(var at in new[]{new Vector2(-21,-98),new Vector2(-21,-78),new Vector2(1,-88),new Vector2(21.5f,-75.6f)}){
                var lamp=Group(root,"Mall ceiling light").gameObject.AddComponent<Light>();lamp.type=LightType.Point;lamp.range=30;lamp.color=new(1,.93f,.82f);lamp.shadows=LightShadows.None;lamp.transform.localPosition=M(at.x,11,at.y);
            }
            // Fixed furniture never moves: drawing it together keeps the full floor smooth.
            BatchFixed(fixedParts.gameObject);
            foreach(Transform shop in root)if(shop.name.StartsWith("Lease unit "))BatchFixed(shop.gameObject);
        }
        foreach(var lamp in interior.transform.Find("Mall fitout").GetComponentsInChildren<Light>())lamp.intensity=lamp.name=="Mall ceiling light"?frame.night?170:14:0;
        GalleriaPeople(live,floor);RemovePeople(live);
    }
    Transform Lit(Transform root,string name,Vector3 at,Vector3 size,string color)
    {
        var box=Box(root,name,at,size,ColorMat(color));box.GetComponent<Renderer>().shadowCastingMode=UnityEngine.Rendering.ShadowCastingMode.Off;return box.transform;
    }
    void MallLabel(Transform root,string words,Vector3 at,float turn,float width,float height,Color? color=null)
    {
        var holder=Group(root,"Mall lettering");Label(holder,words,Vector3.zero,1);
        var text=holder.GetComponentInChildren<TextMesh>();text.fontSize=44;text.fontStyle=FontStyle.Bold;text.lineSpacing=.85f;if(color!=null)text.color=color.Value;
        // Measured along the lettering's own axes, before it is turned into place.
        holder.SetParent(null,false);holder.position=Vector3.zero;holder.rotation=Quaternion.identity;
        var b=text.GetComponent<Renderer>().bounds;text.transform.localScale*=Mathf.Min(width/Mathf.Max(.01f,b.size.x),height/Mathf.Max(.01f,b.size.y));
        holder.SetParent(root,false);holder.localPosition=at;holder.localRotation=Quaternion.Euler(0,turn,0);
        text.GetComponent<Renderer>().shadowCastingMode=UnityEngine.Rendering.ShadowCastingMode.Off;
    }
    void GalleriaFloor(Transform root,int floor)
    {
        var marble=ColorMat("B4AA99");var joint=ColorMat("9C917F");var inlay=ColorMat("A8834F");var green=ColorMat("3F6354");
        void Slab(string name,float x0,float z0,float x1,float z1,Material m,float top=MallFloorTop,float thick=.22f)
        {
            if(x1-x0>.01f&&z1-z0>.01f)Box(root,name,M((x0+x1)/2,top-thick/2,(z0+z1)/2),new(x1-x0,thick,z1-z0),m);
        }
        var h=GalleriaHall;var w=GalleriaWing;
        if(floor==0)Slab("Interior floor",h.xMin,h.yMin,h.xMax,h.yMax,marble);
        else{
            // The opening for the escalators that arrive from the floor below.
            float z=EscalatorDown(floor),x0=-19.9f,x1=-10.7f,z0=z-1.75f,z1=z+1.75f;
            Slab("Interior floor",h.xMin,h.yMin,h.xMax,z0,marble);Slab("Interior floor",h.xMin,z1,h.xMax,h.yMax,marble);
            Slab("Interior floor",h.xMin,z0,x0,z1,marble);Slab("Interior floor",x1,z0,h.xMax,z1,marble);
            // The floor below, seen through the opening.
            float low=MallFloorTop-MallFloorHeight;var edge=ColorMat("A8834F");
            Slab("Floor below",-30,z-9,0,z+9,ColorMat("8F8676"),low);
            for(int n=0;n<6;n++)Slab("Floor below inlay",-29+n*5,z-9,-28.9f+n*5,z+9,inlay,low+.04f,.05f);
            foreach(float side in new[]{z0,z1})Box(root,"Atrium opening edge",M((x0+x1)/2,.25f,side),new(x1-x0+.1f,.5f,.1f),edge);
            Box(root,"Atrium opening edge",M(x0,.25f,z),new(.1f,.5f,3.6f),edge);
            MallRail(root,M(x0,MallFloorTop,z0),M(x1,MallFloorTop,z0));MallRail(root,M(x0,MallFloorTop,z1),M(x1,MallFloorTop,z1));MallRail(root,M(x0,MallFloorTop,z0),M(x0,MallFloorTop,z1));
        }
        Slab("Wing floor",w.xMin,w.yMin,w.xMax,w.yMax,marble);
        // Large stone tiles, with the joints left out over the escalator opening.
        for(float x=-32.5f+3.6f;x<32;x+=3.6f){
            float z0=x>10.75f?-80.8f:-99.5f,z1=x>10.75f?-70.3f:-77.1f;bool open=floor>0&&x>-20&&x<-10.6f;float well=EscalatorDown(floor);
            if(open){Slab("Tile joint",x-.03f,z0,x+.03f,well-1.8f,joint,.49f,.05f);Slab("Tile joint",x-.03f,well+1.8f,x+.03f,z1,joint,.49f,.05f);}else Slab("Tile joint",x-.03f,z0,x+.03f,z1,joint,.49f,.05f);
        }
        foreach(float z in new[]{-96,-80.9f,-74.5f,-77.4f})Slab("Tile joint",z<-80?-24:10.8f,z-.03f,z<-80?10.4f:32,z+.03f,joint,.49f,.05f);
        // Entrance floor inside the glass tower.
        var rotunda=GameObject.CreatePrimitive(PrimitiveType.Cylinder);rotunda.name="Entrance rotunda floor";rotunda.transform.SetParent(root,false);rotunda.transform.localPosition=M(9.6f,.5f,-66.2f);rotunda.transform.localScale=new(12.5f,.09f,12.5f);rotunda.GetComponent<Renderer>().sharedMaterial=ColorMat("C2B59E");Destroy(rotunda.GetComponent<Collider>());
        var ring=GameObject.CreatePrimitive(PrimitiveType.Cylinder);ring.name="Entrance rotunda emblem";ring.transform.SetParent(root,false);ring.transform.localPosition=M(9.6f,.53f,-66.2f);ring.transform.localScale=new(6.4f,.09f,6.4f);ring.GetComponent<Renderer>().sharedMaterial=green;Destroy(ring.GetComponent<Collider>());
        // Walkway borders lead past every shopfront and on into the east wing.
        foreach(float z in new[]{-98.9f,-77.7f})Slab("Walkway border",-32.4f,z-.11f,z<-90?10.4f:32,z+.11f,inlay,.5f,.06f);
        Slab("Walkway border",11,-80.3f,32,-80.08f,inlay,.5f,.06f);Slab("Walkway border",16.3f,-71,32,-70.78f,inlay,.5f,.06f);
        foreach(float x in new[]{-23.4f,1.5f})Slab("Walkway border",x-.11f,-98.9f,x+.11f,-77.7f,inlay,.5f,.06f);
        // Willow-leaf inlays, the mall's emblem, point the way from the entrance.
        foreach(var at in new[]{new Vector2(5.6f,-79.4f),new Vector2(-3.3f,-97.6f),new Vector2(21.5f,-75.6f)})
            for(int n=0;n<9;n++){float t=n/8f*2-1,half=1.15f*(1-Mathf.Pow(Mathf.Abs(t),1.7f))+.06f;Box(root,"Leaf inlay",M(at.x+t*2.4f,.475f,at.y),new(.5f,.06f,half),green);}
    }
    void MallRail(Transform root,Vector3 a,Vector3 b)
    {
        var trim=ColorMat("A8834F");var mid=(a+b)/2;float length=Vector3.Distance(a,b);bool alongX=Mathf.Abs(a.x-b.x)>Mathf.Abs(a.z-b.z);
        Box(root,"Glass balustrade",mid+Vector3.up*.5f,alongX?new(length,.95f,.04f):new(.04f,.95f,length),glass);
        Box(root,"Bronze handrail",mid+Vector3.up*1.02f,alongX?new(length+.08f,.08f,.1f):new(.1f,.08f,length+.08f),trim);
        int posts=Mathf.Max(1,Mathf.RoundToInt(length/2.4f));for(int n=0;n<=posts;n++)Box(root,"Balustrade post",Vector3.Lerp(a,b,n/(float)posts)+Vector3.up*.5f,new(.07f,1,.07f),trim);
    }
    void GalleriaShop(Transform root,BusinessUnit unit)
    {
        var plan=GalleriaShops[unit.slot];float wide=plan.w/8.5f;
        var shop=Group(root,"Lease unit "+unit.index);shop.localPosition=M(plan.x,MallFloorTop,plan.y);shop.localRotation=Quaternion.Euler(0,plan.z,0);shop.localScale=new(wide,1,1);
        // Rows on the camera's side keep a low back wall so the shop stays in view.
        bool near=plan.z==0||plan.z==90;
        var pearl=ColorMat("ECE8DE");var trim=ColorMat("A8834F");
        string floorTone=unit.type is "cafe" or "restaurant" or "books" or "bakery"?"B08E66":unit.type is "fashion" or "beauty" or "dessert"?"DCC9C4":unit.type is "electronics" or "sports"?"AEB9C0":unit.type is "grocer" or "florist" or "pharmacy"?"C9D3BF":"CDBFA6";
        Box(shop,"Shop floor",new(0,0,0),new(8.45f,.14f,8.2f),ColorMat(floorTone));
        foreach(int edge in new[]{-1,1}){
            Box(shop,"Tenant partition",new(edge*4.2f,1.15f,.1f),new(.12f,2.3f,8),pearl);Box(shop,"Bronze partition cap",new(edge*4.2f,2.33f,.1f),new(.2f,.08f,8),trim);
            Box(shop,"Storefront glass",new(edge*2.75f,1.3f,-4),new(2.7f,2.5f,.055f),glass);
            for(int post=0;post<2;post++)Box(shop,"Bronze shopfront post",new(edge*(1.35f+post*2.8f),1.35f,-4),new(.1f,2.7f,.12f),trim);
        }
        ShopFitout(shop,unit.type,near);
        string trade=SignTrade(unit.type),words=SignTrade(unit.type);bool leased=unit.occupied&&!string.IsNullOrEmpty(unit.tenant);
        // The fascia leans back to face the camera, so every shop can be read from above.
        var fascia=Group(shop,"Tenant sign");fascia.localPosition=new(0,3.2f,-4.02f);fascia.localRotation=Quaternion.Euler(near?-32:32,0,0);
        Box(fascia,"Sign board",Vector3.zero,new(8.4f,1.45f,.14f),ColorMat(unit.occupied?"2C4744":"7A5C33"));
        Lit(shop,"Sign light",new(0,2.58f,-4.08f),new(8.4f,.09f,.22f),"F6D79C");
        // Lettering on both sides, so a shop can be read from any camera angle.
        MallLabel(fascia,words,new(0,0,-.09f),0,7.6f,1.05f);MallLabel(fascia,words,new(0,0,.09f),180,7.6f,1.05f);
        if(leased||!unit.occupied){Box(shop,leased?"Tenant name board":"To let board",new(0,2.05f,-4.02f),new(2.6f,.8f,.08f),ColorMat(leased?"DDE6DA":"F0E6CF"));foreach(int face in new[]{-1,1})MallLabel(shop,leased?TwoLines(unit.tenant.ToUpperInvariant()):"TO LET",new(0,2.05f,-4.02f+face*.06f),face<0?0:180,2.4f,.58f,new Color(.2f,.22f,.16f));}
        Interaction(shop,new(0,1.6f,0),new(8.2f,3.2f,8),"prices",unit.index);
    }
    static string TwoLines(string words)
    {
        if(words.Length<15)return words;int best=-1;
        for(int n=1;n<words.Length-1;n++)if(words[n]==' '&&(best<0||Mathf.Abs(n-words.Length/2)<Mathf.Abs(best-words.Length/2)))best=n;
        return best<0?words:words[..best]+"\n"+words[(best+1)..];
    }
    static string SignTrade(string type)=>type switch{"home"=>"HOME & LIVING","cafe"=>"COFFEE HOUSE","sports"=>"SPORTS","toys"=>"TOYS & GAMES","dessert"=>"DESSERTS","beauty"=>"BEAUTY SALON","books"=>"BOOKSHOP","grocer"=>"GROCER",_=>(type??"SHOP").ToUpperInvariant()};

    void GalleriaEscalators(Transform root,Transform fixedParts,int floor)
    {
        if(floor<4){
            EscalatorPair(root,fixedParts,EscalatorUp(floor),MallFloorTop);
            // The landing on the floor above, cut away with the rest of that storey.
            float y=MallFloorTop+MallFloorHeight,z=EscalatorUp(floor);
            Box(fixedParts,"Upper landing",M(-8.9f,y-.11f,z),new(3.4f,.22f,3.7f),ColorMat("B4AA99"));
            MallRail(fixedParts,M(-7.2f,y,z-1.8f),M(-7.2f,y,z+1.8f));MallRail(fixedParts,M(-9.6f,y,z-1.8f),M(-7.2f,y,z-1.8f));MallRail(fixedParts,M(-9.6f,y,z+1.8f),M(-7.2f,y,z+1.8f));
            foreach(int side in new[]{-1,1})Box(fixedParts,"Landing column",M(-7.45f,y/2,z+side*1.5f),new(.24f,y-.2f,.24f),ColorMat("A8834F"));
            EscalatorSign(fixedParts,"UP TO FLOOR "+(floor+1),-20.4f,z);
        }
        if(floor>0){
            EscalatorPair(root,fixedParts,EscalatorDown(floor),MallFloorTop-MallFloorHeight);
            EscalatorSign(fixedParts,floor==1?"DOWN TO GROUND":"DOWN TO FLOOR "+(floor-1),-8.6f,EscalatorDown(floor));
        }
    }
    void EscalatorSign(Transform root,string words,float x,float z)
    {
        Box(root,"Escalator sign post",M(x,1.75f,z),new(.09f,2.6f,.09f),ColorMat("A8834F"));Box(root,"Escalator sign",M(x,3,z),new(3.6f,.62f,.12f),ColorMat("2C4744"));
        MallLabel(root,words,M(x,3,z+.09f),180,3.3f,.4f);MallLabel(root,words,M(x,3,z-.09f),0,3.3f,.4f);
    }
    void EscalatorPair(Transform root,Transform fixedParts,float z,float bottom)
    {
        const float x0=MallMovingSteps.X0,r0=MallMovingSteps.Rise0,r1=MallMovingSteps.Rise1,x1=MallMovingSteps.X1;
        var trim=ColorMat("A8834F");var dark=ColorMat("3B4748");var skin=ColorMat("D9D4C8");
        float slope=Mathf.Atan2(MallFloorHeight,r1-r0)*Mathf.Rad2Deg,length=Mathf.Sqrt((r1-r0)*(r1-r0)+MallFloorHeight*MallFloorHeight);
        foreach(int side in new[]{-1,1}){
            float lane=z+side*.85f;
            var body=Box(fixedParts,"Escalator body",M((r0+r1)/2+.18f,bottom+MallFloorHeight/2-.42f,lane),new(length,.5f,1.42f),skin);body.transform.localRotation=Quaternion.Euler(0,0,slope);
            foreach(int edge in new[]{-1,1}){
                float at=lane+edge*.7f;
                var pane=Box(fixedParts,"Escalator glass side",M((r0+r1)/2,bottom+MallFloorHeight/2+.55f,at),new(length,.8f,.05f),glass);pane.transform.localRotation=Quaternion.Euler(0,0,slope);
                var rail=Box(fixedParts,"Escalator moving handrail",M((r0+r1)/2,bottom+MallFloorHeight/2+1.05f,at),new(length+.1f,.12f,.13f),dark);rail.transform.localRotation=Quaternion.Euler(0,0,slope);
                var skirt=Box(fixedParts,"Escalator bronze skirt",M((r0+r1)/2,bottom+MallFloorHeight/2+.12f,at),new(length,.14f,.09f),trim);skirt.transform.localRotation=Quaternion.Euler(0,0,slope);
                Box(fixedParts,"Escalator handrail end",M((x0+r0)/2,bottom+.98f,at),new(r0-x0+.1f,.12f,.13f),dark);Box(fixedParts,"Escalator glass end",M((x0+r0)/2,bottom+.5f,at),new(r0-x0,.86f,.05f),glass);
                Box(fixedParts,"Escalator handrail end",M((r1+x1)/2,bottom+MallFloorHeight+.98f,at),new(x1-r1+.1f,.12f,.13f),dark);Box(fixedParts,"Escalator glass end",M((r1+x1)/2,bottom+MallFloorHeight+.5f,at),new(x1-r1,.86f,.05f),glass);
            }
            foreach(float comb in new[]{x0,x1})Lit(fixedParts,"Escalator comb light",M(comb,comb<-15?bottom+.05f:bottom+MallFloorHeight+.05f,lane),new(.16f,.08f,1.3f),"F6D79C");
            var moving=Group(root,side>0?"Up escalator":"Down escalator");moving.localPosition=new(11.2f,bottom+.02f,88.2f);
            var steps=new Transform[24];for(int n=0;n<steps.Length;n++)steps[n]=Box(moving,"Moving step",new(x0,0,lane),new(.38f,.2f,1.24f),ColorMat(n%2==0?"5C676A":"98A2A3")).transform;
            var motion=moving.gameObject.AddComponent<MallMovingSteps>();motion.steps=steps;motion.up=side>0;motion.lane=lane;
        }
    }
    void Bench(Transform root,float x,float z,bool alongX)=>Real(root,"bench",M(x,MallFloorTop,z),alongX?0:90,Even(1.1f),null,"Mall bench");

    void Planter(Transform root,float x,float z,float w,float d)
    {
        // One planted trough per 1.8 m, stretched slightly so a run meets edge to edge.
        bool along=w>=d;float length=along?w:d,depth=along?d:w;int n=Mathf.Max(1,Mathf.RoundToInt(length/1.8f));
        for(int i=0;i<n;i++){float t=((i+.5f)/n-.5f)*length;Real(root,"shrubs",M(x+(along?t:0),MallFloorTop,z+(along?0:t)),along?0:90,new(length/n/1.64f,1,depth/.84f),null,"Atrium planter");}
    }
    void IndoorTree(Transform root,float x,float z)=>Real(root,"indoortree",M(x,MallFloorTop,z),x*37,Even(1.12f),null,"Indoor tree");

    void Kiosk(Transform root,float x,float z,string words,string tone)
    {
        Box(root,"Kiosk counter",M(x,MallFloorTop+.5f,z),new(2.6f,1,1.5f),wood);Box(root,"Kiosk top",M(x,MallFloorTop+1.03f,z),new(2.8f,.08f,1.7f),ColorMat("ECE8DE"));
        foreach(int a in new[]{-1,1})foreach(int b in new[]{-1,1})Box(root,"Kiosk post",M(x+a*1.25f,MallFloorTop+1.55f,z+b*.7f),new(.07f,1,.07f),ColorMat("A8834F"));
        Box(root,"Kiosk canopy",M(x,MallFloorTop+2.15f,z),new(3,.3f,1.9f),ColorMat(tone));
        MallLabel(root,words,M(x,MallFloorTop+2.15f,z+.97f),180,2.7f,.24f);MallLabel(root,words,M(x,MallFloorTop+2.15f,z-.97f),0,2.7f,.24f);
        float top=MallFloorTop+1.07f;Real(root,"till",M(x+.75f,top,z),180);
        if(words.Contains("PRETZEL"))Real(root,"pretzels",M(x-.45f,top,z+.25f),180,Even(1.3f));
        else if(words is "FRESH JUICE" or "BUBBLE TEA")for(int n=0;n<6;n++)Real(root,new[]{"dish_drink_orange","dish_drink_berry","dish_drink_lemon"}[n%3],M(x-1.1f+n*.24f,top,z+.35f),n*25,Even(1.4f));
        else if(words=="COFFEE TO GO"){Real(root,"espresso",M(x-.65f,top,z),180);Real(root,"dish_coffee_milk",M(x+.1f,top,z+.45f));}
        else if(words=="GELATO")for(int n=0;n<4;n++)Real(root,n%2==0?"dish_dessert":"dish_dessert_chocolate",M(x-1+n*.33f,top,z+.35f),0,Even(1.5f));
        else if(words=="INFORMATION"){Real(root,"flowers",M(x-.9f,top,z));Real(root,"menu",M(x-.3f,top,z+.45f),180,Even(1.4f));}
        else if(words=="ACCESSORIES"){Real(root,"cosmetics",M(x-.8f,top,z+.35f),180,Even(1.5f));Real(root,"paperbag",M(x-.35f,top,z+.2f),180);Real(root,"vase",M(x-1.15f,top,z));}
        else Real(root,"gifts",M(x-.5f,top,z+.35f),180,Even(1.2f));
    }
    void GalleriaPublicSpace(Transform root,int floor)
    {
        var trim=ColorMat("A8834F");string[] names={"GRAND SHOPPING HALL","FAMILY & PLAY","FOOD COURT","LIFESTYLE & LEISURE","SKY DINING & GARDEN"};
        // Floor name on the back wall, above the shops.
        Box(root,"Floor name board",M(-15.2f,3.95f,-107.75f),new(15,1,.14f),ColorMat("2C4744"));MallLabel(root,(floor==0?"G":floor.ToString())+"   "+names[floor],M(-15.2f,3.95f,-107.65f),180,13.8f,.62f);
        // Lift hall and washrooms in the back corner.
        var cream=ColorMat("D8D0BF");
        Box(root,"Lift core",M(6.4f,1.7f,-100.3f),new(8.2f,2.5f,.2f),cream);foreach(float x in new[]{2.3f,8.4f,10.4f})Box(root,"Lift core wall",M(x,1.7f,-104),new(.18f,2.5f,7.6f),cream);
        Box(root,"Washroom tiles",M(6.4f,MallFloorTop+.03f,-104),new(8,.08f,7.5f),ColorMat("8FA9A6"));Box(root,"Lift shaft wall",M(5.4f,1.7f,-102.9f),new(6.1f,2.5f,.18f),cream);
        for(int n=0;n<3;n++){Box(root,"Lift car",M(3.8f+n*1.75f,1.6f,-101.65f),new(1.5f,2.2f,1.9f),ColorMat("8D9698"));Lit(root,"Lift car light",M(3.8f+n*1.75f,2.73f,-101.65f),new(1.1f,.06f,1.4f),"F6E3B4");}
        for(int n=0;n<4;n++){Box(root,"Washroom stall",M(3.1f+n*1.45f,1.35f,-106.4f),new(.08f,1.7f,2.2f),ColorMat("5E7C78"));Box(root,"Washroom fitting",M(3.8f+n*1.45f,.85f,-106.9f),new(.5f,.7f,.7f),ColorMat("F2F0EA"));}
        Box(root,"Washroom basins",M(5.4f,1.05f,-103.4f),new(5.2f,.16f,.7f),ColorMat("F2F0EA"));
        for(int n=0;n<3;n++){Box(root,"Lift door frame",M(3.8f+n*1.75f,1.62f,-100.16f),new(1.45f,2.32f,.1f),trim);foreach(int side in new[]{-1,1})Box(root,"Lift door",M(3.8f+n*1.75f+side*.31f,1.57f,-100.09f),new(.58f,2.15f,.06f),metal);Lit(root,"Lift call light",M(4.67f+n*1.75f,1.6f,-100.08f),new(.1f,.2f,.05f),"F6D79C");}
        Box(root,"Washroom door",M(9.3f,1.55f,-100.14f),new(1.2f,2.1f,.1f),wood);Box(root,"Lift sign",M(6.4f,3.2f,-100.2f),new(7.8f,.6f,.14f),ColorMat("2C4744"));MallLabel(root,"LIFTS   ·   WASHROOMS   ·   BABY CARE",M(6.4f,3.2f,-100.1f),180,7.3f,.34f);
        // Way through to the east wing.
        Box(root,"East wing arch",M(10.75f,3.2f,-76.65f),new(.3f,.7f,7.7f),ColorMat("2C4744"));foreach(float z in new[]{-80.5f,-72.8f})Box(root,"East wing arch post",M(10.75f,1.75f,z),new(.34f,2.8f,.3f),trim);
        MallLabel(root,"EAST WING",M(10.58f,3.2f,-76.65f),90,6.5f,.42f);MallLabel(root,"ATRIUM",M(10.92f,3.2f,-76.65f),-90,6.5f,.42f);
        // Planting and seats stay between the walking routes, never across a shop door.
        Planter(root,-14.9f,-88,7.6f,1.1f);foreach(float x in new[]{-9.4f,-20.2f})IndoorTree(root,x,-88);
        Planter(root,-17.6f,-81.9f,3.4f,.9f);Bench(root,-14.4f,-81.9f,true);Planter(root,-11.2f,-81.9f,3.4f,.9f);
        Kiosk(root,-16.6f,-94.9f,floor==2?"HOT PRETZELS":"ACCESSORIES",floor%2==0?"8C6A9A":"C28A3C");Kiosk(root,-11.6f,-94.9f,floor==2?"BUBBLE TEA":"PHONE & GIFTS",floor%2==0?"4F7F78":"A3594B");
        // Entrance rotunda: a ring of seats and trees round the leaf emblem.
        IndoorTree(root,9.6f,-66.2f);for(int n=0;n<5;n++){float a=(-10+n*50)*Mathf.Deg2Rad;Planter(root,9.6f+Mathf.Cos(a)*4.9f,-66.2f+Mathf.Sin(a)*4.9f,1.5f,1);}
        Planter(root,21.5f,-75.6f,4.6f,1.1f);Bench(root,17,-75.6f,false);Bench(root,26,-75.6f,false);IndoorTree(root,14.2f,-77.3f);
        // Window lounge at the end of the wing.
        RoomSofa(root,M(30.9f,MallFloorTop,-77.6f),90);RoomSofa(root,M(30.9f,MallFloorTop,-73.4f),90);RoomTable(root,"Lounge table",M(29.2f,MallFloorTop,-75.5f),1.1f,1.1f,wood,.5f);IndoorTree(root,31,-75.5f);
        if(floor==0)Kiosk(root,3.4f,-83.6f,"INFORMATION","2C4744");else Kiosk(root,4.2f,-84,floor==2?"FRESH JUICE":floor==4?"GELATO":"COFFEE TO GO",floor%2==0?"A3594B":"4F7F78");
        bool Has(string id)=>frame.facilities?.Contains(id)==true;
        const float cx=-3.3f,cz=-88;float y=MallFloorTop;
        if(floor==0){
            // Fountain under the glass vault.
            Box(root,"Fountain step",M(cx,y+.1f,cz),new(6,.2f,6),ColorMat("D8D0BF"));
            for(int n=0;n<16;n++){float a=n*Mathf.PI/8;var rim=Box(root,"Fountain rim",M(cx+Mathf.Cos(a)*2.4f,y+.42f,cz+Mathf.Sin(a)*2.4f),new(.34f,.5f,1),ColorMat("ECE8DE"));rim.transform.localRotation=Quaternion.Euler(0,-n*22.5f,0);}
            Sphere(root,"Fountain pool",M(cx,y+.42f,cz),new(4.6f,.12f,4.6f),ColorMat("7FB6C2"));Box(root,"Fountain stem",M(cx,y+1,cz),new(.4f,1.5f,.4f),trim);Sphere(root,"Fountain bowl",M(cx,y+1.7f,cz),new(1.9f,.35f,1.9f),ColorMat("ECE8DE"));Sphere(root,"Fountain water",M(cx,y+2.05f,cz),new(.55f,1,.55f),ColorMat("B9DDE3"));
            foreach(float z in new[]{-93,-83})Bench(root,cx,z,true);
        }
        else if(floor==1&&Has("play")){
            Box(root,"Soft play mat",M(cx,y+.05f,cz),new(5.8f,.1f,10),ColorMat("83A7A1"));Box(root,"Soft play path",M(cx,y+.08f,cz),new(1.4f,.1f,9.6f),ColorMat("E0C684"));
            foreach(int side in new[]{-1,1}){
                Box(root,"Play tower",M(cx-1.6f,y+.9f,cz+side*3),new(1.6f,1.8f,1.6f),ColorMat(side>0?"D4A45C":"7E9FC0"));Box(root,"Play tower roof",M(cx-1.6f,y+2.2f,cz+side*3),new(1.9f,.2f,1.9f),ColorMat("BE7867"));
                var slide=Box(root,"Children slide",M(cx+.55f,y+.85f,cz+side*3),new(3,.12f,.95f),ColorMat("BE7867"));slide.transform.localRotation=Quaternion.Euler(0,0,-30);
            }
            for(int n=0;n<14;n++)Sphere(root,"Soft play ball",M(cx-2.2f+n%7*.7f,y+.28f,cz-.5f+n/7*.9f),new(.34f,.34f,.34f),ColorMat(new[]{"C7A755","6D9A9A","C77C86"}[n%3]));
        }
        else if(floor==2&&Has("foodcourt"))for(int row=0;row<4;row++)foreach(int side in new[]{-1,1}){
            float x=cx+side*1.6f,z=cz-4.2f+row*2.8f;RoomTable(root,"Food court table",M(x,y,z),1.3f,1.1f,wood);
            RoomChair(root,M(x,y,z-1),180,"B5695C");RoomChair(root,M(x,y,z+1),0,"4F7F78");Real(root,new[]{"dish_burger","dish_pizza","dish_sushi","dish_bowl"}[row],M(x,y+.82f,z-.22f),0,Even(1.1f));Real(root,side<0?"dish_fries":"dish_salad",M(x+.2f,y+.82f,z+.25f),0,Even(1.1f));Real(root,"dish_drink_cola",M(x-.25f,y+.82f,z+.2f),0,Even(1.1f));
        }
        else if(floor==3&&Has("cinema")){
            Box(root,"Cinema floor",M(cx,y+.05f,cz),new(6,.1f,10.4f),ColorMat("4A3B4C"));Box(root,"Cinema screen",M(cx,y+1.75f,cz-4.9f),new(5.4f,2.5f,.14f),ColorMat("2B3A44"));Lit(root,"Cinema picture",M(cx,y+1.8f,cz-4.8f),new(4.9f,2.1f,.05f),"A9C7D6");
            for(int row=0;row<4;row++)for(int seat=-1;seat<=1;seat++)RoomChair(root,M(cx+seat*1.5f,y+.1f,cz-1.8f+row*1.6f),0,"A0524A",true);
        }
        else if(floor==4&&Has("roofgarden")){
            Box(root,"Garden lawn",M(cx,y+.06f,cz),new(6,.12f,10.4f),ColorMat("7C9A5B"));Box(root,"Garden path",M(cx,y+.09f,cz),new(1.3f,.12f,10.4f),ColorMat("E0D6C0"));
            foreach(int side in new[]{-1,1}){IndoorTree(root,cx+side*2,cz-3.6f);IndoorTree(root,cx-side*2,cz+3.6f);Planter(root,cx+side*2.1f,cz,1,3.6f);}
        }
        else{
            // The space is a sitting area until the player builds this floor's attraction.
            foreach(int side in new[]{-1,1}){RoomSofa(root,M(cx,y,cz+side*3.4f),side>0?0:180);RoomTable(root,"Lounge table",M(cx,y,cz+side*1.8f),1.5f,.8f,wood,.45f);Planter(root,cx,cz+side*5.2f,3.4f,.9f);}
            IndoorTree(root,cx,cz);
        }
    }
    void GalleriaPeople(HashSet<string> live,int floor)
    {
        var fitout=interior.transform.Find("Mall fitout");if(!fitout)return;
        Vector3 P(float x,float y,float z)=>interior.transform.InverseTransformPoint(fitout.TransformPoint(M(x,y,z)));
        const float y=MallFloorTop;
        // Visitors counted by the game: from the lifts or the entrance to the shop they chose.
        foreach(var v in (frame.visitors??Array.Empty<BusinessVisitor>()).Take(24)){
            var unit=v.unit>=0?frame.units.FirstOrDefault(u=>u.index==v.unit):null;if(v.unit>=0&&(unit==null||unit.floor!=floor))continue;
            var shop=unit==null?null:fitout.Find("Lease unit "+unit.index);string id="visitor-mall-"+v.id;live.Add(id);
            var door=shop?interior.transform.InverseTransformPoint(shop.TransformPoint(new(0,0,-5.2f))):P(-6.8f,y,-79.2f);var start=P(5.5f,y,-76);
            var actor=Actor(id,people.ContainsKey(id)?people[id].transform.localPosition:start,false,0,v.seed,v.cast);
            actor.Follow(v.state,new[]{start,P(1,y,-79.2f),door},v.state=="leaving",false);actor.vanishAtEnd=v.state=="leaving";
        }
        if(frame.hours<8||frame.hours>=22)return;
        string[] cast={"noah","sofia","daniel","mei","layla","amira"};
        BusinessActor Walker(string id,Vector3 at,int n){live.Add(id);return Actor(id,at,false,0,n,new BusinessPerson{id=cast[n%6],height=1.66f+(n%3)*.07f});}
        int busy=0;
        foreach(var u in frame.units??Array.Empty<BusinessUnit>())if(u.occupied&&u.floor==floor){
            var shop=fitout.Find("Lease unit "+u.index);if(!shop)continue;busy++;
            Vector3 S(float x,float z)=>interior.transform.InverseTransformPoint(shop.TransformPoint(new(x,.07f,z)));
            string staff="tenant:staff:"+u.index;live.Add(staff);var worker=Actor(staff,S(2.5f,3.5f),false,180,u.index,BusinessCast.Staffer(u.index));worker.Direct(S(2.5f,3.5f));
            for(int n=0;n<2;n++){
                float side=n==0?-.55f:.55f;var actor=Walker("tenant:shopper:"+u.index+":"+n,S(side,-5.2f),u.index+n*3);
                var route=actor.GetComponent<BusinessAmbientRoute>();if(!route)route=actor.gameObject.AddComponent<BusinessAmbientRoute>();
                route.Initialize(actor,new[]{S(side,-5.2f),S(side,-3.2f),S(side,-.5f),S(side,-3.2f)},u.slot+n*2);
            }
        }
        // Shoppers strolling and riding between floors; scenery only, they never buy or pay.
        if(busy==0)return;
        void Ride(string id,int n,Vector3[] points,params int[] rides){var a=Walker(id,points[0],n);var r=a.GetComponent<MallRider>();if(!r)r=a.gameObject.AddComponent<MallRider>();r.Initialize(a,points,Enumerable.Range(0,points.Length-1).Select(k=>rides.Contains(k)).ToArray(),n);}
        const float x0=MallMovingSteps.X0,r0=MallMovingSteps.Rise0,r1=MallMovingSteps.Rise1,x1=MallMovingSteps.X1;const float tread=y+.12f;
        for(int n=0;n<2+Mathf.Min(2,busy/4);n++){
            float side=n%2==0?-79.2f:-97.6f;
            if(floor<4){
                float lane=EscalatorUp(floor)+.85f,back=lane-1.7f,top=tread+MallFloorHeight;
                Ride("tenant:up:"+floor+":"+n,n,new[]{P(5.5f,y,-78+n*.4f),P(1,y,-79.4f),P(1,y,side),P(-21.8f,y,side),P(-21,y,lane),P(x0,tread,lane),P(r0,tread,lane),P(r1,top,lane),P(x1,top,lane),P(-8,top-.1f,lane)},5,6,7);
                Ride("tenant:arrive:"+floor+":"+n,n+3,new[]{P(-8,top-.1f,back),P(x1,top,back),P(r1,top,back),P(r0,tread,back),P(x0,tread,back),P(-21,y,back),P(-21.8f,y,side),P(1,y,side),P(1,y,-79.4f),P(5.5f,y,-78+n*.4f)},1,2,3);
            }else{
                float lane=EscalatorDown(4)-.85f,low=tread-MallFloorHeight;
                Ride("tenant:leave:"+floor+":"+n,n,new[]{P(5.5f,y,-78+n*.4f),P(1,y,-79.4f),P(1,y,side),P(-7.4f,y,side),P(-7.4f,y,lane),P(x1,tread,lane),P(r1,tread,lane),P(r0,low,lane),P(x0,low,lane)},5,6,7);
            }
        }
        for(int n=0;n<Mathf.Min(10,busy);n++){
            bool east=n%2==0;var points=east?new[]{P(5.5f,y,-75.4f-n*.3f),P(13,y,-79.3f+n*.2f),P(27.5f,y,-79.3f+n*.2f),P(27.8f,y,-72.8f+n*.1f),P(17.5f,y,-72.8f+n*.1f),P(12.5f,y,-74.6f),P(5.5f,y,-75.4f-n*.3f)}:new[]{P(1,y,-98+n*.2f),P(-31,y,-98+n*.2f),P(-22.8f,y,-98+n*.2f),P(-22.8f,y,-79),P(-31,y,-79),P(1,y,-79.4f),P(1,y,-98+n*.2f)};
            Ride("tenant:stroll:"+floor+":"+n,n+1,points);
        }
    }
}
