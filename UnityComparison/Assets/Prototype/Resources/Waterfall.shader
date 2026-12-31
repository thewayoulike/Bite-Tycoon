// Falling and running water. uv.x goes across the stream (-1 to 1), uv.y is how many seconds the water has been
// under way: the pattern slides along that, so it stretches into long streaks where the water falls fast.
// kind.x: 0 running over a ledge, 1 falling, 2 foam spreading on the lake, 3 the loose veil in front of a fall.
Shader "Hidden/Business Simulator/Waterfall" {
 SubShader {
  Tags { "RenderPipeline"="UniversalPipeline" "Queue"="Transparent-20" "RenderType"="Transparent" }
  Pass {
   Blend SrcAlpha OneMinusSrcAlpha ZWrite Off Cull Off Offset -1,-1
   HLSLPROGRAM
   #pragma vertex vert
   #pragma fragment frag
   #pragma multi_compile_fog
   #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
   #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
   #include "Assets/Prototype/Scripts/CityAir.hlsl"
   float _CityNight;
   struct A { float4 positionOS:POSITION;float2 uv:TEXCOORD0;float4 kind:TEXCOORD1; };
   struct V { float4 pos:SV_POSITION;float2 uv:TEXCOORD0;float4 kind:TEXCOORD1;float3 world:TEXCOORD2;half fog:TEXCOORD3; };
   V vert(A i){V o;o.world=TransformObjectToWorld(i.positionOS.xyz);o.pos=TransformWorldToHClip(o.world);o.uv=i.uv;o.kind=i.kind;o.fog=ComputeFogFactor(o.pos.z);return o;}
   float Hash(float2 p){float3 q=frac(p.xyx*float3(.1031,.1030,.0973));q+=dot(q,q.yzx+33.33);return frac((q.x+q.y)*q.z);}
   float Noise(float2 p){float2 i=floor(p),f=frac(p);f=f*f*(3-2*f);return lerp(lerp(Hash(i),Hash(i+float2(1,0)),f.x),lerp(Hash(i+float2(0,1)),Hash(i+1),f.x),f.y);}
   half4 frag(V i):SV_Target{
    float t=fmod(_Time.y,600),kind=i.kind.x,x=i.kind.y,flow=i.uv.y-t;half night=saturate(_CityNight);Light sun=GetMainLight();
    // Details too small to see from where the camera stands melt away instead of flickering.
    float fine=1-smoothstep(.25,.9,fwidth(x)*2.4);
    half3 lamp=max(SampleSH(half3(0,1,0)),half3(.24,.27,.30)*(1-night*.8))+sun.color*.30*(1-night*.55);
    half alpha;half3 color;
    if(kind>1.5&&kind<2.5){
     // The lake where the water lands: foam boils up, drifts outward and comes apart.
     float r=i.uv.x;float2 way=i.kind.yz;float turn=i.kind.w;
     float rings=Noise(float2(turn*5+r*1.5,r*9-t*.9)),lace=Noise(i.world.xz*.8-way*t*.7),small=Noise(i.world.xz*2.3-way*t*1.1);
     float body=saturate(1-r);alpha=saturate(smoothstep(.62-.62*body,1.02-.5*body,rings*.45+lace*.4+small*.25+body*.22))*smoothstep(0,.35,body)*.9;
     color=half3(.80,.88,.90)*lamp;
    }else{
     bool veil=kind>2.5;float falling=saturate(kind);if(veil)falling=1;float shift=veil?17.3:0;
     float broad=Noise(float2(x*.75+shift,flow*1.5+shift)),mid=Noise(float2(x*2.1+shift*2,flow*2.6)),thin=lerp(.5,Noise(float2(x*5.5,flow*4.1+shift)),fine);
     float thick=broad*.48+mid*.32+thin*.20;
     float rag=(Noise(float2(sign(i.uv.x)*9+shift,flow*1.9))-.5)*.34+(mid-.5)*.30;
     half edge=1-smoothstep(.66,.98,abs(i.uv.x)+rag);
     half boil=saturate(i.kind.z);                           // 1 where a fall has just landed, fading downstream
     half white=saturate(lerp(smoothstep(.50,.70,thick+boil*.35),smoothstep(.22,.62,thick),falling));
     half3 clear_=lerp(half3(.030,.105,.110),half3(.10,.24,.27),falling)*(lamp+.15*(1-night));
     float3 v=normalize(_WorldSpaceCameraPos-i.world);
     if(falling<.5)clear_=lerp(clear_,CitySky(reflect(-v,normalize(half3((mid-.5)*.5,1,(thin-.5)*.5))),.15,half3(.4,.5,.55)*(1-night*.85)),.10+.6*pow(1-saturate(v.y),3));
     color=lerp(clear_,half3(.86,.93,.96)*lamp*(.80+.34*thick),white);
     alpha=edge*(veil?smoothstep(.50,.78,thick)*.75:lerp(.92,.62+.38*white,falling))*i.kind.w;
    }
    return half4(CityFog(color,i.fog,i.world),alpha);
   }
   ENDHLSL
  }
 }
}
