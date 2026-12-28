// Living landscape: sky, ocean, seabed and sand shading, wind-bent plants, grass and flowers.
import*as T from'three';import{rng,fbm}from'./textures.js';import{U,GN,CLOUD,enrich}from'./surface.js';
// waves: long swell and wind chop that lose height in the shallows, plus sets that run up the beach
const WAVES=`const vec4 WV[6]=vec4[6](vec4(.86,.51,.150,.17),vec4(.62,.78,.235,.115),vec4(.98,-.18,.41,.07),vec4(.35,.94,.67,.042),vec4(.78,-.63,1.13,.024),vec4(-.12,.99,1.72,.014));
float shorePhase(float s,vec2 p){return s*.42+uT*.62+2.2*vn(p*.022)+.7*vn(p*.09);}
float swash(vec2 p){float a=uT*.62+2.2*vn(p*.022)+.7*vn(p*.09);return .11+.13*sin(a)+.05*sin(a*.47+1.);}
vec3 seaAt(vec2 p,float dep,float sd,out vec2 sl){vec3 o=vec3(0.);sl=vec2(0.);float sh=clamp(dep/2.6,0.06,1.)*(.55+.75*uW);for(int i=0;i<6;i++){vec4 w=WV[i];float om=sqrt(9.8*w.z),a=dot(w.xy,p)*w.z-om*uT+float(i)*1.7,A=w.w*sh,c=cos(a),s=sin(a);o.y+=A*s;o.xz+=w.xy*A*.75*c;sl+=w.xy*w.z*A*c;}
 float near=smoothstep(34.,5.,sd)*smoothstep(-6.,2.,sd);if(near>0.){float a=shorePhase(sd,p),s=.5+.5*sin(a);o.y+=near*(.26*pow(s,3.)*smoothstep(0.,6.,sd))+swash(p)*smoothstep(26.,0.,sd);}return o;}
`;
export function makeSea(H,SD,G,HALF,wnorm){const t=new Uint16Array(G*G*4),hf=T.DataUtils.toHalfFloat;for(let k=0;k<G*G;k++){t[k*4]=hf(H[k]);t[k*4+1]=hf(Math.max(-90,Math.min(90,-SD[k])));t[k*4+3]=hf(1)}const dt=new T.DataTexture(t,G,G,T.RGBAFormat,T.HalfFloatType);dt.magFilter=dt.minFilter=T.LinearFilter;dt.needsUpdate=true;U.uGr={value:dt};U.uWn={value:wnorm};
 const n=224,g=new T.PlaneGeometry(2,2,n,n).rotateX(-Math.PI/2),p=g.attributes.position,sf=v=>v*75+Math.sign(v)*(Math.pow(Math.abs(v),3)*420+Math.pow(Math.abs(v),10)*8200);for(let i=0;i<p.count;i++)p.setXYZ(i,sf(p.getX(i)),0,sf(p.getZ(i)));g.boundingSphere=new T.Sphere(new T.Vector3(),2e4);
 const LK=`uniform sampler2D uGr;vec4 gr(vec2 p){vec2 u=(p+${HALF}.)/${2*HALF}.;if(any(lessThan(u,vec2(.001)))||any(greaterThan(u,vec2(.999))))return vec4(-14.,90.,0.,1.);return texture2D(uGr,(u*${G-1}.+.5)/${G}.);}\n`;
 const m=new T.MeshStandardMaterial({color:0xffffff,roughness:.07,metalness:0,transparent:true,envMapIntensity:1.05});
 m.onBeforeCompile=s=>{Object.assign(s.uniforms,U);s.vertexShader=GN+LK+WAVES+'varying vec3 wp;varying vec2 wq;\n'+s.vertexShader.replace('#include <begin_vertex>','vec3 transformed=(modelMatrix*vec4(position,1.)).xyz;wq=transformed.xz;{vec4 q=gr(wq);vec2 sl;float fa=1.-smoothstep(260.,900.,length(wq-cameraPosition.xz));transformed+=seaAt(wq,max(-q.r,0.),q.g,sl)*fa;}wp=transformed;transformed-=vec3(modelMatrix[3]);');
  s.fragmentShader='uniform sampler2D uWn,uN;float foamA;vec4 GQ;float wdep;varying vec3 wp;varying vec2 wq;\n'+GN+CLOUD+LK+WAVES+'float cShade;\n'+s.fragmentShader.replace('#include <color_fragment>',`GQ=gr(wq);float sd=GQ.g;wdep=max(wp.y-GQ.r,0.);cShade=cloudShade(wp);if(wdep<.004)discard;
   // light lost to depth: red goes first, so shallows are turquoise and the deep is blue
   float path=wdep*1.9;vec3 tr=exp(-path*vec3(.46,.085,.062));vec3 deep=mix(vec3(.008,.085,.17),vec3(.012,.24,.30),exp(-wdep*.16));float reefy=texture2D(uN,wq*.006).r*.6+texture2D(uN,wq*.021).g*.4;deep*=mix(.72,1.12,reefy);
   vec3 body=mix(deep,vec3(.13,.50,.50),exp(-wdep*.50)*.85);float op=1.-dot(tr,vec3(.2,.4,.4));
   // foam: broken lace that rides each set, thickest where it turns over, left behind as it drains
   float ph=shorePhase(sd,wq),cr=pow(.5+.5*sin(ph),5.),tail=pow(.5+.5*sin(ph+1.1),2.);vec2 fq=wq*.42+.25*vec2(vn(wq*.8+uT*.2),vn(wq*.8+9.-uT*.17));float lace=1.-abs(texture2D(uN,fq*.35+uT*.004).g-.5)*2.,lc2=1.-abs(texture2D(uN,fq*1.1-uT*.006).r-.5)*2.;float fine=texture2D(uN,fq*3.7+uT*.01).b*.55+texture2D(uN,fq*8.3-uT*.012).b*.45;float net=smoothstep(.55,1.02,lace*.55+lc2*.38+(fine-.5)*.55)*(.55+.75*fine);
   float zone=smoothstep(17.,5.,sd)*smoothstep(-6.,.6,sd+wdep*2.);float edge=smoothstep(.13,.015,wdep);foamA=clamp(zone*(cr*(.35+.85*net)*smoothstep(13.,6.,sd)+tail*net*.55)+edge*(.35+.6*net),0.,1.);
   vec2 sl0;vec3 o0=seaAt(wq,wdep,sd,sl0);float cap=smoothstep(.27,.40,o0.y*uW)*smoothstep(.55,.95,net)*smoothstep(30.,60.,sd);foamA=max(foamA,cap*.55);
   diffuseColor=vec4(mix(body,vec3(.93,.96,.96),foamA),clamp(max(op,foamA*.94),.0,.985)*smoothstep(.0,.03,wdep));`)
  .replace('#include <roughnessmap_fragment>','float roughnessFactor=mix(roughness+.16*smoothstep(60.,900.,length(vViewPosition)),.85,foamA);')
  .replace('#include <normal_fragment_maps>',`float dv=length(vViewPosition),fd=1.-smoothstep(200.,1100.,dv);vec2 sl;vec2 e=vec2(.35,0.);vec3 a0=seaAt(wq,wdep,GQ.g,sl);float gz0=clamp((cameraPosition.y-wp.y)/dv*11.,.10,1.);
   if(GQ.g<36.&&GQ.g>-6.){vec4 gx=gr(wq+e.xy),gz=gr(wq+e.yx);float s0=pow(.5+.5*sin(shorePhase(GQ.g,wq)),3.),sx=pow(.5+.5*sin(shorePhase(gx.g,wq+e.xy)),3.),sz=pow(.5+.5*sin(shorePhase(gz.g,wq+e.yx)),3.);sl+=vec2(sx-s0,sz-s0)*(.24/e.x)*smoothstep(34.,5.,GQ.g)*smoothstep(0.,5.,GQ.g);}
   vec2 w1=texture2D(uWn,wq*.052+uT*vec2(.013,.008)).xy*2.-1.,w2=texture2D(uWn,wq*.16-uT*vec2(.019,-.024)).xy*2.-1.,w3=texture2D(uWn,wq*.55+uT*vec2(-.05,.045)).xy*2.-1.;float g0=.45+.55*gust(wq);
   sl=sl*fd+(w1*.10*fd+w2*.11*fd+w3*.13*(1.-smoothstep(12.,90.,dv)))*g0*(.6+.5*uW)+(texture2D(uWn,wq*.011+uT*.002).xy*2.-1.)*.045;sl*=gz0;normal=normalize((viewMatrix*vec4(normalize(vec3(-sl.x,1.,-sl.y)),0.)).xyz);`)
  .replace('#include <lights_fragment_begin>',T.ShaderChunk.lights_fragment_begin.replace('getDirectionalLightInfo( directionalLight, directLight );','getDirectionalLightInfo( directionalLight, directLight );directLight.color*=cShade;'))
  .replace('#include <opaque_fragment>',`{float fr=pow(1.-max(dot(normalize(vViewPosition),normal),0.),5.);diffuseColor.a=max(diffuseColor.a,min(1.,fr*1.6)*smoothstep(.0,.25,wdep));
   #if NUM_DIR_LIGHTS>0
   vec3 ld=directionalLights[0].direction;float th=pow(max(dot(normalize(vViewPosition),-ld),0.),3.);outgoingLight+=vec3(.02,.20,.18)*(max(a0.y,0.)*2.2*th+max(a0.y,0.)*.22)*cShade;
   #endif
   }\n#include <opaque_fragment>`)};
 const q=new T.Mesh(g,m);q.frustumCulled=false;q.renderOrder=1;return q}
