"""The two filmed runs. Every frame is drawn on its own, so the film shows normal speed on a slow computer too. It says nothing about real speed.
python3 tools/film.py id 1 [name]   run 1, the first angle: gallery > choose > painting grows > loading > paint comes loose > small steps and a few degrees left and right
python3 tools/film.py id 2 [name]   run 2, the walk: a long line through the world, round the figures and to the far sides. Route in tools/routes/id.json:
     {"subject":[x,z], "walk":[["go",x,z], ["look",x,z], ["round"], ...]}   go = walk there with the keys (so walls and people stop you), look = stop and turn to it, round = turn all the way
Gives out/film_id_run.mp4, a sheet with times out/film_id_run.jpg (24 pictures), and lists sudden jumps and places where the walk got stuck. FPS=5 is quick, FPS=10 smooth."""
import sys,os,json,math,base64,subprocess,cv2,numpy as np
from playwright.sync_api import sync_playwright
n,run=sys.argv[1],int(sys.argv[2]);tag=f'{n}_run{run}'+(('_'+sys.argv[3]) if len(sys.argv)>3 else '');FPS=int(os.environ.get('FPS',6));W,H=1120,630
R=json.load(open(f'tools/routes/{n}.json')) if os.path.exists(f'tools/routes/{n}.json') else {"subject":[0,-5],"walk":[["go",-3,-3],["look",0,-5],["go",-3,-9],["look",0,-5],["go",-9,-9],["round"],["go",-9,6],["round"],["go",3,3],["look",0,-5]]}
F=[];T=[];Z=[];S={'t':0.,'turn':0}
def add(img,what):
    i=cv2.resize(img,(W,H));cv2.rectangle(i,(0,H-30),(W,H),(20,25,27),-1);cv2.putText(i,f"{S['t']:5.1f}s  {what}",(12,H-9),0,.6,(255,255,255),1,cv2.LINE_AA);F.append(i);T.append((S['t'],what));Z.append(S['turn'])
