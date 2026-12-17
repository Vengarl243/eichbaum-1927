import bpy
sc=bpy.context.scene
print('Packed',sum(bool(im.packed_file) for im in bpy.data.images))
print('Missing',[im.name for im in bpy.data.images if im.source=='FILE' and not im.packed_file])
print('Horses',len([o for o in sc.objects if o.name.startswith('Kaltblut')]),'Cameras',len([o for o in sc.objects if o.type=='CAMERA']))
print('Glass',sum(sum(1 for f in o.data.polygons if o.data.materials[f.material_index].name.startswith('Scheibe')) for o in sc.objects if o.type=='MESH' and any(m.name.startswith('Scheibe') for m in o.data.materials)))
print('Fibres',sum(1 for o in sc.objects if o.name.startswith('Fell •')))
print('Cameras',[(o.name,tuple(round(x,2) for x in o.location)) for o in sc.objects if o.type=='CAMERA'])
