/* ===== Pistes 1, 2, 7, 8 : itinéraires hors ligne, position, export PDF/PNG, signalement d'erreur ===== */
/* Inlined by build.py inside the app IIFE, after the national and regional maps are built. */
const GN={};
/* ---------- capabilities (resolved early, used on click) ---------- */
const capOf=name=>{const p=(window.claude&&typeof claude.use==="function")?claude.use(name).catch(()=>null):Promise.resolve(null);
  return ()=>Promise.race([p,new Promise(r=>setTimeout(()=>r(null),4000))])};
const getDownloads=capOf("downloads"),getDb=capOf("db"),getUser=capOf("user");
const say=(el,t)=>{if(el)el.textContent=t};
async function saveFile(name,blob,msg){const d=await getDownloads();
  if(d){try{await d.save({filename:name,data:blob});say(msg,"Fichier enregistré : "+name);return}
    catch(e){const c=e&&e.code;if(c==="declined"){say(msg,"Enregistrement annulé.");return}if(c==="rate_limited"){say(msg,"Une demande est déjà ouverte : patientez puis réessayez.");return}
      if(c==="host_unavailable"){say(msg,"Cette application ne peut pas enregistrer de fichier : ouvrez le guide dans un navigateur.");return}}}
  const u=URL.createObjectURL(blob),a=document.createElement("a");a.href=u;a.download=name;document.body.appendChild(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(u),60000);say(msg,"Téléchargement lancé : "+name)}
GN.saveFile=saveFile;

/* ---------- minimal PDF writer: one landscape page, one JPEG, Helvetica text ---------- */
const W1={"’":0x92,"‘":0x91,"“":0x93,"”":0x94,"–":0x96,"—":0x97,"œ":0x9C,"Œ":0x8C,"…":0x85," ":0x20," ":0x20,"→":0x3E};
const asc=t=>[...t].map(c=>c.charCodeAt(0));
const lat1=t=>{const o=[];for(const ch of String(t)){const c=ch.codePointAt(0);const b=W1[ch]??(c<256?c:63);if(b===40||b===41||b===92)o.push(92);o.push(b)}return o};
function wrap(t,max){const out=[];let line="";for(const w of t.split(" ")){if((line+" "+w).trim().length>max){out.push(line.trim());line=w}else line+=" "+w}if(line.trim())out.push(line.trim());return out}
function makePdf(jpg,iw,ih,fmt,title,sub,foot){
  const [PW,PH]=fmt==="A3"?[1190.55,841.89]:[841.89,595.28],M=28,TOP=46,BOT=34;
  const aw=PW-2*M,ah=PH-2*M-TOP-BOT,s=Math.min(aw/iw,ah/ih),dw=iw*s,dh=ih*s,dx=M+(aw-dw)/2,dy=M+BOT+(ah-dh)/2,f=n=>n.toFixed(2);
  const T=(font,size,x,y,t)=>[...asc(`BT /${font} ${size} Tf ${f(x)} ${f(y)} Td (`),...lat1(t),...asc(") Tj ET\n")];
  let c=[...asc(`q ${f(dw)} 0 0 ${f(dh)} ${f(dx)} ${f(dy)} cm /Im0 Do Q\n0.08 0.1 0.09 rg\n`),...T("F2",15,M,PH-M-14,title),...asc("0.35 0.35 0.33 rg\n"),...T("F1",8.5,M,PH-M-29,sub)];
  wrap(foot,Math.floor(aw/3.4)).slice(0,3).forEach((l,i)=>{c=c.concat(T("F1",6.8,M,M+20-i*8.5,l))});
  const parts=[],offs=[];let len=0;const push=a=>{const u=a instanceof Uint8Array?a:new Uint8Array(a);parts.push(u);len+=u.length};
  const obj=(n,head,stream)=>{offs[n]=len;push(asc(`${n} 0 obj\n${head}\n`));if(stream){push(asc("stream\n"));push(stream);push(asc("\nendstream\n"))}push(asc("endobj\n"))};
  push(asc("%PDF-1.4\n%âãÏÓ\n"));
  obj(1,"<< /Type /Catalog /Pages 2 0 R >>");obj(2,"<< /Type /Pages /Kids [3 0 R] /Count 1 >>");
  obj(3,`<< /Type /Page /Parent 2 0 R /MediaBox [0 0 ${f(PW)} ${f(PH)}] /Resources << /XObject << /Im0 5 0 R >> /Font << /F1 6 0 R /F2 7 0 R >> >> /Contents 4 0 R >>`);
  obj(4,`<< /Length ${c.length} >>`,new Uint8Array(c));
  obj(5,`<< /Type /XObject /Subtype /Image /Width ${iw} /Height ${ih} /ColorSpace /DeviceRGB /BitsPerComponent 8 /Filter /DCTDecode /Length ${jpg.length} >>`,jpg);
  obj(6,"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>");obj(7,"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold /Encoding /WinAnsiEncoding >>");
  const xref=len;push(asc(`xref\n0 8\n0000000000 65535 f \n${offs.slice(1).map(o=>String(o).padStart(10,"0")+" 00000 n \n").join("")}trailer\n<< /Size 8 /Root 1 0 R >>\nstartxref\n${xref}\n%%EOF\n`));
  return new Blob(parts,{type:"application/pdf"})}

