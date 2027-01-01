"""Her face: pose of the head and shape of the face by least squares on points read from the painting"""
import numpy as np,mh,json
from scipy.optimize import least_squares
from geo import *
LM=json.loads('{"r_eye_out": 24, "r_eye_in": 1105, "l_eye_in": 7797, "l_eye_out": 6808, "nose_tip": 297, "nose_base": 312, "sub": 362, "mouth_r": 431, "mouth_l": 7191, "lip_up": 467, "lip_mid": 540, "lip_low": 591, "chin": 5162, "menton": 780, "glab": 169, "nasion": 134, "brow_r": 1135, "brow_r_in": 181, "brow_l": 7827, "brow_l_in": 6957, "ala_l": 7081, "ala_r": 319, "fore": 5320}')
# point in the painting, and how sure it is (pixels)
PT=dict(r_eye_out=(1041,549,2.5),r_eye_in=(1080,563,2.5),l_eye_in=(1136,588,3.5),l_eye_out=(1177,590,3.5),nose_tip=(1080,612,2),nose_base=(1070,625,3),lip_up=(1069,644,2.5),lip_mid=(1068,650,2.5),mouth_r=(1049,640,2.5),mouth_l=(1111,659,2.5),lip_low=(1068,667,3),chin=(1067,686,5),nasion=(1104,552,5),brow_r_in=(1082,533,6),brow_r=(1040,530,5),brow_l=(1170,552,9))
# outline: point and outward direction
OUT=[(1028,520,-1,-.1,4),(1021,540,-1,-.1,3),(1018,560,-1,0,3),(1018,580,-1,0,3),(1021,605,-1,.1,3),(1025,630,-1,.15,3),(1031,650,-1,.3,3),(1038,668,-.9,.5,3),(1050,688,-.7,.7,3),(1066,696,-.35,.94,3),(1087,700,0,1,3),(1112,695,.25,.97,4),(1150,680,.5,.87,5),(1176,655,.7,.7,6)]
SH=[('head/head-fat',.7),('head/head-age',.3),('head/head-angle',.5,'in','out'),('head/head-scale-depth',.5),('head/head-scale-horiz',.6),('head/head-scale-vert',.6),('head/head-round',.5,'+'),('head/head-oval',.5,'+'),('head/head-square',.3,'+'),('head/head-triangular',.3,'+'),
('forehead/forehead-scale-vert',.5),('forehead/forehead-trans',.4,'backward','forward'),('forehead/forehead-nubian',.5),('forehead/forehead-temple',.4),
('nose/nose-scale-vert',.5),('nose/nose-scale-horiz',.4),('nose/nose-scale-depth',.5),('nose/nose-trans',.4,'down','up'),('nose/nose-point',.5,'down','up'),('nose/nose-curve',.4,'concave','convex'),('nose/nose-volume',.4),('nose/nose-point-width',.4),
('mouth/mouth-scale-horiz',.5),('mouth/mouth-scale-vert',.4),('mouth/mouth-trans',.6,'down','up'),('mouth/mouth-trans',.4,'backward','forward'),('mouth/mouth-lowerlip-height',.5),('mouth/mouth-upperlip-height',.4),('mouth/mouth-lowerlip-volume',.4),('mouth/mouth-upperlip-volume',.4),
('chin/chin-height',.6),('chin/chin-width',.5),('chin/chin-prominent',.4),('chin/chin-prognathism',.3),('chin/chin-bones',.4),
('cheek/{}-cheek-volume',.5),('cheek/{}-cheek-bones',.4),('cheek/{}-cheek-inner',.4),
('eyes/{}-eye-trans',.5,'down','up'),('eyes/{}-eye-trans',.4,'in','out'),('eyes/{}-eye-scale',.4),('eyebrows/eyebrows-trans',.5,'down','up'),('neck/neck-double',.4)]
def shape(V,k):
    for x,s in zip(k,SH):
        n=s[0];lo,hi=(s[2],s[3]) if len(s)>3 else ('decr','incr')
        for q in('l','r') if '{}' in n else ('',):
            m=n.format(q)
            if len(s)==3:mh.add(V,m,max(0,x))
            else:mh.add(V,f'{m}-{hi if x>0 else lo}',abs(x))
