import os,sys;HM=os.environ.get("HATMAN_ROOT") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
"""The Dispensary. Geometry (by room and material), collision hulls and object placements from one description."""
import numpy as np,sys,json,pickle
sys.path.insert(0,HM+'/art')
from parts import hat,HATP,bottle,tess,TAU,R as Rot,sstep,noise
SC=dict(stone=170.,floor=190.,wood=90.,brass=60.,syrup=240.,linen=110.,wax=40.,blackdoor=120.,syrupbottle=1.,hat=1.)
ST,WO,CL=1570821952,500811281,617099282
class Room:
    def __init__(s,n):s.n=n;s.m={};s.h=[]
    def add(s,mat,P,N,U,F):
        L=s.m.setdefault(mat,[[],[],[],[],0]);L[0].append(P);L[1].append(N);L[2].append(U);L[3].append(F+L[4]);L[4]+=len(P)
    def quad(s,mat,o,a,b,n,t=44,uv0=None,jit=0):
        """parallelogram o + u*a + v*b, normal n, tessellated so baked shading has somewhere to live"""
        o,a,b,n=[np.array(x,float) for x in(o,a,b,n)];la,lb=np.linalg.norm(a),np.linalg.norm(b);nu,nv=max(1,int(np.ceil(la/t))),max(1,int(np.ceil(lb/t)));u,v=np.meshgrid(np.linspace(0,1,nu+1),np.linspace(0,1,nv+1),indexing='ij');P=o+u[...,None]*a+v[...,None]*b;P=P.reshape(-1,3)
        ax=int(np.argmax(np.abs(n)));k=SC[mat];U=np.stack([P[:,1] if ax==0 else P[:,0],-P[:,2] if ax!=2 else P[:,1]],1)/k
        if mat=='wood' and lb>la: U=U[:,::-1] if ax!=2 or True else U
        i=np.arange((nu+1)*(nv+1)).reshape(nu+1,nv+1);A,B,C,D=i[:-1,:-1].ravel(),i[1:,:-1].ravel(),i[1:,1:].ravel(),i[:-1,1:].ravel();F=np.concatenate([np.stack([A,B,C],1),np.stack([A,C,D],1)])
        if np.dot(np.cross(a,b),n)<0:F=F[:,::-1]
        s.add(mat,P,np.tile(n/np.linalg.norm(n),(len(P),1)),U,F)
    def box(s,mat,lo,hi,rot=0,at=(0,0,0),skip='',col=None,t=44):
        lo,hi=np.array(lo,float),np.array(hi,float);d=hi-lo;q=Rot('z',rot);T=lambda p:q@np.array(p,float)+at
        fs={'x':((hi[0],lo[1],lo[2]),(0,d[1],0),(0,0,d[2]),(1,0,0)),'X':((lo[0],lo[1],lo[2]),(0,d[1],0),(0,0,d[2]),(-1,0,0)),'y':((lo[0],hi[1],lo[2]),(d[0],0,0),(0,0,d[2]),(0,1,0)),'Y':((lo[0],lo[1],lo[2]),(d[0],0,0),(0,0,d[2]),(0,-1,0)),'z':((lo[0],lo[1],hi[2]),(d[0],0,0),(0,d[1],0),(0,0,1)),'Z':((lo[0],lo[1],lo[2]),(d[0],0,0),(0,d[1],0),(0,0,-1))}
        for k,(o,a,b,n) in fs.items():
            if k not in skip:s.quad(mat,T(o),q@np.array(a,float),q@np.array(b,float),q@np.array(n,float),t)
        if col:s.hull([T((x,y,z)) for x in(lo[0],hi[0]) for y in(lo[1],hi[1]) for z in(lo[2],hi[2])],col)
    def hull(s,pts,mat=ST):
        from scipy.spatial import ConvexHull
        P=np.array(pts,float);H=ConvexHull(P);pl=[]
        for e in H.equations:
            if not any(np.abs(e-x).max()<1e-3 for x in pl):pl.append(e)
        s.h.append((mat,P[H.vertices],np.array(pl)))
    def surf(s,mat,fn,nu,nv,at=(0,0,0),rot=0,sc=1,ctr=None,tilt=None,uvs=(1,1)):
        P,N,U,F=tess(fn,nu,nv)
        c=P.mean(0) if ctr is None else np.array(ctr)
        q=Rot('z',rot) if tilt is None else Rot('z',rot)@tilt
        if hasattr(sc,'__len__'):sc=np.array(sc,float);N=N/sc;N/=np.linalg.norm(N,axis=1,keepdims=True)
        s.add(mat,((P-HATP if fn is hat else P)*sc)@q.T+at,N@q.T,U*uvs,F)
    def lathe(s,mat,pr,at,n=24,uv=(3,1)):
        r=np.array([p[0] for p in pr],float);z=np.array([p[1] for p in pr],float);L=np.concatenate([[0],np.cumsum(np.hypot(np.diff(r),np.diff(z)))])
        # hard edges: each profile segment gets its own verts
        for a in range(len(pr)-1):
            t=np.linspace(0,TAU,n+1);dr,dz=r[a+1]-r[a],z[a+1]-z[a];l=np.hypot(dr,dz)
            if l<1e-6:continue
            P=np.stack([np.stack([np.sin(t)*x,np.cos(t)*x,0*t+y],1) for x,y in((r[a],z[a]),(r[a+1],z[a+1]))],1).reshape(-1,3);N=np.stack([np.sin(t)*dz/l,np.cos(t)*dz/l,0*t-dr/l],1).repeat(2,0);U=np.stack([(t/TAU*uv[0]).repeat(2),np.tile([L[a],L[a+1]],n+1)/SC[mat]*uv[1]],1);i=np.arange(n)*2;F=np.concatenate([np.stack([i,i+3,i+2],1),np.stack([i,i+1,i+3],1)])
            fn=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]);bad=(fn*N[F[:,0]]).sum(1)<0;F[bad]=F[bad][:,::-1];s.add(mat,P+at,N,U,F)
