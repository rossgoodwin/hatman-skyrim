import os,sys;HM=os.environ.get("HATMAN_ROOT") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys;from scene import *;from readnif import *
M=HM+'/mod/meshes/hatman/'
def wood(c1,c2,sc=(1,.06,1),rough=.7,bump=.5):
    m=bpy.data.materials.new('w');m.use_nodes=True;t=m.node_tree;N=t.nodes;L=t.links;b=N['Principled BSDF'];tc=N.new('ShaderNodeTexCoord');mp=N.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=sc;L.new(tc.outputs['Object'],mp.inputs['Vector']);n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=.6;n.inputs['Detail'].default_value=9;n.inputs['Distortion'].default_value=.6;L.new(mp.outputs[0],n.inputs['Vector']);r=N.new('ShaderNodeValToRGB');r.color_ramp.elements[0].color=(*c1,1);r.color_ramp.elements[1].color=(*c2,1);r.color_ramp.elements[0].position=.32;r.color_ramp.elements[1].position=.68;L.new(n.outputs[0],r.inputs[0]);L.new(r.outputs[0],b.inputs['Base Color']);b.inputs['Roughness'].default_value=rough;bp=N.new('ShaderNodeBump');bp.inputs['Strength'].default_value=bump;bp.inputs['Distance'].default_value=.8;L.new(n.outputs[0],bp.inputs['Height']);L.new(bp.outputs[0],b.inputs['Normal']);return m
def box(lo,hi,m,bev=.6,rot=0):
    lo,hi=np.array(lo,float),np.array(hi,float);bpy.ops.mesh.primitive_cube_add(size=1,location=(lo+hi)/2,rotation=(0,0,rot));o=bpy.context.object;o.scale=hi-lo;bpy.ops.object.transform_apply(location=False,rotation=False);o.data.materials.append(m)
    if bev: q=o.modifiers.new('b','BEVEL');q.width=bev;q.segments=2
    return o
def fxmat(img,col,s,add=False,vc=None):
    m=bpy.data.materials.new('fx');m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links;N.clear();o=N.new('ShaderNodeOutputMaterial');t=N.new('ShaderNodeBsdfTransparent');i=N.new('ShaderNodeTexImage');i.image=bpy.data.images.load(T+img,check_existing=True);a=N.new('ShaderNodeVertexColor');a.layer_name='C';mu=N.new('ShaderNodeMath');mu.operation='MULTIPLY';L.new(i.outputs[1],mu.inputs[0]);L.new(a.outputs[1],mu.inputs[1]);e=N.new('ShaderNodeEmission');e.inputs[0].default_value=(*col,1)
    if add: k=N.new('ShaderNodeMath');k.operation='MULTIPLY';k.inputs[1].default_value=s;L.new(mu.outputs[0],k.inputs[0]);L.new(k.outputs[0],e.inputs[1]);x=N.new('ShaderNodeAddShader');L.new(t.outputs[0],x.inputs[0]);L.new(e.outputs[0],x.inputs[1])
    else: e.inputs[1].default_value=s;x=N.new('ShaderNodeMixShader');L.new(mu.outputs[0],x.inputs[0]);L.new(t.outputs[0],x.inputs[1]);L.new(e.outputs[0],x.inputs[2])
    L.new(x.outputs[0],o.inputs[0]);return m
