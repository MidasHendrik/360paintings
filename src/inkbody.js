/* Solid things in flat printed colours with one dark line around them: boats, rowers, rocks, birds. */
import{THREE,COMMON}from'./print.js';import{RNG,clamp,mix}from'./util.js';import{INK}from'./waves.js';
const nrm=v=>{const l=Math.hypot(...v)||1;return[v[0]/l,v[1]/l,v[2]/l]},crs=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],sub=(a,b)=>[a[0]-b[0],a[1]-b[1],a[2]-b[2]];
export const C={wood:[.905,.745,.560],pink:[.880,.690,.580],dark:[.640,.500,.385],mat:[.870,.800,.620],pale:[.93,.88,.78],navy:[.150,.270,.400],blue:[.196,.400,.545],skin:[.925,.800,.690],hair:[.17,.21,.28],white:[.962,.945,.880],line:[.129,.247,.378],rock:[.62,.74,.74],rock2:[-1,0,0],straw:[.83,.72,.47]};
export class Body{constructor(){this.p=[];this.n=[];this.c=[];this.h=[];this.i=[]}
 get k(){return this.p.length/3}
 grid(rows,col,closed,line=1){ // rows of points; normals from the neighbours
  const b=this.k,H=rows.length,W=rows[0].length;for(let j=0;j<H;j++)for(let i=0;i<W;i++){const L=closed?rows[j][(i+W-1)%W]:rows[j][Math.max(0,i-1)],Rr=closed?rows[j][(i+1)%W]:rows[j][Math.min(W-1,i+1)],U=rows[Math.max(0,j-1)][i],D=rows[Math.min(H-1,j+1)][i];this.p.push(...rows[j][i]);this.n.push(...nrm(crs(sub(Rr,L),sub(D,U))));this.c.push(...(typeof col==='function'?col(j/(H-1),i/(W-1),rows[j][i]):col));this.h.push(line)}
  for(let j=0;j<H-1;j++)for(let i=0;i<W-(closed?0:1);i++){const a=b+j*W+i,e=b+j*W+(i+1)%W;this.i.push(a,e,a+W,e,e+W,a+W)}return this}
 tube(P,r,col,line=1,m=6){const rows=[];let up=[0,1,0];for(let i=0;i<P.length;i++){const d=nrm(sub(P[Math.min(P.length-1,i+1)],P[Math.max(0,i-1)]));if(Math.abs(d[1])>.95)up=[1,0,0];const x=nrm(crs(up,d)),y=crs(d,x),R=typeof r==='function'?r(i/(P.length-1)):r;rows.push([...Array(m)].map((_,k)=>{const a=-k/m*Math.PI*2;return[0,1,2].map(j=>P[i][j]+(x[j]*Math.cos(a)+y[j]*Math.sin(a))*R)}))}
  const c=(q)=>[...Array(m)].map(()=>q);rows.unshift(c(P[0]));rows.push(c(P[P.length-1]));const s=this.k;this.grid(rows,col,true,line);for(let j=0;j<m;j++){const d=nrm(sub(P[0],P[1]));this.n.splice((s+j)*3,3,...d);this.n.splice((s+(rows.length-1)*m+j)*3,3,-d[0],-d[1],-d[2])}return this}
 ball(o,r,col,line=1,seg=8){const rows=[];for(let j=0;j<=seg;j++){const a=j/seg*Math.PI;rows.push([...Array(seg+2)].map((_,i)=>{const b=i/(seg+2)*Math.PI*2;return[o[0]+r[0]*Math.sin(a)*Math.cos(b),o[1]+r[1]*Math.cos(a),o[2]+r[2]*Math.sin(a)*Math.sin(b)]}))}const s=this.k;this.grid(rows,typeof col==='function'?col:col,true,line);for(let k=s;k<this.k;k++){const d=nrm([0,1,2].map(j=>(this.p[k*3+j]-o[j])/r[j]));for(let j=0;j<3;j++)this.n[k*3+j]=d[j]}return this}
 box(o,x,y,z,col,line=1){const b=this.k;for(const a of[-1,1])for(const e of[-1,1])for(const f of[-1,1]){const d=[0,1,2].map(j=>x[j]*a+y[j]*e+z[j]*f);this.p.push(o[0]+d[0],o[1]+d[1],o[2]+d[2]);this.n.push(...nrm(nrm(x).map((v,j)=>v*a+nrm(y)[j]*e+nrm(z)[j]*f)));this.c.push(...col);this.h.push(line)}const F=[[0,1,3,2],[4,6,7,5],[0,4,5,1],[2,3,7,6],[0,2,6,4],[1,5,7,3]],s=crs(x,y).reduce((q,v,j)=>q+v*z[j],0)>0;for(const q of F){const[a,c,d,e]=q.map(k=>k+b);s?this.i.push(a,c,d,a,d,e):this.i.push(a,d,c,a,e,d)}return this}
 geometry(){const g=new THREE.BufferGeometry(),b=(a,n)=>new THREE.BufferAttribute(new Float32Array(a),n);g.setAttribute('position',b(this.p,3));g.setAttribute('normal',b(this.n,3));g.setAttribute('aC',b(this.c,3));g.setAttribute('aH',b(this.h,1));g.setIndex(this.i);g.computeBoundingSphere();return g}}
