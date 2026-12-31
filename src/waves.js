/* Waves as Hokusai drew them, as bodies: a row of cross sections along the crest, foam that ends in claws, and one dark line around everything.
   Sections: [x, z, direction it travels in (degrees, 0 = +x, 90 = +z), height, curl 0..1, foot]. The cross section comes from the outline of the Great Wave itself. */
import{RNG,clamp,mix,smooth,noise}from'./util.js';import{THREE,COMMON}from'./print.js';
// travel, height in units of the height of the crest: from the foot behind, over the crest (7), to the lip (12), under it, and down the hollow to the trough
const CURL=[[-1.95,-.05],[-1.6,.06],[-1.25,.23],[-.92,.46],[-.62,.67],[-.36,.85],[-.15,.96],[0,1],[.13,.99],[.26,.935],[.375,.84],[.47,.72],[.525,.6],[.46,.585],[.365,.655],[.265,.69],[.175,.66],[.11,.58],[.085,.48],[.09,.36],[.13,.24],[.21,.13],[.33,.05],[.5,0],[.8,-.06]],
 SWELL=[[-1.95,-.05],[-1.6,.05],[-1.25,.19],[-.92,.40],[-.62,.63],[-.36,.84],[-.15,.96],[0,1],[.08,.985],[.16,.95],[.24,.90],[.31,.84],[.38,.77],[.44,.70],[.50,.63],[.56,.56],[.62,.49],[.69,.42],[.77,.35],[.86,.28],[.96,.21],[1.08,.145],[1.22,.085],[1.4,.035],[1.7,-.06]];
