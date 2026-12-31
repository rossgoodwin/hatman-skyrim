import os,sys;HM=os.environ.get("HATMAN_ROOT") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
"""All sound is synthesised here from noise and sines. No samples."""
import numpy as np,os
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io import wavfile
SR=44100;O=HM+'/mod/sound/fx/hatman/';os.makedirs(O,exist_ok=True);r=np.random.default_rng(11);TAU=2*np.pi
def T(d):return np.arange(int(d*SR))/SR
def bp(x,a,b,o=2):return sosfilt(butter(o,[a,b],'band',fs=SR,output='sos'),x)
def lp(x,a,o=2):return sosfilt(butter(o,a,fs=SR,output='sos'),x)
def verb(x,d=2.2,mix=.35,dark=3500):
    t=T(d);ir=lp(r.standard_normal(len(t))*np.exp(-t*5/d),dark);ir/=np.sqrt((ir**2).sum());y=fftconvolve(x,ir);z=np.zeros(len(y));z[:len(x)]=x;return z*(1-mix)+y*mix
def slow(n,f,seed): # smooth random control signal
    q=np.random.default_rng(seed);k=int(n/SR*f)+3;return np.interp(np.arange(n)/SR*f,np.arange(k),q.uniform(-1,1,k))
def out(x,f,pk=.9,loop=0):
    if loop:n=int(loop*SR);w=np.sqrt(np.linspace(0,1,n));y=x[n:].copy();y[-n:]=y[-n:]*np.sqrt(1-np.linspace(0,1,n))+x[:n]*w;x=y
    x=np.tanh(x/np.abs(x).max()*1.3);x=x/np.abs(x).max()*pk
    if not loop:n=int(.02*SR);x[-n:]*=np.linspace(1,0,n);x[:64]*=np.linspace(0,1,64)
    wavfile.write(O+f,SR,(x*32767).astype(np.int16));print(f,round(len(x)/SR,2),'s')
def whisper(d,seed,rate=6.5):
    """breath through moving formants: speech-shaped, no words"""
    n=int(d*SR);q=np.random.default_rng(seed);src=q.standard_normal(n);y=np.zeros(n);hop=int(SR*.012);win=np.hanning(hop*2);t=0;syl=np.abs(slow(n,rate,seed+1))**.7*(slow(n,1.3,seed+5)>-.55);f1=500+260*slow(n,rate*.8,seed+2);f2=1650+750*slow(n,rate*.8,seed+3);f3=3200+500*slow(n,rate*.5,seed+4);fr=np.fft.rfftfreq(hop*2,1/SR)
    for i in range(0,n-hop*2,hop):
        H=sum(a*np.exp(-((fr-c[i])/b)**2) for a,c,b in((1,f1,130),(.85,f2,210),(.5,f3,380)))+.10*np.exp(-((fr-6500)/1500)**2)*(q.random()<.35);y[i:i+hop*2]+=np.fft.irfft(np.fft.rfft(src[i:i+hop*2]*win)*H)
    return y*syl
# 1 arrival: sub drop, bowed-metal cluster, slammed door of air
d=6.5;t=T(d);f=70*np.exp(-t*.9)+27;sub=np.sin(TAU*np.cumsum(f)/SR)*np.exp(-t*.75);hit=lp(r.standard_normal(len(t)),900)*np.exp(-t*9)*3
cl=sum(np.sin(TAU*np.cumsum(fr*(1+.012*slow(len(t),7,i)-.03*np.minimum(t,1.5)))/SR+3*np.sin(TAU*(fr*1.414)*t)*np.exp(-t*1.2)) for i,fr in enumerate((311,329,349,466,494,698,1244,1318)));cl=bp(cl,250,5000)*(1-np.exp(-t*60))*np.exp(-t*.85)
scr=bp(r.standard_normal(len(t))*(np.sin(TAU*31*t+4*slow(len(t),5,99))>.2),900,4200)*np.exp(-t*1.6);out(verb(sub*1.3+hit*.5+cl*.17+scr*.5,3,.35),'hm_arrive.wav',.97)
# 2 catch: inhaled shriek into a roar with his jaw open
d=4.2;t=T(d);e=np.interp(t,[0,.05,.5,1.6,3.2,4.2],[0,1,1,.9,.25,0]);f0=np.interp(t,[0,.35,1.1,2.5,4.2],[210,560,470,190,90])*(1+.05*slow(len(t),40,5));ph=np.cumsum(f0)/SR;v=sum(np.sign(np.sin(TAU*ph*k*(1+.004*k)+k)) *.6**i for i,k in enumerate((1,1.503,2.01,.5)));v=v*(1+.8*np.sin(TAU*67*t))+r.standard_normal(len(t))*1.1
x=sum(a*bp(v,c*.8,c*1.25) for c,a in((750,1),(1250,.9),(2700,.7),(4100,.4)))+lp(v,160)*1.2;out(verb(x*e,2.4,.28,5000),'hm_catch.wav',.98)
# 3 whispers for the early doses   4 closer whisper, two voices
out(verb(whisper(4.5,3)*np.interp(T(4.5),[0,.6,3.6,4.5],[0,1,1,0]),2,.45),'hm_whisper01.wav',.62)
out(verb(whisper(3.4,21,8)*np.interp(T(3.4),[0,.3,2.8,3.4],[0,1,1,0]),1.6,.35),'hm_whisper02.wav',.62)
# 5 haunting bed, seamless loop: low drone, slow heartbeat, breath
L=16.;x=2.;d=L+x;t=T(d);dr=sum(np.sin(TAU*fr*t+2*slow(len(t),.6,i))*a for i,(fr,a) in enumerate(((36.7,1),(38.9,.8),(55,.35),(73.4,.2))));br=bp(r.standard_normal(len(t)),260,1100)*np.clip(np.sin(TAU*t/4),0,1)**2*.35;hb=np.zeros(len(t));p=T(.4);th=np.sin(TAU*np.cumsum(62*np.exp(-p*7)+34)/SR)*np.exp(-p*13)
for k in np.arange(0,d,1.0):
    for o,a in((0,1),(.27,.7)):
        i=int((k+o)*SR)
        if i+len(p)<len(hb):hb[i:i+len(p)]+=th*a
w=whisper(d,77,5)*(slow(len(t),.4,8)>.1)*.8;out(dr*.33+br*.8+hb*1.1+lp(w,2500)*.7,'hm_haunt_lp.wav',.72,loop=x)
# 6 he moved: one floorboard + cloth
d=1.1;t=T(d);cr=np.zeros(len(t));
for k in np.cumsum(r.exponential(.016,38))+.03:
    i=int(k*SR)
    if i<len(t)-600:cr[i:i+600]+=np.sin(TAU*(520+260*k)*t[:600])*np.exp(-t[:600]*220)*r.uniform(.3,1)
out(verb(cr+bp(r.standard_normal(len(t)),300,1800)*np.exp(-((t-.35)/.2)**2)*.25,1.0,.3),'hm_step.wav',.6)
# 7 leaving: the arrival, un-happening
d=3.6;t=T(d);g=np.exp((t-d)*1.5);out(verb((np.sin(TAU*np.cumsum(30+50*(t/d)**3)/SR)*g+bp(r.standard_normal(len(t)),200,2500)*g*.5+whisper(d,40)*g)*(t<d-.03),1.8,.3),'hm_leave.wav',.8)
