import test from 'node:test';
import assert from 'node:assert/strict';
import {buildAirport,buildAirliner,buildCoast,buildFishingBoat,buildLeisureBoat,cityGroundGeometry,flightPose,FLIGHT_SECONDS,coastEdge,MARINA_PIERS,HARBOR_SLIPS,MOVING_VESSELS,movingVesselPose,sampleBuoyancy} from '../src/graphics/airportAndCoast';
import {OUTER_LOTS} from '../src/graphics/outerCity';
import {LAND_PLOTS} from '../src/empire/propertyMarket';
import {createWaterSurface,createWaterRippleMap,waveHeight} from '../src/graphics/coastalWater';

test('airport and waterfront remain outside existing neighbourhoods and market parcels',()=>{
  assert.ok(OUTER_LOTS.every(l=>l.x>-260&&l.x<270&&l.z<270));
  assert.ok(LAND_PLOTS.every(p=>p.position[0]>-260&&p.position[0]<270&&p.position[2]<270));
  for(let x=-500;x<=300;x+=10)assert.ok(coastEdge(x)>290);
  const airport=buildAirport();airport.solid.computeBoundingBox();
  assert.ok(airport.solid.boundingBox!.min.x>300);
  Object.values(airport).forEach(g=>g.dispose());
});

test('detailed water stays within one small surface and one reusable ripple texture',()=>{
  const water=createWaterSurface(),ripples=createWaterRippleMap();
  assert.ok(water.index!.count/3<40000);
  assert.ok(water.getAttribute('position').array.every(Number.isFinite));
  assert.ok(water.getAttribute('normal').array.every(Number.isFinite));
  const data=ripples.image.data as Uint8Array;
  assert.ok(data.byteLength<=256*256*4);
  assert.ok(new Set(data).size>64,'ripples need tonal detail, not a flat normal map');
  water.dispose();ripples.dispose();
});
test('new scenery uses finite merged geometry within a bounded triangle budget',()=>{
  let triangles=0;
  for(const model of [buildAirport(),buildAirliner(),buildCoast(),buildFishingBoat(),buildLeisureBoat(false),buildLeisureBoat(true),{ground:cityGroundGeometry()}]){
    for(const g of Object.values(model)){
      assert.ok(g.getAttribute('position').count>0);
      assert.ok(g.getAttribute('position').array.every(Number.isFinite));
      assert.ok(g.getAttribute('normal').array.every(Number.isFinite));
      triangles+=(g.index?.count??g.getAttribute('position').count)/3;
      g.dispose();
    }
  }
  assert.ok(triangles<75000,'scenery must stay batched and light enough for the browser: '+triangles);
});
test('aircraft move continuously through runway and flying routes without teleporting at the loop',()=>{
  for(const coastal of [false,true]){
    const duration=coastal?210:FLIGHT_SECONDS;
    assert.ok(flightPose(0,coastal).position.distanceTo(flightPose(3,coastal).position)>2);
    assert.ok(flightPose(duration-.01,coastal).position.distanceTo(flightPose(.01,coastal).position)<1);
    assert.ok(flightPose(duration,coastal).position.distanceTo(flightPose(0,coastal).position)<1e-8);
    let maxBankJump=0,prevBank=flightPose(0,coastal).bank;
    for(let t=0;t<duration;t+=.5){
      const p=flightPose(t,coastal);
      assert.ok(p.position.y>=1.9);
      assert.ok([p.heading,p.pitch,p.bank,...p.position.toArray()].every(Number.isFinite));
      if(!coastal&&p.position.y<5){
        assert.ok(Math.abs(p.position.x-368)<2,'low aircraft must be aligned with the runway');
        assert.ok(Math.abs(p.bank)<1e-4,'runway roll must stay wing-level');
      }
      if(t>0)maxBankJump=Math.max(maxBankJump,Math.abs(p.bank-prevBank));
      prevBank=p.bank;
    }
    assert.ok(maxBankJump<.12,'aircraft roll bank should ramp smoothly without popping');
  }
});

test('harbor slips and moving vessels maintain hull clearance from marina piers and shore',()=>{
  for(const slip of HARBOR_SLIPS){
    assert.ok(slip.beam<=slip.slipWidth-1.2,`slip ${slip.kind} at x=${slip.x} lacks beam clearance`);
    assert.ok(slip.length<=slip.slipLength-1.0,`slip ${slip.kind} at z=${slip.z} lacks length clearance`);
    for(const finger of MARINA_PIERS.fingers){
      const distToFinger=Math.abs(slip.x-finger.x);
      assert.ok(distToFinger>=slip.beam*0.5+1.0,`vessel at x=${slip.x} overlaps pier finger x=${finger.x}`);
    }
    assert.ok(slip.z-slip.length*0.5>MARINA_PIERS.headwalk.maxZ+0.5);
  }
  for(let i=0;i<HARBOR_SLIPS.length;i++)for(let j=i+1;j<HARBOR_SLIPS.length;j++){
    const a=HARBOR_SLIPS[i],b=HARBOR_SLIPS[j];
    assert.ok(Math.abs(a.x-b.x)>=(a.beam+b.beam)*0.5+0.8,'moored boats must not touch neighbors');
  }
  for(const v of MOVING_VESSELS){
    for(let t=0;t<200;t+=5){
      const pose=movingVesselPose(v,t);
      assert.ok(pose.z>coastEdge(pose.x)+15,'moving vessels must stay well off the beach');
      assert.ok(pose.z>368||pose.x<-20||pose.x>95,'moving vessels must clear marina fingers');
    }
  }
});

test('wave height scales with wind and produces finite 3-point hull buoyancy',()=>{
  const samples=Array.from({length:8},(_,i)=>Math.abs(waveHeight(10+i*7,390,i*0.9,22)));
  const calm=Array.from({length:8},(_,i)=>Math.abs(waveHeight(10+i*7,390,i*0.9,2)));
  assert.ok(Math.max(...samples)>Math.max(...calm));
  const b=sampleBuoyancy(10,390,0.4,5.4,1.5,12.5,10);
  assert.ok([b.heave,b.pitch,b.roll].every(Number.isFinite));
  assert.ok(Math.abs(b.heave)<1.5&&Math.abs(b.pitch)<0.5&&Math.abs(b.roll)<0.6);
});

