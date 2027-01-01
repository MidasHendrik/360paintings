/* Crows, as he put them down: a few black strokes each. But every stroke sits on a real bird: body, head, beak, a fan of a tail, an arm and a hand of feathers in each wing.
   All birds are drawn in one go. Each has its own place, turn, and four angles for its wings, worked out here every moment: they flap, glide, circle, land, walk, peck and fly up when somebody comes near. */
import*as THREE from'three';import{RNG,V,mix,smooth,clamp,noise}from'./util.js';
const H=6.28319,SH=[.045,.03,.05],WR=[.265,.036,.078];
// one stroke: middle, direction, side that looks out, length, width, colour, part (0 body, 1 arm, 2 hand; + the wing on the side of +x, - the other)
function build(rnd,stand){const S=[],C=[[.050,.055,.066],[.062,.070,.086],[.040,.042,.050],[.075,.088,.115],[.058,.055,.050],[.10,.118,.15]],c=(k=.5)=>{const q=C[Math.min(5,Math.floor(Math.pow(rnd(),1/k)*6))],b=.85+.35*rnd();return q.map(v=>v*b)},add=(p,d,n,L,W,part=0,col,cv=0)=>S.push({p,d:V.norm(d),n:V.norm(n),L,W,c:col||c(),part,cv});
 // the body: an egg from breast to tail, strokes along it
 const R=z=>.072*Math.sqrt(Math.max(0,1-Math.pow((z-.015)/.185,2)))*(1+.25*clamp(z*5)),lift=z=>.02*Math.max(0,z)/.17;
 for(let i=0;i<34;i++){const z=-.15+.31*((i*.618)%1),a=rnd()*H,r=Math.max(.018,R(z)),n=[Math.cos(a),Math.sin(a),-z*1.4];add([Math.cos(a)*r*.86,Math.sin(a)*r+lift(z),z],[n[0]*-z*.9,n[1]*-z*.9,1],n,.13+.05*rnd(),.040+.014*rnd(),0,c(n[1]>.2?.8:.35),.2*(rnd()-.5))}
 // neck, head, beak
 const hd=stand?[0,.088,.205]:[0,.050,.205];for(let i=0;i<15;i++){const a=rnd()*H,b=Math.acos(1-2*rnd()),n=[Math.sin(b)*Math.cos(a),Math.sin(b)*Math.sin(a),Math.cos(b)];add(V.add(hd,n,.036),[-n[2]*.3,.2*(rnd()-.5),1],n,.072,.030,0,c(.5),.5*(rnd()-.5))}
 for(let i=0;i<7;i++){const t=i/6,a=rnd()*H;add([.022*Math.cos(a),mix(.03,hd[1],t)+.02*Math.sin(a),mix(.12,.2,t)],[0,(hd[1]-.03)*2,1],[Math.cos(a),Math.sin(a),0],.10,.036,0,c(.5))}
 const bk=V.add(hd,[0,-.008,.062]);add(bk,[0,-.10,1],[0,1,.1],.088,.026,0,[.030,.031,.036]);add(V.add(bk,[0,-.010,-.004]),[0,-.02,1],[.9,.2,0],.080,.020,0,[.055,.058,.064]);add(V.add(bk,[0,-.006,.0]),[0,-.05,1],[-.9,.3,0],.082,.020,0,[.045,.047,.054]);
 // the tail, a fan
 for(let i=0;i<9;i++){const a=(i/8-.5)*.62;add([Math.sin(a)*.115,-.004+.004*(i%2),-.145-Math.cos(a)*.10],[Math.sin(a),.02,-Math.cos(a)],[0,1,0],.205-.03*Math.abs(a),.040,0,c(.6))}
 if(stand){/* wings folded over the back and the sides, legs */
  for(const s of[-1,1]){for(let i=0;i<13;i++){const t=(i*.618)%1,y=mix(.048,-.012,(i%5)/4);add([s*(.060+.010*rnd()-.02*(i%5===0)),y+.01,mix(.07,-.17,t)],[-s*.12,-.10,-1],[s,.35,0],.17+.05*rnd(),.040,0,c(.8),.25*s)}
   for(let i=0;i<3;i++)add([s*(.028+.012*i),.004+.01*i,-.235],[-s*.08,-.06,-1],[s*.5,1,0],.20,.030,0,c(.6));
   add([s*.030,-.085,.0],[0,1,.10],[s,0,.5],.095,.022,3,[.07,.075,.085]);add([s*.032,-.150,.012],[0,1,-.12],[s,0,.5],.085,.013,3,[.05,.05,.055]);for(const a of[-.5,0,.5])add([s*.032+Math.sin(a)*.022,-.190,.018+Math.cos(a)*.022],[Math.sin(a),0,Math.cos(a)],[0,1,0],.05,.010,3,[.05,.05,.055])}}
 else for(const s of[-1,1]){
  // arm: the front edge, coverts in rows, and the long feathers that hang back
  add([s*.155,.036,.083],[s,.02,.10],[0,1,.2],.25,.036,s,c(.5));for(let i=0;i<7;i++){const z=.066-.016*i;add([s*(.150+.02*rnd()),.034+.004*rnd(),z],[s,.0,.05-.05*i],[0,1,0],.225,.042,s,c(.75),.15)}
  for(let i=0;i<9;i++){const x=.060+.212*i/8;add([s*x,.030+.003*(i%2),-.062-.006*Math.sin(i)],[s*(.05+.16*i/8),0,-1],[0,1,0],.165-.012*(i/8),.040,s,c(.65),.12*s)}
  // hand: fingers of feathers, the longest in the middle
  for(let i=0;i<9;i++){const t=i/8,a=mix(.02,1.42,Math.pow(t,1.05)),l=mix(.215,.165,t)+.055*Math.sin(t*3.0),d=[s*Math.cos(a),0,-Math.sin(a)];add([WR[0]*s+d[0]*(l*.5+.012),WR[1]-.002*i,WR[2]-.012-.008*i+d[2]*(l*.5+.012)],d,[0,1,0],l,mix(.026,.042,t),2*s,c(.6),.14*s)}
  for(let i=0;i<5;i++)add([s*(.295+.014*i),.040,.066-.016*i],[s,0,-.25-.12*i],[0,1,0],.135,.040,2*s,c(.8),.2)}
 return S}
