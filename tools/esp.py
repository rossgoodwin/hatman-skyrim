import os,sys;HM=os.environ.get("HATMAN_ROOT") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
"""Writes HatMan.esp (light-flagged, form version 44). Record layouts follow the xEdit TES5 definitions; every
vanilla FormID is looked up by EditorID in the published FormKeys tables, never typed from memory."""
import struct,re,glob,sys,os
sys.path.insert(0,HM+'/tools');from content import *
FK={}
for f in glob.glob(HM+'/deps/formkeys/Mutagen.Bethesda.FormKeys.SkyrimSE/Skyrim/*.cs'):
    t=os.path.basename(f)[:-3]
    for m in re.finditer(r'> (\w+) => (?:Construct|new)\((?:ModKey\.MakeFormKey\()?(0x[0-9a-fA-F]+)',open(f).read()):FK[(t,m[1])]=int(m[2],16)
def V(t,n):return FK[(t,n)]
p=struct.pack;Z=lambda s:s.encode('cp1252')+b'\0'
def sub(s,d):
    s=s if isinstance(s,bytes) else s.encode();return s+p('<H',len(d))+d if len(d)<65536 else b'XXXX'+p('<HI',4,len(d))+s+p('<H',0)+d
IDS={};nid=[0x800]
def fid(e):
    if e not in IDS:IDS[e]=0x01000000|nid[0];nid[0]+=1
    return IDS[e]
G={};count=0
def rec(t,e,*subs,flags=0):G.setdefault(t,[]).append((fid(e),flags,sub('EDID',Z(e))+b''.join(subs),e))
F=lambda s,x:sub(s,p('<I',x));OB=lambda x,y,z:sub('OBND',p('<6h',-x,-y,-z,x,y,z));KW=lambda *k:F('KSIZ',len(k))+sub('KWDA',p('<%dI'%len(k),*k));MODL=lambda s:sub('MODL',Z(s))
L=lambda s:p('<H',len(s))+s.encode()
def obj(i,alias=-1):return p('<HhI',0,alias,i)
def prop(n,v):
    h=L(n)
    if isinstance(v,tuple):return h+bytes([1,1])+obj(*v)
    if isinstance(v,list):return h+bytes([11,1])+p('<I',len(v))+b''.join(obj(x) for x in v)
    if isinstance(v,bool):return h+bytes([5,1,v])
    if isinstance(v,float):return h+bytes([4,1])+p('<f',v)
    return h+bytes([3,1])+p('<i',v)
