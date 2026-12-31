import sys,subprocess,time as tm;from gl import *
from gl import _load
FPS=30;sm=lambda a,b,x:float(np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1)));mix=lambda a,b,k:np.array(a,float)*(1-k)+np.array(b,float)*k
def cap(t,a,b,lines,**k):
    if a<=t<b:return caption(lines,sm(a,a+.18,t)*(1-sm(b-.18,b,t)),**k)
def over(*c):
    o=None
    for x in c:
        if x is not None:o=x if o is None else Image.alpha_composite(o,x)
    return o
NOTE=("From the mod's own 3D files. Not gameplay.",)
def recube(ids,objs):
    for i in ids:
        if i in CUBE:CUBE.pop(i).release()
        l=D['lights'][i];shadow(i,np.array(l['p']),l['radius']*1.15,objs)
def al(o,hats=()):return o+[m for h in hats for m in h.parts.values()]
def mk(k,pos,rot,sc=1.,t=0.,smoke=1.,eyes=1.):h=Hat(k);h.pos=np.array(pos,float);h.rot=rot;h.sc=sc;h.smoke=smoke;h.eyes=eyes;h.pose(t);return h
ontable=lambda m:abs((m.lo+m.hi)[1]/2-255)<14 and abs((m.lo+m.hi)[0]/2)<62 and m.hi[2]<70 and m.lo[2]>40
for l in range(len(D['lights'])):recube([l],STATIC+SYR)
CUR=[None]
# ---------- 1. the counter
SH1=[m for m in STATIC+SYR if not (m.mat not in('stone','wood','wax','floor') and ontable(m))]
BX=(-26,-13,0,13,26)
_p=_load(M+'curecommondisease.nif')[2];zl=min(s['V'][:,2].min() for s in _p)
def bottles(k):return [m for i in range(5) if i>=k for m in prop('curecommondisease',None,(BX[[1,3,0,4,2][i]],249,48-zl*1.0),math.pi+.12*(i-2))]
DR=(1.15,1.95,2.65,3.2,3.7)
HP=[None,(0,900,-84),(0,650,-51),(0,392,0),(0,318,0),None]
st1=[None]
def counter(k):
    if st1[0] and st1[0][0]==k:return st1[0][1:]
    b=bottles(k);h=[mk('watch',HP[k],math.pi,1.0 if k<3 else 1.02,3)] if HP[k] is not None else []
    recube((0,2),al(SH1+b,h));st1[0]=(k,b,h);return b,h
def shot1(t,first):
    k=sum(t>=d for d in DR);b,h=counter(k)
    for x in h:x.pose(3+t)
    q=sm(0,4,t);eye=mix((0,136,82),(0,160,80),q);last=DR[k-1] if k else -9;j=math.exp(-(t-last)*9)
    eye=eye+[.8*j*math.sin(t*70),0,1.1*j*math.sin(t*83)];ls=[1,.92,.8,.62,.42,0][k]*(1-.35*j*(k>0))
    if k==5:ls=0
    x=over(cap(t,.05,3.68,["Don't drink five of these."],y=1555),cap(t,4.0,5.35,["You drank five."],y=1300))
    if k==5:
        h=[mk('watch',(0,330-14*(t-3.7),-34),math.pi,1.05,3+t)];h[0].smoke=0
        return frame(eye,(0,440,84),62,SH1,h,time=t,text=x,lightscale=.0,amb=(.0014,.001,.0016),cand=0.,flame=False,ex=1.5,cut=first or abs(t-DR[4])<.03)
    return frame(eye,(0,440,84),62,SH1+b,h,time=t,text=x,lightscale=ls,cand=max(ls,.55),cut=first)
# ---------- 2/3. the flight, into the sanctum
WP=np.array([(0,-30,112),(0,120,104),(0,258,98),(0,456,72),(0,640,42),(0,790,14),(8,930,-6),(60,1130,-6),(152,1300,0),(160,1500,-46),(152,1700,-92),(70,1840,-80),(-40,1960,-78),(-150,2120,-92),(-180,2240,-100),(-180,2420,-150),(-176,2610,-196),(-120,2690,-198),(-18,2790,-196),(0,2960,-194),(0,3200,-190),(0,3420,-186),(0,3600,-184),(0,3740,-180),(0,3860,-172),(0,3960,-160),(0,4040,-140),(0,4090,-120)],float)
def cr(P,n=60):
    P=np.concatenate([[2*P[0]-P[1]],P,[2*P[-1]-P[-2]]]);o=[]
    for i in range(1,len(P)-2):
        a,b,c,d=P[i-1:i+3];t=np.linspace(0,1,n,endpoint=False)[:,None];o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.concatenate(o+[P[-2:-1]])
