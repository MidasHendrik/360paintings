"""The kitchen: everything around her, measured in the picture, and the parts the painter did not show"""
import numpy as np,trimesh,jug
from scipy.ndimage import gaussian_filter
from geo import *
from tubes import *
import dress
XL,ZB,XR,ZF,YC=-.36,-4.356,4.05,2.7,3.0
DT=.287                      # eye above the table top
YT=E-DT
WIN=dict(z0=-2.70,z1=-.78,y0=1.269,y1=2.72)
DOOR=dict(x0=1.25,x1=2.25,y1=2.06)
O={}                          # name -> (V,F,material)
def put(n,V,F,m,**k):
    V=np.asarray(V,float);F=[tuple(int(i) for i in f) for f in F]
    if n in O:a=O[n];k0=len(a['V']);a['V']=np.vstack([a['V'],V]);a['F']+=[tuple(i+k0 for i in f) for f in F]
    else:O[n]=dict(V=V,F=F,m=m,**k)
def plane(n,o,u,v,m,h=.07,holes=(),skip=None):
    """o corner, u and v sides; fine enough to carry light. holes in parts of u and v lengths (metres)"""
    o,u,v=map(lambda a:np.array(a,float),(o,u,v));lu,lv=np.linalg.norm(u),np.linalg.norm(v);a=set(np.linspace(0,lu,max(2,int(lu/h)+1)));b=set(np.linspace(0,lv,max(2,int(lv/h)+1)))
    for x0,x1,y0,y1 in holes:a|={x0,x1};b|={y0,y1}
    a=np.array(sorted(a));b=np.array(sorted(b));a=a[np.r_[True,np.diff(a)>1e-4]];b=b[np.r_[True,np.diff(b)>1e-4]];P_=o+(u/lu)*a[None,:,None]+(v/lv)*b[:,None,None];F=[]
    for j in range(len(b)-1):
        for i in range(len(a)-1):
            cx,cy=(a[i]+a[i+1])/2,(b[j]+b[j+1])/2
            if any(x0<cx<x1 and y0<cy<y1 for x0,x1,y0,y1 in holes):continue
            k=j*len(a)+i;F.append((k,k+1,k+len(a)+1,k+len(a)))
    put(n,P_.reshape(-1,3),F,m)
def box(n,c,s,m,h=.12,R=None,bev=.0):
    """centre, half sizes"""
    c=np.array(c,float);s=np.array(s,float);V=[];F=[]
    for ax in range(3):
        for sg in(-1,1):
            a,b=[i for i in range(3) if i!=ax];na,nb=max(2,int(2*s[a]/h)+2),max(2,int(2*s[b]/h)+2);g=np.zeros((nb,na,3));g[...,a]=np.linspace(-s[a],s[a],na)[None];g[...,b]=np.linspace(-s[b],s[b],nb)[:,None];g[...,ax]=sg*s[ax];k=sum(len(x) for x in V);fl=(sg>0)^(ax==1)
            for j in range(nb-1):
                for i in range(na-1):q=k+j*na+i;f=(q,q+1,q+na+1,q+na);F.append(f if fl else f[::-1])
            V.append(g.reshape(-1,3))
    V=np.vstack(V);V=V@np.array(R).T if R is not None else V;put(n,V+c,F,m)
def lathe(n,c,prof,m,nu=48,ax=(0,1,0),rx=1.,rz=1.,disp=None):
    """prof: list of (radius, height)"""
    p=np.array(prof,float);a=np.linspace(0,2*np.pi,nu,endpoint=False);ax=unit(ax);u=unit(np.cross(ax,[.3,.1,1]) if abs(ax[1])>.9 else np.cross(ax,[0,1,0]));w=np.cross(ax,u)
    if abs(ax[1])>.99:u,w=np.array([1.,0,0]),np.array([0,0,1.])
    r=p[:,0][:,None]*np.ones(nu)[None]
    if disp is not None:r=r+disp(p[:,1][:,None],a[None])
    G=np.array(c)+u*(r*np.cos(a)*rx)[...,None]+w*(r*np.sin(a)*rz)[...,None]+ax*p[:,1][:,None,None];F=faces(len(p),nu,True,False);v=G.reshape(-1,3);put(n,v,orient(v,F),m)
