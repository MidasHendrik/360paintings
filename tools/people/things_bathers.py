"""The things in Bathers at Asnières: dog, clothes on the grass, boots, hats, rug, boats, bridge, factories, houses. Everything built, nothing cut out."""
import numpy as np,trimesh,vol,sys,pickle
from kit import *
import garb,mh
F_,HZ,EY,CX=2000.,543.,1.2,1100.
at=lambda x,y,d:np.array([(x-CX)/F_*d,EY+(HZ-y)/F_*d,-d])
def ell(Q,c,r,R=None):
    q=Q-np.asarray(c,float);q=q if R is None else q@np.asarray(R);r=np.broadcast_to(np.asarray(r,float),(3,));k=np.linalg.norm(q/r,axis=1);return (k-1)*r.min()*np.where(k<1,1,1)
def cap(Q,a,b,ra,rb):
    a,b=np.asarray(a,float),np.asarray(b,float);u=b-a;t=np.clip(((Q-a)@u)/(u@u),0,1);return np.linalg.norm(Q-a-t[:,None]*u,axis=1)-(ra+(rb-ra)*t)
def blob(parts,h,k,m,name,pad=.05,relax_=3,sm=None):
    lo=np.min([np.min([np.min(np.atleast_2d(c),0)-np.max(r) for c,r in [p[1]]],0) for p in parts],0)-pad;hi=np.max([np.max(np.atleast_2d(p[1][0]),0)+np.max(p[1][1]) for p in parts],0)+pad;g=vol.Grid(lo,hi,h);Q=g.pts();f=None
    for p in parts:d=p[0](Q).reshape(g.n);f=d if f is None else smin(f,d,p[2] if len(p)>2 else k)
    V,F=g.surf(f);V=relax(V,F,relax_);return Piece(V,F,m,name=name)
E_=lambda c,r,R=None,k=.02:(lambda Q:ell(Q,c,r,R),(c,r),k)
C_=lambda a,b,ra,rb,k=.02:(lambda Q:cap(Q,a,b,ra,rb),(np.array([a,b]),max(ra,rb)),k)
def fur(p,n,L,r,flow,seed=1,m=None,out=.25,where=None,curl=.0,drop=.3):
    """locks of hair growing out of a body along flow(point, normal)"""
    rg=np.random.default_rng(seed);V,F=p.V,p.F;N=p.N();A=np.linalg.norm(np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]),axis=1)
    if where is not None:A=A*where(V[F].mean(1))
    f=F[rg.choice(len(F),n,p=A/A.sum())];b=rg.dirichlet([1,1,1],n);P=(V[f]*b[...,None]).sum(1);Nn=unit((N[f]*b[...,None]).sum(1));D=flow(P,Nn);D=unit(D-Nn*(D*Nn).sum(1)[:,None]);l=np.broadcast_to(np.asarray(L(P) if callable(L) else L,float),(n,))*rg.uniform(.6,1.35,n);k=6;t=np.linspace(0,1,k);S_=unit(np.cross(D,Nn));ph=rg.uniform(0,6,n);VV=[];FF=[];TT=[];DD=[];o=0;a=np.linspace(0,2*np.pi,5,endpoint=False)
    for i in range(n):
        c=P[i]+np.outer(t*l[i],D[i])+np.outer((.15+out*np.sin(t*np.pi*.8))*l[i]*.35*(t>0),Nn[i])+np.outer(curl*np.sin(t*5+ph[i])*l[i]*t,S_[i])-np.outer(drop*l[i]*t**2,[0,1,0]);w=r*rg.uniform(.7,1.3)*np.array([.6,1.1,1.1,.85,.5,.05]);G=np.array([c[j]+w[j]*(np.outer(np.cos(a),S_[i])+.45*np.outer(np.sin(a),Nn[i])) for j in range(k)]);q=grid(G,m or p.m,True);VV.append(q.V);FF.append(q.F+o);TT.append(np.full((len(q.V),3),rg.uniform(.90,1.10)));DD.append(np.repeat(D[i][None],len(q.V),0));o+=len(q.V)
    return Piece(np.vstack(VV),np.vstack(FF),m or p.m,np.vstack(TT),np.vstack(DD),'fur')
