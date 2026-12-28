// Shared surface shading: large-scale variation, fine wear, drifting cloud shade, daylight from real openings, wind.
import*as T from'three';import{rng,fbm}from'./textures.js';
// one colour response for the whole picture: a film-like curve with a little more depth and richness than the neutral default
{const k='color = agxDefaultContrastApprox( color );',c=T.ShaderChunk.tonemapping_pars_fragment;if(!c.includes(k))console.warn('tone curve not found');T.ShaderChunk.tonemapping_pars_fragment=c.replace(k,k+'\n\tcolor = pow( max( color, vec3( 0.0 ) ), vec3( 1.16 ) );\n\tcolor = mix( vec3( dot( color, vec3( 0.2126, 0.7152, 0.0722 ) ) ), color, 1.24 );')}
const N=256,d=new Uint8Array(N*N*4),A=fbm(301,8,4),B=fbm(302,16,3),C=fbm(303,64,2),S=fbm(304,8,3),st=(v,k)=>Math.max(0,Math.min(255,((v-.5)*k+.5)*255));
for(let y=0;y<N;y++)for(let x=0;x<N;x++){const u=x/N,v=y/N,i=(y*N+x)*4;d[i]=st(A(u*8,v*8),2);d[i+1]=st(B(u*16,v*16),2);d[i+2]=st(C(u*64,v*64),1.6);d[i+3]=st(S(u*8,v*128),2)}
const tex=new T.DataTexture(d,N,N);Object.assign(tex,{wrapS:T.RepeatWrapping,wrapT:T.RepeatWrapping,minFilter:T.LinearMipmapLinearFilter,magFilter:T.LinearFilter,generateMipmaps:true,anisotropy:4,needsUpdate:true});
// random lattice: the sky, the cloud shade on the ground and the sound of the wind all read the same field
const LR=rng(77),lat=Float32Array.from({length:4096},LR),lh=new Uint16Array(4096*4);for(let i=0;i<4096;i++)for(let c=0;c<4;c++)lh[i*4+c]=T.DataUtils.toHalfFloat(lat[i]);
const lt=new T.DataTexture(lh,64,64,T.RGBAFormat,T.HalfFloatType);Object.assign(lt,{wrapS:T.RepeatWrapping,wrapT:T.RepeatWrapping,minFilter:T.LinearFilter,magFilter:T.LinearFilter,needsUpdate:true});
const NP=12;
export const U={uT:{value:0},uN:{value:tex},uL:{value:lt},uSun:{value:new T.Vector3(0,1,0)},uCov:{value:.55},uW:{value:.7},uPA:{value:Array.from({length:NP},()=>new T.Vector4())},uPB:{value:Array.from({length:NP},()=>new T.Vector4())},uPC:{value:Array.from({length:NP},()=>new T.Vector3())},uIn:{value:2.75},uRm:{value:new T.Vector4(0,0,-1,-1)},uRr:{value:new T.Vector4(0,1,0,1)}};
export const GN=`uniform sampler2D uL;uniform float uT,uCov,uW;uniform vec3 uSun;
float vn(vec2 p){vec2 i=floor(p),f=p-i;f=f*f*(3.-2.*f);return texture2D(uL,(i+f+.5)/64.).r;}
float gust(vec2 p){return .25+1.1*vn(p*.021-uT*vec2(.21,.13));}
`;
export const CLOUD=`float cl3(vec2 p){float s=.5*vn(p);p=p*2.03+17.;s+=.25*vn(p);p=p*2.03+17.;return s+.125*vn(p)+.055;}
vec2 cdrift(){return uT*vec2(.0042,.0021);}
float cloudShade(vec3 w){vec2 q=(uSun.xz/(uSun.y+.16))*1.25+w.xz*.0021+cdrift();return 1.-.62*smoothstep(uCov-.02,uCov+.15,cl3(q));}
`;
const n1=(x,y)=>{const i=Math.floor(x),j=Math.floor(y),s=t=>t*t*(3-2*t),u=s(x-i),v=s(y-j),g=(a,b)=>lat[((b%64)+64)%64*64+((a%64)+64)%64];return(g(i,j)*(1-u)+g(i+1,j)*u)*(1-v)+(g(i,j+1)*(1-u)+g(i+1,j+1)*u)*v};
export const latAt=n1;
export const gustAt=(x,z)=>.25+1.1*n1(x*.021-U.uT.value*.21,z*.021-U.uT.value*.13);
export const shadeAt=(x,z)=>{const s=U.uSun.value,t=U.uT.value;let p=s.x/(s.y+.16)*1.25+x*.0021+t*.0042,q=s.z/(s.y+.16)*1.25+z*.0021+t*.0021,v=.5*n1(p,q);p=p*2.03+17;q=q*2.03+17;v+=.25*n1(p,q);p=p*2.03+17;q=q*2.03+17;v+=.125*n1(p,q)+.055;const c=U.uCov.value,k=Math.max(0,Math.min(1,(v-c+.02)/.17));return 1-.62*k*k*(3-2*k)};
const LB=T.ShaderChunk.lights_fragment_begin.replace('getDirectionalLightInfo( directionalLight, directLight );','getDirectionalLightInfo( directionalLight, directLight );directLight.color*=cShade;');
// o: macro colour variation, rough variation, bump, streak rain marks, inside, leaf translucency, extra hooks
export function enrich(m,o={}){if(m.userData.rich)return m;m.userData.rich=1;const a=o.macro??.12,ro=o.rough??.3,b=o.bump??.25,prev=m.onBeforeCompile;const f=v=>Number(v).toFixed(4);
 m.onBeforeCompile=(s,r)=>{prev?.call(m,s,r);Object.assign(s.uniforms,U);
  if(o.vert)s.vertexShader=GN+s.vertexShader.replace('#include <begin_vertex>',o.vert);
  s.fragmentShader='uniform sampler2D uN;'+GN+CLOUD+(o.inside?`uniform vec4 uPA[${NP}],uPB[${NP}];uniform vec3 uPC[${NP}];uniform float uIn;uniform vec4 uRm,uRr;`:o.splash?'uniform sampler2D uGr;':'')+'\nvec2 sq;vec3 sw;float cShade;\n'+s.fragmentShader
  .replace('#include <map_fragment>',`#include <map_fragment>
   sw=cameraPosition+(vec4(-vViewPosition,0.)*viewMatrix).xyz;{vec3 g=abs(normalize((vec4(cross(dFdx(vViewPosition),dFdy(vViewPosition)),0.)*viewMatrix).xyz));sq=g.y>.6?sw.xz:g.x>.7?sw.zy:sw.xy;
   float m1=texture2D(uN,sq*.31).r,m2=texture2D(uN,sq*1.7+.3).g;diffuseColor.rgb*=1.+(m1-.5)*${f(a)}+(m2-.5)*${f(a*.7)};
   ${o.streak?`float sk=texture2D(uN,vec2(sq.x*.9,sq.y*.05)).g*(1.-g.y);diffuseColor.rgb*=1.-smoothstep(.52,.95,sk)*${f(o.streak)};`:''}${o.splash?`{float gd=sw.y-texture2D(uGr,(sw.xz+480.)/960.).r,w=1.-g.y,s1=(1.-smoothstep(.02,.34+.55*m1,gd))*w*step(-.6,gd);diffuseColor.rgb*=mix(vec3(1.),vec3(.60,.53,.43),s1*(.45+.45*m2));diffuseColor.rgb*=1.-(1.-smoothstep(.0,.09,gd))*w*.35;diffuseColor.rgb*=1.-smoothstep(.56,.8,m2*.6+m1*.4)*g.y*.16;}`:''}}cShade=${o.inside?'1.':'cloudShade(sw)'};`)
  .replace('#include <roughnessmap_fragment>',`#include <roughnessmap_fragment>
   roughnessFactor=clamp(roughnessFactor*(1.+(texture2D(uN,sq*2.3).a-.5)*${f(ro)}+(texture2D(uN,sq*.7).g-.5)*${f(ro)}),.03,1.);`)
  .replace('#include <normal_fragment_maps>',`#include <normal_fragment_maps>
   ${b?`{float fd=1.-smoothstep(2.,9.,length(vViewPosition));if(fd>0.){vec2 e=vec2(.0022,0.),h=sq*${f(o.scale||1.6)};float c0=texture2D(uN,h).b,cx=texture2D(uN,h+e).b,cy=texture2D(uN,h+e.yx).b;vec3 t1=normalize(dFdx(vViewPosition)),t2=normalize(cross(normal,t1));normal=normalize(normal+fd*${f(b)}*((c0-cx)*t1+(c0-cy)*t2));}}`:''}`)
  .replace('#include <lights_fragment_begin>',LB)
  .replace('#include <lights_fragment_end>',`#include <lights_fragment_end>
   ${o.leaf?`#if NUM_DIR_LIGHTS>0
   {vec3 sv=directionalLights[0].direction;float bk=max(dot(-geometryNormal,sv),0.),fw=pow(max(dot(-geometryViewDir,sv),0.),6.);reflectedLight.directDiffuse+=diffuseColor.rgb*vec3(1.05,1.12,.55)*directionalLights[0].color*cShade*(bk*.16+fw*.07);}
   #endif`:''}
   ${o.inside?`{vec3 wn=normalize((vec4(normal,0.)*viewMatrix).xyz),pg=vec3(0.);for(int i=0;i<${NP};i++){vec3 l=uPA[i].xyz-sw;float d2=dot(l,l)+.02;l/=sqrt(d2);float cs=uPB[i].w>.5?abs(dot(l,uPB[i].xyz)):.8;pg+=uPC[i]*uPA[i].w*cs*max(dot(wn,l)*.78+.22,0.)/(d2*3.14+uPA[i].w);}reflectedLight.indirectDiffuse+=pg*material.diffuseColor*uIn;
    // soft falloff towards corners, skirtings and ceiling edges, worked out from the shape of the room you are in; light coming up off the floor is a little warmer
    vec2 rd=sw.xz-uRm.xy;vec3 rp=vec3(rd.x*uRr.y-rd.y*uRr.x,sw.y,rd.x*uRr.x+rd.y*uRr.y),rn=vec3(wn.x*uRr.y-wn.z*uRr.x,wn.y,wn.x*uRr.x+wn.z*uRr.y);vec2 rw=uRm.zw-abs(rp.xz);if(min(rw.x,rw.y)>-.5&&rp.y>uRr.z-.5&&rp.y<uRr.w+.5){vec3 oc=vec3(exp(-max(rw.x,0.)*2.1),exp(-max(rp.y-uRr.z-.3,0.)*2.3)+.6*exp(-max(uRr.w-rp.y,0.)*2.),exp(-max(rw.y,0.)*2.1))*(1.-abs(rn));reflectedLight.indirectDiffuse*=clamp(1.-.40*(oc.x+oc.y+oc.z),.35,1.)*mix(vec3(1.),wn.y<-.5?vec3(.94,.90,.83):vec3(1.03,1.,.95),.8);}}`:''}`)};
 m.customProgramCacheKey=()=>JSON.stringify(o)+(prev?prev.toString().length:'');return m}
// openings and lamps: the nearest ones light the rooms
export const ports=[];
export function lightRooms(p,dt,sunk){const c=[];for(const q of ports){const dx=q.p.x-p.x,dy=q.p.y-p.y,dz=q.p.z-p.z,d=Math.hypot(dx,dy*2.2,dz);if(d<17)c.push([d,q])}c.sort((a,b)=>a[0]-b[0]);
 for(let i=0;i<NP;i++){const e=c[i],A=U.uPA.value[i],B=U.uPB.value[i],C=U.uPC.value[i];if(!e){C.set(0,0,0);A.set(0,-999,0,.01);continue}const q=e[1],last=c[NP]?.[0]??17,f=Math.min(1,Math.max(0,(Math.min(17,last)-e[0])/3.5));A.set(q.p.x,q.p.y,q.p.z,q.a);B.set(q.n.x,q.n.y,q.n.z,q.lamp?0:1);C.copy(q.c).multiplyScalar(f*(q.lamp?1:sunk))}return c.length}
