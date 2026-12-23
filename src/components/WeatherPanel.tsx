import {useState} from 'react';
import {Sun,Cloud,CloudRain,Snowflake,Wind,ChevronDown,X,Sparkles} from 'lucide-react';
import {weatherForDay,weatherDemand,WEATHER_EXPLANATIONS,SEASON_LABELS,WeatherKind} from '../empire/weather';
import {cityEventForWeek} from '../empire/cityEvents';
import {districtSynergies} from '../empire/synergies';
import {ExpansionState,PROPERTIES} from '../prototype/expansionModel';
import '../empire/weather.css';
export const WeatherIcon=({kind,size=19}:{kind:WeatherKind;size?:number})=>{const Icon={clear:Sun,cloudy:Cloud,rain:CloudRain,snow:Snowflake,wind:Wind}[kind];return <Icon size={size} aria-hidden/>;};
const percent=(v:number)=>{const n=Math.round((v-1)*100);return n===0?'Normal':`${n>0?'+':''}${n}%`;};
export function WeatherPanel({district,focus}:{district:ExpansionState;focus:string|null}){
 const [open,setOpen]=useState(false),weather=weatherForDay(district.week,district.day,district.weatherSeed),p=PROPERTIES.find(p=>p.id===focus);
 const event=cityEventForWeek(district.week,district.weatherSeed),syn=districtSynergies(district);
 return <div className="world-weather">
  <button className="weather-summary mc-button" onClick={()=>setOpen(v=>!v)} aria-expanded={open} aria-controls="weather-details" aria-label="Weather and business forecast"><WeatherIcon kind={weather.kind}/><strong>{weather.label}</strong><span>{weather.temperature}°C · {SEASON_LABELS[weather.season]}</span>{event&&<Sparkles size={13} className="text-amber-300" aria-hidden/>}<ChevronDown size={14}/></button>
  {open&&<section id="weather-details" className="weather-details" aria-label="Weather forecast">
   <header><div><strong>Neighborhood weather · {SEASON_LABELS[weather.season]}</strong><small>Week {district.week} · Day {district.day}</small></div><button aria-label="Close weather forecast" onClick={()=>setOpen(false)}><X size={18}/></button></header>
   <p>{WEATHER_EXPLANATIONS[weather.kind]}</p><small>Wind {weather.wind} km/h · Seasonal weather transitions smoothly each game day</small>
   {event&&<div className="rounded border border-amber-300 bg-amber-50 p-2 my-2 text-xs text-amber-950">
    <strong className="block text-[11px] uppercase tracking-wider">City Event: {event.title}</strong>
    <span>{event.summary}</span>
    <small className="block font-semibold mt-0.5">{event.effectText}</small>
   </div>}
   {(syn.hasSupermarket||syn.occupiedRooms>0||syn.hasRestaurant)&&<div className="rounded border border-emerald-300 bg-emerald-50 p-2 my-2 text-xs text-emerald-950">
    <strong className="block text-[11px] uppercase tracking-wider">Active Empire Synergies</strong>
    {syn.hasSupermarket&&<small className="block">• Wholesale Pantry Contract: 10% off restaurant ingredients</small>}
    {syn.occupiedRooms>0&&<small className="block">• Hospitality Spillover: +{Math.round(syn.hospitalitySpillover*100)}% dining traffic from {syn.occupiedRooms} occupied rooms/homes</small>}
    {syn.hasRestaurant&&<small className="block">• Bistro Breakfast Link: +8% hotel booking appeal with breakfast lounge</small>}
   </div>}
   <div className="weather-forecast">{[1,2,3].map(offset=>{const day=district.day+offset,week=district.week+Math.floor((day-1)/7),d=(day-1)%7+1,w=weatherForDay(week,d,district.weatherSeed);return <div key={offset}><small>{offset===1?'Tomorrow':`W${week} · D${d}`}</small><WeatherIcon kind={w.kind}/><b>{w.label}</b><span>{w.temperature}°C</span></div>;})}</div>
   <h3>Today’s customer demand</h3>
   {PROPERTIES.map(property=>{const effect=weatherDemand(property.kind,weather.kind);const evBoost=event?.visits[property.kind]??1;const extra=property.kind==='restaurant'||property.kind==='cafe'?1+syn.hospitalitySpillover:1;const total=effect.visits*evBoost*extra;return <div key={property.id} className={`weather-impact ${p?.id===property.id?'active':''}`}><span>{property.name}<small>{property.kind==='apartments'?'New viewings':property.kind==='hotel'?'New bookings & walk-ins':property.kind==='plaza'?'Footfall & leasing enquiries':'Customer arrivals'}</small></span><b className={total>1?'up':total<1?'down':''}>{percent(total)}</b></div>;})}
   <div className="weather-impact"><span>Restaurant & café delivery</span><b className={weatherDemand('restaurant',weather.kind).delivery>1?'up':''}>{percent(weatherDemand('restaurant',weather.kind).delivery)}</b></div>
   <footer>Demand compared with a normal day. Actual sales still depend on prices, stock, staff and capacity. Existing rents and booked rates stay fixed.</footer>
  </section>}
 </div>;
}
