"""v2 enrichment patch: research data, new sections, new interactive tools."""
import pathlib

P = pathlib.Path(__file__).with_name("template.html")
t = P.read_text(encoding="utf-8")


def rep(old, new, count=1):
    global t
    n = t.count(old)
    if n != count:
        raise SystemExit(f"expected {count}x, found {n}: {old[:90]!r}")
    t = t.replace(old, new)


# ------------------------------------------------------------------ CSS
CSS = r"""
/* ================= v2 ================= */
.skip{position:fixed;left:16px;top:-80px;z-index:300;background:var(--gold);color:var(--ink);padding:10px 18px;border-radius:30px;font-weight:600;font-size:13px;transition:top .3s}
.skip:focus{top:16px}
:focus-visible{outline:2px solid var(--gold-2);outline-offset:3px}
.nav-r{display:flex;align-items:center;gap:12px}
.search-btn{width:42px;height:42px;border:1px solid var(--line);border-radius:50%;display:grid;place-items:center;transition:border-color .3s,background .3s}
.search-btn:hover{border-color:var(--gold);background:rgba(201,165,92,.08)}
.search-btn svg{width:16px;height:16px;stroke:var(--gold-2);fill:none;stroke-width:1.5}
#sx{position:fixed;inset:0;z-index:170;background:rgba(6,9,8,.92);backdrop-filter:blur(16px);-webkit-backdrop-filter:blur(16px);display:flex;justify-content:center;align-items:flex-start;padding:12vh 20px 20px;opacity:0;pointer-events:none;transition:opacity .45s}
#sx.on{opacity:1;pointer-events:auto}
#sx .box{width:min(780px,100%);transform:translateY(20px);transition:transform .6s var(--ease)}
#sx.on .box{transform:none}
#sx input{width:100%;background:transparent;border:0;border-bottom:1px solid var(--gold);color:var(--ivory);font:200 clamp(26px,4vw,46px)/1.2 var(--sans);letter-spacing:-.03em;padding:10px 0;outline:none}
#sx input::placeholder{color:rgba(242,236,223,.3)}
#sx .hint{font-size:12.5px;color:var(--muted);margin-top:12px}
#sx ul{list-style:none;margin-top:22px;max-height:58vh;overflow:auto}
#sx li a{display:flex;justify-content:space-between;align-items:baseline;gap:20px;padding:14px 6px;border-bottom:1px solid var(--line);font-size:15.5px;transition:background .3s,padding .3s}
#sx li a:hover,#sx li a:focus{background:rgba(201,165,92,.08);padding-left:14px;outline:none}
#sx li small{color:var(--gold);font-size:11px;letter-spacing:.14em;text-transform:uppercase;white-space:nowrap}
#sx mark{background:none;color:var(--gold-2);font-weight:600}
#sx .x{position:absolute;top:22px;right:26px;width:52px;height:52px;border:1px solid var(--line);border-radius:50%}
#sx .x::before,#sx .x::after{content:"";position:absolute;left:50%;top:50%;width:18px;height:1px;background:var(--ivory);transform:translate(-50%,-50%) rotate(45deg)}
#sx .x::after{transform:translate(-50%,-50%) rotate(-45deg)}
.pref.flash{border-color:var(--gold);box-shadow:0 0 0 1px var(--gold),0 0 70px rgba(201,165,92,.28)}
.pref li.hit{color:var(--gold-2)}
.demo{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:1px;background:var(--line);border:1px solid var(--line);border-top:0}
.demo>div{background:var(--ink);padding:24px}
.demo b{display:block;font-weight:200;font-size:clamp(28px,2.6vw,40px);letter-spacing:-.04em;line-height:1}
.demo span{font-size:12.5px;color:var(--muted);display:block;margin-top:10px;line-height:1.45}
@media(max-width:1000px){.demo{grid-template-columns:1fr 1fr}}
.deep-h{display:flex;align-items:baseline;justify-content:space-between;gap:20px;margin-top:100px;flex-wrap:wrap;border-top:1px solid var(--line);padding-top:30px}
.deep{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,300px),1fr));gap:40px 30px;margin-top:40px}
.dp .f{font-weight:200;font-size:clamp(32px,3vw,46px);letter-spacing:-.05em;line-height:1;color:var(--gold-2)}
.dp h5{font-size:15.5px;font-weight:500;margin:14px 0 8px;letter-spacing:-.005em}
.dp p{font-size:14px;color:#cdc6b5}
.era{margin-top:60px}
.era-h{display:grid;grid-template-columns:240px 1fr;gap:40px;align-items:baseline;border-top:1px solid var(--gold);padding-top:22px;margin-bottom:10px}
.era-h b{font-weight:200;font-size:clamp(28px,3vw,46px);letter-spacing:-.045em;line-height:1}
.era-h span{font-size:11px;letter-spacing:.24em;text-transform:uppercase;color:var(--gold)}
.ev{display:grid;grid-template-columns:240px 1fr;gap:40px;padding:18px 0;border-bottom:1px dashed rgba(214,186,122,.13)}
.ev .d{color:var(--gold-2);font-size:15px;font-weight:500;font-variant-numeric:tabular-nums}
.ev h4{font-weight:500;font-size:17px;margin-bottom:4px;letter-spacing:-.01em}
.ev p{font-size:14.5px;color:#cdc6b5;max-width:760px}
@media(max-width:760px){.era-h,.ev{grid-template-columns:1fr;gap:6px}}
.hbars{display:flex;flex-direction:column;gap:20px}
.hb{display:grid;grid-template-columns:minmax(0,200px) minmax(0,1fr) 92px;gap:18px;align-items:center}
.hb .t b{display:block;font-weight:500;font-size:15px}
.hb .t span{font-size:12px;color:var(--muted)}
.hb .track{height:34px;background:rgba(255,255,255,.04);position:relative}
.hb .fill{position:absolute;left:0;top:0;bottom:0;background:linear-gradient(90deg,var(--gold-3),var(--gold-2));transform-origin:left;transform:scaleX(0);transition:transform 1.8s var(--ease)}
.in .hb .fill{transform:scaleX(1)}
.hb .v{font-size:14px;color:var(--ivory);text-align:right;font-variant-numeric:tabular-nums}
@media(max-width:640px){.hb{grid-template-columns:1fr 80px}.hb .t{grid-column:1/-1}}
.music{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,260px),1fr));gap:1px;background:var(--line);border:1px solid var(--line);margin-top:40px}
.music>div{background:var(--ink);padding:26px 24px;transition:background .5s}
.music>div:hover{background:#101814}
.music .y{color:var(--gold-2);font-size:13px;font-weight:500;letter-spacing:.04em}
.music h5{font-size:19px;font-weight:400;margin:6px 0 8px;letter-spacing:-.015em}
.music p{font-size:13.5px;color:#cdc6b5}
.eat{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,270px),1fr));gap:30px 24px;margin-top:80px}
.eat>div{border-top:1px solid var(--line);padding-top:18px}
.eat small{font-size:10.5px;letter-spacing:.24em;text-transform:uppercase;color:var(--gold)}
.eat h4{font-weight:400;font-size:21px;letter-spacing:-.02em;margin:6px 0 6px}
.eat p{font-size:14px;color:#cdc6b5}
.clim-wrap{display:grid;grid-template-columns:minmax(0,1.5fr) minmax(0,1fr);gap:clamp(30px,5vw,80px);align-items:start}
@media(max-width:980px){.clim-wrap{grid-template-columns:1fr}}
.clim{display:grid;grid-template-columns:repeat(12,minmax(0,1fr));gap:clamp(3px,.7vw,10px);height:300px;align-items:end}
.clim button{height:100%;display:flex;flex-direction:column;justify-content:flex-end;gap:8px;padding:0;text-align:center;min-height:44px}
.clim .mm{font-size:10.5px;color:var(--muted);font-variant-numeric:tabular-nums}
.clim .b{background:linear-gradient(180deg,#8cbfd2,#2e6f8e);transform-origin:bottom;transform:scaleY(0);transition:transform 1.4s var(--ease);border-radius:2px 2px 0 0;min-height:3px}
.in .clim .b{transform:scaleY(1)}
.clim .lab{font-size:12px;color:#d8d1c0}
.clim button.on .lab{color:var(--gold-2);font-weight:600}
.clim button.on .b{background:linear-gradient(180deg,var(--gold-2),var(--gold))}
.clim button:hover .b{filter:brightness(1.2)}
.temps{display:grid;grid-template-columns:repeat(12,minmax(0,1fr));gap:clamp(3px,.7vw,10px);margin-top:12px;text-align:center;font-size:11px;color:var(--muted);font-variant-numeric:tabular-nums}
.temps b{display:block;color:#ead39a;font-weight:500;font-size:12px}
.season{display:grid;grid-template-columns:minmax(0,130px) repeat(12,minmax(0,1fr));gap:3px;margin-top:40px;align-items:center}
.season .rl{font-size:13px;color:#d8d1c0;padding-right:8px}
.season .hd{font-size:10.5px;color:var(--muted);text-align:center}
.season i{height:28px;border-radius:2px;display:block;transition:outline-color .3s}
.season .s0{background:var(--gold)}.season .s1{background:rgba(201,165,92,.32)}.season .s2{background:#2e6f8e}
.season i.cur{outline:2px solid var(--ivory);outline-offset:1px}
.keys{display:flex;flex-wrap:wrap;gap:18px;margin-top:16px;font-size:12.5px;color:var(--muted)}
.keys i{display:inline-block;width:14px;height:14px;border-radius:2px;vertical-align:-2px;margin-right:8px}
.mbox{border:1px solid var(--line);padding:30px;background:linear-gradient(180deg,rgba(201,165,92,.06),transparent)}
.mbox .mn{font-weight:200;font-size:clamp(40px,4.4vw,64px);letter-spacing:-.05em;line-height:1}
.mbox .st{display:flex;gap:26px;margin:18px 0;flex-wrap:wrap}
.mbox .st div b{display:block;font-weight:300;font-size:24px;letter-spacing:-.03em}
.mbox .st div span{font-size:11px;letter-spacing:.16em;text-transform:uppercase;color:var(--muted)}
.mbox p{font-size:14.5px;color:#d3ccbc}
.tt{display:flex;flex-direction:column;gap:16px;margin-top:30px}
.tt .row{display:grid;grid-template-columns:120px minmax(0,1fr) 120px;gap:16px;align-items:center;font-size:14px}
.tt .tr{height:10px;background:rgba(255,255,255,.05);position:relative;border-radius:10px}
.tt .rg{position:absolute;top:0;bottom:0;border-radius:10px;background:linear-gradient(90deg,var(--gold-3),var(--gold-2));transform-origin:left;transform:scaleX(0);transition:transform 1.5s var(--ease)}
.in .tt .rg{transform:scaleX(1)}
.tt .row span:last-child{color:var(--gold-2);text-align:right;font-variant-numeric:tabular-nums}
.tt .ax{display:grid;grid-template-columns:120px minmax(0,1fr) 120px;gap:16px;font-size:10.5px;color:var(--dim)}
.tt .ax div{display:flex;justify-content:space-between}
@media(max-width:600px){.tt .row,.tt .ax{grid-template-columns:90px minmax(0,1fr) 84px;gap:10px;font-size:12.5px}}
.itins{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:22px;margin-top:40px}
.itin{border:1px solid var(--line);display:flex;flex-direction:column;background:var(--ink);transition:border-color .5s,transform .6s var(--ease)}
.itin:hover{border-color:rgba(201,165,92,.45);transform:translateY(-6px)}
.itin .ph{aspect-ratio:16/10}
.itin .b{padding:26px 26px 20px}
.itin .dur{font-size:11px;letter-spacing:.22em;text-transform:uppercase;color:var(--gold)}
.itin h4{font-weight:300;font-size:28px;letter-spacing:-.035em;line-height:1.05;margin:8px 0 6px}
.itin .sub{font-size:13.5px;color:var(--muted)}
.itin ol{list-style:none;margin-top:18px}
.itin li{padding:11px 0 11px 64px;position:relative;border-top:1px dashed rgba(214,186,122,.13);font-size:13.5px;color:#cdc6b5}
.itin li b{color:var(--ivory);font-weight:500;display:block;font-size:14.5px}
.itin li::before{content:attr(data-d);position:absolute;left:0;top:12px;font-size:11px;color:var(--gold);letter-spacing:.06em;font-weight:600}
@media(max-width:1050px){.itins{grid-template-columns:1fr}}
.rail-nav{display:flex;gap:10px;justify-content:flex-end;padding:0 var(--pad);margin-top:6px}
.circ{width:52px;height:52px;border:1px solid var(--line);border-radius:50%;display:grid;place-items:center;transition:border-color .3s,background .3s}
.circ:hover{border-color:var(--gold);background:rgba(201,165,92,.08)}
.circ svg{width:16px;height:16px;stroke:var(--gold-2);fill:none;stroke-width:1.4}
#lb .nv{position:absolute;top:50%;margin-top:-28px;width:56px;height:56px;border:1px solid var(--line);border-radius:50%;display:grid;place-items:center;background:rgba(8,12,10,.5)}
#lb .nv svg{width:18px;height:18px;stroke:var(--ivory);fill:none;stroke-width:1.4}
#lb .pv{left:22px}#lb .nx{right:22px}
@media(max-width:600px){#lb .nv{top:auto;bottom:70px;margin:0}}
.srcs{columns:2 300px;column-gap:40px;margin-top:10px}
.srcs a{display:block;break-inside:avoid;padding:3px 0}
.upd{display:inline-block;font-size:10px;letter-spacing:.16em;text-transform:uppercase;color:var(--gold);border:1px solid var(--line);padding:2px 8px;border-radius:30px;margin-left:8px;vertical-align:middle}
"""
rep("@media (prefers-reduced-motion:reduce){", CSS + "\n@media (prefers-reduced-motion:reduce){")
rep("  .line>span{transform:none}\n}", "  .line>span{transform:none}\n  .hb .fill,.clim .b,.tt .rg{transform:none}\n}")
rep(".nav ul{display:flex;gap:clamp(14px,1.8vw,30px);list-style:none}", ".nav ul{display:flex;gap:clamp(12px,1.25vw,24px);list-style:none}")
rep(".nav ul a{font-size:11.5px;letter-spacing:.2em;", ".nav ul a{font-size:11px;letter-spacing:.18em;")
rep("@media(max-width:1180px){.nav ul{display:none}.burger{display:block}}", "@media(max-width:1360px){.nav ul{display:none}.burger{display:block}}")

