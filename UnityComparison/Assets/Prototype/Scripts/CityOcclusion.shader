// Ground-truth ambient occlusion (Jimenez et al. 2016) worked out at half resolution from depth alone.
// Every pass carries its own depth, so shade never leaks across an outline: that leak is what draws halos.
Shader "Hidden/Business Simulator/City Occlusion" {
 SubShader {
  Tags { "RenderPipeline"="UniversalPipeline" }
  ZTest Always ZWrite Off Cull Off
  HLSLINCLUDE
   #pragma target 3.0
   #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
   #include "Packages/com.unity.render-pipelines.core/Runtime/Utilities/Blit.hlsl"
   float4 _AoView;    // xy: half width and height of the view one metre ahead, z: half-size pixels per metre there, w: far plane
   float4 _AoShape;   // x: strength, y: smallest radius, z: largest radius, w: distance where it has faded out
   float4 _AoSize;    // half-size picture: xy one pixel, zw pixel count
   TEXTURE2D_X_FLOAT(_AoDepth); float4 _AoFull; // full-size picture: xy one pixel, zw pixel count
   float Eye(float2 uv){ return LinearEyeDepth(SAMPLE_TEXTURE2D_X_LOD(_AoDepth,sampler_PointClamp,uv,0).r,_ZBufferParams); }
   float3 At(float2 uv,float eye){ return float3((uv*2-1)*_AoView.xy*eye,eye); }
   float3 Point(float2 uv){ return At(uv,Eye(uv)); }
   // Shade in red, distance in the other three channels: needs no float textures, which some phones lack.
   float4 Pack(float shade,float eye){ float3 d=frac(saturate(eye/_AoView.w)*.9999*float3(1,255,65025)); d.xy-=d.yz/255; return float4(shade,d); }
   float Far(float4 p){ return dot(p.yzw,float3(1,1/255.0,1/65025.0))/.9999*_AoView.w; }
   float4 Read(float2 uv){ return SAMPLE_TEXTURE2D_X_LOD(_BlitTexture,sampler_PointClamp,uv,0); }
  ENDHLSL
  Pass {
   Name "Gtao"
   HLSLPROGRAM
   #pragma vertex Vert
   #pragma fragment frag
   #define SLICES 2
   #define STEPS 3
   float4 frag(Varyings i):SV_Target {
    // Stand on a real depth pixel, never between two of them.
    float2 full=_AoFull.xy,uv=(floor(i.texcoord*_AoFull.zw)+.5)*full;
    float eye=Eye(uv);if(eye>_AoShape.w)return Pack(1,eye);
    float3 p=At(uv,eye),v=normalize(-p);
    // The nearer neighbour on each axis belongs to the same surface.
    float3 l=p-Point(uv-float2(full.x,0)),r=Point(uv+float2(full.x,0))-p,d=p-Point(uv-float2(0,full.y)),u=Point(uv+float2(0,full.y))-p;
    float3 n=normalize(cross(abs(l.z)<abs(r.z)?l:r,abs(d.z)<abs(u.z)?d:u));if(dot(n,v)<0)n=-n;
    float radius=clamp(eye*.025,_AoShape.y,_AoShape.z),wanted=radius*_AoView.z/eye,pixels=min(wanted,40);
    if(pixels<1.3)return Pack(1,eye);
    radius*=pixels/wanted;p+=n*eye*.0015;
    float2 cell=floor(i.texcoord*_AoSize.zw);float turn=InterleavedGradientNoise(cell,0),slip=InterleavedGradientNoise(cell,1),open_=0;
    [unroll] for(int s=0;s<SLICES;s++){
     float phi=(s+turn)*PI/SLICES;float3 along=float3(cos(phi),sin(phi),0);
     float3 flat_=along-dot(along,v)*v,axis=normalize(cross(flat_,v)),pn=n-axis*dot(n,axis);float size=max(length(pn),1e-4);
     float side=dot(flat_,pn)<0?-1:1,cosN=saturate(dot(pn,v)/size),a=side*acos(cosN),sinA=sin(a);
     // Horizons start at the surface itself, so open ground stays exactly unshaded.
     float low0=-sinA,low1=sinA,h0=low0,h1=low1;
     [unroll] for(int k=0;k<STEPS;k++){
      float t=(k+slip)/STEPS;float2 o=along.xy*(t*t*pixels+1)*_AoSize.xy;
      float3 e0=Point(uv+o)-p,e1=Point(uv-o)-p;
      // Only things within the radius count, fading to nothing at its edge. Depth counts extra, so a
      // person standing in front of a far floor or wall casts no outline on it.
      float w0=saturate(2-2*length(e0*float3(1,1,1.5))/radius),w1=saturate(2-2*length(e1*float3(1,1,1.5))/radius);
      h0=max(h0,lerp(low0,dot(normalize(e0),v),w0));h1=max(h1,lerp(low1,dot(normalize(e1),v),w1));
     }
     float b0=-acos(clamp(h1,-1,1)),b1=acos(clamp(h0,-1,1));
     open_+=size*((cosN+2*b0*sinA-cos(2*b0-a))+(cosN+2*b1*sinA-cos(2*b1-a)))*.25;
    }
    float shade=saturate(open_/SLICES);
    // Leaves with small radii on screen and distance both fade out instead of switching off.
    float keep=saturate((pixels-1.3)/2)*(1-smoothstep(_AoShape.w*.55,_AoShape.w,eye));
    return Pack(lerp(1,shade,keep),eye);
   }
   ENDHLSL
  }
  Pass {
   Name "Smooth"
   HLSLPROGRAM
   #pragma vertex Vert
   #pragma fragment frag
   float2 _AoStep;
   float4 frag(Varyings i):SV_Target {
    float4 mid=Read(i.texcoord);float eye=Far(mid),sum=mid.x*.28,weight=.28;
    // Slope along the line, so floors seen at an angle are still smoothed.
    float2 one=_AoStep*_AoSize.xy;float back=Far(Read(i.texcoord-one)),next=Far(Read(i.texcoord+one));
    float slope=abs(next-eye)<abs(eye-back)?next-eye:eye-back;
    [unroll] for(int k=-3;k<=3;k++){ if(k==0)continue;
     float4 q=Read(i.texcoord+one*k);float w=(.30-.07*abs(k))*saturate(1-abs(Far(q)-eye-slope*k)/(eye*.006+.03));sum+=q.x*w;weight+=w;
    }
    return float4(sum/weight,mid.yzw);
   }
   ENDHLSL
  }
  Pass {
   Name "Apply"
   Blend Zero SrcColor
   ColorMask RGB
   HLSLPROGRAM
   #pragma vertex Vert
   #pragma fragment frag
   float4 frag(Varyings i):SV_Target {
    float eye=Eye(i.texcoord);if(eye>_AoShape.w)return 1;
    // The four half-size neighbours, each trusted only as far as it lies on this pixel's surface.
    float2 at=i.texcoord*_AoSize.zw-.5,base=floor(at),f=at-base;float sum=0,weight=1e-4,best=1e9,nearest=1;
    [unroll] for(int k=0;k<4;k++){
     float2 c=float2(k&1,k>>1);float4 q=Read((base+c+.5)*_AoSize.xy);float gap=abs(Far(q)-eye);
     float w=lerp(1-f.x,f.x,c.x)*lerp(1-f.y,f.y,c.y)*saturate(1-gap/(eye*.012+.04));sum+=q.x*w;weight+=w;
     if(gap<best){best=gap;nearest=q.x;}
    }
    float shade=weight>.02?sum/weight:best<eye*.03+.1?nearest:1;
    shade=lerp(1,shade*sqrt(shade),_AoShape.x);
    return float4(shade,shade,shade,1);
   }
   ENDHLSL
  }
 }
}
