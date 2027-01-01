"""Both hands on the jug: real bones, every finger bent at its own joints, points from the painting, and skin that touches the clay"""
import numpy as np,mh,pose,jug,json
from scipy.optimize import least_squares
from geo import *
unit=pose.unit
# index, middle .. : mcp, pip, dip, tip = head of x-1, x-2, x-3, tail of x-3 ; thumb cmc, mcp, ip, tip
PTS={'R':{'wrist':(694,1004,5),'elbow':(808,1032,4),'shoulder':(920,786,6),'2-1':(624,1003,4),'2-2':(581,1035,3),'2-3':(572,1072,3),'2-4':(583,1101,4),'3-1':(632,1006,7),'3-2':(590,1038,7),'1-2':(674,1012,7),'1-3':(662,1038,5),'1-4':(650,1064,4)},
     'L':{'wrist':(850,1226,4),'elbow':(1250,1160,5),'shoulder':(1300,796,7),'1-1':(824,1222,5),'1-2':(786,1211,4),'1-3':(750,1219,4),'1-4':(714,1246,4),'2-1':(788,1236,8),'2-2':(748,1256,6),'2-4':(700,1274,8),'3-1':(800,1262,9),'3-2':(752,1283,6),'3-3':(716,1291,6),'3-4':(684,1297,4),'4-2':(765,1293,10)}}
