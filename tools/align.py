"""Makes the world cover the painting exactly, seen from the painter's spot.
 python3 tools/align.py                    turn tools/align/*.json into src/worlds/align.js
 python3 tools/align.py overlay id shot    painting, world, half and half, and blocks side by side: out/ov_id.jpg
json: {"size":[w,h], "pairs":[[[painting x, y, world x, y], ...], next round, ...]}. Measure each round in a picture that already has the earlier rounds.
Large offsets (over about 40 pixels at 800 high) belong in the world itself: move the object. This field is for the rest."""
import sys,json,glob,os,base64,cv2,numpy as np
W,H,M=72,54,.25   # size of the map; it covers the painting and a quarter around it
def tps(P,V,Q,lam):
    U=lambda r:np.where(r>0,r*r*np.log(r+1e-12),0);n=len(P);K=U(np.linalg.norm(P[:,None]-P[None],axis=2))+lam*np.eye(n);T=np.c_[np.ones(n),P];A=np.block([[K,T],[T.T,np.zeros((3,3))]])
    s=np.linalg.solve(A,np.r_[V,np.zeros((3,2))]);return U(np.linalg.norm(Q[:,None]-P[None],axis=2))@s[:n]+np.c_[np.ones(len(Q)),Q]@s[n:]
def field(j):
    w,h=j['size'];gx,gy=np.meshgrid(np.linspace(-M,1+M,W),np.linspace(-M,1+M,H));X=np.c_[gx.ravel()*w/h,gy.ravel()];D=np.zeros_like(X) # units: height of the painting, y down
    edge=np.minimum.reduce([X[:,0],w/h-X[:,0],X[:,1],1-X[:,1]]);fade=np.clip(1+edge/.2,0,1);fade=fade*fade*(3-2*fade)
    for r in j['pairs']:
        r=np.array(r,float)/h;p,q=r[:,:2],r[:,2:];D+=tps(q,p-q,np.clip(X+D,[-.03,-.03],[w/h+.03,1.03]),j.get('smooth',.002))*fade[:,None]
    return D,w/h
if len(sys.argv)>1:
    n,f=sys.argv[2:4];s=cv2.imread(f);p=cv2.imread(f'public/paintings/{n}.jpg');h=s.shape[0];p=cv2.resize(p,(round(p.shape[1]*h/p.shape[0]),h),interpolation=cv2.INTER_AREA);x=(s.shape[1]-p.shape[1])//2;c=s[:,x:x+p.shape[1]]
    sc=[];lab=lambda i:cv2.cvtColor(i.astype(np.float32)/255,cv2.COLOR_BGR2LAB)
    for b in(12,4,1.2): sc.append(np.linalg.norm(lab(cv2.GaussianBlur(p,(0,0),b))-lab(cv2.GaussianBlur(c,(0,0),b)),axis=2).mean())
    print(n,'difference with the original: broad %.1f, middle %.1f, fine %.1f'%tuple(sc));m=c.copy();yy,xx=np.mgrid[:h,:c.shape[1]];k=((yy//100+xx//100)%2)==0;m[k]=p[k];cv2.imwrite(f'out/ov_{n}.jpg',np.vstack([np.hstack([p,c]),np.hstack([m,(p*.5+c*.5).astype(np.uint8)])]))
else:
    o={}
    for f in sorted(glob.glob('tools/align/*.json')):
        n=os.path.basename(f)[:-5];D,ra=field(json.load(open(f)));v=np.c_[D[:,0]/ra,-D[:,1]].reshape(H,W,2)[::-1] # texture: from bottom to top, fractions of width and height
        o[n]=dict(w=W,h=H,data=base64.b64encode(np.clip(v*65536,-32767,32767).astype('<i2').tobytes()).decode());print(n,'largest shift %.1f%% of the height'%(100*np.abs(D).max()))
    open('src/worlds/align.js','w').write('// made by tools/align.py from the landmarks in tools/align\nexport default '+json.dumps(o)+'\n')
