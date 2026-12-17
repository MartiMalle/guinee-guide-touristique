"""v3b: regional maps with sub-prefectures, villages and hamlets (zoom, pan, search, layers)."""
import pathlib, re

P = pathlib.Path(__file__).with_name("template.html")
t = P.read_text(encoding="utf-8")


def rep(old, new, count=1):
    global t
    n = t.count(old)
    if n != count:
        raise SystemExit(f"expected {count}x, found {n}: {old[:90]!r}")
    t = t.replace(old, new)


CSS = r"""
/* v3b : detailed regional maps */
.rmap .map-canvas{min-height:0}
.m-cv{position:absolute;left:0;top:0;pointer-events:none}
.m-sub{fill:transparent;stroke:rgba(242,236,223,.2);stroke-width:.6;stroke-dasharray:1.5 2.5;vector-effect:non-scaling-stroke;cursor:grab;transition:fill .25s}
.m-sub:hover{fill:rgba(234,211,154,.09)}
.m-subl text{font-size:9px;fill:rgba(234,211,154,.8);text-anchor:middle;letter-spacing:.05em;font-style:italic}
.m-prefl text{font-size:12.5px;letter-spacing:.32em;fill:rgba(242,236,223,.5);text-anchor:middle;font-weight:600}
.map-canvas[data-zl="0"] .m-subl{display:none}
.map-canvas[data-zl="2"] .m-prefl{opacity:.35}
.map-canvas.no-sub .m-sub{stroke:none}.map-canvas.no-sub .m-subl,.map-canvas.no-prefl .m-prefl{display:none}
.rsvg{cursor:grab}.rsvg:active{cursor:grabbing}
.map-zoom{position:absolute;right:16px;top:16px;display:flex;flex-direction:column;gap:6px;z-index:2}
.map-zoom button{width:38px;height:38px;border:1px solid var(--line);background:rgba(8,12,10,.78);color:var(--ivory);font-size:17px;line-height:1;border-radius:50%;transition:border-color .3s,background .3s}
.map-zoom button:hover{border-color:var(--gold);background:rgba(201,165,92,.15)}
.map-hint{position:absolute;left:16px;top:16px;font-size:10.5px;letter-spacing:.03em;color:rgba(242,236,223,.6);background:rgba(8,12,10,.6);padding:6px 11px;border-radius:20px;pointer-events:none;transition:color .3s,background .3s;max-width:calc(100% - 90px)}
.map-hint.on{color:var(--ink);background:var(--gold)}
@media(max-width:640px){.map-hint{display:none}}
.lg-count{display:grid;grid-template-columns:1fr 1fr;gap:1px;background:var(--line);border:1px solid var(--line);margin-bottom:20px}
.lg-count span{background:var(--ink);padding:12px 12px 10px;font-size:10.5px;letter-spacing:.12em;text-transform:uppercase;color:var(--muted)}
.lg-count b{display:block;font-size:22px;font-weight:200;letter-spacing:-.03em;color:var(--ivory);text-transform:none;margin-bottom:2px}
.lg-find{display:block;margin-bottom:6px}
.lg-find span{display:block;font-size:10.5px;letter-spacing:.24em;text-transform:uppercase;color:var(--gold);font-weight:500;margin-bottom:8px}
.lg-find input{width:100%;background:transparent;border:1px solid var(--line);border-radius:30px;padding:11px 16px;color:var(--ivory);font:inherit;font-size:13px}
.lg-find input:focus{outline:none;border-color:var(--gold)}
.lg-find small{display:block;min-height:16px;margin-top:6px;font-size:11px;color:#f1b8bf}
.lg-layers{gap:6px}.lg-layers button{padding:7px 12px;font-size:10px}
"""
rep("\n@media (prefers-reduced-motion:reduce){", CSS + "\n@media (prefers-reduced-motion:reduce){")

