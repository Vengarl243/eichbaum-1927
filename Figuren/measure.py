import bpy,math,numpy as np
from mathutils import Matrix
from pathlib import Path
p=Path(__file__).parent
for key in ['draft','percheron','clydesdale']+(p/'people').read_text().split():
 bpy.ops.object.select_all(action='DESELECT')
 bpy.ops.import_scene.gltf(filepath=str(p/(key+'.glb')))
 ob=next(o for o in bpy.context.selected_objects if o.type=='MESH')
 mesh=ob.data
 def norm():
  ns=np.array([v.vector[:] for v in mesh.corner_normals]);fs=np.array([v.normal[:] for v in mesh.polygons])
  print('norm',mesh.has_custom_normals,np.round(np.percentile(np.sum(ns*fs.repeat(3,0),1),[1,10,50,90]),3))
 norm()
 mesh.transform(Matrix.Rotation(math.pi/2,4,'Z')@Matrix.Scale(1.48,4)@ob.matrix_world)
 mesh.update()
 norm()
 X=np.array([v.co[:] for v in mesh.vertices]); X[:,2]-=X[:,2].min()
 print(key,X.min(0).round(3),X.max(0).round(3))
 if key in ['draft','percheron','clydesdale']:
  for a in [-1,1]:
   for b in [-1,1]:
    A=X[(a*X[:,0]>0)&(b*X[:,1]>0)&(X[:,2]<.16)];print('foot',a,b,A.min(0).round(3),A.max(0).round(3))
 else:
  X*= (1.34 if key.startswith('old-man-sit') else .325 if 'head' in key else 1.8)/X[:,2].max()
 np.savetxt(key+'.dat',X,fmt='%.5f')
