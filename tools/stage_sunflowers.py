"""Sunflowers (1888, National Gallery London) taken apart. Units: 1000 = height of the painting.
 python3 tools/stage_sunflowers.py        ref/sunflowers.png: the National Gallery's own scan (3496 x 4464), cropped to the paint; ref/harvest.png and ref/munich.png: two companions for the room
 - seven heads that are all seed and short florets stay whole: a dome with the relief of his thick paint
 - cutting between the petals (as in Irises) gave 530 scraps: he lays petals wet over each other without a dark line. So one sheet per flower, its petals bent in depth
 - wall, table, jug and the paint of the heads: larger surfaces joined from his own paint"""
import cv2,json,base64,os,sys,numpy as np
from scipy.spatial import Delaunay
im=cv2.imread('ref/sunflowers.png');K=im.shape[0]/1000;rnd=np.random.RandomState(5);W=783;H=1000
s=cv2.resize(im,(W,H),interpolation=cv2.INTER_AREA)
lab=cv2.cvtColor(cv2.GaussianBlur(s,(0,0),.9).astype(np.float32)/255,cv2.COLOR_BGR2LAB);L,A,B=[lab[...,i] for i in range(3)];C=np.hypot(A,B)
P=lambda p:cv2.fillPoly(np.zeros((H,W),np.uint8),[np.array(p,np.int32)],1)
yy,xx=np.mgrid[:H,:W]
soft=cv2.GaussianBlur(L,(0,0),1.6)
fg=(soft<70.5)|((A<-9.5)&(L<76)&(xx<225)&(yy>640))
# jug, seen between and under the flowers
jugtop=P([(283,690),(300,680),(340,700),(400,712),(450,690),(470,650),(500,632),(502,672),(480,700),(500,735),(470,760),(545,790),(545,800),(520,870),(455,962),(330,955),(280,860),(262,770),(266,730)])
hang=P([(287,690),(284,712),(292,728),(310,728),(312,742),(345,748),(372,748),(392,752),(430,752),(452,742),(478,720),(470,690),(476,660),(462,630),(300,640)])|P([(476,672),(476,730),(430,738),(428,752),(448,775),(470,798),(500,800),(560,790),(600,790),(700,740),(700,600),(560,600),(505,640),(500,672)])
# petals that hang over the jug: olive (F) or darker and browner than its glaze (N)
q=cv2.GaussianBlur(lab,(0,0),1.8);pet=np.where((xx<470)&((yy<716)|(xx<428)),(q[...,1]<1.2)|(q[...,0]<50),(q[...,1]<1.8)|(q[...,0]<56.5)).astype(np.uint8);pet=cv2.morphologyEx(cv2.morphologyEx(pet,cv2.MORPH_OPEN,cv2.getStructuringElement(2,(5,5))),cv2.MORPH_CLOSE,cv2.getStructuringElement(2,(7,7)));pet|=((yy<700)&(xx<462)).astype(np.uint8)
fg&=~((jugtop>0)&((hang==0)|(pet==0)));fg&=yy<806
sg=P([(262,760),(360,800),(360,840),(262,830)]);fg&=sg==0
fg&=~((yy>540)&(xx<100));fg&=~((yy>795));fg[:,:3]=0
k,l,st,_=cv2.connectedComponentsWithStats(fg.astype(np.uint8),connectivity=4);fg=np.isin(l,[i for i in range(1,k) if st[i,4]>(60 if 0 else 90) and not(st[i,4]<400 and st[i,2]>0 and L[l==i].mean()>69)])
fg=cv2.morphologyEx(fg.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((3,3),np.uint8))
HEAD=[ # polygon of each whole head, in order: the later one lies in front
 ('A',[(362,0),(552,0),(556,120),(530,170),(500,204),(420,206),(372,150),(352,120)]),
 ('B',[(176,205),(180,130),(230,88),(262,62),(345,62),(362,130),(358,200),(330,215),(275,205),(252,250),(250,278),(205,250)]),
 ('C',[(252,250),(262,215),(300,200),(350,205),(392,222),(414,232),(405,262),(378,288),(400,298),(392,320),(376,345),(352,368),(300,350),(262,305)]),
 ('G',[(655,235),(700,222),(783,222),(783,372),(705,364),(662,350),(645,318),(640,290)]),
 ('E',[(398,470),(430,445),(470,432),(520,432),(552,458),(575,520),(576,560),(560,610),(515,640),(460,640),(470,590),(478,545),(462,508),(430,482)]),
 ('D',[(300,482),(345,470),(400,470),(432,484),(462,510),(476,550),(468,592),(456,622),(430,612),(390,604),(340,600),(306,604),(292,570),(296,520)]),
 ('F',[(284,640),(290,606),(340,600),(390,604),(430,612),(458,624),(462,650),(452,680),(436,702),(400,712),(345,708),(300,694),(284,668)])]
