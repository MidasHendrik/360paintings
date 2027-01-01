/* A horse as it is built: trunk, neck and head from cross sections along the spine, on top of that the muscles, tendons and joints that show under the skin.
   Everything hangs on joints, so any pose works. Metres, for a horse of 1.5 m at the withers. */
export const add=(a,b,s=1)=>[a[0]+b[0]*s,a[1]+b[1]*s,a[2]+b[2]*s],sub=(a,b)=>[a[0]-b[0],a[1]-b[1],a[2]-b[2]],dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2],len=a=>Math.hypot(a[0],a[1],a[2]),mul=(a,s)=>[a[0]*s,a[1]*s,a[2]*s],norm=a=>{const l=len(a)||1;return[a[0]/l,a[1]/l,a[2]/l]},cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],lerp=(a,b,t)=>[a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,a[2]+(b[2]-a[2])*t];
export const clamp=(x,a=0,b=1)=>x<a?a:x>b?b:x,mix=(a,b,t)=>a+(b-a)*t,smooth=(a,b,x)=>{x=clamp((x-a)/(b-a));return x*x*(3-2*x)};
const orth=(f,d)=>norm(add(f,d,-dot(f,d)));
export const RNG=s=>()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
// ---- shapes: {d(x,y,z), c, r: sphere around it}
export const cap=(a,b,ra,rb=ra)=>{const ux=b[0]-a[0],uy=b[1]-a[1],uz=b[2]-a[2],l=ux*ux+uy*uy+uz*uz||1e-9,ax=a[0],ay=a[1],az=a[2];return{d:(X,Y,Z)=>{const x=X-ax,y=Y-ay,z=Z-az,h=clamp((x*ux+y*uy+z*uz)/l);const p=x-ux*h,q=y-uy*h,r=z-uz*h;return Math.sqrt(p*p+q*q+r*r)-ra-(rb-ra)*h},c:lerp(a,b,.5),r:Math.sqrt(l)/2+Math.max(ra,rb)}};
export const ell=(c,F,r)=>{const[A,B,C]=F,[ra,rb,rc]=r,mn=Math.min(ra,rb,rc);return{d:(X,Y,Z)=>{const x=X-c[0],y=Y-c[1],z=Z-c[2],a=(x*A[0]+y*A[1]+z*A[2])/ra,b=(x*B[0]+y*B[1]+z*B[2])/rb,g=(x*C[0]+y*C[1]+z*C[2])/rc,k0=Math.sqrt(a*a+b*b+g*g),a1=a/ra,b1=b/rb,g1=g/rc,k1=Math.sqrt(a1*a1+b1*b1+g1*g1);return k1<1e-9?-mn:k0*(k0-1)/k1},c,r:Math.max(ra,rb,rc)}};
// a tube through points that does not swell where its pieces meet
export const tube=(P,R)=>{const L=P.slice(1).map((p,i)=>cap(P[i],p,R[i],R[i+1]));let lo=[1e9,1e9,1e9],hi=[-1e9,-1e9,-1e9];P.forEach((p,i)=>{for(let k=0;k<3;k++){lo[k]=Math.min(lo[k],p[k]-R[i]);hi[k]=Math.max(hi[k],p[k]+R[i])}});return{d:(x,y,z)=>{let d=1e9;for(const l of L)d=Math.min(d,l.d(x,y,z));return d},c:lerp(lo,hi,.5),r:len(sub(hi,lo))/2}};
// cross sections: {p, up, ht: to the top, hb: to the bottom, w: half width, wy: height of the widest place, pt, pb: how square}
export function loft(S,o={}){const n=S.length-1,M=o.m||n*5,Q=[],cr=(a,b,c,d,t)=>.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t*t*t),g=(t,f)=>{const x=t*n,i=Math.min(n-1,Math.floor(x)),u=x-i,k=j=>f(S[clamp(j,0,n)]);return cr(k(i-1),k(i),k(i+1),k(i+2),u)};
 for(let j=0;j<=M;j++){const t=j/M,p=[0,1,2].map(k=>g(t,s=>s.p[k])),up=norm([0,1,2].map(k=>g(t,s=>s.up[k])));Q.push({p,up,t,v:['ht','hb','w','wy','pt','pb'].map(k=>g(t,s=>s[k]??(k==='wy'?0:2)))})}
 for(let j=0;j<=M;j++){const e=o.soft??Math.round(M/8),T=norm(sub(Q[Math.min(M,j+e)].p,Q[Math.max(0,j-e)].p));Q[j].T=T;Q[j].U=orth(Q[j].up,T);Q[j].S=cross(T,Q[j].U)}
 let lo=[1e9,1e9,1e9],hi=[-1e9,-1e9,-1e9],R=0;for(const q of Q){const r=Math.max(q.v[0],q.v[1],q.v[2]);R=Math.max(R,r);for(let k=0;k<3;k++){lo[k]=Math.min(lo[k],q.p[k]-r);hi[k]=Math.max(hi[k],q.p[k]+r)}}
 // the place along the spine: where the plane across it goes through the point. That keeps bends smooth
 const px=Float64Array.from(Q,q=>q.p[0]),py=Float64Array.from(Q,q=>q.p[1]),pz=Float64Array.from(Q,q=>q.p[2]),tx=Float64Array.from(Q,q=>q.T[0]),ty=Float64Array.from(Q,q=>q.T[1]),tz=Float64Array.from(Q,q=>q.T[2]),sj=new Float64Array(M+1);
 const f=(X,Y,Z,out)=>{let k=-1,h=0,e=0,b=1e9;for(let j=0;j<=M;j++)sj[j]=(X-px[j])*tx[j]+(Y-py[j])*ty[j]+(Z-pz[j])*tz[j];for(let j=0;j<M;j++){if(sj[j]>=0&&sj[j+1]<0){const t=sj[j]/(sj[j]-sj[j+1]),x=X-px[j]-(px[j+1]-px[j])*t,y=Y-py[j]-(py[j+1]-py[j])*t,z=Z-pz[j]-(pz[j+1]-pz[j])*t,q=x*x+y*y+z*z;if(q<b){b=q;k=j;h=t}}}
  {const x=X-px[0],y=Y-py[0],z=Z-pz[0],q=x*x+y*y+z*z;if(sj[0]<0&&(k<0||q<b)){b=q;k=0;h=0;e=-sj[0]}}{const x=X-px[M],y=Y-py[M],z=Z-pz[M],q=x*x+y*y+z*z;if(sj[M]>=0&&(k<0||q<b)){b=q;k=M-1;h=1;e=sj[M]}}if(k<0){k=0;e=Math.sqrt((X-px[0])**2+(Y-py[0])**2+(Z-pz[0])**2)}
  const a=Q[k],c=Q[k+1],x=X-mix(px[k],px[k+1],h),y=Y-mix(py[k],py[k+1],h),z=Z-mix(pz[k],pz[k+1],h),U0=mix(a.U[0],c.U[0],h),U1=mix(a.U[1],c.U[1],h),U2=mix(a.U[2],c.U[2],h),S0=mix(a.S[0],c.S[0],h),S1=mix(a.S[1],c.S[1],h),S2=mix(a.S[2],c.S[2],h),v=i=>a.v[i]+(c.v[i]-a.v[i])*h;
  const s=Math.abs(x*S0+y*S1+z*S2),u=x*U0+y*U1+z*U2-v(3),w=v(2),top=u>0,H=top?v(0)-v(3):v(1)+v(3),P=top?v(4):v(5),q=Math.pow(Math.pow(s/w,P)+Math.pow(Math.abs(u)/H,P),1/P),ln=Math.sqrt(s*s+u*u);let d=q<.05?-Math.min(w,H)*(1-q):(q-1)*ln/q;if(e>0)d=d>0?Math.sqrt(d*d+e*e):e;if(out)out.t=a.t+(c.t-a.t)*h;return d};
 return{d:f,c:lerp(lo,hi,.5),r:len(sub(hi,lo))/2,Q}}
