"""The wardrobe of 1884: skirts, bodices, hats, parasols, sticks. Built on the standing body, so that they fit every figure."""
import numpy as np,trimesh
from wear import *
from sew import *
def outline(T,ys,n=96,ease=.012,legs=True):
    """how wide the body is at every height (the hull, as cloth hangs): centre and radius in n directions"""
    b=T.r;keep=(T.w.arm['L']<.3)&(T.w.arm['R']<.3);f=b.part();f=f[keep[f].all(1)];V,F=vol.compact(b.Y,f);m=trimesh.Trimesh(V,F,process=False);a=np.linspace(0,2*np.pi,n,endpoint=False);d=np.stack([np.sin(a),np.cos(a)],1);R=[];C=[]
    for y in ys:
        s=m.section([0,1,0],[0,y,0]);p=s.vertices[:,[0,2]] if s is not None else np.zeros((1,2));c=(p.min(0)+p.max(0))/2;R.append(((p-c)@d.T).max(0)+ease);C.append(c)
    R=np.array(R);R=R*np.cos(0);return np.array(C),R,a
def skirt(T,m,top=.13,low=.03,flare=.13,bustle=.0,front=.0,pleats=22,depth=.012,n=168,rows=46,label='skirt',follow=.0,wob=.3,seed=2,train=0,hug=.5,tint=None):
    """from the waist to above the ground. bustle: how far it stands out behind (metres); follow: how much it goes with the legs (sitting: 1)"""
    k=T.w.size;b=T.r;y0=b.Y[b.skin_][:,1].min();P=T.R.TP;yw=P[0][1]+(P[4][1]-P[0][1])*top;ys=np.linspace(yw,y0+low*k,rows);C,R,a=outline(T,ys,n,.006*k);hip=np.argmax(R.mean(1));
    for i in range(1,rows):R[i]=np.maximum(R[i],R[i-1]*(1 if i>hip else 0.))
    s=np.linspace(0,1,rows);rg=np.random.default_rng(seed);c0=C[0];C=c0+(C-c0)*np.interp(s,[0,.3,1],[1,.6,.35])[:,None];bk=np.clip(-np.cos(a),0,1);ba=np.interp(s,[0,.03,.09,.2,.34,.55,1],[0,.35,.9,1.,.86,.62,.55]);R=R+(flare*k*np.interp(s,[0,.12,.45,1],[0,.05,.38,1]))[:,None]+bustle*k*ba[:,None]*bk[None]**1.3+front*k*s[:,None]*np.clip(np.cos(a),0,1)[None]+train*k*np.clip((s-.6)/.4,0,1)[:,None]**2*bk[None]
    ph=a*pleats+np.interp(a,np.linspace(0,2*np.pi,pleats//2+1),np.r_[rg.normal(0,1.1,pleats//2),0]*np.r_[0,np.ones(pleats//2-1),0]);am=rg.uniform(.55,1.3,pleats*2);am=np.interp(a,np.linspace(0,2*np.pi,pleats*2),np.r_[am[:-1],am[0]]);w=np.cos(ph+wob*np.sin(s[:,None]*3+a*2));w=np.sign(w)*np.abs(w)**.75;R=R+depth*k*am*w*np.interp(s,[0,.05,.3,1],[.25,.45,.8,1.25])[:,None]
    X=C[:,:1]+R*np.sin(a);Z=C[:,1:]+R*np.cos(a);Y=np.repeat(ys[:,None],n,1)+.006*k*np.sin(a*3+1)*(s[:,None]**3)-train*k*.0;p=grid(np.stack([X,Y,Z],-1),m,True,name=label,flip=True);ix=T.b.ix;W=np.zeros((len(p.V),T.b.rig.W.shape[1]));W[:,ix['root']]=1;c=Cloth(p.V,p.F,W,m,label,tint)
    if follow:
        q=T.own(p,m,label);al=np.zeros(W.shape[1]);g=np.clip(np.interp(np.repeat(s,n),[0,.08,.3],[0,.3,1])*follow,0,1)[:,None];c.W=W*(1-g)+q.W*g
    c.pin=np.repeat(np.interp(s,[0,.03,.12,1],[1,1,.6,.42]),n);return c
def drape_over(T,c0,m,y0,y1,label='overskirt',lift=.02,folds=9,depth=.016,fall=(.5,.25),tint=None):
    """the second skirt of the time, drawn up in cross folds: taken from a skirt, a little wider. fall: how far down in front and behind (0..1 of the skirt)"""
    c=c0.copy();c.name=label;c.m=m;c.tint=tint;k=T.w.size;ys=c.P[:,1];hi,lo=ys.max(),ys.min();s=(hi-ys)/(hi-lo);a=np.arctan2(c.P[:,0]-c.P[:,0].mean(),c.P[:,2]-c.P[:,2].mean());f=fall[0]+(fall[1]-fall[0])*(.5-.5*np.cos(a))+.05*np.sin(a*2+1);N=normals(c.P,c.F);u=s/np.maximum(f,.05);c.P=c.P+N*(lift*k*(1-.0*u)+depth*k*np.sin(2*np.pi*(u*folds*.5+.35*np.cos(a)+.18*np.sin(a*3+1)))*np.clip(u*3,0,1))[:,None];c.cut(s-f);return c
def bodice(T,m,low=.02,ease=.003,sleeve=1.9,label='bodice',fine=1,pin=.8):
    c=T.jersey(m,sleeve,ease,.0,label,pin,low=low,fine=fine);return c
def follow_all(T,C,**k):
    """no simulation: for what fits tightly or hangs still"""
    for c in C:T.follow(c,**k)
def basque(T,m,down=.10,out=.03,bustle=.05,label='basque'):
    c=skirt(T,m,top=.16,low=.03,flare=.10,bustle=bustle,pleats=12,depth=.006,rows=40);hi=c.P[:,1].max();a=np.arctan2(c.P[:,0],c.P[:,2]-c.P[:,2].mean());c.cut(hi-c.P[:,1]-(down+.05*np.clip(-np.cos(a),0,1)+.03*np.clip(np.cos(a),0,1)**4)*T.w.size);c.P=c.P+normals(c.P,c.F)*out*.3;c.name=label;return c
def buttons(T,p,m,t0=.25,t1=.97,n=11,r=.0055,tint=(.6,.6,.65)):T.w.button(p,np.linspace(t0,t1,n),r,m,tint)
def parasol(w,hand,tip,m='parasol',R=.48,H=.24,edge=None,stick='wood',ribs=8,lace=0,inner=None,tint=None):
    """hand: where it is held; tip: the top of the stick"""
    hand,tip=np.asarray(hand,float),np.asarray(tip,float);up=unit(tip-hand);x=unit(np.cross(up,[.3,.1,1]));z=np.cross(x,up);n=ribs*12;a=np.linspace(0,2*np.pi,n,endpoint=False);G=[];D=[]
    for sgn in(0,1):
        L=[]
        for s in np.linspace(.0 if 0 else .015,1,16):
            r=R*s;h=-H*(s**1.9);sc=np.abs(np.sin(a*ribs/2));dip=-.045*R/.48*(1-np.abs(np.cos(a*ribs/2)))*s**2;r2=r*(1-.035*(1-np.abs(np.cos(a*ribs/2)))*s);L.append(tip-up*.05+up*(h+dip+(-.004 if sgn else 0))[:,None]+np.outer(np.cos(a)*r2,x)+np.outer(np.sin(a)*r2,z))
        G.append(np.array(L))
    w.out.append(grid(G[0],m,True,tint=tint,name='parasol'));w.out.append(grid(G[1],inner or m,True,flip=True,tint=np.array([.86,.86,.92])*(1 if tint is None else np.asarray(tint)),name='parasol'));E=np.array([G[0][-1],G[0][-1]*.5+G[1][-1]*.5-up*(.014+.010*lace),G[1][-1]]);w.out.append(grid(E,edge or m,True,name='parasol'))
    w.out.append(tube([hand-up*.16,hand,tip-up*.02,tip+up*.05],[.008,.007,.006,.003],stick,8,name='stick'));w.out.append(ball(hand-up*.17,.014,stick,8,name='stick'))
    for i in range(ribs):
        q=a[int((i+.5)*12)%n] if 0 else 2*np.pi*i/ribs;e=x*np.cos(q)+z*np.sin(q);w.out.append(tube([tip-up*.06,tip-up*(.05+H*.28)+e*R*.55,tip-up*(.055+H)+e*R],[.0025,.0025,.002],stick,5,cap=False,name='rib'));w.out.append(tube([tip-up*.30*R/.48,tip-up*(.06+H*.28)+e*R*.55],[.002,.002],stick,5,cap=False,name='rib'))
def tophat(w,m='hat2',h=.135,R=.148,cr=.094,tilt=.12,band='dark',c=(0,.57,-.16)):
    U,Z,hu=w.headframe();up=unit(U-Z*tilt);c=w.at(list(c));sd=lambda a,r,y:.016*np.sin(a)**2*max(0,(r-cr)/(R-cr))-.008*np.cos(a)**2*max(0,(r-cr)/(R-cr));P=[(.001,h)]+[(cr*t,h+.001) for t in(.4,.8,.97)]+[(cr*1.03,h-.005),(cr*.97,h*.72),(cr*.955,h*.45),(cr*.985,h*.15),(cr,.004),(cr*1.05,0),(R*.8,.0),(R,.006),(R*1.01,.010),(R*.985,.011),(R*.8,.004),(cr*.97,-.003),(cr*.93,.02)];w.out.append(lathe(P,c,up,Z,m,72,sx=.90,sz=1.08,bend=sd,name='hat'));w.out.append(lathe([(cr*.995,.006),(cr*1.01,.022),(cr*.985,.036)],c,up,Z,band,72,sx=.90,sz=1.08,name='band'));tuck(w,c,up,cr,h)
def bonnet(w,m,band='band',flower=None,feather=None,R=.115,cr=.082,h=.085,c=(0,.52,-.28),tilt=.35,seed=1,ribbon=True):
    """a small hat high on the hair, with ribbon, flowers or a feather"""
    U,Z,hu=w.headframe();up=unit(U-Z*tilt);c=w.at(list(c));X=np.cross(U,Z);rg=np.random.default_rng(seed);bend=lambda a,r,y:.03*max(0,(r-cr)/(R-cr))*(.3+.7*np.cos(a)**2)+.004*np.sin(a*5)
    w.out.append(lathe([(.001,h),(cr*.5,h*.98),(cr*.85,h*.86),(cr*.97,h*.6),(cr,h*.25),(cr*1.02,.004),(R*.85,-.002),(R,.0),(R*1.0,.005),(R*.85,.003),(cr*.95,.0)],c,up,Z,m,64,sx=.92,sz=1.05,bend=bend,name='hat'));w.out.append(lathe([(cr*1.02,.004),(cr*1.05,.018),(cr*1.01,.032)],c,up,Z,band,64,sx=.92,sz=1.05,name='band'))
    tuck(w,c,up,cr,h)
    if flower:
        for i in range(16):
            a=rg.uniform(-1.3,1.3);q=c+up*rg.uniform(.02,.075)+Z*np.cos(a)*cr*rg.uniform(.9,1.15)+X*np.sin(a)*cr*rg.uniform(.9,1.1);r=rg.uniform(.010,.019);pt=[]
            b0=ball(q,r*np.array([1,.75,1]),flower if i%4 else 'leaf',9,tint=rg.uniform(.82,1.15)*np.ones(3),name='flower');n=b0.N();b0.V+=n*(r*.28*np.sin(np.arctan2((b0.V-q)@X,(b0.V-q)@Z)*5+i))[:,None];w.out.append(b0)
    if feather:
        for j in range(3):
            P=spline([c+up*.03-Z*.02+X*.02*(j-1),c+up*(.10+.02*j)-Z*(.05+.02*j),c+up*(.12+.01*j)-Z*(.14+.02*j),c+up*(.06)-Z*(.20+.02*j)],26)
            for i in range(2,26):
                for g in(-1,1):t=P[min(i+1,25)]-P[i-1];sd=unit(np.cross(t,up))*g;w.out.append(tube([P[i],P[i]+sd*.016+unit(t)*.012,P[i]+sd*.022+unit(t)*.030-up*.006],[.0028,.003,.0008],feather,4,flat=.4,cap=False,tint=rg.uniform(.8,1.15)*np.ones(3),name='feather'))
    if ribbon:
        ch=w.at([0,-1.02,.25]);
        for g in(-1,1):w.out.append(tube(spline([c+X*g*cr*.92,w.at([g*.68,0,-.05]),w.at([g*.52,-.75,.05]),ch+X*g*.008],18),.007,band,7,flat=.3,name='ribbon'))
        for g in(-1,1):w.out.append(tube(spline([ch,ch+X*g*.03+Z*.016,ch+X*g*.045-U*.012,ch+X*g*.008-U*.006],12),[.006]*12,band,7,flat=.5,name='bow'));w.out.append(tube(spline([ch,ch+X*g*.012+Z*.01-U*.04,ch+X*g*.02-U*.09],10),[.006]*10,band,7,flat=.3,name='bow'))
def updo(T,m='hair',bun=(0,.25,-1.02),r=.055,fringe=False,seed=2,tint=None,locks=90):
    """hair drawn up and pinned, fringe on the forehead"""
    w=T.w;w.hair(m=m,T=.015,front=.50,side=-.05,back=-.30,strand=52,amp=.0028,ear=.15,tint=tint,parts=[(bun,np.array([.52,.46,.42])*r/.055*.62)],name='hair');
    if fringe:w.strands(70,(.18,.34),.0046,m=m,seed=seed,lift=.004,end=.012,down=.5,wave=.5,hang=1,region=lambda p:p[2]>.35 and p[1]>.3,tint=tint)
    w.strands(locks,(.5,.9),.0042,m=m,seed=seed+1,lift=.0015,end=.0,down=-.25,wave=.05,hang=0,region=lambda p:p[1]>-.1,tint=tint,flat=.35)
def earrings(w,m='gold'):
    for g in(-1,1):w.out.append(ball(w.at([g*.66,-.42,-.12]),.005,m,7,name='ring'))