def orient(V,F):
    f=np.array([q[:3] for q in F]);nn=np.cross(V[f[:,1]]-V[f[:,0]],V[f[:,2]]-V[f[:,0]]);c=V.mean(0);s=(nn*(V[f].mean(1)-c)).sum();return F if s>0 else [q[::-1] for q in F]
def tube(n,P_,r,m,k=10,cap=True):
    P_=np.array(P_,float);r=np.broadcast_to(r,(len(P_),)).astype(float);T=np.gradient(P_,axis=0);T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-9;u=np.cross(T[0],[.1,1,.3]);V=[]
    for p,t,q in zip(P_,T,r):u=u-t*(u@t);u/=np.linalg.norm(u);w=np.cross(t,u);a=np.linspace(0,2*np.pi,k,endpoint=False);V.append(p+q*(np.outer(np.cos(a),u)+np.outer(np.sin(a),w)))
    V=np.vstack(V);F=faces(len(P_),k);put(n,V,orient(V,F) if len(P_)<40 else F,m)
def curve(P_,n):from scipy.interpolate import CubicSpline;P_=np.array(P_,float);t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P_,axis=0),axis=1))];return CubicSpline(t,P_)(np.linspace(0,t[-1],n))
def lump(n,c,r,m,seed=0,rough=.12,sub=4,flat=-.75,yaw=0,fine=.03,torn=0):
    """a bread: a round with a crust that is torn here and there"""
    s=trimesh.creation.icosphere(subdivisions=sub);V=s.vertices.copy();g=np.random.default_rng(seed);d=np.zeros(len(V))
    for k,a in((1.7,rough*1.2),(3.1,rough),(6,rough*.6),(13,fine),(26,fine*.6)):
        for _ in range(7):q=g.normal(size=3);q/=np.linalg.norm(q);d+=a*.5*np.sin(V@q*k+g.uniform(0,6.3))/np.sqrt(3.5)
    V=V*(1+d*(.8 if torn else .6))[:,None];
    if torn:A_=np.linalg.qr(g.normal(size=(3,3)))[0];V=(V*[1.18,1,.84])@A_
    # broken off: one or two torn sides, rough and a little hollow
    for k in range(torn):
        q=g.normal(size=3)*[1,.55,1]+[0,.35,.45*(k==0)];q/=np.linalg.norm(q);o_=g.uniform(.30,.55);e=V@q-o_;m_=e>0;rg=sum(np.sin(V@(g.normal(size=3)*f)+g.uniform(0,6)) for f in(4,7,11,17,23))*.045;V[m_]-=q*(e[m_]*.93)[:,None]-q*(rg[m_]*np.clip(e[m_]*6,0,1))[:,None]
    V[:,1]=np.maximum(V[:,1],flat);cy,sy=np.cos(yaw),np.sin(yaw);V=V*np.array(r);V=V@np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]]).T;put(n,V+np.array(c),s.faces,m)
def onto(x,y,h=None):
    """point of the picture that lies on the table top"""
    h=YT if h is None else h;d=(E-h)*F/(y-HZ);return P(x,y,d)
# ---------------------------------------------------------------- the shell
def shell():
    H_=YC;L=ZF-ZB
    plane('wallL',(XL,0,ZF),(0,0,-L),(0,H_,0),'plaster',.08,[(ZF-WIN['z1'],ZF-WIN['z0'],WIN['y0'],WIN['y1'])])
    plane('wallB',(XL,0,ZB),(XR-XL,0,0),(0,H_,0),'plaster',.07)
    plane('wallR',(XR,0,ZB),(0,0,L),(0,H_,0),'plaster',.1)
    plane('wallF',(XR,0,ZF),(XL-XR,0,0),(0,H_,0),'plaster',.1,[(XR-DOOR['x1'],XR-DOOR['x0'],0,DOOR['y1'])])
    plane('floor',(XL,0,ZF),(XR-XL,0,0),(0,0,-L),'floor',.07)
    plane('ceiling',(XL,H_,ZB),(XR-XL,0,0),(0,0,L),'boards',.12)
    for i,z in enumerate(np.arange(ZB+.45,ZF,.92)):box('beams',((XL+XR)/2,H_-.10,z),((XR-XL)/2,.10,.085),'beam',.14)
    # tiles along the foot of the walls: every tile its own, slightly out of line
    T=.1385;g=np.random.default_rng(5);n=int((XR-XL)/T)+1
    for i in range(n):x=XL+.02+(i+.5)*T;box('tiles',(x,T/2+.001,ZB+.006+g.uniform(-.0008,.0008)),(T/2-.0012,T/2-.0012,.006),'tile',.2)
    for i in range(int((ZF-ZB)/T)):z=ZB+.02+(i+.5)*T;box('tiles2',(XR-.006,T/2+.001,z),(.006,T/2-.0012,T/2-.0012),'tile',.2)
