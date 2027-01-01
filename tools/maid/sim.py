"""Cloth worked out by Blender: the red skirt hangs from the waist over the petticoats"""
import bpy,numpy as np,sys,pickle,time,clay,wear,dress
from tubes import *
from geo import *
def co(o,frame=None):
    d=bpy.context.evaluated_depsgraph_get();e=o.evaluated_get(d);m=e.to_mesh();V=np.empty(len(m.vertices)*3);m.vertices.foreach_get('co',V);V=V.reshape(-1,3);e.to_mesh_clear();return np.c_[V[:,0],V[:,2],-V[:,1]]
def cloth(o,pin,mass=.3,tension=15,bend=6,frames=70,quality=6,selfd=.004,coll=.004,shrink=0,pressure=None,damp=5):
    g=o.vertex_groups.new(name='pin');
    for w in np.unique(np.round(pin,2)):
        if w>0:g.add(np.where(np.abs(pin-w)<.006)[0].tolist(),float(w),'REPLACE')
    m=o.modifiers.new('cloth','CLOTH');s=m.settings;s.quality=quality;s.mass=mass;s.tension_stiffness=tension;s.compression_stiffness=tension;s.shear_stiffness=tension*.5;s.bending_stiffness=bend;s.tension_damping=damp;s.compression_damping=damp;s.shear_damping=damp;s.bending_damping=.5;s.air_damping=2;s.vertex_group_mass='pin';s.pin_stiffness=5;s.shrink_min=shrink
    c=m.collision_settings;c.use_collision=True;c.distance_min=coll;c.collision_quality=3;c.use_self_collision=selfd>0;c.self_distance_min=max(selfd,.001);c.self_friction=3;c.friction=8;m.point_cache.frame_end=frames;return m
def collider(o,th=.004):
    o.modifiers.new('coll','COLLISION');o.collision.thickness_outer=th;o.collision.thickness_inner=.02;o.collision.cloth_friction=8
def run(frames):
    s=bpy.context.scene;s.frame_start=1;s.frame_end=frames;t=time.time()
    for f in range(1,frames+1):s.frame_set(f)
    print('sim',round(time.time()-t),'s')
SK=dress.SK[1:]
def form(H,nu,nv,gap=0.,top=.0):
    """waist, a quick swelling of the gathers over the petticoats, then down"""
    W_,c,_=dress.waist(H,1.035,nu);R=[np.r_[q[:3],1,0,0,0,0,1,q[9],q[9]*.93] for q in [ring((l,y),(r,y),2.415,0,None) for y,l,r in SK]];G,s,a=loft(R,nu,nv);ys=np.array([q[1] for q in R]);
    # first rows from the waist outwards
    k=10;n0=G[0];out=[];
    for i in range(k):
        t=i/k;e=np.sin(t*np.pi/2)**.8;p=W_*(1-e)+n0*e;p[:,1]=W_[:,1]*(1-t**1.6)+n0[:,1]*t**1.6+.006*np.sin(np.pi*t);out.append(p)
    G=np.concatenate([np.array(out),G]);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(G,axis=0),axis=2).mean(1))];t=np.linspace(0,L[-1],nv);G=np.stack([[np.interp(t,L,G[:,j,i]) for i in range(3)] for j in range(nu)],1).transpose(2,1,0) if 0 else np.array([[np.interp(t,L,G[:,j,i]) for i in range(3)] for j in range(nu)]).transpose(2,0,1)
    n=outward(G,gnorm(G));return G-n*gap*np.clip(t/.12,0,1)[:,None,None],t/L[-1],a,n
def petticoat(H,nu=140,nv=50,gap=.03):
    G,s,a,n=form(H,nu,nv,gap);return clear(G,n,dress.body(H),.006)