own=np.zeros((H,W),np.uint8)
for i,(n,p) in enumerate(HEAD): own[(P(p)>0)&(fg>0)]=i+1

# everything else, by hand: which flower does a piece belong to (petals of one flower are one sheet, so that nothing falls apart into scraps)
REST=[('S1',[(444,200),(465,200),(474,264),(454,264)]),('S2',[(350,362),(384,358),(400,480),(348,480)]),('S3',[(583,404),(606,366),(648,336),(672,352),(642,378),(612,408)]),
 ('O',[(165,572),(207,575),(222,588),(252,606),(256,636),(214,642),(216,704),(190,716),(188,600)]),('P2',[(228,714),(256,650),(253,622),(284,618),(290,640),(287,706),(262,712)]),('Q',[(704,360),(752,360),(752,428),(704,428)]),
 ('S4',[(160,318),(182,318),(214,350),(226,378),(214,388),(186,372),(166,346)]),
 ('H',[(0,150),(200,150),(230,310),(180,318),(160,330),(150,400),(0,400)]),
 ('L',[(476,214),(545,150),(600,165),(645,250),(652,345),(652,372),(612,364),(560,406),(592,346),(560,334),(530,330),(506,303),(498,286),(500,250),(478,240)]),
 ('J',[(522,412),(560,372),(720,372),(720,590),(560,590),(552,470)]),
 ('I',[(384,215),(480,215),(500,250),(500,284),(530,328),(600,340),(600,372),(552,405),(520,446),(400,452),(384,400),(384,360),(345,362),(340,340),(384,300)]),
 ('M',[(95,640),(195,640),(195,700),(230,740),(230,810),(95,810)]),
 ('K',[(185,372),(215,310),(275,325),(292,350),(352,352),(352,400),(376,446),(352,472),(332,490),(320,512),(296,508),(272,474),(258,446),(232,428),(205,402)]),
 ('R',[(70,385),(205,400),(232,428),(258,446),(272,474),(296,508),(304,560),(300,618),(210,618),(210,560),(70,520)]),
 ('F',[(262,640),(300,694),(345,708),(400,712),(436,702),(462,650),(478,640),(480,724),(450,760),(270,760)]),
 ('N',[(445,600),(720,600),(720,810),(440,810),(428,750),(478,724)])]
name=[h[0] for h in HEAD]
for n,p in REST:
    if n not in name: name.append(n)
    own[(P(p)>0)&(fg>0)&(own==0)]=name.index(n)+1
left=(fg>0)&(own==0);_,lbl=cv2.distanceTransformWithLabels((own==0).astype(np.uint8),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL);lut=np.zeros(lbl.max()+1,np.uint8);yy_,xx_=np.where(own>0);lut[lbl[yy_,xx_]]=own[yy_,xx_];own[left]=lut[lbl][left];print('without a flower',left.sum())
if 'look' in sys.argv:
    c=rnd.randint(60,255,(len(name)+1,3)).astype(np.uint8);o=(c[own]*.45+s*.55).astype(np.uint8);o[own==0]=s[own==0]//3
    for i,n in enumerate(name): q=np.argwhere(own==i+1).mean(0);cv2.putText(o,n,(int(q[1])-8,int(q[0])),0,.7,(255,255,255),2)
    cv2.imwrite('out/pieces.jpg',cv2.resize(o,None,fx=1.4,fy=1.4)[800:]);sys.exit()
