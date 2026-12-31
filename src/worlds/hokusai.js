// Under the Wave off Kanagawa, or The Great Wave (about 1831). Metres. The maker looks towards -z; the horizon goes through the foot of Fuji.
// Written again after his other seas: every wave is a body with foam that ends in claws. Ways tried and what they gave: LESSONS.md
import{RNG,clamp,mix,smooth,noise}from'../util.js';import{Print,THREE,COMMON,tex}from'../print.js';import{load}from'../stage.js';import{shape,Sea,INK}from'../waves.js';import{Body,boat,put,rower,C}from'../inkbody.js';
const O=globalThis.__opt||{},F=720,HZ=488,H=671.6141,E=1.65,FOV=2*Math.atan(H/2/F)*180/Math.PI,SH=1-2*HZ/H;
// a point of the print (0..1000) at a distance
const at=(x,y,d)=>[(x-500)/F*d,E+(HZ-y)/F*d,-d];
const sea=(x,z)=>{const d=Math.hypot(x,z),k=smooth(2,12,d);return k*(-.10+.42*Math.sin(x*.21+z*.05+.6)*Math.cos(z*.10+.4)+.34*Math.sin(x*.09-z*.13+2)+.14*Math.sin(x*.33-z*.21))-1.25*Math.exp(-(((x-1.5)/6)**2+((z+13)/4.5)**2))-.75*Math.exp(-(((x+5)/4.5)**2+((z+6.5)/3)**2))};
const heave=(x,z,U)=>U.uRun.value*U.uLive.value*smooth(2.5,9,Math.hypot(x,z))*(.17*Math.sin(x*.22-z*.13-U.uTime.value*.75)+.1*Math.sin(x*.13+z*.31+U.uTime.value*.53)+.07*Math.sin(x*.5+U.uTime.value*1.1));
const HV=/*glsl*/`float heave(vec2 p){float q=smoothstep(2.5,9.,length(p-uSp.xz));return uRun*uLive*q*(.17*sin(p.x*.22-p.y*.13-uTime*.75)+.1*sin(p.x*.13+p.y*.31+uTime*.53)+.07*sin(p.x*.5+uTime*1.1));}`;
const SEA_V=/*glsl*/`${COMMON}${HV}out vec3 vP,vN,vO;void main(){vec3 p=position;vO=p;p.y+=heave(p.xz);vP=p;vN=normal;gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`;
const SEA_F=/*glsl*/`${COMMON}${INK}in vec3 vP,vN,vO;out vec4 o;void main(){vec3 s=spot(vP),n=normalize(vN),v=normalize(vP-cameraPosition);float d=distance(vP,cameraPosition);float far=smoothstep(30.,130.,d);
 vec2 q=vec2(vO.x+.35*vO.z,vO.z-.12*vO.x);q.x-=uTime*.12*uRun;q.y+=.8*sin(vO.x*.21+vO.z*.05)+.5*sin(vO.x*.5+1.);vec3 c=stroke(q*mix(vec2(.75,2.0),vec2(.28),far),mix(.025+.05*clamp(vO.y,-1.,1.2),-.05,far));
 float nv=abs(dot(n,v)),lw=fwidth(nv);c=mix(c,NAVY,smoothstep(lw*1.7,lw*.8,nv)*step(lw,.2)*(1.-far*.7));c=mix(c,NAVY,smoothstep(300.,900.,d)*.8);o=vec4(paper(grow(c,s),vP.xz*.4),1.);}`;
const DV=/*glsl*/`${COMMON}out vec3 vP;void main(){vP=position;gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);}`;
const SKY_F=/*glsl*/`${COMMON}in vec3 vP;out vec4 o;uniform sampler2D uSky;void main(){vec3 s=spot(vP);vec3 r=normalize(vP-uSp);float a=atan(r.x,-r.z);
 float el=asin(clamp(r.y,-1.,1.));vec2 dir=r.xz/max(.25,length(r.xz))*2.2;float n=vn(dir*1.3+vec2(el*2.6,3.))*.6+vn(dir*3.1+vec2(7.,el*6.))*.28+vn(dir*8.+el*17.)*.12;
 vec3 own=mix(vec3(.553,.545,.514),vec3(.925,.890,.835),smoothstep(-.01,.17,el+.02*(vn(vec2(a*9.,el*40.))-.5)));own=mix(own,vec3(.922,.842,.680),smoothstep(-.012,.012,el-.30-.34*(n-.5))*.95);own=mix(own,vec3(.965,.930,.865),smoothstep(-.02,.02,n-.60)*smoothstep(.25,.4,el));own=mix(own,own*vec3(.97,.95,.90),smoothstep(.7,1.4,el));own*=1.+.035*(vn(r.xy*vec2(330.,60.)+r.z*90.)+vn(r.zy*vec2(290.,410.))-1.)*.8;float in_=inside(s),e=min(min(s.x,1.-s.x),1.-s.y),fr=smoothstep(0.,.2,e);
 o=vec4(grow(mix(own,texture(uSky,s.xy).rgb,in_*fr),s),1.);}`;