const BV=/*glsl*/`${COMMON}in vec3 aC;in float aH;out vec3 vC,vP,vO,vN;uniform vec4 uRock;uniform vec3 uMid;
float heave(vec2 p){float q=smoothstep(2.5,9.,length(p-uSp.xz));return uRun*uLive*q*(.17*sin(p.x*.22-p.y*.13-uTime*.75)+.1*sin(p.x*.13+p.y*.31+uTime*.53)+.07*sin(p.x*.5+uTime*1.1));}
void main(){vC=aC;vO=position;vec4 m=modelMatrix*vec4(position,1.);vec3 p=m.xyz,n=normalize(mat3(modelMatrix)*normal);vN=n;vec3 r=p-uMid;float a=uRock.x*sin(uTime*.62+uMid.x)*uLive*uRun,b=uRock.y*sin(uTime*.8+uMid.z)*uLive*uRun;r.xy=mat2(cos(a),sin(a),-sin(a),cos(a))*r.xy;r.zy=mat2(cos(b),sin(b),-sin(b),cos(b))*r.zy;p=uMid+r;p.y+=heave(uMid.xz)*uRock.z;vP=p;
#ifdef HULL
 p+=n*(distance(cameraPosition,p)*uCamS.x*2./900.*1.25+.004)*aH;if(aH<.01)p=vec3(0.,-99.,0.);
#endif
 gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`;
const BF=/*glsl*/`${COMMON}${INK}in vec3 vC,vP,vO,vN;out vec4 o;void main(){
#ifdef HULL
 o=vec4(grow(NAVY,spot(vP)),1.);return;
#endif
 vec3 q=vC;if(vC.r<0.){vec3 k=vO;k.y*=.7;float n=vn(k.xy*1.3+k.z*.9)*.6+vn(k.zy*vec2(1.7,2.3)+k.x)*.4,t=clamp(vO.y/5.,0.,1.),m=n+t*.34;q=m<.40?NAVY*1.15:m<.56?vec3(.33,.51,.60):m<.74?vec3(.60,.74,.75):vec3(.90,.90,.80);}
 vec3 c=q*(1.-.10*smoothstep(-.1,-.5,normalize(vN).y));o=vec4(paper(grow(c,spot(vP)),vO.xy*2.+vO.z),1.);}`;
export function put(w,g,M,rock=[0,0,0],mid){const v=mid?new THREE.Vector3(...mid):new THREE.Vector3().setFromMatrixPosition(M);const u={uRock:{value:new THREE.Vector4(...rock,0)},uMid:{value:v}};return[0,1].map(h=>{const m=w.mesh(g,w.mat(BV,BF,u,{side:h?THREE.BackSide:THREE.DoubleSide,defines:h?{HULL:1}:{}}),true);m.matrixAutoUpdate=false;m.matrix.copy(M);m.matrixWorld.copy(M);return m})}
// someone who sits bent over his oar, or lies flat when the wave comes. x: forward
export function rower(b,o,f,r,bent=.8){const at=(x,y,z)=>[o[0]+x*f,o[1]+y,o[2]+z],k=bent;b.tube([at(-.22,.05,0),at(-.18,.34,0),at(.02+.12*k,.62-.16*k,0),at(.26*k+.08,.80-.32*k,0)],t=>.20-.05*Math.abs(t-.45),C.navy,1,8);b.ball(at(.42*k+.12,.98-.44*k,0),[.135,.145,.125],(u,v,p)=>p[0]*f<(o[0]+(.38*k+.10)*f)*1&&p[1]>o[1]+.95-.44*k?C.hair:C.skin,1,8);
 for(const s of[-1,1])b.tube([at(.10*k+.05,.68-.25*k,.15*s),at(.40,.46-.10*k,.24*s),at(.58,.40,.13*s+.1*r)],.055,C.navy,1,5);b.tube([at(-.15,.10,.12),at(.28,.26,.15),at(.52,.03,.13)],.075,C.navy,1,5);b.tube([at(-.15,.10,-.12),at(.28,.26,-.15),at(.52,.03,-.13)],.075,C.navy,1,5)}
