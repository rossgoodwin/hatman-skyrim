#!/usr/bin/env python3
"""Builds the mod page (gh-pages) into build/site. The diagrams come from the same data the game files do."""
import os,sys,re,pickle,shutil;HM=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path[:0]=[HM+'/art',HM+'/tools']
import numpy as np
from parts import B
from content import NOTES
OUT=HM+'/build/site';os.makedirs(OUT+'/img',exist_ok=True)
t=open(HM+'/art/svg/02_turnaround.svg').read();g=re.findall(r'<g transform="translate\(0,0\)">.*?</g>',t,re.S)[0];bottle=re.search(r'<path d="([^"]+)" fill="#7d2b45"',t)[1]
FIG=g.replace('<g transform="translate(0,0)">','<g>')
def rig():
    s='';
    for n,(p,q) in B.items():
        if p is None or n=='HM Pelvis':continue
        a=B[p][1];k='sk' if 'Skirt' in n or 'Cape' in n else 'bn';s+=f'<line class="{k}" x1="{a[0]:.1f}" y1="{-a[2]:.1f}" x2="{q[0]:.1f}" y2="{-q[2]:.1f}"/>'
    for n,(p,q) in B.items():
        if n!='HM Root':s+=f'<circle class="jt" cx="{q[0]:.1f}" cy="{-q[2]:.1f}" r="{.55 if "Finger" in n else .95}"/>'
    return s
D=pickle.load(open(HM+'/build/dungeon.pkl','rb'))
RM=[(-190,190,0,440),(-56,56,440,792),(-270,270,792,1296),(110,210,1296,1708),(-300,300,1708,2212),(-226,-134,2212,2624),(-330,330,2624,3400),(-40,40,3400,3752),(-440,440,3752,4632)]
def plan():
    r=lambda c,x0,x1,y0,y1:f'<rect class="{c}" x="{y0}" y="{x0}" width="{y1-y0}" height="{x1-x0}"/>';s=''.join(r('wall',a-14,b+14,c-14,d+14) for a,b,c,d in RM)+''.join(r('floor',a,b,c-1,d+1) for a,b,c,d in RM)
    s+=r('syr',-13,13,832,1226)
    for k in(-1,1):a,b=sorted((k*150,k*262));s+=r('syr',a,b,2734,3340);a,b=sorted((k*290,k*420));s+=r('syr',a,b,3812,4572)
    for hw,hy in((230,200),(196,166),(162,132)):s+=r('dais',-hw,hw,4342-hy,4342+hy)
    s+='<circle class="syr" cx="4382" cy="0" r="92"/>'
    for i in range(4):
        for k in(-1,1):s+=f'<circle class="wall" cx="{2774+i*150}" cy="{k*118}" r="20"/>'
    hat=lambda y,x,z:f'<g class="hm" transform="translate({y},{x}) scale({z})"><circle r="25"/><circle class="cr" r="11"/></g>'
    for q in D['refs']:
        x,y,_=q['p'];b=q['base']
        if b=='HatMan_SacredSyrup':s+=f'<circle class="btl" cx="{y:.0f}" cy="{x:.0f}" r="9"/>'
        elif b=='HatMan_Watching':s+=hat(round(y),round(x),1.5 if q['name']=='Host' else 1)
        elif b.startswith('HatMan_Note'):s+=f'<rect class="nt" x="{y-11:.0f}" y="{x-14:.0f}" width="22" height="28"/>'
        elif b=='HatMan_Bowl':s+=f'<circle class="bowl" cx="{y:.0f}" cy="{x:.0f}" r="19"/>'
    for i,(a,b,c,d) in enumerate(RM[::2]):s+=f'<text x="{(c+d)/2:.0f}" y="530">{i+1}</text>'
    return s
V=dict(FIG=FIG,RIG=rig(),PLAN=plan(),BOTTLE=bottle,VERSION=open(HM+'/VERSION').read().strip())
h=open(HM+'/site/index.html').read()
for k,v in V.items():h=h.replace('{{'+k+'}}',v)
assert '{{' not in h;open(OUT+'/index.html','w').write(h);open(OUT+'/.nojekyll','w').close();os.makedirs(OUT+'/img',exist_ok=True);open(OUT+'/img/warning.svg','w').write(open(HM+'/docs/img/warning.svg').read());open(OUT+'/img/curse.svg','w').write(open(HM+'/docs/img/curse.svg').read())
from PIL import Image
S=HM+'/art/render/'
for n,(f,w) in dict(bedside=('hero_bed.png',1600),reach=('hero_loom.png',1200),potion=('potion.png',1200),sheet=('sheet.png',1600),one=('d_one.png',1600),two=('d_two.png',1600),three=('d_three.png',1600),four=('d_four.png',1600),five=('d_five.png',1600),handbill=('handbill.png',700)).items():
    if os.path.exists(S+f):im=Image.open(S+f).convert('RGB');im.thumbnail((w,w));im.save(f'{OUT}/img/{n}.jpg',quality=84,optimize=True,progressive=True)
    else:print('missing',f)
os.makedirs(HM+'/docs/img',exist_ok=True)
for f in os.listdir(OUT+'/img'):shutil.copy(f'{OUT}/img/{f}',HM+'/docs/img/')
shutil.copytree(HM+'/site/fonts',OUT+'/fonts',dirs_exist_ok=True)
for f in('hatman-player.js','hatman-cometh.m4a'):shutil.copy(f'{HM}/site/{f}',OUT)
print('site ok',len(h)//1024,'KB')