const cr=(a,b,c,d,t)=>.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t*t*t);
const line=(K,x,j)=>{const n=K.length-1,f=clamp(x)*n,i=Math.min(n-1,Math.floor(f)),g=k=>K[clamp(k,0,n)][j];return cr(g(i-1),g(i),g(i+1),g(i+2),f-i)};
const nrm=v=>{const l=Math.hypot(...v)||1;return[v[0]/l,v[1]/l,v[2]/l]},crs=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
/* one wave. o: k (sections), foam(s,u,S) > 0 where there is foam, step, wide (stretch of the profile), seed, lump (thickness of the foam) */
export function shape(o){const K=o.k,rnd=o.seed||1;let L=0;for(let i=1;i<K.length;i++)L+=Math.hypot(K[i][0]-K[i-1][0],K[i][1]-K[i-1][1]);const ns=Math.max(12,Math.round(L/(o.step||.4))),nu=o.nu||60,W=o.wide||1,pos=new Float32Array((ns+1)*(nu+1)*3),V=new Float32Array((ns+1)*(nu+1)),F=new Float32Array((ns+1)*(nu+1));
 let sec=[...Array(ns+1)].map((_,i)=>[0,1,2,3,4,5].map(j=>line(K,i/ns,j)));for(let n=Math.round(2.4*Math.pow((o.smooth??1.1)/(L/ns),2));n>0;n--)sec=sec.map((v,i)=>i&&i<ns?v.map((q,j)=>(sec[i-1][j]+2*q+sec[i+1][j])/4):v);
 for(let i=0;i<=ns;i++){const s=i/ns,[x,z,a,H,C,y0]=sec[i],fx=Math.cos(a*Math.PI/180),fz=Math.sin(a*Math.PI/180),k=clamp(C);let v=0,p=null;for(let j=0;j<=nu;j++){const u=j/nu,c=j/nu;let t=mix(line(SWELL,c,0),line(CURL,c,0),k)*W;if(t<0)t*=o.back||1;let h=mix(line(SWELL,c,1),line(CURL,c,1),k);
   const hh=Math.max(0,H),f=o.foam(s,u,s*L),e=(j*1.0+i*(nu+1));t*=hh;h*=hh;const q=[x+fx*t,y0+h,z+fz*t];if(p)v+=Math.hypot(q[0]-p[0],q[1]-p[1],q[2]-p[2]);p=q;pos.set(q,e*3);V[e]=v;F[e]=f}
  const vc=V[i*(nu+1)+Math.round(nu*.29)];for(let j=0;j<=nu;j++)V[i*(nu+1)+j]-=vc}
 const nor=new Float32Array(pos.length),P=(i,j)=>{const e=(clamp(i,0,ns)*(nu+1)+clamp(j,0,nu))*3;return[pos[e],pos[e+1],pos[e+2]]},sub=(a,b)=>[a[0]-b[0],a[1]-b[1],a[2]-b[2]];
 const norms=()=>{for(let i=0;i<=ns;i++)for(let j=0;j<=nu;j++)nor.set(nrm(crs(sub(P(i,j+1),P(i,j-1)),sub(P(i+1,j),P(i-1,j)))),(i*(nu+1)+j)*3)};norms();
 {let m=0;for(let i=0;i<=ns;i++)m+=nor[(i*(nu+1)+Math.round(nu*.29))*3+1];if(m<0){for(let i=0;i<nor.length;i++)nor[i]*=-1;o._flip=1}}
 // foam lies on the water: a thick, lumpy layer
 {const lump=o.lump??.32,np=pos.slice();for(let e=0;e<V.length;e++){const f=smooth(-.005,.05,F[e])*lump*(.5+.8*(.5+noise(pos[e*3]*.42+rnd,pos[e*3+1]*.42,pos[e*3+2]*.42))+.25*noise(pos[e*3]*1.1+rnd,pos[e*3+1]*1.1,pos[e*3+2]*1.1))*smooth(0,1.2,pos[e*3+1]);for(let c=0;c<3;c++)np[e*3+c]+=nor[e*3+c]*f}pos.set(np);norms();if(o._flip)for(let i=0;i<nor.length;i++)nor[i]*=-1}
 const uv=new Float32Array(V.length*2),ix=[];for(let i=0;i<=ns;i++)for(let j=0;j<=nu;j++){const e=i*(nu+1)+j;uv[e*2]=i/ns;uv[e*2+1]=j/nu;if(i<ns&&j<nu)o._flip?ix.push(e,e+nu+1,e+1,e+1,e+nu+1,e+nu+2):ix.push(e,e+1,e+nu+1,e+1,e+nu+2,e+nu+1)}
 const at=(s,u)=>{const a=clamp(s)*ns,b=clamp(u)*nu,i=Math.min(ns-1,Math.floor(a)),j=Math.min(nu-1,Math.floor(b)),x=a-i,y=b-j,g=(A,c)=>{const e=i*(nu+1)+j,n=nu+1;return(A[e*3+c]*(1-x)+A[(e+n)*3+c]*x)*(1-y)+(A[(e+1)*3+c]*(1-x)+A[(e+n+1)*3+c]*x)*y};return{p:[g(pos,0),g(pos,1),g(pos,2)],n:nrm([g(nor,0),g(nor,1),g(nor,2)])}};
 let mH=0,mi=0;for(let i=0;i<=40;i++){const h=line(K,i/40,3);if(h>mH){mH=h;mi=i/40}}const a=line(K,mi,2)*Math.PI/180;
 return{o,ns,nu,pos,nor,uv,V,F,ix,L,at,H:mH,y0:line(K,mi,5),dir:[Math.cos(a),0,Math.sin(a)]}}
