"""Take the stroke directions and colours of a painted sky and store them as a small map, seen from the painter's viewpoint.
 python3 extract_sky.py config.json out.js
config: image, box [x0,y0,x1,y1] of the canvas, centre x, horizon row, focal length in pixels, mask polygons (what is not sky), size of the map, optional 'tone' image+box: take over its colour balance"""
import sys,json,cv2,base64,heapq,numpy as np
c=json.load(open(sys.argv[1]));im=cv2.imread(c['image']);H,W=im.shape[:2];x0,y0,x1,y1=c['box']
mask=np.zeros((H,W),np.uint8);mask[y0+4:y1,x0+6:x1-6]=1
for p in c['mask']: cv2.fillPoly(mask,[np.array(p,np.int32)],0)
lab=cv2.cvtColor(im.astype(np.float32)/255,cv2.COLOR_BGR2LAB)
if 'tone' in c:
    t=cv2.imread(c['tone']['image']);a,b,d,e=c['tone']['box'];t=cv2.cvtColor(t[b:e,a:d].astype(np.float32)/255,cv2.COLOR_BGR2LAB);m=mask>0
    for i in range(3): lab[...,i]=(lab[...,i]-lab[m][:,i].mean())/lab[m][:,i].std()*t[...,i].std()+t[...,i].mean()
t=[0,0,0]
for i in range(3):
    g=cv2.GaussianBlur(lab[...,i],(0,0),1.2);gx,gy=cv2.Sobel(g,5,1,0)*mask,cv2.Sobel(g,5,0,1)*mask;t[0]=t[0]+gx*gx;t[1]=t[1]+gy*gy;t[2]=t[2]+gx*gy
n=(t[0]+t[1])**.5+1e-3;er=cv2.erode(mask,np.ones((7,7),np.uint8));s=c.get('smooth',10);bl=lambda v:cv2.GaussianBlur(v,(0,0),s)
xx,yy,xy=[bl(v/n*er) for v in t];ang=.5*np.arctan2(2*xy,xx-yy)+np.pi/2;coh=np.sqrt((xx-yy)**2+4*xy*xy)/(xx+yy+1e-4)
# colour: smooth a little along the paint, fill what is hidden behind trees
rgb=np.clip(cv2.cvtColor(lab.astype(np.float32),cv2.COLOR_LAB2BGR),0,1)[...,::-1];rgb=cv2.inpaint((rgb*255).astype(np.uint8),1-mask,9,cv2.INPAINT_TELEA);rgb=cv2.GaussianBlur(rgb,(0,0),c.get('blur',2))
gw,gh=c['size'];az0,az1,el0,el1=[np.radians(v) for v in c['range']];f=c['focal'];A,E=np.meshgrid(np.linspace(az0,az1,gw),np.linspace(el0,el1,gh))
px=(c['cx']+f*np.tan(A)).astype(np.float32);py=(c['horizon']-f*np.tan(E)/np.cos(A)).astype(np.float32)
S=lambda v,i=1:cv2.remap(v.astype(np.float32),px,py,i,borderMode=cv2.BORDER_REPLICATE)
col=S(rgb);inside=S(mask.astype(np.float32));co=S(coh)*(inside>.5);c2,s2=S(np.cos(2*ang)),S(np.sin(2*ang));a=.5*np.arctan2(s2,c2)
u,v=np.cos(a),-np.sin(a) # to the right, up
# strokes have an axis but no arrow: give neighbours the same arrow, starting where the direction is clearest
done=np.zeros_like(a,bool);k=np.unravel_index(np.argmax(co),co.shape);q=[(0,*k)];
if u[k]<0:u[k]*=-1;v[k]*=-1
seen={k}
while q:
    _,j,i=heapq.heappop(q)
    if done[j,i]:continue
    su=sv=0
    for dj in(-1,0,1):
        for di in(-1,0,1):
            y,x=j+dj,i+di
            if 0<=y<gh and 0<=x<gw and done[y,x]:su+=u[y,x];sv+=v[y,x]
    if inside[j,i]<=.5 and su*su+sv*sv>0:l=np.hypot(su,sv);u[j,i],v[j,i]=su/l,sv/l
    elif su*u[j,i]+sv*v[j,i]<0:u[j,i]*=-1;v[j,i]*=-1
    done[j,i]=True
    for dj,di in((0,1),(1,0),(0,-1),(-1,0)):
        y,x=j+dj,i+di
        if 0<=y<gh and 0<=x<gw and not done[y,x]:heapq.heappush(q,(-co[y,x]+(2 if inside[y,x]<=.5 else 0),y,x))
u,v=cv2.GaussianBlur(u,(0,0),1),cv2.GaussianBlur(v,(0,0),1)
if u.mean()<0:u,v=-u,-v
o=np.dstack([col,(u*.5+.5)*255,(v*.5+.5)*255,np.where(inside>.5,255,np.where(py<c.get('fill_above',1e9),130,0))]).clip(0,255).astype(np.uint8)
open(sys.argv[2],'w').write('// made by tools/extract_sky.py from '+c['name']+'\nexport default '+json.dumps(dict(w=gw,h=gh,range=[float(np.radians(v)) for v in c['range']],data=base64.b64encode(o.tobytes()).decode()))+'\n')
print('map',o.shape,'mean flow',u.mean(),v.mean());vis=cv2.resize(o[::-1,:,:3][...,::-1],None,fx=6,fy=6,interpolation=0).copy()
for j in range(0,gh,3):
    for i in range(0,gw,3):
        x,y=i*6+3,(gh-1-j)*6+3;cv2.arrowedLine(vis,(x,y),(int(x+u[j,i]*15),int(y-v[j,i]*15)),(30,30,160),1,tipLength=.35)
cv2.imwrite('out/skymap.png',vis)
