import os,sys;HM=os.environ.get("HATMAN_ROOT") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# Draws the design curves. 1 SVG unit = 1 Skyrim unit; z-up is drawn as -y.
import math,random,cairosvg
def cr(pts,close=False):
    s=f"M{pts[0][0]:.2f},{pts[0][1]:.2f}"; n=len(pts)
    for i in range(n-1):
        p0=pts[max(i-1,0)];p1=pts[i];p2=pts[i+1];p3=pts[min(i+2,n-1)]
        c1=(p1[0]+(p2[0]-p0[0])/6,p1[1]+(p2[1]-p0[1])/6);c2=(p2[0]-(p3[0]-p1[0])/6,p2[1]-(p3[1]-p1[1])/6)
        s+=f" C{c1[0]:.2f},{c1[1]:.2f} {c2[0]:.2f},{c2[1]:.2f} {p2[0]:.2f},{p2[1]:.2f}"
    return s+("Z" if close else "")
f=lambda L:[(x,-z) for x,z in L]
# half-width (front view) and half-depth (side view) of the coat against height
coat_front=[(24.5,4),(23.2,18),(21.2,34),(19.2,52),(17.6,70),(16.9,84),(18.0,96),(20.2,108),(22.2,117),(21.8,122),(16.5,127.5),(9.5,131)]
coat_side =[(21,4),(19,18),(16.8,34),(14.6,52),(13,70),(12,84),(12.2,96),(12.8,108),(12.2,117),(10.8,122),(8.9,127.5),(7.8,131)]
# hat lathe profile: radius against height above the brim plane, under-brim -> edge -> crown top
hat=[(8.6,-0.7),(13,-1.5),(18,-1.7),(23,-0.9),(25.2,0.4),(25.4,1.0),(24.9,1.35),(20,0.5),(15,0.1),(11.6,0.5),(10.6,1.6),(10.4,3.5),(10.1,7),(9.7,11),(9.3,14.2),(8.3,16.4),(6,17.3),(3,16.9),(0.01,16.4)]
bottle=[(0.01,0),(3.0,0),(3.7,.25),(4.0,1.0),(4.05,3),(4.05,8.2),(3.8,9.6),(2.9,10.6),(1.75,11.3),(1.35,12.0),(1.3,13.8),(1.75,14.0),(1.8,14.6),(1.35,14.8)]
P={"coat_front":coat_front,"coat_side":coat_side,"hat_profile":hat,"bottle_profile":bottle}
if __name__=="__main__":
    body="".join(f'<path id="{k}" d="{cr(f(v))}" fill="none" stroke="#111" stroke-width=".3"/>' for k,v in P.items())
    open(HM+"/art/svg/01_profiles.svg","w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-5 -180 60 190">{body}</svg>')
    random.seed(4)
    def coat(L,seed):
        random.seed(seed); R=f(L)
        l=[(-x,y) for x,y in reversed(R)]
        hem=[]; n=22; w=L[0][0]
        for i in range(1,n): hem.append((w-2*w*i/n,-L[0][1]+(random.uniform(1,5) if i%2 else random.uniform(-7,-1))))
        return cr(l[:])+" L"+" L".join(f"{-x:.2f},{y:.2f}" for x,y in hem)+" L"+cr(R)[1:]+"Z"
    def hatp(z0,tilt=0):
        o=[(r,-(z0+h)) for r,h in hat]
        return cr(o)+" L"+cr([(-x,y) for x,y in reversed(o)])[1:]+"Z"
    def folds(L,seed,n):
        random.seed(seed);s=""
        for i in range(n):
            u=-.86+1.72*i/(n-1); s+=f'<path d="{cr([(u*w*.96+math.sin(z/19+i)*.7,-z) for w,z in L[1:7]])}" class="f"/>'
        return s
    HZ=146
    def fig(L,side,x):
        g=f'<g transform="translate({x},0)">'
        if not side:
            for s in(-1,1):
                g+=f'<path d="{cr([(s*19,-120),(s*24,-104),(s*25.5,-86),(s*25.5,-66)])}" class="arm"/>'
                for k in range(5): g+=f'<path d="{cr([(s*(23.4+k*1.1),-66),(s*(22.5+k*1.6),-56),(s*(22.8+k*1.5),-(47-(-1)**k*2)),(s*(21.7+k*1.4),-(38-3*math.sin(k*.8)))])}" class="fin"/>'
        g+=f'<path d="{coat(L,3 if side else 7)}" class="c"/>'+folds(L,2,9 if not side else 7)
        if side: g+=f'<path d="{cr([(-1,-119),(-2,-104),(1,-86),(6,-66)])}" class="arm"/>'+"".join(f'<path d="{cr([(5+k*.9,-66),(6+k*1.1,-56),(8+k,-46),(8+k*.7,-37)])}" class="fin"/>' for k in range(4))
        # collar, head, eyes
        if side: g+='<path d="M-9,-126 C-10,-137 -8,-143 -5,-146 L8,-139 L9,-127Z" class="c2"/><path d="M-6,-150 C-7,-140 -3,-132 5,-129 C9,-131 9.6,-136 9,-140 L10.2,-143 L9,-148Z" class="h"/><circle cx="7.6" cy="-144" r=".7" class="e"/>'
        else: g+='<path d="M-14,-125 C-15,-136 -13,-142 -10,-145 L-3,-128 L0,-122 L3,-128 L10,-145 C13,-142 15,-136 14,-125Z" class="c2"/><path d="M-7,-150 C-8,-140 -6,-133 0,-128 C6,-133 8,-140 7,-150Z" class="h"/><circle cx="-2.9" cy="-144" r=".75" class="e"/><circle cx="2.9" cy="-144" r=".75" class="e"/><path d="M-4.9,-135.7 C-2,-135 2,-135 4.9,-135.7" class="m"/><path d="M0,-122 C-1,-90 1,-50 -2,-8" class="slit"/>'
        g+=f'<path d="{hatp(HZ)}" class="hat"/><path d="M-10.6,-{HZ+1.8} L10.6,-{HZ+1.8} L10.3,-{HZ+5.6} L-10.3,-{HZ+5.6}Z" class="band"/></g>'
        return g
    grid="".join(f'<line x1="-60" x2="230" y1="{-z}" y2="{-z}" class="g"/><text x="-59" y="{-z-1}" class="t">{z}</text>' for z in range(0,181,20))
    human='<g transform="translate(178,0)" class="hu"><circle cx="0" cy="-120" r="8"/><path d="M-14,-108 L14,-108 L17,-62 L12,-62 L10,-92 L10,0 L2,0 L0,-55 L-2,0 L-10,0 L-10,-92 L-12,-62 L-17,-62Z"/></g><text x="178" y="8" class="l">Dragonborn</text>'
    b=cr(f(bottle))+" L"+cr([(-x,y) for x,y in reversed(f(bottle))])[1:]+"Z"
    open(HM+"/art/svg/02_turnaround.svg","w").write(f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="-62 -190 320 210" width="1600" height="1050"><style>
.g{{stroke:#2c3034;stroke-width:.25}}.t{{fill:#555b61;font:3.4px monospace}}.l{{fill:#a9a498;font:5px serif;text-anchor:middle}}.c{{fill:#0b0c0e;stroke:#6a6f74;stroke-width:.35}}.c2{{fill:#101215;stroke:#7a7f84;stroke-width:.35}}.hat,.band{{fill:#08090a;stroke:#7a7f84;stroke-width:.35}}.band{{fill:#17191c}}.h{{fill:#1a1b1d;stroke:#55595d;stroke-width:.3}}.e{{fill:#fff}}.m{{stroke:#777;stroke-width:.35;fill:none}}.f{{stroke:#24272b;stroke-width:.5;fill:none}}.slit{{stroke:#3a3e43;stroke-width:.5;fill:none}}.arm{{stroke:#101215;stroke-width:9;fill:none;stroke-linecap:round}}.fin{{stroke:#45484c;stroke-width:.95;fill:none;stroke-linecap:round}}.hu{{fill:#3b4046}}</style>
<rect x="-62" y="-190" width="320" height="210" fill="#16181b"/>{grid}{fig(coat_front,False,0)}{fig(coat_side,True,85)}{human}
<g transform="translate(228,-60) scale(2.6)"><path d="{b}" fill="#7d2b45" stroke="#d9a3b4" stroke-width=".15"/><rect x="-4" y="-7.6" width="8" height="4.6" fill="#cbb98f"/><path d="M-1.2,-5 h2.4 M-2.1,-5 h4.2 M-1.2,-5.1 L-.9,-6.6 L.9,-6.6 L1.2,-5.1Z" stroke="#1a1410" stroke-width=".35" fill="#1a1410"/></g>
<text x="0" y="8" class="l">front</text><text x="85" y="8" class="l">side</text><text x="228" y="-50" class="l">Cure Common Disease</text></svg>''')
    cairosvg.svg2png(url=HM+"/art/svg/02_turnaround.svg",write_to=HM+"/art/render/turnaround.png")
