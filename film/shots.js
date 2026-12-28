// The film, shot by shot. p: camera path, t: what it looks at, times in seconds. Rooms use rm(room,u,v,height).
const S=window.SHOTS,K=window.LOOK,h=(x,z,y)=>[x,A.world.height(x,z)+y,z],door=(i,a,b)=>{const d=A.kit.doors[i];return[d.pos.x,d.pos.z,a,b]};
for(const k in S)delete S[k];
const loc=(x,z,y)=>[128+x*.9701-z*.2426,15.62+y,-277+x*.2426+z*.9701],warm=[1,.70,.42],ice=[.62,.80,1],key=(p,t,i,c=warm,r=.5,a=.8)=>({p,t,i,c,r,a});
const cold={Z:[.030,.060,.105],H:[.27,.32,.38],CL:[1.45,1.12,.86],CA:[.44,.47,.56],wb:[.95,1,1.07],sh:[-.010,.004,.020],hi:[.010,.004,-.010],sat:.92,cov:.47};
K.dusk={...cold};K.air={...cold,az:235,el:15,hmist:.0016,hfall:8,fogD:.00028};
K.sea={...cold,el:7,ex:.62,bl:.12,con:1.42,cov:.45,sunC:[1,.62,.36],hmist:.0011,hfall:9,amb:[.10,.12,.16],H:[.25,.31,.38],K:[.8,.5,.32],vig:.55};
K.end={...cold,el:5,ex:.95,cov:.44,sunC:[1,.55,.30],H:[.22,.27,.35],K:[.85,.45,.27],hmist:.0024,hfall:9,vig:.55};
const R=K.room,room=o=>({...R,...cold,cov:.5,...o});K.in=room({});
Object.assign(S,{
s01:{dur:5,look:'sea',shadow:300,ao:false,fov:34,p:[[700,3.2,610],[560,3.6,480]],t:[[0,22,-20],[0,24,-20]],ease:'lin',fade:t=>Math.pow(Math.min(1,Math.max(0,(t-.9)/3.4)),1.1)*Math.min(1,(5-t)/.12)},
s02:{dur:5,look:'air',light:{az:228,el:16},shadow:420,shadowAt:[0,0,-20],seeAll:1,ao:false,fov:[39,37],p:[[650,205,-560],[505,150,-590],[322,86,-515]],t:[[0,4,-10],[35,2,-70],[74,4,-150]],ease:'soft'},
s03:{dur:2.5,look:'air',shadow:200,seeAll:1,ao:false,fov:42,p:[[-250,14,-200],[-160,11,-172],[-60,12,-164]],t:[[-110,1,-130],[-5,2,-150],[80,9,-235]],ease:'lin',roll:[-4,3]},
s04:{dur:5,look:'air',shadow:150,shadowAt:[110,14,-290],seeAll:1,ao:false,fov:[40,44],p:[[238,66,-392],[215,50,-335],[172,41,-272]],t:[[108,12,-296],[112,14,-290],[112,16,-292]]},
s05:{dur:2.5,look:'dusk',shadow:70,fov:[42,46],p:[h(154,-253.5,.75),h(144.5,-257.8,1.15)],t:[[124,18.4,-282],[122,18.8,-286]],ease:'lin'},
s06:{dur:2.5,look:'dusk',light:{az:262,el:14},shadow:80,fov:42,p:[[47,12,-232],[57,11.8,-240]],t:[[80,12,-254],[80.5,12.3,-254]],ease:'lin'},
s07:{dur:1.25,look:'dusk',light:{az:250},shadow:80,fov:38,p:[h(212,46,.8),h(209,42,1.0)],t:[[193,9.8,26],[193,10.4,26]],ease:'lin'},
s07b:{dur:1.25,look:'dusk',shadow:90,fov:44,p:[[17,33,63],[11,32.2,62]],t:[[-14,30.5,46],[-14,30.8,45]],ease:'lin'},
s08:{dur:5,look:'dusk',light:{az:222},nb:.07,shadow:55,fov:[42,33],p:[h(-261,195,1.3),h(-270,202.5,3.4),h(-279.5,211.3,1.75)],t:[[-285,43,221],[-286,42,221],[-286,39.9,222]],doors:[[-286,222.1,0,1,2]],doorAt:3.0,doorDur:2.6},
s09:{dur:2.5,look:'in',light:{az:200,el:14},shadow:26,fov:[50,46],p:[rm(7,.72,-.82,1.35),rm(7,.55,-.62,1.35)],t:[rm(7,-.25,1,1.6),rm(7,-.2,1,1.6)],doors:[[-286,222.1,.05,1,2]],doorDur:1.9},
s10:{dur:3.75,look:'in',light:{az:205,el:20},shadow:26,fov:46,p:[rm(4,.5,.62,1.4),rm(4,.12,.6,1.25)],t:[rm(4,-1,.12,1.25),rm(4,-1,.1,1.25)],keys:[key(rm(4,-.35,-1.5,3.0),rm(4,-.6,.2,.5),80,ice,.6),key(rm(4,-.75,.62,2.3),rm(4,-.8,.2,.6),14)],doors:[door(18,1,1),door(19,1,1),door(20,1,1)]},
s10b:{dur:1.25,look:'in',shadow:26,fov:34,p:[rm(4,.2,-.5,1.0),rm(4,.32,-.46,1.0)],t:[rm(4,1,.1,1.2),rm(4,1,.1,1.2)],keys:[key(rm(4,.55,-.8,2.6),rm(4,1,.1,1),22)],ease:'lin'},
s11:{dur:5,mirror:[100.13,17.1,-306.9],look:'in',light:{ex:2.75},keys:[key(rm(11,-.97,.62,1.25),rm(11,-.6,0,.4),7,warm,.12,1.1),key(rm(11,-.97,-.62,1.25),rm(11,-.6,.1,.4),7,warm,.12,1.1)],shadow:26,fov:[46,40],p:[[100.2,17.12,-308.5],[100.12,17.1,-306.2],[98.35,17.02,-304.4]],t:[rm(11,-.8,.3,1.1),rm(11,-1,.2,1.0),rm(11,-1,.1,1)]},
s12:{dur:2.5,look:'in',shadow:26,fov:44,p:[rm(14,.8,.72,1.35),rm(14,.5,.8,1.25)],t:[rm(14,-.6,-.2,.8),rm(14,-.6,-.1,.8)],keys:[key(rm(14,.2,.3,3.2),rm(14,-.2,-.2,.4),26)]},
s13:{dur:2.5,look:'in',shadow:26,fov:50,p:[rm(16,.62,.42,1.55),rm(16,.36,.3,1.5)],t:[rm(16,-.7,-.35,1.5),rm(16,-.7,-.45,1.5)],ease:'lin',keys:[key(rm(16,.3,-.2,4.2),rm(16,-.1,-.3,.4),46)]},
s13b:{dur:2.5,look:'in',shadow:26,fov:44,p:[rm(16,-.86,.76,1.5),rm(16,-.66,.72,1.45)],t:[rm(16,.5,-.5,1.5),rm(16,.5,-.45,1.5)],keys:[key(rm(16,.1,.1,4.2),rm(16,-.2,.4,.6),46)]},
s14:{dur:2.5,look:'in',light:{room:.12,port:.32,ex:2.5,az:205,el:19,sunI:8},shadow:26,fov:46,p:[rm(2,.74,-.72,1.5),rm(2,.45,-.42,1.35)],t:[rm(2,-.15,.6,.95),rm(2,-.15,.65,.9)],doors:[door(8,1,1),door(9,1,1)],keys:[key(rm(2,-.75,-.3,2.0),rm(2,0,.6,.6),14)]},
s15:{dur:2.5,look:'in',shadow:26,fov:[46,38],p:[rm(17,-.85,-.9,1.7),rm(17,-.55,-.7,1.45)],t:[rm(17,.3,.2,1),rm(17,.3,.2,1)],keys:[key(rm(17,.35,.1,2.7),rm(17,.1,-.05,.5),20,[.85,.95,1],.15,.75)]},
s16:{dur:1.25,look:'in',light:{room:.12,port:.32,ex:2.1,az:205,el:19,sunI:8},shadow:26,fov:46,p:[rm(0,.7,-.7,1.3),rm(0,.5,-.5,1.25)],t:[rm(0,-.3,.6,.9),rm(0,-.3,.6,.9)],doors:[door(2,1,1)],ease:'lin',keys:[key(rm(0,.75,.55,1.9),rm(0,-.2,.6,.6),9)]},
s19:{dur:1.25,look:'in',light:{room:.12,port:.36,ex:2.5,az:268,el:17,sunI:8},shadow:26,fov:48,p:[rm(21,-.8,.8,1.5),rm(21,-.6,.68,1.4)],t:[rm(21,.4,-.2,1.2),rm(21,.4,-.2,1.2)],doors:[door(51,1,1),door(52,1,1)],ease:'lin',keys:[key(rm(21,-.9,.2,2.3),rm(21,-.1,.3,.4),18)]},
s17:{dur:1.25,look:'in',shadow:26,fov:44,p:[rm(13,-.7,.85,1.5),rm(13,-.4,.6,1.5)],t:[rm(13,.4,-.9,1.3),rm(13,.4,-.9,1.3)],ease:'lin'},
s20:{dur:1.25,look:'in',light:{room:.15,port:.5,ex:2.2},shadow:26,fov:48,p:[rm(5,.46,.52,1.5),rm(5,.34,.42,1.45)],t:[rm(5,-.3,-.5,1.3),rm(5,-.3,-.5,1.3)],ease:'lin',keys:[key(rm(5,0,.1,2.5),rm(5,0,-.2,.6),12)]},
s18:{dur:5,look:'end',shadow:420,shadowAt:[0,0,-20],seeAll:1,ao:false,fov:40,p:[[430,95,400],[560,130,500],[720,180,600]],t:[[20,8,-20],[0,0,-40]],ease:'in',fade:(t,d)=>Math.min(1,Math.max(0,(d-t-.1)/2.1))}});
for(const k in S)S[k].n??=/^s(0[1-8]|18)/.test(k)?10:14;
window.ORDER='s01 s02 s03 s04 s05 s06 s07 s07b s08 s09 s10 s10b s11 s12 s17 s20 s13 s13b s14 s16 s19 s15 s18'.split(' ');
// three moments of each shot
window.look3=async(n,ids,f=[.03,.5,.97],w=640,q=4)=>F.sheet(n,ids.flatMap(i=>f.map(k=>[S[i],k])),f.length,w,Math.round(w*9/16),q);
export{};
