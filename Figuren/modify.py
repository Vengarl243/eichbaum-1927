from pathlib import Path
src=Path('build.py')
s=src.read_text()
s=s[:s.index('def person(')]+"exec((P/'actors.py').read_text())\n"+s[s.index('def cart('):]
s=s.replace("person(1.62,0,1.2,'Blau',True)","""box('Brett',2.08,0,1.529,.397,1.22,.058)
 for a in [-1,1]:rod('Eisen',(1.83,.52*a,1.17),(2.17,.52*a,1.508),.028)
 person(1.62,0,1.2,number,True)""")
s=s.replace('stock={}',"exec((P/'coat.py').read_text())\nstock={}")
s=s.replace("bs.inputs['Roughness'].default_value=.67;bs.inputs['Sheen Weight'].default_value=.11","""bs.inputs['Roughness'].default_value=.77;bs.inputs['Sheen Weight'].default_value=0;bs.inputs['Specular IOR Level'].default_value=.265
  for node in mat.node_tree.nodes:
   if node.type=='NORMAL_MAP':node.inputs['Strength'].default_value=.56""")
s=s.replace(' bpy.data.objects.remove(ob,do_unlink=True)\ndef horse',' coatshade(mesh,stock[key][1],key)\n bpy.data.objects.remove(ob,do_unlink=True)\ndef horse')
s=s.replace('x,y,-.014','x,y,-.021')
s=s.replace("export_tangents=True","export_tangents=True,export_vertex_color='ACTIVE'")
s=s.replace('# Full canopy in Cycles only.',"for mesh,bvh in stock.values():coatcycles(mesh)\n# Full canopy in Cycles only.")
s=s.replace("if ob.users_collection[0].name[:2] in ['28'", "if ob.name.startswith(('Kaltblut','Fuhrmann','Mütze','Belegschaft','Brauer')):continue\n if ob.users_collection[0].name[:2] in ['28'")
s=s.replace("sc.render.engine='CYCLES'", """portrait=camera('07 • Der Bierkutscher',(-14.59,-67.43,2.52),(-11.89,-63.38,2.322),82,False)
portrait.data.dof.use_dof=True;portrait.data.dof.focus_distance=(portrait.location-Vector((-11.742,-63.38,2.7))).length;portrait.data.dof.aperture_fstop=3.8
sc.render.engine='CYCLES'""")
src.write_text(s)
