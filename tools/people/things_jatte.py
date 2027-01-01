"""The things on La Grande Jatte: dogs, monkey, fan, workbasket, flowers, sunshades, boats, trees. Everything built, nothing cut out.
Places are read in the picture (2000 wide) at a given distance, so that the outline from the painter's spot is right and the other sides are real."""
import numpy as np,trimesh,vol,sys,pickle,os
from things_bathers import *
import things_bathers as TB
F2,HZ2,EY2,GR=2000.,252.,2.9,1.2
def px(D0,ox,oy=None,g=GR):
    """gives a function (x, y, z): point in the picture, z metres towards the painter from distance D0. The foot (ox on the ground) is the origin"""
    o=np.array([(ox-1000)/F2*D0,g,-D0])
    return lambda x,y,z=0.:np.array([(x-1000)/F2*(D0-z),EY2+(HZ2-y)/F2*(D0-z),-(D0-z)])-o
def chain(pts,rs,k=.02):return [C_(pts[i],pts[i+1],rs[i],rs[i+1],k) for i in range(len(pts)-1)]
def bdog():
    X=px(3.95,860);dz=lambda x:-(x-800)/150*.15;P=lambda x,y,z=0:X(x,y,dz(x)+z);O=[]
    b=[*chain([P(778,1122),P(776,1095),P(782,1072)],[.022,.034,.046]),*chain([P(784,1066),P(803,1030),P(826,1000)],[.044,.052,.072],.04),E_(P(842,1005),[.076,.098,.066],None,.04),*chain([P(848,988),P(882,962),P(915,950)],[.080,.064,.066],.05),E_(P(919,952),[.056,.078,.058],None,.03),E_(P(846,1026),[.040,.048,.05],None,.04),
     *chain([P(925,965,.035),P(934,1010,.042),P(951,1046,.042),P(946,1078,.04),P(940,1096,.04)],[.056,.032,.0165,.0125,.0125],.015),E_(P(936,1098,.04),[.022,.010,.015],None,.01),*chain([P(908,972,-.03),P(905,1015,-.04),P(917,1046,-.04),P(912,1072,-.04),P(906,1090,-.04)],[.052,.028,.016,.012,.012],.015),E_(P(902,1093,-.04),[.022,.010,.015],None,.01),
     *chain([P(838,1030,.042),P(842,1060,.045),P(843,1090,.045),P(842,1126,.045)],[.042,.0235,.018,.0145],.018),E_(P(838,1129,.045),[.022,.010,.016],None,.01),*chain([P(822,1030,-.042),P(820,1062,-.045),P(818,1090,-.045),P(816,1118,-.045)],[.040,.022,.017,.0135],.018),E_(P(812,1121,-.045),[.021,.010,.015],None,.01),
     *chain([P(934,934),P(944,918)],[.020,.016],.02)]
    O.append(blob(b,.0062,.02,'dog','dogbody'));tl=spline([P(938,928),P(950,908),P(966,890),P(983,878),P(1000,872),P(1018,870),P(1036,874),P(1057,886)],60);O.append(tube(tl,np.interp(np.linspace(0,1,60),[0,.5,1],[.0165,.0105,.0035]),'dog',12,name='tail'))
    for s in(-1,1):
        q=blob([*chain([P(794,1052,s*.040),P(788,1076,s*.055),P(783,1092,s*.052)],[.012,.019,.010],.01)],.0045,.01,'dog','ear');c=q.V[:,2].mean();q.V[:,2]=c+(q.V[:,2]-c)*.5;q.T*=1.15;O.append(q);O.append(ball(P(766,1080,s*.030),.0055,'dogeye',8,name='eye2'))
    O.append(ball(P(777,1131),[.014,.010,.012],'dog',9,name='nose'));O.append(fur(O[0],900,.016,.0013,lambda P_,N:np.tile([.55,-.75,0],(len(P_),1)),2,out=.05,drop=.1));return O
