"""All nine hands from four sides: python3 tools/turn_hands.py [time] > out/turn_hands.jpg. OPT='{"clay":1,"skinOff":1,"fire":0}' shows only the form."""
import os,sys,base64,cv2,numpy as np;from playwright.sync_api import sync_playwright
t=float(sys.argv[1]) if len(sys.argv)>1 else 20;o=sys.argv[2] if len(sys.argv)>2 else 'out/turn_hands.jpg';only=[int(x) for x in sys.argv[3].split(',')] if len(sys.argv)>3 else range(9);S=int(os.environ.get('S',330))
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);g=b.new_page(viewport={'width':S,'height':S});g.on('pageerror',lambda e:print('ERR',e))
    if os.environ.get('OPT'): g.add_init_script('globalThis.__opt='+os.environ['OPT'])
    g.goto('file://'+os.getcwd()+'/out/index.html?quality=0&fast');g.evaluate("()=>{window.__d=0;__pw.open('hands').then(()=>{__pw.still();window.__d=1})}");g.wait_for_function('window.__d',timeout=200000);R=[]
    for h in only:
        r=[]
        for a in (0,90,180,270):
            u=g.evaluate("""([h,a,t])=>{const H=__hands.HA[h],w=__hands.w,P=[H.wrist.p,...H.f.map(q=>q[3].p),H.arm[0].p],c=[0,1,2].map(k=>(Math.min(...P.map(p=>p[k]))+Math.max(...P.map(p=>p[k])))/2),r=Math.max(...P.map(p=>Math.hypot(p[0]-c[0],p[1]-c[1],p[2]-c[2])));w.t=t;w.update(__hands.cam=__hands.cam||(()=>{const C=w.scene.constructor;return new __hands.PC(40,1,.05,200)})(),0,1);const m=__hands.cam,A=a*Math.PI/180;m.position.set(c[0]+Math.sin(A)*r*3.3,c[1]+.1*r,c[2]+Math.cos(A)*r*3.3);m.lookAt(c[0],c[1],c[2]);m.updateMatrixWorld();for(const k of __hands.HA)k.hide=k!==H;w.update(m,0,1);w.render(m);return __pw.R.domElement.toDataURL('image/jpeg',.92)}""",[h,a,t])
            r.append(cv2.imdecode(np.frombuffer(base64.b64decode(u.split(',')[1]),np.uint8),1))
        r=np.hstack(r);cv2.putText(r,str(h),(6,24),0,.7,(255,255,255),1);R.append(r)
    b.close()
n=len(R);c=2 if n>4 else 1
while len(R)%c: R.append(R[0]*0)
cv2.imwrite(o,np.vstack([np.hstack(R[i:i+c]) for i in range(0,len(R),c)]))
