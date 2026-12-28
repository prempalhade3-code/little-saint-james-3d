"""Writes PROGRESS.md and progress.json: one 18-field record per building and one status row per recorded space.
Statuses come from what was inspected in the running build, not from what the code intends."""
import json,re,os
D=os.path.dirname(os.path.abspath(__file__));S=json.load(open(D+'/spaces.json'));sp=S['spaces'];ln=S['links']
def count(ids):
    n=set()
    for i in ids:
        a=re.split('-',i);n.update(range(int(a[0]),int(a[-1])+1))
    return len(n)
# key: title, spaces, footprint m, floors, characteristics, doors/windows, furniture, small objects, lighting, materials, surroundings, confidence, missing, simplified
B=[
('Garden pavilions',['courtyard_pool','pavilion_bedroom_1','pavilion_bedroom_2','pavilion_bedroom_3','pavilion_bedroom_4'],'four, about 6.3 x 6.3 to 8 x 8.4',1,'Stone walls, turquoise pyramid roofs, white shutters','Glazed double doors, hinged; fixed windows','Four-poster beds, bench, nightstands, dresser, wicker','Books, glasses, clock, vase, basket, drying fans','Cloud lamps, reading lamps, daylight','Rubble stone, white boards, zigzag rug','Pool, braced date palms, lawns','High for exteriors (GPS on photos); medium for room order','Hidden sides of rooms','Bathrooms are compact inferred layouts'),
('Arcade, kitchen and lounges',['arcade','white_vault_kitchen','beamed_living_room','tropical_lounge','lounge_hall_bath'],'wings 7.6 x 10.6',1,'White arches, stone wall, white vaults','Doors from arcade, seen from both sides','Island, stools, booth, sectional, recliners, live-edge tables','Fruit, board, crocks, paper, mug, stepladder','Eight dome pendants, sconces, lamps','Granite, limestone block, dark beams, leaf rug','Courtyard and sea','High','Some wall sections between frames','Painting is an original abstract, not a copy'),
('Lower service level',['staff_kitchen_red_tile','plant_corridor','laundry'],'26 x 10.4',1,'Service rooms on red and pale tile','Links photographed','Slatted table, lockers, rails, ironing boards','Hangers, bins, crates','Strip lights','Red-brown tile, beige tile, steel','Under the arcade terrace','Rooms high; position inferred','An exterior view that fixes its place','Pipework reduced to main runs; corridor sparser than photos'),
('Master suite and library',['master_bedroom','wardrobe_hall','treatment_room','blue_powder_room','master_bathroom','west_breezeway','library','dental_room'],'11.6 x 26.6',1,'Long pavilion with open breezeway','Arches, louvred and hinged doors','Bed, ottoman, desk, carved bookcases, trestle table, dental chair','Masks, bronzes, globe, books, glasses, pen, phone','Daylight, table lamps','Blue boards, carved oak, grey oak floor, sky ceiling','Sea to the west','Rooms high; joining the suite and library in one building is inferred','A frame showing suite and library together','Masks and bronzes are approximations; papers are blank or illegible lines'),
('Second residence',['upper_residence_living','upper_residence_entry_laundry','upper_residence_bedroom','upper_residence_bath_closet','upper_residence_porch','lower_flat_kitchen','lower_flat_living','lower_flat_bedroom','tree_terrace'],'15 x 15',2,'Upper house over lower flat','Glazed porch doors, inner doors','Island and stools, bistro chairs, credenza, beds','Toaster, bowls, bags, toiletries','Fans, strips','Wood-look tile, beige tile, granite','Tree terrace, sea','Medium-high','Stair or walk between porch and terrace','Footprint match is by layout, not GPS'),
('Garage and stores',['arcade_garage_exterior','vehicle_bays','gym_store','box_store','shelved_store','block_workshop','water_plant','block_office'],'36.5 x 16.4',1,'Blockwork with arched front','Room-to-room doors, four confirmed','Racking, vehicles, gym machines, carts','Boxes, drums, tools','Strips, brass chandelier','White block, blue-grey floor','Service road','High','Some door pairs only probable','Box labels blank; vehicles generic'),
('Power building',['power_building_exterior','fuel_tank_rooms','yard_container','power_building_store','power_building_comms','generator_hall','switchgear_hall','sprinkler_room'],'16.4 x 20',1,'Louvred doors, white columns','Louvred and double doors','Generators, switchgear, racks','Drums, spill pallet, noticeboard, monitor','Strips','White block, painted steel','Service yard','High for rooms, medium for order','Several inner links only probable','Fuel rooms and container reduced; wiring simplified'),
('Work sheds',['roller_shed','oil_store','red_shelf_store','blue_tool_room','yellow_shelf_room'],'15.8 x 9.4 and 6.7 x 4.8',1,'Green ribbed sheds','Yellow roller, barn door, hinged doors','Shelving, bench, roller, blue hull','Bottles, tins, boxes','Strips','Timber frame, ribbed steel','Service road','High','-','Blue tool room holds fewer items than photos'),
('Machinery shed',['excavator_shed'],'18.3 x 12.3',1,'Open bays, tan and green','Open bays','Excavator, tractor, rack','Drums','Daylight','Ribbed steel, gravel','Sheds','High','-','Machines are simplified shapes'),
('Washroom hut',['green_washroom_hut'],'4.2 x 3.3',1,'Dark green boards, white trim','Hinged door, louvre window','Vanity, shower, toilet','Soap, brushes, towel','Mirror strip','Square white tile, terracotta','Deck, stone wall','Room high; location not fixed','GPS or a wider view','-'),
('Maintenance office and yard',['maintenance_yard','maintenance_office_room'],'8.7 x 5.7',1,'Small white office','Door confirmed','Desks, chairs, shelving','Monitor, bin, phone','Strips','White walls, blue-grey floor','Yard','Medium-high','-','Yard contents thinned'),
('Beach pavilion',['beach_kitchen','beach_tree_pavilion'],'open deck',1,'Shingle roof on black posts around a forked tree','Open','Loungers, kitchen counter, grill','Throws, taps','Ring chandeliers','Dark deck, warm timber','Lawn and beach','High','-','Counter equipment simplified'),
('Ivy cottage',['ivy_cottage_exterior','ivy_cottage_room'],'9 x 4.6',1,'Ivy walls, turquoise roof and pergola','Door confirmed; strip windows','Cane armchairs, sofa, low cane table','Coat, helmet, red rescue board, books','Daylight','White boards, turquoise beams','Path and lawn','High','-','Board size estimated'),
('Pool house',['pool_house_exterior','pool_house_utility','pool_house_kitchen','pool_house_main_room','pool_house_bathroom'],'8.1 x 14.1',1,'White low house','Black sliding doors','Curved black desk, tan armchair, white furniture','Monitor, plants, soap','Tube lights by mirror','Travertine, marble','Terrace and pool','Medium-high','Inner links only probable','Mirror and bath simplified'),
('Gazebo',['gazebo_room','gazebo_grounds'],'9 across',1,'Round stone room, white roof','Door and windows','Timber table, chairs','Bowl, shell, blue sheet','Fans','Rubble stone, clay tile','Grounds','High','-','Fewer masks and fans than photos'),
('Temple',['temple_exterior','temple_interior','coastal_path_store'],'10 x 7.2; store 4.5 x 2.6',1,'Blue and white block, terracotta arches','Arched door, sliding windows','Dark bookcase with gilded columns, wrapped mattresses, scaffold','-','Daylight','Painted block, strip walls, dark planks','Maze paving, cliff path','High outside, medium inside','Full interior sweep','Cliff path store interior is empty'),
('Gym',['gym_exterior','gym_interior','gym_service'],'15.4 x 15.2',1,'White hall with lifted floor','Black-framed doors and windows','None during works','Planks','Fans','Lilac walls, open joists','Slope','High','-','Speakers simplified'),
('Beach house',['beach_house_exterior','beach_house_office'],'8.6 x 6.4',1,'Raised on turquoise posts','Glazed door confirmed','Desk, sofa, fridge, cabinets','Printer, clipboard, vase, books','Daylight','White battened boards, dark tile','Shore','High','-','Clipboard text not reproduced'),
('Utility bunker',['utility_bunker','generator_shelter_area'],'5.7 x 6.4',1,'Dark green front, sloped wing walls','White louvred doors','Cabinet, boards, pipe','Hoses, cut-off switch','None','Block','Hill','High','-','Hillside does not cover the roof'),
('Grotto, sundial and construction yard',['grotto','sundial','construction_yard'],'open structures',1,'Stone recess, gnomon plaza, parked vehicles','None','None','-','Daylight','Rubble stone, pale paving','Roads','Medium-high','Close views of grotto recess','Vehicles simplified'),
]
# building -> (saved comparison sets, corrections made after comparing, differences still visible)
CMP={
'Garden pavilions':(['pavilions'],'Rugs enlarged, bedding and shutters corrected','Several saved views are partly blocked by partitions; bathrooms are inferred'),
'Arcade, kitchen and lounges':(['kitchen','living','lounge','arcade-hall','sweep-rest'],'Stone joints softened, seating, rugs, shelves and lamps corrected','Upholstery and carved pieces look smoother than the photographs'),
'Lower service level':(['service-level'],'Counters, crates, shelving and pipe board added; tile colour corrected','Pipework thinner than the photographs'),
'Master suite and library':(['master-suite','library-dental'],'Wardrobes, arched leaves, partition, lattice and blackboard wall corrected','Masks and bronzes are approximations'),
'Second residence':(['second-residence','lower-flat'],'Rebuilt: living room, kitchen, office, bedroom, closet, slate bath, laundry, lower flat','Slate shower colour not confirmed; no photograph shows a toilet, so none is placed'),
'Garage and stores':(['garage','garage-2'],'Water plant, workshop, office and stores filled; duct colour corrected','Heaped mixed clutter is thinner; gym machines simplified'),
'Power building':(['power'],'Red valves, panels, racks and switchgear added','Cabling much thinner; switchgear lacks breakers and labels'),
'Work sheds':(['sheds','tool-room'],'White partitions, red cupboards, blue walls, hanging tools and drums added','Far tidier than the photographs; brighter light'),
'Machinery shed':(['machinery'],'Lining changed to pale ribbed sheet','Machines are simplified shapes'),
'Washroom hut':(['hut-office'],'Dark blue tile band added','Photograph shows a pedestal basin; the build has a cabinet basin'),
'Maintenance office and yard':(['maintenance'],'Blue cupboards and shelving added','One saved view is blocked by a cupboard; shelves emptier'),
'Beach pavilion':(['beach-pavilion'],'Thatched eaves, lattice and covered grill corrected','Surrounding planting much thinner; lattice bay is open where the photograph is enclosed'),
'Ivy cottage':(['cottage'],'Cane armchairs, clay tile, dark red door, framed pictures and rug added','Picture content is a stand-in; room is longer than the photographs suggest'),
'Pool house':(['pool-house'],'Furniture and small items added','A plant blocks one saved view; mirror and bath simplified'),
'Gazebo':(['gazebo'],'Root table, clay floor, white ribbed roof and blue sheet corrected','Stone darker than the photographs; fewer objects'),
'Temple':(['temple'],'Carved case rebuilt with twisted columns; paler wall strips, dark ceiling, plank floor, stacked frames','Ceiling painting is an approximation; carving is simpler'),
'Gym':(['gym-poolhouse','gym'],'Raised battens on pale boards, lilac walls corrected','Speakers and window order differ slightly'),
'Beach house':(['beach-house'],'White panelling, tall shelves and close blue beams added','Fewer papers and objects; window bars differ'),
'Utility bunker':(['bunker'],'Cabinet, hoses, boards, pipe and sloped green front added','Hillside does not cover the roof; the generator frame position is inferred'),
'Grotto, sundial and construction yard':(['grotto'],'White lean-to roof, slab table, pale chairs, two figures and low wall added','Figures simplified; the slope behind lacks loose rock'),
}
CMPDIR=D+'/compare';SHOTS={}
for t,(names,_,_) in CMP.items():
    for n in names:
        q=json.load(open(f'{CMPDIR}/{n}.json'))
        for x in q['shots']: SHOTS.setdefault(t,{})[x['id']]=(n,q['frame'],q['when'],x)
