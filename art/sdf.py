import os,sys;HM=os.environ.get("HATMAN_ROOT") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from skimage.measure import marching_cubes
from scipy.ndimage import map_coordinates
rng=np.random.default_rng(7)
_N=rng.random((64,64,64)).astype(np.float32)
def noise(P,f,off=0):
    q=[(p*f+off)%64 for p in P]
    return map_coordinates(_N,[a.ravel() for a in q],order=1,mode='grid-wrap').reshape(P[0].shape)*2-1
def fbm(P,f,o=3,off=0): return sum(noise(P,f*2**i,off+i*11.3)*.5**i for i in range(o))
def ell(P,c,r):
    x,y,z=[(p-a)/b for p,a,b in zip(P,c,r)]; k0=np.sqrt(x*x+y*y+z*z)+1e-6
    k1=np.sqrt((x/r[0])**2+(y/r[1])**2+(z/r[2])**2)+1e-6
    return k0*(k0-1)/k1
def cap(P,a,b,r1,r2=None):
    r2=r1 if r2 is None else r2; a=np.array(a,float);b=np.array(b,float);d=b-a
    v=[p-q for p,q in zip(P,a)]; h=np.clip((v[0]*d[0]+v[1]*d[1]+v[2]*d[2])/(d@d),0,1)
    return np.sqrt(sum((vv-h*dd)**2 for vv,dd in zip(v,d)))-(r1+(r2-r1)*h)
