// Light under a street lamp or in front of a car: a cone of lit air (_Kind 0), the pool on the ground (1) and the glow round the lamp itself (2).
Shader "Hidden/Business Simulator/Lamp Light" {
 Properties { _Colour("Colour",Color)=(1,.8,.5,1) _Kind("Kind",Float)=0 _Far("Seen from",Float)=150 }
 SubShader {
  Tags { "RenderPipeline"="UniversalPipeline" "Queue"="Transparent+20" "RenderType"="Transparent" }
  Blend One One ZWrite Off Cull Off
  Pass {
   HLSLPROGRAM
   #pragma vertex vert
   #pragma fragment frag
   #pragma multi_compile_instancing
   #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
   CBUFFER_START(UnityPerMaterial)
   float4 _Colour;float _Kind;float _Far;
   CBUFFER_END
   struct A { float4 positionOS:POSITION;float3 normalOS:NORMAL;float2 uv:TEXCOORD0;UNITY_VERTEX_INPUT_INSTANCE_ID };
   struct V { float4 positionCS:SV_POSITION;float3 world:TEXCOORD0;float3 normal:TEXCOORD1;float2 uv:TEXCOORD2; };
   V vert(A v){V o;UNITY_SETUP_INSTANCE_ID(v);
    if(_Kind>1.5){float3 c=TransformObjectToWorld(float3(0,0,0));o.world=c+(UNITY_MATRIX_V[0].xyz*v.positionOS.x+UNITY_MATRIX_V[1].xyz*v.positionOS.z)*length(GetObjectToWorldMatrix()._m00_m10_m20);o.normal=0;}
    else{o.world=TransformObjectToWorld(v.positionOS.xyz);o.normal=TransformObjectToWorldNormal(v.normalOS);}
    o.positionCS=TransformWorldToHClip(o.world);o.uv=v.uv;return o;}
   half4 frag(V i):SV_Target{
    half amount;float far_=distance(_WorldSpaceCameraPos,i.world),fade=(1-smoothstep(_Far*.6,_Far,far_));
    if(_Kind<.5){half facing=abs(dot(normalize(i.normal),normalize(_WorldSpaceCameraPos-i.world)));amount=facing*facing*facing*pow(max(1-i.uv.y,1e-4),1.7)*smoothstep(0,.06,i.uv.y+.03)*.5*smoothstep(1,5,far_);}
    else{float left=1-length(i.uv-.5)*2;if(left<.004)discard;amount=pow(left,_Kind>1.5?3.2:1.8);} 
    return half4(_Colour.rgb*amount*fade,0);
   }
   ENDHLSL
  }
 }
}
