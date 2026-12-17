# CC0 draft horse scans / sculptures from Mint, fitted to the brewery wagon.
from mathutils.bvhtree import BVHTree
stock={}
for key in ['draft','clydesdale','percheron']:
 bpy.ops.object.select_all(action='DESELECT')
 bpy.ops.import_scene.gltf(filepath=str(P/(key+'.glb')))
 ob=next(o for o in bpy.context.selected_objects if o.type=='MESH')
 mesh=ob.data
 mesh.transform(Matrix.Rotation(pi/2,4,'Z')@Matrix.Scale(1.48,4)@ob.matrix_world)
 mesh.transform(Matrix.Translation((0,0,-min(v.co.z for v in mesh.vertices))))
 mesh.name='Kaltblut • '+key
 for poly in mesh.polygons:poly.use_smooth=True
 for mat in mesh.materials:
  mat.name='Fell • '+key
  bs=mat.node_tree.nodes.get('Principled BSDF')
  for inp in ['Metallic','Roughness']:
   for l in list(bs.inputs[inp].links):mat.node_tree.links.remove(l)
  bs.inputs['Metallic'].default_value=0;bs.inputs['Roughness'].default_value=.67;bs.inputs['Sheen Weight'].default_value=.11
 stock[key]=(mesh,BVHTree.FromPolygons([v.co.copy() for v in mesh.vertices],[tuple(f.vertices) for f in mesh.polygons]))
 bpy.data.objects.remove(ob,do_unlink=True)
def horse(a,number):
 global T
 flush('Bierfuhrwerk • Wagen und Zaumzeug')
 key={1:('clydesdale','draft'),2:('percheron','percheron'),3:('draft','percheron'),4:('draft','clydesdale')}[number][int(a>0)]
 mesh,bvh=stock[key]
 original=T.copy();x=4.37+a*.137;y=.595*a;scale=.992+.018*a;ang=.026*a
 T=T@Matrix.Translation((x,y,-.014))@Matrix.Rotation(ang,4,'Z')@Matrix.Scale(scale,4)
 ob=bpy.data.objects.new(mesh.name,mesh);coll.objects.link(ob);ob.matrix_world=T
 def band(pts,r,material='Leder',closed=False):
  for p,q in zip(pts,pts[1:]+pts[:int(closed)]):rod(material,p,q,r,n=8)
 def button(p,r,m='Messing'):oval(m,*p,r,r,r,n=10,s=6)
 def ring(center,axis,r,delta=0,material='Leder'):
  c=Vector(center);u=Vector(axis).normalized();v=Vector((0,1,0));points=[]
  for j in range(48):
   t=j*pi/24;d=u*cos(t)+v*sin(t);pt,normal,idx,dist=bvh.ray_cast(c,d,1.3)
   radius=dist if pt is not None else .21
   if center[0]==.518:radius=min(radius,.42 if d.z<0 else .58)
   points.append(c+d*(radius+delta))
  for _ in range(2):points=[.5*p+.25*(points[i-1]+points[(i+1)%48]) for i,p in enumerate(points)]
  band(points,r,material,True)
  return points
 def skin(x,z,b,off=.012):
  p,_,_,_=bvh.ray_cast(Vector((x,b*.76,z)),Vector((0,-b,0)),.76)
  return Vector((x,p.y+b*off if p is not None else .12*b,z))
 def strap(pairs,b,r,offset=.011):
  pts=[]
  for (x1,z1),(x2,z2) in zip(pairs,pairs[1:]):
   for j in range(6):
    t=j/6;pts.append(skin(x1+(x2-x1)*t,z1+(z2-z1)*t,b,offset))
  pts.append(skin(*pairs[-1],b,offset));band(pts,r);return pts
 # Noseband, neck collar and girth follow actual mesh intersections.
 nose=ring((1.257,0,1.867),(.81,0,.585),.019,.007)
 collar=ring((.518,0,1.552),(-.465,0,1),.059,.017)
 ring((.518,0,1.552),(-.465,0,1),.012,.074,'Messing')
 girth=ring((-.155,0,1.335),(-.06,0,1),.035,.007)
 ring((-.19,0,1.335),(-.06,0,1),.013,.018,'Brett')
 for b in (-1,1):
  idx=12 if b==1 else 36
  if key!="percheron":
   xx,zz=(1.161,2.173) if key=="draft" else (1.143,2.15)
   eye=skin(xx,zz,b,.005)
   oval("Augen",*eye,.029,.022,.021,-.085,n=16,s=8)
   button(eye+Vector((.008,.018*b,.007)),.0046,"Glanz")
   muzzle=skin(1.35 if key=="draft" else 1.335,1.862,b,.004)
   oval("Augen",*muzzle,.024,.014,.032,-.51,n=12,s=6)
  cheek=strap([(1.235,1.876),(1.046,1.993),(.888,2.1),(.89,2.245),(.94,2.348)],b,.016)
  band([nose[idx],cheek[0]],.018)
  for q in [nose[idx],cheek[11],cheek[17]]:button(q,.031)
  strap([(.903,2.238),(1.014,2.234),(1.108,2.218)],b,.014)
  oval('Leder',*skin(.994,2.106,b,.029),.083,.022,.088,-.22,n=12,s=6)
  trace=strap([(-1.039,1.242),(-.779,1.252),(-.316,1.271),(-.09,1.318),(.564,1.404)],b,.031,.023)
  bridge=strap([(-.73,1.25),(-.68,1.54),(-.68,1.72)],b,.021,.01)
  band([bridge[-1],skin(-.68,1.749,b),Vector((-.68,0,1.787))],.02)
  buckle=collar[idx]+Vector((0,b*.095,0))
  for q in [buckle,girth[idx]+Vector((0,b*.033,0)),trace[6],trace[-1]]:button(q,.041)
  band([trace[-1],buckle],.034)
  def relative(q):return T.inverted()@original@Vector(q)
  band([relative((1.94,y+.33*b,1.025)),Vector((-1.03,b*.448,1.106)),Vector((-.29,b*.468,1.205)),trace[-1]],.019)
  # Reins pass outside the shoulders to the bit.
  start=relative((1.98,.19*a,2.36));end=nose[idx]+Vector((0,.027*b,-.045))
  guide=Vector((.338,b*.37,1.937))
  for q,w in [(start,guide),(guide,end)]:
   line=[q.lerp(w,i/12)+Vector((0,b*.036*sin(pi*i/12),-.064*sin(pi*i/12))) for i in range(13)]
   band(line,.011)
  button(end,.023)
  if b==-a:band([trace[-1],relative((5.5,0,1.183))],.027)
 flush('Kummet und Leinen • '+key);T=original
