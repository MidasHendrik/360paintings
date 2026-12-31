// Edvard Munch, The Scream (1893). Metres. The road is at height 0, the fjord five metres lower; the painter stands on the road and looks towards -z, his eye at 1.75.
// Sky, water and land are his own paint, thrown onto real ground from his spot, and it flows along his own strokes. Outside the frame the same bands run on, all the way round.
import{RNG,V,noise,mix,smooth,clamp,hex,cap,ell,box,shape,mesh}from'../util.js';
import{World,THREE}from'../engine.js';import{load}from'../stage.js';import*as S from'../street.js';import{figure}from'./munch_figure.js';
export const F=1900,W=1200,H=1528,HZ=498,E=1.75,SEA=-5,FOV=2*Math.atan(H/2/F)*180/Math.PI,SHIFT=1-2*HZ/H;
const O=globalThis.__opt||{},SUN=V.norm([-.25,.38,-.9]),PI=Math.PI;
export const P=(x,y,d)=>[(x-600)/F*d,E-(y-HZ)/F*d,-d],px=p=>[600+p[0]/-p[2]*F,HZ+(E-p[1])/-p[2]*F,-p[2]];
// ---- the road: s along the railing (away from the painter), t to the left of it
const U=[-.360,-.933],N=[-.933,.360],Q0=1.099,WIDE=4.7,S0=-15,S1=66,BAY=s=>s>9.9&&s<12.4?-.42:0;
const at=(s,t,y=0)=>[Q0+U[0]*s+N[0]*t,y,U[1]*s+N[1]*t],st=(x,z)=>{const a=x-Q0;return[a*U[0]+z*U[1],a*N[0]+z*N[1]]};
const deck=(x,z)=>{const[s,t]=st(x,z);return s>S0&&s<S1&&t>BAY(s)-.05&&t<WIDE+.05};
// ---- the land: known points in the picture (x, y, distance), and known heights elsewhere
const HT=[[450,880,20],[300,740,34],[200,690,47],[400,700,46],[400,672,60],[560,662,64],[620,800,24],[700,700,40],[640,640,80],[800,900,11],[900,1000,8],[1000,1100,7],[1100,1250,5.6],[1000,900,11],[1080,700,28],[900,720,32],[800,720,34],[1100,640,56],[900,640,70],[1050,600,95]].map(q=>{const p=P(...q);return[p[0],p[2],p[1]]}).concat([
 [2.2,-1.2,-.55],[1,-4.5,-.7],[-.6,-9,-1],[-3,-16,-1.8],[-9,-30,-3],[-16,-50,-4.2],[-22,-66,-5.4],[-6,-1,-.9],[-10,-3,-1.9],[-17,-2,-3.3],[-24,-4,-4.4],[-31,-6,-5.8],[-13,-18,-2.8],[-24,-20,-4.5],[-33,-24,-6],[-30,-44,-4.7],[-42,-50,-6],[-9,12,-.7],[-20,14,-2.6],[-30,17,-4.6],[-39,20,-6.2],[-8,30,-.3],[-24,38,-2.4],[-38,42,-4.7],[-50,46,-6.6],
 [6.5,13.5,-.06],[10,22.5,0],[1.6,15,-.06],[5,24,0],[13,32,.1],[8,35,.05],[17,42,.3],[9,6,-.35],[6,2,-.5],[14,4,-.1],[20,0,.3],[10,10,-.15],[16,24,.3],[26,22,1.5],[40,10,2.7],[45,-20,1.6],[30,-12,0],[34,-40,-1.2],[60,-50,1],[0,46,.1],[22,52,1.2],[60,40,7],[72,0,7],[0,72,2],[-30,72,-1.6],[14,-20,-1.1],[20,-8,-.2]]);
const RB=(()=>{const n=HT.length,M=n+3,A=[],K=r=>r<1e-6?0:r*r*Math.log(r);for(let i=0;i<n;i++)A.push([...HT.map((q,j)=>K(Math.hypot(HT[i][0]-q[0],HT[i][1]-q[1])/30)+(i===j?.004:0)),1,HT[i][0]/30,HT[i][1]/30,HT[i][2]]);for(let k=0;k<3;k++)A.push([...HT.map(q=>k?q[k-1]/30:1),0,0,0,0]);
 for(let i=0;i<M;i++){let p=i;for(let j=i;j<M;j++)if(Math.abs(A[j][i])>Math.abs(A[p][i]))p=j;[A[i],A[p]]=[A[p],A[i]];for(let j=0;j<M;j++)if(j!==i){const f=A[j][i]/A[i][i];if(f)for(let k=i;k<=M;k++)A[j][k]-=f*A[i][k]}}const c=A.map((r,i)=>r[M]/r[i]);return(x,z)=>{let s=c[n]+c[n+1]*x/30+c[n+2]*z/30;for(let i=0;i<n;i++)s+=c[i]*K(Math.hypot(x-HT[i][0],z-HT[i][1])/30);return s}})();
const landRaw=(x,z)=>{const r=Math.hypot(x,z),a=Math.atan2(x,-z)*57.3,k=smooth(62,100,r);let far=a>4?mix(-4.4,1+5*smooth(30,80,a),smooth(4,26,a))+r*.012*smooth(10,50,a):a<-150?mix(1,-7,smooth(180,150,-a)*0+smooth(-168,-150,a)):-8;if(a<=-168)far=2+r*.01;let h=k<1?RB(x,z)*(1-k)+far*k:far;{const q=Math.hypot(x+30,z+69)+1.6*noise(x*.13,z*.13);h=Math.max(h,.1-.95*Math.max(0,q-8.5))}const[s,t]=st(x,z);if(s>S0-1&&s<S1&&t>-.7&&t<WIDE+.3)h=Math.min(h,-.12);return h};
let G=null;const land=(x,z)=>{if(!G||Math.abs(x)>=89||Math.abs(z)>=89)return landRaw(x,z);const u=(x+90),v=(z+90),i=Math.floor(u),j=Math.floor(v),a=u-i,b=v-j,k=j*181+i;return(G[k]*(1-a)+G[k+1]*a)*(1-b)+(G[k+181]*(1-a)+G[k+182]*a)*b};
const ground=(x,z)=>deck(x,z)?0:land(x,z);

