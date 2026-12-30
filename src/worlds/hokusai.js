// Under the Wave off Kanagawa, or The Great Wave (about 1831). Metres. A woodcut: four blues, a grey, two warm tones, flat, with one line around everything.
// The horizon goes through the foot of Fuji. The boats, about 11 metres long, give the size: the wave is about 14 metres high. The maker looks towards -z.
import{RNG,V,clamp,mix,smooth}from'../util.js';import{Print,THREE,COMMON,tex,sheet}from'../print.js';import{load}from'../stage.js';import P from'./stage_hokusai.js';
const O=globalThis.__opt||{},FOV=2*Math.atan(P.H/2/P.F)*180/Math.PI,SH=1-2*P.HZ/P.H;
// ---- the sea: the same function as in tools/stage_hokusai.py
const SP=P.sea.p,SW=P.sea.w,N=SP.length,swell=(x,z)=>-.55+1.1*Math.sin(x*.21-z*.05+.6)*Math.cos(z*.043+.4)+.75*Math.sin(x*.09+z*.13+2)+.35*Math.sin(x*.33+z*.21);
const seaRaw=(x,z)=>{const r=Math.max(Math.max(Math.abs(x)-15,0)/9,Math.max(-z-3,z-38,0)/9);let k=clamp(1-r);k=k*k*(3-2*k);const o=hill(x,z)+swell(x,z)*Math.exp(-Math.max(Math.hypot(x,z)-160,0)/160);if(k<=0)return o;const X=x/10,Z=z/10;let s=SW[N]+SW[N+1]*X+SW[N+2]*Z;for(let i=0;i<N;i++){const a=X-SP[i][0],b=Z-SP[i][1],q=a*a+b*b;if(q>0)s+=SW[i]*q*Math.log(q)*.5}return o*(1-k)+clamp(s,-1.8,9)*k};
// a hill of water under every other great wave, so that it rises out of the sea
const WV=[[38,30,-2.5,.8,1],[-44,10,1.5,.85,-1],[-18,56,2.7,.95,1],[34,84,-2.8,1.1,-1],[72,-10,-1.2,1,-1],[-84,-40,.5,1.2,1],[98,-84,-.3,1.3,1],[-100,56,1.6,1.3,-1],[110,50,-2,1.3,1],[-10,-115,0,1.1,1],[-60,140,2.6,1.6,-1],[70,165,3.1,1.7,1]];
const hill=(x,z)=>{let h=0;for(const[a,b,r,s]of WV){const u=(x-a)*Math.cos(r)-(-z-b)*Math.sin(r),v=(x-a)*Math.sin(r)+(-z-b)*Math.cos(r),q=(u/(13*s))**2+(v/(8*s))**2;if(q<6)h+=3*s*Math.exp(-q)}return h};
const GX=60,GN=240,HG=new Float32Array((GN+1)*(GN+1));let ready=false;const fill=()=>{if(ready)return;for(let j=0;j<=GN;j++)for(let i=0;i<=GN;i++)HG[j*(GN+1)+i]=seaRaw(-GX+i*.5,-GX+j*.5);ready=true};
const sea=(x,z)=>{const u=(x+GX)*2,v=(z+GX)*2;if(u<0||v<0||u>=GN||v>=GN)return seaRaw(x,z);const i=Math.floor(u),j=Math.floor(v),a=u-i,b=v-j,k=j*(GN+1)+i;return(HG[k]*(1-a)+HG[k+1]*a)*(1-b)+(HG[k+GN+1]*(1-a)+HG[k+GN+2]*a)*b};
// everything heaves together, but nothing moves where the maker stands
const HEAVE=/*glsl*/`float heave(vec2 p){float q=smoothstep(2.5,9.,length(p-uSp.xz));return uRun*uLive*q*(.17*sin(p.x*.22-p.y*.13-uTime*.75)+.1*sin(p.x*.13+p.y*.31+uTime*.53)+.07*sin(p.x*.5+uTime*1.1));}`;
const heave=(x,z,U)=>U.uRun.value*U.uLive.value*smooth(2.5,9,Math.hypot(x,z))*(.17*Math.sin(x*.22-z*.13-U.uTime.value*.75)+.1*Math.sin(x*.13+z*.31+U.uTime.value*.53)+.07*Math.sin(x*.5+U.uTime.value*1.1));
const INK=/*glsl*/`
const vec3 NAVY=vec3(.129,.247,.378),BLUE=vec3(.196,.400,.545),PALE=vec3(.795,.870,.830),WHITE=vec3(.968,.953,.882);
uniform sampler2D uFoam;
vec3 paper(vec3 c,vec2 p){return c*(1.+.05*uRun*(vn(p*vec2(3.,31.))+vn(p*vec2(47.,9.))-1.));}
// one field, four thresholds: navy always lies inside blue, blue inside pale, as the blocks were printed over each other
vec3 stroke(vec2 q,float lift,float px){vec2 w=q+vec2(0.,.55*vn(q*vec2(.13,.35)+3.)+.22*vn(q*vec2(.5,.9)));
 float f=vn(vec2(w.x*.27,w.y*1.35))*.66+.34*vn(vec2(w.x*.6+9.,w.y*2.9))+.035*(vn(q*vec2(2.,16.))-.5)-lift;float e=clamp(fwidth(f)*.8,.0015,.06);
 vec3 c=WHITE;c=mix(c,PALE,smoothstep(.40-e,.40+e,f));c=mix(c,BLUE,smoothstep(.50-e,.50+e,f));c=mix(c,NAVY,smoothstep(.575-e,.575+e,f+.05*(vn(w*vec2(.7,2.))-.5)));return c;}
// the ribs in the hollow of a wave, with drops
vec3 ribs(vec2 a){float s=a.x+.35*sin(a.y*1.3)+.22*vn(a*vec2(.7,1.6)),e=fwidth(s)*1.1+.004,b=fract(s),w=.17+.12*vn(vec2(floor(s)*7.,a.y*.9));vec3 c=mix(NAVY,BLUE,smoothstep(.0,e,b)*smoothstep(w+e,w,b));
 vec2 g=a*vec2(5.2,6.4),i=floor(g),f=fract(g)-.5;float h=h1(i+7.),r=.10+.17*h1(i+3.);f+=(vec2(h1(i+1.),h1(i+2.))-.5)*.5;float an=atan(f.y,f.x);r*=1.+.22*sin(an*3.+h*20.)+.12*sin(an*5.+h*9.);float ew=fwidth(length(f))+.01;return mix(c,WHITE,step(.62,h)*smoothstep(r+ew,r-ew,length(f)));}
`;
const SHEET_V=/*glsl*/`${COMMON}${HEAVE}in float face;out vec2 vUv;out vec3 vP,vO,vN;out float vF;uniform vec4 uKind;uniform vec3 uMid;uniform mat4 uInst;
// uKind: 1 wave, 2 boat, 3 far; amount
void main(){vUv=uv;vF=face;vec3 p=uSp+(position-uSp)*(1.-.028*uKind.w);vO=p;vec3 q=p;if(uKind.x<1.5){q.y+=heave(q.xz)*uKind.y;
  // the crest leans forward and comes back; the claws open and close
  float up=clamp((p.y-1.)/13.,0.,1.),t=uTime*.42;vec2 d=normalize(vec2(.75,.66));q.xz+=d*up*up*uKind.z*uLive*uRun*sin(t);q.y-=up*up*uKind.z*.5*uLive*uRun*(.5+.5*sin(t));float lip=smoothstep(.52,.75,up)*smoothstep(.36,.46,uv.x);q+=vec3(sin(p.x*2.1+uTime*1.7),sin(p.y*2.7+uTime*1.3)*.8,cos(p.x*1.7-uTime*1.5))*.06*lip*uKind.z*uLive*uRun;}
 else if(uKind.x<2.5){vec3 r=q-uMid;float a=.03*sin(uTime*.62+uMid.x)*uLive*uRun,b=.022*sin(uTime*.8+uMid.z)*uLive*uRun;r.xy=mat2(cos(a),sin(a),-sin(a),cos(a))*r.xy;r.zy=mat2(cos(b),sin(b),-sin(b),cos(b))*r.zy;q=uMid+r;q.y+=heave(uMid.xz);}
 vec4 w=uInst*vec4(q,1.);vP=w.xyz;vN=mat3(uInst)*normal;gl_Position=projectionMatrix*viewMatrix*w;}`;
