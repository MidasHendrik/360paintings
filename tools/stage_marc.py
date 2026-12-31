"""The Red Horses taken apart: masks of the three horses, the landscape without them, and his brushwork without its colour. python3 tools/stage_marc.py
All coordinates in a picture 1000 wide."""
import cv2,numpy as np,json
o=cv2.imread('ref/marc.png');S=2.0;W=2000;H=round(o.shape[0]*W/o.shape[1]);o=cv2.resize(o,(W,H),interpolation=cv2.INTER_AREA)
P={ # rough outlines, then found exactly by colour
'L':[(316,164),(324,172),(340,162),(362,163),(392,178),(415,205),(430,240),(437,264),(446,280),(438,300),(434,330),(432,352),(462,376),(490,396),(499,418),(490,450),(488,496),(470,508),(454,520),(436,520),(440,500),(456,484),(465,470),(466,452),(452,440),(436,412),(396,408),(372,414),(334,418),(340,440),(356,468),(366,500),(385,530),(412,560),(420,576),(408,590),(385,578),(362,556),(350,528),(325,498),(305,462),(285,440),(268,422),(228,414),(240,440),(258,456),(264,476),(258,500),(257,528),(246,532),(236,512),(230,498),(238,486),(226,470),(206,448),(190,420),(186,440),(178,456),(156,466),(148,460),(154,440),(134,424),(122,440),(120,484),(136,512),(152,536),(158,552),(130,552),(112,536),(108,518),(90,502),(96,470),(100,440),(92,402),(78,378),(70,350),(74,312),(84,294),(104,284),(118,262),(140,242),(176,235),(222,236),(250,252),(262,268),(296,276),(298,250),(302,210),(302,192),(312,186)],
'M':[(530,20),(545,28),(566,20),(568,8),(588,26),(606,42),(620,74),(632,110),(645,140),(652,190),(620,210),(605,226),(586,266),(582,286),(556,290),(512,288),(490,298),(462,322),(456,350),(458,374),(446,372),(430,360),(434,330),(438,300),(446,282),(432,240),(415,205),(404,188),(424,172),(470,163),(510,174),(536,172),(548,160),(548,146),(552,140),(552,116),(546,92),(534,72),(534,56),(540,44)],
'R':[(652,192),(680,194),(706,204),(728,202),(746,184),(780,172),(820,169),(850,178),(872,200),(884,226),(896,240),(898,262),(908,280),(930,282),(964,268),(962,280),(956,300),(936,318),(912,326),(894,322),(900,350),(899,380),(908,420),(910,460),(900,466),(900,488),(868,496),(870,476),(884,440),(880,396),(866,350),(840,318),(818,298),(824,336),(838,372),(842,400),(836,430),(834,452),(815,460),(790,462),(806,440),(816,416),(814,380),(800,346),(782,330),(744,344),(718,346),(706,364),(694,404),(684,432),(686,470),(688,500),(691,530),(680,546),(662,540),(654,516),(640,484),(624,468),(616,440),(604,410),(600,408),(598,424),(588,452),(580,490),(574,508),(536,512),(550,490),(562,470),(574,430),(574,390),(584,340),(582,290),(596,250),(618,220),(634,202)]}
def cutout(p):
    q=(np.array(p)*S).astype(np.int32);m=np.zeros((H,W),np.uint8);cv2.fillPoly(m,[q],255);k=lambda r:cv2.getStructuringElement(2,(2*r+1,2*r+1));ins=cv2.erode(m,k(9));out=cv2.dilate(m,k(9));g=np.full((H,W),cv2.GC_BGD,np.uint8);g[out>0]=cv2.GC_PR_BGD;g[m>0]=cv2.GC_PR_FGD;g[ins>0]=cv2.GC_FGD
    x0,y0=np.maximum(q.min(0)-40,0);x1,y1=np.minimum(q.max(0)+40,[W,H]);b=g[y0:y1,x0:x1].copy();cv2.grabCut(cv2.GaussianBlur(o[y0:y1,x0:x1],(0,0),1),b,None,np.zeros((1,65)),np.zeros((1,65)),4,cv2.GC_INIT_WITH_MASK);r=np.zeros((H,W),np.uint8);r[y0:y1,x0:x1]=np.where((b==1)|(b==3),255,0)
    r=cv2.morphologyEx(cv2.medianBlur(r,9),cv2.MORPH_OPEN,k(2));n,l,st,_=cv2.connectedComponentsWithStats(r);[r.__setitem__(l==i,0) for i in range(1,n) if st[i,4]<900];return r
