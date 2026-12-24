using System;using System.IO;using System.Linq;using System.Text;using UnityEditor;using UnityEditor.SceneManagement;using UnityEngine;
public static class PlainProbe{
 public static void Run(){try{
  EditorSceneManager.OpenScene("Assets/Scenes/BusinessSimulatorWeb.unity");var bridge=UnityEngine.Object.FindFirstObjectByType<BusinessGameBridge>();
  var city=UnityEngine.Object.Instantiate(bridge.sharedCityPrefab);var s=new StringBuilder();
  foreach(Transform g in city.transform){
   var rs=g.GetComponentsInChildren<MeshRenderer>(true);if(rs.Length==0){s.AppendLine(g.name+" EMPTY");continue;}
   if(rs.Length>0){var b=rs[0].bounds;foreach(var r in rs)b.Encapsulate(r.bounds);
   s.AppendLine($"{g.name} active={g.gameObject.activeSelf} c=({b.center.x:F1},{b.center.y:F1},{b.center.z:F1}) size=({b.size.x:F1},{b.size.y:F1},{b.size.z:F1}) kids="+string.Join(" ; ",g.Cast<Transform>().Select(c=>c.name+"/"+string.Join(",",c.GetComponentsInChildren<MeshRenderer>(true).Select(r=>r.sharedMaterial?r.sharedMaterial.name:"-").Distinct().Take(4))).Distinct().Take(8)));}
  }
  foreach(var f in city.GetComponent<CityOccupancy>().buildings)s.AppendLine($"PRINT {f.owner} {f.bounds.center.x:F1},{f.bounds.center.z:F1} size {f.bounds.size}");
  File.WriteAllText("../artifacts/city-look/probe.txt",s.ToString());EditorApplication.Exit(0);
 }catch(Exception e){Debug.LogException(e);EditorApplication.Exit(1);}}
}