const smin=(a,b,k)=>{const h=k-Math.abs(a-b);return h<=0?Math.min(a,b):Math.min(a,b)-h*h/(4*k)},smax=(a,b,k)=>-smin(-a,-b,k);
/* a list of shapes becomes one skin. g: name of the part, for colour and folds; cut: taken away */
export class Skin{constructor(){this.P=[]}
 u(s,k=.03,g='trunk'){this.P.push({...s,k,g});return this}cut(s,k=.01){this.P.push({...s,k,x:1});return this}
 f(X,Y,Z){let d=1e9;for(const q of this.P){const x=X-q.c0,y=Y-q.c1,z=Z-q.c2;if(q.x){const r=q.r+q.k+.02;if(x*x+y*y+z*z>r*r)continue;d=smax(d,-q.d(X,Y,Z),q.k)}else{const m=d+q.k+q.r;if(m>0&&x*x+y*y+z*z>m*m&&d<1e8)continue;d=smin(d,q.d(X,Y,Z),q.k)}}return d}
 done(){for(const q of this.P){q.c0=q.c[0];q.c1=q.c[1];q.c2=q.c[2]}return this}}
// ---- the parts
/* leg frames: along the bone, forwards, outwards */
const bone=(A,B,fw,out)=>{const D=norm(sub(B,A)),F=orth(fw,D);let S=cross(D,F);if(dot(S,out)<0)S=mul(S,-1);const L=len(sub(B,A));return{D,F,S,L,at:(t,f=0,s=0)=>add(add(add(A,D,L*t),F,f),S,s),A:[D,F,S]}};
function hoof(sk,G,F,fw,up,k,g,front){ // truncated cone, the toe longer than the heel, flat below
 const T=orth(fw,up),S=cross(up,T),h=.078*k,rb=.064*k,rt=.047*k;const d=(X,Y,Z)=>{const x=X-G[0],y=Y-G[1],z=Z-G[2],a=x*up[0]+y*up[1]+z*up[2],t=clamp(a/h,-.2,1.2),f=x*T[0]+y*T[1]+z*T[2]+ .034*k*t-.006*k,s=x*S[0]+y*S[1]+z*S[2],r=mix(rb,rt,t),sq=Math.pow(Math.pow(Math.abs(f)/(f>0?1.1:.98),2.3)+Math.pow(Math.abs(s),2.3),1/2.3);return smax(smax(sq-r,a-h-(f)*.28,.008),-a+.001,.010)};
 sk.u({d,c:add(G,up,h/2),r:.11*k},.006,g+'hoof');const Cn=add(add(G,up,h*.93),T,-.026*k);sk.u(ell(Cn,[T,up,S],[.049*k,.012*k,.047*k]),.010,g+'leg');return add(Cn,up,.004)}
