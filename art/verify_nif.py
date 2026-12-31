import os,sys;HM=os.environ.get("HATMAN_ROOT") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys;sys.path.insert(0,HM+'/art')
from scene import *;from readnif import *
pa=parts_all()
for k,f in(('idle','watch'),('reach','reach'),('loom','loom')):
    nd,ky,sh=load(HM+f'/mod/meshes/hatman/hatman_{f}.nif')
    for t in(0,1.37,3.9,9.5):
        t%=ANIM[k][0];o={x[0]:x for x in pose_nif(nd,ky,sh,t)};G=world(pose(t,k,ANIM[k][0]));err=[]
        for nm,ps in(('HM Flesh',('head','teeth','handR','handL','torso')),('HM Coat',list(SURF))):
            P=np.concatenate([skin(pa[n][0],*get_weights(n,pa[n][0],pa[n][3]),G) for n in ps]);err.append(np.linalg.norm(P-o[nm][1],axis=1).max())
        allp=np.concatenate([x[1] for x in o.values()]);print(f,round(t,2),'max error (units): flesh %.4f coat %.4f'%tuple(err),'bounds',allp.min(0).round(),allp.max(0).round())