const SHEET_F=/*glsl*/`${COMMON}${INK}in vec2 vUv;in vec3 vP,vO,vN;in float vF;out vec4 o;uniform sampler2D uPrint,uMask;uniform sampler2D uM1,uM3;uniform vec3 uPick;uniform vec4 uKind;uniform float uCopy;
void main(){float sd=(dot(texture(uMask,vUv).rgb,uPick)-.502)*21.25;if(vUv.x<0.||vUv.x>1.||vUv.y<0.||vUv.y>1.)sd=-9.;float sp=atSpot()*(1.-uCopy);
 vec3 s=spot(vP);vec3 n=normalize(vN),r0=normalize(vO-uSp),v=normalize(vP-cameraPosition);float d=distance(vP,cameraPosition);
 // how squeezed the print was here, and from how far another side it is seen now
 float sq=abs(dot(n,normalize(vP-uSp))),turn=dot(r0,v);if(uCopy>.5){sq=abs(dot(normalize(cross(dFdx(vO),dFdy(vO))),r0));turn=0.;}
 float ok=vF>.5?0.:max(smoothstep(.16,.32,sq),smoothstep(.95,.99,turn));vec3 pr=texture(uPrint,vUv).rgb;
 float still=sp*(1.-uRun),grow_=2.2*still,a=1.;vec3 c;
#ifdef BOAT
 c=pr;a=smoothstep(-.35,.35,sd+.3*grow_);if(vF>.5)c*=.94;
#elif defined(FAR)
 c=pr;a=smoothstep(-.35,.35,sd+.3*grow_)*(uKind.y>.5?1.:step(uRun,vn(vUv*vec2(300.,90.))*.9+.02));
#else
 // where the print says nothing: ribs low in front, foam above and behind
 vec2 A=vec2(vUv.x*1000./34.+(1.-vUv.y)*4.2,(1.-vUv.y)*11.);float up=smoothstep(-.03,.03,vP.y+2.6*vn(vO.xy*.6)-6.);vec3 m=abs(normalize(cross(dFdx(vO),dFdy(vO))));vec2 fu=m.y>.72?vO.xz:m.z>m.x?vO.xy:vO.zy;vec3 fo=texture(uFoam,fu*.2).rgb;
 #ifdef SEA
 {float e=min(vUv.x,1.-vUv.x)*1000.-14.-46.*vn(vO.xz*vec2(.35,2.1)),b=vUv.y*671.-10.-40.*vn(vO.xz*vec2(.5,1.7)+7.),k=max(ok,sp);k*=smoothstep(-6.,6.,min(e,b)+(1.-uRun)*200.);k=smoothstep(.42,.58,k+.35*(vn(vO.xz*vec2(.7,3.3))-.5)*(1.-still));a=smoothstep(-.35,.35,sd+.3*grow_)*k;if(a<.04)discard;o=vec4(paper(grow(pr,s),vec2(0.)),a);return;}
 #endif
 vec3 own=vF>.5?mix(stroke(vec2(vO.y*1.1,(vO.x+vO.z)*1.25),.02,0.),fo,smoothstep(-.03,.03,vO.y-2.2-4.4*vn((vO.xz+vO.y*.2)*vec2(.8,.7)))):mix(ribs(A),fo,up);
 if(vUv.x<.001&&vF<.5){float x=-vUv.x*1000.;vec2 m=vec2(x,(1.-vUv.y)*671.6-.6*x-.003*x*x);vec2 mu=vec2(m.x/1000.,1.-m.y/671.6);float ms=(dot(texture(uMask,mu).rgb,uPick)-.502)*21.25;own=mix(own,texture(uPrint,mu).rgb,smoothstep(.5,1.5,ms)*step(m.y,470.));}
 float in_=smoothstep(-.4,.4,sd+grow_);float w=in_*mix(ok,1.,sp);c=mix(own,pr,w);
 // one dark line where the surface turns away
 float nv=abs(dot(n,v)),lw=fwidth(nv);float ln=smoothstep(lw*1.6,lw*.7,nv)*(1.-still)*step(lw,.35);c=mix(c,NAVY,ln*(1.-w*.6));
 {float un=max(texture(uM1,vUv).g,texture(uM3,vUv).b),u2=(un-.502)*21.25;a=vUv.x<.001?1.:max(smoothstep(-.35,.35,sd+.3*grow_),smoothstep(-.6,.2,u2)*step(vUv.y,.45));}
#endif
 if(a<.04)discard;o=vec4(paper(grow(c,s),vec2(0.)),a);}`;
