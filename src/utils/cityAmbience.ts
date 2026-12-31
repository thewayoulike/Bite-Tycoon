import {soundEngine} from './audio';

/** What can be heard where the camera is, each from 0 (not at all) to 1. Sent by the Unity city a few times a second. */
export type CityHearing={sea:number;surf:number;fall:number;road:number;green:number;wind:number;rain:number;night:number;inside:number;motor:number};
const KEYS=['sea','surf','fall','road','green','wind','rain','night','inside','motor'] as const;
/** Reads a message from the city. Anything that is not a sound report gives null. */
export function cityHearing(message:unknown):CityHearing|null{
 if(!message||typeof message!=='object'||(message as {type?:unknown}).type!=='sound')return null;
 const heard={} as CityHearing;for(const key of KEYS){const value=(message as Record<string,unknown>)[key];heard[key]=typeof value==='number'&&Number.isFinite(value)?Math.min(1,Math.max(0,value)):0;}
 return heard;
}
/** Loudness of every layer. Walls take most of the street away; birds and crickets share the day; rain hushes the birds. */
export function ambienceLevels(h:CityHearing){
 const walls=1-.86*h.inside,day=1-h.night;
 return {sea:h.sea*(.10+.24*h.surf)*walls,foam:h.sea*h.surf*h.surf*.075*walls,fall:h.fall*.30*walls,road:h.road*(.62+.38*day)*.17*walls,wind:(.012+.07*h.wind)*walls,rain:h.rain*.13*(1-.55*h.inside),motor:h.motor*.085*walls,birds:h.green*day*(1-h.rain)*(1-h.inside),crickets:h.green*h.night*(1-h.rain)*.022*(1-h.inside),tone:18000*(1-h.inside)+520*h.inside};
}
type Layer={gain:GainNode;filter?:BiquadFilterNode};

