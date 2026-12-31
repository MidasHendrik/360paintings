/* Stage: for smooth painting in exact perspective. The painting is taken apart (tools/stage_*.py):
   - plate: the painting without its figures, thrown onto walls and ground from the painter's spot
   - materials: pieces of the painting, flattened, for everything he did not show
   - figures: cut out, given volume, with their own paint; they can walk
   Same outside as World in engine.js, so that main.js does not need to know the difference. */
import*as THREE from'three';import{clamp,RNG}from'./util.js';
THREE.ColorManagement.enabled=false;export{THREE};
export const load=async n=>{const i=new Image();i.src=typeof ASSETS!=='undefined'?ASSETS[n]:'/world/'+n;await i.decode();return i};
const tex=(i,wrap)=>{const t=new THREE.Texture(i);t.generateMipmaps=true;t.minFilter=THREE.LinearMipmapLinearFilter;t.anisotropy=8;t.wrapS=t.wrapT=wrap?THREE.RepeatWrapping:THREE.ClampToEdgeWrapping;t.needsUpdate=true;return t};
const V3=THREE.Vector3,G3={glslVersion:THREE.GLSL3};
const COMMON=/*glsl*/`precision highp float;precision highp sampler2D;
uniform float uTime,uLive,uDraw,uRun,uSolid;uniform vec3 uSp,uWall,uHaze;uniform vec4 uCamS; // tangent of half the height, shape, shift, -
float h1(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h1(i),h1(i+vec2(1,0)),f.x),mix(h1(i+vec2(0,1)),h1(i+vec2(1,1)),f.x),f.y);}
vec3 spot(vec3 p){vec3 r=p-uSp;float z=-r.z;return vec3(vec2(r.x/uCamS.y,r.y)/max(z,.01)/uCamS.x*.5+.5+vec2(0.,uCamS.z*.5),z);}
float atSpot(){return 1.-smoothstep(.1,.5,distance(cameraPosition,uSp));}
vec3 grow(vec3 c,vec3 s){float e=s.z<.05?1.4:min(1.4,length(max(abs(s.xy-.5)-.5,0.)));return e<=0.||uDraw>=3.?c:mix(uWall,c,smoothstep(.1,.35,uDraw-1.2*e+.3*(vn(s.xy*vec2(26.,9.))-.5)));}
float melt(vec3 p){vec2 q=spot(p).xy;return vn(q*vec2(120.,70.))*.55+vn(q*vec2(31.,22.))*.45;}
vec3 haze(vec3 c,float d){return mix(c,uHaze,.62*(1.-exp(-max(0.,d-12.)*.011)));}
`;
const BV=/*glsl*/`in vec3 tint;out vec2 vUv;out vec3 vP,vT;void main(){vUv=uv;vT=tint;vec4 p=modelMatrix*vec4(position,1.);vP=p.xyz;gl_Position=projectionMatrix*viewMatrix*p;}`;
const BF=/*glsl*/`${COMMON}in vec2 vUv;in vec3 vP,vT;out vec4 o;uniform sampler2D uMap,uPlate,uDepth;uniform float uPass;
#ifdef GROUND
uniform sampler2D uPav,uRefl,uKerb;uniform vec2 uRes;uniform float uWet;
PAVEMENT
#endif
#ifdef SKYDOME
uniform sampler2D uSky;
#endif
void main(){vec3 s=spot(vP);float d=distance(vP,cameraPosition);
 if(uPass>.5){o=vec4(s.z,0.,0.,1.);return;}
 float in_=step(.02,s.z)*step(0.,s.x)*step(0.,s.y)*step(s.x,1.)*step(s.y,1.),sp=atSpot(),fr=mix(1.,smoothstep(0.,.06,min(s.x,1.-s.x)+.02*vn(vP.xy*2.+vP.z)),uRun);
#ifdef SKYDOME
 fr=mix(1.,smoothstep(0.,.22,min(min(s.x,1.-s.x),1.-s.y)),uRun);
#endif

#ifdef SKYDOME
 vec3 r=normalize(vP-uSp);float a=atan(r.x,-r.z),q=1.;float f=abs(fract(a/2.1+.25)*2.-1.)-.5;a=f*1.05;float el=asin(r.y);el=el>0.?.4*(1.-exp(-el/.4)):el;vec2 u=vec2(tan(a)/uCamS.y,tan(el)/cos(a))/uCamS.x*.5+.5+vec2(0.,uCamS.z*.5);
 vec3 own=texture(uSky,clamp(u,.01,.99)).rgb;own=mix(own,own*vec3(.93,.96,1.),smoothstep(.4,1.3,asin(r.y)));own*=1.+.03*(vn(r.xz*9.+uTime*.01)-.5);
 vec3 same=in_>.5?mix(own,texture(uSky,s.xy).rgb,fr):own;vec3 c=mix(same,texture(uPlate,s.xy).rgb,in_*sp*mix(1.,fr,uRun));o=vec4(grow(c,s),1.);return;
#else
 float vis=step(s.z,texture(uDepth,s.xy).r*1.02+.35),k=d/max(s.z,.1),w;vec3 own;
 #ifdef GROUND
 float pv=pave(vP.xz);vec2 kb=texture(uKerb,vP.xz/160.+.5).rg;float ks=smoothstep(3.02,2.98,kb.r);pv=max(pv,ks);own=mix(texture(uMap,vP.xz/7.68).rgb*(.95+.1*vn(vP.xz*.35)),texture(uPav,vP.xz/4.).rgb,pv);own=mix(own,vec3(.80,.79,.745),smoothstep(6.,34.,d)*.55*(1.-pv));
 own=mix(own,own*1.09,smoothstep(.16,.13,abs(kb.r-2.86))*smoothstep(60.,20.,d));own*=1.-.42*smoothstep(.1,.02,abs(kb.r-3.05))*smoothstep(60.,20.,d);
 float grain=vn(vP.xz*vec2(90.,34.))+vn(vP.zx*vec2(150.,60.));own*=1.+.05*(grain-1.)*smoothstep(7.,1.,d);
 w=smoothstep(30.,15.,s.z)*smoothstep(.12,.34,k);
 #else
 own=texture(uMap,vUv).rgb*vT;float grain=vn(vP.xy*vec2(16.,44.)+vP.z*21.)+vn(vP.zy*vec2(38.,90.));own*=1.+.07*(grain-1.)*smoothstep(26.,2.,d);own=haze(own,d);
 w=smoothstep(.12,.32,k)*smoothstep(5.,9.,s.z);
 #endif
 fr*=mix(smoothstep(0.,.16,s.y+.03*vn(vP.xz*3.)),1.,sp);vec3 ph=texture(uPlate,s.xy).rgb;float df=distance(ph,own);
 #ifndef GROUND
 w*=1.-smoothstep(.34,.52,df);
 #endif
 w*=1.-smoothstep(1.5,6.,distance(cameraPosition,uSp));
 #ifdef GROUND
 w=0.;
 sp*=1.-uRun;
 #endif
 w=in_*vis*max(w*fr,sp*mix(1.,fr,uRun));vec3 c=mix(own,ph,w);
 #ifdef GROUND
 float wet=uRun*uWet;vec2 su=gl_FragCoord.xy/uRes,n=vec2(vn(vP.xz*7.+uTime*.35)-.5,vn(vP.xz*vec2(5.,13.)-uTime*.3)-.5);vec4 rf=vec4(0);for(int i=0;i<4;i++)rf+=texture(uRefl,su+n*vec2(.012,.05)+vec2(0.,-.012+.011*float(i)));rf*=.25;
 float pud=mix(.26+.4*smoothstep(.55,.75,vn(vP.xz*.8+3.)),.5,pv)*(.72+.5*vn(vP.xz*vec2(3.,26.)));c=mix(c,rf.rgb/max(rf.a,.01)*.9+.05,rf.a*pud*wet);
 // drops: small rings that open and vanish
 if(d<13.){float add=0.;for(int i=0;i<2;i++){vec2 q=vP.xz*(2.1+float(i)*1.3)+float(i)*17.3,c0=floor(q);float t=uTime*.9*uLive+h1(c0)*9.,id=floor(t);vec2 m=vec2(h1(c0+id*1.7),h1(c0-id*2.3))*.6+.2;float a=fract(t),r=length(fract(q)-m);add+=smoothstep(.022,.0,abs(r-a*.2))*(1.-a)*(1.-a)*step(.35,h1(c0+id));}c+=vec3(.1,.1,.09)*add*wet*smoothstep(13.,3.,d);}
 #endif
 o=vec4(grow(c,s),1.);
#endif
}`;
const FV=/*glsl*/`${COMMON}in vec4 leg;in float face;uniform vec4 uGait;out vec2 vUv;out vec3 vP;out float vF;
void main(){vUv=uv;vF=face;vec3 p=position;float f=uGait.x,s=sin(f),c=cos(f);p.x+=leg.x*(1.-c);p.z+=leg.y*s;p.y+=leg.z*max(0.,sign(leg.y)*c)+uGait.y*(1.-abs(c))*.5;p.x+=uGait.z*max(0.,p.y-.6)*.02*s;vec4 q=modelMatrix*vec4(p,1.);vP=q.xyz;gl_Position=projectionMatrix*viewMatrix*q;}`;
const FF=/*glsl*/`${COMMON}in vec2 vUv;in vec3 vP;in float vF;out vec4 o;uniform sampler2D uAtlas,uCut;uniform float uMirror,uMelt;
void main(){if(uMelt>.5&&melt(vP)<smoothstep(.08,.72,uRun)*1.02)discard;float a=texture(uCut,vUv).r;a=clamp((a-.5)/max(fwidth(a),.04)+.5,0.,1.);if(a<.04||(uMirror>.5&&vP.y<0.))discard;float d=distance(vP,cameraPosition);vec3 c=texture(uAtlas,vUv).rgb;c*=mix(1.,.9,vF);float g=vn(vP.xy*vec2(70.,34.))+vn(vP.zy*vec2(60.,110.));c*=1.+.08*(g-1.)*smoothstep(2.2,.5,d);c=mix(c,haze(c,d+6.),uRun*step(.5,uSolid)*.6);vec3 s=spot(vP);o=vec4(grow(c,s),uMirror>.5?1.:a);}`;
const SV=/*glsl*/`${COMMON}in vec3 col;in vec4 limb;in float kind;uniform vec4 uGait;uniform mat3 uFace;uniform float uAmp;out vec3 vP,vC,vN,vL,vR,vF,vE;out float vK;uniform vec3 uQd;
void turn(inout vec3 p,inout vec3 n,float y,float z,float a){float s=sin(a),c=cos(a);vec2 q=vec2(p.y-y,p.z-z);p.y=y+q.x*c+q.y*s;p.z=z+q.y*c-q.x*s;n.yz=vec2(n.y*c+n.z*s,n.z*c-n.y*s);}
void main(){vec3 p=position,n=normal;vR=p;/* no ruler lines */if(kind>2.5&&limb.x<5.)p+=.011*(vec3(vn(p.yz*2.7+p.x),vn(p.xz*2.7+p.y+5.),vn(p.xy*2.7+p.z+9.))-.5);float f=uGait.x,s=sin(f);
 if(limb.x>5.){float a=-uGait.w/limb.z;turn(p,n,limb.y,limb.w,-a);}
 else if(limb.x!=0.){float a=.37*s*limb.x*uAmp*smoothstep(limb.y+.05,limb.y-.17,position.y);
  if(abs(limb.x)>.99)turn(p,n,limb.z,limb.w,-.62*uAmp*max(0.,cos(f)*limb.x)*(1.-.35*s*limb.x)*smoothstep(limb.z+.06,limb.z-.07,position.y));
  turn(p,n,limb.y,limb.w,a);}
 p.y-=.82*(1.-cos(.37*s*uAmp))*uGait.z;p.x+=uGait.y*sin(f)*p.y;vL=uFace*p;vec4 q=modelMatrix*vec4(vL,1.);vP=q.xyz;vN=mat3(modelMatrix)*(uFace*n);vF=uFace*n;vE=(cameraPosition-vP)*mat3(modelMatrix);vC=col;vK=kind;gl_Position=projectionMatrix*viewMatrix*q;}`;
