"""The people of Bathers at Asnières. Joints read in the painting (2200 wide), each with a distance from the painter."""
import numpy as np,sys
from body import Body,unit
from wear import *
from sew import Tailor,Cloth,tuck
F,HZ,EY,CX=2000.,543.,1.2,1100.
def frame(d,oy=0):return lambda x,y,t=0:np.array([(x-CX)/F*(d-t),EY+(HZ-y-oy)/F*(d-t),-(d-t)])
OUT={}
def boy(h=.008):
    J=frame(3.0);b=Body('male',.38,muscle=.62,weight=.52,height=.66,shape={'armslegs/{}-hand-scale-incr':.1},face={'nose/nose-scale-horiz-incr':.0,'nose/nose-hump-incr':.5,'head/head-age-decr':.2})
    T=dict(shL=(*J(1212,757,-.165),.025),shR=(*J(1222,757,.18),.015),elL=(*J(1300,930,-.21),.03),elR=(*J(1310,935,.215),.015),wrL=(*J(1475,1002,-.10),.03),wrR=(*J(1480,1006,.125),.015),hipL=(*J(1186,984,-.09),.012),hipR=(*J(1186,984,.09),.012),knL=(*J(1562,1078,-.10),.02),knR=(*J(1566,1086,.095),.012),anL=(*J(1580,1330,-.09),.03),anR=(*J(1584,1330,.09),.03),neck=(*J(1196,682,0),.02),head=(*J(1230,634,0),.012),face=(.95,-.30,.0),up=(.30,.95,0),chest=(.90,-.42,0),k=(1.,),palmL=(-.25,-.95,0),palmR=(-.25,-.95,0),fingersL=(.93,-.35,.1),fingersR=(.93,-.35,-.08),soleL=(.15,-1,0),soleR=(.15,-1,0))
    b.solve(T,tries=3,say='boy').pose([ [.25,.25,.15],[.28,.3,.2],[.32,.35,.2],[.4,.4,.25],[.1,.1,.1]],[ [.22,.22,.15],[.26,.28,.2],[.3,.33,.2],[.38,.4,.25],[.1,.1,.1]]);w=Wear(b,h)
    sk=w.skin(np.ones(len(b.Y),bool),fine=1);w.face(sk)
    T_=Tailor(w);low=b.J('upperleg01.L')[1]-.11;T_.drape([T_.pants('trunks',.52,.006,.006,'trunks',fine=2)],ground=((0,low,0),(0,1,0)),say='boy')
    T_.hair('short02',fine=1,out=.004);w.strands(420,(.3,.6),.0036,seed=4,lift=.0006,end=.001,down=.1,wave=.06,hang=0,flat=.3);w.strands(150,(.28,.5),.0052,seed=14,lift=.002,end=.02,down=.35,wave=.25,hang=3,flat=.35,region=lambda p:p[1]<-.02 and p[2]<.15 or p[2]>.55 and p[1]<.5)
    OUT['boy']=w.out;return w

def hat_place(w,c,up,fwd):return dict(c=np.asarray(c,float),up=unit(up),fwd=unit(fwd))
def redhat(h=.008):
    J=frame(3.3);b=Body('male',.33,muscle=.56,weight=.78,height=.62)
    T=dict(shR=(*J(1938,1024,.145),.015),shL=(*J(1930,1022,-.14),.03),elR=(*J(2130,1046,.19),.012),elL=(*J(2104,1040,-.17),.03),wrR=(*J(2058,950,.055),.015),wrL=(*J(2054,950,-.05),.02),hipR=(*J(2000,1232,.08),.02),hipL=(*J(2000,1232,-.08),.02),knR=(*J(1994,1480,.09),.05),knL=(*J(1990,1480,-.09),.05),anR=(*J(1960,1720,.09),.06),anL=(*J(1960,1720,-.09),.06),neck=(*J(1934,985,0),.02),head=(*J(1966,938,0),.015),k=1.12,face=(.97,.20,.02),up=(-.24,.97,0),chest=(.95,.05,0),fingersR=(-.15,.98,-.12),fingersL=(-.15,.98,.12),palmR=(-.55,.1,-.8),palmL=(-.55,.1,.8))
    b.solve(T,tries=4,say='redhat').pose([[.55,.55,.3],[.6,.6,.3],[.65,.6,.3],[.7,.6,.3],[.3,.2,.2]],[[.55,.55,.3],[.6,.6,.3],[.65,.6,.3],[.7,.6,.3],[.3,.2,.2]]);w=Wear(b,h)
    sk=w.skin(np.ones(len(b.Y),bool),fine=1);w.face(sk);T_=Tailor(w);c=T_.pants('orange',.58,.006,.012,'trunks',fine=2);c.tint=None;T_.drape([c],say='redhat');t=c.piece;tt=T_.t(c.P);k=S(.155,.165,tt)[:,None];t.T[:len(k)]=(1-k)+k*[.62,1.0,1.25];t.T[len(k):]=[.9,.95,1]
    w.hair(T=.006,front=.55,side=.05,back=-.55,strand=50,ear=.0)
    U,Z,hu=w.headframe();up=unit(U*.70-Z*.72);fw=unit(Z*.70+U*.72);c=w.at([0,.26,-.22])
    wob=lambda a,r,y:(.008*np.sin(a*3+1)+.006*np.sin(a*5))*(r/.13)
    P=[(.001,.158),(.035,.156),(.066,.146),(.090,.126),(.104,.098),(.110,.066),(.114,.034),(.121,.006),(.133,-.022),(.139,-.032),(.1385,-.036),(.130,-.026),(.118,.004),(.110,.034)]
    w.out.append(lathe([(r*.89,y*.84) for r,y in P],c,up,fw,'hat',80,sx=.98,sz=1.06,bend=wob,name='hat'));tuck(w,c,up,.108,.14,low=-.03);OUT['redhat']=w.out;return w
