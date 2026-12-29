import {scheduledMenu} from './career/restaurant';
import {manageRestaurantStockroom} from './inventory/restaurantStockroom';
import type { GameState, WeekSummary } from './hooks/useGameLoop';
import { INGREDIENTS, Recipe } from './data/recipes';
import {restaurantMenuLimit} from './restaurantProgression';
import {serviceProfile} from './restaurantPersonality';
import {freshnessModifier} from './restaurantOperations';
import {visibleRestaurantRecipes,menuRecipeBlocker,MenuState} from './restaurantMenu';
import {restaurantStockPlan} from './restaurantPurchasing';

export const SHIFT_SECONDS = 180;
export const MENU_LIMIT = 6;
export const STARTING_MONEY = 1200;
export const STAFF_LIMITS = { waiter: 4, chef: 4, cleaner: 3, manager: 1 };
export const STAFF_UNLOCKS = { waiter: 6, chef: 6, cleaner: 16, manager: 40 };
/** The rooftop team comes on top of the dining-room limits. */
export const ROOF_STAFF_LIMITS = { waiter: 3, cleaner: 2 };
export const roofStaffCount=(state:Pick<GameState,'waiterEntities'|'cleanerEntities'>,role:'waiter'|'cleaner')=>(role==='waiter'?state.waiterEntities:state.cleanerEntities).filter(e=>e.floor).length;
export const MANAGER_COST = 300;
export const RESTAURANT_MANAGER_BUDGETS=[0,75,150,300,600,1200,2500,5000,10000];
export const SALARIES = { waiter: 24, chef: 35, cleaner: 15, manager: 45 };
export const STARTING_INVENTORY = { water: 60, coffee_bean: 30, potato: 50, oil: 25, spices: 25, fruit: 40, sugar: 30 };
export const INITIAL_INVENTORY_VALUE = Object.entries(STARTING_INVENTORY).reduce((sum, [id, qty]) => sum + INGREDIENTS[id].cost * qty, 0);
export const UPGRADE_COSTS = {
  table: (count: number) => Math.round(250 * 1.5 ** (count - 2)),
  waiter: (count: number) => 120 + count * 60,
  chef: (count: number) => 180 + Math.max(0, count - 1) * 90,
  cleaner: (count: number) => 90 + count * 45,
  mealPrice: (_level: number) => Infinity,
  cookingSpeed: (level: number) => Math.round(180 * 1.7 ** level),
  spawnRate: (level: number) => Math.round(140 * 1.7 ** level),
};

export function activeRecipes(state: MenuState) {
  const menu='time' in state?scheduledMenu(state as GameState):state.activeMenu;
  return visibleRestaurantRecipes(state).filter(r => r.unlocked && menu.includes(r.id));
}

export function demandFor(recipe: Recipe) {
  const ratio = recipe.price / Math.max(1, recipe.basePrice);
  if (ratio < 1) {
    return Math.min(1.35, 1 + 0.35 * Math.min(1, (1 - ratio) / 0.3));
  }
  return Math.exp(-2.5 * (ratio - 1));
}

export function menuDemand(state: MenuState) {
  const menu = activeRecipes(state);
  return menu.length ? menu.reduce((sum, r) => sum + demandFor(r), 0) / menu.length : 0;
}

export function chooseRecipe(recipes: Recipe[], random = Math.random) {
  let roll = random() * recipes.reduce((sum, r) => sum + demandFor(r), 0);
  return recipes.find(r => (roll -= demandFor(r)) <= 0) ?? recipes[recipes.length - 1];
}

export function weeklyWages(staff: GameState['staff']) {
  return staff.chefs * SALARIES.chef + staff.waiters * SALARIES.waiter + staff.cleaners * SALARIES.cleaner + (staff.hasManager ? SALARIES.manager : 0);
}

export function canHire(state: GameState, type: keyof typeof STAFF_UNLOCKS) {
  const count = type === 'manager' ? Number(state.staff.hasManager) : state.staff[`${type}s`];
  return (state.testingUnlocked || state.stats.customersServed >= STAFF_UNLOCKS[type]) && count-(type==='waiter'||type==='cleaner'?roofStaffCount(state,type):0) < STAFF_LIMITS[type];
}

