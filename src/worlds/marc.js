// Franz Marc, Grazing Horses IV (The Red Horses), 1911. Metres. The maker looks towards -z.
// Every joint of the three horses has its place in the painting and a distance, so the bodies fall exactly on the painted ones. The hills are land: their ridges lie on his ridges.
import{RNG,V,clamp,mix,smooth,noise}from'../util.js';import{Print,THREE,COMMON,tex}from'../print.js';import{load}from'../stage.js';import{animal}from'../horse.js';import{herd}from'../herd.js';import{stones,others}from'./marc_things.js';import{BRUSH}from'../brush.js';import CARD from'./marc_cards.js';
const O=globalThis.__opt||{},F=900,HZ=200,H=655,E=1.65,FOV=2*Math.atan(H/2/F)*180/Math.PI,SH=1-2*HZ/H;
const at=(x,y,d,r)=>{const p=[(x-500)/F*d,E+(HZ-y)/F*d,-d];if(r!==undefined)p.push(r);return p};
const OR=[.808,.392,.182],OL=[.815,.420,.172],RD=[.745,.375,.360],PL=[.315,.110,.150],PV=[.40,.20,.38],NV=[.14,.17,.42],WH=[.93,.92,.90],GR=[.62,.56,.60];
// ---- the three horses, joint by joint. Left: turns its head back and lifts a leg
const HL=()=>({s:.019,coat:OR,leg:PL,hoof:[.36,.20,.27],crest:[1,.35,-.25],neckw:.72,
 J:{pelvis:at(188,292,4.30,.265),barrel:at(236,342,4.18,.345),ribs:at(316,342,3.96,.355),chest:at(372,338,3.80,.285),rump:[at(150,306,4.36,.205),at(143,335,4.34,.17)],
  neck:[at(366,315,3.82,.27),at(392,262,3.74,.195),at(384,218,3.70,.165),at(358,193,3.64,.115)],
  head:{poll:at(343,186,3.60,.085),brow:at(330,212,3.50,.090),cheek:at(362,242,3.60,.115),nose:at(311,282,3.36,.062),muzzle:at(312,303,3.33,.060),chin:at(326,300,3.38,.045),side:[.62,.30,.72]}},
 legs:[Object.assign([at(205,325,4.10,.21),at(170,368,4.10,.155),at(114,418,4.34,.078),at(107,498,4.34,.062),at(146,547,4.22,.068)],{}),
  Object.assign([at(195,335,4.48,.18),at(196,390,4.42,.115),at(247,462,4.22,.066),at(256,482,4.30,.055),at(243,523,4.40,.058)],{dark:2}),
  Object.assign([at(310,360,3.84,.20),at(302,408,3.74,.115),at(340,472,3.66,.072),at(378,545,3.58,.060),at(406,580,3.55,.070)],{dark:2}),
  Object.assign([at(392,350,3.74,.18),at(412,388,3.70,.110),at(482,404,3.42,.066),at(478,490,3.50,.054),at(448,509,3.56,.066)],{dark:3})],
 ears:[[at(312,200,3.52),at(317,166,3.54),.034],[at(357,196,3.60),at(350,163,3.60),.034]],
 eyes:[[...at(350,240,3.475),.026],[...at(309,226,3.60),.024]],
 manes:[{p:[at(352,168,3.66,.030),at(378,176,3.72,.045),at(405,205,3.76,.050),at(424,240,3.78,.050),at(431,262,3.80,.038),at(439,280,3.80,.040)],c:NV},{p:[at(338,166,3.56,.042),at(334,186,3.47,.050),at(334,196,3.45,.030)],c:NV},{p:[at(310,186,3.62,.02),at(306,197,3.62,.026)],c:NV}],
 tail:[at(134,282,4.42,.075),at(108,290,4.52,.070),at(92,308,4.58,.075),at(86,338,4.60,.085),at(98,376,4.58,.095),at(118,402,4.62,.08),at(152,418,4.66,.095),at(166,440,4.66,.08),at(156,460,4.66,.03)],tailc:[PV,PL]});
// middle: stands with its back to you and looks round
const HM=()=>({s:.021,coat:RD,leg:[.60,.36,.40],hoof:GR,crest:[-.55,.1,.80],neckw:.80,
 J:{pelvis:at(466,218,5.20,.300),barrel:at(530,232,5.32,.325),ribs:at(585,226,5.46,.320),chest:at(618,218,5.54,.265),rump:[at(424,226,5.06,.225),at(430,262,5.02,.19)],
  neck:[at(612,195,5.50,.26),at(618,140,5.46,.185),at(606,92,5.42,.155),at(585,52,5.36,.110)],
  head:{poll:at(572,36,5.32,.085),brow:at(549,62,5.26,.085),cheek:at(566,82,5.28,.110),nose:at(560,112,5.22,.055),muzzle:at(563,134,5.20,.052),chin:at(568,124,5.24,.045),side:[.80,.05,.60]}},
 legs:[Object.assign([at(452,250,5.00,.21),at(446,296,4.98,.135),at(444,350,5.06,.075),at(452,412,5.04,.055),at(462,442,5.00,.066)],{}),
  Object.assign([at(420,262,4.98,.19),at(412,312,4.94,.130),at(392,360,5.02,.072),at(382,408,4.98,.054),at(372,429,4.92,.064)],{}),
  Object.assign([at(606,250,5.44,.20),at(610,285,5.42,.115),at(618,345,5.40,.068),at(622,405,5.42,.052),at(620,427,5.38,.064)],{}),
  Object.assign([at(612,250,5.68,.18),at(620,285,5.70,.115),at(630,342,5.70,.068),at(636,398,5.72,.052),at(634,419,5.68,.064)],{})],
 ears:[[at(545,46,5.27),at(533,20,5.27),.036],[at(577,32,5.36),at(568,8,5.36),.036]],
 eyes:[[...at(541,78,5.20),.026],[...at(566,70,5.42),.026]],
 manes:[{p:[at(572,28,5.30,.055),at(585,50,5.26,.066),at(591,85,5.27,.068),at(584,122,5.27,.066),at(566,146,5.27,.066),at(553,154,5.25,.050)],c:PL}],
 tail:[at(418,198,5.02,.075),at(400,198,4.96,.055),at(382,215,4.90,.07),at(375,255,4.86,.085),at(378,300,4.86,.075),at(386,335,4.88,.03)],tailc:[PL,PL]});
