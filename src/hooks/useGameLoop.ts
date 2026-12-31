import {addDeparture} from '../empire/customerDepartures';
import {saveRevision,canWriteSave} from '../empire/saveSlots';
import {buildTerrace,advanceRestaurantDepth,restaurantDepth,recipeStation} from '../career/restaurant';
import {advanceCrew,crewPremium,available} from '../career/crew';
import {ensureRestaurantStockroom,advanceRestaurantStockroom,orderRestaurantStock,setRestaurantReorder} from '../inventory/restaurantStockroom';
import type {Stockroom,StockBatch,DeliveryMode,ReorderRule} from '../inventory/stockroom';
import type {WeatherDemand} from '../empire/weather';
import type {RestaurantType} from '../data/restaurantCatalogs';
import {chooseRestaurantType} from '../restaurantTypes';
import {restaurantLevel,restaurantMenuLimit,upgradeRestaurant} from '../restaurantProgression';
import {buyDiningTable} from '../tablePurchases';
import {restaurantRush,serviceProfile,preparationBoost} from '../restaurantPersonality';
import {COOKING_WORK_PER_SECOND,RESTAURANT_STEP_SECONDS} from '../restaurantTiming';
import {RestaurantServicePlan,BistroBooking,servicePlan,changeServicePlan,isPickup,isCoffee,preparationTime,freshnessModifier,chooseServiceRecipe,bookBistroTable,cancelBistroBooking,reservedTableIds,walkInCapacity,advanceBistroBookings} from '../restaurantOperations';
import { useState, useEffect, useCallback, useRef } from 'react';
import {TABLE_POSITIONS,mapPos,ROOM,nextTablePosition,applyTableLayout,normalizeTableLayout,servicePoint,roofStation,walkStaff,customerTravelTime,separateAgents} from '../restaurantLayout';
export {TABLE_POSITIONS,mapPos} from '../restaurantLayout';
import {buyRoofTable,hireRoofStaff,moveRoofStaff,roofDemand,roofOpen,type RoofRole} from '../restaurantRooftop';
import { RECIPES, INGREDIENTS, Recipe, Ingredient } from '../data/recipes';
import { sounds } from '../utils/audio';
import {advanceEmpire, applyDistrictUpdate, createEmpire, districtView, EmpireState, parseEmpireSave, SAVE_KEY, setEmpireSpeed, startEmpireWeek, unlockTestDistrict, updateRestaurant} from '../empire/empire';
import {decideSave, leaderAction, readLeaderLock} from '../empire/sessionGuard';
import type {ExpansionState} from '../prototype/expansionModel';
import {propertyById} from '../prototype/expansionModel';
import {protectedObligations} from '../empire/cashProtection';
import { SHIFT_SECONDS, STARTING_MONEY, STARTING_INVENTORY, UPGRADE_COSTS, activeRecipes, menuDemand, weeklyWages, applyManagerPurchases, finishShift, toggleMenuRecipe, hireStaff, startOrPauseArrivals, changeManagerSettings, payDueWages, serveReadyTable } from '../gameplay';
export { UPGRADE_COSTS, SALARIES } from '../gameplay';

export type CustomerState = 'entering' | 'waiting_order' | 'waiting_food' | 'eating' | 'leaving';

export interface FloatingEvent {
  id: string;
  x: number;
  z: number;
  text: string;
  subtext?: string;
  color?: string;
  createdAt: number;
  type?: 'tip' | 'vip' | 'event' | 'info';
}

export interface WeekSummary {
  depreciation?:number;
  hiring?:number;
  maintenance?:number;
  propertyRent?: number;
  week: number;
  revenue: number;
  tips: number;
  served: number;
  lost: number;
  starRating: number;
  topDish?: string;
  foodCost: number;
  wages: number;
  fees: number;
  spoilage: number;
  profit: number;
  feedback: string;
  payrollDueWeek: number;
}

export interface Customer {
  pickupElapsed?:number;
  pickupSlot?:number;
  bookingName?: string;
  id: string;
  state: CustomerState;
  patience: number;
  maxPatience: number;
  tableId: string;
  actionTimer: number;
  currentBill: number;
  isVIP: boolean;
  vipBonus: number;
  partySize: number;
  tipModifier?: number;
  servedRecipeIds?: string[];
}

export interface Table {
  id: string;
  customerId: string | null;
  x: number;
  y: number;
  isDirty: boolean;
  /** 1 = rooftop terrace. */
  floor?: 1;
}

export const ONLINE_APPS = {
  bitedash: { id: 'bitedash', name: 'BiteDash', cost: 100, fee: 0.20, spawnMultiplier: 1.0 },
  foodpanda: { id: 'foodpanda', name: 'FoodPanda', cost: 100, fee: 0.15, spawnMultiplier: 0.8 },
  ubereats: { id: 'ubereats', name: 'UberEats', cost: 100, fee: 0.25, spawnMultiplier: 1.5 },
};

export interface Order {
  readyAt?: number;
  id: string;
  customerId: string;
  tableId: string;
  recipeId: string;
  state: 'pending' | 'cooking' | 'ready';
  progress: number;
  isOnFire: boolean;
  price: number;
  /** Ingredients taken for this ticket, returned if the guest leaves before it is served. */
  stock?: { id: string; qty: number; cost: number }[];
}

export interface WaiterEntity {
  floor?: 1;
  id: string;
  state: 'idle' | 'walking_to_order' | 'taking_order' | 'walking_to_counter_with_order' | 'walking_to_serve' | 'walking_to_counter_empty' | 'walking_to_table' | 'cleaning' | 'on_break';
  targetCustomerId: string | null;
  targetOrderId: string | null;
  targetTableId?: string | null;
  actionTimer?: number;
  x: number;
  y: number;
  stamina: number;
  walkRoute?: {x:number;z:number}[];
  walkDestination?: string;
  walkStep?: number;
}

export interface ChefEntity {
  id: string;
  state: 'idle' | 'on_break';
  stamina: number;
}

export interface CleanerEntity {
  floor?: 1;
  id: string;
  state: 'idle' | 'walking_to_table' | 'cleaning' | 'walking_to_counter' | 'on_break';
  targetTableId: string | null;
  actionTimer?: number;
  x: number;
  y: number;
  stamina: number;
}

export interface GameState {
  nextEntityId?: number;
  wholesaleDiscount?: number;
  customerDepartures?:import("../empire/customerDepartures").CustomerDeparture[];
  crew?:import("../career/crew").Employee[];
  advanced?:import("../career/restaurant").RestaurantDepth;
  stockroom?:Stockroom;
  stockDemandFactor?:number;
  cashProtection?:import('../empire/cashProtection').CashProtection;
  lastWeekItemSales?: Record<string,number>;
  lastPayrollAttemptDay?:number;
  servicePlan?: RestaurantServicePlan;
  bookings?: BistroBooking[];
  restaurantType?: RestaurantType;
  restaurantLevel?: number;
  legacyRecipeIds?: string[];
  performance?: {bestServiceRate:number;profitableStreak:number;lastWeek:number};
  money: number;
  week: number;
  time: number;
  serviceClock?: number;
  phase: 'planning' | 'service' | 'closing';
  /** Seconds spent clearing up after the last guest left. */
  closingFor?: number;
  activeMenu: string[];
  testingUnlocked?: boolean;
  identityVersion?: number;
  tableLayoutVersion?: number;
  restaurantIdentity?: 'diner'|'cafe'|'bistro'|'italian'|'fastfood'|'indian'|'japanese';
  priorityTableId: string | null;
  pendingPayroll: { amount: number; dueWeek: number }[];
  manager: { enabled: boolean; target: number; budget: number; reserve: number; spent: number; auto?: boolean };
  tables: Table[];
  customers: Customer[];
  orders: Order[];
  recipes: Recipe[];
  inventory: Record<string, number>;
  inventoryBatches: Record<string, StockBatch[]>; // NEW: FIFO Batch Tracking
  unlockedApps: string[];
  staff: {
    waiters: number;
    chefs: number;
    cleaners: number;
    hasManager: boolean;
  };
  waiterEntities: WaiterEntity[];
  chefEntities: ChefEntity[];
  cleanerEntities: CleanerEntity[];
  upgrades: {
    mealPrice: number;
    cookingSpeed: number;
    spawnRate: number;
  };
  stats: {
    customersServed: number;
    customersLost: number;
    totalEarned: number;
    totalTips: number;
    onlineEarned: number;
    onlineFees: number;
    appCosts: number;
    totalExpenses: number;
    inventoryCosts: number;
    recipeCosts: number;
    managerCosts: number;
    salaryCosts: number;
    upgradeCosts: number;
    itemsSold: Record<string, number>;
    itemRevenues: Record<string, number>;
    vipBonus: number;
    spoilageCosts: number;
    rentCosts?: number;
    maintenanceCosts?:number;
  };
  restaurantLayout: number;
  wallColor: string | null;
  frameColor: string | null;
  isRestaurantOpen: boolean;
  gameSpeed: number;
  floatingEvents: FloatingEvent[];
  weekSummary: WeekSummary | null;
  weekStats: {
    revenue: number;
    tips: number;
    served: number;
    lost: number;
    itemsSold: Record<string, number>;
    foodCost: number;
    wages: number;
    spoilage?:number;
    fees: number;
  };
}

const INITIAL_BATCHES: Record<string, { qty: number; costPerUnit: number }[]> = {};
Object.entries(STARTING_INVENTORY).forEach(([ing, qty]) => {
  INITIAL_BATCHES[ing] = [{ qty, costPerUnit: INGREDIENTS[ing].cost }];
});

