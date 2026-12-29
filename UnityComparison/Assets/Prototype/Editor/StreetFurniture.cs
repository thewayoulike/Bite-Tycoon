using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEngine;
using Object=UnityEngine.Object;

/// Takes the plain boxes that stood for benches, bins, lamps, hedges and beds out of the old city meshes
/// and stands a real model (tools/street_kit.py) in each place. Run by CityDistricts.Apply.
public static class StreetFurniture
{
 const string Note="Assets/ComparisonPrepared/Districts/street-items.json",Folder="Assets/ComparisonPrepared/Districts/",Art="Assets/Prototype/Art/CityLook/";
 [Serializable] sealed class Spot{public string kind,owner;public float x,y,z,turn;}
 [Serializable] sealed class Spots{public List<Spot> items=new();}
 // A plain box found in a merged mesh: sizes along, across and up.
 struct Block{public int first;public Vector3 at,along;public float length,width,height;}
 static readonly (string kind,float near,float middle,float far)[] Kinds={("RoadLamp",45,130,420),("TownLamp",40,110,360),("SeafrontLamp",45,130,420),("LitterBin",28,75,190),("ParkBench",28,75,210),("LongBench",30,80,230),("GardenHedge",30,85,300),("FlowerBed",28,80,260),("FlowerTub",24,70,200),("TreePit",20,70,220),("BusShelter",45,120,330),("Mailbox",25,70,170),("WheelieBin",25,70,170),("DoorstepPot",24,65,170)};

