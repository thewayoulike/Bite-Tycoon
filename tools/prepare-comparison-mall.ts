/** City data for the Willow Galleria campus: traffic around it, parked cars,
 * trees and walking routes inside it. Layout: tools/mall-campus.json. Safe to run again. */
import fs from 'node:fs';
import assert from 'node:assert/strict';
import {buildCityTraffic} from '../src/graphics/cityTraffic';
const file='UnityComparison/Assets/ComparisonPrepared/city.json';
const city=JSON.parse(fs.readFileSync(file,'utf8'));
const {cuts,lot}=JSON.parse(fs.readFileSync('tools/mall-campus.json','utf8')) as {cuts:number[][];lot:any};
const inside=(x:number,z:number)=>cuts.some(([x0,z0,x1,z1])=>x>x0&&x<x1&&z>z0&&z<z1);
for(const p of [...city.houses,...city.parcels,...city.lots])assert.ok(!inside(p.x,p.z),`The campus must not cover ${p.id??`the home at ${p.x}, ${p.z}`}`);
city.traffic=buildCityTraffic(96,{galleriaSuperblock:true});
for(const route of city.traffic){
 assert.deepEqual(route.points[0],route.points.at(-1));
 for(const p of route.points)assert.ok(!inside(p.x,p.z),'Traffic enters the mall campus');
}
// Drop walks across the campus and the relocated civic buildings, then add the campus routes.
const blocked=[...cuts.map(([x0,z0,x1,z1])=>[x0,x1,z0,z1]),[-58.6,-41.4,43.4,56.6],[-7.5,7.5,40.6,59.4]];
city.pedestrians=city.pedestrians.filter((w:any)=>!blocked.some(([x0,x1,z0,z1])=>{
 for(let n=0;n<=100;n++){const x=w.start.x+(w.end.x-w.start.x)*n/100,z=w.start.z+(w.end.z-w.start.z)*n/100;if(x>x0&&x<x1&&z>z0&&z<z1)return true;}return false;
}));
const walks=[[-8.1,-51,-8.1,-29],[33.2,-51,33.2,-29],[-6,-16.6,11,-16.6],[14,-16.6,31,-16.6],[lot.walk+.7,-22,lot.walk+.7,-58],[lot.walk-.7,-57.5,lot.walk-.7,-29],
 [-8,-59.9,2,-59.9],[-8,-66.6,2,-66.6],[17.5,-60.2,31,-60.2],[-33.9,-105,-33.9,-70],[33.9,-88,33.9,-62],[-30,-66.6,-16,-66.6]];
for(const [x,z,bx,bz]of walks)city.pedestrians.push({start:{x,y:.12,z},end:{x:bx,y:.12,z:bz}});
// About two thirds of the bays are taken; accessible and trolley bays stay clear.
city.cars=city.cars.filter((c:any)=>!inside(c.x,c.z));
const colors=['#c1bcb1','#455563','#8c4a3f','#e4e2da','#3e5b52','#7a8790'];let parked=0;
lot.rows.forEach((z:number,row:number)=>{for(const side of [-1,1])for(let i=0;i<lot.perHalf;i++){
 const x=lot.walk+side*(lot.walkWidth/2+(i+.5)*lot.bay),pick=(row*31+i*17+(side>0?11:0)*7+i*i*5)%100;
 const trolley=row===3&&side<0&&i===3||row===1&&side>0&&i===3;
 if(trolley||row===4&&i<2||pick>=66)continue;
 city.cars.push({x,z,lotX:x,lotZ:z,color:colors[pick%colors.length],style:pick%2?'sedan':'hatchback'});parked++;
}});
city.trees=city.trees.filter((t:any)=>!inside(t.x,t.z));
const planting:[number,number,number][]=[];
for(const z of [-19.6,-30.2,-35,-45.6,-50.4])for(const x of [lot.x0+.45,lot.x1-.45])planting.push([x,z,.62]);
for(const z of [-93,-97.5,-102,-106.5])planting.push([13.2,z,.85]);
planting.forEach(([x,z,scale],n)=>city.trees.push({x,y:0,z,scale,angle:0,width:0,seed:1200+n*12+[0,1,5,3][n%4],palette:0,style:0}));
fs.writeFileSync(file,JSON.stringify(city));
console.log(`MALL_CAMPUS_DATA ${city.traffic.length} road circuits, ${city.pedestrians.length} walks, ${parked} cars in ${lot.rows.length*lot.perHalf*2} bays, ${planting.length} trees.`);
