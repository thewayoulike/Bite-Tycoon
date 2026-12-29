#ifndef BUSINESS_RAIN_RINGS
#define BUSINESS_RAIN_RINGS
// Rings of raindrops on standing water: every square of ground gets a drop now and then, at a new place each time. Gives the tilt of the surface.
float _CityRain;
float2 RainRings(float2 p)
{
    float2 tilt=0;
    for(int layer=0;layer<2;layer++)
    {
        float2 q=p*(layer?6.1:4.3)+layer*7.3,cell=floor(q);float3 r=frac(sin(dot(cell,float2(127.1,311.7))+layer*3.1)*float3(43758.5,22578.1,19642.3));
        float t=_Time.y*(.8+r.z*.5)+r.x*7,beat=floor(t),age=frac(t);float2 at=frac(float2(r.x,r.y)+beat*float2(.37,.61))*.5+.25,d=q-cell-at;float far_=length(d);
        tilt+=d/max(far_,.01)*sin((far_-age*.45)*46)*(1-smoothstep(.02,.07,abs(far_-age*.45)))*(1-age)*(1-age);
    }
    return tilt*_CityRain;
}
#endif
