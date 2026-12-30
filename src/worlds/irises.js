// Irises (1890). The visitor is as small as an insect on the green table: the bouquet is a tree, the plaster wall is the sky. Metres.
// The wall was painted pink; the red faded and left it nearly white. Straight ahead it is the wall of today, behind you it is still pink.
import{RNG,V,noise,fbm,mix,smooth,clamp,pal,pick,cap,ell,shape,mesh,scatter,hex}from'../util.js';
import{World,THREE}from'../engine.js';
const SUN=V.norm([-.45,.7,.55]),TH=Math.atan(286.5/1081),EYE=1.07,D0=14,EDGE=130;
// a point of the painting (998 x 787) at a distance d in front of the painter
const at=(px,py,d=D0)=>{const u=(px-499)/1081,w=(393.5-py)/1081,y=w*Math.cos(TH)+Math.sin(TH),z=Math.cos(TH)-w*Math.sin(TH);return[u/z*d,EYE+y/z*d,-d]},SC=d=>d/1081;
const TAB=pal('#6e9f78 #66a077 #75a880 #7da985 #609a70 #84b08c #5f9670 #8ab494'),TABS=pal('#548a66 #5c9270 #4d8462 #659a76 #4f8a70');
const JUG=[0,0],J=at(470,770);JUG[0]=J[0];JUG[1]=J[2]; // foot of the jug
const O=globalThis.__opt||{};