/* ---------- rasterise an SVG map (computed styles inlined) ---------- */
const SPROPS=["fill","fill-opacity","stroke","stroke-opacity","stroke-dasharray","stroke-linecap","stroke-linejoin","opacity","visibility","font-family","font-size","font-weight","font-style","letter-spacing","text-anchor","paint-order","mix-blend-mode"];
async function svgToCanvas(svg,k){const r=svg.getBoundingClientRect(),W=Math.round(r.width*k),H=Math.round(r.height*k),cl=svg.cloneNode(true),a=svg.querySelectorAll("*"),b=cl.querySelectorAll("*");
  for(let i=0;i<a.length;i++){const cs=getComputedStyle(a[i]);if(cs.display==="none"){b[i].setAttribute("display","none");continue}
    let st=SPROPS.map(p=>`${p}:${cs.getPropertyValue(p)}`).join(";");const sw=parseFloat(cs.getPropertyValue("stroke-width"))||0;
    st+=`;stroke-width:${cs.getPropertyValue("vector-effect")==="non-scaling-stroke"?sw*k+"px;vector-effect:non-scaling-stroke":cs.getPropertyValue("stroke-width")}`;b[i].setAttribute("style",st)}
  cl.setAttribute("xmlns","http://www.w3.org/2000/svg");cl.setAttribute("width",W);cl.setAttribute("height",H);cl.removeAttribute("class");
  const url=URL.createObjectURL(new Blob([new XMLSerializer().serializeToString(cl)],{type:"image/svg+xml"}));
  try{const img=new Image();img.src=url;await img.decode();const c=document.createElement("canvas");c.width=W;c.height=H;const x=c.getContext("2d");x.fillStyle="#0b161a";x.fillRect(0,0,W,H);x.drawImage(img,0,0,W,H);
    if(svg._cv&&svg._cv.width)x.drawImage(svg._cv,0,0,W,H);return c}finally{URL.revokeObjectURL(url)}}
function decorate(c,pxPerKm){const x=c.getContext("2d"),u=c.width/1000,km=[1,2,5,10,20,25,50,100,200].find(k=>k*pxPerKm>=c.width*.12)||200,w=km*pxPerKm,X=24*u,Y=c.height-26*u;
  x.fillStyle="rgba(8,12,10,.82)";x.fillRect(X-10*u,Y-26*u,w+20*u+70*u,40*u);x.fillStyle="#f2ecdf";x.fillRect(X,Y,w,3.2*u);x.fillRect(X,Y-6*u,1.6*u,9*u);x.fillRect(X+w-1.6*u,Y-6*u,1.6*u,9*u);
  x.font=`600 ${12*u}px "Helvetica Neue",Arial,sans-serif`;x.fillText(km+" km",X+w+10*u,Y+4*u);
  const nx=c.width-34*u,ny=30*u;x.fillStyle="#c9a55c";x.beginPath();x.moveTo(nx,ny-16*u);x.lineTo(nx+7*u,ny+6*u);x.lineTo(nx,ny+1*u);x.lineTo(nx-7*u,ny+6*u);x.closePath();x.fill();
  x.fillStyle="#f2ecdf";x.textAlign="center";x.fillText("N",nx,ny+20*u);x.textAlign="left";return c}
