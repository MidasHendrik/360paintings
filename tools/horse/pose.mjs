// The horses of the world: colours, hair, pose. The same numbers as the world: F, HZ, E
export const F=900,HZ=200,E=1.65;export const at=(x,y,d,r)=>{const p=[(x-500)/F*d,E+(HZ-y)/F*d,-d];if(r!==undefined)p.push(r);return p};
const OR=[.808,.392,.182],OL=[.815,.420,.172],RD=[.745,.375,.360],PL=[.315,.110,.150],PV=[.40,.20,.38],NV=[.14,.17,.42],NV2=[.24,.30,.60],WH=[.93,.92,.90],GR=[.62,.56,.60];
// poses.json: worked out by solve.mjs from the painting. Colours and hair are written here
import fs from'node:fs';const Z=(()=>{try{return JSON.parse(fs.readFileSync(new URL('./poses.json',import.meta.url)))}catch{return{}}})();
export const H={
S:{coat:OR,dark:PL,hoof:[.36,.20,.27],muzzle:[.80,.74,.76],leg:1.12,q:{},head:{h:1},blaze:.04,mane:{side:1,len:.40,n:210,r:.0115,c:[NV,NV2]},forelock:{len:.24,c:[NV,NV2]},
 tail:[[-1.60,1.425,0,.030],[-1.68,1.37,0,.042],[-1.735,1.22,0,.055],[-1.75,1.00,0,.065],[-1.74,.75,0,.070],[-1.73,.52,0,.055],[-1.73,.36,0,.015]],tailc:[PL,PV]}};
// a tail in the picture: x, y and how far behind the root, thickness; worked back to the space of the horse in make.mjs
H.L={...Z.L,coat:OR,dark:PL,hoof:[.36,.20,.27],muzzle:[.80,.74,.76],leg:1.28,head:{h:1.02,ear:[-.72,.60,.30]},blaze:.046,legs:{hl:{darkFrom:2},fr:{darkFrom:2},fl:{darkFrom:3}},
 mane:{side:-1,len:.34,n:190,r:.0115,from:.38,c:[NV,NV2]},forelock:{len:.22,c:[NV,NV2]},
 tailP:[[104,284,0,.034],[86,300,.05,.052],[77,330,.08,.072],[82,366,.10,.088],[104,398,.12,.098],[136,418,.14,.094],[162,438,.16,.066],[162,464,.17,.014]],tailc:[PL,PV],tn:110};
H.M={...Z.M,coat:RD,dark:[.60,.36,.40],hoof:GR,muzzle:[.66,.33,.33],leg:1.22,head:{h:1.05,ear:[-.70,.62,.34]},
 mane:{side:-1,len:.34,n:180,r:.0115,from:.44,c:[PL,[.46,.18,.24]]},forelock:{len:.18,c:[PL,[.46,.18,.24]]},
 tailP:[[402,204,0,.032],[388,216,-.02,.044],[380,246,-.02,.058],[379,284,-.02,.064],[382,322,-.01,.060],[386,356,0,.014]],tailc:[PL,[.46,.18,.26]],tn:90};
H.R={...Z.R,coat:OL,dark:OR,hoof:[.30,.17,.24],muzzle:[.70,.36,.24],leg:1.26,head:{h:1.02,ear:[-.62,.55,.55]},stripe:.021,legs:{hl:{sock:[.90,.68,.54]}},
 mane:{side:-1,len:.33,n:210,r:.0118,from:.20,c:[PL,[.52,.30,.52]]},forelock:{len:.20,c:[PL,[.52,.30,.52]]},
 tailP:[[884,228,0,.032],[894,246,.05,.040],[893,272,.08,.052],[894,298,.10,.062],[912,306,.12,.066],[938,296,.13,.052],[962,272,.14,.012]],tailc:[PL,PV],tn:100};