// the print itself, at the entrance: it lies over everything and comes loose in the grain of the wood
const OV=/*glsl*/`${COMMON}out vec2 vS;void main(){vS=position.xy*.5+.5;gl_Position=vec4((position.xy)*vec2(uCamS.y*uRes.y/uRes.x,1.)*uOpen,-1.,1.);}`.replace('void main','uniform float uOpen;void main');
const OF=/*glsl*/`${COMMON}in vec2 vS;out vec4 o;uniform sampler2D uPrint;void main(){float n=.62*vn(vS*vec2(9.,34.))+.38*vn(vS*vec2(60.,190.)),t=uRun*1.25-.12,a=1.-smoothstep(n-.06,n+.06,t);if(a<.02||uRun>.995)discard;o=vec4(texture(uPrint,vS).rgb,a);}`;
const FUJI_F=/*glsl*/`${COMMON}${INK}in vec3 vP;out vec4 o;void main(){vec3 s=spot(vP);float x=(vP.x-uFx.x)/uFx.y,y=(vP.y-uFx.z)/uFx.w; // x from the middle, y 0 foot .. 1 top
 float ax=abs(x),t=1.-y,edge=.06+.86*pow(max(t,0.),1.0)+.40*pow(max(t,0.),2.4)+.012*(vn(vec2(y*30.,step(0.,x)*9.))-.5);if(y>1.-.05*step(ax,.06)*(.5+.5*sin(x*110.))||ax>edge)discard;
 float j=.42+.26*(vn(vec2(x*13.,2.))-.5)+.20*(vn(vec2(x*41.,7.))-.5)-.10*ax;vec3 c=y>j?WHITE:NAVY;float r=vn(vec2(x*34.+y*4.*sign(x),y*5.));float q=fwidth(r)+.01;if(y>j&&y<j+.22)c=mix(c,NAVY,smoothstep(.76-q,.76+q,r)*.8);if(y<j)c=mix(c,BLUE,smoothstep(.72-q,.72+q,r));
 float e=fwidth(ax)*1.6;if(ax>edge-e)c=NAVY;o=vec4(paper(grow(c,s),vP.xy*.02),1.);}`.replace('in vec3 vP;','in vec3 vP;uniform vec4 uFx;');

// ---- foam: > 0 where there is foam. s along the crest, u over the wave (crest .29, lip .5, trough 1)
const wob=(x,s)=>noise(x*1.0,s)*.62+noise(x*2.3,s+9)*.38;
const great=(s,u,S)=>{const far=smooth(.44,.62,s),lip=mix(.415,.545,far)+.055*wob(S*.55,1);let f=lip-u;
 // the tongues that fall over the hollow, more of them where the wave is lower
 const b=.60+.07*wob(S*.22,4),w=mix(.075,.03,far)*(.75+1.0*Math.max(-.6,wob(S*.62,7)))*(1-smooth(.80,.92,s));if(w>.02)f=Math.max(f,w-Math.abs(u-b));
 const b2=.79+.05*wob(S*.3,14),w2=.07*(1-smooth(.12,.36,s))*(.7+wob(S*.7,17));if(w2>.02)f=Math.max(f,w2-Math.abs(u-b2));return Math.min(f,u-(.13+.05*wob(S*.4,40)))};
