"""v4: transport network on national/regional maps + detailed street map of Conakry."""
import pathlib

P = pathlib.Path(__file__).with_name("template.html")
t = P.read_text(encoding="utf-8")


def rep(old, new, count=1):
    global t
    n = t.count(old)
    if n != count:
        raise SystemExit(f"expected {count}x, found {n}: {old[:90]!r}")
    t = t.replace(old, new)


CSS = r"""
/* v4 : transport network */
.m-rd{fill:none;vector-effect:non-scaling-stroke;stroke-linecap:round;stroke-linejoin:round;pointer-events:none}
.m-rd.cas{stroke:#0b161a;stroke-width:3.6;opacity:.85}
.m-rd.c-N{stroke:#ead39a;stroke-width:2.1}.m-rd.c-T,.m-rd.c-P{stroke:#e6dcc4;stroke-width:1.6}.m-rd.c-S{stroke:#d8cfb9;stroke-width:1.15}
.m-rd.c-R{stroke:rgba(242,236,223,.7);stroke-width:.85}.m-rd.c-U{stroke:rgba(242,236,223,.45);stroke-width:.6}
.m-rd.c-K{stroke:#b9925a;stroke-width:.6;stroke-dasharray:3 2.5;opacity:.75}.m-rd.c-F{stroke:rgba(242,236,223,.4);stroke-width:.5;stroke-dasharray:1 2.5}
.m-rd.s-u{stroke-dasharray:5 3}.m-rd.s-x{opacity:.6}
.m-rail{fill:none;vector-effect:non-scaling-stroke;pointer-events:none}
.m-rail.cas{stroke:#0b161a;stroke-width:4}.m-rail.top{stroke:#f2ecdf;stroke-width:1.8;stroke-dasharray:5 4}
.m-rail.k-d{opacity:.4}.m-rail.top.k-c{stroke:#c9a55c}
.m-ferry{fill:none;stroke:#8cc3dc;stroke-width:1.3;stroke-dasharray:2 4;vector-effect:non-scaling-stroke;pointer-events:none}
.m-ref rect{fill:#ce1126;stroke:#f2ecdf;stroke-width:.8}.m-ref text{font-size:8.5px;font-weight:700;fill:#fff;text-anchor:middle;stroke:none}
.m-tr path,.m-tr rect,.m-tr circle{stroke:#0b161a;stroke-width:1}
.m-tr text{font-size:9.5px;fill:#cfe6f0;font-weight:500}
.m-tr.t-strip text,.m-tr.t-sta text,.m-tr.t-fer text{display:none}
.map-canvas[data-zl="1"] .m-tr.t-strip text,.map-canvas[data-zl="2"] .m-tr text{display:inline}
.map-canvas[data-zl="0"] .m-rd.c-F{display:none}.map-canvas[data-zl="0"] .m-rd.c-K{opacity:.45}
.map-canvas.no-road .m-rd,.map-canvas.no-road .m-ref{display:none}
.map-canvas.no-track .m-rd.c-K,.map-canvas.no-track .m-rd.c-F{display:none}
.map-canvas.no-rail .m-rail,.map-canvas.no-rail .m-ferry{display:none}
.map-canvas.no-tr .m-tr{display:none}
/* larger regional maps: full-bleed, legend in columns below */
.rmap{width:min(calc(100vw - 24px),1880px);margin-left:calc(50% - min(calc(50vw - 12px),940px));margin-right:0}
.rmap,.rmap.rv{grid-template-columns:1fr!important}.rmap .map-canvas{position:relative;top:auto}.rmap .legend.rleg{border-left:0;border-top:1px solid var(--line)}
.rmap .legend.rleg{columns:4 270px;column-gap:34px;padding:30px clamp(20px,3vw,44px)}
.rmap .legend.rleg>*{break-inside:avoid}.rmap .legend.rleg h5{break-after:avoid}
.rmap .legend.rleg .lg-count,.rmap .legend.rleg .lg-find,.rmap .legend.rleg .lg-layers{column-span:all;max-width:900px}
.rmap .map-scale{transform:scale(1.1);transform-origin:left bottom}
@media(max-width:760px){.rmap{width:100vw;margin-left:calc(50% - 50vw);border-left:0;border-right:0}}
/* Conakry */
#conakry{background:var(--ink)}
.cky-grid{display:grid;grid-template-columns:minmax(0,1fr) 340px;border:1px solid var(--line);margin-top:10px}
@media(max-width:1100px){.cky-grid{grid-template-columns:1fr}}
.cky-map{position:relative;height:min(78vh,820px);min-height:460px;background:#0b161a;overflow:hidden;touch-action:pan-y;cursor:grab}
.cky-map:active{cursor:grabbing}
.cky-map canvas{position:absolute;inset:0;width:100%;height:100%}
.cky-map .map-scale,.cky-map .map-zoom,.cky-map .map-hint,.cky-map .map-tip{z-index:2}
.cky-load{position:absolute;inset:0;display:grid;place-items:center;font-size:11px;letter-spacing:.3em;text-transform:uppercase;color:var(--gold)}
#cky-leg{max-height:none}
.lg-dot{width:12px;height:12px;border-radius:50%;display:inline-block;border:1.5px solid #0b161a;flex:none;margin:0 9px}
.lg-sw{width:30px;height:14px;flex:none;border:1px solid rgba(242,236,223,.15)}
"""
rep("\n@media (prefers-reduced-motion:reduce){", CSS + "\n@media (prefers-reduced-motion:reduce){")

# ---------------------------------------------------------------- network in SVG maps
rep('''  s+=GEO.rivers.map(r=>`<path d="${r.d}" class="m-riv k${r.k}"/>`).join("");''',
    '''  s+=GEO.rivers.map(r=>`<path d="${r.d}" class="m-riv k${r.k}"/>`).join("");
  s+=netInner(focus);''')
