using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;

// Realistic furniture, food and products modelled in Blender (tools/build-interior-items.py).
// Items stand on y = 0 in real metres and face local -Z; "tint" surfaces take the room's colour.
public sealed partial class BusinessGameBridge
{
    public GameObject interiorItems;
    Dictionary<string,Transform> realSources;readonly Dictionary<string,Material> realTints=new();readonly Dictionary<string,Vector3> realSizes=new();
    Transform RealSource(string item)
    {
        realSources??=interiorItems?interiorItems.transform.Cast<Transform>().ToDictionary(t=>t.name):new();
        return realSources.TryGetValue(item,out var source)?source:null;
    }
    Vector3 RealSize(string item)
    {
        if(realSizes.TryGetValue(item,out var size))return size;
        var source=RealSource(item);var b=source.GetComponentsInChildren<MeshFilter>(true).Select(f=>f.sharedMesh.bounds).Aggregate((a,c)=>{a.Encapsulate(c);return a;});
        return realSizes[item]=b.size;
    }
    void TintReal(Transform root,string hex)
    {
        foreach(var r in root.GetComponentsInChildren<MeshRenderer>(true))if(r.name=="Real tint"){
            if(!realTints.TryGetValue(hex,out var m)){m=new Material(r.sharedMaterial){name="Interior tint "+hex};ColorUtility.TryParseHtmlString("#"+hex.TrimStart('#'),out var color);m.SetColor("_BaseColor",color);realTints[hex]=m;}
            r.sharedMaterial=m;
        }
    }
    Transform Real(Transform parent,string item,Vector3 at,float angle=0,Vector3? scale=null,string tint=null,string name=null,bool shadow=true)
    {
        var source=RealSource(item);if(!source){Debug.LogError("Interior item missing: "+item);return Group(parent,name??item);}
        var root=Group(parent,name??"Real "+item);root.localPosition=at;root.localRotation=Quaternion.Euler(0,angle,0);
        var model=Instantiate(source,root);model.name="Real model";model.localPosition=Vector3.zero;model.localRotation=Quaternion.identity;model.localScale=scale??Vector3.one;
        if(tint!=null)TintReal(model,tint);
        if(!shadow)foreach(var r in model.GetComponentsInChildren<MeshRenderer>())r.shadowCastingMode=UnityEngine.Rendering.ShadowCastingMode.Off;
        return root;
    }
    static Vector3 Even(float s)=>new(s,s,s);
    // Detailed models already share one mesh each; merging copies of them would only cost memory.
    static void BatchFixed(GameObject root)
    {
        var parts=root.GetComponentsInChildren<MeshRenderer>().Where(r=>!r.name.StartsWith("Real ")).Select(r=>r.gameObject).ToArray();
        if(parts.Length>0)StaticBatchingUtility.Combine(parts,root);
    }
    static readonly string[] Plants={"plant_fiddle","plant_monstera","plant_snake"};
    static int Pick(Vector3 at,int count)=>Mathf.Abs(Mathf.RoundToInt(at.x*7+at.z*13))%count;