def pug(m='pug',collar='fan',D=3.5,seed=1):
    P=px(D,1345,g=GR+.0);O=[]
    b=[E_(P(1282,1138),[.040,.038,.036],None,.02),*chain([P(1276,1146),P(1262,1150)],[.027,.0185],.015),*chain([P(1292,1146),P(1318,1166)],[.036,.052],.03),*chain([P(1320,1170),P(1352,1174),P(1388,1178)],[.053,.050,.045],.03),
     *chain([P(1303,1186,.025),P(1282,1190,.03),P(1262,1184,.03),P(1254,1181,.03)],[.024,.0135,.0105,.011],.012),*chain([P(1300,1176,-.025),P(1280,1172,-.03),P(1262,1163,-.03),P(1255,1160,-.03)],[.024,.0125,.0100,.0105],.012),
     *chain([P(1388,1186,.022),P(1408,1210,.03),P(1420,1232,.03),P(1428,1252,.03)],[.038,.021,.0125,.011],.015),*chain([P(1390,1180,-.022),P(1414,1192,-.03),P(1432,1200,-.03),P(1446,1214,-.03)],[.036,.0185,.012,.0105],.015),
     *chain([P(1383,1158),P(1379,1143),P(1385,1131),P(1395,1130),P(1403,1139),P(1403,1152),P(1396,1164)],[.013,.0105,.0100,.0095,.0090,.0085,.0060],.008)]
    O.append(blob(b,.0052,.02,m,'dogbody'))
    for s in(-1,1):
        q=blob(chain([P(1292,1128,s*.022),P(1291,1114,s*.026)],[.015,.004],.01),.004,.01,m,'ear');O.append(q);O.append(ball(P(1271,1137,s*.027),.0055,'dogeye',8,name='eye2'))
    O.append(ball(P(1254,1148),[.008,.007,.008],'dogeye',8,name='nose'));f=lambda p_,N:np.stack([np.ones(len(p_)),np.full(len(p_),-.35),np.zeros(len(p_))],1);O.append(fur(O[0],1500,.019,.0013,f,3,out=.16,curl=.1,drop=.1,where=lambda p_:(p_[:,0]>P(1268,1150)[0])*1.))
    c0=P(1299,1152);ax=unit(P(1318,1166)-P(1284,1142));u=unit(np.cross(ax,[0,0,1.]));a=np.linspace(0,2*np.pi,40);R=.046;O.append(tube(np.array([c0+R*np.cos(t)*u+np.array([0,0,1.])*R*.98*np.sin(t) for t in a]),.006,collar,8,cap=False,flat=.5,up=ax,name='ribbon'));t=c0-u*R if (c0-u*R)[1]>(c0+u*R)[1] else c0+u*R
    for s in(-1,1):O.append(tube(spline([t,t+[s*.012,.014,.006],t+[s*.026,.008,.010],t+[s*.014,-.002,.008],t],14),.0042,'sail',6,flat=.5,name='ribbon'));O.append(tube(spline([t,t+[s*.006,-.012,.012],t+[s*.014,-.030,.014]],8),.0036,'sail',6,flat=.5,name='ribbon'))
    return O
