"""Minimal Papyrus VM: runs the shipped .pex bytecode against a mock world. Latent calls are coroutines, as in game."""
import struct,math,heapq,random
OPS=[('nop',0),('iadd',3),('fadd',3),('isub',3),('fsub',3),('imul',3),('fmul',3),('idiv',3),('fdiv',3),('imod',3),('not',2),('ineg',2),('fneg',2),('assign',2),('cast',2),('eq',3),('lt',3),('lte',3),('gt',3),('gte',3),('jmp',1),('jmpt',2),('jmpf',2),('callmethod',3),('callparent',2),('callstatic',3),('return',1),('strcat',3),('propget',3),('propset',3),('array_create',2),('array_length',2),('array_get',3),('array_set',3),('array_find',4),('array_rfind',4)]
class Id(str):pass
class R:
    def __init__(s,b):s.b=b;s.p=0
    def u(s,f):v=struct.unpack_from('>'+f,s.b,s.p)[0];s.p+=struct.calcsize('>'+f);return v
    def st(s):n=s.u('H');v=s.b[s.p:s.p+n].decode('latin1');s.p+=n;return v
def load(path):
    r=R(open(path,'rb').read());assert r.u('I')==0xFA57C0DE;maj,mi,gid=r.u('B'),r.u('B'),r.u('H');r.u('Q');hdr=(maj,mi,gid,r.st(),r.st(),r.st());T=[r.st() for _ in range(r.u('H'))];S=lambda:T[r.u('H')]
    if r.u('B'):
        r.u('Q')
        for _ in range(r.u('H')):r.p+=7;n=r.u('H');r.p+=2*n
    for _ in range(r.u('H')):r.p+=3
    def val():
        t=r.u('B');return None if t==0 else Id(S()) if t==1 else S() if t==2 else r.u('i') if t==3 else r.u('f') if t==4 else bool(r.u('B'))
    def func():
        f=dict(ret=S());S();r.u('I');f['flags']=r.u('B');f['params']=[(S(),S()) for _ in range(r.u('H'))];f['locals']=[(S(),S()) for _ in range(r.u('H'))];C=[]
        for _ in range(r.u('H')):
            o,n=OPS[r.u('B')];a=[val() for _ in range(n)]
            if o.startswith('call'):a.append([val() for _ in range(val())])
            C.append((o,a))
        f['code']=C;return f
    objs=[]
    for _ in range(r.u('H')):
        n=S();sz=r.u('I');end=r.p+sz-4;o=dict(name=n,parent=S());S();r.u('I');S();o['vars']={}
        for _ in range(r.u('H')):k=S();t=S();r.u('I');o['vars'][k.lower()]=(t,val())
        o['props']={}
        for _ in range(r.u('H')):
            k=S();t=S();S();r.u('I');fl=r.u('B');assert fl&4,'only auto props';o['props'][k.lower()]=(t,S().lower())
        o['funcs']={}
        for _ in range(r.u('H')):
            st=S()
            for _ in range(r.u('H')):k=S();o['funcs'][k.lower()]=func()
        assert r.p==end,(r.p,end);objs.append(o)
    assert r.p==len(r.b);return hdr,objs[0]