rep('''  s+=GEO.towns.map(t=>''', '''  s+=netSym(focus);
  s+=GEO.towns.map(t=>''')

NETJS = r'''
/* transport network (OpenStreetMap) */
const NET=GEO.net||{nat:{},reg:{},refs:[],rail:[],ferry:"",poi:[]};
const RORDER=["F","K","U","R","S","P","T","N"];
function netInner(focus){const src=focus?(NET.reg[focus]||{}):NET.nat;let s="";
  const keys=Object.keys(src).filter(k=>src[k]).sort((a,b)=>RORDER.indexOf(a[0])-RORDER.indexOf(b[0]));
  keys.filter(k=>"NTP".includes(k[0])).forEach(k=>{s+=`<path d="${src[k]}" class="m-rd cas"/>`});
  keys.forEach(k=>{s+=`<path d="${src[k]}" class="m-rd c-${k[0]} s-${k[1]}"/>`});
  if(NET.ferry)s+=`<path d="${NET.ferry}" class="m-ferry"/>`;
  NET.rail.forEach(r=>{s+=`<path d="${r.d}" class="m-rail cas k-${r.k[0]}"/><path d="${r.d}" class="m-rail top k-${r.k[0]}"/>`});
  return s}
const TRI={air:'<circle r="7" fill="#8cc3dc"/><path d="M0-4.6l.9 3.2 3.7 2v1L.9.4.6 2.6l1.2.9v.8L0 3.9l-1.8.4v-.8l1.2-.9L-.9.4-4.6 1.2v-1l3.7-2z" fill="#0b161a" stroke="none"/>',
  strip:'<circle r="4" fill="#0b161a" stroke="#8cc3dc" stroke-width="1.4"/><path d="M-2.4 0h4.8" stroke="#8cc3dc" stroke-width="1.4"/>',
  sta:'<rect x="-3.5" y="-3.5" width="7" height="7" fill="#f2ecdf"/><rect x="-1.5" y="-1.5" width="3" height="3" fill="#0b161a" stroke="none"/>',
  port:'<circle r="6.5" fill="#1c3b48"/><path d="M0-4v8M-2.6-1.6h5.2M-3.6 1.6a3.6 2.8 0 0 0 7.2 0" fill="none" stroke="#cfe6f0" stroke-width="1.2"/>',
  fer:'<circle r="4" fill="#1c3b48" stroke="#8cc3dc"/>'};
function netSym(focus){let s="";
  NET.refs.forEach(r=>{const p=focus?r.r[focus]:r.p;if(p){const w=r.n.length*5.6+6;s+=`<g class="z m-ref" data-x="${p[0]}" data-y="${p[1]}"><rect x="${-w/2}" y="-6" width="${w}" height="12" rx="2.5"/><text y="3.2">${r.n}</text></g>`}});
  NET.poi.filter(p=>focus?p.r===focus:(p.t==="air"||p.t==="port"||p.t==="strip")).forEach(p=>{s+=`<g class="z m-tr t-${p.t}" data-x="${p.x}" data-y="${p.y}">${TRI[p.t]||""}${p.n?`<text x="${p.t==="air"||p.t==="port"?10:7}" y="3.5">${esc(p.n)}</text>`:""}</g>`});
  return s}
const sw=(inner)=>svgEl(30,18,inner);
const legendNet=(det)=>`<h5>Routes et transports</h5>
 <div class="lg-row">${sw('<path d="M2 9h26" stroke="#0b161a" stroke-width="4.6"/><path d="M2 9h26" stroke="#ead39a" stroke-width="2.4"/>')}Route nationale bitumée <span class="badge" style="margin-left:6px">N1…</span></div>
 <div class="lg-row">${sw('<path d="M2 9h26" stroke="#0b161a" stroke-width="4.6"/><path d="M2 9h26" stroke="#ead39a" stroke-width="2.4" stroke-dasharray="5 3"/>')}Route nationale non bitumée</div>
 <div class="lg-row">${sw('<path d="M2 9h26" stroke="#ead39a" stroke-width="2.4" opacity=".6"/>')}Route nationale, revêtement non renseigné</div>
 <div class="lg-row">${sw('<path d="M2 9h26" stroke="#e6dcc4" stroke-width="1.8"/>')}Route principale ou secondaire bitumée</div>
 <div class="lg-row">${sw('<path d="M2 9h26" stroke="#e6dcc4" stroke-width="1.8" stroke-dasharray="5 3"/>')}Route principale ou secondaire non bitumée</div>
 ${det?`<div class="lg-row">${sw('<path d="M2 9h26" stroke="rgba(242,236,223,.7)" stroke-width="1"/>')}Route tertiaire</div>
 <div class="lg-row">${sw('<path d="M2 9h26" stroke="rgba(242,236,223,.5)" stroke-width=".8"/>')}Desserte locale</div>
 <div class="lg-row">${sw('<path d="M2 9h26" stroke="#b9925a" stroke-width=".9" stroke-dasharray="3 2.5"/>')}Piste villageoise (zoom ×1,6 pour toutes les voir)</div>
 <div class="lg-row">${sw('<path d="M2 9h26" stroke="rgba(242,236,223,.55)" stroke-width=".8" stroke-dasharray="1 2.5"/>')}Sentier (zoom ×3)</div>`:""}
 <div class="lg-row">${sw('<path d="M2 9h26" stroke="#0b161a" stroke-width="4.4"/><path d="M2 9h26" stroke="#f2ecdf" stroke-width="2" stroke-dasharray="5 4"/>')}Voie ferrée en service</div>
 <div class="lg-row">${sw('<g opacity=".45"><path d="M2 9h26" stroke="#0b161a" stroke-width="4.4"/><path d="M2 9h26" stroke="#f2ecdf" stroke-width="2" stroke-dasharray="5 4"/></g>')}Voie ferrée désaffectée</div>
 <div class="lg-row">${sw('<path d="M2 9h26" stroke="#8cc3dc" stroke-width="1.4" stroke-dasharray="2 4"/>')}Bac, liaison maritime ou fluviale</div>
 <div class="lg-row">${svgEl(30,18,`<g transform="translate(15 9)">${TRI.air}</g>`)}Aéroport international</div>
 <div class="lg-row">${svgEl(30,18,`<g transform="translate(15 9)">${TRI.strip}</g>`)}Aérodrome, piste d'atterrissage</div>
 <div class="lg-row">${svgEl(30,18,`<g transform="translate(15 9)">${TRI.port}</g>`)}Port</div>
 ${det?`<div class="lg-row">${svgEl(30,18,`<g transform="translate(15 9)">${TRI.sta}</g>`)}Gare ferroviaire</div>`:""}`;
const LGNET=`<p class="lg-note">Routes, pistes, voies ferrées, bacs, aéroports et ports : © contributeurs OpenStreetMap (ODbL). Le revêtement n'est indiqué que là où il est renseigné ; l'état réel des pistes varie fortement selon la saison des pluies.</p>`;
'''
rep("/* national map */", NETJS + "\n/* national map */")