def monkey():
    P=px(3.66,1500);O=[]
    b=[E_(P(1434,1084),[.040,.044,.040],None,.02),*chain([P(1426,1094),P(1418,1100)],[.026,.020],.015),*chain([P(1446,1092),P(1462,1096)],[.030,.046],.02),*chain([P(1466,1096),P(1492,1078),P(1516,1072),P(1537,1082)],[.050,.042,.041,.046],.03),
     *chain([P(1458,1108,.035),P(1462,1132,.04),P(1462,1152,.04),P(1450,1172,.045),P(1440,1186,.05)],[.026,.019,.016,.0125,.011],.012),*chain([P(1474,1108,-.03),P(1479,1132,-.035),P(1482,1154,-.035),P(1474,1178,-.03),P(1469,1194,-.03)],[.026,.018,.0155,.012,.011],.012),
     *chain([P(1535,1092,.03),P(1524,1122,.04),P(1519,1138,.04),P(1534,1160,.04),P(1544,1180,.04),P(1543,1196,.045)],[.040,.029,.021,.0155,.012,.011],.012),*chain([P(1544,1094,-.03),P(1543,1126,-.035),P(1540,1142,-.035),P(1556,1164,-.03),P(1568,1184,-.03),P(1569,1200,-.03)],[.038,.027,.020,.015,.012,.011],.012),
     E_(P(1436,1190,.05),[.018,.008,.011],None,.008),E_(P(1464,1198,-.03),[.018,.008,.011],None,.008),E_(P(1538,1199,.045),[.021,.008,.011],None,.008),E_(P(1564,1203,-.03),[.021,.008,.011],None,.008)]
    O.append(blob(b,.0052,.02,'monkey','body'));tl=spline([P(1552,1078),P(1566,1050,.02),P(1580,1012,.10),P(1600,992,.14),P(1626,992,.16),P(1644,1018,.17),P(1650,1052,.17),P(1640,1086,.16),P(1618,1104,.15),P(1602,1098,.15)],70);O.append(tube(tl,np.linspace(.0105,.0055,70),'monkey',9,name='tail'))
    # pale face, ears, eyes
    O.append(blob([E_(P(1424,1088),[.026,.030,.029],None,.01),E_(P(1417,1100),[.017,.014,.019],None,.01)],.004,.012,'monkf','face'))
    for s in(-1,1):O.append(ball(P(1441,1086,s*.040),[.010,.014,.006],'monkf',10,name='ear'));O.append(ball(P(1416,1084,s*.013),.0042,'dogeye',7,name='eye2'));O.append(ball(P(1410,1095,s*.004),.0018,'dogeye',6,name='eye2'))
    f=lambda p_,N:np.stack([np.ones(len(p_))*.8,np.full(len(p_),-.55),np.zeros(len(p_))],1);O.append(fur(O[0],2000,.022,.0012,f,4,out=.18,curl=.1,drop=.2,where=lambda p_:(p_[:,0]>P(1428,1090)[0])*1.))
    # belt and leash up to the lady's hand
    c=P(1512,1078);O.append(tube(np.array([c+[0,.046*np.cos(t),.046*np.sin(t)] for t in np.linspace(0,2*np.pi,30)]),.0042,'bag',7,cap=False,name='belt'));h=P(1650,800,.25);O.append(tube(spline([c+[0,.046,0],c*.75+h*.25+[0,-.10,.02],c*.35+h*.65+[0,-.10,.03],h],30),.0022,'bag',5,cap=False,name='leash'));return O
def gp(x,y,h=.0):
    """a point of the picture on the lawn (local height h)"""
    d=(EY2-GR-h)*F2/(y-HZ2);return np.array([(x-1000)/F2*d,h,-d])
def fan():
    o=gp(700,1135);a,b,c=[gp(*q)-o for q in((640,1115),(740,1130),(712,1163))];O=[];n=15;r=np.linspace(.04,1,10);G=[]
    for t in r:
        L=[]
        for i in range(n*2+1):s=i/(n*2);e=b*(1-s)+c*s;e=a+(e-a)*(1+.10*np.sin(np.pi*s));p=a+(e-a)*t;L.append(p+[0,.012+.010*(i%2)*t+.018*t,0])
        G.append(L)
    q=grid(np.array(G),'fan',False,name='fan',flow=b-a);q.F=np.r_[q.F,q.F[:,::-1]+len(q.V)];q.V=np.r_[q.V,q.V-[0,.002,0]];q.T=np.r_[q.T,q.T];q.D=np.r_[q.D,q.D];O.append(q)
    for s in(0,1):e=b if s==0 else c;O.append(tube([a+[0,.012,0],a+(e-a)*1.0+[0,.028,0]],.0035,'fan',6,name='rib'))
    for L,T in(([(640,1115),(622,1121),(612,1130),(614,1138),(628,1143),(634,1150),(630,1158),(621,1156),(624,1148)],None),([(624,1148),(634,1164),(648,1170),(648,1160),(658,1158),(660,1168),(653,1174),(664,1184)],(664,1186,684,1180)),([(624,1156),(612,1146),(606,1150),(608,1162),(621,1170),(617,1182),(623,1192)],(622,1198,626,1206))):
        P_=spline([gp(*q,.0)-o+[0,.016+.006*(i%2),0] for i,q in enumerate(L)],60);O.append(tube(P_,.0026,'fan',6,cap=False,name='cord'))
        if T:
            p=gp(T[0],T[1])-o+[0,.016,0];O.append(ball(p,.010,'fan',9));rg=np.random.default_rng(3);d=unit(gp(T[2],T[3])-o-p+[0,0,0]);s=unit(np.cross(d,[0,1,0]))
            for i in range(44):w=rg.normal(0,.55);O.append(tube(spline([p,p+d*.018+s*w*.016+[0,.006,0],p+d*rg.uniform(.035,.05)+s*w*.036+[0,-.012,0]],6),.0017,'tassel',5,cap=False,name='tassel'))
    return O
