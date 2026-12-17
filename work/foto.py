import bpy,sys
from pathlib import Path
p=Path(__file__).parent
sc=bpy.context.scene
quality='full' in sys.argv
sc.cycles.samples=17 if quality else 4
sc.render.resolution_percentage=100
for n in sys.argv[sys.argv.index('--')+1:]:
 if not n.isdecimal(): continue
 sc.camera=next(o for o in bpy.data.objects if o.type=='CAMERA' and o.name.startswith('0'+n))
 sc.render.resolution_x=(3000 if n=='1' else 1920) if quality else 960
 sc.render.resolution_y=int(sc.render.resolution_x*(.63 if n=='1' else .5625))
 sc.render.filepath=str((p.parent if quality else p)/(['','Werksansicht','Kaefertaler_Strasse','Sudhaus','Bierfuhrwerk','Villa'][int(n)]+'.png'))
 bpy.ops.render.render(write_still=True)