 internal static GameObject Signal(){
  var body=CityDistricts.Prop("TrafficSignal","f1f0e9",0);var root=new GameObject("Traffic signal body");body.SetParent(root.transform,false);
  var saved=PrefabUtility.SaveAsPrefabAsset(root,Art+"Prepared/TrafficSignal.prefab");Object.DestroyImmediate(root);return saved;
 }
 // Walks that led through the petrol pumps, a lawn or the mall's flower boxes.
 static void Reroute(SharedCityData data){
  bool Is(SharedWalk w,float x,float z,float bx,float bz)=>Mathf.Abs(w.start.x-x)+Mathf.Abs(w.start.z-z)+Mathf.Abs(w.end.x-bx)+Mathf.Abs(w.end.z-bz)<.5f;
  data.pedestrians=data.pedestrians.Where(w=>!Is(w,68,66.3f,82,66.3f)&&!Is(w,68,191.3f,82,191.3f)&&!Is(w,-8,-59.9f,-1.8f,-59.9f)).ToArray();
  foreach(var w in data.pedestrians)if(Is(w,-33.9f,-105,-33.9f,-70)){w.start.x=w.end.x=-32.8f;}
 }
 internal static string Apply(Transform city,SharedCityData data){
  Reroute(data);
  var spots=File.Exists(Note)?JsonUtility.FromJson<Spots>(File.ReadAllText(Note)):new Spots();int known=spots.items.Count;
  foreach(var filter in city.GetComponentsInChildren<MeshFilter>(true)){
   if(!filter.sharedMesh)continue;string n=filter.name;bool district=n.StartsWith("Market district ")||n.StartsWith("Original district "),front=n.StartsWith("Seabright Waterfront ")&&!n.EndsWith(" stone"),home=n.StartsWith("cedar-homes-")||n.StartsWith("north-homes");
   if(!district&&!front&&!home&&n!="Outer roads details")continue;
   if(filter.transform.localToWorldMatrix!=Matrix4x4.identity)throw new InvalidOperationException("Moved city mesh: "+n);
   var p=filter.sharedMesh.vertices;var tri=filter.sharedMesh.triangles;var drop=new bool[tri.Length/3];var found=new List<Spot>();
   if(front)for(int t=0;t<drop.Length;t++){
    var c=(p[tri[t*3]]+p[tri[t*3+1]]+p[tri[t*3+2]])/3;
    // The seafront row of benches, bins and lamps, and the lighthouse above its round stone base.
    drop[t]=Mathf.Abs(c.x)<232&&c.z>285.3f&&c.z<286.8f||(c.x-174)*(c.x-174)+(c.z-374)*(c.z-374)<25&&c.y>.9f;
   }
   else{
    var blocks=Blocks(p,tri);var backs=blocks.Where(b=>Near(b.width,.1f,.04f)&&(Near(b.height,.65f,.03f)&&Near(b.length,1.8f,.16f)||Near(b.height,.5f,.03f)&&Near(b.length,1.7f,.12f))).ToArray();
    void Take(Block b){for(int i=0;i<12;i++)drop[b.first+i]=true;}
    void Add(string kind,Block b,float y,float turn=0){Take(b);found.Add(new Spot{kind=kind,owner=n,x=b.at.x,y=y,z=b.at.z,turn=turn});}
    foreach(var b in blocks){
     float along=-Mathf.Atan2(b.along.z,b.along.x)*Mathf.Rad2Deg;
     if(district&&n.EndsWith(" solid")){
      if(Near(b.height,3.3f,.06f)&&b.length<.3f)Add("TownLamp",b,.2f);
      else if(Near(b.height,.8f,.03f)&&Near(b.length,.6f,.25f)&&Near(b.width,.5f,.2f)&&Near(b.at.y,.55f,.05f))Add("LitterBin",b,.2f,b.at.x*37%360);
      else if(Near(b.height,.18f,.02f)&&Near(b.length,2.1f,.7f)&&Near(b.width,1.9f,.6f)&&Near(b.at.y,.22f,.04f))Add("TreePit",b,.2f,b.at.z*53%360);
      else if(Near(b.height,.2f,.02f)&&Near(b.length,1.8f,.16f)&&Near(b.width,.55f,.1f)&&Near(b.at.y,.6f,.05f))Seat(b,.2f);
     }
     else if(district&&n.EndsWith(" lit")){if(Near(b.height,.13f,.02f)&&Near(b.length,.48f,.2f)&&Near(b.at.y,3.5f,.05f))Take(b);}
     else if(district&&n.EndsWith(" land")){
      if(Near(b.height,1,.03f)&&Near(b.length,2.5f,.8f)&&Near(b.width,.7f,.3f))Add("GardenHedge",b,.18f,along);
      else if(Near(b.height,.4f,.03f)&&Near(b.length,4,1)&&Near(b.width,1.5f,.45f))Add("FlowerBed",b,.24f,along);
     }
     else if(n=="Outer roads details"){if(Near(b.height,.45f,.03f)&&Near(b.length,1.7f,.12f)&&Near(b.width,.6f,.08f))Seat(b,.1f);}
     else if(home&&n.EndsWith(" solid")){
      // A raised patch in the front lawn showed only as a dark step in the grass.
      if(Near(b.height,.12f,.012f)&&Near(b.length,3.8f,.06f)&&Near(b.width,2,.06f)&&Near(b.at.y,.23f,.03f)){Take(b);continue;}
      if(Near(b.height,.72f,.02f)&&Near(b.length,.48f,.03f))Add("Mailbox",b,.18f,b.at.z%50>0?0:180);
      else if(Near(b.height,.48f,.02f)&&b.length<.1f||Near(b.height,.28f,.02f)&&Near(b.length,.42f,.02f)&&Near(b.width,.1f,.02f)&&Near(b.at.y,.95f,.05f))Take(b);
      else if(Near(b.height,1,.02f)&&Near(b.length,.7f,.03f)&&Near(b.width,.62f,.03f))Add("WheelieBin",b,.18f);
      else if(Near(b.height,.45f,.02f)&&Near(b.length,.8f,.03f)&&Near(b.width,.55f,.03f)){
       Add("DoorstepPot",b,.18f);
       for(int t=0;t<drop.Length;t++){var c=(p[tri[t*3]]+p[tri[t*3+1]]+p[tri[t*3+2]])/3;if(Mathf.Abs(c.x-b.at.x)<.54f&&Mathf.Abs(c.z-b.at.z)<.45f&&c.y>.56f&&c.y<1.36f)drop[t]=true;}
      }
     }
    }
    void Seat(Block b,float y){
     var back=backs.Where(q=>Flat(q.at,b.at)<.5f&&q.at.y>b.at.y).OrderBy(q=>Flat(q.at,b.at)).Cast<Block?>().FirstOrDefault();if(back==null)return;
     Take(back.Value);var facing=b.at-back.Value.at;Add("ParkBench",b,y,Mathf.Atan2(-facing.z,facing.x)*Mathf.Rad2Deg);
    }
   }
   spots.items.AddRange(found.Where(f=>!spots.items.Any(o=>o.kind==f.kind&&o.owner==f.owner&&(o.x-f.x)*(o.x-f.x)+(o.z-f.z)*(o.z-f.z)<.1f)));
   if(drop.Any(d=>d))Trim(filter,drop);
  }
  // What is left of the old box plants around every doorstep pot.
  int scraps=0;var pots=spots.items.Where(i=>i.kind=="DoorstepPot").ToArray();
  foreach(var filter in city.GetComponentsInChildren<MeshFilter>(true)){
   if(!filter.sharedMesh||!(filter.name.StartsWith("cedar-homes-")||filter.name.StartsWith("north-homes"))||filter.name.EndsWith(" facade")||filter.transform.localToWorldMatrix!=Matrix4x4.identity)continue;
   var p=filter.sharedMesh.vertices;var tri=filter.sharedMesh.triangles;var drop=new bool[tri.Length/3];
   for(int t=0;t<drop.Length;t++){var c=(p[tri[t*3]]+p[tri[t*3+1]]+p[tri[t*3+2]])/3;drop[t]=c.y>.5f&&c.y<1.7f&&pots.Any(o=>Mathf.Abs(c.x-o.x)<.8f&&Mathf.Abs(c.z-o.z)<.8f);}
   if(drop.Any(d=>d)){scraps+=drop.Count(d=>d);Trim(filter,drop);}
  }
  Debug.Log("CHECK old plant scraps removed: "+scraps);
  // Kerb stones stand proud of the verge beside them; one centimetre was too little to tell the two apart from afar.
  foreach(var filter in city.GetComponentsInChildren<MeshFilter>(true)){
   if(!filter.sharedMesh||!filter.name.EndsWith(" roads details")||!filter.sharedMesh.vertices.Any(v=>v.y>.196f&&v.y<.214f))continue;
   Trim(filter,new bool[filter.sharedMesh.triangles.Length/3]);var p=filter.sharedMesh.vertices;for(int i=0;i<p.Length;i++)if(p[i].y>.196f&&p[i].y<.214f)p[i].y=.24f;
   filter.sharedMesh.vertices=p;filter.sharedMesh.RecalculateBounds();EditorUtility.SetDirty(filter.sharedMesh);
  }
  // Little sign boxes whose posts are long gone: a blue pane and a lit cap hanging over the grass of every old lot.
  foreach(var filter in city.GetComponentsInChildren<MeshFilter>(true)){
   if(!filter.sharedMesh||!(filter.name.EndsWith(" glass")||filter.name.EndsWith(" lit"))||filter.transform.localToWorldMatrix!=Matrix4x4.identity)continue;
   var p=filter.sharedMesh.vertices;var tri=filter.sharedMesh.triangles;var drop=new bool[tri.Length/3];
   foreach(var b in Blocks(p,tri))if(Near(b.height,.65f,.02f)&&Near(b.length,.42f,.02f)&&Near(b.width,.04f,.01f)&&Near(b.at.y,1,.05f)||Near(b.height,.1f,.01f)&&Near(b.length,.46f,.02f)&&Near(b.width,.12f,.01f)&&Near(b.at.y,1.4f,.05f))for(int i=0;i<12;i++)drop[b.first+i]=true;
   if(drop.Any(d=>d))Trim(filter,drop);
  }
  if(spots.items.Count<400)throw new InvalidOperationException("Too little street furniture found: "+spots.items.Count);
  File.WriteAllText(Note,JsonUtility.ToJson(spots));
  // Seafront row: seats look out to sea, clear of the pier and the marina steps.
  var all=spots.items.ToList();
  // A ring of setts belongs round a trunk, and a corner with a shop's road lamp needs no second lamp.
  var shopLamps=city.GetComponentsInChildren<Transform>(true).Where(t=>t.name.StartsWith("City look / street furniture ")).SelectMany(t=>new[]{t.TransformPoint(-8.95f,0,-8.95f),t.TransformPoint(8.95f,0,-8.95f)}).ToArray();
  all.RemoveAll(s=>s.kind=="TreePit"&&!data.trees.Any(t=>Mathf.Abs(t.x-s.x)<.9f&&Mathf.Abs(t.z-s.z)<.9f)||s.kind=="TownLamp"&&shopLamps.Any(l=>Flat(l,new(s.x,0,s.z))<2));
  for(int x=-230;x<=230;x+=22)foreach(var (kind,shift,turn) in new[]{("LongBench",0,-90f),("LitterBin",3,-90),("SeafrontLamp",8,0)})
   if(Mathf.Abs(x+shift+70)>5.5f&&Mathf.Abs(x+shift+4)>4.5f)all.Add(new Spot{kind=kind,x=x+shift,y=.41f,z=kind=="LongBench"?287.4f:287.8f,turn=turn});
  var old=city.Find("Street furniture");if(old)Object.DestroyImmediate(old.gameObject);var root=new GameObject("Street furniture").transform;root.SetParent(city,false);
  var items=root.gameObject.AddComponent<StreetItems>();items.kinds=Kinds.Select(Kind).ToArray();var tiles=new List<StreetItems.Tile>();
  var owners=city.GetComponentsInChildren<MeshFilter>(true).GroupBy(f=>f.name).ToDictionary(g=>g.Key,g=>g.First().gameObject);
  foreach(var g in all.GroupBy(s=>(s.kind,s.owner,Mathf.FloorToInt(s.x/60),Mathf.FloorToInt(s.z/60))))tiles.Add(Tile(items,g.Key.kind,g.Select(s=>new Vector4(s.x,s.y,s.z,s.turn)),string.IsNullOrEmpty(g.Key.owner)?null:owners[g.Key.owner]));
  // Each shop's own pavement: two road lamps and a set of seats, flowers or a bus stop. Hidden with the shop.
  int sets=0;foreach(var set in city.GetComponentsInChildren<Transform>(true).Where(t=>t.name.StartsWith("City look / street furniture "))){
   sets++;float turn=set.eulerAngles.y;void Stand(string kind,params (float x,float z,float turn)[] at)=>tiles.Add(Tile(items,kind,at.Select(a=>{var w=set.TransformPoint(new(a.x,.03f,a.z));return new Vector4(w.x,w.y,w.z,turn+a.turn);}),set.gameObject));
   Stand("RoadLamp",(-8.95f,-8.95f,-90),(8.95f,-8.95f,-90));
   if(set.name[^1]=='A'){Stand("FlowerTub",(-6.6f,-8,0),(-5.3f,-8,40),(6.2f,-8,90));Stand("ParkBench",(3.6f,-8,90));}
   else if(set.name[^1]=='B'){Stand("ParkBench",(-5.6f,-8,90),(-3.2f,-8,90));Stand("FlowerTub",(5.4f,-8,20),(6.6f,-8,70));}
   else{Stand("BusShelter",(5.4f,-8.15f,0));Stand("FlowerTub",(-6.2f,-8,10),(-5,-8,60));}
  }
  if(sets<60)throw new InvalidOperationException("Shop pavements missing: "+sets);
  items.tiles=tiles.ToArray();
  var tower=CityDistricts.Prop("Lighthouse","f1f0e9",0);tower.name="Lighthouse";tower.SetParent(root,false);tower.SetPositionAndRotation(new(174,1.5f,374),Quaternion.Euler(0,36,0));
  var lamp=new GameObject("Lighthouse beacon").transform;lamp.SetParent(root,false);lamp.position=new(174,16.7f,374);
  var crane=CityDistricts.Prop("GantryCrane","f1f0e9",0);crane.name="Freight crane";crane.SetParent(root,false);crane.position=new(293.8f,.13f,-165);
  var trolley=new GameObject("Crane trolley").transform;trolley.SetParent(crane,false);trolley.localPosition=new(0,11.6f,0);
  foreach(var (model,name) in new[]{("CraneTrolley","Crane winch"),("CraneRopes","Crane ropes"),("CraneHook","Crane hook")}){var part=CityDistricts.Prop(model,"f1f0e9",0);part.name=name;part.SetParent(trolley,false);part.localPosition=Vector3.zero;}
  return $"street furniture: {string.Join(", ",tiles.GroupBy(t=>items.kinds[t.kind].name).Select(g=>g.Sum(t=>t.places.Length)+" "+g.Key))} ({spots.items.Count-known} newly found)";
 }
 static bool Near(float a,float b,float gap)=>Mathf.Abs(a-b)<=gap;
 static float Flat(Vector3 a,Vector3 b)=>new Vector2(a.x-b.x,a.z-b.z).magnitude;
 static StreetItems.Tile Tile(StreetItems items,string kind,IEnumerable<Vector4> places,GameObject owner){
  var at=places.ToArray();var box=new Bounds(at[0],Vector3.zero);foreach(var p in at)box.Encapsulate(new Bounds((Vector3)p+Vector3.up*2.5f,new Vector3(5,6,5)));
  int k=items.KindOf(kind);if(k<0)throw new InvalidOperationException("Unknown street item "+kind);return new StreetItems.Tile{kind=k,places=at,bounds=box,owner=owner,owned=owner};
 }
 static StreetItems.Kind Kind((string kind,float near,float middle,float far) k){
  var source=AssetDatabase.LoadAssetAtPath<GameObject>(Art+"Prop"+k.kind+".glb");if(!source)throw new InvalidOperationException("Street item missing: "+k.kind+". Run tools/build-street.py.");
  var parts=source.GetComponentsInChildren<MeshRenderer>().Select(r=>{
   if(r.transform.position.sqrMagnitude>1e-6f||Quaternion.Angle(r.transform.rotation,Quaternion.identity)>.1f)throw new InvalidOperationException("Street item is not at its origin: "+k.kind);
   string key=r.sharedMaterial.name.Replace(" (Instance)","").Split('.')[0];int level=r.name[r.name.IndexOf("LOD")+3]-'0';
   return new StreetItems.Part{level=level,mesh=r.GetComponent<MeshFilter>().sharedMesh,material=Repeated(key),shadow=level<2&&key is not ("lit" or "glass" or "clear")};
  }).ToArray();
  for(int l=0;l<3;l++)if(!parts.Any(p=>p.level==l))throw new InvalidOperationException($"{k.kind} has no detail level {l}");
  return new StreetItems.Kind{name=k.kind,parts=parts,near=k.near,middle=k.middle,far=k.far};
 }
 // The same surfaces as elsewhere in the city, allowed to draw many copies at once.
 static Material Repeated(string key){
  string path=Folder+"Street-"+key+".mat";var from=CityDistricts.Skin(key);var m=AssetDatabase.LoadAssetAtPath<Material>(path);
  if(!m){m=new Material(from);AssetDatabase.CreateAsset(m,path);}else{m.shader=from.shader;m.CopyPropertiesFromMaterial(from);}
  m.name="Street-"+key;m.enableInstancing=true;EditorUtility.SetDirty(m);return m;
 }
 // Boxes were added one after another, twelve triangles each, so they can be read back whole.
 static List<Block> Blocks(Vector3[] p,int[] tri){
  var made=new List<Block>();int n=tri.Length/3;var corners=new List<Vector3>();
  for(int t=0;t+12<=n;){
   corners.Clear();bool box=true;
   for(int i=t*3;i<t*3+36&&box;i++){var v=p[tri[i]];bool seen=false;foreach(var c in corners)if((c-v).sqrMagnitude<4e-6f){seen=true;break;}if(!seen){corners.Add(v);box=corners.Count<=8;}}
   if(!box||corners.Count!=8||!Measure(corners,out var b)){t++;continue;}
   b.first=t;made.Add(b);t+=12;
  }
  return made;
 }
 static bool Measure(List<Vector3> c,out Block b){
  b=default;var mid=Vector3.zero;foreach(var v in c)mid+=v/8;b.at=mid;
  var low=c.OrderBy(v=>v.y).Take(4).ToArray();float bottom=low.Average(v=>v.y),top=c.Max(v=>v.y);if(low.Any(v=>Mathf.Abs(v.y-bottom)>.02f)||c.Count(v=>Mathf.Abs(v.y-top)<.02f)!=4)return false;
  b.height=top-bottom;var others=low.Skip(1).OrderBy(v=>(v-low[0]).sqrMagnitude).ToArray();Vector3 one=others[0]-low[0],two=others[1]-low[0];
  if(Mathf.Abs(Vector3.Dot(one.normalized,two.normalized))>.6f)return false;b.width=one.magnitude;b.length=two.magnitude;b.along=two.normalized;return true;
 }
 static void Trim(MeshFilter filter,bool[] drop){
  var source=filter.sharedMesh;var tri=source.triangles;var keep=new List<int>();for(int t=0;t<drop.Length;t++)if(!drop[t]){keep.Add(tri[t*3]);keep.Add(tri[t*3+1]);keep.Add(tri[t*3+2]);}
  var p=source.vertices;var ns=source.normals;var cs=source.colors;var uv=source.uv;T[] Pick<T>(T[] a)=>a.Length==0?a:keep.Select(i=>a[i]).ToArray();
  var mesh=new Mesh{indexFormat=UnityEngine.Rendering.IndexFormat.UInt32,name=filter.name+" / districts"};mesh.vertices=Pick(p);mesh.normals=Pick(ns);mesh.colors=Pick(cs);mesh.uv=Pick(uv);mesh.triangles=Enumerable.Range(0,keep.Count).ToArray();mesh.RecalculateBounds();
  string path=Folder+filter.name.Replace(' ','-').Replace('/','-')+".asset";
  if(AssetDatabase.GetAssetPath(source)==path){EditorUtility.CopySerialized(mesh,source);EditorUtility.SetDirty(source);Object.DestroyImmediate(mesh);}
  else{ComparisonMallSite.SaveMesh(mesh,path);filter.sharedMesh=AssetDatabase.LoadAssetAtPath<Mesh>(path);}
 }
}
