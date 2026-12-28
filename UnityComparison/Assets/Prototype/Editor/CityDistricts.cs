using System;
using System.IO;
using System.Linq;
using System.Collections.Generic;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;
using Object=UnityEngine.Object;

// Town centre, civic street, named factories, Eastport airport and Eastgate railway.
// Models: tools/build-town.py, build-factories.py, build-transport.py. Called by CityLookSetup.Apply; safe to repeat.
public static class CityDistricts
{
 [Serializable] class Chimney {public float x,top,z,radius;}
 [Serializable] class Works {public string name,title,makes;public float x,z,width,depth;public Chimney[] chimneys;}
 [Serializable] class WorksFile {public Works[] works;}
 const string Folder="Assets/ComparisonPrepared/Districts",Art="Assets/Prototype/Art/CityLook/";
 static readonly string[] Civic={"CivicHall","CivicMuseum","CivicLeisure","CivicCollege","CivicTheatre","CivicPolice","CivicArts","CivicCommunity"};
 static readonly List<string> report=new();
 // Far enough to see the mountain range from the widest view of the city.
 internal const float ViewDistance=2600;
 internal static void Horizon(){RenderSettings.fogStartDistance=380;RenderSettings.fogEndDistance=2100;}

 internal static Material Skin(string key)=>key is "road" or "paving" or "marks"?AssetDatabase.LoadAssetAtPath<Material>("Assets/Prototype/SharedCity/Material-"+key+".mat"):key=="clear"?MallCampusSetup.ClearGlass():CityLookSetup.Surface(key);
 static Bounds Extent(Transform t){var rs=t.GetComponentsInChildren<Renderer>();var b=rs[0].bounds;foreach(var r in rs)b.Encapsulate(r.bounds);return b;}
 static Transform Group(Transform city,string name){var old=city.Find(name);if(old)Object.DestroyImmediate(old.gameObject);var g=new GameObject(name).transform;g.SetParent(city,false);return g;}
 static Transform Place(Transform parent,string model,Vector3 at,float yaw,string label=null){
  var source=AssetDatabase.LoadAssetAtPath<GameObject>(Art+model+".glb");if(!source)throw new InvalidOperationException("Model missing: "+model+". Run the Blender generators.");
  var root=new GameObject(label??"City look / "+model).transform;root.SetParent(parent,false);
  var body=Object.Instantiate(source,root).transform;
  foreach(var r in body.GetComponentsInChildren<MeshRenderer>()){
   string key=r.sharedMaterial.name.Replace(" (Instance)","").Split('.')[0];r.sharedMaterial=Skin(key);
   r.shadowCastingMode=key is "clear" or "road" or "paving" or "marks"?ShadowCastingMode.Off:ShadowCastingMode.On;
   // Avoid the words that mark walkable ground: those meshes get colliders at runtime.
   r.name=root.name+" "+(key=="road"?"tarmac":key=="paving"?"slabs":key=="glass"?"windows":key);
  }
  string notes=Art+model+"-props.json";
  if(File.Exists(notes))foreach(var item in JsonUtility.FromJson<PropPlan>(File.ReadAllText(notes)).items){
   var prop=Prop(item.model,item.tint,0);prop.SetParent(root,false);prop.localPosition=new(item.x,item.y,item.z);prop.localRotation=Quaternion.Euler(0,item.yaw,0);prop.localScale=Vector3.one*item.scale;
  }
  root.SetPositionAndRotation(at,Quaternion.Euler(0,yaw,0));return root;
 }
 [Serializable] sealed class PropPlan{public PropPlace[] items;}
 [Serializable] sealed class PropPlace{public string model,tint;public float x,y,z,yaw,scale;}
 // One shared vehicle or piece of furniture from tools/build-props.py, with its own paint and three detail levels.
 static readonly HashSet<string> Driven=new(){"CarSedan","CarHatch","CarVan","Lorry","Tanker","FireEngine","Bus","BaggageTug","BaggageTrolley","Pushback","BeltLoader","AircraftStairs"};
 static Transform Prop(string model,string tint,float turn){
  bool drives=Driven.Contains(model);
  var source=AssetDatabase.LoadAssetAtPath<GameObject>(Art+"Prop"+model+".glb");if(!source)throw new InvalidOperationException("Prop missing: "+model+". Run tools/build-props.py.");
  var root=new GameObject("Scenery "+model).transform;var body=Object.Instantiate(source).transform;var levels=new List<Renderer>[]{new(),new(),new()};
  foreach(var r in body.GetComponentsInChildren<MeshRenderer>()){
   string key=r.sharedMaterial.name.Replace(" (Instance)","").Split('.')[0];int level=r.name[r.name.IndexOf("LOD")+3]-'0';
   var piece=new GameObject("Scenery "+model+" "+level+" "+key);piece.transform.SetParent(root,false);piece.transform.localRotation=Quaternion.Euler(0,turn,0)*r.transform.rotation;
   piece.AddComponent<MeshFilter>().sharedMesh=r.GetComponent<MeshFilter>().sharedMesh;var draw=piece.AddComponent<MeshRenderer>();draw.sharedMaterial=key=="tint"?CityLookSetup.Painted(tint,drives?"vehicle-paint":"tint"):Skin(drives&&(key is "gloss" or "soft")?"vehicle-"+key:key);
   draw.shadowCastingMode=level==2||key is "lit" or "glass"?ShadowCastingMode.Off:ShadowCastingMode.On;levels[level].Add(draw);
  }
  Object.DestroyImmediate(body.gameObject);if(levels.Any(l=>l.Count==0))throw new InvalidOperationException("Prop detail level missing: "+model);
  var lod=root.gameObject.AddComponent<LODGroup>();float[] heights=model is "SeatRow" or "Suitcase" or "ParkBench" or "Drum" or "Pallet"?new[]{.16f,.05f,.012f}:new[]{.15f,.045f,.004f};
  lod.SetLODs(levels.Select((l,n)=>new LOD(heights[n],l.ToArray())).ToArray());lod.RecalculateBounds();return root;
 }
 // Road vehicles drive towards +Z, so the model is turned round inside its prefab.
 internal static GameObject Vehicle(string model,string tint,float size=1){
  var root=new GameObject(model+"-"+tint);var body=Prop(model,tint,180);body.SetParent(root.transform,false);body.localScale=Vector3.one*size;
  Directory.CreateDirectory(Art+"Prepared");var saved=PrefabUtility.SaveAsPrefabAsset(root,Art+"Prepared/"+root.name+".prefab");Object.DestroyImmediate(root);return saved;
 }
 internal static GameObject[] Traffic()=>new[]{("CarSedan","b8bec0"),("CarHatch","2f6fa8"),("CarVan","e6e3da"),("CarSedan","9c2f2b"),("CarHatch","e2e2dc"),("CarSedan","2b3338"),("CarHatch","4f7a5a"),("CarSedan","24507a"),("CarHatch","c9862f"),("CarVan","3f6f8a"),("CarSedan","e9e8e2")}.Select(c=>Vehicle(c.Item1,c.Item2)).ToArray();
 // Removes background scenery inside a rectangle, keeping everything around it.
 static int Clear(Transform city,Rect[] cuts,Func<string,bool> wanted){
  int changed=0;
  foreach(var filter in city.GetComponentsInChildren<MeshFilter>(true)){
   if(!filter.sharedMesh||!wanted(filter.name))continue;var b=filter.GetComponent<Renderer>().bounds;
   if(filter.transform.localToWorldMatrix!=Matrix4x4.identity)throw new InvalidOperationException("Moved city mesh: "+filter.name);
   var mine=cuts.Where(c=>b.min.x<c.xMax&&b.max.x>c.xMin&&b.min.z<c.yMax&&b.max.z>c.yMin).ToArray();if(mine.Length==0)continue;
   var source=filter.sharedMesh;var mesh=source;int before=(int)source.GetIndexCount(0);
   foreach(var c in mine){var next=ComparisonMallSite.Subtract(mesh,c);if(mesh!=source)Object.DestroyImmediate(mesh);mesh=next;}
   if(mesh.vertexCount==before){Object.DestroyImmediate(mesh);continue;}
   mesh.name=filter.name+" / districts";string path=Folder+"/"+filter.name.Replace(' ','-').Replace('/','-')+".asset";
   // Never overwrite the mesh being read.
   if(AssetDatabase.GetAssetPath(source)==path){EditorUtility.CopySerialized(mesh,source);EditorUtility.SetDirty(source);Object.DestroyImmediate(mesh);}
   else{ComparisonMallSite.SaveMesh(mesh,path);filter.sharedMesh=AssetDatabase.LoadAssetAtPath<Mesh>(path);}
   changed++;
  }
  return changed;
 }
 static bool District(string n)=>n.StartsWith("Market district ")||n.StartsWith("Original district ");

