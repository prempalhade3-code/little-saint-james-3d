"""Catalogue of all 1,551 entries from saved online metadata. No image requests.
Confidence: confirmed = filename area tag or GPS within 25 m of a mapped building (building level), or room checked by eye (viewed.json);
probable = 2+ independent distinctive caption features; uncertain = one feature or shoot context only; unplaced = no usable clue.
Gallery order is recorded as 'segment' (between the photographers' own placards) but never raises confidence by itself."""
import json,re,math,os,html,collections,urllib.parse
fs=sorted(json.load(open("research/index.json"))["files"],key=lambda f:f["title"])
SEEN=set(json.load(open('research/seen.json')));viewed=json.load(open("research/viewed.json")) if os.path.exists("research/viewed.json") else {}
TAG={"Pool-House":"pool_house","Gazebo":"gazebo","Temple":"temple","Construction-Yard":"construction_yard","Gym":"gym_building","Beach-House":"beach_house","Utility-Bunker":"utility_bunker","Grotto":"grotto","Sundial":"sundial","Maintenance-Area-Office":"maintenance_office"}
SITE={"main_compound":[(118,-262),(107,-280),(126,-297),(101,-311),(136,-256),(150,-268),(124,-310)],"north_house":[(86,-356)],"second_residence":[(79,-254)],"garage_gym_block":[(110,-113),(128,-130)],"green_sheds":[(34,-163),(93,-144),(104,-167),(115,-158)],"beach_deck":[(-34,-118)],"stone_cottage":[(127,-73)],"pool_house":[(-319,-108)],"gazebo":[(-329,-22)],"temple":[(-285,227)],"gym_building":[(-16,-27)],"beach_house":[(194,26)],"utility_bunker":[(321,256)],"grotto":[(-9,150)],"sundial":[(-11,49)],"maintenance_office":[(73,-167)],"construction_yard":[(-120,70)]}
# room: (building hypothesis, kind, required pattern, distinctive features)
R=[("library","main_compound","room",r"library|(study|office|room).*(painted|sky).*ceiling|netted|mesh-covered",[r"painted|sky|celestial|mural",r"ornate|carv",r"book",r"column|marble table|armchair"]),
("dental_room","main_compound","room",r"dental|dentist",[r"yellow|orange",r"mask",r"wood",r"cabinet"]),
("treatment_room","main_compound","room",r"medical (treatment|equip|office)|massage table|treatment table|oxygen",[r"oxygen",r"blue",r"louver|table"]),
("blue_vault_bedroom","main_compound","room",r"(bed|desk|room|wardrobe).*blue (vaulted )?(ceiling|walls)|blue ceiling beams|blue vaulted",[r"vault|beam",r"bed",r"desk",r"white wall|light wood"]),
("blue_vault_bathroom","main_compound","room",r"(bath|shower|tub|vanity|spa|sauna).*(blue ceiling|woven|sculptural)|blue ceiling.*(shower|tub|bath)",[r"woven|sculptur",r"glass",r"wooden (vanity|cabinet)",r"tub|sauna"]),
("wardrobe_hall","main_compound","room",r"wardrobe|circular inlay|bead handle",[r"circular|bead",r"carved|intricate",r"stone"]),
("zigzag_bedroom","main_compound","room",r"zigzag|chevron|(four-poster|canopy)|cloud-shaped|clothing rack|clothes rack",[r"zigzag|chevron",r"four-poster|canopy",r"wicker",r"vaulted|beam",r"desk|rack"]),
("tropical_lounge","main_compound","room",r"leaf-pattern|tropical rug|inflatable|floating|koala|monkeys|paper boat|sectional",[r"rug",r"white",r"painting",r"tv|speaker|projector|audio|sofa"]),
("beamed_living_room","main_compound","room",r"trunks|beaded hats|navy|(living|attic|room).*(exposed beam|wooden beam|stone wall|stone fireplace)|ladder.*(furniture|living|exposed beams)",[r"beam",r"stone",r"ladder|renovation",r"armchair|sofa|recliner|chaise|fireplace"]),
("basement_red_tile","main_compound","room",r"red tile|red-tile|red lockers|terracotta tile",[r"red locker",r"hallway|basement",r"white cabinet|table",r"pipe|tank"]),
("laundry","main_compound","room",r"laundry",[r"bins|shelv",r"washing|dryer",r"ironing"]),
("pantry","main_compound","room",r"pantry|voss",[r"voss",r"shel"]),
("wicker_residence","second_residence","room",r"wicker (furniture|chair|armchair|chairs).*(living|tv|light wood|bed)|(living|bedroom).*wicker",[r"high|vault|gray|light wood",r"bar stool|glass",r"tv|orange|red rug"]),
("bar_stool_kitchen","second_residence","room",r"kitchen.*(bar stool|gray wood)|bar stools",[r"gray wood|light wood",r"granite",r"island"]),
("tiled_flat","second_residence","room",r"(black chairs|wicker).*(tile|kitchen)|orange (patterned )?rug|louvered (closet )?doors.*(laundry|table|wash)|messy|rumpled",[r"tile",r"black chair|louver",r"fan"]),
("white_vault_kitchen","main_compound","room",r"white kitchen|kitchen.*(pendant|exposed beam|skylight|granite island)|dining nook",[r"pendant",r"beam|skylight",r"granite",r"stainless"]),
("gym_storage","garage_gym_block","room",r"gym|exercise|elliptical",[r"pipe|water|filter",r"machine",r"box"]),
("water_plant","garage_gym_block","room",r"water (treatment|purif|filtration)|filter tank|sodium",[r"tank",r"pump|pipe",r"industrial"]),
("garage_bays","garage_gym_block","room",r"polaris|rzr|arched garage|jet ski|sea-doo|can-am|outlander|atv",[r"polaris|can-am|sea-doo",r"garage",r"storage"]),
("warehouse_store","garage_gym_block","room",r"warehouse|storage (room|area|aisle)|stacked (cardboard )?boxes",[r"orange (metal )?shelv|shelv",r"wicker",r"box"]),
("workshop","green_sheds","room",r"workshop|garage.*(tool|blue wall)|workbench",[r"blue wall|yellow",r"tool",r"paint|oil"]),
("machine_shed","green_sheds","exterior",r"caterpillar|excavator|telehandler|green (corrugated )?metal|metal shed|road roller|skid|jlg",[r"green",r"metal|shed",r"yellow"]),
("generator_fuel","green_sheds","room",r"generator|diesel|fuel tank|no smoking|oil drum|tramont",[r"tank",r"white|yellow",r"room"]),
("network_racks","unknown","object",r"rack|router|switch|cables|pbx|phone system",[r"rack",r"cable"]),
("blue_stripe_bathroom","green_sheds","room",r"bathroom.*(blue (tile|accent|stripe|square))|blue tiled walls",[r"pedestal",r"window"]),
("lattice_kitchen","beach_deck","room",r"lattice|thatched|outdoor kitchen|patterned lounger",[r"wood",r"grill|sink",r"palm|beach"]),
("tree_deck","beach_deck","exterior",r"wooden deck.*(trunk|chandelier|beach)",[r"chandelier",r"trunk|tree"]),
("cottage_room","stone_cottage","room",r"firefighter|blue(-| )(beams|trim|frame|painted)|ivy",[r"wicker",r"stone",r"beam|trim"]),
("blackboard_office","main_compound","object",r"blackboard|chalk",[r"desk|wooden",r"chalk"])]
KIND=[("document",r"document|letter|receipt|invoice|statement|form\b|notebook|passport|licen|roster|warrant|contract|proposal|book\b|envelope|manual|certificate|case (file|doc|report)|placard|log\b"),("plan_or_map",r"blueprint|sketch|site plan|topograph|\bmap\b|architectural (plan|drawing)|schematic|line drawing"),("object",r"close-up|gloved? hand|hand in a|drawer|suitcase|camera|hard drive|label|photo frame|framed photo|portrait|watch|laptop|bottle|vial"),("landscape",r"path|garden|coast|beach|road|dock|cliff|ocean view|tropical")]
K,la0,lo0=111320,18.3003,-64.8255;C=K*math.cos(math.radians(la0)); seg="start";out=[]
for f in fs:
    m=re.match(r"File:EFTA0000(\d{4})(?:-([^ ]+))? - (.*)\.jpg",f["title"]);k,tag,cap=m.groups();c=cap.lower();ev=[];b=room=None;conf="unplaced"
    if c.startswith("fbi case") : seg=k
    if tag: b=TAG[tag];conf="confirmed";ev.append("filename area tag "+tag)
    gps=None
    if f["gps"][0]:
        gps=[float(f["gps"][0]),float(f["gps"][1])];x,z=(gps[1]-lo0)*C,(la0-gps[0])*K
        d,n=min((math.hypot(x-p[0],z-p[1]),n) for n,l in SITE.items() for p in l)
        if b is None and d<25: b,conf=n,"confirmed";ev.append(f"GPS {d:.0f} m from mapped {n}")
        elif b==n: ev.append(f"GPS agrees ({d:.0f} m)")
        else: ev.append(f"GPS nearest {n} at {d:.0f} m")
    hits=[]
    for r,rb,kd,req,ft in R:
        if re.search(req,c):
            n=[x for x in ft if re.search(x,c)]
            if not(b and rb not in(b,"unknown")): hits.append((len(n),r,rb,n))
    hits.sort(key=lambda h:-h[0]); rc="none"
    if hits and not (tag and not hits[0][0]):
        n,room,rb,ff=hits[0];rc="probable" if n>=2 and (len(hits)<2 or hits[1][0]<n) else "uncertain";ev.append(f"caption matches {room}: "+", ".join(ff or["key term only"]))
        if len(hits)>1 and hits[1][0]==n: ev.append("also fits "+hits[1][1])
        if b is None and rb!="unknown": b,conf=rb,rc
    kind=next((n for n,p in KIND[:3] if re.search(p,c)),None) or("interior" if room or re.search(r"room|kitchen|hallway|closet|ceiling|indoor|garage|basement|office",c) else next((n for n,p in KIND[3:] if re.search(p,c)),"exterior" if re.search(r"building|house|villa|stone|roof|patio|terrace",c) else "other"))
    if k in viewed: v=viewed[k];room=v.get("room",room);b=v.get("building",b);conf=rc="confirmed";ev.append("viewed: "+v["why"])
    out.append(dict(id=k,page="https://commons.wikimedia.org/wiki/"+urllib.parse.quote(f["title"].replace(" ","_")),original=f["url"],preview=f["thumb"],title=f["title"][5:-4],caption=cap,date=re.sub("<.*?>","",f["date"] or""),size=[f["w"],f["h"]],gps=gps,licence=f["lic"],wiki_categories=f["allcats"],kind=kind,building=b,building_conf=conf,room=room,room_conf=rc,segment=seg,seen=k in SEEN,evidence=ev))