def window():
    w=WIN;z0,z1,y0,y1=w['z0'],w['z1'],w['y0'],w['y1'];x=XL
    # post beside the glass, board under it, frame round it, a mullion halfway
    box('wood',(x+.012,(1.208+YC)/2,(z0-.05-3.05)/2),(.022,(YC-1.208)/2,(3.05+z0-.05)/2),'frame',.1);box('wood',(x+.03,(1.208+YC)/2,-2.99),(.030,(YC-1.208)/2,.022),'frame',.1)
    box('wood',(x+.010,(1.07+1.208)/2,(-3.23+ZF-.6)/2),(.020,.069,(3.23+ZF-.6)/2),'frame',.1)
    box('wood',(x+.006,(1.208+y0)/2,(z0+z1)/2),(.022,(y0-1.208)/2,(z1-z0)/2+.05),'frame',.1)
    box('wood',(x+.006,(y1+y1+.11)/2,(z0+z1)/2),(.022,.055,(z1-z0)/2+.05),'frame',.1)
    box('wood',(x+.006,(y0+y1)/2,z0-.02),(.024,(y1-y0)/2,.030),'frameLight',.1);box('wood2',(x+.006,(y0+y1)/2,z1+.04),(.026,(y1-y0)/2+.11,.05),'frame',.1)
    zm=(z0+z1)/2;box('wood2',(x+.008,(y0+y1)/2,zm),(.026,(y1-y0)/2,.038),'frame',.1);box('wood2',(x+.007,2.05,(z0+z1)/2),(.024,.032,(z1-z0)/2),'frame',.1)
    # lead: panes of 13 x 11 cm
    for a,b in((z0+.01,zm-.038),(zm+.038,z1-.01)):
        m=int(round((b-a)/.131))
        for i in range(1,m):box('lead',(x+.004,(y0+y1)/2,a+(b-a)*i/m),(.0020,(y1-y0)/2,.0014),'lead',.3)
        for yy in np.r_[y0+np.arange(1,7)*.1122,2.082+np.arange(1,6)*.112]:
            if yy<y1-.02:box('lead',(x+.006,yy,(a+b)/2),(.0026,.0011,(b-a)/2),'lead',.3)
    plane('glass',(x-.006,y0,z1),(0,0,z0-z1),(0,y1-y0,0),'glass',.12)
def table():
    """top and legs; the cloth over it is worked out by sim_cloth"""
    A=onto(453,1722);B=onto(975,1530);P_=np.array([[XL+.01,-1.345],[A[0],A[2]],[B[0],B[2]],[.165,-2.07],[.03,-2.26],[XL+.01,-2.26]]);return P_
def wicker(f,wr,wv,am):
    """woven surface: f 0..1 along, rows wr, uprights wv"""
    return lambda h,a:am*np.sin(wv*a+np.pi*np.floor(h*wr))*np.abs(np.sin(np.pi*h*wr))**.6
