#ifndef CITY_SHORELINE
#define CITY_SHORELINE
// Where the sea meets the sand. The same curve is in BusinessBeach.cs and tools/build-beach.py: change all three together.
float SeaShore(float x){return 307+sin(x/84)*8+cos(x/39)*3+26*smoothstep(-238,-195,x)*(1-smoothstep(-122,-84,x));}
#endif