const SF=/*glsl*/`${COMMON}in vec3 vP,vC,vN,vL,vR,vF,vE;in float vK;out vec4 o;uniform sampler2D uAtlas,uCut;uniform vec4 uQ,uQuv;uniform vec3 uQd;uniform float uMirror,uMelt;uniform vec2 uLens;
void main(){if(uMirror>.5&&vP.y<0.)discard;if(uMelt>.5&&melt(vP)>=smoothstep(.08,.72,uRun)*1.02)discard;
 float d=distance(vP,cameraPosition);vec3 V=normalize(cameraPosition-vP),n=normalize(vN);bool in_=vK>1.5&&vK<2.5&&dot(n,V)<0.;
 // soft light from a pale wet sky, a little stronger from the open street at the left
 float up=n.y*.5+.5,L=.62+.5*up+.10*dot(n,normalize(vec3(-.6,.2,.45)));vec3 c=vC;
 if(vK<.5){float a=atan(n.x,n.z),fo=vn(vec2(a*3.2+vR.y*1.4,vR.y*2.3))+.5*vn(vec2(vR.x*24.+vR.z*17.,vR.y*7.));c*=.86+.2*fo;c=mix(c,c*vec3(.94,1.,1.07)+.035,smoothstep(.55,1.,up));}
 else if(vK<1.5)L=.74+.3*up+.12*dot(n,normalize(vec3(-.6,.2,.45)));
 else if(vK<2.5){if(in_){c=mix(vec3(.48,.44,.455),vC*.6,.3);L=.8+.25*(1.-up);}else{float si=dot(n,normalize(vec3(-.8,.25,.3)));L=.66+.28*up+.34*si;c=mix(c,vec3(.74,.75,.75),.3*pow(up,4.)*smoothstep(-.1,.6,si));}}
 else if(vK<3.5){float h=pow(max(0.,1.-abs(dot(n,V))),3.);c=mix(c,vec3(.62,.66,.66),.28*h+.10*smoothstep(.8,1.,up));}
 if(vK>1.5)c=mix(vec3(dot(c,vec3(.3,.59,.11))),c,.74);c*=L;float own=0.;
 // the painted front, laid on the body as Caillebotte saw it: only where the body looks at him
 if(uQd.x>0.){vec3 e=normalize(vec3(-uQd.y,uQd.z-vL.y,uQd.x-vL.z)),nl=normalize(vF);float D=uQd.x-vL.z;vec2 pc=vec2(500.+(vL.x+uQd.y)*uLens.x/D,uLens.y-(vL.y-uQd.z)*uLens.x/D),q=(pc-uQ.xy)/uQ.zw;
  float sd=dot(normalize(vE),e),fc=smoothstep(.16,.5,dot(nl,e))*mix(smoothstep(.62,.86,sd),smoothstep(.955,.985,sd),vK<1.5?smoothstep(1.34,1.5,vL.y):0.);if(all(greaterThan(q,vec2(0.)))&&all(lessThan(q,vec2(1.)))){vec2 uv=vec2(uQuv.x+uQuv.z*q.x,1.-uQuv.y-uQuv.w*q.y);vec2 px=vec2(1.6)/vec2(textureSize(uCut,0));float a=smoothstep(.8,1.,min(min(textureLod(uCut,uv+vec2(px.x,0.),0.).r,textureLod(uCut,uv-vec2(px.x,0.),0.).r),min(textureLod(uCut,uv+vec2(0.,px.y),0.).r,textureLod(uCut,uv-vec2(0.,px.y),0.).r)));own=a*fc;c=mix(c,textureLod(uAtlas,uv,0.).rgb,own);}}
 // brushwork: broad patches of tone, and strokes that follow the form; strokes keep their size on the screen
 float k=clamp(9./d,1.2,7.),pt=vn(vR.xy*3.1+vR.z*2.3)*.6+vn(vR.zy*6.7+vR.x*4.)*.4,st=vK>1.5&&vK<3.5?vn(vec2(atan(n.x,n.z)*7.+vR.x*9.,vR.y*3.)*k*.7)+vn(vR.zx*vec2(5.,17.)*k*.6):vn(vec2(vR.x*22.+vR.z*15.,vR.y*5.)*k*.55)+vn(vec2(vR.z*26.-vR.x*11.,vR.y*7.)*k*.55+3.);
 vec3 bz=c;float fa=vK>.5&&vK<1.5||vK<.5&&vR.y>1.5&&vR.y<1.68&&abs(vR.x)<.12?.35:1.;c*=1.+(.20*(pt-.5)+.17*(st-1.))*fa;c+=(vec3(.030,.004,-.030)*(vn(vR.xy*4.3+vR.z*5.+9.)-.5)+vec3(-.02,.0,.026)*(vn(vR.zy*vec2(9.,4.)*k*.4+21.)-.5))*(vK>.5&&vK<1.5?.5:1.);if(own>0.)c=mix(c,bz,own);
 c=mix(c,haze(c,d+4.),uRun);vec3 s=spot(vP);o=vec4(grow(c,s),1.);}`;