export const INITIAL_STATE: GameState = {
  nextEntityId: 1,
  money: STARTING_MONEY,
  week: 1,
  time: 0,
  phase: 'planning',
  activeMenu: ['coffee_black', 'fries', 'juice_fruit'],
  priorityTableId: null,
  pendingPayroll: [],
  manager: { enabled: true, target: 30, budget: 150, reserve: 150, spent: 0 },
  tables: [
    { id: 't1', customerId: null, x: TABLE_POSITIONS[0].x, y: TABLE_POSITIONS[0].y, isDirty: false },
    { id: 't2', customerId: null, x: TABLE_POSITIONS[1].x, y: TABLE_POSITIONS[1].y, isDirty: false },
  ],
  customers: [],
  orders: [],
  recipes: RECIPES,
  inventory: STARTING_INVENTORY,
  inventoryBatches: INITIAL_BATCHES, // Pre-loads the FIFO queues!
  unlockedApps: [],
  staff: { waiters: 0, chefs: 1, cleaners: 0, hasManager: false },
  waiterEntities: [],
  chefEntities: [{ id: 'chef_starter', state: 'idle', stamina: 100 }],
  cleanerEntities: [],
  upgrades: { mealPrice: 0, cookingSpeed: 1, spawnRate: 1 },
  stats: {
    customersServed: 0, customersLost: 0, totalEarned: 0, totalTips: 0,
    onlineEarned: 0, onlineFees: 0, appCosts: 0,
    totalExpenses: 0, inventoryCosts: 0, recipeCosts: 0, managerCosts: 0,
    salaryCosts: 0, upgradeCosts: 0, itemsSold: {}, itemRevenues: {}, vipBonus: 0, spoilageCosts: 0
  },
  restaurantLayout: 0, wallColor: null, frameColor: null, isRestaurantOpen: false,
  gameSpeed: 1,
  floatingEvents: [],
  weekSummary: null,
  weekStats: {
    revenue: 0,
    tips: 0,
    served: 0,
    lost: 0,
    itemsSold: {}, foodCost: 0, wages: 0, fees: 0
  }
};

// 🧠 CORE FIFO ENGINE
// Deducts items from the oldest batches first and returns the EXACT cost consumed!
export function consumeFIFO(batches: StockBatch[], amount: number) {
  let costConsumed = 0;
  let remaining = amount;
  let newBatches = [...(batches || [])].map(b => ({...b}));

  while (remaining > 0 && newBatches.length > 0) {
    let oldestBatch = newBatches[0];
    if (oldestBatch.qty <= remaining) {
      costConsumed += oldestBatch.qty * oldestBatch.costPerUnit;
      remaining -= oldestBatch.qty;
      newBatches.shift(); // Batch is fully used, remove it!
    } else {
      costConsumed += remaining * oldestBatch.costPerUnit;
      oldestBatch.qty -= remaining; // Partial batch used
      remaining = 0;
    }
  }
  return { remainingBatches: newBatches, costConsumed };
}

type UsedStock = { id: string; qty: number; cost: number };

/** A VIP pays this share of the menu price on top of the bill, not a second full price. */
const VIP_PREMIUM = 0.45;
function vipItemBonus(price: number, isVIP: boolean) {
  return isVIP ? Math.round(price * VIP_PREMIUM * 100) / 100 : 0;
}

function allocateEntityId(state: GameState): number {
  const id = state.nextEntityId ?? 1;
  state.nextEntityId = id + 1;
  return id;
}

function drawIngredients(inventory: Record<string, number>, batches: Record<string, StockBatch[]>, ingredients: Record<string, number>): { cost: number; stock: UsedStock[] } | null {
  for (const [id, qty] of Object.entries(ingredients)) {
    if ((inventory[id] || 0) < qty) return null;
  }
  const stock: UsedStock[] = [];
  let cost = 0;
  for (const [id, qty] of Object.entries(ingredients)) {
    inventory[id] -= qty;
    const res = consumeFIFO(batches[id] || [], qty);
    batches[id] = res.remainingBatches;
    stock.push({ id, qty, cost: res.costConsumed });
    cost += res.costConsumed;
  }
  return { cost, stock };
}

function refundUnserved(state: GameState, tickets: Order[]) {
  let refundedCost = 0;
  let wastedCost = 0;
  for (const order of tickets) {
    const canRefundRaw = order.state === 'pending' || (order.state === 'cooking' && order.progress < 20);
    for (const line of order.stock ?? []) {
      if (line.qty <= 0) continue;
      if (canRefundRaw) {
        state.inventory[line.id] = (state.inventory[line.id] ?? 0) + line.qty;
        state.inventoryBatches[line.id] = [...(state.inventoryBatches[line.id] ?? []), { qty: line.qty, costPerUnit: line.cost / line.qty }];
        refundedCost += line.cost;
      } else {
        wastedCost += line.cost;
      }
    }
  }
  if (state.weekStats) {
    if (refundedCost + wastedCost > 0) {
      state.weekStats.foodCost = Math.max(0, (state.weekStats.foodCost ?? 0) - refundedCost - wastedCost);
    }
    if (wastedCost > 0) {
      state.weekStats.spoilage = (state.weekStats.spoilage ?? 0) + wastedCost;
      state.stats.spoilageCosts = (state.stats.spoilageCosts ?? 0) + wastedCost;
      state.stats.totalExpenses = (state.stats.totalExpenses ?? 0) + wastedCost;
    }
  }
  return { refundedCost, wastedCost };
}

/** Delivery and pickup guests wait this long, in simulated seconds, before the ticket is cancelled. */
const ONLINE_PATIENCE = 90;

function kitchenCannotCook(state: GameState, order: Order, hour: number) {
  if (order.state === 'ready') return false;
  if (order.isOnFire || !state.chefEntities.length) return true;
  const recipe = state.recipes.find(r => r.id === order.recipeId) ?? state.recipes[0];
  if (!recipe) return true;
  const station = recipeStation(recipe);
  if (restaurantDepth(state).stations[station] < 20) return true;
  if (state.crew && !state.crew.some(e => e.role === 'chef' && available(e, hour) && (e.station === 'all' || e.station === station))) return true;
  return false;
}

export function advanceGame(prevState: GameState, delta: number, weather:WeatherDemand={visits:1,delivery:1}, calendarRate=1): GameState {
  if (prevState.phase === 'planning' || prevState.weekSummary || !Number.isFinite(delta) || delta <= 0 || !Number.isFinite(calendarRate) || calendarRate<=0) return prevState;
  // At 5×, one browser tick contains several service steps. Process each so walking,
  // taking orders and handing over dishes do not lose time at state transitions.
  let next = prevState;
  const wholeSteps = Math.floor((delta + 1e-9) / RESTAURANT_STEP_SECONDS);
  for (let i = 0; i < wholeSteps; i++) {
    next = advanceRestaurantStep(next, RESTAURANT_STEP_SECONDS, weather, calendarRate);
    if (next.phase === 'planning' || next.weekSummary) return next;
  }
  const remainder = delta - wholeSteps * RESTAURANT_STEP_SECONDS;
  return remainder > 1e-9 ? advanceRestaurantStep(next, remainder, weather, calendarRate) : next;
}

