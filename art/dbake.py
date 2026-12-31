import os,sys;HM=os.environ.get("HATMAN_ROOT") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import bpy,numpy as np,pickle
D=pickle.load(open(HM+'/build/dungeon.pkl','rb'));bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=40;sc.world=bpy.data.worlds.new('w');sc.world.light_settings.distance=70
M=bpy.data.materials.new('m');M.use_nodes=True;obs=[]
for i,r in enumerate(D['rooms']):
    for m,(P,N,U,F) in r['mesh'].items():
        me=bpy.data.meshes.new(m);me.from_pydata(P.tolist(),[],F.tolist());me.materials.append(M);me.shade_smooth();me.normals_split_custom_set_from_vertices(N.tolist());me.color_attributes.new('C','FLOAT_COLOR','POINT');o=bpy.data.objects.new(m,me);bpy.context.collection.objects.link(o);obs.append((i,m,o))
sc.render.bake.target='VERTEX_COLORS'
for i,m,o in obs:
    bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;o.data.color_attributes.active_color_index=0;bpy.ops.object.bake(type='AO');a=np.empty(len(o.data.vertices)*4,np.float32);o.data.color_attributes['C'].data.foreach_get('color',a);v=a.reshape(-1,4)[:,0];D['rooms'][i].setdefault('ao',{})[m]=v;print(i,m,len(v),v.mean().round(2),flush=True)
pickle.dump(D,open(HM+'/build/dungeon_ao.pkl','wb'))
