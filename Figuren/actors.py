import bmesh
from mathutils import Quaternion
# All positions in the local frame of the cart or standing figure.
def model(key,h,label):
 bpy.ops.object.select_all(action='DESELECT')
 bpy.ops.import_scene.gltf(filepath=str(P/(key+'.glb')))
 ob=next(o for o in bpy.context.selected_objects if o.type=='MESH')
 me=ob.data;me.name=label
 me.transform(Matrix.Rotation(pi/2,4,'Z')@ob.matrix_world)
 z=[v.co.z for v in me.vertices];me.transform(Matrix.Scale(h/(max(z)-min(z)),4)@Matrix.Translation((0,0,-min(z))))
 for f in me.polygons:f.use_smooth=True
 for m in me.materials:
  m.name=label;bs=m.node_tree.nodes.get('Principled BSDF')
  for inp,val in [('Roughness',.76),('Metallic',0),('Specular IOR Level',.28)]:
   for l in list(bs.inputs[inp].links):m.node_tree.links.remove(l)
   bs.inputs[inp].default_value=val
  for n in m.node_tree.nodes:
   if n.type=='NORMAL_MAP':n.inputs['Strength'].default_value=.55
 bpy.data.objects.remove(ob,do_unlink=True)
 return me
def instance(me,frame,label):
 ob=bpy.data.objects.new(label,me);coll.objects.link(ob);ob.matrix_world=frame;return ob
M=Matrix.Translation
legs=model('old-man-sitting-on-bench',1.34,'Fuhrmann • Lederstiefel')
bm=bmesh.new();bm.from_mesh(legs)
bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z>.152],context='VERTS')
edges=[e for e in bm.edges if e.is_boundary]
res=bmesh.ops.holes_fill(bm,edges=edges,sides=0);bmesh.ops.triangulate(bm,faces=list(res['faces']))
bm.to_mesh(legs);bm.free();legs.update()
heads=[model('bearded-man-head',.293,'Fuhrmann • Vollbart'),model('european-man-head',.294,'Fuhrmann • Glattrasiert')]
staff=[model('realistic-bearded-man',1.8,'Brauer • Hemd mit aufgekrempelten Ärmeln'),model('realistic-old-man',1.76,'Werkmeister • Weste'),model('old-man-in-suit',1.79,'Kontor • Anzug')]
for name,col in [('Blaukittel','324855'),('Tuchhose','483e34'),('Manchester','524738'),('Schurwolle','414541'),('Schirm','272423'),('Kragen','d4c8ae'),('Naht','645d4b'),('Knopf','948467'),('Handschuh','794e33'),('Drillich','494942'),('Schürze','514031'),('Halstuch','79382b')]:
 newmat(name,col,.84 if name not in ('Handschuh','Knopf','Schirm') else .52)
def tailor(frame,label):
 vs=[];fs=[];mi=[];materials=[]
 def strip(mat,rings,closed=True):
  if mat not in materials:materials.append(mat)
  k=materials.index(mat);n=len(rings[0]);start=len(vs)
  for row in rings:vs.extend(row)
  for i in range(len(rings)-1):
   for j in range(n if closed else n-1):
    a=start+n*i+j;b=start+n*i+(j+1)%n;fs.append((a,b,b+n,a+n));mi.append(k)
  if closed:
   last=start+n*(len(rings)-1)
   for j in range(1,n-1):
    fs.extend([(start,start+j+1,start+j),(last,last+j,last+j+1)]);mi.extend([k,k])
 def loft(mat,sections,wrinkle=.0,n=40):
  rings=[]
  for i,(z,x,y,d,w) in enumerate(sections):
   row=[]
   for j in range(n):
    a=2*pi*j/n
    r=1+wrinkle*(.53*sin(7*a+z*11)+.21*cos(14*a-z*29)+.3*sin(4*a+z*66))
    row.append((x+d*r*cos(a),y+w*r*sin(a),z+.21*wrinkle*sin(3*a+z*27)))
   rings.append(row)
  strip(mat,rings)
 def tube(mat,sections,ruffle=0,n=20):
  rings=[]
  for i,(x,y,z,r,w) in enumerate(sections):
   c=Vector((x,y,z));axis=(Vector(sections[min(i+1,len(sections)-1)][:3])-Vector(sections[max(0,i-1)][:3])).normalized()
   u=Vector((0,1,0));u=(u-u.dot(axis)*axis).normalized();v=axis.cross(u)
   rings.append([c+(u*r*cos(a)+v*w*sin(a))*(1+ruffle*(sin(5*a+i*.33)+.45*sin(9*a-i*.8))) for a in (2*pi*j/n for j in range(n))])
  strip(mat,rings)
 def finish():
  me=bpy.data.meshes.new(label);me.from_pydata(vs,[],fs)
  for mat in materials:me.materials.append(mats[mat])
  me.polygons.foreach_set('material_index',np.array(mi,dtype='i'))
  for f in me.polygons:f.use_smooth=True
  me.update();instance(me,frame,label)
 return loft,tube,strip,finish
