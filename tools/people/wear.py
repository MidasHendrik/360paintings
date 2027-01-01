"""Clothes, hair, hats and things for the bodies of body.py. Everything is built: volumes pulled over the body like cloth under tension, cut, given edges and folds.
A piece is (V, F, material, tint per point, direction of the strokes per point)."""
import numpy as np,vol,trimesh
from vol import smin,relax,normals
unit=lambda v:np.asarray(v,float)/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-12)
S=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
def noise(P,f=1.,seed=0,oct=2):
    """soft value noise in space"""
    P=np.asarray(P,float)*f+seed*17.13;r=0;a=1.;n=0
    for o in range(oct):
        i=np.floor(P).astype(np.int64);u=P-i;u=u*u*(3-2*u);v=0
        for c in range(8):
            d=np.array([c&1,c>>1&1,c>>2&1]);q=i+d;h=(q[:,0]*374761393+q[:,1]*668265263+q[:,2]*2147483647+seed*1274126177)&0x7fffffff;h=(h^(h>>13))*1103515245&0x7fffffff;h=((h^(h>>16))&0xffff)/32767.5-1;v=v+h*np.prod(np.where(d,u,1-u),1)
        r=r+a*v;n+=a;a*=.5;P=P*2.03+5.1
    return r/n
class Piece:
    def __init__(s,V,F,m,tint=None,flow=None,name=''):
        s.V=np.asarray(V,float);s.F=np.asarray(F,int).reshape(-1,3);s.m=m;s.T=np.ones((len(s.V),3)) if tint is None else np.broadcast_to(np.asarray(tint,float),(len(s.V),3)).copy();s.D=np.tile([0.,-1,0],(len(s.V),1)) if flow is None else np.broadcast_to(np.asarray(flow,float),(len(s.V),3)).copy();s.name=name
    def N(s):return normals(s.V,s.F)
    def dent(s,d):s.V=s.V+s.N()*np.asarray(d)[:,None];return s
def grid(G,m,closed=True,flow=None,tint=None,flip=False,name=''):
    """G: rows x columns x 3; the strokes follow the columns down unless told otherwise"""
    a,b=G.shape[:2];F=[];c=b if closed else b-1;i,j=np.meshgrid(np.arange(a-1),np.arange(c),indexing='ij');i=i.ravel();j=j.ravel();k=(j+1)%b;q=np.stack([i*b+j,i*b+k,(i+1)*b+k,(i+1)*b+j],1);F=np.r_[q[:,[0,1,2]],q[:,[0,2,3]]]
    if flip:F=F[:,::-1]
    if flow is None:f=np.gradient(G,axis=0)
    elif isinstance(flow,str):f=np.gradient(G,axis=1)
    else:f=np.broadcast_to(flow,G.shape)
    return Piece(G.reshape(-1,3),F,m,tint,unit(f).reshape(-1,3),name)
def tube(P,r,m,n=10,tint=None,cap=True,flat=1.,up=None,name=''):
    """P: points, r: one thickness or one per point"""
    P=np.asarray(P,float);r=np.broadcast_to(np.asarray(r,float),(len(P),));T=unit(np.gradient(P,axis=0));u=np.cross(T[0],[0,1,.31] if up is None else up);u=u if np.linalg.norm(u)>1e-3 else np.array([1.,0,0]);R=[];a=np.linspace(0,2*np.pi,n,endpoint=False)
    for p,t,q in zip(P,T,r):u=unit(u-t*(u@t));w=np.cross(t,u);R.append(p+q*(np.outer(np.cos(a),u)+flat*np.outer(np.sin(a),w)))
    G=np.array(R)
    if cap:G=np.concatenate([np.tile(P[0]-T[0]*r[0]*.35,(1,n,1)),G[:1]*.5+P[0]*.5-T[0]*r[0]*.25,G,G[-1:]*.5+P[-1]*.5+T[-1]*r[-1]*.25,np.tile(P[-1]+T[-1]*r[-1]*.35,(1,n,1))])
    return grid(G,m,True,tint=tint,name=name)
def spline(P,n):
    from scipy.interpolate import CubicSpline
    P=np.asarray(P,float);P=P[np.r_[True,np.linalg.norm(np.diff(P,axis=0),axis=1)>1e-7]];L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];return CubicSpline(L/L[-1],P)(np.linspace(0,1,n))
