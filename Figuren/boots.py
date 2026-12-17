import bpy
me=bpy.data.meshes['Fuhrmann • Lederstiefel']
print('Boots',len(me.vertices), len(me.polygons))
print('Needed changes',me.validate(verbose=True))
print('Bounds',[(round(min(v.co[i] for v in me.vertices),3),round(max(v.co[i] for v in me.vertices),3)) for i in range(3)])
print('Linked',[(o.name,o.users_collection[0].name) for o in bpy.context.scene.objects if o.type=='MESH' and o.data==me])