# ---- a sheet per flower. x, y, distance to its edge, and how thick the paint lies (for relief)
up=2;R=[];hp=cv2.GaussianBlur(L,(0,0),1.6)-cv2.GaussianBlur(L,(0,0),9)
for i,n in enumerate(name):
    m=(own==i+1).astype(np.uint8)
    if not m.any():continue
    y,x=np.where(m);x0,x1,y0,y1=max(0,x.min()-6),min(W,x.max()+7),max(0,y.min()-6),min(H,y.max()+7);c=m[y0:y1,x0:x1].astype(np.float32)
    c=np.maximum(c,(cv2.dilate(c,np.ones((3,3)))>0)&(fg[y0:y1,x0:x1]>0));b=(cv2.GaussianBlur(cv2.resize(c.astype(np.float32),None,fx=up,fy=up,interpolation=1),(0,0),1.1)>.5).astype(np.uint8)
    dtt=cv2.distanceTransform(np.pad(b,1),cv2.DIST_L2,5)[1:-1,1:-1]/up;V_,I=[],[];gs=(10 if i<7 else 11)
    cs,hi=cv2.findContours(b,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE)
    for q,h in zip(cs,hi[0]):
        if h[3]>=0 or cv2.contourArea(q)<300:continue # smaller bits would float in the air once somebody walks round
        rings=[q]+[cs[k] for k in range(len(cs)) if hi[0][k][3]>=0 and cs[hi[0][k][3]] is q and cv2.contourArea(cs[k])>220]
        solid=np.zeros_like(b);cv2.drawContours(solid,rings[:1],-1,1,-1);[cv2.drawContours(solid,[k],-1,0,-1) for k in rings[1:]];solid|=0;pts=[]
        for k in rings:
            ap=cv2.approxPolyDP(k,1.0,True)[:,0,:].astype(float)
            for a in range(len(ap)):
                p0,p1=ap[a],ap[(a+1)%len(ap)];t=max(1,int(np.hypot(*(p1-p0))/11));pts+=[p0+(p1-p0)*j/t for j in range(t)]
        gx=np.arange(gs/2,b.shape[1],gs);gy=np.arange(gs/2,b.shape[0],gs*.87);d2=cv2.distanceTransform(np.pad(solid,1),cv2.DIST_L2,5)[1:-1,1:-1]
        for j,v in enumerate(gy):
            for u in gx+(gs/2 if j%2 else 0):
                if u<b.shape[1]-1 and d2[int(v),int(u)]>gs*.45: pts.append((u,v))
        pts=np.array(pts);base=len(V_)
        for t in Delaunay(pts+rnd.rand(*pts.shape)*1e-3).simplices:
            e=pts[t].mean(0)
            if solid[int(e[1]),int(e[0])]:
                p0,p1,p2=pts[t];o=(p1-p0)[0]*(p2-p0)[1]-(p1-p0)[1]*(p2-p0)[0];I.append([base+int(j) for j in (t if o<0 else t[::-1])])
        for p in pts:
            px,py=min(W-1,p[0]/up+x0),min(H-1,p[1]/up+y0);V_.append((px,py,min(60,dtt[min(dtt.shape[0]-1,int(p[1])),min(dtt.shape[1]-1,int(p[0]))]),np.clip(hp[int(py),int(px)],-12,12)+12))
    R.append(dict(n=n,p=base64.b64encode((np.array(V_)*20).round().astype('<u2').tobytes()).decode(),i=base64.b64encode(np.array(I).astype('<u2').tobytes()).decode()));print(n,len(V_),end='  ')
print()
# ---- the paint: outside the bouquet the nearest colour of its edge, so that no pale rim shows from the side
F2=cv2.resize(fg,(im.shape[1],im.shape[0]),interpolation=1)>0;F3=cv2.erode(F2.astype(np.uint8),np.ones((7,7),np.uint8))
def fill(img,ok):
    _,lb=cv2.distanceTransformWithLabels(1-ok,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL);v,u=np.where(ok>0);lt=np.zeros((lb.max()+1,3),np.uint8);lt[lb[v,u]]=img[v,u];return np.where(ok[...,None]>0,img,lt[lb])