# markup of the regional map
rep('''<svg class="rsvg" data-r="${r.id}" viewBox="0 0 1000 755" role="img" aria-label="Carte de la région ${esc(r.name)}"></svg><div class="map-tip"></div><div class="map-scale"><i></i><span>50 km</span></div></div>''',
    '''<svg class="rsvg" data-r="${r.id}" viewBox="0 0 1000 755" role="img" aria-label="Carte détaillée de la région ${esc(r.name)} : préfectures, sous-préfectures, villages et hameaux"></svg><canvas class="m-cv" aria-hidden="true"></canvas><div class="map-zoom"><button data-z="in" aria-label="Zoomer">+</button><button data-z="out" aria-label="Dézoomer">−</button><button data-z="reset" aria-label="Revenir à la région entière">⟲</button></div><div class="map-hint">Double-clic, boutons ou Ctrl / ⌘ + molette pour zoomer · glisser pour se déplacer</div><div class="map-tip"></div><div class="map-scale"><i></i><span>50 km</span></div></div>''')

# sub-prefecture paths and labels (regional maps only)
rep('''  s+=Object.values(GEO.regions).map(r=>`<path d="${r.d}" class="m-regline"/>`).join("");''',
    '''  if(focus)s+=GEO.subs.filter(u=>u.r===focus).map(u=>`<path d="${u.d}" class="m-sub" data-s="${esc(u.n)}" data-p="${esc(u.p)}"/>`).join("");
  s+=Object.values(GEO.regions).map(r=>`<path d="${r.d}" class="m-regline"/>`).join("");''')
rep('''  s+=GEO.towns.map(t=>''',
    '''  if(focus){s+=GEO.subs.filter(u=>u.r===focus).map(u=>`<g class="z m-subl" data-x="${u.lx}" data-y="${u.ly}"><text>${u.n}</text></g>`).join("");
    s+=GEO.prefs.filter(p=>p.r===focus).map(p=>`<g class="z m-prefl" data-x="${p.lx}" data-y="${p.ly}"><text dy="-14">${p.n.toUpperCase()}</text></g>`).join("")}
  s+=GEO.towns.map(t=>''')

# adaptive scale + hooks for detailed maps
rep('''  const sc=svg.parentElement.querySelector(".map-scale");if(sc){const km=sc.dataset.km||100;sc.querySelector("i").style.width=(GEO.km100*km/100/z).toFixed(1)+"px";sc.querySelector("span").textContent=km+" km"}}''',
    '''  const can=svg.parentElement,sc=can.querySelector(".map-scale");if(sc){const pxk=GEO.km100/100/z,km=[2,5,10,20,25,50,100,200].find(k=>k*pxk>=60)||200;sc.querySelector("i").style.width=(km*pxk).toFixed(1)+"px";sc.querySelector("span").textContent=km+" km"}
  if(svg._w0){const ratio=svg._w0/v[2];can.dataset.zl=ratio>=3?2:ratio>=1.6?1:0;svg.style.touchAction=ratio>1.02?"none":"pan-y";drawPlaces(svg)}}''')

# legend symbols: detailed variant
rep('''const legendSymbols=()=>`<h5>Symboles</h5>''', '''const legendSymbols=(det)=>`<h5>Symboles</h5>${det?`<div class="lg-row">${svgEl(30,18,'<text x="15" y="12" font-size="7.5" font-weight="600" letter-spacing="1.5" text-anchor="middle" fill="rgba(242,236,223,.6)" font-family="Helvetica Neue,Arial">KINDIA</text>')}Nom de préfecture</div>
 <div class="lg-row">${svgEl(30,18,'<text x="15" y="12" font-size="8" font-style="italic" text-anchor="middle" fill="rgba(234,211,154,.85)" font-family="Helvetica Neue,Arial">Sinta</text>')}Sous-préfecture (visible en zoomant)</div>
 <div class="lg-row">${svgEl(30,18,'<path d="M2 9h26" stroke="rgba(242,236,223,.35)" stroke-width=".8" stroke-dasharray="1.5 2.5"/>')}Limite de sous-préfecture</div>
 <div class="lg-row">${svgEl(30,18,'<circle cx="15" cy="9" r="2.6" fill="#f2ecdf"/>')}Ville secondaire</div>
 <div class="lg-row">${svgEl(30,18,'<circle cx="15" cy="9" r="1.9" fill="rgba(242,236,223,.8)"/>')}Village (nom à partir du zoom ×1,8)</div>
 <div class="lg-row">${svgEl(30,18,'<circle cx="15" cy="9" r="1.3" fill="rgba(214,186,122,.85)"/>')}Hameau (nom à partir du zoom ×3,6)</div>`:""}''')