DEF={'int':0,'float':0.0,'bool':False,'string':''}
class Script:
    def __init__(s,path,vm,native,props):
        s.hdr,s.o=load(path);s.vm=vm;s.native=native;s.v={k:(DEF.get(t.lower()) if d is None else d) for k,(t,d) in s.o['vars'].items()};s.cls=s.o['name']
        for k,v in props.items():
            t,var=s.o['props'][k.lower()];s.v[var]=v
        miss=[k for k,(t,var) in s.o['props'].items() if k not in [x.lower() for x in props]];assert not miss,('unset property',miss)
    def prop(s,k):return s.v[s.o['props'][k.lower()][1]]
    def has(s,f):return f.lower() in s.o['funcs']
    def call(s,name,args=()):
        f=s.o['funcs'][name.lower()];L={p[0].lower():a for p,a in zip(f['params'],args)};ty={n.lower():t.lower() for n,t in f['params']+f['locals']};assert len(args)==len(f['params']),(name,args)
        for n,t in f['locals']:L[n.lower()]=DEF.get(t.lower())
        def g(x):
            if isinstance(x,Id):
                k=x.lower()
                if k=='self':return s
                if k in L:return L[k]
                return s.v[k]
            return x
        def put(d,v):
            k=d.lower()
            if k=='::nonevar':L[k]=None;return
            t=(ty.get(k) if k in L else s.o['vars'][k][0].lower())
            if t=='float' and isinstance(v,int) and not isinstance(v,bool):raise TypeError(f'{name}: int stored in float {d}')
            if t=='int' and (isinstance(v,float) or isinstance(v,bool)):raise TypeError(f'{name}: {type(v)} stored in int {d}')
            (L if k in L else s.v)[k]=v
        pc=0;C=f['code'];n=0
        while pc<len(C):
            n+=1;s.vm.ops+=1;assert n<200000,'runaway loop in '+name
            o,a=C[pc];np_=pc+1
            if o in('iadd','fadd'):put(a[0],g(a[1])+g(a[2]))
            elif o in('isub','fsub'):put(a[0],g(a[1])-g(a[2]))
            elif o in('imul','fmul'):put(a[0],g(a[1])*g(a[2]))
            elif o=='idiv':put(a[0],int(g(a[1])/g(a[2])))
            elif o=='fdiv':put(a[0],g(a[1])/g(a[2]))
            elif o=='imod':put(a[0],int(math.fmod(g(a[1]),g(a[2]))))
            elif o=='not':x=g(a[1]);put(a[0],not x)
            elif o in('ineg','fneg'):put(a[0],-g(a[1]))
            elif o=='assign':put(a[0],g(a[1]))
            elif o=='cast':
                x=g(a[1]);k=a[0].lower();t=ty.get(k) or s.o['vars'].get(k,('',))[0].lower();put(a[0],float(x or 0) if t=='float' else int(x or 0) if t=='int' else bool(x) if t=='bool' else str(x) if t=='string' else x)
            elif o in('eq','lt','lte','gt','gte'):
                x,y=g(a[1]),g(a[2]);put(a[0],x is y or x==y if o=='eq' else x<y if o=='lt' else x<=y if o=='lte' else x>y if o=='gt' else x>=y)
            elif o=='jmp':np_=pc+a[0]
            elif o=='jmpt':np_=pc+a[1] if g(a[0]) else np_
            elif o=='jmpf':np_=np_ if g(a[0]) else pc+a[1]
            elif o=='callmethod':
                ob=g(a[1]);ar=[g(x) for x in a[3]];assert ob is not None,f'{name}: {a[0]} called on None';v=yield from s.vm.method(ob,a[0],ar);put(a[2],v) if v is not None or not a[2].lower()=='::nonevar' else None
            elif o=='callstatic':v=yield from s.vm.static(a[0],a[1],[g(x) for x in a[3]]);put(a[2],v)
            elif o=='return':return g(a[0])
            elif o=='propget':put(a[2],g(a[1]).prop(a[0]))
            elif o=='array_create':t=(ty.get(a[0].lower()) or s.o['vars'][a[0].lower()][0].lower())[:-2];put(a[0],[DEF.get(t)]*g(a[1]))
            elif o=='array_length':put(a[0],len(g(a[1])))
            elif o=='array_get':x=g(a[1]);i=g(a[2]);assert 0<=i<len(x),(name,'index',i,len(x));put(a[0],x[i])
            elif o=='array_set':x=g(a[0]);i=g(a[1]);assert 0<=i<len(x),(name,'index',i);x[i]=g(a[2])
            elif o=='array_find':x=g(a[0]);v=g(a[2]);i=g(a[3]);put(a[1],next((j for j in range(i,len(x)) if x[j] is v),-1))
            else:raise NotImplementedError(o)
            pc=np_
        return None
