using System.Linq;
using UnityEngine;

public sealed partial class BusinessGameBridge
{
    static Vector3 RoomResidentPoint(string kind,string type,bool sleeping)
    {
        // Coordinates are relative to the room floor, not the old generic sofa.
        if(sleeping)return new(type=="family"?-1.15f:-.7f,.61f,.45f);
        if(kind=="apartments")return new(.7f,0,-1);
        return type is "double" or "premium" or "suite"?new(1.85f,0,-.6f):new(0,0,-1.3f);
    }
    // This pack's bed length is its X axis. Size it after rotating into the room,
    // independently of the single/double mattress width; never shrink its length.
    void RoomBed(Transform room,Vector3 at,float width,bool dirty,string linen,bool luxury)
    {
        string item=width<1.4f?"bed_single":luxury?"bed_king":"bed_double";var size=RealSize(item);float across=width<1.4f?1.12f:luxury?1.95f:1.65f;
        var bed=Group(room,"Room bed");bed.localPosition=at;
        Real(bed,item,new(0,0,-.05f),0,new(width*(luxury?1.02f:1.05f)/size.x,luxury?.92f:1,1),dirty?"A59983":linen,"Bed model fit");
        if(dirty){Real(bed,"product_tea_towels",new(-.2f,.58f,-.3f),35,Even(1.6f));Real(bed,"dish_coffee",new(.25f,.58f,.1f),20);}
    }
    void GuestBed(Transform room,Vector3 at,float width,bool dirty,string linen,bool luxury=false)=>RoomBed(room,at,width,dirty,linen,luxury);
    void RoomTable(Transform room,string name,Vector3 at,float width,float depth,Material top,float height=.77f)
    {
        bool low=height<.6f,desk=name.Contains("desk"),turned=depth>width*1.05f;string item=low?top==plaster?"coffeetable_stone":"coffeetable":desk?"desk":"table";var size=RealSize(item);
        var table=Group(room,name);table.localPosition=at;
        Real(table,item,Vector3.zero,turned?90:0,new((turned?depth:width)/size.x,(height+.05f)/size.y,(turned?width:depth)/size.z));
        if(low&&!name.Contains("activity"))Real(table,"coffeetable_dressing",new(0,height+.05f,0),turned?90:0);
    }
    void RoomChair(Transform room,Vector3 at,float angle,string color,bool arms=false,string item=null)=>
        Real(room,item??(arms?"armchair":"chair"),at,angle,null,color,arms?"Lounge armchair":"Desk chair");

    void RoomSofa(Transform room,Vector3 at,float angle=0,string color="8D9784")=>Real(room,"sofa",at,angle,new(1.14f,1,1),color,"Room lounge sofa");

    void Nightstand(Transform room,Vector3 at,string color)=>Real(room,"nightstand",at,0,null,color,"Bedside cabinet");

    void RoomArt(Transform room,Vector3 at,string color,float size=1)=>
        Real(room,"art"+(color.Sum(c=>c)+Mathf.RoundToInt(Mathf.Abs(at.z)*3))%8,at,-90,Even(1.25f*size),null,"Artwork frame");