const VS=/*glsl*/`precision highp float;in vec4 aP,aD,aN;in vec3 aC;in vec2 aS;in vec4 iP,iQ,iW,iF;uniform float uPx;uniform vec3 uDim;out vec2 vUv;out vec3 vCol,vT,vS,vV;
mat3 ry(float a){float c=cos(a),s=sin(a);return mat3(c,0.,-s,0.,1.,0.,s,0.,c);}mat3 rx(float a){float c=cos(a),s=sin(a);return mat3(1.,0.,0.,0.,c,s,0.,-s,c);}mat3 rz(float a){float c=cos(a),s=sin(a);return mat3(c,s,0.,-s,c,0.,0.,0.,1.);}
void main(){if(iP.w<.02){gl_Position=vec4(2.,2.,2.,1.);return;}vec3 P=aP.xyz,D=aD.xyz,N=aN.xyz;float part=aP.w,s=sign(part),k=abs(part);
 if(k>.5&&k<2.5){vec2 w=s>0.?iW.xy:iW.zw;vec3 sh=vec3(${SH[0]}*s,${SH[1]},${SH[2]}),wr=vec3(${WR[0]}*s,${WR[1]},${WR[2]});
  if(k>1.5){mat3 f=rz(s*w.y)*ry(s*iF.x);P=wr+f*(P-wr);D=f*D;N=f*N;}else if(aD.z<-.5){float q=iF.x*.35*abs(P.x);P.x-=s*q*.4;}
  mat3 a=rz(s*w.x);P=sh+a*(P-sh);D=a*D;N=a*N;}
 if(k>2.5){/* legs stay under the body when it bends */float c=cos(iQ.y),q=sin(iQ.y);P=vec3(P.x,P.y*c-P.z*q*0.,P.z);P=rx(-iQ.y)*P;D=rx(-iQ.y)*D;}
 mat3 R=ry(iQ.x)*rx(iQ.y)*rz(iQ.z);P=R*P*iP.w+iP.xyz;D=R*D;N=R*N;vec3 Vw=normalize(cameraPosition-P);if(dot(N,Vw)<0.)N=-N;float d=length(cameraPosition-P),L=aS.x*iP.w+uPx*d*.4,W=max(aS.y*iP.w,uPx*d*.95);
 vec3 K=normalize(cross(N,D)+1e-5);float t=position.x,v=position.y,cv=aD.w;vec3 T=normalize(D-K*cv*2.*t),Sd=normalize(cross(Vw,T)+1e-6);P+=D*L*t+K*cv*L*(.0833-t*t)+Sd*W*v+Vw*W*.3;
 vUv=vec2(t+.5,(v+.5)*.25*.94+.0075+floor(fract(aN.w*17.3)*4.)*.25);vT=T;vS=Sd;vV=normalize(mix(Vw,N,.75));vCol=aC*(1.+.25*max(N.y,0.));gl_Position=projectionMatrix*viewMatrix*vec4(P,1.);}`;