const SEA_V=/*glsl*/`${COMMON}${HEAVE}out vec3 vP,vN,vO;uniform float uDown;void main(){vec3 p=position;vO=p;float d=length(p.xz-uSp.xz);p.y+=heave(p.xz);p.y-=uDown*smoothstep(3.5,6.,d);vP=p;vN=normal;gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`;
const SEA_F=/*glsl*/`${COMMON}${INK}in vec3 vP,vN,vO;out vec4 o;void main(){vec3 s=spot(vP),n=normalize(vN),v=normalize(vP-cameraPosition);float d=distance(vP,cameraPosition),px=min(.4,d/uRes.y*2.);float far=smoothstep(30.,130.,d);
 vec2 q=vec2(vO.x+.35*vO.z,vO.z-.12*vO.x);q.x-=uTime*.12*uRun;vec3 c=stroke(q*mix(1.,.28,far),mix(.015+.022*clamp(vO.y,-1.5,3.5),-.05,far),px*.5);
 vec3 fo=texture(uFoam,vO.xz*.17).rgb;{float f=vn(vec2(q.x*.31,q.y*.6)+2.);c=mix(c,fo,step(.9,min(c.r,c.b)*1.06)*smoothstep(.36,.40,f)*(1.-far));}float top=smoothstep(-.05,.05,vO.y-2.3-2.2*vn(vO.xz*vec2(.22,.4)))*(1.-far);c=mix(c,fo,top);
 float nv=abs(dot(n,v)),lw=fwidth(nv);c=mix(c,NAVY,smoothstep(lw*1.7,lw*.8,nv)*step(lw,.2)*(1.-far*.7));c=mix(c,NAVY,smoothstep(300.,900.,d)*.8);o=vec4(paper(grow(c,s),vP.xz*.4),1.);}`;