def dog():
    s=1.08;X=lambda x,y,z=0.:np.array([(x-400)*.00098*s,(1412-y)*.00098*s,z*s]);O=[]
    body=blob([E_(X(446,1328,-.01),[.062*s,.068*s,.060*s]),C_(X(325,1330),X(440,1335),.056*s,.060*s,.03),E_(X(304,1322,.005),[.052*s,.070*s,.055*s]),C_(X(308,1290),X(330,1240),.046*s,.034*s,.03),E_(X(338,1222),[.040*s,.036*s,.035*s],None,.015),C_(X(355,1232,.004),X(394,1246,.008),.022*s,.0145*s,.015),
        C_(X(290,1350,.030),X(262,1385,.05),.024*s,.018*s),C_(X(262,1385,.05),X(212,1400,.06),.0165*s,.0155*s,.01),C_(X(312,1355,.035),X(300,1395,.085),.024*s,.017*s),C_(X(300,1395,.085),X(262,1412,.10),.0165*s,.016*s,.01),E_(X(212,1402,.062),[.020*s,.011*s,.014*s],None,.008),E_(X(258,1412,.102),[.020*s,.011*s,.014*s],None,.008),
        E_(X(458,1362,.035),[.052*s,.045*s,.032*s]),C_(X(440,1390,.055),X(402,1404,.075),.018*s,.014*s),E_(X(396,1408,.077),[.022*s,.011*s,.014*s],None,.008),C_(X(492,1372,-.01),X(545,1398,.01),.018*s,.013*s),C_(X(545,1398,.01),X(606,1410,.03),.013*s,.006*s)],.0052,.02,'dog','dogbody');O.append(body)
    for z,g in((.040,1),(-.036,-1)):
        q=blob([C_(X(330,1216,z*.8),X(322,1262,z*1.05),.012*s,.019*s),C_(X(322,1262,z*1.05),X(318,1290,z*1.0),.019*s,.011*s)],.0042,.01,'dog','ear');c=q.V[:,2].mean();q.V[:,2]=c+(q.V[:,2]-c)*.55;q.T*=.86;O.append(q);O.append(fur(q,190,.022*s,.0017,lambda P,N:np.tile([.1,-1.,0],(len(P),1)),3,out=.14,curl=.16,drop=.1))
    def flow(P,N):
        x=P[:,0]/(.00098*s)+400;return np.stack([np.where(x<330,-.15,1.),np.where(x<345,-1.,-.45),np.zeros(len(P))],1)
    mz=lambda P:np.where((P[:,0]>(365-400)*.00098*s)&(P[:,1]>.145*s),.05,1.);O.append(fur(body,1150,lambda P:np.interp(P[:,0]/(.00098*s)+400,[200,262,300,345,420,500,620],[.009,.014,.026,.011,.018,.026,.042]),.0016,flow,2,out=.10,curl=.10,drop=.12,where=mz));O.append(fur(body,190,.045*s,.0017,lambda P,N:np.tile([.7,-.7,.1],(len(P),1)),5,out=.2,curl=.2,drop=.25,where=lambda P:(P[:,0]>.11*s)*1.))
    O.append(ball(X(405,1243,.009),[.0085*s,.0075*s,.0085*s],'dark',9,name='nose'));
    for z in(.026,-.020):O.append(ball(X(356,1222,z*.95),.0055*s,'dark',8,name='eye2'))
    O.append(tube(spline([X(398,1254,.010),X(380,1256,.017),X(362,1250,.022)],8),.0012,'dark',5,name='mouth'))
    for p in O:p.V=p.V@trimesh.transformations.rotation_matrix(-.12,[0,1,0])[:3,:3].T+[(400-CX)/F_*2.0,0,-2.0];
    return O
def sheet(w,d,nx,nz,m,name,c,y=.12,sq=(1.5,1.4),amp=(.05,.05),seed=1,bumps=(),frames=70,yaw=0,mass=.25,bend=7.,fr=(2.1,1.6),tint=None,fold=None,pins=None):
    """a piece of linen pushed together and dropped: Blender works out how it lies. c: place on the ground; bumps: spheres or boxes underneath (centre, radius)"""
    import bpy,clay,sim
    rg=np.random.default_rng(seed);u,v=np.meshgrid(np.linspace(-.5,.5,nx),np.linspace(-.5,.5,nz));x=u*w/sq[0];z=v*d/sq[1];h=y+amp[0]*np.sin(u*2*np.pi*w/sq[0]*fr[0]+1.6*np.sin(v*3+seed))+amp[1]*np.sin(v*2*np.pi*d/sq[1]*fr[1]+1.5*np.sin(u*3.4+seed*2))+.05*noise(np.stack([u.ravel()*4,v.ravel()*4,0*u.ravel()],1),1,seed).reshape(u.shape)
    P=np.stack([x,h,z],-1)
    if fold is not None:P=fold(P,u,v)
    R=trimesh.transformations.rotation_matrix(yaw,[0,1,0])[:3,:3];g=grid(P@R.T,m,False,name=name,tint=tint);clay.reset();bpy.context.scene.gravity=(0,0,-9.81);gr=np.array([[-3,0,-3],[3,0,-3],[3,0,3],[-3,0,3]],float);o=clay.mesh('g',gr,[[0,2,1],[0,3,2]]);sim.collider(o,.004)
    for q,r in bumps:b=ball(np.asarray(q,float),r,'x',14);o=clay.mesh('b',b.V,b.F);sim.collider(o,.004)
    o=clay.mesh('cloth',g.V,g.F);sim.cloth(o,np.zeros(len(g.V)),mass=mass,tension=12,bend=bend,frames=frames,quality=7,selfd=.004,coll=.004);sim.run(frames);V=relax(sim.co(o),g.F,12);Fg=g.F if normals(V,g.F)[:,1].mean()>0 else g.F[:,::-1];V,F=hemmed(V,Fg,.008,.0022);p=Piece(V+np.asarray(c,float),F,m,tint,name=name);p.D=unit(np.cross(p.N(),[.3,.2,1.]));return p
def place(P,R=None,c=(0,0,0),o=None,k=1.):
    for p in P:
        if o is not None:p.V=p.V-o
        p.V=p.V*k
        if R is not None:p.V=p.V@R.T;p.D=p.D@R.T
        p.V=p.V+np.asarray(c,float)
    return P
