import os,sys;HM=os.environ.get("HATMAN_ROOT") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
"""Builds every low-poly part + rig + animation. Cloth and hat are generated from the SVG curves."""
import numpy as np, xml.etree.ElementTree as ET
from svgpathtools import parse_path
from sdf import hand_joints,noise
A=HM+'/art/'
def curve(pid,n=400):
    r=ET.parse(A+'svg/01_profiles.svg').getroot()
    d=[e.get('d') for e in r if e.get('id')==pid][0]; p=parse_path(d)
    q=np.array([p.point(t) for t in np.linspace(0,1,n)]); return q.real,-q.imag
cf=curve('coat_front');cs=curve('coat_side')
W=lambda z:np.interp(z,cf[1],cf[0]); D=lambda z:np.interp(z,cs[1],cs[0])
def n1(x,seed=0):   # smooth periodic-free 1d noise
    return noise([np.asarray(x,float),np.full(np.shape(x),seed*3.7+.5),np.full(np.shape(x),1.3)],1.0)
def sstep(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def ringfold(th,z,amp,seed,k):
    s=np.sin(k*th+1.1*np.sin(2*th+seed)+z*.018+seed)
    s2=np.sin((k*1.62)*th+seed*2.1-z*.02)
    return amp*(np.sign(s)*np.abs(s)**.7*.65+.35*s2)
# --- surfaces: f(u,v)->xyz, u,v in 0..1, v=0 top
def coat(u,v):
    zb=5+6.5*n1(u*26,1)+3*n1(u*70,2); z=129.5+(zb-129.5)*v
    g=np.interp(z,[4,30,60,88,100,112,124,130],[.34,.22,.12,.07,.16,.40,.62,.80]); th=g+(2*np.pi-2*g)*u
    amp=np.interp(z,[4,40,70,86,100,125,130],[2.7,1.9,.9,.3,.35,.25,0])
    r=1+0*th; e=2.3
    c,s=np.cos(th),np.sin(th); den=(np.abs(s)**e+np.abs(c)**e)**(-1/e)
    zc=np.clip(z,4,131); w=W(zc)+ringfold(th,z,amp,1.7,9); d=D(zc)+ringfold(th,z,amp,1.7,9)
    x=s*den*w; y=c*den*d-1.0+np.interp(z,[4,84],[-3.5,0])*(1-c)*.5
    ed=np.exp(-np.minimum(u,1-u)*40); y=y+ed*np.interp(z,[60,95,118,130],[.5,1.2,2.2,0]) # lapel roll
    return np.stack([x,y,z],-1)
def cape(u,v):
    g=.52; th=g+(2*np.pi-2*g)*u; zb=95+3.6*n1(u*22,5)+1.5*n1(u*60,6)+4*np.cos(th)*-1
    t=v; z=128.6-2.0*sstep(0,.3,t)-np.maximum(t-.12,0)/.88*(126.6-zb)
    k=np.interp(t,[0,.12,.3,.5,1],[0,.42,.86,1,1.10])
    c,s=np.cos(th),np.sin(th)
    amp=np.interp(t,[0,.3,1],[0,.35,1.9]); f=ringfold(th,z,amp,4.1,8)
    x=s*(9.2+(29.0-9.2)*k+f); y=c*(8.0+(16.0-8.0)*k+f)-1.2
    z=z-3.2*np.abs(s)**2*sstep(.1,.5,t)*.6
    return np.stack([x,y,z],-1)
def collar(u,v):
    g=.62; th=g+(2*np.pi-2*g)*u; b=(1-np.cos(th))/2  # 0 front 1 back
    h=(1-v); top=13.5+3.5*b+1.6*np.exp(-((np.minimum(u,1-u)-.035)/.05)**2)+.7*n1(u*18,9)
    fl=h**1.5; f=.35*np.sin(7*th+1)*h
    x=np.sin(th)*(8.9+4.6*fl+f); y=np.cos(th)*(7.8+3.4*fl+f)-1.2-1.0*b*fl
    return np.stack([x,y,126.6+top*h-1.3*fl*(1-b)],-1)
def sleeve(side):
    P=np.array([[17.5,-1.4,123],[21.8,-1.2,114],[24.6,-1.0,102],[26.0,-.6,88],[26.2,.2,75],[25.7,.9,61.5]]); P[:,0]*=side
    tt=np.linspace(0,1,6)
    def f(u,v):
        th=2*np.pi*u; vv=np.clip(v+.055*n1(np.cos(th)*2+3+side*5,3)*sstep(.7,1,v)+.03*n1(np.cos(th*3)*2+9,4)*sstep(.8,1,v),0,1.06)
        c=np.stack([np.interp(vv,tt,P[:,i]) for i in range(3)],-1)
        # smooth centre line
        for i in range(3): c[...,i]=(np.interp(vv-.05,tt,P[:,i])+2*np.interp(vv,tt,P[:,i])+np.interp(vv+.05,tt,P[:,i]))/4
        r=np.interp(vv,[0,.3,.55,.75,.9,1],[5.6,5.0,4.2,3.9,4.5,5.4])
        r=r+.42*np.sin(vv*46+2*np.sin(th))*np.exp(-((vv-.52)/.13)**2)+.35*np.sin(3*th+vv*7)*sstep(.5,1,vv)+.22*np.sin(vv*70+th*2)*sstep(.8,.6,vv)*sstep(.1,.3,vv)
        c[...,0]+=np.cos(th)*r*side; c[...,1]+=-np.sin(th)*r*1.05
        return c
    return f
hp=curve('hat_profile',600); HB=146.0; HATP=np.array([0,-1.0,HB])
def hat(u,v):
    L=np.concatenate([[0],np.cumsum(np.hypot(np.diff(hp[0]),np.diff(hp[1])))]); s=v*L[-1]
    r=np.interp(s,L,hp[0]);h=np.interp(s,L,hp[1]); th=2*np.pi*u
    brim=sstep(11,24,r)
    r=r*(1+brim*(.022*n1(np.cos(th)*2.4+4,11)+.018*n1(np.sin(th)*5+9,12)))
    dy=-2.1*brim*np.cos(th)**2*(np.cos(th)>0)+1.2*brim*np.sin(th)**2-1.0*brim*np.cos(th)**2*(np.cos(th)<0)
    dy=dy+.5*brim*n1(np.cos(th)*3+7,13)+.35*brim*n1(np.sin(th)*3+2,14)
    crown=sstep(4,15,h)
    pinch=1-.20*crown*np.exp(-((np.abs(np.sin(th))-.75)/.35)**2)*(np.cos(th)>-.2)
    x=np.sin(th)*r*pinch; y=np.cos(th)*r*(1.10+0*r)
    dent=-3.0*sstep(7.5,2,r)*(h>12)*np.exp(-(x/2.6)**2)+.8*crown*np.cos(th)*-1*0
    return np.stack([x,y,h+dy+dent],-1)+HATP
bp=curve('bottle_profile',500)
def bottle(u,v):
    L=np.concatenate([[0],np.cumsum(np.hypot(np.diff(bp[0]),np.diff(bp[1])))]);s=v*L[-1]
    r=np.interp(s,L,bp[0]);h=np.interp(s,L,bp[1]);th=2*np.pi*u; return np.stack([np.sin(th)*r,np.cos(th)*r,h],-1)
SURF={ # name:(fn,nu,nv,uvrect(u0,v0,u1,v1; v down),closed)
 'coat':(coat,168,60,(0,0,1,.56),0),'cape':(cape,132,26,(0,.57,1,.77),0),'collar':(collar,72,12,(0,.78,.62,.88),0),
 'sleeveR':(sleeve(1),30,44,(.64,.78,.81,1),1),'sleeveL':(sleeve(-1),30,44,(.83,.78,1,1),1)}
def tess(fn,nu,nv,rect=(0,0,1,1),flip=False,vs=None):
    u=np.linspace(0,1,nu+1); v=np.linspace(0,1,nv+1) if vs is None else vs; U,Vv=np.meshgrid(u,v,indexing='ij')
    P=fn(U,Vv); e=1e-3
    du=fn(np.clip(U+e,0,1),Vv)-fn(np.clip(U-e,0,1),Vv)
    if np.allclose(fn(np.zeros(3),np.array([.2,.5,.8])),fn(np.ones(3),np.array([.2,.5,.8])),atol=1e-3): du=fn((U+e)%1,Vv)-fn((U-e)%1,Vv)
    dv=fn(U,np.clip(Vv+e,0,1))-fn(U,np.clip(Vv-e,0,1)); N=np.cross(dv,du) if not flip else np.cross(du,dv)
    ln=np.linalg.norm(N,axis=-1,keepdims=True); N=np.where(ln>1e-9,N/np.maximum(ln,1e-9),[0,0,1.])
    uv=np.stack([rect[0]+U*(rect[2]-rect[0]),rect[1]+Vv*(rect[3]-rect[1])],-1)
    i=np.arange((nu+1)*(nv+1)).reshape(nu+1,nv+1); a,b,c,d=i[:-1,:-1].ravel(),i[1:,:-1].ravel(),i[1:,1:].ravel(),i[:-1,1:].ravel()
    F=np.concatenate([np.stack([a,b,c],1),np.stack([a,c,d],1)]); P=P.reshape(-1,3);N=N.reshape(-1,3)
    # orient triangles with normals
    fn_=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); bad=(fn_*N[F].sum(1)).sum(1)<0; F[bad]=F[bad][:,::-1]
    ar=np.linalg.norm(fn_,axis=1); F=F[ar>1e-7]
    return P,N,uv.reshape(-1,2),F