export function hind(sk,J,b,n,o={}){const[H,K,C,F,G]=J.map(q=>q.slice(0,3)),k=o.leg||1,m=o.mass||1,{fw,up,out}=b,g='h'+n;
 const th=bone(H,K,fw,out),ti=bone(K,C,fw,out),B=o.butt||add(add(H,fw,-.17),up,.02);
 // croup and thigh
 sk.u(ell(add(add(add(H,up,.055),out,.015),fw,-.005),[fw,up,out],[.215*m,.165*m,.125*m]),.11,'thigh'+n);{const c=lerp(lerp(H,K,.5),B,.42),A=norm(sub(K,H)),Fq=orth(sub(H,B),A);sk.u(ell(c,[A,Fq,cross(A,Fq)],[.23*m,.160*m,.105*m]),.09,'thigh'+n)}
 sk.u(cap(th.at(.05,.055,.02),th.at(.86,.03,.01),.125*m,.072*m),.055,'thigh'+n);           // quadriceps
 sk.u(cap(th.at(-.05,-.04,.025),ti.at(.12,-.015,.012),.130*m,.070*m),.05,'thigh'+n);        // biceps femoris
 sk.u(cap(B,ti.at(.30,-.040,-.004),.098*m,.040*m),.075,'thigh'+n);                              // semitendinosus: the edge of the buttock
 sk.u(cap(th.at(.15,.0,-.055),ti.at(.15,-.02,-.03),.115*m,.055*m),.05,'thigh'+n);
 sk.u(ell(add(K,ti.F,.018),[ti.D,ti.F,ti.S],[.062*k,.046*k,.050*k]),.03,'thigh'+n);              // knee cap
 // gaskin
 sk.u(cap(ti.at(.05,.0,0),ti.at(.62,.004,0),.066*k,.040*k),.03,g+'leg');sk.u(ell(ti.at(.30,.016,.022),ti.A,[.125,.036*k,.032*k]),.022,g+'leg');sk.u(ell(ti.at(.34,-.020,-.012),ti.A,[.12,.034*k,.030*k]),.022,g+'leg');sk.u(cap(ti.at(.55,.004,0),ti.at(1,.002,0),.037*k,.035*k),.02,g+'leg');
 const cn=bone(C,F,fw,out),P=add(add(C,ti.F,-.056*k),ti.D,-.052*k);                                 // the point of the hock and the tendon to it
 sk.u(cap(ti.at(.42,-.052*k,0),P,.022*k,.017*k),.018,g+'leg');sk.u(cap(P,add(C,cn.D,.03),.0235*k,.029*k),.016,g+'leg');
 sk.u(ell(cn.at(.02,.004,0),cn.A,[.066*k,.040*k,.042*k]),.018,g+'leg');sk.u(ell(cn.at(.0,.010,-.022*k),cn.A,[.036*k,.026*k,.022*k]),.012,g+'leg');
 lower(sk,cn,C,F,G,b,k,g,o.lift,1)}
