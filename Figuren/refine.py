from pathlib import Path
src=Path('actors.py');s=src.read_text().replace('Tuchhose und Stiefel','Lederstiefel').replace('v.co.z>.61','v.co.z>.152').replace('Stiefel und Hose','Stiefel')
s=s[:s.index('for v in bm.verts:\n x,y,z=')] + s[s.index('edges=[e for e in bm.edges'):]
s=s.replace("('Manchester','524738')","('Tuchhose','483e34'),('Manchester','524738')").replace("tailor(frame,'Mütze", "tailor(frame@Matrix.Diagonal((1,1,.77,1)),'Mütze")
s=s.replace('-.006,0,.214','-.006,0,.22').replace('2.553))','2.543))')
idx=s.index('  tube(coat,row([')
s=s[:idx]+"""  tube('Tuchhose',row([(2.004,.172,1.668,.079,.087),(2.004,.172,1.68,.083,.086),(2.002,.171,1.703,.088,.093),(1.997,.17,1.724,.08,.08),(2.004,.17,1.741,.083,.083),(2.002,.168,1.79,.084,.085),(2,.165,1.875,.086,.084),(1.994,.164,1.935,.086,.084),(1.989,.165,1.972,.089,.092),(1.985,.164,2.012,.09,.093),(1.966,.161,2.046,.093,.092),(1.932,.154,2.061,.093,.098),(1.88,.148,2.066,.099,.098),(1.829,.139,2.069,.104,.101),(1.809,.132,2.069,.111,.105),(1.778,.127,2.071,.11,.099),(1.751,.122,2.074,.12,.104),(1.68,.115,2.073,.121,.11),(1.584,.108,2.072,.119,.108),(1.522,.106,2.079,.101,.091),(1.473,.106,2.081,.067,.071)]),.034,36)
  # Small folded flap on the outer jacket pocket.
  strip(coat,[[(1.792-.038*t*t,a*(.041+t*.099),z-.009*t) for t in (j/9 for j in range(10))] for z in [2.364,2.37,2.402]],False)
""" +s[idx:]
s=s.replace("(.403,-.023,0,.196,.222),(.416,-.022,0,.197,.222),(.52,-.02,0,.191,.214),(.72,-.02,0,.17,.206),(.9,-.017,0,.171,.207),(.964,-.019,0,.167,.2),(1.018,-.015,0,.164,.192)","(.403,-.035,0,.221,.243),(.416,-.034,0,.22,.243),(.52,-.03,0,.207,.232),(.72,-.025,0,.19,.219),(.9,-.017,0,.189,.211),(.964,-.019,0,.183,.21),(1.018,-.015,0,.174,.198)")
s=s.replace("(.994,-.014,0,.17,.195),(1.029,-.014,0,.17,.195)","(.994,-.014,0,.186,.21),(1.029,-.014,0,.182,.208)")
s=s.replace("def person(x,y,z,coat='Blau',seat=False):","""apronBody=BVHTree.FromPolygons([v.co.copy() for v in staff[0].vertices],[tuple(f.vertices) for f in staff[0].polygons])
def fabric(y,z,face):
 hit=apronBody.ray_cast((face*.55,y,z),(-face,0,0),.55)[0]
 return (hit.x if hit else .098*face)+face*.013
def person(x,y,z,coat='Blau',seat=False):""")
s=s[:s.index('  strip(cloth,')]+"""  strip(cloth,[[(fabric(t*w,z,1)+.004*sin(11*t+z*42),t*w,z) for t in (j/12 for j in range(-12,13))] for z in (1.0+.009*j for j in range(40)) for w in [.157-(z-1)*.104]],False)
  for a in [-1,1]:
   for side in [-1,1]:
    sections=[]
    for j in range(33):
     z=1.336+j*.005 if side>0 else 1.01+j*.0152
     y=a*(.105-.016*(z-1.33))
     sections.append((fabric(y,z,side),y,z,.016,.009))
    tube(cloth,sections)
   tube(cloth,[(fabric(.103*a,1.49,-1),.102*a,1.489,.016,.01),(-.084,.104*a,1.506,.016,.01),(-.04,.102*a,1.518,.016,.01),(.001,.101*a,1.502,.016,.01),(fabric(.102*a,1.49,1),.102*a,1.489,.016,.01)])
  finish()
"""
src.write_text(s)
src=Path('build.py');s=src.read_text()
a=s.index('enumerate([(-2,-49,');b=s.index(']):',a)
s=s[:a]+"""enumerate([(-2.16,-49.3,-2.14,0),(-3.53,-49.75,-.55,0),(19.9,32.36,-1,1.005),(24,30,1,0),(-18.98,32.64,-1,1.005),(-8.6,22.94,-2,0),(25.9,-59.2,.36,.14),(27.3,-59.1,-2.6,.14),(-36,-47.6,-.5,.053),(-3.57,-3.92,-1,1.005),(7,-6.8,2,0),(-38,19,0,0),(37,15,2,0),(-34,-27,.4,0),(-46,-59.2,0,.14)"""+s[b:]
s=s.replace("if name in mapping or name in ('Zink'", """if name in ['Tuchhose','Blaukittel','Manchester','Schurwolle','Handschuh','Drillich','Schürze','Kragen','Halstuch']:
  pos=node('TexCoord',-1200,0);fine=node('TexNoise',-955,0);link(pos.outputs['Object'],fine.inputs[0]);fine.inputs['Scale'].default_value=385;fine.inputs['Detail'].default_value=3
  bump=node('Bump',-460,-340);bump.inputs['Distance'].default_value=.00087;bump.inputs['Strength'].default_value=.51
  link(fine.outputs[0],bump.inputs['Height']);link(bump.outputs[0],bs.inputs['Normal'])
  ramp=node('ValToRGB',-620,210);link(fine.outputs[0],ramp.inputs[0])
  for el,f,q in zip(ramp.color_ramp.elements,[.31,.69],[.45,1.5]):
   el.position=f;el.color=(*[x*q for x in mat.diffuse_color[:3]],1)
  link(ramp.outputs[0],bs.inputs['Base Color']);bs.inputs['Specular IOR Level'].default_value=.21
 if name in mapping or name in ('Zink'""")
s=s.replace("sc.render.engine='CYCLES'", """crew=camera('08 • Am Werktor',(-2.48,-53.62,1.47),(-2.88,-49.56,1.03),42,False)
crew.data.dof.use_dof=True;crew.data.dof.focus_distance=4.05;crew.data.dof.aperture_fstop=4.1
sc.render.engine='CYCLES'""").replace('2.322),82','2.358),75')
src.write_text(s)
