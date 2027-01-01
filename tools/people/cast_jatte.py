"""The people of A Sunday on La Grande Jatte. Every one stands or sits at 0,0,0 and looks towards +z; the world puts them in their place.
Sizes, poses and clothes after the painting; each with a real body, its own hair, hat, sleeves, buttons and things in the hands."""
import numpy as np,sys,pickle
from body import Body,unit
from kit import *
from cast_common import stand,suit
import things_bathers as TB
OUT={};Y=np.array([0,1.,0])
def dome(T,m,seat=.0,front=.62,side=.44,back=.34,pleats=20,depth=.010,n=150,rows=34,knee=(.16,.30,.16),seed=1,tint=None,label='skirt',flip=False):
    """a skirt spread out on the grass round somebody who sits: from the waist over knees and lap to the ground"""
    w=T.w;k=w.size;b=w.b;W=w.TP;c0=W[1]*.55+W[2]*.45;up=unit(W[2]-W[0]);rg=np.random.default_rng(seed);a=np.linspace(0,2*np.pi,n,endpoint=False);M=trimesh.Trimesh(*vol.compact(b.Y,w.Fb[((w.arm['L']<.3)&(w.arm['R']<.3))[w.Fb].all(1)]),process=False);d=np.stack([np.sin(a),0*a,np.cos(a)],1);d=unit(d-up*(d@up)[:,None]);loc,ri,_=M.ray.intersects_location(np.tile(c0,(n,1)),d,multiple_hits=True);r0=np.full(n,.0)
    for l,i in zip(loc,ri):r0[i]=max(r0[i],min(np.linalg.norm(l-c0),.24*k))
    r0=np.where(r0<.05,.13*k,r0);r0=np.array([np.mean([r0[(i+j)%n] for j in range(-3,4)]) for i in range(n)])+.014;R=[];ps=rg.uniform(0,6.28,4)
    for i in range(rows):
        s=i/(rows-1);e=s**.8;ang=np.cos(a);far=np.where(ang>0,front*ang**2+side*(1-ang**2),back*ang**2+side*(1-ang**2))*k*(1+.05*np.sin(3*a+ps[0])+.03*np.sin(7*a+ps[1]));r=r0+(far-r0)*e;hip=np.exp(-((s-.20)/.15)**2)*.060*k*(1-.5*np.clip(ang,0,1));y0=c0[1]-seat;y=y0*(1-s)**1.35*(1-.25*s);
        # the knees lift the cloth in front
        x=np.sin(a)*r;z=np.cos(a)*r;kn=sum(knee[2]*k*np.exp(-((x-g*knee[0]*k*.5)**2+(z-knee[1]*k)**2)/(.15*k)**2) for g in(-1,1))*np.sin(np.pi*min(1,s*1.02))**.6;pl=depth*k*np.sin(a*pleats+2.2*np.sin(a*3+ps[2])+s*1.5)*np.clip(s*4,0,1)*(1+.9*s);p=c0*[1,0,1]+np.stack([np.sin(a)*(r+hip+pl),np.maximum(y+kn+pl*.35,.004+.010*k*(.5+.5*np.sin(a*pleats*.5+ps[3]))*(s>.9)),np.cos(a)*(r+hip+pl)],1);R.append(p if s>.0 else c0+d*r0[:,None])
    p=grid(np.array(R),m,True,tint=tint,name=label,flip=True);c=p.V.mean(0);
    if ((p.V-c)*p.N()).sum()<0:p.F=p.F[:,::-1].copy()
    w.out.append(p);return p
def seat(sex,age,arms,k=1.,lean=.05,look=(0,-.10,1),up=(0,1,.05),turn=0.,legs='front',hands=('rest','rest'),say='',**m):
    """somebody sitting on the grass. arms as in stand()"""
    b=Body(sex,age,**m);H=lambda n:b.H[b.ix[n]]*k;q=b.h/1.68*k;s0=.095*q;tr=(b.H[b.ix['neck01']]-b.H[b.ix['root']])[1]*k;c,s=np.cos(turn),np.sin(turn);R=lambda v:np.array([v[0]*c+v[2]*s,v[1],-v[0]*s+v[2]*c]);G=dict(pelvis=(0,s0,0,.015),neck=(*R([0,s0+tr*.985,lean*q]),.02),head=(*R([0,s0+tr*.985+.105*q,(lean+.045)*q]),.02),chest=R([0,-.06-lean,1]),face=unit(look),up=unit(up),k=k)
    for a,g in(('L',1),('R',-1)):
        G['hip'+a]=(g*.085*q,s0,.0,.02)
        if legs=='front':G['kn'+a]=(g*.11*q,.17*q,.40*q,.03);G['an'+a]=(g*.07*q,.07*q,.78*q,.04)
        elif legs=='up':G['kn'+a]=(g*.13*q,.44*q,.30*q,.03);G['an'+a]=(g*.13*q,.075*q,.56*q,.03)
        elif legs=='side':G['kn'+a]=(g*.07*q+.20*q,.12*q,.34*q,.04);G['an'+a]=(g*.05*q+.40*q,.06*q,.05*q,.06)
        S_=R([g*(b.H[b.ix['upperarm01.L']][0])*k,s0+tr*.90,lean*.85*q]);G['sh'+a]=(*S_,.03);e,w_=arms[a][:2];G['el'+a]=(*(S_+R(np.array(e)*[g,1,1]*q)),.02);G['wr'+a]=(*(S_+R(np.array(w_)*[g,1,1]*q)),.02)
        if len(arms[a])>2:G['fingers'+a]=R(np.array(arms[a][2])*[g,1,1])
    b.solve(G,tries=3,say=say).pose(*hands);return b