# ------------------------------------------------------------------ NAV
NAV_ITEMS = [("essentiel", "L'essentiel"), ("regions", "Régions"), ("histoire", "Histoire"), ("peuples", "Peuples"),
             ("experiences", "Expériences"), ("patrimoine", "Patrimoine"), ("fils", "Fils du pays"),
             ("saveurs", "Saveurs"), ("artisanat", "Artisanat"), ("pratique", "Voyager")]
old_ul = t[t.index('    <nav><ul>'):t.index('</ul></nav>') + len('</ul></nav>')]
new_ul = '    <nav aria-label="Sections"><ul>\n' + "".join(f'      <li><a href="#{i}">{n}</a></li>\n' for i, n in NAV_ITEMS) + '    </ul></nav>'
rep(old_ul, new_ul)
rep('    <button class="burger" aria-label="Menu"><i></i><i></i></button>',
    '    <div class="nav-r"><button class="search-btn" id="sxbtn" aria-label="Rechercher dans le guide (touche /)"><svg viewBox="0 0 24 24"><circle cx="11" cy="11" r="7"/><path d="M20 20l-4-4"/></svg></button><button class="burger" aria-label="Menu"><i></i><i></i></button></div>')
old_mm = t[t.index('<div class="mobile-menu" id="mmenu">'):t.index('</div>', t.index('<div class="mobile-menu" id="mmenu">')) + 6]
new_mm = '<div class="mobile-menu" id="mmenu">\n' + "".join(f'  <a href="#{i}"><span>{k+1:02d}</span>{n}</a>\n' for k, (i, n) in enumerate(NAV_ITEMS)) + '</div>'
rep(old_mm, new_mm)
rep('<body class="loading">', '<body class="loading">\n<a class="skip" href="#essentiel">Aller au contenu</a>')
rep(".mobile-menu a{font-family:var(--serif);font-size:clamp(34px,9vw,56px);", ".mobile-menu a{font-family:var(--serif);font-size:clamp(28px,7vw,48px);")

