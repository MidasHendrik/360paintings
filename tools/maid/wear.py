"""Her clothes, built over the real body. First the yellow jacket."""
import numpy as np,posed,pose,vol,parts,json,sys,os,pickle
from geo import *
unit=pose.unit
class Her:
    def __init__(s):
        s.m,s.Y,s.G,s.t=posed.posed();rig=s.m.rig;s.ix=rig.ix;W=rig.W;n=rig.names
        def w(*k):return W[:,[i for i,x in enumerate(n) if any(x.startswith(a) for a in k)]].sum(1)
        s.arm={c:w(f'upperarm01.{c}',f'upperarm02.{c}',f'lowerarm01.{c}',f'lowerarm02.{c}',f'wrist.{c}',f'metacarpal1.{c}',f'metacarpal2.{c}',f'metacarpal3.{c}',f'metacarpal4.{c}',*[f'finger{i}-{j}.{c}' for i in range(1,6) for j in(1,2,3)]) for c in 'LR'}
        s.head=w('head','jaw','neck03','neck02','special','oris','levator','oculi','orbic','tempor','risor','tongue','eye');s.skull=w('head','jaw','neck03','special','oris','levator','oculi','orbic','tempor','risor','tongue','eye');s.neck=w('neck01')
        s.leg=w('upperleg','lowerleg','foot','toe')
        s.F=vol.tri([f for f,g in zip(s.m.F,s.m.G) if g=='body']);J=np.einsum('bij,bj->bi',s.G,s.m.H)+s.t;s.J=lambda k:J[s.ix[k]]
    def sub(s,mask):
        F=s.F[mask[s.F].all(1)];return vol.compact(s.Y,F)
def arm_s(H,c,P):
    """place along the arm: 0 shoulder, 1 elbow, 2 wrist; and distance from the line"""
    a,b,d=H.J('upperarm01.'+c),H.J('lowerarm01.'+c),H.J('wrist.'+c);t1=((P-a)@(b-a))/((b-a)@(b-a));t2=((P-b)@(d-b))/((d-b)@(d-b));q1=a+np.clip(t1,-9,1)[...,None]*(b-a);q2=b+np.clip(t2,0,9)[...,None]*(d-b);d1=np.linalg.norm(P-q1,axis=-1);d2=np.linalg.norm(P-q2,axis=-1);return np.where(d1<d2,np.minimum(t1,1),1+np.maximum(t2,0)),np.minimum(d1,d2)
def jacket(H,h=.0042):
    g=vol.Grid([-.02,.86,-2.72],[.68,1.36,-2.02],h);Q=g.pts();arms=np.maximum(H.arm['L'],H.arm['R'])
    T=H.sub((arms<.55)&(H.skull<.5)&(H.Y[:,1]>.80));D=g.sdf(*T);y=g.ax[1][None,:,None];k=np.clip((y-1.10)/.09,0,1);k=k*k*(3-2*k);b=g.close(D,.085,.010,1.6)*(1-k)+g.close(D,.030,.008,1.4)*k
    out=b
    for c in 'LR':
        A=H.sub((H.arm[c]>.30)&(H.Y[:,1]>.7));Da=g.sdf(*A);s,_=arm_s(H,c,Q);s=s.reshape(g.n)
        # roomy sleeve: widest above the edge, drawn in under the green one
        e=np.interp(s,[-.3,0,.18,.40,.55,.72,1.2],[.010,.013,.017,.022,.017,.010,.008]) if c=='L' else np.interp(s,[-.3,0,.2,.45,.62,.8,1.2],[.010,.012,.015,.017,.013,.010,.008])
        import tubes
        q=tubes.ring((1176,906),(1377,988),2.222,.15,.054) if c=='L' else tubes.ring((846,797),(984,850),2.462,.5,.050);nn=np.cross(q[3:6],q[6:9]);nn*=np.sign(nn@(H.J('lowerarm01.'+c)-H.J('upperarm01.'+c)));pd=((Q-q[:3])@nn).reshape(g.n);e=e*(1-np.clip((pd+.018)/.022,0,1)**2*1.15)+(.006 if c=='L' else .004)*np.exp(-((pd+.030)/.016)**2);a=g.close(Da,.04,0,1.4)-e;a=np.maximum(a,pd-.02);H.__dict__['f'+c]=a;out=vol.smin(out,a,.014)
    # cloth does not follow deep narrow creases
    out=np.minimum(out,g.close(out,.03,0,1.2)+.001)
    # thick linen and the turned neck under the cap: the line of her left shoulder runs higher
    A,B=P(1236,716,2.37),P(1338,762,2.30);q=g.pts();t=np.clip(((q-A)@(B-A))/((B-A)@(B-A)),0,1);cp=np.linalg.norm(q-A-t[:,None]*(B-A),axis=1)-.034;out=vol.smin(out,cp.reshape(g.n),.03)
    # neck opening
    y=g.ax[1][None,:,None];out=np.maximum(out,-neck(H,Q).reshape(g.n))
    H.g=g;H.fj=out;H.fb=b;H.fc=np.minimum(out,D);V,F=g.surf(out);V=vol.relax(V,F,8);V=details(H,V,F);return V,F
