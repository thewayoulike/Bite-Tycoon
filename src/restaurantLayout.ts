import type {GameState,Table} from './hooks/useGameLoop';

export const ROOM={left:-20,right:20,back:-15,front:23,entry:27};
export const TABLE_RADIUS=3.5;
export const mapPos=(value:number)=>value/5-10;
export const storedPos=(value:number)=>(value+10)*5;
export const TABLE_POSITIONS=[7.5,-2,17].flatMap(z=>[-15,-5.5,5.5,15].map(x=>({x:storedPos(x),y:storedPos(z)})));
export type Point={x:number;z:number};
/** The roof uses the same plan as the room below it. Guests come out of the stair house; food comes up beside the bar. */
export const ROOF_TABLE_POSITIONS=[17,7.5].flatMap(z=>[-5,5,-14,14].map(x=>({x:storedPos(x),y:storedPos(z)})));
export const ROOF_ENTRY:Point={x:-10.5,z:-4};
const ROOF={left:-18,right:18,back:-4,front:21.5},ROOF_BAR={minX:-3.4,maxX:10,minZ:-6,maxZ:1.6};
type Floored={floor?:1};
export const onFloor=<T extends Floored>(tables:T[],floor:0|1)=>tables.filter(t=>(t.floor??0)===floor);
export const positionsFor=(floor:0|1)=>floor?ROOF_TABLE_POSITIONS:TABLE_POSITIONS;
const isRoof=(tables:Floored[])=>tables[0]?.floor===1;
export const roofStation=(role:'waiter'|'cleaner',index:number):Point=>role==='waiter'?{x:-4.5-index*1.5,z:-1.5}:{x:14+index*1.5,z:-1.5};

export function layoutProblem(tables:Pick<Table,'id'|'x'|'y'|'floor'>[]):string|null{
 for(const t of tables){
  const x=mapPos(t.x),z=mapPos(t.y);
  if(t.floor){if(!Number.isFinite(x)||!Number.isFinite(z)||Math.abs(x)>14||z<6||z>17.5)return 'Keep tables on the open deck, clear of the bar, stairs and railings.';}
  else if(!Number.isFinite(x)||!Number.isFinite(z)||Math.abs(x)>15||z< -2.8||z>18)return 'Keep tables inside the dining area, clear of the kitchen and walls.';
  if(!t.floor&&Math.abs(x)<5.3)return 'Keep the central walking aisle clear.';
  for(const other of tables)if(other.id!==t.id&&other.floor===t.floor&&Math.abs(x-mapPos(other.x))<8.8&&Math.abs(z-mapPos(other.y))<8.8)return 'Leave room between both sets of chairs for people to walk.';
 }
 return null;
}

/** Every table back in its evenly spaced place, floor by floor. */
export const autoSpace=(tables:Table[],only?:0|1)=>tables.map(t=>{const floor=t.floor??0;return only!==undefined&&only!==floor?t:{...t,...positionsFor(floor)[onFloor(tables,floor).indexOf(t)]};});
export function normalizeTableLayout(state:GameState):GameState{
 if(state.tableLayoutVersion===1){
  if(!layoutProblem(state.tables))return state;
  // Tables used to be allowed half a unit nearer the walls. Nudge those in; keep the player's layout.
  const nudged=state.tables.map(t=>{
   const x=mapPos(t.x),z=mapPos(t.y);if(t.floor)return t;
   return {...t,x:Math.abs(x)>15&&Math.abs(x)<=15.5?storedPos(Math.sign(x)*15):t.x,y:z>18&&z<=18.5?storedPos(18):t.y};
  });
  if(!layoutProblem(nudged))return {...state,tables:nudged};
 }
 return {...state,tableLayoutVersion:1,tables:autoSpace(state.tables),
  waiterEntities:state.waiterEntities.map(w=>({...w,x:w.floor?-6:0,y:w.floor?-1.5:-7,walkRoute:[],walkDestination:'',walkStep:1})),
  cleanerEntities:state.cleanerEntities.map((c,i)=>({...c,x:c.floor?14:-18+i*1.1,y:c.floor?-1.5:-7,walkRoute:[],walkDestination:'',walkStep:1}))};
}
export function applyTableLayout(state:GameState,tables:Table[]):GameState{
 if(state.phase!=='planning'||tables.length!==state.tables.length||new Set(tables.map(t=>t.id)).size!==tables.length||tables.some(t=>!state.tables.some(old=>old.id===t.id))||layoutProblem(tables))return state;
 return {...state,tableLayoutVersion:1,tables:state.tables.map(t=>{const position=tables.find(next=>next.id===t.id)!;return {...t,x:position.x,y:position.y};})};
}
export function nextTablePosition(all:Table[],floor:0|1=0){
 const tables=onFloor(all,floor),mark=floor?{floor}:{};
 for(const position of positionsFor(floor))if(!layoutProblem([...tables,{id:'new-table-position',...mark,...position}]))return position;
 // An adjusted layout may need the new table nudged within an open bay.
 for(let z=-2.5;z<=18;z+=.5)for(let x=-15;x<=15;x+=.5){
  const position={x:storedPos(x),y:storedPos(z)};
  if(!layoutProblem([...tables,{id:'new-table-position',...mark,...position}]))return position;
 }
 return null;
}