SKN=lambda w:(w.head+w.neck>.15)|(w.hand['L']+w.hand['R']>.1)
def lady_(b,h=.011,skirt_='skirt',bodice_='bodice',hat=None,sit=False,bust=.1,over=True,collar='white',hairm='hair',bustle=.14,hem=None,dome_={},sleeve=1.9,cuff=True,btn=True,foot='toigo_ankle_boots_female',flare=.13,bare=False,bun=(0,.25,-1.02),pep=True,low=.03,pl=(16,.0055)):
    w=Wear(b,h);T=Tailor(w);sk=w.skin(SKN(w) if not bare else SKN(w)|(w.arm['L']+w.arm['R']>.45)|((w.leg['L']+w.leg['R']>.3)&(w.foot['L']+w.foot['R']<.3)),fine=1);w.face(sk);j=bodice(T,bodice_,sleeve=sleeve);L=[j]
    if sit:follow_all(T,L);dome(T,skirt_,**dome_)
    else:
        s=skirt(T,skirt_,bustle=bustle,flare=flare,low=low,pleats=pl[0],depth=pl[1]);S_=[s]
        if over:S_.append(drape_over(T,s,skirt_,0,1,fall=(.50,.34)))
        if hem:
            q=s.copy();hi,lo=q.P[:,1].max(),q.P[:,1].min();q.m=hem;q.name='hem';q.P=q.P+normals(q.P,q.F)*(.014+.010*np.sin(np.arctan2(q.P[:,0],q.P[:,2])*46))[:,None];q.cut(q.P[:,1]-(lo+.15*(hi-lo)));S_.append(q)
        if pep:L.append(basque(T,bodice_,bustle=.05+bustle*.7,out=.036))
        follow_all(T,S_+L);T.shoes(foot,'black',0)
    if btn:buttons(T,j.piece,'black')
    if collar:w.collar(collar,.032)
    if cuff and sleeve>1.5:
        for c in 'LR':w.cuff(c,1.84,.05,collar or bodice_,.010)
    if hairm:updo(T,hairm,bun=bun)
    if hat:hat(w)
    return w,T
def gent_(b,h=.011,coat='coat',pants='pants',hat=None,hairm='hair',beard=False,base='toigo_male_suit_3',shoe='black'):
    w=Wear(b,h);T,L=suit(w,coat=coat,pants=pants,shirt='white',shoe=shoe,base=base)
    if hairm:T.hair('short02',hairm)
    if beard:
        for g in(-1,1):w.out.append(tube(spline([w.at([0,-.66,.52]),w.at([g*.16,-.68,.50]),w.at([g*.30,-.78,.40])],9),[.0055,.007,.0065,.006,.005,.004,.003,.002,.001],hairm or 'hair',7,flat=.7,name='locks'))
    if hat:hat(w)
    return w,T
def glove(w,m='bag'):
    """long gloves: the skin of hands and lower arms becomes a thing of its own, a little wider, with creases"""
    b=w.b
    for p in [p for p in w.out if p.name=='skin']:
        d=np.full(len(p.V),9.);al=np.zeros(len(p.V))
        for c in 'LR':
            L=[b.J('lowerarm01.'+c),b.J('wrist.'+c),b.J('finger3-1.'+c),b.J('finger3-3.'+c)]
            for i in range(3):u=L[i+1]-L[i];t=np.clip(((p.V-L[i])@u)/(u@u),0,1);e=np.linalg.norm(p.V-L[i]-t[:,None]*u,axis=1);k=e<d;d=np.where(k,e,d);al=np.where(k,i+t,al)
        k=(d<.10)[p.F].all(1)
        if not k.any():continue
        import copy
        g=copy.copy(p);V,F=vol.compact(p.V,p.F[k]);ix=np.unique(p.F[k]);g.V=p.V[ix];rk=np.full(len(p.V),-1);rk[ix]=np.arange(len(ix));g.F=rk[p.F[k]];g.T=np.ones((len(ix),3));g.D=p.D[ix];g.m=m;g.name='glove';N=g.N();a=al[ix];g.V=g.V+N*(.003+.0016*np.sin(a*46)*(a<1.05))[:,None];p.F=p.F[~k];w.out.append(g)