rot=lambda a,ax:trimesh.transformations.rotation_matrix(a,ax)[:3,:3]
_B=None
def boot(m='boot',side='R',name='toigo_ankle_boots_male',loops=True,tint=None):
    global _B
    if _B is None:
        from body import Body;_B=Body('male',.45)
    P,F,W,_=garb.rest(_B,name);s=1 if side=='L' else -1;k=P[:,0]*s>0;V,F=vol.compact(P,F[k[F].all(1)]);V=V-[V[:,0].mean(),V[:,1].min(),V[:,2].mean()];V,F=trimesh.remesh.subdivide_loop(V,F,iterations=1);T=np.ones((len(V),3))*(1 if tint is None else tint);T*=(1-.45*S(.018,.012,V[:,1]))[:,None];p=Piece(V,F,m,T,name='boot');h=V[:,1].max();t=V[V[:,1]>h-.01];a=np.arctan2(t[:,0],t[:,2]);
    # the leather sags and creases above the foot
    c=t.mean(0);d=.0035*np.cos(V[:,1]*190+2*noise(V,16,3))*S(.05,.08,V[:,1])*S(h-.01,h-.05,V[:,1]);p.dent(d);O=[p]
    if loops:
        for z in(t[:,2].max(),t[:,2].min()):O.append(tube(spline([[c[0]-.008,h-.02,z],[c[0]-.010,h+.022,z],[c[0]+.010,h+.022,z],[c[0]+.008,h-.02,z]],12),.0032,'dark',6,flat=.5,name='loop'))
    return O
def clothes():
    """white linen on the grass, with dark trousers rolled up, two brown boots and a straw hat against it"""
    g=lambda x,y,d:at(x,y,d);G=.36;O=[];c=np.array([-.02,0,-2.78])
    O.append(sheet(1.75,1.5,96,82,'linen','linen',c,y=.18,sq=(1.95,1.8),amp=(.085,.07),seed=4,fr=(3.4,2.8),bend=3.2,bumps=[((-.17,.0,-.18),.085),((.08,.0,-.05),.07),((.30,.0,.12),.05)],yaw=-.12))
    O.append(sheet(.75,.55,48,36,'linen','linen2',c+[.34,.0,.28],y=.10,sq=(1.5,1.35),amp=(.05,.04),seed=9,yaw=.3,fr=(2.6,2.),bend=3.))
    # dark trousers, one leg over the other
    for i,(a,m_,b,r) in enumerate((([-.58,.045,.10],[-.40,.055,.15],[-.13,.060,.07],.060),([-.52,.085,.02],[-.36,.115,.07],[-.17,.085,.03],.052))):
        P=spline([a,m_,b],44);q=tube(P,np.r_[.35,.75,.95,np.ones(38),.95,.75,.4]*r,'dark',40,flat=.55,up=[0,1,0],name='trousers');x=q.V;q.dent(.007*noise(x,8,i)+.0035*np.sin(noise(x,7,i+5)*16+x[:,0]*30));q.V+=c;O.append(q)
    b=boot();place(b,rot(1.35,[0,1,0]),c+[.13,.022,.25]);O+=b
    b=boot(side='L',tint=.85);place(b,rot(1.15,[0,1,0])@rot(1.35,[0,0,1]),c+[.33,.055,.04]);O+=b
    return O
def boater(m='straw2',band='band',R=.150,cr=.090,h=.085,bow=True,seed=1):
    O=[];P=[(.001,h)]+[(cr*t,h) for t in(.3,.55,.78,.94)]+[(cr*.99,h-.005),(cr,h*.6),(cr*1.0,h*.2),(cr*1.015,.002)]+[(cr+(R-cr)*t,.0) for t in np.linspace(.1,1,12)]+[(R*1.01,-.004),(R*.99,-.007)]+[(cr+(R-cr)*t,-.007) for t in(.7,.35,.05)]+[(cr*.96,.01),(cr*.955,h*.9),(cr*.5,h-.005),(.001,h-.005)]
    q=lathe(P,[0,0,0],[0,1,0],[0,0,1],m,96,sx=.93,sz=1.05,bend=lambda a,r,y:.006*np.sin(2*a+1)*max(0,(r-cr)/(R-cr)),name='boater');r=np.hypot(q.V[:,0],q.V[:,2]);q.T*=(1-.13*(np.sin(r*780)>.2)*(r>cr*1.03)-.13*(np.sin(q.V[:,1]*780)>.2)*(r<cr*1.03))[:,None];O.append(q);O.append(lathe([(cr*1.02,.004),(cr*1.03,.02),(cr*1.02,.042),(cr*1.0,.043)],[0,0,0],[0,1,0],[0,0,1],band,96,sx=.93,sz=1.05,name='band'))
    if bow:
        for g in(-1,1):O.append(tube(spline([[cr*.95,.022,0],[cr*1.05,.03,g*.03],[cr*1.06,.012,g*.045],[cr*.98,.02,g*.006]],12),.009,band,7,flat=.35,name='bow'))
    return O
def strawhat():
    b=boater();d=3.12;c=at(978,1012,d);up=unit(np.array([.05,.30,.95]));x=unit(np.cross([0,1,0],up));R=np.stack([x,up,np.cross(x,up)],1);return place(b,R,c)
def heap():
    """left: another bundle, a boater with a black band, a worn brown shoe"""
    c=np.array([-1.60,0,-3.05]);O=[sheet(1.1,.9,64,54,'linen','linen3',c,y=.2,sq=(1.75,1.6),amp=(.09,.07),seed=14,fr=(3.,2.4),bend=3.2,bumps=[((-.02,.02,-.05),.13),((.16,0,.05),.09)])]
    b=boater('straw','dark',bow=False);up=unit(np.array([-.35,.80,.5]));x=unit(np.cross([0,0,1.],up));R=np.stack([x,up,np.cross(x,up)],1);O+=place(b,R,c+[-.12,.165,.03])
    s=boot('rug','L','shoes01',loops=False);O+=place(s,rot(1.45,[0,1,0]),c+[.02,.0,.26]);return O
