from pathlib import Path
src=Path('../work/bau.py').read_text()
def sub(begin,end,new):
 global src
 i=src.index(begin);j=src.index(end,i);src=src[:i]+new+'\n'+src[j:]
def swap(a,b):
 global src
 assert a in src,a
 src=src.replace(a,b)
swap("OUT=P.parent","OUT=P.parent/'Realismus';D=P/'data'")
sub(" if (P/(name+","V=[];",Path('surface.py').read_text())
swap("  uv.data.foreach_set",'''  # Project tile rows across each ridge. Use the same physical pitch on both slopes.
  slope=(abs(n[:,2])>.25)&(abs(n[:,2])<.997)
  sel=slope&(abs(n[:,0])>abs(n[:,1]))
  tex[sel,0]=pts[sel,1]*np.sign(n[sel,0])/size[sel]
  tex[slope,1]=pts[slope,2]/np.sqrt(1-n[slope,2]**2)/size[slope]
  tex[~np.isfinite(tex)]=0
  uv.data.foreach_set''')
swap("if any(k in tiles for k in names):","if True:")
swap(' obj=bpy.data.objects.new(me.name,me);coll.objects.link(obj)',''' obj=bpy.data.objects.new(me.name,me);coll.objects.link(obj)
 if 'Pferdekörper' in obj.name:
  obj.data.remesh_voxel_size=.024
  bpy.context.view_layer.objects.active=obj
  obj.select_set(True);bpy.ops.object.voxel_remesh();obj.select_set(False)
  sm=obj.modifiers.new('Anatomie','SMOOTH');sm.factor=.87;sm.iterations=6
  bpy.ops.object.modifier_apply(modifier=sm.name)
  for f in obj.data.polygons:f.use_smooth=True
 if 'Bierfuhrwerk' in obj.name or 'Belegschaft' in obj.name or 'Eichenfässer' in obj.name:
  for f in obj.data.polygons:
   if me.materials[f.material_index].name in ('Haut','Fuchs','Braun','Schwarz','Blau','Leder','Weiss','Brett','Messing','Falbe','Reif') and len(f.vertices)<5:f.use_smooth=True''')
swap("def window(","def old_window(")
swap("def face(x,y,w,d,k):",Path("glazing.py").read_text()+"\ndef face(x,y,w,d,k):")
swap(" group(name);local(x,y);box(wall,0,0,h/2,w,d,h)"," global facade\n group(name);local(x,y);box(wall,0,0,h/2,w-.86,d-.86,h)")
swap("  l=face(x,y,w,d,k);N=","  facade=[];l=face(x,y,w,d,k);N=")
swap("  for i in range(N+1):","  finish_wall(l,h,wall)\n  for i in range(N+1):")
swap("box('Kalk',0,0,7.18,13.8,.54,14.36)","box('Kalk',0,.242,7.18,13.8,.062,14.36)")
swap("local(-14,-57.5)","local(-14,-57.5);facade=[]")
swap("for k in range(N):window((k-(N-1)/2)*3.02","if j==3:finish_wall(13.8,14.36,'Kalk')\n for k in range(N):window((k-(N-1)/2)*3.02")
swap("local(-15,34.5)","local(-15,34.5);facade=[]")
swap("for x in [-10.47,-3.5","finish_wall(22,19.8,'Ocker')\nfor x in [-10.47,-3.5")
sub('def horse(x,y,m,pose):','def person(',Path('horses.py').read_text())
sub("  horse(4.22","cart(-10,-63.38","  horse(a,number)")
swap(" oval('Haut',x+.035,y,z+1.633,.131,.131,.171)",Path('driver.py').read_text())
swap(" cyl('Schwarz',x+.065,y,z+1.71,.175,.038);cyl(coat,x,y,z+1.74,.15,.072,.118)"," oval('Schwarz',x+.097,y,z+1.71,.135,.116,.017);oval(coat,x+.04,y,z+1.754,.144,.139,.074)")
swap("[-55,-27,-6,19,40,58]","[-55,-27,-18.95,19,40,58]")
swap("oval('Laub4',0,0,1.29,.68,.68,.72,noise=.16)","""
 for i in range(94):
  t=U(0,6.28);r=U(.12,.59);z=U(-.45,.49)
  oval(R.choice(['Laub4','Laub1','Laub5']),r*cos(t),r*sin(t),1.41+z,.149,.158,.17,n=6,s=4,noise=.36)""")
swap("oval(R.choice(['Rot','Creme','Messing']),x-w/2+1+i*.5,a*4.15,.42,.17,.15,.24,n=6,s=4,noise=.2)","""xx=x-w/2+1+i*.5
   for j in range(7):
    px=xx+U(-.2,.2);py=a*4.15+U(-.16,.16);pz=U(.3,.57)
    cyl('Laub1',px,py,.12,.016,pz-.12,n=4)
    oval('Laub4',px,py,pz-.1,.109,.082,.14,n=6,s=4,noise=.36)
    oval(R.choice(['Rot','Creme','Messing']),px,py,pz,.064,.056,.049,n=6,s=4,noise=.24)""")
swap(' for a,b,r,t in [(0,.12',""" for i in range(16):
  t=2*pi*i/16
  for za,zb,ra,rb in [(.02,.48,.326,.388),(.48,.944,.388,.326)]:
   rod('Holz',(x+s*ra*cos(t),y+s*ra*sin(t),z+za*s),(x+s*rb*cos(t),y+s*rb*sin(t),z+zb*s),.005*narrow,n=4)
 for a,b,r,t in [(0,.12""".replace('.005*narrow','.005*s'))
sub("def tree(x,y,h):","for x in [-55,-49",'''plants=[]
def tree(x,y,h):plants.append((x,y,h,U(0,6.28)))''')
sub("if 'draft' not in sys.argv:",'def camera(name',Path('setting.py').read_text())
sub("sc.camera=camera('01","for ar in bpy.context.screen.areas:",Path('light.py').read_text())
sub('bpy.ops.wm.save_as_mainfile','if \'draft\' in sys.argv:',"""bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'Eichbaum_1927_Real.blend'),compress=True)""")
src=src[:src.index("if 'draft' in sys.argv:")]
Path('build.py').write_text(src)
