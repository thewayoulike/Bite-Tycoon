import type {BusinessKind} from '../prototype/expansionModel';

export type WeatherKind='clear'|'cloudy'|'rain'|'snow'|'wind';
export type Season='spring'|'summer'|'autumn'|'winter';
export type Weather={kind:WeatherKind;season:Season;label:string;temperature:number;wind:number;cloud:number;wet:number;snow:number};
export type WeatherDemand={visits:number;delivery:number};
export const LEGACY_WEATHER_SEED=48271;
export const SEASON_LABELS:Record<Season,string>={spring:'Spring',summer:'Summer',autumn:'Autumn',winter:'Winter'};
export function seasonForWeek(week:number):Season{return (['spring','summer','autumn','winter'] as const)[Math.floor((Math.max(1,Math.floor(week))-1)/4)%4];}
export function weatherSeed(seed?:number){return Number.isFinite(seed)?seed!>>>0:LEGACY_WEATHER_SEED;}
export function newWeatherSeed(){return Math.floor(Math.random()*0x100000000)>>>0;}
function roll(seed:number,index:number){let v=(seed+Math.imul(index+1,0x9e3779b9))>>>0;v=Math.imul(v^v>>>16,0x21f0aaad);v=Math.imul(v^v>>>15,0x735a2d97);return ((v^v>>>15)>>>0)/4294967296;}

const SEASON_TEMPS:Record<Season,Record<WeatherKind,[number,number]>>={
 spring:{clear:[15,7],cloudy:[11,6],rain:[9,5],wind:[10,6],snow:[0,2]},
 summer:{clear:[22,9],cloudy:[19,6],rain:[17,5],wind:[18,6],snow:[0,2]},
 autumn:{clear:[10,7],cloudy:[8,6],rain:[6,6],wind:[7,6],snow:[0,3]},
 winter:{clear:[0,6],cloudy:[-1,6],rain:[2,4],wind:[-2,6],snow:[-6,7]},
};

/** Daily weather follows 4-week seasonal cycles with smooth day-to-day continuity. */
export function weatherForDay(week:number,day:number,seed?:number):Weather{
 const w=Math.max(1,Math.floor(week)),d=Math.max(1,Math.floor(day));
 const season=seasonForWeek(w);
 const index=(w-1)*7+(d-1),s=weatherSeed(seed);
 // Blend today's roll with yesterday's roll for multi-day weather continuity.
 const r=0.68*roll(s,index*3)+0.32*roll(s,Math.max(0,index-1)*3);
 const kind:WeatherKind=
  season==='summer'?(r<.54?'clear':r<.74?'cloudy':r<.90?'rain':'wind')
  :season==='spring'?(r<.36?'clear':r<.60?'cloudy':r<.86?'rain':'wind')
  :season==='autumn'?(r<.26?'clear':r<.54?'cloudy':r<.82?'rain':'wind')
  :(r<.18?'clear':r<.40?'cloudy':r<.54?'rain':r<.68?'wind':'snow');
 const t=roll(s,index*3+1),gust=roll(s,index*3+2);
 const [baseTemp,span]=SEASON_TEMPS[season][kind];
 const meta:Record<WeatherKind,{label:string;wind:number;cloud:number;wet:number;snow:number}>={
  clear:{label:'Clear skies',wind:5+Math.floor(gust*7),cloud:0,wet:0,snow:0},
  cloudy:{label:'Cloudy',wind:9+Math.floor(gust*10),cloud:.65,wet:0,snow:0},
  rain:{label:'Rain',wind:14+Math.floor(gust*14),cloud:.9,wet:1,snow:0},
  wind:{label:'Windy',wind:32+Math.floor(gust*22),cloud:.45,wet:0,snow:0},
  snow:{label:'Snow',wind:12+Math.floor(gust*14),cloud:.8,wet:0,snow:1},
 };
 return {kind,season,temperature:baseTemp+Math.floor(t*span),...meta[kind]};
}
// Demand affects new arrivals, never signed rents, booked rates or account balances directly.
const VISITS:Record<WeatherKind,Record<BusinessKind,number>>={
 clear:{restaurant:1.1,cafe:1.08,hotel:1.05,apartments:1.05,shop:1,park:1.3,plaza:1},
 cloudy:{restaurant:1,cafe:1,hotel:1,apartments:1,shop:1,park:.9,plaza:1.05},
 rain:{restaurant:.76,cafe:1.15,hotel:.88,apartments:.8,shop:1.1,park:.4,plaza:1.2},
 snow:{restaurant:.65,cafe:1.1,hotel:.72,apartments:.65,shop:1.18,park:.3,plaza:.85},
 wind:{restaurant:.85,cafe:.95,hotel:.9,apartments:.85,shop:.92,park:.5,plaza:1.08},
};
export function weatherDemand(kind:BusinessKind,weather:WeatherKind):WeatherDemand{
 return {visits:VISITS[weather][kind],delivery:({clear:.95,cloudy:1,rain:1.3,snow:1.2,wind:1.15})[weather]};
}
export const WEATHER_EXPLANATIONS:Record<WeatherKind,string>={
 clear:'Good walking weather brings more diners, café visitors and viewings.',
 cloudy:'A mild day. Sheltered shopping has a small advantage.',
 rain:'Fewer walk-ins at restaurants. Cafés, groceries, indoor shopping and food delivery benefit.',
 snow:'Winter cold slows travel. Groceries and hot drinks rise while hotel & viewing walk-ins slow.',
 wind:'Less outdoor foot traffic; indoor shopping and food delivery gain demand.',
};
