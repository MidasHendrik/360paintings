/* node tools/horse/solve.mjs : finds the pose of each horse. Bones keep their length; only joints turn, and only as far as a horse can.
   Given: where the joints lie in the painting, and that the hooves stand on the land. Writes tools/horse/poses.json */
import fs from'node:fs';import{pose,place,S0}from'./skeleton.mjs';import{F,HZ,E}from'./pose.mjs';import{sub,add,len}from'./body.mjs';
const G=JSON.parse(fs.readFileSync(new URL('./land.json',import.meta.url))),land=(x,z)=>{const a=Math.min(G.n-2,Math.max(0,(x-G.x)/G.s)),b=Math.min(G.m-2,Math.max(0,(z-G.z)/G.s)),i=Math.floor(a),j=Math.floor(b),u=a-i,v=b-j,h=(p,q)=>G.h[q*G.n+p];return(h(i,j)*(1-u)+h(i+1,j)*u)*(1-v)+(h(i,j+1)*(1-u)+h(i+1,j+1)*u)*v};
// marks on the trunk of the standing horse
const MK={croup:[-1.17,1.577,0],withers:[-.40,1.60,0],back:[-.80,1.515,0],dock:[-1.58,1.43,0],butt:[-1.61,1.29,.09],buttL:[-1.61,1.29,-.09],belly:[-.72,.87,0],flank:[-1.0,.94,0],breast:[.06,1.10,0],hip:[-1.05,1.43,.25],hipL:[-1.05,1.43,-.25]};
export const T={
L:{start:{o:[-1.15,1.2,-4.05],yaw:-.3,s:.935},
 marks:{croup:[188,236,3.5],back:[262,268,8],withers:[335,268,14],dock:[106,284,7],butt:[106,322,9],belly:[262,418,8],breast:[424,335,10]},
 legs:{hr:{J:{K:[176,362,12],C:[114,410,5],f:[107,502,5],g:[138,545,5]}},hl:{lift:1,J:{K:[206,384,12],C:[249,456,6],f:[254,490,6],g:[246,524,6]}},fr:{J:{E:[298,396,12],N:[346,474,5],F:[382,545,5],G:[404,582,5]}},fl:{lift:1,J:{E:[404,384,9],N:[483,406,5],F:[478,494,5],G:[449,512,6]}}},
 neck:{1:[398,262,12],2:[384,215,9]},poll:[346,180,6],nose:[312,312,5],face:[-.55,0,.85]},
M:{start:{o:[.18,1.45,-5.3],yaw:-.3,s:.942},nl:1.17,want:{yaw:[-.28,.12],z:[-5.35,.10]},
 marks:{croup:[478,165,5],back:[518,176,6],withers:[560,164,10],dock:[402,204,14],belly:[560,290,7],breast:[652,214,10]},
 legs:{hr:{J:{C:[448,322,8],f:[456,400,20],g:[464,438,9]}},hl:{J:{C:[396,330,25],f:[372,404,20],g:[374,433,7]}},fr:{J:{N:[618,352,30],G:[620,430,30]}},fl:{J:{N:[634,345,30],G:[634,424,30]}}},
 neck:{1:[628,128,8],2:[606,72,8]},poll:[570,30,3],nose:[562,142,7],face:[-.95,.1,.1]},
R:{start:{o:[1.15,1.35,-4.1],yaw:Math.PI+.6,s:.95},
 marks:{croup:[815,168,3.5],back:[735,203,9],withers:[686,190,7],dock:[880,222,5],buttL:[882,268,8],belly:[738,344,8],flank:[805,312,12],breast:[612,268,18]},
 legs:{hl:{J:{K:[848,322,12],C:[893,374,5],f:[900,450,5],g:[884,488,5]}},hr:{J:{K:[802,330,12],C:[830,392,5],f:[823,440,5],g:[806,460,6]}},fr:{J:{E:[606,320,14],N:[584,396,5],F:[570,476,5],G:[552,506,5]}},fl:{J:{E:[696,330,12],N:[686,412,5],F:[676,456,7],G:[668,486,14]}}},
 neck:{1:[640,262,16],2:[630,340,12]},poll:[624,410,8],nose:[676,532,5],face:[-.2,.1,.97]}};
