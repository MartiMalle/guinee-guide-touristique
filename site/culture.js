/* ===== Récits et culture: timeline, portraits, legends, music, festivals, nature, recipes, read-aloud =====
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

/* --- tabs of the « Récits et culture » section --- */
const ctabs=$("#ctabs");
ctabs?.addEventListener("click",e=>{const b=e.target.closest(".tab");if(!b)return;$$(".tab",ctabs).forEach(x=>{const on=x===b;x.classList.toggle("on",on);x.setAttribute("aria-selected",String(on))});$$("#culture .cpane").forEach(p=>p.classList.toggle("on",p.id===b.dataset.pane))});

/* --- 9 & 10. legends to read and listen to, region by region --- */
const legs=$("#c-leg");
if(legs){const TY={legende:"Légende",tradition_orale:"Tradition orale",tradition:"Tradition orale",histoire:"Histoire",fait_marquant:"Fait marquant",anecdote:"Anecdote"};
  const items=SITES.filter(x=>INFO.leg[x.i]);
  legs.querySelector(".lg-chips").innerHTML=Object.entries(REGN).map(([k,l],j)=>`<button class="chip${j?"":" on"}" data-r="${k}">${l} <small>${items.filter(x=>x.reg===k).length}</small></button>`).join("");
  legs.querySelector(".lg-list").innerHTML=items.map(x=>`<article class="lg-card sayable" data-r="${x.reg}"${x.reg==="basse"?"":" hidden"}><header><button class="lg-place sb-link" data-i="${x.i}"><b class="say cu-idx">${esc(x.s)}</b><small>Préfecture de ${esc(x.pref)}</small></button>${lsn()}</header>
    ${INFO.leg[x.i].e.map(e=>`<div class="lg-el"><span class="ty ${e[0]}">${TY[e[0]]||esc(e[0])}</span><b class="say">${esc(e[1])}</b><p class="say">${esc(e[2])}</p></div>`).join("")}</article>`).join("");
  const missing=SITES.length-items.length;legs.querySelector(".lg-n").textContent=`${items.length} lieux racontés sur ${SITES.length}. Pour les ${missing} autres, aucune légende écrite n'a été trouvée : ouvrez leur fiche pour en proposer une.`;
  legs.addEventListener("click",e=>{const c=e.target.closest(".lg-chips .chip");if(c){TTS.stop();$$(".lg-chips .chip",legs).forEach(x=>x.classList.toggle("on",x===c));$$(".lg-card",legs).forEach(a=>{a.hidden=a.dataset.r!==c.dataset.r});return}
    const p=e.target.closest(".lg-place");if(p)openSite(+p.dataset.i)})}

/* --- 16. music --- */
const mus=$("#c-mus");
if(mus){const M=CUL.mus,lis=a=>a&&a.length?`<div class="mu-ec"><small>À écouter</small>${a.map(t=>`<span>${esc(t)}</span>`).join("")}</div>`:"";
  mus.querySelector(".mu-ins").innerHTML=M.ins.map(x=>`<div class="mu-c sayable"><small>${esc(x.pe)}</small><h4 class="say cu-idx">${esc(x.n)}</h4><p class="say">${esc(x.x)}</p><div class="mu-f">${lsn()}</div>${srcs(x.s)}</div>`).join("");
  mus.querySelector(".mu-ens").innerHTML=M.ens.map(x=>`<div class="mu-c sayable"><small>${esc(x.d)}</small><h4 class="say cu-idx">${esc(x.n)}</h4><p class="say">${esc(x.x)}</p>${lis(x.e)}<div class="mu-f">${lsn()}</div>${srcs(x.s)}</div>`).join("");
  mus.querySelector(".mu-art").innerHTML=M.art.map(x=>`<div class="mu-c sayable"><small>${esc(x.d)}</small><h4 class="say cu-idx">${esc(x.n)}</h4><p class="say">${esc(x.x)}</p>${lis(x.e)}<div class="mu-f">${lsn()}</div>${srcs(x.s)}</div>`).join("")}

