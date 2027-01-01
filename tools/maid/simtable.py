"""The green cloth over the table and the blue one thrown over its edge, hung by Blender"""
import bpy,numpy as np,pickle,clay,room,dress,sim
from tubes import *
from geo import *
from matplotlib.path import Path
T=room.table();y=room.YT
def slab(P_,y1,y0,grow=0):
    c=P_.mean(0);Q=P_+(P_-c)/np.linalg.norm(P_-c,axis=1,keepdims=True)*grow;n=len(Q);V=np.vstack([np.c_[Q[:,0],np.full(n,y1),Q[:,1]],np.c_[Q[:,0],np.full(n,y0),Q[:,1]]]);F_=[tuple(range(n))[::-1],tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i)[::-1] for i in range(n)];return V,room.orient(V,F_)
def green(nv=64,h=.011):
    """heavy cloth: flat on the top, a soft edge, falling straight, standing out in a fold at every corner"""
    import trimesh
    a=T;L=[];C=[];rr=.016
    # outline with rounded corners
    for k in range(len(a)):
        if k in(0,len(a)-1):L.append(a[k]);C.append(0);continue
        p,q,r=a[k-1],a[k],a[k+1];u=(p-q)/np.linalg.norm(p-q);w=(r-q)/np.linalg.norm(r-q);
        for t in np.linspace(0,1,7):x=q+u*rr*(1-t)**2+w*rr*t**2;L.append(x);C.append(k if abs(t-.5)<.1 else 0)
    L=np.array(L);s_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(L,axis=0),axis=1))];n=int(s_[-1]/h);t=np.linspace(0,s_[-1],n);R=np.stack([np.interp(t,s_,L[:,i]) for i in(0,1)],1);cs=s_[np.array(C)>0];d=np.gradient(R,axis=0);d/=np.linalg.norm(d,axis=1,keepdims=True);o=np.stack([d[:,1],-d[:,0]],1);c=T.mean(0);o*=np.sign((o*(R-c)).sum(1))[:,None];o=np.stack([gaussian_filter(o[:,i],3,mode='nearest') for i in(0,1)],1);o/=np.linalg.norm(o,axis=1,keepdims=True)
    drop=np.interp(R[:,1],[-2.26,-2.05,-1.9,-1.6,-1.3],[.22,.24,.52,.70,.72]);fl=np.zeros(n)
    for k,(q,am,wd) in enumerate(zip(cs,(.15,.30,.22,.16),(.030,.050,.05,.05))):fl+=am*np.exp(-((t-q)/wd)**2)
    wav=.055*np.sin(t*17+.6)*np.sin(t*5.3+1)+.03*np.sin(t*41);v=np.linspace(0,1,nv)**1.0;rng=np.random.default_rng(4);G=np.zeros((nv+6,n,3));e=.011
    for j in range(nv+6):
        if j<6:b=j/5*np.pi/2;ou=e*np.sin(b);dn=e*(1-np.cos(b));x=R-o*e+o*ou;G[j,:,0]=x[:,0];G[j,:,2]=x[:,1];G[j,:,1]=y-dn
        else:
            q=(j-5)/nv*drop;k=np.clip(q/.10,0,1);k=k*k*(3-2*k);off=q*(fl*k+np.abs(wav)*.0+wav*k*.9)+.004*k;x=R+o*off[:,None];G[j,:,0]=x[:,0];G[j,:,2]=x[:,1];G[j,:,1]=y-e-q*np.sqrt(np.clip(1-(fl*.8)**2,.5,1))
    G[:,:,0]=np.maximum(G[:,:,0],room.XL+.013);z=noise(rng,nv+6,n,9,7,False)*.0022;z[:7]=0;G[...,0]+=z*o[:,0];G[...,2]+=z*o[:,1];V,F_=dress.grid(G,False);F_=[tuple(f) for f in F_]
    # the top
    X=np.arange(room.XL+.016,.2,.022);Z=np.arange(-2.27,-1.30,.022);g=np.stack(np.meshgrid(X,Z),-1).reshape(-1,2);P2=R-o*e;g=g[Path(P2).contains_points(g)&(np.min(np.linalg.norm(g[:,None]-P2,axis=2),1)>.012)];from scipy.spatial import Delaunay
    q=np.vstack([P2,g]);D=Delaunay(q).simplices;D=D[Path(P2).contains_points(q[D].mean(1),radius=1e-9)];TV=np.c_[q[:,0],y+.0007*np.sin(q[:,0]*23+q[:,1]*9)*(np.arange(len(q))>=n),q[:,1]];k=len(V);D=[tuple(int(i)+k for i in f) for f in D];V=np.vstack([V,TV]);D=[f if np.cross(V[f[1]]-V[f[0]],V[f[2]]-V[f[0]])[1]>0 else f[::-1] for f in D]
    import vol;T3=np.vstack([vol.tri(F_),np.array(D)]);m=trimesh.Trimesh(V,T3,process=False);return V,T3
