import numpy as np,wave,subprocess
from scipy.signal import butter,sosfilt,fftconvolve
SR=44100;A,B,C,D=5.4,15.2,5.0,4.8;T=A+B+C+D;N=int(T*SR);t=np.arange(N)/SR;rg=np.random.default_rng(5);mix=np.zeros((N,2))
def wav(n):
    w=wave.open(f'../mod/sound/fx/hatman/hm_{n}.wav');x=np.frombuffer(w.readframes(w.getnframes()),'<i2')/32768.;return x/np.abs(x).max()
def put(x,at,g=1.,pan=0.):
    i=int(at*SR);x=x[max(0,-i):];i=max(i,0);x=x[:max(0,N-i)];mix[i:i+len(x),0]+=x*g*np.sqrt((1-pan)/2)*1.41;mix[i:i+len(x),1]+=x*g*np.sqrt((1+pan)/2)*1.41
def fl(x,lo=None,hi=None):
    if lo:x=sosfilt(butter(2,lo,'hp',fs=SR,output='sos'),x)
    if hi:x=sosfilt(butter(2,hi,'lp',fs=SR,output='sos'),x)
    return x
def env(x,a,b,fi=.02,fo=.05):
    n=len(x);k=np.arange(n)/SR;return x*np.clip(k/fi,0,1)*np.clip((n/SR-k)/fo,0,1)
def boom(f=46,l=2.2,d=1.6):
    k=np.arange(int(l*SR))/SR;p=2*np.pi*np.cumsum(f*(1+2.2*np.exp(-k*22)))/SR;x=np.tanh(2.2*np.sin(p)*np.exp(-k*d))+.35*fl(rg.normal(size=len(k)),None,900)*np.exp(-k*14);return env(x,0,0,.001,.3)
def clink():
    k=np.arange(int(.5*SR))/SR;return sum(np.sin(2*np.pi*f*k)*np.exp(-k*d)*g for f,d,g in((2310,16,1),(3740,22,.6),(5210,30,.4),(6890,40,.25)))+.4*fl(rg.normal(size=len(k)),1500)*np.exp(-k*90)
def gulp():
    k=np.arange(int(.22*SR))/SR;return np.sin(2*np.pi*np.cumsum(170+260*(k/.22)**2)/SR)*np.sin(np.pi*k/.22)**2
def heart():
    x=np.zeros(int(.6*SR));
    for a,g in((0,1),(.2,.7)):
        k=np.arange(int(.25*SR))/SR;y=np.sin(2*np.pi*np.cumsum(48+60*np.exp(-k*40))/SR)*np.exp(-k*18)*g;i=int(a*SR);x[i:i+len(y)]+=y
    return x
def rise(l):
    k=np.arange(int(l*SR))/SR;q=k/l;x=fl(rg.normal(size=len(k)),300,5000)*q**3+.5*np.sin(2*np.pi*np.cumsum(90*2**(q*2.4))/SR)*q**2;return env(x,0,0,.05,.01)
H=wav('haunt_lp');H=np.concatenate([H,H]);ST=wav('step');AR=wav('arrive');CA=wav('catch');W1=wav('whisper01');W2=wav('whisper02')
# 1 the counter
put(env(H[:int(3.7*SR)],0,0,.6,.004),0,.22)
for i,d in enumerate((1.15,1.95,2.65,3.2,3.7)):
    put(clink(),d-.05,.16,(-.3,.0,-.5,.5,.1)[i]);put(gulp(),d+.02,.35);
    if i<4:put(ST,d,.45+.12*i);put(boom(44+4*i,1.2,3.5),d,.22+.09*i)
put(rise(1.25),2.45,.22);put(boom(38,1.7,2.4),3.7,.75);put(W1[:int(1.55*SR)]*np.linspace(1,1,int(1.55*SR)),3.95,.55,-.6)
for x in(4.0,4.7):put(heart(),x,.75)
# 2 the flight: wind that follows the camera's speed, a pulse, his loop
import runpy,re
src=open('reel.py').read();m=re.search(r"np\.interp\(_tt,(\[.*?\]),(\[.*?\])\)",src);TT=eval(m[1],{'T2':B});VV=eval(m[2]);tt=np.arange(int(B*SR))/SR;v=np.interp(tt,TT,VV)/480
no=rg.normal(size=(len(tt),2));lo=np.stack([fl(no[:,i],90,420) for i in(0,1)],1);hi=np.stack([fl(no[:,i],700,3200) for i in(0,1)],1);w=(lo*v[:,None]*1.1+hi*(v[:,None]**3)*.5);w*=np.clip(tt/.1,0,1)[:,None]*np.clip((B-tt)/.6,0,1)[:,None];i=int(A*SR);mix[i:i+len(w)]+=w*.30
put(boom(40,3,1.2),A,.95);put(env(np.concatenate([H,H])[:int(B*SR)],0,0,.3,.3),A,.42)
dr=sum(np.sin(2*np.pi*f*tt+j)*g*(1+.3*np.sin(2*np.pi*.13*tt+j)) for j,(f,g) in enumerate(((41.2,1),(61.8,.5),(82.6,.35),(87.4,.22),(123.9,.12))));put(env(dr,0,0,1,.4),A,.13)
x=A+1.2;gap=1.0
while x<A+B-.8:put(heart(),x,.50);x+=gap;gap=max(.62,gap*.965)
for a,p,g in((3.6,.6,.35),(8.9,-.7,.5)):put(W2[:int(3*SR)],A+a,g,p)
put(AR,A+B-5.2,.42);put(rise(1.6),A+B-1.7,.10)
# 3 the shout
S=A+B;put(env(H[:int(1.7*SR)],0,0,.05,.01),S,.35);put(W1[:int(1.6*SR)],S+.1,.5,.5);put(rise(1.55),S+.13,.34)
for i,d in enumerate((1.7,2.45,3.2)):
    put(boom((58,50,36)[i],2.6 if i==2 else 1.0,(3,2.6,1.1)[i]),S+d,(.95,1.0,1.15)[i]);put(CA[:int((.74 if i<2 else 1.75)*SR)],S+d,(.5,.6,.95)[i],(-.3,.3,0)[i]);put(fl(rg.normal(size=int(.35*SR)),800)*np.exp(-np.arange(int(.35*SR))/SR*14),S+d,.22)
j=int((S+C-.05)*SR);mix[j:int((S+C)*SR)]*=np.linspace(1,0,int((S+C)*SR)-j)[:,None];mix[int((S+C)*SR):]=0
# 4 the card; its last moment runs into the first
E=S+C;put(env(H[:int(D*SR)],0,0,.5,.25),E+.05,.25);put(boom(40,3,1.4),E+.02,.5);put(W2,E+1.6,.42,-.5)
for i in range(5):put(clink(),E+.25+i*.13,.10,-.6+.3*i)
ir=rg.normal(size=(int(1.4*SR),2))*np.exp(-np.arange(int(1.4*SR))/SR*4.2)[:,None];ir/=np.sqrt((ir**2).sum(0));wet=np.stack([fl(fftconvolve(mix[:,i],ir[:,i])[:N],180,4200) for i in(0,1)],1)
dry=mix+wet*.16;dry[int(3.7*SR):int(3.72*SR)]*=1;dry=np.tanh(dry*1.15)*.9;dry[-int(.05*SR):]*=np.linspace(1,0,int(.05*SR))[:,None]
w=wave.open('snd.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(dry,-1,1)*32767).astype('<i2').tobytes());print(T,np.abs(dry).max())
