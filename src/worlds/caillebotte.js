// Paris Street; Rainy Day (1877). Metres. The street plan was recovered from the painting: two vanishing points give the lens (700 on a width of 1000),
// the horizon goes through the eyes of everybody, so every pair of feet has a distance. The painter stands at 0,0 and looks towards -z.
import{RNG,clamp}from'../util.js';import{Stage,load}from'../stage.js';import P from'./stage_caillebotte.js';
const SH=1-P.HZ/(P.H/2),FOV=2*Math.atan(P.H/2/P.F)*180/Math.PI,H=6.2832;
const SEG=P.walls.filter(w=>!w.y0).map(w=>[...w.a,...w.b]);
const wallAt=(x,z)=>{let m=99;for(const[a,b,c,d]of SEG){const ex=c-a,ez=d-b,t=clamp(((x-a)*ex+(z-b)*ez)/(ex*ex+ez*ez));m=Math.min(m,Math.hypot(x-a-ex*t,z-b-ez*t))}return m};
const kerb=z=>-.39+.11*(-z-2.74);
export default async function(R,step){
 await step(.04);const N=['plate','sky','figures','cut','f1','f2','red','cob','pav'],I={};let k=0;await Promise.all(N.map(async n=>{I[n]=await load(`caillebotte_${n}.webp`);await step(.05+.4*++k/N.length)}));
 const w=new Stage(R,{fov:FOV,ratio:1000/P.H,shift:SH,eye:P.E,haze:[.73,.775,.77],pave:'float pave(vec2 p){float d=-p.y,k=-.39+.11*(d-2.74);return step(k,p.x)*step(d,6.9);}'}),rnd=RNG(1877),U=w.U;
 w.textures({plate:I.plate,sky:I.sky,atlas:I.figures,cut:I.cut});w.dome();w.ground(I.cob,I.pav);
 // ---- houses
 const Q={f1:[],f2:[],red:[],flat:[]},add=(a,b,y0,y1,t,u,c)=>{const L=Math.hypot(b[0]-a[0],b[1]-a[1]),[tw,th]=P.tex[t]||[1,1],n=Math.max(1,Math.ceil(L/12));Q[t==='far'?'flat':t].push({p:[[a[0],y0,a[1]],[b[0],y0,b[1]],[b[0],y1,b[1]],[a[0],y1,a[1]]],uv:(v=>[[u/tw,y0/v],[(u+L)/tw,y0/v],[(u+L)/tw,y1/v],[u/tw,y1/v]])(t==='f1'&&y1>th?y1:th),c:t==='far'?[.66,.71,.72]:c})};
 const box=(c,ux,uz,l,dp,y0,y1,col)=>{const p=(i,j)=>[c[0]+ux*i*l+uz*-j*dp,c[1]+uz*i*l+ux*j*dp],K=[p(-1,1),p(1,1),p(1,-1),p(-1,-1)];for(let i=0;i<4;i++){const a=K[i],b=K[(i+1)%4],s=[1,.82,.7,.9][i];Q.flat.push({p:[[a[0],y0,a[1]],[b[0],y0,b[1]],[b[0],y1,b[1]],[a[0],y1,a[1]]],c:col.map(v=>v*s)})}Q.flat.push({p:K.map(a=>[a[0],y1,a[1]]),c:col.map(v=>v*1.06)})};
 for(const q of P.walls){const{a,b}=q,L=Math.hypot(b[0]-a[0],b[1]-a[1]),ux=(b[0]-a[0])/L,uz=(b[1]-a[1])/L,nx=-uz,nz=ux;add(a,b,q.y0,q.h,q.t,q.u,q.c);if(q.t==='far'||q.t==='red')continue;
  const at=(s,o)=>[a[0]+ux*s+nx*o,a[1]+uz*s+nz*o];
  // cornice, balconies: thin slabs that catch the light
  for(const[y,o,h]of q.t==='f1'?[[q.h-.35,.3,.35],[22.7,.55,.2],[9.95,.6,.2]]:[[q.h-.3,.3,.3],[8.1,.4,.22]])if(y<q.h&&y>q.y0){const p=at(0,o),r=at(L,o),i=at(0,0),e=at(L,0);Q.flat.push({p:[[p[0],y,p[1]],[r[0],y,r[1]],[r[0],y+h,r[1]],[p[0],y+h,p[1]]],c:[.66,.63,.56]},{p:[[i[0],y,i[1]],[e[0],y,e[1]],[r[0],y,r[1]],[p[0],y,p[1]]],c:[.43,.41,.43]},{p:[[p[0],y+h,p[1]],[r[0],y+h,r[1]],[e[0],y+h,e[1]],[i[0],y+h,i[1]]],c:[.7,.7,.66]})}
  if(!q.roof){if(q.t==='f2'){const m=at(L/2,-1.2);box(m,ux,uz,2.35,.7,q.h,q.h+3.3,[.49,.39,.37])}continue}
  const r0=at(0,0),r1=at(L,0),t0=at(1.2,-1.7),t1=at(L-1.2,-1.7),zc=[.55,.65,.7],hh=q.h+2.5;Q.flat.push({p:[[r0[0],q.h,r0[1]],[r1[0],q.h,r1[1]],[t1[0],hh,t1[1]],[t0[0],hh,t0[1]]],c:zc,s:[.92,.92,1.06,1.06]});const u0=at(1.2,-9),u1=at(L-1.2,-9);Q.flat.push({p:[[t0[0],hh,t0[1]],[t1[0],hh,t1[1]],[u1[0],hh+1,u1[1]],[u0[0],hh+1,u0[1]]],c:zc.map(v=>v*1.08)});
  for(let s=3;s<L-2;s+=3.05)box(at(s,-.7),ux,uz,.55,.5,q.h+.2,q.h+1.9,[.6,.67,.7]);
  for(let s=4+rnd()*2;s<L-3;s+=5.6+rnd()*2.4){const h=1.5+rnd()*1.3,c=at(s,-3);box(c,ux,uz,.9+rnd()*.7,.45,hh-.5,hh+h,[.5+rnd()*.06,.41,.39]);for(let i=-1;i<2;i++)box([c[0]+ux*i*.55,c[1]+uz*i*.55],ux,uz,.12,.12,hh+h,hh+h+.45,[.62,.5,.44])}}
 await step(.6);
 const white=new Uint8Array(64*64*4);for(let i=0;i<64*64;i++){const v=236+rnd()*19;white.set([v,v,v,255],i*4)}const cv=document.createElement('canvas');cv.width=cv.height=64;cv.getContext('2d').putImageData(new ImageData(new Uint8ClampedArray(white.buffer),64,64),0,0);
 w.quads(Q.f1,I.f1);w.quads(Q.f2,I.f2);w.quads(Q.red,I.red);w.quads(Q.flat,cv);await step(.7);
 // ---- everybody at the place where Caillebotte put them
 const F=P.figs,put=(n,o)=>w.put(F[n],P,o),blocks=[],blk=(x,z,r)=>{const b=[x,z,r];blocks.push(b);return b},wrap=(v,a,b)=>v>b?a+(v-b):v<a?b-(a-v):v;
 const L1=put('lamp');blk(L1.x,L1.z,.2);const ct=put('cart');blk(ct.x,ct.z,1);const co=put('coach');blk(co.x,co.z,1.8);await step(.76);
 // walking sideways through the picture. dir 1: to the right
 const side=(v,a,b)=>(m,dt)=>{const s=v*dt*m.flip;m.x=wrap(m.x+s,a,b);m.step+=Math.abs(s)},along=(v,a,b)=>(m,dt)=>{m.z=wrap(m.z-v*dt,a,b);m.step+=v*dt};
 const wk=put('walker',{move:side(.95,-31,15)}),pr=put('pair',{move:side(.88,-32,15)});wk.b=blk(wk.x,wk.z,.35);pr.b=blk(pr.x,pr.z,.4);
 // far away they are small and hardly painted. As soon as you leave the painter's spot, better painted people take over their walk
 const small=[],lod=(n,m,stand)=>{const a=put(n,{move:m}),b=stand.map(([k,dx=0,f=1])=>{const o=put(k,{x:a.x0+dx,z:a.z0+(k==='umbrella'||k==='rightumb'?.08:0),flip:f,hidden:true});o.dx=dx;o.led=1;return o});small.push({a,b,near:false})};
 lod('couple',along(.7,-52,-9),[['rightman',-.25],['rightumb',-.25],['woman',.42]]);lod('runner',side(1.1,-31,14),[['walker']]);lod('group',side(.8,-34,10),[['pair',-.4],['walker',.9]]);lod('veil',side(.7,-34,10),[['walker']]);lod('far',side(.85,-34,8),[['walker']]);lod('ladies',along(.65,-56,-12),[['woman',-.35],['rightman',.45],['rightumb',.45]]);put('ladder',{move:side(-.8,-20,17)});await step(.84);
 // the couple waits until you leave the painter's spot; then they walk past you, down the street, and come back over the crossing
 const man=put('man'),wom=put('woman'),um=put('umbrella'),rm=put('rightman'),ru=put('rightumb');for(const m of[man,wom,um,rm,ru])m.led=1;man.b=blk(man.x,man.z,.36);wom.b=blk(wom.x,wom.z,.38);rm.b=blk(rm.x,rm.z,.34);
 let go=0,go2=0,sp=0;const lane=(m,s)=>{m.z=m.z0+s;m.x=m.x0-.085*s};w.o.reset=()=>{go=go2=sp=0};
 w.o.move=(t,dt,c)=>{const away=Math.hypot(c.x,c.z)>1.1;for(const s of small){const n=Math.hypot(c.x,c.z)>4;if(n!==s.near){s.near=n;s.a.e.visible=!n;s.b.forEach(b=>b.e.visible=n)}for(const b of s.b){b.x=s.a.x+b.dx;b.z=s.a.z+(b.z0-s.a.z0);b.step=s.a.step}}if(away||go||go2)sp=Math.min(1,sp+dt*.8);
  // they stop for somebody in their way
  const near=m=>{const dx=c.x-m.x,dz=c.z-m.z;return dz>-.1&&dz<1.25&&Math.abs(dx)<.62},near2=dx=>{const x=c.x-rm.x,z=c.z-rm.z;return z<.1&&z>-1.2&&Math.abs(x)<.6};
  if(sp&&!near(man)&&!near(wom)){go+=.72*sp*dt;if(go>40)go-=84}if(sp&&!near2()){go2-=.86*sp*dt;if(go2<-50)go2+=86}
  const st=Math.abs(go)*1;for(const m of[man,wom,um]){lane(m,go);m.step=sp?st:0}for(const m of[rm,ru]){lane(m,go2);m.step=Math.abs(go2)}
  const br=.006*Math.sin(t*1.3);um.y=br;ru.y=-br;um.turn=.02*Math.sin(t*.5);for(const m of[man,wom,rm,wk,pr])if(m.b){m.b[0]=m.x;m.b[1]=m.z}};
 // ---- more people, where the painting stops. The same figures, smaller streets
 const more=[['walker',-17,-19,-1,.9,[-40,16]],['pair',9,-13,-1,.8,[-20,24]],['walker',14,-24,1,1,[-30,24]],['pair',-24,-30,1,.75,[-33,18]],['two',-12,-12,0,.6,[-50,30]],['away',-17,8,0,.65,[-50,40]],['away',-6,14,0,.6,[-50,42]],['walker',-20,4,1,.95,[-33,-4.6]],['pair',-9,9,-1,.8,[-33,-4.6]],['walker',-26,17,1,.9,[-34,-5]],['toward',-3.4,24,0,-.7,[-44,44]],['toward',-21,-24,0,-.66,[-48,44]],['pair',-15,26,1,.8,[-34,-5]],['two',-24,-8,0,.55,[-50,40]],['pair',26,-33,-1,.8,[-30,20]],['walker',-12,38,-1,.9,[-32,-5]],['walker',-33,-38,1,.7,[-34,14]]];
 for(const[n,x,z,f,v,[a,b]]of more){if(f)put(n,{x,z,flip:f,size:.96+rnd()*.07,step:rnd()*3,move:side(v,a,b)});else for(const[k,dx]of{away:[['rightman',0],['rightumb',0]],two:[['rightman',-.25],['rightumb',-.25],['woman',.45]],toward:[['man',0],['umbrella',.12],['woman',.55]]}[n])put(k,{x:x+dx,z:z+(k.includes('umb')?.08:0),turn:n!=='toward'&&k==='woman'?Math.PI:0,step:1,move:along(v,a,b)})}
 // lamps along the street, and carriages at the kerb
 for(const[x,z]of[[-13,-2],[-13.5,16],[-14,34],[-22,-26],[13,-27],[-1.6,13],[-3.4,29]]){put('lamp',{x,z,turn:rnd()*3});blk(x,z,.2)}for(const[x,z,f]of[[-19,12,1],[-27,-16,-1],[25,-31,-1]]){put('cart',{x,z,flip:f});blk(x,z,1)}
 await step(.93);w.rain(1500);await step(1);
 return{world:w,ground:()=>0,start:{x:0,z:0,yaw:0,pitch:0,eye:P.E},eye:P.E,fov:FOV,shift:SH,mark:1,far:1600,radius:47,blocks,speed:1.7,name:'caillebotte',free:(x,z)=>wallAt(x,z)>.45}}
