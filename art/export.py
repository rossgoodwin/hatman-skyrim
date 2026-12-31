import os,sys;HM=os.environ.get("HATMAN_ROOT") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import numpy as np,subprocess,sys
sys.path.insert(0,HM+'/art')
import types; 
from scene import parts_all,get_weights,EYES,sphere,tess,bottle
from parts import *
from scipy.spatial.transform import Rotation as Ro
TX='textures\\hatman\\'
def shape(f,name,parent,kind,tex,ntex,f1,f2,al,ath,gl,sp,em,scale,soft,P,N,U,F,C=None,bones=None,M=None):
    f.append(f'shape {name}| {parent}| {kind}| {tex}| {ntex}| {f1:x} {f2:x} {al} {ath} {gl} {sp} {em[0]} {em[1]} {em[2]} {em[3]} {scale} {soft} {len(P)} {len(F)} {int(C is not None)} {len(bones) if bones else 0}')
    A_=[P,N,U]+([C] if C is not None else []); f+=[' '.join('%.5f'%x for x in r) for r in np.concatenate(A_,1)]; f+=[' '.join(map(str,t)) for t in F]
    if bones:
        for i,b in enumerate(bones):
            k=np.nonzero(M[:,i]>0)[0]; p=BP[b]; f.append(f'{b}| {p[0]:.5f} {p[1]:.5f} {p[2]:.5f} {len(k)}'); f+=[f'{j} {M[j,i]:.6f}' for j in k]
def ring(r0,r1,z0,z1,a,ur,seed,nu=28,nv=6,curve=1.):
    u=np.linspace(0,1,nu+1);v=np.linspace(0,1,nv+1);Uu,V=np.meshgrid(u,v,indexing='ij');r=r0+(r1-r0)*V**curve;t=Uu*TAU
    r=r*(1+.10*np.sin(3*t+seed)+.06*np.sin(5*t+2*seed)); P=np.stack([np.sin(t)*r,np.cos(t)*r-1,z0+(z1-z0)*V],-1).reshape(-1,3);N=np.stack([np.sin(t),np.cos(t),0*t],-1).reshape(-1,3)
    al=(np.sin(np.pi*V)**1.3*a).reshape(-1,1);C=np.concatenate([np.ones((len(P),3)),al],1);uv=np.stack([Uu*ur+seed,1-V*.8],-1).reshape(-1,2)
    k=nv+1;i=np.arange((nu+1)*k).reshape(nu+1,k);a_,b,c,d=i[:-1,:-1].ravel(),i[1:,:-1].ravel(),i[1:,1:].ravel(),i[:-1,1:].ravel();return P,N,uv,np.concatenate([np.stack([a_,c,b],1),np.stack([a_,d,c],1)]),C
def merge(L):
    P,N,U,F=[],[],[],[];names=[];ws=[];o=0
    for (p,n,u,f,_),(bn,M) in L:
        P.append(p);N.append(n);U.append(u);F.append(f+o);o+=len(p);ws.append((bn,M)); names+=[b for b in bn if b not in names]
    W=np.zeros((o,len(names)));o=0
    for bn,M in ws:
        for i,b in enumerate(bn):W[o:o+len(M),names.index(b)]=M[:,i]
        o+=len(M)
    return np.concatenate(P),np.concatenate(N),np.concatenate(U),np.concatenate(F),names,W
