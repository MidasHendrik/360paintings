"""Second round for the Milkmaid: no picture on anything. Her face with its own lids, brows and lips, the seams and lacing of her jacket as real thread, more things in the kitchen;
daylight baked per point, colours as cards measured per piece, and everything packed for src/worlds/milkmaid.js.  python3 fine.py [samples]  (after scene.py)"""
import numpy as np,pickle,sys,os,json,cv2,trimesh,struct,gzip
H_=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H_)
WD='/home/claude/milk/w/'
import geo
from geo import *
def people():
    """the tools of tools/people under another name: both folders have files that are called the same"""
    import importlib
    keep={n:sys.modules.pop(n,None) for n in('mh','vol','wear','pack','sim','body')};sys.path.insert(0,H_+'/../people');kit=importlib.import_module('kit');pk=importlib.import_module('pack');sys.path.pop(0);own={n:sys.modules.pop(n,None) for n in keep};sys.modules.update({n:m for n,m in keep.items() if m});return kit,pk,own
K,PK,OWN=people();tube,spline,lathe,ball,noise,unit=K.tube,K.spline,K.lathe,K.ball,K.noise,K.unit
def ray(V,T,px_):
    """where the line of sight through a point of the picture meets a piece"""
    m=trimesh.Trimesh(V,T,process=False);o=np.array([0,E,0.]);d=np.array([P(x,y,1.)-o if 0 else np.array([(x-CX)/F,-(y-HZ)/F,-1.]) for x,y in px_]);loc,i,t=m.ray.intersects_location(np.tile(o,(len(d),1)),d,multiple_hits=False);R=[None]*len(d)
    for l,k,f in zip(loc,i,t):R[k]=(l,f)
    N=m.face_normals;return [r and (r[0],N[r[1]]*np.sign(N[r[1]]@(o-r[0]))) for r in R]
def along(V,T,pts,n):
    """a line read in the picture, laid on the cloth"""
    q=spline([[x,y,0] for x,y in pts],n)[:,:2];h=[r for r in ray(V,T,q) if r];return np.array([a for a,b in h]),np.array([b for a,b in h])