const FOOT="Guide touristique de la Guinée. Données : © contributeurs OpenStreetMap (ODbL) ; limites administratives geoBoundaries (OCHA, PAM ; CC BY 3.0 IGO) ; relief : Terrain Tiles (Mapzen, AWS Open Data ; SRTM et autres sources). Itinéraires, saison des pluies et couverture mobile sont des estimations.";
async function exportMap(src,fmt,msg){say(msg,"Préparation du fichier…");
  try{const {canvas,pxPerKm,title,sub}=await src();decorate(canvas,pxPerKm);const day=new Date().toISOString().slice(0,10),base=title.normalize("NFD").replace(/[̀-ͯ]/g,"").replace(/[^A-Za-z0-9]+/g,"-").replace(/^-|-$/g,"").toLowerCase();
    if(fmt==="png"){const b=await new Promise(r=>canvas.toBlob(r,"image/png"));await saveFile(`${base}-${day}.png`,b,msg);return}
    const jb=await new Promise(r=>canvas.toBlob(r,"image/jpeg",.9)),jpg=new Uint8Array(await jb.arrayBuffer());
    await saveFile(`${base}-${fmt}-${day}.pdf`,makePdf(jpg,canvas.width,canvas.height,fmt,title,`${sub} · ${fmt} paysage · ${new Date().toLocaleDateString("fr-FR")}`,FOOT),msg)}
  catch(e){say(msg,"Export impossible dans ce navigateur.")}}
GN.exportMap=exportMap;
const toolsHtml=(me)=>`<div class="map-tools" role="group" aria-label="Outils de la carte">${me?`<button data-x="me">◎ Me situer</button><span class="sep"></span>`:""}<span class="lbl">Exporter</span><button data-x="A4">PDF A4</button><button data-x="A3">PDF A3</button><button data-x="png">Image PNG</button><small aria-live="polite"></small></div>`;
GN.toolsHtml=toolsHtml;
const svgSrc=(svg,title,sub)=>async()=>{const r=svg.getBoundingClientRect(),k=Math.min(3,3200/r.width),canvas=await svgToCanvas(svg,k);return {canvas,pxPerKm:canvas.width/svg._v[2]*GEO.km100/100,title,sub}};

/* ---------- position (national map) ---------- */
const LON0=-15.25,LAT1=12.85,COS10=Math.cos(10*Math.PI/180),KP=1000/((-7.45-LON0)*COS10);
const ll2px=(lon,lat)=>[(lon-LON0)*COS10*KP,(LAT1-lat)*KP],px2ll=(x,y)=>[x/(COS10*KP)+LON0,LAT1-y/KP];
GN.px2ll=px2ll;
function locate(){return new Promise((res,rej)=>{if(!navigator.geolocation){rej(new Error("none"));return}
  navigator.geolocation.getCurrentPosition(p=>res(p.coords),e=>rej(e),{enableHighAccuracy:true,timeout:15000,maximumAge:60000})})}
const geoErr=e=>e&&e.code===1?"Localisation refusée : autorisez-la dans votre navigateur pour vous situer.":e&&e.message==="none"?"La localisation n'est pas disponible dans ce navigateur.":"Position introuvable pour le moment (réseau ou GPS).";
GN.locate=locate;GN.geoErr=geoErr;
let ME=null;
function showMe(){gsvg.querySelectorAll(".m-me").forEach(e=>e.remove());if(!ME)return;const sym=gsvg.querySelector(".m-sym");
  sym.insertAdjacentHTML("beforeend",`<g class="z m-me" data-x="${ME.x.toFixed(1)}" data-y="${ME.y.toFixed(1)}"><circle class="acc" r="11"/><circle class="dot" r="5.5"/></g>`);setView(gsvg,gsvg._v)}

