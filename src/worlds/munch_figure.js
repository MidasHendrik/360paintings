// The figure of The Scream. At 1.9 metres one pixel of the painting is one millimetre, so everything here is measured in pixels of the painting.
import{V,noise,fbm as fb,mix,smooth,clamp,shape,mesh}from'../util.js';
export function figure({w,see,rnd,skin,P,px,O}){
 const D=1.9,m=(x,y,z=0)=>P(x,y,D-z/1000),mm=v=>v/1000,lum=c=>c[0]*.36+c[1]*.5+c[2]*.14,L3=[0,1,2],MIX=(a,b,t)=>L3.map(i=>a[i]+(b[i]-a[i])*t);
 // distances in the space of the picture: x to the right, y down, z towards the painter, in pixels
 const loc=p=>{const q=px(p);return[q[0],q[1],(D-q[2])*1000]},el=(c,r)=>q=>{const x=(q[0]-c[0])/r[0],y=(q[1]-c[1])/r[1],z=(q[2]-c[2])/r[2],k=Math.hypot(x,y,z),g=Math.hypot(x/r[0],y/r[1],z/r[2]);return k<1e-6?-Math.min(...r):k*(k-1)/g},cp=(a,b,ra,rb=ra)=>{const d=V.sub(b,a),l=V.dot(d,d);return q=>{const x=q[0]-a[0],y=q[1]-a[1],z=q[2]-a[2],h=clamp((x*d[0]+y*d[1]+z*d[2])/l);return Math.hypot(x-d[0]*h,y-d[1]*h,z-d[2]*h)-ra-(rb-ra)*h}};
 const sm=(a,b,k)=>{const h=Math.max(k-Math.abs(a-b),0)/k;return Math.min(a,b)-h*h*k*.25},sx=(a,b,k)=>-sm(-a,-b,k);
 // a tube of ovals along y: [y, middle x, half width, middle z, half depth]
 const oval=T=>q=>{const y=clamp(q[1],T[0][0],T.at(-1)[0]);let i=0;while(i<T.length-2&&y>T[i+1][0])i++;const a=T[i],b=T[i+1],t=clamp((y-a[0])/(b[0]-a[0])),e=t*t*(3-2*t),v=j=>mix(a[j],b[j],e*.5+t*.5),rx=v(2),rz=v(4),k=Math.hypot((q[0]-v(1))/rx,(q[2]-v(3))/rz),d=(k-1)*Math.min(rx,rz)*.92;return Math.max(d,T[0][0]-q[1],q[1]-T.at(-1)[0])};
 // ---- the head: a skull like a light bulb, hollow cheeks, eyes wide open, the mouth an oval hole
 const skull=oval([[748,630,4,-8,4],[756,630,38,-8,44],[772,630,62,-8,72],[795,631,79,-6,92],[822,631,86,-3,102],[850,630,85,0,103],[875,629,79,4,98],[898,628,67,10,86],[920,629,56,18,72],[945,631,46,24,60],[968,632,40,26,52],[986,632,32,26,42],[998,632,18,24,27],[1003,632,5,22,8]]);
 const EYE=[[583,850],[660,851]],zAt=(x,y)=>{let a=0,b=140;for(let i=0;i<18;i++){const c=(a+b)/2;skull([x,y,c])<0?a=c:b=c}return a},ZE=EYE.map(e=>zAt(...e)),ZM=zAt(630,932),ZN=[zAt(613,882),zAt(636,880)];
 const head=q=>{let d=skull(q);if(d>40)return d;
  d=sm(d,cp([623,838,zAt(623,838)-12],[626,884,zAt(626,884)-6],9,11)(q),16);                               // the ridge of the nose
  for(const s of[0,1]){const[x,y]=EYE[s];d=sx(d,-el([x,y,ZE[s]+14],[24,21,24])(q),12);d=sm(d,el([x,y,ZE[s]-13],[15.5,15,15])(q),3);const r=Math.hypot(q[0]-x,(q[1]-y)*1.03);d=sm(d,Math.hypot(r-17.5,q[2]-ZE[s]+3.5)-3.4,5);d=sx(d,-el([x-3+s*6,y+4,ZE[s]+3],[4.5,5,6])(q),2)}
  d=sm(d,cp([566,822,zAt(566,822)-5],[602,824,zAt(602,824)-5],6)(q),12);d=sm(d,cp([643,824,zAt(643,824)-5],[684,824,zAt(684,824)-5],6)(q),12);
  for(const s of[-1,1])d=sx(d,-el([630+s*57,915,76],[17,34,28])(q),22);                                        // hollow cheeks
  d=sx(d,-el([613,882,ZN[0]+7],[5.5,8,12])(q),3);d=sx(d,-el([636,880,ZN[1]+7],[4.5,7,12])(q),3);
  const R=Math.hypot((q[0]-629.5)/17.5,(q[1]-932)/31.5);d=sm(d,(Math.hypot((R-1)*21,q[2]-ZM+4)-7),9);         // lips drawn round the hole
  return sx(d,-el([629.5,933,ZM+6],[14.5,28,46])(q),4)};
 const neck=oval([[975,632,33,-6,38],[1010,632,37,-10,40],[1050,632,52,-16,48],[1085,628,70,-20,55]]);
 // ---- the hands: seen on their edge, pressed flat against the head. Four fingers behind each other, thumb under the jaw
 const chain=(P_,k=6)=>{const C=[];for(let i=1;i<P_.length;i++)C.push(cp(P_[i-1].slice(0,3),P_[i].slice(0,3),P_[i-1][3],P_[i][3]));return q=>{let d=1e9;for(const f of C)d=Math.min(d,f(q));return d}};
 const LF=[chain([[553,924,18,11.5],[543,900,32,11.5],[535,872,37,11.5],[530,845,34,11],[532,816,27,7.5]],12),chain([[551,922,-4,12],[539,892,8,11.5],[530,858,10,11],[527,828,6,10],[530,806,1,7]],12),chain([[551,922,-26,12],[537,892,-20,11],[528,856,-21,10.5],[526,830,-25,9.5],[529,811,-29,7]],12),chain([[551,926,-46,11],[539,900,-49,10],[531,872,-53,9.5],[530,844,-58,7]],12)],
  RF=[chain([[709,922,18,11],[719,898,32,11.5],[725,870,37,11],[724,842,34,10],[720,814,27,7.5]],12),chain([[711,922,-4,12],[722,892,8,11.5],[729,858,10,10.5],[728,828,6,9.5],[723,805,1,7]],12),chain([[711,922,-26,12],[724,892,-20,11],[731,856,-21,10.5],[730,830,-25,9.5],[725,810,-29,7]],12),chain([[711,926,-46,11],[723,900,-49,10],[729,872,-53,9.5],[728,844,-58,7]],12)],
  LP=chain([[553,924,-14,18],[562,950,0,18],[566,982,26,15.5],[566,1018,56,14.5],[561,1062,74,15]],14),RP=chain([[709,922,-14,17],[700,950,0,15],[698,982,26,13],[702,1012,54,12.5],[711,1044,68,13]],14),LT=chain([[560,952,20,9],[571,928,42,9],[577,904,56,7]],10),RT=chain([[698,950,20,8.5],[688,928,42,8.5],[684,904,54,7]],10);
 const hand=(A,p,t)=>q=>{let d=p(q);if(d>190)return d-120;for(const f of A)d=sm(d,f(q),6);return sm(d,t(q),10)},HL=hand(LF,LP,LT),HR=hand(RF,RP,RT);
 // ---- the body: no bones, a dark flame that bends under the sound
 const robe=oval([[985,618,52,-18,50],[1002,617,92,-20,62],[1030,617,122,-20,72],[1080,615,124,-18,78],[1160,611,122,-14,82],[1250,601,112,-8,84],[1330,581,96,-4,80],[1420,563,90,-4,80],[1528,566,97,-8,86],[1680,586,108,-16,98],[1880,612,122,-22,112],[2080,624,136,-24,126],[2244,626,150,-24,140]]);
 const arm=[chain([[522,1012,-14,40],[494,1100,6,39],[497,1192,40,37]],20),chain([[497,1192,40,36],[522,1140,66,33],[553,1088,64,25]],16),chain([[720,1030,-14,33],[732,1110,6,34],[726,1190,38,33]],20),chain([[726,1190,38,32],[724,1130,64,29],[718,1072,62,23]],16)];
 const body=q=>{let d=robe(q);const a=Math.atan2(q[2],q[0]-600),low=smooth(1240,1700,q[1]);d-=(4+9*low)*Math.sin(a*7+q[1]*.0042+1.6*Math.sin(q[1]*.0031))*smooth(1040,1160,q[1])+4*Math.sin(a*13-q[1]*.006)*low;for(const f of arm)d=sm(d,f(q),26);
  d=sx(d,-(Math.max(Math.abs(q[0]-632)*.92-(1062-q[1])*.62,-(q[2]-8))),8);return d};
 const wrap=(f,k=1)=>p=>f(loc(p))/1000*k;
 // ---- colours. In front his own paint, elsewhere the same colours, following the form
 const pool=(x0,y0,x1,y1,ok)=>{const A=[];for(let i=0;i<1600;i++){const c=see(x0+rnd()*(x1-x0),y0+rnd()*(y1-y0));if(!ok||ok(c))A.push(c)}A.sort((a,b)=>lum(a)-lum(b));const B=[];for(let i=0;i<40;i++){const s=A.slice(Math.floor(i/40*A.length),Math.floor((i+1)/40*A.length)+1);B.push(s.reduce((r,c)=>r.map((v,k)=>v+c[k]/s.length),[0,0,0]))}return B};
 const SKIN=pool(572,765,694,905,c=>lum(c)>.3),HAND=pool(526,850,548,905,c=>lum(c)>.33).concat(),ROBE=pool(490,1070,735,1500,c=>lum(c)<.24),LT_=V.norm([-.45,.6,.35]),pk=(A,t)=>A[clamp(Math.floor(t*A.length),0,A.length-1)];
 // may the painter's own paint be used here? Only where the surface looks at him, and only from inside the outline
 const inside=(q,kind)=>{const[x,y]=q;if(y>1522)return false;const c=see(x,y),l=lum(c),warm=c[0]-c[2];return kind==='robe'?l<.27&&!(warm>.16&&l>.16):l>(kind==='hand'?.3:.2)&&warm>.03};
 const colour=(p,n,kind,j=0)=>{const q=loc(p),fr=V.dot(n,V.norm(V.sub([0,1.75,0],p))),nz=fb(q[0]*.012+3,q[1]*.006,q[2]*.012),A=kind==='robe'?ROBE:kind==='head'?SKIN:HAND;
  let c;const l=V.dot(n,LT_),st=kind==='robe'?.42*fb(Math.atan2(q[2],q[0]-600)*3.4,q[1]*.0022,5)+.25*noise(Math.atan2(q[2],q[0]-600)*9,q[1]*.004,2):.26*fb(q[0]*.03,q[1]*.012,q[2]*.05);c=pk(A,Math.max(kind==='robe'?.36:.2,.48+(kind==='robe'?.30:.42)*l+st+j*.3));
  const edge=smooth(.34,.10,fr);if(kind!=='robe')c=MIX(c,[.20,.17,.11],.55*edge*smooth(-.5,.5,-n[2]+.6));
  if(fr>.16){const s=[q[0]-n[0]*7*smooth(.75,.2,fr),q[1]+n[1]*7*smooth(.75,.2,fr)];const k=smooth(.16,.46,fr+.16*nz)*smooth(1518,1380,q[1]+60*nz);let ok=inside(s,kind);if(kind==='head'){const M=Math.hypot((q[0]-629.5)/24,(q[1]-932)/37),e=Math.min(...EYE.map(v=>Math.hypot(q[0]-v[0],q[1]-v[1]))),no=Math.min(Math.hypot(q[0]-613,q[1]-882),Math.hypot(q[0]-636,q[1]-880));if(M<1.05||e<27||no<12)ok=true}if(ok&&k>0)c=MIX(c,see(s[0]+(rnd()-.5)*(j?1.5:0),s[1]),k)}
  // deep in the mouth and the nostrils
  if(kind==='head'){const M=Math.hypot((q[0]-629.5)/15,(q[1]-932)/28.5);if(M<1&&q[2]<ZM-8)c=MIX(c,[.13,.16,.13],smooth(ZM-8,ZM-26,q[2])*.6)}
  return c};
 const bodies=[['robe',body,[455,980,-190],[770,2249,190],.0080,O.rw||.0055,16,O.rn??9000],['head',q=>sm(head(q),neck(q),10),[535,742,-125],[725,1090,135],O.res||.0022,.0030,6,O.hn??7000],['hand',HL,[500,790,-85],[602,1078,85],.0027,.0028,8,O.an??1800],['hand',HR,[668,790,-85],[758,1066,85],.0027,.0028,8,O.an??1800]],solid=[P(610,1300,D)[0],-1.9];
 let tris=0;w.travel([.02,0,-1.9],t=>[0,0,0,.022*Math.sin(t*.53),.006*Math.sin(t*.81)],()=>{for(const[kind,f,lo,hi,res,Wd,len,num]of bodies){
  const a=m(lo[0],hi[1],0),b=m(hi[0],lo[1],0),LO=[Math.min(a[0],b[0])-.02,Math.max(kind==='robe'?-.0:-9,Math.min(a[1],b[1])-.02),-D+lo[2]/1000],HI=[Math.max(a[0],b[0])+.02,Math.max(a[1],b[1])+.02,-D+hi[2]/1000];const g=wrap(f),M=mesh(g,LO,HI,res,true),e=res*.7,gr=p=>V.norm([g([p[0]+e,p[1],p[2]])-g([p[0]-e,p[1],p[2]]),g([p[0],p[1]+e,p[2]])-g([p[0],p[1]-e,p[2]]),g([p[0],p[1],p[2]+e])-g([p[0],p[1],p[2]-e])]),n=M.pos.length/3,Nn=[],Pp=[];for(let i=0;i<n;i++){const p=[M.pos[i*3],M.pos[i*3+1],M.pos[i*3+2]];Pp.push(p);Nn.push(gr(p))}tris+=M.idx.length/3;if(O.dbg){const q=Pp.map(p=>px(p)),r=k=>[Math.min(...q.map(v=>v[k])),Math.max(...q.map(v=>v[k]))].map(v=>+v.toFixed(2));console.error('EXT '+kind,r(0),r(1),r(2))}
  const col=new Float32Array(n*3);for(let k=0;k<n;k++)col.set(colour(Pp[k],Nn[k],kind),k*3);const nor=new Float32Array(n*3);for(let k=0;k<n;k++)nor.set(Nn[k],k*3);
  skin(M.pos,nor,col,M.idx,kind==='robe'?{cx:0,cz:-1.9,k:.9,kr:.5,rim:.9,rc:[.025,.035,.035]}:{cx:.03,cz:-1.9,k:1.1,kr:.16,rim:kind==='head'?.45:.55,rc:[.16,.125,.07],fine:1})}},false);
 return{solid,tris}}
