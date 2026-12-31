"""Up close: python3 tools/near.py   (Caillebotte) people on their rounds checked against every fixed thing for 200 seconds, and faces at about one metre in out/f/a.jpg."""
import base64,os,cv2,numpy as np
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);g=b.new_page(viewport={'width':800,'height':600});g.on('pageerror',lambda e:print('ERR',e))
    g.goto('file://'+os.getcwd()+'/out/index.html?quality=2&fast');g.evaluate("()=>{window.__d=0;__pw.open('caillebotte').then(()=>{__pw.still();window.__d=1})}");g.wait_for_function('window.__d',timeout=280000)
    # people walking through things: 200 seconds of walking, checked against every fixed obstacle
    r=g.evaluate("""()=>{const W=__pw.W,w=W.world,ms=w.walkers.filter(m=>m.b&&m.move),own=new Set();ms.forEach(m=>{own.add(m.b);m.b2&&own.add(m.b2)});const fix=W.blocks.filter(b=>!own.has(b)),hit={};let free=0;
      for(let t=0;t<800;t++){for(const m of ms){m.move(m,.25,t);for(const f of fix){const d=Math.hypot(m.x-f[0],m.z-f[1])-f[2]-(m.b2?.6:.12);if(d<0){const k=ms.indexOf(m)+' ('+m.x.toFixed(1)+','+m.z.toFixed(1)+') thing '+f.map(v=>v.toFixed(1));const q=ms.indexOf(m)+'|'+fix.indexOf(f);hit[q]=hit[q]||k}}if(!W.free(m.x,m.z)&&m.v){const q=ms.indexOf(m)+'|wall';hit[q]=hit[q]||q+' '+m.x.toFixed(1)+','+m.z.toFixed(1)}}}return Object.values(hit)}""");print('through things:',r)
    F=[]
    n=g.evaluate("()=>__pw.W.world.walkers.filter(m=>m.v).length");print(n,'with a round')
    for i,(d,a,h) in [(0,(1.15,.35,0)),(1,(1.15,-.5,0)),(3,(1.2,.7,0)),(8,(1.2,-.4,0)),(2,(1.2,.3,0)),(6,(1.5,.4,.45))]:
        F.append(cv2.imdecode(np.frombuffer(base64.b64decode(g.evaluate("""([i,d,a,h])=>{const W=__pw.W,m=W.world.walkers.filter(m=>m.v)[i],t=m.turn+a,x=m.x+Math.sin(t)*d,z=m.z+Math.cos(t)*d;__pw.at(x,z,t,-.05,1.6-h);__pw.draw(0);return __pw.R.domElement.toDataURL('image/jpeg',.9)}""",[i,d,a,h]).split(',')[1]),np.uint8),1))
    b.close()
cv2.imwrite('out/f/a.jpg',np.vstack([np.hstack(F[:3]),np.hstack(F[3:])]))
