using System;
using System.IO;
using System.Linq;
using System.Collections.Generic;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using Object=UnityEngine.Object;

// Places the Blender city kit (tools/build-city-look.py) in the comparison city.
// Only scenery changes: parcel names, addresses, streets and saves keep their identity.
// Safe to run again; each run replaces its own earlier result.
public static class CityLookSetup
{
 const string Kit="Assets/Prototype/Art/CityLook",Out=Kit+"/Prepared",City="Assets/ComparisonPrepared";
 static readonly string[] Commercial={"CommercialBrick","CommercialGlass","CommercialMansard","CommercialFlats","CommercialMarket","CommercialDeco","CommercialRow","CommercialFlatsSage","CommercialLoft","CommercialBank","CommercialOffice","CommercialBuff","CommercialTerrace","CommercialMansardRose","CommercialRowCool","CommercialHotel","CommercialHotelRose","CommercialStore","CommercialStoreGrey","CommercialShowroom","CommercialArcade","CommercialStoreSage","CommercialShowroomTeal","CommercialArcadeCream","CommercialArcadeBlue","CommercialOfficeLow","CommercialOfficeBrick"};
 // Buildings look like what the game sells there. Only real apartment sites look residential.
 static readonly string[] Shops={"CommercialStore","CommercialRow","CommercialShowroom","CommercialMarket","CommercialStoreSage","CommercialRowCool","CommercialShowroomTeal","CommercialStoreGrey","CommercialArcade","CommercialBank","CommercialArcadeCream","CommercialArcadeBlue"},
  // Restaurants and cafes are one floor, like the ones the player builds; the roof terrace shows once it is unlocked.
  Dining={"StorefrontDiner","StorefrontCafe","StorefrontBistro","StorefrontModern"},Awnings={"8E3B26","1F5E55","2F4F7A","B0522B","5B3A78","2F6B43"},
  Offices={"CommercialOfficeLow","CommercialGlass","CommercialOfficeBrick","CommercialBank"},
  Hotels={"CommercialHotel","CommercialHotelRose"},
  Flats={"CommercialFlats","CommercialMansard","CommercialBrick","CommercialFlatsSage","CommercialMansardRose","CommercialBuff"};
 static readonly string[] Homes={"HomeCottage","HomeBungalow","HomeDormerGrey","HomeBrick","HomeCrossWhite","HomeCottageSage","HomeModern","HomeDormer","HomeBungalowBlue","HomeCross","HomeBrickBuff"};
 static readonly string[] Trees={"TreeMaple","TreeLinden","TreeOak","TreeBirch","TreePine","TreePlane","TreeCherry","TreeSpruce","TreeMapleB","TreeLindenB","TreeOakB","TreePlaneB"};
 // tools/build-towers.py: the player's own hotels and apartments.
 static readonly string[] Towers={"TowerApartmentsHeritage","TowerApartmentsModern","TowerApartmentsGarden","TowerHotelHeritage","TowerHotelModern","TowerHotelGarden"};
 // tools/build-storefronts.py: the player's own restaurants, cafes and supermarkets.
 static readonly string[] Storefronts={"StorefrontDiner","StorefrontCafe","StorefrontBistro","StorefrontModern","StorefrontMarket","StorefrontMarketHall"};
 static readonly string[] Streets={"StreetSetA","StreetSetB","StreetSetC"};
 static readonly Dictionary<string,Material> materials=new();