# section index labels
for a, b in [("03 — Populations &amp; ethnies", "04 — Populations &amp; ethnies"), ("03 — Populations & ethnies", None)]:
    pass
rep('<span class="idx rv">03 — Populations & ethnies</span>', '<span class="idx rv">04 — Populations & ethnies</span>')
rep('<span class="idx rv">04 — Nos types de tourisme</span>', '<span class="idx rv">05 — Nos types de tourisme</span>')
rep('<span class="idx rv">05 — Les fils du pays</span>', '<span class="idx rv">07 — Les fils du pays</span>')
rep('<span class="idx rv">06 — Gastronomie</span>', '<span class="idx rv">08 — Gastronomie</span>')
rep('<span class="idx rv">07 — Artisanat</span>', '<span class="idx rv">09 — Artisanat</span>')
rep('<span class="idx rv">08 — Informations utiles</span>', '<span class="idx rv">10 — Voyager</span>')

# ------------------------------------------------------------------ ESSENTIEL
rep('<div class="fig"><div class="v">≈ <span data-count="15.4" data-dec="1">0</span><small>M</small></div><div class="k">Habitants</div><div class="n">Estimation 2026 (projections ONU). Le guide 2023 indiquait 13,68 M.</div></div>',
    '<div class="fig"><div class="v"><span data-count="17.5" data-dec="1">0</span><small>M</small></div><div class="k">Habitants <span class="upd">RGPH-4</span></div><div class="n">17 521 167 résidents au recensement de juillet 2025 (résultats préliminaires de l\'INS, publiés en février 2026). Le guide 2023 indiquait 13,68 M.</div></div>')
