/* Four-legged animals from their joints. Every joint is [x, y, z, radius] in metres. One closed skin over all of it; mane, tail and eyes apart.
   Every point also knows: its colour, how close it lies to a crease between two muscles, and how much it moves with the neck and the tail. */
import{V,cap,mesh,clamp,mix,smooth}from'./util.js';import{THREE}from'./print.js';
const P=q=>q.slice(0,3),lerp=(a,b,t)=>a.map((v,i)=>mix(v,b[i],t));
// a capsule that is thinner in one direction: n, s times as wide
const flat=(a,b,ra,rb,n,s)=>{const ba=V.sub(b,a),l=V.dot(ba,ba)||1e-6,g=1/s-1;return p=>{const x=p[0]-a[0],y=p[1]-a[1],z=p[2]-a[2],h=clamp((x*ba[0]+y*ba[1]+z*ba[2])/l),u=x-ba[0]*h,v=y-ba[1]*h,w=z-ba[2]*h,k=(u*n[0]+v*n[1]+w*n[2])*g;return(Math.hypot(u+n[0]*k,v+n[1]*k,w+n[2]*k)-ra-(rb-ra)*h)*(s<1?s+(1-s)*.5:1)}};
const smin=(a,b,k)=>{const h=Math.max(k-Math.abs(a-b),0)/k;return Math.min(a,b)-h*h*k*.25};
const vnorm=V.norm;
/* a: {J: joints, coat, leg, hoof, face, crest (side of the neck where the mane is), mane:[...points], tail:[...points], blaze:[...], ears:[[base,tip],...], eyes:[...], s: cell size} */
export function animal(a){const J=a.J,parts=[],add=(d,g,k=.06,c=a.coat,m=0)=>parts.push({d,g,k,c,m});
 const fwd=vnorm(V.sub(P(J.chest),P(J.pelvis))),side=vnorm(V.cross([0,1,0],fwd)),seg=(A,B,g,k,c,s,n)=>add(s?flat(P(A),P(B),A[3],B[3],n||side,s):cap(P(A),P(B),A[3],B[3]),g,k,c);
 // trunk
 seg(J.pelvis,J.barrel,0,.10,a.coat,.86);seg(J.barrel,J.ribs,0,.12,a.coat,.86);seg(J.ribs,J.chest,0,.12,a.coat,.86);for(const b of J.rump||[])seg(J.pelvis,b,1,.10,a.coat);if(J.withers)seg(J.ribs,J.withers,0,.14,a.coat);
 // legs: [joint, joint, ...]; the first belongs to the trunk, the last is the hoof
 for(const[i,L]of a.legs.entries()){const g=2+i,n=L.length;for(let j=0;j<n-2;j++)seg(L[j],L[j+1],j<1?g:g+.5,j<1?.09:.045,j>=(L.dark??9)?a.leg:a.coat);const f=L[n-2],h=L[n-1];seg(f,[...lerp(P(f),P(h),.55),f[3]*.92],g+.5,.03,L.pale||(n-2>=(L.dark??9)?a.leg:a.coat));
  const top=lerp(P(f),P(h),.55),dir=vnorm(V.sub(P(h),top)),D=cap(top,P(h),f[3]*.95,h[3]),y0=h[1]-h[3]*.35;add(p=>Math.max(D(p),y0-p[1]),g+.5,.012,a.hoof)}
 // neck and head
 const N=J.neck,crest=a.crest||[0,1,0];for(let i=0;i<N.length-1;i++){const d=V.sub(P(N[i+1]),P(N[i])),n=vnorm(V.cross(d,crest));seg(N[i],N[i+1],20,i?.05:.13,a.coat,a.neckw||.74,n)}
 const H=J.head,hd=V.sub(P(H.muzzle),P(H.poll)),hn=vnorm(H.side||V.cross(hd,crest)),up=vnorm(V.cross(hn,hd));H.n=hn;H.up=up;const face=a.face||a.coat;
 seg(H.poll,H.cheek,21,.05,a.coat,.8,hn);seg(H.poll,H.brow,22,.05,a.coat,.86,hn);seg(H.brow,H.nose,22,.05,a.coat,.84,hn);seg(H.nose,H.muzzle,22,.035,face,.95,hn);seg(H.cheek,H.chin,21,.05,a.coat,.8,hn);
 for(const[b,t,r]of a.ears||[]){const e=vnorm(V.sub(t,b)),m=lerp(b,t,.45),q=hn;add(flat(b,m,r*.75,r,up,.6),23,.02,a.ear||a.coat);add(flat(m,t,r,.004,up,.6),23,.02,a.ear||a.coat)}
 for(const e of a.eyes||[])add(p=>-1e-9+Math.hypot(p[0]-e[0],p[1]-e[1],p[2]-e[2])-e[3]*1.25,22,.03,a.coat);
 for(const x of a.extra||[])add(x.d,x.g??0,x.k??.05,x.c||a.coat);
 const f=p=>{let d=1e9;for(const q of parts)d=smin(d,q.d(p),q.k);return d};
 const box=(Q,m)=>{const lo=[1e9,1e9,1e9],hi=[-1e9,-1e9,-1e9];for(const q of Q)for(let i=0;i<3;i++){lo[i]=Math.min(lo[i],q[i]-(q[3]||0)-m);hi[i]=Math.max(hi[i],q[i]+(q[3]||0)+m)}return[lo,hi]};
 const all=[J.pelvis,J.barrel,J.ribs,J.chest,...(J.rump||[]),...N,H.poll,H.cheek,H.brow,H.nose,H.muzzle,H.chin,...a.legs.flat(),...(a.ears||[]).flatMap(e=>[e[0],e[1]])],[lo,hi]=box(all,.05),s=a.s||.02,M=mesh(f,lo,hi,s,true);
 const n=M.pos.length/3,nor=new Float32Array(n*3),col=new Float32Array(n*3),K=new Float32Array(n*4),neckD=N.map((q,i)=>i?V.len(V.sub(P(q),P(N[i-1]))):0);let L=0;const acc=neckD.map(d=>L+=d);
 for(let i=0;i<n;i++){const p=[M.pos[i*3],M.pos[i*3+1],M.pos[i*3+2]];
  // colour: mixed over the nearest parts; crease: two groups equally near
  let w=0,c=[0,0,0];const G={};for(const q of parts){const d=q.d(p),k=Math.exp(-Math.max(0,d)*42);w+=k;for(let j=0;j<3;j++)c[j]+=q.c[j]*k;if(d<(G[q.g]??1e9))G[q.g]=d}for(let j=0;j<3;j++)col[i*3+j]=c[j]/w;
  const o=Object.entries(G).filter(([g])=>g%1===0).map(([g,d])=>[d,+g]).sort((x,y)=>x[0]-y[0]);let cr=0;if(o.length>1&&o[0][1]<20){const g1=o[0][1],g2=o[1][1];if(g1!==g2&&g1!==1&&g2!==1&&!(g1>=20&&g2>20)&&!(g1+g2===20))cr=clamp(1-(o[1][0]-o[0][0])/.05)*smooth(.10,.02,o[0][0])}
  // how much it goes with the neck: 0 at its foot, 1 at the poll and the whole head
  let nk=0;{let b=1e9;for(let j=0;j<N.length-1;j++){const A=P(N[j]),B=P(N[j+1]),ba=V.sub(B,A),t=clamp(V.dot(V.sub(p,A),ba)/V.dot(ba,ba)),d=V.len(V.sub(p,V.add(A,ba,t)))-N[j][3];if(d<b){b=d;nk=(acc[j]+t*neckD[j+1])/L}}const hdD=Math.min(G[21]??9,G[22]??9,G[23]??9),bd=Math.min(G[0]??9,G[1]??9,G[2]??9,G[3]??9);if(hdD<.02)nk=Math.max(nk,1-smooth(0,.02,hdD)*.3);nk*=smooth(-.02,.10,bd-Math.min(G[20]??9,hdD)+.05)}
  K.set([cr,nk,0,smooth(.05,-.02,G[0]??9)],i*4)}
 const g=new THREE.BufferGeometry(),A=(v,k)=>new THREE.BufferAttribute(v,k);g.setAttribute('position',A(M.pos,3));g.setIndex(M.idx);g.computeVertexNormals();{const q=g.attributes.normal.array;let u=0;for(let i=0;i<n;i+=7){const p=[M.pos[i*3],M.pos[i*3+1],M.pos[i*3+2]],d=V.add(p,[q[i*3],q[i*3+1],q[i*3+2]],s);u+=f(d)>0?1:-1}if(u<0)for(let i=0;i<q.length;i++)q[i]*=-1}g.setAttribute('aC',A(col,3));g.setAttribute('aK',A(K,4));g.setIndex(M.idx);
 const pivot=P(N[0]),ax=vnorm(V.cross(V.sub(P(H.poll),P(N[0])),crest));
 // mane, tail: soft bodies with a ragged edge; eyes
 const hair=(pts,cl,wt)=>{const pr=pts.slice(1).map((q,i)=>{const A=pts[i],w=q[4]||A[4];return A[4]?flat(P(A),P(q),A[3],q[3],A[5]||hn,A[4]):cap(P(A),P(q),A[3],q[3])}),F=p=>{let d=1e9;for(const q of pr)d=smin(d,q(p),.03);const z=Math.sin(p[1]*61+p[0]*23)*Math.sin(p[2]*57+p[1]*31)*.007+Math.sin(p[1]*23+p[2]*19)*Math.sin(p[0]*27)*.009;return d+z},[l,h]=box(pts,.03),m=mesh(F,l,h,a.hs||.016,true),n=m.pos.length/3,no=new Float32Array(n*3),co=new Float32Array(n*3),k=new Float32Array(n*4);let T=0;const ac=pts.map((q,i)=>i?T+=V.len(V.sub(P(q),P(pts[i-1]))):0);
  for(let i=0;i<n;i++){const p=[m.pos[i*3],m.pos[i*3+1],m.pos[i*3+2]],e=.012;no.set(vnorm([F([p[0]+e,p[1],p[2]])-F([p[0]-e,p[1],p[2]]),F([p[0],p[1]+e,p[2]])-F([p[0],p[1]-e,p[2]]),F([p[0],p[1],p[2]+e])-F([p[0],p[1],p[2]-e])]),i*3);let b=1e9,t=0;for(let j=0;j<pts.length-1;j++){const A=P(pts[j]),ba=V.sub(P(pts[j+1]),A),u=clamp(V.dot(V.sub(p,A),ba)/(V.dot(ba,ba)||1)),d=V.len(V.sub(p,V.add(A,ba,u)));if(d<b){b=d;t=(ac[j]+u*(ac[j+1]-ac[j]))/T}}const q=Array.isArray(cl[0])?lerp(cl[0],cl[1],smooth(.25,.75,t+.18*Math.sin(p[1]*17+p[0]*11))):cl;co.set(q,i*3);k.set(wt(t,p),i*4)}
  const g=new THREE.BufferGeometry();g.setAttribute('position',A(m.pos,3));g.setAttribute('normal',A(no,3));g.setAttribute('aC',A(co,3));g.setAttribute('aK',A(k,4));g.setIndex(m.idx);return g};
 const nw=p=>{let b=1e9,r=0;for(let j=0;j<N.length-1;j++){const A=P(N[j]),ba=V.sub(P(N[j+1]),A),t=clamp(V.dot(V.sub(p,A),ba)/V.dot(ba,ba)),d=V.len(V.sub(p,V.add(A,ba,t)));if(d<b){b=d;r=(acc[j]+t*neckD[j+1])/L}}return r};
 const out={body:g,hair:[],pivot,axis:ax,side,root:a.tail?P(a.tail[0]):[0,0,0],a};for(const m of a.manes||[])out.hair.push(hair(m.p,m.c,(t,p)=>[0,nw(p),0,0]));if(a.tail)out.hair.push(hair(a.tail,a.tailc,(t)=>[0,0,t,0]));
 const eb=[];for(const e of a.eyes||[]){const q=new THREE.SphereGeometry(e[3],12,9);q.translate(e[0],e[1],e[2]);const m=q.attributes.position.count;q.setAttribute('aC',A(new Float32Array(m*3).map((_,i)=>(a.eyec||[.09,.10,.10])[i%3]),3));q.setAttribute('aK',A(new Float32Array(m*4).map((_,i)=>i%4===1?1:0),4));q.deleteAttribute('uv');eb.push(q)}out.eyes=eb;return out}