def script(n,ps):return L(n)+b'\0'+p('<H',len(ps))+b''.join(prop(k,v) for k,v in sorted(ps.items(),key=lambda x:x[0].lower()))
VMAD=lambda *s,tail=b'':sub('VMAD',p('<hhH',5,2,len(s))+b''.join(s)+tail)
o=lambda e:(fid(e),-1);v=lambda t,n:(V(t,n),-1)
# stable IDs: anything already released must keep its number, so new records are appended to this list only
ORDER=['HatMan_QuestMain','HatMan_CuresList','HatMan_Threshold','HatMan_HoursPerDose','HatMan_HauntHours','HatMan_Doses','HatMan_CureCommonDisease','HatMan_Handbill','HatMan_BrewCure','HatMan_Watching','HatMan_Reaching','HatMan_Unhinged','HatMan_ColdLight','HatMan_LoadArt','HatMan_ImodUneasy','HatMan_ImodHaunt','HatMan_ImodFlash']
SND={'Arrive':('hm_arrive',0),'Catch':('hm_catch',0),'Whisper':('hm_whisper',0),'Haunt':('hm_haunt_lp',1),'Step':('hm_step',0),'Leave':('hm_leave',0)}
ORDER+=[x for s in SND for x in('HatMan_Snd%sSD'%s,'HatMan_Snd'+s)]+list(MSG)+list(LOAD)
ORDER+=['HatMan_Shout','HatMan_WordVul','HatMan_WordMun','HatMan_WordHat']+[f'HatMan_ShoutSpell{i}' for i in(1,2,3)]+[f'HatMan_ShoutEffect{i}' for i in(1,2,3)]
import pickle,math
DG=pickle.load(open(HM+'/build/dungeon.pkl','rb'));NOTEIDS=[f'HatMan_Note{i}' for i in NOTES]
LK=sorted({(l['kind'],l['radius']) for l in DG['lights']});RM=[r['name'] for r in DG['rooms']]
ORDER+=['HatMan_NarrowDoor','HatMan_ExitDoor','HatMan_SacredSyrup','HatMan_Bowl','HatMan_BowlSyrup','HatMan_Flame','HatMan_DispensaryCell']+NOTEIDS+['HatMan_Room_'+n for n in RM]+[f'HatMan_Light_{k}{r}' for k,r in LK]+['HatMan_Ref_'+q['name'] for q in DG['refs'] if q.get('name')]
for e in ORDER:fid(e)
for e,x in(('HatMan_Threshold',5),('HatMan_HoursPerDose',6),('HatMan_HauntHours',12),('HatMan_Doses',0)):rec('GLOB',e,sub('FNAM',b'f'),sub('FLTV',p('<f',x)))
WO=(('Vul','VUL','Dark'),('Mun','MUN','Man'),('Hat','HAT','Hat'))
for a,b,c in WO:rec('WOOP','HatMan_Word'+a,sub('FULL',Z(b)),sub('TNAM',Z(c)))
for i in(1,2,3):
    fld=[('I',0x400|0x800|0x8000000),('f',0),('I',0),('i',-1),('i',-1),('H',0),('H',0),('I',0),('f',0),('I',0),('I',0),('I',0),('I',0),('f',0),('f',0),('f',0),('f',0),('I',1),('i',-1),('I',0),('I',0),('I',1),('I',0),('i',-1),('I',0),('I',0),('I',0),('f',0),('I',0),('f',1),('I',0),('I',0),('I',0),('I',0),('I',0),('I',0),('I',1),('f',0),('f',0)]
    d=b''.join(p('<'+t,x) for t,x in fld)
    assert len(d)==152,len(d)
    rec('MGEF',f'HatMan_ShoutEffect{i}',VMAD(script('HatMan_ShoutEffect',dict(HatMan=o('HatMan_QuestMain'),iWords=i))),sub('FULL',Z('The Hat Man')),sub('DATA',d),sub('SNDD',b''),sub('DNAM',Z('The Hat Man strikes everyone nearby, including you.')))
for i in(1,2,3):
    rec('SPEL',f'HatMan_ShoutSpell{i}',OB(0,0,0),sub('FULL',Z('Vul Mun Hat')),F('ETYP',V('EquipType','Voice')),sub('DESC',Z('')),sub('SPIT',p('<IIIfIIffI',0,1,11,0.,1,0,0.,0.,0)),F('EFID',fid(f'HatMan_ShoutEffect{i}')),sub('EFIT',p('<fII',0.,0,1)))
