"""Everything the paint needs, worked out beforehand: light and shade of the real shape, palettes measured in the painting.
No picture goes along: a material is a small card of colours, five steps from dark to light, each in a cool, a middle and a warm variety."""
import numpy as np,json,gzip,struct,cv2,trimesh,vol
from scipy.spatial import cKDTree
from vol import normals
unit=lambda v:np.asarray(v,float)/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-12)
def card(img,boxes,K=7,boost=1.25,sat=1.):
    """boxes: [x0,y0,x1,y1] in the painting. Steps by the lightness of the area round a pixel, so that loose marks do not count as shadow"""
    a=img.astype(np.float32)/255;b=cv2.blur(a,(K,K));P=[];L=[]
    for x0,y0,x1,y1 in boxes:P.append(a[y0:y1,x0:x1].reshape(-1,3));L.append((b[y0:y1,x0:x1]@np.array([.11,.59,.30],np.float32)).ravel())
    P=np.concatenate(P)[:,::-1];L=np.concatenate(L);o=np.argsort(L);P=P[o];n=len(P);R=[];h=max(40,int(n*.09))
    for q in(.05,.27,.5,.73,.95):
        i=int(q*n);w=P[max(0,i-h):i+h];m=w.mean(0);c=w[:,2]-.5*(w[:,0]+w[:,1])-((w-m)@np.array([.3,.59,.11]))*.4;s=np.argsort(c);k=max(8,len(w)//4);wa,co=w[s[:k]].mean(0),w[s[-k:]].mean(0);R.append([m+(co-m)*boost,m,m+(wa-m)*boost])
    R=np.array(R);g=R@np.array([.3,.59,.11]);R=g[...,None]+(R-g[...,None])*sat;return np.clip(R,0,1)
def simplify(p,n):
    import fast_simplification as fs
    if len(p.V)<=n:return p.V,p.F,p.T,p.D
    v,f=fs.simplify(p.V.astype(np.float32),p.F.astype(np.uint32),target_count=int(len(p.F)*n/len(p.V)),agg=3);v=v.astype(float);f=f.astype(int);k=cKDTree(p.V).query(v)[1];return v,f,p.T[k],p.D[k]
def light(V,N,F,sun,ground=None,rays=40,reach=.9,extra=()):
    """how open every point is to the sky, and how much of the sun it gets"""
    VV=[V];FF=[F];o=len(V)
    for v,f in extra:VV.append(v);FF.append(np.asarray(f)+o);o+=len(v)
    if ground is not None:
        q,n=np.asarray(ground[0],float),unit(ground[1]);x=unit(np.cross(n,[.1,.2,1]));y=np.cross(n,x);VV.append(np.array([q+x*a*4+y*b*4 for a,b in((-1,-1),(1,-1),(1,1),(-1,1))]));FF.append(np.array([[0,1,2],[0,2,3]])+o)
    m=trimesh.Trimesh(np.vstack(VV),np.vstack(FF),process=False);rg=np.random.default_rng(1);g=(1+5**.5)/2;i=np.arange(rays)+.5;ph=2*np.pi*i/g;ct=np.sqrt(1-i/rays);st=np.sqrt(i/rays);H=np.stack([st*np.cos(ph),st*np.sin(ph),ct],1);t=unit(np.cross(N,np.where(np.abs(N[:,1:2])<.9,[0,1.,0],[1.,0,0])));b=np.cross(N,t);ao=np.zeros(len(V));op=np.zeros(len(V));O=V+N*.0025
    for h in H:
        d=t*h[0]+b*h[1]+N*h[2];loc,ri,_=m.ray.intersects_location(O,d,multiple_hits=False);f=np.ones(len(V));l=np.linalg.norm(loc-O[ri],axis=1);f[ri]=np.clip(l/reach,0,1)**.7*.75;ao+=f;op+=(f>.28)
    s=np.zeros(len(V));S=unit(sun)
    for k in range(8):
        d=unit(S+rg.normal(0,.035,3));s+=~m.ray.intersects_any(O+N*.002,np.tile(d,(len(V),1)))
    return ao/rays,op,s/8
def footprint(V,F,sun,g,cell=.03):
    """the shadow a thing throws on the ground, as a small map of yes and no"""
    import base64
    S=unit(sun);h=np.maximum(V[:,1]-g,0);P=V[:,[0,2]]-h[:,None]*S[[0,2]]/S[1];lo=P.min(0)-cell*2;n=np.ceil((P.max(0)-lo)/cell).astype(int)+3;I=np.zeros((n[1],n[0]),np.uint8);q=np.round((P-lo)/cell*16).astype(np.int32)
    for t in q[F]:cv2.fillConvexPoly(I,t,1,lineType=8,shift=4)
    return dict(x=round(float(lo[0]),3),z=round(float(lo[1]),3),c=cell,w=int(n[0]),h=int(n[1]),b=base64.b64encode(np.packbits(I.ravel()).tobytes()).decode())
lt_=lambda o:bool(o.get('light'))
def build(objs,mats,sun,cam,out,say=True,gain={}):
    """objs: {name: dict(pieces, n, ground, foot, hide)}; mats: {name: card}; cam F,HZ,EY,CX"""
    MN=list(mats);hdr=dict(mats=[],objs=[]);buf=b'';S=unit(sun);seen={m:[] for m in MN};D=[]
    for o in objs.values():o['pieces']=[p for p in o['pieces'] if len(p.V) and len(p.F)]
    for name,o in [(k,v) for k,v in objs.items()]+[(k+'_s',{**v,'n':v['small'],'light':1}) for k,v in objs.items() if v.get('small')]:
        P=o['pieces'];tot=sum(len(p.V) for p in P);n=o.get('n',30000);V=[];F=[];T=[];Dr=[];M=[];k=0;big=sum(len(p.V) for p in P if len(p.V)>1500);small=tot-big;r=min(1,max(.05,(n*1.25-small)/max(big,1)));lt=o.get('light')
        for p in P:
            if lt and (p.name in('lash','eye','rib','ring','button','bow','rope') or np.ptp(p.V,0).max()<.02):continue
            v,f,t,d=simplify(p,max(60,int(len(p.V)*n*1.25/tot))) if lt else simplify(p,int(len(p.V)*r)) if len(p.V)>1500 else (p.V,p.F,p.T,p.D);V.append(v);F.append(f+k);T.append(t);Dr.append(d);M.append(np.full(len(v),MN.index(p.m)));k+=len(v)
        V=np.vstack(V);F=np.vstack(F);T=np.vstack(T);Dr=np.vstack(Dr);M=np.concatenate(M);N=normals(V,F);own=o.get('sun');ao,op,su=light(V,N,F,own if own is not None else sun,o.get('ground'),extra=o.get('extra',()))
        if o.get('shade'):su=su*0
        # a figure with its own light, as the painter gave it: the light is worked out once and for all
        if own is not None:su=-np.maximum(su*np.clip(N@unit(own),0,1),1e-4)
        keep=(op[F]>0).any(1);F=F[keep];u,i=np.unique(F,return_inverse=True);F=i.reshape(-1,3);V,N,T,Dr,M,ao,su=[a[u] for a in(V,N,T,Dr,M,ao,su)]
        l=.40*ao*(.62+.38*N[:,1])+.62*np.where(su<0,-su,su*np.clip(N@S,0,1))+.10*ao*np.clip(-N[:,1],0,1);e=np.array([0,cam[2],0])-V if cam else np.tile([-.15,.25,1.],(len(V),1));vis=(unit(e)*N).sum(1)>.15
        for m in range(len(MN)):
            if lt_(o) or o.get('copy') or cam and o.get('foot') is not None and (name in('gent','lady') or name.startswith('j_')):break
            c=vis&(M==m)&(T.mean(1)>.85)
            if cam:c&=V[:,2]<-.5
            if c.any():seen[MN[m]].append(l[c])
        foot=np.asarray(o.get('foot') if o.get('foot') is not None else ([V[:,0].mean(),V[:,1].min(),V[:,2].mean()]),float);D.append((name,V-foot,N,F,T,Dr,M,ao,su,foot,o));
        if say:print(name,tot,'->',len(V),'points',len(F),'faces')
    for m in MN:
        q=np.quantile(np.concatenate(seen[m]),[.05,.27,.5,.73,.95]) if seen[m] else np.array([.12,.25,.4,.6,.85]);q=np.maximum.accumulate(q+np.arange(5)*1e-3);hdr['mats'].append(dict(n=m,k=gain.get(m,1.),c=np.round(mats[m],3).tolist(),l=np.round(q,3).tolist()))
    for name,V,N,F,T,Dr,M,ao,su,foot,o in D:
        lo,hi=V.min(0),V.max(0);gr=o.get('ground');sh=footprint(V,F,sun,gr[0][1]-foot[1]) if gr is not None and not lt_(o) else None;q=np.round((V-lo)/(hi-lo+1e-9)*65535).astype('<u2');z=dict(n=name,nv=len(V),ni=F.size,lo=np.round(lo,5).tolist(),hi=np.round(hi,5).tolist(),foot=np.round(foot,4).tolist(),**({'sh':sh} if sh else {}));
        def add(a):
            nonlocal buf
            p=len(buf);buf+=a.tobytes();buf+=b'\0'*(-len(buf)%4);return p
        i8=lambda a:np.clip(np.round(a*127),-127,127).astype('i1');u8=lambda a:np.clip(np.round(a*255),0,255).astype('u1')
        # order of the points along the faces: packs better and draws faster
        fl=F.ravel();_,fi=np.unique(fl,return_index=True);od=fl[np.sort(fi)];rk=np.empty(len(V),int);rk[od]=np.arange(len(V));F=rk[F];q,N,Dr,M,T,ao,su=[a[od] for a in(q,N,Dr,M,T,ao,su)]
        z['q']=add(q);z['N']=add(np.c_[i8(N),i8(ao)]);z['D']=add(np.c_[i8(unit(Dr)),i8(su)]);z['T']=add(np.c_[u8(T/2),M.astype('u1')]);z['i']=add(np.diff(F.ravel().astype('<i4'),prepend=0).astype('<i4'));hdr['objs'].append(z)
    h=json.dumps(hdr,separators=(',',':')).encode();h+=b' '*(-(4+len(h))%4);b=gzip.compress(struct.pack('<I',len(h))+h+buf,9,mtime=0);open(out,'wb').write(b);print(out,round(len(b)/1e6,2),'MB',sum(o['nv'] for o in hdr['objs']),'points',sum(o['ni'] for o in hdr['objs'])//3,'faces')
