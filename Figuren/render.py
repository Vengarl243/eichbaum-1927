import bpy,sys
from pathlib import Path
p=Path(__file__).parent
sc=bpy.context.scene
quality='full' in sys.argv
sc.cycles.samples=13 if quality else 4
sc.render.resolution_percentage=100
sc.render.use_persistent_data=True
for n in sys.argv[sys.argv.index('--')+1:]:
 if not n.isdecimal(): continue
 sc.cycles.samples=(22 if n in ['4','7','8'] else 13) if quality else 4
 sc.camera=next(o for o in bpy.data.objects if o.type=='CAMERA' and o.name.startswith('0'+n))
 sc.render.resolution_x=(2200 if n in ['1','2'] else 1760) if quality else 920
 sc.render.resolution_y=int(sc.render.resolution_x*.5625)
 sc.render.filepath=str((p.parent/'Edition' if quality else p)/(['','Strasse','Werk','Sudhaus','Gespann','Villa','Tor','Kutscher','Belegschaft'][int(n)]+'.png'))
 bpy.ops.render.render(write_still=True)
