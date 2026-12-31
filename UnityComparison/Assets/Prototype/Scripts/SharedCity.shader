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
  _Foliage("Leaves: 1 solid, 2 sprays cut out by the surface alpha",Float)=0 _LeafEdge("Soft leaf edges",Float)=0
  _WildGround("Forest floor and hills",Float)=0
  _WallRelief("Walls: 1 plaster and stone, 2 brick",Float)=0
  _WallCracks("Wall cracks and chips",2D)="grey"{} _RockCracks("Rock cracks",2D)="grey"{}
  _BrickNormal("Brick normal",2D)="bump"{}
  _Window("Building glass: 1 dark, 2 lamps on",Float)=0 _Sand("Beach",Float)=0
  _Away("Fading out",Range(0,1))=0
  _Vehicle("Vehicle: 1 paint, 2 lacquer and metal, 3 rubber",Float)=0 _VehicleFinish("Vehicle roughness and metalness",2D)="grey"{}
 }
 SubShader {
  Tags { "RenderType"="Opaque" "RenderPipeline"="UniversalPipeline" }
  Cull Off
  Pass {
   Tags { "LightMode"="UniversalForward" }
   AlphaToMask [_LeafEdge]
   HLSLPROGRAM
   #pragma vertex vert
   #pragma fragment frag
   #pragma multi_compile_fog
   #pragma multi_compile_instancing
   // One group size. Otherwise browsers build this large shader again for every size of crowd or forest, a second each.
   #pragma instancing_options forcemaxcount:128 nolightprobe nolightmap
   // One version only, always ready for shadows. A second one for views without any would stop the game for
   // seconds while the browser builds it, at the lake for instance; there the shadow map is simply empty.
   #define _MAIN_LIGHT_SHADOWS 1
   #define _SHADOWS_SOFT 1
   #include "CityLighting.hlsl"
   #include "CityAir.hlsl"
   #include "MallCut.hlsl"
   TEXTURE2D(_GrassMap); SAMPLER(sampler_GrassMap);
   TEXTURE2D(_GrassNormal); SAMPLER(sampler_GrassNormal);
   TEXTURE2D(_RoadMap); SAMPLER(sampler_RoadMap);
   TEXTURE2D(_RoadNormal); SAMPLER(sampler_RoadNormal);
   #define GRASS_TEXTURED
   #include "NaturalGrass.hlsl"
   #include "SurfaceRelief.hlsl"
   #include "SurfaceDepth.hlsl"
   TEXTURE2D(_BaseMap); SAMPLER(sampler_BaseMap);
   CBUFFER_START(UnityPerMaterial)
   float4 _BaseColor; float4 _BaseMap_ST; float _Smoothness,_Metallic,_Glow,_TextureMix,_GrassSurface,_RoadSurface,_RoadMarkings,_PavingJoints,_Foliage,_WildGround,_WallRelief,_Vehicle,_Window,_Sand,_Away,_LeafEdge;
   CBUFFER_END
   #include "VehicleFinish.hlsl"
   #include "BuildingGlass.hlsl"
   #include "Shoreline.hlsl"
   float _CitySnow,_CityNight;
   #include "RainRings.hlsl"
   TEXTURE2D(_SeaMirror);SAMPLER(sampler_SeaMirror);TEXTURE2D(_CityShade);SAMPLER(sampler_CityShade);float4 _CityShadeArea;float4 _GroundMirror; // x strength, y height of the wet ground it was drawn for
   struct Attributes { float4 positionOS:POSITION; float3 normalOS:NORMAL; float4 color:COLOR; float2 uv:TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID };
   struct Varyings { float4 positionCS:SV_POSITION; float3 positionWS:TEXCOORD0; half3 normalWS:TEXCOORD1; half4 color:COLOR; float2 uv:TEXCOORD2; half fog:TEXCOORD3; float3 local:TEXCOORD4; half3 localNormal:TEXCOORD5; };
   Varyings vert(Attributes v){Varyings o;UNITY_SETUP_INSTANCE_ID(v);o.positionWS=TransformObjectToWorld(v.positionOS.xyz);o.positionCS=TransformWorldToHClip(o.positionWS);o.normalWS=TransformObjectToWorldNormal(v.normalOS);o.color=v.color;o.localNormal=v.normalOS;
    // Measured in metres whatever size the model was saved at.
    o.local=v.positionOS.xyz*float3(length(GetObjectToWorldMatrix()._m00_m10_m20),length(GetObjectToWorldMatrix()._m01_m11_m21),length(GetObjectToWorldMatrix()._m02_m12_m22));o.uv=TRANSFORM_TEX(v.uv,_BaseMap);o.fog=ComputeFogFactor(o.positionCS.z);
#ifdef INSTANCING_ON
    if(_Foliage>.5){
    // Forest: neighbours of one species differ a little in tone.
    float3 root=TransformObjectToWorld(float3(0,0,0));float tone=frac(sin(dot(floor(root.xz*2),float2(12.7,78.2)))*437.5);
    o.color.rgb*=lerp(half3(.72,.82,.74),half3(1.04,1.02,.92),tone);}
#endif
    return o;}
   half4 frag(Varyings i):SV_Target {
    if(_Away>0)clip(1-_Away-frac(52.9829189*frac(dot(floor(i.positionCS.xy),float2(.06711056,.00583715)))));
    OpenMallHall(i.positionWS);
    // The open land is a few huge faces: fog mixed between their far corners lay over the grass at your feet.
    i.fog=ComputeFogFactorZ0ToFar(max(-TransformWorldToView(i.positionWS).z-_ProjectionParams.y,0));
    half3 n=normalize(i.normalWS),view=GetWorldSpaceNormalizeViewDir(i.positionWS);
    half3 base=i.color.rgb*_BaseColor.rgb;
    float2 across=fwidth(i.positionWS.xz);float footprint=max(across.x,across.y);
    float3 grain=fwidth(i.positionWS);float pixel=max(grain.x,max(grain.y,grain.z));
    // Everything on the surface below is read at the point the eye really lands on, and "lit" is the shade its own bumps throw.
    float3 at=i.positionWS;float2 uv=i.uv,ux=ddx(i.uv),uy=ddy(i.uv);half cover=1;
    if(_Foliage>1.5&&uv.x>.0005){half4 spray=SAMPLE_TEXTURE2D_GRAD(_BaseMap,sampler_BaseMap,uv,ux,uy);cover=saturate((spray.a-.5)/max(fwidth(spray.a),.002)+.5);clip(cover-.02);base*=spray.r*1.42;}
    float3 alongX=ddx(i.positionWS),alongY=ddy(i.positionWS);
    if(_Foliage>1.5&&uv.x<-.5){
     // Bark (tools/build-bark.py, in the slot vehicles use for their finish): cracked plates, or white birch with dark dashes.
     half3 bark=SAMPLE_TEXTURE2D_GRAD(_VehicleFinish,sampler_VehicleFinish,uv,ux,uy).rgb;half close=1-smoothstep(.005,.025,pixel);bool birch=uv.y<0;
     float turned=ux.x*uy.y-ux.y*uy.x;
     if(close>0&&!birch&&abs(turned)>1e-12){
      const float step_=.0035;half2 rise=half2(SAMPLE_TEXTURE2D_GRAD(_VehicleFinish,sampler_VehicleFinish,uv+float2(step_,0),ux,uy).r,SAMPLE_TEXTURE2D_GRAD(_VehicleFinish,sampler_VehicleFinish,uv+float2(0,step_),ux,uy).r)-bark.r;
      float3 round_=normalize((alongX*uy.y-alongY*ux.y)*sign(turned)),up_=normalize((alongY*ux.x-alongX*uy.x)*sign(turned));n=normalize(n-(round_*rise.x+up_*rise.y)*2.6*close);
     }
     if(birch)base=lerp(base*(.84+.30*bark.b),half3(.060,.052,.047),bark.g*.88);
     else{base*=(.62+1.02*bark.r)*(.74+.52*bark.b);base=lerp(base,dot(base,half3(.34,.33,.33))*half3(1.16,1.05,.92),bark.r*.30);
      half moss=(1-smoothstep(.2,1.5,i.positionWS.y))*smoothstep(.45,.72,bark.b)*.55;base=lerp(base,half3(.075,.10,.030)*(.5+bark.r),moss);}
    }
    half lit=1,hollow=0;float3 sunward=_MainLightPosition.xyz;
    if(_WallRelief>1.5&&abs(n.y)<.45){
     float left=DepthLeft(.05,pixel);
     if(left>.01){
      float3 px=ddx(i.positionWS),py=ddy(i.positionWS),a=cross(py,n),b=cross(n,px);float area=dot(px,a);
      if(abs(area)>1e-9){
       float3 gu=(a*ux.x+b*uy.x)/area,gv=(a*ux.y+b*uy.y)/area;float facing=max(abs(dot(view,n)),.22),sunFacing=max(dot(sunward,n),.2);
       Sunken s=Sink(DEPTH_BRICK,uv,-float2(dot(view,gu),dot(view,gv))*.05*left/facing,float2(dot(sunward,gu),dot(sunward,gv))*.05*left/sunFacing,log2(max(1,max(length(ux),length(uy))*1024)));
       uv=s.at;lit=lerp(1,s.lit,left);hollow=s.depth*left*.8;
      }
     }
    }
    base*=lerp(1,SAMPLE_TEXTURE2D_GRAD(_BaseMap,sampler_BaseMap,uv,ux,uy).rgb*1.5,_TextureMix);
    bool green=i.color.g>i.color.r+.015 && i.color.g>i.color.b+.035;
    bool lawn=_GrassSurface>1.5||(_GrassSurface>.5&&green&&i.positionWS.y<.45);
    bool asphalt=_RoadSurface>1.5||(_RoadSurface>.5&&i.color.b>i.color.r&&i.color.r<.22);
    bool wild=_WildGround>.5,flat_=n.y>.65,boulder=_WildGround>1.5;
    GroundLayers ground=(GroundLayers)0;
    bool sand=flat_&&!lawn&&!asphalt&&!wild&&_Sand>.5;
    if((flat_&&(lawn||asphalt||_PavingJoints>.5))||(wild&&!boulder&&n.y>.35))ground=LayeredGround(i.positionWS.xz,footprint);
    if(flat_&&!boulder&&(lawn||sand||_PavingJoints>.5||wild)&&_CitySnow<.9){
     float metres=lawn?.05:sand?.07:wild?.34:.055,left=DepthLeft(metres,footprint*(wild?2:1))*(1-_CitySnow);
     float2x2 turn=float2x2(1,0,0,1);float size=1,strength=1;float2 shift=0;
     if(lawn){
      // Follows whichever of the two turf pictures shows most here, and flattens where they cross.
      float mix_=smoothstep(-.28,.28,ground.patchMix);strength=abs(mix_*2-1);
      if(mix_<.5)size=18;else{size=11.7;turn=float2x2(.799,-.602,.602,.799);shift=.37;}
     }
     if(wild){size=6.5;turn=float2x2(.883,.469,-.469,.883);strength=smoothstep(-.25,.35,ground.patchMix)*smoothstep(.66,.8,n.y)*smoothstep(.5,2,at.y);}
     // Every wave wipes the sand smooth again.
     if(sand)strength=smoothstep(3.6,7,SeaShore(at.x)-at.z);
     left*=strength;
     if(left>.02){
      float2 p=mul(turn,at.xz)/size+shift;float lod=log2(max(1,footprint*1024/size)),reach=metres*left/size;
      float2 slide=-mul(turn,view.xz)*reach/max(view.y,.2),sunSlide=mul(turn,sunward.xz)*reach/max(sunward.y,.2);Sunken s;
      // One call for each surface: choosing the kind inside the loop gave paths the stones of the hills.
      if(lawn)s=Sink(DEPTH_TURF,p,slide,sunSlide,lod);else if(sand)s=Sink(DEPTH_SAND,p,slide,sunSlide,lod);else if(wild)s=Sink(DEPTH_STONES,p,slide,sunSlide,lod);else s=Sink(DEPTH_PAVING,p,slide,sunSlide,lod);
      at.xz=mul(s.at-shift,turn)*size;lit=lerp(1,s.lit,left);hollow=s.depth*left*(wild?0:lawn?.18:.5);
      if(wild||sand){
       float e=max(.012,footprint)/size,h,hx,hy;if(sand){h=Hollow(DEPTH_SAND,s.at,lod);hx=Hollow(DEPTH_SAND,s.at+float2(e,0),lod);hy=Hollow(DEPTH_SAND,s.at+float2(0,e),lod);}else{h=Hollow(DEPTH_STONES,s.at,lod);hx=Hollow(DEPTH_STONES,s.at+float2(e,0),lod);hy=Hollow(DEPTH_STONES,s.at+float2(0,e),lod);}
       float2 slope=float2(hx-h,hy-h)*metres/(e*size);
       slope=clamp(mul(slope,turn),-1.4,1.4)*left;n=normalize(n+half3(slope.x,0,slope.y)*(wild?.8:.6));
       if(wild){float top=smoothstep(.1,.24,1-h)*left;base=lerp(base,half3(.33,.32,.29)*(.75+GrassNoise(at.xz*9)*.5),top*.9);hollow=(1-top)*left*.12;}
      }
     }
    }
    half2 roadTilt=0;half roadHole=0;
    if(asphalt&&flat_&&_CitySnow<.9&&footprint<.13){
     // Some streets are older than others; the worn ones crack, and their edges crumble.
     float worn=smoothstep(.56,.84,GrassNoise(i.positionWS.xz/23+3))*.8*(1-_CitySnow),size=7.3,left=DepthLeft(.05,footprint)*worn;
     float2x2 turn=float2x2(.927,.375,-.375,.927);float2 p=mul(turn,i.positionWS.xz)/size;float lod=log2(max(1,footprint*1024/size));
     if(left>.02){
      float reach=.022*left/size;Sunken s=Sink(DEPTH_ROAD,p,-mul(turn,view.xz)*reach/max(view.y,.2),mul(turn,sunward.xz)*reach/max(sunward.y,.2),lod);p=s.at;lit=lerp(1,s.lit,left);
      float e=max(.012,footprint)/size,h=Hollow(DEPTH_ROAD,p,lod);roadTilt=clamp(mul(float2(Hollow(DEPTH_ROAD,p+float2(e,0),lod)-h,Hollow(DEPTH_ROAD,p+float2(0,e),lod)-h)*.022/(e*size),turn),-.6,.6)*left;
     }
     roadHole=Hollow(DEPTH_ROAD,p,lod)*worn*(1-smoothstep(.05,.13,footprint));
    }
    if(lawn&&flat_)base=GrassSurface(at,n,ground,footprint);
    if(wild&&!boulder&&n.y>.35){
     // Forest floor and hillsides keep their own colours under the same three layers.
     float amount=smoothstep(.35,.7,n.y),growth=smoothstep(.04,.12,max(base.r,base.g)-min(base.r,min(base.g,base.b)));
     base*=lerp(half3(1,1,1),lerp(half3(1,1,1)*(1+ground.light*.6),GrassTint(ground)*(1+ground.light*.6),growth),amount);
     // The land rises from the fields: their turf carries on up the first slope and thins out unevenly.
     half field=(1-smoothstep(.4,2.2,i.positionWS.y+ground.patchMix*1.6*smoothstep(.1,1.4,i.positionWS.y)))*amount;half3 turfNormal=n;
     n=normalize(n+half3(ground.bump.x,0,ground.bump.y)*.8*amount);
     if(field>.01){half3 turf=GrassSurface(at,turfNormal,ground,footprint);base=lerp(base,turf,field);n=normalize(lerp(n,turfNormal,field));}
    }
    if(asphalt&&flat_){
     float2 first=i.positionWS.xz/5,second=mul(float2x2(.799,-.602,.602,.799),i.positionWS.xz)/3.4+.37;
     float blend=smoothstep(-.28,.28,ground.patchMix);
     half3 detail=UnpackNormal(SAMPLE_TEXTURE2D(_RoadNormal,sampler_RoadNormal,first));
     n=normalize(half3(detail.x*.2+ground.bump.x*.45+roadTilt.x,1,detail.y*.2+ground.bump.y*.45+roadTilt.y));
     half3 surface=GroundPhoto(TEXTURE2D_ARGS(_RoadMap,sampler_RoadMap),first,second,blend,footprint);
     float grit=lerp(1,.83+GrassNoise(i.positionWS.xz*58)*.34,1-smoothstep(.008,.08,footprint));
     base=lerp(half3(.24,.235,.225),surface*half3(.98,.97,.93),.68)*grit*(1+ground.light*.75)*lerp(half3(.97,.99,1.03),half3(1.05,1.0,.94),saturate(ground.hue*.5+.5));
    }
    if(asphalt&&n.y>.65){
     base*=RoadStains(i.positionWS.xz,footprint);
     // Resurfaced patches and faint seams stop long streets reading as one flat strip.
     float2 cell=floor(i.positionWS.xz/float2(3.1,7.3));float patchTone=frac(sin(dot(cell,float2(12.7,78.2)))*437.5);
     base*=lerp(1,.9,step(.8,patchTone))*1.22*(1-roadHole*.42);
    }
    half relief=0,soak=0;
    if(_WallRelief>.5&&abs(n.y)<.45){
     // Dark frames and railings stay clean; the pale and brick faces are the ones that break.
     half open_=1,wear=smoothstep(.02,.12,dot(base,half3(.3,.5,.2)));
     // Set for the usual camera height and eased off up close; some streets are better kept than others.
     wear*=lerp(.55,1,smoothstep(.008,.04,pixel))*lerp(.45,1.1,smoothstep(.25,.75,GrassNoise(i.positionWS.xz/31)));
     bool brick=_WallRelief>1.5;half3 ownNormal=normalize(i.localNormal);
     // Turned with the building, worked out from the two normals: no per-object data is needed here.
     half2 own=normalize(i.localNormal.xz+1e-4),out_=normalize(n.xz+1e-4);half c=dot(own,out_),s=own.x*out_.y-own.y*out_.x;
     float3 wall=i.local;float left=brick?0:DepthLeft(.055,pixel)*saturate(wear);
     if(left>.02){
      float3 eye=float3(c*view.x+s*view.z,view.y,c*view.z-s*view.x),sun=float3(c*sunward.x+s*sunward.z,sunward.y,c*sunward.z-s*sunward.x);
      bool side=abs(ownNormal.x)>abs(ownNormal.z);float reach=.055*left/6.4;float2 plane=(side?wall.zy+float2(2.3,.9):wall.xy)/6.4;
      Sunken cut=Sink(DEPTH_WALL,plane,-(side?eye.zy:eye.xy)*reach/max(abs(dot(view,n)),.22),(side?sun.zy:sun.xy)*reach/max(dot(sunward,n),.2),log2(max(1,pixel*160)));
      float2 moved=(cut.at-plane)*6.4;wall+=side?float3(0,moved.y,moved.x):float3(moved,0);lit=lerp(1,cut.lit,left);hollow=cut.depth*left*.25;
     }
     half3 cracks=WallRelief(wall,i.local,ownNormal,open_);
     half3 tilt=half3(c*cracks.x-s*cracks.z,cracks.y,s*cracks.x+c*cracks.z)*(brick?.55:1.15)*wear;
     if(brick)tilt+=BrickRelief(i.positionWS,n,i.uv,uv)*.8;
     n=normalize(n+tilt);base*=lerp(1,open_,(brick?.35:.6)*wear);relief=1;
    }
    if(boulder){
     // Loose stones: breaks, pits and grain at the size of a stone, pale lichen on top, and dark, weedy and wet where the sea reaches.
     half open_,fine;float3 stone=i.positionWS;float left=DepthLeft(.2,pixel*1.4);
     if(left>.02){
      half3 w=abs(n);bool floor_=w.y>w.x&&w.y>w.z,side=!floor_&&w.x>w.z;float reach=.2*left/4.6;
      float2 plane=(side?stone.zy:floor_?stone.xz:stone.xy)/4.6,eye=side?view.zy:floor_?view.xz:view.xy,sun=side?sunward.zy:floor_?sunward.xz:sunward.xy;
      Sunken cut=Sink(DEPTH_ROCK,plane,-eye*reach/max(abs(dot(view,n)),.3),sun*reach/max(dot(sunward,n),.25),log2(max(1,pixel*1024/4.6)));
      float2 moved=(cut.at-plane)*4.6;stone+=side?float3(0,moved.y,moved.x):floor_?float3(moved.x,0,moved.y):float3(moved,0);lit=lerp(1,cut.lit,left);hollow=cut.depth*left*.45;
     }
     half3 breaks=RockRelief(stone,i.positionWS,n,4.6,open_),pits=RockRelief(stone*1.7+3,i.positionWS*1.7,n,2.3,fine);float near_=1-smoothstep(.02,.09,pixel);
     float3 q=i.positionWS;float cloud=GrassNoise(q.xz*1.3+q.y*2.1),speck=GrassNoise(q.xz*31+q.y*23)*.6+GrassNoise(q.zy*47+q.x*19)*.4,id=GrassNoise(floor(q.xz*.45)*7.1);
     base*=lerp(half3(.86,.92,.98),half3(1.22,1.12,.96),id)*lerp(.78,1.22,cloud)*lerp(1,.62+speck*.76,near_)*lerp(1,open_,.85)*lerp(1,fine,.6*near_);
     half lichen=smoothstep(.58,.72,GrassNoise(q.xz*3.7+q.y*5)*.7+speck*.3)*smoothstep(.2,.7,n.y)*smoothstep(.5,1.1,q.y);base=lerp(base,half3(.42,.41,.28),lichen*.55);
     n=normalize(n+breaks*1.1+pits*.6*near_);
     float tide=q.y+(cloud-.5)*.35;half soaked=q.z>250?1-smoothstep(.28,.62,tide):0,weed=soaked*smoothstep(.35,.6,cloud)*(1-smoothstep(.0,.3,tide));base*=1-.52*soaked;base=lerp(base,half3(.045,.065,.022),weed*.75);soak=soaked;
    }
    if(wild&&!boulder){
     // Bare rock: large plates that show from across the city, smaller breaks close by.
     half most=max(i.color.r,max(i.color.g,i.color.b)),least=min(i.color.r,min(i.color.g,i.color.b));
     half bare=1-smoothstep(.36,.5,(most-least)/max(most,.001));
     bare*=1-.75*smoothstep(.62,.8,i.color.g);
     if(bare>.01){
      float left=DepthLeft(1.3,pixel*1.5)*bare;float3 rock=i.positionWS;
      if(left>.02){
       // Seen along whichever way the face mostly points.
       half3 w=abs(n);bool floor_=w.y>w.x&&w.y>w.z,side=!floor_&&w.x>w.z;float reach=1.3*left/13;
       float2 plane=(side?rock.zy:floor_?rock.xz:rock.xy)/13,eye=side?view.zy:floor_?view.xz:view.xy,sun=side?sunward.zy:floor_?sunward.xz:sunward.xy;
       Sunken cut=Sink(DEPTH_ROCK,plane,-eye*reach/max(abs(dot(view,n)),.3),sun*reach/max(dot(sunward,n),.25),log2(max(1,pixel*1024/13)));
       float2 moved=(cut.at-plane)*13;rock+=side?float3(0,moved.y,moved.x):floor_?float3(moved.x,0,moved.y):float3(moved,0);lit=lerp(1,cut.lit,left);hollow=cut.depth*left*.5;
      }
      half far_,near_;half3 plates=RockRelief(i.positionWS,i.positionWS,n,52,far_),breaks=RockRelief(rock,i.positionWS,n,13,near_);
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
    half damp=0;
    if(sand){
     // The last wave leaves the sand dark and shining; higher up it dries pale, with a line of shells and weed.
     float inland=SeaShore(at.x)-at.z,rough=GrassNoise(at.xz*.9)*.7+GrassNoise(at.xz*.35)*.9;float4 wash=Swash(at.x,_Time.y);damp=max(1-smoothstep(wash.y-.1,wash.y+.5,inland-rough*.35),.72*(1-smoothstep(3.4,5.6,inland-rough)));
     float line_=abs(inland-6.2-GrassNoise(at.xz*.22)*2.6);float weed=smoothstep(.55,.1,line_)*smoothstep(.52,.72,GrassNoise(at.xz*5.3))*(1-smoothstep(.03,.12,footprint));
     base*=lerp(.92,1.10,GrassNoise(at.xz*.16))*(1+(GrassNoise(at.xz*38)-.5)*.22*(1-smoothstep(.01,.05,footprint)));base=lerp(base,half3(.10,.085,.05),weed*.7);
     base*=lerp(1,.44,damp);n=normalize(lerp(n,half3(0,1,0),damp*.8));
    }
    if(_PavingJoints>.5&&n.y>.65){
     float2 slab=at.xz/1.25,edge=abs(frac(slab)-.5),wide=across/1.25;
     float joint=max(smoothstep(.47-wide.x,.5,edge.x),smoothstep(.47-wide.y,.5,edge.y));
     float tone=frac(sin(dot(floor(slab),float2(41.3,17.9)))*271.3),fade=1-smoothstep(.12,.5,max(wide.x,wide.y));
     base*=lerp(1,(.95+tone*.11)*(1-joint*.34),fade);
     base*=(1+ground.light*.45)*lerp(half3(.98,.99,1.02),half3(1.03,1.0,.95),saturate(ground.hue*.5+.5));
     n=normalize(n+half3(ground.bump.x,0,ground.bump.y)*.25);
    }
    if(_RoadMarkings>.5)base*=lerp(.76,1, smoothstep(.12,.55,GrassNoise(i.positionWS.xz*11)));
    half snow=_CitySnow*smoothstep(.64,.95,n.y);half2 mark=0;
    if(flat_&&i.positionWS.y<1.1&&(sand||lawn||_CitySnow>.05)){
     mark=Trail(i.positionWS.xz)*(1-damp);
     if(sand||_CitySnow>.05){
      // Feet and tyres press the sand or snow down; the rim of each mark catches the light.
      float2 e=float2(.05,0);float2 rim=float2(Trail(i.positionWS.xz+e.xy).r-Trail(i.positionWS.xz-e.xy).r,Trail(i.positionWS.xz+e.yx).r-Trail(i.positionWS.xz-e.yx).r);
      n=normalize(n+half3(rim.x,0,rim.y)*.9*(sand?1:_CitySnow));
      if(sand)base*=1-mark.r*.34;
     }else base*=1+mark.g*half3(.62,.52,.22);
    }
    base*=1-hollow;
    base=lerp(base,half3(.76,.82,.86)*lerp(half3(1,1,1),half3(.60,.66,.76),mark.r),snow*(1-mark.r*.35));
    half wet=0,puddle=0;
    if(_CityRain>.02&&flat_&&_Vehicle<.5&&_Foliage<.5&&!lawn&&!sand&&!wild&&i.positionWS.y<1.2){
     // Wet streets: darker, with water standing in the hollows.
     wet=saturate(_CityRain*1.6);float2 xz=i.positionWS.xz;puddle=smoothstep(.5,.66,GrassNoise(xz*.21)*.6+GrassNoise(xz*.83+7)*.4)*wet*(asphalt?1:.55);
     base*=lerp(1,.58,wet);float2 rings=RainRings(xz)*(1-smoothstep(.004,.02,footprint));n=normalize(lerp(n,half3(rings.x*.55,1,rings.y*.55),saturate(puddle+wet*.14)));
    }
    half3 flatSide=normalize(i.normalWS);if(_Foliage>.5||dot(flatSide,view)<0)flatSide=0; // leaves let light through from behind
    Light light=CityMainLight(i.positionWS,flatSide);light.shadowAttenuation*=lit;
    half diffuse=saturate(dot(n,light.direction));half3 ambient=max(SampleSH(n),half3(.22,.23,.23)*(1-_CityNight*.72));
    if(_CityShadeArea.w>0){
     // Baked light of the open sky (Editor/CityBake.cs): soft wide shade between houses, at the foot of walls and in alleys.
     float2 spot=(i.positionWS.xz+n.xz*.8-_CityShadeArea.xy)/_CityShadeArea.z;float up=i.positionWS.y+max(0,n.y)*.5;
     if(all(spot>0)&&all(spot<1)){half4 sky=SAMPLE_TEXTURE2D_LOD(_CityShade,sampler_CityShade,spot,0);
      half open=lerp(lerp(lerp(lerp(sky.r,sky.g,saturate((up-1)/4)),sky.b,saturate((up-5)/7)),sky.a,saturate((up-12)/16)),1,saturate((up-28)/14));
      ambient*=lerp(1,.30+.70*open*open,_CityShadeArea.w);}
    }
    if(_Vehicle>.5){
     ReadVehicle();bool turned=dot(n,view)<0;if(turned)n=-n;half3 seen;
     if(_Vehicle>3.5&&_Vehicle<9.5){seen=VehicleGlass(_Vehicle,i.local,TransformWorldToObjectDir(-view),n,view,light,ambient,_CityNight,frac(floor(i.local.z/1.45)*.377+.2));}
     else{Finish f=VehicleSurface(_Vehicle,i.local,normalize(i.localNormal),i.color,i.uv,i.positionWS,n,base,view);seen=_Vehicle>9.5&&_Vehicle<10.5?VehicleLamp(f,n,i.color.rgb,view,light,ambient,_CityNight):VehicleLight(f,n,view,light,ambient,_CityNight);}
     return half4(CityFog(seen,i.fog,i.positionWS),1);
    }
    if(_Window>.5&&abs(n.y)<.5){
     half3 toward=dot(n,view)<0?-n:n;bool lamp=_Window>1.5;
     // Lamps, signs and lettering share the lit surface: only panes carry a size.
     if(!lamp||(i.uv.x>20&&i.uv.y>20))return half4(CityFog(BuildingGlass(i.positionWS,i.uv,toward,view,lamp?half3(1,1,1):base,lamp?1:0,light,ambient,_CityNight),i.fog,i.positionWS),1);
    }
    half smoothVal=soak>.01?lerp(.05,.75,soak):wild||lawn?.02:asphalt?min(_Smoothness,.12):_Smoothness;
    half spec=pow(saturate(dot(n,normalize(light.direction+view))),lerp(12,180,smoothVal))*smoothVal*(1-relief*.7);
    half3 reflection=lerp(half3(.14,.22,.26),half3(.58,.68,.75),saturate(reflect(-view,n).y*.5+.5));
    if(_Metallic>.05)reflection=CitySky(reflect(-view,dot(n,view)<0?-n:n),1-_Smoothness,reflection);
    half3 color=base*(ambient+light.color*diffuse*light.shadowAttenuation)+light.color*spec*light.shadowAttenuation*.45+reflection*_Metallic*.28;
    if(_Foliage>.5&&i.color.g>i.color.r*1.05){
     // Light filtering down through the crown keeps shaded leaves from going black.
     color+=base*half3(.95,1.05,.45)*(ambient*.55+light.color*.10);
     // Thin leaves let the sun through: they light up warm when it stands behind them.
     half through=pow(saturate(dot(view,-light.direction)*.5+.5),3)*(.35+.65*saturate(-dot(n,light.direction)));
     color+=base*half3(1.25,1.15,.35)*light.color*light.shadowAttenuation*through*.55;
    }
    if(damp>.02){half f=.03+.97*pow(1-saturate(dot(n,view)),5);color=lerp(color,min(CitySky(reflect(-view,n),.22,reflection),color*1.8+.02),saturate(f*1.3+.10)*damp);}
    if(wet>0){
     half clear_=.05+.95*pow(1-saturate(dot(n,view)),4);half3 seen=CitySky(reflect(-view,n),.3*(1-puddle),reflection);
     if(_GroundMirror.x>0&&abs(i.positionWS.y-_GroundMirror.y)<.2){half4 m=SAMPLE_TEXTURE2D_LOD(_SeaMirror,sampler_SeaMirror,saturate(i.positionCS.xy*(_ScreenParams.zw-1)+n.xz*float2(.05,.08)),0);seen=lerp(seen,min(m.rgb/max(m.a,.01),4),m.a*_GroundMirror.x);}
     color=lerp(color,seen,saturate(clear_*(.4+puddle*.6)+puddle*.1)*wet);
    }
    color+=base*half3(1.12,.94,.72)*_Glow*(.10+_CityNight*2.5);return half4(CityFog(color,i.fog,i.positionWS),cover);
   }
   ENDHLSL
  }
  // Shadows with the gaps between the leaves in them.
  Pass {
   Name "ShadowCaster" Tags { "LightMode"="ShadowCaster" }
   ZWrite On ZTest LEqual ColorMask 0
   HLSLPROGRAM
   #pragma vertex vert
   #pragma fragment frag
   #pragma multi_compile_instancing
   #pragma instancing_options forcemaxcount:128 nolightprobe nolightmap
   #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
   #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Shadows.hlsl"
   TEXTURE2D(_BaseMap); SAMPLER(sampler_BaseMap); float3 _LightDirection;
   CBUFFER_START(UnityPerMaterial)
   float4 _BaseColor; float4 _BaseMap_ST; float _Smoothness,_Metallic,_Glow,_TextureMix,_GrassSurface,_RoadSurface,_RoadMarkings,_PavingJoints,_Foliage,_WildGround,_WallRelief,_Vehicle,_Window,_Sand,_Away,_LeafEdge;
   CBUFFER_END
   struct Attributes { float4 positionOS:POSITION; float3 normalOS:NORMAL; float2 uv:TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID };
   struct Varyings { float4 positionCS:SV_POSITION; float2 uv:TEXCOORD0; };
   Varyings vert(Attributes v){Varyings o;UNITY_SETUP_INSTANCE_ID(v);o.uv=v.uv;o.positionCS=ApplyShadowClamping(TransformWorldToHClip(ApplyShadowBias(TransformObjectToWorld(v.positionOS.xyz),TransformObjectToWorldNormal(v.normalOS),_LightDirection)));return o;}
   half4 frag(Varyings i):SV_Target {float2 ux=ddx(i.uv),uy=ddy(i.uv);if(_Foliage>1.5&&i.uv.x>.0005)clip(SAMPLE_TEXTURE2D_GRAD(_BaseMap,sampler_BaseMap,i.uv,ux,uy).a-.5);return 0;}
   ENDHLSL
  }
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
   float4 _BaseColor; float4 _BaseMap_ST; float _Smoothness,_Metallic,_Glow,_TextureMix,_GrassSurface,_RoadSurface,_RoadMarkings,_PavingJoints,_Foliage,_WildGround,_WallRelief,_Vehicle,_Window,_Sand,_Away,_LeafEdge;
   CBUFFER_END
   TEXTURE2D(_BaseMap); SAMPLER(sampler_BaseMap);
   struct Attributes { float4 positionOS:POSITION; float2 uv:TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID };
   struct Varyings { float4 positionCS:SV_POSITION; float3 positionWS:TEXCOORD0; float2 uv:TEXCOORD1; };
   Varyings vert(Attributes v){Varyings o;UNITY_SETUP_INSTANCE_ID(v);o.uv=v.uv;o.positionWS=TransformObjectToWorld(v.positionOS.xyz);o.positionCS=TransformWorldToHClip(o.positionWS);return o;}
   half4 frag(Varyings i):SV_Target {if(_Away>0)clip(1-_Away-frac(52.9829189*frac(dot(floor(i.positionCS.xy),float2(.06711056,.00583715))))); OpenMallHall(i.positionWS); float2 ux=ddx(i.uv),uy=ddy(i.uv);if(_Foliage>1.5&&i.uv.x>.0005)clip(SAMPLE_TEXTURE2D_GRAD(_BaseMap,sampler_BaseMap,i.uv,ux,uy).a-.5);return 0; }
   ENDHLSL
  }
 }
}