def rug():
    c=np.array([-1.86,0,-4.42]);return [sheet(1.30,1.0,76,58,'rug','rug',c,y=.10,sq=(1.22,1.18),amp=(.05,.04),seed=6,yaw=.15,bend=6,mass=.5,fr=(3.4,2.6),fold=lambda P,u,v:np.stack([P[...,0]+np.where(u<-.30,(-.30-u)*1.35,0),P[...,1]+np.where(u<-.30,.06+.25*np.sin(np.clip((-.30-u)/.2,0,1)*3.0),0),P[...,2]+.10*np.where(u<-.3,(-.3-u),0)],-1))]
# ---------------------------------------------------------------- boats
def hull(L,B,H,m,inner,n=46,k=17,bow=.35,stern=.2,keel=.06,trans=.45,rim='wood',planks=5,name='hull'):
    """along x, water at y=0. a real hull: outside, inside, gunwale, seats"""
    s=np.linspace(-1,1,n);w=B/2*(1-np.abs(s)**2.6)**.8;w=np.maximum(w,np.where(s<0,trans*B/2,0)+.012);sh=H*(1+.45*np.clip(s,0,1)**2.5*bow*2.2+.25*np.clip(-s,0,1)**2.5*stern*2.2);bt=-keel*(1-np.abs(s)**4)+H*.55*np.clip((np.abs(s)-.72)/.28,0,1)**2;a=np.linspace(-1,1,k);O=[]
    def g(off):
        R=[]
        for i in range(n):
            y=bt[i]+off+(sh[i]-bt[i]-off)*np.abs(a)**1.9;z=np.sign(a)*(w[i]-off)*np.abs(a)**.75;R.append(np.stack([np.full(k,s[i]*L/2*(1-.0)),y,z],1))
        return np.array(R)
    o=grid(g(0),m,False,name=name,flow=np.array([1.,0,0]));v=o.V;t=np.tile(np.abs(a),n);o.T*=(1-.16*(np.abs((t*planks)%1-.5)>.44))[:,None];O.append(o);q=grid(g(.018),inner,False,name=name,flip=True,flow=np.array([1.,0,0]));q.T*=.9;O.append(q);e=g(.009)
    for j in(0,k-1):O.append(tube(e[:,j]+[0,.006,0],.020,rim,7,flat=.7,up=[0,1,0],name='gunwale'))
    for x in np.linspace(-.55,.6,4):
        i=int((x+1)/2*(n-1));O.append(slab([x*L/2,sh[i]*.62,0],[.11,.014,w[i]*.80],rim))
    if trans>.1:
        for q_,m_ in((g(0)[0],m),(g(.018)[0]+[.02,0,0],inner)):v=np.r_[[q_.mean(0)*[1,0,0]+[0,sh[0],0]],q_];f=np.array([[0,i,i+1] for i in range(1,len(q_))]);O.append(Piece(v,np.r_[f,f[:,::-1]],m_,name='transom'))
    for x in np.linspace(-.8,.8,11):i=int((x+1)/2*(n-1));e2=g(.026)[i];O.append(tube(e2,.010,rim,5,cap=False,name='rib'))
    return O
def slab(c,r,m,R=None,bevel=.12,tint=None,flow=(1,0,0),name='slab'):
    """a box with soft edges"""
    c=np.asarray(c,float);r=np.asarray(r,float);b=np.minimum(r*.5,min(r)*bevel*2);V=[];F=[];o=0
    for ax in range(3):
        u,v=(ax+1)%3,(ax+2)%3
        for s in(-1,1):
            q=[]
            for i,j in((-1,-1),(1,-1),(1,1),(-1,1)):p=np.zeros(3);p[ax]=s*r[ax];p[u]=i*(r[u]-b[u]);p[v]=j*(r[v]-b[v]);q.append(p)
            V+=q;F+=[[o,o+1,o+2],[o,o+2,o+3]] if s>0 else [[o,o+2,o+1],[o,o+3,o+2]];o+=4
    h=trimesh.convex.convex_hull(np.array(V));V=np.asarray(h.vertices);F=np.asarray(h.faces);V,F=V[F].reshape(-1,3),np.arange(len(F)*3).reshape(-1,3);V=V if R is None else V@np.asarray(R).T;return Piece(V+c,F,m,tint,np.asarray(flow,float),name)
def sailboat(H=5.4,L=4.6,m='sail',hm='wood',lean=.0,flip=1,jib=True,seed=1):
    O=hull(L,1.35,.42,hm,'wood',bow=.5,stern=.25);mx=.12*L/2;O.append(tube([[mx,.0,0],[mx-.04,H,0]],[.05,.028],'wood',9,name='mast'));by=.72;bl=L*.62;rg=np.random.default_rng(seed);nu,nv=26,34;u=np.linspace(0,1,nu);v=np.linspace(0,1,nv);G=[]
    for a in v:
        y=by+a*(H-by-.15);wd=bl*(1-a)**.82+.06;x=mx-.06-u*wd;z=.30*np.sin(np.pi*u**.8)*(1-a*.7)*flip+.03*np.sin(a*26)*u*flip;G.append(np.stack([x,y+.10*u*(1-a)-.10*np.sin(np.pi*u)*(a<.02),z],1))
    q=grid(np.array(G),m,False,name='sail',flow=np.array([0,-1.,0]));t=np.repeat(v,nu);q.T*=(1-.10*(np.abs((t*9)%1-.5)>.46))[:,None];q.F=np.r_[q.F,q.F[:,::-1]+len(q.V)];q.V=np.r_[q.V,q.V+[0,0,.006]];q.T=np.r_[q.T,q.T];q.D=np.r_[q.D,q.D];O.append(q)
    if jib:
        G=[];bw=L/2*.96
        for a in np.linspace(0,1,24):p0=np.array([bw,.5,0])*(1-a)+np.array([mx,H*.86,0])*a;w_=(bw-mx-.12)*(1-a);e=np.linspace(0,1,14);G.append(np.stack([p0[0]-e*w_,p0[1]+.05*e*(1-a),.20*np.sin(np.pi*e)*(1-a*.6)*flip],1))
        q=grid(np.array(G),m,False,name='sail',flow=np.array([0,-1.,0]));q.F=np.r_[q.F,q.F[:,::-1]+len(q.V)];q.V=np.r_[q.V,q.V+[0,0,.006]];q.T=np.r_[q.T,q.T];q.D=np.r_[q.D,q.D];O.append(q)
    O.append(tube([[mx,by-.05,0],[mx-bl-.1,by+.05,.0]],[.035,.025],'wood',8,name='boom'))
    for a,b in(([mx-.03,H*.95,0],[L/2*.97,.5,0]),([mx-.03,H*.95,0],[-L/2*.97,.45,0]),([mx,H*.8,0],[mx-.2,.45,.6]),([mx,H*.8,0],[mx-.2,.45,-.6])):O.append(tube([a,b],.007,'dark',5,cap=False,name='rope'))
    R=rot(lean,[1,0,0]);return place(O,R)

