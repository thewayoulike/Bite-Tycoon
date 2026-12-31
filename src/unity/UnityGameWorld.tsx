import {useEffect,useRef,useState,type ComponentProps} from 'react';
import {GameWorld3D} from '../components/GameWorld3D';
import {cityAmbience} from '../utils/cityAmbience';
import {attachUnity,hasUnityBuild} from './runtime';
import {unityFrame,validUnityEvent,type UnityView} from './bridge';
import type {VenueInteraction} from '../prototype/BusinessInterior';
import './unity.css';
import type {FrameStats} from '../career/FrameMeter';
import {Building2,KeyRound} from 'lucide-react';
type Props=ComponentProps<typeof GameWorld3D>;
function UnitySurface({game,view,onOverview,onUnavailable}:{game:Props;view:UnityView;onOverview:()=>void;onUnavailable:()=>void}){
 const host=useRef<HTMLDivElement>(null),latest=useRef({game,view,onOverview});latest.current={game,view,onOverview};
 const[progress,setProgress]=useState(0),[error,setError]=useState<string>();
 const[markers,setMarkers]=useState<{id:string;x:number;y:number;compact?:boolean}[]>([]);
 useEffect(()=>{
  if(!host.current)return;
  let cancelled=false,timer:ReturnType<typeof setInterval>|undefined;
  const runtime=attachUnity(host.current,(n,e)=>{setProgress(n);setError(e);});
  const sendEvent=(event:Event)=>{
   let message:unknown;try{message=JSON.parse((event as CustomEvent<string>).detail);}catch{return;}
   if(message&&typeof message==='object'&&'type' in message&&message.type==='performance')return;
   if(message&&typeof message==='object'&&'type' in message&&message.type==='sound'){cityAmbience.hear(message);return;}
   const {game,view}=latest.current;const allowed=new Set(unityFrame(game,view).properties.map(p=>p.id));
   if(message&&typeof message==='object'&&'type' in message&&message.type==='markers'&&'items' in message&&Array.isArray(message.items)){setMarkers(message.items.filter(item=>allowed.has(item.id)&&Number.isFinite(item.x)&&Number.isFinite(item.y)&&item.x>=0&&item.x<=1&&item.y>=0&&item.y<=1).slice(0,Math.min(1000,allowed.size)));return;}
   const restaurant=game.focus?game.restaurants[game.focus]:undefined;
   if(!validUnityEvent(message,allowed,new Set(restaurant?.tables.map(t=>t.id))))return;
   if(message.type==='overview')latest.current.onOverview();
   else if(message.type==='select')game.onSelect(message.id);
   else if(message.type==='table'){
    const table=restaurant?.tables.find(t=>t.id===message.id);if(!table)return;
    const customer=restaurant?.customers.find(c=>c.id===table.customerId);
    if(table.isDirty)game.actions.cleanTable(table.id);
    else if(customer?.state==='waiting_order')game.actions.takeOrder(customer.id);
    else {const ready=restaurant?.orders.filter(o=>o.tableId===table.id&&o.state==='ready')??[];if(ready.length)ready.forEach(o=>game.actions.serveFood(o.id));else game.actions.prioritizeTable(table.id);}
   }else game.onInteract(message.action as VenueInteraction,message.id);
  };
  window.addEventListener('business-unity-event',sendEvent);
  runtime.ready.then(unity=>{if(cancelled)return;const update=()=>{const{game,view}=latest.current;unity.SendMessage('BusinessGameBridge','ApplyFrame',JSON.stringify(unityFrame(game,view)));};update();timer=setInterval(update,100);}).catch(reason=>{if(cancelled)return;const message=reason instanceof Error?reason.message:String(reason);if(message==='Unity browser build is not available yet.'||message==='Unity could not initialize.'){onUnavailable();return;}setError(message);});
  return()=>{cancelled=true;if(timer)clearInterval(timer);window.removeEventListener('business-unity-event',sendEvent);cityAmbience.stop();runtime.detach();};
 },[]);
 const properties=unityFrame(game,view).properties;
 const managed=properties.filter(p=>p.owned&&p.offer!=='internal');
 return <><div className="unity-surface" ref={host}/>
  {!game.focus&&progress===1&&<>
   {managed.length>0&&<details className="unity-ownership-key"><summary aria-label="Your buildings">
    <span className="owned"><Building2 size={15} aria-hidden="true"/>Owned {managed.filter(p=>p.tenure!=='leased').length}</span>
    <span className="leased"><KeyRound size={15} aria-hidden="true"/>Rented {managed.filter(p=>p.tenure==='leased').length}</span>
   </summary>{/* Map labels hide when they would overlap; every building stays reachable here. */}
    {managed.map(p=><button key={p.id} type="button" onClick={()=>game.onSelect(p.id)}>{p.name}<small>{p.tenure==='leased'?'Rented':'Owned'}</small></button>)}
   </details>}
   {markers.map(marker=>{
    const p=properties.find(p=>p.id===marker.id);if(!p||p.offer==='public'||p.offer==='internal')return null;
    const tenure=p.owned?(p.tenure==='leased'?'leased':'owned'):'';
    const label=p.owned?(tenure==='leased'?'Rented by you':'Owned by you'):p.kind==='land'?'Land for sale':p.offer==='lease'?'Empty shop for lease':'Business for sale';
    const compact=!!tenure&&marker.compact;
    return <button key={p.id} className={`unity-property-marker ${tenure?`unity-player-property ${tenure}`:''} ${compact?'compact':''}`} style={{left:`${marker.x*100}%`,top:`${marker.y*100}%`}} aria-label={`${p.name} · ${label}`} title={`${p.name} · ${label}`} onClick={()=>game.onSelect(p.id)}>
     {tenure&&<span className="unity-tenure-icon" aria-hidden="true">{tenure==='leased'?<KeyRound size={18}/>:<Building2 size={18}/>}</span>}
     <span className="unity-marker-caption"><strong>{p.name}</strong><small>{label}</small></span>
    </button>;
   })}
  </>}
  {(progress<1||error)&&<div className="unity-loading" role="status"><strong>{error?'Your city needs attention':'Loading your city'}</strong><p>{error??'Preparing the 3D world. Your businesses and progress stay connected.'}</p>{!error&&<><progress value={progress} max={1}/><span>{Math.round(progress*100)}%</span></>}<a href="/?saves=1">Saved games</a></div>}</>;
}
export function UnityGameWorld(props:Props){
 const[unityAvailable,setUnityAvailable]=useState<boolean|null>(null);
 const[metrics,setMetrics]=useState<FrameStats|null>(null);
 useEffect(()=>{let cancelled=false;hasUnityBuild().then(ok=>{if(!cancelled)setUnityAvailable(ok);});return()=>{cancelled=true;};},[]);
 useEffect(()=>{if(!unityAvailable)return;const receive=(event:Event)=>{try{const value=JSON.parse((event as CustomEvent<string>).detail);if(value.type==='performance'&&Number.isFinite(value.fps)&&Number.isFinite(value.p95)&&value.samples>0)setMetrics({...value,draws:0,triangles:0});}catch{}};window.addEventListener('business-unity-event',receive);return()=>window.removeEventListener('business-unity-event',receive);},[unityAvailable]);
 if(unityAvailable===false)return <GameWorld3D {...props}/>;
 if(unityAvailable===null)return <GameWorld3D {...props} renderSurface={()=>null}/>;
 return <GameWorld3D {...props} externalFrameStats={metrics} renderSurface={(view,onOverview)=><UnitySurface game={props} view={view} onOverview={onOverview} onUnavailable={()=>setUnityAvailable(false)}/>}/>;
}