export function shiftLabel(state: Pick<GameState, 'phase' | 'time' | 'isRestaurantOpen' | 'restaurantType'>) {
  if (state.phase === 'planning') return 'Plan your shift';
  if (state.phase === 'closing') return 'Finishing last orders';
  if (!state.isRestaurantOpen) return 'Arrivals paused · shift continues';
  if(state.restaurantType)return `${serviceProfile(state).rush} · ${serviceProfile(state).station}`;
  if (state.time < 40) return 'Lunch rush starts at 40%';
  if (state.time < 70) return 'Lunch rush · extra guests';
  return 'Final service';
}

export function nextMilestone(state: GameState) {
  if (state.testingUnlocked) return { text: 'Testing mode · all staff and recipes available', current: 1, target: 1 };
  const served = state.stats.customersServed;
  if (!state.staff.waiters) return { text: served < 6 ? 'Serve 6 guests to unlock a waiter' : 'First waiter unlocked — visit Staff', current: Math.min(served, 6), target: 6 };
  if (!state.staff.cleaners) return { text: served < 16 ? 'Serve 16 guests to unlock a cleaner' : 'Cleaner unlocked — visit Staff', current: Math.min(served, 16), target: 16 };
  if (served < 40) return { text: 'Serve 40 guests to unlock purchasing help', current: served, target: 40 };
  if ((state.restaurantLevel ?? 1) < 2) return { text: served < 60 ? 'Serve 60 guests for Restaurant Level 2 (+menu slots)' : 'Level 2 ready — open Upgrades', current: Math.min(served, 60), target: 60 };
  if (state.tables.length < 6) return { text: 'Expand dining room to 6 tables', current: state.tables.length, target: 6 };
  if ((state.performance?.profitableStreak ?? 0) < 1) return { text: 'Finish a profitable shift with walkouts under 10%', current: state.weekStats.served, target: Math.max(20, state.weekStats.served + state.weekStats.lost) };
  if ((state.restaurantLevel ?? 1) < 3) return { text: served < 180 ? 'Serve 180 guests for Level 3 (unlocks Hotels)' : 'Level 3 ready — open Upgrades', current: Math.min(served, 180), target: 180 };
  return { text: 'Expand into new businesses via Property Market', current: state.weekStats.served, target: Math.max(25, state.weekStats.served + state.weekStats.lost) };
}

export function toggleMenuRecipe(state: GameState, id: string, menuLimit=restaurantMenuLimit(state)): GameState {
  const selected = state.activeMenu.includes(id);
  if (menuRecipeBlocker(state,id,menuLimit)) return state;
  const next = { ...state, activeMenu: selected ? state.activeMenu.filter(item => item !== id) : [...state.activeMenu, id] };
  return selected ? next : applyManagerPurchases(next, id);
}

export function purchasingPlan(state: GameState, addedRecipeId?: string) {
  if (!state.staff.hasManager || !state.manager.enabled || (!addedRecipeId && state.phase === 'planning')) return [];
  const obligations=state.cashProtection?.total??state.pendingPayroll.reduce((n,p)=>n+p.amount,0)+state.weekStats.wages;
  let budget = Math.max(0, Math.min(state.manager.budget - state.manager.spent, state.money - state.manager.reserve-obligations));
  const menu=activeRecipes(state),added=menu.find(r=>r.id===addedRecipeId);
  if(addedRecipeId&&!added)return [];
  const forecast=restaurantStockPlan(state);
  const purchases=Object.entries(forecast.ingredients).filter(([id,target])=>INGREDIENTS[id]&&
    (added?!!added.ingredients[id]&&(state.inventory[id]??0)<target.target:(state.inventory[id]??0)<target.reorderAt))
    .map(([id,target])=>({id,...target,stock:state.inventory[id]??0,qty:0,cost:0,unitCost:INGREDIENTS[id].cost}));
  const buy=(item:typeof purchases[number],quantity:number)=>{
    const qty=Math.min(Math.max(0,quantity),item.target-item.stock-item.qty,Math.floor((budget+1e-8)/item.unitCost));
    if(qty<=0)return false;
    item.qty+=qty;item.cost+=qty*item.unitCost;budget-=qty*item.unitCost;return true;
  };
  // Complete meals first. Avoid spending the budget on a single shared ingredient.
  const priority=added?[added]:[...menu].sort((a,b)=>(forecast.dishes.find(d=>d.id===b.id)?.weeklyDemand??0)-(forecast.dishes.find(d=>d.id===a.id)?.weeklyDemand??0));
  for(const recipe of priority)for(const [id,required] of Object.entries(recipe.ingredients)){
    const item=purchases.find(p=>p.id===id);
    if(item)buy(item,required-item.stock-item.qty);
  }
  let bought=true;
  while(bought){
    bought=false;
    purchases.sort((a,b)=>(a.stock+a.qty)/a.target-(b.stock+b.qty)/b.target);
    for(const item of purchases)if(buy(item,1))bought=true;
  }
  return purchases.filter(item=>item.qty>0).map(({id,qty,cost,unitCost})=>({id,qty,cost,unitCost}));
}

