// Furniture, food and packaging. One material covers every finish: the whole part of uv.x says how a
// face reflects light (0 soft, 1 gloss, 2 metal, 3 printed label, 4 leaf, 5 lit).
Shader "Business Simulator/Interior Item" {
 Properties {
  _BaseMap("Texture",2D)="white"{} _BaseColor("Tint",Color)=(1,1,1,1)
  _Tiled("Plain or tiled surface",Range(0,1))=0 _TextureMix("Tiled texture strength",Range(0,1))=0
 }
 SubShader {
  Tags { "RenderType"="Opaque" "RenderPipeline"="UniversalPipeline" "Queue"="Geometry" }
  Cull Off
  HLSLINCLUDE
   #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
   #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
   #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Shadows.hlsl"
   TEXTURE2D(_BaseMap); SAMPLER(sampler_BaseMap);
   CBUFFER_START(UnityPerMaterial)
   float4 _BaseColor; float4 _BaseMap_ST; float _Tiled,_TextureMix;
   CBUFFER_END
   float3 _LightDirection;
   struct ThinIn { float4 positionOS:POSITION; float3 normalOS:NORMAL; };
   struct ThinOut { float4 positionCS:SV_POSITION; float3 normalWS:TEXCOORD0; };
   ThinOut thinVert(ThinIn v){ThinOut o;o.positionCS=TransformObjectToHClip(v.positionOS.xyz);o.normalWS=TransformObjectToWorldNormal(v.normalOS);return o;}
   ThinOut shadowVert(ThinIn v){
    ThinOut o;o.normalWS=TransformObjectToWorldNormal(v.normalOS);
    o.positionCS=TransformWorldToHClip(ApplyShadowBias(TransformObjectToWorld(v.positionOS.xyz),o.normalWS,_LightDirection));
    #if UNITY_REVERSED_Z
    o.positionCS.z=min(o.positionCS.z,UNITY_NEAR_CLIP_VALUE);
    #else
    o.positionCS.z=max(o.positionCS.z,UNITY_NEAR_CLIP_VALUE);
    #endif
    return o;
   }
   half4 depthFrag(ThinOut i):SV_Target { return 0; }
   half4 normalFrag(ThinOut i):SV_Target { return half4(normalize(i.normalWS),0); }
  ENDHLSL
  Pass {
   Name "ForwardLit" Tags { "LightMode"="UniversalForward" }
   HLSLPROGRAM
   #pragma target 3.0
   #pragma vertex vert
   #pragma fragment frag
   #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE _MAIN_LIGHT_SHADOWS_SCREEN
   #pragma multi_compile _ _ADDITIONAL_LIGHTS_VERTEX _ADDITIONAL_LIGHTS
   #pragma multi_compile_fragment _ _ADDITIONAL_LIGHT_SHADOWS
   #pragma multi_compile_fragment _ _SHADOWS_SOFT _SHADOWS_SOFT_LOW _SHADOWS_SOFT_MEDIUM _SHADOWS_SOFT_HIGH
   #pragma multi_compile_fragment _ _SCREEN_SPACE_OCCLUSION
   #pragma multi_compile _ _CLUSTER_LIGHT_LOOP
   #pragma multi_compile_fog
   #include "CityAir.hlsl"
   struct Attributes { float4 positionOS:POSITION; float3 normalOS:NORMAL; float4 color:COLOR; float2 uv:TEXCOORD0; };
   struct Varyings { float4 positionCS:SV_POSITION; float3 positionWS:TEXCOORD0; float3 normalWS:TEXCOORD1; half4 color:COLOR; float2 uv:TEXCOORD2; half4 fogAndVertex:TEXCOORD3; };
   Varyings vert(Attributes v){
    Varyings o;o.positionWS=TransformObjectToWorld(v.positionOS.xyz);o.positionCS=TransformWorldToHClip(o.positionWS);
    o.normalWS=TransformObjectToWorldNormal(v.normalOS);o.color=v.color;o.uv=v.uv;
    o.fogAndVertex=half4(ComputeFogFactor(o.positionCS.z),VertexLighting(o.positionWS,o.normalWS));return o;
   }
   half4 frag(Varyings i,bool front:SV_IsFrontFace):SV_Target {
    float finish=_Tiled>.5?0:floor(i.uv.x);
    half3 image=SAMPLE_TEXTURE2D(_BaseMap,sampler_BaseMap,i.uv).rgb;
    half3 base=i.color.rgb*_BaseColor.rgb;if(finish!=5)base*=.84;
    base*=_Tiled>.5?lerp(half3(1,1,1),image*1.35,_TextureMix):finish==3?image:half3(1,1,1);
    float3 n=normalize(i.normalWS);if(!front)n=-n;
    InputData light=(InputData)0;light.positionWS=i.positionWS;light.positionCS=i.positionCS;light.normalWS=n;light.viewDirectionWS=GetWorldSpaceNormalizeViewDir(i.positionWS);
    light.shadowCoord=TransformWorldToShadowCoord(i.positionWS);light.fogCoord=i.fogAndVertex.x;light.vertexLighting=i.fogAndVertex.yzw;
    light.bakedGI=SampleSH(n);light.normalizedScreenSpaceUV=GetNormalizedScreenSpaceUV(i.positionCS);light.shadowMask=half4(1,1,1,1);
    SurfaceData s=(SurfaceData)0;s.albedo=base;s.occlusion=1;s.alpha=1;s.normalTS=half3(0,0,1);
    s.metallic=finish==2?.5:0;s.smoothness=finish==2?.68:finish==1?.62:finish==3?.34:finish==4?.3:_TextureMix>.1?.32:.12;
    s.emission=finish==5?base*.9:0;
    half4 color=UniversalFragmentPBR(light,s);color.rgb=CityFog(color.rgb,i.fogAndVertex.x,i.positionWS);return half4(color.rgb,1);
   }
   ENDHLSL
  }
  Pass { Name "ShadowCaster" Tags { "LightMode"="ShadowCaster" } ZWrite On ColorMask 0
   HLSLPROGRAM
   #pragma vertex shadowVert
   #pragma fragment depthFrag
   ENDHLSL }
  Pass { Name "DepthOnly" Tags { "LightMode"="DepthOnly" } ZWrite On ColorMask R
   HLSLPROGRAM
   #pragma vertex thinVert
   #pragma fragment depthFrag
   ENDHLSL }
  Pass { Name "DepthNormals" Tags { "LightMode"="DepthNormals" } ZWrite On
   HLSLPROGRAM
   #pragma vertex thinVert
   #pragma fragment normalFrag
   ENDHLSL }
 }
}
