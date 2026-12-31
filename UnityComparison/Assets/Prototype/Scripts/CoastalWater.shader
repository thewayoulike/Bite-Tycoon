Shader "Business/CoastalWater"
{
 Properties {
  _RippleMap("Original ocean ripple normals",2D)="bump" {}
  _Wind("Wind",Float)=0
  _Night("Night",Float)=0
 }
 SubShader {
  Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry+300" }
  Pass {
   // Drawn after everything solid, so the sand shows through where the water is thin.
   Tags { "LightMode"="UniversalForward" } Blend SrcAlpha OneMinusSrcAlpha, One Zero Cull Off
   HLSLPROGRAM
   #pragma vertex vert
   #pragma fragment frag
   #pragma multi_compile_fog
   #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
   #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
   #include "CityAir.hlsl"
   #include "RainRings.hlsl"
   #include "Shoreline.hlsl"
   TEXTURE2D(_SeaFlow);SAMPLER(sampler_SeaFlow);float4 _SeaFlowArea; // corner and size of the current map
   TEXTURE2D(_SeaMirror); SAMPLER(sampler_SeaMirror); float _SeaMirrorOn;
   TEXTURE2D(_RippleMap); SAMPLER(sampler_RippleMap);
   CBUFFER_START(UnityPerMaterial)
    float _Wind,_Night;
   CBUFFER_END
   // Every boat: place and heading. _BoatMove.x is 1 under way, y half its length.
   float4 _BoatAt[11],_BoatMove[11];
   struct A { float4 positionOS:POSITION; };
   struct V { float4 positionCS:SV_POSITION; float3 world:TEXCOORD0; float fog:TEXCOORD1; };
   // The shared city's sand mesh extends five metres beyond coastEdge.
   float shore(float x){return SeaShore(x);}
   // Long swell is geometry. Filtered normal maps prevent the old ripple grid
   // from shimmering when the player zooms out.
   float swell(float2 p) {
    float t=_Time.y,wind=saturate(_Wind);
    return (sin(dot(p,float2(.15,.08))-t*.78)*.16
           +sin(dot(p,float2(-.07,.21))-t*1.05)*.10
           +sin(dot(p,float2(.29,.035))-t*1.18)*.055)*lerp(.65,1.3,wind);
   }
   V vert(A i){
    V o;o.world=TransformObjectToWorld(i.positionOS.xyz);
    o.world.y+=swell(o.world.xz)*smoothstep(0,14,o.world.z-shore(o.world.x));
    o.positionCS=TransformWorldToHClip(o.world);o.fog=ComputeFogFactor(o.positionCS.z);return o;
   }
   float boatWake(float2 p,float4 boat,float noise){
    float2 delta=p-boat.xy;
    float along=-dot(delta,boat.zw),across=abs(dot(delta,float2(-boat.w,boat.z)));
    float envelope=smoothstep(.6,2,along)*(1-smoothstep(5,22,along));
    float width=.7+along*.24;
    float edge=1-smoothstep(.12,.65,abs(across-width));
    float trail=(1-smoothstep(.1,width*.65,across))*.45;
    return (edge+trail)*envelope*noise;
   }
   // xy: tilt of the water around hulls, z: how high it stands. Made of rings from the rocking, and a bow wave with a rolling wake behind those under way.
   float3 boatWaves(float2 p,float t){
    float3 sum=0;
    for(int n=0;n<11;n++){
     float2 d=p-_BoatAt[n].xy;if(dot(d,d)>1100)continue;
     float2 f=_BoatAt[n].zw,r=float2(f.y,-f.x);float along=dot(d,f),side=dot(d,r),half_=max(_BoatMove[n].y,1);
     float2 q=float2(side,along*1.3/half_);float e=length(q)-1.3;float2 out_=normalize(r*side+f*along*1.7/(half_*half_)+1e-4);
     float ring=exp(-max(e,0)*.26)*smoothstep(-.2,.3,e)*lerp(.55,.7,_BoatMove[n].x),turn=e*2.3-t*2.6+n;
     sum+=float3(out_*sin(turn),cos(turn)*.45)*ring;
     if(_BoatMove[n].x>.5){
      float back=half_*.8-along,env=smoothstep(0,1.5,back)*exp(-back*.055),wide=.5+back*.33,x=(abs(side)-wide)/(.45+back*.02);
      float inner=env*(1-smoothstep(wide*.7,wide,abs(side))),roll=back*1.6-t*1.2;
      sum+=float3(r*sign(side)*x*exp(-x*x)*env*3.4-f*sin(roll)*inner*.8,(exp(-x*x)*1.5*env+cos(roll)*inner*.6));
     }
    }
    return sum;
   }
   // Waves on their way in. x: how much the water rises at this place, y: its slope towards the beach, z: broken white water.
   float3 Rollers(float x,float out_,float4 wash,float churn){
    float3 sum=0;
    for(int j=0;j<3;j++){
     float wave=wash.w+1+j,left=1-wash.z+j,at=left*13-1.3,d=out_-at;if(at>31)continue;
     // Each wave is stronger in some places than others, and turns over only once the water is shallow.
     float high=smoothstep(-.9,.9,sin(x*.047+wave*2.7)+.6*sin(x*.117-wave*1.3))*smoothstep(31,20,at),broken=smoothstep(13,6,at+high*-3);
     float face=d<0?exp(-d*d*2.2):exp(-d*d*.22);
     sum.x+=face*high;sum.y+=(d<0?-d*4.4:-d*.44)*face*high;
     float front=smoothstep(-.55,-.1,d)*(1-smoothstep(.35,1.3+churn,d)),trail=smoothstep(0,.6,d)*exp(-max(d,0)*.62);
     sum.z+=broken*(front*(.55+.6*high)+trail*.62*(.35+high));
    }
    return sum;
   }
   // Distance to the wall between two bubbles: 0 on the wall.
   float Bubbles(float2 p){
    float2 cell=floor(p),at=p-cell;float one=8,two=8;
    for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){
     float2 g=float2(x,y),h=frac(sin(float2(dot(cell+g,float2(127.1,311.7)),dot(cell+g,float2(269.5,183.3))))*43758.5453);
     float2 r=g+h-at;float d=dot(r,r);if(d<one){two=one;one=d;}else two=min(two,d);
    }
    return sqrt(two)-sqrt(one);
   }
   half4 frag(V i):SV_Target {
    float2 p=i.world.xz;float t=_Time.y,wind=saturate(_Wind),shoreDistance=p.y-shore(p.x);
    // The edge of the water comes and goes with each wave. "standing" is how far this spot is from it.
    float4 wash=Swash(p.x,t);float fray=SAMPLE_TEXTURE2D(_RippleMap,sampler_RippleMap,float2(p.x*.11,wash.w*.37)).a-.5+(SAMPLE_TEXTURE2D(_RippleMap,sampler_RippleMap,float2(p.x*.43,wash.w*.61+p.y*.02)).a-.5)*.4;
    float standing=shoreDistance+wash.x+fray*.9*saturate((wash.x+1.3)*.4);if(shoreDistance<12)clip(standing);
    float speed=lerp(.38,.95,wind);
    // The current map says which way the water runs here. The ripples ride along with it: two copies take turns, each fading out before it is stretched too far.
    float2 current=float2(.5,0);if(_SeaFlowArea.z>0){float2 m=(p-_SeaFlowArea.xy)/_SeaFlowArea.zw;float inside=smoothstep(0,.06,min(min(m.x,1-m.x),min(m.y,1-m.y)));current=lerp(current,SAMPLE_TEXTURE2D_LOD(_SeaFlow,sampler_SeaFlow,saturate(m),0).rg*4-2,inside);}
    current*=lerp(1.1,2.4,wind);float turn0=frac(t*.16),turn1=frac(t*.16+.5),swap=abs(turn0*2-1);float2 ride0=-current*(turn0-.5)*3.2,ride1=-current*(turn1-.5)*3.2;
    #define FLOWING(at,size) lerp(SAMPLE_TEXTURE2D(_RippleMap,sampler_RippleMap,(at)+ride0/(size)),SAMPLE_TEXTURE2D(_RippleMap,sampler_RippleMap,(at)+ride1/(size)+.37),swap)
    float4 a=FLOWING(p/22+float2(t*.011,t*.004)*speed,22);
    float2 rotated=float2(p.x*.8-p.y*.6,p.x*.6+p.y*.8);
    ride0=float2(ride0.x*.8-ride0.y*.6,ride0.x*.6+ride0.y*.8);ride1=float2(ride1.x*.8-ride1.y*.6,ride1.x*.6+ride1.y*.8);
    float4 b=FLOWING(rotated/8.3+float2(-t*.016,t*.009)*speed,8.3);
    float2 smallSlope=(a.rg*2-1)+(b.rg*2-1)*.4;
    float h=swell(p);
    float2 longSlope=float2(h-swell(p+float2(.25,0)),h-swell(p+float2(0,.25)))*4;
    float cameraDistance=distance(_WorldSpaceCameraPos,i.world);
    float distanceFilter=lerp(1,.2,smoothstep(90,500,cameraDistance));
    float3 roll=shoreDistance<32?Rollers(p.x,shoreDistance,wash,b.a):0;
    float3 stirred=boatWaves(p,t);float2 slope=(longSlope+smallSlope*lerp(.42,1.05,wind)+stirred.xy+float2(0,roll.y*.34))*distanceFilter+RainRings(p*.8)*.5*(1-smoothstep(25,70,cameraDistance));
    float3 n=normalize(float3(slope.x,1,slope.y));
    float3 v=normalize(_WorldSpaceCameraPos-i.world);Light sun=GetMainLight();
    float nv=saturate(dot(n,v)),fresnel=.025+.975*pow(1-nv,5);
    float3 reflected=reflect(-v,n);
    float3 horizon=lerp(float3(.25,.39,.47),float3(.035,.06,.09),_Night);
    float3 zenith=lerp(float3(.07,.19,.34),float3(.008,.018,.04),_Night);
    float3 sky=lerp(horizon,zenith,pow(saturate(reflected.y),.65));
    float3 shallow=float3(.062,.37,.33),deep=float3(.011,.095,.155);
    float depthBlend=1-exp(-max(0,shoreDistance)*.028);
    float3 body=lerp(shallow,deep,depthBlend)*lerp(1,.22,_Night);
    float wetSand=1-smoothstep(0,4.5,max(0,shoreDistance));
    body=lerp(body,float3(.20,.40,.36)*lerp(1,.18,_Night),wetSand*.35);
    // Caustics: the web of light on the sand. Two sheets drift apart, and only their shared lines shine.
    float seabed=exp(-max(0,shoreDistance)*.075)*step(0,shoreDistance)*(1-smoothstep(120,300,cameraDistance))*(1-_Night*.9);
    if(seabed>.01){
     float2 warp=smallSlope*.10;
     float one=SAMPLE_TEXTURE2D(_RippleMap,sampler_RippleMap,p/9.5+warp+float2(t*.013,t*.008)).a,two=SAMPLE_TEXTURE2D(_RippleMap,sampler_RippleMap,rotated/7.1-warp+float2(-t*.010,t*.014)).a;
     float web=min(1-abs(one*2-1),1-abs(two*2-1));
     body+=float3(.55,.80,.62)*sun.color*pow(saturate(web),5)*seabed*.75;
    }
    body*=.88+.18*a.a+.16*saturate(dot(n,sun.direction));
    // Raised water lets more light through, hollows show the deep.
    body*=1+clamp(stirred.z,-.7,1.4)*.55;body+=float3(.02,.085,.085)*max(stirred.z,0)*(1-_Night*.85);
    body+=float3(.022,.11,.09)*saturate(h+.12)*saturate(dot(v,-sun.direction))*(1-_Night);
    // Light comes through the top of a rising wave; the water in front of it lies darker.
    body+=float3(.04,.17,.14)*roll.x*lerp(1,.16,_Night)*(.6+.6*saturate(sun.direction.y));
    if(_SeaMirrorOn>0){
     // The true mirror picture, pushed about by the ripples. Fresnel already hides it when looking straight down.
     float2 at=i.positionCS.xy*(_ScreenParams.zw-1)+slope*float2(.045,.075);
     float4 mirror=SAMPLE_TEXTURE2D_LOD(_SeaMirror,sampler_SeaMirror,saturate(at),0);
     sky=lerp(sky,min(mirror.rgb,4),mirror.a*_SeaMirrorOn);fresnel=max(fresnel,mirror.a*_SeaMirrorOn*.55*pow(1-saturate(v.y),2));
    }
    float3 color=lerp(body,sky,fresnel*.82);
    // The sun on the water: a soft sheen on the big ripples, and on the small ones many fine sparks instead of a few white sheets.
    float3 halfway=normalize(v+sun.direction);float close_=1-smoothstep(25,150,cameraDistance);
    float2 fine=(SAMPLE_TEXTURE2D(_RippleMap,sampler_RippleMap,p/1.9+float2(t*.05,-t*.03)).rg*2-1)+(SAMPLE_TEXTURE2D(_RippleMap,sampler_RippleMap,rotated/.83+float2(-t*.06,t*.05)).rg*2-1)*.8;
    float3 facet=normalize(float3(slope.x+fine.x*.38*close_,1,slope.y+fine.y*.38*close_));
    float sheen=pow(saturate(dot(n,halfway)),lerp(70,95,saturate(cameraDistance/280))*(1-wind*.28)),sparks=pow(saturate(dot(facet,halfway)),lerp(180,520,close_));
    color+=sun.color*(sheen*lerp(.16,.055,close_)+min(sparks,1)*.34*close_)*(.35+.65*(1-fresnel))*(1-_Night*.85);
    // Broken froth instead of solid bands: patches, then bubbles.
    // Three turned copies at sizes that never line up, broken up by a slow large one, so no pattern shows behind a boat.
    float2 q1=float2(p.x*.82-p.y*.57,p.x*.57+p.y*.82),q2=float2(p.x*.35+p.y*.94,p.y*.35-p.x*.94);
    float bubbles=SAMPLE_TEXTURE2D(_RippleMap,sampler_RippleMap,q1*.23+float2(t*.03,-t*.02)).a*.42+SAMPLE_TEXTURE2D(_RippleMap,sampler_RippleMap,q2*.61-t*.018).a*.33+SAMPLE_TEXTURE2D(_RippleMap,sampler_RippleMap,p*.087+t*.007).a*.25;
    float froth=smoothstep(.40,.60,bubbles)*(.55+.45*smoothstep(.2,.7,b.a));
    float wake=boatWake(p,_BoatAt[6],froth)+boatWake(p,_BoatAt[7],froth)+boatWake(p,_BoatAt[8],froth);
    // Foam near the beach rides with the water: the pattern is carried up the sand and drawn back again.
    float2 carried=float2(p.x,shoreDistance+wash.x*.75);float lace=SAMPLE_TEXTURE2D(_RippleMap,sampler_RippleMap,carried*.31+wash.w*.17).a*.55+SAMPLE_TEXTURE2D(_RippleMap,sampler_RippleMap,carried.yx*.83+wash.w*.29).a*.45;
    float rush=1-smoothstep(.22,.5,wash.z),old=1-smoothstep(.2,1,wash.z),patch_=smoothstep(.42,.62,SAMPLE_TEXTURE2D(_RippleMap,sampler_RippleMap,carried*.085+wash.w*.23).a*.65+lace*.35);
    // How much froth there is here: a thick white lip that leads the water up the beach, torn lace that stays behind it, and the broken crests further out.
    float lip=(1-smoothstep(.1,.45+1.2*rush,standing))*lerp(.34,1,rush),torn=old*(1-smoothstep(1,6,standing))*lerp(.02,.5,patch_);
    float froth_=max(max(lip,torn),roll.z*lerp(lerp(.12,.7,smoothstep(.35,.8,roll.z)),1,patch_)),foam=0;
    if(froth_>.02&&shoreDistance<34){
     // Froth is a net of bubbles: big rings that stretch and tear, with fine ones between them. The less there is, the thinner the threads.
     float2 bend=smallSlope*.24+float2(lace,b.a)*.9;float thread=lerp(.05,.85,froth_);
     float net=max(smoothstep(thread,thread*.3,Bubbles(carried*1.35+bend)),smoothstep(thread,thread*.3,Bubbles(carried.yx*3.9-bend))*.72);
     foam=lerp(net,froth_,smoothstep(60,170,cameraDistance))*saturate(.12+froth_*1.3)*smoothstep(.03,.2,froth_);
    }
    foam*=1-smoothstep(260,620,cameraDistance)*.5;
    foam=saturate(foam+wake*.62+smoothstep(.55,1.4,stirred.z)*froth*.9);
    // Clear at the edge, full colour where the sand runs out.
    float solid=shoreDistance>=12?1:saturate(smoothstep(0,.3,standing)*lerp(.26,1,smoothstep(0,7,standing))+fresnel*.55*smoothstep(0,.5,standing));solid=max(solid,foam*.93);
    color=lerp(color,lerp(float3(1.02,1.06,1.05),float3(.15,.21,.25),_Night),foam*.9);
    return half4(CityFog(color,i.fog,i.world),solid);
   }
   ENDHLSL
  }
  // Depth and normals of the water itself: without them the shading of corners and the haze read the sand under it.
  Pass {
   Tags { "LightMode"="DepthOnly" } ColorMask R
   HLSLPROGRAM
   #pragma vertex deepVert
   #pragma fragment deepFrag
   #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
   #include "Shoreline.hlsl"
   CBUFFER_START(UnityPerMaterial)
    float _Wind,_Night;
   CBUFFER_END
   float3 Surface(float3 p){float3 w=TransformObjectToWorld(p);float t=_Time.y;w.y+=(sin(dot(w.xz,float2(.15,.08))-t*.78)*.16+sin(dot(w.xz,float2(-.07,.21))-t*1.05)*.10+sin(dot(w.xz,float2(.29,.035))-t*1.18)*.055)*lerp(.65,1.3,saturate(_Wind))*smoothstep(0,14,w.z-SeaShore(w.x));return w;}
   float4 deepVert(float4 p:POSITION):SV_POSITION{return TransformWorldToHClip(Surface(p.xyz));}
   half4 deepFrag():SV_Target{return 0;}
   ENDHLSL
  }
  Pass {
   Tags { "LightMode"="DepthNormals" }
   HLSLPROGRAM
   #pragma vertex deepVert
   #pragma fragment deepFrag
   #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
   #include "Shoreline.hlsl"
   CBUFFER_START(UnityPerMaterial)
    float _Wind,_Night;
   CBUFFER_END
   float3 Surface(float3 p){float3 w=TransformObjectToWorld(p);float t=_Time.y;w.y+=(sin(dot(w.xz,float2(.15,.08))-t*.78)*.16+sin(dot(w.xz,float2(-.07,.21))-t*1.05)*.10+sin(dot(w.xz,float2(.29,.035))-t*1.18)*.055)*lerp(.65,1.3,saturate(_Wind))*smoothstep(0,14,w.z-SeaShore(w.x));return w;}
   float4 deepVert(float4 p:POSITION):SV_POSITION{return TransformWorldToHClip(Surface(p.xyz));}
   half4 deepFrag():SV_Target{return half4(0,1,0,0);}
   ENDHLSL
  }
 }
}
