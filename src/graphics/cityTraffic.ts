import {CITY_STREET_PLAN} from './cityStreetPlan';
import {CITY_AVENUES,CITY_CROSS_STREETS} from './cityDistrictLayout';
import {cityPosition} from './cityTerrainLayout';

type Point=[number,number];
type Edge={a:Point;b:Point};
export type TrafficRoute={length:number;points:{x:number;y:number;z:number}[]};
const key=(p:Point)=>p.join(':');
const add=(a:Point,b:Point,k=1):Point=>[a[0]+b[0]*k,a[1]+b[1]*k];
const direction=(a:Point,b:Point):Point=>{const d=Math.hypot(b[0]-a[0],b[1]-a[1]);return [(b[0]-a[0])/d,(b[1]-a[1])/d];};
const right=(v:Point):Point=>[v[1],-v[0]];

/** Retained streets only, with the same terrain bend as the asphalt. */
export function buildCityTraffic(routeCount=16,options:{galleriaSuperblock?:boolean}={}):TrafficRoute[]{
 const edges:Edge[]=CITY_STREET_PLAN.filter(s=>s.road&&s.width>=5.2).map(s=>({
  a:[s.x-(s.vertical?0:12.5),s.z-(s.vertical?12.5:0)],
  b:[s.x+(s.vertical?0:12.5),s.z+(s.vertical?12.5:0)]
 }));
 for(const x of CITY_AVENUES)for(let z=-62.5;z<62.5;z+=25)edges.push({a:[x,z],b:[x,z+25]});
 for(const z of CITY_CROSS_STREETS)for(let x=-62.5;x<62.5;x+=25)edges.push({a:[x,z],b:[x+25,z]});
 const nodes=new Map<string,Point>(),graph=new Map<string,string[]>();
 // The mall campus closes the streets that would cross its buildings and car park.
 const closed=(e:Edge)=>{
  const x=(e.a[0]+e.b[0])/2,z=(e.a[1]+e.b[1])/2,vertical=e.a[0]===e.b[0];
  return vertical?x===12.5&&z>-112.5&&z<-12.5||x===-12.5&&z>-112.5&&z<-62.5:z===-62.5&&x>-12.5&&x<37.5;
 };
 const retained=edges.filter(e=>!options.galleriaSuperblock||!closed(e));
 for(const e of retained){const a=key(e.a),b=key(e.b);nodes.set(a,e.a);nodes.set(b,e.b);graph.set(a,[...(graph.get(a)??[]),b]);graph.set(b,[...(graph.get(b)??[]),a]);}
 const routes:TrafficRoute[]=[];
 for(let index=0;index<routeCount;index++){
  const e=retained[Math.floor(index*retained.length/routeCount)],start=key(e.a),next=key(e.b);
  // An alternate path back creates a closed circuit without teleporting.
  const queue=[next],previous=new Map<string,string|null>([[next,null]]);
  for(let head=0;head<queue.length&&!previous.has(start);head++){
   const at=queue[head];
   for(const to of graph.get(at)??[]){
    if((at===next&&to===start)||(at===start&&to===next)||previous.has(to))continue;
    previous.set(to,at);queue.push(to);
   }
  }
  if(!previous.has(start))continue;
  const reverse:string[]=[];let at:string|null=start;
  while(at!==null){reverse.push(at);at=previous.get(at)??null;}
  const cycle=[start,...reverse.reverse().slice(0,-1)].map(id=>nodes.get(id)!);
  if(index%2)cycle.reverse();
  const raw:Point[]=[];
  for(let i=0;i<cycle.length;i++){
   const p=cycle[i],incoming=direction(cycle[(i+cycle.length-1)%cycle.length],p),outgoing=direction(p,cycle[(i+1)%cycle.length]);
   const a=add(add(p,incoming,-3.4),right(incoming),1.05);
   const b=add(add(p,outgoing,3.4),right(outgoing),1.05);
   const corner=add(add(p,right(incoming),1.05),right(outgoing),1.05);
   const straight=incoming[0]*outgoing[0]+incoming[1]*outgoing[1]>.99;
   if(raw.length){const last=raw.at(-1)!,count=Math.ceil(Math.hypot(a[0]-last[0],a[1]-last[1]));for(let n=1;n<count;n++)raw.push(add(last,direction(last,a),n*Math.hypot(a[0]-last[0],a[1]-last[1])/count));}
   for(let n=0;n<=12;n++){const t=n/12,u=1-t;raw.push(straight?add(a,[b[0]-a[0],b[1]-a[1]],t):[u*u*a[0]+2*u*t*corner[0]+t*t*b[0],u*u*a[1]+2*u*t*corner[1]+t*t*b[1]]);}
  }
  // Sample the closing street before warping too; a long straight shortcut
  // between transformed endpoints would cut across western gardens.
  const last=raw.at(-1)!,first=raw[0],closing=Math.ceil(Math.hypot(first[0]-last[0],first[1]-last[1]));
  for(let n=1;n<closing;n++)raw.push(add(last,[first[0]-last[0],first[1]-last[1]],n/closing));
  raw.push(first);
  const world=raw.map(p=>cityPosition(...p)),distances=[0];
  for(let i=1;i<world.length;i++)distances.push(distances[i-1]+Math.hypot(world[i][0]-world[i-1][0],world[i][1]-world[i-1][1]));
  const length=distances.at(-1)!,count=Math.ceil(length/.65),points:TrafficRoute['points']=[];
  let segment=1;
  for(let i=0;i<=count;i++){
   const d=length*i/count;while(segment<world.length-1&&distances[segment]<d)segment++;
   const a=world[segment-1],b=world[segment],t=(d-distances[segment-1])/(distances[segment]-distances[segment-1]||1);
   points.push({x:a[0]+(b[0]-a[0])*t,y:.12,z:a[1]+(b[1]-a[1])*t});
  }
  points[points.length-1]={...points[0]};
  routes.push({length,points});
 }
 return routes;
}

