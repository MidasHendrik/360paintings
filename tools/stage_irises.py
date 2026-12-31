"""Irises (1890) taken apart. Units: 1000 = height of the painting.
 python3 tools/stage_irises.py            ref/irises.png: The Met's own scan (4000 x 3172, CC0), cropped to the paint
 - the bouquet is cut along the painter's own dark contours into some 380 pieces (watershed, then joining what has no line in between)
 - every piece becomes a small mesh. Blue pieces belong to a flower (FL: heart, radius, how far in front of the jug), green ones to a leaf
 - wall, table and jug: larger surfaces joined from his own paint"""
import cv2,json,base64,os,numpy as np
from scipy.spatial import Delaunay
from skimage.segmentation import watershed
from skimage.morphology import h_maxima
from skimage.measure import label,regionprops
im=cv2.imread('ref/irises.png');K=im.shape[0]/1000;rnd=np.random.RandomState(5)
cv2.imwrite('public/paintings/irises.jpg',cv2.resize(im,(2000,round(2000*im.shape[0]/im.shape[1])),interpolation=cv2.INTER_AREA),[1,88])
s=cv2.resize(im,(1267,1000),interpolation=cv2.INTER_AREA);H,W=s.shape[:2]
lab=cv2.cvtColor(cv2.GaussianBlur(s,(0,0),.9).astype(np.float32)/255,cv2.COLOR_BGR2LAB);L,A,B=[lab[...,i] for i in range(3)];C=np.hypot(A,B);hue=np.degrees(np.arctan2(B,A))
wall=((L>70)&(C<13))|((L>56)&(C<21)&(hue>40)&(hue<100))
wall=cv2.morphologyEx(wall.astype(np.uint8),cv2.MORPH_OPEN,cv2.getStructuringElement(2,(7,7)))
P=lambda p:cv2.fillPoly(np.zeros((H,W),np.uint8),[np.array(p,np.int32)],1)
yy,xx=np.mgrid[:H,:W]
jug=P([(500,700),(520,712),(560,712),(600,695),(640,690),(652,700),(640,745),(612,760),(606,800),(620,830),(645,830),(645,868),(700,890),(740,880),(700,940),(690,1000),(480,1000),(470,860),(480,790),(512,745)])|P([(440,640),(465,612),(478,616),(500,650),(520,700),(512,750),(480,800),(478,870),(450,850),(448,720)])
fl=P([(612,770),(604,808),(640,826),(652,862),(690,872),(690,890),(735,898),(748,880),(776,874),(800,820),(800,700),(640,700)])
table=((yy>858)&(fl==0))|((yy>872)&(xx>745))
bg=((wall>0)|(table))
k,l,st,_=cv2.connectedComponentsWithStats(bg.astype(np.uint8),connectivity=4);bg=np.isin(l,[i for i in range(1,k) if st[i,4]>110])
fg=~bg&~((jug>0)&(fl==0))
sig=P([(880,775),(960,775),(960,850),(860,850)])|P([(338,206),(354,206),(378,250),(352,256)])
fg&=sig==0;fg&=~((yy>862)&(A<-14))
k,l,st,_=cv2.connectedComponentsWithStats(fg.astype(np.uint8),connectivity=4);fg=np.isin(l,[i for i in range(1,k) if st[i,4]>500]);fg=cv2.morphologyEx(fg.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((3,3),np.uint8))
# petals: basins between dark lines
g=cv2.GaussianBlur(L,(0,0),2.4);
lb2=cv2.GaussianBlur(lab,(0,0),2.2);edge=sum(np.hypot(cv2.Sobel(lb2[...,i],5,1,0),cv2.Sobel(lb2[...,i],5,0,1))*w for i,w in((0,.5),(1,1.),(2,1.)))
f=-g+edge*1.3;f[fg==0]=99
mk=label(h_maxima(-f,3.2)&(fg>0));ws=watershed(f,mk,mask=fg>0)
# join: neighbours without a dark line between them and of like colour
def merge(ws,minarea):
    while True:
        rp=regionprops(ws);mean={r.label:lb2[ws==r.label].mean(0) for r in rp};area={r.label:r.area for r in rp}
        D={}
        for a,b,q in((ws[:,:-1],ws[:,1:],np.minimum(g[:,:-1],g[:,1:])),(ws[:-1],ws[1:],np.minimum(g[:-1],g[1:]))):
            m=(a!=b)&(a>0)&(b>0)
            for i,j,v in zip(a[m],b[m],q[m]): D.setdefault((min(i,j),max(i,j)),[]).append(v)
        best=[]
        for (i,j),v in D.items():
            if len(v)<4:continue
            dc=np.linalg.norm((mean[i]-mean[j])*[.5,1,1]);dip=min(mean[i][0],mean[j][0])-np.mean(v);sm=min(area[i],area[j]);cost=dc+max(0,dip)*1.3-(14 if sm<minarea else 0)-min(4,len(v)/8)
            if cost<5 and area[i]+area[j]<5200:best.append((cost,i,j))
        if not best:break
        best.sort();used=set();n=0
        for c,i,j in best:
            if i in used or j in used:continue
            ws[ws==j]=i;used|={i,j};n+=1
    return ws