// ---- claws. A finger that runs out and curls in at the end; three to five of them on one stem
export function claw(seed,rich=1,mir=0){const r=RNG(seed),pos=[],nor=[],sh=[],ix=[],N=rich?8:6,M=rich?5:4;
 const finger=(b,d,c,len,w,turn)=>{ // b start, d direction, c towards which it curls
  let p=b.slice(),base=pos.length/3;const side=nrm(crs(d,c));for(let i=0;i<=N;i++){const t=i/N,th=turn*Math.pow(t,1.75),D=[0,1,2].map(k=>d[k]*Math.cos(th)+c[k]*Math.sin(th)),In=[0,1,2].map(k=>-d[k]*Math.sin(th)+c[k]*Math.cos(th)),R=w*(1-.86*Math.pow(t,1.5))*(1+.18*Math.sin(t*9+seed));for(let j=0;j<M;j++){const a=j/M*Math.PI*2,x=Math.cos(a),y=Math.sin(a),n=[0,1,2].map(k=>side[k]*x*.8+In[k]*y);pos.push(...[0,1,2].map(k=>p[k]+(side[k]*x*1.05+In[k]*y*.72)*R));nor.push(...nrm(n));sh.push(y*(.35+.65*t))}
   if(i<N){const st=len/N*(1-.35*t);p=[0,1,2].map(k=>p[k]+D[k]*st);for(let j=0;j<M;j++){const e=base+i*M+j,f=base+i*M+(j+1)%M;ix.push(e,f,e+M,f,f+M,e+M)}}}
  const e=pos.length/3;pos.push(...p);nor.push(...d);sh.push(0);for(let j=0;j<M;j++)ix.push(e-M+j,e-M+(j+1)%M,e)};
 const n=rich?3+Math.floor(r()*2):3;finger([0,-.25,0],[0,1,0],nrm([r()-.5,0,.8]),.55,.21,.4);
 for(let i=0;i<n;i++){const a=(i/(n-1)-.5)*1.9+(r()-.5)*.35,d=nrm([Math.sin(a),Math.cos(a),(r()-.35)*.5]),s=(a>0?1:-1)*(r()<.75?1:-1),c0=nrm([s*.9,-.1,(r()-.55)*.9]),k=c0[0]*d[0]+c0[1]*d[1]+c0[2]*d[2],c=nrm([0,1,2].map(j=>c0[j]-d[j]*k));finger([Math.sin(a)*.10,.16+.1*r(),0],d,c,.85+.42*r(),.105+.03*r(),2.9+.9*r())}
 if(mir)for(let i=0;i<pos.length;i+=3){pos[i]*=-1;nor[i]*=-1}if(!mir){for(let i=0;i<ix.length;i+=3){const t=ix[i];ix[i]=ix[i+1];ix[i+1]=t}}return{pos,nor,sh,ix}}
// where the claws stand: along the edge of the foam, pointing the way the water falls, with more rows further back
export function fringe(w,o={}){const r=RNG(o.seed||7),out=[],{ns,nu,F}=w,G=(i,j)=>F[clamp(i,0,ns)*(nu+1)+clamp(j,0,nu)],size=o.size||1,sp=o.space||.55,put=(s,u,g,sc,lift,row)=>{const q=w.at(s,u);if(q.p[1]<w.y0+.12*0-.2)return;const a=w.at(s,u+.012).p,b=w.at(s,u-.012).p,Tu=nrm([a[0]-b[0],a[1]-b[1],a[2]-b[2]]),c=w.at(s+.006,u).p,d=w.at(s-.006,u).p,Ts=nrm([c[0]-d[0],c[1]-d[1],c[2]-d[2]]),k=(r()-.5)*.9,y=[0,1,2].map(i=>(Tu[i]*g[1]+Ts[i]*(g[0]+k))),Y=nrm([y[0]+q.n[0]*lift,y[1]+q.n[1]*lift-.12*lift,y[2]+q.n[2]*lift]),X=nrm(crs(Y,q.n)),Z=crs(X,Y);out.push({p:[0,1,2].map(i=>q.p[i]-Y[i]*.12*sc),X,Y,Z,s:sc,ph:r(),v:Math.floor(r()*8),row})};
 for(let i=0;i<=ns;i++)for(let j=1;j<nu;j++){const f=G(i,j);if(f<=0)continue;const e=i*(nu+1)+j,du=w.V[e+1]-w.V[e-1]||1e-3,ds=2*w.L/ns,gu=(G(i,j+1)-G(i,j-1))/du,gs=(G(i+1,j)-G(i-1,j))/ds,l=Math.hypot(gu,gs);if(l<1e-6)continue;const d=f/l,cell=ds*du/4,g=[-gs/l,-gu/l];if(d>(o.deep||2.2)*size||f>(o.fmax||.13))continue;if(w.pos[e*3+1]<w.y0+.25)continue;
  // dense at the edge, thinner further in
  const h=clamp((w.pos[e*3+1]-w.y0)/w.H),n=cell/(sp*sp*size*size)*(d<.6*size?1.5:.62*(1-d/((o.deep||2.2)*1.05*size))*(o.thin||1));let c=Math.floor(n+r());while(c-->0)put((i+r()-.5)/ns,(j+r()-.5)/nu,g,size*(d<.6*size?1:.72)*(.62+.6*r())*(.62+.5*h),d<.6*size?.75:.42,d<.6*size?0:1)}
 for(const[s0,s1,u0,u1,n,sc,lift]of o.big||[])for(let i=0;i<n;i++)put(mix(s0,s1,(i+r())/n),mix(u0,u1,r()),[(r()-.5)*.8,1],sc*(.7+.6*r()),lift,0);
 return out}