cane=lambda w,p,q,m='wood',r=.007:w.out.append(tube([p,np.asarray(p)*.5+np.asarray(q)*.5,q],[r,r,r*.8],m,8,name='cane'))
# ---------------------------------------------------------------- the couple
def lady():
    b,G=stand('female',.52,dict(up=(0,1,.02),face=(.0,-.08,1)),k=1.03,arms=dict(L=((.05,-.27,-.02),(.03,-.51,.06)),R=((.09,-.21,.10),(-.02,-.02,.22))),muscle=.4,weight=.52,height=.58,cup=.62,prop=.85);b.solve(G,tries=2,say='lady').pose('grip','grip')
    def hat(w):bonnet(w,'black','black',R=.15,cr=.098,h=.125,c=(0,.66,-.06),tilt=-.02,ribbon=False)
    w,T=lady_(b,skirt_='blueskirt',bodice_='black',hat=hat,bustle=.14,hem='hem',flare=.13,bun=(0,.10,-.95),over=False,sleeve=1.2,bare=True,cuff=False,pep=False);glove(w);p=b.J('finger3-1.R');parasol(w,p,p+np.array([-.21,.45,-.50]),'black',R=.305,H=.18,stick='black',lace=.6)
    # the great round flower on the hat: a ball of petals
    c=w.at([.56,.80,.30]);rg=np.random.default_rng(4)
    for i in range(90):
        y=1-2*(i+.5)/90;a_=i*2.4;s_=np.sqrt(1-y*y);d=np.array([s_*np.cos(a_),y,s_*np.sin(a_)]);w.out.append(ball(c+d*[.045,.050,.045],[.0135,.0135,.0135],'rose',7,tint=rg.uniform(.8,1.2),name='petal'))
    earrings(w)
    q=b.J('finger3-1.L')
    for g in(-1,1):w.out.append(tube(spline([q+[0,.02,g*.01],q+[.02*g,-.12,.02],q+[.0,-.36,.03+.02*g],q+[-.02*g,-.52,.02]],14),.0035,'gold',5,cap=False,name='cord'))
    w.out.append(ball(q+[0,-.56,.02],[.05,.07,.03],'bag',12,name='bag'));w.out.append(tube(spline([b.J('spine01')+[.13,.05,.05],b.J('spine03')+[.17,-.02,.08],b.J('root')+[.20,-.16,.10]],16),.045,'bag',10,flat=.25,name='strap'));return w
def gentleman():
    b,G=stand('male',.58,k=1.04,arms=dict(L=((.08,-.27,-.03),(.02,-.25,.22)),R=((.07,-.27,-.02),(.05,-.46,.12))),muscle=.5,weight=.55,height=.62);b.solve(G,tries=2,say='gentleman').pose('grip','hold')
    w,T=gent_(b,coat='violet',pants='violetd',hat=lambda w:tophat(w,'black',band='black',h=.155),beard=True);p=b.J('finger3-1.L');cane(w,p+[-.01,-.015,.05],p+[.13,.30,-1.12],'black');m=b.J('finger2-3.L');w.out.append(tube([m+[0,.0,-.02],m+[.005,.035,.05]],.0065,'bag',7,name='cigar'));f=b.J('spine01')+[.085,.03,.145]
    for i in range(7):w.out.append(ball(f+[.014*np.cos(i),.014*np.sin(i),.004],.010,'rose' if i<6 else 'leaf',7,name='flower'))
    s=skirt(T,'violet',top=.02,low=.34,flare=.02,pleats=6,depth=.004,rows=26,label='coat');follow_all(T,[s]);return w
def child_white():
    b,G=stand('female',.14,k=1.,arms=dict(L=((.04,-.17,.0),(.05,-.32,.05)),R=((.04,-.17,.0),(.03,-.32,.06))),muscle=.5,weight=.55,height=.5);b.solve(G,tries=2,say='white').pose('rest','rest')
    def hat(w):bonnet(w,'whiteblue','whiteblue',R=.20,cr=.105,h=.085,c=(0,.50,-.12),tilt=.05,ribbon=False)
    w,T=lady_(b,skirt_='white',bodice_='white',hat=hat,over=False,bustle=.0,collar=None,btn=False,flare=.10,bare=True,sleeve=.9,cuff=False,pep=False,low=.42)
    w.strands(120,(.6,1.0),.006,seed=5,lift=.004,end=.03,down=.5,hang=5,region=lambda p:p[1]<.2 and p[2]<.2);return w
def mother():
    b,G=stand('female',.5,k=1.02,arms=dict(L=((.07,-.25,.02),(-.03,-.22,.26)),R=((.06,-.27,-.01),(.04,-.50,.05))),muscle=.4,weight=.5,height=.55,cup=.55,prop=.8);b.solve(G,tries=2,say='mother').pose('grip','rest')
    def hat(w):bonnet(w,'lilac','lilac',R=.125,cr=.088,h=.17,c=(0,.52,-.15),tilt=.1,ribbon=False)
    w,T=lady_(b,skirt_='pink',bodice_='maroon',hat=hat,over=False,bustle=.10,flare=.10);p=b.J('finger3-1.L');parasol(w,p,np.array([-.10,2.07,p[2]-.16]),'redumb',R=.43,H=.25);return w
