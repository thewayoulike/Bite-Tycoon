#ifndef LAKE_WAVES
#define LAKE_WAVES
// Waves of 21, 13 and 8 metres, each with its own way and speed, a hand's breadth high.
float LakeWave(float2 p){float t=_Time.y;return sin(dot(p,float2(.27,.13))-t*1.15)*.055+sin(dot(p,float2(.41,.25))-t*1.62+1.3)*.035+sin(dot(p,float2(.58,-.52))-t*2.1+.6)*.02;}
float2 LakeSlope(float2 p){float t=_Time.y;return -(float2(.27,.13)*cos(dot(p,float2(.27,.13))-t*1.15)*.055+float2(.41,.25)*cos(dot(p,float2(.41,.25))-t*1.62+1.3)*.035+float2(.58,-.52)*cos(dot(p,float2(.58,-.52))-t*2.1+.6)*.02)*3.2;}
#endif
