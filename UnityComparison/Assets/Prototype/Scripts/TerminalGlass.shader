Shader "Business Simulator/Terminal Glass" {
 Properties { _Opacity("Clear glass opacity",Range(0,1))=.1 }
 SubShader {
  Tags {"Queue"="Transparent" "RenderType"="Transparent" "RenderPipeline"="UniversalPipeline"}
  Blend One OneMinusSrcAlpha
  ZWrite Off
  Cull Off
  Pass {
   Tags {"LightMode"="UniversalForward"}
   HLSLPROGRAM
   #pragma vertex vert
   #pragma fragment frag
   #pragma multi_compile_fog
   #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
   #include "Assets/Prototype/Scripts/CityAir.hlsl"
   #include "Assets/Prototype/Scripts/MallCut.hlsl"
   CBUFFER_START(UnityPerMaterial)
   float _Opacity;
   CBUFFER_END
   struct A {float4 positionOS:POSITION;float3 normalOS:NORMAL;float4 color:COLOR;};
   struct V {float4 positionCS:SV_POSITION;float3 world:TEXCOORD0;half3 normal:TEXCOORD1;half fog:TEXCOORD2;};
   V vert(A i){V o;o.world=TransformObjectToWorld(i.positionOS.xyz);o.positionCS=TransformWorldToHClip(o.world);o.normal=TransformObjectToWorldNormal(i.normalOS);o.fog=ComputeFogFactor(o.positionCS.z);return o;}
   half4 frag(V i):SV_Target{
    OpenMallHall(i.world);
    half3 n=normalize(i.normal),v=GetWorldSpaceNormalizeViewDir(i.world);
    if(dot(n,v)<0)n=-n;
    // Every pane sits a hair differently in its frame, so the picture in the glass breaks from one to the next.
    half3 side=normalize(cross(half3(0,1,0),n)+half3(1e-4,0,0));float along=dot(i.world,side);float2 pane=floor(float2(along/3.571,i.world.y/2.75));half2 tilt=frac(sin(float2(dot(pane,float2(12.7,78.2)),dot(pane,float2(39.3,11.1))))*437.5)-.5;
    half wall=1-smoothstep(.4,.75,abs(n.y));half3 m=normalize(n+(side*tilt.x*.035+half3(0,1,0)*tilt.y*.028+side*sin(i.world.y*1.3+pane.x)*.006)*wall);
    half nv=saturate(dot(m,v)),fresnel=.09+.91*pow(1-nv,4.2);half3 way=reflect(-v,m);
    half3 reflection=lerp(half3(.17,.25,.28),half3(.59,.76,.83),saturate(way.y*.5+.5));reflection=CityReflection(way,.02,reflection);
    Light light=GetMainLight();half shine=pow(saturate(dot(m,normalize(light.direction+v))),420)*1.4;
    // Architectural glass mirrors about a quarter of the light head-on, nearly all of it at a slant, and is faintly green itself.
    half mirror=saturate(fresnel+_Opacity*1.35*wall+_Opacity*.3),body=_Opacity*.55;half alpha=saturate(mirror+body*(1-mirror));
    half3 seen=reflection*mirror+half3(.20,.30,.29)*light.color*.5*body*(1-mirror)+light.color*shine;
    return half4(CityFog(seen/max(alpha,.01),i.fog,i.world)*alpha,alpha);
   }
   ENDHLSL
  }
 }
}
