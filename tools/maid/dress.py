"""Green work sleeves with turned-up blue cuffs, white collar, red skirt, tucked-up blue apron, shoes"""
import numpy as np,trimesh,parts,relief,vol
from tubes import *
from geo import *
import geo
def body(H,mask=None):
    F=H.F if mask is None else H.F[mask[H.F].all(1)];return trimesh.Trimesh(H.Y,F,process=False)
def facing(G,n):
    v=np.array([0,E,0])-G;v/=np.linalg.norm(v,axis=-1,keepdims=True);return np.clip((v*n).sum(-1),0,1)
def painted(G,n,polys,amp,lo,hi,**k):
    R,_=relief.relief(polys,lo,hi,**k);return relief.sample(R,G)*np.clip(facing(G,n)/.35,0,1)*amp
def sleeveL(H,nu=128,nv=96):
    R=[ring((1186,916),(1368,990),2.222,.15,.047),ring((1177,906),(1377,988),2.222,.15,.053),ring((1166,930),(1376,1010),2.212,.12,.056),ring((1156,965),(1369,1045),2.198,.1,.057),ring((1146,1002),(1359,1083),2.182,.1,.058),ring((1139,1034),(1346,1122),2.166,.08,.058),ring((1140,1060),(1325,1160),2.152,.08,.054)]
    G,s,a=loft(R,nu,nv,[0,.035,.2,.4,.62,.82,1]);n=outward(G,gnorm(G));rng=np.random.default_rng(1)
    f=painted(G,n,[parts.sleeveL],.0034,26,2.6);w=np.clip(facing(G,n)/.3,0,1);z=noise(rng,nv,nu,3.5,16)*.0026+noise(rng,nv,nu,2,7)*.0007;z*=np.clip((s-.1)/.3,.15,1)[:,None];G=G+n*(f*w+z*(1-w))[...,None];return clear(G,n,body(H),.004)
def cuffL(H,nu=128):
    # outside from the lip down, round the edge, back up the inside
    R=[ring((1139,1050),(1318,1152),2.155,.05,.060),ring((1128,1040),(1325,1156),2.153,.05,.066),ring((1121,1052),(1331,1166),2.15,.05,.067),ring((1114,1080),(1333,1180),2.142,.05,.066),ring((1111,1104),(1322,1203),2.134,.08,.063),ring((1112,1120),(1300,1220),2.128,.1,.060),ring((1118,1122),(1290,1216),2.127,.1,.056),ring((1124,1108),(1296,1198),2.133,.1,.055),ring((1130,1080),(1306,1172),2.142,.1,.054)]
    G,s,a=loft(R,nu,76,[0,.07,.16,.36,.52,.62,.68,.8,1]);n=outward(G[:40],gnorm(G)[:40]);n=gnorm(G);n*=np.sign((n[20]*(G[20]-G[20].mean(0))).sum(-1).mean());rng=np.random.default_rng(2);out=(s<.6)
    f=painted(G,n,[parts.cuffL],.0016,24,2.6)*out[:,None];z=noise(rng,76,nu,7,12)*.0016+noise(rng,76,nu,2.5,5)*.0005;k=np.clip(np.minimum(s,.64-s)/.06,0,1);G=G+n*((f+z)*k[:,None])[...,None];return G
def sleeveR(H,nu=128,nv=96):
    R=[ring((856,802),(976,848),2.46,.5,.044),ring((846,797),(984,850),2.462,.5,.050),ring((818,822),(964,880),2.437,.5,.052),ring((800,858),(952,918),2.41,.5,.054),ring((778,890),(936,950),2.385,.5,.056),ring((760,914),(922,978),2.365,.45,.058),ring((752,936),(906,1012),2.35,.4,.056),ring((756,956),(890,1030),2.33,.35,.050)]
    G,s,a=loft(R,nu,nv,[0,.035,.2,.4,.6,.75,.88,1]);n=outward(G,gnorm(G));rng=np.random.default_rng(3);f=painted(G,n,[parts.sleeveR],.0032,24,2.6);w=np.clip(facing(G,n)/.3,0,1);z=noise(rng,nv,nu,3.5,16)*.0028+noise(rng,nv,nu,2,7)*.0007;z*=np.clip((s-.1)/.3,.15,1)[:,None];G=G+n*(f*w+z*(1-w))[...,None];return clear(G,n,body(H),.004)
