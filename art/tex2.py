import os,sys;HM=os.environ.get("HATMAN_ROOT") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
"""Tiling dungeon materials + the Sacred Syrup label, note paper and door."""
import sys;sys.path.insert(0,HM+'/art');from tex import *;import tex
S=1024
def blocks(rows,cols,seed,gap=5,jit=.35):
    r=np.random.default_rng(seed);y,x=np.mgrid[0:S,0:S].astype(np.float32);x+=5*(vn(S,S,9,9,3,seed)-.5);y+=5*(vn(S,S,9,9,3,seed+1)-.5);rh=S/rows;row=np.floor(y/rh).astype(int)%rows;cw=S/cols;off=(row%2)*cw/2+r.uniform(-jit,jit,rows)[row]*cw*.3;c=np.floor((x+off)/cw).astype(int)%cols
    fx=((x+off)%cw);fy=y%rh;e=np.minimum.reduce([fx,cw-fx,fy,rh-fy]);idx=row*cols+c;h=np.clip(e/gap,0,1)**.6;tone=r.uniform(.72,1.2,rows*cols)[idx];tilt=(r.uniform(-1,1,rows*cols)[idx]*(fx/cw-.5)+r.uniform(-1,1,rows*cols)[idx]*(fy/rh-.5));return h,tone,tilt,e
def out(n,col,H,sp,k=.9):save(np.dstack([np.clip(col,0,1)**(1/2.2),np.ones((S,S))]),n+'_d.png');save(np.dstack([nrm(H,k,k),np.clip(sp,0,1)]),n+'_n.png')
a,b,c=vn(S,S,8,8,6,1),vn(S,S,90,90,4,2),vn(S,S,3,3,4,3)
h,t,ti,e=blocks(5,3,4);st=np.clip((c-.56)*6,0,1)[...,None]*np.clip((vn(S,S,3,60,3,8)-.35)*3,0,1)[...,None]
v=(.055+.075*a+.03*b)*t*(.35+.65*h);col=np.stack([v*1.02,v*.98,v*.96],-1);col=col*(1-.5*st)+np.array([.16,.02,.055])*st*.5*(.4+.6*h[...,None]);out('stone',col,h*10+a*7+b*2.2+ti*4,.12+.5*st[...,0])
h,t,ti,e=blocks(4,4,9,4,.1);v=(.05+.06*a+.025*b)*t*(.3+.7*h)*(.75+.5*c);out('floor',np.stack([v*1.0,v*.97,v*.95],-1),h*8+a*4+b*1.5+ti*2.5,.25*h+.25*c)
g=vn(S,S,90,3,5,11);g2=vn(S,S,300,6,3,12);y,x=np.mgrid[0:S,0:S];pl=np.minimum((y%(S//4)),S//4-y%(S//4));pe=np.clip(pl/5,0,1);v=(.022+.07*g*g2*1.6)*(.4+.6*pe);out('wood',np.stack([v*1.5,v*.95,v*.62],-1),g*9+g2*4+pe*7,.12+.25*g)
v=.30*(.55+.7*a);d=np.clip((vn(S,S,14,14,5,21)-.5)*5,0,1);out('brass',np.stack([v*1.0,v*.66,v*.26],-1)*(1-.65*d[...,None]),a*4+b*2+d*2,.9-.6*d)
w=vn(S,S,5,5,4,31);w2=vn(S,S,14,14,3,32);out('syrup',np.stack([.42+.30*w,.030+.05*w*w2,.115+.12*w],-1),w*26+w2*9,np.ones((S,S)))
v=.42*(.6+.55*a);out('linen',np.stack([v,v*.93,v*.80],-1),b*3+vn(S,S,10,30,4,41)*9,.05+0*a);v=.62*(.75+.35*a);out('wax',np.stack([v,v*.86,v*.62],-1),vn(S,S,3,40,4,51)*8,.45+0*a)
v=(.012+.02*g*g2);out('blackdoor',np.stack([v*1.05,v,v],-1),g*7+g2*3,.35+.3*g)
# Sacred Syrup: the same glass, a different congregation
src=open(HM+'/art/tex.py').read();src=src[src.index('def potion():'):src.index('if __name__')]
src=src.replace("'CURE COMMON',font=F(34)","'SACRED',font=F(46)").replace("'DISEASE',font=F(44)","'SYRUP',font=F(50)").replace("'one (1) is plenty',font=F(25,'')","'for Him, by the spoon',font=F(22,'')").replace("(206,186,142)","(24,17,15)").replace("ink=(34,22,16)","ink=(214,168,78)").replace("(110,20,34)","(232,90,120)").replace(".16+.28*liquid,.02+.035*liquid,.045+.10*liquid",".12+.42*liquid,.012+.03*liquid,.03+.085*liquid").replace("potion_","syrupbottle_").replace("[.30*(.6+.7*fi),.19*(.6+.7*fi),.10*(.6+.7*fi)]","[.40*(.6+.7*fi),.02*fi+.01,.05*fi+.02]")
exec(src);potion()
# acolyte's note
W,H=512,640;im=Image.new('RGB',(W,H),(196,178,140));d=ImageDraw.Draw(im);r=np.random.default_rng(3);y=60
for i in range(20):
    x=48;
    while x<W-60-(i%5==4)*220:
        wd=int(r.integers(14,58));pts=[(x+k,y+r.normal(0,3.2)) for k in range(0,wd,4)];d.line(pts,fill=(40,26,20),width=2);x+=wd+11
    y+=26
s=22;cx,hy=W-90,H-52;ink=(110,20,34);d.ellipse([cx-2.3*s,hy-.18*s,cx+2.3*s,hy+.42*s],fill=ink);d.polygon([(cx-1.1*s,hy),(cx-.9*s,hy-1.4*s),(cx+.9*s,hy-1.4*s),(cx+1.1*s,hy)],fill=ink)
q=np.asarray(im.resize((512,512))).astype(float);m=vn(512,512,6,6,6,3);q*=(.6+.65*m)[...,None];Image.fromarray(np.clip(q,0,255).astype('u1')).save(T+'note_d.png');save(np.dstack([nrm(m*7),np.full((512,512),.04)]),'note_n.png')
