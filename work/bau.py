# Eichbaum Mannheim, freier Nachbau nach der Werksansicht von 1927
import bpy, math, random, os, sys
from math import sin,cos,pi,sqrt,atan2
from mathutils import Vector, Matrix
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent
OUT=P.parent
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
 if (P/(name+'.jpg')).exists():
  nd=tree.nodes.new('ShaderNodeTexImage'); nd.location=(-430,280); nd.image=bpy.data.images.load(str(P/(name+'.jpg')));nd.image.pack()
  tree.links.new(nd.outputs[0],bs.inputs['Base Color']);tiles[name]=3.6 if name not in ('Biberschwanz','Zinnober','Schiefer') else 4.4
  bump=tree.nodes.new('ShaderNodeBump');bump.location=(-180,-240);bump.inputs['Distance'].default_value=.032;bump.inputs['Strength'].default_value=.43
  tree.links.new(nd.outputs[0],bump.inputs['Height']);tree.links.new(bump.outputs[0],bs.inputs['Normal'])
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
 if any(k in tiles for k in names):
  uv=me.uv_layers.new(name='Meter')
  ids=np.empty(len(me.loops),'i');me.loops.foreach_get('vertex_index',ids)
  pts=np.array(V)[ids];norm=np.empty(len(F)*3,'f');me.polygons.foreach_get('normal',norm);norm=norm.reshape(-1,3)
  n=np.repeat(norm,[len(f) for f in F],axis=0); vert=abs(n[:,2])<.45
  a=np.where(abs(n[:,0])>abs(n[:,1]),pts[:,1],pts[:,0]);b=pts[:,2]
  size=np.repeat([tiles.get(names[i],4) for i in I],[len(f) for f in F])
  tex=np.stack([np.where(vert,a,pts[:,0]),np.where(vert,b,pts[:,1])],1)/size[:,None]
  uv.data.foreach_set('uv',tex.astype('f').ravel())
 obj=bpy.data.objects.new(me.name,me);coll.objects.link(obj)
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
def window(x,z,w,h,arch=.28,door=False,trim='Sand',frame='Eisen',large=False):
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
def face(x,y,w,d,k):
 a=k*pi/2;v=(d if k%2==0 else w)/2
 local(x+sin(a)*v,y-cos(a)*v,0,a);return w if k%2==0 else d
def build(name,x,y,w,d,h,n,bays,end,wall='Klinker',tile='Biberschwanz',rise=3,axis=False,doors=(),trim='Sand',style='normal',sides=(0,1,2,3),hips=False):
 group(name);local(x,y);box(wall,0,0,h/2,w,d,h)
 box('Sockel',0,0,.48,w+.28,d+.28,.96)
 for z,dp,sz,c in [(1,.34,.15,trim),(h-.52,.4,.2,trim),(h-.18,.66,.28,'Kalk')]:
  box(c,0,0,z,w+dp,d+dp,sz)
 if rise:roof(tile,w,d,h,rise,axis,wall,hips)
 else:
  box('Zink',0,0,h+.025,w+.18,d+.18,.15)
  for a in [-1,1]:
   box(trim,0,a*d/2,h+.21,w+.27,.25,.46);box(trim,a*w/2,0,h+.21,.25,d,.46)
 for k in sides:
  l=face(x,y,w,d,k);N=end if k%2 else bays;step=(l-.9)/N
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
box('Kalk',0,0,7.18,13.8,.54,14.36)
for i in range(6):
 w=13.8-2.1*i
 box('Kalk',0,0,14.36+i*1.11+.555,w,.58,1.11);box('Brand',0,0,15.48+i*1.11,w+.15,.79,.155)
