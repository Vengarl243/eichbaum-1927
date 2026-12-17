# Sparse leaf clusters follow the measured canopy of tree_small_02.
import json
group('28 • Laubbäume')
folder=D/'tree_small_02';src=json.loads((folder/'tree_small_02.gltf').read_text())
raw=(folder/'tree_small_02.bin').read_bytes()
def acc(i):
 a=src['accessors'][i];buf=src['bufferViews'][a['bufferView']]
 return np.frombuffer(raw,{5126:'f',5125:'I',5123:'H'}[a['componentType']],count=a['count']*(3 if a['type']=='VEC3' else 1),offset=buf.get('byteOffset',0)+a.get('byteOffset',0))
def meshdata(idx):
 p=src['meshes'][0]['primitives'][idx]
 v=acc(p['attributes']['POSITION']).reshape(-1,3)[:,[0,2,1]];v[:,1]*=-1
 return v,acc(p['indices']).reshape(-1,3)
v,f=meshdata(2);add('Leder',v.tolist(),f.tolist())
v,f=meshdata(0);add('Holz',v.tolist(),f.tolist())
flush('Äste und Stamm')
trunk=coll.objects[-1]
v,f=meshdata(1)
def leaves(num,scale):
 for p in v[np.random.default_rng(42).integers(0,len(v),num)].tolist():
  x,y,z=p;a=U(0,6.28);l=U(.6,1.3)*scale;w=l*.5
  ax=l*cos(a);ay=l*sin(a);nz=l*U(-.9,1.2)
  k=R.choice([1,1,2,3,4,4,5,5,6])
  add('Laub'+str(k),[(x-ax,y-ay,z-nz),(x-ay*.52,y+ax*.52,z+w*.33),(x+ax,y+ay,z+nz),(x+ay*.52,y-ax*.52,z-w*.7)],[(0,1,2),(2,3,0)])
 flush('Blattwerk')
 return coll.objects[-1]
canopy=leaves(8700,.118)
def populate(template,sites,collection):
 for x,y,h,rot in sites:
  o=template.copy();collection.objects.link(o);o.location=(x,y,.0);o.rotation_euler.z=rot;o.scale=(h/4.55,h/4.55,h/4.55)
for k,c in enumerate(['334223','4d5e22','646f29','273819','4d6029','738437']):
 mat=mats['Laub'+str(k+1)];mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=rgb(c)
for o in [trunk,canopy]:
 populate(o,plants,coll);coll.objects.unlink(o)
group('29 • Straßenraum')
for x in [-59,-36,3,34,59]:
 local(x,-71.45)
 cyl('Eisen',0,0,.1,.152,7.23,.071)
 for z in [1.01,5.7,6.63,7.12]:cyl('Zink',0,0,z,.135,.13)
 rod('Eisen',(0,0,6.36),(0,7.77,6.34),.043)
 rod('Eisen',(0,0,7.12),(0,6.95,6.34),.024)
 for y in [3.7,7.12]:
  cyl('Kalk',0,y,6,.062,.36);cyl('Eisen',0,y,6.09,.12,.064)
for y in [-67.75,-64.33]:
 for a,b in zip([-61,-59,-36,3,34,59],[-59,-36,3,34,59,61]):
  for i in range(10):rod('Reif',(a+(b-a)*i/10,y,6-.085*sin(i*pi/10)),(a+(b-a)*(i+1)/10,y,6-.085*sin((i+1)*pi/10)),.016,n=5)
local()
for x in range(-57,60,8):
 for j in range(12):box('Eisen',x+j*.046,-61.34,.005,.028,.37,.025)
for i in range(1560):
 x=U(-60,60);y=R.choice([-61.18,-70.83,-57.86])+U(-.22,.22)
 if U(0,1)<.27:y+=U(-1.2,1.2)
 z=.16 if y> -61 or y< -71 else .021
 l=U(.028,.073);add(R.choice(['Holz','Laub4','Brett','Laub5']),[(x-l,y,z),(x,y-l*.59,z+.012),(x+l,y+.037,z+.01),(x,y+l*.54,z+.012)],[(0,1,2),(0,2,3)])
