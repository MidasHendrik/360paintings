// A paint box made of the painting's own dots, and models covered with them. For painters who work in dots or small dabs (Seurat, Lemmen).
import{V,mix,smooth,clamp,hex,ell,cap,shape,mesh}from'./util.js';
import{THREE}from'./engine.js';import*as S from'./street.js';
export const lum=c=>c[0]*.3+c[1]*.59+c[2]*.11;
/* img: the painting; W: width of the coordinates in which places in the painting are given */
export function paintBox(img,W,rnd){const H=Math.round(W*img.height/img.width),cv=document.createElement('canvas');cv.width=W;cv.height=H;const cx=cv.getContext('2d',{willReadFrequently:true});cx.drawImage(img,0,0,W,H);const PX=cx.getImageData(0,0,W,H).data;
 const bw=Math.round(W/4),bh=Math.round(H/4),cb=document.createElement('canvas');cb.width=bw;cb.height=bh;const cc=cb.getContext('2d',{willReadFrequently:true});cc.imageSmoothingQuality='high';cc.drawImage(cv,0,0,bw,bh);const B0=cc.getImageData(0,0,bw,bh).data,BL=new Float32Array(bw*bh*3);
 for(let j=0;j<bh;j++)for(let i=0;i<bw;i++)for(let c=0;c<3;c++){let s=0,n=0;for(let y=-1;y<=1;y++)for(let x=-1;x<=1;x++){s+=B0[(clamp(j+y,0,bh-1)*bw+clamp(i+x,0,bw-1))*4+c];n++}BL[(j*bw+i)*3+c]=s/n/255}
 const at=(u,v)=>{const k=(clamp(Math.floor(v),0,H-1)*W+clamp(Math.floor(u),0,W-1))*4;return[PX[k]/255,PX[k+1]/255,PX[k+2]/255]};
 const soft=(u,v)=>{const x=clamp(u/W*bw-.5,0,bw-1.001),y=clamp(v/H*bh-.5,0,bh-1.001),i=Math.floor(x),j=Math.floor(y),a=x-i,b=y-j,k=(j*bw+i)*3,o=[];for(let c=0;c<3;c++)o.push((BL[k+c]*(1-a)+BL[k+3+c]*a)*(1-b)+(BL[k+bw*3+c]*(1-a)+BL[k+bw*3+3+c]*a)*b);return o};
 const mean=(x0,y0,x1,y1)=>{let s=[0,0,0];for(let i=0;i<64;i++)s=V.add(s,at(mix(x0,x1,(i%8+.5)/8),mix(y0,y1,(Math.floor(i/8)+.5)/8)),1/64);return s};
 // the pool: dots from everywhere in the painting, sorted by lightness so that the search stays short
 const N=12000,P=[];for(let i=0;i<N;i++)P.push(at(3+rnd()*(W-6),3+rnd()*(H-6)));P.sort((a,b)=>lum(a)-lum(b));const LV=P.map(lum),idx=l=>{let a=0,b=N-1;while(a<b){const c=a+b>>1;LV[c]<l?a=c+1:b=c}return a};
 const SPL=[[.07,.01,-.07],[-.06,-.01,.09],[.03,.05,-.04],[-.04,0,.05],[.06,-.04,.01],[0,0,0]];
 const dot=(c,sp=1)=>{const q=SPL[Math.floor(rnd()*6)],t=[c[0]+q[0]*sp,c[1]+q[1]*sp,c[2]+q[2]*sp],m=idx(lum(t));let b=9,r=t;for(let i=0;i<18;i++){const p=P[clamp(m+Math.floor((rnd()-.5)*1500),0,N-1)],e=(p[0]-t[0])**2+(p[1]-t[1])**2+(p[2]-t[2])**2;if(e<b){b=e;r=p}}return b>.02?V.mix(r,t,.6):r};
 const tex=new THREE.Texture(img);tex.generateMipmaps=true;tex.minFilter=THREE.LinearMipmapLinearFilter;tex.magFilter=THREE.LinearFilter;tex.needsUpdate=true;
 return{W,H,at,soft,mean,dot,tex}}