def basket():
    """the white box with straw in it"""
    o=gp(688,1078);O=[];w,d,h=.085,.062,.046;R=rot(.35,[0,1,0])
    for s in(-1,1):O+=[slab([s*w,h/2+.004,0],[.003,h/2,d],'whites'),slab([0,h/2+.004,s*d],[w,h/2,.003],'whites')]
    O.append(slab([0,.005,0],[w,.003,d],'whites'));rg=np.random.default_rng(2)
    O.append(blob([E_([0,.030,0],[w*.92,.030,d*.92])],.006,.01,'book','straw'))
    for i in range(260):
        x,z=rg.uniform(-w,w)*.70,rg.uniform(-d,d)*.62;y=.040+.022*max(0,1-(x/w)**2-(z/d)**2);a=rg.uniform(0,6.28);l=rg.uniform(.012,.030);e=np.array([np.cos(a)*l,rg.uniform(-.002,.012),np.sin(a)*l]);O.append(tube(spline([[x-e[0],y,z-e[2]],[x,y+.008,z],[x+e[0],y+e[1],z+e[2]]],6),.0016,'book',5,cap=False,tint=rg.uniform(.85,1.2),name='straw'))
    return place(O,R)
def bouquet():
    """flowers in a paper collar, next to a folded sunshade with frills"""
    o=gp(1350,892);O=[];rg=np.random.default_rng(5);c=np.array([0,.10,.02]);ax=unit(np.array([-.15,.35,.92]));x=unit(np.cross([0,1,0],ax));y=np.cross(ax,x);n=96;G=[]
    for r,h in zip(np.linspace(.05,1,10),np.linspace(0,1,10)):
        a=np.linspace(0,2*np.pi,n,endpoint=False);R=.108*r*(1+.05*np.sin(a*14)*r);G.append(c+np.outer(np.cos(a)*R,x)+np.outer(np.sin(a)*R,y)+np.outer((-.05+.065*h**1.4+.008*np.sin(a*14+1)*r**2),ax))
    q=grid(np.array(G),'bouq',True,name='paper');q.F=np.r_[q.F,q.F[:,::-1]+len(q.V)];q.V=np.r_[q.V,q.V-ax*.002];q.T=np.r_[q.T,q.T];q.D=np.r_[q.D,q.D];O.append(q)
    def flower(p,r,m):
        for k in range(3):
            for i in range(6):a=i*1.047+k*.5;e=np.cos(a)*x+np.sin(a)*y;O.append(ball(p+e*r*(.72-.22*k)+ax*r*.22*k,[r*.44,r*.22,r*.44],m,7,name='petal',ax=None,tint=rg.uniform(.85,1.18)))
        O.append(ball(p+ax*r*.55,r*.28,m,7,tint=.75))
    for i in range(20):a=i*2.4;r=.060*np.sqrt((i+.5)/20);flower(c+np.cos(a)*r*x+np.sin(a)*r*y+ax*(.014+.022*(1-r/.06)),.017,'bouqr' if i%3 else 'sail')
    for i in range(46):a=rg.uniform(0,6.28);r=rg.uniform(.035,.088);p=c+np.cos(a)*r*x+np.sin(a)*r*y-ax*.008;e=unit(np.cos(a)*x+np.sin(a)*y+ax*.5);O.append(tube([p,p+e*.014,p+e*.028],[.002,.0075,.001],'leafn',6,flat=.3,up=ax,name='leaf'))
    O.append(tube(spline([c-ax*.04,c-ax*.10+[0,-.03,0],c-ax*.16+[.02,-.065,0]],10),[.022]*5+[.018]*5,'leafn',10,name='stems'))
    # the folded sunshade lies behind it, frills to the right
    a=gp(1256,903,.018)-o;b=gp(1440,866,.05)-o;L=np.linalg.norm(b-a);u=unit(b-a);s_=np.linspace(0,1,60);G=[];xa=unit(np.cross(u,[0,1,0]));ya=np.cross(xa,u)
    for t in s_:
        r=np.interp(t,[0,.05,.35,.62,.66,.78,.80,.92,.94,1.],[.003,.006,.020,.036,.052,.056,.042,.052,.060,.030]);an=np.linspace(0,2*np.pi,80,endpoint=False);r=r*(1+.16*np.cos(an*8+t*3)+.05*np.sin(an*23)*(t>.6));G.append(a+u*t*L+np.outer(np.cos(an)*r,xa)+np.outer(np.sin(an)*r,ya))
    q=grid(np.array(G),'fanr',True,name='frill',flow=u);q.T*=(1-.28*((np.repeat(s_,80)*26)%1>.55)*(np.repeat(s_,80)>.6))[:,None];O.append(q);O.append(tube([b-u*.02,b+u*.10],.006,'wood',8));return O