# ---------------- rig (all rest rotations identity, so skin-to-bone is a pure offset)
B={} # name:(parent,pos)
def bone(n,p,pos): B[n]=(p,np.array(pos,float))
bone('HM Root',None,(0,0,0));bone('HM Pelvis','HM Root',(0,-1,80));bone('HM Spine1','HM Pelvis',(0,-1.5,92));bone('HM Spine2','HM Spine1',(0,-1.5,104));bone('HM Chest','HM Spine2',(0,-1.5,116))
bone('HM Neck1','HM Chest',(0,-2,122));bone('HM Neck2','HM Neck1',(0,-1.8,129));bone('HM Head','HM Neck2',(0,-1,136.5));bone('HM Jaw','HM Head',(0,.6,139.2));bone('HM Hat','HM Head',HATP)
HJ={}
for s,n in((1,'R'),(-1,'L')):
    bone(f'HM {n} Clavicle','HM Chest',(s*5,-1.4,121));bone(f'HM {n} UpperArm',f'HM {n} Clavicle',(s*18.5,-1.4,119));bone(f'HM {n} Forearm',f'HM {n} UpperArm',(s*25.8,-.8,92))
    w,J=hand_joints(s);HJ[n]=J;bone(f'HM {n} Hand',f'HM {n} Forearm',w)
    for k,p in J.items():
        for j in range(3): bone(f'HM {n} Finger{k}{j}',f'HM {n} Hand' if j==0 else f'HM {n} Finger{k}{j-1}',p[j])
