"""The visitor's route as a film: gallery > painting grows > loading > world > a few steps left > look around > walk on > back at the spot.
python3 tools/film.py id [name=before]   > out/film_id[_name].mp4, a sheet with times out/film_id[_name].jpg, and a list of jumps.
Every frame is drawn on its own, so the film shows normal speed also on a slow computer. It says nothing about real speed."""
import sys,os,base64,subprocess,cv2,numpy as np
from playwright.sync_api import sync_playwright
n=sys.argv[1];tag=n+(('_'+sys.argv[2]) if len(sys.argv)>2 else '');FPS=int(os.environ.get('FPS',10));W,H=1120,630
# seconds, keys, turn per second (left +), look up per second, what a visitor does
ROUTE=[(7.2,{}, 0,0,'paint comes loose'),(1.4,{'KeyA':1},0,0,'two steps left'),(1,{},-.14,0,'looks back at the subject'),(1.6,{'KeyA':1},-.12,0,'further left'),(5,{},1.2566,0,'turns all the way round'),
 (2.6,{'KeyD':1},.09,0,'to the right, past the spot'),(3,{'KeyW':1},0,0,'walks in'),(5,{},-1.2566,.0,'turns all the way round'),(2,{'KeyW':1},.35,-.1,'past the figures'),(2,{},.9,0,'looks back')]
F=[];T=[]
def add(img,t,what):
    i=cv2.resize(img,(W,H));cv2.rectangle(i,(0,H-30),(W,H),(20,25,27),-1);cv2.putText(i,f'{t:5.1f}s  {what}',(12,H-9),0,.6,(255,255,255),1,cv2.LINE_AA);F.append(i);T.append((t,what))
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);g=b.new_page(viewport={'width':W,'height':H});g.on('pageerror',lambda e:print('ERR',e));g.on('console',lambda m:print('LOG',m.text[:300]) if m.type=='error' else None)
    g.goto('file://'+os.getcwd()+'/out/index.html?quality=2');g.wait_for_timeout(700);shot=lambda:cv2.imdecode(np.frombuffer(g.screenshot(type='jpeg',quality=88),np.uint8),1)
    add(shot(),0,'gallery');i=g.evaluate("id=>[...document.querySelectorAll('.work')].findIndex(e=>e.dataset.id===id)",n);g.locator('#names button').nth(i).click()
    for _ in range(4): g.wait_for_timeout(180);add(shot(),.3,'chooses the painting')
    g.wait_for_timeout(300);add(shot(),1,'chooses the painting')
    g.evaluate("n=>{window.__t0=performance.now();window.__p=__pw.open(n)}",n);t=0
    for _ in range(400):
        im=shot();t=g.evaluate("(performance.now()-__t0)/1000")
        if g.evaluate("__pw.mode")=='play': break
        add(im,t,'painting grows, loading');g.wait_for_timeout(60)
    g.evaluate("()=>{__pw.still();document.body.className='in';__pw.intro(0);__pw.at(...(s=>[s.x,s.z,s.yaw,s.pitch,s.eye])(__pw.W.start))}");s0=0;load=t;print('loading',round(load,1),'s here')
    for d,keys,a,u,what in ROUTE:
        g.evaluate("k=>__pw.keys(k)",keys)
        for _ in range(round(d*FPS)):
            r=g.evaluate("([d,a,u])=>{__pw.look(a*d,u*d);for(let i=0;i<3;i++)__pw.draw(d/3);return __pw.R.domElement.toDataURL('image/jpeg',.9)}",[1/FPS,a,u]);s0+=1/FPS
            add(cv2.imdecode(np.frombuffer(base64.b64decode(r.split(',')[1]),np.uint8),1),load+s0,what)
        print(f'{load+s0:5.1f}s',what,[round(x,2) for x in g.evaluate('__pw.pos')])
    b.close()
# jumps: a frame that differs much more from the one before than its neighbours do
q=[cv2.GaussianBlur(cv2.resize(f[:int(H*.72)],(160,84)),(0,0),2).astype(float) for f in F];d=np.array([np.abs(q[i]-q[i-1]).mean() for i in range(1,len(q))])
for i in range(3,len(d)-3):
    m=np.median(d[i-3:i+4])
    if d[i]>3 and d[i]>2.5*m: print('JUMP at %.1fs (%s): %.1f against %.1f'%(*T[i+1],d[i],m))
v=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-pix_fmt','yuv420p','-crf','20',f'out/film_{tag}.mp4'],stdin=subprocess.PIPE)
for f in F: v.stdin.write(f.tobytes())
v.stdin.close();v.wait()
s=len(F)/24;S=[cv2.resize(F[int(i*s)],(500,281),interpolation=3) for i in range(24)];cv2.imwrite(f'out/film_{tag}.jpg',np.vstack([np.hstack(S[r*4:r*4+4]) for r in range(6)]))
