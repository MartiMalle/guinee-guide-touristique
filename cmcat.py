import json,urllib.request,urllib.parse,sys
UA={"User-Agent":"guide-builder/1.0 (static site; educational)"}
FREE=("CC BY","CC0","Public domain","PD","CC-BY")
def cat(c):
    p=urllib.parse.urlencode({"action":"query","generator":"categorymembers","gcmtitle":"Category:"+c,"gcmtype":"file","gcmlimit":"60","prop":"imageinfo","iiprop":"url|size|mime|extmetadata","iiurlwidth":"400","format":"json"})
    try: d=json.load(urllib.request.urlopen(urllib.request.Request("https://commons.wikimedia.org/w/api.php?"+p,headers=UA),timeout=40))
    except Exception as e: print("ERR",c,e,file=sys.stderr); return []
    out=[]
    for pg in (d.get("query",{}).get("pages",{}) or {}).values():
        if "imageinfo" not in pg: continue
        ii=pg["imageinfo"][0];m=ii.get("extmetadata",{});lic=(m.get("LicenseShortName",{}) or {}).get("value","")
        if ii.get("mime")!="image/jpeg" or ii["width"]<900 or not lic.startswith(FREE): continue
        out.append({"cat":c,"title":pg["title"][5:],"lic":lic,"thumb":ii["thumburl"],"url":ii["url"],"page":ii["descriptionurl"],"w":ii["width"]})
    return out
CATS=sys.argv[1:]
import time
R=[]
for c in CATS:
    R+=cat(c); time.sleep(4)
json.dump(R,open("cmcat/cands.json","w"),ensure_ascii=False,indent=0)
for i,x in enumerate(R): print(i,x["cat"],"|",x["title"],"|",x["lic"])
