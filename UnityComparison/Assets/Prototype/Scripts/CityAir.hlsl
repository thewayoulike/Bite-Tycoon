#ifndef BUSINESS_CITY_AIR
#define BUSINESS_CITY_AIR
// Mist that lies in the streets and thins out with height, worked out exactly along each line of
// sight, so it costs a few sums instead of an extra pass. The low sun shows through it.
float _CityMist; // thickness at street level; 0 indoors and in fast graphics
float4 _CityMistSun,_CityMistDirection;
half3 CityFog(half3 color,half fogFactor,float3 world)
{
    color=MixFog(color,fogFactor);
    if(_CityMist<=0)return color;
    const float fall=.045;
    float3 ray=world-_WorldSpaceCameraPos;float far_=length(ray),top=max(_WorldSpaceCameraPos.y,0)*fall,low=max(world.y,0)*fall,step_=low-top;
    float along=abs(step_)<.002?exp(-top):(exp(-top)-exp(-low))/step_;
    half amount=min(1-exp(-_CityMist*along*max(far_-12,0)),.62);
    half toward=pow(saturate(dot(ray/max(far_,.01),_CityMistDirection.xyz)),7);
    return lerp(color,lerp(unity_FogColor.rgb*1.04,_CityMistSun.rgb,toward*_CityMistDirection.w),amount);
}
// The game's own sky and skyline, photographed from the middle of town whenever the light changes.
TEXTURECUBE(_CitySky);SAMPLER(sampler_CitySky);
float _CitySkyOn;
// The same picture undiluted, for glass: what a window really shows of the street, the skyline and the clouds.
half3 CityReflection(half3 direction,half rough,half3 painted)
{
    if(_CitySkyOn<.5)return painted;
    return min(SAMPLE_TEXTURECUBE_LOD(_CitySky,sampler_CitySky,half3(direction.x,max(direction.y,-.06),direction.z),rough*5).rgb,4);
}
half3 CitySky(half3 direction,half rough,half3 painted)
{
    if(_CitySkyOn<.5)return painted;
    half3 seen=min(SAMPLE_TEXTURECUBE_LOD(_CitySky,sampler_CitySky,direction,rough*5).rgb,4);
    return lerp(painted,seen,.65);
}
#endif
