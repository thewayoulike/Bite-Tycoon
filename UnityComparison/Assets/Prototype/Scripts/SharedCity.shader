Shader "Business Simulator/Shared City" {
 Properties {
  _BaseMap("Surface",2D)="white"{} _BaseColor("Tint",Color)=(1,1,1,1)
  _Smoothness("Smoothness",Range(0,1))=.2 _Metallic("Metal",Range(0,1))=0
  _Glow("Night glow",Float)=0 _TextureMix("Surface texture",Range(0,1))=0
  _GrassSurface("Grass: 1 mixed landscape, 2 lawn",Float)=0
  _GrassMap("Scanned turf",2D)="white"{} _GrassNormal("Turf normal",2D)="bump"{}
  _RoadMap("Asphalt",2D)="white"{} _RoadSurface("Asphalt: 1 mixed, 2 road",Float)=0
  _RoadNormal("Road surface normal",2D)="bump"{}
  _RoadMarkings("Worn road paint",Float)=0
  _PavingJoints("Paving slab joints",Float)=0
  _Foliage("Leaf clusters",Float)=0
  _WildGround("Forest floor and hills",Float)=0
  _WallRelief("Walls: 1 plaster and stone, 2 brick",Float)=0
  _WallCracks("Wall cracks and chips",2D)="grey"{} _RockCracks("Rock cracks",2D)="grey"{}
  _BrickNormal("Brick normal",2D)="bump"{}
  _Vehicle("Vehicle: 1 paint, 2 lacquer and metal, 3 rubber",Float)=0 _VehicleFinish("Vehicle roughness and metalness",2D)="grey"{}
 }
 SubShader {
  Tags { "RenderType"="Opaque" "RenderPipeline"="UniversalPipeline" }
  Cull Off
  Pass {
   Tags { "LightMode"="UniversalForward" }
   HLSLPROGRAM
   #pragma vertex vert
   #pragma fragment frag
   #pragma multi_compile_fog
   #pragma multi_compile_instancing
   // One group size. Otherwise browsers build this large shader again for every size of crowd or forest, a second each.
   #pragma instancing_options forcemaxcount:128 nolightprobe nolightmap
   #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE _MAIN_LIGHT_SHADOWS_SCREEN
   #pragma multi_compile_fragment _ _SHADOWS_SOFT
   #include "CityLighting.hlsl"
   #include "MallCut.hlsl"
   TEXTURE2D(_GrassMap); SAMPLER(sampler_GrassMap);
   TEXTURE2D(_GrassNormal); SAMPLER(sampler_GrassNormal);
   TEXTURE2D(_RoadMap); SAMPLER(sampler_RoadMap);
   TEXTURE2D(_RoadNormal); SAMPLER(sampler_RoadNormal);
   #define GRASS_TEXTURED
   #include "NaturalGrass.hlsl"
   #include "SurfaceRelief.hlsl"
   TEXTURE2D(_BaseMap); SAMPLER(sampler_BaseMap);
   CBUFFER_START(UnityPerMaterial)
   float4 _BaseColor; float4 _BaseMap_ST; float _Smoothness,_Metallic,_Glow,_TextureMix,_GrassSurface,_RoadSurface,_RoadMarkings,_PavingJoints,_Foliage,_WildGround,_WallRelief,_Vehicle;
   CBUFFER_END
   #include "VehicleFinish.hlsl"
   float _CitySnow,_CityNight;
   struct Attributes { float4 positionOS:POSITION; float3 normalOS:NORMAL; float4 color:COLOR; float2 uv:TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID };
   struct Varyings { float4 positionCS:SV_POSITION; float3 positionWS:TEXCOORD0; half3 normalWS:TEXCOORD1; half4 color:COLOR; float2 uv:TEXCOORD2; half fog:TEXCOORD3; float3 local:TEXCOORD4; half3 localNormal:TEXCOORD5; };
   Varyings vert(Attributes v){Varyings o;UNITY_SETUP_INSTANCE_ID(v);o.positionWS=TransformObjectToWorld(v.positionOS.xyz);o.positionCS=TransformWorldToHClip(o.positionWS);o.normalWS=TransformObjectToWorldNormal(v.normalOS);o.color=v.color;o.localNormal=v.normalOS;
    // Measured in metres whatever size the model was saved at.
    o.local=v.positionOS.xyz*float3(length(GetObjectToWorldMatrix()._m00_m10_m20),length(GetObjectToWorldMatrix()._m01_m11_m21),length(GetObjectToWorldMatrix()._m02_m12_m22));o.uv=TRANSFORM_TEX(v.uv,_BaseMap);o.fog=ComputeFogFactor(o.positionCS.z);
#ifdef INSTANCING_ON
    // Forest: neighbours of one species differ a little in tone.
    float3 root=TransformObjectToWorld(float3(0,0,0));float tone=frac(sin(dot(floor(root.xz*2),float2(12.7,78.2)))*437.5);
    o.color.rgb*=lerp(half3(.72,.82,.74),half3(1.04,1.02,.92),tone);
#endif
    return o;}
   half4 frag(Varyings i):SV_Target {
    OpenMallHall(i.positionWS);
    half3 n=normalize(i.normalWS),view=GetWorldSpaceNormalizeViewDir(i.positionWS);
    half3 base=i.color.rgb*_BaseColor.rgb;
    base*=lerp(1,SAMPLE_TEXTURE2D(_BaseMap,sampler_BaseMap,i.uv).rgb*1.5,_TextureMix);
    bool green=i.color.g>i.color.r+.015 && i.color.g>i.color.b+.035;
    bool lawn=_GrassSurface>1.5||(_GrassSurface>.5&&green&&i.positionWS.y<.45);
    bool asphalt=_RoadSurface>1.5||(_RoadSurface>.5&&i.color.b>i.color.r&&i.color.r<.22);
    bool wild=_WildGround>.5,flat_=n.y>.65;
    float2 across=fwidth(i.positionWS.xz);float footprint=max(across.x,across.y);
    GroundLayers ground=(GroundLayers)0;
    if((flat_&&(lawn||asphalt||_PavingJoints>.5))||(wild&&n.y>.35))ground=LayeredGround(i.positionWS.xz,footprint);
    if(lawn&&flat_)base=GrassSurface(i.positionWS,n,ground,footprint);
    if(wild&&n.y>.35){
     // Forest floor and hillsides keep their own colours under the same three layers.
     float amount=smoothstep(.35,.7,n.y),growth=smoothstep(.04,.12,max(base.r,base.g)-min(base.r,min(base.g,base.b)));
     base*=lerp(half3(1,1,1),lerp(half3(1,1,1)*(1+ground.light*.6),GrassTint(ground)*(1+ground.light*.6),growth),amount);
     // The land rises from the fields: their turf carries on up the first slope and thins out unevenly.
     half field=(1-smoothstep(.4,2.2,i.positionWS.y+ground.patchMix*1.6))*amount;half3 turfNormal=n;
     n=normalize(n+half3(ground.bump.x,0,ground.bump.y)*.8*amount);
     if(field>.01){half3 turf=GrassSurface(i.positionWS,turfNormal,ground,footprint);base=lerp(base,turf,field);n=normalize(lerp(n,turfNormal,field));}
    }
    if(asphalt&&flat_){
     float2 first=i.positionWS.xz/5,second=mul(float2x2(.799,-.602,.602,.799),i.positionWS.xz)/3.4+.37;
     float blend=smoothstep(-.28,.28,ground.patchMix);
     half3 detail=UnpackNormal(SAMPLE_TEXTURE2D(_RoadNormal,sampler_RoadNormal,first));
     n=normalize(half3(detail.x*.2+ground.bump.x*.45,1,detail.y*.2+ground.bump.y*.45));
     half3 surface=GroundPhoto(TEXTURE2D_ARGS(_RoadMap,sampler_RoadMap),first,second,blend,footprint);
     float grit=lerp(1,.83+GrassNoise(i.positionWS.xz*58)*.34,1-smoothstep(.008,.08,footprint));
     base=lerp(half3(.24,.235,.225),surface*half3(.98,.97,.93),.68)*grit*(1+ground.light*.75)*lerp(half3(.97,.99,1.03),half3(1.05,1.0,.94),saturate(ground.hue*.5+.5));
    }
    if(asphalt&&n.y>.65){
     // Resurfaced patches and faint seams stop long streets reading as one flat strip.
     float2 cell=floor(i.positionWS.xz/float2(3.1,7.3));float patchTone=frac(sin(dot(cell,float2(12.7,78.2)))*437.5);
     base*=lerp(1,.9,step(.8,patchTone))*1.22;
    }
    half relief=0;
    if(_WallRelief>.5&&abs(n.y)<.45){
     // Dark frames and railings stay clean; the pale and brick faces are the ones that break.
     half open_=1,wear=smoothstep(.02,.12,dot(base,half3(.3,.5,.2)));
     // Set for the usual camera height and eased off up close; some streets are better kept than others.
     float3 grain=fwidth(i.positionWS);
     wear*=lerp(.55,1,smoothstep(.008,.04,max(grain.x,max(grain.y,grain.z))))*lerp(.45,1.1,smoothstep(.25,.75,GrassNoise(i.positionWS.xz/31)));
     half3 cracks=WallRelief(i.local,normalize(i.localNormal),open_);bool brick=_WallRelief>1.5;
     // Turned with the building, worked out from the two normals: no per-object data is needed here.
     half2 own=normalize(i.localNormal.xz+1e-4),out_=normalize(n.xz+1e-4);half c=dot(own,out_),s=own.x*out_.y-own.y*out_.x;
     half3 tilt=half3(c*cracks.x-s*cracks.z,cracks.y,s*cracks.x+c*cracks.z)*(brick?.55:1.15)*wear;
     if(brick)tilt+=BrickRelief(i.positionWS,n,i.uv)*.8;
     n=normalize(n+tilt);base*=lerp(1,open_,(brick?.35:.6)*wear);relief=1;
    }
    if(wild){
     // Bare rock: large plates that show from across the city, smaller breaks close by.
     half most=max(i.color.r,max(i.color.g,i.color.b)),least=min(i.color.r,min(i.color.g,i.color.b));
     half bare=1-smoothstep(.36,.5,(most-least)/max(most,.001));
     bare*=1-.75*smoothstep(.62,.8,i.color.g);
     if(bare>.01){
      half far_,near_;half3 plates=RockRelief(i.positionWS,n,52,far_),breaks=RockRelief(i.positionWS,n,13,near_);
      n=normalize(n+(plates*.75+breaks*.5)*bare);base*=lerp(1,far_*lerp(1,near_,.7),bare*.8);
     }
    }
    if(_Foliage>.5&&i.color.g>i.color.r*1.05){
     // Leaf-sized light and shade; fades before it can shimmer in the distance.
     float3 q=i.positionWS;float size=length(fwidth(q));
     float leaves=GrassNoise(q.xz*7+q.y*3.1)*.5+GrassNoise(q.xy*11+q.z*4.7)*.5;
     base*=lerp(1,.8+leaves*.4,1-smoothstep(.05,.3,size));
     n=normalize(n+half3(GrassNoise(q.zy*9)-.5,GrassNoise(q.xz*9)-.5,GrassNoise(q.xy*9)-.5)*.35*(1-smoothstep(.05,.3,size)));
    }
    if(_PavingJoints>.5&&n.y>.65){
     float2 slab=i.positionWS.xz/1.25,edge=abs(frac(slab)-.5),wide=fwidth(slab);
     float joint=max(smoothstep(.47-wide.x,.5,edge.x),smoothstep(.47-wide.y,.5,edge.y));
     float tone=frac(sin(dot(floor(slab),float2(41.3,17.9)))*271.3),fade=1-smoothstep(.12,.5,max(wide.x,wide.y));
     base*=lerp(1,(.95+tone*.11)*(1-joint*.34),fade);
     base*=(1+ground.light*.45)*lerp(half3(.98,.99,1.02),half3(1.03,1.0,.95),saturate(ground.hue*.5+.5));
     n=normalize(n+half3(ground.bump.x,0,ground.bump.y)*.25);
    }
    if(_RoadMarkings>.5)base*=lerp(.76,1, smoothstep(.12,.55,GrassNoise(i.positionWS.xz*11)));
    base=lerp(base,half3(.76,.82,.86),_CitySnow*smoothstep(.64,.95,n.y));
    Light light=CityMainLight(i.positionWS);
    half diffuse=saturate(dot(n,light.direction));half3 ambient=max(SampleSH(n),half3(.22,.23,.23)*(1-_CityNight*.72));
    if(_Vehicle>.5){
     half rough,metal;VehicleSurface(_Vehicle,i.local,normalize(i.localNormal),i.color.rgb,base,rough,metal);
     if(dot(n,view)<0)n=-n;
     return half4(MixFog(VehicleLight(base,rough,metal,n,view,light,ambient,_CityNight),i.fog),1);
    }
    half smoothVal=wild?.02:asphalt?min(_Smoothness,.12):_Smoothness;
    half spec=pow(saturate(dot(n,normalize(light.direction+view))),lerp(12,180,smoothVal))*smoothVal*(1-relief*.7);
    half3 reflection=lerp(half3(.14,.22,.26),half3(.58,.68,.75),saturate(reflect(-view,n).y*.5+.5));
    half3 color=base*(ambient+light.color*diffuse*light.shadowAttenuation)+light.color*spec*light.shadowAttenuation*.45+reflection*_Metallic*.28;
    color+=base*half3(1.12,.94,.72)*_Glow*(.10+_CityNight*1.65);return half4(MixFog(color,i.fog),1);
   }
   ENDHLSL
  }
  UsePass "Universal Render Pipeline/Lit/ShadowCaster"
  // Opened walls have to be open here too, or the ambient shade would show where they stood.
  Pass {
   Name "DepthOnly" Tags { "LightMode"="DepthOnly" }
   ZWrite On ColorMask R
   HLSLPROGRAM
   #pragma vertex vert
   #pragma fragment frag
   #pragma multi_compile_instancing
   // One group size. Otherwise browsers build this large shader again for every size of crowd or forest, a second each.
   #pragma instancing_options forcemaxcount:128 nolightprobe nolightmap
   #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
   #include "MallCut.hlsl"
   CBUFFER_START(UnityPerMaterial)
   float4 _BaseColor; float4 _BaseMap_ST; float _Smoothness,_Metallic,_Glow,_TextureMix,_GrassSurface,_RoadSurface,_RoadMarkings,_PavingJoints,_Foliage,_WildGround,_WallRelief,_Vehicle;
   CBUFFER_END
   struct Attributes { float4 positionOS:POSITION; UNITY_VERTEX_INPUT_INSTANCE_ID };
   struct Varyings { float4 positionCS:SV_POSITION; float3 positionWS:TEXCOORD0; };
   Varyings vert(Attributes v){Varyings o;UNITY_SETUP_INSTANCE_ID(v);o.positionWS=TransformObjectToWorld(v.positionOS.xyz);o.positionCS=TransformWorldToHClip(o.positionWS);return o;}
   half4 frag(Varyings i):SV_Target { OpenMallHall(i.positionWS); return 0; }
   ENDHLSL
  }
 }
}
