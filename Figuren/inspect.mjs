import {NodeIO} from '@gltf-transform/core';
import {ALL_EXTENSIONS} from '@gltf-transform/extensions';
import {MeshoptDecoder} from 'meshoptimizer';
import sharp from 'sharp';
await MeshoptDecoder.ready;
const io=new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({'meshopt.decoder':MeshoptDecoder});
const d=await io.read('release.glb');
let tex=0,rows=[];
for(const t of d.getRoot().listTextures()){const m=await sharp(t.getImage()).metadata();tex+=t.getImage().byteLength;rows.push([t.getImage().byteLength,m.width+'x'+m.height,t.getName()])}
rows.sort((a,b)=>b[0]-a[0]);console.log('textures',rows.length,(tex/1e6).toFixed(1)+'MB');rows.slice(0,25).forEach(r=>console.log(r.join('  ')));
let tris=0,verts=0;for(const n of d.getRoot().listNodes()){const m=n.getMesh();if(!m)continue;for(const p of m.listPrimitives()){const i=p.getIndices();tris+=(i?i.getCount():p.getAttribute('POSITION').getCount())/3}}
console.log('meshes',d.getRoot().listMeshes().length,'nodes',d.getRoot().listNodes().length,'drawn tris',tris);
