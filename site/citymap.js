/* ===== City street maps (canvas): Grand Conakry and the regional capitals ===== */
(function(){const host=$("#cky");if(!host||!PK.city)return;
const cv=host.querySelector("canvas"),tip=host.querySelector(".map-tip"),leg=$("#cky-leg"),ld=host.querySelector(".cky-load"),tabs=$("#cky-city");
let CKY=null,KEY=null,ready=false,V=null,V0=null,need=false,XD=0,ME=null;const CACHE={};
const dec=a=>{const o=new Array(a.length);let x=0,y=0;for(let i=0;i<a.length;i+=2){x+=a[i];y+=a[i+1];o[i]=x;o[i+1]=y}return o};
const addLine=(P,c)=>{P.moveTo(c[0],c[1]);for(let i=2;i<c.length;i+=2)P.lineTo(c[i],c[i+1])};
const addRing=(P,c)=>{addLine(P,c);P.closePath()};
let N,AR,RD,LAB,QP,CP,WAT,WATR,RAIL0,RAIL1,FER,PIER,RWY,TWY,LAND,km,BC=null,BCS=1500,bLoading=false;
const REFW=12000,BZ=2.2;
const RW={T:[3.2,"#ead39a"],P:[2.7,"#e8dcbc"],S:[2.1,"#dcd2bb"],R:[1.6,"#cfc6b2"],L:[1,"rgba(242,236,223,.62)"],V:[.6,"rgba(242,236,223,.38)"],K:[.8,"#b9925a"],F:[.55,"rgba(242,236,223,.45)"]};
const LAT="#cf8a55",ORDER=["F","K","V","L","R","S","P","T"],RPRIO={T:0,P:1,S:2,R:3,L:4,V:5,K:6,F:7};
const ACOL={water:"#0f2a33",wetland:"#14302c",mangrove:"#173a2f",wood:"#1a2c20",park:"#1f3324",sport:"#22372a",beach:"#3b3526",rock:"#2a2a26",cemetery:"#232b24",industrial:"#1d2024",airport:"#1f2321",resid:"#1d2621",comm:"#29281f",farm:"#1b281c",military:"#231f20",marketa:"#3a2f1c"};
const ALAB={resid:"Zone d'habitation",comm:"Zone commerciale",marketa:"Emprise de marché",mangrove:"Mangrove",wood:"Bois, forêt",park:"Parc, jardin, espace vert",farm:"Cultures, vergers",sport:"Stade, terrain de sport",beach:"Plage, sable",water:"Plan d'eau",wetland:"Zone humide",cemetery:"Cimetière",industrial:"Zone portuaire ou industrielle",military:"Terrain militaire",airport:"Aéroport",rock:"Rocher"};
const PCOL={airport:"#8cc3dc",ferry:"#8cc3dc",station:"#f2ecdf",monument:"#c9a55c",gov:"#ead39a",hospital:"#e2574c",health:"#ff8f7f",pharmacy:"#2fbf71",univ:"#b48ae0",school:"#c9a8ea",market:"#e9a23b",culture:"#d77fb0",stadium:"#6cc3a0",park:"#6cbf7a",mosque:"#3fae7a",church:"#8fb3e0",worship:"#9aa4b2",hotel:"#6f9fd8",post:"#e8c35a",service:"#7f8c9a",fuel:"#a39689",junction:"#f2ecdf",square:"#d6c08a",bridge:"#a9b8c2",beach:"#e8d3a0",cape:"#cfcfcf",peak:"#cfcfcf",waterfall:"#8cc3dc",landmark:"#9aa9b8"};
const PLAB={airport:"Aéroport",ferry:"Embarcadère, port",station:"Gare, gare routière",monument:"Monument, site historique",gov:"Administration, mairie, tribunal",hospital:"Hôpital",health:"Centre de santé public",pharmacy:"Pharmacie",univ:"Université, enseignement supérieur",school:"École, collège, lycée",market:"Marché",culture:"Musée, bibliothèque, salle culturelle",stadium:"Stade",park:"Parc, jardin",mosque:"Mosquée",church:"Église, cathédrale",worship:"Autre lieu de culte",hotel:"Hôtel, auberge",post:"Poste",service:"Police, pompiers",fuel:"Station-service",junction:"Carrefour, rond-point",square:"Place",bridge:"Pont",beach:"Plage",cape:"Pointe, cap",peak:"Sommet",waterfall:"Chute, cascade",landmark:"Château d'eau, repère"};
const GLY={hospital:"H",health:"+",pharmacy:"+",univ:"U",school:"É",market:"M",gov:"A",post:"P",hotel:"Hô",fuel:"E",station:"G",culture:"C",stadium:"S",ferry:"B",airport:"✈",service:"!"};
const PPRIO={airport:0,ferry:1,monument:1,stadium:2,hospital:2,cape:2,waterfall:2,gov:3,univ:3,market:3,beach:3,peak:3,station:3,junction:3,culture:4,square:4,bridge:4,park:4,mosque:5,church:5,service:5,health:5,pharmacy:5,hotel:5,post:5,worship:6,school:6,fuel:6,landmark:6};
let LY={major:true,minor:true,paths:true,bld:true,quart:true,poi:true,nature:true};
const zf=()=>REFW/V[2];
function build(){N=CKY.names;AR={};RD={};LAB=[];QP=[];CP=[];km=0;BC=null;bLoading=false;
  LAND=new Path2D();CKY.land.forEach(r=>addRing(LAND,dec(r)));
  Object.entries(CKY.areas).forEach(([k,ps])=>{const P=new Path2D();ps.forEach(p=>p.forEach(r=>addRing(P,dec(r))));AR[k]=P});
  Object.entries(CKY.roads).forEach(([c,ls])=>{const P=new Path2D(),B=new Path2D(),U=new Path2D();ls.forEach(l=>{const d=dec(l[1]),fl=l[2]||0;addLine((fl&4)&&c!=="K"?U:P,d);if(fl&1)addLine(B,d);
      let len=0,mx=0,my=0,ang=0,best=0,rs=0,rl=0,ra=null;
      for(let i=2;i<d.length;i+=2){const dx=d[i]-d[i-2],dy=d[i+1]-d[i-1],sl=Math.hypot(dx,dy),a=Math.atan2(dy,dx);len+=sl;
        let da=ra===null?0:Math.abs(a-ra);if(da>Math.PI)da=2*Math.PI-da;
        if(ra===null||da>.2){rs=i-2;rl=0;ra=a}rl+=sl;
        if(rl>best){best=rl;mx=(d[rs]+d[i])/2;my=(d[rs+1]+d[i+1])/2;ang=Math.atan2(d[i+1]-d[rs+1],d[i]-d[rs])}}
      km+=len*CKY.unit/1000;if(l[0]>=0&&len>40){if(ang>Math.PI/2)ang-=Math.PI;if(ang<-Math.PI/2)ang+=Math.PI;LAB.push({n:N[l[0]],c,x:mx,y:my,a:ang,len,seg:best})}});RD[c]=P;RD[c+"b"]=B;RD[c+"u"]=U});
  LAB.sort((a,b)=>RPRIO[a.c]-RPRIO[b.c]||b.len-a.len);
  WAT=new Path2D();WATR=new Path2D();CKY.water.forEach(w=>addLine(w[2]?WATR:WAT,dec(w[1])));
  RAIL0=new Path2D();RAIL1=new Path2D();CKY.rail.forEach(r=>addLine(r[0]?RAIL1:RAIL0,dec(r[1])));
  FER=new Path2D();CKY.ferry.forEach(f=>addLine(FER,dec(f[1])));PIER=new Path2D();CKY.pier.forEach(p=>addLine(PIER,dec(p)));
  RWY=new Path2D();TWY=new Path2D();CKY.runway.forEach(r=>addLine(r[0]?RWY:TWY,dec(r[1])));
  CKY.quartiers.forEach(q=>{const P=new Path2D();q.r.forEach(r=>addRing(P,dec(r)));QP.push({...q,P})});
  CKY.communes.forEach(c=>{const P=new Path2D();c.r.forEach(r=>addRing(P,dec(r)));CP.push({...c,P})});
  const asp=host.clientHeight/host.clientWidth||.7;V0=fit(CKY.view,asp);V=V0.slice();ready=true;ld.style.display="none";legend();draw()}
async function loadBld(){if(BC||bLoading||!PK.city[KEY].b)return;bLoading=true;const k=KEY,buf=new Uint8Array(await unz(PK.city[k].b));if(k!==KEY)return;
  const C=new Map();let i=0,px=0,py=0;const rd=()=>{let v=0,s=1,c;do{c=buf[i++];v+=(c&127)*s;s*=128}while(c&128);return v},zz=v=>v%2?-(v+1)/2:v/2;
  while(i<buf.length){const h=rd(),para=h&1,n=para?3:h>>1;let x=px+zz(rd()),y=py+zz(rd());px=x;py=y;const x0=x,y0=y;let x1=0,y1=0;const ck=Math.floor(x/BCS)+","+Math.floor(y/BCS);let P=C.get(ck);if(!P){P=new Path2D();C.set(ck,P)}
    P.moveTo(x,y);for(let j=1;j<n;j++){x+=zz(rd());y+=zz(rd());if(j===1){x1=x;y1=y}P.lineTo(x,y)}if(para)P.lineTo(x0+x-x1,y0+y-y1);P.closePath()}
  BC=C;bLoading=false;req()}
function fit(v,asp){let [x,y,w,h]=v;const m=w*.04;x-=m;y-=m;w+=2*m;h+=2*m;if(h/w<asp){const nh=w*asp;y-=(nh-h)/2;h=nh}else{const nw=h/asp;x-=(nw-w)/2;w=nw}return[x,y,w,h]}
const req=()=>{if(!need){need=true;requestAnimationFrame(()=>{need=false;draw()})}};
function draw(){if(!ready)return;const r=host.getBoundingClientRect(),dpr=XD||Math.min(devicePixelRatio||1,2),Wd=Math.round(r.width*dpr),Hd=Math.round(r.height*dpr);
  if(cv.width!==Wd||cv.height!==Hd){cv.width=Wd;cv.height=Hd;V[3]=V[2]*r.height/r.width}
  const c=cv.getContext("2d"),s=r.width/V[2],z=zf(),k=dpr*s,px=p=>p/s;
  c.setTransform(dpr,0,0,dpr,0,0);c.fillStyle="#0a1d26";c.fillRect(0,0,r.width,r.height);
  c.setTransform(k,0,0,k,-V[0]*k,-V[1]*k);c.lineJoin="round";c.lineCap="round";
  c.fillStyle="#18211c";c.fill(LAND,"evenodd");c.strokeStyle="rgba(140,195,220,.35)";c.lineWidth=px(1);c.stroke(LAND);
  if(LY.nature)["resid","comm","farm","military","mangrove","wetland","wood","park","sport","beach","rock","cemetery","industrial","airport","marketa","water"].forEach(a=>{if(AR[a]){c.fillStyle=ACOL[a];c.fill(AR[a],"evenodd")}});
  c.strokeStyle="#2a6075";c.lineWidth=px(.8);c.stroke(WAT);c.lineWidth=px(1.6);c.stroke(WATR);
  if(LY.bld&&z>=BZ){if(!BC)loadBld();else{const x0=Math.floor(V[0]/BCS),x1=Math.floor((V[0]+V[2])/BCS),y0=Math.floor(V[1]/BCS),y1=Math.floor((V[1]+V[3])/BCS);
    c.fillStyle=z>=6?"#3a433b":"#2f3831";if(z>=6){c.strokeStyle="rgba(234,211,154,.22)";c.lineWidth=px(.6)}
    for(let i=x0;i<=x1;i++)for(let j=y0;j<=y1;j++){const P=BC.get(i+","+j);if(P){c.fill(P);if(z>=6)c.stroke(P)}}}}
  c.fillStyle="#191f1c";c.fill(RWY);c.strokeStyle="#3a403c";c.lineWidth=px(Math.max(2,6*z/4));c.stroke(RWY);c.lineWidth=px(Math.max(1,2.5*z/4));c.stroke(TWY);
  c.strokeStyle="#8a8f8b";c.lineWidth=px(1.4);c.stroke(PIER);
  if(LY.quart){c.setLineDash([px(2),px(3)]);c.strokeStyle="rgba(234,211,154,.3)";c.lineWidth=px(.8);QP.forEach(q=>c.stroke(q.P));c.setLineDash([])}
  const zw=Math.min(3.2,Math.max(.55,Math.pow(z,.55)));
  ORDER.forEach(cl=>{if(!RD[cl])return;if(("TPSR".includes(cl)&&!LY.major)||("LV".includes(cl)&&!LY.minor)||("KF".includes(cl)&&!LY.paths))return;
    const [w,col]=RW[cl];let ww=w*zw;if("LV".includes(cl)&&z<1.6)ww=w*.55;if(cl==="F"&&z<3)return;if(cl==="V"&&z<2.2)return;
    if("TPSR".includes(cl)){c.strokeStyle="#0b161a";c.lineWidth=px(ww+1.6);c.stroke(RD[cl]);c.stroke(RD[cl+"u"])}
    if(cl==="K"||cl==="F")c.setLineDash(cl==="K"?[px(3),px(2.5)]:[px(1),px(2.5)]);
    c.strokeStyle=col;c.lineWidth=px(ww);c.stroke(RD[cl]);c.setLineDash([]);
    if(cl!=="K"&&cl!=="F"){c.strokeStyle=LAT;c.lineWidth=px(Math.max(ww*.9,.8));c.stroke(RD[cl+"u"])}
    if("TPSR".includes(cl)){c.strokeStyle="#f2ecdf";c.lineWidth=px(ww+.6);c.stroke(RD[cl+"b"])}});
  c.strokeStyle="#0b161a";c.lineWidth=px(4);c.stroke(RAIL0);c.setLineDash([px(5),px(4)]);c.strokeStyle="#f2ecdf";c.lineWidth=px(1.8);c.stroke(RAIL0);
  c.globalAlpha=.45;c.stroke(RAIL1);c.globalAlpha=1;c.strokeStyle="#8cc3dc";c.lineWidth=px(1.4);c.setLineDash([px(2),px(4)]);c.stroke(FER);c.setLineDash([]);
  c.setLineDash([px(6),px(4)]);c.strokeStyle="rgba(234,211,154,.75)";c.lineWidth=px(1.6);CP.forEach(q=>c.stroke(q.P));c.setLineDash([]);
  labels(c,r,s,z,dpr);scale(s)}
function labels(c,r,s,z,dpr){c.setTransform(dpr,0,0,dpr,0,0);const X=x=>(x-V[0])*s,Y=y=>(y-V[1])*s,G=new Map(),C=70;
  const cells=(x,y,w,h,f)=>{for(let i=Math.floor(x/C);i<=Math.floor((x+w)/C);i++)for(let j=Math.floor(y/C);j<=Math.floor((y+h)/C);j++)if(f(i+","+j))return true;return false};
  const add=(x,y,w,h)=>cells(x,y,w,h,k=>{(G.get(k)||G.set(k,[]).get(k)).push([x,y,w,h]);return false});
  const hit=(x,y,w,h)=>cells(x,y,w,h,k=>{const a=G.get(k);return a?a.some(o=>x<o[0]+o[2]&&x+w>o[0]&&y<o[1]+o[3]&&y+h>o[1]):false});
  const inV=(x,y,m=0)=>x>-m&&y>-m&&x<r.width+m&&y<r.height+m;
  const HALO="rgba(4,10,12,.96)";
  const txt=(t,x,y,font,fill,halo=4,al="center")=>{c.font=font;const w=c.measureText(t).width,h=parseFloat(font.match(/(\d+(\.\d+)?)px/)[1])+2,lx=al==="center"?x-w/2:x;
    if(!inV(lx,y,0)||lx+w>r.width||hit(lx-2,y-h/2-1,w+4,h+2))return false;add(lx-2,y-h/2-1,w+4,h+2);c.textAlign="left";c.lineJoin="round";c.lineWidth=halo;c.strokeStyle=HALO;c.strokeText(t,lx,y+h/2-3);c.fillStyle=fill;c.fillText(t,lx,y+h/2-3);return true};
  const F='"Helvetica Neue",Helvetica,Arial,sans-serif';
  CKY.islands.forEach(i=>txt(i.n,X(i.x),Y(i.y),`italic ${i.k?500:400} ${i.k?13:11}px ${F}`,"#e3f3fa",4));
  if(z<4.5)CP.forEach(q=>txt(q.n.toUpperCase().split("").join(" "),X(q.x),Y(q.y),`${q.k?700:600} ${q.k?(z<1.6?13:15):12}px ${F}`,q.k?"#f4d98f":"#e9d3a0",4.5));
  if(z>=.8)CKY.places.forEach(p=>{if(p.t==="islet"||(p.t!=="town"&&p.t!=="city"))return;txt(p.n,X(p.x),Y(p.y),`700 13px ${F}`,"#ffffff",4.5)});
  if(LY.poi){const lim=z<1.6?1:z<2.6?2:z<4?3:z<7?5:9;CKY.poi.forEach(p=>{const pr=PPRIO[p.t]??6;if(pr>lim+(z>=2?1:0))return;const x=X(p.x),y=Y(p.y);if(!inV(x,y,10))return;
    if(p.t==="junction"){c.beginPath();c.moveTo(x,y-4);c.lineTo(x+4,y);c.lineTo(x,y+4);c.lineTo(x-4,y);c.closePath();c.fillStyle="#f2ecdf";c.fill();c.lineWidth=1.5;c.strokeStyle="#0b161a";c.stroke();add(x-4,y-4,8,8);
      if(pr<=lim)txt(p.n,x+7,y,`italic 600 10.5px ${F}`,"#fff7e0",4,"left");return}
    const g=GLY[p.t],rad=g&&z>=2?7:pr<=2?4.8:3.8;c.beginPath();c.arc(x,y,rad,0,7);c.fillStyle=PCOL[p.t]||"#ccc";c.fill();c.lineWidth=1.6;c.strokeStyle="#0b161a";c.stroke();add(x-rad,y-rad,rad*2,rad*2);
    if(g&&z>=2){c.fillStyle="#0b161a";c.font=`700 ${g.length>1?7.5:9.5}px ${F}`;c.textAlign="center";c.fillText(g,x,y+3.3);c.textAlign="left"}
    if(pr<=lim)txt(p.n,x+rad+4,y,`600 ${pr<=2?11.5:10.5}px ${F}`,"#ffffff",4,"left")})}
  if(LY.quart&&z>=1.7)QP.forEach(q=>txt(q.n,X(q.x),Y(q.y),`600 ${z>=4?12:11}px ${F}`,"#f6dfa4",4));
  if(z>=1.4)CKY.places.forEach(p=>{if(p.t==="islet"||p.t==="town"||p.t==="city")return;txt(p.n,X(p.x),Y(p.y),`500 ${p.t==="village"?11:10.5}px ${F}`,"#f5efe2",4)});
  if(z>=3.2){c.textAlign="center";for(const l of LAB){if(l.c==="F"&&z<7)continue;if(("LV".includes(l.c)&&z<5.5))continue;if(l.c==="V"&&z<8)continue;
    const x=X(l.x),y=Y(l.y);if(!inV(x,y,-10))continue;const fs="TPS".includes(l.c)?11.5:10.5;c.font=`${"TPS".includes(l.c)?700:500} ${fs}px ${F}`;
    const w=c.measureText(l.n).width;if(w>l.seg*s*1.1)continue;const ca=Math.abs(Math.cos(l.a)),sa=Math.abs(Math.sin(l.a)),bw=w*ca+fs*sa,bh=w*sa+fs*ca;
    if(hit(x-bw/2,y-bh/2,bw,bh))continue;add(x-bw/2,y-bh/2,bw,bh);c.save();c.translate(x,y);c.rotate(l.a);c.lineWidth=4;c.strokeStyle=HALO;c.strokeText(l.n,0,3.5);c.fillStyle="#ffffff";c.fillText(l.n,0,3.5);c.restore()}}
  if(hl){const x=X(hl.x),y=Y(hl.y);c.beginPath();c.arc(x,y,13,0,7);c.strokeStyle="#ce1126";c.lineWidth=2.5;c.stroke()}
  if(ME){const x=X(ME.x),y=Y(ME.y),ra=Math.max(9,ME.r*s);c.beginPath();c.arc(x,y,ra,0,7);c.fillStyle="rgba(76,155,232,.16)";c.fill();c.strokeStyle="rgba(76,155,232,.6)";c.lineWidth=1;c.stroke();c.beginPath();c.arc(x,y,6.5,0,7);c.fillStyle="#4c9be8";c.fill();c.strokeStyle="#fff";c.lineWidth=2.5;c.stroke()}}
function scale(s){const sc=host.querySelector(".map-scale"),mpp=CKY.unit/s,steps=[20,50,100,200,250,500,1000,2000,5000],m=steps.find(q=>q/mpp>=60)||5000;
  sc.querySelector("i").style.width=(m/mpp).toFixed(1)+"px";sc.querySelector("span").textContent=m>=1000?m/1000+" km":m+" m"}
let hl=null,anim=null;
function setV(v){const maxW=V0[2]*1.8,minW=Math.min(V0[2]/60,250);let w=Math.min(maxW,Math.max(minW,v[2])),h=w*(V[3]/V[2]);let cx=v[0]+v[2]/2,cy=v[1]+v[3]/2;
  cx=Math.min(CKY.W,Math.max(0,cx));cy=Math.min(CKY.H,Math.max(0,cy));V=[cx-w/2,cy-h/2,w,h];host.style.touchAction=w<V0[2]*.98?"none":"pan-y";req()}
function goTo(t,dur=700){if(reduce){setV(t);return}const f=V.slice(),t0=performance.now();cancelAnimationFrame(anim);
  const st=n=>{const q=Math.min((n-t0)/dur,1),e=q<.5?4*q*q*q:1-Math.pow(-2*q+2,3)/2;setV(f.map((a,i)=>a+(t[i]-a)*e));if(q<1)anim=requestAnimationFrame(st)};anim=requestAnimationFrame(st)}
const toU=e=>{const r=host.getBoundingClientRect();return[V[0]+(e.clientX-r.left)/r.width*V[2],V[1]+(e.clientY-r.top)/r.height*V[3]]};
function zoomAt(f,pt,a){const [cx,cy]=pt||[V[0]+V[2]/2,V[1]+V[3]/2],w=V[2]/f,h=V[3]/f,t=[cx-(cx-V[0])/f,cy-(cy-V[1])/f,w,h];a?goTo(t,420):setV(t)}
const ptr=new Map();let st0=null,moved=false,pin=null;
host.addEventListener("pointerdown",e=>{if(!ready||e.target.closest("button,.map-zoom"))return;ptr.set(e.pointerId,[e.clientX,e.clientY]);moved=false;st0={x:e.clientX,y:e.clientY,v:V.slice()};
  if(ptr.size===2){const [a,b]=[...ptr.values()];pin={d:Math.hypot(a[0]-b[0],a[1]-b[1])||1,v:V.slice()}}});
host.addEventListener("pointermove",e=>{if(!ready)return;if(!ptr.has(e.pointerId)){hover(e);return}ptr.set(e.pointerId,[e.clientX,e.clientY]);const r=host.getBoundingClientRect();
  if(ptr.size===2&&pin){const [a,b]=[...ptr.values()],f=Math.hypot(a[0]-b[0],a[1]-b[1])/pin.d;moved=true;V=pin.v.slice();zoomAt(f,toU({clientX:(a[0]+b[0])/2,clientY:(a[1]+b[1])/2}));return}
  const dx=e.clientX-st0.x,dy=e.clientY-st0.y;if(!moved&&Math.hypot(dx,dy)<5)return;if(e.pointerType==="touch"&&V[2]>=V0[2]*.98)return;
  if(!moved){moved=true;try{host.setPointerCapture(e.pointerId)}catch(_){}}tip.classList.remove("on");
  const v=st0.v;setV([v[0]-dx/r.width*v[2],v[1]-dy/r.height*v[3],v[2],v[3]])});
const end=e=>{ptr.delete(e.pointerId);if(ptr.size<2)pin=null;if(ptr.size===1){const p=[...ptr.values()][0];st0={x:p[0],y:p[1],v:V.slice()}}};
host.addEventListener("pointerup",end);host.addEventListener("pointercancel",end);host.addEventListener("pointerleave",()=>tip.classList.remove("on"));
host.addEventListener("dblclick",e=>{if(!ready||e.target.closest("button"))return;e.preventDefault();zoomAt(2.2,toU(e),true)});
host.addEventListener("wheel",e=>{if(!ready)return;if(!(e.ctrlKey||e.metaKey)){const h=host.querySelector(".map-hint");h.classList.add("on");clearTimeout(h._t);h._t=setTimeout(()=>h.classList.remove("on"),1400);return}
  e.preventDefault();zoomAt(Math.exp(-e.deltaY*.0025),toU(e))},{passive:false});
host.querySelector(".map-zoom").addEventListener("click",e=>{const b=e.target.closest("button");if(!b||!ready)return;const a=b.dataset.z;if(a==="me"){locateMe();return}if(a==="in")zoomAt(2,null,true);else if(a==="out")zoomAt(.5,null,true);else{hl=null;goTo(fit(CKY.view,V[3]/V[2]))}});
const ctl=$("#cky-tools");ctl.innerHTML=window.GN?GN.toolsHtml(true):"";const cmsg=ctl.querySelector("small");
async function locateMe(){const g=PK.city[KEY].geo;if(!g||!window.GN){say2("La localisation n'est pas disponible ici.");return}say2("Recherche de votre position…");
  try{const c=await GN.locate(),x=(c.longitude-g[0])*g[2]*111320/g[3],y=(g[1]-c.latitude)*110574/g[3];
    if(x<0||y<0||x>CKY.W||y>CKY.H){ME=null;req();const d=Math.hypot(x-CKY.W/2,y-CKY.H/2)*g[3]/1000;say2(`Vous êtes en dehors de ce plan, à environ ${Math.round(d).toLocaleString("fr-FR")} km de ${PK.city[KEY].l}.`);return}
    ME={x,y,r:(c.accuracy||30)/g[3]};const w=REFW/8,h=w*V[3]/V[2];goTo([x-w/2,y-h/2,w,h],900);say2(`Vous êtes ici (précision ±${Math.round(c.accuracy)} m).`)}catch(e){say2(GN.geoErr(e))}}
const say2=t=>{if(cmsg)cmsg.textContent=t};
const cityCanvas=async()=>{XD=Math.min(3,3200/host.clientWidth);cv.width=0;draw();const c=document.createElement("canvas");c.width=cv.width;c.height=cv.height;c.getContext("2d").drawImage(cv,0,0);const pxPerKm=cv.width/V[2]*1000/CKY.unit;XD=0;cv.width=0;draw();return {canvas:c,pxPerKm,title:"Plan de "+PK.city[KEY].l,sub:PK.city[KEY].s}};
ctl.addEventListener("click",e=>{const b=e.target.closest("button");if(!b||!ready)return;if(b.dataset.x==="me")locateMe();else GN.exportMap(cityCanvas,b.dataset.x,cmsg)});
let hv=0;function hover(e){if(!ready||e.pointerType==="touch")return;cancelAnimationFrame(hv);hv=requestAnimationFrame(()=>{const r=host.getBoundingClientRect(),s=r.width/V[2],mx=e.clientX-r.left,my=e.clientY-r.top,[ux,uy]=toU(e);
  let best=null,bd=81;CKY.poi.forEach(p=>{const dx=(p.x-V[0])*s-mx,dy=(p.y-V[1])*s-my,d=dx*dx+dy*dy;if(d<bd){bd=d;best=p}});
  let html="";if(best)html=`<b>${esc(best.n)}</b><span>${PLAB[best.t]||""}</span>`;
  else{const c=cv.getContext("2d");c.setTransform(1,0,0,1,0,0);const q=QP.find(q=>c.isPointInPath(q.P,ux,uy,"evenodd"));const cm=CP.find(q=>c.isPointInPath(q.P,ux,uy,"evenodd"));
    if(q)html=`<b>${esc(q.n)}</b><span>Quartier${q.c?" · "+esc(q.c):""}</span>`;else if(cm)html=`<b>${esc(cm.n)}</b><span>${KEY==="conakry"&&cm.k?"Commune de Conakry":"Commune, sous-préfecture"}</span>`}
  if(!html){tip.classList.remove("on");return}tip.innerHTML=html;let x=mx+16,y=my+16;if(x>r.width-230)x-=250;tip.style.left=x+"px";tip.style.top=y+"px";tip.classList.add("on")})}
const svgL=(col,w,dash,cas)=>svgEl(30,18,(cas?`<path d="M2 9h26" stroke="#0b161a" stroke-width="${w+2}"/>`:"")+`<path d="M2 9h26" stroke="${col}" stroke-width="${w}" ${dash?`stroke-dasharray="${dash}"`:""}/>`);
const row=(sw,t)=>`<div class="lg-row">${sw}${t}</div>`;
const icon=k=>k==="junction"?svgEl(30,18,'<path d="M15 4l5 5-5 5-5-5z" fill="#f2ecdf" stroke="#0b161a" stroke-width="1.5"/>'):`<i class="lg-dot lg-ic" style="background:${PCOL[k]}">${GLY[k]||""}</i>`;
function legend(){const meta=PK.city[KEY],streets=new Set(LAB.map(l=>l.n)),nq=CKY.quartiers.length||CKY.places.filter(p=>p.t!=="islet").length,nc=CKY.communes.length;
  const cnt=CKY.poi.reduce((a,p)=>(a[p.t]=(a[p.t]||0)+1,a),{});
  leg.innerHTML=`<h4 class="lg-title">${esc(meta.l)}</h4><p class="small muted" style="margin:-4px 0 14px;line-height:1.6">${esc(meta.s)}</p>
  <div class="lg-count">${nc?`<span><b>${nc}</b>${KEY==="conakry"?"communes et sous-préf.":"communes"}</span>`:""}<span><b>${nq}</b>quartiers et localités</span><span><b>${Math.round(km).toLocaleString("fr-FR")}</b>km de voies</span><span><b>${streets.size.toLocaleString("fr-FR")}</b>voies nommées</span>${CKY.nbld?`<span><b>${CKY.nbld.toLocaleString("fr-FR")}</b>bâtiments</span>`:""}</div>
  <label class="lg-find"><span>Trouver un lieu</span><input type="search" list="cky-dl" placeholder="Quartier, rue, carrefour, pharmacie…" autocomplete="off"><small aria-live="polite"></small></label><datalist id="cky-dl"></datalist>
  <h5>Calques</h5><div class="map-ctl lg-layers">${[["major","Grands axes"],["minor","Rues"],["paths","Pistes et sentiers"],["bld","Bâtiments"],["quart","Quartiers"],["poi","Lieux et repères"],["nature","Occupation du sol"]].map(l=>`<button class="${LY[l[0]]?"on":""}" data-l="${l[0]}" aria-pressed="${LY[l[0]]}">${l[1]}</button>`).join("")}</div>
  <h5>Voies</h5>${row(svgL("#ead39a",3,"",1),"Route nationale, voie express (bitumée)")}${row(svgL("#e8dcbc",2.6,"",1),"Route principale")}${row(svgL("#dcd2bb",2.1,"",1),"Route secondaire")}${row(svgL("#cfc6b2",1.6,"",1),"Route tertiaire")}
  ${row(svgL("rgba(242,236,223,.7)",1.1),"Rue de quartier")}${row(svgL(LAT,1.3),"Voie non bitumée (latérite)")}${row(svgL("rgba(242,236,223,.4)",.7),"Voie de desserte (zoom ×2)")}${row(svgL("#b9925a",.9,"3 2.5"),"Piste villageoise")}${row(svgL("rgba(242,236,223,.55)",.7,"1 2.5"),"Sentier, escalier, voie piétonne (zoom ×3)")}
  ${row(svgEl(30,18,'<path d="M2 9h26" stroke="#0b161a" stroke-width="4.4"/><path d="M2 9h26" stroke="#f2ecdf" stroke-width="2" stroke-dasharray="5 4"/>'),"Voie ferrée")}${CKY.ferry.length?row(svgL("#8cc3dc",1.4,"2 4"),"Liaison maritime vers les îles"):""}
  ${CKY.nbld?`<h5>Bâti</h5>${row(`<i class="lg-sw" style="background:#3a433b;border-color:rgba(234,211,154,.3)"></i>`,"Bâtiment, maison (visible à partir du zoom ×2)")}`:""}
  <h5>Limites</h5>${nc?row(svgL("rgba(234,211,154,.8)",1.6,"6 4"),"Limite de commune ou sous-préfecture"):""}${row(svgL("rgba(234,211,154,.45)",.9,"2 3"),"Limite de quartier (noms à partir du zoom ×1,7)")}
  <h5>Occupation du sol</h5>${Object.keys(ALAB).filter(k=>AR[k]).map(k=>`<div class="lg-row"><i class="lg-sw" style="background:${ACOL[k]}"></i>${ALAB[k]}</div>`).join("")}
  <h5>Lieux et repères</h5>${Object.keys(PLAB).filter(k=>cnt[k]).map(k=>`<div class="lg-row">${icon(k)}${PLAB[k]} <small class="muted" style="margin-left:auto">${cnt[k]}</small></div>`).join("")}
  ${CKY.islands.some(i=>i.l)?`<h5>Îles de Loos</h5><p class="small muted" style="line-height:1.7">${CKY.islands.filter(i=>i.l).sort((a,b)=>b.a-a.a).map(i=>`${esc(i.n)}${i.a>=.05?` (${i.a.toLocaleString("fr-FR")} km²)`:""}`).join(" · ")}</p>`:""}
  ${CKY.islands.some(i=>!i.l)?`<h5>Autres îles du plan</h5><p class="small muted" style="line-height:1.7">${CKY.islands.filter(i=>!i.l).map(i=>`${esc(i.n)} (${Math.max(1,Math.round(i.a)).toLocaleString("fr-FR")} km²)`).join(" · ")}</p>`:""}
  <p class="lg-note">Données © contributeurs OpenStreetMap (ODbL), extraites en décembre 2026 : voies et revêtements, bâtiments, limites, quartiers, lieux publics et repères. Pharmacies et hôtels sont nommés à titre d'annuaire neutre ; les stations-service figurent sans leur marque ; banques, commerces et entreprises ne sont pas représentés. La couverture varie selon les quartiers et les noms suivent l'usage d'OpenStreetMap.</p>`;
  const inp=leg.querySelector("input"),msg=leg.querySelector("small"),dl=leg.querySelector("datalist");
  const IDX=[...CKY.quartiers.map(q=>({n:q.n,x:q.x,y:q.y,z:9})),...CKY.communes.map(q=>({n:q.n,x:q.x,y:q.y,z:3})),...CKY.places.map(q=>({n:q.n,x:q.x,y:q.y,z:9})),...CKY.islands.map(i=>({n:i.n,x:i.x,y:i.y,z:i.k?4:12})),...CKY.poi.map(p=>({n:p.n,x:p.x,y:p.y,z:14})),...LAB.map(l=>({n:l.n,x:l.x,y:l.y,z:12}))];
  inp.addEventListener("focus",()=>{if(!dl.children.length)dl.innerHTML=[...new Set(IDX.map(i=>i.n))].sort((a,b)=>a.localeCompare(b,"fr")).map(n=>`<option value="${esc(n)}">`).join("")},{once:true});
  const find=()=>{const q=norm(inp.value.trim());if(q.length<2){msg.textContent="";return}const it=IDX.find(i=>norm(i.n)===q)||IDX.find(i=>norm(i.n).startsWith(q))||IDX.find(i=>norm(i.n).includes(q));
    if(!it){msg.textContent="Aucun lieu de ce nom sur ce plan.";return}msg.textContent="";const w=REFW/it.z,h=w*V[3]/V[2];hl={x:it.x,y:it.y};goTo([it.x-w/2,it.y-h/2,w,h],900);clearTimeout(find._t);find._t=setTimeout(()=>{hl=null;req()},6000)};
  leg._find=v=>{inp.value=v;find()};
  inp.addEventListener("change",find);inp.addEventListener("keydown",e=>{if(e.key==="Enter"){e.preventDefault();find()}});
  leg.querySelector(".lg-layers").addEventListener("click",e=>{const b=e.target.closest("button");if(!b)return;const on=!b.classList.contains("on");b.classList.toggle("on",on);b.setAttribute("aria-pressed",on);LY[b.dataset.l]=on;req()})}
async function show(key){if(key===KEY&&ready)return;KEY=key;ready=false;ME=null;ld.style.display="";tip.classList.remove("on");hl=null;
  tabs.querySelectorAll("button").forEach(b=>{const on=b.dataset.city===key;b.classList.toggle("on",on);b.setAttribute("aria-selected",on)});
  try{CKY=CACHE[key]||(CACHE[key]=JSON.parse(new TextDecoder().decode(await unz(PK.city[key].d))))}catch(err){ld.textContent="Plan indisponible dans ce navigateur.";return}
  if(KEY!==key)return;build()}
const grp=g=>Object.entries(PK.city).filter(([k,v])=>(v.g||"cap")===g).map(([k,v])=>`<button role="tab" data-city="${k}" aria-selected="false">${esc(v.t)}</button>`).join("");
tabs.innerHTML=`<span class="cky-grp">Capitale et chefs-lieux de région</span>${grp("cap")}<span class="cky-grp">Autres villes</span>${grp("town")}`;
tabs.addEventListener("click",e=>{const b=e.target.closest("button");if(b)show(b.dataset.city)});
document.addEventListener("click",e=>{const a=e.target.closest("a[data-city]");if(!a)return;e.preventDefault();host.scrollIntoView({behavior:reduce?"auto":"smooth",block:"center"});show(a.dataset.city)});
window.cityFind=async(key,name)=>{await show(key);let n=0;const go=()=>{if(ready&&leg._find)leg._find(name);else if(n++<40)setTimeout(go,150)};go()};
new IntersectionObserver((es,o)=>{if(es.some(e=>e.isIntersecting)){o.disconnect();if(!KEY)setTimeout(()=>show("conakry"),30)}},{rootMargin:"600px"}).observe(host);
let rt;addEventListener("resize",()=>{clearTimeout(rt);rt=setTimeout(()=>{if(ready){cv.width=0;draw()}},150)});
})();

