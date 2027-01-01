"""After make.mjs: a horse that grazes stretches its neck down, and where the neck leaves the withers a sharp fold is left. Smooths the body round one place.
python3 tools/horse/withers.py R x y z reach times"""
import gzip,struct,json,numpy as np,sys,scipy.sparse as sp
f='public/world/marc_horses.bin.gz';b=bytearray(gzip.decompress(open(f,'rb').read()));n=struct.unpack_from('<I',b,0)[0];J=json.loads(b[4:4+n]);o=4+n;h,c,R,N=sys.argv[1],np.array([float(v) for v in sys.argv[2:5]]),float(sys.argv[5]),int(sys.argv[6])
for p in J['parts']:
    if p['h']!=h or p['kind'] in('mane','tail'):continue
    q=np.frombuffer(b,'<u2',p['n']*3,o+p['q']).reshape(-1,3);lo,hi=np.array(p['lo']),np.array(p['hi']);V=lo+q/65535*(hi-lo);F=np.cumsum(np.frombuffer(b,'<i4',p['m'],o+p['i'])).reshape(-1,3);w=np.clip(1-np.linalg.norm(V-c,axis=1)/R,0,1);w=(w*w*(3-2*w))[:,None]
    if w.max()<=0:continue
    E=np.vstack([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]);A=sp.coo_matrix((np.ones(len(E)*2),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),(len(V),)*2).tocsr();A.data[:]=1;D=np.maximum(np.asarray(A.sum(1)),1);rim=np.asarray(A.sum(1)).ravel()<4;w[rim]=0
    X=V.copy()
    for _ in range(N):X=X+w*(A@X/D-X)*.6
    M=np.zeros_like(X);t=np.cross(X[F[:,1]]-X[F[:,0]],X[F[:,2]]-X[F[:,0]]);[np.add.at(M,F[:,i],t) for i in range(3)];M/=np.linalg.norm(M,axis=1)[:,None]+1e-12;nr=np.frombuffer(b,'i1',p['n']*3,o+p['N']).reshape(-1,3)/127
    if (M*nr).sum()<0:M=-M
    k=np.clip(w*4,0,1);M=nr*(1-k)+M*k;M/=np.linalg.norm(M,axis=1)[:,None]+1e-12;print(p['kind'],'moved',round(float(np.linalg.norm(X-V,axis=1).max()),3),'highest',V[w[:,0]>.05].max(0).round(3),'->',X[w[:,0]>.05].max(0).round(3))
    b[o+p['q']:o+p['q']+p['n']*6]=np.clip(np.round((X-lo)/(hi-lo)*65535),0,65535).astype('<u2').tobytes();b[o+p['N']:o+p['N']+p['n']*3]=np.round(M*127).astype('i1').tobytes()
open(f,'wb').write(gzip.compress(bytes(b),9,mtime=0))
