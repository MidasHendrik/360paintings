// A Wheatfield, with Cypresses. Metres. The painter stands at 0,0 and looks towards -z.
import{RNG,V,noise,fbm,mix,smooth,clamp,pal,pick,ell,cap,shape,mesh,scatter,hex}from'../util.js';
import{World,THREE}from'../engine.js';import MAP from'./sky_vangogh.js';
const SUN=V.norm([-.55,.75,.4]);
const PATHX=z=>z>0?.4+1.5*Math.sin(z*.11):z>-5?.4-.55*smooth(0,-5,z):-.15+(-5-z)*1.55;
// the edge between wheat and grass, measured in the painting: x for a distance in front of the painter
const EDGEX=z=>{const D=-z;return D<5.3?-1:D<6.2?mix(-1,1.1,(D-5.3)/.9):D<13?mix(1.1,7.6,(D-6.2)/6.8):7.6+(D-13)*.5};
const WHEAT=pal('#cfa42a #dcb63e #b18a20 #93731b #d9c05e #82782a #bf8224 #e6d684'),WHEATS=pal('#a8851f #8c6c18 #b99a30 #6f6a22 #7d5a1c #94822c');
const GRASS=pal('#6d8f4e #86a765 #4f7440 #a3b86c #7fae90 #5c7f35 #c0c27a #3c5f3c'),GRASSS=pal('#35583a #2c4a3f #4a6e3c #26405a #5f7f48');
const HEDGE=pal('#2f5230 #3f6a35 #577b38 #1f3b2c #7d8f3a #24485a #6b8a4c #a59a3a'),PATH=pal('#d9d3b8 #c3c8b4 #e9e2c4 #aebfb8 #cbb98a #b7a57c #dfe2d2'),PATHS=pal('#8fa39a #9b9a7c #7f93a3');
const FARG=pal('#7c9a4a #94a954 #5f8544 #b7b45c #6b9a70 #4c743f'),FARY=pal('#dcb846 #e8cb62 #c79c34 #d4a93a #efdc8c #a98d34');
const hills=(x,z)=>.35*noise(x*.035+3,z*.035)+.12*noise(x*.13,z*.13+5)+smooth(28,75,Math.hypot(x,z))*2.2*(.5+.5*noise(x*.02,z*.02,9));
function ground(x,z){let h=hills(x,z),n=noise(x*.35,z*.35),n2=noise(x*1.3,z*1.3,4),r=Math.hypot(x,z),m,s=.12,a=.5*noise(x*.05,z*.05,2)*3+.4*n;
 const px=PATHX(z),dp=Math.abs(x-px)+.22*n2+.15*n,onPath=z>-21&&z<46;
 const grove=Math.hypot(x+9,(z-27)*1.1)<12.5+n*1.5;
 if(z<-23.6+n*1.1&&z>-31+n)m=3;else if(z<=-31+n||r>62+n*3){const f=noise(x*.045+4,z*.06,1);m=f>-.02?5:4;a=.25*f+(m===4?.2:0);if(Math.abs(f+.02)<.045)m=3}
 else if(onPath&&dp<.62)m=2;else if(onPath&&dp<1.5+.5*n)m=1;else if(grove)m=1;else m=0;
 if(z<-1&&z>-17){const e=x-EDGEX(z)+.25*n2;m=z<-5.6?(e>0?(Math.abs(x-EDGEX(z)-1.6)<.45+.25*n2&&z>-12&&n>-.05?2:1):0):(m===2?2:e>0?1:0)} // green corner bottom right and the pale mound, as in the painting
 if(m===2){h-=.05;a=Math.PI/2+.5*n}if(m===1){s=.25+.4*smooth(.1,.6,n2);a+=1.2*n2}if(m===3){s=.45+.4*n;a=1.5*n2}if(m===0){a=.35+1.1*noise(x*.07,z*.11,3)+.8*noise(x*.22,z*.3,6);s=.1+.5*smooth(.15,.7,noise(x*.12,z*.4,7))}
 for(const t of SHADE){const d=Math.hypot(x-t[0],z-t[1]);if(d<t[2])s=Math.max(s,.85*smooth(t[2],t[2]*.5,d))}
 return{h,m,s,a}}