/* ---------- offline routing ---------- */
const SPD=[60,35,50, 52,32,44, 45,28,35, 38,24,28, 30,20,22];
const RAIN=(cls,surf)=>surf===0?.95:surf===1?.55:(cls<=1?.85:.65);
let RG=null;
async function graph(){if(RG)return RG;const buf=new Uint8Array(await unz(PK.route));let i=0;
  const rd=()=>{let v=0,s=1,c;do{c=buf[i++];v+=(c&127)*s;s*=128}while(c&128);return v},zz=v=>v%2?-(v+1)/2:v/2;
  const nV=rd(),QX=new Int32Array(nV),QY=new Int32Array(nV);let x=0,y=0;for(let k=0;k<nV;k++){x+=zz(rd());y+=zz(rd());QX[k]=x;QY[k]=y}
  const nE=rd(),EA=new Int32Array(nE),EB=new Int32Array(nE),EL=new Float32Array(nE),EC=new Uint8Array(nE),EP=new Array(nE),deg=new Int32Array(nV+1);
  for(let k=0;k<nE;k++){const a=rd(),b=rd();EA[k]=a;EB[k]=b;EL[k]=rd()*10;EC[k]=rd();const n=rd();deg[a]++;deg[b]++;
    if(n){const p=new Float32Array(n*2);let lx=QX[a],ly=QY[a];for(let j=0;j<n;j++){lx+=zz(rd());ly+=zz(rd());p[2*j]=lx/50;p[2*j+1]=ly/50}EP[k]=p}}
  const OFF=new Int32Array(nV+1);for(let k=0;k<nV;k++)OFF[k+1]=OFF[k]+deg[k];const fill=OFF.slice(0,nV),ADJ=new Int32Array(OFF[nV]);
  for(let k=0;k<nE;k++){ADJ[fill[EA[k]]++]=k;ADJ[fill[EB[k]]++]=k}
  const COMP=new Int32Array(nV).fill(-1),size=[];const st=new Int32Array(nV);
  for(let v=0;v<nV;v++){if(COMP[v]>=0)continue;const id=size.length;let top=0,n=0;st[top++]=v;COMP[v]=id;
    while(top){const u=st[--top];n++;for(let j=OFF[u];j<OFF[u+1];j++){const e=ADJ[j],w=EA[e]===u?EB[e]:EA[e];if(COMP[w]<0){COMP[w]=id;st[top++]=w}}}size.push(n)}
  const MAIN=size.indexOf(Math.max(...size)),VX=new Float32Array(nV),VY=new Float32Array(nV);for(let k=0;k<nV;k++){VX[k]=QX[k]/50;VY[k]=QY[k]/50}
  return RG={nV,VX,VY,EA,EB,EL,EC,EP,OFF,ADJ,COMP,MAIN}}
function snap(G,x,y){let best=-1,bd=Infinity;for(let k=0;k<G.nV;k++){if(G.COMP[k]!==G.MAIN)continue;const dx=G.VX[k]-x,dy=G.VY[k]-y,d=dx*dx+dy*dy;if(d<bd){bd=d;best=k}}return [best,Math.sqrt(bd)*100/GEO.km100]}
function dijkstra(G,s,t,rain){const n=G.nV,D=new Float64Array(n).fill(Infinity),PE=new Int32Array(n).fill(-1),H=[];D[s]=0;H.push([0,s]);
  const up=i=>{while(i){const p=(i-1)>>1;if(H[p][0]<=H[i][0])break;[H[p],H[i]]=[H[i],H[p]];i=p}},
    down=i=>{for(;;){const l=2*i+1,r=l+1;let m=i;if(l<H.length&&H[l][0]<H[m][0])m=l;if(r<H.length&&H[r][0]<H[m][0])m=r;if(m===i)break;[H[m],H[i]]=[H[i],H[m]];i=m}};
  while(H.length){const [d,u]=H[0];const last=H.pop();if(H.length){H[0]=last;down(0)}if(d>D[u])continue;if(u===t)break;
    for(let j=G.OFF[u];j<G.OFF[u+1];j++){const e=G.ADJ[j],v=G.EA[e]===u?G.EB[e]:G.EA[e],c=G.EC[e],cls=(c/3)|0,sf=c%3,sp=SPD[c]*(rain?RAIN(cls,sf):1),nd=d+G.EL[e]/1000/sp;
      if(nd<D[v]){D[v]=nd;PE[v]=e;H.push([nd,v]);up(H.length-1)}}}
  if(!isFinite(D[t]))return null;const edges=[];for(let v=t;v!==s;){const e=PE[v];edges.push([e,v]);v=G.EA[e]===v?G.EB[e]:G.EA[e]}edges.reverse();
  const pts=[],km=[0,0,0];let hours=D[t];pts.push([G.VX[s],G.VY[s]]);
  for(const [e,to] of edges){const fwd=G.EB[e]===to,p=G.EP[e],mid=[];if(p)for(let j=0;j<p.length;j+=2)mid.push([p[j],p[j+1]]);if(!fwd)mid.reverse();mid.forEach(q=>pts.push(q));pts.push([G.VX[to],G.VY[to]]);km[G.EC[e]%3]+=G.EL[e]/1000}
  return {pts,km,hours,verts:edges.map(x=>x[1])}}

