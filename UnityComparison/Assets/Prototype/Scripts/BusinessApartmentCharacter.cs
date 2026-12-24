using UnityEngine;
public sealed partial class BusinessGameBridge
{
    void ApartmentCharacter(Transform room,string type,float width)
    {
        bool luxury=type=="penthouse",family=type=="twobed";
        var oak=ColorMat(luxury?"8C7459":family?"A07F5B":type=="onebed"?"9F8B6E":"AE9370");
        Box(room,"Residential timber floor",new(0,.021f,0),new(width-.2f,.025f,11.8f),oak);
        for(int n=0;n<23;n++)Box(room,"Floorboard joint",new(0,.035f,-5.7f+n*.5f),new(width-.2f,.002f,.012f),ColorMat("978873"));
        Real(room,"rug"+(luxury?1:family?0:type=="onebed"?2:3),new(-1.4f,.038f,-2.7f),90,new(1.5f,1,2),null,"Living room woven rug");
        RoomTable(room,"Apartment lounge coffee table",new(-.65f,0,-2.7f),.85f,1.1f,luxury?plaster:wood,.43f);
        Real(room,"floorlamp",new(-width/2+.4f,.03f,-4.05f+.1f));
        RoomArt(room,new(-width/2+.14f,1.6f,-3.3f),family?"CF9F58":luxury?"B59B63":"6B929A",luxury?1.4f:1);
        Real(room,"coats",new(-width/2+.09f,1.65f,-5),-90,null,null,"Entry coat rail");
        foreach(int side in new[]{-1,1})Real(room,"product_slippers",new(-width/2+.3f,.04f,-5+side*.18f),-90,Even(1.05f));
        if(type=="studio"){
            Box(room,"Studio floating shelf",new(-width/2+.25f,1.45f,1.7f),new(.35f,.04f,1.15f),wood);
            Real(room,"bookstack",new(-width/2+.26f,1.47f,1.4f),-90,Even(1.2f));Real(room,"cactus",new(-width/2+.26f,1.47f,1.75f),0,Even(1.3f));Real(room,"vase",new(-width/2+.26f,1.47f,2.05f),0,Even(1.2f));
            Label(room,"STUDIO / COMPACT LIVING",new(0,2.8f,5.85f),.25f);
        }else if(type=="onebed"){
            Real(room,"bookcase",new(-width/2+.26f,.03f,-.85f),-90,null,null,"Reading wall shelf");
        }else if(family){
            for(int n=0;n<2;n++)Real(room,n==0?"art6":"art2",new(-width/2+.09f,1.65f,-1.7f+n*.75f),-90,Even(.8f),null,"Family drawing");
            Real(room,"bear",new(-2,.52f,-3.3f),-90,Even(1.3f));Real(room,"truck",new(-1.6f,.05f,-1.2f),40,Even(1.4f));Real(room,"blocks",new(-1.1f,.05f,-1.05f),-20,Even(1.3f));
        }else if(luxury){
            Box(room,"Penthouse island stone top",new(.7f,.94f,-2.4f),new(1.05f,.06f,1.68f),ColorMat("E6E2D6"));
            Real(room,"fruitbowl",new(.75f,.97f,-2.1f),0,Even(1.2f));Real(room,"wine_red",new(.6f,.97f,-2.8f));foreach(int side in new[]{-1,1})Real(room,"wineglass",new(.85f,.97f,-2.8f+side*.12f));
            foreach(int side in new[]{-1,1})Real(room,"stool",new(1.45f,.03f,-2.4f+side*.42f),0,null,"C9A56C");
            for(int n=0;n<6;n++)Box(room,"Walnut feature slat",new(-width/2+.13f,1.5f,.1f+n*.24f),new(.09f,2.7f,.09f),wood);
            Plant(room,new(-2.8f,0,5.5f),.6f);
        }
    }
}
