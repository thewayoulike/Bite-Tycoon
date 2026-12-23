import test from 'node:test';
import assert from 'node:assert/strict';
import {Vector3} from 'three';
import {INITIAL_STATE,type Table} from '../src/hooks/useGameLoop';
import {createEmpire,unlockTestDistrict} from '../src/empire/empire';
import {
  TABLE_POSITIONS,
  layoutProblem,
  walkingPath,
  customerSeatPath,
  canWalkStraight,
  separateAgents,
  storedPos,
} from '../src/restaurantLayout';
import {supermarketBrowseSeconds,supermarketTravelSeconds} from '../src/empire/supermarketLayout';
import {
  registerLinearCar,
  unregisterLinearCar,
  stepLinearCar,
  isTrafficGreen,
  advanceTrafficClock,
} from '../src/graphics/cityTraffic';
import {
  STREET_BUILDING_BOXES,
  constrainStreetCamera,
  streetZoomSpeed,
} from '../src/graphics/cityNavigation';
import {mapToMeters,RESTAURANT_SHELL} from '../src/graphics/propertyArchitecture';

const makeTables=():Table[]=>TABLE_POSITIONS.map((p,i)=>({
  id:`t-${i}`,
  x:p.x,
  y:p.y,
  customerId:null,
  isDirty:false,
}));

test('restaurant default table layout stays valid and outer edge seats remain reachable through doorway',()=>{
  const tables=makeTables();
  assert.equal(layoutProblem(tables),null);
  assert.ok(layoutProblem([{id:'bad',x:storedPos(16),y:storedPos(17)}])!==null,'wall-clipping x=16 should be rejected');
  assert.equal(canWalkStraight({x:0,z:27},{x:10,z:21},tables),false,'diagonal path must not pass through front brick wall');
  for(const t of tables){
    for(let seat=0;seat<4;seat++){
      const route=customerSeatPath(t,seat,tables);
      assert.ok(route.length>=2,`seat ${seat} on table ${t.id} should be reachable`);
      for(let i=1;i<route.length;i++){
        const a=route[i-1],b=route[i];
        if((a.z>23&&b.z<23)||(a.z<23&&b.z>23)){
          const crossT=(23-a.z)/(b.z-a.z),crossX=a.x+(b.x-a.x)*crossT;
          assert.ok(Math.abs(crossX)<=1.1,`route crossed front wall outside doorway at x=${crossX}`);
        }
      }
      for(const pt of route){
        assert.ok(pt.x>=-19.25&&pt.x<=19.25&&pt.z>=-8&&pt.z<=27,'route points must stay inside room bounds');
      }
    }
  }
});

test('8-way smoothed walking path clears tables and podium and staff separation resolves overlap',()=>{
  const tables=makeTables();
  const route=walkingPath({x:0,z:26},{x:10,z:4},tables);
  assert.ok(route.length>=2);
  for(let i=1;i<route.length;i++){
    assert.ok(canWalkStraight(route[i-1],route[i],tables),'smoothed segment must stay clear of obstacles');
  }
  const agents=[
    {id:'w1',x:0,y:10,state:'walking_to_table'},
    {id:'w2',x:0.15,y:10,state:'walking_to_kitchen'},
  ];
  separateAgents(agents,tables,0.55,0.4);
  assert.ok(Math.hypot(agents[1].x-agents[0].x,agents[1].y-agents[0].y)>0.6,'walking agents should push apart');
});

test('supermarket travel and browse times remain finite across all unlocked shelves and queue slots',()=>{
  const empire=unlockTestDistrict(createEmpire(structuredClone(INITIAL_STATE)),INITIAL_STATE);
  const shop=empire.district.businesses.shop;
  for(const shelf of shop.retail?.shelves??[]){
    const travel0=supermarketTravelSeconds(shop,shelf,0);
    const travel10=supermarketTravelSeconds(shop,shelf,10);
    assert.ok(Number.isFinite(travel0.browse)&&travel0.browse>1);
    assert.ok(Number.isFinite(travel0.checkout)&&travel0.checkout>1);
    assert.ok(Number.isFinite(travel10.checkout)&&travel10.checkout>1);
  }
  const b=supermarketBrowseSeconds(shop,shop.retail?.shelves[0]??'apples',shop.retail?.shelves.at(-1)??'bread');
  assert.ok(Number.isFinite(b)&&b>=1);
});

test('traffic coordinator enforces safe following gap and perpendicular red-light yield',()=>{
  const lead=registerLinearCar('x',22.5,1,0,30);
  const trail=registerLinearCar('x',22.5,1,-4.0,30);
  let prev=-4.0,after=prev;
  for(let f=1;f<=30;f++){prev=after;after=stepLinearCar(trail,0.05,1,f);}
  assert.ok(after<0,'trailing car must stop short of lead car bumper');
  assert.ok(Math.abs(after-prev)<0.005,'trailing car speed should damp to near zero behind blocked lead');
  unregisterLinearCar(lead);
  unregisterLinearCar(trail);

  // Advance clock into N/S green (7..13.4s) so E/W car stops before intersection x=25 stop line
  for(let i=1;i<=80;i++)advanceTrafficClock(0.1,1,100+i);
  assert.equal(isTrafficGreen('x'),false);
  const cross=registerLinearCar('x',22.5,1,17.2,30); // distToCenter = 25 - 17.2 = 7.8m, right at stop line
  let crossPrev=17.2,crossAfter=crossPrev;
  for(let f=1;f<=25;f++){crossPrev=crossAfter;crossAfter=stepLinearCar(cross,0.05,1,9999);}
  assert.ok(crossAfter<18.5,'red-phase approaching car should stop cleanly behind stop line');
  assert.ok(Math.abs(crossAfter-crossPrev)<0.02,'red-phase car should damp to a stop');
  unregisterLinearCar(cross);
});

test('street camera pushes outside building AABBs and adapts zoom smoothly',()=>{
  const pos=new Vector3(0,2.5,24); // inside diner box [-8.4..8.4, 17.2..34.2]
  const pushed=constrainStreetCamera(pos,STREET_BUILDING_BOXES);
  assert.equal(pushed,true);
  assert.ok(pos.z<=17.2-0.85+1e-6||pos.x<=-8.4-0.85+1e-6||pos.x>=8.4+0.85-1e-6,'camera must exit building footprint');
  assert.ok(streetZoomSpeed(100)>streetZoomSpeed(8));
});

test('property meter adapter maps restaurant and shop units deterministically',()=>{
  const [rx,rz]=mapToMeters(10,-10,'restaurant');
  assert.equal(rx,10*RESTAURANT_SHELL.scale);
  assert.equal(rz,-10*RESTAURANT_SHELL.scale);
  const [sx,sz]=mapToMeters(8,4,'shop');
  assert.equal(sx,6);
  assert.equal(sz,3);
});
