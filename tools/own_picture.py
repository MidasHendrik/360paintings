"""For a world of our own design: the picture for the gallery is the first view itself. python3 tools/own_picture.py id ratio"""
import sys,os,base64
from playwright.sync_api import sync_playwright
n,ra=sys.argv[1],float(sys.argv[2]);W=2000;H=round(W/ra)
if not os.path.exists(f'public/paintings/{n}.jpg'):
    import cv2,numpy as np;cv2.imwrite(f'public/paintings/{n}.jpg',np.full((H,W,3),200,np.uint8));os.system('node build.mjs >/dev/null')
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);g=b.new_page(viewport={'width':W,'height':H});g.on('console',lambda m:print(m.text[:900]) if m.type=='error' else None);g.goto('file://'+os.getcwd()+'/out/index.html?quality=3&fast')
    g.evaluate("w=>{window.__d=0;__pw.open(w).then(()=>{__pw.still();window.__d=1})}",n);g.wait_for_function('window.__d',timeout=280000)
    d=g.evaluate("()=>{__pw.intro(0);__pw.W.world.U.uDraw.value=9;__pw.W.world.t=0;__pw.W.world.enter=t=>{const U=__pw.W.world.U;U.uDraw.value=9;U.uRun.value=0;return 0};__pw.draw(0);return __pw.R.domElement.toDataURL('image/jpeg',.9)}");open(f'public/paintings/{n}.jpg','wb').write(base64.b64decode(d.split(',')[1]));b.close()