def su(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b+(a-b)*h-k*h*(1-h)
def ss(a,b,k): return -su(-a,b,k)       # a minus b
def grid(lo,hi,s):
    ax=[np.arange(l,h+s,s,dtype=np.float32) for l,h in zip(lo,hi)]
    return ax,np.meshgrid(*ax,indexing='ij')
def mesh(D,ax,s):
    v,f,_,_=marching_cubes(D,0,spacing=(s,)*3); return v+np.array([a[0] for a in ax]),f[:,::-1]
def head(s=.22):
    ax,P=grid((-10,-12,118),(10,12.5,158),s); X,Y,Z=P; S=[np.abs(X),Y,Z]
    d=ell(P,(0,-1,148),(6.9,8.8,8.2))
    d=su(d,ell(P,(0,3.0,140.5),(5.3,5.4,8)),2)
    d=su(d,ell(P,(0,4.6,131.3),(3.1,3.7,3.0)),1.8)
    d=su(d,cap(S,(4.2,-.4,139),(1.9,5.6,130.8),1.35,1.0),2.2)
    d=su(d,ell(P,(0,2.6,135.5),(4.7,5.3,4.4)),1.6)
    d=su(d,cap(S,(5.0,1.5,141.6),(3.2,6.6,140.4),1.05,.9),1.8)
    d=su(d,cap(S,(4.5,5.6,146.8),(1.2,7.7,146.0),1.2,1.0),1.8)
    d=su(d,cap(P,(0,7.8,145.5),(0,9.4,140.9),.75,.95),.9)
    n=cap(P,(0,-2.2,118),(0,-1.2,137),3.5,3.9)
    n=su(n,cap(S,(3.2,1.6,119),(4.4,-1.8,138),.75,.8),.8)
    n=su(n,cap(P,(0,2.2,120),(0,2.6,130),.9,1.1),.9)
    d=su(d,n,1.6)
    d=ss(d,ell(S,(2.85,8.3,143.3),(2.0,2.7,1.75)),.7)       # sockets
    d=ss(d,ell(S,(6.7,4.2,136.8),(2.1,3.3,3.6)),2)         # hollow cheeks
    d=ss(d,ell(S,(8.4,3,147.5),(2.1,3.4,3.4)),2)           # temples
    d=ss(d,ell(S,(.62,10.2,140.3),(.38,1.1,.9)),.25)         # nostril slits
    # mouth: a seam that runs too far back, with a real cavity behind it
    zm=135.3+.018*np.minimum(S[0],5)**2
    lip=np.maximum(np.abs(Z-zm)-.13, S[0]-4.75); lip=np.maximum(lip,-(Y-1.5))
    cav=ell(P,(0,3.6,135.3),(3.7,3.7,1.75))
    d=np.maximum(d,-np.minimum(cav,lip))
    # stitched wrinkles: vertical pulls across the mouth, crow lines round the eyes
    nearm=np.exp(-((Z-zm)/1.7)**2)*(Y>2)
    d+=nearm*.13*np.sin(np.arctan2(X,Y-1)*46+1.5*noise(P,.5))
    d+=.16*fbm([X*1.0,Y*1.0,Z*2.4],.32,4)*(1-.5*nearm)
    er=np.sqrt((S[0]-2.85)**2+(Z-143.3)**2); d+=.035*np.exp(-((er-2.7)/1.0)**2)*np.sin(er*8+2*noise(P,.6))
    d=np.maximum(d,118.6-Z)
    return mesh(d,ax,s)
def teeth():
    V=[];F=[];lab=[];o=0
    def tooth(c,w,h,dp,ang,up,l):
        nonlocal o
        ax,P=grid((-1,-1,-2),(1,1,2),.11); X,Y,Z=P
        t=Z/h; wd=w*(1-.18*(t if up else -t)); q=[np.abs(X)/wd,np.abs(Y)/dp,np.abs(Z)/h]
        d=((q[0]**5+q[1]**4+q[2]**7)**(1/5)-1)*.5
        v,f=mesh(d,ax,.11); ca,sa=np.cos(ang),np.sin(ang)
        x=v[:,0]*ca-v[:,1]*sa;y=v[:,0]*sa+v[:,1]*ca
        v=np.stack([x+c[0],y+c[1],v[:,2]+c[2]],1); V.append(v);F.append(f+o);lab.append(np.full(len(v),l));o+=len(v)
    r=np.random.default_rng(2)
    for up in(1,0):
        n=13 if up else 12
        for i in range(n):
            a=(i-(n-1)/2)*(.215 if up else .222); R=(3.35,3.75) if up else (3.1,3.5)
            c=(R[0]*np.sin(a)*1.08,2.3+R[1]*np.cos(a),(136.15 if up else 134.55)+r.uniform(-.12,.12))
            tooth(c,.38 if abs(i-(n-1)/2)<1.5 else .32,.95+r.uniform(-.08,.12),.34,-a,up,1-up)
    return np.concatenate(V),np.concatenate(F),np.concatenate(lab)
# --- hands: joints are shared with the rig
def hand_joints(side):
    W=np.array([side*25.6,1.0,66.0]); J={}
    for k in range(4):
        sp=(k-1.5); y=1.4+(-sp)*1.75            # index at the front
        base=W+[side*(.2+.12*abs(sp)),y-1.0+.0,-8.6+.45*abs(sp-.3)]
        L=[8.4,7.4,6.4] if k in(1,2) else ([7.6,6.7,5.9] if k==0 else [6.2,5.6,5.2])
        pts=[base]; ang=.07
        for j,l in enumerate(L):
            ang+=[.10,.17,.16][j]; dr=np.array([-side*np.sin(ang)*.9,-sp*.05,-np.cos(ang)]); pts.append(pts[-1]+dr/np.linalg.norm(dr)*l)
        J[k]=pts
    t=W+[-side*.8,2.6,-3.6]; J[4]=[t,t+np.array([-side*1.4,2.9,-3.6]),t+np.array([-side*2.2,4.0,-8.2]),t+np.array([-side*2.4,4.2,-12.6])]
    return W,J
def hand(side,s=.2):
    W,J=hand_joints(side); lo=W+[-7 if side>0 else -4,-7,-34];hi=W+[4 if side>0 else 7,10,14]
    ax,P=grid(lo,hi,s); d=cap(P,W+[0,0,12],W,2.0,1.35)
    for k in range(4):
        d=su(d,cap(P,W+[0,(1.5-k)*.6,-.5],J[k][0],.95,.75),.7)
    d=su(d,cap(P,W,J[4][0],1.1,.9),.9)
    for k,p in J.items():
        r=[.78,.6,.5,.12]
        for j in range(3): d=su(d,cap(P,p[j],p[j+1],r[j]*.86,r[j+1]*(.86 if j<2 else 1)),.25)
        for j in range(3): d=su(d,ell(P,p[j],(r[j]*1.18,)*3),.35)   # knuckles
    d+=.06*fbm([P[0]*1.5,P[1]*1.5,P[2]*3],.5,3)
    return mesh(d,ax,s)
def torso(s=.4):
    ax,P=grid((-15,-9,66),(15,11,124),s);X,Y,Z=P;S=[np.abs(X),Y,Z]
    d=ell(P,(0,-1,104),(10,6.2,19)); d=su(d,ell(P,(0,-2,80),(6.5,4.2,15)),4)
    d=ss(d,ell(P,(0,7.0,84),(6.5,5.5,12)),3)
    d=su(d,cap(P,(0,5.6,116),(0,6.0,97),1.1,.8),1)
    for i in range(9):
        z0=117-i*4.1
        for j in range(6):
            a0=.12+j*.33;a1=a0+.33; g=lambda a:(10.2*np.sin(a)*(1-.012*i),-1+6.9*np.cos(a),z0-2.2*np.sin(a)-i*.35*(1-np.cos(a)))
            d=su(d,cap(S,g(a0),g(a1),.8),.7)
    d=su(d,cap(S,(1,5.4,118),(11,2,121),1.1),1)
    d+=.2*fbm(P,.25,3)
    return mesh(d,ax,s)
if __name__=="__main__":
    out={}
    out['head_v'],out['head_f']=head(); out['teeth_v'],out['teeth_f'],out['teeth_l']=teeth()
    out['handR_v'],out['handR_f']=hand(1); out['handL_v'],out['handL_f']=hand(-1); out['torso_v'],out['torso_f']=torso()
    np.savez(HM+'/art/sculpt.npz',**out); print({k:v.shape for k,v in out.items()})
