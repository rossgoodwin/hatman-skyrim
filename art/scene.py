import os,sys;HM=os.environ.get("HATMAN_ROOT") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import bpy,numpy as np,sys,math
sys.path.insert(0,HM+'/art')
from parts import *
T=HM+'/art/tex/';low=np.load(A+'lowskin.npz') 
def parts_all():
    out={}
    for n in('head','teeth','handR','handL','torso'): out[n]=(low[n+'_P'],low[n+'_N'],low[n+'_U'],low[n+'_F'],'skin')
    for n,(fn,nu,nv,rc,cl) in SURF.items(): out[n]=(*tess(fn,nu,nv,rc,flip=False),'cloth')
    # make sure outward normals
    for n in('coat','cape','collar'):
        P,N,U,F,m=out[n]; c=P*[1,1,0]+[0,1,0]
        if (N*c).sum()<0: out[n]=(P,-N,U,F[:,::-1],m)
    for s,n in((1,'sleeveR'),(-1,'sleeveL')):
        P,N,U,F,m=out[n]; c=(P-[s*25,0,0])*[1,1,0]
        k=P[:,2]<80
        if (N*c)[k].sum()<0: out[n]=(P,-N,U,F[:,::-1],m)
    vs=np.concatenate([np.linspace(0,.40,14),np.linspace(.43,1,26)])
    P,N,U,F=tess(hat,56,0,vs=vs) if 0 else tess(hat,56,len(vs)-1,vs=vs); 
    if (N*(P-HATP))[:,2][P[:,2]>HB+12].sum()<0: N=-N;F=F[:,::-1]
    out['hat']=(P,N,U,F,'hat'); return out
def rigid(n): return {'hat':'HM Hat'}.get(n)
def tw(P): # teeth
    j=(P[:,2]<135.35).astype(float); return ['HM Head','HM Jaw'],np.stack([1-j,j],1)
def teeth_split(P,F):
    # rigid per tooth by connected component height
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    k=np.unique(np.round(P,3),axis=0,return_inverse=True)[1].ravel(); n=k.max()+1; e=k[F]; 
    c=connected_components(coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,2]])),(n,n)),False)[1][k]
    mz=np.bincount(c,P[:,2])/np.maximum(np.bincount(c),1); j=(mz[c]<135.35).astype(float); return ['HM Head','HM Jaw'],np.stack([1-j,j],1)
def get_weights(n,P,F):
    if n=='teeth': return teeth_split(P,F)
    if n=='hat': return ['HM Hat'],np.ones((len(P),1))
    return weights(n,P)
_m={}
def tmat(k,rough=.85,gain=1.0,cc=False):
    key=(k,gain)
    if key in _m: return _m[key]
    M=bpy.data.materials.new(k);M.use_nodes=True;t=M.node_tree;N=t.nodes;L=t.links;b=N['Principled BSDF']
    def im(f,nc=False):
        i=N.new('ShaderNodeTexImage');i.image=bpy.data.images.load(T+f,check_existing=True)
        if nc:i.image.colorspace_settings.name='Non-Color'
        i.image.alpha_mode='CHANNEL_PACKED';return i
    d=im(k+'_d.png');n=im(k+'_n.png',True)
    g=N.new('ShaderNodeMix');g.data_type='RGBA';g.blend_type='MULTIPLY';g.inputs[0].default_value=1;g.inputs[7].default_value=(gain,gain,gain,1);L.new(d.outputs[0],g.inputs[6]);L.new(g.outputs[2],b.inputs['Base Color'])
    sp=N.new('ShaderNodeSeparateColor');cb=N.new('ShaderNodeCombineColor');iv=N.new('ShaderNodeMath');iv.operation='SUBTRACT';iv.inputs[0].default_value=1
    L.new(n.outputs[0],sp.inputs[0]);L.new(sp.outputs[0],cb.inputs[0]);L.new(sp.outputs[1],iv.inputs[1]);L.new(iv.outputs[0],cb.inputs[1]);L.new(sp.outputs[2],cb.inputs[2])
    nm=N.new('ShaderNodeNormalMap');L.new(cb.outputs[0],nm.inputs[1]);L.new(nm.outputs[0],b.inputs['Normal'])
    b.inputs['Roughness'].default_value=rough
    if k=='cloth':
        a=N.new('ShaderNodeMath');a.operation='GREATER_THAN';a.inputs[1].default_value=.5;L.new(d.outputs[1],a.inputs[0]);L.new(a.outputs[0],b.inputs['Alpha'])
    if k=='potion':
        r=N.new('ShaderNodeMath');r.operation='SUBTRACT';r.inputs[0].default_value=.95;L.new(n.outputs[1],r.inputs[1]);L.new(r.outputs[0],b.inputs['Roughness'])
    _m[key]=M;return M
