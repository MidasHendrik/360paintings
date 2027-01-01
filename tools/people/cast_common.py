"""People of 1884 that stand, walk, row and sit: used on the far bank, in the boats and behind the painter"""
import numpy as np,sys,pickle
from body import Body,unit
from kit import *
OUT={}
def stand(sex,age,T=None,k=1.,turn=0,arms=None,lean=0,step=.0,**m):
    """a standing body with its feet at 0,0,0 looking to +z; arms: {'L':(elbow,wrist,hand)} in metres from the shoulder"""
    b=Body(sex,age,**m);h=b.h*k;H=lambda n:(b.H[b.ix[n]]-[0,b.floor,0])*k;G=dict(pelvis=(*H('root'),.02),neck=(*(H('neck01')+[0,0,lean*.3]),.02),head=(*(H('head')+[0,0,lean*.35+.01]),.02),chest=(0,-.05,1),face=(0,-.06,1),up=(0,1,-.02),k=k)
    for c,g in(('L',1),('R',-1)):
        s=g if c=='L' else -1;p=H('foot.'+c);G['an'+c]=(p[0]*.72,p[1],p[2]+step*(1 if c=='L' else -1),.01);G['hip'+c]=(*H('upperleg01.'+c),.02);G['sole'+c]=(0,-1,0);S_=H('upperarm01.'+c)+[-.01*s,-.01,0];G['sh'+c]=(*S_,.025);e,w_=(arms or {}).get(c,((.05,-.27,-.03),(.06,-.50,.06)))[:2];G['el'+c]=(*(S_+np.array(e)*[s,1,1]*k),.02);G['wr'+c]=(*(S_+np.array(w_)*[s,1,1]*k),.02)
    G.update(T or {});return b,G
def suit(w,coat='coat',pants='pants',shirt='linen',sim=True,base='toigo_male_suit_3',shoe='dark',frock=0,ground=0.,settle=14):
    T=Tailor(w);b=w.b;sk=w.skin((w.head+w.neck>.15)|(w.hand['L']+w.hand['R']>.1),fine=1);w.face(sk);c=T.take(base,coat,1,'suit');c.P;y=T.t(c.P);leg=T.legmax(c.P)
    # the suit is one piece: jacket above, trousers below; cut apart where the jacket ends
    import scipy.sparse as sp;from scipy.sparse.csgraph import connected_components as cc
    F=c.F;A=sp.coo_matrix((np.ones(len(F)*2),(np.r_[F[:,0],F[:,1]],np.r_[F[:,1],F[:,2]])),(len(c.P),)*2);n,l=cc(A,False);L=[]
    for i in range(n):
        f=F[l[F[:,0]]==i]
        if len(f)<20:continue
        q=c.copy();q.F=f;q.compact();L.append(q)
    for q in L:
        t=T.t(q.P);lo,hi=t.min(),t.max();u=T.legmax(q.P).max();q.m=pants if (hi<.45 and u>1.3) else coat if np.ptp(t)>.35 or u<1.3 and hi<.5 else shirt if hi>.9 else coat;q.name={pants:'trousers',coat:'coat'}.get(q.m,'shirt')
    O=[];ax=b.J
    for q in L:
        if q.name!='coat':O.append(q);continue
        r=np.linalg.norm((q.P-T.r.J('neck02'))[:,[0,2]]-np.array([0,.012]),axis=1)/w.size;t=T.t(q.P);z=(q.P[:,2]>T.r.J('neck01')[2]);k=((r<.070)&(t>.90)|(np.abs(q.P[:,0])<.030*w.size)&(t>.80)&z)[q.F].all(1)
        for kk,mm,nn in((k,shirt,'shirt'),(~k,coat,'coat')):
            if kk.any():u=q.copy();u.F=q.F[kk];u.compact();u.m=mm;u.name=nn;O.append(u)
    L=O;follow_all(T,L,fold=.0016,f=(9,3));T.shoes('shoes01',shoe,fine=0);return T,L
def gent(h=.011):
    b,G=stand('male',.55,arms=dict(L=((.10,-.25,-.02),(.10,-.38,.20)),R=((.06,-.27,-.03),(.07,-.50,.06))),muscle=.5,weight=.55,height=.55,step=.06);b.solve(G,tries=2,say='gent').pose('grip','rest');w=Wear(b,h);T,L=suit(w);T.hair('short02');tophat(w);q=b.J('finger3-1.L');w.out.append(tube([q+[0,.05,.02],q+[0,-.02,.03],[q[0]+.02,.0,q[2]+.12]],[.009,.007,.006],'dark',8,name='cane'));OUT['gent']=w.out;return w
def lady(h=.011,par='white2'):
    b,G=stand('female',.5,arms=dict(L=((.08,-.20,.08),(.02,-.10,.26)),R=((.07,-.25,-.02),(.02,-.34,.17))),muscle=.4,weight=.5,height=.5,cup=.55,prop=.75);b.solve(G,tries=2,say='lady').pose('grip','pinch');w=Wear(b,h);T=Tailor(w);sk=w.skin((w.head+w.neck>.15)|(w.hand['L']+w.hand['R']>.1)|(w.foot['L']+w.foot['R']>.2),fine=1);w.face(sk)
    s=skirt(T,'skirt',bustle=.12);o=drape_over(T,s,'skirt',0,1,fall=(.55,.38));j=bodice(T,'jacket');q=basque(T,'jacket');follow_all(T,[s,o,j,q]);buttons(T,j.piece,'dark');w.collar('linen',.03);T.shoes('toigo_ankle_boots_female','dark',0);updo(T);bonnet(w,'hat2',flower='flower');p=b.J('finger3-1.L');parasol(w,p,p+np.array([.06,.78,-.10]),par);OUT['lady']=w.out;return w
if __name__=='__main__':
    import time,ray
    COL=dict(skin=(.86,.68,.58),coat=(.25,.26,.34),pants=(.45,.43,.46),linen=(.92,.9,.86),skirt=(.45,.42,.6),jacket=(.3,.28,.42),hair=(.3,.2,.15),hat2=(.2,.18,.22),dark=(.15,.13,.14),white2=(.92,.9,.85),flower=(.85,.5,.5),leaf=(.35,.5,.3),band=(.6,.3,.28),wood=(.5,.36,.24),eye=(.9,.9,.9))
    for n in sys.argv[1:]:
        t=time.time();globals()[n]();P=OUT[n];print(n,round(time.time()-t,1),'s',sum(len(p.V) for p in P));pickle.dump(P,open(f'/home/claude/ppl/c_{n}.pkl','wb'));L=[(p.V,p.F,np.array(COL.get(p.m,(.6,.6,.62)))*p.T) for p in P];hd=[p for p in P if p.name=='eye'][0].V.mean(0);ray.around(L,f'/tmp/p_{n}.jpg',cols=6,n=4,w=250,h=420,extra=[(hd+np.array(d)*.75,hd-[0,.02,0],30) for d in((.3,.05,1),(1,.05,-.1))])
