// Hands of fire. Metres. No place, no ground: a black void in which only the paint itself exists, and moves.
// Nine hands of fire. Nothing is solid: a skeleton that nobody sees gives the fire its shape, and the fire itself is a volume you look through. Every joint stays on the line of sight it had in the painting, so from the painter's spot they fall together into the picture.
// Seven of them move slowly and sensually, two are in pain.
import{RNG,V,clamp,mix,smooth,noise,mesh,scatter}from'../util.js';import{Print,THREE,COMMON,tex}from'../print.js';import{load}from'../stage.js';import S from'./stage_hands.js';
const O=globalThis.__opt||{},{W,H}=S,FOV=50,F=H/2/Math.tan(FOV*Math.PI/360),HZ=1230,E=3,SH=1-2*HZ/H,NB=512,at=(x,y,d)=>[(x-W/2)/F*d,E+(HZ-y)/F*d,-d],V3=THREE.Vector3,UP=[0,1,0];
const bin=async n=>typeof ASSETS!=='undefined'?Uint8Array.from(atob(ASSETS[n].split(',')[1]),c=>c.charCodeAt(0)).buffer:(await fetch('/world/'+n)).arrayBuffer();
const SHELLS=O.shells||18;
const PAINT=/*glsl*/`uniform sampler2D uPic;uniform highp sampler2D uBones;uniform float uPulse,uK,uFire1,uLine;uniform vec3 uPlayer;
// the photo of the painting has grey blacks. In the void black is black
float edge(vec3 n,vec3 p){return mix(1.,mix(.10,1.10,smoothstep(.08,.80,dot(n,normalize(normalize(cameraPosition-p)+vec3(.08,.16,0.)))*.62+.38*abs(dot(n,normalize(cameraPosition-p))))),uRun);}
vec3 deep(vec3 c){vec3 k=vec3(.104,.096,.092);return mix(c,max(c-k,0.)*vec3(1.13,1.12,1.12),uRun);}
vec3 show(vec3 own,vec3 s){return mix(texture(uPic,s.xy).rgb,own,max(uRun,1.-inside(s)));}
mat4 bone(float i){int k=int(i)*3;vec4 a=texelFetch(uBones,ivec2(k,0),0),b=texelFetch(uBones,ivec2(k+1,0),0),c=texelFetch(uBones,ivec2(k+2,0),0);return mat4(a.x,b.x,c.x,0.,a.y,b.y,c.y,0.,a.z,b.z,c.z,0.,a.w,b.w,c.w,1.);}
mat4 skin(vec3 i,vec3 w){return bone(i.x)*w.x+bone(i.y)*w.y+bone(i.z)*w.z;}
float vn3(vec3 p){float z=floor(p.z),f=fract(p.z);f=f*f*(3.-2.*f);return mix(vn(p.xy+z*17.3),vn(p.xy+(z+1.)*17.3),f);}
// heat travels through the hands, up and outward
float heat(vec3 p){return vn3(vec3(p.x*1.7+p.z*1.3,p.y*1.5-uTime*.75,p.z*1.1+uTime*.21));}
`;
const AIR_V=COMMON+`out vec3 vP;void main(){vP=position+cameraPosition;gl_Position=projectionMatrix*viewMatrix*vec4(vP,1.);}`;
const AIR_F=COMMON+PAINT+`in vec3 vP;out vec4 o;void main(){vec3 s=spot(vP);vec3 v=vec3(.012,.008,.010);vec3 k=texture(uPic,s.xy).rgb;/* the dark ground falls away first, from the edges inward; what burns stays longest */float l=smoothstep(.10,.62,max(k.r,max(k.g,k.b))),e=min(min(s.x,1.-s.x),min(s.y,1.-s.y)),q=.42*l+.16*smoothstep(0.,.25,e)+.12*vn(s.xy*vec2(9.,18.));vec3 c=mix(k,v,max(smoothstep(q,q+.26,uRun*.98+.02*step(.001,uRun)),1.-inside(s)));o=vec4(grow(c,s),1.);}`;
// everything that burns is added up in a buffer of its own, nearer fire weighs more, so nothing needs to be sorted and nothing is solid
const OUT=`layout(location=0) out vec4 o0;layout(location=1) out vec4 o1;void burn(vec3 c,float a,float z){a=clamp(a,0.,.97)*smoothstep(.25,1.1,z);if(a<.002)discard;float w=clamp(pow(4./(z+.6),7.),1e-4,2e3);o0=vec4(c*a*w,a);o1=vec4(a*w,0.,0.,a);}
// pigment of the painting as heat: black, brown, dark red, brick, orange, pale, cream
vec3 hot(float t){vec3 c=mix(vec3(.02,.006,.004),vec3(.20,.045,.024),smoothstep(0.,.22,t));c=mix(c,vec3(.52,.115,.052),smoothstep(.18,.42,t));c=mix(c,vec3(.85,.29,.11),smoothstep(.38,.64,t));c=mix(c,vec3(.98,.58,.25),smoothstep(.62,.86,t));return mix(c,vec3(1.,.87,.66),smoothstep(.86,1.12,t));}
uniform highp sampler3D uN;float fire(vec3 q){return texture(uN,q).r;}
`;
// the volume: the skin of the hand again and again, each time further out and higher, eaten away more and more
const BO_V=COMMON+PAINT+`in vec3 col,bi,bw,flow;in float front;in float big,end;uniform highp sampler3D uN;out vec3 vC,vR,vN,vP;out float vW,vH,vZ,vL,vE;uniform float uSH;void main(){mat4 m=skin(bi,bw);float h=(float(gl_InstanceID)+.9*fract(sin(dot(position,vec3(12.9,78.2,37.7)))*43758.5)*step(2.,float(gl_InstanceID)))/(uSH-.1);vR=position;vC=col;vW=front;vH=h;vec3 n=normalize(mat3(m)*normal),p=(m*vec4(position,1.)).xyz;
 // the fire leaves the skin outward and then rises; how far differs from place to place and all the time
 float g=textureLod(uN,vec3(position.xz*.55+position.y*.21,position.y*.33-uTime*.30),0.).r,k=smoothstep(.30,.80,g)*(.75+.8*uPulse);float up=max(0.,n.y);
 vec3 d=normalize(mat3(m)*flow);float L=big*(.25+.95*k);float hp=pow(h,1.35);p+=n*(h*.050-.022)*mix(.7,1.2,k)*big/.2+(vec3(0.,1.,0.)+d*.38)*L*hp*(.45+.65*up);
 float t=uTime*2.1;p.x+=hp*L*.45*sin(p.y*5.5-t*1.7+position.z*4.);p.z+=hp*L*.45*sin(p.y*4.7-t*1.4+position.x*5.);
 {float e1=textureLod(uN,vec3(position.xz*1.6+.3,position.y*1.1-uTime*.62),0.).r-.5,e2=textureLod(uN,vec3(position.zx*3.1+.7,position.y*2.2-uTime*1.05),0.).r-.5;p+=(n*.058+vec3(0.,.045,0.))*(e1+.55*e2)*(big/.2)*(.55+h);}
 vN=n;vP=p;vL=k;vE=end;vec4 e=viewMatrix*vec4(p,1.);vZ=-e.z;gl_Position=projectionMatrix*e;}`;
