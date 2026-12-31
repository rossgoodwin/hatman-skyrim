import os,sys;HM=os.environ.get("HATMAN_ROOT") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys;sys.path.insert(0,HM+'/tools');from world import *;from content import MSG
D_=D=HM+'/mod/scripts/'
def new(**k):
    random.seed(3);W=World(**k);M={n:Form(n,text=t,box=b,buttons=len(bt)) for n,(t,b,bt,_) in MSG.items()};G=lambda n,v:Form(n,v=float(v));pot=Form('CureCommonDisease');van=Form('VanillaCureDisease');W.gh=Form('GameHour');W.pot,W.van=pot,van
    stones=Ref('GuardianStones',W.out);stones.p=[-9000.,3000.,700.];W.disp=Cel(True);entry=Ref('Entry',W.disp);entry.p=[0.,70.,4.];W.M=M
    ls=[Form('List%d'%i) for i in range(9)];P=dict(PlayerRef=W.P,HatMan_Watching=Form('Watching'),HatMan_Reaching=Form('Reaching'),HatMan_Unhinged=Form('UNHINGED'),HatMan_ColdLight=Form('Light'),HatMan_CureCommonDisease=pot,HatMan_Handbill=Form('Handbill'),LootLists=ls,HatMan_Threshold=G('thr',5),HatMan_HoursPerDose=G('hpd',6),HatMan_HauntHours=G('hh',12),HatMan_Doses=G('doses',0),GameHour=W.gh,MsgDose=[M['HatMan_MsgDose1']]+[M[f'HatMan_MsgDose{i}'] for i in(1,2,3,4)],MsgStalk=[M[f'HatMan_MsgStalk{i}'] for i in range(6)],MsgReply=[M[f'HatMan_MsgReply{i}'] for i in range(4)],**{n:M['HatMan_'+n] for n in('MsgWelcome','MsgArrive','MsgCaught','MsgCaughtAgain','MsgBedside','MsgLeaves','MsgSleptItOff','MsgAnother','MsgLearned','MsgSummoned','MsgSummonedAlone','MsgSummonedAfter','MsgWay','MsgEnter')},HatMan_NarrowDoor=Form('NarrowDoor'),XMarker=Form('XMarker'),DoorAlias=Form('DoorAlias'),WhereTheDoorStands=stones,DispensaryEntry=entry,HatMan_Shout=Form('VulMunHat'),ShoutWords=[Form(x) for x in('VUL','MUN','HAT')],**{n:Form(n) for n in('HatMan_ImodUneasy','HatMan_ImodHaunt','HatMan_ImodFlash','FadeToBlackImod','FadeToBlackHoldImod','FadeToBlackBackImod','HatMan_SndArrive','HatMan_SndCatch','HatMan_SndWhisper','HatMan_SndHaunt','HatMan_SndStep','HatMan_SndLeave')})
    Q=Script(D_+'HatMan_Quest.pex',W,None,P);W.quest=Q;A=Script(D_+'HatMan_PlayerAlias.pex',W,None,dict(HatMan=Q,HatMan_CuresList=Form('cures',forms=[pot,van])));B=Script(D_+'HatMan_HandbillScript.pex',W,None,dict(HatMan=Q,HatMan_MsgSettings=M['HatMan_MsgSettings'],HatMan_Threshold=P['HatMan_Threshold']));W.Q,W.A,W.B,W.D=Q,A,B,P['HatMan_Doses'];W.go(Q.call('OnInit'));W.run(12);return W
