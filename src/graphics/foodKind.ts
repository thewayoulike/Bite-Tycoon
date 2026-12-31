import { RECIPES } from '../data/recipes';
import {restaurantCatalog,RESTAURANT_TYPES} from '../data/restaurantCatalogs';

export type FoodKind = 'burger'|'pizza'|'fries'|'hotdog'|'sushi'|'salad'|'steak'|'chicken'|'sandwich'|'bowl'|'coffee'|'drink';
const recipes = new Map([...RECIPES,...RESTAURANT_TYPES.flatMap(t=>restaurantCatalog(t.id).recipes)].map(recipe=>[recipe.id,recipe]));
export function getFoodKind(recipeId: string): FoodKind {
  const name = `${recipeId} ${recipes.get(recipeId)?.name ?? ''}`.toLowerCase();
  if (/burger/.test(name)) return 'burger';
  if (/pizza/.test(name)) return 'pizza';
  if (/fries/.test(name)) return 'fries';
  if (/hotdog|hot dog/.test(name)) return 'hotdog';
  if (/sushi/.test(name)) return 'sushi';
  if (/coffee|espresso|cappuccino|latte|flat white|mocha|affogato/.test(name)) return 'coffee';
  if (/juice|soda|milkshake|lemonade|cola|cooler|slush|spritzer|\btea\b/.test(name)) return 'drink';
  if (/salad/.test(name)) return 'salad';
  if (/sandwich|wrap|bread/.test(name)) return 'sandwich';
  if (/bucket|chicken bites|tempura/.test(name)) return 'chicken';
  if (/wagyu|steak|surf.turf/.test(name) && !/pasta|bowl/.test(name)) return 'steak';
  return 'bowl';
}
