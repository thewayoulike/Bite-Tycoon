import test from 'node:test';
import assert from 'node:assert/strict';
import {INITIAL_STATE,advanceGame,mapPos,type GameState} from '../src/hooks/useGameLoop';
import {createEmpire,parseEmpireSave,unlockTestDistrict} from '../src/empire/empire';
import {buildTerrace} from '../src/career/restaurant';
import {roofStaffCount,ROOF_STAFF_LIMITS,canHire} from '../src/gameplay';
import {buyRoofTable,hireRoofStaff,MAX_ROOF_TABLES,moveRoofStaff,openTables,roofOpen,roofTableBlocker,roofTableCost,roofTables,tableLabel} from '../src/restaurantRooftop';
import {applyTableLayout,autoSpace,blockedAt,customerSeatPath,layoutProblem,normalizeTableLayout,onFloor,ROOF_ENTRY,servicePoint,storedPos,walkStaff} from '../src/restaurantLayout';
import {unityFrame} from '../src/unity/bridge';

const empire=()=>unlockTestDistrict(createEmpire(structuredClone(INITIAL_STATE)),INITIAL_STATE);
const base=():GameState=>({...empire().restaurants.diner,restaurantLevel:6,money:100000,phase:'planning'});
function rooftop(tables=MAX_ROOF_TABLES,waiters=1,cleaners=1){
 let r=buildTerrace(base());for(let i=0;i<tables;i++)r=buyRoofTable(r);
 for(let i=0;i<waiters;i++)r=hireRoofStaff(r,'waiter');for(let i=0;i<cleaners;i++)r=hireRoofStaff(r,'cleaner');return r;
}

test('rooftop tables need the terrace, cost money and fill the deck without touching the dining room',()=>{
 const before=base();assert.match(roofTableBlocker(before)!,/Build the rooftop/);assert.equal(buyRoofTable(before),before);
 const built=buildTerrace(before),r=rooftop(MAX_ROOF_TABLES,0,0);
 assert.equal(roofTables(r).length,MAX_ROOF_TABLES);assert.equal(onFloor(r.tables,0).length,before.tables.length);
 assert.equal(layoutProblem(r.tables),null);assert.match(roofTableBlocker(r)!,/All 8/);
 assert.equal(built.money-r.money,Array.from({length:MAX_ROOF_TABLES},(_,i)=>roofTableCost(i)).reduce((a,b)=>a+b,0));
 assert.equal(tableLabel(r.tables,roofTables(r)[1].id),'Rooftop table 2');assert.equal(tableLabel(r.tables,r.tables[0].id),'Table 1');
});

test('every rooftop chair and serving place can be reached from the stairs without crossing the bar or a table',()=>{
 const r=rooftop(),roof=roofTables(r);
 for(const table of roof){
  for(let seat=0;seat<4;seat++){const path=customerSeatPath(table,seat,r.tables);assert.deepEqual(path[0],ROOF_ENTRY);assert.ok(path.length>2);for(const p of path.slice(0,-2))assert.equal(blockedAt(p,roof),false,`${table.id} seat ${seat}`);}
  const waiter={x:-6,y:-1.5,floor:1 as const},goal=servicePoint(table);
  for(let i=0;i<600;i++){walkStaff(waiter,goal,r.tables,.25);assert.equal(blockedAt({x:waiter.x,z:waiter.y},roof),false);}
  assert.ok(Math.hypot(waiter.x-goal.x,waiter.y-goal.z)<.45,`${table.id} is served`);
 }
});

