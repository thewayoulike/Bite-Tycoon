#ifndef CITY_BUILDING_GLASS
#define CITY_BUILDING_GLASS
// Windows with a real room behind them: the eye's ray is followed to the walls, floor, ceiling and furniture, so rooms shift as the camera moves.
// Panes made by tools/build-city-look.py say how wide and high they are. Older glass falls back to an even grid of rooms.
float GlassHash(float3 p){p=frac(p*float3(.1031,.1030,.0973));p+=dot(p,p.yxz+33.33);return frac((p.x+p.y)*p.z);}
half3 BuildingGlass(float3 at,float2 uv,half3 n,half3 view,half3 tint,half warm,Light light,half3 ambient,half night){
 float3 side=normalize(cross(float3(0,1,0),n));float w,h,tag=0;float2 p;float dux=ddx(uv.x),duy=ddy(uv.x);float3 px=ddx(at),py=ddy(at);float pixel=max(length(px),length(py));
 bool own=uv.x>20&&uv.y>20;
 if(own){float2 k=floor((uv+20)/40);p=uv-40*k;h=max(.5,floor((k.x-1)/16)*.25);w=max(.25,(k.y-1)*.25);tag=fmod(k.x-1,16);side*=sign(dux*dot(px,side)+duy*dot(py,side)+1e-9);}
 else{w=2.4;h=1.9;p=float2(dot(at,side),at.y-1.6);float2 k=floor(p/float2(3,3.2)+.5);p-=k*float2(3,3.2);tag=k.x+k.y*7;}
 float3 middle=at-side*p.x-float3(0,p.y,0);float seed=GlassHash(floor(middle*.8+.37)+tag*3.7),seed2=frac(seed*57.31),seed3=frac(seed*131.7);
 bool shop=h>2.05;float R=max(w*.5+.35,1.6),D=shop?4.6:3.4,low=shop?-h*.5-.12:-h*.5-.75,high=max(h*.5+.35,low+2.5);
 float3 e=float3(dot(-view,side),-view.y,max(.06,dot(view,n)));float3 o=float3(clamp(p.x,-R+.01,R-.01),clamp(p.y,low+.01,high-.01),0);
 float tx=((e.x>0?R:-R)-o.x)/(abs(e.x)<1e-4?1e-4:e.x),ty=((e.y>0?high:low)-o.y)/(abs(e.y)<1e-4?1e-4:e.y),tz=D/e.z,t=min(tx,min(ty,tz));float3 q=o+e*t;
 half3 paint=seed2<.25?half3(.62,.58,.50):seed2<.5?half3(.46,.53,.52):seed2<.75?half3(.60,.50,.44):half3(.55,.56,.60);half3 c;half detail=1-smoothstep(.05,.22,pixel);
 if(t==ty)c=e.y>0?half3(.66,.65,.62):lerp(half3(.20,.13,.08),half3(.34,.31,.27),step(.55,seed3))*(1+.12*detail*sin(q.x*21));
 else if(t==tz){
  c=paint;
  if(shop){ // stocked shelves along the back wall
   float2 s=float2(q.x/.24,(q.y-low)/.52);float2 cell=floor(s),f=frac(s);half goods=step(f.y,.35+.4*GlassHash(float3(cell,seed*9)))*step(.08,f.x)*step(f.x,.92)*step(q.y,low+2.3)*step(low+.15,q.y);
   half3 pack=.18+.5*half3(GlassHash(float3(cell,3+seed)),GlassHash(float3(cell,5+seed)),GlassHash(float3(cell,7+seed)));c=lerp(paint*.55,pack,goods*detail)+(1-detail)*step(q.y,low+2.3)*(-.12);c*=lerp(1,.45,step(.9,f.y)*detail*step(q.y,low+2.4));
  }else{float2 a=abs(q.xy-float2((seed3-.5)*1.4,low+1.65));half inside=step(a.x,.42)*step(a.y,.30);c=lerp(c,half3(.08,.07,.06),step(a.x,.47)*step(a.y,.35));c=lerp(c,half3(.30,.34,.36)+.2*half3(seed,seed2,seed3)*(1-a.y),inside);}
 }else c=paint*.82;
 // One row of furniture across the room: a counter, a sofa or a table with a lamp or plant.
 float zf=D*(shop?.42:.56),tf=zf/e.z;if(tf<t){
  float3 s=o+e*tf;float x=s.x-(seed-.5)*R*.7,y=s.y-low;half body=step(abs(x),shop?1.25:.85)*step(y,shop?1.02:.78),back=shop?0:step(abs(x),.85)*step(y,.98)*step(.55,seed2);
  float2 l=float2(x-1.12,y-1.25);half lamp=(1-step(.5,length(l*float2(3.0,2.6))))*(shop?0:1);half stem=step(abs(x-1.12),.025)*step(y,1.2)*(shop?0:1);
  half3 cloth=seed3<.33?half3(.22,.30,.33):seed3<.66?half3(.40,.25,.18):half3(.30,.31,.24);
  if(body+back>0){c=cloth*(.65+.5*saturate(y));t=tf;q=s;}else if(lamp>0){c=lerp(half3(.55,.50,.40),half3(1.6,1.25,.75),max(warm*.5,night*warm));t=tf;q=s;}else if(stem>0){c=.06;t=tf;q=s;}
 }
 half deep=saturate(q.z/D);half3 day=ambient*(.62-.34*deep)+light.color*(.30*exp(-deep*2.6)+.02)*(1-night);
 half3 lamps=warm*half3(1.10,.80,.50)*lerp(.42,1.55,night)*(1-.35*deep)*(.8+.4*saturate((q.y-low)/(high-low)));
 half3 seen=c*(day+lamps+(1-warm)*night*half3(.012,.016,.026));
 // Curtains or a blind hang just inside.
 if(!shop&&own){
  float3 s=o+e*(.09/e.z);float open_=w*.5*lerp(.98,.45,frac(seed*7.7));half drape=step(open_,abs(s.x)),fold=.72+.28*sin(s.x*46);half3 cloth=lerp(half3(.72,.68,.60),half3(.50,.42,.36),step(.6,seed3))*lerp(.86,fold,detail);
  if(seed2>.72){float drop=h*(.15+.7*frac(seed*19.1));drape=step(h*.5-drop,s.y);cloth=half3(.70,.68,.62)*lerp(.86,.7+.3*step(.3,frac(s.y*14)),detail);}
  seen=lerp(seen,cloth*(ambient*.72+light.color*light.shadowAttenuation*saturate(dot(n,light.direction))*.35+lamps*.55),drape);
 }
 // The wall is thicker than the glass, so the top and one side of every pane sit in shade.
 if(own){float2 edge=float2(w*.5-abs(p.x),h*.5-p.y);seen*=lerp(.5,1,smoothstep(0,.16,edge.y))*lerp(.7,1,smoothstep(0,.07,edge.x));}
 // Outside: sky and street in glass that is never perfectly flat.
 half3 wavy=normalize(n+side*((seed2-.5)*.05+.012*sin(at.y*1.9+seed*20))+float3(0,(seed3-.5)*.04+.012*sin(dot(at,side)*2.3),0));half facing=saturate(dot(wavy,view)),fresnel=.045+.955*pow(1-facing,5);
 half3 r=reflect(-view,wavy);half3 painted=lerp(half3(.16,.19,.19),half3(.58,.70,.80),smoothstep(-.12,.35,r.y))*lerp(1,.06,night);half3 sky=CityReflection(r,.05,painted);sky=lerp(painted*.6,sky,smoothstep(-.30,-.04,r.y));
 half glint=pow(saturate(dot(wavy,normalize(light.direction+view))),420)*light.shadowAttenuation;
 half3 colour=seen*lerp(half3(1,1,1),saturate(tint/max(max(tint.r,max(tint.g,tint.b)),.01)),.35)*(1-fresnel)*.92;
 // By day a pane shows as much of the street and sky as of the room; shop windows are clearer, and at night the lit room wins.
 half mirror=lerp(max(fresnel,shop?.24:.40),fresnel,night*.8);
 return colour*(1-mirror*.55)+sky*mirror+light.color*glint*2.2*(1-night);
}
#endif
