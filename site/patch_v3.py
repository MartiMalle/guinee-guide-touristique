"""v3: interactive maps (national + per region) and clickable site sheets."""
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
/* ================= v3 : maps + site sheets ================= */
.pref li{padding:0;}
.pref li::before{top:16px}
.sb{display:flex;width:100%;justify-content:space-between;align-items:center;gap:12px;text-align:left;padding:8px 0 8px 18px;font:inherit;color:inherit;line-height:1.45;transition:color .3s,padding .4s var(--ease)}
.sb::after{content:"→";color:var(--gold);opacity:0;transform:translateX(-8px);transition:opacity .3s,transform .4s var(--ease);flex:none}
.sb:hover,.sb:focus-visible{color:var(--gold-2);padding-left:24px}
.sb:hover::after,.sb:focus-visible::after{opacity:1;transform:none}
.sb .pin-no{flex:none;font-size:10px;color:var(--ink);background:var(--gold);border-radius:20px;padding:1px 6px;margin-left:auto;font-weight:600}
.mapsec{margin-top:110px}
.map-head{display:flex;justify-content:space-between;align-items:end;gap:30px;flex-wrap:wrap;margin-bottom:26px}
.map-ctl{display:flex;flex-wrap:wrap;gap:8px}
.map-ctl button{border:1px solid var(--line);border-radius:30px;padding:9px 16px;font-size:11px;letter-spacing:.14em;text-transform:uppercase;color:#d8d1c0;transition:all .3s}
.map-ctl button:hover{border-color:var(--gold)}
.map-ctl button.on{background:var(--gold);border-color:var(--gold);color:var(--ink)}
.map-ctl button i{display:inline-block;width:9px;height:9px;border-radius:50%;margin-right:8px;vertical-align:0}
.map-grid{display:grid;grid-template-columns:minmax(0,1fr) 340px;gap:0;border:1px solid var(--line)}
@media(max-width:1100px){.map-grid{grid-template-columns:1fr}}
.map-canvas{position:relative;background:#0b161a;min-height:300px;overflow:hidden}
.map-canvas svg{display:block;width:100%;height:auto;aspect-ratio:1000/755;touch-action:manipulation}
.m-ocean{fill:#0b161a}
.m-neigh{fill:#141b18;stroke:rgba(242,236,223,.16);stroke-width:.8;vector-effect:non-scaling-stroke}
.m-reg{transition:fill .6s;opacity:.92}
.m-pref{fill:transparent;stroke:rgba(242,236,223,.22);stroke-width:.6;stroke-dasharray:2 2;vector-effect:non-scaling-stroke;cursor:pointer;transition:fill .3s}
.m-pref:hover,.m-pref.sel{fill:rgba(234,211,154,.16)}
.m-pref.sel{stroke:var(--gold-2);stroke-dasharray:none;stroke-width:1.6}
.m-regline{fill:none;stroke:rgba(234,211,154,.55);stroke-width:1.2;vector-effect:non-scaling-stroke;pointer-events:none}
.m-border{fill:none;stroke:var(--gold-2);stroke-width:2;vector-effect:non-scaling-stroke;pointer-events:none}
.m-riv{fill:none;stroke:#5f9fbd;stroke-linecap:round;stroke-linejoin:round;vector-effect:non-scaling-stroke;pointer-events:none}
.m-riv.k1{stroke-width:1.8}.m-riv.k2{stroke-width:.9;opacity:.75}
.m-sym text{font-family:var(--sans);paint-order:stroke;stroke:#0b161a;stroke-width:3px;stroke-linejoin:round;pointer-events:none}
.m-ctry{font-size:10px;letter-spacing:.22em;fill:rgba(242,236,223,.4);text-anchor:middle;font-weight:500}
.m-sea{font-size:11px;letter-spacing:.5em;fill:rgba(140,191,210,.5);font-style:italic}
.m-rivl{font-size:9.5px;fill:#8cc3dc;font-style:italic;text-anchor:middle}
.m-rivl.k2{font-size:8.5px;opacity:.85}
.m-peak path{fill:#c9a55c;stroke:#0b161a;stroke-width:1}
.m-peak text{font-size:9.5px;fill:#ead39a}
.m-peak tspan{fill:rgba(242,236,223,.6);font-size:8.5px}
.m-town circle{fill:#f2ecdf;stroke:#0b161a;stroke-width:1.2}
.m-town text{font-size:10.5px;fill:#f2ecdf;font-weight:500}
.m-town.cap rect{fill:#ce1126;stroke:#f2ecdf;stroke-width:1.4}
.m-town.cap text{font-size:13px;font-weight:700;letter-spacing:.04em}
.m-pin{cursor:pointer}
.m-pin circle{fill:var(--gold);stroke:#0b161a;stroke-width:1.6;transition:fill .25s}
.m-pin text{font-size:9px;font-weight:700;fill:#0b161a;text-anchor:middle;stroke:none}
.m-pin:hover circle,.m-pin:focus circle{fill:#fff}
.m-pin:focus{outline:none}
.map-canvas.no-riv .m-riv,.map-canvas.no-riv .m-rivl,.map-canvas.no-peak .m-peak,.map-canvas.no-pin .m-pin,.map-canvas.no-town .m-town:not(.cap){display:none}
@media(max-width:640px){.m-rivl.k2,.m-peak text,.m-town:not(.cap) text{display:none}}
.map-tip{position:absolute;pointer-events:none;background:rgba(8,12,10,.94);border:1px solid var(--line);padding:12px 14px;font-size:12.5px;min-width:180px;opacity:0;transform:translateY(6px);transition:opacity .2s,transform .2s;z-index:3}
.map-tip.on{opacity:1;transform:none}
.map-tip b{display:block;font-size:15px;font-weight:500;margin-bottom:3px}
.map-tip span{color:var(--muted);display:block}
.map-scale{position:absolute;left:16px;bottom:14px;font-size:10px;color:#d8d1c0;letter-spacing:.08em;pointer-events:none}
.map-scale i{display:block;height:6px;border:1px solid #d8d1c0;border-top:0;margin-bottom:4px;background:linear-gradient(90deg,#d8d1c0 50%,transparent 50%)}
.map-north{position:absolute;right:16px;bottom:14px;width:34px;height:46px;pointer-events:none}
.map-zoomout{position:absolute;left:16px;top:16px;z-index:2;opacity:0;pointer-events:none;transition:opacity .3s}
.map-zoomout.on{opacity:1;pointer-events:auto}
.legend{background:var(--ink);padding:26px 24px;border-left:1px solid var(--line);font-size:12.5px;color:#d3ccbc;max-height:820px;overflow:auto}
@media(max-width:1100px){.legend{border-left:0;border-top:1px solid var(--line);max-height:none}}
.legend h5{font-size:10.5px;letter-spacing:.24em;text-transform:uppercase;color:var(--gold);font-weight:500;margin:22px 0 10px}
.legend h5:first-child{margin-top:0}
.lg-row{display:flex;align-items:center;gap:12px;padding:5px 0;line-height:1.35}
.lg-row svg{flex:none;width:30px;height:18px}
.lg-reg{display:grid;grid-template-columns:16px 1fr auto;gap:10px;align-items:center;padding:7px 0;width:100%;text-align:left;border-bottom:1px dashed rgba(214,186,122,.12);color:inherit;font:inherit}
.lg-reg i{width:16px;height:16px;border:1px solid rgba(234,211,154,.5)}
.lg-reg small{color:var(--muted);font-size:11px}
.lg-reg:hover b{color:var(--gold-2)}
.lg-sites{list-style:none;counter-reset:n}
.lg-sites button{display:grid;grid-template-columns:22px 1fr;gap:10px;text-align:left;padding:5px 0;font:inherit;color:inherit;width:100%}
.lg-sites button:hover{color:var(--gold-2)}
.lg-sites b{display:grid;place-items:center;width:20px;height:20px;border-radius:50%;background:var(--gold);color:var(--ink);font-size:10px}
.lg-note{font-size:11px;color:var(--dim);margin-top:20px;line-height:1.55}
.sel-box{border:1px solid var(--gold);padding:16px;margin-bottom:6px;background:rgba(201,165,92,.06)}
.sel-box h6{font-size:20px;font-weight:300;letter-spacing:-.02em}
.sel-box p{font-size:12px;color:var(--muted);margin:4px 0 10px}
.sel-box ul{list-style:none}
.sel-box li button{padding:5px 0;text-align:left;font:inherit;color:#e4dccb;width:100%}
.sel-box li button:hover{color:var(--gold-2)}
.rmap{display:grid;grid-template-columns:minmax(0,1.5fr) minmax(0,1fr);gap:0;margin-top:70px;border:1px solid var(--line)}
@media(max-width:980px){.rmap{grid-template-columns:1fr}}
.rmap .legend{max-height:none}
/* sheet */
#fiche{position:fixed;inset:0;z-index:190;visibility:hidden;pointer-events:none}
#fiche.on{visibility:visible;pointer-events:auto}
#fiche .f-scrim{position:absolute;inset:0;background:rgba(4,7,6,.6);backdrop-filter:blur(6px);-webkit-backdrop-filter:blur(6px);opacity:0;transition:opacity .5s}
#fiche.on .f-scrim{opacity:1}
.f-panel{position:absolute;top:0;right:0;bottom:0;width:min(680px,100%);background:var(--night);border-left:1px solid var(--line);overflow-y:auto;overscroll-behavior:contain;transform:translateX(100%);transition:transform .7s var(--ease)}
#fiche.on .f-panel{transform:none}
.f-panel>.x{position:sticky;top:18px;float:right;margin:18px 18px -70px 0;z-index:3;width:52px;height:52px;border:1px solid var(--line);border-radius:50%;background:rgba(8,12,10,.6);backdrop-filter:blur(8px)}
.f-panel>.x::before,.f-panel>.x::after{content:"";position:absolute;left:50%;top:50%;width:18px;height:1px;background:var(--ivory);transform:translate(-50%,-50%) rotate(45deg)}
.f-panel>.x::after{transform:translate(-50%,-50%) rotate(-45deg)}
.f-img{position:relative;aspect-ratio:16/10;overflow:hidden;background:#111}
.f-img img{width:100%;height:100%;object-fit:cover;transform:scale(1.06);transition:transform 1.6s var(--ease)}
#fiche.on .f-img img{transform:none}
.f-img::after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,transparent 55%,var(--night))}
.f-cap{position:absolute;left:28px;bottom:14px;right:28px;z-index:2;font-size:10.5px;color:rgba(242,236,223,.7);letter-spacing:.04em}
.f-cap a{text-decoration:underline;text-underline-offset:2px}
.f-body{padding:10px clamp(22px,4vw,44px) 60px}
.f-where{font-size:10.5px}
.f-body h3{font-weight:200;font-size:clamp(32px,4.2vw,50px);letter-spacing:-.045em;line-height:1.02;margin:16px 0 18px}
.f-meta{display:flex;flex-wrap:wrap;gap:8px;margin-bottom:26px}
.f-meta span{border:1px solid var(--line);border-radius:30px;padding:5px 12px;font-size:11px;color:#d8d1c0;letter-spacing:.04em}
.f-meta span.warn{border-color:rgba(206,17,38,.5);color:#f1b8bf}
.f-text p{font-size:15.5px;line-height:1.75;color:#dcd5c4}
.f-text p+p{margin-top:16px}
.f-text p:first-child::first-letter{font-size:3.1em;float:left;line-height:.9;margin:6px 10px 0 0;color:var(--gold-2);font-weight:200}
.f-story{margin-top:34px;padding:24px 26px;border-left:2px solid var(--gold);background:linear-gradient(90deg,rgba(201,165,92,.08),transparent)}
.f-story h4,.f-tipbox h4,.f-loc h4,.f-src h4{font-size:10.5px;letter-spacing:.24em;text-transform:uppercase;color:var(--gold);font-weight:500;margin-bottom:12px}
.f-story p{font-size:15px;line-height:1.75;color:#e6dfcf;font-style:italic}
.f-tipbox{margin-top:24px;border:1px solid var(--line);padding:20px 22px;font-size:14px;color:#d3ccbc}
.f-loc{margin-top:28px;display:grid;grid-template-columns:180px 1fr;gap:22px;align-items:center}
.f-loc svg{width:100%;height:auto;background:#0b161a;border:1px solid var(--line)}
.f-loc p{font-size:13px;color:var(--muted)}
.f-loc p b{color:var(--ivory);font-weight:500;display:block;font-size:15px;margin-bottom:4px}
.f-src{margin-top:28px;font-size:12px}
.f-src a{display:block;color:var(--muted);padding:3px 0;word-break:break-all}
.f-src a:hover{color:var(--gold-2)}
.f-nav{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-top:40px}
.f-nav button{border:1px solid var(--line);padding:16px;text-align:left;font:inherit;color:inherit;transition:border-color .3s}
.f-nav button:hover{border-color:var(--gold)}
.f-nav button small{display:block;font-size:10px;letter-spacing:.2em;text-transform:uppercase;color:var(--gold);margin-bottom:6px}
.f-nav button span{font-size:13.5px;display:block}
.f-nav button.nx{text-align:right}
@media(max-width:560px){.f-loc{grid-template-columns:1fr}}
"""
rep("\n@media (prefers-reduced-motion:reduce){", CSS + "\n@media (prefers-reduced-motion:reduce){")

# ---------------------------------------------------------------- national map section
MAP_HTML = '''    <div class="regions-nav stagger" id="rnav"></div>
    <div class="mapsec" id="carte">
      <div class="map-head rv">
        <div><span class="eyebrow">Carte interactive</span><h3 class="h-display h-m" style="margin-top:16px">La Guinée, <em class="gold">préfecture par préfecture</em></h3>
          <p class="muted small" style="margin-top:10px;max-width:620px">Survolez une préfecture pour la découvrir, cliquez pour zoomer et afficher ses sites. Les pastilles dorées ouvrent la fiche détaillée de chaque lieu.</p></div>
        <div class="map-ctl" id="gmap-reg" role="group" aria-label="Zoomer sur une région"></div>
      </div>
      <div class="map-grid rv">
        <div class="map-canvas" id="gmap-c">
          <button class="circ map-zoomout" id="gmap-out" aria-label="Revenir à la carte entière"><svg viewBox="0 0 24 24"><path d="M15 5l-7 7 7 7"/></svg></button>
          <svg id="gmap" viewBox="0 0 1000 755" role="img" aria-label="Carte de la Guinée par préfectures et régions naturelles"></svg>
          <div class="map-tip" id="gmap-tip"></div>
          <div class="map-scale" id="gmap-scale"><i></i><span>100 km</span></div>
          <svg class="map-north" viewBox="0 0 34 46" aria-hidden="true"><path d="M17 4l7 22-7-5-7 5z" fill="#c9a55c"/><text x="17" y="42" fill="#d8d1c0" font-size="11" text-anchor="middle" font-family="Helvetica Neue,Arial">N</text></svg>
        </div>
        <aside class="legend" id="gmap-legend" aria-label="Légende de la carte"></aside>
      </div>
      <div class="map-ctl rv" id="gmap-layers" role="group" aria-label="Calques" style="margin-top:16px"></div>
    </div>'''
rep('    <div class="regions-nav stagger" id="rnav"></div>', MAP_HTML)

# ---------------------------------------------------------------- site sheet markup
rep('<div id="sx" role="dialog"', '''<div id="fiche" role="dialog" aria-modal="true" aria-labelledby="fiche-t"><div class="f-scrim"></div><article class="f-panel" tabindex="-1"><button class="x" aria-label="Fermer la fiche"></button><div class="f-img"><img alt=""><div class="f-cap"></div></div><div class="f-body"><span class="eyebrow f-where"></span><h3 id="fiche-t"></h3><div class="f-meta"></div><div class="f-text"></div><div class="f-story"></div><div class="f-tipbox"></div><div class="f-loc"></div><div class="f-src"></div><nav class="f-nav" aria-label="Lieu précédent ou suivant"></nav></div></article></div>
<div id="sx" role="dialog"''')

# ---------------------------------------------------------------- region articles: clickable sites + regional map
rep('''$("#rlist").innerHTML=REGIONS.map(r=>`''', '''let SI=0;
$("#rlist").innerHTML=REGIONS.map(r=>`''')
rep('''<ul>${p[2].map(s=>`<li>${s}</li>`).join("")}</ul></div>`).join("")}</div>''',
    '''<ul>${p[2].map(s=>`<li><button class="sb" data-i="${SI++}">${s}</button></li>`).join("")}</ul></div>`).join("")}</div>
    <div class="rmap rv"><div class="map-canvas"><svg class="rsvg" data-r="${r.id}" viewBox="0 0 1000 755" role="img" aria-label="Carte de la région ${esc(r.name)}"></svg><div class="map-tip"></div><div class="map-scale"><i></i><span>50 km</span></div></div><aside class="legend rleg" data-r="${r.id}"></aside></div>''')

# ---------------------------------------------------------------- data markers
rep("const IMG=@@IMAGES@@;", "const IMG=@@IMAGES@@;\nconst GEO=@@GEO@@;\nconst SITEDOC=@@SITEDOC@@;")

# ---------------------------------------------------------------- JS
JS = r'''
/* --- v3: sites, sheets and maps --- */
const SITES=[];REGIONS.forEach(r=>r.prefs.forEach(p=>p[2].forEach(s=>SITES.push({i:SITES.length,s,pref:p[0],km:p[1],reg:r.id,regName:r.name}))));
SITES.forEach(x=>x.doc=SITEDOC[x.i]||null);
const PALIAS={Bossou:"Lola"},PKM={};REGIONS.forEach(r=>r.prefs.forEach(p=>{PKM[p[0]]=p[1]}));
const siteByName={};SITES.forEach(x=>siteByName[x.s]=x);
const PIN=GEO.sites.filter(g=>siteByName[g.s]).map(g=>({...g,site:siteByName[g.s]}));
const RCOL={basse:"#1d4a45",moyenne:"#45512b",haute:"#6b5023",forestiere:"#1d4527"};
const RLAB={};REGIONS.forEach(r=>RLAB[r.id]=r.name);
const sitesOfPref=n=>SITES.filter(x=>(PALIAS[x.pref]||x.pref)===n);
const prefGeo={};GEO.prefs.forEach(p=>prefGeo[p.n]=p);
const svgEl=(w,h,inner)=>`<svg viewBox="0 0 ${w} ${h}">${inner}</svg>`;
const LG={
 cap:svgEl(30,18,'<rect x="10" y="4" width="10" height="10" transform="rotate(45 15 9)" fill="#ce1126" stroke="#f2ecdf"/>'),
 town:svgEl(30,18,'<circle cx="15" cy="9" r="3.4" fill="#f2ecdf" stroke="#0b161a"/>'),
 pin:svgEl(30,18,'<circle cx="15" cy="9" r="8" fill="#c9a55c"/><text x="15" y="12.5" font-size="9" font-weight="700" text-anchor="middle" fill="#0b161a" font-family="Helvetica Neue,Arial">1</text>'),
 peak:svgEl(30,18,'<path d="M15 3l6 11H9z" fill="#c9a55c"/>'),
 riv1:svgEl(30,18,'<path d="M2 12c6-8 10 4 16-2s8-4 10-3" stroke="#5f9fbd" stroke-width="2" fill="none"/>'),
 riv2:svgEl(30,18,'<path d="M2 12c6-8 10 4 16-2s8-4 10-3" stroke="#5f9fbd" stroke-width="1" fill="none" opacity=".75"/>'),
 border:svgEl(30,18,'<path d="M2 9h26" stroke="#ead39a" stroke-width="2"/>'),
 reg:svgEl(30,18,'<path d="M2 9h26" stroke="rgba(234,211,154,.55)" stroke-width="1.2"/>'),
 pref:svgEl(30,18,'<path d="M2 9h26" stroke="rgba(242,236,223,.4)" stroke-width=".8" stroke-dasharray="2 2"/>'),
 neigh:svgEl(30,18,'<rect x="3" y="3" width="24" height="12" fill="#141b18" stroke="rgba(242,236,223,.25)"/>'),
 sea:svgEl(30,18,'<rect x="3" y="3" width="24" height="12" fill="#0b161a" stroke="rgba(140,191,210,.4)"/>')};
const legendSymbols=()=>`<h5>Symboles</h5>
 <div class="lg-row">${LG.cap}Conakry, capitale</div><div class="lg-row">${LG.town}Chef-lieu de préfecture</div>
 <div class="lg-row">${LG.pin}Site touristique localisé : cliquez pour ouvrir sa fiche</div><div class="lg-row">${LG.peak}Sommet et altitude</div>
 <div class="lg-row">${LG.riv1}Fleuve principal (Niger, Bafing, Gambie, Konkouré…)</div><div class="lg-row">${LG.riv2}Rivière, affluent</div>
 <div class="lg-row">${LG.border}Frontière nationale</div><div class="lg-row">${LG.reg}Limite de région naturelle</div><div class="lg-row">${LG.pref}Limite de préfecture</div>
 <div class="lg-row">${LG.neigh}Pays voisin</div><div class="lg-row">${LG.sea}Océan Atlantique</div>`;
const LGNOTE=`<p class="lg-note">Limites des 33 préfectures et de Conakry décrites par le guide 2023, antérieures à la réforme administrative de 2026. Seuls les sites dont le village ou le sommet est identifié avec certitude sont placés sur la carte ; les autres sont accessibles depuis leur préfecture.<br>Données : geoBoundaries (OCHA, PAM ; CC BY 3.0 IGO), © contributeurs OpenStreetMap (ODbL), Natural Earth.</p>`;

function mapInner(focus){
  let s=`<rect x="-1500" y="-1500" width="4000" height="4000" class="m-ocean"/>`;
  s+=GEO.neigh.map(n=>`<path d="${n.d}" class="m-neigh"/>`).join("");
  s+=Object.entries(GEO.regions).map(([k,r])=>`<path d="${r.d}" class="m-reg" data-r="${k}" fill="${focus&&focus!==k?"#18201c":RCOL[k]}"/>`).join("");
  s+=GEO.prefs.map(p=>`<path d="${p.d}" class="m-pref" data-p="${esc(p.n)}"/>`).join("");
  s+=Object.values(GEO.regions).map(r=>`<path d="${r.d}" class="m-regline"/>`).join("");
  s+=`<path d="${GEO.border}" class="m-border"/>`;
  s+=GEO.rivers.map(r=>`<path d="${r.d}" class="m-riv k${r.k}"/>`).join("");
  s+=`<g class="m-sym">`;
  s+=GEO.neigh.map(n=>`<g class="z" data-x="${n.lx}" data-y="${n.ly}"><text class="m-ctry">${n.n}</text></g>`).join("");
  s+=`<g class="z" data-x="40" data-y="640" data-a="-58"><text class="m-sea">OCÉAN ATLANTIQUE</text></g>`;
  s+=GEO.rivers.map(r=>`<g class="z m-rivg" data-x="${r.lx}" data-y="${r.ly}" data-a="${r.a}"><text class="m-rivl k${r.k}" dy="-4">${r.n}</text></g>`).join("");
  s+=GEO.peaks.map(p=>`<g class="z m-peak" data-x="${p.x}" data-y="${p.y}"><path d="M0 -6L5.5 4H-5.5Z"/><text x="8" y="4">${p.n} <tspan>${p.alt.toLocaleString("fr-FR")} m</tspan></text></g>`).join("");
  s+=GEO.towns.map(t=>`<g class="z m-town${t.cap?" cap":""}" data-x="${t.x}" data-y="${t.y}">${t.cap?'<rect x="-5" y="-5" width="10" height="10" transform="rotate(45)"/>':'<circle r="3.2"/>'}<text x="${t.cap?9:7}" y="4">${t.n}</text></g>`).join("");
  const pins=focus?PIN.filter(p=>p.site.reg===focus):PIN;
  s+=pins.map((p,i)=>`<g class="z m-pin" data-x="${p.x}" data-y="${p.y}" data-i="${p.site.i}" tabindex="0" role="button" aria-label="${esc(p.s)}"><circle r="8.5"/><text y="3.3">${i+1}</text></g>`).join("");
  return s+`</g>`;
}
const fitZ=(svg,v)=>{const r=svg.getBoundingClientRect();if(!r.width)return v[2]/1000;return 1/Math.min(r.width/v[2],r.height/v[3])};
function setView(svg,v){svg.setAttribute("viewBox",v.map(n=>n.toFixed(1)).join(" "));svg._v=v;const z=fitZ(svg,v);
  svg.querySelectorAll(".z").forEach(g=>g.setAttribute("transform",`translate(${g.dataset.x} ${g.dataset.y}) rotate(${g.dataset.a||0}) scale(${z.toFixed(3)})`));
  const sc=svg.parentElement.querySelector(".map-scale");if(sc){const km=sc.dataset.km||100;sc.querySelector("i").style.width=(GEO.km100*km/100/z).toFixed(1)+"px";sc.querySelector("span").textContent=km+" km"}}
function animView(svg,to,dur=1100){const from=svg._v.slice(),t0=performance.now();if(reduce){setView(svg,to);return}
  const step=t=>{const k=Math.min((t-t0)/dur,1),e=k<.5?4*k*k*k:1-Math.pow(-2*k+2,3)/2;setView(svg,from.map((f,i)=>f+(to[i]-f)*e));if(k<1)requestAnimationFrame(step)};requestAnimationFrame(step)}
const padView=(b,p=.1,asp=755/1000)=>{let [x0,y0,x1,y1]=b,w=x1-x0,h=y1-y0;const m=Math.max(w,h)*p;x0-=m;y0-=m;w+=2*m;h+=2*m;if(h/w<asp){const nh=w*asp;y0-=(nh-h)/2;h=nh}else{const nw=h/asp;x0-=(nw-w)/2;w=nw}return[x0,y0,w,h]};
function bindTips(svg,tip){
  svg.addEventListener("mousemove",e=>{const p=e.target.closest(".m-pref"),pin=e.target.closest(".m-pin");const host=svg.parentElement.getBoundingClientRect();
    if(!p&&!pin){tip.classList.remove("on");return}
    if(pin){const x=SITES[+pin.dataset.i];tip.innerHTML=`<b>${x.s}</b><span>${x.pref} · ${x.regName}</span><span style="color:var(--gold-2);margin-top:4px">Ouvrir la fiche →</span>`}
    else{const n=p.dataset.p,g=prefGeo[n],l=sitesOfPref(n);tip.innerHTML=`<b>${n}</b><span>${RLAB[g.r]}</span><span>${PKM[n]?PKM[n].toLocaleString("fr-FR")+" km de Conakry · ":""}${l.length?l.length+" site"+(l.length>1?"s":""):"Aucun site listé dans le guide"}</span>`}
    let x=e.clientX-host.left+16,y=e.clientY-host.top+16;if(x>host.width-220)x-=240;tip.style.left=x+"px";tip.style.top=y+"px";tip.classList.add("on")});
  svg.addEventListener("mouseleave",()=>tip.classList.remove("on"));
  svg.addEventListener("click",e=>{const pin=e.target.closest(".m-pin");if(pin)openSite(+pin.dataset.i)});
  svg.addEventListener("keydown",e=>{const pin=e.target.closest(".m-pin");if(pin&&(e.key==="Enter"||e.key===" ")){e.preventDefault();openSite(+pin.dataset.i)}});
}
/* national map */
const gsvg=$("#gmap"),gcan=$("#gmap-c"),gleg=$("#gmap-legend"),FULL=[0,0,GEO.W,GEO.H];
gsvg.innerHTML=mapInner(null);setView(gsvg,FULL);bindTips(gsvg,$("#gmap-tip"));
const pinList=(pins)=>`<ol class="lg-sites">${pins.map((p,i)=>`<li><button data-i="${p.site.i}"><b>${i+1}</b><span>${p.s}</span></button></li>`).join("")}</ol>`;
const regLegend=()=>REGIONS.map(r=>{const n=SITES.filter(x=>x.reg===r.id).length,np=GEO.prefs.filter(p=>p.r===r.id).length;return `<button class="lg-reg" data-r="${r.id}"><i style="background:${RCOL[r.id]}"></i><b>${r.name}</b><small>${np} préf. · ${n} sites</small></button>`}).join("");
let gsel=null;
function gLegend(){gleg.innerHTML=(gsel?selBox(gsel):"")+`<h5>Régions naturelles</h5>${regLegend()}`+legendSymbols()+`<h5>Sites localisés</h5>${pinList(PIN)}`+LGNOTE}
function selBox(n){const l=sitesOfPref(n),g=prefGeo[n];return `<div class="sel-box"><span class="eyebrow" style="font-size:9.5px">${RLAB[g.r]}</span><h6>${n}</h6><p>${PKM[n]?PKM[n].toLocaleString("fr-FR")+" km de Conakry":n==="Conakry"?"Capitale":""}${l.length?" · "+l.length+" sites":""}</p>${l.length?`<ul>${l.map(x=>`<li><button data-i="${x.i}">${x.s} →</button></li>`).join("")}</ul>`:`<p>Aucun site n'est listé pour cette préfecture dans le guide 2023.</p>`}</div>`}
gLegend();
$("#gmap-reg").innerHTML=`<button class="on" data-r="">Tout le pays</button>`+REGIONS.map(r=>`<button data-r="${r.id}"><i style="background:${RCOL[r.id]}"></i>${r.name}</button>`).join("");
const zoomTo=(v,btn)=>{animView(gsvg,v);$("#gmap-out").classList.toggle("on",v!==FULL);$$("#gmap-reg button").forEach(b=>b.classList.toggle("on",b===btn))};
const zoomRegion=id=>{gsel=null;gsvg.querySelectorAll(".m-pref.sel").forEach(p=>p.classList.remove("sel"));gLegend();zoomTo(id?padView(GEO.regions[id].b,.06):FULL,$(`#gmap-reg button[data-r="${id}"]`))};
$("#gmap-reg").addEventListener("click",e=>{const b=e.target.closest("button");if(b)zoomRegion(b.dataset.r)});
$("#gmap-out").addEventListener("click",()=>zoomRegion(""));
gsvg.addEventListener("click",e=>{const p=e.target.closest(".m-pref");if(!p||e.target.closest(".m-pin"))return;const n=p.dataset.p;gsel=n;gsvg.querySelectorAll(".m-pref").forEach(x=>x.classList.toggle("sel",x===p));gLegend();zoomTo(padView(prefGeo[n].b,.35),null);gleg.scrollTop=0});
gleg.addEventListener("click",e=>{const b=e.target.closest("button");if(!b)return;if(b.dataset.i)openSite(+b.dataset.i);else if(b.dataset.r)zoomRegion(b.dataset.r)});
const LAYERS=[["no-pin","Sites"],["no-riv","Fleuves"],["no-peak","Sommets"],["no-town","Villes"]];
$("#gmap-layers").innerHTML=LAYERS.map(l=>`<button class="on" data-l="${l[0]}" aria-pressed="true">${l[1]}</button>`).join("");
$("#gmap-layers").addEventListener("click",e=>{const b=e.target.closest("button");if(!b)return;const on=!b.classList.contains("on");b.classList.toggle("on",on);b.setAttribute("aria-pressed",on);gcan.classList.toggle(b.dataset.l,!on)});
/* regional maps */
$$(".rsvg").forEach(svg=>{const id=svg.dataset.r,v=padView(GEO.regions[id].b,.05);svg.innerHTML=mapInner(id);svg.parentElement.querySelector(".map-scale").dataset.km=50;setView(svg,v);bindTips(svg,svg.parentElement.querySelector(".map-tip"));
  const leg=svg.closest(".rmap").querySelector(".rleg"),pins=PIN.filter(p=>p.site.reg===id),prefs=GEO.prefs.filter(p=>p.r===id).map(p=>p.n).sort((a,b)=>a.localeCompare(b,"fr"));
  leg.innerHTML=`<h5>Sites localisés</h5>${pins.length?pinList(pins):'<p class="muted small">Aucun site localisé précisément.</p>'}<h5>Préfectures</h5><div class="chips">${prefs.map(n=>sitesOfPref(n).length?`<button class="chip" data-p="${esc(n)}">${n} · ${sitesOfPref(n).length}</button>`:`<span class="chip" style="opacity:.45">${n}</span>`).join("")}</div>`+legendSymbols()+LGNOTE;
  leg.addEventListener("click",e=>{const b=e.target.closest("button");if(!b)return;if(b.dataset.i)openSite(+b.dataset.i);else if(b.dataset.p){const card=[...$$(".pref")].find(c=>c.querySelector("h4").firstChild.textContent.trim()===b.dataset.p||(b.dataset.p==="Lola"&&c.querySelector("h4").firstChild.textContent.trim()==="Lola"));if(card){card.scrollIntoView({behavior:reduce?"auto":"smooth",block:"center"});card.classList.add("flash");setTimeout(()=>card.classList.remove("flash"),2400)}}});
  svg.addEventListener("click",e=>{const p=e.target.closest(".m-pref");if(!p||e.target.closest(".m-pin"))return;leg.querySelector(`.chip[data-p="${CSS.escape(p.dataset.p)}"]`)?.click()})});
let rz;addEventListener("resize",()=>{clearTimeout(rz);rz=setTimeout(()=>{[gsvg,...$$(".rsvg")].forEach(s=>s._v&&setView(s,s._v))},150)});
const refit=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){const s=e.target;s._v&&setView(s,s._v);refit.unobserve(s)}}));[gsvg,...$$(".rsvg")].forEach(s=>refit.observe(s));

/* site sheet */
const fiche=$("#fiche"),fp=$("#fiche .f-panel");let fcur=-1,fLast=null;
const host=u=>{try{return new URL(u).hostname.replace(/^www\./,"")}catch(e){return u}};
function locator(x){const n=PALIAS[x.pref]||x.pref,g=prefGeo[n],pin=PIN.find(p=>p.site.i===x.i);
  return `<svg viewBox="0 0 ${GEO.W} ${GEO.H}" aria-hidden="true">${Object.entries(GEO.regions).map(([k,r])=>`<path d="${r.d}" fill="${k===x.reg?RCOL[k]:"#18201c"}" stroke="rgba(234,211,154,.4)" stroke-width="1" vector-effect="non-scaling-stroke"/>`).join("")}${g?`<path d="${g.d}" fill="rgba(234,211,154,.55)" stroke="#ead39a" stroke-width="1.5" vector-effect="non-scaling-stroke"/>`:""}<path d="${GEO.border}" fill="none" stroke="#ead39a" stroke-width="1.5" vector-effect="non-scaling-stroke"/>${pin?`<circle cx="${pin.x}" cy="${pin.y}" r="16" fill="#ce1126" stroke="#f2ecdf" stroke-width="4"/>`:""}</svg>`}
function openSite(i){const x=SITES[i];if(!x)return;fcur=i;const d=x.doc||{};if(!fiche.classList.contains("on"))fLast=document.activeElement;
  const im=$("#fiche .f-img img"),k=d.img&&IMG[d.img]?d.img:(REGIONS.find(r=>r.id===x.reg)||{}).img;im.src=IMG[k]||"";im.alt=d.real?x.s:"Illustration : "+(d.cap||x.regName);
  $("#fiche .f-cap").innerHTML=d.real?`Photo : ${d.credit||""}`:`Image d'illustration${d.cap?" : "+esc(d.cap):""}`;
  $("#fiche .f-where").textContent=`${x.regName} · Préfecture de ${x.pref}`;
  $("#fiche-t").textContent=x.s;
  $("#fiche .f-meta").innerHTML=`<span>${x.km.toLocaleString("fr-FR")} km de Conakry</span><span>${SITES.filter(y=>y.pref===x.pref).length} sites dans la préfecture</span>${d.f==="faible"?'<span class="warn">Peu documenté : à confirmer sur place</span>':""}`;
  $("#fiche .f-text").innerHTML=(d.p&&d.p.length?d.p:["La fiche de ce lieu est en cours de rédaction."]).map(t=>`<p>${esc(t)}</p>`).join("");
  const st=$("#fiche .f-story");st.style.display=d.r?"":"none";st.innerHTML=d.r?`<h4>Récits et traditions</h4><p>${esc(d.r)}</p>`:"";
  const tp=$("#fiche .f-tipbox");tp.style.display=d.c?"":"none";tp.innerHTML=d.c?`<h4>Conseil de visite</h4>${esc(d.c)}`:"";
  $("#fiche .f-loc").innerHTML=`${locator(x)}<div><h4>Situer</h4><p><b>Préfecture de ${x.pref}</b>${x.regName}${PIN.some(p=>p.site.i===x.i)?" · lieu localisé (point rouge)":" · emplacement précis non cartographié"}</p></div>`;
  const src=(d.src||[]).filter(u=>/^https?:\/\//.test(u)).slice(0,5);$("#fiche .f-src").innerHTML=src.length?`<h4>Pour en savoir plus</h4>${src.map(u=>`<a href="${esc(u)}" target="_blank" rel="noopener">${esc(host(u))}</a>`).join("")}`:"";
  const sameReg=SITES.filter(y=>y.reg===x.reg),j=sameReg.indexOf(x),pv=sameReg[(j-1+sameReg.length)%sameReg.length],nx=sameReg[(j+1)%sameReg.length];
  $("#fiche .f-nav").innerHTML=`<button class="pv" data-i="${pv.i}"><small>← Précédent</small><span>${pv.s}</span></button><button class="nx" data-i="${nx.i}"><small>Suivant →</small><span>${nx.s}</span></button>`;
  fiche.classList.add("on");document.body.style.overflow="hidden";fp.scrollTop=0;fp.focus({preventScroll:true});history.replaceState(null,"","#lieu-"+i)}
function closeSite(){if(!fiche.classList.contains("on"))return;fiche.classList.remove("on");document.body.style.overflow="";history.replaceState(null,"",location.pathname+location.search);fLast&&fLast.focus&&fLast.focus({preventScroll:true})}
$("#fiche .x").addEventListener("click",closeSite);$("#fiche .f-scrim").addEventListener("click",closeSite);
$("#fiche .f-nav").addEventListener("click",e=>{const b=e.target.closest("button");if(b)openSite(+b.dataset.i)});
fiche.addEventListener("keydown",e=>{if(e.key==="Escape"){e.stopPropagation();closeSite()}if(e.key==="ArrowRight"&&e.target===fp)openSite(+$("#fiche .f-nav .nx").dataset.i);if(e.key==="ArrowLeft"&&e.target===fp)openSite(+$("#fiche .f-nav .pv").dataset.i);
  if(e.key==="Tab"){const f=[...fp.querySelectorAll("button,a[href]")];if(!f.length)return;if(e.shiftKey&&document.activeElement===f[0]){e.preventDefault();f[f.length-1].focus()}else if(!e.shiftKey&&document.activeElement===f[f.length-1]){e.preventDefault();f[0].focus()}}});
document.addEventListener("click",e=>{const b=e.target.closest(".sb");if(b)openSite(+b.dataset.i)});
PIN.forEach((p,i)=>{const b=$(`.sb[data-i="${p.site.i}"]`);if(b)b.insertAdjacentHTML("beforeend",`<span class="pin-no" title="Localisé sur la carte">◉</span>`)});
const mh=location.hash.match(/^#lieu-(\d+)$/);if(mh)setTimeout(()=>openSite(+mh[1]),1200);
'''
rep("\n/* static data-src images */", JS + "\n/* static data-src images */")

# search: open sheets, index sheet text
rep('''$$(".pref").forEach(p=>{const h=p.querySelector("h4").childNodes[0].textContent.trim(),reg=p.closest(".region")?.querySelector("h2")?.textContent||"";add(h,"Préfecture · "+reg,p);p.querySelectorAll("li").forEach(li=>add(li.textContent,h+" · "+reg,li))});''',
    '''$$(".pref").forEach(p=>{const h=p.querySelector("h4").childNodes[0].textContent.trim(),reg=p.closest(".region")?.querySelector("h2")?.textContent||"";add(h,"Préfecture · "+reg,p);p.querySelectorAll("li").forEach(li=>{const b=li.querySelector(".sb"),x=b?SITES[+b.dataset.i]:null;add(b?x.s:li.textContent,h+" · "+reg,li);if(x&&x.doc){const o=out[out.length-1];if(o&&o.el===li)o.n+=" "+norm([...(x.doc.p||[]),x.doc.r||""].join(" "))}})});''')
rep('''const el=INDEX[+a.dataset.i].el;closeSx();''', '''const el=INDEX[+a.dataset.i].el;closeSx();const sb=el.querySelector&&el.querySelector(".sb");if(sb){openSite(+sb.dataset.i);return}''')
rep('''.sort((a,b)=>norm(a.t).indexOf(q)-norm(b.t).indexOf(q))''', '''.sort((a,b)=>{const ia=norm(a.t).indexOf(q),ib=norm(b.t).indexOf(q);return (ia<0?999:ia)-(ib<0?999:ib)})''')
rep('''sxr.innerHTML=hits.map((h,i)=>`<li><a href="#" data-i="${INDEX.indexOf(h)}"><span>${hl(h.t,q)}</span><small>${esc(h.s)}</small></a></li>`).join("")''',
    '''sxr.innerHTML=hits.map((h,i)=>`<li><a href="#" data-i="${INDEX.indexOf(h)}"><span>${hl(h.t,q)}${norm(h.t+" "+h.s).includes(q)?"":' <em style="color:var(--muted);font-size:12px">(dans la fiche)</em>'}</span><small>${esc(h.s)}</small></a></li>`).join("")''')

P.write_text(t, encoding="utf-8")
print("patched OK")
