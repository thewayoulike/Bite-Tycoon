import test from 'node:test';
import assert from 'node:assert/strict';
import {ambienceLevels,cityHearing} from '../src/utils/cityAmbience';
const at=(v:object)=>ambienceLevels(cityHearing({type:'sound',...v})!);
test('only sound reports from the city are heard, and their numbers stay in range',()=>{
 assert.equal(cityHearing({type:'performance',fps:30}),null);assert.equal(cityHearing('sound'),null);assert.equal(cityHearing(null),null);
 const h=cityHearing({type:'sound',sea:9,fall:-2,road:'loud',night:NaN})!;assert.deepEqual([h.sea,h.fall,h.road,h.night,h.motor],[1,0,0,0,0]);
});
test('places sound like themselves',()=>{
 assert.ok(at({sea:1,surf:1}).sea>at({sea:1,surf:0}).sea*2,'a breaking wave is louder than the backwash');
 assert.equal(at({road:1}).fall,0);assert.ok(at({fall:1}).fall>.2);
 assert.ok(at({green:1}).birds>0&&at({green:1}).crickets===0);assert.ok(at({green:1,night:1}).crickets>0&&at({green:1,night:1}).birds===0);
 assert.equal(at({green:1,rain:1}).birds,0);
 const street=at({road:1}),room=at({road:1,inside:1});assert.ok(room.road<street.road*.2&&room.tone<1000);
});