const FS=/*glsl*/`precision highp float;uniform sampler2D uBrush;uniform vec3 uSun;in vec2 vUv;in vec3 vCol,vT,vS,vV;out vec4 o;
void main(){vec4 b=texture(uBrush,vUv);float a=(b.r-.42)/max(fwidth(b.r),.08)+.5;if(a<.12)discard;vec2 sl=(b.ba-.5)*1.1;vec3 n=normalize(vV-vS*sl.x-vT*sl.y);float df=dot(n,uSun)-dot(normalize(vV),uSun);float sp=pow(max(dot(n,normalize(uSun+vV)),0.),18.);
 vec3 c=vCol*(1.+df*1.1+(b.g-.37)*.5)+vec3(.10,.13,.19)*sp*.55;o=vec4(c,clamp(a,0.,1.));}`;
export class Flock{
 /* o: {ground(x,z), painted: [{p, yaw, roll, s, w:[four angles]}], spots: [[x,z,yaw]], extra: number that sit about at first, home: [[x,y,z,r]], reach} */
 constructor(world,o){this.w=world;this.o=o;const rnd=RNG(77);this.rnd=rnd;const P=o.painted,n=P.length+o.extra;this.n=n;
  const mk=stand=>{const S=build(RNG(stand?5:3),stand),q=[[-.5,-.5],[-.5,.5],[-.1667,-.5],[-.1667,.5],[.1667,-.5],[.1667,.5],[.5,-.5],[.5,.5]],m=S.length,g=new THREE.InstancedBufferGeometry(),A={position:[],aP:[],aD:[],aN:[],aC:[],aS:[]},ix=[];S.forEach((e,i)=>{q.forEach(([a,b])=>{A.position.push(a,b,0);A.aP.push(...e.p,e.part);A.aD.push(...e.d,e.cv);A.aN.push(...e.n,(i*.618)%1);A.aC.push(...e.c);A.aS.push(e.L,e.W)});for(let k=0;k<3;k++){const a=i*8+k*2;ix.push(a,a+2,a+1,a+1,a+2,a+3)}});
   for(const[k,s]of[['position',3],['aP',4],['aD',4],['aN',4],['aC',3],['aS',2]])g.setAttribute(k,new THREE.BufferAttribute(new Float32Array(A[k]),s));g.setIndex(ix);const I={};for(const k of['iP','iQ','iW','iF']){I[k]=new THREE.InstancedBufferAttribute(new Float32Array(n*4),4);I[k].setUsage(THREE.DynamicDrawUsage);g.setAttribute(k,I[k])}g.instanceCount=n;
   const e=new THREE.Mesh(g,new THREE.ShaderMaterial({glslVersion:THREE.GLSL3,vertexShader:VS,fragmentShader:FS,side:THREE.DoubleSide,alphaToCoverage:true,uniforms:{uPx:world.U.uPx,uBrush:world.U.uBrush,uSun:world.U.uSun,uDim:{value:new THREE.Vector3(1,1,1)}}}));e.frustumCulled=false;world.scene.add(e);return I};
  this.fly=mk(false);this.sit=mk(true);this.b=[];
  P.forEach((e,i)=>this.b.push({p:[...e.p],p0:[...e.p],yaw:e.yaw,yaw0:e.yaw,roll:e.roll,roll0:e.roll,pitch:0,s:e.s,s0:e.s,w:[...e.w],w0:e.w,ph:rnd()*H,sd:rnd(),g:e.g,st:0,t:0,amp:1,v:[0,0,0],fold:0,pk:0,size:.94+.14*rnd()}));
  for(let i=0;i<o.extra;i++){const f=o.spots.length,q=o.spots[i%f],x=q[0],z=q[1],y=q[2]??o.ground(x,z)+.2;this.b.push({hy:q[2],hy0:q[2],p:[x,y,z],p0:[x,y,z],yaw:rnd()*H,yaw0:0,roll:0,roll0:0,pitch:0,s:1,s0:1,w:[0,0,0,0],w0:[0,0,0,0],ph:rnd()*H,sd:rnd(),g:i%3?1:2,st:2,st0:2,t:4+20*rnd(),amp:1,v:[0,0,0],fold:0,pk:0,size:.94+.14*rnd(),late:1})}
  this.T=0;this.last=-1;this.write()}
 write(){const F=this.fly,S=this.sit,dr=this.w.U.uDraw.value;this.b.forEach((b,i)=>{const on=b.late&&dr<3?0:1,fl=b.st!==2,a=fl?F:S,z=fl?S:F,k=i*4;z.iP.array[k+3]=0;a.iP.array.set([...b.p,b.s*b.size*on],k);a.iQ.array.set([b.yaw,b.pitch,b.roll,b.sd],k);a.iW.array.set(b.w,k);a.iF.array.set([b.fold,0,0,0],k)});for(const I of[F,S])for(const k in I)I[k].needsUpdate=true}
 up(b,why){b.st=1;b.v=[(this.rnd()-.5)*2,2.6,(this.rnd()-.5)*2];b.t=16+30*this.rnd();b.p[1]+=.08;if(why){this.caws=(this.caws||0)+1;globalThis.__caw=(globalThis.__caw||0)+1}}
 step(t,eye){const dt=clamp(t-this.last,0,.05);if(this.last<0){this.last=t;return}this.last=t;const live=this.w.U.uLive.value,run=this.w.U.uDraw.value>=3;if(run)this.T+=dt;const T=this.T,o=this.o,B=this.b,rnd=this.rnd;if(!dt){this.write();return}
  for(const b of B){const i=b.sd*97;
   if(b.st===0){/* as painted: for a moment they hang in the air, then the wings begin to move */const k=smooth(.25+b.sd*1.2,2.4+b.sd*1.5,T);b.k=k;if(k>=1){b.st=1;b.t=20+40*rnd()}}
   if(b.st===2){b.t-=dt*(.6+.4*live);const d=Math.hypot(b.p[0]-eye[0],b.hy?b.p[1]-eye[1]:0,b.p[2]-eye[2]);b.pk=Math.max(0,Math.sin(T*(1.1+.5*b.sd)+i))>.72?1:0;const pq=b.pk*(.75+.25*Math.sin(T*9+i));b.pitch+=((pq*.95-.16)-b.pitch)*Math.min(1,dt*9);b.roll=.03*Math.sin(T*1.3+i);
     // a few steps now and then
     const wk=Math.sin(T*.31+i*3)>.55&&!b.pk&&!b.hy;if(b.hy)b.pitch=Math.min(b.pitch,.25);if(wk){b.yaw+=dt*.8*Math.sin(T*.7+i);const x=b.p[0]+Math.sin(b.yaw)*.22*dt,z=b.p[2]+Math.cos(b.yaw)*.22*dt;b.p[0]=x;b.p[2]=z;b.p[1]=o.ground(x,z)+.195*b.size+.008*Math.abs(Math.sin(T*9))}
     if(d<2.6+1.2*b.sd&&run){this.up(b,1);for(const c of B)if(c!==b&&c.st===2&&Math.hypot(c.p[0]-b.p[0],c.p[2]-b.p[2])<4&&rnd()<.7)c.t=Math.min(c.t,.15+.7*rnd())}else if(b.t<0&&run)this.up(b,rnd()<.3);continue}
   // where to: each flock has a point that wanders, every bird its own place round it
   const g=o.home[b.g],a=T*g[4]+b.g*2.1,R=g[3];const cx=g[0]+eye[0]*(g[7]||0),cz=g[2]+eye[2]*(g[7]||0);let q=[cx+Math.sin(a)*R+Math.sin(i*1.7+T*.13)*g[5],g[1]+Math.sin(a*1.7+b.g)*g[6]+Math.sin(i*2.9+T*.21)*g[6]*.7,cz+Math.cos(a*.83+1)*R*.8+Math.cos(i*2.3+T*.11)*g[5]],sp=mix(4.2,5.8,b.sd)*(.55+.45*Math.min(1.4,live));
   if(b.st===1){b.t-=dt;if(b.t<0&&b.g>0&&!b.goal){const s=o.spots[Math.floor(rnd()*o.spots.length)],k=s[2]?0:2,x=s[0]+(rnd()-.5)*k,z=s[1]+(rnd()-.5)*k;if(Math.hypot(x-eye[0],z-eye[2])>5&&!(k===0&&B.some(c=>c!==b&&(c.goal||c.p)[0]===x))){b.goal=[x,s[2]??o.ground(x,z)+.2,z];b.gh=s[2]}else b.t=4}if(b.t<0&&!b.g)b.t=20}
   let near=9;if(b.goal){q=b.goal;near=Math.hypot(q[0]-b.p[0],q[1]-b.p[1],q[2]-b.p[2]);if(near>3)q=[q[0],q[1]+Math.min(2.2,near*.22),q[2]];sp*=clamp(near*.42,.28,1);if(near<.22){b.st=2;b.p=[...b.goal];b.hy=b.gh;if(!b.hy)b.p[1]=o.ground(b.p[0],b.p[2])+.195*b.size;b.goal=0;b.t=6+15*rnd();b.v=[0,0,0];b.fold=0;continue}if(Math.hypot(eye[0]-q[0],eye[2]-q[2])<3.4){b.goal=0;b.t=5+6*rnd()}}
   const d=V.sub(q,b.p),l=V.len(d)||1,w=d.map(v=>v/l*sp);let ax=w[0]-b.v[0],ay=(w[1]-b.v[1])*1.1,az=w[2]-b.v[2];
   for(const c of B){if(c===b||c.st===2)continue;const x=b.p[0]-c.p[0],y=b.p[1]-c.p[1],z=b.p[2]-c.p[2],e=x*x+y*y+z*z;if(e<1.7&&e>1e-4){const f=(1.7-e)*2.6/Math.sqrt(e);ax+=x*f;ay+=y*f;az+=z*f}}
   if(!b.goal){const fl=o.ground(b.p[0],b.p[2])+1.35;if(b.p[1]<fl)ay+=(fl-b.p[1])*9}{const x=b.p[0]-eye[0],y=b.p[1]-eye[1],z=b.p[2]-eye[2],e=Math.hypot(x,y,z);if(e<2.4){const f=(2.4-e)*7/e;ax+=x*f;ay+=y*f+1;az+=z*f}}
   const m=Math.hypot(ax,ay,az),mx=b.goal&&near<2?9:5.5;if(m>mx){ax*=mx/m;ay*=mx/m;az*=mx/m}
   const k=b.st===0?b.k:1,go=b.st===0?k*k:1;b.v[0]+=ax*dt*1.3*go;b.v[1]+=ay*dt*1.3*go;b.v[2]+=az*dt*1.3*go;if(b.st===0&&T<.01)b.v=[Math.sin(b.yaw0)*.1,0,Math.cos(b.yaw0)*.1];for(let j=0;j<3;j++)b.p[j]+=b.v[j]*dt*go;
   const vh=Math.hypot(b.v[0],b.v[2]),ty=Math.atan2(b.v[0],b.v[2]);let dy=ty-b.yaw;dy=Math.atan2(Math.sin(dy),Math.cos(dy));const tr=clamp(dy*5,-3,3)*go;b.yaw+=tr*dt;
   const climb=b.v[1]/(vh+.5),glide=smooth(-.2,.12,noise(T*.30+i,i))*smooth(.30,-.05,climb)*(b.goal&&near<2.5?0:1);b.amp+=((1-.9*glide)*(1+.25*clamp(climb))-b.amp)*Math.min(1,dt*3);b.ph+=dt*(H*(2.9+.7*b.sd)*(.8+.3*clamp(climb,-.5,1)))*go*(.35+.65*b.amp);
   const s=Math.sin(b.ph),c=Math.cos(b.ph),A=b.amp,w1=.08+.46*A*s+.14*(1-A),w2=-.20+.42*A*Math.sin(b.ph-1.05)-.16*(1-A)*(b.sd>.45?1:-.9);b.w=[mix(b.w0[0],w1,k),mix(b.w0[1],w2,k),mix(b.w0[2],w1,k),mix(b.w0[3],w2,k)];b.fold=k*(.30*A*Math.max(0,c)+.04);
   b.roll=mix(b.roll0,clamp(-tr*.26,-.75,.75),b.st===0?k:1);if(b.st===1){b.r1=(b.r1??b.roll)+(b.roll-(b.r1??b.roll))*Math.min(1,dt*4);b.roll=b.r1}b.pitch=mix(0,-clamp(climb*.75,-.5,.7)-(b.goal&&near<1.6?.5:0),k);b.s+=(1+.5*smooth(13,32,Math.hypot(b.p[0]-eye[0],b.p[2]-eye[2]))-b.s)*Math.min(1,dt*.35)*k}
  this.write()}
 reset(){this.T=0;for(const b of this.b){b.p=[...b.p0];b.yaw=b.yaw0;b.roll=b.roll0;b.pitch=0;b.s=b.s0;b.w=[...b.w0];b.st=b.st0||0;b.hy=b.hy0;b.v=[0,0,0];b.goal=0;b.fold=0;b.r1=undefined;b.t=4+20*this.rnd()}this.write()}}