/** Uses the same accounting for menu changes and ongoing manager replenishment. */
export function applyManagerPurchases(state: GameState, addedRecipeId?: string): GameState {
  if(state.stockroom)return manageRestaurantStockroom(state,!!addedRecipeId);
  const plan = purchasingPlan(state, addedRecipeId);
  if (!plan.length) return state;
  const next = { ...state, manager: { ...state.manager }, inventory: { ...state.inventory },
    inventoryBatches: { ...state.inventoryBatches }, stats: { ...state.stats } };
  for (const purchase of plan) {
    next.money -= purchase.cost;
    next.manager.spent += purchase.cost;
    next.inventory[purchase.id] = (next.inventory[purchase.id] || 0) + purchase.qty;
    next.inventoryBatches[purchase.id] = [...(next.inventoryBatches[purchase.id] || []), {qty: purchase.qty, costPerUnit: purchase.unitCost}];
    next.stats.inventoryCosts += purchase.cost;
    next.stats.totalExpenses += purchase.cost;
  }
  return next;
}

export function finishShift(state: GameState): GameState {
  let endOfWeekSpoiled = 0;
  const inventory = { ...state.inventory };
  const inventoryBatches = { ...state.inventoryBatches };
  for (const id of state.stockroom?[]:Object.keys(inventory)) {
    let remaining = inventory[id] > 5 ? Math.floor(inventory[id] * 0.05) : 0;
    inventory[id] -= remaining;
    inventoryBatches[id] = (inventoryBatches[id] || []).flatMap(batch => {
      const used = Math.min(remaining, batch.qty);
      remaining -= used;
      endOfWeekSpoiled += used * batch.costPerUnit;
      return batch.qty > used ? [{ ...batch, qty: batch.qty - used }] : [];
    });
  }
  const spoiledCost = (state.weekStats.spoilage ?? 0) + endOfWeekSpoiled;
  const { served, lost, revenue, tips, foodCost, wages: accruedWages, fees } = state.weekStats;
  const wages = Math.round(accruedWages * 100) / 100;
  const profit = revenue - foodCost - wages - fees - spoiledCost;
  const topId = Object.entries(state.weekStats.itemsSold).sort((a, b) => b[1] - a[1])[0]?.[0];
  const summary: WeekSummary = {
    week: state.week, served, lost, revenue, tips,
    foodCost, wages, fees, spoilage: spoiledCost, profit, payrollDueWeek: state.week + 1,
    starRating: served + lost ? Math.round(50 * served / (served + lost)) / 10 : 0,
    topDish: state.recipes.find(r => r.id === topId)?.name,
    feedback: (lost > served * 0.2 ? 'Too many guests left. Prioritize waiting tables, simplify the menu, or add kitchen help.'
      : menuDemand(state) < 0.6 ? 'High menu prices reduced demand. Try lowering a popular dish next shift.'
      : spoiledCost > revenue * 0.15 ? 'Unused stock ate into your profit. Buy smaller batches or lower the manager’s stock target.'
      : profit < 0 ? 'Costs exceeded sales. Review wages and food margins before expanding.'
      : 'Service is working. Try a new dish or more tables when your team has spare capacity.')
      + (lost > 0 ? ' Unstarted orders returned raw ingredients; partially cooked walkouts counted as food waste.' : ''),
  };
  return {
    ...state, inventory, inventoryBatches,
    lastWeekItemSales: {...Object.fromEntries(activeRecipes(state).map(r=>[r.id,0])),...state.weekStats.itemsSold},
    pendingPayroll: [...state.pendingPayroll, { amount: wages, dueWeek: state.week + 1 }], phase: 'planning', isRestaurantOpen: false,
    week: state.week + 1, time: 0, weekSummary: summary, priorityTableId: null,
    stats: { ...state.stats, salaryCosts: state.stats.salaryCosts + wages, spoilageCosts: state.stats.spoilageCosts + (state.stockroom?0:endOfWeekSpoiled), totalExpenses: state.stats.totalExpenses + wages + (state.stockroom?0:endOfWeekSpoiled) },
    weekStats: { revenue: 0, tips: 0, served: 0, lost: 0, itemsSold: {}, foodCost: 0, wages: 0, fees: 0 },
    manager: { ...state.manager, spent: 0, ...(managerFollowsSales(state)?{budget:managerBudget(state),auto:true}:{}) },
    tables: state.tables.map(t => ({ ...t, customerId: null, isDirty: false })),
    waiterEntities: state.waiterEntities.map(w => ({ ...w, state: 'idle', stamina: 100, targetTableId: null })),
    chefEntities: state.chefEntities.map(c => ({ ...c, state: 'idle', stamina: 100 })),
    cleanerEntities: state.cleanerEntities.map(c => ({ ...c, state: 'idle', stamina: 100, targetTableId: null })),
  };
}


