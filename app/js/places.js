// The island as a tree: region > building > rooms, plus outdoor stops. Positions are read from the built world, never retyped.
// Region names are plain descriptions of where they are on the map, not official names.
export const REGIONS=[
 {id:'R1',name:'Main compound',seeds:[[125,-285],[88,-355],[205,-270]]},
 {id:'R2',name:'North beach and dock',seeds:[[-55,-205],[10,-205],[31,-194],[-150,-190]]},
 {id:'R3',name:'Service area',seeds:[[95,-160],[122,-115],[33,-160]]},
 {id:'R4',name:'Cottage lawns',seeds:[[125,-65],[210,-40]]},
 {id:'R5',name:'East beach',seeds:[[195,28],[235,80],[290,95]]},
 {id:'R6',name:'South-east point',seeds:[[322,259],[355,190],[300,180]]},
 {id:'R7',name:'Central ridge',seeds:[[-13,-34],[-35,-116],[-11,49],[60,20]]},
 {id:'R8',name:'South cove',seeds:[[-3,154],[-25,170],[70,140]]},
 {id:'R9',name:'Old tennis court yard',seeds:[[-119,70],[-118,25]]},
 {id:'R10',name:'West point',seeds:[[-330,-106],[-328,-22],[-230,-90]]},
 {id:'R11',name:'South-west point',seeds:[[-286,221],[-339,223],[-240,150],[-330,130]]}];
// id, region, sign title, rooms as [index in kit.interiors, name], centre when there is no enclosed room
export const BUILDINGS=[
 ['B01','R1','Arcade, kitchen and lounges',[[4,'Living room'],[5,'Kitchen'],[6,'Leaf-rug lounge',1]],0,[125,-281]],
 ['B02','R1','Garden bedroom',[[0,'Bedroom']]],['B03','R1','Bedroom under repair',[[1,'Bedroom']]],['B04','R1','Poolside bedroom',[[2,'Bedroom']]],['B05','R1','West bedroom',[[3,'Bedroom',1]]],
 ['B06','R1','Master suite and library',[[11,'Master bedroom'],[12,'Dressing hall'],[13,'Blue powder room'],[14,'Master bathroom'],[15,'Treatment room'],[16,'Library'],[17,'Dental room'],[18,'Supply room']]],
 ['B07','R1','Lower service level',[[19,'Service rooms']]],['B08','R1','Second residence',[[20,'Lower floor'],[21,'Upper floor']]],['B09','R1','North residence',[],[87.8,-361.5]],
 ['B10','R3','Garage and stores',[[22,'Garage']]],['B11','R3','Power building',[[23,'Generator hall and stores']]],['B12','R3','Work sheds',[[24,'Roller-door shed'],[25,'Tool room']]],
 ['B13','R3','Machinery shed',[[26,'Machinery bay']]],['B14','R3','Washroom hut',[[27,'Washroom']]],['B15','R3','Maintenance office',[[28,'Office']]],['B16','R3','Covered stores',[[29,'Closed store']]],
 ['B17','R4','Ivy cottage',[[9,'Cottage room']]],['B18','R5','Beach house',[[10,'Beach house room']]],['B19','R6','Utility bunker',[[32,'Plant room']]],
 ['B20','R7','Gym',[[31,'Gym']]],['B21','R7','Beach pavilion',[],[-35,-116.5]],['B22','R8','Grotto',[],[6.6,157.1]],
 ['B23','R10','Pool house',[[30,'Pool house rooms']]],['B24','R10','Gazebo',[[8,'Gazebo']]],
 ['B25','R11','Temple',[[7,'Temple']],0,[-280.5,210.5]],['B26','R11','Cliff path store',[[33,'Store']]]].map(([id,region,title,rooms,at,stand])=>({id,region,title,rooms,at,stand}));
// outdoor stops: id, region, name, where to stand, what to face
export const STOPS=[
 ['P01','R1','Courtyard and pool',[150,-255],[128,-277]],['P02','R2','Dock',[40,-208],[2,-227],0,3.4],['P03','R2','North beach',[-100,-160],[-100,-210],0,3],
 ['P04','R4','Helipad',[121,-46],[121,-55]],['P05','R5','East beach',[212,32],[245,15],0,3],['P06','R5','Watchtower rise',[227,80],[260,120]],
 ['P07','R6','South-east shore',[356,186],[390,176],0,3.5],['P08','R7','Sundial',[-1,62],[-11,49]],['P09','R8','South beach',[-30,164],[-35,200],0,3],
 ['P10','R9','Construction yard',[-108,84],[-119,70]],['P11','R10','West shore',[-356,-60],[-390,-50],0,3.5],['P12','R11','South-west cliffs',[-300,250],[-330,290]]].map(([id,region,title,stand,face,,top])=>({id,region,title,stand,face,top}));
