// Bathers at Asnières. Metres, the water is at height 0. The painter sits at 0,0 and looks towards -z.
import{RNG,V,noise,fbm,mix,smooth,clamp,pal,pick,ball,ell,cap,box,shape,mesh,scatter,hex}from'../util.js';
import{World,THREE}from'../engine.js';import MAP from'./sky_seurat.js';
const SUN=V.norm([.5,.78,.38]);
const line=(pts)=>x=>{if(x<=pts[0][0])return pts[0][1];for(let i=1;i<pts.length;i++)if(x<=pts[i][0]){const a=pts[i-1],b=pts[i],t=(x-a[0])/(b[0]-a[0]);return mix(a[1],b[1],t*t*(3-2*t)*.5+t*.5)}return pts.at(-1)[1]};
// where the bank meets the water, for every z (measured from the painting)
const SHORE=line([[-150,-44],[-100,-30],[-40,-11.5],[-16,-3.9],[-12,-2.7],[-8.6,-1.15],[-7.2,-.95],[-4.3,.02],[-3.1,.62],[-2.2,.86],[0,1.25],[6,2.1],[20,1.2],[45,5],[150,30]]);
const RIGHT=line([[-150,90],[-90,40],[-78,22],[-70,27],[-45,40],[0,47],[60,52],[150,70]]);
const GR=pal('#7f9c60 #93ab66 #a5b471 #c4b97c #6f9168 #85a098 #bb9a78 #889f64'),GRS=pal('#3d6652 #35566c #4c7552 #566a92 #5f8050 #3a5c62 #64567c #456c5a');
const SANDP=pal('#e6cfa4 #f0dfba #d9b98c #e8c79c #cfc6b4 #f4e8c8 #c9a9a0 #dcd29c'),SANDS=pal('#a8967e #8f86a0 #b89a78 #9a9c98 #7f7f9c');
const WAT=pal('#86a4c4 #9cb5cc #7690b8 #b3c0c8 #88a8b0 #a5a8c4 #c9c6b2 #7c96bc'),MEAD=pal('#8fae5c #a8bd6c #c9c878 #739a62 #8ab0a0 #d0b482');
function height(x,z){const s=SHORE(z)-x,r=x-RIGHT(z);if(z<-152)return .5+smooth(-152,-175,z)*1.5;if(r>0)return -.9+1.9*smooth(-.3,2.5,r)+r*.02;
 const e=s+.1*noise(x*.9,z*.9);if(e<0)return Math.max(-1.6,e*.62-.05);return .34*smooth(-.02,.42,e)+Math.max(0,e-.4)*.055*smooth(26,6,e)+smooth(6,30,e)*.7+.05*noise(x*.5,z*.5,2)*smooth(.5,2,e)}
const FIG=[];// figures, for shadows on the grass
function shadow(p,self,n){let s=0;for(const g of FIG){const oc=V.sub(g.c,p),b=V.dot(oc,SUN),d2=V.dot(oc,oc)-b*b;if(b<-g.r||d2>g.r*g.r)continue;let t=self===g?.05:Math.max(.02,b-g.r);for(let i=0;i<16;i++){const q=V.add(p,SUN,t),d=g.f(q);if(d<.006){s=1;break}t+=Math.max(d,.02);if(t>b+g.r)break}if(s)return 1}return 0}
const TREES=[];
function ground(x,z){const h=height(x,z),s=SHORE(z)-x,r=x-RIGHT(z),n=noise(x*.6,z*.6),n2=noise(x*2.6,z*2.6,3);let m,sh=.12+.22*smooth(.1,.7,n)+.1*n2,a=0;
 if(z<-152)m=z>-154?1:3;else if(r>.3)m=r<.55+.4*n?1:3;else if(h<=.012||s<0&&r<0){return{h:Math.max(0,0),m:2,s:0,a:0}}
 else{const cl=z<-4.2&&z>-17?(.62+.3*n)*smooth(-4.2,-5.4,z):.05+.05*n2;m=s<cl?1:0;const pz=-9.5-(x+3)*.55;if(x<-3.2&&x>-9&&Math.abs(z-pz)<.62+.35*n)m=1;if(m===1)sh=.1+.5*smooth(.3,.02,h-.0);a=.9*n+1.1}
 if(Math.abs(x)<12&&z>-15&&z<4&&h>0){if(shadow([x,h+.02,z]))sh=.97}
 for(const t of TREES){const dx=x-t[0]+t[2]*.8,dz=z-t[1]+t[2]*.5,d=Math.hypot(dx*.75,dz)/t[2];if(d<1.25)sh=Math.max(sh,.92*smooth(1.25,.8,d+.2*n))}
 return{h,m,s:sh,a}}