 public static void Apply(Transform city,SharedCityData data,List<CityFootprint> prints){
  Directory.CreateDirectory(Folder);AssetDatabase.Refresh();report.Clear();
  Town(city,prints);CivicStreet(city,prints);var land=Factories(city,data,prints);Airport(city,prints);Railway(city,prints);Wilds(city);
  land.Add(Rect.MinMaxRect(326,-243,528,143));land.Add(Rect.MinMaxRect(266,54,314,142));land.Add(Rect.MinMaxRect(266,-218,314,-122));
  bool Built(float x,float z)=>land.Any(r=>x>r.xMin-.4f&&x<r.xMax+.4f&&z>r.yMin-.4f&&z<r.yMax+.4f);
  int trees=data.trees.Length;data.trees=data.trees.Where(t=>!Built(t.x,t.z)).ToArray();
  foreach(var grass in city.GetComponentsInChildren<NaturalGrassPatches>(true))foreach(var tile in grass.tiles){tile.points=tile.points.Where(p=>!Built(p.x,p.z)).ToArray();tile.matrices=null;}
  report.Add($"{trees-data.trees.Length} trees moved out of the way");
  File.WriteAllLines("../artifacts/city-look/districts.txt",report);Debug.Log("CITY_DISTRICTS "+string.Join("; ",report));
 }
 static void Town(Transform city,List<CityFootprint> prints){
  foreach(var (lot,model,x,z,yaw) in new[]{("bakery-florist","TownBakery",-25f,50f,180f),("bank-post","TownBank",25,50,180),("cycle-garage","TownGarage",50,50,180),("supermarket","TownGrocer",50,0,-90)}){
   var group=city.Find("Lot:"+lot);if(!group)throw new InvalidOperationException("Town lot missing: "+lot);
   foreach(var child in group.Cast<Transform>().ToArray())Object.DestroyImmediate(child.gameObject);
   Place(group,model,new(x,.14f,z),yaw);
  }
  var civic=city.Find("Relocated civic buildings");if(!civic)throw new InvalidOperationException("Relocated civic buildings missing.");
  // The clinic faces the main square; the library behind it faces the next street.
  foreach(var (id,model,x,z,yaw) in new[]{("school","TownSchool",-50f,50f,180f),("clinic","TownClinic",0,45,0),("library","TownLibrary",0,55,180)}){
   var group=civic.Find(id);if(!group)throw new InvalidOperationException("Civic building missing: "+id);
   foreach(var c in group.GetComponents<Component>())if(c is Renderer or MeshFilter or TextMesh)Object.DestroyImmediate(c);
   foreach(var child in group.Cast<Transform>().ToArray())Object.DestroyImmediate(child.gameObject);
   Place(group,model,new(x,.14f,z),yaw);
  }
  foreach(var r in city.GetComponentsInChildren<MeshRenderer>(true).Where(r=>r.name.StartsWith("fire-station ")).ToArray())Object.DestroyImmediate(r.gameObject);
  var town=Group(city,"Town services");Place(town,"TownFire",new(50,.14f,-50),180);
  prints.RemoveAll(f=>f.owner=="Town services");prints.Add(new CityFootprint{owner="Town services",bounds=new(new(50,3,-50),new(15.4f,6,15.4f))});
  var station=city.Find("Eastgate city petrol station");
  foreach(var child in station.Cast<Transform>().Where(t=>t.name!="Car refuelling on forecourt").ToArray())Object.DestroyImmediate(child.gameObject);
  Place(station,"TownPetrol",new(75,.1f,75),0);
  foreach(var old in station.GetComponentsInChildren<Transform>().Where(t=>t.name=="Car refuelling on forecourt").ToArray()){
   var car=Prop("CarHatch","2f6fa8",180);car.name=old.name;car.SetParent(old.parent,false);car.SetPositionAndRotation(old.position,old.rotation);Object.DestroyImmediate(old.gameObject);
  }
  report.Add("9 town buildings");
 }
 static void CivicStreet(Transform city,List<CityFootprint> prints){
  var root=Group(city,"Civic street");prints.RemoveAll(f=>f.owner=="Civic street");
  // The old grey blocks are merged into the district meshes; a site is taken only where one stands or stood.
  var note=Folder+"/civic-sites.txt";var sites=File.Exists(note)?File.ReadAllLines(note).Select(float.Parse).ToList():new List<float>();
  if(sites.Count==0){
   var solids=city.GetComponentsInChildren<MeshFilter>(true).Where(f=>f.name.StartsWith("Market district ")&&(f.name.EndsWith(" solid")||f.name.EndsWith(" masonry"))).ToArray();
   for(int z=-250;z<=250;z+=25){
    if(z> -124&&z<74)continue;
    int high=0;foreach(var f in solids)foreach(var p in f.sharedMesh.vertices)if(p.y>2.5f&&Mathf.Abs(p.x+25)<7.5f&&Mathf.Abs(p.z-z)<7.5f)high++;
    if(high>40)sites.Add(z);
   }
   if(sites.Count is <8 or >15)throw new InvalidOperationException("Unexpected civic street: "+string.Join(",",sites));
   File.WriteAllLines(note,sites.Select(s=>s.ToString()));
  }
  Clear(city,sites.Select(z=>Rect.MinMaxRect(-34.2f,z-9.2f,-15.8f,z+9.2f)).ToArray(),n=>District(n)&&(n.EndsWith(" solid")||n.EndsWith(" glass")||n.EndsWith(" lit")||n.EndsWith(" masonry")));
  for(int n=0;n<sites.Count;n++){var b=Place(root,Civic[n%Civic.Length],new(-25,.14f,sites[n]),180);prints.Add(new CityFootprint{owner=root.name,bounds=new(new(-25,3,sites[n]),new(15.4f,6,15.4f))});}
  report.Add(sites.Count+" civic buildings at z "+string.Join(",",sites));
 }
 static List<Rect> Factories(Transform city,SharedCityData data,List<CityFootprint> prints){
  var works=JsonUtility.FromJson<WorksFile>(File.ReadAllText(Art+"factories.json")).works;if(works.Length!=18)throw new InvalidOperationException("Expected 18 factories.");
  var land=works.Select(w=>Rect.MinMaxRect(w.x-w.width/2-.05f,w.z-w.depth/2-.05f,w.x+w.width/2+.05f,w.z+w.depth/2+.05f)).ToList();
  foreach(var p in data.parcels)if(land.Any(r=>r.Contains(new Vector2(p.x,p.z))))throw new InvalidOperationException("A factory covers a property that can be bought: "+p.id);
  int cut=Clear(city,land.ToArray(),District);
  var root=Group(city,"Named factories");prints.RemoveAll(f=>f.owner==root.name);
  foreach(var w in works){
   var b=Extent(Place(root,w.name,new(w.x,.1f,w.z),180,"Factory / "+w.title));
   if(Mathf.Abs(b.center.x-w.x)>1.2f||Mathf.Abs(b.center.z-w.z)>1.2f||b.size.x>w.width+.3f||b.size.z>w.depth+.3f)throw new InvalidOperationException(w.name+" is misplaced: "+b);
   prints.Add(new CityFootprint{owner=root.name,bounds=new(new(w.x,4,w.z),new(w.width,8,w.depth))});
  }
  bool Industrial(float x,float z)=>x>60&&x<262&&z<-88;
  data.stacks=data.stacks.Where(s=>!Industrial(s.x,s.z)).Concat(works.SelectMany(w=>w.chimneys).Select(c=>new SharedStack{x=c.x,z=c.z,top=c.top,radius=c.radius})).ToArray();
  // Cars and lorries now stand in the works yards themselves.
  int cars=data.cars.Length;data.cars=data.cars.Where(c=>!Industrial(c.x,c.z)).ToArray();
  report.Add($"18 factories, {cut} background meshes cleared, {data.stacks.Length} chimneys, {cars-data.cars.Length} loose vehicles removed");return land;
 }
 static void Airport(Transform city,List<CityFootprint> prints){
  foreach(var r in city.GetComponentsInChildren<MeshRenderer>(true).Where(r=>r.name.StartsWith("Eastport Airport ")).ToArray())Object.DestroyImmediate(r.gameObject);
  var root=Group(city,"Eastport Airport");var model=Place(root,"Airport",new(440,0,0),0,"Eastport Airport");
  // GraphicsChecks reads the see-through terminal walls by this name.
  foreach(var r in model.GetComponentsInChildren<MeshRenderer>())if(r.name.EndsWith(" clear"))r.name="Eastport Airport glass";
  var b=Extent(model);if(b.min.x<285||b.max.x>530||b.min.z< -245||b.max.z>145)throw new InvalidOperationException("Airport is misplaced: "+b);
  prints.RemoveAll(f=>f.owner==root.name);
  foreach(var (x0,z0,x1,z1) in new[]{(464f,-99f,499f,3f),(487,-123,499,-113),(422,-188,488,-160),(464,-226,504,-211)})prints.Add(new CityFootprint{owner=root.name,bounds=new(new((x0+x1)/2,4,(z0+z1)/2),new(x1-x0,8,z1-z0))});
  report.Add("airport "+b.size);
 }
 static void Railway(Transform city,List<CityFootprint> prints){
  foreach(var r in city.GetComponentsInChildren<MeshRenderer>(true).Where(r=>r.name.StartsWith("Railway ")).ToArray())Object.DestroyImmediate(r.gameObject);
  // The new bridge stands on its own piers; the plain slabs under the old line go.
  int slabs=Clear(city,new[]{Rect.MinMaxRect(258,308.5f,298,960)},n=>n.StartsWith("Seabright")&&n.EndsWith(" stone"));
  var root=Group(city,"Eastgate Railway");var b=Extent(Place(root,"Railway",new(278,0,0),0,"Railway line"));
  if(b.min.x<262||b.max.x>314)throw new InvalidOperationException("Railway is misplaced: "+b);
  prints.RemoveAll(f=>f.owner==root.name);prints.Add(new CityFootprint{owner=root.name,bounds=new(new(297,4,92),new(14,8,35))});
  // The moving trains copy these hidden templates: nose at the origin, carriages behind it.
  foreach(string name in new[]{"PassengerTrain","FreightTrain"}){
   var template=city.Find(name);foreach(var child in template.Cast<Transform>().ToArray())Object.DestroyImmediate(child.gameObject);
   foreach(var c in template.GetComponents<Component>())if(c is Renderer or MeshFilter)Object.DestroyImmediate(c);
   template.gameObject.SetActive(true);Carriages(template,name);var t=Extent(template);if(t.max.z>1||t.size.x>3.3f)throw new InvalidOperationException(name+" faces the wrong way: "+t);template.gameObject.SetActive(false);
  }
  report.Add("railway "+b.size+", "+slabs+" waterfront meshes cleared of old piers");
 }
 // One child per carriage, standing at its own middle, so the game can lay each on the rails.
 static void Carriages(Transform template,string name){
  var source=Object.Instantiate(AssetDatabase.LoadAssetAtPath<GameObject>(Art+name+".glb"));var cars=new Dictionary<string,Transform>();
  foreach(var r in source.GetComponentsInChildren<MeshRenderer>()){
   var note=r.name.Split('@');float at=float.Parse(note[1],System.Globalization.CultureInfo.InvariantCulture);
   if(!cars.TryGetValue(note[0],out var car)){car=new GameObject(name+" "+note[0]).transform;car.SetParent(template,false);car.localPosition=new(0,0,-at);cars[note[0]]=car;}
   string key=r.sharedMaterial.name.Replace(" (Instance)","").Split('.')[0];var piece=new GameObject(name+" "+key).transform;piece.SetParent(car,false);piece.localRotation=Quaternion.Euler(0,180,0)*r.transform.rotation;
   piece.gameObject.AddComponent<MeshFilter>().sharedMesh=r.GetComponent<MeshFilter>().sharedMesh;var draw=piece.gameObject.AddComponent<MeshRenderer>();draw.sharedMaterial=Skin(key);draw.shadowCastingMode=ShadowCastingMode.On;
  }
  Object.DestroyImmediate(source);if(cars.Count!=(name=="FreightTrain"?9:5))throw new InvalidOperationException(name+" has "+cars.Count+" carriages");
 }
 static void Wilds(Transform city){
  var root=Group(city,"Mountains and forest");var model=Place(root,"Wilds",Vector3.zero,0,"Wilds");bool land=false;
  foreach(var r in model.GetComponentsInChildren<MeshRenderer>()){
   r.shadowCastingMode=ShadowCastingMode.Off;
   if(!r.name.EndsWith(" solid"))continue;
   // The camera reads this surface so it never sinks into a hillside. Clicks pass through it.
   land=true;r.name=BusinessGameBridge.MountainLand;r.sharedMaterial=WildLand();r.gameObject.layer=2;r.gameObject.AddComponent<MeshCollider>().sharedMesh=r.GetComponent<MeshFilter>().sharedMesh;
  }
  if(!land)throw new InvalidOperationException("Mountain land missing.");Forest(root);report.Add("mountains "+Extent(model).size);
 }
 // The open land has its own material so the layered ground noise covers it and nothing else.
 internal static Material WildLand(){
  string path="Assets/ComparisonPrepared/Districts/City-wildland.mat";var solid=Skin("solid");var m=AssetDatabase.LoadAssetAtPath<Material>(path);
  if(!m){m=new Material(solid);AssetDatabase.CreateAsset(m,path);}else m.CopyPropertiesFromMaterial(solid);
  m.name="City-wildland";m.SetFloat("_WildGround",1);
  var turf=AssetDatabase.LoadAssetAtPath<Material>("Assets/Prototype/SharedCity/Material-ground.mat");foreach(var map in new[]{"_GrassMap","_GrassNormal"}){if(!turf.GetTexture(map))throw new InvalidOperationException("Turf photo missing: "+map);m.SetTexture(map,turf.GetTexture(map));}
  EditorUtility.SetDirty(m);return m;
 }
 [Serializable] sealed class ForestPlan{public string[] kinds;public float[] far,trees;}
 static void Forest(Transform root){
  var plan=JsonUtility.FromJson<ForestPlan>(File.ReadAllText(Art+"forest.json"));
  string path="Assets/ComparisonPrepared/Districts/City-forest.mat";var leaf=Skin("leaf");var material=AssetDatabase.LoadAssetAtPath<Material>(path);
  if(!material){material=new Material(leaf);AssetDatabase.CreateAsset(material,path);}else material.CopyPropertiesFromMaterial(leaf);
  material.name="City-forest";material.enableInstancing=true;EditorUtility.SetDirty(material);
  var forest=new GameObject("Forest trees").AddComponent<ForestTrees>();forest.transform.SetParent(root,false);forest.material=material;
  forest.kinds=plan.kinds.Select((k,at)=>new ForestTrees.Kind{far=plan.far[at],levels=Enumerable.Range(0,4).Select(level=>{
   foreach(string file in new[]{"Forest"+k,"Tree"+k}){var source=AssetDatabase.LoadAssetAtPath<GameObject>(Art+file+".glb");if(!source)continue;
    var found=source.GetComponentsInChildren<MeshFilter>(true).FirstOrDefault(f=>f.name.Contains("LOD"+level));if(found)return found.sharedMesh;}
   throw new InvalidOperationException("Forest tree missing: "+k+" level "+level);}).ToArray()}).ToArray();
  var tiles=new Dictionary<(int,int,int),List<Vector4>>();
  for(int i=0;i<plan.trees.Length;i+=5){float x=plan.trees[i+1],z=plan.trees[i+3];var key=(Mathf.FloorToInt(x/110),Mathf.FloorToInt(z/110),(int)plan.trees[i]);
   if(!tiles.TryGetValue(key,out var list))tiles[key]=list=new();list.Add(new Vector4(x,plan.trees[i+2],z,plan.trees[i+4]));}
  forest.tiles=tiles.Select(t=>{var box=new Bounds(t.Value[0],Vector3.zero);foreach(var p in t.Value){box.Encapsulate(new Bounds((Vector3)p+Vector3.up*10*p.w,new Vector3(18,21,18)*p.w));}return new ForestTrees.Tile{kind=t.Key.Item3,trees=t.Value.ToArray(),bounds=box};}).ToArray();
  report.Add("forest trees "+plan.trees.Length/5+" in "+forest.tiles.Length+" tiles");
 }
 // The runtime template expects a nose along -X; tools/build-transport.py builds it along -Z.
 internal static GameObject Airliner(string name){
  var root=new GameObject(name);Place(root.transform,name,Vector3.zero,90,"Aircraft");
  var prefab=PrefabUtility.SaveAsPrefabAsset(root,Art+"Prepared/"+name+".prefab");Object.DestroyImmediate(root);return prefab;
 }
}
