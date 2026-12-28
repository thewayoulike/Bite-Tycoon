import type {EmpireState} from './empire';
import {propertyById} from '../prototype/expansionModel';
import {maxFloors,newLodgingUnit,roomsPerFloor} from './lodging';
import {fillPlazaFloors,shopsPerFloor,PLAZA_FLOORS} from './plaza';
import {ensureMallDepth} from './mallDepth';
import {RETAIL_PRODUCTS,retailProductFloor} from './retail';
import {coldProduct} from './supermarket';
import {restaurantDepth} from '../career/restaurant';
import {acquisitionQuote} from './propertyMarket';
import {INITIAL_INVENTORY_VALUE,STARTING_MONEY} from '../gameplay';

/** Buildings handed over free were recorded at tiny prototype prices ($0 for the first diner).
 * Record them at the price the property market asks, as money put in by the owner: no cash, sales or profit appears. */
export function valueGrantedProperty(empire:EmpireState):EmpireState{
 if(empire.settings?.mode!=='sandbox'||!empire.district.market)return empire;
 const businesses={...empire.district.businesses},testCapital={...empire.testCapital};let changed=false;
 for(const [id,b] of Object.entries(businesses)){
  const p=propertyById(id);if(!p||b.tenure!=='owned'||b.acquisition||b.mallCompany)continue;
  const quote=acquisitionQuote(p,'purchase'),r=empire.restaurants[id];
  if(r){
   const opening=id==='diner'?(empire.initialDinerCash??STARTING_MONEY):0,before=id==='diner'?0:Math.max(0,p.buy-INITIAL_INVENTORY_VALUE);
   const added=quote.cost-INITIAL_INVENTORY_VALUE-before;if(added<=0)continue;
   // The first diner's own opening cash and pantry stay part of what the owner put in.
   testCapital[id]=(testCapital[id]??0)+added+(id==='diner'?INITIAL_INVENTORY_VALUE:0);
   businesses[id]={...b,acquisition:{method:'purchase',cost:quote.cost,land:quote.land,capital:opening}};
  }else{
   if(!b.books)continue;const added=quote.cost-b.books.openingStock-b.books.openingProperty;if(added<=0)continue;
   testCapital[id]=(testCapital[id]??0)+added;
   businesses[id]={...b,acquisition:{method:'purchase',cost:quote.cost,land:quote.land,capital:0},books:{...b.books,openingProperty:b.books.openingProperty+added,openingEquity:b.books.openingEquity+added}};
  }
  changed=true;
 }
 return changed?{...empire,testCapital,district:{...empire.district,businesses}}:empire;
}

/** Testing entitlements are applied once per account, including later acquisitions.
 * Trading history, stock, leases and chosen fit-outs remain real simulation data.
 */
export function unlockSandboxFeatures(empire:EmpireState):EmpireState{
 return valueGrantedProperty(openSandboxFeatures(empire));
}
function openSandboxFeatures(empire:EmpireState):EmpireState{
 if(empire.settings?.mode!=='sandbox')return empire;
 const businesses={...empire.district.businesses},restaurants={...empire.restaurants},testCapital={...empire.testCapital};
 let changed=false;
 // Rooftop terraces are open from the start here, in older sandbox saves too.
 for(const [id,r] of Object.entries(restaurants)){
  const depth=restaurantDepth(r);if(depth.terrace)continue;
  restaurants[id]={...r,advanced:{...depth,terrace:true}};changed=true;
 }
 const terracesOpened=changed;changed=false;
 for(const [id,old] of Object.entries(businesses)){
  if(old.sandboxUnlockVersion===1)continue;
  const p=propertyById(id);if(!p)continue;
  changed=true;
  const r=restaurants[id],cash=r?.money??old.cash,grant=Math.max(0,250_000-cash);
  let b={...old,sandboxUnlockVersion:1,cash:cash+grant};
  if(grant){
   b={...b,books:b.books?{...b.books,capital:b.books.capital+grant}:undefined,ledger:[...b.ledger,{week:empire.district.week,day:empire.district.day,label:'Sandbox testing capital',amount:grant}].slice(-60)};
   testCapital[id]=(testCapital[id]??0)+grant;
  }
  if(r)restaurants[id]={...r,money:b.cash,testingUnlocked:true,restaurantLevel:6,recipes:r.recipes.map(recipe=>({...recipe,unlocked:true}))};
  if(b.retail?.store){
   const ground=RETAIL_PRODUCTS.filter(item=>!retailProductFloor(item.id));
   b={...b,retail:{...b.retail,electronicsUnlocked:true,store:{...b.retail.store,level:5,fixtures:{
    dry:Math.max(b.retail.store.fixtures.dry,ground.filter(item=>!coldProduct(item.id)).length),
    cold:Math.max(b.retail.store.fixtures.cold,ground.filter(item=>coldProduct(item.id)).length),
   }}}};
  }
  if(b.lodging&&b.venue){
   const floors=maxFloors(p),units=[...b.venue.units];
   while(units.length<floors*roomsPerFloor(p))units.push(newLodgingUnit(p));
   b={...b,lodging:{...b.lodging,openFloors:floors},venue:{...b.venue,units}};
  }
  if(b.plaza&&b.venue){
   const units=fillPlazaFloors(b.venue.units,PLAZA_FLOORS,shopsPerFloor(b));
   b={...ensureMallDepth({...b,plaza:{...b.plaza,openFloors:PLAZA_FLOORS},venue:{...b.venue,units}}),sandboxUnlockVersion:1};
  }
  businesses[id]=b;
 }
 if(!changed)return terracesOpened?{...empire,restaurants}:empire;
 return {...empire,testingUnlocked:true,restaurants,testCapital,district:{...empire.district,businesses,
  market:empire.district.market?{...empire.district.market,level:5}:undefined,
  notice:'Sandbox: all business levels, floors, room types, products and staff are available. Use the testing funds to try renovations, facilities, delivery apps and upgrades. Service, stock and payroll still work normally.'}};
}
