import {Suspense,lazy,useEffect,useMemo,useRef,useState} from 'react';
import {CoastalGround3D} from '../components/AirportAndCoast3D';
import {showPropertyLabel} from '../empire/propertyMarket';
import {OuterRoads3D} from '../components/OuterRoads3D';
import { Canvas, useFrame, useThree } from '@react-three/fiber';

const AirportAndCoast3D=lazy(()=>import('../components/AirportAndCoast3D').then(m=>({default:m.AirportAndCoast3D})));
import { Html, OrbitControls } from '@react-three/drei';
import * as THREE from 'three';
import {propertyById} from './expansionModel';
import {type MarketState} from '../empire/propertyMarket';
import { PROPERTIES, PUBLIC_GARDEN, Property, Business,createBusiness } from './expansionModel';
import {PlazaBuilding3D} from '../components/ShoppingPlaza3D';
import {BusinessContents3D} from './BusinessInterior';
import { ModelParts } from '../graphics/modelParts';
import { getSurfaceMaterial } from '../graphics/surfaceMaterials';
import { StylizedTree3D, RoundedCarBody3D } from '../components/StreetAssets3D';
import { OutdoorReflections3D } from '../components/OutdoorReflections3D';
import { PedestrianCrowd3D } from '../components/PedestrianCrowd3D';
import type {GameState} from '../hooks/useGameLoop';
import {RestaurantProperty3D} from '../components/RestaurantShell3D';
import {UrbanBuilding3D as Building} from '../components/UrbanBuilding3D';
import {StreetscapeDetails3D} from '../components/StreetscapeDetails3D';
import {NaturalSky3D} from '../components/NaturalSky3D';
import {CitySkyline3D} from '../components/CitySkyline3D';
import {CommercialPlots3D} from '../components/CommercialPlots3D';
import {NeighborhoodDistricts3D} from '../components/NeighborhoodDistricts3D';
import {CITY_AVENUES,CITY_CROSS_STREETS} from '../graphics/cityDistrictLayout';
import {advanceTrafficClock,evaluateLoopCarSpeed,registerLoopCar,unregisterLoopCar} from '../graphics/cityTraffic';
import {CITY_VIEWS,MAP_MOUSE_BUTTONS,MAP_TOUCHES,constrainCityPan} from '../graphics/cityNavigation';
import {CityRailway3D} from '../components/CityRailway3D';
import {IndustrialSmoke3D} from '../components/IndustrialSmoke3D';
import {CityRoadMaterial} from '../components/CityRoadMaterial';
import {CitySnowContext,SnowSurfaceMaterial} from '../components/SnowSurfaceMaterial';
import {interiorMaterial} from '../graphics/interiorMaterials';
import {cityCameraNear} from '../graphics/sceneryPerformance';