from scipy.ndimage import gaussian_filter1d as gf
PT=cr(WP);S_=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(PT,axis=0),axis=1))]);LEN=S_[-1];u=np.arange(0,LEN,4.);PU=np.stack([gf(np.interp(u,S_,PT[:,i]),9,mode='nearest') for i in range(3)],1)
at=lambda s:np.array([np.interp(s,u,PU[:,i]) for i in range(3)])
T2=15.2
_tt=np.linspace(0,T2,2000);_v=np.interp(_tt,[0,.8,2.5,3.6,5,6.2,7.4,8.6,9.4,10.8,11.8,13,T2],[170,290,330,480,290,470,320,430,215,235,480,150,18]);_v=gf(_v,60,mode='nearest');_s=np.concatenate([[0],np.cumsum((_v[1:]+_v[:-1])/2*np.diff(_tt))]);_s*=LEN/_s[-1]
sat_=lambda t:float(np.interp(t,_tt,_s))
HOST=next(q for q in D['refs'] if q.get('name')=='Host');HS=HOST.get('scale',1.)
st2={}
def world2():
    if not st2:
        st2['w']=[mk('watch',q['p'],q['rot'],1.12,i*1.3,0,.0) for i,q in enumerate(q for q in D['refs'] if str(q.get('name')).startswith('Watcher'))];st2['h']=mk('watch',HOST['p'],math.pi,HS,2);recube(range(9,16),al(STATIC+SYR,st2['w']+[st2['h']]))
        st2['r']=[w.rot for w in st2['w']]
    return st2
def crossing(y):return float(np.interp(np.interp(y,PU[:,1],u),_s,_tt))
def shot2(t,first):
    w=world2();s=sat_(t);eye=at(s);la=np.mean([at(min(s+d,LEN)) for d in(130,190,250,310)],0)
    e2=sm(12.2,14.2,t);d=la-eye;d/=max(np.linalg.norm(d),1e-6);aim=np.array([0,4382,-206+142*HS-22])-eye;aim/=np.linalg.norm(aim);d=d*(1-e2)+aim*e2;d[2]-=.05*(1-e2);Y=eye[1]
    yaw=.50*sm(2660,2760,Y)*(1-sm(2830,2950,Y))-.50*sm(2850,2970,Y)*(1-sm(3060,3190,Y));d=np.array([d[0]*math.cos(yaw)-d[1]*math.sin(yaw),d[0]*math.sin(yaw)+d[1]*math.cos(yaw),d[2]+.26*sm(1660,1800,Y)*(1-sm(1960,2100,Y))+.10*abs(yaw)])
    a=at(min(s+60,LEN))-at(max(s-1,0));b=at(min(s+200,LEN))-at(min(s+139,LEN-1));roll=-np.clip(math.atan2(a[0]*b[1]-a[1]*b[0],a[0]*b[0]+a[1]*b[1]),-.6,.6)*-.28*(1-e2)
    fv=mix([80],[56],sm(12,15,t))[0]
    if 2350<eye[1]<3700:
        for i,h in enumerate(w['w']):
            g=sm(420,60,abs(h.pos[1]-eye[1]-90)) if eye[1]<h.pos[1] else 1.
            tr=math.atan2(-(eye[0]-h.pos[0]),eye[1]-h.pos[1]);df=(tr-w['r'][i]+math.pi)%(2*math.pi)-math.pi;h.rot=w['r'][i]+df*g;h.eyes=g;h.pose(i*1.3+t)
    H_=(w['w'] if 2350<eye[1]<3760 else [])+([w['h']] if eye[1]>3000 else []);
    if eye[1]>3000:w['h'].pose(2+t)
    x=over(cap(t,.5,2.3,["Now find his shop."],y=1420),cap(t,.3,3.2,NOTE,y=330,size=36,col=(200,190,176)),cap(t,crossing(1680),crossing(2130),["Nobody came back","for their hats."],y=1400),cap(t,crossing(2740),crossing(3240),["These are only statues."],y=1420),cap(t,12.7,15.2,["Bring him five","Sacred Syrups."],y=1400))
    return frame(eye,eye+d*200,fv,STATIC+SYR,H_,time=t,roll=roll,text=x,cut=first,ex=1.4+.25*e2)
