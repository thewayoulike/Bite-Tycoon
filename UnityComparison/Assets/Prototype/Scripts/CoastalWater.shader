Shader "Business/CoastalWater"
{
 Properties {
  _RippleMap("Original ocean ripple normals",2D)="bump" {}
  _Wind("Wind",Float)=0
  _Night("Night",Float)=0
 }
 SubShader {
  Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" }
  Pass {
   Tags { "LightMode"="UniversalForward" }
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
   half4 frag(V i):SV_Target {
    float2 p=i.world.xz;float t=_Time.y,wind=saturate(_Wind),shoreDistance=p.y-shore(p.x);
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
    float3 stirred=boatWaves(p,t);float2 slope=(longSlope+smallSlope*lerp(.42,1.05,wind)+stirred.xy)*distanceFilter+RainRings(p*.8)*.5*(1-smoothstep(25,70,cameraDistance));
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
    body=lerp(body,float3(.34,.36,.28)*lerp(1,.18,_Night),wetSand*.42);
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
    float breakup=smoothstep(.32,.72,a.a*.55+b.a*.45);
    float surge=sin(t*.72+p.x*.045)*.65+sin(p.x*.13+t*.31)*.3;
    float foamEdge=1-smoothstep(.2,1.45,abs(shoreDistance-1.35-surge));
    float surf=smoothstep(.74,.98,sin(shoreDistance*.82-t*.85+b.a*.7));
    float nearShore=1-smoothstep(1.5,11,shoreDistance);
    ride0=-current*(turn0-.5)*3.2;ride1=-current*(turn1-.5)*3.2;
    float foamDetail=FLOWING(p*.45,2.2).a;
    float foam=(foamEdge*.6+surf*nearShore*.28)*breakup*step(0,shoreDistance);
    foam*=.4+.6*smoothstep(.28,.75,foamDetail);
    // Broken froth instead of solid bands: patches, then bubbles.
    // Three turned copies at sizes that never line up, broken up by a slow large one, so no pattern shows behind a boat.
    float2 q1=float2(p.x*.82-p.y*.57,p.x*.57+p.y*.82),q2=float2(p.x*.35+p.y*.94,p.y*.35-p.x*.94);
    float bubbles=SAMPLE_TEXTURE2D(_RippleMap,sampler_RippleMap,q1*.23+float2(t*.03,-t*.02)).a*.42+SAMPLE_TEXTURE2D(_RippleMap,sampler_RippleMap,q2*.61-t*.018).a*.33+SAMPLE_TEXTURE2D(_RippleMap,sampler_RippleMap,p*.087+t*.007).a*.25;
    float froth=smoothstep(.40,.60,bubbles)*(.55+.45*smoothstep(.2,.7,b.a));
    float wake=boatWake(p,_BoatAt[6],froth)+boatWake(p,_BoatAt[7],froth)+boatWake(p,_BoatAt[8],froth);
    foam=saturate(foam+wake*.62+smoothstep(.55,1.4,stirred.z)*froth*.9);
    color=lerp(color,lerp(float3(.82,.90,.88),float3(.14,.20,.24),_Night),foam*.78);
    return half4(CityFog(color,i.fog,i.world),1);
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