def face(S):
    """colour of the face: brows, lids, cheeks, lips; lashes that lie on her cheeks"""
    f=pickle.load(open(WD+'fit.pkl','rb'));Y=f['Y'];sys.modules.update({});V,T,m=S['skin'];import mh as M;V0,Fs,Gr=M.load_obj()[:3];hd=pickle.load(open(WD+'head.pkl','rb'));R=hd['R'].T if abs(np.linalg.det(hd['R'])-1)<.01 else hd['R'].T;o=hd['o']
    # her own axes: x to her left, y up, z forward
    le=np.unique(np.concatenate([v for v,g in zip(Fs,Gr) if g=='helper-l-eye']));re=np.unique(np.concatenate([v for v,g in zip(Fs,Gr) if g=='helper-r-eye']));cl,cr=Y[le].mean(0),Y[re].mean(0);tt=np.unique(np.concatenate([v for v,g in zip(Fs,Gr) if g=='helper-upper-teeth']));mo=Y[tt].mean(0);x=unit(cl-cr);up=unit((cl+cr)/2-mo);up=unit(up-x*(up@x));z=np.cross(x,up);z=z if z@(mo-o)>0 or True else -z;A=np.stack([x,up,z],1);mid=(cl+cr)/2;k=np.linalg.norm(cl-cr)/.0665
    L=(V-mid)@A/k;Tn=np.ones((len(V),3));e=(cl-mid)@A/k;mc=(mo-mid)@A/k;tz=((Y[tt]-mid)@A/k);mc[2]=tz[:,2].max();mc[1]=tz[:,1].min()+.001
    def spot(c,r,col,a=1.,p=2):w=np.exp(-((np.abs((L-c)/r)**2).sum(1))**(p/2))*a;Tn[:]=Tn*(1-w[:,None]*(1-np.asarray(col)))
    Sm=lambda a,b,x:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
    for g in(1,-1):
        c=np.array([g*e[0],0,e[2]])
        spot(c+[g*.004,.010,.010],[.022,.008,.03],[.78,.66,.66],.75);spot(c+[g*.0,-.0062,.012],[.0165,.0024,.03],[.30,.22,.22],.95,3);spot(c+[g*.0,-.016,.012],[.018,.007,.03],[.84,.72,.76],.6)
        x_=(L[:,0]-c[0])*g;yb=c[1]+.0195+.006*np.clip((x_+.01)/.022,-1,1)-.010*np.clip((x_-.012)/.02,0,1)**2;w=np.exp(-((L[:,1]-yb)/.0042)**2)*Sm(-.021,-.012,x_)*Sm(.032,.016,x_)*(L[:,2]>c[2]-.03);w*=.75+.25*np.sin(L[:,0]*2600);Tn*=1-w[:,None]*(1-np.array([.52,.44,.42]))*.8
        spot([g*(e[0]+.012),-.032,e[2]+.006],[.022,.018,.035],[1.10,.74,.70],.85);spot([g*(e[0]-.012),.002,e[2]+.012],[.007,.014,.02],[.74,.62,.66],.6)
        for j in range(9):
            # lashes, short, downwards, along the lid
            u=(j/8-.5)*2;q0=mid+A@(k*np.array([c[0]+u*.0125,c[1]-.0066-.0025*(1-u*u)*0-.002*abs(u),c[2]+.0165-.006*u*u]));S[f'lash{g}{j}']=(*(lambda p:(p.V,p.F))(tube([q0,q0+A@(k*np.array([g*u*.0016,-.0026,.0024])),q0+A@(k*np.array([g*u*.003,-.0048,.0030]))],[.0006,.0005,.0002],'dark',5)),'lash')
    spot(mc+[0,.0035,.006],[.021,.0050,.03],[1.02,.60,.56],.95,3);spot(mc+[0,-.0050,.006],[.0165,.0055,.03],[1.10,.66,.60],.9,3);spot(mc+[0,-.0003,.006],[.022,.0016,.03],[.36,.22,.24],.95,3);spot(mc+[0,-.0115,.004],[.012,.003,.03],[.72,.62,.62],.6);spot(mc+[0,.032,.03],[.011,.010,.03],[1.08,.84,.80],.6)
    for g in(-1,1):spot(mc+[g*.0078,.0175,.014],[.0042,.0028,.014],[.36,.24,.25],.95)
    # hands: knuckles and finger tips redder, as with somebody who works in cold water
    return Tn
