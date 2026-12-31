"""Folds the baked occlusion into the skin colour, and a gloss mask into the normal map's alpha."""
import os;HM=os.environ.get("HATMAN_ROOT") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
from PIL import Image;import numpy as np;T=HM+'/art/tex/'
c=np.asarray(Image.open(T+'skin_col.png').convert('RGB')).astype(float)/255;a=np.asarray(Image.open(T+'skin_ao.png').convert('L')).astype(float)/255;n=np.asarray(Image.open(T+'skin_nrm.png').convert('RGB'))
c=c*(.35+.65*a[...,None]);Image.fromarray((np.dstack([c,np.ones(a.shape)])*255).astype('u1')).save(T+'skin_d.png');Image.fromarray(np.dstack([n,(40+90*a).astype('u1')])).save(T+'skin_n.png')