export function startOrPauseArrivals(state: GameState): GameState {
  if (state.weekSummary || state.phase === 'closing' || !activeRecipes(state).length) return state;
  return { ...state, phase: 'service', isRestaurantOpen: !state.isRestaurantOpen };
}

export function hireStaff(state: GameState, type: keyof typeof STAFF_UNLOCKS, roof=false): GameState {
  if (!roof&&!canHire(state, type)) return state;
  const count = type === 'manager' ? Number(state.staff.hasManager) : state.staff[`${type}s`];
  const cost = type === 'manager' ? MANAGER_COST : UPGRADE_COSTS[type](count);
  if (state.money < cost) return state;
  const seq = state.nextEntityId ?? 1;
  const next = { ...state, nextEntityId: seq + 1, money: state.money - cost, staff: { ...state.staff },
    stats: { ...state.stats, managerCosts: state.stats.managerCosts + cost, totalExpenses: state.stats.totalExpenses + cost } };
  const id = `${type}_${seq}_${count}`;
  if (type === 'manager') {
    next.staff.hasManager = true;
    // Only what sells is bought, but $150 a week cannot feed a busy room. Until the player sets a budget it follows the sales.
    if (state.manager.budget === 150) next.manager = { ...state.manager, budget: 2000, auto: true };
  }
  if (type === 'chef') {
    next.staff.chefs++;
    next.chefEntities = [...state.chefEntities, { id, state: 'idle', stamina: 100 }];
  }
  if (type === 'waiter') {
    next.staff.waiters++;
    next.waiterEntities = [...state.waiterEntities, { id, state: 'idle', targetCustomerId: null, targetOrderId: null, targetTableId: null, ...(roof?{floor:1 as const,x:-6,y:-1.5}:{x:-5+count*2,y:-8}), stamina: 100 }];
  }
  if (type === 'cleaner') {
    next.staff.cleaners++;
    next.cleanerEntities = [...state.cleanerEntities, { id, state: 'idle', targetTableId: null, ...(roof?{floor:1 as const,x:14,y:-1.5}:{x:-18+count*1.1,y:-7}), stamina: 100 }];
  }
  return next;
}