const BO_F=COMMON+PAINT+OUT+`in vec3 vC,vR,vN,vP;in float vW,vH,vZ,vL,vE;void main(){float h=vH,t=uTime;
 // streaks that run upward, bent by slower ones
 vec3 q=vR*vec3(1.15,.42,1.15);q.y-=t*.36;vec3 b=vec3(fire(q*.7+.3),fire(q*.7+vec3(.7,.1,.5)),fire(q*.7+vec3(.2,.6,.9)))-.5;float n=fire(q+b*.30),n2=fire(q*2.7+b*.6-vec3(0.,t*.30,0.)),n3=fire(q*vec3(7.1,5.2,7.1)+b*1.3-vec3(0.,t*.75,0.)),f=n*.54+n2*.32+n3*.17-.015;
 vec3 v=normalize(cameraPosition-vP);float ed=abs(dot(normalize(cross(dFdx(vP),dFdy(vP))),v)),fr=1.-abs(dot(normalize(vN),v)),rim=smoothstep(.15,1.,fr)*smoothstep(.36,.62,n2*.6+n*.4);
 vec3 s=spot(vR),K=mix(vC,deep(texture(uPic,s.xy+b.xy*.010).rgb),vW);K.g=min(K.g,K.r*.84);K.b=min(K.b,K.g*.62);float lum=dot(K,vec3(.45,.40,.15));
 float cut=mix(.35,.64,pow(h,.7))+.34*(1.-vE),d=smoothstep(cut,cut+.20,f);
 // the wall of a flame is brighter than its middle, where you look through
 float lo=step(.8,vW)*step(vW,.9);rim*=(1.-.85*lo)*pow(1.-h,2.5);float a=d*mix(.036,.34,rim)*mix(1.35,.75,h)*(.40+1.9*lum)*smoothstep(1.02,.55,h)*mix(1.,smoothstep(1.,.35,h),vL);a*=smoothstep(0.,.5,vE)*mix(1.,smoothstep(.12,.80,ed),smoothstep(.02,.22,h));a*=mix(1.,smoothstep(.10,.30,lum)*1.5,lo);
 float T=(.24+1.9*(f-.44)+.40*rim-(.26+.34*vL)*h+.85*lum)*mix(.62,1.04,smoothstep(.06,.42,lum))+.14*uPulse;
 vec3 c=hot(T);c*=mix(vec3(1.),clamp(K/max(lum,.04)/vec3(1.50,.65,.42),vec3(.96,.50,.40),vec3(1.22,1.06,1.0)),.90);c=mix(c,K*(1.02+3.4*(f-.44)),.36*pow(1.-h,3.)*vW);{float ks=(K.r-K.b)/max(K.r,.02);c=mix(vec3(dot(c,vec3(.45,.40,.15))),c,mix(.55,1.,smoothstep(.30,.68,ks)));}burn(c,a*uRun*uFire1,vZ);}`;
// a brush mark as a thread of fire: born on the hand, runs along it and rises, goes out
const MA_V=COMMON+PAINT+`in vec4 a0,a1,a2,a3,a4,a5;out vec3 vP,vC;out vec2 vQ;out float vS,vE,vZ,vF;
void main(){mat4 m=skin(a4.xyz,a5.xyz);float sd=a2.w,T=mix(1.6,4.,fract(sd*7.31)),f=fract(uTime/T+sd),L=a0.w;
 vec3 p0=(m*vec4(a0.xyz,1.)).xyz,d=normalize(mat3(m)*a1.xyz),n=normalize(mat3(m)*a2.xyz),s=cross(n,d);float u=position.x,v=position.y,h=heat(p0);
 float x=u-.5,k=smoothstep(0.,.22,f)*smoothstep(1.,.45,f),w=a1.w*uK*(1.1+.7*k),q=max(0.,f+x*.35);
 L*=1.45;vec3 p=p0+d*(x*L+f*L*.35)+s*a3.w*(1.-4.*x*x)+n*(.002+.012*q*q)+vec3(0.,1.,0.)*(.06*q*q*(.5+h)+.02*q);
 p+=s*.012*q*sin(u*4.+uTime*3.1+sd*60.)*(.3+f);
 vec3 e=normalize(p-cameraPosition),z=normalize(mix(s,normalize(cross(d+vec3(0.,.5*q,0.),e)+1e-4),.5));p+=z*v*w*.5*(1.-.55*u);
 float fc=abs(dot(n,-e));vE=mix(1.25,.75,fc);vF=f;vC=a3.rgb;vP=p;vQ=vec2(u,v);vS=sd;vec4 g=viewMatrix*vec4(p,1.);vZ=-g.z;vS=sd;vE*=k*(.45+1.1*smoothstep(.25,.8,h));gl_Position=projectionMatrix*g;}`;