export function places(kit,world,player,inside){
 const S=new Map((kit.signs||[]).map(s=>[s.title,s])),all=[];
 const regionAt=(x,z)=>{let b=null,m=1e12;for(const r of REGIONS)for(const[a,c]of r.seeds){const d=(a-x)**2+(c-z)**2;if(d<m){m=d;b=r}}return b};
 // a spot is safe when the walker fits, stands on dry ground, is not on a ledge and can step away
 const fits=(x,z,y)=>{const p=player.pos,k=p.clone();p.set(x,y,z);const h=player.floor(x,z,y);p.y=h;player.push();const moved=Math.hypot(p.x-x,p.z-z);let free=0;if(moved<.02&&h>.25&&Math.abs(h-y)<1.3)for(let i=0;i<8;i++){const a=i*.785;let ok=1;p.set(x,h,z);for(let j=0;j<6&&ok;j++){const X=p.x+Math.sin(a)*.2,Z=p.z+Math.cos(a)*.2;p.x=X;p.z=Z;player.push();if(Math.hypot(p.x-X,p.z-Z)>.06)ok=0;const f=player.floor(p.x,p.z,p.y);if(Math.abs(f-p.y)>.5)ok=0;p.y=f}free+=ok}p.copy(k);return free>=3?h:null};
 const spot=(x,z,y,R,test=()=>true)=>{for(let r=0;r<=R;r+=.35)for(let i=0,n=r?Math.ceil(r*9):1;i<n;i++){const a=i/n*6.283,X=x+Math.sin(a)*r,Z=z+Math.cos(a)*r,g=y??world.height(X,Z)+.9,h=fits(X,Z,g);if(h!==null&&test(X,h,Z))return[X,h,Z]}return null};
 const look=(p,x,z)=>Math.atan2(-(x-p[0]),-(z-p[2]));
 const ray=(p,a)=>{let d=.3;for(;d<14;d+=.25){const x=p[0]-Math.sin(a)*d,z=p[2]-Math.cos(a)*d;for(const c of player.near(x,z)){if(c.off||c.y1<p[1]+1.2||c.y0>p[1]+1.7)continue;const[u,v]=player.local(c,x,z);if(Math.abs(u)<c.hx&&Math.abs(v)<c.hz)return d}}return d};
 for(const b of BUILDINGS){const s=S.get(b.title);if(!s){console.warn('No sign for',b.title);continue}const Q=b.rooms.map(r=>kit.interiors[r[0]]),c=b.at||[Q.reduce((n,q)=>n+q.x,0)/Q.length,Q.reduce((n,q)=>n+q.z,0)/Q.length];b.centre=c;b.sure=s.sure;b.sign=[s.x,s.z];
  const dx=s.x-c[0],dz=s.z-c[1],l=Math.hypot(dx,dz)||1,out=(x,h,z)=>!inside({x,y:h+1,z});
  all.push({id:b.id+'-X',kind:'building',b,region:b.region,title:b.title,label:'Outside',x:s.x,z:s.z,find:()=>{/* stand to one side of the sign, so the building is in view */const face=b.rooms.length?c:c;if(b.stand){const p=spot(...b.stand,null,9,out);return p&&{p,yaw:look(p,...face)}}const base=Math.atan2(dx,dz);let m=null;for(const r of[5.5,8,11])for(const o of[-.62,.62,-.95,.95,-.3,.3,1.4,-1.4]){const p=spot(s.x+Math.sin(base+o)*r,s.z+Math.cos(base+o)*r,null,1.1,out);if(!p)continue;const yaw=look(p,...face),D=Math.hypot(p[0]-s.x,p[2]-s.z);let hid=0;/* ground rising between the eye and the building hides it */for(let d=1.5;d<Math.max(8,D+1);d+=.75){const x=p[0]-Math.sin(yaw)*d,z=p[2]-Math.cos(yaw)*d;hid=Math.max(hid,world.height(x,z)-p[1]-.9)}const dy=Math.abs(p[1]-world.height(s.x,s.z)),q=Math.min(7,ray(p,yaw))+Math.min(3,ray(p,yaw+.45))*.5+Math.min(3,ray(p,yaw-.45))*.5-hid*8-dy*1.6-r*.12-Math.abs(o)*.6;if(!m||q>m.q)m={p,yaw,q}}return m&&{p:m.p,yaw:m.yaw}}});
  const D=kit.doors.filter(d=>Q.some(q=>{const S=Math.sin(q.rot),o=Math.cos(q.rot),x=d.pos.x-q.x,z=d.pos.z-q.z;return Math.abs(x*o-z*S)<q.hx+.9&&Math.abs(x*S+z*o)<q.hz+.9&&d.pos.y>q.y0-.5&&d.pos.y<q.y1+.5})).map(d=>{const a=d.leaves[0].rot;for(const k of[1,-1]){const x=d.pos.x+Math.sin(a)*k*1.7,z=d.pos.z+Math.cos(a)*k*1.7;if(!inside({x,y:d.pos.y,z}))return{d,x,z}}return null}).filter(Boolean).sort((p,q)=>Math.hypot(p.x-s.x,p.z-s.z)-Math.hypot(q.x-s.x,q.z-s.z))[0];
  if(D)all.push({id:b.id+'-E',kind:'entrance',b,region:b.region,title:b.title,label:'Entrance',x:D.x,z:D.z,find:()=>{const p=spot(D.x,D.z,D.d.pos.y-1.1,2.5,out);return p&&{p,yaw:look(p,D.d.pos.x,D.d.pos.z)}}});
  b.rooms.forEach(([i,n,open],j)=>{const q=kit.interiors[i];all.push({id:b.id+'-'+(j+1),kind:'room',b,region:b.region,title:b.title,label:n,x:q.x,z:q.z,find:()=>{let m=null;/* face the furnished part of the room, from as far back as fits *//* open: a room whose best view is simply the longest one */const G=(open?[]:world.colliders||[]).filter(e=>!e.off&&e.y1-e.y0<2.35&&e.hx+e.hz<3.4&&e.y0>q.y0-.4&&e.y0<q.y0+1.6&&Math.hypot(e.x-q.x,e.z-q.z)<Math.hypot(q.hx,q.hz));const seen=(p,a)=>{let n=0;for(const e of G){const X=e.x-p[0],Z=e.z-p[2],d=Math.hypot(X,Z);if(d<1.1||d>10)continue;let t=Math.atan2(-X,-Z)-a;t=Math.abs(Math.atan2(Math.sin(t),Math.cos(t)));if(t<.62&&inside({x:e.x,y:q.y0+1,z:e.z})===q)n+=Math.min(1,.35+(e.hx+e.hz)*.5)*(1-t*.6)*(d<2?.5:1)}return Math.min(n,7)};const sn=Math.sin(q.rot),co=Math.cos(q.rot);for(const[u,v]of[[0,0],[.6,0],[-.6,0],[0,.6],[0,-.6],[.62,.62],[-.62,.62],[.62,-.62],[-.62,-.62]]){const x=q.x+u*q.hx*co+v*q.hz*sn,z=q.z-u*q.hx*sn+v*q.hz*co,p=spot(x,z,q.y0+.55,1.6,(X,h,Z)=>inside({x:X,y:h+1,z:Z})===q);if(!p)continue;for(let k=0;k<20;k++){const a=k*.31416,d=seen(p,a)*1.5+Math.min(6,ray(p,a))+Math.min(2,ray(p,a+.5))*.5+Math.min(2,ray(p,a-.5))*.5;if(!m||d>m.d)m={p,yaw:a,d}}}return m}})})}
 for(const o of STOPS)all.push({id:o.id,kind:'stop',region:o.region,title:o.title,label:'',x:o.stand[0],z:o.stand[1],find:()=>{const p=spot(...o.stand,null,o.top?70:14,(x,h,z)=>!inside({x,y:h+1,z})&&(!o.top||h<o.top&&h>.6));return p&&{p,yaw:look(p,...o.face)}}});
 for(const d of all)if(d.kind==='stop'){d.at=d.find();if(d.at){d.x=d.at.p[0];d.z=d.at.p[2]}}
 return{all,regionAt,spot,REGIONS,BUILDINGS,STOPS}}
