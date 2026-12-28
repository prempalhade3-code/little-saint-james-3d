// Sky. Air colour is computed per pixel; clouds are a marched volume painted into a dome picture, one small tile per frame,
// so they have lit tops, dark flat bases and depth without costing the whole screen every frame.
import*as T from'three';import{U,GN,CLOUD}from'./surface.js';
const N=2048,K=8,MAP=`vec2 sky2uv(vec3 v){float e=asin(clamp(v.y,0.,1.))*.63662,r=1.-pow(e,.75);return .5+.495*r*v.xz/max(length(v.xz),1e-5);}
vec3 uv2sky(vec2 p){p=(p-.5)/.495;float r=min(length(p),1.),e=pow(1.-r,1.33333)*1.5708;return vec3(p/max(r,1e-5)*cos(e),sin(e)).xzy;}\n`;
const AIR=`vec3 airCol(vec3 v){float y=max(v.y,0.),s=max(dot(v,uSun),0.),air=exp(-y*4.2);vec3 c=mix(vec3(.070,.185,.43),vec3(.40,.585,.76),pow(air,1.1));c=mix(c,vec3(.70,.765,.80),pow(air,6.)*.62);c=mix(c,vec3(.80,.80,.76),pow(air,26.)*.45);return c+vec3(1.,.86,.64)*(pow(s,5.)*.075+pow(s,48.)*.15);}\n`;
export function makeSky(){const opt={depthBuffer:false,generateMipmaps:false,minFilter:T.LinearFilter,magFilter:T.LinearFilter};let A=new T.WebGLRenderTarget(N,N,opt),B=new T.WebGLRenderTarget(N,N,opt);
 const uc={value:A.texture},tA={value:0},tB={value:0};
 const paint=new T.ShaderMaterial({depthTest:false,depthWrite:false,uniforms:{...U,tB},vertexShader:'varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}',fragmentShader:`varying vec2 u;uniform float tB;${GN}${CLOUD}${MAP}
  float fb(vec2 p,int n){float a=.5,s=0.;for(int i=0;i<6;i++){if(i>=n)break;s+=a*vn(p);p=p*2.03+17.;a*=.5;}return s+a;}
  // cloud matter at a point: a flat base, billows that shrink with height
  float dens(vec2 q,float h,int n){float top=uCov-.005+.27*h*h+.10*h+.05*smoothstep(.10,.0,h);float b=fb(q,n);b+=(vn(q*9.+h*6.)-.5)*.07+(vn(q*23.-h*11.)-.5)*.042+(n>4?(vn(q*51.+h*19.)-.5)*.024:0.);return smoothstep(top,top+.075,b);}
  void main(){vec3 v=uv2sky(u);float y=v.y;vec2 drift=tB*vec2(.0042,.0021),q=v.xz/(y+.16)*1.25+drift,st=v.xz/(y+.16)*.17;float s=max(dot(v,uSun),0.);
   vec3 c=vec3(0.);float T1=1.;const int S=18;float j=fract(sin(dot(u,vec2(12.98,78.23))*2048.)*43758.5);
   for(int i=0;i<S;i++){float h=(float(i)+j)/float(S);vec2 p=q+st*h;float d=dens(p,h,6);if(d<.01)continue;
    float o=dens(p+uSun.xz*.055,h+.12,4)*.9+dens(p+uSun.xz*.13,h+.28,3)*.8+dens(p+uSun.xz*.26,h+.5,3)*.6;float lit=.09+.91*exp(-o*1.15),pw=1.-exp(-d*3.);
    vec3 k=vec3(1.95,1.86,1.72)*lit*(.55+.45*pw)*(1.+1.6*pow(s,12.)*(1.-d))+mix(vec3(.46,.53,.63),vec3(.74,.82,.92),h)*.66;float a=1.-exp(-d*.62);c+=T1*a*k;T1*=1.-a;if(T1<.02)break;}
   float a=1.-T1;
   // thin ice cloud far above
   vec2 h=v.xz/(y+.3);float ci=fb(h*vec2(1.6,5.2)+tB*.003,5)*fb(h*vec2(4.,1.9)+4.,4);ci=smoothstep(.20,.44,ci)*.30*smoothstep(.06,.35,y);c+=T1*ci*vec3(.95,.97,1.);a+=T1*ci;
   float f=smoothstep(.008,.085,y);gl_FragColor=vec4(sqrt(clamp(c*f/2.5,0.,1.)),a*f);}`});
 const ps=new T.Scene(),pc=new T.Camera(),qm=new T.Mesh(new T.PlaneGeometry(2,2),paint);qm.frustumCulled=false;ps.add(qm);
 const dome=new T.Mesh(new T.SphereGeometry(9000,48,32),new T.ShaderMaterial({side:T.BackSide,depthWrite:false,fog:false,uniforms:{...U,uc,tA},vertexShader:'varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:`varying vec3 d;uniform sampler2D uc;uniform float tA;${GN}${MAP}${AIR}
  void main(){vec3 v=normalize(d);vec3 c=airCol(v);float s=max(dot(v,uSun),0.);if(v.y>0.){vec2 sh=(uT-tA)*vec2(.0042,.0021)*(v.y+.16)/1.25;vec4 k=texture2D(uc,sky2uv(normalize(vec3(v.x+sh.x,v.y,v.z+sh.y))));vec3 kc=k.rgb*k.rgb*2.5;float far=exp(-v.y*9.);kc=mix(kc,c*k.a,far*.62);c+=vec3(1.,.9,.72)*pow(s,2600.)*26.*(1.-k.a);c=c*(1.-k.a)+kc;}gl_FragColor=vec4(c,1.);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
  }`}));
 let tile=0;const tiles=(r,n)=>{const keep=r.getRenderTarget(),sh=r.shadowMap.needsUpdate,au=r.autoClear;r.autoClear=false;r.shadowMap.needsUpdate=false;for(let i=0;i<n;i++){if(tile===0)tB.value=U.uT.value;const x=tile%K,y=tile/K|0,w=N/K;B.scissorTest=true;B.scissor.set(x*w,y*w,w,w);r.setRenderTarget(B);r.render(ps,pc);if(++tile===K*K){tile=0;[A,B]=[B,A];uc.value=A.texture;tA.value=tB.value}}r.setRenderTarget(keep);r.autoClear=au;r.shadowMap.needsUpdate=sh};
 dome.paint=tiles;dome.tiles=K*K;return dome}