 static Bounds BoundsOf(GameObject g){var rs=g.GetComponentsInChildren<Renderer>().Where(r=>r.enabled).ToArray();var b=rs[0].bounds;foreach(var r in rs)b.Encapsulate(r.bounds);return b;}
 // In the order VehicleFinish.hlsl numbers them, from 1.
 static readonly string[] VehicleSkins={"vehicle-paint","vehicle-gloss","vehicle-soft","vehicle-glass-car","vehicle-glass-van","vehicle-glass-cab","vehicle-glass-coach","vehicle-glass-air","vehicle-glass-boat","vehicle-lit","vehicle-gel","vehicle-air","vehicle-coach","vehicle-deck"};
 // Glass has no use for the map of paint and rust, so that place holds the pictures of the people inside.
 static Texture2D Riders(){
  const string path="Assets/Prototype/Art/Textures/VehicleRiders.png";var t=AssetImporter.GetAtPath(path) as TextureImporter;if(t==null)throw new InvalidOperationException("Run tools/build-riders.py first.");
  if(t.wrapMode!=TextureWrapMode.Clamp||t.maxTextureSize!=4096||t.npotScale!=TextureImporterNPOTScale.None||!t.mipmapEnabled){t.sRGBTexture=true;t.wrapMode=TextureWrapMode.Clamp;t.maxTextureSize=4096;t.npotScale=TextureImporterNPOTScale.None;t.mipmapEnabled=true;t.filterMode=FilterMode.Trilinear;t.alphaIsTransparency=false;t.textureCompression=TextureImporterCompression.Compressed;t.SaveAndReimport();}
  return AssetDatabase.LoadAssetAtPath<Texture2D>(path);
 }
 // Leaf sprays cut out by their alpha. Small copies keep as much leaf as the full picture, so crowns do not thin out with distance.
 static Texture2D Sprigs(){
  const string path=Kit+"/LeafSprigs.png";var t=(TextureImporter)AssetImporter.GetAtPath(path);if(!t)throw new InvalidOperationException("Run tools/build-leaf-sprigs.py first.");
  if(t.sRGBTexture||!t.mipMapsPreserveCoverage||t.wrapMode!=TextureWrapMode.Clamp){t.sRGBTexture=false;t.alphaSource=TextureImporterAlphaSource.FromInput;t.alphaIsTransparency=false;t.mipmapEnabled=true;t.mipMapsPreserveCoverage=true;t.alphaTestReferenceValue=.5f;t.wrapMode=TextureWrapMode.Clamp;t.filterMode=FilterMode.Trilinear;t.anisoLevel=2;t.maxTextureSize=2048;t.textureCompression=TextureImporterCompression.Compressed;t.SaveAndReimport();}
  return AssetDatabase.LoadAssetAtPath<Texture2D>(path);
 }
 static Texture2D Bark(){
  const string path=Kit+"/Bark.png";var t=(TextureImporter)AssetImporter.GetAtPath(path);if(!t)throw new InvalidOperationException("Run tools/build-bark.py first.");
  if(t.sRGBTexture||t.wrapMode!=TextureWrapMode.Repeat||t.anisoLevel!=4){t.sRGBTexture=false;t.alphaSource=TextureImporterAlphaSource.None;t.mipmapEnabled=true;t.wrapMode=TextureWrapMode.Repeat;t.filterMode=FilterMode.Trilinear;t.anisoLevel=4;t.maxTextureSize=1024;t.textureCompression=TextureImporterCompression.Compressed;t.SaveAndReimport();}
  return AssetDatabase.LoadAssetAtPath<Texture2D>(path);
 }
 // Unity -batchmode -executeMethod CityLookSetup.GrowTrees : after tools/build-trees.py and tools/build-forest.py, without preparing the whole city again.
 public static void GrowTrees(){
  AssetDatabase.Refresh();EditorSceneManager.OpenScene("Assets/Scenes/BusinessSimulatorWeb.unity");var bridge=Object.FindFirstObjectByType<BusinessGameBridge>();
  var kinds=Trees.Distinct().ToDictionary(n=>n,Prepare);bridge.comparisonTrees=Trees.Select(n=>kinds[n]).ToArray();bridge.treePrefab=bridge.comparisonTrees[0];CityDistricts.ForestMaterial();
  string path=AssetDatabase.GetAssetPath(bridge.sharedCityPrefab);var city=PrefabUtility.LoadPrefabContents(path);
  try{var forest=city.GetComponentsInChildren<ForestTrees>(true);if(forest.Length!=1)throw new InvalidOperationException("Expected one forest, found "+forest.Length);CityDistricts.ForestShapes(forest[0]);
   if(forest[0].kinds.Any(k=>k.levels.Any(m=>!m)))throw new InvalidOperationException("A forest tree has no shape.");Debug.Log("CHECK parked vehicles given their present body: "+CityDistricts.RefreshVehicles(city.transform));PrefabUtility.SaveAsPrefabAsset(city,path);}finally{PrefabUtility.UnloadPrefabContents(city);}
  bridge.comparisonTruck=CityDistricts.Vehicle("Lorry","2f6f8a",.8f);bridge.vehiclePrefabs=CityDistricts.Traffic();
  EditorUtility.SetDirty(bridge);EditorSceneManager.SaveScene(bridge.gameObject.scene);AssetDatabase.SaveAssets();Debug.Log("CHECK trees "+string.Join(" ",kinds.Select(k=>k.Key+":"+string.Join("/",k.Value.GetComponentsInChildren<MeshFilter>().Select(f=>f.sharedMesh.triangles.Length/3)))));
 }
 internal static Material Surface(string name){
  if(materials.TryGetValue(name,out var found)&&found)return found;
  string path=Out+"/City-"+name+".mat";var m=AssetDatabase.LoadAssetAtPath<Material>(path);
  if(!m){m=new Material(Shader.Find("Business Simulator/Shared City"));AssetDatabase.CreateAsset(m,path);}
  m.name="City-"+name;m.SetFloat("_Smoothness",name=="glass"?.86f:name is "leaf" or "spray"?.04f:name is "gloss" or "tint"?.72f:name=="soft"?.24f:.16f);m.SetFloat("_Metallic",name=="glass"?.6f:name is "gloss" or "tint"?.3f:0);m.SetFloat("_Glow",name=="lit"?1:0);
  // Planting on buildings must not be mistaken for lawn by the terrain shader.
  m.SetFloat("_Foliage",name=="leaf"?1:name=="spray"?2:0);if(name=="spray"){m.SetTexture("_BaseMap",Sprigs());m.SetTexture("_VehicleFinish",Bark());m.SetFloat("_LeafEdge",1);}m.SetFloat("_GrassSurface",0);m.SetFloat("_RoadSurface",0);m.SetFloat("_TextureMix",0);
  if(name=="masonry"){var brick=AssetDatabase.LoadAssetAtPath<Material>("Assets/Prototype/SharedCity/Material-masonry.mat");m.SetTexture("_BaseMap",brick.GetTexture("_BaseMap"));m.SetFloat("_TextureMix",.34f);}
  m.SetFloat("_Window",name=="glass"?1:name=="lit"?2:0);m.SetFloat("_Sand",name=="sand"?1:0);
  // Vehicles read their shine from a roughness and metalness map instead of one value.
  // "vehicle-glass-car-3" is car glass over the fourth of the cabins listed in VehicleFinish.hlsl.
  int cabin=name.StartsWith("vehicle-glass-")&&char.IsDigit(name[^1])?name[^1]-'0':0;m.SetFloat("_Vehicle",Array.IndexOf(VehicleSkins,cabin>0?name[..^2]:name)+1+cabin*.05f);if(name.StartsWith("vehicle-")){m.SetTexture("_VehicleFinish",name.StartsWith("vehicle-glass")?Riders():SurfaceRelief.Map("VehicleFinish.png"));m.SetTexture("_BaseMap",SurfaceRelief.Map("VehicleDetails.png"));}
  EditorUtility.SetDirty(m);materials[name]=m;return m;
 }
 internal static Material Painted(string hex,string finish="paint"){
  string path=Out+"/City-"+finish+"-"+hex+".mat";var m=AssetDatabase.LoadAssetAtPath<Material>(path);
  if(!m){m=new Material(Surface(finish));AssetDatabase.CreateAsset(m,path);}
  m.CopyPropertiesFromMaterial(Surface(finish));m.name="City-"+finish+"-"+hex;ColorUtility.TryParseHtmlString("#"+hex,out var colour);m.SetColor("_BaseColor",colour);EditorUtility.SetDirty(m);return m;
 }
 // New buildings have smooth walls; only the old town shows cracks and chips.
 static bool WellKept(string name)=>name.StartsWith("Tower")||name.Contains("Modern")||name.StartsWith("CommercialGlass")||name.StartsWith("CommercialOffice")||name.StartsWith("CommercialShowroom")||name.StartsWith("CommercialFlats")||name.StartsWith("StorefrontMarket")||name.StartsWith("Prop");
 static GameObject Prepare(string name){
  var source=AssetDatabase.LoadAssetAtPath<GameObject>(Kit+"/"+name+".glb");if(!source)throw new InvalidOperationException("Run tools/build-city-look.py first: "+name);
  var root=new GameObject(name);var model=Object.Instantiate(source,root.transform);
  foreach(var r in root.GetComponentsInChildren<MeshRenderer>()){
   string key=r.sharedMaterial.name.Replace(" (Instance)","").Split('.')[0];r.sharedMaterial=key=="clear"?MallCampusSetup.ClearGlass():Surface(key=="solid"&&WellKept(name)?"clean":key);r.shadowCastingMode=key=="clear"?ShadowCastingMode.Off:ShadowCastingMode.On;
  }
  if(name.StartsWith("Tree")){
   var group=root.AddComponent<LODGroup>();float[] heights={.17f,.05f,.004f};
   group.SetLODs(Enumerable.Range(0,3).Select(n=>new LOD(heights[n],root.GetComponentsInChildren<Renderer>().Where(r=>r.name.Contains("LOD"+n)).ToArray())).ToArray());
   if(group.GetLODs().Any(l=>l.renderers.Length==0))throw new InvalidOperationException("Tree detail level missing: "+name);
   group.fadeMode=LODFadeMode.None;group.RecalculateBounds();
  }
  var prefab=PrefabUtility.SaveAsPrefabAsset(root,Out+"/"+name+".prefab");Object.DestroyImmediate(root);return prefab;
 }
 static void SaveMesh(Mesh mesh,string path){
  var old=AssetDatabase.LoadAssetAtPath<Mesh>(path);
  if(old){EditorUtility.CopySerialized(mesh,old);old.UploadMeshData(false);EditorUtility.SetDirty(old);Object.DestroyImmediate(mesh);}else AssetDatabase.CreateAsset(mesh,path);
 }
 static void Combine(GameObject root,string key){
  foreach(var group in root.GetComponentsInChildren<MeshFilter>().GroupBy(f=>f.GetComponent<MeshRenderer>().sharedMaterial).ToArray()){
   var mesh=new Mesh{name=key+"-"+group.Key.name,indexFormat=IndexFormat.UInt32};
   mesh.CombineMeshes(group.Select(f=>new CombineInstance{mesh=f.sharedMesh,transform=root.transform.worldToLocalMatrix*f.transform.localToWorldMatrix}).ToArray(),true,true);
   mesh.colors32=mesh.colors32;mesh.RecalculateBounds();string path=Out+"/"+mesh.name+".asset";SaveMesh(mesh,path);
   var batch=new GameObject("City look batch");batch.transform.SetParent(root.transform,false);batch.AddComponent<MeshFilter>().sharedMesh=AssetDatabase.LoadAssetAtPath<Mesh>(path);batch.AddComponent<MeshRenderer>().sharedMaterial=group.Key;
  }
  foreach(var child in root.transform.Cast<Transform>().Where(t=>t.name!="City look batch").ToArray())Object.DestroyImmediate(child.gameObject);
 }
 static bool Ours(Transform t)=>t.name.StartsWith("Comparison ")||t.name.StartsWith("CITY package /")||t.name.StartsWith("City look /");

