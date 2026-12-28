// A building from a short description: true wall openings, lined rooms, floor, ceiling and roof.
// ops: [side,pos,width,height,sill,type]  type d door, g glazed door, o open, a arch, w window, l louvres, r roller front
import*as T from'three';import{win,louvres,strip,switchP,socket}from'./furniture.js';
const D90=Math.PI/2,DIR={s:0,e:D90,n:Math.PI,w:-D90};
export function shell(k,o){const{w,d,h=2.8,t=.25,ext='plaster',floor='tile',lin='white',ceil='white',fr='white',ops=[],parts=[],base=.6}=o,wt=o.wt||t;
 k.box(o.baseM||ext,0,-base,0,w,base-.01,d,{solid:1});k.solid(0,-base,0,w,base,d).m=floor;k.inside=1;k.box(floor,0,-.012,0,w-2*t+.02,.014,d-2*t+.02);k.inside=0;
 k.room(w,d,-.3,h+(o.vault?1.8:.3),0,0,{hard:floor!=='paleplank',size:w*d*h,closed:!o.skip,...(o.bright?{bright:o.bright}:{})});
 const S={s:[-w/2,d/2-t/2,w/2,d/2-t/2,q=>q+w/2],e:[w/2-t/2,d/2,w/2-t/2,-d/2,q=>d/2-q],n:[w/2,-d/2+t/2,-w/2,-d/2+t/2,q=>w/2-q],w:[-w/2+t/2,-d/2,-w/2+t/2,d/2,q=>q+d/2]};
 const cut=(l,f)=>l.map(q=>({at:f(q[1]),w:q[2],h:q[3],sill:q[4]||0,arch:q[5]==='a'}));
 for(const s in S){const[a,b,c,e,f]=S[s],l=ops.filter(q=>q[0]===s),r=DIR[s],m=(o.sides||{})[s]||ext;if((o.skip||'').includes(s))continue;k.wall(m,a,b,c,e,0,h,t,cut(l,f));
  const q=t/2+.012,nx=-Math.sin(r)*q,nz=-Math.cos(r)*q;k.inside=1;if(lin){const L=Math.hypot(c-a,e-b),u=t-.01,ux=(c-a)/L*u,uz=(e-b)/L*u;k.wall((o.lins||{})[s]||lin,a+nx+ux,b+nz+uz,c+nx-ux,e+nz-uz,0,h-.02,.02,cut(l,f).map(q=>({...q,at:q.at-u})),false)};k.inside=0;
  for(const v of l){const X=s==='s'||s==='n'?v[1]:a,Z=s==='s'||s==='n'?b:v[1],[, ,W,H,sill=0,ty='w']=v;if(ty!=='d')k.port(X,sill+H/2,Z,r,W*H*(ty==='l'?.35:ty==='g'?.7:.85));
   if(ty==='w'){win(k,X,sill,Z,W,H,r,fr,Math.max(1,Math.round(W/.9)),.1);if(t>.2)k.in(X,Z,r,sill,()=>{for(const e of[-1,1])k.box(fr,e*W/2,0,0,.04,H,t+.05);k.box(fr,0,-.03,.03,W+.12,.04,t+.12);k.box(fr,0,H-.01,0,W+.08,.04,t+.05)})}
   else if(ty==='l')louvres(k,X,sill,Z,r,W,H,fr);
   else if(ty==='d'||ty==='g'||ty==='s'){k.dm=o.dm;k.door(X,Z,0,W,H,r,{plain:1,single:W<1.35,glazed:ty==='s'?'clear':ty==='g',fd:t+.08,fm:fr});k.dm=null}
   else if(ty==='r')k.in(X,Z,r,0,()=>{k.box('greyp',0,H-.28,-.1,W,.3,.28);for(const e of[-1,1])k.box('greyp',e*(W/2-.03),0,0,.08,H,t+.04)})}}
 k.inside=1;for(const[x0,z0,x1,z1,l=[],m]of parts){const L=Math.hypot(x1-x0,z1-z0),r=Math.atan2(-(z1-z0),x1-x0),P=o.pt||.12;k.wall(m||lin||ext,x0,z0,x1,z1,0,h-.02,P,l.map(q=>({at:q[0],w:q[1],h:q[2],sill:q[4]||0,arch:q[3]==='a'})));
  for(const q of l)if(q[3]==='d'||q[3]==='g'){const u=q[0]/L;k.dm=q[5]||o.dm;k.door(x0+(x1-x0)*u,z0+(z1-z0)*u,0,q[1],q[2],r,{plain:1,single:q[1]<1.3,glazed:q[3]==='g',fd:P+.06,fm:o.ifr||'white'});k.dm=null;for(const s of[-1,1]){const e=u+(q[1]/2+.22)/L;if(e<.97)switchP(k,x0+(x1-x0)*e+Math.sin(r)*s*(P/2+.024),1.1,z0+(z1-z0)*e+Math.cos(r)*s*(P/2+.024),s>0?r:r+Math.PI,1+(L>4?1:0))}}}
 if(ceil)k.box(ceil,0,h-.05,0,w-2*t,.05,d-2*t);if(o.beams){const n=o.beams[1],ax=o.beams[2];for(let i=0;i<n;i++){const u=(i+.5)/n-.5;ax?k.box(o.beams[0],0,h-.24,u*(d-2*t),w-2*t,.19,.1):k.box(o.beams[0],u*(w-2*t),h-.24,0,.1,.19,d-2*t)}}for(const[x,z,l=1.2,r=0]of o.lights||[])strip(k,x,z,h-.13,l,r);k.inside=0;
 const R=o.roof||['flat','white'],ov=o.over??.5;if(R[0]==='hip'){if(o.open)for(const e of[-1,1]){k.box(o.fascia||'white',0,h,e*(d/2+ov-(ov+t)/2),w+2*ov,.14,ov+t);k.box(o.fascia||'white',e*(w/2+ov-(ov+t)/2),h,0,ov+t,.14,d+2*ov)}else k.box(o.fascia||'white',0,h,0,w+2*ov,.14,d+2*ov);k.hip(R[1],w+2*ov+.1,d+2*ov+.1,h+.14,R[2]||Math.min(w,d)*.24)}else if(R[0]==='flat'){k.box(R[1],0,h,0,w+2*ov,.22,d+2*ov,{solid:R[2]});if(o.edge)for(const s of[-1,1]){k.box(o.edge,0,h-.06,s*(d/2+ov),w+2*ov+.08,.34,.08);k.box(o.edge,s*(w/2+ov),h-.06,0,.08,.34,d+2*ov)}}
 return k}