function advanceRestaurantStep(prevState: GameState, delta: number, weather:WeatherDemand, calendarRate:number): GameState {
  if (prevState.phase === 'planning' || prevState.weekSummary || delta <= 0) return prevState;
  let newState:GameState = {
    ...prevState,
    serviceClock:(prevState.serviceClock??((prevState.week-1)+prevState.time/100)*SHIFT_SECONDS)+delta,
    tables: [...prevState.tables], customers: [...prevState.customers], orders: [...prevState.orders],
    stats: { ...prevState.stats, itemsSold: { ...(prevState.stats.itemsSold || {}) }, itemRevenues: { ...(prevState.stats.itemRevenues || {}) } },
    inventory: { ...prevState.inventory },
    inventoryBatches: { ...prevState.inventoryBatches },
    weekStats: { ...prevState.weekStats, itemsSold: { ...(prevState.weekStats?.itemsSold || {}) } },
    floatingEvents: [...(prevState.floatingEvents || [])]
  };

  const crewHour=(8+newState.time*7*24/100)%24;
  if(newState.crew)newState.crew=advanceCrew(newState.crew,delta,crewHour,{chef:newState.orders.length?'Cooking orders':'Ready',waiter:newState.customers.length?'Serving guests':'Ready',cleaner:newState.tables.some(t=>t.isDirty)?'Cleaning tables':'Ready',manager:'Checking purchasing targets'});
  const crewSkill=(role:string,index:number)=>1+((newState.crew?.find(e=>e.id===`${role}-${index}`)?.skill??1)-1)*.1;
  const crewReady=(role:string,index:number)=>!newState.crew||!!newState.crew.find(e=>e.id===`${role}-${index}`&&available(e,crewHour));
  let { tables, customers, orders, staff, upgrades, stats, recipes, unlockedApps } = newState;
  let newFloatingEvents: FloatingEvent[] = [];

  let waiterEntities = (prevState.waiterEntities || []).map(w => ({ ...w, stamina: w.stamina ?? 100 }));
  let chefEntities = (prevState.chefEntities || []).map(c => ({ ...c, stamina: c.stamina ?? 100 }));
  let cleanerEntities = (prevState.cleanerEntities || []).map(c => ({ ...c, stamina: c.stamina ?? 100 }));

  newState.manager = { ...prevState.manager };
  const calendarDelta=newState.phase==='service'?Math.min(delta*calendarRate,Math.max(0,(100-newState.time)/100*SHIFT_SECONDS)):0;
  newState = advanceRestaurantDepth(newState,delta,calendarDelta);
  if (newState.phase === 'service') {
    const seconds = calendarDelta;
    newState.weekStats.wages += (weeklyWages(staff)+crewPremium(newState.crew)) * seconds / SHIFT_SECONDS;
    newState.time = Math.min(100, newState.time + calendarDelta * 100 / SHIFT_SECONDS);
    if (newState.time >= 100 - 1e-9) { newState.time = 100; newState.phase = 'closing'; newState.isRestaurantOpen = false; }
  }
  newState = advanceRestaurantStockroom(newState);
  newState = payDueWages(newState);
  newState = advanceBistroBookings({...newState,tables,customers,orders});
  tables=newState.tables;customers=newState.customers;

  // --- SPAWN DINE-IN CUSTOMERS ---
  const reserved=reservedTableIds(newState);
  const emptyTables = tables.filter((t) => t.customerId === null && !t.isDirty&&!reserved.includes(t.id)&&(!t.floor||roofOpen(newState)));
  if (newState.isRestaurantOpen && emptyTables.length > 0&&tables.filter(t=>t.customerId).length<walkInCapacity(newState)) {
    const rush = newState.restaurantType?restaurantRush(newState):(newState.time >= 40 && newState.time < 70 ? 2 : 1);
    const reputationDemand=1+Math.max(0,(newState.restaurantLevel??1)-1)*.15;
    // Cafés seat ones and twos, now and then three, so they need more separate visits to fill the same room.
    const footfall = newState.restaurantType==='cafe'?3:1;
    const spawnChance = (0.1 + upgrades.spawnRate * 0.02) * footfall * reputationDemand * rush * menuDemand(newState) * roofDemand(newState) * weather.visits * delta;
    if (Math.random() < spawnChance || (newState.week === 1 && newState.time >= 2 && customers.length === 0 && newState.stats.customersServed + newState.stats.customersLost === 0)) {
      const table = emptyTables[Math.floor(Math.random() * emptyTables.length)];
      const partySize = newState.restaurantType==='cafe'?[1,1,2,2,3][Math.floor(Math.random()*5)]:newState.restaurantType==='diner'?2+Math.floor(Math.random()*3):Math.floor(Math.random() * 4) + 1;
      const walkTime = customerTravelTime(table,partySize,tables);
      const isVIP = Math.random() < 0.10;
      const cid = allocateEntityId(newState);

      const newCustomer: Customer = {
        id: `c_${cid}`, state: 'entering',
        patience: (isVIP ? 72 : 100)*(restaurantDepth(newState).terrace&&restaurantDepth(newState).terraceOperational!==false?1.2:1), maxPatience: (isVIP ? 72 : 100)*(restaurantDepth(newState).terrace&&restaurantDepth(newState).terraceOperational!==false?1.2:1),
        tableId: table.id, actionTimer: walkTime, currentBill: 0, isVIP, vipBonus: 0,
        partySize,
        tipModifier: 1
      };
      customers.push(newCustomer);
      tables = tables.map((t) => (t.id === table.id ? { ...t, customerId: newCustomer.id } : t));
      if (isVIP) {
        sounds.playVIPChime();
        newFloatingEvents.push({
          id: `vip_${allocateEntityId(newState)}`,
          x: mapPos(table.x),
          z: mapPos(table.y),
          text: 'VIP Guest Arrived ⭐',
          subtext: '+45% Bonus · Prioritize Table',
          type: 'vip',
          createdAt: Date.now()
        });
      } else {
        sounds.playDoorChime();
      }
    }
  }

  // --- SPAWN ONLINE ORDERS ---
  const pickupEnabled=!!newState.restaurantType&&restaurantLevel(newState)>=2&&servicePlan(newState).pickup;
  const channels=[...unlockedApps,...(pickupEnabled&&customers.filter(c=>isPickup(c.tableId)).length<3?['pickup']:[])];
  if (newState.isRestaurantOpen && channels.length > 0) {
    const appToRoll = channels[Math.floor(Math.random() * channels.length)];
    const appData = appToRoll==='pickup'?{spawnMultiplier:restaurantRush(newState),fee:0}:ONLINE_APPS[appToRoll as keyof typeof ONLINE_APPS];
    if (Math.random() < (0.03 * appData.spawnMultiplier) * menuDemand(newState) * weather.delivery * delta) {
      const vcSeq = allocateEntityId(newState);
      const pseudoTableId = `online_${appToRoll}_${vcSeq}`;
      const vcId = `vc_${vcSeq}`;
      const unlockedRecipes = activeRecipes(newState);

      if (unlockedRecipes.length > 0) {
         let itemsToOrder = 1 + (Math.random() > 0.4 ? 1 : 0) + (Math.random() > 0.8 ? 1 : 0);
         let bill = 0, orderedCount = 0;

         for (let j = 0; j < itemsToOrder; j++) {
            const availableRecipes = unlockedRecipes.filter(r => Object.entries(r.ingredients).every(([ing, qty]) => (newState.inventory[ing] || 0) >= qty));
            if (availableRecipes.length > 0) {
              const randomRecipe = chooseServiceRecipe(newState,availableRecipes);
              const drawn = drawIngredients(newState.inventory, newState.inventoryBatches, randomRecipe.ingredients);
              if (!drawn) continue;
              newState.weekStats.foodCost += drawn.cost;

              const finalPrice = randomRecipe.price;
              orders.push({
                id: `o_${allocateEntityId(newState)}`, customerId: vcId, tableId: pseudoTableId,
                recipeId: randomRecipe.id, state: 'pending', progress: 0, isOnFire: false, price: finalPrice, stock: drawn.stock
              });
              bill += finalPrice;
              orderedCount++;
            }
         }
         if (orderedCount > 0) customers.push({ id: vcId, state: 'waiting_food', patience: ONLINE_PATIENCE, maxPatience: ONLINE_PATIENCE, tableId: pseudoTableId, actionTimer: 0, currentBill: bill, isVIP: false, vipBonus: 0, partySize: 1,...(appToRoll==='pickup'?{pickupElapsed:0,pickupSlot:[0,1,2].find(slot=>!customers.some(c=>isPickup(c.tableId)&&c.pickupSlot===slot))??0}:{}) });
      }
    }
  }

  let earnedThisTick = 0, feesThisTick = 0, lostThisTick = 0, servedThisTick = 0, tipsThisTick = 0, vipBonusThisTick = 0;

  // --- CUSTOMER LOGIC & EATING ---
  customers = customers.map((c) => {
    let newC = { ...c };
    if(isPickup(newC.tableId))newC.pickupElapsed=(newC.pickupElapsed??0)+delta;
    if (newC.state === 'entering') {
      newC.actionTimer -= delta;
      if (newC.actionTimer <= 0) newC.state = 'waiting_order';
    } else if (newC.state === 'leaving') {
      newC.actionTimer -= delta;
    } else if (newC.state === 'waiting_food' && newC.tableId.startsWith('online_')) {
      if (newC.patience > ONLINE_PATIENCE) newC.patience = ONLINE_PATIENCE;
      newC.patience -= delta;
      if (newC.patience <= 1e-9) {
        newC.state = 'leaving';
        newC.actionTimer = 0;
        lostThisTick += 1;
        newState.customerDepartures=addDeparture(newState.customerDepartures,{week:newState.week,subject:isPickup(c.tableId)?"Pickup order":"Delivery order",reason:isPickup(c.tableId)?"Pickup customer left while waiting for food":"Delivery cancelled after waiting too long for the kitchen",count:1});
        refundUnserved(newState, orders.filter(o => o.customerId === newC.id));
        orders = orders.filter(o => o.customerId !== newC.id);
      }
    } else if ((newC.state === 'waiting_order' || newC.state === 'waiting_food') && !newC.tableId.startsWith('online_')) {
      newC.patience -= (newC.state === 'waiting_food' ? 2 : 3) * delta;
      if (newC.patience <= 1e-9) {
        newC.state = 'leaving';
        const table = tables.find(t => t.id === newC.tableId);
        newC.actionTimer = table ? customerTravelTime(table,newC.partySize||1,tables) : 1;
        lostThisTick += (newC.partySize || 1);
        newState.customerDepartures=addDeparture(newState.customerDepartures,{week:newState.week,subject:"Dining party",reason:c.state==="waiting_order"?"Left before their order was taken":"Left while waiting for food",count:newC.partySize||1});
        const { wastedCost } = refundUnserved(newState, orders.filter(o => o.customerId === newC.id));
        if (wastedCost > 0 && table) {
          newFloatingEvents.push({
            id: `waste_${allocateEntityId(newState)}`,
            x: mapPos(table.x),
            z: mapPos(table.y),
            text: `Walkout Waste -$${wastedCost.toFixed(0)}`,
            color: '#ef4444',
            type: 'info',
            createdAt: Date.now()
          });
        }
        orders = orders.filter(o => o.customerId !== newC.id);
      }
    } else if (newC.state === 'eating' && !newC.tableId.startsWith('online_')) {
      newC.patience -= (newState.restaurantType?serviceProfile(newState).eating:15) * delta;
      if (newC.patience <= 1e-9) {
        newC.state = 'leaving';
        const table = tables.find(t => t.id === newC.tableId);
        newC.actionTimer = table ? customerTravelTime(table,newC.partySize||1,tables) : 1;
        tables = tables.map(t => t.id === newC.tableId ? { ...t, isDirty: true } : t);

        const mealEarnings = newC.currentBill || 0;
        const vipEarnings = newC.vipBonus || 0;

        const tipMod = newC.tipModifier !== undefined ? newC.tipModifier : 1;
        let tip = 0;
        if (tipMod > 0) {
          if (Math.random() < (0.5 * tipMod)) {
            tip = Math.floor((mealEarnings + vipEarnings) * (0.1 + Math.random() * 0.2) * tipMod);
          }
        }

        tipsThisTick += tip; vipBonusThisTick += vipEarnings; earnedThisTick += mealEarnings + vipEarnings + tip;
        servedThisTick += (newC.partySize || 1);

        if (table) {
          newFloatingEvents.push({
            id: `ev_${allocateEntityId(newState)}`,
            x: mapPos(table.x),
            z: mapPos(table.y),
            text: `+${mealEarnings + vipEarnings}`,
            subtext: tip > 0 ? `+Tip ${tip} 💖` : (newC.isVIP ? 'VIP ⭐' : undefined),
            color: '#22c55e',
            createdAt: Date.now()
          });
        }
      }
    } else if (newC.state === 'eating' && newC.tableId.startsWith('online_')) {
      newC.actionTimer -= delta;
      if (newC.actionTimer <= 0) {
         newC.state = 'leaving'; newC.actionTimer = isPickup(newC.tableId)?(45+(newC.pickupSlot??0)*2.3)/4:0;
         const appName = newC.tableId.split('_')[1];
         const feePercent = appName==='pickup'?0:(ONLINE_APPS[appName as keyof typeof ONLINE_APPS] || ONLINE_APPS.bitedash).fee;
         const gross = newC.currentBill || 0;
         const fee = gross * feePercent;
         earnedThisTick += gross; feesThisTick += fee;
         servedThisTick += 1;
         if(appName!=='pickup'){
           newState.stats.onlineEarned = (newState.stats.onlineEarned || 0) + gross;
           newState.stats.onlineFees = (newState.stats.onlineFees || 0) + fee;
         }

         orders.filter(o => o.tableId === newC.tableId).forEach(o => {
            newState.stats.itemsSold[o.recipeId] = (newState.stats.itemsSold[o.recipeId] || 0) + 1;
           newState.weekStats.itemsSold[o.recipeId] = (newState.weekStats.itemsSold[o.recipeId] || 0) + 1;
            newState.stats.itemRevenues[o.recipeId] = (newState.stats.itemRevenues[o.recipeId] || 0) + o.price;
         });
      }
    }
    return newC;
  });

  const actuallyLeaving = customers.filter((c) => c.state === 'leaving' && c.actionTimer <= 0);
  customers = customers.filter((c) => !(c.state === 'leaving' && c.actionTimer <= 0));
  actuallyLeaving.forEach((c) => {
    tables = tables.map((t) => (t.id === c.tableId ? { ...t, customerId: null } : t));
    orders = orders.filter((o) => o.customerId !== c.id);
  });

  // --- AUTO-DISPATCH ONLINE ORDERS ---
  const readyOnlineTables = [...new Set(orders.filter(o => o.state === 'ready' && o.tableId.startsWith('online_')).map(o => o.tableId))];
  for (const tId of readyOnlineTables) {
     if (orders.filter(o => o.tableId === tId).every(o => o.state === 'ready')) {
        const customerIndex = customers.findIndex(c => c.tableId === tId);
        if (customerIndex !== -1 && customers[customerIndex].state === 'waiting_food') {
           const c=customers[customerIndex];
           customers[customerIndex] = { ...c, state: 'eating', actionTimer: isPickup(tId)?Math.max(2.5,(45+(c.pickupSlot??0)*2.3)/4-(c.pickupElapsed??0)+1):2.5 };
        }
     }
  }

  // --- WAITER AUTOMATION & STAMINA ---
  // Release stale reservations before dispatching anyone, regardless of array order.
  // A break, shift change or a manually served guest must not block a colleague.
  const releaseWaiter = (w:WaiterEntity) => {
    if(w.state!=='on_break')w.state='idle';
    w.targetTableId=null;w.targetCustomerId=null;w.targetOrderId=null;w.actionTimer=0;
    w.walkRoute=undefined;w.walkDestination=undefined;w.walkStep=undefined;
  };
  const claimedTables=new Set<string>();
  for(let i=0;i<waiterEntities.length;i++){
    const w=waiterEntities[i];
    const taking=w.state==='walking_to_order'||w.state==='taking_order';
    const serving=w.state==='walking_to_counter_with_order'||w.state==='walking_to_serve';
    const guest=customers.find(c=>c.tableId===w.targetTableId&&c.state===(taking?'waiting_order':'waiting_food')&&(!w.targetCustomerId||c.id===w.targetCustomerId));
    const tickets=orders.filter(o=>o.tableId===w.targetTableId);
    const valid=(taking||serving)&&crewReady('waiter',i)&&guest&&tables.some(t=>t.id===w.targetTableId&&t.floor===w.floor)&&
      (taking||tickets.length>0&&tickets.every(o=>o.state==='ready'))&&!claimedTables.has(w.targetTableId!);
    if(valid){w.targetCustomerId=guest.id;claimedTables.add(w.targetTableId!);}
    else if((w.state==='walking_to_table'||w.state==='cleaning')&&crewReady('waiter',i)&&!claimedTables.has(w.targetTableId!)&&tables.some(t=>t.id===w.targetTableId&&t.floor===w.floor&&t.isDirty))claimedTables.add(w.targetTableId!);
    else if(taking||serving||w.targetTableId||w.targetCustomerId||w.targetOrderId)releaseWaiter(w);
  }
  for (let i = 0; i < waiterEntities.length; i++) {
    let w = waiterEntities[i];
    if (w.state === 'on_break') {
      w.stamina = Math.min(100, w.stamina + 20 * delta);
      if (w.stamina >= 100) w.state = 'idle';
      continue;
    }
    if(!crewReady('waiter',i)){releaseWaiter(w);w.stamina=Math.min(100,w.stamina+delta*3);continue;}

    const WAITER_SPEED = 5 * crewSkill('waiter',i) * (w.stamina <= 20 ? 0.4 : 1);
    let moving = false;

    if (w.state === 'idle' || w.state === 'walking_to_counter_empty') {
      const tablesWithReadyOrders = [...new Set(orders.filter(o => o.state === 'ready' && !o.tableId.startsWith('online_')).map(o => o.tableId))];
      let tableToServe = null;
      const mine=(tableId:string)=>tables.some(t=>t.id===tableId&&t.floor===w.floor);
      for (const tId of tablesWithReadyOrders) {
        if (mine(tId)&&customers.some(c=>c.tableId===tId&&c.state==='waiting_food')&&orders.filter(o => o.tableId === tId).every(o => o.state === 'ready') && !claimedTables.has(tId)) {
          tableToServe = tId; break;
        }
      }
      if (tableToServe) { w.state = 'walking_to_counter_with_order'; w.targetTableId = tableToServe; }
      else {
        const waitingCustomer = customers.find(c => c.state === 'waiting_order' && mine(c.tableId) && !claimedTables.has(c.tableId));
        if (waitingCustomer) { w.state = 'walking_to_order'; w.targetTableId = waitingCustomer.tableId; }
      }
      if(w.targetTableId){
        w.targetCustomerId=customers.find(c=>c.tableId===w.targetTableId&&c.state===(w.state==='walking_to_order'?'waiting_order':'waiting_food'))!.id;
        claimedTables.add(w.targetTableId);
      }else{
        // A small team shares the work: a free waiter clears what is left over once every cleaner on duty here has a table to do.
        const cleanersFree=cleanerEntities.filter((c,n)=>c.floor===w.floor&&c.state!=='on_break'&&!c.targetTableId&&crewReady('cleaner',n)).length;
        const dirty=tables.filter(t=>t.isDirty&&t.floor===w.floor&&!claimedTables.has(t.id)&&!cleanerEntities.some(c=>c.targetTableId===t.id))[cleanersFree];
        if(dirty){w.state='walking_to_table';w.targetTableId=dirty.id;claimedTables.add(dirty.id);}
        else w.state='walking_to_counter_empty';
      }
    }

    if (w.state === 'walking_to_table' || w.state === 'cleaning') {
      const table = tables.find(t => t.id === w.targetTableId)!;
      const {x,z} = servicePoint(table);
      if (w.state === 'walking_to_table') {
        if (Math.hypot(x - w.x, z - w.y) < 0.5) { w.state = 'cleaning'; w.actionTimer = 3; }
        else { walkStaff(w,{x,z},tables,WAITER_SPEED*delta); moving = true; }
      } else {
        w.actionTimer = (w.actionTimer || 0) - delta*crewSkill('waiter',i);
        if (w.actionTimer <= 0) {
          tables = tables.map(t => t.id === w.targetTableId ? { ...t, isDirty: false } : t);
          w.state = 'walking_to_counter_empty'; w.targetTableId = null;
        }
      }
    }

    if (w.state === 'walking_to_order' || w.state === 'walking_to_serve') {
      if (w.state === 'walking_to_order') {
        const stillWaiting = customers.some(c => c.tableId === w.targetTableId && c.state === 'waiting_order');
        if (!stillWaiting) { w.state = 'idle'; w.targetTableId = null; continue; }
      }

      const table = tables.find(t => t.id === w.targetTableId);
      if (!table) { w.state = 'idle'; w.targetTableId = null; }
      else {
        const {x:targetTableX,z:targetTableY}=servicePoint(table);
        const dist = Math.sqrt(Math.pow(targetTableX - w.x, 2) + Math.pow(targetTableY - w.y, 2));
        if (dist < 0.45) {
          if (w.state === 'walking_to_order') { w.state = 'taking_order'; w.actionTimer = 2; }
          else {
            orders.filter(o => o.tableId === w.targetTableId && o.state === 'ready').forEach(targetOrder => {
              customers = customers.map(cust => {
                if (cust.id === targetOrder.customerId) {
                  let tipMod = 1;
                  if (cust.patience < -30) tipMod = 0;
                  else if (cust.patience <= 0) tipMod = 0.5;
                  return { ...cust, state: 'eating', patience: cust.maxPatience, tipModifier: tipMod*freshnessModifier(newState,orders.filter(o=>o.tableId===w.targetTableId)),
                    servedRecipeIds: [...(cust.servedRecipeIds ?? []), targetOrder.recipeId] };
                }
                return cust;
              });
              newState.stats.itemsSold[targetOrder.recipeId] = (newState.stats.itemsSold[targetOrder.recipeId] || 0) + 1;
          newState.weekStats.itemsSold[targetOrder.recipeId] = (newState.weekStats.itemsSold[targetOrder.recipeId] || 0) + 1;
              newState.stats.itemRevenues[targetOrder.recipeId] = (newState.stats.itemRevenues[targetOrder.recipeId] || 0) + targetOrder.price;
            });
            orders = orders.filter(ord => ord.tableId !== w.targetTableId);
            w.state = 'walking_to_counter_empty'; w.targetTableId = null;
          }
        } else {
          walkStaff(w,{x:targetTableX,z:targetTableY},tables,WAITER_SPEED*delta);
          moving = true;
        }
      }
    }

    if (w.state === 'taking_order') {
      w.actionTimer = (w.actionTimer || 0) - delta*crewSkill('waiter',i);
      if (w.actionTimer <= 0) {
        const tableCustomers = customers.filter(c => c.tableId === w.targetTableId && c.state === 'waiting_order');

        if (tableCustomers.length === 0) {
          w.state = 'idle'; w.targetTableId = null; continue;
        }

        tableCustomers.forEach(targetCustomer => {
          const unlockedRecipes = activeRecipes(newState);

          let itemsToOrder = targetCustomer.partySize || 1;
          for (let p = 0; p < (targetCustomer.partySize || 1); p++) {
            if (Math.random() > 0.5) itemsToOrder++;
          }

          let bill = 0, bonus = 0, orderedCount = 0;

          for (let j = 0; j < itemsToOrder; j++) {
            const availableRecipes = unlockedRecipes.filter(r => Object.entries(r.ingredients).every(([ing, qty]) => (newState.inventory[ing] || 0) >= qty));
            if (availableRecipes.length > 0) {
              const randomRecipe = chooseServiceRecipe(newState,availableRecipes);
              const drawn = drawIngredients(newState.inventory, newState.inventoryBatches, randomRecipe.ingredients);
              if (!drawn) continue;
              newState.weekStats.foodCost += drawn.cost;

              const basePrice = randomRecipe.price;
              const itemBonus = vipItemBonus(basePrice, targetCustomer.isVIP);
              orders.push({ id: `o_${allocateEntityId(newState)}`, customerId: targetCustomer.id, tableId: targetCustomer.tableId, recipeId: randomRecipe.id, state: 'pending', progress: 0, isOnFire: false, price: basePrice, stock: drawn.stock });
              bill += basePrice; bonus += itemBonus; orderedCount++;
            }
          }
          if (orderedCount > 0) {
            customers = customers.map(cust => cust.id === targetCustomer.id ? {
              ...cust, state: 'waiting_food', patience: cust.maxPatience * 1.5, currentBill: bill, vipBonus: bonus
            } : cust);
          } else {
            customers = customers.map(cust => cust.id === targetCustomer.id ? { ...cust, state: 'leaving', actionTimer: 5 } : cust);
            lostThisTick += (targetCustomer.partySize || 1);
            newState.customerDepartures=addDeparture(newState.customerDepartures,{week:newState.week,subject:"Dining party",reason:"No active dish could be prepared with the available ingredients",count:targetCustomer.partySize||1});
          }
        });
        w.state = 'walking_to_counter_empty'; w.targetTableId = null;
      }
    }

    if (w.state === 'walking_to_counter_empty' || w.state === 'walking_to_counter_with_order') {
      const place=waiterEntities.slice(0,i).filter(o=>o.floor===w.floor).length,lift=roofStation('waiter',place);
      const counterStationX = w.floor?lift.x:-6 + (place * 2.2);
      const counterStationY = w.floor?lift.z:-8;
      const dist = Math.sqrt(Math.pow(counterStationX - w.x, 2) + Math.pow(counterStationY - w.y, 2));
      if (dist < 0.5) {
        if (w.state === 'walking_to_counter_empty') w.state = 'idle';
        else if (orders.some(o => o.tableId === w.targetTableId && o.state === 'ready')) w.state = 'walking_to_serve';
        else { w.state = 'idle'; w.targetTableId = null; }
      } else {
        walkStaff(w,{x:counterStationX,z:counterStationY},tables,WAITER_SPEED*delta);
        moving = true;
      }
    }
    w.stamina = moving ? Math.max(0, w.stamina - delta) : Math.min(100, w.stamina + delta * 3);
  }

  // --- CLEANERS AUTOMATION & STAMINA ---
  for (let i = 0; i < cleanerEntities.length; i++) {
    let c = cleanerEntities[i];
    if(c.state==='idle'&&!crewReady('cleaner',i))continue;
    if (c.state === 'on_break') {
        c.stamina = Math.min(100, c.stamina + 20 * delta);
        if (c.stamina >= 100) c.state = 'idle';
        continue;
    }
    const home=c.floor?roofStation('cleaner',cleanerEntities.slice(0,i).filter(o=>o.floor).length):{x:-18+i*1.1,z:-7};
    const CLEANER_SPEED = 5 * crewSkill('cleaner',i) * (c.stamina <= 20 ? 0.8 : 1); // Tired is a little slower, never a crawl: a busy room leaves no time to recover.
    let moving = false;

    if (c.state === 'idle') {
        const distance = (t: Table) => { const p = servicePoint(t); return Math.hypot(p.x - c.x, p.z - c.y); };
        const dirtyTable = tables.filter(t => t.isDirty && t.floor===c.floor && !claimedTables.has(t.id) && !cleanerEntities.some(oc => oc.targetTableId === t.id)).sort((a, b) => distance(a) - distance(b))[0];
        if (dirtyTable) { c.targetTableId = dirtyTable.id; c.state = 'walking_to_table'; }
        else {
            const tx = home.x, ty = home.z;
            if (Math.abs(c.x - tx) > 0.1 || Math.abs(c.y - ty) > 0.1) c.state = 'walking_to_counter';
        }
    }

    if (c.state === 'walking_to_table') {
        const table = tables.find(t => t.id === c.targetTableId);
        if (!table || !table.isDirty) { c.state = 'idle'; c.targetTableId = null; }
        else {
            const {x:targetX,z:targetY} = servicePoint(table);
            const dist = Math.sqrt(Math.pow(targetX - c.x, 2) + Math.pow(targetY - c.y, 2));
            if (dist < 0.5) { c.state = 'cleaning'; c.actionTimer = 2; }
            else { walkStaff(c,{x:targetX,z:targetY},tables,CLEANER_SPEED*delta); moving = true; }
        }
    }

    if (c.state === 'cleaning') {
        c.actionTimer = (c.actionTimer || 0) - delta*crewSkill('cleaner',i);
        c.stamina = Math.max(0, c.stamina - 2 * delta);
        if (c.actionTimer <= 0) {
            tables = tables.map(t => t.id === c.targetTableId ? { ...t, isDirty: false } : t);
            c.state = 'idle'; c.targetTableId = null;
        }
    }

    if (c.state === 'walking_to_counter') {
        const tx = home.x, ty = home.z;
        const dist = Math.sqrt(Math.pow(tx - c.x, 2) + Math.pow(ty - c.y, 2));
        if (dist < 0.5) { c.x = tx; c.y = ty; c.state = 'idle'; }
        else { walkStaff(c,{x:tx,z:ty},tables,CLEANER_SPEED*delta); moving = true; }
    }
    if (moving) c.stamina = Math.max(0, c.stamina - delta);
    else if (c.state === 'idle') c.stamina = Math.min(100, c.stamina + delta * 3);
  }
  separateAgents([...waiterEntities, ...cleanerEntities], tables);

  // --- CHEFS COOKING & STAMINA ---
  if(newState.restaurantType==='cafe'&&servicePlan(newState).coffeeFirst)orders.sort((a,b)=>Number(isCoffee(b.recipeId))-Number(isCoffee(a.recipeId)));
  if (newState.priorityTableId) orders.sort((a, b) => Number(b.tableId === newState.priorityTableId) - Number(a.tableId === newState.priorityTableId));
  const chefBudgets:{station:string;power:number}[]=[];
  let activelyCooking = orders.some(o => o.state === 'cooking' || o.state === 'pending');

  for (let i = 0; i < chefEntities.length; i++) {
    let chef = chefEntities[i];
    if(!crewReady('chef',i))continue;
    if (chef.state === 'on_break') {
        chef.stamina = Math.min(100, chef.stamina + 20 * delta);
        if (chef.stamina >= 100) chef.state = 'idle';
    } else {
        const power = chef.stamina <= 20 ? 0.4 : 1;
        const member=newState.crew?.find(e=>e.id===`chef-${i}`);
        chefBudgets.push({station:member?.station??'all',power:power*(1+((member?.skill??1)-1)*.1) * upgrades.cookingSpeed * preparationBoost(newState) * delta * COOKING_WORK_PER_SECOND});
        if (activelyCooking) chef.stamina = Math.max(0, chef.stamina - 0.4 * delta);
      else chef.stamina = Math.min(100, chef.stamina + 4 * delta);
    }
  }

  if (chefBudgets.some(c=>c.power>0)&&!restaurantDepth(newState).catering.some(c=>c.status==='preparing')) {
    orders = orders.map(o => (o.state === 'pending' ? { ...o, state: 'cooking' as const } : o)).map(o => {
      if (o.state === 'cooking') {
        if (o.isOnFire) return o;

        const recipe = recipes.find(r => r.id === o.recipeId) || recipes[0];
        const station=recipeStation(recipe),condition=restaurantDepth(newState).stations[station];
        const skilled=newState.crew?.filter(e=>e.role==='chef'&&available(e,crewHour)&&(e.station==='all'||e.station===station));
        if(condition<20||(newState.crew&&!skilled?.length))return o;
        const eligible=chefBudgets.filter(c=>c.station==='all'||c.station===station);
        const availableChefPower=eligible.reduce((n,c)=>n+c.power,0);
        const preparation=preparationTime(newState,recipe,orders)/Math.max(.35,condition/100);
        const progressToAdd = Math.min(100 - o.progress, availableChefPower / preparation);
        let spent=progressToAdd*preparation;for(const c of eligible){const use=Math.min(c.power,spent);c.power-=use;spent-=use;}
        const newProgress = o.progress + progressToAdd;
        const orderState: 'ready' | 'cooking' = newProgress >= 100 ? 'ready' : 'cooking';
        return { ...o, progress: newProgress, state: orderState,readyAt:orderState==='ready'?newState.time:o.readyAt };
      }
      return o;
    });
  }

  newState = applyManagerPurchases(newState);

  // A ticket the kitchen cannot finish must not hold the restaurant in closing, or the whole neighborhood waits with it.
  if (newState.phase === 'closing') {
    const stuck = new Set(orders.filter(o => o.tableId.startsWith('online_') && kitchenCannotCook({...newState, chefEntities}, o, crewHour)).map(o => o.customerId));
    if (stuck.size) {
      for (const id of stuck) {
        const guest = customers.find(c => c.id === id && c.state === 'waiting_food');
        if (guest) {lostThisTick += guest.partySize || 1;newState.customerDepartures=addDeparture(newState.customerDepartures,{week:newState.week,subject:isPickup(guest.tableId)?"Pickup order":"Delivery order",reason:isPickup(guest.tableId)?"Kitchen could not complete this pickup before closing":"Kitchen could not complete this delivery before closing",count:guest.partySize||1});}
      }
      refundUnserved(newState, orders.filter(o => stuck.has(o.customerId)));
      customers = customers.filter(c => !stuck.has(c.id) || c.state !== 'waiting_food');
      orders = orders.filter(o => !stuck.has(o.customerId));
      const cancelledAt = Date.now();
      newFloatingEvents.push({ id: `online_cancel_${allocateEntityId(newState)}`, x: 0, z: 0, text: 'Delivery cancelled', subtext: 'The kitchen could not finish it', type: 'info', createdAt: cancelledAt });
    }
  }

  newState.tables = tables; newState.customers = customers; newState.orders = orders;
  newState.waiterEntities = waiterEntities; newState.chefEntities = chefEntities; newState.cleanerEntities = cleanerEntities;

  newState.money += earnedThisTick; newState.money -= feesThisTick;
  newState.stats.customersServed += servedThisTick; newState.stats.customersLost += lostThisTick;
  newState.stats.totalEarned += earnedThisTick; newState.stats.totalTips += tipsThisTick;
  newState.stats.vipBonus += vipBonusThisTick; newState.stats.totalExpenses += feesThisTick;

  if (newState.weekStats) {
    newState.weekStats.revenue = (newState.weekStats.revenue || 0) + earnedThisTick;
    newState.weekStats.tips = (newState.weekStats.tips || 0) + tipsThisTick;
    newState.weekStats.served = (newState.weekStats.served || 0) + servedThisTick;
    newState.weekStats.lost = (newState.weekStats.lost || 0) + lostThisTick;
    newState.weekStats.fees += feesThisTick;
  }

  if (earnedThisTick > 0) {
    sounds.playCashRegister();
  }

  const nowTime = Date.now();
  newState.floatingEvents = [
    ...(newState.floatingEvents || []).filter(e => nowTime - e.createdAt < 3000),
    ...newFloatingEvents
  ];

  if (!orders.some(o => o.tableId === newState.priorityTableId)) newState.priorityTableId = null;
  if (newState.phase === 'closing' && customers.length === 0 && orders.length === 0) {
    // The last guests have gone: the cleaner still clears their tables and walks back before the lights go out.
    const finishing = cleanerEntities.some((c, i) => c.state !== 'on_break' && (c.state !== 'idle' || (crewReady('cleaner', i) && tables.some(t => t.isDirty && t.floor === c.floor))));
    newState.closingFor = (prevState.closingFor ?? 0) + delta;
    if (!finishing || newState.closingFor > 20) return finishShift({ ...newState, closingFor: 0 });
  }
  return newState;
}