// four ground heights in one repeating picture: soil with pebbles, wind-rippled sand, cracked rock, matted grass
function groundDetail(){const N=512,d=new Uint8Array(N*N*4),f1=fbm(901,8,5),f2=fbm(902,32,3),f3=fbm(903,16,4),R=rng(77);
 const cells=(n,seed)=>{const r=rng(seed),p=Float32Array.from({length:n*n*3},r);return(x,y)=>{x*=n;y*=n;const i=Math.floor(x),j=Math.floor(y);let a=9,b=9,id=0;for(let v=-1;v<2;v++)for(let u=-1;u<2;u++){const k=(((j+v)%n+n)%n*n+((i+u)%n+n)%n)*3,e=Math.hypot(i+u+p[k]-x,j+v+p[k+1]-y);if(e<a){b=a;a=e;id=p[k+2]}else if(e<b)b=e}return[a,b,id]}},peb=cells(22,5),pe2=cells(46,6),crk=cells(7,7),cr2=cells(19,8);
 const c=document.createElement('canvas');c.width=c.height=N;const g=c.getContext('2d');g.fillStyle='#4a4a4a';g.fillRect(0,0,N,N);g.lineCap='round';for(let i=0;i<9000;i++){const x=R()*N,y=R()*N,a=R()*6.28,l=8+R()*22,v=40+i/9000*150+R()*40|0;g.strokeStyle=`rgb(${v},${v},${v})`;g.lineWidth=.8+R()*1.2;for(const ox of[-N,0,N])for(const oy of[-N,0,N]){if(x+ox<-40||x+ox>N+40||y+oy<-40||y+oy>N+40)continue;g.beginPath();g.moveTo(x+ox,y+oy);g.quadraticCurveTo(x+ox+Math.cos(a)*l*.5,y+oy+Math.sin(a)*l*.5,x+ox+Math.cos(a+.6)*l,y+oy+Math.sin(a+.6)*l);g.stroke()}}const th=g.getImageData(0,0,N,N).data;
 for(let y=0;y<N;y++)for(let x=0;x<N;x++){const u=x/N,v=y/N,k=(y*N+x)*4,[a,,i]=peb(u,v),[a2,,i2]=pe2(u,v),[q,w]=crk(u+.02*f3(u*16,v*16),v+.02*f1(u*8,v*8)),[q2,w2]=cr2(u,v);
  const stone=Math.max(i>.55?Math.sqrt(Math.max(0,1-(a/(.18+.22*i))**2))*.75:0,i2>.5?Math.sqrt(Math.max(0,1-(a2/(.2+.2*i2))**2))*.45:0);d[k]=255*Math.min(1,.12+.5*f1(u*8,v*8)*f2(u*32,v*32)*1.7+stone*.62);
  d[k+1]=255*Math.min(1,Math.max(0,.5+.20*Math.sin((v*9+1.1*f1(u*8,v*8)+.35*f3(u*16,v*16))*6.283)*f1(u*8+3,v*8)+.55*(f2(u*32,v*32)-.5)+(R()-.5)*.16));
  d[k+2]=255*Math.min(1,Math.max(0,.18+.55*f1(u*8+5,v*8)+.32*Math.min(1,(w-q)*5)+.16*Math.min(1,(w2-q2)*5)-.25*(1-f3(u*16+7,v*16))));d[k+3]=th[k]}
 const t=new T.DataTexture(d,N,N);Object.assign(t,{wrapS:T.RepeatWrapping,wrapT:T.RepeatWrapping,minFilter:T.LinearMipmapLinearFilter,magFilter:T.LinearFilter,generateMipmaps:true,anisotropy:8,needsUpdate:true});return t}
