"""Style round: painting and world next to each other at the same size. python3 tools/style.py id picture_of_the_world out.jpg [x,y,w ...] places in the painting (px), w = width of the cut-out"""
import sys,cv2,numpy as np
i,f,o=sys.argv[1:4];P=cv2.imread(f'public/paintings/{i}.jpg');W=cv2.imread(f);h,w=P.shape[:2];H2,W2=W.shape[:2];k=H2/h;x0=(W2-w*k)/2;R=[]
for a in sys.argv[4:] or [f'{w//2},{h//2},{w}']:
    x,y,b=map(float,a.split(','));hh=b*.72;T=lambda I,s,ox:cv2.warpAffine(I,np.array([[s*b/640,0,ox+(x-b/2)*s],[0,s*b/640,(y-hh/2)*s]]),(640,int(640*.72)),flags=cv2.WARP_INVERSE_MAP|cv2.INTER_AREA);R.append(np.hstack([T(P,1,0),np.full((int(640*.72),6,3),255,np.uint8),T(W,k,x0)]))
cv2.imwrite(o,np.vstack(R),[1,92])
