# Repeating miniature masonry, setts and pantiles. Dimensions are in metres.
import numpy as np
from PIL import Image
from pathlib import Path
out=Path(__file__).parent
rng=np.random.default_rng(1927)
y,x=np.mgrid[0:768,0:768]/768
for name,color,n,m,kind in [
 ('Klinker','aa6047',12,24,'brick'),('Ocker','d69b62',12,24,'brick'),('Brand','834535',12,24,'brick'),
 ('Biberschwanz','a14732',16,16,'roof'),('Zinnober','b75938',16,16,'roof'),('Schiefer','465566',16,16,'roof'),
 ('Granit','aaa094',18,24,'stone'),('Strasse','857e76',18,24,'stone'),('Sockel','887060',6,12,'brick')]:
 v=y*m
 u=x*n+np.floor(v)%2*.5
 a=u%1;b=v%1
 diff=rng.normal(0,.067,(m,n))[v.astype(int),u.astype(int)%n]
 if kind=='roof':
  f=1+diff+.042*np.cos(a*6.28)-.22*(b<.085)-.18*(a<.05)+.08*(b>.86)
 else:
  d=np.minimum(np.minimum(a,1-a)*m/n,np.minimum(b,1-b))
  f=1+diff+(.18 if kind=='brick' else -.32)*(d<.056)+.085*((b<.13)&(b>.056))-.085*(b>.91)
 for sz,k in [(12,.026),(80,.03),(768,.04)]:
  f+=np.array(Image.fromarray(rng.normal(0,k,(sz,sz)).astype('f')).resize((768,768)))
 Image.fromarray((f[:,:,None]*np.array(list(bytes.fromhex(color)))).clip(0,255).astype('uint8')).save(out/(name+'.jpg'),quality=92)
