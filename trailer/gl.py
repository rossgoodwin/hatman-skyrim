"""Offscreen renderer for the mod's own files: room NIFs, the plugin's light placements, the rigged Hat Man. Software OpenGL."""
import os,sys,pickle,math;R0=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));os.environ['HATMAN_ROOT']=R0;sys.path[:0]=[R0+'/art']
import numpy as np,moderngl
from PIL import Image,ImageDraw,ImageFont
import readnif;from readnif import load as nload,pose_nif;_load=nload
readnif.HM=R0
M=R0+'/mod/meshes/hatman/';T=R0+'/art/tex/'
W,H=1080,1920;SW,SH=1620,2880
ctx=moderngl.create_context(standalone=True,backend='egl')
D=pickle.load(open(R0+'/build/dungeon_ao.pkl','rb'))
COL=dict(warm=(1,.60,.27),pink=(1,.17,.38),cold=(.36,.52,1.))
VS='''#version 330
in vec3 p;in vec3 n;in vec2 u;in vec2 c;uniform mat4 VP;uniform mat4 X;out vec3 wp;out vec3 wn;out vec2 uv;out vec2 vc;
void main(){vec4 w=X*vec4(p,1);wp=w.xyz;wn=mat3(X)*n;uv=u;vc=c;gl_Position=VP*w;}'''
FS='''#version 330
in vec3 wp;in vec3 wn;in vec2 uv;in vec2 vc;out vec4 o;
uniform sampler2D dt;uniform sampler2D nt;uniform samplerCube S0;uniform samplerCube S1;uniform samplerCube S2;uniform samplerCube S3;
uniform vec3 eye;uniform vec3 lp[6];uniform vec3 lc[6];uniform float lr[6];uniform int ln;uniform vec3 amb;uniform vec3 em;uniform float gloss;uniform float spec;uniform int atest;uniform float time;uniform int liquid;uniform vec3 fogc;uniform float fogd;uniform float cand;uniform float gain;
float sh(int i,vec3 d,float r){float z=length(d);vec3 q=d/z;float b=1.6+z*.012;float s=0;vec3 a=normalize(cross(q,vec3(.31,.52,.79)));vec3 e=cross(q,a);
 for(int k=0;k<4;k++){vec3 j=d+(k<2?a*(k==0?1.:-1.):e*(k==2?1.:-1.))*z*.006;float m=i==0?texture(S0,j).r:i==1?texture(S1,j).r:i==2?texture(S2,j).r:texture(S3,j).r;s+=(m*r*3.<z-b)?0.:.25;}return s;}
void main(){
 vec2 U=uv;vec4 d=texture(dt,U);if(atest==1&&d.a<.43)discard;vec3 al=pow(d.rgb,vec3(2.2))*gain;
 vec3 N=normalize(wn);vec3 V=normalize(eye-wp);if(atest==1&&dot(N,V)<0)N=-N;
 vec4 nm=texture(nt,U);vec3 t=nm.xyz*2-1;
 if(liquid==1){vec2 a=wp.xy*.011;float f=time*.13;if(abs(N.z)<.5)a=vec2(wp.y*.02,wp.z*.008+time*.5);vec3 q=texture(nt,a+vec2(f,f*.4)).xyz*2-1;vec3 r=texture(nt,a*1.7-vec2(f*.5,f)).xyz*2-1;t=normalize(vec3(q.xy+r.xy,1.1));nm.a=1.;}
 vec3 dp1=dFdx(wp),dp2=dFdy(wp);vec2 d1=dFdx(U),d2=dFdy(U);vec3 p2=cross(dp2,N),p1=cross(N,dp1);vec3 Tn=p2*d1.x+p1*d2.x,Bn=p2*d1.y+p1*d2.y;float im=inversesqrt(max(max(dot(Tn,Tn),dot(Bn,Bn)),1e-12));
 N=normalize(Tn*im*t.x+Bn*im*t.y+N*max(t.z,.2));
 float ao=vc.x;vec3 c=al*amb*ao;vec3 sp=vec3(0);
 for(int i=0;i<ln;i++){vec3 L=lp[i]-wp;float z=length(L);if(z>lr[i]*1.6)continue;L/=z;float f=clamp(1.-z*z/(lr[i]*lr[i]*2.56),0.,1.);f=f*f/(1.+z*z/(lr[i]*lr[i]*.16));float s=i<4?sh(i,wp-lp[i],lr[i]):1.;vec3 h=normalize(L+V);
  c+=al*lc[i]*f*max(dot(N,L),0.)*s*mix(.45,1.,ao);sp+=lc[i]*f*s*pow(max(dot(N,h),0.),gloss)*spec*nm.a;}
 c+=al*vec3(1,.50,.18)*vc.y*cand;c+=sp*mix(.3,1.,ao)+em*(liquid==1?(.55+.45*pow(1.-max(dot(N,V),0.),2.)):1.);
 float fz=1.-exp(-length(eye-wp)*fogd);c=mix(c,fogc,fz);o=vec4(c,1);}'''
