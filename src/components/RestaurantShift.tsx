import {activeRecipes,nextMilestone,shiftLabel} from '../gameplay';
import type {GameState} from '../hooks/useGameLoop';
import {restaurantStockPlan} from '../restaurantPurchasing';
import {ManagementRow} from './ManagementWindow';

/** How many ingredients on today's menu have fallen to the point where they should be ordered again. */
export function lowStockIngredients(state:GameState){
 const targets=restaurantStockPlan(state).ingredients,needed=new Set(state.recipes.filter(r=>r.unlocked&&state.activeMenu.includes(r.id)).flatMap(r=>Object.keys(r.ingredients??{})));
 return [...needed].filter(id=>(state.inventory[id]||0)<(targets[id]?.reorderAt??1)).length;
}

/** How a restaurant or café is doing right now, and the next thing to look at. The same wherever it is opened from. */
export function RestaurantShift({state,onOpen}:{state:GameState;onOpen:(screen:'staff'|'inventory'|'recipes'|'upgrades')=>void}){
 const {chefs,waiters,cleaners}=state.staff,milestone=nextMilestone(state),low=lowStockIngredients(state);
 const busy=state.tables.filter(table=>table.customerId).length;
 const count=(n:number,one:string)=>`${n} ${one}${n===1?'':'s'}`;
 return <>
  <div className="report-tiles">{([['guests inside',state.customers.length],['orders in the kitchen',state.orders.length],['tables busy',`${busy}/${state.tables.length}`]] as [string,string|number][]).map(([label,value])=><article key={label}><strong>{value}</strong><span>{label}</span></article>)}</div>
  <div className="management-rows">
   <ManagementRow icon="staff" title="Your crew" detail={waiters?`${count(chefs,'cook')}, ${count(waiters,'waiter')}, ${count(cleaners,'cleaner')}`:'You take orders and serve until you hire a waiter'} action="Hire staff" onClick={()=>onOpen('staff')}/>
   <ManagementRow icon="inventory" title="Stock" detail={low?`${low} ${low===1?'ingredient is':'ingredients are'} running low`:'Every dish has its ingredients'} action={low?'Order now':'Check stock'} urgent={low>0} onClick={()=>onOpen('inventory')}/>
   <ManagementRow icon="prices" title="Menu" detail={`${activeRecipes(state).length} dishes on sale`} action="Edit menu" onClick={()=>onOpen('recipes')}/>
   <ManagementRow icon="upgrades" title={shiftLabel(state)} detail={`${milestone.text}${milestone.target>1?`, ${milestone.current} of ${milestone.target}`:''}`} action="Upgrade" onClick={()=>onOpen('upgrades')}/>
  </div>
 </>;
}
