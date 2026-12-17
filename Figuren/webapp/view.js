import {HDRLoader} from 'three/addons/loaders/HDRLoader.js';
import * as T from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
const get=id=>document.getElementById(id);
const views=[
 ['Gesamtwerk',[-156,-216,108],[0,-2,5.4],32],
 ['Käfertaler Straße',[-38,-90,3.2],[-5,-52,8.35],39],
 ['Direktorenvilla',[-30,-70.3,2.35],[-38,-43,6.28],43],
 ['Bierfuhrwerk',[-22.15,-70.88,1.58],[-12.7,-63.38,1.38],29],
 ['Sudhaus',[-31,13,4.4],[-12,38,11.3],57],
 ['Hof & Remise',[24,15,18],[-18,31,3],43],
 ['Draufsicht',[0,-2.1,251],[0,-2,0],37],
 ['Bierkutscher',[-14.59,-67.43,2.52],[-11.89,-63.38,2.358],17.7],
 ['Belegschaft',[-2.48,-53.88,1.49],[-2.88,-49.56,.86],32]
];
const v=([x,y,z])=>new T.Vector3(x,z,-y);
async function main(){
 const scene=new T.Scene(),camera=new T.PerspectiveCamera(32,1,.12,1800);
 const renderer=new T.WebGLRenderer({antialias:true,alpha:true});
 const touch=matchMedia('(pointer:coarse)').matches;
 renderer.setPixelRatio(Math.min(touch?1.5:1.75,devicePixelRatio));
 renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFShadowMap;renderer.shadowMap.autoUpdate=false;
 get('stage').append(renderer.domElement);
 const controls=new OrbitControls(camera,renderer.domElement);
 controls.maxPolarAngle=Math.PI*.493;controls.minDistance=2;controls.maxDistance=1400;
 controls.screenSpacePanning=true;controls.zoomToCursor=true;controls.enableDamping=false;
 const hemi=new T.HemisphereLight(0xfffaf1,0xb7ad9c,.49);
 const sun=new T.DirectionalLight(0xffecd4,3.56);
 sun.position.set(90,118,123);sun.castShadow=true;
 Object.assign(sun.shadow.camera,{left:-101,right:101,top:102,bottom:-99,near:1,far:340});
 sun.shadow.camera.updateProjectionMatrix();sun.shadow.mapSize.setScalar(touch?2048:3072);
 sun.shadow.normalBias=.063;sun.shadow.bias=-.00013;sun.shadow.radius=1.6;
 scene.add(hemi,sun,sun.target);
 const sunlight=sun.position.clone();
 let focused=0;
 function shadowFocus(detail){
  if(detail===focused)return;
  focused=detail;
  const r=detail?13:102;
  sun.target.position.copy(detail===2?v([-2.8,-49.6,1]):detail?v([-13,-63.38,1.42]):new T.Vector3());
  sun.position.copy(sunlight).add(sun.target.position);
  Object.assign(sun.shadow.camera,{left:-r,right:r,top:r,bottom:-r});
  sun.shadow.camera.updateProjectionMatrix();
  sun.shadow.normalBias=detail?.006:.063;sun.shadow.bias=detail?-.000009:-.00013;sun.shadow.radius=detail?2.45:1.6;
  renderer.shadowMap.needsUpdate=true;
 }
 const floor=new T.Mesh(new T.PlaneGeometry(1700,1700),new T.ShadowMaterial({opacity:.16}));
 floor.rotation.x=-Math.PI/2;floor.position.y=-2.3;floor.receiveShadow=true;scene.add(floor);
 const status=get('progress');
 const {parts,bytes:total,sky:skyUrl}=await (await fetch('parts.json')).json();
 let got=0;
 async function download(name){
  const r=await fetch(name);if(!r.ok)throw Error(name+' '+r.status);
  const reader=r.body.getReader(),chunks=[];
  for(;;){const {done,value}=await reader.read();if(done)break;chunks.push(value);got+=value.byteLength;status.value=Math.min(1,got/total);get('mb').textContent=Math.min(99,Math.round(got/total*100))+' % geladen'}
  return new Blob(chunks);
 }
 const skyFile=fetch(skyUrl||'sky.hdr').then(r=>r.arrayBuffer());
 const blobs=await Promise.all(parts.map(download));
 get('mb').textContent='Modell wird aufgebaut …';
 const sky=new HDRLoader().parse(await skyFile);
 const packed=new Blob(blobs),magic=new Uint8Array(await packed.slice(0,2).arrayBuffer());
 const map=new T.DataTexture(sky.data,sky.width,sky.height,T.RGBAFormat,sky.type);
 map.magFilter=map.minFilter=T.LinearFilter;map.flipY=true;map.mapping=T.EquirectangularReflectionMapping;map.colorSpace=T.LinearSRGBColorSpace;map.needsUpdate=true;
 scene.environment=map;scene.environmentIntensity=.29;
 renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1.05;
 const shade=floor.material,ground=new T.MeshStandardMaterial({color:0x6a7051,roughness:.92});
 // The host may already undo the gzip layer in transit. Then the bytes are the GLB itself.
 const buffer=magic[0]===0x1f&&magic[1]===0x8b?await new Response(packed.stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer():await packed.arrayBuffer();
 const gltf=await new GLTFLoader().parseAsync(buffer,'');
 gltf.scene.traverse(o=>{if(o.isMesh){o.castShadow=!o.material.transparent;o.receiveShadow=true;if(o.material.map)o.material.map.anisotropy=Math.min(8,renderer.capabilities.getMaxAnisotropy())}});
 scene.add(gltf.scene);
 // Soft ambient contact at the hooves. The shadow map handles direct sun.
 const contactCanvas=document.createElement('canvas');contactCanvas.width=contactCanvas.height=128;
 const ctx=contactCanvas.getContext('2d'),g=ctx.createRadialGradient(64,64,0,64,64,64);
 g.addColorStop(0,'rgba(24,16,10,.78)');g.addColorStop(.34,'rgba(26,17,12,.54)');g.addColorStop(.64,'rgba(29,21,17,.14)');g.addColorStop(1,'rgba(30,23,20,0)');
 ctx.fillStyle=g;ctx.fillRect(0,0,128,128);
 const shadeMap=new T.CanvasTexture(contactCanvas);
 const contactMat=new T.MeshBasicMaterial({map:shadeMap,transparent:true,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-1,polygonOffsetUnits:-1});
 const hoof=new T.PlaneGeometry(.53,.43);
 gltf.scene.updateMatrixWorld(true);
 gltf.scene.traverse(o=>{
  if(!o.isMesh||!o.material.name.startsWith('Fell'))return;
  const [back,front]=o.material.name.includes('draft')?[-1.04,.37]:o.material.name.includes('percheron')?[-.88,.45]:[-.97,.37];
  for(const x of [back,front])for(const side of [-.224,.224]){
   const shadow=new T.Mesh(hoof,contactMat);
   shadow.position.copy(o.localToWorld(v([x,side,0])));shadow.position.y=.003;
   shadow.quaternion.copy(o.getWorldQuaternion(new T.Quaternion()));shadow.rotateX(-Math.PI/2);scene.add(shadow);
  }
 });
 const road=new T.Mesh(new T.BoxGeometry(600,.08,12),new T.MeshStandardMaterial({color:0x6e6a61}));
 road.position.set(0,-.061,66.95);road.receiveShadow=true;scene.add(road);renderer.shadowMap.needsUpdate=true;
 let current=0,frame=0;
 const paint=()=>{if(!frame)frame=requestAnimationFrame(()=>{frame=0;renderer.render(scene,camera)})};
 function select(i){
  shadowFocus(i===8?2:(i===3||i===7)?1:0);current=i;controls.maxPolarAngle=(i>0&&i!==6)?Math.PI*.61:Math.PI*.493;road.visible=i>0&&i!==6;scene.background=(i>0&&i!==6)?map:null;scene.backgroundIntensity=.88;
  floor.position.y=i>0&&i!==6?-.12:-2.3;floor.material=(i>0&&i!==6)?ground:shade;
  document.body.classList.toggle('detail',i>0&&i!==6);
  const [name,pos,to,fov]=views[i],a=camera.aspect;
  camera.fov=[1,2,3,4,7,8].includes(i)?Math.min(105,2*Math.atan(Math.tan(fov*Math.PI/360)*Math.max(1,1.5/a))*180/Math.PI):fov;camera.updateProjectionMatrix();controls.target.copy(v(to));
  const k=i===0?Math.max(1.02,(a<.8?1.42:1.62)/a):i===6?Math.max(1.28,.88/a):[1,2,3,4,7,8].includes(i)?1:Math.max(1.12,1.46/a);
  camera.position.copy(v(pos)).sub(controls.target).multiplyScalar(k).add(controls.target);
  controls.update();paint();
  document.querySelectorAll('nav button').forEach((b,j)=>b.setAttribute('aria-pressed',j===i));
  get('caption').textContent=name;
  document.querySelectorAll('nav button')[i].scrollIntoView({inline:'center',block:'nearest',behavior:'smooth'});
 }
 views.forEach(([s],i)=>{let b=document.createElement('button');b.textContent=s;b.onclick=()=>select(i);get('views').append(b)});
 function resize(){camera.aspect=innerWidth/innerHeight;renderer.setSize(innerWidth,innerHeight);camera.updateProjectionMatrix();select(current)}
 controls.addEventListener('change',paint);window.addEventListener('resize',resize);
 get('reset').onclick=()=>select(0);
 for(const [id,f] of [['plus',.8],['minus',1.25]])get(id).onclick=()=>{camera.position.sub(controls.target).multiplyScalar(f).add(controls.target);controls.update();paint()};
 window.addEventListener('keydown',e=>{if(get('info').open)return;if(e.key==='Home')select(0);if(+e.key>=1&&+e.key<=9)select(+e.key-1)});
 resize();renderer.render(scene,camera);renderer.shadowMap.needsUpdate=true;paint();get('load').remove();
 renderer.domElement.addEventListener('webglcontextlost',e=>{e.preventDefault();document.body.insertAdjacentHTML('beforeend','<div id="load">Der Grafikspeicher war voll. Bitte die Seite neu laden.</div>')});
}
get('about').onclick=()=>get('info').showModal();
main().catch(e=>{console.error(e);get('load').textContent='3D konnte nicht geladen werden. Bitte in einem aktuellen Browser mit WebGL 2 öffnen.'})