SEAM=[[(957,670),(940,692),(926,722),(920,752)],[(921,727),(895,733),(878,755),(872,785),(861,812)],[(1302,732),(1255,739),(1214,754),(1187,777),(1167,800),(1156,832)],[(1186,786),(1203,810),(1212,842),(1216,880),(1213,925)]]
FRONT=[(972,752),(956,780),(943,812),(938,850),(941,900),(946,950),(944,1000),(940,1050),(936,1078)]
def details(S):
    """red braid over the seams, the black edge of the opening with its hooks, a line of stitches beside it, hems"""
    V,T,_=S['jacket'][:3];rg=np.random.default_rng(3)
    def braid(C,N,nm,w=.0032):
        d=unit(np.gradient(C,axis=0));X=unit(np.cross(N,d));A=[]
        for s in(-1,1):
            ph=np.arange(len(C))*1.15;A.append(tube(C+N*.0016+X*(s*w*.42*np.cos(ph))[:,None]+N*(s*.0008*np.sin(ph))[:,None],w*.36,'braid',6,cap=True))
        S[nm]=(np.vstack([a.V for a in A]),np.vstack([A[0].F,A[1].F+len(A[0].V)]),'braid');B=[ball(C[i]+N[i]*.0026+X[i]*rg.uniform(-.0012,.0012),[.0011,.0008,.0011],'dark',6) for i in range(2,len(C)-2,3)];k=0;v=[];f=[]
        for b in B:v.append(b.V);f.append(b.F+k);k+=len(b.V)
        S[nm+'d']=(np.vstack(v),np.vstack(f),'lash')
    for i,s in enumerate(SEAM):
        L=sum(np.hypot(*(np.array(a)-b)) for a,b in zip(s,s[1:]));C,N=along(V,T,s,int(L/2.3))
        if len(C)>6:braid(C,N,f'seam{i}')
    # round the back: the same seam over the other side of both shoulders and down the middle
    m=trimesh.Trimesh(V,T,process=False);J=pickle.load(open(WD+'joints.pkl','rb'));bk=-np.array(J['f'])
    def back(a,b,n,nm):
        o=np.linspace(a,b,n)+bk*.5;l,i,t=m.ray.intersects_location(o,np.tile(-bk,(n,1)),multiple_hits=False);q=np.argsort(i);C=l[q];N=m.face_normals[t[q]];N=N*np.sign((N*bk).sum(1))[:,None]
        if len(C)>8:
            k=np.linalg.norm(np.diff(C,axis=0),axis=1)<.03;C=C[:-1][k];N=N[:-1][k];braid(C,N,nm)
    sl,sr,nk,lo=J['upperarm01.L'],J['upperarm01.R'],J['neck01'],J['spine04'];back(nk+[0,-.03,0],lo+[0,.03,0],90,'seamb0')
    for s,n in((sl,'1'),(sr,'2')):back(nk*.35+s*.65+[0,.05,0],s*.80+lo*.20+[0,-.06,0],70,'seamb'+n)
    C,N=along(V,T,FRONT,110);d=unit(np.gradient(C,axis=0));X=unit(np.cross(N,d));w=.0034*(1+.35*noise(C*[1,60,1],1,2));A=tube(C+N*.0008,np.clip(w,.0018,.006),'dark',10,flat=.5,up=N.mean(0));S['opening']=(A.V,A.F,'lace');A=tube(C+X*-.0075+N*.0010,.0022,'dark',8,flat=.6,up=N.mean(0));S['edge']=(A.V,A.F,'jacket')
    st=[]
    for i in range(3,len(C)-2,3):p=C[i]+X[i]*.0085+N[i]*.0006;st.append(tube([p-d[i]*.0022,p+N[i]*.0011,p+d[i]*.0022],.0008,'x',5))
    for i in range(8,len(C)-4,9):p=C[i]+N[i]*.0014;st.append(tube([p-X[i]*.0075,p+N[i]*.0022,p+X[i]*.0065],[.0011,.0014,.0011],'x',6))
    k=0;v=[];f=[]
    for b in st:v.append(b.V);f.append(b.F+k);k+=len(b.V)
    S['hooks']=(np.vstack(v),np.vstack(f),'lace')
    # the strings of the apron lie over the gathers, a thread along its hem
    return S
