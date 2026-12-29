#ifndef BUSINESS_SURFACE_RELIEF
#define BUSINESS_SURFACE_RELIEF
// Cracks and chips for walls and rocks (tools/build-relief-maps.py). Red and green are the
// tilt, blue is darker inside breaks. Slopes are passed in so face changes leave no seams.
TEXTURE2D(_WallCracks); SAMPLER(sampler_WallCracks);
TEXTURE2D(_RockCracks); SAMPLER(sampler_RockCracks);
TEXTURE2D(_BrickNormal); SAMPLER(sampler_BrickNormal);

// Local position keeps the cracks fixed to a wall, also on something that moves.
// from: the same place before it was moved for depth, so the picture keeps an even sharpness.
half3 WallRelief(float3 p,float3 from,half3 n,out half open_)
{
    bool side=abs(n.x)>abs(n.z);
    float3 dx=ddx(from),dy=ddy(from);
    float2 uv=side?p.zy+float2(2.3,.9):p.xy;
    float2 gx=side?dx.zy:dx.xy,gy=side?dy.zy:dy.xy;
    half3 s=SAMPLE_TEXTURE2D_GRAD(_WallCracks,sampler_WallCracks,uv/6.4,gx/6.4,gy/6.4).xyz;
    half2 tilt=s.xy*2-1;open_=s.z;
    return side?half3(0,tilt.y,tilt.x):half3(tilt.x,tilt.y,0);
}
// The brick normal follows the brick picture, so its joints stay on the painted joints.
half3 BrickRelief(float3 world,half3 n,float2 uv,float2 moved)
{
    half3 t=UnpackNormal(SAMPLE_TEXTURE2D_GRAD(_BrickNormal,sampler_BrickNormal,moved,ddx(uv),ddy(uv)));
    float3 px=ddx(world),py=ddy(world);float2 ux=ddx(uv),uy=ddy(uv);
    float3 a=cross(py,n),b=cross(n,px),u=a*ux.x+b*uy.x,v=a*ux.y+b*uy.y;
    float size=max(dot(u,u),dot(v,v));
    return size>1e-12?(half3)((u*t.x+v*t.y)*rsqrt(size)):half3(0,0,0);
}
half3 RockSide(float2 uv,float2 gx,float2 gy,float metres){return SAMPLE_TEXTURE2D_GRAD(_RockCracks,sampler_RockCracks,uv/metres,gx/metres,gy/metres).xyz;}
half3 RockRelief(float3 p,float3 from,half3 n,float metres,out half open_)
{
    half3 w=pow(abs(n),4);w/=w.x+w.y+w.z;float3 dx=ddx(from),dy=ddy(from);
    half3 a=RockSide(p.zy,dx.zy,dy.zy,metres),b=RockSide(p.xz,dx.xz,dy.xz,metres),c=RockSide(p.xy,dx.xy,dy.xy,metres);
    open_=a.z*w.x+b.z*w.y+c.z*w.z;
    a.xy=a.xy*2-1;b.xy=b.xy*2-1;c.xy=c.xy*2-1;
    return half3(0,a.y,a.x)*w.x+half3(b.x,0,b.y)*w.y+half3(c.x,c.y,0)*w.z;
}
#endif
