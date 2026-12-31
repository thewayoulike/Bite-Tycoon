import {StartScreen} from './components/StartScreen';
import {PropertyMarket} from './empire/PropertyMarketPanel';
import {InteriorSetup} from './empire/InteriorSetup';
import {changeSandboxInterior} from './empire/interiorStyles';
import {LAND_PLOTS,siteOffer} from './empire/propertyMarket';
import {restaurantStockViews} from './inventory/restaurantStockroom';
import React, { Suspense, lazy, useState, useEffect, useRef } from 'react';
import {CareerDesk} from './career/CareerDesk';
import {settings,changeSettings,canChangeWeekLength} from './career/settings';
import {resetSaveSlots} from './empire/saveSlots';
import {newGame} from './empire/newGame';
import { useGameLoop, GameOptions } from './hooks/useGameLoop';
import {
  ChefHat, Utensils, DollarSign, Users, ArrowUpCircle,
  BookOpen, Package, TrendingUp, Beaker, AlertTriangle,
  Sparkles, Layers, CheckCircle2, UserCheck, Eraser, Info, Building2,
  Play, Pause, Volume2, VolumeX, BriefcaseBusiness, ArrowUpRight, Sun, Moon
} from 'lucide-react';
import { motion, AnimatePresence } from 'motion/react';
import { GameWorld3D } from './components/GameWorld3D';
import {RestaurantShift,lowStockIngredients} from './components/RestaurantShift';
import {ManagementWindow,GameIcon,managementMenu,screenIcon,type ManagementScreen} from './components/ManagementWindow';
import {RestaurantManagerStatus} from './components/RestaurantManagerStatus';
import {BusinessInventory} from './empire/BusinessInventory';
import {BusinessPurchasing} from './empire/BusinessPurchasing';
import { activeRecipes, nextMilestone, shiftLabel } from './gameplay';
import { soundEngine } from './utils/audio';
import {changeBusiness,propertyById} from './prototype/expansionModel';
import type {VenueInteraction} from './prototype/BusinessInterior';
import {operateVenue} from './empire/venueSimulation';
import {VenueHUD} from './empire/VenueHUD';
import {worldTime} from './empire/worldTime';
import {RestaurantTypePicker} from './components/RestaurantTypePicker';
import {RestaurantProgression} from './components/RestaurantProgression';
import {RestaurantServiceControls} from './components/RestaurantServiceControls';
import {restaurantCatalog,RestaurantType} from './data/restaurantCatalogs';
import {CashForecastContext} from './components/CashForecast';
import {protectedObligations} from './empire/cashProtection';
import {INGREDIENTS} from './data/recipes';
import {weeklyWages as forecastWages} from './gameplay';
import {menuUsage} from './restaurantMenu';
import {restaurantStockPlan} from './restaurantPurchasing';
import {isOpeningRestaurant,restaurantPantryIds} from './restaurantTypes';
import {restaurantLevel,restaurantMenuLimit} from './restaurantProgression';
import {businessFinance} from './empire/empire';
import {districtAlerts} from './empire/districtAlerts';
import {WorldPropertyPanel,WorldWeekReport} from './empire/WorldPropertyPanel';
import type {ManagementTab,RestaurantSection} from './prototype/BusinessManagement';
import './graphics/gameLook.css';
import './graphics/nightHud.css';
import './graphics/managementConsole.css';
import './graphics/planningWindows.css';

const ResearchLabModal = lazy(() => import('./components/ResearchLabModal').then(m => ({ default: m.ResearchLabModal })));
const InventoryModal = lazy(() => import('./components/InventoryModal').then(m => ({ default: m.InventoryModal })));
const RecipesModal = lazy(() => import('./components/RecipesModal').then(m => ({ default: m.RecipesModal })));
const FinancialReport = lazy(() => import('./empire/FinancialReport').then(m => ({ default: m.FinancialReport })));
const AnalysisModal = lazy(() => import('./components/AnalysisModal').then(m => ({ default: m.AnalysisModal })));
const UpgradesModal = lazy(() => import('./components/UpgradesModal').then(m => ({ default: m.UpgradesModal })));

/** Saved links and the proposal page use these older ids for two of the shared screens. */
const MENU_ID:Partial<Record<ManagementScreen,string>>={prices:'recipes',financials:'stats'};
const TAB_SCREEN:Record<string,ManagementScreen>={recipes:'prices',stats:'financials'};

const originalWarn = console.warn;
console.warn = (...args) => {
  if (args[0] && typeof args[0] === 'string' && args[0].includes('THREE.Clock: This module has been deprecated')) return;
  originalWarn(...args);
};