// ---- his paint as a material. kind 0 sky and far hills, 1 water, 2 land
const FLOW=/*glsl*/`precision highp float;precision highp sampler2D;
uniform sampler2D uRing,uRingD;
uniform sampler2D uPlate,uDirs,uBlue,uBrown;uniform float uTime,uLive,uScr,uPass,uKind;uniform vec3 uWall,uMoon;uniform vec4 uPh;uniform float uDraw;uniform sampler2D uPhoto;
const vec2 SZ=vec2(1200.,1528.);
float h2(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y);}
float fold(float x,float a,float b){float w=b-a,t=mod(x-a,2.*w);return a+(t>w?2.*w-t:t);}
vec4 pl(vec2 q,vec2 dx,vec2 dy){if(uKind<.5)return textureGrad(uRing,vec2(q.x/5150.,1.-q.y/512.),dx*vec2(.233,2.984),dy*vec2(.233,2.984));return textureGrad(uPlate,vec2(q.x,SZ.y-q.y)/SZ,dx,dy);}
// the scream: a wave that leaves the head of the figure and runs through every line of the landscape
float wave(float r){return sin(r*.026-uTime*1.9)*exp(-r*.0007);}
// two copies of the paint, half a turn apart, each moving along the strokes; one takes over from the other stroke by stroke
vec4 flow(vec2 q,vec2 dx,vec2 dy,float far){vec3 f=uKind<.5?texture(uRingD,vec2(q.x/5150.,1.-q.y/512.)).rgb:texture(uDirs,vec2(q.x,SZ.y-q.y)/SZ).rgb;vec2 v=(f.rg*2.-1.);float am=f.b*(.35+.65*uLive)*step(.01,uLive);
 float r=length((q-vec2(628.,870.))*vec2(1.,1.15));vec2 nn=vec2(-v.y,v.x);q+=nn*wave(r)*uScr*(3.+4.*smoothstep(0.,500.,r))*uLive;
 float n=vn(q*vec2(.016,.06)),t=uTime*.125*(.5+.5*uLive)+n*.7,A=92.*far;float p0=fract(t),p1=fract(t+.5);vec4 a=pl(q-v*A*(p0-.5),dx,dy),b=pl(q-v*A*(p1-.5),dx,dy);float w=abs(p0*2.-1.),lum=dot(a.rgb-b.rgb,vec3(.33))*1.4;
 vec4 c=mix(a,b,smoothstep(.38,.62,w+(vn(q*vec2(.12,.5))-.5)*.3-lum*.4));return mix(pl(q,dx,dy),c,smoothstep(0.,.1,am));}
// away from the sunset the same paint cools down to the blues of his shore
vec3 dusk(vec3 c,float k){float l=dot(c,vec3(.36,.5,.14));vec3 d=l<.22?mix(vec3(.045,.085,.10),vec3(.12,.21,.25),l/.22):l<.5?mix(vec3(.12,.21,.25),vec3(.33,.45,.47),(l-.22)/.28):mix(vec3(.33,.45,.47),vec3(.74,.72,.54),(l-.5)/.4);return mix(c,d,k);}
`;
const VS=`in vec2 aT;in vec3 aM;uniform float uKind,uTime,uLive;out vec3 vP,vD,vM;out vec2 vT;void main(){vec4 p=vec4(position,1.);if(uKind<.5)p.xyz+=vec3(cameraPosition.x,0.,cameraPosition.z);vP=p.xyz;vT=aT;vM=aM;gl_Position=projectionMatrix*viewMatrix*p;}`;
const FS=FLOW+/*glsl*/`in vec3 vP,vM;in vec2 vT;out vec4 o;uniform vec3 uCam0;
void main(){vec3 r=uKind<.5?vP-vec3(cameraPosition.x,0.,cameraPosition.z):vP;r-=vec3(0.,${E},0.);float L=length(r.xz),az=atan(r.x,-r.z),d=max(-r.z,.02);
 vec2 q;float e0=-.3055,e1=.2745,out_=0.;
 bool inF=az>e0&&az<e1&&r.z<0.;
 if(inF)q=vec2(600.+r.x/d*${F}.,${HZ}.-r.y/d*${F}.);
 else{float s=az<e0?-1.:1.,a0=az<e0?e0:e1,da=abs(az-a0);out_=da;float X=600.+tan(a0)*${F}.+s*da*(uKind<.5?mix(1900.,760.,smoothstep(0.,.5,da)):1500.);q=vec2(X,${HZ}.-r.y/L/cos(a0)*${F}.);}
 vec2 q0=q;float k=0.,back=0.;vec4 c;
 float ang=abs(az+.22);back=smoothstep(1.05,2.35,ang+.35*(vn(vec2(az*3.,q.y*.012))-.5));
 if(uKind<1.5){
  if(uKind<.5){// sky: the waves of the bands differ in every direction, and above the frame they grow wider towards the top
   if(!inF)q.x=1136.+(az>0.?az-e1:az+6.28318-e1)/(6.28318-e1+e0)*4015.;
   float w=smoothstep(0.,.4,out_),lift=sin(az*3.+.4)*12.*w*smoothstep(400.,240.,q.y),el=atan(r.y,L);if(q.y<0.){float t=(el-.257)*820.;lift+=sin(az*2.-t*.004)*min(t,120.)*.32;q.y=-t;}
   q.y+=lift;q.x+=q.y<0.?sin(q.y*.006)*160.*smoothstep(0.,200.,-q.y):0.;q.y=q.y<0.?fold(-q.y,6.,372.):min(q.y,498.);
  }else{q.x+=out_>0.?26.*sin(q.y*.03+az*2.)*smoothstep(0.,.15,out_):0.;q.x=q.x<150.?fold(q.x,150.,540.):fold(q.x,150.,540.);if(inF)q=q0;float y=q.y;q.y=y>640.?mix(640.,fold(640.+log2(max(1.,(y-640.)/60.+1.))*70.,575.,650.),1.):y;if(inF&&q0.y<760.)q=q0;}
  vec2 dx=dFdx(q0)/SZ,dy=dFdy(q0)/SZ;if(length(dx)>.2)dx*=0.;if(length(dy)>.2)dy*=0.;dx=clamp(dx,-.02,.02);dy=clamp(dy,-.02,.02);
  c=flow(q,dx,dy,1.);c.rgb=dusk(c.rgb,back*.94);
  // the moon and its pillar in the water, as in his other pictures of this shore
  float ma=az-uMoon.x;ma-=step(3.14159,ma)*6.28318;ma+=step(ma,-3.14159)*6.28318;
  if(uKind<.5){float el=atan(r.y,L),dm=length(vec2(ma,el-uMoon.y));float m=smoothstep(.037,.033,dm+.003*vn(vec2(ma*160.,el*300.)));c.rgb=mix(c.rgb,vec3(.55,.60,.52),.5*exp(-dm*dm*90.)*step(.5,back)*(.6+.4*vn(vec2(el*90.,ma*20.))));c.rgb=mix(c.rgb,vec3(.86,.80,.55)*(.92+.12*vn(vec2(ma*90.,el*240.))),m);}
  else{float y=log2(max(1.,L)),wd=.021+.012*sin(y*17.-uTime*.7*uLive)+.010*vn(vec2(y*9.-uTime*.5*uLive,3.)),m=smoothstep(wd+.007,wd-.004,abs(ma+.006*sin(y*31.+uTime*1.1*uLive)))*step(.34,vn(vec2(ma*50.,y*34.-uTime*.6*uLive))+.25);c.rgb=mix(c.rgb,vec3(.80,.74,.48)*(.85+.25*vn(vec2(ma*200.,y*60.))),m*.92);}
 }else{// land: his paint where he painted it, elsewhere bands of the same colours in rings round the hill
  float edge=smoothstep(0.,26.,min(q.x,1131.-q.x)+(vn(q*vec2(.03,.012))-.5)*50.)*smoothstep(1520.,1480.,q.y);
  vec4 cF=vec4(0.);float far_=0.;if(!inF)edge=0.;float az2=az<-1.75?az+6.28318:az;if(az2>e1-.06){far_=(1.-smoothstep(3.5,4.1,az2))*smoothstep(26.,64.,L+16.*(vn(vT*vec2(5.,30.))-.5));vec2 qf=vec2(fold(az2*860.+30.*sin(log(L)*6.+az2*3.)+300.,845.,1112.),mix(692.,506.,smoothstep(3.3,6.1,log(L)))+16.*sin(az2*5.+1.));vec2 fx=dFdx(qf)/SZ,fy=dFdy(qf)/SZ;cF=flow(qf,clamp(fx,-.02,.02),clamp(fy,-.02,.02),.8);}
  vec2 dx=dFdx(q0)/SZ,dy=dFdy(q0)/SZ;dx=clamp(dx,-.03,.03);dy=clamp(dy,-.03,.03);c=vec4(0.);if(edge>0.)c=flow(clamp(q,vec2(2.),vec2(1134.,1526.)),dx,dy,.8);
  float rr=length(vP-vec3(.05,1.4,-1.9));vec2 t=vT;t.y+=sin(rr*1.1-uTime*1.9)*exp(-rr*.035)*uScr*.012*uLive;float n=vn(t*vec2(3.,40.)),ph=uTime*.05*uLive+n*.8,p0=fract(ph),p1=fract(ph+.5),w=smoothstep(.36,.64,abs(p0*2.-1.)+(vn(t*vec2(30.,260.))-.5)*.35);vec2 gx=dFdx(vT),gy=dFdy(vT);gx*=1.7;gy*=1.7;if(length(gx)>.6)gx*=0.;if(length(gy)>.6)gy*=0.;
  vec2 ta=t-vec2((p0-.5)*.11,0.),tb=t-vec2((p1-.5)*.11,0.);vec3 bl=mix(textureGrad(uBlue,ta,gx,gy).rgb,textureGrad(uBlue,tb,gx,gy).rgb,w),br=mix(textureGrad(uBrown,ta,gx,gy).rgb,textureGrad(uBrown,tb,gx,gy).rgb,w);
  float bm=smoothstep(.40,.60,vM.x+(vn(t*vec2(7.,46.))-.5)*.5);float away=smoothstep(.15,1.6,distance(cameraPosition,vec3(0.,1.75,0.))),sh=mix(vM.y,1.,.42*away);/* from his spot the ground under the railing is as dark as he painted it; closer by the eye gets used to it */vec3 g=mix(bl,br,bm)*sh;g=dusk(g,.5*smoothstep(1.7,2.7,ang)*(1.-bm*.6));g=mix(g,dusk(cF.rgb,.4*smoothstep(1.7,2.7,ang)),far_);if(inF&&q0.x<575.&&q0.y<662.&&q0.y>470.)c.a=0.;else if(inF){/* where a person or the railing stood in the picture: the tone of the paint around it, with the strokes of the ground. No stain in the shape of a figure */vec3 mean=mix(vec3(.155,.205,.225),vec3(.40,.37,.29),bm);g=mix(g,c.rgb*clamp(g/(mean*sh),.5,1.7)*sh,edge*(1.-c.a)*.92*smoothstep(3.,8.,L));}c.rgb=mix(g,c.rgb*mix(1.,sh,away),edge*c.a);
 }
 vec2 s=vec2(q0.x,1528.-q0.y)/SZ;if(uPass>.5){o=vec4(c.rgb,inF?d:-1.);return;}
 float e=inF?length(max(abs(s-.5)-.5,0.)):min(1.4,length(vec2(out_*1.5,max(0.,max(s.y-1.,-s.y)))));if(e<=0.&&uPh.z>0.)c.rgb=mix(c.rgb,texture(uPhoto,s).rgb,uPh.z);
 if(uDraw<3.&&e>0.)c.rgb=mix(uWall,c.rgb,smoothstep(.1,.35,uDraw-1.2*min(e,1.4)+.3*(vn(s*vec2(26.,9.))-.5)));o=vec4(c.rgb,1.);}`;

