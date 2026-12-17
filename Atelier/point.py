import bpy
from mathutils import Vector
sc=bpy.context.scene
c=next(o for o in sc.objects if o.name.startswith('04 • Auslieferung'))
sc.render.resolution_x=1760;sc.render.resolution_y=990
coords=c.data.view_frame(scene=sc)
for x,y in [(598,360),(593,358),(604,359),(472,394),(474,392),(558,414),(567,423),(452,450),(443,444),(974,288),(729,454)]:
 v=Vector((max(a.x for a in coords)*(2*x/1760-1),max(a.y for a in coords)*(1-2*y/990),coords[0].z))
 hit,pos,n,i,ob,mat=sc.ray_cast(bpy.context.evaluated_depsgraph_get(),c.location,c.rotation_euler.to_matrix()@v)
 print(x,y,ob.name,str(mat.inverted()@pos),str(mat.inverted().to_3x3()@n))
