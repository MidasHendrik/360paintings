"""Paris Street; Rainy Day: takes the painting apart into a street plan, materials and loose figures.
 Writes public/world/caillebotte_*.webp and src/worlds/stage_caillebotte.js. Needs tools/masks.py first.
 Units: the painting is 1000 wide; focal length 700, horizon at 336 (from the vanishing points), eye 1.65 m. Everything else follows."""
import cv2,numpy as np,json,base64,re
F,HZ,E=700.,336.,1.65;im=cv2.imread('ref/caillebotte.png');S=im.shape[1]/1000;H0,W0=im.shape[:2];rng=np.random.RandomState(7)
j=re.search(r'\{.*\}',open('src/worlds/mask_caillebotte.js').read(),re.S);j=json.loads(j.group(0));b=base64.b64decode(j['data']);M=np.concatenate([np.full(b[i+1]+b[i+2]*256,b[i],np.uint8) for i in range(0,len(b),3)]).reshape(j['h'],j['w'])
for (a_,b_,i_) in [((433,335),(419,383),10),((66,345),(62,385),11),((76,362),(75,392),11)]: cv2.line(M,a_,b_,i_,2) # thin handles the cut-out lost
def up(m): return (cv2.GaussianBlur(cv2.resize(m.astype(np.float32),(W0,H0),interpolation=cv2.INTER_CUBIC),(0,0),1.6)>.5)
polys=json.load(open('tools/masks/caillebotte.json'))['ids'];order=[(a,v[0],v[1]) for a,v in polys.items()]
X=lambda x,d:(x-500)/F*d
# ---- paint: soft uneven colour with visible brush direction
def paint(h,w,col,amp=7,ang=0,l=26):
    n=0
    for s,a in((1.2,.7),(3,1.),(9,1.1)):
        q=rng.randn(h,w,3).astype(np.float32);q=q*.35+q.mean(2,keepdims=True)*1.1;sx,sy=s*(l/8 if ang==0 else 1),s*(1 if ang==0 else l/8);r=60;q=np.pad(q,((r,r),(r,r),(0,0)),mode='wrap');q=cv2.GaussianBlur(q,(0,0),sigmaX=sx,sigmaY=sy)[r:-r,r:-r];q=q-q.mean((0,1));n=n+q/q.std()*a
    return np.clip(np.array(col,np.float32)+n*amp/1.6,0,255)
