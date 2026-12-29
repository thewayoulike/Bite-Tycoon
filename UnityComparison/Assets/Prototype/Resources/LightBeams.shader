// Sunlight made visible: short steps along each line of sight, asking the shadow map whether the sun reaches that bit of air.
Shader "Hidden/Business Simulator/Light Beams" {
 SubShader {
  Tags { "RenderPipeline"="UniversalPipeline" }
  ZTest Always ZWrite Off Cull Off
  HLSLINCLUDE
   #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
   #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
   #include "Packages/com.unity.render-pipelines.core/Runtime/Utilities/Blit.hlsl"
   TEXTURE2D_X_FLOAT(_AoDepth);
   float4 _BeamColour; // w: how far, in metres
   float4 _BeamStep;
   float Eye(float2 uv){return LinearEyeDepth(SAMPLE_TEXTURE2D_X_LOD(_AoDepth,sampler_PointClamp,uv,0).r,_ZBufferParams);}
  ENDHLSL
  Pass {
   HLSLPROGRAM
   #pragma vertex Vert
   #pragma fragment frag
   #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
   half4 frag(Varyings i):SV_Target{
    float2 uv=i.texcoord;float raw=SAMPLE_TEXTURE2D_X_LOD(_AoDepth,sampler_PointClamp,uv,0).r;
   #if !UNITY_REVERSED_Z
    raw=lerp(UNITY_NEAR_CLIP_VALUE,1,raw);
   #endif
    float3 world=ComputeWorldSpacePosition(uv,raw,UNITY_MATRIX_I_VP),ray=world-_WorldSpaceCameraPos;float far_=length(ray);ray/=max(far_,.001);
    // Only the air below the roofs is thick enough to show anything.
    float start=.5,end=min(far_,_BeamColour.w);const float top=26;
    if(_WorldSpaceCameraPos.y>top){if(ray.y>-.01)return 0;start=max(start,(top-_WorldSpaceCameraPos.y)/ray.y);}
    if(end<=start)return 0;
    float step_=(end-start)/14,t=start+step_*InterleavedGradientNoise(i.positionCS.xy,0);half seen=0;
    [loop]for(int n=0;n<14;n++){
     float3 at=_WorldSpaceCameraPos+ray*t;float4 c=TransformWorldToShadowCoord(at);
     half open_=all(c.xyz>0)&&all(c.xyz<1)?MainLightRealtimeShadow(c):0;
     seen+=open_*exp(-max(at.y,0)*.07);t+=step_;
    }
    half toward=.35+1.5*pow(saturate(dot(ray,_MainLightPosition.xyz)*.5+.5),4);
    return half4(seen/14*(1-exp(-(end-start)*.022))*toward,0,0,saturate(far_/200));
   }
   ENDHLSL
  }
  Pass { // Smooths without crossing the edges of buildings
   HLSLPROGRAM
   #pragma vertex Vert
   #pragma fragment frag
   half4 frag(Varyings i):SV_Target{
    half4 mid=SAMPLE_TEXTURE2D_X_LOD(_BlitTexture,sampler_LinearClamp,i.texcoord,0);half sum=mid.r,total=1;
    for(int n=-3;n<=3;n++){if(n==0)continue;half4 s=SAMPLE_TEXTURE2D_X_LOD(_BlitTexture,sampler_LinearClamp,i.texcoord+_BeamStep.xy*n,0);half w=exp(-n*n*.16)*saturate(1-abs(s.a-mid.a)*14);sum+=s.r*w;total+=w;}
    return half4(sum/total,0,0,mid.a);
   }
   ENDHLSL
  }
  Pass {
   Blend One One
   HLSLPROGRAM
   #pragma vertex Vert
   #pragma fragment frag
   half4 frag(Varyings i):SV_Target{return half4(_BeamColour.rgb*SAMPLE_TEXTURE2D_X_LOD(_BlitTexture,sampler_LinearClamp,i.texcoord,0).r,0);}
   ENDHLSL
  }
 }
}