local(-14,-57.5)
for j,(z,N,h) in enumerate([(1.57,4,2.98),(6.25,4,2.28),(9.82,4,2.29),(13.33,2,2.17)]):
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
local(-15,34.5)
for j in [-1,0,1]:
 x=j*7
 window(x,1.12,3,3.42,.45,j==1,'Kalk',large=True)
 window(x,5.88,3.85,5.6,1.79,False,'Kalk',large=True)
 for a in [-1,1]:window(x+a*.94,14.12,1.54,2.92,.49,False,'Kalk')
 for i in range(-2,3):window(x+i,18.23,.56,.94,.18,False,'Sand')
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
def horse(x,y,m,pose):
 def ball(c,a,b,h,l,w,r,theta=0):oval(c,x+a,y+b,h,l,w,r,theta,12,7)
 def link(c,p,q,r,t):rod(c,(x+p[0],y+p[1],p[2]),(x+q[0],y+q[1],q[2]),r,t,9)
 ball(m,0,0,1.29,.89,.385,.43,.018);ball(m,-.55,0,1.34,.49,.406,.5)
 ball(m,.53,0,1.32,.42,.406,.51,.1);ball(m,.81,0,1.74,.61,.296,.341,.99)
 ball(m,1.13,0,2.1,.313,.232,.262,-.73);ball(m,1.32,0,1.91,.37,.186,.168,-.88)
 ball('Braun',1.488,0,1.707,.162,.178,.135,-.65)
 ball('Schwarz',.66,0,1.974,.493,.15,.115,.96)
 for a in [-1,1]:
  link(m,(1.02,a*.119,2.22),(.99,a*.16,2.52),.085,.012)
  ball('Schwarz',1.258,.205*a,2.1,.039,.037,.039)
  ball('Schwarz',1.568,.135*a,1.74,.043,.031,.028)
  for b in [-1,1]:
   p=a*b*pose;front=b>0
   A=(.56*b,a*.231,1.31);B=((.63 if front else -.523)+p*.24,a*.246,.856)
   C=((.635 if front else -.782)+p*.68,a*.25,.54)
   D=((.63 if front else -.731)+p,a*.26,.184)
   link(m,A,B,.19 if front else .23,.113);link(m,B,C,.106,.08);link(m,C,D,.074,.059)
   ball(m,C[0],C[1],C[2],.092,.079,.094);ball('Kalk',D[0],D[1],.195,.089,.092,.097)
   link('Schwarz',(D[0]+.034,D[1],.019),D,.108,.073)
  link('Leder',(-.85,a*.32,1.4),(.59,a*.409,1.37),.038,.033)
  link('Leder',(.59,a*.402,1.37),(.59,a*.256,1.89),.061,.066)
  link('Leder',(.59,a*.25,1.89),(.59,0,1.94),.064,.05)
  link('Leder',(.56,a*.402,1.36),(.77,a*.28,1.19),.059,.046)
  link('Leder',(.77,a*.28,1.19),(.89,0,1.16),.048,.043)
  link('Leder',(1.02,a*.197,2.27),(1.45,a*.18,1.76),.023,.024)
  link('Leder',(1.42,a*.182,1.775),(1.52,0,1.92),.025,.025)
  for u,v,w in [(.59,.43,1.4),(.59,.348,1.66),(1.421,.19,1.78),(-.39,.4,1.39)]:ball('Messing',u,a*v,w,.048,.026,.048)
 link('Schwarz',(-.88,0,1.57),(-1.16,.04,.99),.1,.122)
 link('Schwarz',(-1.16,.04,.99),(-1.135,.098,.5),.122,.046)
def person(x,y,z,coat='Blau',seat=False):
 for a in [-1,1]:
  yy=y+a*.113
  rod('Schwarz',(x,yy,z+.8),(x+(.36 if seat else 0),yy,z+(.77 if seat else .48)),.119,.09)
  rod('Schwarz',(x+(.36 if seat else 0),yy,z+(.77 if seat else .48)),(x+(.4 if seat else .05*a),yy,z+(.39 if seat else .09)),.086,.072)
  oval('Leder',x+(.46 if seat else .07),yy,z+(.36 if seat else .08),.147,.082,.08,n=7,s=4)
  rod(coat,(x,y+.19*a,z+1.4),(x+.065,y+.237*a,z+1.08),.088,.076)
  rod(coat,(x+.065,y+.237*a,z+1.08),(x+.354,y+.191*a,z+1.16),.075,.061)
  oval('Haut',x+.36,y+.191*a,z+1.16,.08,.063,.071,n=7,s=4)
 oval(coat,x,y,z+1.12,.166,.245,.419)
 oval('Haut',x+.035,y,z+1.633,.131,.131,.171)
 cyl('Schwarz',x+.065,y,z+1.71,.175,.038);cyl(coat,x,y,z+1.74,.15,.072,.118)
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
 person(1.62,0,1.2,'Blau',True)
 rod('Brett',(1.8,0,.98),(5.63,0,1.19),.072,.048)
 for a in [-1,1]:
  horse(4.22,a*.61,('Fuchs' if a==1 else 'Braun') if number!=2 else 'Falbe',a*.137)
  for b in [-1,1]:
   rod('Leder',(1.98,.19*a,2.37),(5.63,a*.61+.18*b,1.78),.013,n=5)
   rod('Leder',(1.8,a*.61+.38*b,1.04),(4.78,a*.61+.411*b,1.36),.022,n=5)
cart(-10,-63.38,pi,1);cart(13,-15,-1.85,2);cart(-11,21,.14,3);cart(32,-69.43,0,4)
group('25 • Belegschaft')
for i,(x,y,a,z) in enumerate([(-2,-49,1,0),(-4,-49.6,0,0),(19,32,-1,1),(24,30,1,0),(-17,32,-1,1),(-7,22,-2,0),(27,-57,-1,0),(28,-58,2,0),(-36,-47,-.5,0),(-2,-4,-1,1),(7,-6,2,0),(-38,19,0,0),(37,15,2,0),(-34,-27,.4,0),(-46,-59.2,0,.15)]):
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
for x in [-55,-27,-6,19,40,58]:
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
   oval(R.choice(['Rot','Creme','Messing']),x-w/2+1+i*.5,a*4.15,.42,.17,.15,.24,n=6,s=4,noise=.2)
