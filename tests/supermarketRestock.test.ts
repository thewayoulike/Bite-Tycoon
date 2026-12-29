import test from 'node:test';
import assert from 'node:assert/strict';
import {INITIAL_STATE,advanceGame} from '../src/hooks/useGameLoop';
import {advanceEmpire,createEmpire,startEmpireWeek,unlockTestDistrict} from '../src/empire/empire';
import {autoStockBusiness,propertyById,type ExpansionState} from '../src/prototype/expansionModel';
import {AUTO_ORDER_RESERVE,autoOrders,ensureBusinessStockroom,setAutoOrders} from '../src/inventory/businessStockroom';
import {venueFinancials} from '../src/empire/venueFinance';
import {startStoreWeek} from '../src/empire/supermarket';
import {retailProductFloor} from '../src/empire/retail';

const p=propertyById('shop')!;
const district=()=>unlockTestDistrict(createEmpire(structuredClone(INITIAL_STATE)),INITIAL_STATE).district;
/** The store as a new owner has it, with every shelf sold out. */
function soldOut():ExpansionState{
 const s=district();let b=ensureBusinessStockroom(p,s.businesses.shop,s.week,s.day);
 b={...b,manager:undefined,retail:{...b.retail!,stock:Object.fromEntries(Object.keys(b.retail!.stock).map(id=>[id,0])),store:{...b.retail!.store!,shelf:{},autoOrder:undefined}}};
 return {...s,businesses:{...s.businesses,shop:b}};
}

test('a supermarket without a manager orders every sold-out grocery, once a day, and protects its cash',()=>{
 const before=soldOut();assert.ok(autoOrders(before.businesses.shop));
 const s=autoStockBusiness(before,'shop'),b=s.businesses.shop;
 const groceries=b.retail!.shelves.filter(id=>!retailProductFloor(id));
 for(const id of groceries)assert.ok(b.stockroom!.orders.some(o=>o.itemId===id),`${id} is on its way`);
 assert.equal(b.manager,undefined,'no manager appears');
 assert.ok(b.cash>=AUTO_ORDER_RESERVE);assert.ok(b.cash<before.businesses.shop.cash);
 assert.equal(autoStockBusiness(s,'shop').businesses.shop.stockroom!.orders.length,b.stockroom!.orders.length,'the same day orders nothing twice');
 const f=venueFinancials(p,b,s);assert.ok(Math.abs(f.assets-f.liabilities-f.equity)<.001);
});

test('automatic restock can be switched off and on, and never spends the cash buffer',()=>{
 const before=soldOut(),count=before.businesses.shop.stockroom!.orders.length;
 const off=setAutoOrders(before,'shop',false);
 assert.equal(off.businesses.shop.stockroom!.orders.length,count);assert.equal(autoStockBusiness(off,'shop').businesses.shop.stockroom!.orders.length,count);
 assert.ok(setAutoOrders(off,'shop',true).businesses.shop.stockroom!.orders.length>count);
 const poor={...before,businesses:{...before.businesses,shop:{...before.businesses.shop,cash:AUTO_ORDER_RESERVE}}};
 assert.equal(autoStockBusiness(poor,'shop').businesses.shop.cash,AUTO_ORDER_RESERVE);
});

test('a manager the owner paused stays paused',()=>{
 const s=soldOut(),shop={...s.businesses.shop,manager:{enabled:false,budget:5000,spent:0,reserve:0}};
 const paused={...s,businesses:{...s.businesses,shop}};
 assert.equal(autoOrders(shop),false);assert.equal(autoStockBusiness(paused,'shop').businesses.shop.stockroom!.orders.length,shop.stockroom!.orders.length);
});

test('a department limit that starves the shelves gives way once, and a later choice is kept',()=>{
 const s=soldOut(),base=s.businesses.shop,store={...base.retail!.store!,limitsChecked:undefined,budgets:{grocery:100,electronics:100}};
 const b=startStoreWeek({...base,manager:{enabled:true,auto:false,budget:10000,spent:0,reserve:0},retail:{...base.retail!,store}},s.week+1);
 assert.equal(b.manager!.auto,true);
 const chosen=startStoreWeek({...b,manager:{...b.manager!,auto:false}},s.week+2);
 assert.equal(chosen.manager!.auto,false);
});

test('an ordinary store with only its opening team earns money every week and keeps its shelves filled',()=>{
 let e=unlockTestDistrict(createEmpire(structuredClone(INITIAL_STATE)),INITIAL_STATE);assert.equal(e.district.businesses.shop.manager,undefined);
 for(let w=0;w<3;w++){
  const week=e.district.week;e=startEmpireWeek(e);
  for(let t=0;e.district.week===week&&t<2400;t++)e=advanceEmpire(e,.5,advanceGame);
  const r=e.district.closedWeek!.reports.find(r=>r.id==='shop')! as any,b=e.district.businesses.shop;
  assert.ok(r.profit>500,`week ${week} earned ${r.profit}`);
  const groceries=b.retail!.shelves.filter(id=>!retailProductFloor(id));
  assert.ok(groceries.filter(id=>!b.retail!.stock[id]).length<=groceries.length*.2,`week ${week} shelves`);
 }
});