def still():
    y=YT+.004
    # ---- bread basket, oval, woven
    c=np.array([-.108,y,-1.50]);rows=15;pr=[];N=rows*4
    for i in range(N+1):t=i/N;pr.append((.0855+.022*t**.8,.062*t))
    w=lambda h,a:.0016*np.sin(38*a+np.pi*np.floor(h/.062*rows))*np.abs(np.sin(np.pi*h/.062*rows))**.5+.0008*np.abs(np.sin(np.pi*h/.062*rows))
    lathe('basket',c,pr,'wicker',230,rx=1.03,rz=.80,disp=w);lathe('basket',c,[(.0995-.02*t,.062-.050*t) for t in np.linspace(0,1,8)]+[(.03,.010),(.001,.010)],'wicker',80,rx=1.03,rz=.80)
    a=np.linspace(0,2*np.pi,260);q=np.stack([c[0]+.1085*1.03*np.cos(a),np.full(260,y+.0635),c[2]+.1085*.80*np.sin(a)],1)
    for ph in(0,2.1,4.2):tube('basketrim',q+np.stack([.0026*np.cos(a)*np.cos(40*a+ph),.0030*np.sin(40*a+ph),.0026*np.sin(a)*np.cos(40*a+ph)],1),.0026,'straw',6)
    def loop(p0,p1,top,n,tw=14):
        C=curve([p0,(np.array(p0)*.75+np.array(p1)*.25)*[1,0,1]+[0,top*.86+p0[1]*.14,0],(np.array(p0)+p1)/2*[1,0,1]+[0,top,0],(np.array(p0)*.25+np.array(p1)*.75)*[1,0,1]+[0,top*.86+p1[1]*.14,0],p1],60);t=np.linspace(0,1,60)
        for ph in(0,np.pi):tube(n,C+np.stack([0*t,.0030*np.sin(tw*2*np.pi*t+ph),.0030*np.cos(tw*2*np.pi*t+ph)],1),.0036,'straw',7)
    loop(P(150,1512,1.47),P(352,1540,1.425),P(235,1462,1.45)[1],'basketloop');loop(P(445,1405,1.585),P(612,1462,1.54),P(540,1372,1.57)[1],'basketloop')
    # cloth in the basket, grey-white, standing up behind the loaf
    G=np.zeros((20,44,3));
    for i in range(20):
        for j in range(44):
            s=j/43;t=i/19;x0=np.interp(s,[0,.3,.55,1],[120,165,230,345]);top=np.interp(s,[0,.18,.36,.55,.8,1],[1460,1385,1362,1388,1408,1418]);p=P(x0,top,1.56);p[1]=p[1]*(1-t)+(y+.035)*t;p[2]+=.012*np.sin(s*13)*(.4+t)-.02*t;G[i,j]=p
    put('basketcloth',*dress.grid(G,False),'greycloth')
    # ---- loaf and broken breads; (x, y of the foot in the picture, half width px, height m)
    p=P(398,1470,1.50);lump('loaf',(p[0],y+.055,-1.50),(.0545,.036,.050),'crust',3,.05,5,-.9,.2,.016)
    for k,(x,yc_,w_,h_,zz,yw) in enumerate([(804,1511,72,50,.80,.8),(812,1428,40,42,1.,1.4),(874,1424,32,33,.95,2.2),(937,1488,40,38,1.,.5),(722,1462,44,38,.95,.2),(656,1474,44,34,1.,1.),(656,1530,44,30,1.,.3),(762,1438,34,30,1.,.4),(606,1440,30,26,1.,.1)]):
        q=onto(x,yc_+h_*.86);r=1.28*w_*-q[2]/F;e=1.22*h_*-q[2]/F;lump('breads',(q[0],y+e*.80,q[2]-r*.8),(r,e,r*zz),'bread',20+k,.17,4,-.80,yw,.03,1+(k in(3,4)))
    # ---- blue and grey stoneware tankard with a pewter lid
    q=P(408,1300,2.10);R=.0533;pr=[(.030,0),(.036,.004),(.046,.020),(.0525,.036),(.0535,.045),(.0515,.056),(.045,.064),(.0355,.069),(.0325,.073),(.0332,.080),(.0325,.083),(.0332,.090),(.0325,.093),(.0332,.100),(.0328,.105),(.0340,.110),(.0335,.1135),(.030,.115)]
    hb=.118;st=lambda h,a:np.where((h>.018)&(h<.062),.0010*np.maximum(0,np.sin(18*a+np.pi*np.floor(h/.0095))*np.sin(np.pi*h/.0095))**1,0);prf=np.array(pr);hh=np.linspace(0,.115,70);lathe('tankard',(q[0],y,q[2]),list(zip(np.interp(hh,prf[:,1],prf[:,0]),hh)),'stoneware',120,disp=st)
    lathe('pewter',(q[0],y+.1145,q[2]),[(.0345,0),(.0347,.0014),(.033,.0026),(.022,.0036),(.008,.0042),(.0005,.0044)],'pewter',40);z=q[2]
    tube('tankard',curve([(q[0]-.032,y+.100,z+.004),(q[0]-.046,y+.098,z+.008),(q[0]-.0555,y+.082,z+.010),(q[0]-.0560,y+.060,z+.010),(q[0]-.048,y+.040,z+.006)],24),.0062,'stoneware',10)
    tube('pewter',curve([(q[0]-.030,y+.115,z+.004),(q[0]-.0385,y+.117,z+.006),(q[0]-.0365,y+.126,z+.006)],8),[.004,.004,.005,.005,.006,.007,.006,.004],'pewter',8)
    # ---- the pan she pours into
    d=2.02;rz=1.25;c=P(680,1326,d);rr=130/F*d;yr=c[1];h=yr-y;t=np.linspace(0,1,26);pr=[(rr*(.60+.42*np.sin(np.pi*.5*min(1,(k+.05)*1.5))**.9-.05*max(0,k-.72)/.28),h*k) for k in t]+[(rr*1.0,h+.002),(rr*.965,h+.0015),(rr*.935,h-.004),(rr*.93,h-.010)]+[(rr*(.93-.35*k),h-.012-.030*k) for k in np.linspace(0,1,6)]+[(.001,h-.043)]
    lathe('pan',(c[0],y,c[2]),pr,'glaze',90,rz=rz,disp=lambda q_,a:.0006*np.sin(q_/h*40)*(q_<h*.9));yy=yr-.0165;plane_disc('milk',(c[0],yy,c[2]),rr*.915,'milk',rz=rz)
    for sg,x1,y1,dd in((-1,0,0,0),(1,0,0,0)):
        o=np.array([sg,0,.10]);b=np.array([c[0],yr,c[2]])+o*rr;tube('pan',curve([b+[0,-.004,-.016],b+o*.018+[0,-.006,-.014],b+o*.023+[0,-.010,0],b+o*.018+[0,-.016,.014],b+[0,-.022,.016]],22),.0066,'glaze',10)
    O['pan']['c']=(c[0],yy,c[2],rr)
