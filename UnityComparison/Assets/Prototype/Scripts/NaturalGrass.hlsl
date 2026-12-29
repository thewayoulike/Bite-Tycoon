#ifndef BUSINESS_NATURAL_GRASS
#define BUSINESS_NATURAL_GRASS
float2 GrassHash(float2 p)
{
    float3 q=frac(float3(p.x,p.y,p.x)*float3(.1031,.1030,.0973));
    q+=dot(q,q.yzx+33.33);
    return frac((q.xx+q.yz)*q.zy);
}
float GrassNoise(float2 p)
{
    float2 cell=floor(p),f=frac(p);f=f*f*(3-2*f);
    return lerp(lerp(GrassHash(cell).x,GrassHash(cell+float2(1,0)).x,f.x),
        lerp(GrassHash(cell+float2(0,1)).x,GrassHash(cell+1).x,f.x),f.y);
}
// ---- Layered ground noise --------------------------------------------------
// Fractal noise (fBm) read at three sizes: fields about 70 m across, patches of
// about 11 m and clumps of about 1 m. Each size changes brightness, colour and the
// small bumps. Every octave is turned, so no two layers ever line up into a grid.
float _CityGrassDetail;
// Two independent values, with the slope of the first (smooth, so bumps show no cells).
void GroundOctave(float2 p,out float2 value,out float2 slope)
{
    float2 cell=floor(p),f=p-cell;
    float2 u=f*f*f*(f*(f*6-15)+10),du=30*f*f*(f*(f-2)+1);
    float2 a=GrassHash(cell),b=GrassHash(cell+float2(1,0)),c=GrassHash(cell+float2(0,1)),d=GrassHash(cell+1);
    float2 twist=a-b-c+d;
    value=a+(b-a)*u.x+(c-a)*u.y+twist*u.x*u.y;
    slope=du*float2((b-a).x+twist.x*u.y,(c-a).x+twist.x*u.x);
}
// xy: brightness and colour, about -1 to 1. zw: slope of the brightness layer.
float4 GroundFbm(float2 p,int octaves)
{
    float2 value,slope,sum=0,tilt=0;float strength=1;float2x2 turn=float2x2(1,0,0,1);
    for(int n=0;n<octaves;n++)
    {
        GroundOctave(mul(turn,p)+n*19.7,value,slope);
        sum+=strength*(value*2-1);tilt+=strength*mul(slope,turn);
        strength*=.5;turn=mul(float2x2(1.624,-1.218,1.218,1.624),turn);
    }
    return float4(clamp(sum*1.15,-1,1),tilt);
}
struct GroundLayers { float light,hue;float2 bump;float patchMix; };
GroundLayers LayeredGround(float2 world,float footprint)
{
    GroundLayers g;
    float4 broad=GroundFbm(mul(float2x2(.921,-.391,.391,.921),world)/71+41.3,3);
    float4 patches=GroundFbm(mul(float2x2(.545,.839,-.839,.545),world)/11.3+7.9,3);
    // Details smaller than a pixel fade out instead of shimmering.
    float near_=1-smoothstep(.12,.55,footprint),middle=1-smoothstep(1.5,6,footprint);
    float4 clumps=0;
    if(near_>0&&_CityGrassDetail>.5)clumps=GroundFbm(mul(float2x2(.788,-.616,.616,.788),world)/1.07+93.1,3)*near_;
    patches*=middle;
    g.light=broad.x*.15+patches.x*.13+clumps.x*.12;
    g.hue=broad.y*.50+patches.y*.42+clumps.y*.25;
    g.bump=-(mul(broad.zw,float2x2(.921,-.391,.391,.921))*.035+mul(patches.zw,float2x2(.545,.839,-.839,.545))*.045+mul(clumps.zw,float2x2(.788,-.616,.616,.788))*.075);
    g.patchMix=patches.y;
    return g;
}
// Lush and cool one way, dry and warm the other.
half3 GrassTint(GroundLayers g)
{
    return (1+g.light)*(g.hue>0?lerp(half3(1,1,1),half3(1.34,1.06,.90),saturate(g.hue)):lerp(half3(1,1,1),half3(.74,.93,.86),saturate(-g.hue)));
}
half3 GrassColour(float2 world)
{
    // World-space scales avoid a separate repeated tile on every square plot.
    float broad=GrassNoise(world*.072),patch=GrassNoise(world*.63);
    half3 c=lerp(half3(.083,.141,.035),half3(.168,.238,.074),broad*.65+patch*.35);
    float dry=smoothstep(.65,.88,GrassNoise(world*.19+31));
    return lerp(c,half3(.22,.208,.092),dry*.27);
}
// A photographed surface without its repeat: the same picture laid twice at unrelated sizes
// and angles, mixed by the noise. Its own large blotches fade with distance, because those
// are what the eye picks out as tiles; the noise layers take over there.
half3 GroundPhoto(TEXTURE2D_PARAM(map,state),float2 first,float2 second,float mix_,float footprint)
{
    half3 mean=SAMPLE_TEXTURE2D_LOD(map,state,first,12).rgb;
    half3 photo=lerp(SAMPLE_TEXTURE2D(map,state,first).rgb,SAMPLE_TEXTURE2D(map,state,second).rgb,mix_);
    return lerp(photo,mean,smoothstep(.02,.30,footprint)*.85);
}
// Oil drips and skid marks laid flat on the road. Fixed places, so they never pile up.
half RoadStains(float2 world,float footprint)
{
    float clear_=1-smoothstep(.12,.5,footprint);if(clear_<=0)return 1;
    float2 cell=floor(world/9),q=world-(cell+.5)*9,pick=GrassHash(cell+17.3),more=GrassHash(cell+71.9);
    float2 d=q-(more-.5)*5;float size=lerp(.25,.75,pick.y),edge=length(d*float2(1,1.25))+(GrassNoise(world*3.1)-.5)*.45;
    half dark=step(pick.x,.6)*(1-smoothstep(size*.45,size,edge))*.42;
    // Avenues sit every 25 m; the marks run along whichever one this is.
    float2 off=abs(frac((world-12.5)/25+.5)-.5)*25;float2 p=off.x<off.y?world.yx:world;
    float2 long_=floor(p/float2(23,7)),r=GrassHash(long_+5.7),s=p-(long_+.5)*float2(23,7);
    float reach=lerp(2,5,r.y),run=1-smoothstep(reach*.55,reach,abs(s.x-(r.y-.5)*8)),bend=s.y-(r.x*4-.8)+s.x*s.x*.006*(r.y-.5);
    half tyre=1-smoothstep(.06,.13,abs(abs(bend)-.76));
    dark=max(dark,step(r.x,.38)*tyre*run*(.4+.3*GrassNoise(world*float2(2.3,2.3))));
    return 1-dark*clear_;
}
#ifdef GRASS_TEXTURED
half3 GrassSurface(float3 position,inout half3 normal,GroundLayers ground,float footprint)
{
    float2 world=position.xz;
    float2 first=world/18,second=mul(float2x2(.799,-.602,.602,.799),world)/11.7+.37;
    float blend=smoothstep(-.28,.28,ground.patchMix);
    half3 turf=GroundPhoto(TEXTURE2D_ARGS(_GrassMap,sampler_GrassMap),first,second,blend,footprint);
    half2 bump=UnpackNormal(SAMPLE_TEXTURE2D(_GrassNormal,sampler_GrassNormal,first)).xy;
    half2 other=UnpackNormal(SAMPLE_TEXTURE2D(_GrassNormal,sampler_GrassNormal,second)).xy;
    bump=lerp(bump,mul(other,(half2x2)float2x2(.799,-.602,.602,.799)),blend);
    normal=normalize(normal+half3(bump.x*.3+ground.bump.x,0,bump.y*.3+ground.bump.y));
    return turf*half3(.64,1.12,.68)*GrassTint(ground);
}
#endif
#endif