def fisher():
    b,G=stand('female',.5,k=1.,arms=dict(L=((.06,-.24,.04),(.0,-.26,.27)),R=((.06,-.24,.05),(.02,-.24,.28))),muscle=.4,weight=.5,height=.5,cup=.6,prop=.8);b.solve(G,tries=2,say='fisher').pose('grip','grip')
    def hat(w):bonnet(w,'straw','straw',R=.165,cr=.095,h=.10,c=(0,.52,-.12),tilt=-.05,ribbon=False)
    w,T=lady_(b,skirt_='orange',bodice_='maroon',hat=hat,bustle=.25,flare=.13,over=False);p=b.J('finger3-1.L')*.5+b.J('finger3-1.R')*.5;cane(w,p-[0,-.02,.30],p+[0,-.42,2.5],'wood',.006);e=p+np.array([0,-.42,2.5]);w.out.append(tube([e,e+[0,-.9,.15]],.0015,'white',4,cap=False,name='line'));return w
def ladyumb():
    b,G=stand('female',.5,k=1.,arms=dict(L=((.06,-.25,.02),(-.02,-.14,.24)),R=((.05,-.27,0),(.03,-.48,.10))),muscle=.4,weight=.5,height=.5,cup=.5,prop=.8);b.solve(G,tries=2,say='ladyumb').pose('grip','rest');w,T=lady_(b,skirt_='rosedress',bodice_='blued',bustle=.14,hat=lambda w:bonnet(w,'blued','blued',R=.125,cr=.092,h=.08,c=(0,.60,-.18),tilt=.12,ribbon=False),over=True);p=b.J('finger3-1.L');parasol(w,p,p+np.array([0,.66,-.12]),'brownumb',R=.46,H=.2);return w
def dancer_f():
    b,G=stand('female',.5,k=1.,arms=dict(L=((.14,-.16,.10),(.05,-.06,.30)),R=((.14,-.14,.12),(.04,-.02,.32))),muscle=.4,weight=.5,height=.5,cup=.5,prop=.8);b.solve(G,tries=2,say='dancer').pose('rest','rest');w,T=lady_(b,skirt_='rosedress',bodice_='rosedress',bustle=.10,hairm='blond',over=True);return w
def dancer_m():
    b,G=stand('male',.5,k=1.,arms=dict(L=((.14,-.20,.10),(.02,-.22,.30)),R=((.14,-.20,.10),(.02,-.24,.30))),muscle=.5,weight=.5,height=.55);b.solve(G,tries=2,say='dancerm').pose('rest','rest');w,T=gent_(b,coat='white',pants='violetd',hat=lambda w:bowler(w));return w
def bowler(w,m='hat2',R=.135,cr=.094,h=.115):
    U,Z,hu=w.headframe();c=w.at([0,.46,-.13]);up=unit(U*.985-Z*.12);w.out.append(lathe([(.001,h),(cr*.5,h*.97),(cr*.86,h*.76),(cr*.99,h*.42),(cr*1.01,.006),(cr*1.14,-.001),(R,.007),(R*1.0,.012),(cr*1.14,.004),(cr*.97,-.004)],c,up,Z,m,60,sx=.90,sz=1.08,bend=lambda a,r,y:.014*abs(np.sin(a))**2*max(0,(r-cr)/(R-cr)),name='hat'));w.out.append(lathe([(cr*1.02,.005),(cr*1.03,.02),(cr*1.01,.032)],c,up,Z,'black',60,sx=.90,sz=1.08,name='band'));tuck(w,c,up,cr,h)
def kepi(w):
    U,Z,hu=w.headframe();c=w.at([0,.56,-.15]);up=unit(U-Z*.10);w.out.append(lathe([(.001,.088),(.070,.089),(.080,.082),(.092,.035),(.096,.0),(.094,-.004)],c,up,Z,'redsol',48,sx=.9,sz=1.08,name='hat'));w.out.append(lathe([(.097,.0),(.098,.012),(.0955,.026)],c,up,Z,'navysol',48,sx=.9,sz=1.08,name='band'));x=np.cross(U,Z);a=np.linspace(-1.1,1.1,14);G=np.array([[c+Z*np.cos(t)*.098*r+x*np.sin(t)*.083*r-up*(.006+.02*(r-1)*3) for t in a] for r in(1.,1.22,1.42)]);p=grid(G,'black',False,name='peak');p.F=np.r_[p.F,p.F[:,::-1]];w.out.append(p);tuck(w,c,up,.096,.085)
def soldier():
    b,G=stand('male',.45,k=1.02,muscle=.6,weight=.5,height=.58);b.solve(G,tries=2,say='soldier').pose('rest','rest');w,T=gent_(b,coat='navysol',pants='redsol',hat=kepi)
    for g in(-1,1):
        s=b.J('upperarm01.'+('L' if g>0 else 'R'))+[g*.02,.05,0];w.out.append(slab_(s,[.065,.012,.045],'gold'));
        for i in range(12):a=i/11*np.pi-np.pi/2;q=s+np.array([g*np.cos(a)*.068,-.004,np.sin(a)*.05]);w.out.append(tube([q,q+[g*.010,-.05,0]],.005,'gold',5,name='fringe'))
    buttons(T,[p for p in w.out if p.name=='coat'][0],'gold',n=7,r=.008);w.out.append(tube(spline([b.J('spine05')+np.array([np.sin(a)*.165,.02,np.cos(a)*.135+.01]) for a in np.linspace(0,2*np.pi,22)],44),.022,'white',8,flat=.3,name='belt'));return w