def shade(m='orangeumb',R=.62,H=.30,tilt=1.15):
    w=type('W',(),{})();w.out=[];parasol(w,np.array([0,0.,0]),np.array([0,.80,0]),m,R=R,H=H,inner=m,ribs=8);O=w.out;place(O,rot(tilt,[1,0,0]));y=min(p.V[:,1].min() for p in O)
    for p in O:p.V[:,1]-=y+.02
    return O
# ---- boats
def crew(hat='orangef',shirt='rowers'):
    bm=boatman(1.,.0);O=bm.out
    for p in O:p.m={'linen':shirt,'skin':'skinf','eye':'skinf','straw':hat,'band':hat,'rug':'blued'}.get(p.m,p.m)
    return O
def eight():
    O=hull(10.4,.80,.30,'shell','wood',bow=.3,stern=.3,keel=.05,trans=.05);import copy
    c=crew()
    for i,x in enumerate((-3.1,-1.75,-.4,.95)):
        O+=place(copy.deepcopy(c),rot(np.pi/2,[0,1,0]),[x,.18,0]);s=1 if i%2 else -1;h=np.array([x+.60,.60,-s*.10]);rl=np.array([x+.42,.48,s*.78]);O+=[tube([[rl[0]-.15,.30,s*.34],rl],.012,'dark',6),tube([[rl[0]+.15,.30,s*.34],rl],.012,'dark',6)]+oar(h,rl+(rl-h)*2.0)
    L=seated_lady()
    for p in L.out:p.m={'navy':'blued','straw':'sail','band':'sail','linen':'sail'}.get(p.m,p.m)
    return O+place(L.out,rot(-np.pi/2,[0,1,0]),[2.7,.20,0])
def punt():
    """the man with the yellow hat, fishing from a small blue boat that points at us"""
    O=hull(3.2,1.1,.42,'hullb','hullb',bow=.4,stern=.2,trans=.6);c=crew('straw','blued');O+=place(c,rot(np.pi/2,[0,1,0]),[-.4,.20,0]);O=place(O,rot(-np.pi/2+.25,[0,1,0]));O.append(tube(spline([[.05,.62,.45],[-.6,1.3,1.1],[-1.5,1.75,2.0]],12),np.linspace(.014,.005,12),'wood',7,name='rod'));O.append(tube([[-1.5,1.75,2.0],[-1.55,.0,2.1]],.004,'wood',5,cap=False,name='line'));return O
def launch():
    """the steam launch with the ochre sail"""
    O=hull(4.6,1.3,.62,'hull','wood',bow=.9,stern=.1);O+=[slab([-.3,.62,0],[.75,.22,.42],'hull'),slab([-.3,.86,0],[.85,.03,.50],'wood'),tube([[.55,.5,0],[.50,1.7,0]],[.085,.075],'steamer',12,name='funnel'),tube([[.50,1.62,0],[.50,1.72,0]],.10,'dark',12)]
    s=sailboat(2.5,2.0,'sailo','hull',jib=False,seed=5);s=[p for p in s if p.name in('sail','mast','boom')];O+=place(s,None,[-1.75,.35,0]);return O
def tug():
    O=hull(11.,2.8,1.5,'steamb','steamer',bow=.5,stern=.5,trans=.3);q=O[0];q.T*=1;lo=hull(10.9,2.84,.62,'steamo','steamo',bow=.4,stern=.4,trans=.3)[0];lo.V[:,0]-=.05;O.append(lo)
    O+=[slab([-2.6,1.9,0],[1.9,.5,.9],'steamer'),slab([-2.6,2.46,0],[2.2,.06,1.1],'wood'),tube([[-1.,1.2,0],[-.55,4.6,0]],[.30,.25],'steamer',14,name='funnel'),tube([[-.60,4.2,0],[-.55,4.9,0]],.28,'sail',14),tube([[3.2,1.4,0],[3.2,3.,0]],.05,'dark',7)]
    for x in(-3.8,-2.6,-1.4):O.append(slab([x,1.95,.92],[.28,.24,.03],'pane'))
    return O
