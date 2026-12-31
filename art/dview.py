import os,sys;HM=os.environ.get("HATMAN_ROOT") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys;from beauty import *;import pickle
D=pickle.load(open(HM+'/build/dungeon_ao.pkl','rb'));M=HM+'/mod/meshes/hatman/'
MODEL=dict(HatMan_SacredSyrup='sacredsyrup',HatMan_ExitDoor='narrowdoor',HatMan_Bowl='offeringbowl',HatMan_BowlSyrup='offeringsyrup',HatMan_Note1='acolytenote',HatMan_Note2='acolytenote',HatMan_Note3='acolytenote',HatMan_Note4='acolytenote')
COL=dict(warm=(1,.62,.30),pink=(1,.20,.42),cold=(.42,.56,.95));_cm={}
def cmat(k,ao=True):
    if k in _cm:return _cm[k]
    m=tmat(k,.62 if k!='syrup' else .12).copy();N=m.node_tree.nodes;L=m.node_tree.links;b=N['Principled BSDF'];src=b.inputs['Base Color'].links[0].from_socket;vc=N.new('ShaderNodeVertexColor');vc.layer_name='C';g=N.new('ShaderNodeMix');g.data_type='RGBA';g.blend_type='MULTIPLY';g.inputs[0].default_value=1;L.new(src,g.inputs[6]);L.new(vc.outputs[0],g.inputs[7]);L.new(g.outputs[2],b.inputs['Base Color'])
    if k in('syrup','wax','syrupbottle'):b.inputs['Emission Color'].default_value=(.42,.035,.12,1) if k!='wax' else (.3,.18,.07,1);b.inputs['Emission Strength'].default_value=.35 if k!='syrupbottle' else .08
    _cm[k]=m;return m
def world(rooms):
    _cm.clear()
    for r in D['rooms']:
        if r['name'] not in rooms:continue
        nd,ky,sh=load(M+'dispensary_%s.nif'%r['name'])
        for s,(m,_) in zip(sorted(sh,key=lambda s:int(s['name'].split(':')[1])),r['mesh'].items()):
            o=addmesh('r',s['V'][:,:3],s['F'],cmat(m),s['V'][:,6:8],s['V'][:,3:6]);a=np.clip(.30+.78*r['ao'][m]**.6,0,1);o.data.color_attributes.new('C','FLOAT_COLOR','POINT').data.foreach_set('color',np.stack([a,a,a,a*0+1],1).astype(np.float32).ravel())
    ys=[min(v[0][:,1].min() for v in r['mesh'].values()) for r in D['rooms'] if r['name'] in rooms];ye=[max(v[0][:,1].max() for v in r['mesh'].values()) for r in D['rooms'] if r['name'] in rooms];lo,hi=min(ys)-5,max(ye)+5
    fl=emat((1,.55,.2),14)
    for q in D['refs']:
        x,y,z=q['p']
        if not lo<=y<=hi:continue
        if q['base']=='HatMan_Flame':P,N,F=sphere((0,0,0),.8);o=addmesh('f',P*[.7,.7,1.7]+[x,y,z+.6],F,fl);o.visible_shadow=False
        elif q['base']=='HatMan_Watching':put('hatman_watch',(y*.37)%7,(x,y,z),-q['rot'],1.0,smoke=False,eye=14) if q['scale']==1.12 else host(q)
        elif q['base'] in MODEL and not q.get('disabled'):
            nd,ky,sh=load(M+MODEL[q['base']]+'.nif')
            for s in sh:
                if 'Spill' in s['name']:continue
                k=os.path.basename(s['tex'].replace('\\','/'))[3:-4];mt=emat((1,.12,.34),5) if k=='white' else tmat(k,.5);X=np.eye(4);X[:3,:3]=R('z',-q['rot'])*q['scale'];X[:3,3]=(x,y,z);addmesh('p',s['V'][:,:3],s['F'],mt,s['V'][:,6:8],s['V'][:,3:6],X)
    for l in D['lights']:
        if lo<=l['p'][1]<=hi:light('POINT',l['p'],(0,0,0),l['radius']**2*(.55 if l['kind']!='cold' else .5),7,COL[l['kind']])
def host(q):
    n0=set(bpy.data.objects);put('hatman_watch',10,(0,0,0),0,1.0,smoke=False,eye=14)
    for o in set(bpy.data.objects)-n0:o.scale=(q['scale'],)*3;o.rotation_euler=(0,0,-q['rot']);o.location=q['p']
VW={'one':(('one','hall1'),(150,30,112),(-40,440,60),20),'two':(('two','hall2','hall1'),(-60,812,35),(40,1250,-20),20),'three':(('three','hall2','hall3'),(230,1730,-70),(-90,2150,-60),19),'four':(('four','hall4'),(-30,2650,-190),(10,3300,-150),20),'five':(('five',),(0,3800,-190),(0,4400,-60),20)}
if __name__=="__main__":
    w,h,sm=[int(x) for x in sys.argv[2:5]] if len(sys.argv)>4 else (640,360,24)
    for k in(sys.argv[1].split(',') if sys.argv[1]!='all' else VW):
        rs,c,t,ln=VW[k];start(w,h,sm,(.012,.010,.013),exp=.6);world(rs);cam(c,t,ln);shoot(f'd_{k}.png')
