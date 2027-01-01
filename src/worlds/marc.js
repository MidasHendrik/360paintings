// Franz Marc, Grazing Horses IV (The Red Horses), 1911. Metres. The maker looks towards -z.
// Every joint of the three horses has its place in the painting and a distance, so the bodies fall exactly on the painted ones. The hills are land: their ridges lie on his ridges.
import{RNG,V,clamp,mix,smooth,noise}from'../util.js';import{Print,THREE,COMMON,tex}from'../print.js';import{load}from'../stage.js';import{animal}from'../horse.js';import{herd}from'../herd.js';import{stones,others}from'./marc_things.js';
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

// ---- paint
const PAINT=/*glsl*/`uniform float uOwn;uniform sampler2D uPlate,uFront,uMask,uLand,uCoat;
vec3 hand(sampler2D t,vec3 p,vec3 n,float s){vec3 w=pow(abs(n),vec3(4.));w/=w.x+w.y+w.z;return(texture(t,p.zy*s).rgb*w.x+texture(t,p.xz*s).rgb*w.y+texture(t,p.xy*s).rgb*w.z-.502)/2.2;}
float n3(vec3 p){return vn(p.xy+p.z*1.7)*.5+vn(p.zy*1.1+p.x*1.3+9.)*.5;}
// a soft edge that is rubbed, not blurred: the brush leaves ragged ends
// the painting, and mirrored a little further than its edges
float reach(vec3 s){float a=smoothstep(2.6,.3,distance(cameraPosition,uSp)),b=s.z>9.?1.:a;return smoothstep(.02,.1,s.z)*(1.-smoothstep(mix(-.03,.10,b),mix(.05,.30,b),max(max(-s.x,s.x-1.),max(-s.y*(b>.2?5.:1.),s.y-1.))+.08*(vn(s.xy*9.)-.5)));}
vec2 fold(vec2 p){p=mod(p,2.);return mix(p,2.-p,step(1.,p));}
uniform sampler2D uD1,uD2;
// what stood in front of it when he looked: that paint belongs to something else
// the paint belongs to what stands in front, also a little beside its edge: the model never fits the outline to the last hair
float front(sampler2D t,vec3 s,float b,vec2 r){float q=9e9;for(int i=0;i<6;i++){float a=float(i)*1.047;float v=texture(t,s.xy+vec2(cos(a),sin(a)*1.527)*r*(i%2==0?1.:.5)).r;if(v>0.)q=min(q,v);}return smoothstep(b*2.,b,s.z-q);}
float seen(sampler2D t,vec3 s,float b){if(s.x<0.||s.x>1.||s.y<0.||s.y>1.)return 1.;float q=texture(t,s.xy).r;return q<=0.?1.:smoothstep(b*2.,b,s.z-q);}
float rub(float x,float w,float n){return smoothstep(-w,w,x+(n-.5)*w*2.4);}
`;
const TV=/*glsl*/`${COMMON}in vec4 aL;out vec3 vP,vN;out vec4 vL;void main(){vP=position;vN=normal;vL=aL;gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);}`;
// aL: ridge number, way from ridge to ridge 0..1, can it be seen from the spot, direction
const TF=/*glsl*/`${COMMON}${PAINT}in vec3 vP,vN;in vec4 vL;out vec4 o;
void fam(float k,out vec3 a,out vec3 b,out vec3 c){if(k<1.){a=vec3(.10,.25,.17);b=vec3(.36,.53,.38);c=vec3(.78,.79,.55);}else if(k<2.){a=vec3(.11,.26,.25);b=vec3(.35,.52,.49);c=vec3(.70,.74,.68);}else if(k<3.){a=vec3(.74,.55,.20);b=vec3(.90,.75,.24);c=vec3(.92,.87,.63);}else if(k<4.){a=vec3(.62,.29,.33);b=vec3(.80,.57,.58);c=vec3(.88,.79,.80);}else if(k<5.){a=vec3(.31,.36,.60);b=vec3(.56,.57,.74);c=vec3(.80,.77,.82);}else{a=vec3(.63,.72,.30);b=vec3(.66,.67,.16);c=vec3(.90,.80,.35);}}
void main(){vec3 s=spot(vP),n=normalize(vN);float d=distance(vP,cameraPosition),k=floor(vL.x+.5),t=vL.y;vec2 q=vP.xz;float L=length(q),sc=mix(.9,.16,smoothstep(6.,45.,L));vec2 w=q*sc;float nn=vn(w*vec2(.9,2.1)+k*7.)*.6+vn(w*4.3+3.)*.4;
 // his own paint, where he saw it
 float fa=dot(n,normalize(uSp-vP)),in_=reach(s)*smoothstep(.15,.85,vL.z+.4*(nn-.5))*(k>1.5?smoothstep(-.10,-.02,fa):smoothstep(.03,.13,fa))*seen(uD2,s,.35);float sp=atSpot();if(k>.5){vec3 hm=textureLod(uMask,s.xy,4.5).rgb;in_*=1.-smoothstep(.30,.55,max(hm.r,max(hm.g,hm.b))+.10*(nn-.5));}in_=max(in_,sp*reach(s));
 float zone=length((q-vec2(1.05,-3.0))/vec2(1.75,.85))+.7*(vn(q*2.1+5.)-.5)+.5*(nn-.5),st2=smoothstep(1.02,.90,zone)*step(k,.5)*(1.-sp);float zw=smoothstep(1.02,.90,zone)*step(k,.5);in_*=1.-st2;
 in_*=uOwn;vec3 pp=texture(uPlate,fold(s.xy)).rgb,h1_=(texture(uLand,q*mix(.42,.05,smoothstep(8.,60.,L))).rgb-.502)/2.2,h2_=h1_; vec3 c=pp;if(in_<.99){
 if(k<.5){ // the meadow: orange earth, yellow, green, dark under the ridge
  float g=vn(q*.45+2.)*.6+vn(q*1.1+9.)*.4,h=t;vec3 oe=vec3(.83,.42,.10),ye=vec3(.905,.725,.06),lg=vec3(.755,.725,.15),gr=vec3(.52,.58,.21),dg=vec3(.13,.25,.14);
  float v=g*.85+h*.50-.17-.42*exp(-(pow(q.x+.9,2.)/2.4+pow(q.y+2.5,2.)/1.3));c=mix(oe,ye,rub(v-.30,.10,nn));c=mix(c,lg,rub(v-.50,.09,nn));c=mix(c,gr,rub(v-.72,.09,nn));c=mix(c,dg,rub(max(v-.92,h-.90),.07,nn));
  float st=vn(vec2(q.x*.55+q.y*.2,q.y*2.4-q.x*.5)+31.)+.25*(nn-.5);c=mix(c,vec3(.56,.60,.77),rub(st-.90,.05,nn)*step(h,.8)*.8);}
 else{vec2 g=normalize(q)*(3.2+k*.7)+vec2(1.3,2.1)*t;float f1=vn(g+k*11.3)+.16*(nn-.5),f2=vn(g*1.6+k*5.1+30.)+.16*(nn-.5),f3=vn(g*3.1+k*3.3+60.)+.2*(nn-.5);float i1=k<1.5?0.:k<2.5?1.:k<3.5?2.:k<4.5?0.:3.,i2=k<1.5?3.:k<2.5?2.:k<3.5?1.:k<4.5?1.:4.,i3=k<1.5?4.:k<2.5?3.:k<3.5?4.:k<4.5?3.:1.;vec3 A,B,C,A2,B2,C2;fam(i1+.5,A,B,C);
  float w2=smoothstep(.50,.66,f1),w3=smoothstep(.58,.70,f2);fam(i2+.5,A2,B2,C2);A=mix(A,A2,w2);B=mix(B,B2,w2);C=mix(C,C2,w2);fam(i3+.5,A2,B2,C2);A=mix(A,A2,w3*.7);B=mix(B,B2,w3);C=mix(C,C2,w3);
  float u=t+.10*(nn-.5)+.16*(f3-.5);c=mix(C,B,smoothstep(.42,.80,u));c=mix(c,A,smoothstep(.82,.985,t+.10*(nn-.5)));c=mix(c,vec3(.92,.88,.70),rub(.44-u,.14,nn)*.65);c=mix(c,mix(c,vec3(.80,.76,.80),.55),smoothstep(.50,.72,vn(g*2.3+k*2.1+90.)));c=mix(c,mix(B,vec3(.85,.62,.62),.6),rub(f3-.74,.05,nn)*.6*step(t,.85));
  if(k>4.5)c=mix(c,vec3(.89,.88,.80),.22);}
 c+=h1_*(1.-.4*smoothstep(8.,60.,L))*.9;
 c=mix(c,mix(vec3(.47,.52,.68),vec3(.62,.65,.80),nn)+h2_*.9,zw);c=mix(c,pp,in_);}o=vec4(grow(c,s),1.);}`;
