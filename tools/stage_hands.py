"""Hands of fire: takes the painting apart into marks.
python3 tools/stage_hands.py   > src/worlds/stage_hands.js (nine hands, joint by joint, and the loose flames), public/world/hands_marks.bin (every brush mark: place, direction, size, colour, owner), out/hands_marks.jpg to check
Every mark is found by painting the picture again from large to small: where the difference is largest, the next mark is placed. Near-black is left out: that is the void."""
import json,cv2,numpy as np,sys
sys.path.insert(0,'tools');HANDS=json.load(open('tools/hands_fit.json')) # from tools/fit_hands.py
im=cv2.imread('public/world/hands_paint.webp');H,W=im.shape[:2];BLACK=np.array([25,26,28.]);rnd=np.random.RandomState(7)
lab=cv2.cvtColor(im.astype(np.float32)/255,cv2.COLOR_BGR2LAB);dark=np.maximum(im.astype(np.float32)-BLACK,0)
# how much paint lies here: light or colour above the black
paint=np.maximum(dark.max(2),0);soft=cv2.GaussianBlur(paint,(0,0),2.5)
# whose is it: nearest joint, counted from its own edge
yy,xx=np.mgrid[0:H,0:W].astype(np.float32);D=np.full((len(HANDS),H,W),1e3,np.float32)
for n,h in enumerate(HANDS):
    w=h['arm'][-1]
    for q in [h['arm']]+[[w]+f for f in h['f']]+h['pads']:
        for a,b in zip(q,q[1:]):
            dx,dy=b[0]-a[0],b[1]-a[1];t=np.clip(((xx-a[0])*dx+(yy-a[1])*dy)/(dx*dx+dy*dy+1e-6),0,1);D[n]=np.minimum(D[n],np.hypot(xx-a[0]-dx*t,yy-a[1]-dy*t)-(a[2]+(b[2]-a[2])*t))
own=D.argmin(0);near=D.min(0);label=np.where(near<13,own+1,0).astype(np.int32)
# loose flames: what is left, in pieces
m=((soft>26)&(label==0)).astype(np.uint8);m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8));m[label>0]=0;k,cc,st,ce=cv2.connectedComponentsWithStats(m)
L=[]
# large pieces are cut into flames of at most about 130 pixels
for c in range(1,k):
    if st[c,4]<70: continue
    ys,xs=np.nonzero(cc==c);n=max(1,round(st[c,4]/9000));P=np.stack([xs,ys],1).astype(np.float32)
    if n>1: _,lb,_=cv2.kmeans(P,n,None,(3,30,.5),4,cv2.KMEANS_PP_CENTERS);lb=lb[:,0]
    else: lb=np.zeros(len(P),int)
    for j in range(n):
        q=P[lb==j]
        if len(q)<60: continue
        i=len(L)+len(HANDS)+1;label[q[:,1].astype(int),q[:,0].astype(int)]=i;c0=q.mean(0);nh=min(D[:,int(c0[1]),int(c0[0])]);hi=int(D[:,int(c0[1]),int(c0[0])].argmin())
        base=HANDS[hi]['arm'][-1][3]
        # close to a hand: just behind it. further away: anywhere in the void, never between the visitor and the hands
        d=base+rnd.uniform(.7,1.8) if nh<60 else rnd.uniform(7.5,12.5)
        ev=np.linalg.eigh(np.cov((q-c0).T)+np.eye(2));L.append(dict(x=float(c0[0]),y=float(c0[1]),d=float(d),a=float(len(q)),r=float(2*np.sqrt(ev[0][1])),w=float(2*np.sqrt(ev[0][0])),dir=[float(ev[1][0,1]),float(ev[1][1,1])]))
print(len(L),'loose flames')
# direction of the brush
g=cv2.GaussianBlur(cv2.cvtColor(im,cv2.COLOR_BGR2GRAY).astype(np.float32),(0,0),1.2);gx,gy=cv2.Sobel(g,5,1,0),cv2.Sobel(g,5,0,1)
def tensor(s):
    B=lambda a:cv2.GaussianBlur(a,(0,0),s);a,b,c=B(gx*gx),B(gy*gy),B(gx*gy);return .5*np.arctan2(2*c,a-b)+np.pi/2,np.sqrt((a-b)**2+4*c*c)/(a+b+1e-3)
