"""The painting, the world from the painter's spot, and both laid half over each other. python3 tools/pair.py id picture.jpg"""
import cv2,sys,numpy as np
o=cv2.imread(f'public/paintings/{sys.argv[1]}.jpg');r=cv2.imread(sys.argv[2]);H=1000;o=cv2.resize(o,(round(o.shape[1]*H/o.shape[0]),H),interpolation=3);r=cv2.resize(r,(round(r.shape[1]*H/r.shape[0]),H),interpolation=3);x=(r.shape[1]-o.shape[1])//2;c=r[:,x:x+o.shape[1]]
b=lambda i,s:cv2.GaussianBlur(i.astype(np.float32),(0,0),s);d=[np.abs(b(o,s)-b(c,s)).mean() for s in(12,4,1)];print('difference broad / middle / fine: %.1f / %.1f / %.1f'%tuple(d));cv2.imwrite('out/pair.jpg',np.hstack([o,c,(o*.5+c*.5).astype(np.uint8)]))
