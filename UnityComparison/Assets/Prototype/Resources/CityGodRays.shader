// Beams from a low sun. The bright sky around the sun is smeared outwards; rooftops and trees cut gaps in it.
Shader "Hidden/Business Simulator/God Rays" {
 SubShader {
  Tags { "RenderPipeline"="UniversalPipeline" }
  ZTest Always ZWrite Off Cull Off
  HLSLINCLUDE
   #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
   #include "Packages/com.unity.render-pipelines.core/Runtime/Utilities/Blit.hlsl"
   float4 _RaySun; // xy place on screen, z width over height, w strength
   float4 _RayColour;
  ENDHLSL
  Pass { // Open sky near the sun
   HLSLPROGRAM
   #pragma vertex Vert
   #pragma fragment frag
   half4 frag(Varyings i):SV_Target{
    half3 c=SAMPLE_TEXTURE2D_X_LOD(_BlitTexture,sampler_LinearClamp,i.texcoord,0).rgb;
    half near_=1-smoothstep(.05,.75,length((i.texcoord-_RaySun.xy)*float2(_RaySun.z,1)));
    return smoothstep(_RayColour.w,_RayColour.w*2.2,dot(c,half3(.25,.6,.15)))*near_;
   }
   ENDHLSL
  }
  Pass { // Smear away from the sun
   HLSLPROGRAM
   #pragma vertex Vert
   #pragma fragment frag
   half4 frag(Varyings i):SV_Target{
    float2 uv=i.texcoord,step_=(_RaySun.xy-uv)*.85/20;uv+=step_*InterleavedGradientNoise(i.positionCS.xy,0);
    half sum=0,weight=1,total=0;
    for(int n=0;n<20;n++){sum+=SAMPLE_TEXTURE2D_X_LOD(_BlitTexture,sampler_LinearClamp,uv,0).r*weight;total+=weight;weight*=.94;uv+=step_;}
    return sum/total;
   }
   ENDHLSL
  }
  Pass { // Lay the beams over the picture
   Blend One One
   HLSLPROGRAM
   #pragma vertex Vert
   #pragma fragment frag
   half4 frag(Varyings i):SV_Target{return half4(_RayColour.rgb*SAMPLE_TEXTURE2D_X_LOD(_BlitTexture,sampler_LinearClamp,i.texcoord,0).r*_RaySun.w,0);}
   ENDHLSL
  }
 }
}
