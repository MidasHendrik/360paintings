/* Paint engine. The world is made of loose marks (strokes or dots) that sit on the surfaces, over a plain underpainting.
   - A mark keeps about the same size on the screen at every distance, like a brush keeps its size on a canvas. Far away fewer marks are used.
   - Close by, marks stop shrinking: the picture falls apart into paint.
   Marks:  loose marks for objects and sky, with their own colour.
   Field:  endless marks for ground, water and wheat, in rings around the visitor. Material and height come from two maps.
   All colours are plain screen colours (sRGB), as measured from the paintings. */
import*as THREE from'three';
import{RNG,clamp,V}from'./util.js';
THREE.ColorManagement.enabled=false;
export{THREE};

// ---------- the brush: r = where paint is, g = thickness, b/a = slope across and along
export function brushTexture(kind){const W=256,R=64,N=4,h=new Float32Array(W*R*N),al=new Float32Array(W*R*N),rnd=RNG(kind==='dot'?5:9);
 for(let k=0;k<N;k++){const br=[],b2=[];for(let i=0;i<R;i++){br.push(rnd());b2.push(rnd())}const s1=br.map((_,i)=>(br[i]+br[(i+1)%R]*.7+br[(i+R-1)%R]*.7)/2.4),ph=rnd()*9,am=.03+rnd()*.05;
  for(let y=0;y<R;y++)for(let x=0;x<W;x++){const u=x/(W-1)*2-1,v=(y/(R-1)*2-1)*1.12,i=(k*R+y)*W+x;let a,g;
   if(kind==='dot'){const an=Math.atan2(v,u),r=Math.hypot(u,v)*(1.1+.07*Math.sin(an*3+ph)+.05*Math.sin(an*5+ph*2));a=clamp((1-r)*9);g=Math.sqrt(clamp(1.02-r*r))*.55+s1[y]*.25+.1*Math.sin(u*5+ph)}
   else{const edge=1-am*1.2-.05*Math.sin(u*7+ph)-.035*Math.sin(u*19+ph*3),side=(edge-Math.abs(v))*9,
     head=(u+1)*7-Math.pow(Math.abs(v),2.2)*1.5-b2[y]*.35,tail=(1-u)*5-Math.pow(Math.abs(v),2)*1.1-s1[y]*2.6;
    a=clamp(Math.min(side,head*2.2,tail*2.6));const ridge=Math.exp(-Math.pow((Math.abs(v)-edge+.13)*9,2));
    g=s1[y]*.75+ridge*.34+.16*clamp((u-.4)*1.6)+.05*Math.sin(u*11+y*.2)}
   al[i]=a;h[i]=g*(.3+.7*a)}}
 const d=new Uint8Array(W*R*N*4),at=(x,y,k)=>h[(k*R+clamp(y,0,R-1))*W+clamp(x,0,W-1)];
 for(let k=0;k<N;k++)for(let y=0;y<R;y++)for(let x=0;x<W;x++){const i=((k*R+y)*W+x)*4;d[i]=al[i/4]*255;d[i+1]=clamp(h[i/4]/1.2)*255;d[i+2]=clamp(.5+(at(x,y+1,k)-at(x,y-1,k))*.9)*255;d[i+3]=clamp(.5+(at(x+2,y,k)-at(x-2,y,k))*1.6)*255}
 const t=new THREE.DataTexture(d,W,R*N,THREE.RGBAFormat);t.generateMipmaps=true;t.minFilter=THREE.LinearMipmapLinearFilter;t.magFilter=THREE.LinearFilter;t.anisotropy=4;t.needsUpdate=true;return t}