bgr=lambda h:np.array([int(h[i:i+2],16) for i in(5,3,1)],np.float32)
# ---- street plan. every wall: foot of the left end, foot of the right end (seen from outside), height, material, metres of texture at the left end
nl=np.array([-507,-700.])/864.3;nr=np.array([23,-700.])/700.4;ln=np.array([210,-700.])/730.8;yd=np.array([-158,-700.])/717.6;wd=np.array([40,-700.])/701
c0=np.array([X(275,60),-60.]);c1=np.array([X(345,60),-60.]);lc=np.array([X(82,58),-58.]);yc=np.array([X(735,57),-57.]);w0=np.array([1.77+.057*4.24,-4.24]);m0=np.array([X(523,75),-75.]);m1=np.array([X(590,75),-75.])
WALL=[]
def wall(a,b,h,tex,u0=0,roof=1,y0=0,tint=(1,1,1)): WALL.append(dict(a=list(map(float,a)),b=list(map(float,b)),h=h,y0=y0,t=tex,u=u0,roof=roof,c=tint))
wall(c0+nl*150,c0,21.2,'f2',-150);wall(c0,c1,23.4,'f2',1.5,0);wall(c1,c1+nr*150,21.2,'f2',0)
wall(lc-ln*70,lc,28,'f1',-70);wall(lc,lc+nl*130,28,'f1',0)
wall(m0,m1,17,'f2',0);wall(m1,m1+np.array([.35,-.94])*70,17,'f2',7);wall(m0+nr*70,m0,17,'f2',-70)
g0=np.array([X(695,62),-62.]);wall(g0,g0+np.array([4.2,.6]),22.5,'f2',2,1,0,(.93,.93,1));wall(g0+nr*60,g0,22.5,'f2',-60,1,0,(.93,.93,1))
wall(yc,yc-yd*75,30,'f1',0);wall(yc+nr*4,yc,30,'f1',3)
e0=w0-wd*70;r1=w0-wd*9.3;wall(w0,r1,3.95,'red',0,0);wall(w0,r1,26.2,'f1',0,1,3.95);wall(r1,e0,26.2,'f1',9.3);r2=w0+np.array([12.4,-.31]);wall(r2,w0,3.95,'red',0,0);wall(r2,w0,26.2,'f1',0,1,3.95);wall(w0+np.array([60,-1.5]),r2,26.2,'f1',0)
sL=lc-ln*70;wall(np.array([9.,62.]),np.array([-14.,62.]),25,'f1',0);wall(np.array([-22.,66.]),sL,24,'f2',0);wall(np.array([-14.,62.]),np.array([-10.,150.]),25,'f1',0);wall(np.array([-26.,150.]),np.array([-22.,66.]),24,'f2',0)
y2=yc-yd*75;wall(y2,y2+np.array([-6.,30.]),26,'f2',0)
wall(np.array([X(440,150),-150]),np.array([X(712,150),-150]),13,'far',0,0);wall(np.array([-190.,-130.]),np.array([-120.,-190.]),16,'far',0,0);wall(lc+nl*128+np.array([-1,0]),c0+nl*149,17,'far',0,0);wall(np.array([-26,149.]),np.array([-10,149.]),17,'far',0,0);wall(m1+np.array([.35,-.94])*68,g0+nr*58,17,'far',0,0);wall(yc+nr*3,yc+nr*3+np.array([60,-6.]),24,'f2',0)
# ---- materials taken from the painting: walls and cobbles flattened
def px(P): d=-P[...,2];d=np.where(np.abs(d)<1e-3,1e-3,d);return np.stack([500+F*P[...,0]/d,HZ-F*(P[...,1]-E)/d],-1)
def flat(o,u,v,w,h,ppm):
    a,b=np.meshgrid((np.arange(int(w*ppm))+.5)/ppm,(np.arange(int(h*ppm))+.5)/ppm);q=px(np.array(o)+a[...,None]*np.array(u)+b[...,None]*np.array(v))*S;return cv2.remap(im,q[...,0].astype(np.float32),q[...,1].astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
PP=44;t3=lambda v,y=0:np.array([v[0],y,v[1]])
def shop(w,cols):
    h=int(5.9*PP);o=paint(h,w,bgr(cols[0]),6);k=w//2
    for i in range(2):
        x=i*k;cv2.rectangle(o,(x+int(k*.08),int(1.35*PP)),(x+int(k*.5),int(5.0*PP)),tuple(map(float,bgr(cols[1]))),-1);cv2.rectangle(o,(x+int(k*.6),int(1.35*PP)),(x+int(k*.86),h),tuple(map(float,bgr(cols[2]))),-1)
        for q in(.08,.29,.5): cv2.line(o,(x+int(k*q),int(1.35*PP)),(x+int(k*q),int(5.0*PP)),tuple(map(float,bgr(cols[3]))),2)
    cv2.rectangle(o,(0,int(.45*PP)),(w,int(.95*PP)),tuple(map(float,bgr(cols[3]))),-1);cv2.line(o,(0,2),(w,2),tuple(map(float,bgr('#8d8a90'))),4)
    o=cv2.GaussianBlur(o,(0,0),1.6);return np.clip(o+paint(h,w,(0,0,0),1)*0+(paint(h,w,(128,128,128),6,1)-128),0,255)
def facade(src,sh): a=np.hstack([src,src[:,::-1]]);return np.vstack([a.astype(np.float32),shop(a.shape[1],sh)]).astype(np.uint8)
f1=facade(flat(t3(lc-ln*7.1,26.2),t3(ln),[0,-1,0],7.1,20.3,PP),['#717e86','#8f9b9c','#5b6972','#66727b']);f2=facade(flat(t3(c0+np.array([.05,0]),23.3),[1,0,0],[0,-1,0],5.9,17.4,PP),['#7c8c93','#9ca8a6','#65757f','#71818a'])
# red shop front
h,w=int(3.95*170),int(3.1*170);k=170;red=paint(h,w,bgr('#a4766a'),7,1);rc=lambda x0,y0,x1,y1,c:red.__setitem__((slice(int(y0*k),int(y1*k)),slice(int(x0*k),int(x1*k))),paint(int(y1*k)-int(y0*k),int(x1*k)-int(x0*k),bgr(c),6,1))
rc(0,0,3.1,.42,'#97807b');rc(0,2.72,3.1,3.6,'#4e7067');rc(0,2.68,3.1,2.74,'#b7ada0');rc(0,3.6,3.1,3.66,'#b3aca4');rc(0,3.66,3.1,3.95,'#6f7570')
for x in(0.0,.775,1.55,2.325): rc(x,.42,x+.075,2.7,'#6f5a5a');rc(x,2.74,x+.075,3.6,'#3b574f');cv2.rectangle(red,(int((x+.17)*k),int(.62*k)),(int((x+.69)*k),int(2.5*k)),(100.,102.,138.),5)
red=np.clip(cv2.GaussianBlur(red,(0,0),1.3),0,255).astype(np.uint8);far=np.clip(paint(256,512,bgr('#8fa3ab'),8,1),0,255).astype(np.uint8)
# cobbles: patches of the flattened street, sewn together along the least visible line, so that it repeats without a seam
gp=100;gm=flat([-3.6,0,-6.9],[1,0,0],[0,0,1],3.3,4.1,gp);ok=np.ones(gm.shape[:2],np.uint8);A,B=np.meshgrid((np.arange(gm.shape[1])+.5)/gp-3.6,(np.arange(gm.shape[0])+.5)/gp-6.9);q=px(np.stack([A,0*A,B],-1));mi=cv2.dilate((M>0).astype(np.uint8),np.ones((9,9)));xi,yi=q[...,0],q[...,1]
ok&=((xi>4)&(yi<754)).astype(np.uint8);ok&=1-cv2.remap(mi,xi.astype(np.float32),yi.astype(np.float32),0,borderValue=1);ok[:, int((3.6-1.2)*gp):]=0;ok=cv2.erode(ok,np.ones((5,5)))
gl=gm.astype(np.float32);lo=cv2.GaussianBlur(gl*ok[...,None],(0,0),70)/(cv2.GaussianBlur(ok.astype(np.float32),(0,0),70)[...,None]+1e-3);mu=gl[ok>0].mean(0);gl=gl-lo*.85+mu*.85
T=768;B0=96;OV=40;out=np.zeros((T+OV,T+OV,3),np.float32);ii=cv2.integral(ok);b2=B0+OV;ys,xs=np.where(ii[b2:,b2:]-ii[:-b2,b2:]-ii[b2:,:-b2]+ii[:-b2,:-b2]>=b2*b2*.999);print('cobble patches',len(ys))
def cut(e):
    c=e.copy()
    for i in range(1,len(c)): p=np.pad(c[i-1],1,constant_values=1e18);c[i]+=np.minimum(np.minimum(p[:-2],p[1:-1]),p[2:])
    m=np.zeros_like(e);k=int(np.argmin(c[-1]))
    for i in range(len(c)-1,-1,-1):
        m[i,k:]=1
        if i: a=max(0,k-1);k=a+int(np.argmin(c[i-1][a:k+2]))
    return m
n=T//B0
for r in range(n+1):
    for c in range(n+1):
        y,x=r*B0,c*B0;hh=min(b2,T+OV-y);ww=min(b2,T+OV-x)
        if r==n or c==n: # last row and column: the first ones again, so that it repeats
            continue
        best=None
        for k in rng.choice(len(ys),min(len(ys),260),False):
            p=gl[ys[k]:ys[k]+b2,xs[k]:xs[k]+b2];e=0
            if c: e+=((p[:,:OV]-out[y:y+b2,x:x+OV])**2).mean()
            if r: e+=((p[:OV]-out[y:y+OV,x:x+b2])**2).mean()
            if best is None or e<best[0]: best=(e,p)
        p=best[1];m=np.ones((b2,b2),np.float32)
        if c: m[:,:OV]=np.minimum(m[:,:OV],cut(((p[:,:OV]-out[y:y+b2,x:x+OV])**2).sum(2)))
        if r: m[:OV]=np.minimum(m[:OV],cut(((p[:OV]-out[y:y+OV,x:x+b2])**2).sum(2).T).T)
        m=cv2.GaussianBlur(m,(0,0),1.2)[...,None];out[y:y+b2,x:x+b2]=out[y:y+b2,x:x+b2]*(1-m)+p*m
w_=np.linspace(0,1,OV)[None,:,None];w_=w_*w_*(3-2*w_);out[:,:OV]=out[:,T:T+OV]*(1-w_)+out[:,:OV]*w_;w_=w_.transpose(1,0,2);out[:OV]=out[T:T+OV]*(1-w_)+out[:OV]*w_;cob=np.clip(out[:T,:T],0,255).astype(np.uint8);CM=T/gp
pav=paint(768,768,bgr('#c6cab9'),6)
for y in range(0,768,192): cv2.line(pav,(0,y+3),(768,y+3),tuple(map(float,bgr('#8f9c92'))),2)
for r in range(4):
    x=(r%2)*192+90
    for q in(0,384): cv2.line(pav,(x+q,r*192),(x+q,r*192+192),tuple(map(float,bgr('#99a69b'))),2)
pav=np.clip(cv2.GaussianBlur(pav,(0,0),1),0,255).astype(np.uint8);PM=4.
TEX=dict(f1=(f1,14.2,26.2),f2=(f2,11.8,23.3),red=(red,3.1,3.95),far=(far,14,16),cob=(cob,CM,CM),pav=(pav,PM,PM))
# ---- what is behind the figures: the same street plan, seen from the painter's spot, sewn into the holes
def pave(x,d): return ((x>-.39+.11*(d-2.74))&(d<6.9)&(x<40))
def tex(t,u,v): i,w,h=TEX[t];y=(1-v/h)*i.shape[0];x=u/w*i.shape[1];return cv2.remap(i,np.mod(x,i.shape[1]).astype(np.float32),np.mod(y,i.shape[0]).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP).astype(np.float32)
yy,xx=np.mgrid[0:H0,0:W0];dx=((xx+.5)/S-500)/F;dy=(HZ-(yy+.5)/S)/F;Z=np.full((H0,W0),1e9);own=np.zeros((H0,W0,3),np.float32)
sky=im.astype(np.float32);g=dy<-.002;d=np.where(g,-E/np.minimum(dy,-.002),1e9);x=dx*d;p=pave(x,d);G=np.where(p[...,None],tex('pav',x,-d),tex('cob',x,-d));own[g]=G[g];Z[g]=d[g]
issky=~g
for q in WALL:
    a,b=np.array(q['a']),np.array(q['b']);L=np.linalg.norm(b-a);u=(b-a)/L;den=dx*u[1]+u[0];den=np.where(np.abs(den)<1e-9,1e-9,den) # x=dx*d, z=-d on the line a+u*s
    d=(a[0]*u[1]-a[1]*u[0])/den;s=(dx*d-a[0])*u[0]+(-d-a[1])*u[1];y=E+dy*d;m=(d>.5)&(d<Z)&(s>0)&(s<L)&(y>q['y0'])&(y<q['h'])
    if m.any(): c=tex(q['t'],s+q['u'],y*(26.2/q['h'] if q['t']=='f1' and q['h']>26.2 else 1))*np.array(q['c'][::-1]);own[m]=c[m];Z[m]=d[m];issky&=~m
hole=up((M>0));far_=up(np.isin(M,[8,12,13,14,15,16,17,18,19,20])).astype(np.uint8);hole=cv2.dilate(hole.astype(np.uint8),np.ones((9,9)));cv2.fillPoly(hole,[np.round(np.array([[918,470],[940,470],[940,530],[918,530]])*S).astype(np.int32),np.round(np.array([[800,430],[822,430],[822,490],[800,490]])*S).astype(np.int32),np.round(np.array([[715,430],[735,430],[735,500],[715,500]])*S).astype(np.int32),np.round(np.array([[953,300],[975,300],[975,365],[953,365]])*S).astype(np.int32)],1);hole=hole|cv2.dilate(far_,cv2.getStructuringElement(2,(25,25)));sm=((M==0)).astype(np.uint8)
light=cv2.cvtColor(im,cv2.COLOR_BGR2HSV);# sky: everything pale and warm above the roofs
sk=np.zeros((H0,W0),np.uint8);R=np.round(np.array([[88,0],[735,0],[694,45],[690,140],[600,182],[560,165],[523,180],[520,240],[470,262],[415,185],[365,95],[345,85],[338,36],[280,36],[270,78],[240,98],[190,150],[140,205],[97,262],[85,283],[84,240],[100,236],[100,212],[84,208],[84,140],[91,84],[91,60],[80,55],[79,0]])*S).astype(np.int32);cv2.fillPoly(sk,[R],1);sk&=(1-hole);sk=cv2.erode(sk,np.ones((9,9)));sk&=(im.min(2)>140).astype(np.uint8)
def spread(src,m):  # fill smoothly from what is known, coarse to fine
    if min(src.shape[:2])<6: return np.where(m[...,None]>.01,src/np.maximum(m,1e-3)[...,None],(src.sum((0,1))/max(m.sum(),1e-3))[None,None])
    z=(src.shape[1]//2,src.shape[0]//2);lo=spread(cv2.resize(src,z,interpolation=cv2.INTER_AREA),cv2.resize(m,z,interpolation=cv2.INTER_AREA));return src+(1-m)[...,None]*cv2.resize(lo,(src.shape[1],src.shape[0]))
md=cv2.medianBlur(im,101).astype(np.float32);sk&=(np.abs(im.astype(np.float32)-md).max(2)<16).astype(np.uint8);sk=cv2.erode(sk,np.ones((21,21)));skm=sk.astype(np.float32);SKY=spread(im.astype(np.float32)*skm[...,None],skm);low=cv2.GaussianBlur(SKY,(0,0),70);det=np.clip(im.astype(np.float32)-cv2.GaussianBlur(im,(0,0),30),-9,9)*cv2.GaussianBlur(skm,(0,0),12)[...,None]
SKY=low+det+(paint(H0,W0,(128,128,128),3)-128)*(1-cv2.GaussianBlur(skm,(0,0),12)[...,None]*.8);own[issky]=SKY[issky]
plate=im.astype(np.float32).copy();diff=(im.astype(np.float32)-own);kn=(1-hole).astype(np.float32);rw=(xx>832*S)&(Z<5)&(Z>.5)&(own.max(2)>0);gy=np.abs(own-np.array([185,202,198.])).sum(2);isw=((xx/S-832)*0+(E+dy*Z)>.02)&rw;tone=np.zeros_like(diff)
for c_ in(isw,~isw): c_=c_.astype(np.uint8);q_=cv2.erode(c_,np.ones((9,9))).astype(np.float32)*kn;t_=cv2.GaussianBlur(spread(diff*q_[...,None],q_),(0,0),14);tone[c_>0]=t_[c_>0];fill=np.clip(own+tone*.9,0,255);a=cv2.GaussianBlur(hole.astype(np.float32),(0,0),1.5)[...,None];a=np.maximum(a,hole[...,None]*1.);plate=plate*(1-a)+fill*a;plate=np.clip(plate,0,255).astype(np.uint8)
print('plate ready')
wr=lambda n,i,q:cv2.imwrite(f'public/world/caillebotte_{n}.webp',i,[cv2.IMWRITE_WEBP_QUALITY,q])
wr('plate',cv2.resize(plate,(2048,1552),interpolation=cv2.INTER_AREA),86);wr('sky',cv2.resize(np.clip(SKY,0,255).astype(np.uint8),(1024,776),interpolation=cv2.INTER_AREA),86)
for n in('f1','f2','red','cob','pav'):wr(n,TEX[n][0],84)
# ---- figures: id: distance, thickness, umbrella ellipse [cx, rim y, half width, height, depth m], legs [hip y, centre, feet x], canvas [x0,y0,x1,y1]
Dn=lambda y:E*F/(y-HZ)
FIG=dict(man=(1,2.16,.17,None,[640,606,[585,638],'z'],[494,250,726,878]),umbrella=(2,2.13,.03,[668,276,205,112,.42],None,[456,150,864,424]),woman=(3,2.2,.19,None,None,[698,280,944,872]),
 rightman=(4,1.9,.2,None,[760,1000,[966,1034],'z'],[858,232,1142,952]),rightumb=(5,1.87,.03,[1000,236,272,108,.5],None,[727,128,1273,388]),lamp=(6,Dn(568),-1,None,None,[466,-34,558,574]),
 cart=(7,Dn(414),.05,None,None,[42,284,160,418]),coach=(8,Dn(363),.6,None,None,[330,292,396,366]),walker=(10,Dn(549),.2,[432,340,72,46,.5],[490,381,[352,403],'x'],[334,292,498,558]),
 pair=(11,Dn(549),.2,[70,346,68,38,.48],[480,40,[24,52],'x'],[0,304,136,554]),couple=(12,Dn(409),.24,[262,326,30,27,.5],[402,274,[267,282],'z'],[230,297,306,414]),runner=(13,Dn(363),.2,None,[343,157,[153,162],'x'],[148,318,168,366]),
 group=(14,Dn(347),.3,[182,326,15,9,.6],[338,182,[177,189],'x'],[168,316,199,349]),veil=(15,Dn(350),.3,[224,325,11,8,.5],None,[212,315,237,352]),far=(16,Dn(356),.3,[321,322,11,9,.5],[343,331,[327,335],'x'],[308,309,338,358]),
 ladies=(18,Dn(378),.3,[537,322,25,9,.6],None,[511,310,563,380]),ladder=(19,Dn(362),.2,None,None,[635,312,683,364]))
FY={}
def tri_ext(name,col,al,x0,y0,k):
    """paint what the frame cut off"""
    def body(bounds,y1,src=752):
        for Y in range(int((757.0-y0)*k),min(col.shape[0],int((y1-y0)*k))):
            y=Y/k+y0;t=(y-757)/(y1-757)
            for (l0,r0,l1,r1) in bounds:
                l=l0+(l1-l0)*t;r=r0+(r1-r0)*t;ry=757-abs(((y-757)*.5+34)%68-34);sy=int((ry-y0)*k);a,b=int((l-x0)*k),int((r-x0)*k);A,B=(l0-x0)*k,(r0-x0)*k
                if b<=a:continue
                xs=np.linspace(A+3,B-3,b-a).astype(np.int32).clip(0,col.shape[1]-1);col[Y,a:b]=col[sy,xs]*(1-.16*t);al[Y,a:b]=1
    el=lambda c,r,rgb,an=0:(cv2.ellipse(col,tuple(int(v) for v in((c[0]-x0)*k,(c[1]-y0)*k)),tuple(int(v*k) for v in r),an,0,360,tuple(map(float,bgr(rgb))),-1),cv2.ellipse(al,tuple(int(v) for v in((c[0]-x0)*k,(c[1]-y0)*k)),tuple(int(v*k) for v in r),an,0,360,1.,-1))
    if name=='man': body([(565,606,570,602),(621,656,622,652)],862);el((585,866),(15,9),'#23242b');el((637,866),(14,9),'#23242b');el((582,862),(7,3),'#59606b');el((634,862),(7,3),'#59606b')
    if name=='woman': body([(723,896,716,938)],868)
    if name=='rightman': body([(930,1070,936,1064)],838);body([(948,990,952,986),(1010,1052,1014,1048)],936);el((968,942),(17,8),'#1c1d22');el((1032,942),(17,8),'#1c1d22')
    if name=='lamp':
        c=lambda P,rgb:(cv2.fillPoly(col,[np.array([((x-x0)*k,(y-y0)*k) for x,y in P],np.int32)],tuple(map(float,bgr(rgb)))),cv2.fillPoly(al,[np.array([((x-x0)*k,(y-y0)*k) for x,y in P],np.int32)],1.))
        c([(482,1),(488,-14),(508,-14),(516,1)],'#2f7a66');c([(494,-14),(496,-24),(501,-24),(503,-14)],'#25604f');c([(478,-1),(520,-1),(520,3),(478,3)],'#2c6f5c')
tiles=[];out={}
for name,(i,d,th,um,legs,(x0,y0,x1,y1)) in FIG.items():
    k=S if x1-x0<300 else 2.2;w,h=int(round((x1-x0)*k)),int(round((y1-y0)*k));mir=name in('rightman','rightumb')
    A=np.array([[k/S,0,-x0*k],[0,k/S,-y0*k]],np.float32);me=(M==i).astype(np.uint8);poly=np.zeros_like(M);P=[v for a,q,v in order if q==i][0];cv2.fillPoly(poly,[np.round(np.array(P)).astype(np.int32)],1);after=[q for _,q,_ in order[[q for _,q,_ in order].index(i)+1:]]
    want=me|(poly&np.isin(M,after).astype(np.uint8))
    if name=='umbrella': e=np.zeros_like(M);cv2.fillPoly(e,[np.array([[735,186],[765,195],[800,220],[838,275],[800,297],[776,216],[748,222],[752,210],[744,197]],np.int32)],1);want|=e&(M==5)
    big=lambda m,it=cv2.INTER_CUBIC:cv2.warpAffine(cv2.resize(m.astype(np.float32),(W0,H0),interpolation=it),A,(w,h),flags=cv2.INTER_AREA)
    al=big(want);kn=big(cv2.erode(me,np.ones((3,3))) if min(x1-x0,y1-y0)>60 else me)>.6;col=cv2.warpAffine(im,A,(w,h),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    if mir:  # cut off by the frame: the other half is the same, turned over
        c=int((1000-x0)*k)-2;n_=w-c;r_=np.clip(c-1-np.arange(n_),0,None);al[:,c:]=al[:,r_];col[:,c:]=col[:,r_];kn[:,c:]=kn[:,r_]
    al=np.ascontiguousarray(al.astype(np.float32))
    if name=='rightumb': al[int((277-y0)*k):,int((1000-x0)*k):]=0
    if name=='umbrella': al=cv2.morphologyEx(al,cv2.MORPH_CLOSE,cv2.getStructuringElement(2,(41,41)))*(np.arange(h)[:,None]<(296-y0)*k)+al*(np.arange(h)[:,None]>=(296-y0)*k)
    al=np.clip((cv2.GaussianBlur(al,(0,0),1.4 if x1-x0>60 else .8)-.5)*1.6+.5,0,1)
    u=(~kn).astype(np.uint8);dt,lb=cv2.distanceTransformWithLabels(u,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL);iy,ix=np.where(u==0);lut=np.zeros((lb.max()+1,2),int);lut[lb[iy,ix]]=np.c_[iy,ix];nn=lut[lb];nc=col[nn[...,0],nn[...,1]];bl=cv2.GaussianBlur(nc,(0,0),4);col=np.ascontiguousarray(np.where(kn[...,None],col,nc*.4+bl*.6).astype(np.float32))
    tri_ext(name,col,al,x0,y0,k)
    # how thick, in metres: round like a body; umbrellas are domes
    st=2 if x1-x0>60 else 1;gw,gh=int((x1-x0)/st)+1,int((y1-y0)/st)+1;ma=(al>.5).astype(np.uint8);ma=cv2.copyMakeBorder(ma,2,2,2,2,cv2.BORDER_CONSTANT)
    if name in('man','rightman','woman'): ma[-3:]=ma[-4]
    dm=cv2.distanceTransform(ma,cv2.DIST_L2,5)[2:-2,2:-2]/k*d/F;Rr=max(abs(th),.02);f=np.clip(dm/Rr,0,1);t=Rr*np.sqrt(1-(1-f)**2)
    X_,Y_=np.meshgrid(np.arange(w)/k+x0,np.arange(h)/k+y0)
    if name=='lamp':
        t=np.zeros((h,w),np.float32)
        for r in range(h):
            q=np.where((al[r]>.5)&(np.abs(X_[r]-499)<30))[0]
            if len(q): a_,b_=q[0],q[-1];c_=(a_+b_)/2;hw=(b_-a_)/2+.6;t[r]=np.sqrt(np.clip(hw**2-(np.arange(w)-c_)**2,0,None))/k*d/F
        t=np.where((Y_>78)&(Y_<89)&(np.abs(X_-498)>5),np.minimum(dm*1.0,.02),t)
    if um: cx,cy,ea,eb,D=um;r2=((X_-cx)/ea)**2+(np.where(Y_<cy,(cy-Y_)/eb,(Y_-cy)/(eb*.55)))**2;ue=D*np.sqrt(np.clip(1-r2,0,1))*(al>.3);ue=ue*np.clip(1-(Y_-cy-eb*.05)/(eb*.5),0,1);ue=cv2.GaussianBlur(ue.astype(np.float32),(0,0),ea*.045*k);t=np.maximum(t,ue)
    t=cv2.GaussianBlur(t.astype(np.float32),(0,0),max(1.,1.4*k));gx=np.clip(np.arange(gw)*st*k,0,w-1).astype(np.float32);gy=np.clip(np.arange(gh)*st*k,0,h-1).astype(np.float32);GX,GY=np.meshgrid(gx,gy)
    tg=cv2.remap(t,GX,GY,1);ag=cv2.remap(cv2.dilate((al>.05).astype(np.float32),np.ones((int(st*k*2)+1,)*2)),GX,GY,0)
    back=None
    if name=='man':
        back=col.copy();m=np.zeros((h,w),np.uint8);pl=lambda P:cv2.fillPoly(m,[np.array([((x-x0)*k,(y-y0)*k) for x,y in P],np.int32)],1);pl([(572,322),(625,316),(634,360),(622,470),(640,560),(560,560),(575,440),(580,385)]);pl([(545,545),(625,545),(660,700),(545,700)]);pl([(650,415),(678,415),(684,480),(645,470)])
        coat=paint(h,w,bgr('#33383c'),6,1);hair=paint(h,w,bgr('#4a3626'),6,1);v=np.where((Y_<352)[...,None],hair,coat);ms=cv2.GaussianBlur(m.astype(np.float32),(0,0),4)[...,None];back=back*(1-ms)+v*ms
    if name=='woman':
        back=col.copy();m=np.zeros((h,w),np.uint8);cv2.fillPoly(m,[np.array([((x-x0)*k,(y-y0)*k) for x,y in[(733,325),(785,325),(786,400),(740,405),(733,370)]],np.int32)],1);ms=cv2.GaussianBlur(m.astype(np.float32),(0,0),4)[...,None];v=np.where((Y_<372)[...,None],paint(h,w,bgr('#3a2c22'),6,1),paint(h,w,bgr('#4d423f'),6,1));back=back*(1-ms)+v*ms
    if name=='rightman': # from the front: face with a beard, white shirt
        back=col.copy();e=lambda c,r,cc:cv2.ellipse(back,tuple(int(v) for v in((c[0]-x0)*k,(c[1]-y0)*k)),tuple(int(v*k) for v in r),0,0,360,tuple(map(float,bgr(cc))),-1);e((1000,338),(25,34),'#b98d74');e((1000,356),(23,20),'#5d4634');e((1000,349),(8,3),'#a4594c');e((991,328),(4,2),'#2c2a30');e((1009,328),(4,2),'#2c2a30');cv2.fillPoly(back,[np.array([((x-x0)*k,(y-y0)*k) for x,y in[(982,374),(1018,374),(1004,440),(996,440)]],np.int32)],(214.,218.,214.));back=np.where((Y_<312)[...,None],col,cv2.GaussianBlur(back,(0,0),1.6));back=np.clip(back+paint(h,w,(0,0,0),4)*0+(paint(h,w,(128,128,128),4,1)-128),0,255)
    rgba=np.dstack([np.clip(col,0,255),al*255]).astype(np.uint8);L=[(name,rgba)]
    if back is not None: L.append((name+'_b',np.dstack([np.clip(back,0,255),al*255]).astype(np.uint8)))
    tiles+=L;out[name]=dict(d=float(d),x=x0,y=y0,w=x1-x0,h=y1-y0,st=st,gw=gw,gh=gh,legs=legs,cx=float((x0+x1)/2 if not mir else 1000),foot=float(y1),t=base64.b64encode(np.clip(tg/.7*255,0,255).astype(np.uint8).tobytes()).decode(),m=base64.b64encode(np.packbits((ag>.5).ravel(),bitorder='little').tobytes()).decode())
tiles.sort(key=lambda t:-t[1].shape[0]);AW=2560;x=y=rh=0;pos={}
for n_,t in tiles:
    h,w=t.shape[:2]
    if x+w+4>AW: x=0;y+=rh+4;rh=0
    pos[n_]=(x,y,w,h);x+=w+4;rh=max(rh,h)
AH=y+rh;at=np.zeros((AH,AW,4),np.uint8);at[...,:3]=90
for n_,t in tiles: a,b_,w,h=pos[n_];at[b_:b_+h,a:a+w]=t
wr('figures',at[...,:3],88);wr('cut',at[...,3],90);print('atlas',at.shape)
for n_,o in out.items():
    r=lambda q:[q[0]/AW,q[1]/AH,q[2]/AW,q[3]/AH];o['uv']=r(pos[n_])
    if n_+'_b' in pos:o['back']=r(pos[n_+'_b'])
json_=dict(F=F,HZ=HZ,E=E,W=1000,H=H0/S,walls=WALL,tex={n:[t[1],t[2]] for n,t in TEX.items()},figs=out);open('src/worlds/stage_caillebotte.js','w').write('// made by tools/stage_caillebotte.py: street plan and figures, measured in the painting\nexport default '+json.dumps(json_)+'\n')
z=lambda i,h:cv2.resize(i,(round(i.shape[1]*h/i.shape[0]),h),interpolation=3)
cv2.imwrite('out/cb1.jpg',np.vstack([np.hstack([z(own.astype(np.uint8),620),z(plate,620)])]));bg=np.full((AH,AW,3),(120,60,160),np.float32);al=at[...,3:]/255.;cv2.imwrite('out/cb2.jpg',z((bg*(1-al)+at[...,:3]*al).astype(np.uint8),1100));cv2.imwrite('out/cb3.jpg',np.hstack([z(f1,600),z(f2,600),z(red,600),z(cob,600),z(pav,600)]))
