using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;

public sealed partial class BusinessGameBridge
{
    void Plant(Transform parent, Vector3 at, float size = 1)
    {
        string item=Plants[Pick(at,3)];Real(parent,item,at,at.x*40,Even(size*(item=="plant_fiddle"?1:item=="plant_monstera"?1.2f:1.45f)),null,"Indoor foliage");
    }
    void ApplyRestaurantPaint(Transform root,BusinessProperty p)
    {
        if(p.kind is not ("restaurant" or "cafe"))return;
        foreach(var renderer in root.GetComponentsInChildren<MeshRenderer>()){
            var source=renderer.sharedMaterial;if(!source)continue;string name=source.name.ToLowerInvariant();
            string value=name.Contains("plaster")?p.wall:name.Contains("upholstery")||name.Contains("painted")?p.accent:null;
            if(string.IsNullOrEmpty(value)||!ColorUtility.TryParseHtmlString(value,out var color))continue;
            string key=source.name+value;if(!colorCache.TryGetValue(key,out var material)){material=new Material(source){color=color,enableInstancing=true};colorCache[key]=material;}renderer.sharedMaterial=material;
        }
    }
    void LobbyPeople(BusinessProperty p, HashSet<string> live)
    {
        foreach(var visitor in (frame.visitors??Array.Empty<BusinessVisitor>()).Take(8))
        {
            string id="visitor-lobby-"+visitor.id; live.Add(id); bool exists=people.ContainsKey(id); int row=Math.Abs(visitor.seed)%5;
            var actor=Actor(id,exists?people[id].transform.localPosition:new Vector3(0,.44f,-8),false,0,row,visitor.cast);
            actor.Follow(visitor.state,new[]{new Vector3(0,.44f,-8),new Vector3(0,.44f,0),new Vector3((row%2)*1.1f-.55f,.44f,2.7f-row*.6f)},visitor.state=="leaving",false);actor.vanishAtEnd=visitor.state=="leaving";
        }
        int service=frame.crew?.FirstOrDefault(c=>c.role=="service")?.count??0;
        for(int n=0;n<Math.Min(2,service);n++){string id="reception-"+n;live.Add(id);Actor(id,new Vector3(-1+n*2,.44f,6.1f),false,180,n,BusinessCast.Named(n==0?"clara":"alex"));}
    }
    void DecorateLobby(Transform root, BusinessProperty p)
    {
        bool hotel=p.kind=="hotel";
        Box(root,"Lobby runner",new(0,.46f,-2),new(4,.025f,10),ColorMat(hotel?"727F75":"9D8B76"));
        Box(root,"Reception feature panel",new(0,2.4f,9.75f),new(8,3.5f,.12f),wood);
        for(int n=-2;n<=2;n++)Box(root,"Reception bronze trim",new(n*1.5f,2.4f,9.65f),new(.045f,3.5f,.04f),ColorMat("C2AB78"));
        Box(root,"Lobby stone floor",new(0,.459f,0),new(21.8f,.016f,19.8f),ColorMat(hotel?"A79C8B":"A3A69C"));
        for(int n=0;n<14;n++)Box(root,"Lobby floor joint",new(-10.4f+n*1.6f,.468f,0),new(.03f,.008f,19.8f),ColorMat("857B6C"));for(int n=0;n<12;n++)Box(root,"Lobby floor joint",new(0,.468f,-8.8f+n*1.6f),new(21.8f,.008f,.03f),ColorMat("857B6C"));
        foreach(int side in new[]{-1,1}){
            Plant(root,new(side*9.6f,.46f,6.5f),1.3f);Plant(root,new(side*9.6f,.46f,-7),1.2f);
            Real(root,hotel?"rug0":"rug2",new(side*6,.47f,.8f),0,new(2,1,2.2f),null,"Lobby seating rug");Real(root,"coffeetable",new(side*6,.47f,.45f),0,new(1.3f,1,1.1f),null,"Lobby side table");Real(root,"coffeetable_dressing",new(side*6,.89f,.45f));
            foreach(int seat in new[]{-1,1})Real(root,"armchair",new(side*6+seat*.75f,.47f,-1.05f),180+seat*8,null,hotel?"B5734F":"7F8F78");
            Real(root,"floorlamp",new(side*7.7f,.46f,2.1f));Real(root,"console",new(side*3.2f,.46f,9.3f));Real(root,"flowers",new(side*3.2f,1.28f,9.3f),0,Even(1.2f));Real(root,"lamp",new(side*3.2f+.45f,1.28f,9.3f),0,Even(1.1f));
        }
        if(hotel)
        {
            Real(root,"keyrack",new(0,1.35f,9.55f),0,Even(1.3f),null,"Room key rack");
            Real(root,"trolley",new(8.6f,.46f,-3.2f),70,null,null,"Luggage storage");Real(root,"trolley",new(8.9f,.46f,-5),90,null,null,"Luggage storage");
            string[] cases={"405B6A","B5734F","3F6F5A","8E6F7B"};for(int n=0;n<4;n++)Real(root,"suitcase",new(9.6f-n%2*.5f,.46f,-1.6f+n*.35f),80+n*7,Even(1+n%2*.12f),cases[n],"Stored luggage");
            Real(root,"coffeestation",new(-9.9f,.46f,-4),-90,Even(1.15f),"3E6460","Coffee station");
        }
        else
        {
            Real(root,"mailboxes",new(-5.3f,.95f,9.5f),0,Even(1),null,"Resident mailbox");
            Real(root,"lockers",new(10.1f,.46f,-3),90,Even(1.05f),null,"Parcel lockers");Real(root,"parcel",new(9.7f,.46f,-4.6f),70,Even(1.3f));Real(root,"parcel",new(9.75f,.77f,-4.6f),100,Even(.9f));Real(root,"parcel",new(9.6f,.46f,-5.3f),110);
            Real(root,"coffeestation",new(-9.9f,.46f,-4),-90,Even(1.1f),"7F8F78","Resident coffee bar");Real(root,"bookcase",new(5.2f,.46f,9.5f),0,Even(1.1f));
            Label(root,"RESIDENT LOUNGE  /  PARCELS & MAIL",new(0,2.65f,9.5f),.34f);
        }
    }
    void DecorateHome(Transform room,string kind,string type,float width)
    {
        if(kind=="apartments")
        {
            Real(room,"table",new(.7f,.03f,-4.5f),0,new(.93f,1,1),null,"Dining table");
            foreach(int side in new[]{-1,1}){Real(room,"chair_wood",new(.7f+side*.92f,.03f,-4.5f),side*90,null,type=="penthouse"?"476C70":"C9A982","Dining chair seat");Real(room,"tablesetting",new(.7f+side*.42f,.78f,-4.5f),side*90);}
            Real(room,type=="penthouse"?"flowers":"fruitbowl",new(.7f,.78f,-4.5f),0,Even(type=="penthouse"?.75f:.95f));
            if(type=="twobed")Box(room,"Second bedroom divider",new(.65f,1.2f,1.6f),new(.12f,2.4f,3.4f),plaster);
            if(type=="penthouse"){Plant(room,new(width/2-.5f,0,2.2f),.8f);Box(room,"Penthouse stone island",new(.7f,.47f,-2.4f),new(.9f,.9f,1.5f),ColorMat("3E6460"));}
        }
        else if(type is "suite" or "business" or "premium")
        {
            Box(room,"Hospitality minibar",new(width/2-.5f,.6f,-4.8f),new(.8f,1.2f,.7f),wood);
            Box(room,"Suite room divider",new(-width/2+1,1.2f,-1.8f),new(1.8f,2.4f,.1f),wood);
            Box(room,"Laptop",new(-width/2+.65f,.92f,-3.4f),new(.7f,.04f,.5f),metal);
        }
    }
    void MallInterior(BusinessProperty p)
    {
        var live=new HashSet<string>();
        foreach(var v in (frame.visitors??Array.Empty<BusinessVisitor>()).Take(24))
        {
            if(v.unit>=0&&v.unit/4!=frame.floor)continue;
            string id="visitor-mall-"+v.id;live.Add(id);bool exists=people.ContainsKey(id);float z=(v.unit>=0?v.unit%2:Math.Abs(v.seed)%2)==0?-7f:7f,lane=v.seed%2==0?-3.3f:3.3f;
            var actor=Actor(id,exists?people[id].transform.localPosition:new Vector3(0,.44f,-13),false,0,v.seed,v.cast);
            actor.Follow(v.state,new[]{new Vector3(0,.44f,-13),new Vector3(lane,.44f,-13),new Vector3(lane,.44f,z)},v.state=="leaving",false);actor.vanishAtEnd=v.state=="leaving";
        }
        MallTenantPeople(p,live);
        RemovePeople(live);
        string key="mall:"+frame.floor+":"+string.Join(";",frame.units.Select(u=>u.index+u.type+u.tenant+u.occupied))+string.Join(",",frame.facilities??Array.Empty<string>());
        if(key==roomKey)return;roomKey=key;
        var old=interior.transform.Find("Mall fitout");if(old){old.name="Retired mall fitout";Destroy(old.gameObject);}var root=Group(interior.transform,"Mall fitout");
        string[] floorNames={"GRAND SHOPPING HALL","FAMILY & PLAY","FOOD COURT","LIFESTYLE & LEISURE","SKY DINING & GARDEN"};
        var pearl=plaster;var trim=ColorMat("A8834F");
        Box(root,"Galleria central aisle",new(0,.48f,0),new(7.5f,.06f,28),ColorMat("C8BDA9"));
        Label(root,floorNames[Math.Clamp(frame.floor,0,4)],new(0,3.1f,14.2f),.6f);
        for(int side=-1;side<=1;side+=2)for(int bay=0;bay<2;bay++)
        {
            int n=(side<0?0:2)+bay,index=frame.floor*4+n;var unit=frame.units.FirstOrDefault(u=>u.index==index);if(unit==null)continue;
            // The local -Z shop entrance must face the central shopping aisle.
            var shop=Group(root,"Lease unit "+index);shop.localPosition=new(side*8.05f,.44f,-7+bay*14);shop.localRotation=Quaternion.Euler(0,side<0?-90:90,0);shop.localScale=new(1,1,.88f);
            Box(shop,"Shop floor",new(0,.03f,0),new(8.5f,.04f,8.2f),wood);Box(shop,"Tenant partition",new(-4.25f,1.55f,0),new(.12f,3.1f,8.2f),pearl);Box(shop,"Bronze partition cap",new(-4.25f,3.13f,0),new(.2f,.08f,8.2f),trim);
            foreach(int edge in new[]{-1,1})Box(shop,"Storefront glass",new(edge*2.75f,1.4f,-4.2f),new(2.8f,2.8f,.055f),glass);
            Box(shop,"Tenant sign",new(0,3,-4.25f),new(8.4f,.65f,.12f),ColorMat(n%2==0?"395C5C":"81664D"));Box(shop,"Bronze sign trim",new(0,2.64f,-4.27f),new(8.5f,.08f,.18f),trim);
            foreach(int edge in new[]{-1,1})for(int post=0;post<2;post++)Box(shop,"Bronze shopfront post",new(edge*(1.35f+post*2.8f),1.35f,-4.22f),new(.1f,2.7f,.12f),trim);
            Label(shop,string.IsNullOrEmpty(unit.tenant)?"AVAILABLE / "+unit.type.ToUpperInvariant():unit.tenant,new(0,3,-4.34f),.34f);
            if(unit.occupied)ShopFitout(shop,unit.type);
            else {Box(shop,"Ready to lease counter",new(0,.7f,1.2f),new(4,1.4f,1.1f),wood);Label(shop,"READY FOR YOUR TENANT",new(0,1.6f,1),.32f);}
            Interaction(shop,new(0,1,0),new(8,2,8),"prices",index);
        }
        // Rest areas sit between access routes rather than across shop doors.
        foreach(int side in new[]{-1,1}){Plant(root,new(side*2.8f,.44f,11.5f),.85f);Sofa(root,new(0,.44f,side*10),side*90);}
        Box(root,"Lift core",new(0,1.9f,13.5f),new(3.4f,3,.7f),metal);Label(root,"LIFTS",new(0,3.1f,13),.3f);
        if(frame.facilities?.Contains("play")==true&&frame.floor==1)
        {
            Box(root,"Soft play mat",new(0,.52f,1),new(4,.08f,5),ColorMat("83A7A1"));
            Box(root,"Play tower",new(-1.1f,1.4f,1.5f),new(1.5f,1.7f,1.5f),ColorMat("D4A45C"));
            var slide=Box(root,"Children slide",new(.6f,1.15f,1.5f),new(2.6f,.15f,1.2f),ColorMat("BE7867"));slide.transform.localRotation=Quaternion.Euler(0,0,-25);
            for(int n=0;n<8;n++)Sphere(root,"Soft play ball",new(-1.5f+n%4,.7f,-1+n/4*.5f),new(.28f,.28f,.28f),ColorMat(n%2==0?"C7A755":"6D9A9A"));
        }
        if(frame.facilities?.Contains("foodcourt")==true&&frame.floor==2)for(int n=0;n<3;n++){var table=Instantiate(tablePrefab,root);table.transform.localPosition=new(0,0,-4+n*4);table.transform.localScale=Vector3.one*.8f;}
        if(frame.facilities?.Contains("cinema")==true&&frame.floor==3){Box(root,"Cinema screen",new(0,2,5),new(4,2.3f,.12f),ColorMat("304B68"));for(int n=0;n<2;n++)Sofa(root,new(0,.44f,1-n*2),0);}
        if(frame.facilities?.Contains("roofgarden")==true&&frame.floor==4)for(int n=0;n<4;n++)Plant(root,new(n%2==0?-2:2,.44f,-3+n*2),1.1f);
        MallTenantPeople(p,live);RemovePeople(live);
    }
}
