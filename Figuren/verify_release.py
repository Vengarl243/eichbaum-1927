import json,struct
from pathlib import Path
src=Path('../Edition/Eichbaum_1927_Edition.glb')
with src.open('rb') as f:
 n=struct.unpack_from('<I',f.read(20),12)[0];g=json.loads(f.read(n))
for m in g['meshes']:
 if 'Lederstiefel' in m['name']:
  p=m['primitives'][0];a=g['accessors'][p['attributes']['POSITION']]
  print('Boot bounds',a['min'],a['max'],'triangles',g['accessors'][p['indices']]['count']/3)
  assert len(a['max'])==3 and a['max'][1]>.145 and a['min'][1]<.002
 if 'Kaltblut' in m['name']:assert 'COLOR_0' in m['primitives'][0]['attributes']
for name,count in [('Kaltblut',8),('Belegschaft •',15),('Fuhrmann • Gesicht',4),('Fuhrmann • Stiefel',4)]:
 objs=[o for o in g['nodes'] if o.get('name','').startswith(name)]
 print(name,len(objs))
 assert len(objs)==count
for m in g['materials']:
 if m['name'].startswith(('Werkmeister','Kontor','Brauer • Hemd')):print(m['name'],m['pbrMetallicRoughness'].get('baseColorFactor'))
