// A thin sheet over a polished floor that shows the true mirror picture, stronger towards a flat angle.
Shader "Hidden/Business Simulator/Polished Floor" {
 SubShader {
  Tags { "RenderPipeline"="UniversalPipeline" "Queue"="Geometry+450" "RenderType"="Transparent" }
  Pass {
   Blend SrcAlpha OneMinusSrcAlpha ZWrite Off Cull Off
   HLSLPROGRAM
   #pragma vertex vert
   #pragma fragment frag
   #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
   TEXTURE2D(_SeaMirror);SAMPLER(sampler_SeaMirror);float4 _GroundMirror;
   struct A { float4 positionOS:POSITION; };struct V { float4 pos:SV_POSITION;float3 world:TEXCOORD0; };
   V vert(A i){V o;o.world=TransformObjectToWorld(i.positionOS.xyz);o.pos=TransformWorldToHClip(o.world);return o;}
   half4 frag(V i):SV_Target{
    float3 v=normalize(_WorldSpaceCameraPos-i.world);half flat_=.12+.6*pow(1-saturate(v.y),3);float2 uv=i.pos.xy*(_ScreenParams.zw-1),e=(_ScreenParams.zw-1)*2.5;
    // Four taps: polish is never a perfect mirror.
    half4 m=(SAMPLE_TEXTURE2D_LOD(_SeaMirror,sampler_SeaMirror,uv+e*float2(1,.4),0)+SAMPLE_TEXTURE2D_LOD(_SeaMirror,sampler_SeaMirror,uv+e*float2(-1,-.4),0)+SAMPLE_TEXTURE2D_LOD(_SeaMirror,sampler_SeaMirror,uv+e*float2(.4,-1),0)+SAMPLE_TEXTURE2D_LOD(_SeaMirror,sampler_SeaMirror,uv+e*float2(-.4,1),0))*.25;
    return half4(min(m.rgb/max(m.a,.01),3),m.a*flat_*_GroundMirror.x);
   }
   ENDHLSL
  }
 }
}
