"""Pictures of the entrance: python3 tools/intro.py id   > out/intro_id.jpg. The first picture must be the painting itself, without any shift."""
import sys,os,cv2,numpy as np
from playwright.sync_api import sync_playwright
n=sys.argv[1]
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);pg=b.new_page(viewport={'width':1280,'height':720});pg.on('pageerror',lambda e:print('ERR',e));pg.on('console',lambda m:print('LOG',m.text[:400]) if m.type=='error' else None)
    pg.goto('file://'+os.getcwd()+'/out/index.html?quality=2');pg.wait_for_timeout(700);F=[];grab=lambda:F.append(cv2.imdecode(np.frombuffer(pg.screenshot(),np.uint8),1))
    pg.evaluate("n=>{window.__p=__pw.open(n)}",n);pg.wait_for_function("getComputedStyle(document.querySelector('#load')).opacity>.9",timeout=60000);grab()
    pg.wait_for_function("__pw.mode==='play'",timeout=200000);pg.evaluate("__pw.still()");
    for t in(0,1.2,2,2.8,3.6,4.6,6.5): pg.evaluate("t=>{document.body.className='in';__pw.intro(t);__pw.draw(0)}",t);pg.wait_for_timeout(120);grab()
    b.close()
cv2.imwrite(f'out/intro_{n}.jpg',cv2.resize(np.vstack([np.hstack(F[i:i+2]) for i in(0,2,4,6)]),None,fx=.78,fy=.78,interpolation=3))
