"""La Grande Jatte: takes the painting apart into figures with a place on the grass, a thickness and their own paint. python3 tools/stage_jatte.py
 Outlines in tools/masks/jatte.json (picture 1900 wide), from far to near. Writes public/world/jatte_*.webp and src/worlds/stage_jatte.js
 Units: the painting is 1000 wide, focal length 1000, horizon at 126, eye 1.70 m above the grass; the grass lies 1.2 m above the river (height 0)."""
import cv2,numpy as np,json,base64
F,HZ,E,G0=1000.,126.,1.70,1.2;EY=E+G0;im=cv2.imread('ref/jatte.png');H0,W0=im.shape[:2];S=W0/1000;H=H0/S
# the edge of the water, in the picture; all at height 0
SHORE=[(-400,900),(-160,520),(0,405),(60,385),(120,360),(127,325),(141,290),(166,262),(200,248),(255,222),(330,200),(430,183),(520,170),(600,154),(652,149)]
SH=np.array([((x-500)/F*EY*F/(y-HZ),EY*F/(y-HZ)) for x,y in SHORE]);SH=np.r_[[[-9.,-40.],[-7.,-8.],[-5.6,1.]],SH[1:],[[60.,190.],[150.,240.],[400.,270.]]]
def sd(x,z): # distance to the shore, on land > 0. The land lies on the right
    P=np.stack([x,z],-1);d=np.full(P.shape[:-1],1e9);
    for a,b in zip(SH,SH[1:]):
        e=b-a;t=np.clip(((P-a)@e)/(e@e),0,1);d=np.minimum(d,np.linalg.norm(P-a-t[...,None]*e,axis=-1))
    # shore as x of z
    return np.where(x>np.interp(z,SH[:,1],SH[:,0]),d,-d)
def ground(x,z): q=sd(x,z);k=2.0+1.6*np.clip((z-12)/14,0,1);return np.where(q>0,.12+(G0-.12)*(1-np.exp(-np.maximum(q,0)/k)),-.6)
def foot(x,y): # where does the line through a foot meet the grass
    z=np.linspace(2.5,130,9000);X=(x-500)/F*z;Y=EY+(HZ-y)/F*z;g=ground(X,z);i=np.where(Y<=g)[0];return float(z[i[0]]) if len(i) else None
