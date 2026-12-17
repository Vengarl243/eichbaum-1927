const fs=require('node:fs'),z=require('node:zlib');
const js=require('esbuild').buildSync({entryPoints:['view.js'],bundle:true,format:'iife',minify:true,write:false,legalComments:'inline'}).outputFiles[0].text;
let html=fs.readFileSync('view.html','utf8').replace('PAYLOAD',z.gzipSync(fs.readFileSync('../Eichbaum_1927.glb'),{level:6}).toString('base64')).replace('__APP__',()=>js.replace(/<\/script/gi,'<\\/script'));
html=html.replace('</body>','<!-- '+fs.readFileSync('node_modules/three/LICENSE','utf8')+' --></body>');
fs.writeFileSync('../Eichbaum_1927.html',html)