export default async function(R,step){
 await step(.02);const[plate,dirs,dk,rl,ld,ring,ringd]=await Promise.all(['munch_plate.webp','munch_flow.png','munch_deck.webp','munch_rail.webp','munch_land.webp','munch_ring.webp','munch_ringdir.png'].map(load)),pic=new Image();pic.src=typeof IMAGES!=='undefined'?IMAGES.munch:'/paintings/munch.jpg';await pic.decode();
 const cv=(im,y=0,h=im.height)=>{const c=document.createElement('canvas');c.width=im.width;c.height=h;const x=c.getContext('2d',{willReadFrequently:true});x.drawImage(im,0,-y);return c},D=cv(pic).getContext('2d').getImageData(0,0,W,H).data,see=(x,y)=>{const i=clamp(Math.round(x),0,W-1),j=clamp(Math.round(y),0,H-1),k=(j*W+i)*4;return[D[k]/255,D[k+1]/255,D[k+2]/255]},lum=c=>c[0]*.36+c[1]*.5+c[2]*.14;
 const tex=(c,rep,mip=true)=>{const t=new THREE.Texture(c);t.wrapS=rep?THREE.RepeatWrapping:THREE.ClampToEdgeWrapping;t.wrapT=rep===true?THREE.RepeatWrapping:THREE.ClampToEdgeWrapping;t.minFilter=mip?THREE.LinearMipmapLinearFilter:THREE.LinearFilter;t.generateMipmaps=mip;t.anisotropy=8;t.needsUpdate=true;return t};
 const w=new World(R,{brush:'stroke',sun:SUN,relief:.5,streak:.16,gloss:.02,streak2:.03,pulse:.4,gust:.5,cloud:0,haze:0,shift:SHIFT,grain:.6}),rnd=RNG(1893);
 const scr={value:.45},MU={...w.U,uRing:{value:tex(ring,1)},uRingD:{value:tex(ringd,1,false)},uPlate:{value:tex(plate)},uDirs:{value:tex(dirs,false,false)},uBlue:{value:tex(cv(ld,0,1024),true)},uBrown:{value:tex(cv(ld,1024,1024),true)},uScr:scr,uMoon:{value:new THREE.Vector3(-2.05,.145,0)}};
 const paint=(kind,pos,idx,aT,aM,o={})=>{const g=new THREE.BufferGeometry(),A=(k,a,n)=>g.setAttribute(k,new THREE.BufferAttribute(new Float32Array(a),n)),n=pos.length/3;A('position',pos,3);A('aT',aT||new Float32Array(n*2),2);A('aM',aM||new Float32Array(n*3),3);g.setIndex(idx);const m=new THREE.Mesh(g,new THREE.ShaderMaterial({glslVersion:THREE.GLSL3,side:THREE.DoubleSide,vertexShader:VS,fragmentShader:FS,uniforms:{...MU,uKind:{value:kind}}}));m.frustumCulled=false;m.renderOrder=o.order||0;m.layers.enable(1);w.scene.add(m);return m};
 await step(.08);
 // ---- sky, water, land
 {const pos=[],idx=[],n=96,m=40;for(let j=0;j<=m;j++)for(let i=0;i<=n;i++){const a=i/n*2*PI-PI,e=mix(-.05,PI/2,Math.pow(j/m,1.4)),r=5000;pos.push(Math.sin(a)*Math.cos(e)*r,E+Math.sin(e)*r,-Math.cos(a)*Math.cos(e)*r);if(i<n&&j<m){const k=j*(n+1)+i;idx.push(k,k+1,k+n+1,k+1,k+n+2,k+n+1)}}paint(0,pos,idx,null,null,{order:-5})}
 {const pos=[],idx=[],n=120,rs=[8,20,35,50,70,100,150,230,400,800,1800,4800];rs.forEach((r,j)=>{for(let i=0;i<=n;i++){const a=i/n*2*PI-PI;pos.push(Math.sin(a)*r,SEA,-Math.cos(a)*r);if(i<n&&j<rs.length-1){const k=j*(n+1)+i;idx.push(k,k+1,k+n+1,k+1,k+n+2,k+n+1)}}});paint(1,pos,idx,null,null,{order:-3})}
 G=new Float32Array(181*181);for(let j=0;j<=180;j++)for(let i=0;i<=180;i++)G[j*181+i]=landRaw(i-90,j-90);await step(.16);
 const brown=(x,z)=>{const r=Math.hypot(x,z),a=Math.atan2(x,-z)*57.3,q=px([x,0,z]);let b=smooth(6,15,a)*smooth(48,26,r);if(a>40||a<-168)b=.62*smooth(75,35,r)+.35*noise(x*.05,z*.05,2);if(a<-120)b=mix(b,.5+.5*noise(x*.06,z*.06),smooth(30,16,r));const[s,t]=st(x,z);if(s<S0+2&&s>-60)b=Math.max(b,smooth(5.5,3.2,Math.abs(t-2.35))*1.1);if(land(x,z)<SEA+.75)b=Math.max(b,.75);if(s>S0&&s<S1&&t>-2.2&&t<WIDE+2)b=Math.max(b,.62);return b};
 {const pos=[],idx=[],aT=[],aM=[],ax=[];for(let v=-420;v<=420;){ax.push(v);const a=Math.abs(v);v+=a<34?.9:a<80?2:a<160?8:26}const n=ax.length,C=[62,-25];
  for(let j=0;j<n;j++)for(let i=0;i<n;i++){const x=ax[i],z=ax[j],h=Math.abs(x)<89&&Math.abs(z)<89?land(x,z):landRaw(x,z),dx=x-C[0],dz=z-C[1],r=Math.hypot(dx,dz)+3.2*noise(x*.05,z*.05,7)+1.1*noise(x*.16,z*.16,3);pos.push(x,h,z);aT.push(Math.atan2(dz,-dx)*62/10,r/10);const[s,t]=st(x,z),sh=s>S0&&s<S1?1-Math.max(.66*smooth(2.8,.1,Math.max(-t-.2,t-WIDE))*smooth(-.25,-1.2,h),t<0?.72*smooth(6.2,.5,-t+.9*noise(x*.3,z*.3))*smooth(-6,1,s)*smooth(22,9,s):0):1;aM.push(brown(x,z),sh,0);
   if(i<n-1&&j<n-1){const k=j*n+i;if(Math.max(h,landRaw(ax[i+1],ax[j+1]),landRaw(ax[i+1],z),landRaw(x,ax[j+1]))>SEA-1.2)idx.push(k,k+n,k+1,k+1,k+n,k+n+1)}}paint(2,pos,idx,aT,aM)}
 await step(.24);
 // ---- the bridge: boards in his own paint, flattened out
 {const p=[],uv=[],nr=[],idx=[],LS=5.25,quad=(s0,s1,t0,t1,y,v0,v1,off)=>{const n=Math.ceil((s1-s0)/1.2);for(let i=0;i<=n;i++){const s=mix(s0,s1,i/n);for(const[t,v]of[[t0,v0],[t1,v1]]){p.push(...at(s,t,y));nr.push(0,1,0);uv.push((s-3.35+off)/LS,1-v)}if(i<n){const k=p.length/3-2;idx.push(k,k+1,k+2,k+1,k+3,k+2)}}};
  quad(S0,S1,0,.86,0,0,1,0);let t=.86,i=0;while(t<WIDE){const a=true,v0=.34+.1*rnd(),v=[v0,Math.min(.99,v0+.56)],b=Math.min(WIDE+.02,t+.52);quad(S0,S1,t,b,0,a?v[0]:v[1],a?v[1]:v[0],i?rnd()*9:0);t=b;i++}quad(9.9,12.4,-.42,0,0,.9,.55,3);
  w.paper({pos:p,nor:nr,uv,idx},dk,{amb:1,dir:0,rep:2})}
 const DRK=[.075,.085,.08],geo0=new S.Geo(),GU=new S.Geo();const bar=(a,b,hw,hh,c,geo_)=>{const geo=geo_||geo0;const d=V.norm(V.sub(b,a)),n=V.norm([-d[2],0,d[0]]),u=V.cross(n,d),C=[[-1,-1],[1,-1],[1,1],[-1,1]].map(([i,j])=>e=>V.add(V.add(e,n,i*hw),u,j*hh));for(let i=0;i<4;i++){const f=C[i],g=C[(i+1)%4];geo.quad([f(a),g(a),g(b),f(b)],c,{n:V.norm(V.sub(V.mix(f(a),g(b),.5),V.mix(a,b,.5)))})}geo.quad(C.map(f=>f(a)),c,{n:d.map(v=>-v)});geo.quad(C.map(f=>f(b)),c,{n:d})};
 {// railings. Every beam shows the strip of paint that he gave it, on both sides
  const M0=()=>({pos:[],uv:[],nor:[],col:[],idx:[]}),A=M0(),B=M0(),shown=(a,b)=>{const p=px(a),q=px(b);return[p,q].every(v=>v[2]>1&&v[0]>112&&v[0]<1140&&v[1]<1522&&(v[0]<(v[1]<985?526:466)||v[0]>742))};
  const beam=(s0,s1,t,h0,h1,wd,ty,k,dim=1)=>{const n=Math.max(1,Math.ceil((s1-s0)/(ty&&s0<9?.07:.6))),W4=[[t+wd,h0,t+wd,h1,1,0,[N[0],0,N[1]],1],[t+wd,h1,t,h1,0,.35,[0,1,0],1.08],[t,h1,t,h0,.1,1,[-N[0],0,-N[1]],.8],[t,h0,t+wd,h0,.8,1,[0,-1,0],.36]];W4.forEach(([ta,ya,tb,yb,va,vb,nn,l],f)=>{for(let i=0;i<n;i++){const sa=mix(s0,s1,i/n),sb=mix(s0,s1,(i+1)/n),q=[at(sa,ta,ya),at(sb,ta,ya),at(sb,tb,yb),at(sa,tb,yb)],pic_=ty&&f<2&&sa>1.6&&sb<8.6&&shown(q[0],q[2])&&shown(q[1],q[3]),T=pic_?A:B,o=T.pos.length/3;q.forEach((v,j)=>{T.pos.push(...v);T.nor.push(...nn);if(pic_){const c=px(v);T.uv.push(c[0]/W,1-c[1]/H)}else T.uv.push((j===1||j===2?sb:sa)/2.6+k*.37+(ty?0:.21),1-(k>=1?.5:0)-(.02+.46*(j<2?va:vb)));const m=l*dim*(pic_?1:f===1?.78:.9);T.col.push(m,m,m)});T.idx.push(o,o+1,o+2,o,o+2,o+3)}})};
  const posts=(s0,s1,t,out)=>{const n=Math.max(1,Math.round((s1-s0)/2.75));for(let i=0;i<=n;i++){const s=s0+(s1-s0)*i/n;post(s,t,out)}},post=(s,t)=>bar(at(s,t-.06,-.5),at(s,t-.06,.985),.05,.05,'#33302a');
  const run=(s0,s1,t,dim)=>{const ty=t<1;if(ty&&s0<9&&s1>13){run(s0,9.9,t,dim);run(12.4,s1,t,dim);return}beam(s0,s1,t-.065,.972,1.03,.065,ty,0,dim);beam(s0,s1,t-.05,.752,.783,.05,ty,1,dim);beam(s0,s1,t-.05,.45,.495,.05,ty,1.4,dim)};
  run(S0,S1,0,1);run(S0,S1,WIDE,1);
  for(const s of[1.88,4.12,7.05,9.9,12.4])post(s,-.02);for(let s=-.9;s>S0;s-=2.75)post(s,-.05);for(let s=15.4;s<S1;s+=2.9)post(s,-.05);for(let s=S0+.2;s<S1;s+=2.8)post(s,WIDE+.08);
  w.paper(A,pic,{amb:1,dir:0});w.paper(B,rl,{amb:1,dir:0,rep:1});
  // what carries the road
  for(let s=S0+1;s<S1;s+=2.9)for(const t of[.25,WIDE/2,WIDE-.25])bar(at(s,t,-.12),at(s,t,Math.min(-.5,land(at(s,t)[0],at(s,t)[2])-.3)),.09,.09,'#1d1f1b',GU);for(const t of[.6,WIDE/2,WIDE-.5])bar(at(S0,t,-.13),at(S1,t,-.13),.07,.11,'#231f19',GU);for(const t of[.05,WIDE-.03])for(let s=S0;s<S1;s+=3)bar(at(s,t,-.105),at(s+3,t,-.105),.05,.095,'#4a3c2a')}
 await step(.3);
 // ---- loose strokes on bodies
 const L3=[0,1,2],MIX=(a,b,t)=>L3.map(i=>a[i]+(b[i]-a[i])*t),NIGHT=[.055,.085,.092],GLOW=[.86,.36,.12];
 const tone=(c,n,p)=>{const l=V.dot(n,SUN),t=clamp(.52+.5*l);let q=MIX(MIX(c.map(v=>v*.42),NIGHT,.42),c.map(v=>v*1.06),smooth(.12,.95,t));if(l>.35)q=MIX(q,GLOW,.24*smooth(.35,1,l));return q};
 const dry=(W_,l0,l1)=>{const c=document.createElement('canvas');c.width=W_;c.height=512;const x=c.getContext('2d');x.fillStyle='rgb(222,222,222)';x.fillRect(0,0,512,512);const q=RNG(5);for(let i=0;i<2600;i++){const l=Math.floor(l0+(l1-l0)*q()),h=40+190*q(),a=q()*512,b=q()*512,w_=.6+2.6*q()*q();x.strokeStyle=`rgba(${l},${l},${l},${.25+.5*q()})`;x.lineWidth=w_;for(const X of[-512,0])for(const Y of[-512,0]){x.beginPath();x.moveTo(a+X,b+Y);x.quadraticCurveTo(a+X+6*(q()-.5),b+Y+h/2,a+X+5*(q()-.5),b+Y+h);x.stroke()}}return c},DRY=dry(512,178,255),DRY2=dry(500,206,238);
 // a body of paint: colours per point, dry strokes along its height, his dark line where it turns away
 const skin=(pos,nor,col,idx,o={})=>{const n=pos.length/3,uv=new Float32Array(n*2),cx=o.cx||0,cz=o.cz||0,k=o.k||1.6;for(let i=0;i<n;i++){uv[i*2]=Math.abs(Math.atan2(pos[i*3]-cx,pos[i*3+2]-cz))*(o.kr||.35)+.13*pos[i*3+1];uv[i*2+1]=pos[i*3+1]*k}const c=new Float32Array(n*3);for(let i=0;i<n*3;i++)c[i]=Math.min(1.6,col[i]*1.13);return w.paper({pos:pos instanceof Float32Array?pos:new Float32Array(pos),nor:new Float32Array(nor),uv,col:c,idx},o.fine?DRY2:DRY,{amb:1,dir:0,rep:1,rim:o.rim??.8,rimCol:o.rc||[.055,.07,.07],bump:0})};
 const body=(g,at_=[0,0,0],yaw=0,o={})=>{const q=new S.Geo().merge(g,{at:at_,yaw,s:o.s||1}),n=q.k.length,col=new Float32Array(n*3),tn=o.tone||tone;for(let j=0;j<n;j++){const m=q.n.slice(j*3,j*3+3),p=q.p.slice(j*3,j*3+3),f=1+.22*noise(p[0]*5+3,p[1]*1.3,p[2]*5);col.set(tn(q.c.slice(j*3,j*3+3),m,p).map(v=>v*f),j*3)}return skin(q.p,q.n,col,q.i,{cx:at_[0],cz:at_[2],...o})};
 const clad=(g,at_=[0,0,0],yaw=0,o={})=>{const q=new S.Geo().merge(g,{at:at_,yaw,s:o.s||1}),T=q.i.length/3;if(!T)return;let i=0;const nn=j=>q.n.slice(j*3,j*3+3),cl=j=>q.c.slice(j*3,j*3+3),Pt=j=>q.p.slice(j*3,j*3+3),tn=o.tone||tone;w.base({pos:new Float32Array(q.p),idx:q.i},()=>{const j=i++;return tn(cl(j),nn(j),Pt(j)).map(v=>v*.94)});
  const cum=new Float32Array(T);let sum=0;for(let t=0;t<T;t++){sum+=V.len(V.cross(V.sub(Pt(q.i[t*3+1]),Pt(q.i[t*3])),V.sub(Pt(q.i[t*3+2]),Pt(q.i[t*3]))))/2;cum[t]=sum}
  const Wd=o.W||.02,Ln=Wd*(o.len||6),n=Math.min(o.max||24000,Math.round(sum/(Wd*Ln)*(o.cover||2))),L=[],up=o.up||[.08,1,.05];for(let k=0;k<n;k++){const r=rnd()*sum;let a=0,b=T-1;while(a<b){const c=a+b>>1;cum[c]<r?a=c+1:b=c}const I=[q.i[a*3],q.i[a*3+1],q.i[a*3+2]];let u=rnd(),v=rnd();if(u+v>1){u=1-u;v=1-v}const s=1-u-v,A=I.map(Pt),M=V.norm(I.map(nn).reduce((r,x,z)=>V.add(r,x,[s,u,v][z]),[0,0,0])),p=L3.map(e=>A[0][e]*s+A[1][e]*u+A[2][e]*v);let d=V.sub(up,M,0);d=V.add(up,M,-V.dot(up,M));if(V.len(d)<.15)d=V.cross(M,[1,.2,.3]);d=V.norm(V.add(V.norm(d),[rnd()-.5,rnd()-.5,rnd()-.5],o.wild??.22));d=V.norm(V.add(d,M,-V.dot(d,M)));const c=tn(cl(I[0]),M,p),j=.88+.26*rnd();L.push({p:V.add(p,M,Wd*.12),d,n:M,cv:(rnd()-.5)*.5,L:Ln*(.6+.8*rnd()),W:Wd*(.65+.7*rnd()),c:c.map(v=>v*j),sway:o.sway?o.sway(p):0})}
  w.marks(L,{split:o.split||0,pad:.5,maxS:o.maxS||7,rim:o.rim??.75,rimCol:o.rc||[.05,.075,.08],pulse:.3,sway:o.sway?1:0});return n};
 w.base({pos:new Float32Array(GU.p),idx:GU.i},[.095,.09,.075],true);body(geo0,[0,0,0],0,{rim:0});
 await step(.36);
 // ---- the one who hears it
 const FIG=figure({w,see,rnd,skin,P,px,O});await step(.62);
 // the red plank at the edge of the picture: the tall post at the start of the railing
 {const g=new S.Geo(),d=1.42,x=(1171-600)/F*d,hw=.0225,ps=[],uv=[],nr=[],idx=[],Y0=-.6,Y1=3.1,face=(a,b,n,u0,u1,l)=>{const k=ps.length/3;for(const[q,y]of[[a,Y0],[b,Y0],[b,Y1],[a,Y1]]){ps.push(q[0],y,q[1]);nr.push(...n);uv.push(q===a?u0:u1,1-(HZ+(E-y)/d*F)/H)}col.push(...Array(12).fill(l));idx.push(k,k+1,k+2,k,k+2,k+3)},col=[],A=[x-hw,-d],B=[x+hw,-d],C=[x+hw,-d-.09],DD=[x-hw,-d-.09];face(A,B,[0,0,1],1154/W,1198/W,1);face(B,C,[1,0,0],1156/W,1195/W,.7);face(C,DD,[0,0,-1],1154/W,1198/W,.8);face(DD,A,[-1,0,0],1158/W,1190/W,.62);w.paper({pos:ps,nor:nr,uv,col,idx},pic,{amb:1,dir:0,rep:2})}
 // ---- his two friends, who walked on
 const FR=[];{const man=(o,yaw,x,y,h)=>{const d=10.9,p=P(x,HZ+E/d*F,d),g=S.person({coat:'#565546',hem:.2,pants:'#3a3b33',hat:'top',hatc:'#1e2224',hair:'#2a2018',skin:'#8a6a4a',beard:1,...o},.034);p[1]=0;for(let j=0;j<g.p.length;j+=3){g.p[j]*=.74;g.p[j+2]*=.86}FR.push([p,g,yaw,h])};man({},PI+.36,88,0,1.03);man({coat:'#6a5b46'},PI+.36,29,0,1.0);
  const trip=t=>{const u=t<9?0:(t-9)*.5,m=34,q=u%(2*m);return q<m?q:2*m-q},turn=t=>{const u=t<9?0:(t-9)*.5,m=34,q=u%(2*m);return smooth(m-.6,m+.6,q)-smooth(2*m-1.2,2*m,q)};
  FR.forEach(([p,g,yaw,s],i)=>w.travel(p,t=>{const e=trip(t),v=t>9?1:0;const q=w.U.uPlayer.value,X=p[0]+U[0]*e,Z=p[2]+U[1]*e,[s1,t1]=st(q.x,q.z),[s2,t2]=st(X,Z),nr=smooth(3.2,1.2,Math.abs(s1-s2)),b=(i?0:.75*smooth(0,3,e)),mid=t2+b,side=t1<2?Math.max(0,t1+1.05-t2-(i?.9:0))*(i?1:1):-Math.max(0,t2+.95-(t1-1.05))*0,u=smooth(0,3,e)*nr*side;return[U[0]*e+N[0]*(b+u),.02*Math.abs(Math.sin(t*3.1+i))*v,U[1]*e+N[1]*(b+u),PI*turn(t),.018*Math.sin(t*3.1+i*1.3)*v]},()=>body(g,p,yaw,{s,k:1.1,rim:.3})))}
 await step(.7);
 await place({w,rnd,clad,body,land,step,see,MIX,tone});
 await step(1);
 const pts=FIG.solid,free=(x,z)=>{const[s,t]=st(x,z),r=Math.hypot(x,z);if(r>64)return false;for(const[a,b,q]of BL)if(Math.hypot(x-a,z-b)<q)return false;if(Math.hypot(x-pts[0],z-pts[1])<.42)return false;if(s>S0&&s<44){if(t>.3&&t<WIDE-.3)return true;if(t>-1&&t<WIDE+.55)return false}else if(s>=44&&t>-1&&t<WIDE+.55)return false;return land(x,z)>SEA+.12};
 // it grows louder the closer one comes
 const near={v:.45};w.anim.push(()=>{const p=w.U.uPlayer.value,d=Math.hypot(p.x-pts[0],p.z-pts[1]),k=.35+.75*smooth(16,1.2,d);near.v+=(k-near.v)*.03;scr.value=near.v;globalThis.__scream=near.v});
 return{world:w,ground,start:{x:0,z:0,yaw:0,pitch:0,eye:E},eye:1.66,fov:FOV,shift:SHIFT,mark:O.mark||2.6,solid:true,far:12000,radius:66,blocks:[],speed:2.3,dry:true,name:'munch',free}}
