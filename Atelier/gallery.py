from pathlib import Path
import subprocess
photos={'Sudhaus':'Sudhaus','Gespann':'Gespann','Villa':'Villa','Werk':'Gesamtwerk','Tor':'Werkstor','Strasse':'Käfertaler Straße'}
imgs='';tabs=''
for i,(k,v) in enumerate(photos.items()):
 src=Path('../Realismus')/(k+'.png')
 if src.stat().st_mtime < Path('../Realismus/Eichbaum_1927_Real.blend').stat().st_mtime:continue
 dst=Path.cwd()/(k+'-Full.jpg')
 if not dst.exists() or dst.stat().st_mtime<src.stat().st_mtime:
  subprocess.run(['ffmpeg','-loglevel','error','-y','-i',str(src),'-q:v','2',str(dst)],check=True)
 imgs+='<img src="'+str(dst)+'" alt="'+v+'" '+('hidden' if i else '')+'>'
 tabs+='<button aria-pressed="'+str(i==0).lower()+'">'+v+'</button>'
html="""<!doctype html><html lang="de"><meta charset="utf-8"><style>
*{box-sizing:border-box}body{margin:0}figure{padding:0;margin:0;aspect-ratio:16/9}img{width:100%;height:auto;display:block;border-radius:var(--radius)}[hidden]{display:none}nav{display:flex;flex-wrap:wrap;justify-content:center;gap:4px;padding-top:10px}button{background:transparent;color:var(--foreground);font:500 13px var(--font-sans);border:1px solid var(--border);padding:7px 12px;cursor:pointer;border-radius:24px}button:hover{background:var(--secondary)}button[aria-pressed=true]{color:var(--background);background:var(--foreground);border-color:var(--foreground)}
</style><body><figure>"""+imgs+"""</figure><nav>"""+tabs+"""</nav><script>const bs=[...document.querySelectorAll('button')],images=[...document.images];bs.forEach((b,i)=>b.onclick=()=>bs.forEach((other,j)=>{other.setAttribute('aria-pressed',j===i);images[j].hidden=j!==i}))</script></body></html>"""
Path('gallery.html').write_text(html)