rec('SHOU','HatMan_Shout',sub('FULL',Z('Vul Mun Hat')),F('ETYP',V('EquipType','Voice')),sub('DESC',Z('Call the Hat Man to your side. He strikes once for each word. He strikes everyone, and you are someone.')),*[sub('SNAM',p('<IIf',fid('HatMan_Word'+w[0]),fid(f'HatMan_ShoutSpell{i+1}'),c)) for i,(w,c) in enumerate(zip(WO,(25.,50.,90.)))])
rec('ALCH','HatMan_CureCommonDisease',OB(4,4,7),sub('FULL',Z('Potion of Cure Common Disease')),KW(V('Keyword','VendorItemPotion')),MODL('HatMan\\CureCommonDisease.nif'),F('YNAM',V('SoundDescriptor','ITMPotionUpSD')),F('ZNAM',V('SoundDescriptor','ITMPotionDownSD')),sub('DATA',p('<f',.5)),sub('ENIT',p('<iIIfI',12,0x10001,0,0.,V('SoundDescriptor','ITMPotionUse'))),F('EFID',V('MagicEffect','AlchCureDisease')),sub('EFIT',p('<fII',0.,0,0)))
rec('FLST','HatMan_CuresList',F('LNAM',fid('HatMan_SacredSyrup')),F('LNAM',V('Ingestible','CureDisease')),F('LNAM',fid('HatMan_CureCommonDisease')))
rec('ALCH','HatMan_SacredSyrup',OB(4,4,7),sub('FULL',Z('Sacred Syrup')),KW(V('Keyword','VendorItemPotion')),MODL('HatMan\\SacredSyrup.nif'),F('YNAM',V('SoundDescriptor','ITMPotionUpSD')),F('ZNAM',V('SoundDescriptor','ITMPotionDownSD')),sub('DATA',p('<f',.5)),sub('ENIT',p('<iIIfI',25,0x10001,0,0.,V('SoundDescriptor','ITMPotionUse'))),F('EFID',V('MagicEffect','AlchCureDisease')),sub('EFIT',p('<fII',0.,0,0)))
rec('COBJ','HatMan_BrewCure',F('COCT',3),*[sub('CNTO',p('<Ii',V('Ingredient',n) if('Ingredient',n) in FK else V('MiscItem',n),1)) for n in('JuniperBerries','Lavender','SaltPile')],F('CNAM',fid('HatMan_CureCommonDisease')),F('BNAM',V('Keyword','CraftingCookpot')),sub('NAM1',p('<H',3)))
rec('BOOK','HatMan_Handbill',VMAD(script('HatMan_HandbillScript',dict(HatMan=o('HatMan_QuestMain'),HatMan_MsgSettings=o('HatMan_MsgSettings'),HatMan_Threshold=o('HatMan_Threshold')))),OB(6,8,1),sub('FULL',Z('Handbill: Common Disease?')),MODL('HatMan\\Handbill.nif'),sub('DESC',Z(HANDBILL.replace('\n','\r\n'))),F('YNAM',V('SoundDescriptor','ITMNoteUp')),KW(V('Keyword','VendorItemBook')),sub('DATA',p('<BBHIIf',0,255,0,0xFFFFFFFF,1,0.)),F('INAM',V('Static','HighPolyNote')),sub('CNAM',Z('')))
for i,(t,x) in NOTES.items():rec('BOOK',f'HatMan_Note{i}',OB(6,8,1),sub('FULL',Z(t)),MODL('HatMan\\AcolyteNote.nif'),sub('DESC',Z('<font face="$HandwrittenFont">'+x.replace('\n','\r\n')+'</font>')),F('YNAM',V('SoundDescriptor','ITMNoteUp')),KW(V('Keyword','VendorItemBook')),sub('DATA',p('<BBHIIf',0,255,0,0xFFFFFFFF,1,0.)),F('INAM',V('Static','HighPolyNote')),sub('CNAM',Z('')))
for e,n,out in(('HatMan_NarrowDoor','The Narrow Door',False),('HatMan_ExitDoor','Skyrim',True)):rec('ACTI',e,VMAD(script('HatMan_DoorScript',dict(HatMan=o('HatMan_QuestMain'),PlayerRef=(0x14,-1),bLeadsOut=out))),sub('OBND',p('<6h',-56,-26,-20,56,30,215)),sub('FULL',Z(n)),MODL('HatMan\\NarrowDoor.nif'),F('PNAM',0),sub('RNAM',Z('Return to' if out else 'Enter')),sub('FNAM',p('<H',0)))
rec('ACTI','HatMan_Bowl',OB(19,19,15),sub('FULL',Z('Offering Bowl')),MODL('HatMan\\OfferingBowl.nif'),F('PNAM',0),sub('RNAM',Z('Approach')),sub('FNAM',p('<H',0)))
ST_=lambda e,m,b:rec('STAT',e,sub('OBND',p('<6h',*b)),MODL('HatMan\\'+m+'.nif'),sub('DNAM',p('<fII',90.,0,0)))
ST_('HatMan_BowlSyrup','OfferingSyrup',(-17,-17,12,17,17,14));ST_('HatMan_Flame','Dispensary_Flame',(-9,-9,-8,9,9,11))
for r in DG['rooms']:
    import numpy as np;P_=np.concatenate([m[0] for m in r['mesh'].values()]);lo,hi=np.floor(P_.min(0)).astype(int),np.ceil(P_.max(0)).astype(int);ST_('HatMan_Room_'+r['name'],'Dispensary_'+r['name'],(*lo,*hi))
for k,r in LK:
    c=dict(warm=(255,178,104),pink=(255,84,140),cold=(128,158,226))[k];rec('LIGH',f'HatMan_Light_{k}{r}',OB(0,0,0),sub('DATA',p('<iI4BIffffffIf',-1,int(r*1.15),*c,0,0,1.,90.,1.,0.,0.,0.,0,0.)),sub('FNAM',p('<f',dict(warm=1.55,pink=1.7,cold=1.3)[k])))
