"""A real human body to start from: the free (CC0) base body of MakeHuman, shaped, and bent at its own joints.
MH = folder makehuman/data of github.com/makehumancommunity/makehuman. Units: metres, y up, she looks at +z."""
import os,json,numpy as np
MH=os.environ.get('MH','/home/claude/milk/mh/makehuman/data')
def load_obj():
    V=[];F=[];T=[];FT=[];G=[];g=''
    for l in open(MH+'/3dobjs/base.obj'):
        p=l.split()
        if not p:continue
        if p[0]=='v':V.append([float(x) for x in p[1:4]])
        elif p[0]=='vt':T.append([float(x) for x in p[1:3]])
        elif p[0]=='g':g=p[1]
        elif p[0]=='f':q=[x.split('/') for x in p[1:]];F.append([int(x[0])-1 for x in q]);FT.append([int(x[1])-1 if len(x)>1 and x[1] else 0 for x in q]);G.append(g)
    return np.array(V),F,np.array(G),np.array(T),FT
_c={}
def target(n):
    if n not in _c:
        I=[];D=[]
        for l in open(f'{MH}/targets/{n}.target'):
            p=l.split()
            if len(p)==4 and p[0][0]!='#':I.append(int(p[0]));D.append([float(x) for x in p[1:]])
        _c[n]=(np.array(I,int),np.array(D).reshape(-1,3))
    return _c[n]
def add(V,n,w):
    if abs(w)<1e-6:return
    I,D=target(n);V[I]+=D*w
def two(a,lo,mid,hi):
    return {lo:max(0,1-2*a),mid:1-abs(2*a-1),hi:max(0,2*a-1)}
def macro(V,sex='female',age=.3,muscle=.5,weight=.5,height=.5,prop=.5,cup=.5,firm=.5,race='caucasian'):
    """age: 0 baby, .19 child of ten, .5 twenty-five, 1 old; the rest 0..1 with .5 average. sex: male, female, or a number (1 = male)"""
    m=dict(male=1.,female=0.).get(sex,sex);S={'male':m,'female':1-m}
    ages=(('baby',0.),('child',.1875),('young',.5),('old',1.));A={n:0. for n,_ in ages}
    for (n0,a0),(n1,a1) in zip(ages,ages[1:]):
        if a0<=age<=a1:A[n0]=1-(age-a0)/(a1-a0);A[n1]=(age-a0)/(a1-a0)
    M=two(muscle,'minmuscle','averagemuscle','maxmuscle');W=two(weight,'minweight','averageweight','maxweight')
    for sx,ws in S.items():
        for a,wa in A.items():
            if ws*wa<1e-4:continue
            add(V,f'macrodetails/{race}-{sx}-{a}',ws*wa)
            for mm,wm in M.items():
                for w,ww in W.items():
                    k=ws*wa*wm*ww
                    if k<1e-4:continue
                    add(V,f'macrodetails/universal-{sx}-{a}-{mm}-{w}',k)
                    if height!=.5:add(V,f"macrodetails/height/{sx}-{a}-{mm}-{w}-{'maxheight' if height>.5 else 'minheight'}",k*abs(2*height-1))
                    if prop!=.5:add(V,f"macrodetails/proportions/{sx}-{a}-{mm}-{w}-{'idealproportions' if prop>.5 else 'uncommonproportions'}",k*abs(2*prop-1))
                    if sx=='female' and a in('young','old'):
                        for c,wc in two(cup,'mincup','averagecup','maxcup').items():
                            for f,wf in two(firm,'minfirmness','averagefirmness','maxfirmness').items():
                                if wc*wf>1e-4 and not(c=='averagecup' and f=='averagefirmness'):add(V,f'breast/female-{a}-{mm}-{w}-{c}-{f}',k*wc*wf)
class Rig:
    def __init__(s):
        j=json.load(open(MH+'/rigs/default.mhskel'));s.J=j['joints'];B=j['bones'];order=[];left=dict(B)
        while left:
            for n in list(left):
                p=left[n]['parent']
                if p is None or p in order:order.append(n);left.pop(n)
        s.names=order;s.ix={n:i for i,n in enumerate(order)};s.par=[s.ix[B[n]['parent']] if B[n]['parent'] else -1 for n in order];s.h=[B[n]['head'] for n in order];s.t=[B[n]['tail'] for n in order]
        w=json.load(open(MH+'/rigs/default_weights.mhw'))['weights'];W=np.zeros((19158,len(order)))
        for n,l in w.items():
            for i,x in l:W[i,s.ix[n]]+=x
        q=W.sum(1);W[q==0,s.ix['root']]=1;s.W=W/W.sum(1,keepdims=True)
    def heads(s,V):return np.array([V[s.J[h]].mean(0) for h in s.h]),np.array([V[s.J[t]].mean(0) for t in s.t])
def rot(v):
    v=np.asarray(v,float);a=np.linalg.norm(v)
    if a<1e-9:return np.eye(3)
    k=v/a;K=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]);return np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K
def fk(rig,H,R,root=np.zeros(3)):
    """R: {bone: 3x3 in the axes of the resting body}. Returns world rotation and translation per bone"""
    n=len(H);G=np.zeros((n,3,3));t=np.zeros((n,3))
    for i in range(n):
        p=rig.par[i];L=R.get(rig.names[i]);
        if p<0:G[i]=L if L is not None else np.eye(3);t[i]=root+H[i]-G[i]@H[i]
        else:
            G[i]=G[p]@L if L is not None else G[p];x=G[p]@H[i]+t[p];t[i]=x-G[i]@H[i]
    return G,t
def quat(R):
    from scipy.spatial.transform import Rotation as S
    q=S.from_matrix(R).as_quat();return q[:,[3,0,1,2]]
def qm(a,b):
    w,x,y,z=[a[...,i] for i in range(4)];W,X,Y,Z=[b[...,i] for i in range(4)]
    return np.stack([w*W-x*X-y*Y-z*Z,w*X+x*W+y*Z-z*Y,w*Y-x*Z+y*W+z*X,w*Z+x*Y-y*X+z*W],-1)
def skin(V,W,G,t,mix=.75):
    """Dual quaternions for most of it, so that elbows and necks keep their volume"""
    lin=np.einsum('vb,bij,vj->vi',W,G,V)+W@t
    q=quat(G);d=.5*qm(np.c_[np.zeros(len(t)),t],q)
    piv=q[np.argmax(W,1)];s=np.sign(np.einsum('vk,bk->vb',piv,q));s[s==0]=1;w=W*s;Q=w@q;D=w@d;n=np.linalg.norm(Q,axis=1,keepdims=True);Q/=n;D/=n
    c=Q*[1,-1,-1,-1];x=qm(qm(Q,np.c_[np.zeros(len(V)),V]),c)[:,1:]+2*qm(D,c)[:,1:]
    return lin*(1-mix)+x*mix
