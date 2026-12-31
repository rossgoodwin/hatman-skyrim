import os,sys;HM=os.environ.get("HATMAN_ROOT") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
"""Cloth, hat, smoke, glow, potion textures, painted procedurally in each part's own surface space."""
import numpy as np,sys
sys.path.insert(0,HM+'/art')
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import gaussian_filter as G, map_coordinates
from parts import *
T=HM+'/art/tex/'; rng=np.random.default_rng(3)
def vn(h,w,fy,fx,oct=4,seed=0,wrap=True):
    r=np.random.default_rng(seed);o=np.zeros((h,w),np.float32);a=1;s=0
    for i in range(oct):
        ny,nx=max(2,int(fy*2**i)),max(2,int(fx*2**i)); g=r.random((ny,nx)).astype(np.float32)
        yy,xx=np.meshgrid(np.arange(h)*ny/h,np.arange(w)*nx/w,indexing='ij'); o+=a*map_coordinates(g,[yy,xx],order=3 if max(ny,nx)<600 else 1,mode='grid-wrap');s+=a;a*=.5
    return o/s
def nrm(h,sx=1.,sy=1.):
    gx=(np.roll(h,-1,1)-np.roll(h,1,1))*.5*sx; gy=(np.roll(h,-1,0)-np.roll(h,1,0))*.5*sy
    n=np.stack([-gx,-gy,np.ones_like(h)],-1); n/=np.linalg.norm(n,axis=-1,keepdims=True); return n*.5+.5
def save(a,f): Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8)).save(T+f)
S=2048
def cloth():
    H=np.zeros((S,S),np.float32);A=np.ones((S,S),np.float32);C=np.zeros((S,S,3),np.float32);Sp=np.zeros((S,S),np.float32)
    yy,xx=np.meshgrid(np.arange(S),np.arange(S),indexing='ij')
    weave=(np.sin(xx*TAU/5)*np.sin(yy*TAU/5)*.5+.5*np.sin((xx+yy)*TAU/10))*(.6+.8*vn(S,S,200,200,2,5))
    fuzz=vn(S,S,500,500,2,6); 
    for n,(fn,nu,nv,(u0,v0,u1,v1),cl) in SURF.items():
        a,b,c,d=int(v0*S),int(v1*S),int(u0*S),int(u1*S); h,w=b-a,d-c; y=np.linspace(0,1,h)[:,None]*np.ones((1,w)); x=np.ones((h,1))*np.linspace(0,1,w)
        big=vn(h,w,5,46 if n=='coat' else 24,4,hash(n)%99 if 0 else len(n)*7); med=vn(h,w,40,40,4,len(n)+1); worn=vn(h,w,9,9,5,len(n)+20); drag=vn(h,w,3,150,3,len(n)+8)
        hh=big*7+med*2.5+weave[a:b,c:d]*.33+drag*2.2
        # seams + stitches
        lines={'coat':[.25,.5,.75],'cape':[.5],'collar':[],'sleeveR':[.5],'sleeveL':[.5]}[n]
        for l in lines:
            q=np.abs(x-l)*w; hh-=3.2*np.exp(-(q/2.2)**2); hh+=2.2*np.exp(-((q-7)/2)**2)*(np.sin(y*h*TAU/22)>.0)
        e=np.minimum(x,1-x)*w if not cl else 1e3
        # frayed holes: threshold climbs toward the hem
        lo={'coat':.70,'cape':.66,'collar':2,'sleeveR':.80,'sleeveL':.80}[n]
        k=np.clip((y-lo)/(1-lo),0,1) if lo<1 else y*0; strands=vn(h,w,5,220 if n=='coat' else 120,3,len(n)+40); holes=vn(h,w,16,70 if n=='coat' else 40,4,len(n)+50)
        al=np.minimum(1.02-.62*k**2.2-(1-strands)*k*.55, 1.0)-np.where(holes>.62+.25*(1-k),1,0)*(k>.02)*.9
        al=G(al,.7); alpha=np.clip((al-.42)*5+.5,0,1)
        if cl==0: alpha*=np.clip((e-1+3*(vn(h,w,120,3,2,9)-.5))*1.0+0,0,1)
        edge=np.clip(1-G(alpha,5),0,1)
        val=.030+.030*worn+.018*med+.012*fuzz[a:b,c:d]+.05*np.clip(edge,0,.6)*alpha+.02*np.clip(big-.5,0,1)
        val*=(1-.35*np.clip(k,0,1))*.55
        dust=np.clip(worn-.55,0,1)*sstep(.3,1,y)
        col=np.stack([val*1.02+dust*.02,val*1.0+dust*.018,val*1.08+dust*.017],-1)
        H[a:b,c:d]=hh;A[a:b,c:d]=alpha;C[a:b,c:d]=col;Sp[a:b,c:d]=.10+.25*worn*med
    for n,(fn,nu,nv,(u0,v0,u1,v1),cl) in SURF.items():   # bleed each part's own edge outward so mips never sample a neighbour
        a,b,c,d=int(v0*S),int(v1*S),int(u0*S),int(u1*S)
        for i in range(1,10):
            for X in(C,A,Sp):
                if b-1+i<S: X[b-1+i,c:d]=0 if X is A and n!='collar' else X[b-1,c:d]
                if a-i>=0 and i<8: X[a-i,c:d]=X[a,c:d]
            if n!='collar': A[max(b-3,0):min(b+10,S),c:d]=0
    m=(C.sum(-1)==0); C[m]=.03; A[m]=0
    N=nrm(H,.55,.55); save(np.dstack([C**(1/2.2),A]),'cloth_d.png'); save(np.dstack([N,Sp]),'cloth_n.png')