def hatnif(kind,out,center=False,mist=True):
    global BP; off=np.array([0,0,-86. if center else 0]); BP={n:p+off for n,(_,p) in B.items()}
    f=[f'root {out}| 1']; pa=parts_all()
    f+=[f'node {n}| {par or out}| '+' '.join('%.5f'%x for x in (p-B[par][1] if par else p+off)) for n,(par,p) in B.items()]
    for m in 'ABC': f.append(f'node HM Mist {m}| {out}| 0 0 {off[2]}')
    sk=merge([(pa[n],get_weights(n,pa[n][0],pa[n][3])) for n in('head','teeth','handR','handL','torso')]); cl=merge([(pa[n],get_weights(n,pa[n][0],pa[n][3])) for n in SURF])
    LIT=0x82400303; G=(0,0,0,1)
    shape(f,'HM Flesh','%s'%out,'lit',TX+'hm_skin.dds',TX+'hm_skin_n.dds',LIT,0x8011,0,0,38,.55,G,1,0,sk[0]+off,*sk[1:4],bones=sk[4],M=sk[5])
    shape(f,'HM Coat','%s'%out,'lit',TX+'hm_cloth.dds',TX+'hm_cloth_n.dds',LIT,0x8011,4844,110,14,.35,G,1,0,cl[0]+off,*cl[1:4],bones=cl[4],M=cl[5])
    P,N,U,F,_=pa['hat'];shape(f,'HM Hat Felt','HM Hat','lit',TX+'hm_hat.dds',TX+'hm_hat_n.dds',0x82400301,0x8011,0,0,16,.4,G,1,0,P-HATP,N,U,F)
    hd=B['HM Head'][1]; Ps,Ns,Us,Fs=[],[],[],[];o=0
    for e in EYES:
        p,n,t=sphere(e-hd,.44);Ps.append(p);Ns.append(n);Us.append(np.full((len(p),2),.5));Fs.append(t+o);o+=len(p)
    eb=(1,.965,.90,1); EF1=0x80000000|0x400000; 
    shape(f,'HM Eyes','HM Head','fx',TX+'hm_glow.dds','',EF1,0x1|0x10,0,0,1,1,eb,2.2,0,*map(np.concatenate,(Ps,Ns,Us,Fs)))
    Ps,Us,Fs=[],[],[];
    for i,e in enumerate(EYES):
        for q,(ax,s) in enumerate((((1,0,0),2.7),((1,0,0),7.5))):
            c=e-hd+[0,.55+q*.1,0]; Ps.append(np.array([c+[-s,0,-s*.8],c+[s,0,-s*.8],c+[s,0,s*.8],c+[-s,0,s*.8]]));Us.append([[0,1],[1,1],[1,0],[0,0]]);k=len(Fs)*2//1; Fs.append(np.array([[0,2,1],[0,3,2]])+4*(i*2+q))
    Ps=np.concatenate(Ps);Al=np.repeat([.95,.30,.95,.30],4)[:,None]
    shape(f,'HM Eyeshine','HM Head','fx',TX+'hm_glow.dds','',EF1|8,0x10|0x20,4109,0,1,1,eb,1.0,0,Ps,np.tile([0,1.,0],(16,1)),np.concatenate(Us).astype(float),np.concatenate(Fs),np.concatenate([np.ones((16,3)),Al],1))
    if mist:
        dk=(.012,.012,.015,1)
        for m,a in(('A',ring(24,40,-1,30,.95,3,.3,curve=.7)),('B',ring(19,33,-1,46,.85,2,1.7,curve=.8)),('C',ring(31,25,12,165,.24,2,2.9,nv=10))):
            shape(f,'HM Smoke '+m,'HM Mist '+m,'fx',TX+'hm_smoke.dds','',EF1|8|0x40000000,0x10|0x20,4333,0,1,1,dk,1,14 if m!='C' else 20,*a)
    T,fps=ANIM[kind];n=int(T*fps); ts=np.arange(n+1)/fps
    poses=[pose(t%T,kind,T) for t in ts]
    for b in B:
        if b not in poses[0]: continue
        q=Ro.from_matrix(np.array([p[b][0] for p in poses])).as_quat(); tr=np.array([p[b][1] for p in poses]); ht=int(np.abs(tr).max()>1e-6)
        for i in range(1,len(q)):
            if q[i]@q[i-1]<0:q[i]*=-1
        base=B[b][1]-B[B[b][0]][1] if B[b][0] else B[b][1]
        # drop keys that linear interpolation already reproduces
        keep=[0];
        X=np.concatenate([q,tr],1)
        for i in range(1,n):
            a=keep[-1]; w=(np.arange(a+1,i+1)-a)/(i+1-a); L=X[a]+(X[i+1]-X[a])*w[:,None]
            if np.abs(L-X[a+1:i+1]).max()>4e-4: keep.append(i)
        keep.append(n)
        f.append(f'anim {b}| {T} {len(keep)} {ht}'); 
        for i in keep: f.append(' '.join('%.6f'%x for x in [ts[i],q[i][3],*q[i][:3]]+(list(base+tr[i]) if ht else [])))
    for m,s,per in(('A',1,1),('B',-1,1),('C',1,.5)):
        # whole or half turns; the half-turn ring has 2 texture repeats so it still loops
        k=9; f.append(f'anim HM Mist {m}| {T} {k} 0')
        for i in range(k): a=s*per*np.pi*i/(k-1); f.append('%.6f %.6f 0 0 %.6f'%(T*i/(k-1),np.cos(a),np.sin(a)))
    open(HM+f'/build/nif/{out}.txt','w').write('\n'.join(f)+'\n'); print(subprocess.run([HM+'/build/mknif',HM+f'/build/nif/{out}.txt',HM+f'/mod/meshes/hatman/{out}.nif'],capture_output=True,text=True).stdout.strip(), 'verts',len(sk[0]),len(cl[0]),'bones',len(sk[4]),len(cl[4]))
