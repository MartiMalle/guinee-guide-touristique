import json,sys,urllib.request,urllib.parse
UA={"User-Agent":"guide-builder/1.0 (static site)"}
for cat in sys.argv[1:]:
    q=urllib.parse.urlencode({"action":"query","generator":"categorymembers","gcmtitle":"Category:"+cat,"gcmtype":"file","gcmlimit":"40","prop":"imageinfo","iiprop":"url|size|extmetadata","iiurlwidth":"1600","format":"json"})
    try:
        d=json.load(urllib.request.urlopen(urllib.request.Request("https://commons.wikimedia.org/w/api.php?"+q,headers=UA),timeout=30))
    except Exception as e: print(cat,"ERR",e); continue
    print("##",cat)
    for p in (d.get("query",{}).get("pages",{}) or {}).values():
        ii=p["imageinfo"][0]; m=ii.get("extmetadata",{})
        if ii["width"]<1400 or ii["width"]<ii["height"]*1.1: continue
        lic=m.get("LicenseShortName",{}).get("value")
        print(" ",p["title"][5:][:60],"|",ii["width"],"x",ii["height"],"|",lic,"|",ii.get("thumburl","").split("?")[0])
