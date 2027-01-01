"""All meshes of the painted corner, thinned to what is needed, hidden skin left out. -> w/scene.pkl : parts {name:(V,T,material,group)}"""
import numpy as np,pickle,bpy,clay,room,dress,vol,fast_simplification as fs,trimesh
from geo import *
WD='/home/claude/milk/w/'
def thin(V,T,n,agg=3):
    V=np.asarray(V,np.float32);T=np.asarray(T,np.int32);u,inv=np.unique(np.round(V,6),axis=0,return_inverse=True);T=inv.ravel()[T];T=T[(T[:,0]!=T[:,1])&(T[:,1]!=T[:,2])&(T[:,0]!=T[:,2])];V=u.astype(np.float32)
    if len(T)>n*1.05:V,T=fs.simplify(V,T,target_reduction=1-n/len(T),agg=agg)
    return vol.compact(np.asarray(V,float),np.asarray(T,int))
def subsurf(V,F_):
    clay.reset();o=clay.mesh('s',V,F_,sub=1);d=bpy.context.evaluated_depsgraph_get();e=o.evaluated_get(d);m=e.to_mesh();m.calc_loop_triangles();P_=np.empty(len(m.vertices)*3);m.vertices.foreach_get('co',P_);T=np.empty(len(m.loop_triangles)*3,int);m.loop_triangles.foreach_get('vertices',T);P_=P_.reshape(-1,3);return np.c_[P_[:,0],P_[:,2],-P_[:,1]],T.reshape(-1,3)
def thick(V,T,th):
    """both sides of a piece of linen, with an edge, so that inside and outside can have their own paint"""
    from collections import Counter
    u,inv=np.unique(np.round(V,6),axis=0,return_inverse=True);T=inv.ravel()[T];V=u;N=vol.normals(V,T);n=len(V);c=Counter();
    for t in T:
        for a,b in((t[0],t[1]),(t[1],t[2]),(t[2],t[0])):c[(a,b)]+=1
    E_=np.array([(a,b) for (a,b) in c if (b,a) not in c]);o=np.vstack([T,T[:,::-1]+n,np.c_[E_[:,1],E_[:,0],E_[:,0]+n],np.c_[E_[:,1],E_[:,0]+n,E_[:,1]+n]]);return np.vstack([V,V-N*th]),o
def woman():
    f=pickle.load(open(WD+'fit.pkl','rb'));D=f['D'];S={}
    V,T=subsurf(f['Y'],f['Fb'])
    # only skin that can be seen: head, neck front, hands and forearms
    import mh;H=pickle.load(open(WD+'joints.pkl','rb'));hd=(V[:,1]>1.262)&(np.linalg.norm(V[:,[0,2]]-H['head'][[0,2]],axis=1)<.17)
    keep=hd.copy()
    for c in 'LR':
        a,b=H['lowerarm01.'+c],H['wrist.'+c];t=((V-a)@(b-a))/((b-a)@(b-a));r=np.linalg.norm(V-a-t[:,None]*(b-a),axis=1);keep|=(t>.02)&(r<.16)&(t<2.2)&(V[:,1]>.9)&(np.linalg.norm(V-b,axis=1)<.24)
    V,T=vol.compact(V,T[keep[T].all(1)]);cc=trimesh.Trimesh(V,T,process=False).split(only_watertight=False);cc=[c for c in cc if len(c.faces)>150 ];V=np.vstack([c.vertices for c in cc]);k=np.cumsum([0]+[len(c.vertices) for c in cc]);T=np.vstack([c.faces+k[i] for i,c in enumerate(cc)]);S['skin']=(*thin(V,T,90000),'skin')
    N=dict(jacket=52000,cap=26000,collar=9000,greenL=20000,cuffL=13000,greenR=20000,cuffR=13000,redskirt=30000,blue=42000,blueroll=24000,bluestring=3600,shoes=5000);M=dict(jacket='jacket',cap='linen',collar='linen',greenL='green',greenR='green',cuffL='cuff',cuffR='cuff',redskirt='red',blue='blue',blueroll='blue',bluestring='blue',shoes='shoes')
    for k,(v,fc) in D.items():
        t=vol.tri(fc) if not isinstance(fc,np.ndarray) or fc.shape[1]!=3 else fc;S[k]=(*thin(v,t,N[k]),M[k])
        if k=='cap':v,t,m=S[k];n=vol.normals(v,t);t=t if (n*(v-v.mean(0))).sum(1).mean()>0 else t[:,::-1];S[k]=(*thick(v,t,.0016),m)
    return S
