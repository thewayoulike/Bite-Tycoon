import {weatherForDay} from '../empire/weather';
import {WeatherPanel} from './WeatherPanel';
import {Map, Scan, SlidersHorizontal, Eye, EyeOff} from 'lucide-react';
import {lazy,Suspense,useEffect,useMemo,useRef,useState} from 'react';
import type {FrameStats} from '../career/FrameMeter';
import type {GameState} from '../hooks/useGameLoop';
import type {VenueInteraction} from '../prototype/BusinessInterior';
import {ExpansionState,propertyById} from '../prototype/expansionModel';
import {RestaurantOrders} from './RestaurantOrders';
import '../empire/world.css';
import {TableLayoutEditor} from './TableLayoutEditor';
import {RooftopPanel} from './RooftopPanel';
import {worldTime} from '../empire/worldTime';
import {maxFloors,roomsPerFloor} from '../empire/lodging';
import {propertyInteriorPlacement} from '../graphics/propertyArchitecture';
import {PLAZA_FLOORS,MALL_FLOORS,MALL_FLOOR_HEIGHT} from '../empire/plaza';
import type {CityArea} from '../graphics/cityNavigation';

import {PICTURE_LOOKS,savedLook,type PictureLook} from '../unity/bridge';
import {buildTerrace,restaurantDepth} from '../career/restaurant';