/** The background sound of the city, made from filtered noise and a few oscillators: no sound files. */
class CityAmbience{
 private ctx?:AudioContext;private out?:GainNode;private walls?:BiquadFilterNode;private layers:Record<string,Layer>={};private motor?:OscillatorNode[];
 private heard:CityHearing|null=null;private last=0;private birdDue=0;private timer?:ReturnType<typeof setInterval>;
 hear(message:unknown){const heard=cityHearing(message);if(!heard)return;this.heard=heard;this.last=Date.now();if(!this.timer)this.timer=setInterval(()=>this.step(),200);}
 stop(){if(this.timer)clearInterval(this.timer);this.timer=undefined;this.heard=null;if(this.ctx&&this.out)this.out.gain.setTargetAtTime(0,this.ctx.currentTime,.15);}
 private noise(ctx:AudioContext,seconds:number,soft:boolean){
  const n=Math.floor(ctx.sampleRate*seconds),buffer=ctx.createBuffer(2,n,ctx.sampleRate),lap=Math.floor(ctx.sampleRate*.5);
  for(let c=0;c<2;c++){const d=buffer.getChannelData(c);let low=0;for(let i=0;i<n;i++){const w=Math.random()*2-1;low=(low+.02*w)/1.02;d[i]=soft?low*3.5:w*.5;}
   // The end melts into the start, so the loop has no click.
   for(let i=0;i<lap;i++){const t=i/lap;d[n-lap+i]=d[n-lap+i]*(1-t)+d[i]*t;}}
  const source=ctx.createBufferSource();source.buffer=buffer;source.loop=true;source.loopStart=.5;source.loopEnd=seconds;source.start(0,Math.random()*seconds);return source;
 }
 private build(){
  // Browsers only allow sound after the player has clicked something.
  if(typeof window==='undefined'||!window.AudioContext||navigator.userActivation&&!navigator.userActivation.hasBeenActive)return false;
  const ctx=this.ctx=new AudioContext();this.out=ctx.createGain();this.out.gain.value=0;this.walls=ctx.createBiquadFilter();this.walls.type='lowpass';this.walls.connect(this.out);this.out.connect(ctx.destination);
  const rough=this.noise(ctx,7.3,false),soft=this.noise(ctx,9.1,true);
  const layer=(name:string,source:AudioNode,type:BiquadFilterType,frequency:number,q=.5)=>{const filter=ctx.createBiquadFilter(),gain=ctx.createGain();filter.type=type;filter.frequency.value=frequency;filter.Q.value=q;gain.gain.value=0;source.connect(filter);filter.connect(gain);gain.connect(this.walls!);this.layers[name]={gain,filter};};
  layer('sea',soft,'lowpass',620);layer('foam',rough,'highpass',2600);layer('fall',rough,'bandpass',900,.35);layer('road',soft,'bandpass',170,.6);layer('wind',soft,'bandpass',420,1.4);layer('rain',rough,'highpass',3400);
  // A motorbike: two rough tones a little apart through a throttled filter.
  const engine=ctx.createGain();engine.gain.value=.5;this.motor=[62,93.5].map(f=>{const o=ctx.createOscillator();o.type='sawtooth';o.frequency.value=f;o.connect(engine);o.start();return o;});layer('motor',engine,'lowpass',420,2);
  // Crickets: a high tone chopped by a fast and a slow beat.
  const chirp=ctx.createOscillator(),chop=ctx.createGain(),beat=ctx.createOscillator(),deep=ctx.createGain();chirp.frequency.value=4300;beat.type='square';beat.frequency.value=17;deep.gain.value=.5;chop.gain.value=.5;beat.connect(deep);deep.connect(chop.gain);chirp.connect(chop);chirp.start();beat.start();layer('crickets',chop,'bandpass',4300,2);
  return true;
 }
 private bird(level:number){
  const ctx=this.ctx!,pan=ctx.createStereoPanner(),base=2300+Math.random()*1900,notes=2+Math.floor(Math.random()*4),kind=Math.random();pan.pan.value=Math.random()*1.6-.8;pan.connect(this.walls!);let t=ctx.currentTime+.05;
  for(let i=0;i<notes;i++){const o=ctx.createOscillator(),g=ctx.createGain(),long=.07+Math.random()*.09,f=base*(1+(Math.random()-.5)*.22);o.frequency.setValueAtTime(f,t);o.frequency.exponentialRampToValueAtTime(f*(kind<.5?1.35:.74),t+long);g.gain.setValueAtTime(.0001,t);g.gain.exponentialRampToValueAtTime(.022*level+.0002,t+long*.3);g.gain.exponentialRampToValueAtTime(.0001,t+long);o.connect(g);g.connect(pan);o.start(t);o.stop(t+long+.02);if(i===notes-1)o.onended=()=>pan.disconnect();t+=long+.03+Math.random()*.08;}
 }
 private step(){
  const quiet=!this.heard||!soundEngine.enabled||document.hidden||Date.now()-this.last>2500;
  if(!this.ctx){if(quiet||!this.build())return;}
  const ctx=this.ctx!,now=ctx.currentTime;if(quiet){this.out!.gain.setTargetAtTime(0,now,.2);return;}
  if(ctx.state==='suspended')void ctx.resume();
  const h=this.heard!,to=ambienceLevels(h);this.out!.gain.setTargetAtTime(soundEngine.volume*1.3,now,.6);this.walls!.frequency.setTargetAtTime(to.tone,now,.25);
  for(const name of ['sea','foam','fall','road','wind','rain','motor','crickets'] as const)this.layers[name].gain.gain.setTargetAtTime(to[name],now,name==='motor'?.18:.35);
  // A breaking wave sounds brighter than one drawing back; an approaching motorbike sounds higher than one leaving.
  this.layers.sea.filter!.frequency.setTargetAtTime(320+780*h.surf,now,.3);this.motor!.forEach((o,i)=>o.frequency.setTargetAtTime([62,93.5][i]*(1+.55*h.motor),now,.3));
  if(to.birds>.05&&now>this.birdDue){this.birdDue=now+1.2+Math.random()*5/Math.max(.25,to.birds);this.bird(to.birds);}
 }
 /** For checks: how loud every layer is right now. */
 levels(){return this.ctx?{state:this.ctx.state,out:this.out!.gain.value,...Object.fromEntries(Object.entries(this.layers).map(([k,l])=>[k,l.gain.gain.value]))}:null;}
}
export const cityAmbience=new CityAmbience();