M={k:cutout(p) for k,p in P.items()}
for k,q in(('L',[(160,392),(180,380),(194,390),(195,412),(186,418),(174,404)]),('R',[(656,343),(674,343),(673,376),(664,386),(657,366)])): cv2.fillPoly(M[k],[(np.array(q)*S).astype(np.int32)],0)
M['M'][(M['L']>0)|(M['R']>0)]=0
sd=lambda m:np.clip(127.5+3*(cv2.distanceTransform(m,2,5)-cv2.distanceTransform(255-m,2,5)),0,255).astype(np.uint8)
cv2.imwrite('public/world/marc_mask.webp',cv2.resize(cv2.merge([sd(M['R']),sd(M['M']),sd(M['L'])]),(1000,round(H/2)),interpolation=3),[cv2.IMWRITE_WEBP_QUALITY,101])  # red L, green M, blue R
def fill(img,known,sx,sy):  # colours run in from outside, more sideways than up and down
    a=known.astype(np.float32);s=img.astype(np.float32)*a[...,None];out=img.astype(np.float32).copy();done=a.copy()
    for f in(.25,.5,1,2,4,8,16,30):
        n=cv2.GaussianBlur(a,(0,0),sx*f,sigmaY=sy*f);c=cv2.GaussianBlur(s,(0,0),sx*f,sigmaY=sy*f)/np.maximum(n,1e-5)[...,None];w=np.clip((n-.06)/.12,0,1)*(1-done);out+=0;out=np.where((done<1)[...,None],out*(done[...,None])/(np.maximum(done+w,1e-5)[...,None])+c*(w/np.maximum(done+w,1e-5))[...,None],out);done=np.clip(done+w,0,1)
    return out
al=np.maximum.reduce(list(M.values()));kn=(cv2.dilate(al,np.ones((13,13),np.uint8))==0);kn&=~cv2.dilate((cv2.fillPoly(np.zeros((H,W),np.uint8),[(np.array(q)*S).astype(np.int32) for q in([(355,406),(384,406),(388,440),(355,440)],[(436,405),(470,405),(476,450),(446,450)])],255)),np.ones((5,5),np.uint8)).astype(bool)
# his brushwork without its colour: what is left over when the soft colour is taken away
soft=cv2.GaussianBlur(o.astype(np.float32),(0,0),9);res=o-soft;res=np.clip(res,-46,46)
pl=fill(o,kn,26,7)
def quilt(src,ok,N,B,rnd,cols=3):  # pieces of his brushwork, joined where they differ least
    ov=B//3;st=B-ov;n=N//st;N=n*st;out=np.zeros((N+B,N+B,cols),np.float32);have=np.zeros((N+B,N+B),bool);h,w=src.shape[:2]
    q=cv2.boxFilter(ok.astype(np.float32),-1,(B,B),anchor=(0,0),borderType=cv2.BORDER_CONSTANT)[:h-B,:w-B];ys,xs=np.where(q>=min(.93,np.percentile(q,97)))
    for j in range(n+1):
        for i in range(n+1):
            y,x=j*st,i*st
            if i==n or j==n: continue
            best=None;hv=have[y:y+B,x:x+B];cur=out[y:y+B,x:x+B]
            for t in range(70):
                k=rnd.integers(len(ys));c=src[ys[k]:ys[k]+B,xs[k]:xs[k]+B];e=((c-cur)**2).sum(2)[hv].mean() if hv.any() else 0
                if best is None or e<best[0]: best=(e,c)
            c=best[1];wx=np.ones(B);wx[:ov]=np.linspace(0,1,ov) if i else 1;wy=np.ones(B);wy[:ov]=np.linspace(0,1,ov) if j else 1;a=(wx[None]*wy[:,None])[...,None]**1.0;d=np.sqrt(np.maximum(a**2+(1-a)**2,1e-3));out[y:y+B,x:x+B]=np.where(hv[...,None],cur*(1-a)/d+c*a/d,c);have[y:y+B,x:x+B]=True
    t=out[:N+ov,:N+ov];r=np.linspace(0,1,ov)[None,:,None];t[:,:ov]=(t[:,:ov]*r+t[:,N:N+ov]*(1-r))/np.sqrt(r**2+(1-r)**2);r=r.transpose(1,0,2);t[:ov]=(t[:ov]*r+t[N:N+ov]*(1-r))/np.sqrt(r**2+(1-r)**2);return t[:N,:N]
