from pathlib import Path
src=Path('../work/view.js').read_text()
src="""import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {HDRLoader} from 'three/addons/loaders/HDRLoader.js';
"""+src
src=src.replace('[-21,-70,3.15],[-12.2,-63.38,1.7],30','[-20,-71.55,1.65],[-12.6,-63.38,1.53],28').replace('[-65,-142,39],[-10,-38,11],28','[-38,-90,3.2],[-5,-52,10.05],36').replace('[-36,13,10],[-13,38,11.2],46','[-31,12,2.83],[-12,38,11.35],50')
src=src.replace("const gltf=await new GLTFLoader().parseAsync","const gltf=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync").replace("const bytes=Uint8Array.from(atob(get('data').textContent),c=>c.charCodeAt(0));","""const decode=id=>{let s=atob(get(id).textContent);const b=new Uint8Array(s.length);for(let i=0;i<b.length;i++)b[i]=s.charCodeAt(i);get(id).remove();return b};
 const sky=new HDRLoader().parse(decode('hdr').buffer);
 const map=new T.DataTexture(sky.data,sky.width,sky.height,T.RGBAFormat,sky.type);
 map.flipY=true;map.mapping=T.EquirectangularReflectionMapping;map.colorSpace=T.LinearSRGBColorSpace;map.needsUpdate=true;
 scene.environment=map;scene.environmentIntensity=.65;
 renderer.toneMapping=T.AgXToneMapping;renderer.toneMappingExposure=1.28;
 const bytes=decode('data');""")
src=src.replace('0xfffaf1,0xcac1b2,1.85','0xfffaf1,0xb7ad9c,.48').replace('0xffedd2,2.52','0xffebce,3.28').replace('65,132,107','110,107,84')
src=src.replace("current=i;document.body", """current=i;scene.background=(i>0&&i<6)?map:null;scene.backgroundIntensity=.88;
  floor.material=(i>0&&i<6)?ground:shade;
  document.body""")
src=src.replace('const bytes=decode',"""const shade=floor.material,ground=new T.MeshStandardMaterial({color:0x6a7051,roughness:.92});
 const bytes=decode""")
src=src.replace('scene.add(gltf.scene);',"""scene.add(gltf.scene);
 const road=new T.Mesh(new T.BoxGeometry(600,.08,12),gltf.scene.getObjectByName('NoSuch')?.material||new T.MeshStandardMaterial({color:0x6e6a61}));
 road.position.set(0,-.061,66.95);road.receiveShadow=true;scene.add(road);""").replace("gltf.scene.getObjectByName('NoSuch')?.material||","")
src=src.replace("current=i;scene.background","current=i;road.visible=i>0&&i<6;scene.background")
src=src.replace("resize();renderer.render","resize();renderer.render")
Path('view.js').write_text(src)
html=Path('../work/view.html').read_text().replace('MANNHEIM &nbsp;', 'MANNHEIM &nbsp;').replace('<script id="data"', '<script id="hdr" type="application/octet-stream">__HDR__</script><script id="data"')
html=html.replace('</a></p><form','</a></p><p>CC0-Materialien und Tageslicht von Poly Haven, Kaltblüter von Mint. Die Umgebung und die Dampffahnen sind der Blender-Fassung vorbehalten.</p><form')
Path('view.html').write_text(html)
pack=Path('../work/pack.cjs').read_text().replace("require('esbuild')","require('../work/node_modules/esbuild')").replace("buildSync({","buildSync({nodePaths:['../work/node_modules'],").replace("../Eichbaum_1927.glb","web.glb").replace("../Eichbaum_1927.html","../Realismus/Eichbaum_1927_Real.html").replace("readFileSync('node_modules/three/LICENSE'", "readFileSync('../work/node_modules/three/LICENSE'").replace("html=html.replace('</body>'","html=html.replace('__HDR__',fs.readFileSync('sky.hdr').toString('base64')).replace('</body>'").replace("+' --></body>'", "+fs.readFileSync('node_modules/meshoptimizer/LICENSE.md','utf8')+' --></body>'")
Path('pack.cjs').write_text(pack)
test=Path('../work/test.cjs').read_text().replace("require('playwright')","require('../work/node_modules/playwright')").replace('../Eichbaum_1927.html','../Realismus/Eichbaum_1927_Real.html').replace('25000','60000').replace('[1,4,5,6,7,3,2]','[4,1,2,5,6,3,7]')
Path('test.cjs').write_text(test)