def hatt():
    h,w=1024,1024; y=np.linspace(0,1,h)[:,None]*np.ones((1,w)); felt=vn(h,w,300,300,3,1); med=vn(h,w,12,12,5,2); st=vn(h,w,60,14,3,4)
    L=np.concatenate([[0],np.cumsum(np.hypot(np.diff(hp[0]),np.diff(hp[1])))]);hh=np.interp(y*L[-1],L,hp[1]);r=np.interp(y*L[-1],L,hp[0]); top=y>.55
    band=((hh>1.4)&(hh<5.4)&(r<10.9)&(y>.5)).astype(np.float32); band=G(band,1.2)
    H=felt*1.6+med*7+st*1.5; H=H*(1-band)+band*(8+np.sin(y*h*TAU/7)*.5+med*2)
    edge=np.exp(-((r-25.2)/.5)**2)
    val=.026+.022*med+.012*felt+.05*edge*med+.02*np.clip(st-.6,0,1); val=val*(1-band)+band*(.012+.012*med)
    val*=.6; sp=(.10+.15*med)*(1-band)+band*(.45+.3*st)
    save(np.dstack([np.stack([val*1.0,val*.98,val*1.03],-1)**(1/2.2),np.ones((h,w))]),'hat_d.png');save(np.dstack([nrm(H,.8,.8),sp]),'hat_n.png')
def fx():
    n=512; y,x=np.mgrid[0:n,0:n]/n
    a=vn(n,n,4,4,6,31);b=vn(n,n,7,7,5,32); s=np.clip((a*.65+b*.35-.40)*2.7,0,1); 
    save(np.dstack([np.full((n,n,3),1.)*(.5+.5*b[...,None]),s]),'smoke.png')
    n=128;y,x=np.mgrid[0:n,0:n]/(n-1)*2-1;r=np.hypot(x,y); g=np.clip(1-r,0,1)**3.2*.55+np.exp(-(r/.10)**2); g*=np.clip((1-r)*8,0,1)
    save(np.dstack([np.repeat(np.clip(g,0,1)[...,None],3,2),np.clip(g,0,1)]),'glow.png')
