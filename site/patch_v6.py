"""v6: compressed data (gzip+base64), city plans (Grand Conakry with Dubréka and Coyah + 7 regional capitals), buildings, label contrast."""
import pathlib, re
P = pathlib.Path(__file__).with_name('template.html')
t = P.read_text(encoding='utf-8')

def rep(old, new, count=1):
    global t
    n = t.count(old)
    if n != count:
        raise SystemExit(f'anchor found {n}x: {old[:80]!r}')
    t = t.replace(old, new)

# 1. city map block
a = t.index('/* ===== Conakry street map (canvas) ===== */')
b = t.index('})();', t.index('new IntersectionObserver((es,o)=>{if(es.some(e=>e.isIntersecting)){o.disconnect();setTimeout(build,30)}}', a)) + len('})();')
t = t[:a] + pathlib.Path(__file__).with_name('citymap.js').read_text(encoding='utf-8').rstrip() + t[b:]

# 2. data script: compressed blobs
rep('const GEO=@@GEO@@;\n', 'let GEO=null;\n')
rep('const CKY=@@CKY@@;\n', 'const PK=@@PK@@;\nconst unz=async b=>{const s=atob(b),u=new Uint8Array(s.length);for(let i=0;i<s.length;i++)u[i]=s.charCodeAt(i);return new Response(new Blob([u]).stream().pipeThrough(new DecompressionStream("gzip"))).arrayBuffer()};\n')
rep('/* ================= APP ================= */\n(()=>{', '/* ================= APP ================= */\n(async()=>{\ntry{GEO=JSON.parse(new TextDecoder().decode(await unz(PK.geo)))}catch(err){document.body.classList.remove("loading");document.body.insertAdjacentHTML("afterbegin",\'<p style="position:fixed;z-index:99;top:0;left:0;right:0;padding:14px;background:#ce1126;color:#fff;text-align:center">Votre navigateur est trop ancien pour afficher les cartes : mettez-le à jour.</p>\')}')

# 3. global search index
a = t.index('  if(CKY&&CKY.quartiers){const ck=$("#cky");')
b = t.index('out.forEach(o=>{if(o.el===ck)o.cky=o.t})}', a) + len('out.forEach(o=>{if(o.el===ck)o.cky=o.t})}')
t = t[:a] + '  if(PK.idx){const ck=$("#cky"),M=new Map();PK.idx.forEach(r=>{add(r[0],r[1],ck);M.set(r[0]+"|"+r[1],r[2])});out.forEach(o=>{if(o.el===ck){o.cky=o.t;o.city=M.get(o.t+"|"+o.s)||"conakry"}})}' + t[b:]
rep('''if(hit.cky){el.scrollIntoView({behavior:reduce?"auto":"smooth",block:"center"});let n=0;const go=()=>{const inp=$("#cky-leg input");if(inp){inp.value=hit.cky;inp.dispatchEvent(new Event("change"))}else if(n++<40)setTimeout(go,150)};setTimeout(go,reduce?50:700);return}''',
    '''if(hit.cky){el.scrollIntoView({behavior:reduce?"auto":"smooth",block:"center"});setTimeout(()=>window.cityFind&&window.cityFind(hit.city,hit.cky),reduce?50:700);return}''')

# 4. section markup
rep('''<div><span class="idx rv">Plan détaillé de la capitale</span><h2 class="h-display h-l rv">Conakry,<br><em class="gold">rue par rue</em></h2></div>
      <p class="lead rv">De la presqu'île de Kaloum aux îles de Loos : les communes, chaque quartier, toutes les voies cartographiées, la mangrove, les plages et les grands lieux publics. Zoomez jusqu'au nom des rues.</p>''',
'''<div><span class="idx rv">Plans des villes</span><h2 class="h-display h-l rv">Les villes,<br><em class="gold">rue par rue</em></h2></div>
      <p class="lead rv">Le Grand Conakry, de Kaloum et des îles de Loos jusqu'à Dubréka et Coyah, puis les sept capitales régionales : quartiers, chaque voie et son revêtement, les maisons et bâtiments, carrefours, marchés, pharmacies, écoles, centres de santé et lieux de culte. Zoomez jusqu'au nom des rues.</p>''')
rep('<div class="cky-grid rv">', '<div class="map-ctl cky-tabs rv" id="cky-city" role="tablist" aria-label="Choisir une ville"></div>\n    <div class="cky-grid rv">')
rep('aria-label="Plan interactif de Conakry"', 'aria-label="Plan interactif de la ville"')
rep('aria-label="Légende du plan de Conakry"', 'aria-label="Légende du plan"')
rep('.lg-dot{width:12px;', '''.cky-tabs{margin-top:8px;flex-wrap:wrap}
.lg-title{font-family:var(--serif);font-size:24px;font-weight:400;color:var(--ivory);margin-bottom:8px}
.lg-ic{display:inline-grid;place-items:center;width:16px;height:16px;font:700 9px/1 "Helvetica Neue",Arial,sans-serif;color:#0b161a;font-style:normal}
.lg-dot{width:12px;''')

# 5. regional legends: links to the city plans of the region
rep('''leg.innerHTML=(id==="basse"?`<a href="#conakry" class="btn-line" style="column-span:all;display:inline-block;margin-bottom:18px;color:var(--gold);letter-spacing:.18em;text-transform:uppercase;font-size:11px;border-bottom:1px solid var(--gold);padding-bottom:4px">Plan détaillé de Conakry, rue par rue →</a>`:"")''',
    '''leg.innerHTML=`<div style="column-span:all;display:flex;flex-wrap:wrap;gap:10px 26px;margin-bottom:18px">${({basse:[["conakry","Grand Conakry"],["kindia","Kindia"],["boke","Boké"]],moyenne:[["mamou","Mamou"],["labe","Labé"]],haute:[["faranah","Faranah"],["kankan","Kankan"]],forestiere:[["nzerekore","N'Zérékoré"]]}[id]||[]).map(c=>`<a href="#conakry" data-city="${c[0]}" style="color:var(--gold);letter-spacing:.18em;text-transform:uppercase;font-size:11px;border-bottom:1px solid var(--gold);padding-bottom:4px">Plan de ${c[1]}, rue par rue →</a>`).join("")}</div>`''')
rep('le <a href="#conakry" class="gold" style="text-decoration:underline;text-underline-offset:3px">plan détaillé de Conakry</a> descend jusqu\'au nom des rues.',
    'les <a href="#conakry" class="gold" style="text-decoration:underline;text-underline-offset:3px">plans des villes</a> (Grand Conakry et capitales régionales) descendent jusqu\'au nom des rues et aux maisons.')
P.write_text(t, encoding='utf-8')
print('v6 ok')
