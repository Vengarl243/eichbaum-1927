import json,struct,sys
with open(sys.argv[1],'rb') as f:
 n=struct.unpack_from('<I',f.read(20),12)[0];g=json.loads(f.read(n))
for m in g['meshes']:
 if 'Kaltblut' in m['name']:
  p=m['primitives'][0];print(m['name'],p['attributes'],g['materials'][p['material']])