# ---------- 4. the shout
SW_=(1.7,2.45,3.2);T4=5.0
st4=[None]
def shot4(t,first):
    k=sum(t>=x for x in SW_);w=world2();c=np.array([0,4382.,-206.])
    bow=[m for i in range(5) for m in prop('sacredsyrup',None,(20*math.cos(i*1.257)*.62,4238+20*math.sin(i*1.257)*.62,-216+BZ),i)] if k==0 else []
    if st4[0] is None or st4[0][0]!=k:
        h=mk('watch',c,math.pi,HS,2) if k==0 else mk('loom',(c-[0,0,0],c-[0,75,10],c-[0,75,10])[k-1],math.pi,HS*(1,1.0,1.0)[k-1],1);recube((13,14,15),al(STATIC+SYR+bow,[h]));st4[0]=(k,h)
    h=st4[0][1];x=None;q=t-(SW_[k-1] if k else 0);j=math.exp(-q*6)*(k>0);sh=np.array([math.sin(t*97),0,math.sin(t*113)])*4*j
    if k==0:
        h.pose(16.6+t);h.eyes=1+2*sm(.6,1.6,t);eye=mix((34,4120,-152),(14,4128,-150),sm(0,1.7,t));tg=np.array([0,4300,-206+80*HS]);fv=66;x=cap(t,.1,1.66,["He'll teach you","to call him."],y=1420);ls=1
    else:
        h.pose(1+t*1.0);h.eyes=1.6;f=np.array([0,h.pos[1]-41*HS,h.pos[2]+124*HS]);dist=(230,150,82)[k-1]-(26,22,14)[k-1]*q;eye=f+np.array([(-46,40,0)[k-1]*.8,-dist,(-34,-22,-9)[k-1]])+sh;tg=f+np.array([0,0,(-10,-6,-6)[k-1]]);fv=58+9*j;ls=1.15+1.6*j
        wd=("VUL","MUN","HAT")[k-1]
        if t<SW_[2]+.75:x=caption([wd],1.,y=1390,size=250,w=500,col=(255,240,232))
        else:x=cap(t,SW_[2]+.75,T4+.3,["It hurts everyone.","Including you."],y=1400)
    ex=[(np.array([(-50,46,-22)[k-1],h.pos[1]-118*HS,h.pos[2]+84*HS]),np.array([1,.74,.62])*(2.2+3*j),330*HS,'key')] if k else []
    if ex:
        if 'key' in CUBE and st4[0][0]==k and len(st4[0])==3:pass
        else:
            if 'key' in CUBE:CUBE.pop('key').release()
            shadow('key',ex[0][0],ex[0][2],al([],[h]));st4[0]=(k,h,1)
    return frame(eye,tg,fv,STATIC+SYR+bow,[h],time=t,extra=ex,text=x,lightscale=ls*(.42 if k else 1),skin=9. if k else 2.,roll=(0,.09,-.09,0)[k],ab=.018+.22*j,cut=first or q<1/FPS+.001 and k>0,ex=1.6,fade=1-sm(T4-.12,T4,t))
_b=_load(M+'offeringbowl.nif')[2];BZ=max(s['V'][:,2].max() for s in _b)-4+0
_ss=_load(M+'sacredsyrup.nif')[2];BZ-=min(s['V'][:,2].min() for s in _ss)
# ---------- 5. the end card, back at the counter so the reel loops
T5=4.8
def shot5(t,first):
    b,h=counter(0);H5=[mk('watch',(0,700,-60),math.pi,1.,3+t)] if t<T5-.12 else []
    a=sm(.15,.5,t)*(1-sm(T5-.3,T5-.05,t));x=over(caption(["The Hat Man"],a,y=410,size=150,w=500),caption(["A free mod for","Skyrim Special Edition"],a,y=545,size=58),caption(["rossgoodwin.com/hatman-skyrim"],a,y=1535,size=58,w=500,col=(255,214,160)),caption(["Idea by my brother Graham"],a,y=1598,size=42,col=(214,204,188)))
    return frame((0,136,82),(0,440,84),62,SH1+b,H5,time=t,text=x,lightscale=mix([.42],[1],sm(T5-.3,T5,t))[0]*sm(0,.25,t),cut=first,cand=sm(0,.25,t))
SHOTS=dict(a=(shot1,5.4),b=(shot2,T2),c=(shot4,T4),d=(shot5,T5))
if __name__=='__main__':
    if sys.argv[1]=='p':
        im=[]
        for s in sys.argv[3:]:k,t=s.split(':');im.append(Image.fromarray(SHOTS[k][0](float(t),True)).resize((432,768)))
        o=Image.new('RGB',(432*len(im),768));[o.paste(x,(432*i,0)) for i,x in enumerate(im)];o.save(sys.argv[2])
    else:
        for k in sys.argv[2:]:
            fn,T=SHOTS[k];n=round(T*FPS);p=subprocess.Popen(f'ffmpeg -y -v error -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - -vf scale=out_color_matrix=bt709:out_range=tv,format=yuv420p -c:v libx264 -crf 17 -preset veryfast -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv tmp_{k}.mp4'.split(),stdin=subprocess.PIPE);t0=tm.time()
            for i in range(n):p.stdin.write(fn(i/FPS,i==0).tobytes())
            p.stdin.close()
            if p.wait()==0:os.rename(f'tmp_{k}.mp4',f's_{k}.mp4');print(k,n,round(tm.time()-t0),flush=True)
