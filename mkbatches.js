const s=require("./sites.json");
const groups=[["Dubréka","Forécariah"],["Kindia:0-11"],["Kindia:11-21"],["Fria","Boffa"],["Boké"],["Mamou","Télimélé"],["Dalaba"],["Pita","Labé","Lélouma"],["Gaoual","Koundara"],["Mali"],["Dabola","Faranah"],["Dinguiraye","Kouroussa","Kankan"],["Siguiri","Mandiana","Kérouané"],["Kissidougou","Guéckédou"],["Macenta","N'Zérékoré"],["Beyla","Lola"],["Bossou","Yomou"]];
const out=groups.map(g=>{let parts=[],reg;g.forEach(x=>{let [p,r]=x.split(":");let l=s.filter(e=>e.pref===p);if(r){const[a,b]=r.split("-").map(Number);l=l.slice(a,b)}reg=l[0].region;parts.push(`Préfecture de ${p} (à ${l[0].km} km de Conakry) :\n`+l.map(e=>"- "+e.site).join("\n"))});return `Région naturelle : ${reg} (Guinée).\n`+parts.join("\n")});
require("fs").writeFileSync("batches.json",JSON.stringify(out,null,1));
console.log(out.length, out.map(o=>o.split("\n- ").length-1).join(","), out.reduce((a,o)=>a+o.split("\n- ").length-1,0));