def potion():
    h=w=1024; SS=1; y=np.linspace(0,1,h)[:,None]*np.ones((1,w));x=np.ones((h,1))*np.linspace(0,1,w)
    L=np.concatenate([[0],np.cumsum(np.hypot(np.diff(bp[0]),np.diff(bp[1])))]);z=np.interp(y*L[-1],L,bp[1]);med=vn(h,w,10,10,5,3);fi=vn(h,w,120,120,3,4)
    ribs=np.sin(x*TAU*24)*((z>8.6)&(z<10.4)); H=med*3+ribs*2.5
    liquid=(z<9.0).astype(np.float32); liquid=G(liquid,3)
    base=np.stack([.16+.28*liquid,.02+.035*liquid,.045+.10*liquid],-1)*(.75+.5*med[...,None])
    cork=((z>14.05)|((y>.93))).astype(np.float32); cc=np.stack([.30*(.6+.7*fi),.19*(.6+.7*fi),.10*(.6+.7*fi)],-1); base=base*(1-cork[...,None])+cc*cork[...,None]
    sp=.95*(1-cork)
    # label, wraps the front half: drawn as art, then aged
    lw,lh=460,0; ys=[int(np.argmin(np.abs(np.where(y[:,0]>.1,z[:,0],99)-q))) for q in(7.7,2.0)]; y0,y1=ys; lh=y1-y0
    if lh<0: y0,y1=y1,y0; lh=-lh
    up=4; im=Image.new('RGB',(lw*up,lh*up),(206,186,142)); d=ImageDraw.Draw(im); F=lambda s,b='-Bold':ImageFont.truetype(f'/usr/share/fonts/truetype/dejavu/DejaVuSerif{b}.ttf',int(s*up)); ink=(34,22,16)
    for o in(8,13): d.rectangle([o*up,o*up,(lw-o)*up,(lh-o)*up],outline=ink,width=2*up)
    cx=lw*up/2; q=lambda f:f*lh*up
    d.text((cx,q(.17)),'CURE COMMON',font=F(34),fill=ink,anchor='mm'); d.text((cx,q(.34)),'DISEASE',font=F(44),fill=(110,20,34),anchor='mm')
    hy=q(.62); s=lh*up*.11
    d.ellipse([cx-2.3*s,hy-.18*s,cx+2.3*s,hy+.42*s],fill=ink); d.polygon([(cx-1.12*s,hy),(cx-.92*s,hy-1.35*s),(cx-.4*s,hy-1.5*s),(cx,hy-1.3*s),(cx+.4*s,hy-1.5*s),(cx+.92*s,hy-1.35*s),(cx+1.12*s,hy)],fill=ink)
    d.text((cx,q(.80)),'one (1) is plenty',font=F(25,''),fill=ink,anchor='mm'); 
    im=im.resize((lw,lh),Image.LANCZOS); La=np.asarray(im).astype(np.float32)/255; La=La[::-1,::-1]**2.2
    X0=512-lw//2; age=med[y0:y1,X0:X0+lw]; f2=fi[y0:y1,X0:X0+lw]; La*=(.62+.6*age+.1*f2)[...,None]*np.array([1,.96,.86])
    yy,xx=np.mgrid[0:lh,0:lw]; ed=np.minimum.reduce([yy,xx,lh-1-yy,lw-1-xx]).astype(np.float32); m=np.clip((ed-7*vn(lh,lw,20,20,3,8))/1.5,0,1); La*=(.55+.45*np.clip(ed/22,0,1))[...,None]
    f2=1.5*f2+2*age
    for sh in(0,512):   # one label front, one back: readable whichever way it is held
        base,sp,H=[np.roll(q,-sh,1).copy() for q in(base,sp,H)]
        base[y0:y1,X0:X0+lw]=base[y0:y1,X0:X0+lw]*(1-m[...,None])+La*m[...,None]; sp[y0:y1,X0:X0+lw]=sp[y0:y1,X0:X0+lw]*(1-m)+.12*m; H[y0:y1,X0:X0+lw]+=m*(4+f2)
        base,sp,H=[np.roll(q,sh,1) for q in(base,sp,H)]
    save(np.dstack([base**(1/2.2),np.ones((h,w))]),'potion_d.png'); save(np.dstack([nrm(G(H,.6),.8,.8),sp]),'potion_n.png')
if __name__=="__main__": cloth();hatt();fx();potion()