const RV=/*glsl*/`${COMMON}in vec3 iR;out float vA;uniform float uPx;void main(){vec3 b=vec3(15.,8.,15.);float sp=6.5+2.*iR.x;vec3 q=iR*b;q.y-=uTime*sp;q.x+=uTime*.7;vec3 c=cameraPosition;q=mod(q-c+b*.5,b)+c-b*.5;vec3 d=normalize(vec3(-.1,1.,0.));float L=.16+.16*iR.z;q+=d*L*position.y;float z=distance(q,cameraPosition);vec3 sd=normalize(cross(q-cameraPosition,d));q+=sd*position.x*max(.0022,uPx*z*.9);vA=(1.-abs(position.y)*1.6)*smoothstep(.5,1.6,z)*smoothstep(7.5,4.,z)*step(.02,q.y)*uRun;gl_Position=projectionMatrix*viewMatrix*vec4(q,1.);}`;
const RF=/*glsl*/`precision highp float;in float vA;out vec4 o;void main(){o=vec4(.95,.94,.87,vA*.26);}`;

export class Stage{
 constructor(R,o){this.R=R;this.o=o;this.scene=new THREE.Scene();this.t=0;this.walkers=[];this.bg=[];const u=v=>({value:v}),T=Math.tan(o.fov*Math.PI/360);
  this.U={uTime:u(0),uLive:u(1),uDraw:u(9),uRun:u(1),uSolid:u(1),uSp:u(new V3(0,o.eye,0)),uWall:u(new V3()),uHaze:u(new V3(...o.haze)),uCamS:u(new THREE.Vector4(T,o.ratio,o.shift,0)),uPlate:u(null),uDepth:u(null),uPass:u(0),uSky:u(null),uAtlas:u(null),uCut:u(null),uRefl:u(null),uRes:u(new THREE.Vector2(1,1)),uWet:u(1),uMirror:u(0),uMelt:u(0),uPlayer:u(new V3()),uPx:u(.001)}}
 textures(q){for(const k of['plate','sky','atlas','cut'])this.U['u'+k[0].toUpperCase()+k.slice(1)].value=tex(q[k])}
 mat(map,def={},extra={}){return new THREE.ShaderMaterial({...G3,vertexShader:BV,fragmentShader:BF.replace('PAVEMENT',this.o.pave),defines:def,uniforms:{...this.U,uMap:{value:map},...extra},side:THREE.DoubleSide})}
 mesh(g,m){const o=new THREE.Mesh(g,m);o.frustumCulled=false;this.scene.add(o);this.bg.push(o);return o}
 // walls, roofs, chimneys: lists of quads per material
 quads(list,img,def){const p=[],uv=[],c=[],ix=[];for(const q of list){const o=p.length/3;q.p.forEach((v,i)=>{p.push(...v);uv.push(...(q.uv?q.uv[i]:[0,0]));c.push(...(q.c||[1,1,1]).map(x=>x*(q.s?q.s[i]:1)))});ix.push(o,o+1,o+2,o,o+2,o+3)}
  const g=new THREE.BufferGeometry(),A=(n,a,s)=>g.setAttribute(n,new THREE.BufferAttribute(new Float32Array(a),s));A('position',p,3);A('uv',uv,2);A('tint',c,3);g.setIndex(ix);return this.mesh(g,this.mat(img.isTexture?img:tex(img,true),def))}
 ground(cob,pav){const g=new THREE.PlaneGeometry(900,900,1,1);g.rotateX(-Math.PI/2);g.setAttribute('tint',new THREE.BufferAttribute(new Float32Array(12).fill(1),3));this.floor=this.mesh(g,this.mat(tex(cob,true),{GROUND:1},{uPav:{value:tex(pav,true)},uKerb:{value:this.o.kerb}}))}
 dome(){const g=new THREE.SphereGeometry(700,48,24);g.setAttribute('tint',new THREE.BufferAttribute(new Float32Array(g.attributes.position.count*3).fill(1),3));this.skyDome=this.mesh(g,this.mat(null,{SKYDOME:1}))}
 // a figure from the painting: front and back sheet, as thick as measured. Every point stays on the line it had in the picture
 figure(q,P){if(q.geo)return q.geo;const T=Uint8Array.from(atob(q.t),c=>c.charCodeAt(0)),K=Uint8Array.from(atob(q.m),c=>c.charCodeAt(0)),{gw,gh,st}=q,on=i=>K[i>>3]>>(i&7)&1,pos=[],uv=[],leg=[],fc=[],ix=[],px=(q.cx-500)/P.F*q.d,L=q.legs,E=P.E;
  for(let f=0;f<2;f++){const U=f&&q.back?q.back:q.uv,o=pos.length/3;for(let j=0;j<gh;j++)for(let i=0;i<gw;i++){const x=q.x+Math.min(i*st,q.w),y=q.y+Math.min(j*st,q.h),t=T[j*gw+i]/255*.7,d=q.d+(f?t:-t);pos.push((x-500)/P.F*d-px,E+(P.HZ-y)/P.F*d,-d+q.d);uv.push(U[0]+(U[2])*Math.min(i*st/q.w,1),1-U[1]-U[3]*Math.min(j*st/q.h,1));fc.push(f);
    let a=[0,0,0,0];if(L){const w=clamp((y-L[0])/(q.foot-8-L[0])),s=x<L[1]?0:1,k=w*w*(3-2*w)*.5+w*.5;a=L[3]==='x'?[(L[1]-L[2][s])/P.F*q.d*k,(s?1:-1)*.07*k,.05*k,0]:[0,(s?1:-1)*.3*k,.07*k,0]}leg.push(...a)}
   for(let j=0;j<gh-1;j++)for(let i=0;i<gw-1;i++){const a=o+j*gw+i,b=j*gw+i;if(on(b)||on(b+1)||on(b+gw)||on(b+gw+1))ix.push(a,a+gw,a+1,a+1,a+gw,a+gw+1)}}
  const g=new THREE.BufferGeometry(),A=(n,a,s)=>g.setAttribute(n,new THREE.BufferAttribute(new Float32Array(a),s));A('position',pos,3);A('uv',uv,2);A('leg',leg,4);A('face',fc,1);g.setIndex(ix);q.stride=L?(L[3]==='x'?Math.abs(L[2][1]-L[2][0])/P.F*q.d*1.05:.62):.7;return q.geo=g}
 // move(t, dt, self) may change x, z, turn, step (metres walked) of the figure
 put(q,P,o={}){const gait=new THREE.Vector4(),m=new THREE.ShaderMaterial({...G3,vertexShader:FV,fragmentShader:FF,uniforms:{...this.U,uGait:{value:gait}},side:THREE.DoubleSide,alphaToCoverage:true}),g=this.figure(q,P),e=new THREE.Mesh(g,m);g.boundingSphere||g.computeBoundingSphere();e.layers.enable(1);this.scene.add(e);
  const w={e,q,gait,x:o.x??(q.cx-500)/P.F*q.d,z:o.z??-q.d,y:o.y||0,turn:o.turn||0,flip:o.flip||1,size:o.size||1,step:o.step||0,sway:o.sway??1,move:o.move};e.visible=!o.hidden;w.x0=w.x;w.z0=w.z;w.place=()=>{e.position.set(w.x,w.y,w.z);e.rotation.y=w.turn;e.scale.set(w.size*w.flip,w.size,w.size);gait.set(w.step/q.stride*Math.PI,.03*(w.move||w.led?1:0),w.sway,0)};w.place();this.walkers.push(w);return w}
 // somebody or something with a real body (street.js). o.q: figure in the painting that lies on it, o.face: turn at rest, o.sheet: show the cut-out figure during the entrance
 geo(g){const b=new THREE.BufferGeometry(),A=(n,a,s)=>b.setAttribute(n,new THREE.BufferAttribute(new Float32Array(a),s));A('position',g.p,3);A('normal',g.n,3);A('col',g.c,3);A('limb',g.l,4);A('kind',g.k,1);b.setIndex(g.i);b.computeBoundingSphere();b.boundingSphere.radius*=1.15;return b}
 being(geo,o={},P){const gait=new THREE.Vector4(),q=o.q,px=q?(q.cx-500)/P.F*q.d:0,m=new THREE.ShaderMaterial({...G3,vertexShader:SV,fragmentShader:SF,side:THREE.DoubleSide,uniforms:{...this.U,uGait:{value:gait},uAmp:{value:o.amp??0},uFace:{value:new THREE.Matrix3().setFromMatrix4(new THREE.Matrix4().makeRotationY(o.face||0))},uQ:{value:new THREE.Vector4(...(q?[q.x,q.y,q.w,q.h]:[0,0,1,1]))},uQuv:{value:new THREE.Vector4(...(q?q.uv:[0,0,1,1]))},uQd:{value:new V3(q&&!o.plain&&!globalThis.__opt?.plain?-(o.z??-q.d):0,o.x??px,P?P.E:1.65)},uLens:{value:new THREE.Vector2(P?P.F:1,P?P.HZ:0)},uMelt:{value:o.melt?1:0}}}),e=new THREE.Mesh(geo,m);e.layers.enable(1);this.scene.add(e);
  const w={e,gait,m,x:o.x??px,z:o.z??(q?-q.d:0),y:o.y||0,turn:o.turn||0,flip:1,size:o.size||1,step:o.step||0,stride:o.stride||.68,amp:o.amp??0,move:o.move,far:o.far};w.x0=w.x;w.z0=w.z;w.t0=w.turn;w.place=()=>{e.position.set(w.x,w.y,w.z);e.rotation.y=w.turn;e.scale.setScalar(w.size);gait.set(w.step/(w.stride*w.size)*Math.PI,.004*w.amp,1,w.step/w.size);m.uniforms.uAmp.value=w.amp};w.place();this.walkers.push(w);return w}
 rain(n){const g=new THREE.InstancedBufferGeometry(),r=RNG(5);g.setAttribute('position',new THREE.BufferAttribute(new Float32Array([-1,-.5,0,1,-.5,0,1,.5,0,-1,.5,0]),3));g.setIndex([0,1,2,0,2,3]);const a=new Float32Array(n*3);for(let i=0;i<n*3;i++)a[i]=r();g.setAttribute('iR',new THREE.InstancedBufferAttribute(a,3));const m=new THREE.Mesh(g,new THREE.ShaderMaterial({...G3,vertexShader:RV,fragmentShader:RF,uniforms:this.U,transparent:true,depthWrite:false}));m.frustumCulled=false;m.renderOrder=9;this.scene.add(m);this.drops=m}
 spot(){}
 // how far away walls and ground are, seen from the painter's spot
 photo(){const U=this.U,rt=new THREE.WebGLRenderTarget(1320,1000,{type:THREE.FloatType,format:THREE.RedFormat,minFilter:THREE.NearestFilter,magFilter:THREE.NearestFilter}),c=new THREE.PerspectiveCamera(this.o.fov,this.o.ratio,.05,3000);c.position.copy(U.uSp.value);c.updateMatrixWorld();c.projectionMatrix.elements[9]=-this.o.shift;
  const v=this.walkers.map(w=>w.e.visible);this.walkers.forEach(w=>w.e.visible=false);if(this.drops)this.drops.visible=false;U.uPass.value=1;U.uDepth.value=null;this.R.setRenderTarget(rt);this.R.clear();this.R.render(this.scene,c);this.R.setRenderTarget(null);U.uPass.value=0;U.uDepth.value=rt.texture;this.walkers.forEach((w,i)=>w.e.visible=v[i]);if(this.drops)this.drops.visible=true;this.pd=rt}
 enter(t){const U=this.U,s=(a,b)=>{const x=clamp((t-a)/(b-a));return x*x*(3-2*x)};if(t>=6.2){U.uDraw.value=9;U.uRun.value=1;return 1}U.uDraw.value=t<.5?0:Math.min(2.98,.0001+(t-.5)*.5+Math.pow(clamp((t-1.8)/3.2),1.5)*1.9);U.uRun.value=s(2.6,5.4);return s(2.6,5)}
 reset(){for(const w of this.walkers){w.x=w.x0;w.z=w.z0;w.step=w.s0||0;if(w.t0!==undefined)w.turn=w.t0;w.gone=0;w.place()}this.o.reset&&this.o.reset()}
 update(cam,dt,px){this.t+=dt;const U=this.U;U.uTime.value=this.t;U.uPx.value=px/6;this.R.getDrawingBufferSize(U.uRes.value);const d=dt*(.45+.55*U.uLive.value);this.o.move&&this.o.move(this.t,d,cam.position);for(const w of this.walkers){if(w.move)w.move(w,d,this.t);if(w.move||w.led)w.place()}}
 render(cam){const R=this.R,U=this.U;if(!this.rt){this.rt=new THREE.WebGLRenderTarget(640,400);this.rc=new THREE.PerspectiveCamera();this.rc.matrixAutoUpdate=this.rc.matrixWorldAutoUpdate=false;this.rc.layers.set(1)}
  if(U.uRun.value>0){const m=new THREE.Matrix4().makeScale(1,-1,1);cam.updateMatrixWorld();this.rc.projectionMatrix.copy(cam.projectionMatrix);this.rc.projectionMatrixInverse.copy(cam.projectionMatrixInverse);this.rc.matrixWorldInverse.copy(cam.matrixWorldInverse).multiply(m);this.rc.matrixWorld.copy(m).multiply(cam.matrixWorld);U.uRefl.value=null;U.uMirror.value=1;const a=R.getClearAlpha();R.setClearColor(0,0);R.setRenderTarget(this.rt);R.clear();R.render(this.scene,this.rc);R.setRenderTarget(null);R.setClearColor(0,a);U.uMirror.value=0;U.uRefl.value=this.rt.texture}
  R.render(this.scene,cam)}
 dispose(){this.scene.traverse(o=>{o.geometry&&o.geometry.dispose();if(o.material){for(const k in o.material.uniforms){const v=o.material.uniforms[k].value;v&&v.isTexture&&v.dispose()}o.material.dispose()}});for(const r of[this.rt,this.pd])r&&r.dispose()}
}