ws=merge(ws,160);rp=regionprops(ws)
for r in rp:
    if r.area<40: ws[ws==r.label]=0
ws=label(ws>0,connectivity=1)*0+ws
print('regions',len(np.unique(ws))-1);np.savez_compressed('out/ir_parts.npz',ws=ws,fg=fg,lab=lab)

# heart x, y, radius, metres in front of the axis of the jug
FL=[(400,148,88,.02),(503,145,48,.012),(95,345,75,.03),(200,290,70,-.05),(290,458,98,.11),(140,420,58,.05),(42,528,62,.09),(120,535,52,.10),(240,575,52,.08),(352,595,62,.12),(385,432,48,.03),(330,372,38,-.01),(655,262,82,-.04),(560,300,55,0),(558,362,80,.07),(640,385,70,.09),(655,462,62,.13),(600,522,64,.13),(665,535,48,.15),(742,432,64,.13),(835,290,74,-.06),(805,368,66,.02),(890,380,84,.05),(862,440,74,.10),(872,522,62,.11),(1085,365,90,-.02),(690,590,60,.17),(692,660,66,.18),(765,600,44,.14),(822,648,44,.13),(948,620,84,.09),(870,725,78,.13),(748,718,58,.17),(684,755,68,.21),(722,835,74,.22),(636,790,44,.17)]
M=(585,700);R=[];up=2
ang=lambda x,y:np.arctan2(M[1]-y,x-M[0])
for r in regionprops(ws):
    m=(ws==r.label).astype(np.uint8);y0,x0,y1,x1=r.bbox;y0=max(0,y0-6);x0=max(0,x0-6);y1=min(H,y1+6);x1=min(W,x1+6);c=cv2.dilate(m[y0:y1,x0:x1],cv2.getStructuringElement(2,(5,5)))&(fg[y0:y1,x0:x1]>0);c=c.astype(np.float32)
    b=cv2.GaussianBlur(cv2.resize(c,None,fx=up,fy=up,interpolation=1),(0,0),1.5);cs=[q for q in cv2.findContours((b>.5).astype(np.uint8),0,cv2.CHAIN_APPROX_NONE)[0] if cv2.contourArea(q)>60]
    if not cs:continue
    dt=cv2.distanceTransform(np.pad((b>.5).astype(np.uint8),1),cv2.DIST_L2,5)[1:-1,1:-1]/up;A,B_=lab[...,1][m>0].mean(),lab[...,2][m>0].mean();L_=lab[...,0][m>0].mean();green=A<-5 and B_>-9 or (B_>8);cy,cx=r.centroid
    d=[np.hypot(cx-f[0],cy-f[1])/f[2] for f in FL];k=int(np.argmin(d));fl_=-1 if (green and d[k]>.45) or d[k]>(1.12 if cx>1090 else 1.3) or (r.area<300 and d[k]>.95) else k
    P_,I=[],[]
    for q in cs:
        q=q[:,0,:].astype(np.float64);n=len(q);st=max(6,int(10 if r.area>300 else 7));ap=cv2.approxPolyDP(q.astype(np.float32).reshape(-1,1,2),1.1,True)[:,0,:];poly=[]
        for i in range(len(ap)):
            a,b2=ap[i],ap[(i+1)%len(ap)];l=np.hypot(*(b2-a));t=max(1,int(l/15));poly+= [a+(b2-a)*j/t for j in range(t)]
        poly=np.array(poly);g=15 if r.area>900 else 11;xs=np.arange(poly[:,0].min()+g/2,poly[:,0].max(),g);ys=np.arange(poly[:,1].min()+g/2,poly[:,1].max(),g);G=np.array([(x+(g/2 if j%2 else 0),y) for j,y in enumerate(ys) for x in xs]).reshape(-1,2);G=np.array([p for p in G if cv2.pointPolygonTest(poly.astype(np.float32).reshape(-1,1,2),(float(p[0]),float(p[1])),True)>g*.42]).reshape(-1,2);pts=np.vstack([poly,G])
        if len(pts)<4:continue
        for t in Delaunay(pts+rnd.rand(*pts.shape)*1e-3).simplices:
            e=pts[t].mean(0)
            if cv2.pointPolygonTest(poly.astype(np.float32).reshape(-1,1,2),(float(e[0]),float(e[1])),False)>0:
                a,b2,c3=pts[t];s_=(b2-a)[0]*(c3-a)[1]-(b2-a)[1]*(c3-a)[0];I.append([len(P_)+int(j) for j in (t if s_<0 else t[::-1])])
        P_+=[(p[0]/up+x0,p[1]/up+y0,min(dt[min(dt.shape[0]-1,int(p[1])),min(dt.shape[1]-1,int(p[0]))],40)) for p in pts]
    if len(I)<2:continue
    # leaf pieces: does the depth follow the place around the mouth of the jug (continuous along a leaf)?
    R.append(dict(f=fl_,g=int(green),a=int(r.area),c=[round(cx,1),round(cy,1)],l=round(float(L_)),p=base64.b64encode((np.array(P_)*20).round().astype('<u2').tobytes()).decode(),i=base64.b64encode(np.array(I).astype('<u2').tobytes()).decode()))