flush('Fahrdraht, Rinnsteine und Laub')
# glTF accepts a texture with a constant multiplier. Set these constants on export below.
tints={'Tor':(.13,.41,.35),'Flasche':(.097,.255,.24),'Holz':(.46,.35,.3),'Kalk':(1.48,1.49,1.52),'Creme':(1.63,1.63,1.62),'Sand':(1.26,1.55,1.8),'Granit':(.83,.82,.8),'Schiefer':(.54,.65,.79),'Ocker':(.89,.99,1.1),'Brett':(.69,.65,.59)}
if 'export' in sys.argv:
 import bmesh
 for me in {o.data for o in sc.objects if o.type=='MESH'}:
  if not any(len(f.vertices)>4 for f in me.polygons):continue
  bm=bmesh.new();bm.from_mesh(me);bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4]);bm.to_mesh(me);bm.free();me.update()
 bpy.ops.export_scene.gltf(filepath=str(OUT/'Eichbaum_1927_Real.glb'),export_format='GLB',export_animations=False,export_tangents=True,export_image_format='AUTO',export_cameras=False,export_lights=False)
# Full canopy in Cycles only. Instanced geometry keeps the larger scene economical.
proxy=canopy.data
for obj in list(bpy.data.objects):
 if obj.type=='MESH' and obj.data==proxy:bpy.data.objects.remove(obj,do_unlink=True)
coll=bpy.data.collections['28 • Laubbäume'];local()
canopy=leaves(66000,.048)
populate(canopy,plants,coll);coll.objects.unlink(canopy)
del raw,v,f
# Low-rise street silhouettes and a belt of trees beyond the modeled site.
group('30 • Kulisse außerhalb des Werks')
env=coll
box('Gras',0,0,-.17,2000,2000,.29)
for y in [72,99,151,186,222]:
 box('Strasse',0,y,-.021,850,8,.029)
 for a in [-1,1]:box('Granit',0,y+a*5.2,.012,850,2.4,.046)
for x in range(-260,261,53):
 if abs(x)>113:box('Strasse',x,12,-.019,8,340,.027)
for i in [-1,1]:
 for j in range(5):box('Gras',i*(85+14*j),9,-.055,13.7,125,.117)
box('Gras',0,-110,-.064,480,73,.136)
rng=random.Random(44)
for j in range(25000):
 x=rng.uniform(-47,30);y=rng.uniform(-90,-73.25)
 if abs(y+78)<1.33 or abs((x+9)%18-9)<1.01:continue
 if math.sin(x*1.35)*math.sin(y*1.98)+rng.random()<.23:continue
 h=rng.uniform(.058,.22);color=rng.choice(['Laub1','Laub2','Laub4','Laub5','Laub6'])
 for i in range(5):
  xx=x+rng.uniform(-.08,.08);yy=y+rng.uniform(-.08,.08)
  add(color,[(xx-.013,yy,.005),(xx+.013,yy+.005,.005),(xx+rng.uniform(-.08,.075),yy+rng.uniform(-.1,.07),h*rng.uniform(.66,1.3))],[(0,1,2)])
flush('Gräser an der Straße')
for i in range(-12,13):
 box('Kies',i*18,-99,.014,1.92,50,.02)
box('Granit',0,-78,.013,460,2.63,.02)
for a in [-1,1]:
 box('Strasse',a*186.45,-66.95,-.14,250,12.1,.28)
 for y in [-59.4,-72]:box('Granit',a*186.45,y,.05,250,2.1,.1)
 box('Strasse',a*68,4,-.14,13,129,.28)
for y in [-67.75,-64.33]:rod('Reif',(-350,y,6),(350,y,6),.017,n=5)
back=[]
for i in range(54):
 x=-237+9*i;back.append((x,U(78,93),U(8,19),U(0,6)))
 if abs(x)>76:back.append((x,U(-55,-46),U(8.5,16),U(0,6)))
 for a in [-1,1]:
  if i%3==0:back.append((a*U(77,88),-51+2.6*i,U(7,15),U(0,6)))
for x in range(-210,211,8):
 if abs(x)>55:back.append((x,U(-97,-83),U(8,18),U(0,6)))
for i in range(158):
 x=U(-250,250);y=U(135,269)
 if i%2==0:x=R.choice([1,-1])*U(90,109);y=U(-45,90)
 back.append((x,y,U(10,24),U(0,6.28)))
for i in range(32):
 x=U(-128,128)
 if not -49<x<17:back.append((x,U(-96,-80),U(8,17),U(0,6.28)))