const BV=/*glsl*/`${COMMON}in vec3 aC;in vec4 aK;out vec3 vP,vN,vR,vC;out vec4 vK;uniform vec3 uPiv,uAx,uSide,uRoot,uFwd;uniform vec4 uAnim; // nod, swing, tail, phase
#ifdef HERD
uniform float uHair;out vec2 vF;in vec3 aD;out vec3 vS; // aD: how far his outline lies from the real horse. Only his paint follows it, never the body
#endif
vec3 turn(vec3 p,vec3 k,float a){float c=cos(a),s=sin(a);return p*c+cross(k,p)*s+k*dot(k,p)*(1.-c);}
void main(){vR=position;vC=aC;vK=aK;vec3 p=position,n=normal;
#ifdef HERD
 vS=position+aD*.16;vF=aK.xy;vK=vec4(0.,aK.z,uHair>.5?aK.w:0.,uHair>.5?0.:aK.w);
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
const BF=/*glsl*/`${COMMON}${PAINT}in vec3 vP,vN,vR,vC;in vec4 vK;out vec4 o;uniform vec3 uPick;uniform vec3 uFw;uniform vec4 uTone;
#ifdef HERD
in vec2 vF;in vec3 vS;uniform float uKeep2,uKeep2s;
#else
#define vS vR
#endif
 // front paint 0..1, strength of light, hair, size