drink=lambda W,f=None:W.go(W.A.call('OnObjectEquipped',[f or W.pot,None]))
him=lambda W:W.Q.v['rhim'];H=lambda W:W.Q.v['bhaunting'];vis=lambda W:[r.n for r in W.refs if r.on and r.n in('Watching','Reaching','UNHINGED')]
print('--- 1. five doses, stare at him, then turn your back');W=new();print('given',W.items,'| lists stocked',{len(v) for v in W.lists.values()})
for i in range(4):drink(W);W.run(6);assert not H(W)
drink(W,W.van);W.run(16);assert H(W) and not W.hold and W.pitch==0;d0=math.dist(him(W).p,W.P.p);W.run(3);d1=math.dist(him(W).p,W.P.p);print('  watched for 3 s: %.0f -> %.0f units'%(d0,d1));assert 5<d0-d1<30
W.P.a=(W.P.a+180)%360;W.run(26);txt=' '.join(x[1] for x in W.lines);assert 'UNHINGED' in txt and W.av['Health']>0;assert not W.hold;print('  health after catch',W.av['Health'],'longest control lock %.1fs'%W.maxhold)
print('--- 2. sleep it off');W.go(W.Q.call('OnSleepStop',[False]));W.run(20);assert not H(W) and not vis(W) and not W.hold and not W.snd and W.D.v==0
print('--- 3. ten at once from the inventory: arrive, then doses while haunted add more of him');W=new(log=False);[drink(W) for _ in range(10)];W.run(25);assert H(W);W.Q.v['fcalmuntil']=99.;[drink(W) for _ in range(6)];W.run(5);print('  visible:',vis(W));assert len(vis(W))==5
print('--- 4. facing a wall on arrival');W=new(log=False,wall=(320,360));W.P.a=340.;[drink(W) for _ in range(5)];W.run(9);h=math.degrees(math.atan2(him(W).p[0]-W.P.p[0],him(W).p[1]-W.P.p[1]))%360;print('  he stands at heading %.0f, wall is 320-360'%h);assert not 320<=h<=360
print('--- 5. run for it, through a door, for the whole haunt');W=new(log=False);W.answer=0;[drink(W) for _ in range(5)];W.run(20);c0=sum('UNHINGED' in x[1] for x in W.lines)
def flee(W,dt):
    a=math.radians(W.P.a);W.P.p[0]+=math.sin(a)*370*dt;W.P.p[1]+=math.cos(a)*370*dt;W.P.p[2]=40*math.sin(W.P.p[1]/900)
W.run(40,flee);assert math.dist(him(W).p,W.P.p)<2700;inn=Cel(True);W.P.cell=inn;W.P.p=[50000.,0.,0.];W.run(6);print('  followed inside:',him(W).cell is inn,'%.0f units away'%math.dist(him(W).p,W.P.p));assert him(W).cell is inn and math.dist(him(W).p,W.P.p)<900
W.run(3600,lambda W,dt:setattr(W.P,'a',(W.P.a+40*dt)%360));print('  one real hour later: haunting',H(W),'visible',vis(W),'locked',W.hold,'health %.0f'%W.av['Health'],'max lock %.1fs'%W.maxhold);assert not H(W) and not vis(W) and not W.hold and W.maxhold<25
print('--- 6. doses wear off; one a day is safe');W=new(log=False)
for i in range(12):drink(W);W.run(5);W.day+=.6;W.run(5)
assert not H(W);print('  12 potions over a week: haunting',H(W),'doses',W.D.v)
print('--- 7. reload mid-haunt, and the handbill way out');W=new(log=False);[drink(W) for _ in range(5)];W.run(20);W.upd.clear();W.updg.clear();W.snd.clear();W.go(W.A.call('OnPlayerLoadGame'));W.run(4);assert W.snd and W.upd or W.Q.v['bbusy'];W.answer=4;W.go(W.B.call('OnRead'));W.run(6);assert not H(W) and not vis(W) and not W.hold;print('  banished cleanly')
print('--- 8. killed by something else while haunted');W=new(log=False);[drink(W) for _ in range(5)];W.run(20);W.av['Health']=-5;W.run(5);assert not H(W) and not vis(W);print('  cleans up')
print('--- 9. the shout: three words, in a brawl');W=new();[drink(W) for _ in range(5)];W.log=False;W.run(20);W.go(W.Q.call('LearnHisName'));W.run(5);print('  learned',W.words,W.shout);assert W.words==['VUL','VUL','MUN','MUN','HAT','HAT'];W.go(W.Q.call('Banish'));W.run(3);W.log=True;W.av['Health']=200.
def npc(n,hp,x,child=False):r=Ref(n,W.P.cell);r.p=[x,60.,0.];r.hp=r.base=float(hp);r.child=child;W.npcs.append(r);return r
B1,L,K,F,D=npc('Bandit',150,200),npc('Lydia',400,-150),npc('Child',50,300,True),npc('Far guard',300,4000),npc('Dragon',1500,900)
S=Script(D_ + 'HatMan_ShoutEffect.pex',W,None,dict(HatMan=W.Q,iWords=3));W.go(S.call('OnEffectStart',[W.P,W.P]));W.run(12);print('  bandit %d  Lydia %d  child %d  far guard %d  dragon %d  you %d/200'%(B1.hp,L.hp,K.hp,F.hp,D.hp,W.av['Health']));assert B1.hp<=0 and L.hp<400 and K.hp==50 and F.hp==300 and D.hp==1500-3*465 and abs(W.av['Health']-80)<.1 and not vis(W)
W.npcs=[];S.v[S.o['props']['iwords'][1]]=1;W.go(S.call('OnEffectStart',[W.P,W.P]));W.run(6)
print('--- 10. the Dispensary: card, door, gallery, tribute, home');W=new();W.log=False;[drink(W) for _ in range(5)];W.run(25);assert W.Q.v['rdoor'] is not None and not hasattr(W,'words');W.log=True
from collections import OrderedDict;import pickle
D=pickle.load(open(HM+'/build/dungeon.pkl','rb'));RR={}
for q in D['refs']:
    if q.get('name'):r=Ref(q['name'],W.disp,not q.get('disabled'));r.p=list(q['p']);r.a=math.degrees(q['rot']);RR[q['name']]=r;W.refs.append(r)
