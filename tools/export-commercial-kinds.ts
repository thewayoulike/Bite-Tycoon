/** What each developed commercial site is in the game, so its building can look the part.
 *  Run: npx tsx tools/export-commercial-kinds.ts */
import {mkdirSync,writeFileSync} from 'node:fs';
import {LAND_PLOTS} from '../src/empire/propertyMarket';
import {citySceneryBusiness,commercialBuildingKind} from '../src/graphics/commercialBuildingProfiles';
const rows=LAND_PLOTS.filter(p=>!p.vacant).map(p=>`${p.id} ${citySceneryBusiness(p.id)?(['office','cafe'].includes(citySceneryBusiness(p.id)!.category)?citySceneryBusiness(p.id)!.category:'shop'):commercialBuildingKind(p.id)}`);
mkdirSync('artifacts/city-look',{recursive:true});writeFileSync('artifacts/city-look/commercial-kinds.txt',rows.join('\n'));
console.log(`${rows.length} sites`);
