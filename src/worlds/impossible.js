// The House That Closes Once. Own design, no copy of a print. Metres. Three impossible figures, each true from one spot only.
// How it works: a chain of beams along the axes ends exactly behind its own beginning, seen from the spot S: end = S + t (begin - S).
// Beams get wider with the distance to S, so that they look equally wide; the first beam is cut where the last one should pass in front.
import{RNG,V,clamp,mix}from'../util.js';import{Print,THREE,COMMON}from'../print.js';
const E=1.65,FOV=46,RATIO=1.4,O=globalThis.__opt||{};
const DRAW=/*glsl*/`uniform vec3 uSun;uniform vec4 uCut[8];uniform vec3 uCutS;uniform float uCutN;
float line(float c,float w){float a=abs(fract(c)-.5)*2.,e=fwidth(c)*1.6;return smoothstep(w+e,w-e,a)*smoothstep(1.4,.5,e);}
// lines with the same distance on the paper, near and far
float lin2(float c,float e,float w){float a=abs(fract(c)-.5)*2.;return smoothstep(w+e,w-e,a)*smoothstep(1.4,.5,e);}
float hatch(float u,float d,float w){float fw=fwidth(u)*1.6;float f=log2(max(.02,150./(2.*uCamS.x)/max(d,.3))),i=floor(f),k=f-i;return mix(lin2(u*exp2(i),fw*exp2(i),w),lin2(u*exp2(i+1.),fw*exp2(i+1.),w),smoothstep(.35,.65,k));}
float cloth(vec2 p){return vn(p*3.1)*.5+vn(p*11.)*.3+vn(p*37.)*.2;}
vec3 ink(float k,vec2 u,float d,float wob){k=clamp(k,0.,1.);float n=vn(u*1.3+wob)*.5,s=0.;s=max(s,hatch(u.y+.03*n+u.x*.02,d,.08+.62*smoothstep(.05,.75,k))*smoothstep(.03,.12,k));s=max(s,hatch((u.x+u.y)*.72+.05*n,d,.5*smoothstep(.45,.95,k))*smoothstep(.44,.54,k));
 vec2 g=gl_FragCoord.xy/uRes.y*520.;float gr=vn(g)*.6+vn(g*2.1)*.4;s=clamp(s*(.66-.16*k)+k*.40+(gr-.5)*.34*smoothstep(.02,.3,k),0.,1.);return mix(vec3(.945,.925,.868),vec3(.125,.115,.108),s);}`;
