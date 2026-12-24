using System;
using System.IO;
using System.Linq;
using System.Reflection;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using Object=UnityEngine.Object;

// Pictures of every hotel room, home, lobby and shared room, plus the furniture and food checks.
public static class InteriorCaptures
{
 const BindingFlags Hidden=BindingFlags.Instance|BindingFlags.NonPublic;
 public static void RunBatch(){
  int failed=0;
  void Check(string name,Action run){try{run();Debug.Log("INTERIOR_CHECK "+name+" passed");}catch(Exception e){failed++;Debug.Log("INTERIOR_CHECK "+name+" FAILED "+(e.InnerException??e));}}
  EditorSceneManager.OpenScene("Assets/Scenes/BusinessSimulatorWeb.unity");
  var bridge=Object.FindFirstObjectByType<BusinessGameBridge>();
  Check("rooms",()=>Debug.Log(RoomDesignChecks.Run()));
  Check("items",()=>ItemVisualChecks.Run(bridge));
  Check("captures",()=>Capture(bridge));
  EditorApplication.Exit(failed==0?0:1);
 }
 static object Call(BusinessGameBridge b,string name,params object[] values)=>typeof(BusinessGameBridge).GetMethods(Hidden|BindingFlags.Static).First(m=>m.Name==name&&m.GetParameters().Length==values.Length).Invoke(b,values);
 static void Capture(BusinessGameBridge b){
  var at=new Vector3(3000,0,3000);var all=new GameObject("Interior pictures");all.transform.position=at;
  GameObject Block(Transform parent,Vector3 p,Vector3 s,Material m){var o=GameObject.CreatePrimitive(PrimitiveType.Cube);o.transform.SetParent(parent,false);o.transform.localPosition=p;o.transform.localScale=s;o.GetComponent<Renderer>().sharedMaterial=m;return o;}
  var light=new GameObject("Fill").AddComponent<Light>();light.type=LightType.Point;light.range=30;light.intensity=45;light.color=new Color(1,.9f,.76f);
  var camera=b.viewCamera;camera.aspect=16/10f;camera.fieldOfView=42;var target=new RenderTexture(1600,1000,24,RenderTextureFormat.ARGB32,RenderTextureReadWrite.sRGB){antiAliasing=4};
  void Shot(string file,Vector3 from,Vector3 look){
   light.transform.position=look+Vector3.up*6;camera.transform.position=from;camera.transform.LookAt(look);camera.targetTexture=target;camera.Render();RenderTexture.active=target;
   var image=new Texture2D(1600,1000,TextureFormat.RGB24,false);image.ReadPixels(new Rect(0,0,1600,1000),0,0);image.Apply();File.WriteAllBytes("../artifacts/interiors/room-"+file+".png",image.EncodeToPNG());
   camera.targetTexture=null;RenderTexture.active=null;Object.DestroyImmediate(image);
  }
  string[] types={"standard","double","family","business","premium","suite","studio","onebed","twobed","penthouse"};
  for(int n=0;n<types.Length;n++){
   bool home=n>=6;float width=home?7:5.4f;var room=new GameObject("Room "+types[n]);room.transform.SetParent(all.transform,false);room.transform.localPosition=new((n%2)*9,0,n/2*30);
   Block(room.transform,new(0,-.02f,0),new(width,.04f,12),b.wood);foreach(int side in new[]{-1,1})Block(room.transform,new(side*width/2,1.5f,0),new(.1f,3,12),b.plaster);Block(room.transform,new(0,1.5f,6),new(width,3,.1f),b.plaster);
   Block(room.transform,new(width/2-1.2f,1.25f,3.5f),new(2.3f,2.5f,.1f),b.plaster);
   Call(b,"FurnishGuestRoom",room.transform,home?"apartments":"hotel",types[n],width,false);
  }
  for(int row=0;row<5;row++){var centre=at+new Vector3(4.5f,.5f,row*30);Shot("pair-"+row,centre+new Vector3(-2.5f,14.5f,-12.5f),centre+new Vector3(0,0,-.6f));Shot("bath-"+row,centre+new Vector3(-1,11,3),centre+new Vector3(0,0,4.2f));}
  foreach(var kind in new[]{"hotel","apartments"}){
   var lobby=new GameObject("Lobby "+kind);lobby.transform.SetParent(all.transform,false);lobby.transform.localPosition=new(60,0,kind=="hotel"?0:40);
   Block(lobby.transform,new(0,2.1f,10),new(22,4.5f,.2f),b.plaster);Call(b,"DecorateLobby",lobby.transform,new BusinessProperty{id=kind,kind=kind,name=kind,floors=5});
   foreach(int side in new[]{-1,1})Call(b,"Sofa",lobby.transform,new Vector3(side*6,.47f,2),0f);
   var c=lobby.transform.position;Shot("lobby-"+kind,c+new Vector3(-3,15,-17),c+new Vector3(0,0,.5f));Shot("lobby-"+kind+"-near",c+new Vector3(-8.5f,6,-7),c+new Vector3(-6,.5f,2.5f));
  }
  Object.DestroyImmediate(all);
 }
}