# ---- trees: trunk and boughs, bark running along them
def bough(pts,rs,m='bark',seed=1,n=None,foot=0,rough=.05,k=22):
    P=spline(pts,n or max(14,len(pts)*12));r=np.interp(np.linspace(0,1,len(P)),np.linspace(0,1,len(rs)),rs);q=tube(P,r,m,k,name='bark');t=np.repeat(np.linspace(0,1,len(P)),k)[:len(q.V)] if len(q.V)>=len(P)*k else None;N=q.N();V=q.V;a=noise(V*[7,1.1,7],1,seed)+.6*noise(V*[19,2.6,19],1,seed+3);q.V=V+N*(a*rough*np.interp(V[:,1],[P[:,1].min(),P[:,1].max()],[max(rs),min(rs)])*1.)[:,None]
    if foot:
        h=q.V[:,1]-P[0][1];c=P[0];d=q.V[:,[0,2]]-c[[0,2]];an=np.arctan2(d[:,1],d[:,0]);e=np.exp(-np.maximum(h,0)/(.35*foot))*(.35+.65*np.maximum(0,np.cos(an*2.5+seed))**2);q.V[:,[0,2]]=c[[0,2]]+d*(1+e*1.1)[:,None]
    q.T*=(1+.16*np.clip(a*1.6,-1,1))[:,None];q.D=np.gradient(P,axis=0)[np.argmin(((q.V[:,None]-P[None])**2).sum(2),1)];q.D=unit(q.D);return q
def W(x,y,d,z=0):return np.array([(x-1000)/F2*(d-z),EY2+(HZ2-y)/F2*(d-z),-(d-z)])
def oak():
    """the big tree with its two arms, right of the middle"""
    d=14.3;f=lambda x,y,z=0:W(x,y,d,z)-W(1268,490,d);return [bough([f(1266,500),f(1262,440),f(1254,370),f(1252,320),f(1254,282)],[.30,.245,.215,.20,.15],'barks',1,foot=.9,k=34),
     bough([f(1254,330),f(1242,280),f(1215,262),f(1165,215),f(1100,150),f(1030,96),f(960,62),f(905,40)],[.12,.155,.125,.112,.10,.085,.07,.055],'bark',2),bough([f(1253,345),f(1253,310),f(1256,255),f(1254,190),f(1250,120),f(1242,92)],[.17,.20,.172,.146,.13,.125],'bark',3,k=30),
     bough([f(1244,105),f(1222,62),f(1194,28),f(1165,-10),f(1120,-70,.5)],[.115,.10,.085,.075,.05],'bark',4),bough([f(1244,105),f(1262,60),f(1276,15),f(1280,-40),f(1300,-120,-.5)],[.11,.09,.075,.065,.045],'bark',5)]+[bough([f(1214,48),f(1206,0),f(1190,-60,.8)],[.06,.05,.03],'bark',6),bough([f(1254,210,-.1),f(1275,150,-.9),f(1310,90,-1.6)],[.09,.06,.04],'bark',7)]
def lean():
    """the tree on the left whose foot runs out into the grass"""
    d=7.7;f=lambda x,y,z=0:W(x,y,d,z)-W(470,695,d);return [bough([f(452,712),f(468,662),f(484,600),f(494,530),f(500,440),f(502,350),f(503,285),f(498,240),f(486,190)],[.100,.088,.080,.068,.060,.056,.054,.050,.038],'barks',8,foot=.5,k=30),bough([f(502,300),f(530,240,.1),f(560,190,.1),f(590,130,.1)],[.040,.032,.024,.014],'barks',9),bough([f(500,262),f(470,215,-.2),f(430,175,-.3),f(390,140,-.4)],[.036,.028,.02,.012],'barks',10),bough([f(494,235),f(498,170,0),f(508,100,.0)],[.032,.024,.014],'barks',11)]
def pole(h=9.,r=.15,seed=1,lean=.02,m='bark'):
    rg=np.random.default_rng(seed);p=[[lean*h*t+.05*np.sin(t*5+seed),h*t-.08*(t==0),.05*np.sin(t*4+seed*2)] for t in np.linspace(0,1,7)];O=[bough(p,[r,r*.86,r*.8,r*.75,r*.68,r*.6,r*.42],m,seed,foot=.55,k=26,n=70)]
    for i in range(5):t=rg.uniform(.55,.95);a=rg.uniform(0,6.28);q=np.array([lean*h*t,h*t,0]);L=rg.uniform(1.,1.9);O.append(bough([q,q+[np.cos(a)*L*.5,L*.28,np.sin(a)*L*.5],q+[np.cos(a)*L,L*.7,np.sin(a)*L]],[r*.36,r*.26,r*.12],m,seed+i,k=10,n=16))
    return O
