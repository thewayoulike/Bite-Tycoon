import React, { useState } from 'react';
import { Search, Check, Lock } from 'lucide-react';
import '../graphics/dishMenu.css';
import { demandFor, MENU_LIMIT } from '../gameplay';
import { Recipe, INGREDIENTS } from '../data/recipes';
import { INGREDIENT_ICONS } from '../data/categories';
import type { GameState } from '../hooks/useGameLoop';
import {UnlockDetails} from './UnlockDetails';
import {visibleRestaurantRecipes,menuUsage,menuRecipeBlocker,isResearchRecipe} from '../restaurantMenu';
import type {RestaurantType} from '../data/restaurantCatalogs';
import {basePreparationSeconds} from '../restaurantTiming';

interface RecipesModalProps {
  recipes: Recipe[];
  inventory: Record<string, number>;
  money: number;
  safeToSpend?: number;
  activeMenu: string[];
  hasManager: boolean;
  manager: GameState['manager'];
  menuLimit?: number;
  recommendations?: {name:string;ids:string[]};
  catalogName?:string;
  restaurantLevel?:number;
  restaurantType?:RestaurantType;
  weekItemSales?:Record<string,number>;
  onToggleActive: (id: string) => void;
  onUnlockRecipe: (id: string) => void;
  onChangePrice: (id: string, newPrice: number) => void;
}

