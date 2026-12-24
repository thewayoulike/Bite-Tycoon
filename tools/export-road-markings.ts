/** Road edge lines everywhere, plus centre dashes for the original town grid.
 * They follow CITY_STREET_PLAN, so streets, traffic and saved sites are unchanged.
 * Run: npx tsx tools/export-road-markings.ts */
import fs from 'node:fs';
import path from 'node:path';
import {ModelParts} from '../src/graphics/modelParts';
import {CITY_STREET_PLAN} from '../src/graphics/cityStreetPlan';
import {CITY_AVENUES,CITY_CROSS_STREETS} from '../src/graphics/cityDistrictLayout';
import {shapeCityGeometry} from '../src/graphics/cityTerrainLayout';

const parts=new ModelParts(),WHITE='#d8d7cb',YELLOW='#d9c98f';
// Streets inside the mall campus are closed (same rule as cityTraffic.ts).
const closed=(vertical:boolean,x:number,z:number)=>vertical?x===12.5&&z>-112.5&&z<-12.5||x===-12.5&&z>-112.5&&z<-62.5:z===-62.5&&x>-12.5&&x<37.5;
function line(a:[number,number],b:[number,number],width:number,color:string,y:number){
 const dx=b[0]-a[0],dz=b[1]-a[1];
 parts.box([(a[0]+b[0])/2,y,(a[1]+b[1])/2],[width,.015,Math.hypot(dx,dz)+.02],color,[0,Math.atan2(dx,dz),0]);
}
for(const s of CITY_STREET_PLAN.filter(s=>s.road&&s.width>5&&!closed(s.vertical,s.x,s.z))){
 const at=(d:number,off:number):[number,number]=>{
  const bend=Math.sin((d+12.5)/25*Math.PI)*s.curve;
  return s.vertical?[s.x+bend+off,s.z+d]:[s.x+d,s.z+bend+off];
 };
 const pieces=s.curve||s.x< -62.5?6:1,reach=7;
 for(const side of [-1,1])for(let i=0;i<pieces;i++)
  line(at(-reach+i*2*reach/pieces,side*(s.width/2-.42)),at(-reach+(i+1)*2*reach/pieces,side*(s.width/2-.42)),.1,WHITE,.043);
}
// Town grid.
function street(vertical:boolean,fixed:number,from:number,to:number){
 const mid=(from+to)/2;if(vertical?closed(true,fixed,mid):closed(false,mid,fixed))return;
 const p=(d:number,off:number):[number,number]=>vertical?[fixed+off,d]:[d,fixed+off],a=from+6.6,b=to-6.6;
 for(const side of [-1,1])line(p(a,side*2.83),p(b,side*2.83),.1,WHITE,.052);
 const count=Math.max(1,Math.floor((b-a-2.2)/5)),gap=(b-a-2.2)/count;
 for(let i=0;i<=count;i++)line(p(a+i*gap,0),p(a+i*gap+2.2,0),.12,YELLOW,.052);
}
for(const x of CITY_AVENUES)for(let i=1;i<CITY_CROSS_STREETS.length;i++)street(true,x,CITY_CROSS_STREETS[i-1],CITY_CROSS_STREETS[i]);
for(const z of CITY_CROSS_STREETS)for(let i=1;i<CITY_AVENUES.length;i++)street(false,z,CITY_AVENUES[i-1],CITY_AVENUES[i]);

const g=shapeCityGeometry(parts.finish()),flat=g.index?g.toNonIndexed():g;
const p=flat.getAttribute('position'),n=flat.getAttribute('normal'),c=flat.getAttribute('color'),rows:number[]=[];
for(let i=0;i<p.count;i+=3){
 // Only the painted top face is ever visible.
 if((n.getY(i)+n.getY(i+1)+n.getY(i+2))/3<.7)continue;
 for(let j=i;j<i+3;j++)rows.push(p.getX(j),p.getY(j),p.getZ(j),c.getX(j),c.getY(j),c.getZ(j));
}
const data=Buffer.alloc(4+rows.length*4);data.writeInt32LE(rows.length/6,0);
rows.forEach((v,i)=>data.writeFloatLE(v,4+i*4));
const out=path.resolve('artifacts/city-look/road-markings.bytes');fs.mkdirSync(path.dirname(out),{recursive:true});fs.writeFileSync(out,data);
console.log(`ROAD_MARKINGS ${rows.length/18} triangles`);