export const layoutKey=(tables:Table[])=>tables.map(t=>`${t.id}:${t.x}:${t.y}`).join('|');
export const servicePoint=(table:Table):Point=>({x:mapPos(table.x),z:mapPos(table.y)+4.1});
export const DINING_OBSTACLES=[{x:-18.5,z:21,radius:1.65},{x:18.5,z:21,radius:1.65},{x:3.8,z:20.4,radius:1.45}];
const FRONT_WALL_SLABS=[
 {minX:-20,maxX:-1.05,minZ:22.15,maxZ:23.85},
 {minX:1.05,maxX:20,minZ:22.15,maxZ:23.85},
];
const inRoof=(p:Point)=>p.x>=ROOF.left&&p.x<=ROOF.right&&p.z>=ROOF.back&&p.z<=ROOF.front;
const inBounds=(point:Point,roof=false)=>roof?inRoof(point):point.x>=-19.25&&point.x<=19.25&&point.z>=-8&&point.z<=ROOM.entry;
const clampPoint=(point:Point,roof=false):Point=>roof?{x:Math.max(ROOF.left,Math.min(ROOF.right,point.x)),z:Math.max(ROOF.back,Math.min(ROOF.front,point.z))}:({x:Math.max(-19.1,Math.min(19.1,point.x)),z:Math.max(-8,Math.min(ROOM.entry,point.z))});
export function blockedAt(point:Point,tables:Table[],ignoreId?:string){
 const roof=isRoof(tables);
 if(roof&&point.x>ROOF_BAR.minX&&point.x<ROOF_BAR.maxX&&point.z<ROOF_BAR.maxZ)return true;
 if(!roof&&FRONT_WALL_SLABS.some(w=>point.x>w.minX&&point.x<w.maxX&&point.z>w.minZ&&point.z<w.maxZ))return true;
 return !roof&&DINING_OBSTACLES.some(p=>Math.hypot(point.x-p.x,point.z-p.z)<p.radius)||tables.some(t=>t.id!==ignoreId&&Math.abs(point.x-mapPos(t.x))<3.8&&Math.abs(point.z-mapPos(t.y))<3.8);
}

function pointToSegmentDist(p:Point,a:Point,b:Point){
 const dx=b.x-a.x,dz=b.z-a.z,lenSq=dx*dx+dz*dz;
 if(lenSq<1e-9)return Math.hypot(p.x-a.x,p.z-a.z);
 const t=Math.max(0,Math.min(1,((p.x-a.x)*dx+(p.z-a.z)*dz)/lenSq));
 return Math.hypot(p.x-(a.x+t*dx),p.z-(a.z+t*dz));
}

function segmentHitsAABB(a:Point,b:Point,minX:number,maxX:number,minZ:number,maxZ:number){
 const dx=b.x-a.x,dz=b.z-a.z;
 let low=0,high=1;
 for(const [start,delta,min,max] of [[a.x,dx,minX,maxX],[a.z,dz,minZ,maxZ]] as const){
  if(Math.abs(delta)<1e-9){if(start<=min||start>=max)return false;}
  else{const t1=(min-start)/delta,t2=(max-start)/delta;low=Math.max(low,Math.min(t1,t2));high=Math.min(high,Math.max(t1,t2));}
 }
 return low<high&&high>0&&low<1;
}

