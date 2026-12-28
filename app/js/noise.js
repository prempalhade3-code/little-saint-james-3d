// repeating noise and helpers with no dependencies, so background workers can use them too
export function rng(s){return()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}}
// periodic value noise in [0,1]
export function noise(seed,per){const r=rng(seed),g=Float32Array.from({length:per*per},r),s=t=>t*t*(3-2*t);
 return(x,y)=>{x=(x%per+per)%per;y=(y%per+per)%per;const i=x|0,j=y|0,u=s(x-i),v=s(y-j),a=(p,q)=>g[(q%per)*per+p%per];
 return(a(i,j)*(1-u)+a(i+1,j)*u)*(1-v)+(a(i,j+1)*(1-u)+a(i+1,j+1)*u)*v}}
export function fbm(seed,per,oct=4){const n=Array.from({length:oct},(_,i)=>noise(seed+i*17,per<<i));return(x,y)=>{let a=.5,s=0,t=0;for(let i=0;i<oct;i++){s+=a*n[i](x*(1<<i),y*(1<<i));t+=a;a/=2}return s/t}}
// the same repeating noise held as a table: every finish reads it, so start-up does not recompute it per pixel
export function fbmTable(seed,per,oct,N){const f=fbm(seed,per,oct),t=new Float32Array(N*N),k=N/per;for(let y=0;y<N;y++)for(let x=0;x<N;x++)t[y*N+x]=f(x/k,y/k);const m=N-1;return(x,y)=>{x*=k;y*=k;const i=Math.floor(x),j=Math.floor(y),a=x-i,b=y-j,i0=i&m,i1=i+1&m,j0=(j&m)*N,j1=(j+1&m)*N,p=t[j0+i0],q=t[j1+i0];return(p+(t[j0+i1]-p)*a)*(1-b)+(q+(t[j1+i1]-q)*a)*b}}
// height field -> tileable normal map, as bytes
export function normals(h,N,k){const d=new Uint8Array(N*N*4),m=N-1,pow=(N&m)===0,w=pow?a=>a&m:a=>(a+N)%N;for(let y=0;y<N;y++){const u=w(y-1)*N,v=w(y+1)*N,o=y*N;for(let x=0;x<N;x++){const nx=(h[o+w(x-1)]-h[o+w(x+1)])*k,ny=(h[u+x]-h[v+x])*k,l=1/Math.hypot(nx,ny,1),i=(o+x)*4;d[i]=(nx*l*.5+.5)*255;d[i+1]=(-ny*l*.5+.5)*255;d[i+2]=(l*.5+.5)*255;d[i+3]=255}}return d}
// one painted finish: colour, normals and (if asked) roughness
export function bake(N,f,o={}){const d=new Uint8Array(N*N*4),h=new Float32Array(N*N),ro=o.rough?new Uint8Array(N*N*4):null;for(let y=0;y<N;y++)for(let x=0;x<N;x++){const a=f(x/N,y/N),k=(y*N+x);d[k*4]=a[0];d[k*4+1]=a[1];d[k*4+2]=a[2];d[k*4+3]=255;h[k]=a[3]||0;if(ro){ro[k*4+1]=a[4]*255;ro[k*4+3]=255}}return[d,normals(h,N,o.k||4),ro]}