def express(V):
    """eyes lowered to the jug, lips a little apart"""
    u='expression/units/caucasian/';mh.add(V,u+'eye-left-closure',.72);mh.add(V,u+'eye-right-closure',.72);mh.add(V,u+'mouth-parling',.07);mh.add(V,u+'mouth-corner-puller',.12);pass
if __name__=='__main__':
    V,F,G,T,FT=mh.load_obj();rig=mh.Rig();base=V.copy();mh.macro(base,age=.12,muscle=.58,weight=.74,height=.38);express(base)
    i0=rig.ix['head'];desc=[i for i in range(len(rig.names)) if i==i0 or rig.names[rig.par[i]] in('head','jaw','special03','special04') or any(k in rig.names[i] for k in('oris','levator','oculi','orbic','tempor','risor','special0','jaw','tongue'))]
    hw=rig.W[:,desc].sum(1);body=np.zeros(len(V),bool);body[np.unique(np.concatenate([f for f,g in zip(F,G) if g=='body']))]=True
    H,_=rig.heads(base*.1);ear=(np.abs(base[:,0])>.68)&(base[:,2]<.95);head=np.where(body&(hw>.75)&~ear&(base[:,2]>.35))[0]
    used=sorted(set(head)|set(LM.values()));B=base.copy();o=H[i0]
    def verts(k):
        V=base.copy();shape(V,k);return V*.1
    nk=len(SH)
    def place(V,p):return (V-o)@mh.rot(p[:3]).T+[*P(p[3],p[4],p[5])]
    def res(z):
        p=z[:6]*[1,1,1,100,100,1];k=z[6:];V=verts(k);q=px(place(V[used],p));full=dict(zip(used,q));r=[]
        for n,(x,y,s) in PT.items():r+=[(full[LM[n]][0]-x)/s,(full[LM[n]][1]-y)/s]
        hq=q[np.isin(used,head)]
        for x,y,a,b,s in OUT:
            l=np.hypot(a,b);a,b=a/l,b/l;t=np.abs((hq[:,0]-x)*-b+(hq[:,1]-y)*a);w=np.where(t<9)[0]
            r.append(((hq[w]-[x,y])@[a,b]).max()/s if len(w) else 5)
        k0=np.array(k);k0[0]=(k[0]-.35)*6;k0[1]*=4;r+=list(k0/[s[1] for s in SH]*1.1);r.append((p[5]-2.33)/.05);return np.array(r)
    st=np.r_[np.full(6,2e-3),np.full(nk,.03)]
    def jac(z):
        r0=res(z);return np.array([(res(z+np.eye(len(z))[i]*st[i])-r0)/st[i] for i in range(len(z))]).T
    best=None
    for yaw in(-.5,):
        z=np.r_[.35,yaw,-.25,11.3,6.0,2.33,np.zeros(nk)];q=least_squares(res,z,jac,method='trf',max_nfev=30);print(yaw,q.cost,q.x[:6])
        if best is None or q.cost<best.cost:best=q
    p=best.x[:6]*[1,1,1,100,100,1];k=best.x[6:];V=verts(k);q=px(place(V,p))
    for n,(x,y,s) in PT.items():print(f'{n:10s} {q[LM[n]][0]-x:6.1f} {q[LM[n]][1]-y:6.1f}')
    print('outline',res(best.x)[2*len(PT):2*len(PT)+len(OUT)].round(1));print({s[0]+('/'+s[2] if len(s)>2 else ''):round(float(x),2) for x,s in zip(k,SH) if abs(x)>.08})
    R=mh.rot(p[:3]);f=R@[0,0,1];print('looks to',f.round(2),'up',(R@[0,1,0]).round(2));json.dump(dict(p=p.tolist(),k=k.tolist()),open('face.json','w'))
