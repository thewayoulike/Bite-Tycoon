using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEngine.Rendering;

public sealed partial class BusinessGameBridge
{
    sealed class JunctionSignal
    {
        public Vector3 center;
        public Transform root;
        public readonly List<(Renderer renderer,bool eastWest,int aspect)> bulbs=new();
    }
    readonly List<JunctionSignal> junctionSignals=new();
    float[] trafficTravel,halfLengths;bool[] carBrakes;
    Material[] signalOn,signalOff;
    int lastSignalPhase=-1;

    // Opposing traffic shares green; a clearance interval separates the axes.
    // 0 = red, 1 = amber, 2 = green. Amber stops approaching vehicles too.
    public static int TrafficAspect(float seconds,bool eastWest)
    {
        float t=Mathf.Repeat(seconds,28);
        if(eastWest)return t<10?2:t<12?1:0;
        return t>=14&&t<24?2:t>=24&&t<26?1:0;
    }
    public static float SignalTravelLimit(Vector3 position,Vector3 heading,Vector3 center,float travel,float seconds)
    {
        bool eastWest=Mathf.Abs(heading.x)>Mathf.Abs(heading.z);
        if(TrafficAspect(seconds,eastWest)==2)return travel;
        var delta=center-position;delta.y=0;
        float ahead=Vector3.Dot(delta,heading),side=Mathf.Abs(delta.x*heading.z-delta.z*heading.x);
        // Vehicles already past the stop line finish crossing, even after red.
        if(side>2.2f||ahead<9.25f||ahead>travel+9.4f)return travel;
        return Mathf.Min(travel,Mathf.Max(0,ahead-9.3f));
    }
    void CreateTrafficSignals()
    {
        signalOn=new Material[3];signalOff=new Material[3];
        var colors=new[]{new Color(1,.035f,.015f),new Color(1,.55f,.015f),new Color(.015f,1,.23f)};
        for(int i=0;i<3;i++){
            signalOn[i]=new Material(metal){name="Traffic lamp "+i};signalOn[i].color=colors[i];
            signalOn[i].EnableKeyword("_EMISSION");signalOn[i].SetColor("_EmissionColor",colors[i]*2.2f);signalOn[i].enableInstancing=true;
            signalOff[i]=new Material(signalOn[i]){name="Unlit traffic lamp "+i};signalOff[i].color=colors[i]*.09f;signalOff[i].SetColor("_EmissionColor",Color.black);
        }
        // Actual centre streets: every crossing here has asphalt on both axes.
        foreach(float x in new[]{-37.5f,12.5f,62.5f})foreach(float z in new[]{-62.5f,-12.5f,37.5f,62.5f}){
            if(x==12.5f&&z==-62.5f)continue; // This crossing is now the mall car park.
            var signal=new JunctionSignal{center=new(x,0,z),root=Group(sharedCity,"Traffic lights "+x+", "+z)};
            signal.root.localPosition=signal.center;
            for(int n=0;n<4;n++){
                bool southEnd=x==12.5f&&z==-12.5f;
                if(southEnd&&n==2)continue;
                bool eastWest=n<2;float direction=n%2==0?1:-1;
                // Posts sit on the corners, outside the 6.5m carriageway.
                var pole=Group(signal.root,"Junction signal head");
                pole.localPosition=eastWest?new(-direction*4.15f,0,-direction*4.15f):new(direction*4.15f,0,-direction*4.15f);
                if(eastWest&&southEnd){var corner=pole.localPosition;corner.z=4.15f;pole.localPosition=corner;}
                pole.localRotation=Quaternion.LookRotation(eastWest?new(-direction,0,0):new(0,0,-direction));
                if(!signalModel)throw new System.InvalidOperationException("Traffic signal model missing.");
                var body=Instantiate(signalModel,pole).transform;body.name="Signal body";body.localPosition=new(0,.1f,0);body.localRotation=Quaternion.identity;
                for(int aspect=0;aspect<3;aspect++){
                    var bulb=Sphere(pole,"Signal lens "+aspect,new(0,3.56f-aspect*.35f,.175f),new(.3f,.3f,.05f),signalOff[aspect]).GetComponent<Renderer>();
                    bulb.shadowCastingMode=ShadowCastingMode.Off;bulb.receiveShadows=false;
                    signal.bulbs.Add((bulb,eastWest,aspect));
                }
            }
            DrawTogether(signal.root);junctionSignals.Add(signal);
        }
        carBrakes=new bool[cars.Count];halfLengths=cars.Select(c=>c.name.StartsWith("Road traffic lorry")?3.1f:Slim(c)?1.05f:2.6f).ToArray();
        flow=new TrafficFlow(cityData.traffic,halfLengths);trafficTravel=flow.travel;
        for(int n=0;n<cars.Count;n++){cars[n].localPosition=flow.at[n];cars[n].localRotation=Quaternion.LookRotation(flow.heading[n]);}
    }
    TrafficFlow flow;
    public static Vector3 RoutePosition(SharedTraffic route,float distance,out Vector3 heading)
    {
        var points=route.points;float phase=Mathf.Repeat(distance,route.length)/route.length*(points.Length-1);
        int i=Mathf.Min(points.Length-2,Mathf.FloorToInt(phase));float blend=phase-i;
        var a=points[i];var b=points[i+1];var c=points[(i+2)%(points.Length-1)];
        Vector3 from=new(a.x,a.y,a.z),to=new(b.x,b.y,b.z);
        heading=Vector3.Lerp(to-from,new(c.x-b.x,c.y-b.y,c.z-b.z),blend).normalized;
        return Vector3.Lerp(from,to,blend);
    }
    void AnimateRoadTraffic()
    {
        if(trafficTravel==null)return;
        int phase=TrafficAspect(cityNow,true)*3+TrafficAspect(cityNow,false);
        foreach(var signal in junctionSignals){
            signal.root.gameObject.SetActive(HorizontalDistance(signal.center)<(distance>250?430:230));
            if(phase!=lastSignalPhase)foreach(var bulb in signal.bulbs)bulb.renderer.sharedMaterial=bulb.aspect==TrafficAspect(cityNow,bulb.eastWest)?signalOn[bulb.aspect]:signalOff[bulb.aspect];
        }
        lastSignalPhase=phase;
        float share=TrafficShare(frame?.hours??12);flow.signals=junctionSignals.Count;
        PeopleOnRoads();for(int n=0;n<cars.Count;n++)flow.away[n]=showing.TryGetValue(cars[n],out var s)&&s.level==0&&n*37%100>=share*100;
        // A few short steps when time runs fast, so nobody skips past a stop line.
        int steps=Mathf.Clamp(Mathf.CeilToInt(cityStep*4.5f/.4f),1,6);for(int k=0;k<steps&&cityStep>0;k++)flow.Step(cityStep/steps,cityNow-cityStep+cityStep*(k+1)/steps,junctionSignals.Select(j=>j.center).ToArray());
        for(int n=0;n<cars.Count;n++){
            carBrakes[n]=flow.waiting[n];var car=cars[n];car.localPosition=flow.at[n];if(flow.heading[n].sqrMagnitude>.001f)car.localRotation=Quaternion.LookRotation(flow.heading[n]);
            // A car that had gone may only come back where the road is free.
            bool wanted=n*37%100<share*100&&(!flow.away[n]||flow.Free(n));bool two=bikes.ContainsKey(car);ShowVehicle(car,wanted&&HorizontalDistance(car.position)<(two?distance>250?0:185:distance>250?420:230));if(two)RideBike(n,flow.waiting[n]);
        }
    }
}