export function takeCustomerOrder(prev: GameState, customerId: string): GameState {
  const customer = prev.customers.find(c => c.id === customerId);
  if (!customer || customer.state !== 'waiting_order') return prev;
  const unlockedRecipes = activeRecipes(prev);
  if (unlockedRecipes.length === 0) return prev;

  let itemsToOrder = customer.partySize || 1;
  for (let p = 0; p < (customer.partySize || 1); p++) {
    if (Math.random() > 0.5) itemsToOrder++;
  }

  let bill = 0;
  let foodCost = 0;
  let bonus = 0;
  const newOrders: Order[] = [];
  const tempInv = { ...prev.inventory };
  const tempBatches = { ...prev.inventoryBatches };

  let nextEntityId = prev.nextEntityId ?? 1;
  for (let j = 0; j < itemsToOrder; j++) {
    const availableRecipes = unlockedRecipes.filter(r => Object.entries(r.ingredients).every(([ing, qty]) => (tempInv[ing] || 0) >= qty));
    if (availableRecipes.length > 0) {
      const randomRecipe = chooseServiceRecipe(prev,availableRecipes);
      const drawn = drawIngredients(tempInv, tempBatches, randomRecipe.ingredients);
      if (!drawn) continue;
      foodCost += drawn.cost;

      const basePrice = randomRecipe.price;
      const itemBonus = vipItemBonus(basePrice, customer.isVIP);
      newOrders.push({ id: `o_${nextEntityId++}`, customerId: customer.id, tableId: customer.tableId, recipeId: randomRecipe.id, state: 'pending', progress: 0, isOnFire: false, price: basePrice, stock: drawn.stock });
      bill += basePrice;
      bonus += itemBonus;
    }
  }

  if (newOrders.length === 0) {
     return {
       ...prev,
       nextEntityId,
       customers: prev.customers.map(c => c.id === customerId ? { ...c, state: 'leaving', actionTimer: 5 } : c),
       customerDepartures:addDeparture(prev.customerDepartures,{week:prev.week,subject:"Dining party",reason:"No active dish could be prepared with the available ingredients",count:customer.partySize}),
       stats: { ...prev.stats, customersLost: prev.stats.customersLost + customer.partySize },
       weekStats: { ...prev.weekStats, lost: prev.weekStats.lost + customer.partySize }
     };
  }

  return {
    ...prev,
    nextEntityId,
    inventory: tempInv,
    inventoryBatches: tempBatches,
    weekStats: { ...prev.weekStats, foodCost: prev.weekStats.foodCost + foodCost },
    customers: prev.customers.map(c => c.id === customerId ? { ...c, state: 'waiting_food', patience: c.maxPatience * 1.5, currentBill: bill, vipBonus: bonus } : c),
    orders: [...prev.orders, ...newOrders]
  };
}