/* an animal in its own space: x forward, y up. o: head [neck points [x,y,r]], hd (where the nose points), turn (sideways), t (thickness), legs moved: {hl,hr,fl,fr: [dx per joint]} */
export function stand(o={}){const t=o.t||1,l=o.l||1,tz=(p,k)=>[p[0],p[1],p[2]+(o.turn||0)*k*k],J={pelvis:[-.55,1.18,0,.28*t],barrel:[-.2,1.09-(o.belly||0),0,.33*t],ribs:[.2,1.09,0,.335*t],chest:[.5,1.10,0,.26*t],rump:[[-.72,1.12,.07,.20*t],[-.72,1.12,-.07,.20*t]]};
 const leg=(z,h,m)=>{const B=h?[[-.60,1.0,.13,.20*t],[-.43,.78,.16,.14*t],[-.78,.50,.15,.070*l],[-.73,.16,.15,.055*l],[-.67,.055,.15,.064*l]]:[[.42,.96,.13,.18*t],[.36,.72,.15,.11*t],[.42,.42,.14,.066*l],[.42,.15,.14,.050*l],[.47,.055,.14,.064*l]];return Object.assign(B.map((q,i)=>[q[0]+((m&&m[i])?m[i][0]:0),q[1]+((m&&m[i])?m[i][1]:0),q[2]*z,q[3]]),o.dark?{dark:2}:{})},L=o.legs||{};
 const N=(o.neck||[[.58,1.22,.25],[.80,1.46,.19],[.98,1.60,.15],[1.08,1.70,.10]]).map((q,i,a)=>[...tz([q[0],q[1],0],i/(a.length-1)),q[2]*(o.nt||1)]),p=N[N.length-1].slice(0,3),yw=o.yaw||0,h0=o.hd||[.75,-.65],hl=Math.hypot(...h0),hd=[h0[0]/hl*Math.cos(yw),h0[1]/hl,h0[0]/hl*Math.sin(yw)],s=[-Math.sin(yw),0,Math.cos(yw)],up=vnorm(V.cross(s,hd)),q=o.hs||1,at=(a,b,c,r)=>[...[0,1,2].map(i=>p[i]+(hd[i]*a+up[i]*b+s[i]*c)*q),...(r?[r*q]:[])];if(up[1]<-.2&&!o.flip){}
 const e=o.ear||.15;return{J:{...J,neck:N,head:{poll:at(.0,0,0,.085),brow:at(.13,.02,0,.090),cheek:at(.18,-.06,0,.105),nose:at(.41,-.005,0,.062),muzzle:at(.52,-.02,0,.060),chin:at(.46,-.05,0,.045),side:s}},crest:o.crest||[0,1,0],legs:[leg(1,1,L.hr),leg(-1,1,L.hl),leg(1,0,L.fr),leg(-1,0,L.fl)],
  ears:[1,-1].map(z=>[at(-.01,.05,.055*z),at(-.05,.05+e,.075*z+(o.earo||0)*z),.032*q]),eyes:[1,-1].map(z=>[...at(.17,.035,.082*z),.022*q]),headAt:at,tail0:[-.83,1.28,0]}}
