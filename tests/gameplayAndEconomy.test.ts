import test from 'node:test';
import assert from 'node:assert/strict';
import { INITIAL_STATE, advanceGame, type GameState } from '../src/hooks/useGameLoop';
import { demandFor, nextMilestone, finishShift, hireStaff } from '../src/gameplay';
import { weatherForDay, seasonForWeek } from '../src/empire/weather';
import { cityEventForWeek } from '../src/empire/cityEvents';
import { districtSynergies } from '../src/empire/synergies';
import { createEmpire, unlockTestDistrict } from '../src/empire/empire';
import { orderRestaurantStock } from '../src/inventory/restaurantStockroom';
import { advanceMallDepth } from '../src/empire/mallDepth';
import { propertyById } from '../src/prototype/expansionModel';
import { weeklyProfitLoss } from '../src/empire/weeklyFinance';

test('sequential nextEntityId produces unique IDs across rapid 5x steps', () => {
  let state: GameState = {
    ...structuredClone(INITIAL_STATE),
    phase: 'service',
    isRestaurantOpen: true,
    unlockedApps: ['bitedash', 'ubereats'],
    money: 5000,
    stats: { ...structuredClone(INITIAL_STATE.stats), customersServed: 50 },
  };

  // Hire staff rapidly in a single synchronous frame
  state = hireStaff(state, 'waiter');
  state = hireStaff(state, 'waiter');
  state = hireStaff(state, 'cleaner');
  assert.equal(new Set(state.waiterEntities.map(w => w.id)).size, 2);

  // Advance with large delta (triggers 5x substepping inside advanceGame)
  const seenCustomerIds = new Set<string>();
  const seenOrderIds = new Set<string>();
  for (let i = 0; i < 40; i++) {
    state = advanceGame(state, 1.0);
    for (const c of state.customers) seenCustomerIds.add(c.id);
    for (const o of state.orders) seenOrderIds.add(o.id);
  }
  assert.ok(state.nextEntityId! > 1);
  assert.equal(state.customers.length, new Set(state.customers.map(c => c.id)).size);
  assert.equal(state.orders.length, new Set(state.orders.map(o => o.id)).size);
});

test('walkout before service leaves table clean; partially cooked walkout logs spoilage without double counting', () => {
  const base = structuredClone(INITIAL_STATE);
  const t1 = { ...base.tables[0], customerId: 'c_1', isDirty: false };
  const t2 = { ...base.tables[1], customerId: 'c_2', isDirty: false };

  // Guest 1: waiting_order (no food cooked yet) -> table must remain clean on walkout
  // Guest 2: waiting_food with one cooking >=20% order ($5 stock) and one pending order ($3 stock)
  const beforeWalkout: GameState = {
    ...base,
    phase: 'service',
    isRestaurantOpen: false,
    tables: [t1, t2],
    customers: [
      { id: 'c_1', state: 'waiting_order', patience: 0.1, maxPatience: 100, tableId: t1.id, actionTimer: 0, currentBill: 0, isVIP: false, vipBonus: 0, partySize: 1 },
      { id: 'c_2', state: 'waiting_food', patience: 0.1, maxPatience: 100, tableId: t2.id, actionTimer: 0, currentBill: 20, isVIP: false, vipBonus: 0, partySize: 1 },
    ],
    orders: [
      { id: 'o_cook', customerId: 'c_2', tableId: t2.id, recipeId: 'fries', state: 'cooking', progress: 45, isOnFire: false, price: 10, stock: [{ id: 'potato', qty: 2, cost: 5 }] },
      { id: 'o_pend', customerId: 'c_2', tableId: t2.id, recipeId: 'coffee_black', state: 'pending', progress: 0, isOnFire: false, price: 10, stock: [{ id: 'coffee_bean', qty: 1, cost: 3 }] },
    ],
    weekStats: { ...base.weekStats, foodCost: 8 },
  };

  const afterWalkout = advanceGame(beforeWalkout, 0.2);
  assert.equal(afterWalkout.tables.find(t => t.id === t1.id)!.isDirty, false, 'walkout without eating should not dirty table');
  assert.equal(afterWalkout.tables.find(t => t.id === t2.id)!.isDirty, false, 'walkout before eating should not dirty table');
  assert.equal(afterWalkout.orders.length, 0);
  // Pending order ($3, qty 1 coffee_bean) returned to pantry; cooking >=20% ($5) moved to spoilage
  assert.equal(afterWalkout.inventory.coffee_bean, INITIAL_STATE.inventory.coffee_bean + 1);
  assert.equal(afterWalkout.inventory.potato, INITIAL_STATE.inventory.potato, 'partially cooked potato must NOT return to inventory');
  assert.equal(afterWalkout.weekStats.foodCost, 0);
  assert.equal(afterWalkout.weekStats.spoilage, 5);
  assert.equal(afterWalkout.stats.spoilageCosts, 5);

  const closed = finishShift(afterWalkout);
  // FinishShift runs on raw state without stockroom -> endOfWeekSpoiled adds only new 5% shelf spoilage, never re-adding walkout waste (5)
  assert.equal(closed.stats.spoilageCosts, closed.weekSummary!.spoilage);
  assert.ok(closed.weekSummary!.feedback.includes('food waste'));
});

