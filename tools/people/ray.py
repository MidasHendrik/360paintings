"""Quick pictures of meshes without a graphics card: rays through embree, plain clay or with colours"""
import numpy as np,trimesh,cv2
def scene(P):
    """P: list of (V,F,col or per point colours)"""
    V=[];F=[];C=[];o=0
    for v,f,c in P:
        V.append(v);F.append(np.asarray(f)+o);o+=len(v);c=np.asarray(c,float);C.append(np.tile(c,(len(v),1)) if c.ndim==1 else c)
    V=np.vstack(V);F=np.vstack(F);m=trimesh.Trimesh(V,F,process=False);n=np.asarray(m.vertex_normals);return m,n,np.vstack(C)
def shot(S,pos,look,fov=30,w=360,h=520,sun=(-.45,.7,.55),bg=(.80,.82,.84),aa=1,ao=True):
    m,N,C=S;W,H=w*aa,h*aa;p=np.array(pos,float);z=np.array(look,float)-p;z/=np.linalg.norm(z);x=np.cross(z,[0,1,0]);x/=np.linalg.norm(x);y=np.cross(x,z);t=np.tan(np.radians(fov)/2);u=(np.arange(W)+.5)/W*2-1;v=1-(np.arange(H)+.5)/H*2;U,Vv=np.meshgrid(u*t*W/H,v*t);D=(z+U[...,None]*x+Vv[...,None]*y).reshape(-1,3);D/=np.linalg.norm(D,axis=1,keepdims=True);O=np.tile(p,(len(D),1))
    loc,ri,ti=m.ray.intersects_location(O,D,multiple_hits=False);I=np.tile(np.array(bg),(len(D),1)).astype(float)
    if len(ri):
        b=trimesh.triangles.points_to_barycentric(m.triangles[ti],loc);f=m.faces[ti];n=(N[f]*b[...,None]).sum(1);n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9;n=np.where((n*-D[ri]).sum(1)[:,None]<0,-n,n);c=(C[f]*b[...,None]).sum(1);s=np.array(sun,float);s/=np.linalg.norm(s);l=np.clip(n@s,0,1)
        sh=m.ray.intersects_any(loc+n*.004,np.tile(s,(len(loc),1)));l=l*(1-sh);I[ri]=np.clip(c*(.34+.16*n[:,1:2]+.10*n[:,2:3]+.62*l[:,None]),0,1)
    I=I.reshape(H,W,3);I=cv2.resize(I.astype(np.float32),(w,h),interpolation=cv2.INTER_AREA) if aa>1 else I;return (I[...,::-1]*255).clip(0,255).astype(np.uint8)
def around(P,out,n=8,cols=4,dist=None,c=None,el=.08,fov=28,w=360,h=520,a0=0,extra=(),aa=1,angles=None):
    S=scene(P);V=S[0].vertices;lo,hi=V.min(0),V.max(0);c=(lo+hi)/2 if c is None else np.array(c,float);dist=dist or max(hi[1]-lo[1],.9*np.hypot(hi[0]-lo[0],hi[2]-lo[2])*h/w)*.62/np.tan(np.radians(fov)/2);L=[]
    for a,e in ([(a0+i*2*np.pi/n,el) for i in range(n)] if angles is None else angles):L.append(shot(S,c+dist*np.array([np.sin(a)*np.cos(e),np.sin(e),np.cos(a)*np.cos(e)]),c,fov,w,h,aa=aa))
    for pos,look,f in extra:L.append(shot(S,pos,look,f,w,h,aa=aa))
    L+=[np.zeros_like(L[0])]*(-len(L)%cols);cv2.imwrite(out,np.vstack([np.hstack(L[i:i+cols]) for i in range(0,len(L),cols)]),[1,90])

def over(L,cam,pic,out,pad=50,W=520,sun=(-.5,.72,.36)):
    """the figure as the painter sees it: painting with a measuring grid, and the model over it with its outline. cam: F,HZ,EY,CX"""
    F,HZ,EY,CX=cam;V=np.vstack([l[0] for l in L]);d=-V[:,2];u=CX+V[:,0]/d*F;v=HZ-(V[:,1]-EY)/d*F
    x0,x1,y0,y1=int(u.min())-pad,int(u.max())+pad,int(v.min())-pad,int(v.max())+pad;k=W/(x1-x0);w,h=W,int((y1-y0)*k);m,N,C=scene(L)
    X,Y=np.meshgrid(x0+(np.arange(w)+.5)/k,y0+(np.arange(h)+.5)/k);D=np.stack([(X-CX)/F,-(Y-HZ)/F,-np.ones_like(X)],-1).reshape(-1,3);O=np.tile([0,EY,0.],(len(D),1))
    loc,ri,ti=m.ray.intersects_location(O,D,multiple_hits=False);a=cv2.warpAffine(cv2.imread(pic),np.array([[k,0,-x0*k],[0,k,-y0*k]]),(w,h));I=a.reshape(-1,3).astype(float).copy()
    b=trimesh.triangles.points_to_barycentric(m.triangles[ti],loc);f=m.faces[ti];nn=(N[f]*b[...,None]).sum(1);nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-9;c=(C[f]*b[...,None]).sum(1);s=np.array(sun);s=s/np.linalg.norm(s)
    I[ri]=np.clip(c*(.5+.5*np.clip(nn@s,-.3,1))[:,None],0,1)[:,::-1]*255;M=np.zeros(w*h,np.uint8);M[ri]=1;M=M.reshape(h,w);I=I.reshape(h,w,3);e=cv2.morphologyEx(M,cv2.MORPH_GRADIENT,np.ones((3,3)));A=a.copy();A[e>0]=[0,0,255]
    for t in range((x0//100+1)*100,x1,100):
        x=int((t-x0)*k);cv2.line(A,(x,12),(x,h),(0,0,0),1);cv2.putText(A,str(t),(x,10),0,.36,(0,0,0),1)
    for t in range((y0//100+1)*100,y1,100):
        y=int((t-y0)*k);cv2.line(A,(0,y),(w,y),(0,0,0),1);cv2.putText(A,str(t),(1,y-2),0,.36,(0,0,0),1)
    cv2.imwrite(out,np.hstack([A,I.astype(np.uint8)]),[1,88])
