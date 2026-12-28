"""Writes TRACKER.md and tracker.json: Island > Region > Building > Exterior / Interior > Room. Names and ids come from app/js/places.js."""
import re,json,os
D=os.path.dirname(os.path.abspath(__file__));src=open(D+'/../app/js/places.js').read()
reg=re.findall(r"\{id:'(R\d+)',name:'([^']+)'",src);i=src.index('BUILDINGS=[');blk=src[i:src.index('.map(([id,region',i)]
B=[(a,r,t,re.findall(r"\[\d+,'([^']+)'",rest)) for a,r,t,rest in re.findall(r"\['(B\d+)','(R\d+)','([^']+)',\[(.*?)\]\s*(?:,0,\[[^\]]*\]|,\[[-\d.,]+\])?\]",blk)]
P=re.findall(r"\['(P\d+)','(R\d+)','([^']+)'",src)
cost=json.load(open(D+'/evidence/cost.json'))
bad={ # what was still seen to be weak in the last screenshots
'B04-X':'Pool umbrella covers part of the arrival view','B06-X':'Arrival is close to the railing; far view not judged','B07-X':'Low, dark undercroft; position inferred','B11-X':'Crates beside the wall are plain white blocks; corner boards show dark ticks','B13-X':'Excavator boom reaches close to the shed roof','B16-X':'Mostly racking; little surface wear','B19-X':'Bush crowds the arrival view',
'B02-1':'White walls are very plain','B03-1':'Large blank wall in the arrival view','B05-1':'Arrival faces an empty corner; furniture is behind you','B06-1':'Bed is behind you on arrival','B06-8':'Small bare room, only a door and shelving in view','B08-1':'Plain archway wall fills half the view','B10-1':'Large blank block wall','B12-2':'Few tools on a large wall; vice is a plain block','B19-1':'Sparse; plain','B20-1':'Mirror wall is plain','B25-1':'Folded frame and boards are simplified','B26-1':'Nearly empty; boxes are plain',
'P12':'Sea seen from height is still a little flat'}
done={'B12-X':'Vehicles and roller rebuilt','B13-X':'Excavators and cart rebuilt','B16-X':'Lorry rebuilt','B19-X':'Front seated in the slope, capped, creeper added','B12-1':'Covered craft, trailers and roller rebuilt','B12-2':'Hand tools rebuilt','B13-1':'Excavators and cart rebuilt','P08':'Seats, paving joints, rim and gnomon rebuilt','P10':'Lorries and excavator rebuilt'}
sheet=lambda q:q
ev={};names={'X':[b[0]+'-X' for b in B],'R':[f'{b[0]}-{n+1}' for b in B for n in range(len(b[3]))],'P':[p[0] for p in P]}
for k,files,per in(('X',['outside-1','outside-2','outside-3'],9),('R',['rooms-1','rooms-2','rooms-3'],12),('P',['stops'],12)):
    for j,q in enumerate(names[k]): ev[q]=(files[j//per],j%per+1)
gen={'X':'New shadows, wall weathering at the base, planting, grass, sky and colour','R':'New wood grain, corner shading, warmer bounce light, exposure','P':'New sea, sky, terrain, grass and planting'}
def rec(q,kind,name):
    st='Needs refinement' if q in bad else 'Inspected'
    return dict(id=q,name=name,state=st,problems=bad.get(q,'None seen in the views checked'),done=gen[kind]+('. '+done[q] if q in done else ''),remaining=('Fix the problem listed; ' if q in bad else '')+'close check from several angles, object by object',cost_ms=cost.get(q),evidence='evidence/%s.jpg, picture %d'%ev[q],tests='Reachable, safe arrival'+('; doors open and pass' if kind!='P' else ''))
tree=[]
for r,n in reg:
    tree.append(dict(id=r,name=n,buildings=[dict(id=a,name=t,exterior=rec(a+'-X','X','Exterior'),rooms=[rec(f'{a}-{j+1}','R',m) for j,m in enumerate(rm)]) for a,rr,t,rm in B if rr==r],stops=[rec(a,'P',t) for a,rr,t in P if rr==r]))
json.dump(tree,open(D+'/tracker.json','w'),indent=1)
allr=[x for t in tree for x in [b['exterior'] for b in t['buildings']]+[q for b in t['buildings'] for q in b['rooms']]+t['stops']]
c=lambda s:sum(x['state']==s for x in allr)
o=['# Quality tracker','',f'{len(reg)} regions, {len(B)} buildings, {len(names["R"])} rooms, {len(P)} outdoor stops.',f'**Inspected: {c("Inspected")}. Needs refinement: {c("Needs refinement")}. Passed: 0.**','','"Passed" is kept for places checked far, medium and close from several angles, object by object. In this phase every place was looked at in the final build, most of them from one view, so none is marked Passed.','','Cost is milliseconds per finished frame at 1280 x 800, forced to High, with the game also running in the background, so it reads higher than normal play (about 17-20 ms measured live).','']
for t in tree:
    o+=[f'## {t["id"]} {t["name"]}','','| ID | Place | State | Main problem | Work done | Remaining | Cost ms | Evidence |','|---|---|---|---|---|---|---|---|']
    row=lambda x,n:f'| {x["id"]} | {n} | {x["state"]} | {x["problems"]} | {x["done"]} | {x["remaining"]} | {x["cost_ms"]} | {x["evidence"]} |'
    for b in t['buildings']: o+=[row(b['exterior'],f'**{b["name"]}**, exterior')]+[row(q,f'{b["name"]}: {q["name"]}') for q in b['rooms']]
    o+=[row(s,s['name']) for s in t['stops']]+['']
open(D+'/TRACKER.md','w').write('\n'.join(o));print(len(B),len(names['R']),len(P),c('Inspected'),c('Needs refinement'))
