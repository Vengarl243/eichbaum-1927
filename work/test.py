exec((__import__('pathlib').Path(__file__).parent/'bau.py').read_text())
flush()
print('Gesamt',len(bpy.data.objects),sum(len(o.data.polygons) for o in bpy.data.objects if o.type=='MESH'))
