"""Fits a real hand to every painted hand. python3 tools/fit_hands.py  > tools/hands_fit.json, out/fit.jpg
The joints marked by hand in the picture (tools/hands_joints.py) are the wish; a hand with true proportions and joints that bend as far as a hand can is the condition.
Unknown: place, size and turn of the hand, spread and bend of every finger. Solved from many starts, left and right hand."""
import sys,json,numpy as np,cv2;from scipy.optimize import least_squares;from scipy.spatial.transform import Rotation as Ro
sys.path.insert(0,'tools');from hands_joints import HANDS
W,H=1100,2160;F=H/2/np.tan(np.radians(25));HZ=1230;E=3.
up=lambda q:np.array([(q[0]-W/2)/F*q[3],E+(HZ-q[1])/F*q[3],-q[3]])
def px(p): d=-p[...,2];return np.stack([p[...,0]/d*F+W/2,HZ-(p[...,1]-E)/d*F],-1)
# own space of a hand: y towards the fingers, x towards the thumb, z out of the back. palm length = 1
KN=np.array([[.36,.96,.02],[.12,1.02,.05],[-.11,.97,.035],[-.32,.86,-.01]]);LEN=np.array([[.50,.31,.25],[.55,.35,.26],[.51,.33,.26],[.40,.25,.23]])
TH0=np.array([.20,.16,-.06]);TL=[.46,.36,.30]
rx=lambda a:Ro.from_rotvec([a,0,0]);rz=lambda a:Ro.from_rotvec([0,0,a])
def hand(v):
    """v: place 3, turn 3, size 1, per finger spread, bend, bend (12), thumb: out, down, bend (3)"""
    R=Ro.from_rotvec(v[3:6]);s=v[6];O=[]
    t=v[19:22];d=(rz(-t[0])*rx(-t[1])).apply([0,1,0]);ax=np.cross(d,[.55,.15,.8]);ax/=np.linalg.norm(ax);P=[TH0,TH0+d*TL[0]]
    # the thumb bends across the palm
    d=Ro.from_rotvec(-ax*0+np.array([0,0,1])*t[2]*.55+np.array([-1,0,0])*t[2]*.35).apply(d);P.append(P[-1]+d*TL[1]);d=Ro.from_rotvec(np.array([0,0,1])*t[2]*.5+np.array([-1,0,0])*t[2]*.25).apply(d);P.append(P[-1]+d*TL[2]);O.append(P)
    for i in range(4):
        sp,a,b=v[7+3*i:10+3*i];q=rz(sp+[-.10,-.02,.06,.15][i]);P=[KN[i]];an=0
        for j,l in enumerate(LEN[i]): an+=[a,b,b*.62][j];P.append(P[-1]+(q*rx(-an)).apply([0,l,0]))
        O.append(P)
    O=np.array(O)*s;return v[:3]+R.apply(O.reshape(-1,3)).reshape(5,4,3),R
