import test from 'node:test';
import assert from 'node:assert/strict';
import {INITIAL_STATE,advanceGame} from '../src/hooks/useGameLoop';
import {advanceEmpire,applyDistrictUpdate,businessFinance,createFastTrackEmpire,parseEmpireSave,startEmpireWeek,type EmpireState} from '../src/empire/empire';
import {newGame} from '../src/empire/newGame';
import {unlockSandboxFeatures} from '../src/empire/sandbox';
import {acquisitionQuote} from '../src/empire/propertyMarket';
import {businessStatement} from '../src/empire/statement';
import {setUpStore,storeSetup,storeSetupCost} from '../src/empire/supermarketSetup';
import {storeRules} from '../src/empire/supermarket';
import {storeShopperLimit} from '../src/empire/supermarketSimulation';
import {recommendedRetailBudget} from '../src/empire/retail';
import {consolidatedBalance} from '../src/career/consolidation';
import {managementMenu} from '../src/components/ManagementWindow';
import {acquire,lendCash,propertyById,setBusinessManager} from '../src/prototype/expansionModel';

const near=(a:number,b:number,note='')=>assert.ok(Math.abs(a-b)<.05,`${note} ${a} != ${b}`);
const statement=(e:EmpireState,id:string)=>{const b=e.district.businesses[id],r=e.restaurants[id];return businessStatement(propertyById(id,b)!,b,e.district,r&&{state:r,account:businessFinance(e,id)});};
const reconciled=(e:EmpireState)=>{for(const id of Object.keys(e.district.businesses)){const s=statement(e,id);near(s.difference,0,id+' balance');near(s.closingCash,s.cash,id+' cash flow');}near(consolidatedBalance(e).difference,0,'district');};
const playWeek=(e:EmpireState)=>{const week=e.district.week;e=startEmpireWeek(e);for(let i=0;i<500&&e.district.week===week;i++)e=advanceEmpire(e,1,advanceGame);return e;};

test('every building shows its market value as owned property, and all accounts reconcile while trading',()=>{
 let e=newGame('sandbox');
 for(const [id,b] of Object.entries(e.district.businesses)){
  const s=statement(e,id),quote=acquisitionQuote(propertyById(id,b)!,'purchase');
  assert.ok(s.owned);assert.equal(s.property[0].label,'Land');near(s.property[0].value,quote.land,id);
  // Opening stock was part of the price and is listed as stock, not as building.
  assert.ok(s.propertyValue>quote.cost*.95&&s.propertyValue<=quote.cost,`${id} ${s.propertyValue}`);
  near(s.profit,0,id+' profit');assert.equal(s.cash,250000);
 }
 e=applyDistrictUpdate(e,s=>lendCash(s,'diner','park',500),INITIAL_STATE);
 reconciled(e);e=playWeek(e);reconciled(e);
});

test('older sandbox saves gain the property value once, without touching cash or profit',()=>{
 const now=newGame('sandbox'),old=structuredClone(now);
 for(const [id,b] of Object.entries(old.district.businesses)){
  const quoted=b.acquisition!.cost;delete b.acquisition;const p=propertyById(id,b)!;
  if(old.restaurants[id]&&id!=='diner')old.testCapital![id]-=quoted-p.buy;
  if(b.books){const small=Math.max(0,p.buy-p.supplyCost),added=b.books.openingProperty-small;b.books.openingProperty=small;b.books.openingEquity-=added;old.testCapital![id]-=added;}
 }
 old.testCapital!.diner-=100000;
 const loaded=unlockSandboxFeatures(parseEmpireSave(JSON.stringify(old))!);
 for(const id of Object.keys(old.district.businesses)){assert.equal(statement(loaded,id).cash,statement(old,id).cash);near(statement(loaded,id).profit,0);assert.ok(statement(loaded,id).propertyValue>40000,id);}
 assert.equal(unlockSandboxFeatures(loaded),loaded);reconciled(loaded);
});

test('rented premises are never shown as owned property',()=>{
 const e=applyDistrictUpdate(createFastTrackEmpire(structuredClone(INITIAL_STATE)),s=>acquire(s,'diner','leased','','diner'),INITIAL_STATE),s=statement(e,'diner');
 assert.equal(s.owned,false);assert.ok(!s.property.some(l=>l.label==='Land'));assert.match(s.property[0].label,/^Lease/);reconciled(e);
});

test('every building has the same screens in the same order; extras only follow or slot in',()=>{
 const shared=['operations','prices','staff','inventory','upgrades','financials','loans'];
 for(const id of ['diner','cafe','shop','hotel','apartments','park']){
  const screens=managementMenu(propertyById(id)!).map(i=>i.screen);
  assert.deepEqual(screens.filter(s=>shared.includes(s)),shared,id);
 }
});

test('one step staffs a supermarket, buying follows the shelves, and limits the player sets are kept',()=>{
 let e=applyDistrictUpdate(createFastTrackEmpire(structuredClone(INITIAL_STATE)),s=>acquire(s,'shop','owned',''),INITIAL_STATE),d=e.district;
 const before=d.businesses.shop;assert.equal(storeSetupCost(before),610);
 assert.equal(setUpStore({...d,businesses:{...d.businesses,shop:{...before,cash:600}}},'shop').businesses.shop.manager,undefined);
 d=setUpStore(d,'shop');const b=d.businesses.shop;
 assert.ok(storeSetup(b).every(s=>s.done));assert.ok(b.manager!.enabled&&b.manager!.auto);assert.ok(before.cash-b.cash>=610);
 assert.ok(b.manager!.budget>=recommendedRetailBudget(b));assert.ok(storeShopperLimit(b)>18);
 assert.equal(storeSetupCost(b),0);
 assert.equal(setBusinessManager(d,'shop',{budget:400}).businesses.shop.manager!.auto,false);
 const limited=storeRules(d,'shop',{grocery:300}).businesses.shop;assert.equal(limited.manager!.auto,false);assert.equal(limited.retail!.store!.budgets!.grocery,300);
});

test('a supermarket with its team in place earns money without the owner clicking anything',()=>{
 let e=applyDistrictUpdate(createFastTrackEmpire(structuredClone(INITIAL_STATE)),s=>acquire(s,'shop','owned',''),INITIAL_STATE),profit=0;
 e=applyDistrictUpdate(e,s=>setUpStore(s,'shop'),INITIAL_STATE);assert.ok(e.district.businesses.shop.manager);
 for(let i=0;i<4;i++){e=playWeek(e);if(i)profit+=e.district.closedWeek!.reports.find(r=>r.id==='shop')!.profit;}
 assert.ok(profit/3>300&&profit/3<2500,`average ${profit/3}`);assert.ok(e.district.businesses.shop.condition>60);reconciled(e);
});