function lower(sk,cn,C,F,G,b,k,g,lift,hindleg){const{fw,out}=b;
 sk.u(cap(cn.at(.08,.004,0),cn.at(.95,.002,0),.0305*k,.0265*k),.028,g+'leg');                           // cannon bone
 sk.u(cap(cn.at(.10,-.029*k,0),cn.at(.88,-.027*k,0),.0165*k,.0155*k),.008,g+'leg');                     // tendons behind it, with a groove between
 const pa=sub(G,F),up=lift?norm(mix3(b.up,mul(norm(pa),-1),lift)):b.up,ff=lift?orth(add(cn.F,cn.D,.35),up):fw;
 sk.u(ell(add(F,cn.F,.002),cn.A,[.040*k,.0335*k,.0365*k]),.020,g+'leg');sk.u(ell(add(F,cn.F,-.025*k),cn.A,[.032*k,.019*k,.027*k]),.016,g+'leg'); // fetlock
 const top=hoof(sk,G,F,ff,up,k,g,!hindleg);sk.u(cap(add(F,cn.D,.012),top,.0290*k,.0350*k),.014,g+'leg');sk.u(cap(add(F,cn.F,-.030*k),add(top,ff,-.024*k),.013*k,.018*k),.012,g+'leg')} // fetlock hair and heel