SKZ=[80,58,38,20]; NS=8
for a in range(NS):
    th=2*np.pi*(a+.5)/NS
    for j,z in enumerate(SKZ): bone(f'HM Skirt{a}{j}','HM Pelvis' if j==0 else f'HM Skirt{a}{j-1}',(np.sin(th)*W(z),np.cos(th)*D(z)-1,z))
    bone(f'HM Cape{a}','HM Chest',(np.sin(th)*24,np.cos(th)*12.5-1.2,119))
def wadd(w,n,x): w[n]=w.get(n,0)+x
def chain_w(z,names,zs,soft=3.5):
    """zs: pivot heights descending with names; returns list of weights arrays, top first"""
    out=[];rem=np.ones_like(z)
    for i in range(len(names)-1,-1,-1): pass
    t=[1.0*np.ones_like(z)]+[sstep(zs[i]+soft,zs[i]-soft,z) for i in range(1,len(names))]
    for i in range(len(names)): out.append(t[i]*(1-t[i+1]) if i+1<len(names) else t[i])
    return out
def weights(part,P):
    x,y,z=P.T; w={}
    if part=='head':
        dn=[('HM Head',136.5),('HM Neck2',129),('HM Neck1',122)]
        a=chain_w(z,[n for n,_ in dn],[999,133.0,125.5],2.5)
        zm=135.3+.018*np.minimum(np.abs(x),5)**2
        # face front: jaw takes everything below the seam; neck starts behind it
        front=sstep(-1.5,2.2,y+ (z-131)*.25)
        nose=sstep(127.0,129.0,z)
        jaw=np.where(np.abs(x)<4.75,(z<zm).astype(float),sstep(.9,-.9,z-zm))
        soft=sstep(1.0,-1.0,z-zm); far=sstep(4.1,5.2,np.abs(x)); jaw=jaw*(1-far)+soft*far
        jaw=jaw*front*nose*sstep(-.6,1.6,y)
        for (n,_),aa in zip(dn,a): wadd(w,n,aa*(1-front*nose)*(1) )
        rem=front*nose; wadd(w,'HM Head',rem-jaw); wadd(w,'HM Jaw',jaw)
    elif part in('handR','handL'):
        n=part[-1]; segs=[(f'HM {n} Forearm',B[f'HM {n} Hand'][1]+[0,0,14],B[f'HM {n} Hand'][1]+[0,0,1])]
        for k in range(4): segs.append((f'HM {n} Hand',B[f'HM {n} Hand'][1],HJ[n][k][0]*.93+B[f'HM {n} Hand'][1]*.07))
        segs.append((f'HM {n} Hand',B[f'HM {n} Hand'][1],HJ[n][4][0]))
        for k,p in HJ[n].items():
            for j in range(3): segs.append((f'HM {n} Finger{k}{j}',p[j],p[j+1]))
        for nm,a,b in segs:
            d=b-a;h=np.clip(((P-a)@d)/(d@d),0,1);dist=np.linalg.norm(P-a-h[:,None]*d,axis=1); ww=1/(dist+.12)**7; w[nm]=np.maximum(w.get(nm,0),ww)
    elif part=='torso':
        for n,a in zip(['HM Chest','HM Spine2','HM Spine1','HM Pelvis'],chain_w(z,[0]*4,[0,110,98,86],5)): wadd(w,n,a)
    elif part=='collar':
        k=.35*sstep(130,142,z); wadd(w,'HM Chest',1-k);wadd(w,'HM Neck2',k)
    elif part=='coat':
        th=np.arctan2(x,y+1)%(2*np.pi); up=chain_w(z,[0]*4,[0,110,98,86],5); sk=sstep(84,72,z)
        for n,a in zip(['HM Chest','HM Spine2','HM Spine1','HM Pelvis'],up): wadd(w,n,a*(1-sk))
        seg=chain_w(z,[0]*4,[0,58,38,20],8); f=th/(2*np.pi)*NS-.5; i0=np.floor(f).astype(int);fr=f-i0;fr=fr*fr*(3-2*fr)
        for a in range(NS):
            aw=np.where(i0%NS==a,1-fr,0)+np.where((i0+1)%NS==a,fr,0)
            for j in range(4): wadd(w,f'HM Skirt{a}{j}',aw*seg[j]*sk)
    elif part=='cape':
        th=np.arctan2(x,y+1.2)%(2*np.pi); lo=sstep(125,112,z); sd=np.abs(np.sin(th))**3
        wadd(w,'HM Chest',1-lo); 
        for s,n in((1,'R'),(-1,'L')): wadd(w,f'HM {n} UpperArm',lo*.45*sd*(x*s>0))
        rem=lo*(1-.45*sd); f=th/(2*np.pi)*NS-.5;i0=np.floor(f).astype(int);fr=f-i0
        for a in range(NS): wadd(w,f'HM Cape{a}',rem*(np.where(i0%NS==a,1-fr,0)+np.where((i0+1)%NS==a,fr,0)))
    elif part in('sleeveR','sleeveL'):
        n=part[-1]
        for nm,a in zip([f'HM {n} UpperArm',f'HM {n} Forearm'],chain_w(z,[0]*2,[0,92],6)): wadd(w,nm,a)
    elif part=='sleeveX': pass
    names=list(w); M=np.stack([np.broadcast_to(w[n],len(P)) for n in names],1).astype(float)
    idx=np.argsort(-M,1)[:,4:]; np.put_along_axis(M,idx,0,1); M/=M.sum(1,keepdims=True); M[M<.004]=0; M/=M.sum(1,keepdims=True)
    keep=M.max(0)>0; return [n for n,k in zip(names,keep) if k],M[:,keep]
