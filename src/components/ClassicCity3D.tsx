import {useEffect,useMemo,useRef} from 'react';
import {Canvas,useFrame,useThree} from '@react-three/fiber';
import {OrbitControls} from '@react-three/drei';
import * as THREE from 'three';
import {FrameMeter,type FrameStats} from '../career/FrameMeter';
import type {weatherForDay} from '../empire/weather';
import type {GameState} from '../hooks/useGameLoop';
import {DistrictScenery} from '../prototype/ExpansionMap';
import {BusinessContents3D,type VenueInteraction} from '../prototype/BusinessInterior';
import {propertyById,type ExpansionState} from '../prototype/expansionModel';
import {landPlotById} from '../empire/propertyMarket';
import {MALL_FLOOR_HEIGHT} from '../empire/plaza';
import type {propertyInteriorPlacement} from '../graphics/propertyArchitecture';
import {CITY_VIEWS,MAP_MOUSE_BUTTONS,MAP_TOUCHES,constrainCityPan,constrainCityHeight,constrainStreetCamera,streetZoomSpeed,CITY_STREET_MAX_POLAR,type CityArea} from '../graphics/cityNavigation';
import {cityCameraNear} from '../graphics/sceneryPerformance';
import {Weather3D,WeatherMotionContext} from './Weather3D';
import {RestaurantContents3D} from './Scene3D';
import {OutdoorReflections3D} from './OutdoorReflections3D';
import {CharacterQualityContext} from './RealCharacter3D';
import {NaturalSky3D} from './NaturalSky3D';
import {NeighborhoodSun3D} from './NeighborhoodSun3D';
import {CitySnowContext} from './SnowSurfaceMaterial';
import {UrbanBuilding3D} from './UrbanBuilding3D';
import {PlazaBuilding3D} from './ShoppingPlaza3D';
import type {Detail} from './GameWorld3D';

