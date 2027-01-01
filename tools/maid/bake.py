"""Daylight of the kitchen, worked out once by Blender: how much light falls on every point, with what the walls give back"""
import bpy,numpy as np,pickle,sys,time,clay,room
from geo import *
WD='/home/claude/milk/w/'
AL=dict(skin=(.55,.38,.30),jacket=(.62,.50,.20),linen=(.80,.78,.72),green=(.16,.28,.25),cuff=(.20,.25,.40),blue=(.03,.08,.32),red=(.30,.06,.05),shoes=(.08,.06,.05),plaster=(.72,.68,.60),floor=(.34,.15,.09),boards=(.38,.30,.21),beam=(.28,.20,.13),tile=(.6,.58,.58),frame=(.24,.18,.10),frameLight=(.60,.45,.28),lead=(.08,.08,.08),glass=(.8,.8,.8),wicker=(.30,.16,.09),straw=(.60,.45,.25),greycloth=(.5,.47,.47),crust=(.55,.38,.2),bread=(.70,.55,.33),stoneware=(.10,.13,.25),pewter=(.45,.45,.45),glaze=(.25,.10,.07),milk=(.9,.9,.87),jug=(.45,.16,.10),jugin=(.30,.10,.07),wicker2=(.5,.38,.2),dark=(.04,.04,.05),brass=(.45,.35,.2),ebony=(.04,.04,.04),picture=(.2,.16,.12),stovewood=(.3,.2,.1),stovelid=(.5,.35,.18),pot=(.5,.18,.1),ash=(.5,.45,.42),cloth=(.06,.13,.13),towel=(.05,.16,.45),brick=(.40,.20,.14),stone=(.45,.42,.38),soot=(.05,.045,.04),iron=(.06,.06,.06),white=(.75,.73,.68),leaf=(.12,.18,.06),fire=(.9,.4,.1),delft=(.7,.72,.74))
def bake(S,spp=128,sky=(1.0,1.03,1.08),glass=9.,extra=None,bounces=5,world=0,suns=()):
    """S: {name:(V,T,mat)} -> {name: light per vertex}"""
    s=clay.reset(spp,bounces);s.world.node_tree.nodes['Background'].inputs[1].default_value=world;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.80,.90,1.0,1);[clay.sun(d,e,c,a) for d,e,c,a in suns];names=list(S);mats=sorted({S[n][2] for n in names});V=np.vstack([S[n][0] for n in names]);off=np.cumsum([0]+[len(S[n][0]) for n in names]);T=np.vstack([np.asarray(S[n][1])+off[i] for i,n in enumerate(names)]);mi=np.concatenate([np.full(len(S[n][1]),mats.index(S[n][2])) for n in names])
    me=bpy.data.meshes.new('all');Z=clay.Z(V).astype(np.float32);me.vertices.add(len(Z));me.vertices.foreach_set('co',Z.ravel());me.loops.add(len(T)*3);me.loops.foreach_set('vertex_index',T.astype(np.int32).ravel());me.polygons.add(len(T));me.polygons.foreach_set('loop_start',np.arange(0,len(T)*3,3,dtype=np.int32));me.polygons.foreach_set('material_index',mi.astype(np.int32));me.polygons.foreach_set('use_smooth',np.ones(len(T),bool))
    for m in mats:
        q=clay.mat('a_'+m,AL.get(m,(.4,.4,.4)),1.)
        if m in('glass','sky'):
            b=q.node_tree.nodes['Principled BSDF'];b.inputs['Emission Color'].default_value=(*sky,1);b.inputs['Emission Strength'].default_value=glass
        if m=='fire':b=q.node_tree.nodes['Principled BSDF'];b.inputs['Emission Color'].default_value=(1,.42,.12,1);b.inputs['Emission Strength'].default_value=14
        me.materials.append(q)
    me.update(calc_edges=True);me.validate();o=bpy.data.objects.new('all',me);s.collection.objects.link(o)
    for p in(extra or []):
        l=bpy.data.lights.new('x','AREA');l.shape='RECTANGLE';l.size,l.size_y=p['size'];l.energy=p['e'];l.color=p.get('col',sky);a=bpy.data.objects.new('x',l);s.collection.objects.link(a);from mathutils import Vector;c=p['at'];a.location=(c[0],-c[2],c[1]);d=Vector((p['to'][0]-c[0],-(p['to'][2]-c[2]),p['to'][1]-c[1]));a.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
    a=me.color_attributes.new('L','FLOAT_COLOR','POINT');me.color_attributes.active_color=a;me.color_attributes.render_color_index=0;bpy.context.view_layer.objects.active=o;o.select_set(True);s.cycles.use_denoising=False;s.render.bake.target='VERTEX_COLORS';t=time.time();bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'},target='VERTEX_COLORS');L=np.empty(len(V)*4,np.float32);me.color_attributes['L'].data.foreach_get('color',L);L=L.reshape(-1,4)[:,:3];print('bake',round(time.time()-t),'s',len(V),'points')
    return {n:L[off[i]:off[i+1]] for i,n in enumerate(names)}
if __name__=='__main__':
    import rest;AL.update(rest.AL);D=pickle.load(open(WD+'scene.pkl','rb'));n=int(sys.argv[1]) if len(sys.argv)>1 else 64;out=[k for k in D['rest'] if k in rest.OUT];hen=[k for k in D['rest'] if k.startswith('hen')]
    S={**D['her'],**D['things'],**D['shell'],**{k:v for k,v in D['rest'].items() if k not in out+hen}};L=bake(S,n,extra=[dict(at=(1.75,1.1,2.80),to=(1.75,1.0,0),size=(.95,1.9),e=9)])
    L2=bake({k:D['rest'][k] for k in out},max(24,n//3),world=1.5,suns=[((.55,-.95,-.50),2.4,(1.,.93,.80),.25)]);L.update(L2)
    for k in hen:
        import paint;N=paint.normals(*D['rest'][k][:2]);L[k]=(.62+.30*N[:,1:2]+.14*N[:,:1])*np.array([[1.,.99,.97]])
    pickle.dump(L,open(WD+'light.pkl','wb'));print({k:v.mean(0).round(2).tolist() for k,v in L.items() if k in('skin','jacket','wallB','floor','table','yardwall','yardfloor','hearth','fronts')})