pt=fill(im,F3);pt[cv2.dilate(F2.astype(np.uint8),np.ones((61,61),np.uint8))==0]=(60,110,150)
pt=cv2.resize(pt,(3200,4086),interpolation=cv2.INTER_AREA);cv2.imwrite('public/world/sunflowers_paint.webp',pt,[cv2.IMWRITE_WEBP_QUALITY,84])
mk=(cv2.resize(fg.astype(np.float32),(W//3,H//3),interpolation=cv2.INTER_AREA)>.6)
def quilt(src,ok,Wd,Hd,B,ov,tries=70,flat=.65,turn=False):
    lo=cv2.GaussianBlur(src.astype(np.float32)*ok[...,None],(0,0),42)/np.maximum(cv2.GaussianBlur(ok.astype(np.float32),(0,0),42)[...,None],1e-3);mean=src[ok>0].mean(0);src=np.clip(src-(lo-mean)*flat,0,255).astype(np.uint8)
    er=cv2.erode(ok.astype(np.uint8),np.ones((3,3),np.uint8));I=cv2.integral(er);T=B+ov;a,c=src.shape[0]-T,src.shape[1]-T;full=(I[T:T+a,T:T+c]-I[:a,T:T+c]-I[T:T+a,:c]+I[:a,:c])>=T*T*.985;C_=np.argwhere(full);print('places to choose from',len(C_))
    cv=np.zeros((Hd,Wd,3),np.uint8);has=np.zeros((Hd,Wd),np.uint8);sf=cv2.detail_GraphCutSeamFinder('COST_COLOR_GRAD');yg,xg=np.mgrid[0:T,0:T].astype(np.float32);used=[];n=0
    while True:
        open_=cv2.resize(1-has,None,fx=1/16,fy=1/16,interpolation=cv2.INTER_AREA);n+=1
        if open_.max()>.02: cand=np.argwhere(open_>.02);j,i=cand[rnd.randint(len(cand))]*16+8
        elif n<Wd*Hd/(B*B)*3.2: j,i=rnd.randint(Hd),rnd.randint(Wd)
        else:break
        iy=(np.arange(T)+j-T//2)%Hd;ix=(np.arange(T)+i-T//2)%Wd;c0=cv[np.ix_(iy,ix)];h0=has[np.ix_(iy,ix)];best=None
        for t in range(tries):
            y,x=C_[rnd.randint(len(C_))]
            if any(abs(y-u)+abs(x-v)<40 for u,v in used[-10:]):continue
            p=src[y:y+T,x:x+T]
            if rnd.rand()<.5:p=p[:,::-1]
            if rnd.rand()<.4:p=p[::-1]
            if turn and rnd.rand()<.4:p=p.transpose(1,0,2)
            e=np.abs(p[::3,::3].astype(int)-c0[::3,::3]).mean(2)[h0[::3,::3]>0];v=np.sort(e)[:len(e)*2//3].mean() if len(e) else 0
            if best is None or v<best[0]:best=(v,p.copy(),y,x)
        if best is None:continue
        used.append(best[2:]);p=best[1];an=np.arctan2(yg-T/2,xg-T/2);rr=np.hypot(yg-T/2,xg-T/2)/(T/2);ph=rnd.rand(4)*6.28;lim=.80+.09*np.sin(2*an+ph[0])+.07*np.sin(3*an+ph[1])+.05*np.sin(5*an+ph[2]);blob=(rr<lim);core=(rr<lim*.55);new=blob.astype(np.uint8)*255
        if h0.any():
            a_=((h0>0)&~core).astype(np.uint8)*255;b_=blob.astype(np.uint8)*255;o=sf.find([c0.astype(np.float32),p.astype(np.float32)],[(0,0),(0,0)],[cv2.UMat(a_),cv2.UMat(b_)]);new=o[1].get()
            nz=[cv2.resize(rnd.randn(T//14+2,T//14+2).astype(np.float32),(T,T),interpolation=cv2.INTER_CUBIC)*3.5 for _ in(0,1)];new=cv2.remap(new,xg+nz[0],yg+nz[1],1)
        w=cv2.GaussianBlur(new.astype(np.float32)/255,(0,0),1.6)[...,None];w[(h0==0)&blob]=1;w[~blob]=0;cv[np.ix_(iy,ix)]=(c0*(1-w)+p*w).astype(np.uint8);has[np.ix_(iy,ix)]=h0|blob
    return cv2.inpaint(cv,cv2.dilate((cv.max(2)<12).astype(np.uint8),np.ones((5,5),np.uint8)),4,cv2.INPAINT_TELEA)
def ok(boxes):
    m=np.zeros(im.shape[:2],np.uint8)
    for x0,y0,x1,y1 in boxes: m[int(y0*K):int(y1*K),int(x0*K):int(x1*K)]=1
    return m
FAR=cv2.dilate(F2.astype(np.uint8),np.ones((31,31),np.uint8))==0
if 'tex' in sys.argv and 'keep' not in sys.argv or not os.path.exists('public/world/sunflowers_wall.webp'):
    w=quilt(im,ok([(40,14,330,150),(560,14,755,215)])&FAR,4096,2048,230,130,flat=.85);w=np.clip((w.astype(np.float32)-w.mean((0,1)))*1.3+w.mean((0,1))+[4,4,4],0,255).astype(np.uint8);cv2.imwrite('public/world/sunflowers_wall.webp',w,[cv2.IMWRITE_WEBP_QUALITY,80])
    w=quilt(im,ok([(12,828,262,988),(560,840,770,988)]),4096,2048,190,120,flat=.8);w=np.clip((w.astype(np.float32)-w.mean((0,1)))*1.3+w.mean((0,1)),0,255).astype(np.uint8);cv2.imwrite('public/world/sunflowers_table.webp',w,[cv2.IMWRITE_WEBP_QUALITY,80])
    e7=cv2.resize(cv2.erode(((own>0)&(own<8)).astype(np.uint8),np.ones((21,21),np.uint8)),(im.shape[1],im.shape[0]),interpolation=0)
    for x,y,rx,ry in[(268,180,24,24),(490,122,24,20),(322,285,34,34),(385,583,42,32),(484,526,30,38),(376,655,30,18),(722,318,34,18)]: cv2.ellipse(e7,(int(x*K),int(y*K)),(int(rx*K),int(ry*K)),0,0,360,0,-1)
    w=quilt(im,e7,1024,1024,120,70,flat=.75,turn=True);cv2.imwrite('public/world/sunflowers_head.webp',w,[cv2.IMWRITE_WEBP_QUALITY,82])
# the wall right behind the bouquet is his own; what the flowers hide is filled from the joined wall, and it runs over into that without an edge
# same numbers as in src/worlds/sunflowers.js: wall 3.1 m away, the joined wall is SW metres wide and starts at X0
SW,X0,UW=1.744,-2.7,3.1/1630.;WW,HW=2200,2264;px=(np.arange(WW)+.5)/WW*783;py=(np.arange(HW)+.5)/HW*806;PX,PY=np.meshgrid(px,py);mx=(PX-391.5)*UW;my=1.24+(412-PY)*UW
q_=cv2.imread('public/world/sunflowers_wall.webp');u_=((mx-X0)/SW+.12)%1*4096;v_=(1-(my/SW*2)%1)*2048;jw=cv2.remap(cv2.copyMakeBorder(q_,2,2,2,2,cv2.BORDER_WRAP),(u_+1.5).astype(np.float32),(v_+1.5).astype(np.float32),1).astype(np.float32)*[1.03,1.035,1.03]
real=cv2.remap(im,(PX*K).astype(np.float32),(PY*K).astype(np.float32),cv2.INTER_AREA).astype(np.float32);free=cv2.remap((~FAR).astype(np.uint8),(PX*K).astype(np.float32),(PY*K).astype(np.float32),0)==0
free&=PY<800;stray=cv2.GaussianBlur(cv2.cvtColor(real.astype(np.float32)/255,cv2.COLOR_BGR2LAB),(0,0),2);stray=cv2.dilate(((stray[...,0]<67)|(stray[...,1]>4)|(stray[...,1]<-14)).astype(np.uint8),np.ones((25,25),np.uint8))>0;free&=~stray # thin petal tips that are not in the mask
free&=cv2.remap(cv2.dilate(cv2.resize(P([(255,690),(300,625),(505,625),(552,770),(552,815),(520,880),(300,880),(255,790)]),(im.shape[1],im.shape[0]),interpolation=0),np.ones((31,31),np.uint8)),(PX*K).astype(np.float32),(PY*K).astype(np.float32),0)==0 # the vase
nz=sum(cv2.resize(rnd.randn(HW//k,WW//k).astype(np.float32),(WW,HW),interpolation=cv2.INTER_CUBIC)*a for k,a in((90,16),(28,7)))
raw=np.minimum(np.minimum(PX,783-PX),PY);rim=np.minimum(np.minimum(PX,783-PX),PY+14)+nz;dd=cv2.distanceTransform(free.astype(np.uint8),cv2.DIST_L2,5)*783/WW;w_=np.clip((rim-26)/9,0,1)*np.clip((np.minimum(dd,dd+nz*.35)-3)/4,0,1)*(dd>3);w_[(PX<4)|(PX>779)|(PY<2)]=0
# the hidden part takes the light and dark of the wall round it, so that no shape of the bouquet stays on the wall
ok_=(w_>.9).astype(np.float32);low=lambda i,k:cv2.GaussianBlur(i,(0,0),k);sm=lambda a:cv2.resize(a,None,fx=.125,fy=.125,interpolation=cv2.INTER_AREA);bk=lambda a:cv2.resize(a,(WW,HW),interpolation=cv2.INTER_CUBIC);o8=sm(ok_);dif=bk(low(sm((real-jw)*ok_[...,None]),16)/np.maximum(low(o8,16),.03)[...,None]);edge_=np.clip(raw/150,0,1)[...,None];edge_=edge_*edge_*(3-2*edge_)*.6
out=(jw+dif*edge_*.9)*(1-w_[...,None])+(real*edge_+(real-dif*.9)*(1-edge_))*w_[...,None];cv2.imwrite('public/world/sunflowers_behind.webp',np.clip(out,0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,80])
# the vase, unrolled: his own front, the sides and the back joined from the same glaze and clay, his blue line running on. Same eye, lens and profile as in src/worlds/sunflowers.js
D0,F_,HZ,CX,JX,EH=1.5,1630.,412.,391.5,405.,.4875;U=D0/F_
PRO=np.array([[942,60],[936,72],[915,85],[890,102],[860,117],[830,130],[800,138],[775,140.5],[750,139],[725,131],[705,116],[690,102],[672,94],[652,90],[640,91],[630,92]],float)
WJ,HJ=2048,768;ang=(np.arange(WJ)+.5)/WJ*2*np.pi-np.pi;hh=(np.arange(HJ)+.5)/HJ*(942-630);yh=630+hh;rad=np.interp(yh,PRO[::-1,0],PRO[::-1,1])
def spot(a,y): # place in the painting of the point at angle a and height y
    r=np.interp(y,PRO[::-1,0],PRO[::-1,1])*U;x=(JX-CX)*U+np.sin(a)*r;d=D0-np.cos(a)*r;h=(942-y)*U-EH;return CX+x/d*F_,HZ-h/d*F_
A_,Y_=np.meshgrid(ang,yh);sx,sy=spot(A_,Y_);cov=cv2.dilate(F2.astype(np.uint8),np.ones((21,21),np.uint8));front=cv2.remap(im,(sx*K).astype(np.float32),(sy*K).astype(np.float32),cv2.INTER_AREA);hidden=cv2.remap(cov,(sx*K).astype(np.float32),(sy*K).astype(np.float32),0)>0
gl=quilt(im,ok([(305,752,390,792),(432,790,500,822),(355,756,396,826)])&FAR,WJ,HJ,90,50,flat=.5);cl=quilt(im,ok([(335,866,480,930),(350,856,480,940)]),WJ,HJ,150,80,flat=.6)
# where the glaze ends: his blue line, read off in front and running on at the same height
band=808+5*np.sin(ang*3+1)+3*np.sin(ang*7);side=np.where((yh[:,None]<band[None])[...,None],gl,cl)
ln=np.abs(yh[:,None]-band[None])<(2.6+1.2*np.sin(ang*23))[None];gap=(np.sin(ang*9+.6)+.5*np.sin(ang*21))>-.75;bl=np.array([140,98,38]);nz=cv2.resize(rnd.randn(HJ//3,WJ//9).astype(np.float32),(WJ,HJ))[...,None]*14;side=np.where((ln&gap[None])[...,None],np.clip(bl+nz,0,255),side)
deg=np.degrees(A_);wt=np.where(deg<0,np.clip((79+deg)/6,0,1),np.clip((74-deg)/8,0,1));wt=wt*(1-cv2.GaussianBlur(hidden.astype(np.float32),(0,0),5)).clip(0,1);wt=np.where(hidden,0,wt);qf=cv2.cvtColor(cv2.GaussianBlur(front,(0,0),3).astype(np.float32)/255,cv2.COLOR_BGR2LAB);low=(Y_>band[None]-2)&(np.abs(deg)>50);dirt=low&(((qf[...,1]>4)&(qf[...,2]>5))|((qf[...,0]<62)&(qf[...,2]>5)));dirt=cv2.dilate(dirt.astype(np.uint8),np.ones((17,17),np.uint8))>0;wt=np.where(dirt,0,wt) # his brown contour stays out: the edge of the vase gets it from every side
wt=cv2.GaussianBlur(wt.astype(np.float32),(0,0),2.5)[...,None]
out=(front*wt+side*(1-wt)).astype(np.uint8);cv2.imwrite('public/world/sunflowers_jug.webp',out,[cv2.IMWRITE_WEBP_QUALITY,84])
# the far edge of the table: his blue line without the bits of wall next to it
y0,y1=int(796*K),int(838*K);e=im[y0:y1].copy();q=cv2.cvtColor(cv2.GaussianBlur(e,(0,0),2).astype(np.float32)/255,cv2.COLOR_BGR2LAB);blue=cv2.dilate((q[...,2]<8).astype(np.uint8),np.ones((9,9),np.uint8));tb_=cv2.imread('public/world/sunflowers_table.webp')[:y1-y0,:e.shape[1]]
b3=cv2.GaussianBlur(blue.astype(np.float32),(0,0),2)[...,None];e=(e*b3+tb_*(1-b3)).astype(np.uint8);cv2.imwrite('public/world/sunflowers_edge.webp',cv2.resize(e,(2048,e.shape[0]*2048//e.shape[1]),interpolation=3),[cv2.IMWRITE_WEBP_QUALITY,84])
# the paintings that go with it
cv2.imwrite('public/paintings/sunflowers.jpg',cv2.resize(im,(1566,2000),interpolation=3),[1,88]);cv2.imwrite('public/world/harvest.webp',cv2.resize(cv2.imread('ref/harvest.png')[6:-6,6:-20],(1800,1380),interpolation=3),[cv2.IMWRITE_WEBP_QUALITY,80]);cv2.imwrite('public/world/munich.webp',cv2.resize(cv2.imread('ref/munich.png'),(900,1180),interpolation=3),[cv2.IMWRITE_WEBP_QUALITY,80])
for f_ in('sunflowers_paint','sunflowers_wall','sunflowers_table','sunflowers_head','sunflowers_jug','sunflowers_edge','sunflowers_behind','harvest','munich'):print(f_,os.path.getsize(f'public/world/{f_}.webp')//1024,'kB')
open('src/worlds/stage_sunflowers.js','w').write('// made by tools/stage_sunflowers.py: a sheet for every flower, leaf and stem of the bouquet\nexport default '+json.dumps(dict(r=R,mw=W//3,mh=H//3,mask=base64.b64encode(np.packbits(mk.ravel(),bitorder='little').tobytes()).decode()),separators=(',',':'))+'\n')
print(os.path.getsize('src/worlds/stage_sunflowers.js')//1024,'kB of sheets')