json.dump(out,open("research/catalogue.json","w"),indent=1)
cnt=lambda k:dict(collections.Counter(str(o[k]) for o in out).most_common())
print(len(out),"entries");[print(k,cnt(k)) for k in("kind","building","building_conf","room_conf")]
g=collections.defaultdict(list);[g[(o["building"],o["room"])].append(o["id"]) for o in out if o["room"]]
for(b,r),v in sorted(g.items(),key=lambda x:str(x)): print(f"{b}/{r}: {len(v)}  ids {v[0]}..{v[-1]}  runs {1+sum(int(q)-int(p)>15 for p,q in zip(v,v[1:]))}")
print("placards",sorted({o["segment"] for o in out}))
row="".join(f'<tr data-s="{html.escape((o["id"]+" "+o["caption"]+" "+str(o["building"])+" "+str(o["room"])+" "+o["kind"]+" "+o["building_conf"]).lower())}"><td><a href="{html.escape(o["page"])}" target="_blank" rel="noreferrer">{o["id"]}</a><td>{o["building"] or "unplaced"}<br><small>{o["building_conf"]}</small><td>{o["room"] or ""}<br><small>{o["room_conf"] if o["room"] else ""}</small><td>{o["kind"]}<td>{html.escape(o["caption"])}<br><small>{html.escape("; ".join(o["evidence"]))}</small></tr>' for o in out)
open("research/catalogue.html","w").write('<!DOCTYPE html><meta charset=utf-8><title>Reference catalogue</title><style>body{font:14px system-ui;margin:20px}input{width:100%;padding:10px;font:inherit}td{vertical-align:top;border-top:1px solid #ddd;padding:6px}small{color:#666}</style><h1>Reference catalogue</h1><input id=q placeholder="Search building, room, caption, confidence"><p id=n></p><table>'+row+'</table><script>const r=[...document.querySelectorAll("tr")],f=()=>{const w=q.value.toLowerCase().split(/\\s+/);let c=0;r.forEach(t=>{const o=w.every(x=>t.dataset.s.includes(x));t.hidden=!o;c+=o});n.textContent=c+" of "+r.length+" entries"};q.oninput=f;f()</script>')
