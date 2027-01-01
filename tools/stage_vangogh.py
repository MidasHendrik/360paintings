"""A Wheatfield, with Cypresses taken apart. Everything in units of 1000 = height of the painting.
 python3 tools/stage_vangogh.py picture | masks | plants | sky | colours     (or all)
 ref/vangogh.png: The Met's own scan (3811 x 3016, CC0), straightened.
 - picture: the painting for the gallery, 2000 wide
 - masks:   every plant cut out: rough outline by hand, pulled to the paint by GrabCut
 - plants:  the outline blown up to a round body (Poisson), his strokes traced and laid around it. public/strokes/vangogh.bin + src/worlds/stage_vangogh.js
 - sky:     his sky and hills all the way round: pieces of the painting, turned and mirrored, joined along the paint (graph cut). public/world/vangogh_sky.webp + directions of his strokes
 - colours: 8 colours per material, by grouping the pixels"""
import sys,os,json,base64,heapq,cv2,numpy as np
from scipy.sparse import coo_matrix;from scipy.sparse.linalg import spsolve;from scipy.spatial import cKDTree
F=1072.4;HZ=660.;CX=632.2;E=1.7;S=2.16
im=cv2.imread('ref/vangogh.png');H,W=im.shape[:2];go=sys.argv[1:] or ['all'];on=lambda k:k in go or 'all' in go;rnd=np.random.RandomState(7)
lab=lambda i:cv2.cvtColor(i.astype(np.float32)/255,cv2.COLOR_BGR2LAB)
# name: distance, thickness (1 = round), outline
OBJ={
'cypress':(26,1.15,[(1065,30),(1082,18),(1092,50),(1108,60),(1122,45),(1118,110),(1130,190),(1134,240),(1142,290),(1158,310),(1160,350),(1163,400),(1182,420),(1184,455),(1172,470),(1192,490),(1202,545),(1192,590),(1172,620),(1165,650),(1120,665),(1090,640),(1092,575),(1070,555),(1052,470),(1044,415),(1040,350),(1046,290),(1062,230),(1060,190),(1076,150),(1070,120),(1078,90)]),
'cypress2':(24.3,1.1,[(1016,356),(1024,390),(1040,398),(1050,470),(1070,556),(1066,600),(1050,640),(1040,665),(1000,690),(960,712),(925,712),(915,660),(912,610),(902,575),(915,540),(932,515),(958,510),(966,450),(985,440),(990,410),(1002,400)]),
'olive':(13.6,1.55,[(190,650),(240,625),(290,607),(320,612),(370,603),(430,600),(470,618),(500,640),(520,670),(515,705),(535,728),(500,742),(478,748),(440,738),(425,760),(405,790),(368,790),(355,745),(300,742),(280,765),(268,800),(245,818),(210,818),(180,790),(170,745),(175,700),(162,670)]),
'spiky':(16.6,1.3,[(100,655),(150,640),(140,615),(112,600),(140,575),(180,580),(205,582),(238,600),(238,560),(272,528),(305,536),(345,550),(375,538),(400,560),(416,556),(420,590),(440,605),(470,620),(470,700),(430,740),(180,765),(145,765),(140,730),(118,700)]),
'curls':(17.5,1.3,[(0,735),(40,732),(90,738),(140,735),(150,755),(120,772),(60,768),(0,774)]),
'dark1':(34,1.2,[(660,618),(672,600),(700,593),(720,603),(726,632),(716,655),(690,655),(664,650)]),
'dark2':(33,1.2,[(560,662),(572,643),(595,638),(612,648),(622,668),(618,684),(560,684)]),
'round1':(32,1.25,[(604,668),(612,640),(645,628),(680,634),(700,655),(700,684),(660,694),(612,690)]),
'pines':(35,1.2,[(722,612),(745,585),(740,560),(748,540),(765,548),(790,556),(800,540),(815,552),(835,560),(850,555),(865,572),(882,580),(878,615),(905,632),(915,655),(880,668),(800,664),(740,660),(720,645)]),
'hedge':(30.5,1.6,[(480,672),(520,664),(570,672),(620,682),(700,664),(760,664),(860,668),(900,670),(930,690),(940,728),(900,728),(860,722),(790,718),(700,718),(560,716),(490,716)]),
'blossom':(23,1.4,[(955,700),(985,668),(1030,640),(1050,668),(1080,684),(1110,676),(1120,705),(1105,738),(1030,745),(960,738)]),
'round2':(24.5,1.25,[(1050,640),(1056,610),(1082,594),(1108,598),(1126,625),(1122,655),(1105,680),(1070,684)]),
'round3':(23.5,1.25,[(1106,672),(1118,645),(1145,636),(1168,648),(1178,676),(1160,698),(1120,700)]),
'domes':(25,1.5,[(1172,690),(1185,655),(1215,634),(1264,632),(1264,735),(1160,738),(1110,740),(1120,705)]),
'curl':(6.9,1.4,[(1040,912),(1062,868),(1105,846),(1160,838),(1215,834),(1250,840),(1256,880),(1250,920),(1200,938),(1130,936),(1070,935)])}
# what is hidden behind something else, down to the ground
UNDER={'cypress':[(1078,600),(1190,600),(1172,740),(1092,740)],'dark1':[(668,640),(718,640),(712,713),(676,713)],'dark2':[(566,676),(616,676),(610,715),(570,715)],'round1':[(612,672),(695,672),(688,717),(622,717)],'pines':[(735,650),(895,650),(885,712),(748,712)],'round2':[(1062,665),(1114,665),(1110,734),(1068,734)],'round3':[(1114,685),(1170,685),(1166,737),(1120,737)],'spiky':[(180,650),(440,620),(440,760),(180,772)]}
def rough(p,grow=0): m=np.zeros((1000,1265),np.uint8);cv2.fillPoly(m,[np.array(p,np.int32)],1);return cv2.dilate(m,np.ones((grow,grow),np.uint8)) if grow>0 else cv2.erode(m,np.ones((-grow,-grow),np.uint8)) if grow<0 else m
if on('picture'):
    p=cv2.resize(im,(2000,round(2000*H/W)),interpolation=cv2.INTER_AREA);cv2.imwrite('public/paintings/vangogh.jpg',p,[1,88]);print('picture',p.shape,os.path.getsize('public/paintings/vangogh.jpg')//1024,'kB')
sm=cv2.resize(im,(1264,1000),interpolation=cv2.INTER_AREA);sm=cv2.copyMakeBorder(sm,0,0,0,1,cv2.BORDER_REPLICATE)
def masks():
    if os.path.exists('out/vg_masks.npz') and not on('masks'): return dict(np.load('out/vg_masks.npz'))
    M={};g=sm.copy()
    for n,(d,k,p) in OBJ.items():
        a,b=rough(p,13 if n not in('olive','curl') else 7),rough(p,-13 if min(np.ptp(np.array(p),0))>60 else -5);m=np.full(a.shape,0,np.uint8);m[a>0]=2;m[rough(p)>0]=3;m[b>0]=1
        x0,y0=np.maximum(np.array(p).min(0)-60,0);x1,y1=np.array(p).max(0)+60;c=(slice(y0,y1),slice(x0,x1));q=m[c].copy();cv2.grabCut(g[c].copy(),q,None,np.zeros((1,65)),np.zeros((1,65)),5,cv2.GC_INIT_WITH_MASK);o=np.zeros_like(m);o[c]=(q==1)|(q==3)
        if n in('hedge','blossom','domes','curl','curls'): o=rough(p)
        o=cv2.morphologyEx(o,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8));k_,l,st,_=cv2.connectedComponentsWithStats(o);big=st[1:,4].max();o=np.isin(l,[i for i in range(1,k_) if st[i,4]>big*.02]).astype(np.uint8);M[n]=o|rough(UNDER[n]) if n in UNDER else o
    np.savez_compressed('out/vg_masks.npz',**M);v=sm.copy();r=np.random.RandomState(3)
    for n,o in M.items(): c=r.randint(60,255,3);e=cv2.findContours(o,0,2)[0];cv2.drawContours(v,e,-1,tuple(int(x) for x in c),2)
    cv2.imwrite('out/vg_masks.jpg',v[:]);return M
