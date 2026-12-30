"""Redraw a painting with loose strokes, from broad to fine, and store them. This is the first redraw: study it before anything else.
 python3 tools/trace.py id [--max n] [--widths 14,8,4.5,2.6]    public/paintings/id.jpg > public/strokes/id.bin, preview in out/trace_id.jpg
Every stroke: middle, direction, bend, length, width, colour. Method: broad strokes first; finer ones only where the picture is still wrong (after Hertzmann, 1998)."""
import sys,cv2,numpy as np,os
a=sys.argv;n=a[1];opt=lambda k,d:a[a.index('--'+k)+1] if '--'+k in a else d
H=1000;im=cv2.imread(opt('from',f'public/paintings/{n}.jpg')) # the same picture as in the gallery, or the places do not match
if '--crop' in a: x0,y0,x1,y1=[int(v) for v in opt('crop','').split(',')];im=im[y0:y1,x0:x1]
im=cv2.resize(im,(round(im.shape[1]*H/im.shape[0]),H),interpolation=cv2.INTER_AREA if im.shape[0]>H else cv2.INTER_CUBIC);W=im.shape[1]
widths=[float(v) for v in opt('widths','16,9,5,3').split(',')];tol=[float(v) for v in opt('tol','7,8,9,11').split(',')];mx=int(opt('max','30000'));maxl=float(opt('len','9'))
lab=lambda i:cv2.cvtColor(i.astype(np.float32)/255,cv2.COLOR_BGR2LAB);rnd=np.random.RandomState(4)
def flow(img,s):
    t=[0,0,0]
    for i in range(3):
        g=cv2.GaussianBlur(img[...,i],(0,0),max(.8,s*.18));gx,gy=cv2.Sobel(g,5,1,0),cv2.Sobel(g,5,0,1);t[0]=t[0]+gx*gx;t[1]=t[1]+gy*gy;t[2]=t[2]+gx*gy
    m=(t[0]+t[1])**.25+1e-3;xx,yy,xy=[cv2.GaussianBlur(v/m,(0,0),s*.75+1.5) for v in t];an=.5*np.arctan2(2*xy,xx-yy)+np.pi/2;return np.cos(an),np.sin(an)
cv=np.full_like(im,0);cv[:]=im.reshape(-1,3).mean(0);ids=np.zeros((H,W),np.int32);S=[];L0=lab(im)
for lv,(w,T) in enumerate(zip(widths,tol)):
    ref=cv2.GaussianBlur(im,(0,0),max(.4,w*.22));LR=lab(ref);fx,fy=flow(L0,w)
    for rep in range(2):
        D=np.linalg.norm(LR-lab(cv),axis=2)
        if lv==0 and rep==0:D[:]=99
        Db=cv2.blur(D,(int(w)|1,int(w)|1));g=max(2,int(round(w*(.95 if lv else .7))));C=[]
        for y in range(0,H,g):
            for x in range(0,W,g):
                c=Db[y:y+g,x:x+g]
                if c.mean()>T: k=np.unravel_index(np.argmax(D[y:y+g,x:x+g]),c.shape);C.append((x+k[1],y+k[0],c.mean()))
        rnd.shuffle(C)
        for x,y,e in C:
            x,y=int(x),int(y);col=LR[y,x];P=[[],[]];u0,v0=fx[y,x],fy[y,x]
            for s in(0,1):
                px,py=float(x),float(y);u,v=(u0,v0) if s==0 else(-u0,-v0)
                for i in range(int(maxl)):
                    qx,qy=px+u*w*.5,py+v*w*.5
                    if not(0<=qx<W-1 and 0<=qy<H-1):break
                    if np.linalg.norm(LR[int(qy),int(qx)]-col)>T*1.35:break
                    a_,b_=fx[int(qy),int(qx)],fy[int(qy),int(qx)]
                    if a_*u+b_*v<0:a_,b_=-a_,-b_
                    if a_*u+b_*v<.6:break
                    u,v=a_*.6+u*.4,b_*.6+v*.4;l=np.hypot(u,v);u/=l;v/=l;px,py=qx,qy;P[s].append((px,py))
            pts=np.array(P[1][::-1]+[(x,y)]+P[0],float);A,B=pts[0],pts[-1];ch=np.hypot(*(B-A))
            if ch<w*.6: d=np.array([u0,v0]);mid=np.array([x,y],float);ln=w*1.5;bend=0.
            else: d=(B-A)/ch;k=np.array([-d[1],d[0]]);sag=((pts-(A+B)/2)@k)[len(pts)//2];mid=(A+B)/2+k*sag*.66;ln=ch+w*.8;bend=float(np.clip(sag/ln*4,-1,1))
            bgr=ref[y,x];S.append((mid[0],mid[1],np.arctan2(d[1],d[0]),bend,ln,w,*bgr[::-1],lv))
            # the same bent shape that the engine draws: d*L*t + k*bend*L*(1/12 - t*t)
            t=np.linspace(-.5,.5,9)[:,None];k=np.array([-d[1],d[0]]);q=mid+d*(ln-w*.7)*t+k*bend*ln*(1/12-t*t);cv2.polylines(cv,[np.round(q*8).astype(np.int32)],False,[int(c) for c in bgr],max(1,int(round(w))),cv2.LINE_AA,3);cv2.polylines(ids,[np.round(q*8).astype(np.int32)],False,len(S),max(1,int(round(w))),cv2.LINE_8,3)
    print(f'width {w}: {len(S)} strokes in total, mean colour difference {np.linalg.norm(L0-lab(cv),axis=2).mean():.1f}')
seen=np.bincount(ids.ravel(),minlength=len(S)+1)[1:];area=np.array([s[4]*s[5] for s in S]);hid=seen<np.maximum(5,area*float(opt('see','.16')));S=[s for s,h in zip(S,hid) if not h];print('still visible:',len(S))
if len(S)>mx: keep=rnd.permutation(len(S))[:mx];S=[S[i] for i in sorted(keep)]
o=np.zeros(len(S),dtype=[('x','<u2'),('y','<u2'),('a','u1'),('b','i1'),('l','u1'),('w','u1'),('c','u1',3),('v','u1')])
s=np.array(S);o['x']=np.clip(s[:,0]/W*65535,0,65535);o['y']=np.clip(s[:,1]/H*65535,0,65535);o['a']=np.round((s[:,2]%np.pi)/np.pi*255);flip=(np.sin(s[:,2])<0)|((np.sin(s[:,2])==0)&(np.cos(s[:,2])<0));o['b']=np.round(np.where(flip,-1,1)*s[:,3]*127);o['l']=np.clip(s[:,4],1,255);o['w']=np.round(s[:,5]*8);o['c']=s[:,6:9];o['v']=s[:,9]
os.makedirs('public/strokes',exist_ok=True);open(f'public/strokes/{n}.bin','wb').write(o.tobytes());print(len(S),'strokes,',o.nbytes//1024,'kB')
cv2.imwrite(f'out/trace_{n}.jpg',np.hstack([im,cv]))
