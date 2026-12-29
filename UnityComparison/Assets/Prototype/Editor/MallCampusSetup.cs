using System;
using System.IO;
using System.Linq;
using System.Collections.Generic;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using Object=UnityEngine.Object;

// Willow Galleria campus: clears its land, then adds the car park and forecourt
// from tools/build-mall-campus.py. Layout: tools/mall-campus.json. City data comes from
// tools/prepare-comparison-mall.ts. Safe to run again; the mall building is drawn at runtime.
public static class MallCampusSetup
{
 const string Folder="Assets/ComparisonPrepared/MallSite",Name="Mall campus";
 // JsonUtility cannot read nested arrays, so the rectangles are repeated here and checked.
 static readonly Rect[] Cuts={Rect.MinMaxRect(-9.25f,-65.9f,34.2f,-15.75f),Rect.MinMaxRect(-34.6f,-90.7f,34.6f,-65.9f),Rect.MinMaxRect(-34.6f,-109.6f,15.4f,-90.7f)};
 static readonly string[] Cleared={"Central roads ","Outer roads ","Original district ","Market district "};
 static readonly Bounds Wing=Box(10.8f,-90,33,-61,22),Tower=Box(3,-72.8f,16.3f,-60.4f,26),Fountain=Box(-4.95f,-64.35f,-.25f,-60.4f,2);
 static Bounds Box(float x0,float z0,float x1,float z1,float height)=>new(new((x0+x1)/2,height/2,(z0+z1)/2),new(x1-x0,height,z1-z0));
 static bool Inside(float x,float z,float margin=0)=>Cuts.Any(c=>x>c.xMin-margin&&x<c.xMax+margin&&z>c.yMin-margin&&z<c.yMax+margin);
 static Material Shared(string key)=>AssetDatabase.LoadAssetAtPath<Material>("Assets/Prototype/SharedCity/Material-"+key+".mat");

