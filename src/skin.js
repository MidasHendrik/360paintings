// Real 3D models with digital paint. No picture is thrown on anything: a material is a small card of measured colours (five steps of light, each cool, middle and warm),
// the light is worked out on the real shape (tools/people/pack.py), and the marks are made here, on the model itself. They stay where they are: nothing changes when the visitor moves,
// there is only more to see close by, because small marks lie on top of the large ones, as in real paint.
import*as THREE from'three';
const open=async z=>{const m=new Uint8Array(z,0,2);return m[0]===31&&m[1]===139?await new Response(new Blob([z]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer():z};
export async function unpackFolk(z){const b=await open(z),n=new DataView(b).getUint32(0,true),J=JSON.parse(new TextDecoder().decode(new Uint8Array(b,4,n))),o=4+n,G={};
 for(const p of J.objs){const q=new Uint16Array(b,o+p.q,p.nv*3),P=new Float32Array(p.nv*3);for(let i=0;i<P.length;i++)P[i]=p.lo[i%3]+q[i]/65535*(p.hi[i%3]-p.lo[i%3]);const D=new Int32Array(b,o+p.i,p.ni),I=p.nv>65535?new Uint32Array(p.ni):new Uint16Array(p.ni);let l=0;for(let i=0;i<p.ni;i++)I[i]=l+=D[i];
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(P,3));g.setAttribute('aN',new THREE.BufferAttribute(new Int8Array(b,o+p.N,p.nv*4),4,true));g.setAttribute('aD',new THREE.BufferAttribute(new Int8Array(b,o+p.D,p.nv*4),4,true));g.setAttribute('aT',new THREE.BufferAttribute(new Uint8Array(b,o+p.T,p.nv*4),4,true));g.setIndex(new THREE.BufferAttribute(I,1));g.computeBoundingSphere();G[p.n]={g,foot:p.foot,lo:p.lo,hi:p.hi,sh:p.sh}}
 // the cards as one small picture of numbers: 7 wide, 3 rows per material; column 5 and 6 hold at which light the steps lie
 const M=J.mats.length,d=new Float32Array(7*3*M*4);J.mats.forEach((m,k)=>{for(let r=0;r<3;r++){for(let i=0;i<5;i++)d.set([...m.c[i][r],1],((k*3+r)*7+i)*4);d.set([m.l[0],m.l[1],m.l[2],m.l[3]],((k*3+r)*7+5)*4);d.set([m.l[4],m.k??1,0,0],((k*3+r)*7+6)*4)}});
 const t=new THREE.DataTexture(d,7,3*M,THREE.RGBAFormat,THREE.FloatType);t.minFilter=t.magFilter=THREE.NearestFilter;t.needsUpdate=true;return{G,card:t,names:J.mats.map(m=>m.n)}}
export const folk=async n=>{const u=(globalThis.ASSETS||{})[n]||'/world/'+n;return unpackFolk(await(await fetch(u)).arrayBuffer())};
export const PAINT=/*glsl*/`
uvec3 pcg(uvec3 v){v=v*1664525u+1013904223u;v.x+=v.y*v.z;v.y+=v.z*v.x;v.z+=v.x*v.y;v^=v>>16u;v.x+=v.y*v.z;v.y+=v.z*v.x;v.z+=v.x*v.y;return v;}
vec3 h3(ivec3 c,int k){return vec3(pcg(uvec3(c*3+ivec3(k*7919+5,k*104729,k*1299721))+uvec3(1u<<20u))&65535u)/65535.;}
/* soft noise in space out of a small block of random numbers */uniform highp sampler3D uRnd;float vn3(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return texture(uRnd,(i+f+.5)/32.).r;}
void h6(ivec3 c,int k,out vec3 a,out vec3 b){uvec3 v=pcg(uvec3(c*3+ivec3(k*7919+5,k*104729,k*1299721))+uvec3(1u<<20u));a=vec3(v&65535u)/65535.;b=vec3(v>>16u)/65535.;}
/* one layer of marks: short strokes lying in the surface along d, each with its own lightness and hue. gives (lightness, hue, how much a mark covers here, height) */
vec4 marks(vec3 p,vec3 n,vec3 d,float s,float an,float soft,int lay,float px){
 vec3 q=p/s;ivec3 b=ivec3(floor(q-.5));float best=-1.,sw=1e-4;vec4 r=vec4(0.),sm=vec4(0.);vec3 e=cross(n,d);
 for(int k=0;k<8;k++)for(int j=0;j<2;j++){ivec3 c=b+ivec3(k&1,k>>1&1,k>>2&1);vec3 h,g;h6(c,lay*6+j,h,g);vec3 o=q-(vec3(c)+.5+(h-.5)*.95);
  float t=(g.z-.5)*.9,ct=cos(t),st=sin(t);vec3 dd=d*ct+e*st,ee=e*ct-d*st;float a=dot(o,dd)/(.62*(.75+.5*g.y)),w=dot(o,ee)*an/(.62*(.75+.5*g.x)),z=dot(o,n)/.55,l=a*a+w*w+z*z;if(l<1.){float v=(1.-l)*(1.-l);sm+=vec4(h.x-.5,h.z-.5,0.,0.)*v;sw+=v*v;}if(l<1.&&g.y+j_(j)>best){best=g.y+j_(j);float m=1.-smoothstep(1.-soft,1.,sqrt(l));r=vec4(h.x-.5,h.z-.5,m,sqrt(1.-l));}}
 if(soft>.99)return vec4(sm.xy/sqrt(sw),1.,.5);return r;}
`.replace(/j_\(j\)/g,'float(j)*.01');
export function skin(w,F,o={}){const V3=v=>new THREE.Vector3(...v);
 const m=new THREE.ShaderMaterial({glslVersion:THREE.GLSL3,side:THREE.DoubleSide,uniforms:{...w.U,uCard:{value:F.card},uRnd:{value:(()=>{if(F.rnd)return F.rnd;const n=32,d=new Uint8Array(n*n*n);let s=7;for(let i=0;i<d.length;i++){s=Math.imul(s^s>>>15,1|s)+0x6D2B79F5|0;d[i]=((s^s>>>14)>>>0)%256}const t=new THREE.Data3DTexture(d,n,n,n);t.format=THREE.RedFormat;t.type=THREE.UnsignedByteType;t.minFilter=t.magFilter=THREE.LinearFilter;t.wrapS=t.wrapT=t.wrapR=THREE.RepeatWrapping;t.unpackAlignment=1;t.needsUpdate=true;return F.rnd=t})()},uMark:{value:new THREE.Vector4(...(o.mark||[.05,.5,3.4,1]))}/* lightness, hue, length, softness */,uAmb:{value:new THREE.Vector3(...(o.light||[.40,.62,.10]))},uBase:{value:o.base||.0016},uZone:{value:new THREE.Vector2(...(o.zone||[.25,1.5]))},uGrain:{value:o.grain??.05},uHard:{value:o.edge??.16},uHz:{value:o.haze??.0002},uBand:{value:new THREE.Vector4(...(o.band||[2.1,4.6,9,20]))},uRimD:{value:o.rim??0}},
 vertexShader:`precision highp float;in vec4 aN,aD,aT;uniform float uTime,uLive;uniform vec4 uSwayK;out vec3 vP,vW,vN,vD,vNw;out vec4 vL;flat out int vM;
 void main(){vec4 p=modelMatrix*vec4(position,1.);vP=position;vW=p.xyz;vN=aN.xyz;vD=aD.xyz;vNw=mat3(modelMatrix)*aN.xyz;vL=vec4(aT.rgb*2.,1.);vL.a=aN.w;vM=int(aT.w*255.+.5);vL2=aD.w;gl_Position=projectionMatrix*viewMatrix*p;}`.replace('flat out int vM;','flat out int vM;out float vL2;').replace('uniform vec4 uSwayK;',''),
 fragmentShader:`precision highp float;precision highp int;precision highp sampler2D;in vec3 vP,vW,vN,vD,vNw;in vec4 vL;in float vL2;flat in int vM;out vec4 o;uniform sampler2D uCard;uniform vec4 uMark;uniform vec2 uZone;uniform vec3 uSun,uAmb,uHazeCol;uniform vec4 uBand;uniform float uRimD,uPx,uBase,uGrain,uHard,uClip,uHaze,uPass,uTime,uHz;
 ${PAINT}
 vec3 pick(int m,float t,float u){t=clamp(t,0.,4.);u=clamp(u,0.,2.);int a=int(min(floor(t),3.)),b=int(min(floor(u),1.));float f=t-float(a),g=u-float(b);
  #define C(i,j) texelFetch(uCard,ivec2(i,m*3+j),0).rgb
  return mix(mix(C(a,b),C(a+1,b),f),mix(C(a,b+1),C(a+1,b+1),f),g);}
 float step5(int m,float l){vec4 q=texelFetch(uCard,ivec2(5,m*3),0);float e=texelFetch(uCard,ivec2(6,m*3),0).x;
  if(l<q.x)return max(-.6,(l-q.x)/max(q.y-q.x,.02));if(l<q.y)return (l-q.x)/max(q.y-q.x,.001);if(l<q.z)return 1.+(l-q.y)/max(q.z-q.y,.001);if(l<q.w)return 2.+(l-q.z)/max(q.w-q.z,.001);return 3.+(l-q.w)/max(e-q.w,.001);}
 void main(){if(uClip>.5&&vW.y<0.)discard;vec3 view=cameraPosition-vW;float d=length(view);view/=d;vec3 nw=normalize(vNw),n=normalize(vN);float fc=dot(nw,view);if(fc<0.){nw=-nw;n=-n;fc=-fc;}
  vec3 dr=vD-n*dot(vD,n);dr=length(dr)>.02?normalize(dr):normalize(cross(n,vec3(.3,1.,.2)));
  // three sizes of marks, those that are between about 2 and 40 points wide on the screen; which ones these are changes, the marks themselves do not
  float px=max(length(fwidth(vP)),d*1e-5)*.8,x=log2(max(px*uBand.x*1.05,uBase*.3)/uBase)/1.585,b=floor(x);float lt=0.,hu=0.,hi=0.;
  for(int i=1;i<3;i++){float k=b+float(i),s=uBase*pow(3.,k)*uMark.z,w0=s/uMark.z/px;float w=smoothstep(uBand.x,uBand.y,w0)*smoothstep(uBand.w,uBand.z,w0)*1.15;if(w<.01)continue;vec4 r=marks(vP,n,(int(k)&1)==0?dr:normalize(dr+cross(n,dr)*.9),s*.62,uMark.z*.8,uMark.w,int(k)+20,px);lt+=w*r.x*r.z;hu+=w*r.y*r.z;hi+=w*(r.w-.5)*r.z;}
  float zo=(vn3(vP*7.+3.)-.5)+.7*(vn3(vP*19.+11.)-.5)+.5*(vn3(vP*47.+5.)-.5),z2=(vn3(vP*11.+31.)-.5)+.7*(vn3(vP*29.+17.)-.5),gr=vn3(vP/(uBase*.55))-.5+.7*(vn3(vP/(uBase*1.3)+7.)-.5);
  float l=uAmb.x*vL.a*(.62+.38*nw.y)+uAmb.y*(vL2<0.?-vL2:vL2*clamp(dot(nw,uSun),0.,1.))+uAmb.z*vL.a*max(-nw.y,0.);
  float mk=texelFetch(uCard,ivec2(6,vM*3),0).y;lt*=mk;gr*=mk;hu*=.4+.6*mk;zo*=.25+.75*mk;z2*=mk;float t=step5(vM,l)+lt*uMark.x*18.+z2*uZone.x*1.6+gr*uGrain*12.*smoothstep(.35,1.1,uBase*.9/px)-uRimD*pow(1.-fc,2.5)*mk,u=1.+hu*uMark.y*2.4+zo*uZone.y*1.5+(t<1.?-.2:0.);
  vec3 c=pick(vM,t,u);c*=1.+min(t,0.)*.35;float fm=smoothstep(.12,.62,l);c*=mix(vec3(.84,.855,.915),vec3(1.04,1.02,.99),fm);c*=1.+hi*.02;c*=vL.rgb;
  // the edge of a form is never a clean cut
  if(fc<uHard&&fc+lt*.5+.5*hu<uHard*.45)discard;
  c=mix(c,uHazeCol,1.-exp(-max(0.,d-8.)*uHz));o=vec4(c,1.);if(uPass>.5)o=vec4(c,d);}`});
 /* p.land(x, z): soft things follow the ground they lie on */
 const put=(n,p={})=>{const f=F.G[n],lo=F.G[n+'_s'],a=p.at||f.foot;let ge=p.far&&lo?lo.g:f.g;if(p.land){ge=ge.clone();const P=ge.attributes.position,c=Math.cos(p.yaw||0),s=Math.sin(p.yaw||0),h0=p.land(a[0],a[2]);for(let i=0;i<P.count;i++){const x=P.getX(i),z=P.getZ(i);P.setY(i,P.getY(i)+p.land(a[0]+x*c+z*s,a[2]-x*s+z*c)-h0)}P.needsUpdate=true}
  const q=new THREE.Mesh(ge,m);/* far away the same model with fewer points, painted with the same marks */if(lo&&!p.far&&!p.land&&w.anim){const a0=f.g,b0=lo.g,r=p.lod||13;w.anim.push(()=>{const v=w.visitor;if(!v)return;const d=Math.hypot(v[0]-q.position.x,v[1]-q.position.z);q.geometry=d>r?b0:a0})}q.position.set(...a);q.rotation.y=p.yaw||0;if(p.scale)q.scale.setScalar(p.scale);if(p.flip)q.scale.x*=-1;q.updateMatrix();if(p.mirror!==false){/* the water shows the version with fewer points */if(lo&&!p.far&&!p.land){const k=new THREE.Mesh(lo.g,m);k.layers.set(1);q.add(k)}else q.layers.enable(1)}if(w.group){q.userData.m0=q.matrix.clone();w.group.push(q)}w.scene.add(q);return q};
 return{put,m,foot:n=>F.G[n].foot,has:n=>!!F.G[n],names:Object.keys(F.G).filter(n=>!n.endsWith('_s'))}}
