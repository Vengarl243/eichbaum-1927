// Split the phone model into small geometry-only GLBs plus shared WebP textures.
import {NodeIO} from '@gltf-transform/core';
import {ALL_EXTENSIONS} from '@gltf-transform/extensions';
import {prune,meshopt,cloneDocument} from '@gltf-transform/functions';
import {MeshoptEncoder} from 'meshoptimizer';
import fs from 'node:fs';
await MeshoptEncoder.ready;
const io=new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({'meshopt.encoder':MeshoptEncoder});
const OUT='../Claude/';fs.rmSync(OUT+'tex',{recursive:true,force:true});fs.mkdirSync(OUT+'tex');
const base=await io.read('phone.glb');
base.getRoot().listTextures().forEach((t,i)=>{if(t.getMimeType()!=='image/webp')throw Error('not webp '+t.getName());t.setURI('tex/'+i+'.webp')});
// Bytes per top-level node, to balance the pieces
const scene=base.getRoot().getDefaultScene(),tops=scene.listChildren();
const weight=n=>{let b=0;n.traverse(c=>{const m=c.getMesh();if(m)for(const p of m.listPrimitives()){for(const a of p.listAttributes())b+=a.getArray().byteLength;b+=p.getIndices()?.getArray().byteLength||0}});return b};
const items=tops.map((n,i)=>({i,w:weight(n),name:n.getName()})).sort((a,b)=>b.w-a.w);
const N=Number(process.argv[2]||6),bins=Array.from({length:N},()=>({w:0,idx:[]}));
for(const it of items){const b=bins.reduce((a,c)=>c.w<a.w?c:a);b.w+=it.w;b.idx.push(it.i)}
const written=new Set(),parts=[];
for(const [k,group] of bins.entries()){
 const d=cloneDocument(base),keep=new Set(group.idx),sc=d.getRoot().getDefaultScene();
 sc.listChildren().forEach((n,i)=>{if(!keep.has(i))n.dispose()});
 await d.transform(prune(),meshopt({encoder:MeshoptEncoder,level:'medium'}));
 const {json,resources}=await io.writeJSON(d,{format:'gltf'});
 // Textures go out as their own WebP files, shared by all pieces
 for(const im of json.images||[]){if(!written.has(im.uri)){fs.writeFileSync(OUT+im.uri,resources[im.uri]);written.add(im.uri)}}
 // One data buffer -> GLB BIN chunk (must be buffer 0 and have no uri)
 const data=json.buffers.map((b,i)=>b.uri?i:-1).filter(i=>i>=0);if(data.length!==1)throw Error('buffers '+JSON.stringify(json.buffers));
 const di=data[0];
 if(di!==0){const swap=i=>i===di?0:i===0?di:i;[json.buffers[0],json.buffers[di]]=[json.buffers[di],json.buffers[0]];for(const bv of json.bufferViews){bv.buffer=swap(bv.buffer);const e=bv.extensions?.EXT_meshopt_compression;if(e)e.buffer=swap(e.buffer)}}
 const bin=Buffer.from(resources[json.buffers[0].uri]);delete json.buffers[0].uri;
 const pad=(b,c)=>Buffer.concat([b,Buffer.alloc((4-b.length%4)%4,c)]);
 const J=pad(Buffer.from(JSON.stringify(json)),0x20),B=pad(bin,0);
 const h=Buffer.alloc(12);h.writeUInt32LE(0x46546c67,0);h.writeUInt32LE(2,4);h.writeUInt32LE(12+8+J.length+8+B.length,8);
 const ch=(t,b)=>{const x=Buffer.alloc(8);x.writeUInt32LE(b.length,0);x.writeUInt32LE(t,4);return Buffer.concat([x,b])};
 const glb=Buffer.concat([h,ch(0x4E4F534A,J),ch(0x004E4942,B)]);
 const name='piece-'+(k+1)+'.glb';fs.writeFileSync(OUT+name,glb);parts.push([name,glb.length]);
 console.log(name,(glb.length/1e6).toFixed(1)+'MB',"nodes",keep.size);
}
fs.writeFileSync(OUT+'pieces.json',JSON.stringify(parts));
const tex=[...written].reduce((s,u)=>s+fs.statSync(OUT+u).size,0);console.log('textures',written.size,(tex/1e6).toFixed(1)+'MB');
