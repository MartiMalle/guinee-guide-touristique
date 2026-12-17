"""v5: legends in fiches, practical guide, hotel directory, embassies 2026, enriched lexicons."""
import pathlib
P = pathlib.Path(__file__).with_name('template.html')
t = P.read_text(encoding='utf-8')

def rep(old, new, count=1):
    global t
    n = t.count(old)
    if n != count:
        raise SystemExit(f'anchor found {n}x: {old[:70]!r}')
    t = t.replace(old, new)

CSS = r'''
.f-legs{margin-top:26px;display:grid;gap:18px}
.f-legs>h4{font-size:10.5px;letter-spacing:.24em;text-transform:uppercase;color:var(--gold);font-weight:500}
.lg-el{padding:20px 22px;border:1px solid var(--line);background:linear-gradient(135deg,rgba(201,165,92,.07),transparent 60%)}
.lg-el .ty{display:inline-block;font-size:9.5px;letter-spacing:.22em;text-transform:uppercase;color:var(--ink);background:var(--gold);padding:3px 8px;margin-bottom:10px}
.lg-el .ty.legende,.lg-el .ty.tradition_orale{background:#d9b97a}.lg-el .ty.histoire{background:#9fb8a8}.lg-el .ty.fait_marquant{background:#e0a47a}.lg-el .ty.anecdote{background:#b9a7d0}
.lg-el b{display:block;font-family:var(--serif);font-size:19px;font-weight:500;color:var(--ivory);line-height:1.25;margin-bottom:6px}
.lg-el p{font-size:14.5px;line-height:1.7;color:#d8d1c1}
.ig{margin-bottom:46px}.ig>h3{font-family:var(--serif);font-size:28px;font-weight:400;color:var(--ivory);margin-bottom:18px}
.ig .acc-b dl{display:grid;grid-template-columns:minmax(140px,220px) 1fr;gap:10px 22px;font-size:14px;line-height:1.6}
.ig dt{color:var(--gold-2);font-weight:500}.ig dd{color:#d3ccbc}
.srcs{margin-top:14px;font-size:11.5px;color:var(--muted)}.srcs a{color:var(--muted);text-decoration:underline;text-underline-offset:3px;margin-right:10px}
.dir .ty{display:block;font-size:10px;letter-spacing:.2em;text-transform:uppercase;color:var(--gold);margin-bottom:8px}
.dir .ml{display:block;margin-top:4px;word-break:break-all}.dir .ml a{color:#cfc6b2;text-decoration:underline;text-underline-offset:3px}
.dir .nt{display:block;margin-top:8px;font-size:11.5px;color:var(--muted);font-style:italic}
.dir-h{font-size:10.5px;letter-spacing:.28em;text-transform:uppercase;color:var(--gold);margin:46px 0 16px}
.hot-f{display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin-bottom:26px}.hot-f .dir-search{margin:0}
.hot-f select{background:transparent;color:var(--ivory);border:1px solid var(--line);font:inherit;font-size:13px;padding:10px 12px}
.hot-f select option{background:#0b120f}
.lex-meta{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:1px;background:var(--line);border:1px solid var(--line);margin-bottom:34px}
.lex-meta>div{background:var(--ink);padding:18px 20px;font-size:13px;line-height:1.6;color:#cfc8b8}
.lex-meta h6{font-size:10px;letter-spacing:.24em;text-transform:uppercase;color:var(--gold);margin-bottom:8px;font-weight:500}
.lex dd small{display:block;font-size:11px;color:var(--muted);font-style:italic;line-height:1.4;margin-top:2px}
.lex-empty{padding:26px;border:1px dashed var(--line);color:#cfc8b8;font-size:14px;line-height:1.7}
'''
rep('.lex{display:grid;', CSS.strip() + '\n.lex{display:grid;')

# ---- data marker
rep('const SITEDOC=@@SITEDOC@@;', 'const SITEDOC=@@SITEDOC@@;\nconst INFO=@@INFO@@;')