/* place index for the route fields (punctuation and accents ignored) */
const pkey=t=>nrm(t).replace(/[^a-z0-9]/g,"");
const PL=(()=>{const L=[],seen=new Set(),add=(n,x,y,k,rank)=>{const key=nrm(n)+"|"+Math.round(x/3)+"|"+Math.round(y/3);if(seen.has(key))return;seen.add(key);L.push({n,x,y,k,rank,q:pkey(n)})};
  GEO.towns.forEach(t=>add(t.n,t.x,t.y,t.cap?"Capitale":"Chef-lieu de préfecture",0));
  PIN.forEach(p=>add(p.site.s,p.x,p.y,"Site · préfecture de "+p.site.pref,1));
  Object.entries(GEO.places).forEach(([r,P])=>P.forEach(p=>add(p[2],p[0],p[1],(p[3]===2?"Hameau":"Ville ou village")+" · "+RLAB[r],p[3]===2?3:2)));return L})();
function suggest(q){q=pkey(q);if(q.length<2)return [];const a=[],b=[];for(const p of PL){if(p.q.startsWith(q))a.push(p);else if(p.q.includes(q))b.push(p)}
  return [...a.sort((x,y)=>x.rank-y.rank||x.n.length-y.n.length),...b.sort((x,y)=>x.rank-y.rank)].slice(0,8)}
const fmtH=h=>{const m=Math.max(5,Math.round(h*60/5)*5);return m<60?m+" min":Math.floor(m/60)+" h"+(m%60?" "+String(m%60).padStart(2,"0"):"")};

$("#gmap-layers").insertAdjacentHTML("afterend",toolsHtml(true)+`
<div class="route rv in" id="route"><div class="route-h"><span class="eyebrow">Itinéraire hors ligne</span><h4>Calculer un trajet entre deux lieux</h4>
<p class="small muted">Plus de 80 000 km de routes et de pistes, calculés dans votre navigateur, sans connexion. Distance, durée estimée et part de route bitumée.</p></div>
<form class="route-f" autocomplete="off"><div class="rt-in"><label for="rt-a">Départ</label><input id="rt-a" placeholder="Ville, village ou site…" role="combobox" aria-autocomplete="list" aria-expanded="false"><ul class="rt-sug" role="listbox" hidden></ul></div>
<button type="button" class="rt-swap" aria-label="Inverser départ et arrivée">⇄</button>
<div class="rt-in"><label for="rt-b">Arrivée</label><input id="rt-b" placeholder="Ville, village ou site…" role="combobox" aria-autocomplete="list" aria-expanded="false"><ul class="rt-sug" role="listbox" hidden></ul></div>
<label class="rt-rain"><input type="checkbox" id="rt-rain"> Saison des pluies (juillet–septembre)</label><button type="submit" class="rt-go">Calculer l'itinéraire</button><button type="button" class="rt-me">◎ Partir de ma position</button></form>
<div class="rt-res" aria-live="polite"></div></div>`);
const tools=$("#gmap-c").closest(".map-grid").parentElement.querySelector(".map-tools"),tmsg=tools.querySelector("small");
tools.addEventListener("click",async e=>{const b=e.target.closest("button");if(!b)return;const x=b.dataset.x;
  if(x==="me"){say(tmsg,"Recherche de votre position…");try{const c=await locate(),[px,py]=ll2px(c.longitude,c.latitude);
      if(px<0||py<0||px>GEO.W||py>GEO.H){say(tmsg,"Vous êtes en dehors de la carte de la Guinée.");return}
      ME={x:px,y:py,lon:c.longitude,lat:c.latitude};showMe();zoomTo(padView([px-25,py-20,px+25,py+20],.1),null);say(tmsg,`Vous êtes ici (précision ±${Math.round(c.accuracy)} m).`)}catch(err){say(tmsg,geoErr(err))}return}
  exportMap(svgSrc(gsvg,"Carte de la Guinée","Préfectures, routes, relief et sites touristiques"),x,tmsg)});