// ---- shaders. Everything of one wave leans together
export const INK=/*glsl*/`
const vec3 NAVY=vec3(.129,.247,.378),BLUE=vec3(.196,.400,.545),PALE=vec3(.735,.845,.835),WHITE=vec3(.962,.945,.880);
uniform sampler2D uFoam;
vec3 paper(vec3 c,vec2 p){return c*(1.+.05*(vn(p*vec2(3.,31.))+vn(p*vec2(47.,9.))-1.));}
// one field, four thresholds: navy always lies inside blue, blue inside pale, as the blocks were printed over each other
vec3 stroke(vec2 q,float lift){vec2 w=q+vec2(0.,.55*vn(q*vec2(.13,.35)+3.)+.22*vn(q*vec2(.5,.9)));
 float f=vn(vec2(w.x*.27,w.y*1.35))*.66+.34*vn(vec2(w.x*.6+9.,w.y*2.9))+.035*(vn(q*vec2(2.,16.))-.5)-lift;float e=clamp(fwidth(f)*.8,.0015,.06);
 vec3 c=WHITE;c=mix(c,PALE,smoothstep(.40-e,.40+e,f));c=mix(c,BLUE,smoothstep(.50-e,.50+e,f));c=mix(c,NAVY,smoothstep(.575-e,.575+e,f+.05*(vn(w*vec2(.7,2.))-.5)));return c;}
// the ribs in the hollow, with drops that are drawn up
vec3 ribs(vec2 a,vec2 dr,float dense){float s=a.x+.42*sin(a.y*.35)+.25*vn(a*vec2(.6,.5)),e=fwidth(s)*1.1+.004,b=fract(s),w=(.24+.20*vn(vec2(floor(s)*7.,a.y*.35)))*smoothstep(-.1,.35,vn(vec2(floor(s)*3.7,a.y*.22))+.2);vec3 c=mix(NAVY,BLUE,smoothstep(.0,e,b)*smoothstep(w+e,w,b));
 for(int k=0;k<2;k++){vec2 g=vec2(dr.x,dr.y+uTime*.35*uLive*uRun)*(k<1?1.7:3.9)+float(k)*7.3,i=floor(g),f=fract(g)-.5;float h=h1(i+7.),r=(k<1?.15:.13)+.17*h1(i+3.);f+=(vec2(h1(i+1.),h1(i+2.))-.5)*.5;f.y*=.9;float an=atan(f.y,f.x);r*=1.+.22*sin(an*3.+h*20.)+.12*sin(an*5.+h*9.);float ew=fwidth(length(f))+.01;c=mix(c,WHITE,step(1.-dense*(k<1?.42:.36),h)*smoothstep(r+ew,r-ew,length(f))*smoothstep(1.6,.5,ew*6.));}return c;}
// Fuji at sea, Choshi: navy at the top runs out through blue and pale into white, cut by thin lines that follow the pull of the water
vec3 lines(vec2 a,float t){float n=vn(vec2(a.x*1.7,a.y*.12))*.5;vec3 c=mix(NAVY,BLUE,smoothstep(.12,.34,t+n*.35-.1));c=mix(c,PALE,smoothstep(.34,.58,t+n*.4-.12));c=mix(c,WHITE,smoothstep(.6,.85,t+n*.3-.1));
 for(int k=0;k<2;k++){float s=a.x*(k<1?2.1:3.7)+.22*vn(vec2(a.x*.5,a.y*.3))+float(k)*.37,i=floor(s),f=abs(fract(s)-.5),h=h1(vec2(i,3.+float(k))),v=vn(vec2(i*5.1,a.y*.33+h*9.)),w=.12*smoothstep(.32,.55,v),e=fwidth(s);float l=smoothstep(w+e,w-e*.2,f)*step(.001,w)*smoothstep(.9,.35,e);c=mix(c,t+n*.35<.30?BLUE*1.12:NAVY,l);}return c;}
`;
const SWAY=/*glsl*/`uniform vec3 uDir;uniform vec4 uLean;
float heave(vec2 p){float q=smoothstep(2.5,9.,length(p-uSp.xz));return uRun*uLive*q*(.17*sin(p.x*.22-p.y*.13-uTime*.75)+.1*sin(p.x*.13+p.y*.31+uTime*.53)+.07*sin(p.x*.5+uTime*1.1));}
vec3 sway(vec3 p){float up=clamp((p.y-uLean.x)/uLean.y,0.,1.3),t=uTime*.42+uLean.w,k=up*up*uLean.z*uLive*uRun;p+=uDir*k*sin(t);p.y-=k*.45*(.5+.5*sin(t));p.y+=heave(p.xz);return p;}
`;
const WV=/*glsl*/`${COMMON}${SWAY}in float aV,aF;out vec2 vUv;out vec3 vP,vN,vO;out float vV,vFo;uniform float uL;void main(){vUv=uv;vV=aV;vFo=aF;vec4 m=modelMatrix*vec4(position,1.);vO=position;vec3 p=sway(m.xyz);vP=p;vN=normalize(mat3(modelMatrix)*normal);
#ifdef HULL
 float d=distance(cameraPosition,p);p+=vN*(d*uCamS.x*2./uRes.y*uRes.y/900.*1.7+.012);
#endif
 gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`;