/** Shared lightweight traffic coordinator for road cars (car-following headway & 2-phase signals). */
export const TRAFFIC_WRAP_BOUND = 185;
const TRACK_SPAN = TRAFFIC_WRAP_BOUND * 2;
const CROSSROAD_NODES = [-25, 25];
const SIGNAL_CYCLE = 14; // 0..6.5s E/W green, 6.5..7s clear, 7..13.5s N/S green, 13.5..14s clear

type LinearCarEntry = {
 id: number;
 axis: 'x' | 'z';
 lane: number;
 direction: 1 | -1;
 coord: number;
 baseSpeed: number;
 currentSpeed: number;
};

type LoopCarEntry = {
 id: number;
 x: number;
 z: number;
 heading: number;
};

let nextVehicleId = 1;
let signalClock = 0;
let lastSignalAdvanceFrame = -1;
const linearCars = new Map<number, LinearCarEntry>();
const loopCars = new Map<number, LoopCarEntry>();

export function advanceTrafficClock(dt: number, gameSpeed: number, frameToken = 0) {
 if (frameToken !== lastSignalAdvanceFrame) {
  lastSignalAdvanceFrame = frameToken;
  signalClock = (signalClock + Math.min(dt, 0.1) * gameSpeed) % SIGNAL_CYCLE;
 }
}

export function isTrafficGreen(axis: 'x' | 'z', clock = signalClock) {
 const t = ((clock % SIGNAL_CYCLE) + SIGNAL_CYCLE) % SIGNAL_CYCLE;
 return axis === 'x' ? t < 6.4 : (t >= 7.0 && t < 13.4);
}

export function registerLinearCar(axis: 'x' | 'z', lane: number, direction: 1 | -1, initialCoord: number, baseSpeed: number) {
 const id = nextVehicleId++;
 linearCars.set(id, { id, axis, lane, direction, coord: initialCoord, baseSpeed, currentSpeed: baseSpeed * 0.28 });
 return id;
}

export function unregisterLinearCar(id: number) {
 linearCars.delete(id);
}