def backboy(h=.009):
    J=frame(5.9);b=Body('male',.27,muscle=.52,weight=.48,height=.5);f=unit([-.34,-.05,-1.])
    T=dict(shL=(*J(1486,900,.03),.02),shR=(*J(1592,896,-.03),.02),elL=(*J(1462,985,-.06),.04),elR=(*J(1612,985,-.08),.04),wrL=(*J(1462,1050,-.24),.06),wrR=(*J(1600,1050,-.26),.06),hipL=(*J(1510,1062,.0),.03),hipR=(*J(1558,1062,-.02),.03),knL=(*J(1500,1210,-.12),.05),knR=(*J(1560,1210,-.12),.05),anL=(*J(1500,1360,.03),.06),anR=(*J(1560,1360,.0),.06),neck=(*J(1518,870,0),.02),head=(*J(1496,842,-.02),.015),face=unit([-.62,-.34,-.75]),up=unit([-.18,.97,-.1]),chest=f,k=(1.,))
    b.solve(T,tries=3,say='backboy').pose();w=Wear(b,h);sk=w.skin(np.ones(len(b.Y),bool),fine=1);w.face(sk);T_=Tailor(w);T_.drape([T_.pants('blue',.50,.006,.008,'trunks',fine=2)],say='backboy');T_.hair('short02','blond',out=.003);w.strands(380,(.3,.6),.0034,m='blond',seed=5,lift=.0006,end=.002,down=.1,wave=.10,hang=0,flat=.3);OUT['backboy']=w.out;return w
def strawhat(w,m='straw',band='band',R=.20,cr=.088,ch=.105,tilt=(0,1,0),c=None,up=None,fwd=None,sag=.03,name='hat'):
    """a real straw hat: plaited rings, band with a knot"""
    U,Z,hu=w.headframe();up=U if up is None else unit(up);fw=Z if fwd is None else fwd;c=w.at([0,.42,-.13]) if c is None else c;b=lambda a,r,y:-sag*((r-cr)/(R-cr)).clip(0)**1.5*(1+.5*np.cos(2*a)+.25*np.sin(3*a+1)) if np.isscalar(r) is False else -sag*max(0,(r-cr)/(R-cr))**1.5*(1+.5*np.cos(2*a)+.25*np.sin(3*a+1))
    P=[(.001,ch+.004)]+[(cr*.92*t,ch+.004*(1-t)) for t in(.35,.6,.8,.95)]+[(cr*.965,ch-.006),(cr*.985,ch*.6),(cr,ch*.25),(cr*1.02,.006),(cr*1.10,.0)]+[(cr+(R-cr)*t,-.002) for t in np.linspace(.2,1,12)]+[(R*1.006,-.005),(R*.99,-.008)]+[(cr+(R-cr)*t,-.010) for t in(.7,.4,.1)]+[(cr*.96,-.004),(cr*.94,ch*.5)]
    Q=lathe(P,c,up,fw,m,96,sx=.90,sz=1.06,bend=b,name=name);x=unit(np.cross(up,unit(np.asarray(fw)-up*np.dot(fw,up))));r=np.linalg.norm((Q.V-c)-np.outer((Q.V-c)@unit(up),unit(up)),axis=1);Q.T*=(1-.10*(np.sin(r*900)>.3)*(r>cr*1.05)-.08*(np.sin(((Q.V-c)@unit(up))*900)>.3)*(r<cr*1.05))[:,None];w.out.append(Q);tuck(w,c,up,cr,ch)
    w.out.append(lathe([(cr*1.045,.004),(cr*1.055,.018),(cr*1.045,.030),(cr*1.02,.031)],c,up,fw,band,96,sx=.90,sz=1.06,name='band'));z=unit(np.asarray(fw)-unit(up)*np.dot(fw,unit(up)))
    for g in(-1,1):w.out.append(tube([c+x*cr*.96*.92+unit(up)*.018,c+x*(cr*.96+.018)+z*g*.022+unit(up)*.022,c+x*(cr*.96+.016)+z*g*.040+unit(up)*.006],[.007,.010,.006],band,8,flat=.4))
    return c,up