const WF=/*glsl*/`${COMMON}${INK}in vec2 vUv;in vec3 vP,vN,vO;in float vV,vFo;out vec4 o;uniform vec3 uDir;uniform float uL,uSty,uDense;uniform vec2 uFace;uniform float uFill;void main(){
#ifdef HULL
 o=vec4(grow(NAVY,spot(vP)),1.);return;
#endif
 float S=vUv.x*uL,t=clamp((vUv.y-uFace.x)/(uFace.y-uFace.x),0.,1.);vec2 A=vec2(S*.62,vV);vec3 c;
 if(uSty<.5){vec3 sd=vec3(-uDir.z,0.,uDir.x);c=ribs(A,vec2(dot(vP,sd),vV),0.);}else if(uSty<1.5)c=stroke(vec2(S*.8+vV*.4,vV*1.05-S*.12-uTime*.05*uRun),uDense-.05*t);else c=lines(A*vec2(1.3,1.),t);
 if(vUv.y<.27)c=lines(vec2(S*.8,vV),clamp((.24-vUv.y)/.21,0.,1.));
 // foam: white, with his own claws drawn on it near the edge, and pale washes
 vec3 w=abs(normalize(vN));vec2 fu=w.y>.72?vO.xz:w.z>w.x?vO.xy:vO.zy;float n=vn(vec2(S*1.4,vV*1.4)),f=vFo+.035*(n-.5)+.02*(vn(vec2(S*4.,vV*4.))-.5),e=fwidth(f)+1e-4;
 vec3 fo=WHITE;float wash=vn(fu*.33+4.)*.6+vn(fu*.9)*.4;fo=mix(fo,PALE,smoothstep(.60,.615,wash)*smoothstep(uFill+.06,uFill-.02,f)*.85);
 vec3 tx=texture(uFoam,fu*.2).rgb;fo=mix(fo,tx,smoothstep(uFill+.06*n+.006,uFill+.06*n,f));
 float ln=smoothstep(e*2.2,e*.9,abs(f));c=mix(c,fo,smoothstep(-e*.5,e*.5,f));c=mix(c,NAVY,ln*.9);
 float d=distance(vP,cameraPosition);o=vec4(paper(grow(c,spot(vP)),fu*.6),1.);}`;
