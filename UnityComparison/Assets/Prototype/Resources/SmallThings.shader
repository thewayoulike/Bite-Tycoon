// Little things in the air: _Shape 0 leaf, 1 ring of a raindrop, 2 soft puff, 3 drop of water, 4 foam spreading on water.
Shader "Hidden/Business Simulator/Small Things" {
 Properties { _Shape("Shape",Float)=0 _Lift("Drawn this much nearer",Float)=0 }
 SubShader {
  Tags { "RenderPipeline"="UniversalPipeline" "Queue"="Transparent" "RenderType"="Transparent" }
  Pass {
   Blend SrcAlpha OneMinusSrcAlpha ZWrite Off Cull Off
   HLSLPROGRAM
   #pragma vertex vert
   #pragma fragment frag
   #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
   CBUFFER_START(UnityPerMaterial)
   float _Shape,_Lift;
   CBUFFER_END
   float _CityNight;
   struct A { float4 positionOS:POSITION;float2 uv:TEXCOORD0;half4 color:COLOR; };
   struct V { float4 pos:SV_POSITION;float2 uv:TEXCOORD0;half4 color:COLOR; };
   V vert(A i){V o;float3 w=TransformObjectToWorld(i.positionOS.xyz);o.pos=TransformWorldToHClip(w);
    // Things on the ground are tested a hand nearer than they are, so grass and small kerbs never swallow them.
    if(_Lift>0){float3 to=_WorldSpaceCameraPos-w;float4 near=TransformWorldToHClip(w+to/max(length(to),.01)*_Lift);o.pos.z=near.z/near.w*o.pos.w;}o.uv=i.uv;o.color=i.color;return o;}
   half4 frag(V i):SV_Target{
    float2 p=i.uv*2-1;half a;half3 c=i.color.rgb*lerp(1,.3,_CityNight);
    if(_Shape<.5){float wide=.42*(1-p.y*p.y)*(1+.25*p.y);a=1-smoothstep(wide-.08,wide+.02,abs(p.x));c*=lerp(.7,1,smoothstep(0,.09,abs(p.x)));}
    else if(_Shape<1.5){float r=length(p);a=smoothstep(.55,.8,r)*(1-smoothstep(.82,1,r));}
    else if(_Shape<2.5){float r=length(p);a=pow(saturate(1-r),1.6);}
    else if(_Shape<3.5){float r=length(p);a=(1-smoothstep(.72,1,r))*lerp(.38,1,smoothstep(.25,.85,r));float glint=1-smoothstep(.1,.34,length(p-float2(-.28,.3)));c=c*lerp(.62,1.06,saturate(p.y*.5+.5))+glint*lerp(.7,.2,_CityNight);a=max(a,glint);}
    else{ // a torn ring of foam with bubbles, wider and thinner as it fades
     float r=length(p),turn=atan2(p.y,p.x);float torn=sin(turn*5+i.color.a*9)*.09+sin(turn*11+2)*.05+sin(turn*23+r*14)*.03;float band=1-smoothstep(.05,.24,abs(r-.70-torn));
     float2 cell=p*9,at=frac(cell)-.5;float bubble=smoothstep(.16,.34,length(at+.22*sin(floor(cell).yx*float2(12.7,7.3))));a=saturate(band*lerp(.35,1,bubble)+(1-smoothstep(.0,.65,r))*.16*bubble)*(1-smoothstep(.93,1,r));}
    return half4(c,a*i.color.a);
   }
   ENDHLSL
  }
 }
}