# legend inclusion
rep('''function gLegend(){gleg.innerHTML=(gsel?selBox(gsel):"")+`<h5>Régions naturelles</h5>${regLegend()}`+legendSymbols()+`<h5>Sites localisés</h5>${pinList(PIN)}`+LGNOTE}''',
    '''function gLegend(){gleg.innerHTML=(gsel?selBox(gsel):"")+`<h5>Régions naturelles</h5>${regLegend()}`+legendSymbols()+legendNet(false)+`<h5>Sites localisés</h5>${pinList(PIN)}`+LGNOTE+LGNET}''')
rep('''const LAYERS=[["no-pin","Sites"],["no-riv","Fleuves"],["no-peak","Sommets"],["no-town","Villes"]];''',
    '''const LAYERS=[["no-pin","Sites"],["no-road","Routes"],["no-rail","Rail et bacs"],["no-tr","Aéroports et ports"],["no-riv","Fleuves"],["no-peak","Sommets"],["no-town","Villes"]];''')
rep('''[["prefl","Préfectures"],["sub","Sous-préfectures"],["vil","Villes et villages"],["ham","Hameaux"],["pin","Sites"]]''',
    '''[["prefl","Préfectures"],["sub","Sous-préfectures"],["vil","Villes et villages"],["ham","Hameaux"],["road","Routes"],["track","Pistes et sentiers"],["rail","Rail et bacs"],["tr","Aéroports et gares"],["pin","Sites"]]''')
rep('''+legendSymbols(true)+LGNOTE+LGNOTE2;''', '''+legendSymbols(true)+legendNet(true)+LGNOTE+LGNOTE2+LGNET;''')

# ---------------------------------------------------------------- Conakry section
SEC = '''<!-- ================= CONAKRY ================= -->
<section class="section" id="conakry">
  <div class="wrap">
    <div class="sec-head">
      <div><span class="idx rv">Plan détaillé de la capitale</span><h2 class="h-display h-l rv">Conakry,<br><em class="gold">rue par rue</em></h2></div>
      <p class="lead rv">De la presqu'île de Kaloum aux îles de Loos : les communes, chaque quartier, toutes les voies cartographiées, la mangrove, les plages et les grands lieux publics. Zoomez jusqu'au nom des rues.</p>
    </div>
    <div class="cky-grid rv">
      <div class="cky-map" id="cky" role="application" aria-label="Plan interactif de Conakry">
        <canvas aria-hidden="true"></canvas><div class="cky-load">Chargement du plan…</div>
        <div class="map-zoom"><button data-z="in" aria-label="Zoomer">+</button><button data-z="out" aria-label="Dézoomer">−</button><button data-z="reset" aria-label="Vue d'ensemble">⟲</button></div>
        <div class="map-hint">Double-clic, boutons ou Ctrl / ⌘ + molette pour zoomer · glisser pour se déplacer</div>
        <div class="map-tip"></div><div class="map-scale"><i></i><span></span></div>
      </div>
      <aside class="legend" id="cky-leg" aria-label="Légende du plan de Conakry"></aside>
    </div>
  </div>
</section>

<!-- ================= HISTOIRE ================= -->'''
rep("<!-- ================= HISTOIRE ================= -->", SEC)
rep("const GEO=@@GEO@@;", "const GEO=@@GEO@@;\nconst CKY=@@CKY@@;")