// Everybody on the road: keeps a distance, stops at red, and only drives into a crossing when nobody inside is going to cross their way and there is room to leave it again.
public sealed class TrafficFlow
{
    const float Zone=9.2f,HalfWidth=.95f;
    readonly SharedTraffic[] routes;readonly int[] route_;readonly float[] half;readonly int count;
    public readonly float[] travel;public readonly Vector3[] at,heading;public readonly bool[] away,waiting;public int signals;
    // The crossing each car has been let into, and for how long it has stood in front of one.
    readonly Vector2Int?[] inside;readonly float[] patience;readonly Dictionary<Vector2Int,List<int>> granted=new();
    public TrafficFlow(SharedTraffic[] routes,float[] half)
    {
        this.routes=routes;this.half=half;count=half.Length;route_=Enumerable.Range(0,count).Select(n=>n<routes.Length*2?n%routes.Length:(n*7+3)%routes.Length).ToArray();travel=new float[count];at=new Vector3[count];heading=new Vector3[count];away=new bool[count];waiting=new bool[count];inside=new Vector2Int?[count];patience=new float[count];wants=new Vector2Int?[count];Measure();
        for(int n=0;n<count;n++){
            var route=routes[route_[n]];float d=Mathf.Repeat(n*19,route.length);
            for(int attempt=0;attempt<200;attempt++){
                var p=BusinessGameBridge.RoutePosition(route,d,out _);bool clear=!InZone(p,Crossing(p));
                for(int j=0;j<n&&clear;j++)if((at[j]-p).sqrMagnitude<60)clear=false;
                if(clear)break;d=Mathf.Repeat(d+1.7f,route.length);
                if(attempt%60==59&&n>=routes.Length*2){route_[n]=(route_[n]+1)%routes.Length;route=routes[route_[n]];d=Mathf.Repeat(d,route.length);} // This circuit is full: try the next.
            }
            travel[n]=d;at[n]=Along(n,0,out heading[n]);
        }
    }
    Vector3 Along(int n,float ahead,out Vector3 way){var route=routes[route_[n]];return BusinessGameBridge.RoutePosition(route,travel[n]+ahead,out way);}
    // Where streets meet, found from the lanes themselves: wherever a route turns a corner, and wherever two routes cross.
    readonly List<Vector2> middles=new();readonly Dictionary<(int,int),List<int>> nearby=new();
    Vector2Int?[] wants;
    void Measure()
    {
        var found=new List<(Vector2 at,int n)>();
        void Add(Vector2 p){for(int i=0;i<found.Count;i++)if((found[i].at/found[i].n-p).sqrMagnitude<64){found[i]=(found[i].at+p,found[i].n+1);return;}found.Add((p,1));}
        var straight=new Dictionary<(int,int),List<(Vector2 p,bool along)>>();
        foreach(var route in routes){
            float skip=-1;for(float d=0;d<route.length;d+=.5f){
                var a=BusinessGameBridge.RoutePosition(route,d-5,out var ah);var b=BusinessGameBridge.RoutePosition(route,d+5,out var bh);float cross=ah.x*bh.z-ah.z*bh.x;
                if(Mathf.Abs(cross)>.85f){
                    if(d<skip)continue;skip=d+9;var gap=b-a;float t=(gap.x*bh.z-gap.z*bh.x)/cross;var p=a+ah*t; // The lanes meet here; the middle of both roads lies to the left of each.
                    p-=new Vector3(ah.z,0,-ah.x)*1.05f+new Vector3(bh.z,0,-bh.x)*1.05f;Add(new(p.x,p.z));
                }else{
                    var m=BusinessGameBridge.RoutePosition(route,d,out var h);if(Mathf.Max(Mathf.Abs(h.x),Mathf.Abs(h.z))<.8f)continue;m-=new Vector3(h.z,0,-h.x)*1.05f;var key=(Mathf.FloorToInt(m.x/3),Mathf.FloorToInt(m.z/3));
                    if(!straight.TryGetValue(key,out var l))straight[key]=l=new();l.Add((new(m.x,m.z),Mathf.Abs(h.x)>Mathf.Abs(h.z)));
                }
            }
        }
        foreach(var f in found)middles.Add(f.at/f.n);
        foreach(var l in straight.Values){var x=l.Where(v=>v.along).ToArray();var z=l.Where(v=>!v.along).ToArray();if(x.Length==0||z.Length==0)continue;var p=new Vector2(z.Average(v=>v.p.x),x.Average(v=>v.p.y));if(middles.All(m=>(m-p).sqrMagnitude>100))middles.Add(p);}
        for(int i=0;i<middles.Count;i++)for(int x=-1;x<2;x++)for(int z=-1;z<2;z++){var key=(Mathf.FloorToInt(middles[i].x/20)+x,Mathf.FloorToInt(middles[i].y/20)+z);if(!nearby.TryGetValue(key,out var l))nearby[key]=l=new();l.Add(i);}
    }
    Vector2Int Crossing(Vector3 p)
    {
        int best=-1;float least=1e9f;if(nearby.TryGetValue((Mathf.FloorToInt(p.x/20),Mathf.FloorToInt(p.z/20)),out var l))foreach(int i in l){float d=Mathf.Max(Mathf.Abs(p.x-middles[i].x),Mathf.Abs(p.z-middles[i].y));if(d<least){least=d;best=i;}}
        return new(best,0);
    }
    bool InZone(Vector3 p,Vector2Int c)=>c.x>=0&&Mathf.Abs(p.x-middles[c.x].x)<Zone&&Mathf.Abs(p.z-middles[c.x].y)<Zone;
    public int Crossings=>middles.Count;
    public static bool Touch(Vector3 a,Vector3 ah,float al,Vector3 b,Vector3 bh,float bl,float width=HalfWidth)
    {
        float dx=b.x-a.x,dz=b.z-a.z,cos=Mathf.Abs(ah.x*bh.x+ah.z*bh.z),sin=Mathf.Abs(ah.x*bh.z-ah.z*bh.x);
        if(Mathf.Abs(dx*ah.x+dz*ah.z)>al+bl*cos+width*sin||Mathf.Abs(dx*ah.z-dz*ah.x)>width+bl*sin+width*cos)return false;
        return Mathf.Abs(dx*bh.x+dz*bh.z)<=bl+al*cos+width*sin&&Mathf.Abs(dx*bh.z-dz*bh.x)<=width+al*sin+width*cos;
    }
    public bool Free(int n){if(InZone(at[n],Crossing(at[n])))return false;for(int j=0;j<count;j++)if(j!=n&&!away[j]&&(at[j]-at[n]).sqrMagnitude<70)return false;return true;}
    // Whoever is crossing on foot: nobody drives on towards them.
    public readonly List<Vector3> people=new();
    bool Somebody(int n){foreach(var p in people){var d=p-at[n];if(d.x*d.x+d.z*d.z>49)continue;float front=d.x*heading[n].x+d.z*heading[n].z;if(front>0&&front<half[n]+2.3f&&Mathf.Abs(d.x*heading[n].z-d.z*heading[n].x)<1.5f)return true;}return false;}
    readonly List<(Vector3 p,Vector3 h)> mine=new(),theirs=new();
    void Path(int n,Vector2Int c,List<(Vector3,Vector3)> into)
    {
        into.Clear();bool entered=false;for(float s=0;s<34;s+=1.1f){var p=Along(n,s,out var h);bool here=InZone(p,c);if(here)entered=true;else if(entered)break;into.Add((p,h));}
    }
    // Who each waiting car waits for: 1 a full street behind the crossing, 2 the car in front, 0 anything else.
    readonly Dictionary<int,(int kind,int who)> behind_=new();(int,int) blocked;
    // Cars that wait for each other in a ring round a block all drive on together.
    bool Ring(int n)
    {
        var ring=new List<int>();int at_=n;
        for(int k=0;k<40;k++){if(!waiting[at_]||away[at_]||!behind_.TryGetValue(at_,out var b)||b.kind==0||patience[at_]<1)return false;ring.Add(at_);at_=b.who;if(at_==n)break;if(ring.Contains(at_))return false;}
        if(at_!=n)return false;var enter=new List<(int car,Vector2Int c)>();
        foreach(int m in ring){if(behind_[m].kind!=1)continue;if(inside[m]!=null)return false;var next=Along(m,.6f,out _);var c=Crossing(next);if(!InZone(next,c)||enter.Any(e=>e.c==c)||!MayEnter(m,c,true))return false;enter.Add((m,c));}
        foreach(var (car,c) in enter){inside[car]=c;granted[c].Add(car);patience[car]=0;}return enter.Count>0;
    }
    bool MayEnter(int n,Vector2Int c,bool ring=false)
    {
        blocked=(0,0);
        Path(n,c,mine);var (last,lastWay)=mine[^1];if(!granted.TryGetValue(c,out var list))granted[c]=list=new();
        // Room behind the crossing first, so it never fills up.
        if(!ring)for(int j=0;j<count;j++){
            if(j==n||away[j]||Mathf.Abs(at[j].x-last.x)>14||Mathf.Abs(at[j].z-last.z)>14||Vector3.Dot(heading[j],lastWay)<.6f)continue;
            var d=at[j]-last;float front=d.x*lastWay.x+d.z*lastWay.z;if(Mathf.Abs(d.x*lastWay.z-d.z*lastWay.x)<1.8f&&front>-3.5f&&front<half[n]+half[j]+1.6f&&(waiting[j]||front<half[j]+.5f)&&!(inside[j]==c&&!waiting[j])){stop="room "+j;blocked=(1,j);return false;}
        }
        foreach(int j in list){
            if(j==n||away[j])continue;var gap=at[j]-at[n];float side=Mathf.Abs(gap.x*heading[n].z-gap.z*heading[n].x);
            Path(j,c,theirs);if((theirs[^1].p-last).sqrMagnitude<12){stop="exit "+j;blocked=(1,j);return false;} // The street behind the crossing holds one more car, no more.
            bool behind=Vector3.Dot(heading[n],theirs[0].h)>.94f&&side<1.4f;if(behind)continue; // Following somebody in is fine.
            foreach(var a in mine)foreach(var b in theirs)if(Touch(a.p,a.h,half[n]+.15f,b.p,b.h,half[j]+.15f)){stop="path "+j;return false;}
        }
        // Whoever has stood here for long goes before a car that has only just come and wants the same piece of street.
        if(!ring&&inside[n]==null)for(int j=0;j<count;j++){
            if(j==n||away[j]||wants[j]!=c||patience[j]<20||patience[j]<patience[n]+8||Vector3.Dot(heading[n],heading[j])>.94f)continue;
            Path(j,c,theirs);if((theirs[^1].p-last).sqrMagnitude<12){stop="path "+j;return false;}
        }
        return true;
    }
    // Every metre of every route, to find other ways on from a crossing.
    List<(int route,float d,Vector3 p,Vector3 h)> lanes;
    // Whoever has waited long in front of a full street turns off another way, so four cars can never hold each other up round a block.
    bool TurnOff(int n,out Vector2Int c)
    {
        c=default;if(lanes==null){lanes=new();for(int r=0;r<routes.Length;r++)for(float d=0;d<routes[r].length;d+=.5f){var p=BusinessGameBridge.RoutePosition(routes[r],d,out var h);lanes.Add((r,d,p,h));}}
        int old=route_[n];float was=travel[n];var here=at[n];var way=heading[n];
        for(int k=0,first=(int)(patience[n]*977)%lanes.Count;k<lanes.Count;k++){
            var l=lanes[(first+k)%lanes.Count];if(l.route==old)continue;var gap=here-l.p;if(gap.x*gap.x+gap.z*gap.z>.3f||Vector3.Dot(l.h,way)<.995f)continue;
            float along=Vector3.Dot(gap,l.h);if((gap-l.h*along).sqrMagnitude>.0036f)continue;
            route_[n]=l.route;travel[n]=Mathf.Repeat(l.d+along,routes[l.route].length);if((Along(n,0,out var h)-here).sqrMagnitude<.0064f&&Vector3.Dot(h,way)>.995f){var next=Along(n,.3f,out _);c=Crossing(next);if(InZone(next,c)&&MayEnter(n,c))return true;}
            route_[n]=old;travel[n]=was;
        }
        return false;
    }
    public void Step(float dt,float now,Vector3[] lights)
    {
        float reach=dt*4.5f;
        for(int n=0;n<count;n++){
            if(away[n]){Leave(n);travel[n]=Mathf.Repeat(travel[n]+reach,routes[route_[n]].length);at[n]=Along(n,0,out heading[n]);waiting[n]=false;continue;}
            float step=reach;var next=Along(n,step+.05f,out var way);var c=Crossing(next);
            foreach(var light in lights)step=BusinessGameBridge.SignalTravelLimit(at[n],heading[n],light,step,now);
            if(step>0&&Somebody(n)){step=0;why[n]="person "+n;behind_[n]=(0,n);}
            if(inside[n] is Vector2Int old&&!InZone(at[n],old)&&(old!=c||!InZone(next,c)))Leave(n);
            if(step>0&&InZone(next,c)&&inside[n]!=c){wants[n]=null;if(MayEnter(n,c)){Leave(n);inside[n]=c;granted[c].Add(n);}else{step=0;wants[n]=c;why[n]=stop;behind_[n]=blocked;if(patience[n]>4&&Ring(n)){}else if(patience[n]>9&&(int)(patience[n]/1.5f)!=(int)((patience[n]-dt)/1.5f)&&TurnOff(n,out var other)){Leave(n);inside[n]=other;granted[other].Add(n);patience[n]=0;}}}
            if(step>0)for(int j=0;j<count;j++){
                if(j==n||away[j])continue;var d=at[j]-at[n];if(d.x*d.x+d.z*d.z>90)continue;
                float front=d.x*heading[n].x+d.z*heading[n].z;if(front<=.05f)continue;
                // Bumper to bumper with whoever is ahead on the way this car is about to take.
                var nose=Along(n,step+.9f,out var nh);if(Touch(nose,nh,half[n],at[j],heading[j],half[j],inside[n]!=null&&inside[j]==null&&waiting[j]&&Vector3.Dot(heading[n],heading[j])<.5f?.86f:.94f)&&!(Touch(at[n],heading[n],half[n],at[j],heading[j],half[j],.94f)&&n<j)){step=0;why[n]="car "+j;behind_[n]=(2,j);break;}
            }
            waiting[n]=step<reach*.5f;patience[n]=waiting[n]?patience[n]+dt:0;
            travel[n]=Mathf.Repeat(travel[n]+step,routes[route_[n]].length);at[n]=Along(n,0,out heading[n]);
        }
    }
    // For the checks: who has stood for long, and what for.
    string stop="";readonly Dictionary<int,string> why=new();
    public IEnumerable<string> Stuck(float seconds)=>Enumerable.Range(0,count).Where(n=>patience[n]>seconds).OrderBy(n=>why.TryGetValue(n,out var y)&&y.StartsWith("car")).Select(n=>$"{n} ({at[n].x:0.0},{at[n].z:0.0}) way ({heading[n].x:0.0},{heading[n].z:0.0}) {patience[n]:0}s inside {inside[n]} for {(why.TryGetValue(n,out var w)?w:"")} chain {Chain(n)}");
    string Chain(int n){var seen=new List<int>();string text="";while(!seen.Contains(n)&&seen.Count<14){seen.Add(n);if(!waiting[n]||!behind_.TryGetValue(n,out var b)){text+=$" >{n} moving";break;}text+=$" {n}:{b.kind}{(inside[n]!=null?"in":"")}({at[n].x:0},{at[n].z:0})";if(b.kind==0){text+=" "+why[n];n=int.Parse(why[n].Split(' ')[1]);}else n=b.who;}return text+" >"+n;}
    public float Longest=>patience.Max();
    void Leave(int n){if(inside[n] is Vector2Int c){granted[c].Remove(n);inside[n]=null;}}
}
