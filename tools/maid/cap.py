"""The linen cap: points of its edge and outline, unprojected and expressed in the axes of the head; the far side is the mirror of the near side"""
import numpy as np,trimesh
from scipy.interpolate import RBFInterpolator,CubicSpline
from scipy.ndimage import gaussian_filter
from geo import *
FRONT=[(917,620,2.335),(919,598,2.331),(930,570,2.325),(950,535,2.312),(975,495,2.295),(995,455,2.275),(1008,433,2.26),(1030,421,2.235),(1060,422,2.205),(1095,420,2.19),(1130,427,2.183),(1170,443,2.178),(1200,460,2.178),(1226,474,2.185),(1229,500,2.196),(1231,530,2.208),(1235,560,2.222),(1239,585,2.236),(1236,612,2.25),(1239,640,2.268),(1242,662,2.28)]
OUT=[(1060,385,2.25),(1090,360,2.26),(1120,340,2.27),(1150,331,2.28),(1180,330,2.285),(1215,336,2.29),(1245,352,2.30),(1268,372,2.305),(1282,400,2.31),(1291,432,2.315),(1291,470,2.325),(1286,500,2.33),(1296,530,2.335),(1309,565,2.345),(1313,600,2.355),(1316,650,2.365),(1319,690,2.37)]
# lower edge, from her left front round the nape to her right front (axes of the head)
LOW=[(.101,-.030,-.012),(.114,-.045,-.046),(.121,-.064,-.088),(.092,-.083,-.108),(.05,-.092,-.112),(0,-.095,-.110),(-.05,-.094,-.106),(-.088,-.088,-.086),(-.106,-.082,-.05),(-.111,-.076,-.012),(-.115,-.068,.022)]
BACK=[(0,.118,-.096),(0,.07,-.117),(0,.02,-.124),(0,-.04,-.119),(.05,.02,-.116),(-.05,.02,-.116),(.055,-.04,-.115),(-.055,-.04,-.113)]
def cap(H,na=224,ns=72,thick=.0022):
    R=H.m.Rh;o=H.J('head');L=lambda p:(np.asarray(p)-o)@R;W=lambda l:np.asarray(l)@R.T+o;c=np.array([0,.03,-.008])
    fr=np.array([L(P(*p)) for p in FRONT]);ou=np.array([L(P(*p)) for p in OUT]);mi=ou[5:]*[-1,1,1];mi=mi[np.r_[0:len(mi)]];lo=np.array(LOW);side=np.array([(-.098,.03,-.01),(-.103,-.02,-.02),(.084,.05,.0),(.092,.01,-.01),(-.088,.075,.0)])
    K=np.vstack([fr,ou,mi[:-2],lo,BACK,side]);d=K-c;r=np.linalg.norm(d,axis=1);f=RBFInterpolator(d/r[:,None],r,kernel='thin_plate_spline',smoothing=2e-5)
    # closed edge: front, then under
    e=np.vstack([fr,lo]);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.vstack([e,e[:1]]),axis=0),axis=1))];cs=CubicSpline(s,np.vstack([e,e[:1]]),bc_type='periodic');t=np.linspace(0,s[-1],na,endpoint=False);ed=cs(t);ed=.5*ed+.5*np.array([np.interp(t,s,np.vstack([e,e[:1]])[:,i]) for i in range(3)]).T
    isfr=t<s[len(fr)-1];pole=np.array([0,.28,-1]);pole/=np.linalg.norm(pole);b=ed-c;rb=np.linalg.norm(b,axis=1);b=b/rb[:,None]
    S=np.linspace(0,1,ns)**.85;an=np.arccos(np.clip(b@pole,-1,1));D=(np.sin(np.outer(1-S,an))[...,None]*pole+np.sin(np.outer(S,an))[...,None]*b)/np.sin(an)[None,:,None]
    r=f(D.reshape(-1,3)).reshape(ns,na);k=np.clip((S-.8)/.2,0,1)[:,None]**2;r=r*(1-k)+(r+(rb-r[-1])[None])*k
    sk=trimesh.Trimesh(H.Y@R-o@R,H.F,process=False);hd=H.head>.5;sk=trimesh.Trimesh(L(H.Y),H.F[hd[H.F].all(1)],process=False)
    _,ray,tri=(lambda q:q)(sk.ray.intersects_location(np.tile(c,(ns*na,1)),D.reshape(-1,3),multiple_hits=True));loc=_;rs=np.zeros(ns*na);np.maximum.at(rs,ray,np.linalg.norm(loc-c,axis=1));rs=np.minimum(rs,.125).reshape(ns,na)
    low=(~isfr).astype(float);r=np.maximum(r,rs+.006)
    # linen: gathers that run from the drawn-in back, soft dents, a slight wave along the free edges
    rng=np.random.default_rng(5);A=np.arange(na)/na*2*np.pi;g=np.zeros((ns,na))
    for i in range(26):
        a0,w,h=rng.uniform(0,2*np.pi),rng.uniform(.05,.12),rng.uniform(.0012,.0030);da=(A-a0+np.pi)%(2*np.pi)-np.pi;l=rng.uniform(.28,.6);g+=h*np.exp(-(da/w)**2)[None]*(np.clip(S/.10,0,1)*np.clip((l-S)/.25,0,1))[:,None]
    n=rng.normal(size=(ns,na*3));n=gaussian_filter(n,(6,9),mode='wrap')[:,na:2*na];n/=n.std();m=rng.normal(size=(ns,na*3));m=gaussian_filter(m,(3,4),mode='wrap')[:,na:2*na];m/=m.std();r=r+g+n*.0011*np.clip((1-S)/.1,.25,1)[:,None]+m*.00035
    V=c+D*r[...,None];V=V.reshape(-1,3);I=lambda i,j:i*na+j%na;F=[]
    for i in range(ns-1):
        for j in range(na):F.append((I(i,j),I(i+1,j),I(i+1,j+1),I(i,j+1)))
    V=W(V);H.capgrid=(ns,na,isfr);import relief,parts;G=V.reshape(ns,na,3);n=np.cross(np.roll(G,-1,1)-np.roll(G,1,1),np.gradient(G,axis=0));n/=np.linalg.norm(n,axis=-1,keepdims=True)+1e-9;o2=W(c);n*=np.sign(((G-o2)*n).sum(-1).mean());v=np.array([0,E,0])-G;v/=np.linalg.norm(v,axis=-1,keepdims=True);w=np.clip((v*n).sum(-1)/.35,0,1);R_,_=relief.relief([parts.cap],30,2.8);d=relief.sample(R_,G)*.0014*w
    # creases of folded linen where the painter did not see it, and the stitched hem
    L=rng.normal(size=(ns,na*3));L=gaussian_filter(L,(2.2,11),mode='wrap')[:,na:2*na];L/=L.std();d+=(1-w)*(.0009*np.maximum(L,0)**1.5);e=(1-S)[:,None]*.11;d+=.0011*np.exp(-((e-.011)/.0016)**2)-.0008*np.exp(-((e-.0145)/.0018)**2);G=G+n*d[...,None]
    return G.reshape(-1,3),F
