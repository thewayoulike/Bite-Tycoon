using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEngine.Rendering;

public sealed partial class BusinessGameBridge
{
    // Tenure only affects presentation; owned continues to mean player-operated.
    void HighlightProperty(Transform root,BusinessProperty property)
    {
        if(!property.owned||property.offer=="internal"||property.kind=="park")return;
        bool leased=property.tenure=="leased";
        var material=ColorMat(leased?"39A9F4":"38C98B");
        material.EnableKeyword("_EMISSION");
        material.SetColor("_EmissionColor",material.color*.45f);
        var outline=Group(root,leased?"Rented property boundary":"Owned property boundary");
        // Outside the building footprint, inside its single-plot or mall site; no lights, colliders or animation.
        float halfX=9.15f,halfZ=9.15f;
        if(GalleriaSite(property)){
            // The campus outline follows the pavement around the hall, wing and car park.
            var corners=new Vector2[]{new(-8.9f,-16.1f),new(34,-16.1f),new(34,-90.4f),new(15.2f,-90.4f),new(15.2f,-109.3f),new(-34.3f,-109.3f),new(-34.3f,-66.1f),new(-8.9f,-66.1f)};
            for(int n=0;n<corners.Length;n++){
                Vector2 a=corners[n],b=corners[(n+1)%corners.Length],mid=(a+b)/2;bool alongX=Mathf.Abs(a.x-b.x)>Mathf.Abs(a.y-b.y);float length=Vector2.Distance(a,b)+.2f;
                Line(new(mid.x-property.x,0,mid.y-property.z),length,alongX);
            }
        }
        else foreach(int side in new[]{-1,1}){
            Line(new(side*halfX,0,0),halfZ*2+.2f,false);
            Line(new(0,0,side*halfZ),halfX*2+.2f,true);
        }
        // Painted on whatever lies there, piece by piece, so people walk over it and not through it.
        void Line(Vector3 middle,float length,bool alongX){
            var way=alongX?Vector3.right:Vector3.forward;int pieces=Mathf.Max(1,Mathf.RoundToInt(length/1.2f));float from=-length/2,level=Ground(from+length/pieces/2);
            for(int n=1;n<=pieces;n++){
                float y=n<pieces?Ground(-length/2+(n+.5f)*length/pieces):-99;if(n<pieces&&Mathf.Abs(y-level)<.012f)continue;
                float to=-length/2+n*length/pieces;Box(outline,"Boundary",middle+way*((from+to)/2)+Vector3.up*(level+.012f),alongX?new(to-from,.02f,.2f):new(.2f,.02f,to-from),material);from=to;level=y;
            }
            float Ground(float d){float high=0;foreach(float off in new[]{-.1f,.1f}){var p=outline.TransformPoint(middle+way*d+(alongX?Vector3.forward:Vector3.right)*off);high=Mathf.Max(high,(walkSurface?walkSurface.Height(p,.08f):.08f)-outline.position.y);}return high;}
        }
        foreach(var renderer in outline.GetComponentsInChildren<Renderer>()){
            renderer.shadowCastingMode=ShadowCastingMode.Off;renderer.receiveShadows=false;
        }
        MergeBoxes(outline);
    }

    List<BusinessMarker> MapMarkers()
    {
        var markers=new List<BusinessMarker>();
        if(frame==null||!string.IsNullOrEmpty(frame.focus))return markers;
        int listings=0;
        foreach(var p in frame.properties.OrderByDescending(p=>p.owned).ThenBy(p=>HorizontalDistance(new(p.x,0,p.z)))){
            if(p.offer is "scenery" or "public" or "internal")continue;
            if(!p.owned&&(distance>=180||listings>=8))continue;
            float height=p.kind is "hotel" or "apartments" or "plaza"?Mathf.Max(p.floors,p.exteriorFloors)*StoreyHeight(p)+(p.kind=="plaza"?4:9):10;
            var point=viewCamera.WorldToViewportPoint(SiteCenter(p)+Vector3.up*height);
            // The roof of a tall building can be above the screen while the building itself is in view.
            if(p.owned&&point.z>0&&point.y>.82f&&viewCamera.WorldToViewportPoint(SiteCenter(p)+Vector3.up*2).y is >.16f and <.8f)point.y=.82f;
            if(point.z<=0||point.x<.035f||point.x>.965f||point.y<.16f||point.y>.84f)continue;
            bool overlaps=markers.Any(m=>Mathf.Abs(m.x-point.x)<.17f&&Mathf.Abs(m.y-(1-point.y))<.1f);
            if(overlaps&&!p.owned)continue;
            markers.Add(new BusinessMarker{id=p.id,x=point.x,y=1-point.y,compact=p.owned&&(distance>=165||overlaps)});
            if(!p.owned)listings++;
        }
        return markers;
    }
}
