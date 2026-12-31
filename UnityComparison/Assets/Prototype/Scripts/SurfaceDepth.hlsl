#ifndef BUSINESS_SURFACE_DEPTH
#define BUSINESS_SURFACE_DEPTH
// Real depth for surfaces near the camera: the line of sight is followed down into the surface until it
// meets it, so raised parts hide what lies behind them and throw shade. Needs NaturalGrass.hlsl.
TEXTURE2D(_SurfaceHeights); SAMPLER(sampler_SurfaceHeights);
float _CityDepth; // 0 in fast graphics
#define DEPTH_WALL 0
#define DEPTH_BRICK 1
#define DEPTH_ROCK 2
#define DEPTH_STONES 3
#define DEPTH_PAVING 4
#define DEPTH_TURF 5
#define DEPTH_SAND 6
#define DEPTH_ROAD 7
// 0 at the top of the surface, 1 at its deepest.
float Hollow(int kind,float2 p,float lod)
{
    if(kind==DEPTH_PAVING){
        float2 slab=p/1.25,edge=(.5-abs(frac(slab)-.5))*1.25;float tone=frac(sin(dot(floor(slab),float2(41.3,17.9)))*271.3);
        return lerp(1,tone*.3,smoothstep(.012,.045,min(edge.x,edge.y)));
    }
#ifdef GRASS_TEXTURED
    if(kind==DEPTH_TURF)return saturate(.5-(SAMPLE_TEXTURE2D_LOD(_GrassMap,sampler_GrassMap,p,lod).g-.37)*5);
#endif
    // Cracks and broken patches of the wall map, with the grit of the tar between them.
    if(kind==DEPTH_ROAD)return saturate(1.15*(1-SAMPLE_TEXTURE2D_LOD(_SurfaceHeights,sampler_SurfaceHeights,p,lod).r)-.06);
    if(kind==DEPTH_SAND)return .5-.5*sin(p.y*7.5+GrassNoise(p*.55)*7+p.x*.9)*(.35+.65*GrassNoise(p*.23+9));
    float4 h=SAMPLE_TEXTURE2D_LOD(_SurfaceHeights,sampler_SurfaceHeights,p,lod);
    return 1-(kind==DEPTH_WALL?h.r:kind==DEPTH_BRICK?h.b:kind==DEPTH_ROCK?h.g:h.a);
}
// Depth fades out before it is too small to see, so distance costs nothing.
float DepthLeft(float metres,float footprint){return _CityDepth*(1-smoothstep(metres*.3,metres*.8,footprint));}
struct Sunken { float2 at;float depth,lit; };
// slide: how far the view moves across the surface on its way to the bottom. sun: the same for sunlight on its way up.
Sunken Sink(int kind,float2 p,float2 slide,float2 sun,float lod)
{
    const int steps=12;Sunken s;float before=0,last=0,t=0,h=0;bool met=false;
    for(int n=0;n<=steps;n++){
        t=n/(float)steps;h=Hollow(kind,p+slide*t,lod);
        if(h<=t){met=true;break;}
        before=h-t;last=t;
    }
    if(met&&t>0)t=lerp(last,t,before/max(before+t-h,1e-4));
    s.at=p+slide*t;s.depth=t;float shade=0;
    for(int k=1;k<=4;k++){float up=k/4.0*.9;shade=max(shade,(t*(1-up)-Hollow(kind,s.at+sun*t*up,lod))*(1.15-up));}
    s.lit=1-saturate(shade*3.5);return s;
}
// ---- Marks left behind ------------------------------------------------------
// Red: feet and tyres. Green: grass pressed down. Drawn by BusinessTrails.cs around the place being looked at.
TEXTURE2D(_CityTrail); SAMPLER(sampler_CityTrail); float4 _CityTrailArea; // corner, 1/size, on
half2 Trail(float2 world)
{
    if(_CityTrailArea.w<.5)return 0;
    float2 at=(world-_CityTrailArea.xy)*_CityTrailArea.z;float2 rim=min(at,1-at);
    return SAMPLE_TEXTURE2D_LOD(_CityTrail,sampler_CityTrail,at,0).rg*smoothstep(0,.04,min(rim.x,rim.y));
}
#endif