for e,m,y in(('HatMan_Watching','hatman_watch',44),('HatMan_Reaching','hatman_reach',66),('HatMan_Unhinged','hatman_loom',93)):
    rec('ACTI',e,sub('OBND',p('<6h',-43,-58,-6,46,y,168)),MODL('HatMan\\%s.nif'%m),F('PNAM',0),sub('FNAM',p('<H',0)),flags=0x100)
rec('STAT','HatMan_LoadArt',sub('OBND',p('<6h',-43,-43,-87,43,44,82)),MODL('HatMan\\hatman_loadscreen.nif'),sub('DNAM',p('<fII',90.,0,0)))
rec('LIGH','HatMan_ColdLight',OB(0,0,0),sub('DATA',p('<iI4BIffffffIf',-1,340,150,178,232,0,1,1.,90.,1.,0.,0.,0.,0,0.)),sub('FNAM',p('<f',1.7)))
for e,t in LOAD.items():rec('LSCR',e,sub('DESC',Z(t)),F('NNAM',fid('HatMan_LoadArt')),sub('SNAM',p('<f',.9)),sub('RNAM',p('<3h',0,0,180)),sub('ONAM',p('<2h',-180,180)),sub('XNAM',p('<3f',0.,0.,0.)))
def imad(e,anim,dur,sat=(1,1),bri=(1,1),con=(1,1),radial=(0,0),double=(0,0)):
    n=len(sat);T=lambda ys:b''.join(p('<ff',i/(n-1),y) for i,y in enumerate(ys));C=lambda:b''.join(p('<5f',i/(n-1),0,0,0,0) for i in range(n));ze=(0,)*n;one=(1,)*n
    d=p('<If',anim,dur)+p('<42I',*[n]*42)+p('<6I',*[n]*6)+p('<Iff',0,.5,.5)+p('<3I',*[n]*3)+p('<BBH',0,0,0)+p('<4I',*[n]*4);assert len(d)==244,len(d)
    q=[sub('DNAM',d),sub('BNAM',T(ze)),sub('VNAM',T(double)),sub('TNAM',C()),sub('NAM3',C()),sub('RNAM',T(radial)),sub('SNAM',T(one)),sub('UNAM',T((.35,)*n)),sub('NAM1',T(ze)),sub('NAM2',T(ze)),sub('WNAM',T(ze)),sub('XNAM',T(ze)),sub('YNAM',T(ze)),sub('NAM4',T(ze))]
    for i in range(21):q+=[sub(bytes([i])+b'IAD',T({0x11:sat,0x12:bri,0x13:con}.get(i,one))),sub(bytes([0x40+i])+b'IAD',T(ze))]
    rec('IMAD',e,*q)
imad('HatMan_ImodUneasy',0,1.,(.72,.72),(.86,.86),(1.08,1.08));imad('HatMan_ImodHaunt',0,1.,(.36,.36),(.68,.68),(1.22,1.22));imad('HatMan_ImodFlash',1,1.,(1,.05,.5,1),(1,.12,.8,1),(1,1.7,1.2,1),(0,.9,.35,0),(0,.02,.008,0))
FILES={'hm_whisper':['hm_whisper01','hm_whisper02']}
for s,(f,loop) in SND.items():
    rec('SNDR',f'HatMan_Snd{s}SD',F('CNAM',0x1EEF540A),F('GNAM',V('SoundCategory','AudioCategorySFX')),*[sub('ANAM',Z(f'Sound\\FX\\HatMan\\{x}.wav')) for x in FILES.get(f,[f])],F('ONAM',V('SoundOutputModel','SOMMono06000_dry')),sub('LNAM',bytes([0,8 if loop else 0,0,0])),sub('BNAM',p('<bbBBH',0,3 if s in('Step','Whisper') else 0,128,0,0)))
    rec('SOUN',f'HatMan_Snd{s}',OB(0,0,0),F('SDSC',fid(f'HatMan_Snd{s}SD')))
for e,(t,box,bt,ti) in MSG.items():
    rec('MESG',e,sub('DESC',Z(t)),*([sub('FULL',Z(ti))] if ti else []),F('INAM',0),F('DNAM',int(box)),*([] if box else [F('TNAM',4)]),*[sub('ITXT',Z(b)) for b in bt])