prog=ctx.program(vertex_shader=VS,fragment_shader=FS)
dprog=ctx.program(vertex_shader='''#version 330
in vec3 p;in vec2 u;uniform mat4 VP;uniform mat4 X;out vec3 w;out vec2 uv;void main(){vec4 q=X*vec4(p,1);w=q.xyz;uv=u;gl_Position=VP*q;}''',fragment_shader='''#version 330
in vec3 w;in vec2 uv;uniform vec3 L;uniform float r;uniform sampler2D dt;uniform int atest;out float o;void main(){if(atest==1&&texture(dt,uv).a<.43)discard;o=length(w-L)/(r*3.);}''')
sprog=ctx.program(vertex_shader='''#version 330
in vec3 p;in vec2 u;in vec4 c;uniform mat4 VP;out vec2 uv;out vec4 k;out float z;void main(){gl_Position=VP*vec4(p,1);uv=u;k=c;z=gl_Position.w;}''',fragment_shader='''#version 330
in vec2 uv;in vec4 k;in float z;uniform sampler2D dt;uniform float fogd;out vec4 o;uniform int add;void main(){vec4 d=texture(dt,uv);float f=exp(-z*fogd);if(add==1)o=vec4(pow(d.rgb,vec3(2.2))*k.rgb*d.a*k.a*f,0);else o=vec4(k.rgb,d.a*k.a);}''')
Q=ctx.buffer(np.array([-1,-1,1,-1,-1,1,1,1],'f4').tobytes());PV='#version 330\nin vec2 p;out vec2 u;void main(){u=p*.5+.5;gl_Position=vec4(p,0,1);}'
blurp=ctx.program(vertex_shader=PV,fragment_shader='#version 330\nin vec2 u;uniform sampler2D s;uniform vec2 d;uniform float th;out vec4 o;void main(){vec3 c=vec3(0);float w=0;for(int i=-6;i<=6;i++){float g=exp(-i*i/14.);vec3 q=texture(s,u+d*i).rgb;c+=(th>0?max(q-th,0.)*1.:q)*g;w+=g;}o=vec4(min(c/w,vec3(8)),1);}')
post=ctx.program(vertex_shader=PV,fragment_shader='''#version 330
in vec2 u;uniform sampler2D s;uniform sampler2D b1;uniform sampler2D b2;uniform sampler2D tx;uniform float ex;uniform float seed;uniform float ab;uniform float fade;uniform float sat;uniform sampler2D dp;uniform mat4 RP;uniform float shut;out vec4 o;
float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233))+seed)*43758.5453);}
void main(){vec2 q=u-.5;vec2 k=q*dot(q,q)*ab;float z=texture(dp,u).r;vec4 pp=RP*vec4(vec3(u,z)*2-1,1);vec2 v=(u-(pp.xy/pp.w*.5+.5))*shut;v*=min(1.,.045/max(length(v),1e-5));if(z>.99999)v=vec2(0);vec3 c=vec3(0);float jt=h(gl_FragCoord.xy)-.5;
 for(int i=0;i<9;i++){vec2 w=u+v*((float(i)+jt)/8.-.5);c+=min(vec3(texture(s,w+k).r,texture(s,w).g,texture(s,w-k).b),vec3(12))/9.;}c+=texture(b1,u).rgb*.55+texture(b2,u).rgb*.5;c*=ex*(1.-dot(q*vec2(1.15,.85),q*vec2(1.15,.85))*1.5);
 float l=dot(c,vec3(.3,.59,.11));c=max(mix(vec3(l),c,sat),0.);c=(c*(2.51*c+.03))/(c*(2.43*c+.59)+.14);c=pow(clamp(c,0.,1.),vec3(1/2.2));c+=(h(gl_FragCoord.xy)-.5)*.035;c*=fade;vec4 t=texture(tx,vec2(u.x,1.-u.y));o=vec4(mix(c,t.rgb,t.a),1);}''')