def lathe(prof,c,up,fwd,m,n=64,sx=1.,sz=1.,bend=None,tint=None,name=''):
    """prof: (radius, height) from the top down; bend(angle, radius, height) -> change of height. angle 0 is the front"""
    up=unit(up);z=unit(np.asarray(fwd,float)-up*np.dot(fwd,up));x=np.cross(up,z);a=np.linspace(0,2*np.pi,n,endpoint=False);R=[]
    for r,h in prof:
        y=h+(bend(a,r,h) if bend else 0)*np.ones(n);R.append(np.asarray(c)+np.outer(np.cos(a)*r*sz,z)+np.outer(np.sin(a)*r*sx,x)+np.outer(y,up))
    p=grid(np.array(R),m,True,tint=tint,name=name);k=len(prof)//2*n;q=p.V[:k]-np.asarray(c);N=p.N()[:k]
    if (q*N).sum()<0:p.F=p.F[:,::-1].copy()
    return p
def ball(c,r,m,n=14,tint=None,ax=None,name=''):
    t=np.linspace(0,np.pi,n);a=np.linspace(0,2*np.pi,n*2,endpoint=False);r=np.broadcast_to(np.asarray(r,float),(3,));G=np.stack([np.outer(np.sin(t),np.cos(a)),np.outer(np.cos(t),np.ones(len(a))),np.outer(np.sin(t),np.sin(a))],-1)*r;G=G if ax is None else G@np.asarray(ax);return grid(G+np.asarray(c),m,True,tint=tint,name=name)
