import {NodeIO} from '@gltf-transform/core';
import {ALL_EXTENSIONS} from '@gltf-transform/extensions';
import {meshopt,prune,dedup,weld} from '@gltf-transform/functions';
import {MeshoptEncoder} from 'meshoptimizer';
import sharp from 'sharp';
await MeshoptEncoder.ready;
const io=new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({'meshopt.encoder':MeshoptEncoder});
const file='../Edition/Eichbaum_1927_Edition.glb';
const d=await io.read(file);
const tints={Tor:[.13,.41,.35],Flasche:[.097,.255,.24],Holz:[.46,.35,.3],Granit:[.83,.82,.8],Schiefer:[.54,.65,.79],Ocker:[.89,.99,1],Brett:[.69,.65,.59],Gras:[.24,.48,.12]};
for (let m of d.getRoot().listMaterials()) {
 let v=tints[m.getName()];if(v)m.setBaseColorFactor([...v,1]);
 if(/^(Werkmeister|Kontor|Brauer • Hemd)/.test(m.getName()))m.setBaseColorFactor(m.getName().startsWith("Brauer")?[.87,.746,.627,1]:[.82,.686,.565,1]);
 if(['Braun','Fuchs','Falbe','Leder'].includes(m.getName()))m.setRoughnessFactor(.73)
}
for (const mesh of d.getRoot().listMeshes())for(const p of mesh.listPrimitives()){
 const m=p.getMaterial();if(m&&!m.getNormalTexture())p.setAttribute('TANGENT',null);
 if(m&&!m.getBaseColorTexture()&&!m.getNormalTexture())p.setAttribute('TEXCOORD_0',null)
}
for (const t of d.getRoot().listTextures()){
 const img=await sharp(t.getImage()).jpeg({quality:91,chromaSubsampling:'4:4:4'}).toBuffer();t.setImage(img).setMimeType('image/jpeg');
}
await d.transform(prune(),dedup(),weld());await io.write('release.glb',d);
await d.transform(meshopt({encoder:MeshoptEncoder,level:'medium',quantizePosition:16,quantizeTexcoord:16,quantizeNormal:12}));
await io.write('web.glb',d)