/* light: {sun, lit: tint in the light, shade: tint in the shade, k: how much darker the shade is} */
export const toner=({sun,lit,shade,k=.62,l1=1.04})=>(c,n)=>{const t=smooth(-.35,.75,V.dot(n,sun)+n[1]*.12);return[0,1,2].map(i=>clamp(mix(c[i]*k+shade[i],c[i]*l1+lit[i],t)))};
/* cover a model with dots. o.face = p => [u,v] | null: the place in the painting that belongs to this point, if the painter could see it */
export function clad({w,box,rnd,tone},g,o={}){
 const q=o.at||o.yaw||o.s?new S.Geo().merge(g,{at:o.at||[0,0,0],yaw:o.yaw||0,s:o.s||1}):g,P=j=>[q.p[j*3],q.p[j*3+1],q.p[j*3+2]],nn=j=>[q.n[j*3],q.n[j*3+1],q.n[j*3+2]],cl=j=>[q.c[j*3],q.c[j*3+1],q.c[j*3+2]],face=o.face||(()=>null),
  // paint that is nothing like the model belongs to something else
  near=(f,c)=>{const b=box.soft(f[0],f[1]);return Math.abs(b[0]-c[0])+Math.abs(b[1]-c[1])+Math.abs(b[2]-c[2])<(o.tol||.62)};
 let i=0;w.base({pos:new Float32Array(q.p),idx:q.i},()=>{const j=i++;let f=face(P(j),nn(j));if(f&&!near(f,cl(j)))f=null;return(f?V.mix(tone(cl(j),nn(j)),box.soft(f[0],f[1]),f[2]??1):tone(cl(j),nn(j))).map(v=>v*.95)});
 const T=q.i.length/3,cum=new Float32Array(T);let sum=0;for(let t=0;t<T;t++){const a=P(q.i[t*3]);sum+=V.len(V.cross(V.sub(P(q.i[t*3+1]),a),V.sub(P(q.i[t*3+2]),a)))/2*(q.k[q.i[t*3]]===5?0:q.k[q.i[t*3]]===1?1.5:1)*(o.skip&&o.skip(nn(q.i[t*3]))?0:1);cum[t]=sum}
 const Wd=o.W||.01,Ln=Wd*(o.len||1.6),n=Math.min(o.max||40000,Math.round(sum/(Wd*Ln)*(o.cover||1.9))),L=[],J=(o.jit??2.2);
 for(let k=0;k<n;k++){const r=rnd()*sum;let a=0,b=T-1;while(a<b){const c=a+b>>1;cum[c]<r?a=c+1:b=c}const i0=q.i[a*3],i1=q.i[a*3+1],i2=q.i[a*3+2];let u=rnd(),v=rnd();if(u+v>1){u=1-u;v=1-v}const s=1-u-v,A=P(i0),B=P(i1),C=P(i2),n0=nn(i0),n1=nn(i1),n2=nn(i2),N0=V.norm([0,1,2].map(e=>n0[e]*s+n1[e]*u+n2[e]*v)),kd=q.k[i0],N=kd===2&&k%2?N0.map(x=>-x):N0,p=[0,1,2].map(e=>A[e]*s+B[e]*u+C[e]*v),sk=kd===1?.62:1;
  // dabs follow the form downwards, with some disorder
  const dn=V.norm(V.add([0,-1,.001],N,N[1])),t=V.norm(V.add(V.cross(N,[rnd()-.5,rnd()-.5,rnd()-.5]),dn,.45)),f0=face(p,N),f=f0&&rnd()<(f0[2]??1)&&near(f0,cl(i0))?f0:null,c=f?box.at(f[0]+(rnd()-.5)*J*(kd===1?.5:1),f[1]+(rnd()-.5)*J*(kd===1?.5:1)):box.dot(tone(cl(i0),N0),(o.sp??1)*(kd===1?.55:1));
  L.push({p:V.add(p,N,Wd*.2),d:t,n:N,L:Ln*sk*(.75+rnd()*.5),W:Wd*sk*(.8+rnd()*.4),c,sway:0})}
 w.marks(L,{split:o.split||0,pad:.4,maxS:o.maxS||9,lift:.08,pulse:0,vibe:o.vibe??.25});return n}