def put(f,t,loc=(0,0,0),yaw=0,gain=1,smoke=True,eye=22):
    nd,ky,sh=load(M+f+'.nif');raw={s['name']:s for s in sh};X=np.eye(4);X[:3,:3]=R('z',yaw);X[:3,3]=loc
    for n,P,Nn,U,F,tx in pose_nif(nd,ky,sh,t):
        if n in('HM Flesh','HM Coat','HM Hat Felt'):
            k={'HM Flesh':'skin','HM Coat':'cloth','HM Hat Felt':'hat'}[n];addmesh(n,P,F,tmat(k,.5 if k=='skin' else .8,gain),U,Nn,X)
        elif n=='HM Eyes': addmesh(n,P,F,emat((1,.96,.88),eye),X=X)
        else:
            if 'Smoke' in n and not smoke:continue
            o=addmesh(n,P,F,fxmat('glow.png',(1,.95,.86),eye*.12,True) if n=='HM Eyeshine' else fxmat('smoke.png',(.012,.012,.015),1),U,None,X)
            z=raw[n]['V'][:,2];a=np.full(len(P),.6)
            if 'Smoke' in n: v=(z-z.min())/(z.max()-z.min());a=np.sin(np.pi*v)**1.3*(.42 if n.endswith('C') else .9)
            else: a=np.repeat([.95,.3,.95,.3],4)
            c=o.data.color_attributes.new('C','FLOAT_COLOR','POINT');c.data.foreach_set('color',np.stack([a*0+1,a*0+1,a*0+1,a],1).astype(np.float32).ravel());o.visible_shadow=False
def room():
    pl=wood((.028,.017,.011),(.10,.062,.038));dk=wood((.016,.010,.007),(.055,.034,.022));wl=wood((.05,.045,.04),(.13,.12,.105),(.12,.12,.12),.9,.8);r=np.random.default_rng(1)
    for i in range(17): box((-170+i*20,-150,-3),(-170.6+20+i*20,190,r.uniform(-.4,.3)),pl)
    box((-175,-156,0),(-60,-150,230),wl,0);box((60-20,-156,0),(175,-150,230),wl,0);box((-60,-156,0),(40,-150,70),wl,0);box((-60,-156,168),(40,-150,230),wl,0)
    box((-176,-150,0),(-170,190,230),wl,0);box((170,-150,0),(176,190,230),wl,0);box((-176,-156,226),(176,190,232),dk,0)
    for x in(-168,-64,40,160): box((x,-150,0),(x+9,-141,228),dk)
    for y in(-120,-40,50): box((-172,y,212),(172,y+12,227),dk)
    box((-62,-152,66),(43,-140,72),dk);box((-62,-152,166),(43,-144,172),dk);box((-12,-151,70),(-8,-147,168),dk);box((-60,-151,117),(40,-147,121),dk)
def bed(ox,oy):
    dk=wood((.02,.012,.008),(.075,.045,.028));sh=wood((.20,.18,.15),(.34,.31,.27),(.5,.5,.5),.95,.25);fur=wood((.035,.024,.017),(.14,.10,.07),(1.6,.35,1.6),1,1.6)
    for x in(0,70):
        for y,h in((0,34),(142,56)):box((ox+x-4,oy+y-4,0),(ox+x+4,oy+y+4,h),dk)
    box((ox,oy-3,16),(ox+70,oy+2,30),dk);box((ox,oy+140,16),(ox+70,oy+145,52),dk);box((ox-2,oy,14),(ox+2,oy+142,24),dk);box((ox+68,oy,14),(ox+72,oy+142,24),dk);box((ox+3,oy+3,18),(ox+67,oy+139,29),sh,3)
    n=90;u,v=np.meshgrid(np.linspace(0,1,n),np.linspace(0,1,n),indexing='ij');X=-5+u*80;Y=2+v*104;bd=np.exp(-((X-35-6*np.sin(v*3))/12)**2)*(6+4*np.cos((v-.95)*5))*sstep(0,.12,v);Z=30+bd+1.3*noise([X*.13,Y*.09,X*0+.5],1)+.5*noise([X*.4,Y*.3,X*0+3.5],1)-14*np.maximum(np.abs(X-35)-36,0)*.35-7*sstep(.06,0,v);i=np.arange(n*n).reshape(n,n);a,b,c,d=i[:-1,:-1].ravel(),i[1:,:-1].ravel(),i[1:,1:].ravel(),i[:-1,1:].ravel()
    addmesh('fur',np.stack([X+ox,Y+oy,Z],-1).reshape(-1,3),np.concatenate([np.stack([a,b,c],1),np.stack([a,c,d],1)]),fur)
    box((ox+14,oy+112,30),(ox+56,oy+136,38),sh,3.5)
