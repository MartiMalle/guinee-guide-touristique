/* ---------- Voyage pratique: traveller's toolbox (budget, currency, bush taxis, Loos boats,
   checklist, accessibility), emergency button and itineraries on the map ---------- */
(()=>{
const VD=@@VDATA@@;
const FIX={date:"16 décembre 2026",EUR:9555.10,USD:8902.54};
const fmt=n=>Math.round(n).toLocaleString("fr-FR");
const gnf=n=>fmt(Math.round(n/1000)*1000)+" GNF";
const rng=(a,b,f=gnf)=>a===b?f(a):`${f(a).replace(/ GNF$/,"")} – ${f(b)}`;
/* tiny markdown: **bold**, paragraphs and "- " bullet lists */
const md=s=>esc(s).replace(/\*\*(.+?)\*\*/g,"<b>$1</b>").split(/\n{2,}/).map(block=>{
  const lines=block.split("\n"),items=lines.filter(l=>l.startsWith("- ")).map(l=>`<li>${l.slice(2)}</li>`).join(""),text=lines.filter(l=>l.trim()&&!l.startsWith("- ")).join("<br>");
  return (text?`<p>${text}</p>`:"")+(items?`<ul>${items}</ul>`:"")}).join("");
const NOTE="Repères 2025-2026 tirés de guides de voyage et d'avis officiels : ce ne sont pas des tarifs garantis. Faites toujours confirmer le prix avant de payer.";

/* ---------- 1. budget simulator ---------- */
const STY={
  simple:{l:"Simple",room:[5e5,9e5],eat:[68e3,158e3],city:[1e4,4e4]},
  moyen:{l:"Confort",room:[9e5,2e6],eat:[138e3,338e3],city:[3e4,1e5]},
  haut:{l:"Haut de gamme",room:[25e5,5e6],eat:[208e3,518e3],city:[6e4,2e5]}};
const LEG=[8e4,25e4],CAR=[72e4,116e4],GUIDE=[1e5,4e5],VISIT=[2e4,5e4],PHONE=[55e3,19e4];
const num=(id,v,min,max,lab,unit)=>`<label class="vb-f"><span>${lab}</span><span class="vb-n"><button type="button" data-d="-1" aria-label="Moins">−</button><input type="number" id="${id}" value="${v}" min="${min}" max="${max}" inputmode="numeric"><button type="button" data-d="1" aria-label="Plus">+</button></span><small>${unit}</small></label>`;
const budgetHtml=()=>`<div class="vb">
  <form class="vb-in" id="vb-form" onsubmit="return false">
    ${num("vb-days",10,1,60,"Durée du séjour","jours")}${num("vb-pax",2,1,12,"Voyageurs","personnes")}
    <fieldset class="vb-seg"><legend>Style de séjour</legend>${Object.entries(STY).map(([k,s],i)=>`<label><input type="radio" name="vb-sty" value="${k}"${i===1?" checked":""}><span>${s.l}</span></label>`).join("")}</fieldset>
    <fieldset class="vb-seg"><legend>Entre les villes</legend><label><input type="radio" name="vb-mode" value="brousse" checked><span>Taxis-brousse</span></label><label><input type="radio" name="vb-mode" value="car"><span>Voiture avec chauffeur</span></label></fieldset>
    ${num("vb-legs",3,0,20,"Grands trajets","étapes (ou jours de route)")}${num("vb-guide",2,0,60,"Jours avec un guide local","jours")}${num("vb-visits",4,0,40,"Visites payantes","sites, musées, parcs")}
  </form>
  <div class="vb-out" aria-live="polite"><span class="eyebrow">Estimation du séjour</span><div class="vb-tot" id="vb-tot"></div><div class="vb-conv" id="vb-conv"></div><div class="vb-pp" id="vb-pp"></div><div class="vb-bars" id="vb-bars"></div><p class="small muted">${NOTE} Hébergement par chambre double (prix de Conakry, souvent un peu moins cher en région) ; voiture : un véhicule pour quatre voyageurs, carburant à confirmer avec le loueur.</p></div>
</div>`;
function budget(){
  const f=$("#vb-form"),v=id=>Math.max(0,+f.querySelector("#"+id).value||0),days=Math.max(1,v("vb-days")),pax=Math.max(1,v("vb-pax")),
    s=STY[f.querySelector("[name=vb-sty]:checked").value],car=f.querySelector("[name=vb-mode]:checked").value==="car",legs=v("vb-legs"),
    rooms=Math.ceil(pax/2),nights=Math.max(1,days-1),veh=Math.ceil(pax/4);
  const P=[["Hébergement",s.room.map(x=>x*rooms*nights)],["Repas et eau",s.eat.map(x=>x*pax*days)],["Transports en ville",s.city.map(x=>x*pax*days)],
    [car?"Voiture avec chauffeur":"Taxis-brousse",car?CAR.map(x=>x*legs*veh):LEG.map(x=>x*legs*pax)],["Guide local",GUIDE.map(x=>x*v("vb-guide"))],
    ["Visites et entrées",VISIT.map(x=>x*v("vb-visits")*pax)],["Carte SIM et données",PHONE.map(x=>x*pax)]].filter(p=>p[1][1]>0);
  const lo=P.reduce((a,p)=>a+p[1][0],0),hi=P.reduce((a,p)=>a+p[1][1],0),max=Math.max(...P.map(p=>p[1][1]));
  $("#vb-tot").innerHTML=`${fmt(Math.round(lo/1e5)/10)} – ${fmt(Math.round(hi/1e5)/10)} <small>millions de GNF</small>`;
  $("#vb-conv").textContent=`≈ ${fmt(lo/FIX.EUR)} – ${fmt(hi/FIX.EUR)} € · ${fmt(lo/FIX.USD)} – ${fmt(hi/FIX.USD)} $`;
  $("#vb-pp").textContent=`Soit ${rng(lo/pax/days,hi/pax/days)} par personne et par jour (≈ ${fmt(lo/pax/days/FIX.EUR)} – ${fmt(hi/pax/days/FIX.EUR)} €).`;
  $("#vb-bars").innerHTML=P.map(p=>`<div class="vb-bar"><span>${p[0]}</span><i><b style="left:${p[1][0]/max*100}%;width:${(p[1][1]-p[1][0])/max*100}%"></b></i><small>${rng(p[1][0],p[1][1])}</small></div>`).join("");
}

/* ---------- 2. currency converter ---------- */
const convHtml=()=>`<div class="vc">
  <div class="vc-row">${[["GNF","Franc guinéen"],["EUR","Euro"],["USD","Dollar américain"]].map(c=>`<label class="vc-f"><small>${c[1]}</small><span><input type="text" inputmode="decimal" id="vc-${c[0]}" data-c="${c[0]}" autocomplete="off"><b>${c[0]}</b></span></label>`).join("")}</div>
  <div class="map-ctl vc-q" role="group" aria-label="Montants courants">${[5e3,2e4,5e4,1e5,5e5,1e6].map(n=>`<button type="button" data-g="${n}">${fmt(n)} GNF</button>`).join("")}</div>
  <p class="vc-bills" id="vc-bills" aria-live="polite"></p>
  <div class="grid3" style="margin-top:34px">
    <div class="card"><span class="ic">Taux de référence</span><p>Fixing de la Banque centrale de la République de Guinée du ${FIX.date} : 1 € = ${FIX.EUR.toLocaleString("fr-FR")} GNF ; 1 $ = ${FIX.USD.toLocaleString("fr-FR")} GNF. Le taux du guichet peut différer : vérifiez le cours du jour avant de changer.</p></div>
    <div class="card"><span class="ic">Billets</span><p>Le plus gros billet vaut 20 000 GNF : un million de francs représente cinquante billets. Prévoyez une pochette et demandez des coupures en bon état.</p></div>
    <div class="card"><span class="ic">À la sortie du pays</span><p>Il est interdit de quitter la Guinée avec plus de 100 000 GNF en espèces. Les sommes de plus de 10 000 € ou 10 000 $ doivent être déclarées.</p></div>
  </div></div>`;
const parseN=s=>+String(s).replace(/\s| | /g,"").replace(",",".")||0;
function convert(from,val){const g=from==="GNF"?val:val*FIX[from];
  ["GNF","EUR","USD"].filter(c=>c!==from).forEach(c=>{$("#vc-"+c).value=c==="GNF"?fmt(g):(g/FIX[c]).toLocaleString("fr-FR",{maximumFractionDigits:2})});
  const b=Math.ceil(g/2e4);$("#vc-bills").textContent=g>0?`${fmt(g)} GNF ≈ ${fmt(b)} billet${b>1?"s":""} de 20 000 GNF.`:""}

/* ---------- 3. bush taxis ---------- */
const LINES=[["Kindia","2 – 4 h","25 000 – 50 000"],["Mamou","4 – 7 h","80 000 – 120 000"],["Dalaba, Pita","Par Mamou ; correspondance probable",null],["Labé","7 – 10 h","160 000 – 250 000"],
  ["Boké, Kamsar","Environ une journée (4 h en voiture jusqu'à Kamsar)",null],["Faranah","9 – 12 h, par Mamou et Dabola","200 000 – 350 000"],["Kankan","10 – 15 h, souvent davantage",null],
  ["Siguiri, Kissidougou, Guéckédou","Une journée et plus",null],["Macenta, N'Zérékoré","Une journée et plus ; plusieurs jours en saison des pluies",null]];
const URB=[["Taxi partagé (une place, en ville)","2 000 – 5 000"],["Moto-taxi","3 000 – 10 000"],["Taxi privé, course courte","15 000 – 70 000"],["Voiture avec chauffeur, par jour","720 000 – 1 160 000"],["Essence, le litre","12 000"]];
const brousseHtml=()=>`<div class="grid2" style="align-items:start">
  <div><h4 class="vt-h">Depuis Conakry, par place</h4><table class="vt"><thead><tr><th>Destination</th><th>Durée</th><th>Prix indicatif</th></tr></thead><tbody>${LINES.map(l=>`<tr><td>${l[0]}</td><td>${l[1]}</td><td>${l[2]?l[2]+" GNF":`<span class="muted">non confirmé</span>`}</td></tr>`).join("")}</tbody></table>
  <h4 class="vt-h" style="margin-top:40px">En ville et à la journée</h4><table class="vt"><tbody>${URB.map(u=>`<tr><td>${u[0]}</td><td>${u[1]} GNF</td></tr>`).join("")}</tbody></table><p class="small muted" style="margin-top:14px">${NOTE}</p></div>
  <div>${VD.brousse.map(t=>`<div class="card" style="margin-bottom:14px"><span class="ic">${esc(t[0])}</span><p>${esc(t[1])}</p></div>`).join("")}</div></div>
  <h4 class="vt-h" style="margin-top:60px">Les gares routières de Conakry</h4><div class="vg">${VD.gares.map(g=>`<details class="vg-it"><summary><b>${esc(g[0])}</b><span>${/^Aucun/.test(g[1])?"non confirmée":"départs signalés"}</span></summary><p>${esc(g[1])}</p><p class="muted">${esc(g[2])}</p></details>`).join("")}</div>`;

/* ---------- 4. Loos islands ---------- */
const loosHtml=()=>`<p class="lead" style="max-width:820px">Pirogues motorisées depuis Boulbinet, à Kaloum. Il n'existe pas d'horaire public : on part le matin, quand l'embarcation est pleine, et l'on convient du retour avec l'équipage.</p>
  <div class="grid3" style="margin-top:36px">${VD.loos.map(l=>`<div class="card"><span class="ic">${l.confirme?"Liaison signalée":"Liaison à confirmer"}</span><h4>${esc(l.ile)}</h4><ul><li><b>Départ</b> · ${esc(l.depart)}</li><li><b>Durée</b> · ${esc(l.duree)}</li><li><b>Horaires</b> · ${esc(l.horaires)}</li><li><b>Prix</b> · ${esc(l.prix||"Aucun tarif fiable trouvé ; location d'une embarcation à négocier.")}</li></ul></div>`).join("")}</div>
  <div class="grid2" style="margin-top:22px">${VD.loosTips.map(t=>`<div class="card"><span class="ic">${esc(t[0])}</span><p>${esc(t[1])}</p></div>`).join("")}</div>
  <p style="margin-top:26px"><a class="gold" href="#conakry" data-city="conakry">Voir Boulbinet et les îles sur le plan de Conakry →</a></p>`;

/* ---------- 5. checklist ---------- */
const CHK=[["Documents",[["pass","Passeport valable plus de six mois après le retour"],["evisa","eVisa obtenu et reçu imprimé","p-visa"],["ret","Billet retour confirmé"],["pc","Permis de conduire international, si vous louez une voiture"],["copies","Copies numériques et papier des documents, séparées des originaux"]]],
  ["Santé",[["fj","Certificat international de vaccination contre la fièvre jaune (obligatoire), en cabine","p-health"],["palu","Consultation pour la prévention du paludisme"],["trousse","Trousse de soins, traitements et ordonnances"],["assu","Assurance couvrant soins, hospitalisation et rapatriement"],["assun","Numéro d'assistance et de contrat enregistrés et notés sur papier"]]],
  ["Argent et téléphone",[["cash","Espèces en euros ou en dollars, coupures en bon état"],["banque","Banque prévenue du voyage ; plafonds de carte vérifiés"],["sim","Téléphone débloqué pour une carte SIM locale"],["urg","Numéros d'urgence enregistrés hors ligne"]]],
  ["Dans la valise",[["adapt","Adaptateur pour prises C, F ou K (220 V)"],["batt","Batterie externe et lampe rechargeable"],["moust","Répulsif, vêtements longs et clairs"],["pluie","Vêtements de pluie entre juin et octobre"]]],
  ["Avant de partir",[["amb","Inscription auprès de son ambassade ou de son service consulaire","p-emb"],["heb","Première nuit réservée et adresse notée"],["iti","Itinéraire partagé avec un proche"],["off","Ce guide enregistré pour une lecture hors ligne"]]]];
const CKEY="gn-checklist";
const ckState=()=>{try{return JSON.parse(localStorage.getItem(CKEY)||"{}")}catch{return {}}};
const ckSave=s=>{try{localStorage.setItem(CKEY,JSON.stringify(s))}catch{/* storage unavailable: progress lasts for this visit */}};
const ckHtml=()=>{const s=ckState();return `<div class="vk-top"><div class="vk-prog"><i id="vk-bar"></i></div><span id="vk-n" aria-live="polite"></span><button type="button" class="tab" id="vk-print">Imprimer</button><button type="button" class="tab" id="vk-reset">Tout décocher</button></div>
  <div class="vk">${CHK.map(g=>`<fieldset class="vk-g"><legend>${g[0]}</legend>${g[1].map(i=>`<label class="vk-i"><input type="checkbox" data-k="${i[0]}"${s[i[0]]?" checked":""}><span>${i[1]}${i[2]?` <a href="#pratique" class="gold" data-open-pane="${i[2]}">détails</a>`:""}</span></label>`).join("")}</fieldset>`).join("")}</div>
  <p class="small muted">Vos coches restent enregistrées dans ce navigateur.</p>`};
function ckCount(){const b=$$(".vk input"),n=b.filter(x=>x.checked).length;$("#vk-bar").style.width=n/b.length*100+"%";$("#vk-n").textContent=`${n} sur ${b.length}`}

/* ---------- 6. accessibility ---------- */
const pmrHtml=()=>`<div class="vp">${VD.pmr.map((r,i)=>`<details class="vg-it"${i<2?" open":""}><summary><b>${esc(r[0])}</b></summary><div class="vp-b">${md(r[1])}</div></details>`).join("")}</div>`;

/* ---------- toolbox tabs ---------- */
const TABS=[["v-bud","Budget du séjour",budgetHtml],["v-conv","Convertisseur",convHtml],["v-brousse","Taxis-brousse",brousseHtml],["v-loos","Îles de Loos",loosHtml],["v-chk","Avant le départ",ckHtml],["v-pmr","Mobilité réduite",pmrHtml]];
const host=$("#vtool");
if(host){
  host.innerHTML=`<div class="tabs" role="tablist" id="vtabs">${TABS.map((t,i)=>`<button class="tab${i?"":" on"}" role="tab" aria-selected="${!i}" aria-controls="${t[0]}" id="${t[0]}-t" data-v="${t[0]}">${t[1]}</button>`).join("")}</div>`+
    TABS.map((t,i)=>`<div class="vpane${i?"":" on"}" id="${t[0]}" role="tabpanel" aria-labelledby="${t[0]}-t">${t[2]()}</div>`).join("");
  $("#vtabs").addEventListener("click",e=>{const b=e.target.closest("[data-v]");if(!b)return;$$("#vtabs .tab").forEach(x=>{const on=x===b;x.classList.toggle("on",on);x.setAttribute("aria-selected",on)});$$("#vtool .vpane").forEach(p=>p.classList.toggle("on",p.id===b.dataset.v))});
  const f=$("#vb-form");f.addEventListener("input",budget);
  f.addEventListener("click",e=>{const b=e.target.closest("[data-d]");if(!b)return;const inp=b.parentElement.querySelector("input");inp.value=Math.min(+inp.max,Math.max(+inp.min,(+inp.value||0)+ +b.dataset.d));budget()});budget();
  $$(".vc-f input").forEach(i=>i.addEventListener("input",()=>convert(i.dataset.c,parseN(i.value))));
  $(".vc-q").addEventListener("click",e=>{const b=e.target.closest("[data-g]");if(!b)return;$("#vc-GNF").value=fmt(+b.dataset.g);convert("GNF",+b.dataset.g)});
  $("#vc-EUR").value="100";convert("EUR",100);
  $(".vk").addEventListener("change",e=>{const c=e.target.closest("[data-k]");if(!c)return;ckSave({...ckState(),[c.dataset.k]:c.checked});ckCount()});
  $("#vk-reset").addEventListener("click",()=>{$$(".vk input").forEach(x=>x.checked=false);ckSave({});ckCount()});
  $("#vk-print").addEventListener("click",()=>{document.body.classList.add("print-chk");window.print();setTimeout(()=>document.body.classList.remove("print-chk"),500)});ckCount();
  document.addEventListener("click",e=>{const a=e.target.closest("[data-open-pane]");if(a)setTimeout(()=>$("#ptabs").scrollIntoView({behavior:reduce?"auto":"smooth",block:"start"}),50)});
}

/* ---------- emergency button, on every screen ---------- */
const tel=n=>"tel:"+(n.length<=3?n:"+224"+n.replace(/\s/g,""));
const SOS=[["Gendarmerie nationale","122","Numéro vert, pour une agression ou une situation de détresse."],["Sapeurs-pompiers","18","Incendie, accident, secours."],["Police","117","Numéro signalé par des sources étrangères, à vérifier sur place."]];
document.body.insertAdjacentHTML("beforeend",`<button class="sos-b" id="sos-b" aria-haspopup="dialog"><span aria-hidden="true">SOS</span> Urgences</button>
<dialog class="sos" id="sos" aria-labelledby="sos-h"><button class="x" aria-label="Fermer"></button><span class="eyebrow">En cas d'urgence</span><h3 id="sos-h" class="h-display h-s" style="margin:14px 0 22px">Appeler <em class="gold">en un geste</em></h3>
<div class="sos-l">${SOS.map(s=>`<a class="sos-c" href="${tel(s[1])}"><b>${s[1]}</b><span>${s[0]}<small>${s[2]}</small></span></a>`).join("")}</div>
<h5 class="sos-t">Hôpitaux publics</h5><div class="sos-h">${HOSPITALS.map(h=>`<a href="${tel(h[2])}"><span>${esc(h[0])}<small>${esc(h[1])}</small></span><b>${h[2]}</b></a>`).join("")}</div>
<p class="small muted" style="margin-top:18px">Il n'existe pas de numéro national confirmé pour le SAMU. Le réseau mobile peut être aléatoire : demandez à votre hébergement les numéros qui fonctionnent dans la zone. Votre ambassade : <a class="gold" href="#pratique" data-open-pane="p-emb" data-sos-close>liste des ambassades</a>.</p></dialog>`);
const sos=$("#sos");$("#sos-b").addEventListener("click",()=>sos.showModal());
sos.addEventListener("click",e=>{if(e.target===sos||e.target.closest(".x,[data-sos-close]"))sos.close()});

/* ---------- itineraries drawn on the national map ---------- */
const STOPS=[["Conakry","Coyah","Kindia"],["Conakry","Dubréka","Kindia"],["Conakry","Kindia","Mamou","Dalaba","Pita","Labé","Mali","Timbo","Mamou","Kindia","Conakry"],["Conakry","Mamou","Dabola","Kankan","Niani","Siguiri","Niagassola","Kouroussa","Faranah","Macenta","N'Zérékoré","Bossou"],
  ["Conakry","Kindia","Mamou","Dalaba","Pita","Labé","Mali","Labé","Mamou","Dabola","Kouroussa","Kankan","Siguiri","Niagassola","Siguiri","Kankan","Kissidougou","Guéckédou","Macenta","N'Zérékoré","Bossou"]];
const PLACES=Object.values(GEO.places).flat();
const at=n=>{const p=prefGeo[n];if(p)return [p.lx,p.ly];const s=GEO.subs.find(x=>x.n===n);if(s)return [s.lx,s.ly];const q=PLACES.find(x=>x[2]===n);return q?[q[0],q[1]]:null};
function drawItin(i){gsvg.querySelectorAll(".m-itin").forEach(e=>e.remove());if(i<0){$("#itin-note")?.remove();return}
  const pts=STOPS[i].map(n=>[n,at(n)]).filter(p=>p[1]),seen=new Set(),sym=gsvg.querySelector(".m-sym");if(!sym||!pts.length)return;
  const line=`<polyline class="m-itin" points="${pts.map(p=>p[1].join(",")).join(" ")}"/>`;
  const dots=pts.filter(p=>!seen.has(p[0])&&seen.add(p[0])).map((p,k)=>`<g class="z m-itin m-itn" data-x="${p[1][0]}" data-y="${p[1][1]}"><circle r="9"/><text dy="3.6">${k+1}</text><text class="lb" x="13" dy="4">${esc(p[0])}</text></g>`).join("");
  sym.insertAdjacentHTML("afterbegin",line);sym.insertAdjacentHTML("beforeend",dots);
  const xs=pts.map(p=>p[1][0]),ys=pts.map(p=>p[1][1]);
  let note=$("#itin-note");if(!note){gcan.insertAdjacentHTML("beforeend",`<div class="itin-note" id="itin-note"><span></span><button type="button" aria-label="Effacer l'itinéraire">×</button></div>`);note=$("#itin-note");note.querySelector("button").addEventListener("click",()=>{drawItin(-1);zoomTo(FULL,null)})}
  note.querySelector("span").textContent="Itinéraire · "+ITINS[i][2];
  gcan.scrollIntoView({behavior:reduce?"auto":"smooth",block:"center"});
  setTimeout(()=>zoomTo(padView([Math.min(...xs),Math.min(...ys),Math.max(...xs),Math.max(...ys)],.12),null),reduce?0:500)}
$$("#itins .itin .b").forEach((b,i)=>{if(STOPS[i])b.insertAdjacentHTML("beforeend",`<button type="button" class="itin-map" data-it="${i}">Voir le trajet sur la carte →</button>`)});
$("#itins").addEventListener("click",e=>{const b=e.target.closest("[data-it]");if(b)drawItin(+b.dataset.it)});
})();
