"""The whole ritual in one sheet: python3 tools/ritual.py x,z,yaw,pitch [from] [step] [n]  > out/ritual.jpg"""
import os,sys,base64,cv2,numpy as np;from playwright.sync_api import sync_playwright
v=[float(x) for x in sys.argv[1].split(',')];t0,st,n=[float(x) for x in (sys.argv[2:5]+['0','5','16'][len(sys.argv)-2:])];crop=os.environ.get('CROP')
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);g=b.new_page(viewport={'width':800,'height':800});g.on('pageerror',lambda e:print('ERR',e))
    g.goto('file://'+os.getcwd()+'/out/index.html?quality=1&fast');g.evaluate("()=>{window.__d=0;__pw.open('hands').then(()=>{__pw.still();window.__d=1})}");g.wait_for_function('window.__d',timeout=200000);F=[]
    for i in range(int(n)):
        u=g.evaluate("([v,t])=>{__pw.at(...v);__hands.w.t=t;__pw.draw(.001);return __pw.R.domElement.toDataURL('image/jpeg',.9)}",[v,t0+i*st]);f=cv2.imdecode(np.frombuffer(base64.b64decode(u.split(',')[1]),np.uint8),1);f=cv2.resize(f,(500,500),interpolation=3);cv2.putText(f,f'{t0+i*st:.1f}s',(8,24),0,.7,(200,200,200),1);F.append(f)
    print(g.evaluate("__pw.info"));b.close()
k=5 if n%5==0 else 4;cv2.imwrite('out/ritual.jpg',np.vstack([np.hstack(F[i:i+k]) for i in range(0,len(F),k)]))