export type GameOptions={saveKey?:string;startingState?:GameState;startingEmpire?:EmpireState;persist?:boolean;menuLimit?:number};

function tabId() {
  const key = 'bite-tycoon-tab';
  try {
    const existing = sessionStorage.getItem(key);
    if (existing) return existing;
    const created = globalThis.crypto?.randomUUID?.() ?? `tab-${Date.now()}-${Math.random().toString(16).slice(2)}`;
    sessionStorage.setItem(key, created);
    return created;
  } catch {
    return 'local-tab';
  }
}

function loadPersistedEmpire(saveKey: string, fresh: () => EmpireState) {
  if (typeof localStorage === 'undefined') return { empire: fresh(), writeKey: saveKey, kept: false };
  let primary: string | null = null;
  let play: string | null = null;
  try {
    primary = localStorage.getItem(saveKey);
    play = localStorage.getItem(`${saveKey}-play`);
  } catch {
    return { empire: fresh(), writeKey: saveKey, kept: false };
  }
  const decision = decideSave(primary, play, parseEmpireSave);
  if (!decision.keepPrimary) return { empire: decision.value ?? fresh(), writeKey: saveKey, kept: false };
  try {
    const backupKey = `${saveKey}-unreadable`;
    if (primary && localStorage.getItem(backupKey) === null) localStorage.setItem(backupKey, primary);
  } catch { /* the original key stays untouched either way */ }
  return { empire: decision.value ?? fresh(), writeKey: `${saveKey}-play`, kept: true };
}