LO=np.r_[[-9]*3,[-7]*3,.30,np.tile([-.24,-.45,0.],4),[.25,-.3,-.1]];HI=np.r_[[19]*3,[7]*3,.95,np.tile([.24,1.45,1.75],4),[1.25,1.0,1.1]];LO[:3]=-20
OUT=[];im=cv2.imread('public/paintings/hands.jpg');C=[(80,255,80),(255,200,0),(0,220,255),(255,80,255),(80,160,255),(255,255,80),(160,255,200),(200,140,255),(255,255,255)]
SIZE=dict(red=.40,dark=.72,swan=.50,left=.52,middle=.50,giving=.46,low=.46,burning=.55,falling=.52);only=sys.argv[1:]
for h,c in zip(HANDS,C):
    T=np.array([[up(q) for q in f] for f in h['f']]);TP=np.array([[q[:2] for q in f] for f in h['f']],float);w=up(h['arm'][-1]);k=T[1:,0].mean(0);best=None
    for mir in(1,-1):
        def model(v):
            q=v.copy();P,R=hand(q)
            return P,R
        M=np.diag([mir,1,1.])
        def full(v):
            # left hands are right hands in a mirror
            R=Ro.from_rotvec(v[3:6]);z=v.copy();z[:3]=0;z[3:6]=0;P,_=hand(z);return v[:3]+R.apply((P.reshape(-1,3)@M)).reshape(5,4,3),R
        def cost(v):
            P,R=full(v);e=(px(P)-TP)/26.;wg=np.array([.5,.6,.8,1.5])[None,:,None];r=[(e*wg*np.array([.8,1.1,1.1,1.,.7])[:,None,None]).ravel(),(px(v[None,:3])[0]-h['arm'][-1][:2])/16.,(P[...,2]-T[...,2]).ravel()*.55,[(v[6]-SIZE[h['id']])*9],v[7:19:3]*1.6,(v[9:19:3]-.55)*.55,np.diff(v[8:19:3])*.8,np.diff(v[9:19:3])*.55,(R.apply([0,0,1])-np.array(h['back'])/np.linalg.norm(h['back']))*.6,[(v[19]-.7)*.6,(v[20]-.3)*.6,(v[21]-.35)*.6]]
            g=np.linalg.norm(P[1:4,1:]-P[2:5,1:],axis=-1);g2=np.linalg.norm((P[1:4,1:]+P[1:4,:-1])/2-(P[2:5,1:]+P[2:5,:-1])/2,axis=-1);r.append(np.maximum(0,.235*v[6]-g)*34);r.append(np.maximum(0,.225*v[6]-g2)*34)
            return np.concatenate([np.ravel(x) for x in r])
        y=(k-w)/np.linalg.norm(k-w)
        for bk in range(8):
            a=np.array(h['back'],float);z=a-y*(a@y);z/=np.linalg.norm(z);z=Ro.from_rotvec(y*bk*np.pi/4).apply(z);x=np.cross(y,z);R0=Ro.from_matrix(np.stack([x,y,z],1))
            v0=np.r_[w,R0.as_rotvec(),SIZE[h['id']],np.tile([0,.3,.5],4),[.7,.3,.3]]
            s=least_squares(cost,np.clip(v0,LO+1e-3,HI-1e-3),bounds=(LO,HI),loss='soft_l1',f_scale=1.2,max_nfev=70)
            if best is None or s.cost<best[0]: best=(s.cost,s.x,mir,full)
    v=best[1];P,R=best[3](v);s=v[6];q=px(P);print(h['id'].ljust(8),'cost %.1f'%best[0],'size %.2f'%s,'left' if best[2]<0 else 'right','mean distance at the tips %.0f px'%np.hypot(*(q[:,3]-TP[:,3]).T).mean())
    rad=np.array([[.135,.118,.105,.082]]+[[.118,.104,.094,.072],[.120,.106,.096,.074],[.114,.101,.091,.070],[.100,.088,.080,.062]])*s
    J=lambda p,r:[round(float(a),2) for a in(*px(p),r*F/-p[2])]+[round(float(-p[2]),3)]
    wr=v[:3];arm=[list(a) for a in h['arm']];rw=.215*s
    # the arm flows into the new wrist
    shift=px(wr)-np.array(arm[-1][:2]);n=len(arm)
    for i in range(n): t=(i/(n-1))**1.5;arm[i][0]+=shift[0]*t;arm[i][1]+=shift[1]*t;arm[i][3]+=(-wr[2]-h['arm'][-1][3])*t;arm[i][2]=max(arm[i][2]*.9,rw*F/arm[i][3]*(.95+.25*(1-i/(n-1)))) if i else arm[i][2]
    arm[-1]=J(wr,rw);loc=lambda a:wr+R.apply(np.array(a)@np.diag([best[2],1,1.]))*s
    pads=[[J(loc([.21,.22,-.09]),.185*s),J(loc([.27,.52,-.10]),.135*s)],[J(loc([-.20,.20,-.07]),.17*s),J(loc([-.24,.66,-.05]),.125*s)],[J(loc([.0,.15,.0]),.19*s),J(loc([.05,.80,.02]),.13*s)]]
    OUT.append(dict(id=h['id'],mood=h['mood'],arm=[[round(float(x),3) for x in a] for a in arm],back=[round(float(x),3) for x in R.apply([0,0,1])],f=[[J(P[i,j],rad[i,j]) for j in range(4)] for i in range(5)],pads=pads))
    for i in range(5):
        pts=[px(wr)]+list(q[i])
        for a,b in zip(pts,pts[1:]): cv2.line(im,tuple(int(x) for x in a),tuple(int(x) for x in b),c,2,cv2.LINE_AA)
        for j in range(4): cv2.circle(im,tuple(int(x) for x in q[i,j]),int(rad[i,j]*F/-P[i,j,2]),c,1,cv2.LINE_AA)
json.dump(OUT,open('tools/hands_fit.json','w'),indent=0);cv2.imwrite('out/fit.jpg',im[340:1860,200:960])