export type ProposalNavigation={propertyId:string;screen:string;request:number;floor:number;restaurantProfiles?:Record<string,{name:string;ingredientIds:string[];signatureIds:string[]}>};
export default function App({gameOptions,WorldComponent=GameWorld3D,prototype=false,proposal,startScreen}:{gameOptions?:GameOptions;WorldComponent?:typeof GameWorld3D;prototype?:boolean;proposal?:ProposalNavigation;startScreen?:{onNewCareer?:()=>void;sandboxHref?:string;savedGamesHref?:string;newCareerMessage?:string}}={}) {
  const [gamePhase, setGamePhase] = useState<'menu' | 'playing'>(prototype?'playing':'menu');
  const { state, actions, empire, district, saveError, saveKept, watching } = useGameLoop(gamePhase==='playing',gameOptions);
  const [showDesk,setShowDesk]=useState(false);
  const firstOpening=useRef(!Object.keys(district.businesses).length);
  const [showMarket,setShowMarket]=useState<string|null>(null);
  const [firstMarketHidden,setFirstMarketHidden]=useState(false);
  const firstAcquisition=!!district.market&&!Object.keys(district.businesses).length;
  const [deskPane,setDeskPane]=useState<'guide'|'storage'>('guide');
  const [activeTab, setActiveTab] = useState<'restaurant' | 'operations' | 'staff' | 'upgrades' | 'recipes' | 'inventory' | 'stats' | 'analysis' | 'lab'>('restaurant');
  const [focusedProperty,setFocusedProperty]=useState<string|null>(prototype||!Object.keys(district.businesses).length?null:empire.activeRestaurantId);
  const [selectedProperty,setSelectedProperty]=useState<string|null>(null);
  const [propertyTab,setPropertyTab]=useState<ManagementTab>('run');
  const [selectedUnit,setSelectedUnit]=useState<number|undefined>();
  const [showDistrictReport,setShowDistrictReport]=useState(false);
  const [insideVenue,setInsideVenue]=useState<string|null>(null);
  const [outside,setOutside]=useState(false);
  const [showWelcome, setShowWelcome] = useState(!prototype&&!district.market&&state.week===1&&state.stats.customersServed===0&&Object.keys(empire.restaurants).length===1);
  const [isMuted, setIsMuted] = useState(!soundEngine.enabled);
  const headerRef=useRef<HTMLElement|null>(null);
  const dockRef=useRef<HTMLDivElement|null>(null);
  const [hudBottom,setHudBottom]=useState(96);
  const [dockHeight,setDockHeight]=useState(64);
  const [openingType,setOpeningType]=useState<RestaurantType>('diner');

  useEffect(()=>{
    if(gamePhase!=='playing'||!headerRef.current)return;
    const header=headerRef.current;
    const observer=new ResizeObserver(()=>{
      setHudBottom(header.getBoundingClientRect().bottom-(header.closest('.game-ui')?.getBoundingClientRect().top??0)+12);
      setDockHeight(dockRef.current?.getBoundingClientRect().height??0);
    });
    observer.observe(header);
    if(dockRef.current)observer.observe(dockRef.current);
    return ()=>observer.disconnect();
  },[gamePhase,firstAcquisition,!!focusedProperty]);

  useEffect(() => {
    const onKey = (event: KeyboardEvent) => {
      if (event.key === 'Escape') {setShowDesk(false);setActiveTab('restaurant');setSelectedProperty(null);setShowDistrictReport(false);}
    };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, []);

  const currentWeek = district.week;
  const worldProgress=Math.max(Object.keys(empire.restaurants).length?0:empire.clock?.time??0,...Object.values(empire.restaurants).filter(r=>r.week===district.week).map(r=>r.time));
  const clock=worldTime(worldProgress);
  const milestone = nextMilestone(state);
  const payroll = state.pendingPayroll[0];
  const dayOfWeek = clock.day;
  const allPlanning=canChangeWeekLength(empire);
  const shownId=focusedProperty??empire.activeRestaurantId;
  const shownProperty=propertyById(shownId,district.businesses[shownId])!;
  const businessName=shownProperty.name;
  const weekSales=empire.restaurants[shownId]?state.weekStats.revenue:district.businesses[shownId]?.venue?.week.revenue??0;
  const proposedRestaurant=(prototype?proposal?.restaurantProfiles?.[empire.activeRestaurantId]:undefined)??(state.restaurantType?restaurantCatalog(state.restaurantType):undefined);
  const needsOpeningType=!prototype&&!district.market&&isOpeningRestaurant(state);
  const focusedRestaurant=!!focusedProperty&&!!empire.restaurants[focusedProperty];
  const nonFood=!!district.businesses[shownId]&&!empire.restaurants[shownId];
  const crossAlerts=districtAlerts({...empire,district},focusedProperty);
  const topAlert=crossAlerts[0];
  const overview=()=>{setFocusedProperty(null);setSelectedProperty(null);setActiveTab('restaurant');setInsideVenue(null);};
  const locateSite=(id:string)=>{overview();setSelectedProperty(id);setShowMarket(null);setFirstMarketHidden(true);};
  const selectBuilding=(id:string)=>{
    if(district.market&&(id.startsWith('plot-')||!district.businesses[id])){setShowMarket(id);return;}
    setSelectedProperty(id);setPropertyTab('run');setActiveTab('restaurant');setInsideVenue(null);
    setFocusedProperty(district.businesses[id]?id:null);
    if(empire.restaurants[id])actions.enterRestaurant(id);
  };
  const enterBuilding=(id:string,section:RestaurantSection='restaurant')=>{
    setFocusedProperty(id);setShowMarket(null);setSelectedProperty(null);
    if(['restaurant','cafe'].includes(propertyById(id)!.kind)){
      actions.enterRestaurant(id);setActiveTab(section);setSelectedProperty(null);
    }else{setSelectedProperty(null);setPropertyTab('run');setInsideVenue(id);setActiveTab(section==='inventory'?'inventory':'restaurant');}
  };
  useEffect(()=>{if(firstOpening.current&&!firstAcquisition){firstOpening.current=false;enterBuilding(empire.activeRestaurantId);setShowWelcome(false);setDeskPane('guide');setShowDesk(true);}},[firstAcquisition,empire.activeRestaurantId]);
  const interactWithVenue=(action:VenueInteraction,detail?:number)=>{
    if(!focusedProperty)return;
    const child=detail!==undefined?district.businesses[focusedProperty]?.venue?.units[detail]?.ownerCompany:undefined;
    if(action==='prices'&&child){enterBuilding(child);return;}
    setSelectedUnit(action==='prices'?detail:undefined);
    if(action==='inventory'){enterBuilding(focusedProperty,'inventory');return;}
    if(action==='serve'||action==='clean'){
      actions.updateDistrict(s=>operateVenue(s,focusedProperty,action,detail));
    }else if(action==='care'){
      actions.updateDistrict(s=>changeBusiness(s,focusedProperty,action));
    }else{
      setInsideVenue(focusedProperty);setSelectedProperty(focusedProperty);setPropertyTab(action);
    }
  };
  const navigate=(id:string)=>{
    setSelectedUnit(undefined);
    if(id==='district'){overview();return;}
    if(id==='loans'){
      setFocusedProperty(shownId);setActiveTab('restaurant');setSelectedProperty(shownId);setPropertyTab('finance');return;
    }
    if(nonFood){
      setFocusedProperty(shownId);
      if(id==='inventory'){enterBuilding(shownId,'inventory');return;}
      setActiveTab('restaurant');
      setInsideVenue(shownId);setSelectedProperty(shownId);setPropertyTab(id==='bookings'||id==='staff'||id==='upgrades'?id:id==='stats'?'reports':id==='recipes'?'prices':'run');
      return;
    }
    setFocusedProperty(empire.activeRestaurantId);setSelectedProperty(null);
    setActiveTab(activeTab===id?'restaurant':id as typeof activeTab);
  };

  // The isolated proposal can jump to real screens without duplicating their UI.
  useEffect(()=>{
    if(!prototype||!proposal)return;
    const {propertyId:id,screen}=proposal;
    if(screen==='district'){overview();return;}
    if(!district.businesses[id])return;
    setFocusedProperty(id);setSelectedUnit(undefined);setShowDistrictReport(false);
    const inside=screen==='inside'||screen==='exterior';
    if(empire.restaurants[id]){
      actions.enterRestaurant(id);setSelectedProperty(screen==='loans'?id:null);
      setPropertyTab('finance');setInsideVenue(null);
      setActiveTab(inside||screen==='loans'?'restaurant':(screen==='upgrades'?'staff':screen==='layouts'?'upgrades':screen) as RestaurantSection);
    }else{
      setInsideVenue(id);setActiveTab(screen==='inventory'?'inventory':'restaurant');
      setSelectedProperty(inside||screen==='inventory'?null:id);
      setPropertyTab(({recipes:'prices',upgrades:'staff',layouts:'upgrades',stats:'reports',bookings:'bookings',loans:'finance'} as Record<string,ManagementTab>)[screen]??'run');
    }
  },[prototype,proposal?.request,proposal?.propertyId,proposal?.screen]);

  // Calculate table occupancy
  const occupiedTables = state.tables.filter(t => t.customerId !== null).length;

  const purchasingTargets=restaurantStockPlan(state).ingredients;
  const lowStockCount = lowStockIngredients(state);

  if (gamePhase === 'menu') {
    return <StartScreen firstAcquisition={firstAcquisition} needsOpeningType={needsOpeningType} week={district.week} businesses={Object.keys(district.businesses).length} cash={district.market?.ownerCash??0} sandbox={!!empire.testingUnlocked} muted={isMuted} weekMinutes={settings(empire).weekMinutes} canChangeWeekLength={allPlanning} onToggleMute={()=>setIsMuted(soundEngine.toggleMute())} onWeekLengthChange={minutes=>actions.updateEmpire(e=>changeSettings(e,{weekMinutes:minutes}))} onNewCareer={()=>{resetSaveSlots(localStorage,['fast-track'],id=>JSON.stringify(newGame(id)));window.location.assign('/?mode=fast-track');}} onPlay={()=>{if(needsOpeningType)actions.chooseRestaurantType(openingType);setGamePhase('playing');}} {...startScreen}>
      {needsOpeningType&&<RestaurantTypePicker value={openingType} onChange={setOpeningType} id="starting-restaurant-type"/>}
    </StartScreen>;
  }

  if(firstAcquisition)return <div className="game-ui w-screen h-dvh relative bg-stone-900"><WorldComponent state={state} worldProgress={0} restaurants={{}} district={district} actions={actions} focus={null} selected={selectedProperty} onSelect={id=>{setShowMarket(id);setFirstMarketHidden(false);}} onOverview={()=>setSelectedProperty(null)} onInteract={()=>{}} testing={false} onTestUnlock={()=>{}} onReport={()=>{}}/>{!firstMarketHidden?<PropertyMarket key={showMarket??'first'} state={district} restaurants={{}} onChange={actions.updateDistrict} onEnter={enterBuilding} onClose={()=>setFirstMarketHidden(true)} onLocate={locateSite} initialId={showMarket??undefined}/>:<div className="market-first-guide"><strong>Choose how to open your first business</strong><p>Blue: empty shops to lease · Gold: operating businesses for sale · Green: land</p><button className="mc-button" onClick={()=>setFirstMarketHidden(false)}>Open property market · $250,000</button></div>}{gameOptions?.persist===false&&<div className="market-preview-note">Preview · changes are not saved</div>}</div>;

  return (
    <div className="game-ui w-screen h-dvh overflow-hidden font-sans select-none relative bg-stone-900" style={{'--world-hud-bottom':`${hudBottom}px`,'--hud-dock-height':`${dockHeight}px`} as React.CSSProperties}>
      {showMarket&&district.market&&<PropertyMarket key={showMarket} initialId={showMarket==='market'?undefined:showMarket} state={district} restaurants={empire.restaurants} onChange={actions.updateDistrict} onEnter={id=>{enterBuilding(id);setDeskPane('guide');setShowDesk(true);}} onClose={()=>setShowMarket(null)} onLocate={locateSite}/>}
      {gameOptions?.persist===false&&!proposal&&<div className="market-preview-note">Preview · changes are not saved</div>}
      {showDesk&&<CareerDesk onMarket={district.market?()=>{setShowDesk(false);setShowMarket('market');}:undefined} initialPane={deskPane} empire={{...empire,district}} id={shownId} onChange={actions.updateEmpire} onEnter={id=>enterBuilding(id)} onClose={()=>setShowDesk(false)}/>}
      {/* 3D Canvas Viewport */}
      <div className="absolute inset-0 z-0">
        <WorldComponent state={state} worldProgress={worldProgress} restaurants={empire.restaurants} district={district} actions={actions} focus={focusedProperty} selected={selectedProperty} onSelect={selectBuilding} onOverview={overview} onOutside={setOutside} onInteract={interactWithVenue} testing={!!empire.testingUnlocked} onTestUnlock={()=>{actions.unlockTestDistrict();setShowWelcome(false);overview();}} onReport={()=>setShowDistrictReport(true)} viewRequest={prototype&&proposal?{request:proposal.request,floor:proposal.floor,detail:proposal.screen==='exterior'?'exterior':'room'}:undefined}/>
      </div>

      {/* The playing screen: name, clock and cash along the top, one picture button for each screen along the bottom. */}
      <div className="game-overlay">
        <header ref={headerRef} className="game-topbar">
          <div className="hud-business">
            <h1 title={businessName}>{focusedProperty?businessName:'Your city'}</h1>
            <p>{!focusedProperty?`${Object.keys(district.businesses).length} ${Object.keys(district.businesses).length===1?'business':'businesses'} open`:nonFood?(shownProperty.kind==='shop'?`Level ${district.businesses[shownId].retail?.store?.level??1}, ${district.businesses[shownId].retail?.shelves.length??0} products on sale`:`${district.businesses[shownId].venue?.units.length || shownProperty.capacity} ${shownProperty.kind==='plaza'?'shops':shownProperty.unit}`):`${occupiedTables} of ${state.tables.length} tables busy`}</p>
          </div>

          <div className="hud-clock">
            <div className="hud-dial" style={{'--week':`${worldProgress}%`} as React.CSSProperties} role="progressbar" aria-label="Week progress" aria-valuenow={Math.round(worldProgress)} aria-valuemin={0} aria-valuemax={100}>
              <strong>{clock.label}</strong><span>{clock.isNight?<Moon size={12} aria-hidden="true"/>:<Sun size={12} aria-hidden="true"/>}Day {dayOfWeek}</span>
            </div>
            <div>
              <div className="hud-speed" role="group" aria-label="Game speed">
                <button onClick={()=>actions.setGameSpeed(0)} aria-pressed={state.gameSpeed===0} aria-label="Pause game" title="Pause"><Pause size={17} fill="currentColor" strokeWidth={0} aria-hidden="true"/></button>
                {([1,2,5] as const).map(speed=><button key={speed} onClick={()=>actions.setGameSpeed(speed)} aria-pressed={state.gameSpeed===speed} title={`${speed} times speed`}>{speed}×</button>)}
                <button onClick={()=>setIsMuted(soundEngine.toggleMute())} aria-label={isMuted?'Unmute audio':'Mute audio'} title={isMuted?'Turn sound on':'Turn sound off'}>{isMuted?<VolumeX size={18} aria-hidden="true"/>:<Volume2 size={18} aria-hidden="true"/>}</button>
              </div>
              <span className="hud-week">Week {currentWeek}</span>
            </div>
          </div>

          <div className="hud-cash" title={`${businessName} cash only`}>
            <strong>${(district.businesses[shownId]?.cash??state.money).toLocaleString(undefined,{maximumFractionDigits:0})}</strong>
            <span>{focusedProperty?`$${weekSales.toLocaleString(undefined,{maximumFractionDigits:0})} sales this week`:`${businessName} cash`}</span>
          </div>
        </header>
        {topAlert&&<button className="hud-alert" onClick={()=>enterBuilding(topAlert.businessId,topAlert.section==='inventory'?'inventory':'restaurant')} title={`Go to ${topAlert.businessName}`}><AlertTriangle size={16} aria-hidden="true"/><span><strong>{topAlert.businessName}</strong>{topAlert.message}</span></button>}

        <div ref={dockRef} className="game-dock">
          <nav aria-label="Business management" className="game-dock-panel">
            {/* One business's screens show only while that business is open, never over the city map. */}
            {(focusedProperty?[{id:'district',label:'Neighborhood',short:'City',icon:<GameIcon name="district"/>,badge:null as string|null},...(outside?[]:managementMenu(shownProperty)).map(item=>({
              id:MENU_ID[item.screen]??item.screen,label:item.label,short:item.short,icon:screenIcon(item.screen,!nonFood),
              badge:nonFood?null:item.screen==='inventory'&&lowStockCount>0?`${lowStockCount}`:item.screen==='lab'&&state.money>=2500?'★':null,
            }))]:[]).map((tab) => {
              const panelNavId={run:'operations',prices:'recipes',bookings:'bookings',staff:'staff',inventory:'inventory',upgrades:'upgrades',reports:'stats',finance:'loans'}[propertyTab];
              const isActive=tab.id!=='district'&&(selectedProperty===shownId?tab.id===panelNavId:activeTab===tab.id);
              return <button key={tab.id} aria-label={tab.label} aria-pressed={isActive} title={tab.label} onClick={()=>navigate(tab.id)}>{tab.icon}<span>{tab.short}</span>{tab.badge&&<b className="hud-nav-badge" title={tab.id==='inventory'?`${tab.badge} ingredients running low`:'You can afford new research'}>{tab.badge}</b>}</button>;
            })}
            {district.market&&<button aria-label="Property market" title={`Property market · level ${district.market.level}`} onClick={()=>setShowMarket('market')}><GameIcon name="market"/><span>Market</span></button>}
            <button aria-label="Business desk" title="Plans, people and business settings" onClick={()=>{setDeskPane('guide');setShowDesk(true);}}><GameIcon name="desk"/><span>Desk</span></button>
          </nav>
          <button
            onClick={() => focusedRestaurant?actions.toggleRestaurantState():actions.startEmpireWeek()}
            disabled={focusedRestaurant?(state.phase === "closing"||(state.phase==='planning'&&!allPlanning)):!allPlanning}
            className="hud-service-button"
          >{!focusedRestaurant?(allPlanning?`Start week ${district.week}`:'Week running'):state.phase==='planning'?(allPlanning?`Start week ${state.week}`:'Others finishing'):state.phase==='closing'?'Last orders':state.isRestaurantOpen?'Stop guests':'Let guests in'}</button>
        </div>
      </div>

      {focusedRestaurant&&!outside&&!selectedProperty&&<details className="shift-dashboard">
        <summary><span>Next goal</span><strong>{milestone.text}</strong>{milestone.target>1&&<i role="progressbar" aria-label="Goal progress" aria-valuenow={milestone.current} aria-valuemin={0} aria-valuemax={milestone.target}><b style={{width:`${Math.min(100,milestone.current/milestone.target*100)}%`}}/></i>}</summary>
        <div className="shift-details"><p>{shiftLabel(state)}</p><p>{state.phase === 'planning' ? `${settings(empire).weekMinutes} minutes of service per week at 1×` : `Week ${state.week} · Day ${dayOfWeek}`}</p>
        <button onClick={() => setActiveTab(/waiter|cleaner|manager/i.test(milestone.text)?'staff':'upgrades')}>{milestone.target>1?`${milestone.current} of ${milestone.target} so far. `:''}Show me how</button>
        {payroll && <p className="text-xs text-stone-600 mt-1">Wages owed: ${payroll.amount.toFixed(2)} · paid after Day 3, Week {payroll.dueWeek}</p>}
        <p className="text-xs text-stone-500 mt-1">{Object.keys(empire.district.businesses).length} business{Object.keys(empire.district.businesses).length===1?'':'es'} · cash stays with {businessName} · {gameOptions?.persist===false?'sample session · not saved':watching?'another tab is playing this save':saveError?'saving unavailable':saveKept?'previous save kept · this session is stored separately':'autosaved'}</p>
        </div>
      </details>}

      {!focusedProperty&&!selectedProperty&&<div className="world-context"><strong>{focusedProperty?`${businessName} · inside`:'Your neighborhood · click a building'}</strong><p>{district.market?`${LAND_PLOTS.filter(p=>!district.market!.parcels[p.id]&&siteOffer(p,district.market!.listingSeed,district.week).mode!=='scenery').length} commercial sites available. Green: vacant land. Blue: empty units to lease. Gold: operating businesses to buy.`:nonFood?'Click visitors or service areas to work here. Staff, stock, and finances are in the bottom bar.':empire.testingUnlocked?'Testing mode · all 7 properties unlocked · separate accounts':'Select a property to buy, rent, or run it.'}</p>{district.notice.startsWith('Finish this week')&&<p role="status">{district.notice}</p>}</div>}
      {nonFood&&focusedProperty&&!outside&&!selectedProperty&&<VenueHUD p={shownProperty} b={district.businesses[shownId]} onAction={interactWithVenue}/>}
      {selectedProperty&&propertyById(selectedProperty)&&<WorldPropertyPanel key={'property-'+selectedProperty} id={selectedProperty} state={district} restaurants={empire.restaurants} onChange={actions.updateDistrict} onEnter={enterBuilding} onClose={()=>setSelectedProperty(null)} initialTab={propertyTab} selectedUnit={selectedUnit} inside={insideVenue===selectedProperty}/>}
      {showDistrictReport&&<WorldWeekReport state={district} restaurants={empire.restaurants} onClose={()=>setShowDistrictReport(false)}/>}

      {/* Onboarding / Welcome Modal */}
      <AnimatePresence>
        {showWelcome && gamePhase === 'playing' && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="absolute inset-0 z-[60] bg-black/70 backdrop-blur-sm flex items-center justify-center p-4 pointer-events-auto"
          >
            <motion.div
              initial={{ scale: 0.9, y: 20 }}
              animate={{ scale: 1, y: 0 }}
              exit={{ scale: 0.9, y: 20 }}
              className="mc-panel w-full max-w-lg max-h-[90dvh] overflow-y-auto p-6 flex flex-col font-mono text-center items-center gap-4 shadow-2xl"
            >
              <div className="w-14 h-14 mc-slot flex items-center justify-center text-3xl bg-[#475569]">
                👨‍🍳
              </div>

              <h2 className="text-2xl md:text-3xl font-black text-[#2b2b2b] uppercase tracking-wider border-b-4 border-[#8b8b8b] pb-2 w-full">
                Welcome to Business Simulator!
              </h2>

              <p className="text-xs font-bold text-[#555555] uppercase tracking-wide">
                Your first week is ready. Your restaurant is <span className="text-[#ef4444] font-black">CLOSED</span> while you plan.
              </p>

              <div className="mc-inner-panel p-4 w-full text-left space-y-2.5 text-xs font-bold text-[#2b2b2b] uppercase tracking-wide bg-[#f8fafc]">
                <p className="font-black text-[#1565c0]">Your first goal: serve 6 guests</p>
                <div className="space-y-1.5 text-[11px] text-[#475569]">
                  <div className="flex items-center gap-2">
                    <span className="w-5 h-5 mc-slot bg-[#334155] text-white flex items-center justify-center text-[10px] font-black">1</span>
                    <span><strong>Your kitchen is ready:</strong> You have {state.tables.length} tables and {state.activeMenu.length} active dishes. Start Week 1 when ready.</span>
                  </div>
                  <div className="flex items-center gap-2">
                    <span className="w-5 h-5 mc-slot bg-[#334155] text-white flex items-center justify-center text-[10px] font-black">2</span>
                    <span><strong>Run the floor:</strong> Take orders, serve completed tables, and click dirty tables to clean them.</span>
                  </div>
                  <div className="flex items-center gap-2">
                    <span className="w-5 h-5 mc-slot bg-[#334155] text-white flex items-center justify-center text-[10px] font-black">3</span>
                    <span><strong>Earn your first helper:</strong> Serve 6 guests to unlock a waiter. Your specialty sets the busy hours; check Staff &amp; Shop to plan service.</span>
                  </div>
                </div>
              </div>

              <p className="text-[10px] font-black text-[#64748b] uppercase">
                Review weekly results in Financials, then use Start Week when you are ready. Wages are paid three game days after the week ends.
              </p>

              <button
                onClick={() => setShowWelcome(false)}
                className="mt-1 px-8 py-3 mc-button-green font-black text-lg w-full tracking-wider shadow"
              >
                PLAN MY RESTAURANT
              </button>
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Main Feature Modals Overlay */}
      <AnimatePresence>
        {activeTab !== 'restaurant' && (
          <ManagementWindow key="management" p={shownProperty} b={district.businesses[nonFood?shownId:empire.activeRestaurantId]} screen={TAB_SCREEN[activeTab]??activeTab as ManagementScreen} cash={nonFood?district.businesses[shownId].cash:state.money} onClose={() => setActiveTab('restaurant')}>
              <CashForecastContext.Provider value={{cash:state.money,protectedCash:protectedObligations(propertyById(empire.activeRestaurantId)!,district.businesses[empire.activeRestaurantId],district,state).total+state.manager.reserve,stock:Object.entries(purchasingTargets).reduce((n,[id,t])=>n+Math.max(0,t.target-(state.inventory[id]??0))*(INGREDIENTS[id]?.cost??0),0),weeklyWages:forecastWages(state.staff)}}>
                <Suspense fallback={<div className="p-6 text-center text-xs font-bold opacity-70">Loading panel…</div>}>
                {activeTab === 'lab' && (
                  <ResearchLabModal
                    money={state.money}
                    existingRecipesCount={state.recipes.length}
                    researchActiveCount={menuUsage(state).research}
                    onOpenMenu={()=>setActiveTab('recipes')}
                    onPayResearchCost={actions.payResearchCost}
                    onAddCustomRecipe={actions.addCustomRecipe}
                  />
                )}

                {activeTab==='inventory'&&<button className="mc-button" onClick={()=>{setDeskPane('storage');setActiveTab(null);setShowDesk(true);}}>Enter stockroom & build storage</button>}
                {activeTab === 'inventory' && !nonFood && (
                  <><RestaurantManagerStatus state={state}/>
                  <InventoryModal
                    key={empire.activeRestaurantId}
                    stockroom={state.stockroom?{room:state.stockroom,views:restaurantStockViews(state),onOrder:actions.orderStock,onRule:actions.setStockRule}:undefined}
                    restaurantPantry={proposedRestaurant?{name:proposedRestaurant.name,ingredientIds:restaurantPantryIds(state)??[...new Set([...proposedRestaurant.ingredientIds,...state.recipes.flatMap(recipe=>Object.keys(recipe.ingredients))])]}:undefined}
                    inventory={state.inventory}
                    inventoryBatches={state.inventoryBatches}
                    stockTargets={purchasingTargets}
                    money={state.money}
                    unlockedRecipes={activeRecipes(state)}
                    onBuyIngredient={actions.buyIngredient}
                  />
                  </>
                )}

                {activeTab === 'inventory' && nonFood && (
                  <>
                    <BusinessInventory key={shownId} district={district} p={shownProperty} b={district.businesses[shownId]} onChange={actions.updateDistrict}/>
                    <BusinessPurchasing district={district} p={shownProperty} b={district.businesses[shownId]} onChange={actions.updateDistrict}/>
                  </>
                )}

                {activeTab === 'recipes' && (
                  <>
                  {!prototype&&<div className="flex flex-wrap items-center justify-between gap-2 mb-3"><span>{state.restaurantType?`Level ${restaurantLevel(state)} · ${restaurantMenuLimit(state)} type slots + 10 research slots`:'Choose a restaurant type to start its level progression'}</span><button className="mc-button px-3 py-2" onClick={()=>setActiveTab('upgrades')}>Restaurant type & levels</button></div>}
                  <RecipesModal
                    key={`${empire.activeRestaurantId}-${proposedRestaurant?.name??'original'}`}
                    recipes={state.recipes}
                    inventory={state.inventory}
                    money={state.money}
                    safeToSpend={Math.max(0, state.money - (state.cashProtection?.total ?? 0) - state.manager.reserve)}
                    onUnlockRecipe={actions.unlockRecipe}
                    onChangePrice={actions.changeRecipePrice}
                    activeMenu={state.activeMenu}
                    menuLimit={gameOptions?.menuLimit??restaurantMenuLimit(state)}
                    restaurantLevel={restaurantLevel(state)}
                    restaurantType={state.restaurantType}
                    weekItemSales={state.weekStats.itemsSold}
                    recommendations={proposedRestaurant?{name:'Signature dishes',ids:proposedRestaurant.signatureIds}:undefined}
                    catalogName={proposedRestaurant?.name}
                      hasManager={state.staff.hasManager}
                      manager={state.manager}
                    onToggleActive={actions.toggleActiveRecipe}
                  />
                  </>
                )}

                {activeTab === 'stats' && (
                  <FinancialReport p={propertyById(empire.activeRestaurantId,district.businesses[empire.activeRestaurantId])!} b={district.businesses[empire.activeRestaurantId]} state={district} restaurant={{state,account:businessFinance(empire,empire.activeRestaurantId)}}/>
                )}

                {activeTab === 'analysis' && (
                  <AnalysisModal
                    itemsSold={state.stats.itemsSold}
                    itemRevenues={state.stats.itemRevenues}
                    recipes={state.recipes}
                  />
                )}

                {activeTab === 'operations' && (
                  <div className="operations">
                    <RestaurantShift state={state} onOpen={setActiveTab}/>
                    {!prototype&&!state.restaurantType&&<RestaurantProgression key={empire.activeRestaurantId} id={empire.activeRestaurantId} state={state} onChoose={actions.chooseRestaurantType} onUpgrade={actions.upgradeRestaurant}/>}
                    {!prototype&&<RestaurantServiceControls state={state} onChange={actions.changeServicePlan} onBook={actions.bookBistroTable} onCancel={actions.cancelBistroBooking}/>}
                  </div>
                )}
                {activeTab === 'staff' && (
                  <UpgradesModal section="staff"
                    state={state}
                    onBuyUpgrade={actions.buyUpgrade}
                    onBuyLevelUpgrade={actions.buyLevelUpgrade}
                    onHireManager={actions.hireManager}
                    onUnlockApp={actions.unlockApp}
                    onUpdateManager={actions.updateManager}
                  />
                )}
                {activeTab === 'upgrades' && (
                  <>
                  {empire.testingUnlocked&&!nonFood&&<InteriorSetup kind={shownProperty.kind} method="sandbox" type={state.restaurantType} value={district.businesses[empire.activeRestaurantId]?.interiorStyle} onChange={style=>actions.updateEmpire(e=>changeSandboxInterior(e,empire.activeRestaurantId,style))}/>}
                  {!prototype&&<RestaurantProgression key={empire.activeRestaurantId} id={empire.activeRestaurantId} state={state} onChoose={actions.chooseRestaurantType} onUpgrade={actions.upgradeRestaurant}/>}
                  <UpgradesModal section="upgrades"
                    state={state}
                    onBuyUpgrade={actions.buyUpgrade}
                    onBuyLevelUpgrade={actions.buyLevelUpgrade}
                    onHireManager={actions.hireManager}
                    onUnlockApp={actions.unlockApp}
                    onUpdateManager={actions.updateManager}
                  />
                  </>
                )}
                </Suspense>
              </CashForecastContext.Provider>
          </ManagementWindow>
        )}
      </AnimatePresence>

      {/* Real-time Floating Notification Events */}
      <div className="hud-toasts" role="status">
        <AnimatePresence>
          {(state.floatingEvents || []).map((ev) => (
            <motion.div
              key={ev.id}
              initial={{ opacity: 0, x: 50, scale: 0.8 }}
              animate={{ opacity: 1, x: 0, scale: 1 }}
              exit={{ opacity: 0, y: -20, scale: 0.8 }}
              data-kind={ev.type}
            >
              <span>{ev.text}</span>
            </motion.div>
          ))}
        </AnimatePresence>
      </div>

    </div>
  );
}
