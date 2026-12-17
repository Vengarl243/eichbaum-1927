from pathlib import Path
p=Path('setting.py')
s=p.read_text().replace("box('Laub5',0,-110,-.064,480,73,.136)","""box('Gras',0,-110,-.064,480,73,.136)
rng=random.Random(44)
for j in range(25000):
 x=rng.uniform(-47,30);y=rng.uniform(-90,-73.25)
 if abs(y+78)<1.33 or abs((x+9)%18-9)<1.01:continue
 if math.sin(x*1.35)*math.sin(y*1.98)+rng.random()<.23:continue
 h=rng.uniform(.058,.22);color=rng.choice(['Laub1','Laub2','Laub4','Laub5','Laub6'])
 for i in range(5):
  xx=x+rng.uniform(-.08,.08);yy=y+rng.uniform(-.08,.08)
  add(color,[(xx-.013,yy,.005),(xx+.013,yy+.005,.005),(xx+rng.uniform(-.08,.075),yy+rng.uniform(-.1,.07),h*rng.uniform(.66,1.3))],[(0,1,2)])
flush('Gräser an der Straße')""").replace("box('Laub1',i*(85+14*j)","box('Gras',i*(85+14*j)")
s=s.replace("for o in [trunk,canopy]:populate(o,back,env)","""back.extend([(-53,-81,14,2),(-18,-87,9,1.37),(-4,-82,11,.16),(23,-89,17,4.2),(35,-82,14,2.1),(60,-82,18,4)])
for o in [trunk,canopy]:populate(o,back,env)""")
s=s.replace("(-18,-87,9,1.37),","")
s=s.replace("if name in ['Tor','Flasche','Brett']:", "if name in ['Tor','Flasche','Brett']:")
s=s.replace("sc.world=bpy.data.worlds.new",'''# A drifting plume is a density field, separate from the masonry.
group('31 • Dampf über dem Werk')
for ii,(x,y,z) in enumerate([(13,-36,47.58),(-25,55,46)]):
 plume=bpy.data.materials.new('Wasserdampf '+str(ii));plume.use_nodes=True;nt=plume.node_tree;link=nt.links.new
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
sc.world=bpy.data.worlds.new''')
p.write_text(s)
p=Path('team.py')
s=p.read_text().replace('ball(m,1.474,0,1.705,.16,.175,.142,-.65)','''ball(m,1.474,0,1.705,.175,.174,.141,-.65)
 ball(m,1.18,0,1.907,.235,.198,.155,-.61)
 ball(m,.834,0,1.427,.16,.281,.264,-.46)''').replace("ball('Schwarz',1.25,.199*a,2.092,.033,.031,.034)","""ball(m,1.248,.193*a,2.1,.067,.039,.056,-.35)
  ball('Schwarz',1.256,.224*a,2.093,.034,.024,.026)
  ball('Licht',1.268,.247*a,2.105,.005,.004,.004)
  ball('Braun',1.523,.115*a,1.717,.075,.06,.076,-.8)""").replace("1.554,.121*a","1.548,.161*a").replace("  link('Leder',(1.379","""  link('Leder',(.558,a*.417,1.328),(.84,a*.333,1.2),.052,.049)
  link('Leder',(.84,a*.333,1.2),(.986,0,1.15),.049,.046)
  link('Leder',(1.379""")
p.write_text(s)