const SKY_F=/*glsl*/`${COMMON}in vec3 vP;out vec4 o;uniform sampler2D uSky,uPrint;void main(){vec3 s=spot(vP);vec3 r=normalize(vP-uSp);float a=atan(r.x,-r.z);
 float el=asin(clamp(r.y,-1.,1.));vec2 q=vec2(a*3.,el*5.);vec2 dir=r.xz/max(.25,length(r.xz))*2.2;float n=vn(dir*1.3+vec2(el*2.6,3.))*.6+vn(dir*3.1+vec2(7.,el*6.))*.28+vn(dir*8.+el*17.)*.12;
 vec3 own=mix(vec3(.553,.545,.514),vec3(.925,.890,.835),smoothstep(-.01,.17,el+.02*(vn(vec2(a*9.,el*40.))-.5)));own=mix(own,vec3(.922,.842,.680),smoothstep(-.012,.012,el-.30-.34*(n-.5))*.95);own=mix(own,vec3(.965,.930,.865),smoothstep(-.02,.02,n-.60)*smoothstep(.25,.4,el));own=mix(own,own*vec3(.97,.95,.90),smoothstep(.7,1.4,el));own*=1.+.035*(vn(r.xy*vec2(330.,60.)+r.z*90.)+vn(r.zy*vec2(290.,410.))-1.)*.8;float in_=inside(s),e=min(min(s.x,1.-s.x),1.-s.y),fr=mix(1.,smoothstep(0.,.2,e),uRun);
 vec3 c=mix(own,texture(uSky,s.xy).rgb,in_*fr);c=mix(c,texture(uPrint,s.xy).rgb,in_*(1.-uRun));o=vec4(grow(c,s),1.);}`;
