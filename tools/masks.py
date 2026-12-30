"""Cut the figures out of a painting: rough outlines in tools/masks/<id>.json are pulled to the real edges (GrabCut).
 python3 tools/masks.py id    > src/worlds/mask_<id>.js (one number per pixel, run lengths) and out/mask_<id>.jpg to check"""
import sys,json,cv2,numpy as np,base64
n=sys.argv[1];j=json.load(open(f'tools/masks/{n}.json'));im=cv2.imread(f'public/paintings/{n}.jpg');H,W=im.shape[:2];k=W/j['width'];M=np.zeros((H,W),np.uint8)
order=list(j['ids'].items());P={a:np.round(np.array(v[1])*k).astype(np.int32) for a,v in order};poly=lambda a:cv2.fillPoly(np.zeros((H,W),np.uint8),[P[a]],1)
for i,(a,v) in enumerate(order):
    m=poly(a);x,y,w,h=cv2.boundingRect(P[a]);r=max(2,int(min(w,h)*.045));r=min(r,9);q=30;x0,y0,x1,y1=max(0,x-q),max(0,y-q),min(W,x+w+q),min(H,y+h+q)
    c=m[y0:y1,x0:x1];K=cv2.getStructuringElement(2,(2*r+1,2*r+1));pad=cv2.copyMakeBorder(c,r,r,r,r,cv2.BORDER_REPLICATE);sure=cv2.erode(pad,K)[r:-r,r:-r];big=cv2.dilate(pad,K)[r:-r,r:-r]
    g=np.where(sure>0,1,np.where(big==0,0,np.where(c>0,3,2))).astype(np.uint8)
    for b,_ in order[i+1:]: g[(poly(b)[y0:y1,x0:x1]>0)&(sure==0)]=0
    try: cv2.grabCut(im[y0:y1,x0:x1],g,None,np.zeros((1,65)),np.zeros((1,65)),4,cv2.GC_INIT_WITH_MASK);s=((g==1)|(g==3)).astype(np.uint8)
    except cv2.error as e: s=c
    s=cv2.medianBlur(s,5) if min(w,h)>60 else s;M[y0:y1,x0:x1][s>0]=v[0]
w2=1000;h2=round(H*1000/W);O=cv2.resize(M,(w2,h2),interpolation=cv2.INTER_NEAREST);f=O.ravel();e=np.flatnonzero(np.diff(f))+1;st=np.r_[0,e];ln=np.diff(np.r_[st,len(f)]);b=bytearray()
for s,l in zip(st,ln):
    while l>0: q=min(l,65535);b+=bytes([int(f[s]),q&255,q>>8]);l-=q
open(f'src/worlds/mask_{n}.js','w').write(f'// made by tools/masks.py: which figure is where in the painting\nexport default '+json.dumps(dict(w=w2,h=h2,data=base64.b64encode(bytes(b)).decode()))+'\n');print(len(b)//1024,'kB',w2,h2)
rng=np.random.RandomState(3);C=rng.randint(60,255,(32,3));v=im.copy();v[M>0]=(v[M>0]*.45+C[M[M>0]]*.55);ed=cv2.morphologyEx(M,cv2.MORPH_GRADIENT,np.ones((3,3),np.uint8))>0;v[ed]=(0,0,255);cv2.imwrite(f'out/mask_{n}.jpg',v)
