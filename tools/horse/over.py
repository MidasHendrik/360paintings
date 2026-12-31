"""The modelled outline (white) and the shapes inside it over the painting, per horse. python3 tools/horse/over.py in.bin.gz out.jpg"""
import sys,json,gzip,struct,numpy as np,cv2
b=gzip.open(sys.argv[1]).read();n=struct.unpack('<I',b[:4])[0];J=json.loads(b[4:4+n]);D=b[4+n:];o=cv2.imread('ref/marc.png');S=2.4;Z=[]
for h,(x0,y0,x1,y1) in {'L':(60,150,520,610),'M':(370,0,670,460),'R':(530,150,980,560)}.items():
    img=o.copy();m=np.zeros(o.shape[:2],np.uint8);dep=np.full(o.shape[:2],99.,np.float32);sh=np.zeros(o.shape[:2],np.float32)
    P_=[p for p in J['parts'] if p['h']==h]
    if not P_: continue
    for p in P_:
        q=np.frombuffer(D,np.uint16,p['n']*3,p['q']).reshape(-1,3)/65535.*(np.array(p['hi'])-p['lo'])+p['lo'];I=np.cumsum(np.frombuffer(D,np.int32,p['m'],p['i'])).reshape(-1,3);N=np.frombuffer(D,np.int8,p['n']*3,p['N']).reshape(-1,3)/127.
        u=np.stack([500+q[:,0]/-q[:,2]*900,200-(q[:,1]-1.65)/-q[:,2]*900],1)*S;z=-q[I].mean(1)[:,2];s=(N[I].mean(1)@np.array([-.4,.6,.7]))
        k=np.argsort(-z);U=np.round(u*8).astype(np.int32)[I]
        for i in k:
            if N[I[i]].mean(0)[2]>-.2: cv2.fillConvexPoly(sh,U[i],float(.35+.6*max(0,s[i])),shift=3);cv2.fillConvexPoly(m,U[i],255,shift=3)
    img=np.where(m[...,None]>0,(img*.55+sh[...,None]*255*.45),img).astype(np.uint8);cv2.drawContours(img,cv2.findContours(m,0,2)[0],-1,(255,255,255),2);c=img[int(y0*S):int(y1*S),int(x0*S):int(x1*S)];Z.append(cv2.resize(c,(int(c.shape[1]*900/c.shape[0]),900)))
cv2.imwrite(sys.argv[2],np.hstack(Z))