const RT=$("#route"),ia=$("#rt-a"),ib=$("#rt-b"),rres=RT.querySelector(".rt-res");const SEL=new Map();
function bindSug(inp){const ul=inp.parentElement.querySelector(".rt-sug");let items=[],act=-1;
  const close=()=>{ul.hidden=true;inp.setAttribute("aria-expanded","false");act=-1};
  const pick=p=>{inp.value=p.n;SEL.set(inp,p);close()};
  const render=()=>{ul.innerHTML=items.map((p,i)=>`<li role="option" data-i="${i}" class="${i===act?"act":""}"><b>${esc(p.n)}</b><small>${esc(p.k)}</small></li>`).join("");ul.hidden=!items.length;inp.setAttribute("aria-expanded",String(!!items.length))};
  inp.addEventListener("input",()=>{SEL.delete(inp);items=suggest(inp.value);act=-1;render()});
  inp.addEventListener("keydown",e=>{if(ul.hidden)return;if(e.key==="ArrowDown"||e.key==="ArrowUp"){e.preventDefault();act=(act+(e.key==="ArrowDown"?1:-1)+items.length)%items.length;render()}
    else if(e.key==="Enter"&&act>=0){e.preventDefault();pick(items[act])}else if(e.key==="Escape")close()});
  ul.addEventListener("mousedown",e=>{const li=e.target.closest("li");if(li){e.preventDefault();pick(items[+li.dataset.i])}});
  inp.addEventListener("blur",()=>setTimeout(close,120))}
bindSug(ia);bindSug(ib);
const resolve=inp=>{if(SEL.has(inp))return SEL.get(inp);const s=suggest(inp.value);if(s.length)SEL.set(inp,s[0]);return s[0]||null};
RT.querySelector(".rt-swap").addEventListener("click",()=>{const a=ia.value,b=ib.value,sa=SEL.get(ia),sb=SEL.get(ib);ia.value=b;ib.value=a;SEL.delete(ia);SEL.delete(ib);if(sb)SEL.set(ia,sb);if(sa)SEL.set(ib,sa)});
RT.querySelector(".rt-me").addEventListener("click",async()=>{rres.innerHTML=`<p class="small muted">Recherche de votre position…</p>`;
  try{const c=await locate(),[x,y]=ll2px(c.longitude,c.latitude);if(x<0||y<0||x>GEO.W||y>GEO.H){rres.innerHTML=`<p class="small">Vous êtes en dehors de la Guinée : choisissez un lieu de départ.</p>`;return}
    ME={x,y};showMe();ia.value="Ma position";SEL.set(ia,{n:"Ma position",x,y,k:"GPS",rank:0});rres.innerHTML=`<p class="small muted">Position trouvée. Choisissez maintenant l'arrivée.</p>`}catch(e){rres.innerHTML=`<p class="small">${esc(geoErr(e))}</p>`}});
