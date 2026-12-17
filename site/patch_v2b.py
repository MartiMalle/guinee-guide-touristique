"""v2b: data arrays + rendering/interaction JS for the new sections."""
import pathlib

P = pathlib.Path(__file__).with_name("template.html")
t = P.read_text(encoding="utf-8")


def rep(old, new, count=1):
    global t
    n = t.count(old)
    if n != count:
        raise SystemExit(f"expected {count}x, found {n}: {old[:90]!r}")
    t = t.replace(old, new)


# ------------------------------------------------------------------ fixes to existing data
rep('["Camara Laye","1928 – 1983",', '["Camara Laye","1928 – 1980",')
rep("devient un symbole de résistance, avant un nouvel exil en Mauritanie.\",null]",
    "devient un symbole de résistance. Arrêté de nouveau en 1911, il meurt en exil à Port-Étienne, en Mauritanie, en 1912 ; ses restes reposent depuis 1968 au mausolée de Camayenne.\",null]")
rep("typographie Helvetica et animations au défilement. On y parcourt les quatre régions naturelles et leurs sites, les peuples, les types de tourisme, les figures historiques, la cuisine, l'artisanat et les informations pratiques : visas, frontières, santé, ambassades, lexique.",
    "typographie Helvetica et animations au défilement. On y parcourt les quatre régions naturelles et leurs sites, une frise historique, les peuples, les types de tourisme, le patrimoine UNESCO et les réserves de biosphère, la musique, les figures historiques, la cuisine, l'artisanat, un graphique climatique mois par mois, les temps de route, des itinéraires et les informations pratiques : visas, frontières, santé, usages, ambassades, lexique. Recherche intégrée. Aussi appelé guide de voyage, site vitrine touristique ou magazine de destination.".replace(" Aussi appelé guide de voyage, site vitrine touristique ou magazine de destination.", ""))

