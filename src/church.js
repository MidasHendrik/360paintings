/* The Church at Auvers (June 1890) as a building. Every face is a piece of his picture with a depth for each corner, so that from his place on the fork it is his church, and from everywhere else a building with walls.
   Points: [x, y, depth] in a picture 1100 wide; horizon 997, middle 550, focal length 1146. The far side is the near side in a mirror; the tower has four sides of its own. */
import*as THREE from'three';import{V,mix,clamp}from'./util.js';
const F=1146,CX=550,HZ=997,EYE=1.6,U0=110,U1=1082.8,V0=70,V1=990;
const wall=(x0,d0,x1,d1)=>x=>1/mix(1/d0,1/d1,(x-x0)/(x1-x0));
const W1=wall(183,15.7,385,14.3),W2=wall(385,14.3,540,13.4),W3=wall(540,13.4,712,14.1),WC=()=>16.9,WR=wall(965,16.5,1068,19.5),WT=wall(745,16.9,940,16.55),TF=wall(550,20.6,740,19.6),TR=wall(740,19.6,797,22.3),BL=wall(120,14.3,190,13.6),BR=wall(190,13.6,247,15.1),CY=x=>15.95-1.4*Math.sqrt(Math.max(0,1-Math.pow((x-820)/103,2)));
const p=s=>s.trim().split(/\s+/).map(v=>v.split(',').map(Number));
// [outline, depth of a place (when it is a wall), tint]
const FACES=[
 [p('183,628 240,625 300,622 352,626 380,636 388,700 392,952 330,930 300,905 262,905 250,880 240,800 234,722 205,690 186,668'),W1],
 [p('380,636 410,614 440,602 470,594 505,591 540,591 540,938 528,940 480,922 440,925 405,950 392,952 388,700'),W2],
 [p('540,591 580,593 620,598 648,606 668,622 700,634 712,642 719,720 722,925 690,926 650,912 600,919 565,931 540,938'),W3],
 [p('518,652 522,636 558,636 560,700 558,860 572,885 573,942 528,943 530,880 520,700'),()=>12.95,.6],
 // roof of the apse
 [p('340,613,14.35 380,606,14.1 420,596,13.85 450,586,13.55 480,579,13.35 489,500,14.65 495,427,15.9 480,424,15.9 470,436,15.85 440,490,15.35 400,550,14.85')],
 [p('480,579,13.35 530,577,13.1 578,578,13.15 556,530,14.0 530,480,14.95 507,432,15.9 495,427,15.9 489,500,14.65')],
 [p('578,578,13.15 620,590,13.4 660,598,13.6 694,610,13.85 650,572,14.45 612,540,14.95 577,500,15.35 552,464,15.7 528,452,15.8 507,432,15.9 530,480,14.95 556,530,14.0')],
 // the long roof to the left
 [p('172,621,15.55 200,598,15.8 250,578,16.1 300,546,16.45 338,502,16.75 366,468,17.0 415,458,16.7 455,448,16.1 470,436,15.85 440,490,15.35 400,550,14.85 340,613,14.35 300,616,14.75 215,614,15.3')],
 // the gable of the choir with its white coping and the strip of orange roof
 [p('505,436 512,415 538,355 541,320 553,318 560,346 600,412 655,452 700,492 735,540 776,600 745,650 715,690 712,642 694,610 650,572 612,540 577,500 552,464 528,452'),WC],
 // round chapel
 [p('724,712 760,703 800,699 850,702 890,714 914,732 919,760 917,915 890,938 850,946 800,939 775,924 750,902 730,880 726,800'),CY],
 [p('718,706,15.95 740,705,15.1 765,701,14.75 790,698,14.42 795,650,15.4 788,606,16.55 776,604,16.6 750,655,16.25')],
 [p('790,698,14.42 820,697,14.35 850,699,14.42 830,665,14.95 808,630,15.9 788,606,16.55 795,650,15.4')],
 [p('850,699,14.42 885,707,14.75 912,722,15.2 933,734,15.95 905,690,16.15 870,656,16.35 830,628,16.5 800,606,16.55 788,606,16.55 808,630,15.9 830,665,14.95')],
 // transept: wall, roof, pillar, the end that runs away
 [p('790,600 860,605 940,600 940,930 917,915 919,760 914,732 933,734 905,690 870,656 830,628 800,606'),WT],
 [p('764,598,16.7 850,598,16.5 938,592,16.3 936,560,16.85 938,520,17.7 944,478,18.5 905,473,18.5 850,477,18.5 812,487,18.45 788,488,18.4 780,520,17.9 768,565,17.2')],
 [p('947,415 972,414 977,452 974,482 971,585 966,600 963,760 958,950 940,946 941,600 937,588 941,560 943,470'),()=>16.15,.8],
 [p('975,498 990,540 1005,592 1018,636 1022,650 1037,655 1068,702 1062,745 1060,800 1063,930 1050,946 1010,965 965,952 963,760 966,600 971,585'),WR],
 // stepped buttress on the left
 [p('168,666 190,690 190,960 186,988 122,975 125,912 119,906 148,870 145,818 132,813 150,790 165,768 158,755 160,716 146,719 152,690'),BL,1.6],
 [p('168,666 205,700 236,719 235,780 243,862 247,905 200,965 186,988 190,960 190,690'),x=>x<190?BL(x):BR(x)]];
