import {propertyById} from '../prototype/expansionModel';
import {activeRecipes} from '../gameplay';
import type {EmpireState} from './empire';
import {supermarketShelfStatus} from './supermarket';

export interface DistrictAlert {
  businessId: string;
  businessName: string;
  message: string;
  section: 'operations' | 'inventory';
}

/** Collects actionable cross-business bottlenecks so players managing an empire only jump where needed. */
export function districtAlerts(empire: EmpireState, excludeId?: string | null): DistrictAlert[] {
  const alerts: DistrictAlert[] = [];
  for (const [id, b] of Object.entries(empire.district.businesses)) {
    if (excludeId && id === excludeId) continue;
    const p = propertyById(id, b);
    if (!p) continue;
    const r = empire.restaurants[id];
    if (r) {
      const menu = activeRecipes(r);
      const out = menu.filter(d => Object.entries(d.ingredients).some(([ing, qty]) => (r.inventory[ing] ?? 0) < qty)).length;
      if (out > 0) {
        alerts.push({ businessId: id, businessName: p.name, message: `${out} dish${out === 1 ? '' : 'es'} short on ingredients`, section: 'inventory' });
      }
      continue;
    }
    if (b.retail?.store) {
      const fridge = b.retail.store.events.some(e => e.kind === 'fridge' && !e.resolved);
      if (fridge) {
        alerts.push({ businessId: id, businessName: p.name, message: 'Chiller fault needs repair', section: 'operations' });
        continue;
      }
      const status = supermarketShelfStatus(b);
      if (status.order > 0) {
        alerts.push({ businessId: id, businessName: p.name, message: `${status.order} shelf line${status.order === 1 ? '' : 's'} out of stock`, section: 'inventory' });
      }
      continue;
    }
    if (b.lodging) {
      const openIssues = b.lodging.issues.filter(i => !i.resolved).length;
      if (openIssues > 0) {
        alerts.push({ businessId: id, businessName: p.name, message: `${openIssues} open guest/resident request${openIssues === 1 ? '' : 's'}`, section: 'operations' });
      }
    }
  }
  return alerts;
}
