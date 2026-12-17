# Recessed windows. Collect the openings on each elevation, then fill only
# the masonry between them, including the spandrels above segmental heads.
facade=None
W=random.Random(1930)
def finish_wall(width,h,wall):
 global facade
 if facade is None:return
 breaks=sorted({0,h}|{max(0,min(h,s)) for x,a,z,t in facade for s in [z,t]})
 for z0,z1 in zip(breaks,breaks[1:]):
  mid=(z0+z1)/2;left=-width*.5
  for x,a,z,t in sorted(facade)+[(width/2,0,-1,h+1)]:
   if z<mid<t:
    if x-a-left>.0001:box(wall,(left+x-a)/2,.217,mid,x-a-left,.434,z1-z0)
    left=max(left,x+a)
 facade=None
def newmat(name,col,rough=.52,metal=0,alpha=1,glow=0):
 mat=bpy.data.materials.new(name);mat.use_nodes=True;mats[name]=mat;mat.diffuse_color=rgb(col)
 bs=mat.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=rgb(col);bs.inputs['Roughness'].default_value=rough;bs.inputs['Metallic'].default_value=metal
 if alpha<1:
  bs.inputs['Alpha'].default_value=alpha;mat.surface_render_method='BLENDED'
 if glow:
  bs.inputs['Emission Color'].default_value=rgb(col);bs.inputs['Emission Strength'].default_value=glow
for i,c in enumerate(['536369','5d6e72','4e6167','45575d','657375','3e5057','58666b','728184']):
 newmat('Scheibe'+str(i),c,[.106,.198,.132,.145,.25,.123,.155,.21][i],.46,.65 if i!=7 else .7,.12)