// right: grazes
const HR=()=>({s:.019,coat:OL,leg:OR,hoof:[.30,.17,.24],crest:[-.70,.15,.62],neckw:.72,
 J:{pelvis:at(822,232,4.34,.290),barrel:at(752,272,4.20,.335),ribs:at(692,276,4.06,.335),chest:at(646,272,3.96,.255),rump:[at(845,264,4.42,.200),at(846,300,4.40,.165)],
  neck:[at(652,246,3.94,.25),at(640,322,3.80,.180),at(636,386,3.72,.130),at(637,424,3.68,.095)],
  head:{poll:at(638,428,3.66,.078),brow:at(646,456,3.58,.092),cheek:at(655,452,3.68,.098),nose:at(667,506,3.54,.070),muzzle:at(674,528,3.52,.066),chin:at(672,512,3.60,.05),side:[.93,-.20,.25]}},
 legs:[Object.assign([at(818,275,4.50,.20),at(806,330,4.54,.115),at(827,386,4.60,.066),at(818,436,4.60,.056),at(806,457,4.54,.066)],{}),
  Object.assign([at(838,275,4.30,.22),at(852,328,4.24,.145),at(888,376,4.34,.074),at(896,448,4.32,.062),at(884,488,4.24,.066)],{pale:[.90,.66,.50]}),
  Object.assign([at(632,290,3.88,.18),at(602,338,3.84,.105),at(583,396,3.80,.064),at(568,470,3.80,.050),at(556,502,3.76,.066)],{}),
  Object.assign([at(690,310,4.18,.20),at(690,364,4.20,.110),at(678,416,4.22,.062),at(670,470,4.26,.050),at(664,489,4.22,.062)],{})],
 ears:[[at(620,444,3.62),at(605,407,3.64),.036],[at(674,432,3.70),at(663,392,3.72),.036]],
 eyes:[[...at(626,470,3.60),.024],[...at(684,458,3.63),.024]],
 manes:[{p:[at(684,202,3.92,.035),at(655,205,3.80,.070),at(632,235,3.72,.085),at(622,285,3.66,.085),at(620,340,3.62,.080),at(630,392,3.58,.072),at(642,432,3.55,.045)],c:[PV,PL]}],
 tail:[at(862,226,4.44,.085),at(880,236,4.54,.055),at(891,258,4.60,.052),at(888,292,4.64,.075),at(906,312,4.66,.080),at(934,303,4.68,.075),at(956,282,4.70,.035)],tailc:[PL,PV]});

// ---- the land. For every direction five ridges, each on the line that he painted, then behind the frame on lines of the same kind
const R0=[6.8,15,28,50,92],RP=[[[0,348],[100,372],[200,350],[450,318],[530,305],[585,318],[660,343],[705,350],[760,380],[880,384],[905,365],[940,320],[1000,312]],
 [[0,262],[60,240],[120,222],[200,196],[250,182],[300,186],[380,202],[500,218],[620,215],[700,208],[800,200],[870,190],[930,194],[1000,216]],
 [[0,240],[100,212],[200,188],[300,178],[400,170],[520,172],[620,180],[700,176],[760,160],[830,148],[900,150],[960,163],[1000,182]],
 [[0,205],[90,196],[150,172],[228,138],[300,110],[340,93],[420,90],[470,98],[540,109],[620,108],[700,122],[745,137],[800,118],[850,105],[900,103],[960,110],[1000,118]],
 [[0,72],[60,60],[130,60],[200,82],[250,112],[300,118],[400,100],[440,88],[490,74],[560,70],[640,72],[690,66],[705,54],[760,48],[820,46],[880,52],[940,70],[1000,95]]];
const pl=(L,x)=>{if(x<=L[0][0])return L[0][1];for(let i=1;i<L.length;i++)if(x<=L[i][0]){const a=L[i-1],b=L[i],p=L[Math.max(0,i-2)],q=L[Math.min(L.length-1,i+1)],t=(x-a[0])/(b[0]-a[0]),w=b[0]-a[0],m0=(b[1]-p[1])/(b[0]-p[0]||1)*w,m1=(q[1]-a[1])/(q[0]-a[0]||1)*w;return(2*t**3-3*t*t+1)*a[1]+(t**3-2*t*t+t)*m0+(-2*t**3+3*t*t)*b[1]+(t**3-t*t)*m1}return L[L.length-1][1]};
const mir=x=>{x=((x%2000)+2000)%2000;return x>1000?2000-x:x};
const BASE=[-.175,-.035,.045,.095,.150],AMP=[.03,.035,.04,.045,.045];
// elevation of ridge i in a direction (0 = -z, to the right positive)
const ridge=(i,a)=>{if(a>Math.PI)a-=2*Math.PI;const c=Math.cos(a),x=500+F*Math.tan(a),inF=Math.abs(a)<1.4&&c>0,k=inF?smooth(880,660,Math.abs(x-500)):0,o=BASE[i]+AMP[i]*(noise(Math.cos(a)*(2.2+i*.5)+i*9,Math.sin(a)*(2.2+i*.5),i*3.7)*1.3+.5*noise(Math.cos(a)*7+i,Math.sin(a)*7,i));return k>0?mix(o,(HZ-pl(RP[i],mir(x)))/F*c,k):o};
let RT=null;const NA=720,rid=(i,a)=>{const u=((a/(2*Math.PI))%1+1)%1*NA,k=Math.floor(u),t=u-k;return RT[i][k%NA]*(1-t)+RT[i][(k+1)%NA]*t};
const far=(a,r)=>{if(r>=R0[4]){const h=E+rid(4,a)*R0[4];return h-(r-R0[4])*.35}let i=0;while(r>R0[i+1])i++;const m0=rid(i,a),m1=rid(i+1,a),t=(r-R0[i])/(R0[i+1]-R0[i]),dip=[.09,.05,.045,.05][i];const m=mix(m0-dip*smooth(0,.30,t),m1,smooth(.12,1,t)**1.15);return E+m*r};
// near the maker: a smooth sheet through the hooves and the stones
const CP=[[146,549,4.22],[243,556,4.35],[406,586,3.55],[448,560,3.7],[462,444,5.0],[372,431,4.92],[620,429,5.38],[806,460,4.54],[884,491,4.24],[556,505,3.76],[664,492,4.22],[676,536,3.6],[40,640,3.3],[200,640,3.25],[330,640,3.2],[60,470,4.7],[700,440,4.9],[960,420,4.7]].map(([x,y,d])=>{const p=at(x,y,d);return[p[0],p[2],p[1]]});
let TW=null,TP=null;function solve(){TP=[...CP,[0,0,0],[1.2,0,0],[-1.2,0,0],[0,1.4,0],[0,-1.4,.02],[2,-2.2,.12],[-2,-2.2,-.02],[.9,-2.95,.13]];for(let k=0;k<30;k++){const a=k/30*2*Math.PI;TP.push([Math.sin(a)*R0[0],-Math.cos(a)*R0[0],E+rid(0,a)*R0[0]]);if(k%2){const q=(E+rid(0,a)*R0[0])*.42;if(Math.cos(a)<.55)TP.push([Math.sin(a)*3.8,-Math.cos(a)*3.8,q])}}
 const n=TP.length,m=n+3,A=[...Array(m)].map(()=>new Float64Array(m+1));const U=(a,b)=>{const q=(a[0]-b[0])**2+(a[1]-b[1])**2;return q>0?q*Math.log(q)*.5:0};for(let i=0;i<n;i++){for(let j=0;j<n;j++)A[i][j]=U(TP[i],TP[j])+(i===j?.02:0);A[i][n]=A[n][i]=1;A[i][n+1]=A[n+1][i]=TP[i][0];A[i][n+2]=A[n+2][i]=TP[i][1];A[i][m]=TP[i][2]}
 for(let c=0;c<m;c++){let p=c;for(let r=c+1;r<m;r++)if(Math.abs(A[r][c])>Math.abs(A[p][c]))p=r;[A[c],A[p]]=[A[p],A[c]];for(let r=0;r<m;r++){if(r===c)continue;const f=A[r][c]/A[c][c];if(f)for(let k=c;k<=m;k++)A[r][k]-=f*A[c][k]}}TW=A.map((r,i)=>r[m]/r[i])}
