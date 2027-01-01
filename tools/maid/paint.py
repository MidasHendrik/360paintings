"""The paint. Where he could see it: his own paint, per piece of clothing, so that no colour runs over onto something else.
Elsewhere: the colour of that same piece, the daylight of the kitchen as he painted light, and the same skin of paint."""
import numpy as np,pickle,cv2,ctypes,sys,parts,mh
from scipy.ndimage import gaussian_filter,distance_transform_edt as edt,map_coordinates,binary_erosion
import scipy.sparse as sp
from geo import *
WD='/home/claude/milk/w/';L_=ctypes.CDLL(WD+'ras.so');fp=np.ctypeslib.ndpointer(np.float32,flags='C');ip=np.ctypeslib.ndpointer(np.int32,flags='C')
L_.ras.argtypes=[fp,fp,ctypes.c_int,ip,ctypes.c_int,ip,ctypes.c_int,ctypes.c_int,fp,fp,ip,ctypes.c_int]
def ras(P_,A,T,idt,w,h,persp):
    Z=np.zeros((h,w),np.float32);o=np.zeros((h,w,A.shape[1]),np.float32);i=np.full((h,w),-1,np.int32);L_.ras(np.ascontiguousarray(P_,np.float32),np.ascontiguousarray(A,np.float32),A.shape[1],np.ascontiguousarray(T,np.int32),len(T),np.ascontiguousarray(idt,np.int32),w,h,Z,o,i,int(persp));return Z,o,i
def normals(V,T):
    u,inv=np.unique(np.round(V,5),axis=0,return_inverse=True);inv=inv.ravel();t=inv[T];n=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]);N=np.zeros((len(u),3))
    for k in range(3):np.add.at(N,t[:,k],n)
    N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-12;return N[inv]
def view(S,w=W,h=H):
    """what is where, seen from the spot: nearness and number"""
    V=[];T=[];I=[];k=0;names=list(S)
    for i,n in enumerate(names):v,t=S[n][:2];V.append(v);T.append(t+k);I.append(np.full(len(t),i));k+=len(v)
    V=np.vstack(V);q=px(V);P_=np.c_[q*[w/W,h/H],1/np.maximum(-V[:,2],1e-4)];P_[V[:,2]>-.05,2]=-1;Z,_,i=ras(P_,np.zeros((len(V),1)),np.vstack(T),np.concatenate(I),w,h,True);return Z,i,names
PG=dict(breads=[[(575,1395),(640,1440),(700,1425),(745,1420),(765,1390),(785,1372),(812,1385),(835,1410),(890,1398),(900,1440),(905,1455),(960,1450),(978,1480),(965,1530),(905,1528),(880,1520),(868,1560),(830,1568),(770,1565),(735,1555),(690,1560),(640,1565),(600,1550),(595,1500),(600,1460)]],
 loaf=[[(262,1470),(275,1430),(310,1402),(380,1392),(450,1396),(500,1412),(525,1450),(530,1480),(520,1505),(440,1518),(360,1520),(290,1505)]],
 basket=[[(108,1490),(130,1512),(250,1540),(330,1548),(420,1536),(520,1510),(600,1475),(622,1450),(628,1480),(610,1560),(575,1625),(520,1655),(420,1665),(300,1660),(200,1638),(150,1600),(120,1540)]],
 tankard=[[(325,1375),(315,1340),(320,1300),(335,1270),(345,1215),(360,1215),(370,1228),(460,1232),(470,1290),(490,1330),(500,1372),(440,1383),(380,1383)]],
 basketcloth=[[(150,1410),(165,1372),(190,1362),(240,1390),(325,1408),(280,1430),(262,1465),(180,1458),(145,1455)]],
 towel=[[(585,1650),(622,1590),(645,1562),(700,1555),(760,1565),(835,1580),(848,1640),(880,1690),(898,1760),(905,1830),(916,1930),(925,2050),(930,2150),(668,2150),(655,2000),(645,1850),(636,1730),(605,1676)]],
 hangbasket=[[(266,328),(300,336),(400,320),(440,328),(470,352),(545,398),(566,404),(568,500),(538,540),(498,640),(466,700),(440,686),(330,662),(266,632),(273,560),(287,480),(278,400)]],
 pail=[[(432,696),(480,686),(598,684),(606,760),(588,800),(576,860),(492,864),(482,820),(444,790)]],pictureframe=[[(240,2),(252,203),(287,246),(311,250),(313,2)]],
 table=[[(2,1600),(100,1560),(125,1600),(200,1655),(300,1680),(430,1684),(540,1672),(590,1676),(612,1720),(630,1850),(640,2000),(650,2150),(2,2150)],[(905,1560),(970,1540),(990,1570),(1060,1830),(1135,2150),(945,2150),(930,1900),(915,1760),(885,1660),(850,1590)]])