REFS=[];LIGHTS=[];TAKE=0
def ref(base,p,rot=0.,scale=1.,**k):REFS.append(dict(base=base,p=[float(x) for x in p],rot=float(rot),scale=scale,**k))
def light(p,kind,radius,**k):LIGHTS.append(dict(p=[float(x) for x in p],kind=kind,radius=radius,**k))
rg=np.random.default_rng(12);WT=16.
def lowbottle(rm,at,rot=0):rm.surf('syrupbottle',bottle,12,13,at,rot,.92)
def lowhat(rm,at,rot=0,sc=1.,tilt=None):rm.surf('hat',hat,26,18,at,rot,sc,tilt=tilt)
def walls(rm,x0,x1,y0,y1,z,h,front=None,back=None,mat='stone'):
    """interior shell. front/back=(cx,w,dh,dz): opening in the y1/y0 wall, dz lifts its sill"""
    rm.quad('floor',(x0,y0,z),(x1-x0,0,0),(0,y1-y0,0),(0,0,1),40);rm.hull([(x,y,q) for x in(x0-WT,x1+WT) for y in(y0-WT,y1+WT) for q in(z-24,z)])
    rm.quad(mat,(x0,y0,z+h),(x1-x0,0,0),(0,y1-y0,0),(0,0,-1))
    for x,n in((x0,1),(x1,-1)):rm.quad(mat,(x,y0,z),(0,y1-y0,0),(0,0,h),(n,0,0));rm.hull([(a,y,q) for a in((x-24*n),x) for y in(y0-WT,y1+WT) for q in(z,z+h)])
    for y,n,op in((y1,-1,front),(y0,1,back)):
        c=lambda a,b,p,q:rm.hull([(xx,yy,qq) for xx in(a,b) for yy in(y,y-WT*n) for qq in(p,q)])
        if not op:rm.quad(mat,(x0,y,z),(x1-x0,0,0),(0,0,h),(0,n,0));c(x0,x1,z,z+h);continue
        cx,w,dh,*_=op;l,r=cx-w/2,cx+w/2
        for a,b,p,q in((x0,l,z,z+h),(r,x1,z,z+h),(l,r,z+dh,z+h)):
            if b-a>.5 and q-p>.5:rm.quad(mat,(a,y,p),(b-a,0,0),(0,0,q-p),(0,n,0));c(a,b,p,q)
        # half of the jamb belongs to each room
        yy=y-WT*n;ys=(min(y,yy),max(y,yy))
        for x,m in((l,1),(r,-1)):rm.quad(mat,(x,ys[0],z),(0,WT,0),(0,0,dh),(m,0,0))
        rm.quad(mat,(l,ys[0],z+dh),(w,0,0),(0,WT,0),(0,0,-1));rm.quad('floor',(l,ys[0],z),(w,0,0),(0,WT,0),(0,0,1))
        # timber frame, with his hat over the lintel
        for x in(l-11,r):rm.box('wood',(x,min(y,y+7*n),z),(x+11,max(y,y+7*n),z+dh+12),skip='Z')
        rm.box('wood',(l-16,min(y,y+9*n),z+dh),(r+16,max(y,y+9*n),z+dh+13))
        lowhat(rm,(cx,y+5*n,z+dh+15),0,(1.5*w/110+.3,.35,1.5*w/110+.3))
