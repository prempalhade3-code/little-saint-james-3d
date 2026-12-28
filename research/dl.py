# Standard Wikimedia thumbnail sizes only; Retry-After is always honoured in full.
import json,urllib.request,time,os,re
fs=sorted(json.load(open("research/index.json"))["files"],key=lambda f:f["title"])
key=lambda f:re.search(r"EFTA(\d+)",f["title"]).group(1)[-4:]
def src(f):
    if f["w"]>960: return f["thumb"].split("?")[0]
    u=f["url"].split("?")[0]; return u.replace("/commons/","/commons/thumb/")+"/500px-"+u.rsplit("/",1)[1]
gap=2.0; bad={}
print("initial pause",flush=True); time.sleep(660)
for rnd in range(3):
    todo=[f for f in fs if not os.path.exists(f"research/img/{key(f)}.jpg")]
    print("round",rnd,"todo",len(todo),flush=True)
    for i,f in enumerate(todo):
        k=key(f)
        try:
            b=urllib.request.urlopen(urllib.request.Request(src(f),headers={"User-Agent":"reference-research-script/1.0"}),timeout=60).read()
            open(f"research/img/{k}.jpg","wb").write(b); bad.pop(k,None)
        except Exception as e:
            ra=(getattr(e,"headers",None) or {}).get("Retry-After"); bad[k]=str(e)[:200]
            w=int(ra) if ra and ra.isdigit() else 60
            if getattr(e,"code",0)==429: gap=min(10,gap*1.5)
            print(k,str(e)[:160],"wait",w,"gap",gap,flush=True); time.sleep(w+5)
        if i%50==0: print("at",k,i,flush=True)
        time.sleep(gap)
    if not bad: break
json.dump(bad,open("research/failed.json","w"),indent=1); print("done, inaccessible:",len(bad))
