import {propertyById, type ExpansionState} from '../prototype/expansionModel';
import {cityEventForWeek} from './cityEvents';

export interface DistrictSynergies {
  hasSupermarket: boolean;
  hasRestaurant: boolean;
  occupiedRooms: number;
  wholesaleDiscount: number;
  hospitalitySpillover: number;
  hotelBreakfastBonus: number;
}

/** Lightweight empire-wide multipliers linking businesses together without double-counting cash or sales. */
export function districtSynergies(state: Pick<ExpansionState, 'businesses' | 'week' | 'weatherSeed'>): DistrictSynergies {
  let hasSupermarket = false;
  let hasRestaurant = false;
  let occupiedRooms = 0;

  for (const [id, b] of Object.entries(state.businesses)) {
    const p = propertyById(id, b);
    if (!p) continue;
    if (p.kind === 'shop') hasSupermarket = true;
    if (p.kind === 'restaurant' || p.kind === 'cafe') hasRestaurant = true;
    if (p.kind === 'hotel' || p.kind === 'apartments') {
      occupiedRooms += (b.venue?.units.filter(u => u.occupied).length ?? 0);
    }
  }

  const event = cityEventForWeek(state.week, state.weatherSeed);
  const wholesaleDiscount = Math.min(0.25, (hasSupermarket ? 0.10 : 0) + (event?.ingredientDiscount ?? 0));
  const hospitalitySpillover = Math.min(0.25, occupiedRooms * 0.015);
  const hotelBreakfastBonus = hasRestaurant ? 0.08 : 0;

  return {
    hasSupermarket,
    hasRestaurant,
    occupiedRooms,
    wholesaleDiscount,
    hospitalitySpillover,
    hotelBreakfastBonus,
  };
}
