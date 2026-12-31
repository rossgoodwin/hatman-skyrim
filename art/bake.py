import os,sys;HM=os.environ.get("HATMAN_ROOT") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import bpy,numpy as np,sys
sys.path.insert(0,HM+'/art')
d=np.load(HM+'/art/sculpt.npz');bpy.ops.wm.read_factory_settings(use_empty=True)
C=bpy.context.collection
def mk(n,v,f):
    m=bpy.data.meshes.new(n);m.from_pydata(v.tolist(),[],f.tolist());m.shade_smooth();o=bpy.data.objects.new(n,m);C.objects.link(o);return o
def mat(kind):
    M=bpy.data.materials.new(kind);M.use_nodes=True;t=M.node_tree;N=t.nodes;L=t.links;b=N['Principled BSDF'];tc=N.new('ShaderNodeTexCoord')
    def noise(s,det=6,st=(1,1,1)):
        mp=N.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=st;L.new(tc.outputs['Object'],mp.inputs['Vector']);n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=s;n.inputs['Detail'].default_value=det;L.new(mp.outputs['Vector'],n.inputs['Vector']);return n.outputs[0]
    def ramp(f,stops):
        r=N.new('ShaderNodeValToRGB');L.new(f,r.inputs[0]);e=r.color_ramp.elements
        while len(e)<len(stops): e.new(.5)
        for x,(p,c) in zip(e,stops): x.position=p;x.color=(*c,1)
        return r.outputs[0]
    if kind=='teeth':
        L.new(ramp(noise(1.3,5,(1,1,.35)),[(.3,(.05,.03,.015)),(.5,(.26,.20,.11)),(.75,(.40,.34,.22))]),b.inputs['Base Color']);h=noise(6,4,(1,1,.2));st=.15
    else:
        L.new(ramp(noise(.42,8),[(.28,(.022,.020,.022)),(.48,(.066,.060,.060)),(.62,(.105,.095,.090)),(.8,(.05,.036,.038))]),b.inputs['Base Color'])
        a=noise(2.2,8,(1,1,2.2));v=N.new('ShaderNodeTexVoronoi');v.inputs['Scale'].default_value=2.6;v.feature='DISTANCE_TO_EDGE';L.new(tc.outputs['Object'],v.inputs['Vector'])
        cr=ramp(v.outputs[0],[(0,(0,0,0)),(.10,(1,1,1))]);mx=N.new('ShaderNodeMath');mx.operation='MULTIPLY_ADD';L.new(cr,mx.inputs[0]);mx.inputs[1].default_value=.35;L.new(a,mx.inputs[2]);h=mx.outputs[0];st=.45
    bp=N.new('ShaderNodeBump');bp.inputs['Strength'].default_value=st;bp.inputs['Distance'].default_value=.35;L.new(h,bp.inputs['Height']);L.new(bp.outputs[0],b.inputs['Normal']);return M
ms,mt=mat('skin'),mat('teeth')
tgt=dict(head=7500,teeth=3400,handR=4200,handL=4200,torso=4200); hi=[];lo=[]
for n,k in tgt.items():
    h=mk(n+'_hi',d[n+'_v'],d[n+'_f']);h.data.materials.append(mt if n=='teeth' else ms);hi.append(h)
    l=h.copy();l.data=h.data.copy();l.name=n;C.objects.link(l);l.data.materials.clear();m=l.modifiers.new('d','DECIMATE');m.ratio=k/len(d[n+'_f']);lo.append(l)
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
for l in lo: me=bpy.data.meshes.new_from_object(l.evaluated_get(dg));l.modifiers.clear();l.data=me;me.shade_smooth()
def sel(os,act):
    bpy.ops.object.select_all(action='DESELECT')
    for o in os:o.select_set(True)
    bpy.context.view_layer.objects.active=act
sel(lo,lo[0]);bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=1.15,island_margin=.003,area_weight=.3)
# the face is what people see up close: give it more texels before packing
import bmesh
bpy.ops.object.mode_set(mode='OBJECT')
for l in lo:
    s={'head':1.7,'teeth':1.5,'handR':1.0,'handL':1.0,'torso':.6}[l.name];u=l.data.uv_layers.active.data
    a=np.empty(len(u)*2,np.float32);u.foreach_get('uv',a);a*=s;u.foreach_set('uv',a)
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.select_all(action='SELECT');bpy.ops.uv.pack_islands(margin=.003,rotate=True);bpy.ops.object.mode_set(mode='OBJECT')
sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=1;sc.world=bpy.data.worlds.new('w')
S=2048;IM={k:bpy.data.images.new(k,S,S,alpha=False,float_buffer=False) for k in('col','nrm','ao')}
IM['nrm'].colorspace_settings.name='Non-Color';IM['ao'].colorspace_settings.name='Non-Color'
M=bpy.data.materials.new('low');M.use_nodes=True;T=M.node_tree.nodes.new('ShaderNodeTexImage')
for l in lo:l.data.materials.append(M)
M.node_tree.nodes.active=T
bk=sc.render.bake;bk.use_selected_to_active=True;bk.cage_extrusion=.35;bk.max_ray_distance=.8;bk.margin=6;bk.normal_g='NEG_Y'
for key,ty in(('col','DIFFUSE'),('nrm','NORMAL'),('ao','AO')):
    T.image=IM[key];sc.cycles.samples=24 if key=='ao' else 1;bk.use_clear=False
    if ty=='DIFFUSE': bk.use_pass_direct=False;bk.use_pass_indirect=False;bk.use_pass_color=True
    for h,l in zip(hi,lo): sel([h,l],l);bpy.ops.object.bake(type=ty)
    IM[key].filepath_raw=HM+f'/art/tex/skin_{key}.png';IM[key].file_format='PNG';IM[key].save()
out={}
for l in lo:
    me=l.data;me.calc_loop_triangles();uv=np.empty(len(me.loops)*2,np.float32);me.uv_layers.active.data.foreach_get('uv',uv);uv=uv.reshape(-1,2)
    li=np.array([t.loops for t in me.loop_triangles]);vi=np.array([x.vertex_index for x in me.loops]);co=np.array([v.co for v in me.vertices]);no=np.array([v.normal for v in me.vertices])
    key=np.concatenate([vi[:,None],np.round(uv*8192).astype(int)],1);u,ix,inv=np.unique(key,axis=0,return_index=True,return_inverse=True);inv=inv.ravel()
    out[l.name+'_P']=co[vi[ix]];out[l.name+'_N']=no[vi[ix]];U=uv[ix].copy();U[:,1]=1-U[:,1];out[l.name+'_U']=U;out[l.name+'_F']=inv[li];print(l.name,len(ix),len(li))
np.savez(HM+'/art/lowskin.npz',**out)
