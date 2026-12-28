// Review tour, loaded only by hand: fixed outdoor views, plant close-ups, building outsides and rooms, for before/after pictures.
export async function ready(){for(let i=0;i<160&&!window.app;i++)await new Promise(r=>setTimeout(r,250));const a=window.app,w=a.world,R=await import('./review.js?v='+Date.now());a.quality('high');
 const gv=(x,z,tx,tz,h=1.7,ty=1.4)=>['v',x,w.height(x,z)+h,z,tx,w.height(tx,tz)+ty,tz],find=(sp,n=0)=>{for(const c of w.PL.cells)if(c.set[0].geometry===sp.lod[0]){if(n-->0)continue;const m=new a.T.Matrix4();c.set[0].getMatrixAt(0,m);return new a.T.Vector3().setFromMatrixPosition(m)}},near=(sp,d,ty,n=1)=>{const p=find(sp,n);return gv(p.x+d*.6,p.z+d*.8,p.x,p.z,1.7,ty)},S=w.SPC;
 const out=[gv(150,-255,128,-277),gv(131,-60,131,-81),gv(-300,200,-286,221),gv(-5,60,-11,49),gv(180,60,193,25),gv(230,60,260,90,1.7,0),gv(212,30,250,20,1.7,1),gv(-100,-128,-160,-150,1.7,1),gv(-292,232,-330,260,1.7,-6)];
 const plants=[near(S.palm[0],9,5),near(S.tree[0],6,2.4),near(S.tree[2],7,2.4,0),near(S.tree[3],6,2.2),near(S.bush[0],2.6,.6),near(S.bush[4],2.8,.6),near(S.bush[3],2.6,.6),near(S.spike[0],2,.4),near(S.palm[0],1.2,1)];
 // a destination as seen on arrival
 const at=id=>{const d=a.spots.all.find(q=>q.id===id),f=d.at??=d.find();return['v',f.p[0],f.p[1]+1.655,f.p[2],f.p[0]-Math.sin(f.yaw)*5,f.p[1]+1.5,f.p[2]-Math.cos(f.yaw)*5]};
 const one=v=>R.sheet([v],1),ids=k=>a.spots.all.filter(d=>d.kind===k).map(d=>d.id);
 return Object.assign(window,{R,gv,near,OUT:out,PV:plants,at,one,ids,sheet:R.sheet})}
// milliseconds per finished frame, waiting for the graphics card, with parts switched off in turn
export function prof(view,parts=true){const a=window.app,gl=a.r.getContext(),px=new Uint8Array(4),sc=a.scene;a.view(...view.slice(1));a.world.sp=null;for(let k=0;k<3;k++){a.kit.update(.016,a.cam.position,a.cam.position);a.world.update(a.U.uT.value+.016,a.cam.position,.016)}
 const one=()=>{a.comp.render();gl.readPixels(0,0,1,1,gl.RGBA,gl.UNSIGNED_BYTE,px)};one();one();const run=(n=8,f)=>{const t=performance.now();for(let i=0;i<n;i++){f?.();one()}return +((performance.now()-t)/n).toFixed(1)},o={all:run()};a.r.info.autoReset=false;a.r.info.reset();a.comp.render();o.calls=a.r.info.render.calls;o.tris=a.r.info.render.triangles;a.r.info.autoReset=true;if(!parts)return o;
 const G={grass:sc.children.filter(c=>c.name.startsWith('lawn')),plants:a.world.PL.cells.flatMap(c=>c.set),sea:sc.children.filter(c=>c.renderOrder===1&&c.frustumCulled===false)};for(const g in G){const s=G[g].map(m=>m.layers.mask);G[g].forEach(m=>m.layers.set(5));o['no_'+g]=run();G[g].forEach((m,i)=>m.layers.mask=s[i])}
 const e=a.ao.enabled;a.ao.enabled=false;o.noAO=run();a.ao.enabled=e;o.withShadow=run(8,()=>{a.r.shadowMap.needsUpdate=true});return o}
