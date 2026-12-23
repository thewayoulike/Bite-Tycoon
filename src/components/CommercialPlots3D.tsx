import {memo,useEffect,useLayoutEffect,useMemo,useRef,useState} from 'react';
import {Html} from '@react-three/drei';
import {InstancedMesh,Matrix4} from 'three';
import {LAND_PLOTS,siteOffer,offerLabel} from '../empire/propertyMarket';
import {ModelParts} from '../graphics/modelParts';
import {SnowSurfaceMaterial} from './SnowSurfaceMaterial';

/** One batched set of signs and one hit surface. Only the hovered address gets an HTML label. */
export const CommercialPlots3D=memo(function CommercialPlots3D({developmentKey,onSelect,labels,listingSeed=0,week=1}:{week?:number;listingSeed?:number;developmentKey:string;onSelect:(id:string)=>void;labels:boolean}){
 const [hovered,setHovered]=useState<string|null>(null),hits=useRef<InstancedMesh>(null);
 const plots=useMemo(()=>LAND_PLOTS.filter(p=>!developmentKey.split('|').includes(p.id)&&siteOffer(p,listingSeed,week).mode!=='scenery'),[developmentKey,listingSeed,week]);
 const signs=useMemo(()=>{const m=new ModelParts();for(const p of plots){
   const [x,,z]=p.position,depth=p.id==='large'?24:18,halfD=depth/2,mode=siteOffer(p,listingSeed,week).mode;
   if(p.vacant){
     // Warm limestone border curb + lush pocket-park staging lawn instead of bare sand.
     m.box([x,.23,z],[18,.06,depth],'#cfc6b2');
     m.box([x,.27,z],[17.1,.06,depth-.9],'#769160');
     // Subtle stepping gravel apron behind the front sale board.
     m.box([x,.305,z+halfD-2.6],[4.4,.025,4.2],'#d4ccb8');
     // Low trimmed perimeter hedges leaving a welcoming center entry gap on the street side.
     for(const dx of [-8.3,8.3])m.box([x+dx,.58,z],[.58,.64,depth-1.1],'#4d6b47');
     m.box([x,.58,z-halfD+.65],[17.1,.64,.58],'#4d6b47');
     for(const side of [-1,1])m.box([x+side*5.45,.58,z+halfD-.65],[6.2,.64,.58],'#4d6b47');
     // Corner ornamental saplings and soft shrubs keep unbuilt blocks inviting.
     for(const side of [-1,1]){
       const tx=x+side*6.2,tz=z-halfD+3.1;
       m.branch([tx,.3,tz],[tx,1.95,tz],.11,.07,'#6a5239',6);
       m.ellipsoid([tx,2.45,tz],[1.15,1.05,1.15],side<0?'#5a7c4e':'#678954');
       m.ellipsoid([x+side*6.6,.78,z+halfD-2.6],[.75,.52,.72],'#5e7e52');
     }
     // Low wood bench inside the rear lawn so vacant land reads like a tidy pocket park.
     m.box([x,.62,z-halfD+2.4],[2.4,.12,.58],'#9c7d5a');
     for(const dx of [-.9,.9])m.box([x+dx,.44,z-halfD+2.4],[.12,.36,.48],'#4d5451');
   }
   const boardColor=mode==='lease'?'#27587a':mode==='purchase'?'#8a6a3c':'#245b43';
   m.box([x,1.05,z+halfD-.15],[2.95,1.16,.12],'#c4a66a');
   m.box([x,1.05,z+halfD-.14],[2.8,1.02,.15],boardColor);
   for(const dx of [-1.05,1.05])m.box([x+dx,.58,z+halfD-.15],[.09,1.16,.09],'#3d3c36');
   // Clean headline & subline bars make even distant signs read as crisp sale boards.
   m.box([x,1.16,z+halfD-.05],[2.25,.14,.02],'#f4edda');
   m.box([x,.92,z+halfD-.05],[1.55,.09,.02],'#d8c89e');
 }return m.finish();},[plots,listingSeed,week]);
 useEffect(()=>()=>signs.dispose(),[signs]);
 useLayoutEffect(()=>{if(!hits.current)return;const transform=new Matrix4();plots.forEach((p,i)=>{
   const height=.08;transform.makeScale(18,height,p.id==='large'?24:18);transform.setPosition(p.position[0],.28,p.position[2]);hits.current!.setMatrixAt(i,transform);
 });hits.current.instanceMatrix.needsUpdate=true;hits.current.computeBoundingSphere();},[plots]);
 const p=plots.find(p=>p.id===hovered);
 return <group name="commercial-property-sites">
   <mesh geometry={signs} receiveShadow><SnowSurfaceMaterial/></mesh>
   <instancedMesh ref={hits} args={[undefined,undefined,plots.length]} onPointerMove={e=>{if(e.instanceId!==undefined){e.stopPropagation();setHovered(plots[e.instanceId].id);}}} onPointerOut={()=>setHovered(null)} onClick={e=>{if(e.delta>4||e.instanceId===undefined)return;e.stopPropagation();onSelect('plot-'+plots[e.instanceId].id);}}>
     <boxGeometry args={[1,1,1]}/><meshBasicMaterial transparent opacity={0} depthWrite={false} colorWrite={false}/>
   </instancedMesh>
   {p&&labels&&<Html position={[p.position[0],p.vacant?3:27,p.position[2]]} center zIndexRange={[4,0]}><button className="map-pin" onClick={()=>onSelect('plot-'+p.id)}>{p.name}<small>{offerLabel(siteOffer(p,listingSeed,week).mode)}</small></button></Html>}
 </group>;
});