def hatman(h=.010):
    J=frame(4.45);b=Body('male',.45,muscle=.60,weight=.50,height=.52)
    T=dict(shR=(*J(252,606,.17),.012),shL=(*J(246,604,-.17),.03),elR=(*J(424,668,.20),.012),elL=(*J(420,672,-.19),.03),wrR=(*J(404,664,-.05),.02),wrL=(*J(396,690,.07),.02),hipR=(*J(198,812,.09),.012),hipL=(*J(198,812,-.09),.012),knR=(*J(404,704,.10),.012),knL=(*J(392,706,-.09),.02),anR=(*J(538,866,.10),.012),anL=(*J(500,852,-.12),.02),toeR=(*J(604,892,.11),.02),toeL=(*J(570,862,-.13),.03),neck=(*J(234,584,0),.015),head=(*J(288,550,0),.012),chestp=(*J(196,628,0),.015),mid=(*J(166,716,0),.02),face=(.95,-.30,.05),up=(.28,.95,0),fingersR=(-.15,-.25,-.95),fingersL=(.05,-.20,.97),palmR=(-.1,-1,.1),palmL=(.25,.95,-.1))
    b.solve(T,tries=4,say='hatman').pose('cup','cup');w=Wear(b,h);al=np.maximum(w.arm['L'],w.arm['R']);t=w.trunk(b.Y)[0]
    sk=w.skin(np.ones(len(b.Y),bool),fine=1);w.face(sk);T_=Tailor(w);low=b.Y[b.skin_][:,1].min()
    tr=T_.pants('blue',1.17,.008,.020);ve=T_.take('toigo_basic_tucked_t-shirt','vest',1,'vest');ve.cut(T_.shoulder(ve.P,.06));ve.ease(.004+.010*S(.9,.5,T_.t(ve.P)));t=T_.t(ve.P);ve.pin=np.where(t>.9,1,.5+.3*S(.2,.12,t)+.3*S(.8,.9,t))
    sa=T_.take('toigo_basic_tucked_t-shirt','sash',2,'sash');sa.cut(T_.t(sa.P)-.37);sa.ease(.017)
    T_.drape([ve,tr],ground=((0,low,0),(0,1,0)),say='hatman');T_.follow(sa,.0032,(24,5))
    T_.hair('short02');strawhat(w,c=w.at([0,.50,-.10]),R=.215,cr=.100,ch=.130,up=unit(w.headframe()[0]*.91-w.headframe()[1]*.42),sag=.040);OUT['hatman']=w.out;return w
def shoes(w,m='boot',shaft=1.72,sole='dark',heel=.018,lace=False,toe=.0):
    """boots over the real feet: leather, sole, heel, welt"""
    for c in 'LR':
        g=w.g;u,r,ph,ax,(l1,l2)=w.along(c,w.Q,'leg');b=w.b;A=w.sd('leg'+c);ft=b.G[b.ix['foot.'+c]];dn=unit(ft@[0,-1.,0]);fw=unit(ft@[0,0,1.]);
        fm=w.foot[c]>.5;low=(b.Y[b.skin_][fm[b.skin_]]@dn).max();d=(w.Q@dn).reshape(g.n);f=np.minimum(A,g.close(A,.028,0,1.3))-.007;f=np.maximum(f,(shaft-u).reshape(g.n)*.42*w.size);f=np.maximum(f,d-low-.004);p=w.surf(f,m,5,name='boot');V=p.V;s_,_,_,_,_=w.along(c,V,'leg');p.dent(.0022*np.cos(s_*95+2*noise(V,18,3))*S(1.98,1.86,s_)*S(1.62,1.78,s_));hl=b.J('foot.'+c);p.T*=(1-.25*(V@dn>low-.012))[:,None];w.out.append(p)
        k=(w.Q-hl)@fw;q=np.maximum(np.maximum(g.close(A,.03,0,1.3)-.011,d-low-.012),low-.006-d);hh=np.maximum(np.maximum(np.maximum(g.close(A,.03,0,1.3)-.010,(k-.012).reshape(g.n)),d-low-.012-heel),low-d);w.out.append(w.surf(np.minimum(q,hh),sole,3,name='sole'))