def flag(top,h=.9,w=1.25,seed=1):
    """the tricolour hanging down the stick"""
    nu,nv=34,26;O=[];u=np.linspace(0,1,nu);G=[]
    for v in np.linspace(0,1,nv):
        x=.05+.20*u*(1-.3*v)+.05*np.sin(u*14+v*3);z=.10*np.sin(u*17+2*v)*(.3+.7*u);y=-v*h-u*w*.72*(.5+.5*v)*.9-.04*np.sin(u*9);G.append(np.stack([x,y,z],1))
    G=np.array(G)+np.asarray(top)
    for i,m in enumerate(('navy','sail','band')):
        a,b=i*11,min(i*11+12,nu);q=grid(G[:,a:b],m,False,name='flag');q.F=np.r_[q.F,q.F[:,::-1]+len(q.V)];q.V=np.r_[q.V,q.V+[0,0,.004]];q.T=np.r_[q.T,q.T];q.D=np.r_[q.D,q.D];O.append(q)
    return O
def oar(a,b,m='wood',blade=.62,w=.075):
    a,b=np.asarray(a,float),np.asarray(b,float);d=unit(b-a);O=[tube([a,b],[.017,.021],m,8,name='oar'),ball(a,[.022]*3,m,7)];x=unit(np.cross(d,[0,1,.1]));n=12;G=[]
    for t in np.linspace(0,1,n):r=w*np.sin(np.pi*min(1,.12+t*.95)**.7)**.5;G.append([b+d*t*blade+x*r,b+d*t*blade+np.cross(x,d)*.008,b+d*t*blade-x*r,b+d*t*blade-np.cross(x,d)*.008])
    O.append(grid(np.array(G),m,True,name='oar'));return O
def boatman(k,seat,rowing=True,name='boatman',stand_=False,hat='straw'):
    """a man who rows (or stands and poles), in shirt sleeves"""
    from body import Body
    b=Body('male',.5,muscle=.6,weight=.5,height=.5);H=lambda n:b.H[b.ix[n]]*k;sz=.84*k
    T=dict(pelvis=(0,seat+.10*k,0,.015),hipL=(.09*k,seat+.10*k,0,.02),hipR=(-.09*k,seat+.10*k,0,.02),knL=(.13*k,seat+.20*k,.40*k,.03),knR=(-.13*k,seat+.20*k,.40*k,.03),anL=(.10*k,seat-.18*k,.60*k,.03),anR=(-.10*k,seat-.18*k,.60*k,.03),shL=(.18*k,seat+.52*k,.16*k,.03),shR=(-.18*k,seat+.52*k,.16*k,.03),elL=(.26*k,seat+.37*k,.36*k,.03),elR=(-.26*k,seat+.37*k,.36*k,.03),wrL=(.14*k,seat+.40*k,.58*k,.02),wrR=(-.14*k,seat+.40*k,.58*k,.02),neck=(0,seat+.60*k,.19*k,.02),head=(0,seat+.70*k,.25*k,.02),chest=(0,-.25,1),face=(0,-.1,1),up=(0,1,.2),fingersL=(-.4,-.3,.8),fingersR=(.4,-.3,.8),palmL=(0,-1,0),palmR=(0,-1,0),k=k)
    b.solve(T,tries=3,say=name).pose('grip','grip');w=Wear(b,.012);t_=Tailor(w);sk=w.skin((w.head+w.neck>.15)|(w.arm['L']+w.arm['R']>.55),fine=0);w.face(sk);t_.drape([t_.pants('rug',1.95,.006,.010),t_.jersey('linen',1.0,.010,.014)],say=name,move=26,settle=12);t_.shoes('shoes02','dark',0);t_.hair('short02',fine=0);strawhat_(w,'straw','band',R=.19);return w
def strawhat_(w,*a,**k):
    import cast_bathers as C;return C.strawhat(w,*a,**k)
