"""Volumes: distance fields on a grid, closing (cloth pulled over hollows), union with a soft seam, surface out of it"""
import numpy as np,igl
from scipy import ndimage as nd
from skimage import measure
class Grid:
    def __init__(s,lo,hi,h):s.lo=np.array(lo,float);s.h=h;s.n=np.ceil((np.array(hi)-lo)/h).astype(int)+1;s.ax=[s.lo[i]+h*np.arange(s.n[i]) for i in range(3)]
    def pts(s):return np.stack(np.meshgrid(*s.ax,indexing='ij'),-1).reshape(-1,3)
    def sdf(s,V,F,coarse=None):
        """winding number for inside, so that cut meshes with open ends work too"""
        V=np.asarray(V,float);F=np.asarray(F,np.int64);P=s.pts();r=igl.signed_distance(P,V,F,sign_type=igl.SIGNED_DISTANCE_TYPE_FAST_WINDING_NUMBER);return np.asarray(r[0]).reshape(s.n)
    def close(s,D,R,ease=0,smooth=1.2):
        """grow by R and shrink by R again: hollows narrower than 2R are bridged, like cloth under tension"""
        ins=D<R;di=nd.distance_transform_edt(ins)*s.h-.5*s.h;do=nd.distance_transform_edt(~ins)*s.h-.5*s.h;f=np.where(ins,R-di,R+do)-ease;return nd.gaussian_filter(f,smooth) if smooth else f
    def at(s,D,P,order=1):return nd.map_coordinates(D,((np.asarray(P)-s.lo)/s.h).T,order=order,mode='nearest')
    def grad(s,D,P):
        e=s.h;return np.stack([(s.at(D,P+d)-s.at(D,P-d))/(2*e) for d in np.eye(3)*e],-1)
    def surf(s,D,lv=0):
        v,f,_,_=measure.marching_cubes(D,lv,spacing=(s.h,)*3);v=v+s.lo;n=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);q=v[f].mean(1);return v,(f if (np.einsum('ij,ij->i',n,q-v.mean(0))).sum()>0 else f[:,::-1])
def smin(a,b,k):h=np.clip(.5+.5*(b-a)/k,0,1);return b*(1-h)+a*h-k*h*(1-h)
def tri(F):
    F=[list(f) for f in F];return np.array([[f[0],f[i],f[i+1]] for f in F for i in range(1,len(f)-1)],int)
def relax(V,F,it=5,lam=.5,mu=-.52,keep=None):
    """Taubin smoothing: no shrinking"""
    import scipy.sparse as sp
    F=np.asarray(F);n=len(V);I=np.r_[F[:,0],F[:,1],F[:,2]];J=np.r_[F[:,1],F[:,2],F[:,0]];A=sp.coo_matrix((np.ones(len(I)),(I,J)),(n,n)).tocsr();A=((A+A.T)>0).astype(float);d=np.asarray(A.sum(1)).ravel();d[d==0]=1;V=V.copy()
    for _ in range(it):
        for l in(lam,mu):
            dV=(A@V)/d[:,None]-V;
            if keep is not None:dV*=keep[:,None]
            V+=l*dV
    return V
def compact(V,F):
    u,i=np.unique(F,return_inverse=True);return V[u],i.reshape(F.shape)
def normals(V,F):
    F=np.asarray(F);n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);N=np.zeros_like(V)
    for i in range(3):np.add.at(N,F[:,i],n)
    return N/(np.linalg.norm(N,axis=1,keepdims=True)+1e-12)
