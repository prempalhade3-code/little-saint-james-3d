// background painter: runs the same finish rules; asks for the next finish whenever it is free
import{bake}from'./noise.js';import{materials}from'./finishes.js';
const any=new Proxy(function(){},{get:(t,p)=>p===Symbol.toPrimitive?()=>0:any,construct:()=>any,apply:()=>any,set:()=>true}),list=[];
materials(any,(N,f,size,o={})=>{list.push([N,f,o]);return any});postMessage(null);
onmessage=e=>{const id=e.data,b=bake(...list[id]);postMessage([id,...b],b.filter(Boolean).map(q=>q.buffer))};