CKYJS = r'''
/* ===== Conakry street map (canvas) ===== */
(function(){const host=$("#cky");if(!host||!CKY||!CKY.land)return;
const cv=host.querySelector("canvas"),tip=host.querySelector(".map-tip"),leg=$("#cky-leg");let ready=false,V=null,V0=null,need=false;
const dec=a=>{const o=new Array(a.length);let x=0,y=0;for(let i=0;i<a.length;i+=2){x+=a[i];y+=a[i+1];o[i]=x;o[i+1]=y}return o};
const addLine=(P,c)=>{P.moveTo(c[0],c[1]);for(let i=2;i<c.length;i+=2)P.lineTo(c[i],c[i+1])};
const addRing=(P,c)=>{addLine(P,c);P.closePath()};
const N=CKY.names,L={},AR={},RD={},LAB=[],QP=[],CP=[];let WAT,WATR,RAIL0,RAIL1,FER,PIER,RWY,TWY,LAND,km=0;
const RW={T:[3.2,"#ead39a"],P:[2.7,"#e8dcbc"],S:[2.1,"#dcd2bb"],R:[1.6,"#cfc6b2"],L:[1,"rgba(242,236,223,.62)"],V:[.6,"rgba(242,236,223,.38)"],K:[.8,"#b9925a"],F:[.55,"rgba(242,236,223,.45)"]};
const ORDER=["F","K","V","L","R","S","P","T"],RPRIO={T:0,P:1,S:2,R:3,L:4,V:5,K:6,F:7};
const ACOL={water:"#0f2a33",wetland:"#14302c",mangrove:"#173a2f",wood:"#1a2c20",park:"#1f3324",sport:"#22372a",beach:"#3b3526",rock:"#2a2a26",cemetery:"#232b24",industrial:"#1d2024",airport:"#1f2321"};
const ALAB={mangrove:"Mangrove",wood:"Bois, forêt",park:"Parc, jardin, espace vert",sport:"Stade, terrain de sport",beach:"Plage, sable",water:"Plan d'eau",wetland:"Zone humide",cemetery:"Cimetière",industrial:"Zone portuaire ou industrielle",airport:"Aéroport",rock:"Rocher"};
const PCOL={mosque:"#3fae7a",church:"#8fb3e0",worship:"#9aa4b2",hospital:"#e2574c",univ:"#b48ae0",market:"#e9a23b",gov:"#ead39a",culture:"#d77fb0",monument:"#c9a55c",stadium:"#6cc3a0",beach:"#e8d3a0",cape:"#cfcfcf",ferry:"#8cc3dc",station:"#f2ecdf",airport:"#8cc3dc",service:"#7f8c9a"};
const PLAB={mosque:"Mosquée",church:"Église, cathédrale",worship:"Lieu de culte",hospital:"Hôpital",univ:"Université, enseignement supérieur",market:"Marché",gov:"Administration, mairie, tribunal",culture:"Musée, bibliothèque, salle culturelle",monument:"Monument, site historique, phare",stadium:"Stade",beach:"Plage",cape:"Pointe, cap",ferry:"Embarcadère",station:"Gare",airport:"Aéroport",service:"Police, pompiers"};
const PPRIO={airport:0,ferry:1,monument:1,stadium:2,gov:2,hospital:3,univ:3,market:3,culture:3,beach:2,cape:2,station:3,mosque:5,church:5,worship:6,service:6};
let LY={major:true,minor:true,paths:true,quart:true,poi:true,nature:true};
function build(){LAND=new Path2D();CKY.land.forEach(r=>addRing(LAND,dec(r)));
  Object.entries(CKY.areas).forEach(([k,ps])=>{const P=new Path2D();ps.forEach(p=>p.forEach(r=>addRing(P,dec(r))));AR[k]=P});
  Object.entries(CKY.roads).forEach(([c,ls])=>{const P=new Path2D(),B=new Path2D();ls.forEach(l=>{const d=dec(l[1]);addLine(P,d);if(l[2])addLine(B,d);
      let len=0,mx=0,my=0,ang=0,best=0;for(let i=2;i<d.length;i+=2){const dx=d[i]-d[i-2],dy=d[i+1]-d[i-1],sl=Math.hypot(dx,dy);len+=sl;if(sl>best){best=sl;mx=(d[i]+d[i-2])/2;my=(d[i+1]+d[i-1])/2;ang=Math.atan2(dy,dx)}}
      km+=len*CKY.unit/1000;if(l[0]>=0&&len>40){if(ang>Math.PI/2)ang-=Math.PI;if(ang<-Math.PI/2)ang+=Math.PI;LAB.push({n:N[l[0]],c,x:mx,y:my,a:ang,len,seg:best})}});RD[c]=P;RD[c+"b"]=B});
  LAB.sort((a,b)=>RPRIO[a.c]-RPRIO[b.c]||b.len-a.len);
  WAT=new Path2D();WATR=new Path2D();CKY.water.forEach(w=>addLine(w[2]?WATR:WAT,dec(w[1])));
  RAIL0=new Path2D();RAIL1=new Path2D();CKY.rail.forEach(r=>addLine(r[0]?RAIL1:RAIL0,dec(r[1])));
  FER=new Path2D();CKY.ferry.forEach(f=>addLine(FER,dec(f[1])));PIER=new Path2D();CKY.pier.forEach(p=>addLine(PIER,dec(p)));
  RWY=new Path2D();TWY=new Path2D();CKY.runway.forEach(r=>addLine(r[0]?RWY:TWY,dec(r[1])));
  CKY.quartiers.forEach(q=>{const P=new Path2D();q.r.forEach(r=>addRing(P,dec(r)));QP.push({...q,P})});
  CKY.communes.forEach(c=>{const P=new Path2D();c.r.forEach(r=>addRing(P,dec(r)));CP.push({...c,P})});
  const v=CKY.view,asp=host.clientHeight/host.clientWidth||.7;V0=fit(v,asp);V=V0.slice();ready=true;host.querySelector(".cky-load").remove();legend();draw()}
function fit(v,asp){let [x,y,w,h]=v;const m=w*.04;x-=m;y-=m;w+=2*m;h+=2*m;if(h/w<asp){const nh=w*asp;y-=(nh-h)/2;h=nh}else{const nw=h/asp;x-=(nw-w)/2;w=nw}return[x,y,w,h]}
const req=()=>{if(!need){need=true;requestAnimationFrame(()=>{need=false;draw()})}};
function draw(){if(!ready)return;const r=host.getBoundingClientRect(),dpr=Math.min(devicePixelRatio||1,2),Wd=Math.round(r.width*dpr),Hd=Math.round(r.height*dpr);
  if(cv.width!==Wd||cv.height!==Hd){cv.width=Wd;cv.height=Hd;V[3]=V[2]*r.height/r.width}
  const c=cv.getContext("2d"),s=r.width/V[2],z=s/(r.width/V0[2]),k=dpr*s,px=p=>p/s;
  c.setTransform(dpr,0,0,dpr,0,0);c.fillStyle="#0b161a";c.fillRect(0,0,r.width,r.height);
  c.setTransform(k,0,0,k,-V[0]*k,-V[1]*k);c.lineJoin="round";c.lineCap="round";
  c.fillStyle="#141c19";c.fill(LAND,"evenodd");
  if(LY.nature)["mangrove","wetland","wood","park","sport","beach","rock","cemetery","industrial","airport","water"].forEach(a=>{if(AR[a]){c.fillStyle=ACOL[a];c.fill(AR[a],"evenodd")}});
  c.strokeStyle="#2a6075";c.lineWidth=px(.8);c.stroke(WAT);c.lineWidth=px(1.6);c.stroke(WATR);
  c.strokeStyle="rgba(242,236,223,.14)";c.lineWidth=px(.7);c.fillStyle="#191f1c";c.fill(RWY);c.strokeStyle="#3a403c";c.lineWidth=px(Math.max(2,6*z/4));c.stroke(RWY);c.lineWidth=px(Math.max(1,2.5*z/4));c.stroke(TWY);
  c.strokeStyle="#8a8f8b";c.lineWidth=px(1.4);c.stroke(PIER);
  if(LY.quart){c.setLineDash([px(2),px(3)]);c.strokeStyle="rgba(234,211,154,.28)";c.lineWidth=px(.8);QP.forEach(q=>c.stroke(q.P));c.setLineDash([])}
  const zw=Math.min(3.2,Math.max(.55,Math.pow(z,.55)));
  ORDER.forEach(cl=>{if(!RD[cl])return;if(("TPSR".includes(cl)&&!LY.major)||("LV".includes(cl)&&!LY.minor)||("KF".includes(cl)&&!LY.paths))return;
    const [w,col]=RW[cl];let ww=w*zw;if("LV".includes(cl)&&z<1.6)ww=w*.55;if(cl==="F"&&z<3)return;if(cl==="V"&&z<2.2)return;
    if("TPSR".includes(cl)){c.strokeStyle="#0b161a";c.lineWidth=px(ww+1.6);c.stroke(RD[cl])}
    if(cl==="K"||cl==="F")c.setLineDash(cl==="K"?[px(3),px(2.5)]:[px(1),px(2.5)]);
    c.strokeStyle=col;c.lineWidth=px(ww);c.stroke(RD[cl]);c.setLineDash([]);
    if(RD[cl+"b"]&&"TPSR".includes(cl)){c.strokeStyle="#f2ecdf";c.lineWidth=px(ww+.6);c.stroke(RD[cl+"b"])}});
  c.strokeStyle="#0b161a";c.lineWidth=px(4);c.stroke(RAIL0);c.setLineDash([px(5),px(4)]);c.strokeStyle="#f2ecdf";c.lineWidth=px(1.8);c.stroke(RAIL0);
  c.globalAlpha=.45;c.stroke(RAIL1);c.globalAlpha=1;c.strokeStyle="#8cc3dc";c.lineWidth=px(1.4);c.setLineDash([px(2),px(4)]);c.stroke(FER);c.setLineDash([]);
  c.setLineDash([px(6),px(4)]);c.strokeStyle="rgba(234,211,154,.75)";c.lineWidth=px(1.6);CP.forEach(q=>c.stroke(q.P));c.setLineDash([]);
  labels(c,r,s,z,dpr);scale(s)}
function labels(c,r,s,z,dpr){c.setTransform(dpr,0,0,dpr,0,0);const X=x=>(x-V[0])*s,Y=y=>(y-V[1])*s,G=new Map(),C=70;
  const cells=(x,y,w,h,f)=>{for(let i=Math.floor(x/C);i<=Math.floor((x+w)/C);i++)for(let j=Math.floor(y/C);j<=Math.floor((y+h)/C);j++)if(f(i+","+j))return true;return false};
  const add=(x,y,w,h)=>cells(x,y,w,h,k=>{(G.get(k)||G.set(k,[]).get(k)).push([x,y,w,h]);return false});
  const hit=(x,y,w,h)=>cells(x,y,w,h,k=>{const a=G.get(k);return a?a.some(o=>x<o[0]+o[2]&&x+w>o[0]&&y<o[1]+o[3]&&y+h>o[1]):false});
  const inV=(x,y,m=0)=>x>-m&&y>-m&&x<r.width+m&&y<r.height+m;
  const txt=(t,x,y,font,fill,halo=3,al="center")=>{c.font=font;const w=c.measureText(t).width,h=parseFloat(font.match(/(\d+(\.\d+)?)px/)[1])+2,lx=al==="center"?x-w/2:x;
    if(!inV(lx,y,0)||lx+w>r.width||hit(lx-2,y-h/2-1,w+4,h+2))return false;add(lx-2,y-h/2-1,w+4,h+2);c.textAlign="left";c.lineJoin="round";c.lineWidth=halo;c.strokeStyle="rgba(11,22,26,.92)";c.strokeText(t,lx,y+h/2-3);c.fillStyle=fill;c.fillText(t,lx,y+h/2-3);return true};
  const F='"Helvetica Neue",Helvetica,Arial,sans-serif';
  // islands
  CKY.islands.forEach(i=>txt(i.n,X(i.x),Y(i.y),`italic ${i.k?400:300} ${i.k?13:10.5}px ${F}`,"#cfe6f0",3));
  // communes
  if(z<4.5)CP.forEach(q=>txt(q.n.toUpperCase().split("").join(" "),X(q.x),Y(q.y),`${q.k?600:400} ${q.k?(z<1.6?13:15):11}px ${F}`,q.k?"rgba(234,211,154,.95)":"rgba(234,211,154,.55)",4));
  // POI
  if(LY.poi){const lim=z<1.6?1:z<2.6?2:z<4?3:z<7?5:9;CKY.poi.forEach(p=>{const pr=PPRIO[p.t]??6;if(pr>lim+1)return;const x=X(p.x),y=Y(p.y);if(!inV(x,y,10))return;
    c.beginPath();c.arc(x,y,pr<=2?4.5:3.4,0,7);c.fillStyle=PCOL[p.t]||"#ccc";c.fill();c.lineWidth=1.5;c.strokeStyle="#0b161a";c.stroke();add(x-4,y-4,8,8);
    if(pr<=lim)txt(p.n,x+7,y,`500 ${pr<=2?11:10}px ${F}`,"#f2ecdf",3,"left")})}
  // quartiers
  if(LY.quart&&z>=1.7)QP.forEach(q=>txt(q.n,X(q.x),Y(q.y),`500 ${z>=4?11:10}px ${F}`,"rgba(234,211,154,.9)",3));
  // other places outside the city
  if(z>=1.4)CKY.places.forEach(p=>{if(p.t==="islet")return;txt(p.n,X(p.x),Y(p.y),`400 10px ${F}`,"rgba(242,236,223,.75)",3)});
  // street names along their longest segment
  if(z>=3.2){c.textAlign="center";for(const l of LAB){if(l.c==="F"&&z<7)continue;if(("LV".includes(l.c)&&z<5.5))continue;if(l.c==="V"&&z<8)continue;
    const x=X(l.x),y=Y(l.y);if(!inV(x,y,-10))continue;const fs=l.c<="S"&&"TPS".includes(l.c)?11:10;c.font=`${"TPS".includes(l.c)?600:400} ${fs}px ${F}`;
    const w=c.measureText(l.n).width;if(w>l.seg*s*1.1)continue;const ca=Math.abs(Math.cos(l.a)),sa=Math.abs(Math.sin(l.a)),bw=w*ca+fs*sa,bh=w*sa+fs*ca;
    if(hit(x-bw/2,y-bh/2,bw,bh))continue;add(x-bw/2,y-bh/2,bw,bh);c.save();c.translate(x,y);c.rotate(l.a);c.lineWidth=3;c.strokeStyle="rgba(11,22,26,.9)";c.strokeText(l.n,0,3.5);c.fillStyle="TPS".includes(l.c)?"#fff":"#e8e1d0";c.fillText(l.n,0,3.5);c.restore()}}
  if(hl){const x=X(hl.x),y=Y(hl.y);c.beginPath();c.arc(x,y,13,0,7);c.strokeStyle="#ce1126";c.lineWidth=2.5;c.stroke()}}
function scale(s){const sc=host.querySelector(".map-scale"),mpp=CKY.unit/s,steps=[50,100,200,250,500,1000,2000,5000],m=steps.find(q=>q/mpp>=60)||5000;
  sc.querySelector("i").style.width=(m/mpp).toFixed(1)+"px";sc.querySelector("span").textContent=m>=1000?m/1000+" km":m+" m"}
let hl=null,anim=null;
function setV(v){const maxW=V0[2]*1.6,minW=V0[2]/60;let w=Math.min(maxW,Math.max(minW,v[2])),h=w*(V[3]/V[2]);let cx=v[0]+v[2]/2,cy=v[1]+v[3]/2;
  cx=Math.min(CKY.W,Math.max(0,cx));cy=Math.min(CKY.H,Math.max(0,cy));V=[cx-w/2,cy-h/2,w,h];host.style.touchAction=w<V0[2]*.98?"none":"pan-y";req()}
function goTo(t,dur=700){if(reduce){setV(t);return}const f=V.slice(),t0=performance.now();cancelAnimationFrame(anim);
  const st=n=>{const q=Math.min((n-t0)/dur,1),e=q<.5?4*q*q*q:1-Math.pow(-2*q+2,3)/2;setV(f.map((a,i)=>a+(t[i]-a)*e));if(q<1)anim=requestAnimationFrame(st)};anim=requestAnimationFrame(st)}
const toU=e=>{const r=host.getBoundingClientRect();return[V[0]+(e.clientX-r.left)/r.width*V[2],V[1]+(e.clientY-r.top)/r.height*V[3]]};
function zoomAt(f,pt,a){const [cx,cy]=pt||[V[0]+V[2]/2,V[1]+V[3]/2],w=V[2]/f,h=V[3]/f,t=[cx-(cx-V[0])/f,cy-(cy-V[1])/f,w,h];a?goTo(t,420):setV(t)}
const ptr=new Map();let st0=null,moved=false,pin=null;
host.addEventListener("pointerdown",e=>{if(e.target.closest("button,.map-zoom"))return;ptr.set(e.pointerId,[e.clientX,e.clientY]);moved=false;st0={x:e.clientX,y:e.clientY,v:V.slice()};
  if(ptr.size===2){const [a,b]=[...ptr.values()];pin={d:Math.hypot(a[0]-b[0],a[1]-b[1])||1,v:V.slice()}}});
host.addEventListener("pointermove",e=>{if(!ptr.has(e.pointerId)){hover(e);return}ptr.set(e.pointerId,[e.clientX,e.clientY]);const r=host.getBoundingClientRect();
  if(ptr.size===2&&pin){const [a,b]=[...ptr.values()],f=Math.hypot(a[0]-b[0],a[1]-b[1])/pin.d;moved=true;V=pin.v.slice();zoomAt(f,toU({clientX:(a[0]+b[0])/2,clientY:(a[1]+b[1])/2}));return}
  const dx=e.clientX-st0.x,dy=e.clientY-st0.y;if(!moved&&Math.hypot(dx,dy)<5)return;if(e.pointerType==="touch"&&V[2]>=V0[2]*.98)return;
  if(!moved){moved=true;try{host.setPointerCapture(e.pointerId)}catch(_){}}tip.classList.remove("on");
  const v=st0.v;setV([v[0]-dx/r.width*v[2],v[1]-dy/r.height*v[3],v[2],v[3]])});
const end=e=>{ptr.delete(e.pointerId);if(ptr.size<2)pin=null;if(ptr.size===1){const p=[...ptr.values()][0];st0={x:p[0],y:p[1],v:V.slice()}}};
host.addEventListener("pointerup",end);host.addEventListener("pointercancel",end);host.addEventListener("pointerleave",()=>tip.classList.remove("on"));
host.addEventListener("dblclick",e=>{if(e.target.closest("button"))return;e.preventDefault();zoomAt(2.2,toU(e),true)});
host.addEventListener("wheel",e=>{if(!(e.ctrlKey||e.metaKey)){const h=host.querySelector(".map-hint");h.classList.add("on");clearTimeout(h._t);h._t=setTimeout(()=>h.classList.remove("on"),1400);return}
  e.preventDefault();zoomAt(Math.exp(-e.deltaY*.0025),toU(e))},{passive:false});
host.querySelector(".map-zoom").addEventListener("click",e=>{const b=e.target.closest("button");if(!b)return;const a=b.dataset.z;if(a==="in")zoomAt(2,null,true);else if(a==="out")zoomAt(.5,null,true);else{hl=null;goTo(fit(CKY.view,V[3]/V[2]))}});
let hv=0;function hover(e){if(!ready||e.pointerType==="touch")return;cancelAnimationFrame(hv);hv=requestAnimationFrame(()=>{const r=host.getBoundingClientRect(),s=r.width/V[2],mx=e.clientX-r.left,my=e.clientY-r.top,[ux,uy]=toU(e);
  let best=null,bd=81;CKY.poi.forEach(p=>{const dx=(p.x-V[0])*s-mx,dy=(p.y-V[1])*s-my,d=dx*dx+dy*dy;if(d<bd){bd=d;best=p}});
  let html="";if(best)html=`<b>${esc(best.n)}</b><span>${PLAB[best.t]||""}</span>`;
  else{const c=cv.getContext("2d");c.setTransform(1,0,0,1,0,0);const q=QP.find(q=>c.isPointInPath(q.P,ux,uy,"evenodd"));const cm=CP.find(q=>c.isPointInPath(q.P,ux,uy,"evenodd"));
    if(q)html=`<b>${esc(q.n)}</b><span>Quartier${q.c?" · commune de "+esc(q.c):""}</span>`;else if(cm)html=`<b>${esc(cm.n)}</b><span>Commune de Conakry</span>`}
  if(!html){tip.classList.remove("on");return}tip.innerHTML=html;let x=mx+16,y=my+16;if(x>r.width-230)x-=250;tip.style.left=x+"px";tip.style.top=y+"px";tip.classList.add("on")})}
function legend(){const streets=new Set(LAB.map(l=>l.n)),nq=CKY.quartiers.length,nc=CKY.communes.filter(c=>c.k).length;
  const row=(sw,t)=>`<div class="lg-row">${sw}${t}</div>`,line=(col,w,dash,cas)=>svgEl(30,18,(cas?`<path d="M2 9h26" stroke="#0b161a" stroke-width="${w+2}"/>`:"")+`<path d="M2 9h26" stroke="${col}" stroke-width="${w}" ${dash?`stroke-dasharray="${dash}"`:""}/>`);
  leg.innerHTML=`<div class="lg-count"><span><b>${nc}</b>communes</span><span><b>${nq}</b>quartiers</span><span><b>${Math.round(km).toLocaleString("fr-FR")}</b>km de voies</span><span><b>${streets.size.toLocaleString("fr-FR")}</b>voies nommées</span></div>
  <label class="lg-find"><span>Trouver un lieu</span><input type="search" list="cky-dl" placeholder="Quartier, rue, île, lieu public…" autocomplete="off"><small aria-live="polite"></small></label><datalist id="cky-dl"></datalist>
  <h5>Calques</h5><div class="map-ctl lg-layers">${[["major","Grands axes"],["minor","Rues"],["paths","Pistes et sentiers"],["quart","Quartiers"],["poi","Lieux publics"],["nature","Nature"]].map(l=>`<button class="on" data-l="${l[0]}" aria-pressed="true">${l[1]}</button>`).join("")}</div>
  <h5>Voies</h5>${row(line("#ead39a",3,"",1),"Autoroute, route nationale")}${row(line("#e8dcbc",2.6,"",1),"Route principale")}${row(line("#dcd2bb",2.1,"",1),"Route secondaire")}${row(line("#cfc6b2",1.6,"",1),"Route tertiaire")}
  ${row(line("rgba(242,236,223,.7)",1.1),"Rue de quartier")}${row(line("rgba(242,236,223,.4)",.7),"Voie de desserte (zoom ×2)")}${row(line("#b9925a",.9,"3 2.5"),"Piste")}${row(line("rgba(242,236,223,.55)",.7,"1 2.5"),"Sentier, escalier, voie piétonne (zoom ×3)")}
  ${row(svgEl(30,18,'<path d="M2 9h26" stroke="#0b161a" stroke-width="4.4"/><path d="M2 9h26" stroke="#f2ecdf" stroke-width="2" stroke-dasharray="5 4"/>'),"Voie ferrée")}${CKY.ferry.length?row(line("#8cc3dc",1.4,"2 4"),"Liaison maritime vers les îles"):""}
  <h5>Limites</h5>${row(line("rgba(234,211,154,.8)",1.6,"6 4"),"Limite de commune")}${row(line("rgba(234,211,154,.45)",.9,"2 3"),"Limite de quartier (noms à partir du zoom ×1,7)")}
  <h5>Occupation du sol</h5>${Object.keys(ALAB).filter(k=>AR[k]).map(k=>`<div class="lg-row"><i class="lg-sw" style="background:${ACOL[k]}"></i>${ALAB[k]}</div>`).join("")}
  <h5>Lieux publics</h5>${Object.keys(PLAB).filter(k=>CKY.poi.some(p=>p.t===k)).map(k=>`<div class="lg-row"><i class="lg-dot" style="background:${PCOL[k]}"></i>${PLAB[k]} <small class="muted" style="margin-left:auto">${CKY.poi.filter(p=>p.t===k).length}</small></div>`).join("")}
  <h5>Îles de Loos</h5><p class="small muted" style="line-height:1.7">${CKY.islands.filter(i=>i.l).sort((a,b)=>b.a-a.a).map(i=>`${esc(i.n)}${i.a>=.05?` (${i.a.toLocaleString("fr-FR")} km²)`:""}`).join(" · ")}</p>
  ${CKY.islands.some(i=>!i.l)?`<h5>Autres îles du plan</h5><p class="small muted" style="line-height:1.7">${CKY.islands.filter(i=>!i.l).map(i=>`${esc(i.n)} (${Math.round(i.a).toLocaleString("fr-FR")} km², estuaire)`).join(" · ")}</p>`:""}
  <p class="lg-note">Données © contributeurs OpenStreetMap (ODbL), extraites en décembre 2026 : voies, limites des communes et des quartiers, trait de côte, îles et lieux publics. Les commerces, hôtels, banques et entreprises ne sont volontairement pas représentés. Les noms de rues suivent l'usage d'OpenStreetMap et peuvent différer de l'usage local.</p>`;
  const inp=leg.querySelector("input"),msg=leg.querySelector("small"),dl=leg.querySelector("datalist");
  const IDX=[...CKY.quartiers.map(q=>({n:q.n,x:q.x,y:q.y,z:9})),...CKY.communes.map(q=>({n:q.n,x:q.x,y:q.y,z:3})),...CKY.islands.map(i=>({n:i.n,x:i.x,y:i.y,z:i.k?4:12})),...CKY.poi.map(p=>({n:p.n,x:p.x,y:p.y,z:14})),...LAB.map(l=>({n:l.n,x:l.x,y:l.y,z:12}))];
  inp.addEventListener("focus",()=>{if(!dl.children.length)dl.innerHTML=[...new Set(IDX.map(i=>i.n))].sort((a,b)=>a.localeCompare(b,"fr")).map(n=>`<option value="${esc(n)}">`).join("")},{once:true});
  const find=()=>{const q=norm(inp.value.trim());if(q.length<2){msg.textContent="";return}const it=IDX.find(i=>norm(i.n)===q)||IDX.find(i=>norm(i.n).startsWith(q))||IDX.find(i=>norm(i.n).includes(q));
    if(!it){msg.textContent="Aucun lieu de ce nom sur le plan.";return}msg.textContent="";const w=V0[2]/it.z,h=w*V[3]/V[2];hl={x:it.x,y:it.y};goTo([it.x-w/2,it.y-h/2,w,h],900);clearTimeout(find._t);find._t=setTimeout(()=>{hl=null;req()},6000)};
  inp.addEventListener("change",find);inp.addEventListener("keydown",e=>{if(e.key==="Enter"){e.preventDefault();find()}});
  leg.querySelector(".lg-layers").addEventListener("click",e=>{const b=e.target.closest("button");if(!b)return;const on=!b.classList.contains("on");b.classList.toggle("on",on);b.setAttribute("aria-pressed",on);LY[b.dataset.l]=on;req()})}
new IntersectionObserver((es,o)=>{if(es.some(e=>e.isIntersecting)){o.disconnect();setTimeout(build,30)}},{rootMargin:"600px"}).observe(host);
let rt;addEventListener("resize",()=>{clearTimeout(rt);rt=setTimeout(()=>{if(ready){cv.width=0;draw()}},150)});
})();
'''
rep("\n/* static data-src images */", CKYJS + "\n/* static data-src images */")

# deeper zoom on regional maps
rep("Math.max(w0/16,v[2]/f)", "Math.max(w0/40,v[2]/f)")

# link to Conakry from the national map header
rep('''<p class="muted small" style="margin-top:10px;max-width:620px">Survolez une préfecture pour la découvrir, cliquez pour zoomer et afficher ses sites. Les pastilles dorées ouvrent la fiche détaillée de chaque lieu.</p></div>''',
    '''<p class="muted small" style="margin-top:10px;max-width:620px">Survolez une préfecture pour la découvrir, cliquez pour zoomer et afficher ses sites. Les pastilles dorées ouvrent la fiche détaillée de chaque lieu. Routes nationales, pistes, voies ferrées, bacs, aéroports et ports figurent sur la carte ; le <a href="#conakry" class="gold" style="text-decoration:underline;text-underline-offset:3px">plan détaillé de Conakry</a> descend jusqu'au nom des rues.</p></div>''')

P.write_text(t, encoding="utf-8")
print("patched v4 OK")
