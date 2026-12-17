# Eichbaum Mannheim, freier Nachbau nach der Werksansicht von 1927
import bpy, math, random, os, sys
from math import sin,cos,pi,sqrt,atan2
from mathutils import Vector, Matrix
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent
OUT=P.parent/'Edition';D=P/'data'
R=random.Random(1927)
U=R.uniform
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.name='Eichbaum • Mannheim um 1927'
sc.unit_settings.system='METRIC'
bpy.context.preferences.filepaths.save_version=0
def rgb(h):
 return tuple(((v/255+.055)/1.055)**2.4 for v in bytes.fromhex(h))+(1,)
palette=dict(Klinker='aa6047',Ocker='d69b62',Brand='834535',Biberschwanz='a14732',Zinnober='b75938',Schiefer='465566',Granit='aaa094',Strasse='857e76',Sockel='887060',Kalk='edd4aa',Sand='d9b786',Licht='fff1cf',Lehm='c49b71',Creme='f6e5bb',Kupfer='518477',Moos='6c8862',Gras='788948',Kohle='303035',Zink='657078',Blech='818785',Eisen='30393a',Glas='354753',Himmel='67808a',Schimmer='496270',Dunkel='20272b',Tor='2d594d',Flasche='124239',Gold='c0974e',Messing='e7bb67',Holz='67422f',Brett='ab7344',Eiche='c48b51',Reif='3f4544',Schwarz='292427',Fuchs='83452d',Braun='503124',Falbe='b99674',Leder='452b22',Haut='ce926a',Blau='3b5263',Rot='97362b',Weiss='eee9dc',Laub1='4e713b',Laub2='78933e',Laub3='94a642',Laub4='435f35',Laub5='688442',Laub6='a0ac53',Kies='c9b698',Beet='645036',Basis='163c37',Tisch='dfd6c6')
mats={}; tiles={}
for name,col in palette.items():
 mat=bpy.data.materials.new(name); mat.use_nodes=True; mats[name]=mat
 mat.diffuse_color=rgb(col); tree=mat.node_tree; bs=tree.nodes.get('Principled BSDF')
 bs.inputs['Base Color'].default_value=rgb(col)
 bs.inputs['Roughness'].default_value=.28 if name in ['Glas','Himmel','Schimmer','Gold','Messing'] else .78
 if name in ['Kupfer','Gold','Messing','Eisen','Zink','Reif']:bs.inputs['Metallic'].default_value=.48
# Scanned, repeating CC0 PBR surfaces from Poly Haven.
mapping={
'Klinker':('factory_brick',1.9),'Ocker':('brick_wall_07',1.93),'Brand':('brick_wall_11',4.3),
'Biberschwanz':('clay_roof_tiles_03',3.3),'Zinnober':('clay_roof_tiles',4.1),'Schiefer':('grey_roof_tiles',3.2),
'Granit':('cobblestone_floor_05',1.64),'Strasse':('cobblestone_03',2.45),'Sockel':('large_sandstone_blocks',3.25),
'Kalk':('grey_plaster_02',1.98),'Sand':('old_sandstone_02',2.16),'Lehm':('old_sandstone_02',2.2),'Creme':('grey_plaster_02',2.25),
'Gras':('grass_path_2',2),'Kies':('leaf_scattered_gravel',2.3),'Brett':('oak_wood_planks',1),'Eiche':('oak_wood_planks',1.1),'Holz':('oak_wood_planks',1.32),
'Tor':('oak_wood_planks',1.64),'Flasche':('oak_wood_planks',1.4)}
def imagefile(path,raw=False):
 im=bpy.data.images.load(str(path),check_existing=True)
 if raw:im.colorspace_settings.name='Non-Color'
 return im
for k,(asset,scale) in mapping.items():
 tiles[k]=scale
 mat=mats[k];nt=mat.node_tree;link=nt.links.new;bs=nt.nodes.get('Principled BSDF')
 for j,(what,inp) in enumerate([('Diffuse','Base Color'),('Rough','Roughness'),('nor_gl','Normal')]):
  tex=nt.nodes.new('ShaderNodeTexImage');tex.location=(-1020,350-j*340);tex.image=imagefile(D/(asset+'_'+what+'.jpg'),j>0)
  out=tex.outputs[0]
  if j==2:
   node=nt.nodes.new('ShaderNodeNormalMap');node.location=(-270,-290);node.inputs[0].default_value=.92
   link(out,node.inputs['Color']);out=node.outputs[0]
  link(out,bs.inputs[inp])
for k in ('Glas','Schimmer','Himmel','Dunkel'):
 bs=mats[k].node_tree.nodes.get('Principled BSDF')
 bs.inputs['Base Color'].default_value=rgb(dict(Glas='192128',Schimmer='2c3638',Himmel='424b4c',Dunkel='141a1b')[k])
 bs.inputs['Roughness'].default_value=.126;bs.inputs['Metallic'].default_value=.38
for k,h in [('Kupfer','466d63'),('Zink','53575b'),('Gold','875d34'),('Messing','c69350'),('Fuchs','70361f'),('Braun','382519'),('Haut','b67c5b'),('Leder','2e1d17'),('Eisen','232423'),('Kies','786c57'),('Laub1','384620'),('Tisch','7f8275')]:
 mats[k].node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=rgb(h)

V=[];F=[];I=[]; names=[]; root=sc.collection
T=Matrix.Identity(4)
def local(x=0,y=0,z=0,ang=0):
 global T
 T=Matrix.Translation((x,y,z))@Matrix.Rotation(ang,4,'Z')
def group(n):
 global coll
 flush();local();coll=bpy.data.collections.new(n);root.children.link(coll)
def flush(label=None):
 if not F:return
 me=bpy.data.meshes.new(label or coll.name)
 me.from_pydata(V,[],F)
 for k in names:me.materials.append(mats[k])
 me.polygons.foreach_set('material_index',np.array(I,dtype='i'))
 me.update()
 if True:
  uv=me.uv_layers.new(name='Meter')
  ids=np.empty(len(me.loops),'i');me.loops.foreach_get('vertex_index',ids)
  pts=np.array(V)[ids];norm=np.empty(len(F)*3,'f');me.polygons.foreach_get('normal',norm);norm=norm.reshape(-1,3)
  n=np.repeat(norm,[len(f) for f in F],axis=0); vert=abs(n[:,2])<.45
  a=np.where(abs(n[:,0])>abs(n[:,1]),pts[:,1],pts[:,0]);b=pts[:,2]
  size=np.repeat([tiles.get(names[i],4) for i in I],[len(f) for f in F])
  tex=np.stack([np.where(vert,a,pts[:,0]),np.where(vert,b,pts[:,1])],1)/size[:,None]
  # Project tile rows across each ridge. Use the same physical pitch on both slopes.
  slope=(abs(n[:,2])>.25)&(abs(n[:,2])<.997)
  sel=slope&(abs(n[:,0])>abs(n[:,1]))
  tex[sel,0]=pts[sel,1]*np.sign(n[sel,0])/size[sel]
  tex[slope,1]=pts[slope,2]/np.sqrt(1-n[slope,2]**2)/size[slope]
  tex[~np.isfinite(tex)]=0
  uv.data.foreach_set('uv',tex.astype('f').ravel())
 obj=bpy.data.objects.new(me.name,me);coll.objects.link(obj)
 if 'Pferdekörper' in obj.name:
  obj.data.remesh_voxel_size=.024
  bpy.context.view_layer.objects.active=obj
  obj.select_set(True);bpy.ops.object.voxel_remesh();obj.select_set(False)
  sm=obj.modifiers.new('Anatomie','SMOOTH');sm.factor=.87;sm.iterations=6
  bpy.ops.object.modifier_apply(modifier=sm.name)
  for f in obj.data.polygons:f.use_smooth=True
 if 'Bierfuhrwerk' in obj.name or 'Belegschaft' in obj.name or 'Eichenfässer' in obj.name:
  for f in obj.data.polygons:
   if me.materials[f.material_index].name in ('Haut','Fuchs','Braun','Schwarz','Blau','Leder','Weiss','Brett','Messing','Falbe','Reif') and len(f.vertices)<5:f.use_smooth=True
 V.clear();F.clear();I.clear();names.clear()
def add(mat,pts,faces):
 if mat not in names:names.append(mat)
 off=len(V);V.extend(tuple(T@Vector(p)) for p in pts);F.extend(tuple(off+j for j in f) for f in faces);I.extend([names.index(mat)]*len(faces))
cube=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
def box(m,x,y,z,w,d,h):
 add(m,[(x+i*w/2,y+j*d/2,z+k*h/2) for k in (-1,1) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]],cube)
