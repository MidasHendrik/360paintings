"""Wheatfield with Crows taken apart. Units: points of the picture, 1904 x 908.
 python3 tools/stage_crows.py picture birds clean sky colours      (or all)
 ref/crows.png: Van Gogh Museum photo (public domain), colours set to the museum's darker reproduction.
 - picture  the painting for the gallery, edges of bare canvas cut off
 - birds    every crow: place, wings, tilt. src/worlds/stage_crows.js
 - clean    the painting without crows (they fly by themselves): each one covered with a fitting piece of his own sky or wheat. out/crows_clean.png, public/world/crows_ink.webp
 - sky      his dark sky all the way round, from pieces of his own, joined along the paint; and the directions of his strokes
 - atlas    the ground of three paintings under each other, for the colours of the fields: this one, Wheatfield under Thunderclouds (west) and The Church at Auvers (south). public/world/crows_ink.webp
 - church   his church, for the building in the south. public/world/crows_church.webp
 - colours  eight colours per material"""
import sys,os,json,heapq,cv2,numpy as np
go=sys.argv[1:] or ['all'];on=lambda k:k in go or 'all' in go;rnd=np.random.RandomState(int(os.environ.get('SEED',5)))
W,H=1904,908;F=1360*.908;HZ=366.;CX=W/2;E=1.6          # focal length, horizon, middle, eye (m)
lab=lambda i:cv2.cvtColor(i.astype(np.float32)/255,cv2.COLOR_BGR2LAB)
im=cv2.imread('ref/crows.png')[6:914,8:1912]
if on('picture'):cv2.imwrite('public/paintings/crows.jpg',im,[1,90]);print('picture',im.shape,os.path.getsize('public/paintings/crows.jpg')//1024,'kB')
# crows, in points of the whole photo (1920 x 920): middle, width
B=[(1795,83,76),(1773,131,30),(1860,133,32),(1778,150,30),(1815,157,40),(1868,156,34),(1620,177,36),(1690,177,46),(1727,186,42),(1782,195,26),(1820,183,28),(1660,212,46),(1708,212,40),(1790,212,30),(1822,217,42),(1858,212,36),(1757,229,36),(1797,236,28),(1835,234,26),(1865,238,28),(1615,238,36),(1535,215,78),(1677,252,38),(1730,270,38),(1383,249,82),(1298,267,96),(1562,269,118),(1258,304,68),(1365,308,68),(1430,300,50),(1530,307,50),(1490,337,48),(1568,336,34),(1527,356,42),(1180,345,92),(1277,348,70),(1412,354,70),(1219,371,72),(514,279,124),(692,318,36),(862,325,118),(992,363,84),(745,392,98),(908,427,118),(600,461,158),(1323,464,134),(1418,408,98)]
B=[(x-8,y-6,w) for x,y,w in B]
L=lab(im);loc=cv2.cvtColor(cv2.medianBlur(im,61).astype(np.float32)/255,cv2.COLOR_BGR2LAB)
def bird_masks():
    M=[]
    for x,y,w in B:
        r=w*.5+7;rh=max(13,w*.27);x0,x1,y0,y1=[int(v) for v in(max(0,x-r),min(W,x+r),max(0,y-rh),min(H,y+rh))];p=L[y0:y1,x0:x1];g=cv2.GaussianBlur(p,(0,0),.7)
        k=np.median(p[...,0]);t=min(k-9,26 if y<330 else 30) if w>40 else k-7;m=((g[...,0]<t)&(np.abs(g[...,2])<(26 if y<330 else 24))).astype(np.uint8)
        n,l,s,c=cv2.connectedComponentsWithStats(m);keep=np.zeros_like(m)
        for i in range(1,n):
            if s[i,4]>=max(6,.0016*w*w) and abs(c[i,0]+x0-x)<w*.56 and abs(c[i,1]+y0-y)<rh*.86:keep|=(l==i).astype(np.uint8)
        q=np.zeros((H,W),np.uint8);q[y0:y1,x0:x1]=keep;M.append(q)
    return M
if on('birds') or on('clean'):
    M=bird_masks();v=im.copy()
    for m in M:cv2.drawContours(v,cv2.findContours(m,0,2)[0],-1,(0,0,255),1)
    cv2.imwrite('out/crows_masks.jpg',v[:480])
if on('birds'):
    out=[]
    for (x,y,w),m in zip(B,M):
        ys,xs=np.where(m)
        if len(xs)<8 or xs.max()-xs.min()<11:out.append([int(x),int(y),int(w*.8),0.1,-.07,-.2,-.07]);continue   # hardly to be seen: a small open V
        x0,x1=xs.min(),xs.max();mid=lambda a,b:ys[(xs>=x0+a*(x1-x0))&(xs<=x0+b*(x1-x0))];f=lambda a,b:float(np.mean(mid(a,b))) if len(mid(a,b)) else float(ys.mean())
        pts=[f(0,.12),f(.2,.34),f(.43,.6),f(.66,.8),f(.88,1)];tilt=np.arctan2(pts[4]-pts[0],x1-x0);base=[pts[0]+(pts[4]-pts[0])*t for t in(.06,.27,.515,.73,.94)];rel=[round((b-p)/(x1-x0),3) for p,b in zip(pts,base)]  # height above the line through both tips
        out.append([int((x0+x1)/2),int(round(float(ys.mean()))),int(x1-x0),round(float(tilt),3)]+rel[1:4])
    out=[[float(round(float(v),3)) for v in o] for o in out];json.dump(out,open('out/crows_birds.json','w'));print(len(out),'crows')

if on('clean'):
    # a little wider for the faint ones, and a dark shine round every crow
    U=np.zeros((H,W),np.uint8)
    for (x,y,w),m in zip(B,M):
        if m.sum()<40 or w<30:x0,x1,y0,y1=int(max(0,x-w*.6)),int(min(W,x+w*.6)),int(y-w*.35),int(y+w*.35);p=cv2.GaussianBlur(L[y0:y1,x0:x1,0],(0,0),.8);m=m.copy();m[y0:y1,x0:x1]|=(p<np.median(p)-4).astype(np.uint8)
        U|=cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9) if w>60 else (7,7)))
    U[262:306,436:496]|=(cv2.GaussianBlur(L[262:306,436:496,0],(0,0),.8)<52).astype(np.uint8);U=cv2.morphologyEx(U,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8));o=im.copy();n,l,st,c=cv2.connectedComponentsWithStats(U);f=im.astype(np.float32)
    for i in sorted(range(1,n),key=lambda i:-st[i,4]):
        x,y,w,h=st[i,:4];g=7;x0,y0,x1,y1=max(0,x-g),max(0,y-g),min(W,x+w+g),min(H,y+h+g);m=(l[y0:y1,x0:x1]==i);ring=~(U[y0:y1,x0:x1]>0);T=o[y0:y1,x0:x1].astype(np.float32);best=None
        for t in range(1400):
            r=min(1,.15+t/900);dx=int(rnd.uniform(-1,1)*(40+300*r));dy=int(rnd.uniform(-1,1)*(8+46*r)*(1 if y<330 else .8));a,b=x0+dx,y0+dy
            if a<2 or b<2 or a+x1-x0>W-2 or b+y1-y0>H-2 or (U[b:b+y1-y0,a:a+x1-x0][m]>0).any():continue
            S_=o[b:b+y1-y0,a:a+x1-x0].astype(np.float32);e=((S_-T)[ring]**2).mean()+.02*(dx*dx+dy*dy)**.5
            if best is None or e<best[0]:best=(e,S_)
        if best is None:print('no piece',x,y);continue
        S_=best[1];d=(T-S_);k=cv2.GaussianBlur((ring).astype(np.float32),(0,0),9)+1e-4;lo=np.dstack([cv2.GaussianBlur(d[...,q]*ring,(0,0),9) for q in range(3)])/k[...,None];a=cv2.GaussianBlur(m.astype(np.float32),(0,0),1.1)[...,None];a=np.clip(a*1.5,0,1);o[y0:y1,x0:x1]=np.clip(T*(1-a)+(S_+lo*.8)*a,0,255).astype(np.uint8)
    cv2.imwrite('out/crows_clean.png',o);cv2.imwrite('out/crows_clean.jpg',o[:480])