nv=sum(len(r['p'])*3//4//6 for r in R);print('pieces',len(R),'in flowers',sum(r['f']>=0 for r in R),'points',nv)
# the paint for the pieces: outside the bouquet the nearest colour of its edge, so that no pale rim shows from the side
F2=cv2.resize(fg,(im.shape[1],im.shape[0]),interpolation=1)>0;F3=cv2.erode(F2.astype(np.uint8),np.ones((5,5),np.uint8))
_,lb=cv2.distanceTransformWithLabels(1-F3,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL);ys,xs=np.where(F3>0);lut=np.zeros((lb.max()+1,3),np.uint8);lut[lb[ys,xs]]=im[ys,xs];near=lut[lb];pt=np.where(F3[...,None]>0,im,near);far=cv2.dilate(F2.astype(np.uint8),np.ones((41,41),np.uint8))==0;pt[far]=(110,95,70)
cv2.imwrite('public/world/irises_paint.webp',pt,[cv2.IMWRITE_WEBP_QUALITY,84])
# small mask of the bouquet, to know what is hidden behind it
mk=cv2.resize(fg,(159,125),interpolation=cv2.INTER_AREA)
def quilt(src,ok,Wd,Hd,B,ov,tries=70,flat=.65,flip=True):
    lo=cv2.GaussianBlur(src.astype(np.float32)*ok[...,None],(0,0),42)/np.maximum(cv2.GaussianBlur(ok.astype(np.float32),(0,0),42)[...,None],1e-3);mean=src[ok>0].mean(0);src=np.clip(src-(lo-mean)*flat,0,255).astype(np.uint8)
    er=cv2.erode(ok.astype(np.uint8),np.ones((3,3),np.uint8));I=cv2.integral(er);T=B+ov;yy_,xx_=np.mgrid[0:src.shape[0]-T,0:src.shape[1]-T];full=(I[T:,T:][:yy_.shape[0],:yy_.shape[1]]-I[:-T,T:][:yy_.shape[0],:yy_.shape[1]]-I[T:,:-T][:yy_.shape[0],:yy_.shape[1]]+I[:-T,:-T][:yy_.shape[0],:yy_.shape[1]])>=T*T*.999;C=np.argwhere(full);print('places to choose from',len(C))
    # loose patches with a ragged edge at arbitrary places, not a grid: a grid stays visible
    cv=np.zeros((Hd,Wd,3),np.uint8);has=np.zeros((Hd,Wd),np.uint8);sf=cv2.detail_GraphCutSeamFinder('COST_COLOR_GRAD');yg,xg=np.mgrid[0:T,0:T].astype(np.float32);used=[];n=0
    while True:
        open_=cv2.resize(1-has,None,fx=1/16,fy=1/16,interpolation=cv2.INTER_AREA);n+=1
        if open_.max()>.02: cand=np.argwhere(open_>.02);j,i=cand[rnd.randint(len(cand))]*16+8
        elif n<Wd*Hd/(B*B)*3.2: j,i=rnd.randint(Hd),rnd.randint(Wd)
        else:break
        iy=(np.arange(T)+j-T//2)%Hd;ix=(np.arange(T)+i-T//2)%Wd;c0=cv[np.ix_(iy,ix)];h0=has[np.ix_(iy,ix)];best=None
        for t in range(tries):
            y,x=C[rnd.randint(len(C))]
            if any(abs(y-u)+abs(x-v)<40 for u,v in used[-14:]):continue
            p=src[y:y+T,x:x+T]
            if flip and rnd.rand()<.5:p=p[:,::-1]
            if flip and rnd.rand()<.4:p=p[::-1]
            e=np.abs(p[::3,::3].astype(int)-c0[::3,::3]).mean(2)[h0[::3,::3]>0];v=np.sort(e)[:len(e)*2//3].mean() if len(e) else 0
            if best is None or v<best[0]:best=(v,p.copy(),y,x)
        if best is None:continue
        used.append(best[2:]);p=best[1];an=np.arctan2(yg-T/2,xg-T/2);rr=np.hypot(yg-T/2,xg-T/2)/(T/2);ph=rnd.rand(4)*6.28;lim=.80+.09*np.sin(2*an+ph[0])+.07*np.sin(3*an+ph[1])+.05*np.sin(5*an+ph[2]);blob=(rr<lim);core=(rr<lim*.55)
        new=blob.astype(np.uint8)*255
        if h0.any():
            a_=((h0>0)&~core).astype(np.uint8)*255;b_=blob.astype(np.uint8)*255;o=sf.find([c0.astype(np.float32),p.astype(np.float32)],[(0,0),(0,0)],[cv2.UMat(a_),cv2.UMat(b_)]);new=o[1].get()
            nz=[cv2.resize(rnd.randn(T//14+2,T//14+2).astype(np.float32),(T,T),interpolation=cv2.INTER_CUBIC)*3.5 for _ in(0,1)];new=cv2.remap(new,xg+nz[0],yg+nz[1],1)
        w=cv2.GaussianBlur(new.astype(np.float32)/255,(0,0),1.6)[...,None];w[(h0==0)&blob]=1;w[~blob]=0;cv[np.ix_(iy,ix)]=(c0*(1-w)+p*w).astype(np.uint8);has[np.ix_(iy,ix)]=h0|blob
    return cv2.inpaint(cv,cv2.dilate((cv.max(2)<12).astype(np.uint8),np.ones((5,5),np.uint8)),4,cv2.INPAINT_TELEA)
def ok(boxes): 
    m=np.zeros(im.shape[:2],np.uint8)
    for x0,y0,x1,y1 in boxes: m[int(y0*K):int(y1*K),int(x0*K):int(x1*K)]=1
    return m
wl=ok([(14,12,1252,190),(14,600,300,850),(780,820,1250,850),(960,720,1100,850),(1130,480,1250,640),(14,12,320,220),(700,12,1252,210),(14,12,40,470),(14,640,430,850)]);wl&=cv2.dilate(F2.astype(np.uint8),np.ones((25,25),np.uint8))==0
w=quilt(im,wl,2816,1408,190,120,flat=.8);cv2.imwrite('public/world/irises_wall.webp',w,[cv2.IMWRITE_WEBP_QUALITY,80])
tb=ok([(16,872,470,990),(780,876,1250,975)]);w=quilt(im,tb,2048,1024,130,110,flat=.72);cv2.imwrite('public/world/irises_table.webp',w,[cv2.IMWRITE_WEBP_QUALITY,80])
jg=ok([(530,775,600,925),(515,800,640,925),(560,725,612,925)]);w=quilt(im,jg,1024,512,70,60,flat=.6);cv2.imwrite('public/world/irises_jug.webp',w,[cv2.IMWRITE_WEBP_QUALITY,82])
for f in('paint','wall','table','jug'):print(f,os.path.getsize(f'public/world/irises_{f}.webp')//1024,'kB')
json.dump(dict(fl=FL,r=R,mask=base64.b64encode(np.packbits(mk.ravel(),bitorder='little').tobytes()).decode()),open('out/ir.json','w'))
open('src/worlds/stage_irises.js','w').write('// made by tools/stage_irises.py: the bouquet cut along its own contours into pieces, and the flowers they belong to\nexport default '+json.dumps(dict(fl=FL,r=R,mask=base64.b64encode(np.packbits(mk.ravel(),bitorder='little').tobytes()).decode()),separators=(',',':'))+'\n')
print(os.path.getsize('src/worlds/stage_irises.js')//1024,'kB of pieces')
