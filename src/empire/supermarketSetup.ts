import {hireBusinessStaff,type Business,type ExpansionState} from '../prototype/expansionModel';
import {manageBusinessStockroom} from '../inventory/businessStockroom';

type SetupRole='manager'|'cleaner'|'maintenance'|'service';
export type SetupStep={role:SetupRole;title:string;detail:string;cost:number;done:boolean};

/** The smallest team that lets a supermarket run without the owner clicking anything. */
export function storeSetup(b:Business):SetupStep[]{
 return [
  {role:'manager',title:'Purchasing manager',detail:'Optional: stock is reordered without one. A manager lets you set your own budget and limits.',cost:250,done:!!b.manager},
  {role:'service',title:'Second cashier',detail:'Keeps the checkout queue moving at busy hours.',cost:120,done:!!b.hires?.service},
  {role:'cleaner',title:'Store cleaner',detail:'Keeps the store clean, so shoppers keep coming.',cost:120,done:!!b.hires?.cleaner},
  {role:'maintenance',title:'Maintenance worker',detail:'Repairs fridges before cold food is lost.',cost:120,done:!!b.hires?.maintenance},
 ];
}
export const storeSetupCost=(b:Business)=>storeSetup(b).reduce((n,s)=>n+(s.done?0:s.cost),0);

/** One decision instead of four screens: hire whoever is missing, turn buying on, and order what is short. */
export function setUpStore(state:ExpansionState,id:string):ExpansionState{
 const start=state.businesses[id];if(!start?.retail?.store)return state;
 const cost=storeSetupCost(start);
 if(start.cash<cost)return {...state,notice:`This store needs $${cost} to hire the missing team.`};
 let next=state;
 // Purchasing comes last so that hiring fees are never spent on stock first.
 for(const step of [...storeSetup(start)].reverse())if(!step.done)next=hireBusinessStaff(next,id,step.role);
 const b=next.businesses[id];
 if(b.manager&&!b.manager.enabled)next={...next,businesses:{...next.businesses,[id]:{...b,manager:{...b.manager,enabled:true}}}};
 next=manageBusinessStockroom(next,id,true);
 return next===state?state:{...next,notice:'The store team is ready. Stock is ordered for you each day.'};
}
