"""Compare a world with its painting, and measure how much moves.
 python3 measure.py like  painting.jpg shot.jpg regions.json     colour, contrast, direction and size of marks per region
 python3 measure.py move  frames_dir regions.json dt             how far things move (pixels per second at 800 high) and how much they flicker
regions.json: {"painting": {name:[x0,y0,x1,y1]}, "shot": {name:[...]}}  in fractions of the picture"""
import sys,json,glob,cv2,numpy as np
def crop(im,b): h,w=im.shape[:2]; return im[int(b[1]*h):int(b[3]*h),int(b[0]*w):int(b[2]*w)]
def load(f,h=800): im=cv2.imread(f); return cv2.resize(im,(round(im.shape[1]*h/im.shape[0]),h),interpolation=cv2.INTER_AREA)
def stats(c):
    lab=cv2.cvtColor(c.astype(np.float32)/255,cv2.COLOR_BGR2LAB); g=lab[...,0]
    gx,gy=cv2.Sobel(g,5,1,0),cv2.Sobel(g,5,0,1); b=lambda x:cv2.GaussianBlur(x,(0,0),5)
    xx,yy,xy=b(gx*gx),b(gy*gy),b(gx*gy); coh=np.sqrt((xx-yy)**2+4*xy*xy)/(xx+yy+1e-6)
    a=.5*np.arctan2(2*xy,xx-yy)+np.pi/2; hist=np.histogram(a%np.pi,8,(0,np.pi),weights=coh*(xx+yy))[0]
    fine=g-cv2.GaussianBlur(g,(0,0),3); mid=cv2.GaussianBlur(g,(0,0),3)-cv2.GaussianBlur(g,(0,0),12)
    chroma=np.hypot(lab[...,1],lab[...,2])
    return dict(L=g.mean(),a=lab[...,1].mean(),b=lab[...,2].mean(),chroma=chroma.mean(),fine=fine.std(),mid=mid.std(),flow=coh.mean()),hist/hist.sum()
if sys.argv[1]=='like':
    P,S,R=load(sys.argv[2]),load(sys.argv[3]),json.load(open(sys.argv[4])); tot=[]
    print(f"{'region':12}{'colour diff':>12} | lightness, chroma, fine contrast, broad contrast, directedness (painting > world) | direction match")
    for n in R['shot']:
        p,hp=stats(crop(P,R['painting'][n]));s,hs=stats(crop(S,R['shot'][n])); d=np.sqrt(sum((p[k]-s[k])**2 for k in 'Lab')); tot.append(d)
        print(f"{n:12}{d:12.1f} | "+'  '.join(f"{p[k]:5.1f}>{s[k]:5.1f}" for k in('L','chroma','fine','mid'))+f"  {p['flow']:.2f}>{s['flow']:.2f} | {np.minimum(hp,hs).sum():.2f}")
    print('mean colour difference %.1f'%np.mean(tot))
else:
    F=[load(f) for f in sorted(glob.glob(sys.argv[2]+'/*.jpg'))]; R=json.load(open(sys.argv[3]))['shot']; dt=float(sys.argv[4]); G=[cv2.cvtColor(f,cv2.COLOR_BGR2GRAY) for f in F]
    fl=[cv2.calcOpticalFlowFarneback(a,b,None,.5,4,21,3,7,1.5,0) for a,b in zip(G,G[1:])]; mag=np.mean([np.hypot(f[...,0],f[...,1]) for f in fl],0)/dt; net=np.mean(fl,0)/dt
    dif=np.mean([np.abs(a.astype(float)-b) for a,b in zip(G,G[1:])],0)
    for n,b in R.items(): print(f"{n:12} moves {crop(mag,b).mean():5.1f} px/s   steady direction {np.hypot(*[crop(net[...,i],b) for i in(0,1)]).mean()/max(crop(mag,b).mean(),1e-6):.2f}   change per frame {crop(dif,b).mean():4.1f}")