if __name__=='__main__':
    J=json.load(open('tools/masks/jatte.json'));k9=1/1.9
    bl=cv2.bilateralFilter(cv2.GaussianBlur(im,(0,0),2.2),9,40,9);sm=cv2.resize(bl,(1500,round(1500*H/1000)),interpolation=cv2.INTER_AREA);s=1.5;hh,ww=sm.shape[:2]
    M=np.zeros((hh,ww),np.uint8);PM={};A={}
    for i,(n,o) in enumerate(J.items(),1):
        m=np.zeros((hh,ww),np.uint8)
        for q in o['p']: cv2.fillPoly(m,[np.round(np.array(q)*k9*s).astype(np.int32)],1)
        PM[n]=m
    names=list(J)
    for i,n in enumerate(names,1):
        m=PM[n].copy();o=J[n];ys,xs=np.where(m);w=min(np.ptp(xs),np.ptp(ys));r=int(np.clip(w*.05,1.5,5));K=cv2.getStructuringElement(2,(2*r+1,2*r+1));x0,x1,y0,y1=max(xs.min()-25,0),min(xs.max()+25,ww),max(ys.min()-25,0),min(ys.max()+25,hh)
        c=m[y0:y1,x0:x1];pad=cv2.copyMakeBorder(c,r,r,r,r,cv2.BORDER_REPLICATE);su=cv2.erode(pad,K)[r:-r,r:-r];bi=cv2.dilate(pad,K)[r:-r,r:-r];g=np.where(su>0,1,np.where(bi==0,0,np.where(c>0,3,2))).astype(np.uint8)
        for b in names[i:]: g[(PM[b][y0:y1,x0:x1]>0)&(su==0)]=0
        q=c
        if w>14 and not o.get('hard'):
            try: cv2.grabCut(sm[y0:y1,x0:x1],g,None,np.zeros((1,65)),np.zeros((1,65)),3,cv2.GC_INIT_WITH_MASK);q=((g==1)|(g==3)).astype(np.uint8);q=cv2.medianBlur(q,5)
            except cv2.error: q=c
        m=np.zeros_like(m);m[y0:y1,x0:x1]=q
        if n not in('fisher','sail1','sail2','sail3','rowers','ship','steamer','nurse'): # grass that shows between arms and body
            b_,g_,r_=[sm[...,c].astype(int) for c in range(3)];gr=((r_>140)&(g_>130)&(b_<125)&(np.abs(r_-g_)<42)).astype(np.uint8);gr=cv2.morphologyEx(gr,cv2.MORPH_OPEN,np.ones((3,3)));m[gr>0]=0;_,lb,st_,_=cv2.connectedComponentsWithStats(m);
            for q_ in range(1,len(st_)):
                if st_[q_,4]<.03*m.sum(): m[lb==q_]=0
        for a in o.get('l',[]): cv2.line(m,tuple(int(v*k9*s) for v in a[:2]),tuple(int(v*k9*s) for v in a[2:4]),1,a[4] if len(a)>4 else 2)
        A[n]=m;M[m>0]=i
    v=cv2.resize(im,(ww,hh),interpolation=cv2.INTER_AREA);rnd=np.random.RandomState(3);C=rnd.randint(40,255,(len(names)+1,3));e=cv2.morphologyEx(M,cv2.MORPH_GRADIENT,np.ones((3,3)))>0;t=v.copy();t[M>0]=(v[M>0]*.55+C[M[M>0]]*.45);t[e]=(0,0,255);cv2.imwrite('out/mask_jatte.jpg',t,[1,92])
    # ---- every figure
    tiles=[];figs={}
    for i,n in enumerate(names,1):
        o=J[n];m=A[n];vis=(M==i).astype(np.uint8);ys,xs=np.where(m);p=3;ext=o.get('ext',0);x0,x1,y0,y1=xs.min()/s-p-ext,min(xs.max()/s+p,1000+p),ys.min()/s-p,ys.max()/s+p
        fx,fy=o['foot'][0]*k9,o['foot'][1]*k9;d=o.get('d') or foot(fx,fy);assert d,(n,'no ground')
        k=min(S,max(1.,380/max(x1-x0,y1-y0)*1.0)) if max(x1-x0,y1-y0)<120 else (2.6 if d<9 else 2.);w,h=int((x1-x0)*k),int((y1-y0)*k);T=np.array([[k/S,0,-x0*k],[0,k/S,-y0*k]],np.float32);Tm=np.array([[k/s,0,-x0*k],[0,k/s,-y0*k]],np.float32)
        col=cv2.warpAffine(im,T,(w,h),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE).astype(np.float32);al=cv2.warpAffine(m.astype(np.float32),Tm,(w,h),flags=1);kn=cv2.warpAffine(cv2.erode(vis,np.ones((3,3))).astype(np.float32),Tm,(w,h),flags=1)>.6
        al=np.clip((cv2.GaussianBlur(al,(0,0),max(.8,k*.7))-.5)*2+.5,0,1)
        if ext: # what the frame cut off: legs that taper into a foot
            X_,Y_=np.meshgrid(np.arange(w)/k+x0,np.arange(h)/k+y0);t_=np.clip(-X_/ext,0,1);q=((X_<=1)&(np.abs(Y_-588)<17-7*t_+9*np.exp(-((X_+ext*.82)/7)**2))&(X_>-ext+3));al=np.where(X_<=1,q.astype(np.float32),al);kn&=X_>3
        u=(~kn).astype(np.uint8)
        if kn.any():
            dt,lb=cv2.distanceTransformWithLabels(u,2,5,labelType=cv2.DIST_LABEL_PIXEL);iy,ix=np.where(u==0);L=np.zeros((lb.max()+1,2),int);L[lb[iy,ix]]=np.c_[iy,ix];nn=L[lb]
            # a little further inside than the edge, with scattered steps: the filled part keeps its dots
            j=(rnd.randn(h,w,2)*np.minimum(dt,14)[...,None]*.5).astype(int);yy,xx=np.clip(nn[...,0]+j[...,0],0,h-1),np.clip(nn[...,1]+j[...,1],0,w-1);nc=np.where(kn[yy,xx][...,None],col[yy,xx],col[nn[...,0],nn[...,1]]);
            for r_ in range(h): # hidden behind somebody: go on in the same row, with the paint of the last piece that is still visible
                a_=np.where(kn[r_])[0];b_=np.where((~kn[r_])&(al[r_]>.3)&(dt[r_]>5))[0]
                if len(a_)>12 and len(b_):
                    e_=a_[np.clip(np.searchsorted(a_,b_),0,len(a_)-1)];f_=a_[np.clip(np.searchsorted(a_,b_)-1,0,len(a_)-1)];near=np.where(np.abs(e_-b_)<np.abs(f_-b_),e_,f_);sg=np.where(near>b_,1,-1);c_=np.clip(near+sg*rnd.randint(1,34,len(b_)),0,w-1);ok=kn[r_][c_];nc[r_][b_[ok]]=col[r_][c_[ok]]
            col=np.where(kn[...,None],col,nc)
        # thickness in metres
        ma=np.pad((al>.5).astype(np.uint8),2)
        if y1>H-4: ma[-3:]=ma[-4]
        dm=cv2.distanceTransform(ma,2,5)[2:-2,2:-2]/k*d/F;R=o.get('r',.18);kr=max(3,int(.16/d*F*k))|1;loc=np.minimum(cv2.GaussianBlur(cv2.dilate(dm,cv2.getStructuringElement(2,(min(kr,99),)*2)),(0,0),max(1,kr*.3)),R)+1e-4;q=np.clip(dm/loc,0,1);t=loc*np.sqrt(1-(1-q)**2)
        if 'dome' in o: cx,cy,ea,eb=[v*k9 for v in o['dome']];X_,Y_=np.meshgrid(np.arange(w)/k+x0,np.arange(h)/k+y0);r2=((X_-cx)/ea)**2+np.where(Y_<cy,((cy-Y_)/eb)**2,((Y_-cy)/(eb*.5))**2);t=np.maximum(t*.15,ea/F*d*.93*np.sqrt(np.clip(1-r2,0,1)))*(al>.3)
        t=cv2.GaussianBlur(t.astype(np.float32),(0,0),max(1.,1.2*k));st=max(1.,max(x1-x0,y1-y0)/130);gw,gh=int((x1-x0)/st)+1,int((y1-y0)/st)+1;GX,GY=np.meshgrid(np.clip(np.arange(gw)*st*k,0,w-1).astype(np.float32),np.clip(np.arange(gh)*st*k,0,h-1).astype(np.float32));tg=cv2.remap(t,GX,GY,1);ag=cv2.remap(cv2.GaussianBlur(al,(0,0),max(.6,st*k*.3)),GX,GY,1);tm=float(max(tg.max(),.01))
        tiles.append((n,np.dstack([np.clip(col,0,255),al*255]).astype(np.uint8)))
        b=lambda a:base64.b64encode(a.tobytes()).decode();figs[n]=dict(d=round(d,3),x=round(float(x0),2),y=round(float(y0),2),w=round(float(x1-x0),2),h=round(float(y1-y0),2),st=round(st,4),gw=gw,gh=gh,fx=round(fx,1),fy=round(fy,1),tm=round(tm,3),t=b(np.round(tg/tm*255).astype(np.uint8)),m=b(np.packbits((ag>.45).ravel(),bitorder='little')))
        print('%-10s distance %5.1f  height %.2f m  foot at %.2f'%(n,d,(fy-ys.min()/s)/F*d,EY-(fy-HZ)/F*d))
    tiles.sort(key=lambda t:-t[1].shape[0]);AW=2048;x=y=rh=0;pos={}
    for n,t in tiles:
        h,w=t.shape[:2]
        if x+w+2>AW: x=0;y+=rh+2;rh=0
        pos[n]=(x,y,w,h);x+=w+2;rh=max(rh,h)
    at=np.zeros((y+rh,AW,4),np.uint8)
    for n,t in tiles: a,b_,w,h=pos[n];at[b_:b_+h,a:a+w]=t;figs[n]['uv']=pos[n]
    print('atlas',at.shape);cv2.imwrite('public/world/jatte_figures.webp',at[...,:3],[cv2.IMWRITE_WEBP_QUALITY,84]);cv2.imwrite('public/world/jatte_cut.webp',at[...,3],[cv2.IMWRITE_WEBP_QUALITY,80]);cv2.imwrite('out/atlas.jpg',(at[...,:3]*(at[...,3:]/255.)+np.array([160,60,120])*(1-at[...,3:]/255.)).astype(np.uint8))
    # ---- light and shade on the grass: the painting without its figures, very soft
    q=cv2.resize(bl,(500,round(H/2)),interpolation=cv2.INTER_AREA);mk=cv2.dilate(cv2.resize(M,(q.shape[1],q.shape[0]),interpolation=0),np.ones((5,5)));mk=(mk>0).astype(np.uint8);pl=cv2.inpaint(q,mk,7,cv2.INPAINT_TELEA);cv2.imwrite('public/world/jatte_grass.webp',pl,[cv2.IMWRITE_WEBP_QUALITY,88])
    json.dump(dict(F=F,HZ=HZ,E=E,G0=G0,H=H,shore=np.round(SH,3).tolist(),figs=figs),open('/tmp/j.json','w'),separators=(',',':'));open('src/worlds/stage_jatte.js','w').write('// made by tools/stage_jatte.py: who stands where on the island\nexport default '+open('/tmp/j.json').read()+'\n')
    cv2.imwrite('public/paintings/jatte.jpg',cv2.resize(im,(2000,round(2*H)),interpolation=cv2.INTER_AREA),[1,86])
