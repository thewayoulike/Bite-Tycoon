import {useState} from 'react';
import type {GameState} from '../hooks/useGameLoop';
import type {Business,ExpansionState,Property} from '../prototype/expansionModel';
import {PayrollStatus} from '../components/PayrollStatus';
import {CustomerDepartureList} from './CustomerDepartureList';
import {MallReportsDepth} from './MallDepthManagement';
import {SupermarketReports} from './SupermarketManagement';
import {apartmentWeeks,rentReceivable} from './apartments';
import type {businessFinance} from './empire';
import {lodgingMetrics,roomLabel} from './lodging';
import {businessStatement,type BusinessStatement,type Line} from './statement';
import {reportMoney as money} from './WeeklyProfitLoss';
import {weeklyProfitLoss,type WeeklyProfitLoss} from './weeklyFinance';
import '../preview/console.css';
import './weeklyFinance.css';

type Props={p:Property;b:Business;state:ExpansionState;restaurant?:{state:GameState;account:ReturnType<typeof businessFinance>}};
type Period='week'|'last'|'all';
type Tile=[label:string,value:string,note?:string];

const tone=(value:number)=>value<-.004?'pc-red':'';
const Row=({label,value,total=false}:Line&{total?:boolean})=><div className={`pc-row ${total?'pc-subtotal':''}`}><span>{label}</span><strong className={tone(value)}>{money(value)}</strong></div>;
const Rows=({lines,sign=1}:{lines:Line[];sign?:1|-1})=><>{lines.map(l=><Row key={l.label} label={l.label} value={l.value*sign}/>)}</>;
const End=({label,value}:Line)=><div className="pc-end"><span>{label}</span><strong className={tone(value)||'pc-green'}>{money(value)}</strong></div>;

/** The financial screen of every building: headline figures, wages, the same three statements side by side,
 * the same key figures, and then whatever only this kind of business has. */
