// The sky is a photograph. Two of them cross over while the weather or the time of day changes.
Shader "Hidden/Business Simulator/Sky Photo" {
 Properties { _From("Before",2D)="black"{} _To("Now",2D)="black"{} }
 SubShader {
  Tags { "Queue"="Background" "RenderType"="Background" "PreviewType"="Skybox" }
  Cull Off ZWrite Off
  Pass {
   HLSLPROGRAM
   #pragma vertex vert
   #pragma fragment frag
   #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
   TEXTURE2D(_From);SAMPLER(sampler_From);TEXTURE2D(_To);SAMPLER(sampler_To);
   float4 _FromView,_ToView; // x turn, y brightness
   float _SkyMix;
   struct A { float4 positionOS:POSITION; };
   struct V { float4 positionCS:SV_POSITION; float3 way:TEXCOORD0; };
   V vert(A v){V o;o.positionCS=TransformObjectToHClip(v.positionOS.xyz);o.way=v.positionOS.xyz;return o;}
   half3 Photo(TEXTURE2D_PARAM(map,smp),float3 d,float4 view){
    // The picture holds the upper half and a sliver below the horizon (528 of 1024 rows).
    float2 uv=float2(frac(atan2(d.x,d.z)*.15915494+view.x),1-acos(clamp(d.y,-1,1))*.31830989*1024/528);
    half3 v=SAMPLE_TEXTURE2D_LOD(map,smp,float2(uv.x,max(uv.y,.004)),0).rgb;v*=v;return min(v/max(1-v,.04),14)*view.y;
   }
   half4 frag(V i):SV_Target{
    float3 d=normalize(i.way);half3 c=Photo(TEXTURE2D_ARGS(_To,sampler_To),d,_ToView);
    if(_SkyMix<1)c=lerp(Photo(TEXTURE2D_ARGS(_From,sampler_From),d,_FromView),c,_SkyMix);
    // Melts into the haze over the land.
    c=lerp(unity_FogColor.rgb,c,smoothstep(-.02,.14,d.y));
    return half4(c,1);
   }
   ENDHLSL
  }
 }
}
