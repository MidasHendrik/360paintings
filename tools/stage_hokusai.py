"""The Great Wave taken apart into layers, along the outlines of the print. python3 tools/stage_hokusai.py
Rough polygons (picture 1000 wide) say what belongs together; a watershed moves every border onto the printed line."""
import cv2,numpy as np,json,sys
im=cv2.imread('ref/hokusai.png');H0,W0=im.shape[:2];S=W0/1000
P=dict(
 fuji=[(516,493),(519,491),(553,486),(580,475),(587,471),(612,450),(626,436),(632,431),(641,432),(652,444),(665.5,461),(681,475),(696,482.5),(716,487),(716,500),(650,517),(600,512),(560,505),(525,498)],
 boat2=[(551,462),(575,472),(615,489),(660,486),(715,486),(735,470),(760,461),(795,452),(795,432),(812,412),(840,395),(868,382),(870,365),(884,356),(890,368),(908,350),(914,354),(905,370),(880,400),(850,428),(800,464),(760,484),(715,502),(670,513),(640,515),(611,500),(580,486),(555,471)],
 swell=[(640,516),(665,512),(721,498.5),(760,484),(789,467.6),(820,449),(851,418),(881.5,387),(909,353),(937,318),(955,300),(980,278),(1002,263),(1002,430),(999,431),(963,449),(928,464.5),(863,491),(789,514),(706,525),(667,529),(630,526),(596,520),(568,509),(600,510)],
 back=[(-2,230),(30,237),(60,236),(86,231),(60,254),(30,269),(-2,277)],
 wave=[(-2,276),(40,266),(66,250),(100,220),(130,185),(170,150),(200,120),(250,90),(300,65),(340,59),(385,56),(408,63),(418,74),(440,82),(462,98),(484,104),(497,122),(492,140),(503,146),(502,158),(490,168),(520,164),(545,172),(565,178),(568,190),(560,200),(582,204),(593,218),(590,232),(578,238),(584,262),(576,272),(562,278),(566,292),(540,298),(528,284),(508,276),(488,268),(478,274),(462,262),(448,240),(430,226),(414,236),(402,256),(397,280),(396,310),(399,344),(407,363),(422,387),(433,407),(447,427),(462,443),(472,454),(468,455),(444,446),(422,431),(402,409),(391,392),(364,386),(345,376),(338,374),(322,384),(306,402),(284,430),(262,452),(244,455),(214,440),(150,410),(120,398),(100,400),(60,396),(-2,400)],
 boat3=[(24,314),(34,318),(60,350),(94,394),(80,398),(56,376),(36,342)],
 boat3b=[(92,408),(104,400),(140,414),(200,438),(236,452),(212,470),(190,484),(168,490),(140,480),(110,458),(92,438),(84,424)],
 boat1=[(409,506),(414,511),(434,538),(458,561),(500,578),(531,585),(577,596),(630,602),(690,603),(700,592),(735,584),(765,577),(800,582),(806,590),(786,603),(749,622),(721,630),(666,640),(602,644),(556,645),(534,640),(504,614),(466,592),(438,567),(420,541),(409,518)],
 front=[(560,672),(610,664),(665.5,649),(721,631),(749,622),(786,603),(820,582),(863,554),(897,526),(928,495),(959,468),(1002,436),(1002,674),(560,674)],
)
order=['sky','fuji','back','swell','boat2','wave','boat3','boat3b','middle','boat1','front']
def masks():
    k=.5;g=cv2.resize(im,None,fx=k,fy=k,interpolation=cv2.INTER_AREA);h,w=g.shape[:2];s=w/1000
    poly=np.zeros((h,w),np.int32)  # 0 = middle ground
    poly[:]=order.index('middle')
    sky=np.array([(-2,-2),(1002,-2),(1002,300),(930,360),(850,430),(800,470),(720,500),(500,500),(481,457),(440,425),(380,350),(380,250),(300,90),(100,240),(-2,245)],float)
    cv2.fillPoly(poly,[np.int32(sky*s)],0)
    cv2.fillPoly(poly,[np.int32(np.array([(440,470),(481,457),(487,460),(497,474),(519,491),(545,503),(568,509),(560,540),(440,540)],float)*s)],order.index('middle'))
    for n in ['fuji','back','swell','boat2','wave','boat3','boat3b','boat1','front']: cv2.fillPoly(poly,[np.int32(np.array(P[n],float)*s)],order.index(n))
    lab=cv2.cvtColor(cv2.GaussianBlur(g,(0,0),.9),cv2.COLOR_BGR2LAB).astype(np.float32);gray=lab[...,0]
    gr=np.zeros((h,w),np.float32)
    for c in range(3): gx,gy=cv2.Sobel(lab[...,c],5,1,0),cv2.Sobel(lab[...,c],5,0,1);gr=np.maximum(gr,np.hypot(gx,gy))
    line=cv2.morphologyEx(gray,cv2.MORPH_BLACKHAT,np.ones((9,9)))
    el=np.clip(gr*.35+line*2.2,0,255).astype(np.uint8)
    mk=np.zeros((h,w),np.int32);R=dict(boat3=1.5,boat3b=3,boat1=2,boat2=1.6,fuji=2,back=2,front=3,swell=3,wave=3.5,middle=3,sky=3)
    for i,n in enumerate(order):
        r=int(R.get(n,6)*s*.8);m=cv2.erode((poly==i).astype(np.uint8),cv2.getStructuringElement(2,(2*r+1,2*r+1)),borderValue=1);mk[m>0]=i+1
    # water flows over the elevation until the borders meet on the printed lines
    from skimage.segmentation import watershed
    L=watershed(el,mk).astype(np.int32)-1
    return L,poly,g

