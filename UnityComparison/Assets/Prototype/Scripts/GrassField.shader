Shader "Business Simulator/Grass Field" {
 Properties { [NoScaleOffset] _Growth("Where and how tall",2D)="black"{} [NoScaleOffset] _Ground("Height of the ground",2D)="black"{} }
 SubShader {
  Tags {"RenderType"="Opaque" "RenderPipeline"="UniversalPipeline"}
  Cull Off
  Pass {
   Tags {"LightMode"="UniversalForward"}
   HLSLPROGRAM
   #pragma target 3.5
   #pragma vertex vert
   #pragma fragment frag
   #pragma multi_compile_instancing
   #pragma multi_compile_fog
   #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE _MAIN_LIGHT_SHADOWS_SCREEN
   #include "CityLighting.hlsl"
   #include "CityAir.hlsl"
   #include "NaturalGrass.hlsl"
   #include "SurfaceDepth.hlsl"
   TEXTURE2D(_Growth);SAMPLER(sampler_Growth);TEXTURE2D(_Ground);SAMPLER(sampler_Ground);
   float4 _FieldArea; // corner, 1/size, how far blades are drawn
   float _CitySnow,_CityNight,_CityWind;
   struct Attributes {float4 positionOS:POSITION;float3 normalOS:NORMAL;float4 side:TANGENT;float2 root:TEXCOORD0;float2 up:TEXCOORD1;half4 color:COLOR;UNITY_VERTEX_INPUT_INSTANCE_ID};
   struct Varyings {float4 positionCS:SV_POSITION;float3 positionWS:TEXCOORD0;half3 normalWS:TEXCOORD1;half4 base:TEXCOORD2;half2 fog:TEXCOORD3;};
   Varyings vert(Attributes i){
    UNITY_SETUP_INSTANCE_ID(i);
    Varyings o=(Varyings)0;float3 middle=TransformObjectToWorld(float3(0,0,0));float2 at=middle.xz+i.root;float2 uv=(at-_FieldArea.xy)*_FieldArea.z;
    half grow=SAMPLE_TEXTURE2D_LOD(_Growth,sampler_Growth,uv,0).r;float ground=SAMPLE_TEXTURE2D_LOD(_Ground,sampler_Ground,uv,0).r;
    float away=distance(float3(at.x,ground,at.y),_WorldSpaceCameraPos);bool flower=i.color.r>.1;
    // Fewer and broader blades the further they are, lower at the very end.
    float3 step_=smoothstep(float3(9,24,46),float3(19,44,70),away);float keep=lerp(lerp(lerp(1,.36,step_.x),.124,step_.y),.044,step_.z);float fade=1-smoothstep(.7,1,away/_FieldArea.w);
    float left=flower?1-smoothstep(.2,.5,away/_FieldArea.w)*.82-i.up.y:keep-i.up.y;float sprout=smoothstep(0,.05,left)*fade;
    float wild=smoothstep(.34,.72,grow),patch_=GrassNoise(at*.085+3.7),drift=GrassNoise(at*.31+17);
    half h=grow*lerp(.52,.56,wild)*lerp(1,.62+.62*patch_+.18*drift,wild);
    if(flower){
     // Flowers come in drifts: purple here, white there, none in between. Only a few daisies in a mown lawn.
     bool white=i.color.b>.5;float bloom=GrassNoise(at*.115+(white?61.3:9.1))*.72+GrassNoise(at*.5+(white?5:29))*.28;
     float want=wild>.5?smoothstep(.44,.74,bloom):(white?smoothstep(.66,.8,bloom)*.35:0);if(i.color.g>want)sprout=0;h=wild>.5?max(h,.24)*.92:h*.75;
    }
    if(grow<.12||sprout<=.01||_CitySnow>.65){o.positionCS=float4(2,2,2,1);return o;}
    float rise=i.up.x;float3 p=float3(at.x,ground-.012,at.y);h*=sprout*(1-_CitySnow*.8);
    if(flower){
     // Petals keep their size; only the stalk follows the height of the grass.
     float grownUp=h/.45;float3 q=i.positionOS.xyz;p+=float3(q.x*.8,q.y*.45*grownUp,q.z*.8)*lerp(1,1.9,smoothstep(12,60,away))*float3(1,1/lerp(1,1.9,smoothstep(12,60,away)),1);
     rise=saturate(q.y);
    }else{
     float wide=lerp(.0068,.0125,wild)*lerp(lerp(lerp(1,1.55,step_.x),2.6,step_.y),4,step_.z);
     p+=float3(i.positionOS.x*h*.95,i.positionOS.y*h,i.positionOS.z*h*.95)+i.side.xyz*wide*2;
    }
    // Gusts cross the field; every blade trembles a little on its own.
    float wind=.35+min(_CityWind,2)*.4,wave=GrassNoise(at*.16-_Time.y*float2(.55,.24)),gust=smoothstep(.35,.85,wave);
    float bend=rise*rise*h*(gust*.46*wind+sin(_Time.y*2.3+i.color.g*6.3+at.x*.7)*.10*wind);p.xz+=float2(.92,.39)*bend;p.y-=bend*bend*.5/max(h,.05);
    half pressed=Trail(at).g;
    if(pressed>.01){float2 e=float2(.15,0);float2 off=float2(Trail(at-e.xy).g-Trail(at+e.xy).g,Trail(at-e.yx).g-Trail(at+e.yx).g);p.xz+=off/max(length(off),.05)*rise*h*pressed*.8;p.y-=rise*h*pressed*.75;}
    GroundLayers layers=LayeredGround(at,.3);half3 colour;
    if(!flower){
     half3 turf=GrassColour(at)*GrassTint(layers);
     // Lush dark hollows beside pale dry tops, as in a real meadow.
     half3 lush=turf*half3(.62,.92,.62),pale=turf*half3(1.55,1.40,1.05);half3 meadow=lerp(lush,pale,saturate(patch_*.75+drift*.35-.08));
     colour=lerp(turf*1.12,meadow,wild)*(.80+.42*i.color.g);if(i.color.g>.93)colour=lerp(colour,half3(.36,.31,.14),.55*wild+.2);
     colour*=lerp(lerp(.62,.40,wild),1.32,pow(saturate(rise),.8))*(1+gust*.16*rise*wild);
    }
    else colour=i.color.r<.35?GrassColour(at)*1.05:i.color.r<.6?lerp(half3(.20,.075,.40),half3(.46,.24,.74),saturate(i.color.g*1.4)):i.color.r<.9?half3(.80,.80,.74):half3(.78,.52,.05);
    o.positionWS=p;o.positionCS=TransformWorldToHClip(p);
    half3 n=normalize(lerp(i.normalOS,half3(0,1,0),flower?.35:.45)+half3(layers.bump.x,0,layers.bump.y)*.6);
    o.normalWS=n;o.base=half4(colour,flower&&i.color.r>.35?.25:rise);o.fog=half2(ComputeFogFactor(o.positionCS.z),rise);return o;
   }
   half4 frag(Varyings i):SV_Target{
    half3 n=normalize(i.normalWS);Light light=CityMainLight(i.positionWS);
    half3 view=normalize(_WorldSpaceCameraPos-i.positionWS);
    half diffuse=saturate(dot(n,light.direction))*.62+.38;
    // Thin leaves let the sun through when you look towards it, and shine a little along their length.
    half through=pow(saturate(dot(-view,light.direction)*.5+.5),4)*i.base.a*.75;half shine=pow(saturate(dot(n,normalize(view+light.direction))),18)*.10*i.base.a;
    half3 ambient=max(SampleSH(half3(0,1,0)),half3(.18,.2,.22)*(1-_CityNight*.75))*lerp(.7,1.05,i.fog.y);
    half3 color=i.base.rgb*(ambient+light.color*light.shadowAttenuation*(diffuse+through*half3(1.1,1.15,.55)))+light.color*light.shadowAttenuation*shine;
    color=lerp(color,(ambient+light.color*diffuse*light.shadowAttenuation)*.8,_CitySnow*.8*i.fog.y);
    return half4(CityFog(color,i.fog.x,i.positionWS),1);
   }
   ENDHLSL
  }
 }
}