const names=['fr','fl','hr','hl'];
// parameters in a row
const un=(v,t)=>{let i=0;const n=()=>v[i++],r={o:[n(),n(),n()],yaw:n(),pitch:n(),roll:n(),s:n()},q={bend:n()};for(const k of names)q[k]={ab:n(),tw:n(),a:Array.from({length:k[0]==='f'?5:4},n),lift:t.legs[k].lift||0};q.neck=[[n(),n()],[n(),n()],[n(),n()]];q.head=[n(),n(),n()];if(t.nl)q.nl=t.nl;return{r,q}};
const pr=p=>[500+p[0]/-p[2]*F,HZ-(p[1]-E)/-p[2]*F];
function res(v,t){const{r,q}=un(v,t),P=pose(q),W=place(r),e=[],px=(p,m)=>{const u=pr(W.at(p));e.push((u[0]-m[0])/m[2],(u[1]-m[1])/m[2])};
 for(const k in t.marks)px(P.trunk(MK[k]),t.marks[k]);
 for(const k of names){const L=P.legs[k],J=t.legs[k].J,nm=k[0]==='f'?['W','S','E','N','F','G']:['H','K','C','f','g'];for(const j in J)px(L.J[nm.indexOf(j)],J[j]);const g=W.at(L.J[nm.length-1]),a=q[k].a,l=t.legs[k].lift;
  if(!l)e.push((g[1]-land(g[0],g[2]))/.006);else e.push(Math.min(0,g[1]-land(g[0],g[2])-.06)/.01);e.push(q[k].ab/.10,q[k].tw/.10);
  if(k[0]==='f'){e.push(a[0]/.10,(a[1]-a[0])/.35,(a[2]-a[1])/.45,Math.max(0,a[3]-a[2]-.03)/.02,Math.min(0,a[3]-a[2])/(l?1.5:.06),Math.max(0,a[2]-1.25)/.1);e.push(l?(a[4]-a[3]+.5)/.5:a[4]/.12)}
  else{e.push((a[0]-a[2])/.13,a[0]/.45,Math.max(0,a[1]-a[0]-.25)/.03,Math.max(0,a[1]-a[2]-.20)/.03);e.push(l?(a[3]-a[2]+.5)/.5:a[3]/.10)}}
 for(const k in t.neck)px(P.neck[+k],t.neck[k]);px(P.poll,t.poll);px(add(P.poll,P.D,.60),t.nose);
 const U=W.dir(P.U),f=t.face,fl=len(f);for(let k=0;k<3;k++)e.push((U[k]-f[k]/fl)/.35);
 // a neck bends evenly, the head follows
 const n=q.neck,h=q.head;e.push((n[0][1])/.5,(n[1][1]-n[0][1])/.45,(n[2][1]-n[1][1])/.45,(h[1]-n[2][1])/.7,(n[0][0])/.5,(n[1][0]-n[0][0])/.35,(n[2][0]-n[1][0])/.35,(h[0]-n[2][0])/.7,h[2]/.35);
 if(t.want){e.push((r.yaw-t.want.yaw[0])/t.want.yaw[1],(r.o[2]-t.want.z[0])/t.want.z[1])}
 e.push(q.bend/.25,r.roll/.04,r.pitch/.05,(r.s-(t.size||.95))/.02);return e}