def plane_disc(n,c,r,m,nr=7,nu=48,rz=1.):
    a=np.linspace(0,2*np.pi,nu,endpoint=False);V=[np.array(c)];F=[]
    for i in range(1,nr+1):V+=[np.array([c[0]+r*i/nr*np.cos(t),c[1],c[2]+rz*r*i/nr*np.sin(t)]) for t in a]
    for j in range(nu):F.append((0,1+(j+1)%nu,1+j))
    for i in range(nr-1):
        for j in range(nu):k=1+i*nu;F.append((k+j,k+(j+1)%nu,k+nu+(j+1)%nu,k+nu+j))
    put(n,np.array(V),[f for f in F],m)
def thejug():
    n=96;a=np.linspace(0,2*np.pi,n,endpoint=False);pr=jug.PROF;K=np.linspace(0,pr[-1,0],64);R=np.interp(K,pr[:,0],pr[:,1]);R=gaussian_filter(R,1.1);pr2=list(zip(K,R));b0=pr[-1,0]
    sp=lambda b,q:-.0042*np.exp(-(((q-np.pi+np.pi)%(2*np.pi)-np.pi)/.20)**2)*0+.0045*np.exp(-((b)/.011)**2)*np.exp(-((np.mod(q,2*np.pi)-np.pi)/.24)**2)
    ring_=lambda b,r:jug.M-jug.A*b+r[:,None]*(np.outer(np.cos(a),jug.N)+np.outer(np.sin(a),jug.S))
    V=[ring_(b,r+sp(b,a)) for b,r in pr2]+[ring_(b0+.001,np.full(n,pr2[-1][1]*k)) for k in(.9,.5,.01)];m=len(V);V=np.vstack(V);F_=faces(m,n);put('jug',V,orient(V,F_),'jug')
    K2=np.linspace(0,.155,40);R2=np.interp(K2,K,R)-.0042*np.clip(K2/.006,.25,1);V=[ring_(b-.0008*(b<.001),r+sp(b,a)) for b,r in zip(K2,R2)]+[ring_(.158,np.full(n,.0001))];m=len(V);V=np.vstack(V);put('jug',V,[q[::-1] for q in orient(V,faces(m,n))],'jugin')
    V=np.vstack([ring_(0,R[:1]+sp(0,a)),ring_(-.0008,R2[:1]+sp(0,a))]);f=faces(2,n);put('jug',V,f,'jug');put('jug',V,[q[::-1] for q in f],'jug')
    h=curve(jug.HP,40);tube('jug',h,np.interp(np.linspace(0,1,40),[0,.08,.25,.8,1],[.0100,.0078,.0068,.0072,.0100]),'jug',12)
    # milk: inside up to the lip, and the thread that falls
    s=P(645,1246,jug.DJ-.004)
    O['jug']['lip']=tuple(s)