wrap=lambda a:(a+math.pi)%(2*math.pi)-math.pi
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);g=b.new_page(viewport={'width':W,'height':H});g.on('pageerror',lambda e:print('ERR',e));g.on('console',lambda m:print('LOG',m.text[:300]) if m.type=='error' else None)
    g.goto('file://'+os.getcwd()+'/out/index.html?quality='+os.environ.get('QUAL','2')+('&fast' if run==2 else ''));g.wait_for_timeout(700);shot=lambda:cv2.imdecode(np.frombuffer(g.screenshot(type='jpeg',quality=88),np.uint8),1)
    pos=lambda:g.evaluate('__pw.pos')
    def step(what,keys='',turn=0,up=0):
        r=g.evaluate("([k,d,a,u])=>{const o={};for(const c of k)o['Key'+c]=1;__pw.keys(o);__pw.look(a,u);const w=__pw.W.world,r=w.render;w.render=()=>{};__pw.draw(d/3);__pw.draw(d/3);w.render=r;__pw.draw(d/3);return __pw.R.domElement.toDataURL('image/jpeg',.9)}",[list(keys),1/FPS,turn,up]);S['t']+=1/FPS;S['turn']=abs(turn)*FPS;add(cv2.imdecode(np.frombuffer(base64.b64decode(r.split(',')[1]),np.uint8),1),what)
    def hold(sec,what,keys='',rate=0):
        for _ in range(max(1,round(sec*FPS))): step(what,keys,rate/FPS)
    def face(x,z,what,most=2.2):
        for _ in range(6*FPS):
            q=pos();d=wrap(math.atan2(-(x-q[0]),-(z-q[1]))-q[3]);step(what,'',max(-most/FPS,min(most/FPS,d)),max(-.5/FPS,min(.5/FPS,-math.atan2((max(.2,q[2]-.7) if 'height' not in R else q[2]-R['height']),max(.8,math.hypot(x-q[0],z-q[1])))-q[4])))
            if abs(d)<.04: break
    if run==1:
        add(shot(),'gallery');i=g.evaluate("id=>[...document.querySelectorAll('.work')].findIndex(e=>e.dataset.id===id)",n);g.locator('#names button').nth(i).click()
        for _ in range(4): g.wait_for_timeout(200);S['t']+=.3;add(shot(),'chooses the painting')
        g.evaluate("n=>{window.__t0=performance.now();window.__p=__pw.open(n)}",n);t0=S['t']
        for _ in range(400):
            im=shot();S['t']=t0+g.evaluate("(performance.now()-__t0)/1000")
            if g.evaluate("__pw.mode")=='play': break
            add(im,'painting grows, loading');g.wait_for_timeout(60)
        g.evaluate("()=>{__pw.still();document.body.className='in';__pw.intro(0);__pw.at(...(s=>[s.x,s.z,s.yaw,s.pitch,s.eye])(__pw.W.start))}")
        sx,sz=R['subject'];hold(7,'paint comes loose')
        for k,o,side in(('A','D','left'),('D','A','right')):
            hold(.35,f'half a step {side}',k);hold(.8,f'half a step {side}, looks')
            hold(.7,f'two steps {side}',k);face(sx,sz,f'two steps {side}, looks at the subject');hold(.5,f'two steps {side}, looks at the subject')
            hold(1,'a few degrees one way','',.2);hold(1.6,'a few degrees the other way','',-.25)
            hold(1.3,f'further {side}',k);face(sx,sz,f'further {side}, looks at the subject');hold(1,f'further {side}, looks at the subject')
            g.evaluate("()=>__pw.at(...(s=>[s.x,s.z,s.yaw,s.pitch])(__pw.W.start))");hold(.6,'back at the spot')
    else:
        g.evaluate("n=>{window.__d=0;__pw.open(n).then(()=>{__pw.still();document.body.className='in';window.__d=1})}",n);g.wait_for_function('window.__d',timeout=280000);hold(.5,'at the spot')
        for w in R['walk']:
            if w[0]=='go':
                lab=f'walks to {w[1]:g}, {w[2]:g}';last=1e9;still=0
                for _ in range(40*FPS):
                    q=pos();dx,dz=w[1]-q[0],w[2]-q[1];D=math.hypot(dx,dz)
                    if D<.45: break
                    d=wrap(math.atan2(-dx,-dz)-q[3]);step(lab,'W' if abs(d)<.9 else '',max(-2/FPS,min(2/FPS,d)),max(-.4/FPS,min(.4/FPS,-.06-q[4])))
                    still=still+1 if abs(d)<.9 and D>last-.02 else 0;last=D
                    if still>1.2*FPS: print(f"STUCK at {S['t']:.1f}s, {q[0]:.1f}, {q[1]:.1f}, on the way to {w[1]:g}, {w[2]:g}");break
            elif w[0]=='look': face(w[1],w[2],f'looks at {w[1]:g}, {w[2]:g}');hold(.9,f'looks at {w[1]:g}, {w[2]:g}')
            else: hold(4.5,'turns all the way round','',2*math.pi/4.5)
            print(f"{S['t']:5.1f}s",w,[round(x,1) for x in pos()[:2]],flush=True)
    b.close()
# jumps: a frame that differs much more from the one before than its neighbours do
q=[cv2.GaussianBlur(cv2.resize(f[:int(H*.72)],(160,84)),(0,0),2).astype(float) for f in F];d=np.array([np.abs(q[i]-q[i-1]).mean() for i in range(1,len(q))])
for i in range(3,len(d)-3):
    m=np.median(d[i-3:i+4])
    if d[i]>4 and d[i]>2.5*m and Z[i+1]<.3 and T[i+1][1] not in('back at the spot','chooses the painting','painting grows, loading'): print('JUMP at %.1fs (%s): %.1f against %.1f'%(*T[i+1],d[i],m))
v=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-pix_fmt','yuv420p','-crf','22',f'out/film_{tag}.mp4'],stdin=subprocess.PIPE)
for f in F: v.stdin.write(f.tobytes())
v.stdin.close();v.wait()
s=len(F)/24;P=[cv2.resize(F[int(i*s+s/2)],(500,281),interpolation=3) for i in range(24)];cv2.imwrite(f'out/film_{tag}.jpg',np.vstack([np.hstack(P[r*4:r*4+4]) for r in range(6)]));print(len(F),'frames')