# ------------------------------------------------------------------ data
DATA = r'''
const HIST=[
 ["Des origines aux empires","Préhistoire – XVIe siècle",[
  ["≈ 30 000 ans","Les premiers habitants","Des outils de pierre témoignent d'une présence humaine très ancienne. L'agriculture s'y pratique depuis environ 3 000 ans."],
  ["XIe – XIIIe s.","Ghana, puis Sosso","Après l'empire du Ghana, le royaume du Sosso domine la région sous Soumaoro Kanté. Son balafon sacré est toujours conservé à Niagassola."],
  ["v. 1235","Kirina et la Charte du Manden","Soundiata Keïta défait Soumaoro et fonde l'empire du Mali. La Charte du Manden, proclamée à Kouroukan Fouga, est inscrite au patrimoine immatériel de l'UNESCO en 2009, sur proposition du Mali."],
  ["XIIIe – XVIe s.","Niani, cité impériale","Sur le Sankarani, Niani serait l'une des capitales de l'empire du Mali. Fouillé en 1965, 1968 et 1973, le site figure sur la liste indicative de l'UNESCO ; son identification fait encore débat."]]],
 ["Royaumes et commerce","XVe – XIXe siècle",[
  ["XVe s.","Les Rivières du Sud","Les navigateurs portugais abordent la côte. Le commerce atlantique, puis la traite, transforment les estuaires du Rio Pongo et de la Fatala."],
  ["v. 1725","L'imamat du Fouta-Djalon","Après l'assemblée de Talansan, Karamoko Alfa fonde un État théocratique peul : capitale Timbo, couronnement des Almamy à Fougoumba, neuf provinces et alternance du pouvoir entre deux familles, Alfaya et Soriya."],
  ["XVIIIe – XIXe s.","Benty, Farenya, Dominya","Ces comptoirs voient passer des captifs vers les Amériques. Le segment Timbo – Rio Pongo de la Route de l'esclave est candidat au patrimoine mondial."],
  ["1827","René Caillié","L'explorateur français traverse le Fouta-Djalon sur la route de Tombouctou."],
  ["v. 1849","Dinguiraye","El Hadj Oumar Tall y installe sa base avant de lancer ses conquêtes vers le Niger."]]],
 ["Résistances et colonisation","1878 – 1958",[
  ["1878 – 1898","L'empire de Samory","Samory Touré bâtit le Wassoulou et résiste seize ans à la conquête française, jusqu'à sa capture à Guélémou en 1898."],
  ["1891 – 1895","La Guinée française","Les Rivières du Sud deviennent la colonie de la Guinée française, intégrée en 1895 à l'Afrique-Occidentale française. Conakry en devient le chef-lieu."],
  ["nov. 1896","La chute de Timbo","Les colonnes françaises prennent Timbo le 3 novembre ; l'Almamy Bocar Biro est tué à Porédaka quelques jours plus tard."],
  ["1897 – 1912","Alpha Yaya Diallo","Roi de Labé, il signe un traité en 1897 puis s'oppose à l'administration coloniale : déporté au Dahomey en 1905, il meurt en exil en Mauritanie en 1912."],
  ["1904","Les îles de Loos","Le Royaume-Uni cède l'archipel à la France, dans le cadre de l'Entente cordiale."]]],
 ["L'indépendance","1958 – 1984",[
  ["25 août 1958","Le discours de Conakry","Devant le général de Gaulle, Ahmed Sékou Touré déclare préférer « la pauvreté dans la liberté à la richesse dans l'esclavage »."],
  ["28 sept. 1958","Le « non »","La Guinée vote non au référendum sur la Communauté française proposée par la France."],
  ["2 oct. 1958","Indépendance","Première colonie française d'Afrique subsaharienne à devenir indépendante, la Guinée proclame la République. Sékou Touré en est le premier président."],
  ["Années 1960","L'authenticité","Troupes nationales, orchestres d'État et label Syliphone : la culture devient une politique publique."],
  ["22 nov. 1970","Opération Mar Verde","Conakry est attaquée par des forces venues de la Guinée portugaise voisine. Un monument commémore l'événement."],
  ["Années 1970","Le camp Boiro","Le régime emprisonne de nombreux opposants, réels ou supposés. Diallo Telli, premier secrétaire général de l'OUA, y meurt en 1977."]]],
 ["La Guinée contemporaine","1984 – aujourd'hui",[
  ["mars – avril 1984","Fin de la Première République","Sékou Touré meurt le 26 mars ; le 3 avril, l'armée prend le pouvoir et Lansana Conté devient chef de l'État."],
  ["1990 – 1993","Le multipartisme","Une Constitution est adoptée en 1990 et la première élection présidentielle pluraliste a lieu en 1993."],
  ["déc. 2008","Une transition militaire","Après la mort de Lansana Conté, le 22 décembre, une junte, le CNDD, prend le pouvoir."],
  ["28 sept. 2009","Le massacre du stade","La répression d'un rassemblement de l'opposition au stade de Conakry fait plus de 150 morts. Un procès s'est ouvert à Conakry en 2022."],
  ["2010 – 2021","Alpha Condé","Élu en 2010, réélu en 2015 et en 2020, il est renversé le 5 septembre 2021 par le CNRD, dirigé par Mamadi Doumbouya."],
  ["2014 – 2016","L'épidémie d'Ebola","Partie de la région de Guéckédou, l'épidémie touche toute l'Afrique de l'Ouest avant d'être déclarée terminée en 2016."],
  ["2025","Nouvelle Constitution","Le 21 septembre, la Constitution est approuvée par référendum (89,38 % de oui). Le recensement de juillet compte 17,5 millions d'habitants."],
  ["déc. 2025","Élection présidentielle","Le scrutin du 28 décembre est remporté par Mamadi Doumbouya, avec 86,72 % des voix selon les résultats définitifs publiés le 4 janvier 2026."]]]
];
const MUSIC=[
 ["1952 · 1958","Les Ballets Africains","Fondés à Paris par Fodéba Keïta, ils deviennent la troupe nationale en 1958 et révèlent au monde les danses et percussions guinéennes."],
 ["v. 1961","Bembeya Jazz National","Né à Beyla, l'orchestre de Sékou « Diamond Fingers » Diabaté et du chanteur Aboubacar Demba Camara est l'un des plus célèbres d'Afrique."],
 ["1964","Ballet Djoliba","Seconde troupe nationale, école d'où sortira le maître du djembé Mamady Keïta."],
 ["Années 1960","Kélétigui et Balla","Issus du Syli Orchestre national, Kélétigui et ses Tambourinis et Balla et ses Balladins font danser Conakry au son des cuivres."],
 ["1961","Les Amazones de Guinée","Né au sein de la gendarmerie, c'est l'un des premiers orchestres entièrement féminins du continent."],
 ["1933 – 1977","Sory Kandia Kouyaté","La « voix d'or » de la tradition mandingue, griot et ambassadeur du répertoire épique."],
 ["1950 – 2020","Mory Kanté","Joueur de kora et chanteur, il triomphe dans le monde entier en 1987 avec « Yé ké yé ké »."],
 ["Djembé","Mamady Keïta et Famoudou Konaté","Ces deux maîtres percussionnistes ont fondé des écoles sur plusieurs continents et fait du djembé un instrument universel."]
];
const EAT=[
 ["Partout","Le riz gras","Riz cuit dans une sauce de tomate et d'huile, avec viande ou poisson : le plat des jours de fête."],
 ["Partout","Le kansiyé","Sauce d'arachide onctueuse servie sur le riz, avec viande ou poisson. On l'appelle aussi tiga dégué selon les régions."],
 ["Fouta / côte","Le lafidi","Riz accompagné de soumbara et de gombo, appelé fouti au Fouta-Djalon et marakhoulangni en Basse Guinée."],
 ["Moyenne Guinée","Le fonio","Petite céréale des hauts plateaux, cuite à la vapeur. Le Fouta produit environ 42 % du fonio national."],
 ["Côte","Le poisson braisé","Grillé sur la braise au bord de mer, relevé de piment et d'oignons, souvent avec des bananes plantains."],
 ["Boisson","Le gnamakoudji","Jus de gingembre frais, sucré et piquant, souvent parfumé au citron et à l'ananas."],
 ["Boisson","Le bissap","Infusion rouge rubis de fleurs d'hibiscus, servie glacée."],
 ["Douceur","Le dégué","Céréales mélangées à du lait caillé sucré, rafraîchissant après un repas épicé."],
 ["Kindia","Les fruits","Mangues, ananas et bananes : Kindia est le verger du pays, et la Basse Guinée fournit environ 30 % du riz national grâce à ses rizières de mangrove."],
 ["Guinée Forestière","La noix de cola","Partagée en signe d'accueil, de respect ou d'alliance, elle accompagne les visites, les mariages et les cérémonies."]
];
const BIOS=[["Haut-Niger","2002 · Haute Guinée",776550],["Badiar","2002 · Moyenne Guinée",505000],["Ziama","1980 · Guinée Forestière",237219],["Monts Nimba","1980 · Guinée Forestière",145200]];
const TENTATIVE=["Monts Nimba, paysage culturel","Massif du Fouta-Djalon","Case de couronnement des Almamy du Fouta-Djalon (Fougoumba)","Route de l'esclave en Afrique, segment de Timbo au Rio Pongo","Niani, cité médiévale","Parc national du Badiar","Paysage culturel bassari","Architecture vernaculaire et paysage culturel mandingue du Gbérédou et du Hamana"];
const MONTHS=["Janvier","Février","Mars","Avril","Mai","Juin","Juillet","Août","Septembre","Octobre","Novembre","Décembre"];
const CLIM={rain:[2.5,1.4,3.4,17.9,112.5,433.6,1082.6,1142.1,555.2,293.2,80,5.5],days:[0.3,0.2,0.5,2,8.5,19.2,26.4,28.2,23,17,5.2,0.4],tmax:[31.6,31.9,32.2,32.3,31.9,30.3,28.8,28.4,29.5,30.4,31.4,31.8],tmin:[22.3,23.2,24.1,24.6,24.6,23.6,23.1,23.1,23.2,23.2,24.1,23.3],
 tip:["Saison sèche et ciel dégagé : l'un des meilleurs mois. Harmattan possible ; les nuits peuvent descendre vers 10 °C à Labé.","Sec et chaud : idéal pour les îles de Loos, la randonnée au Fouta et la Haute Guinée.","Chaleur montante et poussière. Les cascades sont à leur plus bas débit.","Le mois le plus chaud à Conakry. Fin de la saison sèche : pensez à vous hydrater.","Premières pluies. Les pistes restent praticables et la végétation reverdit.","La saison des pluies s'installe. Prévoyez des marges sur les routes.","Plus d'un mètre de pluie à Conakry : déplacements difficiles, mais chutes spectaculaires.","Le mois le plus arrosé. Le Voile de la Mariée et les chutes du Fouta sont à leur apogée.","Pluies encore fortes ; paysages d'un vert intense, routes parfois coupées.","Les pluies faiblissent. Nature luxuriante, pistes encore abîmées.","Retour de la saison sèche, avec une nature encore verte : un excellent compromis.","Haute saison : temps sec, fêtes de fin d'année et festivals culturels."]};
const SEASONS=[["Basse Guinée",[0,0,0,0,1,2,2,2,2,2,1,0]],["Moyenne Guinée",[0,0,0,1,1,2,2,2,2,1,0,0]],["Haute Guinée",[0,0,0,0,1,2,2,2,2,1,0,0]],["Guinée Forestière",[0,0,1,1,2,2,2,2,2,2,1,0]]];
const ROADS=[["Kindia",2,4,"2 – 4 h"],["Mamou",4,6,"4 – 6 h"],["Labé",7,10,"7 – 10 h"],["Kankan",10,15,"10 – 15 h"],["N'Zérékoré",14,24,"1 jour et plus"]];
const ITINS=[
 ["islandaerial","4 jours","Côte et îles","Conakry, l'archipel de Loos et les cascades de Basse Guinée",[["J1","Conakry","Musée national de Sandervalia, grande mosquée Fayçal, cathédrale Sainte-Marie, marché de Madina."],["J2","Îles de Loos","Plages de Room et de Kassa ; sur Tamara, le phare et l'ancien pénitencier de Fotoba."],["J3","Dubréka","Les chutes de la Soumba et leur bassin naturel, à 4 km de la route nationale."],["J4","Kindia","Le Voile de la Mariée à Sèguèyah, puis le marché aux fruits avant le retour."]]],
 ["kambadaga","7 jours","Le Fouta-Djalon","Plateaux, falaises et cascades du château d'eau de l'Afrique de l'Ouest",[["J1","Conakry → Mamou","Par Coyah et Kindia, porte d'entrée du Fouta."],["J2","Dalaba","Station climatique d'altitude ; randonnée jusqu'à la chute de Ditinn."],["J3","Pita","Les chutes de Kinkon et de Kambadaga."],["J4","Labé","Capitale historique du Fouta, marchés et artisans du léppi."],["J5","Mali","La Dame de Mali et les falaises du mont Loura, point culminant du massif."],["J6","Fougoumba","La case de couronnement des Almamy et sa mosquée."],["J7","Timbo → Conakry","L'ancienne capitale de l'imamat, puis le retour."]]],
 ["nimba","10 jours","Mandingue et forêt","Sur les traces de l'empire du Mali, jusqu'aux monts Nimba",[["J1-2","Conakry → Kankan","Deux étapes par Mamou et Dabola ; la ville du Milo et sa mosquée."],["J3","Niani","Le site de la cité médiévale, sur le Sankarani."],["J4","Siguiri · Niagassola","Le pays de l'or, puis l'espace culturel du Sosso-Bala."],["J5","Kouroussa","Le Niger et l'enfance de Camara Laye."],["J6","Faranah","Le pays de la source du Niger."],["J7-8","Macenta","La forêt de Ziama, réserve de biosphère."],["J9-10","N'Zérékoré","Les chimpanzés de Bossou et les monts Nimba, patrimoine mondial."]]]
];
const SRCS=[
 ["INS — Résultats préliminaires du RGPH-4 (2026)","https://www.stat-guinee.org/images/Documents/Publications/INS/rapports_enquetes/RGPH-4/Resultats_preliminaires_rgph_4.pdf"],
 ["UNESCO — Patrimoine mondial, Guinée","https://whc.unesco.org/fr/etatsparties/gn"],
 ["UNESCO — Patrimoine culturel immatériel, Guinée","https://ich.unesco.org/fr/etat/guinee-GN"],
 ["OMM — Normales climatiques 1991-2020, Conakry","https://www.nodc.noaa.gov/archive/arc0216/0253808/2.2/data/0-data/Region-1-WMO-Normals-9120/Guinea/CSV/CONAKRY_61832.csv"],
 ["Ministère du Tourisme — Gastronomie","https://tourisme.gov.gn/en/decouvrir-la-guinee/gastronomie/"],
 ["Ministère du Tourisme — Artisanat","https://tourisme.gov.gn/decouvrir-la-guinee/artisanat/"],
 ["France Diplomatie — Conseils aux voyageurs","https://www.diplomatie.gouv.fr/fr/information-par-pays/guinee/conseils-aux-voyageurs/"],
 ["CDC — Santé des voyageurs, Guinée","https://wwwnc.cdc.gov/travel/destinations/traveler/none/guinea"],
 ["Protected Planet — Aires protégées de Guinée","https://www.protectedplanet.net/en/country/GIN"],
 ["Logistics Cluster — Réseau routier guinéen","https://lca.logcluster.org/23-guinea-road-network"]
];
'''
anchor = 'const MARQUEE=['
i = t.index(anchor)
j = t.index("\n", i)
t = t[:j + 1] + DATA + t[j + 1:]