def seated_lady(k=.95,par='sail',skirt_='navy',jacket='navy',parasol_=True,hat='straw'):
    from body import Body
    b=Body('female',.5,muscle=.4,weight=.5,height=.5,cup=.55,prop=.7);s=.10*k;T=dict(pelvis=(0,s,0,.015),hipL=(.09*k,s,0,.02),hipR=(-.09*k,s,0,.02),knL=(.10*k,.16*k,.42*k,.03),knR=(-.10*k,.16*k,.42*k,.03),anL=(.08*k,-.24*k,.48*k,.03),anR=(-.08*k,-.24*k,.48*k,.03),neck=(0,.60*k,-.01,.02),head=(0,.70*k,.03,.02),shL=(.17*k,.54*k,0,.03),shR=(-.17*k,.54*k,0,.03),elL=(.22*k,.30*k,.10*k,.03),wrL=(.08*k,.40*k,.26*k,.02),elR=(-.22*k,.28*k,.02,.03),wrR=(-.06*k,.18*k,.24*k,.03),chest=(0,0,1),face=(.1,-.08,1),up=(0,1,0),k=k)
    b.solve(T,tries=3,say='lady').pose('grip','rest');w=Wear(b,.012);t_=Tailor(w);sk=w.skin((w.head+w.neck>.15)|(w.hand['L']+w.hand['R']>.1),fine=0);w.face(sk);sk_=skirt(t_,skirt_,bustle=.06,follow=1.,low=.06,n=120,rows=34);t_.drape([sk_],say='skirt',ground=None,colliders=[(ball([0,-.16*k,-.02],[.30*k,.14*k,.22*k],'x',12).V,ball([0,-.16*k,-.02],[.30*k,.14*k,.22*k],'x',12).F)],move=26,settle=18);j=bodice(t_,jacket);follow_all(t_,[j,basque(t_,jacket,down=.05)] if 0 else [j]);w.collar('linen',.03);updo(t_,locks=40);bonnet(w,hat,flower='band')
    if parasol_:p=b.J('finger3-1.L');parasol(w,p,p+np.array([.03,.62,-.14]),par,R=.44,H=.2)
    return w
def seated_gent(k=1.):
    from body import Body
    from cast_common import suit
    b=Body('male',.55,muscle=.5,weight=.55,height=.5);s=.10*k;T=dict(pelvis=(0,s,0,.015),hipL=(.09*k,s,0,.02),hipR=(-.09*k,s,0,.02),knL=(.14*k,.16*k,.43*k,.03),knR=(-.14*k,.16*k,.43*k,.03),anL=(.12*k,-.26*k,.46*k,.03),anR=(-.12*k,-.26*k,.46*k,.03),neck=(0,.62*k,.0,.02),head=(0,.72*k,.04,.02),shL=(.19*k,.56*k,0,.03),shR=(-.19*k,.56*k,0,.03),elL=(.24*k,.30*k,.10*k,.03),wrL=(.13*k,.20*k,.34*k,.02),elR=(-.24*k,.30*k,.10*k,.03),wrR=(-.13*k,.20*k,.34*k,.02),chest=(0,0,1),face=(-.15,-.05,1),up=(0,1,0),k=k)
    b.solve(T,tries=3,say='gent').pose('rest','rest');w=Wear(b,.012);suit(w,coat='hat2',pants='dark');w.T_=0;Tailor(w).hair('short02',fine=0);tophat(w);return w
def ferry():
    """green ferry with the tricolour: ferryman, lady with a white parasol, gentleman in a top hat, a woman in brown"""
    O=hull(5.2,1.5,.52,'hull','hull2',bow=.25,stern=.15,keel=.10,trans=.5);sy=.36;X=lambda px:(px-1748)*.0172
    def put(w,x,a,z=0.,y=sy):
        R=rot(a,[0,1,0]);P=place(w.out,R,[x,y,z])
        for p in P:k=S(.62,.45,p.V[:,1]);lim=.50-.10*k;p.V[:,2]=np.where(p.V[:,1]<.60,np.clip(p.V[:,2],-lim,lim),p.V[:,2]);p.V[:,1]=np.maximum(p.V[:,1],-.02)
        return P
    bm=boatman(1.,.0);O+=put(bm,.35,np.pi/2);R=rot(np.pi/2,[0,1,0])
    for s in(-1,1):
        h=np.array([.35+.60,sy+.41,s*.10]);rl=np.array([.35+.44,.62,s*.74]);O+=oar(h,rl+(rl-h)*1.15)
    O+=put(seated_lady(),-1.15,.5,.05);O+=put(seated_gent(),-.52,-.3,-.06);O+=put(seated_lady(skirt_='dog',jacket='dog',parasol_=False),-1.85,.9,.0)
    O.append(tube([[-2.35,.5,0],[-2.5,2.7,0]],[.022,.016],'wood',8,name='pole'));O+=flag([-2.5,2.66,0]);return O
def skiff():
    """a narrow rowing boat with one oarsman"""
    O=hull(6.4,.92,.34,'wood','wood',bow=.6,stern=.5,keel=.05,trans=.05);bm=boatman(1.,.0);O+=place(bm.out,rot(-np.pi/2,[0,1,0]),[.2,.22,0])
    for s in(-1,1):h=np.array([.2-.60,.63,s*.10]);rl=np.array([.2-.42,.50,s*.80]);O+=[tube([[rl[0],.34,s*.40],rl],.012,'dark',6),tube([[rl[0]+.2,.34,s*.40],rl],.012,'dark',6)]+oar(h,rl+(rl-h)*1.9)
    return O