const mix3=(a,b,t)=>lerp(a,b,t);
export function fore(sk,J,b,n,o={}){const[S,E,N,F,G]=J.map(q=>q.slice(0,3)),k=o.leg||1,m=o.mass||1,{fw,up,out}=b,g='f'+n,W=o.scap;
 const sc=bone(W,S,fw,out),hu=bone(S,E,fw,out),fo=bone(E,N,fw,out);
 // shoulder blade with its ridge, the two muscles beside it
 sk.u(ell(sc.at(.42,.030,-.028),sc.A,[sc.L*.56,.075*m,.062*m]),.075,'shoulder'+n);sk.u(ell(sc.at(.45,-.050,-.030),sc.A,[sc.L*.52,.085*m,.062*m]),.075,'shoulder'+n);sk.u(cap(sc.at(.12,-.008,.004),sc.at(.80,-.004,.018),.020,.022),.030,'shoulder'+n);
 sk.u(ell(add(S,fw,.006),[fw,up,out],[.070*m,.085*m,.062*m]),.060,'shoulder'+n);                             // point of the shoulder
 sk.u(cap(add(S,fw,-.03),add(E,out,-.01),.085*m,.074*m),.085,'arm'+n);
 {const c=lerp(lerp(W,S,.50),E,.50),A=norm(sub(E,lerp(W,S,.30))),Fq=orth(fw,A);sk.u(ell(add(add(c,Fq,-.050),out,-.004),[A,Fq,cross(A,Fq)],[.135*m,.088*m,.062*m]),.050,'arm'+n)} // triceps
 sk.u(ell(add(E,fw,-.042*k),[fw,up,out],[.036*k,.048*k,.034*k]),.022,'arm'+n);                                   // elbow
 // forearm
 sk.u(cap(fo.at(-.02,.004,-.004),fo.at(.95,.002,0),.066*k,.0385*k),.075,g+'leg');sk.u(ell(fo.at(.24,.030*k,.012),fo.A,[.140,.037*k,.036*k]),.040,g+'leg');sk.u(ell(fo.at(.26,-.030*k,-.004),fo.A,[.135,.036*k,.036*k]),.040,g+'leg');
 const cn=bone(N,F,fw,out);sk.u(ell(add(N,cn.F,.006),cn.A,[.066*k,.036*k,.0425*k]),.030,g+'leg');sk.u(ell(add(add(N,cn.F,-.034*k),cn.D,-.012),cn.A,[.026*k,.018*k,.018*k]),.012,g+'leg');sk.u(ell(add(N,cn.D,.046*k),cn.A,[.030*k,.0335*k,.036*k]),.026,g+'leg');
 lower(sk,cn,N,F,G,b,k,g,o.lift,0)}