# ---- fiche: legends block
rep('<div class="f-story"></div>', '<div class="f-story"></div><div class="f-legs"></div>')
rep('''  const tp=$("#fiche .f-tipbox");''', '''  const LG=INFO.leg[x.i],TYL={legende:"Légende",tradition_orale:"Tradition orale",histoire:"Histoire",fait_marquant:"Fait marquant",anecdote:"Anecdote"};
  const lgs=$("#fiche .f-legs");lgs.style.display=LG?"":"none";lgs.innerHTML=LG?`<h4>Légendes, histoire et faits marquants</h4>${LG.e.map(e=>`<div class="lg-el"><span class="ty ${e[0]}">${TYL[e[0]]||e[0]}</span><b>${esc(e[1])}</b><p>${esc(e[2])}</p></div>`).join("")}`:"";
  const tp=$("#fiche .f-tipbox");''')
rep('''const src=(d.src||[]).filter(u=>/^https?:\\/\\//.test(u)).slice(0,5);''',
    '''const src=[...new Set([...(d.src||[]),...(LG?LG.s:[])])].filter(u=>/^https?:\\/\\//.test(u)).slice(0,8);''')

# ---- new tabs + panes
rep('<button class="tab" data-pane="p-emb">Ambassades</button>',
    '<button class="tab" data-pane="p-guide">Guide pratique 2026</button>\n      <button class="tab" data-pane="p-hot">Hébergement</button>\n      <button class="tab" data-pane="p-emb">Ambassades</button>')
rep('''    <div class="pane" id="p-emb">
      <input class="dir-search" id="embq" type="search" placeholder="Rechercher un pays…" aria-label="Rechercher une ambassade">
      <div class="dir" id="embassies"></div>
    </div>''', '''    <div class="pane" id="p-guide">
      <p class="lead" style="max-width:760px;margin-bottom:40px">Tout ce qu'il faut savoir avant et pendant le voyage, vérifié en décembre 2026 auprès de sources officielles et de la presse. Règles et montants évoluent : revérifiez-les juste avant le départ.</p>
      <div id="guide"></div>
    </div>

    <div class="pane" id="p-hot">
      <p class="lead" style="max-width:760px;margin-bottom:30px">Annuaire neutre des hôtels, résidences, auberges et campements recensés en 2026, classés par région et par ville. Ni avis, ni tarifs, ni classement : appelez avant de vous déplacer, l'offre évolue vite.</p>
      <div class="hot-f"><input class="dir-search" id="hotq" type="search" placeholder="Ville, quartier ou nom…" aria-label="Rechercher un hébergement"><select id="hotr" aria-label="Région"><option value="">Toutes les régions</option></select><select id="hotg" aria-label="Gamme"><option value="">Toutes gammes</option><option>haut de gamme</option><option>intermédiaire</option><option>économique</option></select></div>
      <div id="hotels"></div>
      <p class="small muted" style="margin-top:22px">Liste non exhaustive, établie à partir de sources publiques. La mention d'un établissement ne vaut ni recommandation ni partenariat.</p>
    </div>

    <div class="pane" id="p-emb">
      <input class="dir-search" id="embq" type="search" placeholder="Rechercher un pays ou une organisation…" aria-label="Rechercher une ambassade">
      <div id="embassies"></div>
      <p class="small muted" style="margin-top:22px">Coordonnées vérifiées en décembre 2026 quand une source officielle les publie, sinon reprises du guide ONT 2023. Les numéros changent souvent : confirmez sur le site officiel du pays concerné.</p>
    </div>''')
rep('<p class="small muted" style="margin-top:30px">Lexique établi avec l\'Institut de recherche linguistique appliquée (IRLA) · 628 62 78 78 · 660 11 77 78 · info@irla.gouv.gn</p>',
    '<p class="small muted" style="margin-top:30px">Soussou, malinké et peul : premières rubriques établies avec l\'Institut de recherche linguistique appliquée (IRLA) · 628 62 78 78 · 660 11 77 78 · info@irla.gouv.gn. Les rubriques suivantes et les autres langues s\'appuient sur les dictionnaires et manuels cités pour chaque langue. L\'orthographe varie selon les régions et les auteurs.</p>')