export function canWalkStraight(a:Point,b:Point,tables:Table[],ignoreId?:string){
 const roof=isRoof(tables);
 if(!inBounds(a,roof)||!inBounds(b,roof))return false;
 if(roof){if(segmentHitsAABB(a,b,ROOF_BAR.minX,ROOF_BAR.maxX,ROOF_BAR.minZ,ROOF_BAR.maxZ))return false;}
 else for(const w of FRONT_WALL_SLABS)if(segmentHitsAABB(a,b,w.minX,w.maxX,w.minZ,w.maxZ))return false;
 if(!roof)for(const obs of DINING_OBSTACLES)if(pointToSegmentDist(obs,a,b)<obs.radius)return false;
 for(const t of tables){
  if(t.id===ignoreId)continue;
  const cx=mapPos(t.x),cz=mapPos(t.y);
  if(segmentHitsAABB(a,b,cx-3.8,cx+3.8,cz-3.8,cz+3.8))return false;
 }
 return true;
}

function nearestWalkable(point:Point,tables:Table[],ignoreId?:string):Point{
 const roof=isRoof(tables),snapped={x:Math.round(point.x*2)/2,z:Math.round(point.z*2)/2};
 const start=roof?clampPoint(snapped,true):{x:Math.max(-19.25,Math.min(19.25,snapped.x)),z:Math.max(-8,Math.min(ROOM.entry,snapped.z))};
 if(inBounds(start,roof)&&!blockedAt(start,tables,ignoreId))return start;
 const visited=new Set<string>([`${start.x},${start.z}`]),queue:[Point,number][]=[[start,0]];
 let head=0,best:Point|null=null,bestDist=Infinity;
 while(head<queue.length){
  const [cur,ring]=queue[head++];
  if(ring>6)break;
  if(inBounds(cur,roof)&&!blockedAt(cur,tables,ignoreId)){
   const d=Math.hypot(cur.x-point.x,cur.z-point.z);
   if(d<bestDist){bestDist=d;best=cur;}
  }
  if(best&&ring>=Math.ceil(bestDist*2)+1)break;
  for(const [dx,dz] of [[.5,0],[-.5,0],[0,.5],[0,-.5]]){
   const n={x:cur.x+dx,z:cur.z+dz},nid=`${n.x},${n.z}`;
   if((roof?!inRoof(n):n.x<-19.25||n.x>19.25||n.z<-8||n.z>ROOM.entry)||visited.has(nid))continue;
   visited.add(nid);queue.push([n,ring+1]);
  }
 }
 return best??start;
}

const NEIGHBORS:[number,number,number][]=[
 [.5,0,.5],[-.5,0,.5],[0,.5,.5],[0,-.5,.5],
 [.5,.5,Math.SQRT1_2],[-.5,.5,Math.SQRT1_2],[.5,-.5,Math.SQRT1_2],[-.5,-.5,Math.SQRT1_2]
];