void main(){vec3 n=normalize(vN),v=normalize(cameraPosition-vP),r=vR*uTone.w;
#ifdef CLAY
 {float d=max(0.,dot(n,normalize(vec3(-.5,.8,.4))))*.62+.30+.12*n.y;o=vec4(vec3(.80,.78,.74)*d,1.);return;}
#endif
float nn=n3(r*7.),W=0.;vec3 pp=vec3(0.),hc=hand(uCoat,r,n,.55);if(uTone.x>.0){vec3 s=spot(vS);float f=dot(n,normalize(uSp-vR)),sd=(dot(texture(uMask,s.xy).rgb,uPick)-.5)*85.;pp=texture(uFront,s.xy).rgb;W=uTone.x*smoothstep(-1.,3.,sd)*max(atSpot()*step(-.1,f),smoothstep(.10,.34,f+(nn-.5)*.12))*seen(uD1,s,.045);
#ifdef HERD
 if(uTone.z>.5)W*=1.-smoothstep(.12,.24,pp.r-pp.b)*smoothstep(.50,.60,pp.r)*(1.-atSpot()); // his skin is not on their hair
 if(uTone.z<.5)W*=1.-smoothstep(.13,.27,distance(pp,vC)); // off the spot only the paint that belongs to the coat: no painted outline, mane or tail on the skin
 if(uTone.z<.5&&W>0.)W*=front(uD1,s,.10,vec2(.0030+.015*nn));
 W*=mix(uKeep2,1.,smoothstep(2.6,.4,distance(cameraPosition,uSp)));
#endif
}
 vec3 c=pp;if(W<.99){float mm=n3(r*2.3+4.),up=n.y*.62+dot(n,normalize(vec3(-.45,.2,.75)))*.38;vec3 b=vC;c=vC;float lum=dot(b,vec3(.3,.6,.1));
 if(uTone.z<.5){float li=up*1.15+.45*(mm-.5)+.30*(nn-.5);
  vec3 lt=b+vec3(.070,.135,.115)*(1.2-lum),dk=b*vec3(.80,.64,.74);c=mix(c,lt,rub(li-.46,.16,nn)*.85*uTone.y);c=mix(c,dk,rub(-.18-li,.20,nn)*.85*uTone.y);
  // warm yellow places in the coat, a pale rim beside every fold, a dark violet line in it
  float w=rub(n3(r*1.7+13.)-.70,.05,nn)*step(.35,b.r)*step(b.b,.3);c=mix(c,vec3(.90,.55,.12),w*.75);
  
#ifdef HERD
  // light on what is round, violet in what is hollow, and beside a deep fold the pale edge that he always gives it
  float hol=vF.x+(nn-.5)*.08,rd=(vF.y-.5)*2.+(nn-.5)*.10;c=mix(c,lt+vec3(.03,.03,.02),smoothstep(.10,.55,rd)*.55);c=mix(c,mix(b,vec3(.95,.80,.72),.45),smoothstep(.62,.70,hol)*smoothstep(.86,.76,hol)*.38*step(.3,b.r));c=mix(c,b*vec3(.66,.48,.60)+vec3(.02,.0,.045),smoothstep(.74,.22,hol)*.62);c=mix(c,b*vec3(.55,.42,.62)+vec3(.02,.01,.05),smoothstep(-.45,-1.15,rd)*.45);
#endif
  float cr=vK.x+(nn-.5)*.6,lose=smoothstep(.42,.62,n3(r*2.6+40.));c=mix(c,dk,smoothstep(.25,.9,cr)*.45);c=mix(c,b*vec3(.60,.48,.62),smoothstep(.80,.95,cr)*.5*lose);
  // long soft strokes along the body, light over dark
  float ax=dot(r,uFw),az=dot(r,vec3(-uFw.z,0.,uFw.x)),sa=vn(vec2(ax*1.3+r.y*1.9+az*1.5,r.y*3.4-ax*1.6+az*2.1+2.*mm))*.6+vn(vec2(ax*4.+r.y*7.+az*5.,r.y*13.-ax*9.+az*8.))*.4,sb=vn(vec2(ax*1.7-az*2.3+7.,r.y*2.6+ax*1.1-az*1.9+mm))*.65+vn(vec2(ax*7.-r.y*9.+az*6.,r.y*11.+ax*8.-az*7.+3.))*.35;c=mix(c,lt*1.02,smoothstep(.48,.78,sa)*.55);c=mix(c,dk*vec3(1.02,.96,.96),smoothstep(.50,.80,sb)*.45);}
 else{float st=vn(vec2(dot(r,vec3(17.,3.,13.)),dot(r,vec3(2.,6.,3.))));c=mix(b,b*1.0+vec3(.17,.11,.22),rub(up*.5+st-.72,.13,nn)*.8);c=mix(c,b*.62,rub(-.2-up*.6+(st-.5),.2,nn)*.7);
#ifdef EYE
  c=b;W=0.;
#elif defined(HERD)
  c=b;float rd=(vF.y-.5)*2.;c=mix(c,b*1.15+vec3(.15,.10,.19),smoothstep(.05,.65,rd+.25*up+.2*(nn-.5))*.62);c=mix(c,b*.52,smoothstep(.72,.30,vF.x+.1*(nn-.5))*.8);c=mix(c,b*.55,smoothstep(-.05,-.5,rd)*.7);
#endif
}
 c+=hc*.9;c=mix(c,pp,W);}
 // the outline: a thin rubbed line of violet
 float rim=1.-abs(dot(n,v)),dd=distance(vP,cameraPosition);c=mix(c,mix(vec3(.42,.27,.38),c*.55,.35),smoothstep(.80,.97,rim+(nn-.5)*.14)*.62*(1.-W));
#ifdef HERD
 {float k=atSpot()*uKeep2s;if(k>0.){vec2 q=spot(vP).xy;vec3 mk=texture(uMask,q).rgb;c=mix(c,texture(uFront,q).rgb,smoothstep(.42,.58,max(mk.r,max(mk.g,mk.b)))*k*step(0.,q.x)*step(q.x,1.)*step(0.,q.y)*step(q.y,1.));}}
#endif
 o=vec4(grow(c,spot(vP)),1.);}`;
const DV=/*glsl*/`${COMMON}out vec3 vP;void main(){vP=position;gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);}`;
const SKY_F=/*glsl*/`${COMMON}${PAINT}in vec3 vP;out vec4 o;uniform sampler2D uSky;void main(){vec3 s=spot(vP),r=normalize(vP-uSp);float a=atan(r.x,-r.z),el=asin(clamp(r.y,-1.,1.));vec2 q=vec2(a*2.2,el*9.);float n=vn(vec2(cos(a)*2.2,sin(a)*2.2)+el*5.)*.6+vn(vec2(cos(a)*6.,sin(a)*6.)+el*vec2(9.,21.))*.4,m=vn(vec2(cos(a),sin(a))*1.4+el*2.+7.),nn=vn(vec2(cos(a)*13.+el*7.,sin(a)*13.+el*60.));
 vec3 wh=vec3(.915,.905,.860),ye=vec3(.93,.84,.52),am=vec3(.92,.68,.12),bl=vec3(.52,.58,.78),li=vec3(.74,.68,.78);vec3 c=mix(wh,ye,rub(n-.55,.12,nn)*.8);float h=el-.16-.10*(m-.5);vec3 top=mix(am,mix(bl,li,rub(n-.52,.12,nn)),rub(m-.40,.07,nn));c=mix(c,mix(top,ye,.25),rub(h,.05,nn)*(1.-rub(h-.09-.08*n,.06,nn)));c=mix(c,mix(bl,wh,.45),rub(m*.6+n*.4-.56,.09,nn)*smoothstep(.2,.45,el)*.8);c=mix(c,mix(wh,ye,.4),rub(el-.42-.2*(n-.5),.08,nn)*.8);c=mix(c,mix(bl,li,.4),rub(el-.75-.3*(m-.5),.12,nn)*.7);
 vec3 hn=normalize(vec3(r.x,.001,r.z));c+=(texture(uLand,vec2(a*1.27,el*1.6)).rgb-.502)/2.2;float in_=inside(s),e=min(min(s.x,1.-s.x),1.-s.y);c=mix(c,texture(uSky,fold(s.xy)).rgb,reach(vec3(s.x,min(s.y,.9)+max(0.,s.y-1.)*1.6,s.z))*step(.0,s.y));o=vec4(grow(c,s),1.);}`;
// bushes, trees, stones
const SV=/*glsl*/`${COMMON}in vec3 aC,aD;out vec3 vP,vN,vC,vD;void main(){vec4 w=modelMatrix*vec4(position,1.);vP=w.xyz;vN=normalize(mat3(modelMatrix)*normal);vC=aC;vD=aD;gl_Position=projectionMatrix*viewMatrix*w;}`;
const SF=/*glsl*/`${COMMON}${PAINT}in vec3 vP,vN,vC,vD;out vec4 o;uniform vec4 uKeep;void main(){vec3 n=normalize(vN),v=normalize(cameraPosition-vP),s=spot(vP);vec3 r=vP*uKeep.y;float nn=n3(r*6.),mm=n3(r*1.6);float li=n.y+.5*(mm-.5);vec3 c=mix(vD,vC,rub(li-uKeep.z,.20,nn));c=mix(c,vC+vec3(.12,.12,.08),rub(li-uKeep.z-.45,.14,nn)*.6);c+=hand(uLand,r,n,.5)*.9;
 float f=dot(n,normalize(uSp-vP));vec3 pt=texture(uPlate,fold(s.xy)).rgb;c=mix(c,pt,(uKeep.w>1.5?smoothstep(.66,.56,dot(pt,vec3(.3,.6,.1))):uKeep.w>.5?smoothstep(.02,.12,pt.b-pt.r):1.)*uKeep.x*reach(s)*max(atSpot(),smoothstep(.15,.42,f+(nn-.5)*.2)*seen(uD2,s,.12)));o=vec4(grow(c,s),1.);}`;
const OV=/*glsl*/`${COMMON}uniform float uOpen;out vec2 vS;void main(){vS=position.xy*.5+.5;gl_Position=vec4(position.xy*vec2(uCamS.y*uRes.y/uRes.x,1.)*uOpen,-1.,1.);}`;
const OF=/*glsl*/`${COMMON}in vec2 vS;out vec4 o;uniform sampler2D uPrint;void main(){float n=.55*vn(vS*vec2(7.,13.)+vS.yx*5.)+.45*vn(vS*vec2(34.,90.)),t=uRun*1.25-.12,a=1.-smoothstep(n-.07,n+.07,t);if(a<.02||uRun>.995)discard;o=vec4(texture(uPrint,vS).rgb,a);}`;

export default async function(R,step){await step(.03);const NM=['plate','front','mask','land','coat','sky'],I={};let k=0;await Promise.all(NM.map(async n=>{I[n]=await load(`marc_${n}.webp`);await step(.03+.2*++k/NM.length)}));
 const w=new Print(R,{fov:FOV,ratio:1000/H,shift:SH,eye:E}),U=w.U,rnd=RNG(1911),X={uPlate:{value:tex(I.plate)},uFront:{value:tex(I.front)},uMask:{value:tex(I.mask)},uLand:{value:tex(I.land,true)},uCoat:{value:tex(I.coat,true)},uSky:{value:tex(I.sky)},uD1:{value:null},uD2:{value:null},uOwn:{value:O.own?0:1}};
 RT=R0.map((_,i)=>Float32Array.from({length:NA},(_,j)=>ridge(i,j/NA*2*Math.PI)));solve();
 w.mesh(new THREE.SphereGeometry(900,64,32),w.mat(DV,SKY_F,X)).renderOrder=3; // last: only where nothing stands in front
 // ---- land: rings around the spot, close together where a ridge is
 {const rs=[[0,0]];for(let r=.25;r<R0[0];r+=.17)rs.push([r,0]);rs.push([R0[0],0]);for(let i=0;i<4;i++)for(let q=0;q<=46;q++){const t=q/46;rs.push([R0[i]+(R0[i+1]-R0[i])*(1-(1-t)**1.25),i+1])}for(const d of[0,3,10,30,80])rs.push([R0[4]+d,5]);const M=512,n=rs.length,pos=new Float32Array(n*(M+1)*3),aL=new Float32Array(n*(M+1)*4),ix=[],top=new Float32Array(M+1).fill(-9);
  for(let j=0;j<n;j++)for(let i=0;i<=M;i++){const a=i/M*2*Math.PI,[r,q]=rs[j],x=Math.sin(a)*r,z=-Math.cos(a)*r,y=land(x,z),e=(j*(M+1)+i);pos.set([x,y,z],e*3);const lo=q?R0[q-1]:0,fst=j&&rs[j-1][1]!==q,m=r>1.5?(y-E)/r:-9,vis=fst?0:clamp(1+(m-top[i])/.02);top[i]=Math.max(top[i],m);aL.set([q,q>4?1:clamp((r-lo)/(R0[q]-lo)),q>4?0:vis,a>Math.PI?a-2*Math.PI:a],e*4);if(i<M&&j<n-1&&rs[j+1][1]===q)ix.push(e,e+1,e+M+1,e+1,e+M+2,e+M+1)}
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(pos,3));g.setAttribute('aL',new THREE.BufferAttribute(aL,4));g.setIndex(ix);g.computeVertexNormals();{const N=g.attributes.normal;for(let j=0;j<n;j++){const a=j*(M+1),b=a+M;for(let c=0;c<3;c++){const v=(N.array[a*3+c]+N.array[b*3+c])/2;N.array[a*3+c]=N.array[b*3+c]=v}}}w.mesh(g,w.mat(TV,TF,X)).renderOrder=2}
 await step(.4);
 // ---- stones and bushes
 const thing=(L,c,dk,keep,o={})=>{const f=p=>{let d=1e9;for(const q of L){const e=q(p),h=Math.max(.06-Math.abs(d-e),0)/.06;d=Math.min(d,e)-h*h*.015}return d+(o.rough||0)*noise(p[0]*(o.fq||5),p[1]*(o.fq||5),p[2]*(o.fq||5))};return[f,c,dk,keep,o]};
 w.things=thing;
 stones({w,X,at,land,SV,SF,rnd,E,R0});await step(.5);
 const depth=name=>{const t=new THREE.WebGLRenderTarget(1200,786,{type:THREE.HalfFloatType,format:THREE.RGBAFormat,minFilter:THREE.NearestFilter,magFilter:THREE.NearestFilter,generateMipmaps:false}),sc=new THREE.Scene(),m=new THREE.ShaderMaterial({glslVersion:THREE.GLSL3,side:THREE.DoubleSide,vertexShader:'uniform vec3 uSp;uniform vec4 uCamS;in vec3 aD;out float d;void main(){vec3 r=(modelMatrix*vec4(position+aD*.16,1.)).xyz-uSp;d=-r.z;float z=max(d,.01);gl_Position=vec4(r.x/uCamS.y/uCamS.x,r.y/uCamS.x+uCamS.z*z,(d-20.)/20.*z*.5+z*.0,z);if(d<.05)gl_Position=vec4(9.,9.,9.,1.);}',fragmentShader:'precision highp float;in float d;out vec4 o;void main(){o=vec4(d);}',uniforms:{uSp:U.uSp,uCamS:U.uCamS}});return{shot(L){for(const g of L){const q=new THREE.Mesh(g,m);q.frustumCulled=false;sc.add(q)}const old=R.getRenderTarget(),c=new THREE.Color();R.getClearColor(c);const al=R.getClearAlpha();R.setRenderTarget(t);R.setClearColor(0,0);R.clear();R.render(sc,new THREE.Camera());R.setRenderTarget(old);R.setClearColor(c,al);X[name].value=t.texture;w.anim.push(()=>{for(const o of w.scene.children)if(o.material&&o.material.uniforms[name])o.material.uniforms[name].value=t.texture});m.dispose()}}},D1=depth('uD1'),D2=depth('uD2');D2.shot(w.front||[]);
 // ---- the horses
 const G3=[];
 const blocks=[],put=(A,pick,anim,tone=[1,1,0,1],m)=>{const h=animal(A),M=m||new THREE.Matrix4();if(!m)G3.push(h.body,...h.hair);const fw=V.cross(h.side,[0,1,0]),u={...X,uPick:{value:new THREE.Vector3(...pick)},uPiv:{value:new THREE.Vector3(...h.pivot)},uAx:{value:new THREE.Vector3(...h.axis)},uSide:{value:new THREE.Vector3(...h.side)},uRoot:{value:new THREE.Vector3(...h.root)},uFwd:{value:new THREE.Vector3(...fw)},uFw:{value:new THREE.Vector3(...fw)},uAnim:{value:new THREE.Vector4(...anim)}},T=z=>({uTone:{value:new THREE.Vector4(tone[0],tone[1],z,tone[3])}}),p=(g,z)=>{g.computeBoundingSphere();g.boundingSphere.radius+=.45;const q=w.mesh(g,w.mat(BV,BF,{...u,...T(z)},O.clay?{defines:{CLAY:1}}:{}),true);q.matrixAutoUpdate=false;q.matrix.copy(M);q.matrixWorld.copy(M)};
  p(h.body,0);for(const g of h.hair)p(g,1);for(const g of h.eyes)p(g,1);const v=new THREE.Vector3(),b=(j,r)=>{v.set(j[0],j[1],j[2]).applyMatrix4(M);blocks.push([v.x,v.z,r])};const J=A.J;b(J.pelvis,.34);b(J.barrel,.34);b(J.ribs,.34);b(J.chest,.30);if(J.head)b(J.head.brow,.2);return h};
 const HD=await herd('marc_horses.bin.gz');await step(.62);
 const horse=(name,pick,anim,tone=[1,1,0,1],m,rad=[.30,.33,.33,.28])=>{const v=HD.pivot[name],M=m||new THREE.Matrix4(),nz=q=>{const l=Math.hypot(...q)||1;return q.map(x=>x/l)},hx=nz(V.cross(V.sub(v.poll,v.p),v.crest)),fw=V.cross([0,1,0],v.side).map(x=>-x),X3=q=>new THREE.Vector3(...q),u={...X,uPick:{value:X3(pick)},uPiv:{value:X3(v.p)},uAx:{value:X3(hx)},uSide:{value:X3(v.side)},uRoot:{value:X3([0,0,0])},uFwd:{value:X3(fw)},uFw:{value:X3(fw)},uAnim:{value:new THREE.Vector4(...anim)},uKeep2:{value:O.keep??.18},uKeep2s:{value:O.spot??1}},A=(g,hair,fine)=>{g.computeBoundingSphere();g.boundingSphere.radius+=.45;const q=w.mesh(g,w.mat(BV,BF,{...u,uHair:{value:hair},uTone:{value:new THREE.Vector4(tone[0],tone[1],hair,tone[3])}},{defines:{HERD:1,...(fine>1?{EYE:1}:{}),...(O.clay?{CLAY:1}:{})}}),true);q.matrixAutoUpdate=false;q.matrix.copy(M);q.matrixWorld.copy(M)};
  for(const p of HD.parts)if(p.h===name){A(p.g,p.kind==='mane'||p.kind==='tail'?1:0,1);if(!m)G3.push(p.g)}
  for(const e of HD.eyes[name]){const E2=HD.eyes[name],ou=nz(V.sub(e,E2[e===E2[0]?1:0])),hl=nz([0,1,2].map(k=>ou[k]*1.+v.U[k]*.30-v.D[k]*.22+[-.1,.25,.1][k]));for(const[r,big]of[[e[3],1],[e[3]*.13,0]]){const g=new THREE.SphereGeometry(r,big?40:10,big?30:8),n=g.attributes.position.count,h=hl.map(x=>x*e[3]*.93*(1-big)),P=g.attributes.position.array,col=new Float32Array(n*3);for(let i=0;i<n;i++){const q=[P[i*3]/r,P[i*3+1]/r,P[i*3+2]/r],a=V.dot(q,v.D),b=V.dot(q,v.U),t=V.dot(q,ou),pu=Math.hypot(a/.40,b/.20),ir=Math.hypot(a,b*1.1),c=!big?[.93,.92,.90]:t<0||ir>.74?[.20,.11,.10]:pu<1?[.05,.035,.05]:[.36-.12*b,.19-.08*b,.11];col.set(c,i*3)}g.translate(e[0]+h[0],e[1]+h[1],e[2]+h[2]);g.setAttribute('aD',new THREE.BufferAttribute(new Float32Array(n*3).map((_,i)=>(e[4+i%3]||0)/.16),3));g.setAttribute('aC',new THREE.BufferAttribute(col,3));g.setAttribute('aK',new THREE.BufferAttribute(new Float32Array(n*4).map((_,i)=>i%4===1?1:0),4));A(g,1,2)}}
  const q=new THREE.Vector3();for(const c of v.at||[]){q.set(...c).applyMatrix4(M);blocks.push([q.x,q.z,c[3]||.33])}};
 const front=O.front??1;if(!O.only||O.only==='L')horse('L',[1,0,0],[.05,.05,1,.1],[front,1,0,1]);if(!O.only||O.only==='M')horse('M',[0,1,0],[.04,.06,1,.5],[front,1,0,1]);if(!O.only||O.only==='R')horse('R',[0,0,1],[.05,.03,1,.8],[front,1,0,1]);await step(.74);
 D1.shot(G3);await step(.86);
 if(!O.only)others({w,X,put,horse,land,V,blocks,rnd,SV,SF,at,OR,OL,RD,PL,PV,NV,WH,GR});await step(.97);
 {const g=new THREE.PlaneGeometry(2,2),uO={value:1},m=w.mesh(g,w.mat(OV,OF,{uPrint:{value:tex(I.full||I.plate)},uOpen:uO},{transparent:true,depthTest:false,depthWrite:false}));m.renderOrder=99;const im=new Image();im.onload=()=>{m.material.uniforms.uPrint.value=tex(im)};im.src=(globalThis.IMAGES||{}).marc||'/paintings/marc.jpg';await im.decode().catch(()=>{});w.anim.push((t,dt,cam)=>{m.visible=U.uRun.value<.996;uO.value=Math.tan(FOV*Math.PI/360)/Math.tan(cam.fov*Math.PI/360)})}
 await step(1);
 return{world:w,ground:land,start:{x:0,z:0,yaw:0,pitch:0,eye:E-land(0,0)},eye:1.65,fov:FOV,wide:58,nod:.1,shift:SH,mark:1,far:1500,radius:44,blocks,speed:2.2,name:'marc',dry:true,solid:true,free:()=>true}}
