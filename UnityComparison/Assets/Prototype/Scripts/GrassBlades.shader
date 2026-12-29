Shader "Business Simulator/Short Grass" {
 SubShader {
  Tags {"RenderType"="Opaque" "RenderPipeline"="UniversalPipeline"}
  Cull Off
  Pass {
   Tags {"LightMode"="UniversalForward"}
   HLSLPROGRAM
   #pragma vertex vert
   #pragma fragment frag
   #pragma multi_compile_instancing
   #pragma multi_compile_fog
   #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE _MAIN_LIGHT_SHADOWS_SCREEN
   #pragma multi_compile_fragment _ _SHADOWS_SOFT
   #include "CityLighting.hlsl"
   #include "CityAir.hlsl"
   #include "NaturalGrass.hlsl"
   #include "SurfaceDepth.hlsl"
   float _CitySnow,_CityNight,_CityWind;
   struct Attributes {float4 positionOS:POSITION;float3 normalOS:NORMAL;float2 uv:TEXCOORD0;UNITY_VERTEX_INPUT_INSTANCE_ID};
   struct Varyings {float4 positionCS:SV_POSITION;float3 positionWS:TEXCOORD0;half3 normalWS:TEXCOORD1;float2 uv:TEXCOORD2;half fog:TEXCOORD3;half3 tint:TEXCOORD4;};
   Varyings vert(Attributes i){
    UNITY_SETUP_INSTANCE_ID(i);
    Varyings o;float3 p=TransformObjectToWorld(i.positionOS.xyz);
    float fade=1-smoothstep(24,38,distance(p,_WorldSpaceCameraPos));
    // Blades take the colour of the ground they grow from.
    o.tint=GrassTint(LayeredGround(p.xz,.3));
    // Roots remain fixed. Only the top of each short blade bends.
    p.y-=i.uv.y*(1-fade);
    p.xz+=float2(1,.4)*sin(_Time.y*1.7+p.x*.8+p.z*.5)*i.uv.y*i.uv.y*(.45+min(_CityWind,2)*.35);
    // Pressed down and pushed aside where somebody has just walked, then slowly up again.
    half pressed=Trail(p.xz).g;
    if(pressed>.01){
     float2 e=float2(.15,0);float2 away=float2(Trail(p.xz-e.xy).g-Trail(p.xz+e.xy).g,Trail(p.xz-e.yx).g-Trail(p.xz+e.yx).g);
     p.xz+=away/max(length(away),.05)*i.uv.y*pressed*1.3;p.y-=i.uv.y*pressed*.8;
    }
    o.positionWS=p;o.positionCS=TransformWorldToHClip(p);o.normalWS=TransformObjectToWorldNormal(i.normalOS);
    o.uv=i.uv;o.fog=ComputeFogFactor(o.positionCS.z);return o;
   }
   half4 frag(Varyings i):SV_Target{
    clip(.65-_CitySnow);
    half3 n=normalize(i.normalWS);
    half3 base=GrassColour(i.positionWS.xz)*i.tint*lerp(.76,1.18,saturate(i.uv.y*8));
    Light light=CityMainLight(i.positionWS);
    half diffuse=saturate(dot(n,light.direction))*.5+.5;
    half3 ambient=max(SampleSH(half3(0,1,0)),half3(.18,.2,.22)*(1-_CityNight*.75));
    half3 color=base*(ambient+light.color*diffuse*light.shadowAttenuation);
    return half4(CityFog(color,i.fog,i.positionWS),1);
   }
   ENDHLSL
  }
 }
}