const near=(x,z)=>{const n=TP.length;let s=TW[n]+TW[n+1]*x+TW[n+2]*z;for(let i=0;i<n;i++){const q=(x-TP[i][0])**2+(z-TP[i][1])**2;if(q>0)s+=TW[i]*q*Math.log(q)*.5}return s};
const land=(x,z)=>{const r=Math.hypot(x,z),a=Math.atan2(x,-z);if(r>R0[0]+1.2)return far(a,r);const n=near(x,z);if(r<R0[0]-.8)return n;return mix(n,far(a,Math.max(r,R0[0])),smooth(R0[0]-.8,R0[0]+1.2,r))};

// ---- paint (brush.js): no picture is used. Coats are cards, hills and meadow are charts of measured paints, every stroke takes one of them
const PAINT=/*glsl*/`${BRUSH}uniform sampler2D uHill,uMead,uSkyT,uCoatT;uniform vec3 uSunD;
float n3(vec3 p){return vn(p.xy+p.z*1.7)*.5+vn(p.zy*1.1+p.x*1.3+9.)*.5;}
float rub(float x,float w,float n){return smoothstep(-w,w,x+(n-.5)*w*2.4);}
vec3 coat(float h,float t,float u){t=clamp(t,0.,4.);u=clamp(u,0.,2.);return texture(uCoatT,vec2((t+.5)/5.,(h*3.+u+.5)/9.)).rgb;}
`;
const TV=/*glsl*/`${COMMON}in vec4 aL;out vec3 vP,vN;out vec4 vL;void main(){vP=position;vN=normal;vL=aL;gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);}`;
// aL: ridge number, way from ridge to ridge 0..1, can it be seen from the spot, direction
const TF=/*glsl*/`${COMMON}${PAINT}in vec3 vP,vN;in vec4 vL;out vec4 o;
vec3 hill(float a,float k,float t){return texture(uHill,vec2(a/6.28318+.5,(k-1.+clamp(1.-t,.06,.94))/4.)).rgb;}
void main(){vec3 s=spot(vP),n=normalize(vN);float k=floor(vL.x+.5),t=vL.y,L=length(vP.xz);vec3 c;float px=length(fwidth(vP));
 if(k<.5){/* the meadow: strokes lie on the ground */vec2 q=vP.xz;float nn=vn(q*9.);c=texture(uMead,q/15.+.5).rgb*(.97+.06*nn);
  Dab a=dab2(q,.34,.30,1.1,.25*sin(q.x*.7+q.y*.4),1);if(a.on>0.){vec3 z=mix(c,texture(uMead,(a.c.xy+(a.r.xy-.5)*.10)/15.+.5).rgb,.7);z*=1.+(a.r.z-.5)*.10;z+=(a.r.x-.5)*vec3(.04,.01,-.03);c=mix(c,bristle(z,a,vec2(.3,1.),.45),load(a)*.85);}
  Dab b=dab2(q+7.3,.17,.27,1.6,.3,2);if(b.on>0.&&b.r.x>.62){vec3 z=texture(uMead,(b.c.xy-7.3+(b.r.yz-.5)*.16)/15.+.5).rgb;z=z*(1.03+(b.r.z-.5)*.16)+(b.r.y-.5)*vec3(.06,.02,-.05);c=mix(c,bristle(z,b,vec2(.3,1.),.55),load(b)*.7);}}
 else{/* the hills: strokes follow the line of the hill, as he drew them from his place */float a0=atan(vP.x,-vP.z),el=atan(vP.y-1.65,L);if(k>4.5)k=4.;vec2 q=vec2(a0*2.,el*2.);float sl=vL.z,nn=vn(q*60.);c=hill(a0,k,t+.05*(nn-.5));
  for(int i=0;i<2;i++){float sz=i==0?12.56637/84.:12.56637/170.;uWrap=i==0?84:170;Dab a=dab2(q+vec2(0.,float(i)*3.1+k*.37),sz,i==0?.26:.27,i==0?.7:1.2,sl,3+i);if(a.on>0.&&(i==0||a.r.x>.45)){float ac=a.c.x*.5;vec3 z=hill(ac,k,t+(a.r.z-.5)*(i==0?.16:.24));z*=1.+(a.r.y-.5)*.08;z+=(a.r.z-.5)*vec3(.03,.0,-.03);c=mix(c,bristle(z,a,vec2(.2,1.),.42),load(a)*(i==0?.8:.6));}}uWrap=0;
  /* the meadow does not end on a line: its strokes run on over the edge */if(k<1.5&&L<8.){vec2 g=vP.xz*(7.2/max(L,7.2))+(vec2(nn,vn(q*41.))-.5)*.9;float m=smoothstep(7.9,7.0,L+.9*(vn(q*26.)-.5));c=mix(c,texture(uMead,g/15.+.5).rgb,m);}/* his hills are dark along their upper edge and run out into light */c=mix(c,c*c*vec3(.55,.75,.70)+vec3(.02,.06,.06),smoothstep(.72,.99,t+.10*(nn-.5))*.62);c=mix(c,mix(c,vec3(.95,.90,.66),.5),smoothstep(.52,.10,t+.12*(nn-.5))*.55);}
 o=vec4(grow(c,s),1.);}`;