const DV=/*glsl*/`${COMMON}out vec3 vP;void main(){vP=position;gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);}`;

export default async function(R,step){await step(.04);const NM=['print','sky','m1','m2','m3','foam'],I={};let k=0;await Promise.all(NM.map(async n=>{I[n]=await load(`hokusai_${n}.webp`);await step(.04+.3*++k/NM.length)}));fill();await step(.45);
 const w=new Print(R,{fov:FOV,ratio:1000/P.H,shift:SH,eye:P.E}),rnd=RNG(1831),U=w.U,X={uPrint:{value:tex(I.print)},uFoam:{value:tex(I.foam,true)},uSky:{value:tex(I.sky)}},M=[tex(I.m1),tex(I.m2),tex(I.m3)],PK={front:[0,0],middle:[0,1],swell:[0,2],wave:[1,0],back:[1,1],fuji:[1,2],boat1:[2,0],boat2:[2,1],boat3:[2,2],boat3b:[2,2]};
 w.mesh(new THREE.SphereGeometry(1500,64,32),w.mat(DV,SKY_F,X)).renderOrder=-2;
 // ---- the sea all around: fine near the middle, coarse far away
 {const ax=[];for(let v=-1300;v<1300;){ax.push(v);const a=Math.abs(v);v+=a<34?.5:Math.min(90,.5+(a-34)*.09)}ax.push(1300);const n=ax.length,pos=new Float32Array(n*n*3),ix=[];for(let j=0;j<n;j++)for(let i=0;i<n;i++){const x=ax[i],z=ax[j];pos.set([x,sea(x,-z),z],(j*n+i)*3);if(i<n-1&&j<n-1){const a=j*n+i;ix.push(a,a+n,a+1,a+1,a+n,a+n+1)}}const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(pos,3));g.setIndex(ix);g.computeVertexNormals();w.mesh(g,w.mat(SEA_V,SEA_F,{...X,uDown:{value:.1}}))}
 await step(.7);
 // ---- the layers of the print
 const G={},ID=new THREE.Matrix4(),put=(n,o={})=>{const q=P.layers.find(l=>l.n===n),g=G[n]||(G[n]=sheet(q,P)),[t,c]=PK[n],boat=!!q.boat,far=n==='fuji'||n==='back',mid=new THREE.Vector3();if(boat){g.computeBoundingBox();g.boundingBox.getCenter(mid);mid.y=g.boundingBox.min.y+.4}
  return w.mesh(g,w.mat(SHEET_V,SHEET_F,{...X,uMask:{value:M[t]},uM1:{value:M[0]},uM3:{value:M[2]},uPick:{value:new THREE.Vector3(c===0?1:0,c===1?1:0,c===2?1:0)},uKind:{value:new THREE.Vector4(boat?2:far?3:1,n==='back'?0:1,n==='wave'?.8:0,q.sea?1:0)},uMid:{value:mid},uInst:{value:o.m||ID},uCopy:{value:o.m?1:0}},{defines:boat?{BOAT:1}:far?{FAR:1}:q.sea?{SEA:1}:{},alphaToCoverage:true}))};
 for(const n of['fuji','back','swell','boat2','wave','boat3','boat3b','middle','boat1','front'])put(n);
 // ---- more great waves, where the print stops: the same wave, turned and mirrored
 const blocks=[];
 for(const[x,z,r,s,f]of WV){const m=new THREE.Matrix4().makeTranslation(x,-2.6*s,z).multiply(new THREE.Matrix4().makeRotationY(r)).multiply(new THREE.Matrix4().makeScale(s*f,s,s)).multiply(new THREE.Matrix4().makeTranslation(4,0,18));put('wave',{m});for(const u of[-5,0,5])blocks.push([x+Math.cos(r)*u*s,z-Math.sin(r)*u*s,3.4*s])}
 // ---- spray from the claws: flat white drops, as in the print
 {const n=420,g=new THREE.InstancedBufferGeometry(),p=[0,0,0],ix=[],a=new Float32Array(n*4);for(let i=0;i<7;i++){p.push(Math.cos(i*.8976),Math.sin(i*.8976),0);ix.push(0,i+1,(i+1)%7+1)}for(let i=0;i<n*4;i++)a[i]=rnd();g.setAttribute('position',new THREE.BufferAttribute(new Float32Array(p),3));g.setIndex(ix);g.setAttribute('iR',new THREE.InstancedBufferAttribute(a,4));g.instanceCount=n;
  w.mesh(g,w.mat(COMMON+`in vec4 iR;out float vA;void main(){float T=3.4+3.*iR.x,t=fract(uTime/T+iR.y);float u=iR.z;vec3 q=vec3(mix(-3.4,1.9,u)+2.6*t*(.4+iR.w),mix(9.6,6.2,u*u)+(iR.w-.5)*2.4-9.5*t*t+1.2*t,-16.5+3.*iR.x-2.*(1.-u)+t*1.6);float r=mix(.03,.10,pow(iR.x,3.))*uRun*smoothstep(0.,.12,t)*smoothstep(1.,.8,t);float an=atan(position.y,position.x);vec3 R=vec3(viewMatrix[0][0],viewMatrix[1][0],viewMatrix[2][0]),Up=vec3(viewMatrix[0][1],viewMatrix[1][1],viewMatrix[2][1]);q+=(R*position.x+Up*position.y)*r*(1.+.28*sin(an*2.+iR.w*30.)+.18*sin(an*3.+iR.y*40.));vA=uRun;gl_Position=projectionMatrix*viewMatrix*vec4(q,1.);}`,COMMON+`in float vA;out vec4 o;void main(){if(vA<.02)discard;o=vec4(.975,.955,.90,1.);}`))}
 // you cannot walk through the wave itself: the same distances as the picture
 const wg=G.wave.grid,solid=(x,z)=>{const d=-z;if(d<8||d>32)return false;const y0=sea(x,d);for(const h of[.5,1.7]){const i=Math.round((500+x/d*P.F-wg.q.x)/wg.st),j=Math.round((P.HZ-(y0+h-P.E)/d*P.F-wg.q.y)/wg.st);if(i<0||j<0||i>=wg.w||j>=wg.h)continue;const k=j*wg.w+i;if(!wg.on(k))continue;const f=wg.q.lo+wg.D[k]/65535*(wg.q.hi-wg.q.lo);if(d>f-.35&&d<f+wg.T[k]/255*wg.q.tm+.5)return true}return false};
 for(const[x,z,r]of[[.9,-12.9,.8],[3.2,-13.1,.8],[5.4,-13.3,.8],[-1,-12.7,.6],[-7,-15.3,1],[-8.6,-15.3,.9]])blocks.push([x,z,r]);
 await step(1);
 const start={x:0,z:0,yaw:0,pitch:0,eye:P.E-sea(0,0)};
 return{world:w,ground:(x,z)=>sea(x,-z)+heave(x,z,U),start,eye:1.65,fov:FOV,shift:SH,mark:1,far:2200,radius:46,blocks,speed:2,name:'hokusai',free:(x,z)=>!solid(x,z)}}
