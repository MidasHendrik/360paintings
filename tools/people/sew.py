"""Clothes the way a tailor does it: made or taken on the body standing straight, where arms and legs are apart; then body and cloth bend together, and Blender works out how the cloth falls.
(method after the public skill 'blender-clothing' of EL4CTEO/blender-skills, MIT: start with the unposed body, give it room, drape, check)"""
import numpy as np,sys,os,trimesh,copy,garb,mh,vol
from wear import *
sys.path.insert(1,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../maid'))
class Rest:
    """the same body, standing straight"""
    def __init__(s,b):
        k=b.z[12];s.__dict__.update({a:b.__dict__[a] for a in('X','F','Gr','rig','ix','H','Tl','skin_','h','z')});s.Y=b.X*k;n=len(b.H);s.G=np.tile(np.eye(3),(n,1,1));s.t=np.zeros((n,3));s.J=lambda m,tail=False:(b.Tl if tail else b.H)[b.ix[m]]*k;s.w=b.w;s.part=b.part
class Cloth:
    def __init__(s,P,F,W,m='cloth',name='cloth',tint=None):s.P=np.asarray(P,float);s.F=np.asarray(F,int);s.W=W;s.m=m;s.name=name;s.tint=tint;s.pin=np.full(len(P),.5)
    def compact(s):
        u,i=np.unique(s.F,return_inverse=True);s.P=s.P[u];s.W=s.W[u];s.pin=s.pin[u];s.F=i.reshape(-1,3);return s
    def weld(s,e=1e-5):
        q=np.round(s.P/e).astype(np.int64);_,f,i=np.unique(q,axis=0,return_index=True,return_inverse=True);s.P=s.P[f];s.W=s.W[f];s.pin=s.pin[f];F=i.ravel()[s.F];s.F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2])];return s
    def fine(s,n=1):
        for _ in range(n):
            a=len(s.P);V,F,I=_loop(s.P,s.F);s.W=I@s.W;s.pin=I@s.pin;s.P=V;s.F=F
        return s
    def cut(s,f):
        """takes away everything where f>0, straight through the triangles"""
        f=np.asarray(f,float).copy();f[np.abs(f)<1e-6]=-1e-6;e=np.unique(np.sort(np.r_[s.F[:,[0,1]],s.F[:,[1,2]],s.F[:,[2,0]]],1),axis=0);e=e[f[e[:,0]]*f[e[:,1]]<0];e=np.r_[e,e[:,::-1]];t=f[e[:,0]]/(f[e[:,0]]-f[e[:,1]]);k=t<.36;e,t=e[k],t[k];o=np.argsort(t)[::-1];bst=np.full(len(f),-1);bst[e[o,0]]=o;P0,W0=s.P.copy(),s.W.copy();mv=np.where(bst>=0)[0];a,b,tt=mv,e[bst[mv],1],t[bst[mv]][:,None];s.P[mv]=P0[a]*(1-tt)+P0[b]*tt;s.W[mv]=W0[a]*(1-tt)+W0[b]*tt;f[mv]=-1e-6
        P,W,pn=list(s.P),list(s.W),list(s.pin);E={};F=[]
        def mid(a,b):
            k=(min(a,b),max(a,b))
            if k not in E:t=f[a]/(f[a]-f[b]);E[k]=len(P);P.append(s.P[a]*(1-t)+s.P[b]*t);W.append(s.W[a]*(1-t)+s.W[b]*t);pn.append(s.pin[a]*(1-t)+s.pin[b]*t)
            return E[k]
        for t in s.F:
            o=f[t]<0;n=o.sum()
            if n==3:F.append(t)
            elif n==1:i=int(np.argmax(o));a,b,c=t[i],t[(i+1)%3],t[(i+2)%3];F.append([a,mid(a,b),mid(a,c)])
            elif n==2:i=int(np.argmin(o));a,b,c=t[i],t[(i+1)%3],t[(i+2)%3];p,q=mid(a,b),mid(a,c);F+=[[p,b,c],[p,c,q]]
        s.P=np.array(P);s.W=np.array(W);s.pin=np.array(pn);s.F=np.array(F,int);return s.compact()
    def ease(s,d):s.P=s.P+normals(s.P,s.F)*np.broadcast_to(np.asarray(d,float),(len(s.P),))[:,None];return s
    def copy(s):return copy.deepcopy(s)