def rod(m,p,q,r,r2=None,n=9):
 p,q=Vector(p),Vector(q);v=(q-p).normalized()
 a=v.orthogonal().normalized();b=v.cross(a);r2=r if r2 is None else r2
 pts=[c+(a*cos(i*2*pi/n)+b*sin(i*2*pi/n))*rad for c,rad in [(p,r),(q,r2)] for i in range(n)]
 add(m,pts,[tuple(reversed(range(n))),tuple(range(n,n*2))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)])
def cyl(m,x,y,z,r,h,r2=None,n=16):rod(m,(x,y,z),(x,y,z+h),r,r2,n)
def oval(m,x,y,z,l,w,h,ang=0,n=10,s=6,noise=0):
 pts=[];f=[]
 for j in range(s+1):
  lat=(j/s-.5)*3.125
  for i in range(n):
   t=2*pi*(i+.22*(j%2))/n;rr=U(1-noise,1+noise) if noise else 1
   a,b,c=l*cos(t)*cos(lat)*rr,w*sin(t)*cos(lat)*rr,h*sin(lat)*rr
   pts.append((x+a*cos(ang)-c*sin(ang),y+b,z+c*cos(ang)+a*sin(ang)))
   if j<s:
    k=j*n+i;v=j*n+(i+1)%n;f.extend([(k,v,k+n),(v,v+n,k+n)])
 add(m,pts,f+[tuple(reversed(range(n))),tuple(range(n*s,n*(s+1)))])
def prism(m,poly,y,d):
 n=len(poly);add(m,[(x,y+j*d/2,z) for j in [-1,1] for x,z in poly],[tuple(range(n)),tuple(reversed(range(n,2*n)))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)])
font=bpy.data.fonts.load('/usr/share/fonts/noto/NotoSerif-Bold.ttf');font.pack()
def text(m,word,x,y,z,width,ang=0,depth=.022):
 cu=bpy.data.curves.new(word,'FONT');cu.body=word;cu.font=font;cu.align_x='CENTER';cu.align_y='CENTER';cu.extrude=depth;cu.resolution_u=5
 ob=bpy.data.objects.new(word,cu);coll.objects.link(ob);cu.materials.append(mats[m])
 ob.matrix_world=T@Matrix.Translation((x,y,z))@Matrix.Rotation(ang,4,'Z')@Matrix.Rotation(pi/2,4,'X')
 bpy.context.view_layer.update();ob.scale*=width/max(ob.dimensions.x,.01)
def hip(m,x,y,z,w,d,h,inset,side=0):
 topw=max(.05,w-2*inset);topd=max(.05,d-2*side)
 add(m,[(x+a*ww/2,y+b*dd/2,k) for k,ww,dd in [(z,w,d),(z+h,topw,topd)] for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]],cube)
def roof(m,w,d,z,h,axis=False,wall='Klinker',hipped=False):
 global T
 old=T.copy()
 if axis:T=T@Matrix.Rotation(pi/2,4,'Z');w,d=d,w
 if not hipped:
  for a in [-1,1]:
   p=[(-d/2,0),(d/2,0),(0,h)]
   add(wall,[(a*w/2,y,z+t) for y,t in p],[(0,1,2) if a>0 else (0,2,1)])
 hip(m,0,0,z,w+.76,d+.72,h,d*.35 if hipped else 0,d/2+.36)
 length=w+.76-(d*.7 if hipped else 0)
 rod('Brand' if m!='Schiefer' else 'Zink',(-length/2,0,z+h),(length/2,0,z+h),.13)
 for a in [-1,1]:
  rod('Zink',(-w/2-.35,a*(d/2+.34),z),(w/2+.35,a*(d/2+.34),z),.1)
  for b in [-1,1]:cyl('Zink',a*(w/2-.36),b*(d/2+.23),.1,.075,z-.1,n=7)
 T=old
def old_window(x,z,w,h,arch=.28,door=False,trim='Sand',frame='Eisen',large=False):
 # z is sill height. Local facade faces -Y
 a=w/2;b=z+h-arch;mat=R.choice(['Glas','Schimmer','Glas','Himmel','Schimmer','Dunkel'])
 def arc(t,y):return (x+a*cos(t),y,b+arch*sin(t))
 if arch:
  poly=[(x-a,z),(x+a,z)]+[(x+a*cos(i*pi/10),b+arch*sin(i*pi/10)) for i in range(11)]
  prism('Tor' if door else mat,poly,-.048,.095)
  for i in range(9):
   t=i*pi/9;u=t+pi/9
   poly=[(x+(a+k)*cos(v),b+(arch+k)*sin(v)) for k,v in [(0,t),(.17,t),(.17,u),(0,u)]]
   prism('Kalk' if i==4 else trim,poly,-.092,.2)
 else:
  box('Tor' if door else mat,x,-.05,z+h/2,w,.1,h);box(trim,x,-.12,b+.08,w+.36,.26,.16)
 for i in [-1,1]:box(trim,x+i*(a+.06),-.075,(z+b)/2,.12,.17,b-z)
 box('Kalk',x,-.12,z-.075,w+.48,.35,.15)
 if door:
  for i in range(1,12):box('Flasche',x+w*(i/12-.5),-.11,(z+b)/2,.026,.037,b-z)
  for i in [-1,1]:
   for k in [.19,.76]:box('Eisen',x+i*a*.76,-.15,z+(b-z)*k,a*.43,.08,.08)
   oval('Messing',x+i*.105,-.18,z+1,.055,.05,.055,n=6,s=3)
  box('Eisen',x,-.14,(z+b)/2,.065,.09,b-z)
 else:
  for i in ([-.5,0,.5] if large else [0]):
   end=b+sqrt(1-i*i)*arch
   box(frame,x+a*i,-.118,(z+end)/2,.055,.064,end-z)
  for i in ([.25,.5,.75] if large else [.64]):box(frame,x,-.116,z+i*(b-z),w,.068,.055)
 if arch:box(frame,x,-.12,b,w,.066,.069)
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

def face(x,y,w,d,k):
 a=k*pi/2;v=(d if k%2==0 else w)/2
 local(x+sin(a)*v,y-cos(a)*v,0,a);return w if k%2==0 else d
def build(name,x,y,w,d,h,n,bays,end,wall='Klinker',tile='Biberschwanz',rise=3,axis=False,doors=(),trim='Sand',style='normal',sides=(0,1,2,3),hips=False):
 global facade
 group(name);local(x,y);box(wall,0,0,h/2,w-.86,d-.86,h)
 box('Sockel',0,0,.48,w+.28,d+.28,.96)
 for z,dp,sz,c in [(1,.34,.15,trim),(h-.52,.4,.2,trim),(h-.18,.66,.28,'Kalk')]:
  box(c,0,0,z,w+dp,d+dp,sz)
 if rise:roof(tile,w,d,h,rise,axis,wall,hips)
 else:
  box('Zink',0,0,h+.025,w+.18,d+.18,.15)
  for a in [-1,1]:
   box(trim,0,a*d/2,h+.21,w+.27,.25,.46);box(trim,a*w/2,0,h+.21,.25,d,.46)
 for k in sides:
  facade=[];l=face(x,y,w,d,k);N=end if k%2 else bays;step=(l-.9)/N
  high=(h-1.42)/n
  for j in range(n):
   z=1.35+j*high
   if j and style not in ('malt','simple'):box(trim,0,-.08,z-.65,l+.15,.23,.15)
   for i in range(N):
    xx=(i-(N-1)/2)*step
    gate=(k,i) in doors and j==0
    if gate:window(xx,.13,min(3.35,step*.78),min(4.05,high+.55),.45,True,trim);continue
    wide=min(step*.52,2.1)
    if style=='simple' and k in [1,3] and i%2:continue
    if style=='long' and j==n-1 and i<6 and k==0:wide=step*.72
    if style=='malt' and k%2:wide=1.18
    wh=min(high*.7,3.8) if style!='simple' else min(1.6,high*.61)
    window(xx,z+.18,wide,wh,0 if style in ['villa','simple'] else min(.32,wh*.16),False,trim,'Kalk' if style=='villa' else 'Eisen',wh>2.65 or wide>2.5)
  finish_wall(l,h,wall)
  for i in range(N+1):
   if i not in (0,N) and not (style in ('malt','long','brew') and (i%2==1 or style!='malt')):continue
   xx=(i-N/2)*step
   box(trim if style in ('villa','brew') else wall,xx,-.13,h/2,.44,.32,h-.38)
   for z in [1.12,h-.66]:box(trim,xx,-.18,z,.64,.44,.24)
  if style in ('malt','brew','villa'):
   for i in range(int(l/.56)):box(trim,-l/2+.28+i*.56,-.168,h-.78,.23,.36,.33)
 flush(name+' • Fassade');local(x,y)