const VS=(rot)=>COMMON.replace('vec3 r=p-uSp;','vec3 r=uRot*(p-uSp);').replace('uniform vec2 uRes;','uniform vec2 uRes;uniform mat3 uRot;');
const SV=C=>C+`in vec4 dec;in vec3 nrm;out vec3 vP,vN;out vec4 vD;void main(){vP=position;vD=dec;vN=nrm;gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);}`;
// dec: along, across (0..1), kind, extra. kinds: 0 wall of stone, 1 gallery with windows, 2 paving, 3 column, 4 roof
const SF=C=>C+DRAW+`in vec3 vP,vN;in vec4 vD;out vec4 o;void main(){
 if(uCutN>.5){vec3 r=vP-uCutS;bool in_=true;for(int i=0;i<8;i++){if(float(i)>=uCutN)break;if(dot(uCut[i].xyz,r)<0.)in_=false;}if(in_)discard;}
 vec3 n=normalize(vN);bool back=!gl_FrontFacing;float d=distance(vP,cameraPosition);vec2 u=abs(n.y)>.6?vP.xz:abs(n.x)>abs(n.z)?vP.zy:vP.xy;
 float k=.42-.42*dot(n,uSun)+.10*(cloth(u*.5)-.5);float kind=vD.z,ed=0.;
 if(kind<.5){float row=floor(vP.y/.62);if(abs(n.y)<.6){ed=max(line(vP.y/.62+.5,.035),line(u.x/1.3+.5*mod(row,2.)+.31*h1(vec2(row,3.)),.02));k+=.10*(h1(vec2(floor(u.x/1.3+.5*mod(row,2.)+.31*h1(vec2(row,3.))+.5),row))-.5);}k+=.16*smoothstep(1.6,0.,vP.y);}
 else if(kind<1.5){bool up=kind>1.2;vec2 q=up?vec2((vD.y-.5)*1.05,fract(vD.x)*.94+.03):vec2(fract(vD.x)-.5,vD.y);float x=q.x,y=q.y;float has=step(.001,vD.x)*step(vD.x,abs(vD.w)-.001);if(up){float a1=abs(vD.y-.5);ed=max(ed,max(smoothstep(.02,.01,abs(a1-.44)),smoothstep(.016,.008,abs(a1-.38))*.7));}else{ed=max(ed,smoothstep(.022,.012,min(abs(y-.10),abs(y-.90))));ed=max(ed,smoothstep(.02,.01,min(abs(y-.04),abs(y-.96)))*.7);}
  float top=y<.58?abs(x)-.24:length(vec2(x,(y-.58)*1.))-.24;float win=max(top,.2-y),aa=fwidth(win)+.002;float w=smoothstep(aa,-aa,win)*has;float rim=smoothstep(.035+aa,.035-aa,abs(win-.03))*has;
  // deep window: a lit jamb on one side, dark inside
  vec2 off=q+vec2(.085,-.05);float t2=off.y<.58?abs(off.x)-.24:length(vec2(off.x,off.y-.58))-.24;float in2=smoothstep(aa,-aa,max(t2,.2-off.y));k=mix(k,mix(.12,.98,in2),w);ed=max(ed,rim*.85*(1.-w)+smoothstep(aa*2.,0.,abs(win))*.9*has);if(vD.w<0.){k=clamp(.42-.42*dot(n,uSun),0.,1.);ed=smoothstep(.02,.01,min(abs(y-.08),abs(y-.92)));}}
 else if(kind<2.5){vec2 g=vP.xz/1.6;ed=max(line(g.x,.03),line(g.y,.03));vec2 c=floor(g+.5);k=.10+.16*h1(c)+.10*(cloth(vP.xz*.4)-.5);if(mod(c.x+c.y,2.)>.5)k+=.16;ed*=smoothstep(70.,20.,d);
  for(int i=0;i<3;i++){vec3 m=i==0?vec3(uM[0]):i==1?uM[1]:uM[2];if(abs(vP.y-m.y)>.4)continue;float r=length(vP.xz-m.xz);float a=atan(vP.z-m.z,vP.x-m.x);if(r<.95){k=.06;ed=max(smoothstep(.03,.0,abs(r-.9)),smoothstep(.02,.0,abs(r-.78)));k=mix(k,.92,step(r,.74)*step(.5,fract(a/6.2832*6.+step(.4,r)*.5)));}}
  k+=shadow(vP);}
 else if(kind<3.5){k+=.25*(.5-abs(fract(vD.x*14.)-.5))*2.-.1;}
 else{ed=line(vD.y*9.,.08);k+=.12;}
 if(back){k=.95;ed=0.;}
 float far=smoothstep(28.,105.,d);k=mix(k,k*.35+.10,far);ed*=1.-.85*far;vec3 c=ink(k,u,d,floor(dot(n,vec3(3.,7.,11.))));c=mix(c,vec3(.10,.09,.085),ed*.85);o=vec4(grow(c,spot(vP)),1.);}`;