const BV=/*glsl*/`${COMMON}in vec3 aC;in vec4 aK;out vec3 vP,vN,vR,vC;out vec4 vK;uniform vec3 uPiv,uAx,uSide,uRoot,uFwd;uniform vec4 uAnim; // nod, swing, tail, phase
#ifdef HERD
uniform float uHair;out vec2 vF;
#endif
vec3 turn(vec3 p,vec3 k,float a){float c=cos(a),s=sin(a);return p*c+cross(k,p)*s+k*dot(k,p)*(1.-c);}
void main(){vR=position;vC=aC;vK=aK;vec3 p=position,n=normal;
#ifdef HERD
 vF=aK.xy;vK=vec4(0.,aK.z,uHair>.5?aK.w:0.,uHair>.5?0.:aK.w);
#define aK vK
#endif
float T=uTime+uAnim.w*7.,m=uLive*uRun;
 // breath
 p+=n*aK.w*.007*m*sin(T*1.5);
 // the neck: slowly, with a rest in between
 float g=aK.y*aK.y*(3.-2.*aK.y),r1=sin(T*.37)*.6+sin(T*.83+1.)*.4,r2=sin(T*.29+2.)*.6+sin(T*.61)*.4;float a=uAnim.x*g*r1*m,b=uAnim.y*g*r2*m;vec3 q=p-uPiv;q=turn(turn(q,uAx,a),vec3(0.,1.,0.),b);n=turn(turn(n,uAx,a),vec3(0.,1.,0.),b);p=uPiv+q;
 // the tail
 float t=aK.z;if(t>0.){float s=uAnim.z*m*(sin(T*1.1-t*2.2)*.6+sin(T*2.3-t*3.)*.4*step(.3,fract(T*.07)))*t*t;p+=uSide*s*.22+uFwd*s*.06;}
 vec4 w=modelMatrix*vec4(p,1.);vP=w.xyz;vN=normalize(mat3(modelMatrix)*n);gl_Position=projectionMatrix*viewMatrix*w;}`;
const BF=/*glsl*/`${COMMON}${PAINT}in vec3 vP,vN,vR,vC;in vec4 vK;out vec4 o;uniform vec3 uFw,uED,uEU;uniform vec4 uTone,uEye[2];uniform float uGy;
#ifdef HERD
in vec2 vF;
#endif
 uniform float uCt; // which coat; below 0 the colour of the thing itself
void main(){vec3 n=normalize(vN),v=normalize(cameraPosition-vP),r=vR*uTone.w;
#ifdef CLAY
 {float d=max(0.,dot(n,normalize(vec3(-.5,.8,.4))))*.62+.30+.12*n.y;o=vec4(vec3(.80,.78,.74)*d,1.);return;}
#endif
 vec3 b=vC,c;float hol=1.,rd=0.;
#ifdef HERD
 hol=vF.x;rd=(vF.y-.5)*2.;
#endif
#ifdef EYE
 c=b;
#else
 float li=.62*dot(n,uSunD)+.34*n.y,zo=n3(r*2.1+4.)-.5;
 // where the brush goes: along the trunk, down the legs, round what is round
 vec3 up=vec3(0.,1.,0.),fw=normalize(uFw);float lg=smoothstep(.95,.55,vR.y-uGy);vec3 dr=mix(fw*.9+up*(.35*sin(dot(r,fw)*3.)+.4*zo),up,lg);dr=uTone.z>.5?up+fw*.2:dr;if(uTone.z>.5)b*=.80;dr-=n*dot(dr,n);dr=length(dr)>.05?normalize(dr):normalize(cross(n,vec3(.3,1.,.2)));
 float T=1.55+2.9*li+2.1*rd-2.4*smoothstep(.88,.40,hol)+.7*zo,U=1.+1.6*zo;
 #define BASE(t,u) (uCt<0.||uTone.z>.5?b*(1.+.13*((t)-2.))+vec3(.05,.02,.06)*max((t)-2.6,0.):b*coat(uCt,t,u)/max(coat(uCt,2.,1.),vec3(.04)))
 c=BASE(T,U);
 float sz=uTone.z>.5?.07:mix(.21,.11,lg);
 Dab a=dab3(r,n,dr,sz,uTone.z>.5?4.5:2.7,1.1,1);if(a.on>0.){vec3 z=BASE(T+(a.r.x-.5)*.9,U+(a.r.y-.5)*1.3);c=mix(c,bristle(z,a,vec2(.3,1.),.38),load(a)*.72);}
 Dab e=dab3(r+3.7,n,dr,sz*.52,uTone.z>.5?5.:2.9,1.8,2);if(e.on>0.&&e.r.x>.42){vec3 z=BASE(T+(e.r.z-.5)*1.3,U+(e.r.y-.5)*1.8);c=mix(c,bristle(z,e,vec2(.3,1.),.45),load(e)*.6);}
 float nn=n3(r*13.);
 // the roundness of the body: red violet in the shade, clear orange where the light falls
 if(uTone.z<.5)c=mix(c*vec3(.70,.56,.72),c*vec3(1.06,1.10,1.04),smoothstep(-.55,.62,li+.5*rd+.16*(nn-.5)));
#ifdef HERD
 // the line: a dark violet blue brush line where the form folds in, with a pale edge beside it; it breaks off and begins again
 if(uTone.z<.5){float gap=smoothstep(.30,.46,n3(r*3.1+40.));c=mix(c,mix(b,vec3(.95,.80,.70),.5),smoothstep(.66,.72,hol+.06*(nn-.5))*smoothstep(.82,.76,hol)*.22*step(.3,b.r));c=mix(c,vec3(.27,.19,.34),smoothstep(.70,.50,hol+.10*(nn-.5))*.85*gap);
  // the eye as he paints it: a dark almond with one touch
  for(int i=0;i<2;i++){vec3 d=(vR-uEye[i].xyz)/uEye[i].w;float a=dot(d,uED),h=dot(d,uEU),e=length(vec2(a*.74,h*1.5));c=mix(c,vec3(.12,.09,.17),smoothstep(1.34,1.04,e+.22*(nn-.5))*.9);c=mix(c,mix(b,vec3(.45,.30,.42),.6),smoothstep(1.9,1.5,e)*smoothstep(1.25,1.5,e)*.35);}}
#endif
 // and round the whole figure a thin soft edge
 float rim=1.-abs(dot(n,v));c=mix(c,mix(vec3(.36,.25,.38),c*.6,.45),smoothstep(.78,.96,rim+(nn-.5)*.12)*.75);
#endif
 o=vec4(grow(c,spot(vP)),1.);}`;
