import {useMemo} from 'react';
import type {GameState} from '../hooks/useGameLoop';
import {isPastry} from '../restaurantOperations';
import {tableLabel} from '../restaurantRooftop';
import {FoodIllustration} from './FoodIllustration';

export function RestaurantOrders({state,actions}:{state:GameState;actions:any}){
  const groupedOrders = useMemo(() => {
    const groups: Record<string, typeof state.orders> = {};
    state.orders.forEach(order => {
      if (!groups[order.tableId]) groups[order.tableId] = [];
      groups[order.tableId].push(order);
    });
    return groups;
  }, [state.orders]);


return <>
      {/* RESTAURANT ORDER TICKETS */}
      <div className="order-queue absolute left-0 right-0 px-4 z-10 pointer-events-none flex gap-3 overflow-x-auto items-start">
        {Object.entries(groupedOrders).map(([tableId, tableOrders]) => {

          const isOnline = tableId.startsWith('online_');
          const appName = isOnline ? tableId.split('_')[1] : '';

          const allReady = tableOrders.every(o => o.state === 'ready');
          const anyCooking = tableOrders.some(o => o.state === 'cooking');
          const anyOnFire = tableOrders.some(o => o.isOnFire);

          return (
            <div
              key={tableId}
              className={`pointer-events-auto w-[170px] rounded-lg p-2.5 flex flex-col shadow-xl border-4 relative transition-colors ${
                anyOnFire ? 'border-red-600 bg-red-100 animate-pulse' :
                isOnline ? 'border-blue-800' : 'border-stone-800'
              } ${
                !anyOnFire && allReady ? 'bg-green-100' :
                !anyOnFire && anyCooking ? 'bg-orange-100' :
                !anyOnFire ? 'bg-white' : ''
              }`}
            >
              <div className="flex justify-between items-center border-b-2 border-stone-300 pb-1 mb-2">
                {isOnline ? (
                  <span className="font-black text-[10px] text-blue-700 uppercase drop-shadow-sm flex items-center gap-1">
                    {appName==='pickup'?'🥡 Counter pickup':`📱 ${appName}`}
                  </span>
                ) : (
                  <span className="font-black text-xs text-stone-800 uppercase">{tableLabel(state.tables,tableId)}</span>
                )}
                <span className="font-bold text-[10px] text-stone-600 bg-stone-200 px-1.5 py-0.5 rounded shadow-inner">{tableOrders.length} Items</span>
              </div>

              <div className="flex flex-wrap gap-2 justify-center mb-2">
                {tableOrders.map(order => (
                  <div key={order.id} className={`relative flex flex-col items-center p-1 rounded border border-stone-300 ${order.isOnFire ? 'bg-red-200 border-red-500' : 'bg-white/50'}`}>
                    <FoodIllustration recipeId={order.recipeId} name={state.recipes.find(recipe => recipe.id === order.recipeId)?.name ?? 'Prepared dish'} />
                    <div className="w-8 h-1.5 mt-1 bg-stone-300 rounded-full overflow-hidden border border-stone-500">
                      <div
                        className={`h-full transition-all duration-100 ease-linear ${order.isOnFire ? 'bg-red-500' : order.state === 'ready' ? 'bg-green-500' : 'bg-orange-500'}`}
                        style={{ width: `${order.progress}%` }}
                      />
                    </div>
                  </div>
                ))}
              </div>
              {state.restaurantType==='cafe'&&tableOrders.some(o=>o.state==='ready'&&isPastry(o.recipeId))&&<span className="text-[10px] font-bold text-center">{tableOrders.some(o=>isPastry(o.recipeId)&&o.readyAt!==undefined&&(state.time-o.readyAt)*1.8>10)?'Pastries cooling · serve now':'Fresh from the bakery'}</span>}

              {!allReady && <button className="w-full mb-2 rounded border border-amber-500 bg-amber-50 text-amber-900 text-[10px] font-bold py-1" aria-pressed={state.priorityTableId === tableId} onClick={() => actions.prioritizeTable(tableId)}>{state.priorityTableId === tableId ? '★ Kitchen priority' : 'Prioritize this table'}</button>}

              {!allReady && <span className="block text-center text-[10px] text-stone-600 py-1">Your chef is preparing this order</span>}
              {allReady && !isOnline && (
                <button
                  onClick={() => tableOrders.forEach(o => { if(o.state === 'ready') actions.serveFood(o.id) })}
                  className="w-full py-1.5 bg-green-500 hover:bg-green-400 active:scale-95 text-white rounded text-[10px] font-black border-2 border-stone-800 transition-all animate-pulse shadow-sm"
                >
                  SERVE TABLE
                </button>
              )}
              {allReady && isOnline && (
                <span className="w-full py-1.5 bg-blue-500 text-white rounded text-[10px] font-black border-2 border-stone-800 text-center animate-pulse shadow-sm">
                  {appName==='pickup'?'READY TO COLLECT':'DRIVER ARRIVING...'}
                </span>
              )}
            </div>
          );
        })}
      </div>

</>;
}