def flue(x,y,z):
 box('Brand',x,y,z+.9,.62,.72,2.8);box('Sand',x,y,z+2.18,.78,.85,.22);box('Kohle',x,y,z+2.305,.48,.54,.04)
# Käfertaler Straße, Villa and the stepped gable
group('01 • Sockel und Pflaster')
box('Basis',0,-2,-1.23,123,142,2.1);box('Gold',0,-2,-.48,123.15,142.15,.14)
box('Granit',0,4,-.14,122.9,129.8,.28)
box('Strasse',0,-66.95,-.135,122.9,12.1,.27)
for y in [-59.4,-72]:
 box('Kies',0,y,.07,122.9,2 if y==-72 else 3,.14)
 for i in range(-61,62):box('Sockel',i,y+(1 if y==-72 else -1.5),.09,.983,.26,.18)
for a in [-1,1]:
 for b in [-1,1]:box('Eisen',0,-66+a*1.7+b*.5,.014,122.9,.068,.035)
for x in range(-55,60,11):
 for y in [-60.2,-71.5]:cyl('Eisen',x,y,.14,.29,.02)
build('02 • Direktorenvilla',-38,-36,19,14,9.3,2,5,4,'Kalk','Schiefer',4,False,[(0,2),(2,2)],'Lehm','villa',hips=True)
for x in [-5.7,5.7]:flue(x,1,11.6)
local(-38,-43.8)
box('Creme',0,0,5.63,7.8,1.8,11.26)
prism('Creme',[(-3.9,11.26),(3.9,11.26),(0,13.55)],0,1.8)
for i in [-1,1]:
 p=(i*4.25,-1.16,11.2);q=(0,-1.16,13.76)
 rod('Kalk',p,q,.19,n=6)
 add('Schiefer',[p,q,(0,3.8,13.76),(i*4.25,3.8,11.2)],[(0,1,2,3) if i<0 else (3,2,1,0)])
local(-38,-44.71);window(0,1.03,1.85,3.25,.25,True,'Lehm')
for i in [-1,1]:
 for yy,zz in [(-2.16,.83),(-.12,1.93)]:cyl('Eisen',i*1.68,yy,.02,.048,zz)
 window(2.42*i,1.42,1.22,2.47,0,False,'Lehm','Kalk')
 window(.77*i,9.4,1.05,1.95,.16,False,'Lehm','Kalk')
 for z in [1.35,5.5]:box('Lehm',3.65*i,-.12,z+1.6,.38,.35,3.9)
 rod('Eisen',(i*1.68,-2.16,.83),(i*1.68,-.12,1.93),.052)
for i in [-1,0,1]:window(i*2,5.62,1.47,2.72,.23,False,'Lehm','Kalk')
for i in range(6):box('Sand',0,-.17-i*.335,(6-i)*.084,3.4,.34,(6-i)*.168)
box('Kalk',0,-.84,5.21,6,1.7,.32)
for i in range(21):cyl('Eisen',i*.282-2.82,-1.59,5.3,.032,.93,n=6)
box('Eisen',0,-1.59,6.23,5.8,.09,.1)
for x in [-2.7,2.7]:cyl('Kalk',x,-1.42,.12,.17,5.03)
build('03 • Westflügel',-53.6,-29,12,28,5.35,1,3,6,'Ocker','Biberschwanz',2.45,True,[(0,0),(1,3)],style='simple')
build('04 • Giebelhaus',-14,-40,13.6,34,14.4,3,4,11,'Ocker','Biberschwanz',5.1,True,[(1,3),(3,7)],'Kalk',sides=(1,2,3))
local(-14,-57.2)
box('Kalk',0,.242,7.18,13.8,.062,14.36)
for i in range(6):
 w=13.8-2.1*i
 box('Kalk',0,0,14.36+i*1.11+.555,w,.58,1.11);box('Brand',0,0,15.48+i*1.11,w+.15,.79,.155)
local(-14,-57.5);facade=[]
for j,(z,N,h) in enumerate([(1.57,4,2.98),(6.25,4,2.28),(9.82,4,2.29),(13.33,2,2.17)]):
 if j==3:finish_wall(13.8,14.36,'Kalk')
 for k in range(N):window((k-(N-1)/2)*3.02,z,1.63,h,.25,False,'Brand')
for z in [1,5.5,12.7]:box('Lehm',0,-.12,z,13.86,.24,.21)
for a in [-1,1]:box('Sand',6.55*a,-.14,7.32,.42,.3,14.42)
for y in [-50,-33,-25]:flue(-2,y+57.5,18.3)
build('05 • Mälzerei an der Straße',21,-40,28,32,21.5,4,8,9,'Ocker',rise=0,doors=[(3,3),(2,2)],trim='Kalk',style='malt')
for k in range(4):
 l=face(21,-40,28,32,k)
 for z in [5.82,19.94,21.64]:box('Kalk',0,-.16,z,l+.51,.42,.2)
 for i in range(int(l/1.03)):box('Brand',i*1.03-l/2+.5,-.156,20.36,.42,.095,.47)
local(21,-54.4);box('Kalk',0,0,5.92,19,.45,1.38);text('Flasche','E I C H B A U M',0,-.25,5.94,12)
for i in [-1,1]:
 for x in [-8,0,8]:
  if x==-8:continue
  local(21+x,-40+i*6,21.57);box('Eisen',0,0,.29,5.35,3.36,.52);roof('Himmel',5.6,3.46,.56,.91,wall='Zink')
  for j in range(-2,3):
   for a in [-1,1]:rod('Zink',(j,0,1.51),(j,2.08*a,.59),.051)
def stack(x,y,z,h,r,label):
 group(label);local(x,y,z)
 cyl('Brand',0,0,0,r*1.29,h*.1,r*1.24,12)
 cyl('Klinker',0,0,h*.09,r,h*.91,r*.555,38)
 for i in range(1,13):
  f=.09+i*.07
  cyl('Eisen',0,0,h*f,r*(1-(f-.09)*.488)+.029,.089,n=38)
 for f,s,t,m in [(.09,1.29,.34,'Kalk'),(.93,.64,.24,'Brand'),(.955,.62,.24,'Sand'),(.97,.65,.42,'Brand'),(.985,.68,.39,'Klinker'),(.998,.67,.2,'Brand'),(1.002,.53,.06,'Kohle')]:
  cyl(m,0,0,h*f,r*s,t,n=38)
 for i in range(1,int(h*2.35)):
  z0=i*.42;a=r*(1-(z0/h-.09)*.488)
  box('Reif',0,a+.05,z0,.48,.19,.04)
stack(13,-36,21.58,26,1.56,'06 • Darrenschlot')
local(11,-50,21.55)
cyl('Ocker',0,0,0,1.61,10.38,1.28,24)
for z in [1,8.9,9.52,10.18]:cyl('Brand',0,0,z,1.62 if z==1 else 1.43,.17,n=24)
cyl('Zink',0,0,10.32,1.38,1.54,.87,24)
rod('Zink',(0,0,11.76),(0,1.54,12.59),.87,.82,22)
rod('Eisen',(0,1.54,12.59),(0,1.67,12.66),.85,n=22)
for y in [-50,-33]:
 local(-14,y,0)
 box('Ocker',-4.9,0,16.09,2.38,2.66,2.55)
 hip('Schiefer',-4.9,0,17.36,2.72,3.04,.93,1.36,1.52)
 local(-20.1,y,0,-pi/2);window(0,15.78,1.59,1.15,.11,False,'Kalk')
build('07 • Zwischenbau',-10,-15,23,15,12.9,3,6,4,'Klinker',rise=0,doors=[(1,1),(3,2)],style='simple')
build('08 • Aufzug und Packerei',-27,-14,10.6,13,10.35,2,3,4,'Ocker',rise=0,doors=[(0,1)])
local(-27,-14,10.45)
box('Klinker',0,0,2.1,4,4,4.2);box('Sand',0,0,4.17,4.56,4.56,.36);hip('Schiefer',0,0,4.34,4.9,4.9,1.3,2.45,2.45)
for k in range(4):
 face(-27,-14,4,4,k);window(0,11.38,2.45,1.95,0)
build('09 • Langer Speicher',-1,4,90,13,10.85,2,19,3,'Kalk','Biberschwanz',3.73,False,[(0,i) for i in [3,10,16]]+[(2,i) for i in [2,6,9,13,17]],'Ocker','long')
for i in [-41,-26,27,38]:flue(i,.8,13.96)
local(-1,4,14.1);box('Holz',0,0,.57,47,1.56,1.2)
for i in range(59):
 for a in [-1,1]:box('Eisen',i*.79-22.9,a*.8,.7,.62,.07,.63)