# ---------------- animation
def R(ax,ang):
    c,s=np.cos(ang),np.sin(ang); return {'x':np.array([[1,0,0],[0,c,-s],[0,s,c]]),'y':np.array([[c,0,s],[0,1,0],[-s,0,c]]),'z':np.array([[c,-s,0],[s,c,0],[0,0,1]])}[ax]
rad=np.radians; TAU=2*np.pi
def bump(t,a,b,c,d): return float(sstep(a,b,t)-sstep(c,d,t))
def pose(t,kind,T):
    """-> {bone:(3x3 local rotation, local translation offset)}. +x rot tips backwards->up, -x leans to +Y (front)."""
    p={}; w=TAU*t/T
    def r(b,x=0,y=0,z=0,o=(0,0,0)): p[b]=(R('z',rad(z))@R('y',rad(y))@R('x',rad(x)),np.array(o,float))
    br=np.sin(3*w)          # slow breath
    if kind=='idle':
        ti=bump(t,8.0,8.18,11.2,11.32); tw=bump(t,11.6,11.65,11.7,11.78)
        r('HM Pelvis',0,.5*np.sin(w),.8*np.sin(w),(0,0,.25*br)); r('HM Spine1',-1.5-.5*br); r('HM Spine2',-1.5-.6*br,.5*np.sin(w+1)); r('HM Chest',-2-1.0*br)
        r('HM Neck1',-3);r('HM Neck2',-4-1*ti,8*ti);r('HM Head',5+.8*np.sin(2*w),26*ti-6*tw+1.2*np.sin(w+2),1.5*np.sin(w)); r('HM Jaw',-(1.0+.8*np.sin(4*w)+5*ti))
        r('HM Hat',0,-1.5*ti)
        for s,n in((1,'R'),(-1,'L')):
            r(f'HM {n} Clavicle',0,-s*1.2*br); r(f'HM {n} UpperArm',1.5*np.sin(w+s),-s*(1.5+.6*br)); r(f'HM {n} Forearm',3+1*np.sin(w+s*2)); r(f'HM {n} Hand',4*np.sin(w+s),0,s*3)
            for k in range(5):
                ph=max(0,np.sin(3*w-k*.55+(0 if s>0 else 2)))**4
                for j in range(3): r(f'HM {n} Finger{k}{j}',0,s*(2+ph*(13 if k<4 else 5)),0)
        sw=1.0
    elif kind=='loom':
        tr=lambda k:.9*np.sin(k*w+k)       # a tremor, whole cycles so it loops
        op=1+.10*np.sin(5*w)
        r('HM Pelvis',-14,0,0,(0,3,-6)); r('HM Spine1',-13+tr(23)*.3); r('HM Spine2',-12); r('HM Chest',-10+tr(29)*.4,tr(17)*.6)
        r('HM Neck1',2);r('HM Neck2',8,3);r('HM Head',28+tr(31),9+tr(37),tr(41)); r('HM Jaw',-46*op); r('HM Hat',5,0,0,(0,-.6,.6))
        for s,n in((1,'R'),(-1,'L')):
            r(f'HM {n} Clavicle',0,-s*8,-s*4); r(f'HM {n} UpperArm',84+tr(19)*.5,-s*13,-s*5); r(f'HM {n} Forearm',38,-s*4,-s*2+tr(43)*.6); r(f'HM {n} Hand',20,-s*6,-s*6)
            for k in range(5):
                sp=(1.5-k)*7 if k<4 else 20
                c=[6,16,20][0]
                for j in range(3): r(f'HM {n} Finger{k}{j}',(sp if j==0 else 0)+tr(47+k)*.8, s*([-16,17,24][j]+6*np.sin(4*w+k*.8)),0)
        sw=2.2
    else: # reach: the walk-up stance: one hand half raised, head low
        r('HM Pelvis',-4,1*np.sin(w),0,(0,0,.3*br));r('HM Spine1',-6);r('HM Spine2',-6-.5*br);r('HM Chest',-6-br);r('HM Neck1',-2);r('HM Neck2',2);r('HM Head',15+np.sin(2*w),-12,0);r('HM Jaw',-7-2*np.sin(3*w))
        r('HM R Clavicle',0,-3,4);r('HM R UpperArm',46+1.5*np.sin(w),-8,-6);r('HM R Forearm',34+1.5*np.sin(2*w),0,14);r('HM R Hand',18,0,8)
        r('HM L UpperArm',2,1.5);r('HM L Forearm',5)
        for s,n in((1,'R'),(-1,'L')):
            for k in range(5):
                for j in range(3): r(f'HM {n} Finger{k}{j}',((1.5-k)*4 if j==0 and k<4 and s>0 else 0),s*(([-6,14,18][j] if s>0 else 5)+5*np.sin(3*w-k*.7)),0)
        sw=1.4
    for a in range(NS):
        th=TAU*(a+.5)/NS
        for j in range(4):
            m=sw*(1.2+.9*j); u=m*np.sin(2*w-j*.7+a*.8)+.4*m*np.sin(3*w+a*2.1-j)
            if kind=='loom': u+=[6,3,1,0][j]
            # swing in/out: rotate about the tangent axis
            r(f'HM Skirt{a}{j}',u*np.cos(th),-u*np.sin(th)*1.0,0)
        u=sw*(1.6*np.sin(3*w+a*1.3)+1.0); r(f'HM Cape{a}',u*np.cos(th),-u*np.sin(th),0)
    return p
ANIM={'idle':(16.0,12),'reach':(8.0,12),'loom':(4.0,30)}
def world(p):
    G={}
    for n,(par,pos) in B.items():
        rot,off=p.get(n,(np.eye(3),np.zeros(3))); loc=pos-(B[par][1] if par else 0)+off
        if par: g=G[par]; G[n]=(g[0]@rot,g[1]+g[0]@loc)
        else: G[n]=(rot,loc)
    return G
def skin(P,names,M,G,nrm=False):
    o=np.zeros_like(P)
    for i,n in enumerate(names):
        r,t=G[n]; o+=M[:,i:i+1]*((P@r.T) if nrm else ((P-B[n][1])@r.T+t))
    return o