WOM=dict(skin=['face','armR','armL'],jacket=['jacket','neckShade'],cap=['cap'],collar=['collar'],greenL=['sleeveL'],cuffL=['cuffL'],greenR=['sleeveR'],cuffR=['cuffR'],redskirt=['red','red2'],blue=['blue','blue2'],blueroll=['blue'],bluestring=['blue'],shoes=[])
parts.jugP=[(553,1165),(563,1250),(590,1297),(630,1314),(700,1312),(790,1190),(762,1108),(690,1076),(640,1036),(606,1030),(598,1075),(562,1118)];parts.panP=[(500,1330),(535,1300),(700,1290),(840,1290),(862,1340),(835,1400),(760,1432),(600,1432),(535,1390)];parts.stoveP=[(1485,1830),(1610,1795),(1770,1815),(1775,1960),(1660,2030),(1490,1975)]
ALLP=[getattr(parts,k) for k in('cap','face','collar','jacket','sleeveL','cuffL','sleeveR','cuffR','armR','armL','blue','blue2','red','red2','jugP','panP')]+[p for k in('breads','loaf','basket','tankard','basketcloth','towel','hangbasket','pail','pictureframe','table') for p in PG[k]]
def painting():return cv2.imread(parts.PIC)[:,:,::-1].astype(np.float32)/255
def mask(n,ID,names):
    m=np.zeros((H,W),np.uint8);own=(ID==names.index(n)).astype(np.uint8)
    if n in WOM:
        for k in WOM[n]:cv2.fillPoly(m,[np.array(getattr(parts,k),np.int32)],1)
        if n=='collar':q=np.zeros_like(m);cv2.fillPoly(q,[np.array(parts.neckShade,np.int32)],1);m[q>0]=0
        if n=='jacket':q=np.zeros_like(m);cv2.fillPoly(q,[np.array([(1262,668),(1300,676),(1338,706),(1362,738),(1340,742),(1300,712),(1268,694)],np.int32)],1);m[q>0]=0   # the shadow of her cap: seen from elsewhere it is a stain
        # what hangs or stands in front of it
        if n=='redskirt':m&=cv2.dilate(own,np.ones((5,5)))
        return cv2.erode(m,np.ones((15,15)) if n=='redskirt' else np.ones((11,11)) if n in('blue','jacket','greenL') else np.ones((7,7)))
    if n in PG:
        for p in PG[n]:cv2.fillPoly(m,[np.array(p,np.int32)],1)
        if n=='table':
            for k in('basket','towel','breads'):
                for p in PG[k]:q=np.zeros_like(m);cv2.fillPoly(q,[np.array(p,np.int32)],1);m[cv2.dilate(q,np.ones((9,9)))>0]=0
        return cv2.erode(m,np.ones((3,3)))
    m=own.copy();
    if n in('wallB','wallL'):
        m=np.isin(ID,[names.index('wallB'),names.index('wallL')]).astype(np.uint8)
        for p in ALLP:q=np.zeros_like(m);cv2.fillPoly(q,[np.array(p,np.int32)],1);m[cv2.dilate(q,np.ones((19,19)))>0]=0
        m[1330:,:420]=0;m[:12]=0;m[:,-12:]=0;m[:,:12]=0
        if n=='wallL':m[:,:330]=cv2.erode(m,np.ones((25,25)))[:,:330]
    for k in('armR','armL','blue','blue2'):q=np.zeros_like(m);cv2.fillPoly(q,[np.array(getattr(parts,k),np.int32)],1);m[cv2.dilate(q,np.ones((5,5)))>0]=0
    if n in('jug','pan'):m[1232:1350,622:672]=0;m[1254:1350,655:672]=(own[1254:1350,655:672] if n=='pan' else 0)
    e={'glass':7,'jug':7,'pan':7,'wood':3,'stove':5,'lead':1,'dark':3,'stick':1,'stoveholes':1,'basketrim':3,'basketloop':3,'hangrim':3,'milk':3,'tiles':1,'firepot':3,'wallB':17,'wallL':9,'floor':15}.get(n,3);return cv2.erode(m,np.ones((e,e)))