const DV=/*glsl*/`${COMMON}out vec3 vP;void main(){vP=position;gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);}`;
const SKY_F=/*glsl*/`${COMMON}${PAINT}in vec3 vP;out vec4 o;vec3 sk(vec2 q){return texture(uSkyT,vec2(q.x/6.28318+.5,sqrt(clamp(q.y,0.,1.5707)/1.5707))).rgb;}
void main(){vec3 s=spot(vP),r=normalize(vP-uSp);float a=atan(r.x,-r.z),el=asin(clamp(r.y,-1.,1.));vec2 q=vec2(a,el);/* towards the top the strokes go round the sky and get longer */vec3 c=sk(q);
 for(int i=0;i<2;i++){float bd=i==0?.42:.36,ba=floor(el/bd),f=max(.2,cos((ba+.5)*bd));int N=int(6.28318/(i==0?.19:.10)*f);uWrap=N;float S=6.28318/float(N);Dab d=dab2(q+vec2(0.,float(i)*5.3),S,(i==0?.05:.026)/S,i==0?.30:.5,.06*sin(a*3.+el*4.),7+i+int(ba)*2);if(d.on>0.&&(i==0||d.r.x>.4)){vec2 m=d.c.xy-vec2(0.,float(i)*5.3)+vec2(0.,(d.r.y-.5)*.012);vec3 z=mix(c,sk(m),.62);z*=1.+(d.r.z-.5)*.035;z+=(d.r.x-.5)*vec3(.018,.0,-.022);c=mix(c,bristle(z,d,vec2(.2,1.),.28),load(d)*(1.-.5*smoothstep(.3,1.,abs(d.uv.x)))*(i==0?.8:.55));}}uWrap=0;
 o=vec4(grow(c,s),1.);}`;
// bushes, trees, stones
const SV=/*glsl*/`${COMMON}in vec3 aC,aD;out vec3 vP,vN,vC,vD;void main(){vec4 w=modelMatrix*vec4(position,1.);vP=w.xyz;vN=normalize(mat3(modelMatrix)*normal);vC=aC;vD=aD;gl_Position=projectionMatrix*viewMatrix*w;}`;
const SF=/*glsl*/`${COMMON}${PAINT}in vec3 vP,vN,vC,vD;out vec4 o;uniform vec4 uKeep;void main(){vec3 n=normalize(vN),s=spot(vP);vec3 r=vP*uKeep.y;float mm=n3(r*1.6)-.5,li=n.y*.72+.45*dot(n,uSunD)+.45*mm-uKeep.z;vec3 dr=cross(n,vec3(.2,1.,.3));dr=length(dr)>.05?normalize(dr):vec3(1.,0.,0.);
 #define TO(t) (mix(vD,vC,smoothstep(-.28,.28,t))+vec3(.13,.13,.09)*smoothstep(.38,.75,t))
 vec3 c=TO(li);Dab a=dab3(r,n,dr,.20,2.6,1.4,3);if(a.on>0.)c=mix(c,bristle(TO(li+(a.r.x-.5)*.62)*(1.+(a.r.y-.5)*.16),a,vec2(.3,1.),.5),load(a)*.85);Dab b=dab3(r+2.3,n,dr,.11,2.8,2.,4);if(b.on>0.&&b.r.x>.45)c=mix(c,bristle(TO(li+(b.r.z-.5)*.8)*(1.+(b.r.y-.5)*.2),b,vec2(.3,1.),.55),load(b)*.7);
 o=vec4(grow(c,s),1.);}`;
const OV=/*glsl*/`${COMMON}uniform float uOpen;out vec2 vS;void main(){vS=position.xy*.5+.5;gl_Position=vec4(position.xy*vec2(uCamS.y*uRes.y/uRes.x,1.)*uOpen,-1.,1.);}`;
const OF=/*glsl*/`${COMMON}in vec2 vS;out vec4 o;uniform sampler2D uPrint;void main(){float n=.55*vn(vS*vec2(7.,13.)+vS.yx*5.)+.45*vn(vS*vec2(34.,90.)),t=uRun*1.25-.12,a=1.-smoothstep(n-.07,n+.07,t);if(a<.02||uRun>.995)discard;o=vec4(texture(uPrint,vS).rgb,a);}`;

/* the charts. Hills: for every direction and ridge the paints from its edge down; meadow: patches of paint on the ground seen from above; sky: long bands */
const css=(c,a=1)=>`rgba(${c.map(v=>Math.round(clamp(v)*255)).join()},${a})`,cv=(w,h)=>{const c=document.createElement('canvas');c.width=w;c.height=h;return[c,c.getContext('2d')]},chart=(c,wrap)=>{const t=new THREE.CanvasTexture(c);t.flipY=false;t.generateMipmaps=false;t.minFilter=t.magFilter=THREE.LinearFilter;t.wrapS=wrap?THREE.RepeatWrapping:THREE.ClampToEdgeWrapping;t.colorSpace=THREE.NoColorSpace;return t};
const hills=rnd=>{const W=1440,Hh=24,[c,x]=cv(W,Hh*4),T=CARD.hill,d=x.createImageData(W,Hh*4);for(let k=1;k<5;k++){/* beyond the frame: stretches of hill in the paints of his hills */const cut=[];for(let a=-Math.PI;a<Math.PI;a+=.28+rnd()*.5)cut.push([a,T[1+Math.floor(rnd()*3.999)][Math.floor(rnd()*21)],.06+rnd()*.14]);
  for(let i=0;i<W;i++){const a=(i+.5)/W*2*Math.PI-Math.PI,X=500+F*Math.tan(a),inF=Math.abs(a)<1.2?smooth(700,540,Math.abs(X-500)):0,u=clamp((X-20)/48,0,19.999),m=Math.floor(u);let n=0;while(n<cut.length-1&&cut[n+1][0]<a)n++;const A=cut[n],B=cut[(n+1)%cut.length],e=(n+1<cut.length?B[0]:Math.PI)-a,w=smooth(A[2],-A[2],e)*1.;
   for(let j=0;j<Hh;j++){const v=clamp((j+.5)/Hh*5-.5,0,3.999),q=Math.floor(v),L=C=>V.mix(C[q],C[Math.min(4,q+1)],v-q);let o=V.mix(L(A[1]),L(B[1]),w);if(inF>0)o=V.mix(o,V.mix(L(T[k][m]),L(T[k][Math.min(20,m+1)]),u-m),inF);const z=((k-1)*Hh+j)*W+i;d.data.set([...o.map(t=>clamp(t)*255),255],z*4)}}}x.putImageData(d,0,0);/* the orange bushes on the hills to the right */for(const[k,X,t,rx,rt]of[[4,765,.34,34,.16],[4,815,.14,18,.13],[4,885,.10,26,.10],[4,950,.12,30,.12],[4,930,.45,9,.10],[3,812,.12,16,.10],[3,848,.05,26,.08],[2,975,.10,20,.14],[4,110,.55,22,.06]]){const a=Math.atan((X-500)/F),b=Math.atan((X+rx-500)/F)-a;x.fillStyle=css(k===4&&X===110?CARD.paint.slate2:[.90,.55,.16],.92);x.beginPath();x.ellipse((a/6.28318+.5)*W,(k-1+t)*Hh,b/6.28318*W,rt*Hh,0,0,7);x.fill()}return chart(c,true)};
