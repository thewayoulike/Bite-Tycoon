import type {GameState} from '../hooks/useGameLoop';
import {ROOF_STAFF_LIMITS,roofStaffCount,SALARIES,UPGRADE_COSTS} from '../gameplay';
import {MAX_ROOF_TABLES,roofHireBlocker,roofReady,roofTableBlocker,roofTableCost,roofTables,type RoofRole} from '../restaurantRooftop';

type RoofActions={buyRoofTable:()=>void;hireRoofStaff:(role:RoofRole)=>void;moveRoofStaff:(role:RoofRole,up:boolean)=>void};
/** Everything the rooftop needs to earn money: its tables and the people who work there. */
export function RooftopPanel({state,actions,onArrange}:{state:GameState;actions:RoofActions;onArrange:()=>void}){
 const count=roofTables(state).length,planning=state.phase==='planning',waiters=roofStaffCount(state,'waiter');
 const tableBlocked=roofTableBlocker(state);
 const status=!roofReady(state)?'Closed until there is money for its upkeep.':!count?'Closed · add a table to begin.':!waiters?'Closed · hire a rooftop waiter to open it.':`Open · seats up to ${count*4} more guests.`;
 return <section className="rooftop-panel" aria-label="Rooftop terrace">
  <p role="status">{status}</p>
  <button disabled={!!tableBlocked} title={tableBlocked??undefined} onClick={actions.buyRoofTable}>Add table · {count} / {MAX_ROOF_TABLES}{count<MAX_ROOF_TABLES?` · $${roofTableCost(count).toLocaleString()}`:''}</button>
  {tableBlocked&&count<MAX_ROOF_TABLES&&<small>{tableBlocked}</small>}
  <button disabled={!count||!planning} onClick={onArrange}>{planning?'Arrange rooftop tables':'Arrange tables between weeks'}</button>
  {(['waiter','cleaner'] as const).map(role=>{
   const here=roofStaffCount(state,role),blocked=roofHireBlocker(state,role),below=state.staff[`${role}s`]-here,name=role==='waiter'?'Rooftop waiters':'Rooftop cleaners';
   return <div key={role} role="group" aria-label={name}><strong>{name} · {here} / {ROOF_STAFF_LIMITS[role]}</strong>
    <button disabled={!!blocked} title={`$${SALARIES[role]} per full week`} onClick={()=>actions.hireRoofStaff(role)}>{here>=ROOF_STAFF_LIMITS[role]?'Team complete':blocked??`Hire · $${UPGRADE_COSTS[role](state.staff[`${role}s`])}`}</button>
    {planning&&<span><button disabled={!below||here>=ROOF_STAFF_LIMITS[role]} onClick={()=>actions.moveRoofStaff(role,true)}>Bring one up</button><button disabled={!here} onClick={()=>actions.moveRoofStaff(role,false)}>Send one down</button></span>}
   </div>;})}
  {!!count&&!roofStaffCount(state,'cleaner')&&<small>No rooftop cleaner: click used tables to clear them.</small>}
 </section>;
}
