using System;
using System.Linq;
using UnityEngine;

public sealed class ElectronicsDisplay : MonoBehaviour
{
    public string productId;
    public TextMesh availability;
    public GameObject[] cartons;
}

public sealed partial class BusinessGameBridge
{
    static Vector3 ElectronicsBrowsePoint(int index,bool basket,string state)
    {
        if(state is "leaving" or "using")return new(0,.46f,-8.7f);
        if(basket)return new(4+index%3*.65f,.46f,-5.45f);
        return new(index%2==0?-2.25f:2.25f,.46f,-2.1f+(index/2%3)*4.1f);
    }
    void Electronics(Transform parent)
    {
        var root=Group(parent,"Electronics showroom");root.localPosition=Vector3.up*.46f;
        var white=ColorMat("C3C9C8");var ink=ColorMat("243C4A");var teal=ColorMat("287B86");
        Box(root,"Showroom floor",new(0,.01f,0),new(21.8f,.025f,19.7f),ColorMat("9FA5A2"));
        Box(root,"Central circulation",new(0,.03f,0),new(3.4f,.02f,19.4f),ColorMat("7F9896"));
        foreach(int side in new[]{-1,1}){
            Box(root,"Showroom side wall",new(side*10.9f,1.5f,0),new(.14f,3,19.8f),white);
            Box(root,"Wall base trim",new(side*10.8f,.13f,0),new(.06f,.22f,19.7f),ink);
        }
        Box(root,"Department backdrop",new(0,1.9f,9.7f),new(21.6f,3.8f,.12f),ink);
        Box(root,"Department accent",new(0,3.55f,9.6f),new(21.6f,.07f,.06f),teal);
        Label(root,"TECH & HOME",new(0,3,9.5f),.65f);
        Label(root,"TRY THE DISPLAY MODELS  /  ASK OUR TEAM",new(0,2.5f,9.5f),.23f);
        ShowroomZone(root,"TV & GAMING",new(-5.4f,0,6.5f),new(6,1.8f));
        ShowroomZone(root,"LAUNDRY & COOLING",new(5.5f,0,6.5f),new(6,1.8f));
        ShowroomZone(root,"PHONES & TABLETS",new(-5.4f,0,2),new(5.7f,1.5f),true);
        ShowroomZone(root,"COMPUTING & AUDIO",new(-5.4f,0,-2.4f),new(5.7f,1.5f),true);
        ShowroomZone(root,"SMALL APPLIANCES",new(5.5f,0,1.8f),new(5.7f,1.6f),true);
        ShowroomZone(root,"HOME CARE",new(5.5f,0,-2.5f),new(5.7f,1.6f));
        ElectronicsProduct(root,"tv","SMART TV",new(-6.4f,.18f,6.5f));
        ElectronicsProduct(root,"console","GAMES CONSOLE",new(-3.6f,.18f,6.4f));
        ElectronicsProduct(root,"washing_machine","WASHING MACHINE",new(4,.18f,6.5f));
        ElectronicsProduct(root,"fridge_appliance","REFRIGERATOR",new(6.5f,.18f,6.5f));
        ElectronicsProduct(root,"smartphone","MOBILE PHONES",new(-6.8f,.98f,2));
        ElectronicsProduct(root,"tablet","TABLETS",new(-4.1f,.98f,2));
        ElectronicsProduct(root,"laptop","LAPTOPS",new(-6.8f,.98f,-2.4f));
        ElectronicsProduct(root,"headphones","HEADPHONES",new(-4.1f,.98f,-2.4f));
        ElectronicsProduct(root,"microwave","MICROWAVE",new(3.8f,.98f,1.8f));
        ElectronicsProduct(root,"kettle","KETTLES",new(5.6f,.98f,1.8f));
        ElectronicsProduct(root,"toaster","TOASTERS",new(7.3f,.98f,1.8f));
        ElectronicsProduct(root,"vacuum","VACUUM CLEANER",new(5.5f,.18f,-2.5f));
        var desk=Group(root,"Advice and collection desk");desk.localPosition=new(5.3f,0,-7);
        Box(desk,"Counter",new(0,.49f,0),new(4.8f,.98f,1.3f),ink);
        Box(desk,"Timber counter top",new(0,1,0),new(4.95f,.08f,1.45f),wood);
        Box(desk,"Teal desk strip",new(0,.77f,-.66f),new(4.8f,.08f,.03f),teal);
        Label(desk,"ADVICE & COLLECTION",new(0,.45f,-.68f),.28f);
        Real(desk,"till",new(-1.4f,1.04f,0),0,Even(1.25f),null,"Service terminal");Real(desk,"paperbag",new(.9f,1.04f,.1f));Real(desk,"paperbag",new(1.25f,1.04f,-.05f),20,Even(1.15f));
        Plant(root,new(-9.6f,0,-8.6f),.9f);
        Box(root,"Floor directory",new(-5.6f,1,-7.5f),new(3.8f,1.9f,.13f),ink);
        Label(root,"LEVEL 2\nTECH & HOME\nGROCERIES DOWNSTAIRS",new(-5.6f,1,-7.59f),.26f);
        Interaction(root,new(5.3f,1,-6.8f),new(4.9f,2,1.5f),"inventory");
    }
    void ShowroomZone(Transform root,string name,Vector3 at,Vector2 size,bool counter=false)
    {
        var zone=Group(root,"Zone "+name);zone.localPosition=at;
        Box(zone,"Display plinth",new(0,counter?.46f:.08f,0),new(size.x,counter?.92f:.16f,size.y),ColorMat("C9CCC6"));
        Box(zone,"Timber display top",new(0,counter?.95f:.17f,0),new(size.x+.06f,.06f,size.y+.06f),wood);
        Box(zone,"Zone title panel",new(0,counter?.65f:.3f,-size.y/2-.055f),new(size.x,.4f,.06f),ColorMat("243C4A"));
        Label(zone,name,new(0,counter?.65f:.3f,-size.y/2-.095f),.23f);
    }
    void ElectronicsProduct(Transform root,string id,string title,Vector3 at)
    {
        var group=Group(root,"Display model "+id);group.localPosition=at;
        var dark=ColorMat("202B34");
        // Small devices are shown as a group, as on a real demonstration table.
        int copies=id is "smartphone" or "tablet" or "headphones" or "laptop"?3:id is "kettle" or "toaster" or "vacuum"?2:1;
        float size=id switch{"tv"=>1.2f,"console"=>1.3f,"smartphone"=>1.5f,"tablet"=>1.35f,"laptop"=>1.45f,"headphones"=>1.4f,"kettle" or "toaster"=>1.35f,_=>1.15f};float step=RealSize("tech_"+id).x*size+.14f;
        for(int n=0;n<copies;n++)Real(group,"tech_"+id,new((n-(copies-1)*.5f)*step,id=="tv"?.25f:0,0),0,Even(size));
        if(id=="tv")Box(group,"Television stand",new(0,.12f,0),new(1.7f,.24f,.5f),dark);
        // Demonstrators stay visible; their labels distinguish them from actual sale stock.
        var tag=Group(root,"Stock label "+id);tag.localPosition=new(at.x,at.y>.5f?.23f:.5f,at.z-1.03f);
        Box(tag,"Product information card",Vector3.zero,new(id is "kettle" or "toaster"?1.4f:1.9f,.43f,.035f),dark);
        Label(tag,title,new(0,.09f,-.03f),.13f);Label(tag,"DISPLAY ONLY",new(0,-.1f,-.03f),.12f);
        var bind=group.gameObject.AddComponent<ElectronicsDisplay>();bind.productId=id;bind.availability=tag.GetComponentsInChildren<TextMesh>().Last();
        bind.cartons=Array.Empty<GameObject>();
    }
    void UpdateElectronicsStock(Transform root,BusinessStock[] stock)
    {
        foreach(var display in root.GetComponentsInChildren<ElectronicsDisplay>()){
            var item=stock.FirstOrDefault(s=>s.id==display.productId);
            string status=item==null?"DISPLAY ONLY / NOT RANGED":item.quantity<=0?"OUT OF STOCK / DISPLAY ONLY":Mathf.FloorToInt(item.quantity)+" IN STOCK";
            if(display.availability.text!=status)display.availability.text=status;
            display.availability.color=item!=null&&item.quantity>0?new Color(.63f,.91f,.79f):new Color(1,.76f,.46f);
        }
    }
}