rep('''Données : geoBoundaries (OCHA, PAM ; CC BY 3.0 IGO), © contributeurs OpenStreetMap (ODbL), Natural Earth.</p>`;''',
    '''Données : geoBoundaries (OCHA, PAM ; CC BY 3.0 IGO), © contributeurs OpenStreetMap (ODbL), Natural Earth.</p>`;
const LGNOTE2=`<p class="lg-note">Sous-préfectures : découpage geoBoundaries (OCHA, PAM, 2017 ; CC BY 3.0 IGO), noms sans accents dans la source, accentués quand OpenStreetMap donne la graphie française. Villes, villages et hameaux : ${Object.values(GEO.places).reduce((a,p)=>a+p.length,0).toLocaleString("fr-FR")} localités nommées dans OpenStreetMap (© contributeurs OpenStreetMap, ODbL) ; la couverture varie selon les zones et certaines graphies diffèrent de l'usage local.</p>`;''')

# regional maps block
start = t.index("/* regional maps */")
end = t.index("let rz;", start)
REG = r'''/* regional maps */
function drawPlaces(svg){const cv=svg._cv;if(!cv||!svg._v)return;const r=svg.getBoundingClientRect();if(!r.width)return;const dpr=Math.min(devicePixelRatio||1,2),W=Math.round(r.width*dpr),H=Math.round(r.height*dpr);
  if(cv.width!==W||cv.height!==H){cv.width=W;cv.height=H;cv.style.width=r.width+"px";cv.style.height=r.height+"px"}
  const c=cv.getContext("2d");c.setTransform(dpr,0,0,dpr,0,0);c.clearRect(0,0,r.width,r.height);
  const v=svg._v,s=r.width/v[2],ratio=svg._w0/v[2],L=svg._layers,P=GEO.places[svg.dataset.r]||[],X=x=>(x-v[0])*s,Y=y=>(y-v[1])*s;
  const G=new Map(),C=60,cells=(x,y,w,h,f)=>{for(let i=Math.floor(x/C);i<=Math.floor((x+w)/C);i++)for(let j=Math.floor(y/C);j<=Math.floor((y+h)/C);j++)if(f(i+","+j))return true;return false};
  const add=(x,y,w,h)=>cells(x,y,w,h,k=>{(G.get(k)||G.set(k,[]).get(k)).push([x,y,w,h]);return false});
  const hit=(x,y,w,h)=>cells(x,y,w,h,k=>{const a=G.get(k);return a?a.some(o=>x<o[0]+o[2]&&x+w>o[0]&&y<o[1]+o[3]&&y+h>o[1]):false});
  const seeds=(svg._seeds||[]).map(q=>[X(q[0]),Y(q[1]),q[2]]);
  seeds.forEach(q=>{add(q[0]-10,q[1]-10,20,20);if(q[2])add(q[0]+6,q[1]-8,q[2].length*6.6+4,15)});
  const near=(x,y)=>seeds.some(q=>Math.abs(q[0]-x)<8&&Math.abs(q[1]-y)<8),vis=[];
  for(const p of P){if(p[3]===2?!L.ham:!L.vil)continue;const x=X(p[0]),y=Y(p[1]);if(x<-20||y<-20||x>r.width+20||y>r.height+20||near(x,y))continue;vis.push([x,y,p])}
  const g=Math.min(1.6,.85+ratio*.08),R=[2.6*g,1.8*g,1.15*g],F=["rgba(242,236,223,.95)","rgba(242,236,223,.8)","rgba(214,186,122,.78)"];
  for(const [x,y,p] of vis){c.beginPath();c.arc(x,y,R[p[3]],0,7);c.fillStyle=F[p[3]];c.fill()}
  const TH=[1,1.8,3.6],FONT=['500 11px "Helvetica Neue",Helvetica,Arial,sans-serif','400 10px "Helvetica Neue",Helvetica,Arial,sans-serif','italic 300 9.5px "Helvetica Neue",Helvetica,Arial,sans-serif'],FILL=["#fff","#e8e1d0","#d6ba7a"];
  c.lineJoin="round";c.lineWidth=3;c.strokeStyle="rgba(11,22,26,.9)";
  for(const k of [0,1,2]){if(ratio<TH[k])continue;c.font=FONT[k];c.fillStyle=FILL[k];
    for(const [x,y,p] of vis){if(p[3]!==k)continue;const w=c.measureText(p[2]).width,h=k?11:12,lx=x+4,ly=y-h/2;if(lx+w>r.width-4||hit(lx-1,ly,w+2,h))continue;add(lx-1,ly,w+2,h);c.strokeText(p[2],lx,y+3.5);c.fillText(p[2],lx,y+3.5)}}
  const hl=svg._hl;if(hl){const x=X(hl.x),y=Y(hl.y);c.beginPath();c.arc(x,y,11,0,7);c.strokeStyle="#ce1126";c.lineWidth=2.5;c.stroke();c.font='600 13px "Helvetica Neue",Helvetica,Arial,sans-serif';c.lineWidth=4;c.strokeStyle="#0b161a";c.strokeText(hl.n,x+16,y+4);c.fillStyle="#fff";c.fillText(hl.n,x+16,y+4)}}
const toSvg=(svg,e)=>{const r=svg.getBoundingClientRect(),v=svg._v;return[v[0]+(e.clientX-r.left)/r.width*v[2],v[1]+(e.clientY-r.top)/r.height*v[3]]};
const clampV=(svg,v)=>{const b=svg._v0,cx=Math.min(b[0]+b[2],Math.max(b[0],v[0]+v[2]/2)),cy=Math.min(b[1]+b[3],Math.max(b[1],v[1]+v[3]/2));return[cx-v[2]/2,cy-v[3]/2,v[2],v[3]]};
function zoomBy(svg,f,pt,anim){const v=svg._v,w0=svg._w0,w=Math.min(w0,Math.max(w0/16,v[2]/f)),k=w/v[2],[cx,cy]=pt||[v[0]+v[2]/2,v[1]+v[3]/2];
  const nv=clampV(svg,[cx-(cx-v[0])*k,cy-(cy-v[1])*k,w,v[3]*k]);anim?animView(svg,nv,450):setView(svg,nv)}
function bindPanZoom(svg){const ptrs=new Map();let start=null,moved=false,pinch=null;
  svg.addEventListener("pointerdown",e=>{if(e.button)return;ptrs.set(e.pointerId,[e.clientX,e.clientY]);moved=false;start={x:e.clientX,y:e.clientY,v:svg._v.slice()};
    if(ptrs.size===2){const [a,b]=[...ptrs.values()];pinch={d:Math.hypot(a[0]-b[0],a[1]-b[1])||1,v:svg._v.slice()}}});
  svg.addEventListener("pointermove",e=>{if(!ptrs.has(e.pointerId))return;ptrs.set(e.pointerId,[e.clientX,e.clientY]);const r=svg.getBoundingClientRect();
    if(ptrs.size===2&&pinch){const [a,b]=[...ptrs.values()];moved=true;svg._v=pinch.v.slice();zoomBy(svg,Math.hypot(a[0]-b[0],a[1]-b[1])/pinch.d,toSvg(svg,{clientX:(a[0]+b[0])/2,clientY:(a[1]+b[1])/2}));return}
    if(svg._w0/svg._v[2]<1.01)return;const dx=e.clientX-start.x,dy=e.clientY-start.y;if(!moved&&Math.hypot(dx,dy)<5)return;
    if(!moved){moved=true;try{svg.setPointerCapture(e.pointerId)}catch(_){}}
    const v=start.v;setView(svg,clampV(svg,[v[0]-dx/r.width*v[2],v[1]-dy/r.height*v[3],v[2],v[3]]))});
  const end=e=>{ptrs.delete(e.pointerId);if(ptrs.size<2)pinch=null;if(ptrs.size===1){const p=[...ptrs.values()][0];start={x:p[0],y:p[1],v:svg._v.slice()}}};
  svg.addEventListener("pointerup",end);svg.addEventListener("pointercancel",end);
  svg.addEventListener("click",e=>{if(moved){e.stopPropagation();e.preventDefault();moved=false}},true);
  svg.addEventListener("dblclick",e=>{e.preventDefault();zoomBy(svg,2.2,toSvg(svg,e),true)});
  svg.addEventListener("wheel",e=>{if(!(e.ctrlKey||e.metaKey)){const h=svg.parentElement.querySelector(".map-hint");h.classList.add("on");clearTimeout(h._t);h._t=setTimeout(()=>h.classList.remove("on"),1400);return}
    e.preventDefault();zoomBy(svg,Math.exp(-e.deltaY*.0025),toSvg(svg,e))},{passive:false})}
$$(".rsvg").forEach(svg=>{const id=svg.dataset.r,v=padView(GEO.regions[id].b,.05),can=svg.parentElement;
  svg.innerHTML=mapInner(id);svg._v0=v;svg._w0=v[2];svg._cv=can.querySelector(".m-cv");svg._layers={vil:true,ham:true};
  const prefs=GEO.prefs.filter(p=>p.r===id).map(p=>p.n).sort((a,b)=>a.localeCompare(b,"fr")),pset=new Set(prefs),pins=PIN.filter(p=>p.site.reg===id);
  svg._seeds=[...GEO.towns.filter(q=>pset.has(q.n)).map(q=>[q.x,q.y,q.n]),...pins.map(p=>[p.x,p.y,null])];
  setView(svg,v);bindTips(svg,can.querySelector(".map-tip"));bindPanZoom(svg);
  can.querySelector(".map-zoom").addEventListener("click",e=>{const b=e.target.closest("button");if(!b)return;const a=b.dataset.z;if(a==="in")zoomBy(svg,2,null,true);else if(a==="out")zoomBy(svg,.5,null,true);else{svg._hl=null;animView(svg,svg._v0,600)}});
  const P=GEO.places[id],subs=GEO.subs.filter(u=>u.r===id),nV=P.filter(p=>p[3]<2).length,nH=P.length-nV,leg=svg.closest(".rmap").querySelector(".rleg");
  leg.innerHTML=`<div class="lg-count"><span><b>${prefs.length}</b>préfectures</span><span><b>${subs.length}</b>sous-préfectures</span><span><b>${nV.toLocaleString("fr-FR")}</b>villes et villages</span><span><b>${nH.toLocaleString("fr-FR")}</b>hameaux</span></div>
    <label class="lg-find"><span>Trouver une localité</span><input type="search" list="dl-${id}" placeholder="Village, hameau, sous-préfecture…" autocomplete="off"><small aria-live="polite"></small></label><datalist id="dl-${id}"></datalist>
    <h5>Calques</h5><div class="map-ctl lg-layers">${[["prefl","Préfectures"],["sub","Sous-préfectures"],["vil","Villes et villages"],["ham","Hameaux"],["pin","Sites"]].map(l=>`<button class="on" data-l="${l[0]}" aria-pressed="true">${l[1]}</button>`).join("")}</div>
    <h5>Sites localisés</h5>${pins.length?pinList(pins):'<p class="muted small">Aucun site localisé précisément.</p>'}
    <h5>Préfectures</h5><div class="chips">${prefs.map(n=>sitesOfPref(n).length?`<button class="chip" data-p="${esc(n)}">${n} · ${sitesOfPref(n).length}</button>`:`<span class="chip" style="opacity:.45">${n}</span>`).join("")}</div>`+legendSymbols(true)+LGNOTE+LGNOTE2;
  const inp=leg.querySelector("input"),msg=leg.querySelector(".lg-find small"),dl=leg.querySelector("datalist");
  inp.addEventListener("focus",()=>{if(!dl.children.length)dl.innerHTML=[...new Set([...subs.map(u=>u.n),...P.map(p=>p[2])])].sort((a,b)=>a.localeCompare(b,"fr")).map(n=>`<option value="${esc(n)}">`).join("")},{once:true});
  const find=()=>{const q=norm(inp.value.trim());if(q.length<2){msg.textContent="";return}
    const p=P.find(x=>norm(x[2])===q)||P.find(x=>norm(x[2]).startsWith(q)),u=p?null:subs.find(x=>norm(x.n)===q||norm(x.n).startsWith(q));
    if(!p&&!u){msg.textContent="Aucune localité de ce nom dans cette région.";return}
    msg.textContent="";const [x,y,n]=p?[p[0],p[1],p[2]]:[u.lx,u.ly,u.n],w=svg._w0/(p?7:3.2);
    if(p&&(p[3]===2?!svg._layers.ham:!svg._layers.vil)){svg._layers[p[3]===2?"ham":"vil"]=true;leg.querySelector(`.lg-layers [data-l="${p[3]===2?"ham":"vil"}"]`)?.classList.add("on")}
    svg._hl={x,y,n};animView(svg,clampV(svg,[x-w/2,y-w*.755/2,w,w*.755]),900);clearTimeout(svg._hlt);svg._hlt=setTimeout(()=>{svg._hl=null;drawPlaces(svg)},6000)};
  inp.addEventListener("change",find);inp.addEventListener("keydown",e=>{if(e.key==="Enter"){e.preventDefault();find()}});
  leg.addEventListener("click",e=>{const b=e.target.closest("button");if(!b)return;
    if(b.dataset.l){const on=!b.classList.contains("on");b.classList.toggle("on",on);b.setAttribute("aria-pressed",on);if(b.dataset.l in svg._layers){svg._layers[b.dataset.l]=on;drawPlaces(svg)}else can.classList.toggle("no-"+b.dataset.l,!on);return}
    if(b.dataset.i)openSite(+b.dataset.i);else if(b.dataset.p){const card=[...$$(".pref")].find(c=>c.querySelector("h4").firstChild.textContent.trim()===b.dataset.p);if(card){card.scrollIntoView({behavior:reduce?"auto":"smooth",block:"center"});card.classList.add("flash");setTimeout(()=>card.classList.remove("flash"),2400)}}})});
'''
t = t[:start] + REG + t[end:]

# tooltips: sub-prefectures
rep('''    if(!p&&!pin){tip.classList.remove("on");return}''',
    '''    const sub=e.target.closest(".m-sub");if(sub&&!pin){tip.innerHTML=`<b>${sub.dataset.s}</b><span>Sous-préfecture · préfecture de ${sub.dataset.p}</span>`}
    else if(!p&&!pin){tip.classList.remove("on");return}''')
rep('''    if(pin){const x=SITES[+pin.dataset.i];''', '''    if(sub&&!pin){}else if(pin){const x=SITES[+pin.dataset.i];''')

P.write_text(t, encoding="utf-8")
print("patched v3b OK")