def hung():
    """basket, brass pail and little frame by the corner"""
    zc=-3.62;cs=lambda x,y,d:P(x,y,d)
    f=[cs(262,322,3.50),cs(545,398,3.60),cs(455,697,3.60),cs(262,636,3.50)];b=[cs(300,318,3.90),cs(572,420,4.02),cs(505,640,4.02),cs(300,610,3.90)];f,b=np.array(f),np.array(b);rows=26
    R_=[];nu=168
    for i in range(rows*4+1):
        t=i/(rows*4);F0=f[0]*(1-t)+f[3]*t;F1=f[1]*(1-t)+f[2]*t;B0=b[0]*(1-t)+b[3]*t;B1=b[1]*(1-t)+b[2]*t;q=[];
        for A_,B_ in((F0,F1),(F1,B1),(B1,B0),(B0,F0)):
            for k in range(nu//4):q.append(A_+(B_-A_)*k/(nu//4))
        q=np.array(q);q=np.stack([gaussian_filter(q[:,k],3,mode='wrap') for k in range(3)],1);c=q.mean(0);o=q-c;o/=np.linalg.norm(o,axis=1,keepdims=True);j=np.arange(nu);d=.0042*np.sin(np.pi*j/2+np.pi*(i//4))*abs(np.sin(np.pi*i/4))**.5;R_.append(q+o*d[:,None])
    G=np.array(R_);V=G.reshape(-1,3);put('hangbasket',V,orient(V,faces(len(G),nu)),'wicker2');G2=np.array([g.mean(0)+(g-g.mean(0))*.955 for g in G[::6]]);V=G2.reshape(-1,3);put('hangbasket',V,[q[::-1] for q in orient(V,faces(len(G2),nu))],'wicker2');bot=G[-1];V=np.vstack([bot,bot.mean(0)[None]]);put('hangbasket',V,[(j,(j+1)%nu,nu) for j in range(nu)]+[(j,nu,(j+1)%nu) for j in range(nu)],'wicker2')
    top=G[0];t=np.arange(nu+1)/nu*2*np.pi;tp=np.vstack([top,top[:1]])
    for ph in(0,2.1,4.2):tube('hangrim',tp+np.stack([0*t,.006*np.sin(34*t+ph),.006*np.cos(34*t+ph)],1),.0062,'wicker2',6)
    tube('hangrim',curve([cs(272,322,3.52),cs(330,316,3.56),cs(400,312,3.6),cs(440,330,3.6),cs(470,366,3.6)],24),.0055,'wicker2',7)
    tube('hangrim',curve([cs(262,322,3.50),cs(252,300,3.62),(XL+.012,cs(255,296,3.66)[1],-3.66)],10),.004,'dark',6);box('dark',(XL+.014,cs(255,296,3.66)[1],-3.66),(.014,.004,.004),'dark')
    # dark cloth strip behind the basket
    G=np.zeros((24,5,3))
    for i in range(24):
        t=i/23;yp=300+345*t;w=np.interp(t,[0,.12,.4,1],[6,22,30,18]);x0=np.interp(t,[0,.15,.5,1],[252,240,246,258])
        for j in range(5):G[i,j]=P(x0+w*j/4,yp,3.66+.02*np.sin(j*2+i*.3))+np.array([.008,0,0])
    put('dark',*dress.grid(G,False),'dark')
    d=4.18;c=P(525,755,d);r=.098;pr=[(.001,-.130),(.050,-.130),(.055,-.126),(.055,-.080),(.060,-.072),(.064,-.052),(.073,-.048),(.088,-.030),(.097,0),(.099,.04),(.098,.066),(.102,.070),(.102,.076),(.098,.078),(.094,.072),(.092,.03),(.085,-.02),(.05,-.035),(.001,-.036)];lathe('pail',(c[0],c[1],-d),pr,'brass',64)
    a=np.linspace(0,np.pi,40);tube('pail',np.stack([c[0]+.099*np.cos(a)*(1-.25*np.sin(a)**6),c[1]+.07+.165*np.sin(a)**.8,-d+.0*a+.02*np.sin(a)],1),.0052,'brass',8);ny=c[1]+.07+.168;box('dark',(c[0]-.0,ny+.002,(-d+ZB)/2),(.004,.004,(d+ZB)/-2+.002 if 0 else abs(-d-ZB)/2),'dark')
    # small frame on the left wall
    z0,z1=-3.60,-4.28;y0=1.145+(930-212)/F*3.60;yt=y0+.95;x=XL
    for cz,cy,sz,sy in(((z0+z1)/2,y0+.035,(z0-z1)/2,.035),((z0+z1)/2,yt-.035,(z0-z1)/2,.035),(z0-.035,(y0+yt)/2,.035,(yt-y0)/2),(z1+.035,(y0+yt)/2,.035,(yt-y0)/2)):box('pictureframe',(x+.020,cy,cz),(.022,sy,sz),'ebony',.12)
    plane('picture',(x+.010,y0+.06,z0-.06),(0,0,z1-z0+.12),(0,yt-y0-.12,0),'picture',.1)
def stove():
    """foot warmer: a box with holes in its lid, open at one side, with a pot of embers"""
    a=P(1640,2008,0+F*E/(2008-HZ));l=P(1487,1966,F*E/(1966-HZ));r=P(1768,1962,F*E/(1962-HZ));u=l-a;v=r-a;a[1]=u[1]=v[1]=0;u*=.93;v*=.93;a=a+(u+v)*.035;h=.143;tk=.008
    def slab(n,o,p,q,y0,y1,m):
        V=np.array([o,o+p,o+p+q,o+q]);V=np.vstack([V+[0,y0,0],V+[0,y1,0]]);F_=[(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)];F_=orient(V,F_);V2,F2=sub_(V,F_,3);put(n,V2,F2,m)
    U,V_=unit(u),unit(v);e=.020;slab('stove',a-(U+V_)*e,u+U*2*e,v+V_*2*e,0,.010,'stovewood');slab('stove',a,u,V_*tk,.010,h-.012,'stovewood');slab('stove',a+v-V_*tk,u,V_*tk,.010,h-.012,'stovewood');slab('stove',a+u-U*tk,U*tk,v,.010,h-.012,'stovewood')
    slab('stove',a,U*tk,v*.06,.01,h-.012,'stovewood');slab('stove',a+v*.94,U*tk,v*.06,.01,h-.012,'stovewood')
    # lid, with its holes as dark rounds just above it
    slab('stove',a-(U+V_)*e*.9,u+U*1.8*e,v+V_*1.8*e,h-.012,h,'stovelid');c=a+(u+v)/2
    H_=[(0,0)]+[(np.cos(t)*.030,np.sin(t)*.030) for t in np.arange(8)*np.pi/4]+[(np.cos(t)*.066,np.sin(t)*.066) for t in np.arange(4)*np.pi/2+np.pi/4]+[(np.cos(t+s)*.066,np.sin(t+s)*.066) for t in np.arange(4)*np.pi/2+np.pi/4 for s in(-.17,.17)]
    for x,z in H_:q=c+U*x+V_*z;t=np.linspace(0,2*np.pi,11)[:-1];R=np.stack([q[0]+.0052*np.cos(t),np.full(10,h+.0006),q[2]+.0052*np.sin(t)],1);put('stoveholes',np.vstack([R,[[q[0],h+.0006,q[2]]]]),[(10,(k+1)%10,k) for k in range(10)],'dark')
    lathe('firepot',(c[0]+V_[0]*-.01,.011,c[2]),[(.03,0),(.045,.01),(.060,.035),(.064,.060),(.069,.066),(.064,.070),(.058,.064),(.055,.045),(.001,.042)],'pot',40);lump('ash',(c[0],.058,c[2]),(.052,.012,.052),'ash',4,.2,3,-.5)
    tube('stick',[P(1500,2018,F*(E-.004)/(2018-HZ)),P(1665,2077,F*(E-.004)/(2077-HZ))],.0042,'straw',6)
def sub_(V,F_,n):
    import trimesh.remesh as rm
    T=np.array([t for f in F_ for t in((f[0],f[1],f[2]),(f[0],f[2],f[3]))]);m=trimesh.Trimesh(V[T].reshape(-1,3),np.arange(len(T)*3).reshape(-1,3),process=False)
    for _ in range(n):m=m.subdivide()
    return m.vertices,m.faces
def all_():
    shell();window();still();thejug();hung();stove();return O
if __name__=='__main__':
    all_();print({k:len(v['V']) for k,v in O.items()},sum(len(v['V']) for v in O.values()))