def cuffR(H,nu=128):
    f=unit(H.J('wrist.R')-H.J('lowerarm01.R'));el=H.J('lowerarm01.R')
    def rg(c,d,n,r,rb):
        c=P(*c,d);n=unit(n);u=unit(np.cross(n,[0,1,0]));u=u if u[0]>0 else -u;w=unit(np.cross(u,n));return np.r_[c,u,w,r,rb]
    z=np.array([0,0,1.])
    R=[ring((764,944),(882,1034),2.35,.3,.055),ring((744,934),(893,1046),2.345,.3,.063),ring((728,934),(888,1058),2.33,.45,.063),ring((706,941),(868,1068),2.305,.7,.060),ring((694,952),(838,1076),2.275,.95,.055),ring((690,968),(812,1082),2.248,1.15,.046),ring((692,986),(800,1078),2.238,1.2,.040),ring((704,990),(804,1068),2.25,1.15,.040),ring((722,984),(820,1060),2.275,1.0,.042)]
    G,s,a=loft(R,nu,76,[0,.07,.18,.34,.48,.60,.67,.8,1]);n=gnorm(G);n*=np.sign((n[20]*(G[20]-G[20].mean(0))).sum(-1).mean());rng=np.random.default_rng(4);k=np.clip(np.minimum(s,.62-s)/.06,0,1);z=noise(rng,76,nu,6,11)*.0026+noise(rng,76,nu,2.5,5)*.0006;q=painted(G,n,[parts.cuffR],.0014,22,2.6)*(s<.58)[:,None];G=G+n*((z+q)*k[:,None])[...,None];return G
def collar(H,nu=180,nv=34):
    """white linen, turned down over the neck of the jacket; its front edge is the painted one"""
    c,ax=H.nk;fd=H.nf;sd=np.cross(ax,fd);g=H.g;D=H.fc;E0=np.array([0,E,0])
    def hit(x,y,lv=.004):
        d=P(x,y,1.)-E0;t=np.linspace(2.0,2.6,900);p=E0+d*t[:,None];v=g.at(D,p);i=np.argmax(v<lv);return p[i]
    O=np.array([hit(x,y) for x,y in [(1034,660),(1020,674),(1006,697),(992,718),(979,738),(975,752),(986,767),(1005,769),(1030,773),(1048,773),(1080,768),(1110,758),(1150,738),(1172,722),(1197,699),(1225,676)]])
    q=O-c;be=np.arctan2(q@sd,q@fd);r=np.hypot(q@sd,q@fd);i=np.argsort(be);be=be[i];r=r[i];B=np.linspace(-np.pi,np.pi,nu,endpoint=False)
    # the far side goes on in the same width round the nape
    bb=np.r_[-np.pi,-2.3,be,2.3,np.pi];rr=np.r_[.066,.074,r,.074,.066];ro=np.interp(B,bb,rr);ro=gaussian_filter(ro,4,mode='wrap')
    nk=body(H);dirs=np.outer(np.cos(B),fd)+np.outer(np.sin(B),sd);ri=np.zeros(nu);o=c+ax*.006
    loc,ray,_=nk.ray.intersects_location(np.tile(o,(nu,1)),dirs,multiple_hits=True);dd=np.linalg.norm(loc-o,axis=1);ri[:]=.055;
    for k in range(nu):
        z=dd[ray==k];
        if len(z):ri[k]=z.min()
    ri=gaussian_filter(ri,3,mode='wrap')+.003;v=np.linspace(0,1,nv);R=ri[None]+(ro-ri)[None]*v[:,None];hs=np.linspace(.05,-.13,400);Hh=np.zeros_like(R)
    for a in range(nv):
        p=c+dirs[:,None]*R[a][:,None,None]+ax*hs[None,:,None];val=g.at(D,p.reshape(-1,3)).reshape(nu,-1)<.0042;k=np.argmax(val,1);Hh[a]=np.where(val.any(1),hs[k],np.nan)
    Hh[0]=np.fmin(np.nan_to_num(Hh[0],nan=.016),.016)
    for a in range(1,nv):Hh[a]=np.where(np.isnan(Hh[a]),Hh[a-1]-.004,Hh[a])
    top=.016+.004*np.cos(B);Hh=np.minimum(Hh,(top[None]-.0*v[:,None]));e=np.maximum(Hh,top[None]-(v[:,None]**.8)*(top-Hh[-1])[None]*1.0);Hh=np.maximum(gaussian_filter(np.maximum(Hh,e),(1.6,2.5),mode=('nearest','wrap')),Hh)
    Hh=gaussian_filter(Hh,(2.5,9),mode=('nearest','wrap'))+.0012;G=c+dirs[None]*R[...,None]+ax*Hh[...,None];rng=np.random.default_rng(6);n=gnorm(G);n*=np.sign((n@ax).mean());w=noise(rng,nv,nu,5,12)*.0005+painted(G,n,[parts.collar],.0007,22,2.5);G=G+n*(w*np.clip(v*4,0,1)[:,None])[...,None]
    # a turned hem: thickness at the free edge
    ed=G[-1]-n[-1]*.0022;return np.concatenate([G,ed[None],(ed-dirs*.006)[None]])