const WIND=/*glsl*/`
// one wind for the whole world: gusts travel over the land and reach everything in turn
uniform float uLive,uGust;
float wh(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
float wn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(wh(i),wh(i+vec2(1,0)),f.x),mix(wh(i+vec2(0,1)),wh(i+vec2(1,1)),f.x),f.y)*2.-1.;}
float gustAt(vec2 p){vec2 q=p-vec2(.93,.36)*uTime*3.1;return (wn(q*.1)*.75+wn(q*.27+7.)*.35)*uGust;}
vec3 bend(vec3 p,float sway){float a=gustAt(p.xz);return vec3(.93,0,.36)*sway*uLive*(a*.75+.18+.12*sin(uTime*1.7+p.x*.6+p.z*.5));}
uniform vec2 uFlap;uniform vec3 uWag;vec3 wag(vec3 p,vec3 n,float s){return uWag.x>0.?vec3(.25,.1,1.)*sin(uTime*uWag.y+s*3.)*uWag.x*s*max(0.,sin(uTime*.37)+.35)+n*sin(uTime*1.25)*uWag.z:n*0.;}
uniform float uCloud;float cloudAt(vec2 p){return uCloud<=0.?0.:uCloud*smoothstep(25.,60.,uTime)*smoothstep(.02,.42,wn(p*.028-vec2(uTime*.045+4.3,uTime*.012+1.7))+.25*wn(p*.09-vec2(uTime*.06,0.)));}
uniform sampler2D uAlign;uniform vec3 uSpP,uSpR,uSpU,uSpF;uniform vec4 uSpT;uniform float uAl; // tangent of half the height, width/height, on, -
// the painter bent his perspective: move everything a little, so that from his spot the world covers the painting exactly
vec3 spot(vec3 p){vec3 r=p-uSpP;float z=dot(r,uSpF);return vec3(vec2(dot(r,uSpR)/uSpT.y,dot(r,uSpU))/max(z,.01)/uSpT.x*.5+.5+vec2(0.,uSpT.w*.5),z);}
vec3 align(vec3 p){if(uSpT.z*uAl<=0.)return p;vec3 s=spot(p);if(s.z<.15)return p;vec2 q=(s.xy+.25)/1.5;if(any(lessThan(q,vec2(0.)))||any(greaterThan(q,vec2(1.))))return p;vec2 d=textureLod(uAlign,q,0.).xy*2.*uSpT.x*s.z;return p+uSpR*d.x*uSpT.y+uSpU*d.y;}
`;
const PHOTO=/*glsl*/`
// the original painting, thrown onto the world from the painter's spot like a slide.
// uPh: how much the strokes take over at first, how much stays afterwards, how much the underpainting takes over, detail
uniform sampler2D uPhoto,uDepth;uniform vec4 uPh;uniform float uDraw,uKeep,uTr;uniform vec3 uGain,uAdd;uniform vec3 uWall;uniform vec2 uTol,uHand;
// a slide is only right near its own viewpoint: 1 when something is seen from almost the same side as from the spot, 0 from about 25 degrees away
float same(vec3 p){vec3 a=p-cameraPosition,b=p-uSpP;float l=length(a),m=length(b);return dot(a,b)/(l*m)-.2*(1.-smoothstep(.3,.62,l/m));} // and not from close by: the picture has no more detail to give
// at the spot itself everything may take the picture, also what a moving leaf uncovers
float atSpot(){return 1.-smoothstep(.1,.45,distance(cameraPosition,uSpP));}
float outside(vec3 s){if(s.z<.05)return 1.4;return min(1.4,length(max(abs(s.xy-.5)-.5,0.)));}
`;
const VERT=/*glsl*/`
precision highp float;precision highp sampler2D;
uniform float uTime,uPx,uWmin,uRim,uSway,uFlow,uHaze,uMaxS,uSpread,uLift,uLoose;uniform vec3 uRimCol,uHazeCol,uPlayer;
${WIND}${PHOTO}
uniform float uEars,uFk;
#ifdef FIELD
#define PX (uPx*uFk)
#else
#define PX uPx
#endif
uniform float uStreak2,uVibe,uPulse,uRipple,uFoam,uSwell;uniform vec4 uRings[4];
out vec2 vUv;out vec3 vCol,vCol2,vT,vS,vV;out float vThick;out vec4 vF;
#ifdef FIELD
in vec4 iA; // x, z inside the cell, rank, seed
uniform sampler2D uNear,uFar,uPal,uRefl;uniform vec4 uMapSize; // near size, far size, centre
#ifdef INK
uniform float uInkC;uniform sampler2D uInk,uInkN,uInkF; // the painting, and for every place on the ground where in the painting its colour comes from: u, v, spread, brightness
#endif
uniform vec4 uMat[16];uniform vec4 uMat2[16];uniform float uR0,uEye;uniform mat4 uReflVP;
#else
in vec4 iPos,iDir,iNor,iCol;in vec2 iSize;
#endif
#ifdef SKY
#ifdef INK
uniform sampler2D uInk,uInkS;uniform vec4 uInkV; // inside the picture the place is worked out exactly: focal length across and up, horizon, height of the eye
#endif
uniform sampler2D uSkyCol,uSkyDir;uniform vec4 uSky;uniform float uSmoke,uAcc; // uSky: speed (radians/s), life (s), radius, size
vec2 skyUv(vec3 d){return vec2(atan(d.x,-d.z)/6.28318+.5,(asin(clamp(d.y,-1.,1.))+.12)/1.69);}
#endif
float h1(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h1(i),h1(i+vec2(1,0)),f.x),mix(h1(i+vec2(0,1)),h1(i+vec2(1,1)),f.x),f.y)*2.-1.;}
void kill(){gl_Position=vec4(2.,2.,2.,1.);}
void main(){
 vec3 P,D,N,C;float L,W,cv,sway,rank,seed,keep,thick=1.;vec3 cam=cameraPosition;float g=1.;
#ifdef FIELD
 float S=modelMatrix[0][0],R=S/.75;bool first=R<uR0*1.01;
 vec2 w=modelMatrix[3].xz+iA.xy*S;rank=iA.z;seed=iA.w;
 float r1=h1(w*7.13+seed),r2=h1(w*3.71+seed*9.),r3=h1(w*11.3+seed*5.),r4=h1(w*5.17+seed*3.);
 vec2 mu=(w-uMapSize.zw)/uMapSize.x+.5;bool near=all(greaterThan(mu,vec2(.01)))&&all(lessThan(mu,vec2(.99)));if(!near)mu=(w-uMapSize.zw)/uMapSize.y+.5;
 if(any(lessThan(mu,vec2(0.)))||any(greaterThan(mu,vec2(1.)))){kill();return;}
 vec4 m=near?texture(uNear,mu):texture(uFar,mu); // height, material, shadow, direction
 float y=m.x;
 #ifdef STEEP
 if(near){vec2 ts=vec2(textureSize(uNear,0)),q=mu*ts-.5,f=q-floor(mu*ts),sg=sign(f);float hx=texture(uNear,mu+vec2(sg.x,0.)/ts).x,hz=texture(uNear,mu+vec2(0.,sg.y)/ts).x;if(abs(hx-y)<.6)y+=(hx-m.x)*abs(f.x);if(abs(hz-m.x)<.6)y+=(hz-m.x)*abs(f.y);}
 #endif
 int id=int(m.y+.5);vec4 a=uMat[id],b=uMat2[id]; // a: length/width, width factor, upright height, bend. b: directions spread, reflect, sway, density
 P=vec3(w.x,y,w.y);float d=length(P-cam),dj=d*(1.+.22*(seed-.5));
 float ring=dj/R;if(!first)g*=smoothstep(1.,1.06,ring);g*=1.-smoothstep(2.,2.12,ring);if(g<.01){kill();return;}
 W=max(uWmin,PX*d);float dr=first?uWmin/PX:R; float Wr=max(uWmin,PX*max(dr,first?0.:R));
 float dens=min(1.,uEye/d)/(W*W),dens0=first?min(1.,1.)/(uWmin*uWmin):min(1.,uEye/R)/(Wr*Wr);keep=dens/dens0*b.w;
 g*=clamp((keep*1.25-rank)/(keep*.25),0.,1.);if(g<.01){kill();return;}
 W*=a.y*(.75+.5*r1);L=W*a.x*(.7+.6*r2);
 vec2 fl=b.y>0.?vec2(1.,0.):vec2(cos(m.w),sin(m.w));float an=(r3-.5)*b.x*6.283;fl=mat2(cos(an),sin(an),-sin(an),cos(an))*fl;
 D=normalize(vec3(fl.x,b.z*(.5+r1+.8*uLive*gustAt(w)),fl.y));N=vec3(0,1,0);cv=(r4-.5)*a.w;sway=0.;
 float gust=0.;
 bool ear=false;
 if(a.z>0.){float up=a.z*(.8+.4*r1);ear=uEars>0.&&a.z>.5&&fract(r1*7.3+r3)<uEars;float far=smoothstep(4.,15.,d*(.6+.8*r4));gust=gustAt(w)+.12*uLive*sin(uTime*2.3+seed*9.);
  if(far<.5){L=up*1.15;W=min(W,.075*a.y+PX*d*.5);vec2 le=vec2(cos(m.w),sin(m.w))*(.42+.5*gust+.3*vn(w*.55)+.25*(r2-.5))+(vec2(r3,r2)-.5)*.42;
   vec2 pp=w-uPlayer.xz;float pd=length(pp);le+=pp/max(pd,.05)*smoothstep(1.1,.2,pd)*1.4;
   D=normalize(vec3(le.x,1.,le.y));P+=D*L*.46;N=normalize(vec3(le.y,0.,-le.x)+vec3(1e-4,0,0));cv=.2+.75*length(le)*(.5+r3);thick=1.15;
   if(uEars>0.&&a.z>.5){if(ear){P+=D*L*(.40+.16*r4);L*=.24+.10*r2;W*=1.3;thick=1.5;D=normalize(D+vec3(le.x,-.25,le.y)*.9);cv*=.5;}else{L*=.92;cv*=1.35;}}}
  else{P.y+=up*(.68+.45*r3)+.1*gust;D=normalize(vec3(fl.x+.5*gust,.03+gust*.28+(r1-.5)*.5,fl.y));L*=.8*(1.+.12*gust);}
 }
 float cs=cloudAt(w);bool sh=r4*.9+.05<max(m.z,cs*.8);if(uEars>0.&&a.z>.5&&!ear&&fract(r4*5.1)>smoothstep(4.,22.,d)*.72+.08)sh=true;vec2 pu=vec2((floor(r3*8.)+.5)/8.,(float(id*2+(sh?1:0))+.5)/32.);C=texture(uPal,pu).rgb;
 #ifdef INK
 {vec4 k=near?texture(uInkN,mu):texture(uInkF,mu);vec2 q=k.xy+(vec2(r2,fract(r3*7.31+r1))-.5)*k.z*vec2(1.,.6);if(b.y>0.)q.y+=uLive*(.0030*sin(w.x*.13+w.y*.06-uTime*.55)+.0016*sin(w.x*.31-w.y*.17-uTime*.9))*smoothstep(400.,60.,d);C=textureLod(uInk,q,.6).rgb;
  if(uVibe>0.){float s=sin(uTime*(.3+.5*r2)*uLive+r1*40.);C=mix(C,textureLod(uInk,q+(vec2(r3,r1)-.5)*.012,.6).rgb,smoothstep(-.2,.2,s));g*=1.+.1*uVibe*s;}
  vec3 mn=textureLod(uInk,q,4.5).rgb;C=clamp(mn+(C-mn)*uInkC,0.,1.)*k.w;}
 #else
 if(uVibe>0.){vec2 pv=vec2((floor(fract(r3+.37+r1*.5)*8.)+.5)/8.,pu.y);float q=sin(uTime*(.45+.8*r2)*uLive+r1*40.);C=mix(C,texture(uPal,pv).rgb,smoothstep(-.35,.35,q)*uVibe);g*=1.+.1*uVibe*q;}
 #endif
 C*=1.+(r1-.5)*.1;C*=mix(vec3(1),vec3(.84,.88,.98),cs*.6);
 if(a.z>0.)C*=1.+gust*.24;else if(uPulse>0.&&b.y<=0.){float q=sin(uTime*(.5+.6*r2)*uLive+r1*30.);g*=1.+.12*q;cv+=.3*q;}
 if(b.y<=0.)P=align(P);
 #ifdef WATER
 if(b.y>0.){vec4 c=projectionMatrix*viewMatrix*vec4(w.x,0.,w.y,1.);vec2 ru=c.xy/c.w*.5+.5;ru+=vec2((r1-.5)*.012+uLive*.007*sin(w.y*2.1+uTime*1.5+w.x*.5),(r2-.6)*.05+uLive*.01*sin(w.y*1.1-uTime*1.1));
  vec3 rf=texture(uRefl,clamp(ru,.002,.998)).rgb;float k=b.y*mix(.55,1.,smoothstep(3.,40.,d));C=mix(C,rf*(.94+.12*r2),k*step(r4,.86));
  float tw=sin(uTime*(.6+r1*1.1)*uLive+seed*40.),wv=sin((w.x*1.9+w.y*3.1)/uSwell-uTime*1.25+2.*wn(w*.35/uSwell+uTime*.12))*.6+sin((w.y*5.3+w.x*.8)/uSwell-uTime*1.9)*.4;
  for(int i=0;i<4;i++){vec4 rg=uRings[i];if(rg.z>0.){float rd=length(w-rg.xy);wv+=1.1*rg.z*sin(rd*11.-uTime*2.4)*exp(-rd*.75)*smoothstep(.1,.3,rd);}}
  wv*=uRipple*uLive;g*=clamp(.86+.14*tw+.2*wv,.35,1.3);P.x+=(.05*wv+.03*sin(uTime*.6+w.y*2.+seed*6.))*min(1.,W*30.)*2.*uSwell;P.y+=.012*max(wv,0.);C+=vec3(.034,.034,.028)*wv+vec3(.09)*smoothstep(.86,1.,tw*.6+wv*.5);
  if(uFoam>0.){float t=uTime*uLive,far=smoothstep(420.,120.,d),f=smoothstep(.56,.66,wn(vec2(w.x*.07-t*.012,w.y*.2+t*.03))*.8+wn(w*.45+t*.1)*.2)*far,su=m.w*(.55+.45*sin(t*.8+wn(w*.12)*7.))*1.25;C=mix(C,vec3(.965,.95,.915),step(r4+.04,max(f*uFoam,su))*(.75+.25*r2));}}
 #endif
#else
 P=(modelMatrix*vec4(iPos.xyz,1.)).xyz;rank=iPos.w;seed=iCol.a;D=mat3(modelMatrix)*iDir.xyz;N=mat3(modelMatrix)*iNor.xyz;cv=iDir.w*2.;sway=iNor.w;L=iSize.x;W=iSize.y;C=iCol.rgb;
 float d=length(P-cam);float s=clamp(PX*d/W,1.,uMaxS);keep=1./(s*s);g=clamp((keep*1.3-rank)/(keep*.3),0.,1.);if(g<.01){kill();return;}
 L*=mix(1.,s,.92);W*=s;float hq=fract(seed*31.7);
 if(uFlow>0.){float ph=fract(uTime*uFlow*(.7+.6*fract(seed*7.3))+seed);P+=D*L*.8*(ph-.5);g*=smoothstep(0.,.22,ph)*smoothstep(1.,.78,ph);}
 P+=wag(P,N,sway);P.y+=uFlap.x*sway*sin(uTime*uFlap.y);
 if(uSway>0.){vec3 b0=bend(P,sway*uSway),fl2=vec3(sin(P.y*1.4+seed*6.-uTime*2.6),.25*sin(uTime*2.+seed*20.),cos(P.x*1.1+seed*9.-uTime*2.1))*(.05+.09*max(0.,gustAt(P.xz)))*min(1.,sway*3.)*uLive*uSway*2.;P+=b0+fl2;D=normalize(D+(b0*.7+fl2*2.2));}
 if(uPulse>0.){float q=sin(uTime*(.55+.7*hq)*uLive+seed*41.);W*=1.+.14*uPulse*q;cv+=.35*uPulse*q;C*=1.+.05*uPulse*sin(uTime*.9+seed*17.);}
 if(uVibe>0.){float q=sin(uTime*(.5+.9*hq)*uLive+seed*53.)*uVibe,wv=sin(P.x*1.3+P.y*2.1+P.z-uTime*1.1)*uVibe;C+=q*vec3(.075,.012,-.085)+wv*.018;float gs=1.+.1*q+.05*wv;W*=gs;L*=gs;}
 float cs=cloudAt(P.xz);C*=mix(vec3(1),vec3(.74,.79,.92),cs*.75);
#ifdef SKY
 {float per=uSky.y*(.75+.5*hq),ck=uTime/per+seed*7.,cyc=floor(ck),ph=ck-cyc;vec2 rr=vec2(h1(vec2(cyc,seed*91.)),h1(vec2(cyc+3.1,seed*57.)));
  vec3 d0=normalize(iPos.xyz+vec3(0,6,0)),te=normalize(vec3(-d0.z,0,d0.x)+1e-5),ue=cross(te,d0);if(ue.y<0.)ue=-ue;d0=normalize(d0+(te*(rr.x-.5)+ue*(rr.y-.5))*uSky.w*2.5);
  vec2 su=skyUv(d0);vec3 cc=textureLod(uSkyCol,su+vec2(.0016*sin(uTime*.07+d0.y*9.),.008*sin(uTime*.09+d0.x*7.))*uLive,0.).rgb;
  #ifdef INK
  {vec2 wo=vec2(.0012*sin(uTime*.05+d0.y*5.),.0006*sin(uTime*.07+d0.x*7.))*uLive;vec4 k=textureLod(uInkS,su+wo,0.);if(uInkV.x>0.&&d0.z<-.1){vec3 e=d0;e.y-=uInkV.w;vec2 f=vec2(.5+e.x/-e.z*uInkV.x,uInkV.z+e.y/-e.z*uInkV.y)+wo*vec2(4.,2.);if(f.x>.003&&f.x<.997&&f.y>uInkV.z+.003&&f.y<.997)k=vec4(f,.0016,1.);}vec2 q=k.xy+(vec2(rr.x,hq)-.5)*k.z*vec2(1.,.6);cc=textureLod(uInk,q,.6).rgb;vec3 mn=textureLod(uInk,q,4.5).rgb;cc=clamp(mn+(cc-mn)*1.25,0.,1.)*k.w;}
  #endif
  cc=cc*uGain+uAdd;float fromPh=0.;if(uPh.y>0.){vec3 sb=spot(uSpP+d0*uSky.z);if(sb.z>0.&&all(greaterThan(sb.xy,vec2(.004)))&&all(lessThan(sb.xy,vec2(.996)))&&abs(texture(uDepth,sb.xy).a)>uSky.z*.6){if(uTr>0.&&min(sb.y,1.-sb.y)>.012&&min(sb.x,1.-sb.x)>.012+.15*fract(seed*57.3)){kill();return;}fromPh=uPh.y*smoothstep(0.,.05,min(min(sb.x,1.-sb.x),1.-sb.y));cc=mix(cc,textureLod(uPhoto,sb.xy,uPh.w).rgb,fromPh);}}
  float len=uSky.x*per*uLive;vec3 q=d0,v=te;float ph2=ph-.5;
  #ifdef DOTS
  {te=normalize(vec3(-q.z,0,q.x)+1e-5);ue=cross(te,q);if(ue.y<0.)ue=-ue;vec2 f=textureLod(uSkyDir,skyUv(q),0.).xy;v=te*f.x+ue*f.y;q=normalize(q+v*len*ph2);}float st=1.;D=v;N=-q;vec3 kk=cross(N,D);cv=0.;
  #else
  for(int i=0;i<4;i++){te=normalize(vec3(-q.z,0,q.x)+1e-5);ue=cross(te,q);if(ue.y<0.)ue=-ue;vec2 f=textureLod(uSkyDir,skyUv(q),0.).xy;vec3 qm=normalize(q+(te*f.x+ue*f.y)*len*ph2/8.);f=textureLod(uSkyDir,skyUv(qm),0.).xy;v=te*f.x+ue*f.y;q=normalize(q+v*len*ph2/4.);}
  te=normalize(vec3(-q.z,0,q.x)+1e-5);ue=cross(te,q);if(ue.y<0.)ue=-ue;vec2 f=textureLod(uSkyDir,skyUv(q),0.).xy;v=te*f.x+ue*f.y;float st=length(v);v/=max(st,1e-4);
  vec3 q2=normalize(q+v*.035);vec2 f2=textureLod(uSkyDir,skyUv(q2),0.).xy;vec3 v2=normalize(te*f2.x+ue*f2.y+1e-5);
  N=-q;D=v;vec3 kk=cross(N,D);cv=clamp(-dot(v2,kk)*1.5,-.9,.9);
  #endif
  P=q*uSky.z*(1.+.012*seed)-vec3(0,6,0);if(P.y<-22.)g=0.;
  C=(cc*(1.+(hq-.5)*uWmin)-uAdd)/uGain;
  #ifdef DOTS
   if(uSmoke>0.){float az=atan(q.x,-q.z),el=asin(q.y),t=(el-.088)/.36;if(t>0.&&abs(az)<1.2){float mv=uTime*.03*uLive,sx=-.026+t*.17+t*t*.14+.035*t*sin(t*9.-uTime*.22*uLive)+.02*t*wn(vec2(t*7.-mv*9.,2.)),wd=.007+t*.075;float k=exp(-(az-sx)*(az-sx)/(wd*wd))*smoothstep(-.01,.07,t)*smoothstep(1.2,.25,t)*(.72+.6*wn(vec2(az*24.,t*11.-mv*22.)));C=mix(C,vec3(.55,.56,.62),clamp(k*uSmoke,0.,.85));}}
   float r=fract(seed*77.7+cyc*.37);vec3 ac=r<.22?vec3(.42,.57,.87):r<.4?vec3(.97,.87,.69):r<.52?vec3(.82,.66,.76):r<.64?vec3(.64,.8,.74):r<.78?vec3(1.):C;C=mix(C,ac,uAcc*(1.-.75*fromPh));C+=.03*sin(uTime*(.5+hq)*uLive+seed*50.);
   D=normalize(D+kk*(rr.x-.5)*1.6);g*=smoothstep(0.,.12,ph)*smoothstep(1.,.88,ph);
  #else
   L*=.8+.5*rr.y;g*=smoothstep(1.,.86,ph);float gr=smoothstep(0.,.16,ph);P-=D*L*.5*(1.-gr);L*=gr;L*=mix(.55,1.,smoothstep(.2,.8,st));
  #endif
 }
#endif
 P=align(P);
#endif
 vec3 Vw=normalize(cam-P);
#ifndef FIELD
 float nv=dot(N,Vw);if(nv<-.1){kill();return;}
 if(uRim>0.){float rm=smoothstep(.42,.12,nv);vec3 e=cross(N,Vw);if(dot(e,D)<0.)e=-e;D=normalize(mix(D,normalize(e+1e-5),rm*.75));C=mix(C,uRimCol*(.8+.5*fract(seed*13.)),rm*uRim*step(.25,fract(seed*5.)));}
#endif
 g*=smoothstep(.22,.75,d);
 vec3 sp=spot(P);if(uDraw<3.){float th=.62*fract(seed*61.3+rank*7.)+.3*(vn(sp.xy*vec2(7.,5.)+3.)*.5+.5);g*=smoothstep(th,th+.12,uDraw-1.2*outside(sp));}
 D=normalize(D-Vw*dot(D,Vw)*.6);
 vec3 K=normalize(cross(N,D)+1e-5);
 float t=position.x,v=position.y;
 vec3 T=normalize(D-K*cv*2.*t);vec3 Sd=normalize(cross(Vw,T));
#ifdef SKY
 if(uTr>0.&&sp.z>0.&&sp.y>.015&&sp.y<.985&&min(sp.x,1.-sp.x)>.012+.15*fract(seed*57.3)&&abs(texture(uDepth,sp.xy).a)>uSky.z*.6)g=0.;
#endif
#ifndef FIELD
 if(uLoose<=0.){float th=mix(.9,.975,fract(seed*91.7+rank*13.));g*=smoothstep(th-.012,th+.004,same(P));}
#endif
#ifdef TRACED
 #ifdef FIELD
 float tk=abs(texture(uDepth,sp.xy).a)*1.25+1.5;
 #else
 float tk=abs(texture(uDepth,sp.xy).a)*1.03+.35;
 #endif
 if(uTr>0.&&sp.z>.1&&all(greaterThan(sp.xy,vec2(.002)))&&all(lessThan(sp.xy,vec2(.998)))&&sp.z<tk){float th=mix(.915,.985,fract(seed*91.7+rank*13.));g*=1.-smoothstep(th-.012,th+.004,same(P));} // seen from here the strokes traced from the original take over
#endif
 L*=g;W*=g;
 P+=D*L*t+K*cv*L*(.0833-t*t)+Sd*W*v;
 P+=Vw*(W*(.35+uLift+seed*uLoose)+uSpread*seed);
 vF=vec4(t,v,seed*61.+rank*17.,max(1.,floor(L/max(W,1e-5)*1.1+.5)));
 vUv=vec2(t+.5,(v+.5)*.25*.94+.0075+floor(fract(seed*17.3)*4.)*.25);
 vT=T;vS=Sd;vV=Vw;vThick=thick;
 C=C*uGain+uAdd;vCol=mix(C,uHazeCol,(1.-exp(-d*uHaze)));
 if(uPh.x+uPh.y>0.&&sp.z>.1&&all(greaterThan(sp.xy,vec2(.002)))&&all(lessThan(sp.xy,vec2(.998)))){vec3 ph=textureLod(uPhoto,sp.xy,uPh.w).rgb;float vis=step(sp.z,abs(texture(uDepth,sp.xy).a)*1.03+.3),kp=uKeep;
  #ifdef WATER
  if(b.y>0.){kp*=.6;ph=mix(textureLod(uPhoto,sp.xy,4.6).rgb,ph,uPh.x);}/* only the tone of the water stays: painted boats would be left behind when the real ones sail away */
  #endif
  #ifdef SKY
  kp=0.;vis=1.;
  #endif
  float eg=smoothstep(0.,.16,min(sp.x,1.-sp.x)-.1*fract(seed*43.7+rank*5.)+.02);vCol=mix(vCol,ph,max(vis,atSpot())*max(uPh.x,eg*uPh.y*kp*smoothstep(uHand.x,uHand.y,same(P))*(1.-smoothstep(uTol.x,uTol.y,distance(ph,vCol)))));}vCol2=vCol+(fract(seed*23.1+rank*3.)-.5)*uStreak2*vec3(.9,.55,-.8);
 gl_Position=projectionMatrix*viewMatrix*vec4(P,1.);
}`;
const FRAG=/*glsl*/`
precision highp float;uniform sampler2D uBrush;uniform vec3 uSun;uniform float uRelief,uStreak,uGloss;
in vec2 vUv;in vec3 vCol,vCol2,vT,vS,vV;in float vThick;in vec4 vF;uniform vec3 uFine;out vec4 o;
vec3 hf(vec3 p){p=fract(p*vec3(.1031,.1030,.0973));p+=dot(p,p.yxz+33.33);return fract((p.xxy+p.yxx)*p.zyx);}
void main(){vec4 b=texture(uBrush,vUv);float a=(b.r-.42)/max(fwidth(b.r),.08)+.5;if(a<.12)discard;
 vec2 sl=(b.ba-.5)*uRelief*vThick;vec3 n=normalize(vV-vS*sl.x-vT*sl.y);
 float df=dot(n,uSun)-dot(normalize(vV),uSun);float sp=pow(max(dot(n,normalize(uSun+vV)),0.),26.)*uGloss;
 vec3 c=mix(vCol,vCol2,smoothstep(.3,.5,b.g))*(1.+df*.85+(b.g-.37)*uStreak)+sp;
 // one stroke of the field is a small bundle of touches, each with its own lightness and hue, and now and then one in the opposite colour
 if(uFine.x>0.){vec2 q=vec2(vF.x*vF.w*1.6,vF.y*2.3);q.x+=.5*mod(floor(q.y+8.),2.)+fract(vF.z);q.y+=.25*sin(q.x*2.+vF.z);vec2 k=floor(q),e=fract(q)-.5;vec3 r=hf(vec3(k+40.,vF.z)),r2=hf(vec3(k+71.,vF.z+3.));float m=smoothstep(.55,.25,length(e*vec2(.9,1.)));float L=dot(c,vec3(.3,.59,.11));
  c*=1.+(r.x-.5)*uFine.x*(.4+.6*m);c+=(r.y-.5)*uFine.y*vec3(.95,-.05,-1.)*(.25+.75*L)*m;c=mix(c,mix(vec3(L*1.25),c.b>c.r?vec3(1.05,.78,.52)*L*1.35:vec3(.55,.72,1.1)*L*1.1,.75),step(1.-uFine.z,r2.x)*m*.8);}
 o=vec4(c,clamp(a,0.,1.));}`;