/** Older saves kept the old $150 limit unless the player chose another one. */
const managerFollowsSales=(state:GameState)=>state.manager.auto??(state.staff.hasManager&&[150,1200].includes(state.manager.budget));
/** Room for twice last week's purchases, in steps of $100. Only what sells is bought, so a larger limit costs nothing. */
export const managerBudget=(state:GameState)=>Math.min(20000,Math.max(2000,state.manager.budget,Math.ceil(state.manager.spent*2/100)*100));

export function changeManagerSettings(state: GameState, changes: Partial<GameState['manager']>): GameState {
  return { ...state, manager: {
    ...state.manager,
    ...(changes.budget!==undefined?{auto:false}:{}),
    enabled: typeof changes.enabled === 'boolean' ? changes.enabled : state.manager.enabled,
    target: [20, 30, 50].includes(changes.target) ? changes.target : state.manager.target,
    budget: Number.isInteger(changes.budget)&&changes.budget!>=0&&changes.budget!<=20000 ? changes.budget! : state.manager.budget,
    reserve: [100, 150, 300, 500].includes(changes.reserve) ? changes.reserve : state.manager.reserve,
  } };
}

export function payDueWages(state: GameState): GameState {
  const due = state.pendingPayroll.filter(p => state.week > p.dueWeek || (state.week === p.dueWeek && state.time >= 300 / 7));
  if (!due.length) return state;
  const day=(state.week-1)*7+Math.min(7,Math.floor(state.time*7/100)+1);
  if(state.lastPayrollAttemptDay===day)return state;
  let available=Math.max(0,Math.floor((state.money+1e-8)*100)/100),amount=0;
  const pendingPayroll=state.pendingPayroll.flatMap(p=>{
    if(!due.includes(p))return [p];
    const paid=Math.min(p.amount,available);available-=paid;amount+=paid;
    const balance=Math.round((p.amount-paid)*100)/100;return balance>0?[{...p,amount:balance}]:[];
  });
  const overdue=pendingPayroll.filter(p=>state.week>p.dueWeek||(state.week===p.dueWeek&&state.time>=300/7)).reduce((sum,p)=>sum+p.amount,0);
  // Currency arithmetic can leave a sub-cent floating-point remainder at zero.
  const remainingCash=state.money-amount;
  const money=remainingCash<0&&remainingCash>-1e-8?0:remainingCash;
  const text=overdue>0?`${amount?'Wages paid: $'+amount.toFixed(2)+' · ':''}$${overdue.toFixed(2)} wages still owed · retry next game day`:'Weekly wages paid: $'+amount.toFixed(2);
  return { ...state, money, pendingPayroll,lastPayrollAttemptDay:day,
    floatingEvents: [...state.floatingEvents, { id: 'payroll_'+day, x: 0, z: 0, text, type: 'info', createdAt: Date.now() }] };
}

export function serveReadyTable(state: GameState, orderId: string): GameState {
  const order = state.orders.find(o => o.id === orderId);
  if (!order || order.tableId.startsWith('online_')) return state;
  const customer = state.customers.find(c => c.id === order.customerId && c.state === 'waiting_food');
  const tableOrders = state.orders.filter(o => o.tableId === order.tableId);
  if (!customer || tableOrders.some(o => o.state !== 'ready')) return state;
  const itemsSold = { ...state.stats.itemsSold };
  const itemRevenues = { ...state.stats.itemRevenues };
  const weeklyItems = { ...state.weekStats.itemsSold };
  for (const item of tableOrders) {
    itemsSold[item.recipeId] = (itemsSold[item.recipeId] || 0) + 1;
    weeklyItems[item.recipeId] = (weeklyItems[item.recipeId] || 0) + 1;
    itemRevenues[item.recipeId] = (itemRevenues[item.recipeId] || 0) + item.price;
  }
  return { ...state, orders: state.orders.filter(o => o.tableId !== order.tableId),
    customers: state.customers.map(c => c.id === customer.id ? { ...c, state: 'eating', servedRecipeIds: tableOrders.map(item => item.recipeId), patience: c.maxPatience, tipModifier: Math.max(0.25, c.patience / (c.maxPatience * 1.5))*freshnessModifier(state,tableOrders) } : c),
    stats: { ...state.stats, itemsSold, itemRevenues }, weekStats: { ...state.weekStats, itemsSold: weeklyItems } };
}