# ------------------------------------------------------------------ JS
JS = r'''
/* --- v2: history, music, food, biosphere, climate, roads, itineraries, sources --- */
$("#hist").innerHTML=HIST.map(e=>`<div class="era rv"><div class="era-h"><b>${e[0]}</b><span>${e[1]}</span></div>${e[2].map(v=>`<div class="ev"><div class="d">${v[0]}</div><div><h4>${v[1]}</h4><p>${v[2]}</p></div></div>`).join("")}</div>`).join("");
$("#music").innerHTML=MUSIC.map(m=>`<div><div class="y">${m[0]}</div><h5>${m[1]}</h5><p>${m[2]}</p></div>`).join("");
$("#eat").innerHTML=EAT.map(f=>`<div><small>${f[0]}</small><h4>${f[1]}</h4><p>${f[2]}</p></div>`).join("");
const bmax=Math.max(...BIOS.map(b=>b[2]));
$("#hbars").innerHTML=BIOS.map(b=>`<div class="hb"><div class="t"><b>${b[0]}</b><span>${b[1]}</span></div><div class="track"><div class="fill" style="width:${(b[2]/bmax*100).toFixed(1)}%"></div></div><div class="v">${b[2].toLocaleString("fr-FR")} ha</div></div>`).join("");
$("#tentative").innerHTML=TENTATIVE.map(x=>`<li>${x}</li>`).join("");
const rmax=Math.max(...CLIM.rain),nf=v=>String(v).replace(".",",");
$("#clim").innerHTML=CLIM.rain.map((r,i)=>`<button aria-label="${MONTHS[i]} : ${nf(r)} mm"><span class="mm">${Math.round(r)}</span><span class="b" style="height:calc((100% - 46px)*${(r/rmax).toFixed(4)})"></span><span class="lab">${MONTHS[i].slice(0,3)}</span></button>`).join("");
$("#temps").innerHTML=CLIM.tmax.map((x,i)=>`<div><b>${Math.round(x)}°</b>${Math.round(CLIM.tmin[i])}°</div>`).join("");
$("#season").innerHTML=`<span></span>${MONTHS.map(m=>`<span class="hd">${m[0]}</span>`).join("")}`+SEASONS.map(s=>`<span class="rl">${s[0]}</span>${s[1].map((v,i)=>`<i class="s${v}" data-m="${i}" title="${s[0]}, ${MONTHS[i]}"></i>`).join("")}`).join("");
const setMonth=i=>{$$("#clim button").forEach((b,k)=>{b.classList.toggle("on",k===i);b.setAttribute("aria-pressed",k===i)});$$("#season i").forEach(c=>c.classList.toggle("cur",+c.dataset.m===i));
  $("#mbox").innerHTML=`<span class="eyebrow">Conakry · ${MONTHS[i]}</span><div class="mn" style="margin-top:16px">${MONTHS[i]}</div><div class="st"><div><b>${nf(CLIM.rain[i])} mm</b><span>Pluie</span></div><div><b>${nf(CLIM.days[i])}</b><span>Jours de pluie</span></div><div><b>${Math.round(CLIM.tmin[i])}–${Math.round(CLIM.tmax[i])} °C</b><span>Températures</span></div></div><p>${CLIM.tip[i]}</p>`};
$$("#clim button").forEach((b,i)=>b.addEventListener("click",()=>setMonth(i)));
setMonth(new Date().getMonth());
$("#tt").innerHTML=ROADS.map(r=>`<div class="row"><span>${r[0]}</span><div class="tr"><div class="rg" style="left:${r[1]/24*100}%;width:${(r[2]-r[1])/24*100}%"></div></div><span>${r[3]}</span></div>`).join("")+`<div class="ax"><span></span><div><span>0 h</span><span>6 h</span><span>12 h</span><span>18 h</span><span>24 h</span></div><span></span></div>`;
$("#itins").innerHTML=ITINS.map(it=>`<div class="itin"><div class="ph zoomable" data-zoom data-cap="${esc(it[2])}">${img(it[0],it[2])}</div><div class="b"><span class="dur">${it[1]}</span><h4>${it[2]}</h4><p class="sub">${it[3]}</p><ol>${it[4].map(d=>`<li data-d="${d[0]}"><b>${d[1]}</b>${d[2]}</li>`).join("")}</ol></div></div>`).join("");
$("#srcs").innerHTML=SRCS.map(s=>`<a href="${esc(s[1])}" target="_blank" rel="noopener">${s[0]}</a>`).join("");
'''
rep("\n/* static data-src images */", JS + "\n/* static data-src images */")