/* --- 14. calendar of festivals --- */
const fete=$("#c-fete");
if(fete){const F=CUL.fete;let fg="";
  fete.querySelector(".fe-chips").innerHTML=`<button class="chip on" data-g="">Toute la Guinée</button>`+FETEG.map((l,i)=>`<button class="chip" data-g="${i}"><i class="fg g${i}"></i>${l}</button>`).join("");
  const item=(x,i)=>`<button class="fe-it g${x.g}" data-i="${i}"><i class="fg g${x.g}"></i><b>${esc(x.n)}</b><small>${esc(x.l)}</small></button>`;
  const draw=()=>{const L=F.map((x,i)=>[x,i]).filter(([x])=>fg===""||x.g===+fg);
    fete.querySelector(".fe-cal").innerHTML=MOIS.map((m,k)=>{const it=L.filter(([x])=>x.m===k+1);return`<div class="fe-m${it.length?"":" empty"}"><h5>${m}</h5>${it.map(([x,i])=>item(x,i)).join("")||"<span class=\"fe-none\">—</span>"}</div>`}).join("");
    const mob=L.filter(([x])=>!x.m);fete.querySelector(".fe-mob").innerHTML=mob.length?`<h4>Dates mobiles ou variables</h4><p class="small muted">Les fêtes musulmanes suivent le calendrier lunaire et avancent d'environ onze jours chaque année ; d'autres fêtes dépendent des récoltes ou des pluies. Vérifiez les dates sur place.</p><div class="fe-mobl">${mob.map(([x,i])=>item(x,i)).join("")}</div>`:""};
  fete.addEventListener("click",e=>{const c=e.target.closest(".fe-chips .chip");if(c){fg=c.dataset.g;$$(".fe-chips .chip",fete).forEach(x=>x.classList.toggle("on",x===c));draw();return}
    const b=e.target.closest(".fe-it");if(b){const x=F[+b.dataset.i];openMod(modBody(esc(FETEG[x.g]),x.n,`${esc(x.l)} · ${esc(x.pe)}`,"",[x.x],"",x.s))}});draw()}

/* --- 13. fauna and flora --- */
const nat=$("#c-nat");
if(nat){const E=CUL.esp;let nk="";
  const card=(x,i)=>`<div class="na-c" data-k="${x.k}"><div class="na-top"><span class="iucn ${x.c||"na"}" title="${esc(x.st)}">${x.c||"—"}</span><small>${x.k==="faune"?"Faune":"Flore"}</small></div>
    <h4 class="cu-idx">${esc(x.n)}</h4><i class="na-sc">${esc(x.sc)}</i><p class="na-o"><b>Où ?</b> ${esc(x.o)}</p>${x.a?`<p class="na-a">${esc(x.a)}</p>`:""}<button class="son-more" data-i="${i}">Lire la fiche →</button></div>`;
  nat.querySelector(".na-grid").innerHTML=E.map(card).join("");
  nat.querySelector(".na-leg").innerHTML=Object.entries(IUCN).map(([k,l])=>`<span><span class="iucn ${k}">${k}</span>${l}</span>`).join("")+`<span><span class="iucn na">—</span>Non évalué ou statut non établi</span>`;
  nat.addEventListener("click",e=>{const c=e.target.closest(".na-chips .chip");if(c){nk=c.dataset.k;$$(".na-chips .chip",nat).forEach(x=>x.classList.toggle("on",x===c));$$(".na-c",nat).forEach(a=>{a.hidden=!!nk&&a.dataset.k!==nk});return}
    const b=e.target.closest(".son-more");if(b){const x=E[+b.dataset.i];openMod(modBody(x.k==="faune"?"Faune":"Flore",x.n,`<i>${esc(x.sc)}</i> · Statut UICN : ${esc(x.st)}`,"",x.p,`<h4 class="cm-h">Où l'observer</h4><p class="say">${esc(x.o)}</p>${x.a?`<h4 class="cm-h">À savoir</h4><p class="say">${esc(x.a)}</p>`:""}<p class="cm-note">Observez la faune avec un guide agréé, à distance, sans nourrir ni déranger les animaux.</p>`,x.s))}})}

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
window.__reveal=el=>{if(!el||!el.closest)return;const cp=el.closest(".cpane");if(cp&&!cp.classList.contains("on"))$(`#ctabs .tab[data-pane="${cp.id}"]`)?.click();
  const lc=el.closest(".lg-card");if(lc&&lc.hidden)$(`#c-leg .lg-chips .chip[data-r="${lc.dataset.r}"]`)?.click();
  const fe=el.closest(".fr-ev");if(fe){if(fe.hidden){const f=$("#frise");f.querySelector("input").value="";f.querySelector("input").dispatchEvent(new Event("input"));f.querySelector(".fr-chips .chip")?.click()}if(fe.querySelector(".fr-b").hidden)fe.querySelector(".fr-h").click()}
  const na=el.closest(".na-c");if(na&&na.hidden)$("#c-nat .na-chips .chip")?.click();
  const rc=el.closest(".rc-it");if(rc){if(rc.hidden)$("#recettes .rc-all")?.click();rc.open=true}};
}