rep('<div><dt>Capitale</dt><dd><b>Conakry</b>≈ 2,8 M hab. (agglomération, 2026)</dd></div>',
    '<div><dt>Capitale</dt><dd><b>Conakry</b>3 407 327 hab. au recensement de 2025 ; presqu\'île atlantique</dd></div>')
rep('<div><dt>Densité</dt><dd><b>≈ 63 hab./km²</b>51 hab./km² en 2023</dd></div>',
    '<div><dt>Densité</dt><dd><b>71 hab./km²</b>Recensement de 2025 (51 hab./km² dans le guide 2023)</dd></div>')
rep('''      <div class="fig"><div class="v"><span data-count="6">0</span></div><div class="k">Pays frontaliers</div><div class="n">Guinée-Bissau, Sénégal, Mali, Côte d'Ivoire, Liberia, Sierra Leone</div></div>
    </div>''',
    '''      <div class="fig"><div class="v"><span data-count="6">0</span></div><div class="k">Pays frontaliers</div><div class="n">Guinée-Bissau, Sénégal, Mali, Côte d'Ivoire, Liberia, Sierra Leone</div></div>
    </div>
    <div class="demo stagger">
      <div><b>43 %</b><span>des habitants ont moins de 15 ans</span></div>
      <div><b>22,2 ans</b><span>âge moyen de la population</span></div>
      <div><b>51,8 %</b><span>de femmes</span></div>
      <div><b>61,3 %</b><span>de la population vit en milieu rural</span></div>
      <div><b>4,1 M</b><span>habitants dans la région de Kankan, la plus peuplée</span></div>
    </div>
    <p class="small muted" style="margin-top:12px">Source : résultats préliminaires du 4e Recensement général de la population et de l'habitat (RGPH-4), Institut national de la statistique, 2026.</p>''')
rep('<div class="w2"><dt>Climat</dt><dd><b>Tropical, deux saisons</b>Saison sèche de novembre à avril, saison des pluies de mai à octobre.</dd></div>',
    '<div class="w2"><dt>Climat</dt><dd><b>Tropical, deux saisons</b>Saison sèche de novembre à avril, saison des pluies de mai à octobre. Conakry reçoit environ 3 730 mm de pluie par an, dont plus de 1 000 mm en juillet comme en août (normales 1991-2020).</dd></div>')
rep('<div class="w2"><dt>Constitution <span class="badge">2025</span></dt><dd><b>Adoptée par référendum le 21 septembre 2025</b>Elle remplace la Constitution de 2010 et fixe un mandat présidentiel de sept ans, renouvelable une fois.</dd></div>',
    '<div class="w2"><dt>Constitution <span class="badge">2025</span></dt><dd><b>Adoptée par référendum le 21 septembre 2025</b>Approuvée à 89,38 % selon les résultats officiels, elle fixe un mandat présidentiel de sept ans, renouvelable une fois.</dd></div>')

# ------------------------------------------------------------------ PEUPLES
rep("Le guide 2023 comptait environ 13,68 millions d'habitants ; on les estime à près de 15,4 millions en 2026. La croissance, forte depuis les années 2010, s'explique notamment par la baisse de la mortalité infantile. Environ 70 % des Guinéens vivent en zone rurale, mais l'exode vers les villes s'accélère, porté par une jeunesse attirée par la vie urbaine.",
    "Le recensement de juillet 2025 compte 17 521 167 habitants, contre 13,68 millions selon le guide 2023. C'est une population très jeune : 43 % des Guinéens ont moins de 15 ans et l'âge moyen est de 22 ans. 61,3 % vivent en milieu rural, mais l'exode vers les villes s'accélère : Conakry dépasse 3,4 millions d'habitants. Le français est la langue officielle ; le soussou domine sur la côte, le pular au Fouta-Djalon, le maninka en Haute Guinée, et les langues kpellé, kissi et toma en région forestière.")

