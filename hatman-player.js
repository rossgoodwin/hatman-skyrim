/* The Hatman Cometh: a player for one song. The hat is the playhead. No dependencies.
   Usage: <div class="hatplayer" data-length="227.3"><h2>Title</h2><audio controls src="song.m4a"></audio></div>
   Colors come from the page's own variables; --face sets the lyric font. The tall shadow is cloned from the page's #guest drawing. */
(()=>{'use strict';
const WAVE='ILKOHOOJJJKLJIFJKEULJQRVMLRMQOLJGIJIJEGLDMHHKEGJHRHMORNNJJDJHGGBFCCDOSPJSOTQOKMRIPMHLHMLHNJOGELJQMJMFKJHLFIGFKGNNIQOQONMJLFKLLGEGFOVSMVPXTMTLVRLWNNLIKLLMMUMCKJSIGEGPPLMGFKLGGCBEHAJEFJIFAAJFEHACABFTZQOWQYSOVMULIJFBFJFCBGNVYQUUZYSGXQPLKLGHICA',ENV='HLIIHGKQGEDFJQKKOIPKIHGNOHINNQLMKKLIIIJILIJKJILJLLIKKKMJKKJLIIKJIIIHGGFGHLKLLLKHFGIEEDOLUTMKKJPLGFIGVNKHJKSPPOONWOLLLLQKIHIJVNKLJJQKGGJHWOOOJGLFNLJEPJFJJFIFEEEEQOJHGEKKIFMKKIHFEEJGFEKHOJKLJGHFEEJDNOLILIGEFJJIOMGGFFJGFEGEJJHFIKLMIFGJPQPJIFMIDCCLOOPILMPNPOLQRIHGJNOKJGLILGJJLJJGFEDFMLIEGKHHGGEEJLJHGFDDCCHDHJFCECEHEDBFEHCCEHJOMMMMNVLMMLNOLGGGSPMNMIMINOPHUQMNPIPNHKKRNKKKINIIJNKTOLJIGMHGLLQQMKKKLHIJIDQJJGEDKIIHGHSKIJNINHIFJFRIKKJJLHGILOQIKFGHMEDDGHPKGJFIKJOMLPPKLKKOIKKGJPKKIHFJFFDDFPMJKIIMKHFEGPKJIHFHEIGJGNHGGIJIEHEHDNKKHHJIHHIJPNNLKIPJHHHLQQMKNMOKJJOMQQOOMJNMLHMKOJKLKKLGFFKJQKFHGHSEBDIJQJHIIMPDBGFKIGHGELHFEGGKGEFIKQMMOOOVQQPNMQOJGJKVQNOMOJMRSKTUQORMPPJGNIVQMMMKOIIKOMVSQPNLNHFMNRUOPONNKKLKGOOMKJJMKKJJINMIHGJGPIJHMIOJNIOIOHMHMJZNKMNLLJFFEEEDEMNKILKHKHLXLIGGJLJHGHFGFGGGGIIHFEEPVMLNOMHOMJENJOLIGGHJIHIFJNJIHHKOMHGIFJIIHIHGGEEEEEEDDFFJGCJKIFEDDDCIJKJKKGCCBBDCLIDMMHELJHHICIGDCBBBAABAAKMLEIJGEDCCFJHCKJIFCCDCBBBGHEBBBDGCBDEEHIIKIPOSSSOQXPPOKOPMGLISVPOOLPHQRPIYSOOOLQMMNLURNMOLPJHKOKUPLMLKKJIHHLIMHJIGIGGFFEDEEDGIKKGLIGFDGJHFEEDEECBGFEEMJNLMLOOSMTZOPOPQRJKIKJXQPQPPRTRSSTSXPNNOOSLHKGFGXSPNNORPGHIMIUKKLLLOJIGGGFSHGHIHHIJIHGOGGGFFFGDCCBBB',LYRICS=[[27.0,"He came in late by the cellar stair,"],[31.7,"The stair was painted gold."],[36.5,"His hat was wide, his tie was long,"],[40.9,"And the room went dark and cold."],[46.3,"He took no drink, he took no chair,"],[50.8,"He blocked the only door."],[55.9,"He counted thirty in the room"],[60.4,"And swore to thirty score."],[64.3,"Oh, the Hatman cometh, cometh he,"],[69.6,"So cork the syrup tight."],[74.6,"There’s never been a hat so big,"],[78.9,"He’ll tell you so all night."],[86.4,"“I know the dark,” the Hatman said,"],[90.8,"“Better than the dark knows me."],[96.1,"The finest doctors came to ask"],[100.2,"How dark the dark could be.”"],[105.5,"A sick man coughed beside the fire."],[110.2,"The Hatman shook his head."],[114.9,"“There is no cough. There was no cough."],[119.6,"I cured it all,” he said."],[123.1,"Oh, the Hatman cometh, cometh he,"],[128.5,"So cork the syrup tight."],[133.6,"There’s never been a hat so big,"],[138.0,"He’ll tell you so all night."],[146.7,"We held a vote to send him home,"],[150.6,"We counted, fair and slow."],[156.6,"He turned the tally upside down"],[159.9,"And would not, would not go."],[166.7,"Now here’s a thing my mother knew,"],[172.0,"Who’d seen him come before:"],[177.0,"He’s only tall while someone looks."],[182.2,"So don’t look at the door."],[186.0,"Oh, the Hatman cometh, cometh he,"],[191.0,"So turn your chair around."],[196.1,"There’s never been a hat so big"],[202.2,"That made so small a sound."],[206.0,""]];
const HAT='M8.6,-145.3 C9.3,-145.2 11.4,-144.7 13,-144.5 C14.6,-144.3 16.3,-144.2 18,-144.3 C19.7,-144.4 21.8,-144.8 23,-145.1 C24.2,-145.4 24.8,-146.1 25.2,-146.4 C25.6,-146.7 25.4,-146.8 25.4,-147 C25.4,-147.2 25.8,-147.4 24.9,-147.3 C24,-147.3 21.6,-146.7 20,-146.5 C18.4,-146.3 16.4,-146.1 15,-146.1 C13.6,-146.1 12.3,-146.2 11.6,-146.5 C10.9,-146.8 10.8,-147.1 10.6,-147.6 C10.4,-148.1 10.5,-148.6 10.4,-149.5 C10.3,-150.4 10.2,-151.8 10.1,-153 C10,-154.2 9.8,-155.8 9.7,-157 C9.6,-158.2 9.5,-159.3 9.3,-160.2 C9.1,-161.1 8.8,-161.9 8.3,-162.4 C7.8,-162.9 6.9,-163.2 6,-163.3 C5.1,-163.4 4,-163.1 3,-162.9 C2,-162.8 0.5,-162.5 0,-162.4 L-0,-162.4 C-0.5,-162.5 -2,-162.8 -3,-162.9 C-4,-163.1 -5.1,-163.4 -6,-163.3 C-6.9,-163.2 -7.8,-162.9 -8.3,-162.4 C-8.8,-161.9 -9.1,-161.1 -9.3,-160.2 C-9.5,-159.3 -9.6,-158.2 -9.7,-157 C-9.8,-155.8 -10,-154.2 -10.1,-153 C-10.2,-151.8 -10.3,-150.4 -10.4,-149.5 C-10.5,-148.6 -10.4,-148.1 -10.6,-147.6 C-10.8,-147.1 -10.9,-146.8 -11.6,-146.5 C-12.3,-146.2 -13.6,-146.1 -15,-146.1 C-16.4,-146.1 -18.4,-146.3 -20,-146.5 C-21.6,-146.7 -24,-147.3 -24.9,-147.3 C-25.8,-147.4 -25.4,-147.2 -25.4,-147 C-25.4,-146.8 -25.6,-146.7 -25.2,-146.4 C-24.8,-146.1 -24.2,-145.4 -23,-145.1 C-21.8,-144.8 -19.7,-144.4 -18,-144.3 C-16.3,-144.2 -14.6,-144.3 -13,-144.5 C-11.4,-144.7 -9.3,-145.2 -8.6,-145.3Z',BAND='M-10.6,-147.8 L10.6,-147.8 L10.3,-151.6 L-10.3,-151.6Z';
const BOTTLE='M0,0 C0.5,0 2.4,0 3,0 C3.6,-0 3.5,-0.1 3.7,-0.2 C3.9,-0.4 3.9,-0.5 4,-1 C4.1,-1.5 4,-1.8 4,-3 C4.1,-4.2 4.1,-7.1 4,-8.2 C4,-9.3 4,-9.2 3.8,-9.6 C3.6,-10 3.2,-10.3 2.9,-10.6 C2.6,-10.9 2,-11.1 1.8,-11.3 C1.5,-11.5 1.4,-11.6 1.4,-12 C1.3,-12.4 1.2,-13.5 1.3,-13.8 C1.4,-14.1 1.7,-13.9 1.8,-14 C1.8,-14.1 1.9,-14.5 1.8,-14.6 C1.7,-14.7 1.4,-14.8 1.4,-14.8 L-1.4,-14.8 C-1.4,-14.8 -1.7,-14.7 -1.8,-14.6 C-1.9,-14.5 -1.8,-14.1 -1.8,-14 C-1.7,-13.9 -1.4,-14.1 -1.3,-13.8 C-1.2,-13.5 -1.3,-12.4 -1.4,-12 C-1.4,-11.6 -1.5,-11.5 -1.8,-11.3 C-2,-11.1 -2.6,-10.9 -2.9,-10.6 C-3.2,-10.3 -3.6,-10 -3.8,-9.6 C-4,-9.2 -4,-9.3 -4,-8.2 C-4.1,-7.1 -4.1,-4.2 -4,-3 C-4,-1.8 -4.1,-1.5 -4,-1 C-3.9,-0.5 -3.9,-0.4 -3.7,-0.2 C-3.5,-0.1 -3.6,-0 -3,0 C-2.4,0 -0.5,0 -0,0Z';
const TALLEST=177,GONE=207;   // "He's only tall while someone looks" / the last word sung
const val=c=>(c.charCodeAt(0)-65)/25,clamp=(v,a,b)=>Math.min(b,Math.max(a,v)),clock=s=>Math.floor(s/60)+':'+String(Math.floor(s%60)).padStart(2,'0');
const NS='http://www.w3.org/2000/svg',el=(n,a,p)=>{const e=document.createElementNS(NS,n);for(const k in a)e.setAttribute(k,a[k]);if(p)p.append(e);return e};
const noise=i=>{const x=Math.sin(i*127.1+11.7)*43758.5453;return x-Math.floor(x)};
const css=`
.hatplayer{margin:36px 0 40px;border:1px solid var(--line);background:#050607;color:var(--vellum)}
.hp-scene{position:relative;overflow:hidden;line-height:0}.hp-scene>svg{width:100%;max-width:none}
.hp-scene:has(input:focus-visible){outline:2px solid var(--tallow);outline-offset:3px}
.hp-scene input{position:absolute;margin:0;opacity:0;cursor:pointer;-webkit-appearance:none;appearance:none;touch-action:pan-y}
.hp-scene input::-webkit-slider-runnable-track{height:100%}.hp-scene input::-webkit-slider-thumb{-webkit-appearance:none;width:44px;height:100%}.hp-scene input::-moz-range-thumb{width:44px;height:100%;border:0}
.hp-shade *{fill:#000!important;stroke:#000!important}.hp-shade .arm,.hp-shade .fin{fill:none!important}.hp-shade .e,.hp-shade .m,.hp-shade .slit,.hp-shade .f{display:none}
.hp-row{display:grid;grid-template-columns:auto minmax(0,1fr) auto;gap:4px 22px;align-items:center;padding:18px 24px 20px;border-top:1px solid var(--line)}
.hp-play{grid-row:1/3;background:none;border:0;padding:0;width:58px;height:84px}.hp-play svg{width:100%;height:100%;overflow:visible}.hp-play:hover .hp-glass{fill:#ff6b92}.hp-play .hp-cork{transition:transform .25s;transform-box:fill-box;transform-origin:50% 100%}.hp-play[aria-pressed=true] .hp-cork{transform:translate(2.4px,-.5px) rotate(38deg)}
.hatplayer h2{font-size:clamp(24px,3.2vw,34px);margin:0!important;color:var(--vellum)}
.hp-time i{font-style:normal}.hp-time{color:var(--dim);font-size:16px;font-variant-numeric:tabular-nums;white-space:nowrap}
.hatplayer .hp-line{grid-column:2/4;margin:0;max-width:none;min-height:1.4em;font:var(--face,italic 22px Georgia,serif);line-height:1.4;color:var(--tallow)}
@media(max-width:600px){.hp-row{padding:14px 16px 16px;gap:4px 14px}.hp-play{width:46px;height:70px}.hatplayer h2{font-size:21px;white-space:nowrap}.hp-time{font-size:14px}.hatplayer .hp-line{min-height:2.8em}}
@media(max-width:480px){.hp-time i{display:none}}`;
const build=root=>{
  const audio=root.querySelector('audio'),title=root.querySelector('h2'),still=matchMedia('(prefers-reduced-motion:reduce)');
  const length=()=>isFinite(audio.duration)&&audio.duration>0?audio.duration:+root.dataset.length;
  audio.controls=false;audio.hidden=true;
  const scene=document.createElement('div'),row=document.createElement('div');scene.className='hp-scene';row.className='hp-row';
  scene.innerHTML='<svg aria-hidden="true"></svg><input type="range" min="0" step="1" value="0" aria-label="Song position">';
  row.innerHTML=`<button class="hp-play" type="button" aria-pressed="false"><svg viewBox="-5.4 -16.6 10.8 17" aria-hidden="true"><path class="hp-glass" d="${BOTTLE}" fill="var(--syrup)" stroke="#ffc2d1" stroke-width=".3"/><rect x="-4.05" y="-8.1" width="8.1" height="6" fill="var(--vellum)"/><path class="hp-icon" fill="#0b0d0f"/><path class="hp-cork" d="M-1.5 -14.4 L-1.8 -16.4 L1.8 -16.4 L1.5 -14.4Z" fill="#a9835f"/></svg></button><span class="hp-time"></span><p class="hp-line"></p>`;
  root.append(scene,row);row.insertBefore(title,row.children[1]);
  const svg=scene.firstChild,range=scene.lastChild,btn=row.querySelector('.hp-play'),icon=row.querySelector('.hp-icon'),time=row.querySelector('.hp-time'),line=row.querySelector('.hp-line');
  range.max=Math.round(length());
  let W=0,H,Y,X0,X1,S,bars=[],o={},raf=0,drag=false;
  const layout=()=>{
    const w=Math.round(scene.clientWidth);if(!w||w===W)return;W=w;const small=W<600;H=small?230:300;Y=H-62;X0=small?38:56;X1=W-(small?58:92);S=small?1.12:1.5;
    svg.setAttribute('viewBox',`0 0 ${W} ${H}`);svg.setAttribute('height',H);svg.replaceChildren();
    Object.assign(range.style,{left:X0-22+'px',width:X1-X0+44+'px',top:Y-72+'px',height:H-Y+72+'px'});
    const defs=el('defs',{},svg);
    defs.innerHTML=`<radialGradient id="hp-glow"><stop stop-color="var(--tallow)" stop-opacity=".62"/><stop offset=".45" stop-color="var(--tallow)" stop-opacity=".2"/><stop offset="1" stop-color="var(--tallow)" stop-opacity="0"/></radialGradient><linearGradient id="hp-floor" x2="0" y2="1"><stop stop-color="#0d0a0b"/><stop offset="1" stop-color="#020202"/></linearGradient><linearGradient id="hp-top" x2="0" y2="1"><stop stop-color="#000" stop-opacity=".85"/><stop offset="1" stop-color="#000" stop-opacity="0"/></linearGradient><clipPath id="hp-done"><rect x="0" y="0" height="${H}" width="0"/></clipPath><clipPath id="hp-wall"><rect width="${W}" height="${Y}"/></clipPath>`;
    o.done=defs.querySelector('#hp-done rect');
    el('rect',{width:W,height:Y,fill:'var(--slate)'},svg);
    const wall=el('g',{'clip-path':'url(#hp-wall)'},svg);
    let boards='';for(let x=0,i=0;x<W;i++){x+=26+noise(i)*20;boards+=`M${x.toFixed(1)} 0V${Y}`}
    el('path',{d:boards,stroke:'#000','stroke-opacity':.5,'stroke-width':2},wall);
    o.glow=el('ellipse',{rx:small?170:270,ry:small?190:250,fill:'url(#hp-glow)'},wall);
    // the door he leaves by
    const dw=small?40:60,dh=small?104:146,dx=W-dw-(small?8:18);
    el('rect',{x:dx-5,y:Y-dh-5,width:dw+10,height:dh+5,fill:'#0a0808',stroke:'#000','stroke-width':2},wall);
    el('rect',{x:dx,y:Y-dh,width:dw,height:dh,fill:'#ffe3a6'},wall);
    o.leaf=el('path',{fill:'#17110f',stroke:'#000','stroke-width':1.5},wall);o.knob=el('circle',{r:small?2:3,fill:'var(--tallow)'},wall);o.door={dx,dw,dh};
    // his shadow
    o.shade=el('g',{class:'hp-shade',opacity:.9},wall);const him=document.querySelector('#guest>g');if(him)o.shade.append(him.cloneNode(true));
    el('rect',{width:W,height:Y*.6,fill:'url(#hp-top)'},svg);
    el('rect',{y:Y,width:W,height:H-Y,fill:'url(#hp-floor)'},svg);o.spill=el('path',{fill:'#ffe3a6','fill-opacity':.16},svg);
    // the song, scratched into the boards
    const n=Math.floor((X1-X0)/(small?5:7)),tall=small?58:84;bars=[];let d='';
    for(let i=0;i<n;i++){const a=Math.floor(i/n*WAVE.length),b=Math.max(a+1,Math.floor((i+1)/n*WAVE.length));let v=0;for(let j=a;j<b;j++)v=Math.max(v,val(WAVE[j]));
      const x=X0+(i+.5)/n*(X1-X0),h=5+Math.max(0,v-.12)*tall,lean=(noise(i+40)-.5)*4;bars.push(x);d+=`M${(x-1).toFixed(1)} ${Y-3}L${(x+lean).toFixed(1)} ${(Y-3-h).toFixed(1)}L${(x+1.2).toFixed(1)} ${Y-3}Z`}
    el('path',{d,fill:'var(--dim)','fill-opacity':.5},svg);el('path',{d,fill:'var(--syrup)','clip-path':'url(#hp-done)'},svg);
    el('path',{d:`M${X0} ${Y}H${X1}`,stroke:'var(--dim)','stroke-opacity':.5,'stroke-width':1.5},svg);
    o.run=el('path',{stroke:'var(--syrup)','stroke-width':small?4:5,'stroke-linecap':'round'},svg);o.drip=el('path',{stroke:'var(--syrup)','stroke-width':small?2.6:3.4,'stroke-linecap':'round',fill:'none'},svg);o.bead=el('path',{fill:'var(--syrup)'},svg);
    // the playhead
    o.hat=el('g',{},svg);el('ellipse',{cy:-143.5,rx:13,ry:5.5,fill:'#000'},o.hat);o.eyes=el('g',{fill:'#fff'},o.hat);el('circle',{cx:-3.4,cy:0,r:1.25},o.eyes);el('circle',{cx:3.4,cy:0,r:1.25},o.eyes);
    el('path',{d:HAT,fill:'#07090a',stroke:'var(--vellum)','stroke-width':.7},o.hat);el('path',{d:BAND,fill:'var(--syrupdeep)'},o.hat);
    draw()};
  const draw=()=>{
    if(!W)return;const D=length(),t=clamp(drag?+range.value:audio.currentTime,0,D),live=!audio.paused&&!still.matches,e=val(ENV[Math.min(ENV.length-1,Math.floor(t*5))]||'A'),x=X0+t/D*(X1-X0),now=performance.now()/1000;
    const grow=t<TALLEST?Math.pow(clamp((t-12)/(TALLEST-12),0,1),.6):clamp(1-(t-TALLEST)/(GONE-TALLEST),0,1),sc=grow*(Y-8)/166*(live?1+e*.03:1);
    o.glow.setAttribute('cx',x);o.glow.setAttribute('cy',Y-20);o.glow.setAttribute('opacity',live?(.72+e*.3+Math.sin(now*13)*.03+Math.sin(now*7.3)*.04).toFixed(3):.8);
    o.shade.setAttribute('transform',`translate(${x.toFixed(1)} ${Y+4}) scale(${Math.max(.001,sc).toFixed(4)})`);
    o.done.setAttribute('width',x);o.run.setAttribute('d',t>0?`M${X0} ${Y}H${x.toFixed(1)}`:'');
    let d='',b='';const room=H-Y-10;bars.forEach((bx,i)=>{if(noise(i+7)<.68)return;const age=t-(bx-X0)/(X1-X0)*D;if(age<=0)return;const max=room*(.25+.75*noise(i+90)),l=max*(1-Math.exp(-age/14)),r=1.6+noise(i+3)*1.4;d+=`M${bx.toFixed(1)} ${Y}v${l.toFixed(1)}`;b+=`M${(bx-r).toFixed(1)} ${(Y+l).toFixed(1)}a${r} ${r} 0 1 0 ${2*r} 0L${bx.toFixed(1)} ${(Y+l-r*2.6).toFixed(1)}Z`});
    o.drip.setAttribute('d',d);o.bead.setAttribute('d',b);
    const lift=live?e*7:0;o.hat.setAttribute('transform',`translate(${x.toFixed(1)} ${(Y-5-lift).toFixed(1)}) scale(${S}) rotate(${live?(Math.sin(now*2.1)*3*e).toFixed(2):0} 0 -140) translate(0 138)`);
    const awake=!audio.paused||drag,blink=live&&now%4.3<.13;o.eyes.setAttribute('transform',`translate(0 -141.6) scale(1 ${awake&&!blink?1:.12})`);
    const open=t<GONE?.62:.62*clamp((D-3-t)/(D-3-GONE),0,1),{dx,dw,dh}=o.door,edge=dx+dw*open,sk=dh*.07*open;
    o.leaf.setAttribute('d',`M${dx+dw} ${Y-dh}V${Y}L${edge} ${Y+sk}V${Y-dh-sk}Z`);o.knob.setAttribute('cx',edge+5);o.knob.setAttribute('cy',Y-dh*.45);
    o.spill.setAttribute('d',`M${dx} ${Y}H${edge}L${edge-dw*.9*open} ${H}H${dx-dw*2.4*open}Z`);
    let s='';for(const [at,words] of LYRICS){if(at>t)break;s=words}if(line.textContent!==s)line.textContent=s;
    const c=clock(t);if(time.dataset.t!==c+D){time.dataset.t=c+D;time.innerHTML=`${c}<i> / ${clock(D)}</i>`;range.setAttribute('aria-valuetext',clock(t)+' of '+clock(D))}
    if(!drag)range.value=t};
  const loop=()=>{draw();raf=audio.paused?0:requestAnimationFrame(loop)};
  const state=()=>{const on=!audio.paused;btn.setAttribute('aria-pressed',on);btn.setAttribute('aria-label',on?'Pause The Hatman Cometh':'Play The Hatman Cometh');icon.setAttribute('d',on?'M-1.7 -6.9h1.2v3.6h-1.2zM.5 -6.9h1.2v3.6h-1.2z':'M-1.3 -7.1L2 -5.1L-1.3 -3.1Z');cancelAnimationFrame(raf);loop()};
  btn.onclick=()=>audio.paused?audio.play().catch(()=>{line.textContent='He is not here. The song did not load.'}):audio.pause();
  range.addEventListener('input',()=>{drag=true;draw()});range.addEventListener('change',()=>{audio.currentTime=+range.value;drag=false;draw()});
  for(const n of['play','pause','ended'])audio.addEventListener(n,state);
  for(const n of['seeked','timeupdate'])audio.addEventListener(n,()=>{if(audio.paused)draw()});
  audio.addEventListener('loadedmetadata',()=>{range.max=Math.round(length());draw()});
  if('mediaSession'in navigator&&window.MediaMetadata)audio.addEventListener('play',()=>{navigator.mediaSession.metadata=new MediaMetadata({title:title.textContent,artist:'Ross Goodwin'})});
  new ResizeObserver(layout).observe(scene);layout();state()};
const style=document.createElement('style');style.textContent=css;document.head.append(style);
document.querySelectorAll('.hatplayer').forEach(build);
})();