A1,C1=tensor(4);A2,_=tensor(9);ang=np.where(C1>.35,A1,A2)
M=[];can=np.zeros_like(im,np.float32)+BLACK;tgt=im.astype(np.float32)
for wd,cell,thr,mx in((20,9,16,75),(12,6,13,60),(7,4,12,44),(4.4,3,13,30)):
    ref=cv2.GaussianBlur(tgt,(0,0),wd*.22);err=np.abs(ref-can).sum(2);err=np.where(soft>9,err,0);T=[]
    for y in range(0,H-cell,cell):
        for x in range(0,W-cell,cell):
            e=err[y:y+cell,x:x+cell]
            if e.mean()<thr*3*.62: continue
            j=e.argmax();T.append((y+j//cell,x+j%cell))
    rnd.shuffle(T);C=can.copy()
    for y,x in T:
        c=ref[y,x];l0=label[y,x];
        if (c-BLACK).max()<11: continue
        P=[(x,y)]
        for s in(1,-1):
            px,py=float(x),float(y);a=ang[y,x];vx,vy=np.cos(a)*s,np.sin(a)*s;run=0;Q=[]
            while run<mx/2:
                px+=vx*4;py+=vy*4;run+=4;ix,iy=int(px),int(py)
                if not(0<=ix<W and 0<=iy<H) or np.abs(ref[iy,ix]-c).sum()>46+.12*c.sum() or(label[iy,ix]!=l0): break
                a=ang[iy,ix];q=np.array([np.cos(a),np.sin(a)]);q*=np.sign(q@[vx,vy]) or 1;vx,vy=.6*vx+.4*q[0],.6*vy+.4*q[1];Q.append((px,py))
            P=P+Q if s==1 else Q[::-1]+P
        n=len(P);
        if n<3 and wd>5: continue
        a,mi,b=np.array(P[0]),np.array(P[n//2]),np.array(P[-1]);ln=np.hypot(*(b-a))+wd*.8;t=np.arctan2(b[1]-a[1],b[0]-a[0]) if n>1 else ang[y,x]
        bow=0. if n<3 else float(np.cross(np.r_[b-a,0],np.r_[mi-a,0])[2]/max(np.hypot(*(b-a)),1))
        col=np.array([ref[int(q[1]),int(q[0])] for q in P]).mean(0)
        cv2.polylines(C,[np.round(np.array(P)*4).astype(np.int32)],False,col.tolist(),int(round(wd)),cv2.LINE_AA,2);ce=(a+b)/2 if n>1 else np.array([x,y])
        M.append((ce[0],ce[1],t,ln,wd,bow,l0,*col[::-1]))
    can=C;print(wd,len(M),'mean difference',np.abs(can-tgt)[soft>20].mean().round(1))
M=np.array(M);k=(M[:,7:10]-BLACK[::-1]).max(1);M=M[((M[:,6]>0)&(k>13))|(k>48)]
# teal, grey and blue ground stays behind: only what burns goes into the void
c=cv2.cvtColor((M[:,7:10].astype(np.float32)/255)[None],cv2.COLOR_RGB2LAB)[0];M=M[(M[:,6]>0)&(M[:,6]<=len(HANDS))|(c[:,1]>5)|(c[:,2]>14)&(c[:,1]>-6)|(c[:,0]>62)];n=len(M)
q=np.stack([M[:,0]*50,M[:,1]*25,(M[:,2]%(2*np.pi))*10000,M[:,3]*200,M[:,4]*1000,M[:,5]*200+32768,M[:,6],M[:,7]*200,M[:,8]*200,M[:,9]*200],1);np.clip(np.round(q),0,65535).astype('<u2').tofile('public/world/hands_marks.bin')
cv2.imwrite('out/hands_marks.jpg',np.hstack([im,can.clip(0,255).astype(np.uint8),(np.where(label[...,None]>0,cv2.applyColorMap((label*37%256).astype(np.uint8),cv2.COLORMAP_HSV),0)*.5+im*.5).astype(np.uint8)]))
R=lambda o:json.loads(json.dumps(o),parse_float=lambda s:round(float(s),3));open('src/worlds/stage_hands.js','w').write('// made by tools/stage_hands.py: nine hands joint by joint [x, y, radius in the picture, distance in metres], and the loose flames\nexport default '+json.dumps(R(dict(W=W,H=H,n=n,hands=HANDS,loose=L)),separators=(',',':'))+'\n');print(n,'marks')
