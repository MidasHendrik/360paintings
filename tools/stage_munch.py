"""The Scream (1893), taken apart. python3 tools/stage_munch.py scan.jpg
Writes public/paintings/munch.jpg, and in public/world: munch_plate.webp (landscape without people, bridge and red plank; alpha = where his landscape is really there),
munch_flow.png (direction of the strokes), munch_deck.webp and munch_rail.webp (bridge, flattened out), munch_land.webp (two joined grounds: blue slope above, brown field below)."""
import cv2,numpy as np,sys
F,HZ,E=1900.,498.,1.75;W,H=1200,1528
a=cv2.imread(sys.argv[1]);assert a.shape[:2]==(H,W)
m=np.zeros((H,W),np.uint8);cv2.circle(m,(313,392),9,255,-1);a=cv2.inpaint(a,m,5,cv2.INPAINT_TELEA) # a pink speck on the photo
a=cv2.fastNlMeansDenoisingColored(a,None,2,4,5,15);cv2.imwrite('public/paintings/munch.jpg',a,[cv2.IMWRITE_JPEG_QUALITY,90])
f=a.astype(np.float32);poly=lambda P:cv2.fillPoly(np.zeros((H,W),np.uint8),[np.int32(P)],255)
yy,xx=np.mgrid[:H,:W].astype(np.float32);rnd=np.random.default_rng(1893)
def fb(s,k,hh=H,ww=W,wrap=False):
    r=np.random.default_rng(k);sy,sx=s if isinstance(s,tuple) else (s,s);n=r.normal(size=(int(hh/sy)+4,int(ww/sx)+(0 if wrap else 4))).astype(np.float32)
    if wrap: n=np.hstack([n,n[:,:3],]);X=np.arange(ww)/ww*(n.shape[1]-3);Y=np.arange(hh)/sy
    else: X=np.arange(ww)/sx;Y=np.arange(hh)/sy
    X,Y=np.meshgrid(X.astype(np.float32),Y.astype(np.float32));return cv2.remap(n,X+(0 if wrap else 1),Y+1,cv2.INTER_CUBIC)*.8