def cap(frame,mat):
 loft,tube,strip,finish=tailor(frame@Matrix.Diagonal((1,1,.77,1)),'Mütze • Tuch mit Lederschirm')
 loft('Schirm',[(0,0,0,.101,.082),(.022,0,0,.103,.085),(.027,0,0,.105,.085)])
 loft(mat,[(.015,0,0,.104,.085),(.023,.002,0,.108,.089),(.035,.013,0,.122,.103),(.054,.008,0,.121,.104),(.073,.001,0,.107,.097),(.086,-.007,0,.081,.078),(.091,-.008,0,.048,.045),(.094,-.01,0,.006,.006)],.017)
 loft('Schirm',[(-.012,.075,0,.079,.084),(-.008,.076,0,.08,.085),(.001,.067,0,.071,.082)],0,40)
 loft(mat,[(.093,-.009,0,.008,.008),(.097,-.009,0,.007,.007)])
 finish()
def driver(number):
 coat=['Blaukittel','Manchester','Schurwolle','Blaukittel'][number-1];idx=int(number in (2,3))
 instance(legs,T@M((1.85,0,1.559)),'Fuhrmann • Stiefel')
 frame=T@M((1.716,0,2.543))@Matrix.Rotation([.13,-.08,.21,-.16][number-1],4,'Z')@Matrix.Rotation(.061,4,'Y')
 instance(heads[idx],frame,'Fuhrmann • Gesicht')
 cap(frame@M((-.006,0,.22))@Matrix.Rotation(.088,4,'Y'),coat)
 loft,tube,strip,finish=tailor(T,'Fuhrmann • Arbeitsjacke und Handschuhe')
 body=[(2.073,1.596,.182,.239),(2.084,1.598,.184,.24),(2.114,1.608,.183,.242),(2.144,1.606,.17,.212),(2.173,1.607,.174,.213),(2.197,1.61,.153,.202),(2.217,1.609,.168,.202),(2.261,1.612,.15,.197),(2.307,1.617,.156,.198),(2.347,1.627,.155,.209),(2.415,1.633,.155,.223),(2.475,1.637,.15,.226),(2.518,1.645,.135,.211),(2.546,1.65,.116,.174),(2.569,1.661,.09,.121),(2.58,1.666,.072,.088)]
 loft(coat,[(z,x,0,d,w) for z,x,d,w in body],.031,56)
 loft('Kragen',[(2.554,1.682,0,.088,.092),(2.587,1.684,0,.086,.084),(2.613,1.684,0,.083,.082)],.01)
 loft('Halstuch',[(2.54,1.69,0,.089,.092),(2.571,1.693,0,.089,.093),(2.591,1.692,0,.083,.091)],.024)
 # Placket and horn buttons follow the front of the coat.
 strip(coat,[[(x+d+.005,-.015,z),(x+d+.006,.019,z)] for z,x,d,w in body[:13]],False)
 for ii in [2,5,7,9,10,11]:
  z,x,d,w=body[ii];tube('Knopf',[(x+d+.004,0,z,.011,.011),(x+d+.011,0,z,.011,.011),(x+d+.014,0,z,.008,.008)],0,12)
 for a in [-1,1]:
  def row(rows):return [(x,y*a,z,r,w) for x,y,z,r,w in rows]
  tube('Tuchhose',row([(2.004,.172,1.668,.079,.087),(2.004,.172,1.68,.083,.086),(2.002,.171,1.703,.088,.093),(1.997,.17,1.724,.08,.08),(2.004,.17,1.741,.083,.083),(2.002,.168,1.79,.084,.085),(2,.165,1.875,.086,.084),(1.994,.164,1.935,.086,.084),(1.989,.165,1.972,.089,.092),(1.985,.164,2.012,.09,.093),(1.966,.161,2.046,.093,.092),(1.932,.154,2.061,.093,.098),(1.88,.148,2.066,.099,.098),(1.829,.139,2.069,.104,.101),(1.809,.132,2.069,.111,.105),(1.778,.127,2.071,.11,.099),(1.751,.122,2.074,.12,.104),(1.68,.115,2.073,.121,.11),(1.584,.108,2.072,.119,.108),(1.522,.106,2.079,.101,.091),(1.473,.106,2.081,.067,.071)]),.034,36)
  # Small folded flap on the outer jacket pocket.
  strip(coat,[[(1.792-.038*t*t,a*(.041+t*.099),z-.009*t) for t in (j/9 for j in range(10))] for z in [2.364,2.37,2.402]],False)
  tube(coat,row([(1.639,.158,2.53,.033,.039),(1.631,.187,2.503,.065,.069),(1.621,.207,2.451,.082,.09),(1.616,.213,2.408,.08,.086),(1.62,.224,2.362,.076,.079),(1.623,.233,2.33,.08,.086),(1.628,.235,2.298,.073,.075),(1.636,.238,2.271,.079,.081),(1.652,.24,2.241,.077,.081),(1.684,.239,2.233,.075,.078),(1.713,.237,2.241,.078,.073),(1.741,.234,2.253,.072,.07),(1.76,.231,2.265,.076,.077),(1.783,.229,2.274,.068,.071),(1.823,.218,2.295,.067,.067),(1.853,.212,2.31,.059,.059),(1.87,.209,2.318,.063,.064),(1.893,.205,2.327,.055,.057)]),.049,32)
  tube(coat,row([(1.865,.21,2.315,.063,.062),(1.871,.209,2.318,.065,.063),(1.909,.202,2.335,.057,.055),(1.913,.201,2.337,.054,.053)]))
  tube('Handschuh',row([(1.898,.201,2.328,.041,.046),(1.93,.196,2.344,.037,.046),(1.961,.193,2.357,.037,.05),(1.988,.19,2.366,.031,.044),(1.998,.19,2.37,.024,.036)]))
  for j in range(4):
   z=2.337+j*.02;x=1.987+.007*sin(j)
   tube('Handschuh',row([(x-.029,.21,z-.009,.014,.014),(x,.213,z,.013,.013),(x+.018,.2,z+.006,.012,.012),(x+.018,.181,z+.008,.011,.011),(x+.009,.163,z+.009,.008,.008)]),0,12)
  tube('Handschuh',row([(1.946,.175,2.369,.019,.02),(1.963,.161,2.391,.018,.017),(1.984,.163,2.402,.015,.015),(2.004,.172,2.393,.011,.011)]))
  strip(coat,[[(1.794,.018*a,2.414),(1.775,.109*a,2.485)],[(1.794,.03*a,2.477),(1.769,.116*a,2.519)],[(1.776,.064*a,2.564),(1.722,.105*a,2.57)]],False)
  strip('Kragen',[[(1.785,.028*a,2.506),(1.78,.057*a,2.528)],[(1.783,.013*a,2.559),(1.754,.08*a,2.588)]],False)
 finish()
