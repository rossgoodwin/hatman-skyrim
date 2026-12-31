import os,sys;HM=os.environ.get("HATMAN_ROOT") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
"""Dungeon rooms and props -> NIF."""
import pickle,subprocess,sys;sys.path.insert(0,HM+'/art');import export;from export import *;import dungeon as dg
OUT=HM+'/mod/meshes/hatman/'
MAT=dict(stone=('stone',45,.7),floor=('floor',55,.9),wood=('wood',35,.5),brass=('brass',70,1.8),syrup=('syrup',160,3.),linen=('linen',10,.1),wax=('wax',40,.6),blackdoor=('blackdoor',60,.8),syrupbottle=('syrupbottle',90,1.6),hat=('hat',16,.4))
def run(f,o):
    t=HM+f'/build/nif/{o}.txt';open(t,'w').write('\n'.join(f)+'\n');q=subprocess.run([HM+'/build/mknif',t,OUT+o+'.nif'],capture_output=True,text=True);assert q.returncode==0,q;return q.stdout.strip()
def hulls(f,H):
    for m,P,pl in H:f.append(f'hull {m} {len(P)} '+' '.join('%.4f'%x for x in P.ravel())+f' {len(pl)} '+' '.join('%.6f'%x for x in pl.ravel()))
def lit(f,root,k,m,P,N,U,F,ao=None):
    t,g,s=MAT[m];e=(.42,.035,.12,1) if m=='syrup' else (.10,.02,.035,1) if m=='syrupbottle' else (.16,.10,.04,1) if m=='wax' else (0,0,0,1);v=np.ones(len(P)) if ao is None else np.clip(.30+.78*ao**.6,0,1)
    f1=0x82400301|(0x400000 if e[0] else 0);shape(f,f'{root}:{k}',root,'lit',TX+f'hm_{t}.dds',TX+f'hm_{t}_n.dds',f1,0x8001|0x20|(0x10 if m in('hat','linen') else 0),0,0,g,s,e,1,0,P,N,U,F,np.stack([v,v,v,np.ones(len(P))],1))
def rooms():
    D=pickle.load(open(HM+'/build/dungeon_ao.pkl','rb'))
    for r in D['rooms']:
        n='dispensary_'+r['name'];f=[f'root {n}| {138 if len(r["hulls"])>1 else 130}']
        for k,(m,(P,N,U,F)) in enumerate(r['mesh'].items()):assert len(P)<65000;lit(f,n,k,m,P,N,U,F,r['ao'][m])
        hulls(f,r['hulls']);print(run(f,n))
def room2nif(rm,n,bsx=138,extra=None):
    f=[f'root {n}| {bsx}']
    for k,m in enumerate(rm.m):L=rm.m[m];lit(f,n,k,m,*[np.concatenate(L[i]) for i in(0,1,2,3)])
    if extra:extra(f,n)
    hulls(f,rm.h);print(run(f,n))
def card(w,h,z,c=0.):  # two crossed upright cards
    P=[];U=[];F=[]
    for i,(dx,dy) in enumerate(((1,0),(0,1))):
        P+=[[-w*dx,-w*dy,z-h],[w*dx,w*dy,z-h],[w*dx,w*dy,z+h],[-w*dx,-w*dy,z+h]];U+=[[0,1],[1,1],[1,0],[0,0]];F+=[[4*i,4*i+1,4*i+2],[4*i,4*i+2,4*i+3]]
    return np.array(P,float),np.tile([0,1.,0],(8,1)),np.array(U,float),np.array(F),np.ones((8,4))