const SOFT=`float soft(vec2 q,float s,out float b){float n=vn(vec2(q.y*3.2+s*61.,q.x*1.6+s*13.-uTime*.9)),e=1.-abs(q.y);b=n;return smoothstep(0.,.75,e+.45*(n-.55))*smoothstep(0.,.22,q.x)*smoothstep(1.,.45,q.x);}`;
const MA_F=COMMON+PAINT+OUT+SOFT+`in vec3 vP,vC;in vec2 vQ;in float vS,vE,vZ,vF;void main(){float b,a=soft(vQ,vS,b);vec3 K=deep(vC);K.g=min(K.g,K.r*.84);K.b=min(K.b,K.g*.62);float lum=dot(K,vec3(.45,.40,.15));vec3 c=mix(K*(.75+.65*b),hot(.18+1.15*lum+.35*b-.30*vF*vQ.x),.45);burn(c,a*vE*(.25+1.1*lum)*uRun*uLine,vZ);}`;
// a tongue of fire: grows out of the hand along its direction, turns upward, tears off, goes out
const FL_V=COMMON+PAINT+`in vec4 a0,a1,a2,a3,a4,a5;out vec3 vP,vC;out vec2 vQ;out float vS,vG,vZ;uniform float uFire;
vec3 path(float q,vec3 p,vec3 d,vec3 n,vec3 s,float L,float sd,float t){vec3 g=p+L*(d*q*.80*(1.-.25*q)+n*.26*q*(1.-.5*q)+vec3(0.,.85,0.)*q*q);float w=q*(1.-.25*q)*L;g+=s*w*(.34*sin(q*4.4-t*2.6+sd*40.)+.55*(vn(vec2(q*2.4-t*1.1,sd*57.))-.5))+n*w*.24*sin(q*3.9-t*2.0+sd*91.);return g;}
void main(){float sd=a2.w,T=mix(1.9,4.6,fract(sd*5.17)),t=uTime,f=fract(t/T+sd);float cyc=floor(t/T+sd);mat4 m=skin(a4.xyz,a5.xyz);
 vec3 p=(m*vec4(a0.xyz,1.)).xyz,d=normalize(mat3(m)*a1.xyz),n=normalize(mat3(m)*a2.xyz),s=normalize(cross(n,d)+1e-4);
 float h=heat(p),L=a0.w*(.55+1.1*h1(vec2(cyc,sd*99.))*(.5+h)+.9*uPulse)*uRun*uFire*mix(smoothstep(.30,.75,uPulse),1.,step(fract(sd*31.7),.55));
 // only the outline burns, as you see it: a flame never stands in front of the hand it comes from
 float fc=dot(n,normalize(cameraPosition-p));L*=mix(smoothstep(.62,.18,fc),1.,.55*a5.w);
 float lo=smoothstep(.45,1.,f)*.92,hi=smoothstep(0.,.55,f)*(1.-.0*f);lo=min(lo,hi);float u=position.x,q=mix(lo,hi,u);
 vec3 c=path(q,p,d,n,s,L,sd,t),c2=path(q+.03,p,d,n,s,L,sd,t);vec3 e=normalize(c-cameraPosition),z=normalize(cross(c2-c,e)+1e-5);
 float w=a1.w*uK*(hi-lo+.15)*smoothstep(-.10,.34,u)*pow(1.-u,.85)*(1.+.22*sin(u*5.-t*3.1+sd*50.))*2.3*smoothstep(1.,.72,f)*smoothstep(.015,.10,L);c+=z*position.y*w*.5;
 float near=smoothstep(.2,.8,distance(c,cameraPosition));c=mix(p,c,near);
 vC=a3.rgb;vP=c;vQ=vec2(u,position.y);vS=sd;vG=q;vec4 g_=viewMatrix*vec4(c,1.);vZ=-g_.z;gl_Position=projectionMatrix*g_;}`;
const FL_F=COMMON+PAINT+OUT+SOFT+`in vec3 vP,vC;in vec2 vQ;in float vS,vG,vZ;void main(){float b,a=soft(vec2(mix(.06,.94,vQ.x),vQ.y),vS,b);vec3 K=deep(vC);K.g=min(K.g,K.r*.84);K.b=min(K.b,K.g*.62);float lum=dot(K,vec3(.45,.40,.15)),e=abs(vQ.y);
 // bright wall, see-through heart, dark red where it goes out
 vec3 c=mix(hot(.52+.30*lum+.35*b-.52*vG-.10*e),K,.22*(1.-vG));burn(c,a*(1.-.55*e*e)*.62*(1.-.55*vG)*smoothstep(1.,.55,vG),vZ);}`;
// red dots: embers that rise from the hands and drift through the void
const EM_V=COMMON+PAINT+`in vec4 a0,a1,a3;out vec2 vQ;out vec3 vC;out float vS,vZ,vK;void main(){float T=a1.x,f=fract(uTime/T+a0.w),c=floor(uTime/T+a0.w);vec3 p=a0.xyz;p.y+=(f-.25)*a1.y;p.x+=1.3*(vn(vec2(p.y*.5+a0.w*50.,uTime*.13))-.5)*(.4+f*2.);p.z+=1.3*(vn(vec2(p.y*.45+a0.w*91.,uTime*.11+7.))-.5)*(.4+f*2.);
 float k=smoothstep(0.,.15,f)*smoothstep(1.,.6,f)*uRun*(.65+.6*vn(vec2(a0.w*77.,uTime*2.3)));float D=distance(p,cameraPosition);k*=smoothstep(.3,1.2,D);vec3 e=normalize(p-cameraPosition),x=normalize(cross(e,vec3(0.,1.,0.))),y=cross(x,e);float r=a0.w*40.+uTime*.6*(a1.z-.5);vec2 q=mat2(cos(r),sin(r),-sin(r),cos(r))*(vec2(position.x*2.-1.,position.y)*vec2(1.5,.7));p+=(x*q.x+y*q.y)*max(a1.w,D*.0011)*k;vQ=position.xy;vS=a0.w;vC=a3.rgb;vK=k;vec4 g=viewMatrix*vec4(p,1.);vZ=-g.z;gl_Position=projectionMatrix*g;}`;
const EM_F=COMMON+PAINT+OUT+`in vec2 vQ;in vec3 vC;in float vS,vZ,vK;void main(){vec2 q=vec2(vQ.x*2.-1.,vQ.y);float a=smoothstep(1.,.35,length(q));burn(mix(deep(vC),vec3(.93,.36,.16),.5),a*.95*smoothstep(0.,.5,vK),vZ);}`;
const FIN_V=`out vec2 vU;void main(){vU=uv;gl_Position=vec4(position.xy,0.,1.);}`;
const FIN_F=`precision highp float;in vec2 vU;out vec4 o;uniform sampler2D uA,uB;uniform float uMul;void main(){vec4 a=texture(uA,vU);float w=texture(uB,vU).r;vec3 c=a.rgb/max(w,1e-6);float k=1.-a.a;/* thin fire is cool fire: red, never grey */c*=mix(vec3(.80,.26,.12),vec3(1.),smoothstep(.02,.70,k));c=pow(c,vec3(1.14))*1.10;c=mix(vec3(dot(c,vec3(.35,.5,.15))),c,.91);o=vec4(c*k,k);}`;

