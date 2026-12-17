import numpy as np,struct,json
for file in ['draft','clydesdale','percheron']:
 d=open(file+'.glb','rb').read();l=struct.unpack_from('<I',d,12)[0];g=json.loads(d[20:20+l]);a=g['accessors'][g['meshes'][0]['primitives'][0]['attributes']['POSITION']];v=np.frombuffer(d,'f',count=3*a['count'],offset=l+28+g['bufferViews'][a['bufferView']]['byteOffset']).reshape(-1,3)
 x=v[:,2]*1.48;y=v[:,0]*1.48;z=(v[:,1]-v[:,1].min())*1.48;print(file)
 for q in np.arange(2.5,.85,-.075):
  ix=abs(z-q)<.04
  t=sorted(set(np.round(x[ix]*22).astype(int)))
  print('%4.2f'%q,''.join('X' if i in t else '|' if i%11==0 else ' ' for i in range(-33,34)))