# ---- space. The horizon goes through the foot of Fuji; the boats are about 11 metres long. Lens 720 on a width of 1000
F,HZ,E=720.,488.,1.65
def pt(x,y,d): return ((x-500)/F*d,E+(HZ-y)/F*d,d)
# the sea as control points: x, y in the picture and the distance. A third kind: x, height in metres, distance (hidden behind a crest)
SEA=[ # right front
 (1000,672,6.3),(800,672,6.4),(660,672,6.6),(1000,600,7.6),(900,600,7.9),(790,625,7.4),(1000,520,9.4),(900,545,9.2),(1100,560,8),(1150,440,11),
 (749,622,8.4),(820,582,9.2),(863,554,9.9),(897,526,10.6),(928,495,11.2),(959,468,11.8),(1000,437,12.3),
 # water under the pink boat, and the long slope behind it
 (520,625,12.4),(560,652,12.2),(640,652,12.4),(700,640,12.8),(650,600,14.6),(750,570,15.4),(560,570,14.8),(620,550,16.6),(460,540,13.6),(410,505,13.3),
 (667,529,19.5),(706,525,19.4),(789,514,19),(863,491,18.4),(928,464,17.8),(1000,431,17),(1100,385,16.5),
 # the small Fuji-shaped wave
 (340,375,15),(364,386,15),(320,390,15),(391,392,15.2),(422,431,15.6),(468,456,16.2),(519,491,17.6),(568,509,19),(300,420,14.8),(262,454,14.6),(170,493,14),(80,500,13.4),(0,500,12.8),(-60,474,13),(-130,446,12.4),(-220,440,11.6),
 (340,450,13.4),(300,500,12.4),(400,460,14),(200,560,10.6),(320,560,10.8),(60,570,9.4),(150,600,8.6),(380,610,9.2),(440,650,9.6),(280,640,7.8),(0,672,6.5),(200,672,6.7),(380,672,7.2),(500,672,8.2),
 # the swell on the right that carries the far boat
 (909,354,23),(937,318,23),(1000,264,22.6),(1100,215,22),(851,418,24),(789,468,25),(721,498,26),(640,516,27),(950,420,21.4),(1000,370,20.6),(860,480,22),(780,508,23.4)]
