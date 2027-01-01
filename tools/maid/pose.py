"""Where every joint is. Points of the painting (pixels) with a soft guess of the distance; real bone lengths decide the rest"""
import numpy as np,mh,json,face
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Rn
from geo import *
MAC=dict(age=.12,muscle=.58,weight=.68,height=.38,cup=.3,firm=.7)
def build(X):
    """a sturdy kitchen maid: broad shoulders, strong arms"""
    mh.add(X,'measure/measure-shoulder-dist-incr',0);mh.add(X,'torso/torso-scale-horiz-incr',.1);mh.add(X,'stomach/stomach-tone-decr',.3)
    mh.add(X,'measure/measure-upperarm-length-incr',.65);mh.add(X,'measure/measure-lowerarm-length-incr',.58)
    for c in 'lr':
        mh.add(X,f'armslegs/{c}-lowerarm-fat-incr',.35);mh.add(X,f'armslegs/{c}-lowerarm-muscle-incr',.35);mh.add(X,f'armslegs/{c}-upperarm-fat-incr',.3);mh.add(X,f'armslegs/{c}-hand-scale-incr',.1);mh.add(X,f'armslegs/{c}-hand-fingers-diameter-incr',.35)
def body():
    V,F,G,T,FT=mh.load_obj();X=V.copy();mh.macro(X,**MAC);build(X);fj=json.load(open('face.json'));face.shape(X,np.array(fj['k']));face.express(X);return X*.1,F,G,T,FT,fj
SP=['spine05','spine04','spine03','spine02','spine01'];NK=['neck01','neck02','neck03']
# joint: x,y in the painting, distance, sure in pixels, sure in metres
TG={'upperarm01.R':(925,782,2.49,9,.05),'lowerarm01.R':(808,1032,2.31,6,.04),'wrist.R':(692,1004,2.08,5,.03),
    'upperarm01.L':(1312,796,2.28,12,.05),'lowerarm01.L':(1252,1158,2.17,7,.04),'wrist.L':(850,1224,2.12,5,.03),'spine02':(1100,1000,2.42,14,.06),'spine04':(1112,1180,2.43,18,.06)}
