from pathlib import Path
src=Path('view.js');s=src.read_text().replace("37]\n];","37],\n ['Bierkutscher',[-14.59,-67.43,2.52],[-11.89,-63.38,2.322],16.2]\n];")
s=s.replace("scene.add(hemi,sun);","""scene.add(hemi,sun,sun.target);
 const sunlight=sun.position.clone();
 let focused=false;
 function shadowFocus(detail){
  if(detail===focused)return;
  focused=detail;
  const r=detail?13:102;
  sun.target.position.copy(detail?v([-13,-63.38,1.42]):new T.Vector3());
  sun.position.copy(sunlight).add(sun.target.position);
  Object.assign(sun.shadow.camera,{left:-r,right:r,top:r,bottom:-r});
  sun.shadow.camera.updateProjectionMatrix();
  sun.shadow.normalBias=detail?.006:.063;sun.shadow.bias=detail?-.000009:-.00013;sun.shadow.radius=detail?2.45:1.6;
  renderer.shadowMap.needsUpdate=true;
 }""")
s=s.replace('scene.add(gltf.scene);',"""scene.add(gltf.scene);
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
 });""")
s=s.replace("current=i;controls","shadowFocus(i===3||i===7);current=i;controls").replace("i>0&&i<6","i>0&&i!==6").replace('[1,2,3,4]','[1,2,3,4,7]').replace('+e.key<=7','+e.key<=8')
src.write_text(s)