// ground: matted grass, soil, sand and rock, each with its own relief; wet sand at the waterline, light patterns on the seabed
export function groundShader(tm){const gd=groundDetail();U.uGd={value:gd};tm.normalMap=null;tm.onBeforeCompile=s=>{Object.assign(s.uniforms,U);s.vertexShader='varying vec3 gp;varying float gs;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\ngp=position;gs=normal.y;');
 s.fragmentShader='uniform sampler2D uGd,uN;varying vec3 gp;varying float gs;float cShade,wet,gH;\n'+GN+CLOUD+WAVES+s.fragmentShader.replace('#include <map_fragment>',`vec2 jit=(texture2D(uN,gp.xz*.19).rg-.5)*.0016+(texture2D(uN,gp.xz*1.1).rg-.5)*.0008;vec4 sampledDiffuseColor=texture2D(map,vMapUv+jit);diffuseColor*=sampledDiffuseColor;cShade=cloudShade(gp);
  float dist=length(vViewPosition),n1=1.-smoothstep(8.,60.,dist);vec4 q1=texture2D(uN,gp.xz*.037),q2=texture2D(uN,gp.xz*.23),q3=texture2D(uN,gp.xz*.0071);
  float gr=smoothstep(.0,.045,diffuseColor.g-diffuseColor.r*.98),sand=smoothstep(.45,.62,diffuseColor.r)*(1.-gr),rock=smoothstep(.80,.60,gs+(q2.g-.5)*.16)*step(.6,gp.y);
  mat2 r1=mat2(.80,.60,-.60,.80);vec4 a=texture2D(uGd,gp.xz*.46),b=texture2D(uGd,r1*gp.xz*.137),e=texture2D(uGd,r1*gp.xz*1.31);
  vec3 lum=vec3(.33);float keep=dot(diffuseColor.rgb,lum);
  // soil: dark crumb between pale pebbles
  float so=a.r*.65+b.r*.35;vec3 soil=mix(vec3(.115,.083,.055),vec3(.40,.345,.265),smoothstep(.22,.85,so))*(.75+.5*q2.r);
  // grass bed seen between the blades, carrying the mapped colour at a distance
  vec3 turf=mix(vec3(.050,.068,.022),vec3(.225,.262,.085),a.a*.55+b.a*.45)*(.78+.5*q1.r);turf=mix(turf,vec3(.27,.225,.115)*(.6+.8*b.a),smoothstep(.55,.85,q1.g*.7+q2.r*.3)*.65);turf*=mix(vec3(1.),diffuseColor.rgb/vec3(.165,.246,.045),.35);
  float bare=smoothstep(.60,.80,q2.r*.75+a.r*.25)*(.35+.65*smoothstep(.4,.7,q1.b));
  // sand: pale coral grains with darker ripple troughs
  vec3 sd=diffuseColor.rgb*vec3(.98,1.,1.13)*(.74+.40*(a.g*.45+b.g*.55)+.10*(e.g-.5)*n1)*(.90+.2*q1.r);
  // tracks and packed earth keep the mapped colour, broken up by soil
  vec3 dirt=mix(diffuseColor.rgb*(.62+.62*so),soil,.30+.35*q2.g);
  vec3 col=mix(dirt,sd,sand);col=mix(col,mix(turf,soil*.8,bare),gr);
  // rock face, projected from the side
  vec2 rv=abs(dFdx(gp.x))+abs(dFdy(gp.x))>abs(dFdx(gp.z))+abs(dFdy(gp.z))?gp.xy:gp.zy;float rh=0.;if(rock>.01){/* weathered bank: uneven beds following the slope, broken by a few joints, with loose earth in the hollows */vec2 rw=rv+(q2.rg-.5)*1.3;vec4 k0=texture2D(uGd,rw*vec2(.045,.21)),k1=texture2D(uGd,rw*vec2(.17,.43)+.3),k2=texture2D(uGd,rv*vec2(.9,1.2)+.7);float bed=k0.g*.55+k1.g*.45,jt=texture2D(uGd,rw*vec2(.07,.10)+.6).b;rh=clamp(bed*.62+jt*.20+k2.r*.20+(q2.b-.5)*.3,0.,1.);vec3 rc=mix(vec3(.085,.075,.066),vec3(.40,.355,.30),smoothstep(.12,.82,rh))*(.75+.5*q2.b);rc=mix(rc,vec3(.33,.22,.13),smoothstep(.55,.8,q1.b)*.4);rc=mix(rc,soil*vec3(1.05,.98,.88),smoothstep(.50,.30,rh+(q2.r-.5)*.35)*.75);col=mix(col,rc,rock);}
  diffuseColor.rgb=col;gH=mix(mix(mix(so*.030,(a.g*.4+b.g*.9)*.022,sand),a.a*.011,gr),rh*.10,rock);
  float sw=swash(gp.xz);wet=(1.-smoothstep(sw+.02,.42+.12*q2.g,gp.y))*(1.-rock*.5);diffuseColor.rgb*=mix(1.,.52,wet*(.4+.6*sand+.2));
  // tide line: broken weed and shell litter
  float tl=smoothstep(.10,.0,abs(gp.y-.62-.35*(q2.g-.5)))*sand*smoothstep(.45,.75,b.r+.3*(e.r-.5));diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.13,.095,.06),tl*.7);
  if(gp.y<.3){float cz=max(sw-gp.y,0.);vec2 cp=gp.xz*.8;float c1=1.-abs(texture2D(uN,cp*.10+uT*.011).g-.5)*2.,c2=1.-abs(texture2D(uN,cp*.13-uT*.013+.4).g-.5)*2.;float ca=pow(min(c1,c2),7.)*exp(-cz*.32)*smoothstep(.02,.35,cz);float weed=smoothstep(.58,.76,texture2D(uN,gp.xz*.012).r*.7+q2.g*.3)*smoothstep(1.2,2.6,cz);diffuseColor.rgb=mix(diffuseColor.rgb*1.05,vec3(.045,.085,.045),weed*.8)*(1.+ca*2.6*cShade);}`)
 .replace('#include <normal_fragment_maps>',`{float f=1.-smoothstep(14.,46.+60.*rock,dist);if(f>.0){vec3 px=dFdx(-vViewPosition),py=dFdy(-vViewPosition),x1=cross(py,normal),x2=cross(normal,px);float dt=dot(px,x1);vec3 gd=sign(dt)*(dFdx(gH)*x1+dFdy(gH)*x2);normal=normalize(abs(dt)*normal-gd*f*(1.-.7*wet));}}`)
 .replace('#include <roughnessmap_fragment>','float roughnessFactor=mix(roughness,.24,wet*step(-.2,gp.y));').replace('#include <lights_physical_fragment>','#include <lights_physical_fragment>\nmaterial.specularColor*=mix(.45,1.,wet);material.specularF90=mix(.25,1.,wet);').replace('#include <lights_fragment_begin>',T.ShaderChunk.lights_fragment_begin.replace('getDirectionalLightInfo( directionalLight, directLight );','getDirectionalLightInfo( directionalLight, directLight );directLight.color*=cShade;'))}}
