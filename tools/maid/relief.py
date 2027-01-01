"""Folds read from the painting: light from the left window, so bright = turned to the light; the slope along the light is integrated to a height"""
import numpy as np,cv2,parts
from scipy.ndimage import gaussian_filter,distance_transform_edt
_img=None
def lum():
    global _img
    if _img is None:a=cv2.imread(parts.PIC).astype(np.float32)/255;_img=np.log(.02+a@np.array([.15,.55,.30],np.float32))
    return _img
def relief(polys,lo=26,hi=2.2,light=(-.8,-.6),eps=.02,pad=40):
    """height in units of its own spread; lo, hi = largest and smallest fold in pixels"""
    L=lum();m=np.zeros(L.shape,np.uint8)
    for p in polys:cv2.fillPoly(m,[np.array(p,np.int32)],1)
    ys,xs=np.where(m);y0,y1,x0,x1=max(ys.min()-pad,0),min(ys.max()+pad,L.shape[0]),max(xs.min()-pad,0),min(xs.max()+pad,L.shape[1]);l=L[y0:y1,x0:x1];k=m[y0:y1,x0:x1].astype(np.float32)
    k=(distance_transform_edt(k)>2).astype(np.float32);blur=lambda a,s:gaussian_filter(a*k,s)/(gaussian_filter(k,s)+1e-4)
    d=(blur(l,hi)-blur(l,lo))*k;h,w=d.shape;fx=np.fft.fftfreq(w)[None];fy=np.fft.fftfreq(h)[:,None];lx,ly=np.array(light)/np.hypot(*light);q=fx*lx+fy*ly
    # bright where the surface falls off towards the light: dh/dl = -d
    H=np.real(np.fft.ifft2(np.fft.fft2(d)*(1j*q)/(2*np.pi*(q*q+(eps*.5)**2))));H=(H-blur(H,lo*1.2))*k;s=H[k>0].std();out=np.zeros(L.shape,np.float32);out[y0:y1,x0:x1]=np.clip(H/s,-2.5,2.5);return gaussian_filter(out,1.2),m
def sample(H,p):
    import geo
    from scipy.ndimage import map_coordinates
    q=geo.px(p.reshape(-1,3));return map_coordinates(H,[q[:,1],q[:,0]],order=1,mode='constant').reshape(p.shape[:-1])
if __name__=='__main__':
    H,m=relief([parts.blue2],lo=45,hi=3);cv2.imwrite('/tmp/rel.jpg',np.clip(128+H*45,0,255)[1180:1940,780:1450]);H,m=relief([parts.sleeveL]);cv2.imwrite('/tmp/rel2.jpg',cv2.resize(np.clip(128+H*45,0,255)[890:1170,1110:1390],None,fx=2,fy=2))