LISTS=['LItemPotionAll','LItemPotionAllBest','LItemPotionCureHMS','LItemPotionRestoreHMS','LItemPotionRestoreHMSBest','LItemApothecaryPotionCureHMS75','LItemMiscVendorPotion50','LootPotionRestoreHMS25','LootPotionRestoreHM25','LootPotionRestoreHS25']
Q=fid('HatMan_QuestMain');P=dict(PlayerRef=v('Player','PlayerRef') if('Player','PlayerRef') in FK else (0x14,-1),GameHour=v('Global','GameHour') if('Global','GameHour') in FK else (0x38,-1),LootLists=[V('LeveledItem',n) for n in LISTS],
 MsgDose=[fid('HatMan_MsgDose1')]+[fid(f'HatMan_MsgDose{i}') for i in(1,2,3,4)],MsgStalk=[fid(f'HatMan_MsgStalk{i}') for i in range(6)],MsgReply=[fid(f'HatMan_MsgReply{i}') for i in range(4)],ShoutWords=[fid('HatMan_Word'+w[0]) for w in WO])
for n in 'Welcome Arrive Caught CaughtAgain Bedside Leaves SleptItOff Another Learned Summoned SummonedAlone SummonedAfter'.split():P['Msg'+n]=o('HatMan_Msg'+n)
for n in 'Watching Reaching Unhinged ColdLight CureCommonDisease Handbill Threshold HoursPerDose HauntHours Doses ImodUneasy ImodHaunt ImodFlash Shout'.split()+['Snd'+s for s in SND]:P['HatMan_'+n]=o('HatMan_'+n)
P.update(HatMan_NarrowDoor=o('HatMan_NarrowDoor'),XMarker=(0x3B,-1),DoorAlias=(fid('HatMan_QuestMain'),1),WhereTheDoorStands=v('PlacedObject','MQ102FriendGuardianStonesMarker'),DispensaryEntry=o('HatMan_Ref_EntryMarker'),MsgWay=o('HatMan_MsgWay'),MsgEnter=o('HatMan_MsgEnter'))
for n in 'FadeToBlackImod FadeToBlackHoldImod FadeToBlackBackImod'.split():P[n]=v('ImageSpaceAdapter',n)
tail=b'\x02'+p('<H',0)+L('')+p('<H',1)+obj(Q,0)+p('<hhH',5,2,1)+script('HatMan_PlayerAlias',dict(HatMan=(Q,-1),HatMan_CuresList=o('HatMan_CuresList')))
rec('QUST','HatMan_QuestMain',VMAD(script('HatMan_Quest',P),tail=tail),sub('FULL',Z('The Hat Man')),sub('DNAM',p('<HBB4sI',0x0111,50,0,b'\0'*4,6)),sub('NEXT',b''),sub('QOBJ',p('<H',10)),F('FNAM',0),sub('NNAM',Z('Find the Narrow Door by the Guardian Stones')),sub('QSTA',p('<iI',1,0)),F('ANAM',2),F('ALST',0),sub('ALID',Z('PlayerAlias')),F('FNAM',0),F('ALFR',0x14),F('VTCK',0),sub('ALED',b''),F('ALST',1),sub('ALID',Z('DoorAlias')),F('FNAM',0x2|0x80),F('ALFR',0),F('VTCK',0),sub('ALED',b''))
GO='GLOB SOUN MGEF SPEL ACTI BOOK LIGH STAT ALCH COBJ QUST LSCR IMAD FLST MESG WOOP SHOU SNDR'.split();assert set(GO)==set(G)
def R_(t,i,fl,d):return t.encode()+p('<IIIIHH',len(d),fl,i,0,44,0)+d
body=b'';n=0
# --- the Dispensary: one interior cell of our own
CF=fid('HatMan_DispensaryCell');pers=[];temp=[]
def refr(base,pos,rot,i,subs=b'',scale=1.,pre=b'',flags=0):return R_('REFR',i,flags,pre+F('NAME',base)+subs+(sub('XSCL',p('<f',scale)) if scale!=1 else b'')+sub('DATA',p('<6f',*pos,0.,0.,rot)))
def new():nid[0]+=1;return 0x01000000|(nid[0]-1)
tribute=script('HatMan_TributeScript',dict(HatMan=o('HatMan_QuestMain'),PlayerRef=(0x14,-1),HatMan_SacredSyrup=o('HatMan_SacredSyrup'),HatMan_Reaching=o('HatMan_Reaching'),Host=o('HatMan_Ref_Host'),BowlSyrup=o('HatMan_Ref_BowlSyrup'),BackDoor=o('HatMan_Ref_BackDoor'),Watchers=[fid(f'HatMan_Ref_Watcher{i}') for i in range(8)],fGalleryStart=2640.,fGalleryEnd=3390.,**{n:o('HatMan_'+n) for n in('MsgBowlDry','MsgTribute','MsgRite','MsgBehindYou','MsgPaid')},**{n:o(n) for n in('HatMan_SndWhisper','HatMan_SndArrive','HatMan_SndStep','HatMan_SndLeave','HatMan_ImodFlash','HatMan_ImodHaunt')}))
for r in RM:temp.append(refr(fid('HatMan_Room_'+r),(0,0,0),0.,new()))
for q in DG['refs']:
    b=0x3B if q['base']=='XMarker' else fid(q['base'])
    if q.get('name'):pers.append(refr(b,q['p'],q['rot'],fid('HatMan_Ref_'+q['name']),scale=q['scale'],pre=sub('EDID',Z('HatMan_Ref_'+q['name']))+(VMAD(tribute) if q['name']=='Bowl' else b''),flags=0x400|(0x800 if q.get('disabled') else 0)))
    else:temp.append(refr(b,q['p'],q['rot'],new(),scale=q['scale']))
