"""Ready made clothes that fit this very body (MakeHuman garments, all CC0): put on in the resting pose, then bent along with the bones.
Every point of a garment hangs on three points of the body, so it follows each age and build."""
import numpy as np,mh,os
from wear import Piece,unit
LIB=os.environ.get('GARB','/home/claude/ext/lolgg313_Heaven3D/packages/mh_characters/assets/parts')
def rest(b,name):
    z=np.load(f'{LIB}/{name}.npz',allow_pickle=False);X=b.X*10;r=z['ref'].astype(int);w=z['w'].astype(float);sc=np.ones(3)
    for a in range(3):
        if z['has_scale'][a]:i,j,d=z['scale'][a];sc[a]=abs(X[int(i),a]-X[int(j),a])/d if d else 1
    P=(X[r]*w[...,None]).sum(1)+z['off'].astype(float)*sc;W=(b.rig.W[r]*w[...,None]).sum(1);W=np.maximum(W,0);W/=W.sum(1,keepdims=True)+1e-9
    return P*.1,z['src'].astype(int)[z['tris'].astype(int)],W,z['delete'].astype(int)
def bend(b,P,W):return mh.skin(P*b.z[12],W,b.G,b.t)
