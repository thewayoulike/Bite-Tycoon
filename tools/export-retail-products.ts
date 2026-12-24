// Writes the product range for tools/build-interior-items.py, so every product gets its own pack.
import {writeFileSync,mkdirSync} from 'node:fs';
import {RETAIL_PRODUCTS} from '../src/empire/retail';
mkdirSync('artifacts/interiors',{recursive:true});
writeFileSync('artifacts/interiors/products.json',JSON.stringify(RETAIL_PRODUCTS.map(p=>({id:p.id,name:p.name,category:p.category,color:p.color,form:p.form??'box'})),null,1));
console.log(RETAIL_PRODUCTS.length+' products');
