import type {BusinessKind} from '../prototype/expansionModel';
import {weatherSeed} from './weather';

export interface CityEvent {
  id: string;
  title: string;
  summary: string;
  effectText: string;
  kind: 'festival' | 'convention' | 'harvest' | 'critic' | 'market';
  visits: Partial<Record<BusinessKind, number>>;
  ingredientDiscount?: number;
}

const EVENTS: Omit<CityEvent, 'id'>[] = [
  {
    title: 'Harbour Festival',
    summary: 'Waterfront boats and coastal stalls draw weekend crowds across the district.',
    effectText: 'Hotels +30% · Mall +20% · Restaurants & Cafés +20%',
    kind: 'festival',
    visits: { hotel: 1.30, plaza: 1.20, restaurant: 1.20, cafe: 1.20 },
  },
  {
    title: 'Airport Trade Convention',
    summary: 'Visiting delegates arrive through the regional terminal for a 7-day summit.',
    effectText: 'Hotels +35% · Restaurants & Cafés +18% · Mall +12%',
    kind: 'convention',
    visits: { hotel: 1.35, restaurant: 1.18, cafe: 1.18, plaza: 1.12 },
  },
  {
    title: 'Local Harvest Surplus',
    summary: 'Regional farms deliver abundant produce and staples at wholesale discount.',
    effectText: 'Restaurant & Café ingredient orders 12% off · Supermarkets +15%',
    kind: 'harvest',
    visits: { shop: 1.15, restaurant: 1.08, cafe: 1.08 },
    ingredientDiscount: 0.12,
  },
  {
    title: 'Food Critic Touring',
    summary: 'Culinary writers are dining around town this week—fast service earns extra buzz.',
    effectText: 'Restaurants & Cafés +22% walk-in demand',
    kind: 'critic',
    visits: { restaurant: 1.22, cafe: 1.22 },
  },
  {
    title: 'Neighborhood Street Fair',
    summary: 'Open-air booths fill the central promenade with local shoppers and families.',
    effectText: 'Mall +25% · Supermarkets +18% · Apartments viewings +15%',
    kind: 'market',
    visits: { plaza: 1.25, shop: 1.18, apartments: 1.15, restaurant: 1.12, cafe: 1.15 },
  },
];

function hashWeek(seed: number, week: number) {
  let v = (seed + Math.imul(week + 17, 0x9e3779b9)) >>> 0;
  v = Math.imul(v ^ (v >>> 16), 0x21f0aaad);
  v = Math.imul(v ^ (v >>> 15), 0x735a2d97);
  return ((v ^ (v >>> 15)) >>> 0);
}

/** Deterministic district-wide city events trigger every 2-3 weeks starting Week 3. */
export function cityEventForWeek(week: number, seed?: number): CityEvent | null {
  const w = Math.floor(week);
  if (w < 3) return null;
  // Trigger roughly every 2 weeks (Weeks 3, 5, 7, 9, ...)
  if (w % 2 !== 1) return null;
  const idx = hashWeek(weatherSeed(seed), w) % EVENTS.length;
  const base = EVENTS[idx];
  return { ...base, id: `${base.kind}-w${w}` };
}
