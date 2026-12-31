import os,sys;HM=os.environ.get("HATMAN_ROOT") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys,random,math;sys.path.insert(0,HM+'/tools');from pexvm import *
class Cel:
    def __init__(s,i):s.i=i
class Form:
    def __init__(s,n,**k):s.n=n;s.__dict__.update(k)
    def __repr__(s):return s.n
class Ref(Form):
    def __init__(s,n,cell,on=True):super().__init__(n);s.p=[0.,0.,0.];s.a=0.;s.cell=cell;s.on=on;s.tr=None
class World:
    def __init__(W,wall=None,log=True):
        W.t=0.;W.day=10.5;W.scale=20/86400.;W.q=[];W.npcs=[];W.n=0;W.ops=0;W.log=log;W.lines=[];W.out=Cel(False);W.P=Ref('Player',W.out);W.av=dict(Health=200.,Stamina=150.,Magicka=150.);W.hold=False;W.items=[];W.upd={};W.updg={};W.menu=0;W.answer=1;W.snd={};W.sid=0;W.lists={};W.refs=[];W.wall=wall;W.fx=[];W.pitch=40;W.freeze=0;W.maxhold=0;W.held_at=None
    def say(W,*a):
        m=' '.join(map(str,a));W.lines.append((round(W.t,1),m))
        if W.log:print(f'{W.t:7.1f}s  {m}')
    def go(W,gen,d=0.):W.n+=1;heapq.heappush(W.q,(W.t+d,W.n,gen))
    def run(W,secs,step=None):
        end=W.t+secs
        while True:
            nx=W.q[0][0] if W.q else 1e18;nt=min(end,nx,W.t+.1);dt=nt-W.t;W.t=nt;W.day+=dt*W.scale
            if W.held_at is not None:W.maxhold=max(W.maxhold,W.t-W.held_at)
            for r in W.refs:
                if r.tr:
                    x=[b-a for a,b in zip(r.p,r.tr[0])];d=math.dist(r.p,r.tr[0]);m=r.tr[2]*dt
                    if d<=m or d==0:r.p=list(r.tr[0]);r.a=r.tr[1];r.tr=None
                    else:r.p=[a+b/d*m for a,b in zip(r.p,x)]
            if step and not W.hold:step(W,dt)
            for s,(due,) in list(W.upd.items()):
                if W.t>=due:del W.upd[s];W.go(s.call('OnUpdate'))
            for s,(due,) in list(W.updg.items()):
                if W.day>=due:del W.updg[s];W.go(s.call('OnUpdateGameTime'))
            while W.q and W.q[0][0]<=W.t+1e-9:
                _,_,g=heapq.heappop(W.q)
                try:d=next(g);W.go(g,d)
                except StopIteration:pass
            if W.t>=end-1e-9:return
    def method(W,o,f,a):
        l=f.lower()
        if isinstance(o,Script) and o.has(f):return (yield from o.call(f,a))
        return (yield from W.nat(o,l,a))
    def static(W,c,f,a):
        l=(c+'.'+f).lower()
        if l=='utility.wait':yield a[0];return None
        if l=='utility.getcurrentgametime':return W.day
        if l=='utility.randomfloat':return random.uniform(*a)
        if l=='math.sin':return math.sin(math.radians(a[0]))
        if l=='math.cos':return math.cos(math.radians(a[0]))
        if l=='game.disableplayercontrols':assert len(a)==9;W.hold=True;W.held_at=W.t;return
        if l=='game.enableplayercontrols':assert len(a)==9;W.hold=False;W.held_at=None;return
        if l=='game.forcefirstperson':return
        if l=='game.findrandomactor':c=[n for n in W.npcs+[W.P] if math.dist(n.p,a[:3])<a[3]];return random.choice(c) if c else None
        if l in('game.teachword','game.unlockword'):W.words=getattr(W,'words',[])+[a[0].n];return
        if l in('game.shakecamera','game.shakecontroller'):assert len(a)==3;return
        if l=='imagespacemodifier.removecrossfade':W.fx.append(('clear',W.t));return
        if l=='sound.setinstancevolume':assert a[0] in W.snd;return
        if l=='sound.stopinstance':W.snd.pop(a[0]);return
        raise NotImplementedError(l,a)
        yield
    def nat(W,o,l,a):
        if False:yield
        P=W.P
        if l=='isrunning':return True
        if l=='registerforsingleupdate':W.upd[o]=(W.t+a[0],);return
        if l=='registerforsingleupdategametime':W.updg[o]=(W.day+a[0]/24,);return
        if l=='registerforsleep':return
        if l=='getowningquest':return W.quest
        if l=='hasform':return a[0] in o.forms
        if l=='addform':assert len(a)==3;W.lists.setdefault(o.n,[]).append(a);return
        if l=='getvalue':return o.v if o is not W.gh else (W.day%1)*24
        if l=='setvalue':
            assert isinstance(a[0],float)
            if o is W.gh:W.day=math.floor(W.day)+a[0]/24
            else:o.v=a[0]
            return
        if l=='show':
            assert len(a)==9;txt=o.text%tuple(a[:o.text.count('%.0f')]) if '%.0f' in o.text else o.text;W.say(('[BOX] ' if o.box else '[note] ')+txt.replace('\n',' / '))
            if o.box:yield 2.0
            return W.answer if o.buttons>1 else 0
        if l in('apply','applycrossfade','popto'):W.fx.append((l,o.n,W.t));return
        if l=='play':
            W.sid+=1;W.say('   (sound)',o.n)
            if 'Haunt' in o.n:W.snd[W.sid]=o
            return W.sid
        # references
        if l=='getpositionx':return o.p[0]
        if l=='getpositiony':return o.p[1]
        if l=='getpositionz':return o.p[2]
        if l=='getanglez':return o.a
        if l=='getdistance':return math.dist(o.p,a[0].p)
        if l=='getheadingangle':h=math.degrees(math.atan2(a[0].p[0]-o.p[0],a[0].p[1]-o.p[1]))-o.a;return (h+180)%360-180
        if l=='getparentcell':return o.cell
        if l=='isinterior':return o.i
        if l=='is3dloaded':return o.on and math.dist(o.p,P.p)<9000 and not(o.cell.i!=P.cell.i or(P.cell.i and o.cell is not P.cell))
        if l=='isdisabled':return not o.on
        if l in('enable','enablenowait'):assert len(a)==1;o.on=True;W.say(f'   {o.n} appears, {math.dist(o.p,P.p):.0f} units away') if 'Light' not in o.n else 0;return
        if l in('disable','disablenowait'):assert len(a)==1;o.on=False;return
        if l=='moveto':
            assert len(a)==5;o.p=[P1+d for P1,d in zip(a[0].p,a[1:4])];o.cell=a[0].cell;yield .02;return
        if l=='setangle':
            if o is P:W.pitch=a[0]
            o.a=a[2]%360;yield .02;return
        if l=='stoptranslation':o.tr=None;return
        if l=='translateto':assert len(a)==8;o.tr=(a[:3],a[5],a[6]);return
        if l=='forcerefto':o.ref=a[0];return
        if l in('setobjectivedisplayed','setobjectivecompleted'):W.say('   (journal)',l[12:],a[0]);return
        if l=='getitemcount':return sum(n for i,n in W.items if i==a[0].n)
        if l=='removeitem':assert len(a)==4;W.items.append((a[0].n,-a[1]));return
        if l=='placeatme':r=Ref(a[0].n,o.cell,not a[3]);r.p=[float(x) for x in o.p];W.refs.append(r);return r
        if l=='additem':W.items.append((a[0].n,a[1]));return
        if l=='addshout':W.shout=a[0];return True
        if l=='ischild':return getattr(o,'child',False)
        if l=='pushactoraway':assert len(a)==2;a[0].pushed=True;return
        if l=='getbaseactorvalue':return 200. if o is P else o.base
        if o in W.npcs:
            if l=='isdead':return o.hp<=0
            if l=='damageactorvalue':o.hp-=a[1];return
        if l=='isdead':return W.av['Health']<=0
        if l=='getactorvalue':return W.av[a[0]]
        if l=='damageactorvalue':W.av[a[0]]=max(0. if a[0]!='Health' else -99,W.av[a[0]]-a[1]);return
        if l=='haslos':
            if W.wall is None:return True
            h=math.degrees(math.atan2(a[0].p[0]-P.p[0],a[0].p[1]-P.p[1]))%360;return not(W.wall[0]<=h<=W.wall[1])
        raise NotImplementedError(o,l,a)
