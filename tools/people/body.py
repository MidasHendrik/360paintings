"""One person: the free (CC0) MakeHuman body in the right age and build, bent at its real joints until every joint lies where the painting has it.
Metres, y up. Joints are given in the world; the size of the body may change a little, the lengths of the bones decide the rest."""
import numpy as np,mh,functools
from scipy.optimize import least_squares
unit=lambda v:np.asarray(v,float)/(np.linalg.norm(v)+1e-12)
_rig=None
def rig():
    global _rig
    if _rig is None:_rig=mh.Rig()
    return _rig
_obj=None
def obj():
    global _obj
    if _obj is None:_obj=mh.load_obj()
    return _obj
SP=['spine05','spine04','spine03','spine02','spine01'];NK=['neck01','neck02','neck03']
# how far fingers are bent (radians): index .. little finger for the three joints, thumb: in, bend, bend
HANDS=dict(rest=([.25,.35,.2],[.3,.4,.25],[.35,.45,.3],[.4,.5,.3],[.15,.15,.2]),flat=([.02,.05,.03],)*4+([0,.05,.05],),grip=([1.05,1.3,.7],[1.15,1.35,.7],[1.2,1.35,.7],[1.25,1.35,.7],[.55,.45,.5]),hold=([.75,.85,.4],[.85,.95,.5],[.95,1.0,.5],[1.0,1.0,.5],[.5,.35,.35]),pinch=([.7,.75,.35],[.8,.85,.4],[.95,1.0,.5],[1.05,1.05,.5],[.55,.3,.3]),cup=([.45,.5,.35],[.5,.55,.35],[.55,.6,.4],[.6,.6,.4],[.3,.2,.2]))
class Body:
    def __init__(s,sex='female',age=.45,shape=None,face=None,**k):
        V,F,G,T,FT=obj();X=V.copy();mh.macro(X,sex,age,**k)
        for n,w in {**(shape or {}),**(face or {})}.items():
            if '{}' in n:[mh.add(X,n.format(c),w) for c in 'lr']
            else:mh.add(X,n,w)
        s.X=X*.1;s.F=F;s.Gr=G;s.rig=rig();s.ix=s.rig.ix;s.H,s.Tl=s.rig.heads(s.X);ix=s.ix
        b=np.unique(np.concatenate([f for f,g in zip(F,G) if g=='body']));s.skin_=b;s.floor=s.X[b,1].min();s.h=s.X[b,1].max()-s.floor;s.hz=None
        s.ax={}
        for c in 'LR':
            a,b_,d=s.H[ix['upperarm01.'+c]],s.H[ix['lowerarm01.'+c]],s.H[ix['wrist.'+c]];u,f=unit(b_-a),unit(d-b_);e=unit(np.cross(u,f));s.ax['arm'+c]=(u,e,f)
            a,b_,d=s.H[ix['upperleg01.'+c]],s.H[ix['lowerleg01.'+c]],s.H[ix['foot.'+c]];s.ax['leg'+c]=(unit(b_-a),np.array([1.,0,0]),unit(d-b_))
        use=['root']+SP+NK+['head'];[use.extend(['clavicle.'+c,'shoulder01.'+c,'upperarm01.'+c,'upperarm02.'+c,'lowerarm01.'+c,'lowerarm02.'+c,'wrist.'+c,'pelvis.'+c,'upperleg01.'+c,'upperleg02.'+c,'lowerleg01.'+c,'lowerleg02.'+c,'foot.'+c,'toe1-1.'+c,'toe3-1.'+c,'finger3-1.'+c]) for c in 'LR']
        need=set()
        for n in use:
            i=ix[n]
            while i>=0:need.add(i);i=s.rig.par[i]
        s.need=sorted(need);s.eye=s.H[ix['head']]*0
    # z: 0-2 place of the hips, 3-5 turn, 6-8 spine, 9-11 neck, 12 size, 13+ arms (L,R) of 9, then legs (L,R) of 6
    N=13+18+12
    def Rz(s,z):
        R={'root':mh.rot(z[3:6])}
        for n,f in zip(SP,(.12,.2,.24,.24,.2)):R[n]=mh.rot(np.array(z[6:9])*f)
        for n in NK:R[n]=mh.rot(np.array(z[9:12])*.27)
        R['head']=mh.rot(np.array(z[9:12])*.19)
        for c,o in(('L',13),('R',22)):
            u,e,f=s.ax['arm'+c];a=z[o:o+9];g=1 if c=='L' else -1
            R['clavicle.'+c]=mh.rot([0,a[0]*g,a[1]*g]);R['upperarm01.'+c]=mh.rot(a[2:5]);R['lowerarm01.'+c]=mh.rot(e*a[5])@mh.rot(f*a[6]*.35);R['lowerarm02.'+c]=mh.rot(f*a[6]*.65);R['wrist.'+c]=mh.rot(a[7]*unit(np.cross(f,e))+a[8]*e)
        for c,o in(('L',31),('R',37)):
            u,e,f=s.ax['leg'+c];a=z[o:o+6];R['upperleg01.'+c]=mh.rot(a[:3]);R['lowerleg01.'+c]=mh.rot(e*a[3]);R['foot.'+c]=mh.rot(e*a[4])@mh.rot([0,0,a[5]])
        return R
    def fk(s,z,R=None,only=None):
        R=R or s.Rz(z);n=len(s.H);G=np.zeros((n,3,3));t=np.zeros((n,3));k=z[12];hip=s.H[s.ix['root']]
        for i in (only if only is not None else range(n)):
            p=s.rig.par[i];L=R.get(s.rig.names[i])
            if p<0:G[i]=L if L is not None else np.eye(3);t[i]=np.array(z[:3])/k-G[i]@s.H[i]
            else:G[i]=G[p]@L if L is not None else G[p];x=G[p]@s.H[i]+t[p];t[i]=x-G[i]@s.H[i]
        return G,t*k
    def joint(s,G,t,n,k,tail=False):i=s.ix[n];return G[i]@(s.Tl if tail else s.H)[i]*k+t[i]
    MAP=dict(sh='upperarm01',el='lowerarm01',wr='wrist',hip='upperleg01',kn='lowerleg01',an='foot',toe='toe3-1',cl='clavicle',mc='finger3-1')
    def solve(s,T,prior=None,tries=3,seed=1,say=''):
        """T: {'shL':(x,y,z[,sigma]), 'head':.., 'neck':.., 'pelvis':.., 'face':direction, 'up':direction of the head, 'chest': direction}"""
        nm=s.MAP;P=[]
        for k,v in T.items():
            if k in('face','up','chest','palmL','palmR','fingersL','fingersR','soleL','soleR','floor','k'):continue
            v=np.asarray(v,float);sg=v[3] if len(v)>3 else .02;b={'head':'head','neck':'neck01','pelvis':'root','chestp':'spine01','mid':'spine03'}.get(k) or nm[k[:-1]]+'.'+k[-1];P.append((b,v[:3],sg))
        ix=s.ix;c0=s.H[ix['head']]
        def res(z):
            G,t=s.fk(z,only=s.need);k=z[12];r=[]
            for b,v,sg in P:r+=list((s.joint(G,t,b,k)-v)/sg)
            Gh=G[ix['head']]
            if 'face' in T:r+=list((Gh[:,2]-unit(T['face']))/.06)
            if 'up' in T:r+=list((Gh[:,1]-unit(T['up']))/.12)
            if 'chest' in T:r+=list((G[ix['spine01']][:,2]-unit(T['chest']))/.25)
            for c in 'LR':
                if 'palm'+c in T:r+=list((G[ix['wrist.'+c]]@s.palm(c)-unit(T['palm'+c]))/.25)
                if 'fingers'+c in T:r+=list((G[ix['wrist.'+c]]@unit(s.H[ix['finger3-1.'+c]]-s.H[ix['wrist.'+c]])-unit(T['fingers'+c]))/.2)
                if 'sole'+c in T:r+=list((G[ix['foot.'+c]]@np.array([0,-1.,0])-unit(T['sole'+c]))/.2)
            r.append((k-s.k0)/.05);r+=list(np.array(z[6:9])/[.45,.35,.3]);r+=list(np.array(z[9:12])/[.5,.6,.35])
            for o in(13,22):a=z[o:o+9];r+=[(a[0])/.18,(a[1])/.18,*(np.array(a[2:5])/1.3),min(a[5]+.25,0)/.05,max(a[5]-2.3,0)/.1,a[6]/1.1,a[7]/.4,a[8]/.5]
            for o in(31,37):a=z[o:o+6];r+=[a[0]/1.8,a[1]/.5,a[2]/.5,min(a[3]-.0,0)/.05,max(a[3]-2.5,0)/.1,a[4]/.5,a[5]/.3]
            return np.array(r)
        s.k0=float(np.ravel(T.get('k',1.))[0]);best=None;rg=np.random.default_rng(seed)
        root=np.mean([np.asarray(T[k],float)[:3] for k in T if k[:3]=='hip'] or [T['pelvis'][:3]],0)
        ch=unit(T['chest']) if 'chest' in T else unit(T['face'])
        for i in range(tries):
            z=np.zeros(s.N);z[:3]=root;z[4]=np.arctan2(ch[0],ch[2]);z[12]=s.k0;z[18]=z[27]=.5
            if prior is not None:z[:len(prior)]=prior
            if i:z[13:]+=rg.normal(0,.35,s.N-13)
            z[3:12]+=rg.normal(0,.02,9);z[34]=max(z[34],.1);z[40]=max(z[40],.1);q=least_squares(res,z,x_scale=.15,max_nfev=90)
            if best is None or q.cost<best.cost:best=q
        s.z=best.x;G,t=s.fk(s.z,only=s.need)
        if say:print(say,'cost',round(best.cost,1),'size',round(s.z[12],3),{b:round(float(np.linalg.norm(s.joint(G,t,b,s.z[12])-v)),3) for b,v,sg in P if np.linalg.norm(s.joint(G,t,b,s.z[12])-v)>1.6*sg})
        return s
    def palm(s,c):
        """direction the palm looks at, in the resting body"""
        ix=s.ix;w=s.H[ix['wrist.'+c]];a=s.H[ix['finger2-1.'+c]]-w;b=s.H[ix['finger5-1.'+c]]-w;n=unit(np.cross(a,b));return -n if c=='L' else n
    def fingers(s,c,how):
        R={};ix=s.ix;P=HANDS[how] if isinstance(how,str) else how;pn=s.palm(c)
        # the palm side: fingers bend towards it
        for f in range(1,6):
            B=[ix[f'finger{f}-{k}.{c}'] for k in(1,2,3)];d=[unit(s.H[B[1]]-s.H[B[0]]),unit(s.H[B[2]]-s.H[B[1]]),unit(s.Tl[B[2]]-s.H[B[2]])]
            q=P[f-2] if f>1 else P[4]
            for k in range(3):
                e=unit(np.cross(d[k],pn)) if f>1 else unit(np.cross(d[1],d[2])+.35*np.cross(d[k],pn));R[f'finger{f}-{k+1}.{c}']=mh.rot(e*q[k])
        return R
    def pose(s,handL='rest',handR='rest',extra=None):
        R=s.Rz(s.z);s.fing={**s.fingers('L',handL),**s.fingers('R',handR),**(extra or {})};R.update(s.fing);s.G,s.t=s.fk(s.z,R);k=s.z[12];s.Y=mh.skin(s.X*k,s.rig.W,s.G,s.t);s.J=lambda n,tail=False:s.joint(s.G,s.t,n,k,tail);return s
    def w(s,*k):
        if not hasattr(s,'_w'):s._w={}
        if k not in s._w:s._w[k]=s.rig.W[:,[i for i,x in enumerate(s.rig.names) if any(x.startswith(a) for a in k)]].sum(1)
        return s._w[k]
    def part(s,group='body'):return mh_tri([f for f,g in zip(s.F,s.Gr) if g==group])
def mh_tri(F):return np.array([[f[0],f[i],f[i+1]] for f in F for i in range(1,len(f)-1)],int)
