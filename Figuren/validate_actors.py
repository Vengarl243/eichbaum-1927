import bpy,math,sys
from mathutils import Vector
sc=bpy.context.scene
workers=[o for o in sc.objects if o.name.startswith('Belegschaft •')]
heads=[o for o in sc.objects if o.name.startswith('Fuhrmann • Gesicht')]
print('Staff count',len(workers),'Drivers',len(heads))
assert len(heads)==4 and len(workers)==15
for w in workers:
 me=w.data
 z=[v.co.z for v in me.vertices]
 length=max((me.vertices[e.vertices[0]].co-me.vertices[e.vertices[1]].co).length for e in me.edges)
 print(w.name,'z range',round(min(z),3),round(max(z),3),'max edge',round(length,3))
 assert min(z)>=-.001 and 1.7<max(z)<1.9 and length<.25
for o in sc.objects:
 if not o.name.startswith('Kaltblut'):continue
 feet=[min((o.matrix_world@v.co).z for v in o.data.vertices if v.co.x*a>0 and v.co.y*b>0) for a in [-1,1] for b in [-1,1]]
 print(o.name,'foot heights', [round(v,4) for v in feet])
 assert max(abs(h) for h in feet)<.006
 assert o.data.color_attributes.get('Fellton')
assert not [im.name for im in bpy.data.images if im.source=='FILE' and not im.packed_file]
