// Bathers at Asnières (1884). Metres, the water is at height 0. The painter sits at 0,0 and looks towards -z.
// Written again (Dec 2026): real bodies measured in the painting (seurat_people.js), and all paint from the painting itself. In 1884 Seurat did not yet use dots: grass in short crossed strokes, water in long flat ones, skin smooth.
import{RNG,V,noise,fbm,mix,smooth,clamp,ell,cap,box,shape,mesh,scatter,hex}from'../util.js';
import{World,THREE}from'../engine.js';import{paintBox,toner,clad,lum}from'../dots.js';import{Geo,person}from'../street.js';import{people,POLY,OVER}from'./seurat_people.js';import{load}from'../stage.js';
const SUN=V.norm([-.5,.72,.36]),O=globalThis.__opt||{},W=2200,HP=1460,HZ=543,F=2000,EY=1.2,FOV=2*Math.atan(HP/2/F)*180/Math.PI,SHIFT=1-2*HZ/HP;
const line=(pts)=>x=>{if(x<=pts[0][0])return pts[0][1];for(let i=1;i<pts.length;i++)if(x<=pts[i][0]){const a=pts[i-1],b=pts[i],t=(x-a[0])/(b[0]-a[0]);return mix(a[1],b[1],t*t*(3-2*t)*.5+t*.5)}return pts.at(-1)[1]};
// where the bank meets the water, for every z (measured from the painting)
const SHORE=line([[-150,-44],[-100,-30],[-40,-11.5],[-16,-3.9],[-12,-2.7],[-8.6,-1.15],[-7.2,-.95],[-4.3,.02],[-3.1,.72],[-2.2,1.02],[0,1.35],[6,2.1],[20,1.2],[45,5],[150,30]]);
const RIGHT=line([[-150,90],[-90,40],[-78,22],[-70,27],[-45,40],[0,47],[60,52],[150,70]]);
function height(x,z){const s=SHORE(z)-x,r=x-RIGHT(z);if(z<-152)return .5+smooth(-152,-175,z)*1.5;if(r>0)return -.9+1.9*smooth(-.3,2.5,r)+r*.02;
 const e=s+.1*noise(x*.9,z*.9);if(e<0)return Math.max(-1.6,e*.62-.05);return .34*smooth(-.02,.42,e)+Math.max(0,e-.4)*.055*smooth(26,6,e)+smooth(6,30,e)*.7+.05*noise(x*.5,z*.5,2)*smooth(.5,2,e)}
const inside=(P,x,y)=>{let s=false;for(let i=0,j=P.length-1;i<P.length;j=i++){const a=P[i],b=P[j];if((a[1]>y)!==(b[1]>y)&&x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0])s=!s}return s};
const BB={};for(const n in POLY){const x=POLY[n].map(p=>p[0]),y=POLY[n].map(p=>p[1]);BB[n]=[Math.min(...x),Math.min(...y),Math.max(...x),Math.max(...y)]}
const inP=(n,u,v)=>{const b=BB[n];return u>=b[0]&&u<=b[2]&&v>=b[1]&&v<=b[3]&&inside(POLY[n],u,v)},mask=(n,u,v)=>inP(n,u,v)&&!(OVER[n]||[]).some(m=>inP(m,u,v));