roof('Schiefer',47,1.7,1.18,.54,wall='Holz')
build('10 • Verwaltung am Hof',-52,-8,14,12,10.3,3,4,3,'Kalk','Schiefer',3.7,False,[(0,1)],'Lehm','villa',hips=True)
for x in [-4,0,4]:
 local(-52+x,-12.63,10.42);box('Lehm',0,0,.88,1.74,1.9,1.76);roof('Schiefer',1.86,2.25,1.76,.73,True,'Kalk')
 local(-52+x,-13.59);window(0,10.65,1.24,1.28,0)
build('11 • Hofwerkstatt',-38.8,-11,12,6,4.88,1,3,2,'Ocker',rise=1.6,doors=[(0,0)],style='simple')
build('12 • Maschinenhalle',14,43,35,17,7.85,1,9,4,'Kalk',rise=0,doors=[(0,5),(0,8)],trim='Ocker',style='brew')
local(14,43,7.99)
for y in [-4,4]:
 box('Zink',0,y,.32,30,4.45,.65);hip('Schimmer',0,y,.64,30,4.55,1.66,0,2.28)
 for i in range(21):
  for a in [-1,1]:rod('Zink',(i*1.48-14.8,y,2.34),(i*1.48-14.8,y+a*2.28,.65),.058)
build('13 • Altes Sudhaus',-15,44,22,19,19.8,3,3,4,'Ocker',rise=0,doors=[(3,1)],trim='Kalk',style='brew',sides=(1,2,3))
local(-15,34.5);facade=[]
for j in [-1,0,1]:
 x=j*7
 window(x,1.12,3,3.42,.45,j==1,'Kalk',large=True)
 window(x,5.88,3.85,5.6,1.79,False,'Kalk',large=True)
 for a in [-1,1]:window(x+a*.94,14.12,1.54,2.92,.49,False,'Kalk')
 for i in range(-2,3):window(x+i,18.23,.56,.94,.18,False,'Sand')
finish_wall(22,19.8,'Ocker')
for x in [-10.47,-3.5,3.5,10.47]:
 box('Klinker',x,-.21,10.29,.86,.54,20.58)
 for z in [1.15,5,13.22,17.73,20.46]:box('Kalk',x,-.28,z,1.12,.74,.34)
 hip('Kupfer',x,-.24,20.63,1.15,.83,.66,.57,.4)
for z in [5,13.24,17.69]:box('Kalk',0,-.16,z,22.3,.32,.27)
box('Kalk',0,-.56,12.84,18,.26,1.47);text('Flasche','EICHBAUM-BRAUEREI',0,-.725,12.82,15.2)
for x in [-20,-10]:
 local(x,44,19.85);cyl('Brand',0,0,0,1.52,1.2,1.32);cyl('Kupfer',0,0,1,1.31,3.42,1.03,24)
 for z in [1.35,3.72,4.33,4.78]:cyl('Messing',0,0,z,1.32,.13,n=24)
 cyl('Dunkel',0,0,4.35,1.13,.91);cyl('Kupfer',0,0,5.19,1.55,1.68,.09,24);cyl('Gold',0,0,6.78,.09,.7)
 for i in range(10):cyl('Zink',1.13*cos(i*pi/5),1.13*sin(i*pi/5),4.3,.055,1.03,n=6)
build('14 • Kesselhaus',-15,60,27,12,8.5,1,6,3,'Klinker','Schiefer',2.25,doors=[(3,1)],style='brew')
stack(-25,55,0,46,1.74,'15 • Kraftwerkskamin')
stack(-28.5,37,0,24,1.09,'16 • Nebenkamin')
build('17 • Kühlhaus',12,60,25,11,10.6,2,6,3,'Ocker',rise=0,doors=[(0,1)],style='simple')
local(12,60,10.87);box('Kalk',0,-3.8,1.33,23,1.17,2.66);text('Brand','EICHBAUM   MANNHEIM',0,-4.41,1.35,20.6)
build('18 • Remise',-51,43,13,43,5.75,1,3,9,'Klinker','Zinnober',2.96,True,[(1,i) for i in range(9)]+[(0,1)],style='simple')
build('19 • Pferdeställe',51,35,14,55,5.48,1,3,11,'Ocker','Biberschwanz',3.25,True,[(3,i) for i in [0,3,6,9]]+[(0,1)],style='simple')
build('20 • Fasshalle',48,-15,17,36,6.12,1,4,8,'Klinker','Schiefer',2.28,True,[(0,1),(0,2),(3,3),(3,5)],style='simple')
build('21 • Böttcherei',37,56,11,19,6.4,1,3,4,'Klinker','Zinnober',2.2,True,[(0,1)],style='simple')
group('22 • Verladung')
for x,y,l,z in [(23,34.35,16,4.9),(-1,-2.66,27,5),(48,-33,8,4.35),(-15,34.32,15,5)]:
 local(x,y);box('Sockel',0,-1.5,.41,l,3,.82);box('Sand',0,-1.5,.9,l+.1,3.12,.21)
 box('Kupfer',0,-1.9,z,l+.43,3.91,.22)
 for i in range(5):
  xx=(i/4-.5)*(l-.48);cyl('Eisen',xx,-2.88,.9,.09,z-.9)
  for s in [-1,1]:rod('Eisen',(xx,-2.88,z-1.21),(xx+s*.91,-2.88,z-.09),.068)
 for i in range(5):box('Sockel',-l*.5+1,-3.21-i*.32,.094*(5-i),1.99,.33,.188*(5-i))
# Courtyard details and draft teams
def barrel(x,y,z=0,s=1):
 for i in range(16):
  t=2*pi*i/16
  for za,zb,ra,rb in [(.02,.48,.326,.388),(.48,.944,.388,.326)]:
   rod('Holz',(x+s*ra*cos(t),y+s*ra*sin(t),z+za*s),(x+s*rb*cos(t),y+s*rb*sin(t),z+zb*s),.005*s,n=4)
 for a,b,r,t in [(0,.12,.32,.35),(.12,.48,.35,.386),(.48,.84,.386,.35),(.84,.96,.35,.32)]:
  cyl('Brett',x,y,z+a*s,r*s,(b-a)*s,t*s,14)
 for a,r in [(.065,.344),(.23,.372),(.73,.372),(.88,.344)]:cyl('Reif',x,y,z+a*s,r*s,.046*s,n=14)
 cyl('Eiche',x,y,z+.962*s,.3*s,.014*s,n=14)
 cyl('Holz',x+.16*s,y,z+.975*s,.033*s,.015*s,n=7)
group('23 • Fasslager')
for x,y,n,d,z in [(-18,32,8,2,1.01),(23,32,7,2,1.01),(-5,-4,9,2,1.01),(5,-4,6,2,1.01),(36,22,6,6,0),(-38,24,5,4,0),(2,-35,3,7,0),(-31,-22,5,2,0),(43,-37,6,3,0),(28,29,5,2,0)]:
 for i in range(n):
  for j in range(d):
   if R.random()>.13:barrel(x+i*.85,y-j*.88,z,U(.86,1.04))
flush('Eichenfässer')
# CC0 draft horse scans / sculptures from Mint, fitted to the brewery wagon.
from mathutils.bvhtree import BVHTree
exec((P/'coat.py').read_text())
stock={}
for key in ['draft','clydesdale','percheron']:
 bpy.ops.object.select_all(action='DESELECT')
 bpy.ops.import_scene.gltf(filepath=str(P/(key+'.glb')))
 ob=next(o for o in bpy.context.selected_objects if o.type=='MESH')
 mesh=ob.data
 mesh.transform(Matrix.Rotation(pi/2,4,'Z')@Matrix.Scale(1.48,4)@ob.matrix_world)
 mesh.transform(Matrix.Translation((0,0,-min(v.co.z for v in mesh.vertices))))
 mesh.name='Kaltblut • '+key
 for poly in mesh.polygons:poly.use_smooth=True
 for mat in mesh.materials:
  mat.name='Fell • '+key
  bs=mat.node_tree.nodes.get('Principled BSDF')
  for inp in ['Metallic','Roughness']:
   for l in list(bs.inputs[inp].links):mat.node_tree.links.remove(l)
  bs.inputs['Metallic'].default_value=0;bs.inputs['Roughness'].default_value=.77;bs.inputs['Sheen Weight'].default_value=0;bs.inputs['Specular IOR Level'].default_value=.265
  for node in mat.node_tree.nodes:
   if node.type=='NORMAL_MAP':node.inputs['Strength'].default_value=.56
 stock[key]=(mesh,BVHTree.FromPolygons([v.co.copy() for v in mesh.vertices],[tuple(f.vertices) for f in mesh.polygons]))
 coatshade(mesh,stock[key][1],key)
 bpy.data.objects.remove(ob,do_unlink=True)
