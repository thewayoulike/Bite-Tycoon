import {INITIAL_INVENTORY_VALUE} from '../gameplay';
import {batchValue,transitValue} from '../inventory/stockroom';
import {internalRentReceivable} from '../career/mallCompanies';
import type {GameState} from '../hooks/useGameLoop';
import type {Business,ExpansionState,Property} from '../prototype/expansionModel';
import {rentReceivable} from './apartments';
import type {businessFinance} from './empire';
import {mallReceivable} from './mallDepth';
import {venueFinancials} from './venueFinance';

export type Line={label:string;value:number};
export type RestaurantAccount={state:GameState;account:ReturnType<typeof businessFinance>};
export type BusinessStatement={
 revenue:Line[];totalRevenue:number;cogs:number;grossProfit:number;overhead:Line[];totalOverhead:number;profit:number;
 operating:Line[];netOperating:number;investing:Line[];netInvesting:number;financing:Line[];netFinancing:number;closingCash:number;
 current:Line[];property:Line[];propertyValue:number;propertyCost:number;owned:boolean;totalAssets:number;
 liabilities:Line[];totalLiabilities:number;equityLines:Line[];equity:number;difference:number;
 cash:number;stock:number;wagesOwed:number;served:number;lost:number;wages:number;waste:number;purchases:number;
};
const sum=(lines:Line[])=>lines.reduce((n,l)=>n+l.value,0);
const some=(lines:Line[])=>lines.filter(l=>Math.abs(l.value)>.004);

/** What was paid for the premises, split the way an owner thinks about it. The parts always add up to the book cost. */
function propertyLines(b:Business,setup:number,later:Line[],depreciation:number):Line[]{
 const land=Math.min(setup,Math.max(0,b.acquisition?.land??0)),rest=setup-land;
 return [
  ...(land?[{label:'Land',value:land}]:[]),
  {label:b.tenure==='owned'?'Building, fit-out & equipment':'Lease entry, fit-out & equipment',value:rest},
  ...later,
  {label:'Less: depreciation so far',value:-depreciation},
 ];
}

/** One set of accounts for every kind of business. Restaurants and other venues keep their books
 * differently inside the simulation; everything on screen and in the district totals reads this. */
export function businessStatement(p:Property,b:Business,state:ExpansionState,restaurant?:RestaurantAccount):BusinessStatement{
 const base=restaurant?restaurantBooks(b,restaurant):venueBooks(p,b,state);
 const totalRevenue=sum(base.revenue),grossProfit=totalRevenue-base.cogs,totalOverhead=sum(base.overhead),profit=grossProfit-totalOverhead;
 const property=propertyLines(b,base.setup,base.later,base.depreciation),propertyValue=sum(property);
 const totalAssets=sum(base.current)+propertyValue,totalLiabilities=sum(base.liabilities),equity=base.capital+profit;
 const netOperating=sum(base.operating),investing=[{label:b.tenure==='owned'?'Property bought, with opening stock':'Lease, fit-out & opening stock',value:-base.purchase},...base.later.map(l=>({label:l.label,value:-l.value}))];
 const financing:Line[]=[{label:'Owner’s money put in',value:base.paidIn},{label:'Loans from other businesses, net',value:base.payable},{label:'Loans to other businesses, net',value:-base.receivable}];
 const netInvesting=sum(investing),netFinancing=sum(financing);
 return {revenue:base.revenue,totalRevenue,cogs:base.cogs,grossProfit,overhead:base.overhead,totalOverhead,profit,
  operating:base.operating,netOperating,investing,netInvesting,financing,netFinancing,closingCash:netOperating+netInvesting+netFinancing,
  current:base.current,property,propertyValue,propertyCost:propertyValue+base.depreciation,owned:b.tenure==='owned',totalAssets,
  liabilities:base.liabilities,totalLiabilities,equityLines:[{label:'Owner’s money put in',value:base.capital},{label:profit<0?'Losses so far':'Profit kept so far',value:profit}],equity,
  difference:totalAssets-totalLiabilities-equity,cash:base.cash,stock:base.stock,wagesOwed:base.wagesOwed,served:base.served,lost:base.lost,wages:base.wages,waste:base.waste,purchases:base.purchases};
}