export default async function(R,step){
 FIG.length=TREES.length=0;
 const w=new World(R,{brush:'dot',sun:SUN,relief:.05,streak:.07,gloss:.02,vibe:1,cloud:1,gust:.8,haze:.0042,hazeCol:hex('#c3ccd2')}),rnd=RNG(1884);
 // the divided colour of one dot: the mean stays, single dots swing to blue, orange, yellow or green
 const BL=hex('#3f62b8'),OR=hex('#e8874a'),YE=hex('#f6e6a0'),VI=hex('#7a5aa8'),GN=hex('#5fa06a'),RO=hex('#e0867e');
 const split=(c,a,lit)=>{const r=rnd(),k=a*(.6+.8*rnd());let o;if(r<.3)o=V.mix(c,lit>.5?YE:BL,k*.8);else if(r<.45)o=V.mix(c,lit>.5?OR:VI,k*.6);else if(r<.55)o=V.mix(c,lit>.5?BL:GN,k*.5);else if(r<.63)o=V.mix(c,RO,k*.45);else o=c;const v=1+(rnd()-.5)*a*.7;return o.map(x=>x*v)};
 // cover a shape with dots, with light, shade and cast shadow painted in
 const solid=(f,lo,hi,o)=>{const m=mesh(f,lo,hi,o.res||.022);if(!m.idx.length)return;const g=o.fig,lig=(p,n,col)=>{let l=clamp(V.dot(n,SUN)*.62+.44);if(g&&l>.35&&shadow(V.add(p,n,.02),g))l=Math.min(l,.3);const ao=clamp((f(V.add(p,n,.09))/.09)*.75+.3);l*=ao;l+=.12*clamp(-n[1])+.05;const dk=[col[0]*.46+.02,col[1]*.47+.035,col[2]*.58+.095],lt=V.mix(col,[1,.965,.86],.2*Math.min(1,(col[0]+col[1]+col[2])/2.1));return[V.mix(dk,lt,smooth(0,1,l)),l]};
  w.base(m,p=>{const n=f.grad(p,.01);return lig(p,n,f.at(p).c)[0].map(x=>x*.95)},false,o.wag?{wag:o.wag,at:o.swayAt||(()=>0)}:null);
  const area=scatter(m,0,rnd).area,W=o.W||.0105,A=1.7,n=Math.min(o.max||90000,Math.round(area*(o.cov||1.75)/(W*W*A*.75))),L=[];
  for(let p of scatter(m,n,rnd)){let nn=f.grad(p,o.e||.006);p=V.add(p,nn,-f(p)*.9);const q=f.at(V.add(p,[rnd()-.5,rnd()-.5,rnd()-.5],(o.mixE??.006))),[c,l]=lig(p,nn,q.c),t=V.norm(V.cross(nn,[noise(p[0]*4,p[1]*4,p[2]*4)*.7+.2,1,.3]));if(p[1]<(o.minY??-9))continue;
   if(o.fluff)p=V.add(p,nn,rnd()*rnd()*o.fluff);L.push({p,d:q.dir?V.norm(V.cross(nn,V.cross(q.dir,nn))):t,n:nn,L:W*A*(.8+rnd()*.5),W:W*(.8+rnd()*.4),c:split(c,(q.a??.16)*.72,l),sway:o.swayAt?o.swayAt(p):0})}
  return w.marks(L,{pad:.3,wag:o.wag,vibe:o.vibe??.45,maxS:o.maxS||14,lift:.1})};
 const SK=hex('#f3c6a4'),HAIR=hex('#6a3c2a'),part=(d,c,o)=>({d,c:typeof c==='string'?hex(c):c,...o});
 // a figure is placed by its own origin and turned; all points are measured from the painting
 const cloth=(d,a=.012,q=1)=>p=>d(p)+a*(Math.sin(p[0]*31*q+p[2]*17+5*Math.sin(p[2]*13+p[0]*6))*.6+noise(p[0]*14,p[1]*14,p[2]*14));
 const FIGS=[];const fig=(at,yaw,parts,lo,hi,o={})=>{const c=Math.cos(yaw),s=Math.sin(yaw),k=o.scale||1,loc=p=>{const x=(p[0]-at[0])/k,y=(p[1]-at[1])/k,z=(p[2]-at[2])/k;return[x*c-z*s,y,x*s+z*c]},g=shape(parts,o.k||.045),f=p=>g(loc(p))*k;f.at=p=>g.at(loc(p));f.grad=g.grad&&((p,e=.004)=>V.norm([0,1,2].map(i=>{const a=[...p],b=[...p];a[i]+=e;b[i]-=e;return f(a)-f(b)})));
  const B=[[1e9,1e9,1e9],[-1e9,-1e9,-1e9]];for(const x of[lo[0],hi[0]])for(const y of[lo[1],hi[1]])for(const z of[lo[2],hi[2]]){const q=[at[0]+(x*c+z*s)*k,at[1]+y*k,at[2]+(-x*s+z*c)*k];for(let i=0;i<3;i++){B[0][i]=Math.min(B[0][i],q[i]);B[1][i]=Math.max(B[1][i],q[i])}}
  const ce=V.mix(B[0],B[1],.5),F={f,c:ce,r:V.len(V.sub(B[1],B[0]))/2,B,o};FIG.push(F);FIGS.push(F)};
 const G=(x,z)=>height(x,z);
 // 1. the boy on the edge of the bank
 const boy=(()=>{const p=[];for(const z of[-1,1])p.push(part(cap([.03,.1,z*.085],[.47,.075,z*.1],.088,.062),SK),part(cap([.47,.075,z*.1],[.53,-.36,z*.09],.058,.036),SK),part(cap([.53,-.36,z*.09],[.66,-.42,z*.1],.036,.028),SK),part(cap([.0,.115,z*.08],[.27,.095,z*.095],.106,.094),'#c4525a',{pri:.022,a:.3}),
   part(cap([.0,.5,z*.165],[.13,.235,z*.2],.055,.042),SK),part(cap([.13,.235,z*.2],[.4,.17,z*.11],.04,.028),SK,{pri:.05}),part(ell([.45,.158,z*.1],[.055,.022,.035]),SK,{pri:.05}),part(ball([-.005,.51,z*.14],.062),SK));
  p.push(part(ell([0,.12,0],[.135,.115,.17]),'#c4525a',{pri:.015,a:.3}),part(ell([-.045,.24,0],[.12,.15,.135],[0,0,.1]),SK),part(ell([-.045,.4,0],[.13,.17,.165],[0,0,-.22]),SK),part(cap([.02,.53,0],[.085,.64,0],.062,.052),SK),
   part(ell([.115,.735,0],[.095,.115,.083],[0,0,-.28]),SK),part(ell([.165,.675,0],[.05,.055,.05]),SK),part(ell([.214,.718,0],[.027,.021,.014],[0,0,-.6]),SK,{k:.02}),part(ell([.19,.688,0],[.022,.012,.02]),'#c98274',{k:.015}),
   part(ell([.075,.785,0],[.118,.098,.103],[0,0,-.3]),HAIR,{pri:.01,a:.35,k:.012}),part(ell([.022,.705,0],[.066,.1,.094],[0,0,.12]),HAIR,{pri:.01,a:.35,k:.012}),part(ell([.15,.8,0],[.06,.04,.075],[0,0,-.6]),HAIR,{pri:.01,a:.35,k:.012}));return p})();
 fig([.17,G(.17,-2.88)+.0,-2.88],0,boy,[-.26,-.5,-.32],[.76,.98,.32],{});
 // 2. the boy in the red hat, calling over the water
 {const p=[];for(const z of[-1,1])p.push(part(cap([-.045,.37,z*.115],[.18,.345,z*.15],.046,.036),SK),part(cap([.18,.345,z*.15],[.085,.535,z*.035],.034,.024),SK),part(ell([.075,.55,z*.028],[.036,.034,.02],[0,0,.6]),SK),part(cap([0,-.05,z*.06],[0,-.6,z*.07],.085,.06),SK),part(ball([-.055,.37,z*.105],.05),SK));
  p.push(part(ell([.0,.0,0],[.1,.09,.12]),'#e07a42',{pri:.02,a:.25}),part(ell([-.005,.13,0],[.095,.13,.108]),SK),part(ell([-.045,.28,0],[.105,.13,.125],[0,0,.18]),SK),part(cap([-.06,.38,0],[-.045,.47,0],.045,.042),SK),part(ell([-.02,.53,0],[.083,.092,.075],[0,0,.2]),SK),part(ell([.055,.525,0],[.02,.016,.012]),SK,{k:.02}),part(ell([-.055,.5,0],[.06,.07,.075]),'#8a4a30',{a:.3,k:.01}),
   part(ell([-.055,.605,0],[.112,.105,.105],[0,0,.22]),'#d4442c',{pri:.012,a:.3,k:.012}),part(ell([-.085,.55,0],[.135,.03,.128],[0,0,.42]),'#c23c2c',{pri:.012,a:.3,k:.03}));
  fig([1.4,0,-3.05],.12,p,[-.28,-.25,-.26],[.28,.76,.26],{minY:-.02})}
 // 3. the boy seen from the back, in the water
 {const p=[];for(const z of[-1,1])p.push(part(cap([-.02,.2,z*.16],[.06,-.1,z*.2],.055,.045),SK),part(ball([-.01,.205,z*.135],.06),SK));p.push(part(ell([0,.02,0],[.115,.2,.155]),SK),part(ell([-.01,.13,0],[.115,.13,.165]),SK),part(cap([0,.2,0],[.03,.31,-.02],.052,.048),SK),part(ell([.04,.385,-.03],[.09,.1,.08]),SK),part(ell([.022,.41,-.025],[.108,.105,.097]),'#c98a4a',{pri:.012,a:.3,k:.012}),part(ell([.035,.375,.055],[.022,.03,.014]),SK,{k:.01}));
  fig([1.13,0,-5.3],Math.PI/2+.1,p,[-.2,-.22,-.28],[.22,.56,.28],{minY:-.02})}
 // 4. the man lying on the grass, white shirt and bowler hat
 {const S='#f4ecdc',T='#2a1a24',p=[part(cloth(ell([-.42,.2,0],[.2,.15,.17],[0,0,-.12]),.006,.6),S),part(cloth(ell([-.2,.17,.01],[.23,.13,.16]),.008,.6),S),part(ell([.02,.14,.0],[.18,.135,.155]),'#efe6d6'),part(cap([-.5,.25,.1],[-.83,.055,.13],.075,.05),S),part(cap([-.83,.055,.13],[-.7,.24,.04],.042,.034),SK),part(cap([-.47,.18,-.1],[-.3,.05,-.24],.07,.045),S),
   part(ell([.13,.13,.02],[.17,.125,.15]),T,{pri:.02,a:.35}),part(cap([.13,.12,.06],[.45,.1,.1],.112,.082),T,{pri:.012,a:.35}),part(cap([.45,.1,.1],[.84,.06,.08],.08,.058),T,{a:.35}),part(cap([.13,.12,-.05],[.5,.13,-.07],.105,.08),T,{pri:.012,a:.35}),part(cap([.5,.13,-.07],[.86,.05,-.05],.078,.055),T,{a:.35}),
   part(cap([.84,.05,.08],[.98,.05,.1],.05,.036),'#8a4a3a',{a:.3}),part(cap([.86,.04,-.05],[1,.045,-.04],.05,.036),'#7a4034',{a:.3}),part(cap([-.55,.27,0],[-.64,.33,.0],.055,.05),SK),part(ell([-.67,.385,0],[.082,.1,.078],[0,0,.5]),SK),part(ell([-.64,.38,.075],[.022,.032,.014],[0,0,.4]),'#e8a890',{k:.01}),part(ell([-.69,.37,.0],[.08,.085,.086]),'#5a3528',{a:.3,k:.01}),
   part(ell([-.705,.47,0],[.108,.105,.105],[0,0,.32]),'#33282e',{pri:.014,a:.35,k:.012}),part(ell([-.685,.42,0],[.16,.016,.14],[0,0,.36]),'#2a2128',{pri:.014,a:.35,k:.015})];
  fig([-.36,G(-.36,-1.92)-.03,-1.92],-.13,p,[-.98,-.06,-.36],[1.12,.66,.28],{k:.06,scale:.9})}
 // 5. the dog
 {const C='#b4603a',D='#8f4a32',p=[part(ell([.03,.09,0],[.15,.085,.085]),C,{a:.3}),part(ell([-.09,.13,0],[.075,.1,.07],[0,0,.3]),C,{a:.3}),part(cap([-.1,.18,0],[-.085,.25,0],.05,.045),C,{a:.3}),part(ell([-.075,.275,0],[.058,.05,.048]),C,{a:.3}),part(cap([-.05,.268,0],[.015,.25,0],.03,.019),C,{a:.3}),part(ball([.03,.254,0],.012),'#2a2020',{k:.01}),part(cap([-.12,.07,.05],[-.19,.02,.07],.03,.022),C,{a:.3}),part(cap([-.1,.07,-.05],[-.16,.02,-.07],.03,.022),C,{a:.3}),part(ell([.12,.06,.06],[.07,.055,.035]),D,{a:.3}),part(cap([.17,.06,0],[.3,.02,.03],.03,.016),C,{a:.35}),part(cap([.3,.02,.03],[.37,.05,.02],.018,.008),C,{a:.35})];
  for(const z of[-1,1])p.push(part(ell([-.095,.235,z*.05],[.026,.06,.016],[0,0,.2]),D,{a:.3,k:.015}));fig([-.66,G(-.66,-1.58)-.01,-1.58],-.1,p,[-.26,-.03,-.13],[.42,.36,.13],{k:.03,scale:.8})}
 // 6. the man with the straw hat, arms round his knees
 {const p=[];for(const z of[-1,1])p.push(part(cap([-.02,.1,z*.08],[.27,.36,z*.085],.095,.078),'#3e4c66',{pri:.014,a:.3}),part(cap([.27,.36,z*.085],[.47,.06,z*.075],.066,.045),SK),part(cap([.47,.06,z*.075],[.55,.0,z*.07],.042,.036),SK),part(cap([.55,.0,z*.07],[.67,-.03,z*.09],.036,.024),SK),part(cap([-.05,.5,z*.16],[.21,.41,z*.2],.056,.044),'#e8ddd4'),part(cap([.21,.41,z*.2],[.33,.3,z*.02],.04,.028),SK),part(ball([-.05,.5,z*.14],.064),'#cfd2de'));
  p.push(part(ell([-.03,.11,0],[.14,.11,.16]),'#46546e',{pri:.01,a:.3}),part(ell([-.075,.2,0],[.128,.06,.145]),'#e8a09a',{pri:.02,a:.25}),part(ell([-.085,.31,0],[.125,.15,.15]),'#c3cade'),part(ell([-.055,.44,0],[.125,.12,.165],[0,0,-.3]),'#ccd2e2'),part(cap([.0,.54,0],[.07,.6,0],.056,.05),SK),part(ell([.105,.645,0],[.085,.1,.075],[0,0,-.4]),'#e8b9a0'),part(ell([.185,.63,0],[.02,.016,.012]),'#e0a890',{k:.015}),part(ell([.075,.65,0],[.08,.08,.082]),'#8a5638',{a:.3,k:.01}),
   part(ell([.085,.755,0],[.095,.085,.092],[0,0,-.22]),'#f3e6b8',{pri:.014,a:.25,k:.012}),part(ell([.09,.705,0],[.19,.017,.18],[0,0,-.22]),'#ecdca4',{pri:.014,a:.25,k:.02}),part(ell([.088,.722,0],[.101,.02,.098],[0,0,-.22]),'#c96a4a',{pri:.03,a:.2,k:.004}),part(ell([-.02,.0,0],[.3,.028,.25]),'#8c4a3a',{a:.3,k:.02}));
  fig([-1.62,G(-1.62,-3.95)+.0,-3.95],-.1,p,[-.36,-.08,-.32],[.76,.9,.32])}
 // 7 and 8. the two men further up the bank
 {const mk=(sh,tr,ht)=>{const p=[];for(const z of[-1,1])p.push(part(cap([0,.1,z*.08],[.3,.3,z*.08],.08,.065),tr,{pri:.01}),part(cap([.3,.3,z*.08],[.56,.03,z*.08],.058,.045),tr),part(cap([-.02,.46,z*.15],[.24,.3,z*.13],.05,.04),sh));p.push(part(ell([-.03,.26,0],[.12,.22,.15]),sh),part(ell([-.02,.12,0],[.13,.11,.15]),tr),part(cap([0,.48,0],[.03,.58,0],.05,.045),SK),part(ell([.045,.63,0],[.08,.095,.072]),'#e0ac94'),part(ell([.03,.705,0],[.088,.075,.085]),ht,{pri:.012,k:.01}),part(ell([.035,.675,0],[.135,.014,.12]),ht,{pri:.012,k:.012}));return p};
  fig([-4,G(-4,-12.2),-12.2],-.05,mk('#f1ece2','#e6e2e2','#3a2c34'),[-.26,-.05,-.28],[.68,.86,.28],{scale:1.05});
  const q=[part(ell([-.35,.2,0],[.2,.13,.16],[0,0,.35]),'#b04a48',{a:.3}),part(cap([-.1,.13,.04],[.4,.09,.06],.1,.07),'#5a5c7c',{a:.3}),part(cap([.4,.09,.06],[.8,.06,.04],.07,.05),'#5a5c7c',{a:.3}),part(ell([-.55,.37,0],[.08,.09,.075]),SK),part(ell([-.565,.43,0],[.1,.065,.095]),'#d9a65a',{a:.3,k:.01}),part(ell([-.555,.405,0],[.15,.014,.13]),'#d9a65a',{a:.3,k:.012})];fig([-3.05,G(-3.05,-11.2),-11.2],-.25,q,[-.75,-.05,-.3],[.9,.56,.3],{})}
 // clothes: white cloth, straw hat, boots; a second heap on the left
 {const C='#f8f3ea',p=[part(cloth(ell([-.06,.035,.02],[.25,.06,.16])),C),part(cloth(ell([.2,.05,.09],[.2,.055,.11],[.5,0,-.1]),.016),C),part(cloth(ell([.4,.022,.2],[.17,.034,.075],[-.3,0,0])),C),part(cloth(ell([-.24,.03,-.02],[.13,.045,.12])),'#e6e4ee'),part(cloth(ell([.06,.09,.02],[.12,.05,.1],[.6,0,.3]),.018),C),part(cloth(ell([.24,.02,.24],[.13,.03,.07],[.9,0,0])),'#eceaf0'),part(ell([-.1,.13,-.02],[.145,.13,.016],[.05,-.6,0]),'#f0dfa0',{pri:.014,a:.25,k:.015}),part(ell([-.1,.15,.0],[.082,.085,.055],[.05,-.6,0]),'#f3e6b4',{pri:.012,a:.25,k:.01}),part(ell([-.1,.142,.004],[.09,.092,.014],[.05,-.6,0]),'#d8875a',{pri:.02,a:.2,k:.004}),part(ell([-.16,.03,.13],[.15,.038,.05],[.15,0,0]),'#55302e',{a:.35,k:.01})];
  for(const[x,z]of[[.36,-.02],[.46,-.1]])p.push(part(cap([x,.05,z],[x-.01,.17,z],.05,.052),'#5a3134',{a:.35,k:.01}),part(cap([x,.035,z],[x+.13,.03,z+.05],.045,.032),'#4a282c',{a:.35,k:.02}));
  fig([-.28,G(-.28,-2.62),-2.62],-.05,p,[-.4,-.05,-.24],[.66,.34,.34],{k:.05});
  const q=[part(ell([0,.09,0],[.2,.11,.15]),'#f4f0ea'),part(ell([.12,.05,.1],[.14,.06,.11]),'#e4e6f0'),part(ell([-.08,.2,.05],[.15,.016,.14],[0,.2,.5]),'#ecd894',{pri:.012,a:.25,k:.01}),part(ell([-.09,.235,.05],[.085,.05,.085],[0,.2,.5]),'#f3e6b4',{pri:.012,a:.25,k:.01}),part(ell([.0,.03,.24],[.13,.035,.045]),'#6a3a34',{a:.3,k:.01})];fig([-1.58,G(-1.58,-2.95),-2.95],0,q,[-.32,-.05,-.24],[.34,.36,.34],{k:.05})}
 await step(.12);
 for(const[i,F]of FIGS.entries()){solid(F.f,F.B[0].map(x=>x-.03),F.B[1].map(x=>x+.03),{fig:F,wag:i===4?[.055,7.5,.0012]:i===3?[0.0001,1,.0045]:[.0001,1,.0022],swayAt:i===4?p=>smooth(.12,.38,p[0]-F.c[0]+.02)*.9:undefined,res:i===7||i===8?.03:.02,minY:F.o.minY,max:44000,W:i<4||i===5?.0118:i===6||i===7?.017:.0105});await step(.12+.3*(i+1)/FIGS.length)}
 // ---- trees: firm silhouettes with a soft edge of dots
 const tree=(parts,o)=>{const f0=shape(parts.map(([c,r])=>({d:ell(c,r),c:hex('#7a9c56')})),o.k||.6),f=p=>f0(p)+(o.rough||.3)*fbm(p[0]*(o.fr||.7),p[1]*(o.fr||.7),p[2]*(o.fr||.7));let lo=[1e9,1e9,1e9],hi=[-1e9,-1e9,-1e9];for(const[c,r]of parts)for(let i=0;i<3;i++){const g=.5+(o.rough||.3)*1.1;lo[i]=Math.min(lo[i],c[i]-r[i]-g);hi[i]=Math.max(hi[i],c[i]+r[i]+g)}
  const m=mesh(f,lo,hi,o.res),grad=p=>V.norm([0,1,2].map(i=>{const a=[...p],b=[...p],e=o.res*.6;a[i]+=e;b[i]-=e;return f(a)-f(b)}));if(!m.idx.length)return;const y0=lo[1],sw=p=>clamp((p[1]-y0)*(o.bendy??.035),0,.5);
  const lit=pal(o.lit||'#a8b476 #c3c284 #8fa468 #d8cc94 #82a078 #b4ae74'),mid=pal(o.mid||'#748f62 #869a68 #64866c #809a90 #9e9a6a'),drk=pal(o.drk||'#4d6c5c #45626e #58755f #5d6d8c #4c6650 #68688a');
  const tone=(p,n)=>clamp(V.dot(n,SUN)*.6+.42+.25*fbm(p[0]*1.1,p[1]*1.1,p[2]*1.1)),col=(l,r)=>{const k=l+(rnd()-.5)*.5;return pick(k>.62?lit:k>.34?mid:drk,r)};
  const mean=a=>[0,1,2].map(i=>a.reduce((s,c)=>s+c[i],0)/a.length),ml=mean(lit),mm=mean(mid),md=mean(drk);w.base(m,p=>{const l=tone(p,grad(p));return(l>.5?V.mix(mm,ml,(l-.5)*1.6):V.mix(md,mm,l*2)).map(x=>x*.96)},false,{sway:o.sway??1,at:sw});
  const area=scatter(m,0,rnd).area,n=Math.min(o.max||26000,Math.round(area*2.6/(o.W*o.W*1.4))),L=[];for(let p of scatter(m,n,rnd)){const g=grad(p),l=tone(p,g);p=V.add(p,g,(rnd()*rnd()+.02)*(o.fluff||.5));const t=V.norm(V.cross(g,[rnd()-.5,rnd()-.5,rnd()-.5]));L.push({p,d:t,n:g,L:o.W*(1.2+rnd()*.7),W:o.W*(.8+rnd()*.4),c:col(l,rnd()),sway:sw(p)})}w.marks(L,{sway:o.sway??1,pad:1,maxS:o.maxS||6,lift:.2})};
 const pop=(x,z,h,r,W)=>{const y=height(x,z)-.2;TREES.push([x,z,r]);tree([[[x,y+h*.3,z],[r,h*.32,r]],[[x,y+h*.52,z],[r*.78,h*.34,r*.78]],[[x+.1,y+h*.75,z],[r*.42,h*.26,r*.42]]],{res:Math.max(.2,r*.14),W,rough:.35,fr:.9,k:1,fluff:.45,max:32000})};
 // left: the tall one, its small neighbours, the round one behind
 pop(-13.6,-34,8.6,1.75,.055);pop(-11.2,-35,5.6,1.15,.05);pop(-12.6,-37,4.4,1,.06);tree([[[-17.5,3.4,-37],[2.6,2.3,2.2]],[[-20.3,2.5,-36],[2.6,1.7,2]],[[-15.6,2.3,-35.5],[1.5,1.5,1.4]]],{res:.34,W:.065,rough:.7,fr:.8,fluff:.5});
 await step(.5);
 // right bank: heavy trees over the water
 tree([[[24.5,3.4,-73],[3,3.6,3.2]],[[29,6.4,-71],[4.8,6.4,5]],[[34.5,8.6,-67],[5.5,8,5.5]],[[31,3.2,-68],[5,3.4,4]],[[39,6,-62],[5.4,6,5.5]]],{res:.62,W:.12,rough:1.5,fr:.34,k:1.5,fluff:1,max:30000,maxS:4});
 tree([[[46,6,-52],[5.5,6.2,6]],[[50,8.4,-42],[6,8,6]],[[52,5,-31],[5,5,6]],[[56,8,-22],[6,7.6,6]]],{res:.7,W:.13,rough:1.5,fr:.34,k:1.5,fluff:1,max:30000,maxS:4});
 tree([[[57,5,-8],[5.5,5.2,6]],[[58,8,5],[6,7.8,6]],[[60,5,19],[5.5,5,7]],[[61,8,34],[7,8,8]]],{res:.8,W:.14,rough:1.5,fr:.34,k:1.5,fluff:1,max:26000,maxS:4});
 // behind the painter: shade trees on the meadow
 for(const[x,z,s]of[[-7,13,1],[-15,8,1.15],[-3.5,24,1.1],[-19,20,1.2],[-12,33,1.2],[-26,-6,1.1],[-24,34,1.3]]){const y=height(x,z);TREES.push([x,z,2.7*s]);tree([[[x,y+4.5*s,z],[2.7*s,1.9*s,2.6*s]],[[x+.9*s,y+5.9*s,z-.3],[1.8*s,1.3*s,1.8*s]],[[x-1.5*s,y+3.7*s,z+.7],[1.6*s,1.1*s,1.5*s]],[[x+1.7*s,y+3.9*s,z+.5],[1.5*s,1.2*s,1.5*s]],[[x-.3*s,y+3.5*s,z-1.5*s],[1.7*s,1*s,1.3*s]]],{res:.36,W:.056,rough:1.05,fr:.95,k:.6,fluff:.4,max:36000,maxS:8});
  const f=shape([{d:cap([x,y-.2,z],[x+.35*s,y+3.6*s,z],.19*s,.11*s),c:hex('#8a6a5a'),a:.4},{d:cap([x+.1,y+2.2*s,z],[x-1*s,y+3.7*s,z+.4],.09*s,.06),c:hex('#8a6a5a'),a:.4}],.1);solid(f,[x-1.3*s,y-.1,z-.5],[x+.9,y+3.9*s,z+.8],{res:.09,W:.03,max:9000,maxS:8})}
 // distant woods closing the meadow
 for(const[a,d,h]of[[1.7,80,8],[2.05,92,11],[2.4,84,9],[2.75,96,12],[3.1,86,9],[3.5,94,11],[3.9,82,8],[4.3,90,10],[4.62,78,8]]){const x=Math.sin(a)*d*-1,z=-Math.cos(a)*d;const q=[];for(let i=-1;i<2;i++)q.push([[x+i*9*Math.cos(a)+rnd()*2,1.2+h*(.42+.12*i*i*rnd()),z-i*9*Math.sin(a)],[8,h*(.42+rnd()*.14),6]]);tree(q,{res:1.1,W:.17,rough:2.2,fr:.2,k:2,fluff:1.2,max:11000,maxS:3})}
 await step(.62);
 // ---- buildings, bridge, chimneys, boats
 const bx=[];const B=(c,r,col,a)=>bx.push({c,r,col:hex(col),a});
 const Y=.6;for(let x=-42;x<34;x+=6.4)B([x,1.6,-140],[.75,1.8,1.6],'#cfc8b8');B([-5,4.05,-140],[40,.62,1.9],'#dcd6c6');B([-5,4.85,-140],[40,.16,2],'#c9c0b4');B([-5,3.4,-139],[40,.12,1.2],'#a7a8ae');
 for(const[x,z,h,r]of[[-33,-196,17,.5],[-23,-200,21,.55],[-18,-205,12,.45],[-10,-196,15,.5],[-5,-200,11,.45],[7,-197,20,.55],[13,-203,12,.45],[18.5,-200,13,.45],[31,-196,20,.6],[-46,-200,14,.5]])B([x,h/2+1,z],[r*.62,h/2,r*.62],'#c0958a');
 B([-6,5.2,-190],[22,1.6,3],'#d3b9a4');B([20,5,-188],[14,1.5,3],'#c9b8a8');B([39,5.6,-172],[6.6,2.6,4],'#ece4d0');B([42,7.6,-172],[4.6,1.2,3.4],'#e3dac8');B([34,4.2,-166],[4.6,1.7,3],'#ddd0b8');B([54,5,-165],[5.4,3.2,4],'#d9b698');B([51,3,-160],[7,1.2,2],'#d8d0be');
 B([-17.5,1.2,-31],[9,.42,.14],'#f6f0e4');B([-10.1,2.1,-32.5],[.55,1.15,.6],'#f8f0e6');B([-10.1,3.32,-32.5],[.66,.12,.7],'#cf8468');B([-16.5,2.9,-41],[2.6,1.7,1.6],'#f0e8dc');B([-16.5,4.8,-41],[2.8,.25,1.8],'#c97a5c');B([-26,3,-34],[2,2,2],'#ece2d4');B([-26,5.2,-34],[2.2,.25,2.2],'#c87858');
 {const pos=[],idx=[],col=[],L=[];const F=[[0,1,2,1],[0,1,2,-1],[1,0,2,1],[1,0,2,-1],[2,0,1,1],[2,0,1,-1]];
  for(const b of bx)for(const[a,u,v,s]of F){const n=[0,0,0];n[a]=s;let l=clamp(V.dot(n,SUN)*.6+.5);const cc=V.mix(b.col.map((x,i)=>x*[.66,.68,.8][i]),V.mix(b.col,[1,.97,.88],.15),l),o=pos.length/3;for(const[i,j]of[[-1,-1],[1,-1],[1,1],[-1,1]]){const p=[...b.c];p[a]+=s*b.r[a];p[u]+=i*b.r[u];p[v]+=j*b.r[v];pos.push(...p);col.push(cc)}idx.push(o,o+1,o+2,o,o+2,o+3);
    const far=b.c[2]<-100,W=far?.17:.05,ar=4*b.r[u]*b.r[v],nn=Math.min(9000,Math.round(ar*2.2/(W*W*1.5)));if(V.dot(n,V.sub([0,1.3,0],b.c))<-20)continue;for(let k=0;k<nn;k++){const p=[...b.c];p[a]+=s*b.r[a];p[u]+=(rnd()*2-1)*b.r[u];p[v]+=(rnd()*2-1)*b.r[v];L.push({p,d:V.norm([1,rnd()*.4,.2]),n,L:W*1.6,W:W*(.8+rnd()*.4),c:split(cc,.2,l),far})}}
  let i=0;w.base({pos,idx},()=>col[i++],true);w.marks(L.filter(m=>m.far),{pad:1,maxS:3});w.marks(L.filter(m=>!m.far),{pad:1,maxS:6})}
 // sails: thin curved triangles
 const sail=(x,z,h,yaw,o={})=>{const A=o.reach||5,w0=o.rate||.018,ph=o.ph||0;w.travel([x,0,z],t=>{const a=t*w0+ph,s=Math.sin(a)-Math.sin(ph),v=Math.cos(a),turn=(1-smooth(-.22,.22,v))*Math.PI-(1-smooth(-.22,.22,Math.cos(ph)))*Math.PI;return[Math.cos(yaw)*A*s,.03*Math.sin(t*.9+x),-Math.sin(yaw)*A*s,turn,.03*Math.sin(t*.6+x)]},()=>boat(x,z,h,yaw,o))};
 const boat=(x,z,h,yaw,o={})=>{const c=Math.cos(yaw),s=Math.sin(yaw),pt=(a,y,b=0)=>[x+a*c+b*s,y,z-a*s+b*c],pos=[],idx=[],L=[],W=o.W||.045,lit=hex('#fbf7ea'),sh=hex('#c9cfe0');const N=7;for(let i=0;i<=N;i++){const t=i/N,wd=h*.52*(1-t);for(let j=0;j<=4;j++){const q=j/4;pos.push(...pt(-q*wd,.35+t*h,Math.sin(q*3.1)*wd*.13))}}for(let i=0;i<N;i++)for(let j=0;j<4;j++){const a=i*5+j;idx.push(a,a+1,a+5,a+1,a+6,a+5)}
  w.base({pos,idx},V.mix(lit,sh,.1));for(let k=0;k<Math.min(7000,h*h*.26*2.6/(W*W*1.5)*2);k++){const t=1-Math.sqrt(rnd()),wd=h*.52*(1-t),q=rnd(),p=pt(-q*wd,.35+t*h,Math.sin(q*3.1)*wd*.13),f=k%2?1:-1;L.push({p,d:V.norm([.15*c,1,.1]),n:V.norm([s*f+.01,.05,c*f]),L:W*1.8,W:W,c:split(V.mix(lit,sh,q*.7*(f>0?.7:1)),.14,1)})}
  const hu=shape([{d:p=>{const q=[(p[0]-x)*c-(p[2]-z)*s,p[1],(p[0]-x)*s+(p[2]-z)*c];return ell([-.1*h,.12,0],[h*.42,.24,h*.12])(q)},c:hex(o.hull||'#e9e2d2'),a:.2},{d:cap(pt(.02,.1),pt(.02,h+.4),.03+h*.004,.02),c:hex('#a98a6a')}],.02);solid(hu,[x-h*.6,.0,z-h*.6],[x+h*.6,h+.5,z+h*.6],{res:.12,W,max:5000,maxS:6});w.marks(L,{pad:.3,maxS:6})};
 sail(-9.6,-52,4.3,.25,{W:.07,reach:6,rate:.021});sail(-28,-98,8.2,1.05,{W:.12,reach:7,rate:.015});sail(24.5,-58,5.6,.12,{W:.075,reach:-7,rate:.018});sail(33,12,5.2,2.4,{W:.07,reach:8,rate:.02});
 // the ferry with its passengers, and the rower
 {const X=14.2,Z=-45,p=[part(ell([X,.12,Z],[3.3,.3,.62]),'#4f9466',{a:.25,k:.02}),part(box([X,.33,Z],[2.7,.05,.5],.03),'#6aa878',{a:.25,k:.02}),part(cap([X-1.9,.3,Z],[X-1.9,2.5,Z],.035,.03),'#a08468',{k:.02}),part(box([X-1.86,1.9,Z],[.03,.42,.3],.01),'#e9e4e4',{k:.02}),part(box([X-1.85,1.4,Z],[.05,.3,.3],.01),'#c9574c',{k:.02}),part(box([X-1.85,2.25,Z],[.05,.16,.3],.01),'#4f68b0',{k:.02})];
  for(const[dx,c1,c2]of[[-1.95,'#8c5a50','#d99a58'],[-1.2,'#d9dce8','#ffffff'],[-.45,'#3a3448','#2c2630'],[.0,'#4a4058','#f0e2b0']])p.push(part(ell([X+dx,.7,Z],[.24,.42,.24]),c1,{a:.25,k:.05}),part(ball([X+dx,1.24,Z],.14),SK,{k:.03}),part(ell([X+dx,1.38,Z],[.19,.09,.19]),c2,{a:.2,k:.01}));p.push(part(ell([X-1.2,1.42,Z],[.52,.24,.52]),'#fbf6ec',{k:.01}));
  p.push(part(cap([X+1.05,.4,Z],[X+1.45,1.25,Z],.2,.16),'#f4eee4',{k:.05}),part(ball([X+1.5,1.5,Z],.15),SK,{k:.03}),part(ell([X+1.48,1.63,Z],[.24,.09,.22]),'#e8d49a',{k:.01}),part(cap([X+1.4,1.1,Z],[X+2.1,-.1,Z+.6],.035,.03),'#b08a60',{k:.01}));w.travel([X,0,Z],t=>[4*Math.sin(t*.035),.025*Math.sin(t*.8),0,0,.012*Math.sin(t*.7)],()=>solid(shape(p),[X-3.5,0,Z-.8],[X+3.5,2.6,Z+.8],{res:.09,W:.045,max:26000,maxS:6}));
  const x=15.6,z=-27,q=[part(ell([x,.08,z],[3.2,.12,.2]),'#c98a5a',{a:.25,k:.02}),part(cap([x,.2,z],[x+.2,.75,z],.16,.13),'#f4eee8',{k:.05}),part(ball([x+.22,1,z],.11),SK,{k:.03}),part(ell([x+.22,1.08,z],[.13,.08,.13]),'#3a2c34',{k:.01}),part(cap([x+.1,.6,z],[x-.6,.35,z],.05,.04),SK,{k:.03}),part(cap([x-.2,.4,z-.1],[x-1.2,.05,z+1.6],.02),'#b08a60',{k:.01})];w.travel([x,0,z],t=>[7*Math.sin(t*.045)+.22*Math.sin(t*1.5),.012*Math.sin(t*3),0,0,.01*Math.sin(t*1.5)],()=>solid(shape(q),[x-3.3,0,z-.5],[x+3.3,1.3,z+1.7],{res:.07,W:.032,max:14000,maxS:6}))}
 // reeds in the water, small flowers in the grass
 {const L=[];for(let i=0;i<2600;i++){const t=rnd(),x=1.1+t*4.6,z=-8.8+noise(t*6,2)*.5+(rnd()-.5)*.5;L.push({p:[x,rnd()*rnd()*.07,z+noise(x*3,1)*.4],d:V.norm([1,(rnd()-.3)*.7,0]),n:[0,.3,1],L:.03+rnd()*.03,W:.012,c:split(pick(pal('#a9b57c #8fa678 #c6c08c #86a39a #9fb4c0'),rnd()),.3,1),sway:.05})}
  for(let i=0;i<900;i++){const x=-9+rnd()*10,z=-10+rnd()*22;if(SHORE(z)-x<.5||noise(x*.8,z*.8,4)<.12)continue;const h=height(x,z);for(let k=0;k<5;k++)L.push({p:[x+(rnd()-.5)*.05,h+.07+rnd()*.03,z+(rnd()-.5)*.05],d:[1,0,0],n:[0,1,0],L:.02,W:.014,c:pick(pal('#f6e27a #fbf3c0 #f0a860 #f4c8c0'),rnd())})}w.marks(L,{pad:.5,sway:1,maxS:6})}
 await step(.74);
 // ---- ground and water in one field of dots
 w.field(ground,[{pal:GR,shade:GRS,len:2.2,wid:.85,up:0,tilt:1.1,bend:.6,spread:.7,dens:1.15,dark:.92},{pal:SANDP,shade:SANDS,len:1.7,wid:1,spread:1,dens:1.1,dark:.96},{pal:WAT,len:3.3,wid:.82,spread:.03,reflect:.62,dens:1.1,dark:.97,drop:.0},{pal:MEAD,shade:GRS,len:1.7,wid:1,spread:1,dens:1.1}],
  {near:48,far:460,cx:0,cz:-6,wmin:.0105,cover:1.15,fine:24,step:.35,rings:7,R0:2.4,cap:30000,water:true,raw:height,lift:.1});
 await step(.88);
 // ---- sky: pale blue, warm haze above the factories, drifting smoke
 {const Rs=560,dirOf=(az,el)=>[Math.sin(az)*Math.cos(el),Math.sin(el),-Math.cos(az)*Math.cos(el)],top=hex('#8fa9d8'),midc=hex('#b3c3dc'),hor=hex('#e2dfd4'),smo=hex('#94949f'),wm=hex('#ecdcc2');
  const col=d=>{const el=Math.asin(clamp(d[1],-1,1));let c=el<.25?V.mix(hor,midc,smooth(-.02,.25,el)):V.mix(midc,top,smooth(.25,1.15,el));const az=Math.atan2(d[0],-d[2]);const n=fbm(d[0]*3,d[1]*7,d[2]*3);c=V.mix(c,wm,clamp(n*.55)*(1-smooth(.3,.9,el)));const t=-1,sx=-.035+t*.2+t*t*.12;if(t>0&&Math.abs(az)<.9){const wd=.012+t*.12,k=Math.exp(-Math.pow((az-sx)/wd,2))*smooth(-.02,.16,t)*smooth(1.25,.25,t)*(.85+.3*noise(az*22,el*12));c=V.mix(c,smo,clamp(k*.85))}return c};
  const maps=w.skyMaps((d,az,el)=>{const an=noise(d[0]*4,d[1]*7,d[2]*4)*1.3;return{c:col(d),a:Math.cos(an),b:Math.sin(an)}},MAP,1024,256,p=>{const g=(p[0]+p[1]+p[2])/3;return p.map((z,i)=>(g+(z-g)*1.4)*1.17+[.012,.01,0][i])});
  {const pos=[],idx=[],A=120,B=40;for(let j=0;j<=B;j++)for(let i=0;i<=A;i++){const d=dirOf(i/A*6.2832,-.12+j/B*1.69);pos.push(...d.map(x=>x*Rs*1.05));if(j<B&&i<A){const a=j*(A+1)+i;idx.push(a,a+1,a+A+1,a+1,a+A+2,a+A+1)}}const o=w.base({pos,idx},p=>{const d=V.norm(p);let q=[0,0,0];for(let k=0;k<25;k++)q=V.add(q,maps.at(Math.atan2(d[0],-d[2])+(k%5-2)*.012,Math.asin(clamp(d[1],-1,1))+(Math.floor(k/5)-2)*.012),.04);return q},true);o.material=w.underMat({});o.material.uniforms.uHaze={value:0};o.material.uniforms.uCloud={value:0}}
  const SA=12,LO=[-.03,.22,.5,.85],HI=[.22,.5,.85,1.571];for(let r=0;r<4;r++)for(let q=0;q<SA;q++){const L=[],ar=(Math.sin(HI[r])-Math.sin(LO[r]))*6.2832/SA,n=Math.round(ar*52000);for(let i=0;i<n;i++){const d=dirOf((q+rnd())/SA*6.2832,Math.asin(mix(Math.sin(LO[r]),Math.sin(HI[r]),rnd())));L.push({p:[d[0]*Rs,d[1]*Rs-6,d[2]*Rs],d:[1,0,0],n:[0,1,0],L:Rs*.0066*(.9+rnd()*.4),W:Rs*.0053*(.8+rnd()*.4),c:[1,1,1]})}
   const o=w.marks(L,{sky:{uSkyCol:maps.col,uSkyDir:maps.dir,uSky:new THREE.Vector4(.0035,16,Rs,.004),uSmoke:.42},pad:40,maxS:3,spread:3,vibe:0});o.material.uniforms.uHaze={value:0};o.material.uniforms.uCloud={value:0}}}
 w.U.uRings.value[0].set(1.4,-3.05,.8,0);w.U.uRings.value[1].set(1.13,-5.3,.8,0);w.U.uRings.value[2].set(.68,-2.85,.55,0);
 await step(1);
 const blocks=[[.2,-2.88,.22],[1.4,-3.05,.16],[1.13,-5.3,.16],[-.85,-1.86,.25],[-.32,-1.91,.25],[.2,-1.98,.2],[-.6,-1.58,.12],[-1.55,-3.95,.4],[-4,-12.2,.4],[-3.1,-11.2,.5],[-13.6,-34,1.6],[-7,13,.25],[-15,8,.28],[-3.5,24,.28],[-19,20,.3],[-12,33,.3],[-26,-6,.28]];
 return{world:w,ground:(x,z)=>height(x,z),start:{x:0,z:0,yaw:0,pitch:-.093,eye:1.2-height(0,0)},eye:1.55,fov:40,mark:5,radius:42,blocks,speed:1.6,name:'seurat',free:(x,z)=>height(x,z)>-.8&&z>-28}}