def corridor(rm,x0,x1,y0,y1,z0,z1,h,dh=None):
    d=y1-y0
    if dh:rm.quad('stone',(x0,y0,z0+dh),(x1-x0,0,0),(0,0,h-dh),(0,1,0))
    up=np.array([0,z0-z1,d])/np.hypot(z0-z1,d);rm.quad('floor',(x0,y0,z0),(x1-x0,0,0),(0,d,z1-z0),up,40);rm.quad('stone',(x0,y0,z0+h),(x1-x0,0,0),(0,d,z1-z0),-up)
    rm.hull([(x,y,z+q) for x in(x0-WT,x1+WT) for y,z in((y0,z0),(y1,z1)) for q in(-24,0)])
    lo,hi=min(z0,z1),max(z0,z1)+h
    for x,n in((x0,1),(x1,-1)):rm.quad('stone',(x,y0,lo),(0,d,0),(0,0,hi-lo),(n,0,0));rm.hull([(a,y,q) for a in(x-24*n,x) for y in(y0,y1) for q in(lo,hi)])
    for f in np.arange(.5/round(d/130),1,1/round(d/130)):
        y=y0+f*d;z=z0+f*(z1-z0)
        for x,n in((x0,1),(x1,-1)):rm.box('wood',(min(x,x+9*n),y-6,z-6),(max(x,x+9*n),y+6,z+h-10),skip='Z')
        rm.box('wood',(x0,y-7,z+h-13),(x1,y+7,z+h),skip='z')
def skirting(rm,x0,x1,y0,y1,z,beams,h,w=12):
    for x,n in((x0,1),(x1,-1)):rm.box('wood',(min(x,x+4*n),y0,z),(max(x,x+4*n),y1,z+9),skip='Z')
    for y in beams:
        rm.box('wood',(x0,y-w/2,z+h-16),(x1,y+w/2,z+h),skip='z')
        for x,n in((x0,1),(x1,-1)):rm.box('wood',(min(x,x+w*n),y-w/2,z),(max(x,x+w*n),y+w/2,z+h-16),skip='zZ',col=WO)
def candles(rm,at,n=4,lit=True,seed=0):
    r=np.random.default_rng(seed);x,y,z=at
    for i in range(n):
        a=r.uniform(0,TAU);d=r.uniform(2,7) if i else 0;h=r.uniform(4,13);q=r.uniform(1.1,1.8);p=(x+np.cos(a)*d,y+np.sin(a)*d,z);rm.lathe('wax',[(q*1.7,0),(q*1.1,.8),(q,h),(q*.75,h-.3),(.01,h-.7)],p,10,(1,1))
        rm.quad('blackdoor',(p[0]-.12,p[1],z+h-.7),(.24,0,0),(0,0,1.4),(0,1,0));ref('HatMan_Flame',(p[0],p[1],z+h+1.6),r.uniform(0,6))
