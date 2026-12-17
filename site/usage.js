/* ---------- Usage: travel notebook (favourites + notes), sharing a place, voice search,
   photo gallery by region, installable offline app (GitHub Pages only) ---------- */
(()=>{
const toast=(t)=>{let el=$("#gn-toast");if(!el){document.body.insertAdjacentHTML("beforeend",`<div class="gn-toast" id="gn-toast" role="status" aria-live="polite"></div>`);el=$("#gn-toast")}
  el.textContent=t;el.classList.add("on");clearTimeout(el._t);el._t=setTimeout(()=>el.classList.remove("on"),2600)};

/* ---------- 1. notebook: favourites and personal notes, kept on the device ---------- */
const NKEY="gn-carnet";
const load=()=>{try{const s=JSON.parse(localStorage.getItem(NKEY)||"{}");return {fav:s.fav||{},notes:s.notes||{}}}catch{return {fav:{},notes:{}}}};
let NB=load();
const save=next=>{NB=next;try{localStorage.setItem(NKEY,JSON.stringify(next))}catch{toast("Impossible d'enregistrer sur cet appareil : le carnet ne durera que cette visite.")}badge()};
const isFav=i=>!!NB.fav[i];
const toggleFav=i=>{const fav={...NB.fav};if(fav[i])delete fav[i];else fav[i]=Date.now();save({...NB,fav});return !!fav[i]};
const setNote=(i,t)=>{const notes={...NB.notes};if(t.trim())notes[i]=t;else delete notes[i];save({...NB,notes})};
const saved=()=>[...new Set([...Object.keys(NB.fav),...Object.keys(NB.notes)])].map(Number).filter(i=>SITES[i]).sort((a,b)=>(NB.fav[b]||0)-(NB.fav[a]||0));

/* header button with a count */
$(".nav-r").insertAdjacentHTML("afterbegin",`<button class="search-btn nb-btn" id="nb-btn" aria-label="Mon carnet de voyage" aria-haspopup="dialog"><svg viewBox="0 0 24 24"><path d="M6 3h12v18l-6-4-6 4z"/></svg><b id="nb-n" hidden></b></button>`);
function badge(){const n=saved().length,b=$("#nb-n");b.hidden=!n;b.textContent=n}

/* fiche: add to notebook, share, personal note */
$("#fiche .f-meta").insertAdjacentHTML("afterend",`<div class="f-act"><button type="button" class="f-fav" aria-pressed="false"><svg viewBox="0 0 24 24"><path d="M6 3h12v18l-6-4-6 4z"/></svg><span>Ajouter au carnet</span></button><button type="button" class="f-share"><svg viewBox="0 0 24 24"><circle cx="18" cy="5" r="2.5"/><circle cx="6" cy="12" r="2.5"/><circle cx="18" cy="19" r="2.5"/><path d="M8.2 10.8l7.6-4.4M8.2 13.2l7.6 4.4"/></svg><span>Partager</span></button></div>
<label class="f-note"><span>Ma note sur ce lieu</span><textarea rows="2" placeholder="Quand y aller, avec qui, ce qu'il ne faut pas manquer…"></textarea></label>`);
let cur=null;
const paintFav=()=>{const on=isFav(cur),b=$("#fiche .f-fav");b.classList.toggle("on",on);b.setAttribute("aria-pressed",on);b.querySelector("span").textContent=on?"Dans mon carnet":"Ajouter au carnet"};
const prevReport=window.__report;
window.__report=x=>{if(prevReport)prevReport(x);cur=x.i;paintFav();$("#fiche .f-note textarea").value=NB.notes[x.i]||""};
$("#fiche .f-fav").addEventListener("click",()=>{const on=toggleFav(cur);paintFav();toast(on?"Ajouté à votre carnet de voyage.":"Retiré du carnet.")});
$("#fiche .f-note textarea").addEventListener("input",e=>{if(cur!==null)setNote(cur,e.target.value)});

/* ---------- 2. sharing a place with a direct link ---------- */
const placeUrl=i=>location.href.split("#")[0]+"#lieu-"+i;
async function share(i){const x=SITES[i],url=placeUrl(i),text=`${x.s} — ${x.regName}, préfecture de ${x.pref}`;
  if(navigator.share){try{await navigator.share({title:x.s,text,url});return}catch(e){if(e&&e.name==="AbortError")return}}
  try{await navigator.clipboard.writeText(url);toast("Lien copié : collez-le dans un message.")}
  catch{window.prompt("Copiez ce lien :",url)}}
$("#fiche .f-share").addEventListener("click",()=>{if(cur!==null)share(cur)});

/* notebook dialog */
document.body.insertAdjacentHTML("beforeend",`<dialog class="nb" id="nb" aria-labelledby="nb-h"><button class="x" aria-label="Fermer"></button>
<span class="eyebrow">Sur cet appareil</span><h3 id="nb-h" class="h-display h-s" style="margin:14px 0 6px">Mon carnet <em class="gold">de voyage</em></h3>
<p class="small muted">Les lieux ajoutés depuis leur fiche et vos notes, enregistrés dans ce navigateur.</p>
<div id="nb-list"></div>
<div class="nb-tools"><button type="button" class="tab" data-nb="txt">Télécharger (texte)</button><button type="button" class="tab" data-nb="print">Imprimer</button><button type="button" class="tab" data-nb="clear">Vider le carnet</button><small id="nb-msg" aria-live="polite"></small></div>
<div class="nb-app" id="nb-app"></div></dialog>`);
const nb=$("#nb");
function renderNb(){const L=saved();
  $("#nb-list").innerHTML=L.length?`<ol class="nb-l">${L.map(i=>{const x=SITES[i];return `<li><button type="button" class="nb-open" data-i="${i}"><b>${esc(x.s)}</b><small>${esc(x.regName)} · ${esc(x.pref)}</small>${NB.notes[i]?`<em>${esc(NB.notes[i])}</em>`:""}</button><button type="button" class="nb-rm" data-rm="${i}" aria-label="Retirer ${esc(x.s)} du carnet">×</button></li>`}).join("")}</ol>`
    :`<p class="nb-empty">Votre carnet est vide. Ouvrez la fiche d'un lieu et touchez « Ajouter au carnet ».</p>`;
  nb.querySelectorAll(".nb-tools .tab").forEach(b=>b.disabled=!L.length);renderApp()}
const nbText=()=>"Mon carnet de voyage — Guinée\n\n"+saved().map((i,k)=>{const x=SITES[i];return `${k+1}. ${x.s}\n   ${x.regName}, préfecture de ${x.pref} (${x.km.toLocaleString("fr-FR")} km de Conakry)\n   ${placeUrl(i)}${NB.notes[i]?"\n   Note : "+NB.notes[i]:""}`}).join("\n\n")+"\n";
$("#nb-btn").addEventListener("click",()=>{renderNb();nb.showModal()});
nb.addEventListener("click",e=>{if(e.target===nb||e.target.closest(".x")){nb.close();return}
  const o=e.target.closest(".nb-open");if(o){nb.close();openSite(+o.dataset.i);return}
  const r=e.target.closest("[data-rm]");if(r){const i=r.dataset.rm,fav={...NB.fav},notes={...NB.notes};delete fav[i];delete notes[i];save({fav,notes});renderNb();return}
  const t=e.target.closest("[data-nb]");if(!t)return;
  if(t.dataset.nb==="txt")GN.saveFile("carnet-guinee.txt",new Blob([nbText()],{type:"text/plain;charset=utf-8"}),$("#nb-msg"));
  if(t.dataset.nb==="print"){document.body.classList.add("print-nb");window.print();setTimeout(()=>document.body.classList.remove("print-nb"),500)}
  if(t.dataset.nb==="clear"&&window.confirm("Vider le carnet ? Les lieux et les notes enregistrés seront effacés de cet appareil.")){save({fav:{},notes:{}});renderNb()}});
badge();

/* ---------- 3. voice search (browsers with speech recognition only) ---------- */
const SR=window.SpeechRecognition||window.webkitSpeechRecognition;
if(SR){const q=$("#sxq");q.insertAdjacentHTML("afterend",`<button type="button" class="sx-mic" aria-label="Rechercher à la voix"><svg viewBox="0 0 24 24"><rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5.5 11a6.5 6.5 0 0 0 13 0M12 17.5V21"/></svg></button>`);
  const mic=$(".sx-mic");let rec=null;
  mic.addEventListener("click",()=>{if(rec){rec.stop();return}
    rec=new SR();rec.lang="fr-FR";rec.interimResults=true;rec.maxAlternatives=1;mic.classList.add("on");$("#sxhint").textContent="Parlez : un lieu, une ville, un plat…";
    rec.onresult=e=>{q.value=[...e.results].map(r=>r[0].transcript).join("");q.dispatchEvent(new Event("input",{bubbles:true}))};
    rec.onerror=e=>{$("#sxhint").textContent=e.error==="not-allowed"?"Micro refusé : autorisez-le dans votre navigateur.":"Je n'ai rien entendu. Touchez le micro pour réessayer."};
    rec.onend=()=>{mic.classList.remove("on");rec=null;q.focus()};
    try{rec.start()}catch{mic.classList.remove("on");rec=null}})}

/* ---------- 4. photo gallery by region, with credits ---------- */
const CAP={};$$("[data-zoom][data-cap] img[data-src]").forEach(im=>{const k=im.dataset.src;if(!CAP[k])CAP[k]=im.closest("[data-zoom]").dataset.cap});
const REGOF={},CRED={};
SITES.forEach(x=>{const d=x.doc||{};if(d.real&&d.img&&IMG[d.img]){if(!REGOF[d.img])REGOF[d.img]=x.reg;if(!CAP[d.img])CAP[d.img]=x.s;if(d.credit&&!CRED[d.img])CRED[d.img]=d.credit}});
REGIONS.forEach(r=>[r.img,...(r.gal||[])].forEach(k=>{if(k&&IMG[k]&&!REGOF[k])REGOF[k]=r.id}));
const RID=Object.fromEntries(REGIONS.map(r=>[r.name,r.id]));
FOODS.forEach(f=>{if(!IMG[f[0]])return;CAP[f[0]]=CAP[f[0]]||f[2];if(RID[f[1]])REGOF[f[0]]=RID[f[1]]});
$$("img[data-src][alt]").forEach(im=>{const k=im.dataset.src;if(im.alt&&!CAP[k])CAP[k]=im.alt});
/* photos whose place is known from their source file but not from a site fiche */
const META={cliff:["moyenne","Falaises du Fouta-Djalon"],foutabridge:["moyenne","Paysage du Fouta-Djalon"],foutafalls:["moyenne","Cascade du Fouta-Djalon"],
  kambapano:["moyenne","Les chutes de Kambadaga, Pita"],kambarainbow:["moyenne","Arc-en-ciel au-dessus des chutes de Kambadaga"],fougoumbahut:["moyenne","Case traditionnelle du Fouta"],
  gangan:["basse","Sur le chemin du mont Gangan, Kindia"],rocher:["basse","Le mont Gangan, Kindia"],habitat:["basse","Habitat traditionnel à Kindia"],kindiafall:["basse","Chute d'eau près de Kindia"],
  marigot:["basse","Marigot près de Kindia"],island:["basse"],islandaerial:["basse","Les îles de Loos vues du ciel"],lighthouse:["basse"],loos:["basse"],beachumbrella:["basse"],
  mosqueechaume:["haute","Mosquée au toit de chaume, préfecture de Dabola"],niger:["haute","Le Niger à Kankan"],nigerkou:["haute","Le Niger à Kouroussa"],
  nigerkou1900:["haute","Le Niger à Kouroussa, vers 1900"],mamaya:["haute"],balafon:["haute","Le balafon"],musicians:["haute","Musiciens mandingues"],villagemali:[null,"Village de Mali"],
  elephant:["forestiere","Éléphant de forêt"],forestwoman:["forestiere","Femme de Guinée forestière"],nimbahill:["forestiere","Les monts Nimba"],forestfall:["forestiere","Chute d'eau en Guinée forestière"],
  liana:["forestiere","Pont de lianes sur le Diani, Macenta"],waterfallmist:[null,"Cascade dans la brume"]};
Object.entries(META).forEach(([k,[r,c]])=>{if(r)REGOF[k]=r;if(c)CAP[k]=c});
const SKIP=/^(m\d+|map|cover|flagman|farenyaplaque)$/;
const PHOTOS=Object.keys(IMG).filter(k=>!SKIP.test(k)).map(k=>({k,reg:REGOF[k]||"cul",cap:CAP[k]||"",lic:CREDITS[k],cr:CRED[k]}));
const credit=p=>p.lic?`<a href="${esc(p.lic.page)}" target="_blank" rel="noopener">${esc(p.lic.artist)} · ${esc(p.lic.license)}</a>`:esc(p.cr||"Office national du tourisme de Guinée, guide 2023");
const GTABS=[["all","Toutes"],...REGIONS.map(r=>[r.id,r.name]),["cul","Cultures et savoir-faire"]];
const gal=$("#gal");
if(gal){
  gal.innerHTML=`<div class="map-ctl gal-tabs" role="group" aria-label="Filtrer par région">${GTABS.map((t,i)=>{const n=t[0]==="all"?PHOTOS.length:PHOTOS.filter(p=>p.reg===t[0]).length;return n?`<button type="button" class="${i?"":"on"}" data-g="${t[0]}" aria-pressed="${!i}">${t[1]} <small>${n}</small></button>`:""}).join("")}</div>
  <div class="gal-grid">${PHOTOS.map(p=>`<figure class="gal-it" data-reg="${p.reg}"><div class="ph" data-zoom data-cap="${esc(p.cap||"Guinée")}"><img data-gal="${p.k}" alt="${esc(p.cap||"Photo de Guinée")}" loading="lazy" decoding="async"></div><figcaption><span>${esc(p.cap||"Guinée")}</span><small>${credit(p)}</small></figcaption></figure>`).join("")}</div>`;
  const io=new IntersectionObserver(es=>es.forEach(e=>{if(!e.isIntersecting)return;const im=e.target;im.src=IMG[im.dataset.gal];io.unobserve(im)}),{rootMargin:"400px"});
  $$("#gal img[data-gal]").forEach(im=>io.observe(im));
  $(".gal-tabs").addEventListener("click",e=>{const b=e.target.closest("[data-g]");if(!b)return;
    $$(".gal-tabs button").forEach(x=>{const on=x===b;x.classList.toggle("on",on);x.setAttribute("aria-pressed",on)});
    $$("#gal .gal-it").forEach(f=>f.hidden=b.dataset.g!=="all"&&f.dataset.reg!==b.dataset.g)});
}

/* ---------- 5. installable offline app: only on the GitHub Pages copy, where sw.js lives ---------- */
const PAGES=location.protocol==="https:"&&/\.github\.io$/.test(location.hostname)&&"serviceWorker" in navigator;
let installEvt=null,offline=false;
function renderApp(){const el=$("#nb-app");if(!el)return;
  if(!PAGES){el.innerHTML=`<h5>Application et hors ligne</h5><p class="small muted">Ouvrez le guide depuis son adresse publique pour l'installer sur votre téléphone et le consulter sans réseau : <a class="gold" href="https://martimalle.github.io/guinee-guide-touristique/" target="_blank" rel="noopener">martimalle.github.io/guinee-guide-touristique</a>.</p>`;return}
  const ios=/iphone|ipad|ipod/i.test(navigator.userAgent),standalone=matchMedia("(display-mode: standalone)").matches;
  el.innerHTML=`<h5>Application et hors ligne</h5><p class="small muted">${offline?"✓ Le guide est enregistré sur cet appareil : il s'ouvre même sans réseau.":"Le guide s'enregistre sur cet appareil après le premier chargement complet."}</p>
    ${standalone?"":installEvt?`<button type="button" class="tab on" id="nb-install">Installer l'application</button>`:ios?`<p class="small muted">Sur iPhone ou iPad : touchez Partager, puis « Sur l'écran d'accueil ».</p>`:`<p class="small muted">Pour l'installer, utilisez « Installer l'application » ou « Ajouter à l'écran d'accueil » dans le menu du navigateur.</p>`}`;
  $("#nb-install")?.addEventListener("click",async()=>{installEvt.prompt();await installEvt.userChoice;installEvt=null;renderApp()})}
if(PAGES){
  document.head.insertAdjacentHTML("beforeend",`<link rel="manifest" href="manifest.webmanifest"><link rel="apple-touch-icon" href="icon-192.png"><meta name="theme-color" content="#080c0a">`);
  window.addEventListener("beforeinstallprompt",e=>{e.preventDefault();installEvt=e;renderApp()});
  navigator.serviceWorker.register("sw.js").then(()=>navigator.serviceWorker.ready).then(()=>caches.has("gn-guide")).then(h=>{offline=h;renderApp()})
    .catch(()=>{/* no offline copy: the online site keeps working */});
}
})();