 // One prefab holding every interior item: a child per item, a renderer per surface.
 static Material InteriorMaterial(string key){
  if(key=="clear")return MallCampusSetup.ClearGlass();
  string path=Out+"/Interior-"+key+".mat";var m=AssetDatabase.LoadAssetAtPath<Material>(path);
  if(!m){m=new Material(Shader.Find("Business Simulator/Interior Item"));AssetDatabase.CreateAsset(m,path);}
  m.shader=Shader.Find("Business Simulator/Interior Item");m.SetFloat("_Tiled",key=="item"?0:1);m.SetFloat("_TextureMix",key=="timber"?.75f:0);
  m.SetTexture("_BaseMap",AssetDatabase.LoadAssetAtPath<Texture2D>(key=="item"?"Assets/Prototype/Art/Interiors/Labels.png":key=="timber"?"Assets/Prototype/Art/Textures/wood_floor_Diffuse.jpg":"Assets/Prototype/Art/Interiors/none.png"));
  EditorUtility.SetDirty(m);return m;
 }
 static GameObject PrepareInteriorItems(){
  const string art="Assets/Prototype/Art/Interiors";
  var label=(TextureImporter)AssetImporter.GetAtPath(art+"/Labels.png");
  if(label.maxTextureSize!=2048||label.anisoLevel!=4||label.wrapMode!=TextureWrapMode.Repeat){label.maxTextureSize=2048;label.anisoLevel=4;label.wrapMode=TextureWrapMode.Repeat;label.mipmapEnabled=true;label.SaveAndReimport();}
  var source=AssetDatabase.LoadAssetAtPath<GameObject>(art+"/InteriorItems.glb");if(!source)throw new InvalidOperationException("Run tools/build-interior-items.py first.");
  var model=Object.Instantiate(source);var root=new GameObject("InteriorItems");var groups=new Dictionary<string,Transform>();
  foreach(var r in model.GetComponentsInChildren<MeshRenderer>()){
   int cut=r.name.IndexOf('-');string key=r.name[..cut],name=r.name[(cut+1)..];
   if(!groups.TryGetValue(name,out var item)){item=new GameObject(name).transform;item.SetParent(root.transform,false);groups[name]=item;}
   if(Vector3.Distance(r.transform.position,Vector3.zero)>.001f||Quaternion.Angle(r.transform.rotation,Quaternion.identity)>.1f||Vector3.Distance(r.transform.lossyScale,Vector3.one)>.001f)throw new InvalidOperationException("Interior item is not at its origin: "+r.name);
   var piece=new GameObject("Real "+key);piece.transform.SetParent(item,false);var mesh=r.GetComponent<MeshFilter>().sharedMesh;piece.AddComponent<MeshFilter>().sharedMesh=mesh;
   var draw=piece.AddComponent<MeshRenderer>();draw.sharedMaterial=InteriorMaterial(key);draw.shadowCastingMode=key=="clear"||mesh.vertexCount>16000?ShadowCastingMode.Off:ShadowCastingMode.On;
  }
  Object.DestroyImmediate(model);
  // Every item named in the game code must exist, so a room can never lose its furniture silently.
  var code=string.Join("\n",Directory.GetFiles("Assets/Prototype/Scripts","*.cs").Select(File.ReadAllText));
  var wanted=System.Text.RegularExpressions.Regex.Matches(code,"(?:Real\\(\\w+,|Put\\(|Wall\\(|Sides\\(|RealSize\\()\"([a-z_0-9]+)\"\\s*[,)]").Select(m=>m.Groups[1].Value).Concat(System.Text.RegularExpressions.Regex.Matches(code,"\"((?:dish|tech|product|plant|facing|bed)_[a-z_0-9]+)\"").Select(m=>m.Groups[1].Value)).Distinct().Where(n=>!n.EndsWith("_")).ToArray();
  var missing=wanted.Where(n=>!groups.ContainsKey(n)).ToArray();if(missing.Length>0)throw new InvalidOperationException("Interior items missing: "+string.Join(", ",missing));
  var prefab=PrefabUtility.SaveAsPrefabAsset(root,Out+"/InteriorItems.prefab");Object.DestroyImmediate(root);
  Debug.Log($"INTERIOR_ITEMS {groups.Count} items, {wanted.Length} named in code");return prefab;
 }
 [MenuItem("Business Simulator Comparison/Apply city look")]
 public static void ApplyFromMenu()=>Debug.Log(Apply());
 public static string Apply(){
  if(EditorApplication.isPlaying||!Application.dataPath.Replace('\\','/').EndsWith("/UnityComparison/Assets"))throw new InvalidOperationException("Use the stopped comparison editor.");
  Directory.CreateDirectory(Out);AssetDatabase.Refresh();materials.Clear();
  EditorSceneManager.OpenScene("Assets/Scenes/BusinessSimulatorWeb.unity");
  var bridge=Object.FindFirstObjectByType<BusinessGameBridge>();var data=JsonUtility.FromJson<SharedCityData>(bridge.sharedCityData.text);
  var shops=Commercial.Select(Prepare).ToArray();var homes=Homes.Select(Prepare).ToArray();
  var treeKinds=Trees.Distinct().ToDictionary(n=>n,Prepare);bridge.comparisonTrees=Trees.Select(n=>treeKinds[n]).ToArray();bridge.treePrefab=bridge.comparisonTrees[0];
  bridge.towerLooks=Towers.Select(Prepare).ToArray();bridge.tradeSymbols=Prepare("TradeSymbols");
  bridge.storefrontLooks=Storefronts.Select(Prepare).ToArray();
  // The first plain shells are no longer drawn; dropping them keeps them out of the download.
  bridge.restaurantExterior=bridge.marketExterior=null;bridge.restaurantExteriors=bridge.marketExteriors=Array.Empty<GameObject>();
  foreach(var front in bridge.storefrontLooks)foreach(string part in front.name.Contains("Market")?new[]{"base","upper","roof"}:new[]{"base","closed","terrace"})if(!front.GetComponentsInChildren<MeshRenderer>().Any(r=>r.name.EndsWith("-"+part)))throw new InvalidOperationException(front.name+" has no "+part);
  foreach(var tower in bridge.towerLooks)foreach(string part in new[]{"base","a","b","c","roof"})if(!tower.GetComponentsInChildren<MeshRenderer>().Any(r=>r.name.EndsWith("-"+part)))throw new InvalidOperationException(tower.name+" has no "+part);
  bridge.interiorItems=PrepareInteriorItems();
  bridge.comparisonPlane=CityDistricts.Airliner("AirlinerTeal");bridge.secondPlane=CityDistricts.Airliner("AirlinerCoral");bridge.comparisonBoats=CityDistricts.Boats();
  bridge.vehiclePrefabs=CityDistricts.Traffic();CityDistricts.Bikes(bridge);bridge.comparisonTruck=CityDistricts.Vehicle("Lorry","2f6f8a",.8f);bridge.signalModel=StreetFurniture.Signal();
  string path=AssetDatabase.GetAssetPath(bridge.sharedCityPrefab);var city=PrefabUtility.LoadPrefabContents(path);
  try{
   var occupancy=city.GetComponent<CityOccupancy>();var prints=occupancy.buildings.ToList();var doors=new List<CityDoor>();int homeCount=0,shopCount=0;
   for(int q=0;q<4;q++){
    string name="CITY neighbourhood "+q;var old=city.transform.Find(name);if(old)Object.DestroyImmediate(old.gameObject);prints.RemoveAll(f=>f.owner==name);
    var here=data.houses.Where(h=>(h.x<0?1:0)+(h.z<0?2:0)==q).ToArray();var group=new GameObject(name);group.transform.SetParent(city.transform,false);if(here.Length==0)continue;
    foreach(var h in here){
     int seed=Math.Abs((int)(h.x*7+h.z*13)+h.palette*11+h.style*3);var home=Object.Instantiate(homes[seed%homes.Length],group.transform);
     var b=BoundsOf(home);float scale=Mathf.Min(Mathf.Min(h.width>0?h.width:6.2f,7)/b.size.x,7.6f/b.size.z);
     // The kit faces -Z; house plots face +Z before their street angle is applied.
     home.transform.localScale=Vector3.one*scale;home.transform.localPosition=new(h.x,h.y,h.z);home.transform.localRotation=Quaternion.Euler(0,h.angle+180,0);
     prints.Add(new CityFootprint{owner=name,bounds=BoundsOf(home)});homeCount++;
     // The door of the kit (tools/build-city-look.py, home): 1.3 m from the middle, sill at .35 m. The import mirrors x.
     doors.Add(new CityDoor{at=home.transform.TransformPoint(new(-1.3f,.35f,-3.1f)),yaw=h.angle,size=scale});
    }
    Combine(group,"Homes"+q);
   }
   var kinds=File.ReadAllLines("../artifacts/city-look/commercial-kinds.txt").Select(l=>l.Trim().Split(' ')).ToDictionary(l=>l[0],l=>l[1]);var used=new Dictionary<string,int>();
   foreach(var site in data.parcels){
    var group=city.transform.Find("Parcel:"+site.id);if(!group||Math.Abs(site.x)<65&&Math.Abs(site.z)<65)continue;
    if(!group.Cast<Transform>().Any(Ours))continue; // Vacant land stays vacant.
    foreach(var child in group.Cast<Transform>().Where(Ours).ToArray())Object.DestroyImmediate(child.gameObject);
    prints.RemoveAll(f=>f.owner==group.name);
    int column=Mathf.RoundToInt(site.x/25),line=Mathf.RoundToInt(site.z/25);if(!kinds.TryGetValue(site.id,out string use))throw new InvalidOperationException("No use recorded for "+site.id+". Run tools/export-commercial-kinds.ts.");
    // Low buildings around the town centre keep the player's own businesses in view.
    if(use is not ("restaurant" or "cafe")&&site.x> -60&&site.x<115&&site.z> -60&&site.z<135)use="shop";
    var list=use=="hotel"?Hotels:use=="apartments"?Flats:use=="office"?Offices:use is "restaurant" or "cafe"?Dining:Shops;string family=list==Hotels?"hotels":list==Flats?"apartments":list==Offices?"offices":list==Dining?"restaurants and cafes":"shops";used.TryGetValue(family,out int turnNumber);used[family]=turnNumber+1;bool dining=list==Dining;
    var choice=dining?bridge.storefrontLooks.First(s=>s.name==list[use=="cafe"?1:turnNumber%list.Length]):shops[Array.IndexOf(Commercial,list[turnNumber%list.Length])];
    bool south=((column+line*2)%4+4)%4==0;var turn=Quaternion.Euler(0,south?0:180,0);
    var shop=Object.Instantiate(choice,group);shop.name="City look / "+choice.name;
    if(dining)foreach(var r in shop.GetComponentsInChildren<MeshRenderer>()){
     if(r.name.EndsWith("-terrace"))r.enabled=false;
     if(r.sharedMaterial.name=="City-paint")r.sharedMaterial=Painted(Awnings[turnNumber%Awnings.Length]);
    }
    var b=BoundsOf(shop);
    shop.transform.localScale=Vector3.one*(dining?Mathf.Min(15.8f/b.size.x,16.6f/b.size.z):Mathf.Min(1,Mathf.Min(15.4f/b.size.x,15.2f/b.size.z)));shop.transform.localRotation=turn;shop.transform.localPosition=new(site.x,.14f,site.z);
    b=BoundsOf(shop);shop.transform.localPosition+=new Vector3(site.x-b.center.x,0,site.z-b.center.z);
    prints.Add(new CityFootprint{owner=group.name,bounds=BoundsOf(shop)});
    var street=new GameObject("City look / street furniture "+"ABC"[shopCount%3]);street.transform.SetParent(group,false);street.transform.localPosition=new(site.x,.12f,site.z);street.transform.localRotation=turn;shopCount++;
   }
   if(homeCount!=data.houses.Length||shopCount<60)throw new InvalidOperationException($"Unexpected city contents: {homeCount} homes, {shopCount} shops.");
   Roads(city.transform);CityDistricts.Apply(city.transform,data,prints);GrassFieldSetup.Apply(city,data);
   occupancy.buildings=prints.ToArray();occupancy.doors=doors.ToArray();int removed=Walks(data,prints);
   PrefabUtility.SaveAsPrefabAsset(city,path);CityDistricts.GroundTraffic(data);File.WriteAllText(City+"/city.json",JsonUtility.ToJson(data));AssetDatabase.Refresh();
   bridge.sharedCityPrefab=AssetDatabase.LoadAssetAtPath<GameObject>(path);bridge.sharedCityData=AssetDatabase.LoadAssetAtPath<TextAsset>(City+"/city.json");
   bridge.viewCamera.farClipPlane=CityDistricts.ViewDistance;CityDistricts.Horizon();
   EditorUtility.SetDirty(bridge);EditorUtility.SetDirty(bridge.viewCamera);EditorSceneManager.SaveScene(EditorSceneManager.GetActiveScene());AssetDatabase.SaveAssets();
   string report=$"CITY_LOOK_APPLIED {homeCount} homes, {shopCount} commercial buildings ({string.Join(", ",used.Select(u=>u.Value+" "+u.Key))}), {prints.Count} footprints, {data.pedestrians.Length} pavement walks ({removed} removed)";
   File.WriteAllText("../artifacts/city-look/placement.txt",report);return report;
  }finally{PrefabUtility.UnloadPrefabContents(city);}
 }
 static void Roads(Transform city){
  var old=city.Find("City look road markings");if(old)Object.DestroyImmediate(old.gameObject);
  using var reader=new BinaryReader(File.OpenRead("../artifacts/city-look/road-markings.bytes"));int count=reader.ReadInt32();
  var p=new Vector3[count];var c=new Color[count];Vector3 V()=>new(reader.ReadSingle(),reader.ReadSingle(),reader.ReadSingle());
  for(int n=0;n<count;n++){p[n]=V();var k=V();c[n]=new(k.x,k.y,k.z,1);}
  var mesh=new Mesh{name="Road markings",indexFormat=IndexFormat.UInt32,vertices=p,colors=c,normals=Enumerable.Repeat(Vector3.up,count).ToArray(),uv=new Vector2[count],triangles=Enumerable.Range(0,count).ToArray()};mesh.RecalculateBounds();
  SaveMesh(mesh,Out+"/Road-markings.asset");
  var marks=new GameObject("City look road markings");marks.transform.SetParent(city,false);marks.AddComponent<MeshFilter>().sharedMesh=AssetDatabase.LoadAssetAtPath<Mesh>(Out+"/Road-markings.asset");
  var r=marks.AddComponent<MeshRenderer>();r.sharedMaterial=AssetDatabase.LoadAssetAtPath<Material>("Assets/Prototype/SharedCity/Material-marks.mat");r.shadowCastingMode=ShadowCastingMode.Off;
  var paving=AssetDatabase.LoadAssetAtPath<Material>("Assets/Prototype/SharedCity/Material-paving.mat");paving.SetFloat("_PavingJoints",1);paving.SetColor("_BaseColor",new Color(.74f,.72f,.66f));paving.SetFloat("_TextureMix",.12f);EditorUtility.SetDirty(paving);
 }
 // Keep the longest clear stretch of every pavement walk, as the CITY package step does.
 static int Walks(SharedCityData data,List<CityFootprint> prints){
  int removed=0;var kept=new List<SharedWalk>();
  foreach(var w in data.pedestrians??Array.Empty<SharedWalk>()){
   Vector3 a=new(w.start.x,w.start.y,w.start.z),b=new(w.end.x,w.end.y,w.end.z);int steps=Mathf.CeilToInt(Vector3.Distance(a,b)/.2f),start=-1,from=0,to=-1;
   for(int n=0;n<=steps;n++){
    var at=Vector3.Lerp(a,b,n/(float)steps);bool safe=!prints.Any(f=>BusinessGameBridge.FootprintContains(f.bounds,at,.45f));if(safe&&start<0)start=n;
    if((!safe||n==steps)&&start>=0){int end=safe?n:n-1;if(end-start>to-from){from=start;to=end;}start=-1;}
   }
   if(to-from<10){removed++;continue;}
   Vector3 s=Vector3.Lerp(a,b,from/(float)steps),e=Vector3.Lerp(a,b,to/(float)steps);
   if(prints.Any(f=>BusinessGameBridge.WalkIntersects(f.bounds,s,e,.32f))){removed++;continue;}
   kept.Add(new SharedWalk{start=new SharedPlacement{x=s.x,y=s.y,z=s.z},end=new SharedPlacement{x=e.x,y=e.y,z=e.z}});
  }
  data.pedestrians=kept.ToArray();return removed;
 }