const ST=[250,860,380,905],ST2=[600,820,700,915],LT=[800,500,895,580],DR=[230,520,420,600],BLU=[600,500,660,560];
const TOWER=[[p('550,238 567,222 568,188 588,183 604,150 625,112 628,80 636,80 640,112 664,140 690,158 712,172 720,202 740,214 743,260 745,470 747,556 735,540 700,492 655,452 600,412 560,346 553,318 551,300'),TF]];
export function church(S){
 const soft=[];let keep=0;const out={pos:[],nor:[],uv:[],col:[],idx:[]},to=(X,y,d)=>[S[0]-X,y,S[1]+d],at=(x,y,d)=>[(x-CX)/F*d,EYE+(HZ-y)/F*d,d],uv=(x,y)=>[(x-U0)/(U1-U0),1-(y-V0)/(V1-V0)];
 const tri=(A,B,C,n)=>{/* A: {P, x, y} in the building's own space */if(keep)soft.push({P:[A,B,C].map(q=>to(...q.P)),u:[A,B,C].map(q=>uv(q.x,q.y)),n:[-n[0],n[1],n[2]]});const k=out.pos.length/3;for(const q of[A,B,C]){out.pos.push(...to(...q.P));out.nor.push(-n[0],n[1],n[2]);out.uv.push(...uv(q.x,q.y));out.col.push(1,1,1)}out.idx.push(k,k+1,k+2)};
 const mirror=(()=>{const a=[-5.6,16.35],b=[9,19.25],l=Math.hypot(b[0]-a[0],b[1]-a[1]),n=[-(b[1]-a[1])/l,(b[0]-a[0])/l];return P=>{const d=(P[0]-a[0])*n[0]+(P[2]-a[1])*n[1];return[P[0]-2*d*n[0],P[1],P[2]-2*d*n[1]]}})();
 const nrm=(a,b,c,out_)=>{let n=V.norm(V.cross(V.sub(b.P,a.P),V.sub(c.P,a.P)));const m=V.mix(V.mix(a.P,b.P,.5),c.P,.333),o=out_||[m[0]-1,0,m[2]-17.8];if(V.dot(n,[o[0],.6*Math.abs(o[2])+.2,o[2]])<0&&!(n[1]>.25))n=n.map(v=>-v);if(n[1]<-.2)n=n.map(v=>-v);return n};
 const emit=(T,both,o)=>{const n=nrm(...T,o);tri(...T,n);if(both){const M=T.map(q=>({...q,P:mirror(q.P)}));tri(...M,nrm(...M,o&&[-o[0],0,-o[2]]))}};
 // cut a triangle in picture space; the depth runs so that a flat face stays flat
 const cut=(a,b,c,df,k,both,o,sh)=>{if(k===0){const q=[a,b,c].map(v=>({x:v[0],y:v[1],P:V.add(at(v[0],v[1],df?df(v[0],v[1]):1/v[2]),sh||[0,0,0])}));emit(q,both,o);return}const m=(p,q)=>[(p[0]+q[0])/2,(p[1]+q[1])/2,(p[2]+q[2])/2],ab=m(a,b),bc=m(b,c),ca=m(c,a);cut(a,ab,ca,df,k-1,both,o,sh);cut(ab,b,bc,df,k-1,both,o,sh);cut(ca,bc,c,df,k-1,both,o,sh);cut(ab,bc,ca,df,k-1,both,o,sh)};
 const poly=(L,df,both,sh)=>{const T=THREE.ShapeUtils.triangulateShape(L.map(q=>new THREE.Vector2(q[0],q[1])),[]),Q=L.map(q=>[q[0],q[1],q[2]?1/q[2]:0]);for(const[a,b,c]of T)cut(Q[a],Q[b],Q[c],df,3,both,0,sh)};
 // a wall that he did not paint: corners in the building's space, paint from a piece of the picture [x0,y0,x1,y1]
 const plain=[],kind=r=>r===LT?'orange':r===DR?'slate':r===BLU?'blue':r===ST2?'stoneS':'stone',note=(P,r,both,o,inv)=>{for(const M of both?[0,1]:[0]){const q=P.map(v=>{const e=M?mirror(v):v;return to(...e)});let n=V.norm(V.cross(V.sub(q[1],q[0]),V.sub(q[3],q[0])));if(!(V.len(V.cross(V.sub(q[1],q[0]),V.sub(q[3],q[0])))>1e-4))n=V.norm(V.cross(V.sub(q[1],q[0]),V.sub(q[2],q[0])));const m=V.mix(V.mix(q[0],q[1],.5),V.mix(q[2],q[3],.5),.5),w=o?[-o[0]*(M?1:1),0,o[2]*(M?-1:1)]:[m[0]-S[0]+1,0,m[2]-S[1]-17.8];if(V.dot(n,w)<0&&!(n[1]>.25))n=n.map(v=>-v);if(n[1]<-.2)n=n.map(v=>-v);plain.push({P:q,k:kind(r),n:inv?n.map(v=>-v):n})}};
 const quad=(P,r,both,o)=>{const[x0,y0,x1,y1]=r,N=3;note(P,r,both,o);const q=(i,j)=>({P:V.mix(V.mix(P[0],P[1],i/N),V.mix(P[3],P[2],i/N),j/N),x:mix(x0,x1,i/N),y:mix(y1,y0,j/N)});for(let i=0;i<N;i++)for(let j=0;j<N;j++){emit([q(i,j),q(i+1,j),q(i+1,j+1)],both,o);emit([q(i,j),q(i+1,j+1),q(i,j+1)],both,o)}};
 // the rim of a face, pulled back: thickness
 const skirt=(L,df,t,both,back)=>{const c=[0,0];for(const q of L){c[0]+=q[0]/L.length;c[1]+=q[1]/L.length}for(let i=0;i<L.length;i++){const a=L[i],b=L[(i+1)%L.length];if(a[1]>935&&b[1]>935)continue;const A=at(a[0],a[1],df(a[0])),B=at(b[0],b[1],df(b[0])),inn=q=>[q[0]+Math.sign(c[0]-q[0])*Math.min(14,Math.abs(c[0]-q[0])),q[1]+Math.sign(c[1]-q[1])*Math.min(8,Math.abs(c[1]-q[1]))],a2=inn(a),b2=inn(b),off=back||[0,0,t],m=[(a[0]+b[0])/2-c[0],0,0];const sl=Math.abs(a[0]-b[0])>Math.abs(a[1]-b[1])*.7,r=sl?DR:ST,Q=[A,B,V.add(B,off),V.add(A,off)];quad(Q,r,both,[m[0]||.01,0,0]);note(Q,r,both,[m[0]||.01,0,0],1)}};
 for(const[L,df,t]of FACES){keep=df===WR?1:0;poly(L,df,true);keep=0;if(t)skirt(L,df,t,true)}
 // behind what he painted: the base goes on into the ground, and the hidden walls
  const foot=(x0,x1,y,df)=>{const a=at(x0,y,df(x0)),b=at(x1,y,df(x1));quad([[a[0],-1,a[2]],[b[0],-1,b[2]],b,a],ST,true)};foot(183,385,930,W1);foot(385,540,920,W2);foot(540,722,915,W3);foot(745,940,905,WT);foot(965,1063,940,WR);{for(let x=724;x<916;x+=24)foot(x,Math.min(917,x+24),900,CY);foot(120,190,970,BL);foot(190,247,955,BR);foot(528,573,935,()=>12.95);foot(940,958,940,()=>16.15)}
 {const a=at(722,925,14.15),b=at(712,642,14.1);quad([[a[0],-1,a[2]],[a[0]+.5,-1,17.4],[a[0]+.5,6,17.4],[b[0],b[1],b[2]]],ST2,true,[1,0,0]);
  const c=at(694,610,13.85),e=at(507,432,15.9);quad([c,[c[0]+.6,c[1],17.2],[e[0]+.6,e[1],17.2],e],BLU,true,[1,0,0]);quad([at(385,930,14.3),at(385,636,14.3),at(385,636,14.5),at(385,930,14.5)],ST,true);
  // sides of the round chapel to the wall, left end of the choir
  for(const[x,s]of[[724,-1],[917,1]]){const q=at(x,905,15.95);quad([[q[0],-1,15.9],[q[0]+.05*s,-1,17],[q[0]+.05*s,at(x,712,15.95)[1],17],[q[0],at(x,712,15.95)[1],15.9]],ST2,true,[s,0,0])}
  const l=at(183,628,15.7),m=mirror(l);quad([[l[0],-1,l[2]],[m[0],-1,m[2]],m,l],ST2,false,[-1,0,0]);const k=at(200,598,15.8),k2=mirror(k);quad([l,m,k2,k],DR,false,[-1,0,0]);const t=at(366,468,17),t2=mirror(t);for(const[A,B]of[[at(250,578,16.1),k],[at(300,546,16.45),at(250,578,16.1)],[at(338,502,16.75),at(300,546,16.45)],[t,at(338,502,16.75)]])quad([B,mirror(B),mirror(A),A],DR,false,[-1,0,0]);void t2;
  // the two halves meet on the ridge
  for(const[A,B]of[[[366,468,17],[415,458,16.7]],[[415,458,16.7],[455,448,16.1]],[[455,448,16.1],[470,436,15.85]],[[470,436,15.85],[495,427,15.9]],[[905,473,18.5],[944,478,18.5]],[[850,477,18.5],[905,473,18.5]],[[812,487,18.45],[850,477,18.5]],[[788,488,18.4],[812,487,18.45]]]){const a=at(...A),b=at(...B);quad([a,b,mirror(b),mirror(a)],A[0]>700?LT:DR,false,[0,1,0])}
  // roof of the choir between its two gables
  const G=[[553,318],[560,346],[600,412],[655,452],[700,492],[735,540],[776,600],[745,650]].map(q=>at(q[0],q[1],16.9));for(let i=1;i<G.length;i++)quad([G[i],mirror(G[i]),mirror(G[i-1]),G[i-1]],i<7?LT:ST2,false,[1,0,0]);const Gl=[[541,320],[512,415],[505,436]].map(q=>at(q[0],q[1],16.9));for(let i=1;i<3;i++)quad([Gl[i],mirror(Gl[i]),mirror(Gl[i-1]),Gl[i-1]],LT,false,[-1,0,0]);
  const r=at(1063,930,WR(1063)),rt=at(1068,702,WR(1068)),rm=mirror(rt);quad([[r[0],-1,r[2]],[mirror(r)[0],-1,mirror(r)[2]],rm,rt],ST2,false,[1,0,0]);for(const[a,b]of[[[975,498],[990,540]],[[990,540],[1005,592]],[[1005,592],[1018,636]],[[1018,636],[1068,702]]]){const A=at(a[0],a[1],WR(a[0])),B=at(b[0],b[1],WR(b[0]));quad([B,mirror(B),mirror(A),A],LT,false,[1,0,0])}}
 // the tower: front as painted, its right side as painted, the other two sides with the paint of the front
 {const[L,df]=TOWER[0],a=at(550,300,20.6),b=at(740,300,19.6),s=at(797,300,22.3),v=[s[0]-b[0],0,s[2]-b[2]],uu=[b[0]-a[0],0,b[2]-a[2]];
  poly(L,df,false);poly(L,df,false,v);
  keep=1;poly(p('740,214 770,222 795,234 798,320 812,332 814,466 790,482 760,474 745,470 743,260'),TR,false);keep=0;
  const T=(i,j,h)=>V.add(V.add([a[0],h,a[2]],uu,i),v,j),hh=y=>at(640,y,20.1)[1],top=hh(214),piece=(i0,j0,i1,j1,h0,h1,r,o)=>quad([T(i0,j0,h0),T(i1,j1,h0),T(i1,j1,h1),T(i0,j0,h1)],r,false,o);
  piece(0,1,0,0,hh(470),top,[556,216,738,470],[-1,0,0]);piece(0,1,0,0,-1,hh(470),ST2,[-1,0,0]);piece(0,0,1,0,-1,hh(470),ST2,[0,0,-1]);piece(1,0,1,1,-1,hh(440),ST2,[1,0,0]);piece(0,1,1,1,-1,hh(440),ST2,[0,0,1]);piece(1,.02,1,1,hh(470),top,[745,236,793,455],[1,0,0]);
  // saddle roof
  const ap=hh(112),e=.08;quad([T(1+e,-e,top-.15),T(1+e,1+e,top-.15),T(.43,1+e,ap),T(.43,-e,ap)],DR,false,[1,0,0]);quad([T(-e,-e,top-.15),T(-e,1+e,top-.15),T(.43,1+e,ap),T(.43,-e,ap)],DR,false,[-1,0,0]);
 const bk={o:to(...T(0,1,0)),u:0,n:0,w:0,g:2.1};{const e=to(...T(1,1,0));bk.w=V.sub(e,bk.o);bk.u=V.norm(bk.w);bk.n=V.norm([0-bk.u[2],0,bk.u[0]]);if(bk.n[2]<0)bk.n=bk.n.map(v=>-v)}out.back=bk}
 const X=q=>[S[0]-q[0],S[1]+q[2]],blocks=[];const pl=[[-5.2,16.3],[-3.6,15.6],[-1.9,15.2],[-.1,14.5],[1.5,15.2],[3.6,15.7],[5.4,17.4],[7,18.2],[8,19.2],[2,17],[-3.4,17],[0,17]];for(const[a,d]of pl){const r=a>3&&a<4?1.45:1.25,m=mirror([a,0,d]);blocks.push([...X([a,0,d]),r],[...X(m),r])}{const b=[1.6,0,21.5];blocks.push([...X(b),2.1],[...X([3.1,0,21.4]),1.6],[...X([-5.9,0,14.8]),.9],[...X([5.9,0,16.5]),.7]);}
 return{pos:new Float32Array(out.pos),nor:new Float32Array(out.nor),uv:new Float32Array(out.uv),col:new Float32Array(out.col),idx:out.idx,blocks,plain,soft,back:out.back,top:(x,y,d)=>to(...at(x,y,d))}}
// where the ground round the church takes its colour: the place in his picture of a point as seen from his fork
export const churchPx=(S,x,h,z)=>{const d=z-S[1];return d>.5?[CX+(S[0]-x)/d*F,HZ+(EYE-h)/d*F,d]:null};
// distance to the middle line of the building
export const churchD=(S,x,z)=>{const a=[S[0]+3.6,S[1]+16.8],b=[S[0]-7.2,S[1]+18.9],ex=b[0]-a[0],ez=b[1]-a[1],t=clamp(((x-a[0])*ex+(z-a[1])*ez)/(ex*ex+ez*ez));return Math.hypot(x-a[0]-ex*t,z-a[1]-ez*t)};