export function FinancialReport({p,b,state,restaurant}:Props){
 const[chosen,setPeriod]=useState<Period|null>(null);
 const st=businessStatement(p,b,state,restaurant),week=weeklyProfitLoss(p,b,state,restaurant?.state),last=state.closedWeek?.reports.find(r=>r.id===p.id);
 // Before a week starts its page is all zeros; open on the week that just ended.
 const quiet=Math.abs(week.revenue)<.005&&Math.abs(week.profit)<.005,wanted=chosen??(quiet?'last':'week');
 const period=wanted==='last'&&!last?'week':wanted,report=period==='last'?last!:week;
 const all=period==='all',revenue=all?st.totalRevenue:report.revenue,profit=all?st.profit:report.profit;
 const heading=all?'Since opening':`Week ${report.week}`;
 const due=restaurant?restaurant.state.pendingPayroll.filter(pay=>restaurant.state.week>pay.dueWeek||(restaurant.state.week===pay.dueWeek&&restaurant.state.time>=300/7)).reduce((n,pay)=>n+pay.amount,0)
  :state.payroll.filter(pay=>pay.businessId===p.id&&(pay.week<state.week||(pay.week===state.week&&state.day>=4))).reduce((n,pay)=>n+pay.amount,0);
 const tabs:[Period,string][]=[['week',`This week · ${week.week}`],...(last?[['last',`Last week · ${last.week}`] as [Period,string]]:[]),['all','Since opening']];
 return <section className="pc-console financial-report" aria-label={`${b.name??p.name} financial report`}>
  <div className="pc-subtabs financial-period-tabs" role="tablist" aria-label="Financial reporting period">{tabs.map(([id,label])=><button key={id} role="tab" className={period===id?'mc-button-selected':'mc-button'} aria-selected={period===id} onClick={()=>setPeriod(id)}>{label}</button>)}</div>
  {!all&&report.partial&&<p className="weekly-history-note" role="status">This older save did not record every cost by week, so Week {report.week} is only complete from Day {report.startDay}.</p>}
  <div className="pc-stats">{([[`Sales · ${heading}`,revenue,'pc-green'],[`Profit · ${heading}`,profit,'pc-green'],['Cash now',st.cash,'pc-blue'],[st.owned?'Property owned, today':'Lease & fit-out value',st.propertyValue,'pc-blue']] as [string,number,string][]).map(([label,value,color])=><article key={label}><span>{label}</span><strong className={tone(value)||color}>{money(value)}</strong></article>)}</div>
  <div className="pc-statements">
   <article className="pc-panel" aria-label="Profit and loss"><div><h4>Profit & loss <span>{heading}</span></h4>
    {all?<Rows lines={st.revenue}/>:<Row label={st.revenue.length===1?st.revenue[0].label:'Sales, tips & deliveries'} value={report.revenue}/>}
    <Row label={p.kind==='plaza'||p.kind==='apartments'?'Supplies used':'Cost of goods & supplies used'} value={-(all?st.cogs:report.cogs)}/>
    <Row label="Gross profit" value={all?st.grossProfit:report.grossProfit} total/>
    <h5>Running costs</h5><Rows lines={all?st.overhead:weekOverhead(report,!!restaurant)} sign={-1}/>
    <Row label="Total running costs" value={-(all?st.totalOverhead:report.overhead)} total/></div><End label={profit<0?'Loss':'Profit'} value={profit}/></article>
   <article className="pc-panel" aria-label="Cash flow"><div><h4>Cash flow <span>Since opening</span></h4>
    <h5>Money from owners & loans</h5><Rows lines={st.financing}/><Row label="Money put in" value={st.netFinancing} total/>
    <h5>Spent on the building</h5><Rows lines={st.investing}/><Row label="Spent on the building" value={st.netInvesting} total/>
    <h5>Running the business</h5><Rows lines={st.operating}/><Row label="Cash from running it" value={st.netOperating} total/></div><End label="Cash now" value={st.closingCash}/></article>
   <article className="pc-panel" aria-label="Balance sheet"><div><h4>Balance sheet <span>{Math.abs(st.difference)<.02?'Today · balanced':'Today · review'}</span></h4>
    <h5>{st.owned?'Property owned':'Rented property'}</h5><Rows lines={st.property}/><Row label={st.owned?'Property owned, today':'Lease & fit-out value'} value={st.propertyValue} total/>
    <h5>Other assets</h5><Rows lines={st.current}/><Row label="Total assets" value={st.totalAssets} total/>
    <h5>What it owes</h5><Rows lines={st.liabilities}/><Row label="Total owed" value={st.totalLiabilities} total/>
    <h5>Owner’s share</h5><Rows lines={st.equityLines}/><Row label="Owner’s share" value={st.equity} total/></div><End label="Owed + owner’s share" value={st.totalLiabilities+st.equity}/></article>
  </div>
  <PayrollStatus cash={st.cash} owed={st.wagesOwed} due={due}/>
  <h3 className="report-section">Key figures</h3>
  <Tiles tiles={[...sharedFigures(st,week),...ownFigures(p,b,st,week,restaurant?.state)]}/>
  <CustomerDepartureList items={restaurant?.state.customerDepartures??b.customerDepartures} week={state.week}/>
  {p.kind==='hotel'&&b.lodging&&<RoomEarnings p={p} b={b} report={week}/>}
  {b.plaza?.depth&&<MallReportsDepth b={b} state={state}/>}
  {b.retail?.store&&<SupermarketReports b={b} state={state}/>}
  <p className="pc-footnote">Wages count as a cost when staff earn them and are paid after Day 3 of the next week. Stock counts as a cost when it is used, not when it is bought. Buildings lose value over 520 game weeks and fit-out or equipment over 104; land keeps its value. That drop lowers profit but spends no cash.{week.rentDue>0?` Property rent of ${money(week.rentDue)} is due at the end of this week.`:''}</p>
 </section>;
}

function weekOverhead(r:WeeklyProfitLoss,restaurant:boolean):Line[]{
 return [{label:'Staff wages',value:r.wages},{label:'Hiring fees',value:r.hiring},{label:restaurant?'Training, repairs & upkeep':'Repairs, cleaning & upkeep',value:r.maintenance},{label:'Property rent',value:r.rent},{label:'Expired or worn-out stock',value:r.spoilage},{label:'Depreciation (no cash paid)',value:r.depreciation??0},...(r.fees?[{label:'Delivery app fees',value:r.fees}]:[])];
}