newmat('Glasleiste','64756e',.39,.27);newmat('Fensterlack','e2d6b7',.38);newmat('Eichenholz','704831',.4)
newmat('Laden','274239',.59);newmat('Innenwand','222523',.85)
newmat('Leinen','dbcfac',.82,0,1,.28);newmat('Leinen dunkel','8d8472',.83,0,1,.14)
newmat('Raumlicht','e8ab68',.72,0,1,.77);newmat('Lampe','ffe7a5',.31,0,1,5.6)
newmat('Kupferkessel','a95828',.32,.56,1,.27);newmat('Winkelstahl','303b39',.36,.41)
newmat('Augen','190e09',.14,.42);newmat('Glanz','d4ddd9',.22,.25,1,.75)
def window(x,z,w,h,arch=.28,door=False,trim='Sand',frame='Eisen',large=False):
 # Use separate random streams to keep building placement and vegetation stable.
 if door:
  old_window(x,z,w,h,arch,True,trim,frame,large);return
 R.choice(range(6))
 a=w/2;b=z+h-arch;hh=b-z
 villa=frame=='Kalk' or coll.name.startswith('02')
 factory=coll.name.startswith('13') and w>3.1
 detail=w>1.0 and hh>1.1
 deep=facade is not None
 if deep:facade.append((x,a,z,z+h))
 y=.183 if deep else -.094
 fy=y-.042
 frame='Fensterlack' if villa else ('Laden' if coll.name.startswith('04') else 'Winkelstahl')
 pin='Eichenholz' if villa else 'Glasleiste'
 # Distinct internal planes and partial blinds behind the individual lights.
 lit=detail and W.random()<(.19 if villa else .092)
 back=.399 if deep else -.019
 box('Raumlicht' if lit else 'Innenwand',x,back,z+h/2,w,.025,h)
 if detail:
  if villa:
   for s in [-1,1]:
    for j in range(7):
     xx=x+s*a*(.93-j*.061)
     box('Leinen' if j%2==0 else 'Leinen dunkel',xx,back-(.048+.025*(j%2) if deep else .012),z+hh*.52,w*.038,.02,hh*.94)
  elif factory:
   box('Kupferkessel',x,.352,z+hh*.09,w*.68,.04,hh*.19)
   oval('Kupferkessel',x,.341,z+hh*.18,w*.34,.068,hh*.125,n=22,s=9)
   box('Kupferkessel',x,.346,z+hh*.57,.32,.052,hh*.57)
   for i in [-1,1]:
    box('Lampe',x+i*.89,.336,z+hh*.797,.53,.056,.105)
    box('Reif',x+i*.89,.341,z+hh*.883,.03,.04,hh*.15)
  elif deep:
   if lit:box('Lampe',x,.344,z+.822*hh,w*.27,.043,.083)
   for i in [-1,1]:box('Reif',x+i*a*.64,.351,z+hh*.51,.084,.05,hh)
 # Stepped stone reveals with overhanging sill and drip edge.
 sw=.134 if detail else .075
 for s in [-1,1]:
  box(trim,x+s*(a+.5*sw),-.053,z+hh/2,sw,.151,hh)
  box(frame,x+s*(a-.04),fy,z+hh/2,.081,.094,hh)
  if detail:box(pin,x+s*(a-.091),fy-.024,z+hh/2,.022,.042,hh)
 box('Kalk',x,-.052,z-.073,w+.47,.56,.146)
 box(trim,x,-.093,z-.181,w+.26,.25,.068)
 box(frame,x,fy,z+.042,w,.1,.084)
 if detail:
  box('Zink',x,-.036,z+.005,w+.17,.463,.029)
  box('Zink',x,-.269,z-.015,w+.17,.028,.052)
  for s in [-1,1]:box(trim,x+s*(a-.133),-.084,z-.246,.136,.239,.116)
 def pane(points,colour):
  dx=W.uniform(-.021,.021);dz=W.uniform(-.017,.017)
  cx=sum(q[0] for q in points)/len(points);cz=sum(q[1] for q in points)/len(points)
  add('Scheibe'+str(colour),[(u,y+(u-cx)*dx+(v-cz)*dz,v) for u,v in points],[tuple(range(len(points)))])
 cols=8 if factory else (4 if w>=1.55 else 2)
 rows=7 if factory else (max(2,min(6,round(hh/.555))) if detail else 2)
 if villa:cols=4 if w>1.6 else 2;rows=3
 startTone=W.choice([0,2,2,2,3,4,5])
 for i in range(cols):
  left=x-a+i*w/cols;right=left+w/cols
  if i:
   major=i==cols//2
   box(frame,left,fy-.004,z+hh/2,.079 if major else .03,.105 if major else .045,hh)
   if major:box(pin,left,fy-.066,z+hh/2,.024,.027,hh)
  for j in range(rows):
   lo=z+hh*j/rows;hi=lo+hh/rows
   tone=max(0,min(7,startTone+W.choice([-1,0,0,0,1,2])+(1 if j==rows-1 else 0)))
   pane([(left,lo),(right,lo),(right,hi),(left,hi)],tone)
 for j in range(1,rows):
  major=j==rows-1
  box(frame,x,fy-.003,z+hh*j/rows,w,.1 if major else .048,.072 if major else .032)
  if major and detail:box(pin,x,fy-.065,z+hh*j/rows+.017,w,.028,.019)
 box(frame,x,fy,b-.026,w,.105,.068)
 if arch:
  N=16 if factory else 8
  def pt(i,k=0):return (x+(a+k)*cos(i*pi/N),b+(arch+k)*sin(i*pi/N))
  for i in range(N):
   u,v=pt(i);p,q=pt(i+1)
   if deep:prism(trim,[(u,v),(u,z+h+.006),(p,z+h+.006),(p,q)],.204,.408)
   prism(trim,[pt(i),pt(i,sw),pt(i+1,sw),pt(i+1)],-.059,.185)
   prism(frame,[pt(i,-.047),pt(i),pt(i+1),pt(i+1,-.047)],fy,.102)
   if factory:
    pane([(x,b),(u,v),(p,q)],W.choice([1,4,6,7]))
    if i%2==0:rod(frame,(x,fy,b),(u,fy,v),.027,n=6)
    rod(pin,(x+.51*(u-x),fy,b+.51*(v-b)),(x+.51*(p-x),fy,b+.51*(q-b)),.026,n=6)
   else:
    pts=[(u,b),(u,v),(p,q),(p,b)]
    if i==0:pts.pop(0)
    if i==N-1:pts.pop()
    pane(pts,4)
    if i>0 and i%2==0:box(frame,u,fy,(b+v)/2,.032,.06,v-b)
  if detail:
   prism('Kalk',[(x-.082,z+h-.034),(x+.082,z+h-.034),(x+.12,z+h+.201),(x-.12,z+h+.201)],-.127,.19)
 else:
  box(trim,x,-.07,b+.093,w+.41,.218,.186)
  if villa:box('Kalk',x,-.1,b+.228,w+.58,.34,.102)