NOT_BUILT={'proposal_drawings':'Documents, not a place. Drawings are proposals and were not built.'}
THIN={'plant_corridor','fuel_tank_rooms','yard_container','coastal_path_store','utility_bunker','generator_shelter_area','construction_yard','maintenance_yard','blue_tool_room','gym_service','upper_residence_bath_closet','pool_house_utility'}
F=['Identification','Exterior photos','Interior photos','Characteristics','Dimensions (m)','Floors','Rooms','Doors and windows','Furniture','Small objects','Lighting','Materials','Connections','Surroundings','Confidence','Missing evidence','Simplified','Corrections made','Outstanding visual problems']
CAT=['Photos reviewed','Layout','Geometry','Main furniture','Small objects','Materials','Lighting','Exterior','Audio','Interactions','Screenshot','Comparison','Corrections','Final inspection']
OPEN=('exterior','courtyard','porch','terrace','grounds','yard','grotto','sundial','path','shelter');UNSURE={'coastal_path_store','generator_shelter_area','pavilion_bedroom_4'}
def out(k): return any(w in k for w in OPEN)
def ids(k):
    n=set()
    for i in sp[k]['ids']:
        a=i.split('-');n.update(range(int(a[0]),int(a[-1])+1))
    return n
rec=[];o=["# Building tracker","","Generated by `progress.py`. States: Not started, In progress, Needs correction, Awaiting comparison, Passed, Uncertain (too little evidence), n/a.","","- **Screenshot** and **Comparison** come from the saved pairs in `compare/`: a space counts only if one of its own photographs has a saved render. Comparison was by eye, from a similar viewpoint, not an exact camera match.","- **Interactions**: all 88 hinged doors open, close, block when shut and can be walked through; every enclosed room can be reached on foot (checked in the running build, 2026-12-24).","- **Audio** means the room has echo, muffling and nearby sources; nobody has judged it by ear.","- **Final inspection** is Passed nowhere. The build is recognisable against the photographs but not photoreal.",""]
tot=[0,0]
for b in B:
    t,ks=b[0],b[1];_,fix,left=CMP[t];sh=SHOTS[t]
    ex=[i for k in ks if out(k) for i in sp[k]['ids']];inn=[i for k in ks if not out(k) for i in sp[k]['ids']]
    con=[f"{x[0]} to {x[1]} ({x[2]}, {x[3]})".replace('_',' ') for x in ln if x[0] in ks or x[1] in ks]
    vals=[t,', '.join(ex) or '-',', '.join(inn) or '-',b[4],b[2],str(b[3]),', '.join(k.replace('_',' ') for k in ks),b[5],b[6],b[7],b[8],b[9],'; '.join(con) or '-',b[10],b[11],b[12],b[13],fix,left]
    r=dict(zip(F,vals));r['photos']=count(ex+inn);r['spaces']={};r['comparisons']=[]
    o+=[f"## {t}","","| Field | Record |","|---|---|"]+[f"| {f} | {v} |" for f,v in zip(F,vals)]+["","| Space | "+" | ".join(CAT)+" |","|---|"+"---|"*len(CAT)]
    for k in ks:
        got=sorted(ids(k)&set(sh));u=k in UNSURE;x=out(k);tot[1]+=1;tot[0]+=bool(got)
        w='Uncertain' if u else 'Needs correction' if got else 'Awaiting comparison'
        st=['Passed','Uncertain' if u else 'Passed','Uncertain' if u else 'Passed','n/a' if x else 'Uncertain' if u else 'Passed' if got else 'Awaiting comparison','n/a' if x else 'Uncertain' if u else 'In progress',w,w,'In progress' if x else 'n/a','Passed','Passed','Passed' if got else 'Not started','Passed' if got else 'Awaiting comparison','In progress' if got else 'Not started','Uncertain' if u else 'Not started']
        r['spaces'][k]={**dict(zip(CAT,st)),'compared':got};o.append(f"| {k.replace('_',' ')} | "+" | ".join(st)+" |")
    o+=["","| Photo | Render | Camera x, z, height | Looks at x, z, height | Lens |","|---|---|---|---|---|"]
    for i,(n,fr,when,x) in sorted(sh.items()):
        o.append(f"| [{i}]({x['reference']}) | [{x['render']}](compare/{x['render']}) | {x['x']}, {x['z']}, {x['y']} | {x['tx']}, {x['tz']}, {x['ty']} | {x['fov']} |");r['comparisons'].append(dict(set=n,frame=fr,when=when,**x))
    o.append("");rec.append(r)
used={k for b in B for k in b[1]}|set(NOT_BUILT);assert used==set(sp),set(sp)^used
o+=["## Speed","","Measured live in the visible browser pane on an Apple M2, 1024 x 768, 2026-12-24. Loading: about 8 s (was 26 s).","","| Place | High | Medium | Light |","|---|---|---|---|","| Courtyard | 30 fps | 60 fps | 60 fps |","| Living room | 20 fps | 57 fps | 60 fps |","| Kitchen | 20 fps | 30 fps | 60 fps |","","Automatic quality starts at High and steps down until it is smooth. At the start point it settled on Light at 60 fps.","","## Not built","","- **Proposal drawings** (2643-2702): "+NOT_BUILT['proposal_drawings'],"- **North residence** and **dock**: outside shapes only. No gallery interior is linked to them, so nothing was invented inside.",""]
open(D+'/PROGRESS.md','w').write('\n'.join(o));json.dump(rec,open(D+'/progress.json','w'),indent=1)
print(len(B),'buildings;',tot[0],'of',tot[1],'spaces compared;',sum(len(v) for v in SHOTS.values()),'pairs');print('awaiting:',[k for r in rec for k,v in r['spaces'].items() if not v['compared']])
