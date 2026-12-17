from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json,subprocess,hashlib,sys
def get(path,url,md5=None):
 p=Path(path);p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists() and p.stat().st_size>100 and (not md5 or hashlib.md5(p.read_bytes()).hexdigest()==md5):return
 subprocess.run(['curl','-fsSL','--max-time','55','--retry','2',url,'-o',path],check=True)
 if md5:assert hashlib.md5(p.read_bytes()).hexdigest()==md5,path
def asset(n):
 try:
  f=n+'.json';get(f,'https://api.polyhaven.com/files/'+n); d=json.load(open(f))
  if 'hdri' in d:
   r=d['hdri']['4k']['hdr'];get('data/sky.hdr',r['url'],r['md5'])
  elif n in ('tree_small_02','shrub_02'):
   r=d['gltf']['1k']['gltf'];get('data/'+n+'/'+n+'.gltf',r['url'],r['md5'])
   for f,item in r['include'].items():get('data/'+n+'/'+f,item['url'],item['md5'])
  else:
   for key in (['Diffuse'] if 'preview' in sys.argv else ['Diffuse','nor_gl','Rough']):
    r=d[key]['1k']['jpg']; get('data/'+n+'_'+key+'.jpg',r['url'],r['md5'])
  print('ok',n,flush=True)
 except Exception as e:print('ERROR',n,e,flush=True)
with ThreadPoolExecutor(6) as pool:list(pool.map(asset,sys.argv[2:]))