const CV=/*glsl*/`${COMMON}${SWAY}in vec3 iX,iY,iZ,iP;in vec3 iS;in float aSh;out vec3 vP;out float vSh,vD;void main(){vec3 q=position;
 // the fingers open and close
 float t=uTime*1.15+iS.y*6.28,b=.16*sin(t)*uLive*uRun*smoothstep(.1,1.2,q.y);q.xz+=vec2(sin(t*.7),cos(t*.9))*b*q.y*.5;q.y*=1.+.05*sin(t*1.3)*uLive*uRun;vec3 n=iX*normal.x+iY*normal.y+iZ*normal.z;vec3 l=iP+(iX*q.x+iY*q.y+iZ*q.z)*iS.x;vec4 m=modelMatrix*vec4(l,1.);vec3 p=sway(m.xyz);vP=p;vSh=aSh;vD=iS.z;
#ifdef HULL
 float d=distance(cameraPosition,p);p+=normalize(mat3(modelMatrix)*n)*min(d*uCamS.x*2./900.*1.35+.008,.16*iS.x);
#endif
 gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`;
const CF=/*glsl*/`${COMMON}${INK}in vec3 vP;in float vSh,vD;out vec4 o;void main(){
#ifdef HULL
 o=vec4(grow(NAVY,spot(vP)),1.);return;
#endif
 float e=fwidth(vSh)+.01;vec3 c=mix(WHITE,PALE,smoothstep(.22-e,.22+e,vSh));o=vec4(paper(grow(c,spot(vP)),vP.xy*.6),1.);}`;