const percent=(part:number,whole:number)=>whole>0?`${Math.round(100*part/whole)}%`:'—';
function sharedFigures(st:BusinessStatement,week:WeeklyProfitLoss):Tile[]{
 return [
  ['Gross margin',percent(st.grossProfit,st.totalRevenue),'Kept from each sale after goods and supplies'],
  ['Wages as a share of sales',percent(st.wages,st.totalRevenue),'Healthy is roughly 20–35%'],
  ['Wasted stock',percent(st.waste,st.purchases),'Share of purchases that expired or wore out'],
  ['Weeks to earn back the property',week.profit>0&&week.day>=7?`${Math.ceil(st.propertyCost/week.profit)}`:'—','At this week’s profit, shown at week end'],
 ];
}

/** Figures only one kind of business has. They sit in the same tiles as the shared ones. */
function ownFigures(p:Property,b:Business,st:BusinessStatement,week:WeeklyProfitLoss,r?:GameState):Tile[]{
 if(r){
  const s=r.stats,guests=s.customersServed+s.customersLost,dineIn=s.totalEarned-(s.totalTips??0)-(s.onlineEarned??0);
  return [['Average bill',money(st.served?st.totalRevenue/st.served:0),'Per guest, tips included'],['Guests served',st.served.toLocaleString(),`${percent(st.served,guests)} of everyone who came`],['Tips',percent(s.totalTips??0,dineIn),'Share of dine-in sales'],['Delivery apps',money((s.onlineEarned??0)-(s.onlineFees??0)),'Sales after their fees']];
 }
 if(b.lodging){
  const m=lodgingMetrics(b,p),l=b.lodging,homes=Math.max(1,b.venue!.units.length),shared:Tile[]=[['Occupied now',`${Math.round(m.occupancy)}%`],[p.kind==='hotel'?'Rooms filled this week':'Homes filled this week',`${Math.round(m.weeklyOccupancy)}%`]];
  return p.kind==='hotel'?[...shared,['Average nightly rate',money(m.averageRate)],['Income per room',money(m.revpar),'This week, empty rooms included'],['Wages per room sold',money(m.laborPerNight)],['Cleanliness',`${Math.round(m.cleanliness)}%`],['Open complaints',String(m.complaints)]]
   :[...shared,['Average new rent',money(m.averageRate)],['Home-weeks rented',String(apartmentWeeks(b))],['Renewals accepted',l.renewalsOffered?percent(l.renewalsAccepted??0,l.renewalsOffered):'—'],['Empty home-weeks',((l.availableSeconds-l.occupiedSeconds)/180).toFixed(1),'This week'],['Rent collected so far',money(l.rentCollected??0)],['Rent still to collect',money(rentReceivable(b))],['Upkeep per home',money(week.maintenance/homes),'This week'],['Deposits held',money(b.tenantDeposits??0)],['Resident happiness',`${Math.round(l.reputation)}/100`]];
 }
 if(b.plaza)return [];
 return [['Average basket',money(st.served?st.totalRevenue/st.served:0),'Per customer'],['Customers served',st.served.toLocaleString(),`${st.lost} lost this week`]];
}
const Tiles=({tiles}:{tiles:Tile[]})=><div className="report-tiles">{tiles.map(([label,value,note])=><article className="mc-inner-panel" key={label}><span>{label}</span><strong>{value}</strong>{note&&<small>{note}</small>}</article>)}</div>;

function RoomEarnings({p,b,report}:{p:Property;b:Business;report:WeeklyProfitLoss}){
 const units=b.venue!.units,cost=report.expenses/Math.max(1,units.length);
 return <section aria-label="Earnings per room"><h3 className="report-section">Earnings per room · this week</h3><p>Each room’s income less an equal share of the hotel’s costs this week.</p>
  <div className="report-scroll"><table className="lodging-finance-table"><thead><tr><th>Room</th><th>Income</th><th>Share of costs</th><th>Profit</th></tr></thead><tbody>{units.map((_,i)=>{const income=b.lodging!.roomEarnings?.[i]??0;return <tr key={i}><td>{roomLabel(p,i)}</td><td>{money(income)}</td><td>{money(cost)}</td><td className={tone(income-cost)}>{money(income-cost)}</td></tr>;})}</tbody></table></div></section>;
}