let lastRoute=null;
async function runRoute(){const a=resolve(ia),b=resolve(ib);if(!a||!b){rres.innerHTML=`<p class="small">Choisissez un départ et une arrivée dans la liste proposée.</p>`;return}
  if(a.n===b.n&&a.x===b.x){rres.innerHTML=`<p class="small">Le départ et l'arrivée sont identiques.</p>`;return}
  ia.value=a.n;ib.value=b.n;rres.innerHTML=`<p class="small muted">Calcul en cours…</p>`;await new Promise(r=>setTimeout(r,20));
  let G;try{G=await graph()}catch(e){rres.innerHTML=`<p class="small">Le réseau routier n'a pas pu être chargé dans ce navigateur.</p>`;return}
  const rain=$("#rt-rain").checked,[sa,da]=snap(G,a.x,a.y),[sb,db]=snap(G,b.x,b.y);
  if(da>25||db>25){rres.innerHTML=`<p class="small">${esc(da>25?a.n:b.n)} est à plus de 25 km du réseau routier cartographié (île, zone sans route connue) : itinéraire impossible.</p>`;return}
  const R=dijkstra(G,sa,sb,rain);if(!R){rres.innerHTML=`<p class="small">Aucun itinéraire trouvé entre ces deux lieux.</p>`;return}
  const off=da+db,hours=R.hours+off/15,tot=R.km[0]+R.km[1]+R.km[2],pc=v=>Math.round(v/tot*100),unp=R.km[1]+R.km[2]*.5;
  const vs=new Set(R.verts),towns=GEO.towns.filter(t=>t.n!==a.n&&t.n!==b.n).map(t=>{let best=Infinity,idx=0;R.pts.forEach((p,i)=>{const d=(p[0]-t.x)**2+(p[1]-t.y)**2;if(d<best){best=d;idx=i}});return {t,best,idx}}).filter(o=>Math.sqrt(o.best)*100/GEO.km100<3).sort((x,y)=>x.idx-y.idx).map(o=>o.t.n);
  rres.innerHTML=`<div class="rt-sum"><div><b>${Math.round(tot+off).toLocaleString("fr-FR")} km</b><span>distance</span></div><div><b>${fmtH(hours)}</b><span>durée estimée${rain?" (pluies)":""}</span></div><div><b>${pc(R.km[0])} %</b><span>bitumé</span></div><div><b>${pc(R.km[1])} %</b><span>non bitumé</span></div>${R.km[2]>.5?`<div><b>${pc(R.km[2])} %</b><span>revêtement inconnu</span></div>`:""}</div>
   <div class="rt-bar" aria-hidden="true"><i style="width:${pc(R.km[0])}%;background:#ead39a"></i><i style="width:${pc(R.km[1])}%;background:#cf8a55"></i><i style="width:${pc(R.km[2])}%;background:#6f7a73"></i></div>
   <p class="small"><b>${esc(a.n)}</b> → ${towns.length?towns.map(esc).join(" → ")+" → ":""}<b>${esc(b.n)}</b></p>
   ${unp/tot>.25?`<p class="small rt-warn">${rain?"En saison des pluies, ":"De juillet à septembre, "}les ${Math.round(R.km[1]+R.km[2]).toLocaleString("fr-FR")} km non bitumés ou non renseignés peuvent devenir très lents, voire impraticables : prévoyez un véhicule tout-terrain et renseignez-vous localement.</p>`:""}
   <p class="lg-note">Estimation à partir des routes et pistes d'OpenStreetMap (© contributeurs, ODbL) et de vitesses moyennes par type de voie et de revêtement, hors pauses, contrôles, bacs et état ponctuel des ponts.${off>1?` Comprend ${Math.round(off)} km d'approche hors réseau cartographié.`:""}</p>`;
  lastRoute={a,b,R};drawRoute()}
function drawRoute(){gsvg.querySelectorAll(".m-rgrp,.m-rpt").forEach(e=>e.remove());if(!lastRoute)return;const {a,b,R}=lastRoute,d="M"+R.pts.map(p=>p[0].toFixed(1)+" "+p[1].toFixed(1)).join("L");
  gsvg.querySelector(".m-sym").insertAdjacentHTML("beforebegin",`<g class="m-rgrp"><path class="m-route cas" d="${d}"/><path class="m-route" d="${d}"/></g>`);
  const sym=gsvg.querySelector(".m-sym");[[a,"A"],[b,"B"]].forEach(([p,l])=>sym.insertAdjacentHTML("beforeend",`<g class="z m-rpt" data-x="${p.x.toFixed(1)}" data-y="${p.y.toFixed(1)}"><circle r="9"/><text y="3.6">${l}</text></g>`));
  let x0=1e9,y0=1e9,x1=-1e9,y1=-1e9;R.pts.forEach(p=>{x0=Math.min(x0,p[0]);y0=Math.min(y0,p[1]);x1=Math.max(x1,p[0]);y1=Math.max(y1,p[1])});
  setView(gsvg,gsvg._v);zoomTo(padView([x0,y0,x1,y1],.12),null);gcan.scrollIntoView({behavior:reduce?"auto":"smooth",block:"center"})}
RT.querySelector("form").addEventListener("submit",e=>{e.preventDefault();runRoute()});
$("#rt-rain").addEventListener("change",()=>{gcan.classList.toggle("on-rain",$("#rt-rain").checked);const lb=$('#gmap-layers [data-l="on-rain"]');if(lb){lb.classList.toggle("on",$("#rt-rain").checked);lb.setAttribute("aria-pressed",$("#rt-rain").checked)}if(lastRoute)runRoute()});

