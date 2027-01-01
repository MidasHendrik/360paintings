"""Everything small enough to send: points, sheets, index; the sheets as pictures. -> public/world/vermeer*.webp and vermeer.bin.gz"""
import numpy as np,pickle,json,struct,gzip,cv2,sys
from PIL import Image
from geo import *
import room,rest
WD='/home/claude/milk/w/';OUT='../../public/world/'
LEAF=('leaves','treetops');WASH=('wash0','wash1','wash2','wash3')
def kind(n,V,J):
    """what moves: number of the movement, and how much"""
    k=np.zeros(len(V));w=np.zeros(len(V))
    if n in('jacket','collar','blueroll'):c=np.array([J['spine03'][0],1.12,J['spine03'][2]]);d=np.linalg.norm((V-c)*[1,.9,1],axis=1);k[:]=1;w=np.exp(-(np.maximum(d-.06,0)/.13)**2);w[V[:,1]<1.02]*=.3
    if n=='skin':k[:]=2;w=np.clip((V[:,1]-1.24)/.1,0,1)*(np.linalg.norm(V[:,[0,2]]-J['head'][[0,2]],axis=1)<.18)
    if n=='cap':k[:]=2;w[:]=1
    if n=='cat':k[:]=3;c=V.mean(0);w=np.exp(-(np.linalg.norm(V-c-[-.02,.02,-.03],axis=1)/.12)**2)
    if n in LEAF:k[:]=4;w=np.clip(V[:,1]/2,0.15,1) if n=='leaves' else np.full(len(V),.8)
    if n in WASH:k[:]=5;w=np.clip((2.02-V[:,1])/1.,0,1)
    if n in('embers','logs'):k[:]=6;w[:]=1 if n=='embers' else .25
    if n in('canal','pumpwater'):k[:]=7;w[:]=1
    if n=='milk':k[:]=8;w[:]=1
    return k,w
def main():
    D=pickle.load(open(WD+'scene.pkl','rb'));U=pickle.load(open(WD+'uv.pkl','rb'));J=pickle.load(open(WD+'joints.pkl','rb'));B=[];off=0;G=[]
    def add(a):
        nonlocal off
        b=a.tobytes();b+=b'\0'*(-len(b)%4);B.append(b);o=off;off+=len(b);return o
    for g in('her','things','shell','rest'):
        sets=[(g,[n for n in U[g]['names'] if not n.startswith('hen')])]
        if g=='rest':sets+=[('henA',['henbody','henlegs']),('henB',['henhead','hencomb'])]
        for sn,names in sets:
            V=[];Q=[];T=[];K=[];k=0
            for n in names:
                vm,idx,uv=U[g]['U'][n];v=D[g][n][0][vm];q=uv if uv.max()<=1.001 else uv/[U[g]['w'],U[g]['h']];a,w=kind(n,v,J);V.append(v);Q.append(q);T.append(idx+k);K.append(np.c_[a*25,w*255]);k+=len(v)
            V=np.vstack(V);Q=np.vstack(Q);T=np.vstack(T);K=np.vstack(K)
            # points in the order in which they are used: packs smaller, draws faster
            o=np.full(len(V),-1);f=T.ravel();u,first=np.unique(f,return_index=True);od=u[np.argsort(first)];o[od]=np.arange(len(od));V=V[od];Q=Q[od];K=K[od];T=o[T];lo=V.min(0);hi=V.max(0);P16=np.round((V-lo)/(hi-lo+1e-9)*65535).astype(np.uint16);U16=np.round(np.clip(Q,0,1)*65535).astype(np.uint16);d=np.diff(np.r_[0,T.ravel()]).astype(np.int32)
            planes=lambda a:np.stack([a[:,i] for i in range(a.shape[1])]).ravel()
            dp=np.diff(np.vstack([np.zeros((1,3),np.int32),P16.astype(np.int32)]),axis=0).astype(np.int16).astype(np.uint16);du=np.diff(np.vstack([np.zeros((1,2),np.int32),U16.astype(np.int32)]),axis=0).astype(np.int16).astype(np.uint16)
            G.append(dict(n=sn,sheet=g,v=len(V),i=len(d),lo=[round(float(x),5) for x in lo],hi=[round(float(x),5) for x in hi],p=add(planes(dp)),u=add(planes(du)),k=add(planes(K.astype(np.uint8))),t=add(d)));print(sn,len(V),len(T))
    lip=room.O.get('jug',{}).get('lip');h=json.dumps(dict(parts=G)).encode();h+=b' '*(-len(h)%4);raw=struct.pack('<I',len(h))+h+b''.join(B);z=gzip.compress(raw,9);open(OUT+'vermeer.bin.gz','wb').write(z);print('points',len(raw),'->',len(z))
    for g,q in(('her',88),('things',86),('shell',84),('rest',82)):
        a=cv2.imread(WD+f'atlas_{g}.png')[:,:,::-1];Image.fromarray(a).save(OUT+f'vermeer_{g}.webp',quality=int(sys.argv[1]) if len(sys.argv)>1 else q,method=6)
if __name__=='__main__':main()