 // Batch entry points: Unity.exe -batchmode -executeMethod CityLookSetup.ApplyBatch
 public static void ApplyBatch(){try{Debug.Log(Apply());Debug.Log(MallCampusSetup.Apply());Capture();EditorApplication.Exit(0);}catch(Exception e){Debug.LogException(e);EditorApplication.Exit(1);}}
 public static void ApplyAndBuildBatch(){
  try{Debug.Log(Apply());Debug.Log(MallCampusSetup.Apply());Capture();UnityMigrationBuild.Build();EditorApplication.Exit(File.ReadAllText("../artifacts/unity-comparison/web-build-result.json").Contains("Succeeded")?0:1);}
  catch(Exception e){Debug.LogException(e);EditorApplication.Exit(1);}
 }
 // Still pictures of the baked city, for a quick look before a full browser build.
 public static void Capture(){
  EditorSceneManager.OpenScene("Assets/Scenes/BusinessSimulatorWeb.unity");var bridge=Object.FindFirstObjectByType<BusinessGameBridge>();
  var data=JsonUtility.FromJson<SharedCityData>(bridge.sharedCityData.text);var city=Object.Instantiate(bridge.sharedCityPrefab);
  foreach(var name in new[]{"OuterLegacy","Airliner","FishingBoat","Yacht","Sailboat","PassengerTrain","FreightTrain"}){var t=city.transform.Find(name);if(t)t.gameObject.SetActive(false);}
  foreach(var t in data.trees){var tree=Object.Instantiate(bridge.comparisonTrees[Math.Abs(t.seed)%bridge.comparisonTrees.Length],new Vector3(t.x,.16f,t.z),Quaternion.Euler(0,t.seed%360,0));tree.transform.localScale*=t.scale*BusinessGameBridge.TreeVariety(t.seed);}
  Shader.SetGlobalFloat("_CityGrassDetail",1);
  var camera=bridge.viewCamera;camera.aspect=16/9f;camera.fieldOfView=42;var target=new RenderTexture(1600,900,24,RenderTextureFormat.ARGB32,RenderTextureReadWrite.sRGB){antiAliasing=4};
  void Shot(string file,Vector3 from,Vector3 at){
   camera.transform.position=from;camera.transform.LookAt(at);camera.targetTexture=target;camera.Render();RenderTexture.active=target;
   var image=new Texture2D(1600,900,TextureFormat.RGB24,false);image.ReadPixels(new Rect(0,0,1600,900),0,0);image.Apply();File.WriteAllBytes("../artifacts/city-look/unity-"+file+".png",image.EncodeToPNG());
   camera.targetTexture=null;RenderTexture.active=null;Object.DestroyImmediate(image);
  }
  Shot("wilds-factories",new(190,150,60),new(40,0,-260));Shot("wilds-homes",new(-60,90,120),new(-330,10,-40));Shot("wilds-lake",new(-60,70,-260),new(-150,8,-450));Shot("wilds-tunnel",new(330,34,-340),new(270,8,-480));Shot("wilds-far",new(350,280,390),new(90,2,35));
  Shot("industrial",new(238,78,-60),new(165,3,-165));Shot("factory",new(128,16,-88),new(100,6,-130));Shot("airport",new(575,90,95),new(440,3,-50));Shot("apron",new(405,18,8),new(450,4,-50));
  Shot("station",new(322,34,146),new(282,3,88));Shot("civic",new(6,42,150),new(-25,3,95));Shot("town",new(20,46,112),new(10,2,45));Shot("petrol",new(66,9,54),new(76,2,78));
  Shot("yard",new(110,5,-83),new(98,2,-98));Shot("cars",new(143,4,-88),new(150,1,-97));Shot("gate",new(428,5,-32),new(440,1.5f,-43));Shot("seats",new(476,3.4f,-46),new(470,1.2f,-54));Shot("bridge",new(170,34,215),new(278,8,370));Shot("bridge-far",new(330,30,230),new(278,10,600));Shot("jungle",new(-255,7,-30),new(-330,6,-36));Shot("jungle-high",new(-190,40,-30),new(-330,8,-40));
  Shot("commercial",new(204,62,144),new(146,2,48));Shot("homes",new(-92,48,92),new(-142,2,20));Shot("street",new(162.5f,5,170),new(150,5,120));
  // The mall name signs are added at runtime.
  Shot("trees",new(-12.5f,9,-116),new(8,2,-150));Shot("flowers",new(-5.4f,1.7f,-56.9f),new(-4.4f,.75f,-59));Shot("mall",new(48,62,34),new(2,2,-58));Shot("mall-lot",new(-4,9,-14),new(20,4,-58));Shot("mall-rear",new(66,55,-150),new(0,2,-70));
  Debug.Log("CITY_LOOK_CAPTURED");
 }
}