def shelf(rm,x,y,z,rot,w=120,h=128,lv=4,fill=.85,seed=0,take=(),deep=15):
    """backs onto a wall; local +Y faces the room"""
    q=Rot('z',rot);r=np.random.default_rng(seed);at=(x,y,z);B=lambda lo,hi,**k:rm.box('wood',lo,hi,rot,at,**k)
    for sx in(-w/2,w/2-4):B((sx,0,0),(sx+4,deep,h),skip='Z')
    B((-w/2,0,0),(w/2,1.5,h),skip='YZ');B((-w/2-3,-0,h),(w/2+3,deep+2,h+5));rm.hull([q@np.array(p,float)+at for p in[(a,b,c) for a in(-w/2,w/2) for b in(0,deep) for c in(0,h)]],WO)
    n=0
    for l in range(lv):
        zz=8+l*(h-14)/lv;B((-w/2+4,1,zz-3),(w/2-4,deep-.5,zz))
        for i in range(int((w-14)/9.6)):
            px=-w/2+10+i*9.6
            if (l,i) in take:p=q@np.array([px,deep*.6,zz+6.95])+at;ref('HatMan_SacredSyrup',p,rot+r.uniform(-.4,.4));continue
            if r.random()<fill:
                p=q@np.array([px+r.uniform(-.6,.6),deep*.33+(0 if r.random()<.7 else 3),zz])+at;lowbottle(rm,p,-rot+r.uniform(-.7,.7) if 0 else r.uniform(0,6))
def table(rm,lo,hi,z,h,mat='wood'):
    rm.box(mat,(lo[0],lo[1],z+h-5),(hi[0],hi[1],z+h),col=None)
    for a in(lo[0]+3,hi[0]-9):
        for b in(lo[1]+3,hi[1]-9):rm.box(mat,(a,b,z),(a+6,b+6,z+h-5),skip='zZ')
    rm.hull([(a,b,c) for a in(lo[0],hi[0]) for b in(lo[1],hi[1]) for c in(z,z+h)],WO)
def barrel(rm,x,y,z,open_=True,s=1.):
    pr=[(13,0),(16.5,10),(17.5,20),(16.5,31),(14,41)];rm.lathe('wood',[(a*s,b*s) for a,b in pr]+([(12.4*s,41*s),(12.4*s,35*s)] if open_ else [(.01,41*s)]),(x,y,z),18,(4,1))
    for b in(7,33):rm.lathe('brass',[((16.4 if b==7 else 16.6)*s,b*s),((17.2 if b==7 else 17)*s,(b+1)*s),((16.9)*s,(b+3)*s)],(x,y,z),18)
    if open_:rm.lathe('syrup',[(12.4*s,37*s),(.01,37.6*s)],(x,y,z),18,(1,1))
    t=np.linspace(0,TAU,9)[:-1];rm.hull([(x+np.cos(a)*16*s,y+np.sin(a)*16*s,z+c*s) for a in t for c in(0,41)],WO)
