/** The pavements beside every street, for people who walk about the city (CityWalks.cs).
 * One record a street: its middle line in five points, how wide it is, which way it runs and the junctions at its ends.
 * Run: npx tsx tools/export-walkways.ts */
import fs from 'node:fs';
import {CITY_STREET_PLAN} from '../src/graphics/cityStreetPlan';
import {CITY_AVENUES,CITY_CROSS_STREETS} from '../src/graphics/cityDistrictLayout';
import {cityPosition} from '../src/graphics/cityTerrainLayout';
// Streets inside the mall campus are closed (same rule as cityTraffic.ts).
const closed=(vertical:boolean,x:number,z:number)=>vertical?x===12.5&&z>-112.5&&z<-12.5||x===-12.5&&z>-112.5&&z<-62.5:z===-62.5&&x>-12.5&&x<37.5;
const plan=CITY_STREET_PLAN.filter(s=>s.road).map(s=>({x:s.x,z:s.z,vertical:s.vertical,width:s.width,homes:s.zone==='homes',town:false}));
const steps=[-50,-25,0,25,50];
for(const x of CITY_AVENUES)for(const z of steps)plan.push({x,z,vertical:true,width:6.5,homes:false,town:true});
for(const z of CITY_CROSS_STREETS)for(const x of steps)plan.push({x,z,vertical:false,width:6.5,homes:false,town:true});
const junctions=new Map<string,number>(),at=(x:number,z:number)=>{const k=`${x}:${z}`;if(!junctions.has(k))junctions.set(k,junctions.size);return junctions.get(k)!;};
const streets=plan.filter(s=>!closed(s.vertical,s.x,s.z)).map(s=>{
 const line:number[]=[];for(let n=-2;n<=2;n++)line.push(...cityPosition(s.x+(s.vertical?0:n*6.25),s.z+(s.vertical?n*6.25:0)).map(v=>+v.toFixed(2)));
 const end=(e:number)=>at(s.x+(s.vertical?0:e*12.5),s.z+(s.vertical?e*12.5:0));
 return {line,wide:s.width,vertical:s.vertical,homes:s.homes,town:s.town,from:end(-1),to:end(1)};
});
fs.writeFileSync('UnityComparison/Assets/Prototype/Resources/Walkways.json',JSON.stringify({junctions:junctions.size,streets}));
console.log(`WALKWAYS ${streets.length} streets, ${junctions.size} junctions`);