const cap=(lo,am,sc=.6,sd=1)=>(s,u,S)=>Math.min(lo+am*wob(S*sc,sd)-u,u-.16-.04*wob(S*.5,sd+3));
const V3=(x,y,z)=>new THREE.Vector3(x,y,z),mat=(x,y,z,ry=0,s=1,rx=0,rz=0,mir=1)=>new THREE.Matrix4().compose(V3(x,y,z),new THREE.Quaternion().setFromEuler(new THREE.Euler(rx,ry,rz,'YZX')),V3(s*mir,s,s));
// put a boat with its stern at a and its bow at b
const between=(a,b,s,roll=0)=>{const A=V3(...a),B=V3(...b),x=B.clone().sub(A).normalize(),z=V3(0,1,0).cross(x).negate().normalize(),y=z.clone().cross(x);if(y.y<0){y.negate();z.negate()}const m=new THREE.Matrix4().makeBasis(x,y,x.clone().cross(y)).multiply(new THREE.Matrix4().makeRotationX(roll)).scale(V3(s,s,s));return m.setPosition(A.add(B).multiplyScalar(.5))};

// ---- the sea all around, after his other prints
async function around(w,S,U,rnd){
 // Fuji at Sea (about 1834), behind the maker: seen from its back, with the fine lines of the pull; the foam comes loose and flies off as plovers
 const K=shape({k:[[-19,20,40,.3,.4,-.4],[-13,23,38,4,.7,-.3],[-7,26.5,34,8,.95,-.2],[-1,30,30,12.5,1.05,-.1],[3,34,26,13.5,1.05,-.1],[4,38,20,9,.9,-.2],[1,43,12,4,.6,-.3],[-3,47,5,.3,.4,-.4]],foam:(s,u,S)=>Math.max(Math.min(.60+.05*wob(S*.5,51)-u,u-(.21+.06*wob(S*.42,52))),(.05+.05*wob(S*.6,54))-Math.abs(u-.72)),step:.34,nu:78,seed:23,lump:.4});
 S.add(K,{size:1,space:.68,seed:15,style:2,lean:.05,face:[.52,1],low:1,big:[[.42,.75,.46,.54,44,1.35,1.0]]});
 // the feminine wave of Obuse (1845): a sea that closes into a ring. You can walk in where it is open
 {const k=[],cx=-36,cz=12,r=8.6;for(let i=0;i<=16;i++){const f=i/16,a=.75+f*5.0,e=Math.min(1,Math.sin(f*Math.PI)*2.3);k.push([cx+Math.cos(a)*r*(1+.05*Math.sin(f*9)),cz+Math.sin(a)*r,(a+Math.PI)*180/Math.PI,.3+e*(5.6+2.6*f),.45+.6*e,-.3])}
  const W=shape({k,foam:(s,u,S)=>Math.max(Math.min(.555+.05*wob(S*.55,61)-u,u-(.15+.05*wob(S*.4,62))),(.07*smooth(.75,.2,s)+.05)*(.8+wob(S*.5,64))-Math.abs(u-.76-.05*wob(S*.3,65))),step:.32,nu:70,seed:31,lump:.3});S.add(W,{size:.85,space:.68,seed:19,lean:.03,drops:1500,dsize:.75,low:1,big:[[.2,.85,.47,.53,36,1.05,.9]]})}
 // a wave like a cliff, with a boat that slides down (Oshiokuri, about 1805)
 const D=shape({k:[[-40,-51,100,.3,.3,-.4],[-34,-54,100,4,.4,-.3],[-27,-57,96,9,.5,-.2],[-20,-59,92,11,.6,-.2],[-13,-61,86,6,.5,-.3],[-7,-62,80,.3,.3,-.4]],foam:cap(.45,.07,.45,71),step:.4,nu:56,seed:41});S.add(D,{size:.95,space:.8,seed:21,lean:.03,low:1,drops:500});
 const B=boat({col:C.wood,seed:9});{const a=D.at(.55,.36).p,b=D.at(.47,.74).p,l=Math.hypot(a[0]-b[0],a[1]-b[1],a[2]-b[2]),c=[0,1,2].map(i=>(a[i]+b[i])/2+(i===1?-.3:0)),h=[0,1,2].map(i=>(b[i]-a[i])/l*5.7);put(w,B,between(c.map((v,i)=>v-h[i]),c.map((v,i)=>v+h[i]),.95,0),[.03,.02,1])}
 // swells nearby and far away: two shapes, turned and scaled
 const A1=shape({k:[[-9,1,85,.2,.2,-.4],[-6,.4,86,1.6,.4,-.3],[-2.5,0,90,3.2,.65,-.2],[1,-.2,92,3.8,.7,-.2],[4.5,.3,97,2.4,.5,-.3],[8.5,1.2,102,.2,.2,-.4]],foam:cap(.50,.08,.6,81),step:.36,nu:44,seed:51,lump:.2}),A2=shape({k:[[-13,2,80,.2,.1,-.4],[-8,1,84,1.5,.15,-.3],[-2,0,90,2.8,.25,-.2],[4,.2,95,2.2,.2,-.2],[11,1.6,100,.2,.1,-.4]],foam:cap(.40,.05,.5,91),step:.45,nu:36,seed:61,lump:.15});
 S.add(A1,{size:.62,space:.85,seed:23,low:1,lean:.04,drops:180,dsize:.7,place:[[16,12,-.9,1.1],[-17,-2,.5,1],[22,34,-2.4,1.35],[-28,36,2.6,1.4],[44,-4,-1.3,1.3],[-52,-14,1.1,1.5],[10,58,3.0,1.6],[-46,44,2.3,1.6]].map(([x,z,r,s],i)=>({m:mat(x,-.25*s,z,r,s),ph:i*1.7}))});
 S.add(A2,{size:.5,space:.8,seed:25,style:1,dense:.05,low:1,lean:.02,face:[.4,1],place:[[-10,10,2.7,.9],[13,24,2.9,1],[29,22,-2,1.1],[-24,22,1.9,1.1],[46,24,-1.8,1.5],[-56,16,1.6,1.6],[30,50,-2.6,1.6],[-20,58,2.9,1.7]].map(([x,z,r,s],i)=>({m:mat(x,-.2*s,z,r,s),ph:i*2.3}))});
 {const far=[];for(let i=0;i<30;i++){const a=.42+i/30*(Math.PI*2-.66),d=78+rnd()*85+(i%3)*22,s=2.2+rnd()*2.6;far.push({m:mat(Math.sin(a)*d,-.5*s,-Math.cos(a)*d,-a+(rnd()-.5)*1.5,s),ph:i})}S.add(A1,{claws:false,lean:.03,solid:false,place:far.filter((_,i)=>i%2)});S.add(A2,{claws:false,style:2,lean:.02,solid:false,face:[.3,1],place:far.filter((_,i)=>!(i%2))})}
 rock(w);ship(w);birds(w,K,U)}