# ------------------------------------------------------------------ the body seen as limbs
class Wear:
    def __init__(s,b,h=.009,pad=.12,seed=1):
        s.b=b;s.h=h;s.seed=seed;s.out=[];Y=b.Y;s.Fb=b.part();w=b.w
        s.arm={c:w('upperarm01.'+c,'upperarm02.'+c,'lowerarm01.'+c,'lowerarm02.'+c,'wrist.'+c,*[f'metacarpal{i}.{c}' for i in(1,2,3,4)],*[f'finger{i}-{j}.{c}' for i in range(1,6) for j in(1,2,3)]) for c in 'LR'}
        s.hand={c:w('wrist.'+c,*[f'metacarpal{i}.{c}' for i in(1,2,3,4)],*[f'finger{i}-{j}.{c}' for i in range(1,6) for j in(1,2,3)]) for c in 'LR'}
        s.leg={c:w('upperleg01.'+c,'upperleg02.'+c,'lowerleg01.'+c,'lowerleg02.'+c,'foot.'+c,*[f'toe{i}-{j}.{c}' for i in range(1,6) for j in(1,2,3)]) for c in 'LR'};s.foot={c:w('foot.'+c,*[f'toe{i}-{j}.{c}' for i in range(1,6) for j in(1,2,3)]) for c in 'LR'}
        s.head=w('head','jaw','neck03','special','oris','levator','oculi','orbic','tempor','risor','tongue','eye');s.neck=w('neck01','neck02')
        I=b.skin_;s.lo=Y[I].min(0)-pad;s.hi=Y[I].max(0)+pad;s.g=vol.Grid(s.lo,s.hi,h);s.Q=s.g.pts();s._c={}
        J=b.J;s.TP=np.array([J('upperleg01.L')*.5+J('upperleg01.R')*.5,J('spine05'),J('spine03'),J('spine01'),J('neck01'),J('neck03')]);s.size=b.z[12]*b.h/1.7
    def sub(s,mask):return vol.compact(s.b.Y,s.Fb[mask[s.Fb].all(1)])
    def sd(s,key):
        if key not in s._c:
            al=np.maximum(s.arm['L'],s.arm['R'])
            m={'torso':(al<.62)&(s.head<.5),'body':np.ones(len(al),bool),'legL':s.leg['L']>.12,'legR':s.leg['R']>.12,'armL':s.arm['L']>.3,'armR':s.arm['R']>.3,'head':s.head+s.neck>.3,'hips':(al<.3)&(s.head<.3)}[key];s._c[key]=s.g.sdf(*s.sub(m))
        return s._c[key]
    def along(s,c,P,limb='arm'):
        """place along arm or leg: 0 start, 1 elbow or knee, 2 wrist or ankle; distance from the bone; angle round it (0 = inside of the bend)"""
        n={'arm':('upperarm01.','lowerarm01.','wrist.'),'leg':('upperleg01.','lowerleg01.','foot.')}[limb];a,b,d=[s.b.J(x+c) for x in n];u,v=b-a,d-b;t1=((P-a)@u)/(u@u);t2=((P-b)@v)/(v@v);q1=a+np.clip(t1,-9,1)[:,None]*u;q2=b+np.clip(t2,0,9)[:,None]*v;d1=np.linalg.norm(P-q1,axis=1);d2=np.linalg.norm(P-q2,axis=1);f=d1<d2
        inn=unit(a+d-2*b) if np.linalg.norm(a+d-2*b)>.03 else unit(np.cross(u,[0,1,.2]));r=P-np.where(f[:,None],q1,q2);ax=np.where(f[:,None],unit(u),unit(v));e=inn-ax*(ax@inn)[:,None];e=unit(e);o=np.cross(ax,e);return np.where(f,np.minimum(t1,1),1+np.maximum(t2,0)),np.minimum(d1,d2),np.arctan2((r*o).sum(1),(r*e).sum(1)),ax,(np.linalg.norm(u),np.linalg.norm(v))
    def trunk(s,P):
        """height in the trunk along the spine: 0 hips, 1 pit of the neck"""
        T=s.TP[:5];L=np.linalg.norm(np.diff(T,axis=0),axis=1);c=np.r_[0,np.cumsum(L)]/L.sum();best=np.full(len(P),9e9);t=np.zeros(len(P));A=np.zeros((len(P),3))
        for i in range(4):
            u=T[i+1]-T[i];k=((P-T[i])@u)/(u@u);kc=np.clip(k,-9 if i==0 else 0,9 if i==3 else 1);d=np.linalg.norm(P-T[i]-kc[:,None]*u,axis=1);m=d<best;best=np.where(m,d,best);t=np.where(m,c[i]+kc*(c[i+1]-c[i]),t);A[m]=unit(u)
        return t,A
    # -------------------------------------------------------------- skin
    def skin(s,keep,m='skin',fine=0,name='skin'):
        V,F=s.sub(keep);
        if fine:V,F=trimesh.remesh.subdivide_loop(V,F,iterations=fine)
        p=Piece(V,F,m,name=name);p.D=s.flow(V);s.out.append(p);return p
    def flow(s,V):
        """strokes along the limbs, down the trunk"""
        from scipy.spatial import cKDTree
        b=s.b;ix=b.ix;k=cKDTree(b.Y[b.skin_]).query(V)[1];W=b.rig.W[b.skin_][k];d=np.einsum('bij,bj->bi',b.G,b.Tl-b.H);return unit(W@unit(d)+1e-6)
    def face(s,skin,lips=(1.0,.70,.66),brow=(.45,.40,.42),eyes=(.40,.42,.5),cheek=(1.05,.90,.88),eyecol=(.35,.34,.38),sleep=False,m='skin'):
        """tints on the skin of the head, eyeballs and lashes"""
        b=s.b;ix=b.ix;hd=ix['head'];R=b.G[hd];k=b.z[12];V=skin.V;X=b.X;E={};loc=lambda P:(P-b.t[hd])@R/k
        L=loc(V);T=skin.T;par=[v for v,g in zip(b.F,b.Gr) if g=='helper-l-eye'];cl=X[np.unique(np.concatenate(par))].mean(0);cr=cl*[-1,1,1];mo=X[np.unique(np.concatenate([v for v,g in zip(b.F,b.Gr) if g=='helper-upper-teeth']))];mc=np.array([0,mo[:,1].min()+.001,mo[:,2].max()]);d=cl[0]
        def spot(c,r,col,a=1.,p=2):w=np.exp(-(((L-c)/r)**2).sum(1)**(p/2))*a;T[:]=T*(1-w[:,None]*(1-np.asarray(col)))
        for c in(cl,cr):
            g=np.sign(c[0]);spot(c+[g*.010,.004,.012],[.019,.011,.02],[.80,.74,.80],.55);spot(c+[g*.0,-.012,.014],[.016,.007,.02],[.88,.82,.88],.4)
            x=(L[:,0]-c[0])*g;yb=c[1]+.0205+.006*np.clip((x+.01)/.022,-1,1)-.010*np.clip((x-.012)/.02,0,1)**2;w=np.exp(-((L[:,1]-yb)/.0036)**2)*S(-.019,-.012,x)*S(.030,.018,x)*(L[:,2]>c[2]-.03);T[:]=T*(1-w[:,None]*(1-np.asarray(brow)))
            spot(np.array([g*(d+.012),c[1]-.034,c[2]+.006]),[.020,.018,.03],cheek,.9)
        spot(mc+[0,.003,.006],[.023,.0052,.03],lips,.95,3);spot(mc+[0,-.0045,.006],[.018,.0052,.03],lips,.9,3);spot(mc+[0,-.0005,.006],[.024,.0016,.03],[.45,.32,.36],.9,3);spot(mc+[0,.022,.02],[.012,.005,.02],[.9,.72,.72],.5)
        for g in(-1,1):spot(mc+[g*.0075,.0165,.012],[.004,.003,.012],[.40,.28,.30],.9)
        for c,gn in((cl,'l'),(cr,'r')):
            F=b.part(f'helper-{gn}-eye');v,f=vol.compact(b.Y,F)
            if not sleep:
                v,f=trimesh.remesh.subdivide_loop(v,f,iterations=1);l=loc(v);q=l-l.mean(0);q/=np.linalg.norm(q,axis=1,keepdims=True);a=np.degrees(np.arccos(np.clip(q[:,2],-1,1)));t=np.where((a<14)[:,None],[.10,.09,.12],np.where((a<30)[:,None],eyecol,[.95,.97,1.05]));s.out.append(Piece(v,f,'eye',t,name='eye'))
            for j in(1,2):
                F=b.part(f'helper-{gn}-eyelashes-{j}');v,f=vol.compact(b.Y,F);s.out.append(Piece(np.r_[v],np.r_[f,f[:,::-1]],'dark',eyes,name='lash'))
        return skin
    # -------------------------------------------------------------- clothes as volumes
    def surf(s,f,m,it=6,name='',flow=None,tint=None,rel=1):
        if f.min()>=0 or f.max()<=0:print('empty',name,round(float(f.min()),3));f=np.minimum(f,np.linalg.norm(s.Q-s.Q[np.argmin(f)],axis=1).reshape(s.g.n)-.012)
        V,F=s.g.surf(f);V=relax(V,F,it)
        V,F=biggest(V,F);p=Piece(V,F,m,tint,name=name);p.D=s.flow(V) if flow is None else np.broadcast_to(flow,V.shape).copy();return p
    def top(s,m,sleeve=1.93,low=-.12,ease=.010,arm=(.012,.014,.012),R=.05,neck=None,folds=1.,name='top',bust=0,waist=0,cut=None,add=None,one=None,puff=0):
        """jacket, bodice, shirt or vest. sleeve: where it ends (0 shoulder .. 1 elbow .. 2 wrist; None = no sleeve); low: lower edge in the trunk; neck: (radius, drop in front)"""
        g=s.g;Q=s.Q;t,_=s.trunk(Q);D=s.sd('torso');f=g.close(D,R,0,1.3)*.0+np.minimum(g.close(D,R,0,1.3),D)-(ease+waist*np.exp(-((t-.42)/.18)**2)).reshape(g.n)
        f=np.maximum(f,((low-t)*.50*s.size).reshape(g.n))
        al=[]
        for c in 'LR':
            e=sleeve if not isinstance(sleeve,dict) else sleeve[c]
            if e is None:continue
            A=s.sd('arm'+c);u,_,_,_,_=s.along(c,Q);th=np.interp(u,[-.2,0,.3,.9,1.1,1.6,2.],[arm[0],arm[0]+puff,arm[0]+puff*.6,arm[1],arm[1],arm[2],arm[2]]);a=np.minimum(A,g.close(A,.02,0,1.2))-th.reshape(g.n);a=np.maximum(a,((u-e)*.27*s.size).reshape(g.n));al.append(a)
        if sleeve is None or (isinstance(sleeve,dict) and None in sleeve.values()):
            # sleeveless: open round the shoulder
            for c in 'LR':
                if sleeve is None or sleeve[c] is None:
                    u,rr,_,_,_=s.along(c,Q);f=np.maximum(f,np.minimum((u-.03)*.29*s.size,.115*s.size-rr).reshape(g.n))
        for a in al:f=smin(f,a,.022)
        nk=neck or (.062,.02);c=s.b.J('neck01')*.5+s.b.J('neck02')*.5;ax=unit(s.b.J('neck03')-s.b.J('neck01'));q=Q-c;hh=q@ax;r=np.linalg.norm(q-np.outer(hh,ax),axis=1);fd=s.b.G[s.b.ix['spine01']][:,2];fd=unit(fd-ax*(fd@ax));cb=((q-np.outer(hh,ax))@fd)/(r+1e-6);drop=np.interp(cb,[-1,0,1],[-.008,.004,nk[1]]);rr=nk[0]*s.size*np.interp(hh,[-.06,0,.04],[.9,1.,1.35]);f=np.maximum(f,-np.maximum(r-rr,-(hh+drop)).reshape(g.n));s.nk=(c,ax,fd)
        if add is not None:f=add(f,Q,t)
        p=s.surf(f,m,name=name);s.fold(p,folds,arms=sleeve is not None);p.field=f;s.out.append(p);return p
    def legs(s,m,end=1.97,high=.16,ease=.010,leg=(.014,.018,.020),R=.03,folds=1.,name='trousers',k=.03):
        """trousers, shorts. end: one number or per side"""
        g=s.g;Q=s.Q;t,_=s.trunk(Q);f=np.minimum(s.sd('hips'),g.close(s.sd('hips'),R,0,1.3))-ease
        # only the hips: down to the legs
        L=[]
        for c in 'LR':
            e=end[c] if isinstance(end,dict) else end;A=s.sd('leg'+c);u,rr,_,_,_=s.along(c,Q,'leg');th=np.interp(u,[0,.4,1,1.5,2],[leg[0],leg[0],leg[1],leg[1],leg[2]]);a=np.minimum(A,g.close(A,.02,0,1.2))-th.reshape(g.n);a=np.maximum(a,((u-e)*.42*s.size).reshape(g.n));L.append(a)
            f=np.maximum(f,np.minimum((u-min(.62,e*.8))*.42*s.size,.17*s.size-rr).reshape(g.n)) if e>.3 else f
        f=np.maximum(f,((t-high)*.5*s.size).reshape(g.n));f=smin(smin(f,L[0],k),L[1],k);p=s.surf(f,m,name=name);s.fold(p,folds,arms=False,legs=True);p.field=f;s.out.append(p);return p
    def fold(s,p,A=1.,arms=True,legs=False):
        """creases where cloth is pressed together: inside elbows and knees, armpit, waist, crotch; long soft ones in between"""
        if not A:return p
        V=p.V;d=np.zeros(len(V));rg=np.random.default_rng(s.seed+len(s.out));nz=noise(V,7,s.seed);P=[]
        for lb,cs in((('arm','LR'),) if arms else ())+((('leg','LR'),) if legs else ()):
            for c in cs:
                u,r,ph,ax,(l1,l2)=s.along(c,V,lb);near=(r<(.10 if lb=='arm' else .15)*s.size);bend=np.arccos(np.clip(unit(s.b.J({'arm':'lowerarm01.','leg':'lowerleg01.'}[lb]+c)-s.b.J({'arm':'upperarm01.','leg':'upperleg01.'}[lb]+c))@unit(s.b.J({'arm':'wrist.','leg':'foot.'}[lb]+c)-s.b.J({'arm':'lowerarm01.','leg':'lowerleg01.'}[lb]+c)),-1,1))
                x=np.where(u<1,(u-1)*l1,(u-1)*l2);w=np.clip(bend/1.4,.12,1);ins=.5+.5*np.cos(ph)
                # fan from the inside of the bend
                lam=.030*s.size*(1.25 if lb=='leg' else 1);y=x*(1-.55*(1-ins))+.006*nz+.010*np.sin(ph*2+rg.uniform(0,6));d+=near*w*.0052*s.size*np.exp(-(x/(.075*s.size))**2)*(.25+.75*ins)*np.cos(2*np.pi*y/lam)
                # slanting pulls along the limb
                d+=near*.0026*s.size*np.sin(ph*2+u*5.5+3*nz+rg.uniform(0,6))*S(0,.3,u)*(1-np.exp(-(x/(.05*s.size))**2))
                # pressed together above wrist and foot
                d+=near*.0028*s.size*S(1.62,1.86,u)*np.cos(2*np.pi*(x+.004*nz+.006*np.sin(ph+1))/(.026*s.size))*(.6+.4*np.sin(ph*1+rg.uniform(0,6)))
        t,_=s.trunk(V);out=1
        d+=.0030*s.size*np.exp(-((t-.36)/.13)**2)*np.cos(2*np.pi*(t*.5*s.size+.008*nz)/(.040*s.size))*(.5+.5*noise(V,4,s.seed+3))+.0032*s.size*noise(V*[1,.45,1],9,s.seed+5)*.8
        p.dent(A*d);return p
    def rim(s,p,plane,m=None,r=.004,tint=None,name='edge',sel=None):
        """a border along a cut: points of the piece close to a plane (point, normal), as a cord"""
        q,n=plane;n=unit(n);V=p.V;c=np.abs((V-q)@n)<s.h*.9
        if sel is not None:c&=sel(V)
        P=V[c]
        if len(P)<12:return None
        o=P.mean(0);x=unit(np.cross(n,[.3,1,.2]));y=np.cross(n,x);a=np.arctan2((P-o)@y,(P-o)@x);N=72;G=[]
        for i in range(N):
            w=np.exp(-(((a-(-np.pi+2*np.pi*i/N)+np.pi)%(2*np.pi)-np.pi)/.10)**2);G.append((P*w[:,None]).sum(0)/w.sum())
        G=np.array(G);o2=G.mean(0);G=o2+(G-o2)*1.01;K=np.r_[G,G[:1]];pc=tube(K,r,m or p.m,8,tint,cap=False,name=name);s.out.append(pc);return pc
    def cuff(s,c,at,w,m,ease=.016,limb='arm',name='cuff',tint=None,roll=.0):
        """a band round arm or leg from place at, w long (in parts of the lower limb)"""
        g=s.g;u,_,_,_,_=s.along(c,s.Q,limb);A=s.sd(limb+c);l=(.25 if limb=='arm' else .40)*s.size;f=np.maximum(np.minimum(A,g.close(A,.015,0,1.))-(ease+roll*0),(np.abs(u.reshape(g.n)-at-w/2)-w/2)*l)
        p=s.surf(f,m,4,name=name,tint=tint);s.out.append(p);return p
    def collar(s,m,h=.035,r=.060,thick=.004,lean=.1,open_=.0,name='collar',tint=None,drop=.0):
        """a standing collar round the neck"""
        b=s.b;a0,a1=b.J('neck01'),b.J('neck03');ax=unit(a1-a0);fd=b.G[b.ix['neck01']][:,2];fd=unit(fd-ax*(fd@ax));x=np.cross(ax,fd);n=56;a=np.linspace(0,2*np.pi,n,endpoint=False);V,F=s.sub(s.neck+s.head>.4);import trimesh as tm;M=tm.Trimesh(*vol.compact(b.Y,s.Fb),process=False);R=[]
        c0=a0+(a1-a0)*.18
        for k,y in((0,-.012),(0,h*.5),(0,h),(1,h),(1,h*.5),(1,-.012)):
            c=c0+ax*(y*s.size-drop*.5);dirs=np.outer(np.cos(a),fd)+np.outer(np.sin(a),x);loc,ri,_=M.ray.intersects_location(np.tile(c,(n,1)),dirs,multiple_hits=False);rr=np.full(n,r*s.size*.9);rr[ri]=np.linalg.norm(loc-c,axis=1);rr=np.minimum(rr,r*s.size*1.25);rr=np.array([np.mean([rr[(i+j)%n] for j in range(-3,4)]) for i in range(n)]);R.append(c+dirs*(rr+.004+(0 if k else thick)+lean*.02*(y/h if h else 0))[:,None]-ax*(np.maximum(np.cos(a),0)**2*drop)[:,None])
        p=grid(np.array(R),m,True,tint=tint,name=name,flow='round');s.out.append(p);return p
    def button(s,p,pts,r=.006,m=None,tint=(.5,.5,.55)):
        """knobs on the front of a piece. pts: heights in the trunk"""
        b=s.b;fd=b.G[b.ix['spine02']][:,2];import trimesh as tm;M=tm.Trimesh(p.V,p.F,process=False)
        for t in pts:
            L=np.linalg.norm(np.diff(s.TP[:5],axis=0),axis=1);c=np.r_[0,np.cumsum(L)]/L.sum();o=np.array([np.interp(t,c,s.TP[:5,i]) for i in range(3)]);loc,_,_=M.ray.intersects_location([o],[fd]);
            if len(loc):q=loc[np.argmax(loc@fd)];s.out.append(ball(q,r*s.size*np.array([1,1,1]),m or p.m,7,tint,name='button'))
    # -------------------------------------------------------------- hair
    def hair(s,m='hair',T=.018,front=.62,side=.25,back=-.9,strand=46,amp=.0035,parts=(),shape=None,tint=None,h=None,mess=0,name='hair',ear=.5,crown=(0,.9,-.35)):
        """hair as a volume on the skull. front, side, back: how low it comes (in head units, 1 = crown, 0 = eyes, -1 = chin); parts: extra lumps [(centre, radii)] in head units"""
        b=s.b;hd=b.ix['head'];R=b.G[hd];k=b.z[12];X=b.X;eye=X[np.unique(np.concatenate([v for v,g in zip(b.F,b.Gr) if g=='helper-l-eye']))].mean(0);top=X[b.skin_][:,1].max();chin=eye[1]-(top-eye[1])*1.0;U=(top-eye[1]);o=np.array([0,eye[1],eye[2]-.085]);s.hu=(o,U,R,b.t[hd],k)
        h=h or min(s.h*.7,.007);pV,pF=s.sub(s.head+s.neck>.5);L=(pV-b.t[hd])@R/k;L=(L-o)/U;lo=L.min(0)-.45;hi=L.max(0)+.45
        for c,r in parts:c=np.array(c,float);r=np.broadcast_to(r,(3,));lo=np.minimum(lo,c-r*1.3-.1);hi=np.maximum(hi,c+r*1.3+.1)
        g=vol.Grid(lo,hi,h/(U*k));D=g.sdf(L,pF);Q=g.pts();x,y,z=Q.T;az=np.arctan2(x,z);fr=np.abs(az)
        line=np.interp(fr,[0,.55,1.0,1.45,1.9,2.5,np.pi],[front,front-.06,.30*front+.7*side+.1,side,min(side,ear)-.35,back+.15,back]);cover=S(-.10,.16,y-line);t=T/(U*k)
        cr=unit(np.array(crown,float));e1=unit(np.cross(cr,[1,0,0]));e2=np.cross(cr,e1);q=Q-np.array([0,.05,-.1]);a=np.arctan2(q@e1,q@e2);ac=np.arccos(np.clip(unit(q)@cr,-1,1));nz=noise(Q,2.6,s.seed+9)
        gro=np.sin(a*strand*.5+2.2*nz+ac*1.1)*.6+np.sin(a*strand*.23+3*nz)*.5;th=t*(1+.25*nz+mess*noise(Q,4.2,s.seed+4))+gro*amp/(U*k)*S(.15,.5,ac)
        if shape is not None:th=th*shape(x,y,z)
        f=D-(th*cover-(1-cover)*.06).reshape(g.n)
        for c,r in parts:
            r=np.broadcast_to(np.asarray(r,float),(3,));w=Q-np.array(c,float);e=np.linalg.norm(w/r,axis=1);sw=np.sin(np.arctan2(w[:,1],w[:,2])*7+e*3+w[:,0]*18+2*nz)*amp*1.3/(U*k);f=smin(f,((e-1)*r.min()-sw).reshape(g.n),.07)
        V,F=g.surf(f);V=relax(V,F,2);V,F=biggest(V,F);d=unit(V-np.array([0,.05,-.1]));fl=unit(-(cr-d*(d@cr)[:,None]));s.hV=V
        p=Piece((V*U+o)*k@R.T+b.t[hd],F,m,tint,fl@R.T,name);s.out.append(p);return p
    def strands(s,n=160,length=(.5,1.1),r=.0055,m='hair',seed=3,lift=.004,end=.02,down=.25,wave=.02,region=None,tint=None,hang=2,name='locks',flat=.5):
        """locks combed over the hair volume: each starts somewhere on it, follows the combing and the surface, and ends loose. lengths in head units; hang: how far below the edge the last ones may fall"""
        from scipy.spatial import cKDTree
        o,U,R,t0,k=s.hu;V=s.hV;F=s.out[[i for i,p in enumerate(s.out) if p.name=='hair'][-1]].F;N=normals(V,F);c0=np.array([0,.05,-.1]);N*=np.sign((N*(V-c0)).sum(1))[:,None];T=cKDTree(V);rg=np.random.default_rng(seed);A=np.linalg.norm(np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]),axis=1);hp=s.out[[i for i,p in enumerate(s.out) if p.name=='hair'][-1]];fl=hp.D@R;g=unit(R.T@np.array([0,-1.,0]));got=0;Vs=[];Fs=[];Ts=[];Ds=[];off=0
        for tr in range(n*4):
            if got>=n:break
            f=F[rg.choice(len(F),p=A/A.sum())];p=V[f].mean(0)
            if region is not None and not region(p):continue
            got+=1;L=rg.uniform(*length);st=L/13;P=[];side=rg.normal(0,1);h=lift/(U*k)*rg.uniform(.5,1.6);ph=rg.uniform(0,6)
            d=None;loose=False;lc=0
            for i in range(14):
                j=T.query(p)[1];nn=N[j];q=V[j]+nn*h;gone=np.linalg.norm(p-V[j])>.10
                if loose and hang<1:break
                P.append(p if loose else q);w=unit(fl[j]+g*down+np.cross(nn,fl[j])*wave*12*np.sin(ph+i*.5)*.25);d=w if d is None else unit(d*.45+w*.55);
                if loose:
                    lc+=1;d=unit(d*.7+g*.5);p=p+d*st*(1 if lc<=hang else .02)
                else:
                    p2=q+d*st;j2=T.query(p2)[1]
                    if np.linalg.norm(V[j2]-p2)>st*.9:loose=True
                    p=p2
            if len(P)<5 or np.linalg.norm(np.ptp(np.array(P),0))<.03:continue
            P=spline(np.array(P),14);x=np.linspace(0,1,14);P=P+np.outer(x**3*end*rg.uniform(.2,1.6)*3,N[T.query(P[-1])[1]]);P=(P*U+o)*k@R.T+t0
            rr=r*rg.uniform(.7,1.3)*np.interp(x,[0,.12,.5,.85,1],[.25,.8,1,.7,.08]);q=tube(P,rr,m,7,cap=True,flat=flat,up=R@N[T.query(p)[1]]);v=rg.uniform(.82,1.18)*(np.ones(3) if tint is None else np.asarray(tint));Vs.append(q.V);Fs.append(q.F+off);Ts.append(np.tile(v,(len(q.V),1)));Ds.append(q.D);off+=len(q.V)
        p=Piece(np.vstack(Vs),np.vstack(Fs),m,np.vstack(Ts),np.vstack(Ds),name);s.out.append(p);return p
    def at(s,p):
        """a place in head units -> the world"""
        o,U,R,t,k=s.hu;return (np.asarray(p,float)*U+o)*k@R.T+t
    def headframe(s):o,U,R,t,k=s.hu;return R[:,1],R[:,2],U*k
    def lock(s,P,r,m='hair',n=9,tint=None,name='lock'):
        """a strand: points in head units, thickness in metres from root to tip"""
        Q=spline(s.at(P),22);rr=np.interp(np.linspace(0,1,22),np.linspace(0,1,len(r)),r) if np.ndim(r) else np.r_[np.full(14,r),np.linspace(r,r*.15,8)];p=tube(Q,rr,m,n,tint,flat=.55,name=name);s.out.append(p);return p
def biggest(V,F,n=1):
    import scipy.sparse as sp;from scipy.sparse.csgraph import connected_components as cc
    A=sp.coo_matrix((np.ones(len(F)*2),(np.r_[F[:,0],F[:,1]],np.r_[F[:,1],F[:,2]])),(len(V),len(V)));k,l=cc(A,False);c=np.bincount(l[F[:,0]],minlength=k);keep=np.isin(l[F[:,0]],np.where(c>max(40,.02*c.max()))[0]);return vol.compact(V,F[keep])