def horse(a,number):
 global T
 flush('Bierfuhrwerk • Wagen und Zaumzeug')
 key={1:('clydesdale','draft'),2:('percheron','percheron'),3:('draft','percheron'),4:('draft','clydesdale')}[number][int(a>0)]
 mesh,bvh=stock[key]
 original=T.copy();x=4.37+a*.137;y=.595*a;scale=.992+.018*a;ang=.026*a
 T=T@Matrix.Translation((x,y,-.021))@Matrix.Rotation(ang,4,'Z')@Matrix.Scale(scale,4)
 ob=bpy.data.objects.new(mesh.name,mesh);coll.objects.link(ob);ob.matrix_world=T
 def band(pts,r,material='Leder',closed=False):
  for p,q in zip(pts,pts[1:]+pts[:int(closed)]):rod(material,p,q,r,n=8)
 def button(p,r,m='Messing'):oval(m,*p,r,r,r,n=10,s=6)
 def ring(center,axis,r,delta=0,material='Leder'):
  c=Vector(center);u=Vector(axis).normalized();v=Vector((0,1,0));points=[]
  for j in range(48):
   t=j*pi/24;d=u*cos(t)+v*sin(t);pt,normal,idx,dist=bvh.ray_cast(c,d,1.3)
   radius=dist if pt is not None else .21
   if center[0]==.518:radius=min(radius,.42 if d.z<0 else .58)
   points.append(c+d*(radius+delta))
  for _ in range(2):points=[.5*p+.25*(points[i-1]+points[(i+1)%48]) for i,p in enumerate(points)]
  band(points,r,material,True)
  return points
 def skin(x,z,b,off=.012):
  p,_,_,_=bvh.ray_cast(Vector((x,b*.76,z)),Vector((0,-b,0)),.76)
  return Vector((x,p.y+b*off if p is not None else .12*b,z))
 def strap(pairs,b,r,offset=.011):
  pts=[]
  for (x1,z1),(x2,z2) in zip(pairs,pairs[1:]):
   for j in range(6):
    t=j/6;pts.append(skin(x1+(x2-x1)*t,z1+(z2-z1)*t,b,offset))
  pts.append(skin(*pairs[-1],b,offset));band(pts,r);return pts
 # Noseband, neck collar and girth follow actual mesh intersections.
 nose=ring((1.257,0,1.867),(.81,0,.585),.019,.007)
 collar=ring((.518,0,1.552),(-.465,0,1),.059,.017)
 ring((.518,0,1.552),(-.465,0,1),.012,.074,'Messing')
 girth=ring((-.155,0,1.335),(-.06,0,1),.035,.007)
 ring((-.19,0,1.335),(-.06,0,1),.013,.018,'Brett')
 for b in (-1,1):
  idx=12 if b==1 else 36
  if key!="percheron":
   xx,zz=(1.161,2.173) if key=="draft" else (1.143,2.15)
   eye=skin(xx,zz,b,.005)
   oval("Augen",*eye,.029,.022,.021,-.085,n=16,s=8)
   button(eye+Vector((.008,.018*b,.007)),.0046,"Glanz")
   muzzle=skin(1.35 if key=="draft" else 1.335,1.862,b,.004)
   oval("Augen",*muzzle,.024,.014,.032,-.51,n=12,s=6)
  cheek=strap([(1.235,1.876),(1.046,1.993),(.888,2.1),(.89,2.245),(.94,2.348)],b,.016)
  band([nose[idx],cheek[0]],.018)
  for q in [nose[idx],cheek[11],cheek[17]]:button(q,.031)
  strap([(.903,2.238),(1.014,2.234),(1.108,2.218)],b,.014)
  oval('Leder',*skin(.994,2.106,b,.029),.083,.022,.088,-.22,n=12,s=6)
  trace=strap([(-1.039,1.242),(-.779,1.252),(-.316,1.271),(-.09,1.318),(.564,1.404)],b,.031,.023)
  bridge=strap([(-.73,1.25),(-.68,1.54),(-.68,1.72)],b,.021,.01)
  band([bridge[-1],skin(-.68,1.749,b),Vector((-.68,0,1.787))],.02)
  buckle=collar[idx]+Vector((0,b*.095,0))
  for q in [buckle,girth[idx]+Vector((0,b*.033,0)),trace[6],trace[-1]]:button(q,.041)
  band([trace[-1],buckle],.034)
  def relative(q):return T.inverted()@original@Vector(q)
  band([relative((1.94,y+.33*b,1.025)),Vector((-1.03,b*.448,1.106)),Vector((-.29,b*.468,1.205)),trace[-1]],.019)
  # Reins pass outside the shoulders to the bit.
  start=relative((1.98,.19*a,2.36));end=nose[idx]+Vector((0,.027*b,-.045))
  guide=Vector((.338,b*.37,1.937))
  for q,w in [(start,guide),(guide,end)]:
   line=[q.lerp(w,i/12)+Vector((0,b*.036*sin(pi*i/12),-.064*sin(pi*i/12))) for i in range(13)]
   band(line,.011)
  button(end,.023)
  if b==-a:band([trace[-1],relative((5.5,0,1.183))],.027)
 flush('Kummet und Leinen • '+key);T=original

exec((P/'actors.py').read_text())
def cart(x,y,ang,number):
 group('24.%s • Bierfuhrwerk'%number);local(x,y,.017,ang)
 box('Flasche',0,0,1.05,3.98,1.82,.22)
 for i in range(10):box('Brett',0,i*.171-.77,1.185,3.91,.16,.067)
 for a in [-1,1]:
  box('Tor',0,a*.9,1.41,4,.09,.43);box('Messing',0,a*.9,1.64,4,.11,.053)
  text('Creme','E I C H B A U M',0,a*.95,1.42,2.65,pi if a>0 else 0)
  box('Tor',a*1.95,0,1.42,.09,1.76,.46)
  for j in [-1,1]:box('Eisen',1.89*j,a*.973,1.43,.087,.07,.49)
 for i in range(4):
  for a in [-1,1]:barrel(-1.5+.764*i,a*.389,1.22,.92)
 for i,rad in [(-1.28,.678),(1.38,.543)]:
  rod('Eisen',(i,-1.23,rad),(i,1.23,rad),.087)
  for a in [-1,1]:
   box('Holz',i,.72*a,(rad+1)/2,.28,.16,1-rad)
   c=Vector((i,a*1.065,rad))
   for j in range(24):
    def rim(k):return c+Vector((cos(k*pi/12),0,sin(k*pi/12)))*(rad-.043)
    rod('Eisen',rim(j),rim(j+1),.05,n=6)
    if j%2==0:rod('Tor',c,rim(j),.039,.028,6)
   rod('Messing',c-Vector((0,.114,0)),c+Vector((0,.114,0)),.13,n=10)
 box('Holz',1.56,0,1.56,.63,1.67,.63);box('Leder',1.55,0,1.921,.64,1.68,.112)
 box('Brett',2.08,0,1.529,.397,1.22,.058)
 for a in [-1,1]:rod('Eisen',(1.83,.52*a,1.17),(2.17,.52*a,1.508),.028)
 person(1.62,0,1.2,number,True)
 rod('Brett',(1.8,0,.98),(5.63,0,1.19),.072,.048)
 for a in [-1,1]:
  horse(a,number)
cart(-10,-63.38,pi,1);cart(13,-15,-1.85,2);cart(-11,21,.14,3);cart(32,-69.43,0,4)
group('25 • Belegschaft')
for i,(x,y,a,z) in enumerate([(-2.24,-49.3,-2.38,0),(-3.44,-49.75,-.21,0),(19.9,32.36,-1,1.005),(24,30,1,0),(-18.98,32.64,-1,1.005),(-8.6,22.94,-2,0),(25.9,-59.2,.36,.14),(27.3,-59.1,-2.6,.14),(-36,-47.6,-.5,.053),(-3.57,-3.92,-1,1.005),(7,-6.8,2,0),(-38,19,0,0),(37,15,2,0),(-34,-27,.4,0),(-46,-59.2,0,.14)]):
 local(x,y,z,a);person(0,0,0,['Blau','Weiss','Lehm','Eisen'][i%4])
group('26 • Brunnen und Einfriedung')
local(26,18)
for z,r,h,m in [(0,2.37,.19,'Sockel'),(.19,1.99,.64,'Sand'),(.8,2.12,.14,'Kalk'),(.947,1.83,.014,'Kupfer'),(.95,.3,1.95,'Sockel'),(2.9,.46,.17,'Kalk')]:cyl(m,0,0,z,r,h,n=24)
oval('Kupfer',0,0,3.32,.29,.29,.29)
for i in [-1,1]:rod('Messing',(0,0,2.3),(i*.75,0,2.3),.065)
def fence(x,y,L,ang=0,solid=False):
 local(x,y,0,ang);N=max(1,round(L/3.6))
 box('Sockel',L/2,0,.32,L,.35,.64);box('Sand',L/2,0,.68,L,.48,.12)
 if solid:box('Brand',L/2,0,1.31,L,.32,1.23);box('Sand',L/2,0,1.93,L,.45,.12)
 else:
  for z in [.89,1.71]:box('Eisen',L/2,0,z,L,.077,.068)
  for i in range(int(L*4)):cyl('Eisen',i*.25,0,.72,.026,1.2,n=5)
 for i in range(N+1):
  xx=L*i/N
  box('Klinker',xx,0,1.07,.52,.52,2.14);box('Kalk',xx,0,2.13,.69,.69,.18);hip('Sand',xx,0,2.2,.64,.64,.195,.32,.32)