# ---- the plate
top=[(100,628),(155,672),(200,700),(300,770),(400,838),(530,928),(740,1030),(800,1072),(950,1173),(1100,1272),(1150,1302)]
rail=poly(top+[(1200,1528),(0,1528),(0,628)])
fig=poly([(505,800),(520,790),(540,800),(552,765),(590,738),(630,732),(675,742),(706,775),(722,800),(740,820),(748,880),(735,930),(716,970),(725,1010),(790,1080),(760,1300),(470,1300),(455,1000),(500,960),(535,960),(512,880)])
men=poly([(0,474),(118,474),(118,520),(128,560),(134,640),(100,840),(0,840)])
bad=(rail>0)|(fig>0)|(men>0)|(xx>1136)
p=f.copy()
# water and far shore behind the two men: the same bands, mirrored
s=slice(474,662);mir=f[:,::-1];
mk=cv2.GaussianBlur(cv2.dilate(men,np.ones((13,13))).astype(np.float32)/255,(0,0),3)[...,None];src=np.zeros_like(f);src[:,:136]=f[:,270-np.arange(136)];src[:,136:]=f[:,136:];mk[:470]=0;mk[664:]=0;p=p*(1-mk)+src*mk
p[:,1136:]=p[:,1071:1135][:,::-1][:,:64]
hole=((rail>0)|(fig>0)|((men>0)&(yy>=662))).astype(np.uint8)*255
small=cv2.inpaint(cv2.resize(p.clip(0,255).astype(np.uint8),(300,382),interpolation=cv2.INTER_AREA),cv2.resize(hole,(300,382),interpolation=cv2.INTER_NEAREST),9,cv2.INPAINT_TELEA)
big=cv2.resize(small,(W,H),interpolation=cv2.INTER_CUBIC).astype(np.float32);k=(hole>0)[...,None];p=np.where(k,big,p)
al=255-cv2.dilate(hole,np.ones((7,7)));al=cv2.GaussianBlur(al.astype(np.float32),(0,0),5);al=np.clip((al-128)*2,3,255) # never 0: the file format throws the colour under empty places away, and the world needs it there
cv2.imwrite('public/world/munch_plate.webp',np.dstack([p,al]).clip(0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,90])
# ---- direction of the strokes, from the paint itself
g=cv2.cvtColor(p.clip(0,255).astype(np.uint8),cv2.COLOR_BGR2GRAY).astype(np.float32);g=cv2.GaussianBlur(g,(0,0),1.6);gx=cv2.Scharr(g,-1,1,0);gy=cv2.Scharr(g,-1,0,1);b=lambda v,s=11:cv2.GaussianBlur(v,(0,0),s)
xx_,yy_,xy=b(gx*gx),b(gy*gy),b(gx*gy);th=.5*np.arctan2(2*xy,xx_-yy_)+np.pi/2;co=np.sqrt((xx_-yy_)**2+4*xy**2)/(xx_+yy_+1e-3);c2,s2=b(np.cos(2*th)*co,7),b(np.sin(2*th)*co,7);th=.5*np.arctan2(s2,c2);dx,dy=np.cos(th),np.sin(th);sg=np.where(dx<0,-1,1);dx*=sg;dy*=sg
amp=np.clip(np.hypot(c2,s2)*1.35,0,1);amp*=1-.75*np.exp(-((xx-1040)/50)**2-((yy-490)/45)**2)
o=np.stack([amp,dy*amp*.5+.5,dx*amp*.5+.5],-1);cv2.imwrite('public/world/munch_flow.png',(cv2.resize(o,(400,510),interpolation=cv2.INTER_AREA)*255).clip(0,255).astype(np.uint8))
# ---- the bridge, flat. s along the rail, t to the left of it, h height
u=np.array([-.360,-.933]);n=np.array([-.933,.360]);Q=np.array([1.099,0.])
def view(X,Y,Z): d=-Z;return (600+X/d*F).astype(np.float32),(HZ+(E-Y)/d*F).astype(np.float32)
S0,S1=3.35,8.6;DW,DH=1536,288;sv,tv=np.meshgrid(np.linspace(S0,S1,DW),np.linspace(0,.86,DH));X=Q[0]+u[0]*sv+n[0]*tv;Z=u[1]*sv+n[1]*tv
mx,my=view(X,0*X,Z);d=cv2.remap(f,mx,my,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
hid=cv2.remap(((fig>0)|(poly([(470,960),(480,1200),(470,1528),(700,1528),(690,1250),(760,1050)])>0)|(poly([(0,480),(125,480),(120,815),(70,830),(0,830)])>0)).astype(np.uint8)*255,mx,my,cv2.INTER_NEAREST,borderValue=255)|(((mx<3)|(my>H-3)).astype(np.uint8)*255)
hid=cv2.dilate(hid,np.ones((9,9)))
# holes: planks are the same all along, so take the paint from further along the same board
ok=hid==0;out=d.copy();need=~ok
for sh in [160,-160,260,-260,380,-380,520,-520,700,-700,900,-900,1100,-1100]:
    r=np.roll(d,sh,1);v=np.roll(ok,sh,1).copy()
    if sh>0:v[:,:sh]=0
    else:v[:,sh:]=0
    t=need&v;out[t]=r[t];need&=~v
for row in range(DH):
    if need[row].any() and (~need[row]).any(): out[row][need[row]]=out[row][~need[row]].mean(0)
bl=cv2.GaussianBlur((~ok).astype(np.float32),(0,0),6)[...,None];out=np.where((~ok)[...,None],cv2.GaussianBlur(out,(0,0),2.2,sigmaY=.6),out)
cv2.imwrite('public/world/munch_deck.webp',out.clip(0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,88])
# paint for the beams where the picture does not show them: long strokes from his own orange and red beams. Upper half the hand rail, lower half the red bars
def beam(P_,seed,N=1024,h=96):
    q=np.concatenate([p_.reshape(-1,3) for p_ in P_]);q=q[np.argsort(q.mean(1))];r=np.random.default_rng(seed);im=np.zeros((h,3*N,3),np.float32);im[:]=q[len(q)//2]
    for i in range(5200):
        x,y=r.random()*N,r.random()*h;L=r.uniform(60,420);t=np.clip(.66-.62*(y/h)**1.15+r.normal()*.17+.1*np.sin(x/N*12.566+y*.05),.03,.98);c=q[int(t*(len(q)-1))]*r.uniform(.92,1.08);w=int(r.integers(1,6))
        for o_ in(0,N,2*N): cv2.line(im,(int((x+o_-N//2)*8),int(y*8)),(int((x+o_-N//2+L)*8),int((y+r.normal()*1.2)*8)),c.tolist(),w,cv2.LINE_AA,3)
    return im[:,N:2*N]
def along(P0,P1,h0,h1): # the paint of a beam between two places in the picture, straightened
    n_=int(np.hypot(P1[0]-P0[0],P1[1]-P0[1]));t,v=np.meshgrid(np.linspace(0,1,n_),np.linspace(0,1,24));return cv2.remap(f,(P0[0]+(P1[0]-P0[0])*t).astype(np.float32),((P0[1]+(P1[1]-P0[1])*t)+(h0+(h1-h0)*t)*v).astype(np.float32),cv2.INTER_LINEAR)
cv2.imwrite('public/world/munch_rail.webp',np.vstack([beam([along((790,1090),(1130,1310),22,55),along((210,722),(520,935),12,22)],1),beam([along((765,1262),(960,1420),22,40),along((390,1100),(445,1150),18,24)],2)]).clip(0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,88])
# ---- the sky goes round without a mirror: the left edge follows on the right edge. Which height on one side belongs to which on the other?
pr=lambda x0,x1:cv2.GaussianBlur(cv2.cvtColor(p[:500].clip(0,255).astype(np.uint8),cv2.COLOR_BGR2LAB)[:,x0:x1].astype(np.float32).mean(1),(1,9),0)
Lp,Rp=pr(48,82),pr(1084,1118);n_=500;C=np.abs(Lp[:,None]-Rp[None]).sum(2)+.0;C+=.12*np.abs(np.arange(n_)[:,None]-np.arange(n_)[None]);Dm=np.full((n_+1,n_+1),1e9);Dm[0,0]=0
for i in range(1,n_+1):
    for j in range(max(1,i-90),min(n_,i+90)+1): Dm[i,j]=C[i-1,j-1]+min(Dm[i-1,j-1],Dm[i-1,j]+4,Dm[i,j-1]+4)
i=j=n_;pt=[]
while i>0 and j>0:
    pt.append((i-1,j-1));q=[Dm[i-1,j-1],Dm[i-1,j]+4,Dm[i,j-1]+4];z=int(np.argmin(q));i-=z!=2;j-=z!=1
pt=np.array(pt[::-1]);sm=lambda v:cv2.GaussianBlur(np.pad(v,30,'edge')[:,None].astype(np.float32),(1,59),13)[30:-30,0]
l2r=sm(np.array([pt[pt[:,0]==y,1].mean() for y in range(n_)])-np.arange(n_));r2l=sm(np.array([pt[pt[:,1]==y,0].mean() for y in range(n_)])-np.arange(n_));e=np.clip(np.minimum(np.arange(n_)/20,(n_-1-np.arange(n_))/10),0,1)
print('shift at the join, left to right',np.round(l2r[::50]),np.round(r2l[::50]));
# the ring: the painting, then four more of the same sky, each bent so that its bands take over the bands of the one before
OV,SH,XO,WT,RWD=52,512,44,1078,5150;TW=WT-OV;S3=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1));ea=np.clip((500-np.arange(SH))/30,0,1)*np.clip(np.arange(SH)/24,0,1)
def tile(k,right):
    y0,x0=np.mgrid[:SH,:WT].astype(np.float32);u_=x0/WT;yi=y0.clip(0,499).astype(int);d_=r2l[yi]*(1-S3(u_/.6))
    if right:d_=d_+l2r[yi]*S3((u_-.4)/.6)
    r_=np.random.default_rng(k*7+3);bell=np.sin(np.pi*u_)**2*ea[:,None]*(1-.6*S3((y0-330)/110));d_=d_*ea[:,None]+bell*(38*np.sin(u_*r_.uniform(3,7)+r_.random()*6+y0*.004)+14*np.sin(u_*r_.uniform(9,15)+y0*.01))
    xs=x0+XO+bell*40*np.sin(y0*.009+k*2);return cv2.remap(p,xs.astype(np.float32),(y0+d_).astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
wob=cv2.GaussianBlur(np.cumsum(rnd.normal(size=SH))[:,None].astype(np.float32),(1,41),9)[:,0];wob-=np.linspace(wob[0],wob[-1],SH);wob=wob/np.abs(wob).max()*9
band=lambda im:cv2.GaussianBlur(im.mean(1,keepdims=True),(1,31),4).reshape(SH,1,3);ring=np.zeros((SH,RWD+1200,3),np.float32);ring[:,:1122]=p[:SH,:1122];U_=np.arange(WT)[None,:,None]/WT;lm=np.clip((np.arange(WT)[None]-OV/2-wob[:,None])/26+.5,0,1)[...,None];lm=S3(lm)
for k_ in range(4):
    t_=tile(k_+1,k_==3);x_=1070+k_*TW;t_=t_+(band(ring[:,x_:x_+OV])-band(t_[:,:OV]))*(1-S3(U_/.35))
    if k_==3:t_=t_+(band(p[:SH,24:76])-band(t_[:,-OV:]))*S3((U_-.65)/.35)
    ring[:,x_:x_+WT]=ring[:,x_:x_+WT]*(1-lm)+t_*lm
ring[:,:24]=ring[:,RWD:RWD+24];ring[:,24:76]=ring[:,RWD+24:RWD+76]*(1-lm[:,:OV])+p[:SH,24:76]*lm[:,:OV];ring=ring[:,:RWD]
cv2.imwrite('public/world/munch_ring.webp',ring.clip(0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,88])
def dirs(im):
    g=cv2.GaussianBlur(cv2.cvtColor(im.clip(0,255).astype(np.uint8),cv2.COLOR_BGR2GRAY).astype(np.float32),(0,0),1.6);gx=cv2.Scharr(g,-1,1,0);gy=cv2.Scharr(g,-1,0,1);X,Y,Z=b(gx*gx),b(gy*gy),b(gx*gy);t=.5*np.arctan2(2*Z,X-Y)+np.pi/2;c=np.sqrt((X-Y)**2+4*Z**2)/(X+Y+1e-3);c2,s2=b(np.cos(2*t)*c,7),b(np.sin(2*t)*c,7);t=.5*np.arctan2(s2,c2);x,y=np.cos(t),np.sin(t);q=np.where(x<0,-1,1);a_=np.clip(np.hypot(c2,s2)*1.35,0,1);return np.stack([a_,y*q*a_*.5+.5,x*q*a_*.5+.5],-1)
cv2.imwrite('public/world/munch_ringdir.png',(cv2.resize(dirs(ring),(RWD//5,SH//4),interpolation=cv2.INTER_AREA)*255).clip(0,255).astype(np.uint8))
# ---- two grounds that join on all sides: bands of his colours, long dry strokes along them, chalk lines on top. 10 x 10 metres each
def ground(boxes,chalk,seed,bands):
    N=1024;P=np.concatenate([p[y0:y1,x0:x1].reshape(-1,3) for x0,y0,x1,y1 in boxes]);P=P[np.argsort(P.mean(1))];r=np.random.default_rng(seed)
    X=np.arange(N)/N*2*np.pi;Y=np.arange(N)/N*2*np.pi;X,Y=np.meshgrid(X,Y);wv=.5*np.sin(X+seed)+.35*np.sin(2*X+Y+seed*2)+.2*np.sin(3*X-Y)
    tone=np.zeros((N,N),np.float32)
    for q in range(bands): k=int(r.integers(4,26));tone+=np.sin(k*Y+wv*k*.16+r.random()*7)*(1/np.sqrt(k))*r.uniform(.5,1)
    tone=(tone-tone.mean())/tone.std();c=lambda t:P[(np.clip(.46+.20*t,.02,.98)*(len(P)-1)).astype(int)]
    img=cv2.GaussianBlur(c(tone).astype(np.float32),(0,0),3)
    big=np.tile(img,(3,3,1))[N//2:N//2+2*N,N//2:N//2+2*N].copy();dyx=lambda x:(.5*np.sin(x+seed)+.35*np.sin(2*x+seed*2)+.2*np.sin(3*x))
    for i in range(15000):
        x0,y0=r.random()*N,r.random()*N;L=r.uniform(50,240);w=int(r.integers(1,5));t=tone[int(y0),int(x0)]+r.normal()*.55;col=c(np.array([t]))[0]*r.uniform(.9,1.1);xs=np.arange(0,L,8);ys=-9*(dyx((x0+xs)/N*2*np.pi)-dyx(x0/N*2*np.pi))+r.normal()*2*xs/L
        for ox in(0,N):
            for oy in(0,N):
                pt=np.stack([x0+xs+ox-0,y0+ys+oy],1);
                if pt[:,1].max()<0 or pt[:,1].min()>2*N or pt[:,0].min()>2*N:continue
                cv2.polylines(big,[np.int32(pt*8)],False,col.tolist(),w,cv2.LINE_AA,3)
    for i in range(chalk[1]):
        x0,y0=r.random()*N,r.random()*N;L=r.uniform(160,520);xs=np.arange(0,L,6);ys=-9*(dyx((x0+xs)/N*2*np.pi)-dyx(x0/N*2*np.pi));q=np.array(chalk[0][i%len(chalk[0])],float)
        for a0,b0 in zip(range(len(xs)-1),range(1,len(xs))):
            if r.random()<.24:continue
            for ox in(0,N):
                for oy in(0,N):cv2.line(big,(int((x0+xs[a0]+ox)*8),int((y0+ys[a0]+oy)*8)),(int((x0+xs[b0]+ox)*8),int((y0+ys[b0]+oy)*8)),(q*r.uniform(.7,1.05)).tolist(),1,cv2.LINE_AA,3)
    # big is offset by half a tile; cut one period and roll back
    t=big[N//2:N//2+N,N//2:N//2+N];return t
bgr=lambda h:[int(h[i:i+2],16) for i in(5,3,1)]
A=ground([(230,675,520,800),(700,640,800,800),(850,600,1090,690)],([bgr('#7f9fae'),bgr('#5f8296'),bgr('#4f7184')],90),3,9);B=ground([(780,780,1130,1180),(960,680,1100,800)],([bgr('#5f8f6d'),bgr('#7a9a9a'),bgr('#b98a4a')],60),5,9)
cv2.imwrite('public/world/munch_land.webp',np.vstack([A,B]).clip(0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,86])
import os;print({q:os.path.getsize('public/world/'+q)//1024 for q in os.listdir('public/world') if q.startswith('munch')})