# ---- the ground of two other paintings of the same month. Rows: 0-908 this one, 908-1290 Thunderclouds from y 554, 1290-2226 the church from y 1523 (pictures made 1904 wide)
if on('atlas'):
    a=cv2.imread('out/crows_clean.png');t=cv2.resize(cv2.imread('ref/thunderclouds.png'),(1904,936),interpolation=cv2.INTER_AREA);c=cv2.imread('ref/church.png')
    # the woman off the path: she walks by herself
    m=np.zeros(c.shape[:2],np.uint8);cv2.fillPoly(m,[np.array([(300,1790),(400,1790),(450,1950),(455,2120),(470,2240),(440,2290),(360,2300),(330,2210),(280,2110),(262,1990)],np.int32)],1);x0,y0,x1,y1=250,1770,490,2310;k=cv2.GaussianBlur(m.astype(np.float32),(0,0),5)[y0:y1,x0:x1,None];src=c[y0+70:y1+70,x0+330:x1+330].astype(np.float32);c[y0:y1,x0:x1]=(c[y0:y1,x0:x1]*(1-k)+src*k).astype(np.uint8)
    c=cv2.resize(c,(1904,2458),interpolation=cv2.INTER_AREA);o=np.vstack([a,t[554:936],c[1522:2458]]);cv2.imwrite('out/crows_atlas.jpg',cv2.resize(o,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA));cv2.imwrite('public/world/crows_ink.webp',o,[cv2.IMWRITE_WEBP_QUALITY,80]);print('atlas',o.shape,os.path.getsize('public/world/crows_ink.webp')//1024,'kB')
if on('church'):
    c=cv2.imread('ref/church.png')[122:1728,192:1890];c=cv2.resize(cv2.bilateralFilter(c,7,16,3),(1528,1445),interpolation=cv2.INTER_AREA);cv2.imwrite('public/world/crows_church.webp',c,[cv2.IMWRITE_WEBP_QUALITY,80]);print('church',c.shape,os.path.getsize('public/world/crows_church.webp')//1024,'kB')   # x 110-1082.8, y 70-990 in points of a picture 1100 wide

# ---- the sky, all the way round
if on('sky'):
    cl=cv2.imread('out/crows_clean.png');PW,E0,E1=6144,-6.,90.;ppd=PW/360;PH=int(round((E1-E0)*ppd));D=np.radians;az=(np.arange(PW)+.5)/PW*2*np.pi-np.pi;el=np.radians(E1-(np.arange(PH)+.5)/ppd);A,L_=np.meshgrid(az,el);dirs=np.dstack([np.sin(A)*np.cos(L_),np.sin(L_),-np.cos(A)*np.cos(L_)]).astype(np.float32);deg=np.degrees(L_)
    lc=lab(cl);wheat=((cv2.GaussianBlur(lc[...,2],(0,0),2)>-4)).astype(np.uint8);wheat[:315]=0;wheat[440:]=1
    for x in range(W):
        c=np.where(wheat[:,x]>0)[0]
        if len(c):wheat[c[0]:,x]=1
    un=cv2.dilate(wheat,np.ones((9,9),np.uint8));un[:5]=1;un[:,:10]=1;un[:,-10:]=1
    WH=np.zeros_like(un);cv2.ellipse(WH,(500,275),(125,80),0,0,360,1,-1);cv2.ellipse(WH,(1150,245),(185,125),0,0,360,1,-1)   # the two pale whirls
    rx=lambda a:np.array([[1,0,0],[0,np.cos(a),-np.sin(a)],[0,np.sin(a),np.cos(a)]]);ry=lambda a:np.array([[np.cos(a),0,np.sin(a)],[0,1,0],[-np.sin(a),0,np.cos(a)]]);rz=lambda a:np.array([[np.cos(a),-np.sin(a),0],[np.sin(a),np.cos(a),0],[0,0,1]])
    def take(R,m,s,sx=CX):
        q=dirs@R.T.astype(np.float32);z=-q[...,2];g=z>.05;zz=np.maximum(z,.05);x=np.where(g,q[...,0]/zz,9)*F/s*m+sx;y=HZ-(HZ-SY)*(1-1/s)-np.where(g,q[...,1]/zz,9)*F/s;return x.astype(np.float32),y.astype(np.float32)
    SY=170.;canvas=np.zeros((PH,PW,3),np.uint8);has=np.zeros((PH,PW),bool);hard=np.zeros((PH,PW),bool);seam=cv2.detail_GraphCutSeamFinder('COST_COLOR_GRAD');q_=.22
    def wob(m,k=1.):
        h_,w_=m.shape[:2];n=[sum(cv2.resize(rnd.randn(max(2,int(h_/g)+2),max(2,int(w_/g)+2)).astype(np.float32),(w_,h_),interpolation=cv2.INTER_CUBIC)*a_*k for g,a_ in((22,5.),(8,2.2))) for _ in(0,1)];yy,xx=np.mgrid[0:h_,0:w_].astype(np.float32);return cv2.remap(m,xx+n[0],yy+n[1],1,borderMode=cv2.BORDER_REPLICATE)
    def lay(c,ok,centre):
        global canvas,has,hard
        r=PW//2-int((D(centre)+np.pi)/(2*np.pi)*PW);c,ok,cn,hs=[np.roll(v,r,1) for v in(c,ok,canvas,has)];sz=(int(PW*q_),int(PH*q_));f=lambda v,i=3:cv2.resize(v,sz,interpolation=i);ma=f(hs.astype(np.uint8),0)*255;mb=f(ok.astype(np.uint8),0)*255
        if ((ma>0)&(mb>0)).any():o=seam.find([f(cn).astype(np.float32),f(c).astype(np.float32)],[(0,0),(0,0)],[cv2.UMat(ma),cv2.UMat(mb)]);mb=o[1].get()
        mb=wob(mb);t=cv2.GaussianBlur(cv2.resize(mb,(PW,PH),interpolation=1).astype(np.float32)/255,(0,0),1.6);t=np.clip((t-.5)*2.2+.5,0,1);t[~hs&ok]=1;t[~ok]=0
        e=cv2.dilate((~ok).astype(np.uint8),np.ones((5,5),np.uint8))>0;eo=cv2.dilate((~hs).astype(np.uint8),np.ones((5,5),np.uint8))>0;hd=((e&hs)|(eo&hs))&ok;canvas=np.roll((cn*(1-t[...,None])+c*t[...,None]).astype(np.uint8),-r,1);has=np.roll(hs|ok,-r,1);hard|=np.roll(hd,-r,1)
    smp=lambda x,y:cv2.remap(cl,x,y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    x,y=take(np.eye(3),1,1.);ok=cv2.remap(un,x,y,0,borderValue=1)==0;lay(smp(x,y),ok,0);front=ok.copy();protect=front.copy();hard[:]=False;PXf,PYf=x,y
    # beside the painting its own paint goes on as in an upright mirror, point for point: no seam at all
    xE=940.;a0=np.arctan(xE/F);sides=np.zeros((PH,PW),bool)
    for sg,wd in((1,19.),(-1,10.)):
        b_=2*a0-A*sg;g_=(A*sg>a0)&(A*sg<a0+D(wd));x=(CX+sg*F*np.tan(np.clip(b_,-1.2,1.2))).astype(np.float32);y=(HZ-F*np.tan(np.clip(L_,-.5,1.3))/np.cos(np.clip(b_,-1.2,1.2))).astype(np.float32);ok=g_&(cv2.remap(un,x,y,0,borderValue=1)==0);canvas[ok]=smp(x,y)[ok];has|=ok;sides|=ok&(A*sg<a0+D(wd-3.5))
        gap=(~has)&(A*sg>a0-.02)&(A*sg<a0+.02)&(np.abs(deg-9)<30)&(cv2.dilate(has.astype(np.uint8),np.ones((1,15),np.uint8))>0);k_=cv2.inpaint(canvas[::2,::2],gap[::2,::2].astype(np.uint8),3,cv2.INPAINT_TELEA);canvas[gap]=cv2.resize(k_,(PW,PH))[gap];has|=gap
    protect|=sides;hard[:]=False
    # pieces: direction, height, turned, mirrored, size, from x, to x, whirls allowed
    P=[(68,10,7,1,1.15,560,1010,0),(-64,10,-6,-1,1.2,560,1010,0),(-86,11,5,1,1.2,20,420,0),(104,11,-5,1,1.3,20,1000,0),(-108,10,8,1,1.3,560,1890,1),(140,12,6,-1,1.3,560,1010,0),(-152,11,-4,1,1.25,1280,1890,0),(178,10,5,1,1.3,560,1010,0),
       (8,27,8,-1,1.35,560,1010,0),(-34,26,-16,1,1.35,20,1000,0),(44,27,14,1,1.4,20,420,0),(78,28,-12,-1,1.4,560,1020,0),(-76,27,20,-1,1.4,20,1000,0),(118,29,10,1,1.45,1290,1890,0),(-122,28,-14,-1,1.45,540,1000,0),(160,28,-18,1,1.45,20,1000,0),(-164,30,12,-1,1.45,1290,1890,0),
       (0,46,-24,1,1.55,20,1000,0),(52,47,30,-1,1.55,540,1020,0),(-52,46,18,-1,1.55,20,420,0),(104,47,-20,1,1.6,20,1000,0),(-104,48,26,1,1.6,540,1010,0),(156,47,24,-1,1.6,20,1000,0),(-156,46,-30,1,1.6,20,420,0),(28,68,60,1,1.7,20,1000,0),(-92,68,-50,-1,1.7,20,1000,0),(150,70,120,1,1.7,20,1000,0),(0,88,10,1,1.8,20,1000,0)]
    for a,e,r,m,s,x0,x1,wh in P:
        R=rx(np.arctan((HZ-SY)/F))@rz(D(r))@rx(-D(e))@ry(D(a));mx=(x0+x1)/2;x,y=take(R,m,s,mx);b=un|(0 if wh else WH);b=b.astype(np.uint8);ok=(x>x0)&(x<x1)&(cv2.remap(b,x,y,0,borderValue=1)==0)&~protect&(deg>-5);lay(smp(x,y),ok,a)
    # the edge of the painting must not stay visible as a frame: the cut wanders a few degrees inside it
    ed=cv2.distanceTransform(np.pad(cv2.morphologyEx(front.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((41,41),np.uint8)),1),cv2.DIST_L2,5)[1:-1,1:-1];nb=sum(cv2.resize(rnd.rand(max(2,int(PH/g_)),max(2,int(PW/g_))).astype(np.float32),(PW,PH),interpolation=cv2.INTER_CUBIC)*a_ for g_,a_ in((40,1.1),(14,.6)));top=PYf<60
    hard|=((cv2.dilate((ed==0).astype(np.uint8),np.ones((7,7),np.uint8))>0)|(ed<(.15+nb)*ppd))&front&top;protect=(front&((ed>2.2*ppd)|~top))|sides
    # one pale whirl in the south-east, whole: laid on last, with an edge that follows the strokes
    for a,e,m,s,cx_,cy_,r1,r2 in [(127,11.5,-1,1.12,500,268,132,92)]:
        SY=cy_;R=rx(np.arctan((HZ-SY)/F))@rz(D(-6))@rx(-D(e))@ry(D(a));x,y=take(R,m,s,cx_);q=((x-cx_)/r1)**2+((y-cy_)/r2)**2;t=wob(np.clip((1.12-q)*6,0,1).astype(np.float32),2.2);t=np.clip((cv2.GaussianBlur(t,(0,0),1.4)-.5)*2+.5,0,1);t[q>2]=0;t*=cv2.GaussianBlur((cv2.remap(cv2.dilate(un,np.ones((5,5),np.uint8)),x,y,0,borderValue=1)==0).astype(np.float32),(0,0),1.5);canvas=(canvas*(1-t[...,None])+smp(x,y)*t[...,None]).astype(np.uint8);has|=t>.5;hard&=~(t>.5);protect|=(q<1.25)&(t>.5)
    SY=170.
    bad=((~has)|(cv2.dilate(hard.astype(np.uint8),np.ones((3,3),np.uint8))>0))&(deg>-5)&~protect;so=(un|WH).astype(np.uint8);print('to heal %.1f%%'%(100*bad.mean()))
    for it in range(900):
        w=cv2.resize(bad.astype(np.float32),None,fx=1/16,fy=1/16,interpolation=cv2.INTER_AREA);w=w*np.cos(cv2.resize(L_.astype(np.float32),(w.shape[1],w.shape[0])))
        if w.sum()<.02:break
        j,i=np.unravel_index(rnd.choice(w.size,p=(w/w.sum()).ravel()),w.shape);j=min(PH-1,j*16+8);i=min(PW-1,i*16+8);e0,a0=L_[j,0],az[i];rad=D(7.5);hw=int(min(PW/2-1,rad*1.15/max(np.cos(min(e0+rad*.6,1.5)),.1)*PW/2/np.pi));hh=int(rad*1.15*PW/2/np.pi);jj=slice(max(0,j-hh),min(PH,j+hh));ii=np.arange(i-hw,i+hw)%PW
        d=dirs[jj][:,ii];c0=np.array([np.sin(a0)*np.cos(e0),np.sin(e0),-np.cos(a0)*np.cos(e0)]);ang=np.arccos(np.clip(d@c0.astype(np.float32),-1,1));disc=ang<rad;core=bad[jj][:,ii]&(ang<rad*.7);free=~protect[jj][:,ii];cn=canvas[jj][:,ii];hs=has[jj][:,ii]&~core;best=None;z=6
        for tr in range(46):
            sy=rnd.uniform(90,230);sx=rnd.uniform(170,1740);m=rnd.choice([-1,1]);s=rnd.uniform(1.,1.3)+.35*min(1,max(0,np.degrees(e0)-20)/40);R=rx(np.arctan((HZ-sy)/F))@ry(np.arctan((sx-CX)/F)*m)@rz(D(rnd.normal(0,24)))@rx(-e0)@ry(a0)
            def sm(dd):q=dd@R.T.astype(np.float32);zz=np.maximum(-q[...,2],.05);return(q[...,0]/zz*F/s*m+CX+(sx-CX)*(1-1/s)).astype(np.float32),(HZ-q[...,1]/zz*F/s-(HZ-sy)*(1-1/s)).astype(np.float32)
            x,y=sm(d[::z,::z]);o=cv2.remap(so,x,y,0,borderValue=1)==0;oc=o[core[::z,::z]&free[::z,::z]]
            if len(oc) and oc.mean()<.99:continue
            ring=o&hs[::z,::z]&disc[::z,::z]
            if ring.sum()<10 and hs.any():continue
            df=np.abs(smp(x,y).astype(np.float32)-cn[::z,::z]).mean(2);cost=np.sort(df[ring])[:max(6,ring.sum()//3)].mean() if ring.any() else 0
            if best is None or cost<best[0]:best=(cost,sm)
        if best is None:continue
        x,y=best[1](d);ok=(cv2.remap(so,x,y,0,borderValue=1)==0)&disc&free;c=smp(x,y);sz=(max(8,hw),max(8,(jj.stop-jj.start)//2));f=lambda v:cv2.resize(v,sz,interpolation=3).astype(np.float32);ma=cv2.resize(hs.astype(np.uint8),sz,interpolation=0)*255;mb=cv2.resize(ok.astype(np.uint8),sz,interpolation=0)*255
        if ((ma>0)&(mb>0)).any():o=seam.find([f(cn),f(c)],[(0,0),(0,0)],[cv2.UMat(ma),cv2.UMat(mb)]);mb=o[1].get()
        mb=wob(mb);t=cv2.GaussianBlur(cv2.resize(mb,(hw*2,jj.stop-jj.start),interpolation=1).astype(np.float32)/255,(0,0),1.6);t=np.clip((t-.5)*2.2+.5,0,1);t[core&ok]=1;t[~ok]=0
        for n_,v in(('c',(cn*(1-t[...,None])+c*t[...,None]).astype(np.uint8)),('h',has[jj][:,ii]|ok),('b',bad[jj][:,ii]&~((ang<rad*.7)&ok))):tg=dict(c=canvas,h=has,b=bad)[n_];tmp=tg[jj];tmp[:,ii]=v;tg[jj]=tmp
    print('pieces:',it,' left %.2f%%'%(100*bad.mean()))
    k=cv2.dilate((~has).astype(np.uint8),np.ones((3,3),np.uint8));sm_=cv2.resize(canvas,None,fx=.25,fy=.25,interpolation=3);km=cv2.resize(k,(sm_.shape[1],sm_.shape[0]),interpolation=0);fl=cv2.resize(cv2.inpaint(sm_,km,5,cv2.INPAINT_TELEA),(PW,PH),interpolation=1);canvas=np.where(k[...,None]>0,fl,canvas)
    cv2.imwrite('public/world/crows_sky.webp',canvas,[cv2.IMWRITE_WEBP_QUALITY,70]);print('sky',canvas.shape,os.path.getsize('public/world/crows_sky.webp')//1024,'kB');cv2.imwrite('out/crows_sky.jpg',cv2.resize(canvas,(2560,PH*2560//PW),interpolation=3));cv2.imwrite('out/crows_sky.png',canvas)
if on('sky') or on('flow'):
    # directions of the strokes, with neighbours pointing the same way
    canvas=cv2.imread('out/crows_sky.png');PH,PW=canvas.shape[:2];fw,fh=1024,int(PH*1024/PW);sml=cv2.resize(canvas,(fw*2,fh*2),interpolation=3);sml=np.concatenate([sml[:,-64:],sml,sml[:,:64]],1);lb=lab(sml);t=[0,0,0]
    for i in range(3):gg=cv2.GaussianBlur(lb[...,i],(0,0),1.);a_,b_=cv2.Sobel(gg,5,1,0),cv2.Sobel(gg,5,0,1);t[0]=t[0]+a_*a_;t[1]=t[1]+b_*b_;t[2]=t[2]+a_*b_
    n_=(t[0]+t[1])**.5+1e-3;xx,yy,xy=[cv2.GaussianBlur(v/n_,(0,0),6)[:,64:-64] for v in t];xx,yy,xy=[cv2.resize(v,(fw,fh),interpolation=cv2.INTER_AREA) for v in(xx,yy,xy)];an=.5*np.arctan2(2*xy,xx-yy)+np.pi/2;co=np.sqrt((xx-yy)**2+4*xy*xy)/(xx+yy+1e-4);u,v=np.cos(an),np.sin(an);done=np.zeros((fh,fw),bool);k0=np.unravel_index(np.argmax(co),co.shape);Q=[(0,*k0)]
    if u[k0]<0:u[k0]*=-1;v[k0]*=-1
    while Q:
        _,j,i=heapq.heappop(Q)
        if done[j,i]:continue
        su=sv=0
        for dj in(-1,0,1):
            for di in(-1,0,1):
                a_,b_=j+dj,(i+di)%fw
                if 0<=a_<fh and done[a_,b_]:su+=u[a_,b_];sv+=v[a_,b_]
        if su*u[j,i]+sv*v[j,i]<0:u[j,i]*=-1;v[j,i]*=-1
        done[j,i]=True
        for dj,di in((0,1),(1,0),(0,-1),(-1,0)):
            a_,b_=j+dj,(i+di)%fw
            if 0<=a_<fh and not done[a_,b_]:heapq.heappush(Q,(-co[a_,b_],a_,b_))
    u,v=[cv2.GaussianBlur(w,(0,0),1.6) for w in(u,v)];cv2.imwrite('public/world/crows_flow.png',np.dstack([np.full((fh,fw),235.),(v*.5+.5)*255,(u*.5+.5)*255]).astype(np.uint8));print('directions',os.path.getsize('public/world/crows_flow.png')//1024,'kB')

# ---- colours per material: eight, common ones come back more than once
if on('colours'):
    cl=cv2.imread('out/crows_clean.png');R_={'wheat':[(700,480,930,620),(1300,520,1620,680),(360,420,900,470)],'stalks':[(1150,740,1230,880),(1240,620,1500,720),(560,620,700,680)],'ears':[(200,360,900,420),(1120,385,1850,470)],'grass':[(930,640,1010,690),(1000,520,1070,600),(1140,560,1200,660)],'path':[(1020,600,1130,680),(180,700,280,820),(760,790,900,880)],'rut':[(1330,820,1560,890),(150,640,190,700),(1200,560,1230,640)],'cream':[(860,560,990,660),(480,760,720,800)],'bank':[(190,600,380,740)],'dark':[(0,460,90,520),(170,560,260,610)],'green':[(0,620,60,880)],'sky':[(1350,300,1700,330),(700,60,900,300),(60,100,350,280)]};C={}
    for n,b in R_.items():
        q=np.concatenate([cv2.GaussianBlur(cl[y0:y1,x0:x1],(0,0),.8).reshape(-1,3) for x0,y0,x1,y1 in b]);l=cv2.cvtColor(q.reshape(-1,1,3).astype(np.float32)/255,cv2.COLOR_BGR2LAB).reshape(-1,3);cv2.setRNGSeed(3);_,lb,ce=cv2.kmeans(l,8,None,(3,40,.2),4,cv2.KMEANS_PP_CENTERS);o=np.argsort(-np.bincount(lb.ravel(),minlength=8));rgb=cv2.cvtColor(ce[o].reshape(-1,1,3),cv2.COLOR_LAB2RGB).reshape(-1,3);w=np.bincount(lb.ravel(),minlength=8)[o]/len(lb);pl=[int(np.searchsorted(np.cumsum(w),(i+.5)/8)) for i in range(8)];C[n]=['#%02x%02x%02x'%tuple(np.clip(rgb[i]*255,0,255).round().astype(int)) for i in pl];print(n,' '.join(C[n]))
    z=cv2.imdecode(np.fromfile('public/world/crows_ink.webp',np.uint8),1);ch=cv2.resize(cv2.imread('ref/church.png'),(1100,1420),interpolation=cv2.INTER_AREA)
    for src,R2 in((z,{'lawn':[(1060,1740,1300,1930)],'road':[(420,1900,900,2180)],'field':[(300,1050,1000,1110)],'mead':[(900,1180,1800,1280)],'bed':[(450,1390,1300,1480)]}),(ch,{'stone':[(665,650,715,900),(250,660,290,830),(430,860,500,920),(940,620,955,780)],'stoneS':[(210,730,240,850),(970,780,1000,930),(1010,720,1055,900)],'slate':[(240,500,420,600)],'blue':[(490,480,560,570),(600,520,660,580)],'orange':[(800,500,890,580)]})):
        for n,b in R2.items():
            q=np.concatenate([cv2.GaussianBlur(src[y0:y1,x0:x1],(0,0),.8).reshape(-1,3) for x0,y0,x1,y1 in b]);l=cv2.cvtColor(q.reshape(-1,1,3).astype(np.float32)/255,cv2.COLOR_BGR2LAB).reshape(-1,3);cv2.setRNGSeed(3);_,lb,ce=cv2.kmeans(l,8,None,(3,40,.2),4,cv2.KMEANS_PP_CENTERS);w=np.bincount(lb.ravel(),minlength=8)/len(lb);o=np.argsort(-w);rgb=cv2.cvtColor(ce[o].reshape(-1,1,3),cv2.COLOR_LAB2RGB).reshape(-1,3);C[n]=['#%02x%02x%02x'%tuple(np.clip(rgb[i]*255,0,255).round().astype(int)) for i in [min(7,int(np.searchsorted(np.cumsum(w[o]),(i+.5)/8))) for i in range(8)]]
    json.dump(C,open('out/crows_colours.json','w'))
if on('write') or on('colours') or on('birds'):
    open('src/worlds/stage_crows.js','w').write('// made by tools/stage_crows.py: colours per material, and the crows of the painting (middle x, y, width, tilt, height of elbow, body, elbow above the line through the tips)\nexport default '+json.dumps(dict(colours=json.load(open('out/crows_colours.json')) if os.path.exists('out/crows_colours.json') else {},birds=json.load(open('out/crows_birds.json'))),separators=(',',':'))+'\n')
