// A soft bright edge laid over a person, so they stand out from the room. The front of the model is left alone.
Shader "Business Simulator/Person Rim" {
 SubShader {
  Tags { "Queue"="Transparent-10" "RenderType"="Transparent" "RenderPipeline"="UniversalPipeline" }
  Pass {
   Blend One One ZWrite Off ZTest LEqual Offset -1,-1
   HLSLPROGRAM
   #pragma vertex vert
   #pragma fragment frag
   #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
   float4 _CityRim; // rgb light, w strength
   struct A { float4 positionOS:POSITION; float3 normalOS:NORMAL; };
   struct V { float4 positionCS:SV_POSITION; float3 world:TEXCOORD0; half3 normal:TEXCOORD1; };
   V vert(A i){V o;o.world=TransformObjectToWorld(i.positionOS.xyz);o.positionCS=TransformWorldToHClip(o.world);o.normal=TransformObjectToWorldNormal(i.normalOS);return o;}
   half4 frag(V i):SV_Target{
    half3 n=normalize(i.normal);float3 away=_WorldSpaceCameraPos-i.world;half3 v=normalize(away);
    half edge=pow(1-saturate(dot(n,v)),3.5)*(.55+.45*n.y);
    half lit=.45+.55*saturate(dot(n,_MainLightPosition.xyz)*.5+.5);
    return half4(_CityRim.rgb*edge*lit*_CityRim.w*(1-smoothstep(45,80,length(away))),0);
   }
   ENDHLSL
  }
 }
}
