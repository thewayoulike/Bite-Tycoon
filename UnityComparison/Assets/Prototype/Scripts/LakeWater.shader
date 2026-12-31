Shader "Business/LakeWater"
{
 // The sea's water on a quiet day: low waves instead of swell, clear shallows, and the wooded banks mirrored near the far side.
 Properties { _RippleMap("Ripple normals",2D)="bump" {} }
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
   TEXTURE2D(_RippleMap);SAMPLER(sampler_RippleMap);float _CityNight;
   TEXTURE2D(_SeaMirror);SAMPLER(sampler_SeaMirror);float _LakeMirrorOn;
   // A light breeze: three trains of low waves run across the lake. Every pass moves the sheet with them.
   #include "LakeWaves.hlsl"
   // Where the water goes (CityLake.cs). Ripples ride along for five seconds and hand over to a second set that starts half way through.
   TEXTURE2D(_LakeFlow);SAMPLER(sampler_LakeFlow);float4 _LakeFlowArea;
   #define FLOW_SECONDS 5.0
   struct Carried { float2 first,second;float share; };
   Carried Carry(float2 current,float2 p){float f=frac(_Time.y/FLOW_SECONDS+SAMPLE_TEXTURE2D_LOD(_RippleMap,sampler_RippleMap,p/61,0).a),g=frac(f+.5);Carried c;c.first=current*(f-.5)*FLOW_SECONDS;c.second=current*(g-.5)*FLOW_SECONDS+7.3;c.share=abs(f*2-1);return c;}
   float4 Ripple(float2 uv,float2 first,float2 second,float share){return lerp(SAMPLE_TEXTURE2D(_RippleMap,sampler_RippleMap,uv-first),SAMPLE_TEXTURE2D(_RippleMap,sampler_RippleMap,uv-second),share);}
   struct A { float4 positionOS:POSITION; float2 deep:TEXCOORD0; };
   struct V { float4 positionCS:SV_POSITION; float3 world:TEXCOORD0; float2 deepFog:TEXCOORD1; };
   V vert(A i){V o;o.world=TransformObjectToWorld(i.positionOS.xyz);o.world.y+=LakeWave(o.world.xz)*smoothstep(.1,1.4,i.deep.x);o.positionCS=TransformWorldToHClip(o.world);o.deepFog=float2(i.deep.x,ComputeFogFactor(o.positionCS.z));return o;}
   half4 frag(V i):SV_Target {
    float2 p=i.world.xz;float t=_Time.y,night=saturate(_CityNight),away=distance(_WorldSpaceCameraPos,i.world);
    float2 q=float2(p.x*.8-p.y*.6,p.x*.6+p.y*.8);
    float4 a=SAMPLE_TEXTURE2D(_RippleMap,sampler_RippleMap,p/17-t*float2(.034,.016)),b;
    float3 flow=float3(0,0,0);if(_LakeFlowArea.z>0){float2 m=(p-_LakeFlowArea.xy)/_LakeFlowArea.zw;flow=SAMPLE_TEXTURE2D_LOD(_LakeFlow,sampler_LakeFlow,saturate(m),0).rgb;flow.xy=flow.xy*4.016-2.008;}
    float pull=length(flow.xy);Carried go=Carry(flow.xy,p);float2 q1=float2(go.first.x*.8-go.first.y*.6,go.first.x*.6+go.first.y*.8),q2=float2(go.second.x*.8-go.second.y*.6,go.second.x*.6+go.second.y*.8);
    b=Ripple(q/6.1-t*float2(.085,-.045),q1/6.1,q2/6.1,go.share);
    // Gusts darken some patches and leave others smooth.
    float gust=SAMPLE_TEXTURE2D(_RippleMap,sampler_RippleMap,p/88-t*float2(.016,.007)).a;
    float4 c=Ripple(p/2.3-t*float2(.21,.12)*(1-saturate(pull)*.7),go.first/2.3,go.second/2.3,go.share);
    float2 slope=((a.rg*2-1)*.55+(b.rg*2-1)*.5+(c.rg*2-1)*.28*(1-smoothstep(30,110,away)))*max(lerp(.38,.95,smoothstep(.3,.75,gust)),saturate(pull*1.1))*lerp(1,.42,smoothstep(80,420,away))+LakeSlope(p)*lerp(1,.55,smoothstep(120,500,away))*smoothstep(.05,1.2,i.deepFog.x)+RainRings(p*.8)*.5*(1-smoothstep(25,70,away));
    float3 n=normalize(float3(slope.x,1,slope.y)),v=normalize(_WorldSpaceCameraPos-i.world);Light sun=GetMainLight();
    float depth=max(0,i.deepFog.x+(a.a-.5)*.14),fresnel=.03+.97*pow(1-saturate(dot(n,v)),5);
    float3 r=reflect(-v,n);r.y=abs(r.y);
    float3 sky=lerp(lerp(float3(.25,.39,.47),float3(.035,.06,.09),night),lerp(float3(.07,.19,.34),float3(.008,.018,.04),night),pow(saturate(r.y),.65));
    sky=CitySky(r,.12,sky);
    float crowns=sin(p.x*.21+r.x*9)*.03+(b.a-.5)*.09;sky=lerp(float3(.045,.105,.035)*lerp(1,.16,night),sky,smoothstep(.10,.34,r.y+crowns));
    if(_LakeMirrorOn>0){
     // The true picture of banks, woods and mountains, pushed about by the ripples; sky shows where nothing stands.
     float2 at=i.positionCS.xy*(_ScreenParams.zw-1)+slope*float2(.05,.09);float4 mirror=SAMPLE_TEXTURE2D_LOD(_SeaMirror,sampler_SeaMirror,saturate(at),0);
     float3 open=CitySky(r,.12,float3(.12,.25,.36)*lerp(1,.15,night));sky=lerp(sky,lerp(open,min(mirror.rgb,4),mirror.a),_LakeMirrorOn);
     fresnel=max(fresnel,_LakeMirrorOn*(.10+.62*pow(1-saturate(v.y),1.4)));
    }
    float3 mud=float3(.23,.185,.095),shallow=float3(.055,.235,.17),deep=float3(.010,.080,.098);
    float3 body=lerp(lerp(mud,shallow,1-exp(-depth*3.2)),deep,1-exp(-depth*.75))*(.86+.24*a.a);
    float web=min(1-abs(SAMPLE_TEXTURE2D(_RippleMap,sampler_RippleMap,p/6.5+slope*.1+t*float2(.034,.02)).a*2-1),1-abs(SAMPLE_TEXTURE2D(_RippleMap,sampler_RippleMap,q/5.3+t*float2(-.028,.036)).a*2-1));
    body+=float3(.42,.52,.30)*sun.color*pow(saturate(web),5)*exp(-depth*1.5)*smoothstep(.02,.3,depth)*.55*(1-smoothstep(90,260,away));
    body*=lerp(1,.2,night);
    float3 color=lerp(body,sky,saturate(fresnel*.9+.05));
    float shine=pow(saturate(dot(n,normalize(v+sun.direction))),lerp(420,140,saturate(away/280)));color+=sun.color*shine*shine*1.1*(1-night*.85);
    // Lit fronts and dark backs of the waves, and the odd small crest that breaks when the wind picks up.
    float lift=LakeWave(p);color*=1+lift*1.5;color=lerp(color,float3(.70,.78,.76)*lerp(1,.2,night),smoothstep(.085,.15,lift+(c.a-.5)*.07)*smoothstep(.5,.72,gust)*smoothstep(.45,.62,c.a*.6+b.a*.4)*.5*(1-smoothstep(160,420,away)));
    // A thin broken line where the ripples lap the bank.
    float lap=1-smoothstep(.02,.16,abs(depth-.13-.10*sin(t*1.3+p.x*.31+p.y*.23)));color=lerp(color,float3(.62,.68,.60)*lerp(1,.2,night),lap*smoothstep(.45,.75,b.a)*.38);
    // Foam from the waterfall, drawn out in threads along the current and thinning as it goes.
    if(flow.z>.01){
     float web2=1-abs(Ripple(p/7.4,go.first/7.4,go.second/7.4,go.share).a*2-1),fine=1-abs(Ripple(p.yx/2.9+.37,go.first.yx/2.9,go.second.yx/2.9,go.share).a*2-1);
     float thread=saturate(web2*.62+fine*.48),carried=flow.z*(1-smoothstep(260,520,away)*.6);
     color=lerp(color,float3(.80,.86,.85)*lerp(1,.24,night),smoothstep(.86-sqrt(carried)*.46,1.02-sqrt(carried)*.36,thread)*saturate(carried*2.4)*.8);
    }
    return half4(CityFog(color,i.deepFog.y,i.world),1);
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
   #include "LakeWaves.hlsl"
   float4 deepVert(float4 p:POSITION,float2 deep:TEXCOORD0):SV_POSITION{float3 w=TransformObjectToWorld(p.xyz);w.y+=LakeWave(w.xz)*smoothstep(.1,1.4,deep.x);return TransformWorldToHClip(w);}
   half4 deepFrag():SV_Target{return 0;}
   ENDHLSL
  }
  Pass {
   Tags { "LightMode"="DepthNormals" }
   HLSLPROGRAM
   #pragma vertex deepVert
   #pragma fragment deepFrag
   #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
   #include "LakeWaves.hlsl"
   float4 deepVert(float4 p:POSITION,float2 deep:TEXCOORD0):SV_POSITION{float3 w=TransformObjectToWorld(p.xyz);w.y+=LakeWave(w.xz)*smoothstep(.1,1.4,deep.x);return TransformWorldToHClip(w);}
   half4 deepFrag():SV_Target{return half4(0,1,0,0);}
   ENDHLSL
  }
 }
}