# ------------------------------------------------------------------ search + lightbox nav + rail buttons
JS2 = r'''
/* --- v2: site search --- */
const norm=s=>s.normalize("NFD").replace(/[̀-ͯ]/g,"").toLowerCase();
const secName=el=>{const s=el.closest("section,article");if(!s)return"";const h=s.querySelector(".idx,.eyebrow");return h?h.textContent.replace(/^\d+\s*—\s*/,"").trim():""};
let INDEX=null;
const buildIndex=()=>{const out=[],seen=new Set(),add=(t,s,el)=>{t=t.replace(/\s+/g," ").trim();if(!t||t.length<3)return;const k=t+"|"+s;if(seen.has(k))return;seen.add(k);out.push({t,s,el,n:norm(t+" "+s)})};
  $$(".pref").forEach(p=>{const h=p.querySelector("h4").childNodes[0].textContent.trim(),reg=p.closest(".region")?.querySelector("h2")?.textContent||"";add(h,"Préfecture · "+reg,p);p.querySelectorAll("li").forEach(li=>add(li.textContent,h+" · "+reg,li))});
  $$(".region h2,.section h2,.story h3,.card h4,.food h3,.son h3,.people h3,.ev h4,.music h5,.eat h4,.itin h4,.hb b,#tentative li,.crafts-reg h4,.mask-names span").forEach(el=>add(el.textContent,secName(el),el));
  return out};
const sx=$("#sx"),sxq=$("#sxq"),sxr=$("#sxr");let sxLast=null;
const openSx=()=>{INDEX=INDEX||buildIndex();sxLast=document.activeElement;sx.classList.add("on");document.body.style.overflow="hidden";setTimeout(()=>sxq.focus(),60)};
const closeSx=()=>{sx.classList.remove("on");document.body.style.overflow="";sxLast&&sxLast.focus&&sxLast.focus()};
const hl=(t,q)=>{const n=norm(t),i=n.indexOf(q);return i<0?esc(t):esc(t.slice(0,i))+"<mark>"+esc(t.slice(i,i+q.length))+"</mark>"+esc(t.slice(i+q.length))};
sxq.addEventListener("input",()=>{const q=norm(sxq.value.trim());if(q.length<2){sxr.innerHTML="";$("#sxhint").style.display="";return}
  const hits=INDEX.filter(e=>e.n.includes(q)).sort((a,b)=>norm(a.t).indexOf(q)-norm(b.t).indexOf(q)).slice(0,40);
  $("#sxhint").style.display=hits.length?"none":"";if(!hits.length)$("#sxhint").textContent="Aucun résultat. Essayez un autre mot.";
  sxr.innerHTML=hits.map((h,i)=>`<li><a href="#" data-i="${INDEX.indexOf(h)}">${hl(h.t,q)}<small>${esc(h.s)}</small></a></li>`).join("")});
sxr.addEventListener("click",e=>{const a=e.target.closest("a");if(!a)return;e.preventDefault();const el=INDEX[+a.dataset.i].el;closeSx();
  const tab=el.closest(".pane");if(tab&&!tab.classList.contains("on"))$(`#ptabs .tab[data-pane="${tab.id}"]`)?.click();
  const card=el.closest(".pref")||el;el.scrollIntoView({behavior:reduce?"auto":"smooth",block:"center"});
  card.classList.add("flash");if(el.tagName==="LI")el.classList.add("hit");setTimeout(()=>{card.classList.remove("flash");el.classList.remove("hit")},2600)});
sxq.addEventListener("keydown",e=>{if(e.key==="Enter"){sxr.querySelector("a")?.click()}if(e.key==="ArrowDown"){e.preventDefault();sxr.querySelector("a")?.focus()}});
sxr.addEventListener("keydown",e=>{const a=document.activeElement;if(e.key==="ArrowDown"){e.preventDefault();a.parentElement.nextElementSibling?.querySelector("a").focus()}if(e.key==="ArrowUp"){e.preventDefault();(a.parentElement.previousElementSibling?.querySelector("a")||sxq).focus()}});
$("#sxbtn").addEventListener("click",openSx);
$("#sx .x").addEventListener("click",closeSx);
sx.addEventListener("click",e=>{if(e.target===sx)closeSx()});
addEventListener("keydown",e=>{const typing=/INPUT|TEXTAREA/.test(document.activeElement.tagName);if(e.key==="/"&&!typing&&!sx.classList.contains("on")){e.preventDefault();openSx()}if(e.key==="Escape"&&sx.classList.contains("on"))closeSx()});

/* --- v2: mask rail buttons --- */
$("#mprev").addEventListener("click",()=>rail.scrollBy({left:-rail.clientWidth*.8,behavior:"smooth"}));
$("#mnext").addEventListener("click",()=>rail.scrollBy({left:rail.clientWidth*.8,behavior:"smooth"}));
'''
rep("\n/* --- lightbox --- */", "\n" + JS2 + "\n/* --- lightbox --- */")

