from pathlib import Path
src=Path('actors.py');s=src.read_text().replace('def person(',"exec((P/'posing.py').read_text())\ndef person(")
s=s.replace(" instance(staff[k],frame,"," posed,tilt=working_pose(staff[k],k,i)\n instance(posed,frame,")
s=s.replace(" if k==0:\n  cap(frame@M", """ if i==1:
  global T
  prev=T;T=frame@M((.285,.123,1.16))@Matrix.Rotation(-.16,4,'Z')@Matrix.Rotation(.12,4,'Y')
  box('Leder',0,0,0,.183,.263,.015);box('Kragen',0,0,.01,.175,.25,.014)
  box('Leder',0,0,.018,.183,.263,.005);box('Knopf',.01,0,.021,.07,.094,.0015)
  T=prev
 if k==0:
  cap(frame@tilt@M""")
s=s.replace("(.403,-.035,0,.221,.243),(.416,-.034,0,.22,.243),(.52,-.03,0,.207,.232),(.72,-.025,0,.19,.219),(.9,-.017,0,.189,.211),(.964,-.019,0,.183,.21),(1.018,-.015,0,.174,.198)],.029)", """(.403,-.035,0,.238,.243),(.416,-.034,0,.237,.243),(.52,-.03,0,.221,.232),(.72,-.025,0,.197,.219),(.9,-.017,0,.192,.211),(.964,-.019,0,.183,.21),(1.018,-.015,0,.174,.198)],.059)""")
s=s.replace('   for side in [-1,1]:',"""   px=fabric(a*.104,1.334,1)
   tube('Knopf',[(px,a*.104,1.334,.01,.01),(px+.015,a*.104,1.334,.011,.011)])
   for side in [-1,1]:""")
s=s.replace('2.044,1.596,.145,.207','2.073,1.596,.182,.239').replace('2.065,1.598,.168,.218','2.084,1.598,.184,.24').replace('2.104,1.608,.178,.225','2.114,1.608,.183,.242')
s=s.replace("2.044,","2.068,").replace('.034,32)', '.049,32)').replace('2.358','2.358')
src.write_text(s)
src=Path('build.py');s=src.read_text().replace('(-2.16,-49.3,-2.14,0),(-3.53,-49.75,-.55,0)','(-2.24,-49.3,-2.38,0),(-3.44,-49.75,-.21,0)').replace('(-2.48,-53.62,1.47),(-2.88,-49.56,1.03),42','(-2.48,-53.88,1.49),(-2.88,-49.56,.91),40').replace("for mesh,bvh in stock.values():coatcycles(mesh)","""for mesh,bvh in stock.values():coatcycles(mesh)
for me in staff:
 mat=me.materials[0];nt=mat.node_tree;bs=nt.nodes.get('Principled BSDF');base=bs.inputs['Base Color'].links[0].from_socket
 mix=nt.nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1
 mix.inputs[2].default_value=(.82,.686,.565,1) if me!=staff[0] else (.87,.746,.627,1)
 nt.links.new(base,mix.inputs[1]);nt.links.new(mix.outputs[0],bs.inputs['Base Color'])""")
src.write_text(s)