# ------------------------------------------------------------------ HISTOIRE (new section)
HIST_SEC = '''<!-- ================= HISTOIRE ================= -->
<section class="section" id="histoire" style="background:var(--night)">
  <div class="wrap">
    <div class="sec-head">
      <div><span class="idx rv">03 — Histoire</span><h2 class="h-display h-l rv">Trente mille ans<br><em class="gold">de mémoire</em></h2></div>
      <p class="lead rv">Des premiers chasseurs-cueilleurs aux empires mandingues, de l'imamat du Fouta-Djalon au « non » de 1958, jusqu'à la nouvelle Constitution de 2025 : les grandes étapes de l'histoire guinéenne.</p>
    </div>
    <div id="hist"></div>
    <p class="small muted" style="margin-top:40px">Les dates anciennes reposent en partie sur la tradition orale et restent discutées par les historiens.</p>
  </div>
</section>

<!-- ================= PEUPLES ================= -->'''
rep("<!-- ================= PEUPLES ================= -->", HIST_SEC)

# ------------------------------------------------------------------ BALNÉAIRE / LOOS
rep('<div class="note"><span class="badge">Nouveau</span><br>Depuis 2024, une initiative d\'écotourisme communautaire valorise l\'archipel : dix sites identifiés, un guide écotouristique et quinze jeunes formés à l\'accueil des visiteurs.</div>',
    '<p class="muted">Tamara, que l\'on appelle aussi Fotoba du nom de son village, est la plus grande île : 15,36 km². Les îles, alors britanniques, ont été cédées à la France en 1904, au moment de l\'Entente cordiale. Sur les hauteurs se dressent un phare et un ancien pénitencier, tous deux construits en 1905. Le camp pénal a compté jusqu\'à 300 détenus venus de toute l\'Afrique française. Ces bâtiments sont aujourd\'hui à l\'abandon : on les admire de l\'extérieur.</p>\n          <div class="note"><span class="badge">Nouveau</span><br>Depuis 2024, une initiative d\'écotourisme communautaire valorise l\'archipel : dix sites identifiés, un guide écotouristique et quinze jeunes formés à l\'accueil des visiteurs. Vérifiez la météo marine et l\'heure du retour avant d\'embarquer.</div>')

# ------------------------------------------------------------------ CULTUREL: music + literature
MUSIC_STORY = '''      <div class="story">
        <div style="grid-column:1/13" class="rv"><span class="kicker">Les voix de l'indépendance</span><h3 class="h-display h-l" style="font-size:clamp(40px,5vw,76px)">Une politique de l'<em class="gold">authenticité</em></h3>
          <p class="muted" style="max-width:820px">Après 1958, l'État crée des troupes et des orchestres nationaux et les encourage à moderniser les répertoires du pays. Guitares électriques, cuivres et chants de griots donnent naissance à une musique guinéenne moderne, enregistrée sous le label national Syliphone, dont les archives sont aujourd'hui numérisées par la British Library.</p>
          <div class="music" id="music"></div>
        </div>
      </div>

      <div class="story">
        <div style="grid-column:1/1'''
rep('''      <div class="story">
        <div style="grid-column:1/7" class="ph rv-img" data-zoom data-cap="La Mamaya à Kankan">''',
    MUSIC_STORY.replace('''

      <div class="story">
        <div style="grid-column:1/1''', '') + '''
      <div class="story">
        <div style="grid-column:1/7" class="ph rv-img" data-zoom data-cap="La Mamaya à Kankan">''')
rep('<div style="grid-column:1/13" class="rv"><span class="kicker">Masques de la Guinée</span><div class="mask-names"><span>Kouda</span><span>Sorsornet</span><span>Komo</span><span>Soliwoulen</span><span>Kakilambé</span><span>Kondén</span></div></div>',
    '<div style="grid-column:1/13" class="rv"><span class="kicker">Masques de la Guinée</span><div class="mask-names"><span>Kouda</span><span>Sorsornet</span><span>Komo</span><span>Soliwoulen</span><span>Kakilambé</span><span>Kondén</span><span>Banda</span></div><p class="muted" style="max-width:820px;margin-top:22px">Chaque masque appartient à une société et à un rituel précis. Chez les Baga, le grand masque Banda, mi-homme mi-animal, mêle crocodile, antilope et serpent ; l\'A-Tshol est un objet de sanctuaire lié à la médecine et à la protection, plus qu\'un masque. Au musée national de Sandervalia comme dans les grands musées du monde, ces œuvres témoignent du génie des sculpteurs guinéens. Dans les villages, certaines sorties de masques sont réservées aux initiés : on y assiste seulement si la communauté y invite.</p></div>')
rep('<h4>Festivals à suivre</h4><p>Le FENAC, festival national des arts et de la culture, se tient chaque année à Conakry après des sélections locales et régionales (Quinzaine artistique). Le Festival international de théâtre de Guinée et le festival Jazz &amp; Co rythment aussi la vie culturelle de la capitale.</p>',
    '<h4>Festivals à suivre</h4><p>Le FENAC, festival national des arts et de la culture, met en compétition toutes les régions ; sa 20e édition s\'est tenue à Koundara du 5 au 7 décembre 2025, pour la première fois hors de la capitale. Le Festival international du djembé et des percussions (FID) a tenu sa 2e édition à Conakry du 8 au 13 décembre 2026. Les dates changent d\'une année à l\'autre : renseignez-vous avant de partir.</p>')

# ------------------------------------------------------------------ MÉMOIRE (Samory) & découverte
rep('["1833","Naissance dans un village du sud-est de l\'actuelle Guinée.', '["v. 1830","Naissance à Manyambaladougou, dans le sud-est de l\'actuelle Guinée.')
rep('["1898","Après seize ans de résistance, il est capturé et exilé au Gabon, où il meurt en 1900. Ses cendres reposent au mausolée de Camayenne, à Conakry."]',
    '["29 sept. 1898","Après seize ans de résistance, il est capturé à Guélémou, dans l\'actuelle Côte d\'Ivoire, par la colonne du capitaine Gouraud, alors qu\'il se repliait vers le Liberia."],\n ["2 juin 1900","Exilé au Gabon, il meurt à Ndjolé, sur l\'Ogooué. La mémoire de l\'Almamy est honorée au mausolée de Camayenne, à Conakry."]')