export function stepLinearCar(id: number, dt: number, gameSpeed: number, clockTime = 0) {
 const car = linearCars.get(id);
 if (!car) return 0;
 advanceTrafficClock(dt, gameSpeed, Math.round(clockTime * 1000));
 const clampedDt = Math.min(dt, 0.1) * gameSpeed;
 const maxSpeed = car.baseSpeed * 0.28;
 let speedFactor = 1;

 // 1. IDM-lite headway against vehicles ahead in same lane and direction
 for (const other of linearCars.values()) {
  if (other.id === id || other.axis !== car.axis || other.direction !== car.direction) continue;
  if (Math.abs(other.lane - car.lane) > 2.2) continue;
  let gap = (other.coord - car.coord) * car.direction;
  if (gap <= 0) gap += TRACK_SPAN;
  if (gap < 4.8) { speedFactor = 0; break; }
  if (gap < 11.5) speedFactor = Math.min(speedFactor, (gap - 4.8) / 6.7);
 }

 // 2. Yield behind stop line (6.5m..11.5m from intersection center) when perpendicular phase is active or box occupied
 const green = isTrafficGreen(car.axis);
 for (const node of CROSSROAD_NODES) {
  const distToCenter = (node - car.coord) * car.direction;
  if (distToCenter > 6.2 && distToCenter < 11.8) {
   let crossBusy = false;
   for (const other of linearCars.values()) {
    if (other.axis === car.axis) continue;
    const ox = other.axis === 'x' ? other.coord : other.lane;
    const oz = other.axis === 'z' ? other.coord : other.lane;
    const ix = car.axis === 'x' ? node : car.lane;
    const iz = car.axis === 'z' ? node : car.lane;
    if (Math.abs(ox - ix) < 6.0 && Math.abs(oz - iz) < 6.0) { crossBusy = true; break; }
   }
   if (!green || crossBusy) {
    speedFactor = Math.min(speedFactor, Math.max(0, (distToCenter - 7.4) / 4.4));
   }
  }
 }

 const targetSpeed = maxSpeed * speedFactor;
 car.currentSpeed += (targetSpeed - car.currentSpeed) * Math.min(1, clampedDt * 5 + 0.1);
 car.coord += car.currentSpeed * car.direction * clampedDt;
 if (car.direction === 1 && car.coord > TRAFFIC_WRAP_BOUND) car.coord = -TRAFFIC_WRAP_BOUND;
 if (car.direction === -1 && car.coord < -TRAFFIC_WRAP_BOUND) car.coord = TRAFFIC_WRAP_BOUND;
 return car.coord;
}

export function registerLoopCar(x: number, z: number, heading: number) {
 const id = nextVehicleId++;
 loopCars.set(id, { id, x, z, heading });
 return id;
}

export function unregisterLoopCar(id: number) {
 loopCars.delete(id);
}

/** Returns allowed speed multiplier (0..1) for a perimeter loop car based on vehicles ahead & signals. */
export function evaluateLoopCarSpeed(id: number, x: number, z: number, heading: number) {
 const me = loopCars.get(id);
 if (me) { me.x = x; me.z = z; me.heading = heading; }
 const fx = Math.sin(heading), fz = Math.cos(heading);
 let factor = 1;
 for (const other of loopCars.values()) {
  if (other.id === id) continue;
  const rx = other.x - x, rz = other.z - z;
  const ahead = rx * fx + rz * fz;
  const lateral = Math.abs(rx * fz - rz * fx);
  if (ahead > 0 && ahead < 9.5 && lateral < 2.3) {
   if (ahead < 4.5) return 0;
   factor = Math.min(factor, (ahead - 4.5) / 5.0);
  }
 }
 // Yield cleanly at city avenue / cross-street junctions when perpendicular phase is active
 const axis: 'x' | 'z' = Math.abs(fx) > Math.abs(fz) ? 'x' : 'z';
 if (!isTrafficGreen(axis)) {
  for (const ax of CITY_AVENUES) for (const cz of CITY_CROSS_STREETS) {
   const rx = ax - x, rz = cz - z;
   const ahead = rx * fx + rz * fz;
   const lateral = Math.abs(rx * fz - rz * fx);
   if (ahead > 4.2 && ahead < 8.5 && lateral < 3.5) {
    factor = Math.min(factor, Math.max(0, (ahead - 4.8) / 3.7));
   }
  }
 }
 return factor;
}