rep('''document.addEventListener("click",e=>{const z=e.target.closest("[data-zoom]");if(!z)return;const i=z.querySelector("img");if(!i)return;lbi.src=i.src;lbi.alt=i.alt;lbc.textContent=z.dataset.cap||i.alt;lb.classList.add("on")});
const close=()=>lb.classList.remove("on");
lb.addEventListener("click",e=>{if(e.target!==lbi)close()});
addEventListener("keydown",e=>{if(e.key==="Escape"){close();document.body.classList.remove("menu-open")}});''',
'''let zs=[],zi=0;
const show=k=>{zi=(k+zs.length)%zs.length;const z=zs[zi],i=z.querySelector("img");lbi.src=i.src;lbi.alt=i.alt;lbc.textContent=`${z.dataset.cap||i.alt}  ·  ${zi+1} / ${zs.length}`};
document.addEventListener("click",e=>{const z=e.target.closest("[data-zoom]");if(!z||e.target.closest("#lb"))return;if(!z.querySelector("img"))return;zs=$$("[data-zoom]").filter(x=>x.querySelector("img")&&x.offsetParent);zi=Math.max(0,zs.indexOf(z));show(zi);lb.classList.add("on");$("#lb .x").focus()});
const close=()=>lb.classList.remove("on");
$("#lb .pv").addEventListener("click",e=>{e.stopPropagation();show(zi-1)});
$("#lb .nx").addEventListener("click",e=>{e.stopPropagation();show(zi+1)});
lb.addEventListener("click",e=>{if(e.target===lb||e.target.closest(".x"))close()});
addEventListener("keydown",e=>{if(lb.classList.contains("on")){if(e.key==="ArrowRight")show(zi+1);if(e.key==="ArrowLeft")show(zi-1)}if(e.key==="Escape"){close();document.body.classList.remove("menu-open")}});''')

P.write_text(t, encoding="utf-8")
print("patched OK")