def unit(v):return v/np.linalg.norm(v)
class Man:
    def __init__(s):
        s.X,s.F,s.G,s.T,s.FT,s.fj=body();s.rig=mh.Rig();s.H,s.Tl=s.rig.heads(s.X);ix=s.rig.ix;s.ax={}
        s.Rh=mh.rot(np.array(s.fj['p'][:3]));s.ph=P(*s.fj['p'][3:6])
        b=np.unique(np.concatenate([f for f,g in zip(s.F,s.G) if g=='body']));s.floor=s.X[b,1].min()
        for c in 'LR':
            a,b_,d=s.H[ix['upperarm01.'+c]],s.H[ix['lowerarm01.'+c]],s.H[ix['wrist.'+c]];s.ax[c]=(unit(b_-a),unit(np.cross(b_-a,d-b_)),unit(d-b_))
    def R(s,z):
        """z: 0-2 root x,z,yaw  3-5 spine bend, side, twist  6-8 neck  9.. per arm: clavicle 2, upper arm 3, elbow, twist, wrist 2"""
        R={'root':mh.rot([0,z[2],0])};
        for n,f in zip(SP,(.1,.2,.25,.25,.2)):R[n]=mh.rot(np.array([z[3],z[5],z[4]])*f)
        for n in NK:R[n]=mh.rot(np.array(z[6:9])/3)
        for c,o in(('L',9),('R',18)):
            u,e,f=s.ax[c];a=z[o:o+9];sg=1 if c=='L' else -1
            R['clavicle.'+c]=mh.rot([0,a[0]*sg,a[1]*sg]);R['upperarm01.'+c]=mh.rot(a[2:5])
            R['lowerarm01.'+c]=mh.rot(e*a[5])@mh.rot(f*a[6]*.35);R['lowerarm02.'+c]=mh.rot(f*a[6]*.65);R['wrist.'+c]=mh.rot(np.cross([0,0,1],f)*0+a[7]*unit(np.cross(f,e))+a[8]*e)
        return R
    def fk(s,z,extra=None):
        R=s.R(z);extra and R.update(extra);G,t=mh.fk(s.rig,s.H,R,np.array([z[0],-s.floor+z[27],z[1]])+0);return G,t
    def joints(s,z):G,t=s.fk(z);return np.einsum('bij,bj->bi',G,s.H)+t,G
    def res(s,z):
        J,G=s.joints(z);ix=s.rig.ix;r=[]
        r+=list((J[ix['head']]-s.ph)/.004);r+=list(Rn.from_matrix(s.Rh.T@G[ix['neck03']]).as_rotvec()/.55)
        for n,(x,y,d,sp,sd) in TG.items():
            j=J[ix[n]];q=px(j);r+=[(q[0]-x)/sp,(q[1]-y)/sp if 'spine' not in n else 0,(-j[2]-d)/sd]
        # front of the jacket: pit of the neck and waist
        for v,(x,y,sp) in s.front.items():
            b=np.argmax(s.rig.W[v]);q=px(G[b]@s.X[v]+s.fk_t[b]) if 0 else px(G[b]@s.X[v]+(J[b]-G[b]@s.H[b]));r.append((q[0]-x)/sp)
        r.append((z[2]+.57)/.08);r+=list(np.array([(z[3]-.25)/.2,z[4]/.2,z[5]/.15]));r+=list((np.array(z[6:9])-[.42,0,0])/.22)
        for o in(9,18):a=z[o:o+9];r+=[min(a[5]-.12,0)/.05,(a[0]+.05)/.1,(a[1]-.05)/.1,*(np.array(a[2:5])/1.2),(a[5]-.9)/.8,(a[6])/1.,a[7]/.35,a[8]/.45]
        r.append(z[27]/.012);return np.array(r)
    def solve(s,z0=None):
        b=np.unique(np.concatenate([f for f,g in zip(s.F,s.G) if g=='body']));m=b[(np.abs(s.X[b,0])<.004)&(s.X[b,2]>0)];hy=s.H[s.rig.ix['neck01'],1]
        pit=m[np.argmin(np.abs(s.X[m,1]-(hy-.02)))];nav=m[np.argmin(np.abs(s.X[m,1]-(s.H[s.rig.ix['spine04'],1]+.03)))];s.front={int(pit):(988,0,12),int(nav):(945,0,14)};print('front',s.X[pit].round(3),s.X[nav].round(3))
        z=np.zeros(28);z[0],z[1],z[2],z[3],z[6]=.35,-2.45,-.57,.25,.4;
        if z0 is not None:z=z0
        best=None;rg=np.random.default_rng(3)
        for i in range(14):
            y=z.copy();y[11:14]=[-.3,-1.2,-.4]+rg.normal(0,.3,3)*(i>0);y[20:23]=[-1.0,.8,.9]+rg.normal(0,.35,3)*(i>0);y[14]=.5;y[23]=.3;q=least_squares(s.res,y,x_scale=.1,max_nfev=150);print(round(q.cost,1),end=' ')
            if best is None or q.cost<best.cost:best=q
        print();return best
if __name__=='__main__':
    m=Man();q=m.solve();z=q.x;J,G=m.joints(z);ix=m.rig.ix;print('cost',q.cost);print('head',(J[ix['head']]-m.ph).round(4))
    for n,(x,y,d,_,_) in TG.items():print(n,(px(J[ix[n]])-[x,y]).round(1),'d',(-J[ix[n]][2]).round(3),d)
    print('floor',z[27].round(3),'bones',[round(float(np.linalg.norm(J[ix[a]]-J[ix[b]])),3) for a,b in(('upperarm01.L','upperarm01.R'),('upperarm01.L','lowerarm01.L'),('lowerarm01.L','wrist.L'))]);print('root',z[:3].round(3),'spine',z[3:6].round(2),'neck',z[6:9].round(2));print('L',z[9:18].round(2));print('R',z[18:27].round(2));np.save('pose.npy',z)