export type Detail='room'|'street'|'person'|'exterior';
/** The older three.js city, only for browsers that cannot run the Unity one. Loaded when it is needed, not with the game. */
const ClassicCity3D=lazy(()=>import('./ClassicCity3D'));
export function GameWorld3D({state,worldProgress,restaurants,district,actions,focus,selected,onSelect,onOverview,onTestUnlock,onReport,onInteract,testing,isolatedInterior=false,onExteriorView,onOutside,prototypeScenery,viewRequest,renderSurface,externalFrameStats}:{state:GameState;worldProgress:number;restaurants:Record<string,GameState>;district:ExpansionState;actions:any;focus:string|null;selected:string|null;onSelect:(id:string)=>void;onOverview:()=>void;onTestUnlock:()=>void;onReport:()=>void;onInteract:(action:VenueInteraction,id?:number)=>void;testing:boolean;isolatedInterior?:boolean;onOutside?:(outside:boolean)=>void;onExteriorView?:()=>void;prototypeScenery?:(floor:number,isNight:boolean)=>React.ReactNode;externalFrameStats?:FrameStats|null;renderSurface?:(view:{floor:number;detail:string;area:string;cutaway:boolean;revision:number;fast:boolean;meter:boolean;look?:PictureLook},onOverview:()=>void)=>React.ReactNode;viewRequest?:{request:number;floor:number;detail:'room'|'exterior'}}){
  const[revision,setRevision]=useState(0),[fast,setFast]=useState(false),[cutaway,setCutaway]=useState(true),[detail,setDetail]=useState<Detail>('room');
  const [floor,setFloor]=useState(0),[arranging,setArranging]=useState(false),[cleanView,setCleanView]=useState(false);
  const [area,setArea]=useState<CityArea>('center');
  const toolsRef=useRef<HTMLDivElement>(null);
  useEffect(()=>{
    const tools=toolsRef.current,ui=tools?.closest<HTMLElement>('.game-ui');
    if(!tools||!ui)return;
    const observer=new ResizeObserver(()=>ui.style.setProperty('--hud-tools-height',`${tools.getBoundingClientRect().height}px`));
    observer.observe(tools);
    return()=>observer.disconnect();
  },[]);
  const p=focus?propertyById(focus,district.businesses[focus]):undefined,restaurant=focus?restaurants[focus]:undefined;
  const {isNight,daylight,hours}=worldTime(worldProgress);
  const weather=weatherForDay(district.week,district.day,district.weatherSeed);
  const [reducedMotion,setReducedMotion]=useState<boolean>(()=>{
    try{
      const saved=localStorage.getItem('bite-tycoon-reduced-motion');
      if(saved!==null)return saved==='1';
      return typeof window!=='undefined'&&window.matchMedia?.('(prefers-reduced-motion: reduce)').matches;
    }catch{return false;}
  });
  useEffect(()=>{
    document.documentElement.dataset.reducedMotion=reducedMotion?'true':'false';
    try{localStorage.setItem('bite-tycoon-reduced-motion',reducedMotion?'1':'0');}catch{/* Ignore storage restrictions. */}
  },[reducedMotion]);
  const [look,setLook]=useState<PictureLook>(()=>{try{return savedLook(localStorage.getItem('bite-tycoon-picture-look'));}catch{return 'natural';}});
  useEffect(()=>{try{localStorage.setItem('bite-tycoon-picture-look',look);}catch{/* Ignore storage restrictions. */}},[look]);
  const animationSpeed=(Object.values(restaurants).some(r=>r.phase!=='planning')||Object.values(district.businesses).some(b=>b.venue?.running))?state.gameSpeed:0;
  const motion=useMemo(()=>({wind:reducedMotion?0:weather.wind,speed:animationSpeed}),[weather.wind,animationSpeed,reducedMotion]);

  const [meter,setMeter]=useState(false),[frameStats,setFrameStats]=useState<FrameStats|null>(null);
  const exterior=!!p&&(detail==='exterior'||detail==='street'),roof=!!restaurant&&detail==='exterior'&&floor===1,placement=p?propertyInteriorPlacement(p,exterior?0:floor):undefined;
  // The screens and figures of a business belong to being inside it.
  const outside=exterior&&!roof;useEffect(()=>onOutside?.(outside),[outside]);
  useEffect(()=>{setDetail('room');setFloor(0);setArranging(false);},[focus]);
  useEffect(()=>{if(viewRequest){setDetail(viewRequest.detail);setFloor(viewRequest.floor);setRevision(n=>n+1);}},[focus,viewRequest?.request]);
  useEffect(()=>{if(!cleanView)return;const escape=(event:KeyboardEvent)=>{if(event.key==='Escape')setCleanView(false);};window.addEventListener('keydown',escape);return()=>window.removeEventListener('keydown',escape);},[cleanView]);
  const showNeighborhood=()=>{setDetail('room');setArea('center');setFloor(0);onOverview();};
  return <div className={`game-world ${!focus?'city-navigation':''} ${exterior&&restaurant?'restaurant-exterior':''} ${cleanView?'world-clean':''}`} aria-label="Interactive game world">
    {restaurant&&!exterior&&<RestaurantOrders state={restaurant} actions={actions}/>}
    {p?.kind==='plaza'&&!exterior&&<div className="venue-floor-switcher mall-floor-switcher" role="group" aria-label="Mall floors"><strong>{p.name} · directory</strong>{Array.from({length:PLAZA_FLOORS},(_,n)=>{const open=n<(district.businesses[p.id]?.plaza?.openFloors??1);return <button key={n} aria-pressed={floor===n} className={floor===n?'selected':''} onClick={()=>open?setFloor(n):onInteract('upgrades')}>{n===0?'G':n} · {MALL_FLOORS[n].name}{open?'':' · Locked'}</button>;})}</div>}
    {p?.kind==='shop'&&!exterior&&district.businesses[p.id]?.retail&&<div className="venue-floor-switcher" role="group" aria-label="Supermarket floors"><strong>Supermarket floors</strong><button className={floor===0?'selected':''} aria-pressed={floor===0} onClick={()=>setFloor(0)}>G · Groceries & fresh food</button><button className={floor===1?'selected':''} aria-pressed={floor===1} onClick={()=>district.businesses[p.id].retail!.electronicsUnlocked?setFloor(1):onInteract('upgrades')}>{district.businesses[p.id].retail!.electronicsUnlocked?'1 · Electronics & appliances':'1 · Electronics · locked · expand'}</button></div>}
    {p&&!exterior&&['hotel','apartments'].includes(p.kind)&&district.businesses[p.id]&&<div className="venue-floor-switcher" role="group" aria-label="Building floors"><strong>{p.kind==='hotel'?'Hotel floors':'Apartment floors'}</strong>{Array.from({length:maxFloors(p)+1},(_,n)=>{const locked=n>(district.businesses[p.id].lodging?.openFloors??1);return <button key={n} className={floor===n?'selected':''} aria-pressed={floor===n} onClick={()=>locked?onInteract('upgrades'):setFloor(n)}>{n===0?'G · Reception & lobby':locked?`${n} · Locked · expand`:`${n} · ${p.kind==='hotel'?'Rooms':'Homes'} ${n}01–${n}0${roomsPerFloor(p)}`}</button>;})}{!!district.businesses[p.id].lodging?.facilities.length&&<button aria-pressed={floor===(maxFloors(p)+1)} onClick={()=>setFloor(maxFloors(p)+1)}>Shared amenities · roof wing</button>}</div>}
    {p&&restaurant&&renderSurface&&!p.id.startsWith('mall-')&&(!exterior||roof)&&(()=>{
      const open=restaurantDepth(restaurant).terrace,level=restaurant.restaurantLevel??1,planning=restaurant.phase==='planning',blocked=level<5?`Reach restaurant Level 5 (now Level ${level})`:!planning?'Finish this week first, then build it':buildTerrace(restaurant)===restaurant?'Needs $1,800 after bills':'';
      return <div className="venue-floor-switcher restaurant-floors" role="group" aria-label="Restaurant floors"><strong>Restaurant floors</strong>
        <button className={roof?'':'selected'} aria-pressed={!roof} onClick={()=>{setDetail('room');setFloor(0);}}>G · Dining room & kitchen</button>
        <button className={roof?'selected':''} aria-pressed={roof} onClick={()=>{setDetail('exterior');setFloor(1);}}>{open?'Roof · Rooftop terrace':'Roof · Rooftop terrace · not built'}</button>
        {!open&&roof&&<button disabled={!!blocked} onClick={()=>actions.buildTerrace()}>{blocked||'Build the terrace · $1,800'}</button>}
        {open&&roof&&<RooftopPanel state={restaurant} actions={actions} onArrange={()=>setArranging(true)}/>}
      </div>;})()}
    <WeatherPanel district={district} focus={focus}/>
    <div className="world-tools" ref={toolsRef}>
      {!focus&&<span className="map-navigation-hint"><span className="map-mouse-hint">Drag to move · Right-drag to rotate · Scroll to zoom</span><span className="map-touch-hint">Drag to move · Pinch to zoom · Two fingers to rotate</span></span>}
      <button className="mc-button" onClick={showNeighborhood} aria-pressed={!focus}><Map size={15} aria-hidden="true"/>Neighborhood</button>
      {!focus&&<select className="mc-button" aria-label="Explore city area" value={area} onChange={e=>{onOverview();setArea(e.target.value as CityArea);setDetail('room');}}><option value="town">Whole city</option><option value="center">Town center · your businesses</option><option value="residential">Cedar residential district</option><option value="commercial">Market commercial district</option><option value="civic">Civic quarter & gardens</option><option value="industrial">Northgate industrial district</option><option value="railway">Railway & Eastgate station</option><option value="airport">Eastport airport</option><option value="seafront">Seabright waterfront & fishing pier</option><option value="lake">Forest lake & waterfall</option></select>}
      {!focus&&<button className="mc-button" aria-pressed={detail==='street'} onClick={()=>setDetail(d=>d==='street'?'room':'street')}>{detail==='street'?'City overview':'Street-level view'}</button>}
      {p&&p.kind!=='park'&&<button className="mc-button" aria-pressed={exterior&&!roof} onClick={()=>{if(roof){setFloor(0);return;}if(onExteriorView){onExteriorView();return;}setDetail(exterior?'room':'exterior');setFloor(0);}}><Scan size={15} aria-hidden="true"/>{exterior&&!roof?'Return inside':'Exterior view'}</button>}
      <details className="world-view-settings"><summary><SlidersHorizontal size={15} aria-hidden="true"/>View options</summary><div className="world-view-menu">
      <button className="mc-button" onClick={()=>{setDetail('room');setArea('center');setRevision(n=>n+1);}}>Reset view</button>
      {restaurant&&!exterior&&<><button className="mc-button" disabled={restaurant.phase!=='planning'} title="Arrange tables between weeks" onClick={()=>setArranging(true)}>Arrange tables</button><button className="mc-button" aria-pressed={detail==='person'} onClick={()=>setDetail(d=>d==='person'?'room':'person')}>Character view</button>{!prototypeScenery&&<button className="mc-button" aria-pressed={detail==='street'} onClick={()=>setDetail(d=>d==='street'?'room':'street')}>Street view</button>}<button className="mc-button" aria-pressed={cutaway} onClick={()=>setCutaway(v=>!v)}>{cutaway?'Show full room':'Cutaway view'}</button></>}
      <select className="mc-button" aria-label="Graphics quality" value={fast?'fast':'detailed'} onChange={e=>setFast(e.target.value==='fast')}><option value="detailed">Graphics: Detailed</option><option value="fast">Graphics: Fast</option></select>
      {renderSurface&&<select className="mc-button" aria-label="Picture look" value={look} onChange={e=>setLook(savedLook(e.target.value))}>{Object.entries(PICTURE_LOOKS).map(([id,name])=><option key={id} value={id}>Look: {name}</option>)}</select>}
      <button className="mc-button" aria-pressed={reducedMotion} onClick={()=>setReducedMotion(v=>!v)}>Reduced motion: {reducedMotion?'On':'Off'}</button>
      <button className="mc-button" aria-pressed={meter} onClick={()=>{setMeter(v=>!v);setFrameStats(null);}}>Performance</button><button className="mc-button" onClick={onReport}>District P&L · this week</button>
      {!district.market&&<button className="mc-button world-testing" aria-label={testing?'Add test funds':'Unlock all businesses for testing'} title="Unlock all properties and recipes, and top up each business to $25,000. Existing progress and loans stay intact." onClick={onTestUnlock}>{testing?'Testing · top up funds':'Testing · unlock all'}</button>}
      </div></details>
      <button className="world-interface-toggle mc-button" aria-pressed={cleanView} onClick={()=>setCleanView(v=>!v)}>{cleanView?<Eye size={15} aria-hidden="true"/>:<EyeOff size={15} aria-hidden="true"/>}{cleanView?'Show interface':'Hide interface'}</button>
    </div>
    {meter&&<output aria-label="Live frame performance" style={{position:'absolute',right:'var(--hud-edge)',bottom:'calc(var(--hud-tools-bottom) + 100px)',zIndex:25,padding:10,borderRadius:8,background:'#0f1740e6',color:'#f3f5ff',fontSize:12}}>{renderSurface?(externalFrameStats?`${externalFrameStats.fps.toFixed(1)} FPS  |  95% frames under ${externalFrameStats.p95.toFixed(1)} ms  |  ${externalFrameStats.samples} samples`:'Measuring Unity frames…'):frameStats?`${frameStats.fps.toFixed(1)} FPS · 95% frames under ${frameStats.p95.toFixed(1)} ms · ${frameStats.draws} draw calls · ${frameStats.triangles.toLocaleString()} triangles · ${frameStats.samples} samples`:'Measuring…'}</output>}
    {arranging&&restaurant&&<TableLayoutEditor state={restaurant} floor={roof?1:0} onSave={actions.setTableLayout} onClose={()=>setArranging(false)}/>}
    {renderSurface?renderSurface({floor:restaurant?(roof?1:0):floor,detail,area,cutaway,revision,fast,meter,look},showNeighborhood):<Suspense fallback={null}><ClassicCity3D state={state} restaurants={restaurants} district={district} actions={actions} focus={focus} selected={selected} onSelect={onSelect} onInteract={onInteract} isolatedInterior={isolatedInterior} prototypeScenery={prototypeScenery} revision={revision} fast={fast} cutaway={cutaway} detail={detail} floor={floor} area={area} meter={meter} reducedMotion={reducedMotion} p={p} restaurant={restaurant} exterior={exterior} placement={placement} isNight={isNight} daylight={daylight} hours={hours} weather={weather} motion={motion} animationSpeed={animationSpeed} onSample={setFrameStats}/></Suspense>}
  </div>;
}