def extend0(img,m):
    out=img*m[...,None];w=m.astype(np.float32);A=[(out,w)]
    while min(A[-1][1].shape)>2:a,b=A[-1];s=(max(1,b.shape[1]//2),max(1,b.shape[0]//2));A.append((cv2.resize(a,s,interpolation=cv2.INTER_AREA),cv2.resize(b,s,interpolation=cv2.INTER_AREA)))
    f=A[-1][0]/(A[-1][1][...,None]+1e-6)
    for a,b in A[-2::-1]:f=cv2.resize(f,(b.shape[1],b.shape[0]),interpolation=cv2.INTER_LINEAR);k=np.clip(b,0,1)[...,None];f=a+f*(1-k)
    return f
def extend(img,m,near=46):
    """the paint of one piece, going on beyond its edge: first as in a mirror at the edge, so that brush and weave go on, further away only the colour. Also gives how far beyond the edge"""
    out=img*m[...,None];w=m.astype(np.float32);A=[(out,w)]
    while min(A[-1][1].shape)>2:a,b=A[-1];s=(max(1,b.shape[1]//2),max(1,b.shape[0]//2));A.append((cv2.resize(a,s,interpolation=cv2.INTER_AREA),cv2.resize(b,s,interpolation=cv2.INTER_AREA)))
    f=A[-1][0]/(A[-1][1][...,None]+1e-6)
    for a,b in A[-2::-1]:f=cv2.resize(f,(b.shape[1],b.shape[0]),interpolation=cv2.INTER_LINEAR);k=np.clip(b,0,1)[...,None];f=a+f*(1-k)
    d,(iy,ix)=edt(m==0,return_indices=True);Y,X=np.where((d>0)&(d<near*1.6));my=np.clip(2*iy[Y,X]-Y,0,H-1);mx=np.clip(2*ix[Y,X]-X,0,W-1);g=m[my,mx]>0;r=f.copy();r[Y,X]=np.where(g[:,None],img[my,mx],img[iy[Y,X],ix[Y,X]]);R=cv2.GaussianBlur(r,(0,0),2.2);k=np.clip(d/10,0,1)[...,None]*.0;r=r*(1-k)+R*k
    e=np.clip((d-near*.55)/(near*.9),0,1);e=e*e*(3-2*e);return (r*(1-e[...,None])+f*e[...,None]).astype(np.float32),e.astype(np.float32)
def still_wall(img,m):
    """the bare wall, also behind her and behind the things: what he painted round it, carried on without a jump, and for the wall at the side only its soft light and dark"""
    k=8;w=cv2.resize(m.astype(np.float32),None,fx=1/k,fy=1/k,interpolation=cv2.INTER_AREA);a=cv2.resize(img*m[...,None],None,fx=1/k,fy=1/k,interpolation=cv2.INTER_AREA)/(w[...,None]+1e-6);fx=w>.5;f=extend0(img,m);f=cv2.resize(f,(w.shape[1],w.shape[0]),interpolation=cv2.INTER_AREA);g=np.log(np.maximum(np.where(fx[...,None],a,f),.01))
    g0=np.stack([gaussian_filter(g[...,i]*fx,1.5)/(gaussian_filter(fx.astype(np.float32),1.5)+1e-6) for i in range(3)],-1);g=np.where(fx[...,None],g0,g)
    for _ in range(9000):q=np.pad(g,((1,1),(1,1),(0,0)),mode='edge');q=.25*(q[2:,1:-1]+q[:-2,1:-1]+q[1:-1,2:]+q[1:-1,:-2]);g=np.where(fx[...,None],g,q)
    return np.exp(cv2.resize(g.astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC))
def calm(img):
    """without the fine pale cracks that run through the dark parts: they are of the canvas, not of her kitchen"""
    L=(img@np.array([.3,.59,.11],np.float32));u=(np.clip(L,0,1)*255).astype(np.uint8);md=cv2.medianBlur(u,11).astype(np.float32)/255;up=cv2.erode(u,np.ones((1,7),np.uint8));d=L-md;tall=cv2.morphologyEx((d>.03).astype(np.uint8),cv2.MORPH_OPEN,np.ones((9,1),np.uint8));tall=cv2.dilate(tall,np.ones((5,3),np.uint8))
    def fix(m):
        m=cv2.dilate(m.astype(np.uint8),np.ones((3,3)));w=(1-m).astype(np.float32);s=3.;f=np.stack([cv2.GaussianBlur(img[...,i]*w,(0,0),s) for i in range(3)],-1)/(cv2.GaussianBlur(w,(0,0),s)[...,None]+1e-4);return np.where(m[...,None]>0,f,img).astype(np.float32)
    return fix((((d>.022+.05*md)&(tall>0))|(d>.050+.16*md))&(md<.36)),fix((d>.025+.06*md)&(tall>0)&(md<.36))
CLOTH=('table','towel','redskirt','blue','blueroll','bluestring','wallL','wallB','floor');HALF=('greenL','greenR','cuffL','cuffR','basket','tankard','pan','wood','pictureframe','jug','stove','basketcloth','hangbasket','skin')
parts.neckShade=[(1112,699),(1150,684),(1176,657),(1206,619),(1233,602),(1240,655),(1200,690),(1150,725),(1122,706)]
TILE=dict(jacket=(1050,900,150),cap=(1085,392,54),blue=(1310,1730,190),blueroll=(1310,1730,190),bluestring=(1310,1730,190),skin=(1150,500,110),redskirt=(1275,2040,110),collar=(1070,735,50),table=(250,1900,220),jug=(745,1140,56),pan=(700,1395,44),towel=(700,1610,64),loaf=(400,1450,70),tankard=(420,1345,56))
def tile(img,m,s=14,at=None):
    """the skin of the paint alone: brush, weave and cracks, without light and form; a piece that repeats, mirrored"""
    l=np.log(.03+img);k=m.astype(np.float32);b=np.stack([gaussian_filter(l[...,i]*k,s) for i in range(3)],-1)/(gaussian_filter(k,s)[...,None]+1e-4);h=(l-b)*k[...,None];n=min(224,int(edt(np.pad(m,1)).max()*1.25));
    best=None;c=cv2.boxFilter(k,-1,(n,n));y,x=np.unravel_index(np.argmax(c+gaussian_filter(k,40)*.02),c.shape);y=np.clip(y,n//2,H-n//2-1);x=np.clip(x,n//2,W-n//2-1)
    if at:x,y,n=at
    t=h[y-n//2:y+n//2,x-n//2:x+n//2];t=t-t.mean((0,1));return np.clip(t,-.55,.55)
def mirror(t,u,v):
    n,m=t.shape[:2];f=lambda a,k:np.abs((a%(2*k-2))-(k-1));return np.stack([map_coordinates(t[...,i],[f(v,n),f(u,m)],order=1) for i in range(t.shape[2])],-1)
def smoothgraph(V,T):
    u,inv=np.unique(np.round(V,5),axis=0,return_inverse=True);inv=inv.ravel();t=inv[T];n=len(u);I=np.r_[t[:,0],t[:,1],t[:,2]];J=np.r_[t[:,1],t[:,2],t[:,0]];A=sp.coo_matrix((np.ones(len(I)),(I,J)),(n,n)).tocsr();A=((A+A.T)>0).astype(np.float64);d=np.asarray(A.sum(1)).ravel();d[d==0]=1;return sp.diags(1/d)@A,inv,n
def light(L,V,T,it=3):
    A,inv,n=smoothgraph(V,T);c=np.bincount(inv,minlength=n);l=np.stack([np.bincount(inv,L[:,i],n)/c for i in range(3)],1);y=l.mean(1);av=A@(A@y);bad=y<.30*av
    for _ in range(6):w=(~bad).astype(float);sw=A@w;f=(A@(l*w[:,None]))/np.maximum(sw,1e-6)[:,None];k=bad&(sw>0);l[k]=f[k];bad=bad&~k
    for _ in range(it):l=.4*l+.6*(A@l)
    return l[inv]
CLEAN=None;WALL={};KK={};MT={};ALB={}
for k in('plaster','white','whitebrick','tile','stone','delft','ceiling'):MT[k]=(1660,900,260)
for k in('boards','beam','frame','chestwood','chestdark','stovewood','stovelid','greenwood','redwood','ebony','pegs'):MT[k]=(120,935,110)
for k in('red','cloak','apple','comb'):MT[k]=(1275,2040,110)
for k in('linen','greycloth'):MT[k]=(1070,735,50)
for k in('soot','iron','hen','cat','leaf','rooftile','brick','yardbrick','clinker','front0','front1','front2','front3','floor'):MT[k]=(1600,2075,120)
MT.update(stoneware=(420,1345,56),brass=(530,770,60),jug=(745,1140,56),pot=(745,1140,56),towel=(1310,1730,190),straw=(400,1450,70),water=(1310,1730,190))
AMP=dict(cap=.5,jug=.5,pan=.6,greenR=.7,tankard=.5,hearth=.8,skin=.8)
def bricks(P_,N_,l,bl,bh,col,mort,jit=.16,lim=.055,seed=0):
    """courses on walls, or stones set on edge in a floor"""
    fl=np.abs(N_[:,1])>.7;u=np.where(fl,P_[:,0],np.where(np.abs(N_[:,0])>np.abs(N_[:,2]),P_[:,2],P_[:,0]));v=np.where(fl,P_[:,2],P_[:,1]);r=np.floor(v/bh);x=u/bl+.5*(r%2);c=np.floor(x);h=np.modf(np.abs(np.sin(r*127.1+c*311.7+seed)*43758.5453))[0];h2=np.modf(np.abs(np.sin(r*269.5+c*183.3+seed)*23421.63))[0];a=np.minimum(x-c,1-x+c)*bl;b=np.minimum(v/bh-r,1-v/bh+r)*bh;m=np.clip((np.minimum(a,b)-lim*bh)/(.05*bh),0,1)[:,None];k=col*(1+jit*2*(h-.5))[:,None]*np.stack([1+.10*(h2-.5),1+0*h2,1-.16*(h2-.5)],1);return k*m+mort*(1-m)
AMPM=dict(linen=.28,brass=.45,towel=.6,greycloth=.4,chestwood=.28,chestdark=.28,floor=.6,stovewood=.7,greenwood=.55,beam=.7,boards=.7,clinker=.55,yardbrick=.4,brick=.4,front0=.4,front1=.4,front2=.4,front3=.4,soot=.5,water=.5,cat=.6,hen=.6,leaf=.8)
TONE={};DEF=dict(redskirt=(.34,.10,.08),shoes=(.17,.12,.09),pewter=(.5,.49,.46),ash=(.52,.47,.43),picture=(.20,.16,.12),milk=(.86,.85,.80),lead=(.31,.28,.24),glass=(.8,.8,.78),tiles=(.62,.60,.58),firepot=(.58,.24,.13),basketloop=(.66,.50,.30),bluestring=(.10,.24,.52))
def her_extra(n,c,P_,l,J):return c
def group(g,D,U,Lt,ID,Zs,names,img):
    S=D[g];u=U[g];w,h=u['w'],u['h'];out=np.zeros((h,w,3),np.float32);done=np.zeros((h,w),np.uint8);J=pickle.load(open(WD+'joints.pkl','rb'));pz=np.load('pose.npy');rep={}
    import pose;hp=pickle.load(open(WD+'head.pkl','rb'))
    for n in u['names']:
        V,T,mat=S[n];vm,idx,uv=u['U'][n];Lw=None
        if n in('tiles','tiles2'):
            from scipy.spatial import cKDTree
            w_='wallB' if n=='tiles' else 'wallR';vw=D['shell'][w_][0];q=cKDTree(vw).query(V*[1,0,1]+[0,.24,0],k=4)[1];Lt={**Lt,n:np.nan_to_num(Lt[w_])[q].mean(1)*.9}
        li=np.nan_to_num(light(np.nan_to_num(Lt[n]),V,T),nan=.1);N=normals(V,T)
        # ---- his paint for this piece
        m=mask(n,ID,names) if n in names else np.zeros((H,W),np.uint8);hasp=m.sum()>150 and n not in('lead','glass') and g!='rest';
        if n in('blue','blueroll'):m=(m&(~((img.mean(-1)>.34)&(img.max(-1)-img.min(-1)<.22))).astype(np.uint8));m=cv2.erode(m,np.ones((3,3)))
        if n in('wood',):m=m&(img.mean(-1)<.42).astype(np.uint8)
        if n=='breads':m=m&((img[...,0]>img[...,2]*1.12)&(img.mean(-1)>.17)).astype(np.uint8);m=cv2.medianBlur(m,5);m=cv2.erode(m,np.ones((3,3)))
        im0=CLEAN[0] if n in CLOTH else CLEAN[1] if n in HALF else img;src,ext=extend(im0,m) if hasp else (None,None)
        if n in('wallB','wallL') and hasp:
            sw=still_wall(im0,m);e_=np.clip((edt(m==0)-4)/26,0,1).astype(np.float32);src=(src*(1-e_[...,None])+sw*e_[...,None]).astype(np.float32);ext=e_
            WALL[n]=np.stack([cv2.GaussianBlur(np.log(np.maximum(sw[...,i],.01)),(0,0),9 if n=='wallL' else 3) for i in range(3)],-1)
            WALL[n+'far']=np.stack([cv2.GaussianBlur(WALL[n][...,i],(0,0),90) for i in range(3)],-1)
            if n=='wallL':src=np.exp(np.stack([cv2.GaussianBlur(np.log(np.maximum(sw[...,i],.01)),(0,0),9) for i in range(3)],-1));ext=np.ones_like(ext)
        til=None;til=tile(im0,m,at=TILE.get(n)) if hasp and n not in('tiles','wallB','wallL','floor') else tile(CLEAN[0],np.ones((H,W),np.uint8),at=MT[mat]) if mat in MT and mat!='tile' else np.zeros((8,8,3),np.float32);til=til*AMP.get(n,AMPM.get(mat,1.) if g!='her' else 1.)
        def seen(P_,N_):
            v=np.array([0,E,0])-P_;v/=np.linalg.norm(v,axis=1,keepdims=True);f=np.einsum('ij,ij->i',v,N_);q=px(P_);z=1/np.maximum(-P_[:,2],1e-4);o=(P_[:,2]<-.3)&(q[:,0]>1)&(q[:,1]>1)&(q[:,0]<W-2)&(q[:,1]<H-2);a=np.zeros(len(P_));ii=np.where(o)[0];zz=map_coordinates(Zs,[q[ii,1]-.5,q[ii,0]-.5],order=0);a[ii]=1 if n in('wallB','wallL') else np.clip(1-(1/z[ii]-1/np.maximum(zz,1e-4)-.006)/.010,0,1);eb=np.clip((np.minimum(np.minimum(q[:,0],W-q[:,0]),np.minimum(q[:,1],H-q[:,1]))-(10 if g=='shell' else 0))/(70. if n=='wallB' else 16. if g=='shell' else 24.),0,1);return f,q,a*o*eb*eb*(3-2*eb)
        fv,qv,av=seen(V,N);li=1.25*(1-np.exp(-li/1.25));l=np.maximum(li,.004);col=lambda q:np.stack([map_coordinates(src[...,i],[q[:,1]-.5,q[:,0]-.5],order=1,mode='nearest') for i in range(3)],-1)
        gam=.36 if g in('shell','rest') else .45;a=np.array(DEF.get(n,OWN.get(mat,np.array(ALB.get(mat,(.4,.4,.4)))**.47*.93)))
        if hasp:
            in_=map_coordinates(m.astype(np.float32),[qv[:,1],qv[:,0]],order=0,mode='constant');ok=(fv>.3)&(av>.6)&(in_>.5)
            if ok.sum()>30:
                sb=np.stack([gaussian_filter(src[...,i],4) for i in range(3)],-1);c=np.stack([map_coordinates(sb[...,i],[qv[ok,1],qv[ok,0]],order=1) for i in range(3)],-1);lc=np.log(np.maximum(c,.02));ll=np.log(l[ok].mean(1));X=np.c_[np.ones(len(ll)),ll-ll.mean()];b=np.linalg.lstsq(X,lc.mean(1),rcond=None)[0];gam=float(np.clip(b[1],.34,.60));a=np.exp((lc-gam*ll[:,None]).mean(0))
                if n in DEF and n not in('redskirt','firepot','basketloop','bluestring'):a=np.array(DEF[n])
            elif n not in DEF and mat not in OWN:a=src[m>0].mean(0)/.6**gam
        rep[n]=(round(gam,2),a.round(2).tolist(),int(m.sum()));L0=l/np.maximum(l.mean(1,keepdims=True),1e-4);own=lambda l_:a*np.maximum(l_.mean(1,keepdims=True),.004)**gam*np.clip(l_/np.maximum(l_.mean(1,keepdims=True),1e-4),.6,1.5)**(.14 if g=='rest' else .35)
        ov=own(l);k=np.zeros((len(V),3))
        if hasp:
            wv=(np.clip((fv-.03)/.08,0,1) if g=='shell' else np.clip((fv-.22)/.25,0,1))*av;pv=col(qv);r=np.log(np.maximum(pv,.015))-np.log(np.maximum(ov,.015));A,inv,nn=smoothgraph(V,T);cnt=np.bincount(inv,minlength=nn);r=np.stack([np.bincount(inv,r[:,i],nn)/cnt for i in range(3)],1);wb=np.bincount(inv,wv,nn)/cnt;f=r*wb[:,None]
            for _ in range(1500 if g=='shell' else 420):f=np.where(wb[:,None]>.5,r,(.9996 if g=='shell' else .9975)*(A@f))
            if n in('tiles','breads'):rm=(r*wb[:,None]).sum(0)/max(wb.sum(),1e-3);rm=rm*0+rm.mean() if n=='tiles' else rm;f=np.where((np.abs(f).sum(1)<1e-4)[:,None],rm,f);KK[n]=rm
            k=np.clip(f,-1.4,1.4)[inv]*(0 if n=='wallL' else 1)
        if n in('collar','cap'):k=k.mean(1,keepdims=True)*np.ones(3)
        if n=='tiles2':k=k+KK.get('tiles',0)*.35
        # ---- every point of the sheet
        pu=np.c_[uv*[w,h],np.ones(len(uv))] if uv.max()<=1.001 else np.c_[uv,np.ones(len(uv))];At=np.c_[V[vm],N[vm],l[vm],k[vm]];Z,o,_=ras(pu,At,idx,np.zeros(len(idx)),w,h,False);Y,X=np.where(Z>0);o=o[Y,X];P_=o[:,:3].astype(np.float64);N_=o[:,3:6];N_/=np.linalg.norm(N_,axis=1,keepdims=True)+1e-9;lt=o[:,6:9];kk=o[:,9:12];c=own(lt)
        # skin of the paint from three sides, the strongest wins softly
        an=np.abs(N_)**6;an/=an.sum(1,keepdims=True);s=1550.;t=sum(an[:,[i]]*mirror(til,P_[:,2 if i==0 else 0]*s+i*37,P_[:,1 if i!=1 else 2]*s+i*91) for i in range(3)) if til.shape[0]>16 else 0
        c=piece(n,c,P_,N_,lt,J,hp);c=surface(mat,n,c,P_,N_,lt,a,own);cc=np.exp(np.log(np.maximum(c,.012))+kk+t*1.0)
        if n in('wallB','wallL') and hasp:
            q=px(P_);ou=np.maximum(np.maximum(np.maximum(-q[:,0],q[:,0]-W),np.maximum(-q[:,1],q[:,1]-H)),0);ou=np.where(P_[:,2]<-.9,ou,9e9);wf=np.clip(1-ou/(900 if n=='wallB' else 800),0,1);wf=(wf*wf*(3-2*wf))[:,None];x0,x1,y0,y1=(12,W-13,12,H-13) if n=='wallB' else (34,300,660,1320);sm=lambda w_,X_,Y_:np.stack([map_coordinates(w_[...,i],[Y_,X_],order=1) for i in range(3)],-1);X_,Y_=np.clip(q[:,0],x0,x1),np.clip(q[:,1],y0,y1);fa=np.clip(np.hypot(q[:,0]-X_,q[:,1]-Y_)/260,0,1)[:,None];lw=sm(WALL[n],X_,Y_)*(1-fa)+sm(WALL[n+'far'],X_,Y_)*fa;cc=np.exp(np.log(np.maximum(cc,.01))*(1-wf)+(lw+t*.9)*wf)
        if hasp:
            f,q,av_=seen(P_,N_);f=f*0+1 if n in('wood','pictureframe','stove') else f;wt=np.clip((f-.02)/.07,0,1) if n in('wallL','wallB','wood','glass','lead','pictureframe','picture','dark') else np.clip((f-.13)/.20,0,1);wt=wt*wt*(3-2*wt)*av_*(n!='wallL');ex=map_coordinates(ext,[q[:,1]-.5,q[:,0]-.5],order=1,mode='nearest')[:,None];p=col(q)*np.exp(t*ex*.9);cc=p*wt[:,None]+cc*(1-wt[:,None])
        out[Y,X]=cc;done[Y,X]=1
    # colour runs on a little over the edges of every patch
    d,(iy,ix)=edt(done==0,return_indices=True);out=np.where((d<9)[...,None],out[iy,ix],out[iy,ix]*0+.3);return np.clip(out,0,1),rep
OWN=dict(linen=(.80,.74,.62),red=(.44,.17,.14),plaster=(.80,.765,.69),white=(.80,.76,.68),boards=(.46,.39,.30),beam=(.36,.29,.21),floor=(.50,.27,.18),stone=(.58,.54,.47),jug=(.58,.33,.25),stoneware=(.30,.35,.46),frame=(.36,.29,.20),ebony=(.17,.14,.12),soot=(.17,.145,.125),iron=(.21,.20,.19),fire=(.95,.50,.18),front0=(.60,.42,.33),front1=(.50,.35,.28),front2=(.69,.58,.45),front3=(.47,.31,.25),yardbrick=(.52,.37,.29))
RAMP=np.array([[10,1.5,9],[25,1.1,12.9],[31,1.8,12.6],[56,1.4,16.4],[70,.2,13.5],[82,-1.,10.],[86,-.7,9.5],[100,-.3,6]])
def lime(c,k=.8):
    """white walls: as dark or light as the day makes them, in the colours he gave to lime in shade and in light"""
    q=cv2.cvtColor(np.clip(c,0,1).astype(np.float32)[None],cv2.COLOR_RGB2LAB)[0];q[:,1]=q[:,1]*(1-k)+k*np.interp(q[:,0],RAMP[:,0],RAMP[:,1]);q[:,2]=q[:,2]*(1-k)+k*np.interp(q[:,0],RAMP[:,0],RAMP[:,2]);return np.maximum(cv2.cvtColor(q[None],cv2.COLOR_LAB2RGB)[0],.004)
def surface(mat,n,c,P_,N_,l,a,own):
    c=surface_(mat,n,c,P_,N_,l,a,own)
    if mat in('plaster','white','ceiling','whitebrick'):c=lime(c,.8 if n!='houseback' else .65)
    elif n=='collar':c=lime(c,.7)
    elif n in INDOOR:c=c*np.array([1.03,1.,.88])
    return c
INDOOR=set()
def surface_(mat,n,c,P_,N_,l,a,own):
    sh=c/np.maximum(a,1e-3)
    if n=='glass':
        # old panes: each a little different, with waves in it; the grey light of the street behind
        i=np.floor(P_[:,2]/.135);j=np.floor(P_[:,1]/.18);h=np.modf(np.abs(np.sin(i*127.1+j*311.7)*43758.5))[0];w=np.sin(P_[:,1]*31+3*np.sin(P_[:,2]*23+i*3))*np.sin(P_[:,2]*37+2*np.sin(P_[:,1]*19+j*5));k=.90+.10*h+.022*w-.10*np.clip((1.75-P_[:,1])/.5,0,1);return np.array([.86,.845,.79])*k[:,None]
    if mat in('yardbrick','brick','front0','front1','front2','front3'):
        far=n[:6] in('fronts','gables') or n in('fronts','gables','chimneys','neighbours','quay','bridge');q=bricks(P_,N_,l,.225 if not far else .42,.068 if not far else .13,np.array(a),(np.array([.56,.50,.41]) if not far else np.array(a)*1.22),.13 if not far else .10,.06,3);return q*sh
    if mat=='clinker':return bricks(P_,N_,l,.19,.062 if n=='yardfloor' else .30,np.array(a),np.array(a)*.72,.14,.05)*sh
    if mat=='whitebrick':return bricks(P_,N_,l,.225,.068,np.array(a),np.array(a)*.86,.05,.07)*sh
    if mat=='floor':
        # large worn tiles, hardly visible
        T_=.235;u=P_[:,0]/T_;v=P_[:,2]/T_;i,j=np.floor(u),np.floor(v);h=np.modf(np.abs(np.sin(i*127.1+j*311.7)*43758.5))[0];e=np.minimum(np.minimum(u-i,1-u+i),np.minimum(v-j,1-v+j))*T_;k=(.94+.12*h)*(1-.20*np.exp(-(e/.0028)**2));far=np.clip((np.hypot(P_[:,0]-.9,P_[:,2]+3.2)-1.0)/1.2,0,1);return c*(1+(k-1)*far)[:,None]
    if mat in('boards','beam','chestwood','stovewood','stovelid','greenwood','redwood') and n not in('stove',):
        ax=np.ptp(P_,axis=0).argmax() if n in('beams','ceiling') else None;g=np.sin(P_[:,1]*230+6*np.sin(P_[:,0]*7+P_[:,2]*5))*.5+np.sin((P_[:,0]+P_[:,2])*310+5*np.sin(P_[:,1]*6))*.5;c=c*(1+.07*g)[:,None]
        if mat=='boards':u=P_[:,2]/.21;i=np.floor(u);e=np.minimum(u-i,1-u+i)*.21;h=np.modf(np.abs(np.sin(i*91.7)*4375.5))[0];c=c*((.86+.26*h)*(1-.5*np.exp(-(e/.004)**2)))[:,None]
        return c
    if mat=='delft':
        s=.5+.5*np.sin(P_[:,0]*260+4*np.sin(P_[:,1]*90))*np.sin(P_[:,1]*240+4*np.sin(P_[:,2]*110));k=np.clip((s-.66)/.12,0,1)[:,None];return c*(1-k)+np.array([.20,.30,.52])*sh*k
    if mat=='cat':s=np.sin(P_[:,0]*150+P_[:,2]*60+2.5*np.sin(P_[:,1]*70));return c*(1-.34*np.clip(s,0,1))[:,None]
    if mat=='hen':s=np.sin(P_[:,2]*260+np.sin(P_[:,0]*300)*1.5)*np.sin(P_[:,1]*240);return c*(1+.10*s)[:,None]
    if n=='treetops':
        # the crown in dabs, light ones over dark ones, each with its own green
        v=np.full(len(P_),.62);hue=np.zeros(len(P_))
        for s_,sd,lo,hi in((4.5,0.,.55,.85),(6.5,3.7,.75,1.15),(8.5,8.1,1.0,1.5)):
            q=P_*s_+sd;i0=np.floor(q)
            for dx in(-1,0,1):
                for dy in(-1,0,1):
                    for dz in(-1,0,1):
                        i=i0+[dx,dy,dz];r=lambda k:np.modf(np.abs(np.sin(i@np.array([127.1,311.7,74.7])+k*19.19)*43758.5453))[0];d=(q-i-np.stack([r(1),r(2),r(3)],1))*[1,1.5,1];e=np.linalg.norm(d,axis=1)<.34+.16*r(4);w=e&(r(5)<(.9 if s_<5 else .55));v=np.where(w,lo+(hi-lo)*r(6),v);hue=np.where(w,r(7)-.5,hue)
        return c*np.stack([v*(1+.35*hue),v*(1+.10*hue),v*(1-.30*hue)],1)
    if mat=='leaf':h=np.sin(P_[:,0]*23+P_[:,1]*31+P_[:,2]*17);d=np.sin(P_[:,0]*61+5*np.sin(P_[:,1]*17))*np.sin(P_[:,1]*57+4*np.sin(P_[:,2]*19));return c*np.stack([1+.20*h+.22*d,1+.10*h+.20*d,1-.05*h+.10*d],1)
    if mat=='rooftile':return c*(1+.16*np.sin(P_[:,2]*18)*np.sign(np.sin(P_[:,0]*14)))[:,None]
    return c
def head_local(P_,hp):return (P_-hp['o'])@hp['R']
def piece(n,c,P_,N_,l,J,hp):
    if n=='skin':
        q=head_local(P_,hp);hd=(np.abs(q)<.16).all(1)&(q[:,1]>-.10);line=np.interp(q[:,2],[-.06,-.03,0,.035,.060,.080],[-.07,-.03,.030,.066,.090,.110]);h=np.clip((q[:,1]-line)/.006+.5,0,1)*hd;s=.75+.35*np.sin((q[:,0]*310+q[:,2]*160)+2*np.sin(q[:,1]*60));c=c*(1-h[:,None])+np.array([.20,.13,.085])*np.maximum(l.mean(1,keepdims=True),.02)**.45*s[:,None]*h[:,None]
        # lips and the red of cheeks, also where he only showed shade
        lp=np.exp(-((q[:,0]/.021)**2+((q[:,1]+.005-.0)/.0085)**2+((q[:,2]-.098)/.02)**2));return c*(1-.0*lp[:,None])
    if n=='tiles':
        T_=.1385;u=(P_[:,0]+.36-.02)/T_;i=np.floor(u).astype(int);u=u-i;v=P_[:,1]/T_;im=painting();C=[(1462,1840),(1762,1808),(1866,1826)];k=(i*7+i//3)%5;g=np.ones((len(P_),3))
        for j,(cx,cy) in enumerate(C):
            m=(k==j)&(np.abs(u-.5)<.36)&(np.abs(v-.5)<.38);w_=im[cy-46:cy+46,cx-46:cx+46];b=np.median(w_,(0,1));q=np.clip(np.stack([map_coordinates(w_[...,c_],[(.5-v[m])*104+46,(u[m]-.5)*104+46],order=1,mode='nearest') for c_ in range(3)],-1)/b,.25,1.05);g[m]=q
        return c*g*(.93+.10*np.sin(i*12.9898)*np.sin(i*4.1))[:,None]
    if n=='jacket':
        # seams the painter did not show: two that shape the back, and where the sleeves are set in, sewn like the ones in front
        fd=J['f'];o=J['spine03'];sd=np.cross([0,1,0],fd);x=(P_-o)@sd;z=(P_-o)@fd;y=P_[:,1]-1.04;bk=z<.02;d=np.full(len(P_),9.)
        for sg in(-1,1):d=np.minimum(d,np.where(bk&(y<.20),np.abs(x-sg*(.040+.30*np.clip(y,0,1)**1.35)),9))
        d=np.minimum(d,np.where(bk&(y<.215),np.abs(x),9));g=1-.38*np.exp(-(d/.0011)**2)+.16*np.exp(-((d-.0032)/.0014)**2);c=c*g[:,None]
        for k in 'LR':
            a,b=J['upperarm01.'+k],J['lowerarm01.'+k];u=(b-a)/np.linalg.norm(b-a);s=(P_-a)@u;r=P_-a-np.outer(s,u);e=np.abs(s+.012);an=np.arctan2(r@fd,r[:,1])*np.linalg.norm(r,axis=1);dt=.5+.5*np.sign(np.sin(an*2*np.pi/.0075));m=np.clip((.100-np.linalg.norm(P_-a,axis=1))/.008,0,1)
            c=c*(1-.30*np.exp(-((e-.0042)/.0012)**2)*m)[:,None];q=np.exp(-(e/.0021)**4)*m*.75;c=c*(1-q[:,None])+(np.array([.62,.30,.20])*(.55+.45*dt)[:,None]*np.maximum(l.mean(1,keepdims=True),.02)**.35)*q[:,None]
    return c
if __name__=='__main__':
    import bake,rest;ALB.update(bake.AL);ALB.update(rest.AL);D=pickle.load(open(WD+'scene.pkl','rb'));U=pickle.load(open(WD+'uv.pkl','rb'));Lt=pickle.load(open(WD+'light.pkl','rb'));S={**D['her'],**D['things'],**D['shell'],**{k:v for k,v in D['rest'].items() if not k.startswith('hen')}};INDOOR.update(k for k in D['rest'] if k not in rest.OUT);INDOOR.update(('beams','ceiling'));img=painting();CLEAN=calm(img);Zs,ID,names=view(S);np.savez_compressed(WD+'view.npz',Z=Zs,ID=ID,names=names)
    for g in(sys.argv[1:] or ['her','things','shell','rest']):
        o,rep=group(g,D,U,Lt,ID,Zs,names,img);print(g,rep);cv2.imwrite(WD+f'atlas_{g}.png',(o[:,:,::-1]*255+.5).astype(np.uint8))