/* the boats that brought fresh fish to Edo: long, narrow, with a high sharp bow (after the prints of the Great Wave and of Choshi) */
export function boat(o={}){const b=new Body(),L=12,col=o.col||C.wood,r=RNG(o.seed||3),N=34,half=t=>(t<.5?mix(.62,.98,Math.sin(t*Math.PI)):.98*Math.pow(Math.max(0,1-Math.pow((t-.5)/.5,2.1)),.85))+.015,sheer=t=>.80+1.0*Math.pow(1-t,2.6)+2.6*Math.pow(t,3.7),keel=t=>-.12+.50*Math.pow(1-t,3)+2.75*Math.pow(t,4.7),X=t=>(t-.5)*L;
 const row=t=>{const h=half(t),s=sheer(t),k=Math.min(s-.03,keel(t)),x=X(t),m=mix(k,s,.42);return[[x,s,-h],[x,m,-h*.86],[x,mix(k,s,.10),-h*.42],[x,k,0],[x,mix(k,s,.10),h*.42],[x,m,h*.86],[x,s,h]]},rows=[...Array(N+1)].map((_,i)=>row(i/N));b.grid(rows,(a,c)=>Math.abs(c-.5)<.2?mix3(col,C.dark,.35):col);
 const inn=t=>{const h=half(t),s=sheer(t),k=Math.min(s-.02,keel(t)+.30),x=X(t);return[[x,s,h-.05*Math.min(1,h*6)],[x,mix(k,s,.4),h*.78],[x,k,h*.35],[x,k,-h*.35],[x,mix(k,s,.4),-h*.78],[x,s,-h+.05*Math.min(1,h*6)]]};b.grid([...Array(N+1)].map((_,i)=>inn(i/N)),mix3(col,C.dark,.28),false,0);
 // rail, seams, the closed stern
 for(const s of[-1,1]){b.tube([...Array(N+1)].map((_,i)=>[X(i/N),sheer(i/N)+.02,s*half(i/N)]),.05,col,1,5);b.tube([...Array(N-3)].map((_,i)=>{const t=i/N,q=row(t);return[q[1][0],q[1][1],s*(half(t)*.86+.012)]}),.013,C.line,0,4)}
 {const q=row(0);b.box([X(0)+.02,(sheer(0)+keel(0))/2+.05,0],[.05,0,0],[0,(sheer(0)-keel(0))/2,0],[0,0,half(0)*.92],col)}
 for(const s of[-1,1])b.tube([[X(0)-.1,sheer(0)-.2,s*.42],[X(0)-.35,sheer(0)+.95,s*.46]],.05,col,1,5);b.tube([[X(0)-.33,sheer(0)+.88,-.62],[X(0)-.33,sheer(0)+.88,.62]],.05,col,1,5);b.tube([[X(0)-.22,sheer(0)+.42,-.5],[X(0)-.22,sheer(0)+.42,.5]],.04,col,1,5);
 for(const t of[.1,.24,.38,.52,.66,.8]){const h=half(t)-.04;b.box([X(t),sheer(t)-.18,0],[.09,0,0],[0,.03,0],[0,0,h],mix3(col,C.dark,.15))}
 // mats with fringes over the load in front
 {const m=[];for(let i=0;i<=14;i++){const t=.60+.27*i/14,h=half(t),s=sheer(t);m.push([-1.12,-1.02,-.7,-.3,.3,.7,1.02,1.12].map((z,j)=>[X(t),s+(j===0||j===7?-.10:.07+.17*(1-z*z*.9)+.02*Math.sin(i*2.6+j)),z*h]))}b.grid(m,C.mat);for(let i=0;i<=46;i++){const t=.60+.27*i/46,h=half(t)*1.13,s=sheer(t);for(const z of[-1,1])b.tube([[X(t),s-.02,z*h],[X(t)+.05*(r()-.5),s-.34-.16*r(),z*(h+.02)]],.018,r()<.35?C.line:C.straw,0,4)}for(let i=1;i<9;i++){const t=.60+.27*i/9,h=half(t),s=sheer(t);b.tube([-1.08,-.7,0,.7,1.08].map(z=>[X(t),s+.09+.17*(1-z*z*.9),z*h]),.02,C.line,0,4)}for(const z of[-1,1])b.tube([[X(.58),sheer(.58)+.2,z*half(.58)*.98],[X(.89),sheer(.89)+.22,z*half(.89)*.98]],.045,col,1,5)}
 // rowers in pairs, oars out; one man in front
 const ro=o.rowers??4;for(let i=0;i<ro;i++)for(const s of[-1,1]){const t=.14+i*.115,h=half(t);rower(b,[X(t),sheer(t)-.14,s*h*.46],1,s,o.bent??.95);const a=[X(t)+.55,sheer(t)+.24,s*h*.6],c=[X(t)+.15-.5*r(),-.15+.5*r(),s*(h+1.9)];b.tube([a,[0,1,2].map(k=>mix(a[k],c[k],.65)),c],t=>t<.6?.035:.05,col,1,5);b.box(c,[.10,0,0],[0,.02,0],[0,-.08,.42*s],col)}
 rower(b,[X(.56),sheer(.56)-.1,0],1,0,.6);return b.geometry()}
const mix3=(a,b,t)=>a.map((v,i)=>mix(v,b[i],t));