test('the rooftop stays closed until it has its own waiter, and staff can move between floors only between weeks',()=>{
 const r=rooftop(3,0,0);assert.equal(roofOpen(r),false);assert.equal(openTables(r).length,onFloor(r.tables,0).length);
 const hired=hireRoofStaff(r,'waiter');assert.ok(roofOpen(hired));assert.equal(openTables(hired).length,r.tables.length);
 assert.equal(hired.staff.waiters,r.staff.waiters+1);assert.equal(hired.waiterEntities.length,hired.staff.waiters);
 let full=hired;for(let i=0;i<9;i++)full=hireRoofStaff(full,'waiter');assert.equal(roofStaffCount(full,'waiter'),ROOF_STAFF_LIMITS.waiter);
 assert.ok(canHire({...full,staff:{...full.staff}},'waiter')===canHire(r,'waiter'),'the rooftop team leaves the dining-room limit alone');
 const down=moveRoofStaff(hired,'waiter',false);assert.equal(roofStaffCount(down,'waiter'),0);assert.equal(down.staff.waiters,hired.staff.waiters);
 assert.equal(roofStaffCount(moveRoofStaff(down,'waiter',true),'waiter'),1);
 const busy={...hired,phase:'service' as const};assert.equal(moveRoofStaff(busy,'waiter',false),busy);
});

test('tables are arranged floor by floor and survive saving',()=>{
 const r=rooftop(4),id=roofTables(r)[0].id;
 const moved=applyTableLayout(r,r.tables.map(t=>t.id===id?{...t,x:storedPos(-4.5)}:t));
 assert.equal(mapPos(moved.tables.find(t=>t.id===id)!.x),-4.5);assert.equal(moved.tables.find(t=>t.id===id)!.floor,1);
 assert.equal(applyTableLayout(r,r.tables.map(t=>t.id===id?{...t,y:storedPos(0)}:t)),r,'the bar stays clear');
 assert.equal(normalizeTableLayout(moved),moved);assert.equal(layoutProblem(autoSpace(moved.tables)),null);
 const e=empire();e.restaurants.diner=moved;const loaded=parseEmpireSave(JSON.stringify(e))!.restaurants.diner;
 assert.equal(roofTables(loaded).length,4);assert.equal(roofStaffCount(loaded,'waiter'),1);
});

test('rooftop guests are seated, served and cleared by the rooftop team alone',()=>{
 // No dining-room tables free: everything that happens, happens upstairs.
 let r=rooftop(4,2,1);
 r={...r,phase:'service',isRestaurantOpen:true,time:1,crew:undefined,tables:r.tables.map(t=>t.floor?t:{...t,isDirty:true}),cleanerEntities:r.cleanerEntities.filter(c=>c.floor),
  inventory:Object.fromEntries(Object.keys(r.inventory).map(k=>[k,5000])),upgrades:{...r.upgrades,spawnRate:30}};
 let seated=0,ate=0,dirty=0,cleared=0;const below=r.waiterEntities.filter(w=>!w.floor).map(w=>w.id),was=new Set<string>();
 for(let i=0;i<4000&&r.phase==='service';i++){
  r=advanceGame(r,.1);
  for(const c of r.customers)if(!c.tableId.startsWith('online_')){assert.ok(r.tables.find(t=>t.id===c.tableId)?.floor,'only rooftop tables are free');seated++;if(c.state==='eating')ate++;}
  for(const w of r.waiterEntities)if(below.includes(w.id))assert.equal(w.targetTableId??null,null,'dining-room waiters stay downstairs');
  for(const t of roofTables(r)){if(t.isDirty){dirty++;was.add(t.id);}else if(was.delete(t.id))cleared++;}
 }
 assert.ok(seated>0&&ate>0,'guests eat upstairs');assert.ok(dirty>0&&cleared>0,'their tables are cleared');assert.ok(r.weekStats.revenue>0);
});

test('the picture keeps the two dining floors apart',()=>{
 const e=empire();e.restaurants.diner=rooftop(5,2,1);
 const frame=unityFrame({state:e.restaurants.diner,worldProgress:0,restaurants:e.restaurants,district:e.district,focus:'diner',selected:null} as any,{floor:1,detail:'exterior',area:'center',cutaway:true});
 assert.equal(frame.tables.length,onFloor(e.restaurants.diner.tables,0).length);assert.equal(frame.roof.tables.length,5);
 assert.deepEqual(frame.roof.staff.map(s=>s.role).sort(),['cleaner','waiter','waiter']);
 assert.equal(frame.frontages.find(f=>f.id==='diner')!.roof.tables.length,5);
});