/** 8-way binary-heap A* with corner-cut blocking & string-pull smoothing; called once per destination. */
export function walkingPath(start:Point,end:Point,tables:Table[],ignoreId?:string):Point[]{
 const roof=isRoof(tables),safeStart=inBounds(start,roof)&&!blockedAt(start,tables,ignoreId)?start:nearestWalkable(start,tables,ignoreId);
 const safeEnd=inBounds(end,roof)&&!blockedAt(end,tables,ignoreId)?end:nearestWalkable(end,tables,ignoreId);
 if(canWalkStraight(safeStart,safeEnd,tables,ignoreId))return [safeStart,safeEnd];
 const key=(p:Point)=>`${p.x},${p.z}`;
 const from=nearestWalkable(safeStart,tables,ignoreId),to=nearestWalkable(safeEnd,tables,ignoreId);
 const toKey=key(to);
 const cost=new Map([[key(from),0]]),parent=new Map<string,Point>(),closed=new Set<string>();
 const estimate=(p:Point)=>{const dx=Math.abs(p.x-to.x),dz=Math.abs(p.z-to.z);return Math.min(dx,dz)*(Math.SQRT2-1)+Math.max(dx,dz);};
 const heap:{p:Point;id:string;f:number}[]=[{p:from,id:key(from),f:estimate(from)}];
 const push=(node:{p:Point;id:string;f:number})=>{
  heap.push(node);let i=heap.length-1;
  while(i>0){const p=(i-1)>>1;if(heap[p].f<=heap[i].f)break;[heap[p],heap[i]]=[heap[i],heap[p]];i=p;}
 };
 const pop=()=>{
  const top=heap[0],last=heap.pop()!;
  if(heap.length){heap[0]=last;let i=0;while(true){let s=i,l=i*2+1,r=l+1;if(l<heap.length&&heap[l].f<heap[s].f)s=l;if(r<heap.length&&heap[r].f<heap[s].f)s=r;if(s===i)break;[heap[i],heap[s]]=[heap[s],heap[i]];i=s;}}
  return top;
 };
 while(heap.length){
  const {p:current,id}=pop();
  if(closed.has(id))continue;
  if(id===toKey){
   const route:Point[]=[safeEnd];let step:Point|undefined=current;
   while(step){route.push(step);step=parent.get(key(step));}
   route.reverse();route.unshift(safeStart);
   const unique=route.filter((p,i)=>i===0||Math.hypot(p.x-route[i-1].x,p.z-route[i-1].z)>.0001);
   if(unique.length<=2)return unique;
   const smooth:Point[]=[unique[0]];let anchor=0;
   while(anchor<unique.length-1){
    let next=unique.length-1;
    while(next>anchor+1&&!canWalkStraight(unique[anchor],unique[next],tables,ignoreId))next--;
    smooth.push(unique[next]);anchor=next;
   }
   return smooth;
  }
  closed.add(id);
  const base=cost.get(id)!;
  for(const [dx,dz,stepCost] of NEIGHBORS){
   const n={x:current.x+dx,z:current.z+dz},nid=key(n);
   if(!inBounds(n,roof)||closed.has(nid)||blockedAt(n,tables,ignoreId))continue;
   if(dx!==0&&dz!==0){
    const c1={x:current.x+dx,z:current.z},c2={x:current.x,z:current.z+dz};
    if(!inBounds(c1,roof)||!inBounds(c2,roof)||blockedAt(c1,tables,ignoreId)||blockedAt(c2,tables,ignoreId))continue;
   }
   const next=base+stepCost;
   if(next<(cost.get(nid)??Infinity)){cost.set(nid,next);parent.set(nid,current);push({p:n,id:nid,f:next+estimate(n)});}
  }
 }
 return [safeStart];
}
export const pathLength=(route:Point[])=>route.slice(1).reduce((n,p,i)=>n+Math.hypot(p.x-route[i].x,p.z-route[i].z),0);