rep('<div class="note"><span class="badge">Actualisé</span><br>La communauté ne compte plus qu\'une poignée d\'individus : trois selon une étude publiée en 2025. Les visites se font avec des guides locaux, dans le respect strict des animaux.</div>',
    '<p class="muted" style="margin-top:16px">Étudiés sans interruption depuis 1976, ils ont rendu Bossou célèbre dans le monde scientifique : ils cassent les noix de palmier à huile avec une pierre servant de marteau et une autre d\'enclume, un savoir transmis de génération en génération. Depuis 1988, un « laboratoire de plein air » permet d\'observer ces comportements dans la forêt.</p>\n          <div class="note"><span class="badge">Actualisé</span><br>La communauté ne compte plus qu\'une poignée d\'individus : trois selon une étude publiée en 2025. Les visites se font avec des guides locaux, dans le respect strict des animaux.</div>')
rep('<p>Au cœur du Fouta-Djalon, à plus de 1 500 m d\'altitude,', '<p>Sur le mont Loura (environ 1 515 m), point culminant du Fouta-Djalon, à plus de 1 500 m d\'altitude,')
rep('Une chute d\'environ 80 m au fond d\'une vallée suspendue, dont le nom évoque la légèreté de l\'eau soulevée par le vent. Elle coule toute l\'année, mais elle est la plus belle en août et septembre, gonflée par les pluies.',
    'À Sèguèyah, à 12 km de Kindia : deux chutes de plus de 80 m au fond d\'une vallée suspendue, dont le nom évoque la légèreté de l\'eau soulevée par le vent. Aménagé pour les visiteurs dès 1935, le site coule toute l\'année, mais il est le plus beau en août et septembre, gonflé par les pluies.')

# ------------------------------------------------------------------ PATRIMOINE (new section, before fils)
PAT_SEC = '''<!-- ================= PATRIMOINE ================= -->
<section class="section" id="patrimoine">
  <div class="wrap">
    <div class="sec-head">
      <div><span class="idx rv">06 — Patrimoine &amp; nature</span><h2 class="h-display h-l rv">Ce que le monde<br><em class="gold">reconnaît</em></h2></div>
      <p class="lead rv">Un bien inscrit au patrimoine mondial, un chef-d'œuvre du patrimoine immatériel, quatre réserves de biosphère et huit sites candidats : la Guinée vue par l'UNESCO.</p>
    </div>
    <div class="grid3 stagger">
      <div class="card"><span class="ic">Patrimoine mondial · 1981</span><h4>Monts Nimba</h4><p>Réserve naturelle intégrale partagée avec la Côte d'Ivoire : 17 540 ha, dont 12 540 ha en Guinée. Forêts de piémont, prairies d'altitude et espèces uniques au monde. Elle figure sur la Liste du patrimoine mondial en péril depuis 1992 ; le Comité l'y a maintenue en 2026, en raison notamment d'un projet minier.</p></div>
      <div class="card"><span class="ic">Patrimoine immatériel · 2008</span><h4>Espace culturel du Sosso-Bala</h4><p>À Niagassola, le balafon sacré attribué au roi Soumaoro Kanté est gardé depuis huit siècles par la famille Dökala, des griots Kouyaté ; son gardien porte le titre de Balatigui. Proclamé chef-d'œuvre du patrimoine oral et immatériel de l'humanité en 2001, inscrit sur la Liste représentative en 2008.</p></div>
      <div class="card"><span class="ic">Capitale mondiale du livre · 2017</span><h4>Conakry</h4><p>Première ville d'Afrique francophone désignée Capitale mondiale du livre par l'UNESCO, pour 2017-2018 : une année de programmes autour de la lecture, de l'édition et des bibliothèques.</p></div>
    </div>
    <div class="split" style="margin-top:100px;align-items:start">
      <div class="rv">
        <span class="eyebrow">Réserves de biosphère</span>
        <h3 class="h-display h-m" style="margin:18px 0 34px">Quatre sanctuaires <em class="gold">de vie</em></h3>
        <div class="hbars" id="hbars"></div>
        <p class="small muted" style="margin-top:20px">Superficies des fiches du programme MAB de l'UNESCO. Ces réserves sont plus vastes que les parcs et les réserves intégrales du même nom.</p>
        <div class="card" style="margin-top:34px"><span class="ic">Parcs nationaux</span><p>Haut-Niger (forêts sèches de Mafou et Kouya, chimpanzés, lamantins d'Afrique de l'Ouest) et Badiar (contigu au Niokolo-Koba sénégalais : lions, patas, cercopithèques diane). Le Moyen-Bafing est en cours de création. Renseignez-vous sur l'accès auprès des services des eaux et forêts.</p></div>
      </div>
      <div class="rv">
        <span class="eyebrow">Liste indicative</span>
        <h3 class="h-display h-m" style="margin:18px 0 22px">Huit sites <em class="gold">candidats</em></h3>
        <p class="muted">La liste indicative rassemble les biens que la Guinée prévoit de proposer au patrimoine mondial. Ils ne sont pas encore inscrits.</p>
        <ul class="missions" style="columns:1" id="tentative"></ul>
      </div>
    </div>
  </div>
</section>

<!-- ================= FILS DU PAYS ================= -->'''
rep("<!-- ================= FILS DU PAYS ================= -->", PAT_SEC)