/* ---------- regional maps: export ---------- */
$$(".rsvg").forEach(svg=>{const can=svg.parentElement,id=svg.dataset.r;can.insertAdjacentHTML("afterend",toolsHtml(false));const tl=can.nextElementSibling,m=tl.querySelector("small");
  tl.addEventListener("click",e=>{const b=e.target.closest("button");if(b)exportMap(svgSrc(svg,"Guinée — "+RLAB[id],"Carte régionale : préfectures, sous-préfectures, localités et routes"),b.dataset.x,m)})});

/* ---------- report an error on a place (artifact db) ---------- */
const REP_MAX=50,REPT=["Information inexacte ou dépassée","Mauvais emplacement sur la carte","Photo qui ne correspond pas au lieu","Lieu fermé, détruit ou inaccessible","Proposer une légende ou un récit sur ce lieu","Autre"];
window.__report=x=>{const box=$("#fiche .f-report");if(!box)return;const pin=PIN.find(p=>p.site.i===x.i);let osm="";
  if(pin){const [lo,la]=px2ll(pin.x,pin.y);osm=`<a class="f-osm" href="https://www.openstreetmap.org/note/new#map=15/${la.toFixed(5)}/${lo.toFixed(5)}" target="_blank" rel="noopener">Corriger la carte sur OpenStreetMap ↗</a>`}
  box.innerHTML=`<h4>Une erreur sur ce lieu ?</h4><div class="f-rep-a"><button type="button" class="f-rep-btn">Signaler une erreur</button>${osm}</div>
  <form class="f-rep-form" hidden><label>Nature de l'erreur<select name="t">${REPT.map(t=>`<option>${t}</option>`).join("")}</select></label>
  <label>Votre remarque<textarea name="m" rows="4" maxlength="1200" required placeholder="Ce qui est inexact et, si vous la connaissez, l'information juste."></textarea></label>
  <p class="small muted">Sont enregistrés le nom du lieu, la nature de l'erreur, votre remarque et la date, rattachés à un identifiant anonyme de votre compte ; seul l'éditeur du guide peut les lire. N'écrivez pas de données personnelles.</p>
  <div class="f-rep-a"><button type="submit">Envoyer le signalement</button><button type="button" class="f-rep-x">Annuler</button></div><small class="f-rep-msg" aria-live="polite"></small></form>`;
  const f=box.querySelector("form"),msg=box.querySelector(".f-rep-msg");
  box.querySelector(".f-rep-btn").addEventListener("click",()=>{f.hidden=false;f.querySelector("textarea").focus()});
  box.querySelector(".f-rep-x").addEventListener("click",()=>{f.hidden=true});
  f.addEventListener("submit",async e=>{e.preventDefault();const t=f.t.value,m=f.m.value.trim();if(m.length<5){say(msg,"Décrivez l'erreur en quelques mots.");return}
    const sb=f.querySelector('[type="submit"]');sb.disabled=true;say(msg,"Envoi…");
    const db=await getDb(),rec={lieu:x.s,site:x.i,prefecture:x.pref,region:x.regName,type:t,message:m.slice(0,1200),date:new Date().toISOString()};
    if(!db){try{await navigator.clipboard.writeText(`${x.s} (${x.pref}) — ${t} : ${m}`);say(msg,"L'envoi n'est possible que depuis la version en ligne du guide. Votre remarque a été copiée dans le presse-papiers.")}catch(err){say(msg,"L'envoi n'est possible que depuis la version en ligne du guide.")}sb.disabled=false;return}
    try{const user=await getUser(),uid=user&&await user.id();if(!uid)throw new Error("no user");
      const ref=db.doc("signalements/"+uid),snap=await ref.get(),items=snap.exists?[...((snap.data()||{}).items||[])]:[];
      await ref.set({items:[...items,rec].slice(-REP_MAX)});f.reset();f.hidden=true;
      box.querySelector(".f-rep-btn").textContent="Merci : signalement envoyé";box.querySelector(".f-rep-btn").disabled=true}
    catch(err){say(msg,"Le signalement n'a pas pu être envoyé (connexion ou droits d'accès). Réessayez plus tard.");sb.disabled=false}})};
window.GN=GN;
