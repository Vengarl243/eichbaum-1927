def eased(x):
 t=max(0,min(1,x));return t*t*(3-2*t)
def working_pose(src,k,i):
 me=src.copy();me.name='Körperhaltung • %02d'%(i+1)
 turns={0:-.43,1:.43,6:-.32,7:-.19,3:.22,4:.34,8:-.35,9:.13,12:.28,13:-.13}
 angle=turns.get(i,.23*sin(i*3.1))
 pivot=Vector((.025,0,1.485))
 rotations=[]
 for v in me.vertices:
  p=v.co;x,y,z=p
  R=Matrix.Rotation(angle*eased((z-1.459)/.105),3,'Z')
  p[:]=pivot+R@(p-pivot)
  if k!=2:
   sign=1 if y>0 else -1
   w=eased((z-.64)/.064)*eased((abs(y)-.208)/.032)*eased((1.22-z)/.155)
   # A wrist turned inwards over the tally book. Other figures swing their arms.
   book=i==1 and sign>0
   bend=1.44 if book else .35 if i==0 and sign<0 else .19*math.sin(5.8*i+sign)
   yaw=-.48 if book else -.19*sign
   A=Matrix.Rotation(yaw*w,3,'Z')@Matrix.Rotation(-bend*w,3,'Y')
   elbow=Vector((-.069,sign*.282,1.09))
   p[:]=elbow+A@(p-elbow)
   R=A@R
   p.x+=sign*eased((.77-z)/.64)*(.057+.035*sin(8*i))
  rotations.append(R)
 if me.has_custom_normals:
  normals=[rotations[l.vertex_index]@me.corner_normals[l.index].vector for l in me.loops]
  me.normals_split_custom_set(normals)
 me.update()
 if i==1:
  hand=np.array([v.co[:] for v in me.vertices if v.co.x>.2 and v.co.z>1 and v.co.y>0])
  print('Hand',hand.min(0),hand.mean(0),hand.max(0))
 return me, M(pivot)@Matrix.Rotation(angle,4,'Z')@M(-pivot)