function WorldCamera({focus,revision,detail,floor,area,site,reducedMotion=false}:{focus:string|null;revision:number;detail:Detail;floor:number;area:CityArea;site?:string;reducedMotion?:boolean}){
  const controls=useRef<React.ElementRef<typeof OrbitControls>>(null),moving=useRef(true);
  const {camera,scene}=useThree();
  const destination=useMemo(()=>new THREE.Vector3(),[]),target=useMemo(()=>new THREE.Vector3(),[]);
  const person=useRef<THREE.Object3D|null>(null),lastPerson=useMemo(()=>new THREE.Vector3(),[]),current=useMemo(()=>new THREE.Vector3(),[]);
  useEffect(()=>{
    const p=focus?propertyById(focus):null;
    target.set(...(p?p.position:[0,1,0] as [number,number,number]));target.y=p?1+floor*(p.kind==='plaza'?MALL_FLOOR_HEIGHT*.75:2.7):4;if(p&&['restaurant','cafe'].includes(p.kind))target.z+=1.52;
    person.current=detail==='person'?scene.getObjectByName('active-business-interior')?.getObjectByName('diner-person')??null:null;
    if(person.current){person.current.getWorldPosition(target);target.y+=.45;destination.copy(target).add(new THREE.Vector3(1.7,1.1,2.4));person.current.getWorldPosition(lastPerson);}
    else if(p){if(p.kind==='plaza'){if(detail==='exterior'||detail==='street')target.y=8;destination.copy(target).add(new THREE.Vector3(...(detail==='exterior'||detail==='street'?[24,12,34]:[9,18,24]) as [number,number,number]));}else destination.copy(target).add(new THREE.Vector3(...(p.kind==='park'?[15,19,22]:detail==='street'||detail==='exterior'?[15,8,22]:['restaurant','cafe'].includes(p.kind)?[8,10,18]:[7,12,17]) as [number,number,number]));}
    else if(site&&landPlotById(site)){target.set(...landPlotById(site)!.position);target.y=3;destination.copy(target).add(new THREE.Vector3(27,34,44));}
    else if(detail==='street'){if(area==='airport'){target.set(488,9,-45);destination.set(555,15,40);}else if(area==='seafront'){target.set(20,1.5,350);destination.set(48,10,407);}else{target.set(7,2.3,0);destination.set(13.5,2.2,36);}}
    else {target.set(...CITY_VIEWS[area].target);destination.set(...CITY_VIEWS[area].position);}
    moving.current=true;
  },[focus,revision,detail,floor,area,site,camera,scene,target,destination,lastPerson]);
  useFrame((_,delta)=>{
    if(!controls.current)return;
    if(moving.current){
      if(reducedMotion){camera.position.copy(destination);controls.current.target.copy(target);controls.current.update();moving.current=false;}
      else{const alpha=1-Math.exp(-delta*5);camera.position.lerp(destination,alpha);controls.current.target.lerp(target,alpha);controls.current.update();if(camera.position.distanceTo(destination)<.03)moving.current=false;}
    }
    else if(person.current){person.current.getWorldPosition(current);const dx=current.x-lastPerson.x,dy=current.y-lastPerson.y,dz=current.z-lastPerson.z;camera.position.add(new THREE.Vector3(dx,dy,dz));controls.current.target.add(new THREE.Vector3(dx,dy,dz));lastPerson.copy(current);controls.current.update();}
    constrainCityPan(camera.position,controls.current.target);
    if(!focus&&constrainCityHeight(camera.position,controls.current.target))controls.current.update();
    if(!focus&&detail==='street'&&constrainStreetCamera(camera.position))controls.current.update();
    const camDistance=camera.position.distanceTo(controls.current.target);
    controls.current.zoomSpeed=streetZoomSpeed(camDistance);
    if(camera instanceof THREE.PerspectiveCamera){
      const near=Math.round(cityCameraNear(camDistance,detail==='person'||detail==='street')*10)/10;
      if(camera.near!==near){camera.near=near;camera.updateProjectionMatrix();}
    }
  });
  return <OrbitControls ref={controls} makeDefault onStart={()=>{moving.current=false;}} enablePan screenSpacePanning={!!focus}
    mouseButtons={!focus?MAP_MOUSE_BUTTONS:{LEFT:THREE.MOUSE.ROTATE,MIDDLE:THREE.MOUSE.DOLLY,RIGHT:THREE.MOUSE.PAN}}
    touches={!focus?MAP_TOUCHES:{ONE:THREE.TOUCH.ROTATE,TWO:THREE.TOUCH.DOLLY_PAN}}
    enableDamping={!reducedMotion} dampingFactor={.08} minDistance={1.4} maxDistance={focus?190:580} minPolarAngle={.18} maxPolarAngle={detail==='street'?(focus?1.7:CITY_STREET_MAX_POLAR):1.45}/>;
}

type Props={state:GameState;restaurants:Record<string,GameState>;district:ExpansionState;actions:any;focus:string|null;selected:string|null;onSelect:(id:string)=>void;onInteract:(action:VenueInteraction,id?:number)=>void;
  isolatedInterior:boolean;prototypeScenery?:(floor:number,isNight:boolean)=>React.ReactNode;revision:number;fast:boolean;cutaway:boolean;detail:Detail;floor:number;area:CityArea;meter:boolean;reducedMotion:boolean;
  p?:ReturnType<typeof propertyById>;restaurant?:GameState;exterior:boolean;placement?:ReturnType<typeof propertyInteriorPlacement>;isNight:boolean;daylight:number;hours:number;weather:ReturnType<typeof weatherForDay>;motion:{wind:number;speed:number};animationSpeed:number;onSample:(stats:FrameStats)=>void};