SK=[(1060,838,1322),(1120,812,1338),(1190,800,1344),(1300,800,1386),(1450,796,1398),(1670,786,1402),(1850,778,1400),(2153,766,1414),(2480,752,1434)]
def waist(H,y=1.035,nu=216,gap=.007):
    """the line of the waist: round the closed jacket"""
    g=H.g;j=int(round((y-g.lo[1])/g.h));S=H.fb[:,j,:]-gap;from_=np.array([H.J('spine03')[0],H.J('spine03')[2]]);a=np.linspace(0,2*np.pi,nu,endpoint=False);t=np.linspace(0,.4,800);R=np.zeros(nu)
    from scipy.ndimage import map_coordinates
    ii,kk=np.where(S<0);c=np.array([g.ax[0][ii].mean(),g.ax[2][kk].mean()])
    for i,q in enumerate(a):
        p=c+np.outer(t,[np.sin(q),np.cos(q)]);v=map_coordinates(S,[(p[:,0]-g.lo[0])/g.h,(p[:,1]-g.lo[2])/g.h],order=1,mode='nearest');k=np.argmax(v>0);R[i]=t[k]
    R=gaussian_filter(R,2.5,mode='wrap');return np.stack([c[0]+R*np.sin(a),np.full(nu,y),c[1]+R*np.cos(a)],1),c,R
def skirt(H,nu=420,nv=170,d=2.415):
    """the red one: heavy wool, gathered at the waist, folds grow downwards"""
    R=[ring((l,y),(r,y),d,0,None) for y,l,r in SK]
    for q in R:q[6:9]=[0,0,1];q[3:6]=[1,0,0];q[10]=q[9]*.93
    G,s,a=loft(R,nu,nv);rng=np.random.default_rng(7);n=outward(G,gnorm(G))
    # irregular pleats: rounded tops, narrow valleys, some end half way
    A=a;f=np.zeros((nv,nu));i=0;t=0.
    c=[];
    while t<2*np.pi-.12:
        w=rng.uniform(.17,.33);c.append((t+w/2,w,rng.uniform(.6,1.25),rng.uniform(-.06,.06),rng.uniform(0,.45)));t+=w
    sc=2*np.pi/t
    for m,w,h,dr,st in c:
        m*=sc;w*=sc;da=(A[None]-m-dr*s[:,None]+np.pi)%(2*np.pi)-np.pi;x=np.abs(da)/(w*.5);b=np.where(x<1,np.sqrt(np.clip(1-x**2.2,0,1)),0);f+=b*h*np.clip((s[:,None]-st*.5)/.5,.12,1)
    f=f-f.mean(1,keepdims=True);amp=np.interp(s,[0,.08,.3,.7,1],[.004,.006,.012,.021,.027]);f=f*amp[:,None]
    fr=np.clip(facing(G,n)/.3,0,1);f=f+noise(rng,nv,nu,14,7)*.002*s[:,None]
    G=G+n*f[...,None];G=clear(G,n,body(H),.012);hem=G[-1,:,1]-.035-.006*np.sin(3*a+1);G[:,:,1]-=hem[None]*(s**3)[:,None];return G
def grid(G,closed=True,flip=True):
    nv,nu=G.shape[:2];return G.reshape(-1,3),faces(nv,nu,closed,flip)