def props():
    f=['root dispensary_flame| 0'];FX=0x80400008;shape(f,'Flame','dispensary_flame','fx',TX+'hm_flame.dds','',FX,0x30,4109,0,1,1,(1,.72,.38,1),1.3,0,*card(1.5,3.0,1.6));P,N,U,F,C=card(9,9,1.5);C[:,3]=.20;shape(f,'Halo','dispensary_flame','fx',TX+'hm_glow.dds','',FX,0x30,4109,0,1,1,(1,.55,.25,1),1.,0,P,N,U,F,C);print(run(f,'dispensary_flame'))
    # the Narrow Door: tall, thin, standing by itself, light behind the cut-out
    r=dg.Room('d');W=34;H=176
    for x in(-W-12,W):r.box('stone',(x,-9,-20),(x+12,9,H+4),skip='Z')
    r.box('stone',(-W-16,-11,H+4),(W+16,11,H+18));r.box('stone',(-W-22,-26,-20),(W+22,30,5),skip='Z')
    for i in range(4):r.box('blackdoor',(-W+i*17,-3,5),(-W+i*17+16.4,3,H+4))
    for z in(34,150):r.box('brass',(-W,-4.2,z),(W,4.2,z+5))
    r.lathe('brass',[(2.6,0),(3.4,1.4),(2.2,3)],(W-8,4,86),12);dg.lowhat(r,(0,0,H+19),0,1.0)
    r.hull([(a,b,c) for a in(-W-14,W+14) for b in(-9,9) for c in(-20,H+18)]);r.hull([(a,b,c) for a in(-W-22,W+22) for b in(-26,30) for c in(-20,5)])
    def glow(f,n):
        hx=[(-17,0),(-16,2.4),(-8.6,2.6),(-7.4,12.5),(-3.5,14),(0,12.6),(3.5,14),(7.4,12.5),(8.6,2.6),(16,2.4),(17,0),(0,-1.6)];P=np.array([[x,s*3.25,118+y] for s in(1,-1) for x,y in hx]);k=len(hx);F=[];
        for s in(0,1):
            tri=[[11,i,i+1] for i in range(10)];F+=[[a+s*k for a in(t if s else t[::-1])] for t in tri]
        shape(f,'Cutout',n,'fx',TX+'hm_white.dds','',0x80400000,0x11,0,0,1,1,(1,.18,.42,1),1.6,0,P,np.tile([0,1.,0],(2*k,1)),np.full((2*k,2),.5),np.array(F))
        P,N,U,F2,C=card(52,46,122);k2=4;C[:,3]=.22;q=np.array([[-52,5.5,76],[52,5.5,76],[52,5.5,168],[-52,5.5,168]],float);shape(f,'Spill',n,'fx',TX+'hm_glow.dds','',0x80400008,0x30,4109,0,1,1,(1,.16,.4,1),1.,0,q,np.tile([0,1.,0],(4,1)),np.array([[0,1],[1,1],[1,0],[0,0]],float),np.array([[0,1,2],[0,2,3]]),np.array([[1,1,1,.35]]*4))
    room2nif(r,'narrowdoor',138,glow)
    r=dg.Room('b');r.lathe('brass',[(5,0),(7,1),(6,3),(16,9),(19,14),(17.6,14.4),(14.6,10),(.01,5.4)],(0,0,0),28);t=np.linspace(0,TAU,11)[:-1];r.hull([(np.cos(a)*18,np.sin(a)*18,c) for a in t for c in(0,14)]);room2nif(r,'offeringbowl',130)
    r=dg.Room('s');r.lathe('syrup',[(16.6,12.6),(.01,13.0)],(0,0,0),28,(1,1));room2nif(r,'offeringsyrup',0)
    for n,tx,bx in(('sacredsyrup','syrupbottle',1),):
        t=open(HM+'/build/nif/p.txt').read().replace('CureCommonDisease','SacredSyrup').replace('hm_potion','hm_syrupbottle').split('\n')[:-1];print(run(t,n))
    print(run(open(HM+'/build/nif/h.txt').read().replace('HatManHandbill','AcolyteNote').replace('hm_handbill','hm_note').split('\n')[:-1],'acolytenote'))
def textures():
    import dds;from PIL import Image;T=dds.T
    for n in 'stone floor wood brass syrup linen wax blackdoor syrupbottle note'.split():dds.dds(Image.open(T+n+'_d.png').convert('RGB'),f'hm_{n}.dds');dds.dds(Image.open(T+n+'_n.png'),f'hm_{n}_n.dds',True)
    y,x=np.mgrid[0:128,0:64];u=(x/63-.5)*2;v=1-y/127;w=np.interp(v,[0,.12,.3,.6,1],[.12,.55,.62,.3,.0]);a=np.clip(1-np.abs(u)/np.maximum(w,.02),0,1)**.8*np.clip(v*12,0,1);c=np.stack([a*0+1,.55+.45*np.clip(1-v*1.1+a*.5,0,1),.2+.8*np.clip(a-.5-v*.5,0,1)],-1);im=Image.fromarray((np.dstack([c,a])*255).astype('u1'));im.save(T+'flame.png');dds.dds(im,'hm_flame.dds')
    dds.dds(Image.new('RGBA',(16,16),(255,255,255,255)),'hm_white.dds')
if __name__=="__main__":
    if 'tex' in sys.argv:textures()
    rooms();props()
