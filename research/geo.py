import urllib.request,urllib.parse,json,math
H={"User-Agent":"reference-research-script/1.0"}
q='[out:json][timeout:60];(way(18.2965,-64.8315,18.3045,-64.8205);node(18.2965,-64.8315,18.3045,-64.8205)[~"."~"."];relation(18.2965,-64.8315,18.3045,-64.8205););out geom;'
for ep in("https://overpass-api.de/api/interpreter","https://overpass.kumi.systems/api/interpreter"):
    try:
        b=urllib.request.urlopen(urllib.request.Request(ep,data=urllib.parse.urlencode({"data":q}).encode(),headers=H),timeout=90).read();open("research/osm.json","wb").write(b);break
    except Exception as e: print(ep,e)
d=json.load(open("research/osm.json"))
for e in d["elements"]:
    g=e.get("geometry") or []
    b=e.get("bounds",{})
    print(e["type"],e["id"],e.get("tags"),len(g),b and [b["minlat"],b["minlon"],b["maxlat"],b["maxlon"]] or (e.get("lat"),e.get("lon")))
z=15;n=2**z
def t(la,lo): return (lo+180)/360*n,(1-math.asinh(math.tan(math.radians(la)))/math.pi)/2*n
a=t(18.3045,-64.8315);c=t(18.2965,-64.8205);print(a,c)
for x in range(int(a[0]),int(c[0])+1):
    for y in range(int(a[1]),int(c[1])+1):
        open(f"research/dem_{z}_{x}_{y}.png","wb").write(urllib.request.urlopen(urllib.request.Request(f"https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png",headers=H)).read())