// Kajikazawa (about 1831): a man on a rock that hangs over the water, with his lines, and a boy with the basket
function rock(w){const b=new Body(),r=RNG(8),rows=[];const N=72,M=48;for(let j=0;j<=N;j++){const t=j/N,q=[];const cx=mix(0,6.4,Math.pow(t,1.7)),cy=mix(-1.2,5.4,Math.pow(t,.72))-(t>.8?(t-.8)*2.2:0),rx=mix(5.0,.35,Math.pow(t,.8)),rz=mix(4.4,.5,Math.pow(t,.9));for(let i=0;i<M;i++){const a=i/M*Math.PI*2,n=1+.22*noise(Math.cos(a)*1.6+t*4,Math.sin(a)*1.6,t*3)+.10*noise(Math.cos(a)*4,Math.sin(a)*4,t*9);q.push([cx+Math.cos(a)*rx*n*(1-.35*t),cy+(Math.cos(a)>0?0:.25)*Math.cos(a)*-rx*.5*(1-t),Math.sin(a)*rz*n+cx*.02])}rows.push(q)}
 b.grid(rows,C.rock2,true);
 // hatching along the stone
 for(let i=0;i<70;i++){const k=Math.floor(r()*M),j0=Math.floor(r()*(N-21)),n=8+Math.floor(r()*12),P=[];for(let j=0;j<=n;j++){const q=rows[j0+j][k],c=rows[j0+j].reduce((s,v)=>[s[0]+v[0]/M,s[1]+v[1]/M,s[2]+v[2]/M],[0,0,0]);P.push([0,1,2].map(a=>q[a]+(q[a]-c[a])*.02+(a===1?0:.0)))}b.tube(P,t=>.045*(1-Math.abs(t*2-1)*.8),C.line,0,4)}
 const top=[5.2,4.55,0];// the fisherman, bent backwards against the pull
 const T=(x,y,z)=>[top[0]+x,top[1]+y,top[2]+z];for(const s of[-1,1])b.tube([T(-.1+.16*s,0,s*.2),T(-.12+.10*s,.45,s*.17),T(-.08,.85,s*.10)],.10,C.skin,1,6);b.tube([T(-.08,.72,0),T(-.14,1.0,0),T(-.02,1.38,0),T(.05,1.5,0)],t=>.25-.07*t,C.blue,1,8);b.tube([T(-.09,.98,0),T(-.1,.66,0)],t=>.27+.12*t,C.straw,1,9);b.ball(T(.14,1.70,0),[.15,.17,.14],(u,v,p)=>p[1]>top[1]+1.74||p[0]<top[0]+.06?C.hair:C.skin,1,8);for(const s of[-1,1])b.tube([T(.02,1.38,.2*s),T(.32,1.22,.18*s),T(.62,1.28,.04*s)],.06,C.blue,1,5);
 for(let i=0;i<6;i++){const e=[13.2+i*.55,-.2,-4.2+i*1.7],a=T(.62,1.28,0);b.tube([...Array(9)].map((_,j)=>{const t=j/8;return[mix(a[0],e[0],t),mix(a[1],e[1],t)-Math.sin(t*Math.PI)*.5,mix(a[2],e[2],t)]}),.006,C.line,0,3)}
 rower(b,[3.1,4.35,.5],1,0,.35);b.tube([[2.5,3.55,-.9],[2.5,3.98,-.9]],t=>.30-.05*Math.sin(t*3),C.straw,1,9);
 put(w,b.geometry(),mat(33,-.1,12,2.5),[0,0,0])}