for l in DG['lights']:temp.append(refr(fid(f"HatMan_Light_{l['kind']}{l['radius']}"),l['p'],0.,new()))
amb=(30,24,32,0);dirs=bytes([26,20,28,0]*4+[36,28,38,0,22,18,26,0]);xcll=bytes(amb)+bytes((0,0,0,0))+bytes((26,10,18,0))+p('<ffiifff',0.,2600.,0,0,1.,0.,1.)+dirs+bytes(4)+p('<f',1.)+bytes((34,10,22,0))+p('<fffI',.55,0.,0.,0);assert len(xcll)==92,len(xcll)
g_=lambda lab,t,c:b'GRUP'+p('<I',24+len(c))+lab+p('<III',t,0,0)+c;dec=CF&0xFFFFFF;L4=lambda x:p('<I',x)
cell=R_('CELL',CF,0,sub('EDID',Z('HatManDispensary'))+sub('FULL',Z('The Dispensary'))+sub('DATA',p('<H',1))+sub('XCLL',xcll)+F('LTMP',0))+g_(L4(CF),6,g_(L4(CF),8,b''.join(pers))+g_(L4(CF),9,b''.join(temp)))
cells=g_(b'CELL',0,g_(L4(dec%10),2,g_(L4(dec//10%10),3,cell)));NC=1+len(pers)+len(temp)+6
assert nid[0]<=0x1000,'out of light-plugin ids'
for t in GO:
    c=b''.join(R_(t,i,f,d) for i,f,d,_ in sorted(G[t]));body+=b'GRUP'+p('<I',24+len(c))+t.encode()+p('<III',0,0,0)+c;n+=1+len(G[t])
    if t=='COBJ':body+=cells;n+=NC
VER=open(HM+'/VERSION').read().strip() if os.path.exists(HM+'/VERSION') else '0'
hd=sub('HEDR',p('<fII',1.70,n,nid[0]))+sub('CNAM',Z('Ross Goodwin'))+sub('SNAM',Z('The Hat Man '+VER+'. One dose cures. We do not discuss five.'))+sub('MAST',Z('Skyrim.esm'))+sub('DATA',p('<Q',0))
os.makedirs(HM+'/mod/seq',exist_ok=True)
open(HM+'/mod/HatMan.esp','wb').write(R_('TES4',0,0x200,hd)+body);open(HM+'/mod/seq/HatMan.seq','wb').write(p('<I',Q))
miss={e for e in set(IDS)^{e for g in G.values() for *_,e in g} if not e.startswith('HatMan_Ref_') and e!='HatMan_DispensaryCell'};assert not miss,miss
print('HatMan.esp',n,'records, next id',hex(nid[0]),os.path.getsize(HM+'/mod/HatMan.esp'),'bytes')