export default async function(R,step){const img=[...document.querySelectorAll('.work')].find(e=>e.dataset.id==='seurat')||await load('../paintings/seurat.jpg');
 const w=new World(R,{brush:'dot',own:true,shift:SHIFT,sun:SUN,relief:.05,streak:.06,gloss:0,vibe:.5,cloud:0,gust:.8,haze:.0002,hazeCol:hex('#c3ccd2'),foam:0,swell:1}),rnd=RNG(1884),B=paintBox(img,W,rnd),tone=toner({sun:SUN,lit:[.03,.02,-.005],shade:[.015,.025,.08],k:.68}),kit={w,box:B,rnd,tone};
 await step(.08);
 const px=(x,y,z)=>{const d=-z;if(d<1)return null;const u=1100+x/d*F,v=HZ+(EY-y)/d*F;return u<4||u>W-4||v<4||v>HP-4?null:[u,v]};
 // everything in the painting that stands in front of something else, with a margin
 const GW=550,GH=365,OC=new Uint8Array(GW*GH);for(let j=0;j<GH;j++)for(let i=0;i<GW;i++){const u=i*4+2,v=j*4+2;for(const n in POLY)if(inP(n,u,v)||inP(n,u-8,v)||inP(n,u+8,v)||inP(n,u,v-8)||inP(n,u,v+8)){OC[j*GW+i]=1;break}}
 const hid=(u,v)=>OC[clamp(Math.floor(v/4),0,GH-1)*GW+clamp(Math.floor(u/4),0,GW-1)]||u<260&&v>1380; // the signature too
 const bank=(u,v)=>{let z=(EY-.4)/Math.max(.004,(v-HZ)/F);for(let i=0;i<5;i++)z=(EY-Math.max(0,height((u-1100)/F*z,-z)))/Math.max(.004,(v-HZ)/F);return[(u-1100)/F*z,-z]};
 // kinds of paint: 0 grass in the sun, 1 sand, 2 water, 4 grass in the shade; by height in the picture
 const kind=c=>{const l=lum(c);return l>.66&&c[0]>c[1]*1.01?1:l<.45||c[2]>c[1]*1.02?4:0},LI=[0,1,2,3,4].map(()=>Array.from({length:15},()=>[]));
 for(let j=Math.ceil((HZ+20)/4);j<GH-1;j++)for(let i=1;i<GW-1;i++)if(!OC[j*GW+i]){const u=i*4+2,v=j*4+2;if(hid(u,v))continue;const[x,z]=bank(u,v),h=height(x,z),c=B.soft(u,v);if(z<-150)continue;const k=h<=.0?2:h<.16?-1:kind(c);if(k<0||k===2&&(c[1]>c[2]*1.02||lum(c)>.74&&v>620))continue;LI[k][Math.floor(v/100)].push([u,v])}
 for(const K of LI)for(const l of K){l.m=[0,0,0];for(let i=0;i<60&&l.length;i++)l.m=V.add(l.m,B.soft(...l[Math.floor(rnd()*l.length)]),1/60)}
 const take=(k,v,x,z,s=1)=>{const j0=clamp(Math.floor((v+(rnd()-.5)*(k===2?40:130))/100),0,14),g=1+(k===2?.05:.1)*noise(x*.9*s,z*.9*s)+.05*noise(x*3.1*s,z*3.1*s);for(let r=0;r<15;r++)for(const j of[j0+r,j0-r]){const l=LI[k][j];if(l&&l.length>40){let b=9,q;for(let i=0;i<9;i++){const p=l[Math.floor(rnd()*l.length)],c=B.soft(p[0],p[1]),e=Math.abs(c[0]-l.m[0]*g)+Math.abs(c[1]-l.m[1]*g)+Math.abs(c[2]-l.m[2]*g);if(e<b){b=e;q=p}}return q}}return[700,980]};
 const FIG=people({F,HZ,EY,box:B,mask}),SH=[]; // shadows behind the painter, thrown to the right and away
 await step(.2);
 const TREES=[],path=(x,z)=>Math.abs(x+4.4+1.6*Math.sin(z*.16)+.7*Math.sin(z*.4));
 for(const[x,z,s]of[[-7,13,1],[-15,8,1.15],[-3.5,24,1.1],[-19,20,1.2],[-12,33,1.2],[-26,-6,1.1],[-24,34,1.3],[-9.5,21,.9]])TREES.push([x,z,2.7*s,s]);
 const shade=(x,z)=>{let s=0;for(const[a,b,r]of TREES){const e=((x-a-r*.55)*.8)**2+(z-b+r*.4)**2;s=Math.max(s,smooth(1.3,.7,Math.sqrt(e)/r+.3*noise(x*.8,z*.8)))}for(const[a,b,r]of SH){const e=((x-a-r*1.1)/(r*1.7))**2+((z-b+r*.7)/(r*.75))**2;s=Math.max(s,smooth(1.1,.6,e))}return s};
 const cF=B.mean(1990,535,2190,560);
 const fn=(x,z)=>{const h=height(x,z),D=-z,v=px(x,Math.max(0,h),z),see=v&&v[1]>HZ+6&&!hid(v[0],v[1]);
  if(h<=0){let q=null,f=clamp((D-6)*.45,0,16);if(see){q=[v[0]+(rnd()-.5)*f,v[1]+(rnd()-.5)*f*.7];const c=B.soft(q[0],q[1]);if(c[1]>c[2]*1.1||hid(q[0],q[1])||rnd()<.6*smooth(9,28,D))q=null}if(!q)q=take(2,v?v[1]:clamp(HZ+EY/Math.max(1.8,Math.hypot(x,z)*.8)*F,640,1400),x,z,.6);return{h:0,m:2,s:0,a:0,ink:[q[0]/W,1-q[1]/HP,see?.005:.008,1],c:B.soft(q[0],q[1])}}
  let q=null,k;const far=z<-140||x>RIGHT(z)-1;if(see&&h>.06&&!far){const g=Math.min(v[0],W-v[0],HP-v[1])/90;if(g>1||rnd()<g+.1){q=v;k=kind(B.soft(v[0],v[1]));if(D>20&&k===2)q=null}}
  if(!q){if(far){k=rnd()<.25?1:4;q=[1980+rnd()*200,535+rnd()*28];if(rnd()<.4)q=take(4,900,x,z)}else{const s=v&&D<8&&v[1]<HP?0:shade(x,z);k=s+(rnd()-.5)*.35>.5?4:0;if(z>.5&&path(x,z)<.62*smooth(.6,3.6,z)-.12+.25*noise(x*1.9,z*1.9)+.25*(rnd()-.5)||h<.2&&rnd()<.2)k=1;q=take(k,v?v[1]:z>-1?1000+350*rnd():clamp(HZ+.8/Math.max(.6,D)*F,620,1400),x,z)}}
  if(far)return{h,m:3,s:0,a:.3,ink:[q[0]/W,1-q[1]/HP,.012,1],c:cF};return{h,m:k===1?1:k===4?3:0,s:0,a:1.2*noise(x*1.3,z*1.3)+1.1,ink:[q[0]/W,1-q[1]/HP,.005,1],c:B.soft(q[0],q[1])}};
 const pl=[hex('#8a9a60')],ps=[B.mean(1650,900,1840,1250),B.mean(850,650,1060,760)];
 w.field(fn,[{pal:pl,len:2.3,wid:.8,tilt:.9,bend:.6,spread:1,dens:1.25,drop:.05},{pal:pl,len:1.8,wid:1,spread:1,dens:1.2,drop:.05},{pal:ps,len:3.8,wid:.72,spread:.03,reflect:.12,dens:1.4,drop:0},{pal:pl,len:2.3,wid:.8,tilt:.9,bend:.6,spread:1,dens:1.25,drop:.05}],
  {ink:B.tex,near:70,nearN:1000,far:460,cx:0,cz:-12,wmin:.0085,cover:.95,fine:14,step:.16,rings:8,R0:2.2,cap:26000,steep:true,water:true,raw:height,eye:1.4,lift:.08});
 await step(.36);
 // ---- the people
 const blocks=[],eye=[0,EY,0],BIG={boy:150000,lying:120000,redhat:80000,hatman:90000,clothes:60000,dog:34000,strawhat:26000};
 const paintOf=q=>(p,n)=>{const e=V.sub(eye,p),l=V.len(e),f=V.dot(n,e)/l;if(f<.1)return null;const v=px(p[0],p[1],p[2]);if(!v)return null;const m=q.masks[0],g=q.d<4?9:q.d<8?7:3;return mask(m,v[0],v[1])&&mask(m,v[0]-g,v[1])&&mask(m,v[0]+g,v[1])&&mask(m,v[0],v[1]-g)&&mask(m,v[0],v[1]+g)?[v[0],v[1],smooth(.1,.5,f)]:null};
 const put=n=>{const q=FIG[n];return clad(kit,q.g,{W:q.W,max:BIG[n]||24000,cover:2,maxS:12,len:n==='boy'||n==='redhat'||n==='backboy'?1.9:1.6,face:q.free?undefined:paintOf(q),sp:.45,split:n==='boy'?.9:0,vibe:.12,tol:.55})};
 const local=n=>{const q=FIG[n];return q.loc=q.loc||new Geo().merge(q.g,{at:q.foot.map(v=>-v)})};
 const br=(n,path)=>{const p=FIG[n].foot;w.travel(p,path||(t=>[0,.0015*Math.sin(t*1.1+p[0]*3),0,0,.0025*Math.sin(t*1.1+p[0]*3)]),()=>put(n))};
 for(const n of['clothes','strawhat','heap'])put(n);br('boy');br('hatman');br('lying');br('man1');br('man2');await step(.46);
 br('redhat',t=>[0,.006*Math.sin(t*.9),0,.05*Math.sin(t*.4),.012*Math.sin(t*.9)]);br('backboy',t=>[.03*Math.sin(t*.3),.012*Math.sin(t*.8),0,.12*Math.sin(t*.25),0]);br('dog');br('dogtail',t=>[0,0,0,.14*Math.sin(t*2.7)*(.5+.5*Math.sin(t*.35)),.03*Math.sin(t*2.7)]);
 br('ferry',t=>[4*Math.sin(t*.035),.02*Math.sin(t*.8),0,0,.008*Math.sin(t*.7)]);br('sculler',t=>[6*Math.sin(t*.045)+.2*Math.sin(t*1.5),.012*Math.sin(t*3),0,0,.006*Math.sin(t*1.5)]);
 for(const[n,a,v]of[['sail1',6,.02],['sail2',9,.014],['sail3',-9,.016]])br(n,t=>[a*Math.sin(t*v),.03*Math.sin(t*.9+a),0,0,.03*Math.sin(t*.6+a)]);
 for(const[n,r]of[['boy',.34],['redhat',.2],['backboy',.22],['hatman',.42],['clothes',.3],['heap',.2],['man1',.42],['man2',.5]])blocks.push([FIG[n].foot[0],FIG[n].foot[2],r]);for(const[x,r]of[[260,.2],[430,.22],[640,.22],[850,.2],[1080,.15],[1300,.14]])blocks.push([(x-1100)/F*1.88,-1.88,r]);
 await step(.52);
 // ---- others on the meadow and in the water, behind the painter; on the far bank, the island of La Grande Jatte, people under parasols
 {const G0=(x,z)=>Math.max(0,height(x,z));for(const[n,x,z,a]of[['hatman',-1.2,7.5,2.6],['hatman',-7.6,-6.4,.4],['lying',-9.2,3.6,1.9],['man1',-5.6,16.4,-1.2],['man2',-1.6,14.6,2.2],['clothes',-.2,8.6,1.2],['heap',-8.4,2.9,.6],['man1',-13,-9,.6]]){SH.push([x,z,n==='man1'?.3:.4]);clad(kit,local(n),{at:[x,G0(x,z),z],yaw:a,W:Math.max(.0075,FIG[n].W*.7),max:26000,cover:1.9,maxS:11,sp:.8,vibe:.12});blocks.push([x,z,n==='lying'?.6:.45])}
  for(const[n,x,z,a]of[['backboy',3.4,5.4,2.6],['redhat',3.1,10.8,-2.2],['backboy',4.6,11.7,1.1]]){const y=n==='redhat'?-.02:0;w.travel([x,0,z],t=>[.05*Math.sin(t*.3+x),.012*Math.sin(t*.8+z),0,.15*Math.sin(t*.22+x),0],()=>clad(kit,local(n),{at:[x,y,z],yaw:a,W:FIG[n].W*.8,max:24000,cover:1.9,maxS:11,sp:.75,len:1.9,vibe:.12}));blocks.push([x,z,.25])}
  const P=[person({coat:'#2e2c40',skirt:1,skirtc:'#5c5a88',hat:'bonnet',hatc:'#2a2838',l:{e:[.27,1.2,.1],h:[.17,1.3,.2]},r:{e:[-.27,1.2,.1],h:[-.15,1.05,.2]},um:{tip:[.2,2.2,.1],R:.5,H:.2,c:'#33323f'}}),person({coat:'#4c4a60',pants:'#4a4048',hat:'top',hatc:'#262432'}),person({coat:'#a04a3a',skirt:1,skirtc:'#d8a8a4',hat:'bonnet',hatc:'#9ab0cc',l:{e:[.27,1.2,.1],h:[.14,1.3,.2]},r:{e:[-.27,1.2,.1],h:[.05,1.3,.2]},um:{tip:[.05,2.25,0],R:.52,H:.22,c:'#c8543c'}}),person({coat:'#e6e0dc',skirt:1,skirtc:'#e6e0dc',hat:'wide',hatc:'#c8d0dc',s:.62})];
  for(const[i,x,dz,a]of[[0,26,-79.6,2.7],[1,26.9,-79.4,2.6],[2,31,-74,3],[3,31.9,-73.8,3],[1,41.5,-50,1.6],[2,45,-45,1.2],[0,49.5,-12,1.9],[1,50.4,-12.5,1.9]]){const X=Math.max(x,RIGHT(dz)+1.4);clad(kit,P[i],{at:[X,height(X,dz),dz],yaw:a+Math.PI,W:.036,max:9000,cover:1.8,maxS:8})}}
 await step(.58);
 // ---- trees: a dark body and clumps of short strokes; where the painting shows them, in its own paint
 const LTs=[[110,380,330,450],[2080,60,2190,150],[1880,170,2000,260]],MD=[[250,220,330,340],[460,330,500,450],[1900,260,2050,340]],DKs=[[1960,400,2150,480],[2060,280,2180,400]],from=b=>{const q=b[Math.floor(rnd()*b.length)];return[mix(q[0],q[2],rnd()),mix(q[1],q[3],rnd())]};
 const sky=c=>c[2]>c[1]*1.0&&lum(c)>.5||lum(c)>.74;
 const tree=(parts,o)=>{const f0=shape(parts.map(([c,r])=>({d:ell(c,r),c:0})),o.k||.6),f=p=>f0(p)+(o.rough||.3)*fbm(p[0]*(o.fr||.7),p[1]*(o.fr||.7),p[2]*(o.fr||.7));let lo=[1e9,1e9,1e9],hi=[-1e9,-1e9,-1e9];for(const[c,r]of parts)for(let i=0;i<3;i++){const g=.5+(o.rough||.3)*1.1;lo[i]=Math.min(lo[i],c[i]-r[i]-g);hi[i]=Math.max(hi[i],c[i]+r[i]+g)}
  const m=mesh(f,lo,hi,o.res);if(!m.idx.length)return;const grad=p=>V.norm([0,1,2].map(i=>{const a=[...p],b=[...p],e=o.res*.6;a[i]+=e;b[i]-=e;return f(a)-f(b)})),y0=lo[1],sw=p=>clamp((p[1]-y0)*.03,0,.4),see=(p,g)=>{if(!o.see||g[2]<-.3)return null;const v=px(p[0]+(rnd()-.5)*o.W,p[1],p[2]);return v&&!hid(v[0],v[1])&&!sky(B.soft(v[0],v[1]))?v:null};
  const lit=(p,g)=>V.dot(g,SUN)*.7+.22*fbm(p[0]*1.1,p[1]*1.1,p[2]*1.1)-(o.dark||0),L1=B.mean(130,390,320,440),M1=B.mean(260,240,320,330),D1=B.mean(1980,410,2140,470);
  w.base(m,p=>{const g=grad(p),v=see(p,g);if(v)return B.soft(v[0],v[1]).map(x=>x*.94);const l=lit(p,g);return(l>.15?V.mix(M1,L1,smooth(.15,.7,l)):V.mix(D1,M1,smooth(-.6,.15,l))).map(x=>x*.92)},false,{sway:1,at:sw});
  const area=scatter(m,0,rnd).area,n=Math.min(o.max||26000,Math.round(area*2.9/(o.W*o.W*1.5))),L=[];for(let p of scatter(m,n,rnd)){const g=grad(p);p=V.add(p,g,(rnd()*rnd()+.02)*(o.fluff||.5));const v=see(p,g),l=lit(p,g)+(rnd()-.5)*.6,o2=!v&&o.see&&px(p[0],p[1],p[2]);let c;if(o2&&hid(o2[0],o2[1])&&o2[1]>330&&o2[0]>1700){const q=from(DKs);c=B.at(q[0],q[1])}else if(v)c=B.at(v[0],v[1]);else{const q=from(l>.4?LTs:l>-.05?MD:DKs);c=B.at(q[0],q[1])}L.push({p,d:V.norm(V.cross(g,[rnd()-.5,rnd()-.5,rnd()-.5])),n:g,L:o.W*(1.4+rnd()*.8),W:o.W*(.75+rnd()*.35),c,sway:sw(p)})}w.marks(L,{sway:1,pad:1,maxS:o.maxS||6,lift:.15,vibe:.3})};
 const pop=(x,z,h,r,Wm)=>{const y=height(x,z)-.2;tree([[[x,y+h*.3,z],[r,h*.32,r]],[[x,y+h*.52,z],[r*.78,h*.34,r*.78]],[[x+.1,y+h*.75,z],[r*.42,h*.26,r*.42]]],{res:Math.max(.2,r*.14),W:Wm,rough:.35,fr:.9,k:1,fluff:.45,max:32000,see:1})};
 pop(-13.6,-34,7.4,1.35,.05);pop(-11,-35,4.9,.95,.045);pop(-12.6,-37,4.4,1,.055);tree([[[-17.5,3.4,-37],[2.6,2.3,2.2]],[[-20.3,2.5,-36],[2.6,1.7,2]],[[-15.6,2.3,-35.5],[1.5,1.5,1.4]]],{res:.34,W:.06,rough:.7,fr:.8,fluff:.5,max:34000,see:1});
 // right bank: heavy trees over the water
 tree([[[24.5,3.4,-73],[3,3.6,3.2]],[[29,6.4,-71],[4.8,6.4,5]],[[34.5,8.6,-67],[5.5,8,5.5]],[[31,3.2,-68],[5,3.4,4]],[[39,6,-62],[5.4,6,5.5]]],{res:.62,W:.14,rough:1.5,fr:.34,k:1.5,fluff:1,max:60000,maxS:4,see:1});await step(.64);
 tree([[[46,6,-52],[5.5,6.2,6]],[[50,8.4,-42],[6,8,6]],[[52,5,-31],[5,5,6]],[[56,8,-22],[6,7.6,6]]],{res:.7,W:.17,rough:1.5,fr:.34,k:1.5,fluff:1,max:44000,maxS:4,dark:.1});tree([[[57,5,-8],[5.5,5.2,6]],[[58,8,5],[6,7.8,6]],[[60,5,19],[5.5,5,7]],[[61,8,34],[7,8,8]]],{res:.8,W:.19,rough:1.5,fr:.34,k:1.5,fluff:1,max:40000,maxS:4,dark:.1});
 // behind the painter: shade trees on the meadow
 for(const[x,z,,s]of TREES){const y=height(x,z);tree([[[x,y+4.5*s,z],[2.7*s,1.9*s,2.6*s]],[[x+.9*s,y+5.9*s,z-.3],[1.8*s,1.3*s,1.8*s]],[[x-1.5*s,y+3.7*s,z+.7],[1.6*s,1.1*s,1.5*s]],[[x+1.7*s,y+3.9*s,z+.5],[1.5*s,1.2*s,1.5*s]],[[x-.3*s,y+3.5*s,z-1.5*s],[1.7*s,1*s,1.3*s]]],{res:.36,W:.05,rough:1.05,fr:.95,k:.6,fluff:.4,max:40000,maxS:8});
  const g=new Geo();g.sdf([{d:cap([x,y-.2,z],[x+.35*s,y+3.6*s,z],.19*s,.11*s),c:hex('#8a7068')},{d:cap([x+.1,y+2.2*s,z],[x-1*s,y+3.7*s,z+.4],.09*s,.06),c:hex('#8a7068')}],[x-1.3*s,y-.1,z-.5],[x+.9,y+3.9*s,z+.8],.08,.1);clad(kit,g,{W:.02,max:16000,cover:1.9,maxS:10,len:2.2,sp:1.2});blocks.push([x,z,.3*s])}
 // distant woods closing the meadow
 for(const[a,d,h]of[[1.7,80,8],[2.05,92,11],[2.4,84,9],[2.75,96,12],[3.1,86,9],[3.5,94,11],[3.9,82,8],[4.3,90,10],[4.62,78,8]]){const x=-Math.sin(a)*d,z=-Math.cos(a)*d,q=[];for(let i=-1;i<2;i++)q.push([[x+i*9*Math.cos(a)+rnd()*2,1.2+h*(.42+.12*i*i*rnd()),z-i*9*Math.sin(a)],[8,h*(.42+rnd()*.14),6]]);tree(q,{res:1.1,W:.16,rough:2.2,fr:.2,k:2,fluff:1.2,max:13000,maxS:3})}
 await step(.74);
 // ---- buildings, bridge, chimneys, the wall
 const bx=[];const BX=(c,r,col,a)=>bx.push({c,r,col:hex(col),a});
 const Y=.6;for(let x=-42;x<34;x+=6.4)BX([x,1.6,-140],[.75,1.8,1.6],'#cfc8b8');BX([-5,4.05,-140],[40,.62,1.9],'#dcd6c6');BX([-5,4.85,-140],[40,.16,2],'#c9c0b4');BX([-5,3.4,-139],[40,.12,1.2],'#a7a8ae');
 for(const[x,z,h,r]of[[-33,-196,17,.5],[-23,-200,21,.55],[-18,-205,12,.45],[-10,-196,15,.5],[-5,-200,11,.45],[7,-197,20,.55],[13,-203,12,.45],[18.5,-200,13,.45],[31,-196,20,.6],[-46,-200,14,.5]])BX([x,h/2+1,z],[r*.62,h/2,r*.62],'#b0a4a6');
 BX([-6,5,-190],[22,4.2,3],'#c4a995');BX([-14,9.8,-190],[6,.9,2.6],'#b89c8c');BX([20,5,-188],[14,3.7,3],'#bba896');BX([39,6,-172],[6.6,4.4,4],'#ece0c4');BX([42,10.8,-172],[4.2,.8,3.4],'#cdb9a2');BX([34,4.2,-166],[4.6,1.7,3],'#ddd0b8');BX([54,5,-165],[5.4,3.2,4],'#c79f84');BX([51,3,-160],[7,1.2,2],'#d8d0be');
 BX([-17.5,1.2,-31],[9,.42,.14],'#f6f0e4');BX([-11.4,2.1,-32.5],[.55,1.15,.6],'#f8f0e6');BX([-11.4,3.32,-32.5],[.66,.12,.7],'#be8a76');BX([-16.5,2.9,-41],[2.6,1.7,1.6],'#f0e8dc');BX([-16.5,4.8,-41],[2.8,.25,1.8],'#b7806b');BX([-26,3,-34],[2,2,2],'#ece2d4');BX([-26,5.2,-34],[2.2,.25,2.2],'#b67e68');
 {const pos=[],idx=[],col=[],L=[];const F=[[0,1,2,1],[0,1,2,-1],[1,0,2,1],[1,0,2,-1],[2,0,1,1],[2,0,1,-1]];
  for(const b of bx)for(const[a,u,v,s]of F){const n=[0,0,0];n[a]=s;let l=clamp(V.dot(n,SUN)*.6+.5);const cc=V.mix(b.col.map((x,i)=>x*[.72,.74,.84][i]),b.col,l),o=pos.length/3;for(const[i,j]of[[-1,-1],[1,-1],[1,1],[-1,1]]){const p=[...b.c];p[a]+=s*b.r[a];p[u]+=i*b.r[u];p[v]+=j*b.r[v];pos.push(...p);col.push(cc)}idx.push(o,o+1,o+2,o,o+2,o+3);
    const far=b.c[2]<-100,W=far?.14:.035,ar=4*b.r[u]*b.r[v],nn=Math.min(16000,Math.round(ar*2.2/(W*W*1.5)));if(V.dot(n,V.sub([0,1.3,0],b.c))<-20)continue;for(let k=0;k<nn;k++){const p=[...b.c];p[a]+=s*b.r[a];p[u]+=(rnd()*2-1)*b.r[u];p[v]+=(rnd()*2-1)*b.r[v];L.push({p,d:V.norm([1,rnd()*.4,.2]),n,L:W*1.6,W:W*(.8+rnd()*.4),c:(()=>{const v=s>0&&a===2&&px(p[0],p[1],p[2]);if(v&&!hid(v[0],v[1])){const q=B.soft(v[0],v[1]);if(Math.abs(q[0]-cc[0])+Math.abs(q[1]-cc[1])+Math.abs(q[2]-cc[2])<.45)return B.at(v[0],v[1])}return B.dot(cc,.7)})(),far})}}
  let i=0;w.base({pos,idx},()=>col[i++],true);w.marks(L.filter(m=>m.far),{pad:1,maxS:3});w.marks(L.filter(m=>!m.far),{pad:1,maxS:6})}
 // reeds in the water, small flowers in the grass, tufts
 {const L=[];for(let i=0;i<3600;i++){const t=rnd(),u=1330+t*470,d=8.8+.5*noise(t*6,2)+(rnd()-.5)*.55,c=B.at(clamp(u,1340,1430)+(t>.25?rnd()*40+140:0),812+rnd()*18);L.push({p:[(u-1100)/F*d,rnd()*rnd()*.075,-d],d:V.norm([.7,(rnd()-.2)*.9,0]),n:[0,.3,1],L:.035+rnd()*.03,W:.01,c,sway:.05})}
  for(let i=0;i<900;i++){const x=-11+rnd()*12,z=-10+rnd()*30;if(SHORE(z)-x<.5||noise(x*.8,z*.8,4)<.12||path(x,z)<.7&&z>0)continue;const h=height(x,z),y=rnd()<.6;for(let k=0;k<5;k++)L.push({p:[x+(rnd()-.5)*.05,h+.06+rnd()*.03,z+(rnd()-.5)*.05],d:[1,0,0],n:[0,1,0],L:.02,W:.012,c:B.dot(y?[.93,.84,.5]:[.95,.93,.86],.5)})}
  for(let i=0;i<620;i++){const x=-13+rnd()*14,z=-9+rnd()*32;if(SHORE(z)-x<.25||path(x,z)<.7&&z>0||z<-1.2&&Math.abs(x/z)<.62)continue;const y=height(x,z),kk=shade(x,z)>.5?4:0;for(let k=0;k<22;k++){const a=rnd()*6.283,r=.03+rnd()*.09,h=.06+rnd()*.12;L.push({p:[x+Math.cos(a)*r,y+h*.5,z+Math.sin(a)*r],d:V.norm([Math.cos(a)*.6,1,Math.sin(a)*.6]),n:[Math.cos(a),.3,Math.sin(a)],L:h,W:.011,c:B.at(...take(kk,1150,x,z)),sway:.06})}}w.marks(L,{pad:.5,sway:1,maxS:7,split:12,vibe:.3})}
 await step(.88);
 // ---- the sky: blue on the left and above, grey towards the factories, the smoke. Every stroke out of his own sky
 {const Rs=560,dirOf=(az,el)=>[Math.sin(az)*Math.cos(el),Math.sin(el),-Math.cos(az)*Math.cos(el)],EL=.12,ok=(u,v)=>{if(u<6||u>W-6||v<8||v>470||hid(u,v))return false;if(u<540&&v>90||u>1690&&v>90||v>395&&u>560){const c=B.soft(u,v);return c[2]>c[1]*.97&&c[2]>c[0]*.98&&lum(c)>.55}return true};
  const src=(az,el,r1,r2)=>{const d=dirOf(az,el);d[1]-=EY/Rs*0;el=Math.max(.001,el);if(d[2]<-.05){const u=1100+d[0]/-d[2]*F,v=HZ-d[1]/-d[2]*F;if(ok(u,v)&&(r1*7.7)%1<Math.min(u,W-u,v+30)/150)return[u,v,2]}
   const n=fbm(d[0]*2.4,d[1]*6,d[2]*2.4),t=clamp(el/.7+.3*n),u=t<.35?mix(600,1000,(r1*13.7)%1):mix(20,960,(r1*13.7)%1),v=t<.35?mix(420,200,t/.35)+(r2-.5)*40:mix(200,12,clamp((t-.35)/.4))+(r2-.5)*50;return[u<560&&v>95?u*.4+560:u,clamp(v,8,430),5]};
  const w2=1024,h2=320,dd=new Uint16Array(w2*h2*4),Fh=THREE.DataUtils.toHalfFloat;for(let j=0;j<h2;j++)for(let i=0;i<w2;i++){const q=src(((i+.5)/w2-.5)*6.28318,(j+.5)/h2*1.69-EL,rnd(),rnd()),k=(j*w2+i)*4;dd[k]=Fh(q[0]/W);dd[k+1]=Fh(1-q[1]/HP);dd[k+2]=Fh(q[2]/W);dd[k+3]=Fh(1)}
  const T0=new THREE.DataTexture(dd,w2,h2,THREE.RGBAFormat,THREE.HalfFloatType);T0.wrapS=THREE.RepeatWrapping;T0.minFilter=T0.magFilter=THREE.NearestFilter;T0.needsUpdate=true;
  const maps=w.skyMaps(d=>{const an=noise(d[0]*7,d[1]*12,d[2]*7)*1.6;return{c:[.7,.75,.82],a:Math.cos(an),b:Math.sin(an)}},null,512,128);
  {const pos=[],idx=[],col=[],A=160,Bn=50,rr=RNG(5);for(let j=0;j<=Bn;j++)for(let i=0;i<=A;i++){const el=-.03+Math.pow(j/Bn,1.3)*1.6,az=i/A*6.28318-Math.PI,p=dirOf(az,el);pos.push(...p.map(x=>x*Rs*1.05));let c=[0,0,0];for(let k=0;k<9;k++){const q=src(az,el,(k+.5)/9,rr());c=V.add(c,B.soft(q[0],q[1]),1/9)}col.push(c);if(j<Bn&&i<A){const a=j*(A+1)+i;idx.push(a,a+1,a+A+1,a+1,a+A+2,a+A+1)}}let i=0;const o=w.base({pos,idx},()=>col[i++],true);o.material=w.underMat({},true);o.material.uniforms.uHaze={value:0}}
  const SA=12,LO=[-.02,.22,.6],HI=[.22,.6,1.571];for(let r=0;r<3;r++)for(let q=0;q<SA;q++){const L=[],ar=(Math.sin(HI[r])-Math.sin(LO[r]))*6.2832/SA,n=Math.round(ar*90000);for(let i=0;i<n;i++){const d=dirOf((q+rnd())/SA*6.2832,Math.asin(mix(Math.sin(LO[r]),Math.sin(HI[r]),rnd())));L.push({p:[d[0]*Rs,d[1]*Rs+EY,d[2]*Rs],d:[1,0,0],n:[0,1,0],L:Rs*.0062*(.8+rnd()*.5),W:Rs*.0030*(.8+rnd()*.4),c:[1,1,1]})}
   const o=w.marks(L,{sky:{uInk:B.tex,uInkS:T0,uInkV:new THREE.Vector4(0,0,0,0),uSkyCol:maps.col,uSkyDir:maps.dir,uSky:new THREE.Vector4(.002,14,Rs,.002),uSmoke:0},pad:60,maxS:3,spread:3,vibe:0});o.material.uniforms.uHaze={value:0}}}
 // rings in the water round the boys
 w.U.uRings.value[0].set(FIG.redhat.foot[0],-3.3,.8,0);w.U.uRings.value[1].set(FIG.backboy.foot[0],-5.9,.8,0);w.U.uRings.value[2].set(.74,-3,.55,0);
 await step(1);
 return{world:w,ground:(x,z)=>Math.max(height(x,z),-.32),start:{x:0,z:0,yaw:0,pitch:0,eye:EY-height(0,0)},eye:1.55,fov:FOV,shift:SHIFT,mark:O.mark||3.6,solid:true,far:1500,radius:42,blocks:[...blocks,[-13.6,-34,1.6]],speed:1.6,name:'seurat',free:(x,z)=>height(x,z)>-.8&&z>-28}}