def shoes(H,h=.0035):
    V=[];F=[];k=0
    for c,sg in(('L',1),('R',-1)):
        ft=H.J('foot.'+c);m=(H.Y[:,1]<.125)&(np.linalg.norm(H.Y[:,[0,2]]-ft[[0,2]],axis=1)<.24)&(H.leg>.5);side=H.m.X[:,0]*sg>0;v,f=H.sub(m&side);lo=v.min(0)-.045;hi=v.max(0)+.045;hi[1]=.105;g=vol.Grid(lo,hi,h);D=g.sdf(v,f);a=g.close(D,.05,.007,1.6);y=g.ax[1][None,:,None];a=np.maximum(a,y-.072-.02*0);a=np.maximum(a,.003-y)
        q,t=g.surf(a);q=vol.relax(q,t,8);V.append(q);F.append(t+k);k+=len(q)
    return np.concatenate(V),np.concatenate(F)

HEM=[(838,1310),(855,1350),(880,1390),(898,1405),(920,1440),(950,1485),(985,1550),(1010,1590),(1050,1650),(1100,1700),(1150,1755),(1200,1810),(1250,1860),(1290,1905),(1312,1927),(1325,1915),(1350,1875),(1375,1820),(1395,1785)]
RIDGE=[([(880,1310),(925,1328),(970,1352),(1010,1372),(1045,1396),(1075,1430),(1115,1457),(1160,1470)],13,.0050),([(895,1408),(950,1430),(1010,1454),(1080,1476),(1150,1484),(1225,1475),(1285,1464)],12,.0055),([(925,1455),(975,1500),(1025,1556),(1075,1596),(1120,1628),(1160,1640)],13,.0045),
 ([(1306,1380),(1304,1430),(1293,1490),(1272,1545),(1242,1585),(1208,1618),(1172,1634),(1135,1638)],15,.0095),([(1000,1302),(1070,1313),(1140,1317),(1200,1306)],12,.0035),([(840,1290),(900,1300),(960,1318),(1000,1340)],12,.003)]
def apron_fit(G):
    """the simulated cloth, its edge moved onto the painted edge, the painted folds worked into it"""
    nv,nu=G.shape[:2];G=G.copy();h=np.array(HEM,float)[:15];q=px(G[-1]);vis=(G[-1,:,2]>-2.50)&(q[:,0]<1330);t=np.interp(q[:,0],h[:,0],h[:,1]);
    dy=np.where(vis,-(t-q[:,1])/F*-G[-1,:,2],0);dy=gaussian_filter(np.clip(dy,-.09,.09),6);s=np.linspace(0,1,nv)[:,None]**1.6;G[...,1]+=dy[None]*s
    G=np.stack([gaussian_filter(G[...,k],(.8,.8)) for k in range(3)],-1);n=gnorm(G,False);c=G.mean((0,1));n*=np.sign(((G-[.326,0,-2.42])*n)[...,[0,2]].sum(-1).mean());w=np.clip(facing(G,n)/.35,0,1);q=px(G);d=np.zeros((nv,nu))
    for L,wd,am in RIDGE:
        L=np.array(L,float);a=L[:-1];e=L[1:]-a;r=q.reshape(-1,2);t=np.clip(((r[:,None]-a)*e).sum(2)/(e*e).sum(1),0,1);x=np.linalg.norm(r[:,None]-a-t[...,None]*e,axis=2).min(1).reshape(nv,nu);d+=am*(np.exp(-(x/wd)**2)-.5*np.exp(-((x-wd*2)/(wd*1.1))**2))
    d+=painted(G,n,[parts.blue2],.0010,45,6)
    return G+n*(d*w)[...,None]