rep('<div class="lex-tabs" id="lextabs"></div>', '<div class="lex-tabs" id="lextabs"></div>\n      <div id="lexmeta"></div>')

# ---- JS: embassies, guide, hotels, lexicons
rep('''$("#embassies").innerHTML=dir(EMBASSIES);
$("#embq").addEventListener("input",e=>{const q=e.target.value.trim().toLowerCase();$$("#embassies>div").forEach(d=>d.style.display=d.dataset.k.includes(q)?"":"none")});''',
'''const EGR={amb:"Ambassades",org:"Organisations internationales et délégations",cons:"Consulats",nr:"Accréditées depuis l'étranger"};
const lk=u=>u?`<span class="ml"><a href="${esc(/^https?:/.test(u)?u:"https://"+u)}" target="_blank" rel="noopener">${esc(host(/^https?:/.test(u)?u:"https://"+u))}</a></span>`:"";
$("#embassies").innerHTML=Object.keys(EGR).map(g=>{const L=INFO.emb.filter(e=>e[2]===g);return L.length?`<div class="dir-h">${EGR[g]} · ${L.length}</div><div class="dir">${L.map(e=>`<div data-k="${esc(norm(e[0]+" "+e[3]))}"><span class="ty">${esc(e[1])}</span><b>${esc(e[0])}</b>${esc(e[3])}${e[4]?`<br><span class="tel">${esc(e[4])}</span>`:""}${e[5]?`<span class="ml">${esc(e[5])}</span>`:""}${lk(e[6])}${e[7]?`<span class="nt">${esc(e[7])}</span>`:""}</div>`).join("")}</div>`:""}).join("");
$("#embq").addEventListener("input",e=>{const q=norm(e.target.value.trim());$$("#embassies .dir>div").forEach(d=>d.style.display=d.dataset.k.includes(q)?"":"none")});
const srcl=a=>a&&a.length?`<div class="srcs">Sources : ${a.map(s=>{const[h,u]=s.split("|");return`<a href="${esc(u)}" target="_blank" rel="noopener">${esc(h)}</a>`}).join("")}</div>`:"";
$("#guide").innerHTML=INFO.inf.map(([t,rs])=>`<div class="ig"><h3>${esc(t)}</h3>${rs.map((r,i)=>`<details class="acc"${i?"":" open"}><summary>${esc(r[0])}<span class="pm"></span></summary><div class="acc-b"><dl>${r[1].map(p=>`<dt>${esc(p[0])}</dt><dd>${esc(p[1])}</dd>`).join("")}</dl>${srcl(r[2])}</div></details>`).join("")}</div>`).join("");
const HREG=[...new Set(INFO.hot.map(h=>h[0]))];$("#hotr").insertAdjacentHTML("beforeend",HREG.map(r=>`<option>${r}</option>`).join(""));
function showHot(){const q=norm($("#hotq").value.trim()),rg=$("#hotr").value,gm=$("#hotg").value;
  const L=INFO.hot.filter(h=>(!rg||h[0]===rg)&&(!gm||h[5]===gm)&&(!q||norm(h.slice(1,4).join(" ")).includes(q)));
  const by={};L.forEach(h=>{(by[h[0]+" · "+h[1]]=by[h[0]+" · "+h[1]]||[]).push(h)});
  $("#hotels").innerHTML=Object.entries(by).map(([k,hs])=>`<div class="dir-h">${esc(k)} · ${hs.length}</div><div class="dir">${hs.map(h=>`<div><span class="ty">${esc(h[4])}${h[5]&&h[5]!=="non précisé"?" · "+esc(h[5]):""}</span><b>${esc(h[2])}</b>${esc(h[3]||h[1])}${h[6]?`<br><span class="tel">${esc(h[6])}</span>`:""}${h[7]?`<span class="nt">${esc(h[7])}</span>`:""}</div>`).join("")}</div>`).join("")||'<p class="muted">Aucun établissement ne correspond.</p>'}
["input","change"].forEach(ev=>["#hotq","#hotr","#hotg"].forEach(s=>$(s).addEventListener(ev,showHot)));showHot();''')

