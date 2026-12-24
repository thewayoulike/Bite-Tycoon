using System.Linq;
using UnityEngine;
public sealed partial class BusinessGameBridge
{
 static string RestaurantLook(string type)=>type is "diner" or "fastfood"?"diner":type=="cafe"?"cafe":type=="japanese"?"japanese":"bistro";
 static string RestaurantInteriorLook(BusinessContents state,BusinessProperty property)=>state?.interiorStyle is "diner" or "cafe" or "bistro" or "japanese"?state.interiorStyle:RestaurantLook(string.IsNullOrEmpty(state?.restaurantType)?(property.kind=="cafe"?"cafe":"diner"):state.restaurantType);
 void RestaurantCharacter(Transform root,BusinessProperty property)
 {
  var state=property.id==frame.focus?frame:frame.frontages?.FirstOrDefault(f=>f.id==property.id);
  string look=RestaurantInteriorLook(state,property);
  string accent=look switch{"diner"=>"98514A","cafe"=>"64847B","japanese"=>"393F39",_=>"596A65"};
  var design=Group(root,"Restaurant style "+look);
  Box(design,"Dining floor finish",new(0,.48f,-.8f),new(16.8f,.02f,13.8f),ColorMat(look=="cafe"?"B9A084":look=="bistro"?"96775C":look=="japanese"?"797262":"DDD9C9"));
  if(look=="diner"){
   for(int x=0;x<14;x++)for(int z=0;z<11;z++)if((x+z)%2==0)Box(design,"Checkerboard tile",new(-7.8f+x*1.2f,.493f,-6.8f+z*1.2f),new(1.19f,.004f,1.19f),ColorMat("596366"));
  }else for(int n=0;n<28;n++)Box(design,"Dining timber joint",new(-8.1f+n*.6f,.493f,-.8f),new(.014f,.003f,13.7f),ColorMat(look=="japanese"?"514E43":"7D6955"));
  foreach(int side in new[]{-1,1}){
   Box(design,"Dining wall wainscot",new(side*8.27f,1.12f,-.8f),new(.055f,1.22f,13.6f),ColorMat(look=="diner"?"98514A":look=="cafe"?"C4B19A":look=="japanese"?"554D3D":"385956"));
   Box(design,"Wainscot capping",new(side*8.23f,1.75f,-.8f),new(.09f,.06f,13.6f),look=="diner"?metal:wood);
   if(look=="japanese")for(int panel=0;panel<6;panel++)Box(design,"Rice paper wall panel",new(side*8.25f,2.55f,-6+panel*2.1f),new(.04f,1.45f,1.8f),ColorMat("D6CFB6"));
  }
  foreach(var r in root.GetComponentsInChildren<MeshRenderer>()){
   string n=r.name.ToLowerInvariant();if(n.Contains("banquette")||n.Contains("upholstery seam"))r.sharedMaterial=ColorMat(accent);
   if(n is "espresso machine" or "espresso chrome top" or "coffee cup" or "saucepan" or "hob ring" or "pantry jar" or "jar lid"){r.enabled=false;r.gameObject.SetActive(false);continue;}
   if(n=="kitchen pass oak front")r.sharedMaterial=look=="diner"?ColorMat("C3C9C7"):wood;
   if(n=="kitchen tiled splashback")r.sharedMaterial=ColorMat(look=="japanese"?"565C53":look=="diner"?"8D5551":look=="bistro"?"596A65":"698F86");
  }
  // Working counter: coffee, cakes and till in front; cookers and prep behind.
  Real(design,"espresso",new(4.9f,1.67f,6.15f),0,Even(1.35f));Real(design,"grinder",new(3.95f,1.67f,6.15f),0,Even(1.3f));
  Real(design,"cakedisplay",new(2.5f,1.67f,6.05f),0,Even(1.25f));Real(design,"till",new(-.4f,1.67f,6.05f),0,Even(1.2f));Real(design,"paperbag",new(.75f,1.67f,6.1f),10,Even(1.1f));
  Real(design,look=="diner"?"dish_pie":"breadboard",new(-1.9f,1.67f,6),0,Even(1.3f));Real(design,"flowers",new(-3.1f,1.67f,6.1f),0,Even(1.05f));if(look!="cafe")Real(design,"tablesetting",new(-4.4f,1.67f,6),0,Even(1.2f));
  for(int n=0;n<2;n++)Real(design,"range",new(-1.95f+n*1.25f,.46f,8.72f),0,new(1.03f,1.27f,1));
  string[] jars={"product_honey","product_coffee","product_pasta_sauce","product_flour","product_olive_oil","product_tea","product_plates","product_jam","product_spice_mix"};
  for(int row=0;row<2;row++)for(int n=0;n<9;n++)Real(design,jars[(n+row*4)%9],new(4.1f+n*.37f,2.245f+row*.65f,9.3f),0,Even(1.45f),null,"Pantry shelf goods",false);
  Real(design,"product_tomatoes",new(1.3f,1.56f,8.85f),20,Even(1.4f));Real(design,"product_lettuce",new(1.85f,1.56f,8.9f),0,Even(1.4f));Real(design,"pot",new(2.6f,1.56f,8.95f),0,Even(1.4f));Real(design,"product_plates",new(3.3f,1.56f,8.9f),0,Even(1.4f));Real(design,"tech_microwave",new(4.4f,1.56f,9),0,Even(1.3f));Real(design,"tech_toaster",new(5.4f,1.56f,8.95f),0,Even(1.3f));
  Real(design,"product_peppers",new(-3.7f,1.56f,8.9f),0,Even(1.4f));Real(design,"product_onions",new(-4.2f,1.56f,8.8f),0,Even(1.4f));Real(design,"breadboard",new(-5,1.56f,8.85f),0,Even(1.25f));Real(design,"tech_kettle",new(-5.9f,1.56f,8.95f),0,Even(1.3f));
  if(look=="diner"){
   Box(design,"Diner illuminated sign",new(0,2.9f,9.5f),new(5,.9f,.1f),ColorMat("963E3A"));Label(design,"ALL DAY DINER",new(0,2.9f,9.4f),.4f);
   for(int n=-2;n<=2;n++)Box(design,"Chrome counter panel",new(n*2.5f,1.05f,5.48f),new(2.3f,.85f,.03f),ColorMat("B3BFC0"));
  }else if(look=="cafe"){
   Label(design,"COFFEE / BAKES / GOOD COMPANY",new(0,3,9.5f),.32f);
   for(int n=0;n<5;n++)Real(design,"coffeebag"+n%3,new(-6.2f+n*.27f,1.67f,6.1f),0,Even(1.55f),null,"Cafe coffee bag");
   foreach(int side in new[]{-1,1})Plant(design,new(side*8,.44f,4.1f),.85f);
  }else if(look=="japanese"){
   for(int side=-1;side<=1;side+=2)for(int n=0;n<10;n++)Box(design,"Timber wall slat",new(side*8.3f,2,-6+n*1.05f),new(.1f,2.8f,.06f),wood);
   for(int n=-2;n<=2;n++){Real(design,"lantern",new(n*2.8f,2.85f,4.8f),0,Even(1.25f),null,"Paper lantern");}
   Label(design,"SEASONAL KITCHEN",new(0,3,9.5f),.35f);
  }else{
   Label(design,"THE BISTRO / SEASONAL DINING",new(0,3,9.5f),.32f);
   for(int n=-2;n<=2;n++){Box(design,"Wine display shelf",new(n*2.7f,2.55f,9.35f),new(2.1f,.07f,.32f),wood);for(int k=0;k<7;k++)Real(design,k%3==2?"wineglass":k%2==0?"wine_red":"wine_white",new(n*2.7f-.84f+k*.28f,2.585f,9.35f),0,Even(1.55f),null,"Wine bottle");}
  }
 }
}