/* head: poll P, towards the nose D, forehead direction U; size h. returns places for eyes and paint */
export function head(sk,P,D,U,h,o={}){D=norm(D);U=orth(U,D);const S=cross(D,U),L=.60*h,at=(t,u=0,s=0)=>add(add(add(P,D,t*L),U,u*h),S,s*h),fr=[D,U,S],st=[[-.03,.050,.085,.058,0,2,2],[.06,.072,.118,.076,.0,2.2,2],[.16,.080,.152,.092,.02,2.6,2],[.26,.078,.160,.095,.022,3,1.9],[.38,.068,.138,.078,.016,3,1.8],[.52,.058,.098,.060,.010,2.8,2],[.66,.052,.080,.053,.006,2.6,2],[.80,.050,.071,.052,.002,2.4,2],[.92,.047,.063,.053,0,2.2,2],[.985,.032,.040,.040,-.004,2,2]].map(([t,a,b,w,wy,pt,pb])=>({p:at(t),up:U,ht:a*h,hb:b*h,w:w*h,wy:wy*h,pt,pb}));
 const lf=loft(st,{m:36});sk.u(lf,.05,'head');
 for(const z of[1,-1]){const e=(t,u,s,r,k,g='head',F=fr)=>sk.u(ell(at(t,u,s*z),F,r.map(v=>v*h)),k*h,g),x=(t,u,s,r,k,F=fr)=>sk.cut(ell(at(t,u,s*z),F,r.map(v=>v*h)),k*h);
  e(.265,-.052,.050,[.108,.092,.044],.016,'cheek');                                               // the great cheek muscle
  sk.u(cap(at(.05,-.100,.046*z),at(.33,-.142,.034*z),.020*h,.016*h),.018*h,'cheek');             // edge of the jaw
  sk.u(cap(at(.33,.000,.074*z),at(.50,.002,.056*z),.013*h,.007*h),.030*h,'head');               // ridge of the cheekbone
  x(.125,.052,.090,[.034,.024,.020],.030);                                                         // hollow above the eye
  e(.235,.036,.078,[.046,.036,.027],.016);sk.u(cap(at(.17,.062,.072*z),at(.275,.060,.083*z),.013*h,.011*h),.014*h,'head'); // eye socket and brow
  const ey=at(.236,.032,.0710*z);x(.238,.032,.106,[.0285,.0145,.024],.006);sk.u(cap(at(.196,.030,.0985*z),at(.236,.0468,.1030*z),.0066*h,.0080*h),.006*h,'lid');sk.u(cap(at(.236,.0468,.1030*z),at(.280,.030,.0965*z),.0080*h,.0058*h),.006*h,'lid');sk.u(cap(at(.198,.026,.0975*z),at(.240,.0165,.1005*z),.0042*h,.0046*h),.006*h,'lid');sk.u(cap(at(.240,.0165,.1005*z),at(.280,.027,.0955*z),.0046*h,.004*h),.006*h,'lid');
  (sk.eyes||(sk.eyes=[])).push([...ey,.0345*h]);
  // nostril: a rim like a comma around a hollow
  const nf=[norm(add(D,U,.55)),norm(add(U,D,-.55)),S];e(.895,.012,.040,[.036,.026,.020],.014,'nose',nf);x(.902,.010,.060,[.0215,.0105,.024],.007,nf);
  e(.955,-.010,.024,[.034,.034,.030],.018,'nose');
  // ear: a leaf rolled to a cup
  const ea=o.ear?{d:[o.ear[0],o.ear[1],o.ear[2]*z],f:[.35,.75,.50*z]}:{d:[-.80,.62,.24*z],f:[.35,.75,.50*z]},vec=q=>norm(add(add(mul(D,q[0]),U,q[1]),S,q[2])),A=vec(ea.d),Fv=orth(vec(ea.f),A),Sv=cross(A,Fv),b0=at(.0,.048,.048*z),el=.205*h*(o.earl||1),pr=[[0,.028,.027],[.18,.038,.035],[.42,.043,.035],[.66,.036,.027],[.86,.021,.016],[1,.006,.006]];
  const mk=(sh,sc,a0)=>loft(pr.filter(q=>q[0]>=a0).map(([t,w,d])=>({p:add(add(b0,A,t*el),Fv,sh*h-.020*h*t*t),up:Fv,ht:d*h*sc,hb:d*h*sc,w:w*h*sc,pt:2,pb:2})),{m:14});
  sk.u(mk(0,1,0),.012*h,'ear');sk.cut(ell(add(add(b0,A,.52*el),Fv,.030*h),[A,Fv,Sv],[.37*el,.031*h,.024*h]),.007*h)}
 sk.u(ell(at(.985,-.010,0),fr,[.030*h,.036*h,.040*h]),.018*h,'nose');sk.u(ell(at(.920,-.058,0),fr,[.042*h,.018*h,.032*h]),.012*h,'nose');sk.u(ell(at(.850,-.066,0),fr,[.030*h,.022*h,.027*h]),.018*h,'nose'); // lips and chin
 sk.cut({d:(()=>{const m=at(.93,-.0385,0);return(X,Y,Z)=>{const x=X-m[0],y=Y-m[1],z=Z-m[2],a=x*D[0]+y*D[1]+z*D[2],u=x*U[0]+y*U[1]+z*U[2]-.10*(a+.02),s=Math.abs(x*S[0]+y*S[1]+z*S[2]);return Math.max(Math.abs(u)-.0035*h,Math.abs(a)-.054*h,.034*h-s-(a>.02*h?(a-.02*h)*.55:0))}})(),c:at(.93,-.0385,0),r:.10*h},.012*h);
 return{at,D,U,S,L,lf,h}}