// Two lots share each long block; keep full-size playable interiors.
const AVENUES=CITY_AVENUES;
const CROSS_STREETS=CITY_CROSS_STREETS;
const BLOCK_COLUMNS=[-50,-25,0,25,50];
// Curb-anchored sidewalk centerlines keeping >= 0.9m clearance from all building walls and shop trim.
const routes: [number,number][][]=[[[8.55,-6],[8.55,28]], [[-16.05,-14],[-16.05,4]], [[32.85,-14],[32.85,4]], [[-58.95,-56],[-58.95,-17]], [[58.95,-55],[58.95,-18]], [[58.95,-4],[58.95,29]]];
function PublicGarden({labels=true,gameSpeed=1,isNight=false}:{labels?:boolean;gameSpeed?:number;isNight?:boolean}) {
  const b=useMemo(()=>createBusiness('owned'),[]);
  return <group position={PUBLIC_GARDEN.position}>
    <group position={[0,.13,0]} scale={.75}><BusinessContents3D p={PUBLIC_GARDEN} b={b} gameSpeed={gameSpeed} isNight={isNight}/></group>
    {labels&&<Html position={[0,5,0]} center zIndexRange={[3,0]} style={{pointerEvents:'none'}}><div className="map-pin"><span className="owned-dot"/>Willow Gardens<small>Public garden · open to everyone</small></div></Html>}
  </group>;
}
function Car({bounds=[-39,39,-64,64],offset=0,color='#597978',gameSpeed=1,isNight=false}:{bounds?:[number,number,number,number];offset?:number;color?:string;gameSpeed?:number;isNight?:boolean}){
  const ref=useRef<THREE.Group>(null),progress=useRef(offset),carId=useRef<number|null>(null);
  useEffect(()=>{
    const id=registerLoopCar(bounds[0],bounds[3],Math.PI/2);
    carId.current=id;
    return()=>{unregisterLoopCar(id);carId.current=null;};
  },[bounds]);
  useFrame((state,delta)=>{
    if(!ref.current)return;
    const clamped=Math.min(delta,.1);
    advanceTrafficClock(clamped,gameSpeed,Math.round(state.clock.elapsedTime*1000));
    const [left,right,back,front]=bounds,width=right-left,depth=front-back;
    const total=2*(width+depth);
    let d=((progress.current%total)+total)%total;
    const lengths=[width,depth,width,depth];let side=0;while(d>lengths[side]&&side<3){d-=lengths[side];side++;}
    const positions:[number,number,number][]=[[left+d,0,front],[right,0,front-d],[right-d,0,back],[left,0,back+d]];
    const heading=[Math.PI/2,Math.PI,-Math.PI/2,0][side];
    const [px,,pz]=positions[side];
    const scale=carId.current!==null?evaluateLoopCarSpeed(carId.current,px,pz,heading):1;
    progress.current+=clamped*gameSpeed*4*scale;
    ref.current.position.set(px,0,pz);ref.current.rotation.y=heading;
  });
  return <group ref={ref}><RoundedCarBody3D color={color} speed={27} gameSpeed={gameSpeed} isNight={isNight}/></group>;
}
function MapControls({revision}:{revision:number}){
  const controls=useRef<React.ElementRef<typeof OrbitControls>>(null),{camera}=useThree();
  useEffect(()=>{camera.position.set(...CITY_VIEWS.town.position);controls.current?.target.set(...CITY_VIEWS.town.target);controls.current?.update();},[revision,camera]);
  useFrame(()=>{if(controls.current){constrainCityPan(camera.position,controls.current.target);if(camera instanceof THREE.PerspectiveCamera){const near=Math.round(cityCameraNear(camera.position.distanceTo(controls.current.target))*10)/10;if(camera.near!==near){camera.near=near;camera.updateProjectionMatrix();}}}});
  return <OrbitControls ref={controls} mouseButtons={MAP_MOUSE_BUTTONS} touches={MAP_TOUCHES} screenSpacePanning={false} minDistance={12} maxDistance={580} minPolarAngle={.25} maxPolarAngle={1.25} enablePan/>;
}
function Roads({wet=0,snow=0}:{wet?:number;snow?:number}){
  const markings=useMemo(()=>{const m=new ModelParts();
    for(const z of CROSS_STREETS)for(let x=-60;x<=60;x+=5){
      if(AVENUES.some(c=>Math.abs(c-x)<5))continue;
      m.box([x,.036,z],[2.4,.015,.12],'#e5d8a6');
    }
    for(const x of AVENUES)for(let z=-60;z<=60;z+=5){
      if(CROSS_STREETS.some(c=>Math.abs(c-z)<5))continue;
      m.box([x,.038,z],[.12,.015,2.4],'#e5d8a6');
    }
    for(const x of AVENUES)for(const z of CROSS_STREETS)for(const side of [-1,1])for(let i=0;i<6;i++){
      if(Math.abs(x)===62.5||Math.abs(z+side*5)<65.75)m.box([x-2.6+i*.9,.045,z+side*5],[.5,.016,2],'#e4e5d9');
      if(z===-12.5||Math.abs(x+side*5)<65.75)m.box([x+side*5,.045,z-2.6+i*.9],[2,.016,.5],'#e4e5d9');
    }return m.finish();},[]);
  useEffect(()=>()=>markings.dispose(),[markings]);
  return <group>{AVENUES.map(x=><mesh key={'avenue'+x} position={[x,.0255,0]} rotation={[-Math.PI/2,0,0]} receiveShadow><planeGeometry args={[6.5,131.5]}/><CityRoadMaterial wet={wet} snow={snow}/></mesh>)}
    {CROSS_STREETS.map(z=><mesh key={'cross'+z} position={[0,.0255,z]} rotation={[-Math.PI/2,0,0]} receiveShadow><planeGeometry args={[131.5,6.5]}/><CityRoadMaterial wet={wet} snow={snow}/></mesh>)}
    <mesh geometry={markings}><meshStandardMaterial vertexColors roughness={.9}/></mesh>
  </group>;
}
function SharedBlocks(){
  const courtyard=useMemo(()=>{const m=new ModelParts();
    for(const x of BLOCK_COLUMNS)for(const z of [-37.5,12.5]){
      // Paved paths, planted edges and benches between the two addresses.
      m.box([x,.094,z],[12,.02,3.2],'#a8a298');
      for(const side of [-1,1]){
        m.box([x+side*3.8,.58,z+2.8],[2.4,.12,.65],'#977555');
        m.box([x+side*3.8,.88,z+3.05],[2.4,.6,.1],'#977555');
        for(const dx of [-.85,.85])m.box([x+side*3.8+dx,.3,z+2.8],[.08,.6,.55],'#42464a');
      }
    }return m.finish();},[]);
  useEffect(()=>()=>courtyard.dispose(),[courtyard]);
  return <group>{BLOCK_COLUMNS.flatMap(x=>[-37.5,12.5,50].map(z=><mesh key={x+':'+z} position={[x,.045,z]} receiveShadow><boxGeometry args={[18.5,.085,z===50?18.5:43.5]}/><SnowSurfaceMaterial vertexColors={false} map={interiorMaterial('stone','#bdb7a9',18.5/4,(z===50?18.5:43.5)/4).map}/></mesh>))}
    <mesh geometry={courtyard} receiveShadow><SnowSurfaceMaterial/></mesh>
  </group>;
}
export function ExpansionMap({selected,businesses,onSelect}:{selected:string;businesses:Record<string,Business>;onSelect:(id:string)=>void}) {
  const[revision,setRevision]=useState(0);
  return <><button className="map-reset" onClick={()=>setRevision(n=>n+1)}>Reset map</button><Canvas shadows={{type:THREE.PCFSoftShadowMap}} dpr={[1,1.5]} camera={{position:[48,28,78],fov:46,far:1000}}>
    <NaturalSky3D daylight={1} isNight={false}/><fog attach="fog" args={['#e1e5e5',360,900]}/>
    <hemisphereLight intensity={.9} color="#dce7f5" groundColor="#8e8277"/><directionalLight position={[-30,60,30]} intensity={2.7} castShadow shadow-mapSize={[2048,2048]} shadow-camera-left={-65} shadow-camera-right={65} shadow-camera-top={65} shadow-camera-bottom={-65} shadow-normalBias={.035} shadow-bias={-.00015}/>
    <OutdoorReflections3D isNight={false}/>
    <DistrictScenery selected={selected} businesses={businesses} onSelect={onSelect}/>
    <MapControls revision={revision}/>
  </Canvas></>;
}