slab_=lambda c,r,m:TB.slab(c,r,m)
def trumpeter():
    b,G=stand('male',.5,k=1.02,arms=dict(L=((.10,-.14,.20),(-.10,.06,.36)),R=((.12,-.12,.20),(-.05,.05,.30))),muscle=.5,weight=.5,height=.58);b.solve(G,tries=2,say='trumpeter').pose('grip','grip');w,T=gent_(b,coat='brownc',pants='brownc',hat=lambda w:bowler(w,'blued'));m=w.at([0,-.66,.62]);d=unit(np.array([0,.02,1]));e=m+d*.50;w.out.append(tube([m,m+d*.05,e],[.010,.007,.010],'brass',9,name='horn'));w.out.append(lathe([(.060,.16),(.040,.12),(.022,.06),(.012,.0),(.010,.0),(.020,.06),(.038,.12),(.058,.16)],e-d*.02,d,[0,1,0],'brass',28,name='bell'));w.out.append(tube(spline([m+d*.10,m+d*.14-Y*.05,m+d*.32-Y*.05,m+d*.36],14),.007,'brass',8,name='loop'));return w
def runner():
    b,G=stand('female',.17,dict(),k=1.,arms=dict(L=((.14,-.04,.02),(.28,-.02,.06)),R=((.12,-.08,-.04),(.24,-.14,-.10))),muscle=.5,weight=.5,height=.5,step=.0);G['anL']=(.05,.10,.28,.02);G['knL']=(.06,.42,.20,.03);G['anR']=(-.05,.30,-.26,.02);G['knR']=(-.05,.38,.02,.03);G.pop('soleL');G.pop('soleR');b.solve(G,tries=3,say='runner').pose('flat','flat');w,T=lady_(b,skirt_='orange',bodice_='orange',over=False,bustle=.0,btn=False,flare=.14,bare=True,hairm='blond',sleeve=1.2,cuff=False,pep=False,low=.44,hat=lambda w:bonnet(w,'whiteblue','whiteblue',R=.15,cr=.098,h=.08,c=(0,.60,-.18),tilt=.12,ribbon=False))
    for p in w.out:
        if p.name=='skirt':p.V[:,2]-=.16*np.clip((.8-p.V[:,1])/.4,0,1)**1.5
    w.strands(160,(.9,1.5),.006,m='blond',seed=5,lift=.004,end=.05,down=.1,hang=8,region=lambda p:p[1]<.3 and p[2]<.1);return w
# ---------------------------------------------------------------- sitting on the grass
def sewing():
    b=seat('female',.5,dict(L=((.07,-.22,.10),(-.04,-.24,.28)),R=((.07,-.22,.08),(-.03,-.26,.26))),look=(0,-.55,1),up=(0,1,.45),hands=('pinch','pinch'),say='sewing',muscle=.4,weight=.52,height=.52,cup=.6,prop=.85);w,T=lady_(b,skirt_='plum',bodice_='black',sit=True,hat=lambda w:bonnet(w,'plumhat','plumhat',feather='lilac',R=.165,cr=.10,h=.13,c=(0,.60,-.08),tilt=.0,ribbon=False));q=b.J('finger3-1.L')*.5+b.J('finger3-1.R')*.5;G=[]
    for i in range(16):
        t=i/15;G.append([q+np.array([(u-.5)*(.10+.16*t),.01-.20*t**1.2+.014*np.sin(u*15+t*4),.02+.06*np.sin(t*3)+.012*np.cos(u*17)]) for u in np.linspace(0,1,22)])
    p=grid(np.array(G),'white',False,name='needlework');p.F=np.r_[p.F,p.F[:,::-1]];w.out.append(p);return w
def girl_umb():
    b=seat('female',.48,dict(L=((.08,-.22,.08),(-.02,-.20,.22)),R=((.07,-.24,.02),(.0,-.38,.18))),hands=('grip','rest'),say='girl',muscle=.4,weight=.5,height=.5,cup=.55,prop=.8);w,T=lady_(b,skirt_='lilac',bodice_='maroon',sit=True,dome_=dict(front=.80,side=.60,back=.42),hat=lambda w:bonnet(w,'maroon','maroon',R=.12,cr=.095,h=.13,c=(0,.52,-.12),tilt=.05,ribbon=False));p=b.J('finger3-1.L');parasol(w,p,np.array([.03,1.12,-.03]),'blueumb',R=.37,H=.18);return w