for a in [-1,1]:
 local(-38+a*3.1,-54.5);cyl('Sand',0,0,0,.58,.41,.38);cyl('Kalk',0,0,.41,.45,.54,.75);oval('Laub4',0,0,1.29,.68,.68,.72,noise=.16)
def tree(x,y,h):
 local(x,y);cyl('Holz',0,0,.015,h*.039,h*.62,h*.015,n=9)
 tone=R.choice([1,2,5])
 for i in range(9):
  t=i*2.4;r=U(.12,.23)*h
  a,b=r*cos(t),r*sin(t);z=U(.51,.77)*h
  rod('Holz',(0,0,h*.32),(a,b,z),h*.021,.036,7)
  for j in range(4):
   size=U(.1,.175)*h
   oval('Laub'+str(R.choice([tone,tone,4,5] if j<2 else [tone,2,3,5,6])),a+U(-.08,.08)*h,b+U(-.08,.08)*h,z+j*h*.061,size,size*.89,size*1.21,n=9,s=6,noise=.23)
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
if 'draft' not in sys.argv:
 normal_links=[]
 for mat in mats.values():
  tree=mat.node_tree
  for link in list(tree.links):
   if link.to_socket.name=='Normal':
    normal_links.append((tree,link.from_socket,link.to_socket));tree.links.remove(link)
 bpy.ops.export_scene.gltf(filepath=str(OUT/'Eichbaum_1927.glb'),export_format='GLB',export_yup=True,export_animations=False,export_cameras=False,export_lights=False,export_image_format='AUTO')
 for tree,a,b in normal_links:tree.links.new(a,b)
group('Studio • nur für die Präsentation')
box('Tisch',0,0,-2.43,1500,1500,.28);flush('Fototisch')
sc.world=bpy.data.worlds.new('Tageslicht');sc.world.use_nodes=True
bg=sc.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.81,.89,1,1);bg.inputs[1].default_value=.76
def light(pos,energy,angle):
 d=bpy.data.lights.new('Nachmittag','SUN');d.energy=energy;d.color=(1,.855,.676);d.angle=angle
 o=bpy.data.objects.new('Nachmittag',d);coll.objects.link(o);o.location=pos;o.rotation_euler=(-Vector(pos)).to_track_quat('-Z','Y').to_euler()
light((52,-97,99),4.3,.085)
def camera(name,pos,to,scale,ortho=True):
 d=bpy.data.cameras.new(name);ob=bpy.data.objects.new(name,d);coll.objects.link(ob);ob.location=pos;ob.rotation_euler=(Vector(to)-Vector(pos)).to_track_quat('-Z','Y').to_euler();d.clip_end=1600
 if ortho:d.type='ORTHO';d.ortho_scale=scale
 else:d.lens=scale
 return ob
sc.camera=camera('01 • Werksansicht',(-156,-216,108),(0,-2,5.4),204)
camera('02 • Käfertaler Straße',(-65,-142,39),(-10,-38,11),44,False)
camera('03 • Sudhaus',(-36,13,10),(-13,38,11.2),24,False)
camera('04 • Auslieferung',(-21,-70,3.15),(-12.2,-63.38,1.7),39,False)
camera('05 • Villa',(-33,-78,9),(-38,-43,6),39,False)
sc.render.engine='CYCLES';sc.cycles.samples=10;sc.cycles.use_denoising=True;sc.cycles.max_bounces=3;sc.cycles.diffuse_bounces=2
sc.render.resolution_x=2400;sc.render.resolution_y=1560;sc.render.resolution_percentage=100
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
sc.render.image_settings.file_format='PNG';sc.render.filepath='//Werksansicht.png'
for ar in bpy.context.screen.areas:
 if ar.type=='VIEW_3D':
  sp=ar.spaces.active;sp.clip_end=1800;sp.region_3d.view_distance=157;sp.region_3d.view_rotation=sc.camera.rotation_euler.to_quaternion();sp.region_3d.view_location=(0,0,6);sp.region_3d.view_perspective='ORTHO'
  sp.overlay.show_overlays=False;sp.shading.color_type='MATERIAL';sp.shading.show_cavity=True;sp.shading.cavity_type='BOTH'
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/('Eichbaum_1927.blend' if 'draft' not in sys.argv else 'work/test.blend')),compress=True)
if 'draft' in sys.argv:
 sc.cycles.samples=3;sc.render.resolution_percentage=55;sc.render.filepath=str(P/'probe.png');bpy.ops.render.render(write_still=True)