LACE=[(980,752),(966,774),(954,800),(945,828),(940,860),(938,895),(941,930),(945,970),(946,1010),(946,1050),(945,1075)]
SEAM=[[(1312,734),(1290,733),(1262,737),(1232,746),(1205,760),(1187,780),(1174,802),(1164,826),(1160,850)],[(1187,785),(1200,808),(1211,832),(1217,858),(1221,885),(1221,912)],[(947,672),(938,692),(928,715),(923,738),(924,752)],[(918,730),(897,735),(884,748),(878,770),(873,790),(862,812)]]
def details(H,V,F):
    """front opening with its two edges, seams at the armholes, folds as painted; only on the side the painter saw"""
    import relief,parts;n=vol.normals(V,F);v=np.array([0,E,0])-V;v/=np.linalg.norm(v,axis=1,keepdims=True);w=np.clip(((v*n).sum(1)-.12)/.3,0,1);q=px(V);R,_=relief.relief([parts.jacket],30,3.6);d=relief.sample(R,V)*.0013*w
    def dist(L):
        L=np.array(L,float);a=L[:-1];c=L[1:]-a;t=np.clip(((q[:,None]-a)*c).sum(2)/(c*c).sum(1),0,1);return np.linalg.norm(q[:,None]-a-t[...,None]*c,axis=2).min(1)
    x=dist(LACE);d+=w*(-.0030*np.exp(-(x/4.)**2)+.0012*np.exp(-((x-13)/7)**2))
    for L in SEAM:x=dist(L);d+=w*(-.0022*np.exp(-(x/4.5)**2)+.0010*np.exp(-((x-12)/6)**2))
    return V+n*d[:,None]
def neck(H,P):
    """bowl round the neck, the edge of the jacket follows the painted edge of the collar"""
    c=H.J('neck01')*.35+H.J('neck02')*.65;ax=unit(H.J('head')-H.J('neck01'))*.55+np.array([0,1,0])*.45;ax=unit(ax);q=P-c;h=q@ax;r=np.linalg.norm(q-np.outer(h,ax),axis=1);H.nk=(c,ax);fd=H.G[H.ix['spine01']]@np.array([0,0,1.]);fd=unit(fd-ax*(fd@ax));cb=((q-np.outer(h,ax))@fd)/(r+1e-6);H.nf=fd
    dep=np.interp(cb,[-1,-.5,.1,.6,1],[.004,.012,.05,.085,.088]);return np.maximum(r-np.interp(h,[-.10,-.05,0,.05],[.045,.070,.092,.14]),-h-dep)
if __name__=='__main__':
    import cap
    H=Her();want=sys.argv[1:];D=pickle.load(open('/tmp/wear.pkl','rb')) if want and os.path.exists('/tmp/wear.pkl') else {}
    if not want or 'jacket' in want:D['jacket']=jacket(H)
    if not want or 'cap' in want:D['cap']=cap.cap(H)
    import dress
    if (not want or 'collar' in want):
        if not hasattr(H,'fc'):jacket(H)
        D['collar']=dress.grid(dress.collar(H))
    for k,f in dict(greenL='sleeveL',cuffL='cuffL',greenR='sleeveR',cuffR='cuffR',redskirt='skirt').items():
        if not want or k in want:D[k]=dress.grid(getattr(dress,f)(H))
    if not want or 'shoes' in want:D['shoes']=dress.shoes(H)
    pickle.dump(D,open('/tmp/wear.pkl','wb'));print({k:len(v[0]) for k,v in D.items()})
