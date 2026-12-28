import type {ReactNode} from 'react';
import {motion} from 'motion/react';
import {ArrowUpCircle,Beaker,BookOpen,Building2,CalendarDays,DollarSign,Landmark,MapPin,Package,TrendingUp,Users,X} from 'lucide-react';
import {useDialogFocus} from '../ui/dialogFocus';
import type {Business,Property} from '../prototype/expansionModel';

export type ManagementScreen='operations'|'prices'|'bookings'|'staff'|'inventory'|'upgrades'|'financials'|'loans'|'lab'|'analysis';
const ICONS={operations:Building2,prices:BookOpen,bookings:CalendarDays,staff:Users,inventory:Package,upgrades:ArrowUpCircle,financials:DollarSign,loans:Landmark,lab:Beaker,analysis:TrendingUp};
export const screenIcon=(screen:ManagementScreen,size=18)=>{const Icon=ICONS[screen];return <Icon size={size} aria-hidden="true"/>;};

type MenuItem={screen:ManagementScreen;label:string};
/** One menu for every building: the same screens in the same order. Only the name of what it sells
 * changes, and anything a building has extra follows the shared screens. */
export function managementMenu(p:Pick<Property,'kind'>):MenuItem[]{
 const food=['restaurant','cafe'].includes(p.kind);
 const sells=food?'Menu & Prices':p.kind==='shop'?'Products & Prices':p.kind==='hotel'?'Rooms & Rates':p.kind==='apartments'?'Homes & Rents':p.kind==='plaza'?'Shops & Rents':'Offers & Prices';
 const bookings=p.kind==='hotel'?'Bookings':p.kind==='apartments'?'Applications & Leases':p.kind==='plaza'?'Tenants & Leases':undefined;
 return [
  {screen:'operations',label:'Operations'},{screen:'prices',label:sells},...(bookings?[{screen:'bookings' as const,label:bookings}]:[]),
  {screen:'staff',label:'Staff'},{screen:'inventory',label:'Inventory'},{screen:'upgrades',label:'Upgrades'},{screen:'financials',label:'Financials'},{screen:'loans',label:'Loans'},
  ...(food?[{screen:'lab' as const,label:'Research Lab'},{screen:'analysis' as const,label:'Sales Mix'}]:[]),
 ];
}

const KIND:Record<string,string>={restaurant:'Restaurant',cafe:'Café',shop:'Supermarket',hotel:'Hotel',apartments:'Apartments',plaza:'Shopping mall',park:'Park'};
/** The one window every building's screens open in. */
export function ManagementWindow({p,b,screen,cash,onClose,children}:{p:Property;b:Business;screen:ManagementScreen;cash:number;onClose:()=>void;children:ReactNode}){
 const focus=useDialogFocus<HTMLDivElement>(onClose),title=managementMenu(p).find(item=>item.screen===screen)?.label??'Management';
 return <motion.div initial={{opacity:0}} animate={{opacity:1}} exit={{opacity:0}} className="management-backdrop" onClick={onClose}>
  <motion.div ref={focus.ref} onKeyDown={focus.onKeyDown} role="dialog" aria-modal="true" aria-labelledby="management-console-title" tabIndex={-1}
   initial={{scale:.96,y:14}} animate={{scale:1,y:0}} exit={{scale:.96,y:14}} className="mc-panel management-console" onClick={e=>e.stopPropagation()}>
   <header className="mc-panel-header management-title">
    <span className="mc-slot management-icon">{screenIcon(screen,20)}</span>
    <div><h2 id="management-console-title">{title}</h2><p>{b.name??p.name} · {KIND[p.kind]??'Business'}</p></div>
    <button type="button" onClick={onClose} title="Close Window" aria-label="Close Window"><X size={18} aria-hidden="true"/></button>
   </header>
   <div className="management-strip"><span>{b.tenure==='owned'?'Owned building':'Rented space'}</span><span className="management-address"><MapPin size={13} aria-hidden="true"/>{p.address}</span><span className="management-cash">This business’s cash <strong className={cash<0?'pc-red':''}>{cash.toLocaleString('en-US',{style:'currency',currency:'USD'})}</strong></span></div>
   <div className="management-console-body custom-scrollbar">{children}</div>
  </motion.div>
 </motion.div>;
}
