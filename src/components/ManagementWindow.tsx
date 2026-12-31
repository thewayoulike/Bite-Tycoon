import type {ReactNode} from 'react';
import {motion} from 'motion/react';
import {X} from 'lucide-react';
import {useDialogFocus} from '../ui/dialogFocus';
import type {Business,Property} from '../prototype/expansionModel';

export type ManagementScreen='operations'|'prices'|'bookings'|'staff'|'inventory'|'upgrades'|'financials'|'loans'|'lab'|'analysis';
/** The 3D pictures from tools/build-icons.py. Kitchens show a cook for staff, other businesses a crew member. */
export type GameIconName=ManagementScreen|'district'|'desk'|'market'|'crew';
export const GameIcon=({name,size}:{name:GameIconName;size?:number})=><img className="game-icon" src={`/ui/${name}.webp`} width={size} height={size} alt="" draggable={false}/>;
export const screenIcon=(screen:ManagementScreen,kitchen=true)=><GameIcon name={screen==='staff'&&!kitchen?'crew':screen}/>;
const NOTES:Record<ManagementScreen,string>={operations:'What is happening right now, and what needs you next.',prices:'Choose what you sell and set every price.',bookings:'Who is coming, who is staying and who is leaving.',staff:'Hire your team and decide who does what.',inventory:'Check your stock and order more before it runs out.',upgrades:'Grow this business and make it look better.',financials:'Where the money comes from and where it goes.',loans:'Borrow, repay and keep enough for your bills.',lab:'Invent new dishes for your menu.',analysis:'See which dishes earn the most.'};

/** `label` names the screen in full; `short` is the one word under its picture and at the top of its window. */
type MenuItem={screen:ManagementScreen;label:string;short:string};
/** One menu for every building: the same screens in the same order. Only the name of what it sells
 * changes, and anything a building has extra follows the shared screens. */
export function managementMenu(p:Pick<Property,'kind'>):MenuItem[]{
 const food=['restaurant','cafe'].includes(p.kind);
 const sells=food?'Menu & Prices':p.kind==='shop'?'Products & Prices':p.kind==='hotel'?'Rooms & Rates':p.kind==='apartments'?'Homes & Rents':p.kind==='plaza'?'Shops & Rents':'Offers & Prices';
 const bookings=p.kind==='hotel'?'Bookings':p.kind==='apartments'?'Applications & Leases':p.kind==='plaza'?'Tenants & Leases':undefined;
 const goods=food?'Menu':p.kind==='shop'?'Products':p.kind==='hotel'?'Rooms':p.kind==='apartments'?'Homes':p.kind==='plaza'?'Shops':'Offers';
 return [
  {screen:'operations',label:'Operations',short:'Shift'},{screen:'prices',label:sells,short:goods},...(bookings?[{screen:'bookings' as const,label:bookings,short:p.kind==='hotel'?'Bookings':'Leases'}]:[]),
  {screen:'staff',label:'Staff',short:'Staff'},{screen:'inventory',label:'Inventory',short:'Stock'},{screen:'upgrades',label:'Upgrades',short:'Upgrades'},{screen:'financials',label:'Financials',short:'Money'},{screen:'loans',label:'Loans',short:'Bank'},
  ...(food?[{screen:'lab' as const,label:'Research Lab',short:'Lab'},{screen:'analysis' as const,label:'Sales Mix',short:'Sales'}]:[]),
 ];
}

/** One thing to look after: a picture, what it is, how it stands and the button that deals with it. */
export const ManagementRow=({icon,title,detail,action,urgent=false,onClick}:{icon:GameIconName;title:string;detail:string;action:string;urgent?:boolean;onClick:()=>void})=><div className="management-row"><GameIcon name={icon}/><div><strong>{title}</strong><span>{detail}</span></div><button type="button" className={urgent?'mc-button-gold':'mc-button'} onClick={onClick}>{action}</button></div>;

/** Lists and tables need more room than the rest. */
const WIDE:ManagementScreen[]=['prices','bookings','inventory','financials','lab','analysis'];
/** The one window every building's screens open in. It slides in from the left, between the top line and the
 * picture buttons, so the business stays in view and another screen is always one click away. */
export function ManagementWindow({p,b,screen,cash,onClose,children}:{p:Property;b:Business;screen:ManagementScreen;cash:number;onClose:()=>void;children:ReactNode}){
 const focus=useDialogFocus<HTMLDivElement>(onClose),item=managementMenu(p).find(item=>item.screen===screen);
 return <motion.div initial={{opacity:0}} animate={{opacity:1}} exit={{opacity:0}} className="management-backdrop" data-size={WIDE.includes(screen)?'wide':'slim'} onClick={onClose}>
  <motion.div ref={focus.ref} onKeyDown={focus.onKeyDown} role="dialog" aria-labelledby="management-console-title" tabIndex={-1}
   initial={{x:-60}} animate={{x:0}} exit={{x:-60}} transition={{duration:.2}} className="mc-panel management-console" onClick={e=>e.stopPropagation()}>
   <header className="mc-panel-header management-title">
    <div><h2 id="management-console-title" aria-label={item?.label}>{item?.short??'Management'}</h2><p>{NOTES[screen]}</p></div>
    <span className="management-cash">{b.tenure==='owned'?'Owned':'Rented'} · cash here <strong className={cash<0?'pc-red':''}>{cash.toLocaleString('en-US',{style:'currency',currency:'USD'})}</strong></span>
    <button type="button" onClick={onClose} title="Close Window" aria-label="Close Window"><X size={22} aria-hidden="true"/></button>
   </header>
   <div className="management-console-body custom-scrollbar">{children}</div>
  </motion.div>
 </motion.div>;
}
