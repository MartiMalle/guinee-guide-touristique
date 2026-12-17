import json,re,urllib.request,urllib.parse,concurrent.futures as cf
UA={"User-Agent":"guide-builder/1.0 (static site)"}
FREE=("CC BY","CC-BY","CC0","Public domain","PD","CC BY-SA","Attribution")
STOP=set("Chute Chutes Cascades Cascade Plage Plages Grotte Grottes Mont Montagne Source Sources Mare Forêt Village Villages Site Sites Pont Lac Étang Tombe Tombes Case Résidence Villa Jardin Stèle Musée Centre Centres Parc Réserve Fort Fortin Vestiges Restes Église Mosquée Grande Immense Sculptures Dalles Pierre Rangée Eaux Le La Les L Ancien Port Zone Col Falaise Falaises Échelles Polissoir Haut Baie Sentier Périmètre Arbre Poissons Aquarium Plantation Jardin Vestibule Cimetière Célèbre Mines Statuettes Wharf Abeilles Île Tunnel Dame".split())
def q(sr):
    p=urllib.parse.urlencode({"action":"query","generator":"search","gsrsearch":sr,"gsrnamespace":"6","gsrlimit":"10","prop":"imageinfo","iiprop":"url|size|mime|extmetadata","iiurlwidth":"1200","format":"json"})
    try: d=json.load(urllib.request.urlopen(urllib.request.Request("https://commons.wikimedia.org/w/api.php?"+p,headers=UA),timeout=30))
    except Exception as e: return []
    out=[]
    for pg in (d.get("query",{}).get("pages",{}) or {}).values():
        ii=pg["imageinfo"][0];m=ii.get("extmetadata",{})
        lic=(m.get("LicenseShortName",{}) or {}).get("value","")
        if ii.get("mime")!="image/jpeg" or ii["width"]<700 or not any(lic.startswith(f) for f in FREE): continue
        out.append({"title":pg["title"][5:],"w":ii["width"],"h":ii["height"],"lic":lic,"url":ii.get("thumburl"),"page":ii.get("descriptionurl"),"artist":re.sub("<[^>]+>","",(m.get("Artist",{}) or {}).get("value",""))[:80],"desc":re.sub("<[^>]+>","",(m.get("ImageDescription",{}) or {}).get("value",""))[:140]})
    return out
sites=json.load(open("sites.json"))
def work(i):
    s=sites[i];words=[w for w in re.findall(r"[A-ZÀ-Ý][\w'’-]+",s["site"]) if w not in STOP and len(w)>2]
    qs=[]
    if words: qs.append(" ".join(words)+" Guinée"); qs.append(" ".join(words)+" Guinea")
    res=[];seen=set()
    for x in qs:
        for r in q(x):
            if r["title"] not in seen: seen.add(r["title"]);res.append(r)
    return i,words,res
with cf.ThreadPoolExecutor(6) as ex: R=list(ex.map(work,range(len(sites))))
json.dump([{"i":i,"site":sites[i]["site"],"pref":sites[i]["pref"],"words":w,"cands":c} for i,w,c in R],open("cm_cands.json","w"),ensure_ascii=False,indent=0)
for i,w,c in R:
    print(f"[{i}] {sites[i]['pref']} · {sites[i]['site']}  {w}")
    for r in c[:6]: print("     -",r["title"][:70],"|",r["desc"][:60])
