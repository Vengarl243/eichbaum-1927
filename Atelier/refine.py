from pathlib import Path
p=Path('setting.py')
s=p.read_text().replace("if 'export' in sys.argv:\n bpy.ops.export_scene", """if 'export' in sys.argv:
 import bmesh
 for me in {o.data for o in sc.objects if o.type=='MESH'}:
  if not any(len(f.vertices)>4 for f in me.polygons):continue
  bm=bmesh.new();bm.from_mesh(me);bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4]);bm.to_mesh(me);bm.free();me.update()
 bpy.ops.export_scene""")
s=s.replace("for x in [-59,-28,3,34,59]","for x in [-59,-36,3,34,59]").replace('-59,-28,3','-59,-36,3')
s=s.replace("box('Gras',0,0,-.17,2000,2000,.29)","""box('Gras',0,0,-.17,2000,2000,.29)
for y in [72,99,151,186,222]:
 box('Strasse',0,y,-.021,850,8,.029)
 for a in [-1,1]:box('Granit',0,y+a*5.2,.012,850,2.4,.046)
for x in range(-260,261,53):
 if abs(x)>113:box('Strasse',x,12,-.019,8,340,.027)
for i in [-1,1]:
 for j in range(5):box('Laub1',i*(85+14*j),9,-.055,13.7,125,.117)
box('Laub5',0,-110,-.064,480,73,.136)
for i in range(-12,13):
 box('Kies',i*18,-99,.014,1.92,50,.02)
box('Granit',0,-78,.013,460,2.63,.02)""")
s=s.replace("for o in [trunk,canopy]:populate(o,back,env)","""for i in range(158):
 x=U(-250,250);y=U(135,269)
 if i%2==0:x=R.choice([1,-1])*U(90,109);y=U(-45,90)
 back.append((x,y,U(10,24),U(0,6.28)))
for i in range(32):
 x=U(-128,128)
 if not -49<x<17:back.append((x,U(-96,-80),U(8,17),U(0,6.28)))
for o in [trunk,canopy]:populate(o,back,env)""")
s=s.replace("for i in range(80):","for i in range(160):").replace("if i<32:x=-370+i*24;y=U(111,138)","if i<32:x=-340+i*22;y=U(115,120)\n elif i>=80:x=-218+(i-80)%20*22;y=135+((i-80)//20)*34+U(-3,3)")
s=s.replace("default_value=.46;bs.inputs['Sheen Weight'].default_value=.155","default_value=.71;bs.inputs['Sheen Weight'].default_value=.075")
s=s.replace("link(ramp.outputs[0],mix.inputs[2]);link(mix.outputs[0],col)","""link(ramp.outputs[0],mix.inputs[2]);link(mix.outputs[0],col)
  if name=='Gras':
   tint=node('MixRGB',-300,790);tint.blend_type='MULTIPLY';tint.inputs[0].default_value=1;tint.inputs[2].default_value=(.24,.48,.12,1);link(mix.outputs[0],tint.inputs[1]);link(tint.outputs[0],col)
  if name in ['Tor','Flasche','Brett','Eiche','Holz']:
   bs.inputs['Coat Weight'].default_value=.11""")
s=s.replace("bg.inputs[1].default_value=1.08;nt.links.new(sky.outputs[0],bg.inputs[0])","""bg.inputs[1].default_value=1.15
fill=nt.nodes.new('ShaderNodeMixRGB');fill.location=(-305,-60);fill.blend_type='ADD';fill.inputs[0].default_value=1;fill.inputs[2].default_value=(.22,.257,.295,1);nt.links.new(sky.outputs[0],fill.inputs[1]);nt.links.new(fill.outputs[0],bg.inputs[0])""")
p.write_text(s)
p=Path('light.py');s=p.read_text().replace("(-42,-81,3.8),(-6,-53,8.35),30","(-38,-90,3.2),(-5,-52,10.05),29").replace("(-132,-187,89),(0,-2,7),44","(-126,-190,99),(0,-2,6),44").replace("(-36,13,3.1),(-13,38,10.5),26","(-31,12,2.83),(-12,38,11.35),23").replace("(-22,-70.4,1.56),(-12.2,-63.38,1.36),44","(-23,-70.9,1.63),(-12.5,-63.38,1.76),40").replace("(-25,-74,2.3),(-7,-57,5),33","(-26,-74,1.77),(-6,-57,4.87),31")
s+="""
for cam in [o for o in sc.objects if o.type=='CAMERA']:
 if cam.name.startswith(('04','06')):
  cam.data.dof.use_dof=True;cam.data.dof.focus_distance=(cam.location-Vector((-13,-63.4,1.3))).length;cam.data.dof.aperture_fstop=2.2;cam.data.dof.aperture_blades=8
"""
p.write_text(s)
p=Path('make.py');s=p.read_text().replace("swap(' for a,b,r,t in [(0,.12',",'''swap("[-55,-27,-6,19,40,58]","[-55,-27,-7.75,19,40,58]")
swap("oval('Laub4',0,0,1.29,.68,.68,.72,noise=.16)","""for i in range(94):
  t=U(0,6.28);r=U(.12,.59);z=U(-.45,.49)
  oval(R.choice(['Laub4','Laub1','Laub5']),r*cos(t),r*sin(t),1.41+z,.149,.158,.17,n=6,s=4,noise=.36)""")
swap("oval(R.choice(['Rot','Creme','Messing']),x-w/2+1+i*.5,a*4.15,.42,.17,.15,.24,n=6,s=4,noise=.2)","""xx=x-w/2+1+i*.5
   for j in range(7):
    px=xx+U(-.2,.2);py=a*4.15+U(-.16,.16);pz=U(.3,.57)
    cyl('Laub1',px,py,.12,.016,pz-.12,n=4)
    oval('Laub4',px,py,pz-.1,.109,.082,.14,n=6,s=4,noise=.36)
    oval(R.choice(['Rot','Creme','Messing']),px,py,pz,.064,.056,.049,n=6,s=4,noise=.24)""")
swap(' for a,b,r,t in [(0,.12',''')
p.write_text(s)
p=Path('team.py');s=p.read_text().replace('t=.48+r*.6;dz=1.676+.66*r+sin(pi*r)*.111','t=.33+r*.71;dz=1.855+.523*r+sin(pi*r)*.091').replace("(.23,a*.379,1.332),(.23,a*.205,1.731)","(.23,a*.39,1.332),(.23,a*.212,1.693)").replace("(.23,a*.205,1.731),(.23,0,1.773)","(.23,a*.212,1.693),(.23,0,1.748)").replace("1.568,.133*a","1.554,.121*a").replace("  link('Leder',(1.43","""  link('Leder',(1.379,a*.19,1.81),(1.552,a*.12,1.895),.023,.024)
  link('Leder',(1.552,a*.12,1.895),(1.57,0,1.924),.023,.025)
  link('Leder',(1.27,a*.205,2.025),(1.31,a*.144,2.164),.019,.021)
  link('Leder',(1.31,a*.144,2.164),(1.33,0,2.239),.021,.025)
  link('Leder',(1.43""")
p.write_text(s)