back.extend([(-53,-81,14,2),(-4,-82,11,.16),(23,-89,17,4.2),(35,-82,14,2.1),(60,-82,18,4)])
for o in [trunk,canopy]:populate(o,back,env)
for i in range(160):
 if i<32:x=-340+i*22;y=U(115,120)
 elif i>=80:x=-218+(i-80)%20*22;y=135+((i-80)//20)*34+U(-3,3)
 elif i<64:x=R.choice([-1,1])*U(108,158);y=-50+(i-32)%16*25
 else:x=R.choice([-1,1])*U(90,255);y=U(-139,-115)
 local(x,y);h=U(11,24);w=U(14,22);m=R.choice(['Brand','Kalk','Ocker','Klinker','Lehm'])
 box(m,0,0,h/2,w,14,h);hip(R.choice(['Schiefer','Biberschwanz','Zinnober']),0,0,h,w+.58,14.4,4.2,3,7.2)
 for sign in (-1,1):
  for j in range(1,int(h/3.3)+1):
   for k in range(6):box(R.choice(['Glas','Schimmer','Dunkel']),w*(k-2.5)/6,7.025*sign,j*3.23-1.42,1.53,.1,2.27)
   for k in range(4):box('Glas',sign*(w/2+.033),k*3.35-5,j*3.23-1.42,.09,1.48,2.28)
 box('Klinker',-3,1,h+3,.98,1.25,5.45)
flush('Stadtrand • freie Ergänzung')
# Glazing, weather and variation in the hand-fired brick and plaster.
for name,mat in mats.items():
 nt=mat.node_tree;link=nt.links.new;bs=nt.nodes.get('Principled BSDF')
 def node(kind,x,y):
  o=nt.nodes.new('ShaderNode'+kind);o.location=(x,y);return o
 if name in mapping or name in ('Zink','Kupfer','Eisen','Fuchs','Braun','Falbe','Blau','Leder','Haut','Blech','Reif','Schwarz'):
  col=bs.inputs['Base Color'];base=col.links[0].from_socket if col.is_linked else None
  pos=node('NewGeometry',-1450,900);noise=node('TexNoise',-1150,940)
  link(pos.outputs['Position'],noise.inputs[0]);noise.inputs['Scale'].default_value=.3 if base else 2.4;noise.inputs['Detail'].default_value=7
  ramp=node('ValToRGB',-880,890);link(noise.outputs[0],ramp.inputs[0]);t=tints.get(name,(1,1,1))
  for el,f,q in zip(ramp.color_ramp.elements,[.29,.68],[.5,1.25]):
   el.position=f;el.color=(*[x*q for x in t],1)
  mix=node('MixRGB',-535,740);mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1
  if base:link(base,mix.inputs[1])
  else:mix.inputs[1].default_value=col.default_value
  link(ramp.outputs[0],mix.inputs[2]);link(mix.outputs[0],col)
  if name=='Gras':
   tint=node('MixRGB',-300,790);tint.blend_type='MULTIPLY';tint.inputs[0].default_value=1;tint.inputs[2].default_value=(.24,.48,.12,1);link(mix.outputs[0],tint.inputs[1]);link(tint.outputs[0],col)
  if name in ['Tor','Flasche','Brett','Eiche','Holz']:
   bs.inputs['Coat Weight'].default_value=.11
  if not base:
   fine=node('TexNoise',-860,-520);link(pos.outputs[0],fine.inputs[0]);fine.inputs['Scale'].default_value=120;fine.inputs['Detail'].default_value=4
   bump=node('Bump',-430,-390);bump.inputs['Distance'].default_value=.0014;bump.inputs['Strength'].default_value=.38
   link(fine.outputs[0],bump.inputs['Height']);link(bump.outputs[0],bs.inputs['Normal'])
  if name in ['Tor','Flasche','Brett']:
   bs.inputs['Coat Weight'].default_value=.28
  if name in ['Fuchs','Braun','Schwarz','Falbe','Leder']:bs.inputs['Roughness'].default_value=.71;bs.inputs['Sheen Weight'].default_value=.075
 if name in ['Glas','Schimmer','Himmel','Dunkel']:
  bs.inputs['Coat Weight'].default_value=.62;bs.inputs['Coat Roughness'].default_value=.087
  geo=node('NewGeometry',-900,120);tex=node('TexNoise',-665,110);tex.inputs['Scale'].default_value=2.7;tex.inputs['Detail'].default_value=2
  link(geo.outputs['Position'],tex.inputs['Vector']);bump=node('Bump',-415,80);bump.inputs['Distance'].default_value=.009
  link(tex.outputs[0],bump.inputs['Height']);link(bump.outputs[0],bs.inputs['Normal'])
# Round exposed trim, timber and cart edges with a small physical bevel.
for ob in bpy.data.objects:
 if ob.type!='MESH' or len(ob.data.polygons)>46000 or not ob.users_collection:continue
 if ob.users_collection[0].name[:2] in ['28','30','29','27'] or 'Pferdekörper' in ob.name:continue
 if len(ob.data.polygons)<80:continue
 b=ob.modifiers.new('Kantenlicht','BEVEL');b.width=.011 if 'Bierfuhrwerk' not in ob.name else .0045;b.segments=2;b.limit_method='ANGLE';b.angle_limit=.8;b.harden_normals=True
# A drifting plume is a density field, separate from the masonry.
group('31 • Dampf über dem Werk')
for ii,(x,y,z) in enumerate([(13,-36,47.58),(-25,55,46)]):
 plume=bpy.data.materials.new('Wasserdampf '+str(ii));plume.use_nodes=True;nt=plume.node_tree;link=nt.links.new
 nt.nodes.remove(nt.nodes.get('Principled BSDF'))
 def mathnode(op,a,b):
  t=nt.nodes.new('ShaderNodeMath');t.operation=op
  for i,q in enumerate([a,b]):
   if isinstance(q,(float,int)):t.inputs[i].default_value=q
   else:link(q,t.inputs[i])
  return t.outputs[0]
 coord=nt.nodes.new('ShaderNodeTexCoord').outputs['Generated']
 sep=nt.nodes.new('ShaderNodeSeparateXYZ');link(coord,sep.inputs[0]);X,Y,Z=sep.outputs
 addn=lambda a,b:mathnode('ADD',a,b)
 mul=lambda a,b:mathnode('MULTIPLY',a,b)
 sq=lambda a:mul(a,a)
 noise=nt.nodes.new('ShaderNodeTexNoise');link(coord,noise.inputs[0]);noise.inputs['Scale'].default_value=5;noise.inputs['Detail'].default_value=5
 jitter=addn(noise.outputs[0],-.5)
 dx=addn(addn(mul(addn(X,-.82),19),mul(sq(Z),14)),mul(jitter,3.8))
 dy=addn(addn(mul(addn(Y,-.34),10),mul(Z,-3.3)),mul(jitter,2.8))
 dist=mathnode('SQRT',addn(sq(dx),sq(dy)),0)
 r=addn(.79,mul(Z,3.65));fall=mathnode('MAXIMUM',0,addn(1,mul(mathnode('DIVIDE',dist,r),-1)))
 strength=mul(mul(fall,sq(addn(1,mul(Z,-1)))),mathnode('MAXIMUM',0,addn(.26,mul(jitter,1.52))))
 scatter=nt.nodes.new('ShaderNodeVolumeScatter');scatter.inputs[0].default_value=(.82,.815,.8,1);link(strength,scatter.inputs['Density'])
 link(scatter.outputs[0],nt.nodes.get('Material Output').inputs['Volume'])
 bpy.ops.mesh.primitive_cube_add(size=1,location=(x-6.08,y+1.6,z+5.9));vol=bpy.context.object;vol.scale=(19,10,12);vol.name='Dampffahne';vol.display_type='WIRE';vol.data.materials.append(plume)
 for c in list(vol.users_collection):c.objects.unlink(vol)
 coll.objects.link(vol)
sc.world=bpy.data.worlds.new('Wolkiger Nachmittag');sc.world.use_nodes=True
nt=sc.world.node_tree;sky=nt.nodes.new('ShaderNodeTexEnvironment');sky.image=imagefile(D/'sky.hdr');sky.location=(-580,0)
bg=nt.nodes.get('Background');bg.inputs[1].default_value=1.15
fill=nt.nodes.new('ShaderNodeMixRGB');fill.location=(-305,-60);fill.blend_type='ADD';fill.inputs[0].default_value=1;fill.inputs[2].default_value=(.22,.257,.295,1);nt.links.new(sky.outputs[0],fill.inputs[1]);nt.links.new(fill.outputs[0],bg.inputs[0]);sc.world.cycles.sampling_method='MANUAL';sc.world.cycles.sample_map_resolution=2048