export default async function(R,step){
 const w=new World(R,{brush:'stroke',sun:SUN,relief:O.relief??.8,streak:.14,gloss:.12,streak2:.07,pulse:.8,glint:.5,gust:.8,haze:0}),rnd=RNG(1890);
 // ---- builders: everything collects strokes and plain underpainting, drawn in a few large batches
 const mk=()=>({L:[],C:[],pos:[],idx:[],col:[],sw:[]});
 const NAVY=pal('#1a2140 #222a4e #171d36 #29345f');
 // a sheet (petal, leaf): f(u,v) gives a point; strokes follow u; both edges get a dark contour
 const sheet=(B,f,o)=>{const nu=o.nu||7,nv=o.nv||4,b=B.pos.length/3,swf=o.sway;for(let i=0;i<=nu;i++)for(let j=0;j<=nv;j++){const p=f(i/nu,j/nv*2-1);B.pos.push(...p);B.col.push(o.under(i/nu,j/nv*2-1));B.sw.push(swf(p));if(i<nu&&j<nv){const a=b+i*(nv+1)+j;B.idx.push(a,a+nv+1,a+1,a+1,a+nv+1,a+nv+2)}}
  const e=.03;for(let k=0;k<o.n;k++){const u=mix(o.i0||0,o.i1||1,Math.pow(rnd(),.85)),v=(rnd()*2-1)*(o.iv||1),p=f(u,v),du=V.sub(f(Math.min(1,u+e),v),f(Math.max(0,u-e),v)),dv=V.sub(f(u,Math.min(1,v+e*2)),f(u,Math.max(-1,v-e*2)));let n=V.norm(V.cross(du,dv));if(k%2)n=n.map(x=>-x);const d=V.norm(du),q=V.sub(f(Math.min(1,u+.16),v),p),kk=V.cross(n,d);
   const L=o.L*(.65+rnd()*.7),lit=clamp(V.dot(n,SUN)*.45+.55);B.L.push({p:V.add(p,n,.012+rnd()*.02),d,n,cv:clamp(-V.dot(V.norm(q),kk)*1.4,-.9,.9),L,W:o.W*(.75+rnd()*.6),c:o.col(u,v,lit,k%2),sway:swf(p)})}
  const cw=o.cw||.05,pts=[];const m=o.m||9;for(let i=0;i<=m;i++)pts.push(f(i/m,-1));for(let i=1;i<=3;i++)pts.push(f(1,-1+i*.5));for(let i=m;i>=0;i--)pts.push(f(i/m,1));
  for(let i=0;i<pts.length-1;i++){const a=pts[i],c=pts[i+1],d=V.sub(c,a),l=V.len(d);if(l<.01)continue;const u=Math.min(1,(i<m?i:pts.length-1-i)/m),n=V.norm(V.cross(d,V.sub(f(u,0),a)));for(const s of[1,-1])B.C.push({p:V.add(V.mix(a,c,.5),n,s*.03),d:V.norm(d),n:n.map(x=>x*s+.0001),cv:.15*(rnd()-.5),L:l*1.55+.03,W:cw*(.7+rnd()*.7),c:pick(o.cc||NAVY,rnd()),sway:swf(a)})}};
 const KIND={
  blue:{d:pal('#242947 #303961 #3d4673 #1c2134'),m:pal('#59699d #6777aa #516095 #7484b2 #606d93'),l:pal('#8f9bc3 #a8b1ce #8390bb #bec5d9'),h:pal('#eee8d8 #d6cda8 #b7893f #f5f1e4 #8c885f')},
  violet:{d:pal('#25213f #332d56 #1e1c32'),m:pal('#5f5f96 #6f6da4 #55598e #696b9c'),l:pal('#9694bf #afaccb #878ab7 #c3c1d6'),h:pal('#ede5cf #c1a054 #9f6a35 #f2eee2')},
  deep:{d:pal('#16192a #20243f #11131e'),m:pal('#3f4c7a #4c5a88 #36406b #566594'),l:pal('#7886af #929ec0 #6876a2'),h:pal('#e6e1ce #c7a65a #a87939')},
  pale:{d:pal('#4c5571 #60687d #3c435f'),m:pal('#8d937e #9e9b7c #8d93a2 #aeaa8f #7f89a3'),l:pal('#d3cfbe #e0dbc8 #c1bfb3 #bac0cb'),h:pal('#a39754 #878750 #d6cda1')},
  brown:{d:pal('#493644 #594550 #372b39'),m:pal('#7b6169 #876e71 #70627a #8e7367'),l:pal('#a28f98 #b09b92 #9a91ac'),h:pal('#cfa548 #ba8836 #ebdeb5')}};
 // an iris: three falls that hang, three standards that rise, a pale and ochre heart
 const iris=(B,c,s,A,yaw,kind,sway,o={})=>{const K=KIND[kind],a=V.norm(A),t0=V.norm(V.cross(Math.abs(a[1])<.9?[0,1,0]:[1,0,0],a)),t1=V.cross(a,t0),sd=rnd()*99,q=o.q||1,cnt=o.n||62;
  const petal=(ang,fall)=>{const ox=[0,1,2].map(i=>t0[i]*Math.cos(ang)+t1[i]*Math.sin(ang)),sx=V.cross(a,ox),ds=rnd()*99,dr=(O.dr??.3)+rnd()*.4,wd=(fall?.66:.5)*(.85+rnd()*.35),tw=(rnd()-.5)*.5,ln=.85+rnd()*.35;
   const f=(u,v)=>{const W=wd*Math.pow(Math.sin(Math.PI*Math.min(1,u*.92+.05)),.5),ru=(O.ru??.09)*Math.sin(v*4.6+ds+u*5)*Math.abs(v)*(0.3+u)+.07*Math.sin(u*9+ds)*v,r=fall?ln*(u*1.08-.1*u*u):.12+.62*Math.sin(u*2)*ln,z=fall?.3*Math.sin(u*2.1)-dr*Math.pow(u,2.3)-.16*v*v*u+ru:ln*.72*u-.05*v*v+ru*.6,x=v*W+tw*u*u*.5;return[0,1,2].map(i=>c[i]+s*(ox[i]*(r+(fall?0:ru*.5))+a[i]*z+sx[i]*x))};
   const pt=(rnd()-.5)*(O.pt??.3)+(fall?.06:-.04),tone=(u,v,l)=>pt+(O.vn??.75)*noise(v*3.4+ds,u*1.1,ds)+.6*(l-.55)+.3*(u-.55)+(O.jit??.14)*(rnd()-.5)-.32*smooth(.75,1,Math.abs(v))+(O.tone??.2);
   sheet(B,f,{n:Math.round(cnt*q*(fall?1.15:.95)),L:s*(O.pl||.3),W:Math.max(.036,s*(O.pw||.062)),cw:o.cw||s*(O.pc||.058),sway,nu:8,nv:6,m:10,i0:.1,i1:.86,iv:.82,under:(u,v)=>{const t=tone(u,v,.6);return(t>.24?K.l[0]:t>-.17?K.m[1]:K.d[0]).map(x=>x*.93)},
    col:(u,v,l,back)=>{if(fall&&!back&&u<.52&&Math.abs(v)<.34-.3*u&&rnd()<.85)return pick(K.h,rnd());const t=tone(u,v,l);return t>.24?pick(K.l,rnd()):t>-.17?pick(K.m,rnd()):pick(K.d,rnd())}})};
  for(let i=0;i<3;i++){petal(yaw+i*2.094,true);petal(yaw+1.047+i*2.094,false)}
  for(let i=0;i<9;i++){const r=[rnd()-.5,rnd()-.5,rnd()-.5],p=V.add(V.add(c,r,s*.35),a,s*.16);B.L.push({p,d:V.norm(V.add(a,r,1.6)),n:V.norm(V.add(r,a,.4)),cv:.5,L:s*.34,W:s*.075,c:pick(K.h,rnd()),sway:sway(p)})}};
 const GB=pal('#7ba088 #92b298 #6c958e #a6c2a6 #88aca8 #bccda8'),GO=pal('#928f66 #a29f76 #808260 #b5b08a #747e5e'),GD=pal('#668e76 #769c7e #587f78 #8fae8c #7ea698'),INK=pal('#1c2a35 #22333a #162028 #2c3f4c');
 // a leaf or stem along points; W half width, tapering to the tip
 const curve=P=>t=>{const n=P.length-1,k=Math.min(n-1,Math.floor(t*n)),q=t*n-k,g=i=>P[clamp(i,0,n)],a=g(k-1),b=g(k),c=g(k+1),d=g(k+2);return[0,1,2].map(i=>.5*(2*b[i]+(c[i]-a[i])*q+(2*a[i]-5*b[i]+4*c[i]-d[i])*q*q+(3*b[i]-a[i]-3*c[i]+d[i])*q*q*q))};
 const leaf=(B,P,wd,pl,sway,o={})=>{const g=curve(P),face=o.face||[0,0,1],ds=rnd()*50,f=(u,v)=>{const p=g(u),d=V.norm(V.sub(g(Math.min(1,u+.02)),g(Math.max(0,u-.02)))),s=V.norm(V.cross(d,face)),n=V.cross(s,d),W=wd*(o.stem?1:Math.pow(Math.max(0,1-Math.pow(u,2.6)),.75)*(.75+.5*Math.sin(u*3)));return V.add(V.add(p,s,v*W),n,(o.stem?1:.45)*W*(1-v*v))};
  let len=0;for(let i=0;i<P.length-1;i++)len+=V.len(V.sub(P[i+1],P[i]));sheet(B,f,{n:Math.round((o.k||1)*len*(4+wd*150)),L:o.L||.62,W:o.W||.058,cw:o.cw||.05,cc:INK,sway,nu:Math.max(8,Math.round(len*3)),nv:2,m:Math.max(8,Math.round(len*3)),under:()=>pl[2].map(x=>x*.9),col:(u,v,l,b)=>{const t=noise(v*2.6+ds,u*2,ds);return b?pl[2].map(x=>x*(.88+rnd()*.2)):pick(pl,clamp(.5+t*.8+(rnd()-.5)*.35,0,.999))}})};
 const draw=(B,o)=>{let i=0,k=0;if(B.idx.length)w.base({pos:B.pos,idx:B.idx},()=>B.col[i++],o.far,{sway:o.sway??1,at:()=>B.sw[k++]});const q={sway:o.sway??1,pad:1,maxS:o.maxS||7,spread:o.spread||0};w.marks(B.L,{...q,lift:.1,traced:o.traced});w.marks(B.C,{...q,traced:o.traced,lift:O.lift??.9,pulse:.25})};
 // the wind reaches the top, the jug holds the rest
 const swB=p=>.13*smooth(2.6,9,p[1])+.05*smooth(1.2,4.5,Math.hypot(p[0]-JUG[0],p[2]-JUG[1]));
 await step(.05);
 // ---- the jug
 {const s=SC(D0)*1.03,cx=JUG[0],cz=JUG[1],prof=[[0,68],[14,72],[24,66],[34,78],[60,90],[95,96],[130,90],[160,74],[182,54],[200,44],[214,48]],r=y=>{const h=y/s;for(let i=1;i<prof.length;i++)if(h<=prof[i][0]){const a=prof[i-1],b=prof[i],t=(h-a[0])/(b[0]-a[0]);return mix(a[1],b[1],t*t*(3-2*t)*.4+t*.6)*s}return 48*s},top=214*s;
  const f0=p=>{const y=p[1],q=Math.hypot(p[0]-cx,p[2]-cz),a=Math.atan2(p[2]-cz,p[0]-cx),sp=y>170*s?smooth(170*s,214*s,y)*.22*Math.exp(-Math.pow(a/.55,2)):0;const wall=Math.abs(q-(r(clamp(y,0,top))+sp)+.05)-.05,body=y<150*s?q-r(clamp(y,0,top)):wall;return Math.max(body*.8,-y,y-top)},h=(px,py,z=0)=>{const q=at(px,py,D0);return[q[0],q[1],cz+z]},hand=[[374,488],[362,505],[356,540],[368,590],[374,640],[388,690]].map(([x,y])=>h(x,y));
  const parts=[{d:f0,c:0}];for(let i=0;i<hand.length-1;i++)parts.push({d:cap(hand[i],hand[i+1],.1),c:1});parts.push({d:cap(h(374,488),h(408,498),.09),c:1});
  const f=shape(parts,.08),m=mesh(f,[cx-2,-.05,cz-1.5],[cx+1.7,top+.75,cz+1.5],.075),MI=pal('#d7e6cb #dff0d6 #cfe2c0 #c6dcc0 #e6f2dc #bcd8bc'),SHD=pal('#b9cfb8 #c4d6bc #aec6b4 #a2bcb4'),BL=pal('#47598a #5f73a4 #35457a #8496b4');
  const cap2=(p,n)=>{const l=clamp(V.dot(n,SUN)*.5+.6);return l};w.base(m,p=>{const n=f.grad(p,.02);return V.mix(hex('#a9bfae'),hex('#d6e4cc'),smooth(.25,.65,cap2(p,n)))});
  const L=[];for(const p of scatter(m,O.jug||4200,rnd)){const n=f.grad(p,.02),l=cap2(p,n),hd=f.at(p).c===1,y=p[1]/s;let d=V.norm(V.cross(n,[noise(p[0]*1.7,p[1]*1.7,p[2]*1.7+3)*2.2,1.1,noise(p[0]*1.7+5,p[1]*1.7,p[2]*1.7)*1.6])),c=l+(rnd()-.5)*.3>.42?pick(MI,rnd()):pick(SHD,rnd());if(hd){d=V.norm(V.cross(n,[1,.25,0]));if(rnd()<.35)c=pick(BL,rnd())}if(y<33&&y>16||y<5||y>207){d=V.norm(V.cross(n,[0,1,0]));c=pick(BL,rnd())}
   L.push({p:V.add(p,n,.015),d,n,cv:(rnd()-.5)*1.1,L:.3+rnd()*.28,W:.075+rnd()*.05,c})}
  w.marks(L,{traced:1,rim:.95,rimCol:hex('#222c50'),pad:1,maxS:6,lift:.1})}
 await step(.15);
 // ---- the bouquet, flower by flower: x, y, size, kind, how far in front, tilt
 const F=[[322,112,122,'deep',.2,.1],[395,112,66,'pale',-.1,.5],[168,213,92,'pale',.2,-.5],[92,268,104,'pale',.5,-.8],[250,240,100,'pale',.4,-.2],[122,325,96,'deep',.3,-.8],[212,325,118,'violet',.9,-.3],[250,395,112,'deep',1.2,-.4],[42,418,84,'blue',.4,-1.2],[112,398,66,'blue',.6,-1],[202,435,72,'blue',.9,-.8],[290,466,94,'blue',1.2,-.6],[304,338,78,'deep',.5,-.3],[262,292,60,'violet',.3,-.2],
  [515,172,56,'deep',0,.1],[540,218,112,'deep',.4,.2],[446,214,70,'deep',.2,-.2],[430,262,62,'blue',.6,-.2],[440,312,92,'blue',1.1,-.2],[505,292,96,'blue',1.2,.1],[468,378,108,'blue',1.8,0],[530,335,92,'violet',1.4,.1],[530,398,92,'pale',2,.1],[442,412,66,'blue',1.9,-.1],
  [650,222,98,'blue',.3,.4],[690,288,138,'blue',1,.5],[692,350,96,'violet',1.3,.6],[600,342,84,'blue',1.4,.2],[608,284,70,'deep',.8,.2],[688,412,86,'violet',1.7,.6],[566,440,86,'blue',2.1,.2],[606,400,78,'violet',1.8,.3],[652,470,60,'pale',1.7,.4],
  [832,220,66,'brown',.1,.7],[842,300,124,'brown',.4,.8],[742,502,98,'blue',1.7,1],[545,512,108,'blue',2.3,.2],[580,474,76,'pale',2.1,.2],[640,518,72,'blue',2.1,.6],[606,566,88,'pale',2.3,.4],[690,578,98,'blue',2.2,.7],[528,608,96,'violet',2.5,.1],[582,640,98,'deep',2.5,.4],[548,668,84,'blue',2.6,.3]];
 const B=mk(),mouth=(i)=>[JUG[0]+(((i*.618)%1)-.45)*.95,2.95,JUG[1]+(((i*.381)%1)-.4)*.7],stem=(to,i,far)=>{const a=mouth(i),m=V.mix(a,to,.45);m[1]+=.5;leaf(B,[[a[0]*.6+JUG[0]*.4,1.9,a[2]],a,m,to],.065,far?GD:rnd()<.35?GO:GB,swB,{stem:1,L:.7,W:.05,cw:.04,face:[to[0]*.2,0,1],k:1.5})};
 for(const[i,q]of F.entries()){const[x,y,s,k,dz,ti]=q,d=D0-dz*.85,p=at(x,y,d),r=s*SC(d)*(O.fs||.64)/Math.cos(TH),A=V.norm([ti*.75+(rnd()-.5)*.3,.6,.85+dz*.12]);iris(B,p,r,A,rnd()*2.1,k,swB,{n:O.pn||120});stem(V.add(p,A,-r*.1),i)}
 await step(.32);
 // the side the painter could not see
 for(let i=0;i<20;i++){const a=(i*.618%1)*3.3-1.65,e=.05+(i*.381%1)*1.15,r=2.6+rnd()*1.7,p=[JUG[0]+Math.sin(a)*Math.cos(e)*r*1.15,3.7+Math.sin(e)*r*1.25,JUG[1]-1-Math.cos(a)*Math.cos(e)*r*.8],A=V.norm([Math.sin(a),.5,-Math.cos(a)]);iris(B,p,.72+rnd()*.3,A,rnd()*2,pick(['blue','violet','deep','blue','pale'],rnd()),swB,{n:70});stem(p,i+50,1)}
 // leaves and stems of the painting: points along the leaf, width in pixels, palette, distance
 const lf=(pts,wd,pl,dz=.3,o={})=>leaf(B,pts.map(([x,y])=>at(x,y,D0-dz)),wd*SC(D0),pl,swB,{L:.75,W:.062,cw:.055,...o});
 lf([[430,385],[352,322],[290,240],[258,160]],15,GO,.3);lf([[425,385],[300,380],[180,385],[88,362]],11,GD,.9);lf([[440,372],[370,378],[300,352]],13,GO,.7);lf([[420,350],[390,330],[340,310],[255,250]],7,GO,.5);
 lf([[470,560],[430,500],[385,440],[330,415]],13,GB,.5);lf([[455,555],[400,490],[350,440]],10,GD,.8);lf([[700,315],[745,265],[800,175]],14,GO,.2);lf([[660,380],[740,320],[790,262],[838,205]],19,GB,.35);lf([[560,520],[660,452],[760,392],[835,372]],15,GD,.9);lf([[600,500],[690,390],[770,360],[825,340]],14,GB,.6);lf([[640,470],[730,440],[830,440],[890,390]],15,GO,1);
 lf([[680,470],[800,472],[900,482],[988,540]],13,GO,.8);lf([[690,505],[800,520],[860,545],[920,566]],10,pal('#6c7480 #7f8890 #586270 #8f9690'),1);lf([[740,500],[820,545],[880,590],[950,650]],14,GO,.9);lf([[700,360],[790,300],[860,240],[895,205]],6,GB,.2);lf([[880,232],[925,215],[978,205]],8,GD,.2);lf([[720,350],[780,325],[850,345]],6,GO,.5);lf([[395,300],[372,255],[352,216]],11,GD,.2);lf([[408,345],[372,300],[345,265]],8,GO,.3);lf([[405,360],[398,250],[380,170],[372,130]],7,GB,.1,{stem:1});
 for(let i=0;i<17;i++){const t=i/16,x=mix(418,508,t),X=mix(330,640,t)+(rnd()-.5)*40;lf([[x*.4+470*.6,640],[x,560],[mix(x,X,.45),490+rnd()*12],[X,395+rnd()*40]],10+rnd()*4,[GB,GD,GB,GO][i%4],.55+.5*Math.sin(t*3.1)+rnd()*.3)}
 for(const[a,r,h]of[[2.4,4.4,5.2],[2.9,3.6,7.6],[3.5,4.6,4.4],[3.9,4,6.6],[2,4.6,3.6],[4.3,4.7,3.4]]){const e=[JUG[0]+Math.sin(a)*r,h,JUG[1]+Math.cos(a)*r];leaf(B,[mouth(a*7),V.add(V.mix(mouth(a*7),e,.5),[0,1.5,0]),e],.2,rnd()<.5?GO:GD,swB,{L:.75,W:.062,face:[Math.sin(a),0,Math.cos(a)]})}
 // buds
 const bud=(x,y,s,A)=>{const p=at(x,y,D0-.2),r=s*SC(D0);for(let i=0;i<3;i++)leaf(B,[p,V.add(V.add(p,A,r*.5),[Math.sin(i*2.1)*r*.16,Math.cos(i*2.1)*r*.16,.05*i]),V.add(p,A,r)],r*.17,i?KIND.deep.m:KIND.deep.d,swB,{L:.4,W:.05,k:1.3})};bud(925,240,72,V.norm([1,.0,0]));bud(930,222,56,V.norm([1,.35,0]));bud(885,305,82,V.norm([.75,-.65,.1]));bud(372,268,58,V.norm([-.35,1,0]));
 draw(B,{maxS:6,traced:1});
 await step(.5);
 // ---- fallen flowers on the table, and further away irises that still stand
 const none=()=>0,G=mk(),G2=mk(),blocks=[[JUG[0],JUG[1],1.45]];
 for(const[x,z,s,k]of[[4.8,-6.2,.62,'blue'],[-5.8,-8.5,.7,'violet'],[7.5,1.5,.66,'blue'],[-3.4,5.5,.62,'pale'],[17,-22,.7,'deep'],[-15,-21,.7,'blue'],[9.5,-17,.66,'violet'],[-8,14,.7,'blue']]){const a=rnd()*6.28;iris(G,[x,s*.62,z],s,V.norm([Math.cos(a),.55,Math.sin(a)]),rnd()*2,k,p=>.02*p[1],{n:60});const e=[x-Math.cos(a)*3.4,.09,z-Math.sin(a)*3.4],b=[x-Math.cos(a+.3)*1.6,.1,z-Math.sin(a+.3)*1.6];leaf(G,[e,b,[x,s*.5,z]],.07,GB,none,{stem:1,face:[0,1,0],L:.7});blocks.push([x,z,s*.75])}
 for(let i=0;i<16;i++){const a=rnd()*6.283,r=5+rnd()*22,x=JUG[0]+Math.cos(a)*r,z=JUG[1]+5+Math.sin(a)*r,b=rnd()*6.28,l=1.2+rnd()*2;if(z<1&&Math.abs(x)<2.6-z*.62)continue;leaf(G,[[x,.06,z],[x+Math.cos(b)*l*.5,.24,z+Math.sin(b)*l*.5],[x+Math.cos(b+.4)*l,.05,z+Math.sin(b+.4)*l]],.16,rnd()<.5?GO:GD,none,{face:[0,1,0],L:.6})}
 draw(G,{maxS:7});
 const swG=p=>.012*p[1]*p[1]*.5;let gn=0;
 for(let c=0;c<(O.grove??30);c++){const a=c/30*6.283+rnd()*.12,dir=Math.abs(Math.atan2(Math.sin(a),Math.cos(a)));if(dir<.72)continue;const r=27+rnd()*24,cx=Math.sin(a)*r,cz=-Math.cos(a)*r;blocks.push([cx,cz,.5]);
  for(let i=0;i<9;i++){const b=rnd()*6.283,l=2.5+rnd()*3.6,o=.35+rnd()*1.5;leaf(G2,[[cx+Math.cos(b)*.25,0,cz+Math.sin(b)*.25],[cx+Math.cos(b)*o*.55,l*.6,cz+Math.sin(b)*o*.55],[cx+Math.cos(b)*o*1.5,l*(.8+rnd()*.25),cz+Math.sin(b)*o*1.5]],.17,pick([GB,GD,GO,GB],rnd()),swG,{face:V.norm([-cx,0,-cz]),k:.5,L:1,W:.1,cw:.085})}
  for(let i=0;i<2+(c%2);i++){const x=cx+(rnd()-.5)*2.4,z=cz+(rnd()-.5)*2.4,h=4.2+rnd()*3.4,to=[x+(rnd()-.5),h,z+(rnd()-.5)];leaf(G2,[[cx,0,cz],[x,h*.5,z],to],.075,GB,swG,{stem:1,face:V.norm([-cx,0,-cz]),k:.8,L:.9,W:.08,cw:.07});iris(G2,to,.95+rnd()*.35,V.norm([rnd()-.5,1,rnd()-.5]),rnd()*2,pick(['blue','violet','deep','blue','pale','brown'],rnd()),swG,{n:26,cw:.09});gn++}}
 draw(G2,{maxS:4,sway:1});
 await step(.66);
 // ---- petals that let go, drift and are painted again at the top
 for(let i=0;i<14;i++){const f=F[(i*7)%F.length],p=at(f[0],f[1],D0-f[4]*.85-.4),T=17+rnd()*12,t0=rnd()*T,dx=2.5+rnd()*5,dz=1+rnd()*4,ph=rnd()*9,s=.3+rnd()*.16,K=KIND[f[3]==='pale'?'violet':f[3]];w.travel(p,t=>{const q=((t+t0)%T)/T,k=Math.min(1,q/.72),y=-(p[1]-.1)*(k*k*.35+k*.65);return[dx*k+.7*Math.sin(k*11+ph)*k,y+(q>.95?-(q-.95)*8:0),dz*k+.5*Math.cos(k*9+ph)*k,k*7,1.1*Math.sin(k*13+ph)*(1-smooth(.85,1,k))]},()=>{const Q=mk();sheet(Q,(u,v)=>[p[0]+(u-.5)*s*2,p[1]+.12*Math.sin(u*3)*s*2,p[2]+v*s*.75*Math.pow(Math.sin(Math.PI*Math.min(1,u*.86+.07)),.6)],{n:34,L:s*.6,W:.05,cw:.04,sway:none,nu:5,nv:3,m:6,under:()=>K.m[0],col:(u,v)=>{const q=noise(v*3+i,u)+.4*(u-.4);return q>.15?pick(K.l,rnd()):q>-.2?pick(K.m,rnd()):pick(K.d,rnd())}});draw(Q,{maxS:5,sway:0})})}
 // ---- the table: broad flat strokes, mostly along its length, and the dark line where it meets the wall
 const shade=(x,z)=>{const dx=x-JUG[0]-1.1,dz=z-JUG[1]+.9;return .8*smooth(1.35,.6,Math.hypot(dx*.62,dz*1.1)/1.35)};
 w.field((x,z)=>{const r=Math.hypot(x,z),n=noise(x*.12,z*.16,3);return{h:r>EDGE?-26:0,m:r>EDGE?1:0,s:clamp(.1+.45*smooth(.15,.75,noise(x*.09+4,z*.3,1))+shade(x,z)),a:.9*n+.6*noise(x*.5,z*.5,8)+1.1*smooth(.2,.4,noise(x*.2,z*.2,5))}},[{pal:TAB,shade:TABS,len:O.tl||5.2,wid:O.tw||2.9,bend:.8,spread:.22,dens:.9,dark:.94},{pal:TAB,dens:.0001}],{fixed:true,near:60,far:290,cx:0,cz:0,wmin:.05,cover:1.1,fine:30,step:4,rings:7,R0:4,cap:16000});
 {const L=[];for(let i=0;i<900;i++){const a=(i+rnd()*.5)/900*6.2832,r=EDGE-.6;L.push({p:[Math.sin(a)*r,.5+.2*noise(a*30,1),-Math.cos(a)*r],d:[Math.cos(a),.04*(rnd()-.5),Math.sin(a)],n:V.norm([-Math.sin(a),.4,Math.cos(a)]),L:1.7,W:.6+rnd()*.25,c:pick(pal('#232c4c #2c3a58 #1b2338 #33475c'),rnd())})}w.marks(L,{pad:2,maxS:2,lift:1,pulse:.3,fixed:true})}
 await step(.8);
 // ---- the wall as sky: short thick strokes in every direction. White ahead, the lost pink behind
 {const Rs=420,WH=pal('#f2ede0 #ebe6d8 #f4efe1 #e4dfd0 #f7f2e4 #dfd9cb #e8e2d4 #f1ecde #d9d2c3 #ece2d8'),PK=pal('#eeb9bd #f2c6c6 #e7a5b0 #f5d3cc #e9b0b4 #dd97a8 #f0cfc4 #f7ded4'),dirOf=(az,el)=>[Math.sin(az)*Math.cos(el),Math.sin(el),-Math.cos(az)*Math.cos(el)];
  const maps=w.skyMaps((d,az,el)=>{const k=smooth(.75,1.9,Math.abs(az)+.35*noise(d[0]*3,d[1]*3,d[2]*3)+.25*(rnd()-.5)+.25*smooth(.7,1.4,el)),n=noise(d[0]*7,d[1]*9,d[2]*7),an=(O.wall==='swirl'?2.6:1.1)*noise(d[0]*5+3,d[1]*7,d[2]*5)+(O.wall==='swirl'?2.2:O.wall==='flat'?0:1.5)*noise(d[0]*26,d[1]*30,d[2]*26+4)+.35,r=clamp(rnd()*.6+.2+n*.45,0,.999),v=1-.05*smooth(.25,-.02,el)+.03*n;let c=rnd()<k?pick(PK,r):pick(WH,r);if(k<.1&&rnd()<.03)c=hex('#ecd6d2');const me=V.mix([.925,.905,.86],[.93,.76,.75],k);c=V.mix(c,me,O.wm??.6);return{c:c.map(x=>x*v),a:Math.cos(an),b:Math.sin(an)}},null,1024,256);
  {const pos=[],idx=[],A=90,H=26;for(let j=0;j<=H;j++)for(let i=0;i<=A;i++){const d=dirOf(i/A*6.2832,-.12+j/H*1.69);pos.push(...d.map(x=>x*Rs*1.05));if(j<H&&i<A){const a=j*(A+1)+i;idx.push(a,a+1,a+A+1,a+1,a+A+2,a+A+1)}}w.base({pos,idx},p=>{const d=V.norm(p),k=smooth(.8,1.9,Math.abs(Math.atan2(d[0],-d[2])));return V.mix(hex('#e6dfcf'),hex('#e6b6b6'),k)},true,null,true)}
  const SA=10;for(let q=0;q<SA;q++)for(let r=0;r<3;r++){const L=[],lo=[-.05,.42,.86][r],hi=[.42,.86,1.571][r],ar=(Math.sin(hi)-Math.sin(lo))*6.2832/SA,n=Math.round(ar*7600);for(let i=0;i<n;i++){const d=dirOf((q+rnd())/SA*6.2832,Math.asin(mix(Math.sin(lo),Math.sin(hi),rnd())));L.push({p:[d[0]*Rs,d[1]*Rs-6,d[2]*Rs],d:[1,0,0],n:[0,1,0],L:Rs*(.026+rnd()*.026)*(O.wl||1),W:Rs*(.0105+rnd()*.0075),c:[1,1,1]})}
   w.marks(L,{sky:{uSkyCol:maps.col,uSkyDir:maps.dir,uSky:new THREE.Vector4(O.ws??.0045,O.wt||11,Rs,.006),uSmoke:0},pad:60,maxS:2,spread:4})}}
 await step(1);
 return{world:w,ground:()=>0,start:{x:0,z:0,yaw:0,pitch:TH,eye:EYE},eye:1.65,fov:40,mark:O.mark||4.6,radius:52,blocks,speed:2.3,name:'irises',trace:{sway:swB,flow:.03},free:()=>true}}
