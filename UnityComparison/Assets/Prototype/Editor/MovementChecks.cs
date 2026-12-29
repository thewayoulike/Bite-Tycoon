using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Assertions;
using Object=UnityEngine.Object;

public static class MovementChecks
{
 public static string Run(){
  var go=new GameObject("Movement regression check");
  try{
   var pose=go.AddComponent<PrototypePerson>();var actor=go.AddComponent<BusinessActor>();actor.pose=pose;actor.speed=1;actor.seatAtEnd=true;
   actor.Follow("blocked",new[]{Vector3.zero},false,true);actor.Step(.1f);
   Assert.IsFalse(pose.seated,"A blocked route must not seat a customer at the entrance.");
   var path=new[]{Vector3.zero,new Vector3(0,0,2),new Vector3(2,0,2)};
   go.transform.position=Vector3.zero;actor.Follow("arrival",path,false,false);
   for(int i=0;i<14;i++)actor.Step(.1f);
   var before=go.transform.position;
   Assert.IsTrue(before.x>0&&before.z==2,"Walk around the corner, never across it.");
   actor.Follow("arrival",path,false,false);actor.Step(.1f);
   Assert.IsTrue(go.transform.position.x>=before.x,"A service state update must not reset the route.");
   for(int i=0;i<20;i++)actor.Step(.1f);
   Assert.IsTrue(pose.seated);Assert.IsTrue((go.transform.position-path[2]).sqrMagnitude<.0001f);
   actor.seatAtEnd=false;actor.Follow("departure",path,true,false);actor.Step(.1f);
   Assert.IsFalse(pose.seated);Assert.IsTrue(pose.externallyWalking);Assert.IsFalse(pose.working);
   before=go.transform.position;actor.speed=0;actor.Step(.1f);Assert.AreEqual(before,go.transform.position);
   People();
   return "Movement checks passed: blocked seats, corner routes, state changes, departure, pause, personal space, supermarket places.";
  }finally{Object.DestroyImmediate(go);}
 }
 static void People(){
  var root=new GameObject("People spacing check");
  try{
   var crowd=new List<BusinessActor>();
   for(int n=0;n<6;n++){var go=new GameObject("person "+n);go.transform.SetParent(root.transform);var pose=go.AddComponent<PrototypePerson>();var a=go.AddComponent<BusinessActor>();a.pose=pose;a.speed=1;a.Follow("stand",new[]{Vector3.zero,Vector3.zero},false,false);a.Step(.1f);crowd.Add(a);}
   for(int n=0;n<120;n++)BusinessActor.MakeRoom(crowd,.03f);
   for(int a=0;a<6;a++)for(int b=0;b<a;b++)Assert.IsTrue(Vector3.Distance(crowd[a].transform.position,crowd[b].transform.position)>.45f,"Two people must never stand inside each other.");
   var leaver=crowd[0];leaver.vanishAtEnd=true;leaver.Follow("leave",new[]{leaver.transform.localPosition,new Vector3(0,0,-1)},false,false);
   for(int n=0;n<40&&leaver.gameObject.activeSelf;n++)leaver.Step(.1f);
   Assert.IsFalse(leaver.gameObject.activeSelf,"Whoever leaves must not stay in the doorway.");
   var places=root.AddComponent<BusinessShopPlaces>();
   foreach(int floor in new[]{0,1}){
    var ids=new HashSet<string>();for(int n=0;n<24;n++)ids.Add("v"+n);places.Keep(floor,ids);
    var taken=new List<Vector3>();var waiting=new List<string>();
    for(int n=0;n<24;n++){string id="v"+n;taken.Add(n%3==0?places.Till(id,waiting,2).at:places.Shelf(id,n%5).at);if(n%3==0)waiting.Add(id);}
    foreach(var role in new[]{"service","care","cleaner","maintenance","receiving","electronics","handling"})for(int n=0;n<3;n++)if(BusinessShopPlaces.Staff(role,n,floor,out var at,out _,out var who)){Assert.IsNotNull(who);taken.Add(at);}
    for(int a=0;a<taken.Count;a++){
     for(int b=0;b<a;b++)Assert.IsTrue(Vector3.Distance(taken[a],taken[b])>.5f,"Shared place on floor "+floor+": "+taken[a]+" / "+taken[b]);
     // The counters of the ground floor: 2.5 m wide, 2.9 m deep.
     if(floor==0)foreach(float x in new[]{-8.5f,-4.5f})Assert.IsFalse(Mathf.Abs(taken[a].x-x)<1.45f&&Mathf.Abs(taken[a].z+5.35f)<1.6f,"Somebody stands inside a till at "+taken[a]);
    }
   }
  }finally{Object.DestroyImmediate(root);}
 }
}