const KF=C=>C+DRAW+`in vec3 vP;out vec4 o;void main(){vec3 r=normalize(vP-uSp);float a=atan(r.x,-r.z),e=asin(r.y);vec2 q=vec2(a*2.2,e*5.);float c=vn(q+vec2(uTime*.01*uRun,0.))*.55+vn(q*2.3+vec2(uTime*.016*uRun,4.))*.3+vn(q*5.1)*.15;float k=.10+.5*smoothstep(.42,.75,c)*smoothstep(-.02,.2,e)+.30*smoothstep(.25,1.3,e);vec2 g=gl_FragCoord.xy/uRes.y*520.;float f=170./(2.*uCamS.x);float l=line(e*f+.6*vn(vec2(a*5.,e*30.)),.04+.62*k)*smoothstep(1.5,1.35,e);float gr=vn(g)*.6+vn(g*2.1)*.4;float s=clamp(l*.46*smoothstep(.04,.2,k)+k*.34+(gr-.5)*.2,0.,1.);vec3 col=mix(vec3(.945,.925,.868),vec3(.20,.19,.18),s);o=vec4(grow(col,spot(vP)),1.);}`;

export default async function(R,step){await step(.1);const rnd=RNG(1961),AX={x:[1,0,0],y:[0,1,0],z:[0,0,1]},blocks=[];
 // ---- the three figures: spot, begin relative to the spot, t, order of the beams (axis, part of the total), width
 const TER=3,FIG=[{S:[0,E,0],b:[7.6,4.7,-9.6],t:2.35,m:[['x',1],['y',1],['z',1]],w:1.2},{S:[-3.5,E,13],b:[-9,4.2,8],t:1.9,m:[['y',1],['x',1.75],['z',1],['x',-.75]],w:1.1},{S:[-12,TER+E,-13],b:[-8,5,-8.5],t:2,m:[['z',1],['y',1],['x',1]],w:1.1}];
 const mk=()=>({p:[],n:[],d:[],i:[]}),G=mk(),yaw=-Math.atan2(12.4,13.6),pitch=.33;
 const quad=(g,P,n,D)=>{const o=g.p.length/3;P.forEach((p,i)=>{g.p.push(...p);g.n.push(...n);g.d.push(...D[i])});const f=V.dot(V.cross(V.sub(P[1],P[0]),V.sub(P[2],P[0])),n)>0;f?g.i.push(o,o+1,o+2,o,o+2,o+3):g.i.push(o,o+2,o+1,o,o+3,o+2)};
 const box=(c,s,kind=0,g=G)=>{for(let a=0;a<3;a++)for(const e of[-1,1]){if(a===1&&e<0&&c[1]-s[1]<.02)continue;const u=(a+1)%3,v=(a+2)%3,n=[0,0,0];n[a]=e;const P=[[-1,-1],[1,-1],[1,1],[-1,1]].map(([i,j])=>{const p=[...c];p[a]+=e*s[a];p[u]+=i*s[u];p[v]+=j*s[v];return p});quad(g,P,n,P.map(p=>[0,0,kind,0]))}};
 // a beam from a to b along one axis, as wide as wa and wb, closed at both ends
 const beam=(g,a,b,wa,wb,ax,ln)=>{const k='xyz'.indexOf(ax),u=(k+1)%3,v=(k+2)%3,dir=Math.sign(b[k]-a[k]),A=[...a],B=[...b];A[k]-=dir*wa/2;B[k]+=dir*wb/2;const N=28,cs=[[-1,-1],[1,-1],[1,1],[-1,1]],Ln=Math.abs(b[k]-a[k]),nw=Math.max(2,Math.round(Ln/((wa+wb)/2)-.9));const L=Math.abs(B[k]-A[k]);
  const at=(t,[i,j])=>{const w=mix(wa*(1),wb,(t*L-wa/2)/(L-wa/2-wb/2)),p=[0,1,2].map(q=>mix(a[q],b[q],(t*L-wa/2)/(L-wa/2-wb/2)));p[u]+=i*w/2;p[v]+=j*w/2;return p};
  // window positions follow the width, so that they look equally wide from the spot
  const r=wb/wa,Ph=s=>Math.log(wa+(wb-wa)*s/Ln),p0=Ph(wa/2),p1=Ph(Ln-wb/2),U=t=>(Ph(clamp(t*L-wa/2,-wa*.5,Ln+wb*.5))-p0)/(p1-p0)*nw,kd=k===1?1.3:1;
  for(let s=0;s<4;s++){const c0=cs[s],c1=cs[(s+1)%4],m=[(c0[0]+c1[0])/2,(c0[1]+c1[1])/2],n=[0,0,0];n[u]=m[0];n[v]=m[1];const side=Math.abs(n[1])<.5||k===1;const plain=k!==1&&Math.abs(n[1])>.5?1:0;
   for(let q=0;q<N;q++){const t0=q/N,t1=(q+1)/N,P=[at(t0,c0),at(t1,c0),at(t1,c1),at(t0,c1)];const y=c=>k===1?(c===c0?0:1):(plain?(c===c0?0:1):(V.sub(at(0,c),at(0,c===c0?c1:c0))[1]>0?1:0));quad(g,P,n,[[U(t0),y(c0),kd,plain?-1:nw],[U(t1),y(c0),kd,plain?-1:nw],[U(t1),y(c1),kd,plain?-1:nw],[U(t0),y(c1),kd,plain?-1:nw]])}}
  for(const t of[0,1]){const n=[0,0,0];n[k]=t?dir:-dir;quad(g,cs.map(c=>at(t,c)),n,cs.map(()=>[-1,.5,1,-1]))}return cs.flatMap(c=>[at(0,c),at(1,c)])};
 // the outline of the last beam, seen from the spot, as planes through the spot
 const hull=(S,pts)=>{const d=pts.map(p=>V.norm(V.sub(p,S))),m=V.norm(d.reduce((a,b)=>V.add(a,b),[0,0,0])),u=V.norm(V.cross(m,[0,1,0])),v=V.cross(u,m),q=d.map(p=>{const z=V.dot(p,m);return[V.dot(p,u)/z,V.dot(p,v)/z]}).sort((a,b)=>a[0]-b[0]||a[1]-b[1]),cr=(o,a,b)=>(a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0]),h=[];
  for(const L of[q,[...q].reverse()]){const s=[];for(const p of L){while(s.length>1&&cr(s[s.length-2],s[s.length-1],p)<=1e-7)s.pop();s.push(p)}s.pop();h.push(...s)}
  const D=h.map(([a,b])=>V.add(V.add(m,u,a),v,b)),o=[];for(let i=0;i<D.length;i++){let n=V.norm(V.cross(D[i],D[(i+1)%D.length]));if(V.dot(n,m)<0)n=n.map(x=>-x);o.push(new THREE.Vector4(...n,0))}return o.slice(0,8)};
 const first=[],shad=[];
 for(const f of FIG){const T=f.b.map(x=>x*(f.t-1)),P0=V.add(f.S,f.b),D0=V.len(f.b);let p=P0;const pts=[p];for(const[a,q]of f.m){const k='xyz'.indexOf(a);p=[...p];p[k]+=T[k]*q;pts.push(p)}
  // width: grows from begin to end by exactly t, in steps that follow the way travelled
  const tot=f.m.reduce((s,[a,q])=>s+Math.abs(T['xyz'.indexOf(a)]*q),0);let run=0;const w=[f.w];for(const[a,q]of f.m){run+=Math.abs(T['xyz'.indexOf(a)]*q);w.push(f.w*(1+(f.t-1)*run/tot))}
  let H=null;for(let i=f.m.length-1;i>=0;i--){const g=i?G:mk(),ln=Math.abs(T['xyz'.indexOf(f.m[i][0])]*f.m[i][1])/((w[i]+w[i+1])/2);const c=beam(g,pts[i],pts[i+1],w[i],w[i+1],f.m[i][0],ln);if(i===f.m.length-1)H=c;if(!i){first.push({g,cut:hull(f.S,H),S:f.S})}}
  // piers: under the begin, under the lowest corner and, hidden behind the first, under the end
  const base=0,pier=(q,s)=>{const top=q[1]-s/2;if(top<1)return;const h=(top-base)/2;box([q[0],base+h,q[2]],[s*.36,h,s*.36]);box([q[0],base+.3,q[2]],[s*.5,.3,s*.5]);box([q[0],top-.18,q[2]],[s*.46,.18,s*.46]);blocks.push([q[0],q[2],s*.6])};pier(pts[0],w[0]);pier(pts[pts.length-1],w[w.length-1]*.97);if(f.m[0][0]!=='y')pier(pts[1],w[1]);
  for(let i=0;i<pts.length-1;i++)shad.push([pts[i],pts[i+1],(w[i]+w[i+1])/2])}
 await step(.4);
 // ---- the square: a terrace with stairs, colonnades, and a town all around
 const tx=[-17,-7],tz=[-18,-8];box([(tx[0]+tx[1])/2,TER/2,(tz[0]+tz[1])/2],[(tx[1]-tx[0])/2,TER/2,(tz[1]-tz[0])/2]);const NS=12;for(let i=0;i<NS;i++){const h=TER*(NS-i)/NS;box([-12,h/2,tz[1]+.25+i*.5],[2,h/2,.25])}
 for(const s of[-1,1])for(let i=0;i<4;i++)box([-12+s*2.3,TER*(1-i/4)/2+.35,tz[1]+.75+i*1.5],[.25,TER*(1-i/4)/2+.35,.75]);
 const col=(x,z,y0,h,r)=>{const n=20,o=G.p.length/3;for(let j=0;j<2;j++)for(let i=0;i<=n;i++){const a=i/n*6.2832;G.p.push(x+Math.cos(a)*r*(1-.12*j),y0+.3+j*(h-.6),z+Math.sin(a)*r*(1-.12*j));G.n.push(Math.cos(a),0,Math.sin(a));G.d.push(i/n,j,3,0);if(i<n&&!j)G.i.push(o+i,o+i+n+1,o+i+1,o+i+1,o+i+n+1,o+i+n+2)}box([x,y0+.15,z],[r*1.35,.15,r*1.35]);box([x,y0+h-.15,z],[r*1.35,.15,r*1.35])};
 // a row of columns with round arches
 const arcade=(x0,z0,x1,z1,n,h)=>{const L=Math.hypot(x1-x0,z1-z0),sp=L/n,dx=(x1-x0)/L,dz=(z1-z0)/L,al=Math.abs(dx)>.5;for(let i=0;i<=n;i++){const x=x0+dx*sp*i,z=z0+dz*sp*i;col(x,z,0,h,.32);blocks.push([x,z,.5])}
  const M=14;for(let i=0;i<n;i++){const R=sp/2-.35;for(let j=0;j<M;j++){const a0=j/M*Math.PI,a1=(j+1)/M*Math.PI,m=sp*(i+.5),y=h;const f=(a,r)=>[m-Math.cos(a)*r,y+Math.sin(a)*r];for(const s of[-1,1]){const q=[f(a0,R),f(a1,R)],P=[[q[0][0],q[0][1]],[q[1][0],q[1][1]],[q[1][0],h+R+.8],[q[0][0],h+R+.8]].map(([u,v])=>[x0+dx*u-dz*s*.35,v,z0+dz*u+dx*s*.35]);quad(G,P,[-dz*s,0,dx*s],P.map(()=>[0,0,0,0]))}
    const q=[f(a0,R),f(a1,R)],am=(a0+a1)/2,P=[[q[0],-1],[q[1],-1],[q[1],1],[q[0],1]].map(([c,s])=>[x0+dx*c[0]-dz*s*.35,c[1],z0+dz*c[0]+dx*s*.35]);quad(G,P,[Math.cos(am)*dx,-Math.sin(am),Math.cos(am)*dz],P.map(()=>[0,0,0,0]))}}
  const c=[(x0+x1)/2,h+sp/2+.65,(z0+z1)/2];box(c,al?[L/2+.7,.2,.6]:[.6,.2,L/2+.7])};
 arcade(-22,24,20,24,12,3.2);arcade(24,20,24,-2,6,3.2);arcade(-26,18,-26,-30,13,3.2);arcade(-20,-34,4,-34,7,3.4);await step(.6);
 const house=(x,z,a,b,h)=>{box([x,h/2,z],[a,h/2,b]);const o=G.p.length;const rf=rnd()<.6,t=h+Math.min(a,b)*(.5+rnd()*.5);if(rf){const al=a>b,P=al?[[x-a-.3,h,z-b-.3],[x+a+.3,h,z-b-.3],[x+a+.3,h,z+b+.3],[x-a-.3,h,z+b+.3],[x-a-.3,t,z],[x+a+.3,t,z]]:[[x+a+.3,h,z-b-.3],[x+a+.3,h,z+b+.3],[x-a-.3,h,z+b+.3],[x-a-.3,h,z-b-.3],[x,t,z-b-.3],[x,t,z+b+.3]];const F=(I,D)=>{const Q=I.map(i=>P[i]);let n=V.norm(V.cross(V.sub(Q[1],Q[0]),V.sub(Q[2],Q[0])));if(n[1]<0||Math.abs(n[1])<.01&&V.dot(n,V.sub(Q[0],[x,h,z]))<0)n=n.map(v=>-v);quad(G,Q,n,D)};F([0,1,5,4],[[0,0,4,0],[1,0,4,0],[1,1,4,0],[0,1,4,0]]);F([3,2,5,4],[[0,0,4,0],[1,0,4,0],[1,1,4,0],[0,1,4,0]]);F(al?[0,3,4,4]:[0,3,4,4],Array(4).fill([0,0,0,0]));F([1,2,5,5],Array(4).fill([0,0,0,0]))}
  // dark windows as thin boxes
  for(const s of[-1,1])for(let y=1.6;y<h-1;y+=2.6)for(let u=-a+1.2;u<a-.8;u+=2.1)box([x+u,y,z+s*(b+.01)],[.38,.62,.04],5);for(const s of[-1,1])for(let y=1.6;y<h-1;y+=2.6)for(let u=-b+1.2;u<b-.8;u+=2.1)box([x+s*(a+.01),y,z+u],[.04,.62,.38],5)};
 for(let i=0;i<86;i++){const a=i/86*6.2832+rnd()*.05,q=[46,60,78][i%3]+rnd()*9,x=Math.sin(a)*q,z=-Math.cos(a)*q,az=Math.atan2(x,-z),inV=Math.abs(az-.69)<.62;house(x,z,3+rnd()*3.5,3+rnd()*3.5,inV?4+rnd()*4+i%3*1.6:5+rnd()*9+(i%3)*2)}
 for(const[x,z,h]of[[-52,-40,24],[70,30,26],[-20,66,22],[20,-86,15]]){box([x,h/2,z],[2.4,h/2,2.4]);box([x,h+.3,z],[2.9,.3,2.9]);box([x,h+2.4,z],[1.5,1.8,1.5])}
 // the horizon: hills
 {for(let r=0;r<3;r++){const n=90,q=190+r*90,o=G.p.length/3;for(let i=0;i<=n;i++){const a=i/n*6.2832,h=8+r*9+9*Math.sin(a*3+r*2)+6*Math.sin(a*7+r)+3*Math.sin(a*15+r*4);G.p.push(Math.sin(a)*q,-2,-Math.cos(a)*q,Math.sin(a)*(q+24),h,-Math.cos(a)*(q+24));for(let j=0;j<2;j++){G.n.push(-Math.sin(a)*.8,.6,Math.cos(a)*.8);G.d.push(0,0,6,0)}if(i<n){const k=o+i*2;G.i.push(k,k+2,k+1,k+1,k+2,k+3)}}}}
 {const s=420,P=[[-s,0,-s],[s,0,-s],[s,0,s],[-s,0,s]];quad(G,P,[0,1,0],P.map(()=>[0,0,2,0]));const y=TER+.004,Q=[[tx[0],y,tz[0]],[tx[1],y,tz[0]],[tx[1],y,tz[1]],[tx[0],y,tz[1]]];quad(G,Q,[0,1,0],Q.map(()=>[0,0,2,0]))}
 await step(.8);
 const w=new Print(R,{fov:FOV,ratio:RATIO,eye:E}),m4=new THREE.Matrix4().makeRotationFromEuler(new THREE.Euler(pitch,yaw,0,'YXZ')).transpose(),SUN=V.norm([-.35,.72,.62]),X={uRot:{value:new THREE.Matrix3().setFromMatrix4(m4)},uSun:{value:new THREE.Vector3(...SUN)},uM:{value:FIG.map(f=>new THREE.Vector3(f.S[0],f.S[1]-E,f.S[2]))},uB:{value:shad.flatMap(([a,b,q])=>[new THREE.Vector4(...a,q/2),new THREE.Vector4(...b,0)])}},NS2=shad.length;
 const C=VS()+`uniform vec3 uM[3];uniform vec4 uB[${NS2*2}];`,SHD=`
// shadows of the beams on the ground: how close does the line to the sun pass
float shadow(vec3 p){float s=0.;for(int i=0;i<${NS2};i++){vec3 a=uB[i*2].xyz,b=uB[i*2+1].xyz,u=b-a,v=uSun,w=a-p;float A=dot(u,u),B=dot(u,v),D=dot(u,w),F=dot(v,w),q=A-B*B,t=clamp((B*F-D)/max(q,1e-4),0.,1.);vec3 c=a+u*t;float h=dot(c-p,v);if(h<0.)continue;float r=length(c-p-v*h);s=max(s,smoothstep(uB[i*2].w*1.15,uB[i*2].w*.95,r));}return s*.42;}`;
 const FS=SF(C).replace('void main(){\n',SHD+'\nvoid main(){\n').replace('else{ed=line','else if(kind>5.5){k=.34;ed=0.;}else if(kind>4.5){k=.92;}else{ed=line');
 w.mesh(new THREE.SphereGeometry(1100,64,32),w.mat(C+`out vec3 vP;void main(){vP=position;gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);}`,KF(C),{...X,uCutN:{value:0},uCutS:{value:new THREE.Vector3()},uCut:{value:Array(8).fill(new THREE.Vector4())}})).renderOrder=-9;
 const geo=g=>{const b=new THREE.BufferGeometry(),A=(n,a,s)=>b.setAttribute(n,new THREE.BufferAttribute(new Float32Array(a),s));A('position',g.p,3);A('nrm',g.n,3);A('dec',g.d,4);b.setIndex(g.i);return b},add=(g,cut,S)=>{const c=[...(cut||[])];while(c.length<8)c.push(new THREE.Vector4());w.mesh(geo(g),w.mat(SV(C),FS,{...X,uCutN:{value:cut?cut.length:0},uCutS:{value:new THREE.Vector3(...(S||[0,0,0]))},uCut:{value:c}}))};
 add(G);for(const f of first)add(f.g,f.cut,f.S);
 // the light travels slowly: the shadows on the square turn with it. It waits until the entrance is over
 w.anim.push(()=>{const t=w.U.uTime.value*w.U.uRun.value,a=.55*Math.sin(t*.035),c=Math.cos(a),s=Math.sin(a);X.uSun.value.set(SUN[0]*c-SUN[2]*s,SUN[1],SUN[0]*s+SUN[2]*c).normalize()});
 await step(1);
 const hg=(x,z)=>x>tx[0]&&x<tx[1]&&z>tz[0]&&z<tz[1]?TER:x>-14&&x<-10&&z>=tz[1]&&z<tz[1]+NS*.5?TER*(1-(z-tz[1])/(NS*.5)):0;let lastH=0;
 return{world:w,ground:(x,z)=>lastH=hg(x,z),start:{x:0,z:0,yaw,pitch,eye:E},eye:E,fov:FOV,mark:1,far:2400,radius:33,blocks,speed:2.2,name:'impossible',free:(x,z)=>Math.abs(hg(x,z)-lastH)<.55}}