def girl_flowers():
    b=seat('female',.30,dict(L=((.06,-.20,.10),(-.03,-.16,.28)),R=((.06,-.20,.08),(-.02,-.18,.26))),look=(0,-.55,1),up=(0,1,.45),hands=('pinch','pinch'),say='flowers',muscle=.45,weight=.5,height=.5,cup=.45,prop=.7);w,T=lady_(b,skirt_='brownskirt',bodice_='violetd',sit=True,hairm=None,dome_=dict(front=.55,side=.42,back=.36));w.hair(m='blondd',T=.014,front=.55,side=.15,back=-.5,strand=52,amp=.0028,ear=.1);w.strands(90,(.5,.9),.0042,m='blondd',seed=4,lift=.0015,end=.0,down=-.1,wave=.05,hang=0,flat=.35);a=w.at([0,.0,-1.0])
    for i in range(26):
        r=np.random.default_rng(i);o=r.normal(0,.010,3);w.out.append(tube(spline([a+o,a+[0,-.05,-.05]+o*1.6,a+[0,-.17,-.055]+o*2.0,a+[0,-.30,-.02]+o*1.5],12),[.005,.007,.0075,.007]+[.006]*5+[.004,.002,.001],'blondd',6,tint=r.uniform(.85,1.15)*np.ones(3),name='locks'))
    for g in(-1,1):w.out.append(tube(spline([a+[0,-.03,-.03],a+[g*.05,.0,-.045],a+[g*.06,-.035,-.045],a+[0,-.035,-.035]],12),.008,'blueumb',7,flat=.4,name='bow'))
    q=b.J('finger3-1.L')*.5+b.J('finger3-1.R')*.5
    for i in range(13):
        r=np.random.default_rng(40+i);e=q+np.array([r.normal(0,.045),.12+r.uniform(0,.09),.03+r.normal(0,.045)]);w.out.append(tube([q-[0,.07,0],q,e],.0022,'leaf',5,name='stem'));w.out.append(ball(e,[.014,.010,.014],'white' if i%3 else 'whiteblue',8,name='flower'))
        w.out.append(ball((q+e)/2+r.normal(0,.01,3),[.012,.004,.018],'leaf',7,name='leaf'))
    return w
def sitter():
    b=seat('female',.45,dict(L=((.07,-.25,.06),(.0,-.38,.20)),R=((.07,-.25,.06),(.0,-.38,.20))),say='sitter',muscle=.4,weight=.5,height=.5,cup=.55,prop=.8);w,T=lady_(b,skirt_='violetd',bodice_='maroon',sit=True,hat=lambda w:bonnet(w,'hatbrown','maroon',R=.175,cr=.11,h=.16,c=(0,.50,-.10),tilt=.0,ribbon=False),hairm='blondd');return w
def oldlady():
    b=seat('female',.85,dict(L=((.07,-.22,.10),(-.04,-.12,.24)),R=((.07,-.25,.04),(.0,-.36,.18))),look=(0,-.30,1),lean=.10,hands=('grip','rest'),say='old',muscle=.35,weight=.62,height=.4,cup=.6,prop=.5);w,T=lady_(b,skirt_='brownc',bodice_='brownc',sit=True,collar=None,hairm='grey',bun=(0,.1,-1.));s=skirt(T,'brownc',top=.92,low=.46,flare=.10,pleats=9,depth=.008,rows=24,label='shawl');
    V=s.P;k=T.w.size;c=np.array([0,T.r.J('neck01')[1],T.r.J('neck01')[2]]);hh=(c[1]+.03-V[:,1])/(.42*k);d=V-c;d[:,1]=0;l=np.linalg.norm(d,axis=1);r=np.interp(hh,[0,.15,.4,1.1],[.07,.17,.27,.33])*k*(1-.25*np.abs(d[:,2])/(l+1e-6));V[:,0]=c[0]+d[:,0]/l*r;V[:,2]=c[2]+d[:,2]/l*r+.02;q=T.own(Piece(V,s.F,'brownc'),'brownc','shawl');follow_all(T,[q]);w.hair(m='brownc',T=.020,front=.62,side=-.3,back=-.9,strand=8,amp=.002,ear=-.6,name='bonnet');p=b.J('finger3-1.L');parasol(w,p,p+np.array([-.02,.74,-.06]),'rustumb',R=.54,H=.24);return w
def nurse():
    """seen from behind: wide grey cape, white cap with a red ribbon hanging down"""
    b=seat('female',.6,dict(L=((.07,-.25,.06),(.0,-.38,.20)),R=((.07,-.25,.06),(.0,-.38,.20))),say='nurse',muscle=.4,weight=.62,height=.45,cup=.6,prop=.5);w,T=lady_(b,skirt_='greycape',bodice_='greycape',sit=True,hairm='hair',dome_=dict(front=.5,side=.46,back=.34,pleats=14),collar=None);W=w.TP;n=120;a=np.linspace(0,2*np.pi,n,endpoint=False);R=[];c=b.J('neck01')
    for s in np.linspace(0,1,26):r=np.interp(s,[0,.12,.3,1],[.06,.17,.26,.46])*w.size*(1+.03*np.sin(a*7+s*2))+.010*np.sin(a*26)*s;R.append(np.stack([c[0]+np.sin(a)*r,np.full(n,(c[1]+.03)*(1-s)+.02+.01*np.sin(a*9)*s),c[2]+np.cos(a)*r*.86+.05*s],1))
    w.out.append(grid(np.array(R),'greycape',True,flip=True,name='cape'));U,Z,hu=w.headframe();o=w.at([0,.30,-.35]);w.out.append(ball(o,[.105,.085,.10],'white',18,name='cap'))
    for s in np.linspace(0,2*np.pi,30,endpoint=False):q=o+U*np.cos(s)*.112+np.cross(U,Z)*np.sin(s)*.112-Z*.045;w.out.append(ball(q,[.019,.019,.016],'redumb',7,name='ruche'))
    for g in(-1,1):
        P=spline([o-Z*.10-U*.05,c-Z*.16+[g*.02,-.05,0],[g*.035,.36*w.size,c[2]-.34*w.size],[g*.06,.10,c[2]-.46*w.size],[g*.085,.015,c[2]-.56*w.size]],26);w.out.append(tube(P,np.linspace(.022,.034,26),'redumb',8,flat=.15,up=[0,.3,-1],name='ribbon'))
    return w