const CYP=[[8.95,-21,13.7,1.45],[7,-21.4,7,1.3],[-37,-42,11,1.5],[-35,-43,8,1.2],[34,-40,12,1.6],[-24,33,12.5,1.6],[19,30,11.5,1.6],[21.4,31.5,8,1.35],[47,6,12,1.6],[-52,2,10.5,1.5]];
const OLIVES=[[-3.15,-11.6,.66],[-14,20,.8],[-7,23,.85],[-13.5,29,.9],[-5,31.5,.8],[-17,37,.85],[2.8,25,.72]];
const SHADE=[...CYP.map(c=>[c[0]+.5,c[1]-.4,c[3]*1.7]),...OLIVES.map(o=>[o[0],o[1],3.2*o[2]])];

export default async function(R,step){
 const w=new World(R,{brush:'stroke',sun:SUN,relief:1.05,streak:.26,gloss:.13,streak2:.13,pulse:1,glint:.55,gust:1,tol:[.85,1.15],dark:.8,haze:.0011,hazeCol:hex('#b9cbd6')}),rnd=RNG(1889);
 await step(.05);
 // ---- ground
 w.field(ground,[{pal:WHEAT,shade:WHEATS,len:4.4,wid:1.05,up:.6,bend:1.2,spread:.3,dens:1,dark:.8,drop:.05},{pal:GRASS,shade:GRASSS,len:4,wid:1.05,up:.26,bend:1.6,spread:.45,dens:1,dark:.8},{pal:PATH,shade:PATHS,len:4,wid:1.35,bend:.8,spread:.12,dark:.95},{pal:HEDGE,shade:pal('#1e3a2c #29492f #1c3345 #3c5b30 #142a24'),len:3.6,wid:1.1,up:.5,bend:1.6,spread:.5,dark:.7},{pal:FARG,shade:GRASSS,len:5,wid:1.1,bend:.8,spread:.08},{pal:FARY,shade:WHEATS,len:5,wid:1.1,bend:.8,spread:.08}],
  {near:96,far:420,cx:0,cz:0,wmin:.034,cover:1,fine:50,step:.8,rings:7,R0:3,cap:18000});
 await step(.25);
 const at=(x,z)=>hills(x,z);
 // ---- cypresses: flames of dark green
 const CD=pal('#1d3a2e #16302b #274a33 #1b2f3e #34583a #12241f #2b4f45'),CL=pal('#4f7238 #6a8238 #8a8c3c #3f6d44 #a08a3a #5c8a5a');
 for(const[x,z,H,Rr]of CYP){const y0=at(x,z)-.1,sd=x*3+z,prof=t=>Math.pow(t+.015,.3)*Math.pow(1-t,.72)*1.42*(1+.16*Math.sin(t*17+sd)),lean=t=>.35*Math.sin(t*2.6+sd)*t;
  const rad=(t,a)=>Rr*prof(t)*(1+.3*noise(Math.cos(a)*1.6+sd,Math.sin(a)*1.6,t*7)+.14*noise(Math.cos(a)*4,Math.sin(a)*4+sd,t*20));
  const P=(t,a,k=1)=>{const r=rad(t,a)*k;return[x+lean(t)+Math.cos(a)*r,y0+t*H,z+Math.sin(a)*r]};
  const pos=[],idx=[],A=20,B=26;for(let j=0;j<=B;j++)for(let i=0;i<A;i++){pos.push(...P(j/B*.985,i/A*6.2832,.84));if(j<B){const a=j*A+i,b=j*A+(i+1)%A;idx.push(a,a+A,b,b,a+A,b+A)}}
  w.base({pos,idx},p=>V.mix(hex('#152a26'),hex('#22402f'),clamp((p[1]-y0)/H)),false,{sway:1,at:p=>.95*Math.pow(clamp((p[1]-y0)/H),2)});
  const L=[],near=Math.hypot(x,z)<30,n=Math.round((near?1050:560)*H);
  for(let i=0;i<n;i++){let t=Math.pow(rnd(),.9);if(rnd()>prof(t)*1.1+.1)continue;const a=rnd()*6.2832,o=[Math.cos(a),0,Math.sin(a)],tg=[-o[2],0,o[0]],sw=noise(o[0]*2+sd,t*9,o[2]*2)*1.1,p=P(t,a,.88+rnd()*.2+(rnd()<.07?.14:0)),out=.18+rnd()*.5+.25*noise(t*14,a*2,sd);
   const lit=V.dot(o,SUN)*.5+.5,c=rnd()<.05+.24*lit*lit?pick(CL,rnd()):pick(CD,rnd());
   L.push({p,d:V.norm([o[0]*out+tg[0]*sw*.5,1,o[2]*out+tg[2]*sw*.5]),n:V.norm([o[0],.25,o[2]]),cv:(rnd()<.5?-1:1)*(.3+.6*rnd()),L:(.45+rnd()*.7)*(1-.35*t),W:.062+rnd()*.045,c,sway:.95*t*t+.02})}
  w.marks(L,{traced:1,sway:1,flow:.13,rim:.75,rimCol:hex('#152a45'),pad:2,maxS:9})}
 await step(.4);
 // ---- leafy shapes: olives, round bushes, the spiky tree
 const leafy=(parts,res,cov,colD,colL,o)=>{const f=shape(parts,o.k||.5);let lo=[1e9,1e9,1e9],hi=[-1e9,-1e9,-1e9];for(const q of parts)for(let i=0;i<3;i++){lo[i]=Math.min(lo[i],q.c0[i]-q.r0-.4);hi[i]=Math.max(hi[i],q.c0[i]+q.r0+.4)}
  const f2=p=>f(p)+.16*(o.rough??1)*noise(p[0]*2.1,p[1]*2.1,p[2]*2.1)+.1,gr=(p,e)=>V.norm([0,1,2].map(i=>{const a=[...p],b=[...p];a[i]+=e;b[i]-=e;return f2(a)-f2(b)})),m=mesh(f2,lo,hi,res);const sw=p=>clamp((p[1]-lo[1]-.4)*.09,0,.6);w.base(m,o.under,false,{sway:o.sway??.6,at:sw});const area=scatter(m,0,rnd).area,L=[],n=Math.min(o.max||26000,Math.round(area*cov/(o.L*o.W)));
  for(const p0 of scatter(m,n,rnd)){const nn=gr(p0,.06),q=[p0[0]*(o.fr||.9),p0[1]*(o.fr||.9),p0[2]*(o.fr||.9)],fl=[noise(q[0],q[1],q[2]+7),noise(q[0]+5,q[1],q[2])+(o.upw||0),noise(q[0],q[1]+9,q[2])];
   let d=V.norm(V.cross(nn,fl));if(o.round){d=V.norm(V.cross(nn,V.norm([.35,1,.2])));}if(o.upw)d=V.norm(V.add([nn[0]*.7,1,nn[2]*.7],fl,.8));
   const lit=clamp(V.dot(nn,SUN)*.55+.45+.25*fl[0]),c=rnd()<lit?pick(colL,rnd()):pick(colD,rnd());
   L.push({p:V.add(p0,nn,.03+rnd()*(o.fluff||.1)),d,n:nn,cv:(o.cv||.7)*(rnd()<.8?1:-1)*(.4+rnd()*.7),L:o.L*(.65+rnd()*.8),W:o.W*(.7+rnd()*.6),c,sway:sw(p0)})}
  w.marks(L,{traced:1,sway:o.sway??.6,flow:o.flow??.07,rim:o.rim??.6,rimCol:o.rimCol||hex('#1d3350'),pad:1,maxS:8})};
 const E=(c,r)=>({d:ell(c,r),c0:c,r0:Math.max(...r)}),OD=pal('#4f7a5c #3c6650 #5e8a72 #2f5a4c #56799a #41663f'),OL=pal('#a9c9a2 #c5dbb8 #8fb893 #7ea98e #dbe5c8 #9cc0b8 #b9c98a');
 for(const[x,z,s]of OLIVES){const y=at(x,z),b=(a,h,c,r,q,u)=>E([x+a*s,y+h*s,z+c*s],[r*s,q*s,u*s]);
  leafy([b(-1.9,1.25,.2,1.05,.8,1),b(-1.1,2.1,-.3,1.05,.85,1),b(.1,2.5,.1,1.1,.8,1.1),b(1.2,2,.3,1.1,.85,1),b(2.1,1.3,0,.95,.75,1),b(.2,1.5,.9,1.15,.8,.75),b(-.8,1.3,-.8,1,.8,.8),b(1,1.35,-.8,1.1,.8,.8)],.17,2.5,OD,OL,{k:.22,rough:1.6,L:.27,W:.056,cv:1.1,under:hex('#4d7760'),rim:.45,rimCol:hex('#27464f'),fr:1.5,fluff:.2,max:x===-3.15?34000:22000});
  const T=[];const tr=(p,q,r)=>{const m=mesh(shape([{d:cap([x+p[0]*s,y+p[1]*s,z+p[2]*s],[x+q[0]*s,y+q[1]*s,z+q[2]*s],r,r*.7)}]),[x-2*s,y-.3,z-1.3],[x+2*s,y+1.8*s,z+1.3],.09);if(m.idx.length){w.base(m,hex('#2c3c55'));for(const v of scatter(m,260,rnd))T.push({p:v,d:V.norm(V.sub(q,p)),n:V.norm([v[0]-x,.1,v[2]-z]),cv:.3,L:.4,W:.06,c:pick(pal('#26364f #3d5273 #1b2536 #6b7f8f #55543a'),rnd())})}};
  tr([.1,-.1,.1],[-.35,.6,0],.17);tr([-.35,.6,0],[-1.2,1.2,.1],.12);tr([.1,.2,.1],[.8,1.1,0],.13);w.marks(T,{pad:.5,traced:1})}
 await step(.55);
 const GD=pal('#2b5a34 #1e4430 #3b6d3a #24485c #4a7a3c'),GL=pal('#6f9a48 #8bab4e #b3b551 #5d8f56 #9aae3f');
 {const y=at(-7,-20),spike=(x,z,h,r)=>leafy([E([x,at(x,z)+h*.5,z],[r,h*.55,r]),E([x-r*.8,at(x,z)+h*.42,z],[r*.7,h*.42,r*.7]),E([x+r*.8,at(x,z)+h*.4,z+.2],[r*.7,h*.4,r*.7])],.22,2,GD,GL,{L:.62,W:.085,upw:.4,cv:.8,under:hex('#23472f'),rim:.6,fluff:.45,rough:2,max:9000,sway:1});
  spike(-8.1,-20.3,2.9,1.4);spike(-5.3,-20.8,3.1,1.5);spike(3.4,-26,3.9,1.1);spike(5,-25.6,3.6,1);spike(-30,-27,4.2,1.8);spike(24,-28,4,1.6);spike(-34,14,4.5,1.8)}
 const bush=(x,z,r,dark)=>leafy([E([x,at(x,z)+r*.62,z],[r*1.08,r*.86,r])],r*.14,2.1,dark?pal('#1d4030 #16332c #27503a #1c3850'):GD,dark?pal('#3a6a40 #2f5f48 #4d7a3e'):pal('#7aa04c #96b152 #b9bb57 #6d9a66 #588a4c'),{L:.4*Math.sqrt(r),W:.075,cv:.8,round:1,under:dark?hex('#1a382c'):hex('#4a7238'),rim:.95,rough:.9,fluff:.09,max:9000,sway:.35});
 bush(4.4,-8.3,.5);bush(3.1,-7.2,.36);bush(.9,-26.2,1.35);bush(1.9,-28.2,1.35,1);bush(-1.3,-27.2,1.15,1);bush(8.2,-18.7,1.25);bush(9.9,-18.2,.85);bush(11.9,-20,1.2,1);bush(13.4,-21.6,1.7);bush(6.2,-20,.8);bush(5.6,-23.7,1);bush(16.5,-23.5,1.3);bush(-11.5,-25,1.4);bush(-14.5,-25.6,1.7,1);bush(-19,-26,1.5);bush(21,-26,1.6,1);bush(-22,-24.6,1.2);
 {const a=[];for(let i=0;i<14;i++){const t=i/14*6.2832+.3,r=57+7*noise(i,3);const x=Math.cos(t)*r,z=Math.sin(t)*r;if(z<-24)continue;bush(x,z,1.5+rnd()*1.2,rnd()<.4)}}
 await step(.68);
 // ---- flowers along the path
 {const L=[],red=pal('#d8412c #e25a34 #b92f28 #ef7a4a'),wh=pal('#f1ecd8 #dfe6e4 #f4e3a8 #c9d6ea');for(let i=0;i<620;i++){const c=Math.floor(rnd()*26),cz=-20+c*1.75+noise(c*7,1)*1.6,z=cz+(rnd()-.5)*2.2,side=noise(c*3.3,8)>0?1:-1,x=PATHX(z)+side*(.95+rnd()*1.1);const p=[x,at(x,z)+.18+rnd()*.3,z],f=c%3?red:wh,a=rnd()*6.28;for(let k=0;k<2;k++)L.push({p:V.add(p,[rnd()*.05,rnd()*.03,0]),d:V.norm([Math.cos(a+k),.35,Math.sin(a+k)]),n:[0,1,0],cv:.8,L:.085+rnd()*.06,W:.05+rnd()*.025,c:pick(f,rnd()),sway:.2})}w.marks(L,{sway:1,pad:1,traced:1})}
 // ---- the Alpilles: three rows of folded hills, contours in dark blue
 {const hump=(c,s,f,k)=>{const n=noise(c*f+k,s*f,k);return 1-Math.abs(n)*1.5};const F=az=>Math.abs(((az+Math.PI)%6.2832+6.2832)%6.2832-Math.PI),rows=[[285,1.2,'#8197bd','#566f9f'],[245,.92,'#93a7c8','#6078a6'],[205,.55,'#7488ae','#4a6090']];
  for(const[j,[Rm,hs,ca,cb]]of rows.entries()){const Hh=az=>{const c=Math.cos(az-.42),s=Math.sin(az-.42),k=j*5;const ridge=.42+.42*noise(c*5+k,s*5,1)+.34*hump(c,s,9,k+4)+.12*hump(c,s,22,k+6);return hs*(.7+.55*smooth(.32,.5,az)*smooth(1.5,.9,az)+.3*smooth(.6,1.3,Math.abs(az)))*(10+58*Math.pow(clamp(ridge*.8),1.5)*(.4+.6*smooth(1.5,.1,F(az-.5))))};
   const pt=(az,v)=>{const r=Rm-(1-v)*34;return[Math.sin(az)*r,v*Hh(az)-2,-Math.cos(az)*r]},pos=[],idx=[],A=360,B=5;for(let i=0;i<=A;i++)for(let b=0;b<=B;b++){pos.push(...pt(i/A*6.2832,b/B*.985));if(i<A&&b<B){const a=i*(B+1)+b;idx.push(a,a+B+1,a+1,a+1,a+B+1,a+B+2)}}
   w.base({pos,idx},V.mix(hex(ca),hex(cb),.45),true);
   const A1=[...pal('#93a8c8 #aab9d2 #7f95ba #c0cad8 #92a6c4'),hex(ca)],B1=[...pal('#566d9c #465c8c #667cab #6f8ba6'),hex(cb)];
   for(let q=0;q<8;q++){const L=[];const n=1500;for(let i=0;i<n;i++){const az=(q+rnd())/8*6.2832,v=Math.sqrt(rnd()),e=.012,p=pt(az,v),psi=(a,u)=>u*2.3+.75*noise(Math.sin(a)*8+j,Math.cos(a)*8,u*.9)+.35*noise(Math.sin(a)*18+j,Math.cos(a)*18,u*2),f0=psi(az,v),fa=(psi(az+e,v)-f0)/e/Rm,fv=(psi(az,v+.04)-f0)/.04/Hh(az),t=[Math.cos(az),0,Math.sin(az)],up=V.norm(V.sub(pt(az,1),pt(az,0)));
     let da=fv,dv=-fa;const l=Math.hypot(da,dv)||1;da/=l;dv/=l;const d=V.norm(V.add([t[0]*da,0,t[2]*da],up,dv)),band=smooth(-.75,-.45,Math.sin(f0*11+j))*.92,c=rnd()<band?pick(A1,rnd()):pick(B1,rnd());
     L.push({p,d,n:V.norm([-Math.sin(az),.5,Math.cos(az)]),cv:(rnd()-.5)*.7,L:7+rnd()*7,W:1.25+rnd()*.7,c})}
    for(let i=0;i<150;i++){const az=(q+i/150)/8*6.2832,p=pt(az,1.0),p2=pt(az+.012,1.0);L.push({p,d:V.norm(V.sub(p2,p)),n:V.norm([-Math.sin(az),.3,Math.cos(az)]),cv:.1,L:9.5,W:1.5+rnd()*.6,c:pick(pal('#34456f #425580 #2b3b63 #51658f'),rnd())})}
    w.marks(L,{traced:1,pad:12,maxS:3,lift:.5*(3-j),flow:.035})}}}
 await step(.8);
 // ---- sky. One flow field decides both direction and colour: strokes run along the bands, as in the painting
 {const Rs=520,DEG=Math.PI/180,sw=[];const add=(az,el,r,s,cl)=>{az*=DEG;el*=DEG;sw.push({c:[Math.sin(az)*Math.cos(el),Math.sin(el),-Math.cos(az)*Math.cos(el)],r:r*DEG,s,cl})};
  // the clouds of the painting, straight ahead
  add(10,14.5,6.5,1.3,1);add(17,12,6,1.1,.95);add(-6,9.5,6,1.1,.9);add(-20,27,9,-1.2,1);add(-4,24,7,1.4,.9);add(6,25,8,-1.3,.6);add(25,28,6,-1.7,.8);add(-33,15,8,1.2,.6);add(-15,17,7,-1,.25);add(33,17,8,1.2,.8);add(15,36,8,1.5,-.3);add(-26,37,9,1.3,.4);
  for(let i=0;i<40;i++){const az=42+rnd()*276,el=8+Math.pow(rnd(),1.3)*62;add(az,el,6+rnd()*7,(rnd()<.5?-1:1)*(1+rnd()*.6),rnd()<.68?.6+rnd()*.5:-.4)}for(let i=0;i<9;i++)add(-40+rnd()*80,43+rnd()*35,8+rnd()*6,(rnd()<.5?-1:1)*1.3,rnd()<.6?.8:-.2);
  const field=d=>{let psi=1.5*noise(d[0]*2.3+1,d[1]*6,d[2]*2.3)+.6*noise(d[0]*6,d[1]*13,d[2]*6+3)+d[1]*2.6,cl=.75*noise(d[0]*2.6+9,d[1]*5.5,d[2]*2.6)-.44;for(const s of sw){const a=Math.acos(clamp(V.dot(d,s.c),-1,1))/s.r;if(a<3){const g=Math.exp(-a*a);psi+=s.s*g*1.35;cl+=s.cl*g*1.15}}return[psi,cl]};
  const dirOf=(az,el)=>[Math.sin(az)*Math.cos(el),Math.sin(el),-Math.cos(az)*Math.cos(el)];
  const CW=pal('#f8f5e8 #ffffff #f3efe0 #fbf1c6 #e9eef4 #ffffff'),CS=pal('#bccbe6 #cdd6ea #a9bee2 #d9d5e6 #b7c4dc'),CB=pal('#6f93dc #87a8e6 #5f84cf #9ab4e4'),TE=pal('#8fcbbd #a2d6c7 #7fbfb6 #b9e0d0 #8ac6cc #9fd3bb'),LV=pal('#c8cde2 #b5c0de #d6d8e6 #a8bcdf');
  const color=(psi,cl,sh,r1,r2)=>{const b=Math.sin(psi*7.5)*.5+.5;if(cl>.1&&sh>.09+.2*r2)return b<.55?pick(CB,r1):pick(CS,r1);if(cl>.42)return b<.16&&r2<.75?pick(CS,r1):r2<.05?pick(CB,r1):pick(CW,r1);if(cl>.2)return b<.38?pick(CS,r1):b>.8?pick(CW,r1):r2<.16?pick(CB,r1):pick(LV,r1);if(cl>.08)return r2<.55?pick(CB,r1):pick(LV,r1);return b<.2?pick(LV,r1):b>.86?pick(pal('#e4eee4 #d2e8e0'),r1):pick(TE,r1)};
  // both maps: the invented sky all around, the real one where the painter looked
  // every colour from the photo goes to the nearest pure colour of the palette: a painter's sky has few colours, not averages
  const PS=pal('#ffffff #f8f5e8 #eef0ee #fbf1c6 #f3e6b0 #d3dbee #bccbe8 #a5bbe4 #86a5e0 #6c8fd8 #5b80cc #c9cbe4 #b4bade #a8d8cb #8fcbbd #7dbdb2 #bfe2d6 #92c4cc'),lum=c=>.3*c[0]+.59*c[1]+.11*c[2];
  const snap=p=>{const l=lum(p),L=clamp((l-.46)/.37,0,1)*.6+.42;p=p.map(z=>L+(z-l)*1.9);let b=9,o=p;for(const c of PS){const lc=lum(c),d=Math.pow((lc-L)*1.05,2)+Math.pow((c[0]-lc)-(p[0]-L),2)*1.5+Math.pow((c[2]-lc)-(p[2]-L),2)*1.5+rnd()*.0035;if(d<b){b=d;o=c}}return o};
  const maps=w.skyMaps((d,az,el)=>{const t=[Math.cos(az),0,Math.sin(az)],u=[-Math.sin(az)*Math.sin(el),Math.cos(el),Math.cos(az)*Math.sin(el)],e=.03,[psi,cl]=field(d),pa=(field(V.norm(V.add(d,t,e)))[0]-psi)/e,pu=(field(V.norm(V.add(d,u,e)))[0]-psi)/e,l=Math.hypot(pa,pu)||1,s=Math.min(1,l/.8)/l;
   const c=color(psi,cl,field(V.norm(V.add(d,u,.05)))[1]-cl,clamp(rnd()*.45+.28+.55*noise(d[0]*9,d[1]*20,d[2]*9)),rnd());return{c,a:pu*s,b:-pa*s}},MAP,1024,256,snap);
  {const pos=[],idx=[],A=160,B=40;for(let j=0;j<=B;j++)for(let i=0;i<=A;i++){const d=dirOf(i/A*6.2832,-.12+j/B*1.69);pos.push(d[0]*Rs*1.06,d[1]*Rs*1.06,d[2]*Rs*1.06);if(j<B&&i<A){const a=j*(A+1)+i;idx.push(a,a+1,a+A+1,a+1,a+A+2,a+A+1)}}
   w.base({pos,idx},p=>{const d=V.norm(p);let s=[0,0,0];for(let k=0;k<9;k++){const c=maps.at(Math.atan2(d[0],-d[2])+(k%3-1)*.012,Math.asin(d[1])+(Math.floor(k/3)-1)*.012);s=V.add(s,c,1/9)}return V.mix(s,hex('#d2c7a6'),.3)},true,null,true)}
  const SA=10,SE=3;for(let q=0;q<SA;q++)for(let r=0;r<SE;r++){const L=[],lo=[-.05,.42,.86][r],hi=[.42,.86,1.571][r],ar=(Math.sin(hi)-Math.sin(lo))*6.2832/SA,n=Math.round(ar*2*7600);
   for(let i=0;i<n;i++){const d=dirOf((q+rnd())/SA*6.2832,Math.asin(mix(Math.sin(lo),Math.sin(hi),rnd())));L.push({p:[d[0]*Rs,d[1]*Rs-6,d[2]*Rs],d:[1,0,0],n:[0,1,0],L:Rs*(.038+rnd()*.045),W:Rs*(.0066+rnd()*.0056),c:[1,1,1]})}
   w.marks(L,{sky:{uSkyCol:maps.col,uSkyDir:maps.dir,uSky:new THREE.Vector4(.018,7,Rs,.007),uSmoke:0},pad:110,maxS:2,spread:4})}}
 await step(1);
 const blocks=[...CYP.map(c=>[c[0],c[1],c[3]*.75]),...OLIVES.map(o=>[o[0],o[1],o[2]*.7]),[.9,-26.2,1.2],[1.9,-28.2,1.2],[8.2,-18.7,1.1],[9.9,-18.2,.8],[11.9,-20,1],[13.4,-21.6,1.5]];
 return{world:w,ground:(x,z)=>hills(x,z),start:{x:0,z:0,yaw:0,pitch:.135,eye:1.65},eye:1.65,fov:50,mark:8.5,radius:54,blocks,speed:2.2,name:'vangogh',trace:{flow:.075,far:150,sway:p=>{const h=Math.max(0,p[1]-1.4);return p[2]<-30?0:p[2]<-19&&p[0]>5?.95*Math.pow(clamp(h/13.7),2):Math.min(.2,h*.06)}},free:()=>true}}