// drops on the water of the hollow: round, whatever the bend of the surface; they are drawn up, as the wave draws up the sea
const DV=/*glsl*/`${COMMON}${SWAY}in vec3 iX,iY,iZ,iP;in vec3 iS;out vec3 vP;void main(){float t=fract(uTime*.05*uLive+iS.y),a=atan(position.y,position.x),r=iS.x*(1.+.20*sin(a*2.+iS.y*40.)+.15*sin(a*3.+iS.y*70.)+.05*sin(a*5.+iS.z*9.))*mix(1.,smoothstep(0.,.12,t)*smoothstep(1.,.88,t),uRun);vec3 l=iP+(iX*position.x+iY*position.y*1.12)*r+iZ*(.05+.02*iS.z)+iY*(t-iS.y)*1.3*uRun;vec4 m=modelMatrix*vec4(l,1.);vec3 p=sway(m.xyz);vP=p;gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`,DF=/*glsl*/`${COMMON}${INK}in vec3 vP;out vec4 o;void main(){o=vec4(grow(WHITE,spot(vP)),1.);}`;
/* put waves into the world. place: list of {m: matrix, lean, ph}, so that one shape can stand in more places */
export class Sea{constructor(world,X){this.w=world;this.X=X;this.claws=[...Array(8)].map((_,i)=>claw(31+(i>>1)*17,1,i&1));this.low=[...Array(8)].map((_,i)=>claw(31+(i>>1)*17,0,i&1));this.solid=[]}
 add(w,o={}){const g=new THREE.BufferGeometry(),b=(a,n)=>new THREE.BufferAttribute(a instanceof Float32Array?a:new Float32Array(a),n);g.setAttribute('position',b(w.pos,3));g.setAttribute('normal',b(w.nor,3));g.setAttribute('uv',b(w.uv,2));g.setAttribute('aV',b(w.V,1));g.setAttribute('aF',b(w.F,1));g.setIndex(w.ix);g.computeBoundingSphere();g.boundingSphere.radius+=1.5;
  const fr=o.claws===false?[]:fringe(w,o),mk=low=>(low?this.low:this.claws).map((c,v)=>{const l=fr.filter(f=>(low?(f.v&1)*3:f.v)===v),G=new THREE.InstancedBufferGeometry(),I=(k,n)=>new THREE.InstancedBufferAttribute(new Float32Array(l.flatMap(k)),n);G.setAttribute('position',b(c.pos,3));G.setAttribute('normal',b(c.nor,3));G.setAttribute('aSh',b(c.sh,1));G.setIndex(c.ix);G.setAttribute('iX',I(f=>f.X,3));G.setAttribute('iY',I(f=>f.Y,3));G.setAttribute('iZ',I(f=>f.Z,3));G.setAttribute('iP',I(f=>f.p,3));G.setAttribute('iS',I(f=>[f.s,f.ph,f.row],3));G.instanceCount=l.length;G.boundingSphere=g.boundingSphere;return G}).filter(G=>G.instanceCount),near=o.low?[]:mk(false),inst=mk(true);
  let dr=null;if(o.drops){const r=RNG(77),l=[];for(let k=0;k<o.drops*9&&l.length<o.drops;k++){const a=r(),u=mix(.40,.95,r()),j=Math.min(w.ns,Math.round(a*w.ns))*(w.nu+1)+Math.round(u*w.nu);if(w.F[j]>-.012||w.pos[j*3+1]<w.y0+.2)continue;if(r()>.5+.5*clamp(.5+noise(w.V[j]*.35,a*w.L*.9)*1.6))continue;const q=w.at(a,u),b=w.at(a,u-.01).p,Y=nrm([0,1,2].map(i=>b[i]-q.p[i])),X=nrm(crs(Y,q.n));l.push([q.p,X,Y,q.n,[mix(.035,.21,Math.pow(r(),2.6))*(o.dsize||1),r(),r()]])}
   dr=new THREE.InstancedBufferGeometry();const p=[0,0,0],ix=[];for(let i=0;i<18;i++){p.push(Math.cos(i*Math.PI/9),Math.sin(i*Math.PI/9),0);ix.push(0,i+1,(i+1)%18+1)}dr.setAttribute('position',b(p,3));dr.setIndex(ix);['iP','iX','iY','iZ','iS'].forEach((n,k)=>dr.setAttribute(n,new THREE.InstancedBufferAttribute(new Float32Array(l.flatMap(q=>q[k])),3)));dr.instanceCount=l.length;dr.boundingSphere=g.boundingSphere}
  for(const p of o.place||[{}]){const M=p.m||new THREE.Matrix4(),d=new THREE.Vector3(...w.dir).transformDirection(M),sc=new THREE.Vector3().setFromMatrixScale(M).y,y0=new THREE.Vector3(0,w.y0,0).applyMatrix4(M).y;
   const u={...this.X,uDir:{value:d},uLean:{value:new THREE.Vector4(y0,w.H*sc,(o.lean??.055)*w.H*sc,p.ph||0)},uL:{value:w.L},uSty:{value:o.style||0},uDense:{value:o.dense??1},uFill:{value:o.fill??.046},uFace:{value:new THREE.Vector2(...(o.face||[.5,1]))}},put=(G,vs,fs,hull,side)=>{const m=this.w.mesh(G,this.w.mat(vs,fs,u,{side,defines:hull?{HULL:1}:{}}),true);m.matrixAutoUpdate=false;m.matrix.copy(M);m.matrixWorld.copy(M);return m};
   if(dr){const q=this.w.mesh(dr,this.w.mat(DV,DF,u),true);q.matrixAutoUpdate=false;q.matrix.copy(M);q.matrixWorld.copy(M)}
   const flip=M.determinant()<0;put(g,WV,WF,0,THREE.DoubleSide);put(g,WV,WF,1,THREE.BackSide);const A=[],B=[];for(const[L,T]of[[near,A],[inst,B]])for(const G of L)T.push(put(G,CV,CF,0,THREE.DoubleSide),put(G,CV,CF,1,THREE.BackSide));
   // far away the claws are simpler, further still there are none: the foam that is drawn on the wave is enough
   if(B.length){const c=g.boundingSphere.center.clone().applyMatrix4(M),R=g.boundingSphere.radius*sc,sz=(o.size||1)*sc;this.w.anim.push((t,dt,cam)=>{const d=cam.position.distanceTo(c)-R*.8,n=A.length&&d<16*sz;for(const m of A)m.visible=n;for(const m of B)m.visible=!n&&d<62*sz})}
   if(o.solid!==false)this.solid.push([w,M,flip])}return fr.length}
 /* what you can stand on: per cell all surfaces that look up and are not inside a wave */
 floors(sea,R=64,st=.4){const n=Math.ceil(2*R/st),L=new Array(n*n);const v=new THREE.Vector3();for(const[w,M]of this.solid){const P=new Float32Array(w.pos.length);for(let i=0;i<P.length;i+=3){v.set(w.pos[i],w.pos[i+1],w.pos[i+2]).applyMatrix4(M);P[i]=v.x;P[i+1]=v.y;P[i+2]=v.z}const hit=new Map();
   for(let t=0;t<w.ix.length;t+=3){const[a,b,c]=[w.ix[t]*3,w.ix[t+1]*3,w.ix[t+2]*3],x0=Math.min(P[a],P[b],P[c]),x1=Math.max(P[a],P[b],P[c]),z0=Math.min(P[a+2],P[b+2],P[c+2]),z1=Math.max(P[a+2],P[b+2],P[c+2]),D=(P[b+2]-P[c+2])*(P[a]-P[c])+(P[c]-P[b])*(P[a+2]-P[c+2]);if(Math.abs(D)<1e-9)continue;for(let i=Math.max(0,Math.ceil((x0+R)/st));i<n&&i*st-R<=x1;i++)for(let j=Math.max(0,Math.ceil((z0+R)/st));j<n&&j*st-R<=z1;j++){const x=i*st-R+.0013,z=j*st-R+.0017,l=((P[b+2]-P[c+2])*(x-P[c])+(P[c]-P[b])*(z-P[c+2]))/D,m=((P[c+2]-P[a+2])*(x-P[c])+(P[a]-P[c])*(z-P[c+2]))/D;if(l<0||m<0||l+m>1)continue;const y=P[a+1]*l+P[b+1]*m+P[c+1]*(1-l-m),k=j*n+i;hit.has(k)?hit.get(k).push(y):hit.set(k,[y])}}
   for(const[k,h]of hit){h.sort((a,b)=>b-a);(L[k]||(L[k]=[])).push(h)}}
  const list=(i,j)=>{const x=i*st-R,z=j*st-R,b=sea(x,z),W=L[j*n+i];if(!W)return[b];const c=[b];for(const h of W)for(let q=0;q<h.length;q+=2)c.push(h[q]);return c.filter(y=>!W.some(h=>{let k=0;for(const q of h)if(q>y+.02)k++;return k&1}))};
  const cache=new Map();return(x,z)=>{const i=Math.round((x+R)/st),j=Math.round((z+R)/st);if(i<0||j<0||i>=n||j>=n)return[sea(x,z)];const k=j*n+i;let c=cache.get(k);if(!c){c=list(i,j);cache.set(k,c)}return c}}}