def greylady():
    b=seat('female',.5,dict(L=((.07,-.22,.10),(-.02,-.26,.27)),R=((.07,-.24,.06),(.0,-.34,.22))),look=(.1,-.35,1),up=(0,1,.3),say='grey',muscle=.4,weight=.5,height=.5,cup=.5,prop=.75);w,T=lady_(b,skirt_='greyv',bodice_='greyv',sit=True,hairm='blondd',dome_=dict(front=.62,side=.5,back=.4));return w
def strawlady():
    b=seat('female',.5,dict(L=((.07,-.22,.10),(-.02,-.24,.27)),R=((.07,-.24,.06),(.0,-.34,.22))),look=(.0,-.35,1),up=(0,1,.3),say='straw',muscle=.4,weight=.5,height=.5,cup=.5,prop=.75);w,T=lady_(b,skirt_='lilac',bodice_='blued',sit=True,hat=lambda w:bonnet(w,'straw','blueumb',R=.17,cr=.095,h=.085,c=(0,.52,-.14),tilt=.0,ribbon=False),dome_=dict(front=.62,side=.5,back=.4));return w
def kid():
    b=seat('female',.10,dict(L=((.05,-.16,.05),(.0,-.24,.14)),R=((.05,-.16,.05),(.0,-.24,.14))),look=(0,-.3,1),say='kid',muscle=.5,weight=.6,height=.5);w,T=lady_(b,skirt_='blued',bodice_='blued',sit=True,hairm=None,btn=False,collar=None,dome_=dict(front=.40,side=.34,back=.28,knee=(.16,.24,.10)));w.hair(m='blondd',T=.016,front=.5,side=.1,back=-.7,strand=46,ear=.0);w.strands(150,(.7,1.2),.006,m='blondd',seed=5,lift=.004,end=.03,down=.4,hang=5,region=lambda p:p[1]<.3 and p[2]<.1);return w
def bluegirl():
    b=seat('female',.42,dict(L=((.10,-.24,.02),(.06,-.34,.22)),R=((.10,-.24,.02),(.06,-.34,.22))),legs='up',look=(0,-.1,1),say='bluegirl',muscle=.4,weight=.5,height=.5,cup=.5,prop=.7);w,T=lady_(b,skirt_='blued',bodice_='blued',sit=True,dome_=dict(front=.62,side=.34,back=.24,knee=(.20,.26,.30)),hat=lambda w:bonnet(w,'hat2','hat2',R=.125,cr=.092,h=.085,c=(0,.60,-.18),tilt=.12,ribbon=False));return w
def gent_sit():
    """top hat and cane, sitting with one knee drawn up"""
    b=seat('male',.55,dict(L=((.08,-.24,.10),(.04,-.20,.36)),R=((.08,-.25,-.02),(.05,-.44,-.02))),k=1.03,legs='up',lean=-.03,look=(0,-.03,1),hands=('grip','flat'),say='gent_sit',muscle=.5,weight=.52,height=.55);w,T=gent_(b,coat='black',pants='black',hat=lambda w:tophat(w,'black',h=.15),beard=True);p=b.J('finger3-1.L');cane(w,p+[0,.40,.10],p+[0,-.34,.02]);e=p+np.array([0,.40,.10]);w.out.append(tube(spline([e,e+[0,.05,.005],e+[0,.055,-.03],e+[0,.02,-.045]],12),.008,'wood',8,name='crook'));return w
def boysit():
    b=seat('male',.25,dict(L=((.10,-.20,.10),(-.02,-.24,.26)),R=((.10,-.20,.10),(-.02,-.24,.26))),legs='up',look=(0,-.1,1),say='boy',muscle=.5,weight=.45,height=.5);w,T=gent_(b,coat='blued',pants='violetd',hat=lambda w:bowler(w,'hat2'));return w