export function part(k,x0,z0,x1,z1,h,l=[],m='white',P=.12){const L=Math.hypot(x1-x0,z1-z0),r=Math.atan2(-(z1-z0),x1-x0);k.wall(m,x0,z0,x1,z1,0,h,P,l.map(q=>({at:q[0],w:q[1],h:q[2],arch:q[3]==='a'})));for(const q of l)if(q[3]!=='a'&&q[3]!=='o')k.door(x0+(x1-x0)*q[0]/L,z0+(z1-z0)*q[0]/L,0,q[1],q[2],r,{plain:1,single:q[1]<1.3,glazed:q[3]==='g',fd:P+.06,fm:'white'})}
export function stairs(k,x,z,r,w,rise,m='travertine',rail){const n=Math.ceil(rise/.175),D=.29;k.in(x,z,r,0,()=>{for(let i=0;i<n;i++)k.box(m,0,-.3,(i+.5)*D,w,rise*(n-i)/n+.3-.001*i,D+.004,{solid:1});if(rail)for(const s of[-1,1])for(let i=0;i<=n;i+=4){k.box(rail,s*w/2,rise*(n-i)/n,(i+.2)*D,.05,.95,.05)}if(rail)for(const s of[-1,1]){const L=Math.hypot(n*D,rise);k.box(rail,s*w/2,rise/2+.92,n*D/2,.06,.06,L,{rx:Math.atan2(rise,n*D)})}})}
export function signHere(k,x,z,r,title,text){const v=new T.Vector3(x,0,z).applyMatrix4(k.mat),R=k.o.rot+r;k.sign(v.x,v.z,Math.max(k.world.height(v.x,v.z),0),R,title,text)}