const meadow=rnd=>{const S=900,M=15,[c,x]=cv(S,S),P=CARD.paint,put=(X,Z,a,b,t,col,al=1)=>{x.save();x.translate((X/M+.5)*S,(Z/M+.5)*S);x.rotate(t);x.fillStyle=css(P[col],al);x.beginPath();for(let i=0;i<=26;i++){const g=i/26*6.283,r=1+.22*noise(Math.cos(g)*1.7+X,Math.sin(g)*1.7+Z)+.1*noise(Math.cos(g)*5+Z,Math.sin(g)*5);x.lineTo(Math.cos(g)*a*r/M*S,Math.sin(g)*b*r/M*S)}x.fill();x.restore()};
 x.fillStyle=css(P.olive3);x.fillRect(0,0,S,S);const SET=[['yellow','yellow2','yellow3','ochre','olive','olive3'],['orange','orange2','olive','olive2','lime','yellow'],['green','green2','dark','olive','lime'],['red','red2','dark2','lilac','dark3','spot']];
 for(let i=0;i<330;i++){const a=rnd()*6.283,r=7.6*Math.sqrt(rnd()),g=SET[i<120?0:i<220?1:i<290?2:3],s=(i<120?1.2:i<220?.9:i<290?.6:.34)*(.6+.8*rnd());put(Math.cos(a)*r,Math.sin(a)*r,s,s*(.28+.25*rnd()),(rnd()-.5)*.9,g[Math.floor(rnd()*g.length)],.95)}
 // the piece that he painted: patch by patch, in the place where it lies on the ground
 const gr=(X,Y)=>{let b=null,q=9;for(let d=2.6;d<7.4;d+=.03){const p=at(X,Y,d),e=Math.abs(p[1]-land(p[0],p[2]));if(e<q){q=e;b=p}}return b},pt=(X,Y,rx,ry,col)=>{const m=gr(X,Y),l=gr(X-rx,Y),r=gr(X+rx,Y),u=gr(X,Math.max(Y-ry,330)),w=gr(X,Math.min(Y+ry,650));put(m[0],m[2],Math.hypot(r[0]-l[0],r[2]-l[2])/2,Math.max(.05,Math.hypot(u[0]-w[0],u[2]-w[2])/2),Math.atan2(r[2]-l[2],r[0]-l[0]),col)};
 for(const q of[[500,500,620,170,'olive3'],[330,450,210,70,'yellow2'],[520,405,90,75,'yellow'],[470,480,110,45,'yellow3'],[700,455,150,70,'olive'],[860,440,130,65,'olive2'],[800,520,140,40,'olive3'],[690,505,110,35,'lime'],[90,480,130,65,'lime'],[50,445,90,40,'green'],[200,475,80,28,'olive'],[230,565,260,45,'orange2'],[70,560,130,45,'orange'],[420,545,120,32,'ochre'],[330,530,110,26,'orange2'],[60,635,190,32,'red'],[330,588,110,20,'red2'],[250,640,170,22,'orange'],[420,505,60,14,'ochre'],[300,490,90,16,'yellow3'],[30,415,90,24,'dark'],[165,462,62,13,'dark2'],[200,550,70,11,'dark2'],[40,548,60,15,'dark2'],[10,472,16,9,'dark3'],[525,324,80,15,'edge'],[500,345,90,14,'green2'],[770,378,120,13,'dark2'],[700,436,46,7,'dark3'],[965,350,75,30,'dark3'],[940,385,90,22,'green2'],[195,605,60,13,'navy'],[215,617,36,7,'dark2'],[330,612,50,9,'slate2'],[735,475,62,5,'lilac'],[640,468,28,5,'lilac'],[765,513,38,8,'spot'],[590,505,40,14,'lime'],[545,560,36,16,'ochre'],[380,425,14,12,'pink'],[640,545,170,22,'slate2'],[830,555,150,32,'slate2'],[880,520,90,16,'slate'],[880,625,170,38,'slate'],[520,640,140,20,'slate'],[560,590,100,26,'navy2'],[720,600,110,13,'navy2'],[930,560,80,12,'navy2'],[960,480,50,10,'navy2'],[420,610,70,12,'slate2'],[340,606,34,8,'navy2']])pt(...q);
 return chart(c)};
const heaven=rnd=>{const W=1440,Hh=300,[c,x]=cv(W,Hh),P=CARD.paint,Y=e=>Math.sqrt(clamp(e,0,1.5707)/1.5707)*Hh,band=(a,e,la,le,t,col,al)=>{for(const o of[-W,0,W]){x.save();x.translate((a/6.28318+.5)*W+o,Y(e));x.rotate(t);x.fillStyle=css(P[col],al);x.beginPath();for(let i=0;i<=30;i++){const g=i/30*6.283,r=1+.20*noise(Math.cos(g)*1.5+a*3,Math.sin(g)*1.5+e*9)+.10*noise(Math.cos(g)*6+e,Math.sin(g)*6+a);x.lineTo(Math.cos(g)*la/6.28318*W*r,Math.sin(g)*Math.max(2,(Y(e+le)-Y(Math.max(0,e-le)))/2)*r)}x.fill();x.restore()}};
 x.fillStyle=css(P.white);x.fillRect(0,0,W,Hh);const set=[['cream','white','white','white'],['lav','lav2','cream','pale'],['amber','lav','lav2','white']];for(let i=0;i<230;i++){const e=.02+1.5*rnd()*rnd(),g=set[i<110?0:i<190?1:2];band(rnd()*6.283-3.1416,e,(.18+.5*rnd())*(1+e),(.012+.05*rnd())*(1+1.4*e),(rnd()-.5)*.10,g[Math.floor(rnd()*4)],.85)}
 const sk=(X,y,rx,ry,col,t=0)=>{const a=Math.atan((X-500)/F);band(a,Math.atan((HZ-y)/F*Math.cos(a)),rx/F,ry/F,t,col,.96)};
 for(const q of[[500,50,640,80,'white'],[250,42,230,12,'cream'],[560,50,260,16,'pale'],[640,90,120,16,'cream'],[330,92,120,20,'white'],[820,30,200,12,'pale'],[930,45,110,14,'white'],[110,12,160,15,'lav'],[40,32,90,8,'lav2'],[330,20,130,9,'lav2'],[240,58,110,7,'straw'],[440,64,90,7,'pale'],[720,4,300,9,'amber'],[560,8,110,8,'amber2'],[900,10,170,8,'amber'],[690,22,150,6,'pale'],[300,-30,330,22,'lav'],[820,-34,330,26,'amber2'],[500,-80,420,24,'white']])sk(...q);return chart(c,true)};