def extras():
    """what hangs and stands in the rest of the kitchen"""
    O={};add=lambda n,L,m:O.__setitem__(n,(np.vstack([p.V for p in L]),np.vstack([p.F+k for p,k in zip(L,np.cumsum([0]+[len(p.V) for p in L]))]),m));up=[0,1,0];fw=[0,0,1]
    def rough(p,a,f,s=1):V=p.V;N=p.N();p.V=V+N*(a*noise(V*f,1,s))[:,None];return p
    # butter churn: staves, four hoops, lid and stick
    c=np.array([.62,0,1.92]);prof=[(.001,.02),(.150,.02),(.158,.03)]+[(.158-.040*t,.03+.60*t) for t in np.linspace(.04,1,14)]+[(.108,.635),(.106,.60),(.001,.595)];q=lathe(prof,c,up,fw,'x',96);a=np.arctan2(q.V[:,0]-c[0],q.V[:,2]-c[2]);r=np.hypot(q.V[:,0]-c[0],q.V[:,2]-c[2]);g=1-.018*(np.abs((a/(2*np.pi)*16)%1-.5)>.455)*(r>.09);q.V[:,[0,2]]=c[[0,2]]+(q.V[:,[0,2]]-c[[0,2]])*g[:,None];add('churn',[q],'stovewood')
    add('churnhoops',[lathe([(R_,y-.011),(R_+.004,y-.009),(R_+.004,y+.009),(R_-.001,y+.011)],c,up,fw,'x',72) for y in(.07,.20,.44,.58) for R_ in[.158-.040*(y-.03)/.60+.001]],'brass')
    add('churnlid',[lathe([(.001,.655),(.030,.655),(.032,.668),(.100,.664),(.118,.650),(.118,.632),(.001,.630)],c,up,fw,'x',64),tube([c+[0,.62,0],c+[.01,1.14,.012]],[.013,.012],'x',12),ball(c+[.01,1.15,.012],[.018,.016,.018],'x',10)],'stovelid')
    # two milk pails with a rim of brass
    for i,(x,z,s) in enumerate(((.16,2.26,1.),(1.00,2.42,.86))):
        c=np.array([x,0,z]);L=[lathe([(.001,.012),(.118*s,.012),(.120*s,.0),(.126*s,.0)]+[(s*(.126+.030*t),s*.29*t) for t in np.linspace(.05,1,10)]+[(s*.149,s*.285),(s*.120,s*.03),(.001,s*.028)],c,up,fw,'x',72)];add(f'mpail{i}',L,'stovelid');add(f'mpailrim{i}',[lathe([(s*R_,s*(y-.012)),(s*(R_+.0035),s*(y-.010)),(s*(R_+.0035),s*(y+.010)),(s*(R_-.001),s*(y+.012))],c,up,fw,'x',72) for y,R_ in((.05,.1325),(.19,.147),(.272,.1555))]+[tube(spline([c+[s*.158,s*.27,0],c+[s*.15,s*.36,.02],c+[0,s*.42,.05],c+[-s*.15,s*.36,.02],c+[-s*.158,s*.27,0]],26),.0042,'x',8,cap=True)],'brass')
        add(f'mpailmilk{i}',[lathe([(.001,s*.215),(s*.14,s*.215),(s*.1445,s*.2165)],c,up,fw,'x',48)],'milk') if i==0 else None
    # rail on the right wall with brass and iron: skimmer, ladle, two pans, sieve
    X=4.05;rail=[tube([[X-.028,1.62,.15],[X-.028,1.62,1.62]],.011,'x',10)]+[tube([[X,1.62,z],[X-.03,1.62,z]],.010,'x',8) for z in(.25,.88,1.52)];add('rail',rail,'iron')
    def hook(z):return tube(spline([[X-.028,1.632,z],[X-.045,1.625,z],[X-.045,1.60,z],[X-.034,1.585,z],[X-.024,1.592,z]],12),.0032,'x',6)
    zs=(.30,.52,.78,1.12,1.42);add('hooks2',[hook(z) for z in zs],'iron');br=[]
    def disc(c,R_,dep,nu=64):return lathe([(.001,0.),(R_*.5,.002),(R_*.86,dep*.35),(R_,dep),(R_+.004,dep+.001),(R_*.99,dep-.004),(R_*.80,dep*.30-.004),(.001,-.004)],c,[-1,0,0],[0,1,0],'x',nu)
    br+=[tube([[X-.030,1.585,zs[0]],[X-.022,1.27,zs[0]]],[.0055,.0075],'x',8,flat=.5,up=[1,0,0]),disc([X-.016,1.185,zs[0]],.085,.020)];br+=[tube([[X-.030,1.585,zs[1]],[X-.030,1.25,zs[1]]],[.005,.006],'x',8),lathe([(.001,-.048),(.030,-.042),(.048,-.018),(.052,0),(.049,.0),(.028,-.038),(.001,-.044)],[X-.055,1.235,zs[1]],[-.45,1,0],[0,0,1],'x',40)];br+=[disc([X-.016,1.34,zs[2]],.150,.055,80),tube([[X-.028,1.585,zs[2]],[X-.026,1.49,zs[2]]],.007,'x',8)];add('brasses',br,'brass')
    add('ironpan',[disc([X-.016,1.30,zs[3]],.135,.040,72),tube([[X-.030,1.588,zs[3]],[X-.024,1.43,zs[3]]],[.007,.010],'x',8,flat=.5,up=[1,0,0])],'iron')
    add('sieve',[lathe([(.105,.0),(.112,.0),(.113,.062),(.106,.063),(.105,.002)],[X-.008,1.42,zs[4]],[-1,0,0],[0,1,0],'x',72)],'straw');g=[];
    for t in np.linspace(-.096,.096,17):w=np.sqrt(.103**2-t*t);g+=[tube([[X-.036,1.42+t,zs[4]-w],[X-.036,1.42+t,zs[4]+w]],.0009,'x',4,cap=False),tube([[X-.0365,1.42-w,zs[4]+t],[X-.0365,1.42+w,zs[4]+t]],.0009,'x',4,cap=False)]
    add('sievenet',g,'iron')
    # a rack with pewter plates, a shelf with jugs under it
    L=[];rg=np.random.default_rng(6);from room import np as _
    def slab(c,r):b=trimesh.creation.box(extents=np.array(r)*2);v,f=np.asarray(b.vertices)[np.asarray(b.faces)].reshape(-1,3)+c,np.arange(36).reshape(-1,3);return type('P',(),dict(V=v,F=f))()
    for y in(1.50,1.78):L+=[slab([X-.065,y,-.28],[.065,.011,.44]),slab([X-.122,y+.055,-.28],[.006,.008,.44])]
    L+=[slab([X-.065,1.68,z],[.065,.235,.011]) for z in(-.72,.16)];add('rack',L,'stovelid')
    for j,y in enumerate((1.511,1.791)):add(f'plates{j}',[lathe([(.001,0.),(.062,.0015),(.070,.010),(.098,.014),(.101,.016),(.098,.0175),(.068,.0135),(.060,.005),(.001,.0035)],[X-.036,y+.101*(.92 if i%3==1 else 1),-.60+i*.212],[-1,.16,0],[0,1,0],'x',56) for i in range(4)],'pewter' if j==0 else 'delft')
    # onions on a string from the beam, and dried herbs
    on=[];st=[];c=np.array([3.72,2.18,1.95]);P_=spline([c,c+[.01,-.32,.0],c+[0,-.72,.01]],30);st.append(tube(P_,.006,'x',6))
    for i in range(17):
        a=i*2.4;y=.12+i*.036;p=c+[.046*np.cos(a),-y,.046*np.sin(a)];r=rg.uniform(.026,.034);b=lathe([(.001,-r*.86),(r*.55,-r*.74),(r*.94,-r*.20),(r,.05*r),(r*.80,r*.55),(r*.34,r*.92),(r*.13,r*1.35),(.001,r*1.9)],p,[.35*np.cos(a),1,.35*np.sin(a)],[0,0,1],'x',24);b.T*=rg.uniform(.85,1.15);on.append(b)
    add('onions',on,'onion');add('onionstring',st,'straw');h=[];c=np.array([2.72,2.20,1.35])
    for i in range(70):a=rg.uniform(0,6.28);r=rg.uniform(.0,.05);l=rg.uniform(.22,.42);h.append(tube(spline([c+[.006*np.cos(a),0,.006*np.sin(a)],c+[r*.5*np.cos(a),-l*.5,r*.5*np.sin(a)],c+[1.6*r*np.cos(a),-l,1.6*r*np.sin(a)]],7),[.0012,.0012,.0016,.004,.005,.0045,.001],'x',5,flat=.35))
    add('herbs',h,'herb');add('herbstring',[tube([c+[0,.12,0],c+[0,-.02,0]],.003,'x',5),tube(spline([c+[.014*np.cos(a),-.03,.014*np.sin(a)] for a in np.linspace(0,6.28,14)],26),.0035,'x',5,cap=False)],'straw')
    # nails in the wall, as he painted them, each with its small shadow of worn plaster
    nl=[];
    for x,y in((735,118),(1000,62),(1215,335),(1690,300),(1740,215),(1010,300),(790,240),(1560,145)):q=geo.P(x,y,4.352) if hasattr(geo,'P') else np.array([(x-CX)/F*4.352,E-(y-HZ)/F*4.352,-4.352]);nl+=[tube([q,q+[0,-.001,.016]],[.0024,.0020],'x',6),ball(q+[0,-.001,.017],[.0042,.0042,.0016],'x',8)]
    add('nails',nl,'iron');return O
