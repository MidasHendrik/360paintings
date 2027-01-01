/* The flesh on the skeleton. Every measure is written down for the horse that stands square (see skeleton.mjs) and travels with the bone it lies on.
   First the large forms as cross sections (trunk, neck, four legs), then the muscles and tendons, only as far as they show through the skin. */
import*as B from'./body.mjs';import{pose,NECK}from'./skeleton.mjs';
const{add,sub,mul,norm,cross,dot,len,lerp,cap,ell,tube,loft,Skin,clamp,mix,smooth}=B;
const orth=(f,d)=>norm(add(f,d,-dot(f,d)));
// a muscle: thin at its ends, thickest at m of its way
export const spindle=(A,C,r0,rm,r1,m=.45)=>{const ux=C[0]-A[0],uy=C[1]-A[1],uz=C[2]-A[2],l=ux*ux+uy*uy+uz*uz;return{d:(X,Y,Z)=>{const x=X-A[0],y=Y-A[1],z=Z-A[2],t=clamp((x*ux+y*uy+z*uz)/l),u=t<m?t/m:(1-t)/(1-m),p=x-ux*t,q=y-uy*t,r=z-uz*t;return Math.sqrt(p*p+q*q+r*r)-mix(t<m?r0:r1,rm,u*u*(3-2*u))},c:lerp(A,C,.5),r:Math.sqrt(l)/2+rm}};
// trunk: x, top, bottom, half width, height of the widest place, how square above and below
export const TRUNK=[[-1.655,1.345,1.245,.045,1.30],[-1.610,1.400,1.150,.115,1.275],[-1.50,1.462,1.060,.195,1.235],[-1.36,1.532,1.010,.250,1.255,1.9,2],[-1.20,1.574,.975,.266,1.275,1.95,2],[-1.05,1.566,.940,.258,1.250,1.9,2],[-.92,1.534,.908,.270,1.180,1.95,2.1],[-.75,1.512,.874,.285,1.130,1.95,2.1],[-.60,1.530,.856,.274,1.115,1.7,2.1],[-.47,1.578,.850,.240,1.105,1.50,2.05],[-.36,1.588,.858,.208,1.105,1.45,2],[-.22,1.535,.880,.192,1.095,1.45,2],[-.09,1.400,.915,.172,1.085,1.8,2],[.005,1.275,.965,.128,1.08],[.040,1.195,1.005,.085,1.08],[.062,1.140,1.045,.045,1.08],[.074,1.098,1.082,.008,1.09]];
// legs: place of the section, half depth forwards and backwards, half width, bone(s) it lies on
const FORE=[[-.190,1.150,.085,.045,.050,.030,[0]],[-.215,1.060,.118,.135,.126,.070,[0,1]],[-.250,.930,.147,.098,.106,.072,[1,2]],[-.250,.820,.149,.076,.076,.060,[2]],[-.248,.700,.150,.056,.056,.048,[2]],[-.247,.590,.150,.042,.042,.038,[2]],[-.247,.530,.150,.044,.040,.042,[2]],[-.247,.480,.150,.046,.044,.045,[2,3]],[-.248,.432,.150,.037,.040,.037,[3]],[-.250,.370,.150,.027,.036,.0265,[3]],[-.251,.280,.150,.0265,.036,.026,[3]],[-.250,.212,.150,.035,.042,.0365,[3,4]],[-.236,.150,.151,.028,.031,.030,[4]],[-.222,.095,.1515,.036,.036,.040,[4]]];
const HIND=[[-1.335,1.420,.090,.060,.070,.040,[0]],[-1.350,1.360,.108,.130,.140,.080,[0]],[-1.385,1.265,.128,.200,.205,.116,[0]],[-1.395,1.110,.136,.230,.155,.112,[0]],[-1.405,.975,.144,.215,.095,.092,[0,1]],[-1.420,.850,.150,.145,.088,.074,[1]],[-1.450,.735,.149,.074,.074,.054,[1]],[-1.500,.655,.148,.052,.062,.044,[1]],[-1.530,.588,.148,.048,.058,.047,[1,2]],[-1.537,.520,.148,.040,.046,.041,[2]],[-1.540,.445,.148,.0285,.038,.030,[2]],[-1.541,.310,.148,.0275,.037,.028,[2]],[-1.540,.220,.148,.036,.043,.0375,[2,3]],[-1.524,.152,.150,.029,.032,.031,[3]],[-1.508,.095,.151,.037,.037,.040,[3]]];
function sleeve(L,T,k,z){const S=T.map(([x,y,zz,fr,bk,w,b],i)=>{const g=i/(T.length-1)>.35?k:mix(1,k,clamp(i/4)),P=b.map(j=>L.at(j,[x,y,zz])),U=b.map(j=>L.R[j]([1,0,0])),p=P.length>1?lerp(P[0],P[1],.5):P[0],u=norm(U.length>1?add(U[0],U[1]):U[0]);return{p,up:u,ht:fr*g,hb:bk*g,w:w*g,pt:2.1,pb:2.1}});return loft(S,{m:72,soft:5})}
/* o: {q: pose, leg: how heavy the legs, up: what is up in the world, head:{h,...}} */
export function build(o){const Q=pose(o.q),sk=new Skin(),k=o.leg||1,T=Q.trunk,t3=(x,y,z)=>T([x,y,z]),m=o.mass||1;
 const tr=loft(TRUNK.map(([x,t,b,w,wy,pt,pb])=>{const ym=1.22;return{p:T([x,ym,0]),up:[0,1,0],ht:t-ym,hb:ym-b-(o.tuck||0)*clamp((.2-x-.3)*1.2),w:w*m,wy:wy-ym,pt:pt||2,pb:pb||2}}),{m:84,soft:3});sk.u(tr,.02,'trunk');
 for(const z of[1,-1]){const a=(x,y,zz)=>T([x,y,zz*z]);
  sk.u(cap(a(-1.035,1.420,.205),a(-1.10,1.385,.205),.050,.055),.11,'trunk');                       // point of the hip
  sk.u(spindle(a(-1.00,1.455,.120),a(-1.44,1.370,.140),.05,.118,.07,.55),.10,'trunk');              // the croup muscle
  sk.u(spindle(a(.000,1.130,.075),a(-.120,.945,.085),.055,.078,.050),.055,'chest');                 // breast
  sk.u(spindle(a(-.14,.930,.055),a(-.78,.935,.080),.045,.070,.030,.35),.11,'chest')}
 sk.u(ell(t3(-.005,1.095,0),[Q.dir([1,0,0],0),[0,1,0],Q.dir([0,0,1],0)],[.082,.118,.088]),.060,'chest');
 for(const n in Q.legs){const L=Q.legs[n],z=L.z,a=(x,y,zz)=>T([x,y,zz*z]),p=L.at,g=(L.front?'f':'h')+n;
  const sl=sleeve(L,L.front?FORE:HIND,k,z);sk.u({...sl,leg:1},L.front?.075:.085,g+'leg');
  if(L.front){
   sk.u(spindle(p(0,[-.325,1.400,.080]),p(1,[-.065,1.105,.158]),.020,.064,.050,.6),.100,'shoulder'+n);  // before the ridge of the blade
   sk.u(spindle(p(0,[-.440,1.370,.095]),p(1,[-.150,1.070,.163]),.022,.068,.045,.55),.100,'shoulder'+n);   // behind it
   sk.u(spindle(p(0,[-.505,1.270,.140]),p(2,[-.335,.935,.150]),.045,.102,.045,.45),.065,'arm'+n);     // triceps
   sk.u(spindle(p(1,[-.190,1.070,.170]),p(2,[-.325,.930,.158]),.035,.060,.034),.045,'arm'+n);
   sk.u(ell(p(1,[-.045,1.070,.150]),[L.R[1]([1,0,0]),L.R[1]([0,1,0]),L.R[1]([0,0,1])],[.068,.078,.062]),.065,'shoulder'+n); // point of the shoulder
   sk.u(spindle(p(1,[-.070,1.050,.150]),p(2,[-.195,.840,.150]),.050,.056,.034),.055,'arm'+n);
   sk.u(ell(p(2,[-.350,.930,.150]),[L.R[2]([1,0,0]),L.R[2]([0,1,0]),L.R[2]([0,0,1])],[.027*k,.040*k,.025*k]),.035,'arm'+n); // elbow
   const f=(A,C,r0,rm,r1,kk,w)=>sk.u(spindle(p(2,A),p(2,C),r0*k,rm*k,r1*k,w||.3),kk,g+'leg');
   f([-.196,.850,.163],[-.216,.545,.156],.024,.040,.013,.024);f([-.312,.850,.150],[-.283,.540,.150],.026,.040,.014,.024);f([-.250,.840,.190],[-.244,.560,.180],.015,.025,.009,.022);f([-.258,.840,.118],[-.250,.570,.120],.015,.026,.009,.024);
   const R3=L.R[3],A3=[R3([1,0,0]),R3([0,1,0]),R3([0,0,1])],e=(j,c,r,kk)=>sk.u(ell(p(j,c),j===3?A3:[L.R[2]([1,0,0]),L.R[2]([0,1,0]),L.R[2]([0,0,1])],r.map(v=>v*k)),kk,g+'leg');
   e(2,[-.240,.505,.150],[.037,.030,.043],.020);e(3,[-.243,.458,.150],[.036,.026,.041],.018);e(2,[-.296,.505,.152],[.016,.024,.014],.016);
   sk.u(cap(p(3,[-.246,.430,.150]),p(3,[-.247,.235,.150]),.0255*k,.0240*k),.012,g+'leg');sk.u(cap(p(3,[-.279,.425,.150]),p(3,[-.279,.235,.150]),.0150*k,.0145*k),.007,g+'leg');
   e(3,[-.285,.205,.150],[.020,.024,.027],.016);foot(sk,L,4,3,[-.200,0,.152],[-.222,.095,.1515],k,g,o.up,1);
  }else{
   sk.u(spindle(a(-1.47,1.415,.105),p(1,[-1.365,.885,.160]),.045,.092,.046),.070,'thigh'+n);         // biceps of the thigh
   sk.u(spindle(a(-1.580,1.305,.090),p(1,[-1.462,.790,.140]),.045,.066,.026,.42),.060,'thigh'+n);     // the edge of the buttock
   sk.u(spindle(a(-1.560,1.220,.050),p(1,[-1.420,.860,.110]),.050,.070,.030,.42),.070,'thigh'+n);     // inside of it
   sk.u(spindle(a(-1.075,1.360,.205),p(0,[-1.205,.990,.160]),.030,.066,.040,.5),.085,'thigh'+n);      // front of the thigh
   sk.u(ell(p(0,[-1.212,.968,.166]),[L.R[1]([1,0,0]),L.R[1]([0,1,0]),L.R[1]([0,0,1])],[.040*k,.050*k,.040*k]),.040,'thigh'+n); // knee cap
   sk.u(cap(p(0,[-1.165,1.030,.158]),a(-.930,1.060,.190),.034,.050),.13,'trunk');                     // fold of the flank
   const f=(A,C,r0,rm,r1,kk,w)=>sk.u(spindle(p(1,A),p(1,C),r0*k,rm*k,r1*k,w||.35),kk,g+'leg');
   f([-1.395,.900,.150],[-1.555,.705,.146],.024,.046,.015,.028);f([-1.270,.895,.165],[-1.468,.655,.156],.024,.038,.013,.028);f([-1.335,.870,.182],[-1.500,.680,.168],.016,.026,.010,.024);f([-1.330,.870,.120],[-1.490,.680,.126],.016,.028,.011,.024);
   const R2=L.R[2],A2=[R2([1,0,0]),R2([0,1,0]),R2([0,0,1])],P=p(2,[-1.596,.652,.148]),e=(c,r,kk)=>sk.u(ell(p(2,c),A2,r.map(v=>v*k)),kk,g+'leg');
   sk.u(tube([p(1,[-1.520,.775,.146]),lerp(p(1,[-1.548,.715,.147]),P,.35),P],[.016*k,.0135*k,.0175*k]),.020,g+'leg');  // Achilles tendon to the point of the hock
   sk.u(cap(P,p(2,[-1.572,.555,.148]),.0200*k,.0190*k),.018,g+'leg');e([-1.520,.592,.179],[.026,.032,.014],.018);e([-1.520,.588,.117],[.028,.034,.015],.018);e([-1.508,.560,.148],[.028,.040,.033],.020);
   sk.u(cap(p(2,[-1.535,.515,.148]),p(2,[-1.5365,.240,.148]),.0265*k,.0250*k),.012,g+'leg');sk.u(cap(p(2,[-1.571,.520,.148]),p(2,[-1.5705,.240,.148]),.0155*k,.0150*k),.007,g+'leg');
   e([-1.575,.212,.148],[.021,.025,.028],.016);foot(sk,L,3,2,[-1.488,0,.152],[-1.508,.095,.151],k,g,o.up,0)}}
 // neck: the crest turns from the withers to the back of the head
 const N=Q.neck,c0=Q.dir(norm([-.80,.60,0]),NECK[0][0]),c3=orth(add(mul(Q.D,-1),Q.U,.12),Q.nT[2]),cr=t=>norm(lerp(c0,c3,smooth(0,1,t))),nn=o.neckw||1,e0=norm([1,Q.nT[0][1]*.30,Q.nT[0][2]*.30]);
 const nl=loft([{p:add(N[0],e0,-.24),up:cr(0),ht:.14,hb:.10,w:.07,pt:2,pb:2},{p:add(N[0],e0,-.10),up:cr(0),ht:.27,hb:.15,w:.125,wy:-.01,pt:1.8,pb:2},{p:N[0],up:cr(.05),ht:.345,hb:.190,w:.150,wy:-.01,pt:1.6,pb:2},{p:lerp(N[0],N[1],.5),up:cr(.18),ht:.345,hb:.180,w:.128,wy:-.03,pt:1.55,pb:2},{p:N[1],up:cr(.35),ht:.318,hb:.160,w:.108*nn,wy:-.035,pt:1.55,pb:2},{p:lerp(N[1],N[2],.5),up:cr(.52),ht:.268,hb:.132,w:.094*nn,wy:-.025,pt:1.6,pb:2},{p:N[2],up:cr(.69),ht:.218,hb:.112,w:.086*nn,wy:-.015,pt:1.65,pb:2},{p:lerp(N[2],N[3],.5),up:cr(.84),ht:.176,hb:.112,w:.080*nn,wy:-.006,pt:1.75,pb:2},{p:N[3],up:cr(1),ht:.140,hb:.112,w:.076,pt:1.9,pb:2},{p:add(N[3],Q.nT[2],.07),up:cr(1),ht:.085,hb:.070,w:.055}],{m:72,soft:5});sk.u(nl,.085,'neck');
 for(const z of[1,-1]){const q=(t,u,s)=>{const i=Math.round(clamp(t)*72),c=nl.Q[i],h=u>0?c.v[0]:c.v[1];return add(add(c.p,c.U,u*h),c.S,s*z*c.v[2])},sh=Q.legs[z>0?'fr':'fl'];
  // S of the section points the other way on one side: look where it goes
  const sgn=dot(nl.Q[20].S,sub(sh.J[1],N[0]))>0===z>0?1:-1,qq=(t,u,s)=>q(t,u,s*sgn),R=(a,b,n=9)=>[...Array(n)].map((_,i)=>a+(b-a)*i/(n-1));
  sk.u(tube([...R(.93,.36).map(t=>qq(t,-.36,.50)),sh.at(1,[-.050,1.150,.130])],[...R(0,1).map(t=>.022+.028*Math.sin(t*2.2)),.050]),.075,'neck');  // from the head to the arm
  sk.u(tube(R(.90,.10,12).map(t=>qq(t,-.84+.3*Math.max(0,.35-t),.30)),R(0,1,12).map(t=>.022+.018*t)),.060,'neck');                                                      // below the groove
  sk.u(tube(R(.90,.26).map(t=>qq(t,.20,.46)),R(0,1).map(t=>.026+.026*Math.sin(Math.PI*t))),.110,'neck');sk.u(tube(R(.86,.28).map(t=>qq(t,.58,.28)),R(0,1).map(t=>.016+.018*Math.sin(Math.PI*t))),.090,'neck')}
 {const c=nl.Q[29];sk.u(cap(t3(-.385,1.490,0),add(c.p,c.U,c.v[0]*.72),.070,.066),.13,'neck')} // the band from the withers to the crest
 const hp=o.head||{},hd=B.head(sk,Q.poll,Q.D,Q.U,hp.h||1,hp);
 sk.u(cap(lerp(N[3],N[2],.15),hd.at(.10,-.020,0),.092,.085),.06,'neck');sk.u(cap(add(N[3],c3,.055),hd.at(.02,.010,0),.062,.060),.05,'neck');
 const tl=o.tail;if(tl){const d0=t3(-1.52,1.425,0);sk.u(tube([d0,t3(-1.62,1.415,0),lerp(t3(-1.66,1.395,0),tl[1],.35)],[.050,.036,.020]),.050,'trunk')}
 if(hp.wide)sk.u(ell(hd.at(.90,-.012,0),[hd.D,hd.U,hd.S],[.085*hd.h,.056*hd.h,.066*hd.h]),.06,'nose');
 if(o.horns)for(const z of[1,-1])sk.u(tube(o.horns[0].map(q=>hd.at(q[0],q[1],q[2]*z)),o.horns[1]),.012,'horn');
 if(o.udder){const u=(x,y,z)=>t3(-1.14+x,.90+y,z);sk.u(ell(u(0,.02,0),[Q.dir([1,0,0],-1.14),[0,1,0],Q.dir([0,0,1],-1.14)],[.15,.12,.13]),.07,'udder');for(const[x,z]of[[-.05,.05],[.05,.05],[-.05,-.05],[.05,-.05]])sk.u(cap(u(x,-.07,z),u(x*1.1,-.14,z*1.2),.018,.012),.02,'udder')}
 if(o.belly)sk.u(ell(t3(-.74,1.07,0),[Q.dir([1,0,0],-.74),[0,1,0],Q.dir([0,0,1],-.74)],[.50,.28*o.belly,.31*o.belly]),.12,'trunk');
 sk.done();return{sk,Q,nl,hd,tr,o}}
