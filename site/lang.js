/* ===== Langues: approximate read-aloud, Adlam and N'ko transcription, flashcards and quiz =====
   Inlined by build.py into the app script, after the lexicon code (uses $, $$, esc, nrm, LEX, INFO). */
(()=>{
const AD="pular",NK="malinke";
const keyOf=l=>nrm(l).startsWith("peul")?AD:nrm(l).startsWith("malinke")?NK:nrm(l).split(" ")[0];
const stripTones=s=>s.normalize("NFD").replace(/[̀-̂̄̌]/g,"").normalize("NFC");

/* --- approximate pronunciation, spelled for the French voice of the device --- */
const RESPELL=[[/ou/g,"\u0001"],[/ny|ɲ|ñ/g,"gn"],[/ŋ/g,"ng"],[/x/g,"kh"],[/c(?!h)/g,"tch"],[/j/g,"dj"],[/ɓ/g,"b"],[/ɗ/g,"d"],[/ƴ/g,"y"],
  [/ɛ/g,"è"],[/ɔ/g,"o"],[/([aeiouèo])\1+/g,"$1"],[/u/g,"ou"],[/w(?=[aeiouèé])/g,"ou"],[/e(?![nmu])/g,"é"],[/g(?=[éèi])/g,"gu"],
  [/([aéèiouo])s(?=[aéèiouo])/g,"$1ss"],[/\u0001/g,"ou"],[/’|'/g," "]];
const plainOpen=s=>String(s).normalize("NFD").replace(/([ɛɔ])[\u0300-\u0304\u030c]+/g,"$1").normalize("NFC");
const respell=s=>RESPELL.reduce((t,[a,b])=>t.replace(a,b),plainOpen(s).toLowerCase().replace(/[…/]/g,", "));

const VOICE=()=>("speechSynthesis" in window)?(speechSynthesis.getVoices().find(v=>/^fr[-_]FR/i.test(v.lang))||null):null;
let curBtn=null;
const speak=(btn,text)=>{if(!("speechSynthesis" in window))return;speechSynthesis.cancel();if(curBtn)curBtn.classList.remove("on");
  if(curBtn===btn){curBtn=null;return}curBtn=btn;btn.classList.add("on");
  const u=new SpeechSynthesisUtterance(respell(text));u.lang="fr-FR";u.rate=.82;const v=VOICE();if(v)u.voice=v;
  const done=()=>{btn.classList.remove("on");if(curBtn===btn)curBtn=null};u.onend=done;u.onerror=done;speechSynthesis.speak(u)};
const CAN_SPEAK="speechSynthesis" in window&&"SpeechSynthesisUtterance" in window;
const play=w=>CAN_SPEAK?`<button type="button" class="lx-say" data-w="${esc(w)}" title="Écouter une approximation (voix française de l'appareil)" aria-label="Écouter une approximation de ${esc(w)}"></button>`:"";

/* French-style spellings of the 2023 guide (djarama, tchakka) back to the standard Latin spelling */
const std=s=>String(s).replace(/dj/g,"j").replace(/Dj/g,"J").replace(/tch/gi,m=>m[0]==="T"?"C":"c").replace(/ou/g,"u").replace(/Ou/g,"U")
  .replace(/gn/g,"ɲ").replace(/[éêë]/g,"e").replace(/è/g,"ɛ").replace(/ô/g,"o").replace(/[ïî]/g,"i");
/* --- Adlam for Pular (one Adlam letter per Latin letter of the standard spelling) --- */
const ADL={a:0x22,d:0x23,l:0x24,m:0x25,b:0x26,s:0x27,p:0x28,"ɓ":0x29,r:0x2a,e:0x2b,f:0x2c,i:0x2d,o:0x2e,"ɗ":0x2f,"ƴ":0x30,w:0x31,n:0x32,k:0x33,y:0x34,u:0x35,j:0x36,c:0x37,h:0x38,q:0x39,g:0x3a,"ɲ":0x3b,t:0x3c,"ŋ":0x3d,v:0x3e,x:0x3f,z:0x41};
const ad=(c,cap)=>String.fromCodePoint(0x1E900+ADL[c]-(cap?0x22:0));
const toAdlam=src=>{const s=stripTones(std(src)).replace(/ɛ/g,"e").replace(/ɔ/g,"o").replace(/ny/gi,m=>m[0]==="N"?"Ɲ":"ɲ").replace(/ñ/g,"ɲ");let out="";
  for(let i=0;i<s.length;i++){const ch=s[i],lo=ch.toLowerCase(),cap=ch!==lo;
    if(ADL[lo]===undefined){out+={"’":"\u{1E947}","'":"\u{1E947}","?":"؟",",":"،","…":"…"}[ch]??ch;continue}
    const nx=(s[i+1]||"").toLowerCase();
    if(lo===nx&&"aeiou".includes(lo)){out+=ad(lo,cap)+(lo==="a"?"\u{1E944}":"\u{1E945}");i++;continue}
    if(lo===nx&&!"aeiou".includes(lo)){out+=ad(lo,cap)+"\u{1E946}";i++;continue}
    out+=ad(lo,cap)}return out};

/* --- N'ko for Malinké (letters only: tones and vowel length are not marked) --- */
const NKO={a:"ߊ",e:"ߋ","é":"ߋ",i:"ߌ","ɛ":"ߍ","è":"ߍ",u:"ߎ",o:"ߏ","ɔ":"ߐ",b:"ߓ",p:"ߔ",t:"ߕ",j:"ߖ",c:"ߗ",d:"ߘ",r:"ߙ",s:"ߛ",f:"ߝ",k:"ߞ",l:"ߟ",m:"ߡ","ɲ":"ߢ",n:"ߣ",h:"ߤ",w:"ߥ",y:"ߦ",g:"ߜ߳",z:"ߖ߭"};
const V="aeéiɛèuoɔ",isV=c=>!!c&&V.includes(c);
const toNko=src=>{const s=stripTones(std(src)).toLowerCase().replace(/ss/g,"s").replace(/ny/g,"ɲ").replace(/gb/g,"\u0002").replace(/([aeiouɛɔ])\1+/g,"$1");let out="";
  for(let i=0;i<s.length;i++){const ch=s[i],nx=s[i+1]||"",nx2=s[i+2]||"";
    if(ch==="\u0002"){out+="ߜ";continue}
    if(ch==="n"&&(i===0||!/[a-zɛɔéè]/.test(s[i-1]))&&!/[a-zɛɔ]/.test(nx)){out+="ߒ";continue}
    if(ch==="n"&&isV(s[i-1])&&!isV(nx)&&nx!=="n"){out+="߲";continue}
    if(NKO[ch]){out+=NKO[ch];continue}
    out+={"?":"؟",",":"߸","’":"","'":"","…":"…"}[ch]??ch}return out};
window.GNscript={toAdlam,toNko,respell};

/* --- decorate the lexicon after each render: listen button, Adlam or N'ko line --- */
const decorate=l=>{const k=keyOf(l),box=$("#lex");if(!box)return;
  $$("dd",box).forEach(dd=>{if(dd.dataset.dec)return;dd.dataset.dec="1";const w=(dd.childNodes[0]?.textContent||"").trim();if(!w)return;
    dd.insertAdjacentHTML("afterbegin",play(w));
    if(k===AD)dd.insertAdjacentHTML("beforeend",`<span class="lx-scr adlam" lang="ff-Adlm" dir="rtl">${esc(toAdlam(w))}</span>`);
    if(k===NK)dd.insertAdjacentHTML("beforeend",`<span class="lx-scr nko" lang="emk-Nkoo" dir="rtl">${esc(toNko(w))}</span>`)});
  const note=$("#lexnote");if(note)note.innerHTML=(k===AD?`<p><b>Adlam.</b> Sous chaque mot, sa transcription en adlam, l'alphabet créé en 1989 en Guinée par Ibrahima et Abdoulaye Barry pour écrire le pular. Elle est produite automatiquement à partir de l'orthographe latine : faites-la relire par un enseignant d'adlam avant de l'imprimer.</p>`:
    k===NK?`<p><b>N'ko.</b> Sous chaque mot, sa transcription en N'ko, l'écriture créée en 1949 par Souleymane Kanté. Elle est produite automatiquement et ne note ni les tons ni la longueur des voyelles, que le N'ko écrit d'ordinaire : c'est une aide à la lecture, pas une orthographe de référence.</p>`:"")+
    (CAN_SPEAK?`<p>Le bouton ▶ fait lire une <b>approximation</b> par la voix française de votre appareil : aucune voix de synthèse n'existe encore pour cette langue. Les tons ne sont pas rendus ; l'oreille d'un locuteur reste la meilleure école.</p>`:"")};
$("#lex")?.addEventListener("click",e=>{const b=e.target.closest(".lx-say");if(b)speak(b,b.dataset.w)});
window.__lexDecorate=decorate;

/* --- flashcards and quiz --- */
const LEARN_GROUPS=/salut|politesse|present|question|nombre|matin|apres-midi|soir|marche|manger|sante|temps/;
const deckOf=l=>{const seen=new Set();return (LEX[l]||[]).filter(g=>LEARN_GROUPS.test(nrm(g[0]))).flatMap(g=>g[1].map(p=>({fr:p[0],w:String(p[1]).trim(),g:g[0]})))
  .filter(c=>c.w&&c.w.length<=34&&!seen.has(nrm(c.fr))&&seen.add(nrm(c.fr)))};
const STORE="gn-lex-known";
const known=()=>{try{return JSON.parse(localStorage.getItem(STORE)||"{}")}catch(err){return {}}};
const saveKnown=k=>{try{localStorage.setItem(STORE,JSON.stringify(k))}catch(err){/* private mode: progress lives for this visit only */}};
let K=known();
const lrn=$("#lexlearn");if(!lrn)return;
let lang=Object.keys(LEX)[0],mode="",deck=[],idx=0,score=0,qn=0;
const shuffle=a=>{const b=[...a];for(let i=b.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[b[i],b[j]]=[b[j],b[i]]}return b};
const scr=w=>{const k=keyOf(lang);return k===AD?`<span class="lx-scr adlam" lang="ff-Adlm" dir="rtl">${esc(toAdlam(w))}</span>`:k===NK?`<span class="lx-scr nko" lang="emk-Nkoo" dir="rtl">${esc(toNko(w))}</span>`:""};
const head=()=>{const d=deckOf(lang),kn=d.filter(c=>(K[lang]||{})[c.fr]).length;
  return `<div class="ll-head"><div><span class="eyebrow">Apprendre les salutations</span><p class="small muted">${esc(lang)} · ${d.length} mots et phrases · ${kn} déjà acquis</p></div>
    <div class="ll-btns"><button type="button" class="chip${mode==="cards"?" on":""}" data-m="cards">Cartes mémoire</button><button type="button" class="chip${mode==="quiz"?" on":""}" data-m="quiz">Quiz de 10 questions</button>${kn?`<button type="button" class="chip" data-m="reset">Remettre à zéro</button>`:""}</div></div>`};
const card=()=>{if(!deck.length)return`<p class="ll-done">Tout est acquis pour ${esc(lang)}. Bravo ! Remettez à zéro pour recommencer.</p>`;const c=deck[idx%deck.length];
  return `<div class="ll-card" tabindex="0" role="button" aria-label="Retourner la carte"><div class="ll-f"><small>${esc(c.g)}</small><b>${esc(c.fr)}</b><em>Touchez pour voir la réponse</em></div>
    <div class="ll-b" hidden><small>${esc(lang)}</small><b>${esc(c.w)}</b>${scr(c.w)}${play(c.w)}</div></div>
    <div class="ll-act"><button type="button" class="ll-no">À revoir</button><span>${idx%deck.length+1} / ${deck.length}</span><button type="button" class="ll-yes">Je le savais</button></div>`};
const question=()=>{if(qn>=10)return`<div class="ll-done"><b>${score} / 10</b><p>${score>=8?"Excellent : vous êtes prêt pour le marché !":score>=5?"Bien : encore quelques révisions.":"Revoyez les cartes mémoire, puis réessayez."}</p><button type="button" class="chip on" data-m="quiz">Rejouer</button></div>`;
  const d=deckOf(lang),c=deck[qn],toLocal=qn%2===0,opts=shuffle([c,...shuffle(d.filter(x=>x.fr!==c.fr&&x.w!==c.w)).slice(0,3)]);
  return `<div class="ll-q"><small>Question ${qn+1} / 10 · ${toLocal?`Comment dit-on, en ${esc(lang)} ?`:"Que veut dire ?"}</small><b>${esc(toLocal?c.fr:c.w)}</b>${toLocal?"":scr(c.w)+play(c.w)}
    <div class="ll-opts">${opts.map(o=>`<button type="button" data-ok="${o===c?1:0}">${esc(toLocal?o.w:o.fr)}</button>`).join("")}</div></div><p class="ll-sc">Score : ${score}</p>`};
const draw=()=>{lrn.innerHTML=head()+`<div class="ll-body">${mode==="cards"?card():mode==="quiz"?question():`<p class="small muted">Révisez les salutations, les nombres et les phrases du marché avec des cartes à retourner, ou testez-vous en dix questions. Vos progrès restent sur cet appareil.</p>`}</div>`};
const start=m=>{mode=m;const d=deckOf(lang);
  if(m==="cards"){deck=shuffle(d.filter(c=>!(K[lang]||{})[c.fr]));idx=0}
  if(m==="quiz"){deck=shuffle(d).slice(0,10);qn=0;score=0;if(deck.length<4){mode="";}}draw()};
lrn.addEventListener("click",e=>{const m=e.target.closest("[data-m]");
  if(m){if(m.dataset.m==="reset"){K={...K,[lang]:{}};saveKnown(K);start("cards");return}start(m.dataset.m);return}
  const sb=e.target.closest(".lx-say");if(sb){speak(sb,sb.dataset.w);return}
  const cd=e.target.closest(".ll-card");if(cd){const b=cd.querySelector(".ll-b"),f=cd.querySelector(".ll-f");const show=b.hidden;b.hidden=!show;f.hidden=show;return}
  if(e.target.closest(".ll-yes")){const c=deck[idx%deck.length];K={...K,[lang]:{...(K[lang]||{}),[c.fr]:1}};saveKnown(K);deck=deck.filter(x=>x!==c);draw();return}
  if(e.target.closest(".ll-no")){idx++;draw();return}
  const o=e.target.closest(".ll-opts button");if(o&&!o.parentElement.dataset.done){o.parentElement.dataset.done="1";const ok=o.dataset.ok==="1";if(ok)score++;
    $$("button",o.parentElement).forEach(b=>b.classList.add(b.dataset.ok==="1"?"good":b===o?"bad":"off"));setTimeout(()=>{qn++;draw()},ok?700:1500)}});
lrn.addEventListener("keydown",e=>{const cd=e.target.closest(".ll-card");if(cd&&(e.key==="Enter"||e.key===" ")){e.preventDefault();cd.click()}});
window.__lexLearn=l=>{lang=l;mode="";draw()};
const cur=$("#lextabs .tab.on")?.dataset.lang||lang;lang=cur;decorate(cur);draw();
})();