HID=[ # behind a crest the water drops again
 (820,-1.2,12.6),(900,-1,13.4),(1000,-.6,14.2),(1120,0,13.6),(340,.9,18),(420,.7,18.6),(260,.9,17.6),(150,.5,17),(20,.2,16.4),(-150,0,16),(500,.2,21),(700,-.2,22),(820,.3,20.8),(930,1.2,19.6),(1000,1.6,18.9),(1100,1.4,18.6),
 (720,-.8,31),(800,-.6,31),(900,0,31),(1000,.6,31),(1100,1,30),(620,-1,34),(500,-1,30),(420,-1,30),(300,-.6,30),(150,-.6,28),(0,-.6,26),(-200,-.6,24),(500,-1,45),(800,-1,46),(1000,-.8,46),(200,-1,44),(0,-1,40)]
def tps_fit(P,v,lam):
    U=lambda r:np.where(r>0,r*r*np.log(r+1e-12),0);n=len(P);K=U(np.linalg.norm(P[:,None]-P[None],axis=2))+lam*np.eye(n);T=np.c_[np.ones(n),P];A=np.block([[K,T],[T.T,np.zeros((3,3))]]);return np.linalg.solve(A,np.r_[v,np.zeros(3)])
def tps(P,w,Q):
    o=np.empty(len(Q))
    for i in range(0,len(Q),20000): q=Q[i:i+20000];r=np.linalg.norm(q[:,None]-P[None],axis=2);o[i:i+20000]=np.where(r>0,r*r*np.log(r+1e-12),0)@w[:len(P)]+np.c_[np.ones(len(q)),q]@w[len(P):]
    return o
C=np.array([pt(*q) for q in SEA]+[((x-500)/F*d,h,d) for x,h,d in HID]+[(0,0,0),(2,0,.5),(-2,0,.5),(0,-.1,3),(3,0,3),(-3,0,3),(6,.1,0),(-6,.1,0),(0,.1,-4),(5,0,-4),(-5,0,-4)])
SP=C[:,[0,2]]/10;SW=tps_fit(SP,C[:,1],.004)
def no_overlap(L,s,wave_d): # nowhere may the sea stick out over a line of the print: add points until it fits
    global C,SP,SW
    xs=np.arange(4,1000,12.)
    for it in range(9):
        add=[];worst=0
        for x in xs:
            col=L[:,int(x*s)];sk=np.where(np.isin(col,[order.index(n) for n in('sky','fuji','boat2')]))[0];wv=np.where(col==order.index('wave'))[0]
            for ys,lo,hi in((sk,4,60),(wv,4,None)):
                if not len(ys):continue
                y=ys.max()/s-1.5
                if ys is sk and y>489: continue
                q=np.linspace(lo,hi or wave_d(x,y)*.95,160);X_,Y_,_=pt(np.full(160,x),np.full(160,y),q);g=sea(X_,q)-Y_;k=int(np.argmax(g))
                if g[k]>.03: worst=max(worst,g[k]);add.append((X_[k],Y_[k]-.12,q[k]))
        print('  round',it,'sea sticks out in',len(add),'places, up to %.2f m'%worst)
        if not add:break
        A=np.array(add)[::2] if len(add)>12 else np.array(add);C=np.r_[C,A];SP=C[:,[0,2]]/10;SW=tps_fit(SP,C[:,1],.004)
def swell(x,z): return -.55+1.1*np.sin(x*.21-z*.05+.6)*np.cos(z*.043+.4)+.75*np.sin(x*.09+z*.13+2.)+.35*np.sin(x*.33+z*.21)
def sea(x,z): # z: distance in front of the painter
    r=np.maximum(np.maximum(np.abs(x)-15,0)/9,np.maximum(np.maximum(-z-3,z-38),0)/9);k=np.clip(1-r,0,1);k=k*k*(3-2*k)
    m=k>0;o=swell(x,z)*np.exp(-np.maximum(np.hypot(x,z)-160,0)/160);o=np.array(o);t=tps(SP,SW,np.c_[x[m],z[m]]/10);o[m]=o[m]*(1-k[m])+np.clip(t,-1.8,9)*k[m];return o