const FAR=170;
export function planter(scene){const cells=[],wide=[];const M=new T.Matrix4(),Q=new T.Quaternion(),Y=new T.Vector3(0,1,0),E=new T.Euler(),C=new T.Color();return{cells,
 plant(sp,list,cast=true){const by=new Map();for(const a of list){const k=Math.floor(a[0]/48)+','+Math.floor(a[2]/48);(by.get(k)||by.set(k,[]).get(k)).push(a)}for(const l of by.values()){const set=sp.lod.map(g=>{const I=new T.InstancedMesh(g,sp.m,l.length);l.forEach((a,i)=>{E.set((a[5]-.5)*.1,a[3],(a[5]*7%1-.5)*.1);M.compose(new T.Vector3(a[0],a[1],a[2]),Q.setFromEuler(E),new T.Vector3(a[4],a[4]*(.88+a[5]*.24),a[4]));I.setMatrixAt(i,M);I.setColorAt(i,C.setRGB(.86+.24*((a[5]*13)%1),.9+.16*a[5],.82+.22*((a[5]*5)%1)))});I.customDepthMaterial=sp.m.userData.depth;I.castShadow=cast;I.receiveShadow=true;I.computeBoundingSphere();scene.add(I);return I});set[1].castShadow=false;if(set[2])set[2].castShadow=false;cells.push({set,far:sp.far,c:set[0].boundingSphere.center,r:set[0].boundingSphere.radius*.6,R:set[0].boundingSphere.radius,max:sp.max||1e9})}
  // distant planting is also kept in wide sections, so far hillsides take a handful of draws
  if(!sp.max&&list.length>12){const W=new Map(),own=cells.slice(-by.size);let j=0;for(const l of by.values()){const a=l[0],k=Math.floor(a[0]/144)+','+Math.floor(a[2]/144);const e=W.get(k)||W.set(k,{l:[],c:[]}).get(k);e.l.push(...l);e.c.push(own[j++])}for(const e of W.values()){if(e.c.length<2)continue;const n=e.c.reduce((q,c)=>q+c.set[1].count,0),I=new T.InstancedMesh(sp.lod[2],sp.m,n);let i=0;const col=new T.Color();for(const c of e.c)for(let q=0;q<c.set[1].count;q++){c.set[1].getMatrixAt(q,M);I.setMatrixAt(i,M);c.set[1].getColorAt(q,col);I.setColorAt(i++,col)}I.receiveShadow=true;I.visible=false;I.computeBoundingSphere();scene.add(I);wide.push({I,cells:e.c,far:Math.max(sp.far,FAR)})}}},
 lod(p,see){for(const w of wide){const s=w.I.boundingSphere,on=w.cells.every(c=>Math.hypot(c.c.x-p.x,c.c.z-p.z)-c.r>=w.far);w.I.visible=on&&(!see||see(s.center,s.radius));for(const c of w.cells)c.w=on}for(const c of cells){if(c.w||see&&!see(c.c,c.R)){for(const s of c.set)s.visible=false;continue}const d=Math.hypot(c.c.x-p.x,c.c.z-p.z)-c.r,n=d<c.far;c.set[0].visible=n;const f=c.set[2]&&d>FAR;c.set[1].visible=!n&&!f&&d<c.max;if(c.set[2])c.set[2].visible=!n&&f}}}}