const UNDER_V=/*glsl*/`precision highp float;in vec3 color;in float sway;uniform float uTime,uSwayB,uPush;uniform vec3 uPlayer;out vec3 vC,vP,vS;out float vY;out float vCs;${WIND}void main(){vC=color;vec4 p=modelMatrix*vec4(position,1.);p.xyz+=wag(p.xyz,vec3(0),sway);p.y+=uFlap.x*sway*sin(uTime*uFlap.y);if(sway>0.&&uSwayB>0.)p.xyz+=bend(p.xyz,sway*uSwayB);vY=p.y;p.xyz=align(p.xyz);if(uPush>0.&&sway>0.){vec2 q=p.xz-uPlayer.xz;float l=length(q);p.xz+=q/max(l,.05)*smoothstep(1.,.1,l)*uPush*min(1.,sway*4.);}vP=p.xyz;vS=vec3(dot(p.xyz-uSpP,uSpR)/uSpT.y/uSpT.x,dot(p.xyz-uSpP,uSpU)/uSpT.x,dot(p.xyz-uSpP,uSpF));vCs=cloudAt(p.xz);gl_Position=projectionMatrix*viewMatrix*p;}`;
const UNDER_F=/*glsl*/`precision highp float;precision highp sampler2D;in vec3 vC,vP,vS;in float vCs,vY;uniform float uFloor;out vec4 o;uniform float uSh,uGrain,uAl,uTime,uLive,uPass,uGr,uCarve;uniform vec3 uSpP;${PHOTO}uniform float uClip,uHaze;uniform vec3 uHazeCol;
uniform vec4 uStir,uStill[4];
// smooth painting: the picture itself stirs like leaves in slow air. One continuous field, so that nothing tears; still zones for what must not move
vec2 stir(vec2 p){if(uStir.x<=0.)return p;float t=uTime*uLive,k=1.;for(int i=0;i<4;i++){vec2 q=(p-uStill[i].xy)/uStill[i].zw;k*=smoothstep(.75,1.35,length(q));}vec2 e=min(p,1.-p);k*=smoothstep(0.,.06,min(e.x,e.y));
 vec2 a=vec2(sin(p.x*19.+p.y*7.+t*.83)+.7*sin(p.y*23.-p.x*11.+t*1.27),.55*sin(p.x*27.-t*.9+p.y*5.)+.4*sin(p.y*17.+t*.71));float g=.55+.45*sin(p.x*4.-t*.37+p.y*2.);return p+a*g*k*uStir.x;}
float h(vec3 p){p=fract(p*.1031);p+=dot(p,p.zyx+31.32);return fract((p.x+p.y)*p.z);}
float n(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(mix(h(i),h(i+vec3(1,0,0)),f.x),mix(h(i+vec3(0,1,0)),h(i+vec3(1,1,0)),f.x),f.y),mix(mix(h(i+vec3(0,0,1)),h(i+vec3(1,0,1)),f.x),mix(h(i+vec3(0,1,1)),h(i+vec3(1,1,1)),f.x),f.y),f.z);}
void main(){if(vY<uFloor||uClip>.5&&vP.y<.0)discard;float d=length(vP-cameraPosition);vec3 q=vP*clamp(24./d,.05,14.);o=vec4(mix((vC*uGain+uAdd)*(1.+uGrain*(.2*n(q)-.1))*mix(vec3(1),vec3(.74,.79,.92),vCs*.7),uHazeCol,1.-exp(-d*uHaze)),1.);
 if(uPass>.5){o=vec4(vC,vS.z*uGr);return;}
 vec3 s=vec3(vS.xy/max(vS.z,.01)*.5+.5+vec2(0.,uSh*.5),vS.z);float e=outside(s);if(e<=0.){if(uPh.y+uPh.z>0.){vec2 st=stir(s.xy);vec3 ph=mix(textureLod(uPhoto,st,uAl<.5&&uTr<.5?4.6:0.).rgb,texture(uPhoto,st).rgb,max(uPh.z,uStir.x>0.?1.:0.));float vis=step(s.z,abs(texture(uDepth,s.xy).a)*1.03+.3)*smoothstep(0.,.14,min(s.x,1.-s.x)+.01);if(uCarve>0.&&uPh.z<.5&&same(vP)>.955&&distance(ph,vC)>uCarve)discard;o.rgb=mix(o.rgb,ph,max(uPh.z,max(vis,atSpot()*smoothstep(0.,.14,min(s.x,1.-s.x)+.01))*min(1.,uPh.y*uKeep*.9)*(uStir.x>0.?1.-smoothstep(.4,1.1,distance(cameraPosition,uSpP)):1.)*smoothstep(uHand.x,uHand.y,same(vP))*(1.-smoothstep(uTol.x,uTol.y,distance(ph,o.rgb)))));}}
 else if(uDraw<3.)o.rgb=mix(uWall,o.rgb,smoothstep(.1,.35,uDraw-1.2*e+.25*(n(vec3(s.xy*9.,1.))-.5)));}`;