def potnif():
    f=['root CureCommonDisease| 194','inv 0 0 0 1.5']
    L=np.concatenate([[0],np.cumsum(np.hypot(np.diff(bp[0]),np.diff(bp[1])))])/np.hypot(np.diff(bp[0]),np.diff(bp[1])).sum()
    P,N,U,F=tess(bottle,36,34)
    if (N*(P*[1,1,0])).sum()<0:N=-N;F=F[:,::-1]
    # cork cap
    n=len(P);r=1.35;t=np.linspace(0,TAU,25)[:-1];cap=np.concatenate([[[0,0,14.8]],np.stack([np.sin(t)*r,np.cos(t)*r,0*t+14.8],1)]);P=np.concatenate([P,cap]);N=np.concatenate([N,np.tile([0,0,1.],(25,1))]);U=np.concatenate([U,[[.5,.975]],np.stack([.5+.02*np.sin(t),.975+.02*np.cos(t)],1)]);F=np.concatenate([F,[[n,n+1+(i+1)%24,n+1+i] for i in range(24)]])
    P=(P-[0,0,7.4])*.92
    shape(f,'CureCommonDisease:0','CureCommonDisease','lit',TX+'hm_potion.dds',TX+'hm_potion_n.dds',0x82400301,0x8011,0,0,90,1.6,(0,0,0,1),1,0,P,N,U,F)
    f.append('box 3.75 3.75 6.8 1.0 493553910')
    open(HM+'/build/nif/p.txt','w').write('\n'.join(f)+'\n');print(subprocess.run([HM+'/build/mknif',HM+'/build/nif/p.txt',HM+'/mod/meshes/hatman/curecommondisease.nif'],capture_output=True,text=True))
    # the pharmacist's handbill: a folded sheet with the same collision set-up
    f=['root HatManHandbill| 194','inv 1571 0 0 1.0'];g=np.linspace(-1,1,9);X,Y=np.meshgrid(g*6,g*8,indexing='ij');Z=.35+.45*np.abs(np.sin(X*.5))*np.cos(Y*.2);P=np.stack([X,Y,Z],-1).reshape(-1,3);U=np.stack([(X/6+1)/2,1-(Y/8+1)/2],-1).reshape(-1,2);i=np.arange(81).reshape(9,9);a,b,c,d=i[:-1,:-1].ravel(),i[1:,:-1].ravel(),i[1:,1:].ravel(),i[:-1,1:].ravel()
    TF=np.concatenate([np.stack([a,b,c],1),np.stack([a,c,d],1)]);TF=np.concatenate([TF,TF[:,::-1]+81]);U2=np.stack([(X/6+1)/2,(Y/8+1)/2],-1).reshape(-1,2);P=np.concatenate([P,P-[0,0,.12]]);U=np.concatenate([U,U2])
    shape(f,'HatManHandbill:0','HatManHandbill','lit',TX+'hm_handbill.dds',TX+'hm_handbill_n.dds',0x82400301,0x8001,0,0,20,.1,(0,0,0,1),1,0,P,np.concatenate([np.tile([0,0,1.],(81,1)),np.tile([0,0,-1.],(81,1))]),U,TF);f.append('box 6 8 .5 0.3 493553910')
    open(HM+'/build/nif/h.txt','w').write('\n'.join(f)+'\n');print(subprocess.run([HM+'/build/mknif',HM+'/build/nif/h.txt',HM+'/mod/meshes/hatman/handbill.nif'],capture_output=True,text=True).stdout)
if __name__=="__main__":
    hatnif('idle','hatman_watch');hatnif('reach','hatman_reach');hatnif('loom','hatman_loom');hatnif('idle','hatman_loadscreen',center=True);potnif()