def things():
    O=room.all_();S={};N=dict(basket=15000,basketrim=5000,basketloop=2800,loaf=4500,breads=17000,tankard=9000,jug=13000,hangbasket=17000,hangrim=4500)
    for k,o in O.items():
        if k in('wallL','wallB','wallR','wallF','floor','ceiling','beams','tiles2'):continue
        S[k]=(*thin(o['V'],vol.tri(o['F']),N.get(k,10**9)),o['m'])
    V,Fc=pickle.load(open(WD+'green.pkl','rb'));S['table']=(*thin(V,vol.tri(Fc),22000),'cloth');G=np.load(WD+'bluecloth.npy');S['towel']=(*thin(*(lambda g:(g[0],vol.tri(g[1])))(dress.grid(G,False)),9000),'towel')
    return S,{k:(o['V'],vol.tri(o['F']),o['m']) for k,o in O.items() if k in('wallL','wallB','wallR','wallF','floor','ceiling','beams','tiles2')}
def others():
    import rest;O=rest.all_();S={};N=dict(cat=9000,hearthbrick=10**9,leaves=10**9,treetops=5000,cabbage=9000,henbody=3000,henhead=1000,hencomb=500)
    for k,o in O.items():
        if k!='easelpicture':S[k]=(*thin(o['V'],vol.tri(o['F']),N.get(k,10**9)),o['m'])
    return S,O['easelpicture']['V']
if __name__=='__main__':
    import wear;R_=wear.Her();f_=R_.G[R_.ix['spine01']]@np.array([0,0,1.]);f_[1]=0;pickle.dump({**{n:R_.J(n) for n in R_.m.rig.names},'f':f_/np.linalg.norm(f_)},open(WD+'joints.pkl','wb'));A=woman();B,C=things();R0,EP=others()
    import snap;snap.run(A);snap.run(B)
    for S,n in((A,'her'),(B,'things'),(C,'shell'),(R0,'rest')):print(n,sum(len(s[0]) for s in S.values()),sum(len(s[1]) for s in S.values()),{k:len(s[1]) for k,s in S.items()})
    # every surface must look outwards: ask the painter's eye, and turn what shows him its inside
    import paint
    S={**A,**B,**C};V=np.vstack([s[0] for s in S.values()]);k=np.cumsum([0]+[len(s[0]) for s in S.values()]);T=np.vstack([s[1]+k[i] for i,s in enumerate(S.values())]);tn=np.concatenate([np.full(len(s[1]),i) for i,s in enumerate(S.values())]);q=px(V);P_=np.c_[q,1/np.maximum(-V[:,2],1e-4)];P_[V[:,2]>-.05,2]=-1;_,_,I=paint.ras(P_,np.zeros((len(V),1)),T,np.arange(len(T)),W,H,True);u,c=np.unique(I[I>=0],return_counts=True);N=np.cross(V[T[u,1]]-V[T[u,0]],V[T[u,2]]-V[T[u,0]]);N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-12;v=np.array([0,E,0])-V[T[u]].mean(1);v/=np.linalg.norm(v,axis=1,keepdims=True);f=np.sign((N*v).sum(1))*c;tot=np.bincount(tn[u],f,len(S));n_=np.bincount(tn[u],c,len(S))
    for i,n in enumerate(S):
        if n_[i]>150 and n not in('cap','skin'):
            G=A if n in A else B if n in B else C
            if tot[i]<0:G[n]=(G[n][0],G[n][1][:,::-1].copy(),G[n][2]);print('turned',n,round(tot[i]/n_[i],2))
    pickle.dump(dict(her=A,things=B,shell=C,rest=R0,easel=EP),open(WD+'scene.pkl','wb'))
