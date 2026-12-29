#ifndef VEHICLE_FINISH_INCLUDED
#define VEHICLE_FINISH_INCLUDED
#include "RainRings.hlsl"
// How vehicles, boats, trains and planes look.
//  _Vehicle: 1 painted body, 2 lacquer and bright metal, 3 rubber and plastic
//            4 car, 5 van, 6 lorry cab, 7 coach, 8 aircraft and 9 boat windows with the room behind them
//            10 lamps, 11 ship lacquer, 12 aircraft skin, 13 carriage skin, 14 laid deck
// Roughness and metalness come from tools/build-vehicle-finish.py (bare metal .2 and metallic, paint .5, rust and dirt .9),
// grille, lamps, plates, tyres and brake discs from tools/build-vehicle-details.py. Vertex alpha is ambient occlusion.
TEXTURE2D(_VehicleFinish); SAMPLER(sampler_VehicleFinish);

struct Finish { half3 base; half rough,metal,coat,coatRough,shade; float3 normal; };

float4 FinishMap(float3 p,half3 n){
 half3 w=pow(abs(n),4);w/=w.x+w.y+w.z;
 return SAMPLE_TEXTURE2D(_VehicleFinish,sampler_VehicleFinish,p.zy/3)*w.x+SAMPLE_TEXTURE2D(_VehicleFinish,sampler_VehicleFinish,p.xz/3)*w.y+SAMPLE_TEXTURE2D(_VehicleFinish,sampler_VehicleFinish,p.xy/3)*w.z;
}
// Every vehicle in traffic is a hair wider than it is tall (1.002 and up, set in BusinessSharedCity.cs): that carries its own number, and says that somebody is driving.
// Parked ones are a hair narrower: nobody inside, lamps off. Whatever stands still is told apart by its place.
static float vehicleSeed=.3;static half vehicleDriven=0,vehicleParked=0;
float Lot(float n){return frac(sin(vehicleSeed*917.3+n*37.719)*43758.547);}
void ReadVehicle(){
 float4x4 m=GetObjectToWorldMatrix();float size=length(float3(m._m00,m._m10,m._m20))/length(float3(m._m01,m._m11,m._m21));
 vehicleDriven=size>1.0015&&size<1.0135?1:0;vehicleParked=size>.9990&&size<.9998?1:0;
 vehicleSeed=vehicleDriven>.5?round((size-1.002)*50000)/500:frac(dot(floor(float2(m._m03,m._m23)*2+.5),float2(.1373,.7311)));
}
// Three letters and three digits, each in its own place on the plate.
float4 PlateLetter(float2 at,float4 plate,float size){
 float2 q=(at-float2(.10,.19))/float2(.80,.62);if(q.x<=0||q.x>=1||q.y<=0||q.y>=1)return plate;
 float x=q.x*6.6,n=x<3?floor(x):x<3.6?-1:floor(x-.6);if(n<0)return plate;float2 cell=float2(frac(x<3?x:x-.6),q.y);
 float c=n<3?floor(Lot(n+1)*22.99):23+floor(Lot(n+1)*9.99);cell=clamp(cell,.03,.97);
 float2 where_=float2((fmod(c,12)+cell.x)/12,(2-floor(c/12)+cell.y)/6);
 float4 ink=SAMPLE_TEXTURE2D_LOD(_BaseMap,sampler_BaseMap,where_,clamp(log2(max(size*1.6,1e-4)),0,4));return ink.b<plate.b?ink:plate;
}
// One of the eight small parts. Returns tilt, shade and roughness; tile is 0 where the model has none.
float4 VehicleDetail(float2 uv,float2 ux,float2 uy,out int tile){
 tile=(int)floor(uv.x)-100;if(tile<1||tile>8){tile=0;return float4(.5,.5,1,.5);}
 float2 at=float2(uv.x-floor(uv.x),frac(uv.y));float size=max(length(float2(ux.x,uy.x)),length(float2(ux.y,uy.y)))*256;float lod=clamp(log2(max(size,1e-4)),0,5),edge=.5*exp2(lod)/256;
 at=clamp(at,edge,1-edge);float2 own=at;at=(at+float2((tile-1)%4,tile<5?3:2))*.25;
 float4 part=SAMPLE_TEXTURE2D_LOD(_BaseMap,sampler_BaseMap,at,lod);return tile==4?PlateLetter(own,part,size):part;
}
// Tilts a normal by a small map, using the direction the map runs in on screen.
float3 VehicleTilt(float3 n,float3 world,float2 uv,float2 tilt){
 float3 px=ddx(world),py=ddy(world);float2 ux=ddx(uv),uy=ddy(uv);
 if(max(abs(ux.x)+abs(uy.x),abs(ux.y)+abs(uy.y))>.9)return n;
 float3 a=cross(py,n),b=cross(n,px),t=a*ux.x+b*uy.x,s=a*ux.y+b*uy.y;float big=max(dot(t,t),dot(s,s));if(big<1e-12)return n;big=rsqrt(big);
 return normalize(n+(t*tilt.x+s*tilt.y)*big);
}
// kind as above. p is in metres above the road, ln the normal in the same frame.
Finish VehicleSurface(float kind,float3 p,float3 ln,half4 own,float2 uv,float3 world,float3 n,half3 base,half3 view){
 Finish f;f.base=base;f.normal=n;f.shade=lerp(.25,1,own.a);f.coat=0;f.coatRough=.06;
 float seen=max(length(ddx(p)),length(ddy(p)));int tile;float4 part=VehicleDetail(uv,ddx(uv),ddy(uv),tile);
 // Each paint colour starts elsewhere on the map, so neighbouring vehicles do not share their marks.
 float3 q=p+float3(2.1,0,1.3)*frac(dot(_BaseColor.rgb,float3(7.3,11.9,5.7)));float4 map=FinishMap(q,ln);
 // How sharply the panel bends here: paint wears through first along the edges.
 half bend=saturate(length(fwidth(ln))/max(length(fwidth(p)),1e-4)*.06-.35)*(1-smoothstep(.004,.02,seen));
 bool steel=kind>1.5&&kind<2.5&&own.b>own.r+.004&&own.r>.2&&own.r<.72&&own.b-own.r<.09;
 half dirty=kind>10.5&&kind<12.5?0:kind>12.5?.6:1,cavity=smoothstep(.75,.3,own.a);
 if(kind>13.5){ // Deck: narrow planks with dark caulking
  float x=p.x/.075,seam=abs(frac(x)-.5);half caulk=smoothstep(.40,.47,seam)*(1-smoothstep(.008,.03,seen));float id=floor(x);
  half grain=frac(sin(id*41.3)*917.1);f.base*=lerp(.84,1.12,grain)*lerp(.93,1.05,map.a);f.base=lerp(f.base,half3(.035,.032,.03),caulk*.85);f.rough=.62;f.metal=0;
 }else if(kind>2.5&&kind<3.5){f.rough=.85;f.metal=0;f.base*=lerp(.88,1.1,map.a);}
 else if(steel){f.rough=map.b;f.metal=1-smoothstep(.45,.75,f.rough);f.base=lerp(half3(.21,.085,.035),max(base,.5),f.metal);}
 else{
  // Chips and rust gather low down, where stones and salt reach; a few small ones sit higher. Edges show primer, then metal.
  float age=frac(dot(_BaseColor.rgb,float3(17.3,5.1,29.7)));if(dirty<.5)age=0;half old=smoothstep(.62,.95,age); // most cars are looked after, a few are not
  half worn=smoothstep(-.05,.05,map.a*.62-p.y*.95)*dirty*old,rub=bend*smoothstep(.5,.8,map.a+age*.25)*dirty*lerp(.35,1,old);
  half chip=max(map.g*worn*.8,rub*smoothstep(.3,.7,map.r+map.a*.5)),rust=smoothstep(.62,.8,map.r)*worn;
  f.rough=lerp(clamp(map.r,.42,.58),map.r,worn);f.metal=chip;f.base=lerp(f.base,f.base*.55+.16,rub*.6);
  f.base=lerp(f.base,half3(.56,.57,.58),chip);f.base=lerp(f.base,lerp(half3(.13,.05,.022),half3(.22,.10,.045),frac(map.r*9)),rust*.9);
  // Clear lacquer over the colour, finely scratched, with metal flakes under it in some colours.
  f.coat=saturate(1-chip-rust);f.coatRough=lerp(.04,.16,saturate(map.a*1.3-.3))+.05*map.g;
  half flakes=kind<1.5?step(.38,frac(dot(_BaseColor.rgb,float3(5.3,9.7,3.1)))):0;
  if(flakes>0){half face=saturate(dot(n,view));f.base*=lerp(.72,1.18,face*face);f.metal=max(f.metal,.35);
   float3 cell=floor(p*420);half spark=frac(sin(dot(cell,float3(12.99,78.23,37.7)))*43758.5);f.base*=1+step(.93,spark)*1.1*(1-smoothstep(.0008,.003,seen));}
 }
 if(kind>11.5&&kind<13.5){ // Panel joints with rows of rivets
  float pitch=kind<12.5?1.86:2.4,z=abs(frac(p.z/pitch)-.5)*pitch,width_=max(.006,seen);half joint=(1-smoothstep(width_,width_*2,pitch*.5-z))*saturate(.012/width_);
  float2 r=float2(pitch*.5-z-.035,(frac((p.y+p.x*.4)/.07)-.5)*.07);half rivet=(1-smoothstep(.005,.009,length(r)))*(1-smoothstep(.003,.008,seen));f.base*=1-joint*.55-rivet*.3;
 }
 if(kind>9.5&&kind<10.5&&tile==0)f.rough=-1; // lettering and plain lights
 if(tile>0){
  float2 tilt=(part.rg*2-1);half near=1-smoothstep(.01,.05,seen);f.normal=VehicleTilt(n,world,uv,-tilt*(tile==5||tile==6?1.3:.95));f.rough=part.a;f.coat=0;f.shade*=tile==4?1:part.b;
  if(tile==1){f.metal=step(part.a,.5)*.8;f.base=lerp(half3(.012,.013,.014),half3(.30,.31,.32),f.metal);}
  else if(tile==3){f.base*=lerp(1,.6,part.b);f.coat=1;f.metal=0;}
  else if(tile==4){f.base=lerp(half3(.02,.025,.05),base,part.b);f.metal=0;f.rough=.3;}
  else if(tile==8){f.metal=.9;}
 }
 // Road film: thickest on the sills and in the wheel arches, and a thin dust on level panels.
 if(kind<3.5||kind>12.5&&kind<13.5){
  half dirt=saturate(smoothstep(.95,.18,p.y)*(.35+map.a*.95)-.18)*.8;dirt=max(dirt,smoothstep(.62,.9,map.a)*saturate(n.y)*.22);dirt=max(dirt,cavity*smoothstep(1.1,.3,p.y)*.45)*dirty;if(tile==4||tile==2||tile==3)dirt*=.4;
  f.base=lerp(f.base,half3(.17,.14,.105),dirt*.75);f.rough=lerp(f.rough,.9,dirt);f.metal*=1-dirt;f.coat*=1-dirt;
 }
 // Wet weather lies on everything as one more smooth layer.
 if(_CityRain>.02&&kind<3.5){half film=saturate(_CityRain*1.5)*(.5+.5*saturate(n.y));f.base*=1-.25*film*(1-f.metal);f.coat=max(f.coat,film);f.coatRough=lerp(f.coatRough,.05,film);}
 return f;
}
half VehicleGlint(half rough,float nl,float nv,float nh){float a=max(rough*rough,.004),a2=a*a,d=nh*nh*(a2-1)+1,k=a*.5;return a2/(d*d)*.25/((nl*(1-k)+k)*(nv*(1-k)+k));}
half3 VehicleSky(float3 way,half rough,half night){
 // A simple sky over dark street: a crisp horizon on smooth surfaces, an even glow on rough ones.
 half up=way.y,edge=lerp(.06,1.2,rough);half3 sky=lerp(half3(.62,.70,.76),half3(.24,.40,.62),saturate(up*1.2)*(1-rough*.6));
 return CitySky(way,rough,lerp(half3(.13,.13,.125),sky,smoothstep(-edge,edge,up))*(1-night*.8));
}
// Sun and sky answering to those values, first off the clear lacquer and then, with what is left, off the paint or metal below.
half3 VehicleLight(Finish f,float3 smooth_,half3 view,Light light,half3 ambient,half night){
 float3 n=f.normal,h=normalize(light.direction+view);half3 f0=lerp(half3(.04,.04,.04),f.base,f.metal);
 float nl=saturate(dot(n,light.direction)),nv=max(dot(n,view),.05),nh=saturate(dot(n,h)),lh=pow(1-saturate(dot(h,view)),5);half3 sun=light.color*light.shadowAttenuation;
 half3 direct=(f.base*(1-f.metal)+min(VehicleGlint(f.rough,nl,nv,nh),24)*(f0+(1-f0)*lh))*sun*nl;
 half3 rim=f0+(max(1-f.rough,f0)-f0)*pow(1-nv,5),under=direct+(f.base*(1-f.metal)*ambient+VehicleSky(reflect(-view,n),f.rough,night)*rim*(1-f.rough*.55))*f.shade;
 if(f.coat<=0)return under;
 float cv=max(dot(smooth_,view),.04),cl=saturate(dot(smooth_,light.direction));half fresnel=(.065+.935*pow(1-cv,4.5))*f.coat;
 half3 over=VehicleSky(reflect(-view,smooth_),f.coatRough,night)*fresnel*lerp(.35,1,f.shade)+sun*cl*min(VehicleGlint(f.coatRough,cl,cv,saturate(dot(smooth_,h))),40)*(.04+.96*lh)*f.coat;
 return under*(1-fresnel)+over;
}
// People in the vehicle, as rounded bodies: near where the line of sight goes in, three rows of two seats. Returns how far away they are, or the far side.
float Body(float3 p,float3 d,float3 c,float3 r,inout float near_,out float3 n){
 float3 o=(p-c)/r,e=d/r;float a=dot(e,e),b=dot(o,e),k=dot(o,o)-1,h=b*b-a*k;n=0;if(h<=0)return 0;float t=(-b-sqrt(h))/a;if(t<=.01||t>=near_)return 0;near_=t;n=normalize((o+e*t)/r);return 1;
}
float Riders(float kind,float rows,float4 room,float3 seat,float3 p,float3 d,float t,half3 lit,inout half3 c){
 if(vehicleDriven<.5||kind>7.5)return t;bool coach=kind>6.5;float row=round((p.z-seat.x)/room.w),low=coach?-5:0,high=coach?5:rows;row=clamp(row,low+1,max(low+1,high-1));float3 n;
 [unroll]for(int i=-1;i<2;i++)for(int s=-1;s<2;s+=2){
  float r=row+i;if(r<low-.5||r>high+.5)continue;bool driver=s>0&&r==low;float id=(r+7)*2+s;if(!driver&&Lot(id+20)>(coach?.6:r<.5?.5:.32))continue;
  float tall=(Lot(id+40)-.5)*.07;float3 at=float3(s*room.x*.5,seat.y+tall,seat.x+r*room.w-.13);if(abs(dot(at-p,normalize(cross(d,float3(0,1,0)))))>.45)continue;
  float skin=Lot(id+60),hair=Lot(id+80),cloth=Lot(id+100);
  half3 face=skin<.3?half3(.80,.58,.45):skin<.55?half3(.62,.41,.29):skin<.8?half3(.42,.26,.17):half3(.22,.13,.09);
  half3 locks=hair<.45?half3(.035,.028,.025):hair<.7?half3(.13,.075,.04):hair<.85?half3(.42,.28,.13):half3(.42,.41,.40);
  half3 coat=cloth<.2?half3(.60,.13,.11):cloth<.4?half3(.14,.25,.46):cloth<.55?half3(.75,.73,.68):cloth<.7?half3(.16,.36,.27):cloth<.85?half3(.68,.47,.14):half3(.10,.10,.12);
  half3 soft=lit*2.7;
  // Chest, shoulders and upper arms; the front seats wear their belts.
  bool chest=Body(p,d,at+float3(0,-.29,0),float3(.165,.27,.115),t,n)>0;if(chest)c=coat*soft*(.62+.40*n.y);
  if(Body(p,d,at+float3(0,-.105,.005),float3(.205,.088,.098),t,n)>0){chest=true;c=coat*soft*(.60+.42*n.y);}
  if(chest&&r<low+.5&&n.z<-.05){float2 q=(p+d*t).xy-at.xy;if(abs(q.x-s*(.125+(q.y+.07)*.62))<.021)c=half3(.035,.035,.04)*soft;}
  [unroll]for(int u=-1;u<2;u+=2)if(Body(p,d,at+float3(u*.188,-.215,-.02),float3(.047,.135,.06),t,n)>0)c=coat*soft*(.52+.42*n.y);
  if(Body(p,d,at+float3(0,.03,-.005),float3(.05,.08,.05),t,n)>0)c=face*soft*.6;
  if(Body(p,d,at+float3(0,.135,-.02),float3(.073,.108,.088),t,n)>0){c=face*soft*(.68+.4*n.y);float3 h=p+d*t-at-float3(0,.135,-.02);if(n.z<-.4){float2 e=float2(abs(h.x)-.027,h.y-.010);if(dot(e/float2(.0105,.0062),e/float2(.0105,.0062))<1)c=half3(.02,.018,.016);else if(abs(e.y-.019)<.0035&&abs(e.x)<.014)c=lerp(c,locks*soft,.7);else if(abs(h.y+.046)<.0045&&abs(h.x)<.021)c*=half3(.66,.42,.42);else if(abs(h.x)<.008&&h.y<-.004&&h.y>-.026)c*=1.12;}}
  if(Body(p,d,at+float3(0,.165+.02*step(.6,skin*hair*2),.02),float3(.085,.10,.092),t,n)>0)c=locks*soft*(.7+.5*n.y);
  if(cloth*hair>.33&&Body(p,d,at+float3(0,.08,.045),float3(.088,.15,.07),t,n)>0)c=locks*soft*(.7+.4*n.y); // long hair
  if(driver){ // arms on the wheel
   [unroll]for(int e=-1;e<2;e+=2)if(Body(p,d,at+float3(e*.17,-.19,-.20),float3(.045,.06,.21),t,n)>0)c=(n.z<-.75?face:coat)*soft*(.6+.45*n.y);
   float w=(at.z-.40-p.z)/(abs(d.z)<1e-4?1e-4:d.z);if(w>.01&&w<t){float2 q=(p+d*w).xy-at.xy-float2(0,-.17);float o=length(q);if(o>.155&&o<.182||o<.155&&abs(q.y)<.016){t=w;c=half3(.03,.03,.032)*lit*2;}}
  }
 }
 return t;
}
// Windows: the sky in the pane, and behind it a room worked out along the line of sight, with seats, floor and the far windows.
half3 VehicleGlass(float kind,float3 p,float3 way,float3 n,half3 view,Light light,half3 ambient,half night,float seed){
 // The glass of a door mirror looks straight back and stands outside the body: silver, nothing behind it.
 if(kind<7.5&&abs(p.x)>(kind<4.5?.885:kind<5.5?.95:1.12)&&abs(TransformWorldToObjectDir(n).z)>.8)return CityReflection(reflect(-view,n),0,VehicleSky(reflect(-view,n),0,night))*half3(.90,.94,.95)+light.color*pow(saturate(dot(n,normalize(light.direction+view))),300)*2;
 float4 room;float3 seat; // half width, floor, roof, seat spacing / first seat, seat top, half seat width
 float rows=0; // rows of seats behind the first
 if(kind<4.5){ // saloon, hatchback, luxury, 4x4, pickup, sports car, coupe: low roofs put the seats lower, long cabins further apart
  int cabin=(int)round((kind-4)*20);rows=cabin<4?1:0;
  if(cabin==0){room=float4(.80,.34,1.40,.74);seat=float3(.33,1.00,.25);}
  else if(cabin==1){room=float4(.80,.34,1.50,.85);seat=float3(.30,1.06,.25);}
  else if(cabin==2){room=float4(.82,.34,1.42,.82);seat=float3(.36,1.00,.26);}
  else if(cabin==3){room=float4(.84,.46,1.68,.92);seat=float3(.15,1.22,.26);}
  else if(cabin==4){room=float4(.84,.46,1.66,.90);seat=float3(.28,1.20,.26);}
  else if(cabin==5){room=float4(.80,.24,1.13,.80);seat=float3(.44,.79,.25);}
  else{room=float4(.80,.26,1.25,.85);seat=float3(.62,.89,.25);}
 }
 else if(kind<5.5){room=float4(.86,.42,1.98,1.05);seat=float3(-.35,1.38,.27);}
 else if(kind<6.5){room=float4(1.10,1.10,2.92,1.5);seat=float3(-2.62,2.12,.30);if(kind>6.02){room.yzw*=.82;seat.xy*=.82;}}
 else if(kind<7.5){room=float4(1.20,1.05,3.0,.92);seat=float3(.3,2.05,.40);}
 else if(kind<8.5){room=float4(1.72,.75,2.75,.82);seat=float3(.2,1.72,.50);}
 else{room=float4(1.5,.75,3.4,1.9);seat=float3(.4,1.75,.45);}
 float3 d=normalize(way);float side=sign(d.x+1e-5);p.x=clamp(p.x,-room.x+.005,room.x-.005);p.y=clamp(p.y,room.y+.01,room.z-.01);
 float across=(side*room.x-p.x)/(d.x+1e-5*side),level=((d.y>0?room.z:room.y)-p.y)/(abs(d.y)<1e-4?1e-4:d.y),t=min(across,level);half3 c;float3 at=p+d*t;
 half3 sunny=light.color*light.shadowAttenuation*.10,lit=ambient*.42+sunny;half lamps=night*(kind>6.5?step(.25,seed):0);lit+=half3(1.05,.86,.60)*lamps*.75;
 half glow=0;
 if(across<level){ // the far side: windows above, trim below
  half window=smoothstep(.0,.03,at.y-(room.y+(room.z-room.y)*.52))*smoothstep(.0,.03,room.z-.10-at.y)*smoothstep(.05,.08,abs(frac((at.z-seat.x)/room.w+.5)-.5)*room.w);
  c=lerp(half3(.12,.115,.11)*lit,VehicleSky(TransformObjectToWorldDir(d),.35,night)*.55,window);
 }else c=(d.y>0?half3(.42,.41,.39):half3(.045,.045,.05))*lit*(d.y>0?1+lamps*1.6:1);
 // Seat backs stand across the vehicle at even spacing; the first ones the ray meets are enough.
 float dir=sign(d.z+1e-5),k=(p.z-seat.x)/room.w;k=dir>0?ceil(k):floor(k);
 [unroll]for(int i=0;i<3;i++){
  float z=seat.x+(k+dir*i)*room.w,tz=(z-p.z)/(abs(d.z)<1e-4?1e-4*dir:d.z);if(tz<=0||tz>=t)continue;float3 s=p+d*tz;
  bool dash=kind<6.5&&z<seat.x-.5;if(kind<6.5&&(z<seat.x-1.6*room.w||z>seat.x+(rows+.5)*room.w))continue;
  float x=dash?0:abs(abs(s.x)-room.x*.5),wide=dash?room.x:seat.z,top=dash?seat.y-.27:seat.y-.06;
  bool back=x<wide&&s.y<top-.10*pow(x/wide,6),head=!dash&&x<(s.y>seat.y-.03?.095:.04)&&s.y<seat.y+.09&&s.y>=top-.01;
  if(back||head){half round_=1-.45*pow(x/max(wide,.01),2);c=(dash?half3(.05,.05,.055):half3(.16,.155,.15)*(kind>6.5&&kind<8.5?half3(.55,.8,1.15):1))*lit*round_*lerp(.55,1.15,saturate((s.y-room.y)/(top-room.y)));t=tz;break;}
 }
 t=Riders(kind,rows,room,seat,p,d,t,lit+night*half3(.035,.04,.05),c);
 c*=exp(-t*.16);
 half nv=saturate(dot(n,view)),fresnel=.15+.83*pow(1-nv,3.8);float3 h=normalize(light.direction+view);
 half3 tint=half3(.60,.68,.67);
 return c*tint*(1-fresnel)+CityReflection(reflect(-view,n),.02,VehicleSky(reflect(-view,n),.03,night))*fresnel*1.05+light.color*light.shadowAttenuation*min(VehicleGlint(.07,saturate(dot(n,light.direction)),max(nv,.05),saturate(dot(n,h))),40)*.05*saturate(dot(n,light.direction));
}
// Lamps: chrome bowls and lenses behind clear plastic. They shine after dark.
half3 VehicleLamp(Finish f,float3 n,half3 own,half3 view,Light light,half3 ambient,half night){
 night*=1-vehicleParked;
 if(f.rough<0)return own*(ambient*.8+light.color*light.shadowAttenuation*saturate(dot(n,light.direction))*.6+.18+night*1.5);
 half bowl=step(f.rough,.2);f.base=lerp(half3(.045,.05,.055),lerp(half3(.75,.77,.8),own,.25),bowl);f.metal=.85;f.rough=bowl?.12:.35;f.coat=1;f.coatRough=.03;half3 c=VehicleLight(f,n,view,light,ambient,night);
 return c+own*(.06+night*2.8)*(bowl>.5?1:.06)*lerp(.35,1,f.shade);
}
#endif
