"""Where does the drawing time go? Counts the marks per group that are really sent to the graphics chip. python3 tools/cost.py world [x,z,yaw,pitch]"""
import sys,os
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);pg=b.new_page(viewport={'width':1280,'height':800})
    pg.goto('file://'+os.getcwd()+'/out/index.html?quality=2&fast');pg.evaluate("w=>{window.__done=0;__pw.open(w).then(()=>{__pw.still();window.__done=1})}",sys.argv[1]);pg.wait_for_function('window.__done',timeout=280000)
    if len(sys.argv)>2: pg.evaluate('a=>__pw.at(...a)',[float(v) for v in sys.argv[2].split(',')])
    print(pg.evaluate("""()=>{const w=__pw.W.world,seen={};let out=[];const names=new Map();(w.rings||[]).forEach((r,k)=>r.pool.forEach(m=>names.set(m,'ring '+k+' (from '+r.R.toFixed(0)+' m)')));w.batches.forEach((b,i)=>names.set(b.o,'marks '+i+' of '+b.n));
      w.scene.traverse(o=>{if(o.isMesh)o.onBeforeRender=()=>{const g=o.geometry,n=g.instanceCount===undefined||!isFinite(g.instanceCount)?1:g.instanceCount,k=names.get(o)||'underpainting';seen[k]=(seen[k]||0)+n*g.index.count/3}});__pw.draw(.016);const t=Object.values(seen).reduce((a,b)=>a+b,0);return Object.entries(seen).sort((a,b)=>b[1]-a[1]).slice(0,22).map(([k,v])=>(v/1000).toFixed(0).padStart(7)+'k  '+k).join('\\n')+'\\ntotal '+(t/1e6).toFixed(2)+'M'}"""));b.close()