def tgt(w,h,f='f2',depth=False,samples=0):
    t=ctx.texture((w,h),4,dtype=f);t.repeat_x=t.repeat_y=False;return t,ctx.framebuffer([t],ctx.depth_texture((w,h)) if depth else None)
HT,HF=tgt(SW,SH,depth=True);DP=HF.depth_attachment;DP.compare_func='';DP.filter=(moderngl.NEAREST,moderngl.NEAREST);PREV=[None];A1,AF1=tgt(W//4,H//4);A2,AF2=tgt(W//4,H//4);C1,CF1=tgt(W//16,H//16);C2,CF2=tgt(W//16,H//16);OT=ctx.texture((W,H),3);OF=ctx.framebuffer([OT]);TX=ctx.texture((W,H),4)
qb=ctx.vertex_array(blurp,[(Q,'2f','p')]);qp=ctx.vertex_array(post,[(Q,'2f','p')])
_t={}
def tex(n,srgb=False):
    if n not in _t:
        im=Image.open(T+n).convert('RGBA');t=ctx.texture(im.size,4,im.tobytes());t.build_mipmaps();t.filter=(moderngl.LINEAR_MIPMAP_LINEAR,moderngl.LINEAR);t.anisotropy=4;_t[n]=t
    return _t[n]
MT=dict(stone=(45,.30),floor=(55,.42),wood=(35,.22),brass=(60,1.0),syrup=(170,2.6),linen=(10,.05),wax=(40,.3),blackdoor=(60,.4),syrupbottle=(80,1.1),hat=(16,.16),skin=(38,.30),cloth=(14,.14),potion=(80,1.2),note=(20,.05))
EM=dict(syrup=(.52,.028,.115),syrupbottle=(.030,.004,.009),wax=(.11,.055,.018),potion=(.012,.002,.004))
class Mesh:
    def __init__(s,mat,P,N,U,F,C=None,dyn=False):
        s.mat=mat;s.n=len(P);s.X=np.eye(4,dtype='f4');s.lo,s.hi=P.min(0),P.max(0);C=np.stack([np.ones(len(P)),np.zeros(len(P))],1) if C is None else C;s.vb=ctx.buffer(np.concatenate([P,N],1).astype('f4').tobytes(),dynamic=dyn);s.ub=ctx.buffer(np.concatenate([U,C],1).astype('f4').tobytes());s.ib=ctx.buffer(F.astype('i4').tobytes())
        s.va=ctx.vertex_array(prog,[(s.vb,'3f 3f','p','n'),(s.ub,'2f 2f','u','c')],s.ib);s.vd=ctx.vertex_array(dprog,[(s.vb,'3f 12x','p'),(s.ub,'2f 8x','u')],s.ib)
    def upd(s,P,N):s.vb.write(np.concatenate([P,N],1).astype('f4').tobytes());s.lo,s.hi=P.min(0),P.max(0)
def flames():return np.array([q['p'] for q in D['refs'] if q['base']=='HatMan_Flame'])
FL=flames()
def candle(P,N):
    v=np.zeros(len(P));
    for f in FL:
        k=np.nonzero((np.abs(P-f)<130).all(1))[0]
        if len(k):d=f+[0,0,4]-P[k];r=np.linalg.norm(d,axis=1);v[k]+=np.clip((N[k]*d).sum(1)/r,0,1)*.0+np.clip((N[k]*d).sum(1)/np.maximum(r,3),0,1)*np.clip(1-r/130,0,1)**2*(30/np.maximum(r,8))
    return np.minimum(v,3)
STATIC=[]
for r in D['rooms']:
    nd,ky,sh=_load(M+'dispensary_%s.nif'%r['name'])
    for s,(m,_) in zip(sorted(sh,key=lambda s:int(s['name'].split(':')[1])),r['mesh'].items()):
        P,N,U=s['V'][:,:3],s['V'][:,3:6],s['V'][:,6:8];ao=np.clip(.22+.85*r['ao'][m]**.7,0,1);STATIC.append(Mesh(m,P,N,U,s['F'],np.stack([ao,candle(P,N)],1)))
def prop(nif,mat,p,rot=0.,sc=1.,dyn=False):
    o=[]
    for s in _load(M+nif+'.nif')[2]:
        if s['name'] in('Spill','Cutout'):continue
        m=mat or os.path.basename(s['tex'].replace('\\','/'))[3:-4];q=Mesh(m,s['V'][:,:3],s['V'][:,3:6],s['V'][:,6:8],s['F']);c,n=math.cos(rot),math.sin(rot);q.X[:3,:3]=np.array([[c,n,0],[-n,c,0],[0,0,1]])*sc;q.X[:3,3]=p;a=(q.X[:3,:3]@q.lo,q.X[:3,:3]@q.hi);q.lo=np.minimum(*a)-8+p;q.hi=np.maximum(*a)+8+p;o.append(q)
    return o
SYR=[]
for q in D['refs']:
    if q['base']=='HatMan_SacredSyrup':SYR+=prop('sacredsyrup',None,q['p'],q['rot'])
    elif q['base'].startswith('HatMan_Note'):STATIC+=prop('acolytenote',None,q['p'],q['rot'])
    elif q['base']=='HatMan_Bowl':STATIC+=prop('offeringbowl',None,q['p'],q['rot'])
_hn={}
class Hat:
    """the Hat Man, posed on the CPU from the keys stored in the .nif"""
    def __init__(s,kind='watch'):
        s.k=kind;
        if kind not in _hn:_hn[kind]=_load(M+f'hatman_{kind}.nif')
        s.d=_hn[kind];s.parts={};s.fx=[];s.on=True;s.pos=np.zeros(3);s.rot=0.;s.sc=1.;s.t=0;s.smoke=1.;s.eyes=1.
    def pose(s,t):
        c,n=math.cos(s.rot),math.sin(s.rot);X=np.array([[c,n,0],[-n,c,0],[0,0,1]]);s.fx=[]
        for n_,P,N,U,F,tx in pose_nif(*s.d,t):
            P=(P*s.sc)@X.T+s.pos;N=N@X.T
            if n_ in('HM Flesh','HM Coat','HM Hat Felt','HM Eyes'):
                m={'HM Flesh':'skin','HM Coat':'cloth','HM Hat Felt':'hat','HM Eyes':'eyes'}[n_]
                if m in s.parts:s.parts[m].upd(P,N)
                else:s.parts[m]=Mesh(m,P,N,U,F,dyn=True)
            else:s.fx.append((n_,P,U,F))
_raw={}
def lights_for(eye,fwd,extra=(),n=6):
    L=[(np.array(l['p']),np.array(COL[l['kind']])*dict(warm=2.5,pink=2.3,cold=1.5)[l['kind']],l['radius']*1.15,i) for i,l in enumerate(D['lights'])]+list(extra)
    f=eye+fwd*170;L.sort(key=lambda l:np.linalg.norm(l[0]-f)/l[2]);return L[:n]
CUBE={}
def shadow(key,p,r,objs):
    t=ctx.texture_cube((640,640),1,dtype='f4');t.filter=(moderngl.LINEAR,moderngl.LINEAR);z=ctx.depth_renderbuffer((640,640));dprog['L'].value=tuple(p);dprog['r'].value=r;ax=[((1,0,0),(0,-1,0)),((-1,0,0),(0,-1,0)),((0,1,0),(0,0,1)),((0,-1,0),(0,0,-1)),((0,0,1),(0,-1,0)),((0,0,-1),(0,-1,0))]
    tmp=ctx.texture((640,640),1,dtype='f4');fb=ctx.framebuffer([tmp],z)
    for i,(d,u) in enumerate(ax):
        fb.use();ctx.viewport=(0,0,640,640);fb.clear(1.,1.,1.,1.);dprog['VP'].write((persp(90,1,1.5,r*3)@look(p,np.array(p)+d,u)).T.astype('f4').tobytes())
        for m in objs:
            if m.mat in('eyes',) or (np.maximum(m.lo-p,p-m.hi)).max()>r*2:continue
            if m.mat=='wax':continue
            dprog['X'].write(m.X.T.tobytes());dprog['atest'].value=int(m.mat=='cloth')
            if m.mat=='cloth':tex('cloth_d.png').use(0)
            m.vd.render()
        t.write(i,tmp.read())
    CUBE[key]=t;fb.release();tmp.release();z.release()
def persp(fov,a,n,f):t=1/math.tan(math.radians(fov)/2);return np.array([[t/a,0,0,0],[0,t,0,0],[0,0,(f+n)/(n-f),2*f*n/(n-f)],[0,0,-1,0]],float)
def look(e,t,u=(0,0,1)):
    e,t,u=[np.array(x,float) for x in(e,t,u)];f=t-e;f/=np.linalg.norm(f);s=np.cross(f,u);s/=np.linalg.norm(s);v=np.cross(s,f);m=np.eye(4);m[0,:3]=s;m[1,:3]=v;m[2,:3]=-f;m[:3,3]=-m[:3,:3]@e;return m
def frame(eye,tgt_,fov,objs,hats=(),time=0.,roll=0.,extra=(),amb=(.030,.022,.030),fog=((.010,.004,.008),.00055),ex=1.35,text=None,fade=1.,ab=.018,shut=.55,cut=False,sat=1.05,cand=1.,only=False,lightscale=1.,flame=True,gain=1.,skin=1.35):
    eye=np.array(eye,float);f=np.array(tgt_,float)-eye;f/=np.linalg.norm(f);up=np.array([0,0,1.]);s=np.cross(f,up);s/=np.linalg.norm(s);up=np.cross(s,f)*math.cos(roll)+s*math.sin(roll);Vw=look(eye,eye+f,up);PM=persp(fov,W/H,2.,6000);VP=PM@Vw
    L=list(extra)[:6] if only else lights_for(eye,f,extra);
    L=L[:6];pad=6-len(L);Z=np.zeros(3)
    prog['lp'].write(np.array([l[0] for l in L]+[Z]*pad,'f4').tobytes());prog['lc'].write(np.array([np.array(l[1])*lightscale for l in L]+[Z]*pad,'f4').tobytes());prog['lr'].write(np.array([l[2] for l in L]+[1.]*pad,'f4').tobytes())
    prog['ln'].value=len(L);HF.use();ctx.viewport=(0,0,SW,SH);ctx.enable(moderngl.DEPTH_TEST);ctx.disable(moderngl.BLEND);HF.clear(*fog[0],1.)
    prog['VP'].write(VP.T.astype('f4').tobytes());prog['eye'].value=tuple(eye);prog['time'].value=time;prog['fogc'].value=fog[0];prog['fogd'].value=fog[1];prog['dt'].value=0;prog['nt'].value=1
    for i in range(4):
        prog[f'S{i}'].value=2+i
        if i<len(L):CUBE[L[i][3]].use(2+i)
    al=[m for m in objs]+[m for h in hats if h.on for m in h.parts.values()];vis=[]
    for m in al:
        c=np.array([[x,y,z,1] for x in(m.lo[0],m.hi[0]) for y in(m.lo[1],m.hi[1]) for z in(m.lo[2],m.hi[2])])@VP.T
        if all((c[:,k]>c[:,3]).all()==False and (c[:,k]<-c[:,3]).all()==False for k in(0,1)) and (c[:,3]>0).any():vis.append((np.linalg.norm((m.lo+m.hi)/2-eye) if m.mat not in('stone','floor') else 1e4,id(m),m))
    for _,_,m in sorted(vis):
        g,sp=MT.get(m.mat,(20,.1));prog['X'].write(m.X.T.tobytes());prog['gloss'].value=g;prog['spec'].value=sp;prog['atest'].value=int(m.mat=='cloth');prog['liquid'].value=int(m.mat=='syrup');prog['cand'].value=cand*.55;prog['gain'].value=gain*(1.5 if m.mat in('cloth','hat') else skin if m.mat=='skin' else 1.15)
        if m.mat=='eyes':prog['amb'].value=(0,0,0);prog['em'].value=(9,8.4,7.4);tex('wax_d.png').use(0);tex('wax_n.png').use(1)
        else:prog['amb'].value=amb;prog['em'].value=EM.get(m.mat,(0,0,0));tex(m.mat+'_d.png').use(0);tex(m.mat+'_n.png').use(1)
        m.va.render()
    # sprites: flames, halos, eyes, smoke
    HF.depth_mask=False;ctx.enable(moderngl.BLEND);sprog['VP'].write(VP.T.astype('f4').tobytes());sprog['fogd'].value=fog[1];rt,uv_=Vw[0,:3],Vw[1,:3]
    def spr(P,U,C,F,t,add):
        if not len(P):return
        b=ctx.buffer(np.concatenate([P,U,C],1).astype('f4').tobytes());i=ctx.buffer(np.asarray(F).astype('i4').tobytes());va=ctx.vertex_array(sprog,[(b,'3f 2f 4f','p','u','c')],i);tex(t).use(0);sprog['add'].value=add;ctx.blend_func=(moderngl.ONE,moderngl.ONE) if add else (moderngl.SRC_ALPHA,moderngl.ONE_MINUS_SRC_ALPHA);va.render();[x.release() for x in(va,b,i)]
    def quads(ctrs,w,h,cols):
        P=[];U=[];C=[];F=[]
        for k,(c,a,b,q) in enumerate(zip(ctrs,w,h,cols)):
            P+=[c-rt*a-uv_*b,c+rt*a-uv_*b,c+rt*a+uv_*b,c-rt*a+uv_*b];U+=[[0,1],[1,1],[1,0],[0,0]];C+=[q]*4;F+=[[4*k,4*k+1,4*k+2],[4*k,4*k+2,4*k+3]]
        return np.array(P),np.array(U,float),np.array(C,float),F
    for h in hats:
        if not h.on:continue
        for n_,P,U,F in h.fx:
            if 'Smoke' in n_ and h.smoke>0:
                z=P[:,2]-h.pos[2];v=(z-z.min())/(z.max()-z.min());a=np.sin(np.pi*v)**1.3*(.24 if n_.endswith('C') else .85)*h.smoke;spr(P,U+[0,time*.03],np.concatenate([np.tile([.006,.004,.006],(len(P),1)),a[:,None]],1),F,'smoke.png',0)
    if flame and len(FL):
        k=FL[(np.linalg.norm(FL-eye,axis=1)<1500)&(((FL-eye)@f)>5)]
        if len(k):
            j=1+.10*np.sin(time*17+k[:,0])+.07*np.sin(time*29+k[:,1]);spr(*quads(k+[0,0,1.8],[1.5]*len(k),3.2*j,[(6,3.6,1.6,1)]*len(k)),'flame.png',1);spr(*quads(k+[0,0,1.5],11*j,11*j,[(1.,.45,.15,.16*cand)]*len(k)),'glow.png',1)
    for h in hats:
        if h.on and h.eyes>0:
            e=h.parts['eyes'];P=np.frombuffer(e.vb.read(),'f4').reshape(-1,6)[:,:3];c=[P[:77].mean(0),P[77:].mean(0)];g_=float(np.clip(np.linalg.norm(eye-c[0])/(230*h.sc),.34,1));ok=[x+(eye-x)/np.linalg.norm(eye-x)*1.2*h.sc for x in c];spr(*quads(ok+ok,[2.6*h.sc*g_]*2+[8*h.sc*g_]*2,[2.1*h.sc*g_]*2+[6.5*h.sc*g_]*2,[(3,2.8,2.4,.8*h.eyes)]*2+[(1,.93,.8,.28*h.eyes)]*2),'glow.png',1)
    HF.depth_mask=True;ctx.disable(moderngl.BLEND);ctx.disable(moderngl.DEPTH_TEST)
    def bl(src,dst,dx,dy,th):dst.use();ctx.viewport=(0,0,*dst.size);src.use(0);blurp['s'].value=0;blurp['d'].value=(dx,dy);blurp['th'].value=th;qb.render(moderngl.TRIANGLE_STRIP)
    bl(HT,AF1,2./W,0,.55);bl(A1,AF2,0,6./H,0);bl(A2,AF1,6./W,0,0);bl(A1,CF1,18./W,0,0);bl(C1,CF2,0,22./H,0);bl(C2,CF1,26./W,0,0)
    OF.use();ctx.viewport=(0,0,W,H);TX.write((text if text is not None else Image.new('RGBA',(W,H))).tobytes())
    pv=VP if (PREV[0] is None or cut) else PREV[0];post['RP'].write((pv@np.linalg.inv(VP)).T.astype('f4').tobytes());post['shut'].value=shut;PREV[0]=VP;DP.use(4);post['dp'].value=4
    for i,(k,t) in enumerate((('s',HT),('b1',A1),('b2',C1),('tx',TX))):t.use(i);post[k].value=i
    post['ex'].value=ex;post['seed'].value=(time*7.13)%10;post['ab'].value=ab;post['fade'].value=fade;post['sat'].value=sat;qp.render(moderngl.TRIANGLE_STRIP)
    return np.frombuffer(OF.read(components=3),'u1').reshape(H,W,3)[::-1]
F_=lambda w,s:ImageFont.truetype(f'{R0}/build/fonts/Jost-{w}.ttf',s)
def caption(lines,a=1.,y=1290,size=78,w=400,col=(236,229,212)):
    """centred, inside the part of the frame Instagram's own buttons leave clear"""
    im=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(im);f=F_(w,size);sh=Image.new('RGBA',(W,H),(0,0,0,0));e=ImageDraw.Draw(sh)
    for i,l in enumerate(lines):e.text((W/2,y+i*size*1.16),l,font=f,fill=(0,0,0,int(230*a)),anchor='mm',stroke_width=9,stroke_fill=(0,0,0,int(110*a)));d.text((W/2,y+i*size*1.16),l,font=f,fill=(*col,int(255*a)),anchor='mm')
    from PIL import ImageFilter;return Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)),im)