def note(p,which,rot=0.):ref('HatMan_Note%d'%which,p,rot)
def build():
    global REFS,LIGHTS;REFS.clear();LIGHTS.clear();A=[]
    # ---- ONE: the shop. Clean, warm, nearly reasonable.
    r=Room('one');z=0;walls(r,-190,190,0,440,z,232,front=(0,112,150));skirting(r,-190,190,0,440,z,(110,330),232)
    for i,(x,y,a) in enumerate(((-189.5,60,-np.pi/2),(-189.5,215,-np.pi/2),(-189.5,372,-np.pi/2),(189.5,215,np.pi/2),(189.5,372,np.pi/2))):shelf(r,x,y,z,a,seed=i+1,take={0:((1,3),(2,7)),1:((2,2),(1,6),(1,9)),3:((2,5),(1,1)),4:((2,8),)}.get(i,()),w=(100 if i==0 else 130))
    table(r,(-62,240),(62,276),z,48);candles(r,(-50,258,48),4,seed=1);candles(r,(150,60,z),5,seed=2);note((22,256,49),1,.2)
    for i,x in enumerate((-20,-8,4,46)):ref('HatMan_SacredSyrup',(x,250+3*(i%2),48+6.95),i)
    barrel(r,140,30,z);barrel(r,160,410,z,False);barrel(r,-150,410,z)
    light((0,250,120),'warm',520);light((130,70,60),'warm',300);A.append(r)
    ref('HatMan_ExitDoor',(0,3,z),0.,name='ExitDoor',persist=True);ref('XMarker',(0,70,z+4),0.,name='EntryMarker',persist=True)
    r=Room('hall1');corridor(r,-56,56,456,776,0,-84,176,150);candles(r,(-44,640,-48.3),3,seed=3);light((0,630,60),'warm',260);A.append(r)
    # ---- TWO: the ward. Every pillow has a hat on it.
    r=Room('two');z=-84;y0,y1=792,1296;walls(r,-270,270,y0,y1,z,270,front=(160,100,172),back=(0,112,176));skirting(r,-270,270,y0,y1,z,(y0+100,y0+260,y0+420),270)
    for i,(x,y) in enumerate([(s*212,y0+k) for k in(60,180,340,452) for s in(-1,1)]):
        s=np.sign(x)
        if s>0 and y>y1-100:continue
        r.box('wood',(x-52,y-26,z),(x+52,y+26,z+18),skip='Z',col=WO);r.box('linen',(x-49,y-24,z+18),(x+49,y+24,z+25),skip='Z');r.box('wood',(x+s*50-2,y-28,z),(x+s*50+2,y+28,z+48),skip='Z');r.box('linen',(x+s*36-10,y-17,z+25),(x+s*36+10,y+17,z+31),skip='Z');lowhat(r,(x+s*35,y,z+32.6),rg.uniform(0,6))
        for k in range(3):
            if rg.random()<.75:lowbottle(r,(x-s*rg.uniform(60,78),y+rg.uniform(-24,24),z),rg.uniform(0,6))
        if i in(1,2,5):ref('HatMan_SacredSyrup',(x-s*30,y+6,z+25+6.95),i)
    # a gutter of syrup down the middle, stone kerbs you can step over
    for x in(-17,13):r.box('stone',(x,y0+40,z),(x+4,y1-70,z+5),skip='Z')
    r.quad('syrup',(-13,y0+40,z+3.2),(26,0,0),(0,y1-y0-110,0),(0,0,1));r.box('stone',(-17,y0+36,z),(17,y0+40,z+5),skip='Z');r.box('stone',(-17,y1-70,z),(17,y1-66,z+5),skip='Z')
    note((-190,y0+182,z+26),2,1.2);candles(r,(-120,y0+20,z),5,seed=4);candles(r,(90,y1-20,z),4,seed=5);light((0,y0+140,z+130),'warm',430);light((40,y1-110,z+90),'pink',470);A.append(r)
    r=Room('hall2');corridor(r,110,210,1312,1692,-84,-190,212,172);light((160,1500,0),'pink',260)
    for k in range(9):lowbottle(r,(rg.choice([118,202]),1340+k*38,-84-106*(28+k*38)/380),rg.uniform(0,6))
    A.append(r)
    # ---- THREE: the cloakroom. Nobody has collected their hat.
    r=Room('three');z=-190;y0,y1=1708,2212;walls(r,-300,300,y0,y1,z,330,front=(-180,92,205),back=(160,100,212));skirting(r,-300,300,y0,y1,z,(y0+126,y0+378),330)
    for s in(-1,1):
        for row,zz in enumerate((96,150,204)):
            r.box('wood',(min(s*300,s*296),y0+20,z+zz+8),(max(s*300,s*296),y1-20,z+zz+13))
            for k in range(8):
                y=y0+42+k*60+rg.uniform(-5,5)
                if abs(y-(y0+126))<16 or abs(y-(y0+378))<16 or rg.random()<.1:continue
                lowhat(r,(s*290,y,z+zz),0,rg.uniform(.85,1.05),tilt=Rot('y',s*-(1.25+rg.uniform(-.12,.12))))
    for i in range(34):
        x,y=rg.uniform(-250,250),rg.uniform(y0+30,y1-30);zz=z+rg.uniform(190,285);lowhat(r,(x,y,zz),rg.uniform(0,6),rg.uniform(.8,1.3),tilt=Rot('x',rg.uniform(-.25,.25)));r.box('blackdoor',(x-.3,y-.3,zz+15),(x+.3,y+.3,z+330),skip='zZ',t=400)
    table(r,(-70,y0+220),(70,y0+262),z,44);lowhat(r,(-34,y0+241,z+45.6),1);note((12,y0+242,z+45),3,-.3)
    for i,(x,y) in enumerate(((40,236),(52,250),(28,232))):ref('HatMan_SacredSyrup',(x,y0+y,z+44+6.95),i)
    shelf(r,60,y1-.5,z,np.pi,w=150,seed=21,take=((1,4),(2,10)));barrel(r,240,y1-40,z);barrel(r,204,y1-34,z,False);candles(r,(56,y0+256,z+44),2,seed=6);candles(r,(-262,y0+30,z),5,seed=7);light((0,y0+240,z+140),'warm',440);light((200,y1-90,z+70),'pink',360);A.append(r)
    r=Room('hall3');corridor(r,-226,-134,2228,2608,-190,-300,250,205);light((-180,2420,-90),'cold',260);A.append(r)
    # ---- FOUR: the gallery. They are only statues.
    r=Room('four');z=-300;y0,y1=2624,3400;walls(r,-330,330,y0,y1,z,390,front=(0,80,300),back=(-180,92,250));skirting(r,-330,330,y0,y1,z,(y0+194,y0+388,y0+582),390,16)
    for s in(-1,1):
        x0,x1=sorted((s*150,s*262));r.box('stone',(x0-8,y0+110,z),(x0,y1-60,z+14),skip='Z',col=ST);r.box('stone',(x1,y0+110,z),(x1+8,y1-60,z+14),skip='Z',col=ST);r.box('stone',(x0-8,y0+102,z),(x1+8,y0+110,z+14),skip='Z',col=ST);r.box('stone',(x0-8,y1-60,z),(x1+8,y1-52,z+14),skip='Z',col=ST);r.quad('syrup',(x0,y0+110,z+9),(112,0,0),(0,y1-y0-170,0),(0,0,1))
        for k in range(4):
            y=y0+150+k*150;r.lathe('stone',[(24,0),(24,14),(20,17),(17,24),(15,250),(19,262),(26,270),(26,390)],(s*118,y,z),14,(2,1));t=np.linspace(0,TAU,9)[:-1];r.hull([(s*118+np.cos(a)*18,y+np.sin(a)*18,z+c) for a in t for c in(0,300)])
            ref('HatMan_Watching',(s*206,y+4,z+12),(np.pi/2 if s<0 else -np.pi/2),1.12,name=f'Watcher{k*2+(s>0)}',persist=True)
            candles(r,(s*118,y-30,z),3,seed=30+k+s)
    for i,(x,y) in enumerate(((-70,200),(64,330),(-58,560),(76,640))):ref('HatMan_SacredSyrup',(x,y0+y,z+6.95),i)
    note((40,y0+120,z+1),4,.5);light((0,y0+110,z+150),'pink',480);light((0,y0+400,z+110),'pink',520);light((0,y1-90,z+210),'cold',480);A.append(r)
    r=Room('hall4');corridor(r,-40,40,3416,3736,-300,-300,430,300);light((0,3580,-60),'cold',300);A.append(r)
    # ---- FIVE: the sanctum. He is bigger at home.
    r=Room('five');z=-300;y0,y1=3752,4632;walls(r,-440,440,y0,y1,z,600,back=(0,80,430));skirting(r,-440,440,y0,y1,z,(y0+220,y0+440,y0+660),600,20)
    cy=y0+590
    for i,(hw,hy,hh) in enumerate(((230,200,14),(196,166,28),(162,132,42))):r.box('stone',(-hw,cy-hy,z+hh-14),(hw,cy+hy,z+hh),skip='Z',col=ST)
    r.lathe('stone',[(100,0),(104,8),(84,14),(74,30),(96,46),(104,58),(98,60),(92,52),(92,46)],(0,cy+40,z+42),32,(6,1));r.lathe('syrup',[(93,53),(.01,53)],(0,cy+40,z+42),32,(1,1));t=np.linspace(0,TAU,13)[:-1];r.hull([(np.cos(a)*100,cy+40+np.sin(a)*100,z+c) for a in t for c in(42,100)])
    # the pedestal and dish for tribute
    r.lathe('stone',[(20,0),(18,5),(10,10),(8,34),(12,40),(12,42)],(0,cy-104,z+42),16,(2,1))
    for s in(-1,1):
        x0,x1=sorted((s*290,s*420));r.quad('syrup',(x0,y0+60,z+4),(130,0,0),(0,y1-y0-120,0),(0,0,1))
        for a,b,c,d in((x0-8,y0+52,x0,y1-52),(x1,y0+52,x1+8,y1-52),(x0,y0+52,x1,y0+60),(x0,y1-60,x1,y1-52)):r.box('stone',(a,b,z),(c,d,z+10),skip='Z')
        # syrup runs down the wall into the channel
        for k in range(3):
            y=y0+170+k*240;r.quad('syrup',(s*438.5,y-22,z+4),(0,44,0),(0,0,330+40*k),(-s,0,0));r.lathe('brass',[(10,0),(26,14),(28,26),(24,28),(22,20)],(s*430,y,z+326+40*k),16);candles(r,(s*262,y+40,z),4,seed=50+k+s*4)
        shelf(r,s*150,y1-.5,z,np.pi,w=200,h=170,lv=5,seed=60+s,take=((1,6),(2,12)))
        for k in range(12):lowbottle(r,(s*rg.uniform(110,220),cy+rg.uniform(-150,120),z+(42 if 0 else 28.) if abs(0) else z+14) if 0 else (s*rg.uniform(238,262),y0+rg.uniform(120,760),z),rg.uniform(0,6))
    lowhat(r,(0,cy+40,z+372),0,9.);[r.box('blackdoor',(x-1,yy-1,z+430),(x+1,yy+1,z+600),skip='zZ',t=400) for x,yy in((-60,cy-10),(60,cy-10),(0,cy+110))]
    ref('HatMan_Bowl',(0,cy-104,z+84),0.,name='Bowl',persist=True);ref('HatMan_Watching',(0,cy+40,z+94),np.pi,1.75,name='Host',persist=True);ref('HatMan_BowlSyrup',(0,cy-104,z+84),0.,name='BowlSyrup',persist=True,disabled=True)
    ref('HatMan_ExitDoor',(0,y1-3,z),np.pi,name='BackDoor',persist=True,disabled=True)
    candles(r,(-150,cy-120,z+42),6,seed=80);candles(r,(150,cy-120,z+42),6,seed=81);light((0,cy-20,z+190),'pink',760,name='FontLight',persist=True);light((0,cy+230,z+330),'cold',620);light((0,y0+150,z+200),'pink',560);A.append(r)
    out=[]
    for r in A:
        for m in r.m:
            L=r.m[m];r.m[m]=(np.concatenate(L[0]),np.concatenate(L[1]),np.concatenate(L[2]),np.concatenate(L[3]))
        out.append(dict(name=r.n,mesh=r.m,hulls=r.h))
    return out
if __name__=="__main__":
    o=build();pickle.dump(dict(rooms=o,refs=REFS,lights=LIGHTS),open(HM+'/build/dungeon.pkl','wb'))
    for r in o:print(r['name'],{m:(len(v[0]),len(v[3])) for m,v in r['mesh'].items()},'hulls',len(r['hulls']))
    from collections import Counter;print(Counter(x['base'] for x in REFS),len(LIGHTS),'lights')
