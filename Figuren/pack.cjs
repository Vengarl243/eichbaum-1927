const fs=require('node:fs'),z=require('node:zlib');
const js=require('../work/node_modules/esbuild').buildSync({nodePaths:['../work/node_modules'],entryPoints:['view.js'],bundle:true,format:'iife',minify:true,write:false,legalComments:'inline'}).outputFiles[0].text;
let html=fs.readFileSync('view.html','utf8').replace('PAYLOAD',z.gzipSync(fs.readFileSync('web.glb'),{level:6}).toString('base64')).replace('__APP__',()=>js.replace(/<\/script/gi,'<\\/script'));
html=html.replace('__HDR__',fs.readFileSync('sky.hdr').toString('base64')).replace('</body>','<!-- '+fs.readFileSync('../work/node_modules/three/LICENSE','utf8')+fs.readFileSync('node_modules/meshoptimizer/LICENSE.md','utf8')+' --></body>');
fs.writeFileSync('../Edition/Eichbaum_1927_Edition.html',html)