/* pl: folds {n: how many, a: how deep, top: height where they begin} */
/* a body from its painted outline. rows: [height, left, right, half width in depth, middle in depth]; everything in metres */
export const rowsBody=(R,pl)=>{const y0=R[0][0],y1=R[R.length-1][0];return p=>{const y=clamp(p[1],y0,y1);let i=0;while(i<R.length-2&&y>R[i+1][0])i++;const a=R[i],b=R[i+1],t=(y-a[0])/(b[0]-a[0]||1),q=j=>mix(a[j]||0,b[j]||0,t),l=q(1),r=q(2),rx=Math.max(.006,(r-l)/2),rz=Math.max(.006,q(3)),X=(p[0]-(l+r)/2)/rx,Z=(p[2]-q(4))/rz;let k=Math.hypot(X,Z);if(pl){const g=clamp((pl.top-p[1])/(pl.top-y0));k+=(pl.a||.03)*g*Math.sin(Math.atan2(X,Z)*pl.n+2*Math.sin(p[1]*2.1))*(1+.4*Math.sin(Math.atan2(X,Z)*3))}return Math.max((k-1)*Math.min(rx,rz),y0-p[1],p[1]-y1)}};
/* a head in the style of Seurat: a clear profile, few details. Looks towards +z before turning. o: at (middle of the head), h (half its height), yaw, nod, skin, hair, bun, beard, long */
export function head(g,o){const h=o.h||.115,q=new S.Geo(),sk=o.skin,ha=o.hair,k=h/.115,F=[{d:ell([0,.012,-.004],[.074,.088,.09]),c:sk,kind:1},{d:ell([0,-.05,.034],[.05,.05,.052]),c:sk,kind:1},{d:ell([0,-.094,.06],[.022,.017,.021]),c:sk,kind:1,k:.02},{d:cap([0,.018,.086],[0,-.02,.104],.008,.0125),c:sk,kind:1,k:.012},{d:ell([0,.012,-.028],[.084,.1,.088]),c:ha,k:.01,pri:-.006}];
 for(const s of[-1,1])F.push({d:cap([s*.018,.012,.086],[s*.044,.011,.077],.0048),c:sk.map(v=>v*.62),k:.003,pri:.004},{d:cap([s*.015,.032,.09],[s*.045,.03,.08],.0045),c:V.mix(ha,sk,.25),k:.004,pri:.003},{d:ell([s*.077,-.004,.004],[.011,.026,.017]),c:sk.map((v,i)=>v*[1,.88,.85][i]),kind:1,k:.006});
 F.push({d:ell([0,-.049,.092],[.021,.007,.009]),c:[sk[0]*.86,sk[1]*.58,sk[2]*.56],k:.004,pri:.004});
 if(o.beard)F.push({d:cap([-.028,-.036,.092],[.028,-.036,.092],.0115),c:ha,k:.006,pri:.006});if(o.beard>1)F.push({d:ell([0,-.082,.05],[.057,.055,.053]),c:ha,k:.012,pri:.006});
 if(o.bun)F.push({d:ell([0,.0,-.105],[.05,.05,.045]),c:ha,k:.02});if(o.long)F.push({d:cap([0,0,-.07],[.0,-.24*o.long,-.12],.062,.02),c:ha,k:.03});
 const f=shape(F,.02),m=mesh(f,[-.12,-.34,-.2],[.12,.13,.14],.0115,true);const cn=Math.cos(o.nod||0),sn=Math.sin(o.nod||0),R=p=>[p[0],p[1]*cn-p[2]*sn,p[1]*sn+p[2]*cn];
 for(let j=0;j<m.pos.length;j+=3){const p=[m.pos[j],m.pos[j+1],m.pos[j+2]],e=f.at(p);q.v(R(p).map(v=>v*k),R(f.grad(p,.006)),e.c,undefined,e.kind||0)}q.i.push(...m.idx);g.merge(q,{at:o.at,yaw:o.yaw||0});return g}
