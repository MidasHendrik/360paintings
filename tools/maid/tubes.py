"""Sleeves, cuffs and skirts: rings through painted outline points, folds taken from the painting and worked on round the back"""
import numpy as np,trimesh
from scipy.interpolate import CubicSpline,PchipInterpolator
from scipy.ndimage import gaussian_filter
from geo import *
unit=lambda v:np.asarray(v,float)/np.linalg.norm(v)
def ring(l,r,d,tau=0,rb=None,flip=1):
    """ring whose ends are the painted points l and r, at distance d, leaning tau towards the painter"""
    a,b=P(*l,d),P(*r,d);c=(a+b)/2;u=unit(b-a);z=unit(P(0,0,0)*0+np.array([0,E,0])-c);z=unit(z-u*(z@u));n=unit(np.cross(u,z));n=n if n[1]<0 else -n;n=unit(n*np.cos(tau)+z*np.sin(tau)*flip);w=unit(np.cross(n,u));w=w if w@z>0 else -w;ra=np.linalg.norm(b-a)/2;return np.r_[c,u,w,ra,rb or ra]
def loft(R,nu,nv,t=None,ease=None):
    """rings -> grid of points nv x nu, smooth along; angle 0 = towards the painter"""
    R=np.array(R);t=np.linspace(0,1,len(R)) if t is None else np.array(t);f=PchipInterpolator(t,R);s=np.linspace(0,1,nv);Q=f(s);a=np.linspace(0,2*np.pi,nu,endpoint=False);c,u,w,ra,rb=Q[:,:3],Q[:,3:6],Q[:,6:9],Q[:,9],Q[:,10];u=u/np.linalg.norm(u,axis=1,keepdims=True);w=w-u*(u*w).sum(1,keepdims=True);w/=np.linalg.norm(w,axis=1,keepdims=True)
    return c[:,None]+u[:,None]*(np.sin(a)[None]*ra[:,None])[...,None]+w[:,None]*(np.cos(a)[None]*rb[:,None])[...,None],s,a
def faces(nv,nu,closed=True,flip=False):
    F=[];m=nu if closed else nu-1
    for i in range(nv-1):
        for j in range(m):
            q=(i*nu+j,i*nu+(j+1)%nu,(i+1)*nu+(j+1)%nu,(i+1)*nu+j);F.append(q[::-1] if flip else q)
    return F
def gnorm(G,closed=True):
    du=np.roll(G,-1,1)-np.roll(G,1,1) if closed else np.gradient(G,axis=1);dv=np.gradient(G,axis=0);n=np.cross(dv,du);n/=np.linalg.norm(n,axis=-1,keepdims=True)+1e-12;return n
def outward(G,n,c=None):
    c=G.mean(1,keepdims=True);s=np.sign(((G-c)*n).sum(-1).mean());return n*(s or 1)
def noise(rng,nv,nu,sv,su,closed=True):
    k=3 if closed else 1;n=rng.normal(size=(nv,nu));n=np.concatenate([n]*k,1);n=gaussian_filter(n,(sv,su),mode='nearest' if not closed else 'wrap')[:,(nu if closed else 0):(2*nu if closed else nu)];return n/(n.std()+1e-9)
def clear(G,n,mesh,gap):
    """never closer to the body than gap"""
    p=G.reshape(-1,3);q,_,i=trimesh.proximity.closest_point(mesh,p);d=((p-q)*mesh.face_normals[i]).sum(1);push=np.maximum(gap-d,0)*(np.linalg.norm(p-q,axis=1)<.06);push=gaussian_filter(push.reshape(G.shape[:2]),(1.5,1.5),mode='wrap');return G+n*push[...,None]