def bottles(L,f='curecommondisease',tex='potion'):
    nd,ky,sh=load(M+f+'.nif')
    for x,y,z,yaw,tip in L:
        X=np.eye(4);X[:3,:3]=R('z',yaw)@R('x',tip);X[:3,3]=np.array((x,y,z))+X[:3,:3]@np.array([0,0,6.81])
        for s in sh: addmesh('b',s['V'][:,:3],s['F'],tmat(tex,.3),s['V'][:,6:8],s['V'][:,3:6],X)
which=sys.argv[1:] if __name__=='__main__' else []
if 'bed' in which:   # the sleeper's view: he is at the foot of the bed, moon behind him
    start(1600,900,110,(.010,.012,.018),exp=.5);room();bed(-20,30)
    put('hatman_watch',10.0,(-6,-66,0),0,1.0);bottles([(70,70,0,2.6,0),(80,62,0,3.4,0),(66,56,4,1.0,1.57),(88,78,0,3.0,0),(79,44,4,2.2,1.57)])
    light('AREA',(-10,-260,190),(0,60,30),2.6e6,70,(.55,.70,1));light('AREA',(150,150,120),(20,20,40),1.3e5,30,(1,.52,.22));light('AREA',(-150,-20,200),(0,-60,120),9e4,60,(.5,.62,1))
    cam((30,196,82),(2,-40,72),27);shoot('hero_bed.png')
if 'loom' in which:
    start(1200,1200,110,(.006,.007,.010),exp=.4);put('hatman_loom',1.2,(0,0,0),0,1.25)
    light('AREA',(26,150,70),(0,40,118),1.7e5,18,(1,.66,.40));light('AREA',(-120,-120,210),(0,10,120),9e5,50,(.5,.68,1));light('AREA',(140,-80,150),(0,20,110),5e5,40,(.5,.68,1))
    cam((-8,168,102),(-1,40,121),40);shoot('hero_loom.png')
if 'sheet' in which:
    start(1600,1000,64,(.02,.022,.026),exp=.2)
    for i,(f,t,y) in enumerate([('hatman_watch',0,0),('hatman_watch',10,2.4),('hatman_reach',1,.35),('hatman_loom',1,-.6)]): put(f,t,((1.5-i)*112,0,0),y,2.0,smoke=False)
    box((-900,-900,-2),(900,900,-1),wood((.03,.03,.033),(.05,.05,.055),(.1,.1,.1),.8,.1),0);light('AREA',(160,420,300),(0,0,80),3.6e6,130,(1,.93,.85));light('AREA',(-340,-260,300),(0,0,90),5e6,120,(.6,.75,1));light('AREA',(340,-260,240),(0,0,90),3e6,120,(.6,.75,1))
    cam((0,640,120),(0,0,80),46);shoot('sheet.png')
if 'potion' in which:
    start(1200,900,96,(.012,.013,.017),exp=.3);t=wood((.03,.018,.011),(.12,.07,.04),(.5,2,.5),.6,.4);box((-90,-60,-4),(90,60,0),t,.5)
    bottles([(0,-6,0,.12,0),(-11,5,0,-.35,0),(12.5,6,0,.5,0),(-22,13,0,.9,0),(3,17,0,-.2,0),(-17,-13,3.72,1.25,1.5708)]);light('AREA',(-50,-50,60),(0,0,5),6e4,16,(1,.72,.45));light('AREA',(60,30,50),(0,0,6),5e4,20,(.55,.7,1));light('AREA',(0,70,30),(0,0,6),4e4,20,(1,.5,.55))
    put('hatman_watch',10,(-40,210,-70),math.pi,1.2,smoke=False,eye=60);light('AREA',(-40,330,90),(-40,210,50),1.2e6,60,(.4,.55,.9));cam((3,-46,17),(-3,4,6.5),42,(50,1.8));shoot('potion.png')