export const DINING_SEATS=[
 {x:-2.8,z:0,rotation:Math.PI/2}, {x:2.8,z:0,rotation:-Math.PI/2},
 {x:0,z:-2.8,rotation:0}, {x:0,z:2.8,rotation:Math.PI},
];
export const seatPoint=(table:Table,index:number):Point=>({x:mapPos(table.x)+DINING_SEATS[index%4].x,z:mapPos(table.y)+DINING_SEATS[index%4].z});
/** Approach beside the assigned chair; only the final seating motion enters its footprint. */
const seatRoutes=new Map<string,Point[]>();
export function customerSeatPath(table:Table,index:number,all:Table[]):Point[]{
 const roof=!!table.floor,tables=onFloor(all,roof?1:0),entry=roof?ROOF_ENTRY:{x:0,z:ROOM.entry};
 const cacheKey=(roof?'roof:':'')+layoutKey(tables)+':'+table.id+':'+index;
 const cached=seatRoutes.get(cacheKey);if(cached)return cached;
 const seat=DINING_SEATS[index%4],cx=mapPos(table.x),cz=mapPos(table.y);
 const ux=seat.x/2.8,uz=seat.z/2.8,tx=-uz,tz=ux;
 for(const dist of [4.1,3.85])for(const side of [1,-1]){
  const approach=clampPoint({x:cx+ux*dist+tx*1.25*side,z:cz+uz*dist+tz*1.25*side},roof);
  const beside=clampPoint({x:cx+seat.x+tx*1.25*side,z:cz+seat.z+tz*1.25*side},roof);
  if(blockedAt(approach,tables)||blockedAt(beside,tables,table.id))continue;
  const aisle=walkingPath(entry,approach,tables);
  if(aisle.length<2)continue;
  const route=[...aisle,beside,seatPoint(table,index)];
  if(seatRoutes.size>=128)seatRoutes.delete(seatRoutes.keys().next().value!);
  seatRoutes.set(cacheKey,route);
  return route;
 }
 const direct=walkingPath(entry,seatPoint(table,index),tables,table.id);
 return direct.length>=2?direct:[entry,seatPoint(table,index)];
}
export function customerTravelTime(table:Table,partySize:number,tables:Table[]){
 return Math.max(...Array.from({length:Math.max(1,Math.min(4,partySize))},(_,i)=>pathLength(customerSeatPath(table,i,tables))/4+i*.35))+.6;
}
type Walker={id?:string;floor?:1;x:number;y:number;state?:string;walkRoute?:Point[];walkDestination?:string;walkStep?:number};
export function walkStaff(walker:Walker,end:Point,all:Table[],distance:number){
 const tables=onFloor(all,walker.floor??0);
 const destination=`${end.x}:${end.z}:${layoutKey(tables)}`;
 if(walker.walkDestination!==destination){walker.walkRoute=walkingPath({x:walker.x,z:walker.y},end,tables);walker.walkStep=1;walker.walkDestination=destination;}
 const route=walker.walkRoute!;
 while(distance>0&&(walker.walkStep??1)<route.length){
  const p=route[walker.walkStep??1],length=Math.hypot(p.x-walker.x,p.z-walker.y);
  if(length<=distance){walker.x=p.x;walker.y=p.z;distance-=length;walker.walkStep=(walker.walkStep??1)+1;}
  else {walker.x+=(p.x-walker.x)/length*distance;walker.y+=(p.z-walker.y)/length*distance;distance=0;}
 }
}

/** Lightweight circular repulsion steering (`r = 0.55m`) preventing moving staff from overlapping. */
/** Make room sideways, never backwards: two people meeting head-on each step to their right and walk on,
 *  instead of holding each other in place for the rest of the shift. */
function stepAside(w:Walker,px:number,pz:number,tables:Table[],roof:boolean){
 const next=w.walkRoute?.[w.walkStep??1],hx=(next?.x??w.x)-w.x,hz=(next?.z??w.y)-w.y,length=Math.hypot(hx,hz);
 const tries:[number,number][]=[[px,pz]];
 if(length>1e-3){
  const fx=hx/length,fz=hz/length,back=px*fx+pz*fz;
  if(back<0){
   const size=Math.hypot(px,pz),side=-px*fz+pz*fx>=-size*.3?1:-1;
   tries[0]=[-fz*size*side,fx*size*side];tries.push([fz*size*side,-fx*size*side]);
  }
 }
 for(const [dx,dz] of tries){const cand={x:w.x+dx,z:w.y+dz};if(inBounds(cand,roof)&&!blockedAt(cand,tables)){w.x=cand.x;w.y=cand.z;return;}}
}
export function separateAgents(agents:Walker[],all:Table[],radius=.55,maxStep=.35){
 const minDist=radius*2;
 for(let i=0;i<agents.length;i++)for(let j=i+1;j<agents.length;j++){
  const a=agents[i],b=agents[j];if(a.floor!==b.floor)continue;
  const tables=onFloor(all,a.floor??0),roof=isRoof(tables);
  const aMoving=a.state&&a.state.startsWith('walking'),bMoving=b.state&&b.state.startsWith('walking');
  if(!aMoving&&!bMoving)continue;
  let dx=b.x-a.x,dz=b.y-a.y,dist=Math.hypot(dx,dz);
  if(dist>=minDist)continue;
  if(dist<1e-4){dx=i<j?1:-1;dz=0;dist=1;}
  const push=Math.min(maxStep,(minDist-dist)*(aMoving&&bMoving?.5:1));
  const nx=dx/dist,nz=dz/dist;
  if(aMoving)stepAside(a,-nx*push,-nz*push,tables,roof);
  if(bMoving)stepAside(b,nx*push,nz*push,tables,roof);
 }
}