def recline(coat='violetd',pants='hat2',hat=None,name='recline',sex='male'):
    """half lying on one elbow"""
    b=Body(sex,.5,muscle=.5,weight=.5,height=.5);T_=dict(pelvis=(0,.12,0,.02),hipL=(.06,.19,0,.03),hipR=(-.02,.06,0,.03),knL=(.05,.20,.40,.04),knR=(0,.08,.42,.04),anL=(.02,.08,.80,.04),anR=(-.05,.06,.82,.04),neck=(-.02,.50,-.30,.03),head=(-.01,.61,-.31,.03),shL=(.12,.48,-.22,.04),shR=(-.14,.36,-.30,.04),elR=(-.22,.06,-.34,.03),wrR=(-.16,.05,-.10,.04),elL=(.18,.26,-.12,.04),wrL=(.10,.16,.08,.04),chest=(.45,.15,.9),face=(.1,-.05,1),up=(0,1,0),k=1.);b.solve(T_,tries=4,say=name).pose('rest','rest')
    if sex=='male':return gent_(b,coat=coat,pants=pants,hat=hat or (lambda w:tophat(w,'black')))[0]
    w=Wear(b,.011);T=Tailor(w);sk=w.skin(SKN(w),fine=1);w.face(sk);j=bodice(T,coat);s=skirt(T,pants,bustle=.05,follow=1.,pleats=16);low=.0;T.drape([s],ground=((0,low,0),Y),say=name,move=26,settle=16);follow_all(T,[j]);updo(T);return w
def tophat2():return recline()
def darklady():return recline('hat2','blued',name='darklady',sex='female')
def rower():
    """the oarsman: lying back on his elbows, cap, pipe, sleeveless red shirt"""
    b=Body('male',.5,muscle=.74,weight=.55,height=.6);T_=dict(pelvis=(0,.12,0,.02),hipL=(.10,.13,0,.02),hipR=(-.10,.13,0,.02),knL=(.13,.11,.44,.03),knR=(-.11,.44,.34,.03),anL=(.11,.07,.86,.04),anR=(-.13,.08,.60,.03),neck=(.03,.40,-.41,.02),head=(.04,.505,-.385,.02),shL=(.18,.33,-.43,.03),shR=(-.15,.41,-.32,.03),elL=(.26,.055,-.51,.015),elR=(-.25,.17,-.18,.03),wrL=(.19,.05,-.25,.015),wrR=(-.11,.30,-.10,.03),fingersL=(-.1,-.05,1),fingersR=(.6,.5,.6),palmL=(0,-1,0),chest=(.22,.78,.58),face=(.0,.0,1),up=(0,1,-.08),k=1.03);b.solve(T_,tries=4,say='rower').pose('flat','hold');w=Wear(b,.010);T=Tailor(w);sk=w.skin(SKN(w)|(w.arm['L']+w.arm['R']>.2)|(T.t(T.r.Y)>.8),fine=1);w.face(sk)
    ve=T.take('toigo_basic_tucked_t-shirt','redshirt',1,'vest');ve.cut(T.shoulder(ve.P,.06));ve.ease(.005);t=T.t(ve.P);ve.pin=np.where(t>.9,1,.5+.3*S(.8,.9,t));T.drape([T.pants('violet',1.94,.006,.012),ve],ground=((0,.0,0),Y),say='rower');T.shoes('shoes02','bag',0);T.hair('short02');U,Z,hu=w.headframe();c=w.at([0,.57,-.15]);up=unit(U-Z*.10);w.out.append(lathe([(.001,.085),(.06,.084),(.088,.072),(.096,.045),(.094,.012),(.092,.0),(.09,-.004)],c,up,Z,'blued',60,sx=.92,sz=1.1,bend=lambda a,r,y:.008*np.sin(3*a+1)*(y>.04),name='hat'));x=np.cross(U,Z);a=np.linspace(-1.2,1.2,16);G=np.array([[c+Z*np.cos(t)*.102*r+x*np.sin(t)*.086*r+up*(.004-.03*(r-1)) for t in a] for r in(1.,1.25,1.5,1.66)]);p=grid(G,'hat2',False,name='peak');p.F=np.r_[p.F,p.F[:,::-1]];w.out.append(p);tuck(w,c,up,.094,.08)
    m=w.at([.05,-.70,.60]);w.out.append(tube(spline([m,m+[0,-.01,.05],m+[0,-.025,.10],m+[0,-.02,.125]],12),.0045,'black',7,name='pipe'));w.out.append(lathe([(.013,.035),(.016,.03),(.015,.005),(.008,-.006),(.001,-.008)],m+[0,-.02,.128],Y,[0,0,1],'bag',16,name='bowl'));return w
if __name__=='__main__':
    import time,ray,json,os,colorsys
    C=json.load(open('jatte_view.json')) if os.path.exists('jatte_view.json') else {}
    for n in sys.argv[1:]:
        try:
            t=time.time();w=globals()[n]();P=w.out;print(n,round(time.time()-t,1),'s',sum(len(p.V) for p in P));pickle.dump(P,open(f'/home/claude/ppl/j_{n}.pkl','wb'));L=[(p.V,p.F,np.array(C.get(p.m,(.6,.6,.62)))*p.T) for p in P];e=[p for p in P if p.name=='eye'];hd=e[0].V.mean(0) if e else P[0].V.mean(0);ray.around(L,f'/tmp/p_{n}.jpg',cols=4,n=3,w=230,h=330,extra=[(hd+np.array([.35,.06,.68]),hd-[0,.02,0],30)],angles=[(-np.pi/2+.0,.06),(.5,.06),(2.6,.06)])
        except Exception as ex:
            import traceback;print('FAIL',n,traceback.format_exc()[-500:])
