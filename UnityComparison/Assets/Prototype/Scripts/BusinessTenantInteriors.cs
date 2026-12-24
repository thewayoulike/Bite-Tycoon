using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;

public sealed class BusinessAmbientRoute : MonoBehaviour
{
 public BusinessActor actor;public Vector3[] points;public int stage;float dwell;
 public void Initialize(BusinessActor a,Vector3[] route,int offset){if(points!=null)return;actor=a;points=route;stage=offset%points.Length;transform.localPosition=points[stage];actor.Direct(transform.localPosition);dwell=1+offset%4;}
 void Update(){if(points==null||actor.speed<=0)return;if(dwell>0){dwell-=Time.deltaTime*actor.speed;if(dwell<=0){stage=(stage+1)%points.Length;actor.Follow("ambient:"+stage,new[]{transform.localPosition,points[stage]},false,false);}return;}if(Vector3.Distance(transform.localPosition,points[stage])<.06f)dwell=stage==2?7:1.5f;}
}
public sealed partial class BusinessGameBridge
{
 void MallTenantPeople(BusinessProperty p,HashSet<string> live)
 {
  var fitout=interior.transform.Find("Mall fitout");if(!fitout||frame.hours<8||frame.hours>=22)return;
  foreach(var u in frame.units??Array.Empty<BusinessUnit>())if(u.occupied&&u.index/4==frame.floor){
   var shop=fitout.Find("Lease unit "+u.index);if(!shop)continue;
   Vector3 P(Vector3 pt)=>interior.transform.InverseTransformPoint(shop.TransformPoint(pt));
   string staff="tenant:staff:"+u.index;live.Add(staff);
   var worker=Actor(staff,P(new(2.5f,0,3.5f)),false,180,u.index,new BusinessPerson{id="theo",height=1.77f});worker.Direct(P(new(2.5f,0,3.5f)));
   for(int n=0;n<3;n++){
    string id="tenant:shopper:"+u.index+":"+n;live.Add(id);
    var actor=Actor(id,P(new(0,0,-5.2f)),false,0,u.index+n,new BusinessPerson{id=new[]{"noah","sofia","daniel","mei","layla","amira"}[(u.index*3+n)%6],height=1.7f+(n%2)*.1f});
    var route=actor.GetComponent<BusinessAmbientRoute>();if(!route)route=actor.gameObject.AddComponent<BusinessAmbientRoute>();
    route.Initialize(actor,new[]{P(new(0,0,-5.2f)),P(new(0,0,-3.2f)),P(new(0,0,-.5f)),P(new(0,0,-3.2f))},n);
   }
  }
 }

}
