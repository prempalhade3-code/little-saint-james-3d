import * as T from 'three';import{rng,noise,fbm,normals}from'./noise.js';export{rng,noise,fbm};
export const normalFrom=(h,N,k)=>fin(new T.DataTexture(normals(h,N,k),N,N),false);
export function fin(t,srgb=true){t.wrapS=t.wrapT=T.RepeatWrapping;t.anisotropy=8;t.generateMipmaps=true;t.minFilter=T.LinearMipmapLinearFilter;t.magFilter=T.LinearFilter;if(srgb)t.colorSpace=T.SRGBColorSpace;t.needsUpdate=true;return t}