export function DistrictScenery({week=1,market,selected,businesses,onSelect,interiorId=null,labels=true,gameSpeed=1,isNight=false,restaurants={},wet=0,snow=0}:{week?:number;market?:MarketState;wet?:number;snow?:number;restaurants?:Record<string,GameState>;selected:string;businesses:Record<string,Business>;onSelect:(id:string)=>void;interiorId?:string|null;labels?:boolean;gameSpeed?:number;isNight?:boolean}){
const [nearCenter,setNearCenter]=useState(false),previousNear=useRef(false);
useFrame(({camera})=>{const near=camera.position.length()<230;if(near!==previousNear.current){previousNear.current=near;setNearCenter(near);}});
const businessLabels=labels&&nearCenter;
const developmentKey=Object.keys(market?.parcels??{}).sort().join('|');
return <CitySnowContext.Provider value={snow}>
    <CoastalGround3D snow={snow}/><Suspense fallback={null}><AirportAndCoast3D isNight={isNight} labels={labels}/></Suspense>
    <Roads wet={wet} snow={snow}/><OuterRoads3D wet={wet} snow={snow}/>
    <CitySkyline3D isNight={isNight} snow={snow} market={!!market} developmentKey={developmentKey} onSelect={onSelect}/>
    <CityRailway3D gameSpeed={gameSpeed} labels={labels}/>
    <IndustrialSmoke3D isNight={isNight}/>
    {labels&&[
      {name:'Cedar residential district',note:'Homes · gardens · local streets',position:[-145,12,25]},
      {name:'Market commercial district',note:market?'Blue: lease · Gold: business for sale · Green: land':'Shops · offices · main streets',position:[145,25,30]},
      {name:'Northgate industrial district',note:'Future industrial expansion · scenery only',position:[165,12,-168]},
    ].map(area=><Html key={area.name} position={area.position as [number,number,number]} center zIndexRange={[2,0]} style={{pointerEvents:'none'}}><div className="city-district-label"><strong>{area.name}</strong><small>{area.note}</small></div></Html>)}
    <SharedBlocks/><StreetscapeDetails3D isNight={isNight}/>
    <NeighborhoodDistricts3D isNight={isNight} snow={snow} developments={!!market} developmentKey={developmentKey} onSelect={onSelect}/>
    {market&&<CommercialPlots3D week={week} listingSeed={market.listingSeed} developmentKey={developmentKey} onSelect={onSelect} labels={labels}/>}
    <PublicGarden labels={businessLabels} gameSpeed={gameSpeed} isNight={isNight}/>
    {[...PROPERTIES,...Object.values(market?.parcels??{}).map(id=>propertyById(id!)!)].filter(p=>p.id!==interiorId).map(p=>propertyById(p.id,businesses[p.id])!).map(p=>(p.kind==='restaurant'||p.kind==='cafe')?<RestaurantProperty3D key={p.id} p={p} state={restaurants[p.id]} selected={selected===p.id} owned={!!businesses[p.id]} labels={labels&&showPropertyLabel(!!market,!!businesses[p.id],nearCenter,selected===p.id)} onSelect={()=>onSelect(p.id)} isNight={isNight}/>:p.kind==='plaza'?<PlazaBuilding3D key={p.id} p={p} floors={businesses[p.id]?.plaza?.openFloors??1} isNight={isNight} selected={selected===p.id} owned={!!businesses[p.id]} labels={labels&&showPropertyLabel(!!market,!!businesses[p.id],nearCenter,selected===p.id)} onSelect={()=>onSelect(p.id)}/>:<Building key={p.id} floorsOverride={businesses[p.id]?.lodging?.openFloors??(p.id.startsWith('built-')&&p.kind==='shop'?(businesses[p.id]?.retail?.electronicsUnlocked?1:0):undefined)} isNight={isNight} p={p} selected={selected===p.id} owned={!!businesses[p.id]} labels={labels&&showPropertyLabel(!!market,!!businesses[p.id],nearCenter,selected===p.id)} onSelect={()=>onSelect(p.id)}/>)}
    {[-25,0,25].flatMap(x=>[-25,0,25].filter(z=>!(x===0&&(z===0||z===-25))).map((z,i)=><StylizedTree3D key={`${x}:${z}`} position={[x+8.65,.1,z+6.5]} seed={i} scale={.75}/>))}
    <Car isNight={isNight} gameSpeed={gameSpeed}/><Car isNight={isNight} gameSpeed={gameSpeed} bounds={[-14,14,-14,39]} offset={45} color="#b88d62"/><Car isNight={isNight} gameSpeed={gameSpeed} offset={85} color="#92534b"/>
    <Car isNight={isNight} gameSpeed={gameSpeed} bounds={[-64,64,-64,64]} offset={140} color="#bab7ae"/><Car isNight={isNight} gameSpeed={gameSpeed} bounds={[-61,61,-61,61]} offset={40} color="#626d78"/>
    <PedestrianCrowd3D routes={routes} gameSpeed={gameSpeed} count={12} size={.75}/>{[-25,0,25].flatMap(x=>[-25,0,25].filter(z=>!(x===0&&z===-25)).map(z=><group key={`lamp-${x}-${z}`} position={[x-8,.1,z+8]}><mesh position={[0,1.8,0]} castShadow><cylinderGeometry args={[.06,.1,3.6,8]}/><meshStandardMaterial color="#434950"/></mesh><mesh position={[0,3.65,0]}><sphereGeometry args={[.24,10,8]}/><meshStandardMaterial color="#e9d5ac" emissive="#ffd48c" emissiveIntensity={isNight?2:0}/></mesh>{isNight&&<mesh position={[0,.005,0]} rotation={[-Math.PI/2,0,0]}><circleGeometry args={[2.4,20]}/><meshBasicMaterial color="#d9ad69" transparent opacity={.12} depthWrite={false}/></mesh>}</group>))}
</CitySnowContext.Provider>;
}
