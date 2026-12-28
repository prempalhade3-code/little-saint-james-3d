"""Cross-gallery place matching. Gallery order is never used as evidence.
1 SIFT per image; 2 candidate pairs from a VLAD appearance descriptor over the WHOLE set; 3 geometric check (ratio test + RANSAC
fundamental matrix); 4 independent clues: GPS distance, filename area tag, shared caption features. Output is a proposal only:
status stays 'proposed' until viewed. Movable objects can match across rooms, so geometry alone never confirms a link."""
import cv2,json,os,re,math,sys
import numpy as np
cv2.setRNGSeed(1); meta={}
for f in json.load(open("research/index.json"))["files"]:
    m=re.match(r"File:EFTA0000(\d{4})(?:-([^ ]+))? - (.*)\.jpg",f["title"]); g=f["gps"]
    meta[m[1]]=dict(tag=m[2],cap=set(re.findall(r"[a-z]{4,}",m[3].lower())),gps=(float(g[0]),float(g[1])) if g[0] else None)
ids=sorted(k for k in meta if os.path.exists(f"research/img/{k}.jpg")); S=cv2.SIFT_create(900,contrastThreshold=.02); D={}
for k in ids:
    im=cv2.imread(f"research/img/{k}.jpg",0); s=800/max(im.shape); im=cv2.resize(im,None,fx=s,fy=s)
    kp,d=S.detectAndCompute(im,None)
    if d is not None and len(kp)>40: d=np.sqrt(d/(d.sum(1,keepdims=True)+1e-7)).astype(np.float32); D[k]=(np.float32([p.pt for p in kp]),d)
ids=[k for k in ids if k in D]; r=np.random.default_rng(1); smp=np.vstack([D[k][1][r.permutation(len(D[k][1]))[:150]] for k in ids])
K=64; _,_,C=cv2.kmeans(smp,K,None,(3,25,.001),2,cv2.KMEANS_PP_CENTERS)
def vlad(d):
    a=((d[:,None]-C[None])**2).sum(2).argmin(1); v=np.zeros_like(C)
    for i in range(K):
        if (a==i).any(): v[i]=(d[a==i]-C[i]).sum(0); v[i]/=np.linalg.norm(v[i])+1e-7
    v=v.ravel(); return v/np.linalg.norm(v)
X=np.stack([vlad(D[k][1]) for k in ids]); sim=X@X.T; np.fill_diagonal(sim,-1); top=min(60,len(ids)-1)
pairs={tuple(sorted((i,int(j)))) for i in range(len(ids)) for j in np.argsort(-sim[i])[:top]}; bf=cv2.BFMatcher(); L=[]
for i,j in sorted(pairs):
    a,b=ids[i],ids[j]; pa,da=D[a]; pb,db=D[b]; m=[x for x,y in bf.knnMatch(da,db,k=2) if x.distance<.76*y.distance]
    if len(m)<14: continue
    F,mask=cv2.findFundamentalMat(pa[[x.queryIdx for x in m]],pb[[x.trainIdx for x in m]],cv2.FM_RANSAC,2.5,.995); n=int(mask.sum()) if mask is not None else 0
    if n<14: continue
    A,B=meta[a],meta[b]; gd=None
    if A["gps"] and B["gps"]: gd=round(math.hypot((A["gps"][0]-B["gps"][0])*111320,(A["gps"][1]-B["gps"][1])*105690),1)
    against=[]
    if A["tag"] and B["tag"] and A["tag"]!=B["tag"]: against.append("different area tags")
    if gd is not None and gd>60: against.append(f"GPS {gd} m apart")
    L.append(dict(a=a,b=b,inliers=n,ratio=round(n/len(m),2),sim=round(float(sim[i,j]),3),gps_m=gd,tag=A["tag"] if A["tag"]==B["tag"] else None,caption=sorted(A["cap"]&B["cap"])[:8],against=against,status="proposed"))
L.sort(key=lambda x:-x["inliers"]); old={}
if os.path.exists("research/links.json"): old={(x["a"],x["b"]):x for x in json.load(open("research/links.json")) if x["status"]!="proposed"}
L=[old.pop((x["a"],x["b"]),x) for x in L]+list(old.values()); json.dump(L,open("research/links.json","w"),indent=0)
print(len(ids),"images;",len(pairs),"pairs checked;",len(L),"geometric proposals;",sum(bool(x["against"]) for x in L),"contradicted")
for x in L[:25]: print(x["a"],x["b"],x["inliers"],x["ratio"],"gps",x["gps_m"],x["against"])