def march(X,Y,lo,hi): # where does the line through a point of the picture meet the sea
    D=np.linspace(lo,hi,260);best=np.full(X.shape,1e9);d=np.full(X.shape,hi);hit=np.zeros(X.shape,bool)
    for q in D:
        x,y,_=pt(X,Y,q);g=y-sea(x.ravel(),np.full(x.size,q)).reshape(x.shape);n=~hit&(g<=0);d[n]=q;hit|=n;c=~hit&(np.abs(g)/q<best);best[c]=(np.abs(g)/q)[c];d[c]=q
    return d,hit
if __name__=='__main__':
    L,poly,g=masks();s=L.shape[1]/1000;no_overlap(L,s,lambda x,y:17.5 if x<300 else 19)
    ST=5.;H=H0/S;names=order;out=dict(F=F,HZ=HZ,E=E,H=H,W=1000,sea=dict(p=np.round(SP,4).tolist(),w=[float('%.7g'%v) for v in SW]),layers=[])
    gx=np.arange(-300,1301,ST);gy=np.arange(0,900,ST);X,Y=np.meshgrid(gx,gy);sdf={}
    for i,n in enumerate(order):
        m=(L==i).astype(np.uint8);sd=(cv2.distanceTransform(m,2,5)-cv2.distanceTransform(1-m,2,5))/s
        if n not in('sky','middle'): sd+=1.0  # the printed line belongs to what is in front
        sdf[n]=sd
    def rbf(ctrl,lam=.02): c=np.array(ctrl,float);w=tps_fit(c[:,:2]/100,c[:,2],lam);return tps(c[:,:2]/100,w,np.c_[X.ravel(),Y.ravel()]/100).reshape(X.shape)
    def inside(n,grow=0):
        q=cv2.remap(sdf[n].astype(np.float32),(X*s).astype(np.float32),(Y*s).astype(np.float32),1,borderMode=cv2.BORDER_CONSTANT,borderValue=-99);return q>-grow
    def polym(p): m=np.zeros(X.shape,np.uint8);cv2.fillPoly(m,[np.int32((np.array(p,float)-[gx[0],gy[0]])/ST)],1);return m>0
    def dt(m): return cv2.distanceTransform(np.pad(m.astype(np.uint8),1),2,5)[1:-1,1:-1]*ST
    b64=lambda a:__import__('base64').b64encode(a.tobytes()).decode()
    def add(n,d,t,m,**k):
        ys,xs=np.where(m);a,b,c,e=max(xs.min()-1,0),min(xs.max()+2,X.shape[1]),max(ys.min()-1,0),min(ys.max()+2,X.shape[0]);d,t,m=d[c:e,a:b],t[c:e,a:b],m[c:e,a:b];lo,hi=float(d[m].min()),float(d[m].max());d=np.clip(d,lo,hi);tm=float(max(t.max(),.01))
        out['layers'].append(dict(n=n,x=float(gx[a]),y=float(gy[c]),st=ST,w=int(b-a),h=int(e-c),lo=round(lo,3),hi=round(hi,3),tm=round(tm,3),d=b64(np.round((d-lo)/(hi-lo+1e-6)*65535).astype('<u2')),t=b64(np.round(t/tm*255).astype(np.uint8)),m=b64(np.packbits(m.ravel(),bitorder='little')),**k));print(n,m.sum(),'cells, distance %.1f-%.1f'%(lo,hi))
    G=10.
    # the sea sheets: exactly on the sea; along a crest, where the line misses, the nearest point
    def seasheet(n,lo,hi,sm=1.2):
        m=inside(n,G);d,hit=march(X,Y,lo,hi);print(n,'lines that miss the sea: %.1f%%'%(100*(~hit&m).sum()/m.sum()));w=m.astype(np.float32);
        blk=np.zeros(X.shape)
        for q in np.linspace(3,hi,240):
            x_,y_,_=pt(X,Y,q);g=sea(x_.ravel(),np.full(x_.size,q)).reshape(X.shape)-y_;g[(q>d*.965)|~m]=-9;blk=np.maximum(blk,g)
        b_=blk>.05;print('  hidden behind nearer water: %d cells, up to %.2f m'%(b_.sum(),blk.max()),(X[b_].mean().round(),Y[b_].mean().round()) if b_.any() else '')
        d=cv2.GaussianBlur((d*w).astype(np.float32),(0,0),sm)/np.maximum(cv2.GaussianBlur(w,(0,0),sm),1e-3);add(n,d,np.zeros_like(d),m,sea=1)
    seasheet('front',4,14.5);seasheet('middle',5,20.5);seasheet('swell',18.5,28.5)
    # the great wave: hollow. In front the claws, deep inside the blue
    wv=[(262,454,17.2),(120,440,16.4),(0,470,15.4),(400,398,18.2),(440,440,19),(480,458,19.6),(395,300,21),(300,330,20.5),(200,350,18.9),(100,345,17.3),(330,240,21.3),(330,180,21.1),(385,185,20.9),(420,205,20),(270,195,20.6),(395,250,21.3),
     (582,215,15.6),(560,280,15.2),(520,240,15.9),(500,170,16.8),(460,225,17),(480,260,16.6),(445,120,18.5),(400,85,19.5),(360,110,19.9),(300,135,20.2),(240,165,20.1),(345,150,20.5),(425,170,19),(180,255,19.3),(130,290,18.2),(230,260,20),(300,275,20.8),(350,290,21.1),(230,310,19.6),(20,295,16.6),(60,300,17),
     (385,57,20.4),(300,65,21),(200,120,21),(130,185,20),(66,250,18.4),(0,276,17.2),(430,78,19.6),(462,98,18.8),(497,125,17.8),(545,172,16.4),(480,520,20.6),(300,520,18.4),(100,520,16.6),(-120,345,15),(-120,440,13.6),(-250,440,12.6),(-250,520,12)]
    ext=inside('wave',G)|polym([(-2,276),(-90,306),(-180,360),(-270,450),(-285,520),(480,520),(480,458),(388,391),(320,384),(262,452),(150,405),(-2,398)]);d=rbf(wv);e=dt(ext);kx=np.clip((430-X)/180,0,1);kx=kx*kx*(3-2*kx);low=np.clip((Y-60)/330,0,1)
    t=np.minimum(e*.016,.8)*(1-kx)+kx*np.minimum(e*.034,1+7*low);add('wave',d,cv2.GaussianBlur(t.astype(np.float32),(0,0),1.5),ext)
    # boats: as wide as a hull of two metres, bow towards us or away
    def boat(n,ctrl,tk): m=inside(n,10);add(n,rbf(ctrl,.05),np.minimum(np.sqrt(np.maximum(dt(m)-3,0))*.28*tk,1.9*tk),m,boat=1)
    boat('boat1',[(409,510,12.7),(470,575,12.7),(560,610,12.9),(690,610,13.1),(800,585,13.4),(560,645,12.6),(700,630,12.8)],1)
    boat('boat2',[(551,462,28),(620,500,27.6),(700,490,27),(800,440,26),(870,385,25.2),(912,350,24.6)],1.3)
    boat('boat3',[(24,314,15.6),(90,395,15.3),(50,330,15.6)],.8);boat('boat3b',[(92,410,15.3),(236,452,15.9),(160,480,14.9),(200,440,15.6)],1)
    m=inside('back',10);add('back',np.full(X.shape,34.),np.minimum(dt(m)*.05,2),m)
    m=inside('fuji',10);add('fuji',np.where(Y<487,900.,900.),np.minimum(dt(m)*3,300),m)
    json.dump(out,open('out/hk.json','w'));js=json.dumps(out,separators=(',',':'));open('src/worlds/stage_hokusai.js','w').write('// made by tools/stage_hokusai.py: the print taken apart, with distances\nexport default '+js+'\n');print(len(js)//1024,'kB')
    # ---- pictures: the print, and for every layer how far a point is from its border (two pictures of three layers)
    TW=2600;cv2.imwrite('public/world/hokusai_print.webp',cv2.resize(im,(TW,round(TW*H0/W0)),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_WEBP_QUALITY,84])
    MW=1300;MH=round(MW*H0/W0);en=lambda n:np.clip(cv2.resize(sdf[n].astype(np.float32),(MW,MH),interpolation=cv2.INTER_AREA)*12+128,0,255).astype(np.uint8)
    pk=[['front','middle','swell'],['wave','back','fuji'],['boat1','boat2','boat3']]
    sdf['boat3']=np.maximum(sdf['boat3'],sdf['boat3b'])
    for i,q in enumerate(pk): cv2.imwrite(f'public/world/hokusai_m{i+1}.webp',cv2.merge([en(n) for n in q][::-1]),[cv2.IMWRITE_WEBP_QUALITY,101])
    # the sky without anything in front of it
    sk=(L==0).astype(np.uint8);k0=.5;sm=cv2.resize(im,(L.shape[1],L.shape[0]),interpolation=cv2.INTER_AREA).astype(np.float32);sk=cv2.erode(sk,np.ones((9,9)));dq=cv2.dilate(((sm[...,0]>sm[...,2]+8)|(sm.max(2)<100)).astype(np.uint8),np.ones((25,25)));dq[int(400*s):]=0;sk[dq>0]=0;q=np.zeros_like(sk);cv2.fillPoly(q,[np.int32(np.array([(20,38),(95,38),(95,222),(10,222)],float)*s)],1)
    sk[q>0]=0;w=sk.astype(np.float32);A=sm*w[...,None]
    # what is hidden: the average of its height in the picture, and close to the edge the colours next to it
    ok=(sk.sum(1)>40);rows=np.array([np.median(sm[y][sk[y]>0],axis=0) if ok[y] else [np.nan]*3 for y in range(len(sm))]);yy=np.where(ok)[0]
    for c in range(3): rows[:,c]=np.interp(np.arange(len(sm)),yy,rows[yy,c])
    rows=cv2.GaussianBlur(rows.astype(np.float32),(1,0),0,sigmaY=6) if False else cv2.GaussianBlur(rows.astype(np.float32)[:,None],(1,41),0)[:,0]
    acc=np.repeat(rows[:,None],sm.shape[1],1).astype(np.float32);wt=np.ones_like(w)
    for r in(60,20,6): a_,b_=cv2.GaussianBlur(A,(0,0),r,sigmaY=r*.3),cv2.GaussianBlur(w,(0,0),r,sigmaY=r*.3);k_=np.clip(b_*2.5,0,1)[...,None];acc=acc*(1-k_)+a_/np.maximum(b_,1e-4)[...,None]*k_
    f=acc/np.maximum(wt,1e-3)[...,None];rnd=np.random.RandomState(1);det=(sm-cv2.GaussianBlur(sm,(0,0),6));src=det[int(20*s):int(150*s),int(620*s):int(980*s)];det2=np.tile(src,(12,5,1))[:sm.shape[0],:sm.shape[1]]
    f=np.where(sk[...,None]>0,sm,f+det2);bl=cv2.GaussianBlur(w,(0,0),3)[...,None];sky=sm*np.minimum(bl,sk[...,None])+f*(1-np.minimum(bl,sk[...,None]))
    cv2.imwrite('public/world/hokusai_sky.webp',cv2.resize(np.clip(sky,0,255).astype(np.uint8),(1300,round(1300*H0/W0)),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_WEBP_QUALITY,82])
    # the inks
    LB=cv2.resize(im,(1000,round(H)),interpolation=cv2.INTER_AREA)
    for n,(a,b) in dict(navy=(300,190),navy2=(700,555),blue=(385,270),pale=(985,665),pale2=(230,480),white=(420,470),pink=(640,615),sand=(780,470),grey=(560,440)).items(): c=LB[b-2:b+3,a-2:a+3].reshape(-1,3).mean(0)[::-1];print(n,'#%02x%02x%02x'%tuple(int(v) for v in c))
    # ---- foam to go on with: pieces of the white and claws of the print, sewn together so that it repeats
    srcs=[im[int(b*S):int(d*S),int(a*S):int(c*S)] for a,b,c,d in[(250,470,395,600),(395,150,560,250),(20,440,340,570)]];ban=cv2.resize(((L!=5)&(L!=8)).astype(np.uint8)*255,(W0,H0));dk=((im[...,0].astype(int)-im[...,2]>40)&(im[...,2]<110)).astype(np.uint8)*255;bans=[np.dstack([ban,dk])[int(b*S):int(d*S),int(a*S):int(c*S)] for a,b,c,d in[(250,470,395,600),(395,150,560,250),(20,440,340,570)]];srcs=[cv2.resize(q,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA) for q in srcs];bans=[cv2.resize(q,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA) for q in bans];N,pz,ov=512,96,32;stp=pz-ov;n=N//stp;canvas=np.zeros((N+pz,N+pz,3),np.float32);done=np.zeros((N+pz,N+pz),bool);rnd=np.random.RandomState(5)
    def patch():
        while 1:
            k=rnd.choice(3,p=[.45,.25,.3]);q=srcs[k];y,x=rnd.randint(q.shape[0]-pz+1),rnd.randint(q.shape[1]-pz+1);b=bans[k][y:y+pz,x:x+pz]
            if b[...,0].max()<20 and b[...,1].mean()<34: return q[y:y+pz,x:x+pz].astype(np.float32)
    def cut(e): # cheapest path from top to bottom
        c=e.copy()
        for i in range(1,len(c)): l=np.r_[1e9,c[i-1,:-1]];r=np.r_[c[i-1,1:],1e9];c[i]+=np.minimum(np.minimum(l,c[i-1]),r)
        p=[int(np.argmin(c[-1]))]
        for i in range(len(c)-2,-1,-1): j=p[-1];a=max(0,j-1);p.append(a+int(np.argmin(c[i,a:j+2])))
        return p[::-1]
    for j in range(n+1):
        for i in range(n+1):
            y,x=j*stp,i*stp;old=canvas[y:y+pz,x:x+pz].copy();o=done[y:y+pz,x:x+pz].copy()
            if j==n: old[ov:]=canvas[ov:pz,x:x+pz] if False else old[ov:]
            best=None
            for _ in range(160):
                q=patch()
                if q.shape[:2]!=(pz,pz):continue
                er=((q-old)**2).sum(2)*o;sc=er.sum()
                if best is None or sc<best[0]:best=(sc,q,er)
            q,er=best[1],best[2];M=np.ones((pz,pz),np.float32)
            if i>0:
                for r,c in enumerate(cut(er[:,:ov])):M[r,:c]=0
            if j>0:
                for r,c in enumerate(cut(er[:ov].T)):M[:c,r]=0
            M=cv2.GaussianBlur(M,(0,0),.8);M[~o]=1;canvas[y:y+pz,x:x+pz]=old*(1-M[...,None])+q*M[...,None];done[y:y+pz,x:x+pz]=True
    T=canvas[:N+ov,:N+ov];w=np.linspace(0,1,ov)[:,None,None];T[:ov]=T[:ov]*w+T[N:N+ov]*(1-w);T=T[:N];w=w.transpose(1,0,2);T[:,:ov]=T[:,:ov]*w+T[:,N:N+ov]*(1-w);T=T[:,:N]
    cv2.imwrite('public/world/hokusai_foam.webp',T.astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,84]);cv2.imwrite('out/foam.jpg',np.tile(T.astype(np.uint8),(2,2,1)));cv2.imwrite('out/hk_sky.jpg',np.clip(sky,0,255).astype(np.uint8))
