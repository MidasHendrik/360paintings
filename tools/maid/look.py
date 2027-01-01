"""Quick pictures of the painted meshes from anywhere: look.py out.jpg cols "x,y,z>x,y,z,fov" ... ; "spot" = the painter's place"""
import numpy as np,pickle,cv2,sys,os
from paint import ras,light
from geo import *
WD='/home/claude/milk/w/'
def load(shell=False):
    D=pickle.load(open(WD+'scene.pkl','rb'));U=pickle.load(open(WD+'uv.pkl','rb'));Lt=pickle.load(open(WD+'light.pkl','rb'));V=[];A=[];T=[];I=[];k=0;B={}
    for gi,g in enumerate(('her','things','shell','rest')):
        if not os.path.exists(WD+f'atlas_{g}.png'):continue
        im=cv2.imread(WD+f'atlas_{g}.png').astype(np.float32);B[gi]=im;u=U[g]
        for n in u['names']:
            vm,idx,uv=u['U'][n];v=D[g][n][0][vm]+(np.array([1.9,0,5.4]) if n.startswith('hen') else 0);q=uv*[u['w'],u['h']] if uv.max()<=1.001 else uv;V.append(v);A.append(np.c_[q,np.zeros(len(q))]);T.append(idx+k);I.append(np.full(len(idx),gi));k+=len(v)
    if shell:
        C=dict(plaster=(.80,.77,.70),floor=(.45,.25,.17),boards=(.5,.42,.33),beam=(.40,.32,.23),tile=(.66,.64,.63))
        for n,(v,t,m) in D['shell'].items():l=light(Lt[n],v,t,2);V.append(v);A.append(np.array(C[m])*255*np.maximum(l,.004)**.40*1.05);T.append(t+k);I.append(np.full(len(t),9));k+=len(v)
    return np.vstack(V),np.vstack(A),np.vstack(T),np.concatenate(I),B
def shot(S,pos,to,fov,w=640,h=640,ss=2,spot=False):
    V,A,T,I,B=S;w2,h2=w*ss,h*ss
    if spot:q=px(V);x0,y0,x1,y1=to;P_=np.c_[(q-[x0,y0])*[w2/(x1-x0),h2/(y1-y0)],1/np.maximum(-V[:,2],1e-4)];P_[V[:,2]>-.05,2]=-1
    else:
        pos=np.array(pos,float);f=np.array(to)-pos;f/=np.linalg.norm(f);r=np.cross(f,[0,1,0]);r/=np.linalg.norm(r);u=np.cross(r,f);d=V-pos;z=d@f;s=h2/2/np.tan(np.radians(fov)/2);P_=np.c_[w2/2+d@r/np.maximum(z,1e-3)*s,h2/2-d@u/np.maximum(z,1e-3)*s,np.where(z>.03,1/np.maximum(z,1e-3),-1)]
    Z,o,i=ras(P_,A,T,I,w2,h2,True);R=np.zeros((h2,w2,3),np.float32)+40
    for g,im in B.items():m=i==g;R[m]=cv2.remap(im,o[...,0].astype(np.float32)-.5,o[...,1].astype(np.float32)-.5,cv2.INTER_LINEAR)[m]
    m=i==9;R[m]=o[m][:,::-1];return cv2.resize(R,(w,h),interpolation=cv2.INTER_AREA)
if __name__=='__main__':
    S=load();w,h=map(int,os.environ.get('SZ','560x560').split('x'));L=[]
    for a in sys.argv[3:]:
        if a.startswith('spot'):b=eval(a[5:]) if len(a)>5 else (0,0,W,H);L.append(shot(S,None,b,0,w,h,spot=True))
        else:p,q=a.split('>');q=[float(x) for x in q.split(',')];L.append(shot(S,[float(x) for x in p.split(',')],q[:3],q[3] if len(q)>3 else 40,w,h))
    c=int(sys.argv[2]);r=-(-len(L)//c);L+=[np.zeros_like(L[0])]*(r*c-len(L));cv2.imwrite(sys.argv[1],np.vstack([np.hstack(L[i*c:i*c+c]) for i in range(r)]),[1,88])
