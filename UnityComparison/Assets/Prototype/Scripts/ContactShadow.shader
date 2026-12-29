// The dark patch a vehicle leaves on the asphalt: deepest under the tyres, soft towards the sills.
Shader "Business Simulator/Contact Shadow" {
 SubShader {
  Tags { "RenderPipeline"="UniversalPipeline" "Queue"="Geometry+460" "RenderType"="Transparent" }
  Pass {
   Blend DstColor Zero ZWrite Off Cull Off Offset -2,-2
   HLSLPROGRAM
   #pragma vertex vert
   #pragma fragment frag
   #pragma multi_compile_instancing
   #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
   struct A { float4 positionOS:POSITION;float2 uv:TEXCOORD0;UNITY_VERTEX_INPUT_INSTANCE_ID };
   struct V { float4 pos:SV_POSITION;float2 at:TEXCOORD0;float2 size:TEXCOORD1;float far_:TEXCOORD2; };
   V vert(A i){V o;UNITY_SETUP_INSTANCE_ID(i);float3 w=TransformObjectToWorld(i.positionOS.xyz);float4x4 m=GetObjectToWorldMatrix();o.size=float2(length(m._m00_m10_m20),length(m._m01_m11_m21));o.at=(i.uv-.5)*o.size;o.pos=TransformWorldToHClip(w);o.far_=distance(w,_WorldSpaceCameraPos);return o;}
   half4 frag(V i):SV_Target{
    float2 half_=i.size*.5,a=abs(i.at);const float soft=.34;float2 q=a-(half_-soft);float edge=length(max(q,0))+min(max(q.x,q.y),0);
    half body=1-smoothstep(-soft*.9,soft,edge);
    float2 wheel=(a-float2(half_.x-.30,half_.y*.62))/float2(.20,.34);half tyre=exp(-dot(wheel,wheel)*1.1);
    half dark=saturate(body*.62+tyre*.35*body)*(1-smoothstep(70,130,i.far_));return half4((1-dark).xxx,1);
   }
   ENDHLSL
  }
 }
}
