import bpy,math,random,sys
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
rng=random.Random(1927)
u=rng.uniform
sc=bpy.context.scene
# Fine fibre bundles follow the crests, tails and fetlocks of the two lead animals.
for o in list(sc.objects):
 if not o.name.startswith('Kaltblut') or o.users_collection[0].name[:4]!='24.1':continue
 mesh=o.data
 bvh=BVHTree.FromPolygons([v.co.copy() for v in mesh.vertices],[tuple(f.vertices) for f in mesh.polygons])
 cv=bpy.data.curves.new('Mähne und Fesselbehang','CURVE');cv.dimensions='3D';cv.resolution_u=1;cv.bevel_depth=.00164;cv.bevel_resolution=0;cv.use_fill_caps=False
 obj=bpy.data.objects.new('Fell • '+o.name,cv);o.users_collection[0].objects.link(obj);obj.matrix_world=o.matrix_world.copy()
 for col in [(.69,.565,.407,1),(.89,.814,.66,1),(.38,.275,.154,1),(.85,.847,.835,1),(.42,.398,.366,1)]:
  m=bpy.data.materials.new('Faser');m.diffuse_color=tuple(c*.57 for c in col[:3])+(1,);cv.materials.append(m)
 def lock(pts,idx,thick=1):
  sp=cv.splines.new('POLY');sp.points.add(len(pts)-1);sp.material_index=idx
  for i,q in enumerate(pts):
   sp.points[i].co=(*q,1);sp.points[i].radius=thick*(1-.96*(i/(len(pts)-1))**2)
 for i in range(2200):
  a=u(.22,.91);b=rng.choice([-1,1]);flow=u(.09,.24);drop=u(.155,.39);points=[]
  for j in range(9):
   t=j/8
   x=a-flow*t;z=1.982+(a-.41)*.84-drop*t**1.5
   p,normal,_,_=bvh.ray_cast((x,b*.68,z),(0,-b,0),.68)
   if p is None:continue
   if len(points)>0 and (points[-1]-p).length>.12:break
   points.append(p+Vector((0,b*(.006+math.sin(t*math.pi)*.008+u(-.002,.002)),.001)))
  if len(points)>3:lock(points,rng.choice([0,0,1,1,2]),u(.48,1))
 for i in range(720):
  a=u(-.097,.097);x=u(-1.27,-1.17);drop=u(.78,1.12)
  lock([(x-.148*math.sin(1.87*t)+.014*math.sin(t*6+a*8),a*(.4+t),1.46-drop*t) for t in (j/10 for j in range(11))],rng.choice([0,0,1,2]),u(.45,1.25))
 for i in range(1150):
  x=u(-1.11,.85);b=rng.choice([1,-1]);z=u(.165,.315)
  pt,n,_,_=bvh.ray_cast((x,b*.66,z),(0,-b,0),.66)
  if pt is None:continue
  lock([pt,pt+Vector((-.006,.008*b,-.036)),pt+Vector((u(-.04,.01),.02*b,-u(.05,.13)))],rng.choice([3,3,4]),.88)
for ob in sc.objects:
 if ob.type=='CAMERA' and ob.name.startswith('04'):
  ob.location=(-22.15,-70.88,1.58);ob.rotation_euler=(Vector((-12.7,-63.38,1.59))-ob.location).to_track_quat('-Z','Y').to_euler();ob.data.lens=42;ob.data.dof.focus_distance=(ob.location-Vector((-14.4,-63.38,1.6))).length
sc.cycles.samples=16
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath,compress=True)