export default function ClassicCity3D({state,restaurants,district,actions,focus,selected,onSelect,onInteract,isolatedInterior,prototypeScenery,revision,fast,cutaway,detail,floor,area,meter,reducedMotion,p,restaurant,exterior,placement,isNight,daylight,hours,weather,motion,animationSpeed,onSample}:Props){
  const skyColor=useMemo(()=>new THREE.Color('#25334a').lerp(new THREE.Color(daylight<.52?'#f1dfc3':'#efe6d4').lerp(new THREE.Color('#bcc7c8'),weather.cloud*.52),isNight?0:Math.min(1,daylight*2.8)),[daylight,isNight,weather.cloud]);
  return <Canvas shadows={fast?false:{type:THREE.PCFShadowMap}} dpr={fast?1:[1,1.5]} camera={{position:[48,28,78],fov:48,near:1,far:1000}} gl={{antialias:true,toneMapping:THREE.ACESFilmicToneMapping,toneMappingExposure:1.08}}>
      {meter&&<FrameMeter onSample={onSample}/>}<CharacterQualityContext.Provider value={fast}><WeatherMotionContext.Provider value={motion}>
      <color attach="background" args={[skyColor]}/><NaturalSky3D daylight={daylight} isNight={isNight} cloud={weather.cloud}/><fog attach="fog" args={[skyColor,!focus&&detail!=='street'?(weather.cloud>.7?260:360):(weather.cloud>.7?90:145),!focus&&detail!=='street'?(weather.cloud>.7?700:900):(weather.cloud>.7?235:305)]}/>
      <hemisphereLight intensity={.38+daylight*(.72+weather.cloud*.3)} color={isNight?'#adc1ee':'#e4ebed'} groundColor={isNight?'#343a49':'#918372'}/>
      <NeighborhoodSun3D hours={hours} daylight={daylight} isNight={isNight} cloud={weather.cloud} fast={fast}/>
      <OutdoorReflections3D isNight={isNight}/>
      {prototypeScenery?prototypeScenery(floor,isNight):<>
      {!isolatedInterior&&(!p?.id.startsWith('mall-')||exterior)&&<DistrictScenery week={district.week} market={district.market} selected={selected??focus??''} businesses={district.businesses} onSelect={onSelect} interiorId={exterior&&!restaurant?null:focus} restaurants={restaurants} labels={!focus&&detail!=='street'} gameSpeed={animationSpeed} isNight={isNight} wet={weather.wet} snow={weather.snow}/>}
      {(isolatedInterior||p?.id.startsWith('mall-'))&&p&&<mesh position={[p.position[0],-.04,p.position[2]]} rotation={[-Math.PI/2,0,0]} receiveShadow><planeGeometry args={[500,500]}/><meshStandardMaterial color="#a7aaa6" roughness={1}/></mesh>}
      {p&&!exterior&&(floor>0||isolatedInterior)&&(p.kind==='plaza'?<PlazaBuilding3D p={p} labels={false} cutawayFloor={floor} isNight={isNight}/>:<UrbanBuilding3D p={p} selected={false} owned interactive={false} labels={false} isNight={isNight} cutawayFloor={floor} onSelect={()=>{}}/>)}
      </>}
      {p&&(!exterior||(restaurant&&!prototypeScenery))&&district.businesses[p.id]&&<CitySnowContext.Provider value={weather.snow}><group name="active-business-interior" key={p.id} position={placement!.position} scale={placement!.scale}>
        {restaurant?<RestaurantContents3D property={p} state={restaurant} actions={actions} cutaway={!exterior&&cutaway} roof={exterior} isNight={isNight}/>:<BusinessContents3D p={p} b={district.businesses[p.id]} gameSpeed={state.gameSpeed} interactive={!selected} onInteract={onInteract} serviceActive={!!district.businesses[p.id].venue?.running} isNight={isNight} floor={floor}/>}
        {isNight&&<pointLight position={[0,5,0]} intensity={35} distance={24} color="#ffd6a0"/>}
      </group></CitySnowContext.Provider>}
      {!reducedMotion&&<Weather3D weather={weather} speed={animationSpeed} fast={fast} shelter={p&&!exterior?[p.position[0],p.position[2],p.kind==='plaza'?10:9,p.kind==='plaza'?13:10]:undefined} shelterTopY={p&&!exterior?(p.kind==='plaza'?(floor+1)*MALL_FLOOR_HEIGHT*.75+.5:(floor+1)*2.85+.5):6}/>}
      <WorldCamera focus={focus} revision={revision} detail={detail} floor={floor} area={area} reducedMotion={reducedMotion} site={!focus&&selected?.startsWith('plot-')?selected.slice(5):undefined}/>
      </WeatherMotionContext.Provider></CharacterQualityContext.Provider>
    </Canvas>;
}