function foot(sk,L,i,j,G0,C0,k,g,up0,front){const P=L.at,G=P(i,G0),Cn=P(i,C0),fw=L.R[i]([1,0,0]),ax=norm(sub(Cn,G)),up=L.lift?norm(lerp(up0||[0,1,0],L.R[i]([0,1,0]),L.lift)):(up0||[0,1,0]);
 // hoof: flat below, wall at some 50 degrees in front, the heel lower
 const T=orth(fw,up),S=cross(up,T),h=.082*k,rb=(front?.064:.060)*k,rt=.047*k,c=add(G,T,-.006*k),d=(X,Y,Z)=>{const x=X-c[0],y=Y-c[1],z=Z-c[2],a=x*up[0]+y*up[1]+z*up[2],t=clamp(a/h,-.2,1.2),f=x*T[0]+y*T[1]+z*T[2]+.030*k*t,s=x*S[0]+y*S[1]+z*S[2],r=mix(rb,rt,t),q=Math.pow(Math.pow(Math.abs(f)/(f>0?1.14:.98),2.3)+Math.pow(Math.abs(s),2.3),1/2.3),e1=q-r,e2=a-h-f*.34,e3=-a+.001,sm=(a,b,k)=>{const h=Math.max(k-Math.abs(a-b),0);return Math.max(a,b)+h*h/(4*k)};return sm(sm(e1,e2,.010),e3,.016)};
 sk.u({d,c:add(c,up,h/2),r:.11*k},.006,g+'hoof');const q=add(add(c,up,h*.95),T,-.028*k);sk.u(ell(q,[norm(add(T,up,.33)),norm(add(up,T,-.33)),S],[.051*k,.0125*k,.049*k]),.010,g+'leg');sk.u(cap(lerp(q,Cn,.5),P(i,lerp(C0,[G0[0]+(front?-.036:-.036),.150,G0[2]],.7)),.034*k,.030*k),.016,g+'leg');sk.u(ell(add(add(c,T,-.050*k),up,.052*k),[T,up,S],[.022*k,.030*k,.036*k]),.014,g+'leg')}
