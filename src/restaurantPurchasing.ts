import type {GameState} from './hooks/useGameLoop';
import {visibleRestaurantRecipes} from './restaurantMenu';

export type StockTarget={target:number;reorderAt:number};
/** Sales belong to this restaurant. Old saves fall back to their own lifetime sales. */
export function restaurantStockPlan(state:GameState){
  const coverageDays=Math.max(2,Math.min(5,state.manager.target/10));
  const elapsed=Math.max(1/7,Math.min(1,state.time/100));
  const ingredients:Record<string,StockTarget>={};
  const dishes=visibleRestaurantRecipes(state).filter(r=>r.unlocked&&state.activeMenu.includes(r.id)).map(recipe=>{
    const sold=state.weekStats.itemsSold[recipe.id]??0;
    const lifetime=state.stats.itemsSold[recipe.id]??0;
    const previous=state.lastWeekItemSales?.[recipe.id];
    const history=previous??Math.max(0,lifetime-sold)/Math.max(1,state.week-1);
    const isNew=previous===undefined&&lifetime===0&&sold===0;
    // In a first week there is no history: only this week's sales say how much the room eats.
    const first=previous===undefined&&lifetime<=sold;
    const currentWeight=state.phase==='planning'?0:first?1:Math.min(.85,elapsed);
    const weeklyDemand=history*(1-currentWeight)+(sold/elapsed)*currentWeight;
    // A full dining room needs more than two trial plates of each new dish.
    const trial=Math.max(2,Math.ceil(state.tables.length*2/3)),forecast=Math.max(1,Math.ceil(weeklyDemand*coverageDays/7));
    const portions=isNew?trial:first&&state.phase!=='planning'?Math.max(trial,forecast):forecast;
    const pace=isNew?'New · trial':weeklyDemand<7?'Slow seller':weeklyDemand<21?'Steady':'Popular';
    for(const [id,qty] of Object.entries(recipe.ingredients)){
      const target=ingredients[id]??{target:0,reorderAt:0};
      target.target+=qty*portions;
      // Deliveries come the next morning, so order while there is still more than a day of cooking left.
      target.reorderAt+=qty*Math.max(1,Math.ceil(portions*2/3));
      ingredients[id]=target;
    }
    return {id:recipe.id,name:recipe.name,sold,weeklyDemand,portions,pace};
  });
  return {coverageDays,dishes,ingredients};
}