def quay():
    """the far bank: wall, houses, fence"""
    O=[];Z=-250.;y=0
    O.append(slab([-20,2.1,Z],[170,2.3,.6],'wall',flow=(1,0,0),bevel=.02,name='wall'));O.append(slab([-20,4.5,Z],[170,.16,.9],'stone',flow=(1,0,0)))
    for x in np.arange(-180,140,14.):O.append(slab([x,2.1,Z+.6],[.5,2.3,.35],'stone'))
    O+=house([-119,4.4,Z-8],3.6,4,4.4,.5,'house','house',.0,[(0,.2,.4,.7,0)],0);O+=house([-92,4.4,Z-10],2.2,3,4.2,1.2,'housew','cart',0,[(0,.2,.4,.7,0)],1);O+=house([-46,4.4,Z-9],2.,3,3.8,1.,'housew','cart',0,[(0,.1,.4,.7,0)],1);O+=house([-19,4.4,Z-9],2.4,3,4.4,1.2,'housew','cart',0,[(-.9,.1,.4,.7,0),(.9,.1,.4,.7,0)],1)
    for x in np.arange(-112,-90,.9):O.append(slab([x,5.7,Z-4],[.28,1.3,.05],'house'))
    return O
def bench():
    O=[]
    for i in range(4):O.append(slab([0,.45,-.18+i*.11],[.85,.018,.045],'wood',flow=(1,0,0)))
    for i in range(3):O.append(slab([0,.62+i*.12,-.25-i*.03],[.85,.045,.014],'wood',flow=(1,0,0)))
    for s in(-1,1):O+=[slab([s*.7,.22,.14],[.035,.22,.035],'barkd'),slab([s*.7,.45,-.24],[.035,.47,.03],'barkd'),slab([s*.7,.40,-.04],[.035,.03,.2],'barkd')]
    return O
def skiffl():return hull(3.9,1.25,.42,'hull','hullb',bow=.5,stern=.2,trans=.55)
def skiffr():return hull(3.6,1.2,.40,'cart','wood',bow=.5,stern=.2,trans=.55)
# name: how many points, ground yes/no, maker
ALL=dict(bdog=(20000,1),pug=(14000,1),dogw=(7000,1),monkey=(18000,1),fan=(9000,1),basket=(9000,1),bouquet=(14000,1),shade1=(7000,1),shade2=(6000,1),ball=(5000,1),eight=(46000,0),punt=(15000,0),launch=(9000,0),tug=(7000,0),sail1=(6000,0),sail2=(5000,0),oak=(26000,1),lean=(18000,1),pole1=(7000,1),pole2=(7000,1),pole3=(7000,1),quay=(9000,0),bench=(3000,1),skiffl=(6000,0),skiffr=(6000,0))
def all_():
    f='/home/claude/ppl/jthings.pkl';D=pickle.load(open(f,'rb')) if os.path.exists(f) else {};want=os.environ.get('REDO','').split(',')
    mk=dict(dogw=lambda:pug('sail','fan'),shade1=lambda:shade('orangeumb',.66,.32,1.25),shade2=lambda:shade('orangeumb',.60,.30,1.0),ball=lambda:shade('sail',.34,.20,.75),sail1=lambda:sailboat(5.6,4.2,'sail','hull',flip=-1,seed=1),sail2=lambda:sailboat(6.2,4.4,'sail','hull',jib=False,seed=3),pole1=lambda:pole(9.5,.17,1,.015),pole2=lambda:pole(10.,.15,2,-.02),pole3=lambda:pole(8.5,.19,3,.05,'barkd'))
    O={}
    for n,(k,g) in ALL.items():
        if n not in D or n in want:print('make',n,flush=True);D[n]=mk.get(n,globals().get(n))();pickle.dump(D,open(f,'wb'))
        P=D[n];O[n]=dict(pieces=P,n=k,foot=[0,0,0],ground=((0,0,0),(0,1,0)) if g else None)
    return O
if __name__=='__main__':all_()
