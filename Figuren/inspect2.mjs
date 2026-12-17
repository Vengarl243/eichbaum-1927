import {NodeIO} from '@gltf-transform/core';
import {ALL_EXTENSIONS} from '@gltf-transform/extensions';
const io=new NodeIO().registerExtensions(ALL_EXTENSIONS);
const d=await io.read('release.glb');
const per=new Map();
for(const n of d.getRoot().listNodes()){const m=n.getMesh();if(!m)continue;let t=0,b=0;for(const p of m.listPrimitives()){const i=p.getIndices();t+=(i?i.getCount():p.getAttribute('POSITION').getCount())/3;for(const a of p.listAttributes())b+=a.getArray().byteLength}
 const k=m.getName();const e=per.get(k)||{t:0,b:b,c:0,ext:n.listExtensions().map(x=>x.extensionName).join()};e.t+=t;e.c++;per.set(k,e)}
[...per].sort((a,b)=>b[1].t-a[1].t).slice(0,30).forEach(([k,e])=>console.log(Math.round(e.t),'tris',e.c+'x',(e.b/1e6).toFixed(1)+'MB',k,e.ext));
console.log('extensions used',d.getRoot().listExtensionsUsed().map(e=>e.extensionName));
