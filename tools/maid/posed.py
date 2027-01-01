"""Body in its final pose, and simple meshes of the jug"""
import numpy as np,mh,pose,hands,jug
def posed(m=None,z=None,hz=None):
    m=m or pose.Man();z=np.load('pose.npy') if z is None else z;hz=np.load('hands.npz') if hz is None else hz;ix=m.rig.ix;R={};z=z.copy()
    for c in 'LR':
        h=hands.Hand(m,np.load('pose.npy'),c);z2,r=h.R(hz[c]);o=h.o;z[o:o+9]=z2[o:o+9];R.update({k:v for k,v in r.items() if k.endswith('.'+c)})
    R0=m.R(z);R0.update(R);root=np.array([z[0],-m.floor+z[27],z[1]]);G,t=mh.fk(m.rig,m.H,R0,root);R0['head']=G[ix['neck03']].T@m.Rh;G,t=mh.fk(m.rig,m.H,R0,root)
    return m,mh.skin(m.X,m.rig.W,G,t),G,t
def lathe(n=72):
    a=np.linspace(0,2*np.pi,n,endpoint=False);pr=jug.PROF;V=np.concatenate([jug.M-jug.A*b+r*(np.outer(np.cos(a),jug.N)+np.outer(np.sin(a),jug.S)) for b,r in pr]);F=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(pr)-1) for j in range(n)];return V,F
def tube(P,r,n=14):
    P=np.asarray(P,float);T=np.gradient(P,axis=0);T/=np.linalg.norm(T,axis=1,keepdims=True);u=np.cross(T[0],[0,1,.3]);V=[]
    for p,t in zip(P,T):u=u-t*(u@t);u/=np.linalg.norm(u);w=np.cross(t,u);a=np.linspace(0,2*np.pi,n,endpoint=False);V.append(p+r*(np.outer(np.cos(a),u)+np.outer(np.sin(a),w)))
    k=len(P);return np.concatenate(V),[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(k-1) for j in range(n)]