// a ship with a sail, far out (Honmoku, about 1803)
function ship(w){const h=boat({col:C.dark,rowers:0,seed:12}),M=mat(42,.6,42,2.2,1.5,0,.05);put(w,h,M.clone().multiply(new THREE.Matrix4().makeScale(1,1.15,2.1)),[.03,.03,1],[42,.6,42]);const b=new Body();b.tube([[0,.4,0],[-.2,9.6,0]],.13,C.wood,1,7);const rows=[];for(let j=0;j<=10;j++)rows.push([...Array(15)].map((_,i)=>{const z=i/14*2-1,t=j/10;return[.35+1.5*Math.sin(t*Math.PI*.8+.3)*(1-z*z*.55),9.0-6.6*t,z*(3.1-.25*t)]}));b.grid(rows,[.85,.81,.71]);for(let i=1;i<14;i+=2)b.tube(rows.map(q=>[q[i][0]+.03,q[i][1],q[i][2]]),.022,C.line,0,4);b.tube([[.3,9.1,-3.3],[.3,9.1,3.3]],.10,C.wood,1,6);for(const z of[-1,1])b.tube([[.2,9,z*3],[-5,1.8,z*1.2]],.018,C.line,0,3);put(w,b.geometry(),M,[.03,.03,1],[42,.6,42])}
// plovers: at the claws they are still foam, then they open their wings
function birds(w,K,U){const b=new Body();b.tube([[-.20,0,0],[-.05,.01,0],[.12,.015,0],[.2,.02,0]],t=>.075*Math.sin(Math.PI*(.12+.8*t))+.01,C.white,1,6);b.ball([.22,.045,0],[.058,.052,.05],(u,v,p)=>p[1]>.065?C.navy:C.white,1,6);b.tube([[.26,.04,0],[.33,.025,0]],t=>.016*(1-t)+.002,C.line,0,4);
 for(const s of[-1,1])b.grid([0,.25,.5,.75,1].map(t=>[[.09-.10*t*t+.03,.03,s*(.03+.42*t)],[-.02-.13*t*t,.045,s*(.03+.42*t)],[-.10-.10*t*t*(1-.3*t),.03,s*(.03+.40*t)]]),(t,u)=>t>.95?C.blue:C.white,false,1);
 const g0=b.geometry(),g=new THREE.InstancedBufferGeometry();for(const n of['position','normal','aC','aH'])g.setAttribute(n,g0.attributes[n]);g.setIndex(g0.index);const r=RNG(12),n=90,I=[],Q=[];for(let i=0;i<n;i++){const q=K.at(.38+.4*r(),.47+.06*r()).p;I.push(...q,r());Q.push(r(),r(),r(),r())}g.setAttribute('iA',new THREE.InstancedBufferAttribute(new Float32Array(I),4));g.setAttribute('iB',new THREE.InstancedBufferAttribute(new Float32Array(Q),4));g.instanceCount=n;
 const vs=COMMON+`in vec3 aC;in float aH;in vec4 iA,iB;out vec3 vC,vP;
 vec3 path(float t){float a=t*6.2832*1.12-.4,R=20.+7.*iB.x;vec3 c=vec3(10.+R*sin(a)*1.05,12.+5.*iB.y+3.*sin(a*2.+iB.z*6.),26.-R*.75*cos(a)+6.*iB.z);vec3 s=iA.xyz+vec3(3.*t*10.,1.6*t*10.,0.);return mix(iA.xyz,mix(s,c,smoothstep(.0,.22,t)),smoothstep(0.,.05,t));}
 void main(){float t=fract(uTime*.022*(.6+.4*uLive)+iA.w),e=smoothstep(.0,.035,t)*smoothstep(1.,.97,t);vec3 p0=path(t),p1=path(min(t+.004,1.));vec3 f=normalize(p1-p0+vec3(1e-4)),x=normalize(cross(vec3(0,1,0),f)),y=cross(f,x);float w=sin(uTime*(9.+3.*iB.w)+iB.x*20.)*(.35+.65*step(.4,fract(uTime*.31+iB.y)));vec3 q=position;q.y+=abs(q.z)*w*.85*e;q.z*=mix(.25,1.-.18*abs(w),e);q*=(1.15+.5*iB.w)*mix(.5,1.,e);vec3 p=p0+f*q.x+y*q.y+x*q.z;vC=aC;
#ifdef HULL
 vec3 n=f*normal.x+y*normal.y+x*normal.z;p+=n*(distance(cameraPosition,p)*uCamS.x*2./900.*1.1+.004)*aH;
#endif
 vP=p;gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`,fs=COMMON+`in vec3 vC,vP;out vec4 o;void main(){vec3 c=vC;
#ifdef HULL
 c=vec3(.129,.247,.378);
#endif
 o=vec4(grow(c,spot(vP)),1.);}`;w.mesh(g,w.mat(vs,fs,{}));w.mesh(g,w.mat(vs,fs,{},{side:THREE.BackSide,defines:{HULL:1}}))}