M=masks()
# which plant is in front where two outlines meet
front=sorted(OBJ,key=lambda n:OBJ[n][0]);own=np.full((1000,1265),-1,int)
for i,n in reversed(list(enumerate(front))): own[M[n]>0]=i
def flow(img,s):
    t=[0,0,0]
    for i in range(3):
        g=cv2.GaussianBlur(img[...,i],(0,0),max(.8,s*.18));gx,gy=cv2.Sobel(g,5,1,0),cv2.Sobel(g,5,0,1);t[0]=t[0]+gx*gx;t[1]=t[1]+gy*gy;t[2]=t[2]+gx*gy
    m=(t[0]+t[1])**.25+1e-3;xx,yy,xy=[cv2.GaussianBlur(v/m,(0,0),s*.75+1.2) for v in t];an=.5*np.arctan2(2*xy,xx-yy)+np.pi/2;return np.cos(an),np.sin(an)
def trace(img,mask,widths,tol,see=.12,maxl=9):
    """strokes: x, y, angle, bend, length, width, b, g, r. Broad first, finer only where the picture is still wrong; a stroke stays inside its plant"""
    mask=cv2.erode(mask,np.ones((3,3),np.uint8));g0=mask.astype(np.float32)[...,None];b0=cv2.GaussianBlur(img*g0,(0,0),5)/np.maximum(cv2.GaussianBlur(g0,(0,0),5)[...,None],1e-3);img=np.where(g0>0,img,np.clip(b0,0,255)).astype(np.uint8);h,w=img.shape[:2];cv=np.zeros_like(img);cv[:]=img[mask>0].mean(0);ids=np.zeros((h,w),np.int32);R=[];L0=lab(img)
    for lv,(wd,T) in enumerate(zip(widths,tol)):
        ref=cv2.GaussianBlur(img,(0,0),max(.4,wd*.2));LR=lab(ref);fx,fy=flow(L0,wd)
        for rep in range(2):
            D=np.linalg.norm(LR-lab(cv),axis=2);D[mask==0]=0
            if lv==0 and rep==0:D[mask>0]=99
            Db=cv2.blur(D,(int(wd)|1,)*2);g=max(2,int(round(wd*(.95 if lv else .7))));C=[]
            for y in range(0,h,g):
                for x in range(0,w,g):
                    c=Db[y:y+g,x:x+g]
                    if c.mean()>T: k=np.unravel_index(np.argmax(D[y:y+g,x:x+g]),c.shape);C.append((x+k[1],y+k[0]))
            rnd.shuffle(C)
            for x,y in C:
                if not mask[y,x]:continue
                col=LR[y,x];P=[[],[]];u0,v0=fx[y,x],fy[y,x]
                for s in(0,1):
                    px,py=float(x),float(y);u,v=(u0,v0) if s==0 else(-u0,-v0)
                    for i in range(maxl):
                        qx,qy=px+u*wd*.5,py+v*wd*.5;a,b=int(qy),int(qx)
                        if not(0<=qx<w-1 and 0<=qy<h-1) or not mask[a,b] or np.linalg.norm(LR[a,b]-col)>T*1.35:break
                        a_,b_=fx[a,b],fy[a,b]
                        if a_*u+b_*v<0:a_,b_=-a_,-b_
                        if a_*u+b_*v<.6:break
                        u,v=a_*.6+u*.4,b_*.6+v*.4;l=np.hypot(u,v);u/=l;v/=l;px,py=qx,qy;P[s].append((px,py))
                pts=np.array(P[1][::-1]+[(x,y)]+P[0],float);A,B=pts[0],pts[-1];ch=np.hypot(*(B-A))
                if ch<wd*.6: d=np.array([u0,v0]);mid=np.array([x,y],float);ln=wd*1.5;bend=0.
                else: d=(B-A)/ch;k=np.array([-d[1],d[0]]);sag=((pts-(A+B)/2)@k)[len(pts)//2];mid=(A+B)/2+k*sag*.66;ln=ch+wd*.8;bend=float(np.clip(sag/ln*4,-1,1))
                bgr=ref[y,x];R.append((*mid,np.arctan2(d[1],d[0]),bend,ln,wd,*bgr));t=np.linspace(-.5,.5,9)[:,None];k=np.array([-d[1],d[0]]);q=np.round((mid+d*(ln-wd*.7)*t+k*bend*ln*(1/12-t*t))*8).astype(np.int32);cv2.polylines(cv,[q],False,[int(c) for c in bgr],max(1,int(round(wd))),cv2.LINE_AA,3);cv2.polylines(ids,[q],False,len(R),max(1,int(round(wd))),cv2.LINE_8,3)
    seen=np.bincount(ids.ravel(),minlength=len(R)+1)[1:];R=np.array(R);return R[seen>=np.maximum(4,R[:,4]*R[:,5]*see)]
if on('plants'):
    out={};blob=b'';k=1.5;big=cv2.resize(im,(round(1264.35*k),round(1000*k)),interpolation=cv2.INTER_AREA)
    for n in OBJ:
        d,th,_=OBJ[n];m=M[n].copy();vis=(own==front.index(n)).astype(np.uint8);ys,xs=np.where(m);x0,x1,y0,y1=xs.min()-4,xs.max()+5,ys.min()-4,ys.max()+5
        # body: Poisson on a coarse grid; its root is round for a strip
        st=max(2,int(round((x1-x0)/90)));gx=np.arange(x0,x1+st,st);gy=np.arange(y0,y1+st,st);g=cv2.GaussianBlur(m.astype(np.float32),(0,0),st*.7);G=np.array([[g[min(max(y,0),999),min(max(x,0),1264)] if 0<=x<=1264 and 0<=y<=999 else 0 for x in gx] for y in gy])>.5
        idx=-np.ones(G.shape,int);idx[G]=np.arange(G.sum());r,c,v=[],[],[];N=G.sum()
        for j,i in zip(*np.where(G)):
            a=idx[j,i];r.append(a);c.append(a);v.append(4.)
            for dj,di in((0,1),(0,-1),(1,0),(-1,0)):
                y,x=j+dj,i+di
                if 0<=y<G.shape[0] and 0<=x<G.shape[1] and G[y,x]: r.append(a);c.append(idx[y,x]);v.append(-1.)
        u=np.zeros(G.shape);u[G]=spsolve(coo_matrix((v,(r,c)),shape=(N,N)).tocsr(),np.full(N,2.));T=np.sqrt(np.maximum(u,0))*st*th;lump=sum(cv2.resize(rnd.randn(max(2,int(T.shape[0]/g_)+2),max(2,int(T.shape[1]/g_)+2)).astype(np.float32),(T.shape[1],T.shape[0]),interpolation=cv2.INTER_CUBIC)*a_ for g_,a_ in((22,.17),(9,.1)));T=T*np.clip(1+(lump if n[:3]!='cyp' else lump*.5),.55,1.5) # uneven depth: unseen from the front, alive from the side
        # strokes of the visible part; colours from the big scan
        mk=cv2.resize(vis,(big.shape[1],1000 if False else big.shape[0]),interpolation=0);sl=(slice(max(0,int(y0*k)),int(y1*k)),slice(max(0,int(x0*k)),int(x1*k)));R=trace(big[sl],mk[sl],*(([12,7,4,2.6],[6,8,9,10]) if d>10 else ([16,9,5],[6,8,9])))
        if n in('cypress','cypress2','spiky','pines','dark1','dark2'): lm=R[:,6:9]@[.11,.59,.3];R=R[lm<np.median(lm)+(38 if n[:3]=='cyp' else 62)] # no sky between the needles
        X=R[:,0]/k+max(0,x0);Y=R[:,1]/k+max(0,y0);L,Wd=R[:,4]/k,R[:,5]/k
        at=lambda A,x,y:cv2.remap(A.astype(np.float32),((x-x0)/st).astype(np.float32).reshape(-1,1),((y-y0)/st).astype(np.float32).reshape(-1,1),1,borderMode=cv2.BORDER_REPLICATE).ravel()
        Tb=cv2.GaussianBlur(T,(0,0),.8);Gy,Gx=np.gradient(Tb,st)
        dirs=np.c_[np.cos(R[:,2]),np.sin(R[:,2])];rec=np.c_[X,Y,dirs,R[:,3],L,Wd,R[:,6:9]]
        # more strokes where the body turns away or where something hid it: colour, size and direction from a stroke nearby
        tree=cKDTree(np.c_[X,Y]);nz=1/np.sqrt(1+Gx**2+Gy**2);hid=cv2.resize((m&(1-vis)).astype(np.float32),None,fx=1,fy=1);ph=np.array([[hid[min(max(y,0),999),min(max(x,0),1264)] for x in gx] for y in gy]);wgt=G*(np.minimum(1/nz,7)-1+1.1*(ph>.5));mean=np.median(L*Wd);cnt=int(min(len(R)*(2.6 if n=='spiky' else 1.3),wgt.sum()*st*st/mean*(2.4 if n=='spiky' else 1.5)));pk=rnd.choice(wgt.size,cnt,p=(wgt/wgt.sum()).ravel());jy,jx=np.unravel_index(pk,wgt.shape)
        x=gx[jx]+(rnd.rand(cnt)-.5)*st;y=gy[jy]+(rnd.rand(cnt)-.5)*st;_,ni=tree.query(np.c_[x,y],k=min(9,len(R)));ni=ni[np.arange(cnt),rnd.randint(0,ni.shape[1],cnt)];hd=ph[jy,jx]>.5;lum=rec[:,7:10]@[.11,.59,.3];good=np.where((lum>np.percentile(lum,18))&(lum<np.percentile(lum,88)))[0];ni=np.where(hd|((rnd.rand(cnt)<.5)&(nz[jy,jx]<.4)),rnd.choice(good,cnt),ni);ex=rec[ni].copy();ex[:,6]=np.minimum(ex[:,6],np.median(rec[:,6])*(2.2 if n=='spiky' else 1.7));ex[:,0]=x;ex[:,1]=y;a=rnd.normal(0,.22,cnt);c_,s_=np.cos(a),np.sin(a);ex[:,2],ex[:,3]=ex[:,2]*c_-ex[:,3]*s_,ex[:,2]*s_+ex[:,3]*c_
        # the seam where front and back meet: strokes that look sideways
        ej,ei=np.where(G&~(cv2.erode(G.astype(np.uint8),np.ones((3,3),np.uint8),borderValue=0)>0));cs=int(min(len(R)*.7,len(ej)*st*np.median(Tb[ej,ei]+st)*2/mean*1.1));pk=rnd.randint(0,len(ej),cs);x=gx[ei[pk]]+(rnd.rand(cs)-.5)*st;y=gy[ej[pk]]+(rnd.rand(cs)-.5)*st;_,ni=tree.query(np.c_[x,y],k=min(9,len(R)));ni=ni[np.arange(cs),rnd.randint(0,ni.shape[1],cs)];ni=np.where(rnd.rand(cs)<.75,rnd.choice(good,cs),ni);sm_=rec[ni].copy();a=rnd.normal(0,.6 if n[:3]!='cyp' else .2,cs);c_,s_=np.cos(a),np.sin(a);sm_[:,2],sm_[:,3]=sm_[:,2]*c_-sm_[:,3]*s_,sm_[:,2]*s_+sm_[:,3]*c_;sm_[:,6]=np.minimum(sm_[:,6],np.median(rec[:,6])*1.7);sm_[:,5]=np.minimum(sm_[:,5],np.median(rec[:,5])*1.25);sm_[:,0]=x;sm_[:,1]=y;ns=cs;rec=np.r_[rec,ex,sm_]
        X,Y=rec[:,0],rec[:,1];t=at(Tb,X,Y);t[-ns:]*=rnd.rand(ns)*1.0;gxs,gys=np.clip(at(Gx,X,Y),-3,3),np.clip(at(Gy,X,Y),-3,3)
        # to metres, with the middle of the foot at 0,0,0. The front looks towards +z
        q=d/F;bx=(x0+x1)/2 if n!='domes' else 1200;foot=E+(HZ-(HZ+E*F/d))*q
        p=np.c_[(X-bx)*q,E+(HZ-Y)*q,t*q];nr=np.c_[-gxs,gys,np.ones(len(t))];nr[-ns:,2]=.12;nr/=np.linalg.norm(nr,axis=1)[:,None];dz=gxs*rec[:,2]+gys*rec[:,3];dd=np.c_[rec[:,2],-rec[:,3],np.clip(dz,-2,2)];ln=np.linalg.norm(dd,axis=1);dd/=ln[:,None]
        nz_=nr[:,2];o=np.zeros(len(t),dtype=[('p','<i2',3),('d','i1',3),('n','i1',3),('cv','i1'),('l','u1'),('w','u1'),('c','u1',3),('z','u1')]);sc=max(np.abs(p).max()/32000,1e-5);ls=max((rec[:,5]*q*np.minimum(ln,1.7)).max()/255,1e-5);ws=(rec[:,6]*q*1.5).max()/255
        o['p']=np.round(p/sc);o['d']=np.round(dd*127);o['n']=np.round(nr*127);o['cv']=np.round(-rec[:,4]*127);o['l']=np.clip(rec[:,5]*q*np.minimum(ln,1.7)/ls,1,255);o['w']=np.clip(rec[:,6]*q*np.clip(1/np.maximum(nz_,.5),1,1.5)/ws,1,255);o['c']=np.clip(rec[:,7:10][:,::-1],0,255);o['z']=0
        mw=cv2.erode(vis,np.ones((5,5),np.uint8)).astype(np.float32)[...,None];lo=cv2.GaussianBlur(sm*mw,(0,0),st*1.6)/np.maximum(cv2.GaussianBlur(mw,(0,0),st*1.6)[...,None],1e-3);lo=np.where(cv2.GaussianBlur(mw,(0,0),st*1.6)[...,None]>.02,lo,np.median(sm[vis>0],0));cl=np.array([[lo[min(max(y,0),999),min(max(x,0),1264)] for x in gx] for y in gy])[...,::-1]
        if (ph>.5).any() : # hidden part: average colour of the plant
            cl=np.where((ph>.5)[...,None],np.median(sm[vis>0],0)[::-1],cl)
        out[n]=dict(d=d,x=float((bx-CX)*q),q=q,o=len(blob),n=len(o),sc=sc,ls=ls,ws=ws,gw=len(gx),gh=len(gy),gx=float((x0-bx)*q),gy=float(E+(HZ-y0)*q),st=float(st*q),t=base64.b64encode(np.clip(T/max(T.max(),1)*255,0,255).astype(np.uint8).tobytes()).decode(),tm=float(T.max()*q),m=base64.b64encode(np.packbits(G.ravel(),bitorder='little').tobytes()).decode(),c=base64.b64encode(cl.astype(np.uint8).tobytes()).decode());blob+=o.tobytes();print(f'{n:9} {len(R):5} strokes + {cnt:5}   {(x1-x0)*q:.1f} wide, top {E+(HZ-y0)*q:.1f}, foot {E+(HZ-y1)*q:.1f}, thick {T.max()*q*2:.1f} m')
    open('public/strokes/vangogh.bin','wb').write(blob);json.dump(out,open('out/vg_plants.json','w'));print(len(blob)//1024,'kB')
# ---- colours per material
if on('colours'):
    Rg={'wheat':[(560,730,860,820),(20,790,170,870),(880,755,1080,800)],'stalks':[(560,870,900,925),(930,800,1010,880),(180,890,420,960)],'grass':[(780,945,1000,995),(1080,840,1250,990),(880,930,1010,990)],'mound':[(500,955,700,995)],'path':[(700,955,740,968)],'hedge':[(500,682,700,712),(720,680,900,715)],'field':[(520,640,556,662),(1180,590,1220,625)],'far':[(500,612,640,636)],'poppy':[(385,955,425,985)]};C={}
    for n,b in Rg.items():
        q=np.concatenate([cv2.resize(im[int(y0*S):int(y1*S),int(x0*S):int(x1*S)],None,fx=.5,fy=.5,interpolation=3).reshape(-1,3) for x0,y0,x1,y1 in b]);L=cv2.cvtColor(q.reshape(-1,1,3).astype(np.float32)/255,cv2.COLOR_BGR2LAB).reshape(-1,3);cv2.setRNGSeed(3);_,lb,ce=cv2.kmeans(L.astype(np.float32),8,None,(3,40,.2),4,cv2.KMEANS_PP_CENTERS);o=np.argsort(-np.bincount(lb.ravel(),minlength=8));rgb=cv2.cvtColor(ce[o].reshape(-1,1,3),cv2.COLOR_LAB2BGR).reshape(-1,3)[:,::-1]
        # eight equal places: common colours come back more than once
        w=np.bincount(lb.ravel(),minlength=8)[o]/len(lb);pl=[];
        for i in range(8): pl.append(int(np.searchsorted(np.cumsum(w),(i+.5)/8)))
        C[n]=['#%02x%02x%02x'%tuple(np.clip(rgb[i]*255,0,255).round().astype(int)) for i in pl];print(n,' '.join(C[n]))
    json.dump(C,open('out/vg_colours.json','w'))

# ---- the sky and the hills, all the way round
if on('sky'):
    PW,E0,E1=5120,-6.,90.;ppd=PW/360;PH=int(round((E1-E0)*ppd));az=(np.arange(PW)+.5)/PW*2*np.pi-np.pi;el=np.radians(E1-(np.arange(PH)+.5)/ppd);A,L_=np.meshgrid(az,el);dirs=np.dstack([np.sin(A)*np.cos(L_),np.sin(L_),-np.cos(A)*np.cos(L_)]).astype(np.float32)
    im3=np.dstack([im]);un=np.zeros((1000,1265),np.uint8)
    for n in M: un|=M[n]
    un=cv2.dilate(un,np.ones((9,9),np.uint8));un[:4]=1;un[:,:4]=1;un[:,-6:]=1;un[int(HZ)+30:]=1
    hills=np.zeros_like(un);cv2.fillPoly(hills,[np.array(q,np.int32) for q in([(0,710),(30,690),(60,678),(95,680),(130,690),(180,712),(180,1000),(0,1000)],[(410,612),(425,590),(450,572),(520,549),(590,551),(612,530),(640,508),(698,508),(716,490),(745,484),(790,472),(828,484),(852,510),(882,495),(900,470),(950,457),(1000,470),(1000,1000),(410,1000)],[(1140,400),(1170,388),(1196,386),(1200,360),(1225,344),(1265,340),(1265,1000),(1140,1000)])],1)
    land=np.zeros_like(un);cv2.fillPoly(land,[np.array(q,np.int32) for q in([(470,640),(500,625),(560,612),(640,598),(730,588),(800,600),(930,640),(930,1000),(470,1000)],[(1150,650),(1180,600),(1215,582),(1265,592),(1265,1000),(1150,1000)],[(0,722),(180,712),(180,1000),(0,1000)])],1)
    big3=im;K=S
    def take(R,m,s=1.,region=None,cap=None):
        """one piece of the painting: R turns a world direction to the painter's; m mirror; s size"""
        q=dirs@R.T.astype(np.float32);z=-q[...,2];x=np.where(z>.05,q[...,0]/np.maximum(z,.05),9)*F/s*m+CX;y=HZ-np.where(z>.05,q[...,1]/np.maximum(z,.05),9)*F/s;return x.astype(np.float32),y.astype(np.float32)
    def piece(x,y,x0,x1,y0,y1,skyonly):
        ok=(x>x0)&(x<x1)&(y>y0)&(y<y1);b=un.copy()
        if skyonly:b|=cv2.dilate(hills,np.ones((7,7),np.uint8))
        else:b|=cv2.dilate(land,np.ones((3,3),np.uint8))
        ok&=cv2.remap(b,x,y,0,borderValue=1)==0;c=cv2.remap(big3,x*K,y*K,cv2.INTER_AREA if False else 1,borderMode=cv2.BORDER_REPLICATE);h=cv2.remap(hills,x,y,0,borderValue=0);return c,ok,h
    pre=cv2.GaussianBlur(im,(0,0),1.1);big3=pre
    ry=lambda a:np.array([[np.cos(a),0,np.sin(a)],[0,1,0],[-np.sin(a),0,np.cos(a)]]);rx=lambda a:np.array([[1,0,0],[0,np.cos(a),-np.sin(a)],[0,np.sin(a),np.cos(a)]]);rz=lambda a:np.array([[np.cos(a),-np.sin(a),0],[np.sin(a),np.cos(a),0],[0,0,1]]);D=np.radians
    canvas=np.zeros((PH,PW,3),np.uint8);has=np.zeros((PH,PW),bool);hill=np.zeros((PH,PW),np.uint8);seam=cv2.detail_GraphCutSeamFinder('COST_COLOR_GRAD');q=.25
    def wob(m,k):
        """graph cuts like straight lines on a grid; a brush does not. Let every cut wander"""
        h_,w_=m.shape[:2];n=[sum(cv2.resize(rnd.randn(max(2,int(h_/g)+2),max(2,int(w_/g)+2)).astype(np.float32),(w_,h_),interpolation=cv2.INTER_CUBIC)*a_*k for g,a_ in((22,5.),(8,2.2))) for _ in(0,1)];yy_,xx_=np.mgrid[0:h_,0:w_].astype(np.float32);return cv2.remap(m,xx_+n[0],yy_+n[1],1,borderMode=cv2.BORDER_REPLICATE)
    def lay(c,ok,h,centre):
        """join along the paint: the cut runs where both pieces look alike"""
        global canvas,has,hill
        r=PW//2-int((D(centre)+np.pi)/(2*np.pi)*PW);c,ok,h,cn,hs,hl=[np.roll(v,r,1) for v in(c,ok,h,canvas,has,hill)];sz=(int(PW*q),int(PH*q));a=cv2.resize(cn,sz,interpolation=3).astype(np.float32);b=cv2.resize(c,sz,interpolation=3).astype(np.float32);ma=(cv2.resize(hs.astype(np.uint8),sz,interpolation=0)*255);mb=(cv2.resize(ok.astype(np.uint8),sz,interpolation=0)*255)
        if (ma>0).any() and ((ma>0)&(mb>0)).any(): o=seam.find([a,b],[(0,0),(0,0)],[cv2.UMat(ma),cv2.UMat(mb)]);mb2=o[1].get() if hasattr(o[1],'get') else o[1]
        else: mb2=mb
        mb2=wob(mb2,1.)
        t=cv2.GaussianBlur(cv2.resize(mb2,(PW,PH),interpolation=1).astype(np.float32)/255,(0,0),1.6);t=np.clip((t-.5)*2.2+.5,0,1);t[~hs&ok]=1;t[~ok]=0;cn=(cn*(1-t[...,None])+c*t[...,None]).astype(np.uint8);hl=np.where(t>.5,h,hl);hs|=ok;canvas,has,hill=[np.roll(v,-r,1) for v in(cn,hs,hl)]
    I3=np.eye(3)
    x,y=take(I3,1);c0,ok0,h0=piece(x,y,0,1264,0,HZ+25,False)
    # the painting's own land in the distance stays too, straight ahead
    b=un.copy();okl=(x>0)&(x<1264)&(y>0)&(y<HZ+25)&(cv2.remap(b,x,y,0,borderValue=1)==0);lay(c0,okl,h0,0)
    # the hills of the painting stay out of the sky for now, they are stamped in later
    front=has.copy();fhill=(cv2.remap(hills,*take(I3,1),0,borderValue=0)>0)&front
    # the curled hill at the right edge is cut off by the frame and continues nowhere: sky instead, his range runs on behind the cypress
    PX_=take(I3,1)[0];rem=cv2.dilate((fhill&(PX_>1130)).astype(np.uint8),np.ones((9,9),np.uint8))>0;rem&=(PX_>1130)&~(cv2.remap(land,*take(I3,1),0,borderValue=0)>0);has[rem]=False;front&=~rem;fhill&=~rem;protect=front.copy();deg=np.degrees(L_);hard=np.zeros((PH,PW),bool)
    def bits(c,ok,h,centre):
        """lay a piece and remember where it ends in a straight cut"""
        global hard
        old=has.copy();lay(c,ok&~protect,h,centre);e=cv2.dilate((~ok).astype(np.uint8),np.ones((5,5),np.uint8))>0;eo=cv2.dilate((~old).astype(np.uint8),np.ones((5,5),np.uint8))>0;hard|=((e&old)|(eo&old))&ok&~protect
    for a,e,r,m,s in[(44,22,6,-1,1.1),(-46,22,-8,-1,1.15),(84,20,-9,1,1.1),(-88,21,10,1,1.1),(126,22,8,-1,1.2),(-130,20,-6,-1,1.1),(170,21,9,1,1.2),(0,50,170,1,1.2),(55,52,24,-1,1.25),(-58,53,-160,1,1.25),(112,52,190,1,1.2),(-116,51,20,-1,1.25),(172,53,-20,1,1.25),(20,82,40,1,1.6),(-150,80,120,-1,1.6)]:
        R=rx(D(20.9))@rz(D(r))@rx(D(-e))@ry(D(a));x,y=take(R,m,s);c,ok,h=piece(x,y,8,1000,8,600,True);ok&=deg>-1;bits(c,ok,h*0,a)
    # the edge of the painting itself must not stay visible as a frame: let the cut wander 2 to 3 degrees inside it
    ed=cv2.distanceTransform(np.pad(cv2.morphologyEx(front.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((61,61),np.uint8)),1),cv2.DIST_L2,5)[1:-1,1:-1];out=cv2.dilate((ed==0).astype(np.uint8),np.ones((7,7),np.uint8))>0
    inn=cv2.erode(cv2.morphologyEx(front.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((61,61),np.uint8)),np.ones((5,5),np.uint8))>0;nb=sum(cv2.resize(rnd.rand(max(2,int(PH/g_)),max(2,int(PW/g_))).astype(np.float32),(PW,PH),interpolation=cv2.INTER_CUBIC)*a_ for g_,a_ in((40,1.5),(14,.8)));hard|=(out|(ed<(.2+nb)*ppd))&front&(deg>3);protect=front&(ed>3.4*ppd);protect|=fhill
    # heal: at every hole and straight cut, look for a piece of his sky that fits there, and join it along the paint
    bad=((~has)|(cv2.dilate(hard.astype(np.uint8),np.ones((3,3),np.uint8))>0))&(deg>-1)&~protect;skyonly=(un|cv2.dilate(hills,np.ones((7,7),np.uint8)))
    for it in range(420):
        w=cv2.resize(bad.astype(np.float32),None,fx=1/16,fy=1/16,interpolation=cv2.INTER_AREA)*np.cos(cv2.resize(L_.astype(np.float32),None,fx=1/16,fy=1/16));
        if w.sum()<.02:break
        j,i=np.unravel_index(rnd.choice(w.size,p=(w/w.sum()).ravel()),w.shape);j=min(PH-1,j*16+8);i=min(PW-1,i*16+8);e0,a0=L_[j,0],az[i];rad=D(12.);hw=int(min(PW/2-1,rad*1.15/max(np.cos(min(e0+rad*.6,1.5)),.12)*PW/2/np.pi));hh=int(rad*1.15*PW/2/np.pi);jj=slice(max(0,j-hh),min(PH,j+hh));ii=np.arange(i-hw,i+hw)%PW
        d=dirs[jj][:,ii];c0_=np.array([np.sin(a0)*np.cos(e0),np.sin(e0),-np.cos(a0)*np.cos(e0)]);ang=np.arccos(np.clip(d@c0_.astype(np.float32),-1,1));disc=ang<rad;core=bad[jj][:,ii]&(ang<rad*.72);free=~protect[jj][:,ii];cn=canvas[jj][:,ii];hs=has[jj][:,ii]&~core;best=None;z=6
        for tr in range(46):
            sx,sy=rnd.uniform(130,930),rnd.uniform(70,500);m=rnd.choice([-1,1]);s=rnd.uniform(.95,1.5);r=rnd.normal(0,28)+(180 if rnd.rand()<.2 else 0);R=rx(np.arctan((HZ-sy)/F))@ry(np.arctan((sx-CX)/F)*m*1.)@rz(D(r))@rx(-e0)@ry(a0)
            def smp(dd): q=dd@R.T.astype(np.float32);zz=np.maximum(-q[...,2],.05);return ((q[...,0]/zz*F-0)/s*m+CX+(sx-CX)*(1-1/s)).astype(np.float32),(HZ-(q[...,1]/zz*F)/s-(HZ-sy)*(1-1/s)).astype(np.float32)
            x,y=smp(d[::z,::z]);o=(cv2.remap(skyonly,x,y,0,borderValue=1)==0)&(y<610);oc=o[core[::z,::z]&free[::z,::z]]
            if len(oc) and oc.mean()<.995:continue
            ring=o&hs[::z,::z]&disc[::z,::z];
            if ring.sum()<12 and hs.any():continue
            cc=cv2.remap(pre,x*K,y*K,1);df=np.abs(cc.astype(np.float32)-cn[::z,::z]).mean(2);cost=np.sort(df[ring])[:max(6,ring.sum()//3)].mean() if ring.any() else 0
            if best is None or cost<best[0]:best=(cost,smp)
        if best is None: continue
        x,y=best[1](d);ok=(cv2.remap(skyonly,x,y,0,borderValue=1)==0)&(y<610)&disc&free;c=cv2.remap(pre,x*K,y*K,1,borderMode=cv2.BORDER_REPLICATE);sz=(max(8,hw*2//3),max(8,(jj.stop-jj.start)//3));f_=lambda v:cv2.resize(v,sz,interpolation=3).astype(np.float32);ma=cv2.resize(hs.astype(np.uint8),sz,interpolation=0)*255;mb=cv2.resize(ok.astype(np.uint8),sz,interpolation=0)*255
        if ((ma>0)&(mb>0)).any():o=seam.find([f_(cn),f_(c)],[(0,0),(0,0)],[cv2.UMat(ma),cv2.UMat(mb)]);mb=o[1].get()
        mb=wob(mb,1.)
        t=cv2.GaussianBlur(cv2.resize(mb,(hw*2,jj.stop-jj.start),interpolation=1).astype(np.float32)/255,(0,0),1.6);t=np.clip((t-.5)*2.2+.5,0,1);t[core&ok]=1;t[~ok]=0
        for n_,v in(('c',(cn*(1-t[...,None])+c*t[...,None]).astype(np.uint8)),('h',has[jj][:,ii]|ok),('b',bad[jj][:,ii]&~((ang<rad*.72)&ok))):
            tgt=dict(c=canvas,h=has,b=bad)[n_];tmp=tgt[jj];tmp[:,ii]=v;tgt[jj]=tmp
    print('pieces to heal:',it,' open or straight places left: %.2f%%'%(100*bad.mean()))
    # hills: his ranges as stamps, with their own dark line on top. (degrees, mirror, width, height, from x, to x; both ends run down to the plain)
    # where trees stand before the range there is no paint of it: the line of the top is carried on, the body filled from a clean part of the same range
    hv=(hills>0)&(cv2.dilate(un,np.ones((3,3),np.uint8))==0)&(cv2.dilate(land,np.ones((3,3),np.uint8))==0);TOP=np.array([np.argmax(hv[:,x_]) if hv[:,x_].any() else np.nan for x_ in range(hv.shape[1])],np.float64);okc=np.isfinite(TOP);TOP=np.interp(np.arange(len(TOP)),np.where(okc)[0],TOP[okc]);TOP=cv2.GaussianBlur(TOP.reshape(1,-1).astype(np.float32),(0,0),1.5).ravel()
    def stamp(a,m,sw,sh,xa,xb,ta,tb,flat=False):
        global canvas,hill
        r=(A-D(a)+np.pi)%(2*np.pi)-np.pi;x=(m*r*F/sw+(xa+xb)/2);g=np.clip((x-xa)/ta,0,1)*np.clip((xb-x)/tb,0,1);g=np.maximum(g*g*(3-2*g),1e-3);base=612.;y=base-(np.tan(L_)*F-30*sh)/sh/g
        tp=np.interp(np.clip(x,xa,xb),np.arange(len(TOP)),TOP);al=(np.clip(y-tp+1,0,1)*(x>xa)*(x<xb)*(deg>-6)).astype(np.float32);al[front&(protect|fhill)&(PX_>215)]=0;al=cv2.GaussianBlur(al,(0,0),.8)
        good=cv2.remap(hv.astype(np.float32),x.astype(np.float32),y.astype(np.float32),1,borderValue=0);good=cv2.GaussianBlur(np.clip(good*1.6-.5,0,1),(0,0),2.)
        x2=478+np.abs(((x-478)*.9+40*np.sin(y*.05)+260)%260-130);top2=np.interp(x2,np.arange(len(TOP)),TOP)+9;y2=top2+np.abs(((y-tp)*1.0)%(2*np.maximum(600-top2,12))-np.maximum(600-top2,12));y2=np.where(y-tp<np.maximum(600-top2,12),top2+(y-tp),y2)
        yq=np.where(y>=base-6,base-6-np.abs(((y-base+6)%52)-26),y);c1=cv2.remap(pre,np.clip(x,xa,xb).astype(np.float32)*K,np.clip(yq,0,base-6).astype(np.float32)*K,1,borderMode=cv2.BORDER_REPLICATE);c2=cv2.remap(pre,x2.astype(np.float32)*K,np.clip(y2,0,604).astype(np.float32)*K,1,borderMode=cv2.BORDER_REPLICATE)
        c=c1*good[...,None]+c2*(1-good[...,None])
        ln=np.exp(-((y-tp-2.2)/2.4)**2)*(1-good)*.75;c=c*(1-ln[...,None])+np.array([118,84,58],np.float32)*ln[...,None]   # his dark blue line along the top, also where the trees hid it
        canvas=(canvas*(1-al[...,None])+c*al[...,None]).astype(np.uint8);hill=np.where(al>.5,1,hill)
    # low blue hills everywhere, then the high ones
    for q_ in range(26): stamp(20+q_*14,1 if q_%2 else -1,2.3+.5*(q_%3),.95+.45*(q_%4)/2,4,104,26,26)
    for a,m,sw,sh in[(-50,-1,1.05,1.0),(43,-1,1.05,1.12),(70,1,1.75,.95),(104,-1,1.9,1.2),(132,1,1.6,1.0),(158,-1,2.0,1.3),(-172,1,1.7,1.05),(-146,-1,1.9,1.25),(-118,1,1.65,1.0),(-92,-1,1.85,1.3),(-70,1,1.3,.9)]: stamp(a,m,sw,sh,420,905,90,150)
    # the same behind the pines
    x,y=take(I3,1);inh=(cv2.remap(hills,x,y,0,borderValue=0)>0)&(x>640)&(x<906)&(y<HZ+8)&~front;c=cv2.remap(pre,(1450-x)*K*(x>725)+(x<=725)*(x-90)*K,(598-(600-np.minimum(y,598))*.42).astype(np.float32)*K,1);al=cv2.GaussianBlur(inh.astype(np.float32),(0,0),1.)*~front;canvas=(canvas*(1-al[...,None])+c*al[...,None]).astype(np.uint8);hill=np.where(al>.5,1,hill)
    # behind the cypresses: the range goes on as its own mirror image
    x,y=take(I3,1);x_=np.where(x>903,1806-x,x).astype(np.float32);b=un.copy();fr=(x>905)&(x<1392)&(y>0)&(y<HZ+10)&~front;hh_=(cv2.remap(hills,x_,y,0,borderValue=0)>0)&fr&(cv2.remap(cv2.erode(un,np.ones((5,5),np.uint8)),x_,y,0,borderValue=1)==0);al=cv2.GaussianBlur(hh_.astype(np.float32),(0,0),1.)*~front;c=cv2.remap(pre,x_*K,y*K,1);canvas=(canvas*(1-al[...,None])+c*al[...,None]).astype(np.uint8);hill=np.where(al>.5,1,hill)
    hill=np.where(fhill,1,hill)
    # a splinter of the curled hill that was taken out stays above the range: paint from just beside it
    q_=np.zeros((PH,PW),np.float32);cv2.line(q_,(3017,1171),(3052,1127),1.,9);q_=cv2.GaussianBlur(q_,(0,0),1.5)[...,None];canvas=(canvas*(1-q_)+np.roll(canvas,(4,13),(0,1))*q_).astype(np.uint8)
    # fields in the distance: his green and yellow strips, all the way round, under the hills
    land2=cv2.remap(land,*take(I3,1),0,borderValue=0)>0;keep=okl&land2;top=3.3+1.1*np.sin(A*5+1)+.7*np.sin(A*11+2)+.4*np.sin(A*23);f=np.degrees(L_);u=np.abs(((A*CX/1.7+400)%340)-170)/170;x=(505+u*140).astype(np.float32);y=(598+np.clip((top-f)/np.maximum(top,1),0,1)*30).astype(np.float32)
    x2=(516+np.abs(((A*CX/2.3)%300)-150)/150*38).astype(np.float32);y2=(643+np.clip(1-f/np.maximum(top*.45,.5),0,1)*14).astype(np.float32);g=cv2.remap(pre,x*K,y*K,1);g2=cv2.remap(pre,x2*K,y2*K,1);yl=f<top*(.42+.2*np.sin(A*7));g=np.where(yl[...,None],g2,g)
    al=cv2.GaussianBlur(((f<top)&~(okl&(PX_>215))).astype(np.float32),(0,0),1.2);al[~has]=1;al[(deg<1.2)&~land2]=1;canvas=(canvas*(1-al[...,None])+g*al[...,None]).astype(np.uint8);hill=np.where((al>.5)|(land2&okl),1,hill)
    same=(np.abs(canvas.astype(int)-c0.astype(int)).max(2)<3)&okl;same=cv2.erode(same.astype(np.uint8),np.ones((3,3),np.uint8))
    # colour of all pieces equal to his: the average of the sky in the painting
    cv2.imwrite('public/world/vangogh_sky.webp',canvas,[cv2.IMWRITE_WEBP_QUALITY,80]);print('sky',canvas.shape,os.path.getsize('public/world/vangogh_sky.webp')//1024,'kB');cv2.imwrite('out/vg_sky.jpg',cv2.resize(canvas,(2560,PH//2),interpolation=3))
    # directions of the strokes, with neighbours pointing the same way
    fw,fh=1024,int(PH*1024/PW);sml=cv2.resize(canvas,(fw*2,fh*2),interpolation=3);sml=np.concatenate([sml[:,-64:],sml,sml[:,:64]],1);lb=lab(sml);t=[0,0,0]
    for i in range(3):
        gg=cv2.GaussianBlur(lb[...,i],(0,0),1.);a_,b_=cv2.Sobel(gg,5,1,0),cv2.Sobel(gg,5,0,1);t[0]=t[0]+a_*a_;t[1]=t[1]+b_*b_;t[2]=t[2]+a_*b_
    n_=(t[0]+t[1])**.5+1e-3;xx,yy,xy=[cv2.GaussianBlur(v/n_,(0,0),6)[:,64:-64] for v in t];xx,yy,xy=[cv2.resize(v,(fw,fh),interpolation=cv2.INTER_AREA) for v in(xx,yy,xy)];an=.5*np.arctan2(2*xy,xx-yy)+np.pi/2;co=np.sqrt((xx-yy)**2+4*xy*xy)/(xx+yy+1e-4);u,v=np.cos(an),np.sin(an)
    done=np.zeros((fh,fw),bool);k0=np.unravel_index(np.argmax(co),co.shape);Q=[(0,*k0)]
    if u[k0]<0:u[k0]*=-1;v[k0]*=-1
    while Q:
        _,j,i=heapq.heappop(Q)
        if done[j,i]:continue
        su=sv=0
        for dj in(-1,0,1):
            for di in(-1,0,1):
                yy_,xx_=j+dj,(i+di)%fw
                if 0<=yy_<fh and done[yy_,xx_]:su+=u[yy_,xx_];sv+=v[yy_,xx_]
        if su*u[j,i]+sv*v[j,i]<0:u[j,i]*=-1;v[j,i]*=-1
        done[j,i]=True
        for dj,di in((0,1),(1,0),(0,-1),(-1,0)):
            yy_,xx_=j+dj,(i+di)%fw
            if 0<=yy_<fh and not done[yy_,xx_]:heapq.heappush(Q,(-co[yy_,xx_],yy_,xx_))
    st_=1-cv2.GaussianBlur(cv2.dilate(cv2.resize(hill.astype(np.uint8),(fw,fh),interpolation=0),np.ones((5,5),np.uint8)).astype(np.float32),(0,0),2.5);amp=np.clip(st_*1.15-.1,0,1);u,v=[cv2.GaussianBlur(w,(0,0),1.6) for w in(u,v)]
    cv2.imwrite('public/world/vangogh_flow.png',np.dstack([amp*255,(v*.5+.5)*255,(u*.5+.5)*255]).astype(np.uint8));print('directions',os.path.getsize('public/world/vangogh_flow.png')//1024,'kB')