for a,b in [(-60,-40),(-36,-24),(-20,-7),(-5,-4),(5,60)]:fence(a,-57.91,b-a)
for a in [-60,60]:fence(a,-57.9,125,pi/2,True)
fence(-60,67,120,0,True)
for x in [-4,5]:
 local(x,-57.9);box('Ocker',0,0,1.65,.86,.86,3.3);box('Kalk',0,0,3.3,1.12,1.12,.24);oval('Sand',0,0,3.75,.39,.39,.39)
local(.5,-57.9);box('Flasche',0,0,4.91,9.3,.24,.98);text('Creme','EICHBAUM',0,-.139,4.95,6.6)
for a in [-1,1]:
 rod('Eisen',(a*4.44,0,3.24),(a*4.44,0,5.63),.079)
 rod('Eisen',(a*4.44,0,3.33),(a*2.83,0,4.52),.07)
for x in [-55,-27,-18.95,19,40,58]:
 local(x,-60,.16)
 cyl('Eisen',0,0,0,.15,.71,.12);cyl('Eisen',0,0,.71,.087,3.58,.057)
 cyl('Eisen',0,0,4.23,.14,.25,.28,6);cyl('Licht',0,0,4.48,.26,.56,.34,6);cyl('Eisen',0,0,5.04,.43,.32,.055,6)
 for i in range(6):rod('Eisen',(.26*cos(i*pi/3),.26*sin(i*pi/3),4.45),(.34*cos(i*pi/3),.34*sin(i*pi/3),5.04),.024,n=5)
group('27 • Villengarten')
local(-38,-51.8)
box('Kies',-3.68,0,.027,36.1,12,.052)
for x,w in [(-11.4,16.75),(8.2,10.6)]:
 box('Gras',x,0,.09,w,9.73,.11)
 for a in [-1,1]:
  box('Laub1',x,a*4.61,.39,w,.4,.59)
  box('Laub1',x+a*(w/2-.23),0,.39,.45,9.42,.59)
  for i in range(int(w*2)-4):
   xx=x-w/2+1+i*.5
   for j in range(7):
    px=xx+U(-.2,.2);py=a*4.15+U(-.16,.16);pz=U(.3,.57)
    cyl('Laub1',px,py,.12,.016,pz-.12,n=4)
    oval('Laub4',px,py,pz-.1,.109,.082,.14,n=6,s=4,noise=.36)
    oval(R.choice(['Rot','Creme','Messing']),px,py,pz,.064,.056,.049,n=6,s=4,noise=.24)
for a in [-1,1]:
 local(-38+a*3.1,-54.5);cyl('Sand',0,0,0,.58,.41,.38);cyl('Kalk',0,0,.41,.45,.54,.75);
 for i in range(94):
  t=U(0,6.28);r=U(.12,.59);z=U(-.45,.49)
  oval(R.choice(['Laub4','Laub1','Laub5']),r*cos(t),r*sin(t),1.41+z,.149,.158,.17,n=6,s=4,noise=.36)
plants=[]
def tree(x,y,h):plants.append((x,y,h,U(0,6.28)))
for x in [-55,-49,-44,-32,-27]:
 tree(x,-51+U(-1.5,1.5),U(4.4,7.3))
for x,y in [(42,-49),(48,-51),(56,-46),(56,-54),(37,-43),(-56,10),(-53,16),(-39,59),(35,40),(-36,46),(-32,53)]:
 tree(x,y,U(5.8,9.1))
flush()
# Convert typography for glTF and leave the architecture in named building groups.
for o in bpy.data.objects:
 if o.type=='FONT':o.select_set(True);bpy.context.view_layer.objects.active=o
bpy.ops.object.convert(target='MESH')
bpy.ops.object.select_all(action='DESELECT')
# Sparse leaf clusters follow the measured canopy of tree_small_02.
import json
group('28 • Laubbäume')
folder=D/'tree_small_02';src=json.loads((folder/'tree_small_02.gltf').read_text())
raw=(folder/'tree_small_02.bin').read_bytes()
def acc(i):
 a=src['accessors'][i];buf=src['bufferViews'][a['bufferView']]
 return np.frombuffer(raw,{5126:'f',5125:'I',5123:'H'}[a['componentType']],count=a['count']*(3 if a['type']=='VEC3' else 1),offset=buf.get('byteOffset',0)+a.get('byteOffset',0))
def meshdata(idx):
 p=src['meshes'][0]['primitives'][idx]
 v=acc(p['attributes']['POSITION']).reshape(-1,3)[:,[0,2,1]];v[:,1]*=-1
 return v,acc(p['indices']).reshape(-1,3)
v,f=meshdata(2);add('Leder',v.tolist(),f.tolist())
v,f=meshdata(0);add('Holz',v.tolist(),f.tolist())
flush('Äste und Stamm')
trunk=coll.objects[-1]
v,f=meshdata(1)
def leaves(num,scale):
 for p in v[np.random.default_rng(42).integers(0,len(v),num)].tolist():
  x,y,z=p;a=U(0,6.28);l=U(.6,1.3)*scale;w=l*.5
  ax=l*cos(a);ay=l*sin(a);nz=l*U(-.9,1.2)
  k=R.choice([1,1,2,3,4,4,5,5,6])
  add('Laub'+str(k),[(x-ax,y-ay,z-nz),(x-ay*.52,y+ax*.52,z+w*.33),(x+ax,y+ay,z+nz),(x+ay*.52,y-ax*.52,z-w*.7)],[(0,1,2),(2,3,0)])
 flush('Blattwerk')
 return coll.objects[-1]
canopy=leaves(8700,.118)
def populate(template,sites,collection):
 for x,y,h,rot in sites:
  o=template.copy();collection.objects.link(o);o.location=(x,y,.0);o.rotation_euler.z=rot;o.scale=(h/4.55,h/4.55,h/4.55)
for k,c in enumerate(['334223','4d5e22','646f29','273819','4d6029','738437']):
 mat=mats['Laub'+str(k+1)];mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=rgb(c)
for o in [trunk,canopy]:
 populate(o,plants,coll);coll.objects.unlink(o)
group('29 • Straßenraum')
for x in [-59,-36,3,34,59]:
 local(x,-71.45)
 cyl('Eisen',0,0,.1,.152,7.23,.071)
 for z in [1.01,5.7,6.63,7.12]:cyl('Zink',0,0,z,.135,.13)
 rod('Eisen',(0,0,6.36),(0,7.77,6.34),.043)
 rod('Eisen',(0,0,7.12),(0,6.95,6.34),.024)
 for y in [3.7,7.12]:
  cyl('Kalk',0,y,6,.062,.36);cyl('Eisen',0,y,6.09,.12,.064)
for y in [-67.75,-64.33]:
 for a,b in zip([-61,-59,-36,3,34,59],[-59,-36,3,34,59,61]):
  for i in range(10):rod('Reif',(a+(b-a)*i/10,y,6-.085*sin(i*pi/10)),(a+(b-a)*(i+1)/10,y,6-.085*sin((i+1)*pi/10)),.016,n=5)
local()
for x in range(-57,60,8):
 for j in range(12):box('Eisen',x+j*.046,-61.34,.005,.028,.37,.025)
for i in range(1560):
 x=U(-60,60);y=R.choice([-61.18,-70.83,-57.86])+U(-.22,.22)
 if U(0,1)<.27:y+=U(-1.2,1.2)
 z=.16 if y> -61 or y< -71 else .021
 l=U(.028,.073);add(R.choice(['Holz','Laub4','Brett','Laub5']),[(x-l,y,z),(x,y-l*.59,z+.012),(x+l,y+.037,z+.01),(x,y+l*.54,z+.012)],[(0,1,2),(0,2,3)])