def cards():
    """five steps of light per piece, measured in the painting inside its outline; the rest made from a middle colour in the way he goes from dark to light"""
    import parts,paint;im=cv2.imread(parts.PIC).astype(np.float32);im=cv2.resize(im,(W,H)) if im.shape[1]!=W else im;M=lambda L:cv2.fillPoly(np.zeros((H,W),np.uint8),[np.array(p,np.int32) for p in L],1)
    g=lambda *k:[getattr(parts,n) for n in k];PG=paint.PG;A=dict(skin=g('face','armR','armL'),jacket=g('jacket'),linen=g('cap','collar'),green=g('sleeveL','sleeveR'),cuff=g('cuffL','cuffR'),blue=g('blue','blue2'),red=g('red','red2'),crust=PG['loaf'],bread=PG['breads'],stoneware=PG['tankard'],towel=PG['towel'],cloth=PG['table'],wicker=PG['basket'],greycloth=PG['basketcloth'],wicker2=PG['hangbasket'],brass=PG['pail'],jug=[parts.jugP],glaze=[parts.panP],stovewood=[parts.stoveP],plaster=[[(1390,60),(1900,60),(1900,1700),(1560,1700)],[(620,60),(900,60),(900,400),(640,560)]],floor=[[(1420,2060),(1900,1900),(1900,2140),(1420,2140)]],tile=[[(1400,1780),(1900,1780),(1900,1850),(1400,1850)]],frame=[[(215,300),(262,300),(262,800),(215,820)]])
    minus=dict(jacket=('blue','sleeveL','sleeveR','cuffL'),blue=('armL','armR','cuffR'),cloth=(),red=('blue',));C={};Q={}
    for n,L in A.items():
        m=M(L)
        for k in minus.get(n,()):m[M([getattr(parts,k)])>0]=0
        if n=='cloth':m[M(PG['basket']+PG['towel']+PG['breads'])>0]=0
        m=cv2.erode(m,np.ones((9,9)));C[n],Q[n]=card_px(im,m,dict(skin=1.,plaster=.9,linen=.9).get(n,1.05))
    def made(c,warm=1.,k=(.16,.40,.72,.98,1.20)):
        c=np.array(c);R=[]
        for i,s in enumerate(k):q=c*s;q=q*(1-.10*(i<2))+np.array([.045,.030,.018])*(i<2)+np.array([.10,.095,.07])*(i>3);R.append([q*[.94,1.0,1.08],q,q*[1.06,1.0,.90]])
        return np.clip(R,0,1)
    O_={**paint.OWN};O_.update(frame2=(.30,.23,.15),chestwood=(.34,.23,.14),chestdark=(.22,.15,.10),stovelid=(.47,.34,.20),greenwood=(.27,.36,.31),redwood=(.44,.20,.14),pegs=(.3,.22,.15),clinker=(.46,.40,.33),whitebrick=(.74,.70,.62),rooftile=(.52,.28,.20),brick=(.46,.28,.21),pewter=(.50,.50,.47),delft=(.70,.72,.72),ash=(.50,.46,.42),pot=(.52,.26,.16),picture=(.20,.16,.12),milk=(.86,.84,.78),lead=(.30,.28,.24),glass=(.82,.83,.80),dark=(.10,.08,.08),lash=(.22,.13,.11),lace=(.15,.11,.09),braid=(.74,.40,.34),shoes=(.17,.12,.09),apple=(.62,.27,.15),cloak=(.15,.14,.15),leaf=(.27,.36,.20),water=(.34,.38,.36),pane=(.30,.34,.36),hen=(.62,.46,.32),comb=(.66,.20,.15),cat=(.40,.33,.27),onion=(.66,.42,.26),herb=(.36,.37,.24),straw=(.62,.48,.28),iron=(.25,.24,.23),white=(.80,.76,.68))
    for n,c in O_.items():
        if n not in C:C[n]=made(c)
    return C,Q