rep('const langs=Object.keys(LEX);', '''Object.entries(INFO.lex).forEach(([l,v])=>{const base=LEX[l]||[],seen=new Set(base.flatMap(g=>g[1].map(p=>norm(p[0]))));
  const extra=v.g.map(g=>[g[0],g[1].filter(p=>!seen.has(norm(p[0])))]).filter(g=>g[1].length);LEX[l]=[...base,...extra]});
const langs=Object.keys(LEX);''')
rep('''const showLex=l=>{$("#lex").innerHTML=LEX[l].map(g=>`<div><h5>${g[0]}</h5><dl>${g[1].map(p=>`<dt>${p[0]}</dt><dd>${p[1]}</dd>`).join("")}</dl></div>`).join("");''',
'''const showLex=l=>{const M=(INFO.lex[l]||{}).m,S=(INFO.lex[l]||{}).s;
  $("#lexmeta").innerHTML=M?`<div class="lex-meta">${[["Autres noms",M.autres],["Où la parle-t-on ?",M.aire],["Locuteurs",M.loc],["Écriture",M.ecr],["Prononciation",M.pron]].filter(r=>r[1]).map(r=>`<div><h6>${r[0]}</h6>${esc(r[1])}</div>`).join("")}</div>`:"";
  $("#lex").innerHTML=LEX[l].length?LEX[l].map(g=>`<div><h5>${g[0]}</h5><dl>${g[1].map(p=>`<dt>${p[0]}</dt><dd>${p[1]}${p[2]?`<small>${esc(p[2])}</small>`:""}</dd>`).join("")}</dl></div>`).join("")+(S&&S.length?`<div style="grid-column:1/-1">${srcl(S)}</div>`:""):`<div class="lex-empty" style="grid-column:1/-1">Les ressources publiques fiables pour cette langue sont encore rares : nous préférons ne publier aucun mot plutôt que des formes non vérifiées. Pour apprendre les salutations, adressez-vous à l'IRLA ou aux enseignants locaux.${srcl(S)}</div>`;''')

# ---- Séjourner: link to the directory
rep('<div class="ph rv-img" style="aspect-ratio:4/5;margin-top:40px" data-zoom data-cap="Fierté guinéenne">',
    '<a href="#pratique" class="gold" data-open-pane="p-hot" style="display:inline-block;margin-top:18px;letter-spacing:.18em;text-transform:uppercase;font-size:11px;border-bottom:1px solid var(--gold);padding-bottom:4px">Annuaire de l\'hébergement par ville →</a>\n        <div class="ph rv-img" style="aspect-ratio:4/5;margin-top:40px" data-zoom data-cap="Fierté guinéenne">')
rep('''$$("#ptabs .tab").forEach(b=>b.addEventListener("click",''', '''document.addEventListener("click",e=>{const a=e.target.closest("[data-open-pane]");if(a)$(`#ptabs .tab[data-pane="${a.dataset.openPane}"]`)?.click()});
$$("#ptabs .tab").forEach(b=>b.addEventListener("click",''')
rep('<li><a href="#pratique">Ambassades</a></li><li><a href="#pratique">Lexique</a></li>',
    '<li><a href="#pratique" data-open-pane="p-emb">Ambassades</a></li><li><a href="#pratique" data-open-pane="p-hot">Hébergement</a></li><li><a href="#pratique" data-open-pane="p-lex">Lexiques</a></li>')
P.write_text(t, encoding='utf-8')
print('v5 ok')