apronBody=BVHTree.FromPolygons([v.co.copy() for v in staff[0].vertices],[tuple(f.vertices) for f in staff[0].polygons])
def fabric(y,z,face):
 hit=apronBody.ray_cast((face*.55,y,z),(-face,0,0),.55)[0]
 return (hit.x if hit else .098*face)+face*.013
exec((P/'posing.py').read_text())
def person(x,y,z,coat='Blau',seat=False):
 global T
 if seat:return driver(coat)
 k=[0,1,0,0,1,0,0,1,2,0,0,1,0,1,2][i]
 frame=T@Matrix.Diagonal((1+.034*sin(3*i),1+.053*cos(2*i),.978+.032*cos(1.7*i),1))
 posed,tilt=working_pose(staff[k],k,i)
 instance(posed,frame,'Belegschaft • %02d'%(i+1))
 if i==1:
  prev=T;T=frame@M((.285,.123,1.16))@Matrix.Rotation(-.16,4,'Z')@Matrix.Rotation(.12,4,'Y')
  box('Leder',0,0,0,.183,.263,.015);box('Kragen',0,0,.01,.175,.25,.014)
  box('Leder',0,0,.018,.183,.263,.005);box('Knopf',.01,0,.021,.07,.094,.0015)
  T=prev
 if k==0:
  cap(frame@tilt@M((-.003,0,1.725))@Matrix.Rotation(.12,4,'Y')@Matrix.Scale(1.095,4),['Blaukittel','Schurwolle','Manchester'][i%3])
  loft,tube,strip,finish=tailor(frame,'Brauer • Arbeitsschürze')
  cloth=['Drillich','Schürze','Blaukittel'][i%3]
  loft(cloth,[(.403,-.035,0,.238,.243),(.416,-.034,0,.237,.243),(.52,-.03,0,.221,.232),(.72,-.025,0,.197,.219),(.9,-.017,0,.192,.211),(.964,-.019,0,.183,.21),(1.018,-.015,0,.174,.198)],.059)
  loft(cloth,[(.994,-.014,0,.186,.21),(1.029,-.014,0,.182,.208)],.013)
  strip(cloth,[[(fabric(t*w,z,1)+.004*sin(11*t+z*42),t*w,z) for t in (j/12 for j in range(-12,13))] for z in (1.0+.009*j for j in range(40)) for w in [.157-(z-1)*.104]],False)
  for a in [-1,1]:
   px=fabric(a*.104,1.334,1)
   tube('Knopf',[(px,a*.104,1.334,.01,.01),(px+.015,a*.104,1.334,.011,.011)])
   for side in [-1,1]:
    sections=[]
    for j in range(33):
     z=1.336+j*.005 if side>0 else 1.01+j*.0152
     y=a*(.105-.016*(z-1.33))
     sections.append((fabric(y,z,side),y,z,.016,.009))
    tube(cloth,sections)
   tube(cloth,[(fabric(.103*a,1.49,-1),.102*a,1.489,.016,.01),(-.084,.104*a,1.506,.016,.01),(-.04,.102*a,1.518,.016,.01),(.001,.101*a,1.502,.016,.01),(fabric(.102*a,1.49,1),.102*a,1.489,.016,.01)])
  finish()