export function useGameLoop(enabled=true,options:GameOptions={}) {
  const saveKey=options.saveKey??SAVE_KEY;
  const boot = useRef<{ empire: EmpireState; writeKey: string; kept: boolean } | null>(null);
  if (boot.current === null) {
    const fresh = () => options.startingEmpire ? structuredClone(options.startingEmpire) : createEmpire(structuredClone(options.startingState ?? INITIAL_STATE));
    boot.current = options.persist === false ? { empire: fresh(), writeKey: saveKey, kept: false } : loadPersistedEmpire(saveKey, fresh);
  }
  const revisionRef=useRef<string|null|undefined>(undefined);
  if(revisionRef.current===undefined){try{revisionRef.current=options.persist===false?null:saveRevision(localStorage,saveKey);}catch{revisionRef.current=null;}}
  const writeKeyRef = useRef(boot.current.writeKey);
  const tabRef = useRef(tabId());
  const leaderRef = useRef(false);
  const [saveKept] = useState(boot.current.kept);
  const [watching, setWatching] = useState(false);
  const [empire, setEmpire] = useState<EmpireState>(boot.current.empire);
  useEffect(()=>setEmpire(prev=>({...prev,restaurants:Object.fromEntries(Object.entries(prev.restaurants).map(([id,r])=>[id,normalizeTableLayout(r)]))})),[]);
  const [saveError,setSaveError]=useState(false);
  const selected=empire.restaurants[empire.activeRestaurantId]??{...INITIAL_STATE,money:empire.district.businesses[empire.activeRestaurantId]?.cash??empire.district.market?.ownerCash??0,week:empire.district.week,time:empire.clock?.time??0,phase:empire.clock?.phase??'planning',gameSpeed:empire.speed};
  const state={...selected,cashProtection:empire.district.businesses[empire.activeRestaurantId]?protectedObligations(propertyById(empire.activeRestaurantId)!,empire.district.businesses[empire.activeRestaurantId],empire.district,empire.restaurants[empire.activeRestaurantId]):undefined};
  const setState=(update:(r:GameState)=>GameState)=>setEmpire(prev=>updateRestaurant(prev,empire.activeRestaurantId,update));
  const lastTickRef = useRef<number>(Date.now());
  const stateRef = useRef(empire);
  const lastSavedRef = useRef(JSON.stringify(empire));
  const lockKey = `${saveKey}-leader`;

  useEffect(() => {
    stateRef.current = empire;
  }, [empire]);

  const releaseLeader = useCallback(() => {
    try {
      if (readLeaderLock(localStorage.getItem(lockKey))?.id === tabRef.current) localStorage.removeItem(lockKey);
    } catch { /* a locked browser can still play this tab */ }
  }, [lockKey]);

  const claimLeader = useCallback((now: number) => {
    try {
      localStorage.setItem(lockKey, JSON.stringify({ id: tabRef.current, at: now }));
      return readLeaderLock(localStorage.getItem(lockKey))?.id === tabRef.current;
    } catch {
      return true;
    }
  }, [lockKey]);

  useEffect(()=>{
    // Review sessions must neither read, write nor subscribe to the player's save.
    if(options.persist===false)return;
    const save=()=>{
      if (!leaderRef.current) return;
      try{if(!canWriteSave(localStorage,saveKey,revisionRef.current??null))return;}catch{return;}
      const value=JSON.stringify(stateRef.current);
      if(value===lastSavedRef.current)return;
      try{localStorage.setItem(writeKeyRef.current,value);lastSavedRef.current=value;setSaveError(false);}catch{setSaveError(true);}
    };
    const sync=(event:StorageEvent)=>{
      if(event.key===saveKey+'-revision'&&event.newValue!==revisionRef.current){window.location.reload();return;}
      if(event.key!==writeKeyRef.current||!event.newValue||event.newValue===lastSavedRef.current||leaderRef.current)return;
      const saved=parseEmpireSave(event.newValue);if(!saved)return;
      lastSavedRef.current=event.newValue;stateRef.current=saved;setEmpire(saved);
    };
    const onPageHide=()=>{
      save();
      releaseLeader();
      leaderRef.current=false;
      setWatching(false);
    };
    const onVisibility=()=>{
      lastTickRef.current=Date.now();
      if(document.hidden)onPageHide();
    };
    const timer=setInterval(save,2000);
    window.addEventListener('pagehide',onPageHide);
    window.addEventListener('storage',sync);
    document.addEventListener('visibilitychange',onVisibility);
    return()=>{clearInterval(timer);save();releaseLeader();leaderRef.current=false;window.removeEventListener('pagehide',onPageHide);window.removeEventListener('storage',sync);document.removeEventListener('visibilitychange',onVisibility);};
  },[saveKey,options.persist,releaseLeader]);

  const gameTick = useCallback(() => {
    const now = Date.now();
    const currentSpeed = stateRef.current.speed;
    if (!enabled || currentSpeed === 0) {
      lastTickRef.current = now;
      return; // Paused!
    }
    const hidden = typeof document !== 'undefined' && document.hidden;
    if (options.persist !== false && typeof localStorage !== 'undefined') {
      try{if(!canWriteSave(localStorage,saveKey,revisionRef.current??null)){leaderRef.current=false;lastTickRef.current=now;if(!localStorage.getItem(saveKey+'-resetting'))window.location.reload();return;}}catch{/* Keep playing when storage is unavailable. */}
      let lock = null as ReturnType<typeof readLeaderLock>;
      try { lock = readLeaderLock(localStorage.getItem(lockKey)); } catch { lock = null; }
      const action = leaderAction(lock, tabRef.current, now, hidden);
      if (action === 'yield') {
        releaseLeader();
        leaderRef.current = false;
        setWatching(!hidden);
        lastTickRef.current = now;
        return;
      }
      setWatching(false);
      const became = !leaderRef.current;
      if (action === 'claim' && !claimLeader(now)) {
        leaderRef.current = false;
        setWatching(true);
        lastTickRef.current = now;
        return;
      }
      leaderRef.current = true;
      if (became) {
        try {
          const raw = localStorage.getItem(writeKeyRef.current);
          if (raw && raw !== lastSavedRef.current) {
            const saved = parseEmpireSave(raw);
            if (saved) { lastSavedRef.current = raw; stateRef.current = saved; setEmpire(saved); }
          }
        } catch { /* keep the game already in memory */ }
        lastTickRef.current = now;
        return;
      }
    } else if (hidden) {
      lastTickRef.current = now;
      return;
    }
    const delta = Math.min((now - lastTickRef.current) / 1000, 0.5) * currentSpeed;
    lastTickRef.current = now;

    setEmpire(prev => advanceEmpire(prev, delta, advanceGame));
  }, [enabled, options.persist, lockKey, claimLeader, releaseLeader]);

  useEffect(() => {
    const intervalId = setInterval(gameTick, 100);
    return () => clearInterval(intervalId);
  }, [gameTick]);

  const takeOrder = (customerId: string) => setState(prev => takeCustomerOrder(prev, customerId));

  const serveFood = (orderId: string) => {
    setState(prev => serveReadyTable(prev, orderId));
  };

  const cookOrder = (orderId: string) => {
     sounds.playCooking();
     setState(prev => {
      const order = prev.orders.find(o => o.id === orderId);
      if (!order || order.state === 'ready' || restaurantDepth(prev).catering.some(c=>c.status==='preparing')) return prev;
      const recipe = prev.recipes.find(r => r.id === order.recipeId) || prev.recipes[0];
      if (restaurantDepth(prev).stations[recipeStation(recipe)]<20) return prev;
      const newProgress = Math.min(100, order.progress + (prev.upgrades.cookingSpeed * preparationBoost(prev) * 15) / recipe.cookingTime);
      if (newProgress >= 100) {
        sounds.playOrderReady();
      }
      return { ...prev, orders: prev.orders.map(o => o.id === orderId ? { ...o, state: newProgress >= 100 ? 'ready' : 'cooking', progress: newProgress,readyAt:newProgress>=100?prev.time:o.readyAt } : o) };
    });
  };

  const buyUpgrade = (type: 'table' | 'waiter' | 'chef' | 'cleaner',rearrange=false) => {
    sounds.playUpgrade();
    setState(prev => {
      if (type !== 'table') return hireStaff(prev, type);
      return buyDiningTable(prev,rearrange);
    });
  };

  const buyLevelUpgrade = (type: 'mealPrice' | 'cookingSpeed' | 'spawnRate', currentLevel: number) => {
     sounds.playUpgrade();
     setState(prev => {
      if (type === 'mealPrice') return prev;
      const actualLevel = Math.round((prev.upgrades[type] - 1) / 0.5);
      let cost = UPGRADE_COSTS[type](actualLevel);
      if (prev.money >= cost) {
        return {
          ...prev, money: prev.money - cost,
          stats: { ...prev.stats, upgradeCosts: prev.stats.upgradeCosts + cost, totalExpenses: prev.stats.totalExpenses + cost },
          upgrades: { ...prev.upgrades, [type]: prev.upgrades[type] + 0.5 }
        };
      }
      return prev;
     });
  };

  const sendOnBreak = (entityId: string, type: 'waiter' | 'chef' | 'cleaner') => {
      setState(prev => {
          if (type === 'waiter') return { ...prev, waiterEntities: prev.waiterEntities.map(e => e.id === entityId ? { ...e, state: 'on_break',targetTableId:null,targetCustomerId:null,targetOrderId:null,actionTimer:0,walkRoute:undefined,walkDestination:undefined,walkStep:undefined } : e) };
          if (type === 'chef') return { ...prev, chefEntities: prev.chefEntities.map(e => e.id === entityId ? { ...e, state: 'on_break' } : e) };
          if (type === 'cleaner') return { ...prev, cleanerEntities: prev.cleanerEntities.map(e => e.id === entityId ? { ...e, state: 'on_break' } : e) };
          return prev;
      });
  };

  const hireManager = () => {
    sounds.playUpgrade();
    setState(prev => hireStaff(prev, 'manager'));
  };

  const setRestaurantLayout = (layoutIndex: number) => setState(prev => ({ ...prev, restaurantLayout: layoutIndex }));
  const setWallColor = (color: string | null) => setState(prev => ({ ...prev, wallColor: color }));
  const setFrameColor = (color: string | null) => setState(prev => ({ ...prev, frameColor: color }));
  const toggleRestaurantState = () => {
    sounds.playClick();
    setEmpire(prev=>(prev.restaurants[prev.activeRestaurantId]?.phase??prev.clock?.phase)==='planning'
      ? startEmpireWeek(prev)
      : updateRestaurant(prev,prev.activeRestaurantId,startOrPauseArrivals));
  };

  const cleanTable = (tableId: string) => {
    sounds.playCleanSparkle();
    setState(prev => {
      const table = prev.tables.find(t => t.id === tableId);
      const newFloating = [...(prev.floatingEvents || [])];
      const seq = prev.nextEntityId ?? 1;
      if (table) {
        newFloating.push({
          id: `clean_${seq}`,
          x: mapPos(table.x),
          z: mapPos(table.y),
          text: '✨ Sparkle Clean!',
          color: '#38bdf8',
          createdAt: Date.now()
        });
      }
      return {
        ...prev,
        nextEntityId: table ? seq + 1 : seq,
        floatingEvents: newFloating,
        tables: prev.tables.map(t => t.id === tableId ? { ...t, isDirty: false } : t)
      };
    });
  };

  const extinguishFire = (orderId: string) => {
    sounds.playExtinguish();
    setState(prev => ({ ...prev, orders: prev.orders.map(o => o.id === orderId ? { ...o, isOnFire: false } : o) }));
  };

  const unlockRecipe = (recipeId: string) => {
    sounds.playUpgrade();
    setState(prev => {
      const recipe = prev.recipes.find(r => r.id === recipeId);
      if (!recipe || recipe.unlocked || prev.money < recipe.unlockCost || (recipe.requiredLevel??1)>restaurantLevel(prev)) return prev;
      return { ...prev, money: prev.money - recipe.unlockCost, stats: { ...prev.stats, recipeCosts: prev.stats.recipeCosts + recipe.unlockCost, totalExpenses: prev.stats.totalExpenses + recipe.unlockCost }, recipes: prev.recipes.map(r => r.id === recipeId ? { ...r, unlocked: true } : r) };
    });
  };

  const buyIngredient = (ingredientId: string, amount: number, discount: number = 0) => {
    sounds.playClick();
    setState(prev => {
      if(prev.stockroom)return orderRestaurantStock(prev,ingredientId,amount);
      const ingredient = INGREDIENTS[ingredientId];
      if (!ingredient) return prev;

      const totalDiscount = Math.min(0.45, discount + (prev.wholesaleDiscount ?? 0));
      const actualCost = Math.round((ingredient.cost * amount) * (1 - totalDiscount) * 100) / 100;
      const unitCost = actualCost / amount; // Exact price per unit for this specific batch

      if (prev.money >= actualCost) {
        const oldQty = prev.inventory[ingredientId] || 0;
        const newQty = oldQty + amount;

        // Push the new exact-cost batch to the back of the queue!
        const updatedBatches = [...(prev.inventoryBatches[ingredientId] || []), { qty: amount, costPerUnit: unitCost }];

        return {
          ...prev,
          money: prev.money - actualCost,
          stats: {
            ...prev.stats,
            inventoryCosts: prev.stats.inventoryCosts + actualCost,
            totalExpenses: prev.stats.totalExpenses + actualCost
          },
          inventory: {
            ...prev.inventory,
            [ingredientId]: newQty
          },
          inventoryBatches: {
            ...prev.inventoryBatches,
            [ingredientId]: updatedBatches
          }
        };
      }
      return prev;
    });
  };

  const unlockApp = (appId: string) => {
    sounds.playUpgrade();
    setState(prev => {
       if ((!prev.testingUnlocked && prev.stats.customersServed < 24) || prev.unlockedApps.includes(appId)) return prev;
       const app = ONLINE_APPS[appId as keyof typeof ONLINE_APPS];
       if (app && prev.money >= app.cost) {
          return { ...prev, money: prev.money - app.cost, unlockedApps: [...prev.unlockedApps, appId], stats: { ...prev.stats, appCosts: (prev.stats.appCosts || 0) + app.cost, totalExpenses: prev.stats.totalExpenses + app.cost } };
       }
       return prev;
    });
  };

  const changeRecipePrice = (recipeId: string, newPrice: number) => {
    setState(prev => ({
      ...prev,
      recipes: prev.recipes.map(r =>
        r.id === recipeId ? { ...r, price: Math.max(Math.max(1, Math.round(r.basePrice * 0.7)), Math.min(r.basePrice * 3, Number.isFinite(newPrice) ? newPrice : r.price)) } : r
      )
    }));
  };

  const payResearchCost = (cost: number) => {
    setState(prev => ({
      ...prev,
      money: prev.money - cost,
      stats: {
        ...prev.stats,
        recipeCosts: prev.stats.recipeCosts + cost,
        totalExpenses: prev.stats.totalExpenses + cost
      }
    }));
  };

  const addCustomRecipe = (recipe: Recipe) => {
    setState(prev => ({
      ...prev,
      recipes: [...prev.recipes, recipe].sort((a, b) => (a as any).basePrice - (b as any).basePrice)
    }));
  };

  const setGameSpeed = (speed: number) => {
    sounds.playClick();
    setEmpire(prev => setEmpireSpeed(prev,speed));
  };

  const dismissWeekSummary = () => {
    sounds.playClick();
    setState(prev => ({ ...prev, weekSummary: null }));
  };

  const toggleActiveRecipe = (id: string) => setState(prev => toggleMenuRecipe(prev, id, options.menuLimit??restaurantMenuLimit(prev)));
  const updateManager = (changes: Partial<GameState['manager']>) => setState(prev => changeManagerSettings(prev, changes));
  const prioritizeTable = (id: string) => setState(prev => prev.orders.some(o => o.tableId === id) ? { ...prev, priorityTableId: prev.priorityTableId === id ? null : id } : prev);

  const removeFloatingEvent = (id: string) => {
    setState(prev => ({ ...prev, floatingEvents: (prev.floatingEvents || []).filter(e => e.id !== id) }));
  };

  return {
    state,
    empire,
    district:districtView(empire),
    saveError,
    saveKept,
    watching,
    actions: {
      buildTerrace:()=>{sounds.playUpgrade();setState(buildTerrace);},
      buyRoofTable:()=>{sounds.playUpgrade();setState(buyRoofTable);},
      hireRoofStaff:(role:RoofRole)=>{sounds.playUpgrade();setState(r=>hireRoofStaff(r,role));},
      moveRoofStaff:(role:RoofRole,up:boolean)=>{sounds.playClick();setState(r=>moveRoofStaff(r,role,up));},
      updateEmpire:(update:(e:EmpireState)=>EmpireState)=>setEmpire(update),
      changeServicePlan:(changes:Partial<RestaurantServicePlan>)=>setState(prev=>changeServicePlan(prev,changes)),
      bookBistroTable:(id:string)=>setState(prev=>bookBistroTable(prev,id)),
      cancelBistroBooking:(id:string)=>setState(prev=>cancelBistroBooking(prev,id)),
      chooseRestaurantType:(type:RestaurantType)=>setState(prev=>chooseRestaurantType(prev,type)),
      upgradeRestaurant:()=>setState(upgradeRestaurant),
      updateDistrict:(update:(s:ExpansionState)=>ExpansionState)=>setEmpire(prev=>applyDistrictUpdate(prev,update,INITIAL_STATE)),
      enterRestaurant:(id:string)=>setEmpire(prev=>prev.restaurants[id]?{...prev,activeRestaurantId:id}:prev),
      startEmpireWeek:()=>setEmpire(startEmpireWeek),
      unlockTestDistrict:()=>setEmpire(prev=>unlockTestDistrict(prev,INITIAL_STATE)),
      toggleActiveRecipe,
      updateManager,
      setTableLayout:(tables:Table[])=>setState(prev=>applyTableLayout(prev,tables)),
      prioritizeTable,
      takeOrder,
      serveFood,
      cookOrder,
      buyUpgrade,
      buyLevelUpgrade,
      hireManager,
      unlockRecipe,
      buyIngredient,
      orderStock:(id:string,qty:number,mode:DeliveryMode)=>setState(prev=>orderRestaurantStock(prev,id,qty,mode)),
      setStockRule:(id:string,rule:ReorderRule|null)=>setState(prev=>setRestaurantReorder(prev,id,rule)),
      setRestaurantLayout,
      setWallColor,
      setFrameColor,
      toggleRestaurantState,
      unlockApp,
      cleanTable,
      extinguishFire,
      sendOnBreak,
      changeRecipePrice,
      payResearchCost,
      addCustomRecipe,
      setGameSpeed,
      dismissWeekSummary,
      removeFloatingEvent
    }
  };
}
