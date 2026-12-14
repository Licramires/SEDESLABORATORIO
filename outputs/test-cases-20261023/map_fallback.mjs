import {readFile,writeFile} from 'node:fs/promises';
import assert from 'node:assert/strict';
const rows=[];
for(const [name,file,id] of [['directorio','Index.cshtml','public-map'],['ficha','Detalle.cshtml','detail-map']]){
 const source=await readFile(new URL('../../publico/Views/Publico/'+file,import.meta.url),'utf8');
 const scripts=[...source.matchAll(/<script\b[^>]*>([\s\S]*?)<\/script>/g)].map(m=>m[1]);
 const script=scripts.find(x=>x.includes("typeof L"));
 assert.ok(script,'Bloque de mapa publicado '+file);
 assert.match(script,/typeof L === 'undefined'/);
 assert.match(script,/Mapa no disponible/i);
 rows.push({page:name,script:file,passed:true,message:'Fallback estático sin ejecución dinámica del contenido de la vista'});
}
await writeFile(new URL('PUB-EXT-08-fallback.json',import.meta.url),JSON.stringify({method:'Comprobación estática del guard de proveedor ausente; no simula un bloqueo CDN del navegador',checks:rows},null,2));
console.log(JSON.stringify(rows));
