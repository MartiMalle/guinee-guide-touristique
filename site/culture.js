/* ===== Récits et culture: timeline, portraits, recipes, read-aloud, and every story anchored to the maps and place sheets =====
   Inlined by build.py at the end of the app script; uses the app's helpers ($, $$, esc, nrm, img, INFO, SITES, openSite, host, unz, PK, GEO, RCOL). */
let CUL=null;
try{CUL=PK.cul?JSON.parse(new TextDecoder().decode(await unz(PK.cul))):null}catch(err){CUL=null}
if(CUL){
INFO.leg={...CUL.leg,...INFO.leg};
const REGN={basse:"Basse Guinée",moyenne:"Moyenne Guinée",haute:"Haute Guinée",forestiere:"Guinée Forestière"};
const FETEG=["Fêtes nationales et religieuses","Basse Guinée","Moyenne Guinée","Haute Guinée","Guinée Forestière"];
const MOIS=["Janvier","Février","Mars","Avril","Mai","Juin","Juillet","Août","Septembre","Octobre","Novembre","Décembre"];
const IUCN={CR:"En danger critique",EN:"En danger",VU:"Vulnérable",NT:"Quasi menacé",LC:"Préoccupation mineure"};
const srcs=a=>a&&a.length?`<div class="cu-src">Sources : ${a.map(u=>`<a href="${esc(u)}" target="_blank" rel="noopener">${esc(host(u))}</a>`).join("")}</div>`:"";
const regOf=t=>{const n=nrm(t);return["basse","moyenne","haute","forestiere"].filter(k=>n.includes(k==="forestiere"?"forest":k))};

/* --- read aloud with the device's French voice (speechSynthesis): works offline, no recording needed --- */
const TTS=(()=>{const ok="speechSynthesis" in window&&"SpeechSynthesisUtterance" in window;let cur=null;
  const voice=()=>{const v=ok?speechSynthesis.getVoices():[];return v.find(x=>/^fr[-_]FR/i.test(x.lang))||v.find(x=>/^fr/i.test(x.lang))||null};
  const label=(b,on)=>{b.classList.toggle("on",on);b.setAttribute("aria-pressed",String(on));b.querySelector("span").textContent=on?"Arrêter":"Écouter"};
  const stop=()=>{if(!ok)return;speechSynthesis.cancel();if(cur)label(cur,false);cur=null};
  const play=(btn,text)=>{if(!ok||!text)return;if(cur===btn){stop();return}stop();cur=btn;label(btn,true);
    const parts=text.replace(/\s+/g," ").match(/[^.!?…]+[.!?…»]*\s*/g)||[text],v=voice();
    parts.forEach((p,i)=>{const u=new SpeechSynthesisUtterance(p.trim());u.lang="fr-FR";u.rate=.96;if(v)u.voice=v;u.onerror=()=>{if(cur===btn){label(btn,false);cur=null}};
      if(i===parts.length-1)u.onend=()=>{if(cur===btn){label(btn,false);cur=null}};speechSynthesis.speak(u)})};
  return{ok,play,stop}})();
const lsn=()=>TTS.ok?`<button type="button" class="lsn" aria-pressed="false" title="Lecture à voix haute par la voix française de votre appareil"><i aria-hidden="true"></i><span>Écouter</span></button>`:"";
document.addEventListener("click",e=>{const b=e.target.closest(".lsn");if(!b)return;const root=b.closest(".sayable");
  if(root)TTS.play(b,[...root.querySelectorAll(".say")].map(x=>x.textContent.trim()).filter(Boolean).join(". "))});
addEventListener("pagehide",TTS.stop);

/* --- shared modal (portraits, species, festivals) --- */
const cmod=$("#cmod"),cmb=$("#cmod .cm-b");
const openMod=html=>{TTS.stop();cmb.innerHTML=html;cmb.scrollTop=0;if(!cmod.open)cmod.showModal();cmod.querySelector(".x").focus()};
cmod.addEventListener("close",TTS.stop);
cmod.addEventListener("click",e=>{if(e.target===cmod||e.target.closest(".x"))cmod.close()});
const modBody=(kick,title,meta,lead,paras,extra,src)=>`<div class="sayable"><span class="cm-k">${kick}</span><h3 class="say">${esc(title)}</h3>${meta?`<p class="cm-meta">${meta}</p>`:""}${lsn()}
  ${lead?`<p class="cm-lead say">${esc(lead)}</p>`:""}${paras.map(p=>`<p class="say">${esc(p)}</p>`).join("")}${extra||""}${srcs(src)}</div>`;

/* --- fiche: read-aloud button, and a call for stories where none is written --- */
const prevReport=window.__report;
window.__report=x=>{if(prevReport)prevReport(x);const f=$("#fiche");if(!f)return;
  $("#fiche-t").classList.add("say");$$("#fiche .f-text p,#fiche .f-story p,#fiche .f-legs b,#fiche .f-legs p").forEach(p=>p.classList.add("say"));
  f.classList.add("sayable");
  $("#fiche .f-lsn")?.remove();if(TTS.ok)$("#fiche .f-text").insertAdjacentHTML("beforebegin",`<div class="f-lsn">${lsn()}<small>Lecture à voix haute de la fiche et de ses récits</small></div>`);
  const lg=$("#fiche .f-legs");if(!INFO.leg[x.i]){lg.style.display="";lg.innerHTML=`<h4>Légendes et récits</h4><div class="lg-call"><p>Aucune légende écrite n'a encore été trouvée pour ce lieu : elle vit dans la mémoire des anciens et des griots. Vous la connaissez ? Racontez-la, nous l'ajouterons après vérification.</p><button type="button" class="f-rep-btn lg-tell">Raconter un récit</button></div>`;
    lg.querySelector(".lg-tell").addEventListener("click",()=>{const fm=$("#fiche .f-rep-form");if(!fm)return;fm.hidden=false;fm.t.value="Proposer une légende ou un récit sur ce lieu";fm.m.placeholder="Le récit tel qu'on vous l'a raconté, et par qui (village, conteur, sans nom de personne privée si elle ne le souhaite pas).";fm.scrollIntoView({behavior:"smooth",block:"center"});fm.m.focus({preventScroll:true})})}};
["#fiche .x","#fiche .f-scrim"].forEach(s=>$(s)?.addEventListener("click",TTS.stop));

/* --- 11. interactive timeline --- */
const PER=Object.fromEntries(CUL.per),PKEYS=CUL.per.map(p=>p[0]);
const SEG=[[-10000,0],[700,.08],[1500,.25],[1800,.38],[1958,.66],[1984,.79],[2026,1]];
const pos=a=>{for(let i=1;i<SEG.length;i++){const[a0,x0]=SEG[i-1],[a1,x1]=SEG[i];if(a<=a1)return x0+(x1-x0)*Math.max(0,(a-a0)/(a1-a0))}return 1};
const fr=$("#frise");
if(fr){fr.querySelector(".fr-chips").innerHTML=`<button class="chip on" data-p="">Toutes les périodes</button>`+CUL.per.map(([k,l])=>`<button class="chip" data-p="${k}"><i class="pd ${k}"></i>${l}</button>`).join("");
  fr.querySelector(".fr-axis").innerHTML=`<div class="fr-line"></div>${["Préhistoire|-10000","700|700","1500|1500","1800|1800","1958|1958","1984|1984","2026|2026"].map(t=>{const[l,a]=t.split("|");return`<span class="fr-tick" style="left:${(pos(+a)*100).toFixed(2)}%">${l}</span>`}).join("")}${CUL.ev.map((e,i)=>`<button class="fr-dot ${e.p}" style="left:${(pos(e.a)*100).toFixed(2)}%" data-i="${i}" title="${esc(e.d+" — "+e.t)}" aria-label="${esc(e.d+" — "+e.t)}"></button>`).join("")}`;
  fr.querySelector(".fr-list").innerHTML=CUL.ev.map((e,i)=>`<li class="fr-ev sayable" id="ev-${i}" data-p="${e.p}" data-k="${esc(nrm(e.d+" "+e.t+" "+e.x))}">
    <button class="fr-h" aria-expanded="false"><span class="fr-d">${esc(e.d)}</span><b class="say cu-idx">${esc(e.t)}</b><i class="pd ${e.p}" title="${esc(PER[e.p]||"")}"></i></button>
    <div class="fr-b" hidden><p class="say">${esc(e.x)}</p><div class="fr-f"><span class="fr-pl">${esc(PER[e.p]||"")}</span>${lsn()}</div>${srcs(e.s)}</div></li>`).join("");
  let fp="",fq="";const fcount=fr.querySelector(".fr-n");
  const ffilter=()=>{let n=0;$$(".fr-ev",fr).forEach(li=>{const on=(!fp||li.dataset.p===fp)&&(!fq||li.dataset.k.includes(fq));li.hidden=!on;if(on)n++});
    $$(".fr-dot",fr).forEach(d=>{const e=CUL.ev[+d.dataset.i];d.classList.toggle("off",!!fp&&e.p!==fp)});fcount.textContent=`${n} repère${n>1?"s":""}`};
  const toggle=(li,open)=>{const b=li.querySelector(".fr-h"),body=li.querySelector(".fr-b");open=open??body.hidden;body.hidden=!open;b.setAttribute("aria-expanded",String(open));li.classList.toggle("open",open)};
  fr.addEventListener("click",e=>{const c=e.target.closest(".fr-chips .chip");if(c){fp=c.dataset.p;$$(".fr-chips .chip",fr).forEach(x=>x.classList.toggle("on",x===c));ffilter();return}
    const h=e.target.closest(".fr-h");if(h){toggle(h.closest(".fr-ev"));return}
    const d=e.target.closest(".fr-dot");if(d){const li=$("#ev-"+d.dataset.i);if(li.hidden){fp="";fq="";fr.querySelector("input").value="";$$(".fr-chips .chip",fr).forEach((x,j)=>x.classList.toggle("on",!j));ffilter()}
      toggle(li,true);li.scrollIntoView({behavior:reduce?"auto":"smooth",block:"center"});li.classList.add("flash");setTimeout(()=>li.classList.remove("flash"),1800)}});
  fr.querySelector("input").addEventListener("input",e=>{fq=nrm(e.target.value.trim());ffilter()});ffilter()}

/* --- 12. portraits of great figures --- */
const LINK={"Soundiata Keïta":"Soundiata Keïta","Almamy Samory Touré":"Samory Touré","Alpha Yaya Diallo":"Alfa Yaya Diallo","Camara Laye":"Camara Laye","Hadja Aïssatou M. Bangoura":"Hadja Mafory Bangoura"};
const FIG=Object.fromEntries(CUL.fig.map((f,i)=>[f.n,i]));
const figHtml=f=>modBody("Portrait",f.n,esc(f.d),f.z,f.p,f.l.length?`<h4 class="cm-h">Lieux de mémoire en Guinée</h4><ul class="cm-ul">${f.l.map(l=>`<li>${esc(l)}</li>`).join("")}</ul>`:"",f.s)+`<p class="cm-note">Portrait établi à partir de sources publiées ; les dates anciennes et certains épisodes relèvent de la tradition orale et restent discutés.</p>`;
const sons=$("#sons");
if(sons){$$(".son",sons).forEach(card=>{const n=card.querySelector("h3").textContent.trim(),k=LINK[n];if(k!==undefined&&FIG[k]!==undefined)card.insertAdjacentHTML("beforeend",`<button class="son-more" data-f="${FIG[k]}">Lire le portrait →</button>`)});
  const shown=new Set(Object.values(LINK));
  sons.insertAdjacentHTML("beforeend",CUL.fig.map((f,i)=>shown.has(f.n)?"":`<div class="son son-new"><div class="dates">${esc(f.d.split(/[.;(]/)[0])}</div><h3>${esc(f.n)}</h3><p>${esc(f.z)}</p><button class="son-more" data-f="${i}">Lire le portrait →</button></div>`).join(""));
  sons.addEventListener("click",e=>{const b=e.target.closest(".son-more");if(b)openMod(figHtml(CUL.fig[+b.dataset.f]))});
  const ld=$("#fils .lead");if(ld)ld.textContent=`Bâtisseurs d'empires, résistants, lettrés, artistes et pionnières : ${$$(".son",sons).length} figures qui ont marqué la Guinée. Ouvrez un portrait pour lire son histoire, ou l'écouter.`}

/* --- culture tied to places: every story, festival, figure, music, species and event is anchored to a town,
   sous-préfecture, summit or site of the maps (or to its region, or to the whole country) --- */
const NK=s=>" "+String(s).normalize("NFD").replace(/[̀-ͯ]/g,"").toLowerCase().replace(/[’']/g," ").replace(/[^a-z0-9]+/g," ").trim()+" ";
const TY={legende:"Légende",tradition_orale:"Tradition orale",tradition:"Tradition orale",histoire:"Histoire",fait_marquant:"Fait marquant",anecdote:"Anecdote"};
const near=(x,y)=>{let b=null,bd=Infinity;GEO.subs.forEach(u=>{const d=(u.lx-x)**2+(u.ly-y)**2;if(d<bd){bd=d;b=u}});return b||{r:"",p:""}};
const GAZ=(()=>{const L=[],seen=new Set(),add=(n,x,y,r,p,k,site)=>{const q=NK(n);if(q.length<6||seen.has(q))return;seen.add(q);L.push({n,q,x,y,r,p,k,site})};
  GEO.towns.forEach(t=>{const s=near(t.x,t.y);add(t.n,t.x,t.y,(prefGeo[t.n]||{}).r||s.r,t.n,t.cap?"Capitale":"Chef-lieu de préfecture")});
  GEO.subs.forEach(u=>add(u.n,u.lx,u.ly,u.r,u.p,"Sous-préfecture"));
  PIN.forEach(p=>add(p.s,p.x,p.y,p.site.reg,p.site.pref,"Site du guide",p.site.i));
  GEO.peaks.forEach(p=>{const s=near(p.x,p.y);add(p.n,p.x,p.y,s.r,s.p,"Sommet")});return L})();
const gazOf=n=>GAZ.find(g=>g.n===n);
/* places that the texts name without a map label of their own: shown beside the nearest labelled place */
const ALIAS=[[/ nimba /,"Mont Nimba"],[/ ziama | kpoda /,"Sérédou","Massif du Ziama"],[/ haut niger | mafou /,"Sandenia","Parc national du Haut-Niger"],
  [/ tristao | katrack | alcatraz /,"Kanfarandé","Îles Tristao et d'Alcatraz"],[/ camayenne | camp boiro | kaloum /,"Conakry"]];
const REGRX={haute:/ haute guinee | haut niger | mande | mandingue | malinke | maninka /,moyenne:/ moyenne guinee | fouta | peul | peule | pular /,
  forestiere:/ forestiere | sud est | kissi | kpelle | toma | loma | guerze /,basse:/ basse guinee | littoral | cote | cotiere | soussou | baga | estuaire | estuaires | mangrove /};
const ANC=new Map(),REGB={basse:[],moyenne:[],haute:[],forestiere:[]},NAT=[],CI=[];
const anchor=(g,label)=>{const key=label||g.n;if(!ANC.has(key)){const o=label?14:0;ANC.set(key,{key,n:key,x:g.x+o,y:g.y-o,r:g.r,p:g.p,k:label?"Lieu":g.k,site:label?undefined:g.site,items:[]})}return ANC.get(key)};
const placeIt=(it,text,regText)=>{let T=NK(text);T=T.replace(/ (empire du|royaume du|du|au|le|vers le) mali /g," ");const A=new Set();
  GAZ.forEach(g=>{if(T.includes(g.q))A.add(anchor(g))});
  ALIAS.forEach(([rx,at,label])=>{const g=gazOf(at);if(g&&rx.test(T))A.add(anchor(g,label))});
  it.a=[...A].slice(0,6);it.a.forEach(a=>a.items.push(it));
  it.r=it.a.length?[...new Set(it.a.map(a=>a.r))]:Object.keys(REGRX).filter(k=>REGRX[k].test(NK(regText??text)));
  if(!it.a.length){if(it.r.length&&it.r.length<4)it.r.forEach(k=>REGB[k].push(it));else NAT.push(it)}CI.push(it)};
CUL.fete.forEach((x,i)=>{const it={t:"fete",x,n:x.n};if(x.g===0){it.a=[];it.r=[];NAT.push(it);CI.push(it)}else placeIt(it,x.n+" ; "+x.l,x.l+" "+FETEG[x.g])});
CUL.fig.forEach(x=>placeIt({t:"fig",x,n:x.n},x.l.join(" ; "),x.g));
CUL.mus.ins.forEach(x=>placeIt({t:"ins",x,n:x.n},x.pe+" ; "+x.x,x.pe));
CUL.mus.ens.forEach(x=>placeIt({t:"ens",x,n:x.n},x.d+" ; "+x.x));
CUL.mus.art.forEach(x=>placeIt({t:"art",x,n:x.n},x.x));
CUL.esp.forEach(x=>placeIt({t:"esp",x,n:x.n},x.o));
CUL.ev.forEach(x=>placeIt({t:"ev",x,n:x.t},x.t+" ; "+x.x));
CUL.plat.forEach(x=>{const it={t:"plat",x,n:x.n,a:[],r:regOf(x.g)};(it.r.length?it.r:[]).forEach(k=>REGB[k].push(it));if(!it.r.length)NAT.push(it);CI.push(it)});
/* legends of the guide's places: on the site when it is pinned, otherwise on its préfecture's chief town */
SITES.filter(x=>INFO.leg[x.i]).forEach(x=>{const pin=PIN.find(p=>p.site.i===x.i),g=pin?gazOf(pin.s):gazOf(x.pref);const it={t:"leg",x,n:x.s,a:[],r:[x.reg]};
  if(g){const a=anchor(g);it.a=[a];a.items.push(it)}else REGB[x.reg].push(it);CI.push(it)});

const KIND={leg:"Légendes et récits",fete:"Fêtes et festivals",fig:"Grandes figures",ins:"Instruments",ens:"Ballets et orchestres",art:"Voix de la Guinée",esp:"Faune et flore",ev:"Histoire",plat:"Saveurs"};
const KORD=["leg","fete","fig","ev","ins","ens","art","esp","plat"];
const PTYP={plat:"Plat",sauce:"Sauce",accompagnement:"Accompagnement",boisson:"Boisson",dessert:"Douceur"};
const listen=a=>a&&a.length?`<div class="mu-ec"><small>À écouter</small>${a.map(t=>`<span>${esc(t)}</span>`).join("")}</div>`:"";
const where=it=>it.a.length?it.a.map(a=>a.n).join(", "):it.r.length?it.r.map(k=>REGN[k]).join(", "):"Toute la Guinée";
/* one item's content: [kicker, meta, paragraphs, extra html, sources] */
function itemParts(it){const x=it.x;switch(it.t){
  case"leg":return["Lieu raconté",`Préfecture de ${esc(x.pref)} · ${esc(x.regName)}`,[],INFO.leg[x.i].e.map(e=>`<div class="lg-el"><span class="ty ${e[0]}">${TY[e[0]]||esc(e[0])}</span><b class="say">${esc(e[1])}</b><p class="say">${esc(e[2])}</p></div>`).join("")+`<button type="button" class="cpl-site" data-i="${x.i}">Ouvrir la fiche du lieu →</button>`,INFO.leg[x.i].s];
  case"fete":return[esc(FETEG[x.g]),`${esc(x.l)} · ${esc(x.pe)}`,[x.x],"",x.s];
  case"fig":return["Portrait",esc(x.d),[x.z,...x.p],x.l.length?`<h5 class="cm-h">Lieux de mémoire</h5><ul class="cm-ul">${x.l.map(l=>`<li>${esc(l)}</li>`).join("")}</ul><p class="cm-note">Les dates anciennes et certains épisodes relèvent de la tradition orale et restent discutés.</p>`:"",x.s];
  case"ins":return["Instrument",esc(x.pe),[x.x],"",x.s];
  case"ens":return["Ballet et orchestre",esc(x.d),[x.x],listen(x.e),x.s];
  case"art":return["Voix de la Guinée",esc(x.d),[x.x],listen(x.e),x.s];
  case"esp":return[x.k==="faune"?"Faune":"Flore",`<i>${esc(x.sc)}</i> · <span class="iucn ${x.c||"na"}">${x.c||"—"}</span> ${esc(x.st)}`,x.p,`<h5 class="cm-h">Où l'observer</h5><p class="say">${esc(x.o)}</p>${x.a?`<h5 class="cm-h">À savoir</h5><p class="say">${esc(x.a)}</p>`:""}<p class="cm-note">Observez la faune avec un guide agréé, à distance, sans nourrir ni déranger les animaux.</p>`,x.s];
  case"ev":return["Histoire · "+esc(PER[x.p]||""),esc(x.d),[x.x],"",x.s];
  case"plat":return[PTYP[x.k]||esc(x.k),x.an?esc(x.an):"",[x.x,x.g],`<div class="rc-cols">${x.i.length?`<div><h5>Ingrédients <small>pour 4 personnes</small></h5><ul class="say">${x.i.map(t=>`<li>${esc(t)}</li>`).join("")}</ul></div>`:""}${x.e.length?`<div><h5>Préparation</h5><ol class="say">${x.e.map(t=>`<li>${esc(t)}</li>`).join("")}</ol></div>`:""}</div>`,x.s]}}
const itemModal=it=>{const[k,meta,ps,extra,src]=itemParts(it);return modBody(k,it.n,meta+(meta?" · ":"")+`<span class="cm-where">${esc(where(it))}</span>`,"",ps.filter(Boolean),extra,src)};
const itemRow=it=>{const[k,meta,ps,extra,src]=itemParts(it);return`<details class="cpl-it sayable"><summary><small>${k}</small><b class="say">${esc(it.n)}</b><span class="pm"></span></summary>
  <div class="cpl-b">${meta?`<p class="cm-meta">${meta}</p>`:""}${lsn()}${ps.filter(Boolean).map(p=>`<p class="say">${esc(p)}</p>`).join("")}${extra}${srcs(src)}</div></details>`};
const groups=items=>KORD.map(t=>{const L=items.filter(it=>it.t===t);return L.length?`<h4 class="cpl-h">${KIND[t]} <small>${L.length}</small></h4>${L.map(itemRow).join("")}`:""}).join("");
const MOISL=["janvier","février","mars","avril","mai","juin","juillet","août","septembre","octobre","novembre","décembre"];
/* panel of a place (anchor key), of a region ("r:basse") or of the whole country ("nat") */
function placeHtml(key){let title,meta,items,intro="";
  if(key==="nat"){title="Toute la Guinée";meta="Fêtes nationales et religieuses, instruments, orchestres et histoire du pays";
    items=[...NAT].sort((a,b)=>a.t==="fete"&&b.t==="fete"?(a.x.m||13)-(b.x.m||13):0);intro=`<p class="cpl-intro">Les fêtes sont classées par mois. Les fêtes musulmanes suivent le calendrier lunaire et avancent d'environ onze jours chaque année : vérifiez les dates sur place.</p>`}
  else if(key.startsWith("r:")){const r=key.slice(2);title=REGN[r];meta="Récits et traditions de toute la région, sans lieu précis";items=REGB[r];
    const there=[...ANC.values()].filter(a=>a.r===r).sort((a,b)=>b.items.length-a.items.length);
    intro=there.length?`<p class="cpl-intro">Lieux de la région qui ont leurs propres récits :</p><div class="cpl-chips">${there.map(a=>`<button type="button" class="chip" data-c="${esc(a.key)}">${esc(a.n)} <small>${a.items.length}</small></button>`).join("")}</div>`:""}
  else{const a=ANC.get(key);if(!a)return"";title=a.n;meta=`${esc(a.k)}${a.p&&a.p!==a.n?" · préfecture de "+esc(a.p):""}${a.r?" · "+REGN[a.r]:""}`;items=a.items;
    intro=`<div class="cpl-chips"><button type="button" class="chip cpl-map" data-x="${a.x}" data-y="${a.y}">◎ Voir sur la carte</button>${a.site!==undefined?`<button type="button" class="chip cpl-site" data-i="${a.site}">Fiche du lieu</button>`:""}${a.r&&REGB[a.r].length?`<button type="button" class="chip" data-c="r:${a.r}">Toute la ${REGN[a.r]} <small>${REGB[a.r].length}</small></button>`:""}</div>`}
  return`<div class="sayable cpl"><span class="cm-k">Récits et culture</span><h3 class="say">${esc(title)}</h3><p class="cm-meta">${meta}</p>
    <div class="cpl-top">${lsn()}<small>${TTS.ok?"Écouter lit tout ce qui suit ; chaque récit a aussi son propre bouton.":""}</small></div>${intro}${groups(items)}</div>`}
const openPlace=key=>{const h=placeHtml(key);if(h)openMod(h)};
cmb.addEventListener("click",e=>{const c=e.target.closest("[data-c]");if(c){openPlace(c.dataset.c);return}
  const s=e.target.closest(".cpl-site");if(s){cmod.close();openSite(+s.dataset.i);return}
  const m=e.target.closest(".cpl-map");if(m){cmod.close();closeSiteIfOpen();showOnMap(+m.dataset.x,+m.dataset.y)}});
const closeSiteIfOpen=()=>{if(fiche.classList.contains("on"))$("#fiche .x").click()};
const showOnMap=(x,y)=>{const w=120;gcan.classList.remove("no-cul");const lb=$('#gmap-layers [data-l="no-cul"]');if(lb){lb.classList.add("on");lb.setAttribute("aria-pressed","true")}
  gcan.scrollIntoView({behavior:reduce?"auto":"smooth",block:"center"});setTimeout(()=>zoomTo(padView([x-w/2,y-w/2,x+w/2,y+w/2],.05),null),reduce?0:500)};

/* markers on the national map and on the four regional maps */
const mark=(a,cls,label)=>`<g class="z m-cul${cls}" data-x="${a.x.toFixed(1)}" data-y="${a.y.toFixed(1)}" data-c="${esc(a.key)}" tabindex="0" role="button" aria-label="${esc(label)}"><title>${esc(label)}</title><g class="mc" transform="translate(10 -12)"><rect x="-7.5" y="-7.5" width="15" height="15" rx="3" transform="rotate(45)"/><text y="3.4">${a.items.length}</text></g></g>`;
function cuMarks(svg,focus){svg.querySelectorAll(".m-cul").forEach(m=>m.remove());const sym=svg.querySelector(".m-sym");if(!sym)return;
  let s=[...ANC.values()].filter(a=>!focus||a.r===focus).sort((a,b)=>a.items.length-b.items.length).map(a=>mark(a,"",`${a.n} : ${a.items.length} récit${a.items.length>1?"s":""} et repères culturels`)).join("");
  if(!focus)s+=Object.entries(CUL.rpt).filter(([k])=>REGB[k].length).map(([k,[x,y]])=>mark({key:"r:"+k,x,y:y+40,items:REGB[k]}," reg",`${REGN[k]} : ${REGB[k].length} récits et traditions de toute la région`)).join("");
  sym.insertAdjacentHTML("beforeend",s);if(svg._v)setView(svg,svg._v)}
[gsvg,...$$(".rsvg")].forEach(svg=>{cuMarks(svg,svg===gsvg?"":svg.dataset.r);
  svg.addEventListener("click",e=>{const m=e.target.closest(".m-cul");if(!m)return;e.stopPropagation();e.preventDefault();openPlace(m.dataset.c)},true);
  svg.addEventListener("keydown",e=>{const m=e.target.closest(".m-cul");if(m&&(e.key==="Enter"||e.key===" ")){e.preventDefault();e.stopPropagation();openPlace(m.dataset.c)}},true)});
$("#gmap-layers")?.insertAdjacentHTML("afterend",`<div class="cu-mapnote rv in"><span class="cu-key" aria-hidden="true"><i></i></span><p><b>Récits et culture sur la carte.</b> Chaque losange rose porte le nombre de légendes, fêtes, figures, musiques, espèces et événements rattachés au lieu : touchez-le pour les lire ou les écouter. Les grands losanges réunissent ce qui concerne toute une région.</p><button type="button" class="chip" data-nat>Toute la Guinée <small>${NAT.length}</small></button></div>`);
$(".cu-mapnote [data-nat]")?.addEventListener("click",()=>openPlace("nat"));

/* the place's sheet lists the culture of its préfecture and of its region */
const prevRep2=window.__report;
window.__report=x=>{prevRep2(x);const f=$("#fiche");if(!f)return;f.querySelector(".f-cul")?.remove();
  const here=[...ANC.values()].filter(a=>a.p===x.pref||a.site===x.i),items=[...new Set(here.flatMap(a=>a.items))].filter(it=>!(it.t==="leg"&&it.x.i===x.i)),reg=REGB[x.reg]||[];
  if(!items.length&&!reg.length)return;const chip=it=>`<button type="button" class="chip" data-ci="${CI.indexOf(it)}"><small>${KIND[it.t]}</small>${esc(it.n)}</button>`;
  const box=`<div class="f-cul"><h4>Culture autour de ce lieu</h4>${items.length?`<p class="small muted">Préfecture de ${esc(x.pref)}</p><div class="cpl-chips">${items.slice(0,14).map(chip).join("")}</div>`:""}
    ${reg.length?`<p class="small muted">Toute la ${esc(x.regName)}</p><div class="cpl-chips">${reg.slice(0,8).map(chip).join("")}<button type="button" class="chip on" data-c="r:${x.reg}">Tout voir · ${reg.length}</button></div>`:""}</div>`;
  (f.querySelector(".f-legs")||f.querySelector(".f-text")).insertAdjacentHTML("afterend",box)};
$("#fiche")?.addEventListener("click",e=>{const b=e.target.closest(".f-cul [data-ci],.f-cul [data-c]");if(!b)return;if(b.dataset.c)openPlace(b.dataset.c);else openMod(itemModal(CI[+b.dataset.ci]))});

/* the site search finds every story and opens it where it lives */
window.__cuIndex=()=>CI.map(it=>({t:it.n,s:`${KIND[it.t]} · ${where(it)}`,open:()=>openMod(itemModal(it))}));

/* --- 15. recipe book with the map of regional flavours --- */
const rec=$("#recettes");
if(rec){const P=CUL.plat,TYP={plat:"Plat",sauce:"Sauce",accompagnement:"Accompagnement",boisson:"Boisson",dessert:"Douceur"};let rr="";
  const sig=Object.fromEntries(FOODS.map(f=>[Object.keys(REGN).find(k=>REGN[k]===f[1]),f[2]]));
  rec.querySelector(".rc-map").innerHTML=`<svg viewBox="0 0 ${GEO.W} ${GEO.H}" role="img" aria-label="Carte des saveurs : choisissez une région">${Object.entries(GEO.regions).map(([k,r])=>`<path class="rc-reg" data-r="${k}" d="${r.d}" fill="${RCOL[k]}" tabindex="0" role="button" aria-label="${REGN[k]} : ${esc(sig[k]||"")}"></path>`).join("")}
    ${Object.entries(CUL.rpt).map(([k,[x,y]])=>`<g class="rc-lab" transform="translate(${x} ${y})"><text class="r" y="-14">${REGN[k].toUpperCase()}</text><text class="d" y="16">${esc(sig[k]||"")}</text></g>`).join("")}</svg>`;
  const items=P.map((x,i)=>({x,i,r:regOf(x.g)}));
  rec.querySelector(".rc-list").innerHTML=items.map(({x,r})=>`<details class="acc rc-it sayable" data-r="${r.join(" ")}"><summary><span><small>${TYP[x.k]||esc(x.k)}</small><b class="say cu-idx">${esc(x.n)}</b>${x.an?`<em>${esc(x.an)}</em>`:""}</span><span class="pm"></span></summary>
      <div class="acc-b"><p class="say">${esc(x.x)}</p><p class="rc-g">${esc(x.g)}</p>${lsn()}<div class="rc-cols">${x.i.length?`<div><h5>Ingrédients <small>pour 4 personnes</small></h5><ul class="say">${x.i.map(t=>`<li>${esc(t)}</li>`).join("")}</ul></div>`:""}${x.e.length?`<div><h5>Préparation</h5><ol class="say">${x.e.map(t=>`<li>${esc(t)}</li>`).join("")}</ol></div>`:""}</div>${srcs(x.s)}</div></details>`).join("");
  const draw=()=>{$$(".rc-it",rec).forEach(d=>{d.hidden=!!rr&&!!d.dataset.r&&!d.dataset.r.split(" ").includes(rr)});
    rec.querySelector(".rc-n").textContent=rr?`${REGN[rr]} et recettes de toute la Guinée`:`${P.length} recettes`;rec.querySelector(".rc-all").hidden=!rr;
    $$(".rc-reg",rec).forEach(p=>p.classList.toggle("on",p.dataset.r===rr))};
  const pick=k=>{rr=rr===k?"":k;draw()};
  rec.addEventListener("click",e=>{const p=e.target.closest(".rc-reg");if(p)pick(p.dataset.r);if(e.target.closest(".rc-all"))pick(rr)});
  rec.addEventListener("keydown",e=>{const p=e.target.closest(".rc-reg");if(p&&(e.key==="Enter"||e.key===" ")){e.preventDefault();pick(p.dataset.r)}});draw()}

/* --- make search hits visible: switch tab, region or filter, open the item --- */
window.__reveal=el=>{if(!el||!el.closest)return;
  const fe=el.closest(".fr-ev");if(fe){if(fe.hidden){const f=$("#frise");f.querySelector("input").value="";f.querySelector("input").dispatchEvent(new Event("input"));f.querySelector(".fr-chips .chip")?.click()}if(fe.querySelector(".fr-b").hidden)fe.querySelector(".fr-h").click()}
  const rc=el.closest(".rc-it");if(rc){if(rc.hidden)$("#recettes .rc-all")?.click();rc.open=true}};
}