# distance behind the mouth of the jug
DEP={'R':{},'L':{'1-4':-.010,'2-2':-.008,'3-4':.028,'1-2':.025}}
class Hand:
    def __init__(s,man,z,c):
        s.m,s.z,s.c,s.o=man,z.copy(),c,9 if c=='L' else 18;rig=man.rig;ix=rig.ix;s.ix=ix;H,T=man.H,man.Tl;s.b={};s.e={}
        for f in range(1,6):
            n=[f'finger{f}-{k}.{c}' for k in(1,2,3)];i=[ix[x] for x in n];s.b[f]=n;d=[unit(T[j]-H[j]) for j in i];d=[unit(H[i[1]]-H[i[0]]),unit(H[i[2]]-H[i[1]]),d[2]];e=np.cross(d[0],d[1])+np.cross(d[1],d[2]);s.e[f]=(unit(e),d)
        # common bending axis for the long fingers, corrected per finger
        m=unit(sum(s.e[f][0] for f in(2,3,4,5)))
        for f in(2,3,4,5):d=s.e[f][1][0];s.e[f]=(unit(.5*s.e[f][0]+.5*unit(m-d*(m@d))),s.e[f][1])
        s.nr=unit(np.cross(s.e[3][0],s.e[3][1][0]))
        s.H4=np.vstack([H,[T[ix[s.b[f][2]]] for f in range(1,6)]]);s.par=[ix[s.b[f][2]] for f in range(1,6)]
    def R(s,y):
        """y: 0-8 arm, then thumb 5, fingers 4 each: bend, spread, bend, bend"""
        z=s.z.copy();z[s.o:s.o+9]=y[:9];R=s.m.R(z);e=s.e[1][0];R[s.b[1][0]]=mh.rot(y[9:12]);R[s.b[1][1]]=mh.rot(e*y[12]);R[s.b[1][2]]=mh.rot(e*y[13])
        for f in(2,3,4,5):
            k=14+4*(f-2);e=s.e[f][0];R[s.b[f][0]]=mh.rot(e*y[k])@mh.rot(s.nr*y[k+1]);R[s.b[f][1]]=mh.rot(e*y[k+2]);R[s.b[f][2]]=mh.rot(e*y[k+3])
        for f,w in((2,0.),(3,0.),(4,.12),(5,.25)):R[f'metacarpal{f-1}.{s.c}']=mh.rot(s.e[f][0]*w)
        return z,R
    def J(s,y):
        z,R=s.R(y);G,t=mh.fk(s.m.rig,s.m.H,R,np.array([z[0],-s.m.floor+z[27],z[1]]));J=np.einsum('bij,bj->bi',G,s.m.H)+t;tip=np.array([G[p]@s.H4[len(J)+i]+t[p] for i,p in enumerate(s.par)]);ix=s.ix
        return J[ix['wrist.'+s.c]],np.array([[J[ix[s.b[f][0]]],J[ix[s.b[f][1]]],J[ix[s.b[f][2]]],tip[f-1]] for f in range(1,6)]),J,G
    def res(s,y):
        w,f,J,G=s.J(y);r=[];
        for n,(x,v,sg) in PTS[s.c].items():
            p=w if n=='wrist' else J[s.ix['lowerarm01.'+s.c]] if n=='elbow' else J[s.ix['upperarm01.'+s.c]] if n=='shoulder' else f[int(n[0])-1,int(n[2])-1];q=px(p);r+=[(q[0]-x)/sg,(q[1]-v)/sg]
        rad=np.array([[.014,.0105,.0095,.0075]]+[[.011,.0085,.0078,.0062]]*3+[[.010,.0075,.0068,.0055]])+(.0016 if s.c=='L' else .0004)
        q=f.reshape(-1,3);mid=(f[:,:-1]+f[:,1:]).reshape(-1,3)/2;bd,hd=jug.sdf(np.vstack([q,mid]));R=np.r_[rad.ravel(),((rad[:,:-1]+rad[:,1:])/2).ravel()];bt,ht=(bd-R)/.0015,(hd-R)/.0015
        r+=list(np.minimum(bt,0)*.7)+list(np.minimum(ht,0)*.7)
        I=lambda a,b:a*4+b;Mi=lambda a,b:20+a*3+b
        if s.c=='R':
            # four fingers round the handle, the thumb against it
            for a in(1,2,3,4):
                for k in(Mi(a,1),I(a,2),Mi(a,2)):r.append(ht[k]*.6)
            r.append(ht[Mi(0,2)]*.7);r.append(ht[Mi(1,0)]*.25);r.append(ht[Mi(2,0)]*.25)
        else:
            for a in(1,2,3,4):
                for k in(I(a,1),Mi(a,1),I(a,2),Mi(a,2),I(a,3)):r.append(bt[k]*.5)
            r+=[bt[Mi(0,1)]*.4,bt[Mi(0,2)]*.7,bt[I(0,3)]*.7]
            for a in(1,2,3):r.append(bt[Mi(a,0)]*.25)
        for n,d in DEP[s.c].items():p=f[int(n[0])-1,int(n[2])-1];r.append((-p[2]-jug.DJ-d)/.006)
        a=y[:9];a0=s.z[s.o:s.o+9];r+=list((a-a0)/np.array([.05,.05,.3,.3,.3,.3,1.2,.9,.9]));r+=[a[7]/.45,a[8]/.7,a[6]/1.1]
        r+=list((y[9:12]-([.4,.9,-.5] if s.c=='L' else [0,0,0]))/(.35 if s.c=='L' else .5));r+=[(y[12]-.25)/.35,(y[13]-.35)/.4]
        g=[.9,.9,.5] if s.c=='R' else [.45,.5,.3]
        for i in range(4):
            k=14+4*i;v=y[k:k+4];r+=[(v[0]-g[0])/.45,v[1]/.16,(v[2]-g[1])/.45,(v[3]-g[2])/.35,(v[3]-.55*v[2])/.3];r+=[min(v[2],0)/.05,min(v[3]+.05,0)/.05,max(v[0]-1.55,0)/.05,max(v[2]-1.8,0)/.05,max(v[3]-1.25,0)/.05]
            if i:p=y[k-4:k];r+=[(v[0]-p[0]-.05)/.3,(v[2]-p[2])/.3,(v[1]-p[1])/.12]
        return np.array(r)
    def solve(s):
        best=None
        for tw in((-1.4,-.8,0.,.8,1.4) if s.c=='R' else (0,)):
            for fl in((.3,.8) if s.c=='R' else (.3,.8)):
                k2=fl>.5
                y=np.zeros(30);y[:9]=s.z[s.o:s.o+9];y[6]=tw;y[14::4]=fl;y[16::4]=.7;y[17::4]=.4
                if s.c=='L' and k2:y=np.array([-.03,.34,-.34,-1.28,-.46,.44,-.76,-1.06,-.03,.58,1.3,-.66,-.22,.23,.75,-.51,0,.02,1.04,-.4,0,.14,1.05,-.19,0,-.07,1.49,-.05,.59,.51]);y[:2]=s.z[9:11]
                elif s.c=='L':y=np.array([.22,.34,-.14,-.9,-.75,.64,-.31,-.98,-.39,.43,.9,-.5,0,.2,.62,-.3,.1,.05,.94,-.3,.1,.1,1.04,-.2,.1,.05,1.3,-.14,.58,.44])
                q=least_squares(s.res,y,x_scale=.2,max_nfev=120)
                if best is None or q.cost<best.cost:best=q
                print(s.c,tw,fl,round(q.cost,1))
        return best.x,best.cost
if __name__=='__main__':
    m=pose.Man();z=np.load('pose.npy');out={}
    for c in 'RL':
        h=Hand(m,z,c);y,k=h.solve();out[c]=y;w,f,J,G=h.J(y)
        for n,(x,v,sg) in PTS[c].items():p=w if n=='wrist' else J[h.ix['lowerarm01.'+c]] if n=='elbow' else J[h.ix['upperarm01.'+c]] if n=='shoulder' else f[int(n[0])-1,int(n[2])-1];print(n,(px(p)-[x,v]).round(1),'d',round(-p[2],3))
        bd,hd=jug.sdf(f.reshape(-1,3));print('to belly',(bd*1000).round(0).reshape(5,4).tolist(),'to handle',(hd*1000).round(0).reshape(5,4).tolist());print('arm',y[:9].round(2),'thumb',y[9:14].round(2),'fingers',y[14:].reshape(4,4).round(2).tolist())
    np.savez('hands.npz',**out)