def card_px(im,m,sat):
    a=im/255;b=cv2.blur(a,(9,9));P_=a[m>0][:,::-1];L=b[m>0]@np.array([.11,.59,.30],np.float32);o=np.argsort(L);P_=P_[o];n=len(P_);h=max(60,int(n*.07));R=[]
    for q in(.04,.25,.5,.75,.965):
        i=int(q*n);w=P_[max(0,i-h):i+h];mm=w.mean(0);c=w[:,2]-.5*(w[:,0]+w[:,1])-((w-mm)@np.array([.3,.59,.11]))*.4;s=np.argsort(c);k=max(8,len(w)//4);R.append([w[s[-k:]].mean(0),mm,w[s[:k]].mean(0)])
    R=np.array(R);g=R@np.array([.3,.59,.11]);return np.clip(g[...,None]+(R-g[...,None])*sat,0,1),np.array([.04,.25,.5,.75,.965])
DROP=('easel','canvasback','stool','palette','brushes')
def scene():
    D=pickle.load(open(WD+'scene.pkl','rb'));A=dict(D['her']);T=face(A);A=details(A);B={**D['things'],**D['shell']};R={k:v for k,v in D['rest'].items() if k not in DROP and not k.startswith('dabs')};R.update(extras());return A,B,R,T
if __name__=='__main__':
    import bake,rest,pack as MP
    A,B,R,T=scene();ALL={**A,**B,**R};print(len(ALL),'parts',sum(len(v[1]) for v in ALL.values()),'faces')
    f=WD+'light2.pkl'
    if not os.path.exists(f) or len(sys.argv)>1:
        bake.AL.update(rest.AL);bake.AL.update(onion=(.5,.3,.15),herb=(.2,.2,.1),braid=(.5,.2,.15),lash=(.1,.06,.05),lace=(.05,.04,.03),pewter=(.45,.45,.45),delft=(.6,.62,.62),iron=(.12,.12,.12));n=int(sys.argv[1]) if len(sys.argv)>1 else 48;out=[k for k in R if k in rest.OUT];hen=[k for k in R if k.startswith('hen')]
        S={k:v for k,v in ALL.items() if k not in out+hen};L=bake.bake(S,n,extra=[dict(at=(1.75,1.1,2.80),to=(1.75,1.0,0),size=(.95,1.9),e=9)]);L.update(bake.bake({k:R[k] for k in out},24,world=1.5,suns=[((.55,-.95,-.50),2.4,(1.,.93,.80),.25)]))
        import paint
        for k in hen:N=paint.normals(*R[k][:2]);L[k]=(.62+.30*N[:,1:2]+.14*N[:,:1])*np.array([[1.,.99,.97]])
        pickle.dump(L,open(f,'wb'))
    L=pickle.load(open(f,'rb'));import paint;C,Q=cards();MN=sorted({v[2] for v in ALL.values()});miss=[m for m in MN if m not in C];print('no card',miss);J=pickle.load(open(WD+'joints.pkl','rb'));G=[];buf=[];off=0;MID={}
    def add(a):
        global off
        b=a.tobytes();b+=b'\0'*(-len(b)%4);buf.append(b);o=off;off+=len(b);return o
    seen={m:[] for m in MN};RD={}
    for n,v in ALL.items():
        V,F_,m=np.asarray(v[0],float),np.asarray(v[1]),v[2];l=paint.light(np.nan_to_num(L[n]),V,F_,1 if n in A else 2);N=paint.normals(V,F_);y=np.log2(np.maximum(l@np.array([.3,.59,.11]),.002))
        e=np.array([0,E,0])-V;vis=((e*N).sum(1)>.12*np.linalg.norm(e,axis=1))&(V[:,2]<-.8);q=px(V);vis&=(q[:,0]>0)&(q[:,0]<W)&(q[:,1]>0)&(q[:,1]<H);RD[n]=(V,F_,m,N,l,y)
        if vis.sum()>40 and m in Q:seen[m].append(y[vis])
    for m in MN:
        if seen[m]:q=np.quantile(np.concatenate(seen[m]),Q[m])
        else:q=np.log2(np.array([.012,.06,.22,.55,1.25]))
        if m in('plaster','floor'):q=q+np.array([-.9,-.5,0,0,0])
        MID[m]=dict(n=m,c=np.round(C.get(m,C['stovewood']),3).tolist(),l=np.round(np.maximum.accumulate(q+np.arange(5)*.02),3).tolist())
    def dirs(n,V,F_,N,m):
        """where brush and grain go"""
        up=np.array([0,1.,0]);d=np.broadcast_to(up,V.shape).copy()
        if m in('boards','beam','stovewood','stovelid','chestwood','chestdark','greenwood','frame','ebony') and n not in('churn','churnlid'):s=np.ptp(V,0);d[:]=np.eye(3)[np.argmax(s)]
        if m in('floor','clinker'):d[:]=[1,0,.15]
        if n=='skin':d=np.cross(N,[.2,.1,1.])
        d=d-N*(d*N).sum(1)[:,None];b=np.linalg.norm(d,axis=1)<.1;d[b]=np.cross(N[b],[.3,.2,1.]);return d/np.maximum(np.linalg.norm(d,axis=1),1e-6)[:,None]
    sets={};
    for n in RD:
        g='her' if n in A else 'henA' if n in('henbody','henlegs') else 'henB' if n in('henhead','hencomb') else 'things' if n in B else 'yard' if n in rest.OUT else 'rest';sets.setdefault(g,[]).append(n)
    for g,names in sets.items():
        P_=[];k=0;Fa=[];cols={x:[] for x in'NLDTKM'}
        for n in names:
            V,F_,m,N,l,y=RD[n];a,w=MP.kind(n,V,J);t=T if n=='skin' else np.ones((len(V),3));ch=l/np.maximum(l@np.array([.3,.59,.11]),1e-4)[:,None];t=t*np.clip(ch,.5,1.6)**(.25 if g!='yard' else .15);P_.append(V);Fa.append(F_+k);k+=len(V);cols['N'].append(N);cols['L'].append(y);cols['D'].append(dirs(n,V,F_,N,m));cols['T'].append(t);cols['K'].append(np.c_[a*25,w*255]);cols['M'].append(np.full(len(V),MN.index(m)))
            if n.startswith('wash') and n!='wash':cols['K'][-1]=np.c_[np.full(len(V),125),np.clip((2.02-V[:,1])/1.,0,1)*255]
        V=np.vstack(P_);F_=np.vstack(Fa);N,D_,Tn,Ka=[np.vstack(cols[x]) for x in'NDTK'];y=np.concatenate(cols['L']);M_=np.concatenate(cols['M']);fl=F_.ravel();u,fi=np.unique(fl,return_index=True);od=u[np.argsort(fi)];rk=np.full(len(V),-1);rk[od]=np.arange(len(od));F_=rk[F_];V,N,D_,Tn,Ka,y,M_=[q[od] for q in(V,N,D_,Tn,Ka,y,M_)];lo,hi=V.min(0),V.max(0);i8=lambda a:np.clip(np.round(a*127),-127,127).astype('i1');u8=lambda a:np.clip(np.round(a*255),0,255).astype('u1')
        G.append(dict(n=g,nv=len(V),ni=F_.size,lo=np.round(lo,5).tolist(),hi=np.round(hi,5).tolist(),q=add(np.round((V-lo)/(hi-lo+1e-9)*65535).astype('<u2')),N=add(np.c_[i8(N),i8(np.zeros(len(V)))]),D=add(np.c_[i8(D_),i8(np.zeros(len(V)))]),T=add(np.c_[u8(Tn/2),M_.astype('u1')]),L=add(np.c_[np.clip(np.round((y+9)/12*65535),0,65535).astype('<u2'),(Ka[:,0].astype(int)+256*Ka[:,1].astype(int)).astype('<u2')]),i=add(np.diff(F_.ravel().astype('<i4'),prepend=0).astype('<i4'))));print(g,len(V),len(F_))
    h=json.dumps(dict(mats=[MID[m] for m in MN],objs=G),separators=(',',':')).encode();h+=b' '*(-(4+len(h))%4);z=gzip.compress(struct.pack('<I',len(h))+h+b''.join(buf),9,mtime=0);open(H_+'/../../public/world/vermeer.bin.gz','wb').write(z);print(round(len(z)/1e6,2),'MB');json.dump({m:MID[m] for m in MN},open('/tmp/maid_cards.json','w'))
