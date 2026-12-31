using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;

[Serializable] public class SharedMeshEntry {public string name,group,file,surface;}
[Serializable] public class SharedPlacement {public float x,y,z,scale,angle,width;public int seed,palette,style;}
[Serializable] public class SharedCar {public float x,z,lotX,lotZ;public string color,style;}
[Serializable] public class SharedStack {public float x,z,top,radius;}
[Serializable] public class SharedPalette {public string siding,roof,trim,accent;}
[Serializable] public class SharedFlight {public float duration;public SharedPlacement[] points;}
[Serializable] public class SharedTraffic {public float length;public SharedPlacement[] points;}
[Serializable] public class SharedView {public string id;public float[] target,position;}
[Serializable] public class SharedSite {public string id;public float x,z;}
[Serializable] public class SharedWalk {public SharedPlacement start,end;}
[Serializable] public class SharedCityData {public SharedMeshEntry[] meshes;public SharedPlacement[] houses,trees;public SharedCar[] cars;public SharedStack[] stacks;public SharedPalette[] palettes;public SharedFlight[] flights;public SharedTraffic[] traffic;public SharedWalk[] pedestrians;public SharedView[] views;public SharedSite[] parcels,lots;}

public sealed partial class BusinessGameBridge
{
 public GameObject sharedCityPrefab;public TextAsset sharedCityData;
 SharedCityData cityData;Transform sharedCity;readonly List<Transform> flyingPlanes=new(),ambientPeople=new();readonly List<ParticleSystem> factorySmoke=new();float nextCrowdCheck;
 readonly Dictionary<string,Transform> sceneryTemplates=new();Transform freight;
 // Neighbouring trees of one kind differ in size.
 public static float TreeVariety(int seed)=>.92f+Math.Abs(seed*7919%97)/97f*.34f;
 void BuildSharedCity()
 {
  PrepareWorldMaterials();cityData=JsonUtility.FromJson<SharedCityData>(sharedCityData.text);
  sharedCity=Instantiate(sharedCityPrefab).transform;sharedCity.name="City from the existing game";
  walkSurface=sharedCity.gameObject.AddComponent<BusinessWalkSurface>();walkSurface.Initialize(sharedCity);
  foreach(string name in new[]{"Airliner","FishingBoat","Yacht","Sailboat","PassengerTrain","FreightTrain"}){var source=sharedCity.Find(name);source.gameObject.SetActive(false);sceneryTemplates[name]=source;}
  CreateWater(sharedCity);
  if(comparisonPlane){var plane=ImportedAirlinerTemplate(sharedCity,comparisonPlane);plane.gameObject.SetActive(false);sceneryTemplates["Airliner"]=plane;}
  for(int i=0;i<2;i++){var plane=SceneryCopy("Airliner","Arrivals and departures");flyingPlanes.Add(plane);}
  if(secondPlane){var plane=ImportedAirlinerTemplate(sharedCity,secondPlane);plane.gameObject.SetActive(false);sceneryTemplates["Second airliner"]=plane;}
  // Nose in at gates 1 to 3, with the jet bridges at their forward doors.
  foreach(float z in new[]{-73f,-45f,-17f}){var plane=SceneryCopy(z==-45&&secondPlane?"Second airliner":"Airliner","Parked aircraft");plane.localPosition=new(436,1.87f,z);plane.localRotation=Quaternion.Euler(0,90,0);}
  foreach(var source in comparisonBoats){var template=Instantiate(source,sharedCity).transform;template.gameObject.SetActive(false);sceneryTemplates[source.name]=template;}
  for(int i=0;i<11;i++){
   string style=i==7||i==9?"Yacht":i==8||i==10?"Sailboat":"FishingBoat";
   if(comparisonBoats.Length==3)style=i is 0 or 2?"OldRowboat":i is 5 or 6?"MotorboatBlue":i==7?"MotorboatWhite":style;
   boats.Add(SceneryCopy(style,"Harbour boat"));
  }
  train=SceneryCopy("PassengerTrain","Eastport passenger train");freight=SceneryCopy("FreightTrain","Industrial freight train");
  foreach(var t in cityData.trees){if(!treePrefab)break;var source=comparisonTrees.Length>0?comparisonTrees[Math.Abs(t.seed)%comparisonTrees.Length]:treePrefab;var tree=Instantiate(source,new Vector3(t.x,.16f,t.z),Quaternion.Euler(0,t.seed%360,0),sharedCity).transform;tree.localScale*=t.scale*TreeVariety(t.seed);trees.Add(tree);}
  for(int n=0;n<12;n++){var tree=Instantiate(treePrefab,new Vector3(535,0,-100+n*15),Quaternion.identity,sharedCity).transform;tree.localScale*=.85f;trees.Add(tree);}
  var parkable=vehiclePrefabs.Where(v=>v.name.StartsWith("Car")).ToArray();if(parkable.Length==0)parkable=vehiclePrefabs;
  int bay=0;foreach(var p in cityData.cars){bool two=bikePrefabs!=null&&bikePrefabs.Length>0&&p.style!="truck"&&++bay%9==4;if(two)for(int i=0;i<2;i++){var bike=ParkedBike(bay/9*2+i+(bay%2)*3,new(p.x-.55f+i*1.1f,.15f,p.z),0);parkedCars.Add(bike);parkingSites[bike]=new(p.lotX,p.lotZ);}else if(p.style=="truck")Truck(sharedCity,new(p.x,.15f,p.z));else if(parkable.Length>0){var car=Instantiate(parkable[Math.Abs((int)p.x*3+(int)p.z)%parkable.Length],sharedCity).transform;car.localPosition=new(p.x,.15f,p.z);FitModel(car,2.3f,4.8f);parkedCars.Add(car);parkingSites[car]=new(p.lotX,p.lotZ);}}
  for(int n=0;n<12;n++){var car=Instantiate(parkable[n%parkable.Length],sharedCity).transform;car.localPosition=new(466+n%6*6.4f,.18f,44+n/6*20);FitModel(car,2.3f,4.8f);parkedCars.Add(car);}
  for(int n=0;n<(cityData.traffic?.Length??0)*2;n++){var car=Instantiate(vehiclePrefabs[n%vehiclePrefabs.Length],sharedCity).transform;bool lorry=!parkable.Contains(vehiclePrefabs[n%vehiclePrefabs.Length]);car.name=(lorry?"Road traffic lorry ":"Road traffic ")+n;if(!lorry)FitModel(car,2.3f,4.8f);cars.Add(car);}
  AddBikes();
  // A difference in height far too small to see tells VehicleFinish.hlsl who is driving, which number is on the plate, and which cars are parked.
  void Mark(Transform car,float code){var s=car.localScale;s.y/=code;car.localScale=s;}
  for(int n=0;n<cars.Count;n++)if(!Slim(cars[n]))Mark(cars[n],1.002f+n*37%500/50000f);foreach(var car in parkedCars)if(car.name!="Parked bike")Mark(car,.9994f);
  CreateTrafficSignals();foreach(var t in parkedCars.Concat(cars).Concat(trees))DrawTogether(t);DrawRepeats(sharedCity);
  foreach(var stack in cityData.stacks)
  {
   var smoke=new GameObject("Wind-driven factory smoke").AddComponent<ParticleSystem>();smoke.transform.SetParent(sharedCity,false);smoke.transform.localPosition=new(stack.x,stack.top,stack.z);
   var main=smoke.main;main.startSpeed=1.2f;main.startLifetime=9;main.startSize=stack.radius*2;main.startColor=new Color(.66f,.69f,.69f,.24f);main.maxParticles=28;main.simulationSpace=ParticleSystemSimulationSpace.World;
   var emission=smoke.emission;emission.rateOverTime=2.6f;var velocity=smoke.velocityOverLifetime;velocity.enabled=true;velocity.space=ParticleSystemSimulationSpace.World;velocity.x=.85f;velocity.y=.8f;
   var size=smoke.sizeOverLifetime;size.enabled=true;size.size=new ParticleSystem.MinMaxCurve(1,AnimationCurve.Linear(0,.4f,1,2.8f));smoke.GetComponent<ParticleSystemRenderer>().sharedMaterial=smokeMaterial;factorySmoke.Add(smoke);
  }
  for(int n=0;n<14;n++)AmbientPerson(new(510.7f+n%3*.8f,.58f,-85+n*5.2f),new(510.7f+n%3*.8f,.58f,-77+n*5.2f),n,true);
  foreach(var actor in ambientPeople.ToArray())Stroll(actor,t=>new(511.5f,.58f,t),-85,-9,.75f,false);int seats=ambientPeople.Count;
  for(int n=0;n<12;n++)AmbientPerson(new(480+n%3*2,.95f,-80+n*6),new(480+n%3*2,.95f,-76+n*6),40+n,true);
  foreach(var actor in ambientPeople.Skip(seats).ToArray()){float x=actor.position.x;Stroll(actor,t=>new(x,.95f,t),-80,-10,.35f,false);}
  var checkinSign=Group(sharedCity,"Terminal check-in sign");checkinSign.localPosition=new(493.6f,5.2f,-59);checkinSign.localRotation=Quaternion.Euler(0,-90,0);Label(checkinSign,"CHECK-IN  /  DEPARTURES",Vector3.zero,1.1f);
  for(int n=0;n<8;n++)AmbientPerson(new(-190+n*47,.45f,285),new(-180+n*47,.45f,285),20+n,false);
  foreach(var actor in ambientPeople.Where(a=>a.name=="Promenade pedestrian").ToArray()){float x=actor.position.x;Stroll(actor,t=>new(t,.45f,284.6f),Mathf.Max(-215,x-60),Mathf.Min(215,x+70),.9f,true);}
  int walker=80;
  LoadWalkways();for(int n=0;n<84;n++)StreetWalker(400+n);
  // The walks of the mall grounds; every other pavement belongs to the walkers above.
  foreach(var walk in cityData.pedestrians??Array.Empty<SharedWalk>()){if(walk.start.y>.2f)continue;
   AmbientPerson(new(walk.start.x,walk.start.y,walk.start.z),new(walk.end.x,walk.end.y,walk.end.z),walker++,false);
   Vector3 from=new(walk.start.x,.12f,walk.start.z),way=new(walk.end.x-walk.start.x,0,walk.end.z-walk.start.z);float far=way.magnitude;way/=far;Stroll(ambientPeople[^1],t=>from+way*t,0,far,.5f,true);
  }
  AddStrollers();AddBeachPeople();AddCrew();AddLanterns();
  CreateWeather();MapCurrents();MapLake();LoadShade();
  // Position every transport before the first rendered frame, even while the
  // browser state is loading or the Unity editor is being previewed on its own.
  UpdateSharedCity();AnimateScenery();
 }
 readonly List<Transform> parkedCars=new();
 readonly Dictionary<Transform,Vector2> parkingSites=new();
 readonly HashSet<Vector2> redevelopedParking=new();
 Transform SceneryCopy(string template,string name){var copy=Instantiate(sceneryTemplates[template],sharedCity);copy.name=name;copy.gameObject.SetActive(true);return copy;}
 Transform ImportedAirlinerTemplate(Transform parent,GameObject source){
  var root=Group(parent,"Airliner aligned to flight direction");
  var model=Instantiate(source,root).transform;
  // Measured imported tail fin is at +X: the nose is -X, but flight paths use +Z.
  // Correct the mesh in a child so heading, climb and parked bearings share one convention.
  model.localRotation=Quaternion.Euler(0,90,0);model.localPosition=new(0,.2f,0);
  return root;
 }
 void FitModel(Transform model,float width,float depth)
 {
  var renderers=model.GetComponentsInChildren<Renderer>();if(renderers.Length==0)return;var b=renderers[0].bounds;foreach(var r in renderers)b.Encapsulate(r.bounds);
  float factor=Mathf.Min(1,width/Mathf.Max(.1f,b.size.x),depth/Mathf.Max(.1f,b.size.z));model.localScale*=factor;
 }
 void Truck(Transform parent,Vector3 position)
 {
  if(comparisonTruck){var imported=Instantiate(comparisonTruck,parent);imported.name="Comparison factory delivery truck";imported.transform.localPosition=position;return;}
  var truck=Group(parent,"Factory delivery truck");truck.localPosition=position;
  Box(truck,"Chassis",new(0,.6f,0),new(2.2f,.25f,5),metal);Box(truck,"Cargo box",new(0,1.65f,-.7f),new(2.1f,2,3.4f),plaster);Box(truck,"Cab",new(0,1.2f,1.7f),new(2.1f,1.6f,1.6f),ColorMat("527384"));Box(truck,"Windscreen",new(0,1.6f,2.51f),new(1.8f,.7f,.05f),glass);
  foreach(int side in new[]{-1,1})foreach(float axle in new[]{-1.7f,1.6f})Sphere(truck,"Tyre",new(side*1.06f,.5f,axle),new(.23f,.8f,.8f),metal);
 }
 BusinessWalkSurface walkSurface;
 readonly Dictionary<Transform,int> walkerSeeds=new();readonly HashSet<Transform> namedWalkers=new();
 Transform WalkerBody(Transform actor,int seed){
  var turn=actor.rotation;actor.rotation=Quaternion.identity;var model=Instantiate(peoplePrefabs[seed%peoplePrefabs.Length],actor).transform;
  var rs=model.GetComponentsInChildren<Renderer>();var b=rs[0].bounds;foreach(var r in rs)b.Encapsulate(r.bounds);float scale=1.74f/b.size.y;model.localScale*=scale;model.localPosition=new(0,-(b.min.y-actor.position.y)*scale,0);
  actor.rotation=turn;return model;
 }
 // Walkers close enough to recognise are people from the cast. They go back to a shared body when out of sight, so memory stays bounded.
 void NameWalkers(HashSet<Transform> nearby){
  var eye=viewCamera.transform.position;
  foreach(var actor in namedWalkers.Where(a=>!nearby.Contains(a)||(a.position-eye).sqrMagnitude>130*130).ToArray()){
   namedWalkers.Remove(actor);var cast=actor.GetComponent<BusinessCast>();var pose=actor.GetComponent<PrototypePerson>();if(cast)Destroy(cast);
   var old=pose.model;pose.SetModel(WalkerBody(actor,walkerSeeds[actor]));if(old)Destroy(old.gameObject);
  }
  if(frame==null||frame.fast||IsInteriorView())return;
  foreach(var actor in nearby.Where(a=>!namedWalkers.Contains(a)&&(a.position-eye).sqrMagnitude<90*90).OrderBy(a=>(a.position-eye).sqrMagnitude).Take(Mathf.Max(0,26-namedWalkers.Count)).ToArray()){
   namedWalkers.Add(actor);actor.gameObject.AddComponent<BusinessCast>().LoadPerson(BusinessCast.Walker(walkerSeeds[actor]),actor.GetComponent<PrototypePerson>(),keepStandIn:true);
  }
 }
 void AmbientPerson(Vector3 start,Vector3 end,int seed,bool luggage)
 {
  var actor=Group(sharedCity,luggage?"Airport passenger":"Promenade pedestrian");actor.position=start;var model=WalkerBody(actor,seed);walkerSeeds[actor]=seed;
  var pose=actor.gameObject.AddComponent<PrototypePerson>();pose.model=model;pose.routeA=start;pose.routeB=end;pose.phase=seed*.8f;pose.outdoors=true;
  if(!luggage)pose.walkSurface=walkSurface;
  if(luggage)Real(actor,"suitcase",new(.42f,0,-.22f),90,null,new[]{"405B6A","B5734F","3F6F5A","8E6F7B"}[Math.Abs(seed)%4],"Suitcase");ambientPeople.Add(actor);
 }
 void UpdateSharedCity()
 {
  if(!sharedCity)return;
  Shader.SetGlobalFloat("_CitySnow",frame?.snow??0);Shader.SetGlobalFloat("_CityRain",frame?.rain??0);Shader.SetGlobalFloat("_CityNight",nightLevel);
  Shader.SetGlobalFloat("_CityGrassDetail",frame?.fast==true?0:1);Shader.SetGlobalFloat("_CityWind",frame?.wind??0);
  UpdateBusinessSigns(frame?.night==true);
  for(int i=0;i<flyingPlanes.Count;i++)
  {
   var path=cityData.flights[i];float t=Mathf.Repeat(cityNow+(i==0?16:35),path.duration)/path.duration*(path.points.Length-1);int index=Mathf.FloorToInt(t);var a=path.points[index];var b=path.points[Mathf.Min(index+1,path.points.Length-1)];Vector3 from=new(a.x,a.y,a.z),to=new(b.x,b.y,b.z);flyingPlanes[i].position=Vector3.Lerp(from,to,t-index);if((to-from).sqrMagnitude>.0001f)flyingPlanes[i].rotation=Quaternion.LookRotation(to-from);
  }
  for(int i=0;i<boats.Count;i++)
  {
   bool moving=i>=6&&i<=8;var berth=Berths[i];float x=berth.x,z=berth.y,t=cityNow+i*2;
   PlaceBoat(i,x+(moving?Mathf.Sin(t*.035f)*32:0),z+(moving?Mathf.Cos(t*.035f)*22:0),moving?Mathf.Atan2(Mathf.Cos(t*.035f)*32,-Mathf.Sin(t*.035f)*22)*Mathf.Rad2Deg:berth.z,moving,Time.time+i*2);
  }
  Shader.SetGlobalVectorArray("_BoatAt",boatAt);Shader.SetGlobalVectorArray("_BoatMove",boatMove);
  if(train){train.position=new(274.5f,0,PassengerTrainPosition(cityNow+66));FollowTrack(train);}
  if(freight){freight.position=new(281.5f,0,TunnelEnd-Mathf.Repeat(cityNow*7+980,TunnelEnd+680));freight.rotation=Quaternion.Euler(0,180,0);FollowTrack(freight);}
  foreach(var smoke in factorySmoke){bool visible=HorizontalDistance(smoke.transform.position)<(distance>250?500:220);if(visible&&!smoke.isPlaying)smoke.Play();else if(!visible&&smoke.isPlaying)smoke.Stop(true,ParticleSystemStopBehavior.StopEmittingAndClear);}
  foreach(var car in parkedCars){bool gone=obstructedParking.Contains(car)||parkingSites.TryGetValue(car,out var site)&&redevelopedParking.Contains(site);ShowVehicle(car,!gone&&HorizontalDistance(car.position)<(distance>250?320:180),gone);}
  // Animate a bounded nearby crowd, rather than every person across the city.
  if(Time.unscaledTime>=nextCrowdCheck){
  nextCrowdCheck=Time.unscaledTime+.5f;
  // Fewer people late at night, but whoever is in the picture stays until the player looks away.
  PlaceWalkers();
  float share=PeopleShare(frame?.hours??12)*100;
  var nearby=ambientPeople.Where((actor,index)=>index*37%100<share)
   .Where(actor=>!obstructedWalkers.Contains(actor)&&HorizontalDistance(actor.position)<(distance>250?230:120))
   .OrderBy(actor=>HorizontalDistance(actor.position)).Take(frame?.fast==true?20:48).ToHashSet();
  foreach(var actor in ambientPeople){
   bool here=actor.gameObject.activeSelf,wanted=nearby.Contains(actor);if(obstructedWalkers.Contains(actor))wanted=false;else if(here!=wanted&&!Unnoticed(actor.position,140))wanted=here;
   if(here!=wanted)actor.gameObject.SetActive(wanted);if(wanted)nearby.Add(actor);else nearby.Remove(actor);
  }
  nearby.UnionWith(residents.Select(r=>r.actor).Concat(crew.Select(c=>c.actor)).Concat(Cyclists).Where(a=>a.gameObject.activeSelf));
  NameWalkers(nearby);
  }
  UpdateBeach();
 }
 // Both trains run from the southern tunnel to the one across the bay before they turn up again.
 const float TunnelEnd=1080;
 // Height of the rails: level through the city, climbing to the sea bridge. Same curve as rise() in tools/build-transport.py.
 public static float TrackRise(float z){float t=Mathf.Clamp01((z-142)/158);return 6.5f*t*t*(3-2*t);}
 // Every carriage sits on the rails by itself, so the train bends over the climb.
 static void FollowTrack(Transform whole){
  foreach(Transform car in whole){
   float along=car.localPosition.z,facing=whole.forward.z>0?1:-1,z=whole.position.z+along*facing,front=TrackRise(z+4*facing),back=TrackRise(z-4*facing);
   car.localPosition=new(0,(front+back)/2,along);car.localRotation=Quaternion.Euler(-Mathf.Atan2(front-back,8)*Mathf.Rad2Deg,0,0);
  }
 }
 // The passenger train brakes into Eastgate, waits at the platform and pulls away again.
 public static float PassengerTrainPosition(float time){
  const float start=-680,end=TunnelEnd,speed=9,stop=124.5f,braking=60,wait=14;
  float slow=2*braking/speed,arrive=(stop-braking-start)/speed,leave=arrive+slow+wait,away=leave+slow,whole=away+(end-stop-braking)/speed;
  float t=Mathf.Repeat(time,whole);
  if(t<arrive)return start+t*speed;
  if(t<arrive+slow){float left=arrive+slow-t;return stop-.5f*speed/slow*left*left;}
  if(t<leave)return stop;
  if(t<away){float gone=t-leave;return stop+.5f*speed/slow*gone*gone;}
  return stop+braking+(t-away)*speed;
 }
 GrassField grassField;string grassPlots;
 void SyncSharedLots()
 {
  if(!sharedCity||frame==null)return;
  sharedCity.Find("OuterMarket").gameObject.SetActive(frame.market);sharedCity.Find("OuterLegacy").gameObject.SetActive(!frame.market);
  var replaced=new HashSet<Vector2>(frame.properties.Where(p=>p.offer!="internal"&&((!p.preserveExterior&&(p.owned||p.existing&&StreetApplicable(p)))||(IsInteriorView()&&p.id==frame.focus))).Select(p=>new Vector2(p.x,p.z)));
  redevelopedParking.Clear();redevelopedParking.UnionWith(replaced);
  var station=sharedCity.Find("Eastgate city petrol station");
  bool stationOpen=frame.market&&!replaced.Contains(new Vector2(75,75))&&!frame.properties.Any(p=>p.owned&&p.x==75&&p.z==75);
  if(station)station.gameObject.SetActive(stationOpen);
  if(stationOpen){replaced.Add(new Vector2(75,75));redevelopedParking.Add(new Vector2(75,75));}
  foreach(var p in cityData.parcels??Array.Empty<SharedSite>()){var model=sharedCity.Find("Parcel:"+p.id);if(model)model.gameObject.SetActive(frame.market&&!replaced.Contains(new Vector2(p.x,p.z)));}
  foreach(var p in cityData.lots??Array.Empty<SharedSite>()){var model=sharedCity.Find("Lot:"+p.id);if(model)model.gameObject.SetActive(!frame.market||p.id is not ("gym-hardware" or "barber-pharmacy")&&!replaced.Contains(new Vector2(p.x,p.z)));}
  // Grass gives way to what the player builds, and empty lots for sale are mown.
  grassField??=sharedCity.GetComponentInChildren<GrassField>(true);
  if(grassField){
   var plots=replaced.Select(v=>(v,9.8f,frame.properties.Any(p=>p.kind=="land"&&p.x==v.x&&p.z==v.y)?.245f:0f)).Concat(frame.properties.Where(p=>p.kind=="land"&&p.offer!="internal"&&!p.preserveExterior&&!replaced.Contains(new Vector2(p.x,p.z))).Select(p=>(new Vector2(p.x,p.z),9.8f,.245f))).OrderBy(v=>v.Item1.x*1000+v.Item1.y).ToArray();
   string now=string.Join(";",plots.Select(v=>v.Item1.x+","+v.Item1.y+","+v.Item3));if(now!=grassPlots){grassPlots=now;grassField.Plots(plots);}
  }
  SyncRoofTerraces();RefreshCityOccupancy();
 }
 float HorizontalDistance(Vector3 position){var delta=position-target;delta.y=0;return delta.magnitude;}
}