    void FurnishGuestRoom(Transform room,string kind,string type,float width,bool dirty)
    {
        bool home=kind=="apartments",luxury=type is "premium" or "suite" or "penthouse";
        string accent=type switch{"standard"=>"728B83","double"=>"406C82","family"=>"B67D53","business"=>"4C6176","premium"=>"7D616D","suite"=>"355E59","onebed"=>"687E91","twobed"=>"8F795A","penthouse"=>"355E59",_=>"859A8B"};
        var design=Group(room,"Design "+type);
        Real(design,"rug"+(luxury?1:type=="family"?0:type is "double" or "onebed"?3:type is "business" or "twobed"?1:2),new(type=="family"?0:-.6f,.04f,type is "suite" or "onebed" or "twobed" or "penthouse"?.75f:.45f),0,type=="family"?new(2.2f,1,2):type is "suite" or "onebed" or "twobed" or "penthouse"?new(luxury?1.75f:1.4f,1,1.55f):luxury?new(1.75f,1,2):new(1.4f,1,1.9f),null,"Bedroom rug");
        Box(design,"Bed feature wall",new(-.65f,1.3f,2.72f),new(width-1.3f,2.6f,.09f),ColorMat(accent));
        GuestBed(design,new(type=="family"?-1.15f:-.7f,0,1.4f),type is "standard" or "studio" or "family"?1.12f:luxury?1.95f:1.65f,dirty,accent,luxury);
        if(type=="family")GuestBed(design,new(1.15f,0,1.4f),1.12f,dirty,"688F92");
        if(type=="twobed")GuestBed(design,new(1.85f,0,1.4f),1.12f,dirty,"7D8D9B");
        Nightstand(design,new(type=="family"?0:-2.05f,0,2.05f),accent);
        if(type is "double" or "premium" or "suite")Nightstand(design,new(.65f,0,2.05f),accent);
        Real(design,"wardrobe",new(-width/2+.42f,.01f,4.7f),-90,new(1.15f,1,1),null,"Wardrobe");
        // Bathroom: basin on the side wall, toilet and shower along the back.
        Real(design,"vanity",new(width/2-.36f,.03f,4.3f),90,new(.9f,1,1),luxury?"3E4A48":accent);
        Real(design,"toilet",new(width/2-.62f,.04f,5.5f));Real(design,"shower",new(width/2-1.78f,.04f,5.4f));
        Real(design,"bathmat",new(width/2-1.78f,.04f,4.6f));Real(design,"towelrail",new(width/2-1.55f,.05f,3.56f),180);
        RoomArt(design,new(-width/2+.14f,1.8f,.5f),accent,luxury?1.2f:.8f);
        if(home){
            Real(design,"kitchen",new(width/2-.38f,.03f,-2.6f),90,null,type switch{"penthouse"=>"3E6460","onebed"=>"D3D9D4","twobed"=>"A9B79F",_=>"E9DDC8"},"Home kitchen units");
            Real(design,"tech_fridge_appliance",new(width/2-.45f,.03f,-4.65f),90,null,null,"Home fridge");
            RoomSofa(design,new(-2,0,-2.7f),-90,type=="penthouse"?"476C70":type=="onebed"?"758294":type=="twobed"?"97765A":"8D9784");
            if(type!="studio")Box(design,"Bedroom partition",new(-.6f,1.15f,-.15f),new(width-2.1f,2.3f,.12f),plaster);
            // Retain apartment-specific kitchen, dining and second-bedroom details.
            DecorateHome(design,kind,type,width);
            ApartmentCharacter(design,type,width);
            return;
        }
        if(type=="business"){
            RoomTable(design,"Executive work desk",new(-.4f,0,-3.8f),2.8f,1.1f,wood);
            RoomChair(design,new(-.4f,0,-2.75f),0,accent,false,"chair_office");
            Real(design,"tech_laptop",new(-.4f,.82f,-3.65f),180,Even(1.2f));Real(design,"lamp",new(-1.45f,.82f,-3.95f));
            Real(design,"bookstack",new(.65f,.82f,-3.85f),12,Even(1.2f));Real(design,"dish_coffee",new(.2f,.82f,-3.5f));
            RoomChair(design,new(1.5f,0,-1.8f),55,accent,true);
        }else if(type=="suite"){
            Box(design,"Suite bedroom divider",new(-.7f,1.1f,-.65f),new(3.2f,2.2f,.13f),wood);
            for(int n=0;n<5;n++)Box(design,"Suite brass divider inlay",new(-1.9f+n*.6f,1.1f,-.73f),new(.025f,2.1f,.02f),ColorMat("BEA66A"));
            Real(design,"rug2",new(-.3f,.04f,-3),0,new(2,1,2),null,"Suite lounge carpet");
            RoomSofa(design,new(-.7f,0,-1.65f),0,"C9BFAA");Real(design,"floorlamp",new(-2.35f,0,-1.5f));
            RoomTable(design,"Suite stone coffee table",new(-.7f,0,-3.1f),1.6f,.85f,plaster,.42f);
            RoomChair(design,new(1.6f,0,-3.1f),90,accent,true);
            Plant(design,new(-width/2+.45f,0,-5.4f),.8f);
        }else if(type=="family"){
            RoomSofa(design,new(-.8f,0,-3.8f),180,accent);
            RoomTable(design,"Family activity table",new(-.4f,0,-2.45f),1.3f,.85f,wood,.5f);
            Real(design,"blocks",new(-.65f,.55f,-2.4f),15,Even(1.5f));Real(design,"truck",new(-.2f,.55f,-2.55f),200,Even(1.4f));Real(design,"ringstack",new(.05f,.55f,-2.2f),0,Even(1.3f));
            Real(design,"dresser",new(width/2-.32f,0,-1.15f),90,new(1.15f,.95f,1),accent,"Family storage bench");Real(design,"bear",new(width/2-.32f,.78f,-1.45f),90,Even(1.5f));Real(design,"bookstack",new(width/2-.32f,.78f,-.9f),90,Even(1.2f));
        }else{
            RoomTable(design,luxury?"Vanity writing desk":"Writing desk",new(-1.85f,0,-3.65f),.85f,1.75f,wood);
            RoomChair(design,new(-1.05f,0,-3.65f),90,accent);Real(design,"lamp",new(-1.95f,.82f,-4.3f));Real(design,"menu",new(-1.95f,.82f,-3.1f),-90);Real(design,luxury?"flowers":"bookstack",new(-1.9f,.82f,-3.6f),90,Even(luxury?.8f:1.1f));
            if(type is "standard" or "double")Real(design,"tvunit",new(1.75f,0,-5.45f),180,null,accent,"Apartment media console");
            if(type=="standard")RoomChair(design,new(1.6f,0,-1.5f),25,accent,true);
            else{
                RoomSofa(design,new(.3f,0,-1.4f),0,luxury?"8E6F7B":"6F8FA0");
                RoomTable(design,"Lounge coffee table",new(.6f,0,-2.7f),1.15f,.65f,luxury?plaster:wood,.42f);
            }
        }
        if(type is "business" or "premium" or "suite"){
            Real(design,"minibar",new(width/2-.4f,0,-4.6f),90,new(1.4f,1,1),null,"Hospitality minibar");
        }
        if(luxury){
            RoomArt(design,new(-width/2+.14f,1.8f,-2),"B39B65",1.15f);
            Plant(design,new(-2,0,-5.15f),.65f);
            Box(design,"Gold room skirting",new(-width/2+.08f,.12f,0),new(.04f,.16f,11.6f),ColorMat("BAA371"));
        }
    }
}