# ---------------------------------------------------------------- the town
def wall(c,r,m,R=None,win=(),pane='pane',frame='sail',sill='stone',tint=None,bevel=.03):
    """a house wall as a block with real windows. win: list of (x, y, half width, half height, arch) on the front (+z) in metres from the middle"""
    O=[slab([0,0,0],r,m,None,bevel,tint,(0,1,0),'wall')]
    for x,y,w,h,ar in win:
        z=r[2];O.append(slab([x,y,z-.02],[w,h,.05],pane,name='pane'));O.append(slab([x,y-h-.05,z+.05],[w*1.25,.05,.10],sill));O.append(slab([x-w-.04,y,z+.03],[.05,h+.06,.06],frame));O.append(slab([x+w+.04,y,z+.03],[.05,h+.06,.06],frame));O.append(slab([x,y+h+.05,z+.03],[w+.09,.05,.06],frame));O.append(slab([x,y,z+.035],[.022,h,.03],frame));O.append(slab([x,y+h*.2,z+.035],[w,.022,.03],frame))
        if ar:
            a=np.linspace(0,np.pi,14);P=np.stack([x+np.cos(a)*w*1.12,y+h+np.sin(a)*w*1.1,np.full(14,z+.03)],1);O.append(tube(P,.07,frame,6,name='arch'));V=np.r_[[[x,y+h,z+.045]],np.stack([x+np.cos(a)*w,y+h+np.sin(a)*w,np.full(14,z+.045)],1)];O.append(Piece(V,np.array([[0,i,i+1] for i in range(1,14)]),pane,name='pane'))
    return place(O,R,c)
def gable(c,L,W,h,m,R=None,over=.35,rows=11,tint=None):
    """a roof with rows of tiles and a ridge"""
    O=[]
    for s in(-1,1):
        G=[];n=rows*3+1;nx=max(8,int(L*2));x=np.linspace(-L-over,L+over,nx)
        for i in range(n):
            t=i/(n-1);y=h*(1-t)+.045*((t*rows)%1)*(1 if i<n-1 else 0);z=s*(W+over)*t;G.append(np.stack([x,np.full(nx,y),np.full(nx,z)],1))
        q=grid(np.array(G),m,False,flip=s>0,name='roof',tint=tint,flow=np.array([0,-.6,s*.8]));q.T*=(1-.12*((np.repeat(np.arange(n),nx)%3)==0))[:,None];O.append(q);q2=grid(np.array(G)-[0,.12,0],m,False,flip=s<0,name='roof',tint=(.7,.7,.75));O.append(q2)
    O.append(tube([[-L-over,h+.05,0],[L+over,h+.05,0]],.11,m,7,name='ridge'));return place(O,R,c)
def house(c,L,W,h,rh,m,roof,yaw=0,win=(),chim=1,ends=True,tint=None):
    R=rot(yaw,[0,1,0]);c=np.asarray(c,float);O=wall(c+[0,h/2,0],[L,h/2,W],m,R,win,tint=tint)+gable(c+[0,h,0],L,W,rh,roof,R)
    for s in(-1,1):V=np.array([[s*L,0,-W],[s*L,0,W],[s*L,rh*.97,0]]);O+=place([Piece(V,[[0,1,2],[0,2,1]],m,tint,name='gable')],R,c+[0,h,0])
    for i in range(chim):x=(-.55+1.1*i)*L;O+=place([slab([x,h+rh*.95,W*.12],[.28,.75,.28],'brick'),slab([x,h+rh*.95+.78,W*.12],[.34,.07,.34],'stone'),tube([[x-.1,h+rh*.95+.8,W*.12],[x-.1,h+rh*.95+1.15,W*.12]],.07,'roof',7)],R,c)
    return O
def chimney(x,z,h,r,y=1.):
    k=np.linspace(0,1,20);P=[(.001,h)]+[(r*.62,h)]+[(r*.80,h-.05),(r*.82,h-h*.03),(r*.68,h-h*.045)]+[(r*(.66+.44*t),h*(1-t*.95)-h*.045) for t in k]+[(r*1.45,h*.02),(r*1.45,0)];q=lathe(P,[x,y,z],[0,1,0],[0,0,1],'chimney',18,name='chimney');q.T*=(1-.10*(np.sin(q.V[:,1]*5)>.5))[:,None];return [q]
def bridge():
    """the railway bridge: stone piers with caps, iron beams, a railing"""
    O=[];Z0=-140.;Y=5.0
    O.append(slab([-5,Y-.25,Z0],[41,.42,1.9],'stone',flow=(1,0,0),bevel=.02,name='deck'));O.append(slab([-5,Y+.22,Z0+1.95],[41,.10,.18],'sail',flow=(1,0,0),name='edge'));O.append(slab([-5,Y-.95,Z0+1.2],[41,.32,.10],'pane',flow=(1,0,0)));O.append(slab([-5,Y-.95,Z0-1.2],[41,.32,.10],'pane',flow=(1,0,0)))
    for x in np.arange(-45,36,1.6):O.append(slab([x,Y+.72,Z0+1.9],[.05,.45,.05],'stone'))
    O.append(slab([-5,Y+1.18,Z0+1.9],[41,.05,.08],'stone',flow=(1,0,0)))
    for x in np.arange(-42,34,6.4):
        O.append(slab([x,1.7,Z0],[.72,2.5,1.35],'stone',flow=(0,1,0)));O.append(slab([x,4.05,Z0],[.95,.18,1.6],'sail'));O.append(slab([x,.25,Z0],[.98,.55,1.75],'stone',tint=(.86,.9,.92)))
        c=lathe([(.001,1.9),(.70,1.8),(.72,.0),(.74,-.9)],[x,1.0,Z0+1.35],[0,1,0],[0,0,1],'stone',14,name='pier');O.append(c)
        for y in(.9,1.7,2.5,3.3):O.append(slab([x,y,Z0+.01],[.735,.016,1.36],'pane'))
    return O
