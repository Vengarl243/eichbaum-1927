import {NodeIO} from '@gltf-transform/core';
import {ALL_EXTENSIONS} from '@gltf-transform/extensions';
import {prune,dedup,weld,simplifyPrimitive,textureCompress,quantize} from '@gltf-transform/functions';
import {MeshoptSimplifier} from 'meshoptimizer';
import sharp from 'sharp';
import {gzipSync} from 'node:zlib';
import fs from 'node:fs';
await MeshoptSimplifier.ready;
const io=new NodeIO().registerExtensions(ALL_EXTENSIONS);
const d=await io.read('release.glb');
// Same material tints as the desktop viewer build
const tints={Tor:[.13,.41,.35],Flasche:[.097,.255,.24],Holz:[.46,.35,.3],Granit:[.83,.82,.8],Schiefer:[.54,.65,.79],Ocker:[.89,.99,1],Brett:[.69,.65,.59],Gras:[.24,.48,.12]};
for(const m of d.getRoot().listMaterials()){const v=tints[m.getName()];if(v)m.setBaseColorFactor([...v,1])}
const ratios={'Äste und Stamm':.09,'Eichenfässer':.35,'27 • Villengarten':.45,'Blattwerk':.6};
for(const mesh of d.getRoot().listMeshes()){
 const r=ratios[mesh.getName()];if(!r)continue;
 for(const p of mesh.listPrimitives()){
  const before=p.getIndices()?.getCount()/3;
  if(mesh.getName()==='Äste und Stamm'||(mesh.getName()==='27 • Villengarten'&&before>30000)){
   const pos=p.getAttribute('POSITION').getArray(),idx=new Uint32Array(p.getIndices().getArray());
   const [out]=MeshoptSimplifier.simplifySloppy(idx,pos,3,null,Math.floor(idx.length*(mesh.getName()==='Äste und Stamm'?.1:.5)/3)*3,.05);
   p.getIndices().setArray(out);
  } else {await weld()(d);simplifyPrimitive(p,{simplifier:MeshoptSimplifier,ratio:r,error:.02,lockBorder:false});}
  console.log(mesh.getName(),before,'->',p.getIndices()?.getCount()/3);
 }
}
await d.transform(prune(),dedup(),
 textureCompress({encoder:sharp,targetFormat:'webp',resize:[1024,1024],quality:80}),
 quantize({quantizePosition:16,quantizeNormal:10,quantizeTexcoord:14}));
const glb=await io.writeBinary(d);
fs.writeFileSync('phone.glb',glb);
const gz=gzipSync(glb,{level:9});
console.log('glb',(glb.byteLength/1e6).toFixed(1),'MB gz',(gz.byteLength/1e6).toFixed(1),'MB');
fs.mkdirSync('../docs',{recursive:true});
for(const f of fs.readdirSync('../docs'))if(f.startsWith('model'))fs.rmSync('../docs/'+f);
const size=24*1024*1024,parts=[];
for(let i=0;i*size<gz.byteLength;i++){const n='model-'+(i+1)+'.bin';fs.writeFileSync('../docs/'+n,gz.subarray(i*size,(i+1)*size));parts.push(n)}
fs.writeFileSync('../docs/parts.json',JSON.stringify({parts,bytes:gz.byteLength}));
console.log(parts);
// Single self-contained GLB with meshopt geometry compression, for hosts that serve .glb files
import {meshopt} from '@gltf-transform/functions';
import {MeshoptEncoder} from 'meshoptimizer';
await MeshoptEncoder.ready;
const io2=new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({'meshopt.encoder':MeshoptEncoder});
await d.transform(meshopt({encoder:MeshoptEncoder,level:'medium'}));
const mglb=await io2.writeBinary(d);
fs.writeFileSync('../Claude/eichbaum.glb',mglb);
console.log('meshopt glb',(mglb.byteLength/1e6).toFixed(1),'MB, gz',(gzipSync(mglb).byteLength/1e6).toFixed(1));
