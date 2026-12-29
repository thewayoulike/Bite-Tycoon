import type {GameState} from './hooks/useGameLoop';
import {ROOF_TABLE_POSITIONS,nextTablePosition,onFloor} from './restaurantLayout';
import {restaurantDepth} from './career/restaurant';
import {hireStaff,ROOF_STAFF_LIMITS,roofStaffCount,UPGRADE_COSTS,weeklyWages} from './gameplay';

/** The rooftop is a second dining floor with its own tables, waiters and cleaners; the kitchen is shared. */
export const MAX_ROOF_TABLES=ROOF_TABLE_POSITIONS.length;
export const roofTables=(state:Pick<GameState,'tables'>)=>onFloor(state.tables,1);
export const roofTableCost=(count:number)=>400+count*150;
export const roofReady=(state:GameState)=>restaurantDepth(state).terrace&&restaurantDepth(state).terraceOperational!==false;
/** Guests are only seated upstairs when somebody works there to serve them. */
export const roofOpen=(state:GameState)=>roofReady(state)&&roofStaffCount(state,'waiter')>0;
export const openTables=(state:GameState)=>{const open=roofOpen(state);return state.tables.filter(t=>!t.floor||open);};
/** People see a busy terrace from the street: each open rooftop table brings a few more visits. */
export const roofDemand=(state:GameState)=>roofOpen(state)?1+roofTables(state).length*.04:1;
export function tableLabel(tables:GameState['tables'],id:string){
 const table=tables.find(t=>t.id===id);if(!table)return 'Table';
 const number=onFloor(tables,table.floor??0).findIndex(t=>t.id===id)+1;
 return table.floor?`Rooftop table ${number}`:`Table ${number}`;
}
const bills=(state:GameState)=>(state.cashProtection?.total??state.pendingPayroll.reduce((n,p)=>n+p.amount,0))+weeklyWages(state.staff)+state.manager.reserve;
export function roofTableBlocker(state:GameState):string|null{
 const count=roofTables(state).length,cost=roofTableCost(count);
 if(!restaurantDepth(state).terrace)return 'Build the rooftop terrace first.';
 if(count>=MAX_ROOF_TABLES)return `All ${MAX_ROOF_TABLES} rooftop tables are in place.`;
 if(state.money<cost)return `Needs $${(cost-state.money).toLocaleString()} more.`;
 if(!state.testingUnlocked&&state.money-cost<bills(state))return 'Keep cash for wages and bills after adding this table.';
 if(!nextTablePosition(state.tables,1))return 'No clear space. Arrange the rooftop tables first.';
 return null;
}
export function buyRoofTable(state:GameState):GameState{
 if(roofTableBlocker(state))return state;
 const count=roofTables(state).length,cost=roofTableCost(count),position=nextTablePosition(state.tables,1)!;
 let number=count+1;while(state.tables.some(t=>t.id===`roof-table-${number}`))number++;
 return {...state,money:state.money-cost,stats:{...state.stats,upgradeCosts:state.stats.upgradeCosts+cost,totalExpenses:state.stats.totalExpenses+cost},tables:[...state.tables,{id:`roof-table-${number}`,floor:1,customerId:null,isDirty:false,...position}]};
}
export type RoofRole='waiter'|'cleaner';
export function roofHireBlocker(state:GameState,role:RoofRole):string|null{
 if(!restaurantDepth(state).terrace)return 'Build the rooftop terrace first.';
 if(roofStaffCount(state,role)>=ROOF_STAFF_LIMITS[role])return 'Rooftop team complete';
 const cost=UPGRADE_COSTS[role](state.staff[`${role}s`]);
 return state.money<cost?`Needs $${(cost-state.money).toLocaleString()} more.`:null;
}
export const hireRoofStaff=(state:GameState,role:RoofRole)=>roofHireBlocker(state,role)?state:hireStaff(state,role,true);
/** Send one person up to the rooftop or back down, between weeks. */
export function moveRoofStaff(state:GameState,role:RoofRole,up:boolean):GameState{
 if(state.phase!=='planning'||!restaurantDepth(state).terrace||up&&roofStaffCount(state,role)>=ROOF_STAFF_LIMITS[role])return state;
 const move=<T extends {id:string;floor?:1;x:number;y:number}>(list:T[]):T[]=>{
  const person=list.find(e=>!!e.floor!==up);if(!person)return list;
  return list.map(e=>e===person?{...e,floor:up?1:undefined,x:up?-6:0,y:up?-1.5:-7,walkRoute:undefined,walkDestination:undefined,walkStep:undefined}:e);
 };
 return role==='waiter'?{...state,waiterEntities:move(state.waiterEntities)}:{...state,cleanerEntities:move(state.cleanerEntities)};
}