function lm(v,t,N=160){let L=1e-2,r=res(v,t),c=r.reduce((a,x)=>a+x*x,0);const n=v.length;for(let it=0;it<N;it++){const J=[];for(let j=0;j<n;j++){const h=1e-4,w=v.slice();w[j]+=h;J.push(res(w,t).map((x,i)=>(x-r[i])/h))}
  const A=[...Array(n)].map((_,i)=>{const R=new Float64Array(n+1);for(let j=0;j<n;j++){let s=0;for(let k=0;k<r.length;k++)s+=J[i][k]*J[j][k];R[j]=s}let s=0;for(let k=0;k<r.length;k++)s-=J[i][k]*r[k];R[n]=s;return R});let ok=0;
  for(let q=0;q<8&&!ok;q++){const M=A.map((a,i)=>{const b=a.slice();b[i]+=L*(a[i]+1e-3);return b});for(let c0=0;c0<n;c0++){let p=c0;for(let i=c0+1;i<n;i++)if(Math.abs(M[i][c0])>Math.abs(M[p][c0]))p=i;[M[c0],M[p]]=[M[p],M[c0]];for(let i=0;i<n;i++)if(i!==c0){const f=M[i][c0]/M[c0][c0];if(f)for(let k=c0;k<=n;k++)M[i][k]-=f*M[c0][k]}}
   const w=v.map((x,i)=>x+Math.max(-.25,Math.min(.25,M[i][n]/M[i][i]))),r2=res(w,t),c2=r2.reduce((a,x)=>a+x*x,0);if(c2<c){if(c-c2<1e-5*c)it=N;v=w;r=r2;c=c2;L*=.3;ok=1}else L*=4}if(!ok)break}return{v,c}}
const only=process.argv.slice(2),f=new URL('./poses.json',import.meta.url),out=fs.existsSync(f)?JSON.parse(fs.readFileSync(f)):{};
for(const k in T){if(only.length&&!only.includes(k))continue;const t=T[k];let best=null;const turnM=k==='M';for(const y0 of t.want?[0]:[0,.25,-.25])for(const w of[.3,.8]){const v=[...t.start.o,t.start.yaw+y0,0,0,t.start.s,0];for(const q of names){v.push(0,0);for(let i=0;i<(q[0]==='f'?5:4);i++)v.push(0)}const d=turnM?-1:1;v.push(.2,w*d,.2,w*1.5*d,.2,w*2*d,0,w*3*d,0);if(k==='R')v.splice(-9,9,-1.0,0,-1.7,.1,-1.9,.1,-.9,.2,0);const r=lm(v,t);if(!best||r.c<best.c)best=r}
 const{r,q}=un(best.v,t),P=pose(q),W=place(r),R=x=>Array.isArray(x)?x.map(R):typeof x==='object'?Object.fromEntries(Object.entries(x).map(([a,b])=>[a,R(b)])):+x.toFixed(4);out[k]=R({r,q});
 const D=x=>(x*180/Math.PI).toFixed(0);console.log(k,'cost',best.c.toFixed(1),'s',r.s.toFixed(3),'yaw',D(r.yaw),'pitch',D(r.pitch),'roll',D(r.roll),'bend',D(q.bend),'o',r.o.map(x=>x.toFixed(2)).join());
 console.log('  neck',q.neck.map(a=>a.map(D).join('/')).join(' '),'head',q.head.map(D).join('/'));
 for(const n of names){const L=P.legs[n],nm=n[0]==='f'?['W','S','E','N','F','G']:['H','K','C','f','g'];console.log('  '+n,'ab',D(q[n].ab),'tw',D(q[n].tw),'turned',q[n].a.map(D).join(),' off by px',nm.map((j,i)=>{const m=t.legs[n].J[j];if(!m)return'';const u=pr(W.at(L.J[i]));return j+' '+(u[0]-m[0]).toFixed(0)+','+(u[1]-m[1]).toFixed(0)}).filter(Boolean).join(' | '),'hoof',W.at(L.J[nm.length-1]).map(x=>x.toFixed(2)).join())}
 const mk=Object.entries(t.marks).map(([a,m])=>{const u=pr(W.at(P.trunk(MK[a])));return a+' '+(u[0]-m[0]).toFixed(0)+','+(u[1]-m[1]).toFixed(0)}).join(' | ');const po=pr(W.at(P.poll)),no=pr(W.at(add(P.poll,P.D,.6)));console.log('  '+mk,'| poll',(po[0]-t.poll[0]).toFixed(0)+','+(po[1]-t.poll[1]).toFixed(0),'nose',(no[0]-t.nose[0]).toFixed(0)+','+(no[1]-t.nose[1]).toFixed(0),'neck',Object.entries(t.neck).map(([i,m])=>{const u=pr(W.at(P.neck[+i]));return(u[0]-m[0]).toFixed(0)+','+(u[1]-m[1]).toFixed(0)}).join(' '))}
fs.writeFileSync(f,JSON.stringify(out));