mk=lambda out:Script(D_+'HatMan_DoorScript.pex',W,None,dict(HatMan=W.Q,PlayerRef=W.P,bLeadsOut=out));outd,ind=mk(False),mk(True)
syr=Form('SacredSyrup');w=[RR[f'Watcher{i}'] for i in range(8)]
B=Script(D_+'HatMan_TributeScript.pex',W,None,dict(HatMan=W.Q,PlayerRef=W.P,HatMan_SacredSyrup=syr,HatMan_Reaching=Form('Reaching'),Host=RR['Host'],BowlSyrup=RR['BowlSyrup'],BackDoor=RR['BackDoor'],Watchers=w,fGalleryStart=2640.,fGalleryEnd=3390.,**{n:W.M['HatMan_'+n] for n in('MsgBowlDry','MsgTribute','MsgRite','MsgBehindYou','MsgPaid')},**{n:Form(n) for n in('HatMan_SndWhisper','HatMan_SndArrive','HatMan_SndStep','HatMan_SndLeave','HatMan_ImodFlash','HatMan_ImodHaunt')}))
B.p=RR['Bowl'].p;B.a=0.;B.cell=W.disp;B.on=True;B.n='Bowl';B.tr=None
W.P.p=[-9000.,2900.,700.];home=list(W.P.p);W.go(outd.call('OnActivate',[W.P]));W.run(5);assert W.P.cell is W.disp and W.P.p==[0.,70.,4.];W.go(B.call('OnCellAttach'))
W.log=False;start=[list(x.p) for x in w];W.P.a=0.
def walk(W,dt):
    if W.P.p[1]<3380:W.P.p[1]+=150*dt;W.P.p[2]=0. if W.P.p[1]<456 else -300.
W.run(17,walk);assert all(a==b.p for a,b in zip(start,w));W.run(6,walk);d=[math.dist(W.P.p,x.p) for x in w];print('  gallery: moved',sum(a!=b.p for a,b in zip(start,w)),'of 8, nearest %.0f units'%min(d));assert min(d)>100 and any(a!=b.p for a,b in zip(start,w))
W.log=True;b=RR['Bowl'].p;W.P.p=[b[0]+5,b[1]-60,-258.];W.items+=[('SacredSyrup',3)];W.go(B.call('OnActivate',[W.P]));W.run(4);W.items+=[('SacredSyrup',4)];W.answer=0;W.go(B.call('OnActivate',[W.P]));W.run(24)
assert W.words and not W.hold and RR['BackDoor'].on and RR['Host'].on and RR['BowlSyrup'].on and sum(n for i,n in W.items if i=='SacredSyrup')==2
print('  behind the player now:',sum(abs(W.nat(W.P,'getheadingangle',[x]).send(None) if 0 else ((math.degrees(math.atan2(x.p[0]-W.P.p[0],x.p[1]-W.P.p[1]))-W.P.a+180)%360-180))>90 for x in w),'of 8')
W.go(B.call('OnActivate',[W.P]));W.run(3);W.go(ind.call('OnActivate',[W.P]));W.run(5);assert W.P.cell is W.out and W.P.p==home;print('  back outside where we started')
print('ALL PASS',W.ops)
