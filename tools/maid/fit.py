"""Moves the skin of body and clothes, by a few centimetres at most, so that the outline seen from the spot is the painted outline"""
import numpy as np,cv2,pickle,ids,parts,mh
from scipy.ndimage import gaussian_filter,distance_transform_edt as edt
from geo import *
def field(I,seen):
    A=parts.rough();p=A>0;m=I>0;
    # where the painting really shows wall next to her
    ok=np.ones_like(p);ok[1290:,:1100]=0;cv2.ellipse(z:=ok.astype(np.uint8),(660,1180),(150,150),0,0,360,0,-1);ok=z>0;ok[960:1300,540:830]&=False
    ok[985:1085,540:640]=True;ok[930:985,640:760]=True
    sd=(edt(~p)-edt(p)).astype(np.float32);sd=gaussian_filter(sd,1.5);gy,gx=np.gradient(sd);b=m&(cv2.erode(m.astype(np.uint8),np.ones((3,3)))==0)&ok&(np.abs(sd)<45);ys,xs=np.where(b);v=np.zeros(sd.shape+(2,),np.float32);w=b.astype(np.float32);v[ys,xs,0]=-sd[ys,xs]*gx[ys,xs];v[ys,xs,1]=-sd[ys,xs]*gy[ys,xs];print('outline points',len(ys),'mean off',np.abs(sd[b]).mean().round(1),'max',np.abs(sd[b]).max().round(1))
    k=.5;S=lambda a,s:cv2.GaussianBlur(a,(0,0),s);s=22.;W_=S(w,s);V=np.stack([S(v[...,i],s) for i in(0,1)],-1)/(W_[...,None]+1e-6);d=edt(~b).astype(np.float32);V*=np.exp(-(d/75.)**2)[...,None];return V
def move(P_,V,amt=1.):
    q=px(P_);i=np.clip(q.astype(int),0,[W-1,H-1]);v=V[i[:,1],i[:,0]]*amt;d=-P_[:,2];P_=P_.copy();P_[:,0]+=v[:,0]/F*d;P_[:,1]-=v[:,1]/F*d;return P_
if __name__=='__main__':
    _,Fa,Ga,_,_=mh.load_obj();Fb=[f for f,g in zip(Fa,Ga) if g in('body','helper-l-eye','helper-r-eye')];D=pickle.load(open('/tmp/wear.pkl','rb'));Y=np.load('/tmp/Y.npy')
    rg=mh.Rig();hand=rg.W[:,[i for i,x in enumerate(rg.names) if any(x.startswith(a) for a in('wrist','meta','finger','lowerarm'))]].sum(1)>.5
    for r in range(3):
        I,N=ids.render(Y,D,Fb,jugtoo=False);V=field(I,None);D={k:(move(np.asarray(v),V),f) for k,(v,f) in D.items()};Y=np.where(hand[:,None],move(Y,V),Y)
    I,N=ids.render(Y,D,Fb);field(I,None);pickle.dump(dict(D=D,Y=Y,Fb=Fb),open('/home/claude/milk/w/fit.pkl','wb'))
    A=parts.rough();w=A>0;m=I>0;o=cv2.imread(parts.PIC)[300:,540:1480].copy();c=(m&~w)[300:,540:1480];o[c]=(0,0,255);c=(w&~m)[300:,540:1480];o[c]=(0,255,0);cv2.imwrite('/tmp/iddiff.jpg',cv2.resize(o[:1000],None,fx=.6,fy=.6,interpolation=cv2.INTER_AREA));np.save('/home/claude/milk/w/id.npy',I);print(N)