def lying(h=.0085):
    J=lambda x,y,d:frame(d)(x,y);b=Body('male',.50,muscle=.58,weight=.60,height=.50)
    q=1.08;J0=J;J=lambda x,y,d:J0(x,y,d*q)
    T=dict(neck=(*J(404,1134,2.16),.02),head=(*J(350,1090,2.18),.012),face=unit([.66,.34,-.66]),up=unit([-.66,.74,.0]),shR=(*J(454,1078,2.04),.015),shL=(*J(338,1196,2.20),.03),elL=(*J(118,1222,2.24),.015),wrL=(*J(262,1118,2.16),.02),elR=(*J(600,1210,2.36),.05),wrR=(*J(640,1300,2.52),.06),hipR=(*J(772,1262,1.96),.015),hipL=(*J(768,1392,2.00),.025),knR=(*J(1060,1345,2.22),.03),knL=(*J(1040,1404,2.22),.04),anR=(*J(1250,1376,1.94),.015),anL=(*J(1262,1410,1.98),.025),soleR=unit([.9,-.1,.35]),soleL=unit([.9,-.2,.35]),chest=unit([.15,-.30,-.93]),chestp=(*J(470,1140,2.02),.03),k=(.95,))
    b.solve(T,tries=5,say='lying').pose('cup','rest');w=Wear(b,h);t=w.trunk(b.Y)[0]
    sk=w.skin((w.head+w.neck>.15)|(t>.85)|(w.hand['L']+w.hand['R']>.1),fine=1);w.face(sk)
    T_=Tailor(w);V=b.Y[b.skin_];low=np.percentile(V[:,1],.5);T_.drape([T_.pants('trousers',1.90,.006,.008,high=.02),T_.smock('white',low=-.05,skirt=.14,ease=.021,flare=.07)],ground=((0,low,0),(0,1,0)),settle=34,say='lying');T_.shoes()
    w.collar('white',.030,thick=.006,lean=.3)
    T_.hair('short02');U,Z,hu=w.headframe();c=w.at([0,.40,-.12]);U=unit(U+np.array([.16,.16,0]));R=.130;cr=.092;roll=lambda a,r,y:.018*abs(np.sin(a))**2*max(0,(r-cr)/(R-cr))-.006*np.cos(a)*max(0,(r-cr)/(R-cr))
    w.out.append(lathe([(.001,.122),(.03,.120),(.058,.110),(.078,.090),(.090,.062),(.0945,.030),(cr,.006),(.099,.001),(.112,-.001),(.126,.001),(R,.006),(R+.002,.010),(R-.001,.012),(R-.008,.006),(.112,.003),(.097,-.004),(.090,.02)],c,unit(U*.985-Z*.17),Z,'hat2',90,sx=.90,sz=1.08,bend=roll,name='hat'));w.out.append(lathe([(.0965,.005),(.0975,.016),(.0965,.028),(.093,.029)],c,unit(U*.985-Z*.17),Z,'dark',90,sx=.90,sz=1.08,name='band'));tuck(w,c,unit(U*.985-Z*.17),cr,.115);OUT['lying']=w.out;return w