    static string DishModel(BusinessMeal meal)
    {
        var parts=meal.ingredients??Array.Empty<string>();bool Has(params string[] ids)=>ids.Any(i=>parts.Contains(i));
        return "dish_"+((meal.kind??"plate") switch{
            "burger"=>Has("chicken","fish")?"burger_chicken":"burger",
            "pizza"=>Has("beef","sausage","chicken","lamb")?"pizza_meat":"pizza",
            "sushi"=>Has("avocado")?"sushi_avocado":"sushi",
            "sandwich"=>Has("avocado")?"sandwich_green":"sandwich",
            "soup"=>Has("tomato","tomatoes")?"soup":Has("cream","milk","potatoes","mushrooms")?"soup_cream":"soup_green",
            "pasta"=>Has("tomato","tomatoes")?"pasta":"pasta_cream",
            "bowl"=>Has("noodles","pasta")?"bowl_noodle":Has("curry","curry_paste","coconut_milk","spice_mix")?"bowl_curry":"bowl",
            "dessert"=>Has("chocolate")?"dessert_chocolate":"dessert",
            "cake"=>Has("chocolate")?"cake_chocolate":"cake",
            "croissant"=>Has("chocolate")?"croissant_chocolate":"croissant",
            "coffee"=>Has("tea")?"tea":Has("chocolate")?"chocolate":Has("milk")?"coffee_milk":"coffee",
            "drink"=>Has("lemon","lemons")?"drink_lemon":Has("orange","oranges")?"drink_orange":Has("soda_syrup")?"drink_cola":"drink_berry",
            var k when k is "fries" or "hotdog" or "pie" or "pancakes" or "steak" or "fish" or "chicken" or "salad"=>k,_=>"plate"});
    }
    void ShelfModel(Transform facing,BusinessStock item,Vector3 at)
    {
        bool fresh=item.category=="Produce"||RealSource("facing_"+item.id)==null&&RealSource("product_"+item.id)!=null;
        string key=(fresh?"product_":"facing_")+item.id;if(!RealSource(key))key="facing_cereal";
        var size=RealSize(key);float k=1,turn=0;
        if(fresh)k=Mathf.Min(.31f/size.x,.31f/size.z,1.7f);
        else if(at.z>7)k=.8f; // Chilled shelves face the shop and are closer together.
        else{
            // Aisle shelves: the label faces the customer on that side of the gondola.
            float x=at.x+7.3f,near=x-Mathf.Round(x/6.1f)*6.1f;if(Mathf.Abs(near)>.6f){x-=12;near=x-Mathf.Round(x/6.1f)*6.1f;}turn=near>0?-90:90;k=1.12f;
        }
        Real(facing,key,Vector3.zero,turn,Even(k),null,item.name??item.id,false);
    }
    // ---- shops in the mall
    void ShopFitout(Transform root,string kind,bool low=false)
    {
        float wide=Mathf.Max(.1f,root.localScale.x),half=4.15f*wide;
        string tone=kind switch{"barber"=>"47777B","beauty"=>"B98FA0","fashion"=>"846F87","pharmacy"=>"427F6B","grocer"=>"748952","electronics"=>"3E6582","toys"=>"D4A75D","florist"=>"8E9F7C","sports"=>"3F6F8C","books"=>"5D6B58","dessert"=>"C98B96","bakery"=>"B08455","cafe"=>"5F7F76","restaurant"=>"8A4A3C",_=>"987956"};
        bool warm=kind is "cafe" or "restaurant" or "books" or "bakery" or "home" or "barber";
        Box(root,"Tenant floor finish",new(0,.015f,0),new(8.3f,.03f,8),ColorMat(warm?"A07F5A":"B5B3A8"));
        if(warm)for(int n=0;n<13;n++)Box(root,"Shop floorboard joint",new(-3.9f+n*.65f,.032f,0),new(.014f,.004f,8),ColorMat("8E6F4C"));
        Box(root,"Tenant feature wall",new(0,low?.6f:1.6f,3.95f),new(8.3f,low?1.2f:3.2f,.08f),ColorMat(tone));
        if(!low)Label(root,kind.ToUpperInvariant(),new(.2f,2.75f,3.87f),.36f);
        // x is in real metres from the middle of the shop, so narrower units never squash their stock.
        Transform Put(string item,float x,float z,float angle=0,string tint=null,float s=1,float y=.03f,string name=null)
        {
            var t=Real(root,item,new(x/wide,y,z),angle,Even(s),tint,name);bool side=Mathf.Abs(Mathf.Sin(angle*Mathf.Deg2Rad))>.7f;
            t.localScale=side?new(1,1,1/wide):new(1/wide,1,1);return t;
        }
        void Wall(string item,float width,float from,float to,string tint=null,float z=3.68f)
        {
            int n=Mathf.Max(1,Mathf.FloorToInt((to-from+.05f)/width));float step=(to-from)/n;for(int i=0;i<n;i++)Put(item,from+step*(i+.5f),z,0,tint);
        }
        void Sides(string item,float depth,string tint,params float[] at){foreach(float z in at){Put(item,-half+depth,z,-90,tint);if(z<1)Put(item,half-depth,z,90,tint);}}
        // Two units back to back, leaving the walk down the middle clear.
        void Island(string item,float x,float z){Put(item,x-.21f,z,90);Put(item,x+.21f,z,-90);}
        void Tables(string[] food,string cloth)
        {
            for(int n=0;n<4;n++){
                float x=(n%2==0?-1:1)*(half-1.35f),z=n<2?-2.75f:-.45f;if(n==3&&kind!="restaurant")continue;
                Put("table_square",x,z,0,null,1,.03f,"Tenant dining table");Put("chair_wood",x-.72f,z,-90,cloth);Put("chair_wood",x+.72f,z,90,cloth);
                Put(food[n%food.Length],x-.17f,z,0,null,.85f,.79f);Put(n%2==0?"dish_coffee_milk":"dish_drink_orange",x+.2f,z+.12f,0,null,1,.79f);
            }
        }
        if(kind is not ("barber"))Put("checkout",half-1.3f,2.5f,0,tone,1,.03f,"Tenant checkout");
        switch(kind){
            case "cafe":
                Put("cakecase",-half+1.15f,2.3f,0,tone);Put("coffeestation",-half+1.1f,3.55f,0,tone);Put("menu",half-2.05f,2.35f,0,null,1.4f,.98f);Put("coffeebag0",half-1.9f,3.4f);
                Tables(new[]{"dish_cake","dish_croissant","dish_sandwich"},tone);Put("plant_fiddle",half-.45f,.7f);Put("plant_monstera",-half+.6f,.95f,0,null,.8f);break;
            case "restaurant":
                Put("range",-half+.85f,3.45f);Put("pantry",-half+2.35f,3.65f);Put("cakedisplay",-half+1.2f,2.25f,0,null,1,.95f);
                Box(root,"Kitchen pass",new((-half+1.3f)/wide,.48f,2.25f),new(2.3f/wide,.9f,.6f),wood);
                Tables(new[]{"dish_steak","dish_burger","dish_pizza","dish_fish"},tone);Put("plant_fiddle",half-.45f,.95f);break;
            case "bakery":
                Wall("breadrack",1.56f,-half+.15f,half-2.7f);Put("cakecase",-half+1.15f,2.1f,0,tone);Put("breadboard",half-1.8f,2.35f,0,null,.9f,.98f);
                Tables(new[]{"dish_croissant","dish_cake","dish_pie"},tone);break;
            case "dessert":
                Put("icecream",-half+1.15f,2.3f,0,tone);Put("coffeestation",-half+1.1f,3.55f,0,tone);Put("cakedisplay",half-1.7f,3.6f,0,null,1,.9f);Box(root,"Dessert back counter",new((half-1.7f)/wide,.46f,3.6f),new(1.5f/wide,.88f,.55f),whiteMaterial());
                Tables(new[]{"dish_dessert","dish_dessert_chocolate","dish_cake_chocolate"},tone);Put("plant_monstera",half-.6f,.9f,0,null,.8f);break;
            case "barber":case "beauty":
                int stations=half>3.7f?3:2;for(int n=0;n<stations;n++){float x=-half+1+n*1.75f;Put("salonstation",x,3.62f,0,tone);Put("chair_barber",x,2.35f,180,tone);}
                Put("sofa_two",-half+.55f,-2.1f,-90,tone);Put("coffeetable",-half+1.75f,-2.1f,90);Put("coffeetable_dressing",-half+1.75f,-2.1f,90,null,1,.45f);Put("plant_snake",-half+.45f,-.8f,0,null,1.2f);
                if(kind=="beauty"){Put("beautyshelf",half-.25f,-2.2f,90);Put("beautyshelf",half-.25f,-.55f,90);Put("flowers",half-1.9f,2.5f,0,null,1,.98f);}
                else{Put("checkout",half-1.15f,-1.2f,90,tone,1,.03f,"Tenant checkout");Put("barberpole",-half+.35f,-3.55f,0,null,1.5f,.6f);Put("beautyshelf",half-.25f,1.2f,90);}
                break;
            case "fashion":
                Wall("shoewall",1.72f,-half+.1f,half-2.65f,"D9CCD2");Sides("clothesrail",.5f,null,-2.4f,-.5f,1.4f);
                Put("foldtable",-1.55f,-1.2f,90);Put("mannequin_dress",1.5f,-2.7f,-20);Put("mannequin",1.55f,-.7f,-15);Put("mannequin_dress",-1.6f,1.3f,15);break;
            case "sports":
                Wall("shoewall",1.72f,-half+.1f,half-2.65f,"3F6F8C");Put("ballrack",-half+.35f,-2.5f,-90);Put("ballrack",-half+.35f,-.9f,-90);Put("dumbbells",-half+.35f,.8f,-90);
                Put("clothesrail",half-.5f,-2.4f,90);Put("clothesrail",half-.5f,-.6f,90);Put("mannequin_sport",1.5f,-2.9f,-15);Put("mannequin_sport",-1.7f,1.5f,20);Put("treadmill",-1.55f,-1.5f,180);Put("bike",1.45f,-.7f,180);
                for(int n=0;n<3;n++)Real(root,"racket",new((half-.12f)/wide,1.25f,.4f+n*.4f),90,Even(1.15f));break;
            case "home":
                Put("rug0",-half+1.7f,-.9f,90,null,1.35f);Put("sofa",-half+.65f,-.9f,-90,"5F7F86");Put("coffeetable",-half+1.95f,-.9f,90);Put("coffeetable_dressing",-half+1.95f,-.9f,90,null,1,.45f);Put("floorlamp",-half+.4f,.65f);
                Put("armchair",-half+1.6f,-2.85f,180,"C28A5A");Put("bookcase",-half+.65f,3.7f);Put("dresser",-half+1.95f,3.6f,0,"E4DCCB");Put("lamp",-half+1.65f,3.55f,0,null,1,.86f);Put("vase",-half+2.3f,3.55f,0,null,1.3f,.86f);
                Put("table",half-1.2f,-1.6f,90);Put("chair_wood",half-1.95f,-1.9f,-90,"C28A5A");Put("chair_wood",half-1.95f,-1.3f,-90,"C28A5A");Put("chair_wood",half-.45f,-1.6f,90,"C28A5A");Put("tablesetting",half-1.4f,-1.85f,-90,null,1,.78f);Put("flowers",half-1.15f,-1.3f,0,null,.9f,.78f);Put("plant_fiddle",half-.5f,.6f);break;
            case "electronics":
                for(int n=0;n<2;n++){float x=-half+1+n*1.75f;Put("tvunit",x,3.55f,0,"39424A");}
                foreach(int side in new[]{-1,1})for(int n=0;n<2;n++){
                    float x=side*(half-1.1f),z=-2.6f+n*1.9f;Put("table",x,z,0);string a=side<0?n==0?"tech_smartphone":"tech_tablet":n==0?"tech_laptop":"tech_headphones";
                    foreach(int q in new[]{-1,1})Put(a,x+q*.36f,z,0,null,1.15f,.78f);
                }
                Put("tech_washing_machine",-half+.45f,1.3f,-90);Put("tech_fridge_appliance",half-.5f,1f,90);Put("tech_console",-half+1.9f,1.1f,0,null,1.2f,.78f);Put("table_square",-half+1.9f,1.1f);break;
            case "pharmacy":case "books":case "toys":case "grocer":
                string shelf=kind=="pharmacy"?"pharmacyshelf":kind=="books"?"bookshop":kind=="toys"?"toyshelf":"groceryshelf";
                Wall(shelf,1.76f,-half+.1f,half-2.65f);
                if(kind=="grocer"){Sides(shelf,.27f,null,.3f);Put("crates",-half+1.0f,-2.3f,-90);Put("crates",half-1.0f,-2.3f,90);Put("trolley_shop",-half+.75f,2.1f,-60);Island(shelf,-1.5f,.35f);Island(shelf,1.5f,.35f);}
                else Sides(shelf,.27f,null,-2.4f,-.6f,1.2f);
                if(kind=="pharmacy"){if(!low){Box(root,"Pharmacy cross",new(-1.4f,2.75f,3.85f),new(.2f/wide,.6f,.06f),ColorMat("C8E6CF"));Box(root,"Pharmacy cross bar",new(-1.4f,2.75f,3.84f),new(.6f/wide,.2f,.06f),ColorMat("C8E6CF"));}Island("beautyshelf",-1.55f,-1.4f);Island(shelf,-1.55f,.4f);Put("chair",1.7f,-2.6f,-60,tone);}
                else if(kind=="books"){Put("table",-1.65f,-1.4f,90);for(int n=0;n<5;n++)Put("bookstack",-1.65f+(n%2-.5f)*.32f,-1.9f+n*.25f,n*180,null,1,.78f);Put("armchair",1.6f,-.5f,40,"7A5A46");Put("lamp",1.62f,-1.4f,0,null,1,.78f);Put("table_square",1.62f,-1.5f,0,null,.75f);}
                else if(kind=="toys"){Put("bear",-1.55f,-2.9f,160,null,3.4f);Island(shelf,-1.5f,-.9f);Put("table_square",1.55f,-1.4f,0,null,.9f);Put("ringstack",1.35f,-1.3f,0,null,1.3f,.71f);Put("truck",1.65f,-1.55f,20,null,1.4f,.71f);Put("blocks",1.7f,-1.2f,0,null,1.3f,.71f);Put("duck",-1.5f,.85f,30,null,3);}
                break;
            case "florist":
                Put("florist",-half+1.05f,3.35f);Put("florist",-half+.6f,-.2f,-90);Put("florist",-half+.6f,-2.3f,-90);Put("florist",half-.6f,-2.2f,90);
                Put("plant_monstera",half-.7f,-.3f);Put("plant_fiddle",half-.5f,.9f);Put("plant_snake",-half+2.35f,3.5f,0,null,1.2f);Put("bouquet",half-1.85f,2.4f,0,null,1.2f,.98f);
                Put("table_square",-1.4f,1.1f);Put("cactus",-1.6f,1,0,null,1.5f,.78f);Put("cactus",-1.25f,1.2f,40,null,1.3f,.78f);Put("vase",-1.4f,1.35f,0,null,1.4f,.78f);break;
            default:
                Wall("groceryshelf",1.76f,-half+.1f,half-2.65f);Sides("beautyshelf",.27f,null,-2.2f,-.4f);Put("foldtable",-1.6f,-1.2f,90);Put("gifts",1.6f,-1.2f,0,null,1,.78f);Put("table_square",1.6f,-1.2f);break;
        }
    }
    Material whiteMaterial()=>ColorMat("E4E3D9");
}