# ------------------------------------------------------------------ SAVEURS / ARTISANAT
rep('''    <div class="foods stagger" id="foods"></div>
  </div>''', '''    <div class="foods stagger" id="foods"></div>
    <div class="deep-h rv"><h3 class="h-display h-m">Et aussi, <em class="gold">à goûter</em></h3><p class="muted" style="max-width:520px">Le riz est la base de presque tous les repas, avec une sauce de feuilles, de gombo ou d'arachide.</p></div>
    <div class="eat stagger" id="eat"></div>
    <div class="note rv" style="margin-top:50px">À table, on partage souvent un grand plat commun et l'on mange de la main droite. Suivez simplement vos hôtes, lavez-vous les mains avant de vous asseoir, et n'hésitez pas à demander comment faire.</div>
  </div>''')
rep('<div><span class="eyebrow" style="font-size:10px">Moyenne Guinée</span><h4 style="margin-top:12px">Le lepi</h4><p>Tissu indigo lepi, cordonnerie, vannerie et tissage.</p></div>',
    '<div><span class="eyebrow" style="font-size:10px">Moyenne Guinée</span><h4 style="margin-top:12px">Le léppi</h4><p>Étoffe indigo emblématique du Fouta, dont la ville de Mali est réputée pour ses teinturiers. Tissage de bandes de coton, cuir repoussé, cordonnerie et vannerie.</p></div>')
rep('<div><span class="eyebrow" style="font-size:10px">Haute Guinée</span><h4 style="margin-top:12px">Le bakha</h4><p>Tissu indigo bakha, sculpture, forge et tissage.</p></div>',
    '<div><span class="eyebrow" style="font-size:10px">Haute Guinée</span><h4 style="margin-top:12px">Le bakha</h4><p>Tissu indigo bakha, aussi appelé danfani, dont on fait les grands boubous de la Mamaya. Sculpture, forge et tissage.</p></div>')
rep('<div><span class="eyebrow" style="font-size:10px">Basse Guinée</span><h4 style="margin-top:12px">Le kendeli</h4><p>Tissu indigo kendeli, sculpture et menuiserie.</p></div>',
    '<div><span class="eyebrow" style="font-size:10px">Basse Guinée</span><h4 style="margin-top:12px">Le kendeli</h4><p>Teinture kendeli, sculpture (dont les masques baga), menuiserie et poterie.</p></div>')

# ------------------------------------------------------------------ VOYAGER (quand partir, trajets, circuits)
VOY = '''    <div class="clim-wrap rv">
      <div>
        <span class="eyebrow">Quand partir ?</span>
        <h3 class="h-display h-m" style="margin:18px 0 10px">La pluie, <em class="gold">mois par mois</em></h3>
        <p class="muted small">Précipitations à Conakry (mm) et températures minimales et maximales moyennes. Normales 1991-2020 de l'Organisation météorologique mondiale. Touchez un mois.</p>
        <div class="clim" id="clim" style="margin-top:26px"></div>
        <div class="temps" id="temps"></div>
        <div class="season" id="season"></div>
        <div class="keys"><span><i style="background:var(--gold)"></i>Saison sèche</span><span><i style="background:rgba(201,165,92,.32)"></i>Transition</span><span><i style="background:#2e6f8e"></i>Saison des pluies</span></div>
        <p class="small muted" style="margin-top:8px">Repères régionaux indicatifs : les dates varient d'une année à l'autre.</p>
      </div>
      <div class="mbox" id="mbox" aria-live="polite"></div>
    </div>

    <div class="split" style="margin-top:110px;align-items:start">
      <div class="rv">
        <span class="eyebrow">Temps de route depuis Conakry</span>
        <h3 class="h-display h-m" style="margin:18px 0 10px">Prévoir <em class="gold">large</em></h3>
        <p class="muted small">Estimations par la route, de jour. Pluies, contrôles et état des chaussées peuvent les allonger nettement.</p>
        <div class="tt" id="tt"></div>
      </div>
      <div class="rv">
        <div class="card"><span class="ic">Sur la route</span><ul><li>Voyagez de jour : la conduite de nuit est fortement déconseillée.</li><li>Les grands axes partent de Conakry par Coyah, Kindia et Mamou.</li><li>Prévoyez eau, carburant et marge horaire ; ne vous fiez pas seulement au GPS.</li><li>Taxis collectifs et taxis-brousse partent des gares routières dès qu'ils sont pleins.</li><li>Fractionnez les longs trajets : Kankan et N'Zérékoré se rejoignent en deux étapes.</li></ul></div>
        <div class="card" style="margin-top:14px"><span class="ic">Aéroport de Conakry <span class="badge" style="margin-left:6px">2026</span></span><p>Première phase de la modernisation inaugurée en novembre 2025 ; la seconde, avec un nouveau terminal, est en cours.</p></div>
      </div>
    </div>

    <div style="margin-top:110px" class="rv">
      <span class="eyebrow">Itinéraires suggérés</span>
      <h3 class="h-display h-m" style="margin:18px 0 0">Trois voyages, <em class="gold">trois Guinée</em></h3>
    </div>
    <div class="itins stagger" id="itins"></div>
    <p class="small muted" style="margin-top:16px">Itinéraires indicatifs, à adapter à la saison et à l'état des routes. Faites-vous accompagner de guides locaux pour les randonnées et les visites de sites naturels.</p>

    <div class="divider" style="margin:110px 0 70px"></div>
'''
rep('''    <div class="tabs rv" role="tablist" id="ptabs">''', VOY + '''    <div class="tabs rv" role="tablist" id="ptabs">''')
rep('''      <button class="tab" data-pane="p-health">Santé & contacts</button>''',
    '''      <button class="tab" data-pane="p-health">Santé & argent</button>
      <button class="tab" data-pane="p-use">Usages & sécurité</button>''')
