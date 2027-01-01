"""Pictures in one plain clay colour, with Blender as a Python module.  y up in, z up in Blender"""
import bpy,numpy as np,math,os,sys
from mathutils import Vector,Matrix
import geo
def reset(samples=12,bounces=2):
    bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.engine='CYCLES';c=s.cycles;c.device='CPU';c.samples=samples;c.use_denoising=True;c.max_bounces=bounces;c.diffuse_bounces=bounces;s.view_settings.view_transform='Standard';s.render.image_settings.file_format='PNG';s.render.use_persistent_data=True
    w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.55,.58,.62,1);w.node_tree.nodes['Background'].inputs[1].default_value=.55
    return s
def mat(name,col,rough=.75,vcol=None):
    m=bpy.data.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*col,1);b.inputs['Roughness'].default_value=rough
    try:b.inputs['Specular IOR Level'].default_value=.25
    except Exception:pass
    if vcol:
        n=m.node_tree.nodes.new('ShaderNodeVertexColor');n.layer_name=vcol;m.node_tree.links.new(n.outputs[0],b.inputs['Base Color'])
    return m
Z=lambda V:np.c_[V[:,0],-V[:,2],V[:,1]]
def mesh(name,V,F,m=None,smooth=True,sub=0):
    me=bpy.data.meshes.new(name);me.from_pydata(Z(np.asarray(V,float)).tolist(),[],[list(map(int,f)) for f in F]);me.update()
    if smooth:me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    o=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(o)
    if m:me.materials.append(m)
    if sub:x=o.modifiers.new('s','SUBSURF');x.levels=x.render_levels=sub
    return o
def sun(d,e,col=(1,1,1),ang=.2):
    l=bpy.data.lights.new('sun','SUN');l.energy=e;l.color=col;l.angle=ang;o=bpy.data.objects.new('sun',l);bpy.context.scene.collection.objects.link(o);d=Vector((d[0],-d[2],d[1]));o.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler();return o
def cam(pos,look,fov=30,name='cam'):
    c=bpy.data.cameras.new(name);o=bpy.data.objects.new(name,c);bpy.context.scene.collection.objects.link(o);p=Vector((pos[0],-pos[2],pos[1]));l=Vector((look[0],-look[2],look[1]));o.location=p;o.rotation_euler=(l-p).to_track_quat('-Z','Y').to_euler();c.sensor_fit='VERTICAL';c.angle=math.radians(fov);c.clip_start=.01;return o
def spot(w=None):
    """the painter's own lens; the picture is exactly the painting"""
    c=bpy.data.cameras.new('spot');o=bpy.data.objects.new('spot',c);bpy.context.scene.collection.objects.link(o);o.location=(0,0,geo.E);o.rotation_euler=(math.pi/2,0,0);c.sensor_fit='VERTICAL';c.sensor_height=36;c.lens=geo.F*36/geo.H;c.shift_x=(geo.W/2-geo.CX)/geo.H;c.shift_y=-(geo.H/2-geo.HZ)/geo.H;c.clip_start=.01;return o
def shot(o,f,w,h,border=None):
    """border: x0,y0,x1,y1 in parts of the picture, y down"""
    s=bpy.context.scene;s.camera=o;s.render.resolution_x=w;s.render.resolution_y=h;s.render.resolution_percentage=100;s.render.filepath=os.path.abspath(f)
    s.render.use_border=bool(border);s.render.use_crop_to_border=bool(border)
    if border:s.render.border_min_x,s.render.border_max_x=border[0],border[2];s.render.border_min_y,s.render.border_max_y=1-border[3],1-border[1]
    bpy.ops.render.render(write_still=True)
def around(c,dist,n=8,el=.06,w=420,h=640,fov=30,out='/tmp/r.png',a0=0,cols=4,angles=None):
    from PIL import Image
    L=[]
    for i in range(n) if angles is None else range(len(angles)):
        a,e=(a0+i*2*math.pi/n,el) if angles is None else angles[i]
        p=[c[0]+dist*math.sin(a)*math.cos(e),c[1]+dist*math.sin(e),c[2]+dist*math.cos(a)*math.cos(e)];o=cam(p,c,fov);f=f'/tmp/_r{i}.png';shot(o,f,w,h);L.append(Image.open(f).convert('RGB'))
    r=(len(L)+cols-1)//cols;M=Image.new('RGB',(w*cols,h*r));[M.paste(im,(w*(i%cols),h*(i//cols))) for i,im in enumerate(L)];M.save(out,quality=92);return M