 public static string Apply(){
  if(EditorApplication.isPlaying||!Application.dataPath.Replace('\\','/').EndsWith("/UnityComparison/Assets"))throw new InvalidOperationException("Use the stopped comparison editor.");
  string plan=File.ReadAllText("../tools/mall-campus.json").Replace(" ","");
  foreach(var c in Cuts)if(!plan.Contains(FormattableString.Invariant($"[{c.xMin},{c.yMin},{c.xMax},{c.yMax}]")))throw new InvalidOperationException("tools/mall-campus.json and MallCampusSetup disagree about "+c);
  Directory.CreateDirectory(Folder);AssetDatabase.Refresh();EditorSceneManager.OpenScene("Assets/Scenes/BusinessSimulatorWeb.unity");
  var bridge=Object.FindFirstObjectByType<BusinessGameBridge>();string path=AssetDatabase.GetAssetPath(bridge.sharedCityPrefab);var city=PrefabUtility.LoadPrefabContents(path);
  try{
   foreach(string old in new[]{Name,"Galleria public plaza","Mall hall","Mall wing"}){var previous=city.transform.Find(old);if(previous)Object.DestroyImmediate(previous.gameObject);}
   var changed=new List<string>();var written=new HashSet<string>();
   foreach(var filter in city.GetComponentsInChildren<MeshFilter>(true)){
    // Only streets and background district scenery: homes, parcels and the hidden
    // train and boat templates also have geometry near the origin.
    if(!filter.sharedMesh||!Cleared.Any(prefix=>filter.name.StartsWith(prefix)))continue;
    var r=filter.GetComponent<Renderer>();if(!Cuts.Any(c=>Overlaps(r.bounds,c)))continue;
    if(filter.transform.localToWorldMatrix!=Matrix4x4.identity){Debug.LogWarning("MALL_CAMPUS skipped moved mesh "+filter.name);continue;}
    // Kerbs and pavements beside the open streets stay in place.
    bool edging=filter.name.StartsWith("Central")&&(filter.name.EndsWith("paving")||filter.name.EndsWith("details"));
    var mesh=filter.sharedMesh;int before=(int)mesh.GetIndexCount(0);bool own=AssetDatabase.GetAssetPath(mesh).StartsWith(Folder);
    foreach(var c in Cuts)mesh=ComparisonMallSite.Subtract(mesh,edging&&c==Cuts[0]?Rect.MinMaxRect(-9.05f,-66,34.05f,-15.95f):c);
    mesh.name=filter.name+" / campus";int after=mesh.vertexCount;if(after==before&&own){Object.DestroyImmediate(mesh);continue;}
    if(!written.Add(filter.name))throw new InvalidOperationException("Two city meshes share the name "+filter.name);
    string asset=Folder+"/Campus-"+filter.name.Replace(' ','-').Replace('/','-')+".asset";
    ComparisonMallSite.SaveMesh(mesh,asset);filter.sharedMesh=AssetDatabase.LoadAssetAtPath<Mesh>(asset);changed.Add(filter.name+" "+before/3+">"+after/3);
   }
   var root=new GameObject(Name).transform;root.SetParent(city.transform,false);
   var source=AssetDatabase.LoadAssetAtPath<GameObject>("Assets/Prototype/Art/CityLook/MallCampus.glb");if(!source)throw new InvalidOperationException("Run tools/build-mall-campus.py first.");
   var model=Object.Instantiate(source,root);
   foreach(var r in model.GetComponentsInChildren<MeshRenderer>()){
    string key=r.sharedMaterial.name.Replace(" (Instance)","").Split('.')[0];
    r.sharedMaterial=key is "paving" or "road" or "marks"?Shared(key):key=="clear"?ClearGlass():CityLookSetup.Surface(key=="solid"?"clean":key);
    r.shadowCastingMode=key is "paving" or "road" or "marks" or "clear"?ShadowCastingMode.Off:ShadowCastingMode.On;
    // BusinessWalkSurface finds walkable ground by these names.
    r.name=key=="paving"?"Mall campus paving":key=="road"?"Mall campus roads road":"Mall campus "+key;
   }
   var all=root.GetComponentsInChildren<Renderer>();var size=all[0].bounds;foreach(var r in all)size.Encapsulate(r.bounds);
   if(Mathf.Abs(size.min.x+34.6f)>.6f||Mathf.Abs(size.max.x-34.6f)>.6f||Mathf.Abs(size.min.z+109.6f)>.6f||Mathf.Abs(size.max.z+15.75f)>.6f)throw new InvalidOperationException("Campus model is misplaced: "+size);
   // One building in two models: the hall opens up when the player walks inside.
   foreach(string part in new[]{"Hall","Wing"}){
    var file=AssetDatabase.LoadAssetAtPath<GameObject>("Assets/Prototype/Art/CityLook/Mall"+part+".glb");if(!file)throw new InvalidOperationException("Run tools/build-mall-building.py first.");
    var building=new GameObject(part=="Hall"?"Mall hall":"Mall wing").transform;building.SetParent(city.transform,false);var body=Object.Instantiate(file,building);
    foreach(var r in body.GetComponentsInChildren<MeshRenderer>()){
     string key=r.sharedMaterial.name.Replace(" (Instance)","").Split('.')[0];r.sharedMaterial=key=="clear"?ClearGlass():CityLookSetup.Surface(key=="solid"?"clean":key); // New, well-kept walls: no cracks.
     r.shadowCastingMode=key=="clear"?ShadowCastingMode.Off:ShadowCastingMode.On;r.name=building.name+" "+key;
    }
    var parts=building.GetComponentsInChildren<Renderer>();var extent=parts[0].bounds;foreach(var r in parts)extent.Encapsulate(r.bounds);
    if(part=="Wing"?extent.min.x<10||extent.max.x>34.3f:extent.min.x< -34.3f||extent.max.x>18.2f||extent.max.z> -57)throw new InvalidOperationException("Mall "+part+" is misplaced: "+extent);
   }
   void Sign(string text,Vector3 at,float width,float height,float yaw,Color colour){
    var sign=new GameObject("Mall sign / "+text).transform;sign.SetParent(root,false);
    var label=sign.gameObject.AddComponent<TextMesh>();label.font=Resources.GetBuiltinResource<Font>("LegacyRuntime.ttf");label.text=text;label.fontSize=80;label.characterSize=.12f;label.anchor=TextAnchor.MiddleCenter;label.alignment=TextAlignment.Center;label.color=colour;
    var r=sign.GetComponent<Renderer>();r.sharedMaterial=bridge.fontMaterial;r.shadowCastingMode=ShadowCastingMode.Off;var b=r.bounds;sign.localScale=Vector3.one*Mathf.Min(width/b.size.x,height/b.size.y);sign.localPosition=at;sign.localRotation=Quaternion.Euler(0,yaw,0);
   }
   var ivory=new Color(.96f,.9f,.76f);
   // Text reads along its own +Z, so 180 degrees faces north to the town centre.
   foreach(int side in new[]{-1,1}){
    float z=-19.6f+side*.29f,yaw=side>0?180:0;
    Sign("P",new(12.6f,7.3f,z),1.6f,1.5f,yaw,ivory);Sign("WILLOW\nGALLERIA",new(12.6f,5.3f,z),1.75f,1,yaw,ivory);Sign("CUSTOMER\nPARKING",new(12.6f,3.9f,z),1.5f,.6f,yaw,ivory);
   }
   foreach(var grass in city.GetComponentsInChildren<NaturalGrassPatches>(true))foreach(var tile in grass.tiles){tile.points=tile.points.Where(p=>!Inside(p.x,p.z,.25f)).ToArray();tile.matrices=null;}
   var occupancy=city.GetComponent<CityOccupancy>();
   occupancy.buildings=occupancy.buildings.Where(f=>f.owner!=Name&&(f.owner.StartsWith("Parcel:")||f.owner.StartsWith("Lot:")||!Inside(f.bounds.center.x,f.bounds.center.z)))
    .Concat(new[]{Wing,Tower,Fountain}.Select(b=>new CityFootprint{owner=Name,bounds=b})).ToArray();
   PrefabUtility.SaveAsPrefabAsset(city,path);AssetDatabase.SaveAssets();
   string report="MALL_CAMPUS_APPLIED "+changed.Count+" city meshes cleared: "+string.Join("; ",changed);
   File.WriteAllText("../artifacts/unity-comparison/mall-site-layout.txt",report);return report;
  }finally{PrefabUtility.UnloadPrefabContents(city);}
 }
 internal static Material ClearGlass(){
  string path=Folder+"/Mall-clear-glass.mat";var m=AssetDatabase.LoadAssetAtPath<Material>(path);
  if(!m){m=new Material(Shader.Find("Business Simulator/Terminal Glass"));AssetDatabase.CreateAsset(m,path);}
  m.SetFloat("_Opacity",.2f);EditorUtility.SetDirty(m);return m;
 }
 static bool Overlaps(Bounds b,Rect r)=>b.min.x<r.xMax&&b.max.x>r.xMin&&b.min.z<r.yMax&&b.max.z>r.yMin;
}