// ---- a hand: joints to a distance shape, a mesh, bones
function hand(h,hi){const P=(q,g=1)=>({p:at(q[0],q[1],q[3]),r:q[2]/F*q[3]*g}),arm=h.arm.map(q=>P(q)),f=h.f.map(q=>q.map((z,j)=>P(z,[1.05,1.12,1.18,1.25][j]))),w=arm[arm.length-1],back=V.norm(h.back),bones=[],caps=[],add=(par,a,b,kind,fi,j)=>{bones.push({par,o:a.p,e:b.p,ra:a.r,rb:b.r,dir:V.norm(V.sub(b.p,a.p)),kind,fi,j});return bones.length-1};
 let pr=-1;for(let i=0;i<arm.length-1;i++){pr=add(pr,arm[i],arm[i+1],'arm',0,i);caps.push([arm[i],arm[i+1],pr,.07])}
 const mid={p:[0,1,2].map(k=>f.slice(1).reduce((s,q)=>s+q[0].p[k],0)/4),r:w.r},pb=add(pr,w,mid,'palm',0,0);
 f.forEach((q,i)=>{caps.push([{p:w.p,r:w.r*.86},{p:q[0].p,r:q[0].r*1.02},pb,.10]);let k=pb;for(let j=0;j<3;j++){k=add(k,q[j],q[j+1],'finger',i,j);caps.push([q[j],q[j+1],k,.022,i]);/* knuckles */if(j<2)caps.push([{p:V.add(q[j].p,back,q[j].r*(j?.14:.24)),r:q[j].r*(j?1.02:.95)},null,k,.03,i])}});
 // flat numbers: this is asked millions of times
 const n=caps.length,A=new Float64Array(n*10);caps.forEach(([a,b,,k],i)=>{const ba=b?V.sub(b.p,a.p):[0,0,0];A.set([...a.p,...ba,b?1/(V.dot(ba,ba)||1):0,a.r,b?b.r-a.r:0,k],i*10)});
 const d=(p)=>{const X=p[0],Y=p[1],Z=p[2];let m=1e9;for(let i=0;i<n;i++){const o=i*10,x=X-A[o],y=Y-A[o+1],z=Z-A[o+2],u=A[o+3],v=A[o+4],t=A[o+5];let g=(x*u+y*v+z*t)*A[o+6];g=g<0?0:g>1?1:g;const ex=x-u*g,ey=y-v*g,ez=z-t*g,q=Math.sqrt(ex*ex+ey*ey+ez*ez)-A[o+7]-A[o+8]*g,k=A[o+9],hh=k-Math.abs(m-q);m=hh>0?Math.min(m,q)-hh*hh/k*.25:Math.min(m,q)}return m};
 const grad=(p,e=.006)=>V.norm([d([p[0]+e,p[1],p[2]])-d([p[0]-e,p[1],p[2]]),d([p[0],p[1]+e,p[2]])-d([p[0],p[1]-e,p[2]]),d([p[0],p[1],p[2]+e])-d([p[0],p[1],p[2]-e])]);
 const lo=[1e9,1e9,1e9],hiP=[-1e9,-1e9,-1e9];for(const[a,b]of caps)for(const q of b?[a,b]:[a])for(let k=0;k<3;k++){lo[k]=Math.min(lo[k],q.p[k]-q.r-.09);hiP[k]=Math.max(hiP[k],q.p[k]+q.r+.09)}
 // which bones carry a point, and what direction runs there
 const seg=(p,b)=>{const ba=V.sub(b.e,b.o),t=clamp(V.dot(V.sub(p,b.o),ba)/V.dot(ba,ba));return[V.len(V.sub(p,V.add(b.o,ba,t)))-mix(b.ra,b.rb,t),t]};
 const carry=p=>{const L=bones.map((b,i)=>{let[q,t]=seg(p,b);if(b.kind==='palm'){q=Math.min(...f.map(z=>{const ba=V.sub(z[0].p,b.o),u=clamp(V.dot(V.sub(p,b.o),ba)/V.dot(ba,ba));return V.len(V.sub(p,V.add(b.o,ba,u)))-mix(b.ra,z[0].r,u)}))}return[q,i,t]}).sort((a,b)=>a[0]-b[0]),b0=bones[L[0][1]];
  // only bones that are linked to the nearest one: a finger never pulls at its neighbour
  const o=L.filter(([q,i])=>i===L[0][1]||bones[i].par===L[0][1]||b0.par===i).slice(0,3),w=o.map(q=>1/Math.pow(Math.max(q[0]-L[0][0],0)+.028,2.4)),s=w.reduce((a,b)=>a+b,0);while(o.length<3){o.push(o[0]);w.push(0)}
  let dir=[0,0,0];o.forEach((q,k)=>dir=V.add(dir,bones[q[1]].dir,w[k]/s));return{b:o.map(q=>q[1]),w:w.map(x=>x/s),dir:V.norm(dir),n:b0,t:L[0][2]}};
 return{h,hi,bones,d,grad,lo,hiP,carry,back,wrist:w,arm,f}}

