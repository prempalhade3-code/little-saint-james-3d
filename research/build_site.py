# Local metres: x east, z south, origin 18.3003,-64.8255. Coastline/footprints (c) OpenStreetMap contributors (ODbL).
import json,math,glob,re
import numpy as np
from PIL import Image
P={}
for p in glob.glob("research/dem_*.png"):
    z,x,y=map(int,re.findall(r"dem_(\d+)_(\d+)_(\d+)",p)[0]); P[x,y]=np.asarray(Image.open(p).convert("RGB")).astype(float)
n=2**15;la0,lo0=18.3003,-64.8255;K=111320;C=K*math.cos(math.radians(la0))
def px(X,Y):
    a=P.get((X//256,Y//256))
    if a is None: return 0
    r,g,b=a[Y%256,X%256]; return r*256+g+b/256-32768
def dem(x,z):
    la=la0-z/K;lo=lo0+x/C
    X=(lo+180)/360*n*256-.5;Y=(1-math.asinh(math.tan(math.radians(la)))/math.pi)/2*n*256-.5
    i,j=int(X),int(Y);u,v=X-i,Y-j
    return (px(i,j)*(1-u)+px(i+1,j)*u)*(1-v)+(px(i,j+1)*(1-u)+px(i+1,j+1)*u)*v
site=json.load(open("research/site.json"))
coast=[o for o in site if o["tags"].get("natural")=="coastline"]
for o in coast: print("coast",o["id"],len(o["pts"]),"closed",o["pts"][0]==o["pts"][-1])
N=241;S=480;st=2*S/(N-1)
H=[[round(dem(-S+i*st,-S+j*st),2) for i in range(N)] for j in range(N)]
keep=lambda t:any(k in t for k in("building","highway","leisure","barrier","tourism","amenity","man_made","aeroway","landuse","area:highway")) or t.get("natural") in("beach","scrub","tree","water","bare_rock","cliff","coastline","shrub","stone")
F=[o for o in site if o["tags"] and keep(o["tags"])]
json.dump(dict(half=S,n=N,step=st,height=H,features=F),open("app/data/site.json","w"),separators=(",",":"))
import os;print(len(F),"features",os.path.getsize("app/data/site.json")//1024,"KB","max",max(map(max,H)))
b=[o for o in F if "building" in o["tags"]]
for o in b:
    xs=[p[0] for p in o["pts"]];zs=[p[1] for p in o["pts"]];cx,cz=sum(xs)/len(xs),sum(zs)/len(zs)
    print(o["id"],o["tags"].get("building"),"c(%.0f,%.0f) size %.0fx%.0f h%.0f"%(cx,cz,max(xs)-min(xs),max(zs)-min(zs),dem(cx,cz)))
