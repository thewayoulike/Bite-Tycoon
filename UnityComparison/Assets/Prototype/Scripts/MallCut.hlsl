#ifndef MALL_CUT_INCLUDED
#define MALL_CUT_INCLUDED
// While the player is inside Willow Galleria its real walls stay; everything above the
// chosen floor opens, low on the camera's side and a full storey high behind.
// x: floor height, y: 1 when open, zw: view direction across the ground.
float4 _MallCut;
// xy: centre of the room being run, z: its floor height, w: half its width (0 when no room is open).
float4 _RoomView;
void OpenRoomView(float3 w)
{
    float2 away=abs(w.xz-_RoomView.xy);
    if(_RoomView.w<.5||w.y<_RoomView.z+.4||max(away.x,away.y)<_RoomView.w-2.5)return;
    float3 eye=_WorldSpaceCameraPos;float drop=eye.y-w.y;if(drop<.05)return;
    // The building the camera has moved into disappears as a whole (plots repeat every 25 m).
    float2 here=floor(w.xz/25+.5),mine=floor(eye.xz/25+.5),room=floor(_RoomView.xy/25+.5);
    if(all(here==mine)&&any(here!=room))clip(-1);
    // Follow the sight line on to the room's floor and to the top of its walls.
    float2 low=eye.xz+(w.xz-eye.xz)*(eye.y-_RoomView.z)/drop-_RoomView.xy;
    float2 high=eye.xz+(w.xz-eye.xz)*max(1,(eye.y-_RoomView.z-3)/drop)-_RoomView.xy;
    float reach=min(max(abs(low.x),abs(low.y)),w.y>_RoomView.z+3?max(abs(high.x),abs(high.y)):1e5);
    float before=dot(w.xz-_RoomView.xy,eye.xz-_RoomView.xy);
    if(before>0)clip(reach-_RoomView.w);
}
void OpenMallHall(float3 w)
{
    OpenRoomView(w);
    if(_MallCut.y<.5)return;
    bool east=w.x>10.79;
    float2 tower=w.xz-float2(9.6,-66.2);
    if(dot(tower,tower)<61){
        // The entrance tower opens towards the shopping floor it leads to.
        bool within=dot(tower,tower)<40||(w.x<10.8?w.z<-68.2&&w.x>3:w.z<-61.4);
        clip(_MallCut.x+(within?.35:2.3)-w.y);return;
    }
    // The hall, the end of its south wall, and the east wing with its entrance canopy.
    bool hall=w.x>-34.3&&w.x<(w.z<-90?11.45:10.95)&&w.z>-109.6&&w.z<-66.4;
    bool wing=east&&w.x<34.2&&w.z>-91.2&&w.z<-57.6;
    if(!hall&&!wing)return;
    float2 q=hall?(w.xz-float2(-10.95,-88.3))/float2(21.75,19.9):(w.xz-float2(21.6,-75.6))/float2(11,14);
    clip(_MallCut.x+lerp(1.5,3.5,smoothstep(.1,.8,dot(q,_MallCut.zw)))-w.y);
}
#endif