def roll(H,th,nu=420,nv=40):
    """top of the apron, rolled and gathered over the band; thickest at her right, where the corner is tucked in"""
    W_,c,_=waist(H,1.03,720,.006);A=np.radians(np.linspace(-78,158,nu));k=((A+th)%(2*np.pi))/(2*np.pi)*720;ba=np.stack([np.interp(k,np.arange(721),np.r_[W_[:,i],W_[0,i]]) for i in range(3)],1);o=np.stack([np.sin(A+th),0*A,np.cos(A+th)],1);D=np.degrees(A)
    top=np.interp(D,[-78,-60,-42,-17,-4,5,18,37,60,158],[1.040,1.052,1.060,1.074,1.073,1.063,1.049,1.041,1.040,1.040]);r=np.interp(D,[-78,-70,-50,-17,0,20,45,100,150,158],[.004,.016,.030,.027,.023,.019,.016,.013,.012,.004])
    rng=np.random.default_rng(8);x=np.cumsum(rng.uniform(.5,1.5,nu));x=x/x[-1]*2*np.pi*34;f=np.sin(x)+.5*np.sin(x*.53+1);ph=np.linspace(0,2*np.pi,nv,endpoint=False);z=noise(rng,nv,nu,4,7)*.0012
    R=r[None]*(1+0*ph[:,None])+f[None]*np.minimum(.0024,r*.16)[None]*(1-.25*np.sin(ph+.5)[:,None])+z;el=1+.55*np.clip(-np.sin(ph),0,1)
    ce=ba+o*(r*.55)[:,None];ce[:,1]=top-r;G=ce[None]+o[None]*(R*np.cos(ph)[:,None])[...,None];G[...,1]+=R*np.sin(ph)[:,None]*el[:,None];return G.transpose(1,0,2)
def ribbon(P_,N_,w,nv=5):
    """flat band along points P_, its width along N_"""
    return np.stack([P_+N_*x for x in np.linspace(-w/2,w/2,nv)],0)
def strings(H,th,red):
    """band of the apron round her back, tied in a bow"""
    W_,c,_=waist(H,1.03,720,.020);e=red[1:9].reshape(-1,3);be=np.arctan2(e[:,0]-c[0],e[:,2]-c[1])%(2*np.pi);ra=np.hypot(e[:,0]-c[0],e[:,2]-c[1]);R=np.array([ra[np.abs((be-q+np.pi)%(2*np.pi)-np.pi)<.05].max() for q in np.linspace(0,2*np.pi,720,endpoint=False)]);R=gaussian_filter(R,12,mode='wrap')+.0035;q=np.linspace(0,2*np.pi,720,endpoint=False);W_=np.stack([c[0]+R*np.sin(q),np.full(720,1.018),c[1]+R*np.cos(q)],1);A=np.radians(np.linspace(150,284,160));k=((A+th)%(2*np.pi))/(2*np.pi)*720;b=np.stack([np.interp(k,np.arange(721),np.r_[W_[:,i],W_[0,i]]) for i in range(3)],1);up=np.tile([0,1.,0],(160,1));L=[ribbon(b,up,.017)]
    a=np.pi+.12;k=int(((a+th)%(2*np.pi))/(2*np.pi)*720);p=W_[k];o=np.array([np.sin(a+th),0,np.cos(a+th)]);s=np.cross([0,1.,0],o);p=p+o*.006
    for sg,l,dr in((1,.060,.018),(-1,.054,.024)):
        t=np.linspace(0,1,40);x=np.sin(np.pi*t)*l*(.92+.08*np.sin(6*t));q=p+s*sg*x[:,None]+np.array([0,1,0])*(-dr*np.sin(np.pi*t)+.016*np.sin(2*np.pi*t))[:,None]+o*(.010*np.sin(np.pi*t)+.006)[:,None];nn=o*.72+np.array([0,.35,0]);L.append(ribbon(q,np.tile(nn/np.linalg.norm(nn),(40,1)),.019))
    for sg,l in((1,.26),(-1,.21)):
        t=np.linspace(0,1,50);q=p+s*sg*(.012+.030*t+.006*np.sin(7*t+sg))[:,None]+np.array([0,-1,0])*(l*t)[:,None]+o*(.012+.055*np.minimum(t*3,1)**.7+.004*np.sin(9*t))[:,None];nn=s*.95+o*.25*np.cos(5*t+sg)[:,None];nn/=np.linalg.norm(nn,axis=1,keepdims=True);L.append(ribbon(q,nn,.018))
    V=[];Fc=[];k=0
    for g in L:v,f=grid(g,False);V.append(v);Fc+=[tuple(i+k for i in q) for q in f];k+=len(v)
    t=np.linspace(0,np.pi,9);a=np.linspace(0,2*np.pi,16,endpoint=False);K=np.stack([[p+o*(.012+.010*np.cos(x))+s*.012*np.sin(x)*np.cos(y)+np.array([0,1,0])*.012*np.sin(x)*np.sin(y) for y in a] for x in t]);v,f=grid(K);V.append(v);Fc+=[tuple(i+k for i in q) for q in f];return np.concatenate(V),Fc