rnd=np.random.default_rng(3);lum=lambda i:i
edge=cv2.GaussianBlur(np.abs(cv2.Laplacian(cv2.GaussianBlur(cv2.cvtColor(o,cv2.COLOR_BGR2GRAY),(0,0),5).astype(np.float32),cv2.CV_32F)),(0,0),6)
calm=edge<np.percentile(edge,72);ins=cv2.erode(al,np.ones((21,21),np.uint8))>0
A=quilt(res,calm&kn,1024,132,rnd);B=quilt(res,calm&ins,1024,110,rnd);enc=lambda r:np.clip(cv2.resize(r,(1024,1024))*2.2+128,0,255).astype(np.uint8)
cv2.imwrite('public/world/marc_land.webp',enc(A),[cv2.IMWRITE_WEBP_QUALITY,86]);cv2.imwrite('public/world/marc_coat.webp',enc(B),[cv2.IMWRITE_WEBP_QUALITY,86])
g=A[:1000,:1000];g=cv2.resize(np.tile(A,(2,3,1))[:H,:W],(W,H));unk=(1-cv2.GaussianBlur(kn.astype(np.float32),(0,0),4))[...,None];cv2.imwrite('public/world/marc_plate.webp',np.clip(pl+g*unk,0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,88])
fr=o.astype(np.float32);ink=cv2.erode(al,np.ones((5,5),np.uint8))>0;fr=fill(o,ink,6,6);fr=np.where(ink[...,None],o,fr);cv2.imwrite('public/world/marc_front.webp',np.clip(fr,0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,90])
# the sky alone: hills and trees taken out, sky run down behind them
C=[(0,72),(60,60),(130,56),(145,38),(170,38),(190,32),(232,44),(240,62),(250,112),(300,118),(310,98),(330,80),(380,72),(400,82),(405,66),(465,64),(530,62),(560,64),(640,64),(690,58),(705,46),(760,40),(820,36),(880,44),(940,62),(1000,86),(1000,655),(0,655)]
q=np.zeros((H,W),np.uint8);cv2.fillPoly(q,[(np.array(C)*S).astype(np.int32)],255);q=cv2.dilate(q,np.ones((31,31),np.uint8));sk=fill(pl,(q==0)&kn,40,8);g=cv2.resize(np.tile(A,(2,3,1))[:H,:W],(W,H));sk=sk+g*cv2.GaussianBlur((q>0).astype(np.float32),(0,0),4)[...,None]
cv2.imwrite('public/world/marc_sky.webp',cv2.resize(np.clip(sk,0,255).astype(np.uint8),(1000,H//2),interpolation=3),[cv2.IMWRITE_WEBP_QUALITY,88])
v=o.copy();
for k,c in(('L',(255,255,0)),('M',(0,255,0)),('R',(255,0,255))): cv2.drawContours(v,cv2.findContours(M[k],0,2)[0],-1,c,3)
pl=cv2.imread('public/world/marc_plate.webp');cv2.imwrite('/tmp/st.jpg',np.vstack([cv2.resize(v,(1000,H//2)),cv2.resize(pl,(1000,H//2)),np.hstack([cv2.resize(cv2.imread('public/world/marc_land.webp'),(500,500)),cv2.resize(cv2.imread('public/world/marc_coat.webp'),(500,500))])]))