export default async function(R,step){await step(.04);const NM=['print','sky','foam'],I={};let k=0;await Promise.all(NM.map(async n=>{I[n]=await load(`hokusai_${n}.webp`);await step(.04+.2*++k/NM.length)}));
 const w=new Print(R,{fov:FOV,ratio:1000/H,shift:SH,eye:E}),rnd=RNG(1831),U=w.U,X={uFoam:{value:tex(I.foam,true)}};
 w.mesh(new THREE.SphereGeometry(1500,64,32),w.mat(DV,SKY_F,{uSky:{value:tex(I.sky)}})).renderOrder=-2;
 {const d=900,p=at(635,433,d),q=at(635,499,d);const g=new THREE.PlaneGeometry(300,120);g.translate(p[0],q[1]+55,-d);w.mesh(g,w.mat(DV,FUJI_F,{uFx:{value:new THREE.Vector4(p[0],(p[1]-q[1])*1.02,q[1],p[1]-q[1])}})).renderOrder=-1}
 {const ax=[];for(let v=-1300;v<1300;){ax.push(v);const a=Math.abs(v);v+=a<34?.6:Math.min(90,.6+(a-34)*.09)}ax.push(1300);const n=ax.length,pos=new Float32Array(n*n*3),ix=[];for(let j=0;j<n;j++)for(let i=0;i<n;i++){pos.set([ax[i],sea(ax[i],ax[j]),ax[j]],(j*n+i)*3);if(i<n-1&&j<n-1){const a=j*n+i;ix.push(a,a+n,a+1,a+1,a+n,a+n+1)}}const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(pos,3));g.setIndex(ix);g.computeVertexNormals();w.mesh(g,w.mat(SEA_V,SEA_F,X))}
 await step(.3);
 const S=new Sea(w,X);
 // ---- the great wave. From near left to its top, and away behind it
 const G=shape({k:O.g||[[-14.4,-12,62,.3,.4,-.4],[-12.6,-14,60,3.2,.45,-.3],[-11.3,-16.6,56,5.8,.5,-.2],[-10.4,-19.4,48,8.9,.6,-.1],[-9.0,-22.6,38,12.6,.8,0],[-7.0,-25.8,30,16.3,1,.1],[-6.4,-28.4,22,14.2,1,0],[-7.8,-31.4,14,8.8,.85,-.1],[-9.8,-34.6,8,4.2,.6,-.2],[-11.6,-37.6,5,.3,.5,-.4]],foam:great,back:.7,step:.3,nu:84,seed:3,lump:.42});
 S.add(G,{size:1,space:.6,seed:5,lean:.05,drops:2300,dsize:.78,big:[[.50,.80,.465,.535,56,1.35,1.0],[.55,.78,.40,.47,22,1.15,1.0],[.2,.5,.37,.43,30,1.1,.7]]});await step(.5);
 // ---- the small wave in front, that looks like Fuji
 const P1=shape({k:O.p||[[-14,-8.6,60,.2,.4,-.4],[-11.2,-10.2,64,1.9,.5,-.3],[-8.2,-12.2,68,2.3,.45,-.3],[-5.4,-14.6,74,2.9,.4,-.3],[-3.35,-16,76,4.5,.35,-.3],[-2.2,-16.6,76,3.6,.3,-.4],[-1.3,-17,76,2.5,.3,-.5],[.4,-17.4,76,1.5,.2,-.5],[3.2,-17.2,76,.2,.2,-.6]],foam:(s,u,S)=>mix(1.06,.84,smooth(.35,.62,s))+.16*wob(S*.5,3)-u,step:.2,nu:60,seed:8,lump:.22});
 S.add(P1,{size:.62,space:.5,seed:9,lean:.03,deep:11,fmax:.50,fill:.46,thin:.8,drops:420,dsize:.6});
 const P0=shape({k:[[-9.4,-5.4,62,.2,.6,-1],[-7.4,-6.4,68,1.2,.5,-1],[-5.6,-7.1,74,1.5,.55,-1],[-4,-7.7,78,1.3,.55,-1],[-2.7,-8.2,80,.8,.5,-1],[-1.4,-8.6,82,.15,.5,-1]],foam:(s,u,S)=>.40+.10*wob(S*1.1,33)-u,step:.12,nu:60,seed:9,lump:.1,smooth:.4});S.add(P0,{size:.36,space:.5,seed:10,lean:.03,deep:3,drops:420,dsize:.34});
 // ---- the long swell on the right that carries the boat
 const Rr=shape({k:O.r||[[-.5,-24,80,.3,0,-.3],[3.4,-25,82,1.0,.05,-.3],[7.2,-26,86,1.7,.1,-.2],[11.2,-27,94,3.7,.2,-.2],[15,-27,104,7.0,.3,-.2],[18.6,-26,112,10,.4,-.2],[23.5,-22,122,11,.45,-.2],[28,-17,134,8,.4,-.2],[31,-11,145,3.2,.3,-.3],[32,-6.5,150,.3,.2,-.4]],foam:cap(.57,.07,.5,21),step:.35,nu:60,seed:12});
 S.add(Rr,{size:.72,space:.7,seed:11,style:1,dense:.20,lean:.02,face:[.4,1],low:1});
 const Q1=shape({k:O.q||[[1.6,-8.6,80,.1,0,-.8],[3.4,-9.4,84,.6,.05,-.7],[5.3,-10.4,92,1.3,.1,-.5],[7.7,-11,102,2.9,.15,-.4],[10.4,-9.8,116,3.4,.2,-.4],[13,-6.8,134,2.6,.2,-.4],[15.4,-2.6,150,.2,.2,-.4]],foam:cap(.33,.03,.5,31),step:.3,nu:48,seed:14});
 S.add(Q1,{claws:false,style:1,dense:.19,lean:.02,face:[.32,1]});await step(.65);
 // ---- boats
 const B=boat({col:C.wood,seed:3}),B2=boat({col:C.pink,seed:5});
 const bt=O.b||{};put(w,B2,between(bt.a||[4.9,-1.0,-11.4],bt.b||[-1.75,-.75,-13.7],.68,.12),[.03,.02,1]);put(w,B,between(at(912,406,28.5),at(556,574,30),1.1,.1),[.025,.02,1]);put(w,B,between(at(262,540,15.6),at(44,425,14.6),.78,.1),[.03,.02,1]);
 // spray that falls from the claws, in front of the grey air
 {const n=260,g=new THREE.InstancedBufferGeometry(),p=[0,0,0],ix=[],a=new Float32Array(n*4);for(let i=0;i<12;i++){p.push(Math.cos(i*.5236),Math.sin(i*.5236),0);ix.push(0,i+1,(i+1)%12+1)}for(let i=0;i<n*4;i++)a[i]=rnd();const lp=new Float32Array(n*3);for(let i=0;i<n;i++)lp.set(G.at(.48+.34*rnd(),.47+.06*rnd()).p,i*3);g.setAttribute('position',new THREE.BufferAttribute(new Float32Array(p),3));g.setIndex(ix);g.setAttribute('iR',new THREE.InstancedBufferAttribute(a,4));g.setAttribute('iL',new THREE.InstancedBufferAttribute(lp,3));g.instanceCount=n;
  w.mesh(g,w.mat(COMMON+`in vec4 iR;in vec3 iL;void main(){float T=3.2+2.6*iR.x,t=fract(uTime/T+iR.y);vec3 q=iL+vec3(3.4,.9,2.0)*t*(.3+iR.w)-vec3(0.,(iL.y+.3)*t*t,0.);float r=mix(.035,.13,pow(iR.x,3.))*smoothstep(0.,.1,t)*smoothstep(1.,.9,t);float an=atan(position.y,position.x);vec3 R=vec3(viewMatrix[0][0],viewMatrix[1][0],viewMatrix[2][0]),Up=vec3(viewMatrix[0][1],viewMatrix[1][1],viewMatrix[2][1]);q+=(R*position.x+Up*position.y)*r*(1.+.2*sin(an*2.+iR.w*30.)+.13*sin(an*3.+iR.y*40.));gl_Position=projectionMatrix*viewMatrix*vec4(q,1.);}`,`precision highp float;out vec4 o;void main(){o=vec4(.962,.945,.880,1.);}`))}
 await around(w,S,U,rnd);await step(.85);
 // the print over everything at the start
 {const g=new THREE.PlaneGeometry(2,2),uO={value:1},m=w.mesh(g,w.mat(OV,OF,{uPrint:{value:tex(I.print)},uOpen:uO},{transparent:true,depthTest:false,depthWrite:false}));m.renderOrder=99;w.anim.push((t,dt,cam)=>{m.visible=U.uRun.value<.996&&U.uRun.value>=0;uO.value=Math.tan(FOV*Math.PI/360)/Math.tan(cam.fov*Math.PI/360)})}
 const floors=S.floors(sea,66);let cur=0,lx=0,lz=0;const pickf=(x,z,c,up)=>{const l=floors(x,z);let b=null,lo=1e9;for(const y of l){lo=Math.min(lo,y);if(y<=c+up&&(b===null||y>b))b=y}return b??lo};
 const ground=(x,z)=>{if(Math.hypot(x-lx,z-lz)>2.5)cur=O.top?Math.max(...floors(x,z)):Math.min(...floors(x,z));else cur=pickf(x,z,cur,1.5);lx=x;lz=z;return cur+heave(x,z,U)};
 const free=(x,z)=>{const y=pickf(x,z,cur,1.5);return y>cur-3&&y<=cur+1.5&&Math.min(...floors(x,z).map(q=>q>y+.1?q-y:9))>.0};
 await step(1);
 return{world:w,ground,start:{x:0,z:0,yaw:0,pitch:0,eye:E-sea(0,0)},eye:1.65,fov:FOV,shift:SH,mark:1,far:2200,radius:60,blocks:[[-1.2,-13.6,.8],[.3,-13.1,.9],[1.8,-12.6,1],[3.4,-12,1],[4.9,-11.5,.9],[3.4,-30,1],[5.4,-29.8,1.2],[7.6,-29.5,1.3],[9.8,-29.2,1.3],[12,-29,1.3],[14.2,-28.7,1.3],[31,12,3.6],[34,12,3],[42,42,3.5],[38,42,2.5],[46,42,2.5]],speed:2.4,name:'hokusai',solid:true,free,sea:S,floors}}