const BL=[];
// ---- what he painted elsewhere on this same shore: girls at the railing, somebody alone at the water, a boat, trees, a house with light in it
async function place({w,rnd,clad,body,land,step,see,MIX}){
 BL.length=0;const c=h=>hex(h);
 // three girls who look out over the water
 {const G=[['#b8451c','#c65a22','wide','#c9a85c',.98],['#b9a878','#c4b484','wide','#a35a2a',1.0],['#3f5f54','#4a6e60','scarf','#c08a3c',.95]];G.forEach(([a,b,h,hc,s],i)=>{const p=at(-10.6-i*.62,WIDE-.36-.03*(i%2)),g=S.person({coat:a,skirt:1,skirtc:b,hat:h,hatc:hc,hair:i===1?'#a8762e':'#5a3018',skin:'#b98a54',l:{e:[.2,1.1,.2],h:[.12,1.06,.4]},r:{e:[-.2,1.1,.2],h:[-.12,1.06,.4]}},.03),yaw=Math.atan2(N[0],N[1]);w.travel(p,t=>[0,0,0,.07*Math.sin(t*.4+i*2),.012*Math.sin(t*.9+i)],()=>body(g,p,yaw,{s}));BL.push([p[0],p[2],.42])})}
 // Melancholy: sitting on a stone by the water, head on the hand
 {const x=-23.5,z=17.5,y=land(x,z),g=new S.Geo(),K='#22292c',K2='#2c3436',SK='#a87c4c';g.sdf([{d:ell([0,.62,-.05],[.2,.3,.17]),c:c(K)},{d:ell([0,.86,.02],[.21,.16,.15]),c:c(K)},{d:cap([.1,.42,0],[.17,.56,.44],.1,.08),c:c(K2)},{d:cap([.17,.56,.44],[.15,.08,.5],.075,.055),c:c(K2)},{d:cap([-.1,.42,0],[-.17,.5,.42],.1,.08),c:c(K2)},{d:cap([-.17,.5,.42],[-.17,.08,.38],.075,.055),c:c(K2)},{d:ell([.15,.05,.58],[.05,.045,.12]),c:c('#171b1c')},{d:ell([-.17,.05,.46],[.05,.045,.12]),c:c('#171b1c')},{d:cap([.22,.9,.02],[.2,.62,.38],.07,.055),c:c(K)},{d:cap([.2,.62,.38],[.09,.95,.27],.05,.035),c:c(K)},{d:ell([.08,1,.25],[.045,.055,.04]),c:c(SK)},{d:cap([-.22,.88,.02],[-.2,.55,.3],.07,.055),c:c(K)},{d:ell([-.15,.56,.38],[.05,.035,.05]),c:c(SK)},{d:cap([0,.95,.05],[0,1.06,.12],.06,.055),c:c(SK)},{d:ell([.02,1.16,.17],[.078,.105,.092]),c:c(SK)},{d:ell([.02,1.21,.125],[.09,.09,.095]),c:c('#2a1d14'),k:.012,pri:.004},{d:ell([.02,1.13,.262],[.014,.022,.016]),c:c(SK)}],[-.4,-.02,-.35],[.4,1.4,.75],.024,.05);const yaw=-1.9;body(g,[x,y+.2,z],yaw);
  const st=new S.Geo();for(const[a,b,r,h]of[[0,-.02,.42,.3],[.8,.7,.3,.16],[-.7,.9,.36,.2],[1.4,-.5,.5,.26],[-1.5,-.3,.34,.2],[2.3,.8,.6,.34],[-2.6,1.1,.55,.3]]){st.sdf([{d:p=>ell([a,.0,b],[r,h+.28,r*.85])(p)+.05*noise(p[0]*4,p[1]*4,p[2]*4),c:p=>MIX(c('#4a4a40'),c('#7a6a4c'),clamp(.5+noise(p[0]*3,p[1]*5,p[2]*3)))}],[a-r-.1,-.3,b-r-.1],[a+r+.1,h+.4,b+r+.1],.07,.05)}body(st,[x,y-.05,z],0);BL.push([x,z,.6])}
 await step(.78);
 // a boat drawn up on the beach, two on the water
 const boat=()=>{const g=new S.Geo(),n=18,L=4.4,half=t=>.74*Math.pow(Math.sin(PI*clamp(.04+.92*t,.001,.999)),.7),top=t=>.62+.42*Math.pow(Math.abs(t*2-1),2.2),sheet=(f,col,fl)=>{for(let i=0;i<n;i++)for(let j=0;j<4;j++){const q=[f(i/n,j/4),f((i+1)/n,j/4),f((i+1)/n,(j+1)/4),f(i/n,(j+1)/4)];let N_=V.norm(V.cross(V.sub(q[1],q[0]),V.sub(q[3],q[0])));if(N_[0]*fl<0)N_=N_.map(v=>-v);g.quad(q,typeof col==='function'?col(j):col,{n:N_})}};
  for(const s of[1,-1])for(const o of[0,-.05])sheet((t,v)=>{const b=(half(t)+o)*Math.pow(v,.55);return[s*Math.max(0,b),mix(.06+.16*Math.pow(Math.abs(t*2-1),3),top(t),v),(t-.5)*L]},o?'#5a4028':j=>j===3?'#b35a24':'#2c3a3c',o?-s:s);for(const t of[.28,.52,.76])g.bx([0,.42,(t-.5)*L],[half(t)*.86,.02,.11],'#8a6a3c');for(const s of[-1,1])g.tube([s*.3,.5,-1.4],[s*.42,.6,1.3],.02,.03,'#a07c44',{n:5});return g};
 {const x=-21.5,z=24,y=land(x,z);body(boat(),[x,y-.02,z],1.25,{rim:0});BL.push([x,z,1.2],[x+1.2,z+.4,1],[x-1.2,z-.4,1])}
 const sail=(k)=>{const g=boat();g.tube([0,.3,.2],[0,4.6,.1],.05,.03,'#1c2224');g.tube([0,.3,-1.1],[0,3.9,-1.15],.045,.028,'#1c2224');g.tube([-.0,3.6,.1],[.0,1.2,1.9],.012,.012,'#1c2224',{n:3});g.quad([[0,4.3,.12],[.12,1,.18],[.4,1.05,1.7],[.1,2.6,1.1]],k,{n:[1,.1,.2]});g.quad([[0,3.6,-1.1],[.1,1,-1.05],[.34,1.05,.0],[.1,2.2,-.3]],k,{n:[1,.1,.2]});return g};
 for(const[x,z,k,v,ph]of[[-95,24,'#3a4a4c',.22,0],[-150,95,'#5a4a34',.16,50],[-70,-34,'#40413a',.2,20]]){const p=[x,SEA,z];w.travel(p,t=>{const u=((t+ph)*v)%60,s=u<30?u:60-u;return[s*.35,.05*Math.sin(t*.8+ph),s,PI*(smooth(29,31,u)-smooth(59,60,u)),.03*Math.sin(t*.6+ph)]},()=>body(sail(k),p,.3,{s:1.25,rim:0,k:.6}))}
 await step(.83);
 // trees: dark, rounded, drawn as one swelling line. A thick trunk that forks
 const tree=(x,z,s,k,hi=1)=>{const y=land(x,z)-.1,g=new S.Geo(),t=new S.Geo(),r=RNG(Math.round(x*7+z*13)),A=[];t.tube([0,0,0],[.1*s,1.5*s,.05],.24*s,.15*s,'#2a2620',{n:8});t.tube([.1*s,1.4*s,.05],[-.5*s,2.7*s,.2*s],.13*s,.07*s,'#2a2620');t.tube([.1*s,1.4*s,.05],[.6*s,2.8*s,-.2*s],.13*s,.07*s,'#2a2620');for(let i=0;i<9;i++){const a=i*2.4,q=.25+.95*Math.sqrt(i/9);A.push({d:ell([Math.cos(a)*q*s,(2.5+hi*(1.5*(1-q*.6)+.4*r()))*s,Math.sin(a)*q*s],[(.75+.25*r())*s,(.62+.25*r())*s,(.75+.25*r())*s])})}A.forEach(q=>q.c=p=>MIX(c(k[0]),c(k[1]),clamp(.45+.8*noise(p[0]*.9/s,p[1]*1.6/s,p[2]*.9/s))));g.sdf(A,[-2.4*s,1.2*s,-2.4*s],[2.4*s,(3.6+hi*2)*s,2.4*s],.17*s,.5*s);const sw=p=>.05*smooth(1.5*s,4*s,p[1]-y);body(t,[x,y,z],0);clad(g,[x,y,z],0,{W:.05*s,len:6,max:9000,cover:2,sway:sw,up:[Math.cos(x),.35,Math.sin(x)],wild:.5,rim:.95});BL.push([x,z,.5*s])},GR=['#141f1a','#2f4a34'],BLU=['#101a1e','#274450'],OL=['#1c2418','#4c5226'];
 for(const q of[[24.5,33,1.75,OL,1.2],[19,-17,1.05,GR],[29,-6,1.3,GR],[-13,33,1.2,BLU],[-19,37,1.45,BLU,1.5],[-8,42,1.3,GR],[36,14,1.5,GR],[33,-30,1.2,BLU],[2.5,44,1.35,OL],[44,-4,1.6,BLU],[30,48,1.5,GR],[-34,-72,1.3,BLU,1.4],[-37,-66,1,GR]])tree(...q);
 await step(.92);
 // the house, light in its windows
 {const g=new S.Geo(),x=13.5,z=46,y=land(x,z)-.3,WA='#b9a676',RO='#7a3318',TR='#3a4a44',a=4.2,b=3.2,h=3.4;g.bx([0,h/2,0],[a,h/2,b],WA);for(const s of[-1,1]){g.quad([[-a-.35,h-.12,s*(b+.4)],[a+.35,h-.12,s*(b+.4)],[a+.35,h+2.3,0],[-a-.35,h+2.3,0]],RO,{n:V.norm([0,.8,s*.6])});const o=g.k.length;for(const p of[[s*a,h,-b],[s*a,h,b],[s*a,h+2.2,0]])g.v(p,[s,0,0],c(WA));g.i.push(o,o+1,o+2)}g.bx([1.6,h+2.3,.3],[.32,.7,.32],'#6a3a28');
  const win=(u,v,s,lit)=>{g.bx([u,v,s*b],[.52,.72,.05],TR);g.bx([u,v,s*(b+.045)],[.42,.62,.02],lit?'#e8b13c':'#26343a');g.bx([u,v,s*(b+.07)],[.03,.62,.01],TR);g.bx([u,v+.15,s*(b+.07)],[.42,.03,.01],TR)};for(const s of[-1,1]){win(-2.9,1.9,s,s<0);win(2.9,1.9,s,s<0);win(-1.1,1.9,s,s>0)}g.bx([1,1.1,-b],[.55,1.1,.07],'#5a2a1a');g.bx([1,.12,-b-.5],[.8,.12,.5],'#6a5a44');for(const s of[-1,1]){g.bx([s*a,1.9,0],[.05,.7,.5],TR);g.bx([s*(a+.045),1.9,0],[.02,.6,.4],s<0?'#e8b13c':'#26343a');g.bx([s*a,h+.7,0],[.05,.45,.35],TR);g.bx([s*(a+.045),h+.7,0],[.02,.37,.27],'#e8b13c')}
  const T=(q,n,p)=>q[0]>.85&&q[1]>.6&&q[2]<.3?q:MIX(MIX(q.map(v=>v*.5),[.1,.15,.17],.35),q,clamp(.55+.6*V.dot(n,SUN)));body(g,[x,y,z],-.33,{tone:T,rim:0,k:.5});for(const[u,v,r]of[[0,0,3.6],[2.6,-.9,3.2],[-2.6,.9,3.2]])BL.push([x+u,z+v,r])}
 // a fence along the road behind him
 {const g=new S.Geo();for(let i=0;i<16;i++){const p=at(S0-1.6-i*1.9,-1.1),q=at(S0-1.6-(i+1)*1.9,-1.1),y=land(p[0],p[2]),y2=land(q[0],q[2]);g.tube([p[0],y-.2,p[2]],[p[0],y+.95,p[2]],.05,.045,'#4a3a26',{n:5});if(i<15)for(const h of[.45,.85])g.tube([p[0],y+h,p[2]],[q[0],y2+h,q[2]],.03,.03,'#8a5a2c',{n:4})}body(g,[0,0,0],0,{rim:0})}}
