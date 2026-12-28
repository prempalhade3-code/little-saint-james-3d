import json,urllib.request,urllib.parse,time,sys
API="https://commons.wikimedia.org/w/api.php"
def get(p):
    p.update(format="json",formatversion="2")
    r=urllib.request.Request(API+"?"+urllib.parse.urlencode(p),headers={"User-Agent":"reference-research-script/1.0"})
    for i in range(6):
        try: return json.load(urllib.request.urlopen(r,timeout=60))
        except Exception as e: print(e,file=sys.stderr); time.sleep(5*(i+1))
    raise SystemExit("failed")
def cat(t,depth=0,seen=set()):
    if t in seen or depth>3: return
    seen.add(t); c={}
    while 1:
        d=get(dict(action="query",generator="categorymembers",gcmtitle=t,gcmlimit=50,gcmtype="file|subcat",prop="imageinfo",iiprop="url|size|mime|extmetadata",iiurlwidth=960,**c))
        for p in d.get("query",{}).get("pages",[]):
            if p["title"].startswith("Category:"): subs.append((p["title"],t)); cat(p["title"],depth+1)
            else:
                ii=p.get("imageinfo",[{}])[0]; m=ii.get("extmetadata",{})
                o=files.setdefault(p["title"],dict(title=p["title"],cats=[],w=ii.get("width"),h=ii.get("height"),mime=ii.get("mime"),url=ii.get("url"),thumb=ii.get("thumburl"),desc=m.get("ImageDescription",{}).get("value"),date=m.get("DateTimeOriginal",{}).get("value"),lic=m.get("LicenseShortName",{}).get("value"),allcats=m.get("Categories",{}).get("value"),gps=[m.get("GPSLatitude",{}).get("value"),m.get("GPSLongitude",{}).get("value")]))
                o["cats"].append(t)
        if "continue" not in d: break
        c=d["continue"]
files={};subs=[]
cat("Category:2019 FBI raid on Epstein's private island")
json.dump(dict(files=list(files.values()),subs=subs),open("research/index.json","w"),indent=1)
print(len(files),subs)
