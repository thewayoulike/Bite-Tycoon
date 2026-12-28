#ifndef VEHICLE_FINISH_INCLUDED
#define VEHICLE_FINISH_INCLUDED
// Roughness and metalness for vehicles, from tools/build-vehicle-finish.py.
// Bare metal .2 and metallic, paint .5, rust and dirt .9 and not metallic.
TEXTURE2D(_VehicleFinish); SAMPLER(sampler_VehicleFinish);

float4 FinishMap(float3 p,half3 n){
 half3 w=pow(abs(n),4);w/=w.x+w.y+w.z;
 return SAMPLE_TEXTURE2D(_VehicleFinish,sampler_VehicleFinish,p.zy/3)*w.x+SAMPLE_TEXTURE2D(_VehicleFinish,sampler_VehicleFinish,p.xz/3)*w.y+SAMPLE_TEXTURE2D(_VehicleFinish,sampler_VehicleFinish,p.xy/3)*w.z;
}
// kind: 1 painted body, 2 lacquer and bright metal, 3 rubber and plastic. p is in metres above the road.
void VehicleSurface(float kind,float3 p,half3 n,half3 own,inout half3 base,out half rough,out half metal){
 // Each paint colour starts elsewhere on the map, so neighbouring cars do not share their marks.
 float3 q=p+float3(2.1,0,1.3)*frac(dot(_BaseColor.rgb,float3(7.3,11.9,5.7)));
 float4 map=FinishMap(q,n);
 // Unpainted parts are the cool mid greys; white and coloured lacquer count as paint.
 bool steel=kind>1.5&&kind<2.5&&own.b>own.r+.004&&own.r>.2&&own.r<.72&&own.b-own.r<.09;
 if(kind>2.5){rough=.85;metal=0;}
 else if(steel){rough=map.b;metal=1-smoothstep(.45,.75,rough);base=lerp(half3(.21,.085,.035),max(base,.5),metal);}
 else{
  // Chips and rust gather low down, where stones and salt reach; a few small ones sit higher.
  float age=frac(dot(_BaseColor.rgb,float3(17.3,5.1,29.7)));
  half worn=smoothstep(-.05,.05,map.a*.7+age*.3-p.y*.95);
  half chip=map.g*worn*.8,rust=smoothstep(.62,.8,map.r)*worn;
  rough=lerp(clamp(map.r,.42,.58),map.r,worn);metal=chip;
  base=lerp(base,half3(.56,.57,.58),chip);base=lerp(base,lerp(half3(.13,.05,.022),half3(.22,.10,.045),frac(map.r*9)),rust*.9);
 }
 // Road film: thickest on the sills, broken up above, and a thin dust on level panels.
 half dirt=saturate(smoothstep(.95,.18,p.y)*(.35+map.a*.95)-.18)*.8;
 dirt=max(dirt,smoothstep(.62,.9,map.a)*saturate(n.y)*.22);
 base=lerp(base,half3(.17,.14,.105),dirt*.75);rough=lerp(rough,.9,dirt);metal*=1-dirt;
}
// Sun and sky answering to those two values, so a dull patch loses its highlight and bare metal mirrors the sky.
half3 VehicleLight(half3 base,half rough,half metal,half3 n,half3 view,Light light,half3 ambient,half night){
 half3 f0=lerp(half3(.04,.04,.04),base,metal),h=normalize(light.direction+view);
 float nl=saturate(dot(n,light.direction)),nv=max(dot(n,view),.05),nh=saturate(dot(n,h)),a=max(rough*rough,.02),a2=a*a;
 float d=nh*nh*(a2-1)+1,D=a2/(d*d),k=a*.5,V=.25/((nl*(1-k)+k)*(nv*(1-k)+k));
 half3 sun=light.color*light.shadowAttenuation;
 half3 direct=(base*(1-metal)+min(D*V,24)*(f0+(1-f0)*pow(1-saturate(dot(h,view)),5)))*sun*nl;
 // A simple sky over dark street: a crisp horizon on smooth surfaces, an even glow on rough ones.
 half up=reflect(-view,n).y,edge=lerp(.06,1.2,rough);
 half3 sky=lerp(half3(.62,.70,.76),half3(.24,.40,.62),saturate(up*1.2)*(1-rough*.6));
 half3 around=lerp(half3(.13,.13,.125),sky,smoothstep(-edge,edge,up))*(1-night*.8);
 half3 rim=f0+(max(1-rough,f0)-f0)*pow(1-nv,5);
 return direct+base*(1-metal)*ambient+around*rim*(1-rough*.55);
}
#endif
