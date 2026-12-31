import os,sys;HM=os.environ.get("HATMAN_ROOT") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
"""Independent read-back of HatMan.esp: structure, script properties against the compiled scripts, every FormID resolved, every asset present."""
import struct,sys,os,re,glob;sys.path.insert(0,HM+'/tools');from pexvm import load
D=open(HM+'/mod/HatMan.esp','rb').read();REC={};CNT=[0]
def walk(b,e):
    while b<e:
        t=D[b:b+4]
        if t==b'GRUP':sz=struct.unpack_from('<I',D,b+4)[0];assert b+sz<=e;CNT[0]+=1;walk(b+24,b+sz);b+=sz
        else:
            sz,fl,i=struct.unpack_from('<III',D,b+4);q=b+24;S=[];CNT[0]+=1
            while q<b+24+sz:k=D[q:q+4];n=struct.unpack_from('<H',D,q+4)[0];S.append((k,D[q+6:q+6+n]));q+=6+n
            assert q==b+24+sz;assert i not in REC,hex(i);REC[i]=(t.decode(),S,fl);b+=24+sz
    assert b==e
walk(0,len(D));n=struct.unpack_from('<I',REC[0][1][0][1],4)[0];assert n==CNT[0]-1,(n,CNT)
VAN={}
for f in glob.glob(HM+'/deps/formkeys/*SkyrimSE/Skyrim/*.cs'):
    for m in re.finditer(r'> (\w+) => (?:Construct|new)\((?:ModKey\.MakeFormKey\()?(0x[0-9a-fA-F]+)',open(f).read()):VAN[int(m[2],16)]=(os.path.basename(f)[:-3],m[1])
VAN.update({0x14:('Player','PlayerRef'),0x3B:('Static','XMarker'),0x38:('Global','GameHour')});used=set()
def ok(i):
    if i==0:return
    if i>>24==1:assert i in REC,hex(i)
    else:assert i in VAN,hex(i);used.add(VAN[i])
PX={f[:-4]:load(HM+'/mod/scripts/'+f)[1] for f in os.listdir(HM+'/mod/scripts')};np_=0
TY={1:None,2:'string',3:'int',4:'float',5:'bool'}
KIND=dict(Activator='ACTI',Potion='ALCH',Book='BOOK',Light='LIGH',GlobalVariable='GLOB',ImageSpaceModifier='IMAD',Sound='SOUN',Message='MESG',FormList='FLST',Shout='SHOU',WordOfPower='WOOP',Static='STAT',HatMan_Quest='QUST',ReferenceAlias='QUST',ObjectReference='REFR',LeveledItem='LVLI',Actor='ACHR');VK=dict(Activator='Activator',Global='GLOB',ImageSpaceAdapter='IMAD',LeveledItem='LVLI',PlacedObject='REFR',Static='STAT',Player='ACHR')
def vmad(d,rt):
    global np_;q=[0]
    def u(f):v=struct.unpack_from('<'+f,d,q[0])[0];q[0]+=struct.calcsize('<'+f);return v
    def st():n=u('H');q[0]+=n;return d[q[0]-n:q[0]].decode()
    def ob():u('H');a=u('h');i=u('I');ok(i);return i,a
    def kind(i):return REC[i][0] if i>>24 else VK.get(VAN[i][0],VAN[i][0])
    def scripts(n):
        global np_
        for _ in range(n):
            s=st();u('B');P=PX[s]['props'];seen=set()
            for _ in range(u('H')):
                k=st();t=u('B');u('B');want=P[k.lower()][0];seen.add(k.lower());np_+=1
                if t==1:i,a=ob();assert KIND[want]==kind(i),(s,k,want,kind(i));assert (a>=0)==(want=='ReferenceAlias')
                elif t==11:
                    for _ in range(u('I')):i,a=ob();assert KIND[want[:-2]]==kind(i),(s,k,want,kind(i))
                else:assert TY[t]==want.lower(),(s,k,want,t);u({3:'i',4:'f',5:'B'}[t])
            assert seen==set(P),(s,set(P)^seen)
    assert (u('h'),u('h'))==(5,2);scripts(u('H'))
    if rt=='QUST':
        u('B');assert u('H')==0;st()
        for _ in range(u('H')):ob();u('h');u('h');scripts(u('H'))
    assert q[0]==len(d)
one={'GNAM','ONAM','SDSC','NNAM','QNAM','INAM','YNAM','ZNAM','EFID','ETYP','CNAM','BNAM','LNAM','KWDA','NAME','ALFR','VTCK'};files=[]
for i,(t,S,fl) in REC.items():
    for k,d in S:
        k=k.decode('latin1')
        if k=='VMAD':vmad(d,t)
        elif k=='MODL':files.append('meshes\\'+d[:-1].decode())
        elif k=='ANAM' and t=='SNDR':files.append(d[:-1].decode())
        elif k in one and len(d)%4==0 and not(t=='SNDR' and k in('CNAM','LNAM','BNAM')) and not(t in('TES4','IMAD')) and not(t in('QUST','MESG','BOOK','LSCR') and k in('CNAM','NNAM','QNAM') and t!='LSCR') and not(t=='LSCR' and k=='ONAM') and not(t=='COBJ' and k=='NAM1') and not(t=='SPEL' and k=='SNAM'):
            for (x,) in struct.iter_unpack('<I',d):
                try:ok(x)
                except AssertionError:print('BAD',t,S[0][1],k,d);raise
        elif k=='CNTO':ok(struct.unpack('<Ii',d)[0])
        elif k=='SNAM' and t=='SHOU':a,b,_=struct.unpack('<IIf',d);ok(a);ok(b)
have={os.path.relpath(os.path.join(a,f),HM+'/mod').replace('/','\\').lower() for a,_,F in os.walk(HM+'/mod') for f in F}
import subprocess
for f in glob.glob(HM+'/mod/meshes/hatman/*.nif'):
    for x in re.findall(rb'textures\\[\w\\]+\.dds',open(f,'rb').read()):files.append(x.decode())
miss={f for f in files if f.lower() not in have};assert not miss,miss
from collections import Counter;print('records',Counter(r[0] for r in REC.values()));print(np_,'script properties match their compiled scripts;',len(set(files)),'asset paths all present');print('vanilla forms referenced:',sorted(b for a,b in used))