flush('Fahrdraht, Rinnsteine und Laub')
# glTF accepts a texture with a constant multiplier. Set these constants on export below.
tints={'Tor':(.13,.41,.35),'Flasche':(.097,.255,.24),'Holz':(.46,.35,.3),'Kalk':(1.48,1.49,1.52),'Creme':(1.63,1.63,1.62),'Sand':(1.26,1.55,1.8),'Granit':(.83,.82,.8),'Schiefer':(.54,.65,.79),'Ocker':(.89,.99,1.1),'Brett':(.69,.65,.59)}
if 'export' in sys.argv:
 import bmesh
 for me in {o.data for o in sc.objects if o.type=='MESH'}:
  if not any(len(f.vertices)>4 for f in me.polygons):continue
  bm=bmesh.new();bm.from_mesh(me);bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4]);bm.to_mesh(me);bm.free();me.update()
 bpy.ops.export_scene.gltf(filepath=str(OUT/'Eichbaum_1927_Edition.glb'),export_format='GLB',export_animations=False,export_tangents=True,export_vertex_color='ACTIVE',export_image_format='AUTO',export_cameras=False,export_lights=False)
for mesh,bvh in stock.values():coatcycles(mesh)
for me in staff:
 mat=me.materials[0];nt=mat.node_tree;bs=nt.nodes.get('Principled BSDF');base=bs.inputs['Base Color'].links[0].from_socket
 mix=nt.nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1
 mix.inputs[2].default_value=(.82,.686,.565,1) if me!=staff[0] else (.87,.746,.627,1)
 nt.links.new(base,mix.inputs[1]);nt.links.new(mix.outputs[0],bs.inputs['Base Color'])
# Full canopy in Cycles only. Instanced geometry keeps the larger scene economical.
proxy=canopy.data
for obj in list(bpy.data.objects):
 if obj.type=='MESH' and obj.data==proxy:bpy.data.objects.remove(obj,do_unlink=True)
coll=bpy.data.collections['28 • Laubbäume'];local()
canopy=leaves(66000,.048)
populate(canopy,plants,coll);coll.objects.unlink(canopy)
del raw,v,f
# Low-rise street silhouettes and a belt of trees beyond the modeled site.
group('30 • Kulisse außerhalb des Werks')
env=coll
box('Gras',0,0,-.17,2000,2000,.29)
for y in [72,99,151,186,222]:
 box('Strasse',0,y,-.021,850,8,.029)
 for a in [-1,1]:box('Granit',0,y+a*5.2,.012,850,2.4,.046)
for x in range(-260,261,53):
 if abs(x)>113:box('Strasse',x,12,-.019,8,340,.027)
for i in [-1,1]:
 for j in range(5):box('Gras',i*(85+14*j),9,-.055,13.7,125,.117)
box('Gras',0,-110,-.064,480,73,.136)
rng=random.Random(44)
for j in range(25000):
 x=rng.uniform(-47,30);y=rng.uniform(-90,-73.25)
 if abs(y+78)<1.33 or abs((x+9)%18-9)<1.01:continue
 if math.sin(x*1.35)*math.sin(y*1.98)+rng.random()<.23:continue
 h=rng.uniform(.058,.22);color=rng.choice(['Laub1','Laub2','Laub4','Laub5','Laub6'])
 for i in range(5):
  xx=x+rng.uniform(-.08,.08);yy=y+rng.uniform(-.08,.08)
  add(color,[(xx-.013,yy,.005),(xx+.013,yy+.005,.005),(xx+rng.uniform(-.08,.075),yy+rng.uniform(-.1,.07),h*rng.uniform(.66,1.3))],[(0,1,2)])
flush('Gräser an der Straße')
for i in range(-12,13):
 box('Kies',i*18,-99,.014,1.92,50,.02)
box('Granit',0,-78,.013,460,2.63,.02)
for a in [-1,1]:
 box('Strasse',a*186.45,-66.95,-.14,250,12.1,.28)
 for y in [-59.4,-72]:box('Granit',a*186.45,y,.05,250,2.1,.1)
 box('Strasse',a*68,4,-.14,13,129,.28)
for y in [-67.75,-64.33]:rod('Reif',(-350,y,6),(350,y,6),.017,n=5)
back=[]
for i in range(54):
 x=-237+9*i;back.append((x,U(78,93),U(8,19),U(0,6)))
 if abs(x)>76:back.append((x,U(-55,-46),U(8.5,16),U(0,6)))
 for a in [-1,1]:
  if i%3==0:back.append((a*U(77,88),-51+2.6*i,U(7,15),U(0,6)))
for x in range(-210,211,8):
 if abs(x)>55:back.append((x,U(-97,-83),U(8,18),U(0,6)))
for i in range(158):
 x=U(-250,250);y=U(135,269)
 if i%2==0:x=R.choice([1,-1])*U(90,109);y=U(-45,90)
 back.append((x,y,U(10,24),U(0,6.28)))
for i in range(32):
 x=U(-128,128)
 if not -49<x<17:back.append((x,U(-96,-80),U(8,17),U(0,6.28)))
