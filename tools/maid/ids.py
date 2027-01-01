"""Which part is seen where from the painter's spot, and how far the outlines are off"""
import numpy as np,cv2,pickle,sys,bpy,clay,posed,jug,parts,mh
from geo import *
GR=dict(skin='skin',jacket='jacket',cap='cap',collar='collar',greenL='sleeveL',cuffL='cuffL',greenR='sleeveR',cuffR='cuffR',redskirt='red',blue='blue',blueroll='blue',bluestring='blue',shoes='red')
def emit(n,c):
    m=bpy.data.materials.new(n);m.use_nodes=True;t=m.node_tree;t.nodes.clear();e=t.nodes.new('ShaderNodeEmission');o=t.nodes.new('ShaderNodeOutputMaterial');e.inputs[0].default_value=(*c,1);t.links.new(e.outputs[0],o.inputs[0]);return m
def render(Y,D,Fb,f='/tmp/id.png',jugtoo=True,k=1):
    s=clay.reset(1);s.cycles.use_denoising=False;s.cycles.pixel_filter_type='BOX';s.cycles.filter_width=.01;s.view_settings.view_transform='Raw';s.world.node_tree.nodes['Background'].inputs[1].default_value=0;s.render.image_settings.color_mode='RGB'
    N=['skin']+[k_ for k_ in D];M={n:emit(n,((i+1)*12/255,0,0)) for i,n in enumerate(N)};clay.mesh('skin',Y,Fb,M['skin'],sub=1)
    for n,(v,fc) in D.items():clay.mesh(n,v,fc,M[n],smooth=False)
    if jugtoo:j=emit('j',(0,1,0));clay.mesh('jug',*posed.lathe(),j);clay.mesh('h',*posed.tube(jug.HP,.0072),j)
    clay.shot(clay.spot(),f,int(W*k),int(H*k));a=cv2.imread(f);return np.round(a[:,:,2]/12.).astype(int)*(a[:,:,1]<128),N
if __name__=='__main__':
    V,Fa,Ga,_,_=mh.load_obj();D=pickle.load(open('/tmp/wear.pkl','rb'));Y=np.load('/tmp/Y.npy');I,N=render(Y,D,[f for f,g in zip(Fa,Ga) if g in('body','helper-l-eye','helper-r-eye')]);np.save('/tmp/id.npy',I);A=parts.rough();inv={v:k for k,v in parts.L.items()};w=A>0;m=(I>0);
    yy=np.arange(H)[:,None]
    print('painted only',(w&~m).sum(),'model only',(m&~w&(yy<1300)).sum())
    o=cv2.imread(parts.PIC)[300:,540:1480].copy();c=(m&~w)[300:,540:1480];o[c]=(0,0,255);c=(w&~m)[300:,540:1480];o[c]=(0,255,0);cv2.imwrite('/tmp/iddiff.jpg',cv2.resize(o,None,fx=.6,fy=.6,interpolation=cv2.INTER_AREA))
