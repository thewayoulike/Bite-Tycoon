#ifndef CITY_SHORELINE
#define CITY_SHORELINE
// Where the sea meets the sand. The same curve is in BusinessBeach.cs and tools/build-beach.py: change all three together.
float SeaShore(float x){return 307+sin(x/84)*8+cos(x/39)*3+26*smoothstep(-238,-195,x)*(1-smoothstep(-122,-84,x));}
// One wave after another runs up the sand, thins out and slides back. The sea, the film of water on the beach and the wet sand all ask here.
// x: how far up the beach the water stands now, in metres from SeaShore (less than 0 while it draws back). y: the wet line it left. z: how far through its wave (0 to 1). w: the wave's number.
#define SWASH_SECONDS 8.0
float SwashReach(float wave,float x){return 2.75+.65*sin(x*.19+wave*2.4)+.4*sin(x*.53-wave*4.1)+.6*sin(wave*1.9);}
float4 Swash(float x,float t){
 float u=t/SWASH_SECONDS+.17*sin(x*.031)+.06*sin(x*.13+1.7),wave=floor(u),f=u-wave,reach=SwashReach(wave,x);
 float climb=f<.32?sin(f/.32*1.5708):1-smoothstep(.36,1,f),edge=-1.3+(reach+1.3)*climb;
 return float4(edge,max(edge,lerp(SwashReach(wave-1,x),reach,smoothstep(.12,.32,f))),f,wave);
}
#endif