def man1(h=.012):
    J0=frame(13.2);J=lambda x,y,t=0:J0(458+(x-470)*1.06,y-2,t);b=Body('male',.5,muscle=.5,weight=.5)
    T=dict(shR=(*J(452,574,.16),.02),shL=(*J(446,574,-.17),.03),elR=(*J(470,604,.19),.02),elL=(*J(478,606,-.16),.03),wrR=(*J(500,604,.08),.03),wrL=(*J(502,604,-.06),.03),hipR=(*J(424,638,.09),.02),hipL=(*J(424,638,-.09),.02),knR=(*J(472,610,.12),.02),knL=(*J(480,614,-.08),.03),anR=(*J(514,648,.12),.02),anL=(*J(516,650,-.10),.03),neck=(*J(450,558,0),.02),head=(*J(456,546,0),.02),face=(.9,-.1,.35),up=(.15,.98,0),chest=(.9,-.3,0),k=(.98,))
    b.solve(T,tries=3,say='man1').pose('cup','cup');w=Wear(b,h);sk=w.skin((w.head+w.neck>.15)|(w.hand['L']+w.hand['R']>.1));w.face(sk);T_=Tailor(w);low=b.Y[b.skin_][:,1].min();T_.drape([T_.pants('white',1.95,.006,.008,high=.10),T_.jersey('white',1.9,.010,.012)],ground=((0,low,0),(0,1,0)),say='man1');w.collar('white',.03);T_.shoes(fine=0);T_.hair('short02',fine=0);U,Z,hu=w.headframe();c=w.at([0,.42,-.12]);w.out.append(lathe([(.001,.118),(.058,.108),(.090,.062),(.096,.006),(.112,-.001),(.138,.006),(.137,.010),(.112,.003),(.095,-.004)],c,unit(U*.99-Z*.1),Z,'hat2',56,sx=.90,sz=1.08,name='hat'));tuck(w,c,unit(U*.99-Z*.1),.096,.11);OUT['man1']=w.out;return w
def man2(h=.012):
    J=frame(15.6);b=Body('male',.42,muscle=.5,weight=.45)
    T=dict(shR=(*J(524,606,.15),.03),shL=(*J(524,608,-.18),.03),elR=(*J(508,630,.22),.03),elL=(*J(510,632,-.24),.03),wrR=(*J(494,620,.02),.04),wrL=(*J(494,622,-.02),.04),hipR=(*J(560,624,.34),.02),hipL=(*J(566,626,.18),.02),knR=(*J(592,638,.62),.02),knL=(*J(598,638,.48),.02),anR=(*J(622,648,.94),.02),anL=(*J(630,648,.80),.02),neck=(*J(516,603,0),.02),head=(*J(508,594,0),.02),face=(-.95,-.05,-.2),up=(-.05,1,0),chest=(-.3,-.95,-.1),k=(.98,))
    b.solve(T,tries=3,say='man2').pose('cup','cup');w=Wear(b,h);sk=w.skin((w.head+w.neck>.15)|(w.hand['L']+w.hand['R']>.1));w.face(sk);T_=Tailor(w);low=np.percentile(b.Y[b.skin_][:,1],1);T_.drape([T_.pants('blue',1.95,.006,.008,high=.10),T_.jersey('red',1.9,.010,.012)],ground=((0,low,0),(0,1,0)),say='man2');w.collar('red',.03);T_.shoes(fine=0);T_.hair('short02',fine=0);strawhat(w,R=.165,ch=.085);OUT['man2']=w.out;return w
PIC='/home/claude/360paintings/public/paintings/seurat.jpg'
COL=dict(skin=(.86,.72,.64),hair=(.35,.24,.2),trunks=(.62,.32,.34),eye=(.9,.9,.9),dark=(.2,.18,.2),vest=(.62,.64,.72),sash=(.8,.55,.58),blue=(.25,.3,.45),straw=(.85,.8,.6),band=(.7,.4,.35),hat=(.75,.3,.25),hat2=(.25,.15,.15),white=(.9,.88,.86),trousers=(.2,.13,.14),boot=(.4,.25,.2),red=(.72,.3,.25),orange=(.85,.5,.35),rug=(.45,.28,.24),blond=(.72,.5,.34))
def show(n,P,cam,pic,COL,head=True):
    import ray
    L=[(p.V,p.F,np.array(COL.get(p.m,(.6,.6,.62)))*p.T) for p in P];hd=[p for p in P if p.name in('hair','eye')] or P[:1];c=hd[0].V.mean(0)-[0,.03,0];ax=hd[0]
    ray.around(L,f'/tmp/p_{n}.jpg',cols=6,n=8,w=250,h=320,extra=[(c+np.array(d)*.62,c,30) for d in((1,0,.1),(.7,.05,.72),(0,.1,1),(-.7,.1,-.7))] if head else ());ray.over(L,cam,pic,f'/tmp/o_{n}.jpg')
if __name__=='__main__':
    import time,pickle
    for n in sys.argv[1:]:
        t=time.time();globals()[n]();P=OUT[n];print(n,round(time.time()-t,1),'s',sum(len(p.V) for p in P),'points');pickle.dump(P,open(f'/home/claude/ppl/b_{n}.pkl','wb'));show(n,P,(F,HZ,EY,CX),PIC,COL)
