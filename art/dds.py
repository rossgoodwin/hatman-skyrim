import os,sys;HM=os.environ.get("HATMAN_ROOT") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import etcpak,struct,numpy as np,sys
from PIL import Image,ImageDraw,ImageFont
T=HM+'/art/tex/';O=HM+'/mod/textures/hatman/'
def dds(im,out,normal=False,alphatest=False):
    im=im.convert('RGBA');w,h=im.size;m=[];cur=np.asarray(im).astype(np.float32)/255
    ref=(cur[...,3]>.43).mean() if alphatest else None
    while True:
        a=cur.copy()
        if ref is not None and ref<.999:   # keep the ragged hem's coverage constant down the mip chain
            lo,hi=.2,4
            for _ in range(14):
                s=(lo+hi)/2
                if (a[...,3]*s>.43).mean()<ref: lo=s
                else: hi=s
            a[...,3]=np.clip(a[...,3]*s,0,1)
        H,W=a.shape[:2];b=(np.clip(a,0,1)*255+.5).astype(np.uint8);ph,pw=max(4,-(-H//4)*4),max(4,-(-W//4)*4)
        if (ph,pw)!=(H,W): b=np.pad(b,((0,ph-H),(0,pw-W),(0,0)),'edge')
        m.append(bytes(etcpak.compress_bc7(b.tobytes(),pw,ph)))
        if W==1 and H==1:break
        nh,nw=max(1,H//2),max(1,W//2);cur=cur[:nh*2 if H>1 else 1,:nw*2 if W>1 else 1].reshape(nh,-1,nw,2 if W>1 else 1,4).mean((1,3))
        if normal: v=cur[...,:3]*2-1;v/=np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-5);cur[...,:3]=v*.5+.5
    hd=struct.pack('<4sIIIIIII44x',b'DDS ',124,0x1|0x2|0x4|0x1000|0x20000|0x80000,h,w,len(m[0]),1,len(m))+struct.pack('<II4sIIIII',32,4,b'DX10',0,0,0,0,0)+struct.pack('<IIIII',0x1000|0x8|0x400000,0,0,0,0)+struct.pack('<IIIII',98,3,0,1,0)
    assert len(hd)==148; open(O+out,'wb').write(hd+b''.join(m)); print(out,w,h,'mips',len(m))
def fillbg(im,c):
    a=np.asarray(im.convert('RGBA')).copy();k=a[...,:3].sum(-1)<12 if c[2]>200 else (a[...,:3].sum(-1)==0);a[k,:3]=c;return Image.fromarray(a)
def handbill():
    W,H=768,1024;r=np.random.default_rng(5);im=Image.new('RGB',(W,H),(205,186,146));d=ImageDraw.Draw(im);F=lambda s,b='-Bold':ImageFont.truetype(f'/usr/share/fonts/truetype/dejavu/DejaVuSerif{b}.ttf',s);ink=(38,25,18);cx=W/2
    d.rectangle([34,34,W-34,H-34],outline=ink,width=5);d.rectangle([46,46,W-46,H-46],outline=ink,width=2)
    d.text((cx,120),'COMMON DISEASE?',font=F(58),fill=ink,anchor='mm');d.text((cx,196),'Cured, by the crate.',font=F(36,''),fill=ink,anchor='mm')
    s=120;hy=470;d.ellipse([cx-2.3*s,hy-.18*s,cx+2.3*s,hy+.42*s],fill=ink);d.polygon([(cx-1.12*s,hy),(cx-.92*s,hy-1.35*s),(cx-.4*s,hy-1.5*s),(cx,hy-1.3*s),(cx+.4*s,hy-1.5*s),(cx+.92*s,hy-1.35*s),(cx+1.12*s,hy)],fill=ink)
    for x in(-.42,.42): d.ellipse([cx+x*s-9,hy+88-9,cx+x*s+9,hy+88+9],fill=(120,16,26))
    d.text((cx,690),'One dose cures.',font=F(44),fill=ink,anchor='mm');d.text((cx,752),'Two doses cure nothing further.',font=F(32,''),fill=ink,anchor='mm');d.text((cx,850),'We do not discuss five.',font=F(44),fill=(120,16,26),anchor='mm')
    a=np.asarray(im).astype(float);from tex import vn;m=vn(H,W,7,6,6,3);f=vn(H,W,200,160,3,9);a*=(.62+.62*m+.1*f)[...,None];y,x=np.mgrid[0:H,0:W];e=np.minimum.reduce([y,x,H-1-y,W-1-x]);a*=(.6+.4*np.clip(e/60,0,1))[...,None]
    for q in(H//2,): a[q-2:q+2]*=.8
    Image.fromarray(np.clip(a,0,255).astype('u1')).resize((512,512)).save(T+'handbill_d.png');from tex import nrm,G;n=nrm(m*8+f*2);Image.fromarray((np.dstack([n,np.full((H,W),.05)])*255).astype('u1')).resize((512,512)).save(T+'handbill_n.png')
    Image.fromarray(np.clip(a,0,255).astype('u1')).save(HM+'/art/render/handbill.png')
if __name__=="__main__":
    sys.path.insert(0,HM+'/art');handbill();I=lambda f:Image.open(T+f)
    dds(fillbg(I('skin_d.png'),(16,15,15)),'hm_skin.dds');dds(fillbg(I('skin_n.png'),(128,128,255)),'hm_skin_n.dds',True)
    dds(I('cloth_d.png'),'hm_cloth.dds',alphatest=True);dds(I('cloth_n.png'),'hm_cloth_n.dds',True);dds(I('hat_d.png'),'hm_hat.dds');dds(I('hat_n.png'),'hm_hat_n.dds',True)
    dds(I('smoke.png'),'hm_smoke.dds');dds(I('glow.png'),'hm_glow.dds');dds(I('potion_d.png'),'hm_potion.dds');dds(I('potion_n.png'),'hm_potion_n.dds',True);dds(I('handbill_d.png'),'hm_handbill.dds');dds(I('handbill_n.png'),'hm_handbill_n.dds',True)
    for f in('hm_cloth','hm_skin'):   # decode with an unrelated reader as a check
        a=np.asarray(Image.open(O+f+'.dds').convert('RGBA')).astype(int);b=np.asarray(I({'hm_cloth':'cloth_d.png','hm_skin':'skin_d.png'}[f]).convert('RGBA')).astype(int);k=b[...,:3].sum(-1)>0;print(f,'decoded',a.shape,'mean abs err',np.abs(a-b)[k].mean().round(2))
