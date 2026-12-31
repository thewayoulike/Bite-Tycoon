import {MOUSE,TOUCH,Vector3} from 'three';
import {SCENIC_BOUNDS} from './airportAndCoast';

export const MAP_MOUSE_BUTTONS={LEFT:MOUSE.PAN,MIDDLE:MOUSE.DOLLY,RIGHT:MOUSE.ROTATE};
export const MAP_TOUCHES={ONE:TOUCH.PAN,TWO:TOUCH.DOLLY_ROTATE};
export const CITY_CAMERA_MIN_HEIGHT=1.65;
export const CITY_STREET_MAX_POLAR=Math.PI/2-.025;
export type CityArea='town'|'center'|'residential'|'commercial'|'civic'|'industrial'|'railway'|'airport'|'seafront'|'lake';
export const CITY_VIEWS:Record<CityArea,{target:[number,number,number];position:[number,number,number]}>= {
  town:{target:[90,2,35],position:[350,280,390]},
  center:{target:[0,2,0],position:[82,64,116]},
  residential:{target:[-142,2,8],position:[-92,90,122]},
  commercial:{target:[146,2,28],position:[204,88,144]},
  civic:{target:[10,2,-48],position:[68,48,-5]},
  industrial:{target:[165,3,-170],position:[230,100,-70]},
  railway:{target:[274,2,90],position:[319,38,136]},
  airport:{target:[416,3,-50],position:[590,155,170]},
  seafront:{target:[-15,2,344],position:[45,115,520]},
  lake:{target:[-166,50,-470],position:[-54,98,-262]},
};

/** Translate both ends of the view together so reaching an edge never changes its angle. */
export function constrainCityPan(position:Vector3,target:Vector3,edge?:number){
  const bounds=edge===undefined?SCENIC_BOUNDS:{minX:-edge,maxX:edge+30,minZ:-edge,maxZ:edge};
  const x=Math.max(bounds.minX,Math.min(bounds.maxX,target.x)),z=Math.max(bounds.minZ,Math.min(bounds.maxZ,target.z));
  position.x+=x-target.x;position.z+=z-target.z;target.x=x;target.z=z;
}

/** Outdoor camera floor applies after orbit, zoom and pan so the sea and
 * terrain can never be viewed from underneath. Interior floor views are separate. */
export function constrainCityHeight(position:Vector3,target:Vector3){
  let changed=false;
  if(target.y<.8){position.y+=.8-target.y;target.y=.8;changed=true;}
  if(position.y<CITY_CAMERA_MIN_HEIGHT){position.y=CITY_CAMERA_MIN_HEIGHT;changed=true;}
  return changed;
}

export type StreetCameraBox={minX:number;maxX:number;minZ:number;maxZ:number;maxY:number};
/** Core downtown footprints so street-level cameras push out instead of entering dark building shells. */
export const STREET_BUILDING_BOXES:StreetCameraBox[]=[
  {minX:-8.4,maxX:8.4,minZ:17.2,maxZ:34.2,maxY:5.5},    // diner
  {minX:-33.4,maxX:-16.6,minZ:17.2,maxZ:34.2,maxY:5.5}, // cafe
  {minX:-33.4,maxX:-16.6,minZ:-7.8,maxZ:9.2,maxY:5.5},  // bistro
  {minX:17.5,maxX:32.5,minZ:17.5,maxZ:32.5,maxY:7.5},   // shop
  {minX:17.5,maxX:32.5,minZ:-7.5,maxZ:7.5,maxY:13.0},   // hotel
  {minX:-32.5,maxX:-17.5,minZ:-32.5,maxZ:-17.5,maxY:16.0}, // apartments
  {minX:-9.0,maxX:9.0,minZ:-37.0,maxZ:-19.0,maxY:18.0}, // plaza
];

/** Push street-level camera outside adjacent building AABBs along shortest horizontal exit axis. */
export function constrainStreetCamera(position:Vector3,boxes:readonly StreetCameraBox[]=STREET_BUILDING_BOXES,padding=.85){
  let changed=false;
  for(const box of boxes){
    if(position.y>box.maxY)continue;
    const minX=box.minX-padding,maxX=box.maxX+padding,minZ=box.minZ-padding,maxZ=box.maxZ+padding;
    if(position.x>minX&&position.x<maxX&&position.z>minZ&&position.z<maxZ){
      const dLeft=position.x-minX,dRight=maxX-position.x,dBack=position.z-minZ,dFront=maxZ-position.z;
      const m=Math.min(dLeft,dRight,dBack,dFront);
      if(m===dLeft)position.x=minX;
      else if(m===dRight)position.x=maxX;
      else if(m===dBack)position.z=minZ;
      else position.z=maxZ;
      changed=true;
    }
  }
  return changed;
}

/** Distance-adaptive zoom sensitivity scaled smoothly by sqrt(distance). */
export function streetZoomSpeed(distance:number){
  return Math.max(.45,Math.min(2.4,Math.sqrt(Math.max(1,distance))*.22));
}