// ---- the others, in their own space (the middle of the trunk 1.25 above the ground); marc_things.js gives them their place
const BL=[.335,.445,.690],BD=[.24,.32,.58],BH=[.13,.16,.34],BM=[[.10,.13,.31],[.22,.27,.55]],still=(x={})=>({fr:{a:[0,0,0,0,0]},fl:{a:[0,0,0,0,0]},hr:{a:[0,0,0,0]},hl:{a:[0,0,0,0]},...x}),home={o:[0,1.25,0],s:1},hang=(l=0)=>[[-1.60,1.425,0,.032],[-1.69,1.36,l*.1,.046],[-1.745,1.20,l*.3,.062],[-1.76,.98,l*.6,.072],[-1.75,.74,l*.9,.076],[-1.74,.52,l,.058],[-1.745,.36,l,.014]];
// blue horses (1911): heads bowed and turned
H.B1={r:home,q:{bend:.10,neck:[[-.10,.10],[-.35,.22],[-.85,.32]],head:[-.62,.42,0],...still({hl:{a:[.10,.02,.10,0]},fl:{a:[.02,.10,.10,.10,.03]}})},coat:BL,dark:BD,hoof:BH,muzzle:[.30,.38,.62],leg:1.26,cell:1.45,hc:.6,head:{h:1.02},mane:{side:1,len:.38,n:150,r:.0135,from:.16,c:BM},forelock:{len:.24,c:BM},tail:hang(.03),tailc:[[.10,.13,.31],[.24,.27,.56]],tn:70};
H.B2={r:home,q:{bend:-.12,neck:[[-.45,-.12],[-.95,-.25],[-1.35,-.35]],head:[-.72,-.45,0],...still({fr:{a:[.05,.16,.14,.14,.02]},fl:{a:[-.04,-.10,-.10,-.10,0]},hr:{a:[-.10,-.20,-.10,0]}})},coat:BL,dark:BD,hoof:BH,muzzle:[.30,.38,.62],leg:1.26,cell:1.45,hc:.6,head:{h:1.02},mane:{side:-1,len:.38,n:150,r:.0135,from:.16,c:BM},forelock:{len:.24,c:BM},tail:hang(-.05),tailc:[[.10,.13,.31],[.24,.27,.56]],tn:70};
// the yellow cow (1911), leaping, hind legs thrown out
H.C1={r:home,q:{nl:.80,neck:[[.05,.02],[.10,.05],[.20,.08]],head:[.95,.10,0],fr:{lift:1,a:[.10,.55,1.05,.05,-.45]},fl:{lift:1,a:[.02,.35,.80,-.25,-.75]},hr:{lift:1,a:[-.25,-.82,-.74,-1.20]},hl:{lift:1,a:[-.10,-.56,-.46,-.90]}},coat:[.905,.715,.110],dark:[.88,.60,.10],hoof:[.30,.22,.34],muzzle:[.88,.68,.56],leg:1.34,cell:1.45,hc:.7,belly:1.06,neckw:1.25,head:{h:.90,wide:1,ear:[-.30,.10,.95],earl:1.05},
 horns:[[[.02,.050,.045],[-.02,.115,.120],[.05,.185,.145],[.10,.250,.115]],[.030,.026,.018,.006]],udder:1,spots:[[[-1.14,1.30,.24],[.19,.15,.14]],[[-.55,1.20,.27],[.14,.18,.14]],[[-1.10,1.26,-.24],[.20,.17,.14]],[[-.62,1.38,-.22],[.18,.12,.14]],[[-.02,1.42,.10],[.10,.13,.14]]],spotc:[.20,.30,.60],
 tail:[[-1.60,1.425,0,.024],[-1.78,1.53,.03,.019],[-1.96,1.54,.05,.018],[-2.10,1.50,.07,.028],[-2.24,1.58,.09,.052],[-2.36,1.74,.10,.014]],tailc:[[.86,.62,.10],[.93,.80,.34]],tn:40};
// a deer: the same bones, smaller and slimmer
H.D1={r:home,q:{nl:1.05,neck:[[.28,.10],[.22,.25],[.15,.45]],head:[.10,.75,0],...still({fl:{a:[.02,.12,.10,.10,.02]},hl:{a:[.12,.02,.12,0]}})},coat:[.83,.44,.16],dark:[.60,.28,.14],hoof:[.22,.15,.20],muzzle:[.45,.25,.22],leg:.95,mass:.80,tuck:.09,neckw:.85,cell:1.5,hc:1,bald:1,head:{h:.80,ear:[-.50,.55,.75],earl:1.35},tail:[[-1.60,1.425,0,.030],[-1.69,1.39,0,.040],[-1.75,1.30,0,.038],[-1.77,1.20,0,.010]],tailc:[[.60,.30,.16],[.93,.88,.78]],tn:24};