export class World{
 constructor(R,o){this.R=R;this.o=o;this.scene=new THREE.Scene();this.scene.matrixWorldAutoUpdate=true;this.batches=[];this.block=[];this.t=0;
  const c=v=>new THREE.Vector3(...v);
  this.U={uTime:{value:0},uPx:{value:.01},uBrush:{value:brushTexture(o.brush)},uSun:{value:c(o.sun).normalize()},uHaze:{value:o.haze||0},uHazeCol:{value:c(o.hazeCol||[1,1,1])},uPlayer:{value:new THREE.Vector3()},uFine:{value:new THREE.Vector3(...(o.fine||[0,0,0]))},uRelief:{value:o.relief},uStreak:{value:o.streak},uGloss:{value:o.gloss},uClip:{value:0},uAcc:{value:o.accent??.2},uEars:{value:o.ears||0},uFk:{value:o.fieldPx||1},uLive:{value:1},uGust:{value:o.gust??1},uCloud:{value:o.cloud||0},uVibe:{value:o.vibe||0},uPulse:{value:o.pulse||0},uRipple:{value:1},uStreak2:{value:o.streak2||0},uRings:{value:[0,1,2,3].map(()=>new THREE.Vector4())},uWag:{value:new THREE.Vector3()},uFlap:{value:new THREE.Vector2()},uFoam:{value:o.foam||0},uSwell:{value:o.swell||1},uAlign:{value:null},uAl:{value:1},uPhoto:{value:null},uDepth:{value:null},uPh:{value:new THREE.Vector4(0,0,0,1)},uDraw:{value:9},uKeep:{value:1},uWall:{value:new THREE.Vector3()},uPass:{value:0},uTol:{value:new THREE.Vector2(...(o.tol||[1.1,1.4]))},uFloor:{value:-1e9},uHand:{value:new THREE.Vector2(...(o.hand||[.9,.985]))},uStir:{value:new THREE.Vector4(o.stir||0,0,0,0)},uStill:{value:(o.still||[]).concat(Array(4).fill([9,9,.01,.01])).slice(0,4).map(q=>new THREE.Vector4(...q))},uGr:{value:1},uLoose:{value:.7},uPush:{value:o.push||0},uSh:{value:o.shift||0},uGrain:{value:o.grain??1},uGain:{value:new THREE.Vector3(1,1,1)},uAdd:{value:new THREE.Vector3()},uCarve:{value:0},uTr:{value:0},uSpP:{value:new THREE.Vector3()},uSpR:{value:new THREE.Vector3()},uSpU:{value:new THREE.Vector3()},uSpF:{value:new THREE.Vector3()},uSpT:{value:new THREE.Vector4(1,1,0,0)}};this.sun0=this.U.uSun.value.clone();this.group=null;this.anim=[];
  this.under=new THREE.ShaderMaterial({glslVersion:THREE.GLSL3,vertexShader:UNDER_V,fragmentShader:UNDER_F,side:THREE.DoubleSide,uniforms:{...this.U,uSwayB:{value:0}}});
  const seg=o.brush==='dot'?1:3,p=[],ix=[];for(let i=0;i<=seg;i++){p.push(i/seg-.5,-.5,0,i/seg-.5,.5,0);if(i<seg){const a=i*2;ix.push(a,a+2,a+1,a+1,a+2,a+3)}}
  this.quad={p:new THREE.BufferAttribute(new Float32Array(p),3),i:new THREE.BufferAttribute(new Uint16Array(ix),1)}}
 material(def,extra){const u={...this.U};for(const k in extra)u[k]=extra[k]&&extra[k].value!==undefined?extra[k]:{value:extra[k]};
  return new THREE.ShaderMaterial({glslVersion:THREE.GLSL3,vertexShader:VERT,fragmentShader:FRAG,defines:def,uniforms:u,side:THREE.DoubleSide,alphaToCoverage:true})}
 // plain underpainting: positions, indices, colours per point
 base(m,col,far,mv,fixed){const g=new THREE.BufferGeometry(),n=m.pos.length/3,c=new Float32Array(n*3);for(let i=0;i<n;i++){const q=typeof col==='function'?col([m.pos[i*3],m.pos[i*3+1],m.pos[i*3+2]]):col;c.set(q,i*3)}
  g.setAttribute('position',new THREE.BufferAttribute(m.pos instanceof Float32Array?m.pos:new Float32Array(m.pos),3));g.setAttribute('color',new THREE.BufferAttribute(c,3));const sw=new Float32Array(n);if(mv&&mv.at)for(let i=0;i<n;i++)sw[i]=mv.at([m.pos[i*3],m.pos[i*3+1],m.pos[i*3+2]]);g.setAttribute('sway',new THREE.BufferAttribute(sw,1));g.setIndex(m.idx);const o=new THREE.Mesh(g,mv||fixed||this.group?this.underMat(mv||{},fixed):this.under);o.layers.enable(1);if(this.group)this.group.push(o);if(far){o.frustumCulled=false}if(fixed&&m.pos.length>1200&&Math.abs(m.pos[1])>9)o.userData.dome=true;this.scene.add(o);return o}
 underMat(mv,fixed){return new THREE.ShaderMaterial({glslVersion:THREE.GLSL3,vertexShader:UNDER_V,fragmentShader:UNDER_F,side:THREE.DoubleSide,uniforms:{...this.U,uSwayB:{value:mv.sway||0},uWag:{value:new THREE.Vector3(...(mv.wag||[0,0,0]))},uFlap:{value:new THREE.Vector2(...(mv.flap||[0,0]))},...(fixed?{uAl:{value:0},uCarve:{value:0}}:{}),...(mv.carve?{uCarve:{value:mv.carve}}:{}),...(this.group&&!this.keepPhoto?{uKeep:{value:0},uCarve:{value:0}}:{})}})}
 /* a figure cut out of the painting (tools/stage_*.py): front and back sheet as thick as measured, covered with loose marks in its own paint.
    q: grid, thickness and place in the atlas; A: {rgb, w} pixels; P: F, HZ, EY. o: at [x, y, z], turn, flip, size: the same figure somewhere else; n: how many marks */
 cut(q,A,P,rnd,o={}){const raw=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0)),T=q._t||(q._t=raw(q.t)),K=q._k||(q._k=raw(q.m)),{gw,gh,st}=q,k0=q.uv[2]/q.w,on=(i,j)=>{if(i<0||j<0||i>=gw||j>=gh)return 0;const k=j*gw+i;return K[k>>3]>>(k&7)&1},th=(i,j)=>T[clamp(Math.round(j),0,gh-1)*gw+clamp(Math.round(i),0,gw-1)]/255*q.tm*(o.thin||1),
   s=o.size||1,ca=Math.cos(o.turn||0),sa=Math.sin(o.turn||0),fl=o.flip||1,bx=(q.fx-500)/P.F*q.d,by=P.EY+(P.HZ-q.fy)/P.F*q.d,
   place=(x,y,z)=>{if(!o.at)return[x,y,z];const a=(x-bx)*s*fl,b=(y-by)*s,c=(z+q.d)*s;return[o.at[0]+a*ca+c*sa,o.at[1]+b,o.at[2]-a*sa+c*ca]},dir=v=>{if(!o.at)return v;const a=v[0]*fl;return[a*ca+v[2]*sa,v[1],-a*sa+v[2]*ca]},
   pt=(i,j,f)=>{const t=th(i,j),d=q.d+(f?t:-t);return place((q.x+i*st-500)/P.F*d,P.EY+(P.HZ-q.y-j*st)/P.F*d,-d)},
   px=(i,j)=>{const x=clamp(Math.floor(i*st*k0),0,q.uv[2]-1)+q.uv[0],y=clamp(Math.floor(j*st*k0),0,q.uv[3]-1)+q.uv[1],e=(y*A.w+x)*4;return[A.rgb[e]/255,A.rgb[e+1]/255,A.rgb[e+2]/255]};
  const pos=[],col=[],idx=[],w=q.d/P.F*st*s;const soft=(i,j)=>{const a=px(i,j),b=px(i+1.3,j+.6),c=px(i-1.1,j-.8),d=px(i+.4,j-1.4);return[0,1,2].map(n=>(a[n]+b[n]+c[n]+d[n])/4*.94)},stp=Math.max(1,o.coarse||1);
  const W=Math.ceil((gw-1)/stp)+1,Hh=Math.ceil((gh-1)/stp)+1,use=new Uint8Array(W*Hh);for(let f=0;f<2;f++){const e=pos.length/3;for(let j=0;j<Hh;j++)for(let i=0;i<W;i++){const a=Math.min(i*stp,gw-1),b=Math.min(j*stp,gh-1);pos.push(...pt(a,b,f));col.push(soft(a,b))}
   for(let j=0;j<Hh-1;j++)for(let i=0;i<W-1;i++){const a=Math.round(i*stp),b=Math.round(j*stp),a2=Math.min(Math.round(a+stp),gw-1),b2=Math.min(Math.round(b+stp),gh-1);if(on(a,b)&&on(a2,b)&&on(a,b2)&&on(a2,b2)){const k=e+j*W+i;idx.push(k,k+W,k+1,k+1,k+W,k+W+1);use[j*W+i]=1}}}
  // close the sides: where a sheet ends, front and back are joined
  {const N=W*Hh,U=(i,j)=>i>=0&&j>=0&&i<W-1&&j<Hh-1&&use[j*W+i],J=(a,b)=>idx.push(a,b,a+N,b,b+N,a+N);for(let j=0;j<Hh;j++)for(let i=0;i<W;i++){const k=j*W+i;if(j<Hh-1&&U(i,j)!==U(i-1,j)&&(U(i,j)||U(i-1,j)))J(k,k+W);if(i<W-1&&U(i,j)!==U(i,j-1)&&(U(i,j)||U(i,j-1)))J(k,k+1)}}
  let ci=0;this.base({pos,idx},()=>col[ci++],false,o.sway?{sway:1,at:o.sway}:null);
  let area=0;for(let k=0;k<gw*gh;k++)area+=K[k>>3]>>(k&7)&1;area*=w*w*2.3;const Wm=(o.W||Math.max(.0065,.0021*q.d))*Math.max(1,s*.9),n=Math.min(o.max||60000,Math.round(area/(Wm*Wm*(o.len||2.1))*(o.cover||1.45))),L=[];
  for(let c=0,tr=0;c<n&&tr<n*12;tr++){const i=rnd()*(gw-1),j=rnd()*(gh-1);if(!on(Math.round(i),Math.round(j)))continue;const f=c&1,p=pt(i,j,f),e=1.5,gx=(th(i+e,j)-th(i-e,j))/(2*e*w/s),gy=(th(i,j+e)-th(i,j-e))/(2*e*w/s);
   // marks run along the form: down a skirt, round a hat
   const nn=V.norm([-gx*-1*-1,gy*-1*-1,f?-1:1]);let v=[.18*(rnd()-.5)-gx*gy*.4,1,0];const nr=dir(V.norm([-gx,gy,f?-1:1])),d=dir(V.norm(v));const cc=px(i+(rnd()-.5)*.8,j+(rnd()-.5)*.8);
   L.push({p:V.add(p,nr,Wm*.3),d,n:nr,L:Wm*(o.len||2.1)*(.7+rnd()*.6),W:Wm*(.8+rnd()*.4),c:cc,sway:o.sway?o.sway(p):0});c++}
  // the narrow sides: marks between front and back, along the edge
  {const ed=[];let ar=0;for(let j=0;j<gh;j++)for(let i=0;i<gw;i++)if(on(i,j)){const l=!on(i-1,j),r=!on(i+1,j);if(l||r||!on(i,j-1)){const t=th(i,j)*2;if(t>.02){ar+=t*w;ed.push([i,j,l?-1:r?1:0,ar])}}}
   const m=Math.min(9000,Math.round(ar/(Wm*Wm*(o.len||2.1))*1.7));for(let c=0;c<m&&ed.length;c++){const g=rnd()*ar;let a=0,b=ed.length-1;while(a<b){const h=a+b>>1;ed[h][3]<g?a=h+1:b=h}const[i,j,sd]=ed[a],u=rnd(),A0=pt(i,j,0),B0=pt(i,j,1),nr=dir(V.norm([sd||.01,sd?0:1,(u-.5)*-1.2]));
    L.push({p:V.add(V.mix(A0,B0,u),nr,Wm*.3),d:dir(sd?[0,1,0]:[1,0,0]),n:nr,L:Wm*(o.len||2.1)*(.7+rnd()*.6),W:Wm*(.8+rnd()*.4),c:px(i-sd*(.5+rnd()*4),j+(rnd()-.5)*2),sway:o.sway?o.sway(A0):0})}}
  this.marks(L,{pad:.3,maxS:o.maxS||9,vibe:o.vibe??.45,pulse:0,lift:.1,sway:o.sway?1:0,...o.mk});return{n:L.length,bx,by}}
 /* surfaces that carry real paint: a mesh with places in a picture. Used for things cut out of a painting and for walls joined from its paint.
    m: {pos, nor, uv, col (tint), sway, idx}. o: amb/dir (how much the light does), rim (dark contour where the form turns away), rep, flut (own movement in metres), shift [x, y] speed of the picture */
 paper(m,img,o={}){const g=new THREE.BufferGeometry(),A=(k,a,n)=>g.setAttribute(k,new THREE.BufferAttribute(a instanceof Float32Array?a:new Float32Array(a),n)),n=m.pos.length/3;A('position',m.pos,3);A('normal',m.nor,3);A('uv',m.uv,2);A('color',m.col||new Float32Array(n*3).fill(1),3);A('sway',m.sway||new Float32Array(n),1);g.setIndex(m.idx);
  const C=this.papers||(this.papers=new Map()),key=[img.src?img.src.slice(-90)+img.width:0,o.rep||0].join();let t=C.get(key);if(!t){t=new THREE.Texture(img);if(o.rep)t.wrapS=t.wrapT=o.rep===2?THREE.MirroredRepeatWrapping:THREE.RepeatWrapping;t.minFilter=THREE.LinearMipmapLinearFilter;t.anisotropy=8;t.needsUpdate=true;C.set(key,t)}
  const q=new THREE.Mesh(g,new THREE.ShaderMaterial({glslVersion:THREE.GLSL3,side:THREE.DoubleSide,uniforms:{...this.U,uTex:{value:t},uLt:{value:new THREE.Vector2(o.amb??.72,o.dir??.42)},uRimP:{value:o.rim||0},uRimC:{value:new THREE.Vector3(...(o.rimCol||[.1,.15,.27]))},uFlut:{value:o.flut||0},uCurt:{value:o.curtain||0},uBump:{value:o.bump||0},uFix:{value:o.flat?1:0}},
   vertexShader:`precision highp float;in vec3 color;in float sway;uniform float uTime,uFlut,uCurt;${WIND}out vec3 vC,vN,vP;out vec2 vU;void main(){vec4 p=modelMatrix*vec4(position,1.);float go=smoothstep(0.,5.,uTime)*uLive,t=uTime;
    if(uFlut>0.&&sway>0.){vec3 q=p.xyz*6.;p.xyz+=go*sway*uFlut*vec3(sin(t*.83+p.x*2.1+p.y*1.7)+.35*sin(t*2.1+q.y+q.z),.45*sin(t*1.13+p.x*3.1)+.25*sin(t*1.9+q.x),.8*sin(t*.71+p.y*2.3)+.35*sin(t*2.4+q.x+q.y));}
    if(uCurt>0.){float a=sway*sway;p.x+=go*uCurt*a*(.62+.34*sin(t*.6+position.z*.8)+.18*sin(t*1.3+position.z*7.)+.08*sin(t*2.7+position.y*6.));p.z+=go*uCurt*a*.18*sin(t*.9+position.y*3.);}
    vP=p.xyz;vN=mat3(modelMatrix)*normal;vC=color;vU=uv;gl_Position=projectionMatrix*viewMatrix*p;}`,
   fragmentShader:`precision highp float;precision highp sampler2D;in vec3 vC,vN,vP;in vec2 vU;out vec4 o;uniform sampler2D uTex;uniform vec2 uLt;uniform vec3 uSun,uRimC,uSpP,uSpR,uSpU,uSpF;uniform vec4 uSpT;uniform float uRimP,uPass,uFix,uBump,uTime;${PHOTO}
   float lum(vec2 u){return dot(texture(uTex,u).rgb,vec3(.35,.5,.15));}
   float hh(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hh(i),hh(i+vec2(1,0)),f.x),mix(hh(i+vec2(0,1)),hh(i+vec2(1,1)),f.x),f.y);}
   vec3 spot(vec3 p){vec3 r=p-uSpP;float z=dot(r,uSpF);return vec3(vec2(dot(r,uSpR)/uSpT.y,dot(r,uSpU))/max(z,.01)/uSpT.x*.5+.5+vec2(0.,uSpT.w*.5),z);}
   void main(){vec3 c=texture(uTex,vU).rgb*vC,n=normalize(vN),V=normalize(cameraPosition-vP);if(uFix<.5&&dot(n,V)<0.)n=-n;c*=uLt.x+uLt.y*max(dot(n,uSun),0.);
    if(uBump>0.){/* thick paint: light paint lies higher. The ridges catch the light of the window and glint as one walks past */vec3 px=dFdx(vP),py=dFdy(vP),r1=cross(py,n),r2=cross(n,px);float dt=dot(px,r1),h=lum(vU),hx=clamp(lum(vU+dFdx(vU))-h,-.2,.2)*uBump,hy=clamp(lum(vU+dFdy(vU))-h,-.2,.2)*uBump;vec3 g=sign(dt)*(hx*r1+hy*r2);vec3 m=normalize(max(abs(dt),1e-12)*n-g);float k=clamp(dot(m,uSun)-dot(n,uSun),-.5,.5);c*=1.+.5*k;c+=vec3(1.,.95,.75)*.22*(pow(max(dot(m,normalize(uSun+V)),0.),30.)-pow(max(dot(n,normalize(uSun+V)),0.),30.))*step(0.,dot(n,uSun)+.3);}
    if(uRimP>0.){float k=abs(dot(n,V)),b=vn(vU*vec2(90.,60.))*.10+vn(vU*vec2(420.,260.))*.06;c=mix(c,uRimC*(.8+.5*vn(vU*vec2(300.,40.))),uRimP*smoothstep(.40,.26,k+b));}
    vec3 s=spot(vP);if(uPass>.5){o=vec4(c,s.z);return;}float e=outside(s);if(e<=0.&&uPh.z>0.)c=mix(c,texture(uPhoto,s.xy).rgb,uPh.z);
    if(uDraw<3.&&e>0.)c=mix(uWall,c,smoothstep(.1,.35,uDraw-1.2*e+.3*(vn(s.xy*vec2(26.,14.))-.5)));o=vec4(c,1.);}`}));q.frustumCulled=!o.always;q.layers.enable(1);if(this.group)this.group.push(q);this.scene.add(q);return q}
 /* the painted sky as it is, all the way round (tools/stage_vangogh.py): the paint flows along the direction of its strokes.
    Two copies half a cycle apart; one takes over from the other stroke by stroke, not as a fade, so that it stays paint */
 heaven(img,flow,o={}){const T=(i,rep)=>{const t=new THREE.Texture(i);t.wrapS=THREE.RepeatWrapping;t.minFilter=rep?THREE.LinearFilter:THREE.LinearMipmapLinearFilter;t.generateMipmaps=!rep;t.anisotropy=8;t.needsUpdate=true;return t},g=new THREE.SphereGeometry(o.r||900,96,48),m=new THREE.ShaderMaterial({glslVersion:THREE.GLSL3,side:THREE.BackSide,depthWrite:true,uniforms:{...this.U,uSkyA:{value:T(img)},uSkyF:{value:T(flow,1)},uE:{value:new THREE.Vector2(o.e0??-6,o.e1??90)}},
   vertexShader:`out vec3 vD;void main(){vD=position;vec4 p=vec4(position+cameraPosition,1.);gl_Position=projectionMatrix*viewMatrix*p;}`,
   fragmentShader:`precision highp float;precision highp sampler2D;in vec3 vD;out vec4 o;uniform sampler2D uSkyA,uSkyF;uniform vec2 uE;uniform float uTime,uPass;${WIND}${PHOTO}
   float vn(vec2 p){return wn(p)*.5+.5;}
   vec3 paint(vec2 u,vec2 dx,vec2 dy){return textureGrad(uSkyA,u,dx,dy).rgb;}
   void main(){vec3 d=normalize(vD);float az=atan(d.x,-d.z),el=degrees(asin(clamp(d.y,-1.,1.)));vec2 u=vec2(az/6.2831853+.5,clamp((el-uE.x)/(uE.y-uE.x),.001,.999)),dx=dFdx(u),dy=dFdy(u);if(abs(dx.x)>.5)dx.x-=sign(dx.x);if(abs(dy.x)>.5)dy.x-=sign(dy.x);
    vec3 f=texture(uSkyF,u).rgb;vec2 v=(f.rg*2.-1.)*vec2(1.,-1.);float amp=f.b,ce=max(cos(radians(el)),.15);vec2 st=v*vec2(1./ce,1.)/vec2(360.,uE.y-uE.x);
    float n=vn(u*vec2(90.,34.)),t=uTime*.05*uLive+n*.55,A=5.2*amp*(.6+.4*uLive);float p0=fract(t),p1=fract(t+.5);vec3 a=paint(u-st*A*(p0-.5),dx,dy),b=paint(u-st*A*(p1-.5),dx,dy);
    float w=abs(p0*2.-1.),lum=dot(a-b,vec3(.33))*1.6;vec3 c=mix(a,b,smoothstep(.36,.64,w+(vn(u*vec2(900.,300.))-.5)*.22-lum*.5));c=mix(paint(u,dx,dy),c,smoothstep(0.,.12,amp));
    vec3 P=uSpP+d*800.,s=spot(P);if(uPass>.5){o=vec4(c,s.z);return;}float e=outside(s);
    if(e<=0.)c=mix(c,texture(uPhoto,s.xy).rgb,uPh.z);if(uDraw<3.&&e>0.)c=mix(uWall,c,smoothstep(.1,.35,uDraw-1.2*e+.3*(vn(s.xy*vec2(26.,9.))-.5)));o=vec4(c,1.);}`}),q=new THREE.Mesh(g,m);q.frustumCulled=false;q.renderOrder=-5;q.layers.enable(1);this.scene.add(q);return q}
 // things that travel: everything made inside fn moves together. path(t) gives [x, y, z, turn]
 travel(pivot,path,fn,keep){this.group=[];this.keepPhoto=keep;fn();this.keepPhoto=false;const g=this.group;this.group=null;const A=new THREE.Matrix4(),B=new THREE.Matrix4().makeTranslation(-pivot[0],-pivot[1],-pivot[2]),Rr=new THREE.Matrix4();for(const o of g)o.matrixAutoUpdate=false;this.anim.push(t=>{const[x,y,z,a,r]=path(t);A.makeTranslation(pivot[0]+x,pivot[1]+y,pivot[2]+z).multiply(Rr.makeRotationFromEuler(new THREE.Euler(0,a||0,r||0,'YXZ'))).multiply(B);for(const o of g){if(o.userData.m0)o.matrix.multiplyMatrices(A,o.userData.m0);else o.matrix.copy(A);o.matrixWorldNeedsUpdate=true}})}
 /* split: cut a large group into blocks of that many metres, so that what is far away or out of sight costs little */
 marks(list,opt={}){if(!list.length)return;if(opt.split){const g=new Map(),q=opt.split;for(const m of list){const k=m.p.map(v=>Math.floor(v/q)).join();g.has(k)?g.get(k).push(m):g.set(k,[m])}for(const l of g.values())this.marks(l,{...opt,split:0});return}const n=list.length,rnd=RNG(n);for(let i=n-1;i>0;i--){const j=Math.floor(rnd()*(i+1));[list[i],list[j]]=[list[j],list[i]]}
  const P=new Float32Array(n*4),D=new Int16Array(n*4),N=new Int16Array(n*4),S=new Float32Array(n*2),C=new Uint8Array(n*4),q=v=>Math.round(clamp(v,-1,1)*32767),b=new THREE.Box3(),v=new THREE.Vector3();let wm=0;
  list.forEach((m,i)=>{P.set([...m.p,(i+.5)/n],i*4);D.set([q(m.d[0]),q(m.d[1]),q(m.d[2]),q((m.cv||0)/2)],i*4);N.set([q(m.n[0]),q(m.n[1]),q(m.n[2]),q(m.sway||0)],i*4);S.set([m.L,m.W],i*2);C.set([...m.c.map(x=>Math.round(clamp(x)*255)),Math.floor(rnd()*255)],i*4);b.expandByPoint(v.set(...m.p));wm+=m.W/n});
  const g=new THREE.InstancedBufferGeometry();g.setAttribute('position',this.quad.p);g.setIndex(this.quad.i);const A=(k,a,s,nm)=>g.setAttribute(k,new THREE.InstancedBufferAttribute(a,s,nm));A('iPos',P,4);A('iDir',D,4,true);A('iNor',N,4,true);A('iSize',S,2);A('iCol',C,4,true);
  g.boundingSphere=b.getBoundingSphere(new THREE.Sphere());g.boundingSphere.radius+=opt.pad||1;g.instanceCount=n;
  const mat=this.material(opt.sky?{SKY:1,...(opt.sky.uInk?{INK:1}:{}),...(this.o.brush==='dot'?{DOTS:1}:{})}:opt.traced?{TRACED:1}:{},{...(opt.sky||{}),...(opt.wag?{uWag:new THREE.Vector3(...opt.wag)}:{}),...(opt.flap?{uFlap:new THREE.Vector2(...opt.flap)}:{}),...(opt.vibe!==undefined?{uVibe:opt.vibe}:{}),...(opt.pulse!==undefined?{uPulse:opt.pulse}:{}),...(opt.loose!==undefined?{uLoose:opt.loose}:{}),...(opt.loose===0?{uKeep:0,uHaze:0}:{}),uAl:opt.sky||opt.fixed?0:1,uKeep:this.group&&!this.keepPhoto||opt.sky||opt.loose===0?0:1,uRim:opt.rim||0,uRimCol:new THREE.Vector3(...(opt.rimCol||[0,0,0])),uSway:opt.sway||0,uFlow:opt.flow||0,uMaxS:opt.maxS||8,uSpread:opt.spread||0,uLift:opt.lift||0,uWmin:opt.sky?.09:.01});
  const o=new THREE.Mesh(g,mat);this.scene.add(o);if(this.group)this.group.push(o);this.batches.push({o,n,w:wm,s:g.boundingSphere,maxS:opt.maxS||8});return o}
 // ground. fn(x,z) gives {h, m, s, a}: height, material number, shadow 0..1, direction. mats: list of {pal, shade, ...}
 field(fn,mats,f){this.f=f;this.fn=fn;const make=(size,n)=>{const d=new Uint16Array(n*n*4),F=THREE.DataUtils.toHalfFloat;for(let j=0;j<n;j++)for(let i=0;i<n;i++){const q=fn(f.cx+((i+.5)/n-.5)*size,f.cz+((j+.5)/n-.5)*size),k=(j*n+i)*4;d[k]=F(q.h);d[k+1]=F(q.m);d[k+2]=F(q.s||0);d[k+3]=F(q.a||0)}
   const t=new THREE.DataTexture(d,n,n,THREE.RGBAFormat,THREE.HalfFloatType);t.minFilter=t.magFilter=THREE.NearestFilter;t.needsUpdate=true;return t};
  // where the paint comes from: made in the same pass as the ground, so that fn is called once per place
  const both=(size,n)=>{const d=new Uint16Array(n*n*4),e=new Uint16Array(n*n*4),F=THREE.DataUtils.toHalfFloat;for(let j=0;j<n;j++)for(let i=0;i<n;i++){const q=fn(f.cx+((i+.5)/n-.5)*size,f.cz+((j+.5)/n-.5)*size),k=(j*n+i)*4;d[k]=F(q.h);d[k+1]=F(q.m);d[k+2]=F(q.s||0);d[k+3]=F(q.a||0);for(let a=0;a<4;a++)e[k+a]=F(q.ink[a])}return[d,e].map(a=>{const t=new THREE.DataTexture(a,n,n,THREE.RGBAFormat,THREE.HalfFloatType);t.minFilter=t.magFilter=THREE.NearestFilter;t.needsUpdate=true;return t})};
  const[near,inkN]=f.ink?both(f.near,f.nearN||1024):[make(f.near,f.nearN||1024)],[far,inkF]=f.ink?both(f.far,f.farN||768):[make(f.far,768)],pd=new Uint8Array(8*32*4).fill(255),m1=[],m2=[];
  for(let k=0;k<16;k++){const m=mats[k];m1.push(new THREE.Vector4(...(m?[m.len||1.6,m.wid||1,m.up||0,m.bend||0]:[1,1,0,0])));m2.push(new THREE.Vector4(...(m?[m.spread??1,m.reflect||0,m.tilt||0,m.dens||1]:[1,0,0,1])));if(m)for(let i=0;i<8;i++){pd.set(m.pal[i%m.pal.length].map(x=>x*255),(k*16+i)*4);pd.set((m.shade||m.pal)[i%(m.shade||m.pal).length].map(x=>x*255),(k*16+8+i)*4)}}
  const pt=new THREE.DataTexture(pd,8,32,THREE.RGBAFormat);pt.needsUpdate=true;
  const R0=f.R0||3;this.fieldMat=this.material({FIELD:1,...(f.traced?{TRACED:1}:{}),...(f.water?{WATER:1}:{}),...(f.steep?{STEEP:1}:{}),...(f.ink?{INK:1}:{})},{...(f.ink?{uInk:f.ink,uInkN:inkN,uInkF:inkF,uInkC:f.inkC??1.55}:{}),uNear:near,uFar:far,uPal:pt,uRefl:null,uMapSize:new THREE.Vector4(f.near,f.far,f.cx,f.cz),uMat:m1,uMat2:m2,uAl:f.fixed?0:1,uR0:R0,uEye:f.eye||1.6,uWmin:f.wmin,uMaxS:1,uSpread:0,uLift:f.lift||0,uRim:0,uRimCol:new THREE.Vector3(),uSway:0,uFlow:0});
  // underpainting of the ground: fine grid near the middle, coarse further away
  const ax=[];for(let v=-f.far/2;v<f.far/2;){ax.push(v);const a=Math.abs(v);v+=a<f.fine?f.step:Math.min(f.coarse||12,f.step+(a-f.fine)*.12)}ax.push(f.far/2);const n=ax.length,pos=new Float32Array(n*n*3),idx=[],col=[],mean=mats.map(m=>[m.pal,m.shade||m.pal].map(p=>[0,1,2].map(i=>p.reduce((s,c)=>s+c[i],0)/p.length*(m.dark||.86))));
  for(let j=0;j<n;j++)for(let i=0;i<n;i++){const x=f.cx+ax[i],z=f.cz+ax[j],q=(f.baseFn||fn)(x,z);const wet=f.water&&!!(mats[q.m]&&mats[q.m].reflect);pos.set([x,(wet?f.raw(x,z)-.03:q.h-(mats[q.m].drop??.02)),z],(j*n+i)*3);const a=mean[wet?1:q.m];if(q.c)col.push(q.c);else col.push([0,1,2].map(k=>a[0][k]+(a[1][k]-a[0][k])*(q.s||0)));if(i<n-1&&j<n-1){const a=j*n+i;idx.push(a,a+n,a+1,a+1,a+n,a+n+1)}}
  let ci=0;const g=this.base({pos,idx},()=>col[ci++],true,null,f.fixed);g.layers.disable(1);this.groundMesh=g;if(f.water){0}g.material=this.underMat({},f.fixed);g.material.uniforms.uGr={value:-1};g.material.uniforms.uCarve={value:0};if(f.water)g.material.uniforms.uFloor={value:-.55};
  if(f.water){const h=f.far/2,wp=[];const k=24,wi=[];for(let j=0;j<=k;j++)for(let i=0;i<=k;i++){wp.push(f.cx-h+i/k*2*h,-.008,f.cz-h+j/k*2*h);if(i<k&&j<k){const a=j*(k+1)+i;wi.push(a,a+k+1,a+1,a+1,a+k+1,a+k+2)}}this.base({pos:wp,idx:wi},mean[2][0],true,null,true).layers.disable(1)}
  // rings of cells; every ring has its own set of random places
  this.rings=[];for(let k=0;k<(f.rings||7);k++){const R=R0*2**k,S=R*.75;this.rings.push({R,S,pool:[],attr:null,n:0})}this.makeRings()}
 extent(k,i,j,S){const c=this.ext||(this.ext=new Map()),q=k*1e8+(i+5e3)*1e4+j+5e3;let e=c.get(q);if(!e){let lo=1e9,hi=-1e9;const n=S>4?8:4;for(let a=0;a<=n;a++)for(let b=0;b<=n;b++){const h=this.fn((i+a/n)*S,(j+b/n)*S).h;lo=Math.min(lo,h);hi=Math.max(hi,h)}c.set(q,e=[lo-.3,hi+.3])}return e}
 dens(d,first){const f=this.f,px=this.U.uPx.value*this.U.uFk.value,W=Math.max(f.wmin,px*d);return Math.min(1,(f.eye||1.6)/d)/(W*W)}
 makeRings(){const f=this.f,rnd=RNG(3);for(const[k,r]of this.rings.entries()){const d0=k?this.dens(r.R):1/(f.wmin*f.wmin),n=Math.ceil(Math.min(f.cap||30000,r.S*r.S*d0*f.cover*(k>3?2:1)));if(n===r.n)continue;r.n=n;const a=new Float32Array(n*4);for(let i=0;i<n;i++)a.set([rnd(),rnd(),(i+.5)/n,rnd()],i*4);r.attr=new THREE.InstancedBufferAttribute(a,4);for(const m of r.pool){this.scene.remove(m);const g=m.geometry;g.deleteAttribute('position');g.setIndex(null);g.dispose()}/* the quad is shared: disposing it would break whatever was drawn last */r.pool=[]}this.ringPx=this.U.uPx.value}
 cell(r,i){while(r.pool.length<=i){const g=new THREE.InstancedBufferGeometry();g.setAttribute('position',this.quad.p);g.setIndex(this.quad.i);g.setAttribute('iA',r.attr);g.boundingSphere=new THREE.Sphere(new THREE.Vector3(.5,0,.5),.9);const m=new THREE.Mesh(g,this.fieldMat);m.matrixAutoUpdate=false;this.scene.add(m);r.pool.push(m)}return r.pool[i]}
 /* a sky as two maps: colour and direction, seen from the middle. fn(d, az, el) gives {c, a, b} (colour, to the right, up).
    map: the piece taken from the real painting (tools/extract_sky.py), laid over it */
 skyMaps(fn,map,W=1024,H=256,tone=p=>p){const c=new Uint8Array(W*H*4),v=new Uint16Array(W*H*4),F=THREE.DataUtils.toHalfFloat;let raw=null;if(map)raw=Uint8Array.from(atob(map.data),x=>x.charCodeAt(0));
  for(let j=0;j<H;j++)for(let i=0;i<W;i++){const az=((i+.5)/W-.5)*6.28318,el=(j+.5)/H*1.69-.12,ce=Math.cos(el),q=fn([Math.sin(az)*ce,Math.sin(el),-Math.cos(az)*ce],az,el);let{c:col,a,b}=q;
   if(raw){const[a0,a1,e0,e1]=map.range,u=(az-a0)/(a1-a0),w=(el-e0)/(e1-e0);if(u>0&&u<1&&w>-.4&&w<1){const x=Math.min(map.w-1,Math.floor(u*map.w)),y=Math.max(0,Math.min(map.h-1,Math.floor(w*map.h))),k=(y*map.w+x)*6,s=t=>t<0?0:t>1?1:t*t*(3-2*t),m=raw[k+5]/255*s(u*7)*s((1-u)*7)*s((1-w)*4)*s((w+.4)*4);let p=[raw[k]/255,raw[k+1]/255,raw[k+2]/255];p=tone(p);col=col.map((z,n)=>z+(p[n]-z)*m);a+=((raw[k+3]/127.5-1)-a)*m;b+=((raw[k+4]/127.5-1)-b)*m}}
   const o=(j*W+i)*4;for(let n=0;n<3;n++)c[o+n]=Math.round(clamp(col[n])*255);c[o+3]=255;v[o]=F(a);v[o+1]=F(b);v[o+3]=F(1)}
  const T=(d,t,f)=>{const x=new THREE.DataTexture(d,W,H,THREE.RGBAFormat,t);x.wrapS=THREE.RepeatWrapping;x.minFilter=x.magFilter=f;x.needsUpdate=true;return x};
  return{col:T(c,THREE.UnsignedByteType,THREE.NearestFilter),dir:T(v,THREE.HalfFloatType,THREE.LinearFilter),at(az,el){const i=((Math.floor((az/6.28318+.5)*W)%W)+W)%W,j=Math.max(0,Math.min(H-1,Math.floor((el+.12)/1.69*H))),o=(j*W+i)*4;return[c[o]/255,c[o+1]/255,c[o+2]/255]}}}
 // the painter's spot: position, direction, angle of view, shape of the painting, and the measured corrections (tools/align.py)
 spot(p,yaw,pitch,fov,ratio,map){const U=this.U,m=new THREE.Matrix4().makeRotationFromEuler(new THREE.Euler(pitch,yaw,0,'YXZ'));U.uSpP.value.set(...p);m.extractBasis(U.uSpR.value,U.uSpU.value,U.uSpF.value);U.uSpF.value.negate();U.uSpT.value.set(Math.tan(fov*Math.PI/360),ratio,map?1:0,this.o.shift||0);
  const n=map?map.w*map.h:1,d=new Uint16Array(n*4),F=THREE.DataUtils.toHalfFloat;if(map){const b=Uint8Array.from(atob(map.data),x=>x.charCodeAt(0)),v=new Int16Array(b.buffer);for(let i=0;i<n;i++){d[i*4]=F(v[i*2]/65536);d[i*4+1]=F(v[i*2+1]/65536)}}const t=new THREE.DataTexture(d,map?map.w:1,map?map.h:1,THREE.RGBAFormat,THREE.HalfFloatType);t.minFilter=t.magFilter=THREE.LinearFilter;t.needsUpdate=true;U.uAlign.value=t}

 // the original as a slide: load it, and store how far away everything is, so that nothing behind something else gets its colour
 photo(img,keep){if(this.o.veil)return this.curtain(img);const U=this.U,t=new THREE.Texture(img);t.generateMipmaps=true;t.minFilter=THREE.LinearMipmapLinearFilter;t.anisotropy=4;t.needsUpdate=true;U.uPhoto.value=t;
  const rt=new THREE.WebGLRenderTarget(1024,768,{type:THREE.FloatType,minFilter:THREE.NearestFilter,magFilter:THREE.NearestFilter}),c=new THREE.PerspectiveCamera(2*Math.atan(U.uSpT.value.x)*180/Math.PI,U.uSpT.value.y,.05,20000),m=new THREE.Matrix4().makeBasis(U.uSpR.value,U.uSpU.value,U.uSpF.value.clone().negate());c.position.copy(U.uSpP.value);c.quaternion.setFromRotationMatrix(m);c.updateMatrixWorld();if(this.o.shift)c.projectionMatrix.elements[9]=-this.o.shift;
  const was=[];this.scene.traverse(o=>{if(o.isMesh){was.push([o,o.visible]);if(!('uPass' in o.material.uniforms)||o.geometry.isInstancedBufferGeometry)o.visible=false}});for(const f of this.anim)f(this.t);U.uDepth.value=null;U.uPass.value=1;this.R.setRenderTarget(rt);this.R.setClearColor(0xffffff);this.R.clear();this.R.render(this.scene,c);this.R.setRenderTarget(null);this.R.setClearColor(0);U.uPass.value=0;for(const[o,v]of was)o.visible=v;U.uDepth.value=rt.texture;this.pd=rt;U.uPh.value.set(0,keep,0,1.2);if(!this.o.own)this.match(img)}
 // beyond the frame the sky and the ground get the same tone as in the original: compare averages of what is seen inside the frame
 match(img){const W=256,H=192,k=document.createElement('canvas');k.width=W;k.height=H;const x=k.getContext('2d',{willReadFrequently:true});x.drawImage(img,0,0,W,H);const ph=x.getImageData(0,0,W,H).data,px=new Float32Array(1024*768*4);this.R.readRenderTargetPixels(this.pd,0,0,1024,768,px);this.px=px;
  const st=[0,1].map(()=>({n:0,a:[0,0,0],b:[0,0,0],aa:[0,0,0],bb:[0,0,0]}));for(let j=4;j<H-4;j++)for(let i=4;i<W-4;i++){const q=((767-j*4-2)*1024+i*4+2)*4,z=px[q+3],s=z<0?st[1]:z>(this.o.sky||250)?st[0]:null;if(!s)continue;s.n++;for(let c=0;c<3;c++){const a=px[q+c]/(z<0?this.o.dark||.9:1),b=ph[(j*W+i)*4+c]/255;if(c===0&&Math.hypot(...[0,1,2].map(e=>px[q+e]/(z<0?this.o.dark||.9:1)-ph[(j*W+i)*4+e]/255))>.42){s.n--;break}s.a[c]+=a;s.b[c]+=b;s.aa[c]+=a*a;s.bb[c]+=b*b}}
  const tone=st.map(s=>{if(s.n<400)return null;const g=[],o=[];for(let c=0;c<3;c++){const A=s.a[c]/s.n,B=s.b[c]/s.n,sa=Math.sqrt(Math.max(1e-6,s.aa[c]/s.n-A*A)),sb=Math.sqrt(Math.max(1e-6,s.bb[c]/s.n-B*B)),k=clamp(sb/sa,.8,1.1);g.push(k);o.push(B-A*k)}return[new THREE.Vector3(...g),new THREE.Vector3(...o)]});this.tone=tone;
  const set=(m,t)=>{if(!t||!m.uniforms)return;m.uniforms.uGain={value:t[0]};m.uniforms.uAdd={value:t[1]}};this.scene.traverse(q=>{if(!q.isMesh)return;const m=q.material;if(m.defines&&m.defines.SKY)set(m,tone[0]);else if(m===this.fieldMat||q===this.groundMesh)set(m,tone[1]);else if(q.userData.dome)set(m,tone[0])})}
 /* strokes traced from the original (tools/trace.py), laid onto the world: every stroke looks around its own place for the surface whose colour suits it best.
    Seen from the painter's spot the picture stays exactly the same, whatever the distance. o.sway(p), o.flow for the sky */
 trace(buf,o={}){if(!this.px){this.px=new Float32Array(1024*768*4);this.R.readRenderTargetPixels(this.pd,0,0,1024,768,this.px)}const U=this.U,rt=this.pd,Wd=rt.width,Hd=rt.height,px=this.px;const v=new DataView(buf),n=buf.byteLength/12,tn=U.uSpT.value.x,ra=U.uSpT.value.y,Rr=U.uSpR.value.toArray(),Uu=U.uSpU.value.toArray(),Ff=U.uSpF.value.toArray(),P0=U.uSpP.value.toArray(),far=o.far||300;
  const at=(x,y)=>{const i=Math.min(Wd-1,Math.max(0,Math.floor(x*Wd))),j=Math.min(Hd-1,Math.max(0,Math.floor((1-y)*Hd)));return(j*Wd+i)*4},un=(x,y,z)=>{const a=(x*2-1)*tn*ra*z,b=(1-y*2-U.uSpT.value.w)*tn*z;return[0,1,2].map(i=>P0[i]+Rr[i]*a+Uu[i]*b+Ff[i]*z)},near=[],sky=[],ring=[[0,0,0]];for(const r of[6,13,22,34])for(let k=0;k<8;k++)ring.push([Math.cos(k*.785+r)*r/1000,Math.sin(k*.785+r)*r/1000,r]);
  for(let i=0;i<n;i++){const q=i*12,x=v.getUint16(q,true)/65535,y=v.getUint16(q+2,true)/65535,a=v.getUint8(q+4)/255*Math.PI,bend=v.getInt8(q+5)/127,len=v.getUint8(q+6)/1000,wd=v.getUint8(q+7)/8000,c=[v.getUint8(q+8)/255,v.getUint8(q+9)/255,v.getUint8(q+10)/255];
   let best=9,z=0,gr=false;for(const[dx,dy,r]of ring){const k=at(x+dx/ra,y+dy),e=Math.hypot(px[k]-c[0],px[k+1]-c[1],px[k+2]-c[2])+r*.011;if(e<best&&px[k+3]){best=e;z=Math.abs(px[k+3]);gr=px[k+3]<0}}
   if(!z||gr&&!o.ground||z>far&&o.sky===false||z>far&&best>.36||x<.012||x>.988||y<.012||y>.988||z>far&&((i*.618)%1)*.16>Math.min(x,1-x)+.004)continue;const dx=Math.cos(a)*len/2,dy=Math.sin(a)*len/2;const end=s=>{const k=at(x+s*dx/ra,y+s*dy),w=Math.abs(px[k+3]);return w&&Math.abs(w-z)<z*.05?w:z},lift=1-(o.order??.012)*i/n,z0=end(-1)*lift,z1=end(1)*lift,A=un(x-dx/ra,y-dy,z0),B=un(x+dx/ra,y+dy,z1),d=[0,1,2].map(j=>B[j]-A[j]),L=Math.hypot(...d),p=[0,1,2].map(j=>(A[j]+B[j])/2),m=p.map((t,j)=>P0[j]-t),l=Math.hypot(...m);
   (z>far?sky:near).push({p,d:d.map(t=>t/L),n:m.map(t=>t/l),cv:-bend,L:L*1.08,W:wd*2*tn*z*1.12,c,sway:o.sway&&z<far?o.sway(p):0})}
  const k={fixed:true,maxS:1.5,streak2:o.streak2,loose:0,lift:0,pulse:0,pad:1};this.marks(near,{...k,sway:1,split:o.split||0});this.marks(sky,{...k,flow:o.flow||0,pad:60});U.uTr.value=1;U.uCarve.value=o.carve??.5;return near.length+sky.length}
 curtain(img){const U=this.U,t=new THREE.Texture(img);t.minFilter=THREE.LinearFilter;t.generateMipmaps=false;t.needsUpdate=true;U.uPh.value.set(0,0,0,1);U.uDraw.value=9;const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(new Float32Array([-1,-1,0,3,-1,0,-1,3,0]),3));
  const q=new THREE.Mesh(g,new THREE.ShaderMaterial({glslVersion:THREE.GLSL3,depthTest:false,depthWrite:false,uniforms:{uPic:{value:t},uGo:{value:0},uWall:U.uWall,uSpT:U.uSpT,uDot:{value:this.o.veil},uPass:{value:0}},vertexShader:`out vec2 vN;out vec2 vS;uniform vec4 uSpT;void main(){vN=position.xy;gl_Position=vec4(position.xy,0.,1.);float dx=position.x/projectionMatrix[0][0],dy=(position.y+projectionMatrix[2][1])/projectionMatrix[1][1];vS=vec2(dx/(uSpT.x*uSpT.y),dy/uSpT.x+uSpT.w)*.5+.5;}`,
   fragmentShader:`precision highp float;in vec2 vN,vS;out vec4 o;uniform sampler2D uPic;uniform float uGo,uDot,uPass;uniform vec3 uWall;float h(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
   void main(){vec2 p=gl_FragCoord.xy/uDot;float best=-1.;vec2 c=floor(p);for(int j=-1;j<2;j++)for(int i=-1;i<2;i++){vec2 b=c+vec2(i,j);float a=h(b+7.);vec2 q=p-b-.5-(vec2(h(b),h(b+31.))-.5)*.9;q.x*=.75;float go=(a*.55+n(b*.045)*.65)*.95,r=(1.-smoothstep(go,go+.16,uGo))*.95;if(dot(q,q)<r*r)best=1.;}
    if(best<0.||uGo>=1.2)discard;vec2 e=max(abs(vS-.5)-.5,0.);o=vec4(e.x+e.y>0.?uWall:texture(uPic,vS).rgb,1.);}`}));q.frustumCulled=false;q.renderOrder=1e4;q.layers.set(0);this.scene.add(q);this.veil=q;this.pd=null}
 /* the entrance, t in seconds. First only the original; then its strokes come loose one by one in the original colours; the world grows on beyond the frame;
    the colours settle; and only then time starts to run. Gives back how fast time runs, 0..1 */
 enter(t){if(this.veil){const k=clamp((t-.7)/3.6);this.veil.material.uniforms.uGo.value=k*1.25;this.veil.visible=k<1;return clamp((t-.5)/2)}const U=this.U,s=(a,b)=>{const x=clamp((t-a)/(b-a));return x*x*(3-2*x)},end=6.2;if(t>=end){U.uDraw.value=9;U.uPh.value.x=U.uPh.value.z=0;return 1}
  U.uDraw.value=t<.5?0:Math.min(2.98,.0001+(t-.5)*.42+Math.pow(clamp((t-2.6)/3.4),1.6)*1.7);U.uPh.value.x=1-s(3.6,5.8);U.uPh.value.z=1-s(2.6,4.6);return s(3.4,6)}
 update(cam,dt,px){this.t+=dt;const U=this.U;U.uTime.value=this.t;/* where the visitor is: people who walk wait for him */this.visitor=[cam.position.x,cam.position.z];for(const f of this.anim)f(this.t);if(this.o.glint){const s=this.sun0,a=Math.sin(this.t*.23)*this.o.glint*U.uLive.value,c=Math.cos(a),n=Math.sin(a);U.uSun.value.set(s.x*c-s.z*n,s.y+.12*Math.sin(this.t*.31)*this.o.glint,s.x*n+s.z*c).normalize()}U.uPx.value=px;const p=cam.position;
  if(this.rings){if(Math.abs(px/this.ringPx-1)>.08)this.makeRings();
   for(const[k,r]of this.rings.entries()){let c=0;const S=r.S,max=r.R*2.3,min=k?r.R*.86:0,x0=Math.floor((p.x-max)/S),x1=Math.floor((p.x+max)/S),z0=Math.floor((p.z-max)/S),z1=Math.floor((p.z+max)/S),gy=this.fn(p.x,p.z).h,dy=p.y-gy;
    for(let i=x0;i<=x1;i++)for(let j=z0;j<=z1;j++){const ax=clamp(p.x,i*S,i*S+S)-p.x,az=clamp(p.z,j*S,j*S+S)-p.z,dn=Math.hypot(ax,az),fx=Math.max(Math.abs(i*S-p.x),Math.abs(i*S+S-p.x)),fz=Math.max(Math.abs(j*S-p.z),Math.abs(j*S+S-p.z));if(dn>max)continue;let lo=gy,hi=gy,near=Math.min(dy,1.2);/* land with large differences in height: know the height of every cell, to skip what is out of sight */if(this.f.relief){const e=this.extent(k,i,j,S);lo=e[0];hi=e[1];near=Math.max(0,lo-p.y,p.y-hi);if(Math.hypot(dn,near)>max||Math.hypot(fx,fz,Math.max(Math.abs(p.y-lo),Math.abs(p.y-hi)))<min)continue}else if(Math.hypot(fx,fz,dy)<min)continue;
     const m=this.cell(r,c++),d=Math.max(Math.hypot(dn,near),k?r.R*.86:.3),d0=k?this.dens(r.R):1/(this.f.wmin*this.f.wmin);m.visible=true;m.geometry.instanceCount=Math.min(r.n,Math.ceil(r.n*Math.min(1,this.dens(d)/d0*1.3*(this.f.maxDens||1))));if(this.f.relief)m.geometry.boundingSphere.radius=.8+(hi-lo)/2/S;m.matrix.set(S,0,0,i*S,0,S,0,(lo+hi)/2,0,0,S,j*S,0,0,0,1);m.matrixWorldNeedsUpdate=true}
    for(;c<r.pool.length;c++)r.pool[c].visible=false}}
  const at=this.at_||(this.at_=new THREE.Vector3());for(const b of this.batches){at.copy(b.s.center);if(!b.o.matrixAutoUpdate)at.applyMatrix4(b.o.matrix);/* things that travel are where they are now, not where they were made */const d=Math.max(.3,at.distanceTo(p)-b.s.radius),s=clamp(px*d/b.w*.8,1,b.maxS);b.o.geometry.instanceCount=Math.min(b.n,Math.ceil(b.n*1.35/(s*s)))}}
 reflect(cam){const R=this.R;if(!this.rt){this.rt=new THREE.WebGLRenderTarget(512,320);this.rc=new THREE.PerspectiveCamera();this.rc.matrixAutoUpdate=false;this.rc.matrixWorldAutoUpdate=false;this.rc.layers.set(1);this.fieldMat.uniforms.uRefl.value=this.rt.texture}
  const m=new THREE.Matrix4().makeScale(1,-1,1);cam.updateMatrixWorld();this.rc.projectionMatrix.copy(cam.projectionMatrix);this.rc.projectionMatrixInverse.copy(cam.projectionMatrixInverse);this.rc.matrixWorldInverse.copy(cam.matrixWorldInverse).multiply(m);this.rc.matrixWorld.copy(m).multiply(cam.matrixWorld);
  this.fieldMat.uniforms.uRefl.value=null;this.U.uClip.value=1;R.setRenderTarget(this.rt);R.clear();R.render(this.scene,this.rc);R.setRenderTarget(null);this.U.uClip.value=0;this.fieldMat.uniforms.uRefl.value=this.rt.texture}
 render(cam){if(this.f&&this.f.water&&this.f.mirror!==false)this.reflect(cam);if(this.o.soft)this.breathe(cam);else this.R.render(this.scene,cam)}
 /* the last layer: edges as soft as a brush leaves them, and what Seurat called irradiation: next to something dark the surroundings grow lighter, next to something light darker. o.soft: [edge in points, how soft, how much irradiation, how wide] */
 breathe(cam){const R=this.R,s=R.getDrawingBufferSize(this.sz||(this.sz=new THREE.Vector2()));if(!this.air){this.air=new THREE.WebGLRenderTarget(s.x,s.y,{samples:4,generateMipmaps:true,minFilter:THREE.LinearMipmapLinearFilter,magFilter:THREE.LinearFilter});const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(new Float32Array([-1,-1,0,3,-1,0,-1,3,0]),3));
   const q=new THREE.Mesh(g,new THREE.ShaderMaterial({glslVersion:THREE.GLSL3,depthTest:false,depthWrite:false,uniforms:{uIm:{value:this.air.texture},uS:{value:new THREE.Vector4()},uO:{value:new THREE.Vector4(...this.o.soft)},uW:{value:this.o.weave||0}},vertexShader:'out vec2 v;void main(){v=position.xy*.5+.5;gl_Position=vec4(position.xy,0.,1.);}',
    fragmentShader:`precision highp float;in vec2 v;out vec4 o;uniform sampler2D uIm;uniform float uW;uniform vec4 uS,uO;float h(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
    void main(){vec3 c=texture(uIm,v).rgb,b=c;vec2 r=uS.zw*uO.x*uS.y;float a0=h(gl_FragCoord.xy)*.9;for(int i=0;i<8;i++){float a=float(i)*.7854+a0;b+=textureLod(uIm,v+vec2(cos(a),sin(a))*r*(i%2==0?1.:.55),0.).rgb;}b/=9.;vec3 s=mix(c,b,uO.y);
     float l=log2(max(1.,uS.x*uO.w));vec3 w=vec3(0.);vec2 e=uS.zw*exp2(l)*.6;for(int i=0;i<4;i++)w+=textureLod(uIm,v+vec2(i%2==0?-1.:1.,i<2?-1.:1.)*e,l).rgb*.25;s+=clamp(s-w,-.28,.28)*uO.z;/* the weave of the canvas, hardly there */vec2 g=gl_FragCoord.xy/max(1.,uS.y*1.1);float wv=(h(floor(vec2(g.x*.5,g.y*.11)))+h(floor(vec2(g.x*.12+40.,g.y*.5)))-1.)*.5+(h(floor(g*.8)+9.)-.5)*.6;s*=1.+wv*uW;o=vec4(clamp(s,0.,1.),1.);}`}));q.frustumCulled=false;this.airS=new THREE.Scene();this.airS.add(q);this.airQ=q;this.airC=new THREE.Camera()}
  if(this.air.width!==s.x||this.air.height!==s.y)this.air.setSize(s.x,s.y);this.airQ.material.uniforms.uS.value.set(s.y,s.y/1080,1/s.x,1/s.y);const v=this.veil;if(v)v.parent!==this.airS&&this.airS.add(v);R.setRenderTarget(this.air);R.clear();R.render(this.scene,cam);R.setRenderTarget(null);if(v){v.onBeforeRender=()=>{}}this.airC.projectionMatrix.copy(cam.projectionMatrix);R.render(this.airS,this.airC)}
 dispose(){this.scene.traverse(o=>{o.geometry&&o.geometry.dispose();o.material&&o.material.dispose()});this.rt&&this.rt.dispose();this.air&&this.air.dispose();this.pd&&this.pd.dispose();this.U.uPhoto.value&&this.U.uPhoto.value.dispose()}
}
