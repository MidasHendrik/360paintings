// Stones, bushes and the other animals of the Red Horses
import{clamp,mix,smooth,noise,mesh,ball,ell,cap,box}from'../util.js';import{THREE}from'../print.js';
const TOP=[.585,.625,.790],SIDE=[.075,.105,.215],BLU=[.36,.47,.76],BLD=[.10,.14,.33],GRN=[.20,.38,.27],GRD=[.07,.15,.11],ORG=[.88,.52,.18],ORD=[.66,.36,.16];
export function solid(ctx,L,lo,hi,s,c,dk,keep,o={}){const{w,X,SV,SF}=ctx,f=p=>{let d=1e9;for(const q of L){const e=q(p),k=o.k||.08,h=Math.max(k-Math.abs(d-e),0)/k;d=Math.min(d,e)-h*h*k*.25}return d+(o.rough||0)*noise(p[0]*(o.fq||5),p[1]*(o.fq||5),p[2]*(o.fq||5))},m=mesh(f,lo,hi,s,true),n=m.pos.length/3,g=new THREE.BufferGeometry(),A=(v)=>new THREE.BufferAttribute(new Float32Array(n*3).map((_,i)=>v[i%3]),3);g.setAttribute('position',new THREE.BufferAttribute(m.pos,3));g.setIndex(m.idx);g.computeVertexNormals();g.setAttribute('aC',A(c));g.setAttribute('aD',A(dk));w.mesh(g,w.mat(SV,SF,{...X,uKeep:{value:new THREE.Vector4(keep,o.size||1,o.cut??.35,o.w||0)}}),true);if(keep)(w.front||(w.front=[])).push(g);return g}
export function stones(ctx){const{at,land}=ctx;
 // the ledge and the slabs on the right, with their dark sides
 solid(ctx,[box([.50,.14,-3.56],[.62,.19,.36],.05,[.05,0,0]),box([.98,.13,-3.50],[.30,.17,.30],.05,[-.2,0,0]),box([1.92,.12,-3.36],[.62,.17,.30],.06,[-.10,0,0]),box([2.86,.28,-3.86],[.60,.19,.36],.06,[-.16,0,0])],[-.3,-.35,-4.6],[3.3,.8,-2.9],.03,TOP,SIDE,1,{rough:.05,fq:4,cut:.5,k:.03});
 solid(ctx,[box([.75,-.02,-2.95],[.95,.12,.24],.06,[.08,0,0]),box([1.95,.05,-2.85],[.60,.13,.30],.06,[-.1,0,0])],[-.5,-.35,-3.5],[2.9,.4,-2.3],.03,[.47,.53,.65],SIDE,1,{rough:.05,fq:4,cut:.5,k:.03});
 // the blue bushes on the left
 {const b=(x,y,d,r,e=[1,1,1])=>ell(at(x,y,d),e.map(v=>v*r));solid(ctx,[b(38,262,5.7,.47,[1,1.02,.9]),b(112,250,6.3,.37),b(100,318,5.6,.36,[1.1,.8,.9]),b(28,322,5.4,.42,[1.2,.8,1])],[-3.9,-.4,-7],[-1.7,1.8,-4.6],.05,BLU,BLD,1,{w:1,rough:.11,fq:3.4,k:.05,cut:.05})}
}
import{animal,stand}from'../horse.js';
const BC=[.335,.445,.690],BM=[.115,.145,.325],YC=[.905,.715,.110],DR=[.78,.40,.20];
export function others(ctx){const{put,land,w,X,rnd}=ctx,M=(x,z,ry,s=1,rz=0,dy=0)=>new THREE.Matrix4().compose(new THREE.Vector3(x,land(x,z)+dy,z),new THREE.Quaternion().setFromEuler(new THREE.Euler(0,ry,rz,'YZX')),new THREE.Vector3(s,s,s));
 // the large blue horses (1911): three heads bowed the same way
 const blue=(o)=>{const a=stand({neck:[[.56,1.24,.27],[.78,1.50,.215],[1.02,1.47,.165],[1.13,1.30,.115]],hd:[-.12,-1],turn:.12,t:1.06,nt:1,hs:1.0,...o}),h=a.headAt;return{s:.024,hs:.02,coat:BC,leg:[.27,.36,.62],hoof:BM,neckw:.72,...a,manes:[{p:[[...h(-.02,.12,0),.045],[1.10,1.60,.09,.062],[.88,1.71,.06,.070],[.66,1.62,.03,.062],[.48,1.49,0,.032]],c:BM}],tail:[[-.82,1.30,0,.045],[-.98,1.18,0,.07],[-1.05,.90,0,.085],[-1.02,.62,0,.075],[-.98,.42,0,.03]],tailc:[BM,[.20,.24,.52]]}};
 ctx.horse('B1',[0,0,0],[.05,.04,1,.2],[0,1,0,1],M(-1.9,5.2,.35));ctx.horse('B2',[0,0,0],[.06,.04,1,.6],[0,1,0,1],M(.35,6.6,.15,1.02));ctx.horse('B1',[0,0,0],[.05,.05,1,.9],[0,1,0,1],M(2.7,5.0,.62,.96));
 // the yellow cow (1911) jumps over her hill
 ctx.horse('C1',[0,0,0],[.05,.05,.8,.4],[0,1,0,1],M(-8.6,2.6,1.05,1.05,.20,.36));
 // two deer (after his deer of 1911 to 1913), small, listening
 {const deer=(o)=>{const a=stand({t:.72,l:.62,neck:[[.50,1.20,.18],[.66,1.45,.125],[.76,1.68,.10],[.82,1.82,.078]],hd:[.88,-.35],hs:.70,ear:.26,earo:.09,...o});return{s:.02,hs:.016,coat:DR,leg:[.70,.36,.22],hoof:PLM,ear:[.86,.62,.48],face:[.60,.30,.24],neckw:.85,...a,tail:[[-.76,1.24,0,.045],[-.86,1.14,0,.05],[-.88,1.06,0,.02]],tailc:[[.92,.86,.76],[.92,.86,.76]]}};const PLM=[.28,.14,.20];
  put(deer({yaw:.6,turn:.1}),[0,0,0],[.05,.12,.5,.3],[0,1.1,0,.8],M(8.4,3.4,2.5,.62));put(deer({neck:[[.50,1.18,.18],[.74,1.14,.13],[.92,.92,.10],[1.0,.72,.078]],hd:[.35,-.94]}),[0,0,0],[.07,.05,.5,.7],[0,1.1,0,.8],M(9.6,4.6,1.7,.58))}
 // round trees and bushes: on his ridges where he put them, and further round
 const far=(x,y,d)=>ctx.at(x,y,d),T=(p,r,c,dk,keep,n=5)=>{const L=[];for(let i=0;i<n;i++){const a=rnd()*6.28,q=i?r*.75:0;L.push(ell([p[0]+Math.cos(a)*q,p[1]+(i?rnd()*.35*r:0),p[2]+Math.sin(a)*q],[r*(.6+.4*rnd()),r*(.55+.3*rnd()),r*(.6+.4*rnd())]))}const R=r*2.1;solid(ctx,L,p.map(v=>v-R),p.map(v=>v+R),R/22,c,dk,keep,{rough:r*.12,w:keep?2:0,fq:3/r,k:r*.15,size:1/r,cut:.15})};
 for(const[x,y,d,r]of[[325,103,46,.85],[375,86,49,1.15],[432,76,50,1.2],[455,78,51,.9]])T(far(x,y+5,d),r*.72,GRN,GRD,1);for(const[x,y,d,r]of[[178,68,88,2.6],[215,80,86,2.5]])T(far(x,y+3,d),r*.72,[.40,.50,.78],BLD,1);
 for(let i=0;i<26;i++){const a=.95+i/26*4.4+rnd()*.12,r=[9.5,13,22,34,47][i%5]+rnd()*3,x=Math.sin(a)*r,z=-Math.cos(a)*r,s=(.35+.028*r)*(.7+.6*rnd()),q=i%4;T([x,land(x,z)+s*.22,z],s,...[[BLU,BLD],[GRN,GRD],[ORG,ORD],[[.80,.42,.46],[.45,.18,.27]]][q],0,4);if(r<44)ctx.blocks.push([x,z,s*1.1])}
 ctx.blocks.push([-2.6,-5.0,.55],[-2.5,-6.0,.4],[-3.1,-4.8,.5])}