export const RecipesModal: React.FC<RecipesModalProps> = ({
  recipes,
  inventory,
  money,
  safeToSpend,
  activeMenu,
  hasManager,
  manager,
  menuLimit=MENU_LIMIT,
  recommendations,
  catalogName,
  restaurantLevel=6,
  restaurantType,
  weekItemSales={},
  onToggleActive,
  onUnlockRecipe,
  onChangePrice,
}) => {
  const [filter, setFilter] = useState<'all' | 'active' | 'unlocked' | 'locked' | 'custom' | 'recommended'>('active');
  const [search, setSearch] = useState('');
  const [lastAdded, setLastAdded] = useState<string | null>(null);

  const menuState={recipes,activeMenu,restaurantType},visible=visibleRestaurantRecipes(menuState),usage=menuUsage(menuState);
  const collection=visible.filter(r=>!isResearchRecipe(r.id));
  const filteredRecipes = visible.filter(r => {
    if(filter!=='active'&&filter!=='custom'&&isResearchRecipe(r.id))return false;
    if (filter === 'recommended' && !recommendations?.ids.includes(r.id)) return false;
    if (filter === 'active' && !activeMenu.includes(r.id)) return false;
    if (filter === 'unlocked' && !r.unlocked) return false;
    if (filter === 'locked' && r.unlocked) return false;
    if (filter === 'custom' && !r.id.startsWith('custom_')) return false;
    if (search.trim() && !r.name.toLowerCase().includes(search.toLowerCase())) return false;
    return true;
  }).sort((a, b) => {
    if (a.unlocked && !b.unlocked) return -1;
    if (!a.unlocked && b.unlocked) return 1;
    return a.basePrice - b.basePrice;
  });

  const unlockedCount = collection.filter(r => r.unlocked).length;
  const spend=safeToSpend??money;
  const tabs=[
    { id: 'active', label: `On the menu (${usage.total})` },
    ...(recommendations ? [{id:'recommended',label:recommendations.name}] : []),
    { id: 'all', label: `All dishes (${collection.length})` },
    ...(unlockedCount<collection.length?[{ id: 'unlocked', label: `Learned (${unlockedCount})` },{ id: 'locked', label: `Still locked (${collection.length-unlockedCount})` }]:[]),
    { id: 'custom', label: `From the lab (${visible.filter(r => isResearchRecipe(r.id)).length})` }
  ];
  const supplies=!hasManager ? 'Buy ingredients in Stock, or hire a purchasing manager to order them for you.'
    : !manager.enabled ? 'Your manager’s purchasing is paused. Switch it on in Staff to stock dishes automatically.'
    : manager.spent >= manager.budget ? 'Your manager’s weekly budget is used up. Raise it in Staff, or buy ingredients in Stock.'
    : money <= manager.reserve ? 'Your manager is keeping the remaining cash for bills and your buffer. Change this in Staff.'
    : 'Your manager orders the ingredients for every dish on the menu.';
  return (
    <div className="dish-menu">
      <dl className="dish-summary" aria-label="Menu summary">
        <div><dt>Dishes on the menu</dt><dd>{restaurantType?usage.type:usage.total} <small>of {menuLimit}</small></dd></div>
        <div><dt>Recipes learned</dt><dd>{unlockedCount} <small>of {collection.length}</small></dd></div>
        {restaurantType&&<div><dt>Lab dishes</dt><dd>{usage.research} <small>of 10</small></dd></div>}
        <div><dt>{safeToSpend!==undefined?'Safe to spend':'Cash'}</dt><dd className={spend<100?'is-low':''}>${spend.toLocaleString('en-US',{maximumFractionDigits:0})}</dd></div>
      </dl>
      <div className="dish-filters">
        <div role="group" aria-label="Show dishes">{tabs.map(tab=><button key={tab.id} aria-pressed={filter===tab.id} onClick={()=>setFilter(tab.id as typeof filter)}>{tab.label}</button>)}</div>
        <label><Search size={18} aria-hidden="true"/><input type="text" placeholder="Find a dish" aria-label="Find a dish" value={search} onChange={e=>setSearch(e.target.value)}/>{search&&<button aria-label="Clear search" onClick={()=>setSearch('')}>✕</button>}</label>
      </div>
      <p className="dish-note">{catalogName?`${catalogName}. `:''}{supplies}</p>
      {!filteredRecipes.length&&<p className="dish-empty">{filter==='active'&&!search?'No dishes on the menu yet. Open “All dishes” and add your first one.':'No dish matches this search.'}</p>}
      <div className="dish-list">
        {filteredRecipes.map(recipe=>{
          const onMenu=activeMenu.includes(recipe.id),custom=recipe.id.startsWith('custom_'),blocked=menuRecipeBlocker(menuState,recipe.id,menuLimit);
          const needs=Object.entries(recipe.ingredients||{}).map(([id,qty])=>({id,qty,name:INGREDIENTS[id]?.name||id,stock:inventory[id]||0}));
          const cost=needs.reduce((n,i)=>n+(INGREDIENTS[i.id]?.cost||1)*i.qty,0),profit=recipe.price-cost,missing=needs.filter(i=>i.stock<i.qty);
          const lowest=Math.max(1,Math.round(recipe.basePrice*.7)),seconds=Number(basePreparationSeconds(recipe).toFixed(1)),buyers=Math.round(demandFor(recipe)*100);
          const season=/coffee|tea|soup|ramen|curry|stew|espresso|latte|hot/i.test(recipe.name)?'popular in winter':/salad|ice cream|gelato|juice|soda|smoothie|iced/i.test(recipe.name)?'popular in summer':'';
          return <article key={recipe.id} className={`dish-card${onMenu?' is-on':''}${recipe.unlocked?'':' is-locked'}`}>
            <header>
              <span className="dish-picture" aria-hidden="true">{INGREDIENT_ICONS[needs[0]?.id]||'🍽️'}</span>
              <div><h4>{recipe.name}</h4><p>Ready in {seconds} s{season?` · ${season}`:''}{custom?' · lab dish':''}</p></div>
              {onMenu&&<strong className="dish-state">On the menu</strong>}
              {!recipe.unlocked&&<strong className="dish-state"><Lock size={14} aria-hidden="true"/> Locked</strong>}
            </header>
            <ul aria-label="Ingredients">{needs.map(i=><li key={i.id} className={recipe.unlocked&&i.stock<i.qty?'is-missing':''}><span aria-hidden="true">{INGREDIENT_ICONS[i.id]}</span>{i.qty>1?`${i.qty} × `:''}{i.name}{recipe.unlocked&&<small>{i.stock>=i.qty?`${Number(i.stock.toFixed(1))} in stock`:i.stock>0?`only ${Number(i.stock.toFixed(1))} left`:'none left'}</small>}</li>)}</ul>
            <dl><div><dt>Ingredients</dt><dd>${cost.toFixed(2)}</dd></div><div><dt>You keep</dt><dd className={profit<0?'is-low':'is-good'}>${profit.toFixed(2)}</dd></div><div><dt>Sold this week</dt><dd>{weekItemSales[recipe.id]??0}</dd></div></dl>
            {recipe.unlocked?<>
              <div className="dish-price"><div><b>Price</b><span className={buyers<70?'is-low':''}>{buyers>=100?'Every guest accepts it':`${buyers}% of guests accept it`}</span></div>
                <button aria-label={`Decrease ${recipe.name} price`} title={`Lowest price: $${lowest}`} disabled={recipe.price<=lowest} onClick={()=>onChangePrice(recipe.id,recipe.price-1)}>−</button><output>${recipe.price}</output>
                <button aria-label={`Increase ${recipe.name} price`} disabled={recipe.price>=recipe.basePrice*3} onClick={()=>onChangePrice(recipe.id,recipe.price+1)}>+</button></div>
              {blocked&&<p className="dish-blocked">{blocked}</p>}
              <button className={onMenu?'dish-remove':'dish-add'} aria-label={`${onMenu?'Remove from menu':'Add to menu'}: ${recipe.name}`} aria-pressed={onMenu} disabled={!!blocked} onClick={()=>{setLastAdded(onMenu?null:recipe.id);onToggleActive(recipe.id);}}>{onMenu?'Remove from menu':'Add to menu'}</button>
              {lastAdded===recipe.id&&onMenu&&<p role="status" className="dish-added"><Check size={16} aria-hidden="true"/> Added.{missing.length?hasManager&&manager.enabled?' Your manager is ordering what is missing.':' Buy what is missing in Stock.':''}</p>}
            </>:<>
              <UnlockDetails visible={`${recipe.name} joins the recipe collection; add it to your active menu when a slot is free.`} milestone={recipe.requiredLevel?`Restaurant Level ${recipe.requiredLevel} · current ${restaurantLevel}`:'No additional level required.'} cost={`$${recipe.unlockCost.toLocaleString()} recipe training.`} recurring="Ingredients are consumed per order; wages follow your current team." needs={Object.entries(recipe.ingredients).map(([id,qty])=>`${qty}× ${INGREDIENTS[id]?.name??id}`).join(', ')} next="Learn the recipe, activate it, then stock its ingredients or assign the purchasing manager."/>
              <button className="dish-add" onClick={()=>onUnlockRecipe(recipe.id)} disabled={money<recipe.unlockCost||(recipe.requiredLevel??1)>restaurantLevel}>{(recipe.requiredLevel??1)>restaurantLevel?`Reach restaurant level ${recipe.requiredLevel}`:money>=recipe.unlockCost?`Learn for $${recipe.unlockCost.toLocaleString()}`:`$${(recipe.unlockCost-money).toLocaleString(undefined,{maximumFractionDigits:0})} short of $${recipe.unlockCost.toLocaleString()}`}</button>
            </>}
          </article>;
        })}
      </div>
    </div>
  );
};