def emat(c,s):
    M=bpy.data.materials.new('e');M.use_nodes=True;N=M.node_tree.nodes;N.clear();e=N.new('ShaderNodeEmission');o=N.new('ShaderNodeOutputMaterial');e.inputs[0].default_value=(*c,1);e.inputs[1].default_value=s;M.node_tree.links.new(e.outputs[0],o.inputs[0]);return M
def addmesh(n,P,F,mat,U=None,N=None,X=None):
    m=bpy.data.meshes.new(n);m.from_pydata((P@X[:3,:3].T+X[:3,3] if X is not None else P).tolist(),[],F.tolist());m.shade_smooth()
    if U is not None:
        l=m.uv_layers.new();u=U[F.ravel()].copy();u[:,1]=1-u[:,1];l.data.foreach_set('uv',u.astype(np.float32).ravel())
    if N is not None: m.normals_split_custom_set_from_vertices((N@X[:3,:3].T if X is not None else N).tolist())
    m.materials.append(mat);o=bpy.data.objects.new(n,m);bpy.context.collection.objects.link(o);return o
EYES=[np.array([s*2.75,6.9,143.2]) for s in(1,-1)]
def sphere(c,r,n=10):
    u,v=np.meshgrid(np.linspace(0,TAU,n+1),np.linspace(0,np.pi,n//2+2),indexing='ij');P=np.stack([np.cos(u)*np.sin(v),np.sin(u)*np.sin(v),np.cos(v)],-1).reshape(-1,3)
    k=n//2+2;i=np.arange((n+1)*k).reshape(n+1,k);a,b,c2,d=i[:-1,:-1].ravel(),i[1:,:-1].ravel(),i[1:,1:].ravel(),i[:-1,1:].ravel();F=np.concatenate([np.stack([a,c2,b],1),np.stack([a,d,c2],1)])
    return P*r+c,P,F
def hatman(kind='idle',t=0,loc=(0,0,0),yaw=0,gain=1.0,eye=30,TT=None,scale=1):
    """yaw 0 faces +Y"""
    pa=parts_all();G=world(pose(t,kind,ANIM[kind][0]));X=np.eye(4);X[:3,:3]=R('z',yaw)*scale;X[:3,3]=loc
    for n,(P,N,U,F,m) in pa.items():
        nm,M=get_weights(n,P,F);addmesh(n,skin(P,nm,M,G),F,tmat(m,.8 if m!='skin' else .5,gain),U,skin(N,nm,M,G,True),X)
    for e in EYES:
        P,N,F=sphere(e,.42);r,tt=G['HM Head'];addmesh('eye',(P-B['HM Head'][1])@r.T+tt,F,emat((1,.97,.9),eye),X=X)
def cam(loc,tgt,lens=50,dof=None):
    c=bpy.data.cameras.new('c');c.lens=lens;c.clip_end=9999;o=bpy.data.objects.new('c',c);o.location=loc
    import mathutils;o.rotation_euler=(mathutils.Vector(tgt)-mathutils.Vector(loc)).to_track_quat('-Z','Y').to_euler();bpy.context.collection.objects.link(o);bpy.context.scene.camera=o
    if dof:c.dof.use_dof=True;c.dof.focus_distance=dof[0];c.dof.aperture_fstop=dof[1]
def light(kind,loc,tgt,e,size,col=(1,1,1),spread=None):
    import mathutils
    L=bpy.data.lights.new('l',kind);L.energy=e;L.color=col
    if kind=='AREA':L.size=size
    elif kind!='SUN':L.shadow_soft_size=size
    if spread:L.spread=spread
    o=bpy.data.objects.new('l',L);o.location=loc;o.rotation_euler=(mathutils.Vector(tgt)-mathutils.Vector(loc)).to_track_quat('-Z','Y').to_euler();bpy.context.collection.objects.link(o);return L
def start(w,h,s,world=(.02,.02,.025),view='AgX',exp=0):
    bpy.ops.wm.read_factory_settings(use_empty=True);_m.clear();sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=s;sc.cycles.use_denoising=True;sc.world=bpy.data.worlds.new('w');sc.world.use_nodes=True
    bg=sc.world.node_tree.nodes.get('Background') or sc.world.node_tree.nodes.new('ShaderNodeBackground');bg.inputs[0].default_value=(*world,1);sc.render.resolution_x=w;sc.render.resolution_y=h;sc.view_settings.view_transform=view;sc.view_settings.exposure=exp;sc.cycles.max_bounces=5;sc.cycles.transparent_max_bounces=12
def shoot(f): bpy.context.scene.render.filepath=HM+'/art/render/'+f;bpy.ops.render.render(write_still=True)