back.extend([(-53,-81,14,2),(-4,-82,11,.16),(23,-89,17,4.2),(35,-82,14,2.1),(60,-82,18,4)])
for o in [trunk,canopy]:populate(o,back,env)
for i in range(160):
 if i<32:x=-340+i*22;y=U(115,120)
 elif i>=80:x=-218+(i-80)%20*22;y=135+((i-80)//20)*34+U(-3,3)
 elif i<64:x=R.choice([-1,1])*U(108,158);y=-50+(i-32)%16*25
 else:x=R.choice([-1,1])*U(90,255);y=U(-139,-115)
 local(x,y);h=U(11,24);w=U(14,22);m=R.choice(['Brand','Kalk','Ocker','Klinker','Lehm'])
 box(m,0,0,h/2,w,14,h);hip(R.choice(['Schiefer','Biberschwanz','Zinnober']),0,0,h,w+.58,14.4,4.2,3,7.2)
 for sign in (-1,1):
  for j in range(1,int(h/3.3)+1):
   for k in range(6):box(R.choice(['Glas','Schimmer','Dunkel']),w*(k-2.5)/6,7.025*sign,j*3.23-1.42,1.53,.1,2.27)
   for k in range(4):box('Glas',sign*(w/2+.033),k*3.35-5,j*3.23-1.42,.09,1.48,2.28)
 box('Klinker',-3,1,h+3,.98,1.25,5.45)
flush('Stadtrand • freie Ergänzung')
# Glazing, weather and variation in the hand-fired brick and plaster.
for name,mat in mats.items():
 nt=mat.node_tree;link=nt.links.new;bs=nt.nodes.get('Principled BSDF')
 def node(kind,x,y):
  o=nt.nodes.new('ShaderNode'+kind);o.location=(x,y);return o
 if name in ['Tuchhose','Blaukittel','Manchester','Schurwolle','Handschuh','Drillich','Schürze','Kragen','Halstuch']:
  pos=node('TexCoord',-1200,0);fine=node('TexNoise',-955,0);link(pos.outputs['Object'],fine.inputs[0]);fine.inputs['Scale'].default_value=385;fine.inputs['Detail'].default_value=3
  bump=node('Bump',-460,-340);bump.inputs['Distance'].default_value=.00087;bump.inputs['Strength'].default_value=.51
  link(fine.outputs[0],bump.inputs['Height']);link(bump.outputs[0],bs.inputs['Normal'])
  ramp=node('ValToRGB',-620,210);link(fine.outputs[0],ramp.inputs[0])
  for el,f,q in zip(ramp.color_ramp.elements,[.31,.69],[.45,1.5]):
   el.position=f;el.color=(*[x*q for x in mat.diffuse_color[:3]],1)
  link(ramp.outputs[0],bs.inputs['Base Color']);bs.inputs['Specular IOR Level'].default_value=.21
 if name in mapping or name in ('Zink','Kupfer','Eisen','Fuchs','Braun','Falbe','Blau','Leder','Haut','Blech','Reif','Schwarz'):
  col=bs.inputs['Base Color'];base=col.links[0].from_socket if col.is_linked else None
  pos=node('NewGeometry',-1450,900);noise=node('TexNoise',-1150,940)
  link(pos.outputs['Position'],noise.inputs[0]);noise.inputs['Scale'].default_value=.3 if base else 2.4;noise.inputs['Detail'].default_value=7
  ramp=node('ValToRGB',-880,890);link(noise.outputs[0],ramp.inputs[0]);t=tints.get(name,(1,1,1))
  for el,f,q in zip(ramp.color_ramp.elements,[.29,.68],[.5,1.25]):
   el.position=f;el.color=(*[x*q for x in t],1)
  mix=node('MixRGB',-535,740);mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1
  if base:link(base,mix.inputs[1])
  else:mix.inputs[1].default_value=col.default_value
  link(ramp.outputs[0],mix.inputs[2]);link(mix.outputs[0],col)
  if name=='Gras':
   tint=node('MixRGB',-300,790);tint.blend_type='MULTIPLY';tint.inputs[0].default_value=1;tint.inputs[2].default_value=(.24,.48,.12,1);link(mix.outputs[0],tint.inputs[1]);link(tint.outputs[0],col)
  if name in ['Tor','Flasche','Brett','Eiche','Holz']:
   bs.inputs['Coat Weight'].default_value=.11
  if not base:
   fine=node('TexNoise',-860,-520);link(pos.outputs[0],fine.inputs[0]);fine.inputs['Scale'].default_value=120;fine.inputs['Detail'].default_value=4
   bump=node('Bump',-430,-390);bump.inputs['Distance'].default_value=.0014;bump.inputs['Strength'].default_value=.38
   link(fine.outputs[0],bump.inputs['Height']);link(bump.outputs[0],bs.inputs['Normal'])
  if name in ['Tor','Flasche','Brett']:
   bs.inputs['Coat Weight'].default_value=.28
  if name in ['Fuchs','Braun','Schwarz','Falbe','Leder']:bs.inputs['Roughness'].default_value=.71;bs.inputs['Sheen Weight'].default_value=.075
 if name in ['Glas','Schimmer','Himmel','Dunkel']:
  bs.inputs['Coat Weight'].default_value=.62;bs.inputs['Coat Roughness'].default_value=.087
  geo=node('NewGeometry',-900,120);tex=node('TexNoise',-665,110);tex.inputs['Scale'].default_value=2.7;tex.inputs['Detail'].default_value=2
  link(geo.outputs['Position'],tex.inputs['Vector']);bump=node('Bump',-415,80);bump.inputs['Distance'].default_value=.009
  link(tex.outputs[0],bump.inputs['Height']);link(bump.outputs[0],bs.inputs['Normal'])
# Round exposed trim, timber and cart edges with a small physical bevel.
for ob in bpy.data.objects:
 if ob.type!='MESH' or len(ob.data.polygons)>46000 or not ob.users_collection:continue
 if ob.name.startswith(('Kaltblut','Fuhrmann','Mütze','Belegschaft','Brauer')):continue
 if ob.users_collection[0].name[:2] in ['28','30','29','27'] or 'Pferdekörper' in ob.name:continue
 if len(ob.data.polygons)<80:continue
 b=ob.modifiers.new('Kantenlicht','BEVEL');b.width=.011 if 'Bierfuhrwerk' not in ob.name else .0045;b.segments=2;b.limit_method='ANGLE';b.angle_limit=.8;b.harden_normals=True
# A drifting plume is a density field, separate from the masonry.
group('31 • Dampf über dem Werk')
for ii,(x,y,z) in enumerate([(13,-36,47.58),(-25,55,46)]):
 plume=bpy.data.materials.new('Wasserdampf '+str(ii));plume.use_nodes=True;nt=plume.node_tree;link=nt.links.new
 nt.nodes.remove(nt.nodes.get('Principled BSDF'))
 def mathnode(op,a,b):
  t=nt.nodes.new('ShaderNodeMath');t.operation=op
  for i,q in enumerate([a,b]):
   if isinstance(q,(float,int)):t.inputs[i].default_value=q
   else:link(q,t.inputs[i])
  return t.outputs[0]
 coord=nt.nodes.new('ShaderNodeTexCoord').outputs['Generated']
 sep=nt.nodes.new('ShaderNodeSeparateXYZ');link(coord,sep.inputs[0]);X,Y,Z=sep.outputs
 addn=lambda a,b:mathnode('ADD',a,b)
 mul=lambda a,b:mathnode('MULTIPLY',a,b)
 sq=lambda a:mul(a,a)
 noise=nt.nodes.new('ShaderNodeTexNoise');link(coord,noise.inputs[0]);noise.inputs['Scale'].default_value=5;noise.inputs['Detail'].default_value=5
 jitter=addn(noise.outputs[0],-.5)
 dx=addn(addn(mul(addn(X,-.82),19),mul(sq(Z),14)),mul(jitter,3.8))
 dy=addn(addn(mul(addn(Y,-.34),10),mul(Z,-3.3)),mul(jitter,2.8))
 dist=mathnode('SQRT',addn(sq(dx),sq(dy)),0)
 r=addn(.79,mul(Z,3.65));fall=mathnode('MAXIMUM',0,addn(1,mul(mathnode('DIVIDE',dist,r),-1)))
 strength=mul(mul(fall,sq(addn(1,mul(Z,-1)))),mathnode('MAXIMUM',0,addn(.26,mul(jitter,1.52))))
 scatter=nt.nodes.new('ShaderNodeVolumeScatter');scatter.inputs[0].default_value=(.82,.815,.8,1);link(strength,scatter.inputs['Density'])
 link(scatter.outputs[0],nt.nodes.get('Material Output').inputs['Volume'])
 bpy.ops.mesh.primitive_cube_add(size=1,location=(x-6.08,y+1.6,z+5.9));vol=bpy.context.object;vol.scale=(19,10,12);vol.name='Dampffahne';vol.display_type='WIRE';vol.data.materials.append(plume)
 for c in list(vol.users_collection):c.objects.unlink(vol)
 coll.objects.link(vol)
sc.world=bpy.data.worlds.new('Wolkiger Nachmittag');sc.world.use_nodes=True
nt=sc.world.node_tree;sky=nt.nodes.new('ShaderNodeTexEnvironment');sky.image=imagefile(D/'sky.hdr');sky.location=(-580,0)
bg=nt.nodes.get('Background');bg.inputs[1].default_value=1.15
fill=nt.nodes.new('ShaderNodeMixRGB');fill.location=(-305,-60);fill.blend_type='ADD';fill.inputs[0].default_value=1;fill.inputs[2].default_value=(.22,.257,.295,1);nt.links.new(sky.outputs[0],fill.inputs[1]);nt.links.new(fill.outputs[0],bg.inputs[0]);sc.world.cycles.sampling_method='MANUAL';sc.world.cycles.sample_map_resolution=2048

def camera(name,pos,to,scale,ortho=True):
 d=bpy.data.cameras.new(name);ob=bpy.data.objects.new(name,d);coll.objects.link(ob);ob.location=pos;ob.rotation_euler=(Vector(to)-Vector(pos)).to_track_quat('-Z','Y').to_euler();d.clip_end=1600
 if ortho:d.type='ORTHO';d.ortho_scale=scale
 else:d.lens=scale
 return ob
sc.camera=camera('01 • Käfertaler Straße',(-38,-90,3.2),(-5,-52,10.05),29,False)
camera('02 • Werk im Stadtbild',(-126,-190,99),(0,-2,9),42,False)
camera('03 • Sudhaus',(-31,12,2.83),(-12,38,11.7),21,False)
camera('04 • Auslieferung',(-20,-71.55,1.46),(-12.6,-63.38,1.61),41,False)
camera('05 • Villa',(-30,-70.3,2.35),(-38,-43,6.28),31,False)
camera('06 • Werkstor',(-26,-74,1.77),(-6,-57,4.87),31,False)
portrait=camera('07 • Der Bierkutscher',(-14.59,-67.43,2.52),(-11.89,-63.38,2.358),75,False)
portrait.data.dof.use_dof=True;portrait.data.dof.focus_distance=(portrait.location-Vector((-11.742,-63.38,2.7))).length;portrait.data.dof.aperture_fstop=3.8
crew=camera('08 • Am Werktor',(-2.48,-53.88,1.49),(-2.88,-49.56,.91),40,False)
crew.data.dof.use_dof=True;crew.data.dof.focus_distance=4.05;crew.data.dof.aperture_fstop=4.1
sc.render.engine='CYCLES';sc.cycles.samples=20;sc.cycles.use_denoising=True;sc.cycles.max_bounces=4;sc.cycles.diffuse_bounces=2;sc.cycles.sample_clamp_indirect=4
sc.render.resolution_x=2400;sc.render.resolution_y=1350;sc.render.resolution_percentage=100
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=.16
sc.render.image_settings.file_format='PNG';sc.render.filepath='//Kaefertaler_Strasse.png'

for cam in [o for o in sc.objects if o.type=='CAMERA']:
 if cam.name.startswith(('04','06')):
  cam.data.dof.use_dof=True;cam.data.dof.focus_distance=(cam.location-Vector((-13,-63.4,1.3))).length;cam.data.dof.aperture_fstop=2.2;cam.data.dof.aperture_blades=8

for ar in bpy.context.screen.areas:
 if ar.type=='VIEW_3D':
  sp=ar.spaces.active;sp.clip_end=1800;sp.region_3d.view_distance=157;sp.region_3d.view_rotation=sc.camera.rotation_euler.to_quaternion();sp.region_3d.view_location=(0,0,6);sp.region_3d.view_perspective='ORTHO'
  sp.overlay.show_overlays=False;sp.shading.color_type='MATERIAL';sp.shading.show_cavity=True;sp.shading.cavity_type='BOTH'
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'Eichbaum_1927_Edition.blend'),compress=True)