rep('''    <div class="pane" id="p-health">
      <div class="grid3">''', '''    <div class="pane" id="p-health">
      <div class="grid3" style="margin-bottom:22px">
        <div class="card"><span class="ic">Paludisme</span><h4>Protection indispensable</h4><p>Le risque existe dans tout le pays, toute l'année. Un traitement préventif est recommandé, même pour un court séjour : demandez conseil à un médecin avant le départ. Répulsif, vêtements couvrants le soir et moustiquaire. Toute fièvre, pendant ou après le voyage, impose de consulter rapidement.</p></div>
        <div class="card"><span class="ic">Avant de partir</span><h4>Vaccins et assurance</h4><ul><li>Fièvre jaune : obligatoire (certificat exigé)</li><li>À discuter : hépatites A et B, typhoïde, méningite, rage</li><li>Eau en bouteille scellée ou traitée</li><li>Assurance couvrant soins, évacuation et rapatriement</li><li>Trousse et réserve de médicaments personnels</li></ul></div>
        <div class="card"><span class="ic">Argent et énergie</span><h4>Espèces et adaptateur</h4><ul><li>Franc guinéen (GNF) ; prévoir des espèces hors de Conakry</li><li>Cartes et retraits : pas partout, ne comptez pas sur un seul moyen</li><li>Paiement mobile répandu, mais acceptation variable</li><li>220 V, 50 Hz, prises de types C et F</li><li>Coupures possibles : batterie externe utile</li></ul></div>
      </div>
      <div class="grid3">''')
rep('''    <div class="pane" id="p-hol">''', '''    <div class="pane" id="p-use">
      <div class="grid3">
        <div class="card"><span class="ic">Salutations</span><h4>Prendre le temps</h4><p>On salue toujours avant de demander quoi que ce soit, en prenant des nouvelles de la famille. Le respect des aînés compte beaucoup. Quelques mots de soussou, de pular ou de maninka font plaisir : voyez le lexique.</p></div>
        <div class="card"><span class="ic">Photographie</span><h4>Demander d'abord</h4><p>Demandez l'accord avant de photographier quelqu'un. Ne photographiez ni militaires, ni policiers, ni postes de contrôle, ni l'aéroport ou les bâtiments officiels. Dans le doute, abstenez-vous.</p></div>
        <div class="card"><span class="ic">Tenue et religion</span><h4>Sobriété</h4><p>Tenue couvrante dans les lieux de culte et les contextes officiels. Pendant le ramadan, évitez de manger, boire ou fumer ostensiblement en public dans la journée ; les horaires des services peuvent changer.</p></div>
        <div class="card"><span class="ic">Sécurité</span><h4>Rester informé</h4><p>Évitez les rassemblements et manifestations, limitez les déplacements de nuit et restez vigilant dans les lieux très fréquentés. Consultez les conseils aux voyageurs de votre pays juste avant le départ.</p></div>
        <div class="card"><span class="ic">Pourboires</span><h4>À votre discrétion</h4><p>Il n'existe pas de barème. Un petit geste pour un service apprécié est bienvenu, jamais obligatoire.</p></div>
        <div class="card"><span class="ic">Sites naturels</span><h4>Avec un guide local</h4><p>Pistes, falaises et chutes deviennent glissantes et difficiles en saison des pluies. Faites appel à des guides locaux, respectez les forêts sacrées et ne vous baignez pas après de fortes pluies.</p></div>
      </div>
    </div>

    <div class="pane" id="p-hol">''')

# ------------------------------------------------------------------ SEARCH overlay + lightbox nav + rail nav
rep('<div id="lb" role="dialog" aria-modal="true"><button class="x" aria-label="Fermer"></button><img alt=""><div class="lb-cap"></div></div>',
    '''<div id="lb" role="dialog" aria-modal="true" aria-label="Photo agrandie"><button class="x" aria-label="Fermer"></button><button class="nv pv" aria-label="Photo précédente"><svg viewBox="0 0 24 24"><path d="M15 5l-7 7 7 7"/></svg></button><img alt=""><button class="nv nx" aria-label="Photo suivante"><svg viewBox="0 0 24 24"><path d="M9 5l7 7-7 7"/></svg></button><div class="lb-cap"></div></div>
<div id="sx" role="dialog" aria-modal="true" aria-label="Rechercher dans le guide"><button class="x" aria-label="Fermer la recherche"></button><div class="box"><input id="sxq" type="search" placeholder="Un site, une ville, un plat…" aria-label="Rechercher" autocomplete="off"><div class="hint" id="sxhint">Plus de 300 sites, villes, personnages et plats. Touche « / » pour ouvrir, Échap pour fermer.</div><ul id="sxr"></ul></div></div>''')
rep('''    <div class="rail rv" id="masks" style="margin-top:40px"></div>''',
    '''    <div class="rail rv" id="masks" style="margin-top:40px" tabindex="0" aria-label="Galerie de masques, faites défiler"></div>
    <div class="rail-nav"><button class="circ" id="mprev" aria-label="Masques précédents"><svg viewBox="0 0 24 24"><path d="M15 5l-7 7 7 7"/></svg></button><button class="circ" id="mnext" aria-label="Masques suivants"><svg viewBox="0 0 24 24"><path d="M9 5l7 7-7 7"/></svg></button></div>''')

# ------------------------------------------------------------------ FOOTER sources
rep('''      <p style="margin-top:10px"><b style="color:var(--muted)">Photographies.</b>''',
    '''      <p style="margin-top:10px"><b style="color:var(--muted)">Pour aller plus loin.</b></p>
      <div class="srcs" id="srcs"></div>
      <p style="margin-top:14px"><b style="color:var(--muted)">Photographies.</b>''')

P.write_text(t, encoding="utf-8")
print("patched OK")