export default async function(R,step){await step(.03);const[img,raw]=await Promise.all([load('hands_paint.webp'),bin('hands_marks.bin')]);await step(.12);
 const w=new Print(R,{fov:FOV,ratio:W/H,shift:SH,eye:E}),rnd=RNG(1969),Q=new Uint16Array(raw),N=S.n,bd=new Float32Array(NB*3*4),bt=new THREE.DataTexture(bd,NB*3,1,THREE.RGBAFormat,THREE.FloatType);bt.minFilter=bt.magFilter=THREE.NearestFilter;bt.generateMipmaps=false;
 const X={uPic:{value:tex(img)},uBones:{value:bt},uLine:{value:O.line??.30},uFire1:{value:O.vol??1},uSH:{value:SHELLS},uQ:{value:1},uPulse:{value:0},uK:{value:1},uFire:{value:O.fire??1}};
 w.mesh(new THREE.SphereGeometry(60,32,24),w.mat(AIR_V,AIR_F,X,{depthWrite:false})).renderOrder=-9;
 // the fire has its own scene and its own buffer
 const FS=new THREE.Scene(),burnMesh=(g,v,f)=>{const o=new THREE.Mesh(g,w.mat(v,f,X,{transparent:true,depthTest:false,depthWrite:false,blending:THREE.CustomBlending,blendEquation:THREE.AddEquation,blendSrc:THREE.OneFactor,blendDst:THREE.OneFactor,blendSrcAlpha:THREE.ZeroFactor,blendDstAlpha:THREE.OneMinusSrcAlphaFactor}));o.frustumCulled=false;FS.add(o);return o};
 const rt=new THREE.WebGLRenderTarget(4,4,{count:2,type:THREE.HalfFloatType,format:THREE.RGBAFormat,depthBuffer:false,minFilter:THREE.LinearFilter,magFilter:THREE.LinearFilter,generateMipmaps:false}),FIN=new THREE.Scene(),fcam=new THREE.OrthographicCamera(-1,1,1,-1,0,1),fin=new THREE.Mesh(new THREE.PlaneGeometry(2,2),new THREE.ShaderMaterial({glslVersion:THREE.GLSL3,vertexShader:FIN_V,fragmentShader:FIN_F,uniforms:{uA:{value:rt.textures[0]},uB:{value:rt.textures[1]},uMul:{value:1}},transparent:true,depthTest:false,depthWrite:false,blending:THREE.CustomBlending,blendSrc:THREE.OneFactor,blendDst:THREE.OneMinusSrcAlphaFactor}));fin.frustumCulled=false;FIN.add(fin);
 {// smoke-like noise that repeats, three sizes in one
  const Z=64,D=new Uint8Array(Z*Z*Z),lat=k=>{const a=new Float32Array(k*k*k);for(let i=0;i<a.length;i++)a[i]=rnd();return(x,y,z)=>{x*=k;y*=k;z*=k;const X_=Math.floor(x),Y_=Math.floor(y),Z_=Math.floor(z),e=q=>q*q*(3-2*q),u=e(x-X_),v=e(y-Y_),w_=e(z-Z_),g=(i,j,l)=>a[((X_+i)%k)+k*(((Y_+j)%k)+k*((Z_+l)%k))];return mix(mix(mix(g(0,0,0),g(1,0,0),u),mix(g(0,1,0),g(1,1,0),u),v),mix(mix(g(0,0,1),g(1,0,1),u),mix(g(0,1,1),g(1,1,1),u),v),w_)}},A=lat(6),B=lat(13),C=lat(27);for(let z=0;z<Z;z++)for(let y=0;y<Z;y++)for(let x=0;x<Z;x++){const u=x/Z,v=y/Z,q=z/Z;D[x+Z*(y+Z*z)]=255*clamp((A(u,v,q)*.55+B(u,v,q)*.30+C(u,v,q)*.15-.5)*1.45+.5)}
  const t=new THREE.Data3DTexture(D,Z,Z,Z);t.format=THREE.RedFormat;t.type=THREE.UnsignedByteType;t.minFilter=t.magFilter=THREE.LinearFilter;t.wrapS=t.wrapT=t.wrapR=THREE.RepeatWrapping;t.unpackAlignment=1;t.needsUpdate=true;X.uN={value:t}}
 const cc=new THREE.Color(),sz=new THREE.Vector2();w.render=cam=>{R.getDrawingBufferSize(sz);const k=Math.min(1,2000*X.uQ.value/Math.max(sz.x,sz.y))*(O.res||1),a=Math.max(2,Math.round(sz.x*k)),b=Math.max(2,Math.round(sz.y*k));if(rt.width!==a||rt.height!==b)rt.setSize(a,b);R.getClearColor(cc);const al=R.getClearAlpha(),ac=R.autoClear;R.autoClear=true;R.render(w.scene,cam);if(w.U.uRun.value<=0)return;R.setRenderTarget(rt);R.setClearColor(0,1);R.render(FS,cam);R.setRenderTarget(null);R.setClearColor(cc,al);R.autoClear=false;R.render(FIN,fcam);R.autoClear=ac};
 const HA=S.hands.map(hand);let nb=0;for(const h of HA){h.at=nb;nb+=h.bones.length}const LO=S.loose.map((l,i)=>({...l,b:nb+i,p:at(l.x,l.y,l.d),s:l.d/F}));if(nb+LO.length>NB)throw Error('bones');
 // ---- the marks he painted, back in space
 const M=[],spot=[0,E,0],per=HA.map(()=>[]);for(let i=0;i<N;i++){const o=i*10;M.push({x:Q[o]/50,y:Q[o+1]/25,a:Q[o+2]/1e4,L:Q[o+3]/200,W:Q[o+4]/1000,bow:(Q[o+5]-32768)/200,l:Q[o+6],c:[Q[o+7]/51000,Q[o+8]/51000,Q[o+9]/51000],i})}
 const skinM=[],fireM=[];// each: p,L,d,W,n,seed,c,bow,b,w,lift
 for(const m of M)if(m.l>0&&m.l<=HA.length)per[m.l-1].push(m);
 // colours of a hand, dark to light, by how much of it there is
 const ramp=per.map(l=>{const s=l.filter(m=>m.c[0]-m.c[2]>.045||m.c[0]>.62).sort((a,b)=>a.c[0]+a.c[1]+a.c[2]-b.c[0]-b.c[1]-b.c[2]),t=s.reduce((q,m)=>q+m.L*m.W,0);let u=0;for(const m of s){u+=m.L*m.W;m.q=u/t}return v=>{v=clamp(Math.pow(clamp(v),.80),0,.999);let a=0,b=s.length-1;while(a<b){const k=a+b>>1;s[k].q<v?a=k+1:b=k}return s[clamp(a+Math.floor((rnd()-.5)*s.length*.05),0,s.length-1)].c}});
 const fit=(h,m,rad,lim)=>{m.W=Math.min(m.W,rad*lim);m.L=Math.min(m.L,rad*3.4);for(let i=0;i<7;i++){const a=h.d(V.add(m.p,m.d,m.L*.5)),b=h.d(V.add(m.p,m.d,-m.L*.5));if(Math.max(a,b)<.007+m.L*.025)break;m.L*=.76}if(m.W>m.L*.6)m.W=m.L*.6;return m},axis=[0,E,-7.6],G={p:[],n:[],c:[],bi:[],bw:[],fl:[],fr:[],bg:[],en:[],i:[]};
 // paint for the sides he could not see: his colours, laid on by the same rule: light on ridges and on what faces the fire, dark in between
 const own=(h,p,n,k)=>{const in_=V.norm(V.sub(axis,p)),r=noise(p[0]*7+h.hi*9,p[1]*7,p[2]*7)*.5+noise(p[0]*19,p[1]*19,p[2]*19)*.25,e=.02,ridge=clamp((h.d(V.add(p,n,-.05))+.05)*14,-.4,.6);const root=k.n.kind==='arm'&&k.n.j===0&&h.h.id!=='red'?smooth(0,.9,k.t):1;const ao=smooth(.25,.95,Math.min(h.d(V.add(p,n,.07))/.07,h.d(V.add(p,n,.16))/.16));return clamp(.44+.22*V.dot(n,in_)+.16*n[1]+.10*V.dot(n,h.back)+.55*r+.35*ridge+(k.n.kind==='finger'?.06+.06*k.n.j:0))*root*mix(.32,1,ao)};
 const lift=(h,c,q)=>h.h.id!=='dark'?c:q>.80&&rnd()<.5?ramp[7](q-.12):[c[0]*1.5-.02,c[1]*1.32-.01,c[2]*1.2];let hc=0;for(const h of HA){const g=mesh(h.d,h.lo,h.hiP,O.cell||.031,true),b0=G.p.length/3,nv=g.pos.length/3;h.g=g;
  for(let i=0;i<nv;i++){const p=[g.pos[i*3],g.pos[i*3+1],g.pos[i*3+2]],n=h.grad(p),k=h.carry(p),v=V.norm(V.sub(spot,p)),c=ramp[h.hi](own(h,p,n,k)*.92),fr=smooth(.12,.45,V.dot(n,v)),rad=mix(k.n.ra,k.n.rb,k.t);G.p.push(...p);G.n.push(...n);G.c.push(...c.map((x,j)=>Math.max(0,x-[.104,.096,.092][j])*1.02));G.bi.push(...k.b.map(b=>b+h.at));G.bw.push(...k.w);G.fl.push(...k.dir);G.fr.push(fr);G.en.push(k.n.kind==='arm'&&k.n.j===0?smooth(-.05,.75,k.t):1);G.bg.push(clamp(rad*2.9,.12,.30)*(k.n.kind==='finger'&&k.n.j===2?1.25:1))}
  for(const j of g.idx)G.i.push(j+b0);
  // painted marks: from the spot along the line of sight until they meet the hand
  for(const m of per[h.hi]){const r=[(m.x-W/2)/F,(HZ-m.y)/F,-1],rl=V.len(r),u=r.map(x=>x/rl);let t=(-h.hiP[2]-.1)*rl,hit=0,bt_=t,bd_=1e9;for(let s=0;s<46;s++){const p=V.add(spot,u,t),d=h.d(p);if(d<bd_){bd_=d;bt_=t}if(d<.003){hit=1;break}t+=Math.max(d*.9,.004);if(-u[2]*t>-h.lo[2]+.1)break}
   if(!hit&&bd_>.045)continue;const p=V.add(spot,u,hit?t:bt_),n0=h.grad(p),n=hit?n0:V.norm(V.add(V.mix(n0,V.norm(V.sub(spot,p)),.6),n0,0)),z=-p[2],s=z/F,k=h.carry(p);
   // the direction in the picture, laid down on the surface
   let ca=Math.cos(m.a),sa=-Math.sin(m.a),d=[ca,sa,0];const ey=V.norm(V.sub(spot,p)),nn=V.dot(n,ey)<.35?V.norm(V.add(n,ey,.6)):n;d[2]=-(d[0]*nn[0]+d[1]*nn[1])/Math.max(.35,nn[2]);const st=V.len(d);d=V.norm(d);if(V.dot(d,k.dir)<0){d=d.map(x=>-x);m.bow=-m.bow}
   const q={p:V.add(p,nn,.004),L:m.L*s*Math.min(st,1.5),d,W:m.W*s*(hit?1.08:.8),n:nn,s:rnd(),c:m.c,bow:-m.bow*s,k:hit?.4:.2,b:k.b.map(b=>b+h.at),w:k.w,z:.2+.8*m.i/N};q.d=d;fit(h,q,mix(k.n.ra,k.n.rb,k.t),.44);skinM.push(q);const hot=(k.n.j===2?1.2+1.6*k.t:.5)*(1+Math.max(0,nn[1])*1.4);if(m.c[0]>.36&&rnd()<hot*(O.f1??.13)*clamp(m.L*m.W/160,.25,1))fireM.push({...q,dir:k.dir,s:rnd(),tip:k.n.j===2?1:0})}
  // his marks on the other sides
  for(const p of scatter(g,O.roots||230,rnd)){const n=h.grad(p),k=h.carry(p);if(k.n.kind==='arm'&&k.n.j===0&&k.t<.35||n[1]<-.45&&rnd()<.7)continue;fireM.push({p:V.add(p,n,-.01),d:k.dir,dir:k.dir,n,L:.16,W:.03,s:rnd(),c:ramp[h.hi](.55+.4*rnd()),bow:0,b:k.b.map(b=>b+h.at),w:k.w,z:1,tip:k.n.j===2?1:0})}
  const area=scatter(g,0,rnd).area,cnt=Math.round(area*(O.dens||1));for(const p of scatter(g,cnt,rnd)){const n=h.grad(p),v=V.norm(V.sub(spot,p)),fc=V.dot(n,v);if(fc>.3+.15*rnd())continue;const k=h.carry(p),q=clamp(own(h,p,n,k)+(rnd()-.5)*.22);if(q<.12)continue;const c=lift(h,ramp[h.hi](Math.min(q,.955)),q);let wob=noise(p[0]*4,p[1]*4,p[2]*4+h.hi)*.6,s=V.cross(n,k.dir),d=V.add(k.dir.map(x=>x*Math.cos(wob)),s,Math.sin(wob));d=V.norm(V.add(d,n,-V.dot(d,n)));const z=-p[2],sz=rnd(),rad=mix(k.n.ra,k.n.rb,k.t),W_=Math.min((sz<.2?10:sz<.65?6:3.8)*z/F,rad*.4),L=Math.min(W_*mix(3,7,rnd()),rad*3.6,.34);
   const m={p:V.add(p,n,.004),L,d,W:W_,n,s:rnd(),c,bow:(rnd()-.5)*L*.22,b:k.b.map(b=>b+h.at),w:k.w,z:sz<.25?.1:sz<.7?.5:.9};fit(h,m,rad,.30);skinM.push(m);const hot=(k.n.j===2?1.2+1.6*k.t:.5)*(1+Math.max(0,n[1])*1.4);if(c[0]>.36&&rnd()<hot*(O.f2??0))fireM.push({...m,dir:k.dir,s:rnd(),tip:k.n.j===2?1:0})}
  await step(.12+.68*++hc/HA.length)}
 // ---- loose flames: his patches as small bodies of marks, both sides
 for(const m of M){if(m.l<=HA.length||m.c[0]<.33||m.c[0]-m.c[2]<.09&&m.c[0]<.6)continue;const l=LO[m.l-HA.length-1];if(!l)continue;{const a=m.L*m.W;l.ma=(l.ma||0)+a;l.mc=l.mc||[0,0,0];for(let k=0;k<3;k++)l.mc[k]+=(m.c[k]-l.mc[k])*a/l.ma}const dx=m.x-l.x,dy=m.y-l.y,u=(dx*l.dir[0]+dy*l.dir[1])/(l.r+6),v=(-dx*l.dir[1]+dy*l.dir[0])/(l.w+6),e=Math.sqrt(Math.max(0,1-Math.min(1,(u*u+v*v)*.45))),th=Math.min(l.w,38)*.10*e*l.s;
  for(const sd of[1,-1]){const d=l.d-sd*th*(.6+.8*rnd()),j=sd>0?0:5,p=at(m.x+(rnd()-.5)*j,m.y+(rnd()-.5)*j,d),s=d/F,n=V.norm([dx*.02,-dy*.02,sd*.8*(.3+e)]);let a=[Math.cos(m.a),-Math.sin(m.a),0];a=V.norm(V.add(a,n,-V.dot(a,n)));if(a[1]<0)a=a.map(x=>-x);const q={p,L:m.L*s,d:a,W:m.W*s*.9,n,s:rnd(),c:m.c,bow:0,k:1.6,b:[l.b,l.b,l.b],w:[1,0,0],z:rnd()};skinM.push(q);if(m.c[0]>.34&&rnd()<.05)fireM.push({...q,dir:[a[0]*.5,.8,a[2]*.5],s:rnd()})}}
 for(const l of LO){const b0=G.p.length/3,A=V.norm([l.dir[0],-l.dir[1],0]),B=[-A[1],A[0],0],r1=Math.min(l.r*1.05+5,95)*l.s,r2=Math.min(l.w*1.05+4,48)*l.s,r3=Math.min(r2,.16),nu=14,nv=9;const mc=l.mc;if(!mc)continue;for(let j=0;j<=nv;j++)for(let i=0;i<=nu;i++){const a=i/nu*6.2832,b=(j/nv-.5)*3.1416,c=Math.cos(b),n=V.norm([0,1,2].map(k=>A[k]*Math.sin(b)/r1+B[k]*c*Math.cos(a)/r2+(k===2?c*Math.sin(a)/r3:0))),p=[0,1,2].map(k=>l.p[k]+A[k]*Math.sin(b)*r1+B[k]*c*Math.cos(a)*r2+(k===2?c*Math.sin(a)*r3:0));G.p.push(...p);G.n.push(...n);G.c.push(...mc);G.bi.push(l.b,l.b,l.b);G.bw.push(1,0,0);G.fl.push(0,1,0);G.fr.push(.85);G.en.push(1);G.bg.push(clamp(r1*1.1,.05,.26))}for(let j=0;j<nv;j++)for(let i=0;i<nu;i++){const k=b0+j*(nu+1)+i;G.i.push(k,k+1,k+nu+1,k+1,k+nu+2,k+nu+1)}}
 await step(.86);
 {const g=new THREE.InstancedBufferGeometry(),A=(n,a,s)=>g.setAttribute(n,new THREE.BufferAttribute(new Float32Array(a),s));g.instanceCount=SHELLS;A('position',G.p,3);A('normal',G.n,3);A('col',G.c,3);A('bi',G.bi,3);A('bw',G.bw,3);A('flow',G.fl,3);A('front',G.fr,1);A('big',G.bg,1);A('end',G.en,1);g.setIndex(G.i);w.body=burnMesh(g,BO_V,BO_F);if(O.bodyOff)w.body.visible=false}
 const strip=k=>{const p=[],i=[];for(let a=0;a<=k;a++)p.push(a/k,-1,0,a/k,1,0);for(let a=0;a<k;a++){const b=a*2;i.push(b,b+1,b+2,b+2,b+1,b+3)}const g=new THREE.InstancedBufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(new Float32Array(p),3));g.setIndex(i);return g},
 shuffle=a=>{for(let i=a.length-1;i>0;i--){const j=Math.floor(rnd()*(i+1));[a[i],a[j]]=[a[j],a[i]]}return a},
 lay=(list,k,vs,fs)=>{shuffle(list);const n=list.length,B=[0,1,2,3,4,5].map(()=>new Float32Array(n*4));list.forEach((m,i)=>{const o=i*4;B[0].set([...m.p,m.L],o);B[1].set([...m.d,m.W],o);B[2].set([...m.n,m.s],o);B[3].set([...m.c,m.bow],o);B[4].set([...m.b,m.z],o);B[5].set([...m.w,m.k??.3],o)});const g=strip(k);B.forEach((b,i)=>g.setAttribute('a'+i,new THREE.InstancedBufferAttribute(b,4)));g.instanceCount=n;const o=burnMesh(g,vs,fs);o.n=n;return o};
 const skin=lay(skinM,3,MA_V,MA_F);if(O.skinOff)skin.visible=false;
 for(const m of fireM){m.d=V.norm(V.add(m.dir,m.d,.5));const tip=m.tip||0;m.k=tip&&rnd()<.35||!m.b?1:0;m.L=clamp(m.L*1.3,.14,.30)*(.7+.9*rnd()*rnd()+.9*tip*rnd());m.W=m.L*mix(.14,.30,rnd()*rnd())}const fire=lay(fireM,16,FL_V,FL_F);
 // embers
 const reds=M.filter(m=>m.c[0]>.5&&m.c[0]>m.c[2]*1.7),EN=O.embers||1500,e0=new Float32Array(EN*4),e1=new Float32Array(EN*4),e3=new Float32Array(EN*4);for(let i=0;i<EN;i++){const c=reds[Math.floor(rnd()*reds.length)],far=rnd()<.45,a=rnd()*6.283,r=far?4+rnd()*13:rnd()*3.2;e0.set([Math.cos(a)*r,E+(rnd()-.55)*(far?9:6),-7.6+Math.sin(a)*r,rnd()],i*4);e1.set([9+rnd()*16,1.5+rnd()*3.5,rnd(),.006+.016*rnd()*rnd()],i*4);e3.set([...c.c,0],i*4)}
 {const g=strip(1);g.setAttribute('a0',new THREE.InstancedBufferAttribute(e0,4));g.setAttribute('a1',new THREE.InstancedBufferAttribute(e1,4));g.setAttribute('a3',new THREE.InstancedBufferAttribute(e3,4));g.instanceCount=EN;burnMesh(g,EM_V,EM_F)}
 await step(.96);
 // ---- the ritual
 const q1=new THREE.Quaternion(),q2=new THREE.Quaternion(),mt=new THREE.Matrix4(),a_=new V3(),I4=new THREE.Matrix4(),pl=new V3(0,E,0),PI2=Math.PI*2,Z0=new THREE.Matrix4().makeScale(0,0,0);
 const put=(i,m)=>{const e=m.elements,o=i*12;bd[o]=e[0];bd[o+1]=e[4];bd[o+2]=e[8];bd[o+3]=e[12];bd[o+4]=e[1];bd[o+5]=e[5];bd[o+6]=e[9];bd[o+7]=e[13];bd[o+8]=e[2];bd[o+9]=e[6];bd[o+10]=e[10];bd[o+11]=e[14]};
 for(const h of HA)for(const b of h.bones){b.m=new THREE.Matrix4();b.curl=V.norm(V.cross(h.back,b.dir));b.side=V.norm(V.cross(b.curl,b.dir));b.q=new THREE.Quaternion()}
 // slow, with a pause before it turns: a movement that is enjoyed
 const ease=(a,b,x)=>{x=clamp((x-a)/(b-a));return x*x*x*(x*(x*6-15)+10)},linger=x=>Math.sin(x+.45*Math.sin(x*2+.6)),ev=(t,T,o)=>{const x=((t/T+o)%1+1)%1;return x};
 // one round of 72 seconds: out of the painting, alone, looking for each other, together, letting go, and for a moment back in the painting
 const cyc=t=>{const x=(t%72)/72;return{amp:.22+.68*smooth(.03,.22,x)*(1-smooth(.80,.98,x))+.35*smooth(.35,.55,x)*(1-smooth(.75,.9,x)),one:smooth(.35,.55,x)*(1-smooth(.74,.88,x)),blaze:smooth(.52,.68,x)*(1-smooth(.70,.86,x))}};
 const turn=(q,ax,an)=>{q2.setFromAxisAngle(a_.set(ax[0],ax[1],ax[2]),an);q.multiply(q2)};
 w.anim.push((t,dt,cam)=>{const run=w.U.uRun.value,live=w.U.uLive.value,A=run*(.55+.45*live)*(O.amp||1),c=cyc(t);X.uPulse.value=run*(c.blaze*.75+.12*(1+Math.sin(t*.9)));if(cam)pl.copy(cam.position);
  for(const h of HA){const k=h.hi,om=PI2/11.5,ph=mix(k*1.93,k*.35,c.one),x=t*om+ph,pain=h.h.mood==='pain';let sp=0,tr=0,cl=0;
   const wp=h.wrist.p,dx=pl.x-wp[0],dy=pl.y-wp[1],dz=pl.z-wp[2],D=Math.hypot(dx,dy,dz),near=smooth(4.2,1.4,D)*run;
   if(pain){/* a cramp: it shoots open, stands trembling, and sinks back */const T=h.h.id==='red'?8.5:11,u=ev(t,T,k*.37)*T,s=ease(0,.55,u)*(1-smooth(2.1,4.8,u));sp=s;tr=s*(1-.5*smooth(1,2.4,u))*Math.sin(t*33)*.0085+s*Math.sin(t*21+2)*.007;cl=smooth(T-3.4,T-.3,u)+1-ease(0,.55,u)}
   for(let i=0;i<h.bones.length;i++){const b=h.bones[i];b.q.identity();const j=b.j,f=b.fi;
    if(b.kind==='arm'){const g=x*.5-j*.75;if(pain){turn(b.q,b.side,A*(.05*Math.sin(x*.7-j)+(sp*.10-cl*.05)*(j?1:.5)+tr*.6));turn(b.q,b.curl,A*(.05*Math.sin(x*.45)+sp*-.13*(j?1:.4)))}else{turn(b.q,b.side,A*c.amp*(j?.13:.05)*linger(g));turn(b.q,b.curl,A*c.amp*(j?.11:.05)*linger(g*.8+1.3))}}
    else if(b.kind==='palm'){if(pain){turn(b.q,b.curl,A*(.10*Math.sin(x*.6)-.42*sp+.30*cl+tr));turn(b.q,b.side,A*(.08*Math.sin(x*.8+1)+.16*sp+tr))}else{turn(b.q,b.curl,A*c.amp*.26*linger(x*.5-1.2));turn(b.q,b.side,A*c.amp*.17*linger(x*.5+.5));turn(b.q,b.dir,A*c.amp*.22*linger(x*.25+k))}
     /* it notices who comes near: the soft ones lean towards you, the others shrink back */if(near>.001){const v=V.norm([dx,dy,dz]),ax=V.cross(b.dir,v),l=V.len(ax);if(l>.05)turn(b.q,ax.map(q=>q/l),(pain?-.32:.30)*near*Math.min(1,l*1.4))}}
    else{const th=f===0,wv=linger(x-f*.62-j*.78);if(pain){turn(b.q,b.curl,A*((th?.5:1)*(-(j?.16:.34)*sp+[.42,.55,.45][j]*cl*(k===7?1:.7)+.06*Math.sin(x-f*.5-j*.6))+tr*(1+j)));if(!j)turn(b.q,b.side,A*(sp*(f-2)*.10))}
     else{turn(b.q,b.curl,A*c.amp*((th?.6:1)*([.17,.24,.20][j]*wv+.07+.10*c.one*Math.sin(x*.5))));if(!j)turn(b.q,b.side,A*c.amp*.09*linger(x*.5+f*.8))}}
    // turn round its own joint, then follow the one before
    mt.makeRotationFromQuaternion(b.q);const o=b.o,e=mt.elements,x0=o[0]-(e[0]*o[0]+e[4]*o[1]+e[8]*o[2]),y0=o[1]-(e[1]*o[0]+e[5]*o[1]+e[9]*o[2]),z0=o[2]-(e[2]*o[0]+e[6]*o[1]+e[10]*o[2]);e[12]=x0;e[13]=y0;e[14]=z0;if(b.par<0)b.m.copy(mt);else b.m.multiplyMatrices(h.bones[b.par].m,mt);put(h.at+i,h.hide?Z0:b.m)}}
  // loose flames float, turn and gather a little around the hands when everything comes together
  LO.forEach((l,i)=>{const s=i*2.399,g=A*(.5+.5*c.amp),r=.5*linger(t*.23+s)*g;q1.setFromAxisAngle(a_.set(Math.sin(s*.7),.9,Math.cos(s*.7)).normalize(),r);q2.setFromAxisAngle(a_.set(0,0,1),.3*linger(t*.31+s*1.7)*g);q1.multiply(q2);mt.makeRotationFromQuaternion(q1);const e=mt.elements,o=l.p,pull=.10*c.one*run,m=[.22*Math.sin(t*.27+s)*g+(axis[0]-o[0])*pull,.26*Math.sin(t*.36+s*1.3)*g+.0*pull,.25*Math.sin(t*.21+s*.6)*g+(axis[2]-o[2])*pull];e[12]=o[0]-(e[0]*o[0]+e[4]*o[1]+e[8]*o[2])+m[0];e[13]=o[1]-(e[1]*o[0]+e[5]*o[1]+e[9]*o[2])+m[1];e[14]=o[2]-(e[2]*o[0]+e[6]*o[1]+e[10]*o[2])+m[2];put(l.b,HA.some(h=>h.hide)?Z0:mt)});
  bt.needsUpdate=true});
 // fewer and larger marks when drawing is slow
 const up=w.update.bind(w);let base=0;w.update=(cam,dt,px)=>{const T=Math.tan(cam.fov*Math.PI/360),m=px/(2*T/1080);const f=clamp(1.35/m,.35,1);X.uK.value=1/Math.sqrt(f);skin.geometry.instanceCount=Math.round(skin.n*f);fire.geometry.instanceCount=Math.round(fire.n*f);{const n=Math.round(mix(8,SHELLS,(f-.35)/.65));X.uSH.value=n;w.body.geometry.instanceCount=n;X.uQ.value=mix(.5,1,(f-.35)/.65);X.uFire1.value=(O.vol??1)*Math.pow(SHELLS/n,.8)}up(cam,dt,px)};
 const dis=w.dispose.bind(w);w.dispose=()=>{dis();FS.traverse(o=>{o.geometry&&o.geometry.dispose();o.material&&o.material.dispose()});fin.geometry.dispose();fin.material.dispose();rt.dispose();X.uN.value.dispose();bt.dispose()};w.reset=()=>{};globalThis.__hands={HA,w,PC:THREE.PerspectiveCamera,X,skin,fire,time:t=>w.t=t};
 console.log(skin.n+' marks, '+fire.n+' flames, '+G.i.length/3+' body triangles');
 const blocks=[];for(const h of HA)for(const b of h.bones){const y=(b.o[1]+b.e[1])/2;if(Math.abs(y-E)<.9)blocks.push([(b.o[0]+b.e[0])/2,(b.o[2]+b.e[2])/2,Math.max(b.ra,.05)+.10])}
 await step(1);
 // behind the hands the way climbs a little, so that you look along them and down on them. There is no ground to see
 return{world:w,ground:(x,z)=>1.5*smooth(-8.5,-14,z),start:{x:0,z:0,yaw:0,pitch:0,eye:E},eye:E,fov:FOV,shift:SH,mark:1,far:200,radius:26,blocks,speed:2.2,name:'hands',dry:true,solid:true,free:()=>true}}