def redskirt(H,nu=216,nv=76,frames=45,full=1.5,N=19):
    G,s,a,n=form(H,nu,nv);rng=np.random.default_rng(11)
    w=rng.uniform(.6,1.4,N);w=np.r_[0,np.cumsum(w)]/w.sum()*2*np.pi;ph=np.interp(a,w,np.arange(N+1))*2*np.pi;per=np.linalg.norm(np.diff(G[nv//2],axis=0),axis=1).sum();am=np.sqrt(max(full**2-1,0))*per/(2*np.pi*N)*1.25;amp=am*rng.uniform(.7,1.25,N+1)[np.searchsorted(w,a,side='right').clip(0,N)]
    am=np.interp(s,[0,.04,.12,1],[.22,.45,1.,1.0]);G=G+n*((np.cos(ph)*amp)[None]*am[:,None])[...,None];G=G+n*(.003+am*amp.max()*.5)[:,None,None]
    o=clay.mesh('red',*dress.grid(G));pin=np.zeros((nv,nu));pin[:2]=1;pin[2]=.6;cloth(o,pin.ravel(),mass=.35,tension=18,bend=9,frames=frames,selfd=0,quality=7)
    return o,(nv,nu)
def theta(H):f=H.G[H.ix['root']]@np.array([0,0,1.]);return np.arctan2(f[0],f[2])
def apron(H,frames=70,nu=220,nv=100):
    """a wide apron whose right lower corner is pulled up and tucked in at her right hip"""
    F0,s,a,n=form(H,360,200,-.030);th=theta(H);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(F0,axis=0),axis=2).mean(1))];v=np.linspace(0,1,nv);u=np.linspace(0,1,nu);V1=v[:,None];A=-1.20+u[None]*(1.20+2.78-.30*V1**1.2)+th
    # length of the cloth under every point of the waist, from the painted edge; to her right there is more of it, drawn up into folds
    LT=np.interp(np.degrees(A[-1]-th),[-69,-42,-21,15,37,56,81,113,140,160],[.37,.40,.42,.45,.475,.515,.605,.51,.40,.33])
    j=(A%(2*np.pi))/(2*np.pi)*360;i=np.interp((v[:,None]*LT[None]).ravel(),L,np.arange(200)).reshape(nv,nu)
    from scipy.ndimage import map_coordinates as mc
    I,J=i,j;G=np.stack([mc(np.concatenate([F0,F0[:,:1]],1)[...,k],[I,J],order=1) for k in range(3)],-1);n=gnorm(G,False);c=G.mean((0,1));n*=np.sign(((G-c)*n).sum(-1).mean());u=np.linspace(0,1,nu)
    rip=np.cos(u*2*np.pi*15+.9*np.sin(u*17))*.010*np.interp(v,[0,.1,1],[.35,1,1])[:,None];G0=G+n*(.008+rip)[...,None]
    o=clay.mesh('apron',*dress.grid(G0,False));o.shape_key_add(name='b');k=o.shape_key_add(name='tuck');T=G0.copy()
    # corner to the hip; the whole right edge is gathered up under it
    W_,_,_=dress.waist(H,1.0,360,.045);hip=W_[int(((th-.98)%(2*np.pi))/(2*np.pi)*360)]
    pu=np.zeros((nv,nu));pu[:2]=1;cu,cv=12,int(nv*.90);pu[cv:,:cu]=1
    loc=G0[cv:,:cu]-G0[-1,0];T[cv:,:cu]=hip+loc*.35+np.array([0,.0,0]);co_=np.c_[T.reshape(-1,3)[:,0],-T.reshape(-1,3)[:,2],T.reshape(-1,3)[:,1]];k.data.foreach_set('co',co_.ravel())
    k.value=0;k.keyframe_insert('value',frame=4);k.value=1;k.keyframe_insert('value',frame=36)
    cloth(o,pu.ravel(),mass=.3,tension=15,bend=4,frames=frames,selfd=.003 if 0 else 0,quality=7,coll=.005);return o,(nv,nu)
if __name__=='__main__':
    H=wear.Her();wear.jacket(H);D=pickle.load(open('/tmp/wear.pkl','rb'));want=sys.argv[1]
    if want in('red','both'):
        clay.reset();c=clay.mesh('pet',*dress.grid(petticoat(H)));collider(c);o,sh=redskirt(H);run(45);V=co(o).reshape(*sh,3);np.save('/tmp/red.npy',V);D['redskirt']=dress.grid(V);pickle.dump(D,open('/tmp/wear.pkl','wb'))
    if want in('apron','both'):
        pass
    if want=='fit':
        V=np.load('/tmp/apron.npy');D['blue']=dress.grid(dress.apron_fit(V),False);D['blueroll']=dress.grid(dress.roll(H,theta(H)),True);D['bluestring']=dress.strings(H,theta(H),np.load('/tmp/red.npy'));pickle.dump(D,open('/tmp/wear.pkl','wb'))
    if want in('apron','both'):
        clay.reset();V=np.load('/tmp/red.npy');c=clay.mesh('red',*dress.grid(V));collider(c,.006);o,sh=apron(H);run(70);V=co(o).reshape(*sh,3);np.save('/tmp/apron.npy',V);D['blue']=dress.grid(dress.apron_fit(V),False);D['blueroll']=dress.grid(dress.roll(H,theta(H)),True);D['bluestring']=dress.strings(H,theta(H),np.load('/tmp/red.npy'));pickle.dump(D,open('/tmp/wear.pkl','wb'))
