import {memo,useEffect,useMemo} from 'react';
import {Html} from '@react-three/drei';
import * as THREE from 'three';
import type {Property} from '../prototype/expansionModel';
import {ModelParts,seededRandom} from '../graphics/modelParts';
import {getSurfaceMaterial,getSignTexture,getContactShadow} from '../graphics/surfaceMaterials';
import {urbanBuildingProfile} from '../graphics/propertyArchitecture';
import {SnowSurfaceMaterial} from './SnowSurfaceMaterial';
import {architecturalUV} from '../graphics/restaurantFinish';

type Props={p:Property;selected:boolean;owned:boolean;onSelect:()=>void;interactive?:boolean;labels?:boolean;isNight?:boolean;floorsOverride?:number;background?:boolean;cutawayFloor?:number};
/** Recessed bays, thin frames, shopfronts and roof equipment, batched by material. */
export const UrbanBuilding3D=memo(function UrbanBuilding3D({p,selected,owned,onSelect,interactive=true,labels=true,isNight=false,floorsOverride,background=false,cutawayFloor}:Props){
 const {seed,cutaway,groundHeight,floors,height,modern,hotel,residential,mansard,style,scale}=urbanBuildingProfile(p,{background,floorsOverride,cutawayFloor});
 const halfWidth=6.7,halfDepth=6.1;
 const model=useMemo(()=>{
  const stone=new ModelParts(),metal=new ModelParts(),glass=new ModelParts(),rooms=new ModelParts(),lit=new ModelParts();
  const random=seededRandom(seed),frame=style.frame;
  // Dark recesses create depth; glazing and slender frames sit just ahead of them.
  function windowBay(x:number,y:number,z:number,w:number,h:number,side=false){
   const outward=side?Math.sign(x):Math.sign(z);
   const box=(parts:ModelParts,dx:number,dy:number,dz:number,a:number,b:number,c:number,color:string)=>parts.box(side?[x+dz*outward,y+dy,z+dx]:[x+dx,y+dy,z+dz*outward],side?[c,b,a]:[a,b,c],color);
   box(rooms,0,0,0,w+.22,h+.22,.06,'#25292b');
   const pane=random()>.4?'#66727a':'#46535b';
   box(glass,0,0,.032,w-.08,h-.08,.04,pane);
   for(const sign of [-1,1]){
    box(metal,sign*w/2,0,.105,.065,h+.06,.09,frame);
    box(metal,0,sign*h/2,.105,w+.08,.065,.09,frame);
   }
   box(metal,0,0,.11,.048,h,.06,frame);
   box(metal,0,-h*.12,.11,w,.045,.06,frame);
   box(stone,0,-h/2-.12,.1,w+.36,.13,.38,style.trim);
   box(stone,0,h/2+.16,.055,w+.32,.19,.17,style.trim);
   if(random()>.53){ // Uneven blinds and occupied windows, rather than identical blue panels.
    const blind=.2+random()*.55;
    box(rooms,0,h/2-blind/2-.035,.075,w-.16,blind,.012,'#a39d8e');
   }
   if(random()>.44){
    const warm=['#ebd3a1','#f3dca9','#dfc48f'][Math.floor(random()*3)];
    box(lit,0,0,.048,w-.16,h-.16,.012,warm);
   }
  }
  for(let level=0;level<floors;level++){
   const y=groundHeight+1.35+level*2.85;
   for(const x of [-4.7,-1.57,1.57,4.7])windowBay(x,y,halfDepth+.018,modern?2.35:1.5,1.92);
   for(const x of [-4.7,-1.57,1.57,4.7])windowBay(-x,y,-halfDepth-.15,1.5,1.92);
   for(const side of [-1,1])for(const z of [-4,-.4,3.2])windowBay(side*(halfWidth+.018),y,z,1.55,1.92,true);
   // Floor bands are subtle masonry courses, not thick white outlines.
   stone.box([0,groundHeight-.17+level*2.85,halfDepth+.045],[13.45,.12,.12],style.trim);
   if(residential&&level<floors){
    for(const x of [-3.15,3.15]){
     const base=groundHeight+.13+level*2.85;
     stone.box([x,base,6.68],[4.8,.16,1.25],'#c2b39b');
     metal.box([x,base+1,7.23],[4.8,.045,.05],frame);
     for(let i=0;i<13;i++)metal.box([x-2.28+i*.38,base+.5,7.23],[.03,1,.03],frame);
     stone.box([x-1.45,base+.34,6.95],[1.3,.46,.43],'#9b8161');
     for(const dx of [-.45,0,.45])metal.ellipsoid([x-1.45+dx,base+.69,6.95],[.27,.3,.23],'#627455');
    }
   }
  }
  // Shopfront: plinth, recessed door, window mullions and visible display shelves.
  stone.box([0,.36,6.15],[13.4,.58,.2],modern?'#55575a':style.trim);
  for(const x of [-4.35,-1.8,1.8,4.35]){
   rooms.box([x,1.65,6.145],[2.35,2.15,.05],'#242b2c');
   glass.box([x,1.65,6.19],[2.24,2.08,.035],'#43545c');
   metal.box([x-1.16,1.7,6.25],[.075,2.6,.08],frame);
   metal.box([x,2.44,6.25],[2.38,.055,.08],frame);
   metal.box([x,1.03,6.25],[2.38,.06,.08],frame);
   rooms.box([x,1.02,6.235],[2.15,.075,.02],'#88745d');
   for(let k=0;k<4;k++)rooms.box([x-.77+k*.5,1.22,6.238],[.24,.34+random()*.2,.018],['#9e8b6e','#aeaa98','#8b7361'][k%3]);
   lit.box([x,1.72,6.17],[2.06,1.82,.012],p.kind==='shop'?'#f2dfb5':'#ebd19c');
  }
  rooms.box([0,1.5,6.145],[1.4,2.9,.06],'#20272a');
  metal.box([-.7,1.5,6.26],[.09,2.9,.13],frame);metal.box([.7,1.5,6.26],[.09,2.9,.13],frame);
  metal.box([0,2.9,6.26],[1.5,.09,.13],frame);metal.box([.45,1.4,6.3],[.035,.45,.035],'#b3a184');
  stone.box([0,.12,6.43],[1.8,.12,.65],'#a39e93');
  // Masonry corners, drains and low parapets; rooftop plant replaces repeated cubes.
  for(const x of [-6.58,6.58])metal.box([x,height/2,6.21],[.065,height,.075],'#55544e');
  if(!cutaway){
  for(const z of [-6.1,6.1])stone.box([0,height+.33,z],[13.55,.6,.2],style.wall);
  for(const x of [-6.7,6.7])stone.box([x,height+.33,0],[.2,.6,12.2],style.wall);
  for(const z of [-6.1,6.1])metal.box([0,height+.66,z],[13.65,.055,.27],'#78776f');
  for(const x of [-6.7,6.7])metal.box([x,height+.66,0],[.27,.055,12.2],'#78776f');
  if(!mansard){
   const roofKit=Math.abs(seed)%4;
   if(roofKit===0){
    // Kit 0: Dual HVAC cluster, exhaust vent stack, and roof access hatch.
    metal.box([-2.9,height+.53,-2.1],[2.3,.86,1.45],'#7f8484');
    metal.box([-2.9,height+.45,.5],[1.6,.7,1.2],'#8c908e');
    for(let i=0;i<9;i++)metal.box([-3.8+i*.22,height+.55,-1.36],[.04,.6,.025],'#42494c');
    metal.branch([1.8,height+.1,-3.3],[1.8,height+1.15,-3.3],.2,.2,'#777c7e');
    metal.box([1.8,height+1.18,-3.3],[.62,.08,.62],'#686d70');
    stone.box([3.6,height+.55,2.2],[2.1,.95,1.8],style.trim);
   }else if(roofKit===1){
    // Kit 1: Paired raised skylight lanterns with bronze mullions.
    for(const z of [-2.2,2.1]){
     metal.box([0,height+.36,z],[6.8,.52,2.4],frame);
     glass.box([0,height+.65,z],[6.4,.08,2.1],'#8fb0b8');
     for(let dx=-2.4;dx<=2.4;dx+=1.2)metal.box([dx,height+.7,z],[.08,.07,2.15],frame);
    }
    metal.branch([-4.8,height+.1,-3.8],[-4.8,height+1.0,-3.8],.16,.16,'#7a7f80');
   }else if(roofKit===2){
    // Kit 2: Two angled solar photovoltaic arrays + utility cabinet.
    for(const z of [-2.4,1.6]){
     for(const x of [-3.4,0,3.4]){
      metal.box([x,height+.32,z],[2.6,.42,.12],'#6a7073');
      glass.box([x,height+.58,z+.18],[2.85,.07,1.85],'#2d4a63',[.28,0,0]);
      metal.box([x,height+.59,z+.18],[2.9,.04,.06],'#95a0a6',[.28,0,0]);
     }
    }
    metal.box([-4.9,height+.45,4.1],[1.1,.72,.8],'#83898a');
   }else{
    // Kit 3: Planted rooftop terrace deck with timber pergola & perimeter shrubs.
    stone.box([0,height+.16,0],[9.2,.14,8.2],'#b3946e');
    for(const x of [-2.8,2.8])for(const z of [-2.4,2.4])metal.box([x,height+1.35,z],[.14,2.3,.14],'#6c553b');
    for(let dz=-2.4;dz<=2.4;dz+=.68)metal.box([0,height+2.52,dz],[6.0,.1,.14],'#8f704e');
    for(const x of [-4.1,4.1]){
     stone.box([x,height+.45,0],[.9,.55,7.4],style.trim);
     for(let z=-3.0;z<=3.0;z+=1.2)metal.ellipsoid([x,height+.88,z],[.48,.4,.52],'#5c7750');
    }
   }
  }
  }
  if(hotel){
   metal.box([0,groundHeight-.12,7],[5.8,.17,2.4],'#4c5347');
   metal.box([0,groundHeight-.22,8.16],[5.9,.08,.08],'#ad946a');
   for(const x of [-2.7,2.7])metal.box([x,(groundHeight-.12)/2,8],[.09,groundHeight-.12,.09],'#aa9270');
   rooms.box([0,.12,7.2],[2.1,.025,2.2],'#526052');
   // Stone entrance piers and warm sconces give the hotel a quieter, formal frontage.
   for(const x of [-6.5,-3.15,3.15,6.5]){
    stone.box([x,groundHeight/2,6.3],[.32,groundHeight,.42],style.trim);
    metal.box([x,1.95,6.55],[.2,.72,.18],'#7d6c4e');lit.box([x,1.95,6.65],[.12,.53,.03],'#efdbb3');
   }
  }else if(p.kind==='shop'){
   metal.box([0,2.91,6.91],[13.7,.16,1.65],frame);
   metal.box([0,2.72,7.69],[13.7,.3,.08],frame);
   for(const x of [-5.9,5.9]){metal.box([x,1.4,7.62],[.09,2.8,.09],frame);lit.box([x,2.76,7.6],[.28,.045,.45],'#ece8cf');}
   stone.box([0,.135,7],[3,.02,1.6],'#536958');
  }else if(p.id==='cafe'||p.id==='bistro'||p.id==='diner'){
   // Individual canvas awnings leave the brick facade visible.
   for(const x of [-3.4,3.4])for(let i=0;i<8;i++)stone.box([x-2.03+i*.58,2.82,6.8],[.58,.065,1.45],i%2?'#b3a893':p.id==='bistro'?'#494b40':'#474b4c',[-.12,0,0]);
  }
  if(mansard&&!cutaway)for(const x of [-4,0,4]){
   stone.box([x,height+1.15,5.4],[1.6,1.5,.7],style.trim);
   glass.box([x,height+1.17,5.77],[1.22,1.14,.04],'#45545e');
   metal.box([x,height+1.17,5.805],[.045,1.14,.04],style.frame);
   metal.box([x,height+1.96,5.4],[1.78,.1,.9],'#444b50');
  }
  if(p.design==='modern')for(const x of [-6.3,-3.14,0,3.14,6.3])metal.box([x,height/2,6.34],[.12,height,.22],style.frame);
  if(p.design==='garden'){
    for(const x of [-5.9,5.9])for(let y=3.2;y<height;y+=.44)metal.box([x,y,6.5],[1.2,.14,.3],'#967654');
    if(!cutaway)for(const x of [-5.8,5.8]){stone.box([x,height+.45,0],[1,.6,10],style.trim);for(let z=-4.4;z<=4.4;z+=.8)metal.ellipsoid([x,height+.9,z],[.55,.45,.55],'#677c58');}
  }
  // Air-conditioning units on the less prominent side wall.
  if(!hotel)for(let y=4;y<height;y+=5.7){metal.box([6.91,y,-3],[.45,.65,1],'#91928b');for(let i=0;i<5;i++)metal.box([7.15,y-.23+i*.1,-3],[.02,.025,.78],'#515859');}
  lit.box([0,2.7,6.25],[1.2,.12,.05],'#c4b295');
  return {stone:architecturalUV(stone.finish()),metal:metal.finish(),glass:glass.finish(),rooms:rooms.finish(),lit:lit.finish()};
 },[seed,floors,height,modern,hotel,residential,mansard,p.id,p.design,style,cutaway,groundHeight]);
 useEffect(()=>()=>Object.values(model).forEach(g=>g.dispose()),[model]);
 return <group position={p.position} scale={scale} onClick={e=>{if(interactive){e.stopPropagation();if(e.delta<=5)onSelect();}}}>
  <mesh position={[0,.102,0]} rotation={[-Math.PI/2,0,0]}><planeGeometry args={[17.2,16]}/><meshBasicMaterial map={getContactShadow()} transparent opacity={.48} depthWrite={false}/></mesh>
  <mesh position={[0,height/2,0]} material={getSurfaceMaterial(style.surface,style.wall,3.6,height/2.4)} castShadow receiveShadow><boxGeometry args={[13.4,height,12.2]}/></mesh>
  {!cutaway&&<mesh position={[0,height+.04,0]} receiveShadow><boxGeometry args={[13.2,.1,12]}/><SnowSurfaceMaterial vertexColors={false} map={getSurfaceMaterial('asphalt','#555354',4,4).map}/></mesh>}
  {mansard&&!cutaway&&<group position={[0,height+1.3,0]} scale={[9.48,1,8.63]}><mesh rotation={[0,Math.PI/4,0]} castShadow receiveShadow><cylinderGeometry args={[.64,1,2.2,4,1,true]}/><SnowSurfaceMaterial vertexColors={false} map={getSurfaceMaterial('asphalt','#44494d',6,2).map}/></mesh></group>}
  {mansard&&!cutaway&&<mesh position={[0,height+2.41,0]}><boxGeometry args={[8.58,.08,7.82]}/><SnowSurfaceMaterial vertexColors={false} color="#4e5354" roughness={.9}/></mesh>}
  <mesh geometry={model.stone} castShadow receiveShadow><SnowSurfaceMaterial map={getSurfaceMaterial('plaster','#f6f1e8').map} roughness={.83}/></mesh>
  <mesh geometry={model.metal} castShadow receiveShadow><SnowSurfaceMaterial roughness={.5} metalness={.28}/></mesh>
  <mesh geometry={model.rooms}><meshStandardMaterial vertexColors roughness={.87}/></mesh>
  <mesh geometry={model.glass}><meshStandardMaterial vertexColors roughness={.16} metalness={.4} envMapIntensity={.85}/></mesh>
  <mesh geometry={model.lit}><meshStandardMaterial vertexColors roughness={.75} emissive={isNight?'#ffd391':'#000000'} emissiveIntensity={isNight?1.15:0}/></mesh>
  <mesh position={[0,groundHeight-.27,hotel?8.22:6.24]}><boxGeometry args={[hotel?5.6:10.8,.48,.12]}/><meshStandardMaterial color={p.id==='shop'?p.accent:modern?'#353b40':hotel?'#554c43':'#383f3d'} roughness={.75}/></mesh>
  <mesh position={[0,groundHeight-.26,hotel?8.288:6.308]}><planeGeometry args={[hotel?5.1:10.1,.4]}/><meshBasicMaterial map={getSignTexture(p.name.toUpperCase())} transparent depthWrite={false}/></mesh>
  {isNight&&<mesh position={[0,.135,hotel?8.0:6.8]} rotation={[-Math.PI/2,0,0]}><circleGeometry args={[hotel?2.8:2.4,20]}/><meshBasicMaterial color="#ffd790" transparent opacity={.17} depthWrite={false}/></mesh>}
  {selected&&<mesh position={[0,.11,0]} rotation={[-Math.PI/2,0,0]}><planeGeometry args={[14.5,14]}/><meshBasicMaterial color="#c4ac72" transparent opacity={.2} depthWrite={false}/></mesh>}
  {interactive&&labels&&<Html position={[0,height+1.4,0]} center zIndexRange={[4,0]}><button className={`map-pin ${selected?'selected':''}`} onClick={e=>{e.stopPropagation();onSelect();}} aria-label={`Select ${p.name}`}><span className={owned?'owned-dot':'available-dot'}/>{p.name}<small>{owned?'Your business':'Available'}</small></button></Html>}
 </group>;
});
