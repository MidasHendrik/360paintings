"""Bends the finished horses the last few centimetres, so that their outline from the painter's spot lies on the painted outline. Only across the line of sight, softly, most at the edge.
python3 tools/horse/fit.py in.bin.gz out.bin.gz"""
import sys,json,gzip,struct,numpy as np,cv2
from scipy.spatial import cKDTree
b=gzip.open(sys.argv[1]).read();n=struct.unpack('<I',b[:4])[0];J=json.loads(b[4:4+n]);D=bytearray(b[4+n:]);S=2;W,H=1000*S,655*S;F,HZ,E=900.,200.,1.65
import runpy
mk=cv2.imread('public/world/marc_mask.webp');mk=cv2.resize(mk,(W,H),interpolation=cv2.INTER_CUBIC);ch={'L':2,'M':1,'R':0}
def load(p):
    q=np.frombuffer(D,np.uint16,p['n']*3,p['q']).reshape(-1,3).astype(np.float64);lo,hi=np.array(p['lo']),np.array(p['hi']);d=np.frombuffer(D,np.int32,p['m'],p['i']);return lo+q/65535*(hi-lo),np.cumsum(d).reshape(-1,3)
pr=lambda P:np.stack([500+P[:,0]/-P[:,2]*F,HZ-(P[:,1]-E)/-P[:,2]*F],1)*S
def sil(P,I):
    m=np.zeros((H,W),np.uint8);u=np.round(pr(P)*16).astype(np.int32)[I]
    for t in u: cv2.fillConvexPoly(m,t,255,lineType=8,shift=4)
    return cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8))
edge=lambda m:np.concatenate([c[:,0] for c in cv2.findContours(m,cv2.RETR_LIST,cv2.CHAIN_APPROX_NONE)[0] if len(c)>60]).astype(float)
def nrm(m):
    d=cv2.GaussianBlur((cv2.distanceTransform(m,2,5)-cv2.distanceTransform(255-m,2,5)),(0,0),3);gx=cv2.Sobel(d,cv2.CV_64F,1,0,ksize=5);gy=cv2.Sobel(d,cv2.CV_64F,0,1,ksize=5);l=np.hypot(gx,gy)+1e-6;return gx/l,gy/l
occ={'L':[],'M':['L','R'],'R':[]}
for h in ch:
    ps=[p for p in J['parts'] if p['h']==h]
    if not ps: continue
    V=[load(p) for p in ps];T=(mk[:,:,ch[h]]>127).astype(np.uint8)*255;hide=np.zeros((H,W),np.uint8)
    for o in occ[h]: hide=cv2.max(hide,cv2.dilate((mk[:,:,ch[o]]>110).astype(np.uint8)*255,np.ones((13,13),np.uint8)))
    P=np.concatenate([v[0] for v in V]);off=np.cumsum([0]+[len(v[0]) for v in V]);I=np.concatenate([v[1]+o for v,o in zip(V,off)]);move=np.zeros_like(P)
    for it in range(5):
        Q=P+move;m=sil(Q,I);vis=hide==0;iou=((m>0)&(T>0)&vis).sum()/(((m>0)|(T>0))&vis).sum()
        if it in(0,4): print(h,'round',it,'overlap %.3f'%iou)
        if it==4: break
        A=edge(m);B=edge(T);ax,ay=A[:,0].astype(int),A[:,1].astype(int);g=nrm(m);k=nrm(T);na=np.stack([g[0][ay,ax],g[1][ay,ax]],1);bx,by=B[:,0].astype(int),B[:,1].astype(int);nb=np.stack([k[0][by,bx],k[1][by,bx]],1)
        # nearest place on the painted outline that looks the same way
        w=26.;t=cKDTree(np.hstack([B,nb*w]));d,j=t.query(np.hstack([A,na*w]));v=B[j]-A;L=np.hypot(*v.T);ok=(L<30)&((na*nb[j]).sum(1)>.55)&(hide[ay,ax]==0)&(hide[by[j],bx[j]]==0);A,v=A[ok],v[ok]
        # every point follows the outline near it, in the picture and in depth of the body
        u=pr(Q);tr=cKDTree(A);sg=26.;dd,jj=tr.query(u,k=min(48,len(A)),distance_upper_bound=95);W_=np.where(np.isfinite(dd),np.exp(-(dd/sg)**2/2),0);jj=np.minimum(jj,len(A)-1);sw=W_.sum(1);mv=(W_[...,None]*v[jj]).sum(1)/np.maximum(sw,1e-9)[:,None];mv*=np.exp(-(np.where(np.isfinite(dd[:,0]),dd[:,0],999)/42)**2/2)[:,None]*.75
        z=-Q[:,2:3];dl=np.hstack([mv[:,:1]/S/F*z,-mv[:,1:]/S/F*z,np.zeros((len(Q),1))])
        # smooth over the skin
        kt=cKDTree(Q[::9]);dq,q=kt.query(Q,k=90);wq=np.exp(-(dq/.05)**2/2)+1e-9;dl=(dl[::9][q]*wq[...,None]).sum(1)/wq.sum(1)[:,None];move+=dl
    print('   moved, mean %.1f mm, most %.1f mm'%(np.linalg.norm(move,axis=1).mean()*1000,np.linalg.norm(move,axis=1).max()*1000))
    for p,v,o in zip(ps,V,off):
        X=v[0]+move[o:o+len(v[0])];lo,hi=X.min(0),X.max(0);p['lo'],p['hi']=lo.tolist(),hi.tolist();D[p['q']:p['q']+len(X)*6]=np.round((X-lo)/(hi-lo)*65535).astype(np.uint16).tobytes()
        f=np.cross(X[v[1][:,1]]-X[v[1][:,0]],X[v[1][:,2]]-X[v[1][:,0]]);f0=np.cross(v[0][v[1][:,1]]-v[0][v[1][:,0]],v[0][v[1][:,2]]-v[0][v[1][:,0]]);N=np.frombuffer(D,np.int8,len(X)*3,p['N']).reshape(-1,3)/127.;a=np.zeros_like(X);c=np.zeros_like(X)
        for q in range(3): np.add.at(a,v[1][:,q],f);np.add.at(c,v[1][:,q],f0)
        un=lambda x:x/np.maximum(np.linalg.norm(x,axis=1,keepdims=True),1e-12);N=un(N+un(a)-un(c));D[p['N']:p['N']+len(X)*3]=np.round(N*127).astype(np.int8).tobytes()
    for q,e in enumerate(J['eyes'][h]):
        e=np.array(e);i=cKDTree(P).query(e[:3],k=40)[1];J['eyes'][h][q]=[*(e[:3]+move[i].mean(0)).tolist(),float(e[3])]
j=json.dumps(J).encode();j+=b' '*((4-(len(j)+4)%4)%4);# a horse of the painting is bent, the others go through as they are
z=gzip.compress(struct.pack('<I',len(j))+j+bytes(D),9);open(sys.argv[2],'wb').write(z);print(len(z)//1024,'kB')