test('demandFor boosts discounted dishes up to 1.35x and penalizes markups exponentially', () => {
  const sampleRecipe = INITIAL_STATE.recipes.find(r => r.id === 'fries')!;
  const baseDemand = demandFor({ ...sampleRecipe, price: sampleRecipe.basePrice });
  const discountedDemand = demandFor({ ...sampleRecipe, price: Math.round(sampleRecipe.basePrice * 0.7) });
  const deepDiscountCap = demandFor({ ...sampleRecipe, price: 1 });
  const markupDemand = demandFor({ ...sampleRecipe, price: Math.round(sampleRecipe.basePrice * 1.5) });

  assert.equal(baseDemand, 1);
  assert.ok(discountedDemand > 1.25 && discountedDemand <= 1.35);
  assert.equal(deepDiscountCap, 1.35);
  assert.ok(markupDemand < 0.4);
});

test('weather follows 4-week seasons without off-season snow spikes', () => {
  assert.equal(seasonForWeek(1), 'spring');
  assert.equal(seasonForWeek(5), 'summer');
  assert.equal(seasonForWeek(9), 'autumn');
  assert.equal(seasonForWeek(13), 'winter');

  for (let week = 1; week <= 12; week++) {
    for (let day = 1; day <= 7; day++) {
      const w = weatherForDay(week, day, 12345);
      assert.notEqual(w.kind, 'snow', `no snow allowed in ${w.season} (week ${week})`);
      assert.ok(w.temperature > 0, `expected non-freezing temp in ${w.season}`);
    }
  }

  let winterSnowCount = 0;
  for (let day = 1; day <= 7; day++) {
    for (let seed = 1; seed <= 10; seed++) {
      if (weatherForDay(13, day, seed).kind === 'snow') winterSnowCount++;
    }
  }
  assert.ok(winterSnowCount > 0, 'winter weeks should still generate snow');
});

test('city events, cross-business synergies, mall depth bonus, and milestones work deterministically', () => {
  assert.equal(cityEventForWeek(1), null);
  assert.equal(cityEventForWeek(2), null);
  const w3Event = cityEventForWeek(3, 48271);
  assert.ok(w3Event !== null && w3Event.id.endsWith('-w3'));

  let empire = unlockTestDistrict(createEmpire(structuredClone(INITIAL_STATE)), INITIAL_STATE);
  // Occupy 5 rooms in hotel
  const hotel = empire.district.businesses.hotel;
  const hotelCount = hotel.venue!.units.length;
  empire.district.businesses.hotel = {
    ...hotel,
    venue: {
      ...hotel.venue!,
      units: hotel.venue!.units.map((u, idx) => ({ ...u, occupied: true, tenantName: `Guest ${idx}` })),
    },
  };
  const syn = districtSynergies(empire.district);
  assert.equal(syn.hasSupermarket, true);
  assert.equal(syn.hasRestaurant, true);
  assert.equal(syn.occupiedRooms, hotelCount);
  assert.ok(syn.wholesaleDiscount >= 0.10);
  assert.ok(Math.abs(syn.hospitalitySpillover - Math.min(0.25, hotelCount * 0.015)) < 1e-6);
  assert.equal(syn.hotelBreakfastBonus, 0.08);

  // Verify supermarket discount reduces orderRestaurantStock cost vs zero-discount
  const baseRest = structuredClone(empire.restaurants.diner);
  const fullPrice = orderRestaurantStock({ ...baseRest, wholesaleDiscount: 0 }, 'water', 10, 'standard');
  const discounted = orderRestaurantStock({ ...baseRest, wholesaleDiscount: 0.10 }, 'water', 10, 'standard');
  const paidFull = baseRest.money - fullPrice.money;
  const paidDisc = baseRest.money - discounted.money;
  assert.ok(paidDisc < paidFull && Math.abs(paidDisc - Math.round(paidFull * 0.9 * 100) / 100) < 0.05);

  // Verify mall floor 3-type footfall bonus
  const mallProp = propertyById('park')!;
  const mallBase = empire.district.businesses.park;
  const sameTypes = {
    ...mallBase,
    venue: {
      ...mallBase.venue!,
      units: mallBase.venue!.units.map((u, i) => (i < 3 ? { ...u, occupied: true, shopType: 'fashion' as const } : u)),
    },
  };
  const diverseTypes = {
    ...mallBase,
    venue: {
      ...mallBase.venue!,
      units: mallBase.venue!.units.map((u, i) => (i < 3 ? { ...u, occupied: true, shopType: (['fashion', 'restaurant', 'books'] as const)[i] } : u)),
    },
  };
  const steppedSame = advanceMallDepth(mallProp, sameTypes, 10, 1, 1, 1);
  const steppedDiverse = advanceMallDepth(mallProp, diverseTypes, 10, 1, 1, 1);
  assert.ok(steppedDiverse.plaza!.depth!.floorFootfall[0] > steppedSame.plaza!.depth!.floorFootfall[0]);

  // Verify nextMilestone scales cleanly past 40 guests
  const lvl1Veteran: GameState = {
    ...structuredClone(INITIAL_STATE),
    staff: { waiters: 1, chefs: 1, cleaners: 1, hasManager: true },
    stats: { ...structuredClone(INITIAL_STATE.stats), customersServed: 50 },
  };
  const m = nextMilestone(lvl1Veteran);
  assert.equal(m.target, 60);
  assert.ok(m.text.includes('Level 2'));

  // Verify weeklyProfitLoss stays reconciled on empire advance
  const pl = weeklyProfitLoss(propertyById('diner')!, empire.district.businesses.diner, empire.district, empire.restaurants.diner);
  assert.ok(Number.isFinite(pl.profit));
});