def _loop(V,F):
    """loop subdivision that also hands on the weights"""
    import scipy.sparse as sp
    n=len(V);e=np.sort(np.r_[F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]],1);op=np.r_[F[:,2],F[:,0],F[:,1]];u,i,c=np.unique(e,axis=0,return_inverse=True,return_counts=True);i=i.ravel();m=len(u);bd=c==1
    r=np.repeat(np.arange(m),2);cv=u.ravel();val=np.repeat(np.where(bd,.5,.375),2);so=~bd[i];A=sp.coo_matrix((np.r_[val,np.full(so.sum(),.125)*(2/np.maximum(c[i[so]],1))],(np.r_[r,i[so]],np.r_[cv,op[so]])),(m,n))
    bv=np.zeros(n,bool);bv[u[bd].ravel()]=True;in_=u[~bd|True];I=np.r_[u[:,0],u[:,1]];J=np.r_[u[:,1],u[:,0]];eb=np.r_[bd,bd];k=np.zeros(n);keep=~bv[I]|eb;I,J=I[keep],J[keep];np.add.at(k,I,1);be=np.where(bv,1/8,np.where(k==3,3/16,3/(8*np.maximum(k,1))));be=np.where(bv&(k!=2),0,be);B=sp.coo_matrix((be[I],(I,J)),(n,n))+sp.diags(1-k*be)
    M=sp.vstack([B,A]).tocsr();a,b,c_=F.T;ab,bc,ca=[i[j*len(F):(j+1)*len(F)]+n for j in range(3)];return M@V,np.r_[np.c_[a,ab,ca],np.c_[ab,b,bc],np.c_[ca,bc,c_],np.c_[ab,bc,ca]],M
def tuck(w,c,up,cr,ch,sx=.9,sz=1.06,low=-.004):
    """hair under a hat is pressed flat"""
    up=unit(up)
    for p in w.out:
        if p.name in('hair','locks'):
            q=p.V-c;h=q@up;r=q-np.outer(h,up);l=np.linalg.norm(r,axis=1);R=cr*.93;k=S(low-.02,low+.004,h);l2=np.minimum(l,R);p.V=c+np.outer(np.where(h>0,np.minimum(h,ch*.9),h),up)*1+r*((l2*k+l*(1-k))/(l+1e-9))[:,None]