def hem(V,F_,it=14):
    """the cut edge runs smoothly, not in steps of the grid"""
    from collections import Counter,defaultdict
    c=Counter(tuple(sorted((int(f[i]),int(f[(i+1)%4])))) for f in F_ for i in range(4));N=defaultdict(list);[(N[a].append(b),N[b].append(a)) for (a,b),n in c.items() if n==1];V=V.copy();b=[k for k,v in N.items() if len(v)==2];A=np.array([N[k] for k in b])
    for _ in range(it):V[b]=.5*V[b]+.25*(V[A[:,0]]+V[A[:,1]])
    return V
def blue(nu=110,nv=120):
    """the towel: rumpled on the table, over the edge, hanging in a few deep folds"""
    A,B=T[1],T[2];e=(B-A)/np.linalg.norm(B-A);n=np.array([e[1],-e[0]]);n=n if n@(A-T.mean(0))>0 else -n;u=np.linspace(0,1,nu);rng=np.random.default_rng(3);G=np.zeros((nv,nu,3));le=np.interp(u,[0,.18,.55,.9,1],[.010,.030,.070,.103,.088]);lo=.30+.05*u+.02*np.sin(u*7);R_=.012;z=noise(rng,nv,nu,5,6,False);z2=noise(rng,nv,nu,11,9,False)
    for i,t in enumerate(np.linspace(-1,1,nv)):
        b=np.where(t<0,t*le,t*lo);k0=np.interp(t,[-1,-.3,0,.35,1],[.120,.102,.092,.100,.112]);w=np.interp(t,[-1,-.3,0,.4,1],[.235,.208,.182,.168,.156]);ph=2*np.pi*(3.1*u+.10*np.sin(5*u+t*2))+.5*t+.9;f=.5+.5*np.cos(ph);f=f**np.interp(t,[-1,0,1],[1.,1.3,1.6]);am=np.interp(t,[-1,-.5,0,.3,1],[.004,.007,.013,.036,.040])*(.75+.5*np.sin(7*u+1))
        p=A+e*(k0+w*(u+.035*np.sin(ph+1.2)*(t>-.2)))[:,None];top=b<-R_;h=np.where(top,0,np.where(b<R_*.57,0,0))
        # path over the soft edge
        a=np.clip((b+R_)/(R_*1.57),0,1)*np.pi/2;ou=np.where(top,b,-R_+R_*np.sin(a));dn=np.where(top,0,R_*(1-np.cos(a))+np.maximum(b-R_*.57,0));lift=.0035+am*f+np.abs(z2[i])*.002+z[i]*.0011*(t<0)+z[i]*.0005
        flare=np.maximum(dn,0)*.10;x=p+n*(ou+np.sin(a)*lift+flare)[:,None];G[i,:,0]=x[:,0];G[i,:,2]=x[:,1];G[i,:,1]=y-dn+np.cos(a)*lift+.0015
    return np.stack([gaussian_filter(G[...,k],(1.,1.)) for k in range(3)],-1)
if __name__=='__main__':
    import sys
    if 'green' in sys.argv:
        V,F_=green();pickle.dump((V,F_),open('/home/claude/milk/w/green.pkl','wb'))
    V,F_=pickle.load(open('/home/claude/milk/w/green.pkl','rb'));G=blue();np.save('/home/claude/milk/w/bluecloth.npy',G)
