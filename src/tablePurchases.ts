import {restaurantStockPlan} from './restaurantPurchasing';
import {INGREDIENTS} from './data/recipes';
import type {GameState} from './hooks/useGameLoop';
import {UPGRADE_COSTS,weeklyWages} from './gameplay';
import {autoSpace,nextTablePosition,onFloor} from './restaurantLayout';
import {restaurantTableLimit} from './restaurantProgression';
export function tablePurchaseBlocker(state:GameState,rearrange=false):string|null{
 const count=onFloor(state.tables,0).length;
 if(count>=12)return 'All 12 tables are installed.';
 if(state.restaurantType&&count>=restaurantTableLimit(state))return 'Reach the next restaurant level to unlock more table positions.';
 if(state.money<UPGRADE_COSTS.table(count))return `Needs $${(UPGRADE_COSTS.table(count)-state.money).toLocaleString()} more.`;
 const stock=Object.entries(restaurantStockPlan(state).ingredients).reduce((n,[id,t])=>n+Math.max(0,t.target-(state.inventory[id]??0))*(INGREDIENTS[id]?.cost??0),0);
 const protectedCash=(state.cashProtection?.total??state.pendingPayroll.reduce((n,p)=>n+p.amount,0))+weeklyWages(state.staff)+state.manager.reserve+stock;
 if(!state.testingUnlocked&&state.money-UPGRADE_COSTS.table(count)<protectedCash)return 'Keep cash for stock, wages and bills after adding this table.';
 if(rearrange&&state.phase!=='planning')return 'Auto-arrange between weeks, when the room is empty.';
 if(!rearrange&&!nextTablePosition(state.tables))return 'No clear position. Auto-arrange the room between weeks to fit all 12 tables.';
 return null;
}
export function buyDiningTable(state:GameState,rearrange=false):GameState{
 if(tablePurchaseBlocker(state,rearrange))return state;
 const tables=rearrange?autoSpace(state.tables,0):state.tables;
 const position=nextTablePosition(tables);if(!position)return state;
 const count=onFloor(tables,0).length;let number=count+1;while(tables.some(t=>t.id===`table-${number}`))number++;
 const cost=UPGRADE_COSTS.table(count);
 return {...state,money:state.money-cost,stats:{...state.stats,upgradeCosts:state.stats.upgradeCosts+cost,totalExpenses:state.stats.totalExpenses+cost},tables:[...tables,{id:`table-${number}`,customerId:null,isDirty:false,...position}]};
}
