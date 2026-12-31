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
   string key=r.sharedMaterial.name.Replace(" (Instance)","").Split('.')[0];r.sharedMaterial=model=="Airport"&&key=="solid"?CityLookSetup.Surface("clean"):model.StartsWith("Airliner")&&key is not "tint"?VehicleSkin(model,key):Skin(key);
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
 static readonly HashSet<string> Driven=new(){"CarSedan","CarHatch","CarVan","CarTaxi","CarLuxury","CarSuv","CarPickup","CarSport","CarCoupe","CarClassic","CarFifties","BoxTruck","Tipper","Lorry","Tanker","FireEngine","Bus","BaggageTug","BaggageTrolley","Pushback","BeltLoader","AircraftStairs","Bicycle","Racer","Motorbike","Sportbike","Scooter"};
 static readonly HashSet<string> Floating=new(){"Motorboat","FishingBoat","Yacht","Sailboat","Rowboat"};
 // What each part of a vehicle is made of. Far away one plain surface is enough.
 static Material VehicleSkin(string model,string key)=>key switch{
  "glass"=>CityLookSetup.Surface("vehicle-glass-"+(Floating.Contains(model)?"boat":model switch{"CarSedan" or "CarTaxi" or "CarClassic" or "CarFifties"=>"car","CarHatch"=>"car-1","CarLuxury"=>"car-2","CarSuv"=>"car-3","CarPickup"=>"car-4","CarSport"=>"car-5","CarCoupe"=>"car-6","CarVan"=>"van","BoxTruck" or "Tipper"=>"cab-1","Bus" or "PassengerTrain"=>"coach","AirlinerTeal" or "AirlinerCoral"=>"air",_=>"cab"})),
  "solid"=>model=="PassengerTrain"?CityLookSetup.Surface("vehicle-coach"):model.StartsWith("Airliner")?CityLookSetup.Surface("vehicle-air"):Skin("solid"),
  "gloss"=>CityLookSetup.Surface(Floating.Contains(model)?"vehicle-gel":"vehicle-gloss"),
  "soft" or "lit" or "deck"=>CityLookSetup.Surface("vehicle-"+key),_=>Skin(key)};
 // A soft dark patch on the road, as wide as the vehicle, so it stands on the asphalt instead of hovering over it.
 static Renderer Contact(Transform root,Bounds b){
  string path=Art+"Prepared/ContactShadow.mat";var m=AssetDatabase.LoadAssetAtPath<Material>(path);if(!m){m=new Material(Shader.Find("Business Simulator/Contact Shadow")){enableInstancing=true};AssetDatabase.CreateAsset(m,path);}
  var quad=GameObject.CreatePrimitive(PrimitiveType.Quad);quad.name="Scenery contact shadow";Object.DestroyImmediate(quad.GetComponent<Collider>());quad.transform.SetParent(root,false);quad.transform.SetPositionAndRotation(new(b.center.x,b.min.y+.014f,b.center.z),Quaternion.Euler(90,0,0));quad.transform.localScale=new(b.size.x,b.size.z,1);
  var draw=quad.GetComponent<MeshRenderer>();draw.sharedMaterial=m;draw.shadowCastingMode=ShadowCastingMode.Off;draw.receiveShadows=false;return draw;
 }
 // Boats sail towards +Z and float at the height the game gives them.
 internal static GameObject[] Boats()=>new[]{Boat("OldRowboat","Rowboat","8a5f3c"),Boat("MotorboatBlue","Motorboat","24507a"),Boat("MotorboatWhite","Motorboat","9c2f2b")};
 static GameObject Boat(string name,string model,string tint){
  var root=new GameObject(name);Afloat(root.transform,model,tint);Directory.CreateDirectory(Art+"Prepared");var saved=PrefabUtility.SaveAsPrefabAsset(root,Art+"Prepared/"+name+".prefab");Object.DestroyImmediate(root);return saved;
 }
 static void Afloat(Transform root,string model,string tint){var hull=Prop(model,tint,180);hull.SetParent(root,false);hull.localPosition=new(0,-.10f,0);}
 internal static Transform Prop(string model,string tint,float turn){
  bool floats=Floating.Contains(model),drives=floats||Driven.Contains(model);
  var source=AssetDatabase.LoadAssetAtPath<GameObject>(Art+"Prop"+model+".glb");if(!source)throw new InvalidOperationException("Prop missing: "+model+". Run tools/build-props.py.");
  var root=new GameObject("Scenery "+model).transform;var body=Object.Instantiate(source).transform;var levels=new List<Renderer>[]{new(),new(),new()};
  foreach(var r in body.GetComponentsInChildren<MeshRenderer>()){
   string key=r.sharedMaterial.name.Replace(" (Instance)","").Split('.')[0];int level=r.name[r.name.IndexOf("LOD")+3]-'0';
   var piece=new GameObject("Scenery "+model+" "+level+" "+key);piece.transform.SetParent(root,false);piece.transform.localRotation=Quaternion.Euler(0,turn,0)*r.transform.rotation;
   piece.AddComponent<MeshFilter>().sharedMesh=r.GetComponent<MeshFilter>().sharedMesh;var draw=piece.AddComponent<MeshRenderer>();draw.sharedMaterial=key=="tint"?CityLookSetup.Painted(tint,floats?"vehicle-gel":drives?"vehicle-paint":"tint"):drives?VehicleSkin(model,key):Skin(key);
   draw.shadowCastingMode=level==2||key is "lit" or "glass"?ShadowCastingMode.Off:ShadowCastingMode.On;levels[level].Add(draw);
  }
  Object.DestroyImmediate(body.gameObject);if(levels.Any(l=>l.Count==0))throw new InvalidOperationException("Prop detail level missing: "+model);
  if(drives&&!floats){var patch=Contact(root,Extent(root));levels[0].Add(patch);levels[1].Add(patch);}
  var lod=root.gameObject.AddComponent<LODGroup>();float[] heights=model is "SeatRow" or "Suitcase" or "ParkBench" or "Drum" or "Pallet"?new[]{.16f,.05f,.012f}:new[]{.15f,.045f,.004f};
  lod.SetLODs(levels.Select((l,n)=>new LOD(heights[n],l.ToArray())).ToArray());lod.RecalculateBounds();return root;
 }
 // The finished city keeps its own packed copies of the shapes. After tools/build-props.py this gives every parked vehicle its present body.
 internal static int RefreshVehicles(Transform city){
  int done=0;var sources=new Dictionary<string,(int level,string key,Mesh mesh)[]>();
  foreach(var lod in city.GetComponentsInChildren<LODGroup>(true)){
   var pieces=new Dictionary<(int,string),MeshRenderer>();string model=null;
   foreach(var r in lod.GetComponentsInChildren<MeshRenderer>(true)){var words=r.name.Split(' ');if(words.Length==4&&words[0]=="Scenery"&&Driven.Contains(words[1])&&int.TryParse(words[2],out int level)){model=words[1];pieces[(level,words[3])]=r;}}
   if(model==null)continue;
   if(!sources.TryGetValue(model,out var parts)){
    var source=AssetDatabase.LoadAssetAtPath<GameObject>(Art+"Prop"+model+".glb");if(!source)throw new InvalidOperationException("Prop missing: "+model);
    sources[model]=parts=source.GetComponentsInChildren<MeshRenderer>(true).Select(r=>(r.name[r.name.IndexOf("LOD")+3]-'0',r.sharedMaterial.name.Replace(" (Instance)","").Split('.')[0],r.GetComponent<MeshFilter>().sharedMesh)).ToArray();
   }
   var like=pieces.Values.First();var paint=pieces.First(p=>p.Key.Item2=="tint").Value.sharedMaterial;
   var levels=lod.GetLODs();var fresh=new List<Renderer>[levels.Length];for(int n=0;n<levels.Length;n++)fresh[n]=levels[n].renderers.Where(r=>r&&!pieces.ContainsValue(r as MeshRenderer)).ToList();
   foreach(var (level,key,mesh) in parts){
    if(!pieces.TryGetValue((level,key),out var piece)){ // a surface the old body did not have
     piece=Object.Instantiate(like,like.transform.parent);piece.name="Scenery "+model+" "+level+" "+key;
     piece.sharedMaterial=key=="tint"?paint:VehicleSkin(model,key);piece.shadowCastingMode=level==2||key is "lit" or "glass"?ShadowCastingMode.Off:ShadowCastingMode.On;
    }else pieces.Remove((level,key));
    piece.GetComponent<MeshFilter>().sharedMesh=mesh;fresh[level].Add(piece);
   }
   foreach(var old in pieces.Values)Object.DestroyImmediate(old.gameObject);
   for(int n=0;n<levels.Length;n++)levels[n].renderers=fresh[n].ToArray();lod.SetLODs(levels);lod.RecalculateBounds();done++;
  }
  return done;
 }
 // Road vehicles drive towards +Z, so the model is turned round inside its prefab.
 internal static GameObject Vehicle(string model,string tint,float size=1){
  var root=new GameObject(model+"-"+tint);var body=Prop(model,tint,180);body.SetParent(root.transform,false);body.localScale=Vector3.one*size;
  Directory.CreateDirectory(Art+"Prepared");var saved=PrefabUtility.SaveAsPrefabAsset(root,Art+"Prepared/"+root.name+".prefab");Object.DestroyImmediate(root);return saved;
 }
 // Neighbours in this list drive near each other, so bodies and colours alternate.
 internal static GameObject[] Traffic()=>new[]{("CarSedan","b8bec0"),("CarSport","c4161c"),("CarSuv","e6e3da"),("CarHatch","2f6fa8"),("BoxTruck","2f6f8a"),("CarLuxury","1d2226"),("CarPickup","7a3a2c"),("CarTaxi","e8b01c"),("CarCoupe","8d979c"),("CarVan","e6e3da"),("CarHatch","4f7a5a"),("CarSuv","22384a"),("Tipper","d9862f"),
  ("CarSport","e6b81e"),("CarSedan","9c2f2b"),("CarPickup","e2e2dc"),("CarLuxury","5a2230"),("CarHatch","c9862f"),("CarCoupe","1f4a38"),("CarTaxi","e8b01c"),("BoxTruck","b8473a"),("CarSuv","5b6468"),("CarSedan","24507a"),("CarSport","1f4f9a"),("CarVan","3f6f8a"),("CarLuxury","d9d6cc"),("CarFifties","6f8fa3"),("CarClassic","2f6b58"),("CarFifties","a83c34"),("CarClassic","8a4a3c")}.Select(c=>Car(c.Item1,c.Item2)).ToArray();
 static GameObject Car(string model,string tint){
  if(model.StartsWith("Car"))return Vehicle(model,tint);
  // Lorries turn about their middle, a little smaller than life like the one at the factories.
  var root=new GameObject(model+"-"+tint);var body=Prop(model,tint,180);body.SetParent(root.transform,false);body.localScale=Vector3.one*.82f;body.localPosition=new(0,0,-.92f);
  Directory.CreateDirectory(Art+"Prepared");var saved=PrefabUtility.SaveAsPrefabAsset(root,Art+"Prepared/"+root.name+".prefab");Object.DestroyImmediate(root);return saved;
 }
 internal static void Bikes(BusinessGameBridge bridge){
  bridge.bikePrefabs=new[]{("Bicycle","2f6f5a"),("Motorbike","8e1f1c"),("Racer","c4392b"),("Scooter","7fb8a8"),("Bicycle","c9a23a"),("Sportbike","1f5fb0"),("Racer","24507a"),("Motorbike","24292c"),("Bicycle","8a3b52"),("Scooter","d9cfae"),("Racer","e2e2dc"),("Sportbike","b8c23a"),("Bicycle","3f6f8a"),("Scooter","b8473a"),("Motorbike","2f5f7a")}.Select(b=>{
   var made=Vehicle(b.Item1,b.Item2);string path=Art+"Prepared/"+b.Item1+"-"+b.Item2+".prefab";var root=PrefabUtility.LoadPrefabContents(path);foreach(var t in root.GetComponentsInChildren<Transform>(true))if(t.name=="Scenery contact shadow")t.localScale=Vector3.Scale(t.localScale,new(.42f,1,1));PrefabUtility.SaveAsPrefabAsset(root,path);PrefabUtility.UnloadPrefabContents(root);return made;}).ToArray();
  bridge.bikeWheel=Vehicle("BikeWheel","f1f0e9");bridge.bikeCrank=Vehicle("BikeCrank","f1f0e9");
  bridge.roadHelmets=new[]{"e2e2dc","1d2226","b8322a","24507a"}.Select(c=>Vehicle("Helmet",c)).ToArray();bridge.cycleHelmets=new[]{"e2e2dc","2f6fa8","c4392b","2b3033","d9b23a"}.Select(c=>Vehicle("CycleHelmet",c)).ToArray();
 }
 // Traffic runs on the road that is really there; the plan it comes from has everything a hand's breadth higher.
 internal static string GroundTraffic(SharedCityData data){
  var city=Object.Instantiate(AssetDatabase.LoadAssetAtPath<GameObject>("Assets/ComparisonPrepared/ComparisonCity.prefab"));city.SetActive(true);city.transform.position=Vector3.zero;var ground=city.AddComponent<BusinessWalkSurface>();ground.Initialize(city.transform);Physics.SyncTransforms();
  var seen=new System.Collections.Generic.SortedDictionary<string,int>();var known=new System.Collections.Generic.Dictionary<(int,int),float>();int missing=0;
  foreach(var route in data.traffic)foreach(var p in route.points){
   var key=(Mathf.RoundToInt(p.x*4),Mathf.RoundToInt(p.z*4));if(!known.TryGetValue(key,out float y)){y=ground.Height(new(p.x,0,p.z),-9);known[key]=y;}
   if(y<-1||y>.3f){missing++;continue;}if(y>.1f)y=.04f;p.y=y;string k=y.ToString("0.00");seen[k]=seen.TryGetValue(k,out int n)?n+1:1;}
  Object.DestroyImmediate(city);return string.Join(" ",seen.Select(p=>p.Key+"m x"+p.Value))+", no road found x"+missing;
 }
 public static void GroundTrafficNow(){
  const string path="Assets/ComparisonPrepared/city.json";var data=JsonUtility.FromJson<SharedCityData>(System.IO.File.ReadAllText(path));Debug.Log("CHECK road heights "+GroundTraffic(data));System.IO.File.WriteAllText(path,JsonUtility.ToJson(data));AssetDatabase.ImportAsset(path);
 }
 // Unity -batchmode -executeMethod CityDistricts.AddBikes : after tools/build-props.py -- bikes, without preparing the whole city again.
 public static void AddBikes(){
  AssetDatabase.Refresh();UnityEditor.SceneManagement.EditorSceneManager.OpenScene("Assets/Scenes/BusinessSimulatorWeb.unity");var bridge=Object.FindFirstObjectByType<BusinessGameBridge>();Bikes(bridge);
  EditorUtility.SetDirty(bridge);UnityEditor.SceneManagement.EditorSceneManager.SaveScene(bridge.gameObject.scene);AssetDatabase.SaveAssets();Debug.Log("CHECK bikes "+bridge.bikePrefabs.Length);
  CityOverlapChecks.Run();
 }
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
  Town(city,prints);CivicStreet(city,prints);var land=Factories(city,data,prints);Airport(city,prints);Railway(city,prints);Coast(city,prints);Wilds(city);
  land.Add(Rect.MinMaxRect(326,-243,528,143));land.Add(Rect.MinMaxRect(266,54,314,142));land.Add(Rect.MinMaxRect(266,-218,314,-122));
  bool Built(float x,float z)=>land.Any(r=>x>r.xMin-.4f&&x<r.xMax+.4f&&z>r.yMin-.4f&&z<r.yMax+.4f);
  int trees=data.trees.Length;data.trees=data.trees.Where(t=>!Built(t.x,t.z)).ToArray();
  foreach(var grass in city.GetComponentsInChildren<NaturalGrassPatches>(true))foreach(var tile in grass.tiles){tile.points=tile.points.Where(p=>!Built(p.x,p.z)).ToArray();tile.matrices=null;}
  report.Add($"{trees-data.trees.Length} trees moved out of the way");report.Add(StreetFurniture.Apply(city,data));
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
  // Vehicles standing in the open bays of the fire station and the garage (tools/build-town.py open_bay): a point (x, z) of a model lies at (-x, z), turned round.
  foreach(var (model,tint,name,at) in new[]{("FireEngine","b8322a","Fire engine in its bay",new Vector3(48.4f,.28f,-47.9f)),("CarHatch","2f6f8a","Car on the garage lift",new Vector3(51.6f,1.28f,52.1f))}){
   var parked=Prop(model,tint,180);parked.name=name;parked.SetParent(town,false);parked.position=at;
  }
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
  foreach(var (name,tint) in new[]{("FishingBoat","2f5f7a"),("Yacht","f3f2ec"),("Sailboat","f3f2ec")}){
   var template=city.Find(name);foreach(var child in template.Cast<Transform>().ToArray())Object.DestroyImmediate(child.gameObject);
   foreach(var c in template.GetComponents<Component>())if(c is Renderer or MeshFilter)Object.DestroyImmediate(c);
   template.localScale=Vector3.one;Afloat(template,name,tint);template.gameObject.SetActive(false);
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
   piece.gameObject.AddComponent<MeshFilter>().sharedMesh=r.GetComponent<MeshFilter>().sharedMesh;var draw=piece.gameObject.AddComponent<MeshRenderer>();draw.sharedMaterial=VehicleSkin(name,key);draw.shadowCastingMode=ShadowCastingMode.On;
  }
  Object.DestroyImmediate(source);if(cars.Count!=(name=="FreightTrain"?9:5))throw new InvalidOperationException(name+" has "+cars.Count+" carriages");
 }
 [Serializable] sealed class BeachPlan{public BeachPlace[] places;public BeachPalm[] palms;}
 [Serializable] sealed class BeachPlace{public string kind;public float x,y,z,yaw;}
 [Serializable] sealed class BeachPalm{public float x,y,z,scale;}
 // tools/build-beach.py: natural sand all along the coast, the bay with its bar and huts, and the planked pier and marina.
 static void Coast(Transform city,List<CityFootprint> prints){
  foreach(var r in city.GetComponentsInChildren<MeshRenderer>(true).Where(r=>r.name=="Seabright Waterfront beach").ToArray())Object.DestroyImmediate(r.gameObject);
  // Piers, jetties and the three huts give way; the promenade, breakwater, lighthouse and street lamps stay.
  int cut=Clear(city,new[]{Rect.MinMaxRect(-91,287.2f,-50,402),Rect.MinMaxRect(-9,289.2f,86,369),Rect.MinMaxRect(-41,289.2f,-23,306),Rect.MinMaxRect(83,299,99,314),Rect.MinMaxRect(-157,289.2f,-137,306)},n=>n.StartsWith("Seabright Waterfront ")&&!n.EndsWith(" stone"));
  Breakwater(city);var root=Group(city,"Seabright beach");var model=Place(root,"Beach",Vector3.zero,0,"Beach");
  // People and falling leaves ask this mesh how high the sand is; "promenade" marks ground that can be walked on.
  var sand=model.GetComponentsInChildren<MeshRenderer>().Single(r=>r.name.EndsWith(" sand"));sand.name="Beach promenade sand";sand.shadowCastingMode=ShadowCastingMode.Off;
  var turf=AssetDatabase.LoadAssetAtPath<Material>("Assets/Prototype/SharedCity/Material-ground.mat");foreach(var map in new[]{"_GrassMap","_GrassNormal"})sand.sharedMaterial.SetTexture(map,turf.GetTexture(map));EditorUtility.SetDirty(sand.sharedMaterial);
  var plan=JsonUtility.FromJson<BeachPlan>(File.ReadAllText(Art+"beach.json"));
  foreach(var p in plan.places){var spot=new GameObject("Beach place "+p.kind).transform;spot.SetParent(root,false);spot.SetPositionAndRotation(new(p.x,p.y,p.z),Quaternion.Euler(0,p.yaw,0));}
  prints.RemoveAll(f=>f.owner==root.name);foreach(var (x,z,w,d) in new[]{(-132f,300.5f,9f,7f),(-160,313,5,5),(-197.8f,292.4f,24,2.4f),(-32,295.4f,11,8),(91,305,10,8)})prints.Add(new CityFootprint{owner=root.name,bounds=new(new(x,2,z),new(w,4,d))});
  report.Add("beach "+Extent(model).size+", "+plan.places.Length+" people, "+cut+" old waterfront meshes trimmed");
 }
 [Serializable] sealed class StonePlan{public CityStone[] stones;}
 // The smooth balls along the breakwater give way to broken rock (CityStones.cs), in the same places.
 static void Breakwater(Transform city){
  city.GetComponent<CityOccupancy>().stones=JsonUtility.FromJson<StonePlan>(File.ReadAllText(Art+"breakwater.json")).stones;
  foreach(var filter in city.GetComponentsInChildren<MeshFilter>(true).Where(f=>f.name=="Seabright Waterfront stone"&&f.sharedMesh)){
   var mesh=filter.sharedMesh;var points=mesh.vertices;var order=mesh.triangles;var root=new Dictionary<Vector3Int,int>();var at=new int[points.Length];var up=new List<int>();
   int Find(int n){while(up[n]!=n)n=up[n]=up[up[n]];return n;}
   for(int n=0;n<points.Length;n++){var key=Vector3Int.RoundToInt(points[n]*500);if(!root.TryGetValue(key,out at[n])){at[n]=up.Count;root[key]=at[n];up.Add(up.Count);}}
   for(int n=0;n<order.Length;n+=3){int a=Find(at[order[n]]);up[Find(at[order[n+1]])]=a;up[Find(at[order[n+2]])]=a;}
   var size=new Dictionary<int,int>();for(int n=0;n<order.Length;n+=3){int a=Find(at[order[n]]);size[a]=size.GetValueOrDefault(a)+1;}
   var keep=new List<int>();for(int n=0;n<order.Length;n+=3)if(size[Find(at[order[n]])]!=144)keep.AddRange(new[]{order[n],order[n+1],order[n+2]});
   if(keep.Count==order.Length)continue;var next=Object.Instantiate(mesh);next.name=mesh.name;next.triangles=keep.ToArray();next.RecalculateBounds();EditorUtility.CopySerialized(next,mesh);EditorUtility.SetDirty(mesh);Object.DestroyImmediate(next);report.Add("breakwater: "+(order.Length-keep.Count)/432+" smooth stones removed");
  }
 }
 static void Wilds(Transform city){
  var root=Group(city,"Mountains and forest");var model=Place(root,"Wilds",Vector3.zero,0,"Wilds");bool land=false;
  foreach(var r in model.GetComponentsInChildren<MeshRenderer>()){
   r.shadowCastingMode=ShadowCastingMode.Off;
   if(!r.name.EndsWith(" solid"))continue;
   // The camera reads this surface so it never sinks into a hillside. Clicks pass through it.
   land=true;r.name=BusinessGameBridge.MountainLand;r.sharedMaterial=WildLand();r.gameObject.layer=2;r.gameObject.AddComponent<MeshCollider>().sharedMesh=r.GetComponent<MeshFilter>().sharedMesh;
  }
  if(!land)throw new InvalidOperationException("Mountain land missing.");Lake(root);Forest(root);report.Add("mountains "+Extent(model).size);
 }
 // The lake: a sheet that knows how deep it is everywhere, so the banks turn clear and the middle dark. Place and level are LAKE in tools/build-wilds.py.
 static void Lake(Transform root){
  const float x0=-240,z0=-512,level=4,cell=3;const int w=71,h=59;var land=root.GetComponentInChildren<MeshCollider>();Physics.SyncTransforms();
  var points=new Vector3[w*h];var deep=new Vector2[w*h];
  for(int j=0;j<h;j++)for(int i=0;i<w;i++){
   var p=new Vector3(x0+i*cell,level,z0+j*cell);points[j*w+i]=p;float ground=land.Raycast(new Ray(p+Vector3.up*200,Vector3.down),out var hit,400)?hit.point.y:level+5;deep[j*w+i]=new(level-ground,0);
  }
  var faces=new List<int>();for(int j=0;j<h-1;j++)for(int i=0;i<w-1;i++){int a=j*w+i;if(Mathf.Max(deep[a].x,deep[a+1].x,deep[a+w].x,deep[a+w+1].x)<-.6f)continue;faces.AddRange(new[]{a,a+w,a+1,a+1,a+w,a+w+1});}
  if(faces.Count<2000||deep.Max(d=>d.x)<1.5f)throw new InvalidOperationException("The lake has no bed: "+faces.Count+" "+deep.Max(d=>d.x));
  string path=Folder+"/Lake-water.asset",skin="Assets/ComparisonPrepared/Districts/City-lake.mat";var mesh=AssetDatabase.LoadAssetAtPath<Mesh>(path);if(!mesh){mesh=new Mesh();AssetDatabase.CreateAsset(mesh,path);}
  mesh.Clear();mesh.name="Lake water";mesh.vertices=points;mesh.uv=deep;mesh.triangles=faces.ToArray();mesh.RecalculateNormals();mesh.RecalculateBounds();EditorUtility.SetDirty(mesh);
  var shader=AssetDatabase.LoadAssetAtPath<Shader>("Assets/Prototype/Scripts/LakeWater.shader");var m=AssetDatabase.LoadAssetAtPath<Material>(skin);if(!m){m=new Material(shader);AssetDatabase.CreateAsset(m,skin);}m.shader=shader;m.SetTexture("_RippleMap",AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/Prototype/Detailed/Textures/CoastalRipples.png"));EditorUtility.SetDirty(m);
  var o=new GameObject("Lake water",typeof(MeshFilter),typeof(MeshRenderer));o.layer=2;o.transform.SetParent(root,false);o.GetComponent<MeshFilter>().sharedMesh=mesh;var r=o.GetComponent<MeshRenderer>();r.sharedMaterial=m;r.shadowCastingMode=ShadowCastingMode.Off;
  report.Add("lake "+faces.Count/3+" triangles, "+deep.Max(d=>d.x).ToString("0.0")+" m deep");
 }
 // The open land has its own material so the layered ground noise covers it and nothing else.
 internal static Material WildLand(){
  string path="Assets/ComparisonPrepared/Districts/City-wildland.mat";var solid=Skin("solid");var m=AssetDatabase.LoadAssetAtPath<Material>(path);
  if(!m){m=new Material(solid);AssetDatabase.CreateAsset(m,path);}else m.CopyPropertiesFromMaterial(solid);
  m.name="City-wildland";m.SetFloat("_WildGround",1);
  var turf=AssetDatabase.LoadAssetAtPath<Material>("Assets/Prototype/SharedCity/Material-ground.mat");foreach(var map in new[]{"_GrassMap","_GrassNormal"}){if(!turf.GetTexture(map))throw new InvalidOperationException("Turf photo missing: "+map);m.SetTexture(map,turf.GetTexture(map));}
  EditorUtility.SetDirty(m);return m;
 }
 [Serializable] internal sealed class ForestPlan{public string[] kinds;public float[] far,trees;}
 // Poisson disc spacing: natural, but no two trunks share a spot. Tall trees choose first; ferns may still crowd round them.
 static bool[] Spaced(ForestPlan plan){
  float Gap(int kind)=>plan.kinds[kind] is "Fern" or "Bush" or "Taro"?.8f:plan.kinds[kind] is "Banana" or "PalmLow"?1.6f:3;
  int count=plan.trees.Length/5;var keep=new bool[count];var cells=new Dictionary<(int,int),List<(float x,float z,float gap)>>();
  foreach(int n in Enumerable.Range(0,count).OrderByDescending(n=>Gap((int)plan.trees[n*5]))){
   float x=plan.trees[n*5+1],z=plan.trees[n*5+3],gap=Gap((int)plan.trees[n*5]);int cx=Mathf.FloorToInt(x/3),cz=Mathf.FloorToInt(z/3);bool free=true;
   for(int a=-1;a<=1&&free;a++)for(int b=-1;b<=1&&free;b++)if(cells.TryGetValue((cx+a,cz+b),out var near))foreach(var o in near){float need=Mathf.Min(gap,o.gap);if((o.x-x)*(o.x-x)+(o.z-z)*(o.z-z)<need*need){free=false;break;}}
   if(!free)continue;keep[n]=true;if(!cells.TryGetValue((cx,cz),out var list))cells[(cx,cz)]=list=new();list.Add((x,z,gap));
  }
  return keep;
 }
 internal static Material ForestMaterial(){
  string path="Assets/ComparisonPrepared/Districts/City-forest.mat";var leaf=Skin("spray");var material=AssetDatabase.LoadAssetAtPath<Material>(path);
  if(!material){material=new Material(leaf);AssetDatabase.CreateAsset(material,path);}else material.CopyPropertiesFromMaterial(leaf);
  material.name="City-forest";material.enableInstancing=true;EditorUtility.SetDirty(material);return material;
 }
 // Growing the trees again gives their meshes new identities, so the saved forest has to be handed the new ones.
 internal static void ForestShapes(ForestTrees forest,ForestPlan plan=null){
  plan??=JsonUtility.FromJson<ForestPlan>(File.ReadAllText(Art+"forest.json"));
  forest.kinds=plan.kinds.Select((k,at)=>new ForestTrees.Kind{far=plan.far[at],levels=Enumerable.Range(0,4).Select(level=>{
   foreach(string file in new[]{"Forest"+k,"Tree"+k}){var source=AssetDatabase.LoadAssetAtPath<GameObject>(Art+file+".glb");if(!source)continue;
    var found=source.GetComponentsInChildren<MeshFilter>(true).FirstOrDefault(f=>f.name.Contains("LOD"+level));if(found)return found.sharedMesh;}
   throw new InvalidOperationException("Forest tree missing: "+k+" level "+level);}).ToArray()}).ToArray();
  EditorUtility.SetDirty(forest);
 }
 static void Forest(Transform root){
  var plan=JsonUtility.FromJson<ForestPlan>(File.ReadAllText(Art+"forest.json"));
  // The palms on the beach use the forest's instancing and detail levels.
  var beach=JsonUtility.FromJson<BeachPlan>(File.ReadAllText(Art+"beach.json"));int palm=Array.IndexOf(plan.kinds,"Palm");plan.trees=plan.trees.Concat(beach.palms.SelectMany(p=>new[]{palm,p.x,p.y,p.z,p.scale*.62f})).ToArray();
  var material=ForestMaterial();
  var forest=new GameObject("Forest trees").AddComponent<ForestTrees>();forest.transform.SetParent(root,false);forest.material=material;
  ForestShapes(forest,plan);
  var tiles=new Dictionary<(int,int,int),List<Vector4>>();
  var standing=Spaced(plan);
  for(int i=0;i<plan.trees.Length;i+=5){if(!standing[i/5])continue;float x=plan.trees[i+1],z=plan.trees[i+3];var key=(Mathf.FloorToInt(x/110),Mathf.FloorToInt(z/110),(int)plan.trees[i]);
   if(!tiles.TryGetValue(key,out var list))tiles[key]=list=new();list.Add(new Vector4(x,plan.trees[i+2],z,plan.trees[i+4]));}
  forest.tiles=tiles.Select(t=>{var box=new Bounds(t.Value[0],Vector3.zero);foreach(var p in t.Value){box.Encapsulate(new Bounds((Vector3)p+Vector3.up*10*p.w,new Vector3(18,21,18)*p.w));}return new ForestTrees.Tile{kind=t.Key.Item3,trees=t.Value.ToArray(),bounds=box};}).ToArray();
  report.Add("forest trees "+standing.Count(s=>s)+" of "+plan.trees.Length/5+" kept apart, in "+forest.tiles.Length+" tiles");
 }
 // The runtime template expects a nose along -X; tools/build-transport.py builds it along -Z.
 internal static GameObject Airliner(string name){
  var root=new GameObject(name);Place(root.transform,name,Vector3.zero,90,"Aircraft");
  var prefab=PrefabUtility.SaveAsPrefabAsset(root,Art+"Prepared/"+name+".prefab");Object.DestroyImmediate(root);return prefab;
 }
}
