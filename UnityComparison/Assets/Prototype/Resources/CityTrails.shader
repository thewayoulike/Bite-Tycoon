// Draws the marks that feet and tyres leave (BusinessTrails.cs). Red: prints. Green: grass pressed down.
Shader "Hidden/Business/City Trails" {
 SubShader {
  Cull Off ZWrite Off ZTest Always
  HLSLINCLUDE
  #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
  struct A { float3 at:POSITION;float2 uv:TEXCOORD0;float4 color:COLOR; };
  struct V { float4 at:SV_POSITION;float2 uv:TEXCOORD0;float4 color:COLOR; };
  V vert(A i){V o;o.at=float4(i.at.xy,.5,1);
#if UNITY_UV_STARTS_AT_TOP
   o.at.y=-o.at.y;
#endif
   o.uv=i.uv;o.color=i.color;return o;}
  ENDHLSL
  Pass {
   Name "Move and fade"
   HLSLPROGRAM
   #pragma vertex vert
   #pragma fragment frag
   TEXTURE2D(_TrailBefore);SAMPLER(sampler_TrailBefore);float4 _TrailShift,_TrailFade;
   half4 frag(V i):SV_Target{
    float2 at=i.uv+_TrailShift.xy;if(any(at<0)||any(at>1))return 0;
    return max(SAMPLE_TEXTURE2D_LOD(_TrailBefore,sampler_TrailBefore,at,0)-_TrailFade,0);
   }
   ENDHLSL
  }
  Pass {
   Name "Mark"
   BlendOp Max Blend One One
   HLSLPROGRAM
   #pragma vertex vert
   #pragma fragment frag
   half4 frag(V i):SV_Target{
    float2 p=i.uv;
    float sole=1-smoothstep(.62,1,length((p-float2(0,.34))/float2(.95,.64))),heel=1-smoothstep(.6,1,length((p+float2(0,.66))/float2(.72,.33)));
    float tread=(1-smoothstep(.7,1,abs(p.x)))*(.82+.18*step(0,sin(p.x*9)));
    float soft=1-smoothstep(.25,1,length(p));
    return half4(max(max(sole,heel)*i.color.r,tread*i.color.b),soft*i.color.g,0,1);
   }
   ENDHLSL
  }
 }
}
