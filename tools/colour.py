"""Are the colours right? Per part of the painting: lightness, chroma (how strong the colour is) and hue, in the painting and in the world.
python3 tools/colour.py id world.jpg      regions in tools/colour/id.json: name: [box in the painting, (box in the world)], painting scaled to the height of 'size' and centred
Blurred first, as the eye mixes. 'strong' is the chroma of the strongest tenth of the unblurred marks. Judge: chroma at most 15% above the painting, lightness within 6, hue within 12 degrees."""
import sys,json,cv2,numpy as np
n,f=sys.argv[1:3];J=json.load(open(f'tools/colour/{n}.json'));W,H=J['size'];o=cv2.imread(f'public/paintings/{n}.jpg');w=round(o.shape[1]*H/o.shape[0]);o=cv2.resize(o,(w,H),interpolation=3)
l=(W-w)//2;o=cv2.copyMakeBorder(o,0,0,max(0,l),max(0,W-w-l),0)[:,max(0,-l):][:,:W];r=cv2.resize(cv2.imread(f),(W,H),interpolation=3)
lab=lambda i:cv2.cvtColor(i.astype(np.float32)/255,cv2.COLOR_BGR2LAB)
def m(i,b):
    a=i[b[1]:b[3],b[0]:b[2]];q=lab(a).reshape(-1,3);L,A,B=q.mean(0);c=np.hypot(q[:,1],q[:,2]);return L,np.hypot(A,B),np.degrees(np.arctan2(B,A)),np.percentile(c,90)
bad=0;tot=[];print(f"{'':14}   lightness     chroma            hue          strong marks");S=[]
for k,b in J['regions'].items():
    p,q=m(o,b[0]),m(r,b[-1]);dh=(q[2]-p[2]+180)%360-180;fl=[]
    if q[1]>p[1]*1.15+1.5: fl.append('TOO STRONG')
    if q[1]<p[1]*.75-1.5: fl.append('too grey')
    if abs(q[0]-p[0])>6: fl.append('too light' if q[0]>p[0] else 'too dark')
    if abs(dh)>12 and min(p[1],q[1])>5: fl.append('hue')
    bad+=bool(fl);tot.append((p[1],q[1]));print(f"{k:14} {p[0]:5.0f} >{q[0]:4.0f}   {p[1]:5.1f} >{q[1]:5.1f}   {p[2]:5.0f} >{q[2]:5.0f}   {p[3]:5.1f} >{q[3]:5.1f}   {', '.join(fl)}")
    c=lambda i,x:np.full((36,150,3),i[x[1]:x[3],x[0]:x[2]].reshape(-1,3).mean(0),np.uint8);t=np.full((36,150,3),255,np.uint8);cv2.putText(t,k,(6,23),0,.45,(0,0,0),1,cv2.LINE_AA);S.append(np.hstack([t,c(o,b[0]),c(r,b[-1])]))
t=np.array(tot);print(f'{bad} of {len(tot)} off; mean chroma painting {t[:,0].mean():.1f}, world {t[:,1].mean():.1f}');cv2.imwrite(f'out/colour_{n}.png',np.vstack(S))