function venueBooks(p:Property,b:Business,state:ExpansionState){
 const f=venueFinancials(p,b,state),book=f.book,serviceDue=(b.lodging?.serviceDue??0)+(b.retail?.store?.serviceDue??0)+(b.plaza?.depth?.serviceDue??0);
 const receivable=rentReceivable(b)+mallReceivable(b)+internalRentReceivable(state,p.id);
 // Everything the owner had put in on the day the books opened, before wages already owed.
 const purchase=book.openingProperty+book.openingStock,paidIn=book.openingCash+purchase+book.openingLoanNet+book.capital;
 const incomeLabel=p.kind==='hotel'?'Room & guest income':p.kind==='apartments'?'Rent from homes':p.kind==='plaza'?'Rent from shops':p.kind==='shop'?'Shop sales':'Sales';
 return {
  revenue:[{label:incomeLabel,value:book.revenue}],cogs:f.costOfSupplies,
  overhead:[{label:'Staff wages',value:book.wagesAccrued},{label:'Hiring fees',value:book.hiring},{label:'Repairs, cleaning & upkeep',value:book.maintenance},{label:'Property rent',value:book.rent},{label:'Expired or worn-out stock',value:f.spoilage},{label:'Depreciation (no cash paid)',value:f.depreciation}],
  operating:[{label:'Received from customers',value:book.revenue-receivable+f.deferred+f.deposits},{label:'Stock & supplies bought',value:-book.purchases},{label:'Wages paid',value:-book.wagesPaid},{label:'Hiring & upkeep paid',value:-book.maintenance-book.hiring+serviceDue},{label:'Property rent paid',value:-(book.rentPaid??book.rent)}],
  setup:book.openingProperty,later:[{label:'Improvements added since',value:book.upgrades}],depreciation:f.depreciation,purchase,paidIn,capital:book.openingEquity+book.capital,
  payable:f.loans.payable,receivable:f.loans.receivable,
  current:[{label:'Cash',value:b.cash},{label:'Stock & paid deliveries',value:f.stock},...some([{label:'Rent tenants still owe you',value:receivable},{label:'Loans to other businesses',value:f.loans.receivable}])],
  liabilities:[{label:'Wages owed to staff',value:f.wagesOwed},{label:'Loans from other businesses',value:f.loans.payable},...some([{label:'Property rent owed',value:f.leaseDue},{label:'Unpaid upkeep bills',value:serviceDue},{label:'Bookings paid in advance',value:f.deferred},{label:'Tenant deposits to give back',value:f.deposits}])],
  cash:b.cash,stock:f.stock,wagesOwed:f.wagesOwed,served:b.venue?.totalServed??0,lost:b.venue?.week.lost??0,wages:book.wagesAccrued,waste:f.spoilage,purchases:book.purchases,
 };
}

function restaurantBooks(b:Business,{state:r,account}:RestaurantAccount){
 const s=r.stats,stock=Object.values(r.inventoryBatches??{}).reduce((n,batches)=>n+batchValue(batches),0)+transitValue(r.stockroom);
 const wagesOwed=r.pendingPayroll.reduce((n,p)=>n+p.amount,0)+r.weekStats.wages,waste=s.spoilageCosts??0,fees=s.onlineFees??0,wages=s.salaryCosts+r.weekStats.wages;
 const tips=s.totalTips??0,online=s.onlineEarned??0,vip=s.vipBonus??0;
 const setup=account.propertyCost?Math.max(0,account.propertyCost-INITIAL_INVENTORY_VALUE):0;
 // The first diner's pantry was a gift: it is owner's capital, but no cash changed hands for it.
 const giftedStock=account.propertyCost?0:INITIAL_INVENTORY_VALUE;
 return {
  revenue:[{label:'Dine-in & pickup sales',value:s.totalEarned-tips-online-vip},...some([{label:'Delivery app sales',value:online},{label:'Tips',value:tips},{label:'VIP bonuses',value:vip}])],
  cogs:INITIAL_INVENTORY_VALUE+s.inventoryCosts-stock-waste,
  overhead:[{label:'Staff wages',value:wages},{label:'Hiring fees',value:s.managerCosts},{label:'Training, repairs & upkeep',value:s.maintenanceCosts??0},{label:'Property rent',value:s.rentCosts??0},{label:'Expired or worn-out stock',value:waste},{label:'Depreciation (no cash paid)',value:account.depreciation},...some([{label:'Delivery app fees',value:fees}])],
  operating:[{label:'Received from customers',value:s.totalEarned-fees},{label:'Stock & supplies bought',value:-s.inventoryCosts},{label:'Wages paid',value:-(wages-wagesOwed)},{label:'Hiring & upkeep paid',value:-s.managerCosts-(s.maintenanceCosts??0)},{label:'Property rent paid',value:-((s.rentCosts??0)-account.leaseDue)}],
  setup,later:[{label:'Improvements added since',value:s.upgradeCosts},...some([{label:'Recipes & delivery apps',value:s.recipeCosts+(s.appCosts??0)}])],depreciation:account.depreciation,
  purchase:account.propertyCost,paidIn:account.initialContribution-giftedStock,capital:account.initialContribution,payable:account.loansPayable,receivable:account.loansReceivable,
  current:[{label:'Cash',value:r.money},{label:'Stock & paid deliveries',value:stock},...some([{label:'Loans to other businesses',value:account.loansReceivable}])],
  liabilities:[{label:'Wages owed to staff',value:wagesOwed},{label:'Loans from other businesses',value:account.loansPayable},...some([{label:'Property rent owed',value:account.leaseDue}])],
  cash:r.money,stock,wagesOwed,served:s.customersServed,lost:s.customersLost,wages,waste,purchases:s.inventoryCosts,
 };
}