class Tailor:
    def __init__(s,w,h=.008):
        s.w=w;s.b=w.b;s.r=Rest(w.b);s.R=Wear(s.r,h,pad=.10);s.C=[]
    def take(s,name,m,fine=1,label=None):
        P,F,W,_=garb.rest(s.b,name);c=Cloth(P*s.b.z[12],F,W,m,label or name).weld();return c.fine(fine) if fine else c
    def own(s,p,m=None,name=None):
        """a piece built on the standing body: gets its weights from the nearest skin"""
        b=s.r;f=b.part();q,i,u=trimesh.proximity.closest_point_naive(trimesh.Trimesh(b.Y,f,process=False),p.V[:1]) if 0 else (0,0,0);from scipy.spatial import cKDTree
        I=b.skin_;d,k=cKDTree(b.Y[I]).query(p.V,6);w=1/(d+.004)**2;w/=w.sum(1,keepdims=True);return Cloth(p.V,p.F,np.einsum('ij,ijk->ik',w,b.rig.W[I][k]),m or p.m,name or p.name)
    def u(s,c,P,limb='leg'):return s.R.along(c,P,limb)
    def t(s,P):return s.R.trunk(P)[0]
    def legmax(s,P):
        a,b=s.u('L',P),s.u('R',P);return np.where(a[1]<b[1],a[0],b[0])
    def shoulder(s,P,at=.1,R=.15,sides='LR'):
        """above 0 where a sleeve would begin"""
        f=np.full(len(P),-9.)
        for c in sides:u,r=s.u(c,P,'arm')[:2];f=np.maximum(f,np.minimum((u-at)*.29,R-r/s.w.size))
        return f
    def pants(s,m,end=1.93,ease=.006,room=.0,label='trousers',pin=.45,fine=1,base='toigo_wool_pants',high=None):
        tr=s.take(base,m,fine,label)
        if end<1.9:tr.cut(s.legmax(tr.P)-end)
        if high is not None:tr.cut(s.t(tr.P)-high)
        u=s.legmax(tr.P);t=s.t(tr.P);tr.ease(ease*s.w.size*(.3+.7*S(.16,.06,t))+room*s.w.size*S(-.1,.5,u));tr.pin=np.where(t>.115,1.,pin+(.75-pin)*S(.05,.115,t));return tr
    def jersey(s,m,sleeve=1.9,ease=.006,room=.0,label='shirt',pin=.45,low=None,base='toigo_fisherman_sweater',fine=1):
        c=s.take(base,m,fine,label)
        if sleeve is not None and sleeve<1.85:
            f=np.full(len(c.P),-9.)
            for k in 'LR':u,r=s.u(k,c.P,'arm')[:2];f=np.maximum(f,np.minimum((u-sleeve)*.27,.13-r/s.w.size))
            c.cut(f)
        if low is not None:c.cut(low-s.t(c.P))
        t=s.t(c.P);c.ease((ease+room*S(.95,.6,t))*s.w.size);c.pin=np.where(t>.955,1,pin+(.8-pin)*S(.84,.955,t));return c
    def smock(s,m,low=-.1,skirt=.45,sleeve=1.85,ease=.014,flare=.05,neck=(.066,.02),label='smock',h=.014,pin=.42,arm=(.018,.022,.020)):
        """a wide shirt that hangs down over the seat; skirt: how far down the thigh"""
        R=s.R;g0=R.g;n0,out=len(R.out),None;R2=Wear(s.r,h,pad=.12)
        def tail(f,Q,t):
            g=R2.g;q=np.minimum(np.minimum(R2.sd('legL'),R2.sd('legR')),R2.sd('hips'));u=np.minimum(R2.along('L',Q,'leg')[0],R2.along('R',Q,'leg')[0]);a=g.close(q,.12,0,1.5)-(ease+flare*np.clip(u+.2,0,1)*s.w.size*.6).reshape(g.n);return smin(f,np.maximum(a,((u-skirt-.06)*.42*s.w.size).reshape(g.n)),.03)
        p=R2.top(m,sleeve=sleeve+.06,low=low,ease=ease,arm=arm,R=.06,folds=0,name=label,neck=neck,add=tail);c=s.own(p,m,label);c.cut(s.legmax(c.P)-skirt)
        f=np.full(len(c.P),-9.)
        for k in 'LR':u,r=s.u(k,c.P,'arm')[:2];f=np.maximum(f,np.minimum((u-sleeve)*.27,.14-r/s.w.size))
        c.cut(f);q=R2.nk;hh=(c.P-q[0])@q[1];c.cut(hh-.010*s.w.size);c.fine(1);t=s.t(c.P);c.pin=np.where(t>.95,1,pin+(.8-pin)*S(.84,.95,t));c.bend=9.;return c
    def shoes(s,name='toigo_ankle_boots_male',m='boot',fine=1,sole=True):
        """shoes follow the foot; nothing to drape"""
        c=s.take(name,m,fine,'shoes');V=mh.skin(c.P,c.W,s.b.G,s.b.t);u=s.legmax(c.P);T=np.ones((len(V),3));dn=c.P[:,1];lo=dn.min();k=S(lo+.018*s.w.size,lo+.012*s.w.size,dn)[:,None];T*=1-.45*k;p=Piece(V,c.F,m,T,name='shoes');p.D=s.w.flow(V);s.w.out.append(p);return p
    def hair(s,name='short02',m='hair',fine=1,out=.0,nape=.062,tint=None,crown=(0,.9,-.35)):
        c=s.take(name,m,fine,'hair');c.ease(out)
        if nape is not None:
            X_=s.b.X*s.b.z[12];ey=X_[np.unique(np.concatenate([v for v,g in zip(s.b.F,s.b.Gr) if g=='helper-l-eye']))].mean(0);c.cut((ey[1]-nape*s.w.size-c.P[:,1])*(c.P[:,2]<ey[2]-.06*s.w.size)-.0*1-1e-5);b=s.b;hd=b.ix['head'];R=b.G[hd];k=b.z[12];X=b.X;w=s.w;eye=X[np.unique(np.concatenate([v for v,g in zip(b.F,b.Gr) if g=='helper-l-eye']))].mean(0);top=X[b.skin_][:,1].max();U=top-eye[1];o=np.array([0,eye[1],eye[2]-.085]);w.hu=(o,U,R,b.t[hd],k);L=(c.P/k-o)/U;cr=unit(np.array(crown,float));d=unit(L-np.array([0,.05,-.1]));fl=unit(-(cr-d*(d@cr)[:,None]));w.hV=L;V=(L*U+o)*k@R.T+b.t[hd];p=Piece(V,c.F,m,tint,fl@R.T,'hair');w.out.append(p);return p
    def steps(s,n=9):
        b=s.b;z=b.z;R1=getattr(b,'Rl',None);O=[]
        for i in range(n):
            a=i/(n-1);q=z.copy();q[6:12]*=a;q[13:]*=a;R=b.Rz(q);R.update(getattr(b,'fing',{}));G,t=b.fk(q,R);O.append((G,t))
        return O
    def drape(s,C,ground=None,move=36,settle=24,mass=.25,tension=18,bend=3.,quality=7,gap=.0035,selfd=0,gravity=1.,keep=None,colliders=(),pinstiff=12.,say=''):
        """C: pieces from the inside out; each one is a collider for the next"""
        import bpy,clay,sim,time
        b=s.b;k=b.z[12];ST=s.steps();t0=time.time();out=[];n=len(ST);fb=b.part()
        act=keep if keep is not None else np.ones(len(b.X),bool);V0,_=vol.compact(b.X,fb[act[fb].all(1)]);idx=np.unique(fb[act[fb].all(1)]);cf=vol.compact(b.X,fb[act[fb].all(1)])[1]
        def keys(o,L):
            o.shape_key_add(name='0',from_mix=False)
            for i,V in enumerate(L):
                q=o.shape_key_add(name=f'k{i}',from_mix=False);q.data.foreach_set('co',clay.Z(V).ravel());q.interpolation='KEY_LINEAR'
            K=o.data.shape_keys;K.use_relative=False;fr=[x.frame for x in K.key_blocks];K.eval_time=fr[1];K.keyframe_insert('eval_time',frame=2);K.eval_time=fr[-1];K.keyframe_insert('eval_time',frame=2+move)
            try:
                for f in K.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
                    for p in f.keyframe_points:p.interpolation='LINEAR'
            except Exception as e:pass
        done=[]
        for c in C:
            clay.reset();sc=bpy.context.scene;sc.gravity=(0,0,-9.81*gravity);L=[mh.skin(b.X[idx]*k,b.rig.W[idx],G,t) for G,t in ST];o=clay.mesh('body',L[0],cf);keys(o,L);sim.collider(o,gap)
            for d in done:
                L=[mh.skin(d.P,d.W,G,t) for G,t in ST];L[-1]=d.V;
                # the finished layer lies where the cloth has fallen; on the way there it is blended in
                D=d.V-mh.skin(d.P,d.W,*ST[-1]);L=[l+D*(i/(n-1))**2 for i,l in enumerate(L)];o=clay.mesh('in',L[0],d.F);keys(o,L);sim.collider(o,gap*1.9)
            if ground is not None:
                q,nn=np.asarray(ground[0],float),unit(ground[1]);x=unit(np.cross(nn,[.1,.2,1]));y=np.cross(nn,x);g=np.array([q+x*a+y*e for a,e in((-3,-3),(3,-3),(3,3),(-3,3))]);f=np.array([[0,1,2],[0,2,3]]);nf=np.cross(g[1]-g[0],g[2]-g[0]);o=clay.mesh('ground',g,f if nf@nn>0 else f[:,::-1]);sim.collider(o,.003);zn=clay.Z(nn[None])[0]
                o.location=-zn*1.3;o.keyframe_insert('location',frame=int(move*.72));o.location=zn*0;o.keyframe_insert('location',frame=move+4)
            for cv,cF in colliders:o=clay.mesh('thing',cv,cF);sim.collider(o,gap)
            L=[mh.skin(c.P,c.W,G,t) for G,t in ST];o=clay.mesh('cloth',L[0],c.F);keys(o,L);m=sim.cloth(o,np.clip(c.pin,0,1),mass=mass,tension=tension,bend=getattr(c,'bend',bend),frames=move+settle+4,quality=quality,selfd=selfd,coll=gap);m.settings.pin_stiffness=pinstiff
            sim.run(move+settle+2);V=sim.co(o);c.V=V;done.append(c);print(say,c.name,len(c.P),'points',round(time.time()-t0,1),'s, stretch',round(float(np.linalg.norm(V-L[-1],axis=1).max()),3))
        return s.finish(C)
    def follow(s,c,fold=.0,f=(26,5),seed=3):
        V=mh.skin(c.P,c.W,s.b.G,s.b.t);V=relax(V,c.F,2);t=s.t(c.P)*s.w.size;a=np.arctan2(c.P[:,0],c.P[:,2]);nz=noise(c.P,9,seed);N=normals(V,c.F);d=fold*(np.sin(t*2*np.pi*f[0]+2.2*nz+1.3*np.sin(a*2+seed))+.6*np.sin(t*2*np.pi*f[0]*.57+a*f[1]*.4+3*nz)+.5*noise(c.P,22,seed+4));c.V=V+N*(d*s.w.size)[:,None];s.finish([c],smooth=0);return c
    def finish(s,C,smooth=1,hem=.010,thick=.0025):
        for c in C:
            V=relax(c.V,c.F,smooth) if smooth else c.V.copy()
            e=np.zeros(len(V),bool);[e.__setitem__(l,True) for l in loops(c.F)]
            for _ in range(4):e[c.F[e[c.F].any(1)]]=True
            V=relax(V,c.F,14,keep=e.astype(float))
            for l in loops(c.F):
                for _ in range(4):q=V[l];V[l]=q*.5+.25*(np.roll(q,1,0)+np.roll(q,-1,0))
            V,F=hemmed(V,c.F,hem*s.w.size,thick);V,F=biggest(V,F) if len(V)>800 else (V,F);p=Piece(V,F,c.m,c.tint,name=c.name);p.D=s.w.flow(V);p.cloth=c;s.w.out.append(p);c.piece=p
        return C