def works():
    """the factories of Clichy"""
    O=[];W=lambda n,y,w=.45,h=.75,sp=2.2,ar=1:[((i-(n-1)/2)*sp,y,w,h,ar) for i in range(n)]
    O+=house([-6,1.,-190],22,4,8.,3.2,'brick2','roof',0,W(17,-.8,.5,1.1,2.5)+W(17,-2.9,.4,.45,2.5,0),0);O+=house([-27,1.,-187],8,5,5.5,2.6,'wall','roof',0,W(6,.2,.5,.8,2.4),1);O+=house([20,1.,-188],14,3.4,7.,2.6,'brick2','roof',0,W(11,.3,.5,1.,2.4),0)
    O+=house([39,1.,-172],6.6,4.4,8.4,3.0,'wall','roof',0,W(5,1.2,.5,.9,2.4)+W(5,-1.8,.5,.9,2.4),2);O+=house([34,1.,-166],4.6,3,5.,1.8,'wall','roof',0,W(4,.2,.45,.75,2.1),1);O+=house([54,1.,-165],5.4,4,6.6,2.6,'brick','roof',0,W(4,.6,.5,.9,2.4),1);O+=house([51,1.,-160],7,2.2,2.2,1.1,'wall','roof',0,W(5,.1,.4,.5,2.4,0),0);O+=house([-44,1.,-186],7,4,6.4,2.8,'wall','roof',.1,W(5,.5,.5,.9,2.4),1)
    for x,z,h,r in((-33,-196,17,.5),(-23,-200,21,.55),(-18,-205,12,.45),(-10,-196,15,.5),(-5,-200,11,.45),(7,-197,20,.55),(13,-203,12,.45),(18.5,-200,13,.45),(31,-196,20,.6),(-46,-200,14,.5)):O+=chimney(x,z,h,r*1.25)
    return O
def villa():
    """left behind the trees: garden wall, gate pillar and white houses"""
    O=[];g=.55
    O.append(slab([-17.5,g+.62,-31],[9,.62,.16],'whitewall',flow=(1,0,0),bevel=.05,name='wall'));O.append(slab([-17.5,g+1.28,-31],[9.05,.06,.24],'stone',flow=(1,0,0)))
    for x in np.arange(-26,-9,2.8):O.append(slab([x,g+.66,-31],[.20,.70,.22],'whitewall'));O.append(slab([x,g+1.40,-31],[.26,.06,.28],'stone'))
    O+=[slab([-11.4,g+1.5,-32.5],[.55,1.5,.6],'whitewall',flow=(0,1,0)),slab([-11.4,g+3.08,-32.5],[.68,.10,.74],'roof'),slab([-11.4,g+3.24,-32.5],[.5,.10,.55],'roof'),ball([-11.4,g+3.5,-32.5],.2,'whitewall',10)]
    O+=house([-16.5,g,-41],2.8,1.9,3.6,1.5,'whitewall','roof',0,[(-1.5,.3,.34,.55,0),(0,.3,.34,.55,0),(1.5,.3,.34,.55,0)],2);O+=house([-26,g,-34],2.4,2,4.2,1.7,'whitewall','roof',.15,[(-1.1,.9,.32,.55,0),(1.1,.9,.32,.55,0),(-1.1,-.9,.32,.55,0),(1.1,-.9,.34,.8,0)],1);return O
def all_():
    import os
    O={};f='/home/claude/ppl/things.pkl';D=pickle.load(open(f,'rb')) if os.path.exists(f) else {};want=os.environ.get('REDO','').split(',')
    for n,pts,gr in(('dog',42000,1),('clothes',26000,1),('strawhat',4000,0),('heap',14000,1),('rug',7000,1),('ferry',60000,0),('skiff',22000,0),('sail1',7000,0),('sail2',7000,0),('bridge',16000,0),('works',60000,0),('villa',16000,0)):
        if n not in D or n in want:print('make',n);D[n]=sailboat(5.2,4.6,hm='wood',seed=1) if n=='sail1' else sailboat(5.6,4.4,hm='hull',flip=-1,jib=False,seed=3) if n=='sail2' else globals()[n]();pickle.dump(D,open(f,'wb'))
        P=D[n];V=np.vstack([p.V for p in P]);lo=V.min(0);O[n]=dict(pieces=P,n=pts,foot=[0,0,0] if n in('ferry','skiff','sail1','sail2','bridge','works','villa') else None,ground=((V[:,0].mean(),np.percentile(V[:,1],1),V[:,2].mean()),(0,1,0)) if gr else None)
        if O[n]['foot'] is None:O[n].pop('foot')
    # more people on the meadow, from the same afternoon a little further along the river (cast_jatte.py)
    MP=dict(maroon='rug',lilac='vest',black='hat2',violetd='navy',blued='coat',white='white',whiteblue='vest',orange='band',pink='sash',blueumb='blue',greyv='vest',hatbrown='rug',blondd='blond',straw='straw',wood='wood',violet='navy',redshirt='red',bag='boot')
    for n in('girl_umb','greylady','boysit','runner','tophat2','sitter','rower'):
        P=pickle.load(open(f'/home/claude/ppl/j_{n}.pkl','rb'))
        low=np.percentile(np.vstack([p.V for p in P if p.name in('trousers','coat','skirt','shoes')])[:,1],.6)
        for p in P:
            p.m=MP.get(p.m,p.m)
            if n in('boysit','tophat2','rower'):p.V[:,1]-=low+.008
        O['j_'+n]=dict(pieces=P,n=17000,foot=[0,0,0],small=3600,ground=((0,0,0),(0,1,0)))
    for n in('gent','lady'):P=pickle.load(open(f'/home/claude/ppl/c_{n}.pkl','rb'));O[n]=dict(pieces=P,n=26000,foot=[0,0,0],ground=((0,0,0),(0,1,0)))
    return O