const coats=()=>{const d=new Uint8Array(5*9*4);'LMR'.split('').forEach((n,h)=>{for(let u=0;u<3;u++)for(let t=0;t<5;t++)d.set([...CARD.coat[n][t][u].map(v=>v*255),255],((h*3+u)*5+t)*4)});const t=new THREE.DataTexture(d,5,9);t.minFilter=t.magFilter=THREE.LinearFilter;t.needsUpdate=true;return t};

export default async function(R,step){await step(.05);
 const w=new Print(R,{fov:FOV,ratio:1000/H,shift:SH,eye:E}),U=w.U,rnd=RNG(1911);
 RT=R0.map((_,i)=>Float32Array.from({length:NA},(_,j)=>ridge(i,j/NA*2*Math.PI)));solve();const X={uHill:{value:hills(RNG(4))},uMead:{value:meadow(RNG(9))},uSkyT:{value:heaven(RNG(6))},uCoatT:{value:coats()},uSunD:{value:new THREE.Vector3(-.42,.82,.38).normalize()}};await step(.2);
 w.mesh(new THREE.SphereGeometry(900,64,32),w.mat(DV,SKY_F,X)).renderOrder=3; // last: only where nothing stands in front
 // ---- land: rings around the spot, close together where a ridge is
 {const rs=[[0,0]];for(let r=.25;r<R0[0];r+=.17)rs.push([r,0]);rs.push([R0[0],0]);for(let i=0;i<4;i++)for(let q=0;q<=46;q++){const t=q/46;rs.push([R0[i]+(R0[i+1]-R0[i])*(1-(1-t)**1.25),i+1])}for(const d of[0,3,10,30,80])rs.push([R0[4]+d,5]);const M=512,n=rs.length,pos=new Float32Array(n*(M+1)*3),aL=new Float32Array(n*(M+1)*4),ix=[],top=new Float32Array(M+1).fill(-9);
  for(let j=0;j<n;j++)for(let i=0;i<=M;i++){const a=i/M*2*Math.PI,[r,q]=rs[j],x=Math.sin(a)*r,z=-Math.cos(a)*r,y=land(x,z),e=(j*(M+1)+i);pos.set([x,y,z],e*3);const lo=q?R0[q-1]:0,fst=j&&rs[j-1][1]!==q,m=r>1.5?(y-E)/r:-9,vis=fst?0:clamp(1+(m-top[i])/.02);top[i]=Math.max(top[i],m);const ga=(rid(Math.max(0,q-1),a+.02)-rid(Math.max(0,q-1),a-.02))/.04,gb=(rid(Math.min(4,q),a+.02)-rid(Math.min(4,q),a-.02))/.04,tt=q>4?1:clamp((r-lo)/(R0[q]-lo));aL.set([q,tt,Math.atan(mix(ga,gb,tt)),a>Math.PI?a-2*Math.PI:a],e*4);if(i<M&&j<n-1&&rs[j+1][1]===q)ix.push(e,e+1,e+M+1,e+1,e+M+2,e+M+1)}
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(pos,3));g.setAttribute('aL',new THREE.BufferAttribute(aL,4));g.setIndex(ix);g.computeVertexNormals();{const N=g.attributes.normal;for(let j=0;j<n;j++){const a=j*(M+1),b=a+M;for(let c=0;c<3;c++){const v=(N.array[a*3+c]+N.array[b*3+c])/2;N.array[a*3+c]=N.array[b*3+c]=v}}}w.mesh(g,w.mat(TV,TF,X)).renderOrder=2}
 await step(.4);
 // ---- stones and bushes
 const thing=(L,c,dk,keep,o={})=>{const f=p=>{let d=1e9;for(const q of L){const e=q(p),h=Math.max(.06-Math.abs(d-e),0)/.06;d=Math.min(d,e)-h*h*.015}return d+(o.rough||0)*noise(p[0]*(o.fq||5),p[1]*(o.fq||5),p[2]*(o.fq||5))};return[f,c,dk,keep,o]};
 w.things=thing;
 stones({w,X,at,land,SV,SF,rnd,E,R0});await step(.5);
 // ---- the horses
  const blocks=[],put=(A,pick,anim,tone=[1,1,0,1],m)=>{const h=animal(A),M=m||new THREE.Matrix4();const fw=V.cross(h.side,[0,1,0]),u={...X,uPiv:{value:new THREE.Vector3(...h.pivot)},uAx:{value:new THREE.Vector3(...h.axis)},uSide:{value:new THREE.Vector3(...h.side)},uRoot:{value:new THREE.Vector3(...h.root)},uFwd:{value:new THREE.Vector3(...fw)},uFw:{value:new THREE.Vector3(...fw)},uAnim:{value:new THREE.Vector4(...anim)}},T=z=>({uTone:{value:new THREE.Vector4(tone[0],tone[1],z,tone[3])},uCt:{value:-1},uGy:{value:0}}),p=(g,z)=>{g.computeBoundingSphere();g.boundingSphere.radius+=.45;const q=w.mesh(g,w.mat(BV,BF,{...u,...T(z)},O.clay?{defines:{CLAY:1}}:{}),true);q.matrixAutoUpdate=false;q.matrix.copy(M);q.matrixWorld.copy(M)};
  p(h.body,0);for(const g of h.hair)p(g,1);for(const g of h.eyes)p(g,1);const v=new THREE.Vector3(),b=(j,r)=>{v.set(j[0],j[1],j[2]).applyMatrix4(M);blocks.push([v.x,v.z,r])};const J=A.J;b(J.pelvis,.34);b(J.barrel,.34);b(J.ribs,.34);b(J.chest,.30);if(J.head)b(J.head.brow,.2);return h};
 const HD=await herd('marc_horses.bin.gz');/* the first locks of the grazing horse would stand up on its withers */for(const p of HD.parts)if(p.h==='R'&&p.kind==='mane'){const I=p.g.index.array,P=p.g.attributes.position.array,o=[];for(let i=0;i<I.length;i+=3)if(!(P[I[i]*3+1]>1.585&&P[I[i]*3]>.66))o.push(I[i],I[i+1],I[i+2]);p.g.setIndex(o)}/* the folds are worked out per piece; where two pieces meet that leaves a row of dots: smooth it along the skin */for(const p of HD.parts)if(p.kind!=='mane'&&p.kind!=='tail'){const K=p.g.attributes.aK,I=p.g.index.array,n=K.count,A=new Float32Array(n),S=new Float32Array(n),C=new Float32Array(n);for(const ch of[0,1]){for(let i=0;i<n;i++)A[i]=K.array[i*4+ch];for(let k=0;k<5;k++){S.fill(0);C.fill(0);for(let i=0;i<I.length;i+=3)for(let e=0;e<3;e++){const a=I[i+e],b=I[i+(e+1)%3];S[a]+=A[b];S[b]+=A[a];C[a]++;C[b]++}for(let i=0;i<n;i++)if(C[i])A[i]=.35*A[i]+.65*S[i]/C[i]}for(let i=0;i<n;i++)K.array[i*4+ch]=A[i]}}await step(.62);
 const horse=(name,pick,anim,tone=[1,1,0,1],m,rad=[.30,.33,.33,.28])=>{const v=HD.pivot[name],M=m||new THREE.Matrix4(),nz=q=>{const l=Math.hypot(...q)||1;return q.map(x=>x/l)},hx=nz(V.cross(V.sub(v.poll,v.p),v.crest)),fw=V.cross([0,1,0],v.side).map(x=>-x),X3=q=>new THREE.Vector3(...q),u={...X,uPiv:{value:X3(v.p)},uAx:{value:X3(hx)},uSide:{value:X3(v.side)},uRoot:{value:X3([0,0,0])},uFwd:{value:X3(fw)},uFw:{value:X3(fw)},uAnim:{value:new THREE.Vector4(...anim)},uED:{value:X3(v.D)},uEU:{value:X3(v.U)},uEye:{value:HD.eyes[name].slice(0,2).map(e=>new THREE.Vector4(e[0],e[1],e[2],e[3]))},uCt:{value:pick[0]?0:pick[1]?1:pick[2]?2:-1},uGy:{value:v.at&&v.at.length?v.at[1][1]-1.2:0}},A=(g,hair,fine)=>{g.computeBoundingSphere();g.boundingSphere.radius+=.45;const q=w.mesh(g,w.mat(BV,BF,{...u,uHair:{value:hair},uTone:{value:new THREE.Vector4(tone[0],tone[1],hair,tone[3])}},{defines:{HERD:1,...(fine>1?{EYE:1}:{}),...(O.clay?{CLAY:1}:{})}}),true);q.matrixAutoUpdate=false;q.matrix.copy(M);q.matrixWorld.copy(M)};
  for(const p of HD.parts)if(p.h===name){A(p.g,p.kind==='mane'||p.kind==='tail'?1:0,1)}
  for(const e of HD.eyes[name]){const E2=HD.eyes[name],ou=nz(V.sub(e,E2[e===E2[0]?1:0])),hl=nz([0,1,2].map(k=>ou[k]*1.+v.U[k]*.30-v.D[k]*.22+[-.1,.25,.1][k]));for(const[r,big]of[[e[3],1],[e[3]*.13,0]]){const g=new THREE.SphereGeometry(r,big?40:10,big?30:8),n=g.attributes.position.count,h=hl.map(x=>x*e[3]*.93*(1-big)),P=g.attributes.position.array,col=new Float32Array(n*3);for(let i=0;i<n;i++){const q=[P[i*3]/r,P[i*3+1]/r,P[i*3+2]/r],a=V.dot(q,v.D),b=V.dot(q,v.U),t=V.dot(q,ou),pu=Math.hypot(a/.40,b/.20),ir=Math.hypot(a,b*1.1),c=!big?[.93,.92,.90]:t<0||ir>.74?[.20,.11,.10]:pu<1?[.05,.035,.05]:[.13-.05*b,.10-.04*b,.15];col.set(c,i*3)}g.translate(e[0]+h[0],e[1]+h[1],e[2]+h[2]);g.setAttribute('aD',new THREE.BufferAttribute(new Float32Array(n*3).map((_,i)=>(e[4+i%3]||0)/.16),3));g.setAttribute('aC',new THREE.BufferAttribute(col,3));g.setAttribute('aK',new THREE.BufferAttribute(new Float32Array(n*4).map((_,i)=>i%4===1?1:0),4));A(g,1,2)}}
  const q=new THREE.Vector3();for(const c of v.at||[]){q.set(...c).applyMatrix4(M);blocks.push([q.x,q.z,c[3]||.33])}};
 const front=O.front??1;if(!O.only||O.only==='L')horse('L',[1,0,0],[.05,.05,1,.1],[front,1,0,1]);if(!O.only||O.only==='M')horse('M',[0,1,0],[.04,.06,1,.5],[front,1,0,1]);if(!O.only||O.only==='R')horse('R',[0,0,1],[.05,.03,1,.8],[front,1,0,1]);await step(.74);
 await step(.86);
 if(!O.only)others({w,X,put,horse,land,V,blocks,rnd,SV,SF,at,OR,OL,RD,PL,PV,NV,WH,GR});await step(.97);
 {const g=new THREE.PlaneGeometry(2,2),uO={value:1},m=w.mesh(g,w.mat(OV,OF,{uPrint:{value:X.uHill.value},uOpen:uO},{transparent:true,depthTest:false,depthWrite:false}));m.renderOrder=99;const im=new Image();im.onload=()=>{m.material.uniforms.uPrint.value=tex(im)};im.src=(globalThis.IMAGES||{}).marc||'/paintings/marc.jpg';await im.decode().catch(()=>{});w.anim.push((t,dt,cam)=>{m.visible=U.uRun.value<.996;uO.value=Math.tan(FOV*Math.PI/360)/Math.tan(cam.fov*Math.PI/360)})}
 await step(1);
 return{world:w,ground:land,start:{x:0,z:0,yaw:0,pitch:0,eye:E-land(0,0)},eye:1.65,fov:FOV,wide:58,nod:.1,shift:SH,mark:1,far:1500,radius:44,blocks,speed:2.2,name:'marc',dry:true,solid:true,free:()=>true}}