def loops(F):
    e=np.r_[F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]];S_={(a,b) for a,b in e.tolist()};nx={a:b for a,b in e.tolist() if (b,a) not in S_};L=[];seen=set()
    for a in list(nx):
        if a in seen:continue
        l=[a];seen.add(a);b=nx[a]
        while b!=a and b in nx and b not in seen:l.append(b);seen.add(b);b=nx[b]
        if len(l)>5:L.append(l)
    return L
def hemmed(V,F,w=.010,th=.0025):
    """edges are turned in like a hem, so cloth has thickness where one can look into it"""
    N=normals(V,F);P=[V];Q=[F];o=len(V)
    for l in loops(F):
        l=np.array(l);p=V[l];n=N[l];t=unit(np.roll(p,-1,0)-np.roll(p,1,0));cen=np.zeros((len(l),3));ix={i:j for j,i in enumerate(l)}
        for f in F[np.isin(F,l).any(1)]:
            m=V[f].mean(0)
            for i in f:
                if i in ix:cen[ix[i]]+=m-V[i]
        inn=cen-n*(cen*n).sum(1)[:,None];inn=unit(inn-t*(inn*t).sum(1)[:,None]);k=len(l)
        for _ in range(3):inn=unit(inn*.5+.25*(np.roll(inn,1,0)+np.roll(inn,-1,0)));n=unit(n*.5+.25*(np.roll(n,1,0)+np.roll(n,-1,0)));rows=[p-n*th*1.3+inn*(-.0006),p-n*th*1.6+inn*w*.5,p-n*th*1.4+inn*w];pr=l
        for r in rows:
            P.append(r);c=o+np.arange(k);o+=k;a,b=pr,np.roll(pr,-1);d,e=c,np.roll(c,-1);Q.append(np.r_[np.c_[b,a,d],np.c_[b,d,e]]);pr=c
    return np.vstack(P),np.vstack(Q)
